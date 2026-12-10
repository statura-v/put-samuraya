# 07. Ethernet на Zynq: PHY, MDIO, RGMII и аудит платы

[Все работы Zynq](../README.md) · [Карта платы](../../../theory/soc-linux/HARDWARE.md) · [Тестовые данные](fixtures/) · [Файл для решения](src/phy_decode.c) · [Тесты на C](tests/test_phy_decode.c)

Целевая среда: TZT Zynq-7100 / XC7Z100, Vivado и Vitis Classic 2023.2, standalone ARM Cortex-A9, отдельный учебный проект. Предыдущий модуль — [06: FIFO/CDC](../06-async-fifo-cdc/README.md). Результат работы — обоснованная схема соединения Ethernet именно своей платы, самостоятельно реализованная диагностика PHY с ограничением времени, проверенные PHY ID и состояние link. Не требуется писать сетевой стек, передавать Ethernet-кадры, использовать DMA или изменять FSBL. Это следующий этап, а не уже выполненная работа.

## 1. Сначала установи, что именно подключено

Предварительно прочти [главу 9](../../../theory/soc-linux/chapters/09.md), [главу 46](../../../theory/soc-linux/chapters/46.md), [FSBL](../01-fsbl/README.md), паспорт стенда Z00. Повтори адресацию MMIO, `struct`, указатели, `uint16_t` и `uint32_t`, read-modify-write, таймеры, принципы CDC. В существующем курсе подробно разобраны AXI и DMA, но не введена отдельная проверка физического Ethernet-интерфейса.

Точная ревизия PCB TZT, модель и количество PHY, разводка до MIO/PL, напряжения и источник задержек RGMII пока **не подтверждены**. Предыдущий XSA проекта AD9361 не является схемой платы. Не переносить на TZT адрес PHY или параметры JL2121 с другой отладочной платы. Не подключать произвольный модуль к FMC/GPIO только потому, что у него есть RJ45. Для этого опыта ничего покупать не требуется, если есть подтверждённый PS Ethernet; при отсутствии доступного PHY — выполнить host-тесты и архитектурный аудит, пометить аппаратную часть как blocked.

Заполни `fixtures/board_audit_template.csv`. Источник каждого факта: маркировка PCB/микросхемы, схема именно этой ревизии, datasheet PHY, согласованный XDC/BD/XSA, измерение или лог. Недостающие факты оставить `UNKNOWN`, не заполнять «типовыми» значениями.

Контрольные вопросы:

- Куда идут TXD[3:0], RXD[3:0], TXC, RXC, TX_CTL, RX_CTL? К контактам PS MIO или PL I/O bank? Если GMII через EMIO, где GMII-to-RGMII conversion?
- Откуда берутся MDC и MDIO? Кто единственный master на этой шине? Не обязательно тот же GEM, что передаёт Ethernet-данные. Где pull-up и как реализуется tri-state? Какие PHYAD страпы (проверить datasheet, включая особое значение 0)?
- Кто и с какой полярностью управляет RESET_N? Какие требования power-on reset, clock startup, strap sampling? Какой reference clock требуется PHY и откуда он берётся? Не путать его с RGMII TXC/RXC.
- Какое напряжение PHY I/O и VCCO банка? Какая задержка TX/RX задана дорожками, MAC/bridge или PHY? Есть ли magnetics, корректный RJ45 и согласование?

Не переключай pinmux, не управляй reset и не программируй PL I/O, если цепи и уровни не подтверждены. Не допускай двух источников на одном физическом выводе или двух master на MDIO. Не изменяй рабочий AD9361, QSPI/eMMC и рабочую SD. Перед опытом завершить работу Linux штатно, отключить рабочий носитель (при выключенном питании), использовать учебный стенд, JTAG или отдельную проверенную SD из 01. Не останавливать сетевой интерфейс, через который администрируется рабочая система. Не менять напряжения, перемычки или соединения на включённой плате. Для проверки линка использовать прямое соединение с отдельным ПК или изолированный коммутатор без доступа к производственной сети.

## 2. Различай три архитектуры

```text
A. PS GEM через MIO
CPU -> APB/MMIO -> GEM (MAC + MDIO + DMA) -> RGMII MIO -> PHY -> magnetics -> RJ45
                    | DMA master -> PS interconnect -> DDR

B. PS GEM через EMIO
CPU -> GEM (тот же MAC/MDIO/DMA в PS) -> GMII/MII EMIO
                                      -> подходящий PL bridge -> RGMII PL pins -> PHY

C. Независимый AXI Ethernet MAC в PL
CPU -> M_AXI_GP0 -> AXI4-Lite -> AXI Ethernet subsystem (MAC + MDIO)
                              -> RGMII PL pins -> PHY
       в будущей работе:
DDR <-> S_AXI_HP <-> AXI DMA (MM2S/S2MM, SG) <-> AXI4-Stream MAC data/control/status
```

