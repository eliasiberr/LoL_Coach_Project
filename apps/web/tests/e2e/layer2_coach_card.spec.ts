import { expect, type Locator, type Page, test } from "@playwright/test";

const reportSelectors = [
  '[data-ui="reviewed-moment"]',
  '[data-ui="coach-verdict"]',
  '[data-ui="primary-next-game-habit"]',
  '[data-ui="positive-behavior"]',
  '[data-ui="support-and-limitations"]'
];

async function expectStartsInViewport(locator: Locator, viewportHeight: number) {
  await expect(locator).toBeVisible();
  const box = await locator.boundingBox();
  expect(box).not.toBeNull();
  expect(box?.y ?? viewportHeight + 1).toBeLessThan(viewportHeight);
}

async function expectReportBeforeSecondaryMaterial(page: Page) {
  const report = page.locator('[data-ui="coach-card-report"]');
  const secondary = page.getByRole("heading", {
    name: "One painful match. One Coach Card. One habit."
  });
  const reportBox = await report.boundingBox();
  const secondaryBox = await secondary.boundingBox();
  expect(reportBox).not.toBeNull();
  expect(secondaryBox).not.toBeNull();
  expect(reportBox?.y ?? 0).toBeLessThan(secondaryBox?.y ?? 0);
}

async function focusedDataUi(page: Page) {
  return page.evaluate(() => document.activeElement?.getAttribute("data-ui"));
}

async function installLcpObserver(page: Page) {
  await page.addInitScript(() => {
    const pageWindow = window as typeof window & { __coachCardLcp?: number };
    if (!("PerformanceObserver" in window)) {
      return;
    }
    const observer = new PerformanceObserver((list) => {
      const entries = list.getEntries();
      const latestEntry = entries[entries.length - 1];
      if (latestEntry) {
        pageWindow.__coachCardLcp = latestEntry.startTime;
      }
    });
    observer.observe({ type: "largest-contentful-paint", buffered: true });
  });
}

async function observedLcp(page: Page) {
  return page.evaluate(() => {
    const pageWindow = window as typeof window & { __coachCardLcp?: number };
    const entries = performance.getEntriesByType("largest-contentful-paint");
    const latestEntry = entries[entries.length - 1];
    return pageWindow.__coachCardLcp ?? latestEntry?.startTime ?? performance.now();
  });
}

for (const viewport of [
  { width: 320, height: 720, testId: "T-L2-UX-086" },
  { width: 768, height: 720, testId: "T-L2-UX-087" },
  { width: 1280, height: 720, testId: "T-L2-UX-088" },
  { width: 1920, height: 900, testId: "T-L2-UX-089" }
] as const) {
  test(`${viewport.testId} Coach Card essentials start in first viewport at ${viewport.width}px`, async ({
    page
  }) => {
    await page.setViewportSize({ width: viewport.width, height: viewport.height });
    await page.goto("/");

    for (const selector of reportSelectors) {
      await expectStartsInViewport(page.locator(selector), viewport.height);
    }
    await expectReportBeforeSecondaryMaterial(page);
    await expect(page.getByText(/upgrade/i)).toHaveCount(0);
    await expect(page.getByText(/dashboard/i)).toHaveCount(0);
  });
}

