import json
from pathlib import Path
import shutil
import subprocess
import sys


def test_only_new_unresolved_edges_fail(tmp_path):
    script = Path("tools/chk_related_integrity.py")
    (tmp_path / "tools").mkdir()
    shutil.copy(Path(__file__).resolve().parents[1] / script, tmp_path / script)
    path = tmp_path / "clusters/example file.json"
    path.parent.mkdir()
    target = tmp_path / "vocabularies/common/test.json"
    target.parent.mkdir(parents=True)
    target.write_text('{"uuid":"present"}')
    path.write_text(json.dumps({"values": [
        {"uuid": "source", "value": "actor", "related": [
            {"dest-uuid": "existing-gap"}, {"dest-uuid": "present"}
        ]}
    ]}))
    commands = [
        ["init", "-q"],
        ["add", "."],
        ["-c", "user.name=Test", "-c", "user.email=test@example.org", "commit", "-qm", "base"],
    ]
    for args in commands:
        subprocess.run(["git", *args], cwd=tmp_path, check=True)

    def check(ref):
        command = [sys.executable, script, "--baseline", ref]
        return subprocess.run(command, cwd=tmp_path, check=False).returncode

    assert check("missing") == 2
    assert check("HEAD") == 0
    target.unlink()
    assert check("HEAD") == 1
