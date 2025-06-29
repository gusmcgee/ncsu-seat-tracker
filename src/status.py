"""
Course seat availability status representation.

Defines the Status class for storing and managing course seat availability data.
"""

from .course import Course
import time
from typing import Self


class Status:
    """
    Represents seat availability status for a course at a specific time.

    Attributes:
        course (Course): The course this status belongs to.
        status (str | None): Current enrollment status (e.g., "Open", "Waitlist").
        open_seats (int | None): Number of available seats.
        total_seats (int | None): Total number of seats in the course.
        waitlist_seats (int | None): Number of waitlist seats available.
        time_stamp (float): Unix timestamp when status was recorded.
    """

    def __init__(
        self,
        course: Course,
        status: str | None,
        open_seats: int | None,
        total_seats: int | None,
        waitlist_seats: int | None = None
    ):
        """
        Initialize a Status instance with seat availability data.

        Args:
            course (Course): The course this status represents.
            status (str | None): Current enrollment status.
            open_seats (int | None): Number of available seats.
            total_seats (int | None): Total number of seats.
            waitlist_seats (int | None): Number of waitlist seats available.
            time_stamp (float): Unix timestamp (defaults to current time).
        """
        self.course = course
        self.status = status
        self.open_seats = open_seats
        self.total_seats = total_seats
        self.waitlist_seats = waitlist_seats
        self.time_stamp = time.time()

    def get_status_dict(self) -> dict:
        """
        Convert status data to dictionary format for storage to JSON file.

        Returns:
            dict: Dictionary containing all status information.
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
        Return a formatted string representation of the status.

        Returns:
            str: Multi-line string showing status, seats, and waitlist info.
        """

        return_msg = (
            f"Status: {self.status}\n" f"Seats: {self.open_seats}/{self.total_seats}\n"
        )

        if self.waitlist_seats is not None:
            return_msg += f"Waitlist: {self.waitlist_seats}\n"

        return return_msg

    def __bool__(self) -> bool:
        """
        Return True if any status information is available.

        Returns:
            bool: True if status contains meaningful data.
        """
        return any(
            [
                bool(self.status),
                bool(self.open_seats),
                bool(self.total_seats),
                bool(self.waitlist_seats),
            ]
        )

    def __eq__(self, other: Self) -> bool:
        """
        Check equality between two Status objects.

        Returns:
            bool: True if all status fields are equal excluding timestamp.
        """
        return all(
            [
                self.course == other.course,
                self.open_seats == other.open_seats,
                self.status == other.status,
                self.total_seats == other.total_seats,
                self.waitlist_seats == other.waitlist_seats,
            ]
        )
