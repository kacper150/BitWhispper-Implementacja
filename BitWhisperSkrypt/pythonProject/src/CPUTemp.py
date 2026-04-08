import csv
from datetime import datetime

import wmi
import time


w = wmi.WMI(namespace="root\\LibreHardwareMonitor")

def get_cpu_max_temp():
    for sensor in w.Sensor():
        if sensor.SensorType == "Temperature" and "Core Max" in sensor.Name:
            return sensor.Name, sensor.Value
    return None



while True:

    temp = get_cpu_max_temp()

    if not temp:
        print("Brak danych – upewnij się, że LibreHardwareMonitor.exe jest uruchomiony!")
    else:
        now = (datetime.now().strftime("%H:%M:%S.%f"))
        print(now)
        print(f"{temp[0]}: {temp[1]} °C")

        with open('CPUTemps.csv', 'a', newline='') as csvfile:
            writer = csv.writer(csvfile, delimiter=';')
            writer.writerow([now, temp[1]])


    print("-" * 30)
    time.sleep(3)
