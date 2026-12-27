"""Checks the Python package against the newest IANA rules, and the JavaScript package against the Python one.
   Usage: PYTHONTZPATH=<folder with the newest zoneinfo> python3 tests/test.py"""
import json, random, subprocess, sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo
import timezoneboard as t
U = timezone.utc; random.seed(7); bad = []; Z = t.time_zones()
def ok(c, *m):
    if not c: bad.append(m)
A = datetime(2026, 1, 1, tzinfo=U)
for z in Z:
    zi = ZoneInfo(z); moments = [A + timedelta(minutes=random.randrange(12 * 365 * 1440)) for _ in range(60)]
    for c in t.clock_changes(z): moments += [c.at - timedelta(minutes=1), c.at]
    for m in moments: ok(t.utc_offset(z, m) == m.astimezone(zi).utcoffset().total_seconds() / 60, "offset", z, m)
def slow(a, b, d, s, e, cc):  # the same question, minute by quarter hour, with the zoneinfo of Python
    za, zb = ZoneInfo(a), ZoneInfo(b); w = lambda x, c: x.weekday() < 5 and not (c and t.is_holiday(c, x.date())) and s * 60 <= x.hour * 60 + x.minute < e * 60
    m = datetime(d.year, d.month, d.day, tzinfo=U) - timedelta(hours=15); n = 0
    for i in range(54 * 4):
        x = m + timedelta(minutes=15 * i); p = x.astimezone(za)
        n += p.date() == d and w(p, cc[0]) and w(x.astimezone(zb), cc[1])
    return n * 15
cases = []
for _ in range(700):
    a, b = random.sample(Z, 2); d = date(2026, 1, 3) + timedelta(days=random.randrange(720)); cc = random.choice([(None, None), ("ES", "US"), ("IN", None)])
    got = t.shared_working_hours(a, b, d, countries=cc); mins = sum((y - x).total_seconds() / 60 for x, y in got)
    ok(mins == slow(a, b, d, 9, 18, cc), "shared", a, b, d, cc, mins); cases.append([a, b, str(d), cc, [[x.isoformat(), y.isoformat()] for x, y in got]])
D = json.loads(Path(__file__).parent.parent.joinpath("data/public-holidays.json").read_text("utf8"))["countries"]
for f, a in ((t.utc_offset, ("Mars/Base",)), (t.public_holidays, ("XX",)), (t.public_holidays, ("ES", 2030)), (t.utc_offset, ("UTC", datetime(2027, 1, 1))), (t.utc_offset, ("UTC", datetime(2040, 1, 1, tzinfo=U)))):
    try: f(*a); ok(False, "no error", f.__name__, a)
    except ValueError: pass
noon = datetime(2027, 3, 16, 12, tzinfo=U)
ok(t.difference("Europe/Madrid", "America/New_York", noon) == -5, "readme"); ok(str(t.next_clock_change("Europe/Madrid", noon).at) == "2027-03-28 01:00:00+00:00", "readme"); ok(t.next_clock_change("Asia/Tokyo", noon) is None, "tokyo")
ok(str(t.shared_working_hours("Europe/Madrid", "America/New_York", date(2027, 3, 16), countries=("ES", "US"))[0][1]) == "2027-03-16 17:00:00+00:00", "readme"); ok(t.is_holiday("ES", date(2027, 1, 6)) and t.public_holidays("ES", 2027)[0].name == "New Year's Day", "readme")
offs = [[z, int((A + timedelta(hours=h)).timestamp() * 1000), t.utc_offset(z, A + timedelta(hours=h))] for z in Z for h in random.sample(range(12 * 8760), 20)]
js = """import * as t from "timezoneboard";import {createRequire} from "module";const c=JSON.parse(await new Promise(r=>{let s="";process.stdin.on("data",d=>s+=d).on("end",()=>r(s))}));let bad=0;
for(const [z,m,o] of c.offs)if(t.utcOffset(z,m)!==o)bad++;
for(const [a,b,d,cc,w] of c.cases){const g=t.sharedWorkingHours(a,b,d,{countries:cc}).map(x=>[+x.start,+x.end]);if(JSON.stringify(g)!==JSON.stringify(w.map(x=>x.map(Date.parse))))bad++}
for(const [k,l] of Object.entries(c.days))if(JSON.stringify(t.publicHolidays(k).map(h=>[h.date,h.name]))!==JSON.stringify(l.map(x=>x.slice(0,2))))bad++;
for(const f of [()=>t.utcOffset("Mars/Base"),()=>t.utcOffset("constructor"),()=>t.publicHolidays("XX"),()=>t.isHoliday("ES","2027-02-30"),()=>t.utcOffset("UTC","2027")])try{f();bad++}catch{}
if(createRequire(import.meta.url)("timezoneboard").difference("Europe/Madrid","America/New_York",new Date("2027-03-16T12:00:00Z"))!==-5)bad++;console.log(bad)"""
r = subprocess.run(["node", "--input-type=module", "-e", js], input=json.dumps({"offs": offs, "cases": cases, "days": D}), capture_output=True, text=True, cwd=sys.argv[1] if len(sys.argv) > 1 else ".")
ok(r.stdout.strip() == "0", "javascript", r.stdout, r.stderr[-400:])
print(f"{len(Z)} zones, {len(cases)} working hour cases, {len(D)} countries, bad {len(bad)}", bad[:5]); sys.exit(bool(bad))
