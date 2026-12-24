"""Pure business logic for study sessions and streaks."""

import json
import os
from datetime import date, datetime, timedelta

CHALLENGES_PATH = os.path.join(os.path.dirname(__file__), 'challenges.json')

try:
    with open(CHALLENGES_PATH, 'r', encoding='utf-8') as f:
        _CHALLENGES = json.load(f).get('challenges', [])
except (FileNotFoundError, json.JSONDecodeError):
    _CHALLENGES = []


def validate_session_data(topic, minutes):
    """Return True when topic is non-empty and minutes is an integer greater than 0."""
    if not isinstance(topic, str) or not topic.strip():
        return False
    if isinstance(minutes, bool) or not isinstance(minutes, int):
        return False
    return minutes > 0


def local_iso_date():
    """Return today's date in the user's local calendar as AAAA-MM-DD."""
    return date.today().isoformat()


def summarize_weekly_minutes(sessions, current_date):
    """Sum minutes per local day for the 7-day window ending on current_date."""
    today = _parse_date(current_date)
    start = today - timedelta(days=6)
    totals = {(start + timedelta(days=offset)).isoformat(): 0 for offset in range(7)}
    for session in sessions:
        if not isinstance(session, dict):
            continue
        raw_date = session.get("date")
        if not raw_date:
            continue
        key = _parse_date(raw_date).isoformat()
        if key in totals:
            totals[key] += int(session.get("minutes") or 0)
    return [{"date": day, "minutes": totals[day]} for day in sorted(totals)]


def calculate_streak(sessions, current_date, mode=None):
    """Count consecutive study days ending today, considering both 'free' and 'gamified' modes.
    
    ``sessions`` is a list of dicts with a ``date`` key (AAAA-MM-DD) and optional ``mode`` ('free' | 'gamified').
    ``current_date`` is the local date as AAAA-MM-DD (or a ``datetime.date``).
    ``mode`` optionally filters by mode; if None, counts across both modes for unique consecutive days.
    """
    study_dates = _extract_study_dates(sessions, mode)
    today = _parse_date(current_date)

    if today in study_dates:
        streak_end = today
    elif (today - timedelta(days=1)) in study_dates:
        streak_end = today - timedelta(days=1)
    else:
        return 0

    streak = 0
    cursor = streak_end
    while cursor in study_dates:
        streak += 1
        cursor -= timedelta(days=1)
    return streak


def _extract_study_dates(sessions, mode=None):
    dates = set()
    for session in sessions:
        raw_date = session.get("date") if isinstance(session, dict) else session
        if raw_date:
            session_mode = session.get("mode") if isinstance(session, dict) else None
            # If mode filter specified, only include sessions matching that mode
            if mode is not None and session_mode != mode:
                continue
            dates.add(_parse_date(raw_date))
    return dates


def _parse_date(value):
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    return datetime.strptime(value, "%Y-%m-%d").date()


def get_challenge_by_id(challenge_id):
    """Return one challenge by its numeric ID, or None when it does not exist."""
    return next(
        (challenge for challenge in _CHALLENGES if challenge.get("id") == challenge_id),
        None,
    )


def get_random_challenge():
    """Return a random challenge from the challenges dataset."""
    import random

    if not _CHALLENGES:
        return None
    return random.choice(_CHALLENGES)


def check_answer(challenge, answer_index):
    """Check if the selected answer is correct.
    
    Args:
        challenge: dict with challenge data (options, correct index)
        answer_index: integer index of the selected answer
    
    Returns:
        True if correct, False otherwise
    """
    if not challenge:
        return False
    return answer_index == challenge.get('correct')


def register_session_from_challenge(topic="Desafío de Python", minutes=15, mode="gamified"):
    """Register a study session automatically after completing a challenge.
    
    Args:
        topic: the challenge topic/name
        minutes: typical duration for a challenge session
        mode: study mode ('free' or 'gamified')
    
    Returns:
        The session ID if registered, None if failed
    """
    from database import insert_session

    return insert_session(local_iso_date(), topic, minutes, mode=mode)
