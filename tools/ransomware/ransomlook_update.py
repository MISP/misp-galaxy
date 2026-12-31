#!/usr/bin/env python3
"""Refresh the curated ransomware cluster from RansomLook's public group API."""

import argparse
import json
import re
import uuid
from collections import Counter, defaultdict
from contextlib import ExitStack, contextmanager
from datetime import datetime, timezone
from itertools import chain
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.parse import quote, unquote, urlsplit

ROOT = Path(__file__).resolve().parents[2]
CLUSTER = ROOT / "clusters" / "ransomware.json"
THREAT_ACTORS = ROOT / "clusters" / "threat-actor.json"
BASE = "https://www.ransomlook.io"
GROUP_URL = BASE + "/group/"
PREFIX = "ransomlook-"
CONTACTS = {"hash", "jabber", "mail", "matrix", "max", "session", "simplex", "sonar", "telegram", "tox"}
LOCATION_FIELDS = {
    "slug",
    "fqdn",
    "title",
    "version",
    "available",
    "updated",
    "lastscrape",
    "admin",
    "chat",
    "fs",
}
ACTIVITY = {"first-seen", "last-seen", "post-count"}
RULE_FIELDS = {
    "blocks": "raas-rules-count",
    "latest": "raas-rules-latest",
    "has_current": "raas-rules-current",
}
GROUP_FIELDS = (
    CONTACTS
    | set(RULE_FIELDS.values())
    | {
        "meta",
        "affiliates",
        "captcha",
        "geckodriver",
        "javascript_render",
        "links",
        "other",
        "parser",
        "pgp",
        "raas",
        "ransomware_galaxy_value",
        "has-notes",
        "has-wallets",
    }
)
MANAGED = (
    {k.replace("_", "-") for k in GROUP_FIELDS - {"meta"}}
    | ACTIVITY
    | {"group", "locations", "fqdn", "description", "activity", "reference"}
)


def public_location(site):
    result = {k: v for k, v in site.items() if k in LOCATION_FIELDS and v not in (None, "")}
    if not isinstance(result.get("slug"), str) or not result["slug"].strip():
        raise ValueError("Missing RansomLook location URL")
    if not all(isinstance(v, (str, bool, int)) for v in result.values()):
        raise ValueError("Unexpected nested RansomLook location field")
    return result


def is_web_url(value):
    """RansomLook profiles are free text and can also hold comments."""
    try:
        parts = urlsplit(value)
    except ValueError:
        return False
    return parts.scheme in ("http", "https") and bool(parts.netloc)


def clean_link(slug):
    """Repair site URLs with stray spaces or a second scheme, as in "http://ftp://"."""
    link = re.sub(r"^(https?://)\s+", r"\1", slug.strip())
    return re.sub(r"^https?://(?=(?:https?|ftp)://)", "", link)


def public_metadata(group):
    """Keep public metadata only. Locations can contain very large page captures."""
    if not isinstance(group, dict) or not group or group.get("private"):
        raise ValueError("Expected a nonempty public RansomLook group")
    result = {key: group[key] for key in GROUP_FIELDS | ACTIVITY if key in group}
    profiles = group.get("profile", [])
    locations = group.get("locations", [])
    if not isinstance(profiles, list) or not all(isinstance(p, str) for p in profiles):
        raise ValueError("Expected a list of profile URLs")
    if not isinstance(locations, list) or not all(isinstance(site, dict) for site in locations):
        raise ValueError("Expected a list of locations")
    if not (result or profiles or locations):
        raise ValueError("Missing RansomLook group fields")
    result["profile"] = [url.strip() for url in profiles if is_web_url(url.strip())]
    result["locations"] = [public_location(site) for site in locations if not site.get("private")]
    return result


def timestamp(value):
    dt = datetime.fromisoformat(value.removesuffix("Z"))
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def group_summary(response):
    """Reduce [group, posts] to metadata without retaining any individual post."""
    if not isinstance(response, list) or len(response) != 2 or not isinstance(response[1], list):
        raise ValueError("Expected [group, posts] from RansomLook")
    group = public_metadata(response[0])
    dates = []
    count = 0
    for post in response[1]:
        if not isinstance(post, dict):
            raise ValueError("Invalid post in RansomLook response")
        if not post.get("private"):
            count += 1
            if post.get("discovered"):
                dates.append(timestamp(post["discovered"]))
    group["post-count"] = count
    if dates:
        group["first-seen"] = min(dates)
        group["last-seen"] = max(dates)
    return group


