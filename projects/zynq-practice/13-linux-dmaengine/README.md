# 13. Приём пакета через Linux DMAEngine

[Все работы Zynq](../README.md) · [Карта платы](../../../theory/soc-linux/HARDWARE.md) · [Тестовые данные](fixtures/)

**Перед началом** · [Какой контроллер установлен](../../../theory/soc-linux/chapters/34.md) · [Буфер и кеш](../../../theory/soc-linux/chapters/35.md) · [DMAEngine и DMA API](../../../theory/soc-linux/chapters/36.md)

Драйвер учебного устройства запрашивает передачу у DMAEngine. Контроллером AXI DMA управляет драйвер `xilinx_dma`.

## Первый опыт без платы

Откройте [сценарии передачи](fixtures/lifetime_cases.csv). Сравните `map_fail`, `prep_fail` и `good`. На каждом этапе укажите, есть ли действующее отображение памяти и может ли контроллер ещё обращаться к ней.

Перед первой передачей проверьте все три пути завершения на ПК. Для стенда понадобятся [один буфер](../04-simple-dma/README.md), [дескрипторы](../05-scatter-gather/README.md) и [свой драйвер](../12-linux-platform-driver/README.md).

### Что проверить до платы

1. Начните с [формата пакета](fixtures/payload_cases.csv). В `valid_0_8` есть только два поля по четыре байта. Сравните с `header_truncated`. При семи байтах заголовок ещё нельзя разбирать целиком.
2. На бумаге разделите `capacity` (сколько помещается), `received` (сколько получено) и длину в заголовке. В `capacity_exceeded` модель специально подаёт противоречивые числа. Нужен отказ до чтения за границей. Такой запрос нельзя воспроизводить на DMA.
3. В `callback_only_no_publish` уведомление уже пришло. Сравните с `good` и найдите действия, после которых разрешено передавать данные приложению. В `timeout_false_zero` отметьте, почему нулевого кода возврата недостаточно, чтобы повторно использовать память.
4. В [примерах SG](fixtures/sg_cases.csv) сравните `merged` и `map_failed`. В первом случае количество сегментов для подготовки операции изменилось. Во втором нет успешного отображения, которое пришлось бы отменять.

Здесь [контроль таблиц](fixtures/check_fixtures.py) и тесты вашего клиента — разные проверки. В модели клиента записывайте порядок операций, число map/unmap, факт публикации и состояние буфера для каждой строки. На RK-ZYNQ7100-F нужен отдельный проект **AMD AXI DMA** из 04 или 05 и его Device Tree. В XSA с AD9361 использованы **ADI AXI DMAC** с другим драйвером.

**Для работы на плате** · RK-ZYNQ7100-F V1.0 с XC7Z100, Vivado, Vitis и PetaLinux 2023.2. Проверьте [паспорт своего стенда](../Z00-board.md). Результат с ПК и наблюдение на плате отмечайте отдельно.

## Готов ли блок DMA к публикации?

**Модель на ПК · L13.** В [practice.py](../practice.py) реализуйте только функцию `rx_status(data, capacity, expected_seq)`.

Вход — фактически принятые `bytes`, вместимость буфера и ожидаемый номер. Верните первую причину по порядку. `BOUNDS` — байтов больше вместимости, `SHORT` — меньше 8, `LENGTH` — длина в заголовке не совпала с фактической или не кратна 4, `SEQ` — другой номер, `DATA` — испорчен рисунок. При успехе верните `OK`.

Два поля заголовка занимают по 4 байта в little-endian. Рисунок начинается с абсолютного индекса 8. Сравните приём верного пакета и того же пакета с неверной ёмкостью. [Длина и границы](../../../theory/soc-linux/chapters/33.md)

Из корня сборника запустите `python check.py L13`. До реализации ожидается `NotImplementedError`. Успех подтверждает расчёт модели. Следующие этапы проверяйте отдельно.

## 1. Задача и предварительные знания

Задача клиента — получить канал, подготовить буфер, запустить приём и проверить результат. Настройку аппаратных дескрипторов и обработку IRQ контроллера выполняет поставщик канала. Не программируйте его регистры параллельно с драйвером Linux.

