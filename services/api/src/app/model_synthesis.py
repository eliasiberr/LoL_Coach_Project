"""API-side orchestration for role/rank-calibrated model Coach Card synthesis.

Builds the deterministic synthesis input from the evidence spine, resolves an
OpenAI Responses provider (real or cassette replay), executes one synthesis
attempt, and packages the gated result for report embedding. The deterministic
claim spine remains the source of truth: model prose is presentation that must
pass the existing uncited-fact and role/rank gates before publication, and any
failure falls back to the deterministic Coach Card with an honest reason.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Final

from workers.coach_card_synthesis import (
    ADVICE_OUTPUT_SECTIONS,
    COACH_CARD_SYNTHESIS_OUTPUT_SCHEMA_V3,
    COACH_CARD_SYNTHESIS_PROMPT_VERSION_V3,
    KNOWLEDGE_BASED_OUTPUT_SECTIONS,
    TERM_GATE_EXEMPT_OUTPUT_SECTIONS,
    CoachCardSynthesisInputError,
    build_coach_card_synthesis_envelope_v3,
)
from workers.openai_contract import (
    AiProvider,
    OpenAICassetteReplayProvider,
    OpenAIContractError,
    OpenAIResponsesProvider,
)

from app.riot import (
    DerivedMatchCandidate,
    ReviewedMomentContextNote,
    ReviewWindowRow,
    TimelineCandidateClaim,
    build_mistake_timeline,
    review_window_timestamp_label,
)
from app.settings import ApiSettings

MODEL_SYNTHESIS_KNOWLEDGE_LIMIT: Final[str] = (
    "This section is general role/rank guidance (knowledge_based); it is not an "
    "observed fact from this match's reviewed evidence."
)

MODEL_SYNTHESIS_ADVICE_LIMIT: Final[str] = (
    "This is a coaching recommendation (knowledge_based) anchored to the timestamped "
    "timeline evidence shown with it; the recommendation language is general coaching "
    "knowledge, not an observed fact from this match."
)

EVIDENCE_TIED_OUTPUT_SECTIONS: Final[tuple[str, ...]] = (
    "reviewed_moment",
    "coach_verdict",
    "what_happened",
    "why_it_mattered",
    "better_play",
    "primary_improvement",
    "positive_behavior",
)


@dataclass(frozen=True, slots=True)
class ModelSynthesisOutcome:
    status: str
    provider_kind: str | None
    model_report_payload: Mapping[str, object] | None
    fallback_reason: str | None
    attempt: Mapping[str, object] | None
    exempt_section_keys: tuple[str, ...] = TERM_GATE_EXEMPT_OUTPUT_SECTIONS

    def as_dict(self) -> dict[str, object]:
        return asdict(self)


def review_window_label(window: ReviewWindowRow) -> str:
    return f"{review_window_timestamp_label(window)} {window.window_type}"


def _claim_payload(claim: TimelineCandidateClaim) -> dict[str, object]:
    return {
        "claim_id": claim.id,
        "claim_role": claim.claim_role,
        "claim_type": claim.claim_type,
        "claim_text": claim.claim_text,
        "support_label": claim.support_label,
        "confidence": claim.confidence,
        "confidence_reason": claim.confidence_reason,
        "known": list(claim.known),
        "inferred": list(claim.inferred),
        "unknown": list(claim.unknown),
        "data_limitations": list(claim.data_limitations),
        "evidence_refs": [ref.evidence_item_id for ref in claim.evidence_refs],
    }


def _context_note_payload(note: ReviewedMomentContextNote) -> dict[str, object]:
    return {
        "note_type": note.note_type,
        "title": note.title,
        "summary": note.summary,
        "support_label": note.support_label,
        "known": list(note.known),
        "inferred": list(note.inferred),
        "unknown": list(note.unknown),
    }


def build_timeline_synthesis_input_v3(
    *,
    candidate: DerivedMatchCandidate,
    claims: Sequence[TimelineCandidateClaim],
    context_notes: Sequence[ReviewedMomentContextNote] = (),
) -> dict[str, object]:
    if not claims:
        raise CoachCardSynthesisInputError(
            "model synthesis requires at least one validated candidate claim"
        )
    primary_claim = claims[0]
    windows_by_id = {window.id: window for window in candidate.derived_result.review_windows}
    selected_window = windows_by_id.get(primary_claim.review_window_id)
    window_label = (
        review_window_label(selected_window)
        if selected_window is not None
        else primary_claim.review_window_id
    )
    timeline_windows = [
        dict(entry)
        for entry in build_mistake_timeline(
            candidate=candidate,
            selected_review_window_id=primary_claim.review_window_id,
        )
    ]
    evidence_items = [
        {
            "evidence_id": item.id,
            "evidence_type": item.evidence_type,
            "support_label": item.support_label,
            "summary": item.summary,
        }
        for item in candidate.derived_result.evidence_items
        if item.retrieval_allowed and item.source_deleted_at is None
    ]
    visible_limits: list[str] = []
    for claim in claims:
        for limit in claim.visible_limits:
            if limit not in visible_limits:
                visible_limits.append(limit)
    return {
        "match_id": primary_claim.riot_match_id,
        "review_window": window_label,
        "role": primary_claim.role,
        "rank_band": primary_claim.rank_band,
        "rank_context_source": primary_claim.rank_context_source,
        "rank_tier": primary_claim.rank_tier,
        "coaching_depth": primary_claim.coaching_depth,
        "coaching_depth_profile": dict(primary_claim.coaching_depth_profile),
        "role_taxonomy_key": primary_claim.role_taxonomy_key,
        "habit_pattern_key": primary_claim.habit_pattern_key,
        "timeline_windows": timeline_windows,
        "candidate_claims": [_claim_payload(claim) for claim in claims],
        "evidence_items": evidence_items,
        "context_notes": [_context_note_payload(note) for note in context_notes],
        "visible_limits": visible_limits,
    }


def authorized_context_note_text(
    context_notes: Sequence[ReviewedMomentContextNote],
) -> str:
    text_parts: list[str] = []
    for note in context_notes:
        text_parts.extend((note.title, note.summary, *note.known, *note.inferred, *note.unknown))
    return " ".join(text_parts)


def resolve_coach_synthesis_provider(
    settings: ApiSettings | None = None,
) -> tuple[AiProvider | None, str | None, str | None]:
    resolved_settings = settings if settings is not None else ApiSettings()
    if not resolved_settings.coach_model_synthesis_enabled:
        return None, None, "model_synthesis_disabled"
    cassette_dir = resolved_settings.openai_cassette_dir
    if cassette_dir is not None and cassette_dir.strip():
        return (
            OpenAICassetteReplayProvider(cassette_dir=Path(cassette_dir.strip())),
            "cassette_replay",
            None,
        )
    api_key = resolved_settings.openai_api_key
    if api_key is None or not api_key.strip():
        return None, None, "openai_api_key_missing"
    try:
        provider = OpenAIResponsesProvider(api_key=api_key.strip())
    except OpenAIContractError as exc:
        return None, None, exc.error_code
    return provider, "openai_responses", None


def generate_model_coach_card_payload(
    *,
    candidate: DerivedMatchCandidate,
    claims: Sequence[TimelineCandidateClaim],
    context_notes: Sequence[ReviewedMomentContextNote] = (),
    settings: ApiSettings | None = None,
    provider: AiProvider | None = None,
    provider_kind: str | None = None,
) -> ModelSynthesisOutcome:
    resolved_settings = settings if settings is not None else ApiSettings()
    resolved_provider = provider
    resolved_provider_kind = provider_kind
    if resolved_provider is None:
        resolved_provider, resolved_provider_kind, unavailable_reason = (
            resolve_coach_synthesis_provider(resolved_settings)
        )
        if resolved_provider is None:
            return ModelSynthesisOutcome(
                status="model_unavailable",
                provider_kind=None,
                model_report_payload=None,
                fallback_reason=unavailable_reason,
                attempt=None,
            )
    try:
        synthesis_input = build_timeline_synthesis_input_v3(
            candidate=candidate,
            claims=claims,
            context_notes=context_notes,
        )
        envelope = build_coach_card_synthesis_envelope_v3(
            synthesis_input=synthesis_input,
            model_version=resolved_settings.openai_coach_model,
        )
        response = resolved_provider.create_response(envelope)
    except (CoachCardSynthesisInputError, OpenAIContractError) as exc:
        reason = exc.error_code if isinstance(exc, OpenAIContractError) else "invalid_input"
        return ModelSynthesisOutcome(
            status="model_failed",
            provider_kind=resolved_provider_kind,
            model_report_payload=None,
            fallback_reason=reason,
            attempt=None,
        )
    except Exception:  # noqa: BLE001 - provider/network failures must fall back safely
        return ModelSynthesisOutcome(
            status="model_failed",
            provider_kind=resolved_provider_kind,
            model_report_payload=None,
            fallback_reason="provider_request_failed",
            attempt=None,
        )
    artifact = response.attempt_artifact
    attempt_payload: dict[str, object] = {
        "provider": "openai",
        "purpose": artifact.purpose,
        "model_version": artifact.model_version,
        "prompt_version": artifact.prompt_version,
        "generator_version": artifact.generator_version,
        "input_schema_version": artifact.input_schema_version,
        "input_digest": artifact.input_digest,
        "output_schema_version": artifact.output_schema_version,
        "output_digest": artifact.output_digest,
        "estimated_cost_usd": artifact.cost_metadata.estimated_cost_usd,
        "total_tokens": artifact.cost_metadata.total_tokens,
        "response_status": response.status,
    }
    return ModelSynthesisOutcome(
        status="model_synthesized",
        provider_kind=resolved_provider_kind,
        model_report_payload=dict(response.structured_output),
        fallback_reason=None,
        attempt=attempt_payload,
    )


def build_model_synthesis_report_section(
    *,
    outcome: ModelSynthesisOutcome,
    primary_support_label: str,
    visible_limits: Sequence[str],
) -> dict[str, object] | None:
    if outcome.model_report_payload is None:
        return None
    payload = dict(outcome.model_report_payload)
    section_support: dict[str, object] = {}
    for section_key in payload:
        if section_key == "evidence_refs":
            continue
        if section_key in KNOWLEDGE_BASED_OUTPUT_SECTIONS:
            section_support[section_key] = {
                "support_label": "knowledge_based",
                "visible_limits": [MODEL_SYNTHESIS_KNOWLEDGE_LIMIT],
            }
        elif section_key in ADVICE_OUTPUT_SECTIONS:
            section_support[section_key] = {
                "support_label": "knowledge_based",
                "visible_limits": [MODEL_SYNTHESIS_ADVICE_LIMIT],
            }
        else:
            section_support[section_key] = {
                "support_label": primary_support_label,
                "visible_limits": list(visible_limits),
            }
    return {
        "synthesis_schema_version": COACH_CARD_SYNTHESIS_OUTPUT_SCHEMA_V3,
        "prompt_version": COACH_CARD_SYNTHESIS_PROMPT_VERSION_V3,
        "provider_kind": outcome.provider_kind,
        "sections": payload,
        "section_support": section_support,
        "attempt": dict(outcome.attempt) if outcome.attempt is not None else None,
        "post_game_only": True,
    }
