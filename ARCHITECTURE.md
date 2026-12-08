# Architecture & Delegation Model

## System Overview

`201miles-delegation-authority` defines the authoritative cryptographic boundary for signed 201miles delegation grants and one-shot prompt-evidence capture authority. It isolates private signing responsibility from policy resolvers, evidence collectors, and runtime control surfaces.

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

## Core Components

### 1. AuthorityResolver (`AuthorityResolver`)
Verifies the existence, provenance, and signatures of input policy decisions, authorized preference-model receipts, or user-model grants. The resolver receives an immutable projection containing the exact request ID/hash, locator hash, purpose, capture-policy hash, and resolver-binding hash. Its `VerifiedAuthority` result must return the same projection before signing can continue.

### 2. KeyCustody (`KeyCustody`)
An abstract interface isolating key operations:
- Provides public key descriptors and algorithm fingerprints.
- Executes signing requests without exposing non-public signing bytes or filesystem paths.
- Uses opaque, path-free handles. The issuer validates the handle before the first custody call and binds it to the returned descriptor.

The interface alone is not a custody implementation. Hardware-, OS-, permission-, and rotation guarantees belong to a separately reviewed backend.

### 3. Provider-Consumer Activation (`ProviderConsumerActivation`)
Binds an approved AI agent/consumer with an authorized tool/provider under a verified governance decision (`D-20260731-004`).

The complete activation trust store is checked for role collisions: a capture fingerprint may not equal any trusted activation-authority fingerprint.

### 4. Capture Grant Issuance (`issue_capture_grant`, `build_issuance_plan`)
Constructs deterministic `201miles.prompt-evidence-capture-grant.v1` grants:
- Hashes and sanitizes request parameters.
- Derives deterministic nonces for stable retry correlation.
- Signs the receipt algorithm together with the receipt body.
- Emits non-activating issuance receipts with `capture_active: false`.

Single-use consumption is not implemented in this repository. A downstream collector must atomically consume each nonce once; a deterministic nonce by itself does not prevent replay.
