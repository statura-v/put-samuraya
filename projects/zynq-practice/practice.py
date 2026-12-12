"""Модели для RK-ZYNQ7100-F. Реализуйте по одной функции, остальные оставьте как есть."""


def has_register(base, size, address):
    """Z00. Доступен ли весь 32-битный регистр в окне XSA?"""
    raise NotImplementedError("Реализуйте has_register из Z00")


def page_writes(offset, count, capacity, page):
    """Z01. Как разбить запись EEPROM на страницы?"""
    raise NotImplementedError("Реализуйте page_writes из Z01")


def write_lanes(old, data, strobe):
    """Z02. Какие байты регистра изменятся?"""
    raise NotImplementedError("Реализуйте write_lanes из Z02")


def fits_ocm(start, file_size, mem_size):
    """L01. Поместится ли сегмент до запуска DDR?"""
    raise NotImplementedError("Реализуйте fits_ocm из L01")


def read_config(data):
    """L02. Можно ли применить эту конфигурацию?"""
    raise NotImplementedError("Реализуйте read_config из L02")


def irq_step(pending, events, clear, enable):
    """L03. Что останется после одного фронта?"""
    raise NotImplementedError("Реализуйте irq_step из L03")


def packet_shape(size):
    """L04. Что должно появиться на последнем слове?"""
    raise NotImplementedError("Реализуйте packet_shape из L04")


def fragments(start, size):
    """L05. Через какие дескрипторы пройдёт пакет?"""
    raise NotImplementedError("Реализуйте fragments из L05")


def fifo_depth(rate, pause, initial, reserve):
    """L06. Какую глубину FIFO выбрать?"""
    raise NotImplementedError("Реализуйте fifo_depth из L06")


def udp_reply(parts):
    """L08. Можно ли собрать запрос из цепочки буферов?"""
    raise NotImplementedError("Реализуйте udp_reply из L08")


def frame_bytes(beats):
    """L09. Какие байты прошли через шину?"""
    raise NotImplementedError("Реализуйте frame_bytes из L09")


def regions(a, size_a, b, size_b):
    """L10. Пересекаются ли области загрузки?"""
    raise NotImplementedError("Реализуйте regions из L10")


def tftp_shape(size):
    """L11. Когда завершится передача файла?"""
    raise NotImplementedError("Реализуйте tftp_shape из L11")


def event_record(seq, count, cause):
    """L12. Совпадут ли байты интерфейса драйвера?"""
    raise NotImplementedError("Реализуйте event_record из L12")


def rx_status(data, capacity, expected_seq):
    """L13. Готов ли блок DMA к публикации?"""
    raise NotImplementedError("Реализуйте rx_status из L13")


def root_medium(source, cards):
    """L14. На каком накопителе находится корень?"""
    raise NotImplementedError("Реализуйте root_medium из L14")


def can_release(active, ack, finished):
    """L15. Может ли отправитель вернуть слот?"""
    raise NotImplementedError("Реализуйте can_release из L15")


def inspect_frame(data):
    """L16. Что должен вернуть анализатор кадра?"""
    raise NotImplementedError("Реализуйте inspect_frame из L16")


def fir(samples, gain):
    """L17. Совпадут ли знаки, округление и насыщение?"""
    raise NotImplementedError("Реализуйте fir из L17")


def capture_status(packet, seq, samples):
    """L18. Где испортился принятый блок?"""
    raise NotImplementedError("Реализуйте capture_status из L18")
