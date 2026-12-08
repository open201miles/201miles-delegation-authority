import json
import re
from pathlib import Path

try:
    import tomllib
except ModuleNotFoundError:
    import tomli as tomllib

ROOT = Path(__file__).resolve().parents[1]


def test_release_support_files_and_ci_exist():
    expected = {
        "CODE_OF_CONDUCT.md",
        "CONTRIBUTING.md",
        "RELEASE_GATE.md",
        "THIRD_PARTY_LICENSES.md",
        ".github/dependabot.yml",
        ".github/workflows/ci.yml",
        ".github/workflows/codeql.yml",
    }
    assert all((ROOT / relative).is_file() for relative in expected)


def test_manifest_version_matches_project():
    with (ROOT / "pyproject.toml").open("rb") as stream:
        version = tomllib.load(stream)["project"]["version"]
    assert version == "0.2.4"


def test_workflow_actions_are_immutable_and_permissions_are_read_only():
    workflow_root = ROOT / ".github" / "workflows"
    workflows = [path.read_text(encoding="utf-8") for path in workflow_root.glob("*.yml")]
    assert workflows
    for content in workflows:
        assert re.search(r"permissions:\s*\n\s+contents: read", content)
        for reference in re.findall(r"uses:\s*([^\s#]+)", content):
            assert re.search(r"@[0-9a-f]{40}$", reference), reference


def test_bilingual_document_structure_stays_paired():
    english = (ROOT / "README.md").read_text(encoding="utf-8")
    german = (ROOT / "README_de.md").read_text(encoding="utf-8")
    assert len(re.findall(r"^## ", english, flags=re.MULTILINE)) == len(
        re.findall(r"^## ", german, flags=re.MULTILINE)
    )
    assert english.count("```mermaid") == german.count("```mermaid") == 2
    assert re.findall(r"```powershell\r?\n(.*?)```", english, flags=re.DOTALL) == re.findall(
        r"```powershell\r?\n(.*?)```", german, flags=re.DOTALL
    )

    def normalized_mermaid(document: str) -> list[str]:
        blocks = re.findall(r"```mermaid\r?\n(.*?)```", document, flags=re.DOTALL)
        assert len(blocks) == 2
        normalized_blocks = []
        for block in blocks:
            topology = re.sub(r'\["[^"]*"\]', '["<label>"]', block)
            topology = re.sub(r"\|[^|\r\n]+\|", "|<label>|", topology)
            topology = re.sub(r"(?m)^(\s*)subgraph .+$", r"\1subgraph <label>", topology)
            topology = re.sub(r"(?m)^(\s*actor\s+\w+\s+as\s+).+$", r"\1<label>", topology)
            topology = re.sub(r"(?m)^(\s*participant\s+\w+\s+as\s+).+$", r"\1<label>", topology)
            topology = re.sub(
                r"(?m)^(\s*Note (?:over|left of|right of) [^:]+:).+$", r"\1 <label>", topology
            )
            topology = re.sub(r"(?m)(->>|-->>)(.+?):.+$", r"\1\2: <msg>", topology)
            normalized_blocks.append(topology)
        return normalized_blocks

    assert normalized_mermaid(english) == normalized_mermaid(german)
    assert "Schlüssel" in german and "für" in german and "über" in german


def test_key_id_schemas_are_path_free():
    activation = json.loads(
        (ROOT / "schemas" / "provider-consumer-activation.v1.schema.json").read_text(
            encoding="utf-8"
        )
    )
    trust = json.loads(
        (ROOT / "schemas" / "delegation-authority-trust.v1.schema.json").read_text(encoding="utf-8")
    )
    expected = "^[a-z0-9][a-z0-9._-]{1,127}$"
    assert activation["$defs"]["keyId"]["pattern"] == expected
    assert trust["$defs"]["keyId"]["pattern"] == expected


def test_release_gate_is_public_ready():
    gate = (ROOT / "RELEASE_GATE.md").read_text(encoding="utf-8")
    assert "READY — Public Release" in gate
    assert "open201miles/201miles-delegation-authority" in gate
