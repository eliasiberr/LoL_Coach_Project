import { expect, test } from "@playwright/test";

const forbiddenFutureCopy = [
  /live coaching/i,
  /native capture/i,
  /full-game/i,
  /clip library/i,
  /timestamp-aware chat/i,
  /pricing/i,
  /stripe/i,
  /buy VOD credits/i
];

test("T-L3A-UX-040 selected-window replay upload UI offers optional fallback video", async ({
  page
}) => {
  await page.goto("/");

  await expect(page.locator('[data-ui="replay-upload-link"]')).toHaveAttribute(
    "href",
    "/replay-upload"
  );

  await page.locator('[data-ui="replay-upload-link"]').click();
  await expect(page).toHaveURL(/\/replay-upload$/);

  const pageShell = page.locator('[data-ui="replay-upload-page"]');
  const replayInput = page.locator('[data-ui="rofl-replay-upload"]');
  const fallbackInput = page.locator('[data-ui="fallback-video-upload"]');
  const boundaries = page.locator('[data-ui="replay-processing-boundaries"]');

  await expect(pageShell).toBeVisible();
  await expect(pageShell).toHaveAttribute("data-review-scope", "selected_window");
  await expect(pageShell).toHaveAttribute(
    "data-review-window-selection",
    "single_selected_window"
  );
  await expect(pageShell).toHaveAttribute(
    "data-selected-review-window-id",
    "review-window-dragon-setup"
  );
  await expect(pageShell).toHaveAttribute("data-candidate-count", "3");
  await expect(pageShell).toHaveAttribute("data-render-window-count", "1");
  await expect(pageShell).toHaveAttribute("data-normal-input", "rofl_replay");
  await expect(pageShell).toHaveAttribute(
    "data-fallback-video",
    "optional_same_selected_window"
  );
  await expect(pageShell).toHaveAttribute("data-signed-upload-flow", "intent_contract_ready");
  await expect(pageShell).toHaveAttribute("data-processing-consent-confirmed", "true");
  await expect(pageShell).toHaveAttribute("data-retention-policy", "delete_after_review");
  await expect(pageShell).toHaveAttribute(
    "data-redacted-sharing-state",
    "redacted_copy_required"
  );
  await expect(pageShell).toHaveAttribute(
    "data-fallback-upload-path",
    "pipeline_validation_or_unsupported_render"
  );
  await expect(pageShell).toHaveAttribute("data-full-game-rendering", "absent");
  await expect(pageShell).toHaveAttribute("data-native-capture", "absent");

  await expect(page.locator('[data-ui="selected-window-upload-card"]')).toContainText(
    "18:20-19:05"
  );
  await expect(page.locator('[data-ui="selected-window-upload-card"]')).toContainText(
    "One selected window only"
  );
  await expect(page.locator('[data-ui="selected-window-upload-card"]')).toContainText(
    "One window prepared"
  );

  const candidateSet = page.locator('[data-ui="review-window-candidate-set"]');
  await expect(candidateSet).toHaveAttribute("data-candidate-count", "3");
  await expect(candidateSet).toHaveAttribute("data-render-window-count", "1");
  await expect(candidateSet.locator('[data-ui="review-window-candidate"]')).toHaveCount(3);
  await expect(
    candidateSet.locator('[data-ui="review-window-candidate"][data-selected="true"]')
  ).toHaveCount(1);
  await expect(
    candidateSet.locator('input[name="review_window_choice"]:checked')
  ).toHaveValue("review-window-dragon-setup");

  await expect(replayInput).toContainText("Downloaded .rofl replay");
  await expect(replayInput.locator('input[type="file"]')).toHaveAttribute("accept", ".rofl");
  await expect(replayInput.locator('input[name="review_window_id"]')).toHaveAttribute(
    "value",
    "review-window-dragon-setup"
  );
  await expect(replayInput.locator('input[name="processing_consent_confirmed"]')).toHaveAttribute(
    "value",
    "true"
  );
  await expect(replayInput.locator('input[name="retention_policy"]')).toHaveAttribute(
    "value",
    "delete_after_review"
  );
  await expect(
    replayInput.getByRole("button", { name: "Request replay upload URL" })
  ).toBeEnabled();

  await expect(fallbackInput).toContainText("Existing selected-window video");
  await expect(fallbackInput).toContainText("exact window");
  await expect(fallbackInput).toContainText("keeps the timeline card available");
  await expect(fallbackInput).toHaveAttribute("data-pipeline-validation", "available");
  await expect(fallbackInput.locator('input[type="file"]')).toHaveAttribute(
    "accept",
    "video/mp4,video/webm,video/quicktime"
  );
  await expect(fallbackInput.locator('input[name="fallback_reason"]')).toHaveAttribute(
    "value",
    "pipeline_validation"
  );
  await expect(fallbackInput.locator('input[name="review_window_id"]')).toHaveAttribute(
    "value",
    "review-window-dragon-setup"
  );
  await expect(fallbackInput.locator('input[name="processing_consent_confirmed"]')).toHaveAttribute(
    "value",
    "true"
  );
  await expect(fallbackInput.locator('input[name="retention_policy"]')).toHaveAttribute(
    "value",
    "retain_private_until_source_delete"
  );
  await expect(fallbackInput.locator('input[name="audio_processing_allowed"]')).toHaveAttribute(
    "value",
    "false"
  );
  await expect(
    fallbackInput.getByRole("button", { name: "Start fallback upload path" })
  ).toBeEnabled();

  await expect(boundaries).toContainText("processed only after the match is complete");
  await expect(boundaries).toContainText("Riot IDs");
  await expect(boundaries).toContainText("same reviewed moment");
  await expect(boundaries).toContainText("player-POV claims");

  for (const copy of forbiddenFutureCopy) {
    await expect(page.getByText(copy)).toHaveCount(0);
  }
});