def add_indexes(groups, get):
    """Use only exact group matches from the public summary indexes."""
    by_name = {name.casefold(): group for name, group in groups.items()}
    for path, flag in (("notes/", "has-notes"), ("crypto/", "has-wallets")):
        for record in get(path):
            group = by_name.get(record["name"].casefold())
            if group is not None:
                group[flag] = True
    for record in get("raas-rules/"):
        group = by_name.get(record["name"].casefold())
        if group is not None:
            group.update({key: record[field] for field, key in RULE_FIELDS.items()})


def fetch_groups():
    import requests
    from requests.adapters import HTTPAdapter
    from urllib3.util.retry import Retry

    def get(path):
        response = session.get(BASE + "/api/" + path, timeout=(10, 60))
        response.raise_for_status()
        return response.json()

    with requests.Session() as session:
        retry = Retry(total=3, backoff_factor=1, status_forcelist=(429, 500, 502, 503, 504))
        session.mount("https://", HTTPAdapter(max_retries=retry))
        return collect_groups(get)


def collect_groups(get):
    names = get("groups")
    if not isinstance(names, list) or not names or not all(isinstance(n, str) and n.strip() for n in names):
        raise ValueError("Expected a nonempty list of group names")
    groups = {}
    for name in sorted(set(names)):
        groups[name] = group_summary(get("group/" + quote(name, safe="")))
    add_indexes(groups, get)
    return groups


def strings(key, value):
    """MISP metadata uses strings or arrays of strings, including for flags."""
    if value is None:
        return []
    if isinstance(value, (bool, int, float)):
        return [json.dumps(value)]
    if not isinstance(value, str):
        raise ValueError(f"Unexpected RansomLook value for {key}")
    if key in CONTACTS:
        return value.split()
    if key == "pgp":
        return [part.strip() for part in value.split("|") if part.strip()]
    return [value.strip()] if value.strip() else []


def add_values(meta, key, values):
    existing = meta.get(key, [])
    additions = sorted(set(values).difference(existing))
    if additions:
        meta[key] = existing + additions


def group_names(name):
    match = re.fullmatch(r"(.+?)\s*\(([^()]+)\)", name)
    if match:
        return [part.strip() for part in match.groups()]
    return [name.strip()]


