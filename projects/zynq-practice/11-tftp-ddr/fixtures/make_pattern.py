"""Generate synthetic test data only. No overwrite, networking or device I/O."""
import argparse
import hashlib
from pathlib import Path


def pattern(size: int) -> bytes:
    if not 0 <= size <= 1048577:
        raise ValueError('test size must be in [0,1048577]')
    return bytes((i ^ (i >> 8) ^ (i >> 16) ^ 0xA5) & 255 for i in range(size))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('size', type=int)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    data = pattern(args.size)
    # Restrict output to a regular newly created file named pattern.bin.
    if args.output.name != 'pattern.bin':
        parser.error('output basename must be pattern.bin')
    if not args.output.parent.is_dir():
        parser.error('create a dedicated temporary directory first')
    with args.output.open('xb') as f:
        f.write(data)
    print(f'{len(data)} bytes SHA-256={hashlib.sha256(data).hexdigest()}')


if __name__ == '__main__':
    main()
