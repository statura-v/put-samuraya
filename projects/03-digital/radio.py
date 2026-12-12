"""Six independent exercises. Signals are lists of Python complex numbers."""


def qpsk(payload: bytes) -> list[complex]:
    """One byte produces four unnormalised symbols, most significant pair first."""
    raise NotImplementedError("Реализуйте qpsk по условию qpsk.md")


def correct_phase(pilot: complex, data: list[complex]) -> list[complex]:
    """Use a received pilot whose transmitted value was 1+1j."""
    raise NotImplementedError("Реализуйте correct_phase по условию pilot.md")


def qam16(payload: bytes) -> list[complex]:
    """Each high nibble precedes the low nibble. Gray-coded axes, I then Q."""
    raise NotImplementedError("Реализуйте qam16 по условию qam.md")


def decide(symbol: complex) -> int:
    """Return one 4-bit label. At a threshold select the higher coordinate."""
    raise NotImplementedError("Реализуйте decide по условию decision.md")


def ofdm(bins: list[complex]) -> list[complex]:
    """One inverse DFT with scaling 1/N. No prefix, frequency shift or padding."""
    raise NotImplementedError("Реализуйте ofdm по условию ofdm.md")


def prefix(data: list[complex], length: int) -> list[complex]:
    """Return a new block including a cyclic prefix of the requested length."""
    raise NotImplementedError("Реализуйте prefix по условию prefix.md")
