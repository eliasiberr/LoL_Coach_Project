import { LayerZeroScope } from "@lol-coach/shared";
import { AuthPlaceholder, ReviewAction, SectionLabel } from "@lol-coach/ui";

import { getCurrentHabitPageState } from "./state";

type CurrentHabitPageProps = {
  searchParams?: Promise<Record<string, string | string[] | undefined>>;
};

export default async function CurrentHabitPage({ searchParams }: CurrentHabitPageProps) {
  const params = await searchParams;
  const attemptStatuses = params?.attempt_statuses;
  const {
    currentHabit,
    habitAttempts,
    patternMemory,
    provisionalReviewUnit,
    roleCoverageExamples,
    rankCalibrationStates,
    canonicalAttemptStatuses,
    schemaVersion,
    source
  } = getCurrentHabitPageState(
    attemptStatuses === undefined ? undefined : { attemptStatuses }
  );

  return (
    <div className="shell">
      <header className="topbar">
        <a className="brand brand-link" href="/" aria-label="AI League of Legends Coach home">
          <strong>AI LoL Coach</strong>
          <span>Current Habit</span>
        </a>
        <div className="nav-note">
          {LayerZeroScope.PostGameOnly} · report-embedded habit · all roles
        </div>
        <AuthPlaceholder className="auth-pill" />
      </header>

      <main
        aria-label="Current Habit page"
        className="main current-habit-main"
        data-attempt-window-count={String(habitAttempts.length)}
        data-canonical-attempt-statuses={canonicalAttemptStatuses.join(",")}
        data-coaching-depth={currentHabit.coachingDepth}
        data-pattern-memory={currentHabit.patternMemory}
        data-primary-post-review-destination="current_habit"
        data-provisional-review-units={String(provisionalReviewUnit.requiredUnits)}
        data-rank-band={currentHabit.rankBand}
        data-rank-context-source={currentHabit.rankContextSource}
        data-review-unit-state={provisionalReviewUnit.state}
        data-role={currentHabit.role}
        data-role-taxonomy-key={currentHabit.roleTaxonomyKey}
        data-state-schema-version={schemaVersion}
        data-state-source={source}
        data-ui="current-habit-page"
        data-vod-source-boundary={currentHabit.sourceBoundary}
      >
        <section
          className="current-habit-hero"
          data-post-review-destination="primary"
          data-ui="current-habit-answer"
        >
          <SectionLabel className="eyebrow">Current Habit</SectionLabel>
          <h1>Set first support vision before objective setup</h1>
          <ReviewAction className="habit-text">{currentHabit.text}</ReviewAction>
          <a className="secondary-action" data-ui="return-to-coach-card" href="/">
            Back to Coach Card
          </a>
        </section>

        <section
          aria-labelledby="current-habit-title"
          className="habit-panel current-habit-panel"
          data-evidence-count={String(currentHabit.evidenceCount)}
          data-habit-continuity={currentHabit.continuity}
          data-habit-id={currentHabit.id}
          data-habit-pattern-key={currentHabit.patternKey}
          data-habit-status={currentHabit.persistenceState}
          data-habit-source={currentHabit.source}
          data-coaching-depth={currentHabit.coachingDepth}
          data-last-reviewed-moment={currentHabit.reviewedMoment}
          data-persistent-attempts={currentHabit.persistentAttempts}
          data-rank-band={currentHabit.rankBand}
          data-rank-context-source={currentHabit.rankContextSource}
          data-role={currentHabit.role}
          data-role-taxonomy-key={currentHabit.roleTaxonomyKey}
          data-ui="current-habit-shell"
          data-vod-source-boundary={currentHabit.sourceBoundary}
          id="current-habit"
        >
          <div>
            <SectionLabel className="eyebrow">Focus</SectionLabel>
            <h2 id="current-habit-title">What to work on next</h2>
          </div>
          <ReviewAction className="habit-text">{currentHabit.text}</ReviewAction>
          <p>{currentHabit.why}</p>

          <div className="habit-detail-grid" aria-label="Cue action and success metric">
            <section className="habit-detail" data-ui="habit-cue">
              <h3>Cue</h3>
              <p>{currentHabit.cue}</p>
            </section>
            <section className="habit-detail" data-ui="habit-action">
              <h3>Action</h3>
              <p>{currentHabit.action}</p>
            </section>
            <section className="habit-detail" data-ui="habit-success-metric">
              <h3>Success metric</h3>
              <p>{currentHabit.successMetric}</p>
            </section>
          </div>

          <section
            aria-labelledby="habit-role-rank-title"
            className="habit-detail"
            data-coaching-depth={currentHabit.coachingDepth}
            data-placement-state="below_primary_current_habit"
            data-rank-band={currentHabit.rankBand}
            data-rank-context-source={currentHabit.rankContextSource}
            data-role={currentHabit.role}
            data-role-taxonomy-key={currentHabit.roleTaxonomyKey}
            data-ui="current-habit-role-rank-depth"
            data-vod-source-boundary={currentHabit.sourceBoundary}
          >
            <h3 id="habit-role-rank-title">
              {currentHabit.roleLabel} · {currentHabit.rankBandLabel}
            </h3>
            <p>
              {currentHabit.coachingDepthLabel} from {currentHabit.rankContextSourceLabel}.
              Replay-world VOD can support world-state timing here, not player camera
              or screen attention.
            </p>
          </section>
        </section>

        <section
          aria-labelledby="attempts-title"
          className="habit-panel"
          data-attempt-statuses={habitAttempts.map((attempt) => attempt.status).join(",")}
          data-canonical-attempt-statuses={canonicalAttemptStatuses.join(",")}
          data-state-source={source}
          data-ui="habit-attempt-ledger"
        >
          <div>
            <SectionLabel className="eyebrow">Next three ranked games</SectionLabel>
            <h2 id="attempts-title">Habit attempts</h2>
          </div>
          <div className="habit-detail-grid" aria-label="Habit attempts across the next three games">
            {habitAttempts.map((attempt) => (
              <section
                className="habit-detail"
                data-attempt-number={String(attempt.attempt)}
                data-attempt-status={attempt.status}
                data-beta-event-source="habit_attempts"
                data-beta-metric-key={`habit_attempt_${attempt.status}`}
                data-ui="habit-attempt"
                key={attempt.attempt}
              >
                <h3>Attempt {attempt.attempt}</h3>
                <p>{attempt.match}</p>
                <p>{attempt.detail}</p>
              </section>
            ))}
          </div>
        </section>

        <section
          aria-labelledby="last-review-title"
          className="coach-card"
          data-ui="last-reviewed-coach-card"
        >
          <SectionLabel className="eyebrow">Last reviewed Coach Card</SectionLabel>
          <h2 id="last-review-title">{currentHabit.reviewedMoment}</h2>
          <p>{currentHabit.coachVerdict}</p>
          <p>{currentHabit.reinforcedLastMatch}</p>
          <p className="positive">{currentHabit.positive}</p>
        </section>

        <section
          aria-labelledby="pattern-memory-title"
          className="habit-panel"
          data-broader-dashboard="absent"
          data-ui="pattern-memory-card"
        >
          <SectionLabel className="eyebrow">Pattern memory</SectionLabel>
          <h2 id="pattern-memory-title">Thin beta memory</h2>
          <div className="habit-detail-grid" aria-label="Habit memory summary">
            <section className="habit-detail" data-ui="active-focus-pattern">
              <h3>Active focus</h3>
              <p>{patternMemory.activeFocus}</p>
            </section>
            <section className="habit-detail" data-ui="improving-pattern">
              <h3>Improving pattern</h3>
              <p>{patternMemory.improvingPattern}</p>
            </section>
            <section className="habit-detail" data-ui="recurring-strength">
              <h3>Recurring strength</h3>
              <p>{patternMemory.recurringStrength}</p>
            </section>
          </div>
          <p>{patternMemory.trend}</p>
        </section>

        <section
          aria-labelledby="role-rank-coverage-title"
          className="habit-panel"
          data-rank-calibration-states={rankCalibrationStates
            .map((state) => `${state.label}:${state.rankContextSource}:${state.rankBand}`)
            .join(",")}
          data-role-coverage={roleCoverageExamples.map((example) => example.role).join(",")}
          data-ui="current-habit-role-rank-coverage"
        >
          <SectionLabel className="eyebrow">Role/rank calibration</SectionLabel>
          <h2 id="role-rank-coverage-title">Fixture coverage</h2>
          <div className="habit-detail-grid" aria-label="Role coverage examples">
            {roleCoverageExamples.map((example) => (
              <section
                className="habit-detail"
                data-habit-pattern-key={example.habitPatternKey}
                data-role={example.role}
                data-role-taxonomy-key={example.taxonomyKey}
                data-ui="current-habit-role-coverage-example"
                key={example.role}
              >
                <h3>{example.label}</h3>
                <p>{example.taxonomyKey}</p>
              </section>
            ))}
          </div>
          <div className="habit-detail-grid" aria-label="Rank calibration states">
            {rankCalibrationStates.map((state) => (
              <section
                className="habit-detail"
                data-coaching-depth={state.coachingDepth}
                data-rank-band={state.rankBand}
                data-rank-context-source={state.rankContextSource}
                data-ui="current-habit-rank-calibration-state"
                key={`${state.label}-${state.rankContextSource}`}
              >
                <h3>{state.label}</h3>
                <p>{state.coachingDepth}</p>
              </section>
            ))}
          </div>
        </section>

        <section
          aria-labelledby="review-unit-title"
          className="habit-panel"
          data-future-credit-mapping={provisionalReviewUnit.futureCreditMapping}
          data-provisional-review-units={String(provisionalReviewUnit.requiredUnits)}
          data-review-unit-consumption="not_charged_or_consumed"
          data-review-unit-state={provisionalReviewUnit.state}
          data-ui="provisional-review-unit-message"
        >
          <SectionLabel className="eyebrow">Private beta</SectionLabel>
          <h2 id="review-unit-title">Review unit placeholder</h2>
          <p>
            One provisional review unit is tracked for future selected-window VOD review.
            It is not charged or consumed by this timeline Coach Card.
          </p>
        </section>
      </main>
    </div>
  );
}
