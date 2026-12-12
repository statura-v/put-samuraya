# 12. Драйвер Linux с read и poll

[Все работы Zynq](../README.md) · [Карта платы](../../../theory/soc-linux/HARDWARE.md) · [Тестовые данные](fixtures/)

**Перед началом** · [Дерево устройств](../../../theory/soc-linux/chapters/24.md) · [Интерфейс драйвера](../../../theory/soc-linux/chapters/30.md) · [Обработка IRQ](../../../theory/soc-linux/chapters/32.md)

Сделайте устройство, из которого программа читает события. Продумайте, что получит ожидающий читатель, если устройство отключат.

## Первый опыт без платы

Разметьте по байтам запись `W04` из [таблицы форматов](fixtures/wire_cases.csv). Для каждого поля укажите ширину и порядок байтов. Затем выберите из [сценариев](fixtures/lifetime_cases.csv) один случай с открытым файлом и отметьте, кто ещё держит ссылку.

Сначала проверьте формат записи и сценарий отключения на бумаге. Затем переходите к реализации по разделу 6. Для аппаратной части нужны [прерывания](../03-axi-interrupts/README.md), дерево устройств и ядро для вашей платы.

### Три маленьких опыта до сборки ядра

1. В `W04` подпишите диапазоны байтов 0…7, 8…11 и 12…15. Сравните с `W05`. Если при восстановлении 64-битного номера теряется старшая половина, на малых номерах это было бы незаметно.
2. В `L05` нарисуйте один открытый файл и два дескриптора после `dup`. Сравните с `L04`, где программа пытается открыть устройство заново. Поля `refs_before` и `refs_after` считают ссылки драйвера на его объект, без учёта числа дескрипторов одного файла.
3. Разыграйте `L10`, затем `L18` для оставшегося дескриптора. После отключения ожидающий читатель должен проснуться. Последнее закрытие освобождает объект один раз без доступа к снятым регистрам. Если объект исчез ещё при отключении, покажите на рисунке, куда указывает открытый файл.

