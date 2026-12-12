"""Fixed examples and independent receiver checks for radio.py."""

import cmath
import math
import unittest

from radio import correct_phase, decide, ofdm, prefix, qam16, qpsk

# Positions 0x0 ... 0xF from the published mapping, independent of both functions.
CENTRES = [
    -3-3j, -3-1j, -3+3j, -3+1j,
    -1-3j, -1-1j, -1+3j, -1+1j,
     3-3j,  3-1j,  3+3j,  3+1j,
     1-3j,  1-1j,  1+3j,  1+1j,
]


class Samples(unittest.TestCase):
    def assert_samples(self, actual, expected):
        self.assertIsInstance(actual, list)
        self.assertEqual(len(actual), len(expected))
        for index, (got, want) in enumerate(zip(actual, expected)):
            self.assertLessEqual(abs(got - want), 1e-9, f"sample {index}: {got} vs {want}")


class QPSK(Samples):
    def test_all_pairs(self):
        self.assert_samples(qpsk(b"\x1b"), [1+1j, -1+1j, 1-1j, -1-1j])

    def test_byte_boundary(self):
        self.assert_samples(qpsk(b"\xff\x00"), [-1-1j]*4 + [1+1j]*4)
        self.assert_samples(qpsk(b"\x55\xaa\x39"),
                            [-1+1j]*4 + [1-1j]*4 + [1+1j, -1-1j, 1-1j, -1+1j])

    def test_empty(self):
        self.assert_samples(qpsk(b""), [])


class Pilot(Samples):
    def test_quarter_turn(self):
        self.assert_samples(correct_phase(-1+1j, [-1-1j, 1+1j]), [-1+1j, 1-1j])

    def test_rotation_without_gain_correction(self):
        original = [0j, 0.25-2j, -5+1j, 1+1j]
        for angle in (0, math.pi, -math.pi/2, math.radians(27), -0.75, 0.6):
            with self.subTest(angle=angle):
                turn = cmath.exp(1j*angle)
                points = [s*turn for s in original]
                saved = points.copy()
                result = correct_phase(2*(1+1j)*turn, points)
                self.assertIsNot(result, points)
                self.assert_samples(result, original)
                self.assertEqual(points, saved)

    def test_bad_pilot_and_empty_data(self):
        for data in ([], [1+1j]):
            with self.subTest(data=data), self.assertRaises(ValueError):
                correct_phase(0j, data)
        empty = []
        result = correct_phase(1+1j, empty)
        self.assertIsNot(result, empty)
        self.assert_samples(result, [])


class QAM(Samples):
    def test_distinct_axes(self):
        self.assert_samples(qam16(b"\x69"), [-1+3j, 3-1j])
        self.assert_samples(qam16(b"\x69\x00\x69"), [-1+3j, 3-1j, -3-3j, -3-3j, -1+3j, 3-1j])

    def test_levels(self):
        self.assert_samples(qam16(bytes.fromhex("01 23 45 67 89 ab cd ef")), CENTRES)

    def test_empty(self):
        self.assert_samples(qam16(b""), [])


class Decision(unittest.TestCase):
    def test_centres(self):
        for label, point in enumerate(CENTRES):
            with self.subTest(point=point):
                actual = decide(point)
                self.assertIs(type(actual), int)
                self.assertEqual(actual, label)

    def test_thresholds(self):
        for point, label in [(-2-2j,5), (0j,15), (2+2j,10), (-2.001-0.001j,1), (2-2j,9)]:
            with self.subTest(point=point):
                self.assertEqual(decide(point), label)
        # Keep the other axis at +1. Check below, on and above each boundary.
        for boundary, i_labels, q_labels in [
                (-2, (3, 7, 7), (12, 13, 13)),
                (0, (7, 15, 15), (13, 15, 15)),
                (2, (15, 11, 11), (15, 14, 14))]:
            for delta, on_i, on_q in zip((-0.001, 0, 0.001), i_labels, q_labels):
                x = boundary + delta
                with self.subTest(coordinate=x):
                    self.assertEqual(decide(complex(x, 1)), on_i)
                    self.assertEqual(decide(complex(1, x)), on_q)

    def test_noise_and_saturation(self):
        self.assertEqual(decide(-0.4+1.8j), 7)
        self.assertEqual(decide(15-12j), 8)


class OFDM(Samples):
    def test_dc_and_impulse(self):
        self.assert_samples(ofdm([4+0j,0j,0j,0j]), [1+0j]*4)
        self.assert_samples(ofdm([1+0j]*8), [1+0j]+[0j]*7)

    def test_rotation_sign(self):
        self.assert_samples(ofdm([0j,4+0j,0j,0j]), [1,1j,-1,-1j])

    def test_receiver_recovers_bins(self):
        for bins in ([1-1j], [1j, 2, -1j], [0,1,1,0,0,0,0,0], [1j,0,0,-1+1j],
                     [0,0,0,0,5j], [1-2j,1j,0,0,-1+3j,0,1]):
            original = list(bins)
            samples = ofdm(bins)
            self.assertEqual(bins, original)
            size = len(original)
            self.assertIsInstance(samples, list)
            self.assertEqual(len(samples), size)
            recovered = [sum(x*cmath.exp(-2j*math.pi*k*n/size) for n,x in enumerate(samples))
                         for k in range(size)]
            self.assert_samples(recovered, original)

    def test_zero_length(self):
        with self.assertRaises(ValueError):
            ofdm([])


class Prefix(Samples):
    def test_short_copy(self):
        original = [1j,2j,3j,4j]
        self.assert_samples(prefix(original,2), [3j,4j,1j,2j,3j,4j])
        self.assertEqual(original, [1j,2j,3j,4j])
        data = [1, 2j, -3, -4j]
        self.assert_samples(prefix(data, 1), [-4j, 1, 2j, -3, -4j])
        self.assert_samples(prefix(data, 3), [2j, -3, -4j, 1, 2j, -3, -4j])
        self.assertEqual(data, [1, 2j, -3, -4j])

    def test_boundaries(self):
        data = [1j, 2j, 3j]
        self.assert_samples(prefix(data,3), data*2)
        self.assert_samples(prefix(data,0), data)
        self.assertIsNot(prefix(data,0), data)
        empty = []
        result = prefix(empty, 0)
        self.assertIsNot(result, empty)
        self.assert_samples(result, [])

    def test_bad_length(self):
        for n in (-1,4):
            with self.assertRaises(ValueError):
                prefix([1,2,3], n)
        with self.assertRaises(ValueError):
            prefix([], 1)


class Combined(Samples):
    def test_all_labels(self):
        points = qam16(bytes.fromhex("01 23 45 67 89 ab cd ef"))
        self.assertEqual([decide(z) for z in points], list(range(16)))

    def test_two_carriers_and_prefix(self):
        signal = prefix(ofdm([0j,1,1,0,0,0,0,0]),2)
        self.assertEqual(len(signal), 10)
        self.assert_samples(signal[:2], signal[-2:])
        self.assertAlmostEqual(abs(signal[2]-0.25), 0.0, places=9)


if __name__ == "__main__":
    unittest.main()
