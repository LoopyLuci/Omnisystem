# Omnisystem ecosystem integration map

**Status:** Architecture baseline and staged integration plan. This document
does not claim that the listed projects are already integrated into Omnisystem.
**Reviewed:** 2026-12-03.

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
production OS, hypervisor, or unified runtime. The graph report in
`graphify-out/` is a path-rebased historical snapshot, not a full refresh;
validate current paths and behavior against source and manifests.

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

## UOSC kernel boundary and current status

**Audit snapshot: 2026-12-03.** UOSC is a kernel research/bring-up project,
not the integration host for every product feature in this map. The current
checked-in evidence is a portable Rust reference library with 64 passing tests
and an x86-64 kernel whose status log records 22/22 QEMU checks at `-smp 2`.
That kernel starts one application processor, tests its exception path, and
parks it; it does not provide multi-core scheduling. Titan `.ti`/`.hlx` files
are specifications, `.ax` files are unchecked proof sketches, and the Lean
proofs cover only a limited subset. The old completion claims in UOSC's
`docs/` tree are not implementation evidence.

| Capability requested | Correct layer and current boundary |
|---|---|
| NixOS, Omarchy, Qubes OS, SashOS | Deployment or compatibility adapters owned by Omnisystem/platform projects. They are not UOSC kernel modules. Qubes remains the isolation authority; SashOS work requires owner approval. |
| Desktop GUI, CLI, TUI, settings | User-space shell and shared command/service registry. UOSC has no user-facing shell or desktop interface. |
| ModelMistress, NLP-CLI, agents, generated code/assets | Optional, isolated user-space services behind versioned APIs and explicit capability/approval policies. Never load model runtimes or generation pipelines into the kernel. |
| Quantum simulation/emulation | Optional user-space workload/toolchain with explicit hardware capability detection; not a kernel requirement. |
| “Quantum encryption” | Specify the actual threat and use case. Use standardized post-quantum cryptography from vetted implementations at the boot, transport, or service boundary; UOSC currently has no cryptography. |
| Legacy OS transition | Separate installer/importer and migration tooling with backup, compatibility checks, rollback, and a tested per-platform support matrix. Do not promise arbitrary in-place kernel replacement. |

Before any adapter depends on UOSC as a production platform, require: a
general process and executable-loading model; a stable syscall/service ABI;
per-core hardening and genuinely SMP-safe scheduling, memory, interrupt, and
TLB handling; a real driver/storage/network foundation; a reviewed boot/update
trust chain; pinned toolchains and dependencies; and automated CI/QEMU plus
hardware qualification. Keep the kernel small and make higher-level features
optional, separately versioned services.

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

### Phase 0 baseline snapshot (2026-12-03 22:58 -05:00)

The external-project portion is a read-only point-in-time inventory, **not**
an approval to use those checkouts as integration inputs. Status counts below
are the number of short-status entries (an untracked directory is one entry),
not a recursive file count. Root-level license filenames are markers only:
their absence does not prove a repository or dependency is unlicensed. Workflow
file counts do not establish that CI passes. No external-project source was
copied or changed, and no active build was stopped.

| Scope | Observed state | Phase 0 consequence |
|---|---|---|
| Omnisystem root | `wip/flattening-migration-worktree` at `8428955b2` (`Flatten Omnisystem project layout`); `cargo metadata --no-deps` reports 373 packages/members. The integration branch `feature/ecosystem-integration-upgrade` is at `81ae2dd00`, based on `8428955b`, but is not checked out here. | Flattening baseline is present. Integration code must be reviewed/ported as a separate change; the branch's older map must not overwrite this plan. |
| Root worktree | UOSC submodule worktree is dirty (no staged pointer change shown); untracked integration map and build-related paths `docs/4-Languages/VERA/build/`, `scripts/build/`, and `src/tools/scripts/build/`. The old nested `Omnisystem/` directory is absent at the root. | Preserve these changes; inspect generated/untracked content before staging. This checkout is not clean. |
| UOSC submodule | Detached at `ec4cf06`; local edits in README, docs, driver specifications, and kernel comments. | Keep these edits; don't update the submodule pointer or claim the submodule checkout is clean. |
| Protected data | `_Archive` is a normal directory. `target` is a junction to `D:\cold\rust-targets\Omnisystem`. | Inventory before any movement; do not recursively delete or relocate either path. |
| Active builds | The earlier process snapshot observed ComputeFabric `cargo test -j 1 -p cf-core -p cf-api` at PID 999484 compiling Cranelift to `D:\ClaudeCodeTemp\ComputeFabric\target-placement`. A later process-table check no longer found PID 999484; this does not establish whether those tests completed successfully. | The observed process is no longer present. Do not infer a passing result or remove its outputs; ask the project owner for the test result if it gates integration. |
| Integration worktree | Separate `Z:\Projects\Omnisystem-ecosystem-upgrade` worktree on `feature/ecosystem-integration-upgrade`, based at `81ae2dd00`. Catalog phase labels now match this roadmap and include UOSC/quantum entries. The API publishes explicit versioned Pydantic response models for catalog and health, and the CLI validates responses against those models. The CLI provides read-only `ecosystem list`, `ecosystem health`, and a keyboard-driven `ecosystem tui`; the Workspace System Health panel reads the same endpoints through Tauri commands. The Python workflow installs test dependencies and runs `pytest`; the orchestrator suite passes 92 tests. Frontend type checks report zero errors (11 existing warnings), the UI production build succeeds, and `cargo check -p workspace --bin workspace` succeeds after fixing the standalone placeholder workspace boundary and enabling the already-used Windows threading API feature. The integration implementation is maintained on this feature branch and has not been merged into the root flattening worktree. | This is partial catalog, CLI/TUI, desktop display, and test-CI progress only; a shared command registry/capability contract is absent, Ruff and `pip-audit` remain informational, dependency inputs are not locked, and upstream approval gates are not complete. Cargo reports existing unrelated warnings. Review and port as a distinct change after Phase 0. |

