import json
import re
from pathlib import Path

try:
    import tomllib
except ModuleNotFoundError:
    import tomli as tomllib

REPO_ROOT = Path(__file__).resolve().parent.parent


def test_version_consistency():
    """Verify version parity across pyproject.toml, package __init__, and CHANGELOG."""
    pyproject_path = REPO_ROOT / "pyproject.toml"
    with pyproject_path.open("rb") as f:
        pyproject_data = tomllib.load(f)
    pyproject_version = pyproject_data["project"]["version"]

    init_path = REPO_ROOT / "src" / "miles201_delegation_authority" / "__init__.py"
    init_content = init_path.read_text(encoding="utf-8")
    version_match = re.search(r'__version__\s*=\s*["\']([^"\']+)["\']', init_content)
    assert version_match, (
        "Could not find __version__ in src/miles201_delegation_authority/__init__.py"
    )
    init_version = version_match.group(1)

    assert pyproject_version == init_version, (
        f"Version mismatch: pyproject.toml ({pyproject_version}) != __init__.py ({init_version})"
    )

    changelog_path = REPO_ROOT / "CHANGELOG.md"
    assert changelog_path.exists(), "CHANGELOG.md is missing"
    changelog_content = changelog_path.read_text(encoding="utf-8")
    assert pyproject_version in changelog_content, (
        f"Version {pyproject_version} not referenced in CHANGELOG.md"
    )


def test_required_documentation_files():
    """Verify that all core documentation files exist."""
    required_files = [
        "README.md",
        "README_de.md",
        "llms.txt",
        "CHANGELOG.md",
        "SECURITY.md",
        "ARCHITECTURE.md",
        "THIRD_PARTY_LICENSES.md",
        "LICENSE",
        "pyproject.toml",
    ]
    for rel_path in required_files:
        full_path = REPO_ROOT / rel_path
        assert full_path.is_file(), f"Required file '{rel_path}' does not exist"


def test_llms_txt_integrity():
    """Verify llms.txt index references and timestamps."""
    llms_path = REPO_ROOT / "llms.txt"
    assert llms_path.is_file(), "llms.txt is missing"
    content = llms_path.read_text(encoding="utf-8")

    assert "open201miles / 201miles-delegation-authority" in content
    assert "Last-checked:" in content
    assert "Test-suite:" in content

    # Check referenced markdown and schema files exist
    referenced_files = [
        "README.md",
        "README_de.md",
        "ARCHITECTURE.md",
        "SECURITY.md",
        "THIRD_PARTY_LICENSES.md",
        "CHANGELOG.md",
        "pyproject.toml",
        "schemas/capture-grant-issuance-request.v1.schema.json",
        "schemas/delegation-authority-trust.v1.schema.json",
        "schemas/provider-consumer-activation.v1.schema.json",
    ]
    for ref in referenced_files:
        assert (REPO_ROOT / ref).exists(), f"llms.txt references missing file: {ref}"


def test_schemas_validity():
    """Verify that all JSON schemas in schemas/ are valid JSON."""
    schemas_dir = REPO_ROOT / "schemas"
    assert schemas_dir.is_dir(), "schemas directory is missing"

    schema_files = list(schemas_dir.glob("*.json"))
    assert len(schema_files) >= 3, f"Expected at least 3 schema files, found {len(schema_files)}"

    for schema_path in schema_files:
        content = json.loads(schema_path.read_text(encoding="utf-8"))
        assert "$schema" in content or "type" in content or "properties" in content, (
            f"Schema file {schema_path.name} does not appear to be a valid JSON Schema"
        )


