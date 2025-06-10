class Course:
    def __init__(self, subject_code: str, number: str, section: str, term: str):
        self.subject_code = subject_code
        self.number = number
        self.section = section
        self.term = term

    def __str__(self):
        return f"{self.subject_code} {self.number}-{self.section}"
