import json
from pathlib import Path
import subprocess
import sys
import uuid

import pytest

from tools.galaxy_uuid import UuidAssigner, check_unique_uuids, load_committed_cluster

TOOLS = Path(__file__).resolve().parents[1] / "tools"


def test_reuse_ids_and_reject_ambiguous_aliases(tmp_path):
    entries = [
        {"value": "A", "uuid": "first", "meta": {"external_id": "T01", "synonyms": ["shared"]}},
        {"value": "B", "uuid": "second", "meta": {"synonyms": ["shared"]}},
    ]
    assigner = UuidAssigner(uuid.NAMESPACE_URL, {"values": entries})
    assert assigner.for_value("New", external_id="T01", seed=("technique", "T01")) == "first"
    assert assigner.for_value("New", synonyms=["A"]) == "first"
    assert assigner.for_value("shared") not in {"first", "second"}
    with pytest.raises(ValueError):
        check_unique_uuids([entries[0], entries[0]])
    path = tmp_path / "existing.json"
    path.write_text("{")
    with pytest.raises(json.JSONDecodeError):
        load_committed_cluster(path)


def test_microsoft_rename_keeps_one_record(tmp_path):
    path = tmp_path / "actors.json"
    path.write_text(json.dumps({"version": 8, "values": [
        {"value": "Former", "uuid": "original", "description": "Curated"}
    ]}))
    feed = tmp_path / "mapping.json"
    feed.write_text(json.dumps([{"Threat actor name": "Current", "Other names": "Former"}]))
    for _ in range(2):
        subprocess.run([sys.executable, TOOLS / "gen_microsoft_activity_group.py",
                        "--url", feed.as_uri(), "--input", path, "--output", path], check=True)
        result = json.loads(path.read_text())
        entry, = result["values"]
        assert result["version"] == 9
        assert entry["value"] == "Current" and entry["uuid"] == "original"
        assert entry["description"] == "Curated"


def test_same_label_in_different_categories_and_reordering(tmp_path):
    source = tmp_path / "deck.json"
    ids = []
    for order in ["AB", "BA"]:
        deck = [{"category": name, "cards": [{"label": "Same"}]} for name in order]
        source.write_text(json.dumps(deck))
        output = tmp_path / order
        subprocess.run([sys.executable, TOOLS / "plot4ai/generate_plot4ai_galaxy.py",
                        "--source", source, "--output-dir", output], check=True)
        entries = json.loads((output / "clusters/plot4ai.json").read_text())["values"]
        ids.append({entry["value"]: entry["uuid"] for entry in entries})
    assert len(set(ids[0].values())) == 2
    assert ids[0] == ids[1]
