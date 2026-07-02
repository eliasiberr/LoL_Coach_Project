import { expect, test } from "@playwright/test";

const forbiddenLayer35Copy = [
  /unlock the real review/i,
  /not a real review/i,
  /full-game/i,
  /broad replay/i,
  /pricing/i,
  /stripe/i,
  /billing/i,
  /paid credit/i,
  /buy VOD credits/i
];

test("T-L3.5-UX-001 T-L3.5-E2E-001 evidence gap packaging is backed by real selected-window states", async ({
  page
}) => {
  await page.goto("/");

  const pageShell = page.locator('[data-ui="coach-card-page"]');
  const evidenceGaps = page.locator('[data-ui="missing-evidence-copy"]');
  const ctas = evidenceGaps.locator('[data-ui="evidence-gap-cta"]');

  await expect(page.locator('[data-ui="coach-card"]')).toBeVisible();
  await expect(page.locator('[data-ui="primary-next-game-habit"]')).toBeVisible();
  await expect(page.locator('[data-ui="positive-behavior"]')).toBeVisible();
  await expect(pageShell).toHaveAttribute(
    "data-entitlement-surface",
    "layer_3_5_evidence_gap_packaging"
  );
  await expect(pageShell).toHaveAttribute(
    "data-replay-render-state-proof",
    "success_failure_fallback_limited_data_explained"
  );
  await expect(pageShell).toHaveAttribute(
    "data-public-vod-cta-scope",
    "selected_window_visual_confirmation_only"
  );
  await expect(evidenceGaps).toHaveAttribute(
    "data-missing-evidence-copy-state",
    "state_backed_cta"
  );
  await expect(ctas).toHaveCount(4);

  await expect(ctas.nth(0)).toHaveAttribute("data-finding-support-label", "timeline_supported");
  await expect(ctas.nth(0)).toHaveAttribute("data-required-source", "replay_or_uploaded_vod");
  await expect(ctas.nth(0)).toHaveAttribute("data-analytics-trigger", "replay_upload_interest");
  await expect(ctas.nth(0)).toContainText("Add selected-window visual confirmation");

  await expect(ctas.nth(1)).toHaveAttribute("data-finding-support-label", "stat_inferred");
  await expect(ctas.nth(1)).toHaveAttribute("data-required-source", "replay_or_uploaded_vod");
  await expect(ctas.nth(1)).toHaveAttribute("data-analytics-trigger", "fallback_video_interest");

  await expect(ctas.nth(2)).toHaveAttribute("data-finding-support-label", "timeline_supported");
  await expect(ctas.nth(2)).toHaveAttribute("data-required-source", "replay_or_uploaded_vod");
  await expect(ctas.nth(2)).toHaveAttribute("data-analytics-trigger", "second_review_interest");
  await expect(ctas.nth(2)).toContainText("second selected-window review interest");

  await expect(ctas.nth(3)).toHaveAttribute("data-finding-support-label", "limited_data");
  await expect(ctas.nth(3)).toHaveAttribute("data-required-source", "uploaded_player_pov_vod");
  await expect(ctas.nth(3)).toHaveAttribute("data-analytics-trigger", "core_continuity_interest");
  await expect(ctas.nth(3)).toContainText("player-POV evidence");

  for (const copy of forbiddenLayer35Copy) {
    await expect(page.getByText(copy)).toHaveCount(0);
  }
});

test("T-L3.5-UX-005 T-L3.5-UX-009 evidence gap locked previews stay below the useful habit", async ({
  page
}) => {
  await page.goto("/");

  const coachCard = page.locator('[data-ui="coach-card"]');
  const currentHabit = page.locator('[data-ui="current-habit-shell"]');
  const packaging = page.locator('[data-ui="layer35-packaging"]');
  const previews = packaging.locator('[data-ui="locked-preview"]');

  await expect(coachCard).toContainText("Support objective setup break");
  await expect(currentHabit).toContainText("For the next 3 ranked games");
  await expect(packaging).toHaveAttribute(
    "data-placement-state",
    "visible_below_complete_card_and_habit"
  );
  await expect(previews).toHaveCount(3);
  await expect(previews.nth(0)).toHaveAttribute("data-paid-enforcement-active", "false");
  await expect(previews.nth(0)).toContainText("Selected-window video can add proof");
  await expect(previews.nth(1)).toContainText("Future habit memory");
  await expect(previews.nth(2)).toContainText("reviewed evidence");

  const cardBox = await coachCard.boundingBox();
  const habitBox = await currentHabit.boundingBox();
  const packagingBox = await packaging.boundingBox();
  expect(cardBox).not.toBeNull();
  expect(habitBox).not.toBeNull();
  expect(packagingBox).not.toBeNull();
  expect(cardBox?.y ?? 0).toBeLessThan(habitBox?.y ?? 0);
  expect(habitBox?.y ?? 0).toBeLessThan(packagingBox?.y ?? 0);

  for (const copy of forbiddenLayer35Copy) {
    await expect(page.getByText(copy)).toHaveCount(0);
  }
});

test("T-L3.5-UX-006 T-L3.5-UX-010 T-L3.5-SEC-002 evidence gap review units and CTAs avoid paid broad VOD promises", async ({
  page
}) => {
  await page.goto("/");

  const reviewUnit = page.locator('[data-ui="provisional-review-unit-message"]');
  const pageShell = page.locator('[data-ui="coach-card-page"]');

  await expect(reviewUnit).toHaveAttribute(
    "data-review-unit-state",
    "private_beta_selected_window_hold"
  );
  await expect(reviewUnit).toHaveAttribute(
    "data-review-unit-restoration",
    "automatic_for_technical_or_no_usable_review"
  );
  await expect(reviewUnit).toHaveAttribute(
    "data-review-unit-consumption",
    "only_after_user_accepts_usable_partial"
  );
  await expect(reviewUnit).toHaveAttribute("data-paid-enforcement-active", "false");
  await expect(reviewUnit).toContainText("outcomes release it automatically");
  await expect(reviewUnit).toContainText("partial or limited usable reviews ask");
  await expect(pageShell).toHaveAttribute("data-billing-enforcement", "not_started");
  await expect(pageShell).toHaveAttribute("data-stripe-checkout-state", "absent");
  await expect(pageShell).toHaveAttribute("data-paid-credit-consumption-state", "absent");

  await page.locator('[data-ui="evidence-gap-cta"]').first().locator("a").click();
  await expect(page).toHaveURL(/\/replay-upload$/);
  await expect(page.locator('[data-ui="replay-upload-page"]')).toHaveAttribute(
    "data-review-scope",
    "selected_window"
  );
  await expect(page.locator('[data-ui="replay-upload-page"]')).toHaveAttribute(
    "data-render-window-count",
    "1"
  );
  await expect(page.locator('[data-ui="replay-upload-page"]')).toHaveAttribute(
    "data-full-game-rendering",
    "absent"
  );
  await expect(page.locator('[data-ui="render-failure-fallback-options"]')).toHaveAttribute(
    "data-review-unit-on-render-failure",
    "restored_or_released"
  );
  await expect(page.locator('[data-failure-code="unsupported_patch"]')).toHaveAttribute(
    "data-review-unit-restored",
    "true"
  );
  await expect(page.locator('[data-failure-code="capacity_unavailable"]')).toHaveAttribute(
    "data-review-unit-consumed",
    "false"
  );
  await expect(page.locator('[data-failure-code="alignment_low"]')).toHaveAttribute(
    "data-render-expansion",
    "limited_data_only"
  );

  for (const copy of forbiddenLayer35Copy) {
    await expect(page.getByText(copy)).toHaveCount(0);
  }
});
