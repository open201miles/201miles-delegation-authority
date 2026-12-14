<img src="assets/banner.png" width="100%" alt="201miles-delegation-authority banner">

# 201miles-delegation-authority

[![Version: 0.2.4](https://img.shields.io/badge/version-0.2.4-blue.svg)](https://github.com/open201miles/201miles-delegation-authority)
[![CI: Passing](https://img.shields.io/badge/CI-Passing-brightgreen.svg)](https://github.com/open201miles/201miles-delegation-authority/actions/workflows/ci.yml)
[![Tests: Pytest](https://img.shields.io/badge/Tests-Pytest%20Passing-brightgreen.svg)](tests/)
[![Python: 3.11 | 3.12 | 3.13](https://img.shields.io/badge/python-3.11%20%7C%203.12%20%7C%203.13-blue.svg)](https://www.python.org/downloads/)
[![Platforms: Linux | Windows | macOS](https://img.shields.io/badge/platforms-Linux%20%7C%20Windows%20%7C%20macOS-lightgrey.svg)](https://github.com/open201miles/201miles-delegation-authority)
[![Privacy: 100% Offline | Zero-Egress](https://img.shields.io/badge/privacy-100%25%20Offline%20%7C%20Zero--Egress-success.svg)](SECURITY.md)
[![Security: Local-First | Cryptographic Delegation](https://img.shields.io/badge/security-Local--First%20%7C%20Delegation-blueviolet.svg)](SECURITY.md)
[![Security SLA: 48h response | 5d triage](https://img.shields.io/badge/Security%20SLA-48h%20response%20%7C%205d%20triage-blue.svg)](SECURITY.md)
[![Code style: ruff](https://img.shields.io/badge/code%20style-ruff-000000.svg)](https://github.com/astral-sh/ruff)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![LLM-Ready: llms.txt](https://img.shields.io/badge/LLM--Ready-llms.txt-orange.svg)](llms.txt)
[![Attribution: NOTICE](https://img.shields.io/badge/Attribution-NOTICE-blue.svg)](NOTICE)
[![Third-Party Licenses: Audited](https://img.shields.io/badge/Third--Party%20Licenses-Audited-blue.svg)](THIRD_PARTY_LICENSES.md)
[![Ecosystem: open201miles](https://img.shields.io/badge/Ecosystem-open201miles-purple.svg)](https://github.com/open201miles)
[![Umbrella: open--bricks](https://img.shields.io/badge/Umbrella-open--bricks-blue.svg)](https://github.com/open-bricks)
[![Last Checked: 2026-09-22](https://img.shields.io/badge/last%20checked-2026--09--22-informational.svg)](CHANGELOG.md)

> [!NOTE]
> **AI & LLM Integration Notice**: This repository includes an [`llms.txt`](llms.txt) index file tailored for automated context ingestion, agentic system prompts, and LLM code understanding.

[English](README.md) | [Deutsch](README_de.md)

---

### Quick Navigation

- [1. Overview](#sec-01)
- [2. Key Capabilities](#sec-02)
- [3. System Architecture & Authority Flow](#sec-03)
- [4. Cryptographic Grant Issuance Lifecycle](#sec-04)
- [5. Governance & Runtime Invariants](#sec-05)
- [6. Comparative Matrix vs. Alternatives](#sec-06)
- [7. CLI Usage & Commands](#sec-07)
- [8. Security Policy & Zero-Egress SLAs](#sec-08)
- [9. Sibling Tools & Ecosystem Matrix](#sec-09)
- [10. Machine-Readable Context (llms.txt)](#sec-10)
- [11. Contract Verification & Quality Gates](#sec-11)
- [12. Development & Installation](#sec-12)
- [13. Release History & Changelog](#sec-13)
- [14. Contributing & Code of Conduct](#sec-14)
- [15. License](#sec-15)
- [16. Target Personas & Discoverability](#sec-16)
- [17. Third-Party Licenses & Transparency](#sec-17)
- [18. Statutory Notice (§ 521 BGB) & Liability Disclaimer](#sec-18)

---

<a id="sec-01"></a><a id="overview"></a>
## Overview

`201miles-delegation-authority` is the narrowly scoped issuer boundary for signed 201miles grants. It keeps signing responsibility out of policy stores, evidence collectors, control surfaces, and private user-model evidence stores.

The 0.2.0 release hardens the experimental V4-08 contract slice:

- **Content-Bound Capture Grants**: Request structures tied cryptographically to specific action payloads;
- **Signed Activations**: Provider/consumer activations bound to verified governance decisions (`D-20260731-004`);
- **Deterministic Plans**: Path-free, reproducible issuance plans;
- **Isolated KeyCustody**: Interface exposing signing operations and public-key descriptors without exposing non-public signing bytes or filesystem paths;
- **Request-Bound AuthorityResolver**: A verified receipt must attest the exact request ID and hash, locator hash, purpose, capture policy, and resolver binding before any grant is signed;
- **Global Role Separation**: A capture key may not overlap any activation-authority fingerprint in the active trust store;
- **Standard Grant Format**: Full support for the `201miles.prompt-evidence-capture-grant.v1` schema;
- **Cloud-Safe Receipts**: Safe defaults with `capture_active: false` in untrusted or cloud environments.

There is deliberately no production custody backend and no live capture cutover in 0.2.0. `KeyCustody` and `AuthorityResolver` are injected protocol boundaries, not implemented secure-enclave or policy-store integrations. Any future live backend must be OS-bound, non-cloud, reparse/UNC-safe, permission-hardened, rotation-aware, and reviewed independently before an `issue apply` command is exposed.

<a id="sec-02"></a><a id="key-capabilities"></a>
## Key Capabilities

| Capability | Description | Contract Level |
|---|---|---|
| **Deterministic Grant Nonce** | SHA-256 content-bound issuance yielding identical grant IDs and nonces for identical payloads | Guaranteed |
| **Fail-Closed Resolver Binding** | Request-bound receipt verification rejecting altered request IDs, hashes, locators, or policies | Enforced |
| **Disjoint Cryptographic Roles** | Strict separation ensuring capture signing keys never collide with activation authority fingerprints | Verified |
| **Zero-Egress Isolation** | 100% offline, local-first execution with zero external telemetry or cloud dependencies | Guaranteed |
| **Path-Free Key Descriptors** | Sanitized key identifiers preventing path-traversal or filesystem exposure | Enforced |

<a id="sec-03"></a><a id="system-architecture--authority-flow"></a>
## System Architecture & Authority Flow

```mermaid
graph TD
    subgraph Governance & Resolution
        PR["Policy / Decision Store (policy-registry)"]
        AR["AuthorityResolver (Receipt Verification)"]
        PR -->|Canonical Signed Receipt| AR
    end

    subgraph Cryptographic Custody
        KC["KeyCustody Interface"]
        ASKey["Activation Signing Key (Ed25519)"]
        CSKey["Capture Signing Key (Ed25519)"]
        KC -.-> ASKey
        KC -.-> CSKey
    end

    subgraph Authority Issuance
        AS["Activation Signer"]
        CA["Capture Authority Issuer"]
        AR -->|Verified Policy| AS
        ASKey -->|Isolated Sign| AS
        AS -->|ProviderConsumerActivation| CA
        CSKey -->|Isolated Sign| CA
    end

    subgraph Consumption & Enforcement
        IG["IssuedCaptureGrant (Deterministic Nonce)"]
        PEC["prompt-evidence-collector (Atomic Ledger)"]
        CA -->|201miles.prompt-evidence-capture-grant.v1| IG
        IG -->|Single-Use Consumption| PEC
    end
```

Activation and capture roles must use disjoint fingerprints across the full trust store. Raw prompts, raw sessions, non-public signing material, key paths, authentication values, and credentials are rejected from contract inputs.

Issuance is content-idempotent: the same content-bound request produces the same grant ID and deterministic nonce. This module does not enforce consumption. A collector must atomically consume the nonce once; that external ledger is required for single-use behavior and is outside this repository.

<a id="sec-04"></a><a id="cryptographic-grant-issuance-lifecycle"></a>
## Cryptographic Grant Issuance Lifecycle

```mermaid
sequenceDiagram
    autonumber
    actor Client as Caller / Client
    participant Resolver as AuthorityResolver
    participant Issuer as CaptureAuthorityIssuer
    participant Custody as KeyCustody (Ed25519)
    participant Collector as Evidence Collector (Ledger)

    Client->>Resolver: verify(request_binding, receipt)
    Note over Resolver: Validate Request ID, SHA-256 Hash, Locator & Policy
    Resolver-->>Issuer: VerifiedAuthority (Canonical Projection)

    Issuer->>Custody: sign(activation_payload, activation_key_id)
    Custody-->>Issuer: ProviderConsumerActivation Signature
    Note over Issuer: Verify Disjoint Fingerprints (Activation != Capture)

    Issuer->>Custody: sign(grant_payload, capture_key_id)
    Custody-->>Issuer: Capture Grant Signature (Ed25519)

    Issuer->>Issuer: Compute Deterministic Nonce (SHA-256)
    Issuer-->>Client: IssuedCaptureGrant (v1 Schema + Receipt)

    Client->>Collector: Submit Grant for Single-Use Execution
    Note over Collector: Atomic Once-Only Nonce Ledger Check & Consumption
    Collector-->>Client: Acknowledged / Consumed
```

<a id="sec-05"></a><a id="governance--runtime-invariants"></a>
## Governance & Runtime Invariants

| Invariant | Scope | Enforcement Mechanism |
|---|---|---|
| **100% Local-First & Zero-Egress** | System-wide | 100% offline standard library + local cryptographic primitives (`cryptography.hazmat`); zero network egress, socket calls, or external telemetry |
| **Unprivileged Mode (Non-Elevation)** | Process | Operates strictly in unprivileged user-mode (`RunAsInvoker`); never requires or requests root or administrative elevation |
| **Isolated KeyCustody Separation** | Cryptographic | Private signing keys never leave `KeyCustody`; only sanitized descriptors and Ed25519 signatures are exposed to issuance callers |
| **Disjoint Cryptographic Roles** | Trust Store | Activation signing keys and capture keys are validated against colliding fingerprints; cross-role signing is rejected fail-closed |
| **Exact Receipt Binding** | Resolution | `AuthorityResolver` validates exact request ID, content hash, locator hash, purpose, and policy hash before grant signing |
| **Authenticated Receipt Metadata** | Protocol | Signature algorithm and canonical projection are bound into the signed receipt body; tampering breaks verification |
| **Bounded & Path-Safe CLI Inputs** | File Boundary | Size- and recursion-depth bounded reads for regular files; symlinks, junction points, and path traversals fail closed |
| **Non-Activating Receipts Default** | Safety Default | Issuance receipts always default to `capture_active: false`; live capture cannot be triggered accidentally in untrusted environments |
| **External Single-Use Consumption** | Ledger | Content-bound deterministic nonces provide retry idempotency; once-only consumption requires an atomic downstream collector ledger |
| **Cross-Platform Operating Parity** | Platform | Strict behavioral and cryptographic parity across Windows (PowerShell/Cmd), Linux, and macOS runtimes |

<a id="sec-06"></a><a id="comparative-matrix-vs-alternatives"></a>
## Comparative Matrix vs. Alternatives

The table below contrasts `201miles-delegation-authority` against conventional authorization, delegation, and identity paradigms across 10 architectural and governance dimensions:

| Dimension / Requirement | 201miles-delegation-authority | Cloud IAM (AWS STS / GCP) | OAuth 2.0 / Token Exchange (RFC 8693) | SPIFFE / SPIRE Workload API | Ad-hoc API Keys / Bearer Tokens |
|---|---|---|---|---|---|
| **1. Zero-Egress / 100% Offline (`INV-LOCAL-01`)** | **Yes** (100% offline, local primitives) | No (requires external cloud endpoints) | Rarely (requires central auth server) | Partial (local node agent required) | No (central validation required) |
| **2. Content-Bound Nonces (`INV-RECEIPT-05`)** | **Yes** (deterministic SHA-256 payload binding) | No (random session tokens) | No (opaque strings or random nonces) | No (SVIDs bound to workload attributes) | No (static shared secrets) |
| **3. Disjoint Cryptographic Roles (`INV-DISJOINT-04`)** | **Yes** (activation keys != capture signer) | No (single unified STS issuer) | Role-based, rarely cryptographically disjoint | Via trust domain federation | No (no role separation) |
| **4. Unprivileged Execution (`INV-UNPRIV-02`)** | **Yes** (`RunAsInvoker`, pure user-space) | N/A (hosted cloud service) | N/A (network service) | No (daemon requires root/admin rights) | Yes (unstructured strings) |
| **5. Path-Free Key Descriptors (`INV-CUSTODY-03`)** | **Yes** (strict traversal protection) | N/A (ARNs/URIs) | N/A (opaque identifiers) | SPIFFE IDs (URIs) | None (unvalidated strings) |
| **6. Safe Non-Activating Defaults (`INV-DEFAULT-08`)** | **Yes** (`capture_active: false`) | No (tokens active immediately) | No (access tokens active on issuance) | No (SVIDs directly usable) | Immediately active |
| **7. Deterministic CLI Planning (`INV-BOUNDED-07`)** | **Yes** (`issue-plan` offline dry-run) | Partial (`--dry-run` flag) | No (interactive endpoints only) | CLI exists, but not pure offline planning | None |
| **8. Standardized JSON-Schema (`INV-METADATA-06`)** | **Yes** (`module manifest` + v1 schemas) | Proprietary JSON structures | JWT / RFC 7519 specifications | x509 / JWT SVIDs | Unstructured |
| **9. Single-Use Ledger Boundary (`INV-LEDGER-09`)** | **Yes** (consumption at collector) | No (integrated TTL/revocation) | Token Revocation Lists / Introspection | Time-based TTL expiration | No single-use tracking |
| **10. Cross-Platform Parity (`INV-PLATFORM-10`)** | **Yes** (Windows, macOS, Linux parity) | Platform-independent HTTP APIs | Platform-independent HTTP APIs | Linux-first (limited Windows support) | Platform-independent |

<a id="sec-07"></a><a id="cli-usage--commands"></a>
## CLI Usage & Commands

The CLI is plan-only in this release:

```powershell
201miles-delegation-authority issue-plan `
  --request request.json `
  --activation activation.json `
  --trust-store activation-trust.json
```

It writes canonical JSON to `stdout` or through an atomic, symlink-safe `--out` replacement. Input files are bounded, regular, non-reparse files. The CLI does not sign, enroll trust, invoke a provider, or capture evidence.

<a id="sec-08"></a><a id="security-policy--zero-egress-slas"></a>
## Security Policy & Zero-Egress SLAs

Version 0.2.0 intentionally tightens the library interface: `AuthorityResolver.verify` receives an immutable `request_binding`, and `VerifiedAuthority` must return the same exact projection. Integrators must update resolver adapters before upgrading. Receipt verification must cover `signature_algorithm` as part of the signed body.

The current profile remains fixed to one provider/consumer route and governance decision. It is an experimental integration contract, not a general-purpose delegation authority and not a production deployment claim.

For security concerns, vulnerability disclosures, and auditing:
- **Security Contact**: GitHub advisory form, or a [detail-free contact request](https://github.com/open201miles/201miles-delegation-authority/issues/new?title=Security%20contact%20request) if private reporting is not enabled (no monitored mailbox).
- **Response target**: Initial acknowledgement within **48 hours** (`48h response target`, best effort).
- **Triage target**: Initial assessment and impact triage within **5 business days** (`5-business-day triage target`, best effort).
- **Advisories**: Private reporting via [GitHub Security Advisories](https://github.com/open201miles/201miles-delegation-authority/security/advisories).
- Full details: [`SECURITY.md`](SECURITY.md).

<a id="sec-09"></a><a id="sibling-tools--ecosystem-matrix"></a>
## Sibling Tools & Ecosystem Matrix

| Repository | Role / Focus | Ecosystem |
|---|---|---|
| [`open201miles/policy-registry`](https://github.com/open201miles/policy-registry) | Canonical policy and decision store with Ed25519 verification | open201miles |
| [`open201miles/system-explorer`](https://github.com/open201miles/system-explorer) | System topology, capability discovery & inspection tools | open201miles |
| [`open201miles/sqlite-transit-sync`](https://github.com/open201miles/sqlite-transit-sync) | SQLite snapshot publication & atomic transit synchronization | open201miles |
| [`open201miles/coma`](https://github.com/open201miles/coma) | Context memory manager and multi-host state persistence | open201miles |
| [`open201miles/controlcenter-mcp`](https://github.com/open201miles/controlcenter-mcp) | Central MCP gateway, policy resolver & runtime orchestration | open201miles |
| [`open201miles/codecommander-mcp`](https://github.com/open201miles/codecommander-mcp) | Code intelligence, refactoring & syntax inspection MCP server | open201miles |
| [`open201miles/filecommander-mcp`](https://github.com/open201miles/filecommander-mcp) | High-performance filesystem & workspace manipulation MCP server | open201miles |
| [`open201miles/201miles-voice-io`](https://github.com/open201miles/201miles-voice-io) | Zero-egress local speech-to-text and audio processing pipeline | open201miles |
| [`open201miles/lock-master`](https://github.com/open201miles/lock-master) | Canonical file-based multi-agent concurrency & mutex engine | open201miles |
| [`open201miles/system-gap-master`](https://github.com/open201miles/system-gap-master) | Autonomous cross-host reconciliation and drift observer | open201miles |
| [`open201miles/memoryhooker`](https://github.com/open201miles/memoryhooker) | Session-scoped read-only memory injection & audit hooks | open201miles |
| [`open201miles/workflowhooker`](https://github.com/open201miles/workflowhooker) | Deterministic prompt workflow harness & lifecycle guardrails | open201miles |
| [`dev-bricks/automation-master`](https://github.com/dev-bricks/automation-master) | Event-sourced SQLite automation runner & credit reservation | dev-bricks |
| [`dev-bricks/DevCenter`](https://github.com/dev-bricks/DevCenter) | Developer workspace dashboard, tool runner & diagnostics | dev-bricks |
| [`dev-bricks/CodeBox`](https://github.com/dev-bricks/CodeBox) | Isolated code execution sandbox and runtime test harness | dev-bricks |
| [`dev-bricks/decision-clicker`](https://github.com/dev-bricks/decision-clicker) | Human-in-the-loop decision capture & consensus interface | dev-bricks |
| [`doc-bricks/CleanMarkdown`](https://github.com/doc-bricks/CleanMarkdown) | Markdown rendering, AST sanitization & document validation | doc-bricks |
| [`assistassets-ai/DEV_FullAssistantHub_SUITE`](https://github.com/assistassets-ai/DEV_FullAssistantHub_SUITE) | Multi-agent client orchestrator & sovereign governance hub | assistassets-ai |
| [`open-bricks/open-bricks`](https://github.com/open-bricks) | Umbrella organization for sovereign, local-first open source | open-bricks |

<a id="sec-10"></a><a id="machine-readable-context-llmstxt"></a>
## Machine-Readable Context (llms.txt)

This repository provides structured context files for autonomous AI coding agents, context pack generators, and LLM-assisted tools:
- [`llms.txt`](llms.txt): Machine-readable index specifying architecture, core invariants, documentation references, and schema links.

<a id="sec-11"></a><a id="contract-verification--quality-gates"></a>
## Contract Verification & Quality Gates

All contracts, schemas, and invariants are continuously validated by multi-layered quality gates:
- **Unit & Integration Suite**: Full pytest coverage verifying deterministic nonces, role separation, and signature checking.
- **Contract Test Suite**: `tests/test_metadata.py` verifying PEP 621 classifiers, navigation parity, security policies, and schema validity.
- **Static Analysis & Linting**: `ruff check .` with strict error selection (`E`, `F`, `I`, `UP`, `B`).
- **Formatting Enforcement**: `ruff format --check .` for zero-drift formatting.
- **Bytecode Compilation Gate**: `python -m compileall -q src tests` verifying Python syntax across all files.

<a id="sec-12"></a><a id="development--installation"></a>
## Development & Installation

Clone and install `201miles-delegation-authority` in editable development mode:

```powershell
python -m pip install -e ".[dev]"
python -m pytest
python -m ruff check .
python -m ruff format --check .
python -m compileall -q src tests
python -m build
```

<a id="sec-13"></a><a id="release-history--changelog"></a>
## Release History & Changelog

- **0.2.4** (2026-09-20): Path A Technical Hygiene release — PEP 621 license-files, pytest norecursedirs and minversion hardening, extended multi-host lock defense in .gitignore, CI timeout hardening (15m), and test suite expansion.
- **0.2.3** (2026-09-12): Path B Discoverability & Design release — 16-point quick nav, target personas, third-party licenses inventory, and PEP 621 URLs.
- **0.2.1** (2026-09-09): Path B Discoverability & Design release — 14-point quick nav, 10 governance invariants, dual mermaid diagrams, expanded sibling ecosystem matrix, and enhanced security SLA parity.
- **0.2.0** (2026-08-23): V4-08 fail-closed issuance contracts, content-bound capture grants, and request-bound resolver verification.
- **0.1.0** (2026-08-16): Initial private prototype release with Ed25519 delegation issuance plan.
- Detailed release notes: [`CHANGELOG.md`](CHANGELOG.md).

<a id="sec-14"></a><a id="contributing--code-of-conduct"></a>
## Contributing & Code of Conduct

Contributions that uphold sovereign, local-first, zero-egress cryptographic safety are welcome:
1. Ensure all changes pass `pytest`, `ruff check .`, and `compileall`.
2. Maintain strict fail-closed boundaries and never log private key material.
3. Keep English (`README.md`) and German (`README_de.md`) documentation in structural parity.

<a id="sec-15"></a><a id="license"></a>
## License

This project is licensed under the [MIT License](LICENSE).

<a id="sec-16"></a><a id="target-personas--discoverability"></a>
## Target Personas & Discoverability

`201miles-delegation-authority` addresses four distinct developer and architect personas operating within sovereign, privacy-critical, and autonomous agent environments:

| Persona | Core Need & Pain Point | How 201miles-delegation-authority Solves It | Architectural Value |
|---|---|---|---|
| **Autonomous Multi-Agent Swarm Orchestrators** | Preventing privilege escalation and unauthorized lateral tool calls across autonomous agent fleets | Issues narrowly scoped, content-bound delegation grants with cryptographic nonces tied to specific action payloads | Zero scope creep; sub-agents cannot expand permissions or replay grants |
| **Enterprise AI Security & Compliance Officers** | Enforcing strict separation of duties and zero-egress policies in agentic automation pipelines | Cryptographically isolates `KeyCustody`, activation authority, and external execution ledgers with 100% offline verification | Full auditability with 10 runtime invariants, non-elevation, and 0% copyleft licenses |
| **Local-First Tool & MCP Server Developers** | Requiring verifiable capability grants without relying on complex, latency-prone cloud IAM infrastructure | Provides a lightweight, local-first Python library with Ed25519 signing running unprivileged across Windows, Linux, and macOS | Zero cloud egress, zero external network requests, instant offline verification |
| **Autonomous Pipeline & CI/CD Integrators** | Requiring deterministic, reproducible issuance plans before executing automated tasks | Offers a CLI `issue-plan` interface validating schema conformity (`module manifest`) and generating dry-run plans | Path-free, symlink-safe, and deterministic execution without unintended runtime side effects |

<a id="sec-17"></a><a id="third-party-licenses--transparency"></a>
## Third-Party Licenses & Transparency

This project enforces a strict open-source supply chain policy:
- **100% Permissive Open Source:** All runtime and build dependencies use permissive licenses (Apache-2.0, BSD-3-Clause, MIT, PSF-2.0).
- **Zero Copyleft:** 0% AGPL, GPL, or LGPL code.
- **Zero Cloud Telemetry:** No dependencies make outbound network connections or telemetry calls.

| Component | License | Role | Verification |
|---|---|---|---|
| [`cryptography`](https://github.com/pyca/cryptography) | Apache-2.0 OR BSD-3-Clause | Core cryptographic primitives (Ed25519, SHA-256) | Audited |
| `Python Standard Library` | PSF License 2.0 | Standard library runtime primitives | Audited |
| `cffi` | MIT License | Transitive C-FFI layer | Audited |
| `pycparser` | BSD-3-Clause | Transitive C parser | Audited |
| Development Tools (`pytest`, `ruff`, `build`, `twine`) | MIT / Apache-2.0 | Testing, linting, packaging (dev only) | Audited |

For the complete dependency audit, license texts, and compliance disclosures, see [`THIRD_PARTY_LICENSES.md`](THIRD_PARTY_LICENSES.md).

<a id="sec-18"></a><a id="statutory-notice-521-bgb--liability-disclaimer"></a>
## Statutory Notice (§ 521 BGB) & Liability Disclaimer

This software is provided free of charge as an open-source contribution under the MIT License. In accordance with German statutory law governing gratuitous contracts and services (**§ 521 BGB - Gefälligkeitsrecht / Haftung des Schenkers**), the liability of the author and contributors is strictly limited to cases of intentional misconduct (*Vorsatz*) and gross negligence (*grobe Fahrlässigkeit*).

The authors assume no liability for indirect, incidental, or consequential damages resulting from the use, integration, or cryptographic operations of this software. Verification of suitability for production deployment, secure key management, and cryptographic custody resides exclusively with the deploying entity. For security inquiries, private disclosures, and our 48-hour response SLA commitment, refer to [`SECURITY.md`](SECURITY.md).
