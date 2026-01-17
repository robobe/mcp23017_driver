"""MCP23017 register map (BANK=0, sequential addressing)."""

from enum import Enum

from smbus2 import SMBus

# Port direction
IODIRA = 0x00
IODIRB = 0x01

# Input polarity
IPOLA = 0x02
IPOLB = 0x03

# Interrupt-on-change enable
GPINTENA = 0x04
GPINTENB = 0x05

# Default compare for interrupt-on-change
DEFVALA = 0x06
DEFVALB = 0x07

# Interrupt control
INTCONA = 0x08
INTCONB = 0x09

# I/O expander configuration
IOCONA = 0x0A
IOCONB = 0x0B

# GPIO pull-up resistor configuration
GPPUA = 0x0C
GPPUB = 0x0D

# Interrupt flag
INTFA = 0x0E
INTFB = 0x0F

# Interrupt capture
INTCAPA = 0x10
INTCAPB = 0x11

# GPIO port
GPIOA = 0x12
GPIOB = 0x13

# Output latch
OLATA = 0x14
OLATB = 0x15

class GPIOPin(Enum):
    """GPIO pin identifier with bank and bitmask."""

    GPA0 = ("A", 0x01)
    GPA1 = ("A", 0x02)
    GPA2 = ("A", 0x04)
    GPA3 = ("A", 0x08)
    GPA4 = ("A", 0x10)
    GPA5 = ("A", 0x20)
    GPA6 = ("A", 0x40)
    GPA7 = ("A", 0x80)
    GPB0 = ("B", 0x01)
    GPB1 = ("B", 0x02)
    GPB2 = ("B", 0x04)
    GPB3 = ("B", 0x08)
    GPB4 = ("B", 0x10)
    GPB5 = ("B", 0x20)
    GPB6 = ("B", 0x40)
    GPB7 = ("B", 0x80)

    @property
    def bank(self) -> str:
        return self.value[0]

    @property
    def mask(self) -> int:
        return self.value[1]




class MCP23017:
    """Minimal MCP23017 driver with direction configuration."""

    def __init__(self, bus_number: int, address: int = 0x20) -> None:
        self.address = address
        self.bus = SMBus(bus_number)

    def configure_bank_layout(self, gpioa_dir: int, gpiob_dir: int) -> None:
        """Set GPIO direction bitmasks; 1=input, 0=output."""
        self.bus.write_byte_data(self.address, IODIRA, gpioa_dir & 0xFF)
        self.bus.write_byte_data(self.address, IODIRB, gpiob_dir & 0xFF)

    def set_gpa0(self, value: bool) -> None:
        """Set GPA0 output level."""
        current = self.bus.read_byte_data(self.address, OLATA)
        if value:
            updated = current | 0x01
        else:
            updated = current & 0xFE
        self.bus.write_byte_data(self.address, OLATA, updated)

    def set_gpio(self, gpio: "GPIOPin", value: bool) -> None:
        """Set GPIO output level."""
        latch = OLATA if gpio.bank == "A" else OLATB
        current = self.bus.read_byte_data(self.address, latch)
        if value:
            updated = current | gpio.mask
        else:
            updated = current & (~gpio.mask & 0xFF)
        self.bus.write_byte_data(self.address, latch, updated)

__all__ = [
    "MCP23017",
    "IODIRA",
    "IODIRB",
    "IPOLA",
    "IPOLB",
    "GPINTENA",
    "GPINTENB",
    "DEFVALA",
    "DEFVALB",
    "INTCONA",
    "INTCONB",
    "IOCONA",
    "IOCONB",
    "GPPUA",
    "GPPUB",
    "INTFA",
    "INTFB",
    "INTCAPA",
    "INTCAPB",
    "GPIOA",
    "GPIOB",
    "OLATA",
    "OLATB",
    "GPIOPin",
]
