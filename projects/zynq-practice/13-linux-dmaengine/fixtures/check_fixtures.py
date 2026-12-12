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
    assert len(payload) == len({r['case'] for r in payload}) == 14
    for r in payload:
        data = bytes.fromhex(r['hex'])
        assert len(data) == int(r['received'])
        assert f'{zlib.crc32(data):08x}' == r['crc32']
        if r['expected'] == 'OK':
            seq, n = struct.unpack_from('<II', data)
            assert seq == int(r['expected_seq']) and n == len(data)
            assert len(data) <= int(r['capacity']) and n % 4 == 0
            assert all(data[i] == (seq+i) % 256 for i in range(8, n))
        # Negative vectors must still exercise the condition named in the table.
        elif r['expected'] == 'SHORT':
            assert len(data) < 8, r['case']
        elif r['expected'] == 'BOUNDS':
            assert len(data) > int(r['capacity']), r['case']
        else:
            seq, n = struct.unpack_from('<II', data)
            assert len(data) <= int(r['capacity']), r['case']
            if r['expected'] == 'LENGTH':
                assert n != len(data) or n % 4, r['case']
            else:
                assert n == len(data) and n % 4 == 0, r['case']
                if r['expected'] == 'SEQ':
                    assert seq != int(r['expected_seq']), r['case']
                else:
                    assert r['expected'] == 'DATA' and seq == int(r['expected_seq']), r['case']
                    assert any(data[i] != (seq+i) % 256 for i in range(8, n)), r['case']
    lifetime = rows('lifetime_cases.csv')
    assert len({r['case'] for r in lifetime}) == len(lifetime) == 18
    for r in lifetime:
        m,u,active,free,release = [int(r[k]) for k in ('maps','unmaps','may_be_active','payload_freed','channel_released')]
        assert 0 <= u <= m <= 1
        case = r['case']
        events = r['events'].split(';')
        assert (m, u) == (events.count('MAP'), events.count('UNMAP')), case
        assert int(r['publish']) == (r['state'] == 'VALIDATED'), case
        assert active == (r['state'] in ('QUARANTINE', 'ACTIVE')), case
        if 'UNMAP' in events:
            assert events.index('MAP') < events.index('UNMAP'), case
            if 'ISSUE' in events:
                proof = 'STOP_PROVEN' if 'STOP_PROVEN' in events else 'CALLBACK_OK'
                assert events.index(proof) < events.index('UNMAP'), case
        if 'FREE' in events:
            assert free and events.index('UNMAP') < events.index('FREE'), case
        if active:
            assert u == free == release == 0
        if free and m:
            assert u == m
        if r['state'] == 'QUARANTINE':
            assert not free and not release
        if r['publish'] == '1':
            assert events.index('UNMAP') < events.index('VALIDATE'), case
            assert not free and not release, case
            assert r['state'] == 'VALIDATED' and not active and m == u
    sg = rows('sg_cases.csv')
    assert len(sg) == 6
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
    assert len(budgets) == 12
    for r in budgets:
        n, width, freq, overhead = map(Decimal, [r['bytes'],r['width_bits'],r['clock_mhz'],r['overhead_us']])
        t = n / (width/8*freq)
        assert abs(Decimal(r['ideal_axis_us']) - t) < Decimal('0.00001')
        assert abs(Decimal(r['model_MB_s']) - n/(t+overhead)) < Decimal('0.00001')
    print(f'PASS: {len(payload)} payload, {len(lifetime)} lifetime contracts, {len(sg)} SG, {len(budgets)} budgets. Fixture consistency only.')

if __name__ == '__main__':
    main()
