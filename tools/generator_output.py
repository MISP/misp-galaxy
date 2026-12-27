"""Publish generated galaxy data without downgrading an existing version."""

import json
from pathlib import Path


def write_output(path: Path, data: dict) -> None:
    if "values" in data and not data["values"]:
        raise ValueError(f"No entries generated for {path}")
    if path.exists():
        previous = json.loads(path.read_text(encoding="utf-8"))
        if previous["uuid"] != data["uuid"]:
            raise ValueError(f"Refusing to change the UUID of {path}")
        data["version"] = max(previous["version"], data["version"])
        if previous == data:
            print(f"Unchanged {path}")
            return
        data["version"] = max(previous["version"] + 1, data["version"])
    path.write_text(json.dumps(data, indent=2, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {path}")
