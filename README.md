# Golf Tee Sheet Automator 🏌️‍♂️

An automated booking script for the **Teesheet.co.za** platform. This tool is designed to help golfers secure specific tee times by automating the login, search, and booking process at a scheduled time.

## 🌟 Overview

Booking popular tee times can be a matter of seconds. This script stays idle until your club's booking window opens, then instantly executes the following:
1. **Automated Login**: Signs into your member account.
2. **Criteria Search**: Filters the tee sheet for your specific date and minimum time.
3. **Availability Check**: Ensures enough slots are open for your entire group before booking.
4. **Preference Selection**: Automatically selects 9/18 holes and golf cart requirements.
5. **Buddy Booking**: Automatically adds your playing partners to the flight once your spot is secured.

---

## 🛠️ Installation & Setup

### 1. Prerequisites
* **Python 3.x**: [Download here](https://www.python.org/downloads/)
* **Google Chrome**: Ensure your browser is up to date.
* **ChromeDriver**: Must match your Chrome version. Place `chromedriver.exe` in the project folder.

### 2. Install Dependencies
Run the following command in your terminal:
```bash
pip install selenium schedule

