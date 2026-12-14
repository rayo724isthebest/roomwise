import csv
from pathlib import Path

COLUMNS = [
    "timestamp", "source", "motion_detected", "occupied",
    "voltage_v", "current_ma", "power_w", "interval_energy_kwh",
    "total_energy_kwh", "estimated_cost", "status"
]


def append_reading(file_path, row):
    path = Path(file_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    write_header = not path.exists() or path.stat().st_size == 0

    with path.open("a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS)
        if write_header:
            writer.writeheader()
        writer.writerow(row)
