# 09. Ethernet в PL и обмен кадрами через DMA

[Все работы Zynq](../README.md) · [Карта платы](../../../theory/soc-linux/HARDWARE.md) · [Тестовые данные](fixtures/)

**Перед началом** · [Перенос байтов в потоке](../../../theory/02-axis.md) · [Устройство DMA](../../../theory/soc-linux/chapters/33.md) · [Временные ограничения](../../../theory/05-timing.md)

В [работе 08](../08-ps-gem-lwip-raw/README.md) пакеты принимал контроллер процессорной части. Здесь контроллер находится в логике, а кадр попадает в DDR через DMA.

## Первый опыт без платы

Возьмите первый кадр из [frames.csv](fixtures/frames.csv) и найдите его строки в [axis_beats.csv](fixtures/axis_beats.csv) по `seq`. Сопоставьте первые четыре байта с первым словом шины. У последнего слова проверьте маску и границу кадра.

Начните с одного кадра без IP и UDP. После сверки содержимого проверьте кольцо дескрипторов. Перенос UDP-сервиса и измерения под нагрузкой идут последними.

### Проверка перед настройкой MAC

1. Сравните строки `seq = 1` и `seq = 2`. На потоковом входе один принятый такт несёт до четырёх байтов. В столбце `tdata_hex` первый байт находится справа. Сетевые поля внутри восстановленного кадра читаются в сетевом порядке байтов.
2. Сложите число единиц `TKEEP` по принятым словам и сравните с `bytes_no_fcs`. Столбец `last_keep_decimal` записан в десятичной системе, `tkeep_hex` — в шестнадцатеричной. Разница форматов не должна создавать ложный отказ.
3. Для второго кадра в копии таблицы сделайте последнюю маску полной. Ожидается ошибка длины, хотя начало кадра и число передач не изменились. Верните маску и удалите `TLAST`. Теперь должны совпасть байты, но пропасть граница кадра.

Такой разбор можно закончить без лицензии на MAC. Не добавляйте FCS и преамбулу к файлу полезных байтов из этой таблицы.

**Для работы на плате** · RK-ZYNQ7100-F V1.0 с XC7Z100, Vivado и Vitis 2023.2. Проверьте [паспорт своего стенда](../Z00-board.md). Результат с ПК и наблюдение на плате отмечайте отдельно.

## Какие байты прошли через шину?

**Модель на ПК · L09.** В [practice.py](../practice.py) реализуйте только функцию `frame_bytes(beats)`.

Вход — список уже принятых слов `(TDATA, TKEEP, TLAST)` в виде целых чисел. Верните `bytes` в порядке передачи, начиная с младшей линии. До конца маска равна 15, в конце допустимы 1, 3, 7, 15. Ровно один TLAST на последнем слове. При пустом списке или нарушении этих условий верните `None`. Поля Ethernet пока не проверяйте.

Поменяйте данные в неиспользуемой линии и сравните результат. Маски 0011 и 0101 имеют одинаковое число единиц, но в этой задаче допустима только первая. [Маска байтов](../../../theory/02-axis.md)

Из корня сборника запустите `python check.py L09`. До реализации ожидается `NotImplementedError`. Успех подтверждает расчёт модели. Следующие этапы проверяйте отдельно.

### Как сверить сигнал со стенда

Сохраните непрерывный фрагмент для одного кадра без FCS по [формату работы 04](../04-simple-dma/README.md). Для кадра №2 выполните `python projects/zynq-practice/check_trace.py my_frame.csv --frame 2`. Для других входов замените номер на 1…6. Столбец `seq` исходной таблицы здесь не нужен. Номер выбирает образец, а все байты берутся из вашей трассы.

## 1. Предварительные знания и условия допуска

Прочитать [03 IRQ](../03-axi-interrupts/README.md), [04 Simple DMA](../04-simple-dma/README.md), [05 SG](../05-scatter-gather/README.md), [06 CDC](../06-async-fifo-cdc/README.md), [07 PHY](../07-ethernet-phy-mdio/README.md), [08 lwIP](../08-ps-gem-lwip-raw/README.md), главы [9](../../../theory/soc-linux/chapters/09.md), [34](../../../theory/soc-linux/chapters/34.md), [35](../../../theory/soc-linux/chapters/35.md), [46](../../../theory/soc-linux/chapters/46.md). Повторить `uint8_t`, `size_t`, `uintptr_t`, массивы, сложение адресов, порядок байтов, функции со статусом возврата, принадлежность буфера и различие между callback и IRQ.

