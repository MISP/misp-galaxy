import json
import sys
from pathlib import Path
from unittest.mock import Mock
from uuid import UUID, uuid5

import pytest


@pytest.fixture
def updater(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "tools/ransomware"))
    import ransomlook_update

    return ransomlook_update


@pytest.fixture
def cluster():
    return {"uuid": "10cf658b-5d32-4c4b-bb32-61760a640372", "version": 1, "values": []}


def test_ransomlook_write_is_atomic(tmp_path, monkeypatch, updater, cluster):
    target = tmp_path / "ransomware.json"
    original = json.dumps(cluster).encode()
    target.write_bytes(original)
    target.chmod(0o640)
    monkeypatch.setattr(sys, "argv", ["update", "--cluster", str(target)])
    monkeypatch.setattr(updater, "fetch_groups", lambda: {"Example": {"meta": "Résumé"}})
    with monkeypatch.context() as patch:
        patch.setattr(json, "dump", Mock(side_effect=OSError("disk full")))
        with pytest.raises(OSError):
            updater.main()
    assert target.read_bytes() == original
    assert list(target.parent.iterdir()) == [target]

    updater.main()
    assert "Résumé" in target.read_text(encoding="utf-8")
    assert json.loads(target.read_bytes())["version"] == 2
    assert target.stat().st_mode & 0o777 == 0o640


def test_collect_public_metadata(updater, cluster):
    site = {
        "slug": "https://example.org",
        "available": False,
        "version": 0,
        "title": "Example",
        "fqdn": "example.org",
        "updated": "2025-03-01",
        "chat": True,
    }
    source = {
        "groups": ["Example (Alias)"],
        "group/Example%20%28Alias%29": [
            {
                "meta": "Résumé",
                "captcha": False,
                "raas": True,
                "javascript_render": False,
                "mail": "a@example.org b@example.org a@example.org",
                "pgp": "A | B",
                "profile": ["https://example.org/profile", ""],
                "locations": [
                    dict(site, source="excluded", screen="excluded"),
                    site,
                    {"slug": "excluded", "private": True},
                ],
            },
            [
                {"discovered": "2025-02-01 03:04:05.123456", "title": "excluded"},
                {"discovered": "2024-01-02T03:04:05+02:00"},
                {"private": True, "discovered": "excluded"},
            ],
        ],
        "notes/": [{"name": "example (alias)"}],
        "crypto/": [{"name": "other"}],
        "raas-rules/": [
            {"name": "example (alias)", "blocks": 2, "latest": "2025-01-01", "has_current": False}
        ],
    }
    groups = updater.collect_groups(source.__getitem__)
    assert "excluded" not in json.dumps(groups)
    assert updater.update_cluster(cluster, groups)
    (entry,) = cluster["values"]
    assert entry["uuid"] == str(uuid5(UUID(cluster["uuid"]), "Example"))
    assert entry["description"] == "Résumé"
    meta = entry["meta"]
    assert meta["synonyms"] == ["Alias"]
    assert meta["links"] == [site["slug"]]
    assert set(meta["refs"]) == {"https://example.org/profile", updater.GROUP_URL + "Example%20%28Alias%29"}
    assert meta["ransomlook-mail"] == ["a@example.org", "b@example.org"]
    assert meta["ransomlook-pgp"] == ["A", "B"]
    assert meta["ransomlook-captcha"] == meta["ransomlook-javascript-render"] == ["false"]
    assert meta["ransomlook-raas"] == meta["ransomlook-has-notes"] == ["true"]
    assert "ransomlook-has-wallets" not in meta
    assert meta["ransomlook-raas-rules-count"] == ["2"]
    assert meta["ransomlook-raas-rules-current"] == ["false"]
    assert meta["ransomlook-fqdn"] == ["example.org"]
    assert list(map(json.loads, meta["ransomlook-locations"])) == [dict(site, group="Example (Alias)")]
    assert meta["ransomlook-post-count"] == ["2"]
    assert meta["ransomlook-first-seen"] == ["2024-01-02T01:04:05Z"]
    assert meta["ransomlook-last-seen"] == ["2025-02-01T03:04:05Z"]
    assert not updater.update_cluster(cluster, groups)
    assert cluster["version"] == 2


