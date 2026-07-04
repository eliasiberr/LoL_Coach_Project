"""VOD observation evidence: validation, storage, and minute-notebook merge.

Observations are produced off-box by the replay worker (frame capture +
vision analysis of the user's own replay) and posted as
`vod-observation-evidence-v1`. They are the strongest evidence tier the
pipeline has — literally seen on the rendered replay — but they stay
sampled frames, not continuous video, and the data notes say so.

Storage is an in-process, capped store keyed by (riot_match_id,
subject_puuid): the dev-worker flow posts observations first, then the
report request for the same match merges them into the deterministic minute
notebook as `basis: "vod_frame"` facts before synthesis runs. Durable
storage arrives with the hosted-worker phase.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Final, cast

VOD_OBSERVATION_SCHEMA_VERSION: Final[str] = "vod-observation-evidence-v1"
VOD_FACT_BASIS: Final[str] = "vod_frame"
_STORE_MAX_ENTRIES: Final[int] = 64
_MAX_OBSERVATIONS_PER_FRAME: Final[int] = 4

# Vision observation categories -> notebook fact categories the report UI knows.
_CATEGORY_MAP: Final[dict[str, str]] = {
    "positioning": "positioning",
    "fight": "combat",
    "wave": "wave",
    "objective": "objective",
    "vision": "vision",
    "minimap": "positioning",
    "hud": "general",
}

VOD_DATA_NOTE: Final[str] = (
    "VOD observations come from vision analysis of sampled rendered replay "
    "frames (not continuous video); each carries the exact game clock of its "
    "frame and only describes what was visible on screen."
)

_vod_store: dict[tuple[str, str], dict[str, object]] = {}


class VodObservationValidationError(ValueError):
    def __init__(self, reason: str) -> None:
        super().__init__(reason)
        self.reason = reason


def _require_str(payload: Mapping[str, object], field: str) -> str:
    value = payload.get(field)
    if not isinstance(value, str) or not value.strip():
        raise VodObservationValidationError(f"{field} is required")
    return value.strip()


def validate_vod_observation_evidence(payload: Mapping[str, object]) -> None:
    if payload.get("vod_schema_version") != VOD_OBSERVATION_SCHEMA_VERSION:
        raise VodObservationValidationError(
            f"vod_schema_version must be {VOD_OBSERVATION_SCHEMA_VERSION}"
        )
    _require_str(payload, "riot_match_id")
    _require_str(payload, "subject_puuid")
    _require_str(payload, "subject_champion")
    frames = payload.get("frame_observations")
    if not isinstance(frames, list) or not frames:
        raise VodObservationValidationError(
            "frame_observations must be a non-empty list"
        )
    for frame in frames:
        if not isinstance(frame, Mapping):
            raise VodObservationValidationError("each frame observation must be an object")
        if not isinstance(frame.get("game_s"), (int, float)):
            raise VodObservationValidationError("frame observations require numeric game_s")
        if not isinstance(frame.get("observations"), list):
            raise VodObservationValidationError("frame observations require an observations list")


def store_vod_observation_evidence(payload: Mapping[str, object]) -> dict[str, object]:
    validate_vod_observation_evidence(payload)
    key = (
        str(payload["riot_match_id"]).strip(),
        str(payload["subject_puuid"]).strip(),
    )
    if len(_vod_store) >= _STORE_MAX_ENTRIES and key not in _vod_store:
        _vod_store.clear()
    _vod_store[key] = dict(payload)
    frames = cast(list[object], payload["frame_observations"])
    return {
        "stored": True,
        "riot_match_id": key[0],
        "frames_analyzed": len(frames),
    }


def get_vod_observation_evidence(
    riot_match_id: str, subject_puuid: str
) -> dict[str, object] | None:
    return _vod_store.get((riot_match_id.strip(), subject_puuid.strip()))


def clear_vod_observation_store() -> None:
    _vod_store.clear()


def _clock(seconds: float) -> str:
    total = max(0, int(seconds))
    return f"{total // 60}:{total % 60:02d}"


def merge_vod_observations_into_notebook(
    notebook: dict[str, object],
    evidence: Mapping[str, object],
) -> dict[str, object]:
    """Add vod_frame facts to the notebook's minute buckets, in place.

    Facts carry the exact frame clock; minutes gain nothing when a frame
    produced no confident observations. A coverage pattern and a data note
    make the sampling honest in the report receipts.
    """

    minutes = notebook.get("minutes")
    if not isinstance(minutes, list) or not minutes:
        return notebook
    minute_rows = cast(list[dict[str, object]], minutes)
    frames = cast(list[Mapping[str, object]], evidence.get("frame_observations", []))
    covered_minutes: set[int] = set()
    merged_fact_count = 0

    for frame in frames:
        game_s = float(cast(float, frame.get("game_s", -1)))
        if game_s < 0:
            continue
        ms = int(game_s * 1000)
        index = min(int(game_s // 60), len(minute_rows) - 1)
        bucket_facts = cast(list[dict[str, object]], minute_rows[index].setdefault("facts", []))
        frame_claims = cast(list[Mapping[str, object]], frame.get("observations", []))
        added_for_frame = 0
        for observation in frame_claims:
            if added_for_frame >= _MAX_OBSERVATIONS_PER_FRAME:
                break
            claim = str(observation.get("claim", "")).strip()
            if not claim:
                continue
            category = _CATEGORY_MAP.get(str(observation.get("category", "")), "general")
            basis_note = str(observation.get("visible_basis", "")).strip()
            text = claim if claim.endswith(".") else claim + "."
            if basis_note:
                text += f" (seen on the replay: {basis_note})"
            bucket_facts.append(
                {
                    "ms": ms,
                    "timestamp": _clock(game_s),
                    "category": category,
                    "basis": VOD_FACT_BASIS,
                    "text": text,
                }
            )
            added_for_frame += 1
            merged_fact_count += 1
        minimap_read = str(frame.get("minimap_read", "")).strip()
        if minimap_read:
            bucket_facts.append(
                {
                    "ms": ms,
                    "timestamp": _clock(game_s),
                    "category": "positioning",
                    "basis": VOD_FACT_BASIS,
                    "text": f"Minimap at {_clock(game_s)}: {minimap_read}",
                }
            )
            merged_fact_count += 1
        if added_for_frame or minimap_read:
            covered_minutes.add(index)
        bucket_facts.sort(key=lambda fact: cast(int, fact.get("ms", 0)))

    patterns = notebook.get("patterns")
    if isinstance(patterns, dict):
        cast(dict[str, object], patterns)["vod_coverage"] = {
            "summary": (
                f"VOD review: {len(frames)} replay frame(s) analyzed by vision, "
                f"{merged_fact_count} visual observation(s) merged across "
                f"{len(covered_minutes)} minute(s)."
            ),
            "frames_analyzed": len(frames),
            "observations_merged": merged_fact_count,
        }
    data_notes = notebook.get("data_notes")
    if isinstance(data_notes, list) and VOD_DATA_NOTE not in data_notes:
        cast(list[object], data_notes).append(VOD_DATA_NOTE)
    return notebook
