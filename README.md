# Timezoneboard Data - Time Zones, Daylight Saving Time and Public Holidays

Free time zone data and public holidays data for programmers: daylight saving time (DST) dates for 489 time zones and public holidays by country for 2026 and 2027, 250 countries in all. Download it as CSV or JSON, or use the Python and JavaScript packages. This is part of the data behind [Time Zone Board](https://timezoneboard.com/), a free world clock and time zone converter.

## Download time zone and public holidays data as CSV or JSON

| File | What is inside |
| --- | --- |
| [clock-changes.csv](data/clock-changes.csv), [JSON](data/clock-changes.json) | every clock change from 2026 to 2037, in UTC, with the offset before and after |
| [public-holidays.csv](data/public-holidays.csv), [JSON](data/public-holidays.json) | national public holidays for 2026 and 2027, by country |

## Python and JavaScript packages: time zone converter and holidays

- **Python:** `pip install "git+https://github.com/benobrands/timezoneboard-data#subdirectory=python"`, see [python](python)
- **JavaScript and TypeScript:** copy the [js](js) folder into your project

They are not on PyPI and npm yet.

Both give the time difference between two places, the next clock change, the public holidays and the hours when two places are both at work.

## Up-to-date time zone rules on every computer

Most code reads time zone rules from the computer it runs on. An old computer has old rules. In 2026, Morocco moved to UTC all year, British Columbia, Alberta and Manitoba stopped changing their clocks, and Cuba kept summer time through the winter. These packages carry their own rules, so they give the same answer everywhere.

## Good to know

- Holidays are national. Regional and city holidays are not included.
- Some dates follow the moon and can still move by a day. They are marked in the data.
- Governments change rules, sometimes with little notice. We check both lists every month. Update the package or download the file again to get the new ones.
- Found a mistake? [Tell us on GitHub](https://github.com/benobrands/timezoneboard-data/issues).

## World clock and time zone converter online

- [World clock and time zone converter](https://timezoneboard.com/)
- [Daylight saving time dates by country](https://timezoneboard.com/clock-changes-2027)
- [Free data as CSV and JSON](https://timezoneboard.com/data)

## License

MIT. The holiday data is made with the [holidays](https://github.com/vacanza/holidays) library (MIT), plus lists we checked against official sources. The clock rules come from the [IANA time zone database](https://www.iana.org/time-zones) (public domain).
