import { AuthPlaceholder, RiotDisclaimer } from "@lol-coach/ui";

import {
  buildReviewReport,
  CoachApiError,
  getCoachApiMode,
  getVodReviewStatus,
  isReviewAnalysisDepth,
  type NotebookMinute,
  type ReviewAnalysisDepth,
  type ReviewMinuteNote,
  type ReviewMinuteNotebook,
  type ReviewModelSynthesisView,
  type ReviewReportView
} from "../coach-api";
import { isReviewPlatformRoute } from "../review-platforms";
import { DeepReviewProgress } from "./deep-review-progress";

type ReviewReportPageProps = {
  searchParams?: Promise<Record<string, string | string[] | undefined>>;
};

type ReportLoadError = {
  code: string;
  message: string;
  retryAfterSeconds: number | null;
};

const roleLabels: Record<string, string> = {
  top: "Top",
  jungle: "Jungle",
  mid: "Mid",
  adc: "ADC",
  support: "Support"
};

const rankBandLabels: Record<string, string> = {
  iron_bronze_silver: "Iron–Silver",
  gold_platinum_emerald: "Gold–Emerald",
  diamond_master: "Diamond–Master",
  grandmaster_challenger: "GM–Challenger"
};

const rankContextSourceLabels: Record<string, string> = {
  verified_riot_ranked_tier: "verified rank",
  user_declared_unverified: "self-declared rank",
  unknown: "rank unknown",
  test_fixture: "Test fixture rank (sample data)"
};

const categoryLabels: Record<string, string> = {
  trading: "Trading",
  wave: "Wave",
  vision: "Vision",
  roam: "Roam",
  objective: "Objective",
  death: "Death",
  combat: "Fight",
  reset: "Reset",
  positioning: "Positioning",
  tempo: "Tempo",
  level: "Level",
  general: "General"
};

function firstSearchParam(value: string | string[] | undefined): string {
  if (Array.isArray(value)) {
    return value[0] ?? "";
  }
  return value ?? "";
}

function roleLabel(role: string): string {
  return roleLabels[role] ?? "Unknown role";
}

function gameClock(milliseconds: number): string {
  const totalSeconds = Math.max(0, Math.floor(milliseconds / 1000));
  const minutes = Math.floor(totalSeconds / 60);
  const seconds = totalSeconds % 60;
  return `${minutes}:${String(seconds).padStart(2, "0")}`;
}

function durationLabel(durationSec: number): string {
  return gameClock(durationSec * 1000);
}

function queueLabel(queueId: number): string {
  if (queueId === 420) {
    return "Ranked Solo/Duo";
  }
  if (queueId === 440) {
    return "Ranked Flex";
  }
  return `Queue ${queueId}`;
}

function playedAtLabel(playedAt: string): string {
  if (playedAt === "") {
    return "";
  }
  const date = new Date(playedAt);
  if (Number.isNaN(date.getTime())) {
    return "";
  }
  return new Intl.DateTimeFormat("en-US", {
    month: "short",
    day: "numeric"
  }).format(date);
}

function signed(value: number): string {
  return value > 0 ? `+${value}` : String(value);
}

function quietLaneSummary(minutes: NotebookMinute[]): string {
  const lastSnapshot = [...minutes].reverse().find((row) => row.snapshot !== null)?.snapshot;
  if (!lastSnapshot) {
    return "Quiet stretch — no recorded events.";
  }
  const parts: string[] = [];
  if (lastSnapshot.goldDiff !== null) {
    const state =
      lastSnapshot.goldDiff <= -300
        ? "falling behind"
        : lastSnapshot.goldDiff >= 300
          ? "pulling ahead"
          : "even lane";
    parts.push(`${state} (gold ${signed(lastSnapshot.goldDiff)}g vs lane opponent)`);
  }
  if (lastSnapshot.csDiff !== null && Math.abs(lastSnapshot.csDiff) >= 8) {
    parts.push(`CS ${signed(lastSnapshot.csDiff)}`);
  }
  if (parts.length === 0) {
    return "Quiet stretch — no recorded events.";
  }
  return `Quiet stretch — ${parts.join(", ")}.`;
}

type SheetRow =
  | { kind: "minute"; minute: NotebookMinute; notes: ReviewMinuteNote[] }
  | { kind: "quiet"; label: string; startMinute: number; summary: string };

