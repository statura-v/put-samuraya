"""Independent examples for 20 small models. No access to hardware or student drivers."""

import binascii
import struct
import unittest
from collections import defaultdict

from check_data import fixtures, rows
import practice as student


def frames():
    return {int(r["seq"]): bytes.fromhex(r["frame_hex"]) for r in rows(9, "frames")}


class Models(unittest.TestCase):
    def check(self, function, args, expected, label=""):
        """Report which input failed, including bool vs int and bytes vs text."""
        with self.subTest(case=label or repr(args)[:140]):
            actual = function(*args)
            self.assertIs(type(actual), type(expected))
            self.assertEqual(actual, expected)
            if isinstance(expected, (list, tuple)):
                self.assertEqual([type(x) for x in actual], [type(x) for x in expected])

    def test_Z00(self):
        for addr, ok in [(0xffc, False), (0x1000, True), (0x1001, False),
                         (0x101c, True), (0x101e, False), (0x1020, False)]:
            self.check(student.has_register, (0x1000, 32, addr), ok)
        for base, size, addr, ok in [(4, 3, 4, False), (7, 5, 8, True), (0, 0, 0, False),
                                     (-4, 8, 0, False), (0xfffffffc, 4, 0xfffffffc, True),
                                     (0xfffffffc, 5, 0xfffffffc, False)]:
            self.check(student.has_register, (base, size, addr), ok)

    def test_Z01(self):
        for offset, length, expected in [
            (0, 0, []), (0, 16, [(0, 16)]), (15, 2, [(15, 1), (16, 1)]),
            (14, 21, [(14, 2), (16, 16), (32, 3)]), (63, 1, [(63, 1)]),
            (64, 0, []), (65, 0, None), (64, 1, None), (63, 2, None),
            (-1, 1, None), (1, -1, None), (3, 2**64-1, None),
        ]:
            self.check(student.page_writes, (offset, length, 64, 16), expected)
        self.check(student.page_writes, (7, 10, 17, 8), [(7, 1), (8, 8), (16, 1)])

    def test_Z02(self):
        for mask, expected in enumerate([
            0x12345678, 0x123456ef, 0x1234be78, 0x1234beef,
            0x12ad5678, 0x12ad56ef, 0x12adbe78, 0x12adbeef,
            0xde345678, 0xde3456ef, 0xde34be78, 0xde34beef,
            0xdead5678, 0xdead56ef, 0xdeadbe78, 0xdeadbeef,
        ]):
            self.check(student.write_lanes, (0x12345678, 0xdeadbeef, mask), expected)
        self.check(student.write_lanes, (0xffffffff, 0, 5), 0xff00ff00)

    def test_L01(self):
        for args, fits in [
            ((0, 4, 0x30000), True), ((0, 8, 0x30001), False),
            ((0x2ffff, 0, 1), True), ((0x2ffff, 1, 2), False),
            ((0x30000, 4, 4), False), ((0xffff0000, 12, 0xfe00), True),
            ((0xfffffdff, 1, 1), True), ((0xfffffe00, 4, 4), False),
            ((0xfffeffff, 1, 2), False), ((0, 8, 4), False),
            ((0, -1, 4), False), ((-1, 1, 1), False), ((1, 0, 0), False),
        ]:
            self.check(student.fits_ocm, args, fits)

    def test_L02(self):
        good = (fixtures(2) / "valid.bin").read_bytes()
        self.check(student.read_config, (good,), (1, 0x12345678))
        for bad in [(fixtures(2) / "corrupt.bin").read_bytes(), b"", good[:-1], good+b"x"]:
            self.check(student.read_config, (bad,), None)
        for bit in range(128):
            bad = bytearray(good)
            bad[bit // 8] ^= 1 << (bit % 8)
            self.check(student.read_config, (bytes(bad),), None, f"бит {bit}")
        # A good checksum does not make an invalid field legal.
        for index in (0, 3, 4, 5, 6, 7, 12, 13):
            bad = bytearray(good[:14])
            bad[index] ^= 2
            crc = binascii.crc_hqx(bad, 0xffff)
            self.check(student.read_config, (bytes(bad)+struct.pack("<H",crc),), None)
        other = b"ZCFG\x01\x10\x00\x00" + bytes.fromhex("ff ff ff ff 00 00")
        self.check(student.read_config, (other+struct.pack("<H", binascii.crc_hqx(other, 0xffff)),),
                   (0, 0xffffffff))

    def test_L03(self):
        previous = defaultdict(int)
        for row in rows(3, "pending_cases"):
            group = row["case_id"]
            args = (previous[group], int(row["event_mask"]), int(row["clear_eff"]),
                    int(row["enable_expected"]))
            expected = int(row["pending_expected"]), bool(int(row["irq_expected"]))
            self.check(student.irq_step, args, expected, group+" такт "+row["cycle"])
            previous[group] = expected[0]
        self.check(student.irq_step, (3, 2, 3, 1), (2, False))
        self.check(student.irq_step, (2, 1, 0, 2), (3, True))

    def test_L04(self):
        for row in rows(4, "cases"):
            if row["expected_outcome"] == "PASS":
                self.check(student.packet_shape, (int(row["length_bytes"]),),
                           (int(row["expected_beats"]), int(row["last_keep_hex"], 16)), row["case"])
        for n in (-1, 0, 4097, 2**32):
            self.check(student.packet_shape, (n,), None)
        self.check(student.packet_shape, (6,), (2, 3))

    def test_L05(self):
        groups = defaultdict(list)
        for r in rows(5, "packet_cases"):
            key = int(r["start_index"]), int(r["packet_bytes"])
            groups[key].append((int(r["bd_index"]), int(r["actual_bytes"])))
        for args, expected in groups.items():
            self.check(student.fragments, args, expected)
        for args in [(0,7), (0,1025), (-1,10), (8,20)]:
            self.check(student.fragments, args, None)

    def test_L06(self):
        for row in rows(6, "budget_cases"):
            args = (int(row["input_Mbeat_s"]), float(row["pause_us"]),
                    int(row["initial_beats"]), int(row["reserve_beats"]))
            expected = int(row["min_depth_beats"]), int(row["next_power_of_two"])
            self.check(student.fifo_depth, args, expected, row["case"])
        self.check(student.fifo_depth, (5, 0.5, 2, 2), (8, 8))

    def test_L08(self):
        cases = {}
        for r in rows(8, "udp_cases"):
            req = bytes.fromhex(r["request_hex"])
            answer = bytes.fromhex(r["response_hex"]) if r["expected"] == "REPLY" else None
            cases[r["case"]] = req, answer
        for r in rows(8, "generated_cases"):
            data = (bytes(range(256))*5)[:int(r["actual_payload_bytes"])]
            body = struct.pack(">HI", int(r["declared_payload_bytes"]), int(r["seq_hex"],16)) + data
            answer = b"ZLAB\x01\x02"+body if r["expected"] == "REPLY" else None
            cases[r["case"]] = b"ZLAB\x01\x01"+body, answer
        for name, (req, answer) in cases.items():
            self.check(student.udp_reply, ([req],), answer, name)
        for r in rows(8, "pbuf_chain_cases"):
            req, answer = cases[r["udp_case"]]
            parts = []
            for n in map(int, r["segment_lengths"].split(";")):
                parts.append(req[:n])
                req = req[n:]
            self.assertFalse(req)
            self.check(student.udp_reply, (parts,), answer, r["case"])
        self.check(student.udp_reply, ([],), None)

    def test_L09(self):
        groups = defaultdict(list)
        for r in rows(9, "axis_beats"):
            groups[int(r["seq"])].append((int(r["tdata_hex"],16), int(r["tkeep_hex"],16), int(r["tlast"])))
        for seq, expected in frames().items():
            self.check(student.frame_bytes, (groups[seq],), expected, f"кадр {seq}")
        self.check(student.frame_bytes, ([(0xaabbccdd, 3, 1)],), b"\xdd\xcc")
        for beats in [[], [(0,15,0)], [(0,0,1)], [(1,5,1)], [(1,3,0),(2,15,1)],
                      [(1,15,1),(2,15,1)], [(1,15,1),(2,3,0)]]:
            self.check(student.frame_bytes, (beats,), None)

    def test_L10(self):
        for r in rows(10, "span_cases"):
            args = tuple(int(r[k],16) for k in ("a_base_hex","a_size_hex","b_base_hex","b_size_hex"))
            expected = tuple(bool(int(r[k])) for k in ("a_valid","b_valid","a_contains_b","overlap"))
            self.check(student.regions, args, expected, r["case"])
        self.check(student.regions, (0,10,-1,4), (True,False,False,False))

    def test_L11(self):
        for r in rows(11, "files"):
            expected = (int(r["data_packets"]), int(r["final_data_bytes"])) if r["allowed"] == "1" else None
            self.check(student.tftp_shape, (int(r["size_bytes"]),), expected)
        self.check(student.tftp_shape, (-1,), None)
        self.check(student.tftp_shape, (1537,), (4,1))

    def test_L12(self):
        for r in rows(12, "wire_cases"):
            args = (int(r["seq"]), int(r["count"]), int(r["cause"]))
            self.check(student.event_record, args, bytes.fromhex(r["wire_hex"]), r["case"])
        self.check(student.event_record, (1,2,0x010000fe), bytes.fromhex("010000000000000002000000fe000001"))
        for args in [(-1,0,1), (2**64,0,1), (0,-1,1), (0,2**32,1), (0,0,-1), (0,0,2**32)]:
            self.check(student.event_record, args, None)

    def test_L13(self):
        for r in rows(13, "payload_cases"):
            args = bytes.fromhex(r["hex"]), int(r["capacity"]), int(r["expected_seq"])
            self.check(student.rx_status, args, r["expected"], r["case"])
        self.check(student.rx_status, (bytes(7),6,1), "BOUNDS")
        self.check(student.rx_status, (bytes(12),12,1), "LENGTH")
        self.check(student.rx_status, (bytes.fromhex("000000000c00000008090a0b"),64,0), "OK")
        for offset in range(8, 12):
            bad = bytearray.fromhex("000000000c00000008090a0b")
            bad[offset] ^= 0x80
            self.check(student.rx_status, (bytes(bad),64,0), "DATA")

    def test_L14(self):
        cards = {"mmcblk0":"MMC", "mmcblk1":"SD", "mmcblk10":"MMC", "mmcblk2":"SDIO"}
        for path, want in [
            ("/dev/mmcblk0p2","eMMC"), ("/dev/mmcblk1p12","microSD"),
            ("/dev/mmcblk1","microSD"), ("/dev/mmcblk10p1","eMMC"),
            ("/dev/mmcblk0boot0",None), ("/dev/mmcblk0rpmb",None),
            ("/dev/mmcblk0p",None), ("/dev/mmcblk1p0",None), ("/dev/mmcblk0p1x",None),
            ("/dev/mmcblk2",None), ("/dev/mmcblk3p2",None), ("/dev/root",None),
            ("overlay",None), ("mmcblk0",None), ("",None),
        ]:
            self.check(student.root_medium, (path, cards.copy()), want)
        self.check(student.root_medium, ("/dev/mmcblk1p12", {"mmcblk1":"MMC"}), "eMMC")

    def test_L15(self):
        for active, ack, finished, ok in [
            ((7,41), (7,41), False, False), ((7,41), (7,41), True, True),
            ((7,42), (7,41), True, False), ((8,41), (7,41), True, False),
            ((7,41), None, True, False), (None, (7,41), True, False),
            (None, None, True, False), ((0,0), (0,0), True, True),
        ]:
            self.check(student.can_release, (active, ack, finished), ok)

    def test_L16(self):
        for seq, data in frames().items():
            self.check(student.inspect_frame, (data,), (seq,len(data)), f"кадр {seq}")
        for length in (19, 59, 60, 1514, 1515):
            data = bytes(12)+struct.pack(">HIH", 0x88b5, 0x01020304, length)+bytes(max(0,length-20))
            expected = (0x01020304,length) if length in (60,1514) else None
            self.check(student.inspect_frame, (data[:length],), expected)
        for pos in (12,13,18,19):
            data = bytearray(frames()[1])
            data[pos] ^= 1
            self.check(student.inspect_frame, (bytes(data),), None)
        self.check(student.inspect_frame, (b"",), None)

    def test_L17(self):
        for samples, gain, expected in [
            ([], 1, []), ([8,0,0,0,0], 1, [2,4,2,0,0]),
            ([8]*5, 1, [2,6,8,8,8]), ([8,-8,8,-8,8], 1, [2,2,0,0,0]),
            ([-1,0,0,0,0], 1, [0,-1,0,0,0]), ([1,0,0], 2, [1,1,1]),
            ([2,0,-2], 1, [1,1,0]), ([-1,0,0], 2, [-1,-1,-1]),
            ([32767]*4, 2, [16384,32767,32767,32767]),
            ([-32768]*4, 2, [-16384,-32768,-32768,-32768]),
            ([-32768,32767,-32768,32767], 1, [-8192,-8192,-1,-1]),
            ([0,0,0], 1, [0,0,0]),
        ]:
            self.check(student.fir, (samples,gain), expected)

    def test_L18(self):
        samples = [-32768,-1,0,32767]+[0]*123+[17]
        frame = struct.pack("<II128h", 0x01020304, 264, *samples)
        for case, data, status in [
            ("целый", frame, "OK"), ("пустой", b"", "SIZE"),
            ("нет хвоста", frame[:-1], "SIZE"), ("лишний байт", frame+b"\0", "SIZE"),
            ("длина", frame[:4]+bytes(4)+frame[8:], "HEADER"),
            ("повтор", bytes(4)+frame[4:], "SEQ"),
            ("первый байт", frame[:8]+b"\x01"+frame[9:], "DATA"),
            ("последний байт", frame[:-1]+b"\x01", "DATA"),
        ]:
            self.check(student.capture_status, (data,0x01020304,samples.copy()), status, case)
        self.check(student.capture_status, (bytes(4)+frame[4:],0,samples.copy()), "OK")


if __name__ == "__main__":
    unittest.main(verbosity=2)
