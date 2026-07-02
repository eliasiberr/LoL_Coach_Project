// Server-only Coach API client for the review flow.
//
// This module must only be imported from server components and route handlers.
// It reads backend configuration from server env vars (never NEXT_PUBLIC_*),
// sends the beta tenant headers on every request, and never returns secrets.

import { fixtureLookupResult, fixtureReviewReport } from "./review-fixtures";
import type { ReviewPlatformRoute } from "./review-platforms";

export { isReviewPlatformRoute, reviewPlatformRoutes } from "./review-platforms";
export type { ReviewPlatformRoute } from "./review-platforms";

export const reviewRoleKeys = ["top", "jungle", "mid", "adc", "support"] as const;

export type ReviewRoleKey = (typeof reviewRoleKeys)[number];

export type CoachApiMode = "live" | "fixture";

export type ReviewMatchSummary = {
  riotMatchId: string;
  champion: string;
  role: ReviewRoleKey | "unknown";
  win: boolean;
  durationSec: number;
  playedAt: string;
  queueId: number;
};

export type ReviewLookupResult = {
  mode: CoachApiMode;
  puuid: string;
  gameName: string;
  tagLine: string;
  platform: ReviewPlatformRoute;
  matches: ReviewMatchSummary[];
};

export type ReviewClaimView = {
  text: string | null;
  supportLabel: string;
  confidence: number | null;
  evidenceRefIds: string[];
};

export type ReviewContextNoteView = {
  noteType: string;
  title: string;
  summary: string;
  supportLabel: string;
  known: string[];
  inferred: string[];
  unknown: string[];
};

export type ReviewQualityCheckView = {
  checkId: string;
  gateClass: string;
  status: string;
  errorCode: string | null;
  reason: string;
  blocking: boolean;
};

export type ReviewSectionSupport = {
  supportLabel: string;
  visibleLimits: string[];
};

export type ReviewTimelineEntry = {
  entryId: string;
  timestamp: string;
  startMs: number;
  endMs: number;
  windowType: string;
  selectionReason: string;
  evidenceSummary: string;
  supportLabel: string;
  selectedReviewedMoment: boolean;
};

export type ReviewTimelineFinding = {
  entryId: string;
  timestamp: string;
  title: string;
  coachingNote: string;
};

export type ReviewModelSynthesisView = {
  synthesisSchemaVersion: string;
  promptVersion: string;
  providerKind: string;
  sections: {
    timelineFindings: ReviewTimelineFinding[];
    reviewedMoment: string;
    coachVerdict: string;
    whatHappened: string;
    macroReasoning: string;
    microReasoning: string;
    betterPlay: string;
    primaryImprovement: string;
    positiveBehavior: string;
    nextGameHabit: string;
    matchupGuidance: string;
    buildGuidance: string;
    earlyGame: string;
    midGame: string;
    lateGame: string;
    knowledgeBasedNotes: string[];
    evidenceRefs: string[];
  };
  sectionSupport: Record<string, ReviewSectionSupport>;
};

export type ReviewReportDetails = {
  role: string;
  rankBand: string;
  rankTier: string | null;
  rankContextSource: string;
  coachingDepth: string;
  roleTaxonomyKey: string;
  habitPatternKey: string;
  visibleLimits: string[];
  reviewWindow: {
    windowType: string;
    startMs: number;
    endMs: number;
    selectionReason: string;
    supportLabel: string;
  };
  mistakeTimeline: ReviewTimelineEntry[];
  coachVerdict: string;
  primaryImprovement: ReviewClaimView;
  positiveBehavior: ReviewClaimView;
  habit: {
    habitText: string;
    cue: string | null;
    attemptWindowCount: number;
    role: string;
    rankBand: string;
  };
  known: string[];
  inferred: string[];
  unknown: string[];
  dataReceipt: {
    evidenceUsed: string[];
    evidenceMissing: string[];
    limitations: string[];
    visibleLimits: string[];
    rankContextSource: string;
  };
  contextNotes: ReviewContextNoteView[];
  modelSynthesis: ReviewModelSynthesisView | null;
};

