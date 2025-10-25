#!/usr/bin/env python3
"""
LED Matrix Display for Swim Times
Displays current best times and next motivational standards
Reads data from JSON file updated by scraper or web interface
Requires: rpi-rgb-led-matrix library

Usage:
    sudo python3 swim_display.py

Installation:
    See: https://github.com/hzeller/rpi-rgb-led-matrix
"""

from rgbmatrix import RGBMatrix, RGBMatrixOptions, graphics
import time
import json
from datetime import datetime
import os
import sys

# Get the directory where this script is located
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(SCRIPT_DIR)

# Default paths
DATA_FILE = os.path.join(PROJECT_DIR, "data", "swim_times.json")
CONFIG_FILE = os.path.join(PROJECT_DIR, "config", "config.json")

class SwimTimesDisplay:
    def __init__(self, config_path=CONFIG_FILE):
        """Initialize the display with configuration"""
        self.config = self.load_config(config_path)
        self.setup_matrix()
        self.load_fonts()
        self.setup_colors()
        
    def load_config(self, config_path):
        """Load configuration from JSON file"""
        try:
            with open(config_path, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            print(f"Config file not found: {config_path}")
            print("Using default configuration")
            return self.get_default_config()
        except Exception as e:
            print(f"Error loading config: {e}")
            return self.get_default_config()
    
    def get_default_config(self):
        """Return default configuration"""
        return {
            'display': {
                'rows': 32,
                'cols': 128,
                'chain_length': 1,
                'parallel': 1,
                'hardware_mapping': 'regular',
                'gpio_slowdown': 4,
                'event_display_seconds': 5,
                'header_display_seconds': 3,
                'brightness': 100,
                'pwm_bits': 11,
                'pwm_lsb_nanoseconds': 130
            },
            'colors': {
                'white': [255, 255, 255],
                'blue': [0, 100, 255],
                'green': [0, 255, 0],
                'yellow': [255, 255, 0],
                'red': [255, 50, 50]
            },
            'data_file': DATA_FILE
        }
    
    def setup_matrix(self):
        """Configure and initialize the LED matrix"""
        display_config = self.config.get('display', {})
        
        options = RGBMatrixOptions()
        options.rows = display_config.get('rows', 32)
        options.cols = display_config.get('cols', 128)
        options.chain_length = display_config.get('chain_length', 1)
        options.parallel = display_config.get('parallel', 1)
        options.hardware_mapping = display_config.get('hardware_mapping', 'regular')
        options.gpio_slowdown = display_config.get('gpio_slowdown', 4)
        
        # Additional options for better display quality
        options.brightness = display_config.get('brightness', 100)
        options.pwm_bits = display_config.get('pwm_bits', 11)
        options.pwm_lsb_nanoseconds = display_config.get('pwm_lsb_nanoseconds', 130)
        
        # Performance options
        options.disable_hardware_pulsing = False
        options.show_refresh_rate = False
        
        try:
            self.matrix = RGBMatrix(options=options)
            self.canvas = self.matrix.CreateFrameCanvas()
        except Exception as e:
            print(f"Error initializing matrix: {e}")
            print("Make sure you're running as root (sudo) and hardware is connected")
            raise
        
    def load_fonts(self):
        """Load fonts for display"""
        try:
            # Try to load TrueType fonts
            self.font_large = graphics.Font()
            self.font_large.LoadFont("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
            
            self.font_small = graphics.Font()
            self.font_small.LoadFont("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
            
            print("Loaded TrueType fonts")
        except Exception as e:
            print(f"Could not load TrueType fonts: {e}")
            print("Falling back to BDF fonts")
            try:
                # Fall back to BDF fonts
                self.font_large = graphics.Font()
                self.font_large.LoadFont("/usr/share/fonts/X11/misc/7x13B.bdf")
                
                self.font_small = graphics.Font()
                self.font_small.LoadFont("/usr/share/fonts/X11/misc/6x10.bdf")
            except Exception as e2:
                print(f"Error loading BDF fonts: {e2}")
                raise
    
    def setup_colors(self):
        """Setup color definitions"""
        colors = self.config.get('colors', {})
        
        self.white = self.create_color(colors.get('white', [255, 255, 255]))
        self.blue = self.create_color(colors.get('blue', [0, 100, 255]))
        self.green = self.create_color(colors.get('green', [0, 255, 0]))
        self.yellow = self.create_color(colors.get('yellow', [255, 255, 0]))
        self.red = self.create_color(colors.get('red', [255, 50, 50]))
    
    def create_color(self, rgb):
        """Create a color object from RGB list"""
        return graphics.Color(rgb[0], rgb[1], rgb[2])
    
    def format_time(self, seconds):
        """Convert seconds to swim time format (MM:SS.xx)"""
        minutes = int(seconds // 60)
        secs = seconds % 60
        if minutes > 0:
            return f"{minutes}:{secs:05.2f}"
        return f"{secs:.2f}"
    
    def load_swim_data(self):
        """Load swim times from JSON file"""
        data_file = self.config.get('data_file', DATA_FILE)
        try:
            with open(data_file, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            print(f"Data file not found: {data_file}")
            print(f"Please create the file or run web_entry.py to add times")
            return None
        except json.JSONDecodeError as e:
            print(f"Error parsing JSON: {e}")
            return None
        except Exception as e:
            print(f"Error loading data: {e}")
            return None
    
    def display_event(self, event_data):
        """Display a single event with current and target times"""
        self.canvas.Clear()
        
        event_name = event_data['event']
        current_time = event_data['time']
        
        # Event name at top (line 1)
        graphics.DrawText(self.canvas, self.font_small, 2, 8, 
                         self.white, event_name)
        
        # Current time (line 2)
        graphics.DrawText(self.canvas, self.font_small, 2, 18,
                         self.blue, "Best:")
        graphics.DrawText(self.canvas, self.font_large, 35, 18,
                         self.green, self.format_time(current_time))
        
        # Next standard if available (line 3)
        if 'next_standard' in event_data and event_data['next_standard']:
            std = event_data['next_standard']
            graphics.DrawText(self.canvas, self.font_small, 2, 28,
                             self.blue, f"{std['level']}:")
            graphics.DrawText(self.canvas, self.font_large, 35, 28,
                             self.yellow, self.format_time(std['time']))
            
            # Improvement needed
            improvement = std.get('improvement_needed', 0)
            graphics.DrawText(self.canvas, self.font_small, 90, 28,
                             self.red, f"-{improvement:.2f}s")
        else:
            graphics.DrawText(self.canvas, self.font_small, 2, 28,
                             self.yellow, "Top Standard!")
        
        # Swap canvas to display
        self.canvas = self.matrix.SwapOnVSync(self.canvas)
    
    def display_header(self, swimmer_name):
        """Display swimmer name header"""
        self.canvas.Clear()
        
        # Split name and show first name or full name
        name_parts = swimmer_name.split()
        display_name = name_parts[0] if len(name_parts) > 0 else swimmer_name
        
        # Center the name (approximate)
        x_pos = max(2, (self.config.get('display', {}).get('cols', 128) - len(display_name) * 7) // 2)
        
        graphics.DrawText(self.canvas, self.font_large, x_pos, 15,
                         self.white, display_name)
        
        self.canvas = self.matrix.SwapOnVSync(self.canvas)
        
        # Show header for configured duration
        header_time = self.config.get('display', {}).get('header_display_seconds', 3)
        time.sleep(header_time)
    
    def display_error(self, message):
        """Display error message"""
        self.canvas.Clear()
        graphics.DrawText(self.canvas, self.font_small, 2, 15,
                         self.red, message)
        self.canvas = self.matrix.SwapOnVSync(self.canvas)
    
    def display_no_data(self):
        """Display message when no data is available"""
        self.canvas.Clear()
        graphics.DrawText(self.canvas, self.font_small, 5, 12,
                         self.yellow, "No swim data")
        graphics.DrawText(self.canvas, self.font_small, 10, 22,
                         self.white, "available")
        self.canvas = self.matrix.SwapOnVSync(self.canvas)
    
    def display_loading(self):
        """Display loading message"""
        self.canvas.Clear()
        graphics.DrawText(self.canvas, self.font_small, 20, 16,
                         self.blue, "Loading...")
        self.canvas = self.matrix.SwapOnVSync(self.canvas)
    
    def run(self):
        """Main display loop"""
        display_time = self.config.get('display', {}).get('event_display_seconds', 5)
        
        self.display_loading()
        time.sleep(1)
        
        try:
            while True:
                # Load latest data
                data = self.load_swim_data()
                
                if not data:
                    self.display_no_data()
                    time.sleep(10)
                    continue
                
                times = data.get('times', [])
                if len(times) == 0:
                    self.display_no_data()
                    time.sleep(10)
                    continue
                
                # Show header with swimmer name
                swimmer_name = data.get('swimmer_name', 'Swimmer')
                self.display_header(swimmer_name)
                
                # Cycle through all events
                for event in times:
                    self.display_event(event)
                    time.sleep(display_time)
                
                # Brief pause before reloading data
                time.sleep(1)
                    
        except KeyboardInterrupt:
            print("\nStopping display...")
            self.cleanup()
        except Exception as e:
            print(f"Error in display loop: {e}")
            self.cleanup()
            raise
    
    def cleanup(self):
        """Clean up resources and clear display"""
        try:
            self.canvas.Clear()
            self.matrix.Clear()
            print("Display cleared and stopped")
        except Exception as e:
            print(f"Error during cleanup: {e}")

def main():
    """Main entry point"""
    print("="*60)
    print("Swim Times LED Display")
    print("="*60)
    
    # Check if running as root
    if os.geteuid() != 0:
        print("ERROR: This script must be run as root (sudo)")
        print("GPIO access requires root privileges")
        print("\nUsage: sudo python3 swim_display.py")
        sys.exit(1)
    
    print(f"Project directory: {PROJECT_DIR}")
    print(f"Config file: {CONFIG_FILE}")
    print(f"Data file: {DATA_FILE}")
    print("")
    
    try:
        # Initialize and run display
        display = SwimTimesDisplay()
        print("Display initialized successfully")
        print("Press Ctrl+C to exit")
        print("="*60)
        print("")
        
        # Run the display loop
        display.run()
        
    except FileNotFoundError as e:
        print(f"\nError: Required file not found - {e}")
        print("\nPlease ensure:")
        print("1. Data file exists (run web_entry.py to create)")
        print("2. Config file exists (copy from config.example.json)")
        sys.exit(1)
    except Exception as e:
        print(f"\nError starting display: {e}")
        print("\nTroubleshooting:")
        print("1. Ensure LED matrix is properly connected")
        print("2. Check that rpi-rgb-led-matrix library is installed")
        print("3. Verify you're running with sudo")
        print("4. Check hardware_mapping in config.json")
        sys.exit(1)

if __name__ == "__main__":
    main()