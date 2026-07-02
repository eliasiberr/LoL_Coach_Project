import { expect, test } from "@playwright/test";

import {
  fixtureBlockedMatchId,
  fixtureMatchIdsByRole,
  fixturePuuid
} from "../../app/review/review-fixtures";

const reviewRoles = ["top", "jungle", "mid", "adc", "support"] as const;

const liveCoachingLanguage = /go (dragon|baron|herald) now|enemy is coming|right now/i;

function fixtureReportUrl(matchId: string): string {
  return `/review/report?puuid=${fixturePuuid}&platform=na1&matchId=${matchId}`;
}

test("T-RT3-E2E-001 review lookup page keeps manual preview labels and promises nothing durable", async ({
  page
}) => {
  await page.goto("/review");

  await expect(page.getByRole("heading", { name: "Manual Riot ID lookup preview" })).toBeVisible();
  await expect(page.getByText("Unverified preview")).toBeVisible();
  await expect(page.locator('[data-ui="review-preview-limits"]')).toContainText(
    "does not create durable memory"
  );
  await expect(page.locator('[data-ui="review-preview-limits"]')).toContainText(
    "does not verify account ownership"
  );
  await expect(page.locator('[data-ui="review-lookup-form"]')).toBeVisible();
  await expect(page.getByText(/not endorsed by Riot Games/i)).toBeVisible();
  await expect(page.getByText("Fixture mode — sample data")).toBeVisible();

  await expect(page.getByText(/connect riot account/i)).toHaveCount(0);
  await expect(page.getByText(/live coaching/i)).toHaveCount(0);
  await expect(page.getByText(/dashboard/i)).toHaveCount(0);
  await expect(page.getByText(/durable memory unlocked/i)).toHaveCount(0);
});

test("T-RT3-E2E-002 fixture lookup shows five matches covering all five roles and links to reports", async ({
  page
}) => {
  await page.goto("/review");

  await page.locator('[data-ui="review-game-name-input"]').fill("FixturePlayer");
  await page.locator('[data-ui="review-tag-line-input"]').fill("NA1");
  await page.locator('[data-ui="review-platform-select"]').selectOption("na1");
  await page.locator('[data-ui="review-lookup-submit"]').click();

  const picker = page.locator('[data-ui="review-match-picker"]');
  await expect(picker).toBeVisible({ timeout: 20_000 });
  await expect(picker).toHaveAttribute("data-match-count", "5");
  await expect(page.locator('[data-ui="review-match-option"]')).toHaveCount(5);
  for (const role of reviewRoles) {
    await expect(
      page.locator(`[data-ui="review-match-option"][data-role="${role}"]`)
    ).toHaveCount(1);
  }

  await page
    .locator(`[data-ui="review-match-option"][data-role="support"]`)
    .click();
  await expect(page).toHaveURL(/\/review\/report\?/, { timeout: 30_000 });
  await expect(page.locator('[data-ui="review-report-page"]')).toHaveAttribute(
    "data-role",
    "support"
  );
});

test("T-RT3-E2E-003 jungle fixture report leads verdict-to-habit before depth with honest badges", async ({
  page
}) => {
  await page.goto(fixtureReportUrl(fixtureMatchIdsByRole.jungle));

  const reportPage = page.locator('[data-ui="review-report-page"]');
  await expect(reportPage).toHaveAttribute("data-review-report", "true");
  await expect(reportPage).toHaveAttribute("data-role", "jungle");
  await expect(reportPage).toHaveAttribute("data-rank-band", "gold_platinum_emerald");
  await expect(reportPage).toHaveAttribute("data-rank-context-source", "test_fixture");
  await expect(reportPage).toHaveAttribute("data-model-synthesis-status", "model_synthesized");

  await expect(page.locator('[data-ui="review-role-badge"]')).toHaveAttribute(
    "data-role",
    "jungle"
  );
  await expect(page.locator('[data-ui="review-rank-badge"]')).toHaveAttribute(
    "data-rank-band",
    "gold_platinum_emerald"
  );
  await expect(page.locator('[data-ui="review-rank-context-badge"]')).toContainText(
    "Test fixture rank"
  );

  const verdictBox = await page.locator('[data-ui="review-coach-verdict"]').boundingBox();
  const habitBox = await page.locator('[data-ui="review-next-game-habit"]').boundingBox();
  const momentBox = await page.locator('[data-ui="review-reviewed-moment"]').boundingBox();
  const depthBox = await page.locator('[data-ui="review-depth"]').boundingBox();
  expect(verdictBox).not.toBeNull();
  expect(habitBox).not.toBeNull();
  expect(momentBox).not.toBeNull();
  expect(depthBox).not.toBeNull();
  expect(verdictBox?.y ?? 0).toBeLessThan(habitBox?.y ?? 0);
  expect(habitBox?.y ?? 0).toBeLessThan(momentBox?.y ?? 0);
  expect(momentBox?.y ?? 0).toBeLessThan(depthBox?.y ?? 0);

  await expect(page.getByText("Fixture mode — sample data")).toBeVisible();
  await expect(page.getByLabel("Riot legal disclaimer")).toContainText(
    "not endorsed by Riot Games"
  );
  await expect(page.locator('[data-ui="review-vod-depth-cta"]')).toHaveAttribute(
    "href",
    "/replay-upload"
  );
  await expect(page.locator('[data-ui="review-habit-commit-cta"]')).toHaveAttribute(
    "href",
    "/current-habit"
  );
  await expect(page.getByText(liveCoachingLanguage)).toHaveCount(0);
});

