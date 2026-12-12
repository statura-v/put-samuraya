"""Independent format checks for tasks 3–5 and integration tests for the modem."""

import struct
import unittest

from modem import demodulate, modulate
from noise_lab import bit_errors, noisy_capture


# Fixed wire data, independent of the constants and functions in modem.py.
POS = bytes.fromhex("00 10 00 00")
NEG = bytes.fromhex("00 f0 00 00")
ZERO = POS * 8
ONE = NEG * 8
LETTER_A = ZERO + ONE + ZERO * 5 + ONE
BINARY_PAYLOAD = b"\x00\xff\x80\x01"
BINARY_IQ = ZERO * 8 + ONE * 8 + ONE + ZERO * 7 + ZERO * 7 + ONE
# Move a single 1 through every bit position, including the middle of a byte.
WALKING_BIT = bytes.fromhex("80 40 20 10 08 04 02 01")
WALKING_IQ = b"".join(ZERO * k + ONE + ZERO * (7 - k) for k in range(8))


class TransmitterTests(unittest.TestCase):
    def test_transmitter(self):
        actual = modulate(b"A")
        self.assertIsInstance(actual, bytes)
        self.assertEqual(actual, LETTER_A)

    def test_empty_payload(self):
        actual = modulate(b"")
        self.assertIsInstance(actual, bytes)
        self.assertEqual(actual, b"")

    def test_bit_order_across_byte_boundaries(self):
        self.assertEqual(modulate(BINARY_PAYLOAD), BINARY_IQ)
        self.assertEqual(modulate(WALKING_BIT), WALKING_IQ)

    def test_repeated_symbols_keep_their_full_duration(self):
        self.assertEqual(modulate(b"\xff" * 17), ONE * (8 * 17))


class ReceiverTests(unittest.TestCase):
    def test_receiver(self):
        actual = demodulate(LETTER_A)
        self.assertIsInstance(actual, bytes)
        self.assertEqual(actual, b"A")

    def test_empty_recording(self):
        for window in (1, 8):
            with self.subTest(window=window):
                actual = demodulate(b"", decision_samples=window)
                self.assertIsInstance(actual, bytes)
                self.assertEqual(actual, b"")

    def test_multi_byte_recording(self):
        self.assertEqual(demodulate(BINARY_IQ), BINARY_PAYLOAD)
        self.assertEqual(demodulate(WALKING_IQ), WALKING_BIT)

    def test_one_wrong_sample_per_symbol(self):
        capture = (NEG + 7 * POS) * 8
        self.assertEqual(demodulate(capture), b"\x00")
        self.assertEqual(demodulate(capture, decision_samples=1), b"\xff")

    def test_zero_sum_decodes_as_zero(self):
        self.assertEqual(demodulate(bytes(256)), b"\x00")
        self.assertEqual(demodulate((NEG * 4 + POS * 4) * 8), b"\x00")
        self.assertEqual(demodulate(struct.pack("<hh", 0, -32768) * 64), b"\x00")

    def test_window_keeps_symbol_spacing(self):
        # Nonzero Q makes an accidental swap of I and Q visible.
        pos = bytes.fromhex("00 10 ff 7f")
        neg = bytes.fromhex("00 f0 ff 7f")
        capture = (pos + neg * 3 + pos * 4) * 8
        self.assertEqual(demodulate(capture, decision_samples=1), b"\x00")
        self.assertEqual(demodulate(capture, decision_samples=4), b"\xff")
        self.assertEqual(demodulate(capture, decision_samples=8), b"\x00")

    def test_each_window_ends_at_a_different_sample(self):
        # One negative pulse in each symbol, shifted by one sample each time.
        capture = b"".join(bytes(4 * k) + NEG + bytes(4 * (7 - k)) for k in range(8))
        for window, expected in enumerate(b"\x80\xc0\xe0\xf0\xf8\xfc\xfe\xff", start=1):
            with self.subTest(window=window):
                self.assertEqual(demodulate(capture, decision_samples=window), bytes([expected]))

    def test_signed_sum_not_majority_vote(self):
        small = struct.pack("<hh", 1, 32767)
        minimum = struct.pack("<hh", -32768, 32767)
        maximum = struct.pack("<hh", 32767, -32768)
        capture = (small * 7 + minimum) * 4 + maximum * 32
        self.assertEqual(demodulate(capture), b"\xf0")
        # Sum is -1. Truncating the mean to an integer would give 0.
        close = (maximum + minimum + bytes(6 * 4)) * 8
        for window in (2, 8):
            with self.subTest(window=window):
                self.assertEqual(demodulate(close, decision_samples=window), b"\xff")

    def test_invalid_window(self):
        for window in (-1, 0, 9, 256):
            for capture in (b"", LETTER_A):
                with self.subTest(window=window, size=len(capture)), self.assertRaises(ValueError):
                    demodulate(capture, decision_samples=window)

    def test_incomplete_byte_rejected(self):
        for size in (1, 3, 4, 32, 252, 255, 257, 288, 511):
            with self.subTest(size=size), self.assertRaises(ValueError):
                demodulate(bytes(size))


