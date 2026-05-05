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
  await expect(pageShell).toHaveAttribute("data-normal-input", "rofl_replay");
  await expect(pageShell).toHaveAttribute(
    "data-fallback-video",
    "optional_same_selected_window"
  );
  await expect(pageShell).toHaveAttribute("data-signed-upload-flow", "intent_contract_ready");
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

  await expect(replayInput).toContainText("Downloaded .rofl replay");
  await expect(replayInput.locator('input[type="file"]')).toHaveAttribute("accept", ".rofl");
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
    "unsupported_render_case"
  );
  await expect(
    fallbackInput.getByRole("button", { name: "Start fallback upload path" })
  ).toBeEnabled();

  await expect(boundaries).toContainText("processed only after the match is complete");
  await expect(boundaries).toContainText("same reviewed moment");
  await expect(boundaries).toContainText("player-POV claims");

  for (const copy of forbiddenFutureCopy) {
    await expect(page.getByText(copy)).toHaveCount(0);
  }
});
