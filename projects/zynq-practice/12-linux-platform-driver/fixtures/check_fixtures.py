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
assert {r["case"] for r in wire} == {f"W{i:02}" for i in range(1, 9)}
for row in wire:
    data = bytes.fromhex(row['wire_hex'])
    fields = tuple(int(row[x]) for x in ('seq', 'count', 'cause'))
    assert len(data) == 16 and fields[2] == 1
    assert struct.unpack('<QII', data) == fields
    assert int.from_bytes(data[:8], 'little') == fields[0]
    assert int.from_bytes(data[8:12], 'little') == fields[1]
    assert int.from_bytes(data[12:], 'little') == fields[2]
assert wire[3]['wire_hex'] == '08070605040302014433221101000000'

life = load('lifetime_cases.csv')
assert len(life) == 24
assert {r['case'] for r in life} == {f'L{i:02}' for i in range(1, 25)}
for r in life:
    before, after = int(r['refs_before']), int(r['refs_after'])
    case = r['case']
    # Count references to the original object, including the open file after unbind.
    assert before in (1, 2) and before - after in (0, 1), case
    if case in ('L01', 'L02', 'L03', 'L15', 'L16', 'L18'):
        assert after == 0, case
    elif case in ('L10', 'L11', 'L12', 'L13', 'L14', 'L17', 'L20'):
        assert (before, after) == (2, 1), case
    elif case == 'L19':
        assert (before, after) == (1, 1), case
    else:
        assert (before, after) == (2, 2), case
    assert r['scenario'] and r['expected'] and r['lifetime']
assert not load('measurements_template.csv')
print(f'OK: {len(wire)} wire records, {len(life)} lifetime scenario rows (reference counts and format only).')