def test_shared_groups_preserve_curated_fields(updater, cluster):
    meta = {
        "refs": ["https://example.org", updater.GROUP_URL + "Second"],
        "synonyms": ["First"],
        "ransomlook-mail": ["old"],
        "ransomlook-review": "keep",
    }
    entry = {"value": "Curated", "uuid": "stable", "description": "Original", "meta": meta}
    other = {"value": "Second", "uuid": "other"}
    cluster["values"] = [entry, other]
    groups = {
        "Second": {"post-count": 2, "raas": False},
        "first (New)": {"post-count": 2, "meta": "Alternative", "raas": True},
    }
    assert updater.update_cluster(cluster, groups)
    assert "meta" not in other
    assert entry["uuid"] == "stable" and entry["description"] == "Original"
    assert meta["ransomlook-description"] == ["Alternative"]
    assert meta["refs"][0] == "https://example.org"
    assert meta["synonyms"] == ["First", "Second", "New"]
    assert meta["ransomlook-review"] == "keep"
    assert "ransomlook-mail" not in meta
    assert meta["ransomlook-post-count"] == ["4"]
    assert {json.loads(v)["group"] for v in meta["ransomlook-activity"]} == set(groups)
    assert meta["ransomlook-raas"] == ["false", "true"]
    assert not updater.update_cluster(cluster, dict(reversed(groups.items())))


@pytest.mark.parametrize(
    "response", [[], [{}, []], [{"private": True}, []], [{"locations": [{}]}, []], [{"meta": "test"}, [None]]]
)
def test_bad_responses(updater, response):
    with pytest.raises(ValueError):
        updater.group_summary(response)


def test_cli_replay(tmp_path, monkeypatch, cluster, updater):
    target = tmp_path / "cluster.json"
    snapshot = tmp_path / "snapshot.json"
    target.write_text(json.dumps(cluster))
    args = ["update", "--cluster", str(target)]
    monkeypatch.setattr(sys, "argv", [*args, "--dry-run", "--save-snapshot", str(snapshot)])
    monkeypatch.setattr(updater, "fetch_groups", lambda: {"Example": {"post-count": 0}})
    updater.main()
    assert json.loads(target.read_text()) == cluster
    monkeypatch.setattr(updater, "fetch_groups", Mock(side_effect=AssertionError))
    monkeypatch.setattr(sys, "argv", [*args, "--snapshot", str(snapshot)])
    updater.main()
    output = target.read_bytes()
    assert json.loads(output)["values"][0]["meta"]["ransomlook-post-count"] == ["0"]
    monkeypatch.setattr(updater, "stage_json", Mock(side_effect=AssertionError))
    updater.main()
    assert target.read_bytes() == output


@pytest.mark.parametrize("alias", ["Second", "Earlier"])
@pytest.mark.parametrize("existing", [True, False])
def test_alias_discovered_in_same_refresh(updater, cluster, alias, existing):
    if existing:
        cluster["values"].append({"value": "First", "uuid": "stable"})
    groups = {
        alias.upper(): {"post-count": 3, "captcha": True},
        f"First ({alias})": {"post-count": 2, "raas": True},
    }
    assert updater.update_cluster(cluster, groups)
    (entry,) = cluster["values"]
    assert entry["value"] == "First"
    if existing:
        assert entry["uuid"] == "stable"
    meta = entry["meta"]
    assert [s.casefold() for s in meta["synonyms"]] == [alias.casefold()]
    assert meta["ransomlook-group"] == sorted(groups)
    assert meta["ransomlook-post-count"] == ["5"]
    assert meta["ransomlook-captcha"] == meta["ransomlook-raas"] == ["true"]
    assert not updater.update_cluster(cluster, dict(reversed(groups.items())))
    assert cluster["version"] == 2


