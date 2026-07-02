import {
  canonicalHabitAttemptStatuses,
  isHabitAttemptStatus,
  type HabitAttemptStatus
} from "@lol-coach/shared";

export const habitAttemptStatuses = canonicalHabitAttemptStatuses;

type CurrentHabit = {
  id: string;
  source: string;
  persistenceState: string;
  continuity: string;
  persistentAttempts: string;
  patternMemory: string;
  patternKey: string;
  role: string;
  roleLabel: string;
  rankBand: string;
  rankBandLabel: string;
  rankContextSource: string;
  rankContextSourceLabel: string;
  coachingDepth: string;
  coachingDepthLabel: string;
  roleTaxonomyKey: string;
  sourceBoundary: string;
  evidenceCount: number;
  text: string;
  cue: string;
  action: string;
  successMetric: string;
  why: string;
  reviewedMoment: string;
  coachVerdict: string;
  positive: string;
  reinforcedLastMatch: string;
};

type HabitAttempt = {
  attempt: number;
  status: HabitAttemptStatus;
  match: string;
  detail: string;
};

type PatternMemory = {
  activeFocus: string;
  improvingPattern: string;
  recurringStrength: string;
  trend: string;
};

type ProvisionalReviewUnit = {
  state: string;
  requiredUnits: number;
  futureCreditMapping: string;
};

type RoleCoverageExample = {
  role: string;
  label: string;
  taxonomyKey: string;
  habitPatternKey: string;
};

type RankCalibrationState = {
  label: string;
  rankBand: string;
  rankContextSource: string;
  coachingDepth: string;
};

export type CurrentHabitState = {
  currentHabit: CurrentHabit;
  habitAttempts: HabitAttempt[];
  patternMemory: PatternMemory;
  provisionalReviewUnit: ProvisionalReviewUnit;
  roleCoverageExamples: readonly RoleCoverageExample[];
  rankCalibrationStates: readonly RankCalibrationState[];
  canonicalAttemptStatuses: readonly HabitAttemptStatus[];
  source: "persistent_beta_fixture";
  schemaVersion: "current_habit_state.v1";
};

const currentHabit: CurrentHabit = {
  id: "habit-support-vision-before-objective",
  source: "persistent_practice_habit",
  persistenceState: "active",
  continuity: "layer_4_next_three_ranked_games",
  persistentAttempts: "active_next_three_ranked_games",
  patternMemory: "thin_beta_memory",
  patternKey: "support_setup_vision_before_objective",
  role: "support",
  roleLabel: "Support",
  rankBand: "gold_platinum_emerald",
  rankBandLabel: "Gold/Platinum/Emerald",
  rankContextSource: "verified_riot_ranked_tier",
  rankContextSourceLabel: "Verified Riot ranked tier",
  coachingDepth: "moderate_role_pattern_specificity",
  coachingDepthLabel: "Moderate role pattern specificity",
  roleTaxonomyKey: "support_vision_denial_objective_ward_timing",
  sourceBoundary: "replay_world_vod_not_player_pov",
  evidenceCount: 3,
  text: "For the next 3 ranked games as support, 45 seconds before dragon, ask: is my first safe river ward line already placed?",
  cue: "Dragon is spawning in 45 seconds and the lane wave is already safe.",
  action: "Move first, place the safe river ward line, then decide whether to hover mid or regroup.",
  successMetric: "First river ward line is placed before objective setup starts.",
  why: "The reviewed moment showed a support objective setup window where late vision changed a clean setup into a rushed face-check.",
  reviewedMoment: "Support objective setup break at 18:42",
  coachVerdict: "You synced the reset, but waited until dragon setup had started to place first river vision.",
  positive: "You left base with your lane partner before the objective rotation.",
  reinforcedLastMatch:
    "The next reviewed support match improved first-ward timing, but target selection and screen attention still need player-POV evidence."
};

const defaultAttemptStatuses: HabitAttemptStatus[] = ["succeeded", "repeated", "needs_vod"];

const attemptDetails: Record<HabitAttemptStatus, string> = {
  not_observed: "The cue did not appear in the next ranked match.",
  succeeded: "First river ward line was set before dragon setup started.",
  repeated: "First river ward line was late and river entry became rushed.",
  unclear: "Timeline support was not enough to judge whether the reset cue was followed.",
  needs_vod:
    "Timeline suggests the cue appeared; selected-window VOD is needed to judge ward path and spacing."
};