Нарисуйте два пути. На первом передача завершается штатно. На втором истекает срок ожидания. Для каждой ветви укажите последнее действие, после которого можно вернуть память. Проверьте рассуждение по [главе о владении](../../../theory/soc-linux/chapters/35.md) и [описанию двух API](../../../theory/soc-linux/chapters/36.md).

Стенд отдельный: новый Vivado/PetaLinux проект, проверенный part и DDR preset, запасная SD или проверенный JTAG, UART. Рабочий AD9361 и носители QSPI/eMMC не изменяются. Внешний PHY и EEPROM не нужны. Не загружай неизвестный bitstream, не используй `/dev/mem` для управления DMA, не подключай параллельно UIO/другой клиент к тому же каналу. Сначала host-тесты, затем только штатные завершения на учебной плате. Отказы остановки моделируются на ПК, не вызываются намеренно на железе.

## 2. Архитектура и контракт

```text
                        Linux Cortex-A9
  userspace -> write/read -> lab_dma_client (MMIO генератора, DMAEngine API)
                                   |              |
                                   |              v
                                   |      xilinx_dma provider -> GIC IRQ
                                   |        BD, DMA MMIO, tasklet
  GP0 <----------------------------+--------------+
    |                                             |
    v                                             v
  AXI-Lite source control -> AXIS generator -> AXI DMA S2MM (SG)
                                  TVALID/TREADY     | M_AXI_S2MM + M_AXI_SG
                                  TKEEP/TLAST       v
                                             S_AXI_HP0 -> DDR
                                                     payload + BD
```

Сохрани формат работы 05: первые 4 байта — seq (LE32), следующие 4 — общая длина (LE32), далее b[i]=(seq+i) mod 256. В первом опыте один пакет фиксированной длины 256 байт, один mapping, одна транзакция, один клиент, одна команда за раз. Позднее 64, 1024 и 4096 байт при проверенном максимуме генератора (расширение формата 05 до 4096 должно быть отдельно проверено); длина >=8, кратна 4, не больше capacity и аппаратного ограничения, все TKEEP=0xf. TLAST на последнем принятом beat. Начальное seq после reset фиксируется в журнале; не считать номер DMA cookie номером пакета. Для каждого нового поколения CPU должен знать ожидаемый seq независимо от payload. Счётчик источника увеличивается при последнем handshake; не при вызове read и не при DMA IRQ. Один пакет должен целиком помещаться в опубликованный буфер. Нельзя намеренно генерировать oversized packet, неверный адрес или оборванный поток на железе.

Провайдер резервирует и освобождает BD, выполняет MMIO, обрабатывает IOC/error. Клиент владеет выделением payload, логическим заданием и состоянием генератора. Между этими слоями не передают адрес user space. Для этого опыта не нужен mmap, DMA-BUF, IOMMU, cyclic, zero-copy или собственный IRQ DMA. HP не является когерентным путём к CPU cache; DT `dma-coherent` не добавляет аппаратную когерентность.

## 3. Аппаратная платформа и PetaLinux 2023.2

1. Открой копию учебного проекта 05. В Vivado 2023.2 оставь однонаправленный S2MM, SG enabled, без Micro DMA и multichannel, без control/status stream, адрес 32 бит; один проверенный clock domain. M_AXI_S2MM и M_AXI_SG направь через AXI Interconnect к S_AXI_HP0; AXI-Lite генератора и DMA на M_AXI_GP0. Подключи s2mm_introut к свободному IRQ_F2P. Для простоты MM2S отключён; сброс ядра может воздействовать и на MM2S, если он включён, поэтому не дели экземпляр с другим клиентом. DRE отключи, если обеспечено выравнивание; проверь реальную ширину MM и stream, согласование AXI3/AXI4, поля длины. ILA: source start/busy, TVALID/TREADY/TLAST/TKEEP, accepted counter, IRQ и ответы AXI. Никаких внешних назначений PL pins.
2. Validate Design, synthesis, implementation, timing, export hardware с bitstream. Сохрани SHA256 XSA, имя IP, register map генератора, реальные clock/reset, адрес DMA, IRQ. Сначала проверь генератор RTL testbench по работам 04/05, включая stall последнего beat.
3. В отдельном PetaLinux 2023.2 проекте импортируй XSA командой `petalinux-config --get-hw-description=<каталог-с-XSA>` (проверь `--help` локально), затем `petalinux-config -c kernel`. Проверь CONFIG_DMADEVICES, CONFIG_DMA_ENGINE, CONFIG_XILINX_DMA, CONFIG_OF, CONFIG_MODULES; не угадывай наличие символов — найди их в Kconfig и итоговом .config. CONFIG_DMA_API_DEBUG и debugfs — по возможности в диагностической сборке; не требовать их на рабочем BSP. Клиент можно добавить через `petalinux-create -t modules --name lab-dma-client --enable`; проверь результат, рецепт, Makefile, заголовки ядра. Сборка `petalinux-build`; упаковка и запуск только учебного образа по уже подтверждённому маршруту работы 01. Не исполняй команды записи на носители из этой методики.
4. Сверь исходники реально собранного ядра (`uname -r`, Makefile, git revision в work-shared либо источник рецепта, config, vermagic). Опорный тег AMD — `xlnx_rebase_v6.1_LTS_2023.2`; локальный BSP может иметь патчи. Не собирать модуль с заголовками ядра хоста. Если используешь внешний Kbuild, `obj-m += lab_dma_client.o`, сборка против подготовленного дерева целевого ядра с подходящим ARM toolchain/SDK и Module.symvers, а не произвольного ARM Linux.