[Проверка таблиц](fixtures/check_fixtures.py) контролирует формат и переходы ссылок. Для проверки своего кода отдельно запишите возвращаемые значения, номер последней выданной записи и число обращений к регистрам. Сравните журнал с ожидаемыми событиями. О сроке жизни объекта см. [Linux kref](https://docs.kernel.org/core-api/kref.html).

**Для работы на плате** · RK-ZYNQ7100-F V1.0 с XC7Z100, Vivado, Vitis и PetaLinux 2023.2. Проверьте [паспорт своего стенда](../Z00-board.md). Результат с ПК и наблюдение на плате отмечайте отдельно.

## Совпадут ли байты интерфейса драйвера?

**Модель на ПК · L12.** В [practice.py](../practice.py) реализуйте только функцию `event_record(seq, count, cause)`.

Упакуйте событие из трёх беззнаковых чисел в `bytes` длиной 16 байтов без промежутков. Номер — 64 бита, счётчик и причина — по 32 бита. Все поля little-endian. При выходе за разрядность верните `None`. Здесь проверяется упаковка, допустимые причины определяет сам драйвер.

Начните с номера больше 2³². Распишите его по байтам и сравните со строкой W04. [Контракт чтения](../../../theory/soc-linux/chapters/30.md)

Из корня сборника запустите `python check.py L12`. До реализации ожидается `NotImplementedError`. Успех подтверждает расчёт модели. Следующие этапы проверяйте отдельно.

## 1. Как программа получает событие

У [учебного устройства](../../../theory/soc-linux/PROJECTS.md) уже есть [пример драйвера с sysfs](../../../theory/soc-linux/examples/lab_regs_driver.c). В этой работе у программы будет открытый файл устройства. Через него она читает события и ждёт новые.

Разберите два случая. В первом между вызовами `poll` и `read` приходит событие. Во втором устройство отключается, пока процесс ждёт. В обоих случаях запишите, кто разбудит процесс, что вернёт системный вызов и как долго нужны данные драйвера.

Для повторения доступны [привязка устройства](../../../theory/soc-linux/chapters/28.md), [интерфейс программы](../../../theory/soc-linux/chapters/30.md) и [обработка IRQ](../../../theory/soc-linux/chapters/32.md).

Предпосылки: [03](../03-axi-interrupts/README.md), C (указатели, структуры, const, возвращаемые значения, отрицательные errno), AXI4-Lite, работа с DT и UART. Если предыдущие задания не выполнены, сначала пройти контрольные точки RTL и bare-metal. В данной лабораторной нет DMA, внешних сетевых устройств или необходимости менять рабочий проект AD9361. Только отдельный Vivado/PetaLinux-проект, проверенная DDR и UART, запасная SD. Никаких записей в QSPI/eMMC и чужие регистры. Не загружать Linux со старой PL-конфигурацией и новым DTB. Не перепрограммировать PL на работающем ядре.

## 2. Аппаратный контракт: не смешивать версии

В этой работе `lab_regs` — учебный блок с одним источником прерывания. Его [базовый контракт](../../../theory/soc-linux/PROJECTS.md) уточнён в таблице ниже. Версия для опыта — `0x00010000`. Реализуйте этот вариант самостоятельно в отдельной сборке. В проверенном XSA навигационного проекта RK-ZYNQ7100-F такого блока нет. Базу и размер окна берите из своего XSA.

Если у вас уже есть [двухисточниковый блок 03](../03-axi-interrupts/README.md), используйте оттуда реализацию каналов AXI и подход к проверке IRQ. Для работы именно с двумя источниками нужен другой профиль драйвера, свой `compatible`, проверка фактической версии, карта со смещениями до `0x24` и маски A/B. Следующие тесты относятся к одноисточниковому варианту.

| Offset | Имя | Доступ и семантика |
|---|---|---|
| 0x00 | ID | RO 0x4c414231 |
| 0x04 | VERSION | RO 0x00010000 |
| 0x08 | COUNT | RO, количество аппаратных и программных событий modulo 2^32 |
| 0x0c | CONTROL | W1P bit0: одно программное событие |
| 0x10 | SCRATCH | RW, byte enables |
| 0x14 | IRQ_PENDING | W1C bit0, чтение не очищает |
| 0x18 | IRQ_ENABLE | RW bit0; reset=0 |
| 0x1c | GPIO_OUT | RW, не используем |

Уровень IRQ = pending & enable. Событие имеет приоритет над одновременным W1C; COUNT отражает кратность, в том числе два события (event_i и software trigger) на одном такте. Для первого опыта внешний источник держать неактивным, только CONTROL. Перед загрузкой ядра PL уже сконфигурирована, ACLK стабилен, reset снят. Если clock управляется Linux, описать его фактическим binding и удерживать включённым до освобождения IRQ и MMIO; если постоянный clock обеспечен BD, подтвердить это отдельно. ID не защищает от bus hang, когда slave отсутствует: до первого readl проверить соответствие XSA, bitstream и DTB. Некорректные адреса испытывать только в симуляции.

```
userspace: write(1) / read(event) / poll
        │ syscall → VFS → file_operations
        │       private_data → fd context → shared object (kref)
        │                                  │
        │                      state_lock / io_lock
        ▼                                  ▼
Cortex-A9 → M_AXI_GP0 → AXI4-Lite lab_regs (COUNT, W1C, ENABLE)
                                  │
                                  └─ IRQ_F2P → GIC → irqchip → lab ISR
                                                            │
                                         snapshot + sequence + wake_up
```

MMIO не является доступом к обычной памяти. `void __iomem *` хранит отображение регистров; `readl/writel` задают 32-битный доступ и архитектурный порядок. Не использовать `volatile uint32_t *` вместо них, не разыменовывать физический адрес. W1C подтверждается записью только обслуженного бита, не read-modify-write. Чтение безопасного регистра после записи помогает завершить posted write; не доказывает окончание произвольного внутреннего процесса. GIC EOI обслуживает irqchip ядра, вручную не трогать GIC из драйвера. Номер из `platform_get_irq()` — Linux IRQ, не индекс xlconcat.

## 3. Сверка версии Linux и инструментов

Референсный тег AMD linux-xlnx `xlnx_rebase_v6.1_LTS_2023.2`: в проверенном Makefile VERSION=6, PATCHLEVEL=1, SUBLEVEL=30. Это не результат `uname` на твоей плате. PetaLinux может использовать иной SRCREV, патчи и конфигурацию. Проверить локальный recipe и рабочее дерево ядра, `uname -r`, `.config`, `Module.symvers`, `modinfo -F vermagic`, используемую архитектуру (ARM 32-bit, не aarch64). На Linux 6.1 указанного тега `platform_driver` имеет `int (*remove)` и `void (*remove_new)`; для упражнения использовать `.remove_new` с void callback, если установленный заголовок это поддерживает, иначе реализовать адаптацию согласно точному типу `.remove`. Не копировать без адаптации пример main для Linux 6.12+.

Порядок в учебном проекте:

1. Vivado 2023.2: создать BD с PS7, verified board preset/DDR, M_AXI_GP0, interconnect, lab_regs, proc_sys_reset и xlconcat → IRQ_F2P. Проверить Design Validation, Address Editor, clocks, timing. ILA: IRQ, CONTROL write, pending/enable и подтверждение. Экспортировать XSA с bitstream, записать SHA256. Не подключать DMA/PHY в этом опыте.
2. Создать новый `petalinux-create -t project --template zynq --name zynq-lab12` в отдельном учебном каталоге (либо отдельный проверенный BSP-проект). Импортировать собственный XSA через `petalinux-config --get-hw-description` по UG1144, сверив help и путь. Настроить rootfs, UART, boot from SD в учебной конфигурации. Не менять текущий рабочий проект.
3. Проверить generated DT (в том числе `pl.dtsi`). Добавить/переопределить узел в `project-spec/meta-user/recipes-bsp/device-tree/files/system-user.dtsi`. Не создавать второй узел того же MMIO. Установить новый учебный compatible `training,lab-regs-events-v1`; не назначать его одновременно UIO или имеющемуся sysfs-драйверу. Проверить адрес, размер, parent clock и interrupt-parent. Пример ниже только для IRQ_F2P[0], GIC ID=61, DT SPI=29, level-high=4; для [8..15] другой диапазон (см. 03). Для фактического узла использовать свой parent label и ресурсы.

```dts
/* Фрагмент, только если сгенерированная метка и ресурсы проверены. */
&lab_regs_0 {
    compatible = "training,lab-regs-events-v1";
    status = "okay";
};
```

Не копируй `reg` с вымышленным адресом. Убедись, что parent `#address-cells` и `#size-cells` совпадают, а `ranges` корректно переводит адрес. После загрузки сравнить `dtc -I fs -O dts /sys/firmware/devicetree/base` (при наличии dtc), resource-файл своего platform device, `/proc/iomem`, `/proc/interrupts` и XSA. Linux hwirq и virq не путать.

4. `petalinux-create -t modules --name lab-events --enable`. В `project-spec/meta-user/recipes-modules/lab-events` изучить сгенерированный recipe/Makefile; добавить свои исходники и заголовки в `SRC_URI`, привести имя объекта в Kbuild в соответствие. `petalinux-config -c kernel`: проверить OF, MODULES, DEVTMPFS и IRQ; при доступности в отладочном профиле LOCKDEP, DEBUG_ATOMIC_SLEEP, KASAN/KCSAN согласно возможностям ARM32 и бюджету памяти (не обязательны). Убедиться, что rootfs включает модуль. `petalinux-build` либо `petalinux-build -c lab-events` для компонента; полноценная загрузочная конфигурация должна содержать согласованные артефакты. Сформировать BOOT.BIN по 01 на запасной SD, без команд записи носителя в этой методике.
5. Для внешней сборки: в каталоге модуля Kbuild `obj-m += lab_events.o`; собрать против *точного подготовленного дерева* ядра с конфигурацией/Module.symvers и правильным ARM toolchain: `make -C "$KDIR" M="$PWD" ARCH=arm CROSS_COMPILE="$CROSS_COMPILE" modules`. Переменные брать из окружения SDK/recipe, не угадывать prefix. `modules_prepare` недостаточно для генерации Module.symvers при CONFIG_MODVERSIONS. `readelf -h lab_events.ko`, `modinfo lab_events.ko`, сопоставить vermagic и зависимости. Не делать `insmod -f`. Для userspace программы использовать SDK целевого rootfs; не собирать её голым arm-none-eabi.
6. На тестовой системе через UART: `uname -a`, `cat /proc/interrupts`, `dmesg`, `ls /sys/bus/platform/devices`, `ls /sys/bus/platform/drivers`, затем установить только собственный модуль. До первой команды записать исходные COUNT/pending/irq_count и идентификаторы. При наличии чужого владельца остановиться, а не принудительно отвязывать его.

## 4. ABI между ядром и приложением

Создать `include/lab_events_uapi.h` с общим документированным wire-форматом, а не передавать адрес ядра. Основной режим: один открытый file object (dup/fork разделяют его), одна запись — один программный trigger, read — последнее подтверждённое IRQ-уведомление. Это **снимки, а не очередь всех событий**. Два уведомления до read могут объединиться, аппаратный COUNT и программный sequence имеют разный смысл. Не гарантируется согласованное по одному такту чтение COUNT и pending, если события идут параллельно. Для первого опыта один триггер за раз. Флаги file status (в том числе O_NONBLOCK) принадлежат общему file object, поэтому dup не создаёт независимый режим.

- Узел `/dev/lab-events`, dynamic minor через misc, права 0600 для учебного доступа; один экземпляр IP в основном опыте. При нескольких экземплярах дать уникальные имена и отдельно проверить lifetime имени. Никакого mmap и произвольной адресации, ioctl не требуется.
- `write`: ровно 4 байта little-endian 0x00000001. Иной размер/значение → -EINVAL, недоступная память → -EFAULT, корректный запрос после dead → -ENODEV. Сначала копировать и валидировать команду в локальную переменную, затем под io_lock проверить dead и выполнить writel. Для валидного write возвращать 4, не обещать, что IRQ уже доставлен. Нулевой размер write в учебном ABI отклоняется. Не использовать write как синхронное подтверждение.
- `read`: размер 0 → 0; размер 1–15 → -EINVAL; при размере >=16 вернуть ровно одну 16-байтовую запись (или errno). Нулевой read не меняет курсор даже на dead. Для O_NONBLOCK при занятости read_mutex другим read вернуть -EAGAIN через trylock; для блокирующего read использовать прерываемое взятие mutex и обработать его ошибку. Порядок при допустимом размере: dead → -ENODEV, новый снимок → данные, иначе nonblock → -EAGAIN, иначе ожидание. Если ожидание прервано сигналом, kernel callback возвращает код ожидания (обычно -ERESTARTSYS), userspace может получить EINTR или перезапуск syscall. Не путать ошибку с EOF.
- `poll`: сначала `poll_wait(file, &waitq, pt)`, затем проверка предиката под state_lock. При dead вернуть EPOLLERR | EPOLLHUP (приоритет над данными), при seq != cursor вернуть EPOLLIN | EPOLLRDNORM, иначе 0. Не держать read_mutex в poll: другой поток может спать в read. Не обещать, что poll-ready гарантирует успешный read при конкуренции.
- `.llseek = no_llseek`, `nonseekable_open` и `.owner = THIS_MODULE`. Открытие при active получает начальный cursor=текущий seq; старые события не выдаются новой сессии. Второе независимое open → -EBUSY. `dup` не вызывает повторный open; чтения с общего file сериализовать.

Wire-формат (смещения в байтах):

| Offset | Размер | Поле |
|---|---:|---|
| 0 | 8 | seq, unsigned little-endian, число обслуженных IRQ modulo 2^64 |
| 8 | 4 | count, unsigned little-endian, снимок аппаратного COUNT |
| 12 | 4 | cause, unsigned little-endian, для v1 bit0=1 |

### Как передать одну запись читателю

У записи ровно 16 байтов. Сверьте её с [таблицей примеров](fixtures/wire_cases.csv). Задайте поля фиксированной ширины `__le64` и `__le32` с преобразованием порядка байтов. Проверьте `sizeof` и `offsetof` при сборке или кодируйте байты явно. В приложении используйте `memcpy` в выровненные переменные, затем преобразуйте порядок байтов. Приведение произвольного указателя к `uint64_t *` может нарушить выравнивание.

1. Под `state_lock` проверьте состояние устройства. Если оно уже отключено, верните `-ENODEV`. Иначе сохраните копию `seq`, `count` и `cause`.
2. Освободите блокировку до `copy_to_user`. Эта функция возвращает число байтов, которые скопировать не удалось. При ненулевом результате верните `-EFAULT` и оставьте курсор прежним. Часть пользовательского буфера могла измениться.
3. Если копирование завершилось успешно, под `state_lock` запишите в курсор **номер из снимка**.

Предположим, вы скопировали событие 18. Пока шло копирование, пришло событие 19. Если записать в курсор текущий номер 19, следующее чтение его пропустит. В этой работе начатое до отключения чтение может завершиться по сохранённой копии в RAM. Следующее чтение после отключения вернёт `-ENODEV`.

## 5. Время жизни и порядок блокировок: основное упражнение

В старом примере sysfs callbacks завершаются при удалении группы. Открытый misc fd может жить после unbind: `.owner` удерживает код модуля, но не devm-объект. Поэтому состояние, используемое file_operations, **не выделять devm_kzalloc**. Выделить `kzalloc`, `kref_init` (одна ссылка привязки). В состоянии хранятся miscdevice, spinlock, mutex io_lock, wait queue, irq, base, dead, opened, snapshot. В отдельном fd context: указатель состояния, cursor, read_mutex. IRQ владеет временным доступом благодаря привязке до free_irq. devm используется для MMIO и при необходимости clock; после remove доступ к ним запрещён. Никаких dereference `pdev`, MMIO, clock, device logging через устаревший указатель из оставшегося fd. Destructor kref освобождает только обычную память, не обращается к железу. Один объект на bind, повторный bind создаёт другой.

| Механизм | Что защищает | Где нельзя держать |
|---|---|---|
| io_lock (mutex) | write/MMIO в process context и переход remove | ISR; ожидание события; misc_deregister |
| state_lock (spin_lock_irqsave в process context) | dead, opened, snapshot, cursor; сериализация ISR и выключения источника | copy_*_user, mutex, sleep, free_irq |
| read_mutex (per file) | сериализация read, включая ожидание и копирование | poll, remove, ISR |
| kref | память общего объекта | не заменяет блокировки или проверку dead |

Правило: io_lock → state_lock; read_mutex → state_lock; не брать io_lock из state_lock; read_mutex не нужен remove. ISR берёт state_lock (подходящий irqsave вариант), проверяет dead, читает pending, подтверждает обслуженный bit0, выполняет readback, читает COUNT, обновляет snapshot и seq, освобождает lock, затем wake_up_interruptible. Если своей причины нет — IRQ_NONE. Это короткий критический участок над подтверждённым, тактируемым IP. Никаких printf, копирования userspace, ожидания или выделения GFP_KERNEL в hard IRQ. Не отключать IRQ на GIC вручную. В обычной конфигурации Linux этот протокол предполагает hard IRQ; при PREEMPT_RT сверить контекст/тип lock отдельно.

Предикат ожидания: `dead || seq != cursor`; прочитать оба значения под state_lock через небольшую функцию (либо иной доказанный механизм атомарности). На ARM32 голое чтение u64 может быть разорвано; `volatile` и READ_ONCE сами по себе не превращают произвольный u64 в атомарный протокол. `wait_event_interruptible` проверяет предикат с регистрацией ожидания и повторными проверками; не делать «проверил → произвольно уснул». Не держать spinlock при вызове wait_event. Возврат из ожидания не даёт владение снимком, снова взять state_lock.

### Последовательность probe/open/remove (проектирование, не готовый код)

**Probe.** Получить ресурс, проверить размер >=0x20, выравнивание 4, clock/reset и живой DT. Отобразить devm_ioremap_resource. Прочитать ID и VERSION до любой записи. Получить IRQ через platform_get_irq, вернуть отрицательную ошибку, включая -EPROBE_DEFER. Инициализировать все lock, waitq, kref, snapshot и dead=false. Установить enable=0, W1C bit0 и readback. Зарегистрировать отдельную линию `request_irq` (не shared), не devm_request_irq в этом варианте; учесть возможность вызова ISR сразу после регистрации. Разрешить источник после готовности состояния. `platform_set_drvdata`, затем `misc_register` последним, чтобы open не увидел полуготовый объект. Если регистрация misc не удалась, остановить источник, дождаться/освободить IRQ через free_irq с тем же cookie, очистить drvdata и снять ссылку привязки. Все ветви ошибок до request_irq не вызывают free_irq; до идентификации IP не пишут в него. `dev_err_probe` сохраняет полезные errno. Не считать ресурс доступным только из-за совпадения имени.

**Open.** В проверенном linux-xlnx `misc_open` передаёт `file->private_data = miscdevice` и вызывает custom open под `misc_mtx`. Через `container_of` получить общий объект; выделить fd context; под state_lock проверить dead/opened, взять kref, установить opened, запомнить cursor. При ошибке освободить fd context и, если нужно, откатить ссылку/флаг. После успеха заменить `file->private_data`. Не вызывать `misc_deregister` из open. `container_of` требует точного типа и правильного member, а не арифметики по случайному указателю.

**Remove.** Под io_lock и state_lock запретить новые аппаратные операции (dead=true), погасить IRQ в IP, W1C и readback. Освободить оба lock. Разбудить wait queue. Вызвать `misc_deregister` вне этих lock: он берёт `misc_mtx`, который удерживает одновременно выполняющийся misc_open. После deregister новые opens старого объекта не допускаются, существующие fd сохраняются. Затем `free_irq(irq, cookie)` дожидается работающих обработчиков, не держать state_lock/io_lock при вызове. Удалить drvdata, снять bind reference через kref_put. Devres освобождает clock/MMIO после выхода из remove. Деструктор может выполниться здесь или при последнем release; никогда не при наличии живого fd. Перед снятием PL отдельно требуется согласованный shutdown всей системы; unbind не разрешает перепрограммировать произвольные другие IP.

**Release.** Под state_lock сбросить opened, отпустить lock, освободить fd context и снять его ссылку. Не читать MMIO. Close в одном потоке не гарантирует отмену блокирующего read в другом: syscall может удерживать ссылку на file. Пробуждение при dead — отдельная обязанность драйвера. Старый fd после rebind не должен получить данные нового экземпляра. Новое имя /dev может быть тем же, но file object другой.

Нарисуй граф владения для четырёх случаев: probe failure, bind→open→close→unbind, bind→open→unbind→close, bind→open→unbind→rebind→close старого fd. Пройдись по `fixtures/lifetime_cases.csv`: refs_before/after обозначают ссылки kref старого объекта на устойчивых границах выбранного действия, не количество VFS file references. В строках отказа probe объект уже выделен, если не оговорено обратное. Отдельно докажи отсутствие инверсии `misc_mtx`/state_lock: deregister вызывается без lock, с которым open может конкурировать. Справочный [исходник misc.c](https://github.com/Xilinx/linux-xlnx/blob/xlnx_rebase_v6.1_LTS_2023.2/drivers/char/misc.c) проверен для выбранного тега; не полагаться на внутренние детали при смене версии.

## 6. Самостоятельная реализация: этапы и контрольные точки

Создай собственные `src/lab_events.c`, `src/Makefile`/Kbuild, `include/lab_events_uapi.h`, `userspace/lab_test.c`, `tests/`. В репозиторий не добавляй сборочные .ko, bitstream, ELF, BOOT.BIN. Функции спроектируй сам: `lab_probe`, `lab_remove`, `lab_open`, `lab_release`, `lab_read`, `lab_write`, `lab_poll`, `lab_irq`, `lab_has_event`, `lab_destroy`. Имена учебные, не API AMD. В kernel space не использовать libc, malloc, stdio; в userspace не включать внутренние kernel headers вместо UAPI.

Этап A: DT match и probe/remove без публикации файла. Одна строка в dmesg с ID/version, resource size и IRQ. Проверка несовпадающей VERSION должна отвергать устройство до записи. Ошибочные размеры/адреса — host/mock, не реально повреждённый DT на плате.

Этап B: IRQ и снимки. Только тестовые программные события через проверенную временную тестовую точку своего драйвера, которую затем убрать. Связать ILA (CONTROL → pending → IRQ → W1C) и `/proc/interrupts`. Не подменять драйвер записью /dev/mem в тот же IP.

Этап C: misc и ABI. userspace тест: `open` с O_NONBLOCK, `read` до события → EAGAIN; `poll` с тайм-аутом → 0; `write` 4 байта, `poll` → readable, `read` 16 байт, decode/compare; затем read → EAGAIN. Потом blocking mode в отдельном потоке с общей file reference, другой поток выполняет write. Принимать только собственный одноразовый триггер в основном тесте. Проверить EBUSY, неправильный размер, значения и invalid userspace pointer через контролируемый тест (системный вызов; не разыменовывать invalid pointer в приложении).

Этап D: снять привязку через sysfs unbind **только своего устройства**. На UART проверить имя устройства как ссылку внутри `/sys/bus/platform/drivers/lab-events/`, фактическое имя драйвера выбрать в коде; значение DEVICE_ID взять из этого каталога и сверить с DT. Команду выполнить вручную после проверки, в root shell учебного стенда:

```sh
# Не исполнять без проверенного DRIVER_DIR и DEVICE_ID.
# Проверить, что ссылка ведёт именно к своему lab_regs, а не к рабочей периферии.
test -L "$DRIVER_DIR/$DEVICE_ID" && printf '%s\n' "$DEVICE_ID" > "$DRIVER_DIR/unbind"
```

Перед отвязкой один поток ждёт read, другой poll на том же fd; после отвязки ожидания завершаются, старый fd даёт ENODEV, poll — ERR/HUP. Сохранить fd, привязать тот же учебный IP обратно (`bind` у того же драйвера после проверки), открыть новый fd, выполнить один trigger; старый fd остаётся dead. Закрыть оба, отвязать свой драйвер. Проверить, что выгрузка модуля при открытом fd не допускается, не использовать force. Не менять PL при выполнении опыта. Для каждого теста фиксировать дедлайн (например 2 с для ожидания в приложении — учебная настройка, не норматив задержки IRQ), а при зависании остановиться, сохранить журнал; не зацикливать unbind и не пытаться лечить зависание принудительной записью GIC.

## 7. Тесты, расчёты и диагностика

В fixtures: `wire_cases.csv` — эталон little-endian; `lifetime_cases.csv` — контракты interleaving; `measurements_template.csv` — незаполненная таблица. `check_fixtures.py` — проверка структуры эталонов на ПК, не тест драйвера. Для самостоятельного host-теста реализовать encoder/decoder и абстракцию состояния без kernel headers; компилировать с `-std=c11 -Wall -Wextra -Wpedantic` и при возможности sanitizers. Затем сравнить с ABI реального драйвера. Mock не подтверждает корректность блокировок, IRQ и MMIO.

Контрольная формула: delta_count = (uint32_t)(end_count - start_count); delta_seq = (uint64_t)(end_seq - start_seq). Разность корректна modulo 2^N; не различает полный оборот. Для одиночных последовательных trigger при подтверждении каждого: ожидаются delta_count=delta_seq=N и N успешных reads. При burst событий до W1C delta_count может превышать delta_seq. При двух ISR до единственного read cursor догоняет последний seq, промежуточный снимок отсутствует; gap в seq обозначает пропущенные уведомления, не число потерянных отсчётов. Для измерения задержки взять общий PL счётчик/ILA от события до W1C и отдельно userspace `clock_gettime(CLOCK_MONOTONIC, ...)` от write до готового read. Это разные интервалы: второй включает syscall, IRQ, scheduler, copy, возможное ожидание. Если sample clock 100 МГц и разность 2500 тактов, интервал 25 мкс (пример расчёта, не измерение).

| Наблюдение | Проверить |
|---|---|
| probe не вызван | compatible, status, module alias, platform device, текущий владелец, deferred probe |
| invalid module format | uname -r, vermagic, ARCH, CONFIG_MODVERSIONS, Module.symvers, подпись, dmesg |
| зависание при первом readl | согласованность XSA/bitstream/DT, clock/reset, адрес и interconnect; не продолжать MMIO |
| COUNT растёт, IRQ нет | pending/enable, xlconcat, тип active-high level, hwirq/virq, /proc/interrupts, ILA |
| IRQ storm | не снято условие W1C, неверная маска, источник не остановлен, тип IRQ; отключить через штатный путь своего драйвера |
| poll готов, read EAGAIN | конкурирующий reader, повторная проверка предиката; не считать автоматически ошибкой |
| read не проснулся после unbind | dead-предикат, wakeup, порядок lock, отсутствие lock у remove на ожидающем read |
| oops после unbind | devm state при открытом fd, лишнее MMIO, premature kref_put, free_irq ordering |
| дедлок remove | держится state_lock при free_irq; io/state lock при misc_deregister; ожидание read_mutex |
| счётчики не совпадают | W1C coalescing, wrap, разные моменты снимка, IRQ другой причины |

## 8. Три уровня подсказок

**1 — направление.** Отдели ресурс ядра от памяти, живущей до последнего fd. Определи один предикат, который применяют read и poll. Доказательство begin/end для каждого объекта сделай до написания probe.

**2 — механизм.** Привязка держит ссылку kref; open добавляет, release снимает. У read есть локальный snapshot. IRQ только публикует его и будит; remove сначала запрещает MMIO, затем ждёт IRQ. Сравни очередность mutex в `misc_open` и `misc_deregister` по точному исходнику.

**3 — точки проверки.** Перехвати IRQ между снимком и copy_to_user, во время copy, между poll_wait и проверкой. Перехвати unbind до open-check и после snapshot. Для каждого случая запиши, какие lock и ссылки живы, какой cursor после read, допустим ли MMIO, какой errno ожидается. Не исправляй гонку удержанием spinlock во время копирования. Используй таблицу lifetime_cases, но реализуй сами тесты.

## 9. Вопросы на защиту и критерии приёмки

1. Почему `devm_ioremap_resource` удобен, а `devm_kzalloc` общего объекта опасен при открытом fd?
2. Почему `.owner` и kref решают разные задачи? Кто держит ссылку, пока misc_open ещё не завершился?
3. Как DT SPI 29 превращается в IRQ от platform_get_irq? Где выполняется EOI?
4. Чем IRQ_PENDING отличается от COUNT и seq? Почему чтение с AND/OR и запись W1C рискованны?
5. Почему u64 seq на Cortex-A9 нельзя читать без дисциплины синхронизации? Почему copy_to_user не под spinlock?
6. Как избежать lost wakeup и что происходит при сигнале? Что значит остаток от copy_to_user?
7. Почему после unbind старый fd не может получить события нового bind? Почему принудительное rmmod не тест?
8. Что отличает ARM Linux EABI от standalone? Где ELF relocation модуля и почему нельзя использовать произвольный .ko другой сборки?

Приёмка: собственные исходники и Kbuild, хеш XSA/DTB и версия ядра; один подтверждённый register map; журнал probe/remove и отрицательного теста версии (без опасного MMIO); ILA одного IRQ с W1C; 100 последовательных событий с delta_count=delta_seq=100 и 100 корректными записями при ожидании каждого; тест объединения событий без ложного обещания доставки всех; все wire- и lifetime-сценарии с фактическим выводом; ожидание read/poll после unbind и старый fd после rebind; отсутствие oops/storm/предупреждений lockdep там, где он доступен. Тесты гонок повторять под контролем времени и только после одиночных опытов. Ни один критерий аппаратно не отмечен выполненным. Следующий этап: Linux DMAEngine client и DMA Mapping API, владение буфером/отмена операции, без прямого программирования регистров уже занятого DMA.

## 10. Источники и пределы проверки

- AMD [UG1144 2023.2 — Adding Custom Modules](https://docs.amd.com/r/2023.2-English/ug1144-petalinux-tools-reference-guide/Adding-Custom-Modules), [Creating an Empty Project](https://docs.amd.com/r/2023.2-English/ug1144-petalinux-tools-reference-guide/Creating-an-Empty-Project); [UG585](https://docs.amd.com/r/en-US/ug585-zynq-7000-SoC-TRM), IRQ mapping — предыдущая работа 03.
- AMD linux-xlnx, точный тег [xlnx_rebase_v6.1_LTS_2023.2](https://github.com/Xilinx/linux-xlnx/tree/xlnx_rebase_v6.1_LTS_2023.2): [Makefile](https://github.com/Xilinx/linux-xlnx/blob/xlnx_rebase_v6.1_LTS_2023.2/Makefile), [platform_device.h](https://github.com/Xilinx/linux-xlnx/blob/xlnx_rebase_v6.1_LTS_2023.2/include/linux/platform_device.h), [misc.c](https://github.com/Xilinx/linux-xlnx/blob/xlnx_rebase_v6.1_LTS_2023.2/drivers/char/misc.c), [kref.h](https://github.com/Xilinx/linux-xlnx/blob/xlnx_rebase_v6.1_LTS_2023.2/include/linux/kref.h), [arm,gic.yaml](https://github.com/Xilinx/linux-xlnx/blob/xlnx_rebase_v6.1_LTS_2023.2/Documentation/devicetree/bindings/interrupt-controller/arm,gic.yaml). Эти пять файлов проверены по исходникам, включая misc_mtx и remove_new. Локальный BSP ещё не получен.
- Linux 6.1 [misc devices](https://docs.kernel.org/6.1/driver-api/misc_devices.html), [kref](https://docs.kernel.org/6.1/core-api/kref.html), [Generic IRQ](https://docs.kernel.org/6.1/core-api/genericirq.html), [Device I/O](https://docs.kernel.org/6.1/driver-api/device-io.html), [Kbuild external modules](https://docs.kernel.org/6.1/kbuild/modules.html). Справочные ссылки на разделы; конкретные реализации сверять с локальной сборкой.
Проверку на целевой плате и испытания при одновременных обращениях нужно выполнить на своём стенде.
