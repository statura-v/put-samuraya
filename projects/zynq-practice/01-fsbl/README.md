# 01. Запуск Zynq-7000 и первый загрузчик FSBL

[Все работы Zynq](../README.md) · [Карта платы](../../../theory/soc-linux/HARDWARE.md)

**Перед началом** · [Путь от BootROM до Linux](../../../theory/soc-linux/chapters/04.md) · [Как читать ELF](../../../theory/soc-linux/chapters/42.md) · [Как локализовать сбой](../../../theory/soc-linux/chapters/45.md)

Проследите, как управление переходит от заводской программы к вашему приложению. FSBL — первый загрузчик, который вы собираете для своей платы.

## Первый опыт без платы

Нарисуйте четыре прямоугольника — BootROM, FSBL, память DDR и приложение. Под каждым напишите, что он делает до появления первой строки в терминале. Проверьте себя по [главе о запуске Zynq](../../../theory/soc-linux/chapters/04.md).

Сначала найдите, где лежат код и стек FSBL до запуска DDR. После этого переходите к сборке в разделах 3–7. Настройки UART, памяти и выводов берите только из проекта своей платы.

### Как проверить себя по журналу

1. Представьте два учебных журнала. В первом есть метки `FSBL start` и `before handoff`, во втором за ними идёт ещё `app start`. Это условные метки ваших программ. Штатный загрузчик может ничего не напечатать.
2. Для каждой строки укажите, какой ELF мог её вывести и где в этот момент должны лежать его код и стек. Метка перед передачей управления подтверждает достижение этой точки. Запуск приложения подтверждает его собственная метка.
3. Если пропала только последняя строка, сначала сверьте точку входа приложения, его размещение в DDR и настройки вывода. Если пропали все, начните с источника загрузки и UART. Для проверки на ПК сохраните обе таблицы с предположениями.

На схеме RK-ZYNQ7100-F V1.0 проследите UART от MIO 14 и 15 на листе 2 до USB-моста на листе 12. В [проверенном экспорте](../../../theory/soc-linux/HARDWARE.md) включён UART0. Для первого запуска с карты нужен SD0 на MIO 40…45. Встроенная [eMMC на SD1](../14-emmc/README.md) в этом опыте не участвует.

**Для работы на плате** · RK-ZYNQ7100-F V1.0 с XC7Z100, Vivado и Vitis 2023.2. Проверьте [паспорт своего стенда](../Z00-board.md). Результат с ПК и наблюдение на плате отмечайте отдельно.

## Поместится ли сегмент до запуска DDR?

**Модель на ПК · L01.** В [practice.py](../practice.py) реализуйте только функцию `fits_ocm(start, file_size, mem_size)`.

Для учебного размещения из linker script ниже верните `True`, если `0 ≤ file_size ≤ mem_size`, размер в RAM положительный и весь сегмент от `start` лежит в одном из двух разрешённых полуинтервалов `[0, 0x30000)` или `[0xFFFF0000, 0xFFFFFE00)`. Иначе верните `False`. Размеры в байтах. Других занятых участков в модели нет.

Сравните сегменты с одинаковыми байтами в файле и разным размером в памяти. Область обнуления тоже занимает RAM. [Поля ELF](../../../theory/soc-linux/chapters/42.md)

Из корня сборника запустите `python check.py L01`. До реализации ожидается `NotImplementedError`. Успех подтверждает расчёт модели. Следующие этапы проверяйте отдельно.

## 1. Архитектура

При выбранной загрузке с SD BootROM переносит первый раздел образа в память OCM. Оттуда запускается FSBL. Он настраивает процессорную часть и внешнюю память, при необходимости загружает конфигурацию PL через PCAP и передаёт управление следующей программе.

| Файл или инструмент | Что в нём искать |
|---|---|
| XSA | Конфигурацию аппаратуры из Vivado |
| BSP | Код поддержки выбранной платы |
| ELF | Программу, её точку входа и расположение сегментов |
| BIF | Список разделов в порядке упаковки |
| Bootgen | Команду, которая создаёт образ BOOT.BIN по описанию BIF |

В исходниках AMD версии xilinx_v2023.2 штатный linker script выделяет области 0x00000000 длиной 0x30000 и 0xFFFF0000 длиной 0xFE00. Физически OCM составляет 256 КиБ. Доступный бюджет программы определяется картой размещения, резервами, стеком и heap; нельзя считать области единым непрерывным диапазоном.

## 2. Безопасный стенд

