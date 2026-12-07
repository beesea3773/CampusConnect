import os
import requests
import sqlite3
from flask import Blueprint, render_template
from utils.event_scraper import CampusEventScraper

event_bp = Blueprint("event", __name__)

DB_PATH = os.path.join(
    os.path.dirname(__file__),
    "..",
    "db",
    "campusconnect.db"
)

DB_PATH = os.path.abspath(DB_PATH)


@event_bp.route("/events")
def events():

    # Create and execute the campus event scraper
    scraper = CampusEventScraper(DB_PATH)

    try:
        scraped_events = scraper.scrape_events()
        saved = scraper.save_events(scraped_events)

        print("Events found:", len(scraped_events))
        print("New events saved:", saved)

    except (requests.RequestException, sqlite3.Error) as error:
        print("Event scraper error:", error)

    # Connect to the database
    conn = sqlite3.connect(DB_PATH)

    try:
        cursor = conn.cursor()

        # Retrieve internal campus events
        cursor.execute(
            "SELECT title, location, date FROM events"
        )
        internal_events = cursor.fetchall()

        # Retrieve external campus events
        cursor.execute("""
            SELECT title, location, date, description
            FROM external_events
            ORDER BY date
        """)

        external_events = cursor.fetchall()

    finally:
        conn.close()

    # Display both types of events on the webpage
    return render_template(
        "events.html",
        internal_events=internal_events,
        external_events=external_events
    )