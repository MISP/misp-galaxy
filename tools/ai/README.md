# AI model and inference provider galaxies

Use `misp-galaxy:ai-model="deepseek-v4-1-flash"` when an artifact identifies
the model family. Add `misp-galaxy:inference-provider="OpenRouter"` only when
the evidence also identifies that service. Keep the original identifier, API
host and observation time in the event. An alias can move between releases.
Catalog inclusion alone says nothing about malicious activity.

## Regeneration

Run these commands from the repository root with Python 3.10 or later.
The generator uses only the standard library. The default build works offline
and writes both galaxy definitions and both clusters.

```sh
python3 tools/gen_ai.py
(cd tools && python3 update_README_with_index.py)
```

The checked-in baseline comes from [seed.json](seed.json) and covers the
identifiers proposed in [issue #1341](https://github.com/MISP/misp-galaxy/issues/1341).
Edit the seed to add reviewed entries. To generate a larger catalog, select
sources individually or use `--all`. Stage it separately for review.

```sh
python3 tools/gen_ai.py --ollama --ollama-tags --output-dir build/ollama
python3 tools/gen_ai.py --all --output-dir build/ai
```

| Flag | Source | Data used |
| --- | --- | --- |
| `--ollama` | [Ollama library](https://ollama.com/library) | Public model family links from the HTML listing |
| `--ollama-tags` | [Ollama tags](https://ollama.com/api/tags) | Hosted model names and tags, also accepts saved Ollama API responses |
| `--openrouter` | [OpenRouter models](https://openrouter.ai/api/v1/models) | Publisher-qualified IDs, routing variants, open-weight flags and model cards |
| `--models-dev` | [models.dev](https://models.dev/api.json) | Provider names, documented API hosts and documentation links |

Downloads use only the HTTPS endpoints listed above and reject redirects.
Pass a local file path after a source flag to use a snapshot. For a local
Ollama instance, save the response from `/api/tags` and pass that file to
`--ollama-tags`.
The following example works offline with all four inputs saved locally.

```sh
python3 tools/gen_ai.py --output-dir build/ai \
  --ollama library.html --ollama-tags tags.json \
  --openrouter models.json --models-dev providers.json
```

Each run rebuilds the two galaxies from the seed and **only the selected
sources**. Use the same flags for refreshes. Omitting a source removes its
unreviewed additions. Copy entries worth retaining to the seed, including
retired identifiers needed for historical investigations. Check the diff
before publishing. A fresh directory starts at version 1. In an existing
directory each changed document increments its own version. UUIDs derive
from the galaxy type and canonical value, independent of source order.

## Matching rules

- Keep the canonical value stable. Add observed spellings to `synonyms`.
  Preserve modified models as separate values. `base-model` names the parent
  without assigning the modification to its developer.
- Ollama tags such as `gpt-oss:20b` are searchable spellings of a family.
  Check local or private model names before sharing an export.
- OpenRouter publisher prefixes are significant. Only merge known identifiers
  using seed synonyms or [openrouter-aliases.json](openrouter-aliases.json)
  for matches outside the seed. Routes such as `:free`, `:tee` and `:batch`
  are synonyms. Router policies and moving `~` pointers are skipped.
- `publisher` records the OpenRouter namespace. Record verified developers
  separately. `open-weights` describes availability, not license permissions.
  Leave uncertain fields absent or unknown.
- The provider importer uses concrete HTTPS API hostnames. A provider's
  documentation URL alone cannot establish its API host. Plans on the same
  domain become synonyms. A curated provider can list multiple domains.
  Country codes refer to the organization, not the location of an inference
  request. Review shared domains and provider names before promoting entries.

Run `python3 -m pytest -q tests/test_gen_ai.py` for offline regression tests.
After committing, run `./validate_all.sh` as described in
[CONTRIBUTE.md](../../CONTRIBUTE.md).
