import json
from html import escape
from pathlib import Path


def search_panel(scope=None, categories=()):
    label = "Search this galaxy" if scope else "Search galaxies and clusters"
    root = "../" if scope else "./"
    scope_attr = f' data-scope="{escape(scope)}"' if scope else ""
    category_filter = ""
    if categories:
        options = "".join(f"<option>{escape(category)}</option>" for category in categories)
        category_filter = f"""
  <label>Category
    <select data-category><option value="">All categories</option>{options}</select>
  </label>"""
    return f"""
<section class="galaxy-search" data-root="{root}"{scope_attr} hidden>
  <div class="galaxy-search-controls">
    <label>{label}
      <input type="search" placeholder="Name, alias, external ID or UUID" autocomplete="off">
    </label>{category_filter}
  </div>
  <p role="status"></p>
  <ul class="galaxy-search-results" aria-label="Search results"></ul>
</section>

"""


def galaxy_directory(galaxies):
    cards = []
    for galaxy in galaxies:
        matrix = ' · Matrix' if galaxy.kill_chain_order else ''
        cards.append(
            f'<li data-galaxy-category="{escape(galaxy.category)}">'
            f'<a href="./{escape(galaxy.slug)}/">'
            f'<strong>{escape(galaxy.galaxy_name)}</strong>'
            f'<span>{escape(galaxy.category)} · {len(galaxy.clusters):,} clusters{matrix}</span>'
            f'</a></li>'
        )
    categories = sorted({galaxy.category for galaxy in galaxies}, key=str.casefold)
    return (
        search_panel(categories=categories)
        + '\n<section data-galaxy-directory>\n<h2 id="browse-galaxies">Browse galaxies</h2>\n'
        + '<ul class="galaxy-directory">\n'
        + "\n".join(cards)
        + "\n</ul>\n</section>\n\n"
    )


def write_search_index(path, galaxies):
    index = []
    for galaxy in galaxies:
        clusters = []
        for cluster in galaxy.clusters.values():
            meta = cluster.meta or {}
            terms = []
            for key in ("synonyms", "external_id", "external-id"):
                values = meta.get(key, [])
                terms.extend(values if isinstance(values, list) else [values])
            clusters.append([cluster.value, cluster.uuid, [v for v in terms if isinstance(v, str)]])
        index.append([galaxy.slug, galaxy.galaxy_name, galaxy.category, clusters])
    Path(path, "galaxy-search.json").write_text(
        json.dumps(index, ensure_ascii=False, separators=(",", ":")), encoding="utf-8"
    )
