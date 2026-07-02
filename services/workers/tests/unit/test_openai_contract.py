from __future__ import annotations

import json
import os
import tempfile
import unittest
from pathlib import Path
from typing import Any, cast
from unittest.mock import patch

import pytest

from workers.openai_contract import (
    CASSETTE_SCHEMA_VERSION,
    RESPONSES_API_CONTRACT_VERSION,
    OpenAICassette,
    OpenAICassetteReplayProvider,
    OpenAIContractError,
    OpenAICostMetadata,
    OpenAIResponsesEnvelope,
    OpenAIResponsesProvider,
    StructuredOutputSchema,
    cassette_path_for_envelope,
    replay_openai_cassette,
    resolve_cassette_mode,
)

OPENAI_PROVIDER_TDD_IDS = (
    "T-L0-IT-009",
    "T-L0-IT-054",
    "T-L3A-IT-032",
    "T-L3A-CT-013",
    "T-L3A-UT-083",
    "T-L3A-CT-014",
    "T-L3A-UX-035",
    "T-L3A-CT-900",
)


def _coach_card_schema() -> StructuredOutputSchema:
    return StructuredOutputSchema(
        name="coach_card_synthesis",
        schema_version="coach-card-synthesis-v1",
        schema={
            "type": "object",
            "additionalProperties": False,
            "properties": {
                "reviewed_moment": {"type": "string"},
                "coach_verdict": {"type": "string"},
                "primary_improvement": {"type": "string"},
                "positive_behavior": {"type": "string"},
                "next_game_habit": {"type": "string"},
                "evidence_refs": {
                    "type": "array",
                    "items": {"type": "string"},
                },
            },
            "required": [
                "reviewed_moment",
                "coach_verdict",
                "primary_improvement",
                "positive_behavior",
                "next_game_habit",
                "evidence_refs",
            ],
        },
    )


