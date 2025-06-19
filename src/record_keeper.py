from course import Course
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

    def __init__(self, courses: list[Course], record_path: str, pause_between: float=0):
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

    def _status_has_changed(self, old_dict: dict, new_dict: dict) -> bool:
        """
        Compare two status dictionaries to determine if any relevant fields have changed.

        Compares the status, open seats, total seats, and waitlist seats
        fields between the old and new dictionaries. Ignores the timestamp.

        Args:
            old_dict (dict): The previous status dictionary.
            new_dict (dict): The current status dictionary.

        Returns:
            bool: True if any monitored fields have changed, False otherwise.
        """
        return (
            old_dict["status"] != new_dict["status"]
            or old_dict["openSeats"] != new_dict["openSeats"]
            or old_dict["totalSeats"] != new_dict["totalSeats"]
            or old_dict["waitListSeats"] != new_dict["waitListSeats"]
        )

    def _updated_record(
        self, record: defaultdict
    ) -> list[tuple[Course, DataDict | None, DataDict | None]]:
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

        for status in updated_statuses:
            course_str = str(status.course)
            course_record_dicts = record[course_str]

            # Handle course that couldn't be found
            if not status:
                if course_record_dicts:
                    status_changes.append(
                        (status.course, course_record_dicts[-1], None)
                    )
                else:
                    status_changes.append(
                        (status.course, None, None)
                    )
                continue
                
            new_status_dict = status.get_status_dict()

            # Check if any element of the status has changed since last check
            # before appending updated status
            if course_record_dicts:
                status_has_changed = self._status_has_changed(
                    course_record_dicts[-1], new_status_dict
                )
                if status_has_changed:
                    status_changes.append(
                        (status.course, course_record_dicts[-1], new_status_dict)
                    )
                    course_record_dicts.append(new_status_dict)
            else:
                course_record_dicts.append(new_status_dict)
                status_changes.append((status.course, None, new_status_dict))
        
        with open(self.record_path, "w") as f:
            json.dump(record, f, indent=2)

        return status_changes

    def check_and_save_statuses(self) -> list[tuple[Course, DataDict | None, DataDict | None]]:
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

        if os.path.getsize(self.record_path) == 0:
            record = defaultdict(list)
        else:
            with open(self.record_path, "r") as f:
                record = defaultdict(list, json.load(f))

        status_changes = self._updated_record(record)

        return status_changes
