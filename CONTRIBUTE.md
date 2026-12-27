## How to contribute?

In the world of threat intelligence, various models and approaches exist to categorize, classify, or describe threat actors, threats, or activity groups. We welcome new methodologies for describing threat intelligence, as the galaxy model allows you to integrate the ones you rely on or trust for your organization or community.

Feel free to fork the project, update or create new elements or clusters, and submit a pull request.

We recommend to validate the JSON file using [jq](https://stedolan.github.io/jq/) and [validate_all.sh](https://github.com/MISP/misp-galaxy/blob/master/validate_all.sh) before doing a pull-request.

### Recommendations per Galaxy Cluster

If you want to contribute to an existing galaxy cluster, we advise you to review some of the guidelines:

- If the galaxy is automatically generated from an original source (e.g., MITRE ATT&CK or similar), we recommend using the associated tools available in [./tools](https://github.com/MISP/misp-galaxy/tree/main/tools) to update and generate the galaxy.
- If the galaxy is manually maintained in this repository, such as the [threat-actor](https://github.com/MISP/misp-galaxy/blob/main/clusters/threat-actor.json) cluster, you can directly update the JSON cluster, use [jq_all_the_things](https://github.com/MISP/misp-galaxy/blob/main/jq_all_the_things.sh), and make a pull request (PR).

#### Meta and Recommendations for Specific Clusters

##### `ai-model` and `inference-provider` MISP Galaxies

Update the [curated entries](tools/ai/seed.json) and run `python3 tools/gen_ai.py`.
The [generator guide](tools/ai/README.md) covers optional imports from Ollama, OpenRouter and models.dev, alias matching and offline regeneration.

##### `aof` MISP Galaxy

Use an AOF tag when evidence identifies a framework or agent. Record the
model and inference provider separately when known. A software name alone
does not identify the operator or establish malicious use.

Use Python 3.10+ and PyYAML (in `tools/requirements.txt`) to refresh
[the cluster](clusters/aof.json) from the repository root.

```sh
python3 tools/update_aof.py --dry-run --list-candidates
python3 tools/update_aof.py
```

The updater reads the [agent catalog](https://www.offensive.agency/api/v1/agents)
and the Plum Antibodies `main` archive. It adds tracked projects and projects
with a matching rule. Review other candidates before adding them with
`--include SLUG` (repeatable). To work offline, pass both
`--catalog /path/to/agents.json` and `--plum-tags /path/to/Plum-Antibodies/tags`.
Use `--cluster /path/to/aof.json` to update a separate copy in place.

The script preserves existing tags, UUIDs, descriptions and relationships.
It adds renamed projects' new names as aliases and refreshes repository
owners only when the provider is unknown or already a repository owner.
It increments the cluster version only on change and regenerates the README
when the repository cluster's entry count changes. Review the diff and
refine the initial descriptions and classifications for new entries.

Check the project's name, aliases and publisher against the sources in
`meta.refs`. Set `meta.provider`
to the publishing organization, research authors or source repository owner
and specify which in `meta.provider-type`. Use `Unknown` and `unknown`
respectively when the sources do not identify a publisher. A repository
owner may be a maintainer of a fork. Keep distinct projects separate even
when their names match.

Use `meta.type` to distinguish assessment frameworks from research projects,
competition frameworks, assistants, integrations and general-purpose agents.
Include a supporting component when reporting identifies it as part of an
agent workflow. Omit standalone tool adapters, model gateways and collections
of prompts. Keep observations about individual deployments in MISP events.

The updater matches [Plum Antibodies](https://github.com/D4-project/Plum-Antibodies/tree/main/tags)
by the exact offensive.agency agent or fork profile in the rule references.
If there is no profile, it accepts a unique GitHub repository match. It
stops on conflicting matches and reports missing rules for manual review
without deleting them. For each match, it adds the YAML file's GitHub URL
to `meta.refs`, its `name` to `meta.plum-antibody` and its `uuid` to
`meta.plum-antibody-uuid`. All three
fields are lists. Verify the product against the rule's references. A rule
specific to a fork belongs on the fork's entry. Omit the Plum fields when
there is no confirmed match.

The initial selection uses the [offensive.agency catalog](https://www.offensive.agency/agents)
of 25 December 2026, with data by [ONYPHE](https://www.onyphe.io/)
under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
The descriptions and classifications are original to this cluster.
Check new catalog entries against incident reports, papers or vendor
publications and preserve existing UUIDs when updating names or references.

##### `android` and `ios` MISP Galaxies

Run `python3 tools/review_mobile_malware.py > ../mobile-review.json` to
identify potential additions and missing relationships without editing either
cluster. The [review guide](tools/review_mobile_malware.md) explains how to
include an MVT snapshot and leads from other research.

These clusters are curated by platform. The [Mobile Verification Toolkit index](https://github.com/mvt-project/mvt-indicators/blob/main/indicators.yaml)
links to investigations that can help identify new families. Check the original
report for the malware name and affected platform before adding an entry.
A collection can cover several families, a campaign or a vendor.

Check existing values and synonyms before adding a name. Keep the UUID and
tag of an existing entry and add alternate names to `meta.synonyms`. Cite the
report in `meta.refs`. For cross-references, check the platform and identity
against the local `mitre-software` and `malpedia` clusters. When both mobile
variants are documented, link the iOS entry to its Android counterpart with
`related-to`.

##### `dettect-data-source` MISP Galaxy

Run `python3 tools/gen_dettect.py` from the repository root to refresh the
[DeTT&CT mappings](https://github.com/rabobank-cdc/DeTTECT/blob/master/data/dettect_data_sources.json).
For an offline update, pass `--input /path/to/dettect_data_sources.json`.
Use `--output-dir /path/to/preview` to review the generated files separately.
After updating, run `(cd tools && python3 update_README_with_index.py)`.

Each `detects` relationship identifies a log source that can help investigate
an ATT&CK technique or sub-technique. It does not guarantee detection.
The importer resolves IDs against this checkout's `mitre-attack-pattern` cluster
and stops if a mapping has no unique active target. Check the local ATT&CK
version and the upstream mapping before retrying.

[DeTT&CT](https://github.com/rabobank-cdc/DeTTECT/wiki/DeTT&CT-data-sources)
defines Web, Email, Internal DNS and DHCP as refinements of Network Traffic Content.
They link to that existing MITRE component (DC0085) via `related-to`.
Rows listing only Network Traffic Content add no DeTT&CT mapping.

##### `threat-actor` MISP Galaxy

- `refs` is an array of referenced URLs. We strongly recommend using the original source for the reference cluster. If you have additional URLs (not the original reference to the threat-actor name), we recommend using `additional_refs`.
- Every meta field starting with `cfr-` must be related to information found on cfr.org.
- Use `meta.vulnerabilities-exploited` for vulnerabilities that a source reports the actor exploited. List each CVE ID once in uppercase, for example `"vulnerabilities-exploited": ["CVE-2021-44228", "CVE-2022-30190"]`. Cite the supporting reports in `refs` or `additional_refs`. Omit the field when no exploitation is documented.
- `attribution-confidence` is the confidence level for the threat actor's country of origin. The value ranges between `0` and `100`. By default, it's set to `50`.


### Dependencies for testing your contributions

To create your own Galaxies the following tools are needed to run the validation scripts.

- jsonschema (>v2.4)
- jq
- moreutils (sponge)

On a Debian flavoured distribution you can potentially do this:

```bash
sudo apt install jq moreutils python3-jsonschema
sudo wget -O /usr/local/bin/jsonschema https://gist.githubusercontent.com/SteveClement/e6ac60e153e9657913000216fc77c6ef/raw/c273ace06ad338d609dd2c84a0a6e215a268ea11/jsonschema
sudo chmod +x /usr/local/bin/jsonschema # This will only work with jsonschema >2.4 (before no CLI interface was available)
```