Схемы логические: маршрут MDIO и reset в каждом случае подтверждается отдельно. В A и B DMA уже входит в GEM, это не XAxiDma. EMIO переносит сигналы PS в PL, но не переносит аппаратный GEM в PL. При B необходима конфигурация PL, преобразователь интерфейса и верные тактовые домены; A не требует PL MAC и его AXI DMA. В C для будущих кадров нужно подключить не только data AXIS, но и предусмотренные выбранной конфигурацией control/status AXIS. Не заменяй это произвольным одноканальным AXIS без проверки PG138. Для работы лишь с MDIO всё равно нужны доступные регистры, нужные clocks/reset и физический доступ до MDC/MDIO; возможность конкретной конфигурации IP без DMA проверяется по generated design/example design. Если IP требует подключённых DMA/FIFO для корректной инициализации или BSP, подготовь документированный аппаратный тракт по примеру производителя, но не запускай передачу кадров в этой работе.

| Узел | Функция | Как наблюдать |
|---|---|---|
| MAC | Ethernet-кадры, адреса MAC, FCS, управление потоком | регистры и статистика; позже захват кадров |
| PHY | физический сигнал, link partner, автосогласование, физический интерфейс MAC–PHY | маркировка, MDIO, LED (по схеме), datasheet |
| MDIO/MDC | отдельный канал конфигурации/диагностики PHY | анализатор/осциллограф, регистры контроллера |
| RGMII | параллельный DDR-интерфейс кадра между MAC и PHY | timing/XDC и измерения; не путать с DDR SDRAM |
| DDR | память кадров и дескрипторов после подключения DMA | linker map, адреса, cache ownership |

**Решение о ветке.** Сначала A, если подтверждён физический PS GEM. Если PHY доступен через EMIO, изучить B с подходящим bridge. C выполнять только при доказанном физическом PL PHY и параметрах I/O. Если на плате один PS PHY, нельзя «подключить» его к независимому MAC через произвольный AXI interconnect. Отсутствие PL PHY не блокирует A и host-часть.

## 3. MDIO Clause 22 от кадра до регистров

MDC формирует MAC/контроллер управления, MDIO — двунаправленная линия. Типичная безопасная частота не выше 2,5 МГц, дополнительно учитывать datasheet выбранного PHY и длину шины. Не путать I²C с MDIO: другой формат, turnaround и правила управления линией. В Clause 22 — 5 бит PHYAD и 5 бит REGAD. Это адреса PHY и его регистра, **не** физические адреса ARM. Операция чтения регистра 2 у учебного PHYAD=1 имеет такой вид (MSB first):

```text
PRE (32 ones) | ST=01 | OP=10 | PHYAD=00001 | REGAD=00010 | TA=Z0 | DATA[15:0]
   master        master             master                   PHY drives 0 + data
```

`Z` означает освобождение линии для turnaround; это не двоичное значение. Вторая позиция TA в нормальном чтении — ноль, выдаваемый PHY. У отсутствующего ответчика линия обычно остаётся подтянутой, часто читается `0xffff`; это эвристика, а не доказательство отсутствия. Для полного кадра 64 периода при 2,5 МГц требуется 25,6 мкс; при 2 МГц — 32 мкс. Это расчёт времени на проводе без задержек ПО. Не рассчитывай timeout только по числу циклов ARM. Для записи OP=01, TA=10, данные выдаёт master; запись PHY в этой работе запрещена. Запись управляющего регистра **контроллера** для запуска операции чтения допустима только на выделенном контроллере и не равна записи регистра PHY.

Clause 45 имеет иную адресацию/операции; не пытайся применять Clause 22 к произвольному C45 устройству, если datasheet не подтверждает совместимость. Не используем доступ к vendor pages, MMD indirect registers, BMCR reset, restart autonegotiation, принудительное изменение скорости, изменение PHY straps. Не сканируем неизвестную шину: читаем только подтверждённый адрес (в случае документированной шины разрешается заранее согласованный перечень адресов и только ID reads, без broadcast и без неизвестных регистров).

| Clause 22 register | Смысл для опыта |
|---|---|
| 0 BMCR | базовая конфигурация; не записывать, читать только если нужно и документировано |
| 1 BMSR | состояние/возможности; bit 2 link, bit 5 autoneg complete; некоторые статусы latch-low, поэтому два последовательных чтения |
| 2 PHYID1 | старшая половина ID, 16 бит |
| 3 PHYID2 | младшая половина ID, включая model bits [9:4] и revision [3:0] |

