#!/usr/bin/env python3
from rgbmatrix import RGBMatrix, RGBMatrixOptions, graphics
import time
import json
import os
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(SCRIPT_DIR)
DATA_FILE = os.path.join(PROJECT_DIR, "data", "swim_times.json")
CONFIG_FILE = os.path.join(PROJECT_DIR, "config", "config.json")

# Motivational Time Standards for SCY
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

# Motivational Time Standards for LCM
STANDARDS_LCM = {
    '50 Free': {'BB': 29.19, 'A': 27.79, 'AA': 26.29, 'AAA': 25.19, 'AAAA': 24.39},
    '100 Free': {'BB': 63.49, 'A': 60.39, 'AA': 57.19, 'AAA': 54.69, 'AAAA': 52.99},
    '200 Free': {'BB': 138.99, 'A': 132.19, 'AA': 125.19, 'AAA': 119.89, 'AAAA': 116.19},
    '400 Free': {'BB': 299.99, 'A': 285.49, 'AA': 270.49, 'AAA': 259.09, 'AAAA': 251.09},
    '800 Free': {'BB': 619.99, 'A': 589.99, 'AA': 558.99, 'AAA': 535.49, 'AAAA': 519.49},
    '1500 Free': {'BB': 1179.99, 'A': 1122.99, 'AA': 1063.99, 'AAA': 1019.99, 'AAAA': 989.99},
    '50 Back': {'BB': 33.29, 'A': 31.69, 'AA': 29.99, 'AAA': 28.79, 'AAAA': 27.89},
    '100 Back': {'BB': 71.49, 'A': 68.09, 'AA': 64.49, 'AAA': 61.79, 'AAAA': 59.89},
    '200 Back': {'BB': 155.99, 'A': 148.49, 'AA': 140.49, 'AAA': 134.69, 'AAAA': 130.49},
    '50 Breast': {'BB': 36.89, 'A': 35.09, 'AA': 33.29, 'AAA': 31.89, 'AAAA': 30.89},
    '100 Breast': {'BB': 80.49, 'A': 76.59, 'AA': 72.49, 'AAA': 69.49, 'AAAA': 67.29},
    '200 Breast': {'BB': 175.99, 'A': 167.49, 'AA': 158.49, 'AAA': 151.89, 'AAAA': 147.09},
    '50 Fly': {'BB': 32.39, 'A': 30.79, 'AA': 29.19, 'AAA': 27.99, 'AAAA': 27.09},
    '100 Fly': {'BB': 72.09, 'A': 68.59, 'AA': 64.99, 'AAA': 62.19, 'AAAA': 60.29},
    '200 Fly': {'BB': 160.99, 'A': 153.19, 'AA': 145.19, 'AAA': 139.09, 'AAAA': 134.79},
    '200 IM': {'BB': 161.99, 'A': 154.19, 'AA': 146.19, 'AAA': 140.09, 'AAAA': 135.79},
    '400 IM': {'BB': 349.99, 'A': 333.09, 'AA': 315.49, 'AAA': 302.39, 'AAAA': 293.09}
}

