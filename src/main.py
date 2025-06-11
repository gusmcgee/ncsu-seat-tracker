from course import Course
from twilio.rest import Client
import os

from record_keeper import RecordKeeper


def text(number: str, message_body: str):
    account_sid = os.getenv("TWILIO_SID")
    auth_token = os.getenv("TWILIO_AUTH_TOKEN")
    client = Client(account_sid, auth_token)

    message = client.messages.create(
        from_=os.getenv("TWILIO_PHONE_NUMBER"), body=message_body, to=number
    )
    return message.sid


def main():
    courses = []
    courses.append(Course("CSC", "216", "001", "2025 Fall Term"))
    courses.append(Course("CSC", "216", "002", "2025 Fall Term"))
    courses.append(Course("PSE", "493", "001", "2025 Fall Term"))
    courses.append(Course("BUS", "225", "602", "2025 Fall Term"))
    courses.append(Course("BUS", "320", "601", "2025 Fall Term"))
    courses.append(Course("BUS", "340", "303", "2025 Fall Term"))
    courses.append(Course("BUS", "340", "304", "2025 Fall Term"))
    courses.append(Course("BUS", "340", "306", "2025 Fall Term"))

    record_keeper = RecordKeeper(courses, "status_record.json")

    status_changes = record_keeper.check_and_save_statuses()

    if status_changes:
        for change in status_changes:
            for status in change:
                print(status)
            print("-----------------------------")

    else:
        print("No status has changed")


if __name__ == "__main__":
    main()
