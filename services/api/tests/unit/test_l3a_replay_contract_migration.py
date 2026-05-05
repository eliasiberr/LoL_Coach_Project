import runpy
import unittest
from pathlib import Path
from types import FunctionType
from typing import cast

import pytest
import sqlalchemy as sa
from alembic.migration import MigrationContext
from alembic.operations import Operations
from sqlalchemy import create_engine, inspect
from sqlalchemy.exc import IntegrityError

from app.replay_contract import (
    REPLAY_ASSET_TERMINAL_STATES,
    STATE_MACHINE_FAMILIES,
    STATE_MACHINE_FAMILY_REPLAY_ASSETS,
    STATE_MACHINE_FAMILY_REPLAY_RENDER_JOBS,
    STATE_MACHINE_FAMILY_VOD_ANALYSIS_JOBS,
    STATE_MACHINE_FAMILY_VOD_ASSETS,
    STATE_MACHINE_FAMILY_VOD_SEGMENTS,
    STATE_MACHINE_STATES,
    STATE_MACHINE_TRANSITION_ANCHORS,
    VOD_ANALYSIS_JOB_TERMINAL_STATES,
    VOD_ASSET_TERMINAL_STATES,
    VOD_SEGMENT_TERMINAL_STATES,
    ReplayAssetStateTransitionError,
    StateTransitionError,
    assert_replay_asset_transition,
    assert_state_transition,
    describe_replay_asset_transition,
    describe_state_transition,
)

MIGRATION_DIR = Path(__file__).parents[2] / "alembic" / "versions"
MIGRATION_PATHS = (
    MIGRATION_DIR / "0001_l0_foundation.py",
    MIGRATION_DIR / "0002_l1_riot_read_path.py",
    MIGRATION_DIR / "0003_l2_report_core.py",
    MIGRATION_DIR / "0004_l2_5_entitlement_scaffold.py",
    MIGRATION_DIR / "0006_l3a_replay_contract.py",
)
L3A_MIGRATION_PATH = MIGRATION_PATHS[-1]

MigrationNamespace = dict[str, object]
pytestmark = [pytest.mark.layer_3a, pytest.mark.migration_boundary]


def load_migration(path: Path) -> MigrationNamespace:
    return runpy.run_path(str(path))


def run_upgrade(migration: MigrationNamespace, operations: Operations) -> None:
    upgrade = cast(FunctionType, migration["upgrade"])
    upgrade.__globals__["op"] = operations
    upgrade()


def tuple_constant(migration: MigrationNamespace, name: str) -> tuple[str, ...]:
    return cast(tuple[str, ...], migration[name])


TransitionCase = tuple[str, str, str]

REPLAY_ASSET_TRANSITION_CASES: tuple[TransitionCase, ...] = (
    ("created", "upload_pending", "ST-§10.0-RA-001"),
    ("upload_pending", "uploaded", "ST-§10.0-RA-002"),
    ("uploaded", "checksum_verified", "ST-§10.0-RA-003"),
    ("checksum_verified", "metadata_extracting", "ST-§10.0-RA-004"),
    ("metadata_extracting", "metadata_ready", "ST-§10.0-RA-005"),
    ("metadata_ready", "linked_to_match", "ST-§10.0-RA-006"),
    ("linked_to_match", "renderable_candidate", "ST-§10.0-RA-007"),
)

REPLAY_RENDER_JOB_TRANSITION_CASES: tuple[TransitionCase, ...] = (
    ("created", "render_planning", "ST-§10.0-RRJ-001"),
    (
        "render_planning",
        "waiting_for_supported_environment",
        "ST-§10.0-RRJ-002",
    ),
    ("waiting_for_supported_environment", "queued", "ST-§10.0-RRJ-003"),
    ("queued", "leased", "ST-§10.0-RRJ-004"),
    ("leased", "worker_preflight", "ST-§10.0-RRJ-005"),
    ("worker_preflight", "rendering", "ST-§10.0-RRJ-006"),
    ("rendering", "artifact_uploading", "ST-§10.0-RRJ-007"),
    ("artifact_uploading", "artifact_verifying", "ST-§10.0-RRJ-008"),
    ("artifact_verifying", "completed", "ST-§10.0-RRJ-009"),
)