# Motivational Time Standards for SCM
STANDARDS_SCM = {
    '50 Free': {'BB': 28.39, 'A': 27.09, 'AA': 25.59, 'AAA': 24.59, 'AAAA': 23.79},
    '100 Free': {'BB': 61.49, 'A': 58.59, 'AA': 55.49, 'AAA': 53.09, 'AAAA': 51.49},
    '200 Free': {'BB': 134.99, 'A': 128.49, 'AA': 121.69, 'AAA': 116.59, 'AAAA': 112.99},
    '400 Free': {'BB': 291.99, 'A': 277.99, 'AA': 263.29, 'AAA': 252.29, 'AAAA': 244.59},
    '800 Free': {'BB': 603.99, 'A': 574.99, 'AA': 544.99, 'AAA': 522.09, 'AAAA': 506.49},
    '1500 Free': {'BB': 1149.99, 'A': 1094.99, 'AA': 1037.99, 'AAA': 994.99, 'AAAA': 965.49},
    '50 Back': {'BB': 32.39, 'A': 30.79, 'AA': 29.19, 'AAA': 27.99, 'AAAA': 27.09},
    '100 Back': {'BB': 69.49, 'A': 66.19, 'AA': 62.69, 'AAA': 60.09, 'AAAA': 58.19},
    '200 Back': {'BB': 151.99, 'A': 144.79, 'AA': 137.09, 'AAA': 131.39, 'AAAA': 127.29},
    '50 Breast': {'BB': 35.89, 'A': 34.19, 'AA': 32.39, 'AAA': 31.09, 'AAAA': 30.09},
    '100 Breast': {'BB': 78.49, 'A': 74.69, 'AA': 70.69, 'AAA': 67.79, 'AAAA': 65.69},
    '200 Breast': {'BB': 171.99, 'A': 163.69, 'AA': 154.89, 'AAA': 148.39, 'AAAA': 143.69},
    '50 Fly': {'BB': 31.49, 'A': 29.99, 'AA': 28.39, 'AAA': 27.29, 'AAAA': 26.39},
    '100 Fly': {'BB': 70.09, 'A': 66.79, 'AA': 63.29, 'AAA': 60.59, 'AAAA': 58.79},
    '200 Fly': {'BB': 156.99, 'A': 149.49, 'AA': 141.69, 'AAA': 135.79, 'AAAA': 131.59},
    '100 IM': {'BB': 71.99, 'A': 68.59, 'AA': 64.99, 'AAA': 62.29, 'AAAA': 60.39},
    '200 IM': {'BB': 157.99, 'A': 150.49, 'AA': 142.59, 'AAA': 136.69, 'AAAA': 132.49},
    '400 IM': {'BB': 341.99, 'A': 325.49, 'AA': 308.29, 'AAA': 295.49, 'AAAA': 286.49}
}

def get_standards_for_course(course):
    """Get the appropriate standards based on course"""
    if course == 'LCM':
        return STANDARDS_LCM
    elif course == 'SCM':
        return STANDARDS_SCM
    else:
        return STANDARDS_SCY

def get_next_standard(event, current_time, course='SCY'):
    """Find the next motivational time standard"""
    standards_dict = get_standards_for_course(course)
    
    if event not in standards_dict:
        return None
    
    standards = standards_dict[event]
    for level in ['BB', 'A', 'AA', 'AAA', 'AAAA']:
        if current_time > standards[level]:
            return {
                'level': level,
                'time': standards[level],
                'improvement_needed': round(current_time - standards[level], 2)
            }
    return None

def calculate_pace_improvement(event, improvement_seconds, course):
    """Calculate pace improvement needed per lap"""
    distance_str = event.split()[0]
    try:
        distance = int(distance_str)
    except:
        return None
    
    # Calculate number of laps based on pool length
    if course == 'SCY':
        pool_length = 25  # yards
        laps = distance / pool_length
    elif course == 'LCM':
        pool_length = 50  # meters
        laps = distance / pool_length
    else:  # SCM
        pool_length = 25  # meters
        laps = distance / pool_length
    
    if laps == 0:
        return None
    
    improvement_per_lap = improvement_seconds / laps
    
    return {
        'laps': int(laps),
        'per_lap': improvement_per_lap,
        'pool_length': pool_length
    }

# Pre-load fonts BEFORE initializing matrix
FONT_SMALL = graphics.Font()
FONT_SMALL.LoadFont("/home/pi/swim-times-led-display/fonts/6x10.bdf")
FONT_LARGE = graphics.Font()
FONT_LARGE.LoadFont("/home/pi/swim-times-led-display/fonts/7x13.bdf")
FONT_TINY = graphics.Font()
FONT_TINY.LoadFont("/home/pi/swim-times-led-display/fonts/5x7.bdf")


