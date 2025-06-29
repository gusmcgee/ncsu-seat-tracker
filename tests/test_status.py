"""
Unit tests for the Status class.
"""

from src.status import Status
from src.course import Course
import pytest


@pytest.fixture()
def status_instance():
    """Create a Status instance with Open status and 5/125 seats."""
    course = Course("CSC", "216", "003", "2025 Fall Term")
    return Status(course, "Open", 5, 125, None)


def test_status_creation(status_instance):
    """Test creating a Status object."""
    course = Course("CSC", "216", "003", "2025 Fall Term")

    assert status_instance.course == course
    assert status_instance.status == "Open"
    assert status_instance.open_seats == 5
    assert status_instance.total_seats == 125
    assert status_instance.waitlist_seats is None


def test_get_status_dict():
    """Test converting Status to dictionary."""
    course = Course("CSC", "216", "003", "2025 Fall Term")
    status = Status(course, "Open", 5, 125)

    status_dict = status.get_status_dict()

    assert status_dict["status"] == "Open"
    assert status_dict["openSeats"] == 5
    assert status_dict["totalSeats"] == 125
    assert status_dict["waitlistSeats"] is None
    assert "timeStamp" in status_dict


def test_status_equality():
    """Test Status equality comparison."""
    course1 = Course("CSC", "216", "003", "2025 Fall Term")
    course2 = Course("CSC", "216", "003", "2025 Fall Term")

    status1 = Status(course1, "Open", 5, 125, None)
    status2 = Status(course2, "Open", 5, 125, None)
    status3 = Status(course2, "Closed", 0, 125, None)

    assert status1 == status2
    assert status1 != status3


def test_bool(status_instance):
    """Test Status boolean evaluation."""
    course = Course("CSC", "216", "003", "2025 Fall Term")
    false_status = Status(course, None, None, None, None)

    assert bool(status_instance) is True
    assert bool(false_status) is False


def test_str(status_instance):
    """Test Status string representation."""
    course = Course("CSC", "216", "003", "2025 Fall Term")
    status_with_waitlist = Status(course, "Waitlist", 0, 125, 4)

    assert str(status_with_waitlist) == "Status: Waitlist\nSeats: 0/125\nWaitlist: 4\n"
    assert str(status_instance) == "Status: Open\nSeats: 5/125\n"
