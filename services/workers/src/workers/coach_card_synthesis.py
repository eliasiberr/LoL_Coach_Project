"""Role/rank-calibrated Coach Card synthesis contract for the OpenAI Responses API.

This module owns the v2 synthesis prompt, the strict structured-output schema,
and the envelope builder used to request one in-depth reviewed-moment Coach
Card. It stays inside the existing evidence-spine rules: match facts must come
from reviewed evidence, general League knowledge must stay labeled as general
knowledge, and the output remains post-game-only coaching.
"""

from __future__ import annotations

import json
from collections.abc import Mapping, Sequence
from typing import Any, Final

from workers.openai_contract import (
    OpenAIResponsesEnvelope,
    StructuredOutputSchema,
)

COACH_CARD_SYNTHESIS_PROMPT_VERSION_V2: Final[str] = "coach-card-synthesis-prompt-v2"
TIMELINE_COACH_CARD_INPUT_SCHEMA_V2: Final[str] = "timeline-coach-card-input-v2"
TIMELINE_COACH_CARD_GENERATOR_VERSION_V2: Final[str] = "timeline-coach-card-generator-v2"
COACH_CARD_SYNTHESIS_OUTPUT_SCHEMA_V2: Final[str] = "coach-card-synthesis-v2"
DEFAULT_COACH_CARD_MODEL_VERSION: Final[str] = "gpt-4o-2024-08-06"

# Output sections that may carry general League knowledge instead of reviewed
# match evidence. They must stay labeled knowledge_based downstream and are
# exempt from the uncited-match-fact term gate, not from role/rank or
# post-game boundary gates.
KNOWLEDGE_BASED_OUTPUT_SECTIONS: Final[tuple[str, ...]] = (
    "matchup_guidance",
    "build_guidance",
    "phase_guidance",
    "knowledge_based_notes",
)

COACH_CARD_SYNTHESIS_SYSTEM_PROMPT_V2: Final[str] = (
    "You are an expert post-game League of Legends coach writing one reviewed-moment "
    "Coach Card for a ranked player. The user message is a JSON payload of reviewed "
    "evidence for one selected review window: subject role and rank context, coaching "
    "depth directives, candidate claims with known/inferred/unknown limits, evidence "
    "items, and scoped context notes (build, rune, matchup).\n"
    "\n"
    "EVIDENCE RULES\n"
    "1. Statements about THIS match must stay inside the provided claims, evidence "
    "items, and context notes. Do not invent events, timers, positions, wave states, "
    "spacing, camera or cursor behavior, or hidden enemy information.\n"
    "2. Reference the evidence ids you used in evidence_refs. Never fabricate ids.\n"
    "3. Respect every known/inferred/unknown limit. If the evidence says something is "
    "unknown, treat it as unknown in your prose and say what would confirm it.\n"
    "4. General League knowledge (matchup theory, item purpose and spike timing, wave "
    "and tempo theory, role fundamentals) is welcome ONLY inside matchup_guidance, "
    "build_guidance, phase_guidance, and knowledge_based_notes, phrased as general "
    "guidance for this role and rank band, never as an observed fact of this match.\n"
    "\n"
    "CALIBRATION RULES\n"
    "5. The coaching_depth directives control your prose. Follow candidate_selection, "
    "model_context, final_prose, and habit_generation directives exactly for this "
    "rank band. Low bands get one plain fundamental without jargon overload. High "
    "bands get precise tempo/matchup/execution reasoning with explicit uncertainty.\n"
    "6. Stay inside the subject role. The primary improvement, habit, and positive "
    "behavior must belong to the subject's role responsibilities, matching the "
    "provided role taxonomy and habit pattern keys.\n"
    "\n"
    "DEPTH RULES\n"
    "7. why_it_mattered.macro_reasoning explains the map-level consequence: tempo, "
    "objectives, waves, gold/experience swings, win-condition impact.\n"
    "8. why_it_mattered.micro_reasoning explains the in-moment mechanics available "
    "from evidence: timing, cooldown or item availability, positioning facts that "
    "the evidence supports.\n"
    "9. better_play describes the highest-value alternative decision for the reviewed "
    "moment, consistent with the evidence and the player's rank band.\n"
    "10. phase_guidance gives the role/rank-calibrated plan for early_game, mid_game, "
    "and late_game as general guidance connected to the reviewed pattern.\n"
    "\n"
    "POST-GAME BOUNDARY\n"
    "11. This is a post-game review. Never produce live tactical calls, active-match "
    "instructions, or claims about what the enemy is doing right now. Coach the next "
    "ranked game as preparation, not the current one.\n"
    "\n"
    "OUTPUT RULES\n"
    "12. Fill every schema field. Keep next_game_habit as one observable, checkable "
    "habit with a clear cue and success metric that fits the next three ranked games. "
    "Keep coach_verdict to one or two sentences. Do not repeat the entire evidence "
    "payload back; coach from it."
)


