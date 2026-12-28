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
    SELECT launch_id, name, provider, pad, net, net_precision, status, launch_pkg.scrub_risk(launch_id) FROM launches WHERE net >= SYSTIMESTAMP ORDER BY net
    """
    )

    launches = []
    for launch_id, name, provider, pad, net, net_precision, status, scrub_risk  in cursor.fetchall():
        launches.append({"launch_id": launch_id, "name": name, "provider": provider, "pad": pad, "net": net.replace(tzinfo=timezone.utc), "net_precision": net_precision, "status": status, "scrub_risk": scrub_risk})

    connection.close()
    return launches

