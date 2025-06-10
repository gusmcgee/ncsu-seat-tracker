class Status:
    def __init__(self, state: str, open_seats: str, seats_on_waitlist: str):
        self.state = state
        self.open_seats = open_seats
        self.seats_on_waitlist = seats_on_waitlist

    def __str__(self):
        return_value = f"State: {self.state} | Seats: {self.open_seats}"

        if self.seats_on_waitlist:
            return_value += f" | Waitlist: {self.seats_on_waitlist}"

        return return_value
