"""
Course management module for NC State seat tracker.

Provides the Course class and functions to create Course instances from JSON data.
"""

import json
from typing import Self


class Course:
    """
    Represents an NC State course with identifying information.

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
            str: A formatted string with subject code, course number, section, and term
                 (e.g., "CSC 316-001, 2025 Fall Term").
        """
        return f"{self.subject_code} {self.number}-{self.section}, {self.term}"

    def __eq__(self, other: Self) -> bool:
        """
        Checks for equality between this Course object and another.

        Args:
            other (Course): The other course to compare.

        Returns:
            bool: True if subject_code, number, section and term are equal. Otherwise False.
        """
        return all(
            [
                self.subject_code == other.subject_code,
                self.number == other.number,
                self.section == other.section,
                self.term == other.term,
            ]
        )

    def __bool__(self):
        """
        Return the boolean value of the Course object.

        A Course is considered "truthy" if it has non-empty values for
        subject_code, number, and section. The term is not checked as
        it may be optional in some contexts.

        Returns:
            bool: True if subject_code, number, and section are all non-empty,
                  False otherwise.
        """
        return all(
            [
                self.subject_code,
                self.number,
                self.section,
            ]
        )

    def generate_dict(self):
        """
        Generate a dictionary representation of the Course object.

        Returns:
            dict: A dictionary containing the course information with keys:
                - "subjectCode": The department or subject code
                - "number": The course number
                - "section": The section identifier
                - "term": The academic term
        """
        return {
            "subjectCode": self.subject_code,
            "number": self.number,
            "section": self.section,
            "term": self.term,
        }


def course_dict_decoder(course_dict) -> Course:
    """
    Create a Course object from a dictionary representation.

    Args:
        course_dict (dict): A dictionary containing course information with keys:
            - "subjectCode": The department or subject code
            - "number": The course number
            - "section": The section identifier
            - "term": The academic term

    Returns:
        Course: A Course object created from the dictionary data.
    """
    return Course(
        course_dict["subjectCode"],
        course_dict["number"],
        course_dict["section"],
        course_dict["term"],
    )


def create_course_list(course_list_json_path: str) -> list[Course]:
    """
    Create a list of Course objects from a JSON file using course_dict_decoder.

    Args:
        course_list_json_path (str): Path to the JSON file containing course data.
            The JSON should contain an array of objects, where each object has
            the keys: "subjectCode", "number", "section", and "term".

    Returns:
        list[Course]: A list of Course objects created from the JSON data.

    Raises:
        json.JSONDecodeError: If the file is empty or contains invalid JSON.
    """
    courses = []
    with open(course_list_json_path) as f:
        try:
            courses_json = json.load(f)
        except json.JSONDecodeError as e:
            raise json.JSONDecodeError(
                f"{course_list_json_path} is empty or contains invalid JSON",
                e.doc,
                e.pos,
            ) from e

    for course_dict in courses_json:
        courses.append(course_dict_decoder(course_dict))

    return courses
