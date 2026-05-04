from fastapi.testclient import TestClient

from app.main import app


def test_health_returns_safe_status__T_L0_IT_901() -> None:
    response = TestClient(app).get("/health")

    assert response.status_code == 200  # nosec B101
    payload = response.json()
    assert payload["status"] == "ok"  # nosec B101
    assert payload["service"] == "api"  # nosec B101
    assert payload["layer"] == "L0"  # nosec B101
    if payload["secrets_exposed"] is not False:
        raise AssertionError("health payload must not expose secrets")
    if "RIOT_API_KEY" in response.text:
        raise AssertionError("health payload leaked Riot secret key name")
    if "SUPABASE_SERVICE_ROLE_KEY" in response.text:
        raise AssertionError("health payload leaked Supabase service key name")


def test_privacy_surfaces_return_l0_shells_and_disclaimer__T_L0_CC_029_T_CC_CC_002() -> None:
    response = TestClient(app).get("/privacy/surfaces")

    assert response.status_code == 200  # nosec B101
    payload = response.json()
    assert payload["layer"] == "L0"  # nosec B101
    assert payload["forbidden_surfaces_enabled"] == []  # nosec B101
    assert "not endorsed by Riot Games" in payload["riot_disclaimer"]  # nosec B101
    assert "does not reflect Riot Games" in payload["riot_disclaimer"]  # nosec B101
    if payload["riot_disclaimer_visible"] is not True:
        raise AssertionError("Riot legal boilerplate must be visible in MVP product surfaces")
    assert payload["mvp_product_surfaces"] == [  # nosec B101
        "web_home",
        "privacy_controls",
        "report_export_shell",
    ]
    assert {control["id"] for control in payload["controls"]} == {  # nosec B101
        "delete_reviewed_sources",
        "request_report_export",
        "privacy_settings",
    }
    if payload["post_game_only"] is not True:
        raise AssertionError("privacy payload must stay post-game only")
    if payload["secrets_exposed"] is not False:
        raise AssertionError("privacy payload must not expose secrets")
    for control in payload["controls"]:
        assert control["retrieval_disablement"] == "synchronous"  # nosec B101
        if control["polished_sharing_export"] is not False:
            raise AssertionError("L0 privacy shell must not expose polished sharing/export")
        if control["id"] == "request_report_export":
            if control["request_type"] != "generated_reports":
                raise AssertionError("report export shell must be scoped to generated reports")
            if control["artifact_generation"] != "not_started_l0_shell":
                raise AssertionError("L0 report export shell must not generate artifacts yet")
    if "RIOT_API_KEY" in response.text:
        raise AssertionError("privacy payload leaked Riot secret key name")
    if "SUPABASE_SERVICE_ROLE_KEY" in response.text:
        raise AssertionError("privacy payload leaked Supabase service key name")


def test_report_export_shell_queues_generated_report_scope__T_L0_SEC_048() -> None:
    response = TestClient(app).post(
        "/privacy/report-exports",
        headers={"X-Tenant-Id": "tenant-a", "X-User-Id": "user-a"},
        json={"export_request_id": "export-1", "report_ids": [" report-1 ", "report-2"]},
    )

    if response.status_code != 202:
        raise AssertionError("report export shell must queue accepted requests")
    payload = response.json()
    if payload["status"] != "queued":
        raise AssertionError("report export shell must be queued")
    if payload["layer"] != "L0":
        raise AssertionError("report export shell must stay in Layer 0")
    if not payload["post_game_only"]:
        raise AssertionError("report export shell must stay post-game only")
    if payload["tenant_id"] != "tenant-a" or payload["user_id"] != "user-a":
        raise AssertionError("report export shell must echo resolved tenant scope")
    if payload["request_type"] != "generated_reports":
        raise AssertionError("report export shell must be generated-report scoped")
    if payload["report_ids"] != ["report-1", "report-2"]:
        raise AssertionError("report export shell must normalize generated report ids")
    if payload["artifact_generation"] != "not_started_l0_shell":
        raise AssertionError("L0 report export shell must not generate artifacts yet")
    if payload["download_url"] is not None:
        raise AssertionError("L0 report export shell must not expose download URLs")
    if payload["signed_url_allowed"]:
        raise AssertionError("L0 report export shell must not allow signed URLs")
    if payload["share_link_allowed"]:
        raise AssertionError("L0 report export shell must not allow share links")
    if payload["polished_sharing_export"]:
        raise AssertionError("L0 report export shell must not expose polished export")
    if payload["forbidden_surfaces_enabled"] != []:
        raise AssertionError("report export shell must not enable later-layer surfaces")
    if "RIOT_API_KEY" in response.text:
        raise AssertionError("report export shell leaked Riot secret key name")
    if "SUPABASE_SERVICE_ROLE_KEY" in response.text:
        raise AssertionError("report export shell leaked Supabase service key name")


