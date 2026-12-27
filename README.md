# Timezoneboard Data - Time Zones, Daylight Saving Time and Public Holidays

Free time zone data and public holidays data for programmers: daylight saving time (DST) dates for 489 time zones and public holidays by country for 2026 and 2027, 250 countries in all. Download it as CSV or JSON, or use the Python and JavaScript packages. This is part of the data behind [Time Zone Board](https://timezoneboard.com/), a free world clock and time zone converter.

## Download Time Zone and Public Holidays Data as CSV or JSON

| File | What is inside |
| --- | --- |
| [clock-changes.csv](data/clock-changes.csv), [JSON](data/clock-changes.json) | every clock change from 2026 to 2037, in UTC, with the offset before and after |
| [public-holidays.csv](data/public-holidays.csv), [JSON](data/public-holidays.json) | national public holidays for 2026 and 2027, by country |

## How to Use the Time Zone and Public Holidays Data

### In Excel or Google Sheets

1. Open [public-holidays.csv](data/public-holidays.csv) or [clock-changes.csv](data/clock-changes.csv) and click the download button.
2. Open the file in Excel or import it into Google Sheets.
3. Filter by country code, such as `US`, or by time zone, such as `Europe/Madrid`.

`public-holidays.csv` looks like this:

| country | date | holiday | date_can_move |
| --- | --- | --- | --- |
| US | 2026-01-01 | New Year's Day | no |
| US | 2026-01-19 | Martin Luther King Jr. Day | no |

`clock-changes.csv` looks like this:

| time_zone | changes_at_utc | utc_offset_before | utc_offset_after |
| --- | --- | --- | --- |
| Europe/Madrid | 2027-03-28T01:00Z | +01:00 | +02:00 |
| Europe/Madrid | 2027-10-31T01:00Z | +02:00 | +01:00 |

### In Python

```
pip install "git+https://github.com/benobrands/timezoneboard-data#subdirectory=python"
```

```python
from datetime import date, datetime, timezone
import timezoneboard as tzb

noon = datetime(2027, 3, 16, 12, tzinfo=timezone.utc)

# Time difference between Madrid and New York, in hours
print(tzb.difference("Europe/Madrid", "America/New_York", noon))      # -5.0

# Is it a public holiday in Spain?
print(tzb.is_holiday("ES", date(2027, 1, 6)))                         # True

# When are both at work?
for start, end in tzb.shared_working_hours("Europe/Madrid", "America/New_York", date(2027, 3, 16)):
    print(start, end)                                                 # 13:00 to 17:00 UTC
```

[All Python functions](python)

### In JavaScript and TypeScript

Copy the [js](js) folder into your project and run `npm install ./js`.

```js
import { difference, isHoliday, nextClockChange } from "timezoneboard";

const noon = new Date("2027-03-16T12:00:00Z");

// Time difference between Madrid and New York, in hours
console.log(difference("Europe/Madrid", "America/New_York", noon));   // -5

// Is it a public holiday in Spain?
console.log(isHoliday("ES", "2027-01-06"));                           // true

// When do the clocks change next in Madrid?
console.log(nextClockChange("Europe/Madrid", noon).at);               // 2027-03-28T01:00:00.000Z
```

[All JavaScript functions](js)

The packages are not on PyPI and npm yet.

## What You Can Build With It

- A meeting planner that finds hours when two offices are both at work
- A calendar or booking form that skips public holidays
- Reminders before the clocks change
- A time zone converter or world clock

## Up-to-date Time Zone Rules on Every Computer

Most code reads time zone rules from the computer it runs on. An old computer has old rules. In 2026, Morocco moved to UTC all year, British Columbia, Alberta and Manitoba stopped changing their clocks, and Cuba kept summer time through the winter. These packages carry their own rules, so they give the same answer everywhere.

## Good to Know

- Holidays are national. Regional and city holidays are not included.
- Some dates follow the moon and can still move by a day. They are marked in the data.
- Governments change rules, sometimes with little notice. We check both lists every month. Update the package or download the file again to get the new ones.
- Found a mistake? [Tell us on GitHub](https://github.com/benobrands/timezoneboard-data/issues).

## World Clock and Time Zone Converter Online

- [World clock and time zone converter](https://timezoneboard.com/)
- [Daylight saving time dates by country](https://timezoneboard.com/clock-changes-2027)
- [Free data as CSV and JSON](https://timezoneboard.com/data)

## License

MIT. The holiday data is made with the [holidays](https://github.com/vacanza/holidays) library (MIT), plus lists we checked against official sources. The clock rules come from the [IANA time zone database](https://www.iana.org/time-zones) (public domain).
