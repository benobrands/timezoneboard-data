# Timezoneboard - World Time Converter and Holidays Data

A time zone converter, meeting planner and public holidays list for Python. Get the time difference between two cities or countries, daylight saving time (DST) dates, shared working hours and public holidays by country for 2026 and 2027. Made by [Time Zone Board](https://timezoneboard.com/), a free world clock and time zone converter.

- **Time difference** between two places at any moment from 2026 to 2037
- **Clock changes:** every daylight saving time date for 489 time zones, from IANA 2026f
- **Shared working hours** of two places, with weekends and public holidays left out
- **Public holidays** of 250 countries and territories for 2026 and 2027
- No dependencies, no account, no network calls

```
pip install "git+https://github.com/benobrands/timezoneboard-data#subdirectory=python"
```

## Convert time zones and check public holidays in Python

```python
from datetime import date, datetime, timezone
import timezoneboard as tzb

noon = datetime(2027, 3, 16, 12, tzinfo=timezone.utc)

# New York is 5 hours behind Madrid that week, not 6
tzb.difference("Europe/Madrid", "America/New_York", noon)      # -5.0

# When do the clocks change next?
tzb.next_clock_change("Europe/Madrid", noon).at                # 2027-03-28 01:00 UTC

# When are Madrid and New York both at work?
tzb.shared_working_hours("Europe/Madrid", "America/New_York", date(2027, 3, 16), countries=("ES", "US"))
# [(2027-03-16 13:00 UTC, 2027-03-16 17:00 UTC)]

# Public holidays
tzb.is_holiday("ES", date(2027, 1, 6))                         # True
tzb.public_holidays("ES", 2027)[0].name                        # "New Year's Day"
```

## Time zone, daylight saving time and holiday functions

| Function | Gives |
| --- | --- |
| `difference(a, b, when=None)` | hours that `b` is ahead of `a` |
| `utc_offset(zone, when=None)` | minutes from UTC |
| `clock_changes(zone, year=None)` | every clock change, in UTC |
| `next_clock_change(zone, when=None)` | the next one, or `None` |
| `shared_working_hours(a, b, day, start=9, end=18, countries=(None, None), weekend=(5, 6))` | pairs of UTC times |
| `public_holidays(country, year=None)` | date, name and whether the date can move |
| `is_holiday(country, day)` | `True` or `False` |
| `time_zones()` | all time zone names |

Time zones use IANA names such as `Asia/Kolkata`, countries use two-letter codes such as `IN`.

## Up-to-date time zone rules on every computer

Most code reads time zone rules from the computer it runs on. An old computer has old rules. In 2026, Morocco moved to UTC all year, British Columbia, Alberta and Manitoba stopped changing their clocks, and Cuba kept summer time through the winter. This package carries its own rules, so it gives the same answer everywhere.

## Good to know

- Holidays are national. Regional and city holidays are not included.
- Some dates follow the moon and can still move by a day. They are marked in the data.
- Governments change rules, sometimes with little notice. We check both lists every month. Update the package to get the new ones.
- Found a mistake? [Tell us on GitHub](https://github.com/benobrands/timezoneboard-data/issues).

## World clock and time zone converter online

- [World clock and time zone converter](https://timezoneboard.com/)
- [Daylight saving time dates by country](https://timezoneboard.com/clock-changes-2027)
- [Free data as CSV and JSON](https://timezoneboard.com/data)

## License

MIT. The holiday data is made with the [holidays](https://github.com/vacanza/holidays) library (MIT), plus lists we checked against official sources. The clock rules come from the [IANA time zone database](https://www.iana.org/time-zones) (public domain).