export type ReviewReportView = {
  mode: CoachApiMode;
  status: string;
  coachCardPublished: boolean;
  modelSynthesisStatus: string;
  modelSynthesisFallbackReason: string | null;
  qualityChecks: ReviewQualityCheckView[];
  retryActions: string[];
  match: ReviewMatchSummary | null;
  puuid: string;
  platform: ReviewPlatformRoute;
  report: ReviewReportDetails | null;
};

export class CoachApiError extends Error {
  readonly code: string;
  readonly status: number;
  readonly retryAfterSeconds: number | null;

  constructor(input: {
    code: string;
    message: string;
    status: number;
    retryAfterSeconds?: number | null;
  }) {
    super(input.message);
    this.name = "CoachApiError";
    this.code = input.code;
    this.status = input.status;
    this.retryAfterSeconds = input.retryAfterSeconds ?? null;
  }
}

export function getCoachApiMode(): CoachApiMode {
  return process.env.COACH_API_MODE === "fixture" ? "fixture" : "live";
}

function coachApiBaseUrl(): string {
  return process.env.COACH_API_BASE_URL ?? "http://localhost:8000";
}

function coachApiHeaders(): Record<string, string> {
  return {
    "Content-Type": "application/json",
    "X-Tenant-Id": process.env.COACH_BETA_TENANT_ID ?? "beta-tenant",
    "X-User-Id": process.env.COACH_BETA_USER_ID ?? "beta-user"
  };
}

type JsonObject = Record<string, unknown>;

function asObject(value: unknown): JsonObject {
  return typeof value === "object" && value !== null && !Array.isArray(value)
    ? (value as JsonObject)
    : {};
}

function asObjectArray(value: unknown): JsonObject[] {
  if (!Array.isArray(value)) {
    return [];
  }
  return value.filter(
    (item): item is JsonObject =>
      typeof item === "object" && item !== null && !Array.isArray(item)
  );
}

function asString(value: unknown, fallback = ""): string {
  return typeof value === "string" ? value : fallback;
}

function asNullableString(value: unknown): string | null {
  return typeof value === "string" ? value : null;
}

function asNumber(value: unknown, fallback = 0): number {
  return typeof value === "number" && Number.isFinite(value) ? value : fallback;
}

function asNullableNumber(value: unknown): number | null {
  return typeof value === "number" && Number.isFinite(value) ? value : null;
}

function asBoolean(value: unknown, fallback = false): boolean {
  return typeof value === "boolean" ? value : fallback;
}

function asStringArray(value: unknown): string[] {
  if (!Array.isArray(value)) {
    return [];
  }
  return value.filter((item): item is string => typeof item === "string");
}

function coachApiErrorFromResponse(status: number, payload: unknown): CoachApiError {
  const detail = asObject(asObject(payload).detail);
  const reason = asString(detail.reason, "The coaching backend rejected the request.");
  const errorCode = asString(detail.error_code, "coach_api_error");

  if (status === 503 && reason.toLowerCase().includes("riot api key")) {
    return new CoachApiError({
      code: "riot_api_not_configured",
      message:
        "Riot API not configured on the backend. Set RIOT_API_KEY for the FastAPI service and retry.",
      status
    });
  }
  if (status === 429) {
    return new CoachApiError({
      code: "riot_rate_limited",
      message: "Riot API is rate limited. Wait a moment and retry the lookup.",
      status,
      retryAfterSeconds: asNullableNumber(detail.retry_after_seconds)
    });
  }
  if (status === 404 && errorCode === "riot_puuid_resolution_failed") {
    return new CoachApiError({
      code: "riot_account_not_found",
      message: "That Riot ID was not found on the selected platform.",
      status
    });
  }
  return new CoachApiError({ code: errorCode, message: reason, status });
}

// Report synthesis may legitimately take 10-30s when the model runs, so the
// report endpoint gets a wide stall bound; quick endpoints get a tighter one.
const defaultCoachApiTimeoutMs = 30_000;
const reportCoachApiTimeoutMs = 120_000;

