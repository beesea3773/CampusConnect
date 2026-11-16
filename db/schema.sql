-- SQLite schema
DROP TABLE IF EXISTS users;
CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    preferences TEXT
);

DROP TABLE IF EXISTS events;
CREATE TABLE events (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL,
    location TEXT,
    date TEXT
);

-- Remove the old table if it already exists
DROP TABLE IF EXISTS external_events;

-- Store events collected from a college website
CREATE TABLE external_events (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL,
    date TEXT,
    location TEXT,
    description TEXT
);

-- Create a table for weather forecast data
DROP TABLE IF EXISTS api_data;

CREATE TABLE api_data (
    id INTEGER PRIMARY KEY,
    forecast_date TEXT NOT NULL,
    temperature_max REAL,
    temperature_min REAL,
    precipitation_probability INTEGER
);