def test_new_alias_does_not_override_source_reference(updater, cluster):
    first = {"value": "First", "uuid": "one"}
    other = {"value": "Other", "uuid": "two", "meta": {"refs": [updater.GROUP_URL + "Second"]}}
    cluster["values"] = [first, other]
    groups = {"First (Second)": {"post-count": 2}, "Second": {"post-count": 3}}
    assert updater.update_cluster(cluster, groups)
    assert first["meta"]["ransomlook-post-count"] == ["2"]
    assert other["meta"]["ransomlook-post-count"] == ["3"]


def test_group_references_use_canonical_pages_and_preserve_general_refs(updater, cluster):
    page = updater.GROUP_URL
    meta = {
        "refs": ["https://example.org", page + "Alias One"],
        "ransomlook-reference": [page + "Alias%2FTwo"],
    }
    cluster["values"] = [{"value": "Curated", "uuid": "existing", "meta": meta}]
    groups = {"Alias One": {"profile": ["https://example.org/profile"]}, "Alias/Two": {"raas": False}}
    assert updater.update_cluster(cluster, groups)
    assert len(cluster["values"]) == 1
    assert meta["ransomlook-reference"] == [page + "Alias%20One", page + "Alias%2FTwo"]
    assert meta["refs"] == [
        "https://example.org",
        page + "Alias One",
        "https://example.org/profile",
        page + "Alias%2FTwo",
    ]
    assert not updater.update_cluster(cluster, groups)


def test_profile_entries_that_are_not_urls_are_skipped(updater, cluster):
    profiles = [
        " https://example.org/profile ",
        "# example.org published nov 30 2022",
        "https://",
        "note.txt",
        "http://example.org/a",
    ]
    groups = {"Example": {"profile": profiles}}
    assert updater.update_cluster(cluster, groups)
    (entry,) = cluster["values"]
    assert set(entry["meta"]["refs"]) == {
        "https://example.org/profile",
        "http://example.org/a",
        updater.GROUP_URL + "Example",
    }
    assert not updater.update_cluster(cluster, groups)


def test_malformed_site_urls_are_repaired_in_links(updater, cluster):
    slugs = [
        "http://example.org/",
        "http:// example.org/a",
        "https://example.org/b ",
        "http://ftp://user:pass@192.0.2.1",
        "http:// http://example.org/",
        "tonsite://example.ton",
    ]
    groups = {"Example": {"locations": [{"slug": slug} for slug in slugs]}}
    assert updater.update_cluster(cluster, groups)
    (entry,) = cluster["values"]
    assert entry["meta"]["links"] == [
        "ftp://user:pass@192.0.2.1",
        "http://example.org/",
        "http://example.org/a",
        "https://example.org/b",
        "tonsite://example.ton",
    ]
    # The source records keep the URL exactly as RansomLook reports it.
    assert {json.loads(v)["slug"] for v in entry["meta"]["ransomlook-locations"]} == set(slugs)
    assert not updater.update_cluster(cluster, groups)


def test_merge_relationship_evidence_and_refresh(updater, cluster):
    contact = "ab" * 38
    groups = {
        "nova": {"meta": "Rebrand of RALord", "tox": contact, "session": "05" + "12" * 32},
        "ralord": {"tox": contact.upper(), "session": "05" + "12" * 32},
    }
    assert updater.update_cluster(cluster, groups)
    a, b = cluster["values"]
    for entry, dest in ((a, b), (b, a)):
        assert entry["related"] == [
            {
                "dest-uuid": dest["uuid"],
                "type": "related-to",
                "tags": [
                    'ransomlook:relationship="reported-rebrand"',
                    'ransomlook:relationship="shared-session"',
                    'ransomlook:relationship="shared-tox"',
                ],
            }
        ]
    assert not updater.update_cluster(cluster, dict(reversed(groups.items())))
    groups["nova"] = {"meta": "No longer described as a Rebrand of RALord"}
    updater.update_cluster(cluster, {"nova": groups["nova"]})
    assert a["related"] and b["related"]
    assert updater.update_cluster(cluster, groups)
    assert "related" not in a and "related" not in b
    assert not updater.update_cluster(cluster, groups)


