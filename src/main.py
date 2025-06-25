from .course import create_course_list
from .record_keeper import RecordKeeper
from pathlib import Path
from .sms_texter import SMSTexter, create_message
from .retry_on_exception import retry_on_exception
from dotenv import load_dotenv
import os


@retry_on_exception(retries=2)
def main(_retries_left=0):
    load_dotenv()

    print("test")
    # Get json file paths
    script_path = Path(__file__).resolve()
    src_folder_path = script_path.parent
    main_dir_path = src_folder_path.parent
    status_record_path = str(main_dir_path / "status_record.json")
    tracked_courses_path = str(main_dir_path / "tracked_courses.json")

    courses = create_course_list(tracked_courses_path)

    record_keeper = RecordKeeper(courses, status_record_path)
    record_keeper.probe.webdriver_wait_time = 5

    status_changes = record_keeper.check_and_save_statuses()

    messages_to_send = create_message(courses, status_changes)

    texter = SMSTexter()
    for message in messages_to_send:
        print(message)
        texter.text(str(os.getenv("MY_PHONE_NUMBER")), message)


if __name__ == "__main__":
    main()

# next: make nonexistant course not text every 5 min, implement retry for nonexistant course
# EA not working stil