function buildSheetRows(
  notebook: ReviewMinuteNotebook | null,
  model: ReviewModelSynthesisView | null
): SheetRow[] {
  const notesByMinute = new Map<number, ReviewMinuteNote[]>();
  for (const note of model?.sections.minuteNotes ?? []) {
    const existing = notesByMinute.get(note.minute) ?? [];
    existing.push(note);
    notesByMinute.set(note.minute, existing);
  }

  if (notebook === null || notebook.minutes.length === 0) {
    // No deterministic spine: render the model notes alone, chronologically.
    return [...(model?.sections.minuteNotes ?? [])]
      .sort((a, b) => a.minute - b.minute)
      .map((note) => ({
        kind: "minute" as const,
        minute: {
          minute: note.minute,
          label: note.timestamp,
          startMs: note.minute * 60_000,
          endMs: (note.minute + 1) * 60_000,
          snapshot: null,
          facts: []
        },
        notes: [note]
      }));
  }

  const rows: SheetRow[] = [];
  let quietRun: NotebookMinute[] = [];

  const flushQuietRun = () => {
    const first = quietRun[0];
    const last = quietRun[quietRun.length - 1];
    if (first === undefined || last === undefined) {
      return;
    }
    const startLabel = first.label.split("–")[0] ?? gameClock(first.startMs);
    const endLabel = last.label.split("–")[1] ?? gameClock(last.endMs);
    rows.push({
      kind: "quiet",
      label: quietRun.length === 1 ? first.label : `${startLabel}–${endLabel}`,
      startMinute: first.minute,
      summary: quietLaneSummary(quietRun)
    });
    quietRun = [];
  };

  for (const minute of notebook.minutes) {
    const notes = notesByMinute.get(minute.minute) ?? [];
    if (minute.facts.length === 0 && notes.length === 0) {
      quietRun.push(minute);
      continue;
    }
    flushQuietRun();
    rows.push({ kind: "minute", minute, notes });
  }
  flushQuietRun();
  return rows;
}

function severityRank(rows: ReviewMinuteNote[]): string {
  const order = ["critical", "major", "minor", "info", "good"];
  for (const severity of order) {
    if (rows.some((note) => note.severity === severity)) {
      return severity;
    }
  }
  return "info";
}

