import time
from machine import Pin, I2C

# Connect to the MPU6050 sensor
i2c = I2C(0, scl=Pin(22), sda=Pin(21), freq=400000)
sensor_address = 0x68

# Wake up the sensor
i2c.writeto_mem(sensor_address, 0x6B, b"\x00")
time.sleep_ms(100)

print("MPU6050 connected!")

# Create a file to store the readings
data_file = open("dog_data.txt", "w")

# Add column names to the file
data_file.write("time_ms x_g\n")

print("Data file ready!")


# Start the timer
start_time = time.ticks_ms()

print("Recording started!")

# Keep recording until the board is stopped
while True:
    # Read the X-axis from the sensor
    raw = i2c.readfrom_mem(sensor_address, 0x3B, 2)

    # Convert the reading to a signed number
    x_raw = int.from_bytes(raw, "big")

    if x_raw >= 32768:
        x_raw -= 65536

    # Convert the reading to acceleration in g
    x_g = x_raw / 16384

    # Calculate elapsed time in milliseconds
    elapsed = time.ticks_diff(time.ticks_ms(), start_time)

    # Save the time and X-axis reading
    data_file.write("{} {:.3f}\n".format(elapsed, x_g))
    data_file.flush()

    print(elapsed, x_g)

    # Wait one second before the next reading
    time.sleep(1)