def test_readme_de_exists_and_bilingual_parity():
    """Verify German documentation exists and has structural parity with English."""
    readme_en = REPO_ROOT / "README.md"
    readme_de = REPO_ROOT / "README_de.md"
    assert readme_en.is_file(), "README.md is missing"
    assert readme_de.is_file(), "README_de.md is missing"

    en_content = readme_en.read_text(encoding="utf-8")
    de_content = readme_de.read_text(encoding="utf-8")

    en_sections = [line.strip() for line in en_content.splitlines() if line.startswith("## ")]
    de_sections = [line.strip() for line in de_content.splitlines() if line.startswith("## ")]
    assert len(en_sections) == len(de_sections), (
        f"Section count mismatch: EN={len(en_sections)} vs DE={len(de_sections)}"
    )

    required_badges = [
        "https://img.shields.io/badge/version-0.2.4-blue.svg",
        "https://img.shields.io/badge/CI-Passing-brightgreen.svg",
        "https://img.shields.io/badge/License-MIT-yellow.svg",
        "https://img.shields.io/badge/LLM--Ready-llms.txt-orange.svg",
        "https://img.shields.io/badge/Ecosystem-open201miles-purple.svg",
        "https://img.shields.io/badge/Umbrella-open--bricks-blue.svg",
    ]
    for badge in required_badges:
        assert badge in en_content, f"README.md missing badge: {badge}"
        assert badge in de_content, f"README_de.md missing badge: {badge}"


def test_mermaid_diagrams_syntax():
    """Verify that both READMEs contain flowchart and sequenceDiagram mermaid blocks."""
    readme_en = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
    readme_de = (REPO_ROOT / "README_de.md").read_text(encoding="utf-8")

    for doc_name, doc_text in [("README.md", readme_en), ("README_de.md", readme_de)]:
        assert "```mermaid" in doc_text, f"{doc_name} missing mermaid block"
        assert "graph TD" in doc_text, f"{doc_name} missing graph TD diagram"
        assert "sequenceDiagram" in doc_text, f"{doc_name} missing sequenceDiagram"
        assert doc_text.count("```mermaid") == 2, (
            f"{doc_name} expected 2 mermaid blocks, got {doc_text.count('```mermaid')}"
        )


def test_sibling_ecosystem_and_urls():
    """Verify that sibling tools matrix and ecosystem references are populated."""
    readme_en = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
    readme_de = (REPO_ROOT / "README_de.md").read_text(encoding="utf-8")

    expected_siblings = [
        "open201miles/policy-registry",
        "open201miles/system-explorer",
        "open201miles/sqlite-transit-sync",
        "open201miles/coma",
        "open201miles/controlcenter-mcp",
        "dev-bricks/automation-master",
        "dev-bricks/DevCenter",
        "dev-bricks/CodeBox",
        "doc-bricks/CleanMarkdown",
        "assistassets-ai/DEV_FullAssistantHub_SUITE",
        "open-bricks/open-bricks",
    ]
    for sibling in expected_siblings:
        assert sibling in readme_en, f"README.md missing sibling reference: {sibling}"
        assert sibling in readme_de, f"README_de.md missing sibling reference: {sibling}"


def test_pyproject_pep621_classifiers_and_urls():
    """Verify PEP 621 classifiers, keywords, and project URLs in pyproject.toml."""
    pyproject_path = REPO_ROOT / "pyproject.toml"
    with pyproject_path.open("rb") as f:
        data = tomllib.load(f)

    project = data.get("project", {})
    assert project.get("license") == "MIT"
    assert "keywords" in project and len(project["keywords"]) >= 5
    assert "classifiers" in project and len(project["classifiers"]) >= 8

    classifiers = project["classifiers"]
    assert "Programming Language :: Python :: 3.11" in classifiers
    assert "Programming Language :: Python :: 3.12" in classifiers
    assert "Programming Language :: Python :: 3.13" in classifiers
    assert "Operating System :: OS Independent" in classifiers
    assert "Topic :: Security :: Cryptography" in classifiers

    urls = project.get("urls", {})
    expected_urls = [
        "Homepage",
        "Documentation",
        "Repository",
        "Issues",
        "Changelog",
        "Security",
        "Parent-Org",
        "Umbrella",
    ]
    for url_key in expected_urls:
        assert url_key in urls, f"pyproject.toml [project.urls] missing '{url_key}'"
        assert urls[url_key].startswith("https://"), f"URL for '{url_key}' must start with https://"


