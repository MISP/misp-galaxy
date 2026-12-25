#!/usr/bin/env python3
"""Refresh AOF identities from offensive.agency and link matching Plum Antibodies."""

import argparse
import io
import json
import re
import subprocess
import sys
import tarfile
import tempfile
import uuid
from collections import defaultdict
from copy import deepcopy
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, build_opener

import yaml

TOOLS = Path(__file__).resolve().parent
CLUSTER = TOOLS.parent / "clusters/aof.json"
AGENCY = "https://www.offensive.agency"
CATALOG = AGENCY + "/api/v1/agents"
ARCHIVE = "https://codeload.github.com/D4-project/Plum-Antibodies/tar.gz/refs/heads/main"
TAGS = "https://github.com/D4-project/Plum-Antibodies/blob/main/tags/"
SLUG = r"[a-z0-9][a-z0-9._-]*"


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def download(url):
    with build_opener(NoRedirect).open(url, timeout=30) as response:
        return response.read()


def tag_files(directory):
    if directory:
        for path in sorted(directory.iterdir()):
            if path.suffix in (".yaml", ".yml"):
                yield path.name, path.read_bytes()
        return

    # Read only top-level YAML rules. Never extract a downloaded repository.
    with tarfile.open(fileobj=io.BytesIO(download(ARCHIVE)), mode="r:gz") as archive:
        for member in archive:
            if member.isfile() and re.fullmatch(r"[^/]+/tags/[^/]+\.ya?ml", member.name):
                yield Path(member.name).name, archive.extractfile(member).read()


def profile(url):
    parts = urlsplit(url)
    if parts.scheme in ("https", "http") and parts.netloc.lower() in ("offensive.agency", "www.offensive.agency"):
        path = parts.path.rstrip("/")
        if re.fullmatch(r"/(agent|cluster)/" + SLUG, path):
            return path


def repository(url):
    """Only accept full repository references, never owner names or subpaths."""
    parts = urlsplit(url or "")
    if parts.scheme == "https" and parts.netloc.lower() == "github.com":
        path = parts.path.strip("/").removesuffix(".git")
        if re.fullmatch(r"[\w-]+/[\w.-]+", path, re.ASCII):
            return path


def catalog_rows(payload):
    rows = payload.get("data") if isinstance(payload, dict) else None
    if not isinstance(rows, list) or not rows:
        raise ValueError("Expected a non-empty offensive.agency catalog")
    meta = payload.get("meta", {})
    if not isinstance(meta, dict) or meta.get("total", len(rows)) != len(rows):
        raise ValueError("Expected the complete, non-empty offensive.agency catalog")
    catalog = {}
    for row in rows:
        slug = row["slug"]
        name = row["name"]
        if not re.fullmatch(SLUG, slug) or not isinstance(name, str) or not name.strip():
            raise ValueError(f"Invalid catalog identity: {slug!r}, {name!r}")
        if not name.isprintable() or '"' in name:
            raise ValueError(f"Invalid catalog identity: {slug!r}, {name!r}")
        path = "/agent/" + slug
        if path in catalog or not isinstance(row["tracked"], bool):
            raise ValueError(f"Duplicate or invalid catalog entry: {slug}")
        if row["category"] not in ("attack", "vulnerability-research"):
            raise ValueError(f"Review new catalog category for {slug}: {row['category']}")
        catalog[path] = row
    return catalog


def plum_rules(files, catalog):
    """An explicit profile takes precedence over repository evidence, especially for forks."""
    repos = defaultdict(set)
    for path, row in catalog.items():
        repo = repository(row.get("repository"))
        if repo:
            repos[repo.lower()].add(path)

    rules = defaultdict(dict)
    seen = set()
    file_count = 0
    for file_count, (filename, raw) in enumerate(files, 1):
        rule = yaml.safe_load(raw)
        if not isinstance(rule, dict):
            raise ValueError(f"Expected a YAML mapping in {filename}")
        refs = rule.get("references") or []
        if not isinstance(refs, list) or not all(isinstance(ref, str) for ref in refs):
            raise ValueError(f"Invalid references in {filename}")
        paths = {path for ref in refs if (path := profile(ref))}
        if not paths:
            paths = {path for ref in refs if (repo := repository(ref)) for path in repos.get(repo.lower(), ())}
        if not paths:
            continue
        if len(paths) != 1:
            raise ValueError(f"Ambiguous Plum references in {filename}: {sorted(paths)}")
        rule_id = str(uuid.UUID(rule["uuid"]))
        if rule_id in seen or not re.fullmatch(r"[\w.-]+\.ya?ml", filename):
            raise ValueError(f"Duplicate UUID or invalid Plum rule: {filename}")
        if not isinstance(rule["name"], str) or not rule["name"].strip():
            raise ValueError(f"Missing Plum name in {filename}")
        seen.add(rule_id)
        rules[paths.pop()][rule_id] = (rule["name"], TAGS + filename)
    if not file_count:
        raise ValueError("No Plum YAML files found in the tags directory")
    return rules


def merge_rules(meta, matches):
    """Refresh by immutable rule ID. Keep rules missing from a partial snapshot."""
    refs = meta["refs"]
    urls = [url for url in refs if url.startswith(TAGS)]
    ids = meta.get("plum-antibody-uuid", [])
    names = meta.get("plum-antibody", [])
    if not len(ids) == len(names) == len(urls):
        raise ValueError(f"Inconsistent Plum metadata for {refs}")
    rules = dict(zip(ids, zip(names, urls)))
    rules.update(matches)
    ordered = sorted(rules, key=lambda uid: rules[uid][1])
    if len({rules[uid][1] for uid in ordered}) != len(ordered):
        raise ValueError(f"Plum file reused with a different UUID for {refs}")
    meta["plum-antibody-uuid"] = ordered
    meta["plum-antibody"] = [rules[uid][0] for uid in ordered]
    meta["refs"] = [url for url in refs if not url.startswith(TAGS)] + [rules[uid][1] for uid in ordered]


