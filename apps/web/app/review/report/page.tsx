import { LayerZeroScope } from "@lol-coach/shared";
import { AuthPlaceholder, ReviewAction, RiotDisclaimer, SectionLabel } from "@lol-coach/ui";

import {
  buildReviewReport,
  CoachApiError,
  getCoachApiMode,
  type ReviewModelSynthesisView,
  type ReviewReportView,
  type ReviewSectionSupport,
  type ReviewTimelineFinding
} from "../coach-api";
import { isReviewPlatformRoute } from "../review-platforms";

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
  iron_bronze_silver: "Iron/Bronze/Silver",
  gold_platinum_emerald: "Gold/Platinum/Emerald",
  diamond_master: "Diamond/Master",
  grandmaster_challenger: "Grandmaster/Challenger"
};

const rankContextSourceLabels: Record<string, string> = {
  verified_riot_ranked_tier: "Verified Riot ranked tier",
  user_declared_unverified: "User-declared rank (unverified)",
  unknown: "Rank unknown — conservative depth",
  test_fixture: "Test fixture rank (sample data)"
};

const windowTypeLabels: Record<string, string> = {
  death: "Death window",
  objective_setup: "Objective setup",
  teamfight: "Teamfight",
  lane_phase: "Lane phase",
  reset: "Reset window",
  gold_swing: "Gold swing"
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

function rankBandLabel(rankBand: string): string {
  return rankBandLabels[rankBand] ?? rankBand;
}

function rankContextSourceLabel(rankContextSource: string): string {
  return rankContextSourceLabels[rankContextSource] ?? rankContextSource;
}

function windowTypeLabel(windowType: string): string {
  return windowTypeLabels[windowType] ?? windowType;
}

function gameClock(milliseconds: number): string {
  const totalSeconds = Math.max(0, Math.floor(milliseconds / 1000));
  const minutes = Math.floor(totalSeconds / 60);
  const seconds = totalSeconds % 60;
  return `${minutes}:${String(seconds).padStart(2, "0")}`;
}

function confidencePercent(confidence: number | null): string {
  return confidence === null ? "n/a" : `${Math.round(confidence * 100)}%`;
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

function modelSynthesisStatusLine(view: ReviewReportView): string {
  if (view.modelSynthesisStatus === "model_synthesized") {
    return "Model synthesis: model_synthesized — structured sections passed the quality gates.";
  }
  if (view.modelSynthesisStatus === "deterministic_only") {
    return "Deterministic timeline card — model synthesis was not requested for this report.";
  }
  const reason = view.modelSynthesisFallbackReason ?? view.modelSynthesisStatus;
  return `Model synthesis unavailable (${reason}) — showing deterministic timeline card.`;
}

function timelineFallbackLine(view: ReviewReportView): string {
  const reason = view.modelSynthesisFallbackReason ?? view.modelSynthesisStatus;
  return `Coaching notes unavailable (${reason}) — showing timeline evidence.`;
}

function sectionSupportFor(
  model: ReviewModelSynthesisView,
  sectionKey: string
): ReviewSectionSupport {
  return model.sectionSupport[sectionKey] ?? { supportLabel: "limited_data", visibleLimits: [] };
}

function SupportChip({
  supportLabel,
  dataUi
}: {
  supportLabel: string;
  dataUi: string;
}) {
  return (
    <span className="label" data-support-label={supportLabel} data-ui={dataUi}>
      {supportLabel}
    </span>
  );
}

function KnowledgeDepthSection({
  sectionKey,
  title,
  support,
  children
}: {
  sectionKey: string;
  title: string;
  support: ReviewSectionSupport;
  children: React.ReactNode;
}) {
  return (
    <section
      className="habit-detail"
      data-section-key={sectionKey}
      data-support-label={support.supportLabel}
      data-ui="review-depth-section"
    >
      <h3>{title}</h3>
      <SupportChip dataUi="review-depth-support" supportLabel={support.supportLabel} />
      {support.visibleLimits.map((visibleLimit) => (
        <p className="citation" data-ui="review-depth-visible-limit" key={visibleLimit}>
          {visibleLimit}
        </p>
      ))}
      {children}
    </section>
  );
}

export default async function ReviewReportPage({ searchParams }: ReviewReportPageProps) {
  const params = await searchParams;
  const puuid = firstSearchParam(params?.puuid);
  const platformParam = firstSearchParam(params?.platform).toLowerCase();
  const matchId = firstSearchParam(params?.matchId);
  const platform = isReviewPlatformRoute(platformParam) ? platformParam : null;

  let view: ReviewReportView | null = null;
  let loadError: ReportLoadError | null = null;

  if (puuid === "" || platform === null || matchId === "") {
    loadError = {
      code: "missing_review_parameters",
      message:
        "This report link is missing puuid, platform, or matchId. Start again from the review lookup.",
      retryAfterSeconds: null
    };
  } else {
    try {
      view = await buildReviewReport({ puuid, platform, matchId });
    } catch (error) {
      loadError =
        error instanceof CoachApiError
          ? { code: error.code, message: error.message, retryAfterSeconds: error.retryAfterSeconds }
          : {
              code: "review_report_failed",
              message: "The coaching backend could not build this report.",
              retryAfterSeconds: null
            };
    }
  }

  const apiMode = view?.mode ?? getCoachApiMode();
  const report = view?.report ?? null;
  const model = report?.modelSynthesis ?? null;
  const timelineFindingsByEntryId = new Map<string, ReviewTimelineFinding>(
    (model?.sections.timelineFindings ?? []).map((finding) => [finding.entryId, finding])
  );
  const timelineFindingsSupport =
    model !== null ? sectionSupportFor(model, "timeline_findings") : null;

  return (
    <div className="shell">
      <header className="topbar">
        <a className="brand brand-link" href="/" aria-label="AI League of Legends Coach home">
          <strong>AI LoL Coach</strong>
          <span>Review report</span>
        </a>
        <div className="nav-note">
          {LayerZeroScope.PostGameOnly} · mistake timeline · one habit
        </div>
        <AuthPlaceholder className="auth-pill" />
      </header>

      <main
        aria-label="Review report page"
        className="main current-habit-main"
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
          <section
            aria-label="Fixture mode banner"
            className="support-strip"
            data-ui="fixture-mode-banner"
          >
            <span className="label">Fixture mode — sample data</span>
            <span>
              This report is a deterministic sample, not a live Riot import or
              model synthesis run.
            </span>
          </section>
        ) : null}

        {loadError !== null ? (
          <section
            aria-labelledby="review-report-error-title"
            className="habit-panel"
            data-error-code={loadError.code}
            data-ui="review-report-error"
          >
            <SectionLabel className="eyebrow">Report unavailable</SectionLabel>
            <h1 id="review-report-error-title">This report could not be built</h1>
            <p>{loadError.message}</p>
            {loadError.retryAfterSeconds !== null ? (
              <p data-ui="review-report-retry-after">
                Retry in about {loadError.retryAfterSeconds} seconds.
              </p>
            ) : null}
            <a className="secondary-action" href="/review">
              Back to review lookup
            </a>
            <RiotDisclaimer className="riot-disclaimer" />
          </section>
        ) : null}

        {view !== null && !view.coachCardPublished ? (
          <section
            aria-labelledby="review-blocked-title"
            className="habit-panel"
            data-report-status={view.status}
            data-ui="review-report-blocked"
          >
            <SectionLabel className="eyebrow">Coach Card blocked</SectionLabel>
            <h1 id="review-blocked-title">No Coach Card was published for this match</h1>
            <p>
              The quality gates below blocked publication. No card is shown when
              the evidence cannot support an honest one.
            </p>
            <ul className="privacy-list" aria-label="Blocking quality checks">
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
              <p data-ui="review-retry-actions">
                Next options: {view.retryActions.join(", ")}.
              </p>
            ) : null}
            <a className="secondary-action" href="/review">
              Pick a different match
            </a>
            <p className="citation" data-ui="review-post-game-note">
              Post-game review only. This page coaches your next ranked game and
              never issues instructions during an active match.
            </p>
            <RiotDisclaimer className="riot-disclaimer" />
          </section>
        ) : null}

        {view !== null && view.coachCardPublished && report !== null ? (
          <>
            <section
              aria-label="Report header"
              className="coach-card"
              data-rank-band={report.rankBand}
              data-rank-context-source={report.rankContextSource}
              data-role={report.role}
              data-ui="review-report-header"
            >
              <div className="report-heading" data-ui="review-report-heading">
                <div>
                  <SectionLabel className="eyebrow">Post-game review</SectionLabel>
                  <h1 id="review-report-title">
                    {view.match !== null
                      ? `${view.match.champion} · ${roleLabel(report.role)}`
                      : roleLabel(report.role)}
                  </h1>
                  <div aria-label="Role and rank context" data-ui="review-role-rank-badges">
                    <span className="label" data-role={report.role} data-ui="review-role-badge">
                      {roleLabel(report.role)}
                    </span>
                    <span
                      className="label"
                      data-rank-band={report.rankBand}
                      data-rank-tier={report.rankTier ?? "unknown"}
                      data-ui="review-rank-badge"
                    >
                      {rankBandLabel(report.rankBand)}
                      {report.rankTier !== null ? ` · ${report.rankTier}` : ""}
                    </span>
                    <span
                      className="label"
                      data-rank-context-source={report.rankContextSource}
                      data-ui="review-rank-context-badge"
                    >
                      {rankContextSourceLabel(report.rankContextSource)}
                    </span>
                  </div>
                </div>
                <span className="timestamp">
                  {view.match !== null ? `${view.match.win ? "Victory" : "Defeat"} · ` : ""}
                  {gameClock(report.reviewWindow.startMs)}-{gameClock(report.reviewWindow.endMs)}
                </span>
              </div>
            </section>

            <section
              aria-labelledby="mistake-timeline-title"
              className="coach-card"
              data-entry-count={String(report.mistakeTimeline.length)}
              data-ui="review-mistake-timeline"
            >
              <SectionLabel className="eyebrow">Mistake timeline</SectionLabel>
              <h2 id="mistake-timeline-title">
                Detected decision windows, game start to game end
              </h2>
              {model === null ? (
                <p className="citation" data-ui="review-timeline-fallback-note">
                  {timelineFallbackLine(view)}
                </p>
              ) : null}
              <ol
                aria-label="Chronological mistake timeline"
                className="candidate-window-list"
                data-ui="review-timeline-list"
              >
                {report.mistakeTimeline.map((entry) => {
                  const finding = timelineFindingsByEntryId.get(entry.entryId) ?? null;
                  const coachingText =
                    finding !== null ? finding.coachingNote : entry.evidenceSummary;
                  const entrySupportLabel =
                    finding !== null && timelineFindingsSupport !== null
                      ? timelineFindingsSupport.supportLabel
                      : entry.supportLabel;
                  return (
                    <li
                      className="candidate-window-option"
                      data-entry-id={entry.entryId}
                      data-selected={String(entry.selectedReviewedMoment)}
                      data-start-ms={String(entry.startMs)}
                      data-support-label={entrySupportLabel}
                      data-timeline-entry="true"
                      data-ui="review-timeline-entry"
                      data-window-type={entry.windowType}
                      key={entry.entryId}
                    >
                      <span className="timestamp" data-ui="review-timeline-timestamp">
                        {entry.timestamp}
                      </span>
                      <span>
                        <strong>
                          {windowTypeLabel(entry.windowType)}
                          {finding !== null ? ` — ${finding.title}` : ""}
                        </strong>
                        <small data-ui="review-timeline-coaching-text">{coachingText}</small>
                        <SupportChip
                          dataUi="review-timeline-support-chip"
                          supportLabel={entrySupportLabel}
                        />
                        {entry.selectedReviewedMoment ? (
                          <a
                            className="evidence-affordance"
                            data-ui="review-game-deciding-tag"
                            href="#review-game-deciding-moment"
                          >
                            Game-deciding moment — read the Coach Card below
                          </a>
                        ) : null}
                      </span>
                    </li>
                  );
                })}
              </ol>
            </section>

            {report.contextNotes.length > 0 ? (
              <section
                aria-label="Reviewed moment context notes"
                className="habit-panel"
                data-ui="review-context-notes"
              >
                <SectionLabel className="eyebrow">Context</SectionLabel>
                <h2>Context notes for this reviewed moment</h2>
                <ul className="privacy-list">
                  {report.contextNotes.map((note) => (
                    <li
                      data-note-type={note.noteType}
                      data-support-label={note.supportLabel}
                      data-ui="review-context-note"
                      key={`${note.noteType}-${note.title}`}
                    >
                      <strong>{note.title}</strong>
                      <span>{note.summary}</span>
                      <SupportChip dataUi="review-support-chip" supportLabel={note.supportLabel} />
                      {note.unknown.map((item) => (
                        <span className="citation" key={item}>
                          {item}
                        </span>
                      ))}
                    </li>
                  ))}
                </ul>
              </section>
            ) : null}

            {model !== null ? (
              <details className="match-detail-drawer" data-ui="review-depth">
                <summary>Knowledge depth: general role/rank guidance</summary>
                <p className="citation">
                  Each depth section carries its own support label. Knowledge
                  sections are general role/rank guidance, not observed match
                  facts.
                </p>
                <div className="habit-detail-grid" aria-label="Knowledge depth sections">
                  <KnowledgeDepthSection
                    sectionKey="matchup_guidance"
                    support={sectionSupportFor(model, "matchup_guidance")}
                    title="Matchup guidance"
                  >
                    <p>{model.sections.matchupGuidance}</p>
                  </KnowledgeDepthSection>
                  <KnowledgeDepthSection
                    sectionKey="build_guidance"
                    support={sectionSupportFor(model, "build_guidance")}
                    title="Build guidance"
                  >
                    <p>{model.sections.buildGuidance}</p>
                  </KnowledgeDepthSection>
                  <KnowledgeDepthSection
                    sectionKey="phase_guidance"
                    support={sectionSupportFor(model, "phase_guidance")}
                    title="Phase guidance"
                  >
                    <p>Early game: {model.sections.earlyGame}</p>
                    <p>Mid game: {model.sections.midGame}</p>
                    <p>Late game: {model.sections.lateGame}</p>
                  </KnowledgeDepthSection>
                  <KnowledgeDepthSection
                    sectionKey="knowledge_based_notes"
                    support={sectionSupportFor(model, "knowledge_based_notes")}
                    title="Knowledge-based notes"
                  >
                    {model.sections.knowledgeBasedNotes.map((note) => (
                      <p key={note}>{note}</p>
                    ))}
                  </KnowledgeDepthSection>
                </div>
              </details>
            ) : (
              <section className="report-improvement" data-ui="review-depth-unavailable">
                <h2>Knowledge depth</h2>
                <p>
                  Knowledge depth sections come from model synthesis and are
                  unavailable for this card. The timeline evidence above stays
                  complete and honest.
                </p>
              </section>
            )}

            <article
              aria-label="Coach Card"
              className="coach-card primary-report-card"
              data-coaching-depth={report.coachingDepth}
              data-habit-pattern-key={report.habitPatternKey}
              data-rank-band={report.rankBand}
              data-rank-context-source={report.rankContextSource}
              data-role={report.role}
              data-role-taxonomy-key={report.roleTaxonomyKey}
              data-ui="review-coach-card"
              id="review-coach-card"
            >
              <div>
                <SectionLabel className="eyebrow">Coach Card</SectionLabel>
                <h2 id="review-coach-card-title">Closing summary</h2>
              </div>

              <section
                aria-labelledby="review-game-deciding-title"
                className="report-improvement"
                data-ui="review-game-deciding-moment"
                data-window-type={report.reviewWindow.windowType}
                id="review-game-deciding-moment"
              >
                <SectionLabel className="eyebrow">Game-deciding moment</SectionLabel>
                <h3 id="review-game-deciding-title">
                  {windowTypeLabel(report.reviewWindow.windowType)} ·{" "}
                  {gameClock(report.reviewWindow.startMs)}-{gameClock(report.reviewWindow.endMs)}
                </h3>
                <p data-ui="review-window-selection-reason">
                  {report.reviewWindow.selectionReason}
                </p>
                <p aria-label="Coach verdict" className="verdict" data-ui="review-coach-verdict">
                  {report.coachVerdict}
                </p>
                {model !== null ? (
                  <>
                    <section
                      aria-label="What happened"
                      data-support-label={sectionSupportFor(model, "what_happened").supportLabel}
                      data-ui="review-what-happened"
                    >
                      <h4>What happened</h4>
                      <p>{model.sections.whatHappened}</p>
                      <SupportChip
                        dataUi="review-support-chip"
                        supportLabel={sectionSupportFor(model, "what_happened").supportLabel}
                      />
                    </section>
                    <section
                      aria-label="Why it mattered"
                      data-support-label={sectionSupportFor(model, "why_it_mattered").supportLabel}
                      data-ui="review-why-it-mattered"
                    >
                      <h4>Why it mattered</h4>
                      <p>{model.sections.macroReasoning}</p>
                      <p>{model.sections.microReasoning}</p>
                      <SupportChip
                        dataUi="review-support-chip"
                        supportLabel={sectionSupportFor(model, "why_it_mattered").supportLabel}
                      />
                    </section>
                    <section
                      aria-label="Better play"
                      data-support-label={sectionSupportFor(model, "better_play").supportLabel}
                      data-ui="review-better-play"
                    >
                      <h4>Better play</h4>
                      <p>{model.sections.betterPlay}</p>
                      <SupportChip
                        dataUi="review-support-chip"
                        supportLabel={sectionSupportFor(model, "better_play").supportLabel}
                      />
                    </section>
                  </>
                ) : null}
              </section>

              <section
                aria-label="Evidence-backed positive behavior"
                className="report-positive"
                data-ui="review-positive-behavior"
              >
                <h3>Positive behavior</h3>
                <p className="positive">
                  {report.positiveBehavior.text ??
                    "No evidence-backed positive behavior cleared the quality gates for this match."}
                </p>
              </section>

              <div
                aria-label="General improvement habit"
                className="habit-callout"
                data-attempt-window-count={String(report.habit.attemptWindowCount)}
                data-habit-pattern-key={report.habitPatternKey}
                data-ui="review-next-game-habit"
              >
                <SectionLabel className="eyebrow">General improvement habit</SectionLabel>
                <ReviewAction className="habit-text">{report.habit.habitText}</ReviewAction>
                {report.habit.cue !== null ? (
                  <p data-ui="review-habit-cue">Cue: {report.habit.cue}</p>
                ) : null}
                <p className="citation" data-ui="review-habit-window">
                  Practice this as a general {roleLabel(report.habit.role)} pattern across
                  your next {report.habit.attemptWindowCount} ranked games.
                </p>
                <a className="habit-cta" data-ui="review-habit-commit-cta" href="/current-habit">
                  Commit this habit
                </a>
              </div>

              <div className="support-strip" data-ui="review-support-strip">
                <span
                  className="label"
                  data-support-label={report.primaryImprovement.supportLabel}
                  data-ui="review-improvement-support-chip"
                >
                  Improvement: {report.primaryImprovement.supportLabel} · confidence{" "}
                  {confidencePercent(report.primaryImprovement.confidence)} ·{" "}
                  {report.primaryImprovement.evidenceRefIds.length} evidence refs
                </span>
                <span
                  className="label"
                  data-support-label={report.positiveBehavior.supportLabel}
                  data-ui="review-positive-support-chip"
                >
                  Positive: {report.positiveBehavior.supportLabel} · confidence{" "}
                  {confidencePercent(report.positiveBehavior.confidence)} ·{" "}
                  {report.positiveBehavior.evidenceRefIds.length} evidence refs
                </span>
                {report.primaryImprovement.text !== null ? (
                  <span data-ui="review-primary-improvement-text">
                    Primary improvement: {report.primaryImprovement.text}
                  </span>
                ) : null}
              </div>

              <section
                aria-label="Known inferred unknown"
                className="report-improvement"
                data-ui="review-known-inferred-unknown"
              >
                <h3>Known · inferred · unknown</h3>
                <div className="habit-detail-grid" aria-label="Claim limit lists">
                  <section className="habit-detail" data-ui="review-known-list">
                    <h3>Known</h3>
                    {report.known.map((item) => (
                      <p key={item}>{item}</p>
                    ))}
                  </section>
                  <section className="habit-detail" data-ui="review-inferred-list">
                    <h3>Inferred</h3>
                    {report.inferred.map((item) => (
                      <p key={item}>{item}</p>
                    ))}
                  </section>
                  <section className="habit-detail" data-ui="review-unknown-list">
                    <h3>Unknown</h3>
                    {report.unknown.map((item) => (
                      <p key={item}>{item}</p>
                    ))}
                  </section>
                </div>
              </section>

              <section
                aria-label="Data receipt"
                className="report-improvement"
                data-rank-context-source={report.dataReceipt.rankContextSource}
                data-ui="review-data-receipt"
              >
                <h3>Data receipt</h3>
                <p data-ui="review-evidence-used">
                  Evidence used: {report.dataReceipt.evidenceUsed.length} reviewed items
                  {report.dataReceipt.evidenceUsed.length > 0
                    ? ` (${report.dataReceipt.evidenceUsed.join(", ")})`
                    : ""}
                  .
                </p>
                <p data-ui="review-evidence-missing">
                  Evidence missing: {report.dataReceipt.evidenceMissing.join(", ") || "none"}.
                </p>
                {report.dataReceipt.limitations.map((limitation) => (
                  <p className="citation" data-ui="review-receipt-limitation" key={limitation}>
                    {limitation}
                  </p>
                ))}
                {report.dataReceipt.visibleLimits.map((visibleLimit) => (
                  <p className="citation" data-ui="review-visible-limit" key={visibleLimit}>
                    {visibleLimit}
                  </p>
                ))}
                {view.match !== null ? (
                  <dl
                    aria-label="Reviewed match facts"
                    className="upload-summary"
                    data-ui="review-match-facts"
                  >
                    <div>
                      <dt>Champion</dt>
                      <dd>{view.match.champion}</dd>
                    </div>
                    <div>
                      <dt>Result</dt>
                      <dd>{view.match.win ? "Victory" : "Defeat"}</dd>
                    </div>
                    <div>
                      <dt>Queue</dt>
                      <dd>{queueLabel(view.match.queueId)}</dd>
                    </div>
                    <div>
                      <dt>Match</dt>
                      <dd>{view.match.riotMatchId}</dd>
                    </div>
                  </dl>
                ) : null}
              </section>

              <p
                className="citation"
                data-model-synthesis-status={view.modelSynthesisStatus}
                data-synthesis-schema-version={model?.synthesisSchemaVersion ?? "none"}
                data-ui="review-model-synthesis-status"
              >
                {modelSynthesisStatusLine(view)}
              </p>

              <div className="action-row">
                <a
                  className="secondary-action"
                  data-ui="review-vod-depth-cta"
                  href="/replay-upload"
                >
                  Deepen this window with your .rofl replay
                </a>
                <a
                  className="secondary-action"
                  data-ui="review-habit-commit-link"
                  href="/current-habit"
                >
                  Commit this habit
                </a>
              </div>
              <p className="citation" data-ui="review-post-game-note">
                Post-game review only. This card coaches your next ranked game
                and never issues instructions during an active match.
              </p>
              <p className="citation" data-ui="review-unverified-preview-note">
                Unverified preview: manual Riot ID lookup reviews the selected
                participant only and does not create durable memory, paid match
                history, private coach chat, or shareable profiles.
              </p>
              <RiotDisclaimer className="riot-disclaimer" />
            </article>
          </>
        ) : null}
      </main>
    </div>
  );
}
