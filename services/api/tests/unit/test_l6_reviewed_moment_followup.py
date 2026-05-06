import unittest
from typing import Any

import pytest

from app.active_match_lockout import ActiveMatchLockoutError
from app.chat_contract import (
    LAYER_6_BOUNDARY_CHECK_IDS,
    LAYER_6_RETRIEVAL_ORDER,
    LAYER_6_SUPPORT_LABELS,
    MANUAL_PREVIEW_BLOCKED_FEATURES,
    ChatRetrievalChunk,
    Layer6ComplianceBoundary,
    ManualPreviewFeatureGateError,
    ReviewedMomentFollowupAction,
    ReviewedMomentRetrievalPlan,
    ReviewedMomentSelection,
    ReviewedSubjectAuthorization,
    build_reviewed_moment_followup_scope,
    build_reviewed_moment_retrieval_plan,
    create_reviewed_moment_followup_contract,
    resolve_reviewed_moment_followup_scope,
    retrieve_reviewed_moment_chunks,
)
from app.source_lifecycle import (
    SourceLifecycleError,
    SourceLifecycleRegistry,
    SourceLifecycleStatus,
    SourceObjectKind,
    SourceObjectRecord,
)
from app.tenant import TenantIsolationError

pytestmark = [pytest.mark.layer_6, pytest.mark.cc]


def build_registry(
    *,
    tenant_id: str = "tenant-1",
    user_id: str = "user-1",
    source_object_id: str = "evidence-source-1",
    lifecycle_status: SourceLifecycleStatus = SourceLifecycleStatus.PUBLISHED,
) -> SourceLifecycleRegistry:
    registry = SourceLifecycleRegistry()
    registry.add_object(
        SourceObjectRecord(
            source_object_id=source_object_id,
            object_kind=SourceObjectKind.EVIDENCE_ITEM,
            tenant_id=tenant_id,
            user_id=user_id,
            lifecycle_status=lifecycle_status,
        )
    )
    return registry


def build_scope(**overrides: object):
    values: dict[str, Any] = {
        "tenant_id": "tenant-1",
        "user_id": "user-1",
        "source_session_id": "source-session-1",
        "source_session_state": "published",
        "match_id": "NA1_123",
        "report_id": "report-1",
        "reviewed_moment_id": "moment-1",
        "reviewed_finding_ids": ("finding-1",),
        "evidence_item_ids": ("evidence-1",),
        "source_object_ids": ("evidence-source-1",),
        "support_labels": ("timeline_supported", "limited_data"),
    }
    values.update(overrides)
    return build_reviewed_moment_followup_scope(**values)


def build_selection(**overrides: object):
    values: dict[str, Any] = {
        "tenant_id": "tenant-1",
        "user_id": "user-1",
        "source_session_id": "source-session-1",
        "source_session_state": "published",
        "match_id": "NA1_123",
        "report_id": "report-1",
        "reviewed_moment_id": "moment-1",
        "reviewed_finding_ids": ("finding-1",),
        "evidence_item_ids": ("evidence-1",),
        "source_object_ids": ("evidence-source-1",),
        "support_labels": ("timeline_supported", "limited_data"),
    }
    values.update(overrides)
    return ReviewedMomentSelection(**values)


def build_chunk(**overrides: object):
    values: dict[str, Any] = {
        "chunk_id": "chunk-reviewed",
        "retrieval_stage": "match_specific_reviewed_evidence",
        "tenant_id": "tenant-1",
        "user_id": "user-1",
        "match_id": "NA1_123",
        "reviewed_moment_id": "moment-1",
        "source_object_id": "evidence-source-1",
        "evidence_item_id": "evidence-1",
        "finding_id": "finding-1",
        "support_label": "timeline_supported",
        "rank_score": 0.9,
    }
    values.update(overrides)
    return ChatRetrievalChunk(**values)


