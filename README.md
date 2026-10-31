# Google Meet Automation

A Playwright bot that joins a Google Meet link for you and sets your mic and camera to the state you want before you arrive.

## What it does
- Opens a Meet link in a real browser
- Reads each control's current state and toggles mic or camera only when it needs to, so it never flips a setting that is already correct

## Run
```bash
pip install -r requirements.txt
playwright install chromium
python gmeet_bot.py   # paste the Meet link when prompted
```
