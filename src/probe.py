from selenium.webdriver import Chrome
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import NoSuchElementException
from course import Course
from status import Status
import re


class Probe:
    def __init__(self, courses: list[Course]):
        self.courses = courses

    def __enter__(self):
        self._driver = Chrome()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self._driver.quit()

    def probe_courses(self):
        statuses = []

        for course in self.courses:
            statuses.append(self.check_status(course))

        return statuses

    def _get_section_value(self, course: Course, row: int) -> str:
        """0 indexed"""
        row += 1
        rows_x_path = f'//*[@id="{course.subject_code}-{course.number}"]/table/tbody/tr[{row}]/td[{1}]'

        element = self._driver.find_element(By.XPATH, rows_x_path)

        return element.text

    def _get_status(self, course: Course, row: int) -> Status:
        """0 indexed"""
        row += 1
        rows_x_path = f'//*[@id="{course.subject_code}-{course.number}"]/table/tbody/tr[{row}]/td[{4}]'

        element = self._driver.find_element(By.XPATH, rows_x_path)

        # Ex. raw_seat_info format: "Waitlist \n open/tot (waitlist seats)"
        raw_seat_info = element.text

        seat_info_list = re.split(r"[\n /]+", raw_seat_info)

        if len(seat_info_list) == 4:
            seat_info_list[3] = seat_info_list[3][1:-1]
        elif len(seat_info_list) == 3:
            seat_info_list.append(None)
        else:
            raise ValueError(
                f"The format of the course availablity for {str(course)} is unrecognized."
            )

        status = seat_info_list[0]
        open_seats = int(seat_info_list[1])
        total_seats = int(seat_info_list[2])
        waitlist_seats = int(seat_info_list[3]) if seat_info_list[3] else None


        course_status = Status(course, status, open_seats, total_seats, waitlist_seats)

        return course_status

    def _get_course_avail_by_section(self, course: Course) -> Status:
        section_number = course.section
        i = 0
        while True:
            try:
                if self._get_section_value(course, i) == section_number:
                    course_status = self._get_status(course, i)
                    return course_status
                else:
                    i += 1
            except NoSuchElementException as e:
                raise ValueError(f"{str(course)} cannot be located.") from e

    def check_status(self, course: Course) -> Status:
        self._driver.get("https://webappprd.acs.ncsu.edu/php/coursecat/index.php")

        # Input course term
        term_field = WebDriverWait(self._driver, 10).until(
            EC.presence_of_element_located((By.ID, "strm"))
        )
        term_field.send_keys(course.term)

        # Input course code
        name_field = WebDriverWait(self._driver, 10).until(
            EC.presence_of_element_located((By.ID, "auto-subject"))
        )
        name_field.send_keys(course.subject_code)

        # Input course number
        number_field = WebDriverWait(self._driver, 10).until(
            EC.presence_of_element_located((By.ID, "course-number"))
        )
        number_field.send_keys(str(course.number), Keys.RETURN)

        # Wait for "Class Search" page to load by checking for "top" button at bottom of page
        WebDriverWait(self._driver, 10).until(
            EC.visibility_of_element_located(
                (
                    By.XPATH,
                    f'//*[@id="{course.subject_code}-{course.number}"]/table/tfoot/tr/td/a',
                )
            )
        )

        course_status = self._get_course_avail_by_section(course)

        return course_status