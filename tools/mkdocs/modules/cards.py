"""Render self-contained threat actor cards from local, UUID-keyed artwork."""

import base64
import re
from html import escape
from pathlib import Path
from uuid import UUID

try:
    from babel import Locale
except ImportError:  # Standalone builds can display the ISO code instead.
    Locale = None

ROOT = Path(__file__).resolve().parents[2] / "threat-actor-cards"
COUNTRIES = Locale("en").territories if Locale else {}
ACCENTS = ("#d7afff", "#ffb467", "#7ce6ce", "#f7a8a2", "#98d5ff", "#f2d284")
GOLD = "#e6c482"
CREAM = "#fff4dc"
CREDIT = ('Symbolic illustrations generated with AI. Logo © '
          '<a href="https://github.com/MISP/visual-identity/tree/main/2.0/misp">MISP Project</a> (CC BY).')


def clean(value):
    return " ".join(str(value or "").split())


def strings(values):
    if not isinstance(values, list):
        values = [values]
    return [clean(value) for value in values if clean(value)]


def measure(value):
    """Approximate proportional type widths in ems, leaving space for fallback fonts."""
    return sum(
        0.35 if c in " iIl.,:;!'|()" else
        0.98 if c in "MWmw@%&" or ord(c) > 1024 else
        0.77 if c.isupper() else 0.65
        for c in value
    )


def wrap(value, limit, rows):
    lines = []
    remaining = value
    while remaining and len(lines) < rows:
        part = remaining[:int(limit / 0.35) + 1]
        while measure(part) > limit:
            part = part[:-1]
        if part == remaining:
            lines.append(part)
            break
        if len(lines) == rows - 1:
            part = part[:-2].rstrip()
            lines.append((part.rpartition(" ")[0] or part) + "…")
            break
        part = part.rpartition(" ")[0] or part
        lines.append(part)
        remaining = remaining[len(part):].strip()
    return lines


def text(x, y, value, size, color=CREAM, bold=False, anchor="start", serif=False, tracking=0):
    family = "Liberation Serif, Times New Roman, serif" if serif else "DejaVu Sans, sans-serif"
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="{family}" '
            f'font-size="{size}" font-weight="{700 if bold else 400}" letter-spacing="{tracking}" '
            f'fill="{color}">{escape(str(value))}</text>')


def field(x, width, label, value, accent):
    size = max(18, min(27, int(width / (1.1 * measure(value)))))
    fitted = wrap(value, width / size / 1.1, 1)[0]
    return (text(x, 557, label, 16, accent, True, tracking=2)
            + text(x, 599, fitted, size, bold=True))


def attribution_and_focus(meta, accent):
    country = clean(meta.get("country"))
    country = COUNTRIES.get(country, country) if country else "Unspecified"
    topics = strings(meta.get("cfr-type-of-incident") or meta.get("motive"))
    if not topics:
        return field(45, 540, "ATTRIBUTION", country, accent)
    focus = topics[0] + (f" +{len(topics)-1}" if len(topics) > 1 else "")
    return (field(45, 235, "ATTRIBUTION", country, accent)
            + "\n" + field(302, 277, "FOCUS", focus, accent))


def encoded(path):
    return base64.b64encode(path.read_bytes()).decode("ascii")


def render(actor, serial, portrait, logo):
    meta = actor.get("meta") or {}
    canonical = clean(actor["value"])
    synonyms = strings(meta.get("synonyms"))
    name = "Fancy Bear" if canonical == "APT28" and "Fancy Bear" in synonyms else canonical
    aliases = [a for a in dict.fromkeys([canonical, *synonyms]) if a.casefold() != name.casefold()]
    groups = [a for a in aliases if re.fullmatch(r"G[0-9]{4}", a)]
    names = [a for a in aliases if a not in groups]
    footer = "TA / " + actor["uuid"][:8].upper()
    if groups:
        footer = "ATT&CK / " + groups[0] + (f" +{len(groups)-1}" if len(groups) > 1 else "")
    accent = ACCENTS[(serial - 1) % len(ACCENTS)]
    size = min(64, max(35, int(520 / measure(name))))
    title = wrap(name, 520 / size, 2)
    while title[-1].endswith("…") and size > 24:
        size -= 1
        title = wrap(name, 520 / size, 2)
    headings = "".join(
        text(315, 488 - (len(title)-1-i)*41, line, size, CREAM, True, "middle", True)
        for i, line in enumerate(title)
    )
    also = ""
    for alias in names[:3]:
        candidate = "  ·  ".join(filter(None, (also, alias)))
        if measure(candidate) * 23 > 525:
            break
        also = candidate
    if not also and names:
        also = wrap(names[0], 22, 1)[0]
    description = clean(actor.get("description")) or "No description in this galaxy record."
    lines = wrap(description, 22.8, 2 if also else 3)
    body = "".join(text(45, (743 if also else 704) + 31*i, line, 23, "#d4d5dd")
                   for i, line in enumerate(lines))
    return f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="630" height="880" viewBox="0 0 630 880" role="img">
