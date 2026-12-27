"""Time zone differences, clock changes, shared working hours and public holidays. Data: https://timezoneboard.com"""
from __future__ import annotations

import json
from datetime import date, datetime, timedelta, timezone
from functools import lru_cache
from importlib.resources import files
from typing import NamedTuple, Optional

__all__ = ["ClockChange", "Holiday", "clock_changes", "difference", "is_holiday", "next_clock_change", "public_holidays", "shared_working_hours", "time_zones", "utc_offset"]
UTC = timezone.utc
When = Optional[datetime]


class ClockChange(NamedTuple):
    at: datetime
    before: int
    after: int


class Holiday(NamedTuple):
    date: date
    name: str
    can_move: bool


@lru_cache(maxsize=None)
def _data(name: str) -> dict:
    return json.loads(files(__package__).joinpath("data", name).read_text("utf8"))


@lru_cache(maxsize=None)
def _zone(name: str) -> tuple:
    zones = _data("clock-changes.json")["zones"]
    if name not in zones:
        raise ValueError(f"unknown time zone: {name!r}. Use an IANA name such as 'Europe/Madrid'")
    start, changes = zones[name]
    out, before = [], start
    for at, after in changes:
        out.append(ClockChange(datetime.strptime(at, "%Y-%m-%dT%H:%MZ").replace(tzinfo=UTC), before, after))
        before = after
    return start, tuple(out)


def _instant(when: When) -> datetime:
    if when is None:
        when = datetime.now(UTC)
    if when.tzinfo is None:
        raise ValueError("when needs a time zone, for example datetime(2027, 3, 16, 12, tzinfo=timezone.utc)")
    when = when.astimezone(UTC)
    if not 2026 <= when.year <= 2037:
        raise ValueError("the clock rules cover 2026 to 2037")
    return when


def time_zones() -> list[str]:
    """Every IANA time zone name in the data."""
    return list(_data("clock-changes.json")["zones"])


def utc_offset(zone: str, when: When = None) -> int:
    """Minutes from UTC at a moment (now, if left out)."""
    when, (offset, changes) = _instant(when), _zone(zone)
    for c in changes:
        if c.at > when:
            break
        offset = c.after
    return offset


def difference(a: str, b: str, when: When = None) -> float:
    """Hours that b is ahead of a. Negative when b is behind."""
    when = _instant(when)
    return (utc_offset(b, when) - utc_offset(a, when)) / 60


def clock_changes(zone: str, year: Optional[int] = None) -> list[ClockChange]:
    """When the clocks change in a time zone, in UTC, with the offset in minutes before and after."""
    return [c for c in _zone(zone)[1] if year is None or c.at.year == year]


def next_clock_change(zone: str, when: When = None) -> Optional[ClockChange]:
    """The next clock change after a moment, or None when the zone keeps one time."""
    when = _instant(when)
    return next((c for c in _zone(zone)[1] if c.at > when), None)


def public_holidays(country: str, year: Optional[int] = None) -> list[Holiday]:
    """National public holidays of a country, by its two-letter ISO code."""
    data = _data("public-holidays.json")
    if country.upper() not in data["countries"]:
        raise ValueError(f"unknown country: {country!r}. Use a two-letter ISO code such as 'ES'")
    if year is not None and year not in data["years"]:
        raise ValueError(f"holidays cover {data['years'][0]} and {data['years'][-1]}")
    return [Holiday(date.fromisoformat(x[0]), x[1], len(x) > 2) for x in data["countries"][country.upper()] if year is None or x[0].startswith(str(year))]


def is_holiday(country: str, day: date) -> bool:
    """True when the day is a national public holiday."""
    return any(h.date == date(day.year, day.month, day.day) for h in public_holidays(country, day.year))


def _utc(zone: str, day: date, hour: float) -> datetime:
    wall = datetime(day.year, day.month, day.day, tzinfo=UTC) + timedelta(hours=hour)
    guess = wall - timedelta(minutes=utc_offset(zone, wall))
    return wall - timedelta(minutes=utc_offset(zone, guess))


def shared_working_hours(a: str, b: str, day: date, *, start: float = 9, end: float = 18, countries: tuple[Optional[str], Optional[str]] = (None, None), weekend: tuple[int, ...] = (5, 6)) -> list[tuple[datetime, datetime]]:
    """Hours of the day in a when both places are at work, as pairs of UTC times.

    With countries=("ES", "US") a public holiday in either country counts as a day off.
    weekend uses Python weekday numbers: Monday is 0.
    """
    if not 0 <= start < end <= 24:
        raise ValueError("start and end must be hours from 0 to 24, with start before end")
    off = lambda d, c: d.weekday() in weekend or (c is not None and is_holiday(c, d))
    day = date(day.year, day.month, day.day)
    if off(day, countries[0]):
        return []
    a0, a1, out = _utc(a, day, start), _utc(a, day, end), []
    for shift in (-1, 0, 1):
        other = day + timedelta(days=shift)
        b0, b1 = _utc(b, other, start), _utc(b, other, end)
        lo, hi = max(a0, b0), min(a1, b1)
        if lo < hi and not off(other, countries[1]):
            out.append((lo, hi))
    return out
