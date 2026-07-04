"use client";

// Live progress panel for the in-depth analysis tier while the capture host
// watches the replay. Requests the VOD review job on mount, then polls its
// status. Frames are vision-analyzed while the replay is still playing (at
// verified 8x), so the panel shows one combined watch/read step with the
// measured speed and an honest ETA. When the evidence lands, the panel
// pre-warms the deep report server-side ("writing" step) and only then
// reloads — the report renders instantly from the warmed cache.

import { useEffect, useRef, useState } from "react";

type JobView = {
  status: string;
  detail: string;
  failureCode: string | null;
  framesCaptured: number | null;
  framesAnalyzed: number | null;
  framesTotal: number | null;
  gameTimeS: number | null;
  speedX: number | null;
  etaS: number | null;
};

type StatusPayload = {
  evidenceReady?: boolean;
  job?: JobView | null;
  error?: { code?: string; message?: string };
};

type DeepReviewProgressProps = {
  puuid: string;
  platform: string;
  matchId: string;
  champion: string | null;
};

const pollIntervalMs = 3_500;

const stepOrder = ["requested", "claimed", "downloading_replay", "capturing", "analyzing", "ingesting", "ready"] as const;

// The visible stepper: pipeline statuses plus the client-side "writing" step
// that covers the report pre-warm between evidence-ready and the reload.
const displaySteps = [...stepOrder.slice(0, -1), "writing"] as const;

const stepLabels: Record<string, string> = {
  requested: "Waiting for the capture host",
  claimed: "Capture host claimed the job",
  downloading_replay: "Downloading the replay",
  capturing: "Watching the replay (frames read live)",
  analyzing: "Vision finishing the last frames",
  ingesting: "Merging observations into the review",
  writing: "Writing the coach's report",
  ready: "Deep report ready"
};

function stepIndex(status: string): number {
  const index = (stepOrder as readonly string[]).indexOf(status);
  return index === -1 ? 0 : index;
}

function gameClock(seconds: number): string {
  const total = Math.max(0, Math.floor(seconds));
  return `${Math.floor(total / 60)}:${String(total % 60).padStart(2, "0")}`;
}

function etaLabel(seconds: number): string {
  const total = Math.max(0, Math.round(seconds));
  if (total < 90) {
    return `~${total}s left`;
  }
  return `~${Math.round(total / 60)}m left`;
}

