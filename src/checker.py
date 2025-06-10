from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import NoSuchElementException
from course import Course
from status import Status
import re


class Checker:
    def __init__(self, course: Course):
        self.course = course

    def __enter__(self):
        self._driver = webdriver.Chrome()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self._driver.quit()

    def _get_section_value(self, row: int) -> str:
        """0 indexed"""
        row += 1
        rows_x_path = f'//*[@id="{self.course.subject_code}-{self.course.number}"]/table/tbody/tr[{row}]/td[{1}]'

        element = self._driver.find_element(By.XPATH, rows_x_path)

        return element.text

    def _get_status(self, row: int) -> Status:
        """0 indexed"""
        row += 1
        rows_x_path = f'//*[@id="{self.course.subject_code}-{self.course.number}"]/table/tbody/tr[{row}]/td[{4}]'

        element = self._driver.find_element(By.XPATH, rows_x_path)

        # Ex. raw_seat_info format: "Waitlist \n open/tot (waitlist seats)"
        raw_seat_info = element.text

        seat_info_list = re.split(r"[\n /]+", raw_seat_info)

        if len(seat_info_list) == 4:
            seat_info_list[3] = seat_info_list[3][1:-1]
        elif len(seat_info_list) == 3:
            seat_info_list.append("")
        else:
            raise ValueError(
                f"The format of the course availablity for {str(self.course)} is unrecognized."
            )

        status = seat_info_list[0]
        open_seats = seat_info_list[1]
        total_seats = seat_info_list[2]
        waitlist_seats = seat_info_list[3]

        course_status = Status(
            self.course, status, open_seats, total_seats, waitlist_seats
        )

        return course_status

    def _get_course_avail_by_section(self, section_number: str) -> Status:
        i = 0
        while True:
            try:
                if self._get_section_value(i) == section_number:
                    course_status = self._get_status(i)
                    return course_status
                else:
                    i += 1
            except NoSuchElementException as e:
                raise ValueError(f"{str(self.course)} cannot be located.") from e

    def check_status(self) -> Status:
        self._driver.get("https://webappprd.acs.ncsu.edu/php/coursecat/index.php")

        # Input course term
        term_field = WebDriverWait(self._driver, 10).until(
            EC.presence_of_element_located((By.ID, "strm"))
        )
        term_field.send_keys(self.course.term)

        # Input course code
        name_field = WebDriverWait(self._driver, 10).until(
            EC.presence_of_element_located((By.ID, "auto-subject"))
        )
        name_field.send_keys(self.course.subject_code)

        # Input course number
        number_field = WebDriverWait(self._driver, 10).until(
            EC.presence_of_element_located((By.ID, "course-number"))
        )
        number_field.send_keys(str(self.course.number), Keys.RETURN)

        # Wait for "Class Search" page to load by checking for "top" button at bottom of page
        WebDriverWait(self._driver, 10).until(
            EC.visibility_of_element_located(
                (
                    By.XPATH,
                    f'//*[@id="{self.course.subject_code}-{self.course.number}"]/table/tfoot/tr/td/a',
                )
            )
        )

        course_status = self._get_course_avail_by_section(self.course.section)

        return course_status

    def is_functional(self) -> bool:
        try:
            self.check_status()
            return True
        except Exception:
            return False
