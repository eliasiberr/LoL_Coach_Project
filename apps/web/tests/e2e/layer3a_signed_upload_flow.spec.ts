import { expect, test } from "@playwright/test";

const forbiddenSignedUploadCopy = [
  /public bucket/i,
  /RIOT_API_KEY/i,
  /SUPABASE_SERVICE_ROLE_KEY/i,
  /OPENAI_API_KEY/i,
  /manual conversion/i,
  /desktop helper/i,
  /full-game/i,
  /native capture/i
];

test("T-L3A-UX-041 signed upload flow is scoped to replay and fallback video intents", async ({
  page
}) => {
  await page.goto("/replay-upload");

  const pageShell = page.locator('[data-ui="replay-upload-page"]');
  const replayInput = page.locator('[data-ui="rofl-replay-upload"]');
  const fallbackInput = page.locator('[data-ui="fallback-video-upload"]');
  const signedUpload = page.locator('[data-ui="signed-upload-contract"]');

  await expect(pageShell).toHaveAttribute("data-signed-upload-flow", "intent_contract_ready");
  await expect(pageShell).toHaveAttribute(
    "data-signed-upload-endpoint",
    "/api/vod-replay/upload-intents"
  );
  await expect(pageShell).toHaveAttribute(
    "data-fallback-upload-path-endpoint",
    "/api/vod-replay/fallback-video-upload-paths"
  );
  await expect(pageShell).toHaveAttribute("data-signed-upload-method", "POST");
  await expect(pageShell).toHaveAttribute("data-signed-url-expires-minutes", "15");
  await expect(pageShell).toHaveAttribute("data-storage-privacy", "private_object_storage");
  await expect(pageShell).toHaveAttribute("data-review-scope", "selected_window");
  await expect(pageShell).toHaveAttribute(
    "data-review-window-selection-endpoint",
    "/api/vod-replay/review-window-selections"
  );
  await expect(pageShell).toHaveAttribute(
    "data-selected-review-window-id",
    "review-window-dragon-setup"
  );
  await expect(pageShell).toHaveAttribute("data-render-window-count", "1");

  await expect(replayInput).toHaveAttribute(
    "data-signed-upload-intent",
    "replay_asset_pending_signed_upload"
  );
  await expect(replayInput).toHaveAttribute("action", "/api/vod-replay/upload-intents");
  await expect(replayInput).toHaveAttribute("method", "post");
  await expect(replayInput.locator('input[name="input_kind"]')).toHaveAttribute(
    "value",
    "rofl_replay"
  );
  await expect(replayInput.locator('input[name="review_window_id"]')).toHaveAttribute(
    "value",
    "review-window-dragon-setup"
  );
  await expect(
    replayInput.locator('input[name="review_window_set_digest"]')
  ).toHaveAttribute("value", "review-window-set-demo-l3a-001");
  await expect(
    replayInput.getByRole("button", { name: "Request replay upload URL" })
  ).toBeEnabled();

  await expect(fallbackInput).toHaveAttribute(
    "data-signed-upload-intent",
    "vod_asset_pending_signed_upload"
  );
  await expect(fallbackInput).toHaveAttribute(
    "action",
    "/api/vod-replay/fallback-video-upload-paths"
  );
  await expect(fallbackInput).toHaveAttribute("method", "post");
  await expect(fallbackInput).toHaveAttribute(
    "data-fallback-reason",
    "pipeline_validation"
  );
  await expect(fallbackInput.locator('input[name="input_kind"]')).toHaveAttribute(
    "value",
    "fallback_video"
  );
  await expect(fallbackInput.locator('input[name="review_window_id"]')).toHaveAttribute(
    "value",
    "review-window-dragon-setup"
  );
  await expect(
    fallbackInput.getByRole("button", { name: "Start fallback upload path" })
  ).toBeEnabled();

  await expect(signedUpload).toHaveAttribute(
    "data-provider-state",
    "storage_provider_wiring_next"
  );
  await expect(signedUpload).toContainText("short-lived");
  await expect(signedUpload).toContainText("selected window");
  await expect(signedUpload).toContainText("Private bucket only");
  await expect(signedUpload).toContainText("logs, model context, cassettes");

  for (const copy of forbiddenSignedUploadCopy) {
    await expect(page.getByText(copy)).toHaveCount(0);
  }
});