### Device Tree

Провайдер — сгенерированный `xlnx,axi-dma-1.00.a` узел с #dma-cells, clocks, reg, dma-ranges и дочерним s2mm-каналом. Сверь `xlnx,addrwidth`, `xlnx,sg-length-width`, `xlnx,datawidth`, `xlnx,include-dre`, IRQ с XSA. По binding и `of_dma_xilinx_xlate()` S2MM обычного AXI DMA имеет ID 1 (даже при отсутствии MM2S); MM2S — 0. Не переносить это правило на MCDMA. Драйвер читает наличие SG из аппаратного статуса; DT не превращает simple IP в SG.

Клиентом сделай узел генератора (или измени его отдельный учебный узел). В `system-user.dtsi` используй точные labels из сгенерированного дерева, не создавай второй узел того же MMIO. Иллюстрация синтаксиса, имена условны и требуют замены:

```dts
&lab_source_0 {
    compatible = "training,axis-source-dma-v1";
    dmas = <&axi_dma_0 1>;
    dma-names = "rx";
    status = "okay";
};
```

Узел генератора уже должен иметь правильный `reg`; клиент проверяет размер ресурса, версию IP, контракт START/STOP и busy. Если предыдущий драйвер 12 привязан к нему, не использовать два драйвера одновременно: отдельный compatible и учебный проект. Провайдер владеет DMA IRQ; клиент не делает request_irq для той же линии. Не добавлять `dma-coherent` на HP. После загрузки сравни живое дерево и DTB, `/sys/class/dma`, symlink driver в `/sys/bus/platform/devices`, `dmesg`, `/proc/interrupts`. Если `dtc` доступен: `dtc -I fs -O dts /sys/firmware/devicetree/base > live.dts` (сохранить в учебной папке). `dma_request_chan(dev,"rx")` возвращает ERR_PTR; при -EPROBE_DEFER сохранить код, не превращать его в -ENODEV. Откладывание probe допустимо. Если канал отсутствует — проверить binding и доступность, не подбирать ID экспериментальными записями.

## 4. Адреса и DMA Mapping API на C

`void *cpu` — виртуальный адрес в ядре; `dma_addr_t bus` — адрес устройства, полученный для конкретного DMA master. Для mapping используй `struct device *dma_dev = dmaengine_get_dma_device(chan)`, а не автоматически `&pdev->dev` клиента. Провайдер в проверенном исходнике устанавливает mask через `dma_set_mask_and_coherent(xdev->dev, DMA_BIT_MASK(addr_width))`. Клиент не меняет mask другого драйвера. Нельзя подставлять `virt_to_phys`, `__pa`, stack/глобальный объект модуля, `vmalloc` или пользовательский pointer. `dma_addr_t` печатать `%pad` с указателем на переменную. Для CPU индексов `size_t`, для wire LE32 декодирование `get_unaligned_le32` или `memcpy` + conversion. Никогда не кастовать произвольный указатель на невыровненный LE32. Проверить длину до вычитания/сложения и преобразования в меньший тип.

