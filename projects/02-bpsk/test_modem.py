import unittest

from modem import demodulate, modulate
from noise_lab import bit_errors


# Independent wire-format vector for 0x41 (01000001, MSB first).
ZERO = bytes.fromhex("00 10 00 00") * 8
ONE = bytes.fromhex("00 f0 00 00") * 8
LETTER_A = ZERO + ONE + ZERO * 5 + ONE


class ModemTests(unittest.TestCase):
    def test_transmitter(self):
        self.assertEqual(modulate(b"A"), LETTER_A)
        self.assertEqual(modulate(b""), b"")

    def test_receiver(self):
        self.assertEqual(demodulate(LETTER_A), b"A")
        self.assertEqual(demodulate(b""), b"")

    def test_binary_and_text_payloads(self):
        for payload in (b"", bytes(range(256)), "Привет, ПЛИС!".encode("utf-8")):
            with self.subTest(size=len(payload)):
                self.assertEqual(demodulate(modulate(payload)), payload)

    def test_one_wrong_sample_per_symbol(self):
        pos = bytes.fromhex("00 10 00 00")
        neg = bytes.fromhex("00 f0 00 00")
        capture = (neg + 7 * pos) * 8
        self.assertEqual(demodulate(capture), b"\x00")
        self.assertEqual(demodulate(capture, decision_samples=1), b"\xff")

    def test_zero_sum_decodes_as_zero(self):
        self.assertEqual(demodulate(bytes(256)), b"\x00")

    def test_window_keeps_symbol_spacing(self):
        # Nonzero Q makes an accidental swap of I and Q visible.
        pos = bytes.fromhex("00 10 ff 7f")
        neg = bytes.fromhex("00 f0 ff 7f")
        capture = (pos + neg * 3 + pos * 4) * 8
        self.assertEqual(demodulate(capture, decision_samples=1), b"\x00")
        self.assertEqual(demodulate(capture, decision_samples=4), b"\xff")
        self.assertEqual(demodulate(capture, decision_samples=8), b"\x00")

    def test_invalid_window(self):
        for window in (0, 9):
            with self.subTest(window=window), self.assertRaises(ValueError):
                demodulate(LETTER_A, decision_samples=window)

    def test_error_counter(self):
        self.assertEqual(bit_errors(b"\x00\xff", b"\x81\x7e"), 4)
        self.assertEqual(bit_errors(b"", b""), 0)
        with self.assertRaises(ValueError):
            bit_errors(b"\x00", b"")

    def test_incomplete_byte_rejected(self):
        for size in (1, 4, 32, 252, 255, 257):
            with self.subTest(size=size), self.assertRaises(ValueError):
                demodulate(bytes(size))


if __name__ == "__main__":
    unittest.main()