| Project checkout | HEAD | Branch | Git status snapshot | Root license file | Workflow files |
|---|---|---|---|---|---|
| SASHETT-3CL | `ee43fae` | `sash-shell-m3` | 17 entries: 9 modified, 8 untracked (including JVM crash logs) | none at root | 0 |
| ComputeFabric | `a3036c0` | `main` | 7 untracked entries; previously observed test process ended, result unknown | none at root | 1 |
| ModelMistress | `8b20eb8` | `main` | 1 modified path (`engines/rigel`) | none at root | 1 |
| BrowzeIt | `d216183` | `main` | 17 untracked entries, including multiple nested browser projects | none at root | 0 |
| Transferd | `306eadc` | `main` | 0 entries | `LICENSE` (MIT) | 1 |
| TransferDaemon | `2b04126` | `tdov2-short-invite` | 0 entries | `LICENSE` (MIT) | 2 |
| ClusteredFileServer | `d1ae32d` | `feat/cli-local-node` | 0 entries | none at root | 1 |
| PEVV | `d73e921` | `main` | 0 entries | `LICENSE` (GPL-3.0) | 5 |
| SystemWatchdog | `4236b42` | `feat/modelmistress-link` | 1 untracked entry (`.claude/`) | none at root | 0 |
| DriveTier | `5b3717e` | `feat/named-folder-label` | 0 entries | none at root | 0 |
| AgentSentinel | `6f0f83d` | `main` | 8 entries: 4 modified, 4 untracked | none at root | 2 |
| CacheIt | `328e438` | `main` | 0 entries | none at root | 2 |
| NLP_CLI | `b96e776` | `feat/desktop-gui` | 38 entries: 27 modified, 11 untracked (including Cargo logs) | `LICENSE` (MIT) | 1 |
| AMTP | `0f38fcd` | `main` | 19 entries: 4 modified, 15 untracked | none at root | 1 (under untracked `.github/`) |
| iGPU-shim | `60cbad5` | `main` | 0 entries | none at root | 0 |
| NOEMA | `11352a8` | `main` | 0 entries | none at root | 0 |

Git reported dubious ownership for the ModelMistress and TransferDaemon
directories. Their revisions/status above were read using a command-scoped
`safe.directory` exception; no global Git trust configuration was changed.
This exception does not verify who created the worktrees or approve executing
their code.

### Latest GitHub Actions observation (2026-12-03 22:58 -05:00)

This is the newest run returned by `gh run list` for each GitHub origin, not a
claim that the checked-out dirty tree passed CI. A result is checkout-matched
only when its SHA equals the local HEAD above. The returned history showed:

