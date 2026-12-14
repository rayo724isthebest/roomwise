# Smart Campus Energy Saver

## Project summary
This project is a prototype that looks for possible electricity waste in a campus
room. It compares an occupancy estimate based on recent motion with electrical
power readings from a monitored device. If the room has been estimated vacant
for a configured period while the device continues drawing power, the program
creates a **Potential Energy Waste** alert and logs the readings.

## Important limitation
The starter version uses simulated data so it can be developed for $0 without
hardware. Simulated readings are not evidence of actual energy use on campus.
Motion is also only a proxy for occupancy: a person sitting still may not trigger
a motion sensor. Alerts therefore mean potential waste, not confirmed waste.

## Run it (Mac/Linux)
1. Install Python 3.
2. Open Terminal and move into this project folder.
3. Create and activate a virtual environment:
   `python3 -m venv .venv`
   `source .venv/bin/activate`
4. Install dependencies:
   `pip install -r requirements.txt`
5. Start the simulator:
   `python3 main.py`
6. In a second Terminal window, activate the same environment and run:
   `streamlit run dashboard.py`

On Windows, use `python` instead of `python3`, and activate with
`.venv\\Scripts\\activate`.

Press Ctrl+C to stop the simulator. The readings are saved in
`data/energy_readings.csv`.

## Run tests
From the project folder:
`python3 -m unittest discover -s tests`

## Main files
- `main.py`: coordinates the sensor simulation, occupancy estimate, energy math,
  alert logic, and logging.
- `sensor_simulator.py`: generates sample motion and power readings.
- `occupancy_tracker.py`: estimates occupancy from recent motion.
- `energy_calculator.py`: calculates power, energy, and estimated cost.
- `waste_detector.py`: flags sustained power use during estimated vacancy.
- `data_logger.py`: saves each reading to a CSV file.
- `dashboard.py`: displays metrics, alerts, and a power chart.
- `config.py`: controls timeouts, thresholds, sample interval, and example rate.

## How the calculations work
Power (watts) = voltage (volts) × current (amps).
Energy (kWh) = power (watts) × elapsed seconds ÷ 3,600,000.
Estimated cost = accumulated energy (kWh) × electricity rate ($/kWh).

The electricity rate in `config.py` is an example, not an official NC State rate.

## Future hardware version
A later version could use a motion sensor and a current/voltage sensor connected
to a microcontroller such as an ESP32. Start with a low-voltage DC test load.
Do not connect experimental circuits to campus wiring or exposed AC mains.
For real AC equipment, use approved enclosed metering equipment and supervision.