- Отдельный проект или копия подтверждённой аппаратной платформы. Не изменять рабочий AD9361.
- Запасная SD с FAT32, UART, желательно JTAG. Проверить схему и boot mode. Сохранить исходный BOOT.BIN и контрольные суммы вне учебной SD. Не программировать QSPI/eMMC.
- Vivado и Vitis 2023.2. Проверить расположение установленного settings64.sh и загрузить его; затем выполнить `command -v xsct bootgen arm-none-eabi-readelf`.
- Создать каталог `fsbl-lab` с подкаталогами `hw`, `workspace`, `image`, `evidence`. В hw хранить свой XSA, а при необходимости соответствующий .bit. Workspace и двоичные образы не коммитить.

## 3. Экспорт аппаратной платформы

В Vivado открыть проверенный Block Design с ZYNQ7 Processing System. Сверить DDR, MIO, UART, SD и PLL с платой. Для первого опыта PL не обязательна. Если нужен PL, выполнить Validate Design, генерацию output products и bitstream. File → Export → Export Hardware; Include bitstream при необходимости. Сохранить `hw/system.xsa`. Записать версию Vivado и `sha256sum hw/system.xsa`. При изменении PS заново экспортировать платформу и пересобрать FSBL. Старая конфигурация ps7_init может быть несовместимой.

## 4. Сборка FSBL в Vitis Classic

Создать workspace, Application Project с аппаратной платформой из XSA, standalone, процессором ps7_cortexa9_0 и шаблоном Zynq FSBL (не Zynq MP FSBL). Если платформа уже генерирует fsbl.elf, он годится как эталон. Для редактирования создать отдельный проект, проверить BSP и фактические исходники. Build Application/System Project в зависимости от структуры workspace.

Вариант XSCT (Classic; проверить help app create и app listtemplates в установленном инструменте):

```tcl
set root [pwd]
setws [file join $root workspace]
app create -name lab_fsbl -hw [file join $root hw system.xsa] -proc ps7_cortexa9_0 -os standalone -template {Zynq FSBL}
app build -name lab_fsbl
```

Запускать xsct из fsbl-lab. Если автоматически созданная платформа уже существует, выбрать её и подходящий домен, не создавать второй с тем же именем. Unified IDE отличается от Classic. При несовпадении команд использовать GUI и зафиксировать действительные шаги.

Создать отдельное standalone Hello World для того же процессора и XSA, с размещением исполняемых секций в DDR. Самостоятельно добавить уникальную строку UART, например LAB_APP: entered. Не использовать OCM FSBL для приложения.

```bash
find workspace -type f \( -name '*.elf' -o -name '*.map' -o -name 'lscript.ld' -o -name 'ps7_init.c' -o -name 'xparameters.h' \)
```

Выбрать нужные результаты и скопировать в image/fsbl.elf и image/app.elf. Это локальные имена, а не гарантированные пути Vitis. Убедиться, что FSBL взят именно из изменяемого проекта.

## 5. Чтение исходников

```bash
git clone --branch xilinx_v2023.2 --depth 1 https://github.com/Xilinx/embeddedsw.git
git -C embeddedsw rev-parse HEAD
cd embeddedsw/lib/sw_apps/zynq_fsbl/src
grep -nE 'ps7_init|LoadBootImage|FsblHandoff|FsblHook' main.c image_mover.c fsbl_hooks.c
grep -nE 'FSBL_DEBUG|DEBUG_GENERAL|DEBUG_INFO' fsbl_debug.h
```

Не заменять сгенерированный проект этим каталогом вслепую: BSP и ps7_init зависят от аппаратной конфигурации.

| Исходник | Что проследить |
|---|---|
| main.c | main, ps7_init, выбор загрузочного устройства, LoadBootImage, FsblHandoff |
| image_mover.c | чтение и обработка разделов, hooks bitstream |
| fsbl_hooks.c | FsblHookBeforeBitstreamDload, FsblHookAfterBitstreamDload, FsblHookBeforeHandoff, FsblHookFallback |
| fsbl_debug.h | FSBL_DEBUG и FSBL_DEBUG_INFO |
| lscript.ld | секции, OCM, heap, stack |
| ps7_init.c (генерируемый) | порядок настройки PS |

Задание: нарисовать граф вызовов от main до handoff, включая ветви ошибок. Найти, когда выполняются hooks bitstream, когда включаются интерфейсы PS/PL и когда освобождаются сбросы PL. Не обращаться к AXI IP до готовности этих интерфейсов, тактов и сбросов.

## 6. Проверка ELF

Из image выполнить:

```bash
arm-none-eabi-readelf -h -l -S fsbl.elf
arm-none-eabi-size -A fsbl.elf
arm-none-eabi-objdump -h fsbl.elf
arm-none-eabi-readelf -h -l app.elf
```

