from twilio.rest import Client
from typing import TypeAlias
from dotenv import load_dotenv
import os

DataDict: TypeAlias = dict[str, str | int | float | None]

# Must do this
load_dotenv("/Users/gusmcgee/Desktop/courseSeatListener/.env")


class SMSTexter:
    def __init__(self):
        account_sid = os.getenv("TWILIO_SID")
        auth_token = os.getenv("TWILIO_AUTH_TOKEN")
        self.client = Client(account_sid, auth_token)

    def text(self, number: str, message_body: str):
        self.client.messages.create(
            from_=os.getenv("TWILIO_PHONE_NUMBER"), body=message_body, to=number
        )


texter = SMSTexter()

texter.text("+13365828320", "its been a minute 5")
