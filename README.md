# Job Application Assistant (Flask + Selenium)

Minimal Flask UI that launches Selenium (undetected-chromedriver) to scrape job listings from popular boards (LinkedIn, Indeed, Google Jobs) with keyword and location filters.

## Setup

1) Install Python 3.10+  
2) Install Google Chrome (required)  
3) Create venv and install deps:
```bash
python -m venv .venv
.venv\Scripts\activate  # Windows
pip install -r requirements.txt
```
4) Run the app:
```bash
python app.py
```
Then open http://localhost:5000

## Notes
- Uses undetected-chromedriver to lower the chance of bot/CAPTCHA pages. If you still hit robot checks, switch off headless (already default), slow down actions, or log in to the sites in the opened browser window.
- Limit results per site to keep runs short; large pulls may take longer and increase bot checks.
- Scrapers target public search pages and may need selector tweaks if sites change layout. Update `job_scraper.py` as needed.
