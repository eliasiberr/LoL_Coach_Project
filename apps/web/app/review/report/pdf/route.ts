// GET /review/report/pdf?puuid=…&platform=…&matchId=…
//
// Renders the review report page in a headless browser and returns it as a
// downloadable PDF. The page itself stays the single source of truth for the
// report layout: this route just prints it with the @media print stylesheet,
// receipts expanded. Report content comes from the same short-lived report
// cache the HTML view fills, so downloading right after viewing never re-runs
// model synthesis.

import { NextRequest, NextResponse } from "next/server";
import type { Browser } from "playwright";

import { isReviewPlatformRoute } from "../../review-platforms";

export const dynamic = "force-dynamic";
// Live-mode first render can legitimately take up to ~2 minutes while the
// coaching backend runs model synthesis.
export const maxDuration = 180;

const reportNavigationTimeoutMs = 150_000;

const browserHost = globalThis as typeof globalThis & {
  __coachReportPdfBrowser?: Promise<Browser>;
};

async function launchBrowser(): Promise<Browser> {
  const { chromium } = await import("playwright");
  return chromium.launch({ headless: true });
}

// One shared Chromium instance per server process; contexts are per-request.
async function reportPdfBrowser(): Promise<Browser> {
  const cached = browserHost.__coachReportPdfBrowser;
  if (cached !== undefined) {
    try {
      const browser = await cached;
      if (browser.isConnected()) {
        return browser;
      }
    } catch {
      // fall through to relaunch
    }
  }
  const launched = launchBrowser();
  browserHost.__coachReportPdfBrowser = launched;
  try {
    return await launched;
  } catch (error) {
    delete browserHost.__coachReportPdfBrowser;
    throw error;
  }
}

function pdfFileName(matchId: string): string {
  const safeMatchId = matchId.replace(/[^A-Za-z0-9_-]/g, "").slice(0, 64) || "match";
  return `lol-coach-review-${safeMatchId}.pdf`;
}

export async function GET(request: NextRequest): Promise<NextResponse> {
  const params = request.nextUrl.searchParams;
  const puuid = params.get("puuid") ?? "";
  const platform = (params.get("platform") ?? "").toLowerCase();
  const matchId = params.get("matchId") ?? "";

  if (puuid === "" || matchId === "" || !isReviewPlatformRoute(platform)) {
    return NextResponse.json(
      {
        error_code: "missing_review_parameters",
        reason: "puuid, platform and matchId are required to export a report PDF."
      },
      { status: 400 }
    );
  }

  const reportUrl = new URL("/review/report", request.nextUrl.origin);
  reportUrl.searchParams.set("puuid", puuid);
  reportUrl.searchParams.set("platform", platform);
  reportUrl.searchParams.set("matchId", matchId);
  // The PDF prints the exact tier the user viewed (general/deep/auto).
  const depth = (params.get("depth") ?? "").toLowerCase();
  if (depth === "general" || depth === "deep" || depth === "auto") {
    reportUrl.searchParams.set("depth", depth);
  }

  try {
    const browser = await reportPdfBrowser();
    const context = await browser.newContext();
    try {
      const page = await context.newPage();
      await page.goto(reportUrl.toString(), {
        waitUntil: "load",
        timeout: reportNavigationTimeoutMs
      });
      await page.waitForSelector('[data-ui="review-report-page"]', { timeout: 30_000 });
      // The honesty receipts live in a <details>; print them expanded.
      await page.evaluate(() => {
        for (const details of Array.from(document.querySelectorAll("details"))) {
          details.open = true;
        }
      });
      await page.emulateMedia({ media: "print" });
      const pdf = await page.pdf({
        format: "A4",
        printBackground: true,
        margin: { top: "12mm", bottom: "14mm", left: "11mm", right: "11mm" }
      });
      return new NextResponse(new Uint8Array(pdf), {
        status: 200,
        headers: {
          "Content-Type": "application/pdf",
          "Content-Disposition": `attachment; filename="${pdfFileName(matchId)}"`,
          "Cache-Control": "no-store"
        }
      });
    } finally {
      await context.close();
    }
  } catch {
    return NextResponse.json(
      {
        error_code: "report_pdf_render_failed",
        reason:
          "The report PDF could not be rendered. Confirm the report opens in the browser, then retry."
      },
      { status: 502 }
    );
  }
}
