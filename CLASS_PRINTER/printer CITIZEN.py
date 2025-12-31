import usb.core
import usb.util

# Find the device (replace VID and PID with your printer's values)
dev = usb.core.find(idVendor=0x1343, idProduct=0x000C)

if dev is None:
    raise ValueError("Device not found")

# Set the active configuration
dev.set_configuration()
print(dev)
# Write to the OUT endpoint (replace 0x01 with your OUT endpoint address)
#data_out = b"Test Data to Printer"
#dev.write(0x01, data_out)

# Read from the IN endpoint (replace 0x81 with your IN endpoint address)
#data_in = dev.read(0x82, 28)  # Read up to 64 bytes
#print("Received:", data_in)
