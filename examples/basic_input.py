import time
from dataclasses import dataclass
from smbus2 import SMBus

# MCP23017 registers (BANK=0 default)
IODIRA   = 0x00
GPPUA    = 0x0C
GPIOA    = 0x12
IOCON    = 0x0A

# Optional interrupt-related registers (we can use them even without a GPIO wire)
GPINTENA = 0x04
INTCONA  = 0x08
DEFVALA  = 0x06
INTFA    = 0x0E
INTCAPA  = 0x10


@dataclass(frozen=True)
class McpConfig:
    i2c_bus: int = 21
    address: int = 0x27
    gpa1_mask: int = 0x02   # bit 1


class MCP23017:
    def __init__(self, cfg: McpConfig):
        self.cfg = cfg
        self.bus = SMBus(cfg.i2c_bus)

    def close(self):
        self.bus.close()

    def write(self, reg: int, val: int) -> None:
        self.bus.write_byte_data(self.cfg.address, reg, val & 0xFF)

    def read(self, reg: int) -> int:
        return self.bus.read_byte_data(self.cfg.address, reg)

    def setup_gpa1_input_pullup(self) -> None:
        # Make sure IOCON.BANK=0 (default). We only set what we need.
        # (If you changed banking elsewhere, reads/writes won't match these addresses.)
        self.write(IOCON, 0x00)

        # GPA1 input
        self.write(IODIRA, self.cfg.gpa1_mask)

        # Enable pull-up on GPA1
        self.write(GPPUA, self.cfg.gpa1_mask)

    def read_gpa1(self) -> int:
        """Return 1 if HIGH (released), 0 if LOW (pressed)."""
        val = self.read(GPIOA)
        return 1 if (val & self.cfg.gpa1_mask) else 0

    # Optional: configure interrupt logic (useful if later you DO wire INTA to a GPIO device)
    def setup_interrupt_on_press_gpa1(self) -> None:
        # Interrupt when pin != DEFVAL; DEFVAL=1 => interrupt when goes LOW (pressed)
        self.write(INTCONA, self.cfg.gpa1_mask)
        self.write(DEFVALA, self.cfg.gpa1_mask)
        self.write(GPINTENA, self.cfg.gpa1_mask)

    def read_and_clear_interrupt(self):
        """Read interrupt flags + captured value (also clears latched interrupt)."""
        flags = self.read(INTFA)
        snap = self.read(INTCAPA)  # reading INTCAP clears interrupt in many configs
        return flags, snap


def wait_for_presses_polling(mcp: MCP23017, debounce_ms: int = 50, poll_ms: int = 5):
    """
    Poll GPA1 and print "pressed" events with debounce.
    Assumes: pull-up enabled, button to GND => pressed = 0.
    """
    last = mcp.read_gpa1()
    stable = last
    stable_since = time.monotonic()

    poll_s = poll_ms / 1000.0
    debounce_s = debounce_ms / 1000.0

    print("Polling GPA1... (Ctrl+C to exit)")
    while True:
        cur = mcp.read_gpa1()
        now = time.monotonic()

        # Track stability
        if cur != stable:
            stable = cur
            stable_since = now

        # If stable long enough, accept as new state
        if (now - stable_since) >= debounce_s and stable != last:
            last = stable
            if last == 0:
                print("Button pressed")
            else:
                print("Button released")

        time.sleep(poll_s)


if __name__ == "__main__":
    cfg = McpConfig(i2c_bus=21, address=0x27)
    mcp = MCP23017(cfg)

    try:
        mcp.setup_gpa1_input_pullup()

        # Optional (doesn't help without a real GPIO interrupt wire, but harmless):
        # mcp.setup_interrupt_on_press_gpa1()

        wait_for_presses_polling(mcp, debounce_ms=80, poll_ms=5)

    except KeyboardInterrupt:
        pass
    finally:
        mcp.close()
