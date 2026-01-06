import os
import threading
from flask import Flask, render_template, request, jsonify

from job_scraper import scrape_jobs

app = Flask(__name__)

scrape_results = {
    "status": "idle",
    "data": [],
    "error": None,
}


def run_scrape_async(keyword: str, location: str, limit_per_site: int = 10):
    """Run scraping in a background thread to keep UI responsive."""
    global scrape_results
    scrape_results = {"status": "running", "data": [], "error": None}
    try:
        data = scrape_jobs(keyword=keyword, location=location, limit_per_site=limit_per_site)
        scrape_results = {"status": "done", "data": data, "error": None}
    except Exception as exc:  # broad catch to surface errors in UI
        scrape_results = {"status": "error", "data": [], "error": str(exc)}


@app.route("/", methods=["GET"])
def index():
    return render_template("index.html", results=scrape_results)


@app.route("/scrape", methods=["POST"])
def scrape():
    keyword = request.form.get("keyword", "").strip()
    location = request.form.get("location", "").strip()
    limit = int(request.form.get("limit", 10))
    thread = threading.Thread(target=run_scrape_async, kwargs={"keyword": keyword, "location": location, "limit_per_site": limit})
    thread.daemon = True
    thread.start()
    return jsonify({"status": "started"})


@app.route("/results", methods=["GET"])
def results():
    """Endpoint polled by the UI to update progress."""
    return jsonify(scrape_results)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)