Link bit первого BMSR может отражать прошлое событие, второе чтение используем как последнюю выборку; реальное состояние может измениться между чтениями. Autoneg complete не означает наличие link, если выборка противоречива; при выключенной автонегсоциации бит не критерий готовности. BMSR bits о возможностях PHY не определяют фактическую согласованную скорость и duplex. Эти параметры брать из документированного resolved-status выбранного PHY или согласованного драйвера (в Linux `ethtool`). Не читать произвольные регистры. Стабильный ID — кандидат: сопоставить маску/значение PHY ID из datasheet/драйвера с маркировкой. Два одинаковых ID сами по себе не доказывают, что обнаружен нужный кристалл.

## 4. RGMII: откуда берутся ошибки на 1 Гбит/с

В RGMII на гигабитной скорости четыре линии передают по четыре бита на обоих фронтах 125 МГц. Пропускная способность направления на MAC/PHY boundary: `4 × 2 × 125e6 = 1e9 bit/s`. Период TXC/RXC — 8 нс, расстояние между фронтами — 4 нс. Это физический темп данных, не UDP throughput. На 100/10 Мбит/с тактовые частоты обычно 25/2,5 МГц, специфика передачи на обоих фронтах отличается от гигабитного режима. PHY RXC и MAC TXC — разные source-synchronous домены. Для классического RGMII нужен относительный сдвиг clock/data порядка 1,5–2 нс (см. конкретные timing requirements PHY и MAC), чтобы выборка не происходила на переходе данных. Не назначай 2 нс вслепую: определить суммарный skew на стороне приемника отдельно для TX и RX, включая PCB, задержку MAC/bridge, PHY и допуски. Повторная вставка той же задержки в двух местах может ухудшить запас. Linux `phy-mode` задаёт требования к вставке задержки PHY с точки зрения интерфейса, а не произвольный способ ускорения:

| Значение phy-mode | Внутренние задержки, которые должен добавить PHY |
|---|---|
| `rgmii` | ни TX, ни RX; задержки обеспечивает трассировка и/или MAC |
| `rgmii-id` | обе |
| `rgmii-rxid` | RX |
| `rgmii-txid` | TX |

Не менять DT или PHY registers для подбора задержки наугад. Сначала сверить datasheet, PCB и драйвер, проверить конкретную реализацию MAC/bridge. Для PHY RGMII напрямую в PL использовать поддерживаемую IP конфигурацию, bank voltage, XDC, generated clocks, input/output delay с min/max и оба фронта согласно интерфейсу. Не использовать `set_false_path` как средство убрать ошибки RGMII timing. Для PS MIO ограничения PL не описывают физический MIO; проверять конфигурацию PS, PHY, схему, внешние измерения. ILA не заменяет осциллограф: может наблюдать логические сигналы PL/EMIO, но не аналоговый запас на MIO или на контактах PHY.

На бумаге: нарисуй период 8 нс, четыре ниббла за два периода, положение двух фронтов и сдвинутого sampling clock. Оцени, что будет при суммарной задержке 0 нс, около 2 нс и около 4 нс в идеализированном случае. Не выдавай эту картинку за измеренные setup/hold; это только геометрия интерфейса. Заполни `fixtures/mdc_cases.csv` самостоятельно пересчитав примеры (эталонные значения приведены для сверки).

## 5. Vivado 2023.2: создать отдельное железо

1. Открыть новый учебный каталог, использовать проверенный part и PS preset именно своей ревизии (из паспорта Z00), а не менять рабочий проект. Проверить DDR, UART, reset и JTAG в опыте 01. На ветке A в Zynq7 Processing System выбрать подтверждённый GEM и MIO, включить MDIO и связанный pinmux согласно схеме; проверить конфликты с UART/SD/другими MIO. GEM1 или GEM0 не выбирать по названию порта RJ45. На ветке B проверить GMII/MII через EMIO, выбранный bridge, I/O и reset. На ветке C включить GP master, FCLK/reset для AXI, добавить AXI 1G/2.5G Ethernet Subsystem в режиме, поддерживаемом устройством, PHY и установленной лицензией; использовать 1G при RGMII. Прочитать PG138 именно для установленной версии IP через Product Guide из Vivado. Проверить наличие control interface, MDIO, RGMII, reset/reference clocks, подключение `mdio_i/o/t` или IP interface с IOBUF, не использовать два IOBUF одновременно. Вручную не менять fixed MIO и не назначать контакты PL без схемы. При неподтверждённом PHY выполнять только архитектурный рисунок C.
2. В Address Editor зафиксировать адреса и диапазоны PL Ethernet при наличии; PS GEM имеет PS register map и не появляется как произвольный AXI peripheral. Сохранить diagram BD, `write_bd_tcl` в отдельную папку, XDC, список `report_ip_status`, результаты Validate Design. Сформировать bitstream только для подтверждённого учебного дизайна, проверив DRC/timing. Ожидать подтверждение clocks/reset и никаких неразрешённых critical warnings. Export Hardware (XSA, с bitstream если необходим PL). Зафиксировать SHA-256 XSA и дату; бинарники не коммитить.
3. Если аппаратный аудит incomplete — не программировать PL и не выполнять PS initialization. Перейти к разделу host tests. Если аппаратная ветка подтверждена, запустить отдельную standalone программу через JTAG (по отработанной процедуре 01). До первого доступа подтвердить PS init, DDR и UART, bitstream для PL. Не запускать одновременно Linux/U-Boot и bare-metal владельцами MAC/MDIO; JTAG загрузка ELF без PS init не гарантирует работающую DDR, clocks и pinmux. Не создавать BOOT.BIN, не изменять FSBL в этой работе.

