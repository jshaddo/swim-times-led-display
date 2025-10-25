# Swim Times LED Display - Setup Guide

## Hardware Setup

1. **Connect the LED Matrix to Raspberry Pi 4**
   - Follow the wiring guide for your specific matrix board
   - Most 32x128 matrices use the HUB75 interface

## Software Installation

### 1. Install LED Matrix Library
```bash
curl https://raw.githubusercontent.com/hzeller/rpi-rgb-led-matrix/master/utils/led-matrix-install.sh | bash
```

### 2. Install Python Dependencies
```bash
sudo apt-get update
sudo apt-get install python3-pip
pip3 install requests beautifulsoup4
```

### 3. Create Project Directory
```bash
mkdir -p /home/pi/swim_display
cd /home/pi/swim_display
```

### 4. Save the Scripts
Save the following files:
- `swim_scraper.py` - The scraper script
- `swim_display.py` - The LED display script

Make them executable:
```bash
chmod +x swim_scraper.py
chmod +x swim_display.py
```

## Getting Real Data

**Important:** The scraper currently uses sample data because USA Swimming's website requires special handling. Here are your options:

### Option A: Manual Entry (Easiest)
1. Visit https://www.usaswimming.org/times/popular-resources/times-search
2. Search for Cooper Shaddock in Arkansas LSC
3. Manually create a `swim_times.json` file with his times:

```json
{
  "swimmer_name": "Cooper Shaddock",
  "age": 13,
  "lsc": "Arkansas LSC",
  "last_updated": "2024-10-25T12:00:00",
  "times": [
    {
      "event": "50 Free",
      "time": 26.54,
      "date": "2024-10-15",
      "next_standard": {
        "level": "BB",
        "time": 25.99,
        "improvement_needed": 0.55
      }
    }
  ]
}
```

### Option B: Automated Scraping (Advanced)
You'll need to:
1. Use Selenium for JavaScript-heavy pages:
```bash
pip3 install selenium webdriver-manager
```
2. Modify the scraper to handle USA Swimming's authentication
3. Consider using their API if they offer one

### Option C: Contact USA Swimming
They may provide data access for personal use or have an API available.

## Setting Up Daily Scraping

### 1. Test the Scraper
```bash
python3 swim_scraper.py
```

### 2. Set Up Cron Job for Daily Updates
```bash
crontab -e
```

Add this line to run daily at 2 AM:
```
0 2 * * * /usr/bin/python3 /home/pi/swim_display/swim_scraper.py >> /home/pi/swim_display/scraper.log 2>&1
```

## Running the LED Display

### Manual Start
```bash
sudo python3 swim_display.py
```

### Auto-Start on Boot
Create a systemd service:

```bash
sudo nano /etc/systemd/system/swim-display.service
```

Add:
```ini
[Unit]
Description=Swim Times LED Display
After=network.target

[Service]
ExecStart=/usr/bin/python3 /home/pi/swim_display/swim_display.py
WorkingDirectory=/home/pi/swim_display
User=root
Restart=always

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl enable swim-display
sudo systemctl start swim-display
```

## Customization

### Adjust Display Times
In `swim_display.py`, change the sleep duration:
```python
time.sleep(5)  # Shows each event for 5 seconds
```

### Change Colors
Modify the color definitions:
```python
self.green = graphics.Color(0, 255, 0)  # RGB values
```

### Filter Events
Edit the scraper to only include specific events Cooper swims.

## Troubleshooting

### Display is flickering
- Adjust `gpio_slowdown` value (try 2, 3, or 4)
- Ensure stable 5V power supply

### Data not updating
- Check scraper logs: `cat /home/pi/swim_display/scraper.log`
- Verify cron is running: `sudo systemctl status cron`

### Matrix not displaying
- Check wiring connections
- Verify you're running with sudo
- Test with example programs from rpi-rgb-led-matrix

## Next Steps

1. Get Cooper's actual times from USA Swimming
2. Update the JSON file with real data
3. Set up the daily scraper (manual or automated)
4. Customize the display to your preferences
5. Consider adding:
   - WiFi connectivity for remote updates
   - Web interface for manual time entry
   - Graphs showing progress over time
   - Congratulations animations when standards are achieved

## Support

- LED Matrix Library: https://github.com/hzeller/rpi-rgb-led-matrix
- USA Swimming: https://www.usaswimming.org/
- Arkansas LSC: Check their website for local resources