test("T-L3B-UX-028 fallback video UI stays tied to the failed selected render window", async ({
  page
}) => {
  await page.goto("/replay-upload");

  const pageShell = page.locator('[data-ui="replay-upload-page"]');
  const fallbackInput = page.locator('[data-ui="fallback-video-upload"]');
  const failureOptions = page.locator('[data-ui="render-failure-fallback-options"]');
  const failureStates = failureOptions.locator('[data-ui="render-failure-fallback-state"]');
  const unsupportedPatch = failureOptions.locator('[data-failure-code="unsupported_patch"]');
  const capacityUnavailable = failureOptions.locator(
    '[data-failure-code="capacity_unavailable"]'
  );
  const replayUnavailable = failureOptions.locator(
    '[data-failure-code="replay_api_unavailable"]'
  );
  const alignmentLow = failureOptions.locator('[data-failure-code="alignment_low"]');
  const policyBlocked = failureOptions.locator(
    '[data-failure-code="anti_cheat_or_policy_blocked"]'
  );

  await expect(pageShell).toHaveAttribute("data-review-scope", "selected_window");
  await expect(pageShell).toHaveAttribute(
    "data-selected-review-window-id",
    "review-window-dragon-setup"
  );
  await expect(pageShell).toHaveAttribute(
    "data-fallback-video",
    "optional_same_selected_window"
  );
  await expect(pageShell).toHaveAttribute(
    "data-fallback-video-scope",
    "same_selected_window_only"
  );
  await expect(pageShell).toHaveAttribute("data-fallback-normal-workflow", "false");
  await expect(pageShell).toHaveAttribute("data-render-window-count", "1");
  await expect(pageShell).toHaveAttribute("data-render-failure-count", "5");
  await expect(pageShell).toHaveAttribute(
    "data-render-failure-mapping-endpoint",
    "/api/vod-replay/render-failures/mapping"
  );
  await expect(pageShell).toHaveAttribute(
    "data-review-unit-on-render-failure",
    "restored_or_released"
  );

  await expect(fallbackInput).toHaveAttribute(
    "data-fallback-video-scope",
    "same_selected_window_only"
  );
  await expect(fallbackInput).toHaveAttribute("data-fallback-normal-workflow", "false");
  await expect(fallbackInput).toHaveAttribute(
    "data-parent-render-status",
    "needs_user_fallback_video"
  );
  await expect(fallbackInput).toHaveAttribute(
    "data-review-unit-consumption",
    "not_consumed_by_failed_render"
  );
  await expect(fallbackInput).toHaveAttribute(
    "data-render-failure-mapping-endpoint",
    "/api/vod-replay/render-failures/mapping"
  );
  await expect(fallbackInput).toContainText("exact window");
  await expect(fallbackInput).toContainText("does not expand the review scope");
  await expect(fallbackInput).toContainText("normal upload path");
  await expect(fallbackInput.locator('input[name="review_scope"]')).toHaveAttribute(
    "value",
    "selected_window"
  );
  await expect(fallbackInput.locator('input[name="review_window_id"]')).toHaveAttribute(
    "value",
    "review-window-dragon-setup"
  );
  await expect(
    fallbackInput.locator('input[name="review_window_set_digest"]')
  ).toHaveAttribute("value", "review-window-set-demo-l3a-001");
  await expect(
    fallbackInput.locator('input[name="parent_replay_render_job_id"]')
  ).toHaveAttribute("value", "render-job-demo-selected-window");
  await expect(
    fallbackInput.locator('input[name="parent_replay_render_status"]')
  ).toHaveAttribute("value", "needs_user_fallback_video");

  await expect(failureOptions).toHaveAttribute(
    "data-fallback-video-scope",
    "same_selected_window_only"
  );
  await expect(failureOptions).toHaveAttribute("data-fallback-normal-workflow", "false");
  await expect(failureOptions).toHaveAttribute("data-render-failure-count", "5");
  await expect(failureOptions).toHaveAttribute(
    "data-review-unit-on-render-failure",
    "restored_or_released"
  );
  await expect(failureStates).toHaveCount(5);

  await expect(unsupportedPatch).toHaveAttribute("data-fallback-video-available", "true");
  await expect(unsupportedPatch).toHaveAttribute("data-review-unit-consumed", "false");
  await expect(unsupportedPatch).toHaveAttribute("data-review-unit-restored", "true");
  await expect(unsupportedPatch).toHaveAttribute(
    "data-next-actions",
    /timeline_only_review.*fallback_selected_window_video/
  );
  await expect(unsupportedPatch).toContainText("same window");

  await expect(capacityUnavailable).toHaveAttribute(
    "data-fallback-video-available",
    "false"
  );
  await expect(capacityUnavailable).toHaveAttribute(
    "data-next-actions",
    "wait_for_capacity,retry_render,timeline_only_review"
  );
  await expect(capacityUnavailable).toHaveAttribute("data-review-unit-consumed", "false");

  await expect(replayUnavailable).toHaveAttribute(
    "data-next-actions",
    /retry_render.*fallback_selected_window_video/
  );
  await expect(replayUnavailable).toHaveAttribute("data-review-unit-restored", "true");

  await expect(alignmentLow).toHaveAttribute("data-render-expansion", "limited_data_only");
  await expect(alignmentLow).toHaveAttribute(
    "data-next-actions",
    /accept_limited_review.*fallback_selected_window_video/
  );

  await expect(policyBlocked).toHaveAttribute(
    "data-render-expansion",
    "paused_for_policy_or_client_block"
  );
  await expect(policyBlocked).toHaveAttribute("data-review-unit-consumed", "false");
  await expect(policyBlocked).toHaveAttribute("data-review-unit-restored", "true");

  for (const copy of forbiddenFutureCopy) {
    await expect(page.getByText(copy)).toHaveCount(0);
  }
});

