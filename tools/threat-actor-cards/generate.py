"""Refresh the standalone deck. Only --ai with a positive limit makes API requests."""

import argparse
import base64
import json
import os
import subprocess
import sys
from pathlib import Path
from urllib.request import HTTPRedirectHandler, Request, build_opener

ROOT = Path(__file__).resolve().parent
MKDOCS = ROOT.parent / "mkdocs"
sys.path.insert(0, str(MKDOCS))
from modules.cards import actor_index, gallery, write_cards, write_changed


class NoRedirect(HTTPRedirectHandler):
    """Keep the authenticated request on the fixed HTTPS image endpoint."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def request_portrait(name):
    """Send only a name and style instructions, never cluster metadata."""
    prompt = (
        "Create a unique symbolic portrait inspired by this codename: " + json.dumps(name) +
        ". Interpret it visually. Use a distinct fictional guardian or object for numeric names. "
        "Painterly fantasy espionage strategy card art, richly detailed oil painting, cinematic "
        "chiaroscuro, jewel tones, dramatic landscape. Center the subject, eyes in the upper middle. "
        "No lettering, no logo, no borders, no real people."
    )
    body = dict(model="gpt-image-1", prompt=prompt, size="1024x1024", quality="medium",
                output_format="jpeg", n=1)
    request = Request("https://api.openai.com/v1/images/generations",
                      data=json.dumps(body).encode(), headers={
                          "Content-Type": "application/json",
                          "Authorization": "Bearer " + os.environ["OPENAI_API_KEY"],
                      })
    with build_opener(NoRedirect).open(request, timeout=300) as response:
        return base64.b64decode(json.load(response)["data"][0]["b64_json"], validate=True)


def fill_missing(by_id, directory, limit, only=None):
    if only and only not in by_id:
        raise ValueError(f"Unknown actor UUID {only}")
    directory.mkdir(parents=True, exist_ok=True)
    created = 0
    for uid, actor in by_id.items():
        path = directory / f"{uid}.jpg"
        if created >= limit:
            break
        if path.exists() or (only and only != uid):
            continue
        data = request_portrait(actor["value"])
        if not (data.startswith(b"\xff\xd8") and data.endswith(b"\xff\xd9")):
            raise ValueError(f"Expected a JPEG portrait for {uid}")
        temp = path.with_suffix(".tmp")
        temp.write_bytes(data)
        temp.replace(path)
        created += 1
    return created


def standalone(cards):
    assets = MKDOCS / "site/docs/01_attachements"
    css = (assets / "stylesheets/cards.css").read_text()
    js = (assets / "javascripts/cards.js").read_text()
    return f"""<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Threat actor cards · MISP Galaxy</title>
<style>
body {{background:#11131c;color:#fff4dc;font:16px system-ui;max-width:1600px;margin:2rem auto;padding:0 4vw}}
h1 {{font: bold clamp(28px,3vw,48px) Georgia,serif}}
a {{color:#e6c482}}
{css}
.actor-grid {{grid-template-columns:repeat(auto-fill,minmax(min(100%,310px),1fr))}}
</style>
<h1>Threat Actor Codex</h1>
{gallery(cards, standalone=True)}
<script>{js}</script></html>
"""


def archive_retired(root, retired):
    for uid in retired:
        if not uid or not all(c in "0123456789abcdef-" for c in uid):
            continue
        for ext in (".svg", ".png"):
            old = root / "cards" / (uid + ext)
            if old.exists():
                (root / "archive").mkdir(exist_ok=True)
                old.replace(root / "archive" / old.name)


def export_pngs(output, cards):
    for uid in cards:
        svg = output / f"{uid}.svg"
        png = svg.with_suffix(".png")
        if not png.exists() or png.stat().st_mtime < svg.stat().st_mtime:
            subprocess.run(["inkscape", str(svg), "--export-width=1260",
                            "--export-filename=" + str(png)], check=True)


def argument_parser():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--galaxy", type=Path, default=ROOT.parents[1] / "clusters/threat-actor.json")
    parser.add_argument("--output", type=Path, default=ROOT, help="Deck root containing cards/ and portraits/")
    parser.add_argument("--ai", type=int, default=0, help="Maximum new paid OpenAI Images requests")
    parser.add_argument("--actor", help="Limit paid generation to this UUID")
    parser.add_argument("--png", action="store_true", help="Also export PNGs using Inkscape")
    parser.add_argument("--check", action="store_true", help="Fail if any actor lacks a portrait")
    return parser


def main():
    parser = argument_parser()
    args = parser.parse_args()
    if args.ai < 0 or (args.actor and not args.ai):
        parser.error("Use --actor with a positive --ai limit.")
    if args.ai and not os.getenv("OPENAI_API_KEY"):
        parser.error("Set OPENAI_API_KEY for paid image generation.")
    root = args.output.resolve()
    actors = json.loads(args.galaxy.read_text(encoding="utf-8"))["values"]
    index = actor_index(actors)
    if not index:
        parser.error("Empty galaxy")
    root.mkdir(exist_ok=True, parents=True)
    serials = root / "serials.txt"
    numbers = serials.read_text().splitlines() if serials.exists() else []
    numbers.extend(sorted(index.keys() - set(numbers)))
    write_changed(serials, "".join(uid + "\n" for uid in numbers))
    created = fill_missing(index, root / "portraits", args.ai, args.actor)
    output = root / "cards"
    cards, updated = write_cards(actors, output, root)
    write_changed(output / "index.html", standalone(cards))
    archive_retired(root, set(numbers) - cards.keys())
    if args.png:
        export_pngs(output, cards)
    missing = index.keys() - cards.keys()
    print(f"{len(cards)} cards, {created} new portraits, {updated} SVGs updated, {len(missing)} pending")
    if args.check and missing:
        for uid in sorted(missing):
            print(uid, index[uid]["value"])
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
