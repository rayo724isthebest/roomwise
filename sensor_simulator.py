from dataclasses import dataclass
from datetime import datetime
import time


@dataclass
class SensorReading:
    timestamp: datetime
    motion_detected: bool
    voltage_v: float
    current_ma: float
    power_w: float
    source: str = "SIMULATED"


class SensorSimulator:
    \"\"\"Creates example readings for development without physical sensors.

    The first 20 seconds simulate a person moving around. After that, the
    room is treated as having no new motion while the test device remains on.
    \"\"\"

    def __init__(self):
        self.started_at = time.monotonic()

    def read(self) -> SensorReading:
        elapsed = time.monotonic() - self.started_at

        # Simulate brief motion pulses during the first 20 seconds.
        motion_detected = elapsed < 20 and int(elapsed) % 5 == 0

        # Simulated low-voltage DC device: 5 V and 500 mA = 2.5 W.
        voltage_v = 5.0
        current_ma = 500.0
        power_w = voltage_v * (current_ma / 1000.0)

        return SensorReading(
            timestamp=datetime.now(),
            motion_detected=motion_detected,
            voltage_v=voltage_v,
            current_ma=current_ma,
            power_w=power_w,
        )