## 6. Vitis Classic 2023.2 и C: не скопировать драйвер, а понять его

Запусти `vitis --classic` (UG1400 2023.2; требуется полная установка Vitis). Новый workspace, platform из XSA, standalone domain `ps7_cortexa9_0`, Empty Application или шаблон Hello World для проверки UART. Сначала собрать только UART marker и вывести название лаборатории/выбранный controller. Изучить локальные `xparameters.h`, `xemacps_g.c`/`xaxiethernet_g.c`, `xemacps_hw.h`/`xaxiethernet_hw.h`; названия XPAR зависят от экспорта и экземпляра. Для Classic использовать device ID из BSP при LookupConfig, проверить NULL; не смешивать Unified/SDT вызовы с Classic. Записать фактический base, config/clock и источник данных. Проверить linker script и `.map`, ELF (фактический prefix из Vitis):

```sh
arm-none-eabi-readelf -h -l -S app.elf
arm-none-eabi-nm -n app.elf
arm-none-eabi-size app.elf
```

Если имя toolchain иное, взять инструменты из Vitis PATH. `.text` — машинные инструкции, `.rodata` — константы, `.data` — инициализированные переменные, `.bss` — нулевые переменные, stack/heap — согласно linker script. ELF `PT_LOAD` показывает сегменты загрузки; проверять отдельно runtime память. Разместить приложение в реально выделенном DDR после init, не подставлять произвольный адрес. `main()` вызывается после startup (инициализация среды C, stack и т.д.). Перейти к MDIO только когда UART marker повторяем, стек и ELF размещены корректно. Для FSBL такой ELF непригоден без анализа OCM и handoff; пока он отдельный.

### 6.1. Два разных API (подтверждено по тегу xilinx_v2023.2)

| PS GEM (`emacps`) | PL AXI Ethernet (`axiethernet`) |
|---|---|
| `XEmacPs_CfgInitialize` | `XAxiEthernet_CfgInitialize` |
| `XEmacPs_SetMdioDivisor` с enum `XEmacPs_MdcDiv` | `XAxiEthernet_PhySetMdioDivisor` с числовым делителем |
| `LONG XEmacPs_PhyRead(..., u16 *PhyDataPtr)` | `void XAxiEthernet_PhyRead(..., u16 *PhyDataPtr)` |
| чтение возвращает `XST_EMAC_MII_BUSY` или `XST_SUCCESS`; после запуска ожидает MDIOIDLE без ограничения времени | реализация использует `Xil_poll_timeout` и `Xil_AssertVoidAlways()` при ошибке; `void` не передаёт вызывающему статус, поведение зависит от assert-конфигурации |

Не считать `XST_SUCCESS` подтверждением ответа внешнего PHY. Контроллер мог завершить операцию на пустой шине; `0xffff` — часто признак этого. Нельзя оборачивать потенциально блокирующий `XEmacPs_PhyRead` внешним `if (elapsed > timeout)` после возврата и считать это защитой от зависания. Не считать, что `XAxiEthernet_PhyRead` гарантированно возвращает результат/ошибку во всех сборках. На первом этапе изучи функции по исходникам, для обязательного теста отказа **самостоятельно реализуй ограниченный транспорт чтения** согласно нижеописанному контракту. Отдельно изучи timeout и reset внутри `CfgInitialize`; если AXI slave не отвечает, MMIO load/store сам может зависнуть/вызвать fault, software timeout вокруг polling не спасает. Для таких отказов нужна корректная аппаратная инфраструктура таймаута или управляемый внешний recovery/JTAG; на плате не провоцировать отсутствие clock/reset или доступ к несуществующим адресам.

### 6.2. Как выбрать MDC

PS GEM имеет перечисление делителей 8, 16, 32, 48, 64, 96, 128, 224 (`MDC_DIV_*`), делит **pclk**, а не 125 МГц RGMII. Для учебного pclk=100 МГц /48 даёт ≈2,083 МГц, /64 ≈1,5625 МГц. В PL AXI Ethernet драйвер описывает `f_MDC = f_HOSTCLK / (2*(1+D))`, где D — 6-битное поле 0…63; для 100 МГц D=24 даёт 2 МГц, D=19 даёт 2,5 МГц. Проверить actual host clock именно блока, допустимый предел конкретного PHY и измерить MDC при наличии анализатора. Если ни один делитель не удовлетворяет пределу, не продолжать; сначала исправить конфигурацию. Не подставлять 100 МГц автоматически.