На RK-ZYNQ7100-F V1.0 для этого проекта нужен **RJ2, PHY U19 RTL8211F-CG**. В [работе 07](../07-ethernet-phy-mdio/README.md) разделены обе шины MDIO. На листах 3 и 13 схемы проследите `PHY2_RXCK` до AF20, `PHY2_TXCK` до Y22, `PHY2_MDC` до AG19 и `PHY2_MDIO` до AH19. Это четыре контрольные точки банка 11. Полный список данных и управления сверьте по схеме и XDC, включая направление и напряжение каждой группы.

До синтеза с внешними портами заполните [паспорт подключения](fixtures/board_gate.csv). Уточните питание, сброс, начальные уровни конфигурационных выводов, частоты и источник задержек RGMII. Пример [RGMII из комплекта](../../rk7100/B14.md) поможет проследить физический тракт. Он не заменяет проект с AXI Ethernet и DMA. Встроенный GEM0 на RJ1 использует собственный DMA. Перенос его сигналов через EMIO сам по себе не создаёт MAC в PL.

**Вариант H (hardware):** подтверждённый PL PHY и изолированный кабель/коммутатор + отдельный ПК, без маршрута в рабочую сеть. Не использовать рабочий bitstream, XSA, QSPI/eMMC и SD рабочего проекта. JTAG + учебная платформа; если нужна SD, запасная карта по модулю 01. Не подключать одновременно два активных драйвера к одному PHY. Не запускать необоснованно IP с неподтверждённым IOSTANDARD.

**Вариант S (simulation):** даже без PHY выполнить проверку MAC в генерируемом example design с моделью PHY, если лицензия/IP доступны; отдельно проверить четырёхканальный интерфейс DMA с моделью партнёра на AXIS и BFM памяти/PS. Если в установленной версии невозможно моделировать vendor IP, выполнить только contract-level модель и явно записать ограничение. Не называть проверку surrogate физическим линком или полноценной проверкой MAC. Не соединять TXC прямо с RXS: это разные форматы. Модель должна принимать TXD/TXC отдельно и генерировать RXS/RXD с согласованным форматом на основе локального PG138, а не копировать управляющие слова. В Vivado-generated example design сохранить оригинальный тест и сначала получить его штатный результат.

## 2. Архитектура и четыре независимых потока

```text
                  Cortex-A9 / DDR в PS
         GP0 (MMIO)             HP0 (данные + SG)
             |                           ^  |
      AXI Interconnect            AXI Interconnect
         |         |                  ^   ^   ^
      S_AXI     S_AXI_LITE       M_AXI_MM2S M_AXI_S2MM M_AXI_SG
      PL MAC       AXI DMA SG (один TX ring и один RX ring)
         |             |
 s_axis_txd <--- M_AXIS_MM2S       (байты кадра TX)
 s_axis_txc <--- M_AXIS_MM2S_CNTRL  (метаданные TX)
 m_axis_rxd ---> S_AXIS_S2MM       (байты кадра RX)
 m_axis_rxs ---> S_AXIS_S2MM_STS   (метаданные RX)
         |
       RGMII / MDIO <--> подтверждённый PHY <--> кабель

 mm2s_introut, s2mm_introut, MAC interrupt (при наличии) -> xlconcat -> IRQ_F2P -> GIC
```

GP0 — управляющие транзакции CPU, HP0 — мастер DMA читает/пишет DDR, а SG читает и обновляет дескрипторы. Один HP может обслужить три мастера через interconnect; выделение отдельных HP — дополнительный эксперимент, а не требование. PS AXI3, преобразование протокола и ширины выполняет подходящий interconnect. DMA в PL не является GEM DMA. Между MAC и DMA четыре самостоятельных AXI4-Stream рукопожатия. TXD/RXD несут данные, TXC/RXS — ассоциированные метаданные. Совпадение числа и порядка кадров важнее совпадения тактов. Для SG включи control/status stream в DMA и сверь их наличие на конкретном BD. Для первого опыта отключи checksum offload и VLAN/AVB/jumbo; не выбрасывай каналы только потому, что checksum offload отключён, пока не проверишь требования выбранного режима MAC и BSP.

