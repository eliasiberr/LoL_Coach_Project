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
  '[data-ui="billing-placeholder"]',
  '[data-ui="vod-credit-ledger"]'
];

const betaFeedbackMetricKeys = [
  "quality_feedback_useful",
  "quality_feedback_wrong",
  "quality_feedback_too_generic",
  "quality_feedback_needs_video",
  "quality_feedback_not_actionable"
];

test("T-L2.5-UT-014 T-L2.5-E2E-001 internal entitlement scaffold keeps the useful Coach Card first", async ({
  page
}) => {
  await page.goto("/");

  const pageShell = page.locator('[data-ui="coach-card-page"]');
  const coachCard = page.locator('[data-ui="coach-card"]');
  const currentHabit = page.locator('[data-ui="current-habit-shell"]');

  await expect(coachCard).toBeVisible();
  await expect(coachCard).toContainText("Support objective setup break");
  await expect(coachCard).toContainText("first river vision");
  await expect(coachCard).toContainText("Positive behavior");
  await expect(coachCard).toContainText("timeline_supported");
  await expect(coachCard).toHaveAttribute("data-role", "support");
  await expect(coachCard).toHaveAttribute("data-rank-band", "gold_platinum_emerald");
  await expect(coachCard).toHaveAttribute(
    "data-coaching-depth",
    "moderate_role_pattern_specificity"
  );
  await expect(currentHabit).toBeVisible();

  await expect(pageShell).toHaveAttribute(
    "data-entitlement-surface",
    "layer_3_5_evidence_gap_packaging"
  );
  await expect(pageShell).toHaveAttribute("data-free-coach-card", "available");
  await expect(pageShell).toHaveAttribute("data-core-depth", "internal_only");
  await expect(pageShell).toHaveAttribute(
    "data-vod-depth",
    "selected_window_visual_confirmation_only"
  );
  await expect(pageShell).toHaveAttribute("data-billing-enforcement", "not_started");
  await expect(pageShell).toHaveAttribute(
    "data-review-unit-ledger",
    "private_beta_hold_release_only"
  );
  await expect(pageShell).toHaveAttribute(
    "data-review-unit-state",
    "private_beta_selected_window_hold"
  );
  await expect(pageShell).toHaveAttribute("data-beta-readiness-report", "required");
  await expect(pageShell).toHaveAttribute(
    "data-beta-second-session-metric-key",
    "second_session_import"
  );
  await expect(pageShell).toHaveAttribute("data-beta-second-session-source", "riot_import_jobs");
  await expect(pageShell).toHaveAttribute("data-provisional-review-units", "1");
  await expect(pageShell).toHaveAttribute(
    "data-missing-evidence-copy-state",
    "state_backed_cta"
  );
  await expect(pageShell).toHaveAttribute(
    "data-locked-section-preview-state",
    "visible_below_complete_card_and_habit"
  );
  await expect(pageShell).toHaveAttribute(
    "data-public-packaging-state",
    "selected_window_visual_confirmation_only"
  );
  await expect(pageShell).toHaveAttribute(
    "data-replay-render-state-proof",
    "success_failure_fallback_limited_data_explained"
  );
  await expect(pageShell).toHaveAttribute(
    "data-public-vod-cta-scope",
    "selected_window_visual_confirmation_only"
  );
  await expect(pageShell).toHaveAttribute("data-billing-placeholder-state", "not_started");
  await expect(pageShell).toHaveAttribute("data-visible-upgrade-prompt", "true");
  await expect(pageShell).toHaveAttribute("data-stripe-checkout-state", "absent");
  await expect(pageShell).toHaveAttribute("data-paid-credit-consumption-state", "absent");
});

test("T-L0-IT-059 T-L0-IT-060 T-L0-IT-061 beta success metric hooks are present on the reviewed-moment loop", async ({
  page
}) => {
  await page.goto("/");

  const coachCard = page.locator('[data-ui="coach-card"]');
  const currentHabit = page.locator('[data-ui="current-habit-shell"]');
  const evidenceGapCtas = page.locator('[data-ui="evidence-gap-cta"]');
  const feedback = page.locator('[data-ui="beta-feedback"]');
  const feedbackOptions = page.locator('[data-ui="beta-feedback-option"]');

  await expect(coachCard).toHaveAttribute("data-beta-event-source", "usage_events");
  await expect(coachCard).toHaveAttribute("data-beta-metric-key", "coach_card_completion");
  await expect(coachCard).toHaveAttribute(
    "data-beta-source-record-id",
    "usage-coach-card-sample"
  );

  await expect(currentHabit).toHaveAttribute("data-beta-event-source", "practice_habits");
  await expect(currentHabit).toHaveAttribute("data-beta-metric-key", "habit_activation");
  await expect(currentHabit).toHaveAttribute(
    "data-beta-source-record-id",
    "practice-habit-sample"
  );

  await expect(evidenceGapCtas.first()).toHaveAttribute(
    "data-beta-event-source",
    "replay_render_jobs"
  );
  await expect(evidenceGapCtas.first()).toHaveAttribute(
    "data-beta-metric-key",
    "selected_window_rofl_render_proof"
  );
  await expect(evidenceGapCtas.nth(2)).toHaveAttribute(
    "data-beta-event-source",
    "layer_3_5_analytics_events"
  );
  await expect(evidenceGapCtas.nth(2)).toHaveAttribute(
    "data-beta-metric-key",
    "second_review_demand"
  );

  await expect(feedback).toHaveAttribute(
    "data-beta-event-source",
    "user_feedback_on_findings"
  );
  await expect(feedbackOptions).toHaveCount(betaFeedbackMetricKeys.length);
  for (const [index, metricKey] of betaFeedbackMetricKeys.entries()) {
    await expect(feedbackOptions.nth(index)).toHaveAttribute(
      "data-beta-event-source",
      "user_feedback_on_findings"
    );
    await expect(feedbackOptions.nth(index)).toHaveAttribute(
      "data-beta-metric-key",
      metricKey
    );
  }
});

