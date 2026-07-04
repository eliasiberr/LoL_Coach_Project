import { defineConfig, devices } from "@playwright/test";

export default defineConfig({
  testDir: "./tests/e2e",
  webServer: {
    // Dedicated e2e port: never reuse the developer's live-mode server on
    // 3000, which silently breaks the fixture-mode review_flow suite.
    command: "pnpm dev --port 3210",
    url: "http://127.0.0.1:3210",
    reuseExistingServer: true,
    timeout: 120_000,
    env: {
      // Deterministic fixture mode for review_flow.spec.ts. Other specs never
      // call the coach API, so their behavior is unchanged. Override by
      // exporting COACH_API_MODE before running the suite.
      COACH_API_MODE: process.env.COACH_API_MODE ?? "fixture"
    }
  },
  use: {
    baseURL: "http://127.0.0.1:3210",
    trace: "on-first-retry"
  },
  projects: [
    {
      name: "chromium",
      use: { ...devices["Desktop Chrome"] }
    }
  ]
});