**TXC:** нормальная передача по PG138 v7.2 использует шесть 32-битных слов, первый tag 0xA, затем APP0…APP4. В выбранном обычном режиме без offload поля запроса checksum равны нулю; не задавать произвольный APP0. AXI DMA формирует tag из контракта, приложение не добавляет его в данные кадра. Для двух TX BD одного кадра управляющие данные относятся к первому SOF BD. У RX статусный поток с tag 0x5, метаданные поступают в APP-поля конечного RXEOF BD; необходимо дождаться всего статуса, иначе завершение пакета может не появиться. Формат статуса и маска длины зависят от конфигурации, не подставлять произвольное число полей. `lwip213` 2023.2 читает RX length из `USR4 & 0x3fff`; пример standalone AXI Ethernet читает `USR4 & 0xffff`. Это повод сверить layout с PG138/PG021 и своим IP, а не копировать маску из соседнего драйвера. Сначала использовать `XAxiDma_BdGetActualLength(..., Ring->MaxTransferLen)` и сумму по RX BD; только для документированной конфигурации сравнить с длиной из APP. Если включён Use RxLength In Status Stream, дополнительно выполнить требование порядка статуса перед данными; на первом опыте оставь отключённым, если это разрешено сгенерированной совместимой конфигурацией. Если Designer Assistance выбрал иначе, не меняй режим наугад: документируй его и тестируй именно его.

## 3. Формат данных: два разных слоя длины

### Первый кадр по байтам

На изолированном стенде используются локальные адреса платы `02:00:00:00:00:01` и компьютера `02:00:00:00:00:02`. Убедитесь, что в этом сегменте они свободны. Для отправки с платы на компьютер используйте следующий формат.

| Смещение, байты | Длина | Содержимое |
|---|---:|---|
| 0–5 | 6 | MAC получателя |
| 6–11 | 6 | MAC отправителя |
| 12–13 | 2 | Учебный EtherType `0x88B5` |
| 14–17 | 4 | Номер кадра `sequence` |
| 18–19 | 2 | Общая длина без FCS |
| С 20 | Остаток | `(sequence + i) mod 256`, где i начинается с нуля |

Числовые поля заголовка начинаются со старшего байта. На 32-битном AXI4-Stream первый байт этого потока лежит в `TDATA[7:0]`. Маска `TKEEP` показывает действительные байты. Сверяйте кадр по байтам в порядке передачи. Для обратного направления поменяйте MAC местами и проверьте весь кадр. Обрабатывайте только сообщения учебного формата.

Для первого опыта включите `XAE_FCS_INSERT_OPTION` и `XAE_FCS_STRIP_OPTION` и прочитайте настройки обратно. Длины в таблицах относятся к кадрам от 60 до 1514 байтов без VLAN и FCS. В максимальном кадре 1500 байтов после Ethernet-заголовка, из них шесть занимает учебный заголовок. Преамбулу, SFD, межкадровую паузу и автоматически формируемую FCS в буфер не помещайте. Дополнение коротких кадров, VLAN и передачу FCS через интерфейс проверьте отдельными опытами.

Пакет 61 байт — 16 принятых beat, у последнего `TKEEP=1`, `TLAST=1`. Для 62/63 — 3/7, для 64 — F. `WLAST/RLAST` на AXI MM относятся к burst, а `TLAST` к Ethernet frame. Не инкрементировать указатель при `TVALID=1,TREADY=0`. Приём на каждом из четырёх каналов считать отдельно, после TLAST закрывать соответствующий packet; держать payload и sideband стабильными на stall. Сверить с `fixtures/frames.csv`, `axis_beats.csv` и `txc_words.csv` (синтетический ожидаемый TXC для no offload; не RX status).

## 4. Vivado 2023.2: настройка учебного BD

1. Новый проект на точный part из модуля 00/01. Сохранить PS-конфигурацию DDR/FIXED_IO и UART только из проверенной учебной платформы/паспорта. Включить GP0, HP0, IRQ_F2P. Включить FCLK и согласованные reset через Processor System Reset. Для простоты использовать один AXI fabric clock (проектная цель 100 МГц), не выводить её на RGMII вместо предписанных часов MAC. Для PHY нужны clocks/reset/IDELAY по PG138 и сгенерированному example design; IOSTANDARD, delay и clock pins только по схеме и даташиту. Проверить license status IP и его VLNV в IP Catalog 2023.2. Если не подходит выбранный part или лицензия, вариант S и запись BLOCKED-H.
2. Добавить AXI 1G/2.5G Ethernet Subsystem (1G, processor mode; имя/VLNV проверить локально), AXI DMA с SG, MM2S + S2MM, normal non-cyclic, не Micro DMA, control/status streams, длина достаточна для 2048 байт, адреса 32 bit. Stream width 32 bit на MAC, настройки memory ширины согласовать с interconnect/HP; DRE выключить в базовом опыте, выравнивание всех адресов 64 байта; проверить ограничения длины/адресов IP. Выбрать buffer sizes MAC и DMA ring по своему ресурсному отчёту. Не использовать режим 2.5G, если он не поддержан схемой и IP.
3. Соединить GP0 с AXI-Lite портами; три memory master DMA через interconnect с HP0. Соединить четыре потока как в схеме (проверить actual names и widths в interface properties). Не позволять автоматической разводке clocks скрывать отдельный домен; если часы AXIS несовместимы, поставить подходящий clock converter или FIFO для каждого требуемого интерфейса, обеспечить согласованный reset/flush и проверить последовательность metadata/data. Выводы PHY только после прохождения gate. Добавить `xlconcat`, IRQ от DMA и при необходимости MAC, проверить polarity/level. RX/TX DMA IRQ различать по ID. Не использовать числа IRQ из старого XSA; сверить xparameters.h.
4. Назначить адреса в Address Editor; сохранить таблицу MMIO и memory segments для каждого мастера. Для DMA, MAC, BD pool, RX/TX buffers и стека адресные окна не должны пересекаться. `validate_bd_design`, generate output products, HDL wrapper, synth/implement. Сохранить `report_timing_summary`, `report_cdc`, `report_drc`, `report_utilization`, `report_clocks`. Проверить unconstrained clocks/paths, отрицательные slack, ограничения RGMII и CDC. Не использовать ложные пути, чтобы скрыть ошибки. В ILA наблюдать четыре AXIS, DMA memory AW/W/B и AR/R при наличии ресурсов; для независимых доменов отдельные ILA с соответствующими sample clocks. Экспортировать XSA с bitstream только после проверок. Для варианта S сохранить wave и результаты model/official example отдельно.

