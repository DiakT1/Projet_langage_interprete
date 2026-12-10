
from datetime import datetime, timedelta

from velo.services.history_service import (
    build_periods,
    summarize_periods,
)


def test_build_periods_empty():
    assert build_periods([]) == []


def test_build_periods_same_period():
    timestamps = [
        datetime(2026, 12, 10, 10, 0),
        datetime(2026, 12, 10, 10, 2),
        datetime(2026, 12, 10, 10, 3),
    ]

    periods = build_periods(timestamps)

    assert len(periods) == 1
    assert len(periods[0]) == 3


def test_build_periods_separate_periods():
    timestamps = [
        datetime(2026, 12, 10, 10, 0),
        datetime(2026, 12, 10, 10, 2),
        datetime(2026, 12, 10, 10, 10),
    ]

    periods = build_periods(timestamps)

    assert len(periods) == 2


def test_summarize_periods():
    start = datetime(2026, 12, 10, 10, 0)
    end = start + timedelta(minutes=5)

    summaries = summarize_periods([[start, end]])

    assert len(summaries) == 1
    assert summaries[0]["start"] == start
    assert summaries[0]["end"] == end
    assert summaries[0]["duration"] == timedelta(minutes=5)
    assert summaries[0]["count"] == 2
