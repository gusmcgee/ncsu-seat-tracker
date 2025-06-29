"""
SMS notification module for course seat availability changes.

Handles sending SMS messages via Twilio when course status changes are detected.
"""

from twilio.rest import Client
from typing import TypeAlias
from .course import Course
from .status import Status
from dotenv import load_dotenv
import os

DataDict: TypeAlias = dict[str, str | int | float | None]


class SMSTexter:
    """
    SMS client for sending course status notifications via Twilio.
    """

    def __init__(self):
        """Initialize Twilio client with credentials from environment variables."""
        load_dotenv()
        account_sid = os.getenv("TWILIO_SID")
        auth_token = os.getenv("TWILIO_AUTH_TOKEN")
        self.client = Client(account_sid, auth_token)

    def text(self, number: str, message_body: str):
        """
        Send an SMS message to the specified number.

        Args:
            number (str): Phone number to send message to.
            message_body (str): Content of the SMS message.
        """
        # message = self.client.messages.create(
        self.client.messages.create(
            from_=os.getenv("TWILIO_PHONE_NUMBER"), body=message_body, to=number
        )


def construct_dif_msg(old_status: Status, new_status: Status) -> str:
    """
    Create a formatted message showing changes between two course statuses.

    Args:
        old_status (Status): Previous course status.
        new_status (Status): Current course status.

    Returns:
        str: Formatted message highlighting status differences.
    """
    course = new_status.course

    old_status_str = old_status.status
    old_seats_str = f"{old_status.open_seats}/{old_status.total_seats}"
    old_wait_lists_seats = str(old_status.waitlist_seats)

    new_status_str = new_status.status
    new_seats_str = f"{new_status.open_seats}/{new_status.total_seats}"
    new_wait_lists_seats = str(new_status.waitlist_seats)

    msg_str = f"Status update for {str(course)}:"

    if old_status_str != new_status_str:
        msg_str += f"\nStatus: {old_status_str} → {new_status_str}"
    else:
        msg_str += f"\nStatus: {new_status_str}"

    if old_seats_str != new_seats_str:
        msg_str += f"\nSeats: {old_seats_str} → {new_seats_str}"
    else:
        msg_str += f"\nSeats: {new_seats_str}"

    if (
        old_wait_lists_seats != new_wait_lists_seats
        and new_status_str == old_status_str == "Waitlist"
    ):
        msg_str += f"\nWaitlist: {old_wait_lists_seats} → {new_wait_lists_seats}"
    elif new_status_str == "Waitlist":
        msg_str += f"\nWaitlist: {new_wait_lists_seats}"

    return msg_str


def create_messages(
    status_changes: list[tuple[str, Course, Status | None, Status | None]],
) -> list[str]:
    """
    Generate SMS messages for a list of course status changes.

    Args:
        status_changes: List of tuples containing (action, course, old_status, new_status).

    Returns:
        list[str]: List of formatted SMS messages ready to send.
    """
    messages = []

    for status_tuple in status_changes:

        action = status_tuple[0]
        course = status_tuple[1]
        old_status = status_tuple[2]
        new_status = status_tuple[3]

        match action:
            case "status update":
                if new_status and old_status:
                    messages.append(construct_dif_msg(old_status, new_status))
            case "course added":
                messages.append(f"{course} added:\n{new_status}")
            case "course disappeared":
                messages.append(f"{course} is no longer accessible.")
            case "doesn't exist":
                messages.append(f"{course} doesn't exist.")

    return messages
