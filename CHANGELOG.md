# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Security contact fallback - 2026-12-14
- `SECURITY.md`, `CODE_OF_CONDUCT.md`, `README.md` and `README_de.md` no longer name `security@open-bricks.org`, `lukas@open-bricks.org` and `support@lukasgeiger.com`, which do not accept mail. Reports go through the GitHub advisory form; if private reporting is not enabled, through a detail-free "Security contact request" issue (for conduct: "Conduct contact request"). There is no monitored mailbox. The 48-hour / 5-business-day times are best-effort targets, not a contractual guarantee. `tests/test_metadata.py` checks the links and the absence of the dead addresses (no new test function).

### Added
- Canonical root `NOTICE` attribution file declaring Lukas Geiger copyright, open201miles membership, open-bricks umbrella, MIT License, and third-party transparency pointer.
- Standardized 18-point Quick Navigation architecture (`Quick Navigation` / `Schnellnavigation`) with reciprocal dual HTML anchors (`#sec-01` .. `#sec-18`) across `README.md` and `README_de.md`.
- Section 6: Comprehensive 10-dimension 5-way Comparative Matrix vs. Alternatives (Cloud IAM, OAuth 2.0 / RFC 8693, SPIFFE/SPIRE, and ad-hoc tokens) across bilingual documentation.
- Section 18: Statutory Notice (§ 521 BGB Gefälligkeitsrecht) & Liability Disclaimer with 48h Security Response SLA and 5-day triage commitment across bilingual documentation.
- Level 1 SBOM Invariant Cross-Reference Matrix table in `THIRD_PARTY_LICENSES.md` correlating `INV-LOCAL-01` through `INV-SLA-10` with verified runtime gates and permissive SPDX licenses.
- Saturated PEP 621 keywords (20/20 topics) and `Notice` project URL in `pyproject.toml`.
- Pytest `--basetemp=.pytest_tmp` runner option in `pyproject.toml` to ensure robust execution across Windows environments.
- Comprehensive automated contract test suite in `tests/test_metadata.py` validating 18-point navigation parity, canonical NOTICE attribution, 20-topic keyword saturation, § 521 BGB notice, and comparative matrix integrity.

### Changed
- Refreshed bilingual Shields.io badges in `README.md` and `README_de.md`: added Attribution NOTICE badge and updated `Last Checked` / `Letzte Prüfung` to `2026-09-22`.
- Synchronized `llms.txt` with 18-point navigation, NOTICE pointer, and statutory notice.
- Updated `THIRD_PARTY_LICENSES.md` audit date to `2026-09-22` with unprivileged `RunAsInvoker` non-elevation certification and zero-copyleft guarantees.

## [0.2.4] - 2026-09-20

### Added
- Standardized PEP 621 `license-files = ["LICENSE", "THIRD_PARTY_LICENSES.md"]` in `pyproject.toml`.
- Standardized pytest runner options in `pyproject.toml` with `minversion = "7.0"` and explicit `norecursedirs = [".git", ".pytest_cache", "__pycache__", "build", "dist", ".venv"]`.
- Hardened multi-host and canonical lock protection in `.gitignore` (`LOCK.user.*`, `LOCK.until.*`, `LOCK.condition.*`, `.automation-lock`, `!package-lock.json`, `*conflicted copy*`, `* (Kopie)*`, `* (Copy)*`, `*-LAPTOP*`, `*-ASUS*`, `*-Mac Studio*`, `*-MacBook*`, `.hypothesis/`, `.turbo/`, `.nyc_output/`, `.mypy_cache/`, `.tox/`).
- Automated contract tests in `tests/test_metadata.py` verifying PEP 621 license-files, pytest options, gitignore lock defense, and CI timeout guardrails.

### Changed
- Tightened GitHub Actions CI test job execution timeout from 20 to 15 minutes in `.github/workflows/ci.yml`.
- Re-audited Level 1 SBOM in `THIRD_PARTY_LICENSES.md` for version 0.2.4 (Stand 2026-09-20, zero-copyleft, unprivileged `RunAsInvoker` non-elevation certification).
- Refreshed bilingual Shields.io badges and last-checked timestamps in `README.md`, `README_de.md`, and `llms.txt` to `2026-09-20`.
- Harmonized package version to `0.2.4` across `pyproject.toml`, `src/miles201_delegation_authority/__init__.py`, `module manifest`, and documentation.

## [0.2.3] - 2026-09-12

