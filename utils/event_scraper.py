
import requests
from bs4 import BeautifulSoup
import sqlite3
import re
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import WebDriverException


class CampusEventScraper:
    # Howard Payne University event calendar
    URL = "https://events.dudesolutions.com/hputx/"

    def __init__(self, db_path="db/campusconnect.db"):
        self.db_path = db_path

    def scrape_events(self):
        # Configure Chrome to run in the background
        options = Options()
        options.add_argument("--headless=new")
        options.add_argument("--disable-gpu")
        options.add_argument("--window-size=1920,1080")

        driver = webdriver.Chrome(options=options)
        events = []

        try:
            # Load the university calendar
            driver.get(self.URL)

            # Wait for JavaScript to load the events
            WebDriverWait(driver, 20).until(
                lambda d: d.find_elements(
                    By.CSS_SELECTOR, "a[href*='/event/']"
                )
            )

            soup = BeautifulSoup(
                driver.page_source, "html.parser"
            )

            event_links = {}

            # Collect event titles and links
            for link in soup.select("a[href*='/event/']"):
                title = link.get_text(" ", strip=True)
                url = link.get("href")

                if title and url:
                    from urllib.parse import urljoin
                    url = urljoin(self.URL, url)
                    event_links[url] = title

            # Limit the number of events per refresh
            for url, title in list(event_links.items())[:10]:
                try:
                    driver.get(url)

                    date_pattern = (
                        r"(?:Monday|Tuesday|Wednesday|Thursday|"
                        r"Friday|Saturday|Sunday),\s+"
                        r"[A-Za-z]+\s+\d{1,2},\s+\d{4}"
                    )

                    # Wait for the event details to load
                    WebDriverWait(driver, 15).until(
                        lambda d: re.search(
                            date_pattern,
                            d.find_element(By.TAG_NAME, "body").text
                        )
                    )

                    page = BeautifulSoup(
                        driver.page_source, "html.parser"
                    )

                    # Remove unnecessary page elements
                    for element in page.select(
                        "script, style, nav, select"
                    ):
                        element.decompose()

                    parts = [
                        text.strip()
                        for text in page.stripped_strings
                        if text.strip()
                    ]

                    # Default values when details are unavailable
                    event_date = None
                    location = "Location not listed"
                    description = "Description not listed"
                    date_index = None

                    # Find the event date
                    for index, text in enumerate(parts):
                        match = re.search(date_pattern, text)

                        if match:
                            event_date = datetime.strptime(
                                match.group(),
                                "%A, %B %d, %Y"
                            ).strftime("%Y-%m-%d")

                            date_index = index
                            break

                    if event_date is None:
                        continue

                    # Examine information following the date
                    details = parts[date_index + 1:]

                    # Stop before sharing and footer information
                    for index, text in enumerate(details):
                        if text in (
                            "Add to Favorites",
                            "Share This Event",
                            "All Rights Reserved"
                        ):
                            details = details[:index]
                            break

                    # Extract the campus location
                    for text in details:
                        if text.startswith("Main Campus"):
                            location = text
                            break

                    # Extract a meaningful event description
                    for text in reversed(details):
                        if (
                            len(text) > 45
                            and len(text.split()) >= 8
                            and not text.startswith("Main Campus")
                            and not text.startswith("Please enable")
                            and "@" not in text
                        ):
                            description = text
                            break

                    events.append({
                        "title": title,
                        "date": event_date,
                        "location": location,
                        "description": description
                    })

                except (WebDriverException, ValueError) as error:
                    print("Unable to read event:", title, error)
                    continue

        except WebDriverException as error:
            print("Event scraper error:", error)

        finally:
            driver.quit()

        return events

    def save_events(self, events):
        # Connect to the SQLite database
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        saved = 0

        try:
            for event in events:
                # Prevent duplicate events
                cursor.execute(
                    """
                    SELECT id FROM external_events
                    WHERE title = ? AND date = ?
                    """,
                    (event["title"], event["date"])
                )

                existing = cursor.fetchone()

                if existing is None:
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

                else:
                    # Improve information for existing events
                    cursor.execute(
                        """
                        UPDATE external_events
                        SET location = CASE
                            WHEN ? != 'Location not listed'
                            THEN ? ELSE location END,
                            description = CASE
                            WHEN ? != 'Description not listed'
                            THEN ? ELSE description END
                        WHERE id = ?
                        """,
                        (
                            event["location"],
                            event["location"],
                            event["description"],
                            event["description"],
                            existing[0]
                        )
                    )

            conn.commit()

        finally:
            conn.close()

        return saved


if __name__ == "__main__":
    scraper = CampusEventScraper()

    try:
        events = scraper.scrape_events()
        print("Events found:", len(events))

        for event in events:
            print("------------------------------")
            print("Title:", event["title"])
            print("Date:", event["date"])
            print("Location:", event["location"])
            print("Description:", event["description"])

        saved = scraper.save_events(events)
        print("New events saved:", saved)

    except (
        requests.RequestException,
        sqlite3.Error,
        WebDriverException
    ) as error:
        print("Error:", error)
