# Книжка по практике

[![Открыть карту из 15 этапов. От архитектуры SoC и первых схем до Linux, Ethernet и цифровой связи на платах Zynq и Rockchip](docs/roadmap.svg)](https://statura-v.github.io/put-samuraya/)

**[Начать с первого шага →](https://statura-v.github.io/put-samuraya/#S01)** · [Все 113 шагов в Markdown](ROADMAP.md) · [Журнал занятий](theory/soc-linux/PROGRESS.md)

Кастомный сборник задач по архитектуре SoC, программируемой логике и Embedded Linux. В нём 59 глав, практикумы на SystemVerilog, Python и C, примеры для RK-ZYNQ7100-F и задания по Rockchip RK3568.

## Как проходить

Откройте [карту обучения](https://statura-v.github.io/put-samuraya/). В каждом шаге есть задание, ссылки на нужные предыдущие темы и способ проверить результат. После проверки отметьте шаг и нажмите «Дальше». Кнопка «Продолжить» возвращает к первому непройденному шагу. Отметки сохраняются в браузере.

Для начала достаточно компьютера. Если для опыта нужна плата, можно сначала разобрать схему и провести симуляцию, а измерение отметить в журнале отдельно.

| Этапы | Чему научитесь | Перейти |
|---|---|---|
| 01–02 | Разобрать устройство SoC, проверить такты, сброс, RAM и FIFO | [Архитектура](theory/soc-linux/chapters/01.md) · [15 примеров для RK7100](projects/rk7100/README.md) |
| 03–04 | Передать пакет по AXI4-Stream и восстановить байты из сигнала BPSK | [Источник на RTL](projects/01-axis/README.md) · [Модем на Python](projects/02-bpsk/README.md) |
| 05–08 | Проследить загрузку ARM, разобраться с MMU, процессами, Device Tree и FSBL | [Курс SoC и Linux](theory/soc-linux/README.md) · [Практикум Zynq](projects/zynq-practice/README.md) |
| 09–12 | Написать драйвер, обработать IRQ, передать данные через DMA и Ethernet | [Работы для Zynq-7100](projects/zynq-practice/README.md) · [Четыре проекта](theory/soc-linux/PROJECTS.md) |
| 13 | Проверить загрузку Diasom, индикацию, GMAC и приём файла | [Семь работ по RK3568 и Barebox](projects/rk3568/README.md) |
| 14–15 | Сравнить GTX, Aurora и XAUI, измерить задержку цифровой петли | [Высокоскоростные интерфейсы](projects/rk7100/B11.md) · [Тракт AD9361](theory/soc-linux/PROJECTS.md#4-сквозной-тракт-ad9361-на-zynq-7100) |

## Задачи с автопроверкой решений

Запускайте команды из корня репозитория с Python 3.10+. В Windows вместо `python` можно использовать `py -3`. Для первых двух задач нужен [Vivado XSim](projects/01-axis/README.md), для декодера PHY — GCC или Clang. Для остальных задач в таблице достаточно стандартной библиотеки Python.

| Что сделать | Условие | Проверка |
|---|---|---|
| Передать пакет без потерь при паузах приёмника | [1. Источник AXI4-Stream](projects/01-axis/01-source.md) | `python check.py 1` |
| Сохранить шаг между байтами до конца пакета | [2. Настраиваемый шаг](projects/01-axis/02-step.md) | `python check.py 2` |
| Преобразовать байты в пары I/Q | [3. Передатчик BPSK](projects/02-bpsk/03-transmitter.md) | `python check.py 3` |
| Восстановить байты из записи с шумом | [4. Приёмник BPSK](projects/02-bpsk/04-receiver.md) | `python check.py 4` |
| Подсчитать ошибочные биты и сравнить окна приёма | [5. Битовые ошибки и BER](projects/02-bpsk/05-bit-errors.md) | `python check.py 5` |
| Распознать состояние PHY по снимкам регистров | [Zynq 07. Декодер PHY на C](projects/zynq-practice/07-ethernet-phy-mdio/README.md) | `python check.py phy` |
| Проверить порядок стадий загрузки в журнале UART | [RK3568 R01. Журнал загрузки](projects/rk3568/R01.md) | `python check.py rk3568` |

В `main` для этих семи задач оставлены заготовки. До реализации тесты ожидаемо завершаются ошибкой. Команда `python check.py python` проверяет весь модем. После задач 1–5 запустите [сквозную проверку](CHECK.md) командой `python check.py all`.

> Готовые решения базового источника и модема есть в отдельной ветке [`reference/demo-v1`](https://github.com/statura-v/put-samuraya/tree/reference/demo-v1). Настраиваемого шага там ещё нет. Заглядывать в ответы до собственной попытки или нет — на вашу совесть.

## Материалы и проверки

- [12 глав по RTL и связи](theory/README.md) и [47 глав по SoC и Linux](theory/soc-linux/README.md) дополнены [учебником в PDF](theory/soc-linux/materials/rk3568-zynq-boot-guide.pdf) и [практикумом DTS/DTB](theory/soc-linux/materials/rk3568-zynq-dt-lab.zip).
- Для работы без сети скачайте репозиторий и откройте [docs/index.html](docs/index.html) или [тренажёр с моделями](theory/soc-linux/workbench.html).
- `python check.py materials` проверяет карту, порядок тем, внутренние ссылки и данные лабораторных работ. Для проверки реальной платы нужны измерения из условий соответствующих заданий.
