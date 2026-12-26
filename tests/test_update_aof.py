import json
import subprocess
import sys
from pathlib import Path
from uuid import NAMESPACE_URL, UUID, uuid5

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "tools/update_aof.py"
TAGS = "https://github.com/D4-project/Plum-Antibodies/blob/main/tags/"
AGENCY = "https://www.offensive.agency"
RULE_ID = "4457f6a1-f9ca-4fd8-86c0-25fa829c7324"
OTHER_ID = "4174770c-cbd1-4913-9784-1e03bb4eed0c"


def agent(slug, tracked=True):
    return {
        "slug": slug, "name": slug.title(), "tracked": tracked, "category": "attack",
        "repository": f"https://github.com/team/{slug}", "summary": "Do not copy this text.",
        "hosts_total": 100, "default_port": 9000,
    }


def rule(directory, name, *refs, uid=RULE_ID):
    # JSON is a subset of YAML. Give the rule and file different names.
    data = {"name": name, "uuid": uid, "references": refs, "query": "not metadata"}
    (directory / "tags" / f"rule-{name}.yaml").write_text(json.dumps(data))


@pytest.fixture
def cluster(tmp_path):
    (tmp_path / "tags").mkdir()
    path = tmp_path / "aof.json"
    seed = json.loads((ROOT / "clusters/aof.json").read_text())
    seed["version"] = 7
    seed["values"] = [{
        "uuid": "ac048aef-c032-4136-9f4d-6a9c69687445", "value": "Alpha", "description": "Curated.",
        "meta": {"provider": "Publisher", "provider-type": "organization", "synonyms": ["Original"],
                 "refs": [AGENCY + "/agent/alpha", "https://example.org/report"]},
    }]
    path.write_text(json.dumps(seed))
    return path


def run(cluster, rows, *args, check=True):
    snapshot = cluster.with_name("catalog.json")
    snapshot.write_text(json.dumps({"data": rows} if isinstance(rows, list) else rows))
    return subprocess.run(
        [sys.executable, str(SCRIPT), "--cluster", str(cluster), "--catalog", str(snapshot),
         "--plum-tags", str(cluster.parent / "tags"), *args],
        cwd=cluster.parent, check=check, capture_output=True, text=True,
    )


def test_dry_run_and_repeatable_refresh(cluster, tmp_path):
    rows = [dict(agent("alpha"), name="Alpha Project"), agent("beta"), agent("gamma", False)]
    rule(tmp_path, "detector", "https://offensive.agency/agent/alpha/?source=plum")
    before = cluster.read_bytes()
    result = run(cluster, rows, "--dry-run", "--list-candidates")
    assert "Add Beta" in result.stdout and "gamma" in result.stdout
    assert cluster.read_bytes() == before

    run(cluster, rows)
    first = cluster.read_bytes()
    data = json.loads(first)
    assert data["version"] == 8
    alpha, beta = data["values"]
    assert alpha["value"] == "Alpha" and alpha["description"] == "Curated."
    assert alpha["uuid"] == json.loads(before)["values"][0]["uuid"]
    assert alpha["meta"]["provider"] == "Publisher"
    assert alpha["meta"]["synonyms"] == ["Original", "Alpha Project"]
    assert alpha["meta"]["plum-antibody"] == ["detector"]
    assert alpha["meta"]["plum-antibody-uuid"] == [RULE_ID]
    assert alpha["meta"]["refs"] == [
        AGENCY + "/agent/alpha", "https://example.org/report", TAGS + "rule-detector.yaml",
    ]
    assert UUID(beta["uuid"]) == uuid5(NAMESPACE_URL, "https://www.misp-galaxy.org/aof/entry/beta")
    assert beta["meta"]["provider"] == "team"
    assert beta["meta"]["refs"] == [AGENCY + "/agent/beta"]
    assert all(key not in first for key in (b"hosts_total", b"default_port", b"Do not copy", b"not metadata"))
    run(cluster, rows[::-1])
    assert cluster.read_bytes() == first

    run(cluster, [dict(agent("gamma", False), repository=None)], "--include", "gamma")
    data = json.loads(cluster.read_bytes())
    assert data["version"] == 9
    assert [v["value"] for v in data["values"]] == ["Alpha", "Beta", "Gamma"]
    assert data["values"][-1]["meta"]["provider"] == "Unknown"


