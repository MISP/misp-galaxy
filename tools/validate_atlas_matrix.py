#!/usr/bin/env python3
"""Check that MISP can place the ATLAS techniques in the JSON matrix."""

import json
from pathlib import Path


MATRIX = 'mitre-atlas'
FILENAME = 'mitre-atlas-attack-pattern.json'


def validate_matrix(kill_chain_order, techniques):
    phases = kill_chain_order.get(MATRIX)
    if not isinstance(phases, list) or not phases or any(
        not isinstance(phase, str) or not phase for phase in phases
    ):
        raise ValueError(f'{MATRIX} needs a non-empty list of tactic names in kill_chain_order')
    if len(phases) != len(set(phases)):
        raise ValueError(f'{MATRIX} has duplicate tactics in kill_chain_order')

    valid_tags = {f'{MATRIX}:{phase}' for phase in phases}
    for technique in techniques:
        meta = technique.get('meta', {})
        tags = meta.get('kill_chain')
        name = meta.get('external_id', technique['value'])
        if not isinstance(tags, list) or not tags:
            raise ValueError(f'{name} has no tactic assignment in the {MATRIX} matrix')
        for tag in tags:
            if not isinstance(tag, str) or tag not in valid_tags:
                raise ValueError(f'{name} has an unknown {MATRIX} tactic assignment: {tag!r}')


if __name__ == '__main__':
    root = Path(__file__).resolve().parent.parent
    galaxy = json.loads((root / 'galaxies' / FILENAME).read_text(encoding='utf-8'))
    cluster = json.loads((root / 'clusters' / FILENAME).read_text(encoding='utf-8'))
    try:
        validate_matrix(galaxy.get('kill_chain_order', {}), cluster['values'])
    except ValueError as exc:
        raise SystemExit(str(exc)) from exc
    print(f"Validated {MATRIX} matrix assignments for {len(cluster['values'])} techniques.")
