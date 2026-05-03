from __future__ import annotations

import json
import unittest
from json import JSONDecodeError
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[4]
TDD_PATH = REPO_ROOT / "docs/specs/lol-coach-product-tdd.md"
BEADS_EXPORT_PATH = REPO_ROOT / ".beads/issues.jsonl"
CROSS_CUTTING_FR_IDS = frozenset(f"FR-CC-{index:03d}" for index in range(1, 11))


def _tdd_test_rows() -> list[tuple[str, str, str]]:
    rows: list[tuple[str, str, str]] = []

    for line in TDD_PATH.read_text(encoding="utf-8").splitlines():
        if not line.startswith("| T-"):
            continue

        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) < 6:
            continue

        test_id, layer, kind = cells[0], cells[1], cells[2]
        rows.append((test_id, layer, kind))

    return rows


def _lolc_bead_text() -> str:
    bead_chunks: list[str] = []

    for line_number, line in enumerate(
        BEADS_EXPORT_PATH.read_text(encoding="utf-8").splitlines(), start=1
    ):
        try:
            issue = json.loads(line)
        except JSONDecodeError as exc:
            raise ValueError(f"Invalid Beads JSONL at line {line_number}") from exc

        if not str(issue.get("id", "")).startswith("lolc"):
            continue

        bead_chunks.extend(str(issue.get(field, "")) for field in ("id", "title", "description"))

    return "\n".join(bead_chunks)


@pytest.mark.cc
class TestCcCoverageGate(unittest.TestCase):
    def test_cross_cutting_tdd_ids_have_bead_owners(self) -> None:
        """T-CC coverage must stay owned by executable beads, not only by docs."""
        bead_text = _lolc_bead_text()
        cc_test_ids = {
            test_id
            for test_id, layer, _kind in _tdd_test_rows()
            if layer == "CC" or test_id.startswith("T-CC-")
        }

        self.assertTrue(cc_test_ids, "TDD registry did not expose any cross-cutting test IDs")

        missing_test_ids = sorted(test_id for test_id in cc_test_ids if test_id not in bead_text)

        self.assertEqual([], missing_test_ids)

    def test_cross_cutting_fr_constraints_have_bead_owners(self) -> None:
        """FR-CC hard constraints must keep at least one Beads owner each."""
        bead_text = _lolc_bead_text()
        missing_fr_ids = sorted(fr_id for fr_id in CROSS_CUTTING_FR_IDS if fr_id not in bead_text)

        self.assertEqual([], missing_fr_ids)
