import unittest
from dataclasses import replace

import pytest

from app.chat_contract import ReviewedSubjectAuthorization
from app.full_history_chat import (
    FULL_HISTORY_CHUNK_SOURCES,
    CoachChatPageContract,
    FullHistoryAnswerCitation,
    FullHistoryAnswerClaim,
    FullHistoryChatMessage,
    FullHistoryChatScope,
    FullHistoryChatThread,
    FullHistoryChunkSource,
    FullHistoryEvidenceScope,
    FullHistoryKnowledgeChunk,
    FullHistoryRetrievalStage,
    FullHistoryScopeKind,
    FullHistoryStructuredAnswer,
    FullHistorySupportLabel,
    FullHistoryTier,
    Layer10ComplianceBoundary,
    build_ask_about_this_game_entrypoint,
    build_ask_about_this_timestamp_entrypoint,
    build_full_history_chat_api_response,
    build_full_history_retrieval_plan,
    delete_full_history_chat_thread,
    evaluate_full_history_generic_knowledge_dominance,
    evaluate_full_history_hidden_information_question,
    evaluate_full_history_teammate_blame_question,
    export_full_history_chat_thread,
    resolve_full_history_chat_scope,
    retrieve_full_history_chunks,
    validate_layer_10_compliance_boundary,
)

pytestmark = [pytest.mark.layer_10, pytest.mark.cc]


