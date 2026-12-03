"""Read-only catalog and health checks for explicitly configured integrations."""
from __future__ import annotations

import asyncio
import logging
import os
from dataclasses import dataclass
from urllib.parse import urlsplit

from httpx import AsyncClient, HTTPError, InvalidURL

logger = logging.getLogger(__name__)

ECOSYSTEM_SCHEMA_VERSION = "1.0"


@dataclass(frozen=True)
class Integration:
    id: str
    name: str
    category: str
    phase: int
    maturity: str
    health_url_env: str | None = None


INTEGRATIONS = (
    Integration(
        "omarchy", "Omarchy-inspired desktop profile", "desktop_profile", 1, "profile"
    ),
    Integration("nixos", "NixOS deployment profile", "os_profile", 4, "deployment_target"),
    Integration("qubes", "Qubes OS compartmented profile", "os_profile", 4, "security_adapter"),
    Integration("sashos", "SashOS compatibility", "os_profile", 4, "owner_coordinated"),
    Integration(
        "compute_fabric",
        "ComputeFabric",
        "compute_fabric",
        2,
        "partial_upstream_integration",
        "OMNI_ECOSYSTEM_COMPUTE_FABRIC_HEALTH_URL",
    ),
    Integration(
        "model_mistress",
        "ModelMistress",
        "model_service",
        3,
        "service_adapter",
        "OMNI_ECOSYSTEM_MODEL_MISTRESS_HEALTH_URL",
    ),
    Integration("browzeit", "BrowzeIt", "browser_provider", 3, "optional_provider"),
    Integration("transferd", "Transferd", "peer_transport", 2, "protocol_adapter"),
    Integration(
        "transfer_daemon",
        "TransferDaemon",
        "transfer_client",
        1,
        "read_only_health",
        "OMNI_ECOSYSTEM_TRANSFER_DAEMON_HEALTH_URL",
    ),
    Integration("clustered_file_server", "ClusteredFileServer", "storage", 2, "m0_scaffold"),
    Integration("pevv", "PEVV", "secret_provider", 3, "license_and_protocol_review"),
    Integration(
        "system_watchdog",
        "SystemWatchdog",
        "observability",
        1,
        "read_only_health",
        "OMNI_ECOSYSTEM_SYSTEM_WATCHDOG_HEALTH_URL",
    ),
    Integration("drive_tier", "DriveTier", "storage_management", 2, "operator_reviewed"),
    Integration("agent_sentinel", "AgentSentinel", "agent_observability", 3, "approval_gated"),
    Integration(
        "cacheit",
        "CacheIt",
        "content_cache",
        2,
        "optional_cache",
        "OMNI_ECOSYSTEM_CACHEIT_HEALTH_URL",
    ),
    Integration("nlp_cli", "NLP_CLI", "intent_router", 3, "decision_only"),
    Integration("amtp", "AMTP", "mobile_qa", 4, "authorized_device_only"),
    Integration("igpu_shim", "iGPU-shim", "gpu_runtime", 3, "experimental_opt_in"),
    Integration("noema", "NOEMA", "model_provider", 3, "experimental_opt_in"),
)


class EcosystemRegistry:
    """Expose integration metadata and health for admin-configured URLs only."""

    def list_integrations(self) -> list[dict[str, object]]:
        return [
            {
                "id": integration.id,
                "name": integration.name,
                "category": integration.category,
                "planned_phase": integration.phase,
                "maturity": integration.maturity,
                "adapter_scope": (
                    "read_only_health" if integration.health_url_env else "catalog_only"
                ),
                "health_url_environment_variable": integration.health_url_env,
                "configured": bool(
                    integration.health_url_env
                    and os.environ.get(integration.health_url_env, "").strip()
                ),
            }
            for integration in INTEGRATIONS
        ]

    async def health_snapshot(self) -> list[dict[str, object]]:
        return await asyncio.gather(
            *(self._health(integration) for integration in INTEGRATIONS)
        )

    async def _health(self, integration: Integration) -> dict[str, object]:
        result: dict[str, object] = {
            "id": integration.id,
            "status": "not_available" if not integration.health_url_env else "not_configured",
            "healthy": None,
        }
        if not integration.health_url_env:
            return result

        url = os.environ.get(integration.health_url_env, "").strip()
        if not url:
            return result

        try:
            parsed = urlsplit(url)
            if (
                parsed.scheme not in {"http", "https"}
                or not parsed.hostname
                or parsed.username is not None
                or parsed.password is not None
                or parsed.query
                or parsed.fragment
                or (
                    parsed.port is not None
                    and not 1 <= parsed.port <= 65535
                )
            ):
                raise ValueError("health URL must be an HTTP(S) URL without credentials or query")
            async with AsyncClient(timeout=2.0, follow_redirects=False) as client:
                response = await client.get(url)
        except (InvalidURL, ValueError):
            result["status"] = "invalid_configuration"
            return result
        except HTTPError as exc:
            logger.warning(
                "Health check failed for ecosystem integration %s (%s)",
                integration.id,
                type(exc).__name__,
            )
            result["status"] = "unreachable"
            return result

        healthy = 200 <= response.status_code < 300
        result["status"] = "healthy" if healthy else "unhealthy"
        result["healthy"] = healthy
        return result
