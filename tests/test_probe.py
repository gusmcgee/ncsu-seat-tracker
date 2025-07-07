from src.probe import Probe
from src.course import Course
import pytest


@pytest.fixture
def course():
    """Test course: CSC 316-001, 2025 Fall Term."""
    return Course("NOT_A_CODE", "316", "001", "2025 Fall Term")


def test_probe_courses_nonexistent_course(course):
    """Test that Probe returns a course that evaluates to False for nonexistent courses."""
    with Probe([course]) as p:
        assert not bool(p.probe_courses()[0])
