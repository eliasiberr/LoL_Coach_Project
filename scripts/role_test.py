#!/usr/bin/env python3
"""Role-test harness for the AI LoL Coach reviewed-moment MVP.

Drives a running API service through the full post-game review chain for one
Riot account, then archives the generated Coach Card per role so coaching
depth can be evaluated across top, jungle, mid, ADC, and support:

    resolve Riot ID -> ranked match list -> match detail + timeline
        -> verified rank context -> role/rank-calibrated Coach Card
        -> JSON + Markdown archive under docs/role-tests/results/

Usage (API must be running; see docs/role-tests/RUNBOOK.md):

    python3 scripts/role_test.py --riot-id "GameName#TAG" --platform na1
    python3 scripts/role_test.py --riot-id "GameName#TAG" --platform euw1 \
        --role jungle --count 10 --synthesis-mode model_with_fallback

The harness only talks to the local coach API. It never calls Riot or OpenAI
directly, so all key handling stays server-side. Post-game only by design.
"""

from __future__ import annotations

import argparse
import json
import sys
import urllib.error
import urllib.request
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

ROLE_BY_RIOT_POSITION = {
    "TOP": "top",
    "JUNGLE": "jungle",
    "MIDDLE": "mid",
    "BOTTOM": "adc",
    "UTILITY": "support",
}
ALL_ROLES = ("top", "jungle", "mid", "adc", "support")


class RoleTestError(RuntimeError):
    pass


def _post(
    api_base: str,
    path: str,
    body: dict[str, Any],
    *,
    tenant_id: str,
    user_id: str,
    timeout_seconds: float = 120.0,
) -> dict[str, Any]:
    request = urllib.request.Request(
        url=f"{api_base.rstrip('/')}{path}",
        data=json.dumps(body).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "X-Tenant-Id": tenant_id,
            "X-User-Id": user_id,
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout_seconds) as response:
            raw_body = response.read().decode("utf-8")
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise RoleTestError(f"{path} failed with HTTP {exc.code}: {detail[:600]}") from exc
    except urllib.error.URLError as exc:
        raise RoleTestError(
            f"Could not reach the coach API at {api_base} ({exc.reason}). "
            "Start it first - see docs/role-tests/RUNBOOK.md."
        ) from exc
    try:
        return json.loads(raw_body)
    except json.JSONDecodeError as exc:
        raise RoleTestError(f"{path} returned invalid JSON: {raw_body[:300]}") from exc


def _subject_participant(detail_payload: dict[str, Any], puuid: str) -> dict[str, Any] | None:
    info = detail_payload.get("info")
    if not isinstance(info, dict):
        return None
    participants = info.get("participants")
    if not isinstance(participants, list):
        return None
    for participant in participants:
        if isinstance(participant, dict) and participant.get("puuid") == puuid:
            return participant
    return None


