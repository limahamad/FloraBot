import serial
import time

ser = serial.Serial('/dev/ttyUSB0', 9600, timeout=1)
ser.dtr = False
ser.rts = False
time.sleep(1)

print("Receiving sensor data...\n")

try:
    while True:
        line = ser.readline().decode('utf-8', errors='ignore').strip()
        if line:
            print(line)
except KeyboardInterrupt:
    ser.close()