### 6.3. MMIO: путь от CPU к MDIO

В local standalone BSP использовать `Xil_In32`/`Xil_Out32` или типизированные регистровые макросы драйвера. Base адрес контроллера — не указатель на PHY, смещение относится к 32-битному MMIO-регистру. Для `UINTPTR base` арифметика `base+offset` идёт в байтах; `uint32_t *p + offset` масштабируется на четыре. `volatile` нужен при непосредственных обращениях к MMIO, но не гарантирует физическую адресацию, ordering или межъядерную синхронизацию. Проверить memory attributes/MMU из 01 и 04, доступ только к подтверждённому device region; не обращаться к произвольному `/dev/mem` из Linux. Использовать соответствующие барьеры и API платформы. Не изменять reserved, W1C или командные биты неограниченным RMW; маски и тип доступа сверять по TRM. Единственный owner MDIO, никакой конкурентной записи IRQ/вторым ядром.

PS GEM (сверено `xemacps_hw.h`, `xemacps_control.c`): изучить `XEMACPS_NWCTRL_MDEN_MASK` (разрешение порта), `XEMACPS_NWCFG_MDCCLKDIV_MASK`, `XEMACPS_NWSR_OFFSET` / `XEMACPS_NWSR_MDIOIDLE_MASK`, `XEMACPS_PHYMNTNC_OFFSET` (команда/данные). Найти маски и shifts PHYAD/REGAD, OP из `XEmacPs_PhyRead`. NWCTRL содержит также управляющие/командные поля, не повторять старые команды. Подготовить management port и clocks с проверенным способом из BSP/TRM, не запускать RX/TX DMA. В PL изучить `XAE_MDIO_MC_OFFSET` (0x500), `XAE_MDIO_MCR_OFFSET` (0x504), `XAE_MDIO_MRD_OFFSET` (0x50c); `XAE_MDIO_MC_MDIOEN_MASK`, `XAE_MDIO_MCR_READY_MASK`, `XAE_MDIO_MCR_INITIATE_MASK`, `XAE_MDIO_MCR_OP_READ_MASK`, маски/сдвиги `PHYAD`/`REGAD`. Эти offsets из версии 2023.2; проверить локальный BSP. Не смешивать карты регистров.

Самостоятельно предложить интерфейс функции `mdio_read(ctx, phyad, regad, uint16_t *value, deadline)` с отдельным результатом OK/BUSY/TIMEOUT/INVALID/IO_UNCERTAIN. Это учебный API, не функция AMD. Нужен контракт:

- До MMIO проверить `ctx`, `value`, 5-битные диапазоны, разрешённый адрес и список регистров. Отделить результат (16 бит) от статуса. Никаких записей в PHY. Запретить дальнейший доступ при неисправном owner/clock/base.
- Изучить исходник команды чтения; ограничить ожидание idle/ready ДО команды, записать команду READ, ограничить ожидание завершения ПОСЛЕ неё. Не выдавать содержимое старого data register за новый ответ. Не использовать повторный read автоматически после timeout: операция может оставаться активной. Не читать результат при ошибке. Проверить семантику idle/ready по TRM и локальному драйверу; не вводить ожидание наблюдаемого BUSY-перехода, если устройство не гарантирует его видимость ПО.
- Счётчик монотонного времени (например, XTime_GetTime в проверенном BSP) с подтверждённой частотой, или ограничение polling по числу операций как дополнительный fallback. Выбрать общий deadline (например, 10 мс для нормального MDC не медленнее 1 МГц; это учебный лимит, не спецификация PHY), объяснить его относительно 64 периодов и overhead. Учитывать wrap-around unsigned ticks; не вычислять время через signed переполнение. Ошибка и таймаут возвращаются без бесконечного retry. Не пытаться устранить fault контроллера чтением неизвестных адресов.
- Один владелец, журнал `stage/phy/reg/status/elapsed/raw`. `raw` только при успешном чтении. При timeout/неуверенности прекратить аппаратный опыт и восстановить учебный стенд контролируемо. Не сбрасывать общую PHY-шину, не менять текущий link без разрешения.

Сначала реализовать fake transport в host tests: состояния `IDLE -> STARTED -> READY`, отдельно `busy forever` и `completion never`. Можно использовать mock register functions с подсчётом обращений. В `fixtures/transport_cases.csv` задан минимальный набор сценариев; для T10 OK допустим только как подтверждение завершения контроллером, а не наличия PHY. Если транспорт различает ответ PHY, возвращай IO_UNCERTAIN при его отсутствии. Придумать тест на NULL, адрес 32, запрещённый регистр, stuck ready и старое значение данных, а также на переполнение timer tick. Ожидается ноль обращений при invalid arguments и ноль data reads при timeout. Не требуется писать собственный MDIO RTL сейчас. При желании отдельный RTL monitor для PL может проверять поля Clause 22 и turnaround без управления физической линией; не подключать его к MIO.