## 5. Vitis Classic, память и C

Создать отдельный workspace и Platform Project из своего XSA; standalone domain ps7_cortexa9_0. Для первого приложения Empty Application или отдельный диагностический шаблон, без lwIP; включить axidma/axiethernet/scugic, UART STDOUT; убедиться, что xparameters.h содержит свой DMA, MAC, IRQ. Сравнить с `xaxiethernet_example_intr_sgdma.c` (не копировать готовый код, изучить порядок). Пример проверяет также PHY loopback — не использовать запись PHY-регистров оттуда на неизвестном чипе. Точные действия PHY из 07 и datasheet. Сохранить linker script и map, проверить `arm-none-eabi-readelf -lW app.elf`, `arm-none-eabi-nm -n app.elf`, `arm-none-eabi-size -A app.elf` (выбрать реальные команды toolchain). Для JTAG использовать штатную PS initialization по XSA, скачать bitstream и ELF, убедиться в UART. Не загружать ELF на адрес, которым уже владеет DMA.

Предлагаемая начальная область: 16 RX BD + 16 TX BD, каждый не менее 64 B alignment/separation (фактический размер вычислить `XAxiDma_BdRingMemCalc`); 16 RX + 16 TX отдельных слотов 2048 байт, каждый 64 B alignment. При шаге BD 64 B — 2048 B descriptors и 65536 B payload slots, итого 67584 B без дополнительных guard/stack. Это размеры, не адреса. Резервировать в linker script секции `.dma_bd` и `.dma_buf` с проверенным DDR MEMORY region, `ALIGN(64)`, `NOLOAD` если не нужны начальные данные; инициализировать явно до передачи владения. Не оставлять адреса, взятые из vendor example: сначала проверить ELF LOAD segments, heap, stack, диапазон DDR, все интервалы и границы. Не загружать произвольные адреса в DMA. `uintptr_t` хранит числовое представление указателя; адрес для DMA выводится из реального VA→PA и декодирования HP, даже если в данном BSP flat identity mapping. Физический и виртуальный адреса в `BdRingCreate` различать. `volatile` нужен в определённых MMIO/ISR ситуациях, но не обеспечивает cache coherence. Адрес MMIO через BSP accessor, память данных через C pointer.

**Порядок владения:** RX CPU инициализирует guard, готовит отдельный slot, clean/flush перед DMA для устранения dirty lines, передаёт BD; CPU не трогает slot в HW. После completion и проверки status invalidate выровненный диапазон slot перед чтением; не flush грязную старую RX копию после записи DMA. TX CPU формирует frame, flush range, submit; не изменяет данные до возврата TX BD. Для RX и TX выделить отдельные cache lines и guard/metadata; исключить соседние CPU поля из диапазона обслуживания. За обслуживание BD отвечает драйвер в 2023.2 (`XAXIDMA_CACHE_FLUSH/INVALIDATE`, сверить сборку и macro paths); это не обслуживает payload. Барьеры публикации BD и передача владения не заменяют invalidate данных. На CPU0 без AMP держать ring API в основном цикле, IRQ только читает и подтверждает причину, сохраняет flags; обеспечить критическую секцию при read/clear общих флагов или согласованную atomic политику. Не делать обработку всего кадра, printf или бесконечный reset wait в IRQ.

