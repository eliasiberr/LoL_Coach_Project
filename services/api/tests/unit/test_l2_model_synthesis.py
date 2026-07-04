import json
import tempfile
import unittest
from collections.abc import Sequence
from pathlib import Path
from typing import cast

import pytest
from workers.coach_card_synthesis import (
    KNOWLEDGE_BASED_OUTPUT_SECTIONS,
    TERM_GATE_EXEMPT_OUTPUT_SECTIONS,
    build_coach_card_synthesis_envelope_v9,
)
from workers.openai_contract import (
    OpenAICassette,
    OpenAICassetteReplayProvider,
    OpenAICostMetadata,
    OpenAIProviderResponse,
    OpenAIResponsesEnvelope,
    cassette_path_for_envelope,
)

from app.coach_notebook import build_coach_minute_notebook
from app.model_synthesis import (
    MODEL_SYNTHESIS_ADVICE_LIMIT,
    MODEL_SYNTHESIS_KNOWLEDGE_LIMIT,
    ModelSynthesisOutcome,
    build_model_synthesis_report_section,
    build_timeline_synthesis_input_v5,
    build_timeline_synthesis_input_v6,
    generate_model_coach_card_payload,
    resolve_coach_synthesis_provider,
    review_window_label,
)
from app.riot import (
    DerivedMatchCandidate,
    ReviewedMomentContextNote,
    TimelineCandidateClaim,
    generate_l2_reviewed_moment_context_notes,
    generate_timeline_candidate_claims,
    synthesize_timeline_coach_card_report,
)
from app.settings import ApiSettings
from tests.unit.test_l2_timeline_candidate_claims import (
    derived_candidate,
    match_detail_payload,
    timeline_payload,
)

pytestmark = pytest.mark.layer_2


def _validated_claims(
    candidate: DerivedMatchCandidate,
) -> tuple[TimelineCandidateClaim, ...]:
    generated = generate_timeline_candidate_claims(
        tenant_id="tenant-1",
        user_id="user-1",
        candidate=candidate,
    )
    assert generated.status == "candidate_claims_validated"
    return generated.candidate_claims


def _context_notes(
    candidate: DerivedMatchCandidate,
) -> tuple[ReviewedMomentContextNote, ...]:
    return generate_l2_reviewed_moment_context_notes(
        tenant_id="tenant-1",
        user_id="user-1",
        candidate=candidate,
        match_detail_payload=match_detail_payload(),
    ).notes


def _minute_notebook() -> dict[str, object]:
    return build_coach_minute_notebook(
        match_detail_payload=match_detail_payload(),
        timeline_payload=timeline_payload(),
        subject_puuid="subject-puuid",
    )


def _cited_model_payload(claims: Sequence[TimelineCandidateClaim]) -> dict[str, object]:
    primary = next(claim for claim in claims if claim.claim_role == "primary_improvement")
    positive = next(claim for claim in claims if claim.claim_role == "positive_behavior")
    return {
        "minute_notes": [
            {
                "minute": 10,
                "timestamp": "10:20",
                "category": "death",
                "severity": "major",
                "observation": primary.claim_text,
                "why_it_matters": " ".join(primary.inferred) or primary.confidence_reason,
                "better_play": "Next game, hold position until the objective timing resolves.",
                "expected_outcome": "The reviewed pattern stops repeating in the same window.",
            }
        ],
        "game_deciding_moment": {
            "timestamp": "10:20-11:10",
            "title": primary.claim_text,
            "what_happened": primary.claim_text,
            "why_it_mattered": " ".join(primary.inferred) or primary.confidence_reason,
            "better_play": primary.claim_text,
        },
        "coach_verdict": primary.claim_text,
        "game_summary": f"{primary.claim_text} {positive.claim_text}",
        "top_priorities": [
            {
                "title": "Convert the reviewed pattern into a checkpoint",
                "why": primary.claim_text,
                "how_to_practice": "Track the pattern across the next three ranked games.",
            }
        ],
        "laning_review": {
            "matchup_dynamic": "General matchup read for the reviewed lane pairing.",
            "early_game_plan": "The optimal early plan for the reviewed role and matchup.",
            "how_you_played_it": primary.claim_text,
            "biggest_laning_fix": "Laning-phase guidance anchored to the reviewed pattern above.",
        },
        "mid_late_review": "Mid and late game guidance anchored to the reviewed pattern above.",
        "role_specific_review": {
            "focus": "Income, resets and objective timing",
            "notes": ["Time resets to objective spawns instead of fighting under-resourced."],
        },
        "matchup_guidance": "General guidance: track lane threat before committing.",
        "build_guidance": "General guidance: buy toward your next damage or survivability spike.",
        "positive_notes": [positive.claim_text],
        "primary_improvement": primary.claim_text,
        "next_game_habit": primary.repeatable_cue or primary.claim_text,
        "knowledge_based_notes": ["Objective setup usually begins well before the spawn timer."],
        "evidence_refs": [ref.evidence_item_id for ref in primary.evidence_refs],
    }