def test_security_policy_and_offline_invariants():
    """Verify SECURITY.md exists with bilingual policies, security contacts, and invariants."""
    sec_path = REPO_ROOT / "SECURITY.md"
    assert sec_path.is_file(), "SECURITY.md is missing"
    content = sec_path.read_text(encoding="utf-8")

    assert "Security Policy" in content
    assert "Sicherheitsrichtlinie" in content
    repo = "https://github.com/open201miles/201miles-delegation-authority"
    assert content.count(f"{repo}/security/advisories/new") == 2
    assert content.count(f"{repo}/issues/new?title=Security%20contact%20request") == 2
    assert "no monitored security mailbox" in content
    coc = (REPO_ROOT / "CODE_OF_CONDUCT.md").read_text(encoding="utf-8")
    assert f"{repo}/issues/new?title=Conduct%20contact%20request" in coc
    for doc_name in ("SECURITY.md", "CODE_OF_CONDUCT.md", "README.md", "README_de.md"):
        doc = (REPO_ROOT / doc_name).read_text(encoding="utf-8")
        for dead in ("@ellmos.ai", "@open-bricks.org", "@lukasgeiger.com"):
            assert dead not in doc, f"{doc_name} names dead address {dead}"
    assert "Local-First" in content
    assert "Zero-Egress" in content
    assert "KeyCustody" in content
    assert "advisories" in content


def test_security_supported_versions_and_sla():
    """Verify SECURITY.md includes supported versions matrix and 48-hour SLA."""
    sec_path = REPO_ROOT / "SECURITY.md"
    assert sec_path.is_file(), "SECURITY.md is missing"
    content = sec_path.read_text(encoding="utf-8")

    assert "Supported Versions" in content
    assert "Unterstützte Versionen" in content
    assert "0.2.x" in content
    assert "48 hours" in content
    assert "48 Stunden" in content


def test_ci_workflow_integrity():
    """Verify CI workflow matrix covers Ubuntu, Windows, macOS and Python 3.11-3.13."""
    ci_path = REPO_ROOT / ".github" / "workflows" / "ci.yml"
    assert ci_path.is_file(), "ci.yml is missing"
    content = ci_path.read_text(encoding="utf-8")

    assert "ubuntu-latest" in content
    assert "windows-latest" in content
    assert "macos-latest" in content
    assert '"3.11"' in content
    assert '"3.12"' in content
    assert '"3.13"' in content
    assert "pytest" in content
    assert "ruff check" in content


def test_ci_concurrency_configured():
    """Verify CI workflow has concurrency control with cancel-in-progress."""
    ci_path = REPO_ROOT / ".github" / "workflows" / "ci.yml"
    assert ci_path.is_file(), "ci.yml is missing"
    content = ci_path.read_text(encoding="utf-8")

    assert "concurrency:" in content
    assert "cancel-in-progress: true" in content


def test_gitignore_hygiene_patterns():
    """Verify .gitignore contains sync-conflict, lockfile, and coverage patterns."""
    gitignore_path = REPO_ROOT / ".gitignore"
    assert gitignore_path.is_file(), ".gitignore is missing"
    content = gitignore_path.read_text(encoding="utf-8")

    assert "*.sync-conflict-*" in content
    assert "*.conflict" in content
    assert "LOCK*.txt" in content
    assert ".coverage" in content
    assert "htmlcov/" in content


def test_quick_navigation_18_points_parity():
    """Verify that both READMEs have exactly 18 navigation points with dual anchors."""
    readme_en = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
    readme_de = (REPO_ROOT / "README_de.md").read_text(encoding="utf-8")

    en_headings = [line.strip() for line in readme_en.splitlines() if line.startswith("## ")]
    de_headings = [line.strip() for line in readme_de.splitlines() if line.startswith("## ")]

    assert len(en_headings) == 18, f"Expected 18 EN headings, got {len(en_headings)}"
    assert len(de_headings) == 18, f"Expected 18 DE headings, got {len(de_headings)}"

    for doc_name, doc_text in [("README.md", readme_en), ("README_de.md", readme_de)]:
        for i in range(1, 19):
            num_str = f"{i:02d}"
            assert f"- [{i}. " in doc_text, f"{doc_name} missing navigation point {i}"
            assert f"#sec-{num_str}" in doc_text, (
                f"{doc_name} missing navigation anchor target #sec-{num_str}"
            )
            assert f'<a id="sec-{num_str}"></a>' in doc_text, (
                f'{doc_name} missing section anchor tag <a id="sec-{num_str}"></a>'
            )