def test_preserve_manual_relationships(updater, cluster):
    manual = {"dest-uuid": "two", "type": "successor-of", "tags": ["reviewed"]}
    cluster["values"] = [
        {"value": "First", "uuid": "one", "related": [manual.copy()]},
        {"value": "Second", "uuid": "two"},
    ]
    groups = {"First": {"mail": "a@example.org"}, "Second": {"mail": "a@example.org"}}
    updater.update_cluster(cluster, groups)
    first, second = cluster["values"]
    assert first["related"] == [manual]
    assert second["related"][0]["tags"] == ['ransomlook:relationship="shared-mail"']
    second["related"][0]["tags"].append("reviewed")
    groups["First"] = {"mail": None}
    updater.update_cluster(cluster, groups)
    assert first["related"] == [manual]
    assert "reviewed" in second["related"][0]["tags"]


def test_distinct_site_threshold_and_unreliable_identifiers(updater, cluster):
    def site(letter):
        host = letter * 56 + ".onion"
        return {"slug": "https://" + host, "fqdn": host}

    common = {
        "locations": [site("a"), site("a")],
        "tox": "unknown",
        "session": "n/a",
        "affiliates": "Shared",
        "mail": "shared@example.org",
    }
    groups = {"One": common.copy(), "Two": common.copy(), "Third": {"mail": "shared@example.org"}}
    updater.update_cluster(cluster, groups)
    assert all("related" not in v for v in cluster["values"])
    for name in ("One", "Two"):
        groups[name]["locations"] = [site("a"), site("b")]
    updater.update_cluster(cluster, groups)
    assert sum(len(v.get("related", [])) for v in cluster["values"]) == 2
    assert cluster["values"][0]["related"][0]["tags"] == ['ransomlook:relationship="shared-fqdn"']


def test_shared_group_entry_never_links_to_itself(updater, cluster):
    groups = {
        "nova": {"meta": "Rebrand of RALord", "mail": "a@example.org"},
        "ralord": {"mail": "a@example.org"},
    }
    cluster["values"] = [{"value": "nova", "uuid": "stable", "meta": {"synonyms": ["ralord"]}}]
    updater.update_cluster(cluster, groups)
    assert len(cluster["values"]) == 1
    assert "related" not in cluster["values"][0]


def actor_entry(*pages):
    return {"value": "Reviewed", "uuid": "actor", "meta": {"ransomlook-reference": list(pages)}}


def test_cross_galaxy_links_and_mixed_replay(updater, cluster):
    page = updater.GROUP_URL
    actor = actor_entry(page + "Sample%20Group", page + "Alias", page + "Sample%20Group")
    actors = {"values": [actor], "version": 5}
    cluster["values"] = [{"value": "Sample Group", "uuid": "item", "meta": {"synonyms": ["Alias"]}}]
    groups = {
        "Sample Group": {"mail": "test@example.org"},
        "Alias": {"raas": False},
        "Other": {"mail": "test@example.org"},
    }
    assert updater.update_galaxies(cluster, groups, actors) == (True, True)
    first, other = cluster["values"]
    assert {edge["dest-uuid"] for edge in first["related"]} == {"actor", other["uuid"]}
    assert len(first["related"]) == 2
    assert actor["related"] == [{"dest-uuid": "item", "type": "related-to", "tags": [updater.ACTOR_TAG]}]
    assert updater.update_galaxies(cluster, groups, actors) == (False, False)
    assert updater.update_galaxies(cluster, None, actors) == (False, False)
    assert (cluster["version"], actors["version"]) == (2, 6)

    actor["meta"]["ransomlook-reference"] = []
    assert updater.update_galaxies(cluster, None, actors) == (True, True)
    assert "related" not in actor
    assert [edge["dest-uuid"] for edge in first["related"]] == [other["uuid"]]


