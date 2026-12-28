from fastapi import FastAPI
import oracledb
import os
from dotenv import load_dotenv
from datetime import timezone

load_dotenv()

DSN = "localhost:1521/FREEPDB1"

app = FastAPI()

@app.get("/")
def read_root():
    return {"Hello": "World"}

@app.get("/launches")
def read_launches():
    connection = oracledb.connect(
        user=os.getenv("ORACLE_USER"),
        password=os.getenv("APP_USER_PASSWORD"),
        dsn=DSN,
    )

    cursor = connection.cursor()

    cursor.execute("""
    SELECT l.launch_id, l.name, l.provider, l.pad, l.net, l.net_precision, l.status, launch_pkg.scrub_risk(l.launch_id), w.precip_pct, w.wind_mph, w.summary 
    FROM launches l
    LEFT JOIN weather_forecasts w
        ON w.launch_id = l.launch_id
        AND w.fetched_at = (
            SELECT MAX(fetched_at) FROM weather_forecasts WHERE launch_id = l.launch_id
        )
    WHERE net >= SYSTIMESTAMP 
    ORDER BY net
    """
    )

    launches = []
    for launch_id, name, provider, pad, net, net_precision, status, scrub_risk, precip_pct, wind_mph, summary  in cursor.fetchall():
        launches.append({"launch_id": launch_id, "name": name, "provider": provider, "pad": pad, "net": net.replace(tzinfo=timezone.utc), "net_precision": net_precision, "status": status, "scrub_risk": scrub_risk, "precip_pct": precip_pct, "wind_mph": wind_mph, "summary": summary})

    connection.close()
    return launches

