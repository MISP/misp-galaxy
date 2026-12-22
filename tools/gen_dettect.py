#!/usr/bin/env python3
"""Build the DeTT&CT data source galaxy and its links to local MITRE ATT&CK clusters."""

import argparse
import json
import re
from collections import defaultdict
from pathlib import Path
from urllib.request import HTTPRedirectHandler, build_opener
from uuid import UUID, uuid5

ROOT = Path(__file__).resolve().parents[1]
TYPE = "dettect-data-source"
CLUSTER_UUID = UUID("63a6a09b-65cc-4abe-9d9b-0cf9e930153a")
PROJECT = "https://github.com/rabobank-cdc/DeTTECT"
MAPPING = "master/data/dettect_data_sources.json"
DOWNLOAD = f"https://raw.githubusercontent.com/rabobank-cdc/DeTTECT/{MAPPING}"
SUFFIX = " [DeTT&CT data source]"

# These four sources refine Network Traffic Content (DC0085) in DeTT&CT.
DESCRIPTIONS = {
    "DHCP": "Messages received and sent by DHCP servers, including address requests and lease offers.",
    "Email": "Inbound and outbound mail logs, including message headers, URLs, attachment metadata and filtering events.",
    "Internal DNS": "Queries and responses logged by internal DNS resolvers for both internal and external domains.",
    "Web": "Outbound HTTP requests and responses logged by a forward proxy or equivalent sensor. Excludes reverse proxy logs.",
}


class NoRedirect(HTTPRedirectHandler):
    """Keep downloads on the configured DeTT&CT mapping endpoint."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def download_mapping():
    with build_opener(NoRedirect).open(DOWNLOAD, timeout=30) as response:
        return json.load(response)


def source_techniques(rows):
    """Invert DeTT&CT's technique mapping, keeping only its custom log sources."""
    if not isinstance(rows, list) or not rows:
        raise ValueError("Expected a non-empty list of DeTT&CT mappings")
    mapping = defaultdict(set)
    for row in rows:
        technique = row.get("technique_id") if isinstance(row, dict) else None
        if not isinstance(technique, str) or not re.fullmatch(r"T[0-9]{4}(?:\.[0-9]{3})?", technique):
            raise ValueError(f"Invalid technique ID: {technique!r}")
        sources = row.get("dettect_data_sources")
        if not isinstance(sources, list) or not sources:
            raise ValueError(f"Missing data sources for {technique}")
        for label in sources:
            # Upstream retains this ATT&CK component for some techniques, sometimes alone.
            if label == "Network Traffic Content":
                continue
            if not isinstance(label, str) or not label.endswith(SUFFIX):
                raise ValueError(f"Unexpected data source for {technique}: {label!r}")
            name = label.removesuffix(SUFFIX).strip()
            if not name:
                raise ValueError(f"Empty data source for {technique}")
            mapping[name].add(technique)
    if not mapping:
        raise ValueError("No DeTT&CT data sources found")
    return mapping


def resolve(kind, required):
    """Resolve external IDs against active MISP values without guessing at duplicates."""
    path = ROOT / "clusters" / f"mitre-{kind}.json"
    targets = {}
    for entry in json.loads(path.read_text(encoding="utf-8"))["values"]:
        external_id = entry.get("meta", {}).get("external_id")
        if external_id not in required or entry.get("revoked"):
            continue
        if external_id in targets:
            raise ValueError(f"Ambiguous {external_id} in {path}")
        targets[external_id] = str(UUID(entry["uuid"]))
    missing = required - targets.keys()
    if missing:
        raise ValueError(f"Missing active IDs in {path}: {', '.join(sorted(missing))}")
    return targets


def generate(rows, output_dir):
    mapping = source_techniques(rows)
    techniques = resolve("attack-pattern", set().union(*mapping.values()))
    component = resolve("data-component", {"DC0085"})["DC0085"]
    values = []
    for name, ids in sorted(mapping.items()):
        related = [{"dest-uuid": techniques[tid], "type": "detects"} for tid in sorted(ids)]
        if name in DESCRIPTIONS:
            related.append({"dest-uuid": component, "type": "related-to"})
        values.append({
            "value": name,
            "uuid": str(uuid5(CLUSTER_UUID, name)),
            "description": DESCRIPTIONS.get(name, f"{name} logs mapped to ATT&CK techniques by DeTT&CT."),
            "meta": {
                "synonyms": [name + SUFFIX],
                "refs": [f"{PROJECT}/blob/{MAPPING}", f"{PROJECT}/wiki/DeTT&CT-data-sources"],
                "mitre_attack_id": sorted(ids),
            },
            "related": related,
        })

    common = {
        "type": TYPE,
        "name": "DeTT&CT Data Sources",
        "description": "Log sources that DeTT&CT maps to MITRE ATT&CK techniques and sub-techniques for detection and threat hunting.",
    }
    galaxy = {
        **common, "uuid": "b6c4e27e-7a60-4dce-bf06-3d909bbec9d2",
        "namespace": "misp", "category": "detection", "sub_category": "data-source", "icon": "database",
    }
    cluster = {
        **common, "uuid": str(CLUSTER_UUID), "category": "data-source",
        "authors": ["Marcus Bakker", "Ruben Bouman", "MISP Project"], "source": PROJECT, "values": values,
    }
    for folder, document in (("galaxies", galaxy), ("clusters", cluster)):
        path = output_dir / folder / f"{TYPE}.json"
        document["version"] = 1
        if path.exists():
            previous = json.loads(path.read_text(encoding="utf-8"))
            document["version"] = previous["version"]
            if previous == document:
                continue
            document["version"] += 1
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(document, indent=2, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{len(values)} DeTT&CT sources, {sum(map(len, mapping.values()))} mappings to {len(techniques)} techniques")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, help="Local dettect_data_sources.json (defaults to downloading from DeTT&CT)")
    parser.add_argument("--output-dir", type=Path, default=ROOT, help="Destination repository root")
    args = parser.parse_args()
    try:
        if args.input:
            rows = json.loads(args.input.read_text(encoding="utf-8"))
        else:
            rows = download_mapping()
        generate(rows, args.output_dir)
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
