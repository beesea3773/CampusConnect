
import sqlite3
from pathlib import Path
from flask import Blueprint, render_template

api_bp = Blueprint("api", __name__)

# Find the CampusConnect database
DB_PATH = (
    Path(__file__).resolve().parent.parent
    / "db"
    / "campusconnect.db"
)


@api_bp.route("/api")
def api():
    # Connect to the database
    conn = sqlite3.connect(DB_PATH)

    try:
        cursor = conn.cursor()

        # Get the saved weather forecasts
        cursor.execute("""
            SELECT forecast_date,
                   temperature_max,
                   temperature_min,
                   precipitation_probability
            FROM api_data
            ORDER BY forecast_date
        """)

        api_data = cursor.fetchall()

    finally:
        # Close the database connection
        conn.close()

    # Send the forecasts to the webpage
    return render_template(
        "api.html",
        api_data=api_data
    )

