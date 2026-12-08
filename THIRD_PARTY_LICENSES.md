# Third-Party Licenses & Software Inventory

- **Repository:** `open201miles/201miles-delegation-authority`
- **Version:** `0.2.4`
- **Audit Date:** `2026-09-22`
- **License Status:** `100% Permissive Open Source (0 AGPL, 0 Copyleft, 0 Cloud Telemetry)`
- **Umbrella:** [`open-bricks`](https://github.com/open-bricks) | **Parent Organization:** [`open201miles`](https://github.com/open201miles)

---

## 1. Overview & Compliance Summary

`201miles-delegation-authority` enforces strict, fail-closed issuance contracts for scoped capability delegation grants and capture authority. In accordance with open-bricks and open201miles governance policies, all direct runtime, transitive, and build-time dependencies undergo automated and manual licensing compliance audits.

- **Direct Runtime Copyleft Risk:** 0% (Zero Copyleft, Zero GPL, LGPL, AGPL, or proprietary components).
- **Network Egress / Telemetry Risk:** 0% (100% Local-First, Zero-Egress, fully air-gapped capable).
- **Permissive Distribution:** Dual-licensed Apache-2.0 / BSD-3-Clause, MIT, and Python Software Foundation License (PSFL 2.0).

---

## 2. Direct Runtime Dependencies

| Package | Version Range | License | SPDX Identifier | Purpose in Project | Upstream Repository |
|---|---|---|---|---|---|
| [`cryptography`](https://github.com/pyca/cryptography) | `>=43.0.0` | Apache-2.0 OR BSD-3-Clause | `Apache-2.0 OR BSD-3-Clause` | Cryptographic primitives (Ed25519 signatures, SHA-256 digests, key serialization) | `https://github.com/pyca/cryptography` |
| Python Standard Library | `>=3.11` | Python Software Foundation License 2.0 | `PSF-2.0` | Core execution, JSON serialization, dataclasses, CLI parsing (`hashlib`, `json`, `pathlib`, `typing`, `dataclasses`, `sys`, `os`, `re`, `argparse`) | `https://github.com/python/cpython` |

---

## 3. Transitive Runtime Dependencies

The following packages are transitively required by `cryptography` wheels on select platforms:

| Package | License | SPDX Identifier | Role | Upstream Repository |
|---|---|---|---|---|
| [`cffi`](https://github.com/python-cffi/cffi) | MIT License | `MIT` | C Foreign Function Interface for Python | `https://github.com/python-cffi/cffi` |
| [`pycparser`](https://github.com/eliben/pycparser) | BSD 3-Clause | `BSD-3-Clause` | C parser in pure Python | `https://github.com/eliben/pycparser` |

---

## 4. Development & Build-Time Dependencies

Development tools are used exclusively during local testing, linting, packaging, and CI workflows. They are never bundled into distributed runtime wheels or installed on end-user environments without explicit `[dev]` optional dependency requests:

| Tool | Version Range | License | SPDX Identifier | Role in Development Workflow | Upstream Repository |
|---|---|---|---|---|---|
| [`pytest`](https://github.com/pytest-dev/pytest) | `>=8.0.0` | MIT License | `MIT` | Unit, integration, and metadata contract testing | `https://github.com/pytest-dev/pytest` |
| [`ruff`](https://github.com/astral-sh/ruff) | `>=0.6.0` | MIT / Apache-2.0 | `MIT OR Apache-2.0` | High-speed linting, code style enforcement, and static analysis | `https://github.com/astral-sh/ruff` |
| [`build`](https://github.com/pypa/build) | `>=1.2.0` | MIT License | `MIT` | PEP 517 / PEP 518 standard wheel and sdist builder | `https://github.com/pypa/build` |
| [`twine`](https://github.com/pypa/twine) | `>=5.0.0` | Apache License 2.0 | `Apache-2.0` | Package distribution verification and PyPI release checking | `https://github.com/pypa/twine` |
| [`setuptools`](https://github.com/pypa/setuptools) | `>=69.0.0` | MIT License | `MIT` | Build backend and Python packaging discovery | `https://github.com/pypa/setuptools` |

---

## 5. Governance & Runtime Invariant Compliance

The dependency profile directly supports the 10 Governance and Runtime Invariants of `201miles-delegation-authority`:

1. **100% Local-First & Zero-Egress (INV-LOCAL-01):** Neither `cryptography` nor the Python standard library make any remote network connections, telemetry calls, or phone-home requests.
2. **Unprivileged Non-Elevation (INV-UNPRIV-02):** All dependencies operate within standard user-space privileges (`RunAsInvoker`) without requiring kernel extensions or administrative elevation.
3. **Isolated KeyCustody (INV-CUSTODY-03):** Cryptographic operations strictly utilize in-memory key handles; no external cloud key management services (KMS) are required.
4. **Disjoint Cryptographic Roles (INV-DISJOINT-04):** Key validation relies solely on deterministic local SHA-256 fingerprinting.
5. **Exact Receipt Binding (INV-RECEIPT-05):** Canonical JSON serialization and SHA-256 hashing run entirely via standard library algorithms.
6. **Authenticated Receipt Metadata (INV-METADATA-06):** Signature verification is executed locally via standard Ed25519 primitives.
7. **Bounded CLI Inputs (INV-BOUNDED-07):** Standard library `argparse` and `pathlib` enforce strict path-safe bounds.
8. **Non-Activating Defaults (INV-DEFAULT-08):** Receipt serialization operates without live execution side-effects.
9. **Single-Use Ledger Boundary (INV-LEDGER-09):** Nonce generation is purely deterministic; consumption state remains with downstream collectors.
10. **Cross-Platform Operating Parity (INV-PLATFORM-10):** All direct and transitive dependencies provide pre-compiled wheels for Windows, Linux, and macOS.

---

## 6. Authoritative License Texts

### Apache License, Version 2.0
```text
Licensed under the Apache License, Version 2.0 (the "License");
you may not use this file except in compliance with the License.
You may obtain a copy of the License at

    http://www.apache.org/licenses/LICENSE-2.0

Unless required by applicable law or agreed to in writing, software
distributed under the License is distributed on an "AS IS" BASIS,
WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
See the License for the specific language governing permissions and
limitations under the License.
```

### The 3-Clause BSD License
```text
Redistribution and use in source and binary forms, with or without modification,
are permitted provided that the following conditions are met:

1. Redistributions of source code must retain the above copyright notice,
   this list of conditions and the following disclaimer.
2. Redistributions in binary form must reproduce the above copyright notice,
   this list of conditions and the following disclaimer in the documentation
   and/or other materials provided with the distribution.
3. Neither the name of the copyright holder nor the names of its contributors
   may be used to endorse or promote products derived from this software without
   specific prior written permission.

THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS"
AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE
IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE ARE
DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT HOLDER OR CONTRIBUTORS BE LIABLE
FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL
DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR
SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER
CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY,
OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE
OF THIS SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.
```

### The MIT License
```text
Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

### Python Software Foundation License Version 2
```text
1. This LICENSE AGREEMENT is between the Python Software Foundation ("PSF"), and
   the Individual or Organization ("Licensee") accessing and otherwise using this
   software ("Python") in source or binary form and its associated documentation.

2. Subject to the terms and conditions of this License Agreement, PSF hereby
   grants Licensee a nonexclusive, royalty-free, world-wide license to reproduce,
   analyze, test, perform and/or display publicly, prepare derivative works, distribute,
   and otherwise use Python alone or in any derivative version, provided, however, that
   PSF's License Agreement and PSF's notice of copyright, i.e., "Copyright (c) 2001-2026
   Python Software Foundation; All Rights Reserved" are retained in Python alone or
   in any derivative version prepared by Licensee.
```

---

## 7. Level 1 SBOM Invariant Cross-Reference Matrix

The table below correlates each dependency and runtime boundary with the architectural invariants enforced by `201miles-delegation-authority`:

| Invariant ID | Invariant Scope | Bound Dependency / Mechanism | SPDX License | Verification Gate |
|---|---|---|---|---|
| `INV-LOCAL-01` | 100% Local-First & Zero-Egress | Python Standard Library (`hashlib`, `json`, `pathlib`) | `PSF-2.0` | Air-gapped offline test suite |
| `INV-UNPRIV-02` | Unprivileged Non-Elevation | Process runtime (`RunAsInvoker`, user-mode only) | `MIT` / `PSF-2.0` | Automated execution without root/admin |
| `INV-CUSTODY-03` | Isolated KeyCustody Separation | `cryptography` in-memory Ed25519 handles | `Apache-2.0 OR BSD-3-Clause` | Contract tests preventing key export |
| `INV-DISJOINT-04` | Disjoint Cryptographic Roles | `cryptography.hazmat` deterministic SHA-256 fingerprinting | `Apache-2.0 OR BSD-3-Clause` | Trust store collision assertions |
| `INV-RECEIPT-05` | Exact Receipt Binding | Python `json` canonical serialization & SHA-256 digest | `PSF-2.0` | Receipt alteration fail-closed tests |
| `INV-METADATA-06` | Authenticated Receipt Metadata | Ed25519 public key verification (`cryptography`) | `Apache-2.0 OR BSD-3-Clause` | Signature algorithm tampering gates |
| `INV-BOUNDED-07` | Bounded & Path-Safe CLI Inputs | Python `pathlib` + `argparse` size & symlink guards | `PSF-2.0` | Reparse/traversal rejection tests |
| `INV-DEFAULT-08` | Non-Activating Receipts Default | Explicit schema defaults (`capture_active: false`) | `MIT` | Schema and contract test gates |
| `INV-LEDGER-09` | External Single-Use Consumption | Deterministic nonce generation (external collector ledger) | `MIT` | Idempotency & nonce replay tests |
| `INV-SLA-10` | 48h Security Response SLA | Security policy & SLA commitments in `SECURITY.md` | `MIT` | Contract & SLA response verification |

---

## 8. Unprivileged Non-Elevation & Zero-Copyleft Isolation Guarantee

`201miles-delegation-authority` certifies that:
1. **Unprivileged Mode (`RunAsInvoker`):** The entire library and its CLI entry points operate strictly within user-space permissions (`RunAsInvoker`). They never require, request, or inherit elevated system privileges, kernel extensions, or administrative capabilities.
2. **Zero-Copyleft Isolation:** No AGPL, GPL, LGPL, or copyleft-licensed dependencies exist in the direct or transitive dependency tree. The dual Apache-2.0 / BSD-3-Clause license of `cryptography` guarantees maximum permissive commercial and open-source integration flexibility.
3. **No Dynamic Code Evaluation:** The library executes zero `eval()`, `exec()`, or unverified dynamic bytecode loading.

---

## 9. Canonical Root NOTICE Attribution Reference

In accordance with open-bricks supply chain and attribution policies, the canonical attribution for this repository is maintained in the root [`NOTICE`](NOTICE) file:

```text
201miles-delegation-authority
Copyright (c) 2026 Lukas Geiger

This product is developed as part of the open201miles family under the open-bricks open-source umbrella.
Licensed under the MIT License. See the LICENSE file in this repository for full license details.
Third-party dependency licenses and transparency inventory are documented in THIRD_PARTY_LICENSES.md.
```

---

*This inventory is maintained in accordance with open-bricks and open201miles supply chain security guidelines.*
