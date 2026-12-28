from datetime import datetime, timedelta

import requests

BASE_URL = "https://api.weather.gov/points/"
HEADERS = {
    "User-Agent": "launch-tracker (https://github.com/jpgoreczky/NASA-Launch-Tracker)"
}


def get_weather(latitude, longitude):
    url = f"{BASE_URL}{latitude},{longitude}"
    response = requests.get(url, headers=HEADERS)

    if response.status_code == 200:
        return response.json()

    print(f"failed to retrieve data {response.status_code}")
    return None


def get_hourly_forecast(url):
    response = requests.get(url, headers=HEADERS)

    if response.status_code == 200:
        return response.json()

    print(f"failed to retrieve data {response.status_code}")
    return None


def main():
    latitude = 28.492689
    longitude = -80.576630
    # Made-up launch time for testing
    launch_time = datetime.fromisoformat("2027-01-27T14:20:00-05:00")

    weather = get_weather(latitude, longitude)
    if weather is None:
        print("failed to get forecast URL")
        return

    forecast_url = weather["properties"]["forecastHourly"]
    forecast = get_hourly_forecast(forecast_url)
    if forecast is None:
        print("failed to get forecast")
        return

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
        print("too early to score")
        return

    start_time = closest_hour["startTime"]
    precip_pct = closest_hour["probabilityOfPrecipitation"]["value"]
    wind_mph = int(closest_hour["windSpeed"].split()[0])
    summary = closest_hour["shortForecast"]
    print(
        f"Start Time: {start_time}, Precip Chance: {precip_pct}%, "
        f"Wind Speed: {wind_mph}, Forecast: {summary}"
    )


if __name__ == "__main__":
    main()