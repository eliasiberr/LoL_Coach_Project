import { defineConfig, devices } from "@playwright/test";

export default defineConfig({
  testDir: "./tests/e2e",
  webServer: {
    command: "pnpm dev --port 3000",
    url: "http://127.0.0.1:3000",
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
    baseURL: "http://127.0.0.1:3000",
    trace: "on-first-retry"
  },
  projects: [
    {
      name: "chromium",
      use: { ...devices["Desktop Chrome"] }
    }
  ]
});
