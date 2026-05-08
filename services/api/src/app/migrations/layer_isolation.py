from collections.abc import Iterable, Mapping
from dataclasses import dataclass

LAYER_ORDER = ("L0", "L1", "L2", "L2.5", "L3A", "L3B", "L4", "L5")

LAYER_SCHEMA_OBJECTS: Mapping[str, frozenset[str]] = {
    "L0": frozenset(
        {
            "analysis_jobs",
            "consent_records",
            "deletion_requests",
            "export_requests",
            "model_attempt_artifacts",
            "source_lineage_edges",
            "source_objects",
            "source_sessions",
            "storage_objects",
            "support_labels",
            "tenants",
            "users",
        }
    ),
    "L1": frozenset(
        {
            "derived_metrics",
            "evidence_items",
            "manual_lookup_sessions",
            "match_participants",
            "matches",
            "review_windows",
            "riot_account_profiles",
            "riot_raw_snapshots",
            "user_riot_account_links",
            "user_match_subjects",
        }
    ),
    "L2": frozenset(
        {
            "claim_evidence_refs",
            "coaching_claims",
            "coaching_findings",
            "player_match_reports",
            "report_quality_checks",
            "reviewed_moments",
        }
    ),
    "L2.5": frozenset(
        {
            "report_entitlement_snapshots",
            "subscription_entitlements",
            "usage_events",
        }
    ),
    "L3A": frozenset(
        {
            "replay_assets",
            "replay_render_jobs",
            "vod_analysis_jobs",
            "vod_assets",
            "vod_replay_state_transition_events",
            "vod_segments",
        }
    ),
    "L3B": frozenset(
        {
            "render_worker_capabilities",
        }
    ),
    "L4": frozenset(
        {
            "habit_attempts",
            "mistake_pattern_occurrences",
            "mistake_patterns",
            "practice_habits",
            "user_feedback_on_findings",
        }
    ),
    "L5": frozenset(
        {
            "billing_events",
            "review_credits",
            "stripe_customers",
            "stripe_subscriptions",
            "vod_credit_ledger",
        }
    ),
}

FUTURE_LAYER_SCHEMA_OBJECTS = frozenset(
    {
        "auto_capture_jobs",
        "full_game_vod_reviews",
        "full_history_chat_messages",
        "full_history_chat_threads",
        "full_replay_automation_jobs",
        "live_advice_events",
        "local_capture_logs",
        "native_capture_sessions",
        "overlay_sessions",
        "role_expansion_profiles",
    }
)

ALL_OWNED_SCHEMA_OBJECTS: frozenset[str] = frozenset(
    schema_object
    for layer_schema_objects in LAYER_SCHEMA_OBJECTS.values()
    for schema_object in layer_schema_objects
)


@dataclass(frozen=True, slots=True)
class LayerIsolationResult:
    target_layer: str
    observed_schema_objects: tuple[str, ...]
    required_schema_objects: tuple[str, ...]
    forbidden_schema_objects: tuple[str, ...]
    unexpected_schema_objects: tuple[str, ...]
    missing_schema_objects: tuple[str, ...]

    @property
    def ok(self) -> bool:
        return (
            not self.forbidden_schema_objects
            and not self.unexpected_schema_objects
            and not self.missing_schema_objects
        )

    def as_dict(self) -> dict[str, object]:
        return {
            "target_layer": self.target_layer,
            "ok": self.ok,
            "observed_schema_objects": self.observed_schema_objects,
            "required_schema_objects": self.required_schema_objects,
            "forbidden_schema_objects": self.forbidden_schema_objects,
            "unexpected_schema_objects": self.unexpected_schema_objects,
            "missing_schema_objects": self.missing_schema_objects,
        }


class LayerIsolationError(AssertionError):
    def __init__(self, result: LayerIsolationResult) -> None:
        super().__init__(
            f"{result.target_layer} migration boundary has missing, forbidden, or unowned schema "
            "objects"
        )
        self.result = result


def layers_through(target_layer: str) -> tuple[str, ...]:
    target_index = _layer_index(target_layer)
    return LAYER_ORDER[: target_index + 1]


def planned_schema_objects_for_layer(layer: str) -> frozenset[str]:
    _layer_index(layer)
    return LAYER_SCHEMA_OBJECTS[layer]


def expected_schema_objects_through(target_layer: str) -> frozenset[str]:
    expected: set[str] = set()
    for layer in layers_through(target_layer):
        expected.update(planned_schema_objects_for_layer(layer))
    return frozenset(expected)


def forbidden_schema_objects_for_layer(target_layer: str) -> frozenset[str]:
    target_index = _layer_index(target_layer)
    forbidden: set[str] = set(FUTURE_LAYER_SCHEMA_OBJECTS)
    for future_layer in LAYER_ORDER[target_index + 1 :]:
        forbidden.update(planned_schema_objects_for_layer(future_layer))
    return frozenset(forbidden)


def assert_layer_isolation(
    observed_schema_objects: Iterable[str],
    target_layer: str,
) -> LayerIsolationResult:
    observed = _normalize_schema_objects(observed_schema_objects)
    expected = expected_schema_objects_through(target_layer)
    forbidden = forbidden_schema_objects_for_layer(target_layer)
    known = ALL_OWNED_SCHEMA_OBJECTS | FUTURE_LAYER_SCHEMA_OBJECTS

    result = LayerIsolationResult(
        target_layer=target_layer,
        observed_schema_objects=tuple(sorted(observed)),
        required_schema_objects=tuple(sorted(expected)),
        forbidden_schema_objects=tuple(sorted(observed & forbidden)),
        unexpected_schema_objects=tuple(sorted(observed - known)),
        missing_schema_objects=tuple(sorted(expected - observed)),
    )
    if not result.ok:
        raise LayerIsolationError(result)
    return result


def verify_layer_isolation(
    *,
    through: str = "L5",
    observed_schema_objects_by_layer: Mapping[str, Iterable[str]],
) -> tuple[LayerIsolationResult, ...]:
    results: list[LayerIsolationResult] = []
    for layer in layers_through(through):
        try:
            observed = observed_schema_objects_by_layer[layer]
        except KeyError as exc:
            raise ValueError(
                f"missing observed schema objects for {layer}; layer isolation cannot compare "
                "the migration plan to itself"
            ) from exc
        results.append(assert_layer_isolation(observed, layer))
    return tuple(results)


def _layer_index(layer: str) -> int:
    try:
        return LAYER_ORDER.index(layer)
    except ValueError as exc:
        allowed_layers = ", ".join(LAYER_ORDER)
        raise ValueError(f"unknown layer {layer!r}; expected one of {allowed_layers}") from exc


def _normalize_schema_objects(schema_objects: Iterable[str]) -> frozenset[str]:
    return frozenset(
        schema_object.strip() for schema_object in schema_objects if schema_object.strip()
    )