test("T-L2-UX-081 T-L2-UX-085 Coach Card page leads with verdict habit positive support and limits", async ({
  page
}) => {
  await page.goto("/");

  await expect(page.locator('[data-ui="coach-card-page"]')).toHaveAttribute(
    "aria-label",
    "Coach Card report page"
  );
  await expect(page.locator('[data-ui="coach-card-report"]')).toHaveCount(1);
  await expect(page.locator('[data-ui="coach-card"]')).toHaveCount(1);
  await expect(
    page.locator('[data-ui="coach-card-report"]').getByRole("heading", {
      name: "Support objective setup break"
    })
  ).toBeVisible();
  await expect(page.locator('[data-ui="coach-verdict"]')).toContainText(
    "first river vision"
  );
  await expect(page.locator('[data-ui="primary-next-game-habit"]')).toContainText(
    "next 3 ranked games"
  );
  await expect(page.locator('[data-ui="positive-behavior"]')).toContainText(
    "left base with your lane partner"
  );
  await expect(page.locator('[data-ui="support-and-limitations"]')).toContainText(
    "timeline_supported"
  );
  await expect(page.locator('[data-ui="support-and-limitations"]')).toContainText(
    "Wave state"
  );
  await expect(page.locator('[data-ui="coach-card"]')).toHaveAttribute("data-role", "support");
  await expect(page.locator('[data-ui="coach-card"]')).toHaveAttribute(
    "data-rank-band",
    "gold_platinum_emerald"
  );
  await expect(page.locator('[data-ui="coach-card"]')).toHaveAttribute(
    "data-rank-context-source",
    "verified_riot_ranked_tier"
  );
  await expect(page.locator('[data-ui="coach-card"]')).toHaveAttribute(
    "data-coaching-depth",
    "moderate_role_pattern_specificity"
  );
  await expect(page.locator('[data-ui="coach-card"]')).toHaveAttribute(
    "data-role-taxonomy-key",
    "support_vision_denial_objective_ward_timing"
  );
  await expect(page.locator('[data-ui="coach-card"]')).toHaveAttribute(
    "data-habit-pattern-key",
    "support_setup_vision_before_objective"
  );
  await expectReportBeforeSecondaryMaterial(page);
});

test("T-L2-UX-084 T-L2-IT-024 T-L2-UX-901 habit CTA targets Current Habit shell", async ({
  page
}) => {
  await page.setViewportSize({ width: 390, height: 720 });
  await page.goto("/");

  const habit = page.locator('[data-ui="primary-next-game-habit"]');
  const cta = page.locator('[data-ui="habit-commitment-cta"]');
  const currentHabit = page.locator("#current-habit");
  const coachCard = page.locator('[data-ui="coach-card"]');
  const secondary = page.getByRole("heading", {
    name: "One painful match. One Coach Card. One habit."
  });

  await expectStartsInViewport(habit, 720);
  await expect(cta).toHaveAttribute("href", "/current-habit");
  await expect(currentHabit).toHaveCount(1);
  await expect(currentHabit).toContainText(
    "For the next 3 ranked games as support, 45 seconds before dragon"
  );
  await expect(currentHabit).toHaveAttribute(
    "data-habit-pattern-key",
    "support_setup_vision_before_objective"
  );
  await expect(currentHabit).toHaveAttribute("data-role", "support");
  await expect(currentHabit).toHaveAttribute("data-rank-band", "gold_platinum_emerald");

  const coachCardBox = await coachCard.boundingBox();
  const currentHabitBox = await currentHabit.boundingBox();
  const secondaryBox = await secondary.boundingBox();
  expect(coachCardBox).not.toBeNull();
  expect(currentHabitBox).not.toBeNull();
  expect(secondaryBox).not.toBeNull();
  expect(currentHabitBox?.y ?? 0).toBeGreaterThan(
    (coachCardBox?.y ?? 0) + (coachCardBox?.height ?? 0)
  );
  expect((currentHabitBox?.y ?? 0) + (currentHabitBox?.height ?? 0)).toBeLessThan(
    secondaryBox?.y ?? 0
  );

  await cta.click();
  await expect(page).toHaveURL(/\/current-habit$/);
  await expect(page.locator('[data-ui="current-habit-page"]')).toBeVisible();
  await expect(page.locator('[data-ui="current-habit-shell"]')).toContainText(
    "For the next 3 ranked games as support, 45 seconds before dragon"
  );
});

test("T-L2-IT-024 T-L2-UX-010 Current Habit shell uses report-embedded habit", async ({
  page
}) => {
  await page.goto("/");

  const reportHabit = page.locator('[data-ui="primary-next-game-habit"] .habit-text');
  const currentHabit = page.locator('[data-ui="current-habit-shell"]');

  await expect(currentHabit).toHaveAttribute(
    "data-habit-source",
    "report_embedded_primary_habit"
  );
  await expect(currentHabit).toHaveAttribute("data-persistent-attempts", "not_started");
  await expect(currentHabit).toHaveAttribute("data-habit-id", /report-habit-/);
  await expect(currentHabit).toHaveAttribute(
    "data-habit-pattern-key",
    "support_setup_vision_before_objective"
  );
  await expect(currentHabit).toHaveAttribute(
    "data-coaching-depth",
    "moderate_role_pattern_specificity"
  );
  await expect(currentHabit.locator(".habit-text")).toHaveText(await reportHabit.innerText());
  await expect(page.getByText(/attempt 1|attempt 2|attempt 3/i)).toHaveCount(0);
});

