import { NextResponse } from "next/server";

import { getCurrentHabitPageState } from "../../current-habit/state";

export function GET(request: Request) {
  const attemptStatuses = new URL(request.url).searchParams.get("attempt_statuses") ?? undefined;

  return NextResponse.json(
    getCurrentHabitPageState(attemptStatuses === undefined ? undefined : { attemptStatuses })
  );
}