def coach_card_synthesis_output_schema_v2() -> StructuredOutputSchema:
    return StructuredOutputSchema(
        name="coach_card_synthesis_v2",
        schema_version=COACH_CARD_SYNTHESIS_OUTPUT_SCHEMA_V2,
        strict=True,
        schema={
            "type": "object",
            "additionalProperties": False,
            "properties": {
                "reviewed_moment": {"type": "string"},
                "coach_verdict": {"type": "string"},
                "what_happened": {"type": "string"},
                "why_it_mattered": {
                    "type": "object",
                    "additionalProperties": False,
                    "properties": {
                        "macro_reasoning": {"type": "string"},
                        "micro_reasoning": {"type": "string"},
                    },
                    "required": ["macro_reasoning", "micro_reasoning"],
                },
                "better_play": {"type": "string"},
                "primary_improvement": {"type": "string"},
                "positive_behavior": {"type": "string"},
                "next_game_habit": {"type": "string"},
                "matchup_guidance": {"type": "string"},
                "build_guidance": {"type": "string"},
                "phase_guidance": {
                    "type": "object",
                    "additionalProperties": False,
                    "properties": {
                        "early_game": {"type": "string"},
                        "mid_game": {"type": "string"},
                        "late_game": {"type": "string"},
                    },
                    "required": ["early_game", "mid_game", "late_game"],
                },
                "knowledge_based_notes": {
                    "type": "array",
                    "items": {"type": "string"},
                },
                "evidence_refs": {
                    "type": "array",
                    "items": {"type": "string"},
                },
            },
            "required": [
                "reviewed_moment",
                "coach_verdict",
                "what_happened",
                "why_it_mattered",
                "better_play",
                "primary_improvement",
                "positive_behavior",
                "next_game_habit",
                "matchup_guidance",
                "build_guidance",
                "phase_guidance",
                "knowledge_based_notes",
                "evidence_refs",
            ],
        },
    )


REQUIRED_SYNTHESIS_INPUT_FIELDS_V2: Final[tuple[str, ...]] = (
    "match_id",
    "review_window",
    "role",
    "rank_band",
    "rank_context_source",
    "coaching_depth",
    "coaching_depth_profile",
    "role_taxonomy_key",
    "habit_pattern_key",
    "candidate_claims",
    "evidence_items",
    "context_notes",
    "visible_limits",
)


class CoachCardSynthesisInputError(ValueError):
    def __init__(self, reason: str) -> None:
        super().__init__(reason)
        self.reason = reason


def validate_coach_card_synthesis_input_v2(
    synthesis_input: Mapping[str, Any],
) -> None:
    missing = tuple(
        field for field in REQUIRED_SYNTHESIS_INPUT_FIELDS_V2 if field not in synthesis_input
    )
    if missing:
        raise CoachCardSynthesisInputError(
            "coach card synthesis input is missing required fields: " + ", ".join(missing)
        )
    claims = synthesis_input.get("candidate_claims")
    if not isinstance(claims, Sequence) or isinstance(claims, (str, bytes)) or not claims:
        raise CoachCardSynthesisInputError(
            "coach card synthesis input requires at least one candidate claim"
        )
    role_value = synthesis_input.get("role")
    if not isinstance(role_value, str) or not role_value.strip():
        raise CoachCardSynthesisInputError("coach card synthesis input requires a subject role")
    rank_band_value = synthesis_input.get("rank_band")
    if not isinstance(rank_band_value, str) or not rank_band_value.strip():
        raise CoachCardSynthesisInputError("coach card synthesis input requires a rank band")


def build_coach_card_synthesis_envelope_v2(
    *,
    synthesis_input: Mapping[str, Any],
    model_version: str | None = None,
    quality_gate_result_ids: Sequence[str] = ("T-L2-UT-350",),
) -> OpenAIResponsesEnvelope:
    validate_coach_card_synthesis_input_v2(synthesis_input)
    user_content = json.dumps(dict(synthesis_input), sort_keys=True, separators=(",", ":"))
    return OpenAIResponsesEnvelope(
        purpose="synthesis",
        model_version=model_version or DEFAULT_COACH_CARD_MODEL_VERSION,
        prompt_version=COACH_CARD_SYNTHESIS_PROMPT_VERSION_V2,
        generator_version=TIMELINE_COACH_CARD_GENERATOR_VERSION_V2,
        input_schema_version=TIMELINE_COACH_CARD_INPUT_SCHEMA_V2,
        responses_input=(
            {"role": "system", "content": COACH_CARD_SYNTHESIS_SYSTEM_PROMPT_V2},
            {"role": "user", "content": user_content},
        ),
        structured_output_schema=coach_card_synthesis_output_schema_v2(),
        quality_gate_result_ids=tuple(quality_gate_result_ids),
    )
