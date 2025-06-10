from pathlib import Path
from course import Course
import time
import json
import os


class Status:
    def __init__(
        self,
        course: Course,
        status: str,
        open_seats: str,
        total_seats: str,
        waitlist_seats: str,
    ):
        self.course = course
        self.status = status
        self.open_seats = open_seats
        self.total_seats = total_seats
        self.waitlist_seats = waitlist_seats
        self.time_stamp = time.time()

    def save_status(self, path: str) -> bool:

        try:
            path_obj = Path(path)
            path_obj.touch()

            if os.path.getsize(path) == 0:
                record = []
            else:
                with open(path, "r") as f:
                    record = json.load(f)

            record.append(self.status_dictionary())

            with open(path, "w") as f:
                json.dump(record, f, indent=2)

            return True

        except Exception:
            return False

    def status_dictionary(self) -> dict:
        return {
            "course": str(self.course),
            "status": self.status,
            "timeStamp": self.time_stamp,
            "openSeats": int(self.open_seats),
            "totalSeats": int(self.total_seats),
            "waitListSeats": int(self.waitlist_seats) if self.waitlist_seats else None,
        }

    def __str__(self):
        return_value = f"Status: {self.status} | Open Seats: {self.open_seats} | Total Seats: {self.total_seats}"

        if self.waitlist_seats:
            return_value += f" | Waitlist: {self.waitlist_seats}"

        return return_value
