"""Показать окна AXI и их владельцев в экспорте Vivado XSA/HWH."""
import argparse
import hashlib
from pathlib import Path
import xml.etree.ElementTree as ET
from zipfile import ZipFile


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('file', type=Path)
    parser.add_argument('--member', help='точное имя HWH внутри XSA с несколькими дизайнами')
    parser.add_argument('--bus', default='M_AXI_GP0', help='master interface или all')
    args = parser.parse_args()
    with args.file.open('rb') as stream:
        digest = hashlib.sha256()
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(block)
    if args.file.suffix.lower() == '.hwh':
        root = ET.parse(args.file).getroot()
    else:
        with ZipFile(args.file) as archive:
            names = [n for n in archive.namelist() if n.lower().endswith('.hwh')]
            selected = args.member or (names[0] if len(names) == 1 else None)
            if selected not in names:
                parser.error('Укажи --member. Доступные HWH: ' + ', '.join(names))
            with archive.open(selected) as f:
                root = ET.parse(f).getroot()
    print('sha256', digest.hexdigest())
    info = root.find('.//SYSTEMINFO')
    if info is not None:
        print('device', info.get('DEVICE'), 'design', info.get('NAME'))
    print('interface\tinstance\tbase\thigh (inclusive)\tbytes')
    for item in root.iter('MEMRANGE'):
        bus = item.get('MASTERBUSINTERFACE', '')
        if args.bus != 'all' and bus != args.bus:
            continue
        lo, hi = item.get('BASEVALUE'), item.get('HIGHVALUE')
        if lo is None or hi is None:
            continue
        print(bus, item.get('INSTANCE', ''), lo, hi, int(hi, 0) - int(lo, 0) + 1, sep='\t')


if __name__ == '__main__':
    main()