async function postCoachApi(
  path: string,
  body: JsonObject,
  timeoutMs: number = defaultCoachApiTimeoutMs
): Promise<JsonObject> {
  const baseUrl = coachApiBaseUrl();
  let response: Response;
  try {
    response = await fetch(`${baseUrl}${path}`, {
      method: "POST",
      headers: coachApiHeaders(),
      body: JSON.stringify(body),
      cache: "no-store",
      signal: AbortSignal.timeout(timeoutMs)
    });
  } catch (error) {
    if (error instanceof DOMException && error.name === "TimeoutError") {
      throw new CoachApiError({
        code: "coach_api_timeout",
        message: `The coaching backend did not answer within ${Math.round(timeoutMs / 1000)}s. Retry once it is responsive.`,
        status: 504
      });
    }
    throw new CoachApiError({
      code: "coach_api_unreachable",
      message: `The coaching backend at ${baseUrl} is not reachable. Start the FastAPI service or set COACH_API_BASE_URL.`,
      status: 502
    });
  }

  let payload: unknown = null;
  try {
    payload = await response.json();
  } catch {
    payload = null;
  }

  if (!response.ok) {
    throw coachApiErrorFromResponse(response.status, payload);
  }
  return asObject(payload);
}

type CachedMatchPayloads = {
  matchDetailPayload: JsonObject;
  timelinePayload: JsonObject;
  expiresAtMs: number;
};

const matchPayloadCacheTtlMs = 10 * 60 * 1000;

const cacheHost = globalThis as typeof globalThis & {
  __coachReviewMatchPayloadCache?: Map<string, CachedMatchPayloads>;
};

function matchPayloadCache(): Map<string, CachedMatchPayloads> {
  cacheHost.__coachReviewMatchPayloadCache ??= new Map();
  return cacheHost.__coachReviewMatchPayloadCache;
}

function matchPayloadCacheKey(puuid: string, riotMatchId: string): string {
  return `${puuid}:${riotMatchId}`;
}

function readCachedMatchPayloads(
  puuid: string,
  riotMatchId: string
): CachedMatchPayloads | null {
  const cache = matchPayloadCache();
  const cacheKey = matchPayloadCacheKey(puuid, riotMatchId);
  const entry = cache.get(cacheKey);
  if (entry === undefined) {
    return null;
  }
  if (entry.expiresAtMs < Date.now()) {
    cache.delete(cacheKey);
    return null;
  }
  return entry;
}

function writeCachedMatchPayloads(
  puuid: string,
  riotMatchId: string,
  matchDetailPayload: JsonObject,
  timelinePayload: JsonObject
): CachedMatchPayloads {
  const entry: CachedMatchPayloads = {
    matchDetailPayload,
    timelinePayload,
    expiresAtMs: Date.now() + matchPayloadCacheTtlMs
  };
  matchPayloadCache().set(matchPayloadCacheKey(puuid, riotMatchId), entry);
  return entry;
}

async function importMatchDetailTimeline(input: {
  puuid: string;
  riotMatchId: string;
  platform: ReviewPlatformRoute;
}): Promise<CachedMatchPayloads> {
  const cached = readCachedMatchPayloads(input.puuid, input.riotMatchId);
  if (cached !== null) {
    return cached;
  }

  const result = await postCoachApi("/riot/match-detail-timeline-imports", {
    riot_match_id: input.riotMatchId,
    platform_route: input.platform,
    source_session_id: `web-review-${input.riotMatchId}`
  });
  const matchDetailPayload = asObject(asObject(result.match_detail_snapshot).payload);
  const timelinePayload = asObject(asObject(result.match_timeline_snapshot).payload);
  return writeCachedMatchPayloads(
    input.puuid,
    input.riotMatchId,
    matchDetailPayload,
    timelinePayload
  );
}

const teamPositionToRole: Record<string, ReviewRoleKey> = {
  TOP: "top",
  JUNGLE: "jungle",
  MIDDLE: "mid",
  BOTTOM: "adc",
  UTILITY: "support"
};

function extractMatchSummary(
  matchDetailPayload: JsonObject,
  puuid: string,
  riotMatchId: string
): ReviewMatchSummary {
  const info = asObject(matchDetailPayload.info);
  const participants = asObjectArray(info.participants);
  const subject = participants.find((participant) => asString(participant.puuid) === puuid);
  const teamPosition = asString(subject?.teamPosition).trim().toUpperCase();
  const gameCreationMs = asNumber(info.gameCreation, 0);

  return {
    riotMatchId,
    champion: asString(subject?.championName, "Unknown champion"),
    role: teamPositionToRole[teamPosition] ?? "unknown",
    win: asBoolean(subject?.win, false),
    durationSec: asNumber(info.gameDuration, 0),
    playedAt: gameCreationMs > 0 ? new Date(gameCreationMs).toISOString() : "",
    queueId: asNumber(info.queueId, 0)
  };
}