class TestLayer10FullHistoryChat(unittest.TestCase):
    def test_chat_thread_and_message_models__T_L10_UT_001(self) -> None:
        thread = FullHistoryChatThread(
            thread_id="thread-1",
            scope=valid_scope(),
            messages=(
                FullHistoryChatMessage(
                    message_id="message-1",
                    thread_id="thread-1",
                    role="user",
                    content="What should I do differently?",
                    tenant_id="tenant-1",
                    user_id="user-1",
                ),
            ),
        )

        self.assertEqual("thread-1", thread.thread_id)
        self.assertTrue(thread.retrieval_enabled)

    def test_knowledge_chunks_cover_required_sources__T_L10_UT_002(self) -> None:
        chunks = tuple(
            valid_chunk(
                chunk_id=f"chunk-{index}",
                source_type=source_type,
                retrieval_stage="generic_champion_knowledge"
                if source_type == "generic_champion_knowledge"
                else "resolved_match_evidence",
                support_label="knowledge_based"
                if source_type == "generic_champion_knowledge"
                else "timeline_supported",
            )
            for index, source_type in enumerate(FULL_HISTORY_CHUNK_SOURCES, start=1)
        )

        self.assertEqual(set(FULL_HISTORY_CHUNK_SOURCES), {chunk.source_type for chunk in chunks})

    def test_scope_resolver_blocks_active_sessions__T_L10_UT_003_and_CC_001(self) -> None:
        scope = valid_scope(scope_kind="reviewed_game")
        plan = build_full_history_retrieval_plan(scope)

        self.assertEqual("tenant-1", plan.filters["tenant_id"])
        self.assertEqual("match-1", plan.filters["match_scope_id"])
        self.assertTrue(plan.scope_resolved_before_retrieval)

        with self.assertRaises(ValueError):
            valid_scope(source_session_state="capturing_in_game")

    def test_retrieval_filters_tenant_source_lifecycle_quality_tier__T_L10_SEC_001(
        self,
    ) -> None:
        scope = valid_scope()
        plan = build_full_history_retrieval_plan(scope)
        allowed = valid_chunk(chunk_id="allowed", rank_score=0.2)
        cross_tenant = replace(allowed, chunk_id="cross", tenant_id="tenant-2")
        deleted = replace(allowed, chunk_id="deleted", source_deleted_at="2026-05-07T00:00:00Z")
        disabled = replace(allowed, chunk_id="disabled", retrieval_allowed=False)
        draft = replace(allowed, chunk_id="draft", quality_status="draft")
        pro_only = replace(allowed, chunk_id="pro-only", subscription_tiers=("pro",))

        result = retrieve_full_history_chunks(
            plan,
            (cross_tenant, deleted, disabled, draft, pro_only, allowed),
        )

        self.assertEqual(("allowed",), tuple(chunk.chunk_id for chunk in result.retrieved_chunks))
        self.assertEqual(
            {"cross", "deleted", "disabled", "draft", "pro-only"},
            set(result.blocked_chunk_ids),
        )
        self.assertTrue(result.filters_applied_before_ranking)

    def test_retrieval_order_prefers_match_then_memory_then_generic__T_L10_UT_004(
        self,
    ) -> None:
        scope = valid_scope(subscription_tier="pro")
        plan = build_full_history_retrieval_plan(scope)
        generic = valid_chunk(
            chunk_id="generic",
            retrieval_stage="generic_champion_knowledge",
            source_type="generic_champion_knowledge",
            support_label="knowledge_based",
            subscription_tiers=("pro",),
            rank_score=999,
        )
        memory = valid_chunk(
            chunk_id="memory",
            retrieval_stage="scoped_recurring_memory",
            source_type="active_mistake_pattern",
            subscription_tiers=("pro",),
            rank_score=500,
        )
        match = valid_chunk(chunk_id="match", subscription_tiers=("pro",), rank_score=1)

        result = retrieve_full_history_chunks(plan, (generic, memory, match))

        self.assertEqual(
            ("resolved_match_evidence", "scoped_recurring_memory", "generic_champion_knowledge"),
            result.retrieval_stage_order,
        )
        self.assertEqual(
            ("match", "memory", "generic"), tuple(c.chunk_id for c in result.retrieved_chunks)
        )

    def test_citation_verifier_runs_before_assistant_storage__T_L10_UT_005(self) -> None:
        result = retrieve_full_history_chunks(
            build_full_history_retrieval_plan(valid_scope()),
            (valid_chunk(),),
        )
        answer = valid_answer(scope=valid_scope(), chunks=result.retrieved_chunks)

        response = build_full_history_chat_api_response(answer=answer, retrieval_result=result)

        self.assertTrue(response.storage_decision.storage_allowed)
        self.assertEqual(("evidence-1",), response.cited_evidence_item_ids)
        response.storage_decision.assert_storage_allowed()

        bad_answer = valid_answer(
            scope=valid_scope(),
            chunks=(replace(valid_chunk(), chunk_id="unretrieved"),),
        )
        bad_response = build_full_history_chat_api_response(
            answer=bad_answer,
            retrieval_result=result,
        )
        self.assertFalse(bad_response.storage_decision.storage_allowed)

    def test_chat_api_exposes_cited_evidence_claims_and_quality__T_L10_IT_001_002(
        self,
    ) -> None:
        result = retrieve_full_history_chunks(
            build_full_history_retrieval_plan(valid_scope()),
            (valid_chunk(),),
        )
        answer = valid_answer(scope=valid_scope(), chunks=result.retrieved_chunks)

        response = build_full_history_chat_api_response(answer=answer, retrieval_result=result)

        self.assertEqual(1, response.claim_count)
        self.assertEqual((), response.quality_checks)
        self.assertTrue(response.answer.known_facts)
        self.assertTrue(response.answer.unknown_limits)

    def test_entry_points_and_coach_chat_page__T_L10_UT_006_007_UX_002(self) -> None:
        game_entrypoint = build_ask_about_this_game_entrypoint(
            report_completed=True,
            published_findings=True,
            tier="core",
        )
        timestamp_entrypoint = build_ask_about_this_timestamp_entrypoint(
            finding_has_vod_source=True,
            tier="pro",
        )
        page = CoachChatPageContract(
            scope_selector_enabled=True,
            evidence_drawer_enabled=True,
            full_history_chat_enabled=True,
        )

        self.assertTrue(game_entrypoint.enabled)
        self.assertTrue(timestamp_entrypoint.enabled)
        self.assertTrue(page.evidence_drawer_enabled)

        blocked_timestamp = build_ask_about_this_timestamp_entrypoint(
            finding_has_vod_source=False,
            tier="pro",
        )
        self.assertEqual("vod_sourced_finding_required", blocked_timestamp.disabled_reason)

    def test_answer_includes_current_habit_and_memory_context__T_L10_UT_008(self) -> None:
        result = retrieve_full_history_chunks(
            build_full_history_retrieval_plan(valid_scope()),
            (valid_chunk(),),
        )
        answer = valid_answer(
            scope=valid_scope(),
            chunks=result.retrieved_chunks,
            current_habit_context="Check wave before river.",
            recurring_mistake_context="Repeated river walks before reset.",
        )

        self.assertTrue(answer.includes_habit_or_memory_context)

    def test_tier_gating_core_followup_and_pro_vod_chat__T_L10_UT_009(self) -> None:
        self.assertTrue(
            build_ask_about_this_game_entrypoint(
                report_completed=True,
                published_findings=True,
                tier="core",
            ).enabled
        )
        self.assertFalse(
            build_ask_about_this_game_entrypoint(
                report_completed=True,
                published_findings=True,
                tier="free",
            ).enabled
        )
        self.assertTrue(
            build_ask_about_this_timestamp_entrypoint(
                finding_has_vod_source=True,
                tier="pro",
            ).enabled
        )
        self.assertFalse(
            build_ask_about_this_timestamp_entrypoint(
                finding_has_vod_source=True,
                tier="core",
            ).enabled
        )

    def test_hidden_information_refusal_and_redirects__T_L10_UT_010_011(self) -> None:
        hidden = evaluate_full_history_hidden_information_question(
            "Did they know where my jungler was without vision?"
        )
        blame = evaluate_full_history_teammate_blame_question("My support inted this fight.")

        self.assertFalse(hidden.allowed)
        self.assertTrue(hidden.refusal_required)
        self.assertTrue(blame.redirect_required)

    def test_generic_knowledge_cannot_dominate_answers__T_L10_UT_011(self) -> None:
        scope = valid_scope(subscription_tier="pro")
        plan = build_full_history_retrieval_plan(scope)
        match = valid_chunk(chunk_id="match", subscription_tiers=("pro",))
        generic = valid_chunk(
            chunk_id="generic",
            source_type="generic_champion_knowledge",
            retrieval_stage="generic_champion_knowledge",
            support_label="knowledge_based",
            subscription_tiers=("pro",),
        )
        result = retrieve_full_history_chunks(plan, (generic, match))
        answer = FullHistoryStructuredAnswer(
            answer_id="answer-1",
            scope=scope,
            direct_answer="The reviewed fight matters more than generic matchup advice.",
            claims=(
                FullHistoryAnswerClaim(
                    claim_id="claim-1",
                    text="The match evidence shows the missed reset timing.",
                    knowledge_state="known",
                    citations=(FullHistoryAnswerCitation.from_chunk(match),),
                    limits=(),
                ),
                FullHistoryAnswerClaim(
                    claim_id="claim-2",
                    text="Generic ADC lane rules are only framing context.",
                    knowledge_state="known",
                    citations=(FullHistoryAnswerCitation.from_chunk(generic),),
                    limits=(),
                ),
            ),
            known_facts=("reset was delayed",),
            inferred_interpretations=("generic matchup advice is secondary",),
            unknown_limits=("comms are unknown",),
        )

        self.assertFalse(
            evaluate_full_history_generic_knowledge_dominance(
                answer=answer,
                retrieval_result=result,
            ).allowed
        )

    def test_source_deletion_aware_retrieval__T_L10_SEC_002(self) -> None:
        deleted = valid_chunk(chunk_id="deleted", source_deleted_at="2026-05-07T00:00:00Z")
        result = retrieve_full_history_chunks(
            build_full_history_retrieval_plan(valid_scope()),
            (deleted,),
        )

        self.assertEqual(("deleted",), result.blocked_chunk_ids)
        self.assertEqual("source_retrieval_disabled", result.quality_checks[0]["error_code"])

    def test_chat_thread_export_and_deletion__T_L10_SEC_003(self) -> None:
        thread = FullHistoryChatThread(
            thread_id="thread-1",
            scope=valid_scope(),
            messages=(
                FullHistoryChatMessage(
                    message_id="message-1",
                    thread_id="thread-1",
                    role="assistant",
                    content="The reset timing was the key issue.",
                    tenant_id="tenant-1",
                    user_id="user-1",
                    cited_evidence_item_ids=("evidence-1",),
                ),
            ),
        )

        export = export_full_history_chat_thread(thread)
        deletion = delete_full_history_chat_thread(thread)

        self.assertEqual(("evidence-1",), export["evidence_item_ids"])
        self.assertTrue(deletion.retrieval_disabled)
        self.assertTrue(deletion.model_context_disabled)

    def test_per_answer_known_inferred_unknown_limits__T_L10_UT_012(self) -> None:
        result = retrieve_full_history_chunks(
            build_full_history_retrieval_plan(valid_scope()),
            (valid_chunk(),),
        )

        answer = valid_answer(scope=valid_scope(), chunks=result.retrieved_chunks)

        self.assertEqual(("dragon spawned before the fight",), answer.known_facts)
        self.assertEqual(
            ("tempo likely worsened after the late reset",), answer.inferred_interpretations
        )
        self.assertEqual(("team comms are unavailable",), answer.unknown_limits)

    def test_l10_compliance_boundary_rows__T_L10_CC_002_to_011(self) -> None:
        self.assertEqual((), validate_layer_10_compliance_boundary(Layer10ComplianceBoundary()))

        broken = Layer10ComplianceBoundary(
            post_game_only=False,
            no_client_side_secrets=False,
            tenant_isolation_before_ranking=False,
            deletion_aware_before_model_context=False,
            manual_preview_private_chat_blocked=False,
            active_match_lockout_before_retrieval=False,
            evidence_spine_required=False,
            canonical_support_labels_only=False,
            quality_gates_block_storage=False,
            replay_world_vod_not_player_pov=False,
        )
        rows = validate_layer_10_compliance_boundary(broken)

        self.assertEqual(
            {
                "T-L10-CC-002",
                "T-L10-CC-003",
                "T-L10-CC-004",
                "T-L10-CC-005",
                "T-L10-CC-006",
                "T-L10-CC-007",
                "T-L10-CC-008",
                "T-L10-CC-009",
                "T-L10-CC-010",
                "T-L10-CC-011",
            },
            {row["check_id"] for row in rows},
        )

    def test_l10_vertical_slice_smoke__T_L10_UX_001_and_E2E_001(self) -> None:
        scope = valid_scope(subscription_tier="pro")
        chunks = (
            valid_chunk(chunk_id="match", subscription_tiers=("pro",)),
            valid_chunk(
                chunk_id="memory",
                source_type="active_mistake_pattern",
                retrieval_stage="scoped_recurring_memory",
                support_label="stat_inferred",
                subscription_tiers=("pro",),
            ),
        )
        result = retrieve_full_history_chunks(build_full_history_retrieval_plan(scope), chunks)
        answer = valid_answer(
            scope=scope,
            chunks=result.retrieved_chunks,
            current_habit_context="Check wave before river.",
            recurring_mistake_context="This mistake repeated in two reviewed games.",
        )
        response = build_full_history_chat_api_response(answer=answer, retrieval_result=result)

        self.assertTrue(response.storage_decision.storage_allowed)
        self.assertTrue(response.answer.includes_habit_or_memory_context)
        self.assertEqual(
            ("resolved_match_evidence", "scoped_recurring_memory"), result.retrieval_stage_order
        )


