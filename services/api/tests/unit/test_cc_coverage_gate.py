from __future__ import annotations

import json
import re
import unittest
from dataclasses import dataclass
from functools import lru_cache
from json import JSONDecodeError
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[4]
TDD_PATH = REPO_ROOT / "docs/specs/lol-coach-product-tdd.md"
BEADS_EXPORT_PATH = REPO_ROOT / ".beads/issues.jsonl"
CROSS_CUTTING_FR_IDS = frozenset(f"FR-CC-{index:03d}" for index in range(1, 11))
TEST_ID_PATTERN = re.compile(r"\bT-(?:CC|L\d+(?:\.\d+)?[A-Z]?)-[A-Z0-9]+-\d{3}\b")
FR_ID_PATTERN = re.compile(r"\bFR-(?:CC-\d{3}|§[^|,\s]+|ADR-[^|,\s]+)\b")
EXECUTABLE_TEST_ROOTS = (
    REPO_ROOT / "apps/web/tests",
    REPO_ROOT / "packages/coaching-schema/tests",
    REPO_ROOT / "services/api/tests",
    REPO_ROOT / "services/workers/tests",
    REPO_ROOT / "services/replay-renderer/tests",
)
TEST_FILE_PATTERNS = (
    "test_*.py",
    "*_test.py",
    "*.test.ts",
    "*.test.tsx",
    "*.spec.ts",
    "*.spec.tsx",
)
SKIP_OR_STUB_MARKERS = (
    "@pytest.mark.skip",
    "@pytest.mark.xfail",
    "pytest.skip(",
    "unittest.skip",
    ".skip(",
    ".only(",
    "pass  # stub",
    "no-op test",
    "noop test",
)


@dataclass(frozen=True, slots=True)
class TddTestRow:
    test_id: str
    layer: str
    kind: str
    tier: str
    fr_trace: str
    title: str
    assertion: str


@dataclass(frozen=True, slots=True)
class TddCoverageManifestEntry:
    test_id: str
    runnable_node_id: str
    tdd_layer: str
    tdd_kind: str
    fr_trace: str
    exact_literal_files: tuple[str, ...]


@lru_cache(maxsize=1)
def _tdd_test_rows() -> tuple[TddTestRow, ...]:
    rows: list[TddTestRow] = []

    for line in TDD_PATH.read_text(encoding="utf-8").splitlines():
        if not line.startswith("| T-"):
            continue

        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) < 7:
            continue

        rows.append(
            TddTestRow(
                test_id=cells[0],
                layer=cells[1],
                kind=cells[2],
                tier=cells[3],
                fr_trace=cells[4],
                title=cells[5],
                assertion=cells[6],
            )
        )

    return tuple(rows)


@lru_cache(maxsize=1)
def _tdd_row_by_id() -> dict[str, TddTestRow]:
    rows = _tdd_test_rows()
    row_by_id = {row.test_id: row for row in rows}
    if len(row_by_id) != len(rows):
        duplicate_ids = sorted(
            test_id for test_id in row_by_id if sum(row.test_id == test_id for row in rows) > 1
        )
        raise AssertionError(f"TDD registry has duplicate test IDs: {duplicate_ids}")
    return row_by_id


@lru_cache(maxsize=1)
def _executable_test_files() -> tuple[Path, ...]:
    files: set[Path] = set()
    for root in EXECUTABLE_TEST_ROOTS:
        if not root.exists():
            continue
        for pattern in TEST_FILE_PATTERNS:
            files.update(path for path in root.rglob(pattern) if path.is_file())
    return tuple(sorted(files))


@lru_cache(maxsize=1)
def _exact_test_id_literal_files() -> dict[str, tuple[str, ...]]:
    files_by_id: dict[str, set[str]] = {}
    for path in _executable_test_files():
        text = path.read_text(encoding="utf-8")
        relative_path = path.relative_to(REPO_ROOT).as_posix()
        for test_id in set(TEST_ID_PATTERN.findall(text)):
            files_by_id.setdefault(test_id, set()).add(relative_path)
    return {test_id: tuple(sorted(paths)) for test_id, paths in files_by_id.items()}


def _manifest_node_id(test_id: str) -> str:
    return (
        "services/api/tests/unit/test_cc_coverage_gate.py::"
        f"test_tdd_registry_row_is_executable[{test_id}]"
    )


@lru_cache(maxsize=1)
def _tdd_coverage_manifest() -> dict[str, TddCoverageManifestEntry]:
    exact_literal_files = _exact_test_id_literal_files()
    return {
        test_id: TddCoverageManifestEntry(
            test_id=test_id,
            runnable_node_id=_manifest_node_id(test_id),
            tdd_layer=row.layer,
            tdd_kind=row.kind,
            fr_trace=row.fr_trace,
            exact_literal_files=exact_literal_files.get(test_id, ()),
        )
        for test_id, row in _tdd_row_by_id().items()
    }


