from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
import oracledb
import os
from dotenv import load_dotenv
from datetime import timezone

load_dotenv()

DSN = "localhost:1521/FREEPDB1"

app = FastAPI()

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
    for launch_id, name, provider, pad, net, net_precision, status, scrub_risk, precip_pct, wind_mph, summary in cursor.fetchall():
        launches.append({"launch_id": launch_id, "name": name, "provider": provider, "pad": pad, "net": net.replace(tzinfo=timezone.utc), "net_precision": net_precision, "status": status, "scrub_risk": scrub_risk, "precip_pct": precip_pct, "wind_mph": wind_mph, "summary": summary})

    connection.close()
    return launches

@app.get("/launches/{launch_id}/changes")
def read_schedule_changes(launch_id: str):
    connection = oracledb.connect(
            user=os.getenv("ORACLE_USER"),
            password=os.getenv("APP_USER_PASSWORD"),
            dsn=DSN,
        )
    
    cursor = connection.cursor()

    cursor.execute(
        "SELECT 1 FROM launches WHERE launch_id = :launch_id",
        {"launch_id": launch_id}
    )

    if cursor.fetchone() is None:
        connection.close()
        raise HTTPException(status_code=404, detail="Launch not found")
    

    cursor.execute(
        "SELECT old_net, new_net, old_precision, changed_at " \
        "FROM schedule_changes " \
        "WHERE launch_id = :launch_id " \
        "ORDER BY changed_at",
        {"launch_id": launch_id},
    )


    schedule_changes = []
    for old_net, new_net, old_precision, changed_at in cursor.fetchall():
        schedule_changes.append({"old_net": old_net.replace(tzinfo=timezone.utc), "new_net": new_net.replace(tzinfo=timezone.utc), "old_precision": old_precision, "changed_at": changed_at.replace(tzinfo=timezone.utc)})
    connection.close()
    return schedule_changes 


@app.get("/delays")
def read_delays():
    connection = oracledb.connect(
            user=os.getenv("ORACLE_USER"),
            password=os.getenv("APP_USER_PASSWORD"),
            dsn=DSN,
        )
    
    cursor = connection.cursor()

    cursor.execute("""
        SELECT l.name, COUNT(*) AS times_moved 
        FROM schedule_changes s 
        JOIN launches l ON l.launch_id = s.launch_id 
        WHERE s.old_precision IN ('Second', 'Minute', 'Hour') 
        GROUP BY l.name 
        ORDER BY times_moved DESC;
    """
    )

    delays = []
    for name, times_moved in cursor.fetchall():
        delays.append({"name": name, "times_moved": times_moved})
    connection.close()
    return delays 



# Serve the web page from the web folder. Keep this last, or it blocks the routes above.
app.mount("/", StaticFiles(directory="web", html=True))
