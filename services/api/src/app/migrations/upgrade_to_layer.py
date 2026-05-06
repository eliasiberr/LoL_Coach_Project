"""Run Alembic migrations to an explicit product layer boundary."""

from __future__ import annotations

import argparse
from collections.abc import Sequence
from pathlib import Path

from alembic import command
from alembic.config import Config

LAYER_ALEMBIC_TARGETS: dict[str, str] = {
    "L0": "0001_l0_foundation",
    "L1": "0002_l1_riot_read_path",
    "L2": "0003_l2_report_core",
    "L2.5": "0004_l2_5_entitlement_scaffold",
    "L3A": "0006_l3a_replay_contract",
    "L3B": "0006_l3a_replay_contract",
    "L4": "0007_l4_habit_memory",
    "L5": "0008_l5_billing_credits",
}


def alembic_config() -> Config:
    api_root = Path(__file__).resolve().parents[3]
    return Config(str(api_root / "alembic.ini"))


def upgrade_to_layer(layer: str) -> None:
    try:
        target = LAYER_ALEMBIC_TARGETS[layer]
    except KeyError as exc:
        allowed_layers = ", ".join(LAYER_ALEMBIC_TARGETS)
        raise ValueError(
            f"unknown or unavailable layer {layer!r}; expected one of {allowed_layers}"
        ) from exc

    command.upgrade(alembic_config(), target)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Upgrade the API schema to a product layer.")
    parser.add_argument(
        "layer",
        help="Layer boundary to apply, such as L0, L1, L2, L2.5, L3A, L3B, L4, or L5.",
    )
    args = parser.parse_args(argv)
    upgrade_to_layer(args.layer)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
