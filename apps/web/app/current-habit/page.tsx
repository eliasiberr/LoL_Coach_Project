import { LayerZeroScope } from "@lol-coach/shared";
import { AuthPlaceholder, ReviewAction, SectionLabel } from "@lol-coach/ui";

const currentHabit = {
  id: "report-habit-dragon-reset-sync",
  source: "report_embedded_primary_habit",
  persistentAttempts: "not_started",
  text: "For the next 3 ranked games, before contesting dragon, ask: did support reset with me?",
  cue: "Dragon is spawning and bot wave is already secured.",
  action: "Recall with support before walking back to the objective.",
  successMetric: "Enter the next dragon fight on the same reset timer as support.",
  why: "The reviewed moment showed the lane lead turning into a dragon setup loss after one extra wave.",
  reviewedMoment: "Bot lane tempo break at 18:42",
  positive: "You protected the slow push before leaving lane."
};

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
        data-pattern-memory="not_started"
        data-ui="current-habit-page"
      >
        <section className="current-habit-hero" data-ui="current-habit-answer">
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
          data-habit-continuity="report_embedded_only_until_layer_4"
          data-habit-id={currentHabit.id}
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
          aria-labelledby="last-review-title"
          className="coach-card"
          data-ui="last-reviewed-coach-card"
        >
          <SectionLabel className="eyebrow">Last reviewed Coach Card</SectionLabel>
          <h2 id="last-review-title">{currentHabit.reviewedMoment}</h2>
          <p>{currentHabit.why}</p>
          <p className="positive">{currentHabit.positive}</p>
        </section>
      </main>
    </div>
  );
}
