import { expect, test } from "@playwright/test";

const forbiddenVisibleCopy = [
  /upgrade/i,
  /pricing/i,
  /paywall/i,
  /stripe/i,
  /billing/i,
  /buy VOD credits/i
];

const forbiddenFutureSurfaces = [
  '[data-ui="upgrade-prompt"]',
  '[data-ui="locked-preview"]',
  '[data-ui="locked-section-preview"]',
  '[data-ui="billing-placeholder"]',
  '[data-ui="layer25b-packaging"]',
  '[data-ui="layer35-packaging"]',
  '[data-ui="vod-credit-ledger"]'
];

test("T-L2.5-UT-014 T-L2.5-E2E-001 internal entitlement scaffold keeps the useful Coach Card first", async ({
  page
}) => {
  await page.goto("/");

  const pageShell = page.locator('[data-ui="coach-card-page"]');
  const coachCard = page.locator('[data-ui="coach-card"]');
  const currentHabit = page.locator('[data-ui="current-habit-shell"]');

  await expect(coachCard).toBeVisible();
  await expect(coachCard).toContainText("Bot lane tempo break");
  await expect(coachCard).toContainText("You stayed for one extra wave");
  await expect(coachCard).toContainText("Positive behavior");
  await expect(coachCard).toContainText("timeline_supported");
  await expect(currentHabit).toBeVisible();

  await expect(pageShell).toHaveAttribute(
    "data-entitlement-surface",
    "layer_2_5_internal_entitlement_scaffold"
  );
  await expect(pageShell).toHaveAttribute("data-free-coach-card", "available");
  await expect(pageShell).toHaveAttribute("data-core-depth", "internal_only");
  await expect(pageShell).toHaveAttribute(
    "data-vod-depth",
    "disabled_until_real_render_states"
  );
  await expect(pageShell).toHaveAttribute("data-billing-enforcement", "not_started");
  await expect(pageShell).toHaveAttribute("data-review-unit-ledger", "not_started");
  await expect(pageShell).toHaveAttribute("data-review-unit-state", "private_beta_placeholder");
  await expect(pageShell).toHaveAttribute("data-provisional-review-units", "1");
  await expect(pageShell).toHaveAttribute("data-missing-evidence-copy-state", "copy_only");
  await expect(pageShell).toHaveAttribute(
    "data-locked-section-preview-state",
    "absent_until_layer_3_5"
  );
  await expect(pageShell).toHaveAttribute(
    "data-public-packaging-state",
    "deferred_until_real_states"
  );
  await expect(pageShell).toHaveAttribute("data-billing-placeholder-state", "not_started");
  await expect(pageShell).toHaveAttribute("data-visible-upgrade-prompt", "false");
});

test("T-L2.5-UX-018 T-L2.5-UX-027 provisional review units stay private-beta placeholders", async ({
  page
}) => {
  await page.goto("/");

  const reviewUnitMessage = page.locator('[data-ui="provisional-review-unit-message"]');

  await expect(reviewUnitMessage).toBeVisible();
  await expect(reviewUnitMessage).toHaveAttribute("data-review-unit-state", "private_beta_placeholder");
  await expect(reviewUnitMessage).toHaveAttribute("data-provisional-review-units", "1");
  await expect(reviewUnitMessage).toHaveAttribute(
    "data-review-unit-consumption",
    "only_after_user_accepts_usable_partial"
  );
  await expect(reviewUnitMessage).toHaveAttribute(
    "data-future-credit-mapping",
    "one_review_unit_can_map_to_one_future_selected_window_vod_credit"
  );
  await expect(reviewUnitMessage).toContainText("Private beta review unit");
  await expect(reviewUnitMessage).toContainText("failures restore it automatically");
  await expect(reviewUnitMessage).toContainText("partial or limited usable reviews ask");

  await expect(
    page.getByText(/checkout|subscribe|payment|stripe|billing|pricing|buy VOD/i)
  ).toHaveCount(0);
});

test("T-L2.5-UX-016 T-L2.5-UX-026 missing-evidence copy is plain and state-backed", async ({
  page
}) => {
  await page.goto("/");

  const copy = page.locator('[data-ui="missing-evidence-copy"]');

  await expect(copy).toBeVisible();
  await expect(copy).toHaveAttribute("data-support-label", "limited_data");
  await expect(copy).toHaveAttribute("data-missing-evidence-copy-state", "copy_only");
  await expect(copy).toHaveAttribute(
    "data-locked-section-preview-state",
    "absent_until_layer_3_5"
  );
  await expect(copy).toHaveAttribute(
    "data-public-packaging-state",
    "deferred_until_real_states"
  );
  await expect(copy).toHaveAttribute("data-billing-placeholder-state", "not_started");
  await expect(copy).toContainText("Timeline data alone cannot judge wave state");
  await expect(copy).toContainText("spacing or target selection");
  await expect(copy).toContainText("uploaded player-POV evidence");

  for (const visibleCopy of forbiddenVisibleCopy) {
    await expect(copy.getByText(visibleCopy)).toHaveCount(0);
  }
});

test("T-L2.5-UX-019 visible upgrade prompts wait for a useful Coach Card and real VOD states", async ({
  page
}) => {
  await page.goto("/");

  await expect(page.locator('[data-ui="coach-card"]')).toBeVisible();
  await expect(page.locator('[data-ui="primary-next-game-habit"]')).toBeVisible();
  await expect(page.locator('[data-ui="positive-behavior"]')).toBeVisible();
  await expect(page.locator('[data-ui="coach-card-page"]')).toHaveAttribute(
    "data-visible-upgrade-prompt",
    "false"
  );

  for (const copy of forbiddenVisibleCopy) {
    await expect(page.getByText(copy)).toHaveCount(0);
  }

  for (const selector of forbiddenFutureSurfaces) {
    await expect(page.locator(selector)).toHaveCount(0);
  }
});

test("T-L2.5-UX-020 Layer 2.5b packaging stays absent until Layer 3.5 VOD proof exists", async ({
  page
}) => {
  await page.goto("/");

  const currentHabit = page.locator('[data-ui="current-habit-shell"]');

  await expect(page.locator('[data-ui="coach-card-page"]')).toHaveAttribute(
    "data-layer25b-packaging-visible",
    "false"
  );
  await expect(currentHabit).toHaveAttribute(
    "data-habit-continuity",
    "report_embedded_only_until_layer_4"
  );
  await expect(currentHabit).toHaveAttribute("data-persistent-attempts", "not_started");
  await expect(page.getByText(/attempt 1|attempt 2|attempt 3/i)).toHaveCount(0);

  for (const selector of forbiddenFutureSurfaces) {
    await expect(page.locator(selector)).toHaveCount(0);
  }
});

test("T-L2.5-UX-017 T-L2.5-SEC-001 T-L2.5-SEC-002 future package surfaces stay absent", async ({
  page
}) => {
  await page.goto("/");

  await expect(page.locator('[data-ui="missing-evidence-copy"]')).toBeVisible();
  await expect(page.locator('[data-ui="coach-card-page"]')).toHaveAttribute(
    "data-billing-placeholder-state",
    "not_started"
  );

  for (const selector of forbiddenFutureSurfaces) {
    await expect(page.locator(selector)).toHaveCount(0);
  }

  for (const copy of forbiddenVisibleCopy) {
    await expect(page.getByText(copy)).toHaveCount(0);
  }
});
