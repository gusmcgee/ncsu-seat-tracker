from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import NoSuchElementException, TimeoutException
from selenium.webdriver.chrome.options import Options
from course import Course
from status import Status
import platform
import time
import re
from retry import retry_on_exception
from dotenv import load_dotenv


class Probe:
    """A web scraper for checking course availability at NC State University.

    This class manages a Selenium Chrome driver to access the NC State course catalog,
    search for specified courses, and extract their current enrollment status.
    It implements the context manager protocol for proper resource management.

    Attributes:
        courses (list[Course]): A list of Course objects to check availability for.
        _driver (Chrome): Selenium Chrome webdriver instance (initialized in __enter__).
        pause_between (float): A time in seconds to pause between probing each course.
    """

    def __init__(
        self,
        courses: list[Course],
        pause_between: float = 0,
        webdriver_wait_time: float = 10,
    ):
        """Intialize a Probe instance with a list of courses to probe.

        Args:
            courses (list[Course]): A list of courses to probe.
            pause_between (float, optional): A time in seconds to pause between probing each course.
        """

        self.courses = courses
        self.pause_between = pause_between
        self.webdriver_wait_time = webdriver_wait_time

    def __enter__(self):
        """Initialize the Chrome webdriver when entering the context manager.

        This method is called when entering a 'with' block and sets up the Selenium
        Chrome webdriver that will be used for web scraping.

        Returns:
            self: The Probe instance with initialized webdriver.
        """
        options = Options()
        options.add_argument("--disable-extensions")
        options.add_argument("--disable-gpu")
        options.add_argument("--no-sandbox")
        # options.add_argument("--headless")

        # Manualy add env vars for cron job
        load_dotenv()

        # Detect the current OS
        current_os = platform.system()

        if current_os == "Linux":
            chromedriver_path = (
                "/usr/bin/chromedriver"  # or wherever your chromedriver is
            )
            service = Service(executable_path=chromedriver_path)
            self._driver = webdriver.Chrome(service=service, options=options)
        else:
            self._driver = webdriver.Chrome(options=options)

        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Clean up resources when exiting the context manager.

        This method is called when exiting a 'with' block and ensures that
        the Chrome webdriver is properly closed to release system resources.

        Args:
            exc_type: The exception type, if any.
            exc_val: The exception value, if any.
            exc_tb: The exception traceback, if any.
        """
        self._driver.quit()

    def probe_courses(self) -> list[Status]:
        """Checks the availability status for all courses in the course list.

        This method iterates through all Course objects provided during initialization
        and retrieves their current enrollment status from the NC State course catalog.

        Returns:
            list[Status]: A list of Status objects containing the current enrollment
                         information for each course.
        """
        statuses = []

        for course in self.courses:
            statuses.append(self.check_status(course))
            time.sleep(self.pause_between)

        return statuses

    def _get_section_value(self, course: Course, row: int) -> str:
        """Extract the section number from a specific row in the course table.

        This private method retrieves the section identifier from a specified row
        in the course listing table on a course catalog page.

        Args:
            course (Course): The course object containing subject code and number.
            row (int): Zero-indexed row number in the course table.

        Returns:
            str: The section number from the specified row.
        """
        row += 1
        rows_x_path = f'//*[@id="{course.subject_code.split()[0]}-{course.number}"]/table/tbody/tr[{row}]/td[{1}]'

        element = self._driver.find_element(By.XPATH, rows_x_path)

        return element.text

    def _get_status(self, course: Course, row: int) -> Status:
        """Extract enrollment status information from a specific row in the course table.

        This private method parses the enrollment status from a specified row in the
        course listing table, extracts the details, and uses them to create a status
        instance.

        Args:
            course (Course): The course object containing identifying information.
            row (int): Zero-indexed row number in the course table.

        Returns:
            Status: A Status object containing the parsed enrollment information.

        Raises:
            ValueError: If the format of the course availability information is
                        unrecognized.
        """
        row += 1
        rows_x_path = f'//*[@id="{course.subject_code.split()[0]}-{course.number}"]/table/tbody/tr[{row}]/td[{4}]'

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

    def _get_course_status_by_section(self, course: Course) -> Status:
        """Find and extract status information for a specific course section.

        This private method iterates through all rows in the course table until it finds
        the row matching the desired section number, then extracts the enrollment status.

        Args:
            course (Course): The course object containing the section to search for.

        Returns:
            Status: A Status object containing the parsed enrollment information for the
                   specified course section.

        Raises:
            ValueError: If the specified course and section cannot be found in the page.
        """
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

    @retry_on_exception(retries=3)
    def check_status(self, course: Course, _retries_left=0) -> Status:
        """Check the enrollment status of a specific course.

        This method navigates to the NC State course catalog website, searches for the
        specified course, and retrieves its current enrollment status.

        The process involves:
        1. Opening the course catalog website
        2. Entering the term, subject code, and course number
        3. Submitting the search form
        4. Waiting for the search results to load
        5. Finding the specific section and extracting its status information

        Args:
            course (Course): The course to check status for.

        Returns:
            Status: A Status object containing the current enrollment information.

        Raises:
            TimeoutException: If page elements don't load within the expected time.
            ValueError: If the specified course and section cannot be found.
        """
        try:
            self._driver.get("https://webappprd.acs.ncsu.edu/php/coursecat/index.php")

            # Input course term
            term_field = WebDriverWait(self._driver, self.webdriver_wait_time).until(
                EC.visibility_of_element_located((By.ID, "strm"))
            )
            term_field.send_keys(course.term)

            name_field = WebDriverWait(self._driver, self.webdriver_wait_time).until(
                EC.visibility_of_element_located((By.ID, "auto-subject"))
            )

            time.sleep(1)

            name_field.send_keys(course.subject_code, " ")
            time.sleep(1)

            if course.subject_code in course_codes:
                name_field.send_keys(Keys.RETURN)

            time.sleep(1)

            # Input course number
            number_field = WebDriverWait(self._driver, self.webdriver_wait_time).until(
                EC.visibility_of_element_located((By.ID, "course-number"))
            )

            number_field.click()
            number_field.send_keys(str(course.number), Keys.RETURN)

            # Wait for "Class Search" page to load by checking for "top" button at bottom of page

            time.sleep(1)

            WebDriverWait(self._driver, self.webdriver_wait_time).until(
                lambda d: d.execute_script("return document.readyState") == "complete"
            )

            course_status = self._get_course_status_by_section(course)
        except (TimeoutException, ValueError):
            if _retries_left == 0:
                return Status(course, None, None, None, None)
            else:
                raise

        return course_status


course_codes = [
    "AA",
    "ACC",
    "ADN",
    "AEC",
    "AEE",
    "AEHS",
    "AFS",
    "AGI",
    "ALS",
    "ANS",
    "ANT",
    "ARC",
    "ARE",
    "ARS",
    "AS",
    "AVS",
    "BAE",
    "BAET",
    "BBS",
    "BCH",
    "BEC",
    "BIO",
    "BIT",
    "BMA",
    "BME",
    "BMME",
    "BSC",
    "BUS",
    "CBS",
    "CE",
    "CH",
    "CHE",
    "CNR",
    "COM",
    "COP",
    "COS",
    "CRD",
    "CS",
    "CSC",
    "CSSC",
    "D",
    "DAN",
    "DDN",
    "DS",
    "DSA",
    "E",
    "EA",
    "EAC",
    "EC",
    "ECD",
    "ECE",
    "ECG",
    "ECI",
    "ED",
    "EDP",
    "EED",
    "EGR",
    "EI",
    "ELM",
    "ELP",
    "EM",
    "EMA",
    "EMS",
    "ENG",
    "ENT",
    "ENV",
    "ES",
    "ET",
    "FB",
    "FDS",
    "FIM",
    "FM",
    "FOR",
    "FPS",
    "FS",
    "FSA",
    "FTD",
    "FTM",
    "FW",
    "GC",
    "GD",
    "GEO",
    "GES",
    "GGA",
    "GGS",
    "GIS",
    "GN",
    "GOH",
    "GSP",
    "GTI",
    "HA",
    "HESA",
    "HESF",
    "HESM",
    "HESO",
    "HESR",
    "HESS",
    "HEST",
    "HI",
    "HON",
    "HS",
    "HSS",
    "ID",
    "IDS",
    "IMS",
    "INB",
    "IS",
    "ISE",
    "JDP",
    "LAR",
    "LOG",
    "LPS",
    "LSC",
    "M",
    "MA",
    "MAA",
    "MAE",
    "MB",
    "MBA",
    "MEA",
    "MIE",
    "MIS",
    "MLS",
    "MS",
    "MSE",
    "MT",
    "MUS",
    "MUT",
    "NE",
    "NPS",
    "NR",
    "NS",
    "NTR",
    "NW",
    "OR",
    "PA",
    "PB",
    "PCC",
    "PHI",
    "PHY",
    "PO",
    "PP",
    "PRK",
    "PRT",
    "PS",
    "PSC",
    "PSE",
    "PSY",
    "PY",
    "RED",
    "REL",
    "SLC",
    "SMT",
    "SOC",
    "SSC",
    "ST",
    "STS",
    "SW",
    "T",
    "TC",
    "TDE",
    "TE",
    "TED",
    "THE",
    "TMS",
    "TOX",
    "TT",
    "TTM",
    "USC",
    "VET",
    "VMB",
    "VMC",
    "VMP",
    "WGS",
    "WL",
    "WLAR",
    "WLCH",
    "WLCL",
    "WLEN",
    "WLFR",
    "WLGE",
    "WLGR",
    "WLHU",
    "WLIT",
    "WLJA",
    "WLKO",
    "WLLA",
    "WLPO",
    "WLRU",
    "WLSP",
    "WRT",
    "ZO",
]