## 7. Host-часть: самостоятельно реализовать анализ выборок

В `src/phy_decode.h` дан контракт, `src/phy_decode.c` — компилируемая заготовка с `PHY_TODO`, `tests/test_phy_decode.c` — тесты. Это изолированный pure C слой: не знает Vivado, MMIO, PHY адресов и не управляет платой. Реализуй `phy_decode()` сам; тесты не менять ради прохождения.

Сначала прочитай ID1/ID2 два раза и BMSR два раза (транспорт при первой ошибке остановить; недополученные выборки обозначить как `PHY_IO_UNCERTAIN`, не как OK). Анализатор должен отличать транспортную ошибку, нестабильный ID, полностью нулевую/единичную пару, стабильный кандидат, link и autoneg complete по второму BMSR. Точные значения и priority описаны в заголовке. Идентификаторы тестов вымышленные, не указывают на реально установленный PHY. Поскольку данные от PHY в битовых полях, сначала расширь ID1 до `uint32_t`, прежде чем сдвигать его на 16 (на обычном ARM C `uint16_t` продвигается к signed `int`, такой сдвиг может переполнить `int`). Для model/revision применять беззнаковые маски. Не смешивай raw ID с MAC-адресом. `phy_report_t` возвращается через указатель; при ошибке все поля должны быть нулевые, не сохранять устаревшие флаги. При NULL выходного указателя писать некуда. Два вызова с разным результатом не должны влиять друг на друга.

Из каталога этой лаборатории на Linux или в shell с GCC:

```sh
mkdir -p build
cc -std=c11 -O2 -Wall -Wextra -Wpedantic -Werror -Isrc \
   src/phy_decode.c tests/test_phy_decode.c -o build/test_phy_decode
./build/test_phy_decode
```

В исходном состоянии ожидаются ошибки тестов (TODO). После реализации ожидается код возврата 0 и `PASS: all ... cases` (число из теста). Дополнительно прогони `-O0` и `-fsanitize=undefined,address` при поддержке host compiler. В Windows использовать WSL или проверенный GCC; исполняемые файлы в Git не добавлять. Сверить `.gitignore` и `git status`, хранить build вне репозитория, если build не исключён. Самостоятельный host mock transport сделать отдельным тестом. Переносимый pure C модуль можно добавить в Vitis app после host PASS. При переносе использовать UART print без float, выводить поля в hex и фиксировать результат именно нового чтения. На этом этапе printf/stdout может влиять на измерение времени; время MDIO отдельно от логирования.

## 8. Аппаратные контрольные точки и сценарии

| Этап | Действие | Признак готовности |
|---|---|---|
| H0 | Паспорт, topology, pinmux/clock/reset/power, PHY datasheet | все необходимые параметры подтверждены, иначе STOP |
| H1 | Учебный standalone ELF, UART, собственный controller | marker, XSA hash, ELF map и base совпадают, Linux не владеет шиной |
| H2 | Прочитать ID1/ID2 два раза по подтверждённому PHYAD без кабеля (если datasheet допускает) | стабильные raw values, совпадение ID с datasheet/driver; не ожидать фиксированное число заранее |
| H3 | Подключить кабель к изолированному исправному peer, прочитать BMSR дважды, фиксировать время | переход link с 0 на 1, если PHY и peer автоматически согласуются; если нет — диагностировать, не менять BMCR |
| H4 | Отсоединить Ethernet-кабель и повторить BMSR дважды; затем подключить | ожидается потеря и восстановление link; точный срок по datasheet/измерению; не отключать питание PHY |
| H5 | Повторить согласованный тест ID 20 раз и сохранить UART log (учебный лимит опыта) | нет неожиданных ошибок/смены ID; raw и status согласованы; наблюдения занесены в журнал |

Не требуется подключать IP-адрес, ping или передавать кадры. Link up не подтверждает работоспособность MAC RX/TX, правильность RGMII timing или DMA. LED не подтверждает даже PHY ID. При отсутствии линка не считать лабораторию проваленной, если причина локализована и отчёт честно указывает blocked. Для аппаратных отказов вместо опасных манипуляций использовать mock. С осциллографом/логическим анализатором при доступных безопасных test points и допустимых уровнях измерить MDC, decode PHYAD/REGAD/TA; для MIO не пытаться подключить ILA напрямую. Без прибора результат маркировать как UART/регистровый, не как осциллограмму. `fixtures/measurements_template.csv` содержит пустые строки для реальных результатов; ничего не заполнять придуманным.

### Дополнительная проверка под Linux (не обязательна для bare-metal)