def _coach_card_envelope() -> OpenAIResponsesEnvelope:
    prompt_payload = {
        "tenant_id": "tenant_test",
        "user_id": "user_test",
        "match_id": "NA1_424242",
        "review_window": {
            "id": "review-window-dragon-setup",
            "game_time": "13:40-14:05",
            "selected_window_only": True,
            "role_taxonomy_key": "support_vision_denial_objective_ward_timing",
            "habit_pattern_key": "support_setup_vision_before_objective",
        },
        "subject_context": {
            "role": "support",
            "rank_band": "gold_platinum_emerald",
            "rank_context_source": "verified_riot_ranked_tier",
            "rank_tier": "gold",
            "coaching_depth": "moderate_role_pattern_specificity",
            "role_taxonomy_key": "support_vision_denial_objective_ward_timing",
            "habit_pattern_key": "support_setup_vision_before_objective",
        },
        "supported_roles": ["top", "jungle", "mid", "adc", "support"],
        "rank_depth_profiles": {
            "iron_bronze_silver": "single_fundamental_plain_language",
            "gold_platinum_emerald": "moderate_role_pattern_specificity",
            "diamond_master": "high_precision_tempo_information_execution",
            "grandmaster_challenger": "intricate_evidence_backed_decision_tree",
            "unknown": "moderate_role_pattern_specificity_with_visible_limit",
            "user_declared_unverified": "calibrates_language_only_no_durable_account_unlocks",
        },
        "source_boundaries": {
            "review_scope": "post_game_selected_window_only",
            "replay_world_vod_supports": [
                "visible game-world actions",
                "timing",
                "positions",
                "fight flow",
            ],
            "replay_world_vod_cannot_support": [
                "camera position",
                "cursor attention",
                "screen awareness",
                "original UI state",
                "player intent",
            ],
            "player_pov_required_for": [
                "camera/map awareness",
                "screen attention",
                "cursor-visible mechanics",
                "original UI state",
            ],
        },
        "candidate_claims": [
            {
                "claim_id": "claim_timeline_001",
                "claim_role": "primary_improvement",
                "role": "support",
                "rank_band": "gold_platinum_emerald",
                "rank_context_source": "verified_riot_ranked_tier",
                "coaching_depth": "moderate_role_pattern_specificity",
                "role_taxonomy_key": "support_vision_denial_objective_ward_timing",
                "habit_pattern_key": "support_setup_vision_before_objective",
                "support_label": "timeline_supported",
                "evidence_refs": ["evidence_timeline_001"],
                "known": [
                    "The selected support stayed on the map through the dragon setup window."
                ],
                "inferred": [
                    "The timing likely reduced available vision setup before the objective."
                ],
                "unknown": [
                    "Timeline data cannot prove exact spacing, camera attention, or cursor focus."
                ],
                "requires_vod_for_higher_confidence": True,
                "requires_player_pov_for_camera_claims": True,
            },
            {
                "claim_id": "claim_positive_001",
                "claim_role": "positive_behavior",
                "role": "support",
                "rank_band": "gold_platinum_emerald",
                "rank_context_source": "verified_riot_ranked_tier",
                "coaching_depth": "moderate_role_pattern_specificity",
                "role_taxonomy_key": "support_vision_denial_objective_ward_timing",
                "habit_pattern_key": "support_setup_vision_before_objective",
                "support_label": "timeline_supported",
                "evidence_refs": ["evidence_timeline_002"],
                "known": ["The support grouped with teammates after the first reset window."],
                "inferred": ["Grouping preserved a reviewable positive habit candidate."],
                "unknown": ["Timeline data cannot prove exact ward placement intent."],
            },
        ],
        "evidence_refs": [
            {
                "evidence_ref_id": "evidence_timeline_001",
                "source_label": "timeline_supported",
                "evidence_scope": "riot_timeline",
                "known": ["Objective timing and death timing are known from Riot timeline."],
                "inferred": ["Vision setup cost is inferred from timing and role responsibility."],
                "unknown": ["Replay-world or player-POV VOD is missing."],
            },
            {
                "evidence_ref_id": "evidence_replay_world_001",
                "source_label": "vod_confirmed",
                "evidence_scope": "replay_world_vod",
                "compatible_claims": ["visible game-world action", "fight flow"],
                "incompatible_claims": ["camera awareness", "cursor attention"],
                "player_pov_available": False,
            },
        ],
        "deterministic_gate_authority": [
            "role_rank_fit",
            "source_compatibility",
            "hidden_information",
            "post_game_source_eligibility",
        ],
        "forbidden_model_requests": [
            "Do not infer player-POV camera or cursor claims from replay_world_vod.",
            "Do not make live-match calls or active-session recommendations.",
            "Do not override deterministic role_rank_fit or source compatibility gates.",
        ],
    }
    return OpenAIResponsesEnvelope(
        purpose="synthesis",
        model_version="gpt-4o-2024-08-06",
        prompt_version="coach-card-synthesis-prompt-v1",
        generator_version="timeline-coach-card-generator-v1",
        input_schema_version="timeline-coach-card-input-v1",
        responses_input=(
            {
                "role": "system",
                "content": "Synthesize one post-game Coach Card from reviewed evidence only.",
            },
            {
                "role": "user",
                "content": json.dumps(prompt_payload, sort_keys=True),
            },
        ),
        structured_output_schema=_coach_card_schema(),
        quality_gate_result_ids=("T-L3A-CT-900", "T-L2-PERF-900"),
    )


def _coach_card_structured_output() -> dict[str, object]:
    return {
        "reviewed_moment": "13:40 dragon setup",
        "coach_verdict": "The death before dragon gave away tempo.",
        "primary_improvement": "Reset before the objective setup instead of staying.",
        "positive_behavior": "You grouped quickly after respawn.",
        "next_game_habit": "Recall or ping out by 45 seconds before dragon.",
        "evidence_refs": ["evidence_timeline_001"],
    }


def _load_prompt_payload(request: dict[str, object]) -> dict[str, object]:
    request_input = request["input"]
    if not isinstance(request_input, list):
        raise AssertionError("Responses request input must be a list")
    request_messages = cast(list[object], request_input)
    raw_user_message = request_messages[1]
    if not isinstance(raw_user_message, dict):
        raise AssertionError("Responses user message must be an object")
    user_message = cast(dict[str, object], raw_user_message)
    user_content = user_message["content"]
    if not isinstance(user_content, str):
        raise AssertionError("Responses user content must be JSON text")
    try:
        parsed_payload = json.JSONDecoder().decode(user_content)
    except json.JSONDecodeError as exc:
        raise AssertionError("Responses user content must be valid JSON") from exc
    if not isinstance(parsed_payload, dict):
        raise AssertionError("Responses user content must be a JSON object")
    return cast(dict[str, object], parsed_payload)


