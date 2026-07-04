"""Minute-by-minute deterministic coach notebook derived from Riot timeline data.

Builds the "coach watching the VOD with a notepad" evidence layer: one bucket
per game minute from 0:00 to game end with observed events (kills, deaths,
wards, shopping trips, objectives, plates, level milestones), an end-of-minute
scoreboard snapshot versus the direct lane opponent (CS/gold/XP/level and a
sampled map position), plus cross-minute pattern digests (trading, deaths,
roams, vision, resets, objectives, CS, kill participation).

Everything here is deterministic and derived only from the Riot match detail
and timeline payloads. The notebook is *evidence*, not coaching prose: the
model synthesis layer turns it into minute-by-minute coaching notes, and the
report UI renders it directly as the chronological fallback when synthesis is
unavailable.

Fail-soft by design: a malformed frame or event degrades to fewer facts, never
to an exception. The notebook must never block Coach Card publication.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any, Final, cast

COACH_MINUTE_NOTEBOOK_SCHEMA_VERSION: Final[str] = "coach-minute-notebook-v1"

MAP_SIZE: Final[int] = 14_870
LANE_EDGE: Final[int] = 2_500
BASE_RADIUS: Final[int] = 3_600
RIVER_HALF_WIDTH: Final[int] = 1_650
RIVER_CENTER_MIN: Final[int] = 3_500
RIVER_CENTER_MAX: Final[int] = MAP_SIZE - 3_500
MID_HALF_WIDTH: Final[int] = 1_450
LANE_PHASE_END_MINUTE: Final[int] = 14

ROLE_BY_RIOT_POSITION: Final[dict[str, str]] = {
    "TOP": "top",
    "JUNGLE": "jungle",
    "MIDDLE": "mid",
    "BOTTOM": "adc",
    "UTILITY": "support",
}

HOME_LANE_REGION_BY_ROLE: Final[dict[str, str]] = {
    "top": "top lane",
    "mid": "mid lane",
    "adc": "bot lane",
    "support": "bot lane",
}

WARD_LABELS: Final[dict[str, str]] = {
    "YELLOW_TRINKET": "stealth ward",
    "SIGHT_WARD": "stealth ward",
    "CONTROL_WARD": "control ward",
    "BLUE_TRINKET": "farsight ward",
    "UNDEFINED": "ward",
}

# Item ids that matter for coaching narration (consumables/vision); anything
# else is counted rather than named so the notebook never guesses item names.
NAMED_ITEM_IDS: Final[dict[int, str]] = {
    2003: "health potion",
    2031: "refillable potion",
    2033: "corrupting potion",
    2055: "control ward",
    2056: "stealth ward",
    3340: "stealth ward trinket",
    3363: "farsight trinket",
    3364: "oracle lens",
    2138: "elixir of iron",
    2139: "elixir of sorcery",
    2140: "elixir of wrath",
}

DRAGON_LABELS: Final[dict[str, str]] = {
    "AIR_DRAGON": "cloud dragon",
    "EARTH_DRAGON": "mountain dragon",
    "FIRE_DRAGON": "infernal dragon",
    "WATER_DRAGON": "ocean dragon",
    "HEXTECH_DRAGON": "hextech dragon",
    "CHEMTECH_DRAGON": "chemtech dragon",
    "ELDER_DRAGON": "elder dragon",
}

MONSTER_LABELS: Final[dict[str, str]] = {
    "DRAGON": "dragon",
    "RIFTHERALD": "rift herald",
    "BARON_NASHOR": "baron",
    "HORDE": "void grubs",
    "ATAKHAN": "atakhan",
}

LEVEL_MILESTONES: Final[tuple[int, ...]] = (2, 3, 6, 11, 16)

DATA_NOTES: Final[tuple[str, ...]] = (
    "Riot timeline data samples each player's position, gold, XP and CS once "
    "per minute; position-based notes (roam, lane presence, objective "
    "proximity) are sampled snapshots, not continuous tracking.",
    "Riot does not record ward placement coordinates; ward locations are "
    "approximated by the placer's nearest once-per-minute position sample "
    "and stated as that sample, never as an exact spot.",
    "Damage totals cover champion combat only and are cumulative per minute; "
    "individual trade mechanics, spacing, cooldown usage, camera and cursor "
    "behavior are not visible without a replay or VOD upload.",
    "Shopping trips are inferred from item purchase timestamps; exact recall "
    "timing between purchases is not recorded by the Riot timeline.",
)


def _as_mapping(value: object) -> Mapping[str, object]:
    if isinstance(value, Mapping):
        return cast(Mapping[str, object], value)
    return {}


def _as_list(value: object) -> list[object]:
    if isinstance(value, list):
        return cast(list[object], value)
    return []


def _as_int(value: object, fallback: int | None = None) -> int | None:
    if isinstance(value, bool):
        return fallback
    if isinstance(value, int):
        return value
    if isinstance(value, float):
        return int(value)
    return fallback


def _as_str(value: object, fallback: str = "") -> str:
    return value if isinstance(value, str) else fallback


def clock(ms: int) -> str:
    total_seconds = max(0, ms // 1000)
    minutes, seconds = divmod(total_seconds, 60)
    return f"{minutes}:{seconds:02d}"


def minute_label(minute: int, match_duration_ms: int) -> str:
    start_ms = minute * 60_000
    end_ms = min((minute + 1) * 60_000, match_duration_ms)
    return f"{clock(start_ms)}–{clock(end_ms)}"


def classify_position(x: int, y: int, *, subject_team_id: int | None) -> str:
    """Map Summoner's Rift coordinates to a coach-friendly region label.

    Blue side (team 100) bases bottom-left, red side (team 200) top-right.
    """

    blue_is_subject = subject_team_id == 100
    if x <= BASE_RADIUS and y <= BASE_RADIUS:
        return "own base" if blue_is_subject else "enemy base"
    if x >= MAP_SIZE - BASE_RADIUS and y >= MAP_SIZE - BASE_RADIUS:
        return "enemy base" if blue_is_subject else "own base"
    # Lane corridors hug the map edges; check them before the river band so the
    # bot/top lane corners (which also sit on the anti-diagonal) stay lanes.
    if x <= LANE_EDGE or y >= MAP_SIZE - LANE_EDGE:
        return "top lane"
    if y <= LANE_EDGE or x >= MAP_SIZE - LANE_EDGE:
        return "bot lane"
    in_river_band = abs((x + y) - MAP_SIZE) <= RIVER_HALF_WIDTH
    in_map_center = (
        RIVER_CENTER_MIN <= x <= RIVER_CENTER_MAX
        and RIVER_CENTER_MIN <= y <= RIVER_CENTER_MAX
    )
    if abs(x - y) <= MID_HALF_WIDTH:
        return "mid lane"
    if in_river_band and in_map_center:
        return "top river (Baron side)" if y > x else "bottom river (Dragon side)"
    below_mid_diagonal = x > y
    if blue_is_subject:
        side = "own jungle" if x + y < MAP_SIZE else "enemy jungle"
    else:
        side = "enemy jungle" if x + y < MAP_SIZE else "own jungle"
    quadrant = "bot side" if below_mid_diagonal else "top side"
    return f"{side} ({quadrant})"


class _Participant:
    __slots__ = ("participant_id", "puuid", "champion", "team_id", "position", "role")

    def __init__(self, payload: Mapping[str, object]) -> None:
        self.participant_id = _as_int(payload.get("participantId"), 0) or 0
        self.puuid = _as_str(payload.get("puuid"))
        self.champion = _as_str(payload.get("championName"), "Unknown")
        self.team_id = _as_int(payload.get("teamId"))
        self.position = _as_str(payload.get("teamPosition")).upper()
        self.role = ROLE_BY_RIOT_POSITION.get(self.position, "unknown")


def _participants(match_detail_payload: Mapping[str, object]) -> list[_Participant]:
    info = _as_mapping(match_detail_payload.get("info"))
    rows: list[_Participant] = []
    for raw in _as_list(info.get("participants")):
        participant = _Participant(_as_mapping(raw))
        if participant.participant_id > 0:
            rows.append(participant)
    return rows


def _frames(timeline_payload: Mapping[str, object]) -> list[Mapping[str, object]]:
    info = _as_mapping(timeline_payload.get("info"))
    return [_as_mapping(frame) for frame in _as_list(info.get("frames"))]


def _events(timeline_payload: Mapping[str, object]) -> list[Mapping[str, object]]:
    events: list[Mapping[str, object]] = []
    for frame in _frames(timeline_payload):
        events.extend(_as_mapping(event) for event in _as_list(frame.get("events")))
    return sorted(events, key=lambda event: _as_int(event.get("timestamp"), 0) or 0)


def _participant_frame(
    frame: Mapping[str, object], participant_id: int
) -> Mapping[str, object]:
    return _as_mapping(_as_mapping(frame.get("participantFrames")).get(str(participant_id)))


def _frame_stat(pframe: Mapping[str, object], key: str) -> int | None:
    return _as_int(pframe.get(key))

def _frame_cs(pframe: Mapping[str, object]) -> int | None:
    minions = _as_int(pframe.get("minionsKilled"))
    jungle = _as_int(pframe.get("jungleMinionsKilled"))
    if minions is None and jungle is None:
        return None
    return (minions or 0) + (jungle or 0)


def _frame_damage(pframe: Mapping[str, object]) -> tuple[int | None, int | None]:
    damage_stats = _as_mapping(pframe.get("damageStats"))
    return (
        _as_int(damage_stats.get("totalDamageDoneToChampions")),
        _as_int(damage_stats.get("totalDamageTaken")),
    )


def _frame_position(pframe: Mapping[str, object]) -> tuple[int, int] | None:
    position = _as_mapping(pframe.get("position"))
    x = _as_int(position.get("x"))
    y = _as_int(position.get("y"))
    if x is None or y is None:
        return None
    return x, y


def _event_position(event: Mapping[str, object]) -> tuple[int, int] | None:
    position = _as_mapping(event.get("position"))
    x = _as_int(position.get("x"))
    y = _as_int(position.get("y"))
    if x is None or y is None:
        return None
    return x, y


def _assist_ids(event: Mapping[str, object]) -> tuple[int, ...]:
    ids: list[int] = []
    for raw in _as_list(event.get("assistingParticipantIds")):
        value = _as_int(raw)
        if value is not None:
            ids.append(value)
    return tuple(ids)


def _fact(
    ms: int,
    category: str,
    text: str,
    *,
    basis: str = "event",
) -> dict[str, object]:
    return {
        "ms": ms,
        "timestamp": clock(ms),
        "category": category,
        "basis": basis,
        "text": text,
    }


def _monster_label(event: Mapping[str, object]) -> str:
    monster_type = _as_str(event.get("monsterType"))
    if monster_type == "DRAGON":
        sub_type = _as_str(event.get("monsterSubType"))
        return DRAGON_LABELS.get(sub_type, "dragon")
    return MONSTER_LABELS.get(monster_type, monster_type.lower() or "objective")


def _nearest_frame_at_or_before(
    frames: list[Mapping[str, object]], timestamp_ms: int
) -> Mapping[str, object] | None:
    chosen: Mapping[str, object] | None = None
    chosen_ts = -1
    for frame in frames:
        frame_ts = _as_int(frame.get("timestamp"), 0) or 0
        if frame_ts > timestamp_ms or frame_ts < chosen_ts:
            continue
        chosen = frame
        chosen_ts = frame_ts
    return chosen


def _nearest_frame(
    frames: list[Mapping[str, object]], timestamp_ms: int
) -> Mapping[str, object] | None:
    """Closest frame in either direction — for events between samples (e.g. a
    0:38 ward, where the 1:00 sample is more informative than the 0:00 one)."""

    chosen: Mapping[str, object] | None = None
    best_delta: int | None = None
    for frame in frames:
        frame_ts = _as_int(frame.get("timestamp"), 0) or 0
        delta = abs(frame_ts - timestamp_ms)
        if best_delta is None or delta < best_delta:
            chosen = frame
            best_delta = delta
    return chosen


def build_coach_minute_notebook(
    *,
    match_detail_payload: Mapping[str, object],
    timeline_payload: Mapping[str, object],
    subject_puuid: str,
) -> dict[str, object]:
    """Build the chronological minute notebook for one subject player.

    Returns an empty-but-valid notebook when the subject cannot be located so
    callers never need a special case.
    """

    participants = _participants(match_detail_payload)
    subject = next((row for row in participants if row.puuid == subject_puuid), None)
    info = _as_mapping(match_detail_payload.get("info"))
    duration_sec = _as_int(info.get("gameDuration"), 0) or 0
    match_duration_ms = max(duration_sec * 1000, 1)

    if subject is None:
        return {
            "notebook_schema_version": COACH_MINUTE_NOTEBOOK_SCHEMA_VERSION,
            "status": "subject_not_found",
            "minutes": [],
            "patterns": {},
            "data_notes": list(DATA_NOTES),
        }

    by_id = {row.participant_id: row for row in participants}
    opponent = next(
        (
            row
            for row in participants
            if row.team_id != subject.team_id and row.position == subject.position
        ),
        None,
    )
    allies = [row for row in participants if row.team_id == subject.team_id]
    enemies = [row for row in participants if row.team_id != subject.team_id]

    subject_result = "unknown"
    for raw in _as_list(info.get("participants")):
        payload = _as_mapping(raw)
        if _as_str(payload.get("puuid")) == subject_puuid:
            win = payload.get("win")
            subject_result = "win" if win is True else "loss" if win is False else "unknown"
            break

    frames = _frames(timeline_payload)
    events = _events(timeline_payload)
    total_minutes = max(1, -(-match_duration_ms // 60_000))

    minutes: list[dict[str, object]] = [
        {
            "minute": minute,
            "label": minute_label(minute, match_duration_ms),
            "start_ms": minute * 60_000,
            "end_ms": min((minute + 1) * 60_000, match_duration_ms),
            "snapshot": None,
            "facts": [],
        }
        for minute in range(total_minutes)
    ]

    def bucket_for(ms: int) -> dict[str, object] | None:
        index = min(max(ms, 0) // 60_000, total_minutes - 1)
        return minutes[index]

    def add_fact(ms: int, category: str, text: str, *, basis: str = "event") -> None:
        bucket = bucket_for(ms)
        if bucket is not None:
            cast(list[dict[str, object]], bucket["facts"]).append(
                _fact(ms, category, text, basis=basis)
            )

    def champion_of(participant_id: int | None) -> str:
        if participant_id is None or participant_id == 0:
            return "a minion/tower"
        row = by_id.get(participant_id)
        return row.champion if row is not None else f"player {participant_id}"

    def region_of(position: tuple[int, int] | None) -> str | None:
        if position is None:
            return None
        return classify_position(position[0], position[1], subject_team_id=subject.team_id)

    def sampled_location_note(ms: int) -> str:
        # Riot ward events carry no coordinates; approximate with the subject's
        # closest once-per-minute position sample, named as that sample.
        nearest = _nearest_frame(frames, ms)
        if nearest is None:
            return ""
        region = region_of(
            _frame_position(_participant_frame(nearest, subject.participant_id))
        )
        if region is None:
            return ""
        sample_ts = _as_int(nearest.get("timestamp"), 0) or 0
        return f" — your nearest position sample ({clock(sample_ts)}) was {region}"

    # ------------------------------------------------------------------
    # Per-minute snapshots vs the lane opponent.
    # ------------------------------------------------------------------
    prior_subject_damage: tuple[int, int] | None = None
    prior_opponent_damage: int | None = None
    trade_minutes: list[dict[str, object]] = []
    position_by_minute: dict[int, str] = {}

    for frame in frames:
        frame_ts = _as_int(frame.get("timestamp"), 0) or 0
        minute = frame_ts // 60_000
        if frame_ts == 0 or minute == 0:
            # The 0:00 frame is pre-minions; skip snapshotting it.
            prior = _participant_frame(frame, subject.participant_id)
            damage = _frame_damage(prior)
            if damage[0] is not None and damage[1] is not None:
                prior_subject_damage = (damage[0] or 0, damage[1] or 0)
            if opponent is not None:
                opp_frame = _participant_frame(frame, opponent.participant_id)
                prior_opponent_damage = _frame_damage(opp_frame)[0]
            continue
        # A frame at 60_000 closes minute 0; the final partial frame closes the
        # last bucket rather than overwriting the one before it.
        bucket_index = min((frame_ts - 1) // 60_000, total_minutes - 1)
        bucket = minutes[bucket_index]

        pframe = _participant_frame(frame, subject.participant_id)
        if not pframe:
            continue
        cs = _frame_cs(pframe)
        gold = _frame_stat(pframe, "totalGold")
        xp = _frame_stat(pframe, "xp")
        level = _frame_stat(pframe, "level")
        current_gold = _frame_stat(pframe, "currentGold")
        position = _frame_position(pframe)
        region = region_of(position)
        if region is not None:
            position_by_minute[bucket_index] = region

        snapshot: dict[str, object] = {
            "at": clock(frame_ts),
            "cs": cs,
            "level": level,
            "total_gold": gold,
            "unspent_gold": current_gold,
            "position_region": region,
        }

        if opponent is not None:
            opp_frame = _participant_frame(frame, opponent.participant_id)
            if opp_frame:
                opp_cs = _frame_cs(opp_frame)
                opp_gold = _frame_stat(opp_frame, "totalGold")
                opp_xp = _frame_stat(opp_frame, "xp")
                opp_level = _frame_stat(opp_frame, "level")
                snapshot["opponent_level"] = opp_level
                if cs is not None and opp_cs is not None:
                    snapshot["cs_diff"] = cs - opp_cs
                if gold is not None and opp_gold is not None:
                    snapshot["gold_diff"] = gold - opp_gold
                if xp is not None and opp_xp is not None:
                    snapshot["xp_diff"] = xp - opp_xp

        # Champion-damage exchanged during this minute (cumulative deltas).
        damage_done, damage_taken = _frame_damage(pframe)
        if (
            damage_done is not None
            and damage_taken is not None
            and prior_subject_damage is not None
        ):
            done_delta = max(0, damage_done - prior_subject_damage[0])
            taken_delta = max(0, damage_taken - prior_subject_damage[1])
            opp_done_delta: int | None = None
            if opponent is not None and prior_opponent_damage is not None:
                opp_frame = _participant_frame(frame, opponent.participant_id)
                opp_done = _frame_damage(opp_frame)[0]
                if opp_done is not None:
                    opp_done_delta = max(0, opp_done - prior_opponent_damage)
            snapshot["champ_damage_dealt"] = done_delta
            snapshot["damage_taken"] = taken_delta
            if opp_done_delta is not None:
                snapshot["opponent_champ_damage_dealt"] = opp_done_delta
            if bucket_index < LANE_PHASE_END_MINUTE:
                trade_minutes.append(
                    {
                        "minute": bucket_index,
                        "dealt": done_delta,
                        "opponent_dealt": opp_done_delta,
                        "taken": taken_delta,
                    }
                )
        if damage_done is not None and damage_taken is not None:
            prior_subject_damage = (damage_done, damage_taken)
        if opponent is not None:
            opp_frame = _participant_frame(frame, opponent.participant_id)
            opp_done = _frame_damage(opp_frame)[0]
            if opp_done is not None:
                prior_opponent_damage = opp_done

        bucket["snapshot"] = snapshot

    # ------------------------------------------------------------------
    # Event facts.
    # ------------------------------------------------------------------
    subject_deaths: list[dict[str, object]] = []
    subject_kills = 0
    subject_assists = 0
    team_kills = 0
    ward_placements: list[dict[str, object]] = []
    control_wards_bought = 0
    reset_minutes: list[int] = []
    last_purchase_minute: int | None = None
    subject_level_at: dict[int, int] = {}
    opponent_level_at: dict[int, int] = {}
    objective_rows: list[dict[str, object]] = []
    plates_taken = 0
    plates_lost = 0

    for event in events:
        event_type = _as_str(event.get("type"))
        ts = _as_int(event.get("timestamp"), 0) or 0

        if event_type == "CHAMPION_KILL":
            killer_id = _as_int(event.get("killerId"))
            victim_id = _as_int(event.get("victimId"))
            assists = _assist_ids(event)
            killer = by_id.get(killer_id or -1)
            if killer is not None and killer.team_id == subject.team_id:
                team_kills += 1
            region = region_of(_event_position(event))
            region_text = f" in the {region}" if region is not None else ""

            if victim_id == subject.participant_id:
                unspent: int | None = None
                nearest = _nearest_frame_at_or_before(frames, ts)
                if nearest is not None:
                    unspent = _frame_stat(
                        _participant_frame(nearest, subject.participant_id), "currentGold"
                    )
                gold_note = (
                    f" while holding {unspent}g unspent"
                    if unspent is not None and unspent >= 600
                    else ""
                )
                helpers = len(assists)
                helper_note = f" (+{helpers} assisting)" if helpers > 0 else " (solo kill for them)"
                add_fact(
                    ts,
                    "death",
                    (
                        f"Died to {champion_of(killer_id)}{helper_note}"
                        f"{region_text}{gold_note}."
                    ),
                )
                subject_deaths.append(
                    {
                        "ms": ts,
                        "timestamp": clock(ts),
                        "killer": champion_of(killer_id),
                        "assist_count": len(assists),
                        "region": region,
                        "unspent_gold": unspent,
                    }
                )
            elif killer_id == subject.participant_id:
                subject_kills += 1
                assist_note = (
                    f" with {len(assists)} teammate(s)" if assists else " (solo)"
                )
                add_fact(
                    ts,
                    "combat",
                    f"Killed {champion_of(victim_id)}{region_text}{assist_note}.",
                )
            elif subject.participant_id in assists:
                subject_assists += 1
                add_fact(
                    ts,
                    "combat",
                    f"Assisted killing {champion_of(victim_id)}{region_text}.",
                )

        elif event_type == "WARD_PLACED":
            creator_id = _as_int(event.get("creatorId"))
            if creator_id != subject.participant_id:
                continue
            ward_type = _as_str(event.get("wardType"), "UNDEFINED")
            if ward_type == "TEEMO_MUSHROOM":
                continue
            label = WARD_LABELS.get(ward_type, "ward")
            location_note = sampled_location_note(ts)
            ward_placements.append({"ms": ts, "type": ward_type})
            add_fact(
                ts,
                "vision",
                f"Placed a {label} (ward #{len(ward_placements)} this game)"
                f"{location_note}.",
            )

        elif event_type == "WARD_KILL":
            if _as_int(event.get("killerId")) != subject.participant_id:
                continue
            ward_type = _as_str(event.get("wardType"), "UNDEFINED")
            label = WARD_LABELS.get(ward_type, "ward")
            location_note = sampled_location_note(ts)
            add_fact(ts, "vision", f"Cleared an enemy {label}{location_note}.")

        elif event_type == "ITEM_PURCHASED":
            if _as_int(event.get("participantId")) != subject.participant_id:
                continue
            item_id = _as_int(event.get("itemId"), 0) or 0
            minute = ts // 60_000
            if item_id == 2055:
                control_wards_bought += 1
                add_fact(
                    ts,
                    "reset",
                    f"Bought a control ward (#{control_wards_bought} this game).",
                )
            if minute != last_purchase_minute:
                if minute > 0:
                    reset_minutes.append(minute)
                    add_fact(
                        ts,
                        "reset",
                        "Shopping trip: item purchases recorded this minute "
                        "(reset inferred from purchase timing).",
                        basis="inferred",
                    )
                last_purchase_minute = minute

        elif event_type == "LEVEL_UP":
            participant_id = _as_int(event.get("participantId"))
            level = _as_int(event.get("level"))
            if level is None:
                continue
            if participant_id == subject.participant_id:
                subject_level_at[level] = ts
                if level in LEVEL_MILESTONES:
                    add_fact(ts, "level", f"Reached level {level}.")
            elif opponent is not None and participant_id == opponent.participant_id:
                opponent_level_at[level] = ts
                if level in LEVEL_MILESTONES:
                    add_fact(
                        ts,
                        "level",
                        f"Lane opponent ({opponent.champion}) reached level {level}.",
                    )

        elif event_type == "ELITE_MONSTER_KILL":
            killer_team = _as_int(event.get("killerTeamId"))
            killer_id = _as_int(event.get("killerId"))
            assists = _assist_ids(event)
            label = _monster_label(event)
            took_it = killer_team == subject.team_id
            if killer_team is None and killer_id is not None:
                killer_row = by_id.get(killer_id)
                took_it = killer_row is not None and killer_row.team_id == subject.team_id
            involved = subject.participant_id == killer_id or (
                subject.participant_id in assists
            )
            nearest = _nearest_frame_at_or_before(frames, ts)
            subject_region: str | None = None
            if nearest is not None:
                subject_region = region_of(
                    _frame_position(_participant_frame(nearest, subject.participant_id))
                )
            event_region = region_of(_event_position(event))
            if involved:
                presence = "you were credited on it"
            elif subject_region is not None and event_region == subject_region:
                presence = f"you were in the area ({subject_region}, sampled position)"
            elif subject_region is not None:
                presence = f"your sampled position was {subject_region}"
            else:
                presence = "your position at that moment is not recorded"
            side = "Your team" if took_it else "The enemy team"
            add_fact(ts, "objective", f"{side} took {label} — {presence}.")
            objective_rows.append(
                {
                    "ms": ts,
                    "timestamp": clock(ts),
                    "objective": label,
                    "taken_by_own_team": took_it,
                    "subject_credited": involved,
                    "subject_region": subject_region,
                }
            )

        elif event_type == "TURRET_PLATE_DESTROYED":
            lane_type = _as_str(event.get("laneType"))
            lane_label = {
                "TOP_LANE": "top",
                "MID_LANE": "mid",
                "BOT_LANE": "bot",
            }.get(lane_type, "a")
            owner_team = _as_int(event.get("teamId"))
            if owner_team == subject.team_id:
                plates_lost += 1
                add_fact(ts, "wave", f"Your team lost a {lane_label} lane turret plate.")
            else:
                plates_taken += 1
                add_fact(ts, "wave", f"Your team took a {lane_label} lane turret plate.")

        elif event_type == "BUILDING_KILL":
            building = _as_str(event.get("buildingType"))
            if building != "TOWER_BUILDING":
                continue
            lane_type = _as_str(event.get("laneType"))
            lane_label = {
                "TOP_LANE": "top",
                "MID_LANE": "mid",
                "BOT_LANE": "bot",
            }.get(lane_type, "a")
            owner_team = _as_int(event.get("teamId"))
            lost = owner_team == subject.team_id
            side = "Your team lost" if lost else "Your team destroyed"
            add_fact(ts, "objective", f"{side} a {lane_label} lane tower.")

        elif event_type == "CHAMPION_SPECIAL_KILL":
            if _as_int(event.get("killerId")) != subject.participant_id:
                continue
            if _as_str(event.get("killType")) == "KILL_FIRST_BLOOD":
                add_fact(ts, "combat", "You drew first blood.")

    # ------------------------------------------------------------------
    # Roam detection from sampled lane presence (laning phase only).
    # ------------------------------------------------------------------
    home_region = HOME_LANE_REGION_BY_ROLE.get(subject.role)
    # Standing in the river adjacent to your own lane is normal ward coverage,
    # not a roam; only cross-map presence counts.
    adjacent_regions_by_role: dict[str, set[str]] = {
        "top": {"top river (Baron side)"},
        "mid": {"top river (Baron side)", "bottom river (Dragon side)"},
        "adc": {"bottom river (Dragon side)"},
        "support": {"bottom river (Dragon side)"},
    }
    non_roam_regions = {home_region, "own base"} | adjacent_regions_by_role.get(
        subject.role, set()
    )
    roam_rows: list[dict[str, object]] = []
    if home_region is not None and subject.role != "jungle":
        lane_phase_last_minute = min(LANE_PHASE_END_MINUTE, total_minutes) - 1
        for minute_index in range(1, lane_phase_last_minute + 1):
            region = position_by_minute.get(minute_index)
            if region is None or region in non_roam_regions:
                continue
            sample_ms = (minute_index + 1) * 60_000
            outcome = "no kill, assist, death or ward recorded around it"
            window_start = sample_ms - 90_000
            window_end = sample_ms + 30_000
            bucket = minutes[minute_index]
            for fact in cast(list[dict[str, object]], bucket["facts"]):
                category = _as_str(fact.get("category"))
                if category in {"combat", "death", "vision"}:
                    outcome = f"nearby outcome: {_as_str(fact.get('text'))}"
                    break
            roam_rows.append(
                {
                    "minute": minute_index,
                    "sampled_at": clock(min(sample_ms, match_duration_ms)),
                    "region": region,
                    "outcome": outcome,
                    "window_ms": [window_start, window_end],
                }
            )
            add_fact(
                min(sample_ms, match_duration_ms) - 1,
                "roam",
                (
                    f"Sampled position away from {home_region}: {region} "
                    "(roam or rotation in progress)."
                ),
                basis="inferred",
            )

    # ------------------------------------------------------------------
    # Cross-minute pattern digests.
    # ------------------------------------------------------------------
    patterns: dict[str, object] = {}

    if trade_minutes:
        won = [
            row
            for row in trade_minutes
            if isinstance(row.get("opponent_dealt"), int)
            and cast(int, row["dealt"]) > cast(int, row["opponent_dealt"]) + 100
        ]
        lost = [
            row
            for row in trade_minutes
            if isinstance(row.get("opponent_dealt"), int)
            and cast(int, row["opponent_dealt"]) > cast(int, row["dealt"]) + 100
        ]
        heaviest = max(
            (row for row in trade_minutes if isinstance(row.get("opponent_dealt"), int)),
            key=lambda row: cast(int, row["opponent_dealt"]) - cast(int, row["dealt"]),
            default=None,
        )
        summary = (
            f"Laning-phase trade pressure (champion damage per minute, you vs lane "
            f"opponent): you out-damaged them in {len(won)} minute(s), they "
            f"out-damaged you in {len(lost)} minute(s)."
        )
        if heaviest is not None and cast(int, heaviest["opponent_dealt"]) - cast(
            int, heaviest["dealt"]
        ) > 200:
            summary += (
                f" Worst trade minute: minute {heaviest['minute']} "
                f"(you {heaviest['dealt']} vs their {heaviest['opponent_dealt']} champion damage)."
            )
        patterns["trading"] = {
            "summary": summary,
            "minutes_won": [row["minute"] for row in won],
            "minutes_lost": [row["minute"] for row in lost],
        }

    if subject_deaths:
        early_deaths = [row for row in subject_deaths if cast(int, row["ms"]) < 840_000]
        greedy_deaths = [
            row
            for row in subject_deaths
            if isinstance(row.get("unspent_gold"), int)
            and cast(int, row["unspent_gold"]) >= 600
        ]
        region_counts: dict[str, int] = {}
        for row in subject_deaths:
            region = row.get("region")
            if isinstance(region, str):
                region_counts[region] = region_counts.get(region, 0) + 1
        repeat_region = max(region_counts.items(), key=lambda item: item[1], default=None)
        summary = (
            f"{len(subject_deaths)} death(s) total, {len(early_deaths)} before 14:00."
        )
        if repeat_region is not None and repeat_region[1] >= 2:
            summary += f" {repeat_region[1]} of them in the {repeat_region[0]}."
        if greedy_deaths:
            summary += (
                f" {len(greedy_deaths)} death(s) while holding 600g+ unspent — item "
                "power sitting in your wallet instead of your build."
            )
        patterns["deaths"] = {
            "summary": summary,
            "deaths": subject_deaths,
        }
    else:
        patterns["deaths"] = {"summary": "Deathless game.", "deaths": []}

    ward_count = len(ward_placements)
    longest_gap_ms = 0
    longest_gap_span: tuple[int, int] | None = None
    vision_window_start = 180_000
    vision_window_end = min(match_duration_ms, 1_500_000)
    if vision_window_end > vision_window_start:
        marks = (
            [vision_window_start]
            + [
                cast(int, row["ms"])
                for row in ward_placements
                if vision_window_start <= cast(int, row["ms"]) <= vision_window_end
            ]
            + [vision_window_end]
        )
        for earlier, later in zip(marks, marks[1:], strict=False):
            if later - earlier > longest_gap_ms:
                longest_gap_ms = later - earlier
                longest_gap_span = (earlier, later)
    vision_summary = (
        f"{ward_count} ward(s) placed, {control_wards_bought} control ward(s) bought."
    )
    if longest_gap_span is not None and longest_gap_ms >= 240_000:
        vision_summary += (
            f" Longest stretch with no ward placed: {clock(longest_gap_span[0])}"
            f"–{clock(longest_gap_span[1])} ({longest_gap_ms // 60_000} minutes)."
        )
    patterns["vision"] = {
        "summary": vision_summary,
        "wards_placed": ward_count,
        "control_wards_bought": control_wards_bought,
    }

    if roam_rows:
        patterns["roams"] = {
            "summary": (
                f"{len(roam_rows)} sampled roam/rotation window(s) away from "
                f"{home_region} during the laning phase."
            ),
            "roams": roam_rows,
        }
    elif home_region is not None and subject.role != "jungle":
        patterns["roams"] = {
            "summary": (
                "No sampled roam windows: every laning-phase position sample was in "
                f"{home_region} or own base."
            ),
            "roams": [],
        }

    if reset_minutes:
        reset_list = ", ".join(str(minute) for minute in reset_minutes[:12])
        reset_suffix = "…" if len(reset_minutes) > 12 else ""
        patterns["resets"] = {
            "summary": f"Shopping trips inferred at minute(s) {reset_list}{reset_suffix}.",
            "reset_minutes": reset_minutes,
        }

    if objective_rows:
        own = [row for row in objective_rows if row["taken_by_own_team"]]
        credited = [row for row in objective_rows if row["subject_credited"]]
        patterns["objectives"] = {
            "summary": (
                f"{len(objective_rows)} major objective(s): your team took {len(own)}, "
                f"you were credited on {len(credited)}."
            ),
            "objectives": objective_rows,
        }

    cs_checkpoints: dict[str, int | None] = {}
    for label, ms in (("5", 300_000), ("10", 600_000), ("15", 900_000), ("20", 1_200_000)):
        if ms > match_duration_ms:
            cs_checkpoints[f"cs_at_{label}"] = None
            continue
        nearest = _nearest_frame_at_or_before(frames, ms)
        cs_checkpoints[f"cs_at_{label}"] = (
            _frame_cs(_participant_frame(nearest, subject.participant_id))
            if nearest is not None
            else None
        )
    patterns["cs"] = {
        "summary": (
            "CS checkpoints — "
            + ", ".join(
                f"{key.replace('cs_at_', '')} min: {value if value is not None else 'n/a'}"
                for key, value in cs_checkpoints.items()
            )
            + (
                ". CS is a secondary metric for a support; wave state facts matter "
                "more than raw CS here."
                if subject.role == "support"
                else "."
            )
        ),
        **cs_checkpoints,
    }

    kp = subject_kills + subject_assists
    patterns["kill_participation"] = {
        "summary": (
            f"You finished with {subject_kills} kill(s) + {subject_assists} assist(s) "
            f"across {team_kills} team kill(s)"
            + (
                f" — {round(100 * kp / team_kills)}% kill participation."
                if team_kills > 0
                else "."
            )
        ),
        "kills": subject_kills,
        "assists": subject_assists,
        "team_kills": team_kills,
    }

    patterns["plates"] = {
        "summary": (
            f"Turret plates: your team took {plates_taken}, lost {plates_lost}."
        ),
        "taken": plates_taken,
        "lost": plates_lost,
    }

    return {
        "notebook_schema_version": COACH_MINUTE_NOTEBOOK_SCHEMA_VERSION,
        "status": "built",
        "subject": {
            "participant_id": subject.participant_id,
            "champion": subject.champion,
            "role": subject.role,
            "team_id": subject.team_id,
        },
        "lane_opponent": (
            {
                "participant_id": opponent.participant_id,
                "champion": opponent.champion,
                "role": opponent.role,
            }
            if opponent is not None
            else None
        ),
        "match_context": {
            "duration_seconds": duration_sec,
            "result": subject_result,
            "queue_id": _as_int(info.get("queueId")),
            "game_version": _as_str(info.get("gameVersion")),
            "subject_team": [
                {"champion": row.champion, "role": row.role} for row in allies
            ],
            "enemy_team": [
                {"champion": row.champion, "role": row.role} for row in enemies
            ],
        },
        "minutes": minutes,
        "patterns": patterns,
        "data_notes": list(DATA_NOTES),
    }


def flatten_notebook_text(notebook: Mapping[str, object]) -> str:
    """All human-readable notebook text, used to authorize model prose terms."""

    parts: list[str] = []

    def _walk(value: object) -> None:
        if isinstance(value, str):
            parts.append(value)
        elif isinstance(value, Mapping):
            for item in cast(Mapping[str, object], value).values():
                _walk(item)
        elif isinstance(value, Sequence) and not isinstance(value, (str, bytes)):
            for item in cast(Sequence[object], value):
                _walk(item)

    _walk(cast(Any, notebook))
    return " ".join(parts)