На отдельном учебном Linux образе, с драйвером-владельцем MAC, без изменений устройства можно посмотреть:

```sh
ip -br link
ls -l /sys/bus/mdio_bus/devices/ 2>/dev/null
# IFACE заменить подтверждённым именем интерфейса, не eth0 по умолчанию
ethtool "$IFACE"
readlink -f "/sys/class/net/$IFACE/device/driver"
readlink -f "/sys/class/net/$IFACE/phydev"
```

Команды чтения, наличие sysfs/ethtool зависит от ядра и rootfs. Перед использованием задать `IFACE` в shell для своего учебного интерфейса. На PS GEM в Linux часто используется `macb` driver; PL MAC обычно требует другой драйвер/DT и DMA topology. Не считать это доказанным для конкретной сборки до `readlink`/`dmesg`/live DT. Отсутствие phydev может иметь несколько причин (fixed-link, driver, phylink topology и др.). Проследи в DTS `phy-handle` до PHY node, `reg` — адрес PHY на MDIO, `phy-mode` — интерфейс. Не путай `reg` PHY с MMIO MAC. Проверить binding для фактической версии ядра PetaLinux, не копировать DT с RK3568. Не запускать parallel direct MMIO/MDIO из userspace и не изменять драйвер, интерфейс, autoneg или phy-mode на рабочем образе.

## 9. Диагностика

| Симптом | Следующая проверка |
|---|---|
| UART нет ещё до MDIO | PS init, ELF entry/сегменты, UART pinmux, clock, JTAG; не трогать PHY |
| завис MMIO | адрес, декодирование, clock/reset AXI slave; остановить опыт; deadline software не решает зависший bus |
| GEM/AXI Ethernet не idle/ready | подтвердить clock/reset/IP version, owner, MDIO enable, состояние контроллера; не делать бесконечный retry |
| raw 0xffff/0x0000 при успешной операции | проверить TA, pull-up, питание/reset, MDC, pinmux/tri-state, PHYAD; не объявлять модель по такому ID |
| ID меняется | повторить наблюдение на корректной шине, проверить сигнал/частоту/одновременных master; не принимать случайный ID |
| ID есть, link отсутствует | peer/cable/magnetics, ref clock, PHY status и straps, ожидание autoneg по datasheet; без записи в PHY |
| link есть, будущие пакеты с FCS error, на 100M лучше | подозревать RGMII timing, подтвердить actual delay и clock/data constraints; возможны и другие причины |
| Link up, но будущий ping не работает | MAC config/speed/duplex, RX/TX, DMA/cache, ARP/IP; отдельно от PHY |

## 10. Три уровня подсказок (читать по необходимости)

1. **Концептуальная.** Отдели transport от анализа данных. PHY ID — два 16-битных регистра; ошибка чтения не равна значению 0xffff. Разбери на бумаге поля кадра Clause 22 и отдельно 32-битного регистра контроллера. Сначала известный PHY, не полный scan. BMSR второго чтения — последняя выборка.
2. **Архитектурная.** Используй один struct с six samples и status каждого, report отдельно. Сопоставь команды read с двумя ожиданиями ready; один общий deadline. В чистом C проверь сначала argument/error, затем stability/sentinel, потом битовые поля. Для PL не делай casting PS GEM instance в XAxiEthernet.
3. **Уровень исходника.** Открой тело `XEmacPs_PhyRead` и `XAxiEthernet_PhyRead` в 2023.2, выдели idle check, write command, completion check, data read. Сопоставь каждому шагу проверку и тест, но не копируй бесконечное ожидание или assert вместо error code. Маска link — бит 2, autoneg — бит 5, model — [9:4], revision — [3:0]. Если завис один MMIO access, прекрати опыт и диагностируй аппаратный тракт.

## 11. Приёмка и вопросы для защиты

- [ ] Схема своей платы с подписанными MIO/EMIO/PL, PHYAD, clocks/reset и ссылками на первоисточники; неизвестные параметры помечены.
- [ ] Объяснены A/B/C, DMA GEM vs AXI DMA, почему MDIO работает отдельно от потока кадров. Нарисован Clause 22 read и рассчитано MDC для действительного host clock.
- [ ] Свой pure C parser прошёл все host cases, включая status errors и повторное чтение. Отдельный mock transport проверил timeout до/после запуска, валидацию и wrap-around; приложить лог.
- [ ] При подтверждённом PHY — H0–H5, UART, реальные ID и link readings, ELF map, версия BSP/XSA; при отсутствии платы/схемы — аппаратная часть blocked, никакого мнимого PASS.
- [ ] Не изменены рабочий AD9361, FSBL, EEPROM, загрузочные носители. Исходники и тесты коммитятся самостоятельно; артефакты build не коммитятся.

