import json
from pathlib import Path
import shutil
import subprocess
import sys

import pytest

from tools.generator_output import write_output


def test_output_preserves_identity_and_increases_version_only_on_change(tmp_path):
    target = tmp_path / "data.json"
    document = {"version": 5, "uuid": "old", "values": ["a"]}
    write_output(target, document)
    write_output(target, dict(document, version=1))
    assert json.loads(target.read_text()) == document
    for changes in ({"values": []}, {"uuid": "new"}):
        with pytest.raises(ValueError):
            write_output(target, dict(document, **changes))
        assert json.loads(target.read_text()) == document
    write_output(target, dict(document, values=["a", "b"], version=1))
    assert json.loads(target.read_text())["version"] == 6


def test_naics_output_is_relative_to_generator(tmp_path):
    tools = tmp_path / "checkout/tools"
    tools.mkdir(parents=True)
    (tools.parent / "clusters").mkdir()
    for name in ["generate_naics_clusters.py", "generator_output.py"]:
        shutil.copy(Path(__file__).resolve().parents[1] / "tools" / name, tools)
    (tmp_path / "naics.csv").write_text("11,Agriculture\n111,Crop production\n")
    subprocess.run([sys.executable, tools / "generate_naics_clusters.py"], cwd=tmp_path, check=True)
    entries = json.loads((tools.parent / "clusters/naics.json").read_text())["values"]
    assert entries[1]["related"][0]["dest-uuid"] == entries[0]["uuid"]
