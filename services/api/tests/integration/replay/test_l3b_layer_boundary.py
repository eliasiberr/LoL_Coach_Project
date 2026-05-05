import pytest

from app.migrations.upgrade_to_layer import LAYER_ALEMBIC_TARGETS

pytestmark = [pytest.mark.layer_3b, pytest.mark.migration_boundary]


def test_l3b_upgrade_uses_l3a_schema_head__T_L3B_UT_016_T_L3B_CT_008() -> None:
    if LAYER_ALEMBIC_TARGETS["L3B"] != LAYER_ALEMBIC_TARGETS["L3A"]:
        raise AssertionError("L3B render-host canary must not introduce a separate API DB head")
    if LAYER_ALEMBIC_TARGETS["L3B"] != "0006_l3a_replay_contract":
        raise AssertionError("L3B must upgrade to the active L3 replay/VOD schema boundary")


def test_l3b_layer_is_explicitly_addressable__T_L3B_UT_017_T_L3B_UT_020() -> None:
    if "L3B" not in LAYER_ALEMBIC_TARGETS:
        raise AssertionError("bootstrap L3B upgrade command must be accepted")
    if LAYER_ALEMBIC_TARGETS["L4"] == LAYER_ALEMBIC_TARGETS["L3B"]:
        raise AssertionError("L3B must not leap to L4 habit memory tables")