<title>{escape(name)}</title><desc>MISP Galaxy {actor['uuid']} • AI illustration • Logo © MISP Project, CC BY</desc>
<defs><clipPath id="window"><rect x="17" y="17" width="596" height="504" rx="18"/></clipPath>
<linearGradient id="veil" x2="0" y2="1"><stop stop-color="#0e1018" stop-opacity=".1"/><stop offset=".54" stop-color="#0e1018" stop-opacity="0"/><stop offset=".92" stop-color="#0e1018" stop-opacity=".94"/><stop offset="1" stop-color="#0e1018"/></linearGradient></defs>
<rect width="630" height="880" rx="34" fill="#0e1018"/>
<g clip-path="url(#window)">
<image x="17" y="17" width="596" height="504" preserveAspectRatio="xMidYMid slice" xlink:href="data:image/jpeg;base64,{portrait}"/>
<rect width="630" height="522" fill="url(#veil)"/>
</g>
<rect x="16" y="16" width="598" height="848" fill="none" stroke="#bea06a" stroke-width="2" rx="19"/>
<path d="M37 16 H127 V85 L82 104 L37 85Z" fill="#10111b" stroke="{GOLD}" stroke-width="2"/>
{text(82, 67, f"{serial:04d}", 25, GOLD, True, "middle", True)}
{headings}
<path d="M43 517 H299 M331 517 H587 M43 629 H587 M43 793 H587" stroke="#a78b5f" stroke-width="1.5"/>
<path d="M315 507 l10 10 -10 10 -10 -10Z" fill="{accent}"/>
{attribution_and_focus(meta, accent)}
{text(45, 665, "ALSO KNOWN AS" if also else "PROFILE", 16, accent, True, tracking=2)}
{text(45, 700, also, 23) if also else ""}
{body}
<image x="35" y="806" width="132" height="40" xlink:href="data:image/svg+xml;base64,{logo}"/>
{text(176, 833, "THREAT ACTOR CODEX", 15, GOLD, True, tracking=1)}
{text(586, 834, footer, 16, accent, True, "end")}
</svg>"""


def write_changed(path, content):
    data = content.encode("utf-8")
    if path.exists() and path.read_bytes() == data:
        return False
    path.write_bytes(data)
    return True


def actor_index(actors):
    by_id = {}
    for actor in actors:
        uid = actor["uuid"]
        if str(UUID(uid)) != uid or uid in by_id or not clean(actor["value"]):
            raise ValueError(f"Invalid or duplicate actor {uid}")
        by_id[uid] = actor
    return by_id


def write_cards(actors, output, root=ROOT):
    """Skip missing art so publishing a new cluster never requires API access."""
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    by_id = actor_index(actors)
    serials = (root / "serials.txt").read_text().splitlines()
    if len(set(serials)) != len(serials):
        raise ValueError("Duplicate card numbers for a UUID")
    serials.extend(sorted(by_id.keys() - set(serials)))
    logo = encoded(ROOT / "assets/misp.svg")
    cards = {}
    changed = 0
    for number, uid in enumerate(serials, 1):
        art = root / "portraits" / f"{uid}.jpg"
        if uid not in by_id or not art.exists():
            continue
        actor = by_id[uid]
        card = render(actor, number, encoded(art), logo)
        changed += write_changed(output / f"{uid}.svg", card)
        cards[uid] = actor
    return cards, changed


def gallery(cards, standalone=False):
    tiles = []
    for uid, actor in cards.items():
        name = escape(clean(actor["value"]))
        meta = actor.get("meta") or {}
        country = clean(meta.get("country"))
        terms = [actor["value"], uid, *strings(meta.get("synonyms")), country, COUNTRIES.get(country, "")]
        search = escape(" ".join(terms))
        link = f"https://misp-galaxy.org/threat-actor/#cluster-{uid}" if standalone else f"../#cluster-{uid}"
        tiles.append(
            f'<div data-card="{search}"><a href="./{uid}.svg">'
            f'<img src="./{uid}.svg" loading="lazy" decoding="async" width="630" height="880" '
            f'alt="View card for {name}"></a><a href="{link}">{name} →</a></div>'
        )
    return f"""
<section class="actor-deck">
  <div class="actor-filter" hidden>
    <label>Filter cards <input type="search" placeholder="Name, alias, country or UUID"></label>
    <output aria-live="polite">{len(cards):,} cards</output>
  </div>
  <div class="actor-grid">
{chr(10).join(tiles)}
  </div>
  <small>{CREDIT}</small>
</section>
"""


def prune_card_files(output, keep=()):
    for path in output.glob("*.svg"):
        if path.stem in keep or not path.is_file():
            continue
        if re.fullmatch(r"[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}", path.stem):
            path.unlink()


def remove_gallery(docs):
    """Prevent MkDocs from republishing cards left by an earlier opt-in build."""
    output = Path(docs) / "threat-actor" / "cards"
    if not output.is_dir() or output.is_symlink() or output.parent.is_symlink():
        return
    index = output / "index.md"
    if index.is_file() and index.read_text(encoding="utf-8").startswith("---\ntemplate: cards.html\n"):
        index.unlink()
    pages = output / ".pages"
    if pages.is_file() and pages.read_text(encoding="utf-8") == "hide: true\n":
        pages.unlink()
    prune_card_files(output)
    if not any(output.iterdir()):
        output.rmdir()


def write_gallery(actors, docs):
    output = Path(docs) / "threat-actor" / "cards"
    cards, _ = write_cards(actors, output)
    prune_card_files(output, cards)
    write_changed(output / ".pages", "hide: true\n")
    write_changed(output / "index.md", (
        "---\ntemplate: cards.html\n---\n\n# Threat actor cards\n\n[All threat actors](../index.md)\n\n"
        "Select a card to open its full-size SVG or the name below it to read the galaxy entry.\n\n"
        + gallery(cards)
    ))
    return set(cards)
