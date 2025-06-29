"""
Record keeping module for tracking course seat availability changes.

Manages storage of course status history and detects changes
between current and previous seat availability data.
"""

from .course import Course, course_dict_decoder
from pathlib import Path
from .status import Status
from .probe import Probe
from collections import defaultdict
from typing import TypeAlias
import json
import os

DataDict: TypeAlias = dict[str, str | int | float | None]


class RecordKeeper:
    """
    Manages course status tracking and change detection.

    Stores course seat availability history in JSON format and identifies
    when status changes occur between checks.

    Attributes:
        courses (list[Course]): List of courses to monitor.
        record_path (str): Path to the JSON file storing status history.
        pause_between (float): Delay between course checks in seconds.
        probe (Probe): Web scraper for checking current course statuses.
    """

    def __init__(
        self, courses: list[Course], record_path: str, pause_between: float = 0
    ):
        """
        Initialize RecordKeeper with courses and storage configuration.

        Args:
            courses (list[Course]): List of courses to monitor.
            record_path (str): Path to JSON file for storing status history.
            pause_between (float): Delay between course checks in seconds.
        """
        self.courses = courses
        self.record_path = record_path
        self.pause_between = pause_between
        self.probe = Probe(courses, self.pause_between)

    def get_current_statuses(self) -> list[Status]:
        """
        Retrieve current seat availability for all tracked courses.

        Returns:
            list[Status]: Current status for each course.
        """
        with self.probe as p:
            current_status_list = p.probe_courses()

        return current_status_list

    def _extract_old_status(self, course_record_dict: dict):
        """
        Extract the most recent status from a course's record history.

        Args:
            course_record_dict (dict): Dictionary containing course info and record history.

        Returns:
            Status | None: Most recent status or None if no history exists.
        """
        course = course_dict_decoder(course_record_dict["course"])
        try:
            status_dict = course_record_dict["record"][-1]
        except IndexError:
            return None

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
            waitlist_seats
        )
        status.time_stamp = time_stamp
        return status

    def _updated_record(
        self, record: defaultdict
    ) -> list[tuple[str, Course, Status | None, Status | None]]:
        """
        Update status records and identify changes.

        Compares current statuses with stored history and updates the record
        with new status information.

        Args:
            record (defaultdict): Existing status record data.

        Returns:
            list[tuple[str, Course, Status | None, Status | None]]:
                List of status changes with format (change_type, course, old_status, new_status).
        """
        updated_statuses = self.get_current_statuses()
        status_changes = []

        for new_status in updated_statuses:
            course_key = str(new_status.course)
            course_info = record[course_key]
            course_record = course_info["record"]
            course_dict = course_info["course"]
            course = new_status.course

            old_status = self._extract_old_status(course_info)

            # Common case... course exists and has a history
            if old_status and new_status and old_status != new_status:
                status_changes.append(("status update", course, old_status, new_status))
                course_record.append(new_status.get_status_dict())

            # probe was successful... adding a new course or course didn't exist but now does
            elif not old_status and new_status:
                status_changes.append(("course added", course, None, new_status))
                course_record.append(new_status.get_status_dict())

                course_from_info = course_dict_decoder(course_dict)
                if not course_from_info:
                    course_dict.update(course.generate_dict())

            # Course disappeared
            elif old_status and not new_status:
                status_changes.append(("course disappeared", course, old_status, None))
                course_record.append(new_status.get_status_dict())

            # Course has never existed but user must be notified... they added a non-existent course
            elif old_status is None and not new_status:
                status_changes.append(("doesn't exist", course, None, new_status))
                course_record.append(new_status.get_status_dict())

                course_from_info = course_dict_decoder(course_dict)
                if not course_from_info:
                    course_dict.update(course.generate_dict())

        with open(self.record_path, "w") as f:
            json.dump(record, f, indent=2)

        return status_changes

    def check_and_save_statuses(
        self,
    ) -> list[tuple[str, Course, Status | None, Status | None]]:
        """
        Check current course statuses and save changes to record file.

        Loads existing status records, checks for changes, and updates the
        JSON file with statuses that have changed.

        Returns:
            list[tuple[str, Course, Status | None, Status | None]]:
                List of detected status changes.
        """
        status_changes = []
        path_obj = Path(self.record_path)
        path_obj.touch()

        def format():
            return {
                "course": {
                    "subjectCode": "",
                    "number": "",
                    "section": "",
                    "term": "",
                },
                "record": [],
            }

        if os.path.getsize(self.record_path) == 0:
            record = defaultdict(format)
        else:
            with open(self.record_path, "r") as f:
                record = defaultdict(format, json.load(f))

        status_changes = self._updated_record(record)

        return status_changes
