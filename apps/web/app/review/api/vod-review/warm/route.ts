// Pre-warms the in-depth report the moment the VOD evidence lands.
//
// The deep progress panel POSTs here right before reloading into the report:
// this builds the deep report server-side (model synthesis included) into the
// same short-lived report cache the report page reads, so the reload renders
// instantly instead of hanging on a synthesis call. Concurrent warms and the
// page render itself share one in-flight build (no duplicate model calls).

import { NextRequest, NextResponse } from "next/server";

import { buildReviewReport, CoachApiError } from "../../../coach-api";
import { isReviewPlatformRoute } from "../../../review-platforms";

export async function POST(request: NextRequest) {
  let rawBody: unknown;
  try {
    rawBody = await request.json();
  } catch {
    return NextResponse.json(
      { error: { code: "invalid_warm_request", message: "The request body must be JSON." } },
      { status: 400 }
    );
  }
  const body =
    typeof rawBody === "object" && rawBody !== null
      ? (rawBody as { puuid?: unknown; platform?: unknown; matchId?: unknown })
      : {};
  const puuid = typeof body.puuid === "string" ? body.puuid.trim() : "";
  const matchId = typeof body.matchId === "string" ? body.matchId.trim() : "";
  const platform =
    typeof body.platform === "string" ? body.platform.trim().toLowerCase() : "";

  if (puuid === "" || matchId === "" || !isReviewPlatformRoute(platform)) {
    return NextResponse.json(
      {
        error: {
          code: "invalid_warm_request",
          message: "puuid, matchId, and a valid platform are required."
        }
      },
      { status: 400 }
    );
  }

  try {
    await buildReviewReport({ puuid, platform, matchId, depth: "deep" });
    return NextResponse.json({ warmed: true });
  } catch (error) {
    if (error instanceof CoachApiError) {
      return NextResponse.json(
        { error: { code: error.code, message: error.message } },
        { status: error.status }
      );
    }
    return NextResponse.json(
      {
        error: {
          code: "deep_report_warm_failed",
          message: "The deep report could not be prepared ahead of the reload."
        }
      },
      { status: 502 }
    );
  }
}
