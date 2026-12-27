#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import json
import argparse

parser = argparse.ArgumentParser(description='Add missing attribution-confidence in threat-actor clusters')
parser.add_argument("-f", "--filename", required=True, help="name of the cluster")
args = parser.parse_args()

with open(args.filename, encoding='utf-8') as json_file:
    data = json.load(json_file)

for value in data['values']:
    meta = value.get('meta') or {}
    if meta.get('cfr-suspected-state-sponsor') or meta.get('country'):
        confidence = meta.get('attribution-confidence')
        meta['attribution-confidence'] = "50" if confidence in (None, "") else str(confidence)


with open(args.filename, 'w', encoding='utf-8') as json_file:
    json.dump(data, json_file, indent=2, sort_keys=True, ensure_ascii=False)
    json_file.write('\n')