### Added
- Standardized 16-point Quick Navigation jump table (`Quick Navigation` / `Schnellnavigation`) with 100% mutual anchor parity across bilingual documentation (`README.md` & `README_de.md`).
- Dedicated Target Personas & Discoverability section (`#target-personas--discoverability` / `#zielgruppen--auffindbarkeit`) detailing 4 target profiles: Autonomous Agent Systems Engineers, Zero-Trust AI Architects, Sovereign Infrastructure Developers, and Pipeline Governance Engineers.
- Comprehensive Third-Party License Inventory & Transparency audit (`THIRD_PARTY_LICENSES.md` and `#third-party-licenses--transparency` / `#drittanbieter-lizenzen--transparenz`) verifying 100% permissive dependencies (Apache-2.0, BSD-3-Clause, MIT, PSF-2.0), zero copyleft, zero network egress, and alignment with the 10 Governance & Runtime Invariants.
- Tabular 5-way competitive matrix across 10 security and governance dimensions in `discoverability log`.
- Bilingual High-Intent Keyword Matrix (EN/DE) for sovereign cryptographic delegation and agentic governance in `discoverability log`.
- Extended PEP 621 `[project.urls]` in `pyproject.toml`: `Third-Party Licenses`, `LLM Ready`, and `Bug Tracker`.
- Enhanced Shields.io badges: Version 0.2.3, Pytest passing (full suite), Third-Party Licenses Audited, Discoverability Log Active, and Last Checked (`2026-09-12`).
- Expanded automated contract test suite in `tests/test_metadata.py` validating 16-point quick navigation parity, personas sections, third-party licenses inventory, PEP 621 URLs, and Pfad B marketing ledger.

### Changed
- Refreshed `llms.txt` index with verified test suite metrics, direct links to `THIRD_PARTY_LICENSES.md`, target personas, and check date `2026-09-12`.
- Synchronized package version to `0.2.3` across `pyproject.toml`, `src/miles201_delegation_authority/__init__.py`, `module manifest`, and bilingual READMEs.

## [0.2.2] - 2026-09-11

### Changed
- Standardized pytest runner flags in `pyproject.toml` (`addopts = "-ra -v"`).
- Standardized GitHub Actions CI test step (`.github/workflows/ci.yml`) to `python -m pytest -ra -v`.
- Hardened repository `.gitignore` against multi-host sync conflict files (`*-host-beta.*`, *-host-alpha.*, *-WORKSTATION.*, * (kopie)*, * (copy)*), multi-agent locks (`LOCK`, `LOCK.permissions.json`, `uv.lock`), and coverage caches (`.coverage.*`).
- Added PEP 621 project URL for `Discoverability Log` in `pyproject.toml`.
- Synchronized documentation badges, last-checked timestamp (`2026-09-11`), and test-suite metrics across `README.md`, `README_de.md`, and `llms.txt`.
- Expanded automated contract test suite in `tests/test_metadata.py` with contract tests validating pytest runner flags, CI workflow flags, PEP 621 marketing URL, and multi-host gitignore patterns.

## [0.2.1] - 2026-09-09

### Added
- Standardized 14-point Quick Navigation jump table (`Quick Navigation` / `Schnellnavigation`) with identical anchors across bilingual documentation (`README.md` & `README_de.md`).
- 10-point Governance & Runtime Invariants matrix in English and German covering 100% local-first, zero-egress, non-elevation, custody separation, role disjointness, exact receipt binding, authenticated metadata, bounded CLI inputs, safe defaults, and cross-platform parity.
- Sibling Tools & Ecosystem Matrix expanded to 19 repositories across `open201miles`, `dev-bricks`, `doc-bricks`, `assistassets-ai`, and `open-bricks`.
- Shields.io badges expanded: Security SLA (`48h response | 5d triage`), Code Style (`ruff`), and Last Checked (`2026-09-09`).
- Bilingual `SECURITY.md` hardened with umbrella security contact (`security@open-bricks.org`) and explicit 5-business-day triage commitment (`5-Werktage-Triage-Zusage`).
- CI workflow (`.github/workflows/ci.yml`) bytecode compilation step expanded to `python -m compileall -q src tests`.
- Repository `.gitignore` hardened with multi-host conflict patterns (`*-conflict-*`, `*.sync-temp-*`), multi-agent locks (`LOCK.*`), test/packaging caches (`.wheel-smoke/`, `wheelhouse/`), and temp/editor patterns.
- Machine-readable context (`llms.txt`) refreshed to 2026-09-09 with links to 10 governance invariants and local `discoverability log`.
- Local discoverability, marketing, and invariant audit ledger created in `discoverability log`.
- Contract test suite (`tests/test_metadata.py`) expanded with new contract tests covering 14-point quick nav parity, 10 governance invariants, 5-day security triage, local marketing ledger, and CI bytecode compilation.

