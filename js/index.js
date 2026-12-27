"use strict";
// Time zone differences, clock changes, shared working hours and public holidays. Data: https://timezoneboard.com
const rules = require("./data/clock-changes.json"), days = require("./data/public-holidays.json");
const MIN = 6e4, DAY = 864e5, FIRST = Date.UTC(2026, 0, 1), LAST = Date.UTC(2038, 0, 1), own = (o, k) => Object.prototype.hasOwnProperty.call(o, k), cache = new Map();

function zoneOf(name) {
  if (cache.has(name)) return cache.get(name);
  if (!own(rules.zones, name)) throw new RangeError(`unknown time zone: ${name}. Use an IANA name such as Europe/Madrid`);
  const [start, list] = rules.zones[name];
  let before = start;
  const changes = list.map(([at, after]) => { const c = {at: Date.parse(at), before, after}; before = after; return c; });
  const zone = {start, changes};
  cache.set(name, zone);
  return zone;
}
function instant(when = new Date()) {
  const t = when instanceof Date ? when.getTime() : typeof when === "number" ? when : NaN;
  if (Number.isNaN(t)) throw new TypeError("when must be a Date or a number of milliseconds");
  if (t < FIRST || t >= LAST) throw new RangeError("the clock rules cover 2026 to 2037");
  return t;
}
const show = c => ({at: new Date(c.at), before: c.before, after: c.after});
function dayOf(day) {
  const t = typeof day === "string" && /^\d{4}-\d\d-\d\d$/.test(day) ? Date.parse(day) : NaN;
  if (Number.isNaN(t) || new Date(t).toISOString().slice(0, 10) !== day) throw new TypeError("day must be a date such as 2027-03-16");
  return t;
}

/** Every IANA time zone name in the data. */
function timeZones() { return Object.keys(rules.zones); }

/** Minutes from UTC at a moment (now, if left out). */
function utcOffset(zone, when) {
  const t = instant(when), z = zoneOf(zone);
  let offset = z.start;
  for (const c of z.changes) { if (c.at > t) break; offset = c.after; }
  return offset;
}

/** Hours that b is ahead of a. Negative when b is behind. */
function difference(a, b, when) { const t = instant(when); return (utcOffset(b, t) - utcOffset(a, t)) / 60; }

/** When the clocks change in a time zone, with the offset in minutes before and after. */
function clockChanges(zone, year) { return zoneOf(zone).changes.filter(c => year === undefined || new Date(c.at).getUTCFullYear() === year).map(show); }

/** The next clock change after a moment, or null when the zone keeps one time. */
function nextClockChange(zone, when) { const t = instant(when), c = zoneOf(zone).changes.find(x => x.at > t); return c ? show(c) : null; }

/** National public holidays of a country, by its two-letter ISO code. */
function publicHolidays(country, year) {
  const c = String(country).toUpperCase();
  if (!own(days.countries, c)) throw new RangeError(`unknown country: ${country}. Use a two-letter ISO code such as ES`);
  if (year !== undefined && !days.years.includes(year)) throw new RangeError(`holidays cover ${days.years.join(" and ")}`);
  return days.countries[c].filter(x => year === undefined || x[0].startsWith(String(year))).map(x => ({date: x[0], name: x[1], canMove: x.length > 2}));
}

/** True when the day (such as "2027-01-01") is a national public holiday. */
function isHoliday(country, day) { dayOf(day); return publicHolidays(country, +day.slice(0, 4)).some(h => h.date === day); }

function toUtc(zone, day, hour) { const wall = day + hour * 60 * MIN, guess = wall - utcOffset(zone, wall) * MIN; return wall - utcOffset(zone, guess) * MIN; }

/** Hours of the day in a when both places are at work. */
function sharedWorkingHours(a, b, day, {start = 9, end = 18, countries = [], weekend = [0, 6]} = {}) {
  if (!(start >= 0 && start < end && end <= 24)) throw new RangeError("start and end must be hours from 0 to 24, with start before end");
  const d = dayOf(day), off = (t, c) => weekend.includes(new Date(t).getUTCDay()) || (c ? isHoliday(c, new Date(t).toISOString().slice(0, 10)) : false);
  if (off(d, countries[0])) return [];
  const a0 = toUtc(a, d, start), a1 = toUtc(a, d, end), out = [];
  for (const other of [d - DAY, d, d + DAY]) {
    const lo = Math.max(a0, toUtc(b, other, start)), hi = Math.min(a1, toUtc(b, other, end));
    if (lo < hi && !off(other, countries[1])) out.push({start: new Date(lo), end: new Date(hi)});
  }
  return out;
}

module.exports = {clockChanges, difference, isHoliday, nextClockChange, publicHolidays, sharedWorkingHours, timeZones, utcOffset};
