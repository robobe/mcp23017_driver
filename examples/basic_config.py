from mcp23017 import MCP23017, GPIOPin
import time

def main() -> None:
    mcp = MCP23017(bus_number=21, address=0x27)
    mcp.configure_bank_layout(gpioa_dir=0xFE, gpiob_dir=0xFF)
    mcp.set_gpio(GPIOPin.GPA0, True)
    time.sleep(5)
    mcp.set_gpio(GPIOPin.GPA0, False)


if __name__ == "__main__":
    main()
