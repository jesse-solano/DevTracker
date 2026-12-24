"""Unit tests for pure session validation and streak calculation."""

from datetime import date

from logic import calculate_streak, summarize_weekly_minutes, validate_session_data


def test_validate_session_data_accepts_valid_topic_and_minutes():
    assert validate_session_data("listas", 30) is True


def test_validate_session_data_rejects_empty_or_blank_topic():
    assert validate_session_data("", 30) is False
    assert validate_session_data("   ", 30) is False
    assert validate_session_data(None, 30) is False


def test_validate_session_data_rejects_non_positive_or_non_integer_minutes():
    assert validate_session_data("listas", 0) is False
    assert validate_session_data("listas", -10) is False
    assert validate_session_data("listas", 1.5) is False
    assert validate_session_data("listas", "30") is False
    assert validate_session_data("listas", True) is False


def test_calculate_streak_is_zero_without_sessions():
    assert calculate_streak([], "2026-10-19") == 0


def test_calculate_streak_counts_consecutive_days_including_today():
    sessions = [
        {"date": "2026-10-17", "topic": "variables", "minutes": 20},
        {"date": "2026-10-18", "topic": "listas", "minutes": 25},
        {"date": "2026-10-19", "topic": "diccionarios", "minutes": 40},
    ]
    assert calculate_streak(sessions, "2026-10-19") == 3


def test_calculate_streak_stays_alive_when_today_is_missing_but_yesterday_exists():
    sessions = [
        {"date": "2026-10-17"},
        {"date": "2026-10-18"},
    ]
    assert calculate_streak(sessions, "2026-10-19") == 2


def test_calculate_streak_is_zero_when_yesterday_and_today_are_missing():
    sessions = [
        {"date": "2026-10-16"},
        {"date": "2026-10-17"},
    ]
    assert calculate_streak(sessions, "2026-10-19") == 0


def test_calculate_streak_stops_at_skipped_day():
    sessions = [
        {"date": "2026-10-15"},
        {"date": "2026-10-17"},
        {"date": "2026-10-18"},
        {"date": "2026-10-19"},
    ]
    assert calculate_streak(sessions, "2026-10-19") == 3


def test_calculate_streak_counts_multiple_sessions_on_same_day_once():
    sessions = [
        {"date": "2026-10-18", "topic": "bucles", "minutes": 10},
        {"date": "2026-10-18", "topic": "funciones", "minutes": 15},
        {"date": "2026-10-19", "topic": "clases", "minutes": 20},
    ]
    assert calculate_streak(sessions, "2026-10-19") == 2


def test_calculate_streak_accepts_current_date_as_date_object():
    sessions = [{"date": "2026-10-19"}]
    assert calculate_streak(sessions, date(2026, 10, 19)) == 1


def test_calculate_streak_combines_and_filters_study_modes():
    sessions = [
        {"date": "2026-10-17", "mode": "free"},
        {"date": "2026-10-18", "mode": "gamified"},
        {"date": "2026-10-19", "mode": "free"},
    ]
    assert calculate_streak(sessions, "2026-10-19") == 3
    assert calculate_streak(sessions, "2026-10-19", mode="free") == 1
    assert calculate_streak(sessions, "2026-10-19", mode="gamified") == 1


def test_summarize_weekly_minutes_fills_seven_local_days():
    sessions = [
        {"date": "2026-10-13", "minutes": 10},
        {"date": "2026-10-19", "minutes": 20},
        {"date": "2026-10-19", "minutes": 5},
        {"date": "2026-10-12", "minutes": 99},
    ]
    summary = summarize_weekly_minutes(sessions, "2026-10-19")
    assert [item["date"] for item in summary] == [
        "2026-10-13",
        "2026-10-14",
        "2026-10-15",
        "2026-10-16",
        "2026-10-17",
        "2026-10-18",
        "2026-10-19",
    ]
    assert summary[0]["minutes"] == 10
    assert summary[-1]["minutes"] == 25
    assert summary[1]["minutes"] == 0
