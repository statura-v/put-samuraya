"""Check sample files and cross-file invariants. Does not grade a hardware design."""

import binascii
import csv
from collections import defaultdict
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import unittest


BASE = Path(__file__).resolve().parent


def fixtures(number):
    [folder] = BASE.glob(f"{number:02}-*/fixtures")
    return folder


def rows(number, name):
    with (fixtures(number) / (name + ".csv")).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


class FixtureTests(unittest.TestCase):
    def test_tables(self):
        for lab in range(3, 14):
            paths = list(fixtures(lab).glob("*.csv"))
            self.assertTrue(paths)
            for path in paths:
                with self.subTest(path=path.name, lab=lab):
                    with path.open(encoding="utf-8-sig", newline="") as stream:
                        reader = csv.reader(stream)
                        header = next(reader)
                        self.assertEqual(len(header), len(set(header)))
                        lengths = [len(row) for row in reader]
                        if "template" not in path.name:
                            self.assertTrue(lengths)
                        self.assertTrue(all(size == len(header) for size in lengths))

    def test_eeprom(self):
        folder = fixtures(2)
        manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
        for filename in ("valid.bin", "corrupt.bin"):
            data = (folder / filename).read_bytes()
            self.assertEqual(data, bytes.fromhex(manifest[filename]["hex"]))
            crc = binascii.crc_hqx(data[:14], 0xffff)
            self.assertEqual(crc == int.from_bytes(data[14:], "little"), filename == "valid.bin")

    def test_interrupt_counts(self):
        for r in rows(3, "pending_cases"):
            self.assertEqual(int(r["count_a_expected"]) + int(r["count_b_expected"]),
                             int(r["count_total_expected"]))

    def test_dma_words(self):
        for r in rows(4, "cases"):
            if r["expected_outcome"] == "PASS":
                size = int(r["length_bytes"])
                self.assertEqual(int(r["expected_beats"]), (size + 3) // 4)
                self.assertEqual(int(r["last_keep_hex"], 16), (15, 1, 3, 7)[size % 4])
                self.assertEqual(int(r["last_byte_hex"], 16), (int(r["seed_hex"], 16)+size-1) % 256)

    def test_fragments(self):
        totals = defaultdict(int)
        for r in rows(5, "packet_cases"):
            self.assertEqual(int(r["bd_index"]), (int(r["start_index"])+int(r["fragment"])) % 8)
            self.assertEqual(r["rxsof"] == "1", r["fragment"] == "0")
            totals[r["case"]] += int(r["actual_bytes"])
            self.assertLessEqual(int(r["actual_bytes"]), int(r["capacity_bytes"]))
            if r["rxeof"] == "1":
                self.assertEqual(totals.pop(r["case"]), int(r["packet_bytes"]))
        self.assertFalse(totals)

    def test_gray_neighbors(self):
        words = rows(6, "gray_depth8")
        self.assertEqual(len(words), 16)
        for row, following in zip(words, words[1:] + words[:1]):
            self.assertEqual(row["next_gray_bits"], following["gray_bits"])
            self.assertEqual(sum(a != b for a, b in zip(row["gray_bits"], following["gray_bits"])), 1)

    def test_mdc(self):
        for row in rows(7, "mdc_cases"):
            rate = float(row["expected_mdc_hz"])
            self.assertEqual(rate <= 2.5e6, row["within_2_5MHz"] == "yes")
            self.assertAlmostEqual(rate * float(row["full_64_cycle_frame_us"]), 64e6, delta=0.1)

    def test_udp_splits(self):
        lengths = {r["case"]: len(bytes.fromhex(r["request_hex"])) for r in rows(8, "udp_cases")}
        lengths.update({r["case"]: 12 + int(r["actual_payload_bytes"]) for r in rows(8, "generated_cases")})
        for row in rows(8, "pbuf_chain_cases"):
            self.assertEqual(sum(map(int, row["segment_lengths"].split(";"))), lengths[row["udp_case"]])

    def test_ethernet_bytes(self):
        frames = defaultdict(bytearray)
        finished = set()
        for r in rows(9, "axis_beats"):
            self.assertNotIn(r["seq"], finished)
            self.assertEqual(int(r["beat"]), len(frames[r["seq"]]) // 4)
            word = int(r["tdata_hex"], 16).to_bytes(4, "little")
            keep = int(r["tkeep_hex"], 16)
            self.assertIn(r["tlast"], ("0", "1"))
            if r["tlast"] == "1":
                self.assertIn(keep, (1, 3, 7, 15))
                finished.add(r["seq"])
            else:
                self.assertEqual(keep, 15)
            frames[r["seq"]].extend(byte for i, byte in enumerate(word) if keep & (1 << i))
        for r in rows(9, "frames"):
            self.assertIn(r["seq"], finished)
            self.assertEqual(len(frames[r["seq"]]), int(r["bytes_no_fcs"]))
            self.assertEqual(frames.pop(r["seq"]), bytes.fromhex(r["frame_hex"]))
        self.assertFalse(frames)

    def test_invalid_regions(self):
        for r in rows(10, "span_cases"):
            if "0" in (r["a_valid"], r["b_valid"]):
                self.assertEqual((r["overlap"], r["a_contains_b"]), ("0", "0"))

    def test_pattern_hashes(self):
        spec = importlib.util.spec_from_file_location("make_pattern", fixtures(11) / "make_pattern.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        for r in rows(11, "files"):
            data = module.pattern(int(r["size_bytes"]))
            self.assertEqual(hashlib.sha256(data).hexdigest(), r["sha256"])

    def test_linux_vectors(self):
        for n in (11, 12, 13):
            with self.subTest(lab=n):
                subprocess.run([sys.executable, "-E", fixtures(n) / "check_fixtures.py"], check=True)


if __name__ == "__main__":
    unittest.main(verbosity=2)
