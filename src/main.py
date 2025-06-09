import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from course import Course
from checker import Checker
import time


def main():
    csc216 = Course("CSC", "216", "001")

    with Checker(csc216) as checker_216:
        x = checker_216.check()
        print(x)

if __name__ == "__main__":
    main()