class BitErrorsTests(unittest.TestCase):
    def test_error_counter(self):
        actual = bit_errors(b"\x00\xff", b"\x81\x7e")
        self.assertIs(type(actual), int)
        self.assertEqual(actual, 4)

    def test_equal_messages(self):
        for message in (b"", b"\xff", bytes(range(256))):
            with self.subTest(size=len(message)):
                result = bit_errors(message, message)
                self.assertIs(type(result), int)
                self.assertEqual(result, 0)

    def test_one_bit_in_each_position(self):
        for mask in (1, 2, 4, 8, 16, 32, 64, 128):
            with self.subTest(mask=mask):
                self.assertEqual(bit_errors(b"\x00", bytes([mask])), 1)
                self.assertEqual(bit_errors(bytes([mask]), b"\x00"), 1)

    def test_many_different_bits(self):
        self.assertEqual(bit_errors(b"\x55" * 256, b"\xaa" * 256), 2048)
        original = bytes.fromhex("00 55 80 ff")
        received = bytes.fromhex("81 55 00 0f")
        self.assertEqual(bit_errors(original, received), 2 + 0 + 1 + 4)
        self.assertEqual(bit_errors(received, original), 2 + 0 + 1 + 4)

    def test_unequal_lengths(self):
        for short, long in ((b"", b"\x00"), (b"abc", b"abc\x00"), (b"\xf0", b"\x0f\xff")):
            with self.subTest(size=len(short)):
                with self.assertRaises(ValueError):
                    bit_errors(short, long)
                with self.assertRaises(ValueError):
                    bit_errors(long, short)


class IntegrationTests(unittest.TestCase):
    def test_binary_and_text_payloads(self):
        for payload in (b"", bytes(range(256)), "Привет, ПЛИС!".encode("utf-8")):
            with self.subTest(size=len(payload)):
                self.assertEqual(demodulate(modulate(payload)), payload)

    def test_noiseless_channel(self):
        payload = bytes(range(256))
        capture = noisy_capture(modulate(payload), sigma=0)
        for window in (1, 4, 8):
            with self.subTest(window=window):
                decoded = demodulate(capture, decision_samples=window)
                self.assertEqual(decoded, payload)
                self.assertEqual(bit_errors(payload, decoded), 0)

    def test_same_disturbance_for_different_windows(self):
        capture = (NEG + POS * 7) + LETTER_A[32:]
        for window, errors in ((1, 1), (4, 0), (8, 0)):
            with self.subTest(window=window):
                decoded = demodulate(capture, decision_samples=window)
                self.assertEqual(bit_errors(b"A", decoded), errors)


if __name__ == "__main__":
    unittest.main()
