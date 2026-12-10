"""Build the course in reading order. Run with --check to audit it without writing."""

import argparse
from collections import Counter
import json
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit

from study_data import audit_study

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / "tools"
COURSE = ROOT / "theory/soc-linux"

# Every step has one home. Existing IDs also serve as durable bookmarks and storage keys.
TRACKS = {
    "cpu": "Процессоры и Linux",
    "zynq": "Zynq и ПЛИС",
    "dsp": "Модуляция и ЦОС",
    "extra": "Совместные опыты по желанию",
}

PHASES = [
    ("cpu", "Как запускается процессор", "От первого такта до загрузчика. Проследите, где лежат инструкции и данные на каждой стадии.",
     "S01 S02 S03 S05 S06"),
    ("cpu", "Адреса, MMU и кэш", "Переведите виртуальный адрес в физический и проверьте границы страниц и строк кэша.",
     "S11 S12 S13 S14 S15 S16"),
    ("cpu", "Процессы и синхронизация", "Смоделируйте гонку и передайте блок между двумя процессами.",
     "S17 S18 S19 S20 S21 S22 S23 ipc"),
    ("cpu", "Сборка Linux и Device Tree", "Проследите создание ELF, DTB и загрузочного образа до появления терминала.",
     "S24 S25 S42 S43 S44 S45"),
    ("cpu", "Работа ядра с устройствами", "Сравните MMIO, UIO и драйвер ядра. Проследите жизнь буфера и запроса прерывания.",
     "S26 S27 S28 S29 S30 S32 S33 S35 S36 S37"),
    ("cpu", "Привилегии ARM и загрузка Rockchip", "Разберите режимы выполнения и загрузку Diasom RK3568, затем переходите к сетевому обмену.",
     "S39 S40 S41 R01 R02 R03 R04 R05 R06 R07"),

    ("zynq", "Регистры и схемы на ПЛИС", "Проверьте сигнал на фронте такта, измерьте период и задержку. Исследуйте память и два варианта FIFO.",
     "F01 B01 B02 B03 B04 F05 B05 B06 B07 B08 F06"),
    ("zynq", "AXI и источник пакета", "Свяжите PS и PL. Проверьте источник с паузами в симуляторе.",
     "S08 S09 F02 source step"),
    ("zynq", "Загрузка и регистровый блок Zynq", "Проверьте паспорт платы и карту XSA. Соберите FSBL и испытайте собственный IP.",
     "S04 S07 Z00 S10 xsa F07 Z02 regs L01 Z01 B09 L02"),
    ("zynq", "Управление и прерывания", "Сопоставьте команду, запись в регистр, линию IRQ и обработку события.",
     "S31 L03 S46 gpio mmio driver registers L12"),
    ("zynq", "DMA и очереди", "Настройте перенос в DDR, проверьте дескрипторы и исследуйте смену тактового домена.",
     "S34 F08 F09 B10 L04 L05 L06 L13 dma"),
    ("zynq", "Ethernet и обмен с памятью", "Проверьте PHY, обмен UDP через PS и PL и приём тестового файла в DDR.",
     "L07 L08 B14 L09 L10 L11"),
    ("zynq", "GTX, Aurora и измерения", "Сравните физический канал, кодирование и полезную скорость. Подготовьте воспроизводимый отчёт.",
     "B11 B12 B13 B15 S47 F12"),

    ("dsp", "Символы и приём BPSK", "Начните с байта и сигнала I/Q. Проверьте передатчик и приёмник независимо и оцените долю ошибок.",
     "F03 tx F04 rx ber"),
    ("dsp", "Фильтры и цифровые отсчёты", "Исследуйте перенос спектра, поток I/Q и форматы отсчётов. Для расчётов хватит браузера.",
     "F11 S38 budget F10"),

    ("extra", "Сквозные проверки", "Здесь можно соединить готовые работы. Эти проверки не входят в прогресс трёх направлений.",
     "check ad9361"),
]

