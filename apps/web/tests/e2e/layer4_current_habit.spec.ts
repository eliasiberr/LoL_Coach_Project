import { expect, test } from "@playwright/test";

const forbiddenLayer4Surfaces = [
  '[data-ui="billing-placeholder"]',
  '[data-ui="coach-chat-thread"]',
  '[data-ui="cross-role-aggregation"]',
  '[data-ui="drill-plan"]',
  '[data-ui="full-strength-pattern-promotion"]',
  '[data-ui="progress-dashboard"]',
  '[data-ui="trend-chart"]',
  '[data-ui="weekly-note"]',
  '[data-ui="native-capture"]',
  '[data-ui="full-game-vod-review"]'
];

test("T-L4-E2E-001 T-L4-UX-015 Current Habit dominates the Layer 4 beta page", async ({
  page
}) => {
  await page.goto("/current-habit");

  const pageShell = page.locator('[data-ui="current-habit-page"]');
  const answer = page.locator('[data-ui="current-habit-answer"]');
  const habit = page.locator('[data-ui="current-habit-shell"]');
  const attempts = page.locator('[data-ui="habit-attempt-ledger"]');
  const memory = page.locator('[data-ui="pattern-memory-card"]');

  await expect(pageShell).toHaveAttribute("data-primary-post-review-destination", "current_habit");
  await expect(answer).toBeVisible();
  await expect(answer).toHaveAttribute("data-post-review-destination", "primary");
  await expect(habit).toHaveAttribute("data-habit-source", "persistent_practice_habit");
  await expect(habit).toHaveAttribute("data-habit-continuity", "layer_4_next_three_ranked_games");
  await expect(habit).toHaveAttribute("data-persistent-attempts", "active_next_three_ranked_games");
  await expect(habit).toHaveAttribute("data-habit-pattern-key", "adc_bad_reset_before_fight");
  await expect(attempts).toHaveAttribute("data-attempt-statuses", "succeeded,repeated,needs_vod");
  await expect(memory).toHaveAttribute("data-broader-dashboard", "absent");

  const answerBox = await answer.boundingBox();
  const habitBox = await habit.boundingBox();
  const attemptsBox = await attempts.boundingBox();
  const memoryBox = await memory.boundingBox();
  expect(answerBox).not.toBeNull();
  expect(habitBox).not.toBeNull();
  expect(attemptsBox).not.toBeNull();
  expect(memoryBox).not.toBeNull();
  expect(answerBox?.y ?? 0).toBeLessThan(habitBox?.y ?? 0);
  expect(habitBox?.y ?? 0).toBeLessThan(attemptsBox?.y ?? 0);
  expect(attemptsBox?.y ?? 0).toBeLessThan(memoryBox?.y ?? 0);

  for (const selector of forbiddenLayer4Surfaces) {
    await expect(page.locator(selector)).toHaveCount(0);
  }
});

test("T-L4-UX-022 Coach Card routes post-review commitment to Current Habit", async ({
  page
}) => {
  await page.goto("/");

  const commitmentCta = page.locator('[data-ui="habit-commitment-cta"]');
  await expect(commitmentCta).toHaveAttribute("href", "/current-habit");
  await commitmentCta.click();

  await expect(page).toHaveURL(/\/current-habit$/);
  await expect(page.locator('[data-ui="current-habit-page"]')).toHaveAttribute(
    "data-primary-post-review-destination",
    "current_habit"
  );
  await expect(page.locator('[data-ui="current-habit-shell"]')).toHaveAttribute(
    "data-habit-status",
    "active"
  );
});

test("T-L4-UT-128 habit attempt slots expose only the canonical Layer 4 statuses", async ({
  page
}) => {
  await page.goto("/current-habit");

  const attempts = page.locator('[data-ui="habit-attempt"]');
  await expect(attempts).toHaveCount(3);
  await expect(attempts.nth(0)).toHaveAttribute("data-attempt-number", "1");
  await expect(attempts.nth(0)).toHaveAttribute("data-attempt-status", "succeeded");
  await expect(attempts.nth(1)).toHaveAttribute("data-attempt-number", "2");
  await expect(attempts.nth(1)).toHaveAttribute("data-attempt-status", "repeated");
  await expect(attempts.nth(2)).toHaveAttribute("data-attempt-number", "3");
  await expect(attempts.nth(2)).toHaveAttribute("data-attempt-status", "needs_vod");
  await expect(page.locator('[data-ui="habit-attempt-ledger"]')).toContainText(
    "Timeline suggests the cue appeared"
  );
});

test("T-L4-UT-137 Layer 4 defers broad progress and planning surfaces", async ({
  page
}) => {
  await page.goto("/current-habit");

  await expect(page.locator('[data-ui="current-habit-page"]')).toHaveAttribute(
    "data-primary-post-review-destination",
    "current_habit"
  );
  await expect(page.locator('[data-ui="pattern-memory-card"]')).toHaveAttribute(
    "data-broader-dashboard",
    "absent"
  );

  for (const selector of forbiddenLayer4Surfaces) {
    await expect(page.locator(selector)).toHaveCount(0);
  }
});
