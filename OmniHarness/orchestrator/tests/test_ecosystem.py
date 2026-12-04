from __future__ import annotations

import httpx
import pytest

from omniharness import ecosystem
from omniharness.ecosystem import ECOSYSTEM_COMMANDS, INTEGRATIONS, EcosystemRegistry


@pytest.fixture
def clear_health_urls(monkeypatch):
    for integration in INTEGRATIONS:
        if integration.health_url_env:
            monkeypatch.delenv(integration.health_url_env, raising=False)


def test_catalog_covers_requested_integrations_once():
    ids = [integration.id for integration in INTEGRATIONS]
    assert len(ids) == len(set(ids))
    assert {
        "omarchy",
        "nixos",
        "qubes",
        "sashos",
        "compute_fabric",
        "model_mistress",
        "browzeit",
        "transferd",
        "transfer_daemon",
        "clustered_file_server",
        "pevv",
        "system_watchdog",
        "drive_tier",
        "agent_sentinel",
        "cacheit",
        "nlp_cli",
        "amtp",
        "igpu_shim",
        "noema",
        "quantum_simulation",
        "uosc_kernel",
    } == set(ids)


def test_catalog_phases_match_the_delivery_roadmap():
    phases = {integration.id: integration.phase for integration in INTEGRATIONS}

    assert phases == {
        "omarchy": 3,
        "nixos": 7,
        "qubes": 8,
        "sashos": 8,
        "compute_fabric": 6,
        "model_mistress": 5,
        "browzeit": 5,
        "transferd": 6,
        "transfer_daemon": 6,
        "clustered_file_server": 6,
        "pevv": 5,
        "system_watchdog": 4,
        "drive_tier": 6,
        "agent_sentinel": 5,
        "cacheit": 6,
        "nlp_cli": 5,
        "amtp": 12,
        "igpu_shim": 10,
        "noema": 10,
        "quantum_simulation": 10,
        "uosc_kernel": 11,
    }


def test_ecosystem_response_contracts_are_published_in_openapi():
    from omniharness.server import app

    schemas = app.openapi()["components"]["schemas"]
    catalog_response = schemas["EcosystemIntegrationsResponse"]
    health_response = schemas["EcosystemHealthResponse"]
    commands_response = schemas["EcosystemCommandsResponse"]

    assert catalog_response["properties"]["schema_version"]["const"] == "1.0"
    assert "schema_version" in catalog_response["required"]
    assert catalog_response["properties"]["integrations"]["items"]["$ref"].endswith(
        "/EcosystemIntegration"
    )
    assert health_response["properties"]["schema_version"]["const"] == "1.0"
    assert "schema_version" in health_response["required"]
    assert commands_response["properties"]["schema_version"]["const"] == "1.0"
    assert "schema_version" in commands_response["required"]
    assert commands_response["properties"]["commands"]["items"]["$ref"].endswith(
        "/EcosystemCommand"
    )
    assert health_response["properties"]["integrations"]["items"]["$ref"].endswith(
        "/EcosystemHealth"
    )
    assert {
        "id",
        "name",
        "category",
        "planned_phase",
        "maturity",
        "adapter_scope",
        "health_url_environment_variable",
        "configured",
    } <= set(schemas["EcosystemIntegration"]["properties"])
    assert {"id", "status", "healthy"} <= set(schemas["EcosystemHealth"]["properties"])
    command_schema = schemas["EcosystemCommand"]["properties"]
    assert {
        "id",
        "summary",
        "method",
        "path",
        "required_capability",
        "effect",
        "authorization_enforced",
        "client_surfaces",
    } <= set(command_schema)
    assert command_schema["authorization_enforced"]["const"] is False


def test_listing_does_not_expose_configured_health_urls(monkeypatch):
    env_name = "OMNI_ECOSYSTEM_MODEL_MISTRESS_HEALTH_URL"
    monkeypatch.setenv(env_name, "http://127.0.0.1:8080/health")

    entry = next(
        item
        for item in EcosystemRegistry().list_integrations()
        if item["id"] == "model_mistress"
    )

    assert entry["configured"] is True
    assert "http://127.0.0.1:8080/health" not in repr(entry)