class SwimTimesDisplay:
    def __init__(self, config_path=CONFIG_FILE):
        self.config = self.load_config(config_path)
        self.setup_matrix()
        self.setup_colors()
        
    def load_config(self, config_path):
        try:
            with open(config_path, 'r') as f:
                return json.load(f)
        except:
            return self.get_default_config()
    
    def get_default_config(self):
        return {
            'display': {'rows': 32, 'cols': 64, 'chain_length': 2, 'parallel': 1,
                       'hardware_mapping': 'adafruit-hat', 'gpio_slowdown': 2,
                       'event_display_seconds': 7, 'header_display_seconds': 3},
            'colors': {'white': [255,255,255], 'blue': [0,100,255], 'green': [0,255,0],
                      'yellow': [255,255,0], 'red': [255,50,50]},
            'data_file': DATA_FILE
        }
    
    def setup_matrix(self):
        display_config = self.config.get('display', {})
        options = RGBMatrixOptions()
        options.rows = display_config.get('rows', 32)
        options.cols = display_config.get('cols', 64)
        options.chain_length = display_config.get('chain_length', 2)
        options.parallel = display_config.get('parallel', 1)
        options.hardware_mapping = display_config.get('hardware_mapping', 'adafruit-hat')
        options.gpio_slowdown = display_config.get('gpio_slowdown', 2)
        options.disable_hardware_pulsing = True
        self.matrix = RGBMatrix(options=options)
        print("Display initialized successfully")
    
    def setup_colors(self):
        self.white = graphics.Color(255, 255, 255)
        self.blue = graphics.Color(0, 100, 255)
        self.green = graphics.Color(0, 255, 0)
        self.yellow = graphics.Color(255, 255, 0)
        self.red = graphics.Color(255, 50, 50)
    
    def format_time(self, seconds):
        minutes = int(seconds // 60)
        secs = seconds % 60
        return f"{minutes}:{secs:05.2f}" if minutes > 0 else f"{secs:.2f}"
    
    def load_swim_data(self):
        try:
            with open(self.config.get('data_file', DATA_FILE), 'r') as f:
                return json.load(f)
        except:
            return None
    def display_event(self, event_data):
        self.matrix.Clear()
        time.sleep(0.05)
        
        event_name = event_data['event']
        current_time = event_data['time']
        course = event_data.get('course', 'SCY')
        
        # Recalculate next standard based on course
        next_std = get_next_standard(event_name, current_time, course)
        
        # Line 1: Event name with course
        graphics.DrawText(self.matrix, FONT_SMALL, 2, 8, self.white, f"{event_name} {course}")
        
        # Line 2: Current best time
        graphics.DrawText(self.matrix, FONT_SMALL, 2, 16, self.blue, "Best:")
        graphics.DrawText(self.matrix, FONT_SMALL, 35, 16, self.green, self.format_time(current_time))
        
        # Line 3 & 4: Next standard and improvement info
        if next_std:
            graphics.DrawText(self.matrix, FONT_SMALL, 2, 24, self.blue, f"{next_std['level']}:")
            graphics.DrawText(self.matrix, FONT_SMALL, 35, 24, self.yellow, self.format_time(next_std['time']))
            
            improvement = next_std.get('improvement_needed', 0)
            graphics.DrawText(self.matrix, FONT_TINY, 2, 31, self.red, f"-{improvement:.2f}s")
            
            # Calculate pace per lap
            pace_info = calculate_pace_improvement(event_name, improvement, course)
            if pace_info:
                per_lap = pace_info['per_lap']
                graphics.DrawText(self.matrix, FONT_TINY, 50, 31, self.red, f"({per_lap:.2f}/lap)")
        else:
            graphics.DrawText(self.matrix, FONT_SMALL, 2, 24, self.yellow, "Top Standard!")
    
    def display_header(self, swimmer_name):
        self.matrix.Clear()
        time.sleep(0.05)
        
        name_parts = swimmer_name.split()
        display_name = name_parts[0] if len(name_parts) > 0 else swimmer_name
        graphics.DrawText(self.matrix, FONT_LARGE, 20, 16, self.white, display_name)
        time.sleep(self.config.get('display', {}).get('header_display_seconds', 3))
    
    def display_no_data(self):
        self.matrix.Clear()
        graphics.DrawText(self.matrix, FONT_SMALL, 5, 12, self.yellow, "No data")
    
    def run(self):
        display_time = self.config.get('display', {}).get('event_display_seconds', 7)
        try:
            while True:
                data = self.load_swim_data()
                if not data or not data.get('times'):
                    self.display_no_data()
                    time.sleep(10)
                    continue
                swimmer_name = data.get('swimmer_name', 'Swimmer')
                self.display_header(swimmer_name)
                for event in data['times']:
                    self.display_event(event)
                    time.sleep(display_time)
                time.sleep(1)
        except KeyboardInterrupt:
            print("\nStopping...")
            self.matrix.Clear()

def main():
    print("="*60)
    print("Swim Times LED Display")
    print("="*60)
    if os.geteuid() != 0:
        print("ERROR: Must run as root (sudo)")
        sys.exit(1)
    print(f"Project directory: {PROJECT_DIR}")
    print(f"Config file: {CONFIG_FILE}")
    print(f"Data file: {DATA_FILE}")
    try:
        display = SwimTimesDisplay()
        print("Press Ctrl+C to exit")
        print("="*60)
        display.run()
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