def as_record(name, data):
    # MISP metadata only accepts strings, so keep associated fields in one string.
    return json.dumps({"group": name, **data}, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def merge_group(entry, fields, name, group):
    meta = entry["meta"]
    fields["group"].add(name)
    page = GROUP_URL + quote(name, safe="")
    fields["reference"].add(page)
    current = {s.casefold() for s in [entry["value"], *meta.get("synonyms", [])]}
    add_values(meta, "synonyms", [s for s in group_names(name) if s.casefold() not in current])
    refs = list(group["profile"])
    if not any(unquote(ref).casefold() == (GROUP_URL + name).casefold() for ref in meta.get("refs", [])):
        refs.append(page)
    add_values(meta, "refs", refs)
    add_values(meta, "links", [clean_link(site["slug"]) for site in group["locations"]])
    for site in group["locations"]:
        fields["locations"].add(as_record(name, site))
        if site.get("fqdn"):
            fields["fqdn"].add(site["fqdn"])
    for key in GROUP_FIELDS:
        fields[key.replace("_", "-")].update(strings(key, group.get(key)))


def add_activity(fields, records):
    counts = []
    for name, group in records:
        if "post-count" in group:
            count = group["post-count"]
            if type(count) is not int or count < 0:
                raise ValueError("Invalid public post count")
            counts.append(count)
            if len(records) > 1:
                fields["activity"].add(as_record(name, {k: group[k] for k in ACTIVITY if k in group}))
    if counts:
        fields["post-count"].add(str(sum(counts)))
    for key, select in (("first-seen", min), ("last-seen", max)):
        dates = [timestamp(g[key]) for _, g in records if g.get(key)]
        if dates:
            fields[key].add(select(dates))


def enrich(entry, records):
    """Merge shared MISP fields and rebuild the source-owned fields together."""
    meta = entry.setdefault("meta", {})
    fields = defaultdict(set)
    for name, group in records:
        merge_group(entry, fields, name, group)
    add_activity(fields, records)
    descriptions = sorted(fields.pop("meta", set()))
    if descriptions and not entry.get("description"):
        entry["description"] = descriptions[0]
    fields["description"].update(d for d in descriptions if d != entry.get("description"))
    for key in MANAGED:
        if fields[key]:
            meta[PREFIX + key] = sorted(fields[key])
        else:
            meta.pop(PREFIX + key, None)


class GroupIndex:
    """Resolve existing source references before names that may overlap other aliases."""

    def __init__(self, entries):
        self.refs = defaultdict(list)
        self.names = {}
        self.aliases = defaultdict(list)
        for entry in entries:
            self.add(entry)

    def add(self, entry):
        self.names[entry["value"].casefold()] = entry
        if entry.get("uuid"):
            self.names[entry["uuid"].casefold()] = entry
        meta = entry.get("meta", {})
        for ref in set(meta.get("refs", [])) | set(meta.get(PREFIX + "reference", [])):
            self.refs[unquote(ref).casefold()].append(entry)
        self.add_aliases(entry, meta.get("synonyms", []))

    def add_aliases(self, entry, aliases):
        for alias in aliases:
            key = alias.casefold()
            if key not in self.names and all(other is not entry for other in self.aliases[key]):
                self.aliases[key].append(entry)

    @staticmethod
    def unique(matches, name):
        if any(other is not matches[0] for other in matches):
            raise ValueError(f"Ambiguous RansomLook group {name}")
        return matches[0]

    def match(self, name, group):
        linked = self.refs.get((GROUP_URL + name).casefold())
        if linked:
            return self.unique(linked, name)
        for candidate in [group.get("ransomware_galaxy_value"), *group_names(name)]:
            if not candidate:
                continue
            key = candidate.strip().casefold()
            if key in self.names:
                return self.names[key]
            if key in self.aliases:
                return self.unique(self.aliases[key], name)
        return None


# These are reviewed statements from the named group's public description.
# Require both group pages and the source wording on each refresh.
REBRANDS = {
    "arcane": (
        "sabbath",
        "Arcane first emerged in mid-2021 under the UNC2190 cluster and later rebranded as Sabbath,",
    ),
    "axxes": (
        "midas",
        "Axxes ransomware emerged as a rebranded version of the previously known Midas ransomware group,",
    ),
    "black suit": (
        "royal",
        "BlackSuit first appeared in May 2023 and is a confirmed rebrand or direct evolution of Royal Ransomware.",
    ),
    "cyclops": ("knight", "Cyclops ransomware was rebranded as Knight around"),
    "eruption": ("sabbath", "Rebranded to Sabbath."),
    "nova": ("ralord", "Rebrand of RALord"),
    "worldleaks": (
        "hunters",
        'History and Origins<br/><br/>Origins: Formerly known as "Hunters International,"',
    ),
}
IDENTIFIERS = {
    "tox": re.compile(r"[0-9a-f]{76}"),
    "session": re.compile(r"05[0-9a-f]{64}"),
    "mail": re.compile(r"[^@\s]+@[^@\s]+\.[^@\s]+"),
    "fqdn": re.compile(r"[a-z2-7]{56}\.onion"),
}
RELATION_TAG = 'ransomlook:relationship="{}"'
EVIDENCE_TAGS = {RELATION_TAG.format("shared-" + key) for key in IDENTIFIERS} | {
    RELATION_TAG.format("reported-rebrand")
}


def shared_identifiers(matched):
    """Count distinct observations per UUID pair, never per site or alias."""
    owners = defaultdict(set)
    for uid, entry in matched.items():
        for key, pattern in IDENTIFIERS.items():
            for value in entry["meta"].get(PREFIX + key, []):
                if pattern.fullmatch(value.casefold()):
                    owners[key, value.casefold()].add(uid)
    counts = Counter()
    for (key, _), ids in owners.items():
        # Skip widely reused identifiers instead of linking every possible pair.
        if len(ids) == 2:
            counts[tuple(sorted(ids)), key] += 1
    for (pair, key), count in counts.items():
        # A single host can be a third-party service or a reused address.
        if key != "fqdn" or count >= 2:
            yield pair, "shared-" + key


def reported_rebrands(records):
    sources = {name.casefold(): (uid, group) for uid, items in records.items() for name, group in items}
    for name, (other, phrase) in REBRANDS.items():
        if name in sources and other in sources:
            uid, group = sources[name]
            target = sources[other][0]
            description = (group.get("meta") or "").strip().replace("\r", "")
            if uid != target and description.startswith(phrase):
                yield (uid, target), "reported-rebrand"


def generated_relation(relation, matched):
    tags = relation.get("tags", [])
    return (
        relation["type"] == "related-to"
        and relation["dest-uuid"] in matched
        and bool(tags)
        and set(tags) <= EVIDENCE_TAGS
    )


def update_relationships(entries, records):
    """Refresh only our own suggestions when both endpoints were observed."""
    matched = {e["uuid"]: e for e in entries if e.get("uuid") in records}
    evidence = defaultdict(lambda: defaultdict(set))
    for (left, right), reason in chain(shared_identifiers(matched), reported_rebrands(records)):
        tag = RELATION_TAG.format(reason)
        evidence[left][right].add(tag)
        evidence[right][left].add(tag)

    for uid, entry in matched.items():
        original = entry.get("related", [])
        retained = [rel for rel in original if not generated_relation(rel, matched)]
        existing = {rel["dest-uuid"] for rel in retained}
        for target in sorted(evidence[uid].keys() - existing):
            retained.append(
                {"dest-uuid": target, "type": "related-to", "tags": sorted(evidence[uid][target])}
            )
        if retained:
            entry["related"] = retained
        elif original:
            del entry["related"]


ACTOR_TAG = RELATION_TAG.format("threat-actor")


def cited_pages(entry):
    """Only explicit RansomLook group citations participate in the join."""
    pages = entry.get("meta", {}).get(PREFIX + "reference", [])
    if not isinstance(pages, list) or not all(isinstance(url, str) for url in pages):
        raise ValueError("Expected a list of RansomLook references")
    return {unquote(url).casefold() for url in pages if url.startswith(GROUP_URL)}


def actor_pairs(ransomware, actors):
    # A group's name on its own can also be the alias of an unrelated actor.
    pages = {}
    for entry in ransomware:
        if entry.get("revoked"):
            continue
        refs = cited_pages(entry)
        for name in entry.get("meta", {}).get(PREFIX + "group", []):
            page = (GROUP_URL + name).casefold()
            if page in refs and pages.setdefault(page, entry["uuid"]) != entry["uuid"]:
                raise ValueError(f"Ambiguous RansomLook group page: {name}")
    pairs = set()
    for actor in actors:
        if not actor.get("revoked"):
            for page in cited_pages(actor) & pages.keys():
                if pages[page] != actor["uuid"]:
                    pairs.add((pages[page], actor["uuid"]))
    return pairs


def sync_actor_links(entries, targets):
    """Replace only the updater's own cross-galaxy links, preserving curator edits."""
    changed = False
    for entry in entries:
        previous = entry.get("related", [])
        retained = [
            edge for edge in previous if edge["type"] != "related-to" or edge.get("tags") != [ACTOR_TAG]
        ]
        existing = {edge["dest-uuid"] for edge in retained}
        for target in sorted(targets.get(entry.get("uuid"), set()) - existing):
            retained.append({"dest-uuid": target, "type": "related-to", "tags": [ACTOR_TAG]})
        if retained != previous:
            changed = True
            if retained:
                entry["related"] = retained
            else:
                del entry["related"]
    return changed


def update_actor_links(cluster, actors):
    """Join complete local clusters, including groups absent from a partial replay."""
    forward = defaultdict(set)
    reverse = defaultdict(set)
    for group_id, actor_id in actor_pairs(cluster["values"], actors["values"]):
        forward[group_id].add(actor_id)
        reverse[actor_id].add(group_id)
    sync_actor_links(cluster["values"], forward)
    return sync_actor_links(actors["values"], reverse)


def refresh_groups(cluster, groups):
    if not isinstance(groups, dict) or not groups:
        raise ValueError("Expected a nonempty group snapshot")
    entries = cluster["values"]
    index = GroupIndex(entries)
    records = defaultdict(list)
    # Resolve names with explicit aliases before standalone names, even when
    # the alias sorts first. Keep metadata aggregation in source-name order.
    for name in sorted(groups, key=lambda n: (-len(group_names(n)), n)):
        if not name.strip():
            raise ValueError("Empty RansomLook group name")
        group = public_metadata(groups[name])
        entry = index.match(name, group)
        if entry is None:
            entry = {"value": group_names(name)[0]}
            entries.append(entry)
            index.add(entry)
        if not entry.get("uuid"):
            entry["uuid"] = str(uuid.uuid5(uuid.UUID(cluster["uuid"]), entry["value"]))
        index.add_aliases(entry, group_names(name))
        records[entry["uuid"]].append((name, group))
    for entry in entries:
        if entry.get("uuid") in records:
            enrich(entry, sorted(records[entry["uuid"]]))
    update_relationships(entries, records)


def update_galaxies(cluster, groups, actors):
    # Compare after both relationship passes, which can reorder generated links.
    original = json.dumps(cluster["values"], sort_keys=True)
    if groups is not None:
        refresh_groups(cluster, groups)
    actors_changed = False
    if actors is not None:
        actors_changed = update_actor_links(cluster, actors)
        if actors_changed:
            actors["version"] += 1
    changed = original != json.dumps(cluster["values"], sort_keys=True)
    if changed:
        cluster["version"] += 1
    return changed, actors_changed


def update_cluster(cluster, groups):
    return update_galaxies(cluster, groups, None)[0]


@contextmanager
def stage_json(path, data):
    """Finish serialization of all outputs before replacing any target."""

    output = NamedTemporaryFile(
        mode="w", encoding="utf-8", dir=path.parent, prefix=f".{path.stem}-", delete=False
    )
    temporary = Path(output.name)
    try:
        with output:
            json.dump(data, output, indent=2, ensure_ascii=False, sort_keys=True)
            output.write("\n")
        if path.exists():
            temporary.chmod(path.stat().st_mode & 0o777)
        yield temporary
    finally:
        temporary.unlink(missing_ok=True)


def write_outputs(outputs):
    with ExitStack() as stack:
        staged = [(stack.enter_context(stage_json(path, data)), path) for path, data in outputs]
        for temporary, target in staged:
            temporary.replace(target)


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cluster", type=Path, default=CLUSTER, help="Existing cluster to update")
    parser.add_argument("--threat-actors", type=Path, help="Threat-actor cluster to link and update")
    parser.add_argument("--dry-run", action="store_true", help="Report changes without writing the cluster")
    source = parser.add_mutually_exclusive_group()
    source.add_argument(
        "--snapshot", type=Path, help="Read a public group snapshot instead of using the network"
    )
    source.add_argument("--save-snapshot", type=Path, help="Save public metadata for offline replays")
    source.add_argument(
        "--actor-links-only", action="store_true", help="Refresh links from local citations offline"
    )
    args = parser.parse_args()
    actor_path = args.threat_actors
    if actor_path is None and args.cluster.resolve() == CLUSTER.resolve():
        actor_path = THREAT_ACTORS
    if args.actor_links_only and not actor_path:
        parser.error("Use --threat-actors with a custom cluster for --actor-links-only")
    paths = [path.resolve() for path in (args.cluster, actor_path, args.snapshot, args.save_snapshot) if path]
    if len(set(paths)) != len(paths):
        parser.error("Choose separate paths for clusters and the snapshot")
    args.threat_actors = actor_path
    return args


def main():
    args = parse_args()
    actor_path = args.threat_actors
    cluster = json.loads(args.cluster.read_text(encoding="utf-8"))
    actors = json.loads(actor_path.read_text(encoding="utf-8")) if actor_path else None
    if actors is not None:
        if actors.get("type") != "threat-actor" or cluster.get("type") != "ransomware":
            raise ValueError("Expected the ransomware and threat-actor clusters")
        if not actors["values"] or not cluster["values"]:
            raise ValueError("Cannot reconcile actor relationships against an empty cluster")
    before = len(cluster["values"])
    groups = None
    if not args.actor_links_only:
        groups = json.loads(args.snapshot.read_text(encoding="utf-8")) if args.snapshot else fetch_groups()
        if groups is None:
            raise ValueError("Expected a nonempty group snapshot")
    changed, actors_changed = update_galaxies(cluster, groups, actors)
    outputs = []
    if args.save_snapshot:
        outputs.append((args.save_snapshot, groups))
    if changed and not args.dry_run:
        outputs.append((args.cluster, cluster))
    if actors_changed and not args.dry_run:
        outputs.append((actor_path, actors))
    write_outputs(outputs)
    if groups is not None:
        print(f"{len(groups)} groups, {len(cluster['values']) - before} new entries")
    print(f"Ransomware version {cluster['version']}, changed={changed}")
    if actors is not None:
        print(f"Threat-actor version {actors['version']}, changed={actors_changed}")


if __name__ == "__main__":
    main()
