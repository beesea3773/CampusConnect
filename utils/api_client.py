"""Retrieves and stores weather forecasts for CampusConnect."""

import requests
import sqlite3
from pathlib import Path


class APIClient:
    """Retrieves weather forecasts for Brownwood, Texas.

    This class connects to the Open-Meteo weather API,
    organizes the forecast data, and saves it to the
    CampusConnect SQLite database.

    Attributes:
        API_URL (str): The URL of the Open-Meteo weather API.
        db_path (Path): The location of the SQLite database.

    Methods:
        fetch_weather(): Retrieves the seven-day weather forecast.
        save_weather(forecasts): Saves forecasts to the database.
    """

    # Open-Meteo provides free weather forecasts
    API_URL = "https://api.open-meteo.com/v1/forecast"

    def __init__(self):
        """Initializes the API client.

        Finds the CampusConnect project folder and sets
        the path to the SQLite database.

        Parameters:
            None.
        """

        # Find the database inside the CampusConnect folder
        project_folder = Path(__file__).resolve().parent.parent
        self.db_path = project_folder / "db" / "campusconnect.db"
        """Path to the CampusConnect SQLite database."""

    def fetch_weather(self):
        """Retrieves a seven-day weather forecast.

        Connects to the Open-Meteo API using the coordinates
        for Brownwood, Texas. The weather information includes
        daily high temperatures, low temperatures, and
        chances of rain.

        Parameters:
            None.

        Returns:
            list: A list of dictionaries containing daily
            weather forecasts.

        Raises:
            requests.RequestException: If the API request fails.
            KeyError: If expected weather data is missing.
        """

        # Brownwood, Texas coordinates
        params = {
            "latitude": 31.7093,
            "longitude": -98.9912,
            "daily": (
                "temperature_2m_max,"
                "temperature_2m_min,"
                "precipitation_probability_max"
            ),
            "temperature_unit": "fahrenheit",
            "timezone": "America/Chicago",
            "forecast_days": 7
        }

        # Request weather information from Open-Meteo
        response = requests.get(
            self.API_URL,
            params=params,
            timeout=20
        )
        response.raise_for_status()

        # Convert the JSON response into Python data
        data = response.json()
        daily = data["daily"]

        forecasts = []

        # Organize each day's forecast
        for i in range(len(daily["time"])):
            forecast = {
                "forecast_date": daily["time"][i],
                "temperature_max": daily["temperature_2m_max"][i],
                "temperature_min": daily["temperature_2m_min"][i],
                "precipitation_probability": (
                    daily["precipitation_probability_max"][i]
                )
            }

            forecasts.append(forecast)

        return forecasts

    def save_weather(self, forecasts):
        """Saves weather forecasts to the SQLite database.

        Removes outdated weather forecasts and replaces them
        with the latest forecast information. If a database
        error occurs during the update, the changes are reversed.

        Parameters:
            forecasts (list): A list of dictionaries containing
                forecast dates, high temperatures, low
                temperatures, and chances of rain.

        Returns:
            int: The number of weather forecasts saved.

        Raises:
            sqlite3.Error: If a database operation fails.
        """

        # Connect to the SQLite database
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        try:
            # Remove outdated forecasts before saving new ones
            cursor.execute("DELETE FROM api_data")

            for forecast in forecasts:
                cursor.execute(
                    """
                    INSERT INTO api_data (
                        forecast_date,
                        temperature_max,
                        temperature_min,
                        precipitation_probability
                    )
                    VALUES (?, ?, ?, ?)
                    """,
                    (
                        forecast["forecast_date"],
                        forecast["temperature_max"],
                        forecast["temperature_min"],
                        forecast["precipitation_probability"]
                    )
                )

            conn.commit()
        except sqlite3.Error:
            conn.rollback()
            raise
        finally:
            conn.close()

        return len(forecasts)


# Test the API client
if __name__ == "__main__":
    client = APIClient()

    try:
        forecasts = client.fetch_weather()

        print("Weather forecasts found:", len(forecasts))

        for forecast in forecasts:
            print(
                forecast["forecast_date"],
                "- High:",
                forecast["temperature_max"],
                "F - Low:",
                forecast["temperature_min"],
                "F - Rain:",
                forecast["precipitation_probability"],
                "%"
            )

        saved = client.save_weather(forecasts)
        print("Weather forecasts saved:", saved)

    except (requests.RequestException, sqlite3.Error, KeyError) as error:
        print("Error:", error)