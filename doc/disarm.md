# Maintaining DISARM references

The shipped labels and available descriptions match [this DISARM snapshot](https://github.com/DISARMFoundation/DISARMframeworks/tree/f1ac3b04ee17388d9ccc1ada5ad4ed1160f01fe0/generated_pages).
The cluster package versions track MISP updates independently of the upstream framework version.
Use the cluster value UUID and the upstream external ID together when exchanging a classification.

After running the upstream generator in a separate checkout, discard blank identifiers before generating relationship UUIDs. Check for the empty-string UUID in existing output. Keep definition links pinned to the reviewed revision. Cite the corresponding lines of the detection index when individual pages do not exist. Preserve existing UUIDs and increment affected package versions.

Run `python3 -m tools.validate_disarm` from the repository root. To compare the definitions offline, add `--pages /path/to/DISARMframeworks/generated_pages` with that checkout at the pinned revision.

`tools/disarm_unresolved.txt` records the remaining historical exceptions as source external ID, relationship type and destination UUID. A listed edge has no matching value in this catalogue at the time of review. It does not establish a mapping to a similarly named concept. Remove exceptions as their targets are reconciled. Review any new exception individually.