export function DeepReviewProgress({
  puuid,
  platform,
  matchId,
  champion
}: DeepReviewProgressProps) {
  const [job, setJob] = useState<JobView | null>(null);
  const [writing, setWriting] = useState(false);
  const [requestError, setRequestError] = useState<string | null>(null);
  const stopped = useRef(false);
  const warmStarted = useRef(false);

  useEffect(() => {
    stopped.current = false;
    warmStarted.current = false;

    async function warmReportThenReload(): Promise<void> {
      if (warmStarted.current) {
        return;
      }
      warmStarted.current = true;
      stopped.current = true;
      setWriting(true);
      try {
        // Builds the deep report (model synthesis included) into the server's
        // report cache so the reload below renders instantly. Failures fall
        // through to the reload — the page can still build the report inline.
        await fetch("/review/api/vod-review/warm", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ puuid, platform, matchId })
        });
      } catch {
        // Ignored: the reload path below is the fallback.
      }
      window.location.reload();
    }

    async function requestJob(): Promise<void> {
      try {
        const response = await fetch("/review/api/vod-review", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ puuid, platform, matchId, champion: champion ?? undefined })
        });
        const payload = (await response.json().catch(() => null)) as StatusPayload | null;
        if (!response.ok) {
          setRequestError(
            payload?.error?.message ?? "The VOD review request could not be created."
          );
          return;
        }
        if (payload?.evidenceReady) {
          void warmReportThenReload();
          return;
        }
        setJob(payload?.job ?? null);
      } catch {
        setRequestError("The VOD review request could not reach the web server.");
      }
    }

    async function poll(): Promise<void> {
      try {
        const query = new URLSearchParams({ puuid, platform, matchId }).toString();
        const response = await fetch(`/review/api/vod-review?${query}`, { cache: "no-store" });
        const payload = (await response.json().catch(() => null)) as StatusPayload | null;
        if (payload?.evidenceReady) {
          void warmReportThenReload();
          return;
        }
        if (payload?.job) {
          setJob(payload.job);
        }
      } catch {
        // Transient poll failures keep the last known state on screen.
      }
    }

    void requestJob();
    const timer = window.setInterval(() => {
      if (!stopped.current) {
        void poll();
      }
    }, pollIntervalMs);
    return () => {
      stopped.current = true;
      window.clearInterval(timer);
    };
  }, [puuid, platform, matchId, champion]);

  const failed = !writing && job?.status === "failed";
  const activeIndex = writing
    ? displaySteps.length - 1
    : job === null
      ? 0
      : stepIndex(job.status);
  const generalUrl =
    `/review/report?puuid=${encodeURIComponent(puuid)}` +
    `&platform=${encodeURIComponent(platform)}&matchId=${encodeURIComponent(matchId)}` +
    `&depth=general`;

  const captureDetail =
    job?.status === "capturing"
      ? [
          job.framesCaptured !== null ? `${job.framesCaptured} frames` : "",
          job.gameTimeS !== null ? `game clock ${gameClock(job.gameTimeS)}` : "",
          job.speedX !== null ? `${job.speedX.toFixed(1)}x speed` : "",
          job.framesAnalyzed !== null && job.framesAnalyzed > 0
            ? `${job.framesAnalyzed} read`
            : "",
          job.etaS !== null ? etaLabel(job.etaS) : ""
        ]
          .filter((part) => part !== "")
          .join(" · ")
      : "";

  const analyzeDetail =
    job?.status === "analyzing"
      ? [
          job.framesAnalyzed !== null && job.framesTotal !== null
            ? `${job.framesAnalyzed}/${job.framesTotal} frames read`
            : "",
          job.etaS !== null ? etaLabel(job.etaS) : ""
        ]
          .filter((part) => part !== "")
          .join(" · ")
      : "";

  return (
    <section
      aria-label="In-depth analysis progress"
      className="rr-card rr-state"
      data-job-status={writing ? "writing" : job?.status ?? "requesting"}
      data-ui="review-deep-progress"
    >
      <p className="rr-eyebrow">In-depth analysis · full VOD review</p>
      <h1>The coach is watching this replay</h1>
      <p className="rr-deep-note">
        The capture host plays your replay at verified 8x speed and a vision
        model reads every frame while it plays — same frames, same coaching
        depth, a fraction of the wait. Leave this page open — it refreshes
        itself when the review is ready.
      </p>

      {requestError !== null ? (
        <p className="rr-deep-error" data-ui="review-deep-request-error" role="alert">
          {requestError}
        </p>
      ) : null}

      {!failed ? (
        <ol className="rr-deep-steps" aria-label="VOD review pipeline steps">
          {displaySteps.map((step, index) => (
            <li
              data-active={String(index === activeIndex)}
              data-done={String(index < activeIndex)}
              data-step={step}
              data-ui="review-deep-step"
              key={step}
            >
              <span className="rr-deep-step-label">{stepLabels[step]}</span>
              {step === "capturing" && captureDetail !== "" ? (
                <span className="rr-deep-step-detail" data-ui="review-deep-capture-detail">
                  {captureDetail}
                </span>
              ) : null}
              {step === "analyzing" && analyzeDetail !== "" ? (
                <span className="rr-deep-step-detail" data-ui="review-deep-analyze-detail">
                  {analyzeDetail}
                </span>
              ) : null}
              {step === "writing" && writing ? (
                <span className="rr-deep-step-detail" data-ui="review-deep-writing-detail">
                  turning the replay evidence into your report
                </span>
              ) : null}
            </li>
          ))}
        </ol>
      ) : null}

      {job !== null && !failed && !writing ? (
        <p className="rr-deep-detail" data-ui="review-deep-detail">
          {job.detail}
        </p>
      ) : null}

      {failed ? (
        <div data-ui="review-deep-failed">
          <p className="rr-deep-error" role="alert">
            The VOD review could not be completed: {job?.detail ?? "unknown failure"}
          </p>
          <p className="rr-fine">
            Replays only exist for games on the current patch, and the capture
            host (the machine with League installed, running{" "}
            <code>scripts/vod_worker.py</code>) must be online.
          </p>
          <p className="rr-hero-actions">
            <button
              className="rr-primary"
              data-ui="review-deep-retry"
              onClick={() => window.location.reload()}
              type="button"
            >
              Retry the VOD review
            </button>
            <a className="rr-secondary" data-ui="review-deep-fallback" href={generalUrl}>
              Load the general overview instead
            </a>
          </p>
        </div>
      ) : (
        <p className="rr-hero-actions">
          <a className="rr-secondary" data-ui="review-deep-fallback" href={generalUrl}>
            Skip the wait — load the general overview
          </a>
        </p>
      )}
    </section>
  );
}