@pytest.mark.asyncio
async def test_health_checks_only_explicitly_configured_services(
    monkeypatch, clear_health_urls
):
    monkeypatch.setenv("OMNI_ECOSYSTEM_MODEL_MISTRESS_HEALTH_URL", "http://localhost/health")
    requested_urls: list[str] = []

    class FakeResponse:
        status_code = 204

    class FakeAsyncClient:
        def __init__(self, *, timeout: float, follow_redirects: bool):
            assert timeout == 2.0
            assert follow_redirects is False

        async def __aenter__(self):
            return self

        async def __aexit__(self, exc_type, exc_value, traceback):
            return None

        async def get(self, url: str):
            requested_urls.append(url)
            return FakeResponse()

    monkeypatch.setattr(ecosystem, "AsyncClient", FakeAsyncClient)
    results = await EcosystemRegistry().health_snapshot()
    by_id = {result["id"]: result for result in results}

    assert requested_urls == ["http://localhost/health"]
    assert by_id["model_mistress"]["status"] == "healthy"
    assert by_id["model_mistress"]["healthy"] is True
    assert by_id["cacheit"]["status"] == "not_configured"
    assert by_id["browzeit"]["status"] == "not_available"


@pytest.mark.asyncio
async def test_health_rejects_urls_with_credentials_or_query(
    monkeypatch, clear_health_urls
):
    env_name = "OMNI_ECOSYSTEM_MODEL_MISTRESS_HEALTH_URL"
    monkeypatch.setenv(env_name, "http://user:password@localhost/health")
    results = await EcosystemRegistry().health_snapshot()
    model_mistress = next(result for result in results if result["id"] == "model_mistress")
    assert model_mistress["status"] == "invalid_configuration"

    monkeypatch.setenv(env_name, "http://localhost:99999/health")
    results = await EcosystemRegistry().health_snapshot()
    model_mistress = next(result for result in results if result["id"] == "model_mistress")
    assert model_mistress["status"] == "invalid_configuration"

    monkeypatch.setenv(env_name, "http://localhost/health?token=hidden")
    results = await EcosystemRegistry().health_snapshot()
    model_mistress = next(result for result in results if result["id"] == "model_mistress")
    assert model_mistress["status"] == "invalid_configuration"


@pytest.mark.asyncio
async def test_health_reports_non_success_status(monkeypatch, clear_health_urls):
    monkeypatch.setenv("OMNI_ECOSYSTEM_MODEL_MISTRESS_HEALTH_URL", "http://localhost/health")

    class FakeResponse:
        status_code = 503

    class FakeAsyncClient:
        def __init__(self, *, timeout: float, follow_redirects: bool):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, exc_type, exc_value, traceback):
            return None

        async def get(self, url: str):
            return FakeResponse()

    monkeypatch.setattr(ecosystem, "AsyncClient", FakeAsyncClient)
    results = await EcosystemRegistry().health_snapshot()
    model_mistress = next(result for result in results if result["id"] == "model_mistress")
    assert model_mistress["status"] == "unhealthy"
    assert model_mistress["healthy"] is False


@pytest.mark.asyncio
async def test_health_reports_transport_errors_without_exposing_url(
    monkeypatch, clear_health_urls, caplog
):
    env_name = "OMNI_ECOSYSTEM_MODEL_MISTRESS_HEALTH_URL"
    health_url = "http://localhost/health"
    monkeypatch.setenv(env_name, health_url)

    class FakeAsyncClient:
        def __init__(self, *, timeout: float, follow_redirects: bool):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, exc_type, exc_value, traceback):
            return None

        async def get(self, url: str):
            raise httpx.ConnectError("connection refused", request=httpx.Request("GET", url))

    monkeypatch.setattr(ecosystem, "AsyncClient", FakeAsyncClient)
    results = await EcosystemRegistry().health_snapshot()
    model_mistress = next(result for result in results if result["id"] == "model_mistress")

    assert model_mistress["status"] == "unreachable"
    assert health_url not in caplog.text


@pytest.mark.asyncio
async def test_ecosystem_routes_are_read_only_and_catalog_only_by_default(
    monkeypatch, clear_health_urls
):
    from omniharness.server import app

    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app),
        base_url="http://test",
    ) as client:
        catalog = await client.get("/api/ecosystem/integrations")
        health = await client.get("/api/ecosystem/health")
        commands = await client.get("/api/ecosystem/commands")

    assert catalog.status_code == 200
    assert health.status_code == 200
    assert commands.status_code == 200
    assert catalog.json()["schema_version"] == "1.0"
    assert health.json()["schema_version"] == "1.0"
    assert commands.json()["schema_version"] == "1.0"
    assert len(catalog.json()["integrations"]) == len(INTEGRATIONS)
    assert commands.json()["commands"] == [
        command.model_dump(mode="json") for command in ECOSYSTEM_COMMANDS
    ]
    assert all(
        command["effect"] == "read_only"
        and command["authorization_enforced"] is False
        for command in commands.json()["commands"]
    )
    routes = {
        (route.path, method)
        for route in app.routes
        for method in getattr(route, "methods", set())
    }
    assert all(
        (command["path"], command["method"]) in routes
        for command in commands.json()["commands"]
    )
    assert {item["status"] for item in health.json()["integrations"]} <= {
        "not_available",
        "not_configured",
    }