## 6. Самостоятельная реализация: сначала сырой L2, затем lwIP

Разделить проект на `main.c`, `dma_eth.c/.h` (driver wrapper), `frame.c/.h` (чистые функции), `irq.c/.h`, `tests/`. Не реализовывать собственный MDIO/RGMII MAC в этой работе; задача — понять coupling DMA и MAC. Для host-тестов использовать обычный C compiler с `-Wall -Wextra -Wconversion -Wshadow -Werror` и при наличии `-fsanitize=address,undefined`. Предложенные функции (не готовое решение):

```c
int frame_build(uint8_t *dst, size_t cap, uint32_t seq, size_t frame_len);
int frame_check(const uint8_t *src, size_t actual_len, uint32_t expected_seq);
int eth_init(void);            /* verify config, leave sources disabled until ready */
int rx_post(unsigned count);  /* reserve known free buffers + BDs */
int tx_submit(unsigned slot, size_t len);
int service_dma(void);         /* drain completed BDs in order; bounded budget */
void dma_irq_handler(void *ctx);
```

Проверить cap до вычисления `cap - header`; `size_t` unsigned и вычитание из нуля переполняется. `uint8_t` позволяет читать/писать байты на любом допустимом адресе. Для big-endian поля собирать число из байтов, предварительно расширяя каждый до `uint32_t` перед сдвигом; избегать cast `uint8_t*` к `uint32_t*`, если не доказаны alignment и aliasing. Проверять заявленную длину <= actual и >=20, затем требовать равенство с actual в этом протоколе. Не читать за границами буфера при ошибочном поле. При TX return status проверять все функции, в том числе allocation; ошибка не должна утратить BD/slot. `UnAlloc` только для PRE, не для HW; освобождать возвращённые BD в порядке выдачи. Не трогать активные BD напрямую. Успешный TX DMA completion означает, что DMA доставил данные дальше, не подтверждение получения кадра ПК. Успешное RX completion без проверки MAC status/frame length не доказывает правильность кадра.

Последовательность действий (не копировать vendor example целиком):

- Проверить конфигурацию `XAxiEthernet_CfgInitialize`, `XAxiEthernet_SetMacAddress`, `XAxiEthernet_SetOperatingSpeed`, `XAxiEthernet_SetOptions/ClearOptions`. MAC остановлен при изменении options. Сверить 07 link/duplex и MAC speed. `XAxiDma_CfgInitialize`, `XAxiDma_HasSg`, `XAxiDma_GetRxRing/GetTxRing`; не стартовать simple transfer. Сначала отключить IRQ; создать кольца `BdRingCreate/Clone` и выбрать известные слоты. `BdRingAlloc`, `BdSetBufAddr`, `BdSetLength`, `BdSetCtrl`, `BdSetId`; для RX ctrl=0, TX одиночный BD с `TXSOF | TXEOF`, APP0…4 из документированного шаблона no offload. `XAxiDma_BdSetAppWord` принимает индекс app (не byte offset; сверить исходник), проверять статус и аппаратную доступность полей. Открыть проверенный driver example для последовательности Rx post, `BdRingToHw` и `BdRingStart` — допустимый порядок зависит от состояния кольца, но RX должен быть подготовлен прежде, чем разрешён вход кадров. В случае ошибки остановить источник, дождаться подтверждения состояния или ограниченного reset; не повторно использовать HW память пока DMA не остановлен.
- Первый этап polling с ограничением времени, GIC пока не обслуживает DMA IRQ. Отправить один известный frame; проверить TX actual stream, TX status, PC capture. Для RX сначала ПК передаёт один известный frame после готовности; `BdRingFromHw` вернуть завершённые пакеты, проверить Complete, Error, RXSOF/RXEOF, actual length (сумма, если несколько BD), MAC status согласно PG138, затем invalidate и frame_check. Обновить статистику и `BdRingFree`; перепостить RX, не освобождать slot раньше потребителя. При timeout снять регистры обоих DMASR, CURDESC/TAILDESC, MAC status и последние handshakes, затем остановить/сбросить по PG021. Не зацикливать reset без timeout; сброс DMA затрагивает оба канала, кольца переинициализировать согласованно.
- Второй этап IRQ: сверить ISR из модуля 03 и `XAxiDma_BdRingGetIrq/AckIrq/IntEnable/IntDisable` с BSP. В ISR W1C подтверждение только наблюдаемой причины и флаг для main; отделить error от IOC и delay. В main всегда дренировать все доступные complete BDs, даже если один IRQ; не считать IRQ == frame. Предусмотреть повторную проверку после освобождения IRQ flag (событие могло прийти между чтением и очисткой). До изменения coalescing осушить очереди, провести опыт 1 и 4 пакета на уведомление, остаток burst обрабатывать polling/документированным delay IRQ; фиксировать параметры таймера. TXC/RXS не должны быть забыты при stall. Счётчики MAC, DMA и приложения сверять раздельно.
- Третий этап (после успешного H): отдельное новое приложение с `lwip213`, перенести собственный ZLAB UDP-сервис 08 на AXI Ethernet (не менять raw diagnostics приложение). Проверить в BSP обнаружение PL MAC и mapping к DMA, выбранную архитектуру в `xemac_add`, `xaxiemacif_dma.c`, конфигурацию checksum offload и длины pbuf. В `lwip213` adapter уже владеет кольцами/IRQ MAC/DMA; не вызывать собственный eth_init одновременно и не перенастраивать BD, пока сетевой стек использует их. Включить только поддерживаемый software checksum режим согласно lwipopts + IP options; проверить на захвате пакетов. Первый ping/ARP, потом повторить тесты 08 с одинаковыми размерами, link speed и интервалом. Не делать нулевое копирование до доказательства lifetime `pbuf`: TX pbuf не освобождать до completion; RX pbuf не перепостить пока им владеет стек. Изучить, где `xaxiemacif_dma.c` хранит связи BD и pbuf и ставит TXSOF/TXEOF для цепочек. Отдельно проверить освобождение цепочки при ошибке. Если адаптер не поддерживает конфигурацию/плата не имеет PHY — BLOCKED, только variant S. Не менять текущий FSBL и boot media.

