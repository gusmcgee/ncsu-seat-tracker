import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from course import Course
import time

class Checker:
    def __init__(self, course: Course):
        self.course = course

    def __enter__(self):
        options = uc.ChromeOptions()
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-blink-features=AutomationControlled")
        self._driver = uc.Chrome(options=options)
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self._driver.quit()

    def _get_table_value(self, row: int, col: int):
        """ 0 indexed """
        row += 1
        col += 1

        rows_x_path = f'//*[@id="{self.course.subject_code}-{self.course.number}"]/table/tbody/tr[{row}]/td[{col}]'

        try:
            element = WebDriverWait(self._driver, 10).until(
                EC.visibility_of_element_located((By.XPATH, rows_x_path))
            )
            return element.text
        except Exception as e:
            return f"Error: {e}"


    def check(self):
        self._driver.get("https://webappprd.acs.ncsu.edu/php/coursecat/index.php")


        name_field = WebDriverWait(self._driver, 10).until(
            EC.visibility_of_element_located((By.ID, "auto-subject"))
        )
        name_field.click()
        name_field.send_keys(self.course.subject_code)
        
        number_field = WebDriverWait(self._driver, 10).until(
            EC.visibility_of_element_located((By.ID, "course-number"))
        )
        number_field.click()
        number_field.send_keys(str(self.course.number), Keys.RETURN)

        num_seats = self._get_table_value(0,3)

        return num_seats

