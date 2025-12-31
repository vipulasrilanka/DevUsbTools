#this function will take a vid/pid and return the details of the device
# the details will include the device name, manufacturer, product, and serial number
# the function will use the usb.core.find() function to find the device
# the function will then return the details of the device

import usb.core
import usb.util
import sys
from smartcard.System import readers
from smartcard.Exceptions import CardConnectionException
from smartcard.util import toHexString
import argparse

def get_device_details(vid, pid):
    """
    Get detailed information about a USB device using its VID and PID.
    
    Args:
        vid (int): Vendor ID in hexadecimal
        pid (int): Product ID in hexadecimal
    
    Returns:
        None: Prints device details to terminal
    """
    try:
        # Find the device
        device = usb.core.find(idVendor=vid, idProduct=pid)
        
        if device is None:
            print(f"No device found with VID: 0x{vid:04x}, PID: 0x{pid:04x}")
            return

        print("\nDevice Details:")
        print("-" * 50)
        
        # Get device descriptor
        try:
            # Device Descriptor Information
            print(f"Device Class: {device.bDeviceClass}")
            print(f"Device Subclass: {device.bDeviceSubClass}")
            print(f"Device Protocol: {device.bDeviceProtocol}")
            print(f"Max Packet Size: {device.bMaxPacketSize0}")
            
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
                print(f"\nActive Configuration: {config.bConfigurationValue}")
                print(f"Configuration String: {usb.util.get_string(device, config.iConfiguration)}")
                
                # Get interface information
                for interface in config.interfaces():
                    print(f"\nInterface: {interface.bInterfaceNumber}")
                    print(f"Interface Class: {interface.bInterfaceClass}")
                    print(f"Interface Subclass: {interface.bInterfaceSubClass}")
                    print(f"Interface Protocol: {interface.bInterfaceProtocol}")
                    
                    # Get endpoint information
                    for endpoint in interface.endpoints():
                        endpoint_type = endpoint.bmAttributes & 0x03  # Get the type bits
                        type_descriptions = {
                            0: "Control",
                            1: "Isochronous",
                            2: "Bulk",
                            3: "Interrupt"
                        }
                        type_desc = type_descriptions.get(endpoint_type, "Unknown")
                        print(f"\n  Endpoint: 0x{endpoint.bEndpointAddress:02x}")
                        print(f"  Endpoint Type: {endpoint_type} ({type_desc})")
                        print(f"  Max Packet Size: {endpoint.wMaxPacketSize}")
                        print(f"  Interval: {endpoint.bInterval}")
                        
            except usb.core.USBError as e:
                print(f"Error accessing configuration: {e}")
                
        except usb.core.USBError as e:
            print(f"Error accessing device descriptor: {e}")
            
    except usb.core.USBError as e:
        print(f"Error finding device: {e}")

def read_card_info():
    """
    Read information from the EMV card if present in the reader
    """
    try:
        # Get list of available readers
        r = readers()
        if not r:
            print("No card readers found")
            return

        print("\nAvailable Card Readers:")
        for i, reader in enumerate(r):
            print(f"{i+1}. {reader}")

        # Connect to the first reader
        connection = r[0].createConnection()
        connection.connect()

        print("\nCard Information:")
        print("-" * 50)

        # Get ATR (Answer To Reset)
        atr = connection.getATR()
        print(f"Card ATR: {toHexString(atr)}")
        
        # Since we got an ATR, the card is definitely present
        print("Card Status: Present (Confirmed by ATR)")

        # Try to read card information using different commands
        try:
            # Try to get card type
            card_type_cmd = [0xFF, 0x00, 0x00, 0x00, 0x02, 0xD4, 0x60]
            response, sw1, sw2 = connection.transmit(card_type_cmd)
            
            if sw1 == 0x90 and sw2 == 0x00:
                print(f"Card Type: {toHexString(response)}")
            else:
                print(f"Card Type: Unknown (Response: {toHexString(response)}, SW1: {hex(sw1)}, SW2: {hex(sw2)})")

            # Try to read card memory
            try:
                # Read Binary command
                read_cmd = [0xFF, 0xB0, 0x00, 0x00, 0x00]
                response, sw1, sw2 = connection.transmit(read_cmd)
                
                if sw1 == 0x90 and sw2 == 0x00:
                    print(f"Card Memory: {toHexString(response)}")
                else:
                    print(f"Memory Read Response: {toHexString(response)}, SW1: {hex(sw1)}, SW2: {hex(sw2)}")
            except:
                print("Could not read card memory")

            # Try to get card capabilities
            try:
                # Get Card Capabilities command
                cap_cmd = [0xFF, 0x00, 0x00, 0x00, 0x02, 0xD4, 0x02]
                response, sw1, sw2 = connection.transmit(cap_cmd)
                
                if sw1 == 0x90 and sw2 == 0x00:
                    print(f"Card Capabilities: {toHexString(response)}")
                else:
                    print(f"Capabilities Response: {toHexString(response)}, SW1: {hex(sw1)}, SW2: {hex(sw2)}")
            except:
                print("Could not get card capabilities")

            # Try to get card serial number
            try:
                # Get Card Serial Number command
                serial_cmd = [0xFF, 0xCA, 0x00, 0x00, 0x00]
                response, sw1, sw2 = connection.transmit(serial_cmd)
                
                if sw1 == 0x90 and sw2 == 0x00:
                    print(f"Card Serial Number: {toHexString(response)}")
                else:
                    print(f"Serial Number Response: {toHexString(response)}, SW1: {hex(sw1)}, SW2: {hex(sw2)}")
            except:
                print("Could not get card serial number")

        except CardConnectionException as e:
            print(f"Error communicating with card: {e}")
            
    except Exception as e:
        print(f"Error: {e}")
    finally:
        try:
            connection.disconnect()
        except:
            pass

def parse_arguments():
    """
    Parse command line arguments
    """
    parser = argparse.ArgumentParser(description='USB Device and EMV Card Reader')
    parser.add_argument('--vid', type=str, required=True,
                      help='Vendor ID in hexadecimal (e.g., 0x1234)')
    parser.add_argument('--pid', type=str, required=True,
                      help='Product ID in hexadecimal (e.g., 0x5678)')
    return parser.parse_args()

def main():
    try:
        # Parse command line arguments
        args = parse_arguments()
        
        # Convert VID and PID from hex string to integer
        vid = int(args.vid, 16)
        pid = int(args.pid, 16)
        
        # Get and display device details
        get_device_details(vid, pid)
        
        # Try to read card information
        print("\nAttempting to read card information...")
        read_card_info()
        
    except ValueError as e:
        print("Error: Invalid VID or PID format. Please use hexadecimal format (e.g., 0x1234)")
    except KeyboardInterrupt:
        print("\nProgram terminated by user")
    except Exception as e:
        print(f"An error occurred: {e}")

if __name__ == "__main__":
    main()
