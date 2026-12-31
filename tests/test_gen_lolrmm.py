import json
from pathlib import Path

from tools.gen_lolrmm import build_meta

ROOT = Path(__file__).resolve().parents[1]


def test_notes_after_links_are_not_part_of_refs():
    entry = {
        "References": ["https://example.org/docs - DOA as of 2024", "https://example.org/a"],
        "Details": {"Website": "https://example.org domain for sale in 2024"},
    }
    assert build_meta(entry)["refs"] == [
        "https://example.org/docs", "https://example.org/a", "https://example.org",
    ]


def test_missing_website_adds_no_ref():
    assert "refs" not in build_meta({"Details": {"Website": None}})


def test_cluster_refs_contain_only_links():
    cluster = json.loads((ROOT / "clusters/rmm-tool.json").read_text(encoding="utf-8"))
    refs = [ref for value in cluster["values"] for ref in value.get("meta", {}).get("refs", [])]
    assert [ref for ref in refs if " " in ref] == []
