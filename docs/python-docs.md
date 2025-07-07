# Table of Contents

* [course](#course)
  * [Course](#course.Course)
    * [\_\_init\_\_](#course.Course.__init__)
    * [\_\_str\_\_](#course.Course.__str__)
    * [\_\_eq\_\_](#course.Course.__eq__)
    * [\_\_bool\_\_](#course.Course.__bool__)
    * [generate\_dict](#course.Course.generate_dict)
  * [course\_dict\_decoder](#course.course_dict_decoder)
  * [create\_course\_list](#course.create_course_list)
* [\_\_init\_\_](#__init__)
* [retry\_on\_exception](#retry_on_exception)
  * [retry\_on\_exception](#retry_on_exception.retry_on_exception)
* [probe](#probe)
  * [Probe](#probe.Probe)
    * [\_\_init\_\_](#probe.Probe.__init__)
    * [\_\_enter\_\_](#probe.Probe.__enter__)
    * [\_\_exit\_\_](#probe.Probe.__exit__)
    * [probe\_courses](#probe.Probe.probe_courses)
    * [check\_status](#probe.Probe.check_status)
* [record\_keeper](#record_keeper)
  * [RecordKeeper](#record_keeper.RecordKeeper)
    * [\_\_init\_\_](#record_keeper.RecordKeeper.__init__)
    * [get\_current\_statuses](#record_keeper.RecordKeeper.get_current_statuses)
    * [check\_and\_save\_statuses](#record_keeper.RecordKeeper.check_and_save_statuses)
* [main](#main)
  * [setup\_logging](#main.setup_logging)
  * [main](#main.main)
* [status](#status)
  * [Status](#status.Status)
    * [\_\_init\_\_](#status.Status.__init__)
    * [get\_status\_dict](#status.Status.get_status_dict)
    * [\_\_str\_\_](#status.Status.__str__)
    * [\_\_bool\_\_](#status.Status.__bool__)
    * [\_\_eq\_\_](#status.Status.__eq__)
* [sms\_texter](#sms_texter)
  * [SMSTexter](#sms_texter.SMSTexter)
    * [\_\_init\_\_](#sms_texter.SMSTexter.__init__)
    * [text](#sms_texter.SMSTexter.text)
  * [construct\_dif\_msg](#sms_texter.construct_dif_msg)
  * [create\_messages](#sms_texter.create_messages)

<a id="course"></a>

# course

Course management module for NC State seat tracker.

Provides the Course class and functions to create Course instances from JSON data.

<a id="course.Course"></a>

## Course

```python
class Course()
```

Represents an NC State course with identifying information.

**Attributes**:

- `subject_code` _str_ - The department or subject code (e.g., "CSC").
- `number` _str_ - The course number (e.g., "316").
- `section` _str_ - The section identifier (e.g., "001").
- `term` _str_ - The academic term identifier (e.g., "2025 Fall Term").

<a id="course.Course.__init__"></a>

#### \_\_init\_\_

```python
def __init__(subject_code: str, number: str, section: str, term: str)
```

Initialize a Course instance with identifying information.

**Arguments**:

- `subject_code` _str_ - The department or subject code (e.g., "CSC").
- `number` _str_ - The course number (e.g., "316").
- `section` _str_ - The section identifier (e.g., "001").
- `term` _str_ - The academic term identifier (e.g., "2025 Fall Term").

<a id="course.Course.__str__"></a>

#### \_\_str\_\_

```python
def __str__()
```

Return a string representation of the course.

**Returns**:

- `str` - A formatted string with subject code, course number, section, and term
  (e.g., "CSC 316-001, 2025 Fall Term").

<a id="course.Course.__eq__"></a>

#### \_\_eq\_\_

```python
def __eq__(other: Self) -> bool
```

Checks for equality between this Course object and another.

**Arguments**:

- `other` _Course_ - The other course to compare.
  

**Returns**:

- `bool` - True if subject_code, number, section and term are equal. Otherwise False.

<a id="course.Course.__bool__"></a>

#### \_\_bool\_\_

```python
def __bool__()
```

Return the boolean value of the Course object.

A Course is considered "truthy" if it has non-empty values for
subject_code, number, and section. The term is not checked as
it may be optional in some contexts.

**Returns**:

- `bool` - True if subject_code, number, and section are all non-empty,
  False otherwise.

<a id="course.Course.generate_dict"></a>

#### generate\_dict

```python
def generate_dict()
```

Generate a dictionary representation of the Course object.

**Returns**:

- `dict` - A dictionary containing the course information with keys:
  - "subjectCode": The department or subject code
  - "number": The course number
  - "section": The section identifier
  - "term": The academic term

<a id="course.course_dict_decoder"></a>

#### course\_dict\_decoder

```python
def course_dict_decoder(course_dict) -> Course
```

Create a Course object from a dictionary representation.

**Arguments**:

- `course_dict` _dict_ - A dictionary containing course information with keys:
  - "subjectCode": The department or subject code
  - "number": The course number
  - "section": The section identifier
  - "term": The academic term
  

**Returns**:

- `Course` - A Course object created from the dictionary data.

<a id="course.create_course_list"></a>

#### create\_course\_list

```python
def create_course_list(course_list_json_path: str) -> list[Course]
```

Create a list of Course objects from a JSON file using course_dict_decoder.

**Arguments**:

- `course_list_json_path` _str_ - Path to the JSON file containing course data.
  The JSON should contain an array of objects, where each object has
  the keys: "subjectCode", "number", "section", and "term".
  

**Returns**:

- `list[Course]` - A list of Course objects created from the JSON data.
  

**Raises**:

- `json.JSONDecodeError` - If the file is empty or contains invalid JSON.

<a id="__init__"></a>

# \_\_init\_\_

<a id="retry_on_exception"></a>

# retry\_on\_exception

Decorator for automatic exception handling with retry logic.

<a id="retry_on_exception.retry_on_exception"></a>

#### retry\_on\_exception

```python
def retry_on_exception(retries=1)
```

Decorator that retries a function call on exception.

**Arguments**:

- `retries` _int_ - Maximum number of retry attempts.
  

**Returns**:

- `function` - Decorated function with retry logic.

<a id="probe"></a>

# probe

Web scraping module for checking NC State course seat availability.

Uses Selenium WebDriver to navigate the NC State course catalog and extract
seat availability information for tracked courses.

<a id="probe.Probe"></a>

## Probe

```python
class Probe()
```

Web scraper for checking NC State course seat availability.

Uses Selenium WebDriver to navigate the course catalog and extract
seat information for multiple courses.

**Attributes**:

- `courses` _list[Course]_ - List of courses to check.
- `pause_between` _float_ - Delay between course checks in seconds.
- `webdriver_wait_time` _float_ - Maximum wait time for web elements.

<a id="probe.Probe.__init__"></a>

#### \_\_init\_\_

```python
def __init__(courses: list[Course],
             pause_between: float = 0,
             webdriver_wait_time: float = 10)
```

Initialize the Probe with courses and timing configuration.

**Arguments**:

- `courses` _list[Course]_ - List of courses to monitor.
- `pause_between` _float_ - Delay between course checks in seconds.
- `webdriver_wait_time` _float_ - Maximum wait time for web elements.

<a id="probe.Probe.__enter__"></a>

#### \_\_enter\_\_

```python
def __enter__()
```

Initialize and configure the Chrome WebDriver.

**Returns**:

- `Probe` - Self for context manager usage.

<a id="probe.Probe.__exit__"></a>

#### \_\_exit\_\_

```python
def __exit__(exc_type, exc_val, exc_tb)
```

Close the WebDriver and clean up resources.

<a id="probe.Probe.probe_courses"></a>

#### probe\_courses

```python
def probe_courses() -> list[Status]
```

Check seat availability for all tracked courses.

**Returns**:

- `list[Status]` - Status objects for each course checked.

<a id="probe.Probe.check_status"></a>

#### check\_status

```python
@retry_on_exception(retries=3)
def check_status(course: Course, _retries_left=0) -> Status
```

Check seat availability for a single course.

Navigates to the NC State course catalog, searches for the course,
and extracts seat availability information.

**Arguments**:

- `course` _Course_ - Course to check.
- `_retries_left` _int_ - Retries remaining (used by retry decorator).
  

**Returns**:

- `Status` - Current seat availability status.

<a id="record_keeper"></a>

# record\_keeper

Record keeping module for tracking course seat availability changes.

Manages storage of course status history and detects changes
between current and previous seat availability data.

<a id="record_keeper.RecordKeeper"></a>

## RecordKeeper

```python
class RecordKeeper()
```

Manages course status tracking and change detection.

Stores course seat availability history in JSON format and identifies
when status changes occur between checks.

**Attributes**:

- `courses` _list[Course]_ - List of courses to monitor.
- `record_path` _str_ - Path to the JSON file storing status history.
- `pause_between` _float_ - Delay between course checks in seconds.
- `probe` _Probe_ - Web scraper for checking current course statuses.

<a id="record_keeper.RecordKeeper.__init__"></a>

#### \_\_init\_\_

```python
def __init__(courses: list[Course],
             record_path: str,
             pause_between: float = 0)
```

Initialize RecordKeeper with courses and storage configuration.

**Arguments**:

- `courses` _list[Course]_ - List of courses to monitor.
- `record_path` _str_ - Path to JSON file for storing status history.
- `pause_between` _float_ - Delay between course checks in seconds.

<a id="record_keeper.RecordKeeper.get_current_statuses"></a>

#### get\_current\_statuses

```python
def get_current_statuses() -> list[Status]
```

Retrieve current seat availability for all tracked courses.

**Returns**:

- `list[Status]` - Current status for each course.

<a id="record_keeper.RecordKeeper.check_and_save_statuses"></a>

#### check\_and\_save\_statuses

```python
def check_and_save_statuses(
) -> list[tuple[str, Course, Status | None, Status | None]]
```

Check current course statuses and save changes to record file.

Loads existing status records, checks for changes, and updates the
JSON file with statuses that have changed.

**Returns**:

  list[tuple[str, Course, Status | None, Status | None]]:
  List of detected status changes.

<a id="main"></a>

# main

Main entry point for the NC State seat tracker application.

Monitors course seat availability and sends SMS notifications when status changes occur.

<a id="main.setup_logging"></a>

#### setup\_logging

```python
def setup_logging()
```

Set up logging configuration with rotating file handlers.

**Returns**:

- `logging.Logger` - Configured logger for this program.

<a id="main.main"></a>

#### main

```python
@retry_on_exception(retries=number_of_retries)
def main(_retries_left=0)
```

Check course seat availability and send SMS notifications for changes.

**Arguments**:

- `_retries_left` _int_ - Number of retries remaining (used by retry decorator).

<a id="status"></a>

# status

Course seat availability status representation.

Defines the Status class for storing and managing course seat availability data.

<a id="status.Status"></a>

## Status

```python
class Status()
```

Represents seat availability status for a course at a specific time.

**Attributes**:

- `course` _Course_ - The course this status belongs to.
- `status` _str | None_ - Current enrollment status (e.g., "Open", "Waitlist").
- `open_seats` _int | None_ - Number of available seats.
- `total_seats` _int | None_ - Total number of seats in the course.
- `waitlist_seats` _int | None_ - Number of waitlist seats available.
- `time_stamp` _float_ - Unix timestamp when status was recorded.

<a id="status.Status.__init__"></a>

#### \_\_init\_\_

```python
def __init__(course: Course,
             status: str | None,
             open_seats: int | None,
             total_seats: int | None,
             waitlist_seats: int | None = None)
```

Initialize a Status instance with seat availability data.

**Arguments**:

- `course` _Course_ - The course this status represents.
- `status` _str | None_ - Current enrollment status.
- `open_seats` _int | None_ - Number of available seats.
- `total_seats` _int | None_ - Total number of seats.
- `waitlist_seats` _int | None_ - Number of waitlist seats available.
- `time_stamp` _float_ - Unix timestamp (defaults to current time).

<a id="status.Status.get_status_dict"></a>

#### get\_status\_dict

```python
def get_status_dict() -> dict
```

Convert status data to dictionary format for storage to JSON file.

**Returns**:

- `dict` - Dictionary containing all status information.

<a id="status.Status.__str__"></a>

#### \_\_str\_\_

```python
def __str__()
```

Return a formatted string representation of the status.

**Returns**:

- `str` - Multi-line string showing status, seats, and waitlist info.

<a id="status.Status.__bool__"></a>

#### \_\_bool\_\_

```python
def __bool__() -> bool
```

Return True if any status information is available.

**Returns**:

- `bool` - True if status contains meaningful data.

<a id="status.Status.__eq__"></a>

#### \_\_eq\_\_

```python
def __eq__(other: Self) -> bool
```

Check equality between two Status objects.

**Returns**:

- `bool` - True if all status fields are equal excluding timestamp.

<a id="sms_texter"></a>

# sms\_texter

SMS notification module for course seat availability changes.

Handles sending SMS messages via Twilio when course status changes are detected.

<a id="sms_texter.SMSTexter"></a>

## SMSTexter

```python
class SMSTexter()
```

SMS client for sending course status notifications via Twilio.

<a id="sms_texter.SMSTexter.__init__"></a>

#### \_\_init\_\_

```python
def __init__()
```

Initialize Twilio client with credentials from environment variables.

<a id="sms_texter.SMSTexter.text"></a>

#### text

```python
def text(number: str, message_body: str)
```

Send an SMS message to the specified number.

**Arguments**:

- `number` _str_ - Phone number to send message to.
- `message_body` _str_ - Content of the SMS message.

<a id="sms_texter.construct_dif_msg"></a>

#### construct\_dif\_msg

```python
def construct_dif_msg(old_status: Status, new_status: Status) -> str
```

Create a formatted message showing changes between two course statuses.

**Arguments**:

- `old_status` _Status_ - Previous course status.
- `new_status` _Status_ - Current course status.
  

**Returns**:

- `str` - Formatted message highlighting status differences.

<a id="sms_texter.create_messages"></a>

#### create\_messages

```python
def create_messages(
    status_changes: list[tuple[str, Course, Status | None, Status | None]]
) -> list[str]
```

Generate SMS messages for a list of course status changes.

**Arguments**:

- `status_changes` - List of tuples containing (action, course, old_status, new_status).
  

**Returns**:

- `list[str]` - List of formatted SMS messages ready to send.

