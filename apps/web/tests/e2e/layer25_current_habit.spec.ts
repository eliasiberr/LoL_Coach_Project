import { expect, test } from "@playwright/test";

const forbiddenFutureCopy = [
  /dashboard/i,
  /upgrade/i,
  /billing/i,
  /pricing/i,
  /standalone coach chat/i,
  /native capture/i,
  /full-game vod/i
];

test("T-L2.5-UX-014 T-L2.5-UX-022 first-run onboarding starts inside the review flow", async ({
  page
}) => {
  await page.goto("/");

  await expect(page.locator('[data-ui="coach-card-report"]')).toBeVisible();
  await expect(page.locator('[data-ui="first-run-onboarding"]')).toBeVisible();
  await expect(page.locator('[data-ui="first-run-onboarding"]')).toHaveAttribute(
    "data-sample-card-state",
    "realistic_sample_card"
  );
  await expect(page.getByRole("heading", { name: "Start your first review" })).toBeVisible();
  await expect(page.getByText("Play first. Review after. Leave with one habit for next game.")).toBeVisible();
  await expect(page.locator('[data-ui="first-run-onboarding"]')).toContainText(
    "Free Coach Cards use Riot match and timeline data"
  );
  await expect(page.locator('[data-ui="start-review-cta"]')).toHaveAttribute(
    "href",
    "#manual-preview-title"
  );

  const reportBox = await page.locator('[data-ui="coach-card-report"]').boundingBox();
  const onboardingBox = await page.locator('[data-ui="first-run-onboarding"]').boundingBox();
  expect(reportBox).not.toBeNull();
  expect(onboardingBox).not.toBeNull();
  expect(reportBox?.y ?? 0).toBeLessThan(onboardingBox?.y ?? 0);

  for (const copy of forbiddenFutureCopy) {
    await expect(page.getByText(copy)).toHaveCount(0);
  }
});

test("T-L4-E2E-001 T-L4-UX-006 Current Habit page carries the active Layer 4 habit loop", async ({
  page
}) => {
  await page.goto("/");

  await page.locator('[data-ui="habit-commitment-cta"]').click();
  await expect(page).toHaveURL(/\/current-habit$/);

  const pageShell = page.locator('[data-ui="current-habit-page"]');
  const habitShell = page.locator('[data-ui="current-habit-shell"]');

  await expect(pageShell).toBeVisible();
  await expect(pageShell).toHaveAttribute("data-pattern-memory", "thin_beta_memory");
  await expect(pageShell).toHaveAttribute("data-review-unit-state", "private_beta_placeholder");
  await expect(pageShell).toHaveAttribute("data-provisional-review-units", "1");
  await expect(pageShell).toHaveAttribute("data-attempt-window-count", "3");
  await expect(pageShell).toHaveAttribute("data-state-source", "persistent_beta_fixture");
  await expect(pageShell).toHaveAttribute(
    "data-canonical-attempt-statuses",
    "not_observed,succeeded,repeated,unclear,needs_vod"
  );
  await expect(habitShell).toHaveAttribute(
    "data-habit-source",
    "persistent_practice_habit"
  );
  await expect(habitShell).toHaveAttribute(
    "data-habit-continuity",
    "layer_4_next_three_ranked_games"
  );
  await expect(habitShell).toHaveAttribute(
    "data-persistent-attempts",
    "active_next_three_ranked_games"
  );
  await expect(habitShell).toHaveAttribute("data-habit-status", "active");
  await expect(habitShell).toHaveAttribute("data-evidence-count", "3");
  await expect(habitShell).toHaveAttribute(
    "data-last-reviewed-moment",
    "Bot lane tempo break at 18:42"
  );
  await expect(page.getByRole("heading", { name: "Reset with support before dragon fights" })).toBeVisible();
  await expect(page.locator('[data-ui="habit-cue"]')).toContainText("Dragon is spawning");
  await expect(page.locator('[data-ui="habit-action"]')).toContainText("Recall with support");
  await expect(page.locator('[data-ui="habit-success-metric"]')).toContainText(
    "same reset timer"
  );
  await expect(page.locator('[data-ui="last-reviewed-coach-card"]')).toContainText(
    "Bot lane tempo break at 18:42"
  );
  await expect(page.locator('[data-ui="habit-attempt-ledger"]')).toHaveAttribute(
    "data-attempt-statuses",
    "succeeded,repeated,needs_vod"
  );
  await expect(page.locator('[data-ui="habit-attempt"]')).toHaveCount(3);
  await expect(page.locator('[data-ui="habit-attempt"]').nth(0)).toHaveAttribute(
    "data-attempt-status",
    "succeeded"
  );
  await expect(page.locator('[data-ui="habit-attempt"]').nth(1)).toHaveAttribute(
    "data-attempt-status",
    "repeated"
  );
  await expect(page.locator('[data-ui="habit-attempt"]').nth(2)).toHaveAttribute(
    "data-attempt-status",
    "needs_vod"
  );
  await expect(page.locator('[data-ui="pattern-memory-card"]')).toContainText("Active focus");
  await expect(page.locator('[data-ui="recurring-strength"]')).toContainText(
    "Protected slow-push"
  );
  await expect(page.locator('[data-ui="provisional-review-unit-message"]')).toContainText(
    "not charged or consumed"
  );
  await expect(page.locator('[data-ui="provisional-review-unit-message"]')).toHaveAttribute(
    "data-future-credit-mapping",
    "one_review_unit_can_map_to_one_future_selected_window_vod_credit"
  );

  for (const copy of forbiddenFutureCopy) {
    await expect(page.getByText(copy)).toHaveCount(0);
  }
});