export default async function ReviewReportPage({ searchParams }: ReviewReportPageProps) {
  const params = await searchParams;
  const puuid = firstSearchParam(params?.puuid);
  const platformParam = firstSearchParam(params?.platform).toLowerCase();
  const matchId = firstSearchParam(params?.matchId);
  const platform = isReviewPlatformRoute(platformParam) ? platformParam : null;
  const depthParam = firstSearchParam(params?.depth).toLowerCase();
  const depth: ReviewAnalysisDepth = isReviewAnalysisDepth(depthParam) ? depthParam : "auto";
  const championParam = firstSearchParam(params?.champion);

  let view: ReviewReportView | null = null;
  let loadError: ReportLoadError | null = null;
  let deepPending = false;

  if (puuid === "" || platform === null || matchId === "") {
    loadError = {
      code: "missing_review_parameters",
      message:
        "This report link is missing puuid, platform, or matchId. Start again from the review lookup.",
      retryAfterSeconds: null
    };
  } else {
    // The deep tier needs stored VOD evidence; when it is missing, the page
    // shows the live capture pipeline instead of a report.
    if (depth === "deep") {
      try {
        const vodStatus = await getVodReviewStatus({ puuid, platform, matchId });
        deepPending = !vodStatus.evidenceReady;
      } catch {
        deepPending = true;
      }
    }
    if (!deepPending) {
      try {
        view = await buildReviewReport({ puuid, platform, matchId, depth });
      } catch (error) {
        if (error instanceof CoachApiError && error.code === "vod_evidence_missing") {
          // Evidence disappeared between the status check and the report build
          // (in-process store restart) — fall back to the pipeline view.
          deepPending = true;
        } else {
          loadError =
            error instanceof CoachApiError
              ? {
                  code: error.code,
                  message: error.message,
                  retryAfterSeconds: error.retryAfterSeconds
                }
              : {
                  code: "review_report_failed",
                  message: "The coaching backend could not build this report.",
                  retryAfterSeconds: null
                };
        }
      }
    }
  }

  const apiMode = view?.mode ?? getCoachApiMode();
  const report = view?.report ?? null;
  const model = report?.modelSynthesis ?? null;
  const sections = model?.sections ?? null;
  const notebook = report?.minuteNotebook ?? null;
  const sheetRows = report !== null ? buildSheetRows(notebook, model) : [];
  const decidingStartMinute =
    report !== null ? Math.floor(report.reviewWindow.startMs / 60_000) : -1;
  const decidingEndMinute =
    report !== null
      ? Math.floor(Math.max(report.reviewWindow.endMs - 1, report.reviewWindow.startMs) / 60_000)
      : -1;
  const verdict = sections?.coachVerdict ?? report?.coachVerdict ?? "";
  const positives =
    sections !== null && sections.positiveNotes.length > 0
      ? sections.positiveNotes
      : report?.positiveBehavior.text !== null && report?.positiveBehavior.text !== undefined
        ? [report.positiveBehavior.text]
        : [];

  return (
    <div className="shell rr-shell">
      <header className="topbar rr-topbar">
        <a className="brand brand-link" href="/" aria-label="AI League of Legends Coach home">
          <strong>AI LoL Coach</strong>
          <span>Review report</span>
        </a>
        <div className="nav-note">Post-game review · minute by minute · one habit</div>
        <AuthPlaceholder className="auth-pill" />
      </header>

      <main
        aria-label="Review report page"
        className="rr-main"
        data-analysis-depth={view?.analysisDepth ?? depth}
        data-api-mode={apiMode}
        data-coach-card-published={String(view?.coachCardPublished ?? false)}
        data-model-synthesis-status={view?.modelSynthesisStatus ?? "unavailable"}
        data-rank-band={report?.rankBand ?? "unknown"}
        data-rank-context-source={report?.rankContextSource ?? "unknown"}
        data-review-report="true"
        data-role={report?.role ?? "unknown"}
        data-ui="review-report-page"
      >
        {apiMode === "fixture" ? (
          <section aria-label="Fixture mode banner" className="rr-banner" data-ui="fixture-mode-banner">
            <strong>Fixture mode — sample data.</strong> This report is a deterministic
            sample, not a live Riot import or model synthesis run.
          </section>
        ) : null}

        {deepPending && platform !== null ? (
          <DeepReviewProgress
            champion={championParam === "" ? null : championParam}
            matchId={matchId}
            platform={platform}
            puuid={puuid}
          />
        ) : null}

        {loadError !== null ? (
          <section
            aria-labelledby="review-report-error-title"
            className="rr-card rr-state"
            data-error-code={loadError.code}
            data-ui="review-report-error"
          >
            <p className="rr-eyebrow">Report unavailable</p>
            <h1 id="review-report-error-title">This report could not be built</h1>
            <p>{loadError.message}</p>
            {loadError.retryAfterSeconds !== null ? (
              <p data-ui="review-report-retry-after">
                Retry in about {loadError.retryAfterSeconds} seconds.
              </p>
            ) : null}
            <a className="rr-secondary" href="/review">
              Back to review lookup
            </a>
            <RiotDisclaimer className="riot-disclaimer" />
          </section>
        ) : null}

        {view !== null && !view.coachCardPublished ? (
          <section
            aria-labelledby="review-blocked-title"
            className="rr-card rr-state"
            data-report-status={view.status}
            data-ui="review-report-blocked"
          >
            <p className="rr-eyebrow">Review blocked</p>
            <h1 id="review-blocked-title">No review was published for this match</h1>
            <p>
              The quality gates below blocked publication. No review is shown when the
              evidence cannot support an honest one.
            </p>
            <ul className="rr-check-list" aria-label="Blocking quality checks">
              {view.qualityChecks.map((check) => (
                <li
                  data-check-id={check.checkId}
                  data-error-code={check.errorCode ?? "unknown"}
                  data-status={check.status}
                  data-ui="review-quality-check"
                  key={`${check.checkId}-${check.errorCode ?? "unknown"}`}
                >
                  <strong>{check.gateClass !== "" ? check.gateClass : check.checkId}</strong>
                  <span>{check.reason}</span>
                </li>
              ))}
            </ul>
            {view.retryActions.length > 0 ? (
              <p data-ui="review-retry-actions">Next options: {view.retryActions.join(", ")}.</p>
            ) : null}
            <a className="rr-secondary" href="/review">
              Pick a different match
            </a>
            <p className="rr-fine" data-ui="review-post-game-note">
              Post-game review only. This page coaches your next ranked game and never
              issues instructions during an active match.
            </p>
            <RiotDisclaimer className="riot-disclaimer" />
          </section>
        ) : null}

        {view !== null && view.coachCardPublished && report === null ? (
          // Defensive: published flag without a payload must never render a
          // silent blank page.
          <section
            aria-labelledby="review-report-empty-title"
            className="rr-card rr-state"
            data-ui="review-report-empty"
          >
            <p className="rr-eyebrow">Report unavailable</p>
            <h1 id="review-report-empty-title">This report came back empty</h1>
            <p>
              The backend published a review without a readable payload. Reload the
              page; if it persists, re-import the match.
            </p>
            <a className="rr-secondary" href="/review">
              Back to review lookup
            </a>
            <RiotDisclaimer className="riot-disclaimer" />
          </section>
        ) : null}

        {view !== null && view.coachCardPublished && report !== null ? (
          <>
            {/* ============================== HERO ============================== */}
            <section
              aria-label="Report header"
              className="rr-hero"
              data-rank-band={report.rankBand}
              data-rank-context-source={report.rankContextSource}
              data-role={report.role}
              data-ui="review-report-header"
            >
              <p className="rr-eyebrow">Post-game review</p>
              <h1 id="review-report-title">
                {view.match !== null
                  ? `${view.match.champion} · ${roleLabel(report.role)}`
                  : roleLabel(report.role)}
              </h1>
              <p className="rr-hero-sub">
                {view.match !== null ? (
                  <>
                    <span
                      className={view.match.win ? "rr-win" : "rr-loss"}
                      data-ui="review-result"
                    >
                      {view.match.win ? "Victory" : "Defeat"}
                    </span>
                    {" · "}
                    {durationLabel(view.match.durationSec)}
                    {" · "}
                    {queueLabel(view.match.queueId)}
                    {playedAtLabel(view.match.playedAt) !== ""
                      ? ` · ${playedAtLabel(view.match.playedAt)}`
                      : ""}
                    {notebook?.laneOpponentChampion
                      ? ` · lane vs ${notebook.laneOpponentChampion}`
                      : ""}
                  </>
                ) : (
                  "Reviewed match"
                )}
              </p>
              <p className="rr-hero-badges" aria-label="Role and rank context">
                <span data-role={report.role} data-ui="review-role-badge">
                  {roleLabel(report.role)}
                </span>
                <span
                  data-rank-band={report.rankBand}
                  data-rank-tier={report.rankTier ?? "unknown"}
                  data-ui="review-rank-badge"
                >
                  {rankBandLabels[report.rankBand] ?? report.rankBand}
                  {report.rankTier !== null ? ` · ${report.rankTier}` : ""}
                </span>
                <span
                  data-rank-context-source={report.rankContextSource}
                  data-ui="review-rank-context-badge"
                >
                  {rankContextSourceLabels[report.rankContextSource] ?? report.rankContextSource}
                </span>
                {view.analysisDepth === "deep" ? (
                  <span className="rr-depth-hero-badge" data-ui="review-depth-badge">
                    In-depth analysis · full VOD review
                  </span>
                ) : null}
                {view.analysisDepth === "general" ? (
                  <span data-ui="review-depth-badge">General overview</span>
                ) : null}
              </p>
              <p className="rr-hero-actions">
                <a
                  className="rr-secondary rr-download"
                  data-ui="review-download-pdf"
                  href={`/review/report/pdf?puuid=${encodeURIComponent(view.puuid)}&platform=${encodeURIComponent(view.platform)}&matchId=${encodeURIComponent(matchId)}&depth=${encodeURIComponent(view.analysisDepth)}`}
                >
                  Download as PDF
                </a>
              </p>
            </section>

            {/* ============================ VERDICT ============================ */}
            {verdict !== "" ? (
              <section aria-label="Coach verdict" className="rr-verdict-block">
                <p className="rr-verdict" data-ui="review-coach-verdict">
                  {verdict}
                </p>
                {sections !== null && sections.gameSummary !== "" ? (
                  <p className="rr-game-summary" data-ui="review-game-summary">
                    {sections.gameSummary}
                  </p>
                ) : null}
              </section>
            ) : null}

            {/* ======================== MINUTE BY MINUTE ======================= */}
            <section aria-labelledby="rr-sheet-title" className="rr-section" data-ui="review-minute-sheet">
              <h2 className="rr-section-title" id="rr-sheet-title">
                Minute by minute
              </h2>
              <p className="rr-section-sub">
                Every minute of the game reviewed from 0:00, the way a coach takes notes
                through a VOD. Timestamps come from the match timeline.
              </p>
              {model === null ? (
                <p className="rr-fallback-note" data-ui="review-sheet-fallback-note">
                  Coaching notes are unavailable for this report (
                  {view.modelSynthesisFallbackReason ?? view.modelSynthesisStatus}) — the
                  observed minute-by-minute facts below stay complete and honest.
                </p>
              ) : null}
              <ol className="rr-sheet" aria-label="Chronological minute-by-minute coaching sheet">
                {sheetRows.map((row) => {
                  if (row.kind === "quiet") {
                    return (
                      <li
                        className="rr-quiet"
                        data-ui="review-quiet-row"
                        key={`quiet-${row.startMinute}`}
                      >
                        <span className="rr-time">{row.label}</span>
                        <span className="rr-quiet-text">{row.summary}</span>
                      </li>
                    );
                  }
                  const { minute, notes } = row;
                  const isDeciding =
                    decidingStartMinute >= 0 &&
                    minute.minute >= decidingStartMinute &&
                    minute.minute <= decidingEndMinute;
                  return (
                    <li
                      className="rr-row"
                      data-deciding={String(isDeciding)}
                      data-minute={String(minute.minute)}
                      data-severity={severityRank(notes)}
                      data-ui="review-minute-row"
                      key={`minute-${minute.minute}`}
                    >
                      <span className="rr-time">{minute.label}</span>
                      <div className="rr-row-body">
                        {isDeciding && minute.minute === decidingStartMinute ? (
                          <p className="rr-deciding-tag" data-ui="review-game-deciding-tag">
                            <a href="#review-game-deciding-moment">
                              Game-deciding stretch — full breakdown below
                            </a>
                          </p>
                        ) : null}
                        {minute.facts.some((fact) => fact.basis === "vod_frame") ? (
                          <p className="rr-vod-chip" data-ui="review-vod-verified">
                            VOD-verified — this minute was watched on your replay
                          </p>
                        ) : null}
                        {notes.map((note, index) => (
                          <div
                            className="rr-note"
                            data-category={note.category}
                            data-severity={note.severity}
                            data-ui="review-minute-note"
                            key={`${minute.minute}-${index}`}
                          >
                            <p className="rr-note-head">
                              <span className="rr-dot" data-severity={note.severity} aria-hidden />
                              {note.timestamp !== "" ? (
                                <span className="rr-note-time" data-ui="review-note-timestamp">
                                  {note.timestamp}
                                </span>
                              ) : null}
                              <span className="rr-note-cat">
                                {categoryLabels[note.category] ?? note.category}
                              </span>
                            </p>
                            <p className="rr-obs">{note.observation}</p>
                            {note.whyItMatters !== "" ? (
                              <p className="rr-note-detail" data-ui="review-note-why">
                                <strong>
                                  {note.severity === "good" ? "Why it works" : "Why it matters"}
                                </strong>{" "}
                                {note.whyItMatters}
                              </p>
                            ) : null}
                            {note.betterPlay !== "" ? (
                              <p
                                className="rr-note-detail rr-note-play"
                                data-ui="review-note-better-play"
                              >
                                <strong>
                                  {note.severity === "good" ? "Keep doing" : "Do this instead"}
                                </strong>{" "}
                                {note.betterPlay}
                              </p>
                            ) : null}
                            {note.expectedOutcome !== "" ? (
                              <p
                                className="rr-note-detail rr-note-payoff"
                                data-ui="review-note-payoff"
                              >
                                <strong>The payoff</strong> {note.expectedOutcome}
                              </p>
                            ) : null}
                          </div>
                        ))}
                        {minute.facts.length > 0 ? (
                          <ul className="rr-facts" aria-label="Observed facts this minute">
                            {minute.facts.map((fact, index) => (
                              <li
                                data-basis={fact.basis}
                                data-category={fact.category}
                                data-ui="review-minute-fact"
                                key={`${minute.minute}-fact-${index}`}
                              >
                                <span className="rr-fact-time">{fact.timestamp}</span>
                                <span>
                                  {fact.text}
                                  {fact.basis === "inferred" ? (
                                    <em className="rr-sampled"> · sampled</em>
                                  ) : null}
                                  {fact.basis === "vod_frame" ? (
                                    <em className="rr-vod" data-ui="review-vod-fact-tag">
                                      {" "}
                                      · seen on replay
                                    </em>
                                  ) : null}
                                </span>
                              </li>
                            ))}
                          </ul>
                        ) : null}
                        {notes.length === 0 && minute.snapshot !== null ? (
                          <p className="rr-snapline">
                            {minute.snapshot.goldDiff !== null
                              ? `Gold ${signed(minute.snapshot.goldDiff)}g vs lane`
                              : ""}
                            {minute.snapshot.csDiff !== null
                              ? ` · CS ${signed(minute.snapshot.csDiff)}`
                              : ""}
                            {minute.snapshot.positionRegion !== null
                              ? ` · position: ${minute.snapshot.positionRegion}`
                              : ""}
                          </p>
                        ) : null}
                      </div>
                    </li>
                  );
                })}
              </ol>
            </section>

            {/* ========================== REPLAY REVIEW ======================== */}
            {sections !== null && sections.replayReview.length > 0 ? (
              <section
                aria-labelledby="rr-replay-title"
                className="rr-section"
                data-ui="review-replay-review"
              >
                <h2 className="rr-section-title" id="rr-replay-title">
                  Replay review
                </h2>
                <p className="rr-section-sub">
                  The most instructive moments the coach actually watched on your
                  replay — every one anchored to a rendered frame at that exact
                  clock.
                </p>
                <ol className="rr-replay-list" aria-label="Watched replay moments">
                  {sections.replayReview.map((moment, index) => (
                    <li
                      className="rr-card rr-replay-moment"
                      data-ui="review-replay-moment"
                      key={`${moment.timestamp}-${index}`}
                    >
                      <p className="rr-eyebrow">
                        <span className="rr-note-time" data-ui="review-replay-timestamp">
                          {moment.timestamp}
                        </span>{" "}
                        · seen on replay
                      </p>
                      <h3>{moment.title}</h3>
                      <dl className="rr-deciding-grid">
                        <div data-ui="review-replay-shows">
                          <dt>What the replay shows</dt>
                          <dd>{moment.whatTheReplayShows}</dd>
                        </div>
                        <div data-ui="review-replay-why">
                          <dt>Why it matters</dt>
                          <dd>{moment.whyItMatters}</dd>
                        </div>
                        <div data-ui="review-replay-better">
                          <dt>The better play</dt>
                          <dd>{moment.betterPlay}</dd>
                        </div>
                        <div data-ui="review-replay-payoff">
                          <dt>The payoff</dt>
                          <dd>{moment.expectedOutcome}</dd>
                        </div>
                      </dl>
                    </li>
                  ))}
                </ol>
              </section>
            ) : null}

            {/* ========================= OVERALL REVIEW ======================== */}
            <section
              aria-labelledby="rr-overall-title"
              className="rr-section"
              data-coaching-depth={report.coachingDepth}
              data-habit-pattern-key={report.habitPatternKey}
              data-rank-band={report.rankBand}
              data-role={report.role}
              data-role-taxonomy-key={report.roleTaxonomyKey}
              data-ui="review-coach-card"
              id="review-coach-card"
            >
              <h2 className="rr-section-title" id="rr-overall-title">
                The coach&apos;s summary
              </h2>
              <p className="rr-section-sub">
                Overall tips and feedback after the full watch-through.
              </p>

              <article
                className="rr-card rr-deciding"
                data-ui="review-game-deciding-moment"
                data-window-type={report.reviewWindow.windowType}
                id="review-game-deciding-moment"
              >
                <p className="rr-eyebrow">
                  Game-deciding moment · {gameClock(report.reviewWindow.startMs)}–
                  {gameClock(report.reviewWindow.endMs)}
                </p>
                <h3>
                  {sections?.gameDecidingMoment?.title ?? report.reviewWindow.selectionReason}
                </h3>
                {sections?.gameDecidingMoment !== null && sections !== null ? (
                  <dl className="rr-deciding-grid">
                    <div data-ui="review-what-happened">
                      <dt>What happened</dt>
                      <dd>{sections.gameDecidingMoment?.whatHappened}</dd>
                    </div>
                    <div data-ui="review-why-it-mattered">
                      <dt>Why it mattered</dt>
                      <dd>{sections.gameDecidingMoment?.whyItMattered}</dd>
                    </div>
                    <div data-ui="review-better-play">
                      <dt>The better play</dt>
                      <dd>{sections.gameDecidingMoment?.betterPlay}</dd>
                    </div>
                  </dl>
                ) : (
                  <p data-ui="review-window-selection-reason">
                    {report.reviewWindow.selectionReason}
                  </p>
                )}
              </article>

              {sections !== null && sections.topPriorities.length > 0 ? (
                <article className="rr-card" data-ui="review-top-priorities">
                  <p className="rr-eyebrow">Fix these first</p>
                  <ol className="rr-priorities">
                    {sections.topPriorities.map((priority, index) => (
                      <li data-ui="review-priority" key={priority.title}>
                        <span className="rr-priority-index">{index + 1}</span>
                        <div>
                          <h4>{priority.title}</h4>
                          <p>{priority.why}</p>
                          <p className="rr-drill">
                            <strong>Practice:</strong> {priority.howToPractice}
                          </p>
                        </div>
                      </li>
                    ))}
                  </ol>
                </article>
              ) : null}

              {sections !== null && sections.laningReview !== null ? (
                <article className="rr-card" data-ui="review-laning-review">
                  <p className="rr-eyebrow">Laning phase (0:00–14:00)</p>
                  <dl className="rr-deciding-grid">
                    {sections.laningReview.matchupDynamic !== "" ? (
                      <div data-ui="review-laning-matchup">
                        <dt>The matchup</dt>
                        <dd>{sections.laningReview.matchupDynamic}</dd>
                      </div>
                    ) : null}
                    {sections.laningReview.earlyGamePlan !== "" ? (
                      <div data-ui="review-laning-plan">
                        <dt>The game plan</dt>
                        <dd>{sections.laningReview.earlyGamePlan}</dd>
                      </div>
                    ) : null}
                    {sections.laningReview.howYouPlayedIt !== "" ? (
                      <div data-ui="review-laning-played">
                        <dt>How you played it</dt>
                        <dd>{sections.laningReview.howYouPlayedIt}</dd>
                      </div>
                    ) : null}
                    {sections.laningReview.biggestLaningFix !== "" ? (
                      <div data-ui="review-laning-fix">
                        <dt>The biggest fix</dt>
                        <dd>{sections.laningReview.biggestLaningFix}</dd>
                      </div>
                    ) : null}
                  </dl>
                </article>
              ) : null}

              {sections !== null && sections.midLateReview !== "" ? (
                <article className="rr-card" data-ui="review-midlate-review">
                  <p className="rr-eyebrow">Mid &amp; late game</p>
                  <p className="rr-review-prose">{sections.midLateReview}</p>
                </article>
              ) : null}

              {sections?.roleSpecificReview !== null &&
              sections !== undefined &&
              sections !== null ? (
                <article className="rr-card" data-ui="review-role-review">
                  <p className="rr-eyebrow">
                    {roleLabel(report.role)} craft — {sections.roleSpecificReview.focus}
                  </p>
                  <ul className="rr-bullets">
                    {sections.roleSpecificReview.notes.map((note) => (
                      <li key={note}>{note}</li>
                    ))}
                  </ul>
                </article>
              ) : null}

              {notebook !== null && (model === null || notebook.patterns.length > 0) ? (
                <article className="rr-card" data-ui="review-pattern-summary">
                  <p className="rr-eyebrow">What the numbers say</p>
                  <ul className="rr-bullets rr-bullets-muted">
                    {notebook.patterns.map((pattern) => (
                      <li data-pattern={pattern.key} key={pattern.key}>
                        {pattern.summary}
                      </li>
                    ))}
                  </ul>
                </article>
              ) : null}

              {sections !== null &&
              (sections.matchupGuidance !== "" || sections.buildGuidance !== "") ? (
                <div className="rr-grid2">
                  {sections.matchupGuidance !== "" ? (
                    <article
                      className="rr-card"
                      data-support-label="knowledge_based"
                      data-ui="review-matchup-guidance"
                    >
                      <p className="rr-eyebrow">
                        Matchup notes <span className="rr-tag">general guidance</span>
                      </p>
                      <p>{sections.matchupGuidance}</p>
                    </article>
                  ) : null}
                  {sections.buildGuidance !== "" ? (
                    <article
                      className="rr-card"
                      data-support-label="knowledge_based"
                      data-ui="review-build-guidance"
                    >
                      <p className="rr-eyebrow">
                        Build notes <span className="rr-tag">general guidance</span>
                      </p>
                      <p>{sections.buildGuidance}</p>
                    </article>
                  ) : null}
                </div>
              ) : null}

              {positives.length > 0 ? (
                <article className="rr-card rr-positive" data-ui="review-positive-behavior">
                  <p className="rr-eyebrow">What you did well</p>
                  <ul className="rr-bullets">
                    {positives.map((note) => (
                      <li key={note}>{note}</li>
                    ))}
                  </ul>
                </article>
              ) : null}

              {sections !== null && sections.knowledgeBasedNotes.length > 0 ? (
                <article
                  className="rr-card"
                  data-support-label="knowledge_based"
                  data-ui="review-knowledge-notes"
                >
                  <p className="rr-eyebrow">
                    Worth knowing <span className="rr-tag">general guidance</span>
                  </p>
                  <ul className="rr-bullets rr-bullets-muted">
                    {sections.knowledgeBasedNotes.map((note) => (
                      <li key={note}>{note}</li>
                    ))}
                  </ul>
                </article>
              ) : null}

              <article
                className="rr-card rr-habit"
                data-attempt-window-count={String(report.habit.attemptWindowCount)}
                data-habit-pattern-key={report.habitPatternKey}
                data-ui="review-next-game-habit"
              >
                <p className="rr-eyebrow">Your one habit for the next {report.habit.attemptWindowCount} ranked games</p>
                <p className="rr-habit-text">{report.habit.habitText}</p>
                {report.habit.cue !== null ? (
                  <p className="rr-habit-cue" data-ui="review-habit-cue">
                    Cue: {report.habit.cue}
                  </p>
                ) : null}
                <div className="rr-actions">
                  <a className="rr-primary" data-ui="review-habit-commit-cta" href="/current-habit">
                    Commit this habit
                  </a>
                  <a className="rr-secondary" data-ui="review-vod-depth-cta" href="/replay-upload">
                    Go deeper with your .rofl replay
                  </a>
                </div>
              </article>
            </section>

            {/* ============================ RECEIPTS =========================== */}
            <details className="rr-receipts" data-ui="review-receipts">
              <summary>How this review was built</summary>
              <div className="rr-receipts-body">
                <p
                  data-model-synthesis-status={view.modelSynthesisStatus}
                  data-synthesis-schema-version={model?.synthesisSchemaVersion ?? "none"}
                  data-ui="review-model-synthesis-status"
                >
                  {view.modelSynthesisStatus === "model_synthesized"
                    ? "Coaching prose was written by the synthesis model from the deterministic minute notebook and passed the honesty gates."
                    : `Model synthesis unavailable (${view.modelSynthesisFallbackReason ?? view.modelSynthesisStatus}) — deterministic facts only.`}
                </p>

                {report.contextNotes.length > 0 ? (
                  <section aria-label="Reviewed moment context notes" data-ui="review-context-notes">
                    <h3>Context notes</h3>
                    <ul>
                      {report.contextNotes.map((note) => (
                        <li
                          data-note-type={note.noteType}
                          data-support-label={note.supportLabel}
                          data-ui="review-context-note"
                          key={`${note.noteType}-${note.title}`}
                        >
                          <strong>{note.title}</strong> — {note.summary}
                        </li>
                      ))}
                    </ul>
                  </section>
                ) : null}

                <section aria-label="Known inferred unknown" data-ui="review-known-inferred-unknown">
                  <h3>Known · inferred · unknown</h3>
                  <div className="rr-kiu">
                    <div data-ui="review-known-list">
                      <h4>Known</h4>
                      {report.known.map((item) => (
                        <p key={item}>{item}</p>
                      ))}
                    </div>
                    <div data-ui="review-inferred-list">
                      <h4>Inferred</h4>
                      {report.inferred.map((item) => (
                        <p key={item}>{item}</p>
                      ))}
                    </div>
                    <div data-ui="review-unknown-list">
                      <h4>Unknown</h4>
                      {report.unknown.map((item) => (
                        <p key={item}>{item}</p>
                      ))}
                    </div>
                  </div>
                </section>

                <section aria-label="Data receipt" data-ui="review-data-receipt">
                  <h3>Data receipt</h3>
                  <p data-ui="review-evidence-used">
                    Evidence used: {report.dataReceipt.evidenceUsed.length} reviewed items.
                  </p>
                  <p data-ui="review-evidence-missing">
                    Evidence missing: {report.dataReceipt.evidenceMissing.join(", ") || "none"}.
                  </p>
                  {report.dataReceipt.limitations.map((limitation) => (
                    <p className="rr-fine" data-ui="review-receipt-limitation" key={limitation}>
                      {limitation}
                    </p>
                  ))}
                  {report.dataReceipt.visibleLimits.map((visibleLimit) => (
                    <p className="rr-fine" data-ui="review-visible-limit" key={visibleLimit}>
                      {visibleLimit}
                    </p>
                  ))}
                  {(notebook?.dataNotes ?? []).map((note) => (
                    <p className="rr-fine" data-ui="review-notebook-data-note" key={note}>
                      {note}
                    </p>
                  ))}
                </section>

                {view.match !== null ? (
                  <section aria-label="Reviewed match facts" data-ui="review-match-facts">
                    <h3>Match</h3>
                    <p>
                      {view.match.champion} · {view.match.win ? "Victory" : "Defeat"} ·{" "}
                      {queueLabel(view.match.queueId)} · {view.match.riotMatchId}
                    </p>
                  </section>
                ) : null}

                <p className="rr-fine" data-ui="review-post-game-note">
                  Post-game review only. This page coaches your next ranked game and never
                  issues instructions during an active match.
                </p>
                <p className="rr-fine" data-ui="review-unverified-preview-note">
                  Unverified preview: manual Riot ID lookup reviews the selected participant
                  only and does not create durable memory, paid match history, private coach
                  chat, or shareable profiles.
                </p>
                <RiotDisclaimer className="riot-disclaimer" />
              </div>
            </details>
          </>
        ) : null}
      </main>
    </div>
  );
}
