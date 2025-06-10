from course import Course
from checker import Checker
from twilio.rest import Client
import os


def text(number: str, message_body: str):
    account_sid = os.getenv("TWILIO_SID")
    auth_token = os.getenv("TWILIO_AUTH_TOKEN")
    client = Client(account_sid, auth_token)

    message = client.messages.create(
        from_=os.getenv("TWILIO_PHONE_NUMBER"), body=message_body, to=number
    )
    return message


def main():
    csc216 = Course("CSC", "216", "002", "")

    with Checker(csc216) as checker_216:

        if checker_216.is_functional():
            status = checker_216.check_status()
            print(status.course)
            print(status)
            if status.save_status("status_record.json"):
                message = text("+13365828320", f"{status.course}: {status}")
                print(message.sid)
            else:
                print("Could not update record")
        else:
            print("Course doesn't exist")


if __name__ == "__main__":
    main()
