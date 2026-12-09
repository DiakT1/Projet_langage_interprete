from datetime import datetime

from velo.services.history_service import (
    build_periods,
    load_records,
    load_timestamps,
)


def compute_avg_bikes(records):

    if not records:
        return 0

    bikes = []

    for record in records:

        bikes.append(
            int(record["bikes"])
        )

    return sum(bikes) / len(bikes)
def query_avg_bikes():

    records = load_records()

    avg = compute_avg_bikes(
        records
    )

    print(
        f"Moyenne des vélos disponibles : "
        f"{avg:.2f}"
    )
def compute_avg_docks(records):

    if not records:
        return 0

    docks = []

    for record in records:

        docks.append(
            int(record["docks"])
        )

    return sum(docks) / len(docks)
def query_avg_docks():

    records = load_records()

    avg = compute_avg_docks(
        records
    )

    print(
        f"Moyenne des places libres : "
        f"{avg:.2f}"
    )
def compute_empty_rate(records):

    if not records:
        return 0
 
    empty_count = 0

    for record in records:

        if int(record["bikes"]) == 0:

            empty_count += 1

    return (
        empty_count
        / len(records)
    ) * 100
def compute_full_rate(records):

    if not records:
        return 0

    full_count = 0

    for record in records:

        if int(record["docks"]) == 0:

            full_count += 1

    return (
        full_count
        / len(records)
    ) * 100
def filter_station(
    records,
    station_id
):

    return [
        record
        for record in records
        if int(record["station_id"])
        == station_id
    ]
def filter_date(
    records,
    target_date
):

    return [
        record
        for record in records
        if record["timestamp"].startswith(
            target_date
        )
    ]
def filter_interval(
    records,
    start_date,
    end_date
):

    filtered = []

    for record in records:

        timestamp = (
            datetime.fromisoformat(
                record["timestamp"]
            )
        )

        if (
            start_date
            <= timestamp
            <= end_date
        ):

            filtered.append(
                record
            )

    return filtered
def filter_hours(
    records,
    start_hour,
    end_hour
):

    filtered = []

    for record in records:

        timestamp = (
            datetime.fromisoformat(
                record["timestamp"]
            )
        )

        hour = timestamp.hour

        if (
            start_hour
            <= hour
            <= end_hour
        ):

            filtered.append(
                record
            )

    return filtered
def filter_weekend(records):

    filtered = []

    for record in records:

        timestamp = datetime.fromisoformat(
            record["timestamp"]
        )

        if timestamp.weekday() >= 5:

            filtered.append(record)

    return filtered
def filter_weekdays(records):

    filtered = []

    for record in records:

        timestamp = datetime.fromisoformat(
            record["timestamp"]
        )

        if timestamp.weekday() < 5:

            filtered.append(
                record
            )

    return filtered
def filter_days(records, days):

    filtered = []

    for record in records:

        timestamp = datetime.fromisoformat(
            record["timestamp"]
        )

        day_name = [
            "monday",
            "tuesday",
            "wednesday",
            "thursday",
            "friday",
            "saturday",
            "sunday",
        ][timestamp.weekday()]

        if day_name in days:

            filtered.append(record)

    return filtered
def filter_period(
    records,
    period_timestamps
):

    timestamps = {
        ts.isoformat()
        for ts in period_timestamps
    }

    return [
        record
        for record in records
        if record["timestamp"]
        in timestamps
    ]
def group_by_station(records):

    groups = {}

    for record in records:

        station_id = int(
            record["station_id"]
        )

        if station_id not in groups:

            groups[station_id] = []

        groups[station_id].append(
            record
        )

    return groups
def top_stations_avg_bikes(
    records,
    top_n
):

    groups = group_by_station(
        records
    )

    results = []

    for station_id, station_records in groups.items():

        avg = compute_avg_bikes(
            station_records
        )

        results.append(
            (
                station_id,
                avg
            )
        )

    results.sort(
        key=lambda x: x[1],
        reverse=True
    )

    return results[:top_n]
def compute_metric(metric, records):

    if metric == "avg_bikes":
        return compute_avg_bikes(records)

    if metric == "avg_docks":
        return compute_avg_docks(records)

    if metric == "empty_rate":
        return compute_empty_rate(records)

    if metric == "full_rate":
        return compute_full_rate(records)

    raise ValueError(
        f"Métrique inconnue : {metric}"
    )
    
def group_metric_by_station(
    records,
    metric
):

    groups = group_by_station(
        records
    )

    results = []

    for station_id, station_records in groups.items():

        value = compute_metric(
            metric,
            station_records
        )

        results.append(
            (
                station_id,
                value
            )
        )

    return results


def top_stations(
    records,
    metric,
    top_n=10
):

    results = group_metric_by_station(
        records,
        metric
    )

    results.sort(
        key=lambda x: x[1],
        reverse=True
    )

    return results[:top_n]


def query_avg_bikes():

    records = load_records()

    avg = compute_avg_bikes(
        records
    )

    print(
        f"Moyenne des vélos disponibles : "
        f"{avg:.2f}"
    )
def get_period_timestamps(
    period_number
):

    timestamps = load_timestamps()

    periods = build_periods(
        timestamps
    )

    if (
        period_number < 1
        or period_number > len(periods)
    ):
        raise ValueError(
            "Période inexistante"
        )

    return periods[
        period_number - 1
    ]
def query_period(
    period_number,
    metric
):

    records = load_records()

    period_timestamps = (
        get_period_timestamps(
            period_number
        )
    )

    records = filter_period(
        records,
        period_timestamps
    )

    value = compute_metric(
        metric,
        records
    )

    print(
        f"Période {period_number}"
    )

    print(
        f"{metric} = {value:.2f}"
    )