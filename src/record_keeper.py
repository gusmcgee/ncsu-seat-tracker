from course import Course, course_dict_decoder
from pathlib import Path
from status import Status
from probe import Probe
from collections import defaultdict
from typing import TypeAlias
import json
import os

DataDict: TypeAlias = dict[str, str | int | float | None]


class RecordKeeper:
    """
    Manages the tracking and recording of course status data.

    This class is responsible for probing courses for their current status,
    determining if statuses have changed, recording those changes to a file,
    and providing access to status change information.

    Attributes:
        courses (list[Course]): List of Course objects to monitor.
        record_path (str): Path to the JSON file where status records are stored.
        probe (Probe): Probe instance used to fetch current course statuses.
        pause_between (float): A time in seconds to pause between probing each course.
    """

    def __init__(
        self, courses: list[Course], record_path: str, pause_between: float = 0
    ):
        """
        Initialize the RecordKeeper with courses to monitor, a record file path, and a probe used to check courses.

        Args:
            courses (list[Course]): List of Course objects to monitor for status changes.
            record_path (str): Path to the JSON file where status records will be stored.
            pause_between (float, optional): A time in seconds to pause between probing each course.
        """
        self.courses = courses
        self.record_path = record_path
        self.pause_between = pause_between
        self.probe = Probe(courses, self.pause_between)

    def get_current_statuses(self) -> list[Status]:
        """
        Retrieve current status information for all monitored courses. Uses the Probe instance to fetch the most recent status information.

        Returns:
            list[Status]: A list of Status objects containing current course status information.
        """
        with self.probe as p:
            current_status_list = p.probe_courses()

        return current_status_list

    def _extract_old_status(self, course_record_dict: defaultdict):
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
            waitlist_seats,
            time_stamp=time_stamp,
        )
        return status

    def _updated_record(
        self, record: defaultdict
    ) -> list[tuple[str, Course, Status | None, Status | None]]:
        """
        Checks if the courses status information has changed. If it has the changes are added to the record and

        This internal method:
        1. Gets the current status for all courses
        2. For each course, compares the new status with the most recent recorded status
        3. If a change is detected, updates the record and adds the change to the returned list
        4. For courses with no previous record, adds the initial status

        Args:
            record (defaultdict): The current record dictionary mapping course strings to
                                 lists of status dictionaries.

        Returns:
            tuple[dict[str, list[DataDict]], list[tuple[Course, DataDict, DataDict]]]:
                A tuple containing:
                    - A dictionary mapping course names to status information.
                    - A list of tuples representing status changes, where each tuple is formated (Course, old_status, new_status).
                      For new courses, old_status will be None.
        """
        updated_statuses = self.get_current_statuses()
        status_changes = []

        for new_status in updated_statuses:
            course_key = str(new_status.course)
            course_info = record[course_key]
            course_record = course_info["record"]
            course_dict = course_info["course"]
            course = new_status.course

            course_record_dict = record[course_key]

            old_status = self._extract_old_status(course_record_dict)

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
        Checks for status changes in the record file, updates the record, and saves it.

        This method performs the following steps:
        1. Ensures the record file exists, creating it if necessary.
        2. Loads the existing record from the file, or initializes a new record if the file is empty.
        3. Determines any status changes by comparing the current state to the record.
        4. Updates every course in the record file that has expereinced a change of status and saves the record back to the file
        5. Returns a list of tuples each containig a course, and status dicts representing any changes of status. The tuples are formated (Course, old status, new status)
        or (Course, null, new status) if this is the first status recording.
        Returns:
            list[tuple[Course, DataDict, DataDict]]:
                A list of tuples, each containing the course, previous and current data dictionaries for course whose status has changed.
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