test("T-L2.5-UX-018 T-L2.5-UX-027 provisional review units stay private-beta placeholders", async ({
  page
}) => {
  await page.goto("/");

  const reviewUnitMessage = page.locator('[data-ui="provisional-review-unit-message"]');

  await expect(reviewUnitMessage).toBeVisible();
  await expect(reviewUnitMessage).toHaveAttribute(
    "data-review-unit-state",
    "private_beta_selected_window_hold"
  );
  await expect(reviewUnitMessage).toHaveAttribute("data-provisional-review-units", "1");
  await expect(reviewUnitMessage).toHaveAttribute(
    "data-review-unit-consumption",
    "only_after_user_accepts_usable_partial"
  );
  await expect(reviewUnitMessage).toHaveAttribute(
    "data-future-credit-mapping",
    "one_review_unit_can_map_to_one_future_selected_window_vod_credit"
  );
  await expect(reviewUnitMessage).toHaveAttribute("data-paid-enforcement-active", "false");
  await expect(reviewUnitMessage).toContainText("Private beta review unit");
  await expect(reviewUnitMessage).toContainText("outcomes release it automatically");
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
  const ctas = copy.locator('[data-ui="evidence-gap-cta"]');

  await expect(copy).toBeVisible();
  await expect(copy).toHaveAttribute("data-support-label", "limited_data");
  await expect(copy).toHaveAttribute("data-missing-evidence-copy-state", "state_backed_cta");
  await expect(copy).toHaveAttribute(
    "data-locked-section-preview-state",
    "visible_below_complete_card_and_habit"
  );
  await expect(copy).toHaveAttribute(
    "data-public-packaging-state",
    "selected_window_visual_confirmation_only"
  );
  await expect(copy).toHaveAttribute(
    "data-replay-render-state-proof",
    "success_failure_fallback_limited_data_explained"
  );
  await expect(copy).toHaveAttribute("data-billing-placeholder-state", "not_started");
  await expect(ctas).toHaveCount(4);
  await expect(ctas.first()).toHaveAttribute(
    "data-public-vod-cta-scope",
    "selected_window_visual_confirmation_only"
  );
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
    "true"
  );
  await expect(page.locator('[data-ui="layer35-packaging"]')).toHaveAttribute(
    "data-placement-state",
    "visible_below_complete_card_and_habit"
  );

  for (const copy of forbiddenVisibleCopy) {
    await expect(page.getByText(copy)).toHaveCount(0);
  }

  for (const selector of forbiddenFutureSurfaces) {
    await expect(page.locator(selector)).toHaveCount(0);
  }
});

test("T-L2.5-UX-020 Layer 2.5b packaging becomes explicit Layer 3.5 after VOD proof", async ({
  page
}) => {
  await page.goto("/");

  const currentHabit = page.locator('[data-ui="current-habit-shell"]');
  const layer35Packaging = page.locator('[data-ui="layer35-packaging"]');

  await expect(page.locator('[data-ui="coach-card-page"]')).toHaveAttribute(
    "data-layer25b-packaging-visible",
    "true"
  );
  await expect(layer35Packaging).toBeVisible();
  await expect(currentHabit).toHaveAttribute(
    "data-habit-continuity",
    "report_embedded_only_until_layer_4"
  );
  await expect(currentHabit).toHaveAttribute("data-persistent-attempts", "not_started");
  await expect(page.getByText(/attempt 1|attempt 2|attempt 3/i)).toHaveCount(0);

  const habitBox = await currentHabit.boundingBox();
  const packagingBox = await layer35Packaging.boundingBox();
  expect(habitBox).not.toBeNull();
  expect(packagingBox).not.toBeNull();
  expect(habitBox?.y ?? 0).toBeLessThan(packagingBox?.y ?? 0);

  for (const selector of forbiddenFutureSurfaces) {
    await expect(page.locator(selector)).toHaveCount(0);
  }
});

test("T-L2.5-UX-017 T-L2.5-SEC-001 T-L2.5-SEC-002 paid package surfaces stay absent", async ({
  page
}) => {
  await page.goto("/");

  await expect(page.locator('[data-ui="missing-evidence-copy"]')).toBeVisible();
  await expect(page.locator('[data-ui="layer35-packaging"]')).toBeVisible();
  await expect(page.locator('[data-ui="coach-card-page"]')).toHaveAttribute(
    "data-billing-placeholder-state",
    "not_started"
  );
  await expect(page.locator('[data-ui="coach-card-page"]')).toHaveAttribute(
    "data-stripe-checkout-state",
    "absent"
  );
  await expect(page.locator('[data-ui="coach-card-page"]')).toHaveAttribute(
    "data-paid-credit-consumption-state",
    "absent"
  );

  for (const selector of forbiddenFutureSurfaces) {
    await expect(page.locator(selector)).toHaveCount(0);
  }

  for (const copy of forbiddenVisibleCopy) {
    await expect(page.getByText(copy)).toHaveCount(0);
  }
});