def test_governance_invariants_10_points_matrix():
    """Verify that both READMEs document all 10 governance & runtime invariants."""
    readme_en = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
    readme_de = (REPO_ROOT / "README_de.md").read_text(encoding="utf-8")

    en_invariants = [
        "100% Local-First & Zero-Egress",
        "Unprivileged Mode (Non-Elevation)",
        "Isolated KeyCustody Separation",
        "Disjoint Cryptographic Roles",
        "Exact Receipt Binding",
        "Authenticated Receipt Metadata",
        "Bounded & Path-Safe CLI Inputs",
        "Non-Activating Receipts Default",
        "External Single-Use Consumption",
        "Cross-Platform Operating Parity",
    ]
    for inv in en_invariants:
        assert inv in readme_en, f"README.md missing invariant: {inv}"

    de_invariants = [
        "100% Local-First & Zero-Egress",
        "Unprivilegierter Modus (Non-Elevation)",
        "Isolierte KeyCustody-Trennung",
        "Disjunkte kryptographische Rollen",
        "Exakte Receipt-Bindung",
        "Authentifizierte Receipt-Metadaten",
        "Begrenzte & pfadsichere CLI-Eingaben",
        "Nicht-aktivierende Receipts als Standard",
        "Externer Einmal-Verbrauchs-Ledger",
        "Plattformübergreifende Betriebsparität",
    ]
    for inv in de_invariants:
        assert inv in readme_de, f"README_de.md missing invariant: {inv}"


def test_security_sla_triage_and_open_bricks_contact():
    """Verify SECURITY.md states the 48h / 5-business-day targets as best-effort."""
    sec_path = REPO_ROOT / "SECURITY.md"
    content = sec_path.read_text(encoding="utf-8")

    assert "5 business days" in content
    assert "5 Werktagen" in content
    assert "5-business-day triage target" in content
    assert "5-Werktage-Triage-Ziel" in content
    assert "not a contractual guarantee" in content


def test_ci_bytecode_compilation_gate():
    """Verify CI workflow executes bytecode compilation on src and tests."""
    ci_path = REPO_ROOT / ".github" / "workflows" / "ci.yml"
    content = ci_path.read_text(encoding="utf-8")

    assert "python -m compileall -q src tests" in content


def test_extended_gitignore_patterns():
    """Verify .gitignore includes multi-agent locks, sync conflicts, and packaging patterns."""
    gitignore_path = REPO_ROOT / ".gitignore"
    content = gitignore_path.read_text(encoding="utf-8")

    assert "*-conflict-*" in content
    assert "*.sync-temp-*" in content
    assert "LOCK.*" in content
    assert ".wheel-smoke/" in content
    assert "wheelhouse/" in content


def test_pytest_configuration_and_flags():
    """Verify pyproject.toml configures standardized pytest runner flags."""
    pyproject_path = REPO_ROOT / "pyproject.toml"
    with pyproject_path.open("rb") as f:
        data = tomllib.load(f)

    pytest_opts = data.get("tool", {}).get("pytest", {}).get("ini_options", {})
    assert pytest_opts.get("testpaths") == ["tests"]
    assert "-ra -v" in pytest_opts.get("addopts", "")


def test_ci_workflow_pytest_flags():
    """Verify CI workflow executes pytest with standardized flags."""
    ci_path = REPO_ROOT / ".github" / "workflows" / "ci.yml"
    content = ci_path.read_text(encoding="utf-8")

    assert "python -m pytest -ra -v" in content


