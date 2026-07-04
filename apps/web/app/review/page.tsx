import { LayerZeroScope } from "@lol-coach/shared";
import { AuthPlaceholder, ReviewAction, RiotDisclaimer, SectionLabel } from "@lol-coach/ui";

import { getCoachApiMode } from "./coach-api";
import { LookupForm } from "./lookup-form";

export default function ReviewPage() {
  const apiMode = getCoachApiMode();

  return (
    <div className="shell">
      <header className="topbar">
        <a className="brand brand-link" href="/" aria-label="AI League of Legends Coach home">
          <strong>AI LoL Coach</strong>
          <span>Start a review</span>
        </a>
        <div className="nav-note">
          {LayerZeroScope.PostGameOnly} · manual lookup preview · all roles
        </div>
        <AuthPlaceholder className="auth-pill" />
      </header>

      <main
        aria-label="Start a review page"
        className="main current-habit-main"
        data-api-mode={apiMode}
        data-ui="review-lookup-page"
      >
        {apiMode === "fixture" ? (
          <section
            aria-label="Fixture mode banner"
            className="support-strip"
            data-ui="fixture-mode-banner"
          >
            <span className="label">Fixture mode — sample data</span>
            <span>
              This lookup returns deterministic sample matches instead of a Riot
              import so the flow can be exercised offline.
            </span>
          </section>
        ) : null}

        <section className="current-habit-hero" data-ui="review-lookup-intro">
          <SectionLabel className="eyebrow">Unverified preview</SectionLabel>
          <h1>Manual Riot ID lookup preview</h1>
          <p>
            Enter a Riot ID to list your last twenty ranked matches — Solo/Duo
            and Flex, each labeled, like the Riot client — and build one
            post-game Coach Card for the selected participant in any of the
            five roles.
          </p>
          <p className="citation" data-ui="review-preview-limits">
            Manual lookup does not create durable memory, paid match history,
            private coach chat, or shareable profiles. It does not verify
            account ownership; it only previews the selected participant after
            a match is complete.
          </p>
        </section>

        <section
          aria-labelledby="review-lookup-form-title"
          className="habit-panel"
          data-ui="review-lookup-panel"
        >
          <div>
            <SectionLabel className="eyebrow">Riot ID</SectionLabel>
            <h2 id="review-lookup-form-title">Find recent ranked matches</h2>
          </div>
          <LookupForm />
        </section>

        <section
          aria-labelledby="review-scope-title"
          className="privacy-panel"
          data-ui="review-scope-panel"
        >
          <div>
            <SectionLabel className="eyebrow">Scope</SectionLabel>
            <h2 id="review-scope-title">Post-game only</h2>
          </div>
          <ReviewAction className="habit-text">
            Reviews start after a match is complete. Nothing here watches or
            coaches an active game.
          </ReviewAction>
          <p className="citation">
            The picker keeps one reviewed moment per match: import a completed
            ranked game, pick it below the form, and leave with one Coach Card
            and one next-game habit.
          </p>
          <RiotDisclaimer className="riot-disclaimer" />
        </section>
      </main>
    </div>
  );
}
