def calculate_power_w(voltage_v: float, current_ma: float) -> float:
    \"\"\"Calculate electrical power in watts from volts and milliamps.\"\"\"
    return voltage_v * (current_ma / 1000.0)


def calculate_energy_kwh(power_w: float, elapsed_seconds: float) -> float:
    \"\"\"Estimate energy for an interval: watts × seconds, converted to kWh.\"\"\"
    return max(0.0, power_w) * max(0.0, elapsed_seconds) / 3_600_000.0


def calculate_cost(energy_kwh: float, rate_per_kwh: float) -> float:
    return energy_kwh * rate_per_kwh
