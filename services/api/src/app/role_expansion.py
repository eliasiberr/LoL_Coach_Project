"""Layer 7 role-expansion contracts.

The first expansion role is jungle. These helpers keep the expansion post-game,
tenant-scoped, and evidence-aware before any report, habit, or model context uses
role-specific coaching modules.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Final, Literal

from app.active_match_lockout import (
    ActiveMatchLockoutError,
    assert_post_game_source_session,
)
from app.tenant import TenantIsolationError, TenantScope, assert_tenant_match

RoleKey = Literal["adc", "jungle"]
RoleModuleKey = Literal[
    "reviewed_moment_selection",
    "clear_quality",
    "pathing_choice",
    "lane_priority_read",
    "win_condition_alignment",
    "gank_selection",
    "countergank_cover",
    "objective_sequencing",
    "reset_timing",
    "invade_window",
    "build_rune_fit",
    "teamfight_positioning",
]
SupportLabel = Literal[
    "vod_confirmed",
    "timeline_supported",
    "local_log_supported",
    "stat_inferred",
    "knowledge_based",
    "limited_data",
]
EvidenceScope = Literal[
    "timeline",
    "derived_metric",
    "replay_world_vod",
    "replay_player_fog_vod",
    "uploaded_player_pov_vod",
    "local_log",
    "knowledge",
]

LAYER_7_SCHEMA_VERSION: Final[str] = "l7.role-expansion.v1"
FIRST_EXPANSION_ROLE: Final[RoleKey] = "jungle"
SUPPORTED_LAYER_7_ROLES: Final[tuple[RoleKey, ...]] = ("adc", "jungle")
CANONICAL_SUPPORT_LABELS: Final[frozenset[str]] = frozenset(
    {
        "vod_confirmed",
        "timeline_supported",
        "local_log_supported",
        "stat_inferred",
        "knowledge_based",
        "limited_data",
    }
)


@dataclass(frozen=True, slots=True)
class Layer7GateViolation:
    check_id: str
    error_code: str
    reason: str
    blocked_resource: str

    def as_quality_check_row(self) -> dict[str, str]:
        return {
            "check_id": self.check_id,
            "status": "blocked",
            "error_code": self.error_code,
            "reason": self.reason,
            "blocked_resource": self.blocked_resource,
        }


class Layer7RoleExpansionError(ValueError):
    def __init__(self, violation: Layer7GateViolation) -> None:
        super().__init__(violation.reason)
        self.violation = violation


@dataclass(frozen=True, slots=True)
class RoleExpansionReadinessSignals:
    adc_loop_quality_passed: bool
    adc_retention_signal_passed: bool
    adc_willingness_to_pay_signal_passed: bool
    mvp_scope_override: bool = False
    override_reason: str | None = None


@dataclass(frozen=True, slots=True)
class RoleExpansionReadinessDecision:
    target_role: RoleKey
    allowed: bool
    check_id: str
    blocking_reasons: tuple[str, ...]
    audit_reason: str


@dataclass(frozen=True, slots=True)
class ReviewedMomentTaxonomyItem:
    taxonomy_key: str
    role: RoleKey
    module_key: RoleModuleKey
    title: str
    primary_evidence_scopes: tuple[EvidenceScope, ...]
    supported_habit_pattern_keys: tuple[str, ...]
    player_pov_required: bool = False


@dataclass(frozen=True, slots=True)
class RoleHabitPattern:
    pattern_key: str
    role: RoleKey
    cue: str
    action: str
    success_metric: str
    future_evidence_requirement: str


@dataclass(frozen=True, slots=True)
class RoleEvidenceSupport:
    support_label: SupportLabel
    evidence_scope: EvidenceScope
    confidence: float
    player_pov_available: bool = False


@dataclass(frozen=True, slots=True)
class RoleQualityGateResult:
    ok: bool
    errors: tuple[Layer7GateViolation, ...]


@dataclass(frozen=True, slots=True)
class RoleAnalysisContext:
    schema_version: str
    tenant_id: str
    user_id: str
    source_session_state: str
    target_role: RoleKey
    champion_name: str
    rank_tier: str
    enabled_modules: tuple[RoleModuleKey, ...]
    taxonomy_keys: tuple[str, ...]
    habit_pattern_keys: tuple[str, ...]
    post_game_only: bool = True
    live_coaching_enabled: bool = False
    native_capture_required: bool = False


LAYER_7_TAXONOMY: Final[tuple[ReviewedMomentTaxonomyItem, ...]] = (
    ReviewedMomentTaxonomyItem(
        taxonomy_key="adc_death_before_objective",
        role="adc",
        module_key="reviewed_moment_selection",
        title="ADC death before objective setup",
        primary_evidence_scopes=("timeline", "derived_metric", "replay_world_vod"),
        supported_habit_pattern_keys=("adc_reset_before_objective",),
    ),
    ReviewedMomentTaxonomyItem(
        taxonomy_key="jungle_first_clear_quality",
        role="jungle",
        module_key="clear_quality",
        title="First clear quality and first tempo window",
        primary_evidence_scopes=("timeline", "derived_metric", "replay_world_vod"),
        supported_habit_pattern_keys=("jungle_first_clear_to_tempo_checkpoint",),
    ),
    ReviewedMomentTaxonomyItem(
        taxonomy_key="jungle_wrong_side_pathing",
        role="jungle",
        module_key="pathing_choice",
        title="Pathing away from the played-through win condition",
        primary_evidence_scopes=("timeline", "derived_metric", "replay_world_vod"),
        supported_habit_pattern_keys=("jungle_path_toward_win_condition",),
    ),
    ReviewedMomentTaxonomyItem(
        taxonomy_key="jungle_lane_priority_mismatch",
        role="jungle",
        module_key="lane_priority_read",
        title="Gank, cover, or objective choice made against lane priority",
        primary_evidence_scopes=("timeline", "derived_metric", "replay_world_vod"),
        supported_habit_pattern_keys=("jungle_check_lane_priority_before_crossing_river",),
    ),
    ReviewedMomentTaxonomyItem(
        taxonomy_key="jungle_reset_before_objective",
        role="jungle",
        module_key="objective_sequencing",
        title="Reset timing before objective setup",
        primary_evidence_scopes=("timeline", "derived_metric", "replay_world_vod"),
        supported_habit_pattern_keys=("jungle_reset_before_spawn_timer",),
    ),
    ReviewedMomentTaxonomyItem(
        taxonomy_key="jungle_invade_without_cover",
        role="jungle",
        module_key="invade_window",
        title="Invade window without visible lane cover",
        primary_evidence_scopes=("timeline", "derived_metric", "replay_world_vod"),
        supported_habit_pattern_keys=("jungle_invade_only_with_cover_or_timer",),
    ),
)

ROLE_HABIT_PATTERNS: Final[tuple[RoleHabitPattern, ...]] = (
    RoleHabitPattern(
        pattern_key="adc_reset_before_objective",
        role="adc",
        cue="Objective is under 75 seconds and spendable gold is meaningful.",
        action="Recall or ping off the fight before the wave locks you in place.",
        success_metric="Arrive to the objective setup alive and spent.",
        future_evidence_requirement="Next three ranked ADC games with timeline objective windows.",
    ),
    RoleHabitPattern(
        pattern_key="jungle_first_clear_to_tempo_checkpoint",
        role="jungle",
        cue="First clear reaches the first contested lane or scuttle timing.",
        action="Compare your clear exit to lane priority before committing.",
        success_metric="First action is toward a lane with setup or a safe tempo reset.",
        future_evidence_requirement="Next three ranked jungle games with clear checkpoints.",
    ),
    RoleHabitPattern(
        pattern_key="jungle_path_toward_win_condition",
        role="jungle",
        cue="Leaving base or finishing a camp with two possible sides to path toward.",
        action="Path toward the lane or objective that matches the post-game win condition read.",
        success_metric="First post-reset action supports the selected win condition side.",
        future_evidence_requirement="Next three ranked jungle games with objective setup windows.",
    ),
    RoleHabitPattern(
        pattern_key="jungle_check_lane_priority_before_crossing_river",
        role="jungle",
        cue="About to cross river for gank, invade, or objective setup.",
        action="Check allied lane priority before cover, trade, or reset decisions.",
        success_metric="Cross-river actions have lane priority or are traded elsewhere.",
        future_evidence_requirement="Next three ranked jungle games with lane-priority windows.",
    ),
    RoleHabitPattern(
        pattern_key="jungle_reset_before_spawn_timer",
        role="jungle",
        cue="Neutral objective spawns in 60-90 seconds.",
        action="Reset, spend, and path out before the setup window starts.",
        success_metric="Arrive before spawn with items and control setup started.",
        future_evidence_requirement="Next three ranked jungle games with objective spawn windows.",
    ),
    RoleHabitPattern(
        pattern_key="jungle_invade_only_with_cover_or_timer",
        role="jungle",
        cue="Enemy camps are likely up but lane cover is uncertain.",
        action="Invade only with lane priority, visible enemy location, or a safe cross-map trade.",
        success_metric="No unsupported invade deaths before the next objective setup.",
        future_evidence_requirement="Next three ranked jungle games with invade windows.",
    ),
)

MODULE_EVIDENCE_SCOPES: Final[dict[RoleModuleKey, frozenset[EvidenceScope]]] = {
    "reviewed_moment_selection": frozenset({"timeline", "derived_metric", "replay_world_vod"}),
    "clear_quality": frozenset({"timeline", "derived_metric", "replay_world_vod", "local_log"}),
    "pathing_choice": frozenset({"timeline", "derived_metric", "replay_world_vod", "local_log"}),
    "lane_priority_read": frozenset({"timeline", "derived_metric", "replay_world_vod"}),
    "win_condition_alignment": frozenset({"timeline", "derived_metric", "knowledge"}),
    "gank_selection": frozenset({"timeline", "derived_metric", "replay_world_vod"}),
    "countergank_cover": frozenset({"timeline", "derived_metric", "replay_world_vod"}),
    "objective_sequencing": frozenset({"timeline", "derived_metric", "replay_world_vod"}),
    "reset_timing": frozenset({"timeline", "derived_metric", "replay_world_vod"}),
    "invade_window": frozenset({"timeline", "derived_metric", "replay_world_vod"}),
    "build_rune_fit": frozenset({"timeline", "knowledge"}),
    "teamfight_positioning": frozenset({"replay_world_vod", "uploaded_player_pov_vod"}),
}

ROLE_ALLOWED_MODULES: Final[dict[RoleKey, frozenset[RoleModuleKey]]] = {
    "adc": frozenset(
        {
            "reviewed_moment_selection",
            "win_condition_alignment",
            "build_rune_fit",
            "teamfight_positioning",
            "reset_timing",
        }
    ),
    "jungle": frozenset(
        {
            "reviewed_moment_selection",
            "clear_quality",
            "pathing_choice",
            "lane_priority_read",
            "win_condition_alignment",
            "gank_selection",
            "countergank_cover",
            "objective_sequencing",
            "reset_timing",
            "invade_window",
            "build_rune_fit",
        }
    ),
}


def evaluate_role_expansion_readiness(
    *,
    target_role: RoleKey,
    signals: RoleExpansionReadinessSignals,
) -> RoleExpansionReadinessDecision:
    _require_supported_role(target_role)
    if target_role != FIRST_EXPANSION_ROLE:
        return RoleExpansionReadinessDecision(
            target_role=target_role,
            allowed=False,
            check_id="T-L7-SEC-001",
            blocking_reasons=("only_jungle_is_the_first_layer_7_expansion_role",),
            audit_reason="Layer 7 starts with jungle before any broader role expansion.",
        )

    if signals.mvp_scope_override:
        reason = _optional_non_empty(signals.override_reason)
        if reason is None:
            return RoleExpansionReadinessDecision(
                target_role=target_role,
                allowed=False,
                check_id="T-L7-SEC-001",
                blocking_reasons=("mvp_scope_override_requires_audit_reason",),
                audit_reason="Scope overrides must leave an auditable reason.",
            )
        return RoleExpansionReadinessDecision(
            target_role=target_role,
            allowed=True,
            check_id="T-L7-SEC-001",
            blocking_reasons=(),
            audit_reason=reason,
        )

    missing: list[str] = []
    if not signals.adc_loop_quality_passed:
        missing.append("adc_loop_quality_not_proven")
    if not signals.adc_retention_signal_passed:
        missing.append("adc_retention_not_proven")
    if not signals.adc_willingness_to_pay_signal_passed:
        missing.append("adc_willingness_to_pay_not_proven")

    return RoleExpansionReadinessDecision(
        target_role=target_role,
        allowed=not missing,
        check_id="T-L7-SEC-001",
        blocking_reasons=tuple(missing),
        audit_reason=(
            "ADC loop quality, retention, and willingness-to-pay signals passed."
            if not missing
            else "Layer 7 role expansion remains blocked until ADC proof signals pass."
        ),
    )


def taxonomy_for_role(role: RoleKey) -> tuple[ReviewedMomentTaxonomyItem, ...]:
    _require_supported_role(role)
    return tuple(item for item in LAYER_7_TAXONOMY if item.role == role)


def habit_patterns_for_role(role: RoleKey) -> tuple[RoleHabitPattern, ...]:
    _require_supported_role(role)
    return tuple(pattern for pattern in ROLE_HABIT_PATTERNS if pattern.role == role)


def build_role_analysis_context(
    *,
    scope: TenantScope,
    source_session_state: str,
    target_role: RoleKey,
    champion_name: str,
    rank_tier: str,
    requested_modules: tuple[RoleModuleKey, ...],
    readiness_decision: RoleExpansionReadinessDecision,
    resource_tenant_id: str,
    resource_user_id: str,
) -> RoleAnalysisContext:
    try:
        finalized_state = assert_post_game_source_session(
            source_session_state,
            operation="role_expansion_analysis",
        )
    except ActiveMatchLockoutError as exc:
        raise Layer7RoleExpansionError(
            Layer7GateViolation(
                check_id="T-L7-SEC-001",
                error_code=exc.violation.error_code,
                reason=exc.violation.reason,
                blocked_resource=exc.violation.blocked_operation,
            )
        ) from exc

    try:
        assert_tenant_match(
            scope,
            resource_tenant_id=resource_tenant_id,
            resource_user_id=resource_user_id,
            resource_name="role_expansion_context",
        )
    except TenantIsolationError as exc:
        raise Layer7RoleExpansionError(
            Layer7GateViolation(
                check_id="T-L7-SEC-001",
                error_code=exc.violation.error_code,
                reason=exc.violation.reason,
                blocked_resource=exc.violation.blocked_resource,
            )
        ) from exc

    _require_supported_role(target_role)
    if not readiness_decision.allowed or readiness_decision.target_role != target_role:
        raise Layer7RoleExpansionError(
            Layer7GateViolation(
                check_id=readiness_decision.check_id,
                error_code="role_expansion_readiness_blocked",
                reason="Layer 7 role expansion requires an allowed readiness decision.",
                blocked_resource="role_expansion_readiness",
            )
        )

    normalized_champion = _required_non_empty("champion_name", champion_name)
    normalized_rank = _required_non_empty("rank_tier", rank_tier)
    if not requested_modules:
        raise Layer7RoleExpansionError(
            Layer7GateViolation(
                check_id="T-L7-UT-003",
                error_code="role_module_required",
                reason="Role/champion analysis requires at least one role-specific module.",
                blocked_resource="role_analysis_modules",
            )
        )

    allowed_modules = ROLE_ALLOWED_MODULES[target_role]
    unsupported_modules = tuple(
        module for module in requested_modules if module not in allowed_modules
    )
    if unsupported_modules:
        raise Layer7RoleExpansionError(
            Layer7GateViolation(
                check_id="T-L7-UT-001",
                error_code="role_module_mismatch",
                reason=f"{target_role} cannot use modules: {', '.join(unsupported_modules)}",
                blocked_resource="role_analysis_modules",
            )
        )

    taxonomy = taxonomy_for_role(target_role)
    habits = habit_patterns_for_role(target_role)
    return RoleAnalysisContext(
        schema_version=LAYER_7_SCHEMA_VERSION,
        tenant_id=scope.tenant_id,
        user_id=scope.user_id,
        source_session_state=finalized_state,
        target_role=target_role,
        champion_name=normalized_champion,
        rank_tier=normalized_rank,
        enabled_modules=requested_modules,
        taxonomy_keys=tuple(item.taxonomy_key for item in taxonomy),
        habit_pattern_keys=tuple(pattern.pattern_key for pattern in habits),
    )


def validate_role_specific_claim(
    *,
    target_role: RoleKey,
    participant_role: RoleKey,
    module_key: RoleModuleKey,
    habit_pattern_key: str,
    evidence: RoleEvidenceSupport,
    hidden_information_risk: bool = False,
) -> RoleQualityGateResult:
    errors: list[Layer7GateViolation] = []
    _require_supported_role(target_role)
    _require_supported_role(participant_role)

    if target_role != participant_role:
        errors.append(
            Layer7GateViolation(
                check_id="T-CC-UT-048",
                error_code="role_mismatch_primary_habit",
                reason="A player must not receive a primary habit for a different role.",
                blocked_resource="coaching_claims",
            )
        )

    if module_key not in ROLE_ALLOWED_MODULES[target_role]:
        errors.append(
            Layer7GateViolation(
                check_id="T-L7-UT-001",
                error_code="role_module_mismatch",
                reason="Role-specific quality gates block modules outside the target role.",
                blocked_resource="coaching_claims",
            )
        )

    role_habit_keys = {pattern.pattern_key for pattern in habit_patterns_for_role(target_role)}
    if habit_pattern_key not in role_habit_keys:
        errors.append(
            Layer7GateViolation(
                check_id="T-L7-UT-002",
                error_code="role_habit_pattern_mismatch",
                reason="Role-specific habit patterns must match the reviewed player's role.",
                blocked_resource="practice_habits",
            )
        )

    if evidence.support_label not in CANONICAL_SUPPORT_LABELS:
        errors.append(
            Layer7GateViolation(
                check_id="T-L7-UT-001",
                error_code="invalid_support_label",
                reason="Role-specific claims must use canonical support labels.",
                blocked_resource="coaching_claims",
            )
        )

    allowed_scopes = MODULE_EVIDENCE_SCOPES[module_key]
    if evidence.evidence_scope not in allowed_scopes:
        errors.append(
            Layer7GateViolation(
                check_id="T-L7-UX-002",
                error_code="module_evidence_scope_mismatch",
                reason="Broader role modules can run only where evidence quality supports them.",
                blocked_resource="evidence_items",
            )
        )

    if evidence.support_label in {"knowledge_based", "limited_data"} and module_key in {
        "pathing_choice",
        "lane_priority_read",
        "gank_selection",
        "countergank_cover",
        "objective_sequencing",
        "invade_window",
    }:
        errors.append(
            Layer7GateViolation(
                check_id="T-L7-UX-002",
                error_code="weak_evidence_for_decisive_role_claim",
                reason=(
                    "Decisive jungle pathing or objective claims need timeline, "
                    "local-log, or VOD support."
                ),
                blocked_resource="coaching_claims",
            )
        )

    if evidence.confidence < 0.65:
        errors.append(
            Layer7GateViolation(
                check_id="T-L7-UT-001",
                error_code="role_claim_confidence_too_low",
                reason="Role-specific claims must meet the minimum confidence threshold.",
                blocked_resource="coaching_claims",
            )
        )

    if hidden_information_risk:
        errors.append(
            Layer7GateViolation(
                check_id="T-CC-UX-022",
                error_code="hidden_information_risk_claim",
                reason=(
                    "Role expansion must not invent unseen pathing, intent, comms, "
                    "or fog-of-war facts."
                ),
                blocked_resource="coaching_claims",
            )
        )

    if module_key == "teamfight_positioning" and not evidence.player_pov_available:
        errors.append(
            Layer7GateViolation(
                check_id="T-L7-UX-002",
                error_code="player_pov_required_for_positioning_claim",
                reason="Player-POV-sensitive role claims require uploaded player POV.",
                blocked_resource="evidence_items",
            )
        )

    return RoleQualityGateResult(ok=not errors, errors=tuple(errors))


def _require_supported_role(role: str) -> None:
    if role not in SUPPORTED_LAYER_7_ROLES:
        raise Layer7RoleExpansionError(
            Layer7GateViolation(
                check_id="T-L7-UT-003",
                error_code="unsupported_role",
                reason="Layer 7 supports only ADC and the first expansion role, jungle.",
                blocked_resource="role",
            )
        )


def _required_non_empty(field_name: str, value: str) -> str:
    normalized = _optional_non_empty(value)
    if normalized is None:
        raise Layer7RoleExpansionError(
            Layer7GateViolation(
                check_id="T-L7-UT-003",
                error_code=f"{field_name}_required",
                reason=f"{field_name} is required for role/champion-specific analysis.",
                blocked_resource=field_name,
            )
        )
    return normalized


def _optional_non_empty(value: str | None) -> str | None:
    if value is None:
        return None
    normalized = value.strip()
    return normalized or None