class TestLayer6ReviewedMomentFollowup(unittest.TestCase):
    def test_manual_preview_authorization_flags_stay_false__T_L0_CC_010(self) -> None:
        manual_preview = ReviewedSubjectAuthorization.manual_preview(subject_id="subject-1")

        self.assertFalse(manual_preview.ownership_verified)
        self.assertFalse(manual_preview.memory_allowed)
        self.assertFalse(manual_preview.private_chat_allowed)
        self.assertFalse(manual_preview.share_profile_allowed)
        self.assertFalse(manual_preview.durable_features_allowed)

        with self.assertRaises(ManualPreviewFeatureGateError):
            ReviewedSubjectAuthorization(
                subject_id="subject-1",
                verification_level="manual_preview",
                ownership_verified=True,
                memory_allowed=False,
                private_chat_allowed=False,
                share_profile_allowed=False,
                durable_features_allowed=False,
            )

        verified = ReviewedSubjectAuthorization.verified_account(subject_id="subject-1")
        self.assertTrue(verified.ownership_verified)
        self.assertTrue(verified.private_chat_allowed)

    def test_manual_preview_subject_cannot_open_private_chat_or_durable_features__T_L2_CC_009(
        self,
    ) -> None:
        manual_preview = ReviewedSubjectAuthorization.manual_preview(subject_id="subject-1")

        with self.assertRaises(ManualPreviewFeatureGateError) as private_chat_error:
            manual_preview.assert_private_chat_allowed()
        self.assertEqual(
            "private_history_chat",
            private_chat_error.exception.violation.blocked_feature,
        )
        self.assertEqual(
            "blocked",
            private_chat_error.exception.violation.as_quality_check_row(check_id="T-L0-CC-022")[
                "status"
            ],
        )

        for feature in MANUAL_PREVIEW_BLOCKED_FEATURES:
            with self.assertRaises(ManualPreviewFeatureGateError):
                manual_preview.assert_durable_feature_allowed(feature)

    def test_manual_preview_scope_resolver_blocks_private_reviewed_history_chat__T_L4_IT_900(
        self,
    ) -> None:
        with self.assertRaises(ManualPreviewFeatureGateError):
            resolve_reviewed_moment_followup_scope(
                build_selection(
                    subject_authorization=ReviewedSubjectAuthorization.manual_preview(
                        subject_id="subject-1"
                    )
                )
            )

        with self.assertRaises(ManualPreviewFeatureGateError):
            build_scope(
                subject_authorization=ReviewedSubjectAuthorization.manual_preview(
                    subject_id="subject-1"
                )
            )

        verified_scope = resolve_reviewed_moment_followup_scope(
            build_selection(
                subject_authorization=ReviewedSubjectAuthorization.verified_account(
                    subject_id="subject-1"
                )
            )
        )
        self.assertEqual("moment-1", verified_scope.reviewed_moment_id)

    def test_ask_about_this_moment_action_requires_selected_reviewed_evidence__T_L6_UT_066(
        self,
    ) -> None:
        action = ReviewedMomentFollowupAction()

        enabled_payload = action.as_payload(
            reviewed_moment_id=" moment-1 ",
            report_completed=True,
            published_findings=True,
        )
        self.assertEqual("ask_about_this_moment", enabled_payload.action_key)
        self.assertEqual("Ask about this moment", enabled_payload.label)
        self.assertEqual("reviewed_moment", enabled_payload.scope_type)
        self.assertEqual("moment-1", enabled_payload.reviewed_moment_id)
        self.assertTrue(enabled_payload.enabled)
        self.assertIsNone(enabled_payload.disabled_reason)
        self.assertEqual(3, enabled_payload.max_questions_per_reviewed_moment)

        missing_selection = action.as_payload(
            reviewed_moment_id=None,
            report_completed=True,
            published_findings=True,
        )
        self.assertFalse(missing_selection.enabled)
        self.assertEqual("select_reviewed_moment", missing_selection.disabled_reason)

        incomplete_report = action.as_payload(
            reviewed_moment_id="moment-1",
            report_completed=False,
            published_findings=True,
        )
        self.assertFalse(incomplete_report.enabled)
        self.assertEqual("report_not_completed", incomplete_report.disabled_reason)

        unpublished_findings = action.as_payload(
            reviewed_moment_id="moment-1",
            report_completed=True,
            published_findings=False,
        )
        self.assertFalse(unpublished_findings.enabled)
        self.assertEqual("published_findings_required", unpublished_findings.disabled_reason)

    def test_scope_resolver_converts_selection_to_allowed_evidence_set__T_L6_UX_028(
        self,
    ) -> None:
        selection = build_selection()

        scope = resolve_reviewed_moment_followup_scope(selection)

        self.assertEqual(selection.allowed_evidence_set(), scope.allowed_evidence_set)
        self.assertEqual("tenant-1", scope.tenant_id)
        self.assertEqual("user-1", scope.user_id)
        self.assertEqual("NA1_123", scope.match_id)
        self.assertEqual("report-1", scope.report_id)
        self.assertEqual("moment-1", scope.reviewed_moment_id)
        self.assertEqual(("finding-1",), scope.reviewed_finding_ids)
        self.assertEqual(("evidence-1",), scope.evidence_item_ids)
        self.assertEqual(("evidence-source-1",), scope.source_object_ids)
        self.assertEqual(("timeline_supported", "limited_data"), scope.support_labels)

        plan = build_reviewed_moment_retrieval_plan(
            scope=scope,
            source_lifecycle_registry=build_registry(),
        )
        self.assertEqual(
            scope.allowed_evidence_set["source_object_ids"],
            plan.source_filters["source_object_ids"],
        )
        self.assertEqual("moment-1", plan.chat_filters["reviewed_moment_id"])

    def test_evidence_scoped_retrieval_filters_before_ranking__T_L6_UT_067(self) -> None:
        plan = build_reviewed_moment_retrieval_plan(
            scope=build_scope(),
            source_lifecycle_registry=build_registry(),
        )
        wrong_tenant_high_rank = build_chunk(
            chunk_id="chunk-cross-tenant",
            tenant_id="tenant-2",
            rank_score=100.0,
        )
        wrong_moment_high_rank = build_chunk(
            chunk_id="chunk-wrong-moment",
            reviewed_moment_id="moment-2",
            rank_score=90.0,
        )
        wrong_source_high_rank = build_chunk(
            chunk_id="chunk-wrong-source",
            source_object_id="other-source",
            rank_score=80.0,
        )
        valid_low_rank = build_chunk(chunk_id="chunk-valid", rank_score=0.1)

        result = retrieve_reviewed_moment_chunks(
            plan=plan,
            candidate_chunks=(
                wrong_tenant_high_rank,
                wrong_moment_high_rank,
                wrong_source_high_rank,
                valid_low_rank,
            ),
        )

        self.assertTrue(result.filters_applied_before_ranking)
        self.assertEqual(
            ("chunk-valid",),
            tuple(chunk.chunk_id for chunk in result.retrieved_chunks),
        )
        self.assertEqual(
            ("chunk-cross-tenant", "chunk-wrong-moment", "chunk-wrong-source"),
            result.blocked_chunk_ids,
        )
        self.assertTrue(result.cites_reviewed_evidence)

    def test_retrieval_order_uses_reviewed_evidence_before_memory_and_knowledge__T_L6_UX_029(
        self,
    ) -> None:
        plan = build_reviewed_moment_retrieval_plan(
            scope=build_scope(support_labels=("timeline_supported", "knowledge_based")),
            source_lifecycle_registry=build_registry(),
        )
        knowledge = build_chunk(
            chunk_id="chunk-knowledge",
            retrieval_stage="generic_knowledge_labeled_context",
            support_label="knowledge_based",
            rank_score=99.0,
        )
        memory = build_chunk(
            chunk_id="chunk-memory",
            retrieval_stage="scoped_mistake_memory",
            rank_score=50.0,
        )
        reviewed = build_chunk(
            chunk_id="chunk-reviewed",
            retrieval_stage="match_specific_reviewed_evidence",
            rank_score=0.1,
        )

        result = retrieve_reviewed_moment_chunks(
            plan=plan,
            candidate_chunks=(knowledge, memory, reviewed),
        )

        self.assertEqual(
            (
                "match_specific_reviewed_evidence",
                "scoped_mistake_memory",
                "generic_knowledge_labeled_context",
            ),
            result.retrieval_stage_order,
        )
        self.assertEqual(
            ("chunk-reviewed", "chunk-memory", "chunk-knowledge"),
            tuple(chunk.chunk_id for chunk in result.retrieved_chunks),
        )

    def test_active_and_deleted_chunks_are_blocked_before_ranking__T_L6_CC_013_T_L6_SEC_014(
        self,
    ) -> None:
        plan = build_reviewed_moment_retrieval_plan(
            scope=build_scope(),
            source_lifecycle_registry=build_registry(),
        )
        active_high_rank = build_chunk(
            chunk_id="chunk-active",
            source_session_state="active",
            rank_score=100.0,
        )
        deleted_high_rank = build_chunk(
            chunk_id="chunk-deleted",
            source_deleted_at="2026-05-06T20:00:00Z",
            rank_score=90.0,
        )
        disabled_high_rank = build_chunk(
            chunk_id="chunk-disabled",
            model_context_allowed=False,
            rank_score=80.0,
        )
        valid_low_rank = build_chunk(chunk_id="chunk-valid", rank_score=0.1)

        result = retrieve_reviewed_moment_chunks(
            plan=plan,
            candidate_chunks=(
                active_high_rank,
                deleted_high_rank,
                disabled_high_rank,
                valid_low_rank,
            ),
        )

        self.assertEqual(
            ("chunk-valid",),
            tuple(chunk.chunk_id for chunk in result.retrieved_chunks),
        )
        self.assertEqual(
            ("chunk-active", "chunk-deleted", "chunk-disabled"),
            result.blocked_chunk_ids,
        )
        self.assertEqual(
            ("T-L6-IT-006", "T-L6-SEC-014", "T-L6-SEC-014"),
            tuple(check["check_id"] for check in result.quality_checks),
        )

    def test_chat_latency_gate_records_pre_ranking_filters_and_budget__T_L6_PERF_900(self) -> None:
        plan = build_reviewed_moment_retrieval_plan(
            scope=build_scope(),
            source_lifecycle_registry=build_registry(),
        )

        result = retrieve_reviewed_moment_chunks(
            plan=plan,
            candidate_chunks=(build_chunk(),),
            latency_budget_ms=500,
        )

        self.assertEqual(500, result.latency_budget_ms)
        self.assertTrue(result.filters_applied_before_ranking)
        self.assertTrue(result.cites_reviewed_evidence)

        with self.assertRaises(ValueError):
            retrieve_reviewed_moment_chunks(
                plan=plan,
                candidate_chunks=(build_chunk(),),
                latency_budget_ms=0,
            )

    def test_scope_resolver_blocks_unresolved_or_not_ready_selection__T_L6_UX_027(
        self,
    ) -> None:
        with self.assertRaises(ValueError):
            build_selection(report_completed=False)

        with self.assertRaises(ValueError):
            build_selection(published_findings=False)

        with self.assertRaises(ValueError):
            build_selection(reviewed_moment_id=" ")

        with self.assertRaises(ValueError):
            build_selection(evidence_item_ids=())

    def test_followup_skeleton_is_small_grounded_and_reviewed_moment_scoped(self) -> None:
        contract = create_reviewed_moment_followup_contract(
            scope=build_scope(),
            source_lifecycle_registry=build_registry(),
        )

        self.assertEqual("ask_about_this_moment", contract.action.action_key)
        self.assertEqual("Ask about this moment", contract.action.label)
        self.assertEqual(3, contract.action.max_questions_per_reviewed_moment)
        self.assertTrue(contract.action.requires_reviewed_moment_selection)
        self.assertTrue(contract.action.requires_completed_report)
        self.assertTrue(contract.action.requires_published_findings)
        self.assertFalse(contract.action.generic_chat_entrypoint)
        self.assertFalse(contract.action.full_history_chat_enabled)
        self.assertFalse(contract.action.live_match_entrypoint)

        plan = contract.retrieval_plan
        self.assertEqual(LAYER_6_RETRIEVAL_ORDER, plan.retrieval_order)
        self.assertTrue(plan.reviewed_evidence_only)
        self.assertTrue(plan.citations_required_before_storage)
        self.assertTrue(plan.match_specific_claims_require_citations)
        self.assertTrue(plan.generic_knowledge_may_only_frame_after_evidence)
        self.assertTrue(plan.active_or_deleted_sources_excluded_before_ranking)

        self.assertEqual("tenant-1", plan.chat_filters["tenant_id"])
        self.assertEqual("user-1", plan.chat_filters["user_id"])
        self.assertEqual("NA1_123", plan.chat_filters["match_scope_id"])
        self.assertEqual("moment-1", plan.chat_filters["reviewed_moment_id"])
        self.assertTrue(plan.chat_filters["reviewed_evidence_only"])
        self.assertTrue(plan.chat_filters["exclude_active_or_unfinalized"])
        self.assertEqual(("evidence-source-1",), plan.source_filters["source_object_ids"])
        self.assertIsNone(plan.source_filters["source_deleted_at"])
        self.assertTrue(plan.source_filters["model_context_allowed"])

        self.assertEqual(LAYER_6_BOUNDARY_CHECK_IDS, contract.compliance_boundary.check_ids)
        self.assertTrue(contract.compliance_boundary.post_game_only)
        self.assertTrue(contract.compliance_boundary.tenant_isolation_before_ranking)
        self.assertTrue(contract.compliance_boundary.deletion_aware_before_model_context)
        self.assertTrue(contract.compliance_boundary.replay_world_not_player_pov)

    def test_scope_rejects_active_manual_unentitled_and_unscoped_followup(self) -> None:
        with self.assertRaises(ActiveMatchLockoutError):
            build_scope(source_session_state="active")

        with self.assertRaises(ValueError):
            build_scope(subject_is_manual_preview=True)

        with self.assertRaises(ValueError):
            build_scope(subscription_allows_followup=False)

        with self.assertRaises(ValueError):
            build_scope(reviewed_moment_id=" ")

        with self.assertRaises(ValueError):
            build_scope(reviewed_finding_ids=())

        with self.assertRaises(ValueError):
            build_scope(support_labels=("confirmed_from_vod",))

    def test_retrieval_plan_blocks_deleted_and_cross_user_sources_before_ranking(self) -> None:
        deleted_registry = build_registry(lifecycle_status=SourceLifecycleStatus.DELETED)
        with self.assertRaises(SourceLifecycleError):
            build_reviewed_moment_retrieval_plan(
                scope=build_scope(),
                source_lifecycle_registry=deleted_registry,
            )

        cross_user_registry = build_registry(user_id="user-2")
        with self.assertRaises(TenantIsolationError):
            build_reviewed_moment_retrieval_plan(
                scope=build_scope(),
                source_lifecycle_registry=cross_user_registry,
            )

    def test_action_and_plan_reject_broad_or_uncited_chat_surfaces(self) -> None:
        with self.assertRaises(ValueError):
            ReviewedMomentFollowupAction(generic_chat_entrypoint=True)

        with self.assertRaises(ValueError):
            ReviewedMomentFollowupAction(full_history_chat_enabled=True)

        with self.assertRaises(ValueError):
            ReviewedMomentFollowupAction(live_match_entrypoint=True)

        scope = build_scope()
        filters: dict[str, object] = {
            "tenant_id": "tenant-1",
            "user_id": "user-1",
            "match_scope_id": "NA1_123",
            "reviewed_moment_id": "moment-1",
            "reviewed_evidence_only": True,
            "exclude_active_or_unfinalized": True,
        }
        source_filters: dict[str, object] = {
            "source_object_ids": ("evidence-source-1",),
            "source_deleted_at": None,
            "model_context_allowed": True,
        }

        with self.assertRaises(ValueError):
            ReviewedMomentRetrievalPlan(
                scope=scope,
                retrieval_order=("generic_knowledge_labeled_context",),
                chat_filters=filters,
                source_filters=source_filters,
            )

        with self.assertRaises(ValueError):
            ReviewedMomentRetrievalPlan(
                scope=scope,
                retrieval_order=LAYER_6_RETRIEVAL_ORDER,
                chat_filters=filters,
                source_filters=source_filters,
                citations_required_before_storage=False,
            )

    def test_l6_compliance_boundary_tracks_all_cross_cutting_checks(self) -> None:
        self.assertEqual(
            {
                "T-L6-CC-014",
                "T-L6-CC-015",
                "T-L6-CC-016",
                "T-L6-CC-017",
                "T-L6-CC-018",
                "T-L6-CC-019",
                "T-L6-CC-020",
                "T-L6-CC-021",
                "T-L6-CC-022",
                "T-L6-CC-023",
            },
            LAYER_6_BOUNDARY_CHECK_IDS,
        )
        self.assertEqual(
            {
                "vod_confirmed",
                "timeline_supported",
                "local_log_supported",
                "stat_inferred",
                "knowledge_based",
                "limited_data",
            },
            LAYER_6_SUPPORT_LABELS,
        )

        with self.assertRaises(ValueError):
            Layer6ComplianceBoundary(post_game_only=False)

        with self.assertRaises(ValueError):
            Layer6ComplianceBoundary(canonical_support_labels_only=False)
