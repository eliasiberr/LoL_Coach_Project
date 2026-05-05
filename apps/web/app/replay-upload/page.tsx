import { LayerZeroScope } from "@lol-coach/shared";
import { AuthPlaceholder, RiotDisclaimer, SectionLabel } from "@lol-coach/ui";

const selectedWindow = {
  id: "review-window-dragon-setup",
  match: "ArcBolt#NA1 on Jinx",
  queue: "Ranked Solo/Duo",
  window: "18:20-19:05",
  startMs: 1100000,
  endMs: 1145000,
  reason: "Dragon setup after support reset",
  reviewScope: "selected_window",
  selectionSource: "system_recommended",
  reviewWindowSetDigest: "review-window-set-demo-l3a-001"
} as const;

const candidateWindows = [
  {
    id: selectedWindow.id,
    window: selectedWindow.window,
    label: selectedWindow.reason,
    priority: "Primary"
  },
  {
    id: "review-window-reset-timing",
    window: "14:35-15:05",
    label: "Reset timing before Herald trade",
    priority: "Candidate"
  },
  {
    id: "review-window-farm-drop",
    window: "21:40-22:15",
    label: "Mid-wave farm drop before Baron vision",
    priority: "Candidate"
  }
] as const;

const signedUploadFlow = {
  endpoint: "/api/vod-replay/upload-intents",
  reviewWindowSelectionEndpoint: "/api/vod-replay/review-window-selections",
  fallbackPathEndpoint: "/api/vod-replay/fallback-video-upload-paths",
  method: "POST",
  expiryMinutes: 15,
  storagePrivacy: "private_object_storage",
  providerState: "storage_provider_wiring_next",
  replayIntent: "replay_asset_pending_signed_upload",
  fallbackIntent: "vod_asset_pending_signed_upload",
  fallbackReason: "pipeline_validation"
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
        data-candidate-count={String(candidateWindows.length)}
        data-render-window-count="1"
        data-review-window-selection="single_selected_window"
        data-review-window-selection-endpoint={signedUploadFlow.reviewWindowSelectionEndpoint}
        data-review-scope={selectedWindow.reviewScope}
        data-review-window-set-digest={selectedWindow.reviewWindowSetDigest}
        data-selected-review-window-id={selectedWindow.id}
        data-selection-source={selectedWindow.selectionSource}
        data-signed-upload-endpoint={signedUploadFlow.endpoint}
        data-fallback-upload-path-endpoint={signedUploadFlow.fallbackPathEndpoint}
        data-fallback-upload-path="pipeline_validation_or_unsupported_render"
        data-signed-upload-flow="intent_contract_ready"
        data-signed-upload-method={signedUploadFlow.method}
        data-signed-url-expires-minutes={String(signedUploadFlow.expiryMinutes)}
        data-storage-privacy={signedUploadFlow.storagePrivacy}
        data-ui="replay-upload-page"
        data-upload-mode="signed_upload_intent_contract"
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
            <div>
              <dt>Render plan</dt>
              <dd>One window prepared</dd>
            </div>
          </dl>
        </section>

        <section
          aria-labelledby="candidate-window-title"
          className="privacy-panel"
          data-candidate-count={String(candidateWindows.length)}
          data-render-window-count="1"
          data-ui="review-window-candidate-set"
        >
          <div>
            <SectionLabel className="eyebrow">Reviewed moment candidates</SectionLabel>
            <h2 id="candidate-window-title">Choose the VOD window</h2>
          </div>
          <div className="candidate-window-list" role="radiogroup" aria-label="Review windows">
            {candidateWindows.map((candidate) => (
              <label
                className="candidate-window-option"
                data-selected={candidate.id === selectedWindow.id ? "true" : "false"}
                data-ui="review-window-candidate"
                key={candidate.id}
              >
                <input
                  defaultChecked={candidate.id === selectedWindow.id}
                  name="review_window_choice"
                  type="radio"
                  value={candidate.id}
                />
                <span>
                  <strong>{candidate.label}</strong>
                  <small>
                    {candidate.window} · {candidate.priority}
                  </small>
                </span>
              </label>
            ))}
          </div>
        </section>

        <section className="upload-grid" aria-label="Replay and fallback video inputs">
          <form
            action={signedUploadFlow.endpoint}
            aria-labelledby="replay-input-title"
            className="upload-panel"
            data-input-kind="rofl_replay"
            data-signed-upload-intent={signedUploadFlow.replayIntent}
            data-signed-upload-method={signedUploadFlow.method}
            data-storage-provider-state={signedUploadFlow.providerState}
            data-ui="rofl-replay-upload"
            method="post"
          >
            <div>
              <SectionLabel className="eyebrow">Preferred input</SectionLabel>
              <h2 id="replay-input-title">Downloaded .rofl replay</h2>
            </div>
            <p>
              Select the replay file from the completed match. The upload intent
              asks the API for a short-lived private URL before the file is sent.
            </p>
            <label className="file-control" htmlFor="rofl-file">
              Replay file
              <input id="rofl-file" name="rofl-file" type="file" accept=".rofl" />
            </label>
            <input name="review_scope" type="hidden" value={selectedWindow.reviewScope} />
            <input name="review_window_id" type="hidden" value={selectedWindow.id} />
            <input
              name="review_window_set_digest"
              type="hidden"
              value={selectedWindow.reviewWindowSetDigest}
            />
            <input name="input_kind" type="hidden" value="rofl_replay" />
            <button className="secondary-action" type="button">
              Request replay upload URL
            </button>
          </form>

          <form
            action={signedUploadFlow.fallbackPathEndpoint}
            aria-labelledby="fallback-input-title"
            className="upload-panel"
            data-fallback-reason={signedUploadFlow.fallbackReason}
            data-pipeline-validation="available"
            data-input-kind="fallback_video"
            data-signed-upload-intent={signedUploadFlow.fallbackIntent}
            data-signed-upload-method={signedUploadFlow.method}
            data-storage-provider-state={signedUploadFlow.providerState}
            data-ui="fallback-video-upload"
            method="post"
          >
            <div>
              <SectionLabel className="eyebrow">Optional fallback</SectionLabel>
              <h2 id="fallback-input-title">Existing selected-window video</h2>
            </div>
            <p>
              Use this only when the replay cannot be rendered or you already have
              footage for this exact window. It keeps the timeline card available
              and does not expand the review scope.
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
            <input name="review_scope" type="hidden" value={selectedWindow.reviewScope} />
            <input name="review_window_id" type="hidden" value={selectedWindow.id} />
            <input
              name="review_window_set_digest"
              type="hidden"
              value={selectedWindow.reviewWindowSetDigest}
            />
            <input name="input_kind" type="hidden" value="fallback_video" />
            <input
              name="fallback_reason"
              type="hidden"
              value={signedUploadFlow.fallbackReason}
            />
            <button className="secondary-action" type="button">
              Start fallback upload path
            </button>
          </form>
        </section>

        <section
          aria-labelledby="signed-upload-title"
          className="privacy-panel"
          data-provider-state={signedUploadFlow.providerState}
          data-signed-url-expires-minutes={String(signedUploadFlow.expiryMinutes)}
          data-ui="signed-upload-contract"
        >
          <div>
            <SectionLabel className="eyebrow">Upload contract</SectionLabel>
            <h2 id="signed-upload-title">Private signed upload intent</h2>
          </div>
          <p className="citation">
            Upload URLs are short-lived, scoped to this user and selected window,
            and kept out of logs, model context, cassettes, and durable report text.
          </p>
          <dl className="upload-summary" aria-label="Signed upload details">
            <div>
              <dt>Endpoint</dt>
              <dd>{signedUploadFlow.endpoint}</dd>
            </div>
            <div>
              <dt>Expiry</dt>
              <dd>{signedUploadFlow.expiryMinutes} minutes</dd>
            </div>
            <div>
              <dt>Storage</dt>
              <dd>Private bucket only</dd>
            </div>
          </dl>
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
