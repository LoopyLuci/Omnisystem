from __future__ import annotations

import httpx
from typer.testing import CliRunner

from omniharness import cli

runner = CliRunner()


class FakeResponse:
    def __init__(self, payload: dict):
        self.payload = payload

    def raise_for_status(self):
        return None

    def json(self):
        return self.payload


class FakeClient:
    def __init__(self, *, timeout: float, follow_redirects: bool):
        assert timeout == 3.0
        assert follow_redirects is False
        self.requested_urls: list[str] = []

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        return None

    def get(self, url: str):
        self.requested_urls.append(url)
        if url.endswith("/api/ecosystem/integrations"):
            return FakeResponse(
                {
                    "schema_version": "1.0",
                    "integrations": [
                        {
                            "id": "model_mistress",
                            "name": "ModelMistress",
                            "category": "model_service",
                            "planned_phase": 5,
                            "maturity": "service_adapter",
                            "adapter_scope": "read_only_health",
                            "health_url_environment_variable": (
                                "OMNI_ECOSYSTEM_MODEL_MISTRESS_HEALTH_URL"
                            ),
                            "configured": False,
                        }
                    ],
                }
            )
        if url.endswith("/api/ecosystem/commands"):
            return FakeResponse(
                {
                    "schema_version": "1.0",
                    "commands": [
                        {
                            "id": "ecosystem.integrations.list",
                            "summary": "List ecosystem integration metadata.",
                            "method": "GET",
                            "path": "/api/ecosystem/integrations",
                            "required_capability": "ecosystem.catalog.read",
                            "effect": "read_only",
                            "authorization_enforced": False,
                            "client_surfaces": ["cli", "tui", "gui"],
                        }
                    ],
                }
            )
        return FakeResponse(
            {
                "schema_version": "1.0",
                "integrations": [
                    {"id": "model_mistress", "status": "healthy", "healthy": True},
                    {"id": "cacheit", "status": "not_configured", "healthy": None},
                ],
            }
        )


def test_ecosystem_list_calls_read_only_catalog_and_prints_json(monkeypatch):
    client = FakeClient(timeout=3.0, follow_redirects=False)
    monkeypatch.setattr(cli.httpx, "Client", lambda **kwargs: client)

    result = runner.invoke(
        cli.app,
        ["ecosystem", "list", "--json", "--base-url", "http://127.0.0.1:9000/"],
    )

    assert result.exit_code == 0, result.output
    assert '"schema_version": "1.0"' in result.stdout
    assert client.requested_urls == [
        "http://127.0.0.1:9000/api/ecosystem/integrations"
    ]


def test_ecosystem_health_renders_unconfigured_services(monkeypatch):
    client = FakeClient(timeout=3.0, follow_redirects=False)
    monkeypatch.setattr(cli.httpx, "Client", lambda **kwargs: client)

    result = runner.invoke(
        cli.app,
        ["ecosystem", "health", "--base-url", "http://127.0.0.1:8080"],
    )

    assert result.exit_code == 0, result.output
    assert "model_mistress" in result.stdout
    assert "not_configured" in result.stdout


def test_ecosystem_commands_report_read_only_metadata_and_capability(monkeypatch):
    client = FakeClient(timeout=3.0, follow_redirects=False)
    monkeypatch.setattr(cli.httpx, "Client", lambda **kwargs: client)

    result = runner.invoke(
        cli.app,
        ["ecosystem", "commands", "--base-url", "http://127.0.0.1:8080"],
    )

    assert result.exit_code == 0, result.output
    assert "ecosystem.integrations.list" in result.stdout
    assert "ecosystem.catalog.read" in result.stdout
    assert "metadata only" in result.stdout
    assert client.requested_urls == [
        "http://127.0.0.1:8080/api/ecosystem/commands"
    ]


