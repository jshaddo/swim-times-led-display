\# 🏊‍♂️ Swim Times LED Display



A Raspberry Pi LED matrix display that shows competitive swimmer's best times and next motivational time standards from USA Swimming.



!\[License](https://img.shields.io/badge/license-MIT-blue.svg)

!\[Python](https://img.shields.io/badge/python-3.7+-blue.svg)

!\[Platform](https://img.shields.io/badge/platform-Raspberry%20Pi-red.svg)



\## Features



\- \*\*Real-time Display\*\*: Shows swimmer's best times on a 32x128 RGB LED matrix

\- \*\*Motivational Standards\*\*: Displays next USA Swimming time standard to achieve (BB, A, AA, AAA, AAAA)

\- \*\*Progress Tracking\*\*: Shows how much time needs to be dropped for next standard

\- \*\*Daily Updates\*\*: Automated scraping (or manual entry) of swim times

\- \*\*Auto-start\*\*: Runs automatically on boot

\- \*\*Customizable\*\*: Easy to modify colors, timing, and display format



\## Hardware Requirements



\- Raspberry Pi 4 (recommended) or Pi 3

\- 32x128 RGB LED Matrix (HUB75 interface)

\- 5V Power Supply (adequate for LED matrix)

\- Appropriate cabling and connectors



\## Quick Start

```bash

\# Clone the repository

git clone https://github.com/yourusername/swim-times-led-display.git

cd swim-times-led-display



\# Run setup script

chmod +x setup.sh

sudo ./setup.sh



\# Configure your swimmer's data

cp config/config.example.json config/config.json

nano config/config.json



\# Start the display

sudo python3 src/swim\_display.py

```



\## Documentation



\- \[Setup Guide](docs/SETUP.md) - Complete installation instructions

\- \[Hardware Guide](docs/HARDWARE.md) - Wiring and hardware setup

\- \[Troubleshooting](docs/TROUBLESHOOTING.md) - Common issues and solutions



\## Usage



\### Manual Time Entry

```bash

\# Start the web interface for manual entry

python3 src/web\_entry.py

\# Navigate to http://raspberrypi.local:5000

```



\### Automated Scraping

```bash

\# Run the scraper manually

python3 src/swim\_scraper.py



\# Scraper runs automatically daily at 2 AM via cron

```



\### Display Control

```bash

\# Start display

sudo systemctl start swim-display



\# Stop display

sudo systemctl stop swim-display



\# Enable auto-start on boot

sudo systemctl enable swim-display

```



\## Configuration



Edit `config/config.json`:

```json

{

&nbsp; "swimmer": {

&nbsp;   "first\_name": "Cooper",

&nbsp;   "last\_name": "Shaddock",

&nbsp;   "age": 13,

&nbsp;   "lsc": "AR"

&nbsp; },

&nbsp; "display": {

&nbsp;   "rows": 32,

&nbsp;   "cols": 128,

&nbsp;   "gpio\_slowdown": 4,

&nbsp;   "event\_display\_seconds": 5

&nbsp; },

&nbsp; "data\_file": "data/swim\_times.json"

}

```



\## Contributing



Contributions are welcome! Please feel free to submit a Pull Request.



\## License



This project is licensed under the MIT License - see the \[LICENSE](LICENSE) file for details.



\## Acknowledgments



\- \[rpi-rgb-led-matrix](https://github.com/hzeller/rpi-rgb-led-matrix) by Henner Zeller

\- USA Swimming for time standards

\- Built for competitive swimmers and their families



\## Support



If you find this project helpful, please give it a ⭐️!



For issues and questions, please use the \[GitHub Issues](https://github.com/yourusername/swim-times-led-display/issues) page.

