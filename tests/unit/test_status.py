"""
Unit tests for the Status class.
"""

from turtle import st
from status import Status
from course import Course
import pytest

@pytest.fixture()
def status_instance():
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
    status = Status(course, "Open", 5, 125, None)

    status_dict = status.get_status_dict()

    assert status_dict["status"] == "Open"
    assert status_dict["openSeats"] == 5
    assert status_dict["totalSeats"] == 125
    assert status_dict["waitListSeats"] is None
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
