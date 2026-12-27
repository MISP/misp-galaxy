from contextlib import nullcontext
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


def test_motif_preserves_phase_order_and_skips_procedure_rows(tmp_path, monkeypatch):
    import runpy
    from unittest.mock import Mock

    tools = tmp_path / "tools"
    tools.mkdir()
    for name in ["gen_gsma_motif.py", "generator_output.py"]:
        shutil.copy(Path(__file__).resolve().parents[1] / "tools" / name, tools)
    monkeypatch.syspath_prepend(str(tools))
    (tmp_path / "clusters").mkdir()
    (tmp_path / "galaxies").mkdir()
    galaxy = tmp_path / "galaxies/gsma-motif.json"
    previous = Path(__file__).resolve().parents[1] / "galaxies/gsma-motif.json"
    shutil.copy(previous, galaxy)
    phases = json.loads(galaxy.read_bytes())["kill_chain_order"]["Techniques"]
    page = Mock()
    page.extract_text.return_value = "4.1 Techniques and Sub-techniques Definition"
    page.extract_tables.return_value = [
        [["ID", "MOS123"], ["References", "example"]],
        [["ID", "MOT123"], ["Name", "Example"], ["Description", "Description"],
         ["Procedure Examples", None], [None, None, "nested"], ["Tactic", ", ".join(reversed(phases))],
         ["References", "reference"], ["Analogous technique in other frameworks", None, "cross-reference"]],
    ]
    pdf = Mock()
    pdf.open.return_value = nullcontext(Mock(pages=[page]))
    monkeypatch.setitem(sys.modules, "pdfplumber", pdf)
    requests = Mock()
    requests.get.return_value.content = b"fixture"
    monkeypatch.setitem(sys.modules, "requests", requests)
    runpy.run_path(str(tools / "gen_gsma_motif.py"))
    assert galaxy.read_bytes() == previous.read_bytes()
    item, = json.loads((tmp_path / "clusters/gsma-motif.json").read_bytes())["values"]
    assert item["meta"]["external_id"] == "MOT123"
    assert item["meta"]["refs"][-1] == "cross-reference"
