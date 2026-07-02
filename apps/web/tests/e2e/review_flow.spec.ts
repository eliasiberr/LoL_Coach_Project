import { expect, test } from "@playwright/test";

import {
  fixtureBlockedMatchId,
  fixtureMatchIdsByRole,
  fixturePuuid
} from "../../app/review/review-fixtures";

const reviewRoles = ["top", "jungle", "mid", "adc", "support"] as const;

const liveCoachingLanguage = /go (dragon|baron|herald) now|enemy is coming|right now/i;

const timelineTimestampPattern = /^\d{2}:\d{2}-\d{2}:\d{2}$/;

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

test("T-RT3-E2E-003 jungle report puts the mistake timeline first and the Coach Card last", async ({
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

  const timelineBox = await page.locator('[data-ui="review-mistake-timeline"]').boundingBox();
  const contextBox = await page.locator('[data-ui="review-context-notes"]').boundingBox();
  const depthBox = await page.locator('[data-ui="review-depth"]').boundingBox();
  const cardBox = await page.locator('[data-ui="review-coach-card"]').boundingBox();
  expect(timelineBox).not.toBeNull();
  expect(contextBox).not.toBeNull();
  expect(depthBox).not.toBeNull();
  expect(cardBox).not.toBeNull();
  expect(timelineBox?.y ?? 0).toBeLessThan(contextBox?.y ?? 0);
  expect(contextBox?.y ?? 0).toBeLessThan(depthBox?.y ?? 0);
  expect(depthBox?.y ?? 0).toBeLessThan(cardBox?.y ?? 0);

  const lastSectionDataUi = await page.evaluate(() => {
    const main = document.querySelector('[data-ui="review-report-page"]');
    return main?.lastElementChild?.getAttribute("data-ui") ?? null;
  });
  expect(lastSectionDataUi).toBe("review-coach-card");

  const card = page.locator('[data-ui="review-coach-card"]');
  await expect(card.getByText("Game-deciding moment")).toBeVisible();
  await expect(card.locator('[data-ui="review-coach-verdict"]')).toContainText(
    "smite"
  );
  await expect(card.getByText("General improvement habit")).toBeVisible();
  await expect(card.locator('[data-ui="review-next-game-habit"]')).toContainText(
    "next 3 ranked games as jungle"
  );
  await expect(card.locator('[data-ui="review-habit-commit-cta"]')).toHaveAttribute(
    "href",
    "/current-habit"
  );

  const verdictBox = await card.locator('[data-ui="review-coach-verdict"]').boundingBox();
  const positiveBox = await card.locator('[data-ui="review-positive-behavior"]').boundingBox();
  const habitBox = await card.locator('[data-ui="review-next-game-habit"]').boundingBox();
  expect(verdictBox).not.toBeNull();
  expect(positiveBox).not.toBeNull();
  expect(habitBox).not.toBeNull();
  expect(verdictBox?.y ?? 0).toBeLessThan(positiveBox?.y ?? 0);
  expect(positiveBox?.y ?? 0).toBeLessThan(habitBox?.y ?? 0);

  await expect(page.getByText("Fixture mode — sample data")).toBeVisible();
  await expect(page.getByLabel("Riot legal disclaimer")).toContainText(
    "not endorsed by Riot Games"
  );
  await expect(page.locator('[data-ui="review-vod-depth-cta"]')).toHaveAttribute(
    "href",
    "/replay-upload"
  );
  await expect(page.getByText(liveCoachingLanguage)).toHaveCount(0);
});

test("T-RT3-E2E-008 mistake timeline entries stay chronological timestamped and single-selected", async ({
  page
}) => {
  await page.goto(fixtureReportUrl(fixtureMatchIdsByRole.jungle));

  const entries = page.locator('[data-ui="review-timeline-entry"]');
  await expect(entries).toHaveCount(4);
  await expect(page.locator('[data-timeline-entry="true"]')).toHaveCount(4);

  const startMsValues = await entries.evaluateAll((nodes) =>
    nodes.map((node) => Number(node.getAttribute("data-start-ms")))
  );
  expect(startMsValues.length).toBe(4);
  for (let index = 1; index < startMsValues.length; index += 1) {
    expect(startMsValues[index] ?? 0).toBeGreaterThan(startMsValues[index - 1] ?? 0);
  }

  const timestamps = await page
    .locator('[data-ui="review-timeline-timestamp"]')
    .allTextContents();
  expect(timestamps.length).toBe(4);
  for (const timestamp of timestamps) {
    expect(timestamp.trim()).toMatch(timelineTimestampPattern);
  }

  const selectedEntries = page.locator(
    '[data-ui="review-timeline-entry"][data-selected="true"]'
  );
  await expect(selectedEntries).toHaveCount(1);
  await expect(selectedEntries).toHaveAttribute("data-window-type", "objective_setup");
  const gameDecidingTag = page.locator('[data-ui="review-game-deciding-tag"]');
  await expect(gameDecidingTag).toHaveCount(1);
  await expect(gameDecidingTag).toContainText("Game-deciding moment");
  await expect(gameDecidingTag).toHaveAttribute("href", "#review-game-deciding-moment");
  await expect(page.locator("#review-game-deciding-moment")).toHaveCount(1);

  await expect(selectedEntries).toContainText("smite pressure");
  await expect(entries.first()).toContainText("First dragon concession");
  // Model coaching notes are advice: labeled knowledge_based, anchored to the
  // timestamped timeline evidence rendered with them.
  await expect(
    page.locator('[data-ui="review-timeline-support-chip"][data-support-label="knowledge_based"]')
  ).toHaveCount(4);
});

test("T-RT3-E2E-004 knowledge depth sections and card sections expose their support labels", async ({
  page
}) => {
  await page.goto(fixtureReportUrl(fixtureMatchIdsByRole.jungle));

  await page.locator('[data-ui="review-depth"] summary').click();

  await expect(page.locator('[data-ui="review-depth-section"]')).toHaveCount(4);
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

  await expect(page.locator('[data-ui="review-what-happened"]')).toHaveAttribute(
    "data-support-label",
    "timeline_supported"
  );
  await expect(page.locator('[data-ui="review-why-it-mattered"]')).toHaveAttribute(
    "data-support-label",
    "timeline_supported"
  );
  await expect(
    page.locator('[data-ui="review-context-note"][data-note-type="matchup"]')
  ).toHaveAttribute("data-support-label", "knowledge_based");
  await expect(page.locator('[data-ui="review-model-synthesis-status"]')).toHaveAttribute(
    "data-synthesis-schema-version",
    "coach-card-synthesis-v3"
  );
});

test("T-RT3-E2E-005 support fixture report renders support-specific coaching", async ({
  page
}) => {
  await page.goto(fixtureReportUrl(fixtureMatchIdsByRole.support));

  const reportPage = page.locator('[data-ui="review-report-page"]');
  await expect(reportPage).toHaveAttribute("data-role", "support");
  await expect(reportPage).toHaveAttribute("data-rank-band", "gold_platinum_emerald");
  await expect(page.locator('[data-ui="review-coach-verdict"]')).toContainText("river ward");
  await expect(
    page.locator('[data-ui="review-timeline-entry"][data-selected="true"]')
  ).toContainText("ward deadline");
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
  await expect(page.locator('[data-ui="review-mistake-timeline"]')).toHaveCount(0);
  await expect(page.locator('[data-ui="review-coach-verdict"]')).toHaveCount(0);
  await expect(page.locator('[data-ui="review-next-game-habit"]')).toHaveCount(0);
  await expect(page.getByLabel("Riot legal disclaimer")).toContainText(
    "not endorsed by Riot Games"
  );
});
