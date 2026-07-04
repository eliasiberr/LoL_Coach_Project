"use client";

import { useState, type FormEvent } from "react";

import type { ReviewLookupResult, ReviewMatchSummary } from "./coach-api";
import { reviewPlatformRoutes } from "./review-platforms";

type LookupErrorState = {
  code: string;
  message: string;
  retryAfterSeconds: number | null;
};

const roleLabels: Record<string, string> = {
  top: "Top",
  jungle: "Jungle",
  mid: "Mid",
  adc: "ADC",
  support: "Support",
  unknown: "Unknown role"
};

function roleLabel(role: string): string {
  return roleLabels[role] ?? "Unknown role";
}

function queueLabel(queueId: number): string {
  if (queueId === 420) {
    return "Ranked Solo/Duo";
  }
  if (queueId === 440) {
    return "Ranked Flex";
  }
  return `Queue ${queueId}`;
}

function formatDuration(durationSec: number): string {
  const minutes = Math.floor(durationSec / 60);
  const seconds = durationSec % 60;
  return `${minutes}m ${String(seconds).padStart(2, "0")}s`;
}

function formatPlayedAt(playedAt: string): string {
  return playedAt === "" ? "Unknown date" : playedAt.slice(0, 10);
}

function parseLookupError(status: number, payload: unknown): LookupErrorState {
  const fallback: LookupErrorState = {
    code: "review_lookup_failed",
    message: `The lookup failed with status ${status}.`,
    retryAfterSeconds: null
  };
  if (typeof payload !== "object" || payload === null) {
    return fallback;
  }
  const rawError = (payload as { error?: unknown }).error;
  if (typeof rawError !== "object" || rawError === null) {
    return fallback;
  }
  const errorObject = rawError as {
    code?: unknown;
    message?: unknown;
    retryAfterSeconds?: unknown;
  };
  return {
    code: typeof errorObject.code === "string" ? errorObject.code : fallback.code,
    message: typeof errorObject.message === "string" ? errorObject.message : fallback.message,
    retryAfterSeconds:
      typeof errorObject.retryAfterSeconds === "number" ? errorObject.retryAfterSeconds : null
  };
}

function reportUrl(
  puuid: string,
  platform: string,
  match: ReviewMatchSummary,
  depth: "general" | "deep"
): string {
  const base =
    `/review/report?puuid=${encodeURIComponent(puuid)}` +
    `&platform=${encodeURIComponent(platform)}` +
    `&matchId=${encodeURIComponent(match.riotMatchId)}` +
    `&depth=${depth}`;
  return depth === "deep" ? `${base}&champion=${encodeURIComponent(match.champion)}` : base;
}

type DepthDialogProps = {
  puuid: string;
  platform: string;
  match: ReviewMatchSummary;
  onClose: () => void;
};

// The tier picker: opens when a match is chosen from the history synopsis.
// Both tiers stay unlocked in the beta; the plan badges mark where the
// paid split will land.
function ReviewDepthDialog({ puuid, platform, match, onClose }: DepthDialogProps) {
  return (
    <div
      aria-hidden="false"
      className="rr-dialog-overlay"
      data-ui="review-depth-dialog-overlay"
      onClick={onClose}
      role="presentation"
    >
      <div
        aria-label="Choose the analysis depth for this match"
        className="rr-dialog"
        data-ui="review-depth-dialog"
        onClick={(event) => event.stopPropagation()}
        role="dialog"
      >
        <p className="rr-dialog-eyebrow">Review this game</p>
        <h3 className="rr-dialog-title" data-ui="review-depth-dialog-match">
          {match.champion} · {roleLabel(match.role)} ·{" "}
          <span className={match.win ? "rr-win" : "rr-loss"}>
            {match.win ? "Victory" : "Defeat"}
          </span>
        </h3>
        <p className="rr-dialog-sub">How deep should the coach go?</p>

        <a
          className="rr-depth-option"
          data-ui="review-depth-general"
          href={reportUrl(puuid, platform, match, "general")}
        >
          <span className="rr-depth-head">
            <strong>General overview</strong>
            <span className="rr-depth-badge">All plans</span>
          </span>
          <span className="rr-depth-desc">
            The post-game data review: minute-by-minute timeline from Riot data,
            timestamped coaching notes, and the coach&apos;s summary. Ready in
            under a minute.
          </span>
        </a>

        <a
          className="rr-depth-option rr-depth-option-deep"
          data-ui="review-depth-deep"
          href={reportUrl(puuid, platform, match, "deep")}
        >
          <span className="rr-depth-head">
            <strong>In-depth analysis — full VOD review</strong>
            <span className="rr-depth-badge rr-depth-badge-pro">
              Premium · free in beta
            </span>
          </span>
          <span className="rr-depth-desc">
            The coach watches your full replay frame by frame and merges what it
            saw into every minute, plus a dedicated replay review of the most
            instructive moments — the maximum-depth feedback. First run on a
            game needs the capture host and takes a few minutes.
          </span>
        </a>

        <button
          className="rr-dialog-close"
          data-ui="review-depth-close"
          onClick={onClose}
          type="button"
        >
          Cancel
        </button>
      </div>
    </div>
  );
}

