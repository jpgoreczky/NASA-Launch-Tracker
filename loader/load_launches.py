import json
import os

import requests

LAUNCHES_URL = "https://ll.thespacedevs.com/2.3.0/launches/upcoming/?limit=100"
LAUNCHES_FILE = "launches.json"


def download_launches():
    response = requests.get(LAUNCHES_URL)

    if response.status_code != 200:
        print(f"failed to retrieve launches {response.status_code}")
        return

    with open(LAUNCHES_FILE, "w") as file:
        json.dump(response.json(), file, indent=2)


def main():
    # Use the saved file while testing, since the API allows 15 requests an hour
    if not os.path.exists(LAUNCHES_FILE):
        download_launches()

    if not os.path.exists(LAUNCHES_FILE):
        return

    with open(LAUNCHES_FILE, "r") as file:
        data = json.load(file)

    for launch in data["results"]:
        location = launch["pad"]["location"]["name"]

        if "Cape Canaveral" in location or "Kennedy" in location:
            launch_id = launch["id"]
            name = launch["name"]
            provider = launch["launch_service_provider"]["name"]
            pad = launch["pad"]["name"]
            latitude = launch["pad"]["latitude"]
            longitude = launch["pad"]["longitude"]
            net = launch["net"]
            net_precision = launch["net_precision"]["name"]
            status = launch["status"]["name"]

            print(
                launch_id, name, provider, pad, latitude, longitude,
                net, net_precision, status
            )


if __name__ == "__main__":
    main()