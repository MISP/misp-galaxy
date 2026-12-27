# Threat actor cards

Each card combines the current [threat actor cluster](../../clusters/threat-actor.json) with one cached illustration. The illustrations are fictional interpretations of codenames. They do not identify people, group members or countries. Names with little visual meaning, including numbered identifiers, use individually assigned symbolic subjects.

| Wet Panda | Foxy Panda | Spicy Panda | Lotus Panda |
| --- | --- | --- | --- |
| ![Wet Panda](portraits/ba8973b2-fd97-4aa7-9307-ea4838d96428.jpg) | ![Foxy Panda](portraits/41c15f08-a646-49f7-a644-1bebbf7a4dcd.jpg) | ![Spicy Panda](portraits/4959652d-72fa-46e4-be20-4ec686409bfb.jpg) | ![Lotus Panda](portraits/32fafa69-fe3c-49db-afd4-aac2664bcf0d.jpg) |

## Render locally

Run from this directory using Python 3.11+ and preferably the [MkDocs environment](../mkdocs/README.md). Babel, included there, expands ISO country codes into English names. Without it, the standalone script prints the codes.

```sh
python3 generate.py --check
```

Open `cards/index.html`. Search by name, alias, country or UUID. Select an image to open its standalone SVG or the name to visit its cluster. The optional `--png` switch uses Inkscape to export 1260 × 1760 PNGs. The SVG text scales independently from the embedded raster illustration. For the prototype command, `node generate.cjs` forwards arguments to Python.

## Add a portrait

1. Run `python3 generate.py --check` to list missing UUIDs. The command renders available cards and exits nonzero if artwork is pending.
2. Place an illustration at `portraits/<uuid>.jpg`. Use a JPEG, ideally close to 596 × 504 in aspect ratio, with the subject centered slightly above the middle and no lettering. Leave room at the bottom for the name. Alternatively, request a new AI illustration as described below.
3. Run the check again. Review the image, its card and the updated gallery. Commit the new JPEG and `serials.txt`. Do not commit the generated gallery or cards.

The line number in `serials.txt` assigns a persistent collection number. Append new UUIDs and keep retired rows in place. The cache key is the cluster UUID, so a rename or metadata edit retains the portrait. The generator updates SVGs only when their contents change. It moves retired standalone cards into `archive/` and keeps their art. The site only includes current actors with artwork. Use `--galaxy FILE --output DIRECTORY` to maintain a separate deck and portrait cache.

## Optional paid generation

Only the standalone tool accepts `--ai`. Set `OPENAI_API_KEY` in the environment. The command sends the actor name and a style prompt to the OpenAI Images API. Check the names are suitable for external processing. Each request can incur charges.

```sh
python3 generate.py --ai 5
python3 generate.py --ai 1 --actor UUID
```

The limit caps new requests per invocation. Both modes skip every existing JPEG, including manually supplied portraits. Successful responses are cached individually before continuing. Errors stop the run without automatic retries. Keep one writer per deck. To replace a portrait, supply a new JPEG directly or move the old JPEG aside before requesting another one.

## Website and sources

The [MkDocs generator](../mkdocs/generator.py) and standalone tool share the [renderer](../mkdocs/modules/cards.py). Website cards are disabled by default. To [enable the gallery](../mkdocs/README.md#threat-actor-cards), run `python3 generator.py --with-threat-actor-cards` from `tools/mkdocs` before building MkDocs. This adds `/threat-actor/cards/` and links from the threat actor entries. Website builds leave the standalone deck and portrait cache untouched. Missing art does not block publication of the cluster.

Attribution uses the galaxy country field. Focus uses the first CFR incident type or motive. When neither is available, attribution takes the full row. Names matching ATT&CK group IDs come from synonyms. Extra values are marked with a plus count. Descriptions are abbreviated. See the galaxy entry for references and full context.

The initial JPEGs are individual AI-generated illustrations, including the three original sample portraits. The [white horizontal MISP logo](https://github.com/MISP/visual-identity/blob/main/2.0/misp/1_horizontal/3_monochrome/svg/misp-logo-main-rvb-_hori-%20white.svg) is © MISP Project, CC BY, embedded unmodified. See the [visual identity guidelines](https://github.com/MISP/visual-identity).