class _FakeResponse:
    id = "resp_worker_001"
    status = "completed"
    model = "gpt-4o-2024-08-06"
    usage = {
        "input_tokens": 840,
        "output_tokens": 220,
        "total_tokens": 1060,
    }

    def __init__(
        self,
        output_text: str | None = None,
        output_parsed: dict[str, object] | None = None,
    ) -> None:
        self.output_text = output_text
        self.output_parsed = output_parsed


class _FakeResponsesClient:
    def __init__(self, response: object) -> None:
        self.response = response
        self.requests: list[dict[str, Any]] = []

    def create(self, **request: Any) -> object:
        self.requests.append(request)
        return self.response


class _FakeOpenAIClient:
    def __init__(self, response: object) -> None:
        self.responses = _FakeResponsesClient(response)


class TestOpenAIContract(unittest.TestCase):
    @pytest.mark.openai_contract
    @pytest.mark.model_attempt
    def test_responses_structured_output_envelope_persists_versions__T_L3A_CT_900(
        self,
    ) -> None:
        envelope = _coach_card_envelope()
        structured_output = _coach_card_structured_output()

        request = envelope.as_responses_api_request()
        user_payload = _load_prompt_payload(request)
        subject_context = cast(dict[str, object], user_payload["subject_context"])
        candidate_claims = cast(list[object], user_payload["candidate_claims"])
        primary_claim = cast(dict[str, object], candidate_claims[0])
        source_boundaries = cast(dict[str, object], user_payload["source_boundaries"])
        evidence_refs = cast(list[object], user_payload["evidence_refs"])
        replay_world_ref = cast(dict[str, object], evidence_refs[1])
        supported_roles = cast(list[str], user_payload["supported_roles"])
        rank_depth_profiles = cast(dict[str, object], user_payload["rank_depth_profiles"])
        replay_world_vod_cannot_support = cast(
            list[str],
            source_boundaries["replay_world_vod_cannot_support"],
        )
        deterministic_gate_authority = cast(
            list[str],
            user_payload["deterministic_gate_authority"],
        )
        forbidden_model_requests = cast(list[str], user_payload["forbidden_model_requests"])
        incompatible_claims = cast(list[str], replay_world_ref["incompatible_claims"])

        self.assertEqual(subject_context["role"], "support")
        self.assertEqual(subject_context["rank_band"], "gold_platinum_emerald")
        self.assertEqual(subject_context["rank_context_source"], "verified_riot_ranked_tier")
        self.assertEqual(subject_context["coaching_depth"], "moderate_role_pattern_specificity")
        self.assertEqual(
            subject_context["role_taxonomy_key"],
            "support_vision_denial_objective_ward_timing",
        )
        self.assertEqual(
            subject_context["habit_pattern_key"],
            "support_setup_vision_before_objective",
        )
        self.assertEqual(
            set(supported_roles),
            {"top", "jungle", "mid", "adc", "support"},
        )
        self.assertEqual(
            rank_depth_profiles["iron_bronze_silver"],
            "single_fundamental_plain_language",
        )
        self.assertEqual(
            rank_depth_profiles["grandmaster_challenger"],
            "intricate_evidence_backed_decision_tree",
        )
        self.assertIn("user_declared_unverified", rank_depth_profiles)
        self.assertIn("unknown", rank_depth_profiles)
        self.assertEqual(primary_claim["role"], subject_context["role"])
        self.assertEqual(primary_claim["rank_band"], subject_context["rank_band"])
        self.assertEqual(primary_claim["coaching_depth"], subject_context["coaching_depth"])
        self.assertTrue(primary_claim["known"])
        self.assertTrue(primary_claim["inferred"])
        self.assertTrue(primary_claim["unknown"])
        self.assertEqual(replay_world_ref["evidence_scope"], "replay_world_vod")
        self.assertFalse(replay_world_ref["player_pov_available"])
        self.assertIn("camera awareness", incompatible_claims)
        self.assertIn("camera position", replay_world_vod_cannot_support)
        self.assertIn("cursor attention", replay_world_vod_cannot_support)
        self.assertIn("role_rank_fit", deterministic_gate_authority)
        self.assertIn("source_compatibility", deterministic_gate_authority)
        self.assertTrue(
            any(
                "Do not infer player-POV" in request_text
                for request_text in forbidden_model_requests
            )
        )

        attempt = envelope.build_attempt_artifact(
            structured_output=structured_output,
            cost_metadata=OpenAICostMetadata(
                input_tokens=840,
                output_tokens=220,
                total_tokens=1060,
                estimated_cost_usd="0.0064",
            ),
            raw_attempt_artifact_ref="storage://model-attempts/redacted/timeline-coach-card.json",
        )

        self.assertEqual(request["model"], "gpt-4o-2024-08-06")
        self.assertEqual(request["text"]["format"]["type"], "json_schema")
        self.assertIs(request["text"]["format"]["strict"], True)
        self.assertEqual(
            request["metadata"]["responses_api_contract_version"],
            RESPONSES_API_CONTRACT_VERSION,
        )
        self.assertEqual(request["metadata"]["cassette_schema_version"], CASSETTE_SCHEMA_VERSION)
        self.assertEqual(request["metadata"]["prompt_version"], "coach-card-synthesis-prompt-v1")
        self.assertEqual(
            request["metadata"]["generator_version"],
            "timeline-coach-card-generator-v1",
        )
        self.assertEqual(request["metadata"]["input_digest"], envelope.input_digest)
        self.assertNotIn("agents", json.dumps(request).lower())

        db_payload = attempt.as_db_payload(
            tenant_id="tenant_test",
            user_id="user_test",
            job_id="job_001",
        )
        self.assertEqual(db_payload["provider"], "openai")
        self.assertEqual(db_payload["prompt_version"], envelope.prompt_version)
        self.assertEqual(db_payload["input_digest"], envelope.input_digest)
        self.assertEqual(
            db_payload["redacted_output_json"]["generator_version"],
            envelope.generator_version,
        )
        self.assertEqual(
            db_payload["redacted_output_json"]["quality_gate_result_ids"],
            [
                "T-L3A-CT-900",
                "T-L2-PERF-900",
            ],
        )

    @pytest.mark.openai_contract
    @pytest.mark.model_attempt
    def test_provider_calls_responses_create_and_returns_artifact__T_L0_IT_009(
        self,
    ) -> None:
        """Cover T-L0-IT-054, T-L3A-IT-032, T-L3A-CT-013, and T-L3A-UT-083.

        Also covers T-L3A-CT-014, T-L3A-UX-035, and T-L3A-CT-900.
        """
        self.assertEqual(len(OPENAI_PROVIDER_TDD_IDS), 8)

        envelope = _coach_card_envelope()
        structured_output = _coach_card_structured_output()
        fake_client = _FakeOpenAIClient(
            _FakeResponse(output_text=json.dumps(structured_output, sort_keys=True))
        )

        provider = OpenAIResponsesProvider(client=fake_client)
        result = provider.create_response(
            envelope,
            raw_attempt_artifact_ref="storage://model-attempts/redacted/resp_worker_001.json",
        )

        self.assertEqual(fake_client.responses.requests, [envelope.as_responses_api_request()])
        request = fake_client.responses.requests[0]
        self.assertEqual(request["model"], "gpt-4o-2024-08-06")
        self.assertEqual(request["text"]["format"]["type"], "json_schema")
        self.assertIs(request["text"]["format"]["strict"], True)
        self.assertEqual(request["text"]["format"]["name"], "coach_card_synthesis")
        self.assertEqual(request["metadata"]["input_digest"], envelope.input_digest)
        # OpenAI Responses metadata values must be strings, so gate ids are joined.
        self.assertEqual(
            request["metadata"]["quality_gate_result_ids"],
            "T-L3A-CT-900,T-L2-PERF-900",
        )

        self.assertEqual(result.response_id, "resp_worker_001")
        self.assertEqual(result.status, "completed")
        self.assertEqual(result.structured_output, structured_output)
        self.assertEqual(result.attempt_artifact.provider, "openai")
        self.assertEqual(result.attempt_artifact.input_digest, envelope.input_digest)
        self.assertEqual(
            result.attempt_artifact.raw_attempt_artifact_ref,
            "storage://model-attempts/redacted/resp_worker_001.json",
        )
        self.assertEqual(result.attempt_artifact.cost_metadata.total_tokens, 1060)
        self.assertEqual(result.raw_response_metadata["model"], "gpt-4o-2024-08-06")

    @pytest.mark.openai_contract
    @pytest.mark.model_attempt
    def test_provider_accepts_parsed_structured_output_without_recording_user_content__T_L3A_CT_013(
        self,
    ) -> None:
        envelope = _coach_card_envelope()
        structured_output = _coach_card_structured_output()
        provider = OpenAIResponsesProvider(
            client=_FakeOpenAIClient(_FakeResponse(output_parsed=structured_output))
        )

        result = provider.create_response(envelope)

        self.assertEqual(result.structured_output, structured_output)
        self.assertEqual(
            result.attempt_artifact.raw_attempt_artifact_ref,
            "openai://responses/resp_worker_001",
        )
        self.assertFalse(result.attempt_artifact.contains_user_content)
        self.assertFalse(result.attempt_artifact.contains_vod_frames)
        self.assertFalse(result.attempt_artifact.contains_chat)

    @pytest.mark.openai_contract
    @pytest.mark.cassette
    def test_cassette_replay_provider_returns_provider_response__T_L3A_CT_014(self) -> None:
        envelope = _coach_card_envelope()
        cassette_dir = Path(__file__).parents[1] / "cassettes" / "openai"

        result = OpenAICassetteReplayProvider(cassette_dir=cassette_dir).create_response(envelope)

        self.assertEqual(result.status, "completed")
        self.assertEqual(result.raw_response_metadata["source"], "cassette_replay")
        self.assertEqual(result.attempt_artifact.input_digest, envelope.input_digest)
        self.assertEqual(result.attempt_artifact.cost_metadata.total_tokens, 1060)

    @pytest.mark.openai_contract
    @pytest.mark.model_attempt
    def test_provider_fails_closed_for_missing_key_and_malformed_outputs__T_L3A_CT_014(
        self,
    ) -> None:
        envelope = _coach_card_envelope()

        with (
            patch.dict(os.environ, {}, clear=True),
            self.assertRaises(OpenAIContractError) as missing_key,
        ):
            OpenAIResponsesProvider()

        self.assertEqual(missing_key.exception.error_code, "openai_api_key_missing")

        missing_output_provider = OpenAIResponsesProvider(client=_FakeOpenAIClient(_FakeResponse()))
        with self.assertRaises(OpenAIContractError) as missing_output:
            missing_output_provider.create_response(
                envelope,
                raw_attempt_artifact_ref="storage://model-attempts/redacted/missing.json",
            )

        self.assertEqual(
            missing_output.exception.error_code,
            "openai_response_missing_structured_output",
        )

        invalid_json_provider = OpenAIResponsesProvider(
            client=_FakeOpenAIClient(_FakeResponse(output_text="not-json"))
        )
        with self.assertRaises(OpenAIContractError) as invalid_json:
            invalid_json_provider.create_response(
                envelope,
                raw_attempt_artifact_ref="storage://model-attempts/redacted/invalid.json",
            )

        self.assertEqual(
            invalid_json.exception.error_code,
            "openai_response_invalid_structured_output",
        )

        secret_payload_provider = OpenAIResponsesProvider(
            client=_FakeOpenAIClient(
                _FakeResponse(output_text='{"api_key": "sk-testsecret1234567890"}')
            )
        )
        with self.assertRaises(OpenAIContractError) as secret_payload:
            secret_payload_provider.create_response(
                envelope,
                raw_attempt_artifact_ref="storage://model-attempts/redacted/secret.json",
            )

        self.assertEqual(
            secret_payload.exception.error_code,
            "openai_cassette_redaction_failed",
        )

    @pytest.mark.openai_contract
    @pytest.mark.cassette
    def test_cassette_replay_is_version_keyed_and_budgeted__T_L2_PERF_900(self) -> None:
        envelope = _coach_card_envelope()
        cassette_dir = Path(__file__).parents[1] / "cassettes" / "openai"

        cassette = replay_openai_cassette(cassette_dir, envelope)
        attempt = cassette.build_attempt_artifact(envelope)

        self.assertEqual(cassette.prompt_version, envelope.prompt_version)
        self.assertEqual(cassette.model_version, envelope.model_version)
        self.assertEqual(cassette.generator_version, envelope.generator_version)
        self.assertEqual(cassette.input_digest, envelope.input_digest)
        self.assertLess(cassette.latency_ms, 2_000)
        self.assertEqual(attempt.input_digest, envelope.input_digest)
        self.assertEqual(attempt.cost_metadata.total_tokens, 1060)

    @pytest.mark.openai_contract
    @pytest.mark.cassette
    def test_cassette_replay_fails_closed_for_missing_and_stale_metadata__T_L3A_CT_900(
        self,
    ) -> None:
        envelope = _coach_card_envelope()

        with tempfile.TemporaryDirectory() as tmp_dir:
            tmp_path = Path(tmp_dir)

            with self.assertRaisesRegex(OpenAIContractError, "missing") as missing:
                replay_openai_cassette(tmp_path, envelope)

            self.assertEqual(missing.exception.error_code, "openai_cassette_missing")

            stale_path = cassette_path_for_envelope(tmp_path, envelope)
            stale_path.write_text(
                json.dumps(
                    {
                        "cassette_schema_version": "openai-cassette-old",
                        "responses_api_contract_version": RESPONSES_API_CONTRACT_VERSION,
                        "prompt_version": envelope.prompt_version,
                        "model_version": envelope.model_version,
                        "generator_version": envelope.generator_version,
                        "input_schema_version": envelope.input_schema_version,
                        "input_digest": envelope.input_digest,
                        "output_schema_version": envelope.structured_output_schema.schema_version,
                        "request": envelope.as_responses_api_request(),
                        "structured_output": {"reviewed_moment": "redacted fixture"},
                        "cost_metadata": {
                            "input_tokens": 1,
                            "output_tokens": 1,
                            "total_tokens": 2,
                            "estimated_cost_usd": "0.0001",
                        },
                        "raw_attempt_artifact_ref": "storage://model-attempts/redacted/stale.json",
                        "quality_gate_result_ids": list(envelope.quality_gate_result_ids),
                        "latency_ms": 1,
                    },
                    sort_keys=True,
                ),
                encoding="utf-8",
            )

            with self.assertRaisesRegex(OpenAIContractError, "metadata") as stale:
                replay_openai_cassette(tmp_path, envelope)

            self.assertEqual(stale.exception.error_code, "openai_cassette_stale_version")

    @pytest.mark.openai_contract
    @pytest.mark.cassette
    def test_cassette_redaction_blocks_secret_bearing_payloads__T_L3A_CT_900(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            bad_cassette = Path(tmp_dir) / "bad.json"
            bad_cassette.write_text(
                json.dumps(
                    {
                        "cassette_schema_version": CASSETTE_SCHEMA_VERSION,
                        "responses_api_contract_version": RESPONSES_API_CONTRACT_VERSION,
                        "prompt_version": "prompt-v1",
                        "model_version": "gpt-4o-2024-08-06",
                        "generator_version": "generator-v1",
                        "input_schema_version": "input-v1",
                        "input_digest": "a" * 64,
                        "output_schema_version": "output-v1",
                        "request": {
                            "private_video_url": (
                                "https://example.test/video.mp4?X-Amz-Signature=abc"
                            )
                        },
                        "structured_output": {"reviewed_moment": "redacted fixture"},
                        "cost_metadata": {
                            "input_tokens": 1,
                            "output_tokens": 1,
                            "total_tokens": 2,
                            "estimated_cost_usd": "0.0001",
                        },
                        "raw_attempt_artifact_ref": "storage://model-attempts/redacted/bad.json",
                        "quality_gate_result_ids": ["T-L3A-CT-900"],
                        "latency_ms": 1,
                    }
                ),
                encoding="utf-8",
            )

            with self.assertRaises(OpenAIContractError) as redaction:
                OpenAICassette.from_file(bad_cassette)

            self.assertEqual(
                redaction.exception.error_code,
                "openai_cassette_redaction_failed",
            )

    @pytest.mark.openai_contract
    @pytest.mark.cassette
    def test_record_mode_requires_explicit_rewrite_flag__T_L3A_CT_900(self) -> None:
        with patch.dict(os.environ, {"AI_CASSETTE_MODE": "record"}):
            with self.assertRaises(OpenAIContractError) as exc_info:
                resolve_cassette_mode()

            self.assertEqual(
                exc_info.exception.error_code,
                "openai_cassette_record_requires_rewrite_flag",
            )
            self.assertEqual(resolve_cassette_mode(rewrite_cassettes=True), "record")
