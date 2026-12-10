"""Проверки учебных задач, стенда AXI4-Stream и данных для лабораторных работ."""

import argparse
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parent
AXIS = ROOT / "projects" / "01-axis" / "run.py"
BPSK = ROOT / "projects" / "02-bpsk"
BUILD = ROOT / "build" / "practice"
SUITES = {"3": "TransmitterTests", "4": "ReceiverTests", "5": "BitErrorsTests"}
EXTRA = {
    "phy": ("zynq-practice/run_phy.py",),
    "zynq-data": ("zynq-practice/check_data.py",),
    "rk3568": ("rk3568/test_boot_trace.py", "-v", "-f"),
}


def run(script: Path, *args: str | Path) -> None:
    result = subprocess.run([sys.executable, script, *args], cwd=ROOT)
    if result.returncode:
        raise SystemExit(result.returncode)


def check_packet() -> None:
    packet = BUILD / "axis" / "packet.bin"
    iq = BUILD / "packet.iq"
    received = BUILD / "received.bin"
    run(BPSK / "modem.py", "tx", iq, "--input", packet)
    if iq.stat().st_size != 1024:
        raise SystemExit("Для пакета из четырёх байтов ожидается 1024 байта I/Q.")
    run(BPSK / "modem.py", "rx", iq, "--out", received)
    if received.read_bytes() != packet.read_bytes():
        raise SystemExit("Принятый пакет отличается от пакета из симулятора.")
    print("PASS AXI4-Stream -> BPSK -> packet.bin")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "task", choices=["1", "2", *SUITES, "python", "all", *EXTRA, "materials"],
        help="1–5 — отдельные задачи, python — модем, all — весь тракт AXI/BPSK, "
             "phy — декодер на C, zynq-data — наборы данных, rk3568 — журнал UART, "
             "materials — целостность карты и тестовых данных",
    )
    task = parser.parse_args().task
    if task == "materials":
        run(ROOT / "tools" / "build_roadmap.py", "--check")
        run(ROOT / "projects" / EXTRA["zynq-data"][0])
        return
    if task in EXTRA:
        script, *args = EXTRA[task]
        run(ROOT / "projects" / script, *args)
        return
    if task == "1":
        run(AXIS)
    elif task in ("2", "all"):
        run(AXIS, "--step")

    if task in SUITES:
        run(BPSK / "test_modem.py", "-v", "-f", SUITES[task])
    elif task in ("python", "all"):
        run(BPSK / "test_modem.py", "-v", "-f")

    if task == "all":
        check_packet()


if __name__ == "__main__":
    main()
