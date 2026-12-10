"""Coherent baseband BPSK with rectangular symbols and signed 16-bit I/Q."""

import argparse
from pathlib import Path
import struct


IQ = struct.Struct("<hh")
AMPLITUDE = 4096
SAMPLES_PER_SYMBOL = 8
BITS_PER_BYTE = 8
SYMBOL_BYTES = SAMPLES_PER_SYMBOL * IQ.size


def modulate(payload: bytes) -> bytes:
    """Encode arbitrary payload bytes as signed little-endian I/Q pairs."""
    raise NotImplementedError("Задача 3. Реализуйте modulate в modem.py по условию 03-transmitter.md.")


def demodulate(samples: bytes, decision_samples: int = SAMPLES_PER_SYMBOL) -> bytes:
    """Use the first decision_samples of each aligned symbol for the decision."""
    raise NotImplementedError("Задача 4. Реализуйте demodulate в modem.py по условию 04-receiver.md.")


def save(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="mode", required=True)
    tx = modes.add_parser("tx", help="encode a message into an I/Q file")
    tx.add_argument("iq", type=Path)
    source = tx.add_mutually_exclusive_group(required=True)
    source.add_argument("--text", help="UTF-8 message")
    source.add_argument("--input", type=Path, help="raw payload file")

    rx = modes.add_parser("rx", help="decode an aligned I/Q file")
    rx.add_argument("iq", type=Path)
    rx.add_argument("--out", type=Path, help="save the recovered bytes")
    args = parser.parse_args()

    try:
        if args.mode == "tx":
            if args.input is not None:
                payload = args.input.read_bytes()
            else:
                payload = args.text.encode("utf-8")
            samples = modulate(payload)
            save(args.iq, samples)
            print(f"TX {len(payload)} B -> {len(samples) // IQ.size} I/Q samples")
        else:
            payload = demodulate(args.iq.read_bytes())
            if args.out is not None:
                save(args.out, payload)
            unit = "byte" if len(payload) == 1 else "bytes"
            print(f"RX {len(payload)} {unit} | {payload.hex(' ')}")
            print(repr(payload.decode("utf-8", errors="backslashreplace")))
    except (NotImplementedError, ValueError, OSError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