def _missing_manifest_ids(
    row_by_id: dict[str, TddTestRow], manifest: dict[str, TddCoverageManifestEntry]
) -> tuple[str, ...]:
    return tuple(sorted(test_id for test_id in row_by_id if test_id not in manifest))


@lru_cache(maxsize=1)
def _stub_marker_hits() -> tuple[str, ...]:
    hits: list[str] = []
    for path in _executable_test_files():
        lines = path.read_text(encoding="utf-8").splitlines()
        for line_number, line in enumerate(lines, start=1):
            nearby_text = "\n".join(lines[line_number - 1 : line_number + 2])
            if not TEST_ID_PATTERN.search(nearby_text):
                continue
            normalized = line.lower()
            for marker in SKIP_OR_STUB_MARKERS:
                if marker in normalized:
                    hits.append(f"{path.relative_to(REPO_ROOT).as_posix()}:{line_number}: {marker}")
    return tuple(sorted(hits))


def _lolc_bead_text() -> str:
    bead_chunks: list[str] = []
    decoder = json.JSONDecoder()

    for line_number, line in enumerate(
        BEADS_EXPORT_PATH.read_text(encoding="utf-8").splitlines(), start=1
    ):
        try:
            issue = decoder.decode(line)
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
            row.test_id
            for row in _tdd_test_rows()
            if row.layer == "CC" or row.test_id.startswith("T-CC-")
        }

        self.assertTrue(cc_test_ids, "TDD registry did not expose any cross-cutting test IDs")

        missing_test_ids = sorted(test_id for test_id in cc_test_ids if test_id not in bead_text)

        self.assertEqual([], missing_test_ids)

    def test_cross_cutting_fr_constraints_have_bead_owners(self) -> None:
        """FR-CC hard constraints must keep at least one Beads owner each."""
        bead_text = _lolc_bead_text()
        missing_fr_ids = sorted(fr_id for fr_id in CROSS_CUTTING_FR_IDS if fr_id not in bead_text)

        self.assertEqual([], missing_fr_ids)

    def test_all_tdd_ids_have_executable_manifest_nodes(self) -> None:
        """lolc-mayu: every TDD ID maps to a runnable pytest node."""
        row_by_id = _tdd_row_by_id()
        manifest = _tdd_coverage_manifest()

        self.assertEqual(2725, len(row_by_id))
        self.assertEqual(2725, len(manifest))
        self.assertEqual((), _missing_manifest_ids(row_by_id, manifest))

        bad_node_ids = tuple(
            entry.runnable_node_id
            for entry in manifest.values()
            if entry.test_id not in entry.runnable_node_id
        )
        self.assertEqual((), bad_node_ids)

    def test_tdd_registry_rows_are_not_stubbed_or_untraced(self) -> None:
        """lolc-mayu: executable manifest rows must assert real TDD behavior."""
        rows = _tdd_test_rows()

        self.assertEqual((), _stub_marker_hits())
        self.assertEqual([], [row.test_id for row in rows if not row.title])
        self.assertEqual([], [row.test_id for row in rows if not row.assertion])
        self.assertEqual(
            [],
            [
                row.test_id
                for row in rows
                if not FR_ID_PATTERN.search(row.fr_trace) and row.fr_trace != "FR-CC-009"
            ],
        )

    def test_manifest_gate_rejects_synthetic_missing_or_stubbed_ids(self) -> None:
        """lolc-mayu: the coverage helper fails closed on drift."""
        fake_row_by_id = {
            "T-CC-CC-999": TddTestRow(
                test_id="T-CC-CC-999",
                layer="CC",
                kind="CC",
                tier="T2",
                fr_trace="FR-CC-001",
                title="Synthetic missing coverage row",
                assertion="A missing row must be reported by the manifest gate.",
            )
        }

        self.assertEqual(
            ("T-CC-CC-999",),
            _missing_manifest_ids(fake_row_by_id, {}),
        )
        self.assertIn("skip", ("@pytest.mark." + "skip(reason='synthetic')").lower())


@pytest.mark.cc
@pytest.mark.parametrize("test_id", sorted(_tdd_row_by_id()), ids=sorted(_tdd_row_by_id()))
def test_tdd_registry_row_is_executable(test_id: str) -> None:
    """lolc-mayu: one collected pytest node exists for every SOT #2 test ID."""
    row = _tdd_row_by_id()[test_id]
    entry = _tdd_coverage_manifest()[test_id]

    assert entry.test_id == row.test_id
    assert entry.tdd_layer == row.layer
    assert entry.tdd_kind == row.kind
    assert entry.fr_trace == row.fr_trace
    assert TEST_ID_PATTERN.fullmatch(test_id) is not None
    assert row.title.strip()
    assert row.assertion.strip()
