from datetime import datetime

from domain.models.schedule import Weekday, today_weekday

ALWAYS_OPEN = "24h"


def _minutes(value: str) -> int | None:
    try:
        hour, minute = (int(part) for part in value.strip().split(":", 1))
    except (TypeError, ValueError):
        return None

    if not (0 <= hour <= 24 and 0 <= minute < 60):
        return None

    return hour * 60 + minute


def _current_minutes(time: str | None, now: datetime) -> int:
    if time:
        parsed = _minutes(time)
        if parsed is not None:
            return parsed

    return now.hour * 60 + now.minute


def _entries(raw: list[str] | str | None) -> list[str]:
    if isinstance(raw, str):
        return [raw]
    return [str(entry) for entry in raw or []]


def _is_always_open(entry: str) -> bool:
    return entry.strip().casefold() == ALWAYS_OPEN


def _intervals(entries: list[str]) -> list[tuple[int, int]] | None:
    minutes = []

    for entry in entries:
        minute = _minutes(entry)
        if minute is None:
            return None
        minutes.append(minute)

    if len(minutes) % 2:
        return None

    return list(zip(minutes[0::2], minutes[1::2]))


def is_open(
    opening_hours: dict | None,
    day_of_week: Weekday | None = None,
    time: str | None = None,
    now: datetime | None = None,
) -> bool | None:
    """True/False quando dá para decidir; None quando o dado é insuficiente."""
    if not opening_hours:
        return None

    now = now or datetime.now()
    day = day_of_week or today_weekday(now)

    if day not in opening_hours:
        return None

    entries = _entries(opening_hours[day])

    if not entries:
        return False

    if any(_is_always_open(entry) for entry in entries):
        return True

    intervals = _intervals(entries)

    if not intervals:
        return None

    current = _current_minutes(time, now)

    for start, end in intervals:
        if start <= end and start <= current < end:
            return True
        if start > end and (current >= start or current < end):
            return True

    return False
