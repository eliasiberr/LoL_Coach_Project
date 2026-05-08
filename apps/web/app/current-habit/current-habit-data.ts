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

export type CurrentHabitState = {
  currentHabit: CurrentHabit;
  habitAttempts: HabitAttempt[];
  patternMemory: PatternMemory;
  provisionalReviewUnit: ProvisionalReviewUnit;
  canonicalAttemptStatuses: readonly HabitAttemptStatus[];
  source: "persistent_beta_fixture";
  schemaVersion: "current_habit_state.v1";
};

const currentHabit: CurrentHabit = {
  id: "habit-dragon-reset-sync",
  source: "persistent_practice_habit",
  persistenceState: "active",
  continuity: "layer_4_next_three_ranked_games",
  persistentAttempts: "active_next_three_ranked_games",
  patternMemory: "thin_beta_memory",
  patternKey: "adc_bad_reset_before_fight",
  evidenceCount: 3,
  text: "For the next 3 ranked games, before contesting dragon, ask: did support reset with me?",
  cue: "Dragon is spawning and bot wave is already secured.",
  action: "Recall with support before walking back to the objective.",
  successMetric: "Enter the next dragon fight on the same reset timer as support.",
  why: "The reviewed moment showed the lane lead turning into a dragon setup loss after one extra wave.",
  reviewedMoment: "Bot lane tempo break at 18:42",
  coachVerdict: "You stayed for one extra wave and arrived late to the dragon setup.",
  positive: "You protected the slow push before leaving lane.",
  reinforcedLastMatch:
    "The next reviewed match improved the reset timing but still needs VOD for setup pathing."
};

const defaultAttemptStatuses: HabitAttemptStatus[] = ["succeeded", "repeated", "needs_vod"];

const attemptDetails: Record<HabitAttemptStatus, string> = {
  not_observed: "The cue did not appear in the next ranked match.",
  succeeded: "Reset matched support before dragon setup.",
  repeated: "Stayed for one extra wave before objective setup.",
  unclear: "Timeline support was not enough to judge whether the reset cue was followed.",
  needs_vod:
    "Timeline suggests the cue appeared; selected-window VOD is needed to judge execution."
};

const attemptMatches: Record<HabitAttemptStatus, string> = {
  not_observed: "Ranked ADC match with no matching objective setup",
  succeeded: "Ranked ADC match with clean support-sync reset",
  repeated: "Ranked ADC match with repeated late reset",
  unclear: "Ranked ADC match with unclear setup timing",
  needs_vod: "Ranked ADC match needing selected-window VOD"
};

const patternMemory: PatternMemory = {
  activeFocus: "Reset timing before objective setup",
  improvingPattern: "Earlier support-sync recall in one of the next three games",
  recurringStrength: "Protected slow-push setup before leaving lane",
  trend: "one succeeded, one repeated, one needs VOD"
};

const provisionalReviewUnit: ProvisionalReviewUnit = {
  state: "private_beta_placeholder",
  requiredUnits: 1,
  futureCreditMapping: "one_review_unit_can_map_to_one_future_selected_window_vod_credit"
};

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
    canonicalAttemptStatuses: habitAttemptStatuses,
    source: "persistent_beta_fixture",
    schemaVersion: "current_habit_state.v1"
  };
}
