import time

import yaml
from prometheus_client import Gauge, start_http_server
from pysolarmanv5 import PySolarmanV5


# Load Configuration
def load_config(file_path="config.yaml"):
    with open(file_path, "r") as f:
        return yaml.safe_load(f)


CONFIG = load_config()
CONN = CONFIG["connection"]


# Helper to group registers for efficiency
def group_sensors(sensors, max_gap=10):
    sorted_sensors = sorted(sensors, key=lambda x: x["register"])
    groups = []
    if not sorted_sensors:
        return groups

    current_group = [sorted_sensors[0]]
    for i in range(1, len(sorted_sensors)):
        if sorted_sensors[i]["register"] - (current_group[-1]["register"]) <= max_gap:
            current_group.append(sorted_sensors[i])
        else:
            groups.append(current_group)
            current_group = [sorted_sensors[i]]
    groups.append(current_group)
    return groups


# Initialize Prometheus Metrics
metrics = {}
for s in CONFIG["sensors"]:
    metrics[s["name"]] = Gauge(
        s["name"], s["name"].replace("_", " ").title(), unit=s["unit"]
    )

SENSOR_GROUPS = group_sensors(CONFIG["sensors"])


def main():
    # Start Prometheus Exporter
    start_http_server(CONFIG["prometheus"]["port"])
    print(f"Metrics server started on port {CONFIG['prometheus']['port']}")

    # Initialize Inverter Connection
    while True:
        try:
            print(CONN)
            modbus = PySolarmanV5(
                CONN["ip"], CONN["serial"], port=CONN["port"], auto_reconnect=True
            )
            break
        except Exception as e:
            print(f"Failed to connect to pv system: {e}")
            time.sleep(CONN["error_delay"])
            pass

    while True:
        try:
            for group in SENSOR_GROUPS:
                start_reg = group[0]["register"]
                count = (group[-1]["register"] - start_reg) + 1

                # Bulk read range
                raw_values = modbus.read_holding_registers(start_reg, count)
                print(raw_values)

                for sensor in group:
                    idx = sensor["register"] - start_reg
                    raw_val = raw_values[idx]

                    # Manual signed conversion (Modbus registers are 16-bit)
                    if sensor.get("signed") and raw_val > 32767:
                        raw_val -= 65536

                    metrics[sensor["name"]].set(raw_val * sensor["scale"])

            time.sleep(CONN["scan_interval"])

        except Exception as e:
            print(f"Communication Error: {e}")
            time.sleep(CONN["error_delay"])
            # Re-init client if needed
            try:
                modbus.disconnect()
                modbus = PySolarmanV5(
                    CONN["ip"], CONN["serial"], port=CONN["port"], auto_reconnect=True
                )
            except:
                pass


if __name__ == "__main__":
    main()