def test_gitignore_multihost_and_lock_patterns():
    """Verify .gitignore contains multi-host sync and lock protection patterns."""
    gitignore_path = REPO_ROOT / ".gitignore"
    content = gitignore_path.read_text(encoding="utf-8")

    assert "* (kopie)*" in content
    assert "* (copy)*" in content
    assert "LOCK.permissions.json" in content
    assert "uv.lock" in content
    assert ".coverage.*" in content


def test_changelog_recent_pfad_a_entry():
    """Verify CHANGELOG.md contains 0.2.2 release entry documenting technical hygiene."""
    changelog_path = REPO_ROOT / "CHANGELOG.md"
    content = changelog_path.read_text(encoding="utf-8")

    assert "## [0.2.2] - 2026-09-11" in content
    assert 'addopts = "-ra -v"' in content


def test_target_personas_bilingual_sections():
    """Verify that both READMEs contain Section 15 and the 4 target personas."""
    readme_en = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
    readme_de = (REPO_ROOT / "README_de.md").read_text(encoding="utf-8")

    assert "## Target Personas & Discoverability" in readme_en
    assert "## Zielgruppen & Auffindbarkeit" in readme_de

    personas_en = [
        "Autonomous Multi-Agent Swarm Orchestrators",
        "Enterprise AI Security & Compliance Officers",
        "Local-First Tool & MCP Server Developers",
        "Autonomous Pipeline & CI/CD Integrators",
    ]
    for persona in personas_en:
        assert persona in readme_en, f"README.md missing persona: {persona}"

    personas_de = [
        "Autonome Multi-Agenten- & Swarm-Architekten",
        "Enterprise AI Security & Compliance Officers",
        "Local-First Tool- & MCP-Server-Entwickler",
        "DevOps- & CI/CD-Automations-Ingenieure",
    ]
    for persona in personas_de:
        assert persona in readme_de, f"README_de.md missing persona: {persona}"


def test_third_party_licenses_audit_and_transparency():
    """Verify THIRD_PARTY_LICENSES.md and Section 16 in READMEs."""
    tpl_path = REPO_ROOT / "THIRD_PARTY_LICENSES.md"
    assert tpl_path.is_file(), "THIRD_PARTY_LICENSES.md is missing"

    content = tpl_path.read_text(encoding="utf-8")
    assert "100% Permissive Open Source" in content
    assert "Zero Copyleft" in content
    assert "cryptography" in content
    assert "cffi" in content
    assert "pycparser" in content
    assert "pytest" in content
    assert "ruff" in content
    assert "INV-LOCAL-01" in content
    assert "INV-PLATFORM-10" in content

    readme_en = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
    readme_de = (REPO_ROOT / "README_de.md").read_text(encoding="utf-8")

    assert "## Third-Party Licenses & Transparency" in readme_en
    assert "## Drittanbieter-Lizenzen & Transparenz" in readme_de


def test_pep621_extended_project_urls():
    """Verify pyproject.toml [project.urls] includes extended discoverability URLs."""
    pyproject_path = REPO_ROOT / "pyproject.toml"
    content = pyproject_path.read_text(encoding="utf-8")

    expected_tpl = (
        '"Third-Party Licenses" = "https://github.com/open201miles/'
        '201miles-delegation-authority/blob/main/THIRD_PARTY_LICENSES.md"'
    )
    expected_llm = (
        '"LLM Ready" = "https://github.com/open201miles/'
        '201miles-delegation-authority/blob/main/llms.txt"'
    )
    expected_bugs = (
        '"Bug Tracker" = "https://github.com/open201miles/201miles-delegation-authority/issues"'
    )
    assert expected_tpl in content
    assert expected_llm in content
    assert expected_bugs in content


def test_changelog_recent_pfad_b_entry():
    """Verify CHANGELOG.md contains 0.2.3 release entry documenting Pfad B discoverability."""
    changelog_path = REPO_ROOT / "CHANGELOG.md"
    content = changelog_path.read_text(encoding="utf-8")

    assert "## [0.2.3] - 2026-09-12" in content
    assert "16-point Quick Navigation" in content
    assert "Target Personas & Discoverability" in content
    assert "THIRD_PARTY_LICENSES.md" in content


