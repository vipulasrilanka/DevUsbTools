# This code will list down all the VID/PID values of USB devices that
# are connected to the system.

import usb.core
import usb.util
import sys

def get_device_class_name(class_code):
    """
    Convert USB device class code to human-readable name
    """
    classes = {
        0x00: "Device",
        0x01: "Audio",
        0x02: "Communications and CDC Control",
        0x03: "Human Interface Device (HID)",
        0x05: "Physical",
        0x06: "Image",
        0x07: "Printer",
        0x08: "Mass Storage",
        0x09: "Hub",
        0x0A: "CDC-Data",
        0x0B: "Smart Card",
        0x0D: "Content Security",
        0x0E: "Video",
        0x0F: "Personal Healthcare",
        0x10: "Audio/Video Devices",
        0x11: "Billboard Device",
        0x12: "USB Type-C Bridge",
        0x3C: "I3C Device",
        0xDC: "Diagnostic Device",
        0xE0: "Wireless Controller",
        0xEF: "Miscellaneous",
        0xFE: "Application Specific",
        0xFF: "Vendor Specific"
    }
    return classes.get(class_code, f"Unknown Class (0x{class_code:02x})")

def list_usb_devices():
    """
    List all connected USB devices with detailed information
    """
    try:
        # Find all connected devices
        devices = usb.core.find(find_all=True)
        
        if not devices:
            print("No USB devices found")
            return

        print("\nConnected USB Devices:")
        print("-" * 80)
        
        for device in devices:
            try:
                # Basic device information
                print(f"\nDevice ID: {device.idVendor:04x}:{device.idProduct:04x}")
                
                # Get device class information
                class_name = get_device_class_name(device.bDeviceClass)
                print(f"Device Type: {class_name}")
                
                # Get string descriptors if available
                try:
                    manufacturer = usb.util.get_string(device, device.iManufacturer)
                    print(f"Manufacturer: {manufacturer}")
                except:
                    print("Manufacturer: Not available")
                    
                try:
                    product = usb.util.get_string(device, device.iProduct)
                    print(f"Product: {product}")
                except:
                    print("Product: Not available")
                    
                try:
                    serial = usb.util.get_string(device, device.iSerialNumber)
                    print(f"Serial Number: {serial}")
                except:
                    print("Serial Number: Not available")
                
                # Get configuration information
                try:
                    config = device.get_active_configuration()
                    print(f"Active Configuration: {config.bConfigurationValue}")
                    
                    # Get interface information
                    for interface in config.interfaces():
                        print(f"\n  Interface: {interface.bInterfaceNumber}")
                        print(f"  Interface Class: {get_device_class_name(interface.bInterfaceClass)}")
                        print(f"  Interface Subclass: 0x{interface.bInterfaceSubClass:02x}")
                        print(f"  Interface Protocol: 0x{interface.bInterfaceProtocol:02x}")
                        
                except usb.core.USBError:
                    print("Configuration: Not available")
                
                print("-" * 80)
                
            except usb.core.USBError as e:
                print(f"Error accessing device: {e}")
                continue
                
    except usb.core.USBError as e:
        print(f"Error finding devices: {e}")
        sys.exit(1)

def main():
    try:
        list_usb_devices()
    except KeyboardInterrupt:
        print("\nProgram terminated by user")
    except Exception as e:
        print(f"An error occurred: {e}")

if __name__ == "__main__":
    main()