Вариант A (базовый): `dma_alloc_coherent(dma_dev, capacity, &bus, GFP_KERNEL)`; проверить CPU pointer, выделение должно жить до подтверждённого прекращения доступа DMA и callback. В Linux coherent allocation обеспечивает согласованную видимость даже для некогерентного HP через подходящее отображение; не обещает cacheability или отсутствия потребности в барьерах при протоколе публикации. Не map/unmap coherent buffer как streaming. Освобождение `dma_free_coherent` с теми же dev, size, CPU pointer, handle. Нет CPU доступа пока DMA владеет payload, несмотря на coherent.

Вариант B (второй этап): отдельный `kmalloc(capacity,GFP_KERNEL)` и `dma_map_single(dma_dev,cpu,n,DMA_FROM_DEVICE)`, проверка `dma_mapping_error`. Для первого RX заполнить sentinel до map. На обычном завершении `dma_unmap_single(dma_dev,bus,n,DMA_FROM_DEVICE)` перед чтением CPU; при отмене только после доказанного quiescence. В этом варианте каждый запрос map/unmap ровно один раз. Не считать DMA адрес 0 ошибкой сам по себе. Для постоянного mapping вместо unmap при каждом цикле — `dma_sync_single_for_cpu` и `dma_sync_single_for_device` на границах владения, затем окончательный unmap; это отдельный эксперимент, не смешивать. Подготовка sentinel для постоянного FROM_DEVICE mapping требует отдельного анализа допустимого CPU доступа: в базовом опыте не писать в mapped буфер. Cacheline соседей не должна разделяться с metadata. Не вызывать bare-metal Xil_DCache* в Linux и не добавлять ad hoc flush через MMIO.

Различай `DMA_FROM_DEVICE` (mapping direction) и `DMA_DEV_TO_MEM` (enum transfer direction). Обе описывают RX, но API и типы различаются. Для `dma_map_sg` при расширении: исходное nents передаётся map/unmap, возвращённое число DMA segments — prep; не заменять их друг другом. В первом опыте `dmaengine_prep_slave_single` формирует один элемент scatterlist поверх DMA-адреса; не передавай CPU pointer. Контроллер может разделить даже один элемент на несколько аппаратных BD; число BD не равно числу callback. Не переходить на SG нескольких буферов пока одиночный случай не принят.

## 5. Жизненный цикл одной транзакции

Разработай самостоятельно (без готовой реализации) клиент с одним синхронным процессным worker/операцией; второй независимый запрос получает -EBUSY. Состояния IDLE -> PREP -> SUBMITTED -> ACTIVE -> CALLBACK_SEEN -> VALIDATE -> VALIDATED -> IDLE; отдельные CANCELLING, DEAD, QUARANTINE. Под `mutex` сериализуются запуск и остановка; callback не берёт этот mutex. Не удерживать mutex, необходимый callback, при wait или terminate_sync. Под коротким spinlock (либо другим обоснованным протоколом) публикуются результат, состояние запроса и его generation. `complete()` — уведомление, а не проверка результата. Completion и контекст запроса живут до доказанного ухода callback; `reinit_completion` только до нового submit при отсутствии старого callback. Callback делает публикацию статуса/остатка и `complete()` последним доступом к контексту; не спит, не копирует в userspace и не выделяет GFP_KERNEL. В проверенном провайдере callback вызывается из tasklet.

В таблице сценариев `VALIDATED` означает, что результат прошёл проверку, доступен программе и ещё не освобождён. `good_then_close` показывает возврат в `IDLE` после выдачи и закрытия. Колонки `maps` и `unmaps` относятся к варианту streaming с отдельным отображением для одной операции. Отказ `MAP_FAIL` не увеличивает число успешных отображений. В строках с `channel_released = 1` тестовая сессия завершена. В работающем драйвере канал может принадлежать устройству до снятия драйвера.

Контрольная последовательность для собственной реализации:

| Шаг | API/действие | Условия отказа и ответственность |
|---|---|---|
| 1 | `dma_request_chan` / `dmaengine_get_dma_device` | ERR_PTR; зарегистрировать только после проверки |
| 2 | allocate/map payload; инициализировать request, completion, generation | Нет mapping — нет submit; успешный mapping освободить при отказе prep |
| 3 | `dmaengine_prep_slave_single(chan,bus,n,DMA_DEV_TO_MEM, DMA_PREP_INTERRUPT \| DMA_CTRL_ACK)` | NULL; после prep сразу настроить callback/callback_param |
| 4 | `dmaengine_submit(desc)` | `dma_submit_error(cookie)`; после submit не трогать desc; проверить конкретный путь отказа провайдера |
| 5 | `dma_async_issue_pending(chan)` | submit сам не запускает HW; источник пока запрещён |
| 6 | START источника через собственный MMIO | не запускать без подготовленного DMA; источник выдерживает backpressure |
| 7 | `wait_for_completion_timeout` или interruptible-вариант | различать >0, 0, отрицательный результат для interruptible; msecs_to_jiffies |
| 8 | callback_result, `dmaengine_tx_status` | проверять result, состояние, остаток лишь если поддержан; не считать cookie COMPLETE доказательством payload |
| 9 | вернуть владение CPU (unmap или sync для streaming) | только после успешного completion либо подтверждённой остановки |
| 10 | проверить каждый байт, записать результат; новый запрос | не публиковать недействительный/частичный пакет |

У `struct dma_async_tx_descriptor` в опорном заголовке имеются `callback`, `callback_result`, `callback_param`. Выбери `callback_result` для этого провайдера и сохраняй копию `struct dmaengine_result` (не указатель на временный объект). В исходнике `xilinx_dma_chan_desc_cleanup` формирует result и residue, вызывает callback вне channel spinlock и затем освобождает BD. `dmaengine_tx_status` может дать DMA_COMPLETE ранее callback, а для уже завершённого cookie остаток в tx_state не обязан отражать реальную длину. В исходнике simple mode residue=0 даже при отсутствии поддержки; здесь выбран SG, однако точность residue ограничена реализацией. Проверяй `dma_get_slave_caps`, фактический провайдер и его конфигурацию; descriptor cookie не число байтов. В контролируемом SG опыте с фиксированным n проверять успешный callback_result, ожидаемый остаток 0, независимый accepted-byte counter, seq/length и все байты. Не заявлять общий способ получения длины произвольных коротких кадров. На callback error или несовпадение счетчика ничего не выдавать приложению.

Пользовательский интерфейс: за основу возьми дисциплину 12 (`miscdevice`, kref при открытых fd). Для упрощения одна блокирующая команда (например `write` 4 LE bytes длины), результат возвращается последующим `read` только после успешной проверки; фиксируй ABI, reject неверные размеры, handle O_NONBLOCK явно (можно не поддержать в первой версии и документировать), повторные reads/dup не должны менять владение. CPU не копирует напрямую в user buffer из callback. Сначала вообще без miscdevice: kernel log для одного заранее заданного корректного пакета через одноразовую операцию, выполняемую в process context, затем добавить ABI и тестировать на ПК. Не запускать потенциально блокирующий опыт из probe; ошибки платы не должны задерживать boot. Не возвращать stale payload при следующем запросе. `copy_to_user` возвращает число нескопированных байтов. Не держать spinlock при копировании. Данные не доступны для DMA после перехода к пользовательскому read; если буфер должен быть переиспользован, дождаться завершения чтения или скопировать в независимый snapshot.

## 6. Отмена: особенность исходника AMD 2023.2

По общему контракту Linux `dmaengine_terminate_sync(chan)` применяется в process context, не из callback или hard IRQ. Он останавливает все задания канала и синхронизируется с callback. Альтернатива: terminate_async, затем synchronize до освобождения; между ними нельзя issue_pending. При ошибке нельзя unmap/free/release и повторно стартовать канал, пока устройство может писать.

**Обнаруженное ограничение конкретного провайдера.** В `drivers/dma/xilinx/xilinx_dma.c` тега `xlnx_rebase_v6.1_LTS_2023.2` функция `xilinx_dma_terminate_all` при ошибке `stop_transfer` печатает `Cannot stop channel`, но продолжает; возвращаемое значение `xilinx_dma_chan_reset` не проверяет, далее вызывает `xilinx_dma_free_descriptors` и возвращает 0. `xilinx_dma_reset` отдельно сообщает `reset timeout` и возвращает -ETIMEDOUT. `xilinx_dma_synchronize` лишь выполняет `tasklet_kill`. Следствие: даже нулевой возврат terminate_sync этого тега не является самостоятельным доказательством аппаратного halt/reset при сбоях. Клиент не может исправить преждевременное освобождение BD, происходящее внутри провайдера, одним kref на payload. Не пытайся воспроизвести реальный отказ остановки/reset. Это потенциальная проблема исходника, не подтверждённый сбой твоего экземпляра.