def new_entry(path, row):
    # Keep upstream free text, endpoint observations and counters out of the cluster.
    name = row["name"].strip()
    research = row["category"] == "vulnerability-research"
    category = "Security research framework" if research else "Security assessment framework"
    return {
        "value": name,
        "uuid": str(uuid.uuid5(uuid.NAMESPACE_URL, "https://www.misp-galaxy.org/aof/entry/" + row["slug"])),
        "description": f"Offensive.agency lists {name} as a {category.lower()}.",
        "meta": {"provider": "Unknown", "provider-type": "unknown", "refs": [AGENCY + path], "type": [category]},
    }


def refresh(cluster, catalog, rules, include):
    if cluster["type"] != "aof":
        raise ValueError("Expected the AOF cluster")
    missing = set(include) - {row["slug"] for row in catalog.values()}
    if missing:
        raise ValueError(f"Unknown catalog slugs: {sorted(missing)}")
    updated = deepcopy(cluster)
    values = updated["values"]
    by_path = {}
    for entry in values:
        for ref in entry["meta"]["refs"]:
            path = profile(ref)
            if path:
                if path in by_path:
                    raise ValueError(f"Duplicate AOF profile: {path}")
                by_path[path] = entry

    candidates = []
    for path, row in sorted(catalog.items()):
        if path not in by_path:
            if not (row["tracked"] or path in rules or row["slug"] in include):
                candidates.append(row["slug"])
                continue
            by_path[path] = new_entry(path, row)
            values.append(by_path[path])
        entry = by_path[path]
        meta = entry["meta"]
        name = row["name"].strip()
        if name.casefold() not in {s.casefold() for s in [entry["value"], *meta.get("synonyms", [])]}:
            meta.setdefault("synonyms", []).append(name)
        repo = repository(row.get("repository"))
        if repo and meta.get("provider-type") in ("repository owner", "unknown"):
            meta.update({"provider": repo.split("/")[0], "provider-type": "repository owner"})

    for path, entry in by_path.items():
        meta = entry["meta"]
        matches = rules.get(path, {})
        for rule_id in sorted(set(meta.get("plum-antibody-uuid", [])) - matches.keys()):
            print(f"Review missing Plum rule for {path}: {rule_id}", file=sys.stderr)
        if matches:
            merge_rules(meta, matches)
    for path in sorted(rules.keys() - by_path.keys()):
        print(f"Review unmapped Plum profile: {path}", file=sys.stderr)

    # Reject collisions instead of silently merging namesakes or moving a rule.
    identifiers = set()
    labels = set()
    for entry in values:
        meta = entry["meta"]
        for key in [entry["uuid"], *meta.get("plum-antibody-uuid", [])]:
            if key in identifiers:
                raise ValueError(f"Duplicate UUID: {key}")
            identifiers.add(key)
        for label in [entry["value"], *meta.get("synonyms", [])]:
            if label.casefold() in labels:
                raise ValueError(f"Ambiguous name or synonym: {label}")
            labels.add(label.casefold())
    if updated != cluster:
        values.sort(key=lambda entry: entry["value"].casefold())
        updated["version"] += 1
    return updated, candidates


def write_cluster(path, updated):
    text = json.dumps(updated, indent=2, sort_keys=True, ensure_ascii=False) + "\n"
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as handle:
        temp = Path(handle.name)
    try:
        temp.write_text(text, encoding="utf-8")
        temp.chmod(path.stat().st_mode)
        temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalog", type=Path, help="Local /api/v1/agents JSON snapshot")
    parser.add_argument("--plum-tags", type=Path, help="Local Plum-Antibodies/tags directory")
    parser.add_argument("--cluster", type=Path, default=CLUSTER, help="AOF cluster to update in place")
    parser.add_argument("--include", action="append", default=[], metavar="SLUG", help="Include a reviewed candidate")
    parser.add_argument("--list-candidates", action="store_true", help="List untracked candidates without a matching rule")
    parser.add_argument("--dry-run", action="store_true", help="Report changes without writing files")
    args = parser.parse_args()
    try:
        cluster = json.loads(args.cluster.read_bytes())
        payload = json.loads(args.catalog.read_bytes() if args.catalog else download(CATALOG))
        catalog = catalog_rows(payload)
        rules = plum_rules(tag_files(args.plum_tags), catalog)
        updated, candidates = refresh(cluster, catalog, rules, args.include)
        previous = {v["uuid"]: v for v in cluster["values"]}
        for entry in updated["values"]:
            old = previous.get(entry["uuid"])
            if entry != old:
                print("Update" if old else "Add", entry["value"])
        if candidates and args.list_candidates:
            print("Review with --include:", ", ".join(candidates))
        count = len(updated["values"])
        matches = sum(len(v["meta"].get("plum-antibody-uuid", [])) for v in updated["values"])
        print(f"{count} entries, {matches} Plum references, {len(candidates)} candidates, "
              f"cluster version {updated['version']}")
        if args.dry_run or updated == cluster:
            return
        write_cluster(args.cluster, updated)
        if count != len(previous) and args.cluster.resolve() == CLUSTER:
            subprocess.run([sys.executable, "update_README_with_index.py"], cwd=TOOLS, check=True,
                           stdout=subprocess.DEVNULL)
    except (OSError, ValueError, KeyError, TypeError, tarfile.TarError, yaml.YAMLError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
