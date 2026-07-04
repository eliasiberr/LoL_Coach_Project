// Web-side proxy for the in-depth analysis (VOD review) job flow.
//
// POST — request a VOD review job for a match (idempotent; re-arms failures).
// GET  — poll the job status + evidence readiness for the deep report page.
//
// Both proxy to the coach API with the server-held tenant headers so the
// browser never talks to the backend directly.

import { NextRequest, NextResponse } from "next/server";

import { CoachApiError, getVodReviewStatus, requestVodReview } from "../../coach-api";
import { isReviewPlatformRoute } from "../../review-platforms";

function invalidRequest(message: string) {
  return NextResponse.json(
    { error: { code: "invalid_vod_review_request", message } },
    { status: 400 }
  );
}

function coachErrorResponse(error: unknown) {
  if (error instanceof CoachApiError) {
    return NextResponse.json(
      { error: { code: error.code, message: error.message } },
      { status: error.status }
    );
  }
  return NextResponse.json(
    {
      error: {
        code: "vod_review_request_failed",
        message: "The VOD review request failed before reaching the coaching backend."
      }
    },
    { status: 502 }
  );
}

export async function POST(request: NextRequest) {
  let rawBody: unknown;
  try {
    rawBody = await request.json();
  } catch {
    return invalidRequest("The request body must be JSON.");
  }
  const body =
    typeof rawBody === "object" && rawBody !== null
      ? (rawBody as { puuid?: unknown; platform?: unknown; matchId?: unknown; champion?: unknown })
      : {};
  const puuid = typeof body.puuid === "string" ? body.puuid.trim() : "";
  const matchId = typeof body.matchId === "string" ? body.matchId.trim() : "";
  const platform =
    typeof body.platform === "string" ? body.platform.trim().toLowerCase() : "";
  const champion = typeof body.champion === "string" ? body.champion.trim() : "";

  if (puuid === "" || matchId === "" || !isReviewPlatformRoute(platform)) {
    return invalidRequest("puuid, matchId, and a valid platform are required.");
  }

  try {
    const status = await requestVodReview({
      puuid,
      platform,
      matchId,
      ...(champion === "" ? {} : { champion })
    });
    return NextResponse.json(status);
  } catch (error) {
    return coachErrorResponse(error);
  }
}

export async function GET(request: NextRequest) {
  const params = request.nextUrl.searchParams;
  const puuid = (params.get("puuid") ?? "").trim();
  const matchId = (params.get("matchId") ?? "").trim();
  const platform = (params.get("platform") ?? "").trim().toLowerCase();

  if (puuid === "" || matchId === "" || !isReviewPlatformRoute(platform)) {
    return invalidRequest("puuid, matchId, and a valid platform are required.");
  }

  try {
    const status = await getVodReviewStatus({ puuid, platform, matchId });
    return NextResponse.json(status);
  } catch (error) {
    return coachErrorResponse(error);
  }
}
