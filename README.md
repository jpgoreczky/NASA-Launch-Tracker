# NASA Launch Tracker

A web page that shows upcoming rocket launches from Cape Canaveral and Kennedy Space Center. Each launch has a date, a countdown, the weather and a scrub risk score. A scrub is when a launch gets called off.

I live in Orlando and built this to learn Oracle and PL/SQL.

![Screenshot of the launch tracker](docs/screenshot.png)

## How it works

The data goes through five parts, in this order:

1. **Data sources.** [Launch Library 2](https://thespacedevs.com/llapi) has the launches. The [National Weather Service](https://www.weather.gov/documentation/services-web-api) has the forecasts. Both are free.
2. **Loaders (Python).** Two scripts run every hour. One saves the launches and the other saves the weather.
3. **Database (Oracle).** Stores everything, logs when a launch date changes, and works out the scrub risk.
4. **API (FastAPI).** Reads from Oracle and sends back JSON.
5. **Web page (HTML, CSS, JavaScript).** Asks the API for the data and shows it as cards.

## What's in each folder

| File | What it does |
| --- | --- |
| `loader/load_launches.py` | Gets the next 100 launches, keeps the Florida ones and saves them |
| `loader/load_weather.py` | Gets the forecast for launches in the next 7 days |
| `db/01_tables.sql` | Makes the three tables |
| `db/02_trigger.sql` | Logs a row every time a launch date changes |
| `db/03_launch_pkg.sql` | The PL/SQL package that scores the weather |
| `api/main.py` | The API, and it also serves the web page |
| `web/` | The web page |

## The database

There are three tables. One launch can have many forecasts and many date changes, so both of those tables point back to `launches`.

| Table | One row is |
| --- | --- |
| `launches` | One launch |
| `weather_forecasts` | One forecast for one launch |
| `schedule_changes` | One date change for one launch |

`net` means "no earlier than". It's the planned launch time, saved in UTC.

`net_precision` says how exact that time is, like `Minute`, `Month` or `Quarter 1`. This matters because a launch planned for "January" gets saved as January 31 at midnight. That's a placeholder, not a real launch time, so the page only shows a countdown when the time is exact.

## How the scrub risk works

The `launch_pkg` package has two functions:

- `score_weather` takes the rain chance, wind and forecast text and returns a score from 0 to 100.
- `scrub_risk` takes a launch ID, finds its newest forecast and scores it. If there's no forecast yet, it returns `NULL` and the page says "Too early to score".

| Weather | Points |
| --- | --- |
| Rain chance 30 to 49% | 20 |
| Rain chance 50% or more | 40 |
| Wind 15 to 24 mph | 15 |
| Wind 25 mph or more | 30 |
| Forecast mentions thunder | 30 |

I made these rules up to keep it simple. They are not official launch rules.

## Why I built it this way

**The page reads from my database, not from Launch Library.** The free API only allows 15 requests an hour. If every visitor made their own request, it would stop working fast. This way it's one request an hour no matter how many people look at the page. The downside is the data can be up to an hour old.

**A trigger logs the date changes, not Python.** The trigger runs inside Oracle, so it catches every change, even one I make by hand. The downside is that triggers are easy to forget about, which is why it's written down here.

**The loader uses `MERGE`.** It updates a launch if it's already saved and adds it if it's not. A normal `INSERT` fails the second time because the ID already exists.

**Forecasts use `INSERT`, not `MERGE`.** I keep every forecast instead of replacing the old one, so I can see how the weather changed before a launch.

**The API sits between the page and Oracle.** The browser never sees the database password.

## API routes

| Route | What it returns |
| --- | --- |
| `GET /launches` | Upcoming launches with their weather and score |
| `GET /launches/{launch_id}/changes` | Every date change for one launch, or a 404 if the launch doesn't exist |
| `GET /delays` | How many times each launch has moved |

`/delays` only counts changes to an exact time. Going from "January" to January 19 is the date being filled in, not a delay.

## How to run it

You need Docker and Python 3.12. Run everything from the main project folder.

**1. Start Oracle.** Pick your own two passwords.

```bash
docker run -d --name launch-db -p 1521:1521 \
  -e ORACLE_PASSWORD=<admin password> \
  -e APP_USER=launch_app \
  -e APP_USER_PASSWORD=<app password> \
  -v oracle-volume:/opt/oracle/oradata \
  gvenzl/oracle-free
```

The first start takes the longest. Run `docker logs -f launch-db` and wait until it says the database is ready.

**2. Make the tables, trigger and package.** Copy the SQL files into the container, then open Oracle and type the app password.

```bash
docker cp db launch-db:/tmp/db
docker exec -it launch-db sqlplus launch_app@//localhost/FREEPDB1
```

Then run them in this order:

```sql
@/tmp/db/01_tables.sql
@/tmp/db/02_trigger.sql
@/tmp/db/03_launch_pkg.sql
exit
```

**3. Add a `.env` file** in the main folder. Git ignores it, so the password stays on your computer.

```
ORACLE_USER=launch_app
APP_USER_PASSWORD=<app password>
```

**4. Install the Python packages.**

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install oracledb requests python-dotenv "fastapi[standard]"
```

**5. Load the data.** Launches go first, because each forecast needs a launch to belong to.

```bash
python loader/load_launches.py
python loader/load_weather.py
```

**6. Start the page**, then open http://localhost:8000.

```bash
fastapi dev api/main.py
```

### Running it every hour

I use `cron`. Launches load on the hour and the weather loads 5 minutes later. Run `crontab -e` and add these two lines with your own path:

```
0 * * * * cd /path/to/NASA-Launch-Tracker && .venv/bin/python loader/load_launches.py >> loader.log 2>&1
5 * * * * cd /path/to/NASA-Launch-Tracker && .venv/bin/python loader/load_weather.py >> loader.log 2>&1
```

The output goes to `loader.log`. The computer has to be awake and Oracle has to be running, or that hour gets skipped.

## Bugs I ran into

- **An empty list that shouldn't be empty.** In the changes route I ran a second query before reading the first one's results. A cursor only remembers its last query, so the first results were gone.
- **Weather for the wrong day.** For a launch a month away, my code picked the last hour in the forecast and it looked normal. Now if the closest hour is more than an hour away, it says it's too early to score.

## Limits

- Forecasts only go 7 days out, so most launches don't have a score yet.
- It only checks the next 100 launches worldwide.
- The delay chart starts out empty and fills up as launch dates move.
- It runs on my own computer, not online.