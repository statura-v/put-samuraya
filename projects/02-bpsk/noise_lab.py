"""Compare two decision windows on the same quantized noisy I/Q capture."""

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
    return sum((a ^ b).bit_count() for a, b in zip(expected, decoded, strict=True))


def main() -> None:
    payload = bytes(range(256))
    clean = modulate(payload)
    print(f"{len(payload) * 8} bits, seed {SEED}. Counts are bit errors.")
    print(f"sigma/A   1 sample   {SAMPLES_PER_SYMBOL} samples")
    for ratio in (0, 1, 2):
        capture = noisy_capture(clean, ratio * AMPLITUDE)
        first = bit_errors(payload, demodulate(capture, decision_samples=1))
        summed = bit_errors(payload, demodulate(capture))
        print(f"{ratio:>7}   {first:>8}   {summed:>9}")


if __name__ == "__main__":
    main()
