"""Проверка одного пакета по CSV с фронтами AXI4-Stream в работах 04, 09 и 16."""

import argparse
import csv
from pathlib import Path

from check_data import rows


def verify(stream, expected, last_wait=None):
    """Raise ValueError at the first discrepancy. No reset in this recording."""
    data = csv.DictReader(stream)
    columns = ["cycle", "tvalid", "tready", "tdata", "tkeep", "tlast"]
    if data.fieldnames != columns:
        raise ValueError("Нужен заголовок " + ",".join(columns))
    received = waits = beats = 0
    previous = held = None
    for row in data:
        if None in row or None in row.values():
            raise ValueError(f"Строка {data.line_num}: ожидалось шесть полей")
        cycle = int(row["cycle"])
        if previous is not None and cycle != previous + 1:
            raise ValueError(f"После фронта {previous} ожидался {previous+1}, получен {cycle}")
        previous = cycle
        if row["tvalid"] not in ("0", "1") or row["tready"] not in ("0", "1"):
            raise ValueError(f"Фронт {cycle}: TVALID и TREADY должны быть 0 или 1")
        if row["tvalid"] == "0":
            if held is not None:
                raise ValueError(f"Фронт {cycle}: TVALID снят до приёма слова")
            continue
        if received == len(expected):
            raise ValueError(f"Фронт {cycle}: лишнее слово после конца пакета")

        word = int(row["tdata"], 16)
        keep = int(row["tkeep"], 16)
        if not 0 <= word < 2**32 or row["tlast"] not in ("0", "1"):
            raise ValueError(f"Фронт {cycle}: проверьте разрядность TDATA и TLAST")
        last = int(row["tlast"])
        count = min(4, len(expected) - received)
        if keep != (1 << count) - 1:
            raise ValueError(f"Фронт {cycle}: маска TKEEP не соответствует {count} байтам")
        if last != (received + count == len(expected)):
            raise ValueError(f"Фронт {cycle}: неверный TLAST")
        payload = word.to_bytes(4, "little")[:count]
        if held is not None and payload != held:
            raise ValueError(f"Фронт {cycle}: изменились данные во время паузы")
        if row["tready"] == "0":
            held = payload
            waits += last
            continue

        for byte in payload:
            if byte != expected[received]:
                raise ValueError(f"Фронт {cycle}, байт {received}: ожидался "
                                 f"{expected[received]:02X}, получен {byte:02X}")
            received += 1
        held = None
        beats += 1
    if received != len(expected):
        raise ValueError(f"Запись оборвалась: принято {received} из {len(expected)} байтов")
    if last_wait is not None and waits != last_wait:
        raise ValueError(f"Пауза последнего слова: ожидалось {last_wait} тактов, получено {waits}")
    return beats, waits


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    request = parser.add_mutually_exclusive_group(required=True)
    request.add_argument("--size", type=int, help="Работа 04, длина 1…4096 при seed=0xC3")
    request.add_argument("--frame", type=int, choices=range(1, 7), help="Работы 09 и 16, номер кадра из frames.csv")
    parser.add_argument("--last-wait", type=int, help="Требуемое число фронтов ожидания с TLAST")
    args = parser.parse_args()
    if args.size is not None:
        if not 1 <= args.size <= 4096:
            parser.error("Допустимая длина 1…4096")
        expected = bytes((0xc3+i) % 256 for i in range(args.size))
    else:
        frames = {int(r["seq"]): bytes.fromhex(r["frame_hex"]) for r in rows(9, "frames")}
        expected = frames[args.frame]
    try:
        with args.csv.open(encoding="utf-8-sig", newline="") as stream:
            beats, waits = verify(stream, expected, args.last_wait)
    except (ValueError, OSError, csv.Error) as error:
        raise SystemExit(f"FAIL {error}") from None
    print(f"PASS: слов {beats}, байтов {len(expected)}, тактов ожидания последнего слова {waits}.")


if __name__ == "__main__":
    main()
