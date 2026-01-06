import os
import threading
from typing import List, Dict

import streamlit as st

from job_scraper import scrape_jobs


def format_results(rows: List[Dict]) -> List[Dict]:
    """Prepare rows for display with clickable links."""
    formatted = []
    for r in rows:
        formatted.append(
            {
                "Source": r.get("source", ""),
                "Title": r.get("title", ""),
                "Company": r.get("company", ""),
                "Location": r.get("location", ""),
                "Apply": f"[Open]({r.get('link', '')})" if r.get("link") else "",
            }
        )
    return formatted


def main():
    st.set_page_config(page_title="Job Application Assistant", page_icon="🧭", layout="wide")
    st.title("Job Application Assistant (Streamlit)")
    st.write(
        "Scrape openings from LinkedIn, Indeed, and Google Jobs using Selenium. "
        "Provide a role/keyword and location, then start the run."
    )

    with st.form("scrape-form"):
        keyword = st.text_input("Keyword / Role", value="Python Developer")
        location = st.text_input("Location", value="Mumbai")
        limit = st.slider("Results per site", min_value=5, max_value=20, value=10, step=5)
        headless = st.checkbox("Headless Chrome (for hosted environments)", value=True)
        submitted = st.form_submit_button("Scrape Jobs")

    results_container = st.empty()
    status_container = st.empty()

    if submitted:
        # Optionally force headless for hosted/CI environments
        if headless:
            os.environ["HEADLESS"] = "1"
        else:
            os.environ["HEADLESS"] = "0"

        status_container.info("Starting browser and scraping... this can take ~30-90 seconds.")
        data: List[Dict] = []
        error_msg = None

        def run():
            nonlocal data, error_msg
            try:
                data = scrape_jobs(keyword=keyword, location=location, limit_per_site=limit)
            except Exception as exc:
                error_msg = str(exc)

        thread = threading.Thread(target=run)
        thread.start()
        with st.spinner("Scraping in progress..."):
            thread.join()

        if error_msg:
            status_container.error(f"Scrape failed: {error_msg}")
            return

        if not data:
            status_container.warning("No results returned. Try different keywords/locations or disable headless.")
            return

        status_container.success(f"Done. {len(data)} roles found.")
        formatted = format_results(data)
        st.dataframe(formatted, use_container_width=True)


if __name__ == "__main__":
    main()
