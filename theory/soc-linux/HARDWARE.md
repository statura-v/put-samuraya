# Адресная карта TZT Zynq-7100 и AD9361

Проверенный экспорт Vivado — E:\Projects\FPGA_SDR\rk7100-qt-nav\hardware\rtl\nav-modular\exports\design_1_top.xsa, член design_1.hwh. SHA-256 — aa5dd32dfc44cf8999c3730d1f06bd60cb276b3b7a2afeb6746f5906865d0391. HWH описывает 7z100, ffg900, speed grade -2. Для работающей платы дополнительно установи, какую ревизию bitstream загрузили.

| Экземпляр | База в заметке | Проверенный диапазон nav-modular, включительно | Назначение |
|---|---:|---|---|
| axi_gpio_0 | 0x41200000 | 0x41200000–0x4120007F | Два канала, фиксированные выходы. Назначение каждой линии смотри в BD и XDC. |
| axi_ad9361_0 | 0x43C00000 | 0x43C00000–0x43C0FFFF | Регистры цифрового интерфейсного ядра в PL. Для самого радиочипа предусмотрена SPI. |
| axi_ad9361_adc_dma | 0x7C400000 | 0x43C10000–0x43C1FFFF | Управление RX через GP0. Мастера записи данных и SG входят в interconnect_0, затем S_AXI_HP0. |
| axi_ad9361_dac_dma | 0x7C420000 | 0x43C20000–0x43C2FFFF | Управление TX через GP0. Мастера чтения и SG идут через interconnect_1 к S_AXI_HP1. |

В том же XSA присутствует axi_gpio_nav_status с базой 0x41210000. У обоих DMAC CACHE_COHERENT=false, DMA_SG_TRANSFER=true. У RX CYCLIC=false, у TX CYCLIC=true. Пара DMA-адресов из заметки встречается в карте ADI FMCOMMS5. Программирование выполняют по карте выбранного bitstream. [ADI FMCOMMS5](https://analogdevicesinc.github.io/hdl/projects/fmcomms5/) · [ADI DMAC](https://analogdevicesinc.github.io/hdl/2023_R2/library/axi_dmac/) · [AMD UG585](https://docs.amd.com/r/en-US/ug585-zynq-7000-SoC-TRM)

Утилита [xsa_map.py](examples/xsa_map.py) показывает экземпляр, master interface, базу, включительный конец и размер окна. Запуск из каталога трека: python examples/xsa_map.py путь/к/design.xsa. Направление потока и IRQ проверяют по соединениям в BD или HWH.

## Сборка программ

Для [примера SCRATCH](examples/zynq7100-mmio.c) создай собственный lab_regs по [контракту ABI](PROJECTS.md). Для [AXI GPIO](examples/axi_gpio_led.c) нужен отдельный экземпляр с одним фиксированным выходом на учебный LED. Подбери реальную базу каждого блока в Address Editor. На время опыта регистры находятся в исключительном владении приложения. Примеры рассчитаны на little-endian Linux ARM и разрешённый MMIO.

~~~bash
# После загрузки environment-setup из SDK с переменной CC
read -r -p 'База своего lab_regs (0x...): ' LAB_AXI_BASE
$CC -std=c11 -O2 -Wall -Wextra "-DLAB_AXI_BASE=$LAB_AXI_BASE" examples/zynq7100-mmio.c -o mmio-lab
read -r -p 'База выделенного одноразрядного AXI GPIO (0x...): ' LAB_GPIO_BASE
$CC -std=c11 -O2 -Wall -Wextra "-DLAB_GPIO_BASE=$LAB_GPIO_BASE" examples/axi_gpio_led.c -o gpio-led
~~~

Оба примера прошли кросс-компиляцию в ELF32 для ARM инструментами Vitis 2023.2. Физический результат фиксируют на своей конфигурации. Если права, политика /dev/mem или владение устройством исключают такое отображение, для опыта подбирают согласованный интерфейс ядра.
