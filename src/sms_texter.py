from twilio.rest import Client
import os 

class SMSTexter:
    def __init__(self):
        account_sid = os.getenv("TWILIO_SID")
        auth_token = os.getenv("TWILIO_AUTH_TOKEN")
        self.client = Client(account_sid, auth_token)

    def text(self, number: str, message_body: str):
        message = self.client.messages.create(
            from_=os.getenv("TWILIO_PHONE_NUMBER"), body=message_body, to=number
        )
        