def test_pep621_license_files_and_pytest_hardening():
    """Verify pyproject.toml PEP 621 license-files and pytest runner configuration."""
    pyproject_path = REPO_ROOT / "pyproject.toml"
    with pyproject_path.open("rb") as f:
        data = tomllib.load(f)

    project = data.get("project", {})
    assert project.get("license-files") == [
        "LICENSE",
        "NOTICE",
        "THIRD_PARTY_LICENSES.md",
    ]

    pytest_opts = data.get("tool", {}).get("pytest", {}).get("ini_options", {})
    assert pytest_opts.get("minversion") == "7.0"
    assert "--basetemp=.pytest_tmp" in pytest_opts.get("addopts", "")
    norecursedirs = pytest_opts.get("norecursedirs", [])
    for dirname in [".git", ".pytest_cache", "__pycache__", "build", "dist", ".venv"]:
        assert dirname in norecursedirs, f"norecursedirs missing: {dirname}"


def test_ci_workflow_guardrails():
    """Verify CI workflow executes with hardened timeouts, least privilege, and concurrency."""
    ci_path = REPO_ROOT / ".github" / "workflows" / "ci.yml"
    content = ci_path.read_text(encoding="utf-8")

    assert "timeout-minutes: 15" in content
    assert "permissions:\n  contents: read" in content
    assert "cancel-in-progress: true" in content


def test_gitignore_canonical_locks_and_multihost_defense():
    """Verify .gitignore contains canonical lock system and multi-host defense patterns."""
    gitignore_path = REPO_ROOT / ".gitignore"
    content = gitignore_path.read_text(encoding="utf-8")

    for pattern in [
        "LOCK.user.*",
        "LOCK.until.*",
        "LOCK.condition.*",
        ".automation-lock",
        "!package-lock.json",
        "*conflicted copy*",
        ".hypothesis/",
        ".turbo/",
        ".nyc_output/",
        ".mypy_cache/",
        ".tox/",
    ]:
        assert pattern in content, f".gitignore missing hardened pattern: {pattern}"


def test_third_party_licenses_audit_recency_024():
    """Verify THIRD_PARTY_LICENSES.md reflects 0.2.4 audit recency and zero copyleft."""
    license_doc = REPO_ROOT / "THIRD_PARTY_LICENSES.md"
    content = license_doc.read_text(encoding="utf-8")

    assert "**Version:** `0.2.4`" in content
    assert "**Audit Date:** `2026-09-22`" in content
    assert "Zero Copyleft" in content
    assert "Zero-Egress" in content


def test_changelog_recent_pfad_a_024_entry():
    """Verify CHANGELOG.md documents 0.2.4 Pfad A technical hygiene release."""
    changelog_path = REPO_ROOT / "CHANGELOG.md"
    content = changelog_path.read_text(encoding="utf-8")

    assert "## [0.2.4] - 2026-09-20" in content
    assert "license-files" in content
    assert "norecursedirs" in content
    assert "15 minutes" in content


def test_canonical_root_notice_attribution():
    """Verify root NOTICE file exists with copyright, open-bricks umbrella, and license pointer."""
    notice_path = REPO_ROOT / "NOTICE"
    assert notice_path.is_file(), "Root NOTICE file is missing"
    content = notice_path.read_text(encoding="utf-8")

    assert "Copyright (c) 2026 Lukas Geiger" in content
    assert "open201miles" in content
    assert "open-bricks" in content
    assert "MIT License" in content
    assert "THIRD_PARTY_LICENSES.md" in content

    # Check that pyproject.toml [project.urls] links Notice
    pyproject_path = REPO_ROOT / "pyproject.toml"
    with pyproject_path.open("rb") as f:
        data = tomllib.load(f)
    urls = data.get("project", {}).get("urls", {})
    assert "Notice" in urls
    assert urls["Notice"].endswith("/NOTICE")


