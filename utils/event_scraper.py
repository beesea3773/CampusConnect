
import requests
from bs4 import BeautifulSoup
import sqlite3
from datetime import datetime


class CampusEventScraper:
    # Howard Payne University event calendar
    URL = (
        "https://events.dudesolutions.com/hputx/location/"
        "36b724dd-0052-4fa5-a711-83bb3808c1a9/"
    )

    def __init__(self, db_path="db/campusconnect.db"):
        self.db_path = db_path

    def scrape_events(self):
        # Download the campus events webpage
        response = requests.get(
            self.URL,
            headers={"User-Agent": "Mozilla/5.0"},
            timeout=20
        )
        response.raise_for_status()

        # Read the HTML
        soup = BeautifulSoup(response.text, "html.parser")
        events = []

        # Look for event titles on the calendar
        for heading in soup.find_all("h3"):
            link = heading.find("a")
            date_heading = heading.find_previous("h4")

            if link is None or date_heading is None:
                continue

            title = link.get_text(" ", strip=True)
            date_text = date_heading.get_text(" ", strip=True)

            try:
                event_date = datetime.strptime(
                    date_text, "%A, %B %d, %Y"
                ).strftime("%Y-%m-%d")
            except ValueError:
                continue

            if not title:
                continue

            # Get the description when available
            description = ""
            paragraph = heading.find_next("p")

            if paragraph is not None:
                description = paragraph.get_text(" ", strip=True)

            if not description:
                description = "Howard Payne University campus event"

            events.append({
                "title": title,
                "date": event_date,
                "location": "Howard Payne University",
                "description": description
            })

        return events

    def save_events(self, events):
        # Connect to the SQLite database
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        saved = 0

        for event in events:
            # Avoid saving the same event twice
            cursor.execute(
                """
                SELECT id FROM external_events
                WHERE title = ? AND date = ?
                """,
                (event["title"], event["date"])
            )

            if cursor.fetchone() is None:
                cursor.execute(
                    """
                    INSERT INTO external_events
                    (title, date, location, description)
                    VALUES (?, ?, ?, ?)
                    """,
                    (
                        event["title"],
                        event["date"],
                        event["location"],
                        event["description"]
                    )
                )
                saved += 1

        conn.commit()
        conn.close()
        return saved


if __name__ == "__main__":
    scraper = CampusEventScraper()

    try:
        events = scraper.scrape_events()
        print("Events found:", len(events))

        for event in events:
            print(event["date"], "-", event["title"])

        saved = scraper.save_events(events)
        print("New events saved:", saved)

    except (requests.RequestException, sqlite3.Error) as error:
        print("Error:", error)