def _format_ms(milliseconds: object) -> str:
    if not isinstance(milliseconds, int):
        return "?"
    total_seconds = max(0, milliseconds // 1000)
    minutes, seconds = divmod(total_seconds, 60)
    return f"{minutes:02d}:{seconds:02d}"


def _render_markdown(report_response: dict[str, Any], match_meta: dict[str, Any]) -> str:
    lines: list[str] = []
    report = report_response.get("player_match_report") or {}
    payload = report.get("report_payload") or {}
    coach_card = payload.get("coach_card") or {}
    habit = payload.get("primary_next_game_habit") or {}
    window = payload.get("review_window") or {}
    receipt = payload.get("data_receipt") or {}
    model_synthesis = payload.get("model_synthesis") or {}
    sections = model_synthesis.get("sections") or {}
    section_support = model_synthesis.get("section_support") or {}

    role = payload.get("role", "?")
    rank_band = payload.get("rank_band", "?")
    rank_tier = payload.get("rank_tier")
    rank_source = payload.get("rank_context_source", "?")

    lines.append(f"# Role Test Coach Card - {str(role).upper()}")
    lines.append("")
    lines.append(f"- Match: `{match_meta.get('riot_match_id', '?')}`")
    lines.append(
        f"- Champion: {match_meta.get('champion', '?')} | "
        f"Result: {'WIN' if match_meta.get('win') else 'LOSS'}"
    )
    lines.append(
        f"- Role: `{role}` | Rank band: `{rank_band}` | "
        f"Tier: `{rank_tier or 'unknown'}` | Rank source: `{rank_source}`"
    )
    lines.append(f"- Coaching depth: `{payload.get('coaching_depth', '?')}`")
    lines.append(f"- Role taxonomy: `{payload.get('role_taxonomy_key', '?')}`")
    lines.append(
        f"- Model synthesis: `{report_response.get('model_synthesis_status', '?')}`"
        + (
            f" (fallback reason: {report_response.get('model_synthesis_fallback_reason')})"
            if report_response.get("model_synthesis_fallback_reason")
            else ""
        )
    )
    lines.append("")

    if not report_response.get("coach_card_published"):
        lines.append("## BLOCKED - no Coach Card published")
        for check in report_response.get("quality_checks") or []:
            lines.append(f"- `{check.get('error_code')}`: {check.get('reason')}")
        return "\n".join(lines) + "\n"

    lines.append("## Reviewed moment")
    lines.append(
        f"`{_format_ms(window.get('start_ms'))}-{_format_ms(window.get('end_ms'))}` "
        f"{window.get('window_type', '?')} - {window.get('selection_reason') or ''}"
    )
    lines.append("")
    lines.append("## Coach verdict")
    lines.append(str(coach_card.get("coach_verdict", "?")))
    lines.append("")
    lines.append("## Next-game habit")
    lines.append(str(habit.get("habit_text", "?")))
    lines.append("")

    notebook = payload.get("minute_notebook") or {}
    patterns = notebook.get("patterns") or {}
    if patterns:
        lines.append("## What the numbers say (deterministic patterns)")
        for pattern_key, pattern in patterns.items():
            summary = (pattern or {}).get("summary")
            if summary:
                lines.append(f"- **{pattern_key}**: {summary}")
        lines.append("")

    minute_notes = sections.get("minute_notes") or []
    if minute_notes:
        lines.append("## Minute-by-minute coach sheet")
        for note in minute_notes:
            lines.append(
                f"- `{note.get('timestamp')}` **[{note.get('severity')}/"
                f"{note.get('category')}]** {note.get('observation')}"
            )
            if note.get("why_it_matters"):
                lines.append(f"  - Why it matters: {note.get('why_it_matters')}")
            if note.get("better_play"):
                lines.append(f"  - Do instead: {note.get('better_play')}")
            if note.get("expected_outcome"):
                lines.append(f"  - The payoff: {note.get('expected_outcome')}")
        lines.append("")

    if sections:
        lines.append("## Model synthesis depth")
        ordered_keys = (
            "game_summary",
            "game_deciding_moment",
            "top_priorities",
            "laning_review",
            "mid_late_review",
            "role_specific_review",
            "matchup_guidance",
            "build_guidance",
            "positive_notes",
            "primary_improvement",
            "next_game_habit",
            "knowledge_based_notes",
        )
        for key in ordered_keys:
            if key not in sections:
                continue
            support = section_support.get(key) or {}
            label = support.get("support_label", "?")
            lines.append(f"### {key} `[{label}]`")
            value = sections[key]
            if isinstance(value, dict):
                for sub_key, sub_value in value.items():
                    lines.append(f"- **{sub_key}**: {sub_value}")
            elif isinstance(value, list):
                for item in value:
                    if isinstance(item, dict):
                        lines.append(
                            "- " + " | ".join(f"**{k}**: {v}" for k, v in item.items())
                        )
                    else:
                        lines.append(f"- {item}")
            else:
                lines.append(str(value))
            lines.append("")
    else:
        lines.append("## Model synthesis depth")
        lines.append(
            "_Not present - deterministic timeline card only "
            f"({report_response.get('model_synthesis_status')})._"
        )
        lines.append("")

    notes = payload.get("reviewed_moment_context_notes") or []
    if notes:
        lines.append("## Context notes (build / rune / matchup)")
        for note in notes:
            lines.append(
                f"- **{note.get('note_type')}** `[{note.get('support_label')}]` "
                f"{note.get('title')}: {note.get('summary')}"
            )
        lines.append("")

    lines.append("## Known / inferred / unknown")
    for bucket in ("known", "inferred", "unknown"):
        values = coach_card.get(bucket) or []
        lines.append(f"- **{bucket}**:")
        lines.extend(f"  - {value}" for value in values)
    lines.append("")
    lines.append("## Data receipt")
    lines.append(f"- Evidence used: {len(receipt.get('evidence_used') or [])} item(s)")
    lines.append(f"- Evidence missing: {', '.join(receipt.get('evidence_missing') or []) or '-'}")
    for limit in payload.get("visible_limits") or []:
        lines.append(f"- Limit: {limit}")
    lines.append("")
    lines.append("_Post-game review only. Generated by scripts/role_test.py._")
    return "\n".join(lines) + "\n"


def run_role_test(args: argparse.Namespace) -> int:
    if "#" not in args.riot_id:
        raise RoleTestError('riot-id must look like "GameName#TAG"')
    game_name, tag_line = args.riot_id.split("#", 1)
    post = lambda path, body: _post(  # noqa: E731 - tiny local binding
        args.api,
        path,
        body,
        tenant_id=args.tenant_id,
        user_id=args.user_id,
    )

    print(f"[1/5] Resolving {game_name}#{tag_line} on {args.platform} ...")
    resolution = post(
        "/riot/puuid-resolutions",
        {"game_name": game_name, "tag_line": tag_line, "platform_route": args.platform},
    )
    puuid = resolution["puuid"]
    print(f"      puuid={puuid[:12]}... (manual unverified preview)")

    print("[2/5] Fetching verified rank context ...")
    rank_context = post(
        "/riot/verified-rank-contexts",
        {"puuid": puuid, "platform_route": args.platform},
    )
    print(
        f"      rank_tier={rank_context.get('rank_tier')} "
        f"band={rank_context.get('rank_band')} source={rank_context.get('rank_context_source')}"
    )

    print(f"[3/5] Importing up to {args.count} ranked solo matches ...")
    match_list = post(
        "/riot/match-list-imports",
        {
            "puuid": puuid,
            "platform_route": args.platform,
            "start": 0,
            "count": args.count,
            "queue": 420,
        },
    )
    match_ids = list(match_list.get("imported_match_ids") or [])
    if not match_ids:
        raise RoleTestError(
            "No ranked solo/duo matches found for this account "
            f"(status={match_list.get('status')})."
        )
    print(f"      {len(match_ids)} match id(s)")

    timestamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
    out_dir = Path(args.out) / timestamp
    out_dir.mkdir(parents=True, exist_ok=True)
    wanted_roles = {args.role} if args.role else set(ALL_ROLES)
    covered_roles: set[str] = set()
    generated = 0

    for riot_match_id in match_ids:
        if covered_roles >= wanted_roles:
            break
        print(f"[4/5] Importing detail+timeline for {riot_match_id} ...")
        imported = post(
            "/riot/match-detail-timeline-imports",
            {
                "riot_match_id": riot_match_id,
                "platform_route": args.platform,
                "source_session_id": f"role-test-{riot_match_id}",
            },
        )
        detail_payload = (imported.get("match_detail_snapshot") or {}).get("payload") or {}
        timeline_payload = (imported.get("match_timeline_snapshot") or {}).get("payload") or {}
        participant = _subject_participant(detail_payload, puuid)
        if participant is None:
            print("      subject not found in match; skipping")
            continue
        role = ROLE_BY_RIOT_POSITION.get(str(participant.get("teamPosition", "")).upper())
        if role is None or role not in wanted_roles or role in covered_roles:
            print(f"      role={role or 'unknown'} not needed; skipping")
            continue

        print(f"[5/5] Generating {role} Coach Card ({args.synthesis_mode}) ...")
        body: dict[str, Any] = {
            "match_detail_payload": detail_payload,
            "timeline_payload": timeline_payload,
            "platform_route": args.platform,
            "subject_puuid": puuid,
            "source_session_id": f"role-test-{riot_match_id}",
            "source_session_state": "post_game_eligible",
            "manual_lookup_session_id": f"manual-role-test-{riot_match_id}",
            "synthesis_mode": args.synthesis_mode,
        }
        if rank_context.get("rank_context_source") == "verified_riot_ranked_tier":
            body["rank_tier"] = rank_context.get("rank_tier")
            body["rank_context_source"] = "verified_riot_ranked_tier"
        report_response = post("/riot/timeline-coach-card-reports", body)

        match_meta = {
            "riot_match_id": riot_match_id,
            "champion": participant.get("championName"),
            "win": participant.get("win"),
            "role": role,
        }
        json_path = out_dir / f"{role}-{riot_match_id}.json"
        json_path.write_text(json.dumps(report_response, indent=2, sort_keys=True))
        markdown_path = out_dir / f"{role}-{riot_match_id}.md"
        markdown_path.write_text(_render_markdown(report_response, match_meta))
        covered_roles.add(role)
        generated += 1
        status = report_response.get("model_synthesis_status")
        published = report_response.get("coach_card_published")
        print(
            f"      -> {markdown_path} (published={published}, model={status})"
        )

    print("")
    print(f"Done. {generated} Coach Card(s) written to {out_dir}")
    missing = sorted(wanted_roles - covered_roles)
    if missing:
        print(
            f"Roles not covered by this account's recent ranked games: {', '.join(missing)}. "
            "Run again with another account, a bigger --count, or --role <role>."
        )
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--riot-id", required=True, help='Riot ID as "GameName#TAG"')
    parser.add_argument("--platform", default="na1", help="Platform route, e.g. na1, euw1, kr")
    parser.add_argument("--role", choices=ALL_ROLES, help="Only generate for one role")
    parser.add_argument("--count", type=int, default=10, help="Ranked matches to scan (1-100)")
    parser.add_argument("--api", default="http://localhost:8000", help="Coach API base URL")
    parser.add_argument("--tenant-id", default="role-test-tenant")
    parser.add_argument("--user-id", default="role-test-user")
    parser.add_argument(
        "--synthesis-mode",
        default="model_with_fallback",
        choices=("model_with_fallback", "deterministic"),
    )
    parser.add_argument("--out", default="docs/role-tests/results")
    args = parser.parse_args()
    try:
        return run_role_test(args)
    except RoleTestError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