def test_pep621_keywords_saturation_20_of_20():
    """Verify pyproject.toml has 20 saturated keywords matching repository topics."""
    pyproject_path = REPO_ROOT / "pyproject.toml"
    with pyproject_path.open("rb") as f:
        data = tomllib.load(f)

    keywords = data.get("project", {}).get("keywords", [])
    assert len(keywords) == 20, f"Expected 20 keywords, got {len(keywords)}"
    for required_kw in [
        "access-control",
        "agent-framework",
        "authorization",
        "cryptography",
        "delegation",
        "developer-tools",
        "ed25519",
        "201miles",
        "open201miles",
        "fail-closed",
        "governance",
        "local-first",
        "offline-first",
        "open-bricks",
        "python",
        "security",
        "signing-contracts",
        "verification",
        "zero-egress",
        "zero-trust",
    ]:
        assert required_kw in keywords, f"Missing keyword: {required_kw}"


def test_comparative_matrix_vs_alternatives_bilingual():
    """Verify Section 6 comparative matrix across 10 dimensions in both READMEs."""
    readme_en = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
    readme_de = (REPO_ROOT / "README_de.md").read_text(encoding="utf-8")

    assert "## Comparative Matrix vs. Alternatives" in readme_en
    assert "## Vergleichsmatrix gegenüber Alternativen" in readme_de

    for doc in [readme_en, readme_de]:
        assert "Cloud-IAM" in doc or "Cloud IAM" in doc
        assert "OAuth 2.0" in doc
        assert "SPIFFE" in doc
        assert "INV-LOCAL-01" in doc
        assert "INV-RECEIPT-05" in doc
        assert "INV-DISJOINT-04" in doc
        assert "INV-UNPRIV-02" in doc
        assert "INV-PLATFORM-10" in doc


def test_statutory_notice_521_bgb_bilingual():
    """Verify Section 18 statutory notice (§ 521 BGB) and SLA in both READMEs."""
    readme_en = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
    readme_de = (REPO_ROOT / "README_de.md").read_text(encoding="utf-8")

    assert "## Statutory Notice (§ 521 BGB) & Liability Disclaimer" in readme_en
    assert "## Gesetzlicher Hinweis (§ 521 BGB) & Haftungsausschluss" in readme_de

    assert "§ 521 BGB" in readme_en
    assert "§ 521 BGB" in readme_de
    assert "48-hour" in readme_en or "48-Hour" in readme_en or "48h" in readme_en
    assert "48-Stunden" in readme_de or "48h" in readme_de


def test_level1_sbom_invariant_matrix_third_party_licenses():
    """Verify Level 1 SBOM invariant cross-reference matrix in THIRD_PARTY_LICENSES.md."""
    tpl_path = REPO_ROOT / "THIRD_PARTY_LICENSES.md"
    content = tpl_path.read_text(encoding="utf-8")

    assert "Level 1 SBOM Invariant Cross-Reference Matrix" in content
    assert "RunAsInvoker" in content
    assert "Canonical Root NOTICE Attribution Reference" in content
    inv_tags = [
        "INV-LOCAL-01",
        "INV-UNPRIV-02",
        "INV-CUSTODY-03",
        "INV-DISJOINT-04",
        "INV-RECEIPT-05",
        "INV-METADATA-06",
        "INV-BOUNDED-07",
        "INV-DEFAULT-08",
        "INV-LEDGER-09",
        "INV-SLA-10",
    ]
    for inv_tag in inv_tags:
        assert inv_tag in content, f"THIRD_PARTY_LICENSES.md missing invariant tag: {inv_tag}"


def test_pfad_b_changelog_20260922():
    """Verify CHANGELOG.md [Unreleased] records 2026-09-22 Pfad B audit."""
    changelog_path = REPO_ROOT / "CHANGELOG.md"
    changelog_content = changelog_path.read_text(encoding="utf-8")
    assert "## [Unreleased]" in changelog_content
    assert "18-point Quick Navigation architecture" in changelog_content
    assert "Comparative Matrix vs. Alternatives" in changelog_content
    assert "§ 521 BGB" in changelog_content
