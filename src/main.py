"""
Main entry point for the NC State seat tracker application.

Monitors course seat availability and sends SMS notifications when status changes occur.
"""

from .sms_texter import SMSTexter, create_messages
from .retry_on_exception import retry_on_exception
from .course import create_course_list
from .record_keeper import RecordKeeper
from pathlib import Path
from dotenv import load_dotenv
import os
import logging
from logging.handlers import RotatingFileHandler

# Number of retries for main method incase of exception (eg. network failure, chrome crashing, etc...)
number_of_retries = 2


def setup_logging():
    """
    Set up logging configuration with rotating file handlers.

    Returns:
        logging.Logger: Configured logger for this program.
    """
    script_path = Path(__file__).resolve()
    logs_dir = script_path.parent.parent / "logs"

    # Create logs directory if it doesn't exist
    logs_dir.mkdir(exist_ok=True)

    # Use a fixed logger name instead of __name__
    logger = logging.getLogger("seat_tracker")
    if not logger.handlers:  # Only add handlers if none exist
        logger.setLevel(logging.INFO)

        # Main log file
        main_handler = RotatingFileHandler(
            logs_dir / "seat-tracker.log", maxBytes=10 * 1024 * 1024, backupCount=5
        )
        main_handler.setLevel(logging.INFO)
        formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")
        main_handler.setFormatter(formatter)

        # Error log file
        error_handler = RotatingFileHandler(
            logs_dir / "errors.log", maxBytes=10 * 1024 * 1024, backupCount=5
        )
        error_handler.setLevel(logging.ERROR)
        error_handler.setFormatter(formatter)

        logger.addHandler(main_handler)
        logger.addHandler(error_handler)

    return logger


@retry_on_exception(retries=number_of_retries)
def main(_retries_left=0):
    """
    Check course seat availability and send SMS notifications for changes.

    Args:
        _retries_left (int): Number of retries remaining (used by retry decorator).
    """
    load_dotenv()

    # Set up logging
    logger = setup_logging()

    # Calculate which attempt this is (retries=2 means max 3 attempts)
    total_number_of_attempts = number_of_retries + 1
    attempt_number = total_number_of_attempts - _retries_left
    logger.info(
        f"Starting course check run (Attempt {attempt_number}/{total_number_of_attempts})"
    )

    try:
        # Get json file paths
        script_path = Path(__file__).resolve()
        src_folder_path = script_path.parent
        main_dir_path = src_folder_path.parent
        status_record_path = str(main_dir_path / "status_record.json")
        tracked_courses_path = str(main_dir_path / "tracked_courses.json")

        courses = create_course_list(tracked_courses_path)
        logger.info(f"Loaded {len(courses)} courses to monitor")

        record_keeper = RecordKeeper(courses, status_record_path)

        status_changes = record_keeper.check_and_save_statuses()
        logger.info(f"Found {len(status_changes)} status changes")

        messages_to_send = create_messages(status_changes)

        if messages_to_send:
            texter = SMSTexter()
            for message in messages_to_send:
                texter.text(str(os.getenv("MY_PHONE_NUMBER")), message)
            logger.info(f"Sent {len(messages_to_send)} SMS messages")
        else:
            logger.info("No status changes, no SMS sent")

        logger.info(
            f"Course check run completed successfully (Attempt {attempt_number}/{total_number_of_attempts})"
        )
        logger.info("=============== END OF RUN ===============")

    except Exception as e:
        # Log the error that caused this attempt to fail (only for retries)
        if _retries_left > 0:
            logger.warning(
                f"Attempt {attempt_number}/{total_number_of_attempts} failed, will retry. Error: {type(e).__name__}: {e}",
                exc_info=True,
            )
        # Re-raise to let retry decorator handle it
        raise


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        logger = setup_logging()
        logger.error(f"Course checker failed after all retries: {e}", exc_info=True)
        logger.error("=============== END OF RUN ===============")
        raise
