import platform
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options

options = Options()
options.add_argument('--no-sandbox')
options.add_argument('--disable-dev-shm-usage')

# Detect the current OS
current_os = platform.system()

if current_os == "Linux":
    chromedriver_path = "/usr/bin/chromedriver"  # or wherever your chromedriver is
    service = Service(executable_path=chromedriver_path)
    driver = webdriver.Chrome(service=service, options=options)
else:
    driver = webdriver.Chrome(options=options)

driver.get('https://www.google.com')
print(driver.title)
driver.quit()