export async function lookupReviewCandidates(input: {
  gameName: string;
  tagLine: string;
  platform: ReviewPlatformRoute;
}): Promise<ReviewLookupResult> {
  if (getCoachApiMode() === "fixture") {
    return fixtureLookupResult(input);
  }

  const resolution = await postCoachApi("/riot/puuid-resolutions", {
    game_name: input.gameName,
    tag_line: input.tagLine,
    platform_route: input.platform
  });
  const puuid = asString(resolution.puuid);
  if (puuid === "") {
    throw new CoachApiError({
      code: "riot_account_not_found",
      message: "That Riot ID could not be resolved on the selected platform.",
      status: 404
    });
  }

  const matchList = await postCoachApi("/riot/match-list-imports", {
    puuid,
    platform_route: input.platform,
    start: 0,
    count: 5,
    queue: 420
  });
  if (asString(matchList.status) === "rate_limited") {
    throw new CoachApiError({
      code: "riot_rate_limited",
      message: "Riot match history is rate limited. Wait a moment and retry the lookup.",
      status: 429,
      retryAfterSeconds: asNullableNumber(matchList.retry_after_seconds)
    });
  }
  const matchIds = asStringArray(matchList.imported_match_ids);
  if (matchIds.length === 0) {
    throw new CoachApiError({
      code: "no_recent_ranked_matches",
      message:
        "No recent Ranked Solo/Duo matches were found for that Riot ID on the selected platform.",
      status: 404
    });
  }

  // Fetch match details sequentially to stay friendly to Riot rate limits.
  const matches: ReviewMatchSummary[] = [];
  for (const riotMatchId of matchIds) {
    const payloads = await importMatchDetailTimeline({
      puuid,
      riotMatchId,
      platform: input.platform
    });
    matches.push(extractMatchSummary(payloads.matchDetailPayload, puuid, riotMatchId));
  }

  return {
    mode: "live",
    puuid,
    gameName: asString(resolution.game_name, input.gameName),
    tagLine: asString(resolution.tag_line, input.tagLine),
    platform: input.platform,
    matches
  };
}

function claimTextById(coachingClaims: JsonObject[], claimId: string): string | null {
  if (claimId === "") {
    return null;
  }
  const claim = coachingClaims.find((row) => asString(row.id) === claimId);
  if (claim === undefined) {
    return null;
  }
  const text = asString(claim.claim_text);
  return text === "" ? null : text;
}

function normalizeClaimView(
  raw: JsonObject,
  coachingClaims: JsonObject[],
  modelText: string | null
): ReviewClaimView {
  return {
    text: modelText ?? claimTextById(coachingClaims, asString(raw.claim_id)),
    supportLabel: asString(raw.support_label, "limited_data"),
    confidence: asNullableNumber(raw.confidence),
    evidenceRefIds: asStringArray(raw.evidence_ref_ids)
  };
}