# Cross-topic prerequisites in addition to the explicit reading lists in all 47 chapters.
REQUIRES = {
    "B01": "F01", "B02": "B01", "B03": "B02", "B04": "F01", "F05": "B04",
    "B05": "S02 F01", "B06": "B05", "B07": "B05", "B08": "B07", "F06": "F05 B08",
    "F02": "F01 S08", "source": "F02", "step": "source", "tx": "F03", "F04": "F03",
    "rx": "F04", "ber": "F04", "check": "step tx rx ber", "F11": "F04",
    "Z00": "S04 S09", "xsa": "Z00 S10", "F07": "S09 S11", "Z02": "Z00 F07",
    "regs": "Z02", "ipc": "S20 S23", "L01": "Z00 S04 S42", "Z01": "Z00",
    "B09": "Z01", "L02": "L01 Z01 B09", "gpio": "S26", "mmio": "S26 Z02",
    "L03": "L01 Z02 S31", "driver": "regs S29 S32", "registers": "S27 L03 driver S46",
    "L12": "registers S30 S32", "F08": "S33 S34", "F09": "S24 S36",
    "budget": "S38", "B10": "S34", "L04": "Z02 L03 F02 S35",
    "L05": "L04 S38", "L06": "L05 F06", "L13": "L05 L12 S37",
    "dma": "L06 L13 budget", "L07": "Z00 L01 S09 S46", "L08": "L03 L05 L07 S38",
    "B14": "L07 L08", "L09": "L06 L08 S46", "L10": "L05 L08 S42", "L11": "L08 L10",
    "R01": "S06 S39 S41", "R02": "R01 S11", "R03": "R01 S24 S25",
    "R04": "R03 L07", "R05": "R04 S28", "R06": "R05 S35", "R07": "R06 L11",
    "B11": "F05", "B12": "B11", "B13": "B12", "B15": "B13 B14",
    "F10": "F04 S38", "F12": "S46 S47", "ad9361": "check dma F10 F12",
}

# The first pass through these chapters is a paper exercise. Board-specific
# experiments in the same chapters can be revisited after the corresponding lab.
FIRST_PASS = {
    "S01": "Прочитайте, чем отличаются процессорная часть и программируемая логика. Нарисуйте путь от программы до светодиода. Отметьте, где нужны питание, такт и сброс. На этом шаге достаточно бумаги.",
    "S02": "Добавьте на схему внутреннюю память и внешнюю DDR. Подпишите, где могут размещаться первые инструкции и какие блоки нужны процессору для обращения к DDR.",
    "S03": "Разложите запуск по времени. Для каждого этапа подпишите, кто выполняет код, откуда его читает и что понадобится следующей стадии. Сверку с ELF выполните в работе по FSBL.",
    "S08": "Нарисуйте каналы AXI. Для одной операции записи разнесите адрес и данные на разные такты, затем задержите приём ответа. Отметьте фронт приёма в каждом канале.",
    "S09": "Разделите схему на PS и PL. Нанесите путь команды от процессора к регистру и обратный путь данных от периферии к памяти. Для каждого участка назовите инициатора.",
    "S04": "Разберите маршрут BootROM → FSBL → приложение или U-Boot. Укажите, на какой стадии становится доступна DDR. Проверка образа на плате будет в работе 01.",
    "S05": "Сравните, как U-Boot и Barebox находят ядро и дерево устройств. Выпишите три параметра, которые надо сверить до передачи управления Linux.",
    "S06": "Найдите в главе две части Barebox. Для каждой подпишите доступную память, роль встроенного дерева устройств и возможный источник наблюдений. К UART и светодиодам вернитесь в R01–R02.",
    "S11": "На примере блока lab_regs выпишите базу, смещения и назначение регистров. Сравните обычную запись с очисткой флага по единице. Свой модуль вы спроектируете после главы об AXI4-Lite.",
    "S38": "Рассчитайте требуемую полосу для заданного числа каналов I/Q. Оцените, сколько данных накопится за паузу CPU. На следующем шаге проверьте расчёт на модели.",
}


def read(path):
    return path.read_text(encoding="utf-8-sig")


def plain(line):
    line = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", line)
    return re.sub(r"[*\x60]", "", line).strip()


