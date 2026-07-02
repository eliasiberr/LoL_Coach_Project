import { expect, test } from "@playwright/test";

test("T-L0-E2E-900 layer 0 web shell avoids future surfaces", async ({ page }) => {
  await page.goto("/");

  await expect(page.getByRole("heading", { name: /one painful match/i })).toBeVisible();
  await expect(page.getByText("Selected review window", { exact: true })).toBeVisible();
  await expect(page.getByRole("heading", { name: "Manual Riot ID lookup preview" })).toBeVisible();
  await expect(page.getByText("Unverified preview")).toBeVisible();
  await expect(page.getByText("Current Habit", { exact: true })).toBeVisible();
  await expect(page.getByText("Evidence Drawer", { exact: true })).toBeVisible();
  await expect(page.getByRole("heading", { name: "Controls" })).toBeVisible();
  await expect(page.getByText("Delete reviewed sources")).toBeVisible();
  await expect(page.getByText("Request report export")).toBeVisible();
  await expect(page.getByText(/not endorsed by Riot Games/i)).toBeVisible();
  await expect(page.getByLabel("Evidence Drawer").getByText("timeline_supported")).toBeVisible();

  await expect(page.getByText(/live coaching/i)).toHaveCount(0);
  await expect(page.getByText(/dashboard/i)).toHaveCount(0);
  await expect(page.getByText(/native capture/i)).toHaveCount(0);
  await expect(page.getByText(/full-game vod/i)).toHaveCount(0);
  await expect(page.getByText(/connect riot account/i)).toHaveCount(0);
});

test("T-L0-CC-029 T-CC-CC-002 T-L0-UX-054 shows Riot boilerplate and one review window", async ({
  page
}) => {
  await page.goto("/");

  await expect(page.locator('[data-ui="selected-review-window"]')).toHaveCount(1);
  await expect(page.getByLabel("Selected review window")).toBeVisible();
  await expect(page.getByLabel("Riot legal disclaimer")).toContainText(
    "not endorsed by Riot Games"
  );
  await expect(page.getByLabel("Riot legal disclaimer")).toContainText(
    "does not reflect Riot Games"
  );
});

test("T-L1-CC-008 T-L1-CC-003 T-L1-UX-004 shows manual preview limits", async ({
  page
}) => {
  await page.goto("/");

  await expect(page.getByRole("heading", { name: "Manual Riot ID lookup preview" })).toBeVisible();
  await expect(page.getByText("Unverified preview")).toBeVisible();
  await expect(page.getByText(/selected participant only/i)).toBeVisible();
  await expect(page.getByText(/does not verify account ownership/i)).toBeVisible();
  await expect(page.getByText(/Public custom-match history stays hidden/i)).toBeVisible();
  await expect(page.getByText(/Connect Riot account/i)).toHaveCount(0);
});

test("T-L1-UX-017 T-L1-UX-018 shows supporting match details for the selected window", async ({
  page
}) => {
  await page.goto("/");

  const drawer = page.getByLabel("Supporting match detail drawer");
  await expect(drawer).toBeVisible();
  await expect(drawer).toContainText("Match details for selected window");
  await expect(drawer).toContainText("Resolved Riot ID");
  await expect(drawer).toContainText("ArcBolt#NA1");
  await expect(drawer).toContainText("PUUID status");
  await expect(drawer).toContainText("Resolved server-side for this import");
  await expect(drawer).toContainText("Support");
  await expect(drawer).toContainText("Eligibility filter");
  await expect(drawer).toContainText("Ranked role candidate");
  await expect(drawer).toContainText("objective_vision_setup window");
  await expect(page.locator('[data-ui="match-detail-drawer"]')).toHaveCount(1);
  await expect(page.locator('[data-ui="selected-review-window"] [data-ui="match-detail-drawer"]')).toHaveCount(
    1
  );
  await expect(page.locator('[data-ui="coach-card-page"]')).toHaveAttribute("data-role", "support");
  await expect(page.locator('[data-ui="coach-card-page"]')).toHaveAttribute(
    "data-rank-band",
    "gold_platinum_emerald"
  );
  await expect(page.locator('[data-ui="coach-card-page"]')).toHaveAttribute(
    "data-coaching-depth",
    "moderate_role_pattern_specificity"
  );
  await expect(page.locator('[data-ui="coach-card-page"]')).toHaveAttribute(
    "data-vod-source-boundary",
    "replay_world_vod_not_player_pov"
  );
  await expect(drawer.getByText(/match history/i)).toHaveCount(0);
  await expect(drawer.getByText(/live/i)).toHaveCount(0);
});
