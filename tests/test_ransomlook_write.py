import json
from pathlib import Path
import runpy
import shutil
import sys
from unittest.mock import Mock

import pytest


def test_ransomlook_write_is_atomic(tmp_path, monkeypatch):
    script = Path("tools/ransomware/ransomlook_update.py")
    target = tmp_path / "clusters/ransomware.json"
    target.parent.mkdir()
    (tmp_path / script).parent.mkdir(parents=True)
    shutil.copy(Path(__file__).resolve().parents[1] / script, tmp_path / script)
    original = b'{"version":1,"values":[]}'
    target.write_bytes(original)
    requests = Mock()
    requests.get.return_value.json.side_effect = [["Example"], [{"meta": "Résumé"}]] * 2
    monkeypatch.setitem(sys.modules, "requests", requests)

    with monkeypatch.context() as patch:
        patch.setattr(json, "dump", Mock(side_effect=OSError("disk full")))
        with pytest.raises(OSError):
            runpy.run_path(str(tmp_path / script))
    assert target.read_bytes() == original
    assert list(target.parent.iterdir()) == [target]

    runpy.run_path(str(tmp_path / script))
    assert "Résumé" in target.read_text(encoding="utf-8")
    assert json.loads(target.read_bytes())["version"] == 2
