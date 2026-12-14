import time
from datetime import datetime

import config
from data_logger import append_reading
from energy_calculator import calculate_energy_kwh, calculate_cost
from occupancy_tracker import OccupancyTracker
from sensor_simulator import SensorSimulator
from waste_detector import WasteDetector


def main():
    sensor = SensorSimulator()
    occupancy = OccupancyTracker(config.VACANCY_TIMEOUT_SECONDS)
    detector = WasteDetector(
        config.WASTE_CONFIRMATION_SECONDS,
        config.POWER_THRESHOLD_WATTS,
    )

    previous_time = None
    total_energy_kwh = 0.0

    print("\\nSMART CAMPUS ENERGY SAVER")
    print("Mode: SIMULATION")
    print("Press Ctrl+C to stop. Readings are simulated, not real campus measurements.\\n")

    try:
        while True:
            reading = sensor.read()
            now = reading.timestamp

            elapsed = 0.0 if previous_time is None else (now - previous_time).total_seconds()
            previous_time = now

            # Avoid adding an unrealistic energy interval if the program pauses.
            elapsed = min(max(elapsed, 0.0), 5.0)

            estimated_occupied = occupancy.update(reading.motion_detected, now)
            interval_energy = calculate_energy_kwh(reading.power_w, elapsed)
            total_energy_kwh += interval_energy
            estimated_cost = calculate_cost(
                total_energy_kwh, config.ELECTRICITY_RATE_PER_KWH
            )
            status = detector.check(estimated_occupied, reading.power_w, now)

            row = {
                "timestamp": now.isoformat(timespec="seconds"),
                "source": reading.source,
                "motion_detected": reading.motion_detected,
                "occupied": estimated_occupied,
                "voltage_v": round(reading.voltage_v, 3),
                "current_ma": round(reading.current_ma, 3),
                "power_w": round(reading.power_w, 3),
                "interval_energy_kwh": interval_energy,
                "total_energy_kwh": total_energy_kwh,
                "estimated_cost": estimated_cost,
                "status": status,
            }
            append_reading(config.DATA_FILE, row)

            occupancy_label = (
                "UNKNOWN" if estimated_occupied is None
                else "OCCUPIED" if estimated_occupied
                else "VACANT (estimate)"
            )
            print(
                f"{now:%H:%M:%S} | motion={reading.motion_detected} "
                f"| room={occupancy_label} | power={reading.power_w:.2f} W "
                f"| energy={total_energy_kwh:.8f} kWh | {status}"
            )

            time.sleep(config.SAMPLE_INTERVAL_SECONDS)

    except KeyboardInterrupt:
        print("\\nStopped. Open the dashboard with: streamlit run dashboard.py")


if __name__ == "__main__":
    main()
