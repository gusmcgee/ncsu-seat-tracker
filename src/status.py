from .course import Course
import time
from typing import Self


class Status:
    """
    Represents the enrollment status of a course at a specific point in time.

    This class encapsulates all relevant enrollment information for a course,
    including its open/closed/waitlist/reserved status, number of available seats, total capacity,
    waitlist seats (if applicable), and a timestamp of when the status was created.

    Attributes:
        course (Course): The course this status pertains to.
        status (str): The enrollment status ("Open", "Closed", "Waitlisted", "Reserved").
        open_seats (int): The number of available seats.
        total_seats (int): The total capacity of the course.
        waitlist_seats (int | None): The number of waitlist positions, or None if no waitlist.
        time_stamp (float): Unix timestamp when this status was recorded.
    """

    def __init__(
        self,
        course: Course,
        status: str | None,
        open_seats: int | None,
        total_seats: int | None,
        waitlist_seats: int | None = None,
        time_stamp: float = time.time(),
    ):
        """
        Creates a status object with enrollment information and records the current timestamp.

        Args:
            course (Course): The course this status pertains to.
            status (str): The enrollment status ("Open", "Closed", "Waitlisted", "Reserved").
            open_seats (str): The number of available seats as a string.
            total_seats (str): The total capacity of the course as a string.
            waitlist_seats (str): The number of waitlist positions, or empty string if no waitlist.
            time_stamp (float, optional): Unix timestamp when this status was recorded.
        """
        self.course = course
        self.status = status
        self.open_seats = open_seats
        self.total_seats = total_seats
        self.waitlist_seats = waitlist_seats
        self.time_stamp = time_stamp

    def get_status_dict(self) -> dict:
        """
        Convert the status information to a dictionary format.

        Returns:
            dict: A dictionary containing the status information with the following keys:
                - "status": The enrollment status ("Open", "Closed", "Waitlist", "Reserved").
                - "timeStamp": Unix timestamp when this status was recorded.
                - "openSeats": Number of available seats.
                - "totalSeats": Total capacity of the course.
                - "waitListSeats": Number of waitlist positions, or None if no waitlist.
        """
        return {
            "status": self.status,
            "timeStamp": self.time_stamp,
            "openSeats": self.open_seats,
            "totalSeats": self.total_seats,
            "waitlistSeats": (
                self.waitlist_seats
                if self.waitlist_seats or self.waitlist_seats == 0
                else None
            ),
        }

    def __str__(self):
        """
        Creates a formatted string containing the enrollment status,
        number of open seats, total seats, and waitlist information
        (if applicable).

        Returns:
            str: A formatted string representation of the status,
                 (e.g.: "Status: Waitlist | Open Seats: 0 | Total Seats: 30 | Waitlist: 2",
                 "Status: Open | Open Seats: 5 | Total Seats: 30"
        """

        return_msg = (
            f"Status: {self.status}\n" f"Seats: {self.open_seats}/{self.total_seats}\n"
        )

        if self.waitlist_seats is not None:
            return_msg += f"Waitlist: {self.waitlist_seats}\n"

        return return_msg

    def __bool__(self) -> bool:
        return any(
            [
                bool(self.status),
                bool(self.open_seats),
                bool(self.total_seats),
                bool(self.waitlist_seats),
            ]
        )

    def __eq__(self, other: Self) -> bool:
        return all(
            [
                self.course == other.course,
                self.open_seats == other.open_seats,
                self.status == other.status,
                self.total_seats == other.total_seats,
                self.waitlist_seats == other.waitlist_seats,
            ]
        )
