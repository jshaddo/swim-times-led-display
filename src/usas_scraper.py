#!/usr/bin/env python3
"""
USA Swimming Data Hub Scraper
Scrapes times from data.usaswimming.org for a specific swimmer
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
import time
import json
from datetime import datetime
import os
import re

# Configuration
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(SCRIPT_DIR)
DATA_FILE = os.path.join(PROJECT_DIR, "data", "swim_times.json")

# Swimmer info
FIRST_NAME = "Cooper"
LAST_NAME = "Shaddock"
AGE = 13

# USA Swimming Data Hub URL
DATAHUB_URL = "https://data.usaswimming.org/datahub/usas/individualsearch/times"

def setup_driver():
    """Set up headless Chrome driver"""
    chrome_options = Options()
    chrome_options.add_argument('--headless')
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    chrome_options.add_argument('--disable-gpu')
    chrome_options.add_argument('--window-size=1920,1080')
    
    service = Service('/usr/bin/chromedriver')
    
    try:
        driver = webdriver.Chrome(service=service, options=chrome_options)
        return driver
    except Exception as e:
        print(f"Error setting up driver: {e}")
        return None

def time_str_to_seconds(time_str):
    """Convert swim time string to seconds"""
    if not time_str or time_str == '--':
        return None
    
    time_str = time_str.strip()
    
    try:
        # Handle MM:SS.xx format
        if ':' in time_str:
            parts = time_str.split(':')
            minutes = int(parts[0])
            seconds = float(parts[1])
            return minutes * 60 + seconds
        else:
            # Handle SS.xx format
            return float(time_str)
    except:
        return None

def scrape_usas_times(driver):
    """Scrape times from USA Swimming Data Hub"""
    print(f"Navigating to USA Swimming Data Hub...")
    
    try:
        driver.get(DATAHUB_URL)
        print("Page loaded, waiting for JavaScript to render...")
        
        # Wait much longer for JavaScript to load
        time.sleep(10)
        
        # Try to wait for specific elements
        print("Waiting for form elements to appear...")
        try:
            wait = WebDriverWait(driver, 20)
            wait.until(lambda d: len(d.find_elements(By.TAG_NAME, "input")) > 3)
            print("Form elements appeared!")
        except:
            print("Timed out waiting for form elements")
        
        # Take screenshot
        screenshot_path = os.path.join(PROJECT_DIR, "data", "datahub_page.png")
        driver.save_screenshot(screenshot_path)
        print(f"Screenshot saved to {screenshot_path}")
        
        # Save page source
        page_source = driver.page_source
        debug_file = os.path.join(PROJECT_DIR, "data", "datahub_page.html")
        with open(debug_file, 'w') as f:
            f.write(page_source)
        print(f"Page source saved to {debug_file}")
        
        # Count elements
        all_inputs = driver.find_elements(By.TAG_NAME, "input")
        all_buttons = driver.find_elements(By.TAG_NAME, "button")
        all_selects = driver.find_elements(By.TAG_NAME, "select")
        
        print(f"\nFound {len(all_inputs)} inputs")
        print(f"Found {len(all_buttons)} buttons")
        print(f"Found {len(all_selects)} select dropdowns")
        
        # List all inputs
        print("\nAll input fields:")
        for i, inp in enumerate(all_inputs):
            try:
                inp_type = inp.get_attribute("type")
                inp_name = inp.get_attribute("name")
                inp_id = inp.get_attribute("id")
                inp_placeholder = inp.get_attribute("placeholder")
                inp_visible = inp.is_displayed()
                print(f"  {i}: type={inp_type}, name={inp_name}, id={inp_id}, placeholder={inp_placeholder}, visible={inp_visible}")
            except Exception as e:
                print(f"  {i}: Error reading - {e}")
        
        # List all buttons
        print("\nAll buttons:")
        for i, btn in enumerate(all_buttons[:10]):
            try:
                btn_text = btn.text
                btn_type = btn.get_attribute("type")
                btn_visible = btn.is_displayed()
                print(f"  {i}: text='{btn_text}', type={btn_type}, visible={btn_visible}")
            except:
                pass
        
        # List all select dropdowns
        print("\nAll select dropdowns:")
        for i, sel in enumerate(all_selects):
            try:
                sel_name = sel.get_attribute("name")
                sel_id = sel.get_attribute("id")
                sel_visible = sel.is_displayed()
                print(f"  {i}: name={sel_name}, id={sel_id}, visible={sel_visible}")
            except:
                pass
        
        print("\n" + "="*60)
        print("Next steps:")
        print("1. Check the screenshot to see what the page looks like")
        print("2. Check the HTML file to see the form structure")
        print("3. We'll use the field names/IDs above to fill in the form")
        print("="*60)
        
        return None
        
    except Exception as e:
        print(f"Error during scraping: {e}")
        import traceback
        traceback.print_exc()
        return None

def main():
    print("="*60)
    print("USA Swimming Data Hub Scraper")
    print("="*60)
    print(f"Swimmer: {FIRST_NAME} {LAST_NAME}")
    print(f"Age: {AGE}")
    print(f"URL: {DATAHUB_URL}")
    print("="*60)
    
    driver = setup_driver()
    if not driver:
        print("Failed to set up browser driver")
        return
    
    try:
        scrape_usas_times(driver)
    finally:
        driver.quit()
        print("\nBrowser closed")

if __name__ == "__main__":
    main()
