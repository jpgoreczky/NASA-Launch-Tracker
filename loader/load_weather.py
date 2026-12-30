import os
from datetime import datetime, timedelta, timezone

import oracledb
import requests
from dotenv import load_dotenv

load_dotenv()

WEATHER_URL = "https://api.weather.gov/points/"
HEADERS = {
    "User-Agent": "launch-tracker (https://github.com/jpgoreczky/NASA-Launch-Tracker)"
}
DSN = "localhost:1521/FREEPDB1"

SELECT_LAUNCHES = """
    SELECT launch_id, net, latitude, longitude
    FROM launches
    WHERE net BETWEEN SYSTIMESTAMP
        AND SYSTIMESTAMP + INTERVAL '7' DAY
"""

INSERT_WEATHER = """
    INSERT INTO weather_forecasts (
        launch_id, fetched_at, precip_pct, wind_mph, summary
    )
    VALUES (
        :launch_id,
        SYSTIMESTAMP,
        :precip_pct,
        :wind_mph,
        :summary
    )
"""


def get_weather(latitude, longitude):
    url = f"{WEATHER_URL}{latitude},{longitude}"
    response = requests.get(url, headers=HEADERS, timeout=30)

    if response.status_code != 200:
        print(f"failed to retrieve forecast URL {response.status_code}")
        return None

    return response.json()


def get_hourly_forecast(url):
    response = requests.get(url, headers=HEADERS, timeout=30)

    if response.status_code != 200:
        print(f"failed to retrieve forecast {response.status_code}")
        return None

    return response.json()


def main():
    connection = oracledb.connect(
        user=os.getenv("ORACLE_USER"),
        password=os.getenv("APP_USER_PASSWORD"),
        dsn=DSN,
    )
    cursor = connection.cursor()
    cursor.execute(SELECT_LAUNCHES)

    for launch_id, net, latitude, longitude in cursor.fetchall():
        # Oracle returns the time without its time zone, which is UTC
        launch_time = net.replace(tzinfo=timezone.utc)

        weather = get_weather(latitude, longitude)
        if weather is None:
            continue

        forecast = get_hourly_forecast(weather["properties"]["forecastHourly"])
        if forecast is None:
            continue

        # Find the forecast hour closest to the launch
        lowest_gap = None
        closest_hour = None
        for hour in forecast["properties"]["periods"]:
            date = datetime.fromisoformat(hour["startTime"])
            gap = abs(launch_time - date)
            if lowest_gap is None or gap < lowest_gap:
                lowest_gap = gap
                closest_hour = hour

        # A bigger gap means the forecast doesn't reach the launch yet
        if lowest_gap > timedelta(hours=1):
            print(f"too early to score {launch_id}")
            continue

        values = {
            "launch_id": launch_id,
            "precip_pct": closest_hour["probabilityOfPrecipitation"]["value"],
            "wind_mph": int(closest_hour["windSpeed"].split()[0]),
            "summary": closest_hour["shortForecast"],
        }
        cursor.execute(INSERT_WEATHER, values)
        print(f"saved forecast for {launch_id}")

    connection.commit()
    connection.close()


if __name__ == "__main__":
    main()