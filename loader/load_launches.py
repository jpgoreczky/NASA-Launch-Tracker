import json
import os

import oracledb
import requests
from dotenv import load_dotenv

load_dotenv()

LAUNCHES_URL = "https://ll.thespacedevs.com/2.3.0/launches/upcoming/?limit=100"
LAUNCHES_FILE = "launches.json"
DSN = "localhost:1521/FREEPDB1"

MERGE_LAUNCH = """
    MERGE INTO launches l
    USING (SELECT :launch_id as launch_id FROM dual) new
    ON (l.launch_id = new.launch_id)
    WHEN MATCHED THEN
        UPDATE SET 
            l.name = :name, 
            l.provider = :provider, 
            l.pad = :pad, 
            l.latitude = :latitude, 
            l.longitude = :longitude, 
            l.net = TO_TIMESTAMP_TZ(:net, 'YYYY-MM-DD"T"HH24:MI:SSTZH:TZM'), 
            l.net_precision = :net_precision, 
            l.status = :status
    WHEN NOT MATCHED THEN
        INSERT (
            launch_id, name, provider, pad, latitude, longitude,
            net, net_precision, status
        )
        VALUES (
            :launch_id,
            :name,
            :provider,
            :pad,
            :latitude,
            :longitude,
            TO_TIMESTAMP_TZ(:net, 'YYYY-MM-DD"T"HH24:MI:SSTZH:TZM'),
            :net_precision,
            :status
        )
""" 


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

    connection = oracledb.connect(
        user=os.getenv("ORACLE_USER"),
        password=os.getenv("APP_USER_PASSWORD"),
        dsn=DSN,
    )
    cursor = connection.cursor()

    for launch in data["results"]:
        location = launch["pad"]["location"]["name"]

        if "Cape Canaveral" in location or "Kennedy" in location:
            values = {
                "launch_id": launch["id"],
                "name": launch["name"],
                "provider": launch["launch_service_provider"]["name"],
                "pad": launch["pad"]["name"],
                "latitude": launch["pad"]["latitude"],
                "longitude": launch["pad"]["longitude"],
                # Oracle needs the time zone as +00:00 instead of Z
                "net": launch["net"].replace("Z", "+00:00"),
                "net_precision": launch["net_precision"]["name"],
                "status": launch["status"]["name"],
            }
            cursor.execute(MERGE_LAUNCH, values)
            print(f"saved {values['name']}")
            # break  # Only save one launch while testing

    connection.commit()
    connection.close()


if __name__ == "__main__":
    main()