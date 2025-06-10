from course import Course
from checker import Checker



def main():
    csc216 = Course("CSC", "316", "001", "")

    with Checker(csc216) as checker_216:

        if checker_216.is_functional():
            x = checker_216.check_status()
            print(x.course)
            print(x)
            if x.save_status("status_record.json"):
                print("Record Updated")
            else:
                print("Could not update record")
        else:
            print("Course doesn't exist")


if __name__ == "__main__":
    main()