VOD_ASSET_TRANSITION_CASES: tuple[TransitionCase, ...] = (
    ("created", "upload_pending", "ST-§10.0-VA-001"),
    ("upload_pending", "uploaded", "ST-§10.0-VA-002"),
    ("uploaded", "checksum_verified", "ST-§10.0-VA-003"),
    ("checksum_verified", "probing", "ST-§10.0-VA-004"),
    ("probing", "ready_for_analysis", "ST-§10.0-VA-005"),
    ("ready_for_analysis", "analysis_linked", "ST-§10.0-VA-006"),
    ("analysis_linked", "archived", "ST-§10.0-VA-007"),
)

VOD_ANALYSIS_JOB_TRANSITION_CASES: tuple[TransitionCase, ...] = (
    ("created", "credit_hold_pending", "ST-§10.0-VAJ-001"),
    ("credit_hold_pending", "queued", "ST-§10.0-VAJ-002"),
    ("queued", "selecting_segments", "ST-§10.0-VAJ-003"),
    ("selecting_segments", "analyzing_segments", "ST-§10.0-VAJ-004"),
    ("analyzing_segments", "merging_observations", "ST-§10.0-VAJ-005"),
    ("merging_observations", "generating_findings", "ST-§10.0-VAJ-006"),
    ("generating_findings", "quality_checking", "ST-§10.0-VAJ-007"),
    (
        "quality_checking",
        "awaiting_user_acceptance_for_partial",
        "ST-§10.0-VAJ-008",
    ),
    (
        "awaiting_user_acceptance_for_partial",
        "publishing",
        "ST-§10.0-VAJ-009",
    ),
    ("publishing", "completed", "ST-§10.0-VAJ-010"),
)

VOD_SEGMENT_TRANSITION_CASES: tuple[TransitionCase, ...] = (
    ("candidate", "selected", "ST-§10.0-SEG-001"),
    ("selected", "queued", "ST-§10.0-SEG-002"),
    ("queued", "running", "ST-§10.0-SEG-003"),
    ("running", "succeeded", "ST-§10.0-SEG-004"),
)