test("T-L2-UX-091 ranked role detail stays below the primary habit without becoming the card", async ({
  page
}) => {
  await page.goto("/");

  const habit = page.locator('[data-ui="primary-next-game-habit"]');
  const positive = page.locator('[data-ui="positive-behavior"]');
  const roleRankDetail = page.locator('[data-ui="role-rank-depth-detail"]');
  const secondary = page.getByRole("heading", {
    name: "One painful match. One Coach Card. One habit."
  });

  await expect(roleRankDetail).toHaveAttribute("data-placement-state", "below_primary_habit_and_positive_behavior");
  await expect(roleRankDetail).toHaveAttribute("data-role", "support");
  await expect(roleRankDetail).toHaveAttribute("data-rank-band", "gold_platinum_emerald");
  await expect(roleRankDetail).toHaveAttribute(
    "data-rank-context-source",
    "verified_riot_ranked_tier"
  );
  await expect(roleRankDetail).toContainText("Replay-world VOD");
  await expect(roleRankDetail).toContainText("not player camera");
  await expect(roleRankDetail.getByText(/player-POV evidence/i)).toHaveCount(0);
  await expect(page.locator('[data-ui="role-coverage-example"]')).toHaveCount(5);
  await expect(page.locator('[data-ui="rank-calibration-state"]')).toHaveCount(6);

  for (const role of ["top", "jungle", "mid", "adc", "support"]) {
    await expect(page.locator(`[data-ui="role-coverage-example"][data-role="${role}"]`)).toHaveCount(1);
  }
  for (const rankContextSource of [
    "verified_riot_ranked_tier",
    "unknown",
    "user_declared_unverified"
  ]) {
    await expect(
      page.locator(`[data-ui="rank-calibration-state"][data-rank-context-source="${rankContextSource}"]`)
    ).not.toHaveCount(0);
  }

  const habitBox = await habit.boundingBox();
  const positiveBox = await positive.boundingBox();
  const roleRankBox = await roleRankDetail.boundingBox();
  const secondaryBox = await secondary.boundingBox();
  expect(habitBox).not.toBeNull();
  expect(positiveBox).not.toBeNull();
  expect(roleRankBox).not.toBeNull();
  expect(secondaryBox).not.toBeNull();
  expect(roleRankBox?.y ?? 0).toBeGreaterThan(habitBox?.y ?? 0);
  expect(roleRankBox?.y ?? 0).toBeGreaterThan(positiveBox?.y ?? 0);
  expect(roleRankBox?.y ?? 0).toBeLessThan(secondaryBox?.y ?? 0);
});

test("T-L2-UX-090 keyboard order reaches Coach Card essentials before secondary shelves", async ({
  page
}) => {
  await page.goto("/");

  for (const expectedDataUi of [
    "coach-verdict",
    "primary-next-game-habit",
    "habit-commitment-cta",
    "positive-behavior",
    "evidence-affordance"
  ]) {
    await page.keyboard.press("Tab");
    expect(await focusedDataUi(page)).toBe(expectedDataUi);
  }

  const secondaryTop = await page
    .getByRole("heading", {
      name: "One painful match. One Coach Card. One habit."
    })
    .boundingBox();
  const focusedTop = await page.locator('[data-ui="evidence-affordance"]').boundingBox();
  expect(focusedTop).not.toBeNull();
  expect(secondaryTop).not.toBeNull();
  expect(focusedTop?.y ?? 0).toBeLessThan(secondaryTop?.y ?? 0);
});

test("T-L2-UX-900 warm report page paints Coach Card essentials within budget", async ({
  page
}) => {
  await installLcpObserver(page);
  await page.goto("/");
  await expect(page.locator('[data-ui="coach-verdict"]')).toBeVisible();
  await expect(page.locator('[data-ui="primary-next-game-habit"]')).toBeVisible();
  await expect(page.locator('[data-ui="positive-behavior"]')).toBeVisible();

  await page.waitForTimeout(100);
  expect(await observedLcp(page)).toBeLessThan(2000);
});