### Что проверить при остановке DMA

Если программа перестала ждать, контроллер всё ещё может писать в память. Проследите в коде поставщика канала пять действий.

1. Где проверяются результаты остановки и сброса? Кого ещё затрагивает сброс?
2. Что запрещает приём новых заданий?
3. Как драйвер сообщает клиенту об ошибке?
4. Кто ждёт завершения уже запущенных обработчиков и отложенной работы?
5. До какого момента остаются доступны дескрипторы, данные и отображение DMA?

Пока канал принадлежит драйверу, не меняйте его регистры напрямую. Строки в `dmesg` сами по себе не подтверждают остановку аппаратуры.

Если в вашем BSP сохраняется описанное выше поведение, проверяйте отмену активной операции, отключение во время передачи и искусственные отказы только на модели. На плате для штатного отключения сначала запретите новые запросы и подтвердите состояние `IDLE` после успешного завершения всех передач.

**При неожиданном таймауте** прекратите опыт и запретите новые запросы. Сохраните буфер, контекст обратного вызова, канал и модуль. Автоматическая очистка `devm` не подтверждает остановку контроллера. Не выгружайте модуль и не продолжайте обмен. Для восстановления используйте заранее проверенный полный сброс учебного стенда.

Для нормального, полностью проверенного провайдера проектируй снятие драйвера так: закрыть admission новых операций под lock -> остановить выдачу новых пакетов источником (не нарушать AXIS hold при активном beat) -> terminate_sync вне callback/IRQ и без lock, нужного callback -> только после успешной гарантированной остановки отменить mapping/free -> убрать публикацию ABI, старые fd возвращают -ENODEV -> освободить channel после исключения повторного доступа -> kref освобождает память после последнего fd. Подробный порядок misc deregister/open и блокировок повторить из 12. Удержание ресурса при недоказанной остановке — аварийное состояние, не нормальный remove. В Linux 6.1 remove нельзя использовать как надёжный механизм отказа от unbind. Поэтому проверка активного remove требует исправленного и отдельно испытанного провайдера/схемы quiesce и не входит в аппаратную приёмку этого выпуска.

## 7. Самостоятельная реализация и тесты

A. Напиши независимый host parser: функция получает `const uint8_t *`, capacity, received length, expected seq и возвращает enum результата. Сначала NULL/границы/минимальный заголовок; затем декодирование и сравнение длины, seq, каждого байта. `fixtures/payload_cases.csv` содержит hex и CRC32 лишь для контроля самих эталонов. Для проверки parser CRC не заменяет сравнение байтов. Случаи malformed не передавать на железо. Добавь тест переполнения длины SIZE_MAX без выделения такой памяти, сравнение seq modulo 2^32, короткий заголовок. Компилировать `-std=c11 -Wall -Wextra -Wpedantic`, при наличии ASan/UBSan.

Для сверки с CSV различайте результаты по первой нарушенной проверке. `BOUNDS` — заявлено получение за пределами буфера, `SHORT` — заголовок короче восьми байтов, `LENGTH` — неверная длина или кратность, `SEQ` — чужой номер, `DATA` — повреждены байты после заголовка. При успехе ожидается `OK`. Поведение при NULL задайте в своём API отдельно. Указатель с меньшим реальным объектом, чем обещают входные параметры, не является допустимым тестовым буфером.

B. Сделай mock API (обычные C structs, без доступа к устройству): alloc/map/prep/submit/issue/callback/wait/stop/unmap/free. Инъекция отказов по `fixtures/lifetime_cases.csv`. Приоритет cancellation и completion выбери заранее: если состояние уже CANCELLING, поздний callback сохраняет диагностику, но не публикует успешный payload. Тест должен логировать generation, map/unmap, active, callbacks, freed. Проверить отсутствие double unmap, free while active, повторного issue после stop, late callback use-after-free, reused completion. При недоказанной остановке mock остаётся в QUARANTINE. Это спецификация, не готовая реализация. Дополнительный mock SG тест использует `fixtures/sg_cases.csv`: искусственно объединённые сегменты, ошибка mapping, разбиение по длине; не выдавать их за физический результат Linux. Тесты настоящего active unbind в данном выпуске не разрешены до проверки провайдера.