function normalizeModelSynthesis(payload: JsonObject): ReviewModelSynthesisView | null {
  const modelSynthesisRaw = asObject(payload.model_synthesis);
  if (Object.keys(modelSynthesisRaw).length === 0) {
    return null;
  }
  const sectionsRaw = asObject(modelSynthesisRaw.sections);
  const whyItMattered = asObject(sectionsRaw.why_it_mattered);
  const phaseGuidance = asObject(sectionsRaw.phase_guidance);

  const sectionSupport: Record<string, ReviewSectionSupport> = {};
  for (const [sectionKey, rawSupport] of Object.entries(
    asObject(modelSynthesisRaw.section_support)
  )) {
    const supportObject = asObject(rawSupport);
    sectionSupport[sectionKey] = {
      supportLabel: asString(supportObject.support_label, "limited_data"),
      visibleLimits: asStringArray(supportObject.visible_limits)
    };
  }

  return {
    synthesisSchemaVersion: asString(modelSynthesisRaw.synthesis_schema_version),
    promptVersion: asString(modelSynthesisRaw.prompt_version),
    providerKind: asString(modelSynthesisRaw.provider_kind),
    sections: {
      timelineFindings: asObjectArray(sectionsRaw.timeline_findings).map((finding) => ({
        entryId: asString(finding.entry_id),
        timestamp: asString(finding.timestamp),
        title: asString(finding.title),
        coachingNote: asString(finding.coaching_note)
      })),
      reviewedMoment: asString(sectionsRaw.reviewed_moment),
      coachVerdict: asString(sectionsRaw.coach_verdict),
      whatHappened: asString(sectionsRaw.what_happened),
      macroReasoning: asString(whyItMattered.macro_reasoning),
      microReasoning: asString(whyItMattered.micro_reasoning),
      betterPlay: asString(sectionsRaw.better_play),
      primaryImprovement: asString(sectionsRaw.primary_improvement),
      positiveBehavior: asString(sectionsRaw.positive_behavior),
      nextGameHabit: asString(sectionsRaw.next_game_habit),
      matchupGuidance: asString(sectionsRaw.matchup_guidance),
      buildGuidance: asString(sectionsRaw.build_guidance),
      earlyGame: asString(phaseGuidance.early_game),
      midGame: asString(phaseGuidance.mid_game),
      lateGame: asString(phaseGuidance.late_game),
      knowledgeBasedNotes: asStringArray(sectionsRaw.knowledge_based_notes),
      evidenceRefs: asStringArray(sectionsRaw.evidence_refs)
    },
    sectionSupport
  };
}

function normalizeReportPayload(
  payload: JsonObject,
  coachingClaims: JsonObject[]
): ReviewReportDetails {
  const coachCard = asObject(payload.coach_card);
  const reviewWindow = asObject(payload.review_window);
  const dataReceipt = asObject(payload.data_receipt);
  const habit = asObject(coachCard.primary_next_game_habit);
  const modelSynthesis = normalizeModelSynthesis(payload);
  const modelSections = modelSynthesis?.sections ?? null;
  const modelVerdict = modelSections?.coachVerdict ?? "";
  const modelImprovement = modelSections?.primaryImprovement ?? "";
  const modelPositive = modelSections?.positiveBehavior ?? "";
  const modelHabit = modelSections?.nextGameHabit ?? "";

  return {
    role: asString(payload.role, "unknown"),
    rankBand: asString(payload.rank_band, "unknown"),
    rankTier: asNullableString(payload.rank_tier),
    rankContextSource: asString(payload.rank_context_source, "unknown"),
    coachingDepth: asString(payload.coaching_depth),
    roleTaxonomyKey: asString(payload.role_taxonomy_key),
    habitPatternKey: asString(payload.habit_pattern_key),
    visibleLimits: asStringArray(payload.visible_limits),
    reviewWindow: {
      windowType: asString(reviewWindow.window_type, "reviewed_window"),
      startMs: asNumber(reviewWindow.start_ms),
      endMs: asNumber(reviewWindow.end_ms),
      selectionReason: asString(reviewWindow.selection_reason),
      supportLabel: asString(reviewWindow.support_label, "timeline_supported")
    },
    mistakeTimeline: asObjectArray(payload.mistake_timeline).map((entry) => ({
      entryId: asString(entry.entry_id),
      timestamp: asString(entry.timestamp),
      startMs: asNumber(entry.start_ms),
      endMs: asNumber(entry.end_ms),
      windowType: asString(entry.window_type, "reviewed_window"),
      selectionReason: asString(entry.selection_reason),
      evidenceSummary: asString(entry.evidence_summary),
      supportLabel: asString(entry.support_label, "timeline_supported"),
      selectedReviewedMoment: asBoolean(entry.selected_reviewed_moment)
    })),
    coachVerdict: modelVerdict !== "" ? modelVerdict : asString(coachCard.coach_verdict),
    primaryImprovement: normalizeClaimView(
      asObject(coachCard.primary_improvement),
      coachingClaims,
      modelImprovement !== "" ? modelImprovement : null
    ),
    positiveBehavior: normalizeClaimView(
      asObject(coachCard.positive_behavior),
      coachingClaims,
      modelPositive !== "" ? modelPositive : null
    ),
    habit: {
      habitText: modelHabit !== "" ? modelHabit : asString(habit.habit_text),
      cue: asNullableString(habit.cue),
      attemptWindowCount: asNumber(habit.attempt_window_count, 3),
      role: asString(habit.role, asString(payload.role, "unknown")),
      rankBand: asString(habit.rank_band, asString(payload.rank_band, "unknown"))
    },
    known: asStringArray(coachCard.known),
    inferred: asStringArray(coachCard.inferred),
    unknown: asStringArray(coachCard.unknown),
    dataReceipt: {
      evidenceUsed: asStringArray(dataReceipt.evidence_used),
      evidenceMissing: asStringArray(dataReceipt.evidence_missing),
      limitations: asStringArray(dataReceipt.limitations),
      visibleLimits: asStringArray(dataReceipt.visible_limits),
      rankContextSource: asString(dataReceipt.rank_context_source, "unknown")
    },
    contextNotes: asObjectArray(payload.reviewed_moment_context_notes).map((note) => ({
      noteType: asString(note.note_type, "context"),
      title: asString(note.title),
      summary: asString(note.summary),
      supportLabel: asString(note.support_label, "knowledge_based"),
      known: asStringArray(note.known),
      inferred: asStringArray(note.inferred),
      unknown: asStringArray(note.unknown)
    })),
    modelSynthesis
  };
}