def catalogue():
    cards = {}

    def add(key, kind, name, path, goal, result, cmd=""):
        if key in cards or not all((name, path, goal, result)):
            raise ValueError(f"Duplicate or incomplete step: {key}")
        url = path.relative_to(ROOT).as_posix() if isinstance(path, Path) else path
        cards[key] = dict(id=key, kind=kind, name=name, doc=url, goal=plain(goal),
                          result=plain(result), command=cmd, needs=REQUIRES.get(key, "").split())

    for path in sorted((COURSE / "chapters").glob("*.md")):
        lines = read(path).splitlines()
        key = "S" + path.stem
        title = re.sub(r"^# \d+\.\s*", "", lines[0])
        task = next((s for s in lines if s.startswith(("**Практика.**", "**Опыт.**"))), "")
        if key == "S22":
            task = "Сопоставьте sched_wakeup и sched_switch для одного потока. Измерьте время ожидания процессора."
        question = next(s for s in lines if s.startswith("**Вопрос.**"))
        add(key, "Глава", title, path, FIRST_PASS.get(key, task.split("**", 2)[-1]),
            question.split("**", 2)[-1])
        cards[key]["needs"] = ["S" + n.zfill(2) for n in re.findall(r"\[(\d+)\]", lines[2])]

    for path in sorted((ROOT / "theory").glob("[0-9][0-9]-*.md")):
        lines = read(path).splitlines()
        exercise = next(s for s in lines if s.startswith(("**Самостоятельная проверка.", "**Проверь понимание.")))
        add("F" + path.name[:2], "Основы", lines[0][2:], path, exercise.split("**", 2)[-1],
            "Проверьте свой расчёт или диаграмму на примере из главы. Объясните один пограничный случай.")

    for row in json.loads(read(TOOLS / "activities.json")):
        path = row["doc"]
        kind = ("Сквозной проект" if "PROJECTS.md#" in path else "Разбор примера" if "/examples/" in path
                else "Общая проверка" if row["id"] == "check" else "Задача")
        add(row["id"], kind, row["name"], path, row["goal"], row["result"], row["command"])

    base = ROOT / "projects/zynq-practice"
    for code, name, path, task, result in re.findall(
            r"^\| \[([Z]?\d\d)\. (.*?)\]\(([^)]+)\) \| (.*?) \| (.*?) \|$", read(base / "README.md"), re.M):
        key = code if code.startswith("Z") else "L" + code
        add(key, "Подготовка Zynq" if key.startswith("Z") else "Практикум Zynq",
            name, base / path, task, result, "python check.py phy" if key == "L07" else "")

    for folder, prefix, kind in [("rk7100", "B", "Пример RK7100"), ("rk3568", "R", "Rockchip")]:
        for path in sorted((ROOT / "projects" / folder).glob(prefix + "[0-9][0-9].md")):
            text = read(path)
            task = text.split("## Порядок работы\n\n")[1].split("\n")[0][3:]
            result = text.split("## Как проверить результат\n\n")[1].split("\n")[0]
            add(path.stem, kind, text.splitlines()[0].split(". ", 1)[1], path, task, result,
                "python check.py rk3568" if path.stem == "R01" else "")

    return cards


def ordered():
    cards = catalogue()
    order = [key for _, _, _, keys in PHASES for key in keys.split()]
    counts = Counter(order)
    problems = [k for k in set(order) | set(cards) if counts[k] != 1 or k not in cards]
    if problems:
        raise ValueError(f"Missing, unknown or repeated cards: {sorted(problems)}")
    if set(REQUIRES) - set(cards):
        raise ValueError("Orphan prerequisite list")
    covered = {c["doc"].split("#")[0] for c in cards.values()}
    for mask in ("theory/soc-linux/chapters/*.md", "theory/??-*.md", "projects/*/??-*.md",
                 "projects/zynq-practice/*/README.md", "projects/zynq-practice/Z*.md",
                 "projects/rk7100/B*.md", "projects/rk3568/R[0-9][0-9].md"):
        for path in ROOT.glob(mask):
            if path.relative_to(ROOT).as_posix() not in covered:
                raise ValueError(f"Unmapped lesson: {path}")
    if len(set(c["doc"] for c in cards.values())) != len(cards):
        raise ValueError("Two cards point to the same material")
    visited = set()
    phases = []
    homes = {k: track for track, _, _, keys in PHASES for k in keys.split()}
    counters = Counter()
    for track, title, target, keys in PHASES:
        items = []
        for key in keys.split():
            card = cards[key]
            unknown = set(card["needs"]) - set(homes)
            if unknown:
                raise ValueError(f"Unknown prerequisites of {key}: {unknown}")
            # A reference to another discipline is useful background, not a gate.
            needs = [k for k in card["needs"] if track == "extra" or homes[k] == track]
            missing = set(needs) - visited
            if missing:
                raise ValueError(f"{key} must follow {missing}")
            if not (ROOT / card["doc"].split("#")[0]).is_file():
                raise FileNotFoundError(card["doc"])
            visited.add(key)
            counters[track] += 1
            items.append(dict(card, track=track, needs=needs, number=counters[track]))
        phases.append(dict(track=track, label=TRACKS[track], title=title, target=target, steps=items))
    return phases



