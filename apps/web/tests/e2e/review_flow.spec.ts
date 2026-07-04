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

  // Both ranked queues are listed and labeled per match.
  await expect(
    page.locator('[data-ui="review-match-option"][data-role="top"] [data-ui="review-match-queue"]')
  ).toContainText("Ranked Flex");
  await expect(
    page.locator(
      '[data-ui="review-match-option"][data-role="support"] [data-ui="review-match-queue"]'
    )
  ).toContainText("Ranked Solo/Duo");

  // Victories render with the win class (blue), defeats with the loss class (red).
  await expect(
    page.locator('[data-ui="review-match-option"][data-role="top"] [data-ui="review-match-result"]')
  ).toHaveClass(/rr-win/);
  await expect(
    page.locator(
      '[data-ui="review-match-option"][data-role="support"] [data-ui="review-match-result"]'
    )
  ).toHaveClass(/rr-loss/);

  // Every match option carries its KDA and CS statline.
  await expect(page.locator('[data-ui="review-match-kda"]')).toHaveCount(5);
  const supportStatline = page.locator(
    '[data-ui="review-match-option"][data-role="support"] [data-ui="review-match-kda"]'
  );
  await expect(supportStatline).toContainText("0 / 4 / 12");
  await expect(supportStatline).toContainText("27 CS");

  // Picking a match opens the depth dialog instead of navigating directly.
  await page
    .locator(`[data-ui="review-match-option"][data-role="support"]`)
    .click();
  const dialog = page.locator('[data-ui="review-depth-dialog"]');
  await expect(dialog).toBeVisible();
  await expect(dialog.locator('[data-ui="review-depth-dialog-match"]')).toContainText(
    "Thresh"
  );
  await dialog.locator('[data-ui="review-depth-general"]').click();
  await expect(page).toHaveURL(/\/review\/report\?.*depth=general/, { timeout: 30_000 });
  await expect(page.locator('[data-ui="review-report-page"]')).toHaveAttribute(
    "data-role",
    "support"
  );
});

test("T-RT3-E2E-011 match picker dialog offers general overview and in-depth VOD review", async ({
  page
}) => {
  await page.goto("/review");
  await page.locator('[data-ui="review-game-name-input"]').fill("FixturePlayer");
  await page.locator('[data-ui="review-tag-line-input"]').fill("NA1");
  await page.locator('[data-ui="review-lookup-submit"]').click();
  await expect(page.locator('[data-ui="review-match-picker"]')).toBeVisible({
    timeout: 20_000
  });

  await page.locator('[data-ui="review-match-option"][data-role="jungle"]').click();
  const dialog = page.locator('[data-ui="review-depth-dialog"]');
  await expect(dialog).toBeVisible();

  const general = dialog.locator('[data-ui="review-depth-general"]');
  await expect(general).toContainText("General overview");
  await expect(general).toContainText("All plans");
  await expect(general).toHaveAttribute("href", /depth=general/);

  const deep = dialog.locator('[data-ui="review-depth-deep"]');
  await expect(deep).toContainText("full VOD review");
  await expect(deep).toContainText("Premium");
  await expect(deep).toHaveAttribute("href", /depth=deep/);
  await expect(deep).toHaveAttribute("href", /champion=Vi/);

  // Cancel closes the dialog without navigating.
  await dialog.locator('[data-ui="review-depth-close"]').click();
  await expect(dialog).toHaveCount(0);
  await expect(page).toHaveURL(/\/review$/);
});

