import { expect, test } from "@playwright/test";

const canonicalAttemptStatuses = [
  "not_observed",
  "succeeded",
  "repeated",
  "unclear",
  "needs_vod"
] as const;

type CurrentHabitApiState = {
  source: string;
  schemaVersion: string;
  canonicalAttemptStatuses: string[];
  habitAttempts: Array<{
    attempt: number;
    status: string;
    detail: string;
  }>;
};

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
  await expect(habit).toHaveAttribute("data-habit-pattern-key", "support_setup_vision_before_objective");
  await expect(habit).toHaveAttribute("data-role", "support");
  await expect(habit).toHaveAttribute("data-rank-band", "gold_platinum_emerald");
  await expect(habit).toHaveAttribute(
    "data-rank-context-source",
    "verified_riot_ranked_tier"
  );
  await expect(habit).toHaveAttribute(
    "data-coaching-depth",
    "moderate_role_pattern_specificity"
  );
  await expect(attempts).toHaveAttribute("data-attempt-statuses", "succeeded,repeated,needs_vod");
  await expect(pageShell).toHaveAttribute("data-state-source", "persistent_beta_fixture");
  await expect(pageShell).toHaveAttribute("data-state-schema-version", "current_habit_state.v1");
  await expect(pageShell).toHaveAttribute(
    "data-canonical-attempt-statuses",
    canonicalAttemptStatuses.join(",")
  );
  await expect(attempts).toHaveAttribute("data-state-source", "persistent_beta_fixture");
  await expect(attempts).toHaveAttribute(
    "data-canonical-attempt-statuses",
    canonicalAttemptStatuses.join(",")
  );
  await expect(memory).toHaveAttribute("data-broader-dashboard", "absent");
  await expect(page.locator('[data-ui="current-habit-role-rank-depth"]')).toHaveAttribute(
    "data-placement-state",
    "below_primary_current_habit"
  );
  await expect(page.locator('[data-ui="current-habit-role-coverage-example"]')).toHaveCount(5);
  await expect(page.locator('[data-ui="current-habit-rank-calibration-state"]')).toHaveCount(6);
  for (const role of ["top", "jungle", "mid", "adc", "support"]) {
    await expect(
      page.locator(`[data-ui="current-habit-role-coverage-example"][data-role="${role}"]`)
    ).toHaveCount(1);
  }
  for (const rankContextSource of [
    "verified_riot_ranked_tier",
    "unknown",
    "user_declared_unverified"
  ]) {
    await expect(
      page.locator(
        `[data-ui="current-habit-rank-calibration-state"][data-rank-context-source="${rankContextSource}"]`
      )
    ).not.toHaveCount(0);
  }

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

test("T-L4-UT-128 T-L0-UT-146 habit attempt slots render the canonical persisted fixture statuses", async ({
  page,
  request
}) => {
  const statusSeed = canonicalAttemptStatuses.join(",");
  const apiResponse = await request.get(`/api/current-habit?attempt_statuses=${statusSeed}`);
  expect(apiResponse.ok()).toBe(true);
  const apiState = (await apiResponse.json()) as CurrentHabitApiState;

  expect(apiState.source).toBe("persistent_beta_fixture");
  expect(apiState.schemaVersion).toBe("current_habit_state.v1");
  expect(apiState.canonicalAttemptStatuses).toEqual([...canonicalAttemptStatuses]);
  expect(apiState.habitAttempts.map((attempt) => attempt.status)).toEqual([
    ...canonicalAttemptStatuses
  ]);

  await page.goto(`/current-habit?attempt_statuses=${statusSeed}`);

  const attempts = page.locator('[data-ui="habit-attempt"]');
  const attemptLedger = page.locator('[data-ui="habit-attempt-ledger"]');
  await expect(page.locator('[data-ui="habit-attempt-ledger"]')).toHaveAttribute(
    "data-canonical-attempt-statuses",
    apiState.canonicalAttemptStatuses.join(",")
  );
  await expect(attemptLedger).toHaveAttribute(
    "data-attempt-statuses",
    apiState.habitAttempts.map((attempt) => attempt.status).join(",")
  );
  await expect(attempts).toHaveCount(apiState.habitAttempts.length);

  for (const [index, attempt] of apiState.habitAttempts.entries()) {
    await expect(attempts.nth(index)).toHaveAttribute(
      "data-attempt-number",
      String(attempt.attempt)
    );
    await expect(attempts.nth(index)).toHaveAttribute("data-attempt-status", attempt.status);
    await expect(attempts.nth(index)).toHaveAttribute(
      "data-beta-event-source",
      "habit_attempts"
    );
    await expect(attempts.nth(index)).toHaveAttribute(
      "data-beta-metric-key",
      `habit_attempt_${attempt.status}`
    );
    await expect(attempts.nth(index)).toContainText(attempt.detail);
  }

  await expect(attemptLedger).toContainText("Timeline support was not enough to judge");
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