## 7. Тестовые сценарии и контрольные точки

CSV подготовлены как вычисленные эталоны, а не результаты HDL. `frames.csv` задаёт 6 валидных кадров, `axis_beats.csv` содержит accepted beat (нет тактов ожидания), `txc_words.csv` задаёт ожидаемую normal no-offload TXC последовательность. В XSim самостоятельно вставить backpressure; ожидаемые слова не менять. `negative_cases.csv` — план ошибок, модель не должна реально отдавать DMA небезопасные адреса или oversized буферы. `measurements_template.csv` заполнять после опытов. Для PC capture использовать Wireshark/dumpcap на подтверждённом изолированном интерфейсе, фильтр `eth.type == 0x88b5`; проверка source/dest, length, payload; NIC может не отдавать FCS в capture. Генератор/проверку кадров написать самостоятельно (на Linux можно использовать AF_PACKET только с выделенным интерфейсом и правами для теста). Без работы на железе провести только file-based host и модельные проверки.

| Этап | Контрольная точка | Ожидание |
|---|---|---|
| C | 6 fixture frame, ошибки из negative_cases | 6 точных совпадений; неверные длины безопасно отклонены |
| AXIS S | last byte lanes 1,3,7,F; stall на последнем beat | данные стабильны, один TLAST на кадр |
| TX dual S | TXC и TXD stalled в разных тактах | одна связанная пара, без потери tag/APP |
| RX dual S | отдельно задержать RXS в допустимом режиме | EOF BD не объявляется законченным раньше полного status |
| SG S/H | 32+ кадров, ring=16, requeue | минимум два оборота, free+pre+hw+post=16 на каждом ring, seq без дублей |
| H | по одному кадру 60/61/62/63/64/1514 | точные bytes и length без FCS |
| H | 1000 кадров на два размера, низкий темп | отсутствие необъяснённых ошибок, тайм-аутов, потерь; guard цел |
| S/H | исчерпание RX ring и возврат | модель stalls/счётчик drops; на кабеле вход не обязан останавливаться; восстановление после requeue |
| H | сравнение PS GEM vs PL MAC, UDP ZLAB | одинаковый offered load/размер/link, отдельно goodput, loss, CPU, IRQ/s |

**При RX без свободного BD** сначала закончить проверку корректной работой; не устраивать перегрузку до проверки ограничений и timeout. Начать с нескольких контролируемых кадров на малой скорости, затем короткий burst, затем пауза. При заполнении MAC FIFO на физическом RX возможна потеря кадров, если источник не остановлен соответствующим flow control. Отсутствие TREADY не выключает удалённый передатчик; при появлении READY проверить восстановление и потери по seq. `fixtures/wire_budget.csv` содержит верхние границы для full-duplex одного направления, без VLAN: при кадре L байт без FCS, на линии L+4+8+12 байт времени (FCS, preamble/SFD, IFG). Теоретический frames/s = link_bps / (8*(L+24)); goodput lab pattern = frames/s*(L-20)*8. При 1G и L=1514, линия тратит 1538 B-time; AXIS 32 бит 100 МГц теоретически 400 MB/s при каждом accepted beat, но DDR/arbitration/control traffic и CPU ограничивают систему. При двунаправленном 1G полезный DMA-трафик DDR суммируется; overhead BD учитывается отдельно. Не сравнивать peak wire rate с UDP application goodput. Для измерения скорости использовать монотонный таймер, исключить UART из timed region, записать длительность и объём; RTT не равен one-way latency. `TX completion` не время поступления на PC. Для оценки CPU указать метод измерения busy/idle и его ограничения. Для PS/PL сравнения держать одинаковые payload, MTU, peer, software checksum mode, link speed, нагрузку и размер очереди, иначе сравнение неоднозначно.