class BuildTimelineSynthesisInputTests(unittest.TestCase):
    def test_input_carries_role_rank_depth_and_claims(self) -> None:
        candidate = derived_candidate(
            rank_tier="diamond",
            rank_context_source="verified_riot_ranked_tier",
        )
        claims = _validated_claims(candidate)
        notes = _context_notes(candidate)
        synthesis_input = build_timeline_synthesis_input_v5(
            candidate=candidate,
            claims=claims,
            minute_notebook=_minute_notebook(),
            context_notes=notes,
        )
        self.assertEqual(synthesis_input["rank_band"], "diamond_master")
        self.assertEqual(synthesis_input["rank_context_source"], "verified_riot_ranked_tier")
        self.assertEqual(
            synthesis_input["coaching_depth"],
            "high_precision_tempo_information_execution",
        )
        self.assertIn(synthesis_input["role"], {"top", "jungle", "mid", "adc", "support"})
        claim_payloads = cast(list[dict[str, object]], synthesis_input["candidate_claims"])
        evidence_payloads = cast(list[dict[str, object]], synthesis_input["evidence_items"])
        self.assertGreaterEqual(len(claim_payloads), 2)
        self.assertGreaterEqual(len(evidence_payloads), 1)
        self.assertTrue(synthesis_input["role_taxonomy_key"])
        self.assertTrue(synthesis_input["habit_pattern_key"])
        first_claim = claim_payloads[0]
        self.assertIn("known", first_claim)
        self.assertIn("unknown", first_claim)
        self.assertIn("evidence_refs", first_claim)

    def test_input_carries_minute_notebook_and_match_context(self) -> None:
        candidate = derived_candidate()
        claims = _validated_claims(candidate)
        synthesis_input = build_timeline_synthesis_input_v5(
            candidate=candidate,
            claims=claims,
            minute_notebook=_minute_notebook(),
        )
        notebook = cast(dict[str, object], synthesis_input["minute_notebook"])
        self.assertEqual(notebook["status"], "built")
        minutes = cast(list[dict[str, object]], notebook["minutes"])
        # 1800s game -> 30 buckets covering 0:00 to game end.
        self.assertEqual(len(minutes), 30)
        self.assertEqual(minutes[0]["minute"], 0)
        match_context = cast(dict[str, object], synthesis_input["match_context"])
        self.assertEqual(match_context["duration_seconds"], 1800)
        self.assertEqual(match_context["result"], "loss")

    def test_input_carries_chronological_timeline_windows(self) -> None:
        candidate = derived_candidate()
        claims = _validated_claims(candidate)
        synthesis_input = build_timeline_synthesis_input_v5(
            candidate=candidate,
            claims=claims,
            minute_notebook=_minute_notebook(),
        )
        timeline_windows = cast(list[dict[str, object]], synthesis_input["timeline_windows"])
        self.assertGreaterEqual(len(timeline_windows), 1)
        start_values = [cast(int, entry["start_ms"]) for entry in timeline_windows]
        self.assertEqual(start_values, sorted(start_values))
        for entry in timeline_windows:
            self.assertIn("entry_id", entry)
            self.assertRegex(cast(str, entry["timestamp"]), r"^\d{2}:\d{2}-\d{2}:\d{2}$")
            self.assertIn("evidence_summary", entry)
            self.assertIn("window_type", entry)
        selected_flags = [entry["selected_reviewed_moment"] for entry in timeline_windows]
        self.assertEqual(selected_flags.count(True), 1)

    def test_window_label_formats_start_end_and_type(self) -> None:
        candidate = derived_candidate()
        window = candidate.derived_result.review_windows[0]
        label = review_window_label(window)
        self.assertRegex(label, r"^\d{2}:\d{2}-\d{2}:\d{2} .+")


