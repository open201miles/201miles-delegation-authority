# Security Policy / Sicherheitsrichtlinie

[English](#english) | [Deutsch](#deutsch)

---

<a name="english"></a>
## English

### Core Invariants & Cryptographic Safety Guarantees

`201miles-delegation-authority` enforces strict fail-closed security boundaries for issuing signed delegation and capture grants:

1. **Local-First & Zero-Egress**: 100% offline issuance contract operations. No network egress, telemetry, external API calls, or cloud key synchronization occur within this library.
2. **Unprivileged Execution (Non-Elevation)**: Designed to run entirely in unprivileged user-mode. No administrative or root privileges required.
3. **Key Custody Separation**: Non-public signing material must never enter contract inputs, CLI parameters, or serialized payloads. `KeyCustody` exposes only public descriptors and isolated signing operations. This repository does not provide or claim a hardware/OS custody backend.
4. **Distinct Cryptographic Roles**: The capture fingerprint must differ from every activation-authority fingerprint in the active trust store. Opaque key handles and key IDs are path-free and validated before custody is called.
5. **Exact Receipt Binding**: `AuthorityResolver` must attest the exact request ID/hash, locator hash, purpose, capture-policy hash, and resolver-binding hash. Reusing an authority receipt for modified request content fails closed.
6. **Authenticated Receipt Metadata**: The receipt algorithm is part of the signed receipt body. Grant and receipt signatures are verified against the custody descriptor before return.
7. **Bounded CLI Inputs**: CLI inputs are size- and depth-bounded regular files; symbolic links and reparse points are rejected. `--out` uses an atomic staged replacement and refuses link-shaped destinations.
8. **Non-Activating Receipts**: Issuance receipts always carry `capture_active: false`. No live capture path exists in this release.
9. **External Single-Use Gate**: Deterministic nonces make retries idempotent but do not stop replay. The downstream collector must provide an atomic once-only consumption ledger; that component is outside this repository.

### Supported Versions

| Version | Supported |
| --- | --- |
| 0.2.x | :white_check_mark: |
| < 0.2.0 | :x: |

### Reporting a Vulnerability & Response SLA

If you discover a security vulnerability or potential key-custody bypass within `201miles-delegation-authority`, please report it privately:

- **Security Team**: `security@open-bricks.org`
- **Lead Maintainer**: `lukas@open-bricks.org` / `support@lukasgeiger.com`
- **GitHub Security Advisories**: [Report a vulnerability](https://github.com/open201miles/201miles-delegation-authority/security/advisories)

The security team commits to acknowledging valid vulnerability reports within **48 hours** (48h response SLA) and providing an initial risk and impact triage within **5 business days** (5-business-day triage commitment). We provide regular status updates until final remediation. Please do not open public GitHub issues for undisclosed security vulnerabilities.

---

<a name="deutsch"></a>
## Deutsch

### Kern-Invarianten & Kryptographische Sicherheitsgarantien

`201miles-delegation-authority` setzt strikte Fail-Closed-Sicherheitsgrenzen für die Ausstellung signierter Delegations- und Capture-Grants durch:

1. **Local-First & Zero-Egress**: 100% lokaler Offline-Betrieb. Keine Netzwerk-Egress-Vorgänge, Telemetrie, externe API-Aufrufe oder Cloud-Schlüsselsynchronisation.
2. **Unprivilegierte Ausführung (Non-Elevation)**: Vollständige Ausführung im unprivilegierten Benutzer-Modus. Keine administrativen Rechte erforderlich.
3. **Schlüsselverwahrungstrennung (Custody Separation)**: Nicht-öffentliches Signiermaterial darf niemals in Vertragseingaben, CLI-Parameter oder serialisierte Nutzlasten gelangen. `KeyCustody` exponiert ausschließlich öffentliche Deskriptoren und isolierte Signieroperationen.
4. **Disjunkte kryptographische Rollen**: Der Capture-Fingerprint muss sich von jedem Fingerprint einer Aktivierungsautorität im aktiven Trust Store unterscheiden. Opaque Schlüsselbezeichner und Key-IDs sind pfadfrei und werden vor dem Custody-Aufruf validiert.
5. **Exakte Receipt-Bindung**: `AuthorityResolver` muss exakte Anfrage-ID/Hash, Locator-Hash, Zweck, Capture-Policy-Hash und Resolver-Bindungs-Hash bestätigen. Die Wiederverwendung eines Receipts für veränderte Inhalte schlägt fail-closed fehl.
6. **Authentifizierte Receipt-Metadaten**: Der Signieralgorithmus ist integraler Bestandteil des signierten Receipt-Bodys. Grant- und Receipt-Signaturen werden vor der Rückgabe gegen den Deskriptor validiert.
7. **Begrenzte CLI-Eingaben**: CLI-Eingaben sind größen- und tiefenbeschränkte reguläre Dateien; symbolische Links und Reparse-Punkte werden strikt abgewiesen. `--out` verwendet atomaren, symlinksicheren Ersatz.
8. **Nicht-aktivierende Receipts**: Ausstellungs-Receipts tragen ausnahmslos `capture_active: false`. Es existiert kein Live-Capture-Pfad in dieser Version.
9. **Externes Einmal-Verbrauchs-Gate**: Deterministische Nonces gewährleisten Idempotenz, verhindern jedoch kein Replay. Der nachgelagerte Collector muss einen atomaren Once-Only-Verbrauchsledger bereitstellen.

### Unterstützte Versionen

| Version | Unterstützt |
| --- | --- |
| 0.2.x | :white_check_mark: |
| < 0.2.0 | :x: |

### Meldung von Sicherheitslücken & Reaktions-SLA

Wenn Sie eine Sicherheitslücke oder einen potentiellen Schlüsselverwaltungs-Bypass in `201miles-delegation-authority` entdecken, melden Sie dies bitte vertraulich:

- **Sicherheitsteam**: `security@open-bricks.org`
- **Lead Maintainer**: `lukas@open-bricks.org` / `support@lukasgeiger.com`
- **GitHub Security Advisories**: [Schwachstelle melden](https://github.com/open201miles/201miles-delegation-authority/security/advisories)

Das Sicherheitsteam verpflichtet sich, valide Meldungen innerhalb von **48 Stunden** zu bestätigen (48h-Eingangsbestätigungs-SLA) und eine erste Risiko- und Impact-Triage innerhalb von **5 Werktagen** (5-Werktage-Triage-Zusage) durchzuführen. Wir stellen regelmäßige Status-Updates bis zur vollständigen Behebung bereit. Bitte öffnen Sie keine öffentlichen GitHub-Issues für noch ungeschlossene Sicherheitslücken.