Если префикс инструментов иной, выбрать ARM bare-metal toolchain Vitis. В отчёте указать точку входа, PT_LOAD (p_paddr, p_vaddr, p_filesz, p_memsz), секции .text/.rodata/.data/.bss и стек/heap из linker script/map. Проверить диапазоны, выравнивание, резервирование и отсутствие перекрытия. Размер ELF на диске не равен занимаемой памяти. .bss и стек не обязаны содержать файловые данные. Нарисовать адресную карту и объяснить различие VMA/LMA.

## 7. BOOT.BIN

В каталоге image создать boot.bif для первого опыта без PL:

```text
the_ROM_image:
{
    [bootloader] fsbl.elf
    app.elf
}
```

Для второго опыта между fsbl.elf и app.elf добавить соответствующий system.bit. Затем из image:

```bash
bootgen -arch zynq -image boot.bif -o BOOT.BIN -w on
sha256sum fsbl.elf app.elf boot.bif BOOT.BIN
```

-w on разрешает перезапись выходного файла, а не носителя. Скопировать BOOT.BIN в корень FAT-раздела запасной SD, штатно извлечь носитель. На обесточенной плате выставить подтверждённый SD boot, подключить UART, включить питание. Скорость 115200 8N1 использовать только при соответствующей конфигурации BSP. Сохранить полный лог и повторить холодный старт. JTAG-запуск не доказывает правильность пути загрузки BootROM с SD.

## 8. Самостоятельная модификация

1. Добавить FSBL_DEBUG_INFO в настройки компилятора своего FSBL; проверить fsbl_debug.h и реальные параметры сборки. Сравнить лог эталона и debug-версии.
2. Найти место после успешного ps7_init, когда UART готов. Добавить свою диагностическую метку.
3. В fsbl_hooks.c самостоятельно добавить различимые сообщения до/после bitstream и перед handoff. Не менять штатные возвраты статусов или политику fallback.
4. Сравнить BOOT.BIN без PL и с PL. Проверить по исходникам, почему некоторые hooks отсутствуют в первом случае.
5. При наличии отдельного учебного AXI GPIO проверить адрес, такты, сброс и готовность PS/PL; реализовать метку перед handoff. Рабочие регистры AD9361 не трогать.
6. Повторить анализ ELF, bootgen и холодную загрузку. Зафиксировать diff, логи и возможность возврата к эталону.

Подсказки: (1) найти существующие fsbl_printf; (2) сопоставить условную компиляцию fsbl_debug.h с вызовами hooks; (3) breakpoint после ps7_init, проверить Status, PC, SP. Готовый патч намеренно не предоставляется.

## 9. Диагностика

| Симптом | Что проверить |
|---|---|
| UART молчит | питание, boot mode, SD/FAT, BOOT.BIN, MIO/baud, debug; при необходимости JTAG PC |
| PS7_INIT/DDR error | соответствие XSA, ревизии платы, DDR/PLL, ps7_init |
| PCAP/bitstream error | принадлежность .bit данному XSA, порядок разделов, состояние PCAP |
| handoff есть, приложение молчит | entry point, linker script, DDR, состояние UART |
| FSBL не линкуется после изменения | map, секции, стек/heap и границы OCM; не расширять память произвольно |
| AXI зависает | clock, reset, level shifters, адрес, доступность slave |

Безопасный отрицательный тест: убрать BOOT.BIN только с запасной SD (сохранив копию), записать поведение, вернуть образ. Не отключать DDR clocks и не записывать неизвестные MMIO-регистры.

## 10. Переход к Ethernet в FSBL

После самостоятельного приложения в DDR можно изучить [PHY и MDIO](../07-ethernet-phy-mdio/README.md). На этой ревизии для первого сетевого опыта подходит встроенный GEM0 и PHY U18. У второго разъёма свой PHY U19 в PL. Для него нужны отдельные логика MAC, такты и сбросы. Сетевой код для завершения работы 01 не требуется.

Сетевую часть удобно вынести в отдельный опыт. Проверьте [связь с PHY](../07-ethernet-phy-mdio/README.md), затем [обмен по UDP](../08-ps-gem-lwip-raw/README.md). До приёма файла [сравните расход OCM и DDR](../10-network-stage-memory/README.md). Так можно обосновать, где разместить сетевой код.

В [работе по TFTP](../11-tftp-ddr/README.md) принимайте только тестовые данные в выделенную область DDR. Проверьте длину и содержимое. Контрольная сумма позволяет заметить повреждение, но не подтверждает источник файла. Содержимое не исполняйте. Настройки защиты загрузки и flash оставьте без изменений.

## 11. Приёмка