def test_report_export_shell_requires_tenant_scope__T_L0_SEC_048() -> None:
    response = TestClient(app).post(
        "/privacy/report-exports",
        json={"export_request_id": "export-1", "report_ids": ["report-1"]},
    )

    if response.status_code != 403:
        raise AssertionError("report export shell must reject missing tenant scope")
    if response.json()["detail"]["error_code"] != "tenant_scope_required":
        raise AssertionError("report export shell must fail closed without tenant scope")


def test_manual_lookup_preview_shell_is_unverified_and_private__T_L1_CC_008_T_L1_UX_004() -> None:
    response = TestClient(app).post(
        "/riot/manual-lookup-sessions",
        headers={"X-Tenant-Id": "tenant-a", "X-User-Id": "user-a"},
        json={
            "manual_lookup_session_id": "lookup-1",
            "game_name": "Player",
            "tag_line": "NA1",
            "platform_route": "na1",
        },
    )

    if response.status_code != 202:
        raise AssertionError("manual lookup preview shell must queue scoped preview requests")
    payload = response.json()
    if payload["flow_label"] != "Manual Riot ID lookup preview":
        raise AssertionError("manual lookup preview must not be labeled as account connection")
    if payload["preview_label"] != "Unverified preview":
        raise AssertionError("manual lookup preview must visibly mark the subject unverified")
    if payload["subject_label"] != "selected participant":
        raise AssertionError("manual lookup preview must avoid ownership-language subject labels")
    if payload["durable_features_allowed"] is not False:
        raise AssertionError("manual lookup preview must not unlock durable features")
    if payload["ownership_claim_allowed"] is not False:
        raise AssertionError("manual lookup preview must not claim ownership")
    if payload["public_custom_match_history_visible"] is not False:
        raise AssertionError("manual lookup preview must hide public custom-match history")
    if payload["custom_match_history_opt_in_required"] is not True:
        raise AssertionError("custom-match history must require relevant player opt-in")
    if "Connect Riot account" in response.text:
        raise AssertionError("manual lookup preview must not claim account connection")
    if "RIOT_API_KEY" in response.text:
        raise AssertionError("manual lookup preview leaked Riot secret key name")


def test_source_deletion_shell_disables_retrieval_synchronously__T_CC_SEC_034() -> None:
    response = TestClient(app).post(
        "/privacy/source-deletions",
        headers={"X-Tenant-Id": "tenant-a", "X-User-Id": "user-a"},
        json={
            "source_object_id": "source-session-1",
            "deletion_request_id": "delete-1",
            "descendants": [
                {"source_object_id": "snapshot-1", "object_kind": "raw_snapshot"},
                {"source_object_id": "metric-1", "object_kind": "derived_metric"},
                {"source_object_id": "evidence-1", "object_kind": "evidence_item"},
                {"source_object_id": "claim-1", "object_kind": "coaching_claim"},
                {"source_object_id": "finding-1", "object_kind": "coaching_finding"},
                {"source_object_id": "report-1", "object_kind": "player_match_report"},
                {"source_object_id": "chat-1", "object_kind": "chat_chunk"},
                {"source_object_id": "memory-1", "object_kind": "memory_occurrence"},
                {"source_object_id": "share-1", "object_kind": "share_link"},
            ],
        },
    )

    assert response.status_code == 202  # nosec B101
    payload = response.json()
    assert payload["status"] == "accepted"  # nosec B101
    assert payload["retrieval_disablement"] == "synchronous"  # nosec B101
    assert payload["disabled_count"] == 10  # nosec B101
    assert payload["forbidden_surfaces_enabled"] == []  # nosec B101
    assert {  # nosec B101
        "raw_snapshot",
        "derived_metric",
        "evidence_item",
        "coaching_claim",
        "coaching_finding",
        "player_match_report",
        "chat_chunk",
        "memory_occurrence",
        "share_link",
    }.issubset(set(payload["propagation_object_kinds"]))
    for affected_object in payload["affected_objects"]:
        if affected_object["retrieval_allowed"] is not False:
            raise AssertionError("deleted source descendants must immediately block retrieval")
        if affected_object["signed_url_allowed"] is not False:
            raise AssertionError("deleted source descendants must immediately block signed URLs")
        if affected_object["share_link_allowed"] is not False:
            raise AssertionError("deleted source descendants must immediately block share links")
        if affected_object["model_context_allowed"] is not False:
            raise AssertionError("deleted source descendants must immediately block model context")
        if affected_object["memory_allowed"] is not False:
            raise AssertionError("deleted source descendants must immediately block memory")
        assert affected_object["lifecycle_status"] == "retrieval_disabled"  # nosec B101


def test_source_deletion_shell_requires_tenant_scope__T_CC_SEC_005() -> None:
    response = TestClient(app).post(
        "/privacy/source-deletions",
        json={
            "source_object_id": "source-session-1",
            "deletion_request_id": "delete-1",
            "descendants": [],
        },
    )

    if response.status_code != 403:
        raise AssertionError("source deletion shell must reject missing tenant scope")
    if response.json()["detail"]["error_code"] != "tenant_scope_required":
        raise AssertionError("source deletion shell must fail closed without tenant scope")
