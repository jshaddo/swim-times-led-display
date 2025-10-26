#!/usr/bin/env python3
"""
USA Swimming Times Search Scraper
Scrapes times from usaswimming.org/times for a specific swimmer
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
import time
import json
from datetime import datetime
import os
import re

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(SCRIPT_DIR)
DATA_FILE = os.path.join(PROJECT_DIR, "data", "swim_times.json")

# Swimmer info
FIRST_NAME = "Cooper"
LAST_NAME = "Shaddock"

# USA Swimming Times Search
SEARCH_URL = "https://www.usaswimming.org/times/individual-times-search"

# Standards for calculating next goals
STANDARDS_SCY = {
    '50 Free': {'BB': 25.99, 'A': 24.79, 'AA': 23.49, 'AAA': 22.49, 'AAAA': 21.79},
    '100 Free': {'BB': 56.49, 'A': 53.79, 'AA': 50.99, 'AAA': 48.79, 'AAAA': 47.29},
    '200 Free': {'BB': 123.49, 'A': 117.49, 'AA': 111.29, 'AAA': 106.49, 'AAAA': 103.29},
    '500 Free': {'BB': 332.99, 'A': 316.99, 'AA': 300.49, 'AAA': 287.99, 'AAAA': 279.29},
    '1000 Free': {'BB': 698.99, 'A': 665.99, 'AA': 631.99, 'AAA': 605.99, 'AAAA': 587.99},
    '1650 Free': {'BB': 1169.99, 'A': 1114.99, 'AA': 1058.99, 'AAA': 1014.99, 'AAAA': 984.99},
    '50 Back': {'BB': 29.59, 'A': 28.19, 'AA': 26.69, 'AAA': 25.59, 'AAAA': 24.79},
    '100 Back': {'BB': 63.49, 'A': 60.49, 'AA': 57.29, 'AAA': 54.89, 'AAAA': 53.19},
    '200 Back': {'BB': 137.99, 'A': 131.49, 'AA': 124.49, 'AAA': 119.29, 'AAAA': 115.49},
    '50 Breast': {'BB': 32.79, 'A': 31.19, 'AA': 29.59, 'AAA': 28.39, 'AAAA': 27.49},
    '100 Breast': {'BB': 71.49, 'A': 68.09, 'AA': 64.49, 'AAA': 61.79, 'AAAA': 59.89},
    '200 Breast': {'BB': 155.99, 'A': 148.49, 'AA': 140.49, 'AAA': 134.69, 'AAAA': 130.49},
    '50 Fly': {'BB': 28.79, 'A': 27.39, 'AA': 25.99, 'AAA': 24.89, 'AAAA': 24.09},
    '100 Fly': {'BB': 63.99, 'A': 60.99, 'AA': 57.79, 'AAA': 55.29, 'AAAA': 53.59},
    '200 Fly': {'BB': 141.99, 'A': 135.29, 'AA': 128.29, 'AAA': 122.99, 'AAAA': 119.19},
    '100 IM': {'BB': 65.99, 'A': 62.89, 'AA': 59.59, 'AAA': 57.09, 'AAAA': 55.29},
    '200 IM': {'BB': 142.99, 'A': 136.29, 'AA': 129.29, 'AAA': 123.99, 'AAAA': 120.19},
    '400 IM': {'BB': 308.99, 'A': 294.49, 'AA': 279.49, 'AAA': 267.99, 'AAAA': 259.49}
}

def setup_driver():
    """Set up Chrome driver"""
    chrome_options = Options()
    chrome_options.add_argument('--headless')
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    chrome_options.add_argument('--window-size=1920,1080')
    
    service = Service('/usr/bin/chromedriver')
    
    try:
        driver = webdriver.Chrome(service=service, options=chrome_options)
        return driver
    except Exception as e:
        print(f"Error setting up driver: {e}")
        return None

def time_str_to_seconds(time_str):
    """Convert time string to seconds"""
    if not time_str or time_str.strip() == '':
        return None
    
    time_str = time_str.strip()
    
    try:
        if ':' in time_str:
            parts = time_str.split(':')
            minutes = int(parts[0])
            seconds = float(parts[1])
            return minutes * 60 + seconds
        else:
            return float(time_str)
    except:
        return None

def get_next_standard(event, current_time, course='SCY'):
    """Calculate next time standard"""
    if course != 'SCY' or event not in STANDARDS_SCY:
        return None
    
    standards = STANDARDS_SCY[event]
    for level in ['BB', 'A', 'AA', 'AAA', 'AAAA']:
        if current_time > standards[level]:
            return {
                'level': level,
                'time': standards[level],
                'improvement_needed': round(current_time - standards[level], 2)
            }
    return None

def parse_swim_times(driver):
    """Parse swim times from the page"""
    times_data = []
    
    try:
        time.sleep(3)
        
        rows = driver.find_elements(By.TAG_NAME, "tr")
        
        print(f"\nParsing {len(rows)} rows...")
        
        for i, row in enumerate(rows):
            try:
                cells = row.find_elements(By.TAG_NAME, "td")
                
                if len(cells) < 4:
                    continue
                
                row_text = [cell.text.strip() for cell in cells]
                
                if row_text and any(row_text):
                    print(f"Row {i}: {' | '.join(row_text[:6])}")
                
                for j, text in enumerate(row_text):
                    if any(stroke in text for stroke in ['FR', 'BK', 'BR', 'FL', 'Free', 'Back', 'Breast', 'Fly', 'IM']):
                        event = text
                        
                        # Determine course from event string
                        course = 'SCY'
                        if 'LCM' in event or ' LC' in event:
                            course = 'LCM'
                        elif 'SCM' in event:
                            course = 'SCM'
                        
                        # Remove course suffix
                        event = event.replace(' SCY', '').replace(' LCM', '').replace(' SCM', '')
                        event = event.replace(' LC', '').replace(' SC', '')
                        
                        # Convert abbreviations to full names
                        event = event.replace(' FR', ' Free')
                        event = event.replace(' BK', ' Back')
                        event = event.replace(' BR', ' Breast')
                        event = event.replace(' FL', ' Fly')
                        
                        if j + 1 < len(row_text):
                            time_str = row_text[j + 1]
                            time_seconds = time_str_to_seconds(time_str)
                            
                            if time_seconds:
                                # Try to find date
                                date = ''
                                for cell_text in row_text:
                                    if re.search(r'\d{4}', cell_text) and ('AR' in cell_text or 'OK' in cell_text or 'Meet' in cell_text):
                                        date = datetime.now().strftime('%Y-%m-%d')
                                        break
                                
                                time_entry = {
                                    'event': event,
                                    'time': time_seconds,
                                    'course': course,
                                    'date': date if date else datetime.now().strftime('%Y-%m-%d'),
                                    'meet': ''
                                }
                                
                                next_std = get_next_standard(event, time_seconds, course)
                                if next_std:
                                    time_entry['next_standard'] = next_std
                                
                                times_data.append(time_entry)
                                print(f"  ✓ Found: {event} - {time_str} ({course})")
                                break
                
            except Exception as e:
                continue
        
    except Exception as e:
        print(f"Error parsing times: {e}")
    
    return times_data

def save_times_data(times_data):
    """Save times to JSON file"""
    try:
        try:
            with open(DATA_FILE, 'r') as f:
                data = json.load(f)
        except:
            data = {
                'swimmer_name': f"{FIRST_NAME} {LAST_NAME}",
                'age': 13,
                'lsc': 'Arkansas LSC',
                'times': []
            }
        
        existing_times = {(t['event'], t.get('course', 'SCY')): t for t in data.get('times', [])}
        
        for new_time in times_data:
            key = (new_time['event'], new_time.get('course', 'SCY'))
            
            if key not in existing_times or new_time['time'] < existing_times[key]['time']:
                existing_times[key] = new_time
        
        data['times'] = sorted(existing_times.values(), key=lambda x: (x['event'], x.get('course', 'SCY')))
        data['last_updated'] = datetime.now().isoformat()
        
        os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
        with open(DATA_FILE, 'w') as f:
            json.dump(data, f, indent=2)
        
        print(f"\n✓ Saved {len(data['times'])} times to {DATA_FILE}")
        return True
        
    except Exception as e:
        print(f"Error saving data: {e}")
        return False

def scrape_times(driver):
    """Scrape swimmer times"""
    print(f"Navigating to individual times search...")
    
    try:
        driver.get(SEARCH_URL)
        time.sleep(8)
        
        print("Page loaded, filling in search form...")
        
        first_name_field = driver.find_element(By.ID, "firstOrPreferredName")
        first_name_field.clear()
        first_name_field.send_keys(FIRST_NAME)
        print(f"Entered first name: {FIRST_NAME}")
        time.sleep(1)
        
        last_name_field = driver.find_element(By.ID, "lastName")
        last_name_field.clear()
        last_name_field.send_keys(LAST_NAME)
        print(f"Entered last name: {LAST_NAME}")
        time.sleep(1)
        
        print("Pressing Enter to search...")
        last_name_field.send_keys(Keys.RETURN)
        time.sleep(8)
        
        results_html = os.path.join(PROJECT_DIR, "data", "results_page.html")
        with open(results_html, 'w', encoding='utf-8') as f:
            f.write(driver.page_source)
        
        print("\nLooking for Display Options dropdown...")
        try:
            # Try multiple methods to find the Display Options dropdown
            display_options = None
            
            # Method 1: Try by ID
            try:
                display_options = driver.find_element(By.ID, "displayOptions")
                print("Found dropdown by ID")
            except:
                pass
            
            # Method 2: Try by name attribute
            if not display_options:
                try:
                    display_options = driver.find_element(By.NAME, "displayOptions")
                    print("Found dropdown by NAME")
                except:
                    pass
            
            # Method 3: Try by label text
            if not display_options:
                try:
                    label = driver.find_element(By.XPATH, "//label[contains(text(), 'Display Options')]")
                    # Find the select element near this label
                    display_options = label.find_element(By.XPATH, "./following-sibling::select | ./following::select[1]")
                    print("Found dropdown by label")
                except:
                    pass
            
            # Method 4: Try finding any select with "Show All Times" or "Show Best Times"
            if not display_options:
                try:
                    selects = driver.find_elements(By.TAG_NAME, "select")
                    for sel in selects:
                        options = sel.find_elements(By.TAG_NAME, "option")
                        for opt in options:
                            if "Show All Times" in opt.text or "Show Best Times" in opt.text:
                                display_options = sel
                                print(f"Found dropdown by searching all selects (found {len(selects)} total)")
                                break
                        if display_options:
                            break
                except:
                    pass
            
            if display_options:
                select = Select(display_options)
                print(f"Available options: {[opt.text for opt in select.options]}")
                print("Selecting 'Show All Times'...")
                select.select_by_visible_text("Show All Times")
                time.sleep(2)
                print("✓ Selected 'Show All Times'")
            else:
                print("Could not find Display Options dropdown with any method")
                print("Will proceed with default settings")
                
        except Exception as e:
            print(f"Warning: Could not change Display Options: {e}")
            print("Continuing anyway...")
        
        print("\nLooking for See Results button...")
        see_results_button = driver.find_element(By.XPATH, "//button[contains(text(), 'See Results')]")
        print("Found See Results, clicking...")
        see_results_button.click()
        time.sleep(10)
        
        times_screenshot = os.path.join(PROJECT_DIR, "data", "swimmer_times.png")
        driver.save_screenshot(times_screenshot)
        print(f"Screenshot saved: {times_screenshot}")
        
        times_html = os.path.join(PROJECT_DIR, "data", "swimmer_times.html")
        with open(times_html, 'w', encoding='utf-8') as f:
            f.write(driver.page_source)
        print(f"HTML saved: {times_html}")
        
        print("\n" + "="*60)
        print("Parsing Cooper's swim times...")
        print("="*60)
        
        times_data = parse_swim_times(driver)
        
        if times_data:
            print(f"\n✓ Found {len(times_data)} swim times")
            
            if save_times_data(times_data):
                print("\n" + "="*60)
                print("SUCCESS! Times saved to database")
                print("The LED display will now show these times")
                print("="*60)
            else:
                print("\nError: Could not save times")
        else:
            print("\nNo times found - check swimmer_times.html to see page structure")
        
        return times_data
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        return None

def main():
    print("="*60)
    print("USA Swimming Times Scraper")
    print("="*60)
    print(f"Swimmer: {FIRST_NAME} {LAST_NAME}")
    print(f"Search URL: {SEARCH_URL}")
    print("="*60)
    
    driver = setup_driver()
    if not driver:
        print("Failed to set up driver")
        return
    
    try:
        scrape_times(driver)
    except KeyboardInterrupt:
        print("\n\nInterrupted by user")
    finally:
        try:
            driver.quit()
            print("\nBrowser closed")
        except:
            pass

if __name__ == "__main__":
    main()