def test_rule_rename_multiple_rules_and_owner_change(cluster, tmp_path):
    row = agent("beta", False)
    rule(tmp_path, "one", "https://github.com/Team/Beta.git")
    run(cluster, [row])
    original = json.loads(cluster.read_bytes())["values"][1]
    assert original["meta"]["plum-antibody-uuid"] == [RULE_ID]
    (tmp_path / "tags/rule-one.yaml").unlink()
    rule(tmp_path, "two", AGENCY + "/agent/beta")
    rule(tmp_path, "additional", AGENCY + "/agent/beta", uid=OTHER_ID)
    row["repository"] = "https://github.com/other/beta"
    run(cluster, [row])
    entry = json.loads(cluster.read_bytes())["values"][1]
    assert entry["uuid"] == original["uuid"]
    assert entry["meta"]["provider"] == "other"
    assert entry["meta"]["plum-antibody"] == ["additional", "two"]
    assert entry["meta"]["plum-antibody-uuid"] == [OTHER_ID, RULE_ID]
    assert entry["meta"]["refs"] == [
        AGENCY + "/agent/beta", TAGS + "rule-additional.yaml", TAGS + "rule-two.yaml",
    ]
    before = cluster.read_bytes()
    (tmp_path / "tags/rule-two.yaml").unlink()
    assert RULE_ID in run(cluster, [row]).stderr
    assert before == cluster.read_bytes()


def test_explicit_fork_wins_over_repo_and_names(cluster, tmp_path):
    data = json.loads(cluster.read_bytes())
    data["values"][0]["meta"]["refs"][0] = AGENCY + "/cluster/alpha"
    cluster.write_text(json.dumps(data))
    rule(tmp_path, "beta", AGENCY + "/cluster/alpha", "https://github.com/team/beta")
    rule(tmp_path, "alpha", "https://example.org/agent/alpha", uid=OTHER_ID)
    run(cluster, [agent("beta")])
    fork, beta = json.loads(cluster.read_bytes())["values"]
    assert fork["meta"]["plum-antibody"] == ["beta"]
    assert "plum-antibody" not in beta["meta"]


@pytest.mark.parametrize("case", ["collision", "ambiguous", "duplicate", "incomplete", "invalid-yaml", "invalid-uuid"])
def test_errors_leave_cluster_untouched(case, cluster, tmp_path):
    before = cluster.read_bytes()
    rows = [agent("alpha"), agent("beta")]
    rule(tmp_path, "one", AGENCY + "/agent/alpha")
    if case == "collision":
        rows[1]["name"] = "original"
    elif case == "ambiguous":
        rule(tmp_path, "one", AGENCY + "/agent/alpha", AGENCY + "/agent/beta")
    elif case == "duplicate":
        rule(tmp_path, "two", AGENCY + "/agent/beta")
    elif case == "incomplete":
        rows = {"meta": {"total": 5}, "data": rows}
    elif case == "invalid-yaml":
        (tmp_path / "tags/invalid.yaml").write_text("[")
    else:
        rule(tmp_path, "one", AGENCY + "/agent/alpha", uid="invalid")
    result = run(cluster, rows, check=False)
    assert result.returncode == 2 and "error:" in result.stderr
    assert cluster.read_bytes() == before


def test_default_sources_refresh_readme_once(cluster, tmp_path, monkeypatch):
    import io
    import tarfile

    monkeypatch.syspath_prepend(str(ROOT))
    from tools import update_aof

    archive = io.BytesIO()
    with tarfile.open(fileobj=archive, mode="w:gz") as tar:
        for folder in ("tags", "docs", "tags/retired"):
            member = tarfile.TarInfo(f"Plum-Antibodies-main/{folder}/example.yaml")
            content = f"name: example\nuuid: {RULE_ID}\nreferences:\n  - {AGENCY}/agent/beta\n".encode()
            member.size = len(content)
            tar.addfile(member, io.BytesIO(content))
    sources = {
        update_aof.ARCHIVE: archive.getvalue(),
        update_aof.CATALOG: json.dumps({"data": [agent("beta", False)]}).encode(),
    }
    monkeypatch.setattr(update_aof, "download", sources.__getitem__)
    monkeypatch.setattr(update_aof, "CLUSTER", cluster)
    monkeypatch.setattr(sys, "argv", [str(SCRIPT)])
    commands = []
    monkeypatch.setattr(subprocess, "run", lambda command, **kwargs: commands.append(command))
    update_aof.main()
    update_aof.main()
    data = json.loads(cluster.read_bytes())
    assert len(data["values"]) == 2 and data["version"] == 8
    assert data["values"][1]["meta"]["plum-antibody"] == ["example"]
    assert commands == [[sys.executable, "update_README_with_index.py"]]
    assert not (tmp_path / "Plum-Antibodies-main").exists()
