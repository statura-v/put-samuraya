"""Запустите одну проверку, например python check.py 3."""

import argparse
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parent
AXIS = ROOT / "projects" / "01-axis" / "run.py"
BPSK = ROOT / "projects" / "02-bpsk"
BUILD = ROOT / "build" / "practice"
MODEM_TESTS = BPSK / "test_modem.py"
ZYNQ = ROOT / "projects" / "zynq-practice"
C_TESTS = ROOT / "projects" / "c-basics" / "run.py"
RADIO_TESTS = ROOT / "projects" / "03-digital" / "test_radio.py"
CHECKS = {
    "1": (AXIS,),
    "2": (AXIS, "--step"),
    "3": (MODEM_TESTS, "-v", "-f", "TransmitterTests"),
    "4": (MODEM_TESTS, "-v", "-f", "ReceiverTests"),
    "5": (MODEM_TESTS, "-v", "-f", "BitErrorsTests"),
    "python": (MODEM_TESTS, "-v", "-f"),
    "phy": (ZYNQ / "run_phy.py",),
    "rk3568": (ROOT / "projects" / "rk3568" / "test_boot_trace.py", "-v", "-f"),
    "zynq-data": (ZYNQ / "check_data.py",),
    "c-bits": (C_TESTS, "bits"),
    "emmc": (C_TESTS, "emmc"),
    "c-ring": (C_TESTS, "ring"),
    "qpsk": (RADIO_TESTS, "-v", "-f", "QPSK"),
    "pilot": (RADIO_TESTS, "-v", "-f", "Pilot"),
    "qam": (RADIO_TESTS, "-v", "-f", "QAM"),
    "decision": (RADIO_TESTS, "-v", "-f", "Decision"),
    "ofdm": (RADIO_TESTS, "-v", "-f", "OFDM"),
    "prefix": (RADIO_TESTS, "-v", "-f", "Prefix"),
    "radio": (RADIO_TESTS, "-v"),
    "zynq-models": (ZYNQ / "test_models.py",),
}
for code in ["Z00", "Z01", "Z02"] + [f"L{n:02}" for n in range(1, 19)]:
    if code == "L07":
        CHECKS[code] = CHECKS["phy"]
    else:
        CHECKS[code] = (ZYNQ / "test_models.py", "-f", "Models.test_" + code)


def run(script: Path, *args: str | Path) -> None:
    # Do not write new bytecode next to the student's files.
    result = subprocess.run([sys.executable, "-B", script, *args], cwd=ROOT)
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
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""Задачи
  1, 2       Источник AXI4-Stream и шаг пакета (Vivado XSim)
  3, 4, 5    Передатчик, приёмник и счётчик битовых ошибок (Python)
  rk3568     Журнал загрузки (Python)
  phy        Декодер PHY (GCC или Clang)
  Z00…Z02    Подготовка RK-ZYNQ7100-F, например python check.py Z02
  L01…L18    Модель одной лабораторной, например python check.py L04
             L07 запускает декодер на C, остальные используют Python
  c-bits     Изменение битового поля на C
  emmc       Границы чтения логических блоков на C
  c-ring     Состояния буфера на C
  qpsk, pilot     Символы QPSK и коррекция фазы
  qam, decision   Передатчик и приёмник 16-QAM
  ofdm, prefix    Поднесущие и циклический префикс

Другие проверки
  python     Модем BPSK и его совместные тесты
  radio      Все задачи QPSK, 16-QAM и OFDM вместе
  all        Задачи 1–5 и передача пакета из XSim через модем
  zynq-data  Тестовые данные лабораторных работ
  zynq-models  Все 20 моделей на Python, без L07 и доступа к плате
  materials  Книга, карта, тесты по главам и данные Zynq""",
    )
    parser.add_argument(
        "task", nargs="?", choices=[*CHECKS, "all", "materials"], metavar="задача",
        help="Номер или название из списка ниже",
    )
    task = parser.parse_args().task
    if task is None:
        parser.print_help()
    elif task == "materials":
        run(ROOT / "tools" / "build_roadmap.py", "--check")
        run(*CHECKS["zynq-data"])
        run(ZYNQ / "test_trace.py")
    elif task == "all":
        run(*CHECKS["2"])
        run(*CHECKS["python"])
        check_packet()
    else:
        run(*CHECKS[task])


if __name__ == "__main__":
    main()