class MinuteNotebookExtractionTests(unittest.TestCase):
    def test_notebook_covers_every_minute_from_zero(self) -> None:
        notebook = _minute_notebook()
        minutes = cast(list[dict[str, object]], notebook["minutes"])
        self.assertEqual([entry["minute"] for entry in minutes], list(range(30)))
        self.assertEqual(minutes[0]["label"], "0:00–1:00")

    def test_notebook_records_death_and_objective_facts(self) -> None:
        notebook = _minute_notebook()
        minutes = cast(list[dict[str, object]], notebook["minutes"])
        death_facts = " ".join(
            cast(str, fact["text"])
            for fact in cast(list[dict[str, object]], minutes[10]["facts"])
        )
        self.assertIn("Died to KaiSa", death_facts)
        objective_facts = " ".join(
            cast(str, fact["text"])
            for fact in cast(list[dict[str, object]], minutes[11]["facts"])
        )
        self.assertIn("dragon", objective_facts)

    def test_notebook_patterns_summarize_deaths_and_objectives(self) -> None:
        notebook = _minute_notebook()
        patterns = cast(dict[str, dict[str, object]], notebook["patterns"])
        self.assertIn("deaths", patterns)
        self.assertIn("1 death(s) total", cast(str, patterns["deaths"]["summary"]))
        self.assertIn("objectives", patterns)
        self.assertIn("kill_participation", patterns)

    def test_notebook_is_fail_soft_for_unknown_subject(self) -> None:
        notebook = build_coach_minute_notebook(
            match_detail_payload=match_detail_payload(),
            timeline_payload=timeline_payload(),
            subject_puuid="missing-puuid",
        )
        self.assertEqual(notebook["status"], "subject_not_found")
        self.assertEqual(notebook["minutes"], [])


class ResolveProviderTests(unittest.TestCase):
    def test_disabled_synthesis_reports_reason(self) -> None:
        unused_marker = "unused" + "-test-marker"
        provider, kind, reason = resolve_coach_synthesis_provider(
            ApiSettings(
                coach_model_synthesis_enabled=False,
                openai_api_key=unused_marker,
            )
        )
        self.assertIsNone(provider)
        self.assertIsNone(kind)
        self.assertEqual(reason, "model_synthesis_disabled")

    def test_missing_key_reports_reason(self) -> None:
        provider, _kind, reason = resolve_coach_synthesis_provider(
            ApiSettings(openai_api_key=None, openai_cassette_dir=None)
        )
        self.assertIsNone(provider)
        self.assertEqual(reason, "openai_api_key_missing")

    def test_cassette_dir_selects_replay_provider(self) -> None:
        provider, kind, reason = resolve_coach_synthesis_provider(
            ApiSettings(openai_cassette_dir="/tmp/cassettes", openai_api_key=None)
        )
        self.assertIsInstance(provider, OpenAICassetteReplayProvider)
        self.assertEqual(kind, "cassette_replay")
        self.assertIsNone(reason)


