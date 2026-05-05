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
  renderFailureMappingEndpoint: "/api/vod-replay/render-failures/mapping",
  method: "POST",
  expiryMinutes: 15,
  storagePrivacy: "private_object_storage",
  providerState: "storage_provider_wiring_next",
  replayIntent: "replay_asset_pending_signed_upload",
  fallbackIntent: "vod_asset_pending_signed_upload",
  fallbackReason: "pipeline_validation"
} as const;

const fallbackRenderFailureStates = [
  {
    code: "unsupported_patch",
    title: "Patch-bound replay",
    summary:
      "Keep the timeline Coach Card, retry only with supported replay infrastructure, or attach an optional video for this same window.",
    fallbackVideoAvailable: true,
    reviewUnitConsumed: false,
    reviewUnitRestored: true,
    renderExpansion: "patch_support_required",
    nextActions: "timeline_only_review,fallback_selected_window_video,delete_source"
  },
  {
    code: "capacity_unavailable",
    title: "Render capacity unavailable",
    summary:
      "Wait for capacity, retry rendering later, or continue with the existing timeline-supported review.",
    fallbackVideoAvailable: false,
    reviewUnitConsumed: false,
    reviewUnitRestored: true,
    renderExpansion: "retry_when_capacity_returns",
    nextActions: "wait_for_capacity,retry_render,timeline_only_review"
  },
  {
    code: "replay_api_unavailable",
    title: "Replay service unavailable",
    summary:
      "Retry on the render path when service health returns, keep the timeline review, or attach same-window video if you already have it.",
    fallbackVideoAvailable: true,
    reviewUnitConsumed: false,
    reviewUnitRestored: true,
    renderExpansion: "service_health_required",
    nextActions: "retry_render,timeline_only_review,fallback_selected_window_video"
  },
  {
    code: "alignment_low",
    title: "Clip alignment is too weak",
    summary:
      "Use the timeline facts separately from clip time, accept a limited review, retry, or attach better same-window footage.",
    fallbackVideoAvailable: true,
    reviewUnitConsumed: false,
    reviewUnitRestored: true,
    renderExpansion: "limited_data_only",
    nextActions: "accept_limited_review,retry_render,fallback_selected_window_video"
  },
  {
    code: "anti_cheat_or_policy_blocked",
    title: "Render path paused",
    summary:
      "Restore the review unit, pause replay rendering expansion, preserve deletion controls, and keep fallback video optional.",
    fallbackVideoAvailable: true,
    reviewUnitConsumed: false,
    reviewUnitRestored: true,
    renderExpansion: "paused_for_policy_or_client_block",
    nextActions: "timeline_only_review,fallback_selected_window_video,delete_source"
  }
] as const;

const uploadPrivacyControls = {
  processingConsentConfirmed: true,
  retentionPolicy: "delete_after_review",
  retentionLabel: "Delete uploaded and generated VOD assets after the reviewed window is processed",
  fallbackRetentionPolicy: "retain_private_until_source_delete",
  fallbackRetentionLabel: "Retain fallback player-POV footage privately until the source is deleted",
  audioProcessingAllowed: false,
  redactedSharingState: "redacted_copy_required",
  shareLinkDefaultState: "disabled_until_redacted_copy_exists",
  deletionPropagationMode: "revoke_retrieval_urls_share_links_before_async_delete",
  privateByDefault: true
} as const;