test("T-RT3-E2E-004 depth sections expose per-section support labels including knowledge_based", async ({
  page
}) => {
  await page.goto(fixtureReportUrl(fixtureMatchIdsByRole.jungle));

  await page.locator('[data-ui="review-depth"] summary').click();

  for (const knowledgeSectionKey of [
    "matchup_guidance",
    "build_guidance",
    "phase_guidance",
    "knowledge_based_notes"
  ]) {
    const section = page.locator(
      `[data-ui="review-depth-section"][data-section-key="${knowledgeSectionKey}"]`
    );
    await expect(section).toHaveAttribute("data-support-label", "knowledge_based");
    await expect(section.locator('[data-ui="review-depth-visible-limit"]')).toContainText(
      "general role/rank guidance"
    );
  }
  await expect(
    page.locator('[data-ui="review-depth-section"][data-section-key="what_happened"]')
  ).toHaveAttribute("data-support-label", "timeline_supported");
  await expect(
    page.locator('[data-ui="review-context-note"][data-note-type="matchup"]')
  ).toHaveAttribute("data-support-label", "knowledge_based");
});

test("T-RT3-E2E-005 support fixture report renders support-specific coaching", async ({
  page
}) => {
  await page.goto(fixtureReportUrl(fixtureMatchIdsByRole.support));

  const reportPage = page.locator('[data-ui="review-report-page"]');
  await expect(reportPage).toHaveAttribute("data-role", "support");
  await expect(reportPage).toHaveAttribute("data-rank-band", "gold_platinum_emerald");
  await expect(page.locator('[data-ui="review-coach-verdict"]')).toContainText("river ward");
  await expect(page.locator('[data-ui="review-next-game-habit"]')).toContainText(
    "next 3 ranked games as support"
  );
  await expect(page.locator('[data-ui="review-next-game-habit"]')).toContainText(
    "45 seconds before dragon"
  );
  await expect(page.locator('[data-ui="review-coach-card"]')).toHaveAttribute(
    "data-habit-pattern-key",
    "support_setup_vision_before_objective"
  );
  await expect(page.getByText(liveCoachingLanguage)).toHaveCount(0);
});

test("T-RT3-E2E-006 home page offers one prominent CTA into the live review flow", async ({
  page
}) => {
  await page.goto("/");

  const cta = page.locator('[data-ui="start-live-review-cta"]');
  await expect(cta).toBeVisible();
  await expect(cta).toContainText("realistic sample");
  await expect(page.locator('[data-ui="start-live-review-link"]')).toHaveAttribute(
    "href",
    "/review"
  );

  await page.locator('[data-ui="start-live-review-link"]').click();
  await expect(page).toHaveURL(/\/review$/);
  await expect(page.getByRole("heading", { name: "Manual Riot ID lookup preview" })).toBeVisible();
});

test("T-RT3-E2E-007 blocked fixture report shows honest quality checks and no card", async ({
  page
}) => {
  await page.goto(fixtureReportUrl(fixtureBlockedMatchId));

  const reportPage = page.locator('[data-ui="review-report-page"]');
  await expect(reportPage).toHaveAttribute("data-coach-card-published", "false");
  await expect(page.locator('[data-ui="review-report-blocked"]')).toBeVisible();
  await expect(page.locator('[data-ui="review-quality-check"]')).toHaveCount(2);
  await expect(
    page.locator('[data-ui="review-quality-check"][data-error-code="insufficient_timeline_evidence"]')
  ).toContainText("did not contain enough usable events");
  await expect(page.locator('[data-ui="review-retry-actions"]')).toContainText(
    "reimport_match_timeline"
  );

  await expect(page.locator('[data-ui="review-coach-card"]')).toHaveCount(0);
  await expect(page.locator('[data-ui="review-coach-verdict"]')).toHaveCount(0);
  await expect(page.locator('[data-ui="review-next-game-habit"]')).toHaveCount(0);
  await expect(page.getByLabel("Riot legal disclaimer")).toContainText(
    "not endorsed by Riot Games"
  );
});
