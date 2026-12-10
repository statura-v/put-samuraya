#!/usr/bin/env python3
"""Check fixture encoding and table consistency only; not a kernel driver test."""
import csv
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parent

def load(name):
    with (ROOT / name).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))

wire = load('wire_cases.csv')
assert len(wire) == 8
for row in wire:
    data = bytes.fromhex(row['wire_hex'])
    fields = tuple(int(row[x]) for x in ('seq', 'count', 'cause'))
    assert len(data) == 16
    assert struct.unpack('<QII', data) == fields
    assert int.from_bytes(data[:8], 'little') == fields[0]
    assert int.from_bytes(data[8:12], 'little') == fields[1]
    assert int.from_bytes(data[12:], 'little') == fields[2]
assert wire[3]['wire_hex'] == '08070605040302014433221101000000'

life = load('lifetime_cases.csv')
assert len(life) == 24
assert len({r['case'] for r in life}) == len(life)
for r in life:
    assert int(r['refs_before']) in (0, 1, 2)
    assert int(r['refs_after']) in (0, 1, 2)
    assert r['scenario'] and r['expected'] and r['lifetime']
assert not load('measurements_template.csv')
print(f'OK: {len(wire)} wire records, {len(life)} lifetime scenario rows (schema only).')