const consentItems = [
  "The replay or video is processed only after the match is complete.",
  "The selected review window is the only scope prepared here.",
  "Fallback video is optional and stays tied to this same reviewed moment.",
  "Uploaded footage may include Riot IDs, teammate or opponent names, chat, audio, cursor movement, and camera behavior.",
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
        data-fallback-video-scope="same_selected_window_only"
        data-full-game-rendering="absent"
        data-native-capture="absent"
        data-normal-input="rofl_replay"
        data-fallback-normal-workflow="false"
        data-candidate-count={String(candidateWindows.length)}
        data-render-failure-count={String(fallbackRenderFailureStates.length)}
        data-render-failure-mapping-endpoint={signedUploadFlow.renderFailureMappingEndpoint}
        data-render-window-count="1"
        data-review-window-selection="single_selected_window"
        data-review-window-selection-endpoint={signedUploadFlow.reviewWindowSelectionEndpoint}
        data-review-scope={selectedWindow.reviewScope}
        data-review-unit-on-render-failure="restored_or_released"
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
        data-processing-consent-confirmed={String(
          uploadPrivacyControls.processingConsentConfirmed
        )}
        data-retention-policy={uploadPrivacyControls.retentionPolicy}
        data-redacted-sharing-state={uploadPrivacyControls.redactedSharingState}
        data-share-link-default-state={uploadPrivacyControls.shareLinkDefaultState}
        data-deletion-propagation-mode={uploadPrivacyControls.deletionPropagationMode}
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
              name="processing_consent_confirmed"
              type="hidden"
              value={String(uploadPrivacyControls.processingConsentConfirmed)}
            />
            <input
              name="retention_policy"
              type="hidden"
              value={uploadPrivacyControls.retentionPolicy}
            />
            <input
              name="audio_processing_allowed"
              type="hidden"
              value={String(uploadPrivacyControls.audioProcessingAllowed)}
            />
            <input
              name="redacted_sharing_state"
              type="hidden"
              value={uploadPrivacyControls.redactedSharingState}
            />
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
            data-fallback-normal-workflow="false"
            data-fallback-reason={signedUploadFlow.fallbackReason}
            data-fallback-video-scope="same_selected_window_only"
            data-parent-render-status="needs_user_fallback_video"
            data-pipeline-validation="available"
            data-render-failure-mapping-endpoint={signedUploadFlow.renderFailureMappingEndpoint}
            data-review-unit-consumption="not_consumed_by_failed_render"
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
              and does not expand the review scope or become the normal upload path.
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
              name="processing_consent_confirmed"
              type="hidden"
              value={String(uploadPrivacyControls.processingConsentConfirmed)}
            />
            <input
              name="retention_policy"
              type="hidden"
              value={uploadPrivacyControls.fallbackRetentionPolicy}
            />
            <input
              name="audio_processing_allowed"
              type="hidden"
              value={String(uploadPrivacyControls.audioProcessingAllowed)}
            />
            <input
              name="redacted_sharing_state"
              type="hidden"
              value={uploadPrivacyControls.redactedSharingState}
            />
            <input
              name="review_window_set_digest"
              type="hidden"
              value={selectedWindow.reviewWindowSetDigest}
            />
            <input
              name="parent_replay_render_job_id"
              type="hidden"
              value="render-job-demo-selected-window"
            />
            <input
              name="parent_replay_render_status"
              type="hidden"
              value="needs_user_fallback_video"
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
          aria-labelledby="render-failure-fallback-title"
          className="privacy-panel"
          data-fallback-normal-workflow="false"
          data-fallback-video-scope="same_selected_window_only"
          data-render-failure-count={String(fallbackRenderFailureStates.length)}
          data-render-failure-mapping-endpoint={signedUploadFlow.renderFailureMappingEndpoint}
          data-review-unit-on-render-failure="restored_or_released"
          data-ui="render-failure-fallback-options"
        >
          <div>
            <SectionLabel className="eyebrow">Render fallback states</SectionLabel>
            <h2 id="render-failure-fallback-title">Same-window options after render failure</h2>
          </div>
          <ul className="status-list" aria-label="Render failure fallback options">
            {fallbackRenderFailureStates.map((failure) => (
              <li
                data-failure-code={failure.code}
                data-fallback-video-available={String(failure.fallbackVideoAvailable)}
                data-next-actions={failure.nextActions}
                data-render-expansion={failure.renderExpansion}
                data-review-unit-consumed={String(failure.reviewUnitConsumed)}
                data-review-unit-restored={String(failure.reviewUnitRestored)}
                data-ui="render-failure-fallback-state"
                key={failure.code}
              >
                <strong>{failure.title}</strong>
                <span>{failure.summary}</span>
              </li>
            ))}
          </ul>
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
          aria-labelledby="upload-consent-title"
          className="privacy-panel"
          data-audio-processing-allowed={String(uploadPrivacyControls.audioProcessingAllowed)}
          data-consent-required="true"
          data-deletion-propagation-mode={uploadPrivacyControls.deletionPropagationMode}
          data-private-by-default={String(uploadPrivacyControls.privateByDefault)}
          data-redacted-sharing-state={uploadPrivacyControls.redactedSharingState}
          data-retention-policy={uploadPrivacyControls.retentionPolicy}
          data-share-link-default-state={uploadPrivacyControls.shareLinkDefaultState}
          data-ui="vod-upload-consent-retention-controls"
        >
          <div>
            <SectionLabel className="eyebrow">Consent and retention</SectionLabel>
            <h2 id="upload-consent-title">Private processing controls</h2>
          </div>
          <dl className="upload-summary" aria-label="VOD upload consent and retention details">
            <div data-ui="upload-consent-control">
              <dt>Consent</dt>
              <dd>Required before replay or fallback video processing starts.</dd>
            </div>
            <div data-ui="upload-retention-control">
              <dt>Retention</dt>
              <dd>{uploadPrivacyControls.retentionLabel}</dd>
            </div>
            <div data-ui="upload-audio-control">
              <dt>Audio</dt>
              <dd>Off by default for fallback video unless the player explicitly enables it.</dd>
            </div>
          </dl>
          <ul className="status-list" aria-label="Private asset controls">
            <li data-status="active" data-ui="private-default-control">
              <strong>Private by default</strong>
              <span>Replay inputs, uploaded VODs, and generated clips stay in private buckets.</span>
            </li>
            <li data-status="active" data-ui="deletion-propagation-control">
              <strong>Delete source first</strong>
              <span>
                Source deletion immediately disables retrieval, signed URLs, share links,
                generated clips, citations, VOD-derived chunks, and memory eligibility
                before storage cleanup.
              </span>
            </li>
            <li data-status="locked" data-ui="redacted-sharing-control">
              <strong>Sharing disabled</strong>
              <span>
                Sharing stays off unless a redacted copy is prepared with third-party Riot
                identifiers hidden.
              </span>
            </li>
          </ul>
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
