# NCSU Seat Tracker

A Python-based web scraper that monitors course availability at NC State University and sends SMS notifications when seat status changes.
The scheduler will automatically run the course checker every 5 minutes and send messages when seat availability changes.

**Designed for:** Raspberry Pi or other always-on Linux/macOS devices. The system requires continuous operation to monitor courses properly.

**Supported:** Ubuntu-based Linux and macOS. Windows is untested.

## Requirements
- Python 3.x
- Node.js
- Chrome or Chromium browser
- Homebrew (macOS only)

## Setup

**Note:** All commands should be run from the `ncsu-seat-tracker` project directory with the virtual environment activated (`source venv/bin/activate`).

1. **Configure your environment and settings:**
   - Get a Twilio account and phone number for SMS notifications ([sign up here](https://www.twilio.com/try-twilio))
   - Create a `.env` file with your SMS credentials:
     ```
     TWILIO_ACCOUNT_SID=your_account_sid
     TWILIO_AUTH_TOKEN=your_auth_token
     TWILIO_PHONE_NUMBER=your_twilio_number
     YOUR_PHONE_NUMBER=your_personal_number
     ```
2. **Add courses to monitor in `tracked_courses.json`:** (example)
     ```json
     [
       {
         "subjectCode": "CSC",
         "number": "316",
         "section": "001",
         "term": "2025 Fall Term"
       }
     ]
     ```

4. **Install dependencies and create scheduler:**
   
   This will install Python packages, Node.js dependencies, PM2, ChromeDriver, and start the automated course monitoring.
   
   ```bash
   ./install-dependencies.sh
   source venv/bin/activate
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
source venv/bin/activate  # Skip if already in virtual environment
python -m src.main
```
