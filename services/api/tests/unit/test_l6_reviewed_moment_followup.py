import unittest
from typing import Any

import pytest

from app.active_match_lockout import ActiveMatchLockoutError
from app.chat_contract import (
    LAYER_6_BOUNDARY_CHECK_IDS,
    LAYER_6_RETRIEVAL_ORDER,
    LAYER_6_SUPPORT_LABELS,
    Layer6ComplianceBoundary,
    ReviewedMomentFollowupAction,
    ReviewedMomentRetrievalPlan,
    ReviewedMomentSelection,
    build_reviewed_moment_followup_scope,
    build_reviewed_moment_retrieval_plan,
    create_reviewed_moment_followup_contract,
    resolve_reviewed_moment_followup_scope,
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


class TestLayer6ReviewedMomentFollowup(unittest.TestCase):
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