test("T-L3A-SEC-028 VOD upload consent retention and sharing controls are explicit", async ({
  page
}) => {
  await page.goto("/replay-upload");

  const consentControls = page.locator('[data-ui="vod-upload-consent-retention-controls"]');

  await expect(consentControls).toBeVisible();
  await expect(consentControls).toHaveAttribute("data-consent-required", "true");
  await expect(consentControls).toHaveAttribute("data-private-by-default", "true");
  await expect(consentControls).toHaveAttribute(
    "data-retention-policy",
    "delete_after_review"
  );
  await expect(consentControls).toHaveAttribute(
    "data-share-link-default-state",
    "disabled_until_redacted_copy_exists"
  );
  await expect(consentControls).toHaveAttribute(
    "data-deletion-propagation-mode",
    "revoke_retrieval_urls_share_links_before_async_delete"
  );
  await expect(consentControls).toHaveAttribute(
    "data-redacted-sharing-state",
    "redacted_copy_required"
  );
  await expect(consentControls).toHaveAttribute("data-audio-processing-allowed", "false");
  await expect(consentControls.locator('[data-ui="upload-consent-control"]')).toContainText(
    "Required before replay or fallback video processing starts"
  );
  await expect(consentControls.locator('[data-ui="upload-retention-control"]')).toContainText(
    "Delete uploaded and generated VOD assets"
  );
  await expect(consentControls.locator('[data-ui="upload-audio-control"]')).toContainText(
    "Off by default"
  );
  await expect(consentControls.locator('[data-ui="private-default-control"]')).toContainText(
    "private buckets"
  );
  await expect(
    consentControls.locator('[data-ui="deletion-propagation-control"]')
  ).toContainText("immediately disables retrieval");
  await expect(consentControls.locator('[data-ui="redacted-sharing-control"]')).toContainText(
    "redacted copy"
  );
  await expect(consentControls.locator('[data-ui="redacted-sharing-control"]')).toContainText(
    "third-party Riot identifiers hidden"
  );

  for (const copy of forbiddenFutureCopy) {
    await expect(page.getByText(copy)).toHaveCount(0);
  }
});

