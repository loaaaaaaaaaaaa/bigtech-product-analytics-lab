"""Capture a dashboard preview after Streamlit finishes rendering."""

from pathlib import Path
import time

from selenium import webdriver
from selenium.webdriver.chrome.options import Options


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "assets" / "dashboard_preview.png"
CUSTOMER_OUTPUT = ROOT / "assets" / "customer_segments_preview.png"
AB_OUTPUT = ROOT / "assets" / "ab_experiment_preview.png"

options = Options()
options.add_argument("--headless=new")
options.add_argument("--disable-gpu")
options.add_argument("--no-sandbox")
options.add_argument("--window-size=1600,1200")
driver = webdriver.Chrome(options=options)
try:
    driver.get("http://localhost:8501")
    deadline = time.time() + 40
    while time.time() < deadline:
        if "Product Analytics Lab" in driver.page_source:
            break
        time.sleep(1)
    time.sleep(5)
    driver.save_screenshot(str(OUTPUT))
    tabs = driver.find_elements("css selector", 'button[role="tab"]')
    if len(tabs) >= 4:
        tabs[1].click()
        time.sleep(5)
        driver.save_screenshot(str(CUSTOMER_OUTPUT))
        tabs = driver.find_elements("css selector", 'button[role="tab"]')
        tabs[2].click()
        time.sleep(5)
        driver.save_screenshot(str(AB_OUTPUT))
    print(f"Saved dashboard screenshots to {OUTPUT.parent}")
finally:
    driver.quit()
