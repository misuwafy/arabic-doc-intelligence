"""Take screenshots of the Arabic Doc Intelligence app."""

import os
import time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

SCREENSHOTS_DIR = "screenshots"
os.makedirs(SCREENSHOTS_DIR, exist_ok=True)

APP_URL = "http://localhost:8502"


def get_driver():
    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--window-size=1400,900")
    options.add_argument("--force-device-scale-factor=1")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    service = Service(ChromeDriverManager().install())
    return webdriver.Chrome(service=service, options=options)


def screenshot(driver, url, filename, wait=3):
    driver.get(url)
    time.sleep(wait)
    path = os.path.join(SCREENSHOTS_DIR, filename)
    driver.save_screenshot(path)
    print(f"Saved: {path}")


def main():
    driver = get_driver()
    try:
        # 1. Upload page (landing)
        screenshot(driver, APP_URL, "01_upload_page.png", wait=5)

        # 2. Dashboard page
        screenshot(driver, APP_URL + "/?page=dashboard", "02_dashboard.png")

        # 3. Search page
        screenshot(driver, APP_URL + "/?page=search", "03_search.png")

        print("\nAll screenshots saved to screenshots/")
    finally:
        driver.quit()


if __name__ == "__main__":
    main()
