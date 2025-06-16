from twilio.rest import Client
from typing import TypeAlias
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
