import { LayerZeroScope } from "@lol-coach/shared";
import { AuthPlaceholder, ReviewAction, SectionLabel } from "@lol-coach/ui";

const currentHabit = {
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
  reinforcedLastMatch: "The next reviewed match improved the reset timing but still needs VOD for setup pathing."
};

const habitAttempts = [
  {
    attempt: 1,
    status: "succeeded",
    match: "Ranked ADC match 1",
    detail: "Reset matched support before dragon setup."
  },
  {
    attempt: 2,
    status: "repeated",
    match: "Ranked ADC match 2",
    detail: "Stayed for one extra wave before objective setup."
  },
  {
    attempt: 3,
    status: "needs_vod",
    match: "Ranked ADC match 3",
    detail: "Timeline suggests the cue appeared; selected-window VOD is needed to judge execution."
  }
] as const;

const patternMemory = {
  activeFocus: "Reset timing before objective setup",
  improvingPattern: "Earlier support-sync recall in one of the next three games",
  recurringStrength: "Protected slow-push setup before leaving lane",
  trend: "one succeeded, one repeated, one needs VOD"
} as const;

const provisionalReviewUnit = {
  state: "private_beta_placeholder",
  requiredUnits: 1,
  futureCreditMapping: "one_review_unit_can_map_to_one_future_selected_window_vod_credit"
} as const;

export default function CurrentHabitPage() {
  return (
    <div className="shell">
      <header className="topbar">
        <a className="brand brand-link" href="/" aria-label="AI League of Legends Coach home">
          <strong>AI LoL Coach</strong>
          <span>Current Habit</span>
        </a>
        <div className="nav-note">
          {LayerZeroScope.PostGameOnly} · report-embedded habit · ADC first
        </div>
        <AuthPlaceholder className="auth-pill" />
      </header>

      <main
        aria-label="Current Habit page"
        className="main current-habit-main"
        data-attempt-window-count={String(habitAttempts.length)}
        data-pattern-memory={currentHabit.patternMemory}
        data-primary-post-review-destination="current_habit"
        data-provisional-review-units={String(provisionalReviewUnit.requiredUnits)}
        data-review-unit-state={provisionalReviewUnit.state}
        data-ui="current-habit-page"
      >
        <section
          className="current-habit-hero"
          data-post-review-destination="primary"
          data-ui="current-habit-answer"
        >
          <SectionLabel className="eyebrow">Current Habit</SectionLabel>
          <h1>Reset with support before dragon fights</h1>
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
          data-last-reviewed-moment={currentHabit.reviewedMoment}
          data-persistent-attempts={currentHabit.persistentAttempts}
          data-ui="current-habit-shell"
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
        </section>

        <section
          aria-labelledby="attempts-title"
          className="habit-panel"
          data-attempt-statuses={habitAttempts.map((attempt) => attempt.status).join(",")}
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
