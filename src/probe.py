"""Web scraping module for checking NC State course seat availability.

Uses Selenium WebDriver to navigate the NC State course catalog and extract
seat availability information for tracked courses.
"""

import platform
import re
import time

from dotenv import load_dotenv
from selenium import webdriver
from selenium.common.exceptions import NoSuchElementException
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from .course import Course
from .retry_on_exception import retry_on_exception
from .status import Status


class Probe:
    """Web scraper for checking NC State course seat availability.

    Uses Selenium WebDriver to navigate the course catalog and extract
    seat information for multiple courses.

    Attributes:
        courses (list[Course]): List of courses to check.
        pause_between (float): Delay between course checks in seconds.
        webdriver_wait_time (float): Maximum wait time for web elements.

    """

    def __init__(
        self,
        courses: list[Course],
        pause_between: float = 0,
        webdriver_wait_time: float = 10,
    ):
        """Initialize the Probe with courses and timing configuration.

        Args:
            courses (list[Course]): List of courses to monitor.
            pause_between (float): Delay between course checks in seconds.
            webdriver_wait_time (float): Maximum wait time for web elements.

        """
        self.courses = courses
        self.pause_between = pause_between
        self.webdriver_wait_time = webdriver_wait_time

    def __enter__(self):
        """Initialize and configure the Chrome WebDriver.

        Returns:
            Probe: Self for context manager usage.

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
        """Close the WebDriver and clean up resources."""
        self._driver.quit()

    def probe_courses(self) -> list[Status]:
        """Check seat availability for all tracked courses.

        Returns:
            list[Status]: Status objects for each course checked.

        """
        statuses = []

        for course in self.courses:
            statuses.append(self.check_status(course))
            time.sleep(self.pause_between)

        return statuses

    def _get_section_value(self, course: Course, row: int) -> str:
        """Extract section number from a table row.

        Args:
            course (Course): Course to get section for.
            row (int): Zero-based row index in the course table.

        Returns:
            str: Section number text.

        """
        row += 1
        rows_x_path = f'//*[@id="{course.subject_code.split()[0]}-{course.number}"]/table/tbody/tr[{row}]/td[{1}]'

        element = self._driver.find_element(By.XPATH, rows_x_path)

        return element.text

    def _get_status(self, course: Course, row: int) -> Status:
        """Extract seat availability status from a table row.

        Args:
            course (Course): Course to get status for.
            row (int): Zero-based row index in the course table.

        Returns:
            Status: Parsed seat availability information.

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
                f"The format of the course availability for {str(course)} is unrecognized."
            )

        status = seat_info_list[0]
        open_seats = int(seat_info_list[1])
        total_seats = int(seat_info_list[2])
        waitlist_seats = int(seat_info_list[3]) if seat_info_list[3] else None

        course_status = Status(course, status, open_seats, total_seats, waitlist_seats)

        return course_status

    def _get_course_status_by_section(self, course: Course) -> Status:
        """Find and return status for a specific course section.

        Args:
            course (Course): Course with section to locate.

        Returns:
            Status: Seat availability for the specified section.

        Raises:
            ValueError: If the course section cannot be found.

        """
        section_number = course.section
        i = 0
        iteration_limit = 1000
        while True:
            if i >= iteration_limit:
                raise RuntimeError(
                    f"Iteration limit reached ({iteration_limit}). Possible infinite loop."
                )
            try:
                if self._get_section_value(course, i) == section_number:
                    course_status = self._get_status(course, i)
                    return course_status
                else:
                    i += 1
            except NoSuchElementException as e:
                raise ValueError(f"{str(course)} cannot be located.") from e

    def _slow_type(
        self,
        text: str,
        element: WebElement,
        time_increment: float = 0.05,
        tries: int = 10,
    ):
        """Type text slowly into a web element to avoid input issues.

        Args:
            text (str): Text to type.
            element (WebElement): Target web element.
            time_increment (float): Delay between keystrokes in seconds.
            tries (int): Number of attempts to input text before raising ValueError.
        
        Raises:
            ValueError: If text field entry attempts are exceeded.

        """
        while tries:
            tries -= 1
            
            element.clear()
            for value in text:
                element.send_keys(value)
                time.sleep(time_increment)

            if element.get_attribute("value").lower() == text.lower():  # type: ignore
                break
            elif not tries:
                raise ValueError(
                    f"After {tries} attempts, the text field's autocorrect continues to interfere with desired input."
                )

            time.sleep(1)

    @retry_on_exception(retries=3)
    def check_status(self, course: Course, _retries_left=0) -> Status:
        """Check seat availability for a single course.

        Navigates to the NC State course catalog, searches for the course,
        and extracts seat availability information.

        Args:
            course (Course): Course to check.
            _retries_left (int): Retries remaining (used by retry decorator).

        Returns:
            Status: Current seat availability status.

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
            name_field.click()

            time.sleep(1)

            if course.subject_code in department_keys:
                self._slow_type(departments[course.subject_code], name_field)
            else:
                self._slow_type(course.subject_code, name_field)

            time.sleep(1)

            # Input course number
            number_field = WebDriverWait(self._driver, self.webdriver_wait_time).until(
                EC.visibility_of_element_located((By.ID, "course-number"))
            )

            number_field.click()
            self._slow_type(course.number, number_field, time_increment=0.1)
            number_field.send_keys(Keys.RETURN)

            # Wait for "Class Search" page to load by checking for "top" button at bottom of page

            time.sleep(1)

            WebDriverWait(self._driver, self.webdriver_wait_time).until(
                lambda d: d.execute_script("return document.readyState") == "complete"
            )

            course_status = self._get_course_status_by_section(course)
        except ValueError:
            if _retries_left == 0:
                return Status(course, None, None, None, None)
            else:
                raise

        return course_status


departments = {
    "AA": "AA - Advanced Analytics",
    "ACC": "ACC - Accounting",
    "ADN": "ADN - Art and Design",
    "AEC": "AEC - Applied Ecology",
    "AEE": "AEE - Agricultural and Extension Education",
    "AEHS": "AEHS - Agricultural Education and Human Sciences",
    "AFS": "AFS - Africana Studies",
    "AGI": "AGI - Agricultural Institute",
    "ALS": "ALS - Agriculture and Life Sciences",
    "ANS": "ANS - Animal Science",
    "ANT": "ANT - Anthropology",
    "ARC": "ARC - Architecture",
    "ARE": "ARE - Agricultural and Resource Economics",
    "ARS": "ARS - Arts Studies",
    "AS": "AS - Aerospace Studies",
    "AVS": "AVS - Arts Village",
    "BAE": "BAE - Biological and Agricultural Engineering",
    "BAET": "BAET - Biological and Agricultural Engineering Technology",
    "BBS": "BBS - Bioprocessing",
    "BCH": "BCH - Biochemistry",
    "BEC": "BEC - Biomanufacturing Training Education Center",
    "BIO": "BIO - Biological Sciences",
    "BIT": "BIT - Biotechnology",
    "BMA": "BMA - Biomathematics",
    "BME": "BME - Biomedical Engineering",
    "BMME": "BMME - Biomedical Engineering",
    "BSC": "BSC - Biological Sciences",
    "BUS": "BUS - Business Management",
    "CBS": "CBS - Comparative Biological Science",
    "CE": "CE - Civil Engineering",
    "CH": "CH - Chemistry",
    "CHE": "CHE - Chemical Engineering",
    "CNR": "CNR - College of Natural Resources",
    "COM": "COM - Communication",
    "COP": "COP - Cooperative Education",
    "COS": "COS - College of Sciences",
    "CRD": "CRD - Communication Rhetoric & Digital Media",
    "CS": "CS - Crop Science",
    "CSC": "CSC - Computer Science",
    "CSSC": "CSSC - Crop and Soil Sciences",
    "D": "D - Design",
    "DAN": "DAN - Dance",
    "DDN": "DDN - Design courses for Graduate Students",
    "DS": "DS - Design Studies",
    "DSA": "DSA - Data Science Academy Courses",
    "E": "E - Engineering",
    "EA": "EA - Environmental Assessment",
    "EAC": "EAC - Adult & Higher Education",
    "EC": "EC - Economics",
    "ECD": "ECD - Counselor Education",
    "ECE": "ECE - Electrical and Computer Engineering",
    "ECG": "ECG - Graduate Economics",
    "ECI": "ECI - Curriculum and Instruction",
    "ED": "ED - Education",
    "EDP": "EDP - Educational Psychology",
    "EED": "EED - Engineering Education",
    "EGR": "EGR - EGR-Engineering Master's",
    "EI": "EI - Entrepreneurship Initiative",
    "ELM": "ELM - Elementary Education",
    "ELP": "ELP - Educ Leadership & Program Eval",
    "EM": "EM - Engineering Management",
    "EMA": "EMA - Entrepreneurship in Music and the Arts",
    "EMS": "EMS - Math & Science Education",
    "ENG": "ENG - English",
    "ENT": "ENT - Entomology",
    "ENV": "ENV - Environmental First Year",
    "ES": "ES - Environmental Science",
    "ET": "ET - Environmental Technology",
    "FB": "FB - Forest Biomaterials",
    "FDS": "FDS - Foundations of Data Science",
    "FIM": "FIM - Financial Mathematics",
    "FM": "FM - Feed Mill",
    "FOR": "FOR - Forestry",
    "FPS": "FPS - Fiber and Polymer Science",
    "FS": "FS - Food Science",
    "FSA": "FSA - Food Science",
    "FTD": "FTD - Fashion and Textile Design",
    "FTM": "FTM - Fashion and Textile Management",
    "FW": "FW - Fisheries & Wildlife Sciences",
    "GC": "GC - Graphic Communications",
    "GD": "GD - Graphic Design",
    "GEO": "GEO - Geography",
    "GES": "GES - Genetic Engineering and Society",
    "GGA": "GGA - Genetics and Genomics Academy",
    "GGS": "GGS - Genetic and Genomic Sciences",
    "GIS": "GIS - Geographic Information Systems",
    "GN": "GN - Genetics",
    "GOH": "GOH - Global One Health",
    "GSP": "GSP - Goodnight Scholars Program",
    "GTI": "GTI - NC Global Training Initiative",
    "HA": "HA - History of Art",
    "HESA": "HESA - HESA - Health Exercise Aquatics",
    "HESF": "HESF - Health Exercise Studies Fitness",
    "HESM": "HESM - Health and Exercise Studies Minor",
    "HESO": "HESO - Health Exercise Studies Outdoor",
    "HESR": "HESR - Health Exercise Studies Racquet",
    "HESS": "HESS - Health Exercise Studies Specialty",
    "HEST": "HEST - Health Exercise Studies Team",
    "HI": "HI - History",
    "HON": "HON - Honors",
    "HS": "HS - Horticulture Science",
    "HSS": "HSS - Humanites and Social Sciences",
    "ID": "ID - Industrial Design",
    "IDS": "IDS - Interdisciplinary Studies",
    "IMS": "IMS - Integrated Manufacturing Sys",
    "INB": "INB - INB - Interdepartmental Graduate Biology",
    "IS": "IS - International Studies",
    "ISE": "ISE - Industrial and Systems Engineering",
    "JDP": "JDP - Joint Degree Program placeholder courses",
    "LAR": "LAR - Landscape Architecture",
    "LOG": "LOG - Logic",
    "LPS": "LPS - Leadership in the Public Sector",
    "LSC": "LSC - Life Sciences First Year",
    "M": "M - Management",
    "MA": "MA - Mathematics",
    "MAA": "MAA - Math in Agriculture and Related Sciences",
    "MAE": "MAE - Mechanical & Aerospace Engr",
    "MB": "MB - Microbiology",
    "MBA": "MBA - Business Administration",
    "MEA": "MEA - Marine, Earth, and Atmospheric Sciences",
    "MIE": "MIE - Management Innovation Entrepreneurship",
    "MIS": "MIS - International Studies",
    "MLS": "MLS - Liberal Studies",
    "MS": "MS - Military Science",
    "MSE": "MSE - Materials Science and Engineering",
    "MT": "MT - Medical Textiles",
    "MUS": "MUS - Music",
    "MUT": "MUT - Music Technology",
    "NE": "NE - Nuclear Engineering",
    "NPS": "NPS - Nonprofit Studies",
    "NR": "NR - Natural Resources",
    "NS": "NS - Naval Science",
    "NTR": "NTR - Nutrition",
    "NW": "NW - Nonwovens",
    "OR": "OR - Operations Research",
    "PA": "PA - Public Administration",
    "PB": "PB - Plant Biology",
    "PCC": "PCC - Polymer and Color Chemistry",
    "PHI": "PHI - Philosophy",
    "PHY": "PHY - Physiology",
    "PO": "PO - Poultry Science",
    "PP": "PP - Plant Pathology",
    "PRK": "PRK - Park Scholars",
    "PRT": "PRT - Parks, Recreation, and Tourism Management",
    "PS": "PS - Political Science",
    "PSC": "PSC - Public Science",
    "PSE": "PSE - Paper Science Engineering",
    "PSY": "PSY - Psychology",
    "PY": "PY - Physics",
    "RED": "RED - Real Estate Development",
    "REL": "REL - Religious Studies",
    "SLC": "SLC - Shelton Leadership Course",
    "SMT": "SMT - Sustainable Materials and Technology",
    "SOC": "SOC - Sociology",
    "SSC": "SSC - Soil Science",
    "ST": "ST - Statistics",
    "STS": "STS - Science, Technology and Society",
    "SW": "SW - Social Work",
    "T": "T - Textiles",
    "TC": "TC - Textile Chemistry",
    "TDE": "TDE - Technology Engineering and Design Education",
    "TE": "TE - Textile Engineering",
    "TED": "TED - Technology Education",
    "THE": "THE - Theatre",
    "TMS": "TMS - Textile Materials Science",
    "TOX": "TOX - Toxicology",
    "TT": "TT - Textile Technology",
    "TTM": "TTM - Textile Technology Management",
    "USC": "USC - University Studies Course",
    "VET": "VET - Veterinary Medicine",
    "VMB": "VMB - Veterinary Science - VMB",
    "VMC": "VMC - Veterinary Medicine-Companion Animal & Sp Species",
    "VMP": "VMP - Veterinary Science - VMP",
    "WGS": "WGS - Women's, Gender, and Sexuality Studies",
    "WL": "WL - World Languages",
    "WLAR": "WLAR - World Languages - Arabic",
    "WLCH": "WLCH - World Languages - Chinese",
    "WLCL": "WLCL - World Languages - Classics",
    "WLEN": "WLEN - World Languages - English",
    "WLFR": "WLFR - World Languages - French",
    "WLGE": "WLGE - World Languages - German",
    "WLGR": "WLGR - World Languages - Greek",
    "WLHU": "WLHU - World Languages - Hindi-Urdu",
    "WLIT": "WLIT - World Languages - Italian",
    "WLJA": "WLJA - World Languages - Japanese",
    "WLKO": "WLKO - World Languages - Korean",
    "WLLA": "WLLA - World Languages - Latin",
    "WLPO": "WLPO - World Languages - Portuguese",
    "WLRU": "WLRU - WLRU - World Languages - Russian",
    "WLSP": "WLSP - World Languages - Spanish",
    "WRT": "WRT - Professional Writing",
    "ZO": "ZO - Zoology",
}

department_keys = departments.keys()
