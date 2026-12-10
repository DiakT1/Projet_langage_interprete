from datetime import datetime

import pytest

from velo.commands.query import (
    compute_avg_bikes,
    compute_avg_docks,
    compute_empty_rate,
    compute_full_rate,
    compute_metric,
    filter_date,
    filter_days,
    filter_hours,
    filter_interval,
    filter_station,
    filter_weekdays,
    filter_weekend,
    group_metric_by_station,
    top_stations,
)


@pytest.fixture
def records():
    """Créer des données de test contrôlées."""
    return [
        {
            "timestamp": "2026-11-26T10:00:00",
            "station_id": "36",
            "bikes": "5",
            "docks": "10",
        },
        {
            "timestamp": "2026-11-26T14:00:00",
            "station_id": "36",
            "bikes": "0",
            "docks": "15",
        },
        {
            "timestamp": "2026-11-28T10:00:00",
            "station_id": "42",
            "bikes": "10",
            "docks": "0",
        },
    ]


def test_compute_avg_bikes(records):
    assert compute_avg_bikes(records) == 5


def test_compute_avg_docks(records):
    assert compute_avg_docks(records) == pytest.approx(25 / 3)


def test_compute_empty_rate(records):
    assert compute_empty_rate(records) == pytest.approx(100 / 3)


def test_compute_full_rate(records):
    assert compute_full_rate(records) == pytest.approx(100 / 3)


def test_compute_metrics_with_empty_records():
    assert compute_avg_bikes([]) == 0
    assert compute_avg_docks([]) == 0
    assert compute_empty_rate([]) == 0
    assert compute_full_rate([]) == 0


def test_filter_station(records):
    result = filter_station(records, 36)
    assert len(result) == 2


def test_filter_date(records):
    result = filter_date(records, "2026-11-26")
    assert len(result) == 2


def test_filter_interval(records):
    result = filter_interval(
        records,
        datetime(2026, 11, 26, 9, 0),
        datetime(2026, 11, 26, 15, 0),
    )
    assert len(result) == 2


def test_filter_hours(records):
    result = filter_hours(records, 9, 11)
    assert len(result) == 2


def test_filter_weekend(records):
    result = filter_weekend(records)
    assert len(result) == 1


def test_filter_weekdays(records):
    result = filter_weekdays(records)
    assert len(result) == 2


def test_filter_days(records):
    result = filter_days(records, ["thursday"])
    assert len(result) == 2


def test_group_metric_by_station(records):
    result = group_metric_by_station(records, "avg_bikes")

    assert len(result) == 2
    assert (36, 2.5) in result
    assert (42, 10.0) in result


def test_top_stations(records):
    result = top_stations(records, "avg_bikes", 1)

    assert result == [(42, 10.0)]


def test_unknown_metric(records):
    with pytest.raises(ValueError):
        compute_metric("unknown", records)