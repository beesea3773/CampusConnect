import sqlite3
import os

DB_PATH = "db/campusconnect.db"

# Remove existing DB for a clean seed (optional in dev environment)
if os.path.exists(DB_PATH):
    os.remove(DB_PATH)

conn = sqlite3.connect(DB_PATH)
c = conn.cursor()

# Create tables manually or run schema.sql separately if preferred
c.execute('''CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    preferences TEXT
)''')

c.execute('''CREATE TABLE IF NOT EXISTS events (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL,
    location TEXT,
    date TEXT
)''')

# Create a table to store scraped college events
c.execute("""
CREATE TABLE IF NOT EXISTS external_events (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL,
    date TEXT,
    location TEXT,
    description TEXT
)
""")

# Create a table to store weather forecasts from Open-Meteo
c.execute("""
CREATE TABLE IF NOT EXISTS api_data (
    id INTEGER PRIMARY KEY,
    forecast_date TEXT NOT NULL,
    temperature_max REAL,
    temperature_min REAL,
    precipitation_probability INTEGER
)
""")

# Create Users Seed Data
c.execute("INSERT INTO users (name, preferences) VALUES (?, ?)", ("Alice", "Aly"))
c.execute("INSERT INTO users (name, preferences) VALUES (?, ?)", ("Bob", "art, Bobby"))
c.execute("INSERT INTO users (name, preferences) VALUES (?, ?)", ("Charlie", "Chaz"))

# Internal Events Seed Data
c.execute("INSERT INTO events (title, location, date) VALUES (?, ?, ?)", ("Music Night", "Student Center", "2025-04-05"))
c.execute("INSERT INTO events (title, location, date) VALUES (?, ?, ?)", ("Hackathon", "Library", "2025-04-01"))
c.execute("INSERT INTO events (title, location, date) VALUES (?, ?, ?)", ("Art Exhibition", "Gallery", "2025-04-10"))
c.execute("SELECT title, location, date FROM events")

# Create sample external campus events
c.executemany("""
    INSERT INTO external_events
    (title, date, location, description)
    VALUES (?, ?, ?, ?)
""", [
    ("Sample Chapel Service", "2026-12-07",
     "University Chapel",
     "Example weekly chapel service for students."),

    ("Sample Student Meeting", "2026-12-08",
     "Student Center",
     "Example student organization meeting."),

    ("Sample Study Session", "2026-12-09",
     "University Library",
     "Example group study session for students.")
])

# Create sample weather forecast data
c.executemany("""
    INSERT INTO api_data
    (forecast_date, temperature_max,
     temperature_min, precipitation_probability)
    VALUES (?, ?, ?, ?)
""", [
    ("2026-12-07", 65, 42, 10),
    ("2026-12-08", 68, 45, 5),
    ("2026-12-09", 62, 40, 20),
    ("2026-12-10", 59, 38, 30),
    ("2026-12-11", 64, 41, 10),
    ("2026-12-12", 67, 44, 5),
    ("2026-12-13", 66, 43, 15)
])

conn.commit()
conn.close()