"""Audit supplied tables. No TFTP client or network access."""
from collections import defaultdict
import csv
from pathlib import Path
import struct
import sys

sys.dont_write_bytecode = True
from make_pattern import pattern


def rows(name):
    with Path(__file__).with_name(name).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def check_files():
    files = rows("files.csv")
    assert len(files) == 8
    for row in files:
        size = int(row["size_bytes"])
        assert int(row["allowed"]) == (size <= 1048576), size
        assert int(row["data_packets"]) == size // 512 + 1, size
        assert int(row["final_data_bytes"]) == size % 512, size

    splits = rows("pbuf_splits.csv")
    assert len(splits) == 7
    for row in splits:
        parts = [int(x) for x in row["segment_lengths"].split("+")]
        payload = bytes.fromhex(row["udp_payload_hex"])
        assert min(parts) > 0 and sum(parts) == len(payload), row["case"]
        opcode, block = struct.unpack_from(">HH", payload)
        assert opcode == int(row["opcode"]) == 3 and block == int(row["block"]), row["case"]
        assert len(payload) - 4 == int(row["data_length"]) <= 512, row["case"]
        start = (block - 1) * 512
        assert payload[4:] == pattern(start + len(payload) - 4)[start:], row["case"]


def check_trace(case, trace):
    size = int(trace[0]["expected_size"])
    capacity = int(trace[0]["capacity"])
    assert trace[0]["event"] == "START" and trace[-1]["state"] in ("DONE", "FAILED"), case
    assert (trace[0]["state"] == "FAILED") == (size > min(capacity, 1048576)), case
    used, block = 0, 1
    for step, row in enumerate(trace):
        label = f"{case}, step {step}"
        assert int(row["step"]) == step and int(row["expected_size"]) == size, label
        assert int(row["capacity"]) == capacity, label
        assert 0 <= int(row["time_ms_u32"]) < 2**32, label
        assert int(row["valid"]) == (row["state"] == "DONE"), label
        assert (row["state"] == "FAILED") == (row["action"] == "FAIL"), label
        new_used, new_block = int(row["used"]), int(row["next_block"])
        assert used <= new_used <= min(size, capacity) and new_block in (block, block + 1), label
        if new_block > block:
            data = bytes.fromhex(row["udp_payload_hex"])
            assert row["event"] == "RX" and row["action"] == f"ACK:{block}:40000", label
            assert row["src_ip"] == "192.168.77.1" and row["src_port"] == "40000", label
            assert data[:4] == struct.pack(">HH", 3, block), label
            assert len(data) - 4 == new_used - used == min(512, size - used), label
            assert data[4:] == pattern(new_used)[used:], label
            assert row["state"] == ("DALLY" if len(data) < 516 else "RECEIVE"), label
        else:
            assert new_used == used, label
        used, block = new_used, new_block
    if trace[-1]["state"] == "DONE":
        assert used == size and block == size // 512 + 2, case
        assert trace[-2]["state"] == "DALLY" and trace[-1]["action"] == "VERIFY_OK", case


if __name__ == "__main__":
    check_files()
    traces = defaultdict(list)
    for record in rows("traces.csv"):
        traces[record["case"]].append(record)
    assert len(traces) == 19
    for name, records in traces.items():
        check_trace(name, records)
    print(f"OK: {len(traces)} traces, 8 file sizes, 7 pbuf splits. Fixture consistency only.")
