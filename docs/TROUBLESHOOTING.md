\# Troubleshooting Guide



\## Display Issues



\### Display is flickering

\*\*Cause\*\*: GPIO timing issues with Pi 4



\*\*Solutions\*\*:

1\. Increase `gpio\_slowdown` in config.json (try 4, then 5)

2\. Disable onboard audio: Add `dtparam=audio=off` to `/boot/config.txt`

3\. Isolate cores: Add `isolcpus=3` to `/boot/cmdline.txt`



\### No display at all

\*\*Checklist\*\*:

\- \[ ] Is the matrix powered on?

\- \[ ] Are GPIO pins connected correctly?

\- \[ ] Is the program running as root? (`sudo`)

\- \[ ] Check cable connections

\- \[ ] Test with demo program from rpi-rgb-led-matrix



\### Wrong colors

\- Verify R1, G1, B1, R2, G2, B2 pin connections

\- Check for loose wires

\- Test individual color channels



\### Display is dim

\- Verify power supply provides adequate current

\- Check voltage at matrix power input (should be ~5V)

\- Increase brightness in code (if available)



\## Software Issues



\### "Permission denied" errors

```bash

\# Always run display with sudo

sudo python3 src/swim\_display.py

```



\### Module not found errors

```bash

\# Reinstall requirements

pip3 install -r requirements.txt



\# For LED matrix library

cd /tmp/rpi-rgb-led-matrix/bindings/python

sudo python3 setup.py install

```



\### Data file not found

```bash

\# Verify data file exists

ls -l data/swim\_times.json



\# Create from example

cp examples/sample\_times.json data/swim\_times.json

```



\### Service won't start

```bash

\# Check status

sudo systemctl status swim-display



\# View logs

journalctl -u swim-display -f



\# Verify paths in service file

cat /etc/systemd/system/swim-display.service

```



\## Scraper Issues



\### Cannot access USA Swimming

\- USA Swimming may have changed their website structure

\- Use manual entry method instead

\- Consider web\_entry.py for easy data input



\### Cron job not running

```bash

\# Check cron service

sudo systemctl status cron



\# View cron logs

grep CRON /var/log/syslog



\# Verify cron job exists

crontab -l

```



\## Performance Issues



\### Slow startup

\- Normal for LED matrix initialization

\- Wait 5-10 seconds after starting



\### High CPU usage

\- Expected during display operation

\- Reduce by increasing `event\_display\_seconds`

\- Consider lower resolution fonts



\## Network Issues



\### Web interface not accessible

```bash

\# Check if Flask is running

ps aux | grep web\_entry



\# Verify port 5000 is open

sudo netstat -tulpn | grep 5000



\# Access from Pi itself

curl http://localhost:5000

```



\## Getting Help



1\. \*\*Check logs\*\*:

```bash

&nbsp;  # Display logs

&nbsp;  tail -f logs/display.log

&nbsp;  

&nbsp;  # Scraper logs

&nbsp;  tail -f logs/scraper.log

```



2\. \*\*Test components individually\*\*:

&nbsp;  - Test LED matrix with demo programs

&nbsp;  - Test data loading separately

&nbsp;  - Verify JSON file format



3\. \*\*Report issues\*\*:

&nbsp;  - Include error messages

&nbsp;  - Describe hardware setup

&nbsp;  - Share relevant config files

&nbsp;  - Note Raspberry Pi model and OS version