| Repository | Workflow / branch | Run SHA | Latest result |
|---|---|---|---|
| SASHETT-3CL (`LoopyLuci/Sash`) | No runs returned | — | No evidence |
| ComputeFabric | `CI` / `main` | `2bfe9f6` | Failure; different from checkout |
| ModelMistress | `ci` / `main` | `99c5cbd` | Failure; different from checkout |
| BrowzeIt | No GitHub origin detected | — | Not queried |
| Transferd | `core` / `main` | `2249fca` | Queued; different from checkout |
| TransferDaemon | `core-sync` / `main` | `b1b0ed1` | Success; different from checkout |
| ClusteredFileServer | `proto` / `feat/gui-daemon-and-local-files` | `5e88099` | Success; different from checkout |
| PEVV | `CodeQL` / `main` | `d73e921` | Success on checkout SHA, but this was CodeQL, not evidence that its test/build workflow passed |
| SystemWatchdog | No runs returned | — | No evidence |
| DriveTier | No runs returned | — | No evidence |
| AgentSentinel | `CI` / `main` | `6f0f83d` | Failure on checkout SHA |
| CacheIt | `CI` / `main` | `08f5b1c` | Failure; different from checkout |
| NLP_CLI | `ci` / `feat/desktop-gui` | `6f462ce` | Success; different from checkout |
| AMTP | No runs returned | — | No evidence |
| iGPU-shim | `CI` / `main` | `a07c04c` | Failure; different from checkout |
| NOEMA | No runs returned | — | No evidence |

These results do not replace local clean-checkout builds, branch-specific
acceptance, owner approval, or license/API review. In particular, do not treat
a green run on a different commit or a security scan as proof that the current
checkout is integration-ready.

### Exact-checkout CI and license metadata follow-up (2026-12-03)

A read-only GitHub Actions query compared the full local HEAD of each linked
checkout with workflow run SHAs. Exact matches found:

