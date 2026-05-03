import { expect, test } from "@playwright/test";

test("T-L0-E2E-900 layer 0 web shell avoids future surfaces", async ({ page }) => {
  await page.goto("/");

  await expect(page.getByRole("heading", { name: /one painful match/i })).toBeVisible();
  await expect(page.getByText("Reviewed moment", { exact: true })).toBeVisible();
  await expect(page.getByText("Current Habit", { exact: true })).toBeVisible();
  await expect(page.getByText("Evidence Drawer", { exact: true })).toBeVisible();
  await expect(page.getByRole("heading", { name: "Controls" })).toBeVisible();
  await expect(page.getByText("Delete reviewed sources")).toBeVisible();
  await expect(page.getByText("Request report export")).toBeVisible();
  await expect(page.getByText(/not endorsed by Riot Games/i)).toBeVisible();
  await expect(page.getByText("timeline_supported")).toBeVisible();

  await expect(page.getByText(/live coaching/i)).toHaveCount(0);
  await expect(page.getByText(/dashboard/i)).toHaveCount(0);
  await expect(page.getByText(/native capture/i)).toHaveCount(0);
  await expect(page.getByText(/full-game vod/i)).toHaveCount(0);
});
