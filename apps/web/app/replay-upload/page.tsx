import { LayerZeroScope } from "@lol-coach/shared";
import { AuthPlaceholder, RiotDisclaimer, SectionLabel } from "@lol-coach/ui";

const selectedWindow = {
  match: "ArcBolt#NA1 on Jinx",
  queue: "Ranked Solo/Duo",
  window: "18:20-19:05",
  reason: "Dragon setup after support reset",
  reviewScope: "selected_window"
} as const;

const consentItems = [
  "The replay or video is processed only after the match is complete.",
  "The selected review window is the only scope prepared here.",
  "Fallback video is optional and stays tied to this same reviewed moment.",
  "Visual evidence can support what is visible, but player-POV claims still require uploaded player-POV footage."
] as const;

export default function ReplayUploadPage() {
  return (
    <div className="shell">
      <header className="topbar">
        <a className="brand brand-link" href="/" aria-label="AI League of Legends Coach home">
          <strong>AI LoL Coach</strong>
          <span>Replay evidence setup</span>
        </a>
        <div className="nav-note">
          {LayerZeroScope.PostGameOnly} · selected window · private beta
        </div>
        <AuthPlaceholder className="auth-pill" />
      </header>

      <main
        aria-label="Replay upload setup page"
        className="main replay-upload-main"
        data-fallback-video="optional_same_selected_window"
        data-full-game-rendering="absent"
        data-native-capture="absent"
        data-normal-input="rofl_replay"
        data-review-scope={selectedWindow.reviewScope}
        data-signed-upload-flow="not_started"
        data-ui="replay-upload-page"
        data-upload-mode="ui_only_until_signed_upload_flow"
      >
        <section className="replay-upload-hero" data-ui="replay-upload-intro">
          <SectionLabel className="eyebrow">Selected-window evidence</SectionLabel>
          <h1>Attach replay evidence to this reviewed moment</h1>
          <p>
            Use the downloaded League replay file when available. If the replay cannot
            be rendered later, an existing video clip can be attached for the same
            timestamped window.
          </p>
          <a className="secondary-action" data-ui="return-to-coach-card" href="/">
            Back to Coach Card
          </a>
        </section>

        <section
          aria-labelledby="selected-window-upload-title"
          className="coach-card replay-window-card"
          data-ui="selected-window-upload-card"
        >
          <div className="moment">
            <div>
              <SectionLabel className="eyebrow">Review scope</SectionLabel>
              <h2 id="selected-window-upload-title">{selectedWindow.reason}</h2>
            </div>
            <span className="timestamp">{selectedWindow.window}</span>
          </div>

          <dl className="upload-summary" aria-label="Selected window details">
            <div>
              <dt>Match</dt>
              <dd>{selectedWindow.match}</dd>
            </div>
            <div>
              <dt>Queue</dt>
              <dd>{selectedWindow.queue}</dd>
            </div>
            <div>
              <dt>Scope</dt>
              <dd>One selected window only</dd>
            </div>
          </dl>
        </section>

        <section className="upload-grid" aria-label="Replay and fallback video inputs">
          <form
            aria-labelledby="replay-input-title"
            className="upload-panel"
            data-input-kind="rofl_replay"
            data-ui="rofl-replay-upload"
          >
            <div>
              <SectionLabel className="eyebrow">Preferred input</SectionLabel>
              <h2 id="replay-input-title">Downloaded .rofl replay</h2>
            </div>
            <p>
              Select the replay file from the completed match. The next service slice
              will request the private signed upload URL before this form can send it.
            </p>
            <label className="file-control" htmlFor="rofl-file">
              Replay file
              <input id="rofl-file" name="rofl-file" type="file" accept=".rofl" />
            </label>
            <button className="secondary-action" disabled type="button">
              Waiting for signed upload flow
            </button>
          </form>

          <form
            aria-labelledby="fallback-input-title"
            className="upload-panel"
            data-input-kind="fallback_video"
            data-ui="fallback-video-upload"
          >
            <div>
              <SectionLabel className="eyebrow">Optional fallback</SectionLabel>
              <h2 id="fallback-input-title">Existing selected-window video</h2>
            </div>
            <p>
              Use this only when the replay cannot be rendered or you already have
              footage for this exact window. It does not expand the review scope.
            </p>
            <label className="file-control" htmlFor="fallback-video-file">
              Video file
              <input
                id="fallback-video-file"
                name="fallback-video-file"
                type="file"
                accept="video/mp4,video/webm,video/quicktime"
              />
            </label>
            <button className="secondary-action" disabled type="button">
              Waiting for signed upload flow
            </button>
          </form>
        </section>

        <section
          aria-labelledby="replay-boundary-title"
          className="privacy-panel"
          data-ui="replay-processing-boundaries"
        >
          <div>
            <SectionLabel className="eyebrow">Boundaries</SectionLabel>
            <h2 id="replay-boundary-title">What this setup can and cannot judge</h2>
          </div>
          <ul className="privacy-list">
            {consentItems.map((item) => (
              <li key={item} data-status="available">
                <strong>Boundary</strong>
                <span>{item}</span>
              </li>
            ))}
          </ul>
          <RiotDisclaimer className="riot-disclaimer" />
        </section>
      </main>
    </div>
  );
}