class GenerateModelCoachCardPayloadTests(unittest.TestCase):
    def test_unavailable_provider_returns_fallback_outcome(self) -> None:
        candidate = derived_candidate()
        claims = _validated_claims(candidate)
        outcome = generate_model_coach_card_payload(
            candidate=candidate,
            claims=claims,
            minute_notebook=_minute_notebook(),
            settings=ApiSettings(
                openai_api_key=None,
                openai_cassette_dir=None,
            ),
        )
        self.assertEqual(outcome.status, "model_unavailable")
        self.assertIsNone(outcome.model_report_payload)
        self.assertEqual(outcome.fallback_reason, "openai_api_key_missing")

    def test_provider_failure_falls_back_safely(self) -> None:
        class ExplodingProvider:
            def create_response(
                self,
                envelope: OpenAIResponsesEnvelope,
                *,
                raw_attempt_artifact_ref: str | None = None,
            ) -> OpenAIProviderResponse:
                raise RuntimeError("socket dropped")

        candidate = derived_candidate()
        claims = _validated_claims(candidate)
        outcome = generate_model_coach_card_payload(
            candidate=candidate,
            claims=claims,
            minute_notebook=_minute_notebook(),
            provider=ExplodingProvider(),
            provider_kind="openai_responses",
        )
        self.assertEqual(outcome.status, "model_failed")
        self.assertEqual(outcome.fallback_reason, "provider_request_failed")

    def test_cassette_replay_round_trip_produces_payload_and_attempt(self) -> None:
        candidate = derived_candidate(
            rank_tier="platinum",
            rank_context_source="verified_riot_ranked_tier",
        )
        claims = _validated_claims(candidate)
        notes = _context_notes(candidate)
        synthesis_input = build_timeline_synthesis_input_v6(
            candidate=candidate,
            claims=claims,
            minute_notebook=_minute_notebook(),
            context_notes=notes,
        )
        envelope = build_coach_card_synthesis_envelope_v9(synthesis_input=synthesis_input)
        structured_output = _cited_model_payload(claims)
        cassette = OpenAICassette(
            cassette_schema_version=envelope.cassette_schema_version,
            responses_api_contract_version=envelope.responses_api_contract_version,
            prompt_version=envelope.prompt_version,
            generator_version=envelope.generator_version,
            input_schema_version=envelope.input_schema_version,
            model_version=envelope.model_version,
            input_digest=envelope.input_digest or "",
            request=envelope.as_responses_api_request(),
            structured_output=structured_output,
            output_schema_version=envelope.structured_output_schema.schema_version,
            cost_metadata=OpenAICostMetadata(
                input_tokens=900,
                output_tokens=300,
                total_tokens=1200,
                estimated_cost_usd="0.0085",
            ),
            latency_ms=700,
            raw_attempt_artifact_ref="storage://model-attempts/redacted/test-v5.json",
            quality_gate_result_ids=envelope.quality_gate_result_ids,
        )
        with tempfile.TemporaryDirectory() as cassette_dir:
            cassette_path = cassette_path_for_envelope(Path(cassette_dir), envelope)
            cassette_path.write_text(
                json.dumps(cassette.model_dump(by_alias=True), indent=1, sort_keys=True)
            )
            outcome = generate_model_coach_card_payload(
                candidate=candidate,
                claims=claims,
                minute_notebook=_minute_notebook(),
                context_notes=notes,
                settings=ApiSettings(
                    openai_cassette_dir=cassette_dir,
                    openai_api_key=None,
                ),
            )
        self.assertEqual(outcome.status, "model_synthesized")
        self.assertEqual(outcome.provider_kind, "cassette_replay")
        assert outcome.model_report_payload is not None
        self.assertIn("minute_notes", outcome.model_report_payload)
        self.assertIn("game_deciding_moment", outcome.model_report_payload)
        assert outcome.attempt is not None
        self.assertEqual(outcome.attempt["prompt_version"], "coach-card-synthesis-prompt-v9")
        self.assertEqual(outcome.attempt["input_digest"], envelope.input_digest)
        # Lock the outcome-level stamping too (not just the envelope-derived
        # attempt): a regression to the v7/v5 dataclass default would mislabel a
        # v9 report's provenance without this.
        self.assertEqual(outcome.prompt_version, "coach-card-synthesis-prompt-v9")
        self.assertEqual(outcome.synthesis_schema_version, "coach-card-synthesis-v5")


