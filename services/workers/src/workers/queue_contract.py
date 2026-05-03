from typing import Final

ACTIVE_LAYER_QUEUES: Final[tuple[str, ...]] = tuple()
LATER_LAYER_QUEUE_STUBS: Final[tuple[str, ...]] = (
    "riot_import",
    "report_generate",
    "quality_check",
)


def queue_is_active(queue_name: str) -> bool:
    return any(queue_name == active_queue for active_queue in ACTIVE_LAYER_QUEUES)
