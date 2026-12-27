"""Makes the data files of both packages from the data of the site.
   Usage: python3 build.py <clock-changes.json of the site> <holidays.json> <version>"""
import csv, json, re, shutil, sys
from pathlib import Path
HERE = Path(__file__).parent
clock, hol, version = json.loads(Path(sys.argv[1]).read_text("utf8")), json.loads(Path(sys.argv[2]).read_text("utf8")), sys.argv[3]
minutes = lambda s: (-1 if s[0] == "-" else 1) * (int(s[1:3]) * 60 + int(s[4:6]))
zones = {z: [minutes(v["utc_offset_on_2026_01_01"]), [[c["at"], minutes(c["utc_offset"])] for c in v["changes"]]] for z, v in sorted(clock["zones"].items())}
if len(zones) < 400 or len(hol["days"]) < 240: sys.exit("STOPPED: too few zones or countries")
rules = {"version": clock["source_version"], "from": "2026-01-01", "until": "2037-12-31", "zones": zones}
days = {"updated": hol["made"], "years": hol["years"], "countries": hol["days"]}
for name, d in (("clock-changes.json", rules), ("public-holidays.json", days)):
    text = json.dumps(d, ensure_ascii=False, separators=(",", ":")) + "\n"
    for to in ("data", "python/src/timezoneboard/data", "js/data"): (HERE / to / name).write_text(text, "utf8")
sign = lambda m: f"{'-' if m < 0 else '+'}{abs(m) // 60:02}:{abs(m) % 60:02}"
with open(HERE / "data/clock-changes.csv", "w", newline="", encoding="utf8") as f:
    w = csv.writer(f, lineterminator="\n"); w.writerow(["time_zone", "changes_at_utc", "utc_offset_before", "utc_offset_after"])
    for z, (off, ch) in zones.items():
        for at, new in ch: w.writerow([z, at, sign(off), sign(new)]); off = new
with open(HERE / "data/public-holidays.csv", "w", newline="", encoding="utf8") as f:
    w = csv.writer(f, lineterminator="\n"); w.writerow(["country", "date", "holiday", "date_can_move"])
    for c, l in days["countries"].items():
        for x in l: w.writerow([c, x[0], x[1], "yes" if len(x) > 2 else "no"])
def put(file, pattern, new):
    p = HERE / file; s, n = re.subn(pattern, new, p.read_text("utf8"), count=1, flags=re.M)
    if n != 1: sys.exit(f"STOPPED: no version in {file}")
    p.write_text(s, "utf8")
put("python/pyproject.toml", r'^version = ".*"', f'version = "{version}"')
put("js/package.json", r'"version": ".*?"', f'"version": "{version}"')
for f in ("README.md", "python/README.md", "js/README.md"):
    p = HERE / f; s = re.sub(r"IANA \d{4}[a-z]+", rules["version"], p.read_text("utf8")); s = re.sub(r"\d+ time zones", f"{len(zones)} time zones", s); p.write_text(re.sub(r"for \d{4} and \d{4}", "for {} and {}".format(*days["years"]), s), "utf8")
for to in ("python", "js"):
    for f in ("LICENSE", "THIRD-PARTY-LICENSES"): shutil.copy(HERE / f, HERE / to / f)
print(f"{version}: {len(zones)} time zones ({rules['version']}), {len(days['countries'])} countries, {sum(map(len, days['countries'].values()))} holidays")
