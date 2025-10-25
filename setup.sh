#!/bin/bash

echo "=================================="
echo "Swim Times LED Display - Setup"
echo "=================================="

# Check if running as root
if [ "$EUID" -ne 0 ]; then 
    echo "Please run as root (use sudo)"
    exit 1
fi

echo "Installing system dependencies..."
apt-get update
apt-get install -y python3-pip python3-dev git

echo "Installing LED matrix library..."
if [ ! -d "/tmp/rpi-rgb-led-matrix" ]; then
    cd /tmp
    git clone https://github.com/hzeller/rpi-rgb-led-matrix.git
    cd rpi-rgb-led-matrix
    make
    cd bindings/python
    make build-python
    make install-python
fi

echo "Installing Python requirements..."
cd "$(dirname "$0")"
pip3 install -r requirements.txt

echo "Creating directories..."
mkdir -p data
mkdir -p logs

echo "Setting up configuration..."
if [ ! -f "config/config.json" ]; then
    cp config/config.example.json config/config.json
    echo "Created config/config.json - please edit with your swimmer's information"
fi

echo "Installing systemd service..."
cp config/swim-display.service /etc/systemd/system/
sed -i "s|/path/to|$(pwd)|g" /etc/systemd/system/swim-display.service
systemctl daemon-reload

echo "Setting up cron job for daily scraping..."
CRON_CMD="0 2 * * * /usr/bin/python3 $(pwd)/src/swim_scraper.py >> $(pwd)/logs/scraper.log 2>&1"
(crontab -l 2>/dev/null | grep -v "swim_scraper.py"; echo "$CRON_CMD") | crontab -

echo ""
echo "=================================="
echo "Setup Complete!"
echo "=================================="
echo ""
echo "Next steps:"
echo "1. Edit config/config.json with your swimmer's information"
echo "2. Add swim times to data/swim_times.json (or use the web interface)"
echo "3. Test the display: sudo python3 src/swim_display.py"
echo "4. Enable auto-start: sudo systemctl enable swim-display"
echo "5. Start the service: sudo systemctl start swim-display"
echo ""
echo "For web-based time entry, run: python3 src/web_entry.py"
echo ""