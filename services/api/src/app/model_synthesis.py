"""API-side orchestration for role/rank-calibrated model Coach Card synthesis.

Builds the deterministic synthesis input from the evidence spine plus the
minute-by-minute coach notebook, resolves an OpenAI Responses provider (real
or cassette replay), executes one synthesis attempt, and packages the gated
result for report embedding. The deterministic claim spine and notebook
remain the source of truth: model prose is presentation that must pass the
existing uncited-fact and role/rank gates before publication, and any failure
falls back to the deterministic minute notebook with an honest reason.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Final

from workers.coach_card_synthesis import (
    ADVICE_OUTPUT_SECTIONS,
    ADVICE_OUTPUT_SECTIONS_V8,
    COACH_CARD_SYNTHESIS_OUTPUT_SCHEMA_V5,
    COACH_CARD_SYNTHESIS_OUTPUT_SCHEMA_V6,
    COACH_CARD_SYNTHESIS_PROMPT_VERSION_V7,
    COACH_CARD_SYNTHESIS_PROMPT_VERSION_V9,
    COACH_CARD_SYNTHESIS_PROMPT_VERSION_V10,
    COACHING_DEPTH_TIER_CONTRACTS,
    KNOWLEDGE_BASED_OUTPUT_SECTIONS,
    TERM_GATE_EXEMPT_OUTPUT_SECTIONS,
    TERM_GATE_EXEMPT_OUTPUT_SECTIONS_V8,
    CoachCardSynthesisInputError,
    build_coach_card_synthesis_envelope_v9,
    build_coach_card_synthesis_envelope_v10,
)
from workers.openai_contract import (
    AiProvider,
    OpenAICassetteReplayProvider,
    OpenAIContractError,
    OpenAIResponsesProvider,
)

from app.riot import (
    DerivedMatchCandidate,
    NormalizedMatchParticipantRow,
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
    "minute-notebook evidence shown with it; the recommendation language is general "
    "coaching knowledge, not an observed fact from this match."
)

# --- Report-upgrade (v9/v10) synthesis-input grounding blocks ---------------
# The v9/v10 prompts add four blocks on top of the v5 spine: coaching_depth_tier
# (which language contract to write at), game_stats (the subject's real final
# scoreboard), rank_benchmark_comparison (the only authorized source of "average
# player" numbers), and impact_moments (the deterministically scored key swings).
# They let the model cite exact numbers and calibrate its register without
# inventing anything — every value here is derived from the same evidence spine.

GAME_STATS_VERSION: Final[str] = "game-stats-v1"
IMPACT_MOMENTS_SCORING_VERSION: Final[str] = "impact-moments-v1"
# No verified population dataset exists yet, so entries ship empty and the prompt
# makes no comparison. The name says "none" deliberately: a real dataset must
# bump this AND gate citations behind a verified-source flag before any "typical
# for tier" number reaches a user — the version must never imply an estimate exists.
RANK_BENCHMARKS_VERSION: Final[str] = "rank-benchmarks-none-v1"

# Ranked tier -> (depth tier id, human label). Finer than the rank_band buckets:
# the language contract governs *how* densely to write; coaching_depth_profile
# still governs which patterns to prioritize.
_DEPTH_TIER_BY_RANK_TIER: Final[dict[str, tuple[str, str]]] = {
    "iron": ("foundational", "Foundational (Iron–Bronze)"),
    "bronze": ("foundational", "Foundational (Iron–Bronze)"),
    "silver": ("core", "Core (Silver–Gold)"),
    "gold": ("core", "Core (Silver–Gold)"),
    "platinum": ("advanced", "Advanced (Platinum–Emerald)"),
    "emerald": ("advanced", "Advanced (Platinum–Emerald)"),
    "diamond": ("expert", "Expert (Diamond)"),
    "master": ("elite", "Elite (Master+)"),
    "grandmaster": ("elite", "Elite (Master+)"),
    "challenger": ("elite", "Elite (Master+)"),
}
# Unknown rank -> the plain-language middle tier: clear writing never harms a
# strong player, but dense jargon does harm a new one, so under-estimate when
# the rank is unverified.
_DEFAULT_DEPTH_TIER: Final[tuple[str, str]] = ("core", "Core (Silver–Gold)")


def _normalized_rank_tier_key(rank_tier: str | None) -> str | None:
    # rank_tier reaching here is already the canonical single-word lowercase tier
    # (riot.py normalizes it and 422s anything else at ingestion); this is a light
    # case-fold guard at the trust boundary, not a second normalization scheme.
    if rank_tier is None or not rank_tier.strip():
        return None
    return rank_tier.strip().lower()


@dataclass(frozen=True, slots=True)
class ModelSynthesisOutcome:
    status: str
    provider_kind: str | None
    model_report_payload: Mapping[str, object] | None
    fallback_reason: str | None
    attempt: Mapping[str, object] | None
    exempt_section_keys: tuple[str, ...] = TERM_GATE_EXEMPT_OUTPUT_SECTIONS
    # Which synthesis contract produced the payload. The v7/v5 defaults apply to
    # deterministic-fallback outcomes; the model path stamps the general tier
    # v9/v5 and the deep tier v10/v6 explicitly.
    prompt_version: str = COACH_CARD_SYNTHESIS_PROMPT_VERSION_V7
    synthesis_schema_version: str = COACH_CARD_SYNTHESIS_OUTPUT_SCHEMA_V5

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


def build_timeline_synthesis_input_v5(
    *,
    candidate: DerivedMatchCandidate,
    claims: Sequence[TimelineCandidateClaim],
    minute_notebook: Mapping[str, object],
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
        "match_context": dict(
            minute_notebook.get("match_context", {})
            if isinstance(minute_notebook.get("match_context"), Mapping)
            else {}
        ),
        "minute_notebook": dict(minute_notebook),
        "timeline_windows": timeline_windows,
        "candidate_claims": [_claim_payload(claim) for claim in claims],
        "evidence_items": evidence_items,
        "context_notes": [_context_note_payload(note) for note in context_notes],
        "visible_limits": visible_limits,
    }


def resolve_coaching_depth_tier(*, rank_tier: str | None) -> dict[str, object]:
    """Map the subject's ranked tier to its coaching_depth_tier block.

    Returns the tier id, the normalized rank, a human label, and the verbatim
    language_contract the v9/v10 prompt must obey. Unknown ranks fall back to
    the plain-language 'core' tier.
    """
    normalized = _normalized_rank_tier_key(rank_tier)
    tier_id, label = _DEPTH_TIER_BY_RANK_TIER.get(normalized or "", _DEFAULT_DEPTH_TIER)
    return {
        "tier_id": tier_id,
        "rank_tier": normalized or "unknown",
        "label": label,
        "language_contract": COACHING_DEPTH_TIER_CONTRACTS[tier_id],
    }


def _subject_participant(
    candidate: DerivedMatchCandidate,
) -> NormalizedMatchParticipantRow | None:
    subject_participant_id = candidate.user_match_subject.participant_id
    for participant in candidate.participants:
        if participant.participant_id == subject_participant_id:
            return participant
    return None


def build_subject_game_stats(*, candidate: DerivedMatchCandidate) -> dict[str, object]:
    """The subject's final scoreboard — exact numbers the model may cite.

    Fails soft to just the stats version and duration if the subject participant
    cannot be located, so the block is always present for validation.
    """
    stats: dict[str, object] = {
        "stats_version": GAME_STATS_VERSION,
        "duration_seconds": candidate.match.game_duration_seconds,
    }
    subject = _subject_participant(candidate)
    if subject is None:
        return stats
    kill_participation = subject.kills + subject.assists
    kda = (
        float(kill_participation)
        if subject.deaths == 0
        else round(kill_participation / subject.deaths, 2)
    )
    stats.update(
        {
            "champion": subject.champion_name,
            "win": subject.win,
            "kills": subject.kills,
            "deaths": subject.deaths,
            "assists": subject.assists,
            "kda": kda,
        }
    )
    return stats


def build_rank_benchmark_comparison(
    *, rank_tier: str | None, rank_context_source: str, role: str
) -> dict[str, object]:
    """The rank-benchmark envelope for the v9/v10 'typical player' comparisons.

    entries stays empty until a verified population dataset exists: the prompt
    makes no 'average player' claim while it is empty, so this is honest wiring
    (correct tier/role provenance) rather than fabricated numbers. tier_source
    records how the tier was established so a future dataset never cites a
    self-declared rank as if it were a verified Riot tier.
    """
    normalized = _normalized_rank_tier_key(rank_tier)
    if normalized is None:
        tier_source = "unknown"
    elif rank_context_source == "verified_riot_ranked_tier":
        tier_source = "rank_tier"
    else:
        tier_source = rank_context_source or "user_declared_unverified"
    return {
        "benchmarks_version": RANK_BENCHMARKS_VERSION,
        "tier_used": normalized or "unknown",
        "tier_source": tier_source,
        "role_used": role,
        "entries": [],
    }


def build_impact_moments(
    *,
    candidate: DerivedMatchCandidate,
    claims: Sequence[TimelineCandidateClaim],
) -> dict[str, object]:
    """The key moments, sourced from the validated claims the model already sees.

    Negatives come from the improvement claims, positives from positive_behavior
    claims — the report can never contradict them because they ARE the spine.
    confidence is the claim's evidence confidence (how well the evidence supports
    it), not a swing magnitude; entries sort by it only to order best-supported
    first.

    Timestamps are anchored ONLY when the claim's review window truly marks its
    moment. Improvement claims carry their real mistake window, so its clock is
    an honest anchor. positive_behavior claims reuse the primary mistake window's
    id as a placeholder (riot.py), so stamping that clock would assert a false
    time for a differently-timed strength; those stay unanchored and the model
    takes any time from the summary text instead.
    """
    windows_by_id = {
        window.id: window for window in candidate.derived_result.review_windows
    }

    def _entry(claim: TimelineCandidateClaim, *, anchored: bool) -> dict[str, object]:
        window = windows_by_id.get(claim.review_window_id) if anchored else None
        return {
            "timestamp": (
                review_window_timestamp_label(window) if window is not None else ""
            ),
            "summary": claim.claim_text,
            "claim_type": claim.claim_type,
            "confidence": round(claim.confidence, 3),
        }

    positive_claims = [
        claim for claim in claims if claim.claim_role == "positive_behavior"
    ]
    negative_claims = [
        claim for claim in claims if claim.claim_role != "positive_behavior"
    ]
    positive_claims.sort(key=lambda claim: claim.confidence, reverse=True)
    negative_claims.sort(key=lambda claim: claim.confidence, reverse=True)
    return {
        "scoring_version": IMPACT_MOMENTS_SCORING_VERSION,
        "positives": [_entry(claim, anchored=False) for claim in positive_claims],
        "negatives": [_entry(claim, anchored=True) for claim in negative_claims],
    }


def build_timeline_synthesis_input_v6(
    *,
    candidate: DerivedMatchCandidate,
    claims: Sequence[TimelineCandidateClaim],
    minute_notebook: Mapping[str, object],
    context_notes: Sequence[ReviewedMomentContextNote] = (),
) -> dict[str, object]:
    """The v5 spine plus the four report-upgrade grounding blocks (input v6).

    build_timeline_synthesis_input_v5 raises when there are no claims, so the
    primary claim used for tier/role resolution below is always present.
    """
    synthesis_input = build_timeline_synthesis_input_v5(
        candidate=candidate,
        claims=claims,
        minute_notebook=minute_notebook,
        context_notes=context_notes,
    )
    primary_claim = claims[0]
    synthesis_input["coaching_depth_tier"] = resolve_coaching_depth_tier(
        rank_tier=primary_claim.rank_tier
    )
    synthesis_input["game_stats"] = build_subject_game_stats(candidate=candidate)
    synthesis_input["rank_benchmark_comparison"] = build_rank_benchmark_comparison(
        rank_tier=primary_claim.rank_tier,
        rank_context_source=primary_claim.rank_context_source,
        role=primary_claim.role,
    )
    synthesis_input["impact_moments"] = build_impact_moments(
        candidate=candidate, claims=claims
    )
    return synthesis_input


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


# Full-game VOD evidence can put 30+ visual facts in one minute bucket; the
# report keeps them all, but the model input caps per-minute vod facts so the
# synthesis prompt stays inside the provider context window.
_MAX_VOD_FACTS_PER_MINUTE_FOR_MODEL: Final[int] = 10


def _cap_notebook_vod_facts_for_model(
    minute_notebook: Mapping[str, object],
) -> dict[str, object]:
    notebook = dict(minute_notebook)
    minutes = notebook.get("minutes")
    if not isinstance(minutes, Sequence) or isinstance(minutes, (str, bytes)):
        return notebook
    capped_minutes: list[object] = []
    for minute in minutes:
        if not isinstance(minute, Mapping):
            capped_minutes.append(minute)
            continue
        facts = minute.get("facts")
        if not isinstance(facts, Sequence) or isinstance(facts, (str, bytes)):
            capped_minutes.append(dict(minute))
            continue
        kept: list[object] = []
        vod_count = 0
        for fact in facts:
            basis = fact.get("basis") if isinstance(fact, Mapping) else None
            if basis == "vod_frame":
                vod_count += 1
                if vod_count > _MAX_VOD_FACTS_PER_MINUTE_FOR_MODEL:
                    continue
            kept.append(fact)
        capped_minute = dict(minute)
        capped_minute["facts"] = kept
        capped_minutes.append(capped_minute)
    notebook["minutes"] = capped_minutes
    return notebook


def generate_model_coach_card_payload(
    *,
    candidate: DerivedMatchCandidate,
    claims: Sequence[TimelineCandidateClaim],
    minute_notebook: Mapping[str, object],
    context_notes: Sequence[ReviewedMomentContextNote] = (),
    settings: ApiSettings | None = None,
    provider: AiProvider | None = None,
    provider_kind: str | None = None,
    analysis_depth: str = "general",
) -> ModelSynthesisOutcome:
    resolved_settings = settings if settings is not None else ApiSettings()
    deep = analysis_depth == "deep"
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
        synthesis_input = build_timeline_synthesis_input_v6(
            candidate=candidate,
            claims=claims,
            # Always cap per-minute vod_frame facts. It is a no-op when a minute
            # has <=10 (the general path carries no VOD facts at all), but it must
            # also protect the "auto" tier: auto merges VOD evidence when it
            # exists yet is not "deep", so gating the cap on `deep` let an
            # uncapped VOD-laden notebook overflow the synthesis context window.
            minute_notebook=_cap_notebook_vod_facts_for_model(minute_notebook),
            context_notes=context_notes,
        )
        if deep:
            envelope = build_coach_card_synthesis_envelope_v10(
                synthesis_input=synthesis_input,
                model_version=(
                    resolved_settings.openai_coach_model_deep
                    or resolved_settings.openai_coach_model
                ),
            )
        else:
            envelope = build_coach_card_synthesis_envelope_v9(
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
        exempt_section_keys=(
            TERM_GATE_EXEMPT_OUTPUT_SECTIONS_V8 if deep else TERM_GATE_EXEMPT_OUTPUT_SECTIONS
        ),
        prompt_version=(
            COACH_CARD_SYNTHESIS_PROMPT_VERSION_V10
            if deep
            else COACH_CARD_SYNTHESIS_PROMPT_VERSION_V9
        ),
        synthesis_schema_version=(
            COACH_CARD_SYNTHESIS_OUTPUT_SCHEMA_V6
            if deep
            else COACH_CARD_SYNTHESIS_OUTPUT_SCHEMA_V5
        ),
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
    advice_sections = (
        ADVICE_OUTPUT_SECTIONS_V8
        if outcome.synthesis_schema_version == COACH_CARD_SYNTHESIS_OUTPUT_SCHEMA_V6
        else ADVICE_OUTPUT_SECTIONS
    )
    section_support: dict[str, object] = {}
    for section_key in payload:
        if section_key == "evidence_refs":
            continue
        if section_key in KNOWLEDGE_BASED_OUTPUT_SECTIONS:
            section_support[section_key] = {
                "support_label": "knowledge_based",
                "visible_limits": [MODEL_SYNTHESIS_KNOWLEDGE_LIMIT],
            }
        elif section_key in advice_sections:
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
        "synthesis_schema_version": outcome.synthesis_schema_version,
        "prompt_version": outcome.prompt_version,
        "provider_kind": outcome.provider_kind,
        "sections": payload,
        "section_support": section_support,
        "attempt": dict(outcome.attempt) if outcome.attempt is not None else None,
        "post_game_only": True,
    }
