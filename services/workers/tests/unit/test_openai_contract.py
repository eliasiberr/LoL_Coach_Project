from __future__ import annotations

import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import pytest

from workers.openai_contract import (
    CASSETTE_SCHEMA_VERSION,
    RESPONSES_API_CONTRACT_VERSION,
    OpenAICassette,
    OpenAIContractError,
    OpenAICostMetadata,
    OpenAIResponsesEnvelope,
    StructuredOutputSchema,
    cassette_path_for_envelope,
    replay_openai_cassette,
    resolve_cassette_mode,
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
                "content": json.dumps(
                    {
                        "tenant_id": "tenant_test",
                        "user_id": "user_test",
                        "match_id": "NA1_424242",
                        "review_window": "13:40-14:05",
                        "candidate_claims": [
                            {
                                "claim_id": "claim_timeline_001",
                                "support_label": "timeline_supported",
                                "evidence_refs": ["evidence_timeline_001"],
                                "known": "ADC died 18 seconds before dragon spawn.",
                                "unknown": "No VOD is available for spacing or target selection.",
                            }
                        ],
                    },
                    sort_keys=True,
                ),
            },
        ),
        structured_output_schema=_coach_card_schema(),
        quality_gate_result_ids=("T-L3A-CT-900", "T-L2-PERF-900"),
    )


class TestOpenAIContract(unittest.TestCase):
    @pytest.mark.openai_contract
    @pytest.mark.model_attempt
    def test_responses_structured_output_envelope_persists_versions__T_L3A_CT_900(
        self,
    ) -> None:
        envelope = _coach_card_envelope()

        request = envelope.as_responses_api_request()
        attempt = envelope.build_attempt_artifact(
            structured_output={
                "reviewed_moment": "13:40 dragon setup",
                "coach_verdict": "The death before dragon gave away tempo.",
                "primary_improvement": "Reset before the objective setup instead of staying.",
                "positive_behavior": "You grouped quickly after respawn.",
                "next_game_habit": "Recall or ping out by 45 seconds before dragon.",
                "evidence_refs": ["evidence_timeline_001"],
            },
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