- [ ] Версии инструментов, SHA XSA и commit исходников записаны.
- [ ] Два ELF проанализированы; диапазоны загрузки не перекрываются.
- [ ] Эталонный и изменённый BOOT.BIN проверены с запасной SD, UART-логи сохранены.
- [ ] Объяснены hooks с PL и без PL, порядок ps7_init и handoff.
- [ ] Объяснены секции, стек, heap, бюджет OCM и различие XSA/BSP/ELF/BIF.
- [ ] Есть diff своей реализации и порядок возврата к эталону.
- [ ] Предложена архитектура следующего опыта с Ethernet без предположений о распиновке.

Самопроверка: где работает FSBL до инициализации DDR? Кто копирует второй ELF? Что произойдёт при перекрытии сегментов приложения и FSBL? Чем JTAG отличается от холодного старта? Когда AXI IP становится доступен? Как доказать, что в BOOT.BIN попал изменённый FSBL? Почему увеличение printf влияет на бюджет OCM?

## Источники

- AMD UG585, Zynq-7000 TRM: https://docs.amd.com/r/en-US/ug585-zynq-7000-SoC-TRM
- AMD UG1400, Vitis Embedded Software Development, выпуск 2023.2; разделы XSCT, Application Projects, Bootable Image.
- AMD UG1283, Bootgen User Guide, выпуск 2023.2; формат BIF.
- Исходники AMD FSBL версии xilinx_v2023.2: https://github.com/Xilinx/embeddedsw/tree/xilinx_v2023.2/lib/sw_apps/zynq_fsbl/src
- main.c: https://github.com/Xilinx/embeddedsw/blob/xilinx_v2023.2/lib/sw_apps/zynq_fsbl/src/main.c
- fsbl_hooks.c: https://github.com/Xilinx/embeddedsw/blob/xilinx_v2023.2/lib/sw_apps/zynq_fsbl/src/fsbl_hooks.c
- lscript.ld: https://github.com/Xilinx/embeddedsw/blob/xilinx_v2023.2/lib/sw_apps/zynq_fsbl/src/lscript.ld

Статус: подготовленная методика, не отчёт о выполненной лабораторной. Физическая загрузка и сборка Vitis на стенде не проводились.

## Старт и передача управления по исходникам

Не ограничивайся сборкой из шаблона. В отдельной копии `embeddedsw` на теге `xilinx_v2023.2` открой `lib/sw_apps/zynq_fsbl/src/main.c`, `image_mover.c`, `fsbl_hooks.c`, `fsbl_debug.h`, `lscript.ld`. В исходниках проверены `ps7_init()`, `LoadBootImage()`, `FsblHandoff()`, `FsblHookBeforeBitstreamDload()`, `FsblHookAfterBitstreamDload()`, `FsblHookBeforeHandoff()`, `FsblHookFallback()` и макросы `FSBL_DEBUG`, `FSBL_DEBUG_INFO`.

| Контрольная точка | Что найти самостоятельно | Что записать в журнал |
|---|---|---|
| Старт до `main()` | Entry point своего ELF, startup из BSP, начальное значение SP | Адрес entry, имя символа, диапазон стека |
| `ps7_init()` | Вызов, результат и ветвь ошибки | Статус, порядок настройки PS, готовность DDR/UART |
| `LoadBootImage()` | Обработку разделов и условия вызова bitstream hooks | Граф вызовов и различия образа с PL и без PL |
| `FsblHandoff()` | Включение интерфейсов PS–PL и вызов handoff hook | Когда безопасно обращаться к своему AXI slave |
| Передача управления | Фактический адрес приложения и переход | Сопоставление с ELF, PC и UART-логом |

В исходниках linker script объявлены области длиной `0x30000` и `0xFE00`; сумма равна 261632 байтам (255,5 КиБ), но это не свободная память. Отдельно учти размещение сегментов, резервирование, выравнивание и стек. Не пытайся расширить области для устранения ошибки линковки. Сравни карту до и после добавления одной метки и объясни разницу в размере секций. Успех фиксируй только после реального прогона на запасной SD.

Исходники для сверки: [main.c](https://github.com/Xilinx/embeddedsw/blob/xilinx_v2023.2/lib/sw_apps/zynq_fsbl/src/main.c), [image_mover.c](https://github.com/Xilinx/embeddedsw/blob/xilinx_v2023.2/lib/sw_apps/zynq_fsbl/src/image_mover.c), [fsbl_hooks.c](https://github.com/Xilinx/embeddedsw/blob/xilinx_v2023.2/lib/sw_apps/zynq_fsbl/src/fsbl_hooks.c), [lscript.ld](https://github.com/Xilinx/embeddedsw/blob/xilinx_v2023.2/lib/sw_apps/zynq_fsbl/src/lscript.ld).
