import unittest
from datetime import datetime, timedelta

from energy_calculator import calculate_energy_kwh, calculate_power_w
from occupancy_tracker import OccupancyTracker
from waste_detector import WasteDetector


class ProjectLogicTests(unittest.TestCase):
    def test_power_calculation(self):
        self.assertAlmostEqual(calculate_power_w(5.0, 500.0), 2.5)

    def test_energy_calculation(self):
        # 100 W for one hour = 0.1 kWh.
        self.assertAlmostEqual(calculate_energy_kwh(100.0, 3600.0), 0.1)

    def test_occupancy_timeout(self):
        tracker = OccupancyTracker(10)
        start = datetime.now()
        self.assertTrue(tracker.update(True, start))
        self.assertFalse(tracker.update(False, start + timedelta(seconds=11)))

    def test_waste_requires_confirmation(self):
        detector = WasteDetector(10, 0.1)
        start = datetime.now()
        self.assertEqual(
            detector.check(False, 2.0, start),
            "Checking possible energy waste...",
        )
        self.assertEqual(
            detector.check(False, 2.0, start + timedelta(seconds=11)),
            "POTENTIAL ENERGY WASTE",
        )


if __name__ == "__main__":
    unittest.main()