class ModelSynthesisReportSectionTests(unittest.TestCase):
    def _build_outcome(self, claims: Sequence[TimelineCandidateClaim]) -> ModelSynthesisOutcome:
        return ModelSynthesisOutcome(
            status="model_synthesized",
            provider_kind="cassette_replay",
            model_report_payload=_cited_model_payload(claims),
            fallback_reason=None,
            attempt={"prompt_version": "coach-card-synthesis-prompt-v7"},
        )

    def test_knowledge_sections_labeled_knowledge_based(self) -> None:
        candidate = derived_candidate()
        claims = _validated_claims(candidate)
        section = build_model_synthesis_report_section(
            outcome=self._build_outcome(claims),
            primary_support_label="timeline_supported",
            visible_limits=("limit-a",),
        )
        assert section is not None
        support = cast(dict[str, dict[str, object]], section["section_support"])
        for knowledge_key in KNOWLEDGE_BASED_OUTPUT_SECTIONS:
            self.assertEqual(support[knowledge_key]["support_label"], "knowledge_based")
            self.assertIn(
                MODEL_SYNTHESIS_KNOWLEDGE_LIMIT,
                cast(list[str], support[knowledge_key]["visible_limits"]),
            )
        self.assertEqual(support["game_deciding_moment"]["support_label"], "timeline_supported")
        self.assertIn(
            "limit-a", cast(list[str], support["game_deciding_moment"]["visible_limits"])
        )
        self.assertEqual(support["minute_notes"]["support_label"], "knowledge_based")
        self.assertIn(
            MODEL_SYNTHESIS_ADVICE_LIMIT,
            cast(list[str], support["minute_notes"]["visible_limits"]),
        )
        self.assertEqual(support["next_game_habit"]["support_label"], "knowledge_based")
        self.assertTrue(section["post_game_only"])

    def test_missing_payload_returns_none(self) -> None:
        outcome = ModelSynthesisOutcome(
            status="model_unavailable",
            provider_kind=None,
            model_report_payload=None,
            fallback_reason="openai_api_key_missing",
            attempt=None,
        )
        section = build_model_synthesis_report_section(
            outcome=outcome,
            primary_support_label="timeline_supported",
            visible_limits=(),
        )
        self.assertIsNone(section)


