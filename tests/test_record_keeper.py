from src.record_keeper import RecordKeeper
from src.course import Course
import pytest
import json

from src.status import Status


@pytest.fixture()
def test_file_path(tmp_path):
    """Create a temporary file path for testing record keeper operations."""
    return tmp_path / "test_records.json"


@pytest.fixture()
def record_keeper_instance(test_file_path):
    """Create a RecordKeeper instance with test course and temporary file path."""
    # Create a test course
    test_courses = [
        Course(subject_code="CSC", number="316", section="001", term="2025 Fall Term")
    ]

    return RecordKeeper(courses=test_courses, record_path=str(test_file_path))


def test_record_keeper_saves_to_file(record_keeper_instance, test_file_path):
    """Test that the record keeper properly saves status data to its file."""

    # Call check_and_save_statuses to trigger saving
    status_changes = record_keeper_instance.check_and_save_statuses()

    # Should return a list (even if empty)
    assert isinstance(status_changes, list)

    # Load and verify the saved data
    with open(test_file_path, "r") as f:
        status_record = json.load(f)

    # Should have one course record
    assert len(status_record) == 1

    # Check that course dict exists in record
    assert status_record["CSC 316-001, 2025 Fall Term"]

    status_data = status_record["CSC 316-001, 2025 Fall Term"]

    assert status_data["course"]
    assert status_data["record"]

    course_info = status_data["course"]
    status_info = status_data["record"][-1]

    # Ensure course data is correct
    assert course_info["subjectCode"] == "CSC"
    assert course_info["number"] == "316"
    assert course_info["section"] == "001"
    assert course_info["term"] == "2025 Fall Term"

    # Ensure record data is correct
    assert status_info["status"] in ["Waitlist", "Open", "Closed", "Reserved"]
    assert isinstance(status_info["timeStamp"], float)
    assert isinstance(status_info["totalSeats"], int) and status_info["totalSeats"] >= 0

    if status_info["waitlistSeats"] or status_info["waitlistSeats"] == 0:
        assert status_info["waitlistSeats"] >= 0


def test_record_keeper_add_course(record_keeper_instance):
    """Test that the record keeper properly displays status change for new course."""

    status_changes = record_keeper_instance.check_and_save_statuses()

    assert len(status_changes) == 1

    status_change_tuple = status_changes[0]

    assert len(status_change_tuple) == 4

    # Ensure status tuple content is as expected
    assert status_change_tuple[0] == "course added"
    assert isinstance(status_change_tuple[1], Course)
    assert status_change_tuple[2] is None
    assert isinstance(status_change_tuple[3], Status)


def test_record_keeper_extract_old_status(record_keeper_instance):
    """Test that record keeper properly extracts an old status from a status dictionary."""
    course = Course(
        subject_code="MA", number="341", section="001", term="2025 Fall Term"
    )

    # Record dict to test extraction method
    record_dict = {
        "course": {
            "subjectCode": "MA",
            "number": "341",
            "section": "001",
            "term": "2025 Fall Term",
        },
        "record": [
            {
                "status": "Waitlist",
                "timeStamp": 1751245437.1369212,
                "openSeats": 0,
                "totalSeats": 100,
                "waitlistSeats": 2,
            }
        ],
    }

    # Create Status object from record dictionary
    status_dict = record_dict["record"][-1]

    status_str = status_dict["status"]
    open_seats = status_dict["openSeats"]
    total_seats = status_dict["totalSeats"]
    waitlist_seats = status_dict["waitlistSeats"]
    time_stamp = status_dict["timeStamp"]

    status = Status(
        course,
        status_str,
        open_seats,
        total_seats,
        waitlist_seats,
    )
    status.time_stamp = time_stamp

    # Check that record keeper status matches
    assert status == record_keeper_instance._extract_old_status(record_dict)
