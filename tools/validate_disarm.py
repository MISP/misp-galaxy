"""Validate the shipped DISARM references and relationships without network access."""

import argparse
from collections import Counter
import json
from pathlib import Path
import re
import uuid


ROOT = Path(__file__).resolve().parents[1]
REVISION = 'f1ac3b04ee17388d9ccc1ada5ad4ed1160f01fe0'
PAGES = f'https://github.com/DISARMFoundation/DISARMframeworks/blob/{REVISION}/generated_pages/'
# The upstream generator uses UUIDv5 over the external ID, including empty cells.
EMPTY_ID = str(uuid.uuid5(uuid.UUID('9d6bd9d2-2cd3-4900-b61a-06cd64df3996'), ''))


def validate_source(group, item, pages):
    meta = item['meta']
    external_id = meta['external_id']
    if not external_id.strip():
        raise ValueError(f"Blank external ID for {item['value']}")
    refs = meta['refs']
    if group == 'detections':
        # The detection index contains the rows, but the individual pages are absent.
        filename = 'detections_index.md'
        pattern = re.escape(PAGES + filename) + r'\?plain=1#L(\d+)-L(\d+)'
        match = re.fullmatch(pattern, refs[0]) if refs else None
        if not match:
            raise ValueError(f'Expected a pinned detection row for {external_id}')
    else:
        folder = 'counters' if group == 'countermeasures' else group
        filename = f'{folder}/{external_id}.md'
        if PAGES + filename not in refs:
            raise ValueError(f'Expected a pinned definition for {external_id}')
    if pages:
        text = (pages / filename).read_text(encoding='utf-8')
        if group == 'detections':
            start, end = map(int, match.groups())
            text = '\n'.join(text.splitlines()[start - 1:end])
        for term in (external_id, item['value'], item.get('description', '')):
            if ' '.join(term.split()) not in ' '.join(text.split()):
                raise ValueError(f'Definition mismatch for {external_id} in {filename}')


def validate(clusters, known, pages=None):
    destinations = set()
    groups = {}
    for path in sorted(clusters.glob('*.json')):
        items = json.loads(path.read_text(encoding='utf-8'))['values']
        destinations.update(item.get('uuid') for item in items)
        if path.stem.startswith('disarm-'):
            groups[path.stem[7:]] = items
    unresolved = Counter()
    for group, items in groups.items():
        for item in items:
            validate_source(group, item, pages)
            source = item['meta']['external_id']
            for edge in item.get('related', []):
                target = edge['dest-uuid']
                if target == EMPTY_ID:
                    raise ValueError(f'{source} references a blank DISARM ID')
                if target not in destinations:
                    unresolved[f"{source} {edge['type']} {target}"] += 1
    extra = unresolved - known
    if extra:
        raise ValueError('New unresolved DISARM relationships:\n' + '\n'.join(extra))
    print(f'Validated {sum(map(len, groups.values()))} DISARM entries, '
          f'{sum(unresolved.values())} known unresolved relationships.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pages', type=Path, help=f'generated_pages checkout at {REVISION}')
    args = parser.parse_args()
    baseline = Path(__file__).with_name('disarm_unresolved.txt')
    validate(ROOT / 'clusters', Counter(baseline.read_text().splitlines()), args.pages)
