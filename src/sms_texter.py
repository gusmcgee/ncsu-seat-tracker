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
        return_value += f"Wait List: {status_dict['waitListSeats']}\n"

    return return_value


def create_message(courses: list[Course], status_changes: list[tuple[Course, DataDict, DataDict] | None]):
    messages = []

    for i, status_tuple in enumerate(status_changes):
        # Handle nonexistent course
        if not status_tuple:
            messages.append(f"{courses[i]} cannot be located.")
            continue
    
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