class TestLayer3AReplayContractMigration(unittest.TestCase):
    def _run_l3a_migrations(self, connection: sa.Connection) -> None:
        context = MigrationContext.configure(connection)
        operations = Operations(context)
        for path in MIGRATION_PATHS:
            run_upgrade(load_migration(path), operations)

    def _assert_transition_contract(
        self,
        *,
        family: str,
        cases: tuple[TransitionCase, ...],
    ) -> None:
        engine = create_engine("sqlite:///:memory:")

        with engine.begin() as connection:
            self._run_l3a_migrations(connection)

            for index, (from_state, to_state, transition_anchor) in enumerate(cases):
                with self.subTest(family=family, transition_anchor=transition_anchor):
                    transition = assert_state_transition(family, from_state, to_state)
                    self.assertTrue(transition.allowed)
                    self.assertEqual(transition.transition_anchor, transition_anchor)

                    invalid_from_state = self._invalid_predecessor(
                        family=family,
                        from_state=from_state,
                        to_state=to_state,
                    )
                    invalid_transition = describe_state_transition(
                        family, invalid_from_state, to_state
                    )
                    self.assertFalse(invalid_transition.allowed)
                    with self.assertRaises(StateTransitionError):
                        assert_state_transition(family, invalid_from_state, to_state)

                    connection.execute(
                        sa.text(
                            "insert into vod_replay_state_transition_events ("
                            "id, tenant_id, user_id, state_machine_family, entity_id, "
                            "from_state, to_state, transition_anchor, source_of_truth, "
                            "worker_state_ignored, metadata_json"
                            ") values ("
                            ":id, 'tenant', 'user', :family, :entity_id, :from_state, "
                            ":to_state, :transition_anchor, 'postgres', 1, :metadata_json"
                            ")"
                        ),
                        {
                            "id": f"event-{family}-{index}",
                            "family": family,
                            "entity_id": f"{family}-entity-{index}",
                            "from_state": from_state,
                            "to_state": to_state,
                            "transition_anchor": transition_anchor,
                            "metadata_json": '{"queued_worker_state":"ignored"}',
                        },
                    )

            rows = tuple(
                connection.execute(
                    sa.text(
                        "select state_machine_family, transition_anchor, source_of_truth, "
                        "worker_state_ignored from vod_replay_state_transition_events "
                        "order by transition_anchor"
                    )
                )
            )

        self.assertEqual(
            rows,
            tuple(
                sorted(
                    (family, transition_anchor, "postgres", True)
                    for _from_state, _to_state, transition_anchor in cases
                )
            ),
        )

    def _invalid_predecessor(self, *, family: str, from_state: str, to_state: str) -> str:
        anchors = STATE_MACHINE_TRANSITION_ANCHORS[family]
        for candidate in STATE_MACHINE_STATES[family]:
            if candidate != from_state and (candidate, to_state) not in anchors:
                return candidate
        self.fail(f"no invalid predecessor found for {family} transition to {to_state}")

    def test_state_machine_families_are_separate_and_anchored__T_L3A_IT_041_and_003(
        self,
    ) -> None:
        l3a_migration = load_migration(L3A_MIGRATION_PATH)

        self.assertEqual(
            STATE_MACHINE_FAMILIES,
            (
                "replay_assets",
                "replay_render_jobs",
                "vod_assets",
                "vod_analysis_jobs",
                "vod_segments",
            ),
        )
        self.assertEqual(
            STATE_MACHINE_FAMILIES,
            tuple_constant(l3a_migration, "STATE_MACHINE_FAMILIES"),
        )

        for family in STATE_MACHINE_FAMILIES:
            self.assertIn(family, STATE_MACHINE_STATES)
            self.assertIn(family, STATE_MACHINE_TRANSITION_ANCHORS)
            self.assertTrue(STATE_MACHINE_TRANSITION_ANCHORS[family])
            for (from_state, to_state), transition_anchor in STATE_MACHINE_TRANSITION_ANCHORS[
                family
            ].items():
                with self.subTest(family=family, transition_anchor=transition_anchor):
                    self.assertIn(from_state, STATE_MACHINE_STATES[family])
                    self.assertIn(to_state, STATE_MACHINE_STATES[family])
                    self.assertTrue(transition_anchor.startswith("ST-§10.0-"))

    def test_state_transition_audit_model__T_L3A_IT_003(self) -> None:
        l3a_migration = load_migration(L3A_MIGRATION_PATH)
        engine = create_engine("sqlite:///:memory:")

        with engine.begin() as connection:
            self._run_l3a_migrations(connection)

            inspector = inspect(connection)
            columns = {
                column["name"]
                for column in inspector.get_columns("vod_replay_state_transition_events")
            }
            constraints = {
                constraint["name"]
                for constraint in inspector.get_check_constraints(
                    "vod_replay_state_transition_events"
                )
            }
            tables = tuple_constant(l3a_migration, "L3A_REPLAY_CONTRACT_TABLES")

        self.assertTrue(
            {
                "tenant_id",
                "user_id",
                "state_machine_family",
                "entity_id",
                "from_state",
                "to_state",
                "transition_anchor",
                "source_of_truth",
                "worker_state_ignored",
                "metadata_json",
            }.issubset(columns)
        )
        self.assertIn("vod_replay_state_transition_events", tables)
        self.assertIn("ck_vod_replay_state_events_family", constraints)
        self.assertIn("ck_vod_replay_state_events_anchor", constraints)
        self.assertIn("ck_vod_replay_state_events_source_of_truth", constraints)
        self.assertIn("ck_vod_replay_state_events_worker_state_ignored", constraints)

    def test_audit_rejects_worker_state_as_truth__T_L3A_IT_003(self) -> None:
        engine = create_engine("sqlite:///:memory:")

        with engine.begin() as connection:
            self._run_l3a_migrations(connection)

            with self.assertRaises(IntegrityError):
                connection.execute(
                    sa.text(
                        "insert into vod_replay_state_transition_events ("
                        "id, tenant_id, user_id, state_machine_family, entity_id, "
                        "from_state, to_state, transition_anchor, source_of_truth, "
                        "worker_state_ignored, metadata_json"
                        ") values ("
                        "'bad-worker-truth', 'tenant', 'user', 'replay_assets', "
                        "'asset', 'created', 'upload_pending', 'ST-§10.0-RA-001', "
                        "'worker_queue', 0, '{}'"
                        ")"
                    )
                )

    def test_replay_asset_transition_contract__T_L3A_IT_042_to_048(self) -> None:
        self._assert_transition_contract(
            family=STATE_MACHINE_FAMILY_REPLAY_ASSETS,
            cases=REPLAY_ASSET_TRANSITION_CASES,
        )

    def test_replay_render_job_transition_contract__T_L3B_IT_029_to_037(self) -> None:
        self._assert_transition_contract(
            family=STATE_MACHINE_FAMILY_REPLAY_RENDER_JOBS,
            cases=REPLAY_RENDER_JOB_TRANSITION_CASES,
        )

    def test_vod_asset_transition_contract__T_L3A_IT_049_to_055(self) -> None:
        self._assert_transition_contract(
            family=STATE_MACHINE_FAMILY_VOD_ASSETS,
            cases=VOD_ASSET_TRANSITION_CASES,
        )

    def test_vod_analysis_job_transition_contract__T_L3A_IT_056_to_065(self) -> None:
        self._assert_transition_contract(
            family=STATE_MACHINE_FAMILY_VOD_ANALYSIS_JOBS,
            cases=VOD_ANALYSIS_JOB_TRANSITION_CASES,
        )

    def test_vod_segment_transition_contract__T_L3A_IT_066_to_069(self) -> None:
        self._assert_transition_contract(
            family=STATE_MACHINE_FAMILY_VOD_SEGMENTS,
            cases=VOD_SEGMENT_TRANSITION_CASES,
        )

    def test_l3a_replay_asset_model__T_L3A_UT_098(self) -> None:
        l3a_migration = load_migration(L3A_MIGRATION_PATH)
        engine = create_engine("sqlite:///:memory:")

        with engine.begin() as connection:
            context = MigrationContext.configure(connection)
            operations = Operations(context)
            for path in MIGRATION_PATHS:
                run_upgrade(load_migration(path), operations)

            inspector = inspect(connection)
            columns = {column["name"] for column in inspector.get_columns("replay_assets")}
            constraints = {
                constraint["name"]
                for constraint in inspector.get_check_constraints("replay_assets")
            }

        self.assertTrue(
            {
                "tenant_id",
                "user_id",
                "source_session_id",
                "storage_object_id",
                "riot_match_id",
                "user_match_subject_id",
                "state",
                "checksum_sha256",
                "detected_patch",
                "detected_client_version",
                "target_puuid_ref",
                "metadata_json",
                "idempotency_key",
                "retrieval_allowed",
                "signed_url_allowed",
                "source_deleted_at",
            }.issubset(columns)
        )
        self.assertIn("ck_replay_assets_state", constraints)
        self.assertIn("ck_replay_assets_deleted_disables_retrieval", constraints)
        self.assertIn("renderable_candidate", tuple_constant(l3a_migration, "REPLAY_ASSET_STATES"))
        self.assertIn("deleted", tuple_constant(l3a_migration, "REPLAY_ASSET_STATES"))

    def test_l3a_replay_render_job_model__T_L3A_IT_037(self) -> None:
        l3a_migration = load_migration(L3A_MIGRATION_PATH)
        engine = create_engine("sqlite:///:memory:")

        with engine.begin() as connection:
            context = MigrationContext.configure(connection)
            operations = Operations(context)
            for path in MIGRATION_PATHS:
                run_upgrade(load_migration(path), operations)

            inspector = inspect(connection)
            columns = {column["name"] for column in inspector.get_columns("replay_render_jobs")}
            constraints = {
                constraint["name"]
                for constraint in inspector.get_check_constraints("replay_render_jobs")
            }

        self.assertTrue(
            {
                "replay_asset_id",
                "requested_window_set_digest",
                "requested_windows_json",
                "render_profile_id",
                "environment_family",
                "required_client_version",
                "render_worker_id",
                "render_environment_version",
                "output_vod_asset_id",
                "alignment_source",
                "alignment_status",
                "alignment_confidence",
                "alignment_error_ms",
                "citation_mode",
                "failure_stage",
                "failure_code",
                "retryable",
                "retry_count",
                "user_visible_message_key",
                "budget_json",
                "cost_estimate_cents",
                "status",
            }.issubset(columns)
        )
        self.assertIn("ck_replay_render_jobs_status", constraints)
        self.assertIn("ck_replay_render_jobs_alignment_source", constraints)
        self.assertIn("ck_replay_render_jobs_alignment_status", constraints)
        self.assertIn("ck_replay_render_jobs_citation_mode", constraints)
        self.assertIn("ck_replay_render_jobs_failure_code", constraints)
        self.assertIn(
            "waiting_for_supported_environment",
            tuple_constant(l3a_migration, "REPLAY_RENDER_JOB_STATES"),
        )
        self.assertIn("unsupported_patch", tuple_constant(l3a_migration, "RENDER_FAILURE_CODES"))
        self.assertIn("source_deleted", tuple_constant(l3a_migration, "RENDER_FAILURE_CODES"))

    def test_replay_assets_terminal_states_are_durable__T_L3A_IT_073(self) -> None:
        engine = create_engine("sqlite:///:memory:")

        with engine.begin() as connection:
            context = MigrationContext.configure(connection)
            operations = Operations(context)
            for path in MIGRATION_PATHS:
                run_upgrade(load_migration(path), operations)

            for state in sorted(REPLAY_ASSET_TERMINAL_STATES - {"deleted"}):
                connection.execute(
                    sa.text(
                        "insert into replay_assets ("
                        "id, tenant_id, user_id, source_session_id, storage_object_id, state, "
                        "original_filename, content_type, byte_size, checksum_sha256, "
                        "metadata_json, idempotency_key, terminal_at"
                        ") values ("
                        ":id, 'tenant', 'user', 'session', 'storage', :state, "
                        "'match.rofl', 'application/octet-stream', 10, :checksum, "
                        "'{}', :idempotency_key, current_timestamp"
                        ")"
                    ),
                    {
                        "id": f"asset-{state}",
                        "state": state,
                        "checksum": f"{state:0<64}"[:64],
                        "idempotency_key": f"idem-{state}",
                    },
                )

            connection.execute(
                sa.text(
                    "insert into replay_assets ("
                    "id, tenant_id, user_id, source_session_id, storage_object_id, state, "
                    "original_filename, content_type, byte_size, checksum_sha256, metadata_json, "
                    "idempotency_key, retrieval_allowed, signed_url_allowed, terminal_at, "
                    "source_deleted_at"
                    ") values ("
                    "'asset-deleted', 'tenant', 'user', 'session', 'storage', 'deleted', "
                    "'match.rofl', 'application/octet-stream', 10, :checksum, '{}', "
                    "'idem-deleted', 0, 0, current_timestamp, current_timestamp"
                    ")"
                ),
                {"checksum": "deleted".ljust(64, "0")},
            )

            states = tuple(
                row[0]
                for row in connection.execute(
                    sa.text("select state from replay_assets order by state")
                )
            )

        self.assertEqual(
            states,
            ("deleted", "invalid_replay", "match_link_failed", "upload_expired"),
        )
        assert_replay_asset_transition("metadata_ready", "linked_to_match")

        for terminal_state in REPLAY_ASSET_TERMINAL_STATES:
            transition = describe_replay_asset_transition(terminal_state, "uploaded")
            self.assertFalse(transition.allowed)
            self.assertTrue(transition.terminal_from_state)
            with self.assertRaises(ReplayAssetStateTransitionError):
                assert_replay_asset_transition(terminal_state, "uploaded")

    def test_l3a_vod_asset_model__T_L3A_UT_099(self) -> None:
        l3a_migration = load_migration(L3A_MIGRATION_PATH)
        engine = create_engine("sqlite:///:memory:")

        with engine.begin() as connection:
            context = MigrationContext.configure(connection)
            operations = Operations(context)
            for path in MIGRATION_PATHS:
                run_upgrade(load_migration(path), operations)

            inspector = inspect(connection)
            columns = {column["name"] for column in inspector.get_columns("vod_assets")}
            constraints = {
                constraint["name"] for constraint in inspector.get_check_constraints("vod_assets")
            }

        self.assertTrue(
            {
                "tenant_id",
                "user_id",
                "source_session_id",
                "storage_object_id",
                "replay_asset_id",
                "replay_render_job_id",
                "riot_match_id",
                "user_match_subject_id",
                "state",
                "asset_origin",
                "duration_ms",
                "width_px",
                "height_px",
                "frame_rate",
                "codec_name",
                "contains_audio",
                "audio_processing_allowed",
                "alignment_source",
                "alignment_status",
                "alignment_confidence",
                "alignment_error_ms",
                "citation_mode",
                "retrieval_allowed",
                "signed_url_allowed",
                "analysis_allowed",
                "source_deleted_at",
            }.issubset(columns)
        )
        self.assertIn("ck_vod_assets_state", constraints)
        self.assertIn("ck_vod_assets_alignment_source", constraints)
        self.assertIn("ck_vod_assets_alignment_status", constraints)
        self.assertIn("ck_vod_assets_citation_mode", constraints)
        self.assertIn("ck_vod_assets_terminal_disables_access", constraints)
        self.assertIn("ck_vod_assets_deleted_retrieval_disabled", constraints)
        self.assertIn("ready_for_analysis", tuple_constant(l3a_migration, "VOD_ASSET_STATES"))
        self.assertIn("probe_failed", tuple_constant(l3a_migration, "VOD_ASSET_STATES"))

    def test_l3a_vod_analysis_job_model__T_L3A_IT_038(self) -> None:
        l3a_migration = load_migration(L3A_MIGRATION_PATH)
        engine = create_engine("sqlite:///:memory:")

        with engine.begin() as connection:
            context = MigrationContext.configure(connection)
            operations = Operations(context)
            for path in MIGRATION_PATHS:
                run_upgrade(load_migration(path), operations)

            inspector = inspect(connection)
            columns = {column["name"] for column in inspector.get_columns("vod_analysis_jobs")}
            constraints = {
                constraint["name"]
                for constraint in inspector.get_check_constraints("vod_analysis_jobs")
            }

        self.assertTrue(
            {
                "tenant_id",
                "user_id",
                "vod_asset_id",
                "review_window_id",
                "riot_match_id",
                "user_match_subject_id",
                "status",
                "review_unit_state",
                "publication_allowed",
                "credit_consumption_allowed",
                "coverage_json",
                "budget_policy_json",
                "segment_count",
                "succeeded_segment_count",
                "failed_segment_count",
                "alignment_source",
                "alignment_status",
                "alignment_confidence",
                "alignment_error_ms",
                "citation_mode",
                "cost_estimate_cents",
                "cost_actual_cents",
                "idempotency_key",
                "last_error_code",
                "user_visible_message_key",
            }.issubset(columns)
        )
        self.assertIn("ck_vod_analysis_jobs_status", constraints)
        self.assertIn("ck_vod_analysis_jobs_review_unit_state", constraints)
        self.assertIn("ck_vod_analysis_jobs_alignment_source", constraints)
        self.assertIn("ck_vod_analysis_jobs_alignment_status", constraints)
        self.assertIn("ck_vod_analysis_jobs_citation_mode", constraints)
        self.assertIn("ck_vod_analysis_jobs_failed_no_publication_or_credit", constraints)
        self.assertIn("limited_data", tuple_constant(l3a_migration, "VOD_ANALYSIS_JOB_STATES"))
        self.assertIn("source_deleted", tuple_constant(l3a_migration, "VOD_ANALYSIS_JOB_STATES"))

    def test_l3a_vod_segment_model__T_L3A_UT_100(self) -> None:
        l3a_migration = load_migration(L3A_MIGRATION_PATH)
        l1_migration = load_migration(MIGRATION_PATHS[1])
        engine = create_engine("sqlite:///:memory:")

        with engine.begin() as connection:
            context = MigrationContext.configure(connection)
            operations = Operations(context)
            for path in MIGRATION_PATHS:
                run_upgrade(load_migration(path), operations)

            inspector = inspect(connection)
            columns = {column["name"] for column in inspector.get_columns("vod_segments")}
            constraints = {
                constraint["name"] for constraint in inspector.get_check_constraints("vod_segments")
            }
            foreign_key_targets = {
                (
                    tuple(foreign_key["constrained_columns"]),
                    foreign_key["referred_table"],
                )
                for foreign_key in inspector.get_foreign_keys("vod_segments")
            }

        self.assertTrue(
            {
                "tenant_id",
                "user_id",
                "vod_analysis_job_id",
                "vod_asset_id",
                "state",
                "segment_key",
                "selection_reason",
                "priority",
                "game_start_ms",
                "game_end_ms",
                "video_start_ms",
                "video_end_ms",
                "attempt_count",
                "model_version",
                "alignment_source",
                "alignment_status",
                "alignment_error_ms",
                "alignment_confidence",
                "citation_mode",
                "cost_estimate_cents",
                "cost_actual_cents",
                "observation_payload_json",
                "evidence_item_id",
                "finding_id",
                "claim_id",
            }.issubset(columns)
        )
        self.assertIn("ck_vod_segments_state", constraints)
        self.assertIn("ck_vod_segments_alignment_source", constraints)
        self.assertIn("ck_vod_segments_alignment_confidence", constraints)
        self.assertIn("ck_vod_segments_alignment_publication_policy", constraints)
        self.assertIn("ck_vod_segments_failed_no_evidence_or_claims", constraints)
        self.assertIn("succeeded", tuple_constant(l3a_migration, "VOD_SEGMENT_STATES"))
        self.assertIn("skipped_duplicate", tuple_constant(l3a_migration, "VOD_SEGMENT_STATES"))
        self.assertIn(
            (("evidence_item_id",), "evidence_items"),
            foreign_key_targets,
        )
        self.assertIn(
            "vod_segment_observation",
            tuple_constant(l1_migration, "EVIDENCE_ITEM_TYPES"),
        )

    def test_vod_alignment_fields_and_policy_values__T_L3A_UT_101(self) -> None:
        l3a_migration = load_migration(L3A_MIGRATION_PATH)
        engine = create_engine("sqlite:///:memory:")

        with engine.begin() as connection:
            context = MigrationContext.configure(connection)
            operations = Operations(context)
            for path in MIGRATION_PATHS:
                run_upgrade(load_migration(path), operations)

            connection.execute(
                sa.text(
                    "insert into vod_segments ("
                    "id, tenant_id, user_id, vod_analysis_job_id, vod_asset_id, state, "
                    "segment_key, selection_reason, priority, game_start_ms, game_end_ms, "
                    "video_start_ms, video_end_ms, alignment_source, alignment_status, "
                    "alignment_error_ms, alignment_confidence, citation_mode"
                    ") values ("
                    "'segment-high', 'tenant', 'user', 'analysis', 'vod', 'queued', "
                    "'segment-key-high', 'alignment-test', 1, 1000, 3000, 100, 2100, "
                    "'render_worker', 'high', 2000, 0.9100, 'game_and_video_time'"
                    ")"
                )
            )
            connection.execute(
                sa.text(
                    "insert into vod_segments ("
                    "id, tenant_id, user_id, vod_analysis_job_id, vod_asset_id, state, "
                    "segment_key, selection_reason, priority, game_start_ms, game_end_ms, "
                    "video_start_ms, video_end_ms, alignment_source, alignment_status, "
                    "alignment_error_ms, alignment_confidence, citation_mode"
                    ") values ("
                    "'segment-medium', 'tenant', 'user', 'analysis', 'vod', 'queued', "
                    "'segment-key-medium', 'alignment-test', 1, 1000, 3000, 100, 2100, "
                    "'timeline_anchor', 'medium', 7000, 0.7400, "
                    "'approximate_game_and_video_time'"
                    ")"
                )
            )
            connection.execute(
                sa.text(
                    "insert into vod_segments ("
                    "id, tenant_id, user_id, vod_analysis_job_id, vod_asset_id, state, "
                    "segment_key, selection_reason, priority, video_start_ms, video_end_ms, "
                    "alignment_source, alignment_status, alignment_error_ms, "
                    "alignment_confidence, citation_mode"
                    ") values ("
                    "'segment-unaligned', 'tenant', 'user', 'analysis', 'vod', 'queued', "
                    "'segment-key-unaligned', 'alignment-test', 1, 100, 2100, "
                    "'unknown', 'unaligned', null, 0.0000, 'timeline_only'"
                    ")"
                )
            )
            rows = tuple(
                connection.execute(
                    sa.text("select alignment_status, citation_mode from vod_segments order by id")
                )
            )

        self.assertEqual(
            tuple_constant(l3a_migration, "ALIGNMENT_STATUSES"),
            ("high", "medium", "low", "unaligned"),
        )
        self.assertEqual(
            tuple_constant(l3a_migration, "CITATION_MODES"),
            (
                "game_and_video_time",
                "approximate_game_and_video_time",
                "video_time_only",
                "timeline_only",
            ),
        )
        self.assertEqual(
            tuple_constant(l3a_migration, "ALIGNMENT_SOURCES"),
            ("render_worker", "manual_upload", "timeline_anchor", "unknown"),
        )
        self.assertEqual(
            rows,
            (
                ("high", "game_and_video_time"),
                ("medium", "approximate_game_and_video_time"),
                ("unaligned", "timeline_only"),
            ),
        )

    def test_vod_assets_terminal_states_revoke_access__T_L3A_IT_074(self) -> None:
        engine = create_engine("sqlite:///:memory:")

        with engine.begin() as connection:
            context = MigrationContext.configure(connection)
            operations = Operations(context)
            for path in MIGRATION_PATHS:
                run_upgrade(load_migration(path), operations)

            for state in sorted(VOD_ASSET_TERMINAL_STATES):
                values = {
                    "id": f"vod-{state}",
                    "state": state,
                    "checksum": f"{state:0<64}"[:64],
                    "idempotency_key": f"vod-idem-{state}",
                    "source_deleted_at": "2026-05-05 00:00:00" if state == "deleted" else None,
                    "retrieval_allowed": 0 if state == "deleted" else 1,
                }
                connection.execute(
                    sa.text(
                        "insert into vod_assets ("
                        "id, tenant_id, user_id, source_session_id, storage_object_id, state, "
                        "asset_origin, original_filename, content_type, byte_size, "
                        "checksum_sha256, metadata_json, idempotency_key, retrieval_allowed, "
                        "signed_url_allowed, analysis_allowed, terminal_at, source_deleted_at"
                        ") values ("
                        ":id, 'tenant', 'user', 'session', 'storage', :state, "
                        "'replay_world_vod', 'clip.webm', 'video/webm', 100, "
                        ":checksum, '{}', :idempotency_key, :retrieval_allowed, 0, 0, "
                        "current_timestamp, :source_deleted_at"
                        ")"
                    ),
                    values,
                )

            rows = tuple(
                connection.execute(
                    sa.text(
                        "select state, signed_url_allowed, analysis_allowed "
                        "from vod_assets order by state"
                    )
                )
            )

        self.assertEqual(
            rows,
            (
                ("deleted", False, False),
                ("invalid_file", False, False),
                ("probe_failed", False, False),
                ("upload_expired", False, False),
            ),
        )

    def test_vod_analysis_terminal_states_block_publication_and_credit__T_L3A_IT_075(
        self,
    ) -> None:
        engine = create_engine("sqlite:///:memory:")

        with engine.begin() as connection:
            context = MigrationContext.configure(connection)
            operations = Operations(context)
            for path in MIGRATION_PATHS:
                run_upgrade(load_migration(path), operations)

            for state in sorted(VOD_ANALYSIS_JOB_TERMINAL_STATES):
                connection.execute(
                    sa.text(
                        "insert into vod_analysis_jobs ("
                        "id, tenant_id, user_id, vod_asset_id, status, review_unit_state, "
                        "publication_allowed, credit_consumption_allowed, coverage_json, "
                        "budget_policy_json, idempotency_key"
                        ") values ("
                        ":id, 'tenant', 'user', 'vod', :state, 'held', 0, 0, '{}', '{}', "
                        ":idempotency_key"
                        ")"
                    ),
                    {
                        "id": f"analysis-{state}",
                        "state": state,
                        "idempotency_key": f"analysis-idem-{state}",
                    },
                )

            rows = tuple(
                connection.execute(
                    sa.text(
                        "select status, publication_allowed, credit_consumption_allowed "
                        "from vod_analysis_jobs order by status"
                    )
                )
            )

        self.assertEqual(
            rows,
            (
                ("cancel_requested", False, False),
                ("cancelled", False, False),
                ("completed_partial", False, False),
                ("failed_final", False, False),
                ("failed_retryable", False, False),
                ("limited_data", False, False),
                ("needs_more_context", False, False),
                ("source_deleted", False, False),
            ),
        )

    def test_vod_segments_terminal_states_do_not_create_evidence_or_claims__T_L3A_IT_076(
        self,
    ) -> None:
        engine = create_engine("sqlite:///:memory:")

        with engine.begin() as connection:
            context = MigrationContext.configure(connection)
            operations = Operations(context)
            for path in MIGRATION_PATHS:
                run_upgrade(load_migration(path), operations)

            for state in sorted(VOD_SEGMENT_TERMINAL_STATES):
                connection.execute(
                    sa.text(
                        "insert into vod_segments ("
                        "id, tenant_id, user_id, vod_analysis_job_id, vod_asset_id, state, "
                        "segment_key, selection_reason, priority, video_start_ms, video_end_ms, "
                        "alignment_status, citation_mode"
                        ") values ("
                        ":id, 'tenant', 'user', 'analysis', 'vod', :state, :segment_key, "
                        "'terminal-test', 1, 1000, 2000, 'unaligned', 'video_time_only'"
                        ")"
                    ),
                    {
                        "id": f"segment-{state}",
                        "state": state,
                        "segment_key": f"segment-key-{state}",
                    },
                )

            rows = tuple(
                connection.execute(
                    sa.text(
                        "select state, evidence_item_id, finding_id, claim_id "
                        "from vod_segments order by state"
                    )
                )
            )

        self.assertEqual(
            rows,
            (
                ("failed_final", None, None, None),
                ("failed_retryable", None, None, None),
                ("skipped_budget", None, None, None),
                ("skipped_duplicate", None, None, None),
            ),
        )
