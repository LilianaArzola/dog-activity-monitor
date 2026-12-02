import bluetooth
import time
from machine import Pin, I2C
from micropython import const

# Bluetooth event numbers
_IRQ_CONNECT = const(1)
_IRQ_DISCONNECT = const(2)

# MPU6050 setup
i2c = I2C(0, scl=Pin(22), sda=Pin(21), freq=400000) #communication speed
sensor_address = 0x68

# Wake up the MPU6050
i2c.writeto_mem(sensor_address, 0x6B, b"\x00")

# Bluetooth UART service
UART_UUID = bluetooth.UUID(
    "6E400001-B5A3-F393-E0A9-E50E24DCCA9E"
)
TX_UUID = bluetooth.UUID(
    "6E400003-B5A3-F393-E0A9-E50E24DCCA9E"
)

TX = (TX_UUID, bluetooth.FLAG_NOTIFY) #esp sends updates to a connected phone
SERVICE = (UART_UUID, (TX,))

ble = bluetooth.BLE() 
ble.active(True) #turns on bluetooth 

handles = ble.gatts_register_services((SERVICE,)) #gives phone access
tx_handle = handles[0][0]

connections = set() #keeps track of connected devices


def start_advertising():
    name = b"DogMonitor" #bluetooth name 
    payload = ( #prepares the information broadcast by the ESP32
        b"\x02\x01\x06"
        + bytes([len(name) + 1, 0x09])
        + name
    )
    ble.gap_advertise(100000, adv_data=payload) #ESP32 begins advertising so nearby devices can find it
#0.1 seconds

def bluetooth_event(event, data):
    if event == _IRQ_CONNECT: #if phone is connected 
        connection, address_type, address = data
        connections.add(connection)
        print("Phone connected!")

    elif event == _IRQ_DISCONNECT:
        connection, address_type, address = data
        connections.discard(connection)
        print("Phone disconnected!")
        start_advertising()


ble.irq(bluetooth_event) #summons function when bluetooth event occurs
start_advertising()

print("DogMonitor ready")
print("Waiting for phone...")


# Create a file to save the readings
data_file = open("dog_data.txt", "w") #creates file to write on 
data_file.write("time_ms x_g\n") #file header

start_time = time.ticks_ms()

while True:

    # Read only the X-axis acceleration
    raw = i2c.readfrom_mem(sensor_address, 0x3B, 2) #reads two bytes from the MPU6050's X-axis acceleration
    x_raw = int.from_bytes(raw, "big") #combines those bytes into a number

    if x_raw >= 32768:
        x_raw -= 65536

    # Convert raw reading into acceleration in g
    x_g = x_raw / 16384

    # Time since recording started, in milliseconds
    elapsed = time.ticks_diff(time.ticks_ms(), start_time)

    # Send timestamp and X-axis reading
    message = "{}, {:.3f}\n".format(elapsed, x_g)
    
    # Save the reading to the file
    data_file.write("{}, {:.3f}\n".format(elapsed, x_g))
    data_file.flush()

    for connection in connections:
        try:
            ble.gatts_notify(
                connection, tx_handle, message.encode()
            )
        except OSError:
            pass

    print(message.strip())
    time.sleep_ms(1000)
