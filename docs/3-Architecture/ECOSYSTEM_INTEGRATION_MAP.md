# Omnisystem ecosystem integration map

**Status:** Architecture baseline and staged integration plan. This document
does not claim that the listed projects are already integrated into Omnisystem.
**Reviewed:** 2026-12-02.

## Executive decision

Integrate these projects as **independently versioned services and platform
adapters**, not by copying all repositories into the 373-member Cargo workspace
or combining their binaries. Keep each project's own build, release, data,
license, and security boundary. Connect them through versioned, documented APIs;
pin source revisions for adapters and run cross-project conformance tests.

The central product should be a set of opt-in profiles:

1. **Omnisystem Desktop** — the user-facing workspace and application catalog.
2. **Omnisystem Declarative** — NixOS deployment, package and service modules.
3. **Omnisystem Compartmented** — Qubes-aware launch and file/service policy.
4. **Omnisystem Fabric** — paired-node transport, compute and storage services.
5. **Omnisystem AI Workbench** — local/remote inference, browser and agent
   integrations.
6. **SashOS compatibility** — a separate product using an explicitly agreed
   API boundary; not a merged runtime.

The current Omnisystem checkout has a large root Cargo workspace and OmniHarness
orchestration/API components, but those facts do not establish that it is a
production OS, hypervisor, or unified runtime. The graph report currently in
`graphify-out/` is a stale pre-flatten snapshot; validate paths against source
and manifests, not that graph.

## Product and trust boundaries

