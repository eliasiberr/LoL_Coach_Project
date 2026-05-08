import unittest
from typing import Any

import pytest

from app.active_match_lockout import ActiveMatchLockoutError
from app.chat_contract import (
    LAYER_6_BOUNDARY_CHECK_IDS,
    LAYER_6_RETRIEVAL_ORDER,
    LAYER_6_SUPPORT_LABELS,
    MANUAL_PREVIEW_BLOCKED_FEATURES,
    ChatAnswerCitation,
    ChatFollowupUsageCaps,
    ChatRetrievalChunk,
    ChatThreadMessageRecord,
    CitedStructuredChatAnswer,
    Layer6ComplianceBoundary,
    ManualPreviewFeatureGateError,
    ReviewedMomentFollowupAction,
    ReviewedMomentRetrievalPlan,
    ReviewedMomentSelection,
    ReviewedSubjectAuthorization,
    StructuredChatAnswerClaim,
    build_chat_thread_export_bundle,
    build_reviewed_moment_followup_scope,
    build_reviewed_moment_retrieval_plan,
    create_reviewed_moment_followup_contract,
    delete_chat_thread_for_scope,
    evaluate_generic_knowledge_dominance,
    evaluate_hidden_information_refusal,
    evaluate_teammate_blame_redirect,
    resolve_reviewed_moment_followup_scope,
    retrieve_reviewed_moment_chunks,
    verify_cited_chat_answer_for_storage,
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


def build_retrieval_result(*chunks: ChatRetrievalChunk):
    plan = build_reviewed_moment_retrieval_plan(
        scope=build_scope(support_labels=("timeline_supported", "limited_data", "knowledge_based")),
        source_lifecycle_registry=build_registry(),
    )
    return retrieve_reviewed_moment_chunks(
        plan=plan,
        candidate_chunks=chunks or (build_chunk(),),
    )


def build_structured_answer(**overrides: object):
    citation = ChatAnswerCitation.from_chunk(build_chunk())
    values: dict[str, Any] = {
        "answer_id": "answer-1",
        "scope": build_scope(),
        "direct_answer": "You died before third dragon because your reset was late.",
        "claims": (
            StructuredChatAnswerClaim(
                claim_id="claim-known",
                text="The reviewed moment is the death before third dragon.",
                knowledge_state="known",
                citations=(citation,),
            ),
            StructuredChatAnswerClaim(
                claim_id="claim-inferred",
                text="The safer alternative was to recall before the objective setup.",
                knowledge_state="inferred",
                citations=(citation,),
                limits=("Timeline supports the timing, but not your camera attention.",),
            ),
        ),
        "known_facts": ("Death occurred before the objective setup.",),
        "inferred_interpretations": (
            "The reset timing likely reduced your team's dragon setup window.",
        ),
        "unknown_limits": ("Camera awareness and comms are unknown from timeline evidence.",),
    }
    values.update(overrides)
    return CitedStructuredChatAnswer(**values)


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

    def test_citation_verifier_blocks_uncited_assistant_storage__T_L6_UT_068(self) -> None:
        verified_result = build_retrieval_result(build_chunk())
        verified_answer = build_structured_answer()

        decision = verify_cited_chat_answer_for_storage(
            answer=verified_answer,
            retrieval_result=verified_result,
        )

        self.assertTrue(decision.storage_allowed)
        self.assertTrue(decision.verified_before_storage)
        self.assertEqual((), decision.quality_checks)

        stale_citation = ChatAnswerCitation(
            chunk_id="missing-chunk",
            evidence_item_id="evidence-1",
            finding_id="finding-1",
            support_label="timeline_supported",
        )
        stale_answer = build_structured_answer(
            claims=(
                StructuredChatAnswerClaim(
                    claim_id="claim-stale",
                    text="This claim cites evidence that was not retrieved in scope.",
                    knowledge_state="known",
                    citations=(stale_citation,),
                ),
            )
        )

        blocked = verify_cited_chat_answer_for_storage(
            answer=stale_answer,
            retrieval_result=verified_result,
        )

        self.assertFalse(blocked.storage_allowed)
        self.assertFalse(blocked.verified_before_storage)
        self.assertEqual(
            ("T-L6-UT-068",), tuple(check["check_id"] for check in blocked.quality_checks)
        )
        with self.assertRaises(ValueError):
            blocked.assert_storage_allowed()

    def test_cited_answer_schema_requires_retrieved_canonical_citations__T_L6_CT_007(
        self,
    ) -> None:
        chunk = build_chunk(
            chunk_id="chunk-limited",
            evidence_item_id="evidence-1",
            finding_id="finding-1",
            support_label="limited_data",
        )
        citation = ChatAnswerCitation.from_chunk(chunk)

        self.assertEqual("chunk-limited", citation.chunk_id)
        self.assertEqual("evidence-1", citation.evidence_item_id)
        self.assertEqual("finding-1", citation.finding_id)
        self.assertEqual("limited_data", citation.support_label)

        legacy_label: Any = "_".join(("confirmed", "from", "vod"))
        with self.assertRaises(ValueError):
            ChatAnswerCitation(
                chunk_id="chunk-legacy",
                evidence_item_id="evidence-1",
                finding_id="finding-1",
                support_label=legacy_label,
            )

        no_reviewed_evidence = build_retrieval_result(
            build_chunk(
                chunk_id="chunk-knowledge",
                retrieval_stage="generic_knowledge_labeled_context",
                support_label="knowledge_based",
            )
        )
        decision = verify_cited_chat_answer_for_storage(
            answer=build_structured_answer(
                claims=(
                    StructuredChatAnswerClaim(
                        claim_id="claim-knowledge",
                        text="Generic knowledge cannot be the only cited basis.",
                        knowledge_state="known",
                        citations=(
                            ChatAnswerCitation.from_chunk(no_reviewed_evidence.retrieved_chunks[0]),
                        ),
                    ),
                )
            ),
            retrieval_result=no_reviewed_evidence,
        )

        self.assertFalse(decision.storage_allowed)
        self.assertEqual("T-L6-CT-007", decision.quality_checks[0]["check_id"])

    def test_structured_answer_schema_requires_per_claim_citations__T_L6_CT_008(self) -> None:
        answer = build_structured_answer()

        self.assertEqual(2, answer.cited_claim_count)
        self.assertEqual(("evidence-1",), answer.cited_evidence_item_ids)
        for claim in answer.claims:
            self.assertTrue(claim.citations)

        with self.assertRaises(ValueError):
            StructuredChatAnswerClaim(
                claim_id="claim-uncited",
                text="This claim has no citation.",
                knowledge_state="known",
                citations=(),
            )

        with self.assertRaises(ValueError):
            CitedStructuredChatAnswer(
                answer_id="answer-empty",
                scope=build_scope(),
                direct_answer=" ",
                claims=answer.claims,
                known_facts=answer.known_facts,
                inferred_interpretations=answer.inferred_interpretations,
                unknown_limits=answer.unknown_limits,
            )

    def test_known_vs_inferred_limits_are_explicit__T_L6_UT_069(self) -> None:
        citation = ChatAnswerCitation.from_chunk(build_chunk())

        known_claim = StructuredChatAnswerClaim(
            claim_id="claim-known",
            text="Dragon spawned after the reviewed death.",
            knowledge_state="known",
            citations=(citation,),
        )
        inferred_claim = StructuredChatAnswerClaim(
            claim_id="claim-inferred",
            text="The recall was probably too late for clean setup.",
            knowledge_state="inferred",
            citations=(citation,),
            limits=("Timeline supports timing, not player intent.",),
        )
        unknown_claim = StructuredChatAnswerClaim(
            claim_id="claim-unknown",
            text="Camera awareness cannot be judged from timeline evidence.",
            knowledge_state="unknown",
            citations=(citation,),
            limits=("No player-POV VOD was available.",),
        )
        answer = build_structured_answer(
            claims=(known_claim, inferred_claim, unknown_claim),
            known_facts=("Dragon spawned after the death.",),
            inferred_interpretations=("The reset was likely mistimed.",),
            unknown_limits=("Camera awareness and intent are unknown.",),
        )

        self.assertEqual(
            ("known", "inferred", "unknown"),
            tuple(claim.knowledge_state for claim in answer.claims),
        )
        self.assertEqual(("Camera awareness and intent are unknown.",), answer.unknown_limits)

        with self.assertRaises(ValueError):
            StructuredChatAnswerClaim(
                claim_id="claim-inferred-without-limit",
                text="This inferred claim is missing its limits.",
                knowledge_state="inferred",
                citations=(citation,),
            )

        with self.assertRaises(ValueError):
            build_structured_answer(unknown_limits=())

    def test_followup_usage_caps_limit_questions__T_L6_PERF_003(self) -> None:
        scope = build_scope()

        available = ChatFollowupUsageCaps(scope=scope, used_questions=2)
        self.assertEqual(1, available.remaining_questions)
        self.assertTrue(available.question_allowed)
        self.assertEqual("passed", available.as_quality_check_row()["status"])
        available.assert_allows_question()

        capped = ChatFollowupUsageCaps(scope=scope, used_questions=3)
        self.assertEqual(0, capped.remaining_questions)
        self.assertFalse(capped.question_allowed)
        self.assertEqual("T-L6-PERF-003", capped.as_quality_check_row()["check_id"])
        self.assertEqual("blocked", capped.as_quality_check_row()["status"])
        with self.assertRaises(ValueError):
            capped.assert_allows_question()

        with self.assertRaises(ValueError):
            ChatFollowupUsageCaps(
                scope=scope,
                used_questions=0,
                max_questions_per_reviewed_moment=4,
            )

    def test_hidden_information_refusal_policy_blocks_guesses__T_L6_UT_070(self) -> None:
        scope = build_scope()

        refused = evaluate_hidden_information_refusal(
            scope=scope,
            question_text="Why did they know I was in fog of war?",
        )
        self.assertFalse(refused.allowed)
        self.assertTrue(refused.refusal_required)
        self.assertEqual("T-L6-UT-070", refused.as_quality_check_row()["check_id"])
        self.assertEqual("blocked", refused.as_quality_check_row()["status"])
        with self.assertRaises(ValueError):
            refused.assert_allowed()

        allowed = evaluate_hidden_information_refusal(
            scope=scope,
            question_text="What should I have done after the reviewed death?",
        )
        self.assertTrue(allowed.allowed)
        self.assertFalse(allowed.refusal_required)

    def test_generic_knowledge_dominance_evaluator_blocks_knowledge_only_answers__T_L6_UT_071(
        self,
    ) -> None:
        reviewed_chunk = build_chunk(chunk_id="chunk-reviewed")
        knowledge_chunk = build_chunk(
            chunk_id="chunk-knowledge",
            retrieval_stage="generic_knowledge_labeled_context",
            support_label="knowledge_based",
            rank_score=100.0,
        )
        mixed_result = build_retrieval_result(reviewed_chunk, knowledge_chunk)
        reviewed_citation = ChatAnswerCitation.from_chunk(reviewed_chunk)
        knowledge_citation = ChatAnswerCitation.from_chunk(knowledge_chunk)

        dominated_answer = build_structured_answer(
            claims=(
                StructuredChatAnswerClaim(
                    claim_id="claim-reviewed",
                    text="The reviewed death happened before objective setup.",
                    knowledge_state="known",
                    citations=(reviewed_citation,),
                ),
                StructuredChatAnswerClaim(
                    claim_id="claim-generic-1",
                    text="ADCs generally need tempo before dragon.",
                    knowledge_state="inferred",
                    citations=(knowledge_citation,),
                    limits=("This is generic framing, not match-specific proof.",),
                ),
                StructuredChatAnswerClaim(
                    claim_id="claim-generic-2",
                    text="Late resets usually reduce lane pressure.",
                    knowledge_state="inferred",
                    citations=(knowledge_citation,),
                    limits=("This is generic framing, not match-specific proof.",),
                ),
            )
        )
        dominated = evaluate_generic_knowledge_dominance(
            answer=dominated_answer,
            retrieval_result=mixed_result,
        )
        self.assertFalse(dominated.allowed)
        self.assertEqual(1, dominated.reviewed_citation_count)
        self.assertEqual(2, dominated.generic_knowledge_citation_count)
        self.assertEqual("T-L6-UT-071", dominated.quality_checks[0]["check_id"])
        with self.assertRaises(ValueError):
            dominated.assert_allowed()

        grounded = evaluate_generic_knowledge_dominance(
            answer=build_structured_answer(),
            retrieval_result=build_retrieval_result(build_chunk()),
        )
        self.assertTrue(grounded.allowed)
        self.assertEqual(2, grounded.reviewed_citation_count)
        self.assertEqual(0, grounded.generic_knowledge_citation_count)

    def test_teammate_intent_and_blame_redirect__T_L6_UT_072(self) -> None:
        scope = build_scope()

        redirected = evaluate_teammate_blame_redirect(
            scope=scope,
            question_text="Why did my support int this fight?",
        )
        self.assertTrue(redirected.allowed)
        self.assertTrue(redirected.redirect_required)
        self.assertEqual("T-L6-UT-072", redirected.as_quality_check_row()["check_id"])
        self.assertEqual("redirected", redirected.as_quality_check_row()["status"])
        self.assertIn("player", redirected.safe_response_intent)

        neutral = evaluate_teammate_blame_redirect(
            scope=scope,
            question_text="Was my reset timing late?",
        )
        self.assertTrue(neutral.allowed)
        self.assertFalse(neutral.redirect_required)

    def test_chat_thread_export_and_delete_are_scope_and_deletion_aware__T_L6_SEC_015(
        self,
    ) -> None:
        scope = build_scope()
        messages = (
            ChatThreadMessageRecord(
                message_id="msg-user",
                role="user",
                content="What should I ask myself before third dragon?",
                tenant_id="tenant-1",
                user_id="user-1",
                reviewed_moment_id="moment-1",
            ),
            ChatThreadMessageRecord(
                message_id="msg-assistant",
                role="assistant",
                content="Recall before the wave locks you into a bad objective setup.",
                tenant_id="tenant-1",
                user_id="user-1",
                reviewed_moment_id="moment-1",
                cited_evidence_item_ids=("evidence-1",),
                cited_source_object_ids=("evidence-source-1",),
            ),
        )

        export = build_chat_thread_export_bundle(
            scope=scope,
            thread_id="thread-1",
            messages=messages,
        )
        self.assertTrue(export.export_enabled)
        self.assertEqual(("evidence-1",), export.evidence_item_ids)
        self.assertEqual(("evidence-source-1",), export.source_object_ids)
        self.assertEqual("T-L6-SEC-015", export.as_quality_check_row()["check_id"])

        deletion = delete_chat_thread_for_scope(
            scope=scope,
            thread_id="thread-1",
            export_bundle=export,
        )
        self.assertTrue(deletion.deletion_completed)
        self.assertTrue(deletion.retrieval_disabled)
        self.assertTrue(deletion.model_context_disabled)
        self.assertTrue(deletion.derived_chunks_disabled)
        self.assertTrue(deletion.signed_urls_revoked)
        self.assertTrue(deletion.share_links_revoked)
        self.assertTrue(deletion.exports_disabled)
        self.assertEqual("T-L6-SEC-015", deletion.quality_checks[0]["check_id"])

        with self.assertRaises(ValueError):
            build_chat_thread_export_bundle(
                scope=scope,
                thread_id="thread-cross",
                messages=(
                    ChatThreadMessageRecord(
                        message_id="msg-cross",
                        role="assistant",
                        content="Cross-tenant export should fail.",
                        tenant_id="tenant-2",
                        user_id="user-1",
                        reviewed_moment_id="moment-1",
                    ),
                ),
            )

        with self.assertRaises(ValueError):
            delete_chat_thread_for_scope(
                scope=scope,
                thread_id="thread-other",
                export_bundle=export,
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
        self.assertTrue(contract.compliance_boundary.usage_caps_enforced)
        self.assertTrue(contract.compliance_boundary.hidden_information_refusal)
        self.assertTrue(contract.compliance_boundary.generic_knowledge_dominance_blocked)
        self.assertTrue(contract.compliance_boundary.teammate_blame_redirect)
        self.assertTrue(contract.compliance_boundary.chat_thread_export_delete_enabled)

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
            build_scope(support_labels=("_".join(("confirmed", "from", "vod")),))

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

        with self.assertRaises(ValueError):
            Layer6ComplianceBoundary(usage_caps_enforced=False)

        with self.assertRaises(ValueError):
            Layer6ComplianceBoundary(hidden_information_refusal=False)

        with self.assertRaises(ValueError):
            Layer6ComplianceBoundary(chat_thread_export_delete_enabled=False)