## 8. Диагностика

| Симптом | Локализация |
|---|---|
| MAC MMIO не отвечает | clocks/reset, GP0 адрес, правильный XSA/bitstream |
| PHY ID есть, link нет | strap, reset, reference clock, кабель, negotiation, схема |
| 100M работает, 1G нет | RGMII DDR timing, delay PHY/MAC/PCB, clock, constraints |
| DMA TX данные есть, на PC нет | TXC handshakes, SOF/EOF, MAC start/speed/filter, FCS/options |
| RXD принят, завершения нет | RXS handshake, status length mode, EOF BD, DMASR errors |
| Последние 1–3 байта неверны | TKEEP, TLAST, real length, byte lane, padding/FCS |
| Статус RX length отличается | APP mask/layout, MAC strip, сумма actual lengths, VLAN/short frames |
| Первый кадр работает, затем нет | requeue, BD lifecycle, TX release, stale cache, interrupt coalescing remainder |
| Случайные ошибки только под нагрузкой | stall stability, FIFO overflow, ownership, IRQ drain, clock crossing |
| SG error / decode error | DMA-accessible DDR address, alignment, ring chain, HP mapping; halt/reset bounded |

## 9. Три уровня подсказок

**I — вопрос.** Кто является владельцем каждого RX slot? Где заканчивается кадр на потоке и где на памяти? Какой поток содержит APP4? Какой BD вернёт статус, если RX payload разбит на два? Что если TXD готов, но TXC stalled? Для C: почему указатель на заголовок не означает, что заголовок полностью получен?

**II — направление.** Начни с 60 байт, одного TX/RX BD и no offload. Сначала проверь frame_build/check на ПК; затем TxD/TXC на модели. При отсутствии завершения после TLAST посмотри RXS и весь status transaction, не только RxD. В RX сравни количество байтов из TKEEP с actual length, затем маскируй и сравнивай APP согласно конкретному guide. Выдели независимые counters по каждому потоку и поколение slot. После ошибки прекрати выдачу новых пакетов.

**III — алгоритмическая опора.** Для TX: FREE slot -> build -> cache maintenance -> Alloc + populate BD -> ToHw -> observe completion -> Free. RX: allocate aligned slot -> pre-DMA clean/invalidate as required -> publish BD -> wait complete packet -> check status -> invalidate -> validate bytes -> return ownership -> requeue. Если FromHw вернул 0 при наличии IRQ, проверь status/packet boundary и таймаут. Не делай повторной публикации активного BD. Для модели двух потоков сопоставляй пары по порядковому номеру, отдельно сохраняй TLAST каждой очереди; тест, где один поток отстаёт, не должен менять данные другого. Это алгоритм, не готовая реализация C/RTL.

## 10. Вопросы и критерии приёмки

Объяснить: чем отличаются `s_axi`, `m_axi_sg`, `m_axi_mm2s` и `m_axi_s2mm`; почему TX ring и RX ring независимы; почему packet != burst != BD; какая причина RX completion может задержаться при принятом TLAST; почему flag 0xA не является байтом Ethernet; какая проблема у read-modify-write W1C; почему flush после RX может испортить кадр; почему `volatile` не решает DMA cache; как разложить задержку IRQ/GIC, DDR, software, wire; почему PS GEM DMA не программируется XAxiDma API; как проверить, что lwIP использует нужный MAC и не конфликтует с raw test.

Сдать: board gate с источниками, свою BD/diagram/XSA hash и версию IP, linker map/таблицу памяти, собственные RTL/C/tests, wave/ILA по четырём потокам, протокол counters и измерений, pcap только лабораторного трафика для H. Вариант S: PASS-HOST при всех host-тестах, PASS-MODEL при проверке контракта (отдельно PASS-IP-SIM только если реальный vendor IP проверен), физический этап BLOCKED с конкретной причиной; вариант H: gate заполнен, timing/DRC без необъяснённых ошибок, полное совпадение шести размеров, тесты ring/IRQ и восстановление, 1000 кадров на каждый из двух выбранных размеров с нулём необъяснённых расхождений в контролируемой сети. Нагрузочный тест не обязан давать нулевые потери: должен считать и объяснять их. Не отмечать практику освоенной без результатов пользователя. UDP сравнение является вторым контрольным этапом H, не условием PASS-MODEL. Следующая лабораторная — анализ RAM/OCM, linker map и зависимостей сетевого standalone приложения для отдельной второй стадии загрузки, без модификации работающего FSBL и без исполнения скачанных данных.

