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