export function LookupForm() {
  const [gameName, setGameName] = useState("");
  const [tagLine, setTagLine] = useState("");
  const [platform, setPlatform] = useState<string>("na1");
  const [pending, setPending] = useState(false);
  const [result, setResult] = useState<ReviewLookupResult | null>(null);
  const [error, setError] = useState<LookupErrorState | null>(null);
  const [depthDialogMatch, setDepthDialogMatch] = useState<ReviewMatchSummary | null>(null);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setPending(true);
    setError(null);
    setResult(null);
    try {
      // The live lookup imports up to five match detail/timeline pairs
      // sequentially, so allow a wide bound before treating it as stalled.
      const response = await fetch("/review/api/lookup", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          gameName: gameName.trim(),
          tagLine: tagLine.trim(),
          platform
        }),
        signal: AbortSignal.timeout(60_000)
      });
      const payload: unknown = await response.json().catch(() => null);
      if (!response.ok) {
        setError(parseLookupError(response.status, payload));
        return;
      }
      setResult(payload as ReviewLookupResult);
    } catch (caught) {
      const timedOut = caught instanceof DOMException && caught.name === "TimeoutError";
      setError({
        code: timedOut ? "lookup_timeout" : "lookup_request_failed",
        message: timedOut
          ? "The lookup took longer than 60 seconds and was stopped. Retry once the backend is responsive."
          : "The lookup request could not reach the web server. Retry after checking your connection.",
        retryAfterSeconds: null
      });
    } finally {
      setPending(false);
    }
  }

  return (
    <div data-ui="review-lookup">
      <form
        aria-label="Manual Riot ID lookup form"
        data-ui="review-lookup-form"
        onSubmit={handleSubmit}
      >
        <div className="habit-detail-grid" aria-label="Riot ID lookup fields">
          <label className="file-control" htmlFor="review-game-name">
            Game name
            <input
              autoComplete="off"
              data-ui="review-game-name-input"
              id="review-game-name"
              name="game_name"
              onChange={(event) => setGameName(event.target.value)}
              placeholder="ArcBolt"
              required
              type="text"
              value={gameName}
            />
          </label>
          <label className="file-control" htmlFor="review-tag-line">
            Tag line
            <input
              autoComplete="off"
              data-ui="review-tag-line-input"
              id="review-tag-line"
              name="tag_line"
              onChange={(event) => setTagLine(event.target.value)}
              placeholder="NA1"
              required
              type="text"
              value={tagLine}
            />
          </label>
          <label className="file-control" htmlFor="review-platform">
            Platform
            <select
              data-ui="review-platform-select"
              id="review-platform"
              name="platform_route"
              onChange={(event) => setPlatform(event.target.value)}
              value={platform}
            >
              {reviewPlatformRoutes.map((platformRoute) => (
                <option key={platformRoute} value={platformRoute}>
                  {platformRoute}
                </option>
              ))}
            </select>
          </label>
        </div>
        <button
          className="secondary-action"
          data-ui="review-lookup-submit"
          disabled={pending}
          type="submit"
        >
          {pending ? "Importing recent ranked matches" : "Run manual lookup preview"}
        </button>
      </form>

      {error !== null ? (
        <div
          className="support-strip"
          data-error-code={error.code}
          data-ui="review-lookup-error"
          role="alert"
        >
          <span className="label">Lookup unavailable</span>
          <span>{error.message}</span>
          {error.retryAfterSeconds !== null ? (
            <span data-ui="review-lookup-retry-after">
              Retry in about {error.retryAfterSeconds} seconds.
            </span>
          ) : null}
        </div>
      ) : null}

      {result !== null ? (
        <div data-ui="review-lookup-result">
          <p className="citation" data-ui="review-lookup-resolved">
            Resolved {result.gameName}#{result.tagLine} on {result.platform} as an
            unverified preview. Pick one completed match to review post-game.
          </p>
          <div
            aria-label="Recent ranked matches"
            className="candidate-window-list"
            data-match-count={String(result.matches.length)}
            data-ui="review-match-picker"
          >
            {result.matches.map((match) => (
              <button
                className="candidate-window-option rr-match-option-button"
                data-champion={match.champion}
                data-riot-match-id={match.riotMatchId}
                data-role={match.role}
                data-ui="review-match-option"
                data-win={String(match.win)}
                key={match.riotMatchId}
                onClick={() => setDepthDialogMatch(match)}
                type="button"
              >
                <span>
                  <strong>
                    {match.champion} · {roleLabel(match.role)}
                  </strong>
                  <small>
                    <span
                      className={match.win ? "rr-win" : "rr-loss"}
                      data-ui="review-match-result"
                    >
                      {match.win ? "Victory" : "Defeat"}
                    </span>{" "}
                    · {formatDuration(match.durationSec)} · {formatPlayedAt(match.playedAt)} ·{" "}
                    <span data-queue-id={String(match.queueId)} data-ui="review-match-queue">
                      {queueLabel(match.queueId)}
                    </span>
                  </small>
                  {match.kills !== null && match.deaths !== null && match.assists !== null ? (
                    <small className="match-statline" data-ui="review-match-kda">
                      <strong>
                        {match.kills} / {match.deaths} / {match.assists}
                      </strong>{" "}
                      KDA
                      {match.cs !== null ? (
                        <>
                          {" · "}
                          <strong>{match.cs}</strong> CS
                        </>
                      ) : null}
                    </small>
                  ) : null}
                </span>
                <span className="label" data-role={match.role} data-ui="review-match-role-badge">
                  {roleLabel(match.role)}
                </span>
              </button>
            ))}
          </div>
        </div>
      ) : null}

      {result !== null && depthDialogMatch !== null ? (
        <ReviewDepthDialog
          match={depthDialogMatch}
          onClose={() => setDepthDialogMatch(null)}
          platform={result.platform}
          puuid={result.puuid}
        />
      ) : null}
    </div>
  );
}
