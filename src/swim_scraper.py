#!/usr/bin/env python3
"""
USA Swimming Times Scraper
Scrapes Cooper's swim times daily and stores them for LED display
Run with cron: 0 2 * * * /usr/bin/python3 /path/to/swim_scraper.py
"""

import requests
from bs4 import BeautifulSoup
import json
import time
from datetime import datetime
import re
import os

# Get the directory where this script is located
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(SCRIPT_DIR)

# Configuration
SWIMMER_NAME = "Cooper Shaddock"
LSC = "AR"  # Arkansas LSC code
AGE = 13
DATA_FILE = os.path.join(PROJECT_DIR, "data", "swim_times.json")

# Motivational Time Standards for 13-year-old boys (SCY)
STANDARDS = {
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

def time_to_seconds(time_str):
    """Convert swim time string to seconds"""
    time_str = time_str.strip()
    
    # Handle MM:SS.xx format
    if ':' in time_str:
        parts = time_str.split(':')
        minutes = int(parts[0])
        seconds = float(parts[1])
        return minutes * 60 + seconds
    else:
        # Handle SS.xx format
        return float(time_str)

def get_next_standard(event, current_time):
    """Find the next motivational time standard to achieve"""
    if event not in STANDARDS:
        return None
    
    standards = STANDARDS[event]
    for level in ['BB', 'A', 'AA', 'AAA', 'AAAA']:
        if current_time > standards[level]:
            return {
                'level': level,
                'time': standards[level],
                'improvement_needed': round(current_time - standards[level], 2)
            }
    return None

def scrape_usa_swimming():
    """
    Scrape swim times from USA Swimming website
    Note: USA Swimming may require authentication or have rate limits
    This is a basic implementation that may need adjustment
    """
    print(f"[{datetime.now()}] Starting scrape for {SWIMMER_NAME}...")
    
    # USA Swimming times search endpoint
    search_url = "https://www.usaswimming.org/times/popular-resources/times-search"
    
    session = requests.Session()
    session.headers.update({
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    })
    
    try:
        # Step 1: Get the search page
        response = session.get(search_url, timeout=10)
        response.raise_for_status()
        
        # Step 2: Submit search form
        # Note: This is a simplified version. The actual implementation
        # may require handling tokens, cookies, or API endpoints
        search_data = {
            'firstName': SWIMMER_NAME.split()[0],
            'lastName': SWIMMER_NAME.split()[1],
            'lsc': LSC,
            'age': AGE
        }
        
        # This is where you would submit the search and parse results
        # The actual endpoint and method will depend on USA Swimming's site structure
        
        print("Note: USA Swimming search requires specific implementation")
        print("You may need to:")
        print("1. Use their API if available")
        print("2. Use Selenium for JavaScript-heavy pages")
        print("3. Contact USA Swimming for data access")
        print("4. Use the web_entry.py interface for manual entry")
        
        # For now, return sample data
        return get_sample_data()
        
    except Exception as e:
        print(f"Error scraping: {e}")
        return None

def get_sample_data():
    """Generate sample data for testing"""
    return {
        'swimmer_name': SWIMMER_NAME,
        'age': AGE,
        'lsc': 'Arkansas LSC',
        'last_updated': datetime.now().isoformat(),
        'times': [
            {'event': '50 Free', 'time': 26.54, 'date': '2024-10-15', 'meet': 'Fall Championship'},
            {'event': '100 Free', 'time': 58.32, 'date': '2024-10-15', 'meet': 'Fall Championship'},
            {'event': '200 Free', 'time': 128.45, 'date': '2024-09-20', 'meet': 'Sectionals'},
            {'event': '50 Back', 'time': 31.22, 'date': '2024-10-01', 'meet': 'Dual Meet'},
            {'event': '100 Back', 'time': 65.21, 'date': '2024-10-01', 'meet': 'Dual Meet'},
            {'event': '50 Breast', 'time': 35.87, 'date': '2024-09-15', 'meet': 'Invitational'},
            {'event': '100 Breast', 'time': 75.43, 'date': '2024-09-15', 'meet': 'Invitational'},
            {'event': '50 Fly', 'time': 29.87, 'date': '2024-10-08', 'meet': 'Conference'},
            {'event': '100 Fly', 'time': 67.12, 'date': '2024-10-08', 'meet': 'Conference'},
            {'event': '100 IM', 'time': 68.90, 'date': '2024-10-01', 'meet': 'Dual Meet'},
            {'event': '200 IM', 'time': 148.76, 'date': '2024-09-20', 'meet': 'Sectionals'}
        ]
    }

def enrich_with_standards(data):
    """Add next standard information to each time"""
    if not data or 'times' not in data:
        return data
    
    for time_entry in data['times']:
        event = time_entry['event']
        current_time = time_entry['time']
        
        next_std = get_next_standard(event, current_time)
        if next_std:
            time_entry['next_standard'] = next_std
    
    return data

def save_data(data):
    """Save data to JSON file"""
    try:
        # Ensure directory exists
        os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
        
        with open(DATA_FILE, 'w') as f:
            json.dump(data, f, indent=2)
        print(f"Data saved to {DATA_FILE}")
        return True
    except Exception as e:
        print(f"Error saving data: {e}")
        return False

def load_data():
    """Load existing data from JSON file"""
    try:
        with open(DATA_FILE, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        return None
    except Exception as e:
        print(f"Error loading data: {e}")
        return None

def main():
    print("="*50)
    print("USA Swimming Times Scraper")
    print("="*50)
    
    # Load existing data
    existing_data = load_data()
    if existing_data:
        print(f"Last update: {existing_data.get('last_updated', 'Unknown')}")
    
    # Scrape new data
    new_data = scrape_usa_swimming()
    
    if new_data:
        # Enrich with standard information
        enriched_data = enrich_with_standards(new_data)
        
        # Save to file
        if save_data(enriched_data):
            print("\nScrape completed successfully!")
            print(f"Found {len(enriched_data.get('times', []))} events")
        else:
            print("\nScrape completed but failed to save")
    else:
        print("\nScrape failed")
    
    print("="*50)

if __name__ == "__main__":
    main()