test("T-L3A-SEC-029 VOD replay deletion disables derived retrieval surfaces first", async ({
  page
}) => {
  await page.goto("/replay-upload");

  const deletionControl = page.locator('[data-ui="deletion-propagation-control"]');
  const consentControls = page.locator('[data-ui="vod-upload-consent-retention-controls"]');

  await expect(consentControls).toHaveAttribute(
    "data-deletion-propagation-mode",
    "revoke_retrieval_urls_share_links_before_async_delete"
  );
  await expect(deletionControl).toContainText("immediately disables retrieval");
  await expect(deletionControl).toContainText("signed URLs");
  await expect(deletionControl).toContainText("share links");
  await expect(deletionControl).toContainText("generated clips");
  await expect(deletionControl).toContainText("citations");
  await expect(deletionControl).toContainText("VOD-derived chunks");
  await expect(deletionControl).toContainText("memory eligibility");
  await expect(deletionControl).toContainText("before storage cleanup");

  for (const copy of forbiddenFutureCopy) {
    await expect(page.getByText(copy)).toHaveCount(0);
  }
});

test("T-L3A-UX-042 review-window selection stays to one tiny candidate-set window", async ({
  page
}) => {
  await page.goto("/replay-upload");

  const pageShell = page.locator('[data-ui="replay-upload-page"]');
  const candidateSet = page.locator('[data-ui="review-window-candidate-set"]');
  const selectedCandidate = candidateSet.locator(
    '[data-ui="review-window-candidate"][data-selected="true"]'
  );

  await expect(pageShell).toHaveAttribute(
    "data-review-window-selection",
    "single_selected_window"
  );
  await expect(pageShell).toHaveAttribute("data-review-scope", "selected_window");
  await expect(pageShell).toHaveAttribute("data-candidate-count", "3");
  await expect(pageShell).toHaveAttribute("data-render-window-count", "1");
  await expect(pageShell).toHaveAttribute("data-full-game-rendering", "absent");
  await expect(pageShell).toHaveAttribute("data-native-capture", "absent");

  await expect(candidateSet.locator('[data-ui="review-window-candidate"]')).toHaveCount(3);
  await expect(selectedCandidate).toHaveCount(1);
  await expect(selectedCandidate).toContainText("Dragon setup after support reset");
  await expect(
    candidateSet.locator('input[name="review_window_choice"]:checked')
  ).toHaveValue("review-window-dragon-setup");

  await expect(
    page.locator('[data-ui="rofl-replay-upload"] input[name="review_window_id"]')
  ).toHaveAttribute("value", "review-window-dragon-setup");
  await expect(
    page.locator('[data-ui="fallback-video-upload"] input[name="review_window_id"]')
  ).toHaveAttribute("value", "review-window-dragon-setup");
});