class SynthesizeWithModelSectionTests(unittest.TestCase):
    def test_published_report_embeds_model_synthesis_and_minute_notebook(self) -> None:
        candidate = derived_candidate()
        claims = _validated_claims(candidate)
        notes = _context_notes(candidate)
        payload = _cited_model_payload(claims)
        outcome = ModelSynthesisOutcome(
            status="model_synthesized",
            provider_kind="cassette_replay",
            model_report_payload=payload,
            fallback_reason=None,
            attempt={"prompt_version": "coach-card-synthesis-prompt-v7"},
        )
        section = build_model_synthesis_report_section(
            outcome=outcome,
            primary_support_label=claims[0].support_label,
            visible_limits=claims[0].visible_limits,
        )
        result = synthesize_timeline_coach_card_report(
            tenant_id="tenant-1",
            user_id="user-1",
            candidate=candidate,
            candidate_claims=claims,
            model_report_payload=payload,
            context_notes=notes,
            model_output_exempt_sections=outcome.exempt_section_keys,
            model_synthesis_section=section,
            minute_notebook=_minute_notebook(),
        )
        self.assertTrue(result.coach_card_published)
        assert result.player_match_report is not None
        report_payload = result.player_match_report.report_payload
        self.assertIn("model_synthesis", report_payload)
        model_section = cast(dict[str, object], report_payload["model_synthesis"])
        self.assertEqual(model_section["synthesis_schema_version"], "coach-card-synthesis-v5")
        self.assertIn("sections", model_section)
        sections = cast(dict[str, object], model_section["sections"])
        self.assertIn("minute_notes", sections)
        self.assertIn("game_deciding_moment", sections)
        self.assertIn("reviewed_moment_context_notes", report_payload)
        self.assertIn("minute_notebook", report_payload)
        notebook = cast(dict[str, object], report_payload["minute_notebook"])
        notebook_minutes = cast(list[dict[str, object]], notebook["minutes"])
        self.assertEqual(notebook_minutes[0]["minute"], 0)
        mistake_timeline = cast(list[dict[str, object]], report_payload["mistake_timeline"])
        self.assertGreaterEqual(len(mistake_timeline), 1)
        start_values = [cast(int, entry["start_ms"]) for entry in mistake_timeline]
        self.assertEqual(start_values, sorted(start_values))
        selected_flags = [entry["selected_reviewed_moment"] for entry in mistake_timeline]
        self.assertEqual(selected_flags.count(True), 1)

    def test_live_coaching_language_blocks_even_in_knowledge_sections(self) -> None:
        candidate = derived_candidate()
        claims = _validated_claims(candidate)
        payload = _cited_model_payload(claims)
        payload["knowledge_based_notes"] = ["Enemy is coming - back off now and reset."]
        result = synthesize_timeline_coach_card_report(
            tenant_id="tenant-1",
            user_id="user-1",
            candidate=candidate,
            candidate_claims=claims,
            model_report_payload=payload,
            model_output_exempt_sections=KNOWLEDGE_BASED_OUTPUT_SECTIONS,
            minute_notebook=_minute_notebook(),
        )
        self.assertFalse(result.coach_card_published)
        error_codes = {check.error_code for check in result.quality_checks}
        self.assertIn("model_output_live_coaching_language", error_codes)

    def test_exempt_sections_do_not_trigger_uncited_fact_gate(self) -> None:
        candidate = derived_candidate()
        claims = _validated_claims(candidate)
        payload = _cited_model_payload(claims)
        payload["matchup_guidance"] = (
            "General guidance: respect the opposing jungler gank and roam timing "
            "around herald and turret plates."
        )
        result = synthesize_timeline_coach_card_report(
            tenant_id="tenant-1",
            user_id="user-1",
            candidate=candidate,
            candidate_claims=claims,
            model_report_payload=payload,
            model_output_exempt_sections=KNOWLEDGE_BASED_OUTPUT_SECTIONS,
            minute_notebook=_minute_notebook(),
        )
        self.assertTrue(result.coach_card_published)

    def test_advice_vocabulary_in_minute_notes_does_not_block(self) -> None:
        candidate = derived_candidate()
        claims = _validated_claims(candidate)
        payload = _cited_model_payload(claims)
        notes = cast(list[dict[str, object]], payload["minute_notes"])
        notes[0]["better_play"] = (
            "Next game, pre-place a ward and set up vision before this objective "
            "spawn instead of taking the fight without setup."
        )
        result = synthesize_timeline_coach_card_report(
            tenant_id="tenant-1",
            user_id="user-1",
            candidate=candidate,
            candidate_claims=claims,
            model_report_payload=payload,
            model_output_exempt_sections=TERM_GATE_EXEMPT_OUTPUT_SECTIONS,
            minute_notebook=_minute_notebook(),
        )
        self.assertTrue(result.coach_card_published)

    def test_live_coaching_language_in_minute_notes_blocks(self) -> None:
        candidate = derived_candidate()
        claims = _validated_claims(candidate)
        payload = _cited_model_payload(claims)
        notes = cast(list[dict[str, object]], payload["minute_notes"])
        notes[0]["better_play"] = "Enemy is coming - back off now."
        result = synthesize_timeline_coach_card_report(
            tenant_id="tenant-1",
            user_id="user-1",
            candidate=candidate,
            candidate_claims=claims,
            model_report_payload=payload,
            model_output_exempt_sections=TERM_GATE_EXEMPT_OUTPUT_SECTIONS,
            minute_notebook=_minute_notebook(),
        )
        self.assertFalse(result.coach_card_published)
        error_codes = {check.error_code for check in result.quality_checks}
        self.assertIn("model_output_live_coaching_language", error_codes)

    def test_uncited_fact_in_evidence_tied_section_still_blocks(self) -> None:
        candidate = derived_candidate()
        claims = _validated_claims(candidate)
        payload = _cited_model_payload(claims)
        payload["game_summary"] = (
            str(payload["game_summary"]) + " The enemy secured Baron while you were dead."
        )
        result = synthesize_timeline_coach_card_report(
            tenant_id="tenant-1",
            user_id="user-1",
            candidate=candidate,
            candidate_claims=claims,
            model_report_payload=payload,
            model_output_exempt_sections=TERM_GATE_EXEMPT_OUTPUT_SECTIONS,
            minute_notebook=_minute_notebook(),
        )
        self.assertFalse(result.coach_card_published)
        error_codes = {check.error_code for check in result.quality_checks}
        self.assertIn("model_output_uncited_fact", error_codes)

    def test_notebook_facts_authorize_grounded_model_vocabulary(self) -> None:
        candidate = derived_candidate()
        claims = _validated_claims(candidate)
        payload = _cited_model_payload(claims)
        # "dragon" appears in the notebook objective fact, so an evidence-tied
        # section may reference it even though no claim text contains it.
        payload["game_summary"] = (
            str(payload["game_summary"]) + " The enemy took the dragon during that window."
        )
        result = synthesize_timeline_coach_card_report(
            tenant_id="tenant-1",
            user_id="user-1",
            candidate=candidate,
            candidate_claims=claims,
            model_report_payload=payload,
            model_output_exempt_sections=TERM_GATE_EXEMPT_OUTPUT_SECTIONS,
            minute_notebook=_minute_notebook(),
        )
        self.assertTrue(result.coach_card_published)