function normalizeReportResponse(input: {
  response: JsonObject;
  match: ReviewMatchSummary;
  puuid: string;
  platform: ReviewPlatformRoute;
}): ReviewReportView {
  const { response } = input;
  const coachingClaims = asObjectArray(response.coaching_claims);
  const coachCardPublished = asBoolean(response.coach_card_published);
  const reportPayload = asObject(asObject(response.player_match_report).report_payload);
  const report =
    coachCardPublished && Object.keys(reportPayload).length > 0
      ? normalizeReportPayload(reportPayload, coachingClaims)
      : null;

  return {
    mode: "live",
    status: asString(response.status, report === null ? "coach_card_blocked" : "coach_card_published"),
    coachCardPublished,
    modelSynthesisStatus: asString(response.model_synthesis_status, "deterministic_only"),
    modelSynthesisFallbackReason: asNullableString(response.model_synthesis_fallback_reason),
    qualityChecks: asObjectArray(response.quality_checks).map((check) => ({
      checkId: asString(check.check_id),
      gateClass: asString(check.gate_class),
      status: asString(check.status),
      errorCode: asNullableString(check.error_code),
      reason: asString(check.reason),
      blocking: asBoolean(check.blocking)
    })),
    retryActions: asStringArray(response.retry_actions),
    match: input.match,
    puuid: input.puuid,
    platform: input.platform,
    report
  };
}

export async function buildReviewReport(input: {
  puuid: string;
  platform: ReviewPlatformRoute;
  matchId: string;
}): Promise<ReviewReportView> {
  if (getCoachApiMode() === "fixture") {
    const fixture = fixtureReviewReport(input);
    if (fixture === null) {
      throw new CoachApiError({
        code: "unknown_fixture_match",
        message:
          "That match id is not part of the fixture set. Run the fixture lookup and pick a listed match.",
        status: 404
      });
    }
    return fixture;
  }

  const payloads = await importMatchDetailTimeline({
    puuid: input.puuid,
    riotMatchId: input.matchId,
    platform: input.platform
  });
  const match = extractMatchSummary(payloads.matchDetailPayload, input.puuid, input.matchId);

  const rankContext = await postCoachApi("/riot/verified-rank-contexts", {
    puuid: input.puuid,
    platform_route: input.platform
  });

  const response = await postCoachApi(
    "/riot/timeline-coach-card-reports",
    {
      match_detail_payload: payloads.matchDetailPayload,
      timeline_payload: payloads.timelinePayload,
      platform_route: input.platform,
      subject_puuid: input.puuid,
      source_session_id: `web-review-${input.matchId}`,
      source_session_state: "post_game_eligible",
      manual_lookup_session_id: `manual-web-${input.matchId}`,
      rank_tier: asNullableString(rankContext.rank_tier),
      rank_context_source: asString(rankContext.rank_context_source, "unknown"),
      synthesis_mode: "model_with_fallback"
    },
    reportCoachApiTimeoutMs
  );

  return normalizeReportResponse({
    response,
    match,
    puuid: input.puuid,
    platform: input.platform
  });
}
