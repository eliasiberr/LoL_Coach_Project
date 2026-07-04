"""In-process VOD review job queue for the in-depth analysis tier.

A job is the request "watch this player's replay for this match and produce
vod-observation-evidence". The web app creates one when the user picks the
in-depth analysis option; the capture-host worker (`scripts/vod_worker.py`)
polls for requested jobs, claims one, drives replay capture + vision on the
machine with League installed, and reports progress back here. Ingesting the
evidence (`/vod-replay/vod-observation-evidence`) flips the job to ready.

Storage matches the vod observation store's maturity: an in-process, capped
dict keyed by (riot_match_id, subject_puuid). Durable storage arrives with the
hosted-worker phase.
"""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Final

VOD_REVIEW_JOB_STATUSES: Final[tuple[str, ...]] = (
    "requested",
    "claimed",
    "downloading_replay",
    "capturing",
    "analyzing",
    "ingesting",
    "ready",
    "failed",
)

# Worker-reported failure codes the web UI knows how to phrase honestly.
VOD_REVIEW_FAILURE_CODES: Final[tuple[str, ...]] = (
    "replay_unavailable",
    "replay_patch_mismatch",
    "capture_host_error",
    "vision_error",
    "ingest_error",
)

_JOB_STORE_MAX_ENTRIES: Final[int] = 64

_job_store: dict[tuple[str, str], dict[str, object]] = {}


class VodReviewJobError(ValueError):
    def __init__(self, reason: str, *, error_code: str = "vod_review_job_invalid") -> None:
        super().__init__(reason)
        self.reason = reason
        self.error_code = error_code


def _now_iso() -> str:
    return datetime.now(UTC).isoformat()


def _key(riot_match_id: str, subject_puuid: str) -> tuple[str, str]:
    match_id = riot_match_id.strip()
    puuid = subject_puuid.strip()
    if not match_id or not puuid:
        raise VodReviewJobError("riot_match_id and subject_puuid are required")
    return (match_id, puuid)


def request_vod_review_job(
    *,
    riot_match_id: str,
    subject_puuid: str,
    subject_champion: str,
    platform_route: str,
    evidence_already_stored: bool,
    expected_game_duration_s: float | None = None,
) -> dict[str, object]:
    """Create (or return the existing) job for one match+subject.

    Idempotent: re-requesting an in-flight job returns it unchanged, and a
    failed job is re-armed back to `requested` so the worker retries it.
    `expected_game_duration_s` (the match length from Riot data) lets the
    capture host compute an honest ETA at the measured replay speed.
    """

    key = _key(riot_match_id, subject_puuid)
    existing = _job_store.get(key)
    if existing is not None:
        if expected_game_duration_s and not existing.get("expected_game_duration_s"):
            existing["expected_game_duration_s"] = float(expected_game_duration_s)
        if evidence_already_stored and existing["status"] != "ready":
            existing["status"] = "ready"
            existing["detail"] = "vod observation evidence is already stored"
            existing["updated_at"] = _now_iso()
        elif existing["status"] == "failed":
            existing["status"] = "requested"
            existing["detail"] = "re-requested after failure"
            existing["failure_code"] = None
            existing["claimed_by"] = None
            existing["updated_at"] = _now_iso()
        return dict(existing)

    if not subject_champion.strip():
        raise VodReviewJobError("subject_champion is required")
    if len(_job_store) >= _JOB_STORE_MAX_ENTRIES:
        _job_store.clear()
    job: dict[str, object] = {
        "riot_match_id": key[0],
        "subject_puuid": key[1],
        "subject_champion": subject_champion.strip(),
        "platform_route": platform_route.strip(),
        "expected_game_duration_s": (
            float(expected_game_duration_s) if expected_game_duration_s else None
        ),
        "status": "ready" if evidence_already_stored else "requested",
        "detail": (
            "vod observation evidence is already stored"
            if evidence_already_stored
            else "waiting for a capture-host worker to claim this job"
        ),
        "failure_code": None,
        "claimed_by": None,
        "progress": {},
        "requested_at": _now_iso(),
        "updated_at": _now_iso(),
    }
    _job_store[key] = job
    return dict(job)


def get_vod_review_job(riot_match_id: str, subject_puuid: str) -> dict[str, object] | None:
    job = _job_store.get(_key(riot_match_id, subject_puuid))
    return dict(job) if job is not None else None


def claim_next_vod_review_job(worker_id: str) -> dict[str, object] | None:
    """Hand the oldest requested job to a worker; None when the queue is empty."""

    if not worker_id.strip():
        raise VodReviewJobError("worker_id is required")
    requested = [job for job in _job_store.values() if job["status"] == "requested"]
    if not requested:
        return None
    job = min(requested, key=lambda row: str(row["requested_at"]))
    job["status"] = "claimed"
    job["claimed_by"] = worker_id.strip()
    job["detail"] = f"claimed by capture-host worker {worker_id.strip()}"
    job["updated_at"] = _now_iso()
    return dict(job)


def update_vod_review_job_progress(
    *,
    riot_match_id: str,
    subject_puuid: str,
    status: str,
    detail: str = "",
    progress: dict[str, object] | None = None,
    failure_code: str | None = None,
) -> dict[str, object]:
    if status not in VOD_REVIEW_JOB_STATUSES:
        raise VodReviewJobError(
            f"status must be one of: {', '.join(VOD_REVIEW_JOB_STATUSES)}"
        )
    if failure_code is not None and failure_code not in VOD_REVIEW_FAILURE_CODES:
        raise VodReviewJobError(
            f"failure_code must be one of: {', '.join(VOD_REVIEW_FAILURE_CODES)}"
        )
    if status == "failed" and failure_code is None:
        raise VodReviewJobError("failed status requires a failure_code")
    job = _job_store.get(_key(riot_match_id, subject_puuid))
    if job is None:
        raise VodReviewJobError(
            "no vod review job exists for this match and subject",
            error_code="vod_review_job_not_found",
        )
    job["status"] = status
    if detail.strip():
        job["detail"] = detail.strip()
    if progress:
        merged = dict(job.get("progress") or {})
        merged.update(progress)
        job["progress"] = merged
    job["failure_code"] = failure_code
    job["updated_at"] = _now_iso()
    return dict(job)


def mark_vod_review_job_ready(riot_match_id: str, subject_puuid: str) -> None:
    """Evidence-ingest hook: flip any tracked job to ready. No-op without a job."""

    job = _job_store.get(_key(riot_match_id, subject_puuid))
    if job is None:
        return
    job["status"] = "ready"
    job["detail"] = "vod observation evidence stored — deep report available"
    job["failure_code"] = None
    job["updated_at"] = _now_iso()


def clear_vod_review_job_store() -> None:
    _job_store.clear()
