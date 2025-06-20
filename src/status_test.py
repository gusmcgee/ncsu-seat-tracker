from turtle import st
from status import Status
from course import Course, course_dict_decoder
from record_keeper import RecordKeeper

course1 = Course("CSC", "216", "003", "2025 Fall Term")

status1 = Status(course1, "Open", 4, 200, None)

course2 = Course("CSC", "216", "003", "2025 Fall Term")

status2 = Status(course2, "Open", 4, 200, None)

print(status2 == status1)


course_dict = {
    "subjectCode": "CSC",
    "number": "216",
    "section": "003",
    "term": "2025 Fall Term",
}

course3 = course_dict_decoder(course_dict)

print(course3 == course2 == course1)


status_dict = {
    "course": {
        "subjectCode": "CSC - Computer Science",
        "number": "216",
        "section": "003",
        "term": "2025 Fall Term",
    },
    "record": [
        {
            "status": "Waitlist",
            "timeStamp": 1750440247.616174,
            "openSeats": 0,
            "totalSeats": 125,
            "waitlistSeats": 1,
        }
    ],
}
record_keeper = RecordKeeper([course1], "abc")

csc_status = record_keeper._extract_old_status(status_dict)

print(csc_status)
