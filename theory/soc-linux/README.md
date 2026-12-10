# От RTL до Linux на TZT Zynq-7100

[Читать книгу с иллюстрациями](https://statura-v.github.io/put-samuraya/book.html#S01) · [Карта обучения](https://statura-v.github.io/put-samuraya/)

Пакет ABCD из начальных упражнений становится тестовым словом в AXI, буфером DMA и набором I/Q в тракте AD9361. Основной стенд — TZT Zynq-7100 с FMC AD9361. Diasom DS-SMARC21-EVB используется для сравнения загрузки и Device Tree. Efinix Trion T20Q100F3C3, Xyloni T8 и ALINX AX7035B подходят для опытов с FIFO, CDC, размещением памяти и timing.

**Материалы курса** — [единый PDF](materials/rk3568-zynq-boot-guide.pdf), [тренажёр и журнал по главам](workbench.html), [четыре сквозных проекта](PROJECTS.md), [практикум DTS/DTB](materials/rk3568-zynq-dt-lab.zip). PDF открывается атласом RK3568 и Zynq. После него идут 47 глав о SoC и Linux, 12 глав по RTL и связи, четыре проекта и приложения.

## Как войти в трек

- **С симуляции.** Пройди [задание RTL](../../projects/01-axis/README.md), сохрани VCD и прочти главы 1–9. Для цифрового канала есть [практикум BPSK](../../projects/02-bpsk/README.md).
- **От базовых регистров к MMU.** Разбери [карту адресов](HARDWARE.md), главы [10](chapters/10.md)–[16](chapters/16.md) и одну трансляцию VA вручную.
- **От Linux до платы.** Главы [21](chapters/21.md)–[38](chapters/38.md) связывают системный вызов, UIO, драйвер и DMA. Затем проведи тест с известным рисунком I/Q.

[Где искать ответ в исходниках и книгах](READING.md) · [Инвентаризация](INVENTORY.md) · [Учёт прогресса](PROGRESS.md) · [Пошаговая карта обучения](../../ROADMAP.md)

Для чтения на Windows открой файл `workbench.html` в браузере. Страницы глав, пошаговые модели и журнал работают локально. После правки Markdown обнови читалку из каталога трека командой `python tools/make_workbench.py` в окружении с установленным пакетом Python-Markdown.

Для обновления PDF из того же каталога выполни `python tools/make_pdf.py`. Генератор использует Python-Markdown, PyMuPDF, Playwright и установленный Edge либо Chromium. Первые 17 страниц он берёт из `materials/atlas-dtb-source.pdf`, остальные собирает по главам и приложениям. Оглавление и закладки обновляются при каждой сборке.

## Главы

### Архитектура SoC и память

- [1. Внутреннее устройство SoC](chapters/01.md)
- [2. Организация памяти](chapters/02.md)

### Загрузка

- [3. Подача питания и начало исполнения программы](chapters/03.md)
- [4. Загрузка Zynq-7000](chapters/04.md)
- [5. U-Boot и Barebox](chapters/05.md)
- [6. Загрузка Rockchip RK3568](chapters/06.md)
- [7. Загрузка Zynq UltraScale+ MPSoC](chapters/07.md)

### AXI и PS–PL

- [8. Архитектура AMBA AXI](chapters/08.md)
- [9. Интерфейсы Zynq-7000](chapters/09.md)

### Адресное пространство, MMIO и MMU

- [10. Физическое адресное пространство](chapters/10.md)
- [11. MMIO](chapters/11.md)
- [12. Назначение MMU](chapters/12.md)
- [13. Внутреннее устройство MMU](chapters/13.md)

### Кэши и модель памяти

- [14. Кэши процессора](chapters/14.md)
- [15. Атрибуты памяти](chapters/15.md)
- [16. Многопроцессорные системы и когерентность](chapters/16.md)

### Многопоточное программирование на C

- [17. Процессы и потоки](chapters/17.md)
- [18. Атомарность и конкурентный доступ](chapters/18.md)
- [19. Барьеры памяти](chapters/19.md)
- [20. Механизмы синхронизации](chapters/20.md)

### Архитектура Linux и IPC

- [21. User Space и Kernel Space](chapters/21.md)
- [22. Планировщик Linux](chapters/22.md)
- [23. Межпроцессное взаимодействие](chapters/23.md)

### Device Tree и обнаружение устройств

- [24. Device Tree](chapters/24.md)
- [25. Обнаружение устройств](chapters/25.md)

### Доступ к аппаратуре из приложения

- [26. mmap() и /dev/mem](chapters/26.md)
- [27. UIO](chapters/27.md)

### Драйверы Linux

- [28. Linux Device Model](chapters/28.md)
- [29. Работа драйвера с регистрами](chapters/29.md)
- [30. Интерфейсы драйвера](chapters/30.md)

### Аппаратные прерывания

- [31. Архитектура прерываний](chapters/31.md)
- [32. Обработка прерываний в Linux](chapters/32.md)

### DMA и высокоскоростной обмен

- [33. Принцип работы DMA](chapters/33.md)
- [34. AXI DMA на Zynq](chapters/34.md)
- [35. DMA и кэширование](chapters/35.md)
- [36. Linux DMA API](chapters/36.md)
- [37. IOMMU](chapters/37.md)
- [38. Организация высокоскоростного обмена](chapters/38.md)

### ARMv8-A, TrustZone и системная прошивка

- [39. Уровни привилегий ARM](chapters/39.md)
- [40. TrustZone](chapters/40.md)
- [41. Trusted Firmware-A](chapters/41.md)

### Сборка Embedded Linux

- [42. Инструменты сборки](chapters/42.md)
- [43. PetaLinux, Yocto и Buildroot](chapters/43.md)
- [44. Linux Kernel и rootfs](chapters/44.md)

### Отладка и производительность

- [45. Отладка загрузки](chapters/45.md)
- [46. Отладка аппаратно-программного взаимодействия](chapters/46.md)
- [47. Производительность системы](chapters/47.md)

## Исходные задачи

[Задание на курс](brief/course.md) · [Дополнение о памяти и периферии](brief/memory.md) · [Исходники C и аппаратный контекст](HARDWARE.md)
