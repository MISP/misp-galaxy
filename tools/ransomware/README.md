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

With no arguments the script fetches and applies a live update directly to
[`clusters/ransomware.json`](../../clusters/ransomware.json). Use `--cluster PATH`
to work on a copy. A snapshot is a JSON object keyed by public group name,
containing filtered group metadata and activity summaries. Keep it outside the
repository. Replay it in full because several groups can share an entry.
A dry run can save a snapshot but leaves the cluster alone.

## Matching and updates

The updater matches an existing RansomLook group reference first, then checks
the supplied galaxy mapping, name and parenthesized alias against values, UUIDs
and synonyms. It stops on ambiguous source references or synonyms. New values
use UUIDv5 in the cluster namespace. Existing UUIDs, relationships, nonempty
descriptions and unrelated metadata are kept. Groups absent from the source
are left alone.

For each matched entry, the updater adds missing links, references and synonyms
and refreshes the source fields below. A failed fetch, malformed response or
failed serialization leaves the original file in place. The cluster version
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
| Group page and profiles | `meta.refs` |
| Group text (`meta`) | Fills an empty description. Different source text is kept in `meta.ransomlook-description`. |
| Site URLs and hostnames | `meta.links` and `meta.ransomlook-fqdn` |
| Public site records | Each `meta.ransomlook-locations` string encodes one JSON object with its group, URL (`slug`), hostname, title, version, availability, timestamps, admin, chat and file server flags when present. |
| Group attributes | `meta.ransomlook-*` retains RaaS, affiliates, CAPTCHA, parser, browser requirements, contact identifiers, public keys, hashes, extra links, other notes and galaxy mapping. Underscores become hyphens. |
| Public post discovery times | `ransomlook-post-count`, `ransomlook-first-seen` and `ransomlook-last-seen` summarize observations in UTC. These dates describe RansomLook coverage. |
| `/api/notes/` and `/api/crypto/` | `ransomlook-has-notes` and `ransomlook-has-wallets` indicate an exact case-insensitive group match in the respective index. |
| `/api/raas-rules/` | `ransomlook-raas-rules-count`, `-latest` and `-current` describe the number of rule versions, latest start date and whether a version is marked current. |

When sources share an entry, the updater combines distinct field values, sums
post counts and takes the earliest and latest discovery times. Each
`ransomlook-activity` string then records one group's counts and dates as JSON.
Counts refer to posts, not unique organizations.

The updater discards individual posts, private records, screenshots and
captured page source. It reads only the summary indexes for notes, wallets and
rules. Run the offline regression tests with
`python3 -m pytest -q tests/test_ransomlook_write.py`.