## 11. Проверенные первоисточники и привязка версий

- AMD [PG138 v7.2, Port Descriptions](https://docs.amd.com/r/7.2-English/pg138-axi-ethernet/Port-Descriptions), [Mapping BD to AXI4-Stream](https://docs.amd.com/r/7.2-English/pg138-axi-ethernet/Mapping-AXI-DMA-IP-Buffer-Descriptor-Fields-to-AXI4-Stream-Fields), [TX control words](https://docs.amd.com/r/7.2-English/pg138-axi-ethernet/Normal-Transmit-AXI4-Stream-Control-Words). Доступная веб-редакция 2024-06-05, история v7.2 включает 2023; перед hardware build открыть guide именно с установленной версии IP. Не переносить настройки PG138 v8.0 (2026) на Vivado 2023.2.
- AMD [PG021 v7.1 control stream](https://docs.amd.com/r/en-US/pg021_axi_dma/AXI-Control-Stream), [status stream](https://docs.amd.com/r/en-US/pg021_axi_dma/AXI-Status-Stream) (доступная редакция 2025-06-24, версия IP 7.1; подтвердить по локальной версии). [UG585 PS–PL interfaces](https://docs.amd.com/r/en-US/ug585-zynq-7000-SoC-TRM/PS-PL-AXI-Interfaces) — интерфейсы GP/HP/ACP, редакция web 1.15.
- [embeddedsw xilinx_v2023.2](https://github.com/Xilinx/embeddedsw/tree/xilinx_v2023.2) — исходники для сверки версии (blob SHA): [AXI Ethernet SG example](https://github.com/Xilinx/embeddedsw/blob/xilinx_v2023.2/XilinxProcessorIPLib/drivers/axiethernet/examples/xaxiethernet_example_intr_sgdma.c) `adaa5dc6f51b0f45133577a08638f1846c790fc7`, [xaxiethernet.h](https://github.com/Xilinx/embeddedsw/blob/xilinx_v2023.2/XilinxProcessorIPLib/drivers/axiethernet/src/xaxiethernet.h) `0172679a20ec063938d5efd65632617381cacfff`, [xaxidma_bd.h](https://github.com/Xilinx/embeddedsw/blob/xilinx_v2023.2/XilinxProcessorIPLib/drivers/axidma/src/xaxidma_bd.h) `1404d781e52ce445e64912cd24428aebbdaf4032`, [xaxiemacif_dma.c](https://github.com/Xilinx/embeddedsw/blob/xilinx_v2023.2/ThirdParty/sw_services/lwip213/src/contrib/ports/xilinx/netif/xaxiemacif_dma.c) `cc745f3cc6c5a8b496a9edc4bd30adb1d068baeb`. API кольца из 05; local BSP может отличаться, проверить generated sources. Не перепечатывать vendor example в свой код без понимания и соблюдения лицензии.
- [UG1400 2023.2](https://docs.amd.com/r/2023.2-English/ug1400-vitis-embedded) — руководство Vitis, контекст модуля 01; [Linux DMA API](https://docs.kernel.org/core-api/dma-api-howto.html) — для дальнейшего Linux driver, не standalone API. Эта работа не требует Linux kernel driver и не заявляет его проверку.
- Дополнительно проверены по тегу 2023.2 [xaxidma_bd.c](https://github.com/Xilinx/embeddedsw/blob/xilinx_v2023.2/XilinxProcessorIPLib/drivers/axidma/src/xaxidma_bd.c) `f341215517291bc2771b7594253feec36f102f55` (APP index 0…4), [xaxidma_bdring.h](https://github.com/Xilinx/embeddedsw/blob/xilinx_v2023.2/XilinxProcessorIPLib/drivers/axidma/src/xaxidma_bdring.h) `f21562783a811397dc4e3c5bb05496d02c026234` (IRQ macros), [xaxidma.h](https://github.com/Xilinx/embeddedsw/blob/xilinx_v2023.2/XilinxProcessorIPLib/drivers/axidma/src/xaxidma.h) `50aeca8dd709e8753a8264a5e1129dc67cbf2238` (ring accessors).
