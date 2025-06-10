from course import Course
from checker import Checker


def main():
    csc216 = Course("CSC", "695", "001", "2025 Fall Term")

    with Checker(csc216) as checker_216:

        if checker_216.is_functional():
            x = checker_216.check_status()
            print(x)
        else:
            print("Course doesn't exist")


if __name__ == "__main__":
    main()
