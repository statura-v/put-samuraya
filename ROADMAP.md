# Пошаговая карта обучения

[Интерактивная карта](https://statura-v.github.io/put-samuraya/) · [Начало книги](README.md) · [Журнал](theory/soc-linux/PROGRESS.md) · [Команды проверки](CHECK.md)

Начните с первого шага. Прочитайте условие, выполните опыт и сохраните наблюдение. Перед переходом к следующему этапу сверьте свой результат с целью этапа. В столбце «Сначала» указаны номера шагов, к которым стоит вернуться при затруднении.

Ветку на другой плате можно отложить. На карте доступны все шаги, даже если предыдущий опыт требует оборудования. Если стенда нет, отметьте в журнале, что удалось проверить на модели, а что осталось измерить.

Чтобы работать без сети, скачайте репозиторий и откройте файл [docs/index.html](docs/index.html). Карта хранит отметки в текущем браузере. В [читалке](theory/soc-linux/workbench.html) доступны главы, задания и модели.

## 01. Архитектура SoC и память

Нарисуйте путь от подачи питания до первого обращения процессора к периферии.

| Шаг | Занятие | Раздел | Сначала |
|---|---|---|---|
| 1 | [Внутреннее устройство SoC](theory/soc-linux/chapters/01.md) | Глава SoC | — |
| 2 | [Организация памяти](theory/soc-linux/chapters/02.md) | Глава SoC | 1 |
| 3 | [От подачи питания до первой программы](theory/soc-linux/chapters/03.md) | Глава SoC | 1, 2 |
| 4 | [Регистр, фронт и состояние RTL-блока](theory/01-rtl.md) | Основы | — |

## 02. Первые схемы на ПЛИС

Проверьте сигнал на фронте такта, затем измерьте период, задержку и поведение при сбросе.

| Шаг | Занятие | Раздел | Сначала |
|---|---|---|---|
| 5 | [Период мигания LED](projects/rk7100/B01.md) | Пример RK7100 | 4 |
| 6 | [Бегущий огонь](projects/rk7100/B02.md) | Пример RK7100 | 5 |
| 7 | [Дребезг кнопки](projects/rk7100/B03.md) | Пример RK7100 | 6 |
| 8 | [PLL и готовность такта](projects/rk7100/B04.md) | Пример RK7100 | 4 |
| 9 | [Как прочитать один временной путь](theory/05-timing.md) | Основы | 8 |
| 10 | [Двухпортовая память](projects/rk7100/B05.md) | Пример RK7100 | 2, 4 |
| 11 | [Форма сигнала из ROM](projects/rk7100/B06.md) | Пример RK7100 | 10 |
| 12 | [FIFO со стандартным чтением](projects/rk7100/B07.md) | Пример RK7100 | 10 |
| 13 | [FIFO с выдачей первого слова](projects/rk7100/B08.md) | Пример RK7100 | 12 |
| 14 | [Как данные пересекают тактовый домен](theory/06-cdc.md) | Основы | 9, 13 |

## 03. AXI и источник пакета

Свяжите процессор с логикой и добейтесь передачи пакета без потерь при паузах.

| Шаг | Занятие | Раздел | Сначала |
|---|---|---|---|
| 15 | [AMBA AXI на фронтах такта](theory/soc-linux/chapters/08.md) | Глава SoC | 1 |
| 16 | [Интерфейсы PS–PL в Zynq-7000](theory/soc-linux/chapters/09.md) | Глава SoC | 15 |
| 17 | [Как AXI4-Stream передаёт слово](theory/02-axis.md) | Основы | 4, 15 |
| 18 | [Источник AXI4-Stream](projects/01-axis/01-source.md) | Задача | 17 |
| 19 | [Настраиваемый шаг](projects/01-axis/02-step.md) | Задача | 18 |

## 04. Цифровая связь на Python

Восстановите сообщение, измерьте ошибки и сверьте пакет из XSim.

| Шаг | Занятие | Раздел | Сначала |
|---|---|---|---|
| 20 | [Как информация попадает в I/Q](theory/03-bpsk.md) | Основы | — |
| 21 | [Передатчик BPSK](projects/02-bpsk/03-transmitter.md) | Задача | 20 |
| 22 | [Решение по символу, шум и разрядность](theory/04-receiver.md) | Основы | 20 |
| 23 | [Приёмник BPSK](projects/02-bpsk/04-receiver.md) | Задача | 22 |
| 24 | [Битовые ошибки и BER](projects/02-bpsk/05-bit-errors.md) | Задача | 22 |
| 25 | [Сквозная проверка](CHECK.md) | Общая проверка | 19, 21, 23, 24 |
| 26 | [Фильтр, изменение частоты и поиск начала пакета](theory/11-dsp-chain.md) | Основы | 22 |

## 05. Загрузка ARM и описание платы

Сопоставьте загрузчики разных платформ, определите ревизию стенда и проверьте карту адресов.

| Шаг | Занятие | Раздел | Сначала |
|---|---|---|---|
| 27 | [Как загружается Zynq-7000](theory/soc-linux/chapters/04.md) | Глава SoC | 2, 3 |
| 28 | [U-Boot и Barebox перед входом в Linux](theory/soc-linux/chapters/05.md) | Глава SoC | 27 |
| 29 | [Diasom RK3568 и две части Barebox](theory/soc-linux/chapters/06.md) | Глава SoC | 3, 28 |
| 30 | [Загрузка Zynq UltraScale+ MPSoC](theory/soc-linux/chapters/07.md) | Глава SoC | 3, 27 |
| 31 | [Паспорт стенда](projects/zynq-practice/Z00-board.md) | Подготовка Zynq | 27, 16 |
| 32 | [Физическая карта адресов Zynq-7100](theory/soc-linux/chapters/10.md) | Глава SoC | 15, 16 |
| 33 | [Чтение карты XSA](theory/soc-linux/examples/xsa_map.py) | Разбор примера | 31, 32 |
| 34 | [MMIO и семантика аппаратного регистра](theory/soc-linux/chapters/11.md) | Глава SoC | 32 |
| 35 | [Zynq и управление периферией через AXI4-Lite](theory/07-zynq-axi.md) | Основы | 16, 34 |
| 36 | [Периферия AXI4-Lite](projects/zynq-practice/Z02-axi-lite.md) | Подготовка Zynq | 31, 35 |
| 37 | [Проверка регистров в XSim](theory/soc-linux/examples/rtl/README.md) | Разбор примера | 36 |

## 06. MMU, кэши и процессы

Разберите перевод адресов и синхронизируйте два процесса через общее кольцо.

| Шаг | Занятие | Раздел | Сначала |
|---|---|---|---|
| 38 | [Зачем процессору MMU](theory/soc-linux/chapters/12.md) | Глава SoC | 32, 34 |
| 39 | [Разобрать адрес по битам и проследить page table walk](theory/soc-linux/chapters/13.md) | Глава SoC | 38 |
| 40 | [Кэш процессора и адрес строки](theory/soc-linux/chapters/14.md) | Глава SoC | 2, 38 |
| 41 | [Права доступа и атрибуты памяти](theory/soc-linux/chapters/15.md) | Глава SoC | 34, 40 |
| 42 | [Несколько ядер и видимость данных](theory/soc-linux/chapters/16.md) | Глава SoC | 40, 41 |
| 43 | [Процессы и потоки](theory/soc-linux/chapters/17.md) | Глава SoC | 38 |
| 44 | [Атомарность и конкурентный доступ](theory/soc-linux/chapters/18.md) | Глава SoC | 42, 43 |
| 45 | [Порядок операций и барьеры памяти](theory/soc-linux/chapters/19.md) | Глава SoC | 42, 44 |
| 46 | [Выбор механизма синхронизации](theory/soc-linux/chapters/20.md) | Глава SoC | 43, 44, 45 |
| 47 | [Из пользовательского кода в ядро и обратно](theory/soc-linux/chapters/21.md) | Глава SoC | 38, 43 |
| 48 | [Задача и планировщик Linux](theory/soc-linux/chapters/22.md) | Глава SoC | 43, 47 |
| 49 | [IPC и разделяемая память](theory/soc-linux/chapters/23.md) | Глава SoC | 43, 46, 47 |
| 50 | [Два процесса и общая память](theory/soc-linux/PROJECTS.md#2-два-процесса-и-общее-кольцо-в-ddr) | Сквозной проект | 46, 49 |

## 07. Сборка Linux и Device Tree

Проследите создание ELF, DTB и загрузочного образа до появления терминала.

| Шаг | Занятие | Раздел | Сначала |
|---|---|---|---|
| 51 | [Device Tree от XSA до работающего ядра](theory/soc-linux/chapters/24.md) | Глава SoC | 16, 32 |
| 52 | [Обнаружение устройств и привязка драйвера](theory/soc-linux/chapters/25.md) | Глава SoC | 51 |
| 53 | [От исходника C до исполняемого ELF](theory/soc-linux/chapters/42.md) | Глава SoC | 27, 47 |
| 54 | [PetaLinux, Yocto и Buildroot в одном проекте](theory/soc-linux/chapters/43.md) | Глава SoC | 51, 53 |
| 55 | [Как ядро доходит до терминала](theory/soc-linux/chapters/44.md) | Глава SoC | 28, 51, 54 |
| 56 | [Найти границу отказа при загрузке](theory/soc-linux/chapters/45.md) | Глава SoC | 3, 28, 55 |

## 08. Запуск Zynq и EEPROM

Соберите FSBL и проверьте формат конфигурации до обращения к физической памяти платы.

| Шаг | Занятие | Раздел | Сначала |
|---|---|---|---|
| 57 | [Загрузчик FSBL](projects/zynq-practice/01-fsbl/README.md) | Практикум Zynq | 31, 27, 53 |
| 58 | [Драйвер I²C](projects/zynq-practice/Z01-i2c.md) | Подготовка Zynq | 31 |
| 59 | [EEPROM в модели I²C](projects/rk7100/B09.md) | Пример RK7100 | 58 |
| 60 | [Конфигурация EEPROM](projects/zynq-practice/02-eeprom/README.md) | Практикум Zynq | 57, 58, 59 |

## 09. MMIO, драйверы и IRQ

Сопоставьте обращение из приложения с шиной, прерыванием и действиями драйвера.

| Шаг | Занятие | Раздел | Сначала |
|---|---|---|---|
| 61 | [Отображение MMIO в процессе через mmap()](theory/soc-linux/chapters/26.md) | Глава SoC | 32, 34, 39 |
| 62 | [Пример AXI GPIO на C](theory/soc-linux/examples/axi_gpio_led.c) | Разбор примера | 61 |
| 63 | [Проверка ID и SCRATCH](theory/soc-linux/examples/zynq7100-mmio.c) | Разбор примера | 61, 36 |
| 64 | [UIO — регистры и уведомления в пользовательском процессе](theory/soc-linux/chapters/27.md) | Глава SoC | 52, 61 |
| 65 | [Linux Device Model — от compatible до probe](theory/soc-linux/chapters/28.md) | Глава SoC | 51, 52 |
| 66 | [Работа драйвера с аппаратными регистрами](theory/soc-linux/chapters/29.md) | Глава SoC | 34, 41, 65 |
| 67 | [Пользовательский интерфейс собственного драйвера](theory/soc-linux/chapters/30.md) | Глава SoC | 47, 65, 66 |
| 68 | [От линии PL к обработчику прерывания](theory/soc-linux/chapters/31.md) | Глава SoC | 16, 51 |
| 69 | [IRQ от PL до Cortex-A9](projects/zynq-practice/03-axi-interrupts/README.md) | Практикум Zynq | 57, 36, 68 |
| 70 | [Обработка IRQ в Linux](theory/soc-linux/chapters/32.md) | Глава SoC | 66, 68 |
| 71 | [Связать операцию программы с транзакцией в ILA](theory/soc-linux/chapters/46.md) | Глава SoC | 15, 66, 70 |
| 72 | [Пример драйвера с IRQ](theory/soc-linux/examples/README-driver.md) | Разбор примера | 37, 66, 70 |
| 73 | [Регистры AXI4-Lite](theory/soc-linux/PROJECTS.md#1-управление-своим-axi4-lite-ip-четырьмя-способами) | Сквозной проект | 64, 69, 72, 71 |
| 74 | [Драйвер Linux](projects/zynq-practice/12-linux-platform-driver/README.md) | Практикум Zynq | 73, 67, 70 |

## 10. Режимы ARM и доверенная прошивка

Установите, где исполняются загрузчик, монитор, ядро и пользовательский код.

| Шаг | Занятие | Раздел | Сначала |
|---|---|---|---|
| 75 | [В каком режиме выполняется инструкция](theory/soc-linux/chapters/39.md) | Глава SoC | 30, 47, 68 |
| 76 | [TrustZone и обмен через границу доверия](theory/soc-linux/chapters/40.md) | Глава SoC | 75 |
| 77 | [TF-A продолжает работу после запуска Linux](theory/soc-linux/chapters/41.md) | Глава SoC | 29, 30, 75, 76 |

## 11. DMA, DDR и непрерывный поток

Пройдите от одного буфера до кольца, двух доменов тактирования и клиента DMAEngine.

| Шаг | Занятие | Раздел | Сначала |
|---|---|---|---|
| 78 | [Как DMA переносит данные](theory/soc-linux/chapters/33.md) | Глава SoC | 16, 40 |
| 79 | [Какой DMA синтезирован в Zynq-7100](theory/soc-linux/chapters/34.md) | Глава SoC | 15, 16, 78 |
| 80 | [Владение буфером и кэширование](theory/soc-linux/chapters/35.md) | Глава SoC | 40, 42, 78 |
| 81 | [Как пакет попадает в DDR](theory/08-dma.md) | Основы | 78, 79 |
| 82 | [Два Linux API для одной DMA-передачи](theory/soc-linux/chapters/36.md) | Глава SoC | 78, 80 |
| 83 | [Кто переводит адрес устройства](theory/soc-linux/chapters/37.md) | Глава SoC | 39, 82 |
| 84 | [От загрузки Zynq до владения DMA-буфером](theory/09-linux.md) | Основы | 51, 82 |
| 85 | [Непрерывный тракт I/Q и бюджет времени](theory/soc-linux/chapters/38.md) | Глава SoC | 49, 79, 82 |
| 86 | [Пропускная способность DMA](theory/soc-linux/examples/dma_budget.py) | Разбор примера | 85 |
| 87 | [AXI и внешняя DDR3](projects/rk7100/B10.md) | Пример RK7100 | 79 |
| 88 | [Simple DMA](projects/zynq-practice/04-simple-dma/README.md) | Практикум Zynq | 36, 69, 17, 80 |
| 89 | [Scatter-Gather](projects/zynq-practice/05-scatter-gather/README.md) | Практикум Zynq | 88, 85 |
| 90 | [Асинхронный FIFO](projects/zynq-practice/06-async-fifo-cdc/README.md) | Практикум Zynq | 89, 14 |
| 91 | [Клиент Linux DMAEngine](projects/zynq-practice/13-linux-dmaengine/README.md) | Практикум Zynq | 89, 74, 83 |
| 92 | [Поток через FIFO и DMA в DDR](theory/soc-linux/PROJECTS.md#3-аппаратный-генератор--fifo--dma--ddr--cpu) | Сквозной проект | 90, 91, 86 |

## 12. Ethernet на Zynq

Проверьте PHY, обмен UDP через PS и PL, затем приём тестового файла в DDR.

| Шаг | Занятие | Раздел | Сначала |
|---|---|---|---|
| 93 | [PHY, MDIO и RGMII](projects/zynq-practice/07-ethernet-phy-mdio/README.md) | Практикум Zynq | 31, 57, 16, 71 |
| 94 | [PS GEM и lwIP RAW](projects/zynq-practice/08-ps-gem-lwip-raw/README.md) | Практикум Zynq | 69, 89, 93, 85 |
| 95 | [ARP и UDP через RGMII](projects/rk7100/B14.md) | Пример RK7100 | 93, 94 |
| 96 | [Ethernet в PL](projects/zynq-practice/09-pl-ethernet-dma/README.md) | Практикум Zynq | 90, 94, 71 |
| 97 | [Сетевой этап после FSBL](projects/zynq-practice/10-network-stage-memory/README.md) | Практикум Zynq | 89, 94, 53 |
| 98 | [TFTP в DDR](projects/zynq-practice/11-tftp-ddr/README.md) | Практикум Zynq | 94, 97 |

## 13. Rockchip RK3568 и Barebox

Проследите загрузку Diasom, проверьте дерево устройств и исследуйте ранний сетевой обмен.

| Шаг | Занятие | Раздел | Сначала |
|---|---|---|---|
| 99 | [Этапы загрузки и журнал UART](projects/rk3568/R01.md) | Rockchip | 29, 75, 77 |
| 100 | [Индикация стадий загрузки](projects/rk3568/R02.md) | Rockchip | 99, 34 |
| 101 | [Device Tree и ревизии SMARC](projects/rk3568/R03.md) | Rockchip | 99, 51, 52 |
| 102 | [Связь GMAC, MDIO и PHY](projects/rk3568/R04.md) | Rockchip | 101, 93 |
| 103 | [От compatible до драйвера Barebox](projects/rk3568/R05.md) | Rockchip | 102, 65 |
| 104 | [Кадры и владение DMA-буфером](projects/rk3568/R06.md) | Rockchip | 103, 80 |
| 105 | [Получение файла в память](projects/rk3568/R07.md) | Rockchip | 104, 98 |

## 14. GTX, Aurora и XAUI

Сравните физический канал, кодирование и полезную скорость двух сетевых трактов.

| Шаг | Занятие | Раздел | Сначала |
|---|---|---|---|
| 106 | [GTX и счётчики IBERT](projects/rk7100/B11.md) | Пример RK7100 | 9 |
| 107 | [Канал Aurora 8B/10B](projects/rk7100/B12.md) | Пример RK7100 | 106 |
| 108 | [Канал Aurora 64B/66B](projects/rk7100/B13.md) | Пример RK7100 | 107 |
| 109 | [UDP через XAUI](projects/rk7100/B15.md) | Пример RK7100 | 108, 95 |

## 15. Измерения и цифровой тракт AD9361

Найдите узкое место и подтвердите сквозную передачу измерениями на стенде.

| Шаг | Занятие | Раздел | Сначала |
|---|---|---|---|
| 110 | [Измерить узкое место тракта, а не только скорость линка](theory/soc-linux/chapters/47.md) | Глава SoC | 79, 80, 85, 71 |
| 111 | [AD9361 от цифрового порта до файла I/Q](theory/10-ad9361.md) | Основы | 22, 85 |
| 112 | [Как измерить результат и передать проект коллеге](theory/12-engineering.md) | Основы | 71, 110 |
| 113 | [Цифровая петля AD9361](theory/soc-linux/PROJECTS.md#4-сквозной-тракт-ad9361-на-zynq-7100) | Сквозной проект | 25, 92, 111, 112 |

[Справочник по источникам](theory/soc-linux/READING.md) · [Вернуться к карте](https://statura-v.github.io/put-samuraya/)