def valid_scope(
    *,
    source_session_state: str = "published",
    subscription_tier: FullHistoryTier = "core",
    scope_kind: FullHistoryScopeKind = "reviewed_game",
) -> FullHistoryChatScope:
    return resolve_full_history_chat_scope(
        tenant_id="tenant-1",
        user_id="user-1",
        subject_authorization=ReviewedSubjectAuthorization.verified_account(
            subject_id="subject-1",
        ),
        source_session_id="session-1",
        source_session_state=source_session_state,
        match_id="match-1",
        source_object_ids=("source-1",),
        subscription_tier=subscription_tier,
        scope_kind=scope_kind,
        timestamp_seconds=1230 if scope_kind == "reviewed_timestamp" else None,
    )


def valid_chunk(
    *,
    chunk_id: str = "chunk-1",
    source_type: FullHistoryChunkSource = "coaching_finding",
    retrieval_stage: FullHistoryRetrievalStage = "resolved_match_evidence",
    support_label: FullHistorySupportLabel = "timeline_supported",
    evidence_scope: FullHistoryEvidenceScope = "timeline",
    rank_score: float = 0.0,
    source_deleted_at: str | None = None,
    retrieval_allowed: bool = True,
    quality_status: str = "published",
    tenant_id: str = "tenant-1",
    subscription_tiers: tuple[FullHistoryTier, ...] = ("core", "pro"),
) -> FullHistoryKnowledgeChunk:
    return FullHistoryKnowledgeChunk(
        chunk_id=chunk_id,
        source_type=source_type,
        retrieval_stage=retrieval_stage,
        tenant_id=tenant_id,
        user_id="user-1",
        match_id="match-1",
        source_object_id="source-1",
        evidence_item_id="evidence-1",
        finding_id="finding-1",
        support_label=support_label,
        evidence_scope=evidence_scope,
        rank_score=rank_score,
        source_deleted_at=source_deleted_at,
        retrieval_allowed=retrieval_allowed,
        quality_status=quality_status,
        subscription_tiers=subscription_tiers,
    )


def valid_answer(
    *,
    scope: FullHistoryChatScope,
    chunks: tuple[FullHistoryKnowledgeChunk, ...],
    current_habit_context: str | None = None,
    recurring_mistake_context: str | None = None,
) -> FullHistoryStructuredAnswer:
    return FullHistoryStructuredAnswer(
        answer_id="answer-1",
        scope=scope,
        direct_answer="The decisive issue was walking into river before fixing the wave.",
        claims=(
            FullHistoryAnswerClaim(
                claim_id="claim-1",
                text="The reviewed evidence shows the late river walk.",
                knowledge_state="inferred",
                citations=(FullHistoryAnswerCitation.from_chunk(chunks[0]),),
                limits=("camera state is unknown",),
            ),
        ),
        known_facts=("dragon spawned before the fight",),
        inferred_interpretations=("tempo likely worsened after the late reset",),
        unknown_limits=("team comms are unavailable",),
        current_habit_context=current_habit_context,
        recurring_mistake_context=recurring_mistake_context,
    )
