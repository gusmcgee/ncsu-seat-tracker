import json
from typing import Self


class Course:
    """
    Represents an NC State course with identifying information.

    This class encapsulates the key identifiers for a course, including the
    subject code, course number, section, and term.

    Attributes:
        subject_code (str): The department or subject code (e.g., "CSC").
        number (str): The course number (e.g., "316").
        section (str): The section identifier (e.g., "001").
        term (str): The academic term identifier (e.g., "2025 Fall Term").
    """

    def __init__(self, subject_code: str, number: str, section: str, term: str):
        """
        Initialize a Course instance with identifying information.

        Args:
            subject_code (str): The department or subject code (e.g., "CSC").
            number (str): The course number (e.g., "316").
            section (str): The section identifier (e.g., "001").
            term (str): The academic term identifier (e.g., "2025 Fall Term").
        """
        self.subject_code = subject_code
        self.number = number
        self.section = section
        self.term = term

    def __str__(self):
        """
        Return a string representation of the course.

        Returns:
            str: A formatted string with the academic term, subject code, course number and section
                 (e.g., "CSC 316-001 | 2025 Fall Term").
        """
        return f"{self.subject_code} {self.number}-{self.section}, {self.term}"

    def __eq__(self, other: Self) -> bool:
        return all(
            [
                self.subject_code == other.subject_code,
                self.number == other.number,
                self.section == other.section,
                self.term == other.term,
            ]
        )

    def __bool__(self):
        return all(
            [
                self.subject_code,
                self.number,
                self.section,
            ]
        )

    def generate_dict(self):
        return {
            "subjectCode": self.subject_code,
            "number": self.number,
            "section": self.section,
            "term": self.term,
        }


def course_dict_decoder(course_dict: dict) -> Course:
    return Course(
        course_dict["subjectCode"],
        course_dict["number"],
        course_dict["section"],
        course_dict["term"],
    )


def create_course_list(course_list_json_path: str) -> list[Course]:

    courses = []
    with open(course_list_json_path) as f:
        courses_json = json.load(f)

    for course_dict in courses_json:
        courses.append(course_dict_decoder(course_dict))

    return courses
