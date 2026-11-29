import unittest

from modem import demodulate, modulate


class ModemTests(unittest.TestCase):
    def test_wire_format_for_letter_a(self):
        # 0x41 = 01000001, MSB first. I is +/-4096 and Q is zero.
        zero = bytes.fromhex("00 10 00 00") * 8
        one = bytes.fromhex("00 f0 00 00") * 8
        capture = zero + one + zero * 5 + one
        self.assertEqual(modulate(b"A"), capture)
        self.assertEqual(demodulate(capture), b"A")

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

    def test_incomplete_byte_rejected(self):
        for size in (1, 4, 32, 252, 255, 257):
            with self.subTest(size=size), self.assertRaises(ValueError):
                demodulate(bytes(size))


if __name__ == "__main__":
    unittest.main()