Вопросы: почему PS GEM через EMIO остаётся GEM? Что такое MAC address, PHYAD и REGAD, почему они различны? Почему MDIO read требует MMIO write? Кто управляет MDIO во время turnaround? Почему 0xffff не равнозначен TIMEOUT? Что доказывает XST_SUCCESS? Почему нельзя слепо считать PHY ID валидным? Чем отличается `XEmacPs_MdcDiv` от `XAxiEthernet_PhySetMdioDivisor`? Почему `uint16_t << 16` может быть ошибкой? Что произойдёт при двойной RGMII задержке? Почему BMSR читается дважды? Где взять согласованную скорость и duplex? Почему link up не доказывает передачу кадра? Почему `.text` standalone app нельзя просто разместить в OCM FSBL? Как доказать, что драйвер Linux и аппаратный блок соответствуют друг другу?

Следующий модуль: отдельное bare-metal приложение с PS GEM/lwIP RAW, ARP, UDP echo в изолированной сети; затем (при подтверждённом PL PHY) PL MAC + AXI DMA SG + DDR с согласованием control/status AXIS. Ethernet в FSBL и TFTP — после анализа памяти и проверки отдельного приложения. Не выполнять код, полученный по TFTP.

## Источники и пределы проверки

- [AMD UG585, GEM](https://docs.amd.com/r/en-US/ug585-zynq-7000-SoC-TRM/Gigabit-Ethernet-Controller-GEM), [MDIO](https://docs.amd.com/r/en-US/ug585-zynq-7000-SoC-TRM/MDIO-Interface), [MIO](https://docs.amd.com/r/en-US/ug585-zynq-7000-SoC-TRM/Gigabit-Ethernet-Controller-using-MIO), [EMIO](https://docs.amd.com/r/en-US/ug585-zynq-7000-SoC-TRM/Gigabit-Ethernet-Controller-using-EMIO). Веб-редакция 1.15 (2026-02-06) использована для архитектуры; не считать редакцией пакета 2023.2.
- [AMD PG138 v7.2, Introduction](https://docs.amd.com/r/7.2-English/pg138-axi-ethernet/Introduction), [порты](https://docs.amd.com/r/7.2-English/pg138-axi-ethernet/Port-Descriptions), [MII Management](https://docs.amd.com/r/7.2-English/pg138-axi-ethernet/Using-the-MII-Management-to-Access-Internal-or-External-PHY-Registers). Веб-версия от 2024-06-05; точная редакция PG138 для IP, установленного в Vivado 2023.2, не получена. Сверить локальный Product Guide перед BD/XDC. Конкретные BSP имена и offsets проверены отдельно по 2023.2 ниже; не переносить опции поздних IP.
- [AMD UG1400 2023.2: запуск Classic](https://docs.amd.com/r/2023.2-English/ug1400-vitis-embedded/Migrating-from-the-Classic-Vitis-IDE-to-Vitis-Unified-IDE).
- AMD embeddedsw, `xilinx_v2023.2`: [xemacps.h](https://github.com/Xilinx/embeddedsw/blob/xilinx_v2023.2/XilinxProcessorIPLib/drivers/emacps/src/xemacps.h), [xemacps_control.c](https://github.com/Xilinx/embeddedsw/blob/xilinx_v2023.2/XilinxProcessorIPLib/drivers/emacps/src/xemacps_control.c), [xemacps_hw.h](https://github.com/Xilinx/embeddedsw/blob/xilinx_v2023.2/XilinxProcessorIPLib/drivers/emacps/src/xemacps_hw.h), [xaxiethernet.h](https://github.com/Xilinx/embeddedsw/blob/xilinx_v2023.2/XilinxProcessorIPLib/drivers/axiethernet/src/xaxiethernet.h), [xaxiethernet.c](https://github.com/Xilinx/embeddedsw/blob/xilinx_v2023.2/XilinxProcessorIPLib/drivers/axiethernet/src/xaxiethernet.c), [xaxiethernet_hw.h](https://github.com/Xilinx/embeddedsw/blob/xilinx_v2023.2/XilinxProcessorIPLib/drivers/axiethernet/src/xaxiethernet_hw.h). В исходниках обоих драйверов изучены сигнатуры и тело PHY read, делитель и соответствующие определения.
- [Linux PHY Abstraction Layer](https://docs.kernel.org/networking/phy.html), включая RGMII delay mismatch; сверить binding и фактическую версию своего kernel.
- IEEE 802.3 Clause 22 — MDIO/MII management; поля приведены как учебное описание, не копия спецификации. Datasheet реального PHY и схема конкретной платы обязательны для hardware acceptance; не установлены на дату подготовки.

Проверены источники, теоретические расчёты и host-тестовый каркас. Собственного решения в архиве нет; запуск Vivado/Vitis, реальная MDIO-транзакция, link и электрические измерения не выполнены. Не отмечать работу как освоенную до свидетельств пользователя.
