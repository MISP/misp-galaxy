#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"

# Supply a Malpedia API token through the environment, never in the checkout.
: "${MALPEDIA_API_TOKEN:?Set MALPEDIA_API_TOKEN before fetching Malpedia}"
target=../clusters/malpedia.json
workdir="$(mktemp -d ../clusters/.malpedia.XXXXXX)"
trap 'rm -rf "$workdir"' EXIT
tmp="$workdir/download.json"

printf 'Authorization: apitoken %s\n' "$MALPEDIA_API_TOKEN" |
    curl --fail --show-error --silent --header @- \
        https://malpedia.caad.fkie.fraunhofer.de/api/get/misp -o "$tmp"

# Reject an error document even if the request returned HTTP 200.
jq -se 'length == 1 and (.[0] | .type == "malpedia" and
    (.values | type == "array" and length > 0))' "$tmp" >/dev/null

python3 del_duplicate_refs.py "$tmp"
python3 del_duplicate_uuids.py "$tmp"
python3 del_duplicate_value.py "$tmp"
python3 del_empty.py "$tmp"

# Format and validate only the staged cluster. Keep the existing file intact
# until all of these steps succeed, including on a failed cleanup.
jq --sort-keys . "$tmp" > "$workdir/cluster.json"
python3 -m jsonschema -i "$workdir/cluster.json" ../schema_clusters.json
mv "$workdir/cluster.json" "$target"
