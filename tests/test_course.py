from src.course import Course, create_course_list, course_dict_decoder
import pytest


def courses():
    """Fixture providing sample Course objects for testing."""
    c1 = Course("CSC", "236", "001", "2025 Fall Term")
    c2 = Course("PSE", "493", "001", "2025 Fall Term")
    c3 = Course("BUS", "225", "602", "2025 Fall Term")
    return c1, c2, c3


courses = pytest.fixture(scope="module")(courses)


def test_course_init_and_str(courses):
    """Test Course initialization and string representation."""
    course = courses[0]
    assert course.subject_code == "CSC"
    assert course.number == "236"
    assert course.section == "001"
    assert course.term == "2025 Fall Term"
    assert str(course) == "CSC 236-001, 2025 Fall Term"


def test_course_equality(courses):
    """Test Course equality and inequality."""
    c1 = courses[0]
    c2 = courses[1]
    c3 = Course("CSC", "236", "001", "2025 Fall Term")
    assert c1 == c3
    assert c1 != c2


def test_course_bool():
    """Test Course truthiness based on required fields."""
    assert Course("CSC", "316", "001", "2025 Fall Term")
    assert not Course("", "316", "001", "2025 Fall Term")
    assert not Course("CSC", "", "001", "2025 Fall Term")
    assert not Course("CSC", "316", "", "2025 Fall Term")


def test_generate_dict(courses):
    """Test Course.generate_dict returns correct dictionary."""
    course = courses[0]
    d = course.generate_dict()
    assert d == {
        "subjectCode": "CSC",
        "number": "236",
        "section": "001",
        "term": "2025 Fall Term",
    }


def test_create_course_list(courses):
    """Test create_course_list loads Course objects from JSON file."""
    generated_courses = create_course_list("test-files/course_list.json")
    assert generated_courses == list(courses)


def test_course_dict_decoder(courses):
    """Test course_dict_decoder creates Course from dictionary."""
    c1 = courses[0]
    course_dict = {
        "subjectCode": "CSC",
        "number": "236",
        "section": "001",
        "term": "2025 Fall Term",
    }
    course_from_dict = course_dict_decoder(course_dict)
    assert course_from_dict == c1
