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
  kills: number | null;
  deaths: number | null;
  assists: number | null;
  cs: number | null;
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

export type ReviewMinuteNote = {
  minute: number;
  timestamp: string;
  category: string;
  severity: string;
  observation: string;
  whyItMatters: string;
  betterPlay: string;
  expectedOutcome: string;
};

export type ReviewLaningReview = {
  matchupDynamic: string;
  earlyGamePlan: string;
  howYouPlayedIt: string;
  biggestLaningFix: string;
};

export type ReviewGameDecidingMoment = {
  timestamp: string;
  title: string;
  whatHappened: string;
  whyItMattered: string;
  betterPlay: string;
};

export type ReviewTopPriority = {
  title: string;
  why: string;
  howToPractice: string;
};

// Report tiers: "general" = post-game data only, "deep" = full VOD review,
// "auto" = legacy behavior (VOD facts merge when evidence happens to exist).
export const reviewAnalysisDepths = ["auto", "general", "deep"] as const;

export type ReviewAnalysisDepth = (typeof reviewAnalysisDepths)[number];

export function isReviewAnalysisDepth(value: string): value is ReviewAnalysisDepth {
  return (reviewAnalysisDepths as readonly string[]).includes(value);
}

export type ReviewReplayMoment = {
  timestamp: string;
  title: string;
  whatTheReplayShows: string;
  whyItMatters: string;
  betterPlay: string;
  expectedOutcome: string;
};

export type ReviewRoleSpecificReview = {
  focus: string;
  notes: string[];
};

export type ReviewModelSynthesisView = {
  synthesisSchemaVersion: string;
  promptVersion: string;
  providerKind: string;
  sections: {
    minuteNotes: ReviewMinuteNote[];
    gameDecidingMoment: ReviewGameDecidingMoment | null;
    coachVerdict: string;
    gameSummary: string;
    topPriorities: ReviewTopPriority[];
    laningReview: ReviewLaningReview | null;
    midLateReview: string;
    roleSpecificReview: ReviewRoleSpecificReview | null;
    matchupGuidance: string;
    buildGuidance: string;
    positiveNotes: string[];
    primaryImprovement: string;
    nextGameHabit: string;
    knowledgeBasedNotes: string[];
    evidenceRefs: string[];
    // Deep tier only (synthesis schema v6): moments actually watched on the
    // replay. Empty on the general tier.
    replayReview: ReviewReplayMoment[];
  };
  sectionSupport: Record<string, ReviewSectionSupport>;
};

export type NotebookFact = {
  ms: number;
  timestamp: string;
  category: string;
  basis: string;
  text: string;
};

export type NotebookSnapshot = {
  at: string;
  cs: number | null;
  level: number | null;
  totalGold: number | null;
  unspentGold: number | null;
  positionRegion: string | null;
  opponentLevel: number | null;
  csDiff: number | null;
  goldDiff: number | null;
  xpDiff: number | null;
  champDamageDealt: number | null;
  damageTaken: number | null;
  opponentChampDamageDealt: number | null;
};

export type NotebookMinute = {
  minute: number;
  label: string;
  startMs: number;
  endMs: number;
  snapshot: NotebookSnapshot | null;
  facts: NotebookFact[];
};

export type NotebookPattern = {
  key: string;
  summary: string;
};

export type ReviewMinuteNotebook = {
  status: string;
  subjectChampion: string;
  subjectRole: string;
  laneOpponentChampion: string | null;
  minutes: NotebookMinute[];
  patterns: NotebookPattern[];
  dataNotes: string[];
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
  minuteNotebook: ReviewMinuteNotebook | null;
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
  analysisDepth: ReviewAnalysisDepth;
  vodEvidenceUsed: boolean;
  report: ReviewReportDetails | null;
};

export type VodReviewJobView = {
  status: string;
  detail: string;
  failureCode: string | null;
  framesCaptured: number | null;
  framesAnalyzed: number | null;
  framesTotal: number | null;
  gameTimeS: number | null;
  speedX: number | null;
  etaS: number | null;
  updatedAt: string;
};

