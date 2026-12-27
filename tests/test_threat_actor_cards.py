import importlib.util
import json
import subprocess
import sys
from io import BytesIO
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import HTTPSHandler
from urllib.response import addinfourl

import pytest
from defusedxml import ElementTree

TOOLS = Path(__file__).resolve().parents[1] / "tools"
FIRST = "5b4ee3ea-eee3-4c8e-8323-85ae32658754"
SECOND = "f512de42-f76b-40d2-9923-59e7dbdfec35"


@pytest.fixture
def generator(monkeypatch):
    monkeypatch.syspath_prepend(str(TOOLS / "threat-actor-cards"))
    spec = importlib.util.spec_from_file_location("generate_cards", TOOLS / "threat-actor-cards/generate.py")
    script = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(script)
    return script


def test_card_cache_survives_rename_and_reordering(generator, tmp_path, monkeypatch):
    actors = [{"uuid": FIRST, "value": "A&B", "description": "<title>"},
              {"uuid": SECOND, "value": "Other", "meta": {"synonyms": ["one", "two"]}}]
    (tmp_path / "serials.txt").write_text(f"{FIRST}\n{SECOND}\n")
    portraits = tmp_path / "portraits"
    output = tmp_path / "cards"
    requests = []

    def mock_api(name):
        requests.append(name)
        return b"\xff\xd8" + name.encode() + b"\xff\xd9"

    monkeypatch.setattr(generator, "request_portrait", mock_api)
    index = generator.actor_index(actors)
    assert generator.fill_missing(index, portraits, 0) == 0
    assert generator.fill_missing(index, portraits, 1) == 1
    cards, count = generator.write_cards(actors, output, tmp_path)
    assert count == 1 and set(cards) == {FIRST}
    assert "A&amp;B" in generator.gallery(cards)
    svg = output / f"{FIRST}.svg"
    ElementTree.parse(svg)
    assert generator.write_cards(actors, output, tmp_path)[1] == 0

    actors[0]["value"] = "Renamed"
    assert generator.fill_missing(generator.actor_index(actors), portraits, 10) == 1
    assert requests == ["A&B", "Other"]
    assert generator.write_cards(actors[::-1], output, tmp_path)[1] == 2
    assert "Renamed" in svg.read_text() and ">0001<" in svg.read_text()
    assert generator.fill_missing(index, portraits, 10) == 0


def test_invalid_records_are_rejected(generator):
    actor = {"value": "Name", "uuid": FIRST}
    with pytest.raises(ValueError):
        generator.actor_index([actor, actor])
    with pytest.raises(ValueError):
        generator.actor_index([dict(actor, uuid="../outside")])


def test_portrait_request_rejects_redirect(generator, tmp_path, monkeypatch):
    calls = []

    def redirect(handler, request):
        calls.append(request.full_url)
        response = addinfourl(BytesIO(), {"location": "https://example.org/"}, request.full_url, 302)
        response.msg = "Found"
        return response

    monkeypatch.setenv("OPENAI_API_KEY", "test-only")
    monkeypatch.setattr(HTTPSHandler, "https_open", redirect)
    with pytest.raises(HTTPError) as error:
        generator.fill_missing({FIRST: {"value": "Example"}}, tmp_path, 1)
    assert error.value.code == 302
    assert calls == ["https://api.openai.com/v1/images/generations"]
    assert not list(tmp_path.iterdir())


def test_failed_generation_does_not_poison_cache(generator, tmp_path, monkeypatch):
    monkeypatch.setattr(generator, "request_portrait", lambda name: b"bad")
    with pytest.raises(ValueError):
        generator.fill_missing({FIRST: {"value": "Example"}}, tmp_path, 1)
    assert not list(tmp_path.iterdir())


def test_mkdocs_cards_are_opt_in(tmp_path):
    work = tmp_path / "tools/mkdocs"
    docs = work / "site/docs"
    docs.mkdir(parents=True)
    for directory in ("clusters", "galaxies", "doc/images"):
        (tmp_path / directory).mkdir(parents=True)
    (tmp_path / "doc/images/misp-galaxy-logo.png").touch()
    (tmp_path / "clusters/threat-actor.json").write_text(json.dumps({
        "name": "Threat Actor", "authors": [], "description": "Example galaxy",
        "values": [{"uuid": FIRST, "value": "APT28"}],
    }))
    command = [sys.executable, str(TOOLS / "mkdocs/generator.py")]
    page = docs / "threat-actor/index.md"
    gallery = page.parent / "cards"

    subprocess.run(command, cwd=work, check=True)
    default = page.read_text()
    assert f'cluster-{FIRST}' in default
    assert "cards/" not in default
    assert not gallery.exists()

    subprocess.run([*command, "--with-threat-actor-cards"], cwd=work, check=True)
    assert "./cards/index.md" in page.read_text()
    assert f"./cards/{FIRST}.svg" in page.read_text()
    assert (gallery / f"{FIRST}.svg").is_file()
    assert (gallery / "index.md").is_file()

    subprocess.run(command, cwd=work, check=True)
    assert page.read_text() == default
    assert not gallery.exists()


def test_gallery_cleanup_preserves_unrelated_files(generator, tmp_path):
    from modules.cards import remove_gallery, write_gallery

    write_gallery([{"uuid": FIRST, "value": "APT28"}], tmp_path)
    gallery = tmp_path / "threat-actor/cards"
    custom = gallery / "custom.svg"
    custom.write_text("<svg/>")
    remove_gallery(tmp_path)
    assert list(gallery.iterdir()) == [custom]


def test_gallery_links_and_cached_artwork(generator, tmp_path):
    from modules.cards import ROOT, write_gallery

    actors = json.loads((TOOLS.parent / "clusters/threat-actor.json").read_text())["values"]
    keys = write_gallery(actors, tmp_path)
    gallery = (tmp_path / "threat-actor/cards/index.md").read_text()
    assert FIRST in keys
    assert f'./{FIRST}.svg' in gallery
    assert f'../#cluster-{FIRST}' in gallery
    assert gallery.count('loading="lazy"') == len(keys)
    assert len({(ROOT / "portraits" / f"{uid}.jpg").read_bytes() for uid in keys}) == len(keys)


@pytest.mark.parametrize("meta, expected", [
    ({}, []),
    ({"refs": ["https://example.org"]}, []),
    ({"references": ["one", "two"]}, []),
    ({"motive": "Espionage"}, ["FOCUS", "Espionage"]),
    ({"cfr-type-of-incident": ["Espionage", "Sabotage"]}, ["FOCUS", "Espionage +1"]),
])
def test_card_omits_reference_counts(generator, meta, expected):
    from modules.cards import render

    svg = render({"uuid": FIRST, "value": "Example", "meta": meta}, 1, "", "")
    row = [text.text for text in ElementTree.fromstring(svg).findall("{*}text")
           if text.get("y") in ("557", "599")]
    assert row == ["ATTRIBUTION", "Unspecified", *expected]


def test_long_name_uses_both_title_lines(generator):
    from modules.cards import render

    name = "Jiangsu Province Ministry of State Security"
    svg = render({"uuid": FIRST, "value": name}, 1, "", "")
    lines = [text.text for text in ElementTree.fromstring(svg).findall("{*}text")
             if text.get("x") == "315"]
    assert " ".join(lines) == name