def markdown(phases):
    lines = [
        "# Три маршрута обучения",
        "",
        "[Интерактивная карта](https://statura-v.github.io/put-samuraya/) · [Начало книги](README.md) · "
        "[Журнал](theory/soc-linux/PROGRESS.md) · [Общий опыт](CHECK.md)",
        "",
        "Выберите направление. Номера шагов, связи между уроками и прогресс у каждого направления свои. "
        "В столбце «Сначала» указаны темы, которые пригодятся в работе. "
        "На странице главы можно изменить условия опыта и ответить на три вопроса. После проверки доступны объяснения и повторная попытка.",
        "",
        "Для работы без сети откройте [карту](docs/index.html) или [книгу](docs/book.html) в скачанном репозитории. "
        "Результаты сохраняются в браузере. Аппаратные измерения записывайте в журнал отдельно.",
        "",
    ]
    steps = {s["id"]: s for p in phases for s in p["steps"]}
    for track, label in TRACKS.items():
        subset = [p for p in phases if p["track"] == track]
        lessons = [s for p in subset for s in p["steps"] if re.fullmatch(r"[SF]\d{2}", s["id"])]
        lines.extend([f"## {label}", ""])
        if lessons:
            lines.extend([f"[Читать с начала](https://statura-v.github.io/put-samuraya/book.html#{lessons[0]['id']}) · "
                          f"[Открыть карту](https://statura-v.github.io/put-samuraya/#{track})", ""])
        for index, phase in enumerate(subset, 1):
            lines.extend([f"### {index}. {phase['title']}", "", phase["target"], "",
                          "| Шаг | Занятие | Раздел | Сначала |", "|---|---|---|---|"])
            for s in phase["steps"]:
                prior = ", ".join(str(steps[k]["number"]) if track != "extra" else steps[k]["name"]
                                  for k in s["needs"]) or "—"
                title = s["name"].replace("|", r"\|")
                url = f"https://statura-v.github.io/put-samuraya/book.html#{s['id']}" if s in lessons else s["doc"]
                lines.append(f"| {s['number']} | [{title}]({url}) | {s['kind']} | {prior} |")
            lines.append("")
    lines.append("[Справочник по источникам](theory/soc-linux/READING.md) · [Вернуться к карте](https://statura-v.github.io/put-samuraya/)")
    return "\n".join(lines) + "\n"


def audit_links():
    errors = []
    count = 0
    for folder in ("", "projects", "theory"):
        paths = ROOT.glob("*.md") if not folder else (ROOT / folder).rglob("*.md")
        for path in paths:
            for ref in re.findall(r"\]\(([^)\s]+)\)", read(path)):
                url = urlsplit(ref)
                if url.scheme or url.netloc or not url.path:
                    continue
                count += 1
                target = (path.parent / unquote(url.path)).resolve()
                if not target.is_relative_to(ROOT) or not target.exists():
                    errors.append(f"{path.name} -> {ref}")
                elif url.fragment and target.name == "PROJECTS.md":
                    titles = re.findall(r"^## (.+)$", read(target), re.M)
                    anchors = {re.sub(r"[^\w -]", "", t.lower()).replace(" ", "-") for t in titles}
                    if unquote(url.fragment) not in anchors:
                        errors.append(f"Unknown project: {ref}")
    if errors:
        raise ValueError("\n".join(errors))
    return count


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="check the published files without changing them")
    args = parser.parse_args()
    phases = ordered()
    files = {
        ROOT / "ROADMAP.md": markdown(phases),
        ROOT / "docs/steps.js": "// Generated by tools/build_roadmap.py\nconst phases = "
        + json.dumps(phases, ensure_ascii=False, indent=2) + ";\n",
    }
    for path, data in files.items():
        if args.check:
            if read(path) != data:
                raise SystemExit(f"Outdated {path.name}. Run python tools/build_roadmap.py")
        else:
            path.write_text(data, encoding="utf-8", newline="\n")
    items = [s for p in phases for s in p["steps"]]
    if args.check:
        audit_study(ROOT, items)
        web = read(ROOT / "docs/chapters.js")
        chapters = json.loads(web.split("const chapters = ", 1)[1].split(";\nconst glossary = ", 1)[0])
        expected = {s["id"] for s in items if re.fullmatch(r"[SF]\d\d", s["id"])}
        if set(chapters) != expected:
            raise ValueError("Web reader and roadmap have different sets of chapters")
        for key, body in chapters.items():
            images = re.findall(r'<img [^>]*src="([^"]+)"', body)
            if not images or any(not (ROOT / "docs" / name).is_file() for name in images):
                raise ValueError("Missing web illustration: " + key)
            if any(link not in expected for link in re.findall(r'<a href="#([^"]+)"', body)):
                raise ValueError("Unknown web chapter linked from " + key)
        reader = read(COURSE / "workbench.html")
        raw = reader.split('id="courseData">', 1)[1].split("</script>", 1)[0]
        pages = json.loads(raw)
        slugs = {p["slug"] for p in pages} | {"lesson-" + p["lesson"] for p in pages if p.get("lesson")}
        for item in items:
            if ".md" in item["doc"] and "lesson-" + item["id"] not in slugs:
                raise ValueError("Missing offline lesson: " + item["id"])
    print(f"PASS: {len(phases)} phases, {len(items)} steps, {sum(len(s['needs']) for s in items)} prerequisites, "
          f"{audit_links()} local links.")


if __name__ == "__main__":
    main()