| Checkout HEAD | Matching workflow results |
|---|---|
| ModelMistress `8b20eb8651ce841d5bea14466bff4198c27f94ac` | `ci` failed ([46570196145](https://github.com/LoopyLuci/ModelMistress/actions/runs/46570196145)) |
| Transferd `306eadc4484737ddcccd80cf4244410288c92464` | `core` succeeded ([46559264697](https://github.com/LoopyLuci/Transferd/actions/runs/46559264697)) |
| TransferDaemon `2b041267a9c9eaf14418931411fb64bd39778fe2` | `CI` failed ([43740315386](https://github.com/LoopyLuci/TransferDaemon/actions/runs/43740315386)) |
| PEVV `d73e9214d1c867000227e8f5a88d494498fc977a` | `Rust` ([46345465538](https://github.com/LoopyLuci/pevv/actions/runs/46345465538)), `CI` ([46345465496](https://github.com/LoopyLuci/pevv/actions/runs/46345465496)), and both `Secret scan` runs ([46439193904](https://github.com/LoopyLuci/pevv/actions/runs/46439193904), [46345465533](https://github.com/LoopyLuci/pevv/actions/runs/46345465533)) failed; `Release`, both `CodeQL` runs, and `Dependabot Updates` succeeded. |
| AgentSentinel `6f0f83d237b45e49c9aa0633ccef347af775bb3b` | `CI` failed ([38583033768](https://github.com/LoopyLuci/AgentSentinel/actions/runs/38583033768)) |

Failed-job metadata (not logs) narrows the visible gates: ModelMistress failed
its Rust library tests; TransferDaemon failed workspace check, audit, fuzz,
test, macOS build, formatting, benchmark, and Clippy jobs; AgentSentinel failed
its ClickHouse-backed daemon integration, Python SDK, and contracts tests;
PEVV failed Clippy and Android unit/lint/build steps. The underlying causes
remain unverified. Secret-scan logs were not fetched. These failures need
owner-led diagnosis and resolution, not assumptions based on job names.

No exact-HEAD workflow run was returned for the other ten GitHub-linked
checkouts. BrowzeIt still has no detected GitHub origin and was not queried.
No matching run is absence of evidence, not a passing or failing result. The
ComputeFabric test rerun above remains separate local test evidence.

GitHub's repository license detector returned `MIT` for Transferd and
TransferDaemon, `GPL-3.0` for PEVV, and `Apache-2.0` for CacheIt. The detector
returned no SPDX license for the other linked repositories; this does not prove
they lack a license. CacheIt's remote detection is evidence to inspect its
tracked license despite the earlier local inventory finding no root `LICENSE`
marker. PEVV's GPL-3.0 terms require explicit compatibility review before
vendoring or distributing its code. None of these detections is owner approval
or a license compatibility determination.

**Phase 0 remains open.** Clean Git status on some checkouts is not evidence of
pinned release inputs. Owners, written approvals, license compatibility,
authoritative CI results, API support levels, and complete clean-checkout
builds are still unverified. Do not advance to source integration on the
strength of these snapshots. Exact-HEAD runs currently fail for ModelMistress,
TransferDaemon, AgentSentinel, and multiple PEVV workflows; resolve their
failures or obtain owner-accepted waivers, and secure the remaining Phase 0
evidence before integration.

### Integration-branch CI validation (2026-12-03 23:16 -05:00)

The feature branch was published without merging and the orchestrator workflow
was manually dispatched against `91715e29bd567bdb8d113c1753cfa849fe601d9e`.
Run [47265254709](https://github.com/LoopyLuci/Omnisystem/actions/runs/47265254709)
completed successfully: package compilation, server import, orchestrator tests,
and informational Ruff job passed; `pip-audit -r requirements.txt` reported no
known vulnerabilities in the declared dependency graph. An earlier full
environment audit reported three advisories in runner-provided `setuptools
79.0.1`; the workflow was scoped to declared project dependencies rather than
misattributing that ambient package to the application. This does not certify
the whole workspace, external projects, or unpinned future dependency
resolution.

### ComputeFabric test rerun (2026-12-03)

With no matching ComputeFabric build process active, reran
`cargo test -j 1 -p cf-core -p cf-api` at checkout
`a3036c04f8782f1131ac004dc04623f6dff9783d`. All selected unit and integration
tests passed (166 total, 0 failed; 8m39s). The run used the checkout's existing
local `target/` directory; it did not alter tracked source or touch the earlier
external `target-placement` output. Seven pre-existing untracked paths remain.
This is fresh local test evidence, not the result of the earlier process.

### Current phase execution status (after CI and ComputeFabric retests, 2026-12-03)

| Phase | State | Evidence and remaining gate |
|---|---|---|
| 0 — Baseline and ownership | **In progress; exit gate not met** | The exact-HEAD CI follow-up above found passing Transferd CI, failing ModelMistress, TransferDaemon, AgentSentinel, and multiple PEVV workflows, with no matching run for ten other GitHub-linked checkouts; BrowzeIt has no detected origin. The selected ComputeFabric core/API tests pass locally at its recorded HEAD, but this is not upstream CI evidence. Resolve dirty-worktree ownership, pin approved clean revisions, and collect owner/license/API evidence. |
| 1 — Scope and contracts | **Partial; exit gate not met** | Ecosystem catalog, health, and command-catalog responses are typed, versioned `1.0`, and published in OpenAPI. The read-only command registry names two operations, declared capabilities, client surfaces, and effects; it explicitly marks authorization as not enforced. Owner-reviewed service manifests, actual capability-grant enforcement, threat-model sign-off, and provider-owner review remain open. |
| 2 — Build and supply chain | **Partial; exit gate not met** | 94 orchestrator tests pass locally; CI run `47265254709` passes on exact SHA `91715e29b`, and the declared requirements audit reports no known vulnerabilities. Ruff remains informational and the local full check reports 18 existing findings in the large CLI/server modules (none on the new registry lines); dependencies and actions are not fully pinned. |
| 3 — Local-first UX | **Partial; exit gate not met** | CLI commands, the keyboard-driven TUI, and the Workspace System Health panel expose the same read-only command catalog alongside integration and health views. Validation: `svelte-check` reports zero errors and 11 existing warnings; Vite production build and the Tauri `workspace` binary check succeed. Localization, broader parity, authorization UX, accessibility acceptance, and user testing remain open. |
| 4 — Service lifecycle and controls | **Not started** | Existing health probes are read-only; lifecycle supervision, permission matrix, and failure-injection acceptance remain open. |
| 5 — AI, agents, browser, secrets, generation | **Not started** | Catalog metadata is not a provider, approval, secret-grant, or generation-job integration. |
| 6 — Fabric and data paths | **Not started** | No production transfer/compute/cache/storage integration or multi-node recovery evidence is delivered. |
| 7 — NixOS/Omarchy profile | **Not started** | No flake or VM acceptance evidence is delivered. |
| 8 — Qubes/SashOS adapters | **Not started** | No Qubes policy test evidence or SashOS owner-approved API agreement is available. |
| 9 — Legacy transition | **Not started** | No supported migration matrix, verified backup/restore, or rollback implementation is delivered. |
| 10 — GPU/quantum workloads | **Not started** | iGPU-shim/NOEMA remain experimental; no quantum simulator adapter or correctness baseline is delivered. |
| 11 — UOSC promotion | **Not started** | Prior documentation corrections are not kernel hardening, an ABI, SMP safety, or production qualification. |
| 12 — Release qualification | **Not started** | No release candidate, signed artifacts, full CI/security/accessibility reports, or operational acceptance is delivered. |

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

The phases are **quality gates, not calendar estimates**. A phase may be
split into small reviewable changes, but its exit evidence must pass before
dependent work is enabled. Independent upstream work may proceed in parallel
only after the shared contracts in Phase 1 are agreed. “Flawless” cannot be
guaranteed; the release standard below is designed to make failures detectable,
contained, recoverable, and explicitly accepted rather than hidden.

### Recommended first release

Target a **local-first Omnisystem release**, not the entire ecosystem at once:
shared GUI/CLI/TUI command catalog and settings; one supported host/profile
selected from Phase 0 evidence; read-only service discovery/health; optional
ModelMistress access through its stable API; and signed, reproducible
install/update/rollback artifacts. Do not make Qubes, SashOS, remote execution,
agent write actions, durable clustered storage, GPU acceleration, quantum
simulation, migration, or UOSC a dependency of this first release. Ship each
later capability as an independently gated opt-in profile/provider.

### Phase 0 — Establish a safe baseline and accountable owners

**Depends on:** none.

**Work:** preserve the current branches and dirty worktrees. Reconfirm that
the Omnisystem root is based on the reviewed flattening commit `8428955b` or a
reviewed descendant, and that Cargo metadata still resolves the expected
373-package workspace. The ecosystem foundation commit `81ae2dd00` is a
separate integration branch; verify or port it explicitly rather than
assuming it is present in every worktree. Check active builds before any path
change. Keep the external `target` junction untouched; inventory its
destination as generated data. Inventory `_Archive` and build outputs before
any relocation, and never make recursive deletion a cleanup step.

For every listed project, record canonical repository, pinned commit/tag,
branch and dirty state, maintainer/approval contact, license, actual CI
evidence, supported platforms, toolchain, API maturity, data sensitivity,
known limitations, and integration owner. Reconcile inventory findings
against clean checkouts; do not treat README claims or workflow-file presence
as passing CI. Record the Omnisystem workspace, UOSC, ignored lockfiles,
toolchain pins, and generated/external data separately.

**Deliverables:** reviewed baseline inventory; preserved-worktree/backup
record; ownership and license decisions; dependency and risk register; list
of declared first-release platforms and required features.

**Exit gate:** root workspace metadata matches the reviewed baseline; no
source is vendored or executed without a clean pinned revision, identified
owner, license decision, and known build/test entry point. Active builds,
dirty worktrees, `_Archive`, and the target junction are explicitly protected.
Existing unrelated changes are preserved.

### Phase 1 — Product scope, architecture, and versioned contracts

**Depends on:** Phase 0.

**Work:** choose an explicit first-release product slice and supported
platforms rather than attempting to ship every profile at once. Define the
service manifest, API/schema versioning, health/readiness semantics, typed
commands, identity propagation, capability grants, audit events, error model,
configuration ownership, data classification, and deprecation policy.
Specify user journeys and accessibility requirements for GUI, CLI, and TUI;
all three must use the same command definitions and authorization path.
Threat-model local processes, agent tools, network peers, browser data,
secrets, model inputs/outputs, updates, and migration.

**Deliverables:** architecture decisions; OpenAPI/protocol schemas; command
catalog; service lifecycle contract; data-flow and threat models; compatibility
policy; API contract-test harness; initial UX and accessibility acceptance
criteria.

**Exit gate:** contract review by the owners of each first-wave provider;
versioned schemas and negative/denial cases are testable; no UI or adapter
invented against an undocumented private API.

### Phase 2 — Reproducible build, CI, and supply-chain foundation

**Depends on:** Phases 0–1.

**Work:** establish supported toolchain versions, locked dependency
resolution, clean-checkout build commands, cache-independent CI, artifact
provenance, signed release artifacts, SBOM generation, license/notice
collection, secret scanning, dependency and vulnerability review, and
reproducible-build checks where toolchains permit. Add separate jobs for the
root workspace and independently versioned projects; do not join their
workspaces just to simplify orchestration. If Android is in the declared
support scope, wire AMTP as an opt-in device test/deploy job that requires an
explicit device serial and install approval; CI must never deploy to an
ambiently connected device.

**Deliverables:** CI matrix for declared targets; one-command local build/test
entry points; build provenance and SBOM; dependency/license approval records;
artifact retention and signing design; CI failure ownership and triage process.

**Exit gate:** clean checkout builds from pinned inputs; all required CI jobs
pass; no unreviewed license or dependency exception; CI can detect a changed
API contract and produce attributable artifacts.

### Phase 3 — Local-first vertical slice and shared user experience

**Depends on:** Phases 1–2.

**Work:** implement one complete local-only journey: discover a configured
service, inspect health, change a safe preference, invoke a read-only command,
and display actionable errors in the GUI, CLI, and TUI. Add the common command
registry, application catalog, onboarding and settings shell. Adopt Omarchy
feature concepts (navigation, themes, status, clipboard/capture) selectively;
each visible action must have a real provider or be visibly unavailable.
Keep local use functional with networking and optional services disabled.

**Deliverables:** shared command/API clients; accessible design system and
navigation; configuration schema and migration rules; service discovery and
read-only diagnostics; UI/CLI/TUI conformance tests; supported local demo.

**Exit gate:** the same command has consistent schema, authorization, result,
and error behavior in all frontends; accessibility checks pass for the
supported flows; offline/local-only mode passes; unsupported controls do not
silently succeed.

### Phase 4 — Service lifecycle, observability, and least-privilege controls

**Depends on:** Phases 1–3.

**Work:** create thin versioned adapters and supervised lifecycle for
first-wave services. Start with read-only health/status for ModelMistress,
ComputeFabric, SystemWatchdog, CacheIt, and TransferDaemon. Integrate
SystemWatchdog as read-only telemetry and AgentSentinel as privacy-filtered
observability; no process control or agent action authority yet. Apply
per-service permissions, path/network allowlists, bounded timeouts, explicit
failure states, redaction, and auditable user-visible errors.

**Deliverables:** adapters and contract tests; service start/stop/readiness
rules; structured redacted logs; health dashboards; permission matrix; failure
injection tests for unavailable, incompatible, and unhealthy providers.

**Exit gate:** adapters fail closed on missing capabilities or bad API
versions; logs contain no secrets, prompts, cookies, or raw sensitive paths;
read-only integrations cannot mutate provider or host state.

### Phase 5 — AI, agents, browser, secrets, and generative workflows

**Depends on:** Phases 1–4. Enable one provider/action family at a time.

**Work, in dependency order:**

1. Make ModelMistress the optional canonical model endpoint through its
   versioned API; preserve local operation without it.
2. Use NLP-CLI only to classify and route typed intents. An independent
   policy/capability check decides whether an action is allowed; confirmation
   remains mandatory for writes, execution, installs, and destructive actions.
3. Instrument agent runs with AgentSentinel after redaction, scoped identities,
   retention controls, and replay/privacy policy are defined.
4. Integrate BrowzeIt as an opt-in provider with isolated browser profiles,
   origin-scoped permissions, and explicit consent for agent control. Never
   expose cookies, credentials, or unrestricted browsing to prompts.
5. Add PEVV only after GPL-3.0-only obligations, vault protocol, unlock UX,
   short-lived grants, and secret-redaction behavior are reviewed.
6. Add code and asset-generation workflows (image, audio, video, and 3D only
   where a validated provider exists) as user-space jobs. Track model/provider,
   prompt and input provenance according to privacy policy, output format,
   license/usage constraints, resource limits, cancellation, and safe export.

**Deliverables:** provider-specific contract suites; typed action schemas;
approval UX; per-agent quotas; model and job attribution; generation-job
metadata and export controls; redaction and refusal tests.

**Exit gate:** adversarial tests prove classification alone cannot authorize
an action; denied and canceled actions leave no side effects; no secret reaches
model context or logs by default; generation outputs are labeled with
provider/provenance and resource usage; an unavailable provider leaves the
core product usable.

### Phase 6 — Authenticated fabric, transfer, cache, storage, and placement

**Depends on:** Phases 1–4; Phase 5 only for remote AI jobs.

**Work, in dependency order:**

1. Pin Transferd as the single canonical peer transport, pass its protocol
   conformance vectors, and add an Omnisystem adapter. Pairing authenticates a
   peer but grants no application privileges by itself.
2. Connect ComputeFabric job placement, artifact references, identity/quota
   mapping, cancellation, and restart-safe batch semantics to that transport.
   Verify the existing ComputeFabric↔ModelMistress bridge from clean,
   reproducible checkouts.
3. Add CacheIt only for immutable/content-addressed objects, with explicit
   pin, eviction, integrity, and cache-miss behavior. The authoritative
   artifact store remains separate.
4. Expose TransferDaemon as the user client over the canonical Transferd core;
   verify its sync procedure and do not vendor a second core.
5. Keep ClusteredFileServer out of production until pairing, storage
   semantics, crash recovery, consistency, backup/restore, and conformance are
   implemented and tested.
6. Keep DriveTier plan/preview-only initially. Apply requires operator
   confirmation, protected-path checks, open-handle checks, durable journal,
   verified copy, and tested undo.

**Deliverables:** protocol and bridge conformance results; multi-node test
environment; partition/reconnect and replay tests; content-hash verification;
quota and authorization policies; restore drills; operator-approved placement
workflow.

**Exit gate:** untrusted peers cannot access services without separate grants;
network partition, duplicate/replayed request, cancellation, and restart cases
have deterministic outcomes; artifacts verify by hash; recovery restores
declared data; storage moves are journaled and reversible.

### Phase 7 — NixOS and Omarchy-inspired deployment profile

**Depends on:** Phases 1–6 for the features included in the profile.

**Work:** publish pinned Nix flake outputs and small typed NixOS modules for
only supported services; set systemd sandboxing, users/groups, firewall,
secrets references, persistent state, upgrade, and rollback behavior. Provide
an optional Omarchy-inspired UX profile over supported NixOS packages and
services. Do not copy upstream scripts or imply Arch package compatibility.

**Deliverables:** supported-system matrix; Nix evaluation and build jobs;
NixOS VM tests for install, boot, service health, upgrade, rollback, and
uninstall; reproducible profile documentation; license attribution where
upstream implementation is reused.

**Exit gate:** a clean VM can install, use, upgrade, recover, and remove the
profile without undeclared host mutations; unsupported hardware/features are
reported rather than silently assumed.

### Phase 8 — Qubes and SashOS compatibility adapters

**Depends on:** Phase 1 and the relevant stable service contracts; Qubes and
SashOS do not depend on the NixOS profile.

**Work:** for Qubes, map roles to app qubes, qrexec RPC/file policies,
disposable workflows, GUI/file transfer, and secret domains. Test the actual
Qubes trust boundary; do not advertise ordinary process isolation as a
substitute. For SashOS, proceed only with written owner agreement and a
documented supported API/client boundary; follow canonical-language, frozen
host, and build rules. No source merge or unapproved execution.

**Deliverables:** Qubes threat model and policy package; Qubes VM/manual test
evidence; SashOS API agreement, compatibility fixture, and owner-approved
conformance tests if that workstream is authorized.

**Exit gate:** Qubes tests confirm least-privilege qrexec and no secret leakage
between domains; SashOS integration has explicit owner approval and does not
violate its repository rules. A skipped/unauthorized SashOS path is marked
unsupported, not counted as complete.

### Phase 9 — Legacy OS transition, import, recovery, and rollback

**Depends on:** the declared target profile's exit gate (Phase 7 or 8 where
applicable) and complete backup/recovery contracts.

**Work:** start with read-only inventory and compatibility assessment; support
export/import of user-selected data and settings; prefer a new install,
dual-boot, or virtualization before any in-place transition. Define
per-source-OS compatibility, encryption/key handling, disk layout, drivers,
bootloader, rollback, and recovery media. Never infer safety from a successful
file copy.

**Deliverables:** explicit source/target support matrix; nondestructive
dry-run; verified backup and restore; signed migration manifest; failure
injection and interruption tests; operator confirmation and recovery
instructions.

**Exit gate:** backup restore is proven before migration; interruption at
every destructive boundary is recoverable; unsupported source layouts block
the operation; no default path erases or overwrites user data.

### Phase 10 — Optional GPU, quantum simulation, and advanced workloads

**Depends on:** stable Phase 5 job/provider contracts and Phase 6 artifact
transport; independent of UOSC.

**Work:** keep iGPU-shim and NOEMA disabled by default until correctness,
compatibility, quality, and repeatable per-device benchmark evidence exists.
Provide normal ModelMistress CPU/runtime fallback and label experiments.
Implement quantum simulation/emulation as a bounded user-space provider with
explicit resource limits, reproducible inputs, and a supported simulator/
hardware matrix. Treat post-quantum cryptography as a separate security
project: use vetted standards and implementations, never custom “quantum
encryption.”

**Deliverables:** provider capability negotiation; correctness/reference
vectors; performance and energy baselines; CPU fallback tests; resource
quotas; quantum-simulator reproducibility and limit documentation; cryptography
design review where applicable.

**Exit gate:** results match reference correctness tests; acceleration is
opt-in and demonstrably beneficial on named hardware; unsupported devices use
fallback; no experimental accelerator or simulator is required for core
operation.

### Phase 11 — UOSC kernel research and promotion gates (separate track)

**Depends on:** no Omnisystem user-space phase. This track may proceed
independently, but no production adapter may depend on it until all promotion
gates pass.

**Work:** keep the reference library, Lean proofs, Titan/Axiom specifications,
and x86-64 kernel claims separately scoped. First pin toolchains and automate
the current Cargo/Lean/QEMU checks. Then define, implement, and review in
sequence: executable loading and process lifecycle; stable syscall/service
ABI; per-core CPU-feature hardening; SMP-safe scheduler, allocator, memory,
interrupt and TLB handling; storage/network/driver model; authenticated boot,
update and recovery. Obtain independent security review and hardware
qualification before any production designation. AI, GUI, model serving,
asset generation, and quantum simulation remain user-space workloads.

**Deliverables:** evidence-backed status file per component; CI logs tied to
source revisions; ABI compatibility tests; threat model; formal proof scope
and limitations; independent review findings; hardware support matrix.

**Exit gate:** all features advertised for a release exist in executable code
and have passing tests; unresolved critical/high security findings block
promotion; one-AP smoke tests are never represented as SMP support; no
specification or proof sketch is described as compiled or machine-checked.

### Phase 12 — Release candidate, production qualification, and operations

**Depends on:** every phase included in the declared release scope. A release
may omit later/optional phases; it must not claim them as shipped.

**Work:** build from a clean pinned checkout; run the complete declared CI
matrix, integration and failure-injection suites, security review, accessibility
acceptance, upgrade/rollback drills, license review, SBOM/provenance/signature
verification, and supported-platform acceptance. Stage deployment from
internal testing to limited canary and then general availability. Document
monitoring, incident response, vulnerability intake, support lifecycle, data
retention, and rollback/withdrawal procedures. Run the final AMTP suite only
against explicitly authorized Android test devices, with serial redaction and
install permission enabled only for tests that require deployment. Refresh
Graphify only after all path-changing migrations are complete; if the full
repository corpus is too large for a reliable build, publish a clearly scoped
graph instead of relabeling the historical path-rebased snapshot as current.

**Deliverables:** release candidate and reproducible build record; signed
artifacts; SBOM and license notices; test/security/UX reports; operator and
user documentation; support lifecycle; rollback and incident runbooks.

**Exit gate:** zero failing required tests; zero unreviewed critical/high
security findings; every shipped dependency and license is approved; all
supported platform rows have acceptance evidence; release artifacts verify
against published provenance; upgrade and rollback pass on clean test
environments; remaining risks have named owners and explicit sign-off.

### Dependency and promotion summary

| Workstream | Earliest start | Required predecessor gates | May ship independently? |
|---|---:|---|---|
| Core GUI/CLI/TUI and local registry | Phase 3 | Contract and build foundation | Yes, local-only |
| SystemWatchdog read-only and provider health | Phase 4 | Service manifest, privacy and permissions | Yes |
| ModelMistress / NLP-CLI / AgentSentinel / BrowzeIt / PEVV | Phase 5 | Typed actions, authorization, approval UX, redaction | Each provider is optional |
| Transferd / ComputeFabric / CacheIt / TransferDaemon | Phase 6 | Identity, schemas, conformance and data ownership | Yes, when each service's gate passes |
| ClusteredFileServer durable storage | Phase 6, last | Pairing, consistency, crash recovery, backup/restore | No, not before durability gate |
| NixOS / Omarchy-inspired profile | Phase 7 | Stable core API; NixOS VM test environment | Yes, as a separate profile |
| Qubes profile | Phase 8 | Stable service contracts; Qubes test environment | Yes, as a separate profile |
| SashOS adapter | Phase 8 | Written owner approval and compatible API | Only if authorized |
| AMTP Android validation | Phase 2 setup; Phase 12 release run | Supported Android target; explicit device authorization | QA/deployment only |
| Legacy migration | Phase 9 | Profile support, backup/restore, recovery proofs | No, not before rollback gate |
| iGPU-shim / NOEMA / quantum simulation | Phase 10 | Optional provider API, correctness baseline, fallback | Experimental/opt-in only |
| UOSC kernel | Phase 11 | Its own kernel/security promotion gates | Separate research track |
| Production release | Phase 12 | All gates for the declared release scope | Release is scoped, never “everything” |

### Global release quality bar

No phase can promise a defect-free result. For every release candidate, require
all of the following:

- Every declared target builds from a clean checkout using pinned toolchains
  and dependency locks; artifacts carry revision, provenance, SBOM, and
  signature verification.
- All required unit, API/contract, integration, security-negative,
  failure-injection, and platform-specific tests pass. No skipped required job
  is reported as a pass.
- No unresolved critical/high security finding; accepted lower-severity risk
  has a documented owner, mitigation, and expiry/review date.
- Every external API, license, owner permission, data flow, and support claim
  in the release is evidenced and version-pinned.
- Destructive or privileged actions have authorization, appropriate user
  confirmation, audit record, safe cancellation, and a tested recovery path.
- GUI/CLI/TUI parity, accessibility, localization behavior, privacy notices,
  offline behavior, and error messages pass documented acceptance tests.
- Upgrade, downgrade/rollback where supported, backup restore, uninstall, and
  interrupted-operation behavior are tested on clean disposable environments.
- Service-level performance and availability targets are set from measured
  baselines before rollout; no synthetic benchmark or README claim is used as
  a production SLO.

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
