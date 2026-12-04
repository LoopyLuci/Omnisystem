//! Optional bridge to the Python OmniHarness orchestrator's cloud model
//! catalog (FastAPI, default http://127.0.0.1:8080 — the same service the
//! VS Code extension's OmniHarnessClient talks to). Workspace has its own,
//! entirely separate hardware-aware local model routing (`smart_router.rs`);
//! this doesn't touch that — it only gives the user visibility into
//! provider-backed cloud models (anthropic/openai/etc.) the orchestrator has
//! configured, without workspace needing to reimplement those provider
//! adapters or duplicate API key management. Degrades to an empty list when
//! the orchestrator isn't running — same graceful-degradation contract as
//! kernel_bridge.rs.

use serde::{de::DeserializeOwned, Deserialize, Serialize};

const DEFAULT_ORCHESTRATOR_URL: &str = "http://127.0.0.1:8080";

// Mirrors orchestrator/omniharness/models/base.py's ModelInfo exactly —
// note this is a DIFFERENT schema than the kernel's proto ModelInfo
// (kernel_bridge.rs), which has display_name/available fields this one
// doesn't; the two "ModelInfo"s are unrelated despite the shared name.
#[derive(Debug, Serialize, Deserialize, Clone)]
pub struct OrchestratorModel {
    pub id: String,
    pub provider: String,
    #[serde(default)]
    pub context_window: i64,
    #[serde(default)]
    pub supports_tools: bool,
    #[serde(default)]
    pub supports_vision: bool,
    #[serde(default)]
    pub description: String,
}

#[derive(Deserialize)]
struct ModelsResponse {
    models: Vec<OrchestratorModel>,
}

#[derive(Debug, Serialize, Deserialize, Clone)]
pub struct OrchestratorIntegration {
    pub id: String,
    pub name: String,
    pub category: String,
    pub planned_phase: u8,
    pub maturity: String,
    pub adapter_scope: String,
    pub health_url_environment_variable: Option<String>,
    pub configured: bool,
}

#[derive(Debug, Serialize, Deserialize, Clone)]
pub struct OrchestratorIntegrationHealth {
    pub id: String,
    pub status: String,
    pub healthy: Option<bool>,
}

#[derive(Debug, Serialize, Deserialize, Clone)]
pub struct OrchestratorEcosystemCommand {
    pub id: String,
    pub summary: String,
    pub method: String,
    pub path: String,
    pub required_capability: String,
    pub effect: String,
    pub authorization_enforced: bool,
    pub client_surfaces: Vec<String>,
}

#[derive(Deserialize)]
struct EcosystemResponse<T> {
    schema_version: String,
    integrations: Vec<T>,
}

async fn fetch_ecosystem_data<T: DeserializeOwned>(path: &str) -> Result<Vec<T>, String> {
    let base = std::env::var("OMNIHARNESS_ORCHESTRATOR_URL")
        .unwrap_or_else(|_| DEFAULT_ORCHESTRATOR_URL.to_string());
    let parsed = reqwest::Url::parse(&base)
        .map_err(|_| "OmniHarness orchestrator URL is invalid.".to_string())?;
    if !matches!(parsed.scheme(), "http" | "https")
        || parsed.host_str().is_none()
        || !parsed.username().is_empty()
        || parsed.password().is_some()
        || parsed.query().is_some()
        || parsed.fragment().is_some()
    {
        return Err("OmniHarness orchestrator URL is invalid.".to_string());
    }

    let url = format!("{}{path}", base.trim_end_matches('/'));
    let client = reqwest::Client::builder()
        .timeout(std::time::Duration::from_secs(3))
        .redirect(reqwest::redirect::Policy::none())
        .build()
        .map_err(|_| "Could not initialize the OmniHarness API client.".to_string())?;
    let response = client
        .get(url)
        .send()
        .await
        .map_err(|_| "OmniHarness orchestrator is unavailable.".to_string())?;
    if !response.status().is_success() {
        return Err(format!(
            "OmniHarness orchestrator returned HTTP {}.",
            response.status().as_u16()
        ));
    }

    let payload = response
        .json::<EcosystemResponse<T>>()
        .await
        .map_err(|_| "OmniHarness orchestrator returned invalid JSON.".to_string())?;
    if payload.schema_version != "1.0" {
        return Err("OmniHarness orchestrator returned an unsupported API schema.".to_string());
    }
    Ok(payload.integrations)
}

#[tauri::command]
pub async fn list_orchestrator_integrations() -> Result<Vec<OrchestratorIntegration>, String> {
    fetch_ecosystem_data("/api/ecosystem/integrations").await
}

#[tauri::command]
pub async fn list_orchestrator_integration_health(
) -> Result<Vec<OrchestratorIntegrationHealth>, String> {
    fetch_ecosystem_data("/api/ecosystem/health").await
}

#[tauri::command]
pub async fn list_orchestrator_ecosystem_commands(
) -> Result<Vec<OrchestratorEcosystemCommand>, String> {
    fetch_ecosystem_data("/api/ecosystem/commands").await
}

/// Fetches the orchestrator's known model list. Returns an empty vec (never
/// an error the caller has to handle specially) when it's not reachable —
/// this is expected/normal, not a fault condition.
#[tauri::command]
pub async fn list_orchestrator_models() -> Vec<OrchestratorModel> {
    let base = std::env::var("OMNIHARNESS_ORCHESTRATOR_URL")
        .unwrap_or_else(|_| DEFAULT_ORCHESTRATOR_URL.to_string());
    let url = format!("{base}/api/models");

    let client = match reqwest::Client::builder()
        .timeout(std::time::Duration::from_millis(1500))
        .build()
    {
        Ok(c) => c,
        Err(_) => return vec![],
    };

    match client.get(&url).send().await {
        Ok(resp) if resp.status().is_success() => resp
            .json::<ModelsResponse>()
            .await
            .map(|r| r.models)
            .unwrap_or_default(),
        _ => vec![],
    }
}
