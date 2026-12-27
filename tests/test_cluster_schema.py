import json
from pathlib import Path

import jsonschema
import pytest

SCHEMA = json.loads((Path(__file__).resolve().parents[1] / "schema_clusters.json").read_text())
VALUE_SCHEMA = SCHEMA["properties"]["values"]["items"]


def test_vulnerabilities_exploited_is_optional():
    jsonschema.validate({"value": "Example", "meta": {"custom": "kept"}}, VALUE_SCHEMA)


def test_vulnerabilities_exploited_accepts_variable_length_cve_ids():
    meta = {"vulnerabilities-exploited": ["CVE-2001-0001", "CVE-2024-12345"]}
    jsonschema.validate({"value": "Example", "meta": meta}, VALUE_SCHEMA)


@pytest.mark.parametrize("invalid", [
    "CVE-2024-1234",
    [],
    ["CVE-2024-1234", "CVE-2024-1234"],
    ["CVE-2024-1234", 1234],
    ["CVE-202-1234"],
    ["CVE-2024-123"],
    ["cve-2024-1234"],
    ["CVE-2024-1234 extra"],
    ["CVE-2024-1234\n"],
])
def test_vulnerabilities_exploited_rejects_invalid_values(invalid):
    meta = {"vulnerabilities-exploited": invalid}
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate({"value": "Example", "meta": meta}, VALUE_SCHEMA)
