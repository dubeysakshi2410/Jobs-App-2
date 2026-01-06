"""
Lightweight scrapers for multiple job boards using plain HTTP + BeautifulSoup.

Note: On managed platforms (Streamlit Cloud) we cannot rely on Chrome / Selenium / Playwright
because browsers or native deps may not be available. This module keeps things simple
and works with pure Python requests.
"""
from __future__ import annotations

import random
import time
from typing import List, Dict

import requests
from bs4 import BeautifulSoup


USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/117.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 13_6_1) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.1 Safari/605.1.15",
]


def _get(url: str) -> BeautifulSoup | None:
    headers = {"User-Agent": random.choice(USER_AGENTS)}
    try:
        resp = requests.get(url, headers=headers, timeout=20)
        if resp.status_code != 200:
            return None
        return BeautifulSoup(resp.text, "html.parser")
    except Exception:
        return None


def scrape_jobs(keyword: str, location: str, limit_per_site: int = 10) -> List[Dict]:
    """Coordinate scraping for each source via HTTP."""
    results: List[Dict] = []
    results.extend(scrape_indeed(keyword, location, limit_per_site))
    results.extend(scrape_linkedin(keyword, location, limit_per_site))
    results.extend(scrape_google_jobs(keyword, location, limit_per_site))
    return results


def scrape_indeed(keyword: str, location: str, limit: int) -> List[Dict]:
    soup = _get(f"https://www.indeed.com/jobs?q={keyword}&l={location}")
    jobs = []
    if not soup:
        return jobs

    cards = soup.select("div.job_seen_beacon")[:limit]
    for card in cards:
        try:
            title_el = card.select_one("h2 span")
            company_el = card.select_one("span[data-testid='company-name']")
            location_el = card.select_one("div[data-testid='text-location']")
            link_el = card.select_one("a")
            jobs.append(
                {
                    "source": "Indeed",
                    "title": title_el.get_text(strip=True) if title_el else "",
                    "company": company_el.get_text(strip=True) if company_el else "",
                    "location": location_el.get_text(strip=True) if location_el else "",
                    "link": link_el.get("href") if link_el else "",
                }
            )
        except Exception:
            continue
    return jobs


def scrape_linkedin(keyword: str, location: str, limit: int) -> List[Dict]:
    soup = _get(f"https://www.linkedin.com/jobs/search/?keywords={keyword}&location={location}")
    jobs = []
    if not soup:
        return jobs

    cards = soup.select("ul.jobs-search__results-list li")[:limit]
    for card in cards:
        try:
            title_el = card.select_one("a.base-card__full-link")
            company_el = card.select_one("h4.base-search-card__subtitle")
            location_el = card.select_one("span.job-search-card__location")
            jobs.append(
                {
                    "source": "LinkedIn",
                    "title": title_el.get_text(strip=True) if title_el else "",
                    "company": company_el.get_text(strip=True) if company_el else "",
                    "location": location_el.get_text(strip=True) if location_el else "",
                    "link": title_el.get("href") if title_el else "",
                }
            )
        except Exception:
            continue
    return jobs


def scrape_google_jobs(keyword: str, location: str, limit: int) -> List[Dict]:
    # Google search with built-in jobs widget; parsing the widget structure.
    soup = _get(f"https://www.google.com/search?q={keyword}+jobs+in+{location}")
    jobs = []
    if not soup:
        return jobs
    # Google markup changes often; this is best‑effort.
    cards = soup.select("div[jscontroller='Q7Rsec'] div[role='listitem']")[:limit]
    for card in cards:
        try:
            title_el = card.select_one("div.BjJfJf")
            company_el = card.select_one("div.vNEEBe")
            location_el = card.select_one("div.Qk80Jf")
            link_el = card.select_one("a")
            jobs.append(
                {
                    "source": "Google Jobs",
                    "title": title_el.get_text(strip=True) if title_el else "",
                    "company": company_el.get_text(strip=True) if company_el else "",
                    "location": location_el.get_text(strip=True) if location_el else "",
                    "link": link_el.get("href") if link_el else "",
                }
            )
        except Exception:
            continue
    return jobs
