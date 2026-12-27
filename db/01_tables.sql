CREATE TABLE launches (
    launch_id       VARCHAR2(36) PRIMARY KEY,
    name            VARCHAR2(255),
    provider        VARCHAR2(100),
    pad             VARCHAR2(50),
    latitude        NUMBER(9,6),
    longitude       NUMBER(9,6),
    net             TIMESTAMP WITH TIME ZONE,
    net_precision   VARCHAR2(30),
    status          VARCHAR2(50)
);

CREATE TABLE weather_forecasts (
    forecast_id     NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    launch_id       VARCHAR2(36) NOT NULL REFERENCES launches(launch_id),
    fetched_at      TIMESTAMP,
    precip_pct      NUMBER (3),
    wind_mph        NUMBER,
    summary         VARCHAR2(100)
);

CREATE TABLE schedule_changes (
    change_id       NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    launch_id       VARCHAR2(36) NOT NULL REFERENCES launches(launch_id),
    old_net         TIMESTAMP WITH TIME ZONE,
    new_net         TIMESTAMP WITH TIME ZONE,
    old_precision   VARCHAR2(30),
    changed_at      TIMESTAMP WITH TIME ZONE
);

COMMIT;