from workers.queue_contract import ACTIVE_LAYER_QUEUES, LATER_LAYER_QUEUE_STUBS, queue_is_active


def test_layer_zero_does_not_activate_future_job_queues__T_L0_SEC_041() -> None:
    assert ACTIVE_LAYER_QUEUES == ()  # nosec B101
    assert "riot_import" in LATER_LAYER_QUEUE_STUBS  # nosec B101
    assert not queue_is_active("riot_import")  # nosec B101
    assert not queue_is_active("replay_render_request")  # nosec B101
