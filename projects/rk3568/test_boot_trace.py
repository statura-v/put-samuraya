import unittest

from boot_trace import completed_boots


BOOT = ["PBL_EL3", "PBL_EL2", "BAREBOX", "LINUX"]


class BootLogTests(unittest.TestCase):
    def test_empty_and_noise(self):
        for lines in ([], ["", "booting...", "RESET"], ["linux", "trace: LINUX"]):
            with self.subTest(lines=lines):
                self.assertEqual(completed_boots(lines), 0)

    def test_complete(self):
        self.assertEqual(completed_boots(BOOT.copy()), 1)
        self.assertEqual(completed_boots(BOOT * 3), 3)

    def test_console_output(self):
        self.assertEqual(completed_boots(["\tPBL_EL3\r\n", "DDR info", "PBL_EL2 ",
                                          "BAREBOX", "Starting kernel...", "LINUX\n"]), 1)

    def test_reset_interrupts_each_stage(self):
        for cut in range(4):
            with self.subTest(cut=cut):
                self.assertEqual(completed_boots(BOOT + BOOT[:cut] + ["RESET"] + BOOT), 2)

    def test_unfinished_log(self):
        for cut in (1, 2, 3):
            with self.subTest(cut=cut), self.assertRaises(ValueError):
                completed_boots(BOOT + BOOT[:cut])

    def test_missing_or_repeated_stage(self):
        for i in range(4):
            with self.subTest(index=i, case="missing"), self.assertRaises(ValueError):
                completed_boots(BOOT[:i] + BOOT[i + 1:])
            with self.subTest(index=i, case="duplicate"), self.assertRaises(ValueError):
                completed_boots(BOOT[:i] + [BOOT[i]] + BOOT[i:])

    def test_bad_order_survives_later_reset(self):
        with self.assertRaises(ValueError):
            completed_boots(["PBL_EL2", "RESET"] + BOOT)


if __name__ == "__main__":
    unittest.main()