class CoachCardRouteModelFallbackTests(unittest.TestCase):
    def test_model_with_fallback_publishes_deterministic_card_when_disabled(self) -> None:
        import os
        from unittest.mock import patch

        from fastapi.testclient import TestClient

        from app.main import app

        client = TestClient(app)
        with patch.dict(os.environ, {"COACH_MODEL_SYNTHESIS_ENABLED": "false"}):
            response = client.post(
                "/riot/timeline-coach-card-reports",
                headers={"X-Tenant-Id": "tenant-1", "X-User-Id": "user-1"},
                json={
                    "match_detail_payload": match_detail_payload(),
                    "timeline_payload": timeline_payload(),
                    "platform_route": "na1",
                    "subject_puuid": "subject-puuid",
                    "source_session_id": "route-test-session",
                    "source_session_state": "post_game_eligible",
                    "manual_lookup_session_id": "manual-route-test",
                    "synthesis_mode": "model_with_fallback",
                },
            )
        self.assertEqual(response.status_code, 202)
        body = response.json()
        self.assertTrue(body["coach_card_published"])
        self.assertEqual(body["model_synthesis_status"], "model_unavailable")
        self.assertEqual(body["model_synthesis_fallback_reason"], "model_synthesis_disabled")
        report_payload = body["player_match_report"]["report_payload"]
        self.assertNotIn("model_synthesis", report_payload)
        self.assertIn("reviewed_moment_context_notes", report_payload)
        self.assertIn("mistake_timeline", report_payload)
        self.assertIn("minute_notebook", report_payload)
        notebook = report_payload["minute_notebook"]
        self.assertEqual(notebook["status"], "built")
        self.assertEqual(len(notebook["minutes"]), 30)
        timeline_entries = report_payload["mistake_timeline"]
        self.assertGreaterEqual(len(timeline_entries), 1)
        for entry in timeline_entries:
            self.assertRegex(entry["timestamp"], r"^\d{2}:\d{2}-\d{2}:\d{2}$")
        self.assertEqual(body["secrets_exposed"], False)

    def test_deterministic_default_reports_status_field(self) -> None:
        from fastapi.testclient import TestClient

        from app.main import app

        client = TestClient(app)
        response = client.post(
            "/riot/timeline-coach-card-reports",
            headers={"X-Tenant-Id": "tenant-1", "X-User-Id": "user-1"},
            json={
                "match_detail_payload": match_detail_payload(),
                "timeline_payload": timeline_payload(),
                "platform_route": "na1",
                "subject_puuid": "subject-puuid",
                "source_session_id": "route-test-session",
                "source_session_state": "post_game_eligible",
                "manual_lookup_session_id": "manual-route-test",
            },
        )
        self.assertEqual(response.status_code, 202)
        body = response.json()
        self.assertTrue(body["coach_card_published"])
        self.assertEqual(body["model_synthesis_status"], "deterministic_only")
        self.assertIsNone(body["model_synthesis_fallback_reason"])
        report_payload = body["player_match_report"]["report_payload"]
        self.assertIn("minute_notebook", report_payload)


