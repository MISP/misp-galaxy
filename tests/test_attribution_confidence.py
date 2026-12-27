import json
from pathlib import Path
import subprocess
import sys


def test_missing_confidence_preserves_zero_and_unattributed_records(tmp_path):
    path = tmp_path / "actors.json"
    path.write_text(json.dumps({"values": [
        {"meta": {"country": "GB", "attribution-confidence": 0}},
        {"meta": {"cfr-suspected-state-sponsor": "Example"}},
        {"meta": {"refs": ["example"]}}, {}
    ]}))
    script = Path(__file__).resolve().parents[1] / "tools/add_missing_attribution-confidence.py"
    for _ in range(2):
        subprocess.run([sys.executable, script, "-f", path], check=True)
    values = json.loads(path.read_text())["values"]
    assert [v.get("meta", {}).get("attribution-confidence") for v in values] == ["0", "50", None, None]
