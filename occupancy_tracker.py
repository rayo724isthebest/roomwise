from datetime import timedelta


class OccupancyTracker:
    \"\"\"Estimates occupancy from recent motion.

    This is an estimate, not proof that a room is empty. A person sitting
    still may not trigger a motion sensor.
    \"\"\"

    def __init__(self, vacancy_timeout_seconds: int):
        self.vacancy_timeout = timedelta(seconds=vacancy_timeout_seconds)
        self.last_motion_time = None

    def update(self, motion_detected: bool, now):
        if motion_detected:
            self.last_motion_time = now

        if self.last_motion_time is None:
            return None  # Unknown until the first motion event.

        return (now - self.last_motion_time) < self.vacancy_timeout