test("T-RT3-E2E-012 in-depth report renders the VOD tier: depth badge, replay review, vod evidence", async ({
  page
}) => {
  await page.goto(`${fixtureReportUrl(fixtureMatchIdsByRole.support)}&depth=deep`);

  const reportPage = page.locator('[data-ui="review-report-page"]');
  await expect(reportPage).toHaveAttribute("data-analysis-depth", "deep");
  await expect(page.locator('[data-ui="review-depth-badge"]')).toContainText(
    "full VOD review"
  );

  // The dedicated replay review section renders watched moments in full depth.
  const replaySection = page.locator('[data-ui="review-replay-review"]');
  await expect(replaySection).toBeVisible();
  const moments = page.locator('[data-ui="review-replay-moment"]');
  await expect(moments).toHaveCount(3);
  const firstMoment = moments.first();
  await expect(firstMoment.locator('[data-ui="review-replay-timestamp"]')).toContainText(
    "7:51"
  );
  await expect(firstMoment.locator('[data-ui="review-replay-shows"]')).toContainText(
    "minimap"
  );
  await expect(firstMoment.locator('[data-ui="review-replay-better"]')).toBeVisible();
  await expect(firstMoment.locator('[data-ui="review-replay-payoff"]')).toBeVisible();

  // VOD evidence still shows in the minute sheet, and the PDF keeps the tier.
  await expect(page.locator('[data-ui="review-vod-verified"]').first()).toBeVisible();
  await expect(page.locator('[data-ui="review-download-pdf"]')).toHaveAttribute(
    "href",
    /depth=deep/
  );
});

test("T-RT3-E2E-013 general overview strips the VOD review from the same match", async ({
  page
}) => {
  await page.goto(`${fixtureReportUrl(fixtureMatchIdsByRole.support)}&depth=general`);

  const reportPage = page.locator('[data-ui="review-report-page"]');
  await expect(reportPage).toHaveAttribute("data-analysis-depth", "general");
  await expect(page.locator('[data-ui="review-depth-badge"]')).toContainText(
    "General overview"
  );

  // The report itself still renders in full — minus every VOD surface.
  await expect(page.locator('[data-ui="review-minute-sheet"]')).toBeVisible();
  await expect(page.locator('[data-ui="review-replay-review"]')).toHaveCount(0);
  await expect(page.locator('[data-ui="review-vod-verified"]')).toHaveCount(0);
  await expect(page.locator('[data-ui="review-vod-fact-tag"]')).toHaveCount(0);
});

