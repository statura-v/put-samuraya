#!/usr/bin/env python3
"""Audit fixture structure and numerical reference values; not a driver test."""
import csv
import pathlib
import struct
import zlib
from decimal import Decimal

BASE = pathlib.Path(__file__).resolve().parent

def rows(name):
    with (BASE / name).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))

def main():
    payload = rows('payload_cases.csv')
    for r in payload:
        data = bytes.fromhex(r['hex'])
        assert len(data) == int(r['received'])
        assert f'{zlib.crc32(data):08x}' == r['crc32']
        if r['expected'] == 'OK':
            seq, n = struct.unpack_from('<II', data)
            assert seq == int(r['expected_seq']) and n == len(data)
            assert len(data) <= int(r['capacity']) and n % 4 == 0
            assert all(data[i] == (seq+i) % 256 for i in range(8, n))
    lifetime = rows('lifetime_cases.csv')
    assert len({r['case'] for r in lifetime}) == len(lifetime)
    for r in lifetime:
        m,u,active,free,release = [int(r[k]) for k in ('maps','unmaps','may_be_active','payload_freed','channel_released')]
        assert 0 <= u <= m <= 1
        if active:
            assert u == free == release == 0
        if free and m:
            assert u == m
        if r['state'] == 'QUARANTINE':
            assert not free and not release
        if r['publish'] == '1':
            assert r['state'] == 'VALIDATED' and not active and m == u
    sg = rows('sg_cases.csv')
    for r in sg:
        original = [int(x) for x in r['input_lengths'].split(';')]
        mapped = [int(x) for x in r['mapped_lengths'].split(';') if x]
        assert len(original) == int(r['map_nents'])
        assert len(mapped) == int(r['prep_nents'])
        if mapped:
            assert sum(original) == sum(mapped)
            assert int(r['unmap_nents']) == len(original)
        else:
            assert int(r['unmap_nents']) == 0
    budgets = rows('budget_cases.csv')
    for r in budgets:
        n, width, freq, overhead = map(Decimal, [r['bytes'],r['width_bits'],r['clock_mhz'],r['overhead_us']])
        t = n / (width/8*freq)
        assert abs(Decimal(r['ideal_axis_us']) - t) < Decimal('0.00001')
        assert abs(Decimal(r['model_MB_s']) - n/(t+overhead)) < Decimal('0.00001')
    print(f'PASS: {len(payload)} payload, {len(lifetime)} lifetime contracts, {len(sg)} SG, {len(budgets)} budgets. Fixture consistency only.')

if __name__ == '__main__':
    main()