| Product | What it is | Integration relationship |
|---|---|---|
| [Omarchy](https://github.com/omacom/omarchy) | Opinionated Linux distribution and desktop configuration, currently documented around Arch Linux | Adopt feature concepts and optional user-experience profile. Do not present Omarchy's Arch packages/scripts as portable or silently install them on other OSes. |
| [NixOS](https://nixos.org/manual/nixos/stable/) | Declarative Linux distribution/configuration and package/service module system | Provide a Nix flake and reviewed NixOS modules as a deployment target. NixOS remains the system/package manager. |
| [Qubes OS](https://doc.qubes-os.org/en/latest/developer/system/architecture.html) | Xen-based security-by-compartmentalization OS | Integrate through Qubes app-qube templates, qrexec policies/services, and GUI/file-transfer conventions. Do not claim Omnisystem provides equivalent isolation or replace dom0/Qubes policy. |
| [SashOS / SASHETT-3CL](X:/Projects/SASHETT-3CL) | Separate Sash language/runtime and SashOS project; its checkout declares itself a work in progress | Define a supported API/client adapter only after owners agree. Respect its stated canonical-language and frozen-host rules; do not invoke its Rust bootstrap or non-Sash build tools without task-specific approval. |

These are not interchangeable bases: Omarchy is a desktop/distribution
experience, NixOS is declarative system construction, and Qubes is a
security-focused compartmentalized OS. The compatible approach is separate
deployment profiles over common service contracts, not a single hybrid image.

## Feature map: Omarchy

The current upstream manual is grouped below by user-facing capability. Treat
this as a feature inventory to map, not an instruction to copy upstream source.

| Upstream area | Capabilities to represent in Omnisystem | Proposed owner |
|---|---|---|
| Installation and first run | Hardware/profile detection, guided onboarding, unattended install where supported, dual-boot awareness, recovery guidance | Installer and platform profile; per-OS adapters |
| Navigation and desktop | Keyboard-first launcher/menu, workspace/window navigation, top bar/status, application launchers, desktop defaults | Desktop shell, app-menu, hotkey and workspace services |
| Personalization | Themes, fonts, backgrounds, branding, prompt, monitor and input-device configuration | Versioned user preferences and theme service; exportable configuration |
| Daily utilities | Unified clipboard/history, reminders/notices, brightness/battery/Bluetooth/audio controls, idle/sleep/screensaver toggles | Least-privilege desktop services with platform capability checks |
| Capture and accessibility | Smart/region/window/fullscreen/scroll screenshots, screen recording and audio/webcam options, OCR/text extraction, dictation | Capture broker and accessibility APIs; explicit capture indicator and consent |
| Command center | Discoverable CLI with nested help, machine-readable command catalog, menu deep links, diagnostics | One command registry consumed by CLI, menu and agent tool schemas |
| Applications | Terminal/editor/dev tools, shell tools/functions, TUIs/GUI apps, browsers/web apps, commercial app guidance, gaming, PDF workflows, Windows VM | Curated app catalog and launch providers; install actions require user policy |
| Configuration and maintenance | Update channels, package updates, dotfiles, shell plugins, network, hardware authentication, keyboard/mouse/trackpad, security settings | Profile-aware settings UI backed by platform adapters |
| Resilience and support | System snapshots, rollback/recovery, troubleshooting, FAQ, per-hardware installation guidance, macOS support where upstream offers it | Platform-specific recovery providers and support matrix; never imply snapshots cover home data unless tested |
| AI user experience | Agent selection/launching, prompt handoff, AI tools and model selection | Agent broker integrating NLP-CLI, AgentSentinel and ModelMistress under explicit approval controls |

**Implementation rule:** first expose existing Omnisystem UI, configuration,
launcher and observability components behind the shared command/capability
contract. Add missing features as small vertical slices, not by importing the
entire Omarchy tree. Keep upstream attribution and MIT license notices if any
upstream implementation is later reused.

## Feature map: NixOS and Qubes

### NixOS deployment profile

Use NixOS's existing model rather than reproducing it:

- Nix flake outputs for supported systems, development shells, packages and
  optional system images.
- Separate NixOS modules for each daemon/service, with typed options, systemd
  hardening, firewall declarations, data directories, users/groups and secrets
  references.
- Declarative package and desktop profile selection, including an optional
  Omarchy-inspired profile; package updates and rollback remain native NixOS
  operations.
- Hardware-specific outputs only where actually tested; do not promise
  cross-architecture support based only on package metadata.
- Build evaluation, NixOS VM tests, upgrade/rollback tests, SBOM and pinned
  inputs in CI.

### Qubes compartmented profile

Map application and service roles to app qubes and explicit policies:

- Separate browser, AI/model, development, file-ingest, and admin work into
  distinct qubes where the user's threat model warrants it.
- Put network-facing or hardware-facing services in their designated
  unprivileged qubes; do not move network/USB stacks into a privileged
  Omnisystem service.
- Use qrexec for narrowly scoped RPC and named file-copy operations, with
  explicit source/target/type policy. Treat imported files as untrusted and
  preserve Qubes trusted-converter patterns.
- Use disposable qubes for untrusted browsing and document/media processing.
- Keep secrets in the user's designated vault domain; do not expose its key or
  plaintext to a general-purpose AI/model qube.
- Integrate with Qubes templates, centralized updates and GUI virtualization;
  Qubes controls isolation and the trusted computing base.

Qubes integration is an adapter/deployment project and requires a Qubes
development/test environment. It is not a feature flag that makes a normal
Windows/Linux process compartment-safe.

## Local project integration inventory

“Observed” below means present in the local checkout or its project
documentation on the review date; it is not an independent audit or a claim
that every advertised feature works. Several repositories have uncommitted
changes. Preserve their current branches and worktrees; use pinned releases or
reproducible commits for integration.

| Project | Observed role and maturity | Best Omnisystem integration |
|---|---|---|
| **ComputeFabric** | Peer compute daemon, CLI/API, MCP/ACP, jobs, artifacts, services, node resources/GPU; its handover records partial ModelMistress integration and unfinished durability/design phases | Fabric adapter for job placement, artifact references, service status and remote inference. Keep its APIs and opt-in config authoritative. |
| **ModelMistress** | Local model hub: OpenAI-compatible chat/models, llama.cpp serving, model download/catalog, jobs, speech/audio/video, TTS, image generation/vision options and signed/data-only Knowledge Modules. Some capabilities require optional build features or external media components. | Canonical inference/tool endpoint. OmniHarness and desktop clients use its APIs; ComputeFabric may route to it. Do not make Omnisystem load model files itself. |
| **BrowzeIt** | Multi-project browser workspace: Rust browser components, browser shells, agentic-browser backends/control plane and a WebAssembly extension platform. Treat “unified” as repository intent until a single supported install/test matrix proves it. | Optional browser provider. Integrate a single supported runtime first through a launch/health API, then add consented agent-control and extension adapters. Keep browser profiles/cookies isolated. |
| **Transferd** | Protocol and reference implementation: paired-node identity, hybrid classical/post-quantum handshake, encrypted multiplexed streams, relays, route failover, signed invites and conformance vectors. | Canonical transport substrate for peer services and artifacts. Pin a compatible protocol version and run upstream conformance vectors. |
| **TransferDaemon** | Desktop/terminal application over Transferd; its README makes broader transport/security/performance claims than the protocol spec alone establishes. The core is maintained byte-identically with Transferd per its manifest. | Integrate as the user-facing transfer client only. Never fork or independently vendor a second Transferd core; use Transferd's source/spec and its sync procedure. |
| **ClusteredFileServer** | Local documentation labels it M0 scaffold; protocol/core/client stubs exist, but pairing and storage are not yet implemented. | Future file/storage service over Transferd after storage, pairing, crash recovery and conformance gates pass. Do not expose it as production storage yet. |
| **PEVV** | Pre-1.0, unaudited zero-knowledge vault with web/browser/desktop/Android clients, CLI/env workflows and optional sync; package declares GPL-3.0-only. | Secret-provider adapter with user-mediated unlock and narrow, short-lived grants. Do not embed vault keys or silently export `.env` values. Check GPL obligations before linking or redistributing. |
| **SystemWatchdog** | Local multi-interface CPU/memory/GPU/process monitor with anomaly models, hot reload and privacy controls; includes a TaskManager sidecar integration. | Read-only telemetry first; expose health/events to the Omnisystem dashboard. Any process-control action must use an explicit authorization policy, audit trail and confirmation. |
| **DriveTier** | Windows-first scan/plan/journal/copy/verify/junction/undo storage placement tool; its safety model blocks protected paths and open handles. | Optional operator-reviewed storage planner. Never auto-move active workspaces, build targets, model files or secrets. Use dry-run and journal/undo APIs. |
| **AgentSentinel** | Agent observability/control plane, traces/replay, approvals and scoped blob grants; repository claims are not independently validated here. | Agent run instrumentation and control adapter. Redact secrets and user content by policy; use per-agent tokens, path allowlists and approval gates. |
| **CacheIt** | Local RAM/disk content-addressed object cache with daemon/API/CLI/MCP; its README explicitly says block/volume caching is not implemented and GUI clients still use older routes. | Optional object cache for model/artifact downloads and reproducible build data, never a source of truth for mutable files. Wait for a stable API contract and eviction/pin semantics. |
| **NLP_CLI** | v0.1.1 offline intent router with typed actions and a safety gate; reads are constrained to a workspace and writes/execution/destruction require confirmation. | Intent front-end for the shared command catalog. Preserve its “route is decision-only” and confirmation semantics; never make classification itself authorization. |
| **AMTP** | Standard-library Android test/deploy runner for already-authorized ADB devices; deployment requires explicit serial and `--allow-install`. | Mobile QA provider for Omnisystem apps, gated by explicit device selection and install approval. Keep serial redaction and sequential suite execution. |
| **iGPU-shim / Project Synapse** | Vulkan implicit-layer/UMD shim with telemetry and adaptive GPU behavior according to its project docs; hardware/performance claims require independent validation. | Optional ModelMistress GPU deployment experiment, not a required backend. Begin with compatibility detection, opt-in telemetry and controlled benchmarks; use normal Vulkan/CPU fallback. Never assume a shim can safely route arbitrary model kernels. |
| **NOEMA** | Early experimental byte-level language model; its status retracts a matched-position quality claim and says it has not run on GPU. | Separate experimental ModelMistress provider/adapter only after it exposes a stable inference protocol. Preserve its evaluation caveats; do not call it a production model or imply iGPU acceleration works. |
| **SASHETT-3CL / SashOS** | A private working monorepo whose docs describe a WIP, separate Sash product, pure-Sash product-language goal, frozen Rust support and a bounded JS preview. | Compatibility surface only. Coordinate with its owner; use a documented HTTP/API boundary. No code copy, build, Rust execution or change to frozen hosts as part of this plan. |

AgentSentinel appeared twice in the request and is listed once here.

## Target integration architecture

```text
Desktop shell / Omarchy-inspired UX / NixOS profile / Qubes app-qube clients
                                  |
                      shared command registry
                   typed actions + capability grants
                                  |
             +--------------------+--------------------+
             |                    |                    |
        OmniHarness         Agent broker         app/provider APIs
             |           NLP-CLI + Sentinel       BrowzeIt / PEVV
             |                    |                    |
             +------------- ModelMistress ------------+
                                  |
                    optional ComputeFabric routing
                                  |
                   Transferd authenticated overlay
                    /            |             \
                 CacheIt   ClusteredFileServer   TransferDaemon UI
                    |
          DriveTier operator-approved placement

SystemWatchdog observes approved health/metrics; AMTP validates Android
clients; iGPU-shim and NOEMA remain opt-in experimental provider paths.
```

This is a logical relationship map, not a request that every service be
installed or run on every node. Local-only operation must remain useful without
the fabric, Qubes, NixOS, PEVV, CacheIt or optional AI/GPU components.

## Integration contracts and safety rules

1. **Discovery and versioning:** define a small service manifest with service
   ID, API/schema version, endpoint, health check, capabilities, data
   sensitivity, required permissions and owner. Use OpenAPI/JSON for existing
   HTTP APIs and protocol-native schemas where they already exist. Never infer
   a capability merely because a process is running.
2. **No monolithic Cargo expansion:** the root workspace should depend only on
   thin adapters or pinned published crates. Do not add independent full
   workspaces with conflicting profiles, toolchains, licenses or release
   cadences as path members.
3. **Trust is explicit:** Transferd pairing authenticates peers but does not
   automatically grant every peer inference, filesystem, secret or agent
   control. Apply per-service and per-operation authorization.
4. **Secret flow:** PEVV or an OS keystore owns secrets. APIs carry short-lived
   references/grants where possible. Never log tokens, vault contents, model
   prompts, browser cookies or raw paths by default.
5. **Agent safety:** NLP-CLI may classify/route; AgentSentinel may observe or
   request actions; neither alone authorizes a privileged operation. All
   writes, shell execution, installs, device deployment and storage moves
   require policy checks, least privilege, confirmation where appropriate and
   an auditable result.
6. **Data movement:** content hashes and provenance accompany artifacts.
   Transferd transports; CacheIt caches; ComputeFabric schedules; ClusteredFileServer
   stores only when its durability gates are met. Define retention and GC
   ownership before enabling automatic cleanup.
7. **GPU correctness:** ModelMistress is the model lifecycle/serving owner.
   iGPU-shim is optional beneath the runtime. NOEMA is an experimental
   inference provider. Capability negotiation, deterministic CPU fallback,
   correctness tests and measured per-device benchmarks precede promotion.
8. **OS isolation:** Qubes policies, NixOS generations and host OS security
   remain authoritative. Omnisystem adapters must fail closed when a required
   isolation, secret or authorization capability is absent.
9. **Supply chain:** pin repository commits, verify release artifacts and
   signatures, generate an SBOM, retain notices, and review each dependency's
   license before copying, linking or redistributing. PEVV's GPL-3.0-only
   package and ModelMistress's Apache-2.0 workspace need explicit compatibility
   review against the consuming Omnisystem components.
10. **Repo hygiene:** each upstream stays in its own repository. Do not copy
    dirty worktrees, local databases, model weights, secrets, generated
    binaries or build caches into Omnisystem. Use clean tagged releases or
    pinned commits and record the exact revision in the adapter manifest.

## Delivery order and exit gates

### Phase 0 — Baseline and ownership (required before implementation)

- Finish and review the separate Omnisystem flattening migration; its existing
  `Omnisystem/` remainder and active build processes are unrelated blockers and
  must not be mixed into this integration change.
- Record each repo's commit, branch, dirty status, license, CI result, supported
  platforms, API contract, owner and maturity in a machine-readable inventory.
- Confirm each project owner approves the intended integration and identify
  the canonical Transferd revision. Reconcile stale handovers with the actual
  checked-out branches before relying on them.
- Establish API contract tests and threat models for the shared command,
  service manifest and capability grants.

**Exit:** clean, pinned source references; written owners; no integration based
only on README feature claims.

The current local-checkout metadata snapshot is in
[`ECOSYSTEM_UPSTREAM_INVENTORY.json`](./ECOSYSTEM_UPSTREAM_INVENTORY.json).
It records revisions, branches, and dirty-entry counts, but intentionally marks
owner approval, CI, API compatibility, and license compatibility as unassessed.
It is not an exit-gate pass: several upstream worktrees are dirty and no
integration revisions or owner approvals have been pinned.

### Phase 1 — Local, read-only experience

- Implement one command/service registry consumed by the Omnisystem UI/CLI.
- Add read-only health/status adapters for ModelMistress, ComputeFabric,
  SystemWatchdog, CacheIt and TransferDaemon.
- Add Omarchy-inspired navigation/theme/clipboard/capture UX only where
  corresponding Omnisystem services exist; label unsupported actions.
- Do not add remote execution, agent write tools, automatic installs or
  filesystem moves in this phase.

**Branch implementation status:** The initial OmniHarness slice adds a
read-only integration catalog and opt-in GET health probes for those five
services. Probe URLs must be explicitly configured by an operator; redirects
are disabled, responses are not returned, and no integration endpoint is
contacted by default. This is only the first Phase 1 contract surface: the
shared UI/CLI registry and project-specific API compatibility tests are not
implemented, and no listed project is represented as fully integrated.

**Exit:** API compatibility tests, capability-denial tests, local-only mode and
no credential leakage in logs.

### Phase 2 — Fabric and data paths

- Reuse Transferd as the sole peer transport; add a small Omnisystem adapter.
- Validate the existing ComputeFabric↔ModelMistress bridge in clean,
  reproducible checkouts. Resolve caller-to-hub identity/quota mapping and
  restart-safe batch semantics before enabling it broadly.
- Integrate CacheIt as optional content cache with explicit pin/eviction
  behavior. Keep the original artifact store authoritative.
- Defer ClusteredFileServer production use until pairing, storage, crash
  recovery, conformance and restore tests pass.
- Add DriveTier only as plan/preview first; require operator approval and
  journaled undo for apply.

**Exit:** multi-node conformance, network partition/failover tests, artifact
hash checks, secret isolation and recovery drills.

### Phase 3 — AI, browser and human approvals

- Add ModelMistress as the sole model endpoint; let OmniHarness call its
  versioned APIs and KMs.
- Route agent intents through NLP-CLI, then validate them against a capability
  policy; record run/control events in AgentSentinel with privacy filtering.
- Add BrowzeIt as a separate provider with origin-scoped profile and explicit
  browser-control permissions. Never pass passwords/cookies to agent prompts.
- Add PEVV secret grants only after the license and vault protocol review.
- Add iGPU-shim and NOEMA behind disabled-by-default provider flags, with
  correctness/quality baselines and clear experimental labels.

**Exit:** denied-action tests, prompt/path/token redaction checks, per-agent
quotas, model attribution, reproducible GPU/CPU comparisons and rollback.

### Phase 4 — OS profiles and release

- Publish NixOS modules/flake and VM-tested images.
- Develop a Qubes profile with templates, qrexec policies, disposable workflows,
  GUI/file transfer and threat-model review on Qubes.
- Coordinate SashOS API/client work with its owner and its repository rules.
- Run AMTP against authorized Android test devices for supported mobile builds.
- Publish a platform support matrix, signed artifacts, SBOM and update/rollback
  procedures.

**Exit:** per-platform acceptance evidence; no claim that a profile inherits
another OS's security properties without testing.

## Explicit non-goals

- Do not merge NixOS, Qubes OS, Omarchy or SashOS source into the Omnisystem
  Cargo workspace.
- Do not claim to implement a hypervisor, a secure compartment boundary or a
  complete Linux distribution through UI/service integration alone.
- Do not replace Transferd with TransferDaemon's application-specific copy of
  the core.
- Do not use ClusteredFileServer as durable storage before its documented
  milestones are complete.
- Do not treat a model router, agent trace collector, paired node, cache hit,
  GPU shim or README claim as a security guarantee.
- Do not automatically install, execute, upload, delete, relocate or expose
  user data in the name of integration.

## Source references

- Omarchy feature catalog and security/CLI/snapshot/AI guides:
  [repository](https://github.com/omacom/omarchy), [manual index](https://github.com/omacom/omarchy/blob/quattro/README.md),
  [security](https://github.com/omacom/omarchy/blob/quattro/manual/48-security.md),
  [CLI](https://github.com/omacom/omarchy/blob/quattro/manual/14-omarchy-cli.md),
  [snapshots](https://github.com/omacom/omarchy/blob/quattro/manual/47-system-snapshots.md),
  [AI](https://github.com/omacom/omarchy/blob/quattro/manual/17-ai.md).
- [NixOS manual](https://nixos.org/manual/nixos/stable/).
- [Qubes architecture](https://doc.qubes-os.org/en/latest/developer/system/architecture.html).
- Local project READMEs and normative specs in the checkouts under
  `X:\Projects\`: `SASHETT-3CL`, `ComputeFabric`, `ModelMistress`, `BrowzeIt`,
  `Transferd`, `TransferDaemon`, `ClusteredFileServer`, `PEVV`,
  `SystemWatchdog`, `DriveTier`, `AgentSentinel`, `CacheIt`, `NLP_CLI`, `AMTP`,
  `iGPU-shim` and `NOEMA`. Local project worktrees were inspected read-only;
  their feature descriptions are not reproduced here as independently
  verified performance or security claims.
