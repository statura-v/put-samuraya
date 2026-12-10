"""Measure bit errors for each decision window on the same noisy capture."""

import random

from modem import AMPLITUDE, IQ, SAMPLES_PER_SYMBOL, demodulate, modulate


SEED = 7


def noisy_capture(clean: bytes, sigma: float) -> bytes:
    rng = random.Random(SEED)

    def add_noise(value: int) -> int:
        quantized = round(value + rng.gauss(0, sigma))
        return max(-32768, min(32767, quantized))

    result = bytearray()
    for i, q in IQ.iter_unpack(clean):
        result.extend(IQ.pack(add_noise(i), add_noise(q)))
    return bytes(result)


def bit_errors(expected: bytes, decoded: bytes) -> int:
    """Count differing bits in equally sized payloads. Reject unequal lengths."""
    raise NotImplementedError("Задача 5. Реализуйте bit_errors в noise_lab.py по условию 05-bit-errors.md.")


def main() -> None:
    payload = bytes(range(256))
    clean = modulate(payload)
    print(f"{len(payload) * 8} bits, seed {SEED}. Counts are bit errors.")
    windows = (1, 4, SAMPLES_PER_SYMBOL)
    print("sigma/A     N=1     N=4     N=8")
    for ratio in (0, 1, 2):
        capture = noisy_capture(clean, ratio * AMPLITUDE)
        counts = []
        for window in windows:
            decoded = demodulate(capture, decision_samples=window)
            counts.append(bit_errors(payload, decoded))
        print(f"{ratio:>7}" + "".join(f"{count:>8}" for count in counts))


if __name__ == "__main__":
    try:
        main()
    except NotImplementedError as error:
        raise SystemExit(str(error)) from None
