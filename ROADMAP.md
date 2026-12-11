# Три маршрута обучения

[Интерактивная карта](https://statura-v.github.io/put-samuraya/) · [Начало книги](README.md) · [Журнал](theory/soc-linux/PROGRESS.md) · [Общий опыт](CHECK.md)

Выберите направление. Номера шагов, связи между уроками и прогресс у каждого направления свои. В столбце «Сначала» указаны темы, которые пригодятся в работе. На странице главы можно изменить условия опыта и ответить на три вопроса. После проверки доступны объяснения и повторная попытка.

Для работы без сети откройте [карту](docs/index.html) или [книгу](docs/book.html) в скачанном репозитории. Результаты сохраняются в браузере. Аппаратные измерения записывайте в журнал отдельно.

## Процессоры и Linux

[Читать с начала](https://statura-v.github.io/put-samuraya/book.html#S01) · [Открыть карту](https://statura-v.github.io/put-samuraya/#cpu)

### 1. Как запускается процессор

От первого такта до загрузчика. Проследите, где лежат инструкции и данные на каждой стадии.

| Шаг | Занятие | Раздел | Сначала |
|---|---|---|---|
| 1 | [Внутреннее устройство SoC](https://statura-v.github.io/put-samuraya/book.html#S01) | Глава | — |
| 2 | [Организация памяти](https://statura-v.github.io/put-samuraya/book.html#S02) | Глава | 1 |
| 3 | [От подачи питания до первой программы](https://statura-v.github.io/put-samuraya/book.html#S03) | Глава | 1, 2 |
| 4 | [U-Boot и Barebox перед входом в Linux](https://statura-v.github.io/put-samuraya/book.html#S05) | Глава | 3 |
| 5 | [Diasom RK3568 и две части Barebox](https://statura-v.github.io/put-samuraya/book.html#S06) | Глава | 3, 4 |

### 2. Адреса, MMU и кэш

Переведите виртуальный адрес в физический и проверьте границы страниц и строк кэша.

| Шаг | Занятие | Раздел | Сначала |
|---|---|---|---|
| 6 | [MMIO и семантика аппаратного регистра](https://statura-v.github.io/put-samuraya/book.html#S11) | Глава | 2 |
| 7 | [Зачем процессору MMU](https://statura-v.github.io/put-samuraya/book.html#S12) | Глава | 6 |
| 8 | [Разобрать адрес по битам и проследить page table walk](https://statura-v.github.io/put-samuraya/book.html#S13) | Глава | 7 |
| 9 | [Кэш процессора и адрес строки](https://statura-v.github.io/put-samuraya/book.html#S14) | Глава | 2, 7 |
| 10 | [Права доступа и атрибуты памяти](https://statura-v.github.io/put-samuraya/book.html#S15) | Глава | 6, 9 |
| 11 | [Несколько ядер и видимость данных](https://statura-v.github.io/put-samuraya/book.html#S16) | Глава | 9, 10 |

### 3. Процессы и синхронизация

Смоделируйте гонку и передайте блок между двумя процессами.

| Шаг | Занятие | Раздел | Сначала |
|---|---|---|---|
| 12 | [Процессы и потоки](https://statura-v.github.io/put-samuraya/book.html#S17) | Глава | 7 |
| 13 | [Атомарность и конкурентный доступ](https://statura-v.github.io/put-samuraya/book.html#S18) | Глава | 11, 12 |
| 14 | [Порядок операций и барьеры памяти](https://statura-v.github.io/put-samuraya/book.html#S19) | Глава | 11, 13 |
| 15 | [Выбор механизма синхронизации](https://statura-v.github.io/put-samuraya/book.html#S20) | Глава | 12, 13, 14 |
| 16 | [Из пользовательского кода в ядро и обратно](https://statura-v.github.io/put-samuraya/book.html#S21) | Глава | 7, 12 |
| 17 | [Задача и планировщик Linux](https://statura-v.github.io/put-samuraya/book.html#S22) | Глава | 12, 16 |
| 18 | [IPC и разделяемая память](https://statura-v.github.io/put-samuraya/book.html#S23) | Глава | 12, 15, 16 |
| 19 | [Два процесса и общая память](theory/soc-linux/PROJECTS.md#2-два-процесса-и-общее-кольцо-в-ddr) | Сквозной проект | 15, 18 |

### 4. Сборка Linux и Device Tree

Проследите создание ELF, DTB и загрузочного образа до появления терминала.

| Шаг | Занятие | Раздел | Сначала |
|---|---|---|---|
| 20 | [Device Tree от XSA до работающего ядра](https://statura-v.github.io/put-samuraya/book.html#S24) | Глава | 6 |
| 21 | [Обнаружение устройств и привязка драйвера](https://statura-v.github.io/put-samuraya/book.html#S25) | Глава | 20 |
| 22 | [От исходника C до исполняемого ELF](https://statura-v.github.io/put-samuraya/book.html#S42) | Глава | 16 |
| 23 | [PetaLinux, Yocto и Buildroot в одном проекте](https://statura-v.github.io/put-samuraya/book.html#S43) | Глава | 20, 22 |
| 24 | [Как ядро доходит до терминала](https://statura-v.github.io/put-samuraya/book.html#S44) | Глава | 4, 20, 23 |
| 25 | [Найти границу отказа при загрузке](https://statura-v.github.io/put-samuraya/book.html#S45) | Глава | 3, 4, 24 |

### 5. Работа ядра с устройствами

Сравните MMIO, UIO и драйвер ядра. Проследите жизнь буфера и запроса прерывания.

| Шаг | Занятие | Раздел | Сначала |
|---|---|---|---|
| 26 | [Отображение MMIO в процессе через mmap()](https://statura-v.github.io/put-samuraya/book.html#S26) | Глава | 6, 8 |
| 27 | [UIO — регистры и уведомления в пользовательском процессе](https://statura-v.github.io/put-samuraya/book.html#S27) | Глава | 21, 26 |
| 28 | [Linux Device Model — от compatible до probe](https://statura-v.github.io/put-samuraya/book.html#S28) | Глава | 20, 21 |
| 29 | [Работа драйвера с аппаратными регистрами](https://statura-v.github.io/put-samuraya/book.html#S29) | Глава | 6, 10, 28 |
| 30 | [Пользовательский интерфейс собственного драйвера](https://statura-v.github.io/put-samuraya/book.html#S30) | Глава | 16, 28, 29 |
| 31 | [Обработка IRQ в Linux](https://statura-v.github.io/put-samuraya/book.html#S32) | Глава | 29, 30 |
| 32 | [Как DMA переносит данные](https://statura-v.github.io/put-samuraya/book.html#S33) | Глава | 9, 11 |
| 33 | [Владение буфером и кэширование](https://statura-v.github.io/put-samuraya/book.html#S35) | Глава | 9, 11, 32 |
| 34 | [Два Linux API для одной DMA-передачи](https://statura-v.github.io/put-samuraya/book.html#S36) | Глава | 32, 33 |
| 35 | [Кто переводит адрес устройства](https://statura-v.github.io/put-samuraya/book.html#S37) | Глава | 8, 34 |

### 6. Привилегии ARM и загрузка Rockchip

Разберите режимы выполнения и загрузку Diasom RK3568, затем переходите к сетевому обмену.

| Шаг | Занятие | Раздел | Сначала |
|---|---|---|---|
| 36 | [В каком режиме выполняется инструкция](https://statura-v.github.io/put-samuraya/book.html#S39) | Глава | 16, 31 |
| 37 | [TrustZone и обмен через границу доверия](https://statura-v.github.io/put-samuraya/book.html#S40) | Глава | 36 |
| 38 | [TF-A продолжает работу после запуска Linux](https://statura-v.github.io/put-samuraya/book.html#S41) | Глава | 5, 36, 37 |
| 39 | [Этапы загрузки и журнал UART](projects/rk3568/R01.md) | Rockchip | 5, 36, 38 |
| 40 | [Индикация стадий загрузки](projects/rk3568/R02.md) | Rockchip | 39, 6 |
| 41 | [Device Tree и ревизии SMARC](projects/rk3568/R03.md) | Rockchip | 39, 20, 21 |
| 42 | [Связь GMAC, MDIO и PHY](projects/rk3568/R04.md) | Rockchip | 41 |
| 43 | [От compatible до драйвера Barebox](projects/rk3568/R05.md) | Rockchip | 42, 28 |
| 44 | [Кадры и владение DMA-буфером](projects/rk3568/R06.md) | Rockchip | 43, 33 |
| 45 | [Получение файла в память](projects/rk3568/R07.md) | Rockchip | 44 |

## Zynq и ПЛИС

[Читать с начала](https://statura-v.github.io/put-samuraya/book.html#F01) · [Открыть карту](https://statura-v.github.io/put-samuraya/#zynq)

### 1. Регистры и схемы на ПЛИС

Проверьте сигнал на фронте такта, измерьте период и задержку. Исследуйте память и два варианта FIFO.

| Шаг | Занятие | Раздел | Сначала |
|---|---|---|---|
| 1 | [Регистр, фронт и состояние RTL-блока](https://statura-v.github.io/put-samuraya/book.html#F01) | Основы | — |
| 2 | [Период мигания LED](projects/rk7100/B01.md) | Пример RK7100 | 1 |
| 3 | [Бегущий огонь](projects/rk7100/B02.md) | Пример RK7100 | 2 |
| 4 | [Дребезг кнопки](projects/rk7100/B03.md) | Пример RK7100 | 3 |
| 5 | [PLL и готовность такта](projects/rk7100/B04.md) | Пример RK7100 | 1 |
| 6 | [Как прочитать один временной путь](https://statura-v.github.io/put-samuraya/book.html#F05) | Основы | 5 |
| 7 | [Двухпортовая память](projects/rk7100/B05.md) | Пример RK7100 | 1 |
| 8 | [Форма сигнала из ROM](projects/rk7100/B06.md) | Пример RK7100 | 7 |
| 9 | [FIFO со стандартным чтением](projects/rk7100/B07.md) | Пример RK7100 | 7 |
| 10 | [FIFO с выдачей первого слова](projects/rk7100/B08.md) | Пример RK7100 | 9 |
| 11 | [Как данные пересекают тактовый домен](https://statura-v.github.io/put-samuraya/book.html#F06) | Основы | 6, 10 |

### 2. AXI и источник пакета

Свяжите PS и PL. Проверьте источник с паузами в симуляторе.

| Шаг | Занятие | Раздел | Сначала |
|---|---|---|---|
| 12 | [AMBA AXI на фронтах такта](https://statura-v.github.io/put-samuraya/book.html#S08) | Глава | 1 |
| 13 | [Интерфейсы PS–PL в Zynq-7000](https://statura-v.github.io/put-samuraya/book.html#S09) | Глава | 12 |
| 14 | [Как AXI4-Stream передаёт слово](https://statura-v.github.io/put-samuraya/book.html#F02) | Основы | 1, 12 |
| 15 | [Источник AXI4-Stream](projects/01-axis/01-source.md) | Задача | 14 |
| 16 | [Настраиваемый шаг](projects/01-axis/02-step.md) | Задача | 15 |

### 3. Загрузка и регистровый блок Zynq

Проверьте паспорт платы и карту XSA. Соберите FSBL и испытайте собственный IP.

| Шаг | Занятие | Раздел | Сначала |
|---|---|---|---|
| 17 | [Как загружается Zynq-7000](https://statura-v.github.io/put-samuraya/book.html#S04) | Глава | 13 |
| 18 | [Загрузка Zynq UltraScale+ MPSoC](https://statura-v.github.io/put-samuraya/book.html#S07) | Глава | 17 |
| 19 | [Паспорт стенда](projects/zynq-practice/Z00-board.md) | Подготовка Zynq | 17, 13 |
| 20 | [Физическая карта адресов Zynq-7100](https://statura-v.github.io/put-samuraya/book.html#S10) | Глава | 12, 13 |
| 21 | [Чтение карты XSA](theory/soc-linux/examples/xsa_map.py) | Разбор примера | 19, 20 |
| 22 | [Zynq и управление периферией через AXI4-Lite](https://statura-v.github.io/put-samuraya/book.html#F07) | Основы | 13, 20 |
| 23 | [Периферия AXI4-Lite](projects/zynq-practice/Z02-axi-lite.md) | Подготовка Zynq | 19, 22 |
| 24 | [Проверка регистров в XSim](theory/soc-linux/examples/rtl/README.md) | Разбор примера | 23 |
| 25 | [Загрузчик FSBL](projects/zynq-practice/01-fsbl/README.md) | Практикум Zynq | 19, 17 |
| 26 | [Драйвер I²C](projects/zynq-practice/Z01-i2c.md) | Подготовка Zynq | 19 |
| 27 | [EEPROM в модели I²C](projects/rk7100/B09.md) | Пример RK7100 | 26 |
| 28 | [Конфигурация EEPROM](projects/zynq-practice/02-eeprom/README.md) | Практикум Zynq | 25, 26, 27 |

### 4. Управление и прерывания

Сопоставьте команду, запись в регистр, линию IRQ и обработку события.

| Шаг | Занятие | Раздел | Сначала |
|---|---|---|---|
| 29 | [От линии PL к обработчику прерывания](https://statura-v.github.io/put-samuraya/book.html#S31) | Глава | 13, 20 |
| 30 | [IRQ от PL до Cortex-A9](projects/zynq-practice/03-axi-interrupts/README.md) | Практикум Zynq | 25, 23, 29 |
| 31 | [Связать операцию программы с транзакцией в ILA](https://statura-v.github.io/put-samuraya/book.html#S46) | Глава | 12, 29 |
| 32 | [Пример AXI GPIO на C](theory/soc-linux/examples/axi_gpio_led.c) | Разбор примера | — |
| 33 | [Проверка ID и SCRATCH](theory/soc-linux/examples/zynq7100-mmio.c) | Разбор примера | 23 |
| 34 | [Пример драйвера с IRQ](theory/soc-linux/examples/README-driver.md) | Разбор примера | 24 |
| 35 | [Регистры AXI4-Lite](theory/soc-linux/PROJECTS.md#1-управление-своим-axi4-lite-ip-четырьмя-способами) | Сквозной проект | 30, 34, 31 |
| 36 | [Драйвер Linux](projects/zynq-practice/12-linux-platform-driver/README.md) | Практикум Zynq | 35 |

### 5. DMA и очереди

Настройте перенос в DDR, проверьте дескрипторы и исследуйте смену тактового домена.

| Шаг | Занятие | Раздел | Сначала |
|---|---|---|---|
| 37 | [Какой DMA синтезирован в Zynq-7100](https://statura-v.github.io/put-samuraya/book.html#S34) | Глава | 12, 13 |
| 38 | [Как пакет попадает в DDR](https://statura-v.github.io/put-samuraya/book.html#F08) | Основы | 37 |
| 39 | [От загрузки Zynq до владения DMA-буфером](https://statura-v.github.io/put-samuraya/book.html#F09) | Основы | — |
| 40 | [AXI и внешняя DDR3](projects/rk7100/B10.md) | Пример RK7100 | 37 |
| 41 | [Simple DMA](projects/zynq-practice/04-simple-dma/README.md) | Практикум Zynq | 23, 30, 14 |
| 42 | [Scatter-Gather](projects/zynq-practice/05-scatter-gather/README.md) | Практикум Zynq | 41 |
| 43 | [Асинхронный FIFO](projects/zynq-practice/06-async-fifo-cdc/README.md) | Практикум Zynq | 42, 11 |
| 44 | [Клиент Linux DMAEngine](projects/zynq-practice/13-linux-dmaengine/README.md) | Практикум Zynq | 42, 36 |
| 45 | [Поток через FIFO и DMA в DDR](theory/soc-linux/PROJECTS.md#3-аппаратный-генератор--fifo--dma--ddr--cpu) | Сквозной проект | 43, 44 |

### 6. Ethernet и обмен с памятью

Проверьте PHY, обмен UDP через PS и PL и приём тестового файла в DDR.

| Шаг | Занятие | Раздел | Сначала |
|---|---|---|---|
| 46 | [PHY, MDIO и RGMII](projects/zynq-practice/07-ethernet-phy-mdio/README.md) | Практикум Zynq | 19, 25, 13, 31 |
| 47 | [PS GEM и lwIP RAW](projects/zynq-practice/08-ps-gem-lwip-raw/README.md) | Практикум Zynq | 30, 42, 46 |
| 48 | [ARP и UDP через RGMII](projects/rk7100/B14.md) | Пример RK7100 | 46, 47 |
| 49 | [Ethernet в PL](projects/zynq-practice/09-pl-ethernet-dma/README.md) | Практикум Zynq | 43, 47, 31 |
| 50 | [Сетевой этап после FSBL](projects/zynq-practice/10-network-stage-memory/README.md) | Практикум Zynq | 42, 47 |
| 51 | [TFTP в DDR](projects/zynq-practice/11-tftp-ddr/README.md) | Практикум Zynq | 47, 50 |

### 7. GTX, Aurora и измерения

Сравните физический канал, кодирование и полезную скорость. Подготовьте воспроизводимый отчёт.

| Шаг | Занятие | Раздел | Сначала |
|---|---|---|---|
| 52 | [GTX и счётчики IBERT](projects/rk7100/B11.md) | Пример RK7100 | 6 |
| 53 | [Канал Aurora 8B/10B](projects/rk7100/B12.md) | Пример RK7100 | 52 |
| 54 | [Канал Aurora 64B/66B](projects/rk7100/B13.md) | Пример RK7100 | 53 |
| 55 | [UDP и интерфейс XGMII](projects/rk7100/B15.md) | Пример RK7100 | 54, 48 |
| 56 | [Измерить узкое место тракта, а не только скорость линка](https://statura-v.github.io/put-samuraya/book.html#S47) | Глава | 37, 31 |
| 57 | [Как измерить результат и передать проект коллеге](https://statura-v.github.io/put-samuraya/book.html#F12) | Основы | 31, 56 |

## Модуляция и ЦОС

[Читать с начала](https://statura-v.github.io/put-samuraya/book.html#F03) · [Открыть карту](https://statura-v.github.io/put-samuraya/#dsp)

### 1. Символы и приём BPSK

Начните с байта и сигнала I/Q. Проверьте передатчик и приёмник независимо и оцените долю ошибок.

| Шаг | Занятие | Раздел | Сначала |
|---|---|---|---|
| 1 | [Как информация попадает в I/Q](https://statura-v.github.io/put-samuraya/book.html#F03) | Основы | — |
| 2 | [Передатчик BPSK](projects/02-bpsk/03-transmitter.md) | Задача | 1 |
| 3 | [Решение по символу, шум и разрядность](https://statura-v.github.io/put-samuraya/book.html#F04) | Основы | 1 |
| 4 | [Приёмник BPSK](projects/02-bpsk/04-receiver.md) | Задача | 3 |
| 5 | [Битовые ошибки и BER](projects/02-bpsk/05-bit-errors.md) | Задача | 3 |

### 2. Фильтры и цифровые отсчёты

Исследуйте перенос спектра, поток I/Q и форматы отсчётов. Для расчётов хватит браузера.

| Шаг | Занятие | Раздел | Сначала |
|---|---|---|---|
| 6 | [Фильтр, изменение частоты и поиск начала пакета](https://statura-v.github.io/put-samuraya/book.html#F11) | Основы | 3 |
| 7 | [Непрерывный тракт I/Q и бюджет времени](https://statura-v.github.io/put-samuraya/book.html#S38) | Глава | — |
| 8 | [Пропускная способность DMA](theory/soc-linux/examples/dma_budget.py) | Разбор примера | 7 |
| 9 | [AD9361 от цифрового порта до файла I/Q](https://statura-v.github.io/put-samuraya/book.html#F10) | Основы | 3, 7 |

## Совместные опыты по желанию

### 1. Сквозные проверки

Здесь можно соединить готовые работы. Эти проверки не входят в прогресс трёх направлений.

| Шаг | Занятие | Раздел | Сначала |
|---|---|---|---|
| 1 | [Сквозная проверка](CHECK.md) | Общая проверка | Настраиваемый шаг, Передатчик BPSK, Приёмник BPSK, Битовые ошибки и BER |
| 2 | [Цифровая петля AD9361](theory/soc-linux/PROJECTS.md#4-сквозной-тракт-ad9361-на-zynq-7100) | Сквозной проект | Сквозная проверка, Поток через FIFO и DMA в DDR, AD9361 от цифрового порта до файла I/Q, Как измерить результат и передать проект коллеге |

[Справочник по источникам](theory/soc-linux/READING.md) · [Вернуться к карте](https://statura-v.github.io/put-samuraya/)
