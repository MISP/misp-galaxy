import json
import subprocess
import sys
from io import BytesIO
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import HTTPSHandler
from urllib.response import addinfourl

import pytest

ROOT = Path(__file__).resolve().parents[1]
FILENAME = "dettect-data-source.json"
WEB = "Web [DeTT&CT data source]"
DNS = "Internal DNS [DeTT&CT data source]"
NETWORK = "Network Traffic Content"


def run(output, rows, check=True):
    snapshot = output / "dettect_data_sources.json"
    snapshot.write_text(json.dumps(rows))
    return subprocess.run(
        [sys.executable, str(ROOT / "tools/gen_dettect.py"), "--input", str(snapshot), "--output-dir", str(output)],
        cwd=output, capture_output=True, text=True, check=check,
    )


def test_mapping_redirect_is_not_followed(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT))
    from tools import gen_dettect

    calls = []

    def redirect(handler, request):
        calls.append(request.full_url)
        response = addinfourl(BytesIO(), {"location": "https://example.org/"}, request.full_url, 302)
        response.msg = "Found"
        return response

    monkeypatch.setattr(HTTPSHandler, "https_open", redirect)
    with pytest.raises(HTTPError) as error:
        gen_dettect.download_mapping()
    assert error.value.code == 302
    assert calls == [gen_dettect.DOWNLOAD]


def test_offline_update(tmp_path):
    rows = [
        {"technique_id": "T1003", "dettect_data_sources": [NETWORK]},
        {"technique_id": "T1572", "dettect_data_sources": [WEB, DNS, NETWORK]},
        {"technique_id": "T1071.001", "dettect_data_sources": [WEB]},
    ]
    run(tmp_path, rows)
    cluster = tmp_path / "clusters" / FILENAME
    galaxy = tmp_path / "galaxies" / FILENAME
    before = cluster.read_bytes()
    sources = {v["value"]: v for v in json.loads(before)["values"]}
    assert set(sources) == {"Web", "Internal DNS"}
    assert sources["Web"]["meta"]["mitre_attack_id"] == ["T1071.001", "T1572"]
    assert sources["Internal DNS"]["meta"]["mitre_attack_id"] == ["T1572"]

    run(tmp_path, rows[::-1] + rows)
    assert cluster.read_bytes() == before
    run(tmp_path, rows[1:2])
    updated = json.loads(cluster.read_bytes())
    assert updated["version"] == 2
    assert json.loads(galaxy.read_bytes())["version"] == 1
    assert {v["value"]: v["uuid"] for v in updated["values"]} == {k: v["uuid"] for k, v in sources.items()}
    for value in updated["values"]:
        assert value["meta"]["mitre_attack_id"] == ["T1572"]


@pytest.mark.parametrize("rows", [
    {},
    [],
    [{"technique_id": "T1003", "dettect_data_sources": [NETWORK]}],
    [{"technique_id": "T1572", "dettect_data_sources": WEB}],
    [{"technique_id": "T1572", "dettect_data_sources": ["unknown"]}],
    [{"technique_id": "T9999.999", "dettect_data_sources": [WEB]}],
])
def test_bad_update_preserves_cluster(tmp_path, rows):
    run(tmp_path, [{"technique_id": "T1572", "dettect_data_sources": [WEB]}])
    cluster = tmp_path / "clusters" / FILENAME
    before = cluster.read_bytes()
    assert run(tmp_path, rows, check=False).returncode != 0
    assert cluster.read_bytes() == before


def test_published_relationships():
    def targets(filename):
        data = json.loads((ROOT / "clusters" / filename).read_bytes())
        return {v["meta"]["external_id"]: v["uuid"] for v in data["values"] if not v.get("revoked")}

    techniques = targets("mitre-attack-pattern.json")
    component = targets("mitre-data-component.json")["DC0085"]
    data = json.loads((ROOT / "clusters" / FILENAME).read_bytes())
    for source in data["values"]:
        ids = source["meta"]["mitre_attack_id"]
        assert ids == sorted(set(ids))
        expected = [{"dest-uuid": techniques[tid], "type": "detects"} for tid in ids]
        if source["value"] in {"Web", "Email", "Internal DNS", "DHCP"}:
            expected.append({"dest-uuid": component, "type": "related-to"})
        assert source["related"] == expected