def test_actor_links_require_reviewed_group_pages(updater, cluster):
    url = updater.GROUP_URL + "Shared"
    actor = actor_entry(url + "-other", "https://example.org/group/Shared")
    actor["meta"].update({"refs": [url], "synonyms": ["Shared"]})
    actors = {"values": [actor], "version": 2}
    updater.update_cluster(cluster, {"Shared": {"affiliates": "Reviewed"}})
    assert updater.update_galaxies(cluster, None, actors) == (False, False)
    actor["meta"]["ransomlook-reference"] = [url]
    actor["revoked"] = True
    assert updater.update_galaxies(cluster, None, actors) == (False, False)
    actor["revoked"] = False
    cluster["values"].append(dict(cluster["values"][0], uuid="second"))
    with pytest.raises(ValueError, match="Ambiguous"):
        updater.update_galaxies(cluster, None, actors)


def test_actor_link_preserves_manual_edge_and_review_tags(updater, cluster):
    actor = actor_entry(updater.GROUP_URL + "Group")
    actors = {"values": [actor], "version": 5}
    curated = {"type": "used-by", "dest-uuid": "actor", "tags": ["curated"]}
    cluster["values"] = [{"value": "Group", "uuid": "group", "related": [curated.copy()]}]
    updater.update_cluster(cluster, {"Group": {"raas": False}})
    assert updater.update_galaxies(cluster, None, actors) == (False, True)
    assert cluster["values"][0]["related"] == [curated]
    actor["related"][0]["tags"].append("curated")
    actor["meta"]["ransomlook-reference"].clear()
    assert updater.update_galaxies(cluster, None, actors) == (False, False)
    assert actor["related"][0]["tags"] == [updater.ACTOR_TAG, "curated"]


def test_actor_links_only_and_second_file_failure(tmp_path, monkeypatch, updater, cluster):
    cluster["type"] = "ransomware"
    updater.update_cluster(cluster, {"Example": {"raas": True}})
    actors = {"type": "threat-actor", "version": 1, "values": [actor_entry(updater.GROUP_URL + "Example")]}
    first = tmp_path / "ransomware.json"
    second = tmp_path / "threat-actor.json"
    first.write_text(json.dumps(cluster))
    second.write_text(json.dumps(actors))
    args = ["update", "--actor-links-only", "--cluster", str(first), "--threat-actors", str(second)]
    monkeypatch.setattr(updater, "fetch_groups", Mock(side_effect=AssertionError))
    monkeypatch.setattr(sys, "argv", [*args, "--dry-run"])
    updater.main()
    assert json.loads(first.read_text()) == cluster and json.loads(second.read_text()) == actors
    monkeypatch.setattr(sys, "argv", args)
    with monkeypatch.context() as patch:
        patch.setattr(json, "dump", Mock(side_effect=[None, OSError("disk full")]))
        with pytest.raises(OSError):
            updater.main()
    assert set(tmp_path.iterdir()) == {first, second}
    assert json.loads(first.read_text()) == cluster and json.loads(second.read_text()) == actors
    updater.main()
    assert json.loads(first.read_text())["values"][0]["related"][0]["dest-uuid"] == "actor"
    assert json.loads(second.read_text())["version"] == 2
    monkeypatch.setattr(updater, "stage_json", Mock(side_effect=AssertionError))
    updater.main()
    monkeypatch.setattr(sys, "argv", [*args[:-1], str(first)])
    with pytest.raises(SystemExit):
        updater.main()