### Changed
- GitHub Actions CI workflow (`.github/workflows/ci.yml`) hardened with concurrency control and automatic cancellation of superseded runs (`cancel-in-progress: true`).
- Standardized PEP 621 `[project.urls]` in `pyproject.toml` with Parent Organization (`open201miles`) reference alongside Umbrella (`open-bricks`).
- Bilingual `SECURITY.md` enriched with structured Supported Versions Matrix (`0.2.x`), explicit 48-hour response SLA commitment, and official security contact channels.
- Repository hygiene rules in `.gitignore` enhanced with sync-conflict patterns (`*.sync-conflict-*`, `*.conflict`, `*-CONFLIT-*`), lockfile patterns (`LOCK*.txt`), and test/coverage caches.

## [0.2.0] - 2026-08-23

### Added
- Interactive cryptographic grant issuance lifecycle sequence diagram (`sequenceDiagram`) across bilingual documentation (`README.md` & `README_de.md`).
- Structured Quick Navigation jump table and comprehensive Security Invariants & Contract Guarantees matrix in English and German.
- Expanded PEP 621 metadata with Standard Classifiers (`Development Status :: 4 - Beta`, `Python 3.11-3.13`, `OS Independent`, `Security Cryptography`), keywords, and full `[project.urls]` in `pyproject.toml`.
- Bilingual `SECURITY.md` hardening with explicit Local-First, Zero-Egress, Non-Elevation, and Custody Invariants, along with direct security contact endpoints and GitHub Advisories reporting link.
- Automated Discoverability, Bilingual Parity, PEP 621, Security Invariants, and CI Matrix contract testsuite in `tests/test_metadata.py` expanding test coverage to 47 verified contract tests.

## [0.2.0] - 2026-08-21

### Security
- Bound verified governance authority to the exact issuance request projection, including request and locator hashes, purpose, capture policy, and resolver binding.
- Enforced activation/capture role separation across every activation fingerprint in the trust store.
- Rejected path-shaped key IDs and handles before custody calls and required descriptor-handle equality.
- Included `signature_algorithm` in the signed issuance-receipt body.
- Replaced the CLI's stat-then-unbounded-read path with a single bounded regular-file read, JSON depth preflight, controlled recursion failure, and atomic link-safe output.

### Changed
- `AuthorityResolver.verify` now receives `request_binding`; `VerifiedAuthority` must return the same projection. This is an intentional security-breaking API change.
- Clarified that custody backends and single-use consumption ledgers are external requirements, not implemented guarantees.
- Removed private user-model names from public-facing documentation and aligned English/German contracts.
- Updated module metadata and release-readiness files for version 0.2.0 while retaining private visibility and experimental status.

## [0.1.0] - 2026-08-16

### Added
- Automated metadata, manifest, schema, and version integrity test suite in `tests/test_metadata.py` (5/5 tests passing, total suite now 28/28 tests).
- Dedicated `ARCHITECTURE.md` specifying four-tier delegation and key custody separation.
- Comprehensive `SECURITY.md` defining cryptographic boundaries, non-exposure invariants, and disclosure guidelines.
- Bilingual Shields.io badges for Version (0.1.0), Pytest (28/28 Passing), LLM-Ready (`llms.txt`), `open201miles` Ecosystem, and `open-bricks` Umbrella.
- Ecosystem & sibling tools cross-linking matrix in `README.md` and `README_de.md`.

## [0.1.0] - 2026-08-14

### Added
- Initial V4-08 fail-closed issuance contracts for scoped 201miles delegation grants.
- `KeyCustody` and `AuthorityResolver` abstractions for separated cryptographic signing roles.
- Deterministic capture grant issuance planning (`issue-plan` CLI command).
- JSON schemas for `capture-grant-issuance-request.v1`, `delegation-authority-trust.v1`, and `provider-consumer-activation.v1`.
- `llms.txt` discovery index for AI agents and LLM ingestion.
- Test suite with 23 unit and integration tests (100% passing).

### Changed
- Configured `pythonpath = ["src"]` in `pyproject.toml` for seamless standalone `pytest` execution.
- Added bilingual documentation, ecosystem badges, and system architecture diagrams.
