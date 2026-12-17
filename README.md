# NCSU Seat Tracker

**Left as an artifact of my learning progression. Please do not use this. The entire Selenium automation can be replaced with an HTTP GET 💀**

A Python-based web scraper that monitors course availability at NC State University and sends SMS notifications when seat status changes.
A scheduler will automatically run the course checker every 5 minutes and send messages when seat availability changes.

**Designed for:** Raspberry Pi or other always-on Linux/macOS devices. The system requires continuous operation to monitor courses properly.

**Supported:** Ubuntu-based Linux and macOS. Windows is untested (the dependencies installed by running install-dependencies.sh will have to be installed manually).

## Technical Overview

Python 3.10+ backend with Selenium WebDriver, Node.js scheduling (node-cron), PM2 process management, Twilio SMS API, and JSON-based record keeping.

**Key Features**:

- Automated web scraping of NC State's course catalog
- Real-time SMS notifications via Twilio when seat availability changes
- Decorator-based retry logic for robust error handling and network failures
- Deployment with PM2 for 24/7 background monitoring
- Comprehensive logging for application and error tracking

## Requirements

- Python 3.10+
- Node.js 14+
- Chrome or Chromium browser
- Homebrew (macOS only)

## Setup

1. **Set up SMS notifications with Twilio:**

   **a) Create Twilio account and get credentials:**
   - Sign up for a free Twilio account: [https://www.twilio.com/try-twilio](https://www.twilio.com/try-twilio)
   - After verification, go to your [Twilio Console Dashboard](https://console.twilio.com/)
   - Note your **Account SID** and **Auth Token** from the dashboard
   - Generate your Twilio phone number

   **b) Create environment file with your credentials:**

   ```bash
   cd /path/to/ncsu-seat-tracker  # Navigate to the project directory
   touch .env
   ```

   **c) Add your credentials to `.env` in the following format**:

   Use full international format for phone numbers (e.g. +15551234567)

   ```env
   TWILIO_SID=your_account_sid_here
   TWILIO_AUTH_TOKEN=your_auth_token_here
   TWILIO_PHONE_NUMBER=your_twilio_phone_number
   MY_PHONE_NUMBER=your_phone_number
   ```

2. **Create `tracked_courses.json` to specify which courses to monitor:**

   This file tells the system which courses to check for seat availability. Create it in the project root directory:

   ```bash
   cd /path/to/ncsu-seat-tracker  # Navigate to the project directory
   touch tracked_courses.json
   ```

   **Add your courses to monitor** by editing `tracked_courses.json` with the following format:

   ```json
   [
     {
       "subjectCode": "CSC",
       "number": "316",
       "section": "001",
       "term": "2025 Fall Term"
     },
     {
       "subjectCode": "MA",
       "number": "341",
       "section": "001",
       "term": "2025 Fall Term"
     }
   ]
   ```

   **To find course information:**
   - Visit the [NC State Course Catalog](https://www.acs.ncsu.edu/php/coursecat/)
   - Use the exact subject code (e.g., "CSC", "MA", "ENG")
   - Course number should be a string (e.g., "316", "341")
   - Section format is typically "001", "002", etc.
   - Term format: "YYYY Fall Term", "YYYY Spring Term", "YYYY Summer Term 1", or "YYYY Summer Term 2"

3. **Install dependencies and start automated monitoring:**

   **a) Ensure all requirements are installed** (see Requirements section above)

   **b) Install all dependencies automatically:**

   This script installs Python packages, Node.js dependencies, PM2 process manager, and ChromeDriver:

   ```bash
   ./install-dependencies.sh
   ```

   **c) Start the automated course monitoring:**

   PM2 will run the scheduler in the background, checking courses every 5 minutes:

   ```bash
   pm2 start my_scheduler/scheduler.js --name "ncsu-seat-tracker"
   ```

## Management

**Stop the scheduler:**

```bash
pm2 stop ncsu-seat-tracker
```

**Restart the scheduler:**

```bash
pm2 start ncsu-seat-tracker
```

**Run a manual check (without scheduler):**

```bash
cd /path/to/ncsu-seat-tracker  # Navigate to the project directory
source venv/bin/activate  # Skip if already in virtual environment
python3 -m src.main
```

**For more PM2 commands and management options, see the [PM2 documentation](https://pm2.keymetrics.io/docs/usage/quick-start/).**
