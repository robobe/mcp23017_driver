
from smbus2 import SMBus
import time


ADDRESS = 0x27
BUS = 21
REG_IODIRA = 0x00
REG_OLATA = 0x14
GPA0 = 0x01

# Initialize SMBus
bus = SMBus(BUS)
# Set GPA0 as output
iodir = bus.read_byte_data(ADDRESS, REG_IODIRA)
iodir &= ~GPA0
bus.write_byte_data(ADDRESS, REG_IODIRA, iodir)

while True:
    # Read current OLATA value
    olata = bus.read_byte_data(ADDRESS, REG_IODIRA)
    # Set GPA0 high
    olata |= GPA0
    # Write OLATA with GPA0 high
    bus.write_byte_data(ADDRESS, REG_OLATA, olata)  # OLATA
    time.sleep(1)
    olata = bus.read_byte_data(ADDRESS, REG_IODIRA)
    # Set GPA0 low
    olata &= ~GPA0
    # Write OLATA with GPA0 low
    bus.write_byte_data(ADDRESS, REG_OLATA, olata)  # OLATA
    time.sleep(1)