C. После доказательного аппаратного gate: один пакет 256 B, UART/dmesg, ILA и данные. Повторить 100, затем 1000 последовательных запросов, при каждом проверять содержимое, номер, счетчики и время. Вариант coherent, затем streaming map/unmap. При подтверждённой поддержке новых длин повторить 64,1024,4096. Не увеличивать очередь или скорость пока нет воспроизводимого успеха. Для негативных тестов на железе разрешены только отказы до arm (некорректная длина в ABI, занятый software gate, канал не найден при probe); не посылай неправильные транзакции. При unexpected timeout остановить практику согласно §6. Используй `fixtures/measurements_template.csv`. Не смотреть данные через второй некогерентный alias.

Контрольные точки: (1) provider probe, channel acquired; (2) mapping валиден, адрес в mask; (3) submit и issue, источник ещё не стартовал; (4) accepted beat count=N/4, TLAST ровно один; (5) DMA IRQ и callback/result; (6) unmap/sync до CPU чтения, каждый байт корректен; (7) IDLE, счётчик ресурсов сбалансирован; (8) после серии idle unbind, старый fd не обращается к MMIO. Логи только на учебной плате. При необходимости считай IRQ delta по фактической строке `/proc/interrupts` (не хардкодить Linux virq). `dmatest` по умолчанию проверяет memcpy-capable каналы и не является тестом S2MM slave stream; нужен источник AXIS и клиент.

## 8. Производительность и диагностика

Теоретическая граница AXIS 32 бит × 100 МГц = 400 МБ/с при всех handshake и TKEEP=0xf. Для 256 B минимум 64 принятых такта = 0,64 мкс в такой модели; это не измерение HP, DDR или Linux. Измеряй elapsed от issue+START до callback (kernel ktime_get_ns), отдельно map/unmap, validation, полный userspace roundtrip (`CLOCK_MONOTONIC`). Rate=valid_bytes/time; при серии суммируй полезные байты, дели на wall time от начала серии до конца, не усредняй мгновенные rate. Не считать частично принятую транзакцию полезной. Сопоставь ILA accepted cycles и PL stall с временем CPU. В модели фиксированного overhead 20 мкс и 256 B теоретического переноса 0,64 мкс итог ~12,4 МБ/с; при 4096 B — ~135,45 МБ/с. Это иллюстрация, не паспортный показатель. В `fixtures/budget_cases.csv` расчётные примеры. Для p99 задай правило nearest rank и количество наблюдений; не обещай детерминированную задержку Linux.

| Симптом | Что проверить первым |
|---|---|
| -EPROBE_DEFER / -ENODEV | DT phandle, channel ID, provider driver/clock/probe |
| prep=NULL | направление, длина, SG config, наличие descriptors, выравнивание |
| нет handshake | source start, AXIS reset/clock, TREADY после issue, ILA |
| есть TLAST, нет callback | accepted TLAST, DMA IRQ, ответ AXI, provider error в журнале; не перезапускать вслепую |
| callback success, данные неверны | правильный DMA device, ownership, map direction, length, seq, TKEEP |
| simple residue=0 | отсутствие поддержки остатка не означает полный пакет |
| stale данные только в streaming | unmap/sync в нужной точке, DMA device, alias, границы строк кеша |
| `Cannot stop channel` / `reset timeout` | прекратить опыт, §6; не освобождать повторно и не продолжать работу |
| callback после отмены | mock interleaving, lifetime context, generation, synchronized stop |

## 9. Подсказки и вопросы

Уровень 1: рисуй отдельно владельцев аппаратного BD, payload и контекста callback. Какой из них может пережить fd? Где mapping ещё действителен после timeout? Почему нельзя решить проблему `volatile`?

Уровень 2: выпиши таблицу ресурсов и шагов приобретения. Сделай один exit для ошибки до submit, другой после submit, третий для нормального завершения. Сравни возвращаемые значения `IS_ERR`, `dma_mapping_error`, NULL, `dma_submit_error`, timeout. Для DT сопоставь binding с `of_dma_xilinx_xlate`. Для cache проверь, что CPU впервые читает streaming данные только после unmap/sync.

