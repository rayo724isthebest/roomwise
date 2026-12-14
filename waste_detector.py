from datetime import timedelta


class WasteDetector:
    \"\"\"Flags sustained power use after the occupancy estimate becomes vacant.\"\"\"

    def __init__(self, confirmation_seconds: int, power_threshold_watts: float):
        self.confirmation_time = timedelta(seconds=confirmation_seconds)
        self.power_threshold = power_threshold_watts
        self.possible_waste_since = None

    def check(self, occupied, power_w: float, now) -> str:
        consuming_power = power_w > self.power_threshold

        if occupied is None:
            self.possible_waste_since = None
            return "Waiting for occupancy information"

        if occupied:
            self.possible_waste_since = None
            return "Normal usage" if consuming_power else "Occupied, device off"

        if not consuming_power:
            self.possible_waste_since = None
            return "Room estimated vacant; device off"

        if self.possible_waste_since is None:
            self.possible_waste_since = now

        if now - self.possible_waste_since >= self.confirmation_time:
            return "POTENTIAL ENERGY WASTE"

        return "Checking possible energy waste..."