class UnreviewableGameDegradationTests(unittest.TestCase):
    """Every game must produce either a report or an honest blocked state."""

    @staticmethod
    def _report_request(match_detail: dict[str, object]) -> dict[str, object]:
        return {
            "match_detail_payload": match_detail,
            "timeline_payload": timeline_payload(),
            "platform_route": "na1",
            "subject_puuid": "subject-puuid",
            "source_session_id": "route-test-session",
            "source_session_state": "post_game_eligible",
            "manual_lookup_session_id": "manual-route-test",
            "synthesis_mode": "model_with_fallback",
        }

    def test_remake_blocks_with_match_too_short_gate_instead_of_error(self) -> None:
        from fastapi.testclient import TestClient

        from app.main import app

        detail = match_detail_payload()
        cast(dict[str, object], detail["info"])["gameDuration"] = 240
        client = TestClient(app)
        response = client.post(
            "/riot/timeline-coach-card-reports",
            headers={"X-Tenant-Id": "tenant-1", "X-User-Id": "user-1"},
            json=self._report_request(detail),
        )
        self.assertEqual(response.status_code, 202)
        body = response.json()
        self.assertFalse(body["coach_card_published"])
        self.assertEqual(body["model_synthesis_status"], "model_skipped_match_too_short")
        error_codes = {check["error_code"] for check in body["quality_checks"]}
        self.assertIn("match_too_short_to_review", error_codes)
        self.assertIn("pick_a_different_match", body["retry_actions"])

    def test_empty_team_position_participants_do_not_error(self) -> None:
        from fastapi.testclient import TestClient

        from app.main import app

        detail = match_detail_payload()
        info = cast(dict[str, object], detail["info"])
        for participant in cast(list[dict[str, object]], info["participants"]):
            participant["teamPosition"] = ""
            participant["individualPosition"] = ""
        client = TestClient(app)
        response = client.post(
            "/riot/timeline-coach-card-reports",
            headers={"X-Tenant-Id": "tenant-1", "X-User-Id": "user-1"},
            json=self._report_request(detail),
        )
        # Role-less games (remake leftovers, AFK data) degrade to a report or
        # an honest quality-gate block -- never a 4xx/5xx normalization error.
        self.assertEqual(response.status_code, 202)
        body = response.json()
        self.assertIn("coach_card_published", body)

    def test_unhandled_backend_exception_returns_structured_error(self) -> None:
        from unittest.mock import patch

        from fastapi.testclient import TestClient

        from app.main import app

        client = TestClient(app, raise_server_exceptions=False)
        with patch(
            "app.main.build_coach_minute_notebook",
            side_effect=RuntimeError("boom"),
        ):
            response = client.post(
                "/riot/timeline-coach-card-reports",
                headers={"X-Tenant-Id": "tenant-1", "X-User-Id": "user-1"},
                json=self._report_request(match_detail_payload()),
            )
        self.assertEqual(response.status_code, 500)
        body = response.json()
        self.assertEqual(body["error_code"], "internal_error")
        self.assertIn("unexpected error", body["reason"])


if __name__ == "__main__":
    unittest.main()
