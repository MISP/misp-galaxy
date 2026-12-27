import json
import os
from pathlib import Path
import shutil
import subprocess

import pytest


@pytest.mark.parametrize("response", ["http-error", "{}", '{"values":[]}', "bad-entry", "valid"])
def test_fetch_stages_before_replacing_cluster(tmp_path, response):
    root = Path(__file__).resolve().parents[1]
    tools = tmp_path / "tools"
    tools.mkdir()
    for name in ("fetch_malpedia.sh", "del_duplicate_refs.py", "del_duplicate_uuids.py",
                 "del_duplicate_value.py", "del_empty.py"):
        shutil.copy(root / "tools" / name, tools)
    shutil.copy(root / "schema_clusters.json", tmp_path)
    target = tmp_path / "clusters/malpedia.json"
    target.parent.mkdir()
    cluster = json.loads((root / "clusters/malpedia.json").read_text())
    cluster["values"] = cluster["values"][:1]
    target.write_text(json.dumps(cluster))
    original = target.read_bytes()
    cluster["version"] += 1
    if response == "bad-entry":
        cluster["values"] = [{}]
    payload = json.dumps(cluster) if response in ("valid", "bad-entry") else response
    (tmp_path / "response").write_text(payload)
    curl = tools / "curl"
    curl.write_text("""#!/bin/bash
set -eu
cat >/dev/null
if grep -q '^http-error' ../response; then exit 22; fi
cp ../response "${!#}"
""")
    curl.chmod(0o755)
    env = dict(os.environ, PATH=f"{tools}:{os.environ['PATH']}", MALPEDIA_API_TOKEN="test-only")
    result = subprocess.run(["bash", tools / "fetch_malpedia.sh"], cwd=tmp_path, env=env)
    if response == "valid":
        assert result.returncode == 0
        assert json.loads(target.read_text())["version"] == cluster["version"]
    else:
        assert result.returncode != 0
        assert target.read_bytes() == original
    assert list(target.parent.iterdir()) == [target]
