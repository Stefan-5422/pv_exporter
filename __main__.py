import time

from prometheus_client import Gauge, start_http_server
from pysolarmanv5 import PySolarmanV5

# Inverter connection setup
IP_OF_THE_INVERTER = "192.168.0.xxx"
SERIAL_NUMBER = 0
PORT = 8899

modbus = PySolarmanV5(IP_OF_THE_INVERTER, SERIAL_NUMBER, port=PORT)

# Sensor configuration based on YAML definition
SENSORS = [
    # Grid Parameters
    {
        "name": "grid_frequency",
        "unit": "Hz",
        "register": 0x0484,
        "scale": 0.01,
        "signed": False,
    },
    {
        "name": "grid_power_total",
        "unit": "kW",
        "register": 0x0488,
        "scale": 0.01,
        "signed": True,
    },
    {
        "name": "grid_voltage_l1",
        "unit": "V",
        "register": 0x048D,
        "scale": 0.1,
        "signed": True,
    },
    {
        "name": "grid_current_l1",
        "unit": "A",
        "register": 0x048E,
        "scale": 0.01,
        "signed": True,
    },
    {
        "name": "grid_voltage_l2",
        "unit": "V",
        "register": 0x0498,
        "scale": 0.1,
        "signed": True,
    },
    {
        "name": "grid_current_l2",
        "unit": "A",
        "register": 0x0499,
        "scale": 0.01,
        "signed": True,
    },
    {
        "name": "grid_voltage_l3",
        "unit": "V",
        "register": 0x04A3,
        "scale": 0.1,
        "signed": True,
    },
    {
        "name": "grid_current_l3",
        "unit": "A",
        "register": 0x04A4,
        "scale": 0.01,
        "signed": True,
    },
    # Load Parameters
    {
        "name": "load_frequency",
        "unit": "Hz",
        "register": 0x0507,
        "scale": 0.01,
        "signed": False,
    },
    {
        "name": "load_power_total",
        "unit": "kW",
        "register": 0x504,
        "scale": 0.01,
        "signed": True,
    },
    {
        "name": "load_voltage_l1",
        "unit": "V",
        "register": 0x050A,
        "scale": 0.1,
        "signed": True,
    },
    {
        "name": "load_current_l1",
        "unit": "A",
        "register": 0x050B,
        "scale": 0.01,
        "signed": True,
    },
    {
        "name": "load_voltage_l2",
        "unit": "V",
        "register": 0x0512,
        "scale": 0.1,
        "signed": True,
    },
    {
        "name": "load_current_l2",
        "unit": "A",
        "register": 0x0513,
        "scale": 0.01,
        "signed": True,
    },
    {
        "name": "load_voltage_l3",
        "unit": "V",
        "register": 0x051A,
        "scale": 0.1,
        "signed": True,
    },
    {
        "name": "load_current_l3",
        "unit": "A",
        "register": 0x051B,
        "scale": 0.01,
        "signed": True,
    },
    # Battery Parameters
    #  battery 1
    {
        "name": "bat1_voltage",
        "unit": "V",
        "register": 0x604,
        "scale": 0.1,
        "signed": True,
    },
    {
        "name": "bat1_current",
        "unit": "A",
        "register": 0x605,
        "scale": 0.01,
        "signed": True,
    },
    {
        "name": "bat1_power",
        "unit": "kW",
        "register": 0x606,
        "scale": 0.01,
        "signed": True,
    },
    {
        "name": "bat1_temp",
        "unit": "dC",
        "register": 0x607,
        "scale": 1.0,
        "signed": True,
    },
    {
        "name": "bat1_soc",
        "unit": "percent",
        "register": 0x608,
        "scale": 0.01,
        "signed": False,
    },
    {
        "name": "bat1_soh",
        "unit": "percent",
        "register": 0x609,
        "scale": 0.01,
        "signed": False,
    },
    #  battery 2
    {
        "name": "bat2_voltage",
        "unit": "V",
        "register": 0x60B,
        "scale": 0.1,
        "signed": True,
    },
    {
        "name": "bat2_current",
        "unit": "A",
        "register": 0x60C,
        "scale": 0.01,
        "signed": True,
    },
    {
        "name": "bat2_power",
        "unit": "kW",
        "register": 0x60D,
        "scale": 0.01,
        "signed": True,
    },
    {
        "name": "bat2_temp",
        "unit": "dC",
        "register": 0x60E,
        "scale": 1.0,
        "signed": True,
    },
    {
        "name": "bat2_soc",
        "unit": "percent",
        "register": 0x60F,
        "scale": 0.01,
        "signed": False,
    },
    {
        "name": "bat2_soh",
        "unit": "percent",
        "register": 0x610,
        "scale": 0.01,
        "signed": False,
    },
    # PV Parameters
    {
        "name": "pv1_power",
        "unit": "kW",
        "register": 0x0586,
        "scale": 0.01,
        "signed": True,
    },
    {
        "name": "pv2_power",
        "unit": "kW",
        "register": 0x0589,
        "scale": 0.01,
        "signed": True,
    },
    {
        "name": "pv1_voltage",
        "unit": "V",
        "register": 0x0584,
        "scale": 0.1,
        "signed": True,
    },
    {
        "name": "pv1_current",
        "unit": "A",
        "register": 0x0585,
        "scale": 0.01,
        "signed": True,
    },
    {
        "name": "pv2_voltage",
        "unit": "V",
        "register": 0x0587,
        "scale": 0.1,
        "signed": True,
    },
    {
        "name": "pv2_current",
        "unit": "A",
        "register": 0x0588,
        "scale": 0.01,
        "signed": True,
    },
    # System Parameters
    {
        "name": "ambient1_temperature",
        "unit": "dC",
        "register": 0x0418,
        "scale": 1,
        "signed": True,
    },
    {
        "name": "ambient2_temperature",
        "unit": "dC",
        "register": 0x0419,
        "scale": 1,
        "signed": True,
    },
    {
        "name": "radiator1_temperature",
        "unit": "dC",
        "register": 0x041A,
        "scale": 1,
        "signed": True,
    },
    {
        "name": "radiator2_temperature",
        "unit": "dC",
        "register": 0x041B,
        "scale": 1,
        "signed": True,
    },
    {
        "name": "radiator3_temperature",
        "unit": "dC",
        "register": 0x041C,
        "scale": 1,
        "signed": True,
    },
    {
        "name": "radiator4_temperature",
        "unit": "dC",
        "register": 0x041D,
        "scale": 1,
        "signed": True,
    },
    {
        "name": "radiator5_temperature",
        "unit": "dC",
        "register": 0x041E,
        "scale": 1,
        "signed": True,
    },
    {
        "name": "radiator6_temperature",
        "unit": "dC",
        "register": 0x041F,
        "scale": 1,
        "signed": True,
    },
    {
        "name": "module1_temperature",
        "unit": "dC",
        "register": 0x0420,
        "scale": 1,
        "signed": True,
    },
    {
        "name": "module2_temperature",
        "unit": "dC",
        "register": 0x0421,
        "scale": 1,
        "signed": True,
    },
    {
        "name": "module3_temperature",
        "unit": "dC",
        "register": 0x0422,
        "scale": 1,
        "signed": True,
    },
    {
        "name": "system_status",
        "unit": "enum",
        "register": 0x0404,
        "scale": 1,
        "signed": False,
    },
]

# Create Prometheus metrics
metrics = {}
for sensor in SENSORS:
    metrics[sensor["name"]] = Gauge(
        sensor["name"],
        f"{sensor['name'].replace('_', ' ').title()}",
        unit=sensor["unit"],
    )

start_http_server(9998)
modbus._auto_reconnect = True

fails = 0
while True:
    try:
        for sensor in SENSORS:
            reg = sensor["register"]
            value = (
                modbus.read_holding_register_formatted(reg, 1, signed=sensor["signed"])
                * sensor["scale"]
            )
            metrics[sensor["name"]].set(value)
        time.sleep(10)
        fails = 0
    except Exception as e:
        fails += 1
        if fails > 11:
            modbus.disconnect()
            modbus = PySolarmanV5(IP_OF_THE_INVERTER, SERIAL_NUMBER, port=PORT)  #
            modbus._auto_reconnect = True
        print(f"Error reading registers: {e}")
        time.sleep(12)  # Wait longer before retrying after error
