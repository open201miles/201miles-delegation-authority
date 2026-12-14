<img src="assets/banner.png" width="100%" alt="201miles-delegation-authority banner">

# 201miles-delegation-authority

[![Version: 0.2.4](https://img.shields.io/badge/version-0.2.4-blue.svg)](https://github.com/open201miles/201miles-delegation-authority)
[![CI: Passing](https://img.shields.io/badge/CI-Passing-brightgreen.svg)](https://github.com/open201miles/201miles-delegation-authority/actions/workflows/ci.yml)
[![Tests: Pytest](https://img.shields.io/badge/Tests-Pytest%20Passing-brightgreen.svg)](tests/)
[![Python: 3.11 | 3.12 | 3.13](https://img.shields.io/badge/python-3.11%20%7C%203.12%20%7C%203.13-blue.svg)](https://www.python.org/downloads/)
[![Plattformen: Linux | Windows | macOS](https://img.shields.io/badge/plattformen-Linux%20%7C%20Windows%20%7C%20macOS-lightgrey.svg)](https://github.com/open201miles/201miles-delegation-authority)
[![Datenschutz: 100% Offline | Zero-Egress](https://img.shields.io/badge/datenschutz-100%25%20Offline%20%7C%20Zero--Egress-success.svg)](SECURITY.md)
[![Sicherheit: Local-First | Cryptographic Delegation](https://img.shields.io/badge/sicherheit-Local--First%20%7C%20Delegation-blueviolet.svg)](SECURITY.md)
[![Sicherheits-SLA: 48h Reaktion | 5d Triage](https://img.shields.io/badge/Sicherheits--SLA-48h%20Reaktion%20%7C%205d%20Triage-blue.svg)](SECURITY.md)
[![Code-Stil: ruff](https://img.shields.io/badge/code%20style-ruff-000000.svg)](https://github.com/astral-sh/ruff)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![LLM-Ready: llms.txt](https://img.shields.io/badge/LLM--Ready-llms.txt-orange.svg)](llms.txt)
[![Attribution: NOTICE](https://img.shields.io/badge/Attribution-NOTICE-blue.svg)](NOTICE)
[![Drittanbieter-Lizenzen: Geprueft](https://img.shields.io/badge/Drittanbieter--Lizenzen-Gepr%C3%BCft-blue.svg)](THIRD_PARTY_LICENSES.md)
[![Ecosystem: open201miles](https://img.shields.io/badge/Ecosystem-open201miles-purple.svg)](https://github.com/open201miles)
[![Umbrella: open--bricks](https://img.shields.io/badge/Umbrella-open--bricks-blue.svg)](https://github.com/open-bricks)
[![Letzte Pruefung: 2026-09-22](https://img.shields.io/badge/letzte%20pr%C3%BCfung-2026--09--22-informational.svg)](CHANGELOG.md)

> [!NOTE]
> **KI- & LLM-Integrationshinweis**: Dieses Repository enthält eine [`llms.txt`](llms.txt)-Indexdatei für automatisierte Kontextaufnahme, System-Prompts und LLM-Codeverständnis.

[Deutsch](README_de.md) | [English](README.md)

---

### Schnellnavigation

- [1. Übersicht](#sec-01)
- [2. Kernfähigkeiten](#sec-02)
- [3. Systemarchitektur & Delegationsfluss](#sec-03)
- [4. Kryptographischer Grant-Ausstellungslebenszyklus](#sec-04)
- [5. Governance- & Laufzeit-Invarianten](#sec-05)
- [6. Vergleichsmatrix gegenüber Alternativen](#sec-06)
- [7. CLI-Nutzung & Befehle](#sec-07)
- [8. Sicherheitsrichtlinie & Zero-Egress-SLAs](#sec-08)
- [9. Geschwisterwerkzeuge & Ökosystem-Matrix](#sec-09)
- [10. Maschinenlesbarer Kontext (llms.txt)](#sec-10)
- [11. Vertragsverifikation & Qualitäts-Gates](#sec-11)
- [12. Entwicklung & Installation](#sec-12)
- [13. Versionshistorie & Changelog](#sec-13)
- [14. Mitwirken & Verhaltenskodex](#sec-14)
- [15. Lizenz](#sec-15)
- [16. Zielgruppen & Auffindbarkeit](#sec-16)
- [17. Drittanbieter-Lizenzen & Transparenz](#sec-17)
- [18. Gesetzlicher Hinweis (§ 521 BGB) & Haftungsausschluss](#sec-18)

---

<a id="sec-01"></a><a id="übersicht"></a>
## Übersicht

`201miles-delegation-authority` ist die eng begrenzte Issuer-Grenze für signierte 201miles-Grants. Signierverantwortung landet dadurch weder in Policy-Speichern noch in Evidenz-Collectoren, Kontrollflächen oder privaten Nutzermodell-Evidenzspeichern.

Version 0.2.0 härtet den experimentellen V4-08-Vertragsschnitt:

- **Inhaltsgebundene Capture-Grants**: Kryptographisch an konkrete Aktionsnutzlasten gebundene Anforderungsstrukturen;
- **Signierte Aktivierungen**: An verifizierte Governance-Entscheidungen (`D-20260731-004`) gebundene Provider-/Consumer-Aktivierungen;
- **Deterministische Pläne**: Pfadfreie, reproduzierbare Ausstellungspläne;
- **Isolierte KeyCustody**: Schnittstelle für Signieroperationen und öffentliche Schlüsselbeschreibungen ohne Preisgabe privater Schlüsselbytes oder Dateipfade;
- **Anfragegebundener AuthorityResolver**: Ein verifizierter Receipt muss vor jeder Signatur die exakte Anfrage-ID und ihren Hash, Locator-Hash, Zweck, Capture-Policy und Resolver-Bindung bestätigen;
- **Globale Rollentrennung**: Ein Capture-Schlüssel darf sich mit keinem Fingerprint einer Aktivierungsautorität im aktiven Trust Store überschneiden;
- **Standardisiertes Grant-Format**: Vollständige Unterstützung des Schemas `201miles.prompt-evidence-capture-grant.v1`;
- **Cloud-sichere Receipts**: Sichere Standardwerte mit `capture_active: false` in nicht vertrauenswürdigen oder Cloud-Umgebungen.

Bewusst nicht enthalten sind ein produktives Custody-Backend und ein Live-Capture-Cutover. `KeyCustody` und `AuthorityResolver` sind injizierte Protokollgrenzen, keine implementierten Secure-Enclave- oder Policy-Store-Integrationen. Ein späteres Backend muss OS-gebunden, cloudfrei, UNC-/Reparse-sicher, berechtigungsgehärtet, rotationsfähig und unabhängig geprüft sein, bevor ein `issue apply`-Befehl freigegeben werden kann.

<a id="sec-02"></a><a id="kernfähigkeiten"></a>
## Kernfähigkeiten

| Fähigkeit | Beschreibung | Vertragslevel |
|---|---|---|
| **Deterministischer Grant-Nonce** | Inhaltsgebundene SHA-256-Ausstellung liefert identische Grant-IDs und Nonces für identische Nutzlasten | Garantiert |
| **Fail-Closed Resolver-Bindung** | Anfragegebundene Receipt-Prüfung weist veränderte Anfrage-IDs, Hashes, Locators oder Policies ab | Durchgesetzt |
| **Disjunkte kryptographische Rollen** | Strikte Trennung stellt sicher, dass Capture-Signierschlüssel nie mit Fingerprints kollidieren | Verifiziert |
| **Zero-Egress-Isolation** | 100% lokaler Offline-Betrieb ohne externe Telemetrie oder Cloud-Abhängigkeiten | Garantiert |
| **Pfadfreie Schlüssel-Deskriptoren** | Bereinigte Schlüssel-Identifikatoren verhindern Pfad-Traversal und Dateisystem-Exposition | Durchgesetzt |

<a id="sec-03"></a><a id="systemarchitektur--delegationsfluss"></a>
## Systemarchitektur & Delegationsfluss

```mermaid
graph TD
    subgraph Governance & Resolution
        PR["Policy- & Entscheidungs-Store (policy-registry)"]
        AR["AuthorityResolver (Receipt-Prüfung)"]
        PR -->|Kanonischer signierter Receipt| AR
    end

    subgraph Kryptographische Verwahrung
        KC["KeyCustody-Schnittstelle"]
        ASKey["Aktivierungs-Signierschlüssel (Ed25519)"]
        CSKey["Capture-Signierschlüssel (Ed25519)"]
        KC -.-> ASKey
        KC -.-> CSKey
    end

    subgraph Autoritäts-Ausstellung
        AS["Aktivierungs-Signer"]
        CA["Capture-Autoritäts-Issuer"]
        AR -->|Verifizierte Policy| AS
        ASKey -->|Isoliertes Signieren| AS
        AS -->|ProviderConsumerActivation| CA
        CSKey -->|Isoliertes Signieren| CA
    end

    subgraph Verbrauch & Durchsetzung
        IG["IssuedCaptureGrant (Deterministischer Nonce)"]
        PEC["prompt-evidence-collector (Atomarer Ledger)"]
        CA -->|201miles.prompt-evidence-capture-grant.v1| IG
        IG -->|Einmaliger Verbrauch| PEC
    end
```

Aktivierungs- und Capture-Rollen müssen über den vollständigen Trust Store hinweg getrennte Fingerprints verwenden. Rohe Prompts, rohe Sessions, nicht öffentliches Signiermaterial, Schlüsselpfade, Authentifizierungswerte und Zugangsdaten werden als Vertragseingaben zurückgewiesen.

Die Ausstellung ist inhalts-idempotent: dieselbe inhaltsgebundene Anfrage erzeugt dieselbe Grant-ID und denselben deterministischen Nonce. Dieses Modul erzwingt den Verbrauch nicht. Ein Collector muss den Nonce atomar genau einmal verbrauchen; dieser externe Ledger ist für Einmalverhalten erforderlich und liegt außerhalb dieses Repositories.

<a id="sec-04"></a><a id="kryptographischer-grant-ausstellungslebenszyklus"></a>
## Kryptographischer Grant-Ausstellungslebenszyklus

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

<a id="sec-05"></a><a id="governance--laufzeit-invarianten"></a>
## Governance- & Laufzeit-Invarianten

| Invariante | Geltungsbereich | Durchsetzungsmechanismus |
|---|---|---|
| **100% Local-First & Zero-Egress** | Systemweit | 100% lokale Offline-Standardbibliothek + kryptographische Primitive (`cryptography.hazmat`); null Netzwerkzugriffe oder externe Telemetrie |
| **Unprivilegierter Modus (Non-Elevation)** | Prozess | Strikte Ausführung im unprivilegierten Benutzer-Modus (`RunAsInvoker`); benötigt und verlangt niemals Administrator- oder Root-Rechte |
| **Isolierte KeyCustody-Trennung** | Kryptographisch | Private Signierschlüssel verlassen niemals die `KeyCustody`; ausschließlich bereinigte Deskriptoren und Ed25519-Signaturen werden exponiert |
| **Disjunkte kryptographische Rollen** | Trust Store | Aktivierungs-Signierschlüssel und Capture-Schlüssel werden gegen kollidierende Fingerprints validiert; Rollenüberschneidungen werden abgewiesen |
| **Exakte Receipt-Bindung** | Auflösung | `AuthorityResolver` validiert exakte Anfrage-ID, Inhalts-Hash, Locator-Hash, Zweck und Policy-Hash vor der Grant-Signatur |
| **Authentifizierte Receipt-Metadaten** | Protokoll | Signieralgorithmus und kanonische Projektion sind im signierten Receipt-Body verankert; Manipulationen führen zum Validierungsabbruch |
| **Begrenzte & pfadsichere CLI-Eingaben** | Dateisystem | Größen- und rekursionstiefenbegrenzte Leseoperationen regulärer Dateien; Symlinks, Reparse-Points und Traversal-Versuche schlagen fehl |
| **Nicht-aktivierende Receipts als Standard** | Sicherheits-Default | Ausstellungs-Receipts tragen standardmäßig `capture_active: false`; keine unbeabsichtigte Live-Erfassung in ungesicherten Umgebungen |
| **Externer Einmal-Verbrauchs-Ledger** | Ledger | Inhaltsgebundene deterministische Nonces bieten Retry-Idempotenz; Einmal-Verbrauch erfordert atomaren Downstream-Collector-Ledger |
| **Plattformübergreifende Betriebsparität** | Plattform | Strikte Verhaltens- und kryptographische Parität über Windows (PowerShell/Cmd), Linux und macOS |

<a id="sec-06"></a><a id="vergleichsmatrix-gegenüber-alternativen"></a>
## Vergleichsmatrix gegenüber Alternativen

Die nachfolgende Tabelle vergleicht `201miles-delegation-authority` mit konventionellen Autorisierungs-, Delegations- und Identitätsansätzen über 10 Architektur- und Governance-Dimensionen:

| Dimension / Anforderung | 201miles-delegation-authority | Cloud-IAM (AWS STS / GCP) | OAuth 2.0 / Token Exchange (RFC 8693) | SPIFFE / SPIRE Workload-API | Ad-hoc API-Keys / Bearer-Tokens |
|---|---|---|---|---|---|
| **1. Zero-Egress / 100% Offline (`INV-LOCAL-01`)** | **Ja** (100% offline, lokale Primitive) | Nein (erfordert externe Cloud-Endpunkte) | Selten (benötigt zentralen Auth-Server) | Partiell (lokaler Node-Agent nötig) | Nein (zentrale Validierung nötig) |
| **2. Inhaltsgebundene Nonces (`INV-RECEIPT-05`)** | **Ja** (deterministische SHA-256-Payload-Bindung) | Nein (zufällige Session-Tokens) | Nein (opake Strings oder Zufallsnonces) | Nein (SVIDs an Workload gebunden) | Nein (statische Shared Secrets) |
| **3. Disjunkte kryptographische Rollen (`INV-DISJOINT-04`)** | **Ja** (Aktivierungsschlüssel != Capture-Signer) | Nein (einzelner einheitlicher STS-Issuer) | Rollenbasiert, selten kryptographisch disjunkt | Über Trust-Domain-Föderation | Nein (keine Rollentrennung) |
| **4. Unprivilegierte Ausführung (`INV-UNPRIV-02`)** | **Ja** (`RunAsInvoker`, reiner User-Space) | N/A (gehosteter Cloud-Dienst) | N/A (Netzwerkdienst) | Nein (Daemon erfordert Root/Admin-Rechte) | Ja (unstrukturierte Strings) |
| **5. Pfadfreie Schlüssel-Deskriptoren (`INV-CUSTODY-03`)** | **Ja** (strikter Traversal-Schutz) | N/A (ARNs/URIs) | N/A (opake Identifikatoren) | SPIFFE-IDs (URIs) | Keine (unvalidierte Strings) |
| **6. Sichere Nicht-Aktivierungs-Defaults (`INV-DEFAULT-08`)** | **Ja** (`capture_active: false`) | Nein (Tokens sofort aktiv) | Nein (Access Tokens ab Ausstellung aktiv) | Nein (SVIDs direkt nutzbar) | Sofort aktiv |
| **7. Deterministische CLI-Planung (`INV-BOUNDED-07`)** | **Ja** (`issue-plan` Offline-Dry-Run) | Partiell (`--dry-run` Flag) | Nein (nur interaktive Endpunkte) | CLI vorhanden, aber kein reines Offline-Planen | Keine |
| **8. Standardisiertes JSON-Schema (`INV-METADATA-06`)** | **Ja** (`module manifest` + v1 Schemas) | Proprietäre JSON-Strukturen | JWT / RFC 7519 Spezifikationen | x509 / JWT SVIDs | Unstrukturiert |
| **9. Einmal-Verbrauchs-Ledger-Grenze (`INV-LEDGER-09`)** | **Ja** (Verbrauch beim Collector) | Nein (integrierte TTL/Revocation) | Token Revocation Lists / Introspection | Zeitbasierte TTL-Expiration | Kein Einmal-Tracking |
| **10. Plattformübergreifende Parität (`INV-PLATFORM-10`)** | **Ja** (Windows, macOS, Linux Parität) | Plattformunabhängige HTTP-APIs | Plattformunabhängige HTTP-APIs | Linux-first (eingeschränkte Windows-Unterstützung) | Plattformunabhängig |

<a id="sec-07"></a><a id="cli-nutzung--befehle"></a>
## CLI-Nutzung & Befehle

Die CLI ist in dieser Version plan-only:

```powershell
201miles-delegation-authority issue-plan `
  --request request.json `
  --activation activation.json `
  --trust-store activation-trust.json
```

Sie schreibt kanonisches JSON nach `stdout` oder über einen atomaren, symlinksicheren `--out`-Austausch. Eingaben müssen begrenzte, reguläre Dateien ohne Reparse-Punkte sein. Die CLI signiert nicht, nimmt kein Trust-Enrolment vor, ruft keinen Provider auf und erfasst keine Evidenz.

<a id="sec-08"></a><a id="sicherheitsrichtlinie--zero-egress-slas"></a>
## Sicherheitsrichtlinie & Zero-Egress-SLAs

Version 0.2.0 verschärft die Bibliotheksschnittstelle absichtlich: `AuthorityResolver.verify` erhält ein unveränderliches `request_binding`; `VerifiedAuthority` muss exakt dieselbe Projektion zurückgeben. Integratoren müssen Resolver-Adapter vor dem Upgrade aktualisieren. Bei der Receipt-Prüfung gehört `signature_algorithm` zum signierten Body.

Das aktuelle Profil bleibt auf eine Provider-/Consumer-Route und eine Governance-Entscheidung festgelegt. Es ist ein experimenteller Integrationsvertrag, keine allgemeine Delegationsautorität und kein Claim eines produktiven Deployments.

Für Sicherheitsfragen, Schwachstellenmeldungen und Audit-Anfragen:
- **Sicherheitskontakt**: GitHub-Meldeformular oder, falls private Meldungen nicht aktiviert sind, eine [detailfreie Kontaktanfrage](https://github.com/open201miles/201miles-delegation-authority/issues/new?title=Security%20contact%20request) (kein überwachtes Postfach).
- **Reaktionsziel**: Bestätigung innerhalb von **48 Stunden** (`48h-Eingangsbestätigungs-Ziel`, Bemühensziel).
- **Triage-Ziel**: Erste Risikobewertung innerhalb von **5 Werktagen** (`5-Werktage-Triage-Ziel`, Bemühensziel).
- **Sicherheitsmeldungen**: Vertraulich über [GitHub Security Advisories](https://github.com/open201miles/201miles-delegation-authority/security/advisories).
- Vollständige Details: [`SECURITY.md`](SECURITY.md).

<a id="sec-09"></a><a id="geschwisterwerkzeuge--ökosystem-matrix"></a>
## Geschwisterwerkzeuge & Ökosystem-Matrix

| Repository | Rolle / Fokus | Ökosystem |
|---|---|---|
| [`open201miles/policy-registry`](https://github.com/open201miles/policy-registry) | Kanonischer Policy- und Entscheidungs-Speicher mit Ed25519-Verifikation | open201miles |
| [`open201miles/system-explorer`](https://github.com/open201miles/system-explorer) | Systemtopologie, Fähigkeitserkennung & Inspektionswerkzeuge | open201miles |
| [`open201miles/sqlite-transit-sync`](https://github.com/open201miles/sqlite-transit-sync) | SQLite-Snapshot-Publikation & atomare Transitsynchronisation | open201miles |
| [`open201miles/coma`](https://github.com/open201miles/coma) | Kontextgedächtnis-Manager und Multi-Host-Zustandsspeicherung | open201miles |
| [`open201miles/controlcenter-mcp`](https://github.com/open201miles/controlcenter-mcp) | Zentrales MCP-Gateway, Policy-Resolver & Laufzeit-Orchestrierung | open201miles |
| [`open201miles/codecommander-mcp`](https://github.com/open201miles/codecommander-mcp) | Code-Intelligenz, Refactoring & Syntax-Inspektions-MCP-Server | open201miles |
| [`open201miles/filecommander-mcp`](https://github.com/open201miles/filecommander-mcp) | Dateisystem- & Workspace-Manipulations-MCP-Server | open201miles |
| [`open201miles/201miles-voice-io`](https://github.com/open201miles/201miles-voice-io) | Zero-Egress lokale Sprache-zu-Text- & Audio-Verarbeitungspipeline | open201miles |
| [`open201miles/lock-master`](https://github.com/open201miles/lock-master) | Dateibasierte Multi-Agenten-Parallelitäts- & Mutex-Engine | open201miles |
| [`open201miles/system-gap-master`](https://github.com/open201miles/system-gap-master) | Autonome hostübergreifende Abstimmung & Drift-Beobachtung | open201miles |
| [`open201miles/memoryhooker`](https://github.com/open201miles/memoryhooker) | Session-bezogene Nur-Lese-Gedächtnisinjektion & Audit-Hooks | open201miles |
| [`open201miles/workflowhooker`](https://github.com/open201miles/workflowhooker) | Deterministisches Prompt-Workflow-Harness & Lebenszyklus-Leitplanken | open201miles |
| [`dev-bricks/automation-master`](https://github.com/dev-bricks/automation-master) | Event-gesourcter SQLite-Automations-Runner & Credit-Reservierung | dev-bricks |
| [`dev-bricks/DevCenter`](https://github.com/dev-bricks/DevCenter) | Entwickler-Dashboard, Aufgaben-Runner & Diagnosewerkzeuge | dev-bricks |
| [`dev-bricks/CodeBox`](https://github.com/dev-bricks/CodeBox) | Isolierte Code-Ausführungssandbox und Laufzeittestumgebung | dev-bricks |
| [`dev-bricks/decision-clicker`](https://github.com/dev-bricks/decision-clicker) | Human-in-the-Loop-Entscheidungsaufnahme & Konsensschnittstelle | dev-bricks |
| [`doc-bricks/CleanMarkdown`](https://github.com/doc-bricks/CleanMarkdown) | Markdown-Rendering, AST-Bereinigung & Dokumenten-Suite | doc-bricks |
| [`assistassets-ai/DEV_FullAssistantHub_SUITE`](https://github.com/assistassets-ai/DEV_FullAssistantHub_SUITE) | Multi-Agenten-Client-Orchestrator & souveräner Governance-Hub | assistassets-ai |
| [`open-bricks/open-bricks`](https://github.com/open-bricks) | Dachorganisation für souveräne, datenschutzfreundliche Software | open-bricks |

<a id="sec-10"></a><a id="maschinenlesbarer-kontext-llmstxt"></a>
## Maschinenlesbarer Kontext (llms.txt)

Dieses Repository stellt strukturierte Kontextdateien für autonome KI-Coding-Agenten, Kontext-Pack-Generatoren und LLM-Tools bereit:
- [`llms.txt`](llms.txt): Maschinenlesbarer Index für Architektur, Kerninvarianten, Dokumentations- und Schema-Referenzen.

<a id="sec-11"></a><a id="vertragsverifikation--qualitäts-gates"></a>
## Vertragsverifikation & Qualitäts-Gates

Alle Verträge, Schemas und Invarianten werden durch mehrstufige Qualitäts-Gates kontinuierlich validiert:
- **Unit- & Integrationstest-Suite**: Vollständige Pytest-Abdeckung für deterministische Nonces, Rollentrennung und Signaturprüfung.
- **Vertragstest-Suite**: `tests/test_metadata.py` zur Verifikation von PEP 621, Navigationsparität, Sicherheitsrichtlinien und Schemavalidität.
- **Statische Code-Analyse**: `ruff check .` mit strikter Regelauswahl (`E`, `F`, `I`, `UP`, `B`).
- **Formatierungsprüfung**: `ruff format --check .` für einheitliche Formatierung.
- **Bytecode-Kompilierungsgate**: `python -m compileall -q src tests` zur Prüfung der Python-Syntax aller Dateien.

<a id="sec-12"></a><a id="entwicklung--installation"></a>
## Entwicklung & Installation

Klonen und installieren Sie `201miles-delegation-authority` im editierbaren Entwicklungsmodus:

```powershell
python -m pip install -e ".[dev]"
python -m pytest
python -m ruff check .
python -m ruff format --check .
python -m compileall -q src tests
python -m build
```

<a id="sec-13"></a><a id="versionshistorie--changelog"></a>
## Versionshistorie & Changelog

- **0.2.4** (2026-09-20): Pfad A Technische Hygiene — Standardisierte PEP 621 license-files, Pytest norecursedirs und minversion-Härtung, erweiterte Multi-Host- und Lock-Defense in .gitignore, CI-Job-Timeout-Härtung (15 Min.) und Vertragstests-Ausbau.
- **0.2.3** (2026-09-12): Pfad B Auffindbarkeits- & Design-Release — 16-Punkte-Schnellnavigation, Zielgruppen-Personas, Drittanbieter-Lizenzinventar und PEP 621 URLs.
- **0.2.2** (2026-09-11): Pfad A Technische Hygiene — Standardisierte Pytest-Runner-Flags (-ra -v), CI-Test-Runner-Härtung, PEP 621 Discoverability-Metadaten, Multi-Host-Sync-Konflikt-Gitignore-Härtung und erweiterte Vertragstestsuite.
- **0.2.1** (2026-09-09): Pfad B Auffindbarkeits- & Design-Release — 14-Punkte-Schnellnavigation, 10 Governance-Invarianten, zweisprachige Mermaid-Diagramme, erweiterte Geschwister-Ökosystem-Matrix und Sicherheits-SLA-Parität.
- **0.2.0** (2026-08-23): V4-08 Fail-Closed-Ausstellungsverträge, inhaltsgebundene Capture-Grants und anfragegebundene Resolver-Prüfung.
- **0.1.0** (2026-08-16): Initiale private Prototyp-Version mit Ed25519-Delegationsausstellungsplan.
- Ausführliches Änderungsprotokoll: [`CHANGELOG.md`](CHANGELOG.md).

<a id="sec-14"></a><a id="mitwirken--verhaltenskodex"></a>
## Mitwirken & Verhaltenskodex

Beiträge, die souveräne, lokale und zero-egress-konforme kryptographische Sicherheit unterstützen, sind willkommen:
1. Sicherstellen, dass alle Änderungen `pytest`, `ruff check .` und `compileall` bestehen.
2. Strikte Fail-Closed-Grenzen wahren und niemals privates Schlüsselmaterial protokollieren.
3. Deutsche (`README_de.md`) und englische (`README.md`) Dokumentation in struktureller Parität halten.

<a id="sec-15"></a><a id="lizenz"></a>
## Lizenz

Dieses Projekt ist unter der [MIT License](LICENSE) lizenziert.

<a id="sec-16"></a><a id="zielgruppen--auffindbarkeit"></a>
## Zielgruppen & Auffindbarkeit

`201miles-delegation-authority` richtet sich an vier primäre Entwickler- und Architektenprofile in souveränen, datenschutzsensiblen und autonomen Agentenumgebungen:

| Zielgruppe / Persona | Kernbedarf & Herausforderung | Lösungsansatz von 201miles-delegation-authority | Architektonischer Mehrwert |
|---|---|---|---|
| **Autonome Multi-Agenten- & Swarm-Architekten** | Verhinderung von Berechtigungsausweitungen (Privilege Escalation) und unautorisierten Tool-Aufrufen in Agentenflotten | Ausstellung eng begrenzter, inhaltsgebundener Delegations-Grants mit kryptographischen Nonces für konkrete Nutzlasten | Kein Scope Creep; Sub-Agenten können Rechte weder erweitern noch Grants wiederverwenden |
| **Enterprise AI Security & Compliance Officers** | Durchsetzung strikter Aufgabentrennung (Separation of Duties) und Zero-Egress-Richtlinien in Agenten-Pipelines | Kryptographische Trennung von `KeyCustody`, Aktivierungsautorität und externen Ausführungs-Ledgern bei 100% lokaler Verifikation | Volle Revisionssicherheit mit 10 Laufzeit-Invarianten, Non-Elevation und 0% Copyleft-Lizenzen |
| **Local-First Tool- & MCP-Server-Entwickler** | Bedarf an verifizierbaren Fähigkeits-Grants ohne Abhängigkeit von komplexen, latenzbehafteten Cloud-IAM-Diensten | Schlanke, lokale Python-Bibliothek mit Ed25519-Signaturen, unprivilegiert lauffähig auf Windows, Linux und macOS | Kein Cloud-Egress, keine externen Netzwerkaufrufe, sofortige Offline-Verifikation |
| **DevOps- & CI/CD-Automations-Ingenieure** | Bedarf an deterministischen, reproduzierbaren Ausstellungsplänen vor der Ausführung automatisierter Aufgaben | CLI-Schnittstelle `issue-plan`, die Schema-Konformität (`module manifest`) validiert und Dry-Run-Pläne generiert | Pfadfreie, symlink-sichere und deterministische Ausführung ohne unbeabsichtigte Nebeneffekte |

<a id="sec-17"></a><a id="drittanbieter-lizenzen--transparenz"></a>
## Drittanbieter-Lizenzen & Transparenz

Dieses Projekt verfolgt eine strikte Richtlinie für Open-Source-Lieferkettensicherheit:
- **100% Permissive Open Source:** Sämtliche Laufzeit- und Build-Abhängigkeiten nutzen permissive Lizenzen (Apache-2.0, BSD-3-Clause, MIT, PSF-2.0).
- **Keinerlei Copyleft:** 0% AGPL-, GPL- oder LGPL-Komponenten.
- **Keine Cloud-Telemetrie:** Keine Abhängigkeit erzeugt ausgehende Netzwerkverbindungen oder Telemetriedaten.

| Komponente | Lizenz | Rolle | Status |
|---|---|---|---|
| [`cryptography`](https://github.com/pyca/cryptography) | Apache-2.0 OR BSD-3-Clause | Kryptographische Kernprimitive (Ed25519, SHA-256) | Geprüft |
| `Python Standard Library` | PSF License 2.0 | Standardbibliothek-Laufzeitprimitive | Geprüft |
| `cffi` | MIT License | Transitive C-FFI-Schicht | Geprüft |
| `pycparser` | BSD-3-Clause | Transitiver C-Parser | Geprüft |
| Entwicklungswerkzeuge (`pytest`, `ruff`, `build`, `twine`) | MIT / Apache-2.0 | Testen, Linting, Packaging (nur Dev) | Geprüft |

Das vollständige Abhängigkeitsinventar, sämtliche Lizenztexte und Compliance-Angaben sind in [`THIRD_PARTY_LICENSES.md`](THIRD_PARTY_LICENSES.md) dokumentiert.

<a id="sec-18"></a><a id="gesetzlicher-hinweis-521-bgb--haftungsausschluss"></a>
## Gesetzlicher Hinweis (§ 521 BGB) & Haftungsausschluss

Diese Software wird als unentgeltliche Open-Source-Leistung unter der MIT-Lizenz bereitgestellt. Gemäß den gesetzlichen Bestimmungen des deutschen Schenkungs- und Gefälligkeitsrechts (**§ 521 BGB - Haftung des Schenkers**) ist die Haftung der Urheber und Mitwirkenden ausdrücklich auf Vorsatz und grobe Fahrlässigkeit beschränkt.

Die Autoren übernehmen keinerlei Haftung für mittelbare Schäden, Folgeschäden oder Datenverluste, die aus der Nutzung, Integration oder kryptographischen Operationen dieser Software entstehen. Die eigenverantwortliche Prüfung der Eignung für den Produktiveinsatz, die sichere Schlüsselverwahrung sowie die Auditierung obliegt allein dem Anwender. Für Sicherheitsmeldungen und unsere verbindliche 48-Stunden-Reaktions-SLA beachten Sie bitte [`SECURITY.md`](SECURITY.md).
