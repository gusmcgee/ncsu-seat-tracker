# Course Seat Listener

A Python-based web scraper that monitors course availability at NC State University and sends SMS notifications when seats become available.

## Features

- 🔍 **Real-time monitoring** of course seat availability
- 📱 **SMS notifications** via Twilio when seats open up
- 🤖 **Automated scheduling** with Node.js cron jobs
- 🧪 **Comprehensive testing** with pytest
- 🌐 **Cross-platform support** (macOS, Linux)
- 🔄 **Retry logic** for handling network issues
- 📊 **Status tracking** and change detection

## Prerequisites

- Python 3.7+
- Node.js 14+
- Chrome/Chromium browser
- Twilio account (for SMS notifications)

## Quick Start

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd courseSeatListener
   ```

2. **Install dependencies**
   ```bash
   ./install-dependencies.sh
   ```

3. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

4. **Configure courses to track**
   Edit `tracked_courses.json` with your desired courses:
   ```json
   [
     {
       "subjectCode": "CSC",
       "number": "216",
       "section": "003",
       "term": "2025 Fall Term"
     }
   ]
   ```

5. **Run the course listener**
   ```bash
   source venv/bin/activate
   cd src && python main.py
   ```

## Installation

### Automatic Installation
The easiest way to set up all dependencies:

```bash
./install-dependencies.sh
```

This script will:
- Create a Python virtual environment
- Install Python packages from `requirements.txt`
- Install Node.js packages for the scheduler
- Install ChromeDriver/Chromium (Linux) or ChromeDriver (macOS)

### Manual Installation

#### Python Dependencies
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

#### Node.js Dependencies
```bash
cd my_scheduler
npm install
```

#### ChromeDriver
- **macOS**: `brew install chromedriver`
- **Linux**: `sudo apt-get install chromium-browser chromium-chromedriver`

## Configuration

### Environment Variables
Create a `.env` file in the project root:

```env
# Twilio Configuration
TWILIO_ACCOUNT_SID=your_twilio_account_sid
TWILIO_AUTH_TOKEN=your_twilio_auth_token
TWILIO_PHONE_NUMBER=+1234567890
MY_PHONE_NUMBER=+1987654321

# Optional: Chrome Options
CHROME_HEADLESS=true
```

### Course Configuration
Edit `tracked_courses.json` to specify which courses to monitor:

```json
[
  {
    "subjectCode": "CSC",
    "number": "216", 
    "section": "003",
    "term": "2025 Fall Term"
  },
  {
    "subjectCode": "MA",
    "number": "141",
    "section": "001", 
    "term": "2025 Fall Term"
  }
]
```

## Usage

### One-time Check
```bash
source venv/bin/activate
cd src && python main.py
```

### Automated Scheduling
Use the Node.js scheduler to run checks automatically:

```bash
cd my_scheduler
node scheduler.js
```

### Running Tests
```bash
source venv/bin/activate
pytest tests/
```

## Project Structure

```
courseSeatListener/
├── src/                    # Main Python source code
│   ├── main.py            # Entry point
│   ├── probe.py           # Web scraping logic
│   ├── course.py          # Course data models
│   ├── status.py          # Status tracking
│   ├── record_keeper.py   # Data persistence
│   └── sms_texter.py      # SMS notification
├── my_scheduler/          # Node.js scheduling
│   ├── scheduler.js       # Cron job configuration
│   └── package.json       # Node.js dependencies
├── tests/                 # Test suite
│   ├── unit/             # Unit tests
│   └── integration/      # Integration tests
├── tracked_courses.json   # Course configuration
├── requirements.txt      # Python dependencies
└── install-dependencies.sh # Setup script
```

## How It Works

1. **Course Scraping**: Uses Selenium to navigate the NC State course catalog
2. **Status Detection**: Parses seat availability, waitlist information
3. **Change Tracking**: Compares current status with previous checks
4. **Notifications**: Sends SMS alerts when seats become available
5. **Persistence**: Saves status history to JSON files

## Development

### Adding New Features
1. Create feature branch: `git checkout -b feature/new-feature`
2. Write tests in `tests/unit/` or `tests/integration/`
3. Implement feature in appropriate `src/` module
4. Run tests: `pytest tests/`
5. Submit pull request

### Running Tests
```bash
# Run all tests
pytest tests/

# Run only unit tests  
pytest tests/unit/

# Run with coverage
pytest --cov=src tests/
```

### Code Quality
- **Linting**: `ruff check src/`
- **Formatting**: `black src/`
- **Type Checking**: `mypy src/`

## Deployment

### Linux Server Deployment
1. Clone repository on server
2. Run `./install-dependencies.sh`
3. Configure environment variables
4. Set up cron job or systemd service
5. Monitor logs for proper operation

### Example Cron Job
```bash
# Check every 5 minutes during business hours
*/5 8-17 * * 1-5 cd /path/to/courseSeatListener && ./venv/bin/python src/main.py
```

## Troubleshooting

### Common Issues

**ChromeDriver not found**
```bash
# Verify installation
command -v chromedriver

# Reinstall if needed
./install-dependencies.sh
```

**Import errors**
```bash
# Ensure virtual environment is activated
source venv/bin/activate

# Verify all packages installed
pip list
```

**SMS not sending**
- Check Twilio credentials in `.env`
- Verify phone numbers are in correct format (+1234567890)
- Check Twilio account balance

**Course not found**
- Verify course details in `tracked_courses.json`
- Check if course exists in current term
- Review NC State course catalog manually

## Contributing

1. Fork the repository
2. Create a feature branch
3. Write tests for new functionality
4. Ensure all tests pass
5. Submit a pull request

## License

This project is for educational purposes. Please use responsibly and in accordance with NC State's terms of service.

## Acknowledgments

- NC State University for providing the course catalog
- Twilio for SMS services
- Selenium WebDriver for browser automation