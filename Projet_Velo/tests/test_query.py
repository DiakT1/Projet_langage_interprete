from datetime import datetime

from velo.commands.query import (
    compute_avg_bikes,
    compute_avg_docks,
    compute_empty_rate,
    compute_full_rate,
    filter_date,
    filter_days,
    filter_hours,
    filter_interval,
    filter_station,
    filter_weekdays,
    filter_weekend,
    get_period_timestamps,
    group_metric_by_station,
    query_period,
    top_stations,
)
from velo.services.history_service import load_records


records = load_records()

print("\n====================")
print("METRIQUES")
print("====================")

print(
    "avg_bikes =",
    compute_avg_bikes(records)
)

print(
    "avg_docks =",
    compute_avg_docks(records)
)

print(
    "empty_rate =",
    compute_empty_rate(records)
)

print(
    "full_rate =",
    compute_full_rate(records)
)

print("\n====================")
print("FILTER STATION")
print("====================")

station_records = filter_station(
    records,
    36
)

print(
    "station 36 avg_bikes =",
    compute_avg_bikes(station_records)
)

print("\n====================")
print("FILTER DATE")
print("====================")

date_records = filter_date(
    records,
    "2026-11-26"
)

print(
    "avg_bikes =",
    compute_avg_bikes(date_records)
)

print("\n====================")
print("FILTER INTERVAL")
print("====================")

interval_records = filter_interval(
    records,
    datetime(2026, 11, 26),
    datetime(2026, 11, 27)
)

print(
    "avg_bikes =",
    compute_avg_bikes(interval_records)
)

print("\n====================")
print("FILTER HOURS")
print("====================")

hour_records = filter_hours(
    records,
    0,
    23
)

print(
    "avg_bikes =",
    compute_avg_bikes(hour_records)
)

print("\n====================")
print("FILTER WEEKEND")
print("====================")

weekend_records = filter_weekend(
    records
)

print(
    "Nombre lignes =",
    len(weekend_records)
)

print("\n====================")
print("FILTER WEEKDAYS")
print("====================")

weekday_records = filter_weekdays(
    records
)

print(
    "Nombre lignes =",
    len(weekday_records)
)

print("\n====================")
print("FILTER DAYS")
print("====================")

days_records = filter_days(
    records,
    ["thursday"]
)

print(
    "Nombre lignes =",
    len(days_records)
)

print("\n====================")
print("GROUP BY STATION")
print("====================")

groups = group_metric_by_station(
    records,
    "avg_bikes"
)

print(
    groups[:5]
)

print("\n====================")
print("TOP STATIONS")
print("====================")

top = top_stations(
    records,
    "avg_bikes",
    5
)

for station_id, value in top:

    print(
        station_id,
        round(value, 2)
    )

print("\n====================")
print("PERIOD")
print("====================")

query_period(
    1,
    "avg_bikes"
)

print("\n====================")
print("GET PERIOD")
print("====================")

period = get_period_timestamps(
    1
)

print(
    f"{len(period)} timestamps"
)