test("T-RT3-E2E-003 report reads chronologically: header, verdict, minute sheet, then overall summary", async ({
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

  const headerBox = await page.locator('[data-ui="review-report-header"]').boundingBox();
  const verdictBox = await page.locator('[data-ui="review-coach-verdict"]').boundingBox();
  const sheetBox = await page.locator('[data-ui="review-minute-sheet"]').boundingBox();
  const overallBox = await page.locator('[data-ui="review-coach-card"]').boundingBox();
  expect(headerBox).not.toBeNull();
  expect(verdictBox).not.toBeNull();
  expect(sheetBox).not.toBeNull();
  expect(overallBox).not.toBeNull();
  expect(headerBox?.y ?? 0).toBeLessThan(verdictBox?.y ?? 0);
  expect(verdictBox?.y ?? 0).toBeLessThan(sheetBox?.y ?? 0);
  expect(sheetBox?.y ?? 0).toBeLessThan(overallBox?.y ?? 0);

  const overall = page.locator('[data-ui="review-coach-card"]');
  await expect(overall.locator('[data-ui="review-game-deciding-moment"]')).toBeVisible();
  await expect(page.locator('[data-ui="review-coach-verdict"]')).toContainText("raptors");
  await expect(overall.locator('[data-ui="review-next-game-habit"]')).toContainText(
    "next 3 ranked games as jungle"
  );
  await expect(overall.locator('[data-ui="review-habit-commit-cta"]')).toHaveAttribute(
    "href",
    "/current-habit"
  );
  await expect(overall.locator('[data-ui="review-top-priorities"]')).toBeVisible();
  await expect(overall.locator('[data-ui="review-priority"]')).toHaveCount(3);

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

test("T-RT3-E2E-008 minute sheet covers the game chronologically from 0:00 with facts and notes", async ({
  page
}) => {
  await page.goto(fixtureReportUrl(fixtureMatchIdsByRole.support));

  const sheet = page.locator('[data-ui="review-minute-sheet"]');
  await expect(sheet).toBeVisible();

  // The support fixture opens with a coached minute 0 — feedback starts at 0:00.
  const rows = page.locator('[data-ui="review-minute-row"]');
  await expect(rows.first()).toHaveAttribute("data-minute", "0");

  const minuteValues = await rows.evaluateAll((nodes) =>
    nodes.map((node) => Number(node.getAttribute("data-minute")))
  );
  expect(minuteValues.length).toBeGreaterThanOrEqual(15);
  for (let index = 1; index < minuteValues.length; index += 1) {
    expect(minuteValues[index] ?? 0).toBeGreaterThan(minuteValues[index - 1] ?? 0);
  }

  // Coaching notes carry observation + deep why/instead/payoff coaching, tagged by severity.
  const notes = page.locator('[data-ui="review-minute-note"]');
  expect(await notes.count()).toBeGreaterThanOrEqual(15);
  await expect(
    page.locator('[data-ui="review-minute-note"][data-severity="critical"]').first()
  ).toBeVisible();
  await expect(
    page.locator('[data-ui="review-minute-note"][data-severity="good"]').first()
  ).toBeVisible();

  // Flagged notes explain the mistake in full: why it matters, the better play,
  // and the outcome it buys — each anchored to an exact timestamp.
  expect(await page.locator('[data-ui="review-note-timestamp"]').count()).toBeGreaterThanOrEqual(
    15
  );
  expect(await page.locator('[data-ui="review-note-why"]').count()).toBeGreaterThanOrEqual(10);
  expect(
    await page.locator('[data-ui="review-note-better-play"]').count()
  ).toBeGreaterThanOrEqual(10);
  expect(await page.locator('[data-ui="review-note-payoff"]').count()).toBeGreaterThanOrEqual(10);
  const criticalNote = page
    .locator('[data-ui="review-minute-note"][data-severity="critical"]')
    .first();
  await expect(criticalNote.locator('[data-ui="review-note-why"]')).toContainText(
    "Why it matters"
  );
  await expect(criticalNote.locator('[data-ui="review-note-better-play"]')).toContainText(
    "Do this instead"
  );

  // Deterministic timeline facts render beneath the notes.
  expect(await page.locator('[data-ui="review-minute-fact"]').count()).toBeGreaterThanOrEqual(
    10
  );

  // VOD-verified evidence renders with its chip and per-fact tag.
  await expect(page.locator('[data-ui="review-vod-verified"]').first()).toBeVisible();
  await expect(page.locator('[data-ui="review-vod-fact-tag"]').first()).toContainText(
    "seen on replay"
  );

  // Exactly one game-deciding stretch, linking to the full breakdown.
  const decidingTag = page.locator('[data-ui="review-game-deciding-tag"]');
  await expect(decidingTag).toHaveCount(1);
  await expect(decidingTag.locator("a")).toHaveAttribute(
    "href",
    "#review-game-deciding-moment"
  );
  await expect(page.locator("#review-game-deciding-moment")).toHaveCount(1);
});

test("T-RT3-E2E-004 general-guidance sections stay labeled and receipts expose the honesty trail", async ({
  page
}) => {
  await page.goto(fixtureReportUrl(fixtureMatchIdsByRole.jungle));

  await expect(page.locator('[data-ui="review-matchup-guidance"]')).toHaveAttribute(
    "data-support-label",
    "knowledge_based"
  );
  await expect(page.locator('[data-ui="review-matchup-guidance"]')).toContainText(
    "general guidance"
  );
  await expect(page.locator('[data-ui="review-build-guidance"]')).toHaveAttribute(
    "data-support-label",
    "knowledge_based"
  );

  await page.locator('[data-ui="review-receipts"] summary').click();
  await expect(page.locator('[data-ui="review-model-synthesis-status"]')).toHaveAttribute(
    "data-synthesis-schema-version",
    "coach-card-synthesis-v5"
  );
  await expect(
    page.locator('[data-ui="review-context-note"][data-note-type="matchup"]')
  ).toHaveAttribute("data-support-label", "knowledge_based");
  await expect(page.locator('[data-ui="review-known-inferred-unknown"]')).toBeVisible();
  await expect(page.locator('[data-ui="review-data-receipt"]')).toContainText(
    "Evidence missing"
  );
  await expect(page.locator('[data-ui="review-post-game-note"]')).toContainText(
    "Post-game review only"
  );
});

test("T-RT3-E2E-005 support fixture report renders support-specific coaching depth", async ({
  page
}) => {
  await page.goto(fixtureReportUrl(fixtureMatchIdsByRole.support));

  const reportPage = page.locator('[data-ui="review-report-page"]');
  await expect(reportPage).toHaveAttribute("data-role", "support");
  await expect(reportPage).toHaveAttribute("data-rank-band", "gold_platinum_emerald");

  await expect(page.locator('[data-ui="review-coach-verdict"]')).toContainText("dragon");
  await expect(page.locator('[data-ui="review-role-review"]')).toContainText("Roam timers");
  await expect(page.locator('[data-ui="review-role-review"]')).toContainText("ward cadence");

  // The laning review teaches the actual matchup: dynamic, game plan, judgment, fix.
  const laningReview = page.locator('[data-ui="review-laning-review"]');
  await expect(laningReview).toContainText("hook");
  await expect(laningReview.locator('[data-ui="review-laning-matchup"]')).toContainText(
    "Blitzcrank"
  );
  await expect(laningReview.locator('[data-ui="review-laning-plan"]')).toContainText(
    "The game plan"
  );
  await expect(laningReview.locator('[data-ui="review-laning-played"]')).toContainText(
    "How you played it"
  );
  await expect(laningReview.locator('[data-ui="review-laning-fix"]')).toBeVisible();
  await expect(page.locator('[data-ui="review-pattern-summary"]')).toContainText(
    "kill participation"
  );
  await expect(page.locator('[data-ui="review-positive-behavior"]')).toBeVisible();
  await expect(page.locator('[data-ui="review-next-game-habit"]')).toContainText(
    "next 3 ranked games as support"
  );
  await expect(page.locator('[data-ui="review-next-game-habit"]')).toContainText(
    "control ward"
  );
  await expect(page.locator('[data-ui="review-coach-card"]')).toHaveAttribute(
    "data-habit-pattern-key",
    "support_setup_vision_before_objective"
  );
  await expect(page.getByText(liveCoachingLanguage)).toHaveCount(0);
});

test("T-RT3-E2E-009 report offers a PDF download that returns a real PDF document", async ({
  page,
  request
}) => {
  await page.goto(fixtureReportUrl(fixtureMatchIdsByRole.support));

  const downloadLink = page.locator('[data-ui="review-download-pdf"]');
  await expect(downloadLink).toBeVisible();
  const href = await downloadLink.getAttribute("href");
  expect(href).toContain("/review/report/pdf?");
  expect(href).toContain(`matchId=${fixtureMatchIdsByRole.support}`);

  const response = await request.get(href ?? "", { timeout: 120_000 });
  expect(response.status()).toBe(200);
  expect(response.headers()["content-type"]).toContain("application/pdf");
  expect(response.headers()["content-disposition"]).toContain(
    `lol-coach-review-${fixtureMatchIdsByRole.support}.pdf`
  );
  const body = await response.body();
  expect(body.subarray(0, 5).toString()).toBe("%PDF-");
  // A full minute-by-minute report is a multi-page document, never a stub.
  expect(body.byteLength).toBeGreaterThan(20_000);
});

test("T-RT3-E2E-010 report PDF route rejects incomplete parameters", async ({ request }) => {
  const response = await request.get("/review/report/pdf?matchId=only-a-match");
  expect(response.status()).toBe(400);
  const payload = await response.json();
  expect(payload.error_code).toBe("missing_review_parameters");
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

test("T-RT3-E2E-007 blocked fixture report shows honest quality checks and no review", async ({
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
  await expect(page.locator('[data-ui="review-minute-sheet"]')).toHaveCount(0);
  await expect(page.locator('[data-ui="review-coach-verdict"]')).toHaveCount(0);
  await expect(page.locator('[data-ui="review-next-game-habit"]')).toHaveCount(0);
  await expect(page.getByLabel("Riot legal disclaimer")).toContainText(
    "not endorsed by Riot Games"
  );
});