test("T-L3A-UX-043 evidence drawer shows clip timestamp support limits and private controls", async ({
  page
}) => {
  await page.goto("/");

  const drawer = page.locator('[data-ui="evidence-drawer"]');
  const vodEvidence = drawer.locator(
    '[data-ui="evidence-drawer-item"][data-support-label="vod_confirmed"]'
  );
  const privateControls = vodEvidence.locator('[data-ui="evidence-private-controls"]');

  await expect(drawer).toBeVisible();
  await expect(vodEvidence).toHaveAttribute("data-clip-timestamp", "18:20-19:05");
  await expect(vodEvidence).toHaveAttribute("data-visibility", "private");
  await expect(vodEvidence.locator('[data-ui="evidence-clip-timestamp"]')).toContainText(
    "18:20-19:05"
  );
  await expect(vodEvidence.locator('[data-ui="evidence-alignment-copy"]')).toContainText(
    "Video 00:00:04-00:00:49 maps to game time 18:20-19:05"
  );
  await expect(vodEvidence.locator('[data-ui="evidence-limitation-copy"]')).toContainText(
    "camera awareness and screen attention still require uploaded player-POV evidence"
  );
  await expect(privateControls).toContainText("Private by default");
  await expect(privateControls).toContainText("Delete reviewed source");
  await expect(privateControls).toContainText(
    "Disables clip retrieval, citations, signed URLs, and model context"
  );
  await expect(privateControls.locator('[data-status="active"]')).toContainText(
    "Private by default"
  );

  for (const copy of forbiddenFutureCopy) {
    await expect(page.getByText(copy)).toHaveCount(0);
  }
});

test("T-L3A-CT-018 partial and limited VOD reviews require acceptance before unit use", async ({
  page
}) => {
  await page.goto("/");

  const reviewUnitMessage = page.locator('[data-ui="provisional-review-unit-message"]');

  await expect(reviewUnitMessage).toHaveAttribute(
    "data-selected-window-completed-partial",
    "true"
  );
  await expect(reviewUnitMessage).toHaveAttribute("data-limited-data", "true");
  await expect(reviewUnitMessage).toHaveAttribute(
    "data-partial-result-acceptance-required",
    "true"
  );
  await expect(reviewUnitMessage).toHaveAttribute(
    "data-review-unit-consumption",
    "only_after_user_accepts_usable_partial"
  );
  await expect(reviewUnitMessage).toHaveAttribute(
    "data-review-unit-restoration",
    "automatic_for_technical_or_no_usable_review"
  );
  await expect(reviewUnitMessage).toHaveAttribute(
    "data-partial-result-next-actions",
    "accept_retry_fallback_timeline_or_release"
  );
  await expect(reviewUnitMessage).toContainText("outcomes release it automatically");
  await expect(reviewUnitMessage).toContainText(
    "partial or limited usable reviews ask for acceptance"
  );

  for (const copy of forbiddenFutureCopy) {
    await expect(page.getByText(copy)).toHaveCount(0);
  }
});
