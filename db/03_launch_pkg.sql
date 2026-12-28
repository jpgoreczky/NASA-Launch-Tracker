CREATE OR REPLACE PACKAGE launch_pkg AS
    FUNCTION score_weather(p_precip_pct NUMBER, p_wind_mph NUMBER, p_summary VARCHAR2) RETURN NUMBER;
    FUNCTION scrub_risk(p_launch_id VARCHAR2) RETURN NUMBER;
END launch_pkg;
/

CREATE OR REPLACE PACKAGE BODY launch_pkg AS
    FUNCTION score_weather(
    p_precip_pct NUMBER, p_wind_mph NUMBER, p_summary VARCHAR2
    ) RETURN NUMBER IS
        v_score NUMBER := 0;
    BEGIN
    IF p_precip_pct >= 50 THEN
        v_score := v_score + 40;
    ELSIF p_precip_pct >= 30 THEN
        v_score := v_score + 20;
    END IF;

    IF p_wind_mph >= 25 THEN
        v_score := v_score + 30;
    ELSIF p_wind_mph >= 15 THEN
        v_score := v_score + 15;
    END IF;

    IF LOWER(p_summary) LIKE '%thunder%' then
        v_score := v_score + 30;
    END IF;

    RETURN v_score;
    END score_weather;

    FUNCTION scrub_risk(
    p_launch_id VARCHAR2
    ) RETURN NUMBER IS
        v_score NUMBER;
    BEGIN
    SELECT score_weather(precip_pct, wind_mph, summary)
    INTO v_score
    FROM weather_forecasts
    WHERE launch_id = p_launch_id
    ORDER BY fetched_at DESC
    FETCH FIRST 1 ROW ONLY;

    RETURN v_score;
    EXCEPTION
    WHEN NO_DATA_FOUND THEN
        RETURN NULL;
    END scrub_risk;
END launch_pkg;
/