const attemptMatches: Record<HabitAttemptStatus, string> = {
  not_observed: "Ranked match with no matching objective setup",
  succeeded: "Ranked support match with early river vision",
  repeated: "Ranked support match with repeated late vision",
  unclear: "Ranked match with unclear setup timing",
  needs_vod: "Ranked match needing selected-window VOD"
};

const patternMemory: PatternMemory = {
  activeFocus: "Support vision timing before objective setup",
  improvingPattern: "Earlier first-ward timing in one of the next three games",
  recurringStrength: "Coordinated base exit before leaving lane",
  trend: "one succeeded, one repeated, one needs VOD"
};

const provisionalReviewUnit: ProvisionalReviewUnit = {
  state: "private_beta_placeholder",
  requiredUnits: 1,
  futureCreditMapping: "one_review_unit_can_map_to_one_future_selected_window_vod_credit"
};

const roleCoverageExamples = [
  {
    role: "top",
    label: "Top",
    taxonomyKey: "top_side_lane_pressure_objective_timing",
    habitPatternKey: "top_reset_or_hover_before_objective"
  },
  {
    role: "jungle",
    label: "Jungle",
    taxonomyKey: "jungle_objective_crossmap_farm_tradeoff",
    habitPatternKey: "jungle_reset_before_spawn_timer"
  },
  {
    role: "mid",
    label: "Mid",
    taxonomyKey: "mid_river_objective_jungle_entrance_skirmish",
    habitPatternKey: "mid_reset_before_objective_timer"
  },
  {
    role: "adc",
    label: "ADC",
    taxonomyKey: "adc_farm_retention_cs_reset_item_spike",
    habitPatternKey: "adc_reset_before_objective"
  },
  {
    role: "support",
    label: "Support",
    taxonomyKey: currentHabit.roleTaxonomyKey,
    habitPatternKey: currentHabit.patternKey
  }
] as const;

const rankCalibrationStates = [
  {
    label: "Low",
    rankBand: "iron_bronze_silver",
    rankContextSource: "verified_riot_ranked_tier",
    coachingDepth: "single_fundamental_plain_language"
  },
  {
    label: "Mid",
    rankBand: "gold_platinum_emerald",
    rankContextSource: "verified_riot_ranked_tier",
    coachingDepth: "moderate_role_pattern_specificity"
  },
  {
    label: "High",
    rankBand: "diamond_master",
    rankContextSource: "verified_riot_ranked_tier",
    coachingDepth: "high_precision_tempo_information_execution"
  },
  {
    label: "Elite",
    rankBand: "grandmaster_challenger",
    rankContextSource: "verified_riot_ranked_tier",
    coachingDepth: "intricate_evidence_backed_decision_tree"
  },
  {
    label: "Unknown",
    rankBand: "gold_platinum_emerald",
    rankContextSource: "unknown",
    coachingDepth: "moderate_role_pattern_specificity"
  },
  {
    label: "User-declared",
    rankBand: "gold_platinum_emerald",
    rankContextSource: "user_declared_unverified",
    coachingDepth: "moderate_role_pattern_specificity"
  }
] as const;

function parseAttemptStatuses(seed?: string | string[]): HabitAttemptStatus[] {
  const rawSeed = Array.isArray(seed) ? seed.join(",") : seed;
  if (!rawSeed) {
    return defaultAttemptStatuses;
  }

  const requestedStatuses = rawSeed
    .split(",")
    .map((status) => status.trim())
    .filter(Boolean);

  if (requestedStatuses.length === 0) {
    return defaultAttemptStatuses;
  }

  return requestedStatuses.map((status) => {
    if (!isHabitAttemptStatus(status)) {
      throw new Error(`Unsupported habit attempt status: ${status}`);
    }
    return status;
  });
}

function buildAttempts(statuses: HabitAttemptStatus[]): HabitAttempt[] {
  return statuses.map((status, index) => ({
    attempt: index + 1,
    status,
    match: attemptMatches[status],
    detail: attemptDetails[status]
  }));
}

export function getCurrentHabitState(seed?: {
  attemptStatuses?: string | string[];
}): CurrentHabitState {
  const statuses = parseAttemptStatuses(seed?.attemptStatuses);

  return {
    currentHabit,
    habitAttempts: buildAttempts(statuses),
    patternMemory,
    provisionalReviewUnit,
    roleCoverageExamples,
    rankCalibrationStates,
    canonicalAttemptStatuses: habitAttemptStatuses,
    source: "persistent_beta_fixture",
    schemaVersion: "current_habit_state.v1"
  };
}