def test_ecosystem_tui_shows_health_and_exits_without_clearing_terminal(monkeypatch):
    client = FakeClient(timeout=3.0, follow_redirects=False)
    monkeypatch.setattr(cli.httpx, "Client", lambda **kwargs: client)

    result = runner.invoke(
        cli.app,
        ["ecosystem", "tui", "--base-url", "http://127.0.0.1:8080"],
        input="health\nq\n",
    )

    assert result.exit_code == 0, result.output
    assert "OmniHarness Ecosystem" in result.stdout
    assert "Ecosystem Health" in result.stdout
    assert "not_configured" in result.stdout
    assert client.requested_urls == ["http://127.0.0.1:8080/api/ecosystem/health"]


def test_ecosystem_tui_exposes_the_shared_command_catalog(monkeypatch):
    client = FakeClient(timeout=3.0, follow_redirects=False)
    monkeypatch.setattr(cli.httpx, "Client", lambda **kwargs: client)

    result = runner.invoke(
        cli.app,
        ["ecosystem", "tui", "--base-url", "http://127.0.0.1:8080"],
        input="commands\nq\n",
    )

    assert result.exit_code == 0, result.output
    assert "ecosystem.integrations.list" in result.stdout
    assert "metadata only" in result.stdout
    assert client.requested_urls == [
        "http://127.0.0.1:8080/api/ecosystem/commands"
    ]


def test_ecosystem_tui_keeps_menu_available_after_request_failure(monkeypatch):
    class FailedClient(FakeClient):
        def get(self, url: str):
            raise httpx.ConnectError("offline", request=httpx.Request("GET", url))

    monkeypatch.setattr(
        cli.httpx,
        "Client",
        lambda **kwargs: FailedClient(timeout=3.0, follow_redirects=False),
    )

    result = runner.invoke(cli.app, ["ecosystem", "tui"], input="health\nq\n")

    assert result.exit_code == 0, result.output
    assert "request failed" in result.stdout
    assert "Choose another view" in result.stdout
    assert "Traceback" not in result.stdout


def test_ecosystem_cli_errors_do_not_echo_sensitive_api_url(monkeypatch):
    secret_url = "http://user:secret@127.0.0.1:8080"

    class FailedClient(FakeClient):
        def get(self, url: str):
            request = httpx.Request("GET", url)
            raise httpx.ConnectError("connection failed", request=request)

    monkeypatch.setattr(
        cli.httpx,
        "Client",
        lambda **kwargs: FailedClient(timeout=3.0, follow_redirects=False),
    )

    result = runner.invoke(
        cli.app,
        ["ecosystem", "list", "--base-url", secret_url],
    )

    assert result.exit_code == 1
    assert "ConnectError" in result.stdout
    assert secret_url not in result.stdout
    assert "secret" not in result.stdout


def test_ecosystem_cli_rejects_unsupported_response_schema(monkeypatch):
    class UnsupportedClient(FakeClient):
        def get(self, url: str):
            return FakeResponse({"schema_version": "2.0", "integrations": []})

    monkeypatch.setattr(
        cli.httpx,
        "Client",
        lambda **kwargs: UnsupportedClient(timeout=3.0, follow_redirects=False),
    )

    result = runner.invoke(cli.app, ["ecosystem", "list"])

    assert result.exit_code == 1
    assert "unsupported response schema" in result.stdout


def test_ecosystem_cli_rejects_malformed_entries_without_echoing_values(monkeypatch):
    class MalformedClient(FakeClient):
        def get(self, url: str):
            return FakeResponse(
                {
                    "schema_version": "1.0",
                    "integrations": [{"health_url_environment_variable": "sensitive-value"}],
                }
            )

    monkeypatch.setattr(
        cli.httpx,
        "Client",
        lambda **kwargs: MalformedClient(timeout=3.0, follow_redirects=False),
    )

    result = runner.invoke(cli.app, ["ecosystem", "list"])

    assert result.exit_code == 1
    assert "invalid response schema" in result.stdout
    assert "sensitive-value" not in result.stdout


def test_ecosystem_cli_reports_invalid_base_url_without_traceback():
    result = runner.invoke(
        cli.app,
        ["ecosystem", "list", "--base-url", "not-a-valid-url"],
    )

    assert result.exit_code == 1
    assert "request failed" in result.stdout
    assert "Traceback" not in result.stdout
