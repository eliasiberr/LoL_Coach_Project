"""Role-specific coaching contracts.

These helpers keep all role-specific coaching post-game, tenant-scoped, and
evidence-aware before any report, habit, or model context uses role modules.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Final, Literal

from app.active_match_lockout import (
    ActiveMatchLockoutError,
    assert_post_game_source_session,
)
from app.tenant import TenantIsolationError, TenantScope, assert_tenant_match

RoleKey = Literal["top", "jungle", "mid", "adc", "support"]
RankBandKey = Literal[
    "iron_bronze_silver",
    "gold_platinum_emerald",
    "diamond_master",
    "grandmaster_challenger",
]
RankContextSource = Literal[
    "verified_riot_ranked_tier",
    "user_declared_unverified",
    "unknown",
    "test_fixture",
]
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
SUPPORTED_LAYER_7_ROLES: Final[tuple[RoleKey, ...]] = (
    "top",
    "jungle",
    "mid",
    "adc",
    "support",
)
SUPPORTED_RANK_BANDS: Final[tuple[RankBandKey, ...]] = (
    "iron_bronze_silver",
    "gold_platinum_emerald",
    "diamond_master",
    "grandmaster_challenger",
)
RANK_BAND_BY_TIER: Final[dict[str, RankBandKey]] = {
    "iron": "iron_bronze_silver",
    "bronze": "iron_bronze_silver",
    "silver": "iron_bronze_silver",
    "gold": "gold_platinum_emerald",
    "platinum": "gold_platinum_emerald",
    "emerald": "gold_platinum_emerald",
    "diamond": "diamond_master",
    "master": "diamond_master",
    "grandmaster": "grandmaster_challenger",
    "challenger": "grandmaster_challenger",
}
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
class CoachingDepthProfile:
    profile_key: str
    candidate_selection: str
    model_context: str
    validation: str
    final_prose: str
    habit_matching: str


COACHING_DEPTH_BY_RANK_BAND: Final[dict[RankBandKey, CoachingDepthProfile]] = {
    "iron_bronze_silver": CoachingDepthProfile(
        profile_key="single_fundamental_plain_language",
        candidate_selection="Prefer one observable fundamental mistake or repeatable strength.",
        model_context="Use plain language and avoid theory overload.",
        validation="Block unsupported precision and require one clear habit.",
        final_prose="Short, concrete, and focused on one cue.",
        habit_matching="Match broad role pattern and repeated outcome.",
    ),
    "gold_platinum_emerald": CoachingDepthProfile(
        profile_key="moderate_role_pattern_specificity",
        candidate_selection=(
            "Prefer timing, reset, objective, wave, vision, and fight-entry patterns."
        ),
        model_context="Use moderate role specificity and explain the tradeoff.",
        validation="Require role/rank fit and explicit evidence limits.",
        final_prose="Tie the moment to a role responsibility without sprawling.",
        habit_matching="Match role taxonomy, habit key, and selected-window outcome.",
    ),
    "diamond_master": CoachingDepthProfile(
        profile_key="high_precision_tempo_information_execution",
        candidate_selection=(
            "Prefer tempo, matchup windows, information use, sequencing, and execution tradeoffs."
        ),
        model_context="Use precise League vocabulary only where evidence supports it.",
        validation="Block shallow generic advice and unsupported visual claims.",
        final_prose="Be specific about timing, alternative, and consequence.",
        habit_matching="Match fine-grained role taxonomy and rank-depth profile.",
    ),
    "grandmaster_challenger": CoachingDepthProfile(
        profile_key="intricate_evidence_backed_decision_tree",
        candidate_selection=(
            "Prefer small high-leverage errors with strong evidence and explicit limits."
        ),
        model_context="Use decision-tree reasoning with known, inferred, and unknown limits.",
        validation="Require stronger support and visible uncertainty for intricate claims.",
        final_prose="Precise, evidence-backed, and explicit about narrow alternatives.",
        habit_matching="Match exact role taxonomy, habit key, and evidence strength.",
    ),
}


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
    role_rank_mvp_authorized: bool = True
    authorization_reason: str = (
        "PLAN.md FR-§1.0-043 authorizes top, jungle, mid, ADC, and support as MVP roles."
    )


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
    rank_calibration_notes: tuple[str, ...]
    positive_behavior_patterns: tuple[str, ...]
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
    rank_tier: str | None
    rank_band: RankBandKey
    rank_context_source: RankContextSource
    coaching_depth: str
    coaching_depth_profile: CoachingDepthProfile
    rank_source_limit: str | None
    verified_account_features_allowed: bool
    enabled_modules: tuple[RoleModuleKey, ...]
    taxonomy_keys: tuple[str, ...]
    habit_pattern_keys: tuple[str, ...]
    post_game_only: bool = True
    live_coaching_enabled: bool = False
    native_capture_required: bool = False


LAYER_7_TAXONOMY: Final[tuple[ReviewedMomentTaxonomyItem, ...]] = (
    ReviewedMomentTaxonomyItem(
        taxonomy_key="top_wave_crash_freeze_bounce_reset_tempo",
        role="top",
        module_key="reset_timing",
        title="Wave crash, freeze, bounce, reset, and tempo loss",
        primary_evidence_scopes=("timeline", "derived_metric", "replay_world_vod"),
        rank_calibration_notes=(
            "Low ranks get one wave/reset cue.",
            "High ranks require exact tempo and matchup-window evidence.",
        ),
        positive_behavior_patterns=("preserved tempo after fixing side wave",),
        supported_habit_pattern_keys=("top_reset_or_hover_before_objective",),
    ),
    ReviewedMomentTaxonomyItem(
        taxonomy_key="top_matchup_trade_cooldown_window",
        role="top",
        module_key="lane_priority_read",
        title="Matchup trade, cooldown leverage, and lane-state punishment",
        primary_evidence_scopes=("timeline", "derived_metric", "replay_world_vod"),
        rank_calibration_notes=(
            "Low ranks focus on one cooldown before trading.",
            "Elite ranks require precise wave and cooldown timing limits.",
        ),
        positive_behavior_patterns=("waited for cooldown advantage before trading",),
        supported_habit_pattern_keys=("top_trade_after_cooldown_check",),
    ),
    ReviewedMomentTaxonomyItem(
        taxonomy_key="top_side_lane_pressure_objective_timing",
        role="top",
        module_key="objective_sequencing",
        title="Side-lane pressure versus objective timing",
        primary_evidence_scopes=("timeline", "derived_metric", "replay_world_vod"),
        rank_calibration_notes=(
            "Low ranks choose group or push from one timer.",
            "High ranks weigh cross-map trade value and arrival timing.",
        ),
        positive_behavior_patterns=("created pressure without missing objective setup",),
        supported_habit_pattern_keys=("top_reset_or_hover_before_objective",),
    ),
    ReviewedMomentTaxonomyItem(
        taxonomy_key="top_teleport_flank_frontline_peel_responsibility",
        role="top",
        module_key="teamfight_positioning",
        title="Teleport, flank, frontline, or peel responsibility",
        primary_evidence_scopes=("replay_world_vod", "uploaded_player_pov_vod"),
        rank_calibration_notes=(
            "Low ranks focus on joining before the fight starts.",
            "Elite ranks require player-POV limits for screen-attention claims.",
        ),
        positive_behavior_patterns=("entered after teammates could follow",),
        supported_habit_pattern_keys=("top_enter_fight_after_team_ready",),
        player_pov_required=True,
    ),
    ReviewedMomentTaxonomyItem(
        taxonomy_key="jungle_clear_camp_tempo_recall",
        role="jungle",
        module_key="clear_quality",
        title="Clear, camp sequencing, tempo, and recall timing",
        primary_evidence_scopes=("timeline", "derived_metric", "replay_world_vod", "local_log"),
        rank_calibration_notes=(
            "Low ranks focus on one clear checkpoint.",
            "High ranks require tempo loss and recall-window precision.",
        ),
        positive_behavior_patterns=("used clear tempo to arrive first",),
        supported_habit_pattern_keys=("jungle_first_clear_to_tempo_checkpoint",),
    ),
    ReviewedMomentTaxonomyItem(
        taxonomy_key="jungle_lane_state_gank_cover_dive_countergank_invade",
        role="jungle",
        module_key="pathing_choice",
        title="Lane-state-aware gank, cover, dive, countergank, or invade choice",
        primary_evidence_scopes=("timeline", "derived_metric", "replay_world_vod"),
        rank_calibration_notes=(
            "Low ranks check one allied lane before crossing river.",
            "Elite ranks require visible lane state and hidden-information limits.",
        ),
        positive_behavior_patterns=("chose action with lane cover or traded elsewhere",),
        supported_habit_pattern_keys=("jungle_check_lane_priority_before_crossing_river",),
    ),
    ReviewedMomentTaxonomyItem(
        taxonomy_key="jungle_objective_crossmap_farm_tradeoff",
        role="jungle",
        module_key="objective_sequencing",
        title="Objective setup, cross-map trade, and farming tempo tradeoff",
        primary_evidence_scopes=("timeline", "derived_metric", "replay_world_vod"),
        rank_calibration_notes=(
            "Low ranks use the spawn timer as the main cue.",
            "High ranks weigh tempo, lane priority, and cross-map value.",
        ),
        positive_behavior_patterns=("reset before objective setup started",),
        supported_habit_pattern_keys=("jungle_reset_before_spawn_timer",),
    ),
    ReviewedMomentTaxonomyItem(
        taxonomy_key="jungle_vision_tracking_hidden_information_boundary",
        role="jungle",
        module_key="invade_window",
        title="Vision, tracking limits, and hidden-information-safe inference",
        primary_evidence_scopes=("timeline", "derived_metric", "replay_world_vod"),
        rank_calibration_notes=(
            "Low ranks avoid unsupported invades.",
            "Elite ranks state visible evidence and unknown enemy pathing limits.",
        ),
        positive_behavior_patterns=("respected missing information before invading",),
        supported_habit_pattern_keys=("jungle_invade_only_with_cover_or_timer",),
    ),
    ReviewedMomentTaxonomyItem(
        taxonomy_key="mid_wave_priority_crash_roam_or_hold",
        role="mid",
        module_key="lane_priority_read",
        title="Wave priority, crash timing, and roam-or-hold choice",
        primary_evidence_scopes=("timeline", "derived_metric", "replay_world_vod"),
        rank_calibration_notes=(
            "Low ranks choose push or stay from one wave cue.",
            "High ranks require wave timing and river setup precision.",
        ),
        positive_behavior_patterns=("roamed after stabilizing mid wave",),
        supported_habit_pattern_keys=("mid_push_or_reset_before_roam",),
    ),
    ReviewedMomentTaxonomyItem(
        taxonomy_key="mid_river_objective_jungle_entrance_skirmish",
        role="mid",
        module_key="objective_sequencing",
        title="River, objective, and jungle-entrance skirmish setup",
        primary_evidence_scopes=("timeline", "derived_metric", "replay_world_vod"),
        rank_calibration_notes=(
            "Low ranks focus on arriving before the skirmish.",
            "Elite ranks require exact information and fight-entry evidence.",
        ),
        positive_behavior_patterns=("arrived before river setup collapsed",),
        supported_habit_pattern_keys=("mid_reset_before_objective_timer",),
    ),
    ReviewedMomentTaxonomyItem(
        taxonomy_key="mid_matchup_cooldown_trade_punish",
        role="mid",
        module_key="teamfight_positioning",
        title="Matchup cooldown, trade window, and punishment timing",
        primary_evidence_scopes=("replay_world_vod", "uploaded_player_pov_vod"),
        rank_calibration_notes=(
            "Low ranks track one enemy cooldown.",
            "High ranks require precise cooldown and spacing evidence.",
        ),
        positive_behavior_patterns=("held spell until punish window appeared",),
        supported_habit_pattern_keys=("mid_trade_after_key_cooldown",),
        player_pov_required=True,
    ),
    ReviewedMomentTaxonomyItem(
        taxonomy_key="mid_recall_side_lane_information_responsibility",
        role="mid",
        module_key="reset_timing",
        title="Recall tempo, side-lane transition, and information responsibility",
        primary_evidence_scopes=("timeline", "derived_metric", "replay_world_vod"),
        rank_calibration_notes=(
            "Low ranks use reset timer and lane assignment.",
            "High ranks require side-lane and information timing precision.",
        ),
        positive_behavior_patterns=("reset before side-lane transition cost the map",),
        supported_habit_pattern_keys=("mid_reset_before_objective_timer",),
    ),
    ReviewedMomentTaxonomyItem(
        taxonomy_key="adc_farm_retention_cs_reset_item_spike",
        role="adc",
        module_key="reset_timing",
        title="Farm retention, CS drop, reset, and item-spike timing",
        primary_evidence_scopes=("timeline", "derived_metric", "replay_world_vod"),
        rank_calibration_notes=(
            "Low ranks focus on arriving alive and spent.",
            "High ranks require item-spike and wave-cost specificity.",
        ),
        positive_behavior_patterns=("protected item-spike timing before contesting",),
        supported_habit_pattern_keys=("adc_reset_before_objective",),
    ),
    ReviewedMomentTaxonomyItem(
        taxonomy_key="adc_lane_trade_support_sync_threat_respect",
        role="adc",
        module_key="lane_priority_read",
        title="Lane trade, support sync, and threat respect",
        primary_evidence_scopes=("timeline", "derived_metric", "replay_world_vod"),
        rank_calibration_notes=(
            "Low ranks focus on trading with support present.",
            "High ranks require threat and cooldown evidence.",
        ),
        positive_behavior_patterns=("waited for support sync before trading",),
        supported_habit_pattern_keys=("adc_trade_only_with_support_sync",),
    ),
    ReviewedMomentTaxonomyItem(
        taxonomy_key="adc_teamfight_spacing_damage_target_threat",
        role="adc",
        module_key="teamfight_positioning",
        title="Teamfight spacing, damage window, target access, and threat mapping",
        primary_evidence_scopes=("replay_world_vod", "uploaded_player_pov_vod"),
        rank_calibration_notes=(
            "Low ranks focus on spacing behind frontline.",
            "Elite ranks require player-POV limits for camera and screen-attention claims.",
        ),
        positive_behavior_patterns=("held damage window until main threat was spent",),
        supported_habit_pattern_keys=("adc_wait_for_threat_before_damage_window",),
        player_pov_required=True,
    ),
    ReviewedMomentTaxonomyItem(
        taxonomy_key="adc_front_to_back_angle_survival_patience",
        role="adc",
        module_key="teamfight_positioning",
        title="Front-to-back discipline, angle choice, survival value, and patience",
        primary_evidence_scopes=("replay_world_vod", "uploaded_player_pov_vod"),
        rank_calibration_notes=(
            "Low ranks repeat one survival cue.",
            "High ranks require angle and target-access evidence.",
        ),
        positive_behavior_patterns=("survived long enough to keep DPS available",),
        supported_habit_pattern_keys=("adc_play_front_to_back_until_threat_spent",),
        player_pov_required=True,
    ),
    ReviewedMomentTaxonomyItem(
        taxonomy_key="support_lane_pressure_trading_recall_sync",
        role="support",
        module_key="lane_priority_read",
        title="Lane pressure, trading responsibility, and recall synchronization",
        primary_evidence_scopes=("timeline", "derived_metric", "replay_world_vod"),
        rank_calibration_notes=(
            "Low ranks focus on trading with ADC present.",
            "High ranks require lane pressure and reset timing evidence.",
        ),
        positive_behavior_patterns=("synced recall before losing lane tempo",),
        supported_habit_pattern_keys=("support_sync_reset_or_roam_timer",),
    ),
    ReviewedMomentTaxonomyItem(
        taxonomy_key="support_roam_hover_shadow_cost",
        role="support",
        module_key="lane_priority_read",
        title="Roam timing, hover or shadow choice, and roam cost",
        primary_evidence_scopes=("timeline", "derived_metric", "replay_world_vod"),
        rank_calibration_notes=(
            "Low ranks check bot wave before roaming.",
            "High ranks require roam cost and information evidence.",
        ),
        positive_behavior_patterns=("roamed after lane cost was controlled",),
        supported_habit_pattern_keys=("support_sync_reset_or_roam_timer",),
    ),
    ReviewedMomentTaxonomyItem(
        taxonomy_key="support_vision_denial_objective_ward_timing",
        role="support",
        module_key="objective_sequencing",
        title="Vision setup, denial, objective preparation, and ward timing",
        primary_evidence_scopes=("timeline", "derived_metric", "replay_world_vod"),
        rank_calibration_notes=(
            "Low ranks place vision before face-checking.",
            "Elite ranks require setup timing and visible denial evidence.",
        ),
        positive_behavior_patterns=("set vision before starting objective contest",),
        supported_habit_pattern_keys=("support_setup_vision_before_objective",),
    ),
    ReviewedMomentTaxonomyItem(
        taxonomy_key="support_engage_disengage_peel_spacing_target",
        role="support",
        module_key="teamfight_positioning",
        title="Engage, disengage, peel, spacing, and target-selection responsibility",
        primary_evidence_scopes=("replay_world_vod", "uploaded_player_pov_vod"),
        rank_calibration_notes=(
            "Low ranks choose engage or peel before the fight starts.",
            "High ranks require target-selection and spacing evidence.",
        ),
        positive_behavior_patterns=("peeled the carry before looking for re-engage",),
        supported_habit_pattern_keys=("support_choose_peel_or_engage_before_fight",),
        player_pov_required=True,
    ),
)

ROLE_HABIT_PATTERNS: Final[tuple[RoleHabitPattern, ...]] = (
    RoleHabitPattern(
        pattern_key="top_reset_or_hover_before_objective",
        role="top",
        cue="Neutral objective is under 75 seconds and side wave is already handled.",
        action="Reset, group, or hover before the fight starts instead of taking one more wave.",
        success_metric="Arrive to the objective setup on time or create a clear cross-map trade.",
        future_evidence_requirement="Next three ranked top games with objective setup windows.",
    ),
    RoleHabitPattern(
        pattern_key="top_trade_after_cooldown_check",
        role="top",
        cue="Lane trade opens after a key enemy cooldown or wave bounce.",
        action="Trade only after checking the cooldown and wave position.",
        success_metric="Trades start from cooldown advantage or stable wave state.",
        future_evidence_requirement="Next three ranked top games with matchup trade windows.",
    ),
    RoleHabitPattern(
        pattern_key="top_enter_fight_after_team_ready",
        role="top",
        cue="About to frontline, flank, or teleport into a decisive fight.",
        action="Wait until teammates can follow before committing the entry.",
        success_metric="Fight entry creates follow-up instead of an isolated death.",
        future_evidence_requirement="Next three ranked top games with selected-window VOD.",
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
    RoleHabitPattern(
        pattern_key="mid_push_or_reset_before_roam",
        role="mid",
        cue="Leaving mid lane for river, side lane, or objective setup.",
        action="Push, reset, or clearly trade the wave before committing the roam.",
        success_metric="Roams do not cost a decisive mid wave or late objective arrival.",
        future_evidence_requirement="Next three ranked mid games with roam or objective windows.",
    ),
    RoleHabitPattern(
        pattern_key="mid_reset_before_objective_timer",
        role="mid",
        cue="Objective spawns in 60-90 seconds and a buy would change the next fight.",
        action="Reset before the setup window instead of catching one extra wave late.",
        success_metric="Enter objective setup spent, alive, and close enough to join.",
        future_evidence_requirement="Next three ranked mid games with objective setup windows.",
    ),
    RoleHabitPattern(
        pattern_key="mid_trade_after_key_cooldown",
        role="mid",
        cue="Enemy mid uses the key cooldown that controls the trade.",
        action="Trade or hold wave only after naming that cooldown window.",
        success_metric="Punish windows start from a visible cooldown or stay conservative.",
        future_evidence_requirement="Next three ranked mid games with cooldown trade windows.",
    ),
    RoleHabitPattern(
        pattern_key="adc_reset_before_objective",
        role="adc",
        cue="Objective is under 75 seconds and spendable gold is meaningful.",
        action="Recall or ping off the fight before the wave locks you in place.",
        success_metric="Arrive to the objective setup alive and spent.",
        future_evidence_requirement="Next three ranked ADC games with timeline objective windows.",
    ),
    RoleHabitPattern(
        pattern_key="adc_trade_only_with_support_sync",
        role="adc",
        cue="Enemy bot lane steps forward while support positions are changing.",
        action="Trade only when your support can follow or the main threat is down.",
        success_metric="Lane trades happen with support sync or a clear threat cooldown.",
        future_evidence_requirement="Next three ranked ADC games with lane trade windows.",
    ),
    RoleHabitPattern(
        pattern_key="adc_wait_for_threat_before_damage_window",
        role="adc",
        cue="A fight starts and the main engage threat is still available.",
        action="Hold the first damage window until the threat is spent or controlled.",
        success_metric="Damage windows start after the primary threat is managed.",
        future_evidence_requirement="Next three ranked ADC games with selected-window VOD.",
    ),
    RoleHabitPattern(
        pattern_key="adc_play_front_to_back_until_threat_spent",
        role="adc",
        cue="Teamfight starts without a safe backline angle.",
        action="Play front-to-back until a threat is spent before taking a sharper angle.",
        success_metric="Survive the first threat cycle while still contributing damage.",
        future_evidence_requirement="Next three ranked ADC games with teamfight VOD.",
    ),
    RoleHabitPattern(
        pattern_key="support_sync_reset_or_roam_timer",
        role="support",
        cue="Bot wave is secured and roam, reset, or objective setup is available.",
        action="Sync the reset or roam with the nearest lane/objective timing.",
        success_metric="Roams and resets create tempo without abandoning an unstable wave.",
        future_evidence_requirement="Next three ranked support games with roam or reset windows.",
    ),
    RoleHabitPattern(
        pattern_key="support_setup_vision_before_objective",
        role="support",
        cue="Objective is under 90 seconds and your team can contest vision.",
        action="Reset and place vision before face-checking or starting the fight.",
        success_metric="Objective fights start with usable vision or a clear trade call.",
        future_evidence_requirement="Next three ranked support games with objective setup windows.",
    ),
    RoleHabitPattern(
        pattern_key="support_choose_peel_or_engage_before_fight",
        role="support",
        cue="Fight is about to start and carry threats are still available.",
        action="Choose peel, disengage, or engage responsibility before committing.",
        success_metric="First support action matches the carry threat and target access.",
        future_evidence_requirement="Next three ranked support games with selected-window VOD.",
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
    "top": frozenset(
        {
            "reviewed_moment_selection",
            "lane_priority_read",
            "win_condition_alignment",
            "objective_sequencing",
            "reset_timing",
            "teamfight_positioning",
            "build_rune_fit",
        }
    ),
    "adc": frozenset(
        {
            "reviewed_moment_selection",
            "lane_priority_read",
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
    "mid": frozenset(
        {
            "reviewed_moment_selection",
            "lane_priority_read",
            "win_condition_alignment",
            "objective_sequencing",
            "reset_timing",
            "teamfight_positioning",
            "build_rune_fit",
        }
    ),
    "support": frozenset(
        {
            "reviewed_moment_selection",
            "lane_priority_read",
            "win_condition_alignment",
            "objective_sequencing",
            "reset_timing",
            "teamfight_positioning",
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

    reason = _optional_non_empty(signals.authorization_reason)
    if not signals.role_rank_mvp_authorized or reason is None:
        missing_reason = (
            "role_rank_mvp_authorization_missing"
            if reason is None
            else "role_rank_mvp_not_authorized"
        )
        return RoleExpansionReadinessDecision(
            target_role=target_role,
            allowed=False,
            check_id="T-L7-SEC-001",
            blocking_reasons=(missing_reason,),
            audit_reason=(
                "All-role MVP coaching requires an auditable product authorization reason."
            ),
        )

    return RoleExpansionReadinessDecision(
        target_role=target_role,
        allowed=True,
        check_id="T-L7-SEC-001",
        blocking_reasons=(),
        audit_reason=reason,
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
    rank_tier: str | None,
    rank_context_source: RankContextSource = "verified_riot_ranked_tier",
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
    _require_supported_rank_context_source(rank_context_source)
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
    rank_tier_for_context, rank_band, rank_source_limit = _rank_context(
        rank_tier=rank_tier,
        rank_context_source=rank_context_source,
    )
    coaching_depth_profile = COACHING_DEPTH_BY_RANK_BAND[rank_band]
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
        rank_tier=rank_tier_for_context,
        rank_band=rank_band,
        rank_context_source=rank_context_source,
        coaching_depth=coaching_depth_profile.profile_key,
        coaching_depth_profile=coaching_depth_profile,
        rank_source_limit=rank_source_limit,
        verified_account_features_allowed=rank_context_source
        in {"verified_riot_ranked_tier", "test_fixture"},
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
                    "Decisive role-specific pathing, priority, or objective claims need "
                    "timeline, local-log, or VOD support."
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
                reason="Role-specific coaching supports top, jungle, mid, ADC, and support.",
                blocked_resource="role",
            )
        )


def _require_supported_rank_context_source(source: str) -> None:
    if source not in (
        "verified_riot_ranked_tier",
        "user_declared_unverified",
        "unknown",
        "test_fixture",
    ):
        raise Layer7RoleExpansionError(
            Layer7GateViolation(
                check_id="T-L7-UT-004",
                error_code="unsupported_rank_context_source",
                reason=(
                    "Rank context source must be verified Riot tier, user-declared, "
                    "unknown, or test fixture."
                ),
                blocked_resource="rank_context_source",
            )
        )


def _rank_context(
    *,
    rank_tier: str | None,
    rank_context_source: RankContextSource,
) -> tuple[str | None, RankBandKey, str | None]:
    if rank_context_source == "unknown":
        return (
            None,
            "gold_platinum_emerald",
            "Rank is unknown; using conservative mid-depth defaults with visible limits.",
        )

    normalized_rank = _required_non_empty("rank_tier", rank_tier)
    rank_band = _rank_band_for_tier(normalized_rank)

    if rank_context_source == "user_declared_unverified":
        return (
            normalized_rank,
            rank_band,
            (
                "Rank is user-declared and unverified; do not use it for durable "
                "paid account history, private account-history chat, VOD-to-account "
                "ownership, or shareable long-term profile behavior."
            ),
        )

    if rank_context_source == "test_fixture":
        return (
            normalized_rank,
            rank_band,
            "Rank context comes from a test fixture and must not be treated as user history.",
        )

    return normalized_rank, rank_band, None


def _rank_band_for_tier(rank_tier: str) -> RankBandKey:
    normalized_tier = rank_tier.strip().lower().replace(" ", "_")
    try:
        return RANK_BAND_BY_TIER[normalized_tier]
    except KeyError as exc:
        raise Layer7RoleExpansionError(
            Layer7GateViolation(
                check_id="T-L7-UT-004",
                error_code="unsupported_rank_tier",
                reason=("Role-specific coaching supports Iron through Challenger ranked tiers."),
                blocked_resource="rank_tier",
            )
        ) from exc


def _required_non_empty(field_name: str, value: str | None) -> str:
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
