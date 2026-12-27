import json
from pathlib import Path
import shutil
import subprocess
import sys


def test_version_check_compares_against_requested_revision(tmp_path):
    script = Path("tools/chk_version_bump.py")
    (tmp_path / "tools").mkdir()
    shutil.copy(Path(__file__).resolve().parents[1] / script, tmp_path / script)
    path = tmp_path / "clusters/example file.json"
    path.parent.mkdir()
    path.write_text('{"name":"old","version":2}')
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

    assert check("missing") != 0
    for name, version, status in [("old", 2, 0), ("old", 1, 1), ("new", 2, 1), ("new", 3, 0)]:
        path.write_text(json.dumps({"version": version, "name": name}, indent=2))
        assert check("HEAD") == status
