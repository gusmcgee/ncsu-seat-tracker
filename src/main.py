from course import Course
from record_keeper import RecordKeeper
from typing import TypeAlias
from pathlib import Path
import os

from sms_texter import SMSTexter

DataDict: TypeAlias = dict[str, str | int | float | None]


def status_dict_to_str(status_dict: DataDict):
    return_value = (
        f"Status: {status_dict['status']}\n"
        f"Seats: {status_dict['openSeats']}/{status_dict['totalSeats']}\n"
    )

    if status_dict["waitListSeats"] is not None:
        return_value += f"Wait List: {status_dict['waitListSeats']}\n"

    return return_value


def create_message(status_changes: list[tuple[Course, DataDict, DataDict]]):
    messages = []

    for status_tuple in status_changes:
        course = status_tuple[0]
        old_status_dict = status_tuple[1]
        new_status_dict = status_tuple[2]

        if not old_status_dict:
            status_str = status_dict_to_str(new_status_dict)
            messages.append(f"\n{str(course)} added:\n{status_str}")
        else:
            new_status_str = status_dict_to_str(new_status_dict)
            messages.append(f"\n{str(course)} status update:\n{new_status_str}")

    return messages


def main():
    courses = []
    # courses.append(Course("CSC", "216", "002", "2025 Fall Term"))
    # courses.append(Course("CSC", "216", "003", "2025 Fall Term"))
    # courses.append(Course("CSC", "236", "001", "2025 Fall Term"))
    # courses.append(Course("PSE", "493", "001", "2025 Fall Term"))
    # courses.append(Course("BUS", "225", "602", "2025 Fall Term"))
    # courses.append(Course("BUS", "320", "601", "2025 Fall Term"))
    # courses.append(Course("BUS", "340", "303", "2025 Fall Term"))
    # courses.append(Course("BUS", "340", "304", "2025 Fall Term"))
    # courses.append(Course("BUS", "340", "306", "2025 Fall Term"))
    courses.append(Course("EA", "501", "601", "2025 Fall Term"))

    script_path = Path(__file__).resolve()

    src_folder_path = script_path.parent

    main_dir_path = src_folder_path.parent

    status_record_path = str(main_dir_path / "status_record.json")

    record_keeper = RecordKeeper(courses, status_record_path, 0)

    status_changes = record_keeper.check_and_save_statuses()

    texter = SMSTexter()

    messages_to_send = create_message(status_changes)

    for message in messages_to_send:
        texter.text(str(os.getenv("MY_PHONE_NUMBER")), message)


if __name__ == "__main__":
    main()
