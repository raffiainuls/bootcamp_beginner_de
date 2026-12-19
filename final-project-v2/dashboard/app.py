"""FastAPI backend and static web host for the TransJakarta service dashboard."""

import os
from functools import lru_cache
from pathlib import Path
from typing import Literal, Optional

import clickhouse_connect
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles


APP_DIR = Path(__file__).resolve().parent
STATIC_DIR = APP_DIR / "static"

app = FastAPI(
    title="TransJakarta Service API",
    description="Query API for the TransJakarta GTFS gold marts.",
    version="1.0.0",
)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@lru_cache(maxsize=1)
def get_client():
    return clickhouse_connect.get_client(
        host=os.getenv("CLICKHOUSE_HOST", "localhost"),
        port=int(os.getenv("CLICKHOUSE_PORT", "28123")),
        username=os.getenv("CLICKHOUSE_USER", "clickhousedev"),
        password=os.getenv("CLICKHOUSE_PASSWORD", "adminpass123"),
        # The page loads several endpoints at once; a shared session allows only one query at a time.
        autogenerate_session_id=False,
    )


def execute(sql, parameters=None):
    try:
        result = get_client().query(sql, parameters=parameters or {})
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"ClickHouse query failed: {exc}") from exc
    return [dict(zip(result.column_names, row)) for row in result.result_rows]


def service_filter(service_type, column="service_type"):
    """Return a SQL condition and its parameters for an optional service type filter."""
    if not service_type:
        return "1 = 1", {}
    return f"{column} = {{service_type:String}}", {"service_type": service_type}


@app.get("/", include_in_schema=False)
def dashboard_page():
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/api/health")
def health():
    rows = execute("SELECT version() AS clickhouse_version, now() AS checked_at")
    return {"status": "ok", **rows[0]}


@app.get("/api/feed")
def feed():
    """Newest feed version and how many versions have been loaded."""
    rows = execute(
        """
        SELECT
            anyIf(feed_version, version_rank = 1) AS feed_version,
            anyIf(feed_published_at, version_rank = 1) AS feed_published_at,
            anyIf(downloaded_at, version_rank = 1) AS downloaded_at,
            count() AS version_count
        FROM silver.stg_feed_versions
        """
    )
    return rows[0]


@app.get("/api/service-types")
def service_types():
    return execute("SELECT * FROM gold.mart_service_type_summary ORDER BY departures_weekday DESC")


@app.get("/api/overview")
def overview(service_type: Optional[str] = None):
    condition, parameters = service_filter(service_type)
    route_rows = execute(
        f"""
        SELECT
            count() AS routes,
            sum(departures_weekday) AS departures_weekday,
            countIf(is_free) AS free_routes,
            countIf(runs_after_22) AS routes_after_22,
            round(avg(route_length_km), 1) AS avg_route_length_km
        FROM gold.mart_route_summary
        WHERE {condition}
        """,
        parameters,
    )
    station_condition, station_parameters = (
        ("has(splitByString(', ', service_types), {service_type:String})", {"service_type": service_type})
        if service_type else ("1 = 1", {})
    )
    station_rows = execute(
        f"SELECT count() AS stations FROM gold.mart_stop_connectivity WHERE {station_condition}",
        station_parameters,
    )
    return {**route_rows[0], **station_rows[0]}


@app.get("/api/hourly")
def hourly(service_type: Optional[str] = None):
    """Departures per hour for each day type."""
    condition, parameters = service_filter(service_type)
    return execute(
        f"""
        SELECT day_type, hour, sum(departures) AS departures
        FROM gold.mart_route_hourly_frequency
        WHERE {condition}
        GROUP BY day_type, hour
        ORDER BY day_type, hour
        """,
        parameters,
    )


ROUTE_SORTS = {
    "departures_weekday": "departures_weekday DESC",
    "route_length_km": "route_length_km DESC",
    "station_count": "station_count DESC",
    "avg_speed_kmh": "avg_speed_kmh ASC",
    "route_short_name": "route_short_name ASC",
}


@app.get("/api/routes")
def routes(
    service_type: Optional[str] = None,
    search: Optional[str] = Query(None, max_length=60),
    sort: Literal[tuple(ROUTE_SORTS)] = "departures_weekday",
    limit: int = Query(300, ge=1, le=500),
):
    condition, parameters = service_filter(service_type)
    if search:
        condition += " AND (positionCaseInsensitive(route_short_name, {search:String}) > 0" \
                     " OR positionCaseInsensitive(route_long_name, {search:String}) > 0)"
        parameters["search"] = search
    return execute(
        f"""
        SELECT *
        FROM gold.mart_route_summary
        WHERE {condition}
        ORDER BY {ROUTE_SORTS[sort]}, route_short_name
        LIMIT {{limit:UInt16}}
        """,
        {**parameters, "limit": limit},
    )


@app.get("/api/stations")
def stations(service_type: Optional[str] = None, top: Optional[int] = Query(None, ge=1, le=100)):
    """All served stations for the map, or the top hubs when top is given."""
    condition, parameters = (
        ("has(splitByString(', ', service_types), {service_type:String})", {"service_type": service_type})
        if service_type else ("1 = 1", {})
    )
    limit = f"LIMIT {int(top)}" if top else ""
    return execute(
        f"""
        SELECT station_id, station_name, lat, lon, platform_count, route_count,
               service_types, route_list, buses_per_weekday
        FROM gold.mart_stop_connectivity
        WHERE {condition}
        ORDER BY route_count DESC, buses_per_weekday DESC
        {limit}
        """,
        parameters,
    )


@app.get("/api/changes")
def changes():
    return execute(
        "SELECT * FROM gold.mart_feed_changes ORDER BY object_type DESC, change_type, object_id"
    )
