from twilio.rest import Client
from typing import TypeAlias
from course import Course
from dotenv import load_dotenv
import os

DataDict: TypeAlias = dict[str, str | int | float | None]


class SMSTexter:
    def __init__(self):
        load_dotenv()
        account_sid = os.getenv("TWILIO_SID")
        auth_token = os.getenv("TWILIO_AUTH_TOKEN")
        self.client = Client(account_sid, auth_token)

    def text(self, number: str, message_body: str):
        # message = self.client.messages.create(
        self.client.messages.create(
            from_=os.getenv("TWILIO_PHONE_NUMBER"), body=message_body, to=number
        )


def status_dict_to_str(status_dict: DataDict):
    return_value = (
        f"Status: {status_dict['status']}\n"
        f"Seats: {status_dict['openSeats']}/{status_dict['totalSeats']}\n"
    )

    if status_dict["waitListSeats"] is not None:
        return_value += f"Waitlist: {status_dict['waitListSeats']}\n"

    return return_value


def construct_dif_msg(
    course: Course, old_status_dict: DataDict, new_status_dict: DataDict
) -> str:

    old_status = old_status_dict["status"]
    old_seats_str = f"{old_status_dict["openSeats"]}/{old_status_dict["totalSeats"]}"
    old_wait_lists_seats = str(old_status_dict["waitListSeats"])

    new_status = new_status_dict["status"]
    new_seats_str = f"{new_status_dict["openSeats"]}/{new_status_dict["totalSeats"]}"
    new_wait_lists_seats = new_status_dict["waitListSeats"]

    msg_str = f"Status update for {str(course)}:"

    if old_status != new_status:
        msg_str += f"\nStatus: {old_status} → {new_status}"
    else:
        msg_str += f"\nStatus: {new_status}"

    if old_seats_str != new_seats_str:
        msg_str += f"\nSeats: {old_seats_str} → {new_seats_str}"
    else:
        msg_str += f"\nSeats: {new_seats_str}"

    if (
        old_wait_lists_seats != new_wait_lists_seats
        and new_status == old_status == "Waitlist"
    ):
        msg_str += f"\nWaitlist: {old_wait_lists_seats} → {new_wait_lists_seats}"
    if (
        old_wait_lists_seats != new_wait_lists_seats
        and old_status != "Waitlist"
        and new_status == "Waitlist"
    ):
        msg_str += f"\nWaitlist: {new_wait_lists_seats}"

    return msg_str


def create_message(
    courses: list[Course],
    status_changes: list[tuple[Course, DataDict | None, DataDict | None]],
) -> list[str]:
    messages = []

    for status_tuple in status_changes:

        course = status_tuple[0]
        old_status_dict = status_tuple[1]
        new_status_dict = status_tuple[2]

        # Handle nonexistent course
        if not old_status_dict and not new_status_dict:
            messages.append(f"{course} doesn't exist.")

        # Handle disapearing course
        elif not new_status_dict and old_status_dict:
            messages.append(f"{course} is no longer accessible.")

        # Handle new course
        elif not old_status_dict and new_status_dict:
            status_str = status_dict_to_str(new_status_dict)
            messages.append(f"{str(course)} added:\n{status_str}")

        # Handle change in status values
        elif old_status_dict and new_status_dict:
            messages.append(construct_dif_msg(course, old_status_dict, new_status_dict))

    return messages
