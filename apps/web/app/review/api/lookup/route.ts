import { NextResponse } from "next/server";

import { CoachApiError, lookupReviewCandidates } from "../../coach-api";
import { isReviewPlatformRoute, reviewPlatformRoutes } from "../../review-platforms";

function invalidLookupRequest(message: string) {
  return NextResponse.json(
    { error: { code: "invalid_lookup_request", message } },
    { status: 400 }
  );
}

export async function POST(request: Request) {
  let rawBody: unknown;
  try {
    rawBody = await request.json();
  } catch {
    return invalidLookupRequest("The lookup body must be JSON.");
  }

  const body =
    typeof rawBody === "object" && rawBody !== null
      ? (rawBody as { gameName?: unknown; tagLine?: unknown; platform?: unknown })
      : {};
  const gameName = typeof body.gameName === "string" ? body.gameName.trim() : "";
  const tagLine = typeof body.tagLine === "string" ? body.tagLine.trim() : "";
  const platform = typeof body.platform === "string" ? body.platform.trim().toLowerCase() : "";

  if (gameName === "") {
    return invalidLookupRequest("gameName is required.");
  }
  if (tagLine === "") {
    return invalidLookupRequest("tagLine is required.");
  }
  if (!isReviewPlatformRoute(platform)) {
    return invalidLookupRequest(
      `platform must be one of: ${reviewPlatformRoutes.join(", ")}.`
    );
  }

  try {
    const result = await lookupReviewCandidates({ gameName, tagLine, platform });
    return NextResponse.json(result);
  } catch (error) {
    if (error instanceof CoachApiError) {
      return NextResponse.json(
        {
          error: {
            code: error.code,
            message: error.message,
            ...(error.retryAfterSeconds !== null
              ? { retryAfterSeconds: error.retryAfterSeconds }
              : {})
          }
        },
        { status: error.status }
      );
    }
    return NextResponse.json(
      {
        error: {
          code: "review_lookup_failed",
          message: "The lookup failed before reaching the coaching backend."
        }
      },
      { status: 502 }
    );
  }
}
