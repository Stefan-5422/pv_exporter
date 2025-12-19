import time

import yaml
from prometheus_client import Gauge, start_http_server

# Standard Modbus Client
from pymodbus.client import ModbusTcpClient

# Solarman V5 Client
from pysolarmanv5 import PySolarmanV5


class InverterClient:
    """Wrapper to switch between Standard TCP and Solarman V5"""

    def __init__(self, config):
        self.conf = config
        self.mode = config["protocol"].lower()
        self.client = None
        self.connect()

    def connect(self):
        if self.mode == "v5":
            print(f"Connecting via Solarman V5 (SN: {self.conf['serial']})")
            self.client = PySolarmanV5(
                self.conf["ip"],
                self.conf["serial"],
                port=self.conf["port"],
                auto_reconnect=True,
            )
        else:
            print(f"Connecting via Standard Modbus TCP")
            self.client = ModbusTcpClient(self.conf["ip"], port=self.conf["port"])
            self.client.connect()

    def read_registers(self, start_reg, count):
        if self.mode == "v5":
            return self.client.read_holding_registers(start_reg, count)
        else:
            # Pymodbus requires explicit slave ID
            result = self.client.read_holding_registers(start_reg, count=count)
            if result.isError():
                raise Exception(f"Modbus Error: {result}")
            return result.registers


def load_config():
    with open("config.yaml", "r") as f:
        return yaml.safe_load(f)


def main():
    conf = load_config()
    start_http_server(conf["prometheus"]["port"])

    inverter = InverterClient(conf["connection"])

    # Setup Metrics
    metrics = {
        s["name"]: Gauge(s["name"], s["name"], unit=s["unit"]) for s in conf["sensors"]
    }

    while True:
        try:
            for s in conf["sensors"]:
                vals = inverter.read_registers(s["register"], 1)
                raw_val = vals[0]

                if s.get("signed") and raw_val > 32767:
                    raw_val -= 65536

                metrics[s["name"]].set(raw_val * s["scale"])

            time.sleep(conf["connection"]["scan_interval"])
        except Exception as e:
            print(f"Error: {e}")
            time.sleep(conf["connection"]["error_delay"])
            inverter.connect()  # Re-attempt connection


if __name__ == "__main__":
    main()
