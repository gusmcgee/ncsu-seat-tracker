import pytest
from src.course import Course
from src.status import Status
from src.sms_texter import create_messages


@pytest.fixture
def course():
    """Test course: CSC 316-001, 2025 Fall Term."""
    return Course("CSC", "316", "001", "2025 Fall Term")


@pytest.fixture
def status_1(course):
    """Closed course status with 0/85 seats."""
    return Status(course, "Closed", 0, 85, None)


@pytest.fixture
def status_2(course):
    """Open course status with 1/85 seats."""
    return Status(course, "Open", 1, 85, None)


@pytest.fixture
def falsy_status(course):
    """Empty status with None values."""
    return Status(course, None, None, None)


def test_create_message_for_status_update(course, status_1, status_2):
    """Test message for status change from Closed to Open."""
    status_change_tuple = ("status update", course, status_1, status_2)

    message = create_messages([status_change_tuple])[0]
    assert (
        message
        == "Status update for CSC 316-001, 2025 Fall Term:\nStatus: Closed → Open\nSeats: 0/85 → 1/85"
    )


def test_create_message_for_course_added(course, status_1):
    """Test message for newly added course."""
    course_added_tuple = ("course added", course, None, status_1)

    message = create_messages([course_added_tuple])[0]

    assert (
        message == "CSC 316-001, 2025 Fall Term added:\nStatus: Closed\nSeats: 0/85\n"
    )


def test_create_message_for_course_disappeared(course, status_1):
    """Test message for course that disappeared."""
    course_disappeared_tuple = ("course disappeared", course, status_1, None)

    message = create_messages([course_disappeared_tuple])[0]

    assert message == "CSC 316-001, 2025 Fall Term is no longer accessible."


def test_create_message_for_doesnt_exist(course, falsy_status):
    """Test message for non-existent course."""
    doesnt_exist_tuple = ("doesn't exist", course, None, falsy_status)

    message = create_messages([doesnt_exist_tuple])[0]

    assert message == "CSC 316-001, 2025 Fall Term doesn't exist."