export type VodReviewStatusView = {
  mode: CoachApiMode;
  evidenceReady: boolean;
  job: VodReviewJobView | null;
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
  // Riot rejects the key itself with 401/403 — for development keys this
  // almost always means the daily key expired.
  if ((status === 401 || status === 403) && errorCode.startsWith("riot_")) {
    return new CoachApiError({
      code: "riot_api_key_rejected",
      message:
        "Riot rejected the configured API key (development keys expire daily). Refresh RIOT_API_KEY, restart the API, and retry.",
      status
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

async function getCoachApi(
  path: string,
  params: Record<string, string>,
  timeoutMs: number = defaultCoachApiTimeoutMs
): Promise<JsonObject> {
  const baseUrl = coachApiBaseUrl();
  const query = new URLSearchParams(params).toString();
  let response: Response;
  try {
    response = await fetch(`${baseUrl}${path}?${query}`, {
      method: "GET",
      headers: coachApiHeaders(),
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

// Built report views are cached briefly so the PDF export renders the exact
// report the user just viewed instead of re-running model synthesis (which is
// slow, costs an OpenAI call, and could word things differently).
type CachedReportView = {
  view: ReviewReportView;
  expiresAtMs: number;
};

const reportViewCacheTtlMs = 10 * 60 * 1000;

const reportCacheHost = globalThis as typeof globalThis & {
  __coachReviewReportViewCache?: Map<string, CachedReportView>;
};

function reportViewCache(): Map<string, CachedReportView> {
  reportCacheHost.__coachReviewReportViewCache ??= new Map();
  return reportCacheHost.__coachReviewReportViewCache;
}

function reportViewCacheKey(input: {
  puuid: string;
  platform: ReviewPlatformRoute;
  matchId: string;
  depth?: ReviewAnalysisDepth;
}): string {
  return `${input.puuid}:${input.platform}:${input.matchId}:${input.depth ?? "auto"}`;
}

// Concurrent identical report builds (the deep pre-warm call racing the page
// render, or two open tabs) share one in-flight promise so model synthesis
// never runs twice for the same report.
const pendingReportBuildsHost = globalThis as typeof globalThis & {
  __coachReviewPendingReportBuilds?: Map<string, Promise<ReviewReportView>>;
};

function pendingReportBuilds(): Map<string, Promise<ReviewReportView>> {
  pendingReportBuildsHost.__coachReviewPendingReportBuilds ??= new Map();
  return pendingReportBuildsHost.__coachReviewPendingReportBuilds;
}

function readCachedReportView(input: {
  puuid: string;
  platform: ReviewPlatformRoute;
  matchId: string;
  depth?: ReviewAnalysisDepth;
}): ReviewReportView | null {
  const cache = reportViewCache();
  const cacheKey = reportViewCacheKey(input);
  const entry = cache.get(cacheKey);
  if (entry === undefined) {
    return null;
  }
  if (entry.expiresAtMs < Date.now()) {
    cache.delete(cacheKey);
    return null;
  }
  return entry.view;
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
  const laneCs = asNullableNumber(subject?.totalMinionsKilled);
  const jungleCs = asNullableNumber(subject?.neutralMinionsKilled);

  return {
    riotMatchId,
    champion: asString(subject?.championName, "Unknown champion"),
    role: teamPositionToRole[teamPosition] ?? "unknown",
    win: asBoolean(subject?.win, false),
    durationSec: asNumber(info.gameDuration, 0),
    playedAt: gameCreationMs > 0 ? new Date(gameCreationMs).toISOString() : "",
    queueId: asNumber(info.queueId, 0),
    kills: asNullableNumber(subject?.kills),
    deaths: asNullableNumber(subject?.deaths),
    assists: asNullableNumber(subject?.assists),
    cs: laneCs !== null || jungleCs !== null ? (laneCs ?? 0) + (jungleCs ?? 0) : null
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

  // One backend call returns picker summaries for the last 20 ranked games
  // (Solo/Duo + Flex, like the Riot client) from match details only — the
  // heavy timeline import happens later, for the one match actually opened.
  const summariesResponse = await postCoachApi(
    "/riot/ranked-match-summaries",
    {
      puuid,
      platform_route: input.platform,
      count: 20
    },
    60_000
  );
  const summaryRows = asObjectArray(summariesResponse.matches);
  if (asString(summariesResponse.status) === "rate_limited" && summaryRows.length === 0) {
    throw new CoachApiError({
      code: "riot_rate_limited",
      message: "Riot match history is rate limited. Wait a moment and retry the lookup.",
      status: 429,
      retryAfterSeconds: asNullableNumber(summariesResponse.retry_after_seconds)
    });
  }
  if (summaryRows.length === 0) {
    throw new CoachApiError({
      code: "no_recent_ranked_matches",
      message:
        "No recent ranked matches (Solo/Duo or Flex) were found for that Riot ID on the selected platform.",
      status: 404
    });
  }

  const matches: ReviewMatchSummary[] = summaryRows.map((row) => {
    const teamPosition = asString(row.team_position).trim().toUpperCase();
    const gameCreationMs = asNumber(row.game_creation_ms, 0);
    return {
      riotMatchId: asString(row.riot_match_id),
      champion: asString(row.champion, "Unknown champion"),
      role: teamPositionToRole[teamPosition] ?? "unknown",
      win: asBoolean(row.win, false),
      durationSec: asNumber(row.duration_seconds, 0),
      playedAt: gameCreationMs > 0 ? new Date(gameCreationMs).toISOString() : "",
      queueId: asNumber(row.queue_id, 0),
      kills: asNullableNumber(row.kills),
      deaths: asNullableNumber(row.deaths),
      assists: asNullableNumber(row.assists),
      cs: asNullableNumber(row.cs)
    };
  });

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
  const decidingRaw = asObject(sectionsRaw.game_deciding_moment);
  const roleReviewRaw = asObject(sectionsRaw.role_specific_review);
  const laningReviewRaw = asObject(sectionsRaw.laning_review);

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
      minuteNotes: asObjectArray(sectionsRaw.minute_notes).map((note) => ({
        minute: asNumber(note.minute, 0),
        timestamp: asString(note.timestamp),
        category: asString(note.category, "general"),
        severity: asString(note.severity, "info"),
        observation: asString(note.observation),
        whyItMatters: asString(note.why_it_matters),
        betterPlay: asString(note.better_play),
        expectedOutcome: asString(note.expected_outcome)
      })),
      gameDecidingMoment:
        Object.keys(decidingRaw).length > 0
          ? {
              timestamp: asString(decidingRaw.timestamp),
              title: asString(decidingRaw.title),
              whatHappened: asString(decidingRaw.what_happened),
              whyItMattered: asString(decidingRaw.why_it_mattered),
              betterPlay: asString(decidingRaw.better_play)
            }
          : null,
      coachVerdict: asString(sectionsRaw.coach_verdict),
      gameSummary: asString(sectionsRaw.game_summary),
      topPriorities: asObjectArray(sectionsRaw.top_priorities).map((priority) => ({
        title: asString(priority.title),
        why: asString(priority.why),
        howToPractice: asString(priority.how_to_practice)
      })),
      laningReview:
        Object.keys(laningReviewRaw).length > 0
          ? {
              matchupDynamic: asString(laningReviewRaw.matchup_dynamic),
              earlyGamePlan: asString(laningReviewRaw.early_game_plan),
              howYouPlayedIt: asString(laningReviewRaw.how_you_played_it),
              biggestLaningFix: asString(laningReviewRaw.biggest_laning_fix)
            }
          : null,
      midLateReview: asString(sectionsRaw.mid_late_review),
      roleSpecificReview:
        Object.keys(roleReviewRaw).length > 0
          ? {
              focus: asString(roleReviewRaw.focus),
              notes: asStringArray(roleReviewRaw.notes)
            }
          : null,
      matchupGuidance: asString(sectionsRaw.matchup_guidance),
      buildGuidance: asString(sectionsRaw.build_guidance),
      positiveNotes: asStringArray(sectionsRaw.positive_notes),
      primaryImprovement: asString(sectionsRaw.primary_improvement),
      nextGameHabit: asString(sectionsRaw.next_game_habit),
      knowledgeBasedNotes: asStringArray(sectionsRaw.knowledge_based_notes),
      evidenceRefs: asStringArray(sectionsRaw.evidence_refs),
      replayReview: asObjectArray(sectionsRaw.replay_review).map((moment) => ({
        timestamp: asString(moment.timestamp),
        title: asString(moment.title),
        whatTheReplayShows: asString(moment.what_the_replay_shows),
        whyItMatters: asString(moment.why_it_matters),
        betterPlay: asString(moment.better_play),
        expectedOutcome: asString(moment.expected_outcome)
      }))
    },
    sectionSupport
  };
}

function asNullableNumberField(value: unknown): number | null {
  return typeof value === "number" && Number.isFinite(value) ? value : null;
}

function normalizeMinuteNotebook(payload: JsonObject): ReviewMinuteNotebook | null {
  const notebookRaw = asObject(payload.minute_notebook);
  if (Object.keys(notebookRaw).length === 0) {
    return null;
  }
  const subject = asObject(notebookRaw.subject);
  const opponent = asObject(notebookRaw.lane_opponent);
  const patterns: NotebookPattern[] = [];
  for (const [key, rawPattern] of Object.entries(asObject(notebookRaw.patterns))) {
    const summary = asString(asObject(rawPattern).summary);
    if (summary !== "") {
      patterns.push({ key, summary });
    }
  }
  return {
    status: asString(notebookRaw.status, "built"),
    subjectChampion: asString(subject.champion, "Unknown"),
    subjectRole: asString(subject.role, "unknown"),
    laneOpponentChampion:
      Object.keys(opponent).length > 0 ? asString(opponent.champion) || null : null,
    minutes: asObjectArray(notebookRaw.minutes).map((minute) => {
      const snapshotRaw = asObject(minute.snapshot);
      const snapshot: NotebookSnapshot | null =
        Object.keys(snapshotRaw).length > 0
          ? {
              at: asString(snapshotRaw.at),
              cs: asNullableNumberField(snapshotRaw.cs),
              level: asNullableNumberField(snapshotRaw.level),
              totalGold: asNullableNumberField(snapshotRaw.total_gold),
              unspentGold: asNullableNumberField(snapshotRaw.unspent_gold),
              positionRegion: asNullableString(snapshotRaw.position_region),
              opponentLevel: asNullableNumberField(snapshotRaw.opponent_level),
              csDiff: asNullableNumberField(snapshotRaw.cs_diff),
              goldDiff: asNullableNumberField(snapshotRaw.gold_diff),
              xpDiff: asNullableNumberField(snapshotRaw.xp_diff),
              champDamageDealt: asNullableNumberField(snapshotRaw.champ_damage_dealt),
              damageTaken: asNullableNumberField(snapshotRaw.damage_taken),
              opponentChampDamageDealt: asNullableNumberField(
                snapshotRaw.opponent_champ_damage_dealt
              )
            }
          : null;
      return {
        minute: asNumber(minute.minute, 0),
        label: asString(minute.label),
        startMs: asNumber(minute.start_ms, 0),
        endMs: asNumber(minute.end_ms, 0),
        snapshot,
        facts: asObjectArray(minute.facts).map((fact) => ({
          ms: asNumber(fact.ms, 0),
          timestamp: asString(fact.timestamp),
          category: asString(fact.category, "general"),
          basis: asString(fact.basis, "event"),
          text: asString(fact.text)
        }))
      };
    }),
    patterns,
    dataNotes: asStringArray(notebookRaw.data_notes)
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
  const minuteNotebook = normalizeMinuteNotebook(payload);
  const modelSections = modelSynthesis?.sections ?? null;
  const modelVerdict = modelSections?.coachVerdict ?? "";
  const modelImprovement = modelSections?.primaryImprovement ?? "";
  const modelPositive = modelSections?.positiveNotes?.[0] ?? "";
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
    modelSynthesis,
    minuteNotebook
  };
}

function normalizeReportResponse(input: {
  response: JsonObject;
  match: ReviewMatchSummary;
  puuid: string;
  platform: ReviewPlatformRoute;
  depth: ReviewAnalysisDepth;
}): ReviewReportView {
  const { response } = input;
  const coachingClaims = asObjectArray(response.coaching_claims);
  const coachCardPublished = asBoolean(response.coach_card_published);
  const reportPayload = asObject(asObject(response.player_match_report).report_payload);
  const report =
    coachCardPublished && Object.keys(reportPayload).length > 0
      ? normalizeReportPayload(reportPayload, coachingClaims)
      : null;
  const analysisDepthRaw = asString(response.analysis_depth, input.depth);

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
    analysisDepth: isReviewAnalysisDepth(analysisDepthRaw) ? analysisDepthRaw : input.depth,
    vodEvidenceUsed: asBoolean(response.vod_evidence_used),
    report
  };
}

export async function buildReviewReport(input: {
  puuid: string;
  platform: ReviewPlatformRoute;
  matchId: string;
  depth?: ReviewAnalysisDepth;
}): Promise<ReviewReportView> {
  const depth: ReviewAnalysisDepth = input.depth ?? "auto";
  if (getCoachApiMode() === "fixture") {
    const fixture = fixtureReviewReport({ ...input, depth });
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

  const cachedView = readCachedReportView({ ...input, depth });
  if (cachedView !== null) {
    return cachedView;
  }

  const pendingKey = reportViewCacheKey({ ...input, depth });
  const pending = pendingReportBuilds();
  const inFlight = pending.get(pendingKey);
  if (inFlight !== undefined) {
    return inFlight;
  }

  const build = (async (): Promise<ReviewReportView> => {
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
        synthesis_mode: "model_with_fallback",
        analysis_depth: depth
      },
      reportCoachApiTimeoutMs
    );

    const view = normalizeReportResponse({
      response,
      match,
      puuid: input.puuid,
      platform: input.platform,
      depth
    });
    // Only published reports are worth pinning for the full TTL. Caching a
    // blocked/empty view for 10 minutes makes a transient quality-gate block
    // look permanent across reloads and retries.
    if (view.coachCardPublished) {
      reportViewCache().set(pendingKey, {
        view,
        expiresAtMs: Date.now() + reportViewCacheTtlMs
      });
    }
    return view;
  })();

  pending.set(pendingKey, build);
  try {
    return await build;
  } finally {
    pending.delete(pendingKey);
  }
}

function normalizeVodReviewJob(raw: JsonObject): VodReviewJobView | null {
  if (Object.keys(raw).length === 0) {
    return null;
  }
  const progress = asObject(raw.progress);
  return {
    status: asString(raw.status, "requested"),
    detail: asString(raw.detail),
    failureCode: asNullableString(raw.failure_code),
    framesCaptured: asNullableNumber(progress.frames_captured),
    framesAnalyzed: asNullableNumber(progress.frames_analyzed),
    framesTotal: asNullableNumber(progress.frames_total),
    gameTimeS: asNullableNumber(progress.game_time_s),
    speedX: asNullableNumber(progress.speed_x),
    etaS: asNullableNumber(progress.eta_s),
    updatedAt: asString(raw.updated_at)
  };
}

export async function getVodReviewStatus(input: {
  puuid: string;
  platform: ReviewPlatformRoute;
  matchId: string;
}): Promise<VodReviewStatusView> {
  if (getCoachApiMode() === "fixture") {
    // Fixture matches behave as already-analyzed so the deep flow renders
    // deterministically offline.
    return { mode: "fixture", evidenceReady: true, job: null };
  }
  const response = await getCoachApi("/vod-review/status", {
    riot_match_id: input.matchId,
    subject_puuid: input.puuid
  });
  return {
    mode: "live",
    evidenceReady: asBoolean(response.evidence_ready),
    job: normalizeVodReviewJob(asObject(response.job))
  };
}

export async function requestVodReview(input: {
  puuid: string;
  platform: ReviewPlatformRoute;
  matchId: string;
  champion?: string;
}): Promise<VodReviewStatusView> {
  if (getCoachApiMode() === "fixture") {
    return { mode: "fixture", evidenceReady: true, job: null };
  }
  // Resolve the subject champion and the game length from the match detail
  // (cached import): the champion makes deep links work without the picker's
  // hint, and the duration lets the capture host report an honest ETA.
  let champion = input.champion?.trim() ?? "";
  let durationSec = 0;
  try {
    const payloads = await importMatchDetailTimeline({
      puuid: input.puuid,
      riotMatchId: input.matchId,
      platform: input.platform
    });
    const summary = extractMatchSummary(payloads.matchDetailPayload, input.puuid, input.matchId);
    if (champion === "") {
      champion = summary.champion;
    }
    durationSec = summary.durationSec;
  } catch (error) {
    // The duration is a nicety; without a champion the request cannot proceed.
    if (champion === "") {
      throw error;
    }
  }
  // Remakes/early surrenders block at the report gate anyway — refuse the
  // capture job up front instead of spending minutes replaying nothing.
  if (durationSec > 0 && durationSec < 300) {
    throw new CoachApiError({
      code: "match_too_short_to_review",
      message:
        "This match ended in under five minutes (remake or early surrender), so there is not enough play for a VOD review. Pick a different match.",
      status: 422
    });
  }
  const response = await postCoachApi("/vod-review/requests", {
    riot_match_id: input.matchId,
    subject_puuid: input.puuid,
    subject_champion: champion,
    platform_route: input.platform,
    ...(durationSec >= 60 && durationSec <= 7200
      ? { expected_game_duration_s: durationSec }
      : {})
  });
  return {
    mode: "live",
    evidenceReady: asBoolean(response.evidence_ready),
    job: normalizeVodReviewJob(asObject(response.job))
  };
}