Уровень 3: проследи в исходнике вызовы `xilinx_dma_prep_slave_sg`, `xilinx_dma_issue_pending`, `xilinx_dma_irq_handler`, `xilinx_dma_complete_descriptor`, `xilinx_dma_chan_desc_cleanup`. Отдельно `xilinx_dma_terminate_all`, `xilinx_dma_chan_reset`, `xilinx_dma_synchronize`; нарисуй контрпример, в котором terminate_sync вернул 0 при reset timeout. Это путь чтения, не готовый патч. Используй mock-таблицу для доказательства инвариантов. В normal path не копируй payload внутри callback; сохраняй result до `complete` и не разыменовывай ctx после него.

Вопросы для защиты: чем `dma_addr_t` отличается от `phys_addr_t` и VA? Почему mapping на dev клиента может быть неверным? Кто освобождает аппаратные BD? Почему IRQ не равен пакету? Чем отличаются enum mapping/transfer direction? Что гарантирует `complete`, а чего не гарантирует? Почему `DMA_COMPLETE` не подтверждает payload? Как меняется число элементов scatterlist после mapping? Почему нельзя unmap после одного лишь timeout? Где потенциальная ошибка stop/reset в проверенном теге и почему клиентский kref её не исправляет? Как по ILA/логу отличить ошибку источника от задержки scheduler?

## 10. Критерии приёмки

Подготовлены исходники своего клиента и тестов, Kbuild/рецепт, точный хеш XSA/DTB, kernel revision/config, схема пути DMA, документированный ABI и register map источника, пройденные host сценарии и результат review stop/reset. На стенде (при подтверждённом gate) — 1000 последовательных пакетов без повреждений/пропусков и минимум две корректные схемы allocation/mapping, ILA и IRQ delta, измеренные median/p99 и throughput, корректный idle unbind. Active abort/remove не является требованием аппаратной приёмки на неизменённом провайдере указанной версии; вместо этого mock и review. Пока пользователь не предъявил артефакты, лабораторная не выполнена. Ни один результат измерений не подставлять из таблицы расчётов.

## 11. Проверенные источники и версии

- AMD PG021 v7.1, [Core Overview](https://docs.amd.com/r/en-US/pg021_axi_dma/Core-Overview), [SG descriptor](https://docs.amd.com/r/en-US/pg021_axi_dma/Scatter-Gather-Descriptor). Доступная веб-редакция 24.06.2025 новее Vivado 2023.2; параметры IP проверять по локальной документации/конфигурации.
- Linux 6.1 [DMA Mapping Guide](https://docs.kernel.org/6.1/core-api/dma-api-howto.html).
- AMD linux-xlnx, тег `xlnx_rebase_v6.1_LTS_2023.2`: [DMAEngine client](https://github.com/Xilinx/linux-xlnx/blob/xlnx_rebase_v6.1_LTS_2023.2/Documentation/driver-api/dmaengine/client.rst) (blob bfd057b21a0000f704cfbd5a2ce26f37075642e6), [binding](https://github.com/Xilinx/linux-xlnx/blob/xlnx_rebase_v6.1_LTS_2023.2/Documentation/devicetree/bindings/dma/xilinx/xilinx_dma.txt) (d1700a5c36bf835abf6753459e57870ed8c9bdc7), [dmaengine.h](https://github.com/Xilinx/linux-xlnx/blob/xlnx_rebase_v6.1_LTS_2023.2/include/linux/dmaengine.h) (c923f4e60f2401451909a195956edd35a4efb489), [xilinx_dma.c](https://github.com/Xilinx/linux-xlnx/blob/xlnx_rebase_v6.1_LTS_2023.2/drivers/dma/xilinx/xilinx_dma.c) (97055271d8fae516f9fd6760ca5b384d8f510311).
- Материалы курса: главы [35](../../../theory/soc-linux/chapters/35.md), [36](../../../theory/soc-linux/chapters/36.md), [37](../../../theory/soc-linux/chapters/37.md), [38](../../../theory/soc-linux/chapters/38.md). Работы [05](../05-scatter-gather/README.md), [12](../12-linux-platform-driver/README.md).

Проверены первоисточники и fixtures на ПК; не выполнены сборка Vivado/Vitis/PetaLinux, kernel module, реальная DMA или аппаратная проверка reset. Следующий модуль: AMP на двух Cortex-A9 (Linux + standalone, разделение DDR/OCM и периферии, mailbox, барьеры и протокол ownership; без запуска непроверенного кода).
