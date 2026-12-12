# Три маршрута обучения

[Интерактивная карта](https://statura-v.github.io/put-samuraya/) · [Начало книги](README.md) · [Журнал](theory/soc-linux/PROGRESS.md) · [Общий опыт](CHECK.md)

Выберите направление. Номера шагов, связи между уроками и прогресс у каждого направления свои. В столбце «Сначала» указаны шаги выбранного направления. Ссылки на другие направления даны для повторения. На странице главы можно изменить условия опыта и ответить на три вопроса. После проверки доступны объяснения и повторная попытка.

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
| 19 | [C3. Кто владеет буфером](projects/c-basics/ring.md) | Задача | 12, 14, 15 |
| 20 | [Два процесса и общая память](theory/soc-linux/PROJECTS.md#2-два-процесса-и-общее-кольцо-в-ddr) | Сквозной проект | 15, 18, 19 |

### 4. Сборка Linux и Device Tree

Проследите создание ELF, DTB и загрузочного образа до появления терминала.

| Шаг | Занятие | Раздел | Сначала |
|---|---|---|---|
| 21 | [Device Tree от XSA до работающего ядра](https://statura-v.github.io/put-samuraya/book.html#S24) | Глава | 6 |
| 22 | [Обнаружение устройств и привязка драйвера](https://statura-v.github.io/put-samuraya/book.html#S25) | Глава | 21 |
| 23 | [От исходника C до исполняемого ELF](https://statura-v.github.io/put-samuraya/book.html#S42) | Глава | 16 |
| 24 | [PetaLinux, Yocto и Buildroot в одном проекте](https://statura-v.github.io/put-samuraya/book.html#S43) | Глава | 21, 23 |
| 25 | [Как ядро доходит до терминала](https://statura-v.github.io/put-samuraya/book.html#S44) | Глава | 4, 21, 24 |
| 26 | [Найти границу отказа при загрузке](https://statura-v.github.io/put-samuraya/book.html#S45) | Глава | 3, 4, 25 |

### 5. Работа ядра с устройствами

Сравните MMIO, UIO и драйвер ядра. Проследите жизнь буфера и запроса прерывания.

| Шаг | Занятие | Раздел | Сначала |
|---|---|---|---|
| 27 | [Отображение MMIO в процессе через mmap()](https://statura-v.github.io/put-samuraya/book.html#S26) | Глава | 6, 8 |
| 28 | [UIO — регистры и уведомления в пользовательском процессе](https://statura-v.github.io/put-samuraya/book.html#S27) | Глава | 22, 27 |
| 29 | [Linux Device Model — от compatible до probe](https://statura-v.github.io/put-samuraya/book.html#S28) | Глава | 21, 22 |
| 30 | [Работа драйвера с аппаратными регистрами](https://statura-v.github.io/put-samuraya/book.html#S29) | Глава | 6, 10, 29 |
| 31 | [Пользовательский интерфейс собственного драйвера](https://statura-v.github.io/put-samuraya/book.html#S30) | Глава | 16, 29, 30 |
| 32 | [Обработка IRQ в Linux](https://statura-v.github.io/put-samuraya/book.html#S32) | Глава | 30, 31 |
| 33 | [Как DMA переносит данные](https://statura-v.github.io/put-samuraya/book.html#S33) | Глава | 9, 11 |
| 34 | [Владение буфером и кэширование](https://statura-v.github.io/put-samuraya/book.html#S35) | Глава | 9, 11, 33 |
| 35 | [Два Linux API для одной DMA-передачи](https://statura-v.github.io/put-samuraya/book.html#S36) | Глава | 33, 34 |
| 36 | [Кто переводит адрес устройства](https://statura-v.github.io/put-samuraya/book.html#S37) | Глава | 8, 35 |

### 6. Привилегии ARM и загрузка Rockchip

Разберите режимы выполнения и загрузку Diasom RK3568, затем переходите к сетевому обмену.

| Шаг | Занятие | Раздел | Сначала |
|---|---|---|---|
| 37 | [В каком режиме выполняется инструкция](https://statura-v.github.io/put-samuraya/book.html#S39) | Глава | 16, 32 |
| 38 | [TrustZone и обмен через границу доверия](https://statura-v.github.io/put-samuraya/book.html#S40) | Глава | 37 |
| 39 | [TF-A продолжает работу после запуска Linux](https://statura-v.github.io/put-samuraya/book.html#S41) | Глава | 5, 37, 38 |
| 40 | [Этапы загрузки и журнал UART](projects/rk3568/R01.md) | Rockchip | 5, 37, 39 |
| 41 | [Индикация стадий загрузки](projects/rk3568/R02.md) | Rockchip | 40, 6 |
| 42 | [Device Tree и ревизии SMARC](projects/rk3568/R03.md) | Rockchip | 40, 21, 22 |
| 43 | [Связь GMAC, MDIO и PHY](projects/rk3568/R04.md) | Rockchip | 42 · [L07](projects/zynq-practice/07-ethernet-phy-mdio/README.md) |
| 44 | [От compatible до драйвера Barebox](projects/rk3568/R05.md) | Rockchip | 43, 29 |
| 45 | [Кадры и владение DMA-буфером](projects/rk3568/R06.md) | Rockchip | 44, 34 |
| 46 | [Получение файла в память](projects/rk3568/R07.md) | Rockchip | 45 · [L11](projects/zynq-practice/11-tftp-ddr/README.md) |

## Zynq и ПЛИС

[Читать с начала](https://statura-v.github.io/put-samuraya/book.html#F01) · [Открыть карту](https://statura-v.github.io/put-samuraya/#zynq)

### 1. Регистры и схемы на ПЛИС

Проверьте сигнал на фронте такта, измерьте период и задержку. Исследуйте память и два варианта FIFO.

| Шаг | Занятие | Раздел | Сначала |
|---|---|---|---|
| 1 | [Регистр, фронт и состояние RTL-блока](https://statura-v.github.io/put-samuraya/book.html#F01) | Основы | — |
| 2 | [Период мигания LED](projects/rk7100/B01.md) | Пример RK7100 | 1 |
| 3 | [Бегущий огонь](projects/rk7100/B02.md) | Пример RK7100 | 2 |
| 4 | [Как прочитать один временной путь](https://statura-v.github.io/put-samuraya/book.html#F05) | Основы | 1 |
| 5 | [PLL и готовность такта](projects/rk7100/B04.md) | Пример RK7100 | 4 |
| 6 | [Двухпортовая память](projects/rk7100/B05.md) | Пример RK7100 | 1 |
| 7 | [Форма сигнала из ROM](projects/rk7100/B06.md) | Пример RK7100 | 6 |
| 8 | [FIFO со стандартным чтением](projects/rk7100/B07.md) | Пример RK7100 | 6 |
| 9 | [FIFO с выдачей первого слова](projects/rk7100/B08.md) | Пример RK7100 | 8 |
| 10 | [Как данные пересекают тактовый домен](https://statura-v.github.io/put-samuraya/book.html#F06) | Основы | 4, 9 |
| 11 | [Дребезг кнопки](projects/rk7100/B03.md) | Пример RK7100 | 3, 10 |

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
| 18 | [Физическая карта адресов Zynq-7100](https://statura-v.github.io/put-samuraya/book.html#S10) | Глава | 12, 13 |
| 19 | [Паспорт стенда](projects/zynq-practice/Z00-board.md) | Подготовка Zynq | 17, 13, 18 · [S01](theory/soc-linux/chapters/01.md) |
| 20 | [Чтение карты XSA](theory/soc-linux/examples/xsa_map.py) | Разбор примера | 19, 18 |
| 21 | [Загрузчик FSBL](projects/zynq-practice/01-fsbl/README.md) | Практикум Zynq | 19, 17, 20 · [S03](theory/soc-linux/chapters/03.md), [S42](theory/soc-linux/chapters/42.md) |
| 22 | [C1. Битовое поле регистра](projects/c-basics/bits.md) | Задача | 18 · [S11](theory/soc-linux/chapters/11.md) |
| 23 | [Zynq и управление периферией через AXI4-Lite](https://statura-v.github.io/put-samuraya/book.html#F07) | Основы | 13, 18 |
| 24 | [Периферия AXI4-Lite](projects/zynq-practice/Z02-axi-lite.md) | Подготовка Zynq | 19, 22, 23 |
| 25 | [Проверка регистров в XSim](theory/soc-linux/examples/rtl/README.md) | Разбор примера | 24 |
| 26 | [Загрузка Zynq UltraScale+ MPSoC](https://statura-v.github.io/put-samuraya/book.html#S07) | Глава | 17 |

### 4. Память RK-ZYNQ7100-F

Сопоставьте eMMC и microSD с выводами платы. Проверьте границы чтения и разберите EEPROM на шине I²C.

| Шаг | Занятие | Раздел | Сначала |
|---|---|---|---|
| 27 | [eMMC и microSD](projects/zynq-practice/14-emmc/README.md) | Практикум Zynq | 17, 19 · [S02](theory/soc-linux/chapters/02.md), [S05](theory/soc-linux/chapters/05.md) |
| 28 | [C2. Границы чтения eMMC](projects/c-basics/emmc.md) | Задача | 27 |
| 29 | [Драйвер I²C](projects/zynq-practice/Z01-i2c.md) | Подготовка Zynq | 19 · [S02](theory/soc-linux/chapters/02.md), [S11](theory/soc-linux/chapters/11.md) |
| 30 | [EEPROM в модели I²C](projects/rk7100/B09.md) | Пример RK7100 | 29 |
| 31 | [Конфигурация EEPROM](projects/zynq-practice/02-eeprom/README.md) | Практикум Zynq | 21, 29, 30 |

### 5. Управление и прерывания

Сопоставьте команду, запись в регистр, линию IRQ и обработку события.

| Шаг | Занятие | Раздел | Сначала |
|---|---|---|---|
| 32 | [От линии PL к обработчику прерывания](https://statura-v.github.io/put-samuraya/book.html#S31) | Глава | 13, 18 |
| 33 | [IRQ от PL до Cortex-A9](projects/zynq-practice/03-axi-interrupts/README.md) | Практикум Zynq | 21, 24, 32 |
| 34 | [Связать операцию программы с транзакцией в ILA](https://statura-v.github.io/put-samuraya/book.html#S46) | Глава | 12, 32 |
| 35 | [Пример AXI GPIO на C](theory/soc-linux/examples/axi_gpio_led.c) | Разбор примера | 18 · [S26](theory/soc-linux/chapters/26.md) |
| 36 | [Проверка ID и SCRATCH](theory/soc-linux/examples/zynq7100-mmio.c) | Разбор примера | 24 · [S26](theory/soc-linux/chapters/26.md) |

### 6. DMA и очереди

Настройте перенос в DDR, проверьте дескрипторы и исследуйте смену тактового домена.

| Шаг | Занятие | Раздел | Сначала |
|---|---|---|---|
| 37 | [Какой DMA синтезирован в Zynq-7100](https://statura-v.github.io/put-samuraya/book.html#S34) | Глава | 12, 13 |
| 38 | [Как пакет попадает в DDR](https://statura-v.github.io/put-samuraya/book.html#F08) | Основы | 37 · [S33](theory/soc-linux/chapters/33.md) |
| 39 | [Измерить узкое место тракта, а не только скорость линка](https://statura-v.github.io/put-samuraya/book.html#S47) | Глава | 37, 34 |
| 40 | [AXI и внешняя DDR3](projects/rk7100/B10.md) | Пример RK7100 | 23, 37 · [S02](theory/soc-linux/chapters/02.md) |
| 41 | [Simple DMA](projects/zynq-practice/04-simple-dma/README.md) | Практикум Zynq | 24, 33, 14, 38 · [S33](theory/soc-linux/chapters/33.md), [S35](theory/soc-linux/chapters/35.md) |
| 42 | [Scatter-Gather](projects/zynq-practice/05-scatter-gather/README.md) | Практикум Zynq | 41, 38 · [S36](theory/soc-linux/chapters/36.md) |
| 43 | [Асинхронный FIFO](projects/zynq-practice/06-async-fifo-cdc/README.md) | Практикум Zynq | 41, 10 |

### 7. Ethernet и обмен с памятью

Проверьте PHY, обмен UDP через PS и PL и приём тестового файла в DDR.

| Шаг | Занятие | Раздел | Сначала |
|---|---|---|---|
| 44 | [PHY, MDIO и RGMII](projects/zynq-practice/07-ethernet-phy-mdio/README.md) | Практикум Zynq | 19, 21, 13, 34, 22 |
| 45 | [PS GEM и lwIP RAW](projects/zynq-practice/08-ps-gem-lwip-raw/README.md) | Практикум Zynq | 33, 44, 39 · [S38](theory/soc-linux/chapters/38.md) |
| 46 | [ARP и UDP через RGMII](projects/rk7100/B14.md) | Пример RK7100 | 44, 45 |
| 47 | [Ethernet в PL](projects/zynq-practice/09-pl-ethernet-dma/README.md) | Практикум Zynq | 43, 45, 34 |
| 48 | [Сетевой этап после FSBL](projects/zynq-practice/10-network-stage-memory/README.md) | Практикум Zynq | 42, 45 · [S42](theory/soc-linux/chapters/42.md) |
| 49 | [TFTP в DDR](projects/zynq-practice/11-tftp-ddr/README.md) | Практикум Zynq | 45, 48 |

### 8. Linux, два ядра и обработка потока

Проверьте драйвер, передайте блок между ядрами и подготовьте фильтр к сквозному опыту.

| Шаг | Занятие | Раздел | Сначала |
|---|---|---|---|
| 50 | [От загрузки Zynq до владения DMA-буфером](https://statura-v.github.io/put-samuraya/book.html#F09) | Основы | 38 · [S24](theory/soc-linux/chapters/24.md), [S36](theory/soc-linux/chapters/36.md) |
| 51 | [Пример драйвера с IRQ](theory/soc-linux/examples/README-driver.md) | Разбор примера | 25 · [S29](theory/soc-linux/chapters/29.md), [S32](theory/soc-linux/chapters/32.md) |
| 52 | [Регистры AXI4-Lite](theory/soc-linux/PROJECTS.md#1-управление-своим-axi4-lite-ip-четырьмя-способами) | Сквозной проект | 33, 51, 34 · [S27](theory/soc-linux/chapters/27.md) |
| 53 | [Драйвер Linux](projects/zynq-practice/12-linux-platform-driver/README.md) | Практикум Zynq | 52 · [S28](theory/soc-linux/chapters/28.md), [S30](theory/soc-linux/chapters/30.md), [S32](theory/soc-linux/chapters/32.md) |
| 54 | [Клиент Linux DMAEngine](projects/zynq-practice/13-linux-dmaengine/README.md) | Практикум Zynq | 42, 53, 50 · [S36](theory/soc-linux/chapters/36.md), [S37](theory/soc-linux/chapters/37.md) |
| 55 | [Поток через FIFO и DMA в DDR](theory/soc-linux/PROJECTS.md#3-аппаратный-генератор--fifo--dma--ddr--cpu) | Сквозной проект | 43, 54 · [budget](theory/soc-linux/examples/dma_budget.py) |
| 56 | [Обмен между ядрами Cortex-A9](projects/zynq-practice/15-amp/README.md) | Практикум Zynq | 42, 53 · [c-ring](projects/c-basics/ring.md), [S19](theory/soc-linux/chapters/19.md), [S35](theory/soc-linux/chapters/35.md) |
| 57 | [Разбор Ethernet-кадра в потоке AXI4-Stream](projects/zynq-practice/16-frame-stream/README.md) | Практикум Zynq | 14, 43, 47 |
| 58 | [Фильтр FIR с фиксированной точкой](projects/zynq-practice/17-fixed-fir/README.md) | Практикум Zynq | 4, 41, 43 · [F11](theory/11-dsp-chain.md), [F17](theory/17-ofdm.md) |
| 59 | [Сбор и передача тестовых данных](projects/zynq-practice/18-capture/README.md) | Практикум Zynq | 47, 54, 57, 58, 39 |

### 9. GTX, Aurora и измерения

Сравните физический канал, кодирование и полезную скорость. Подготовьте воспроизводимый отчёт.

| Шаг | Занятие | Раздел | Сначала |
|---|---|---|---|
| 60 | [GTX и счётчики IBERT](projects/rk7100/B11.md) | Пример RK7100 | 4 |
| 61 | [Канал Aurora 8B/10B](projects/rk7100/B12.md) | Пример RK7100 | 16, 10 |
| 62 | [Канал Aurora 64B/66B](projects/rk7100/B13.md) | Пример RK7100 | 61 |
| 63 | [UDP и интерфейс XGMII](projects/rk7100/B15.md) | Пример RK7100 | 62, 46 |
| 64 | [Как измерить результат и передать проект коллеге](https://statura-v.github.io/put-samuraya/book.html#F12) | Основы | 34, 39 |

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

### 2. QPSK и пилот

Передайте два бита за символ и восстановите ориентацию созвездия по известной точке.

| Шаг | Занятие | Раздел | Сначала |
|---|---|---|---|
| 6 | [QPSK. Два бита в одном символе](https://statura-v.github.io/put-samuraya/book.html#F13) | Основы | 1, 3 |
| 7 | [D1. От байта к точкам QPSK](projects/03-digital/qpsk.md) | Задача | 6 |
| 8 | [Как пилот помогает исправить поворот фазы](https://statura-v.github.io/put-samuraya/book.html#F14) | Основы | 6 |
| 9 | [D2. Восстановление фазы](projects/03-digital/pilot.md) | Задача | 8 |

### 3. 16-QAM и ошибки приёма

Соберите квадратное созвездие. Измерьте, сколько битов меняется при переходе границы.

| Шаг | Занятие | Раздел | Сначала |
|---|---|---|---|
| 10 | [16-QAM. Четыре бита в одной точке](https://statura-v.github.io/put-samuraya/book.html#F15) | Основы | 6 |
| 11 | [D3. Передатчик 16-QAM](projects/03-digital/qam.md) | Задача | 10 |
| 12 | [Как принять 16-QAM в шуме](https://statura-v.github.io/put-samuraya/book.html#F16) | Основы | 3, 10 |
| 13 | [D4. Решение в шуме](projects/03-digital/decision.md) | Задача | 12 |

### 4. Фильтры и OFDM

Разделите два тона на интервале из восьми отсчётов. Подберите префикс для канала с эхом.

| Шаг | Занятие | Раздел | Сначала |
|---|---|---|---|
| 14 | [Фильтр, изменение частоты и поиск начала пакета](https://statura-v.github.io/put-samuraya/book.html#F11) | Основы | 3 |
| 15 | [OFDM. Как разделить поднесущие](https://statura-v.github.io/put-samuraya/book.html#F17) | Основы | 14, 8, 12 |
| 16 | [D5. От спектра к сигналу](projects/03-digital/ofdm.md) | Задача | 15 |
| 17 | [Зачем в OFDM нужен циклический префикс](https://statura-v.github.io/put-samuraya/book.html#F18) | Основы | 15 |
| 18 | [D6. Циклический префикс](projects/03-digital/prefix.md) | Задача | 17 |

### 5. Поток I/Q и форматы отсчётов

Рассчитайте требуемую полосу и проверьте, где лежат данные каналов в памяти.

| Шаг | Занятие | Раздел | Сначала |
|---|---|---|---|
| 19 | [Непрерывный тракт I/Q и бюджет времени](https://statura-v.github.io/put-samuraya/book.html#S38) | Глава | — |
| 20 | [Пропускная способность DMA](theory/soc-linux/examples/dma_budget.py) | Разбор примера | 19 |
| 21 | [AD9361 от цифрового порта до файла I/Q](https://statura-v.github.io/put-samuraya/book.html#F10) | Основы | 3, 19 |

## Совместные опыты по желанию

### 1. Сквозные проверки

Здесь можно соединить готовые работы. Эти проверки не входят в прогресс трёх направлений.

| Шаг | Занятие | Раздел | Сначала |
|---|---|---|---|
| 1 | [Сквозная проверка](CHECK.md) | Общая проверка | Настраиваемый шаг, Передатчик BPSK, Приёмник BPSK, Битовые ошибки и BER |
| 2 | [Цифровая петля AD9361](theory/soc-linux/PROJECTS.md#4-сквозной-тракт-ad9361-на-zynq-7100) | Сквозной проект | Сквозная проверка, Поток через FIFO и DMA в DDR, AD9361 от цифрового порта до файла I/Q, Как измерить результат и передать проект коллеге |

[Справочник по источникам](theory/soc-linux/READING.md) · [Вернуться к карте](https://statura-v.github.io/put-samuraya/)
