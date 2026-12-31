# Updating the ransomware galaxy from RansomLook

Run the updater from the repository root with Python 3.10+ and `requests` (see
[`tools/requirements.txt`](../requirements.txt)). A live refresh makes one
request per group and can take several minutes. Only RansomLook's API is queried.
The updater never visits the URLs in the returned metadata.

```sh
python3 tools/ransomware/ransomlook_update.py --dry-run --save-snapshot /tmp/ransomlook.json
python3 tools/ransomware/ransomlook_update.py --snapshot /tmp/ransomlook.json
(cd tools && python3 update_README_with_index.py)
git diff --stat
```

With no arguments the script updates [ransomware](../../clusters/ransomware.json)
from the public API and reconciles links with
[threat-actor](../../clusters/threat-actor.json). Each changed cluster gets
one version increment. To work on copies, supply `--cluster PATH` and
`--threat-actors PATH`. A custom ransomware file alone updates only that file.

A snapshot is a JSON object keyed by public group name,
containing filtered group metadata and activity summaries. Keep it outside the
repository. Replay it in full because several groups can share an entry.
A dry run can save a snapshot but leaves both clusters alone.

## Matching and updates

The updater matches an existing RansomLook group reference first, then checks
the supplied galaxy mapping, name and parenthesized alias against values, UUIDs
and synonyms. It stops on ambiguous source references or synonyms. New values
use UUIDv5 in the cluster namespace. Existing UUIDs, curated relationships, nonempty
descriptions and unrelated metadata are kept. Groups absent from the source
are left alone.

For each matched entry, the updater adds missing links, references and synonyms
and refreshes the source fields below. A failed fetch, malformed response or
failed serialization leaves the original files in place. All outputs are staged
before the first replacement. Each replacement is atomic per file. If the
process stops between replacements, rerun with the same inputs to reconcile
the files. The cluster version
increases once per changed refresh. Replaying the same snapshot is a no-op.
Two live runs can differ because RansomLook updates site observation times.

## Metadata mapping

The [public API](https://www.ransomlook.io/api/) supplies group names via
`/api/groups` and a group and its posts via `/api/group/{name}`. MISP metadata
uses arrays of strings. Boolean values are `"true"` or `"false"`. Missing
fields and empty strings are omitted.

| Source | Galaxy field or interpretation |
| --- | --- |
| Group name and parenthesized alias | `ransomlook-group`, `value` and `meta.synonyms` |
| Group pages | `meta.ransomlook-reference` lists the canonical, URL-encoded group pages. For example, `["https://www.ransomlook.io/group/black%20suit"]`. Entries mapped to multiple groups include every matching page. |
| Group pages, profiles and other references | `meta.refs` retains all existing references and adds missing group and profile URLs. Profile entries that are not HTTP(S) URLs are skipped. |
| Group text (`meta`) | Fills an empty description. Different source text is kept in `meta.ransomlook-description`. |
| Site URLs and hostnames | `meta.links` and `meta.ransomlook-fqdn`. Stray spaces and doubled schemes such as `http://ftp://` are repaired in `meta.links`. |
| Public site records | Each `meta.ransomlook-locations` string encodes one JSON object with its group, URL (`slug`), hostname, title, version, availability, timestamps, admin, chat and file server flags when present. |
| Group attributes | `meta.ransomlook-*` retains RaaS, affiliates, CAPTCHA, parser, browser requirements, contact identifiers, public keys, hashes, extra links, other notes and galaxy mapping. Underscores become hyphens. |
| Public post discovery times | `ransomlook-post-count`, `ransomlook-first-seen` and `ransomlook-last-seen` summarize observations in UTC. These dates describe RansomLook coverage. |
| `/api/notes/` and `/api/crypto/` | `ransomlook-has-notes` and `ransomlook-has-wallets` indicate an exact case-insensitive group match in the respective index. |
| `/api/raas-rules/` | `ransomlook-raas-rules-count`, `-latest` and `-current` describe the number of rule versions, latest start date and whether a version is marked current. |

When sources share an entry, the updater combines distinct field values, sums
post counts and takes the earliest and latest discovery times. Each
`ransomlook-activity` string then records one group's counts and dates as JSON.
Several posts may concern the same organization.

The updater discards individual posts, private records, screenshots and
captured page source. It reads only the summary indexes for notes, wallets and
rules. Run the offline regression tests with
`python3 -m pytest -q tests/test_ransomlook_write.py`.

## Potential relationships

The updater adds reciprocal `related-to` links between distinct ransomware
UUIDs. These are leads for analysts. A shared identifier alone cannot establish
common ownership, attribution or the direction of a rebrand.

Each link has one or more local `ransomlook:relationship` tags describing the
evidence. Follow the group pages in `meta.ransomlook-reference` to check it.

| Tag value | Evidence required |
| --- | --- |
| `shared-mail`, `shared-tox`, `shared-session` | The same complete, correctly formatted contact identifier in both entries, compared case-insensitively. |
| `shared-fqdn` | At least two distinct shared v3 onion hostnames. Repeated URLs on one host count once. |
| `reported-rebrand` | A reviewed pair in `REBRANDS` with both group pages present and the reviewed wording still at the start of the source description. |

An identifier must occur on exactly two distinct entries in the refresh.
Shared affiliate handles, name similarity and indirect connections do not
create links. For a new reported rebrand, review the two records and add the
source name, target name and identifying text to `REBRANDS`.

The updater preserves existing links to a destination. It refreshes or removes
a generated link only when both entries are in the snapshot and the link
carries only the evidence tags above. Adding a separate review tag keeps a
manually reviewed link under curator control.

## Linking ransomware groups to threat actors

Run the following command to rebuild only the cross-galaxy relationships using
the checked-in citations. It makes no network requests and preserves site
observation times.

```sh
python3 tools/ransomware/ransomlook_update.py --actor-links-only --dry-run
python3 tools/ransomware/ransomlook_update.py --actor-links-only
python3 tools/chk_related_integrity.py --baseline origin/main
```

The live and snapshot modes also run this step. On a ransomware entry,
`meta.ransomlook-reference` contains the pages imported for its
`meta.ransomlook-group` names. On a threat actor, the same field is a
**curated list** of group pages that document an association. The updater
matches these URLs and emits a reciprocal `related-to` relationship tagged
`ransomlook:relationship="threat-actor"`. A link supports investigation.
It does not establish ownership or exclusive use of a ransomware family.

To review a new mapping, check the group page against the actor's description,
aliases and cited reporting. For example, the RansomLook pages for
[AtomSilo](https://www.ransomlook.io/group/atomsilo) and
[Cheers](https://www.ransomlook.io/group/cheers) both name BRONZE STARLIGHT.
The [Akira](https://www.ransomlook.io/group/akira) operation is documented in
the Storm-1567 actor profile. Once verified, copy the exact group URL from the
ransomware entry into the actor's `meta.ransomlook-reference` array. Run the
offline command and inspect both diffs. If a citation edit leaves the actor's
relationships unchanged, bump its version for the manual metadata edit.

The updater ignores generic references, name collisions, affiliate handles
and revoked entries. It rejects a group page assigned to multiple ransomware
UUIDs. Multiple citations for one pair produce a single link in each direction.
The updater preserves existing links to the same destination. It removes stale
links only when their type is `related-to` and their only tag is the generated
threat-actor tag. Adding a separate curator tag protects a reviewed link.
