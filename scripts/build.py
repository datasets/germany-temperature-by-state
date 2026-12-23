"""Build Germany's yearly climate figures by state from Deutscher Wetterdienst (DWD) regional averages.

Seven files, one per measure, each with a row per year and a column per state, state group and Germany.
Writes data/climate.csv (one row per region and year) and data/regions.csv (what each region covers).
Standard library only. Run: python3 scripts/build.py
"""
import csv
import datetime
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = "https://opendata.dwd.de/climate_environment/CDC/regional_averages_DE/annual/"
UA = "DataHub (+https://datahub.io)"
# column in climate.csv: (file, first year, lowest and highest plausible value)
MEASURES = {
    "mean_temperature_c": ("air_temperature_mean/regional_averages_tm_year.txt", 1881, 4, 15),
    "rainfall_mm": ("precipitation/regional_averages_rr_year.txt", 1881, 200, 2000),
    "sunshine_hours": ("sunshine_duration/regional_averages_sd_year.txt", 1951, 1000, 2800),
    "hot_days": ("hot_days/regional_averages_txbs_year.txt", 1951, 0, 80),
    "summer_days": ("summer_days/regional_averages_txas_year.txt", 1951, 0, 160),
    "frost_days": ("frost_days/regional_averages_tnas_year.txt", 1951, 5, 220),
    "ice_days": ("ice_days/regional_averages_txcs_year.txt", 1951, 0, 130),
}
# DWD column: (region, type, federal states covered, ISO 3166-2 codes)
REGIONS = {
    "Deutschland": ("Germany", "country", "All 16 states", "DE"),
    "Baden-Wuerttemberg": ("Baden-Württemberg", "state", "Baden-Württemberg", "DE-BW"),
    "Bayern": ("Bavaria", "state", "Bavaria", "DE-BY"),
    "Brandenburg": ("Brandenburg", "state", "Brandenburg", "DE-BB"),
    "Hessen": ("Hesse", "state", "Hesse", "DE-HE"),
    "Niedersachsen": ("Lower Saxony", "state", "Lower Saxony", "DE-NI"),
    "Mecklenburg-Vorpommern": ("Mecklenburg-Vorpommern", "state", "Mecklenburg-Vorpommern", "DE-MV"),
    "Nordrhein-Westfalen": ("North Rhine-Westphalia", "state", "North Rhine-Westphalia", "DE-NW"),
    "Rheinland-Pfalz": ("Rhineland-Palatinate", "state", "Rhineland-Palatinate", "DE-RP"),
    "Saarland": ("Saarland", "state", "Saarland", "DE-SL"),
    "Sachsen": ("Saxony", "state", "Saxony", "DE-SN"),
    "Sachsen-Anhalt": ("Saxony-Anhalt", "state", "Saxony-Anhalt", "DE-ST"),
    "Schleswig-Holstein": ("Schleswig-Holstein", "state", "Schleswig-Holstein", "DE-SH"),
    "Thueringen": ("Thuringia", "state", "Thuringia", "DE-TH"),
    "Brandenburg/Berlin": ("Brandenburg and Berlin", "combined", "Brandenburg; Berlin", "DE-BB; DE-BE"),
    "Niedersachsen/Hamburg/Bremen": ("Lower Saxony, Hamburg and Bremen", "combined",
                                     "Lower Saxony; Hamburg; Bremen", "DE-NI; DE-HH; DE-HB"),
    "Thueringen/Sachsen-Anhalt": ("Thuringia and Saxony-Anhalt", "combined", "Thuringia; Saxony-Anhalt",
                                  "DE-TH; DE-ST"),
}


def fetch(path):
    req = urllib.request.Request(BASE + path, headers={"User-Agent": UA})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read().decode("ascii")
        except urllib.error.HTTPError:
            raise  # a refusal is an answer: do not retry
        except OSError:
            if attempt == 3:
                raise
            time.sleep(5 * (attempt + 1))


def parse(text, first, low, high, name):
    """{(year, DWD region): value as DWD prints it}, complete years only."""
    lines = [l for l in text.splitlines() if l.strip()]
    assert lines[0].startswith("Zeitreihen fuer Gebietsmittel"), lines[0][:80]
    head = [c.strip() for c in lines[1].rstrip(";").split(";")]
    assert head[:2] == ["Jahr", "Jahr"] and set(head[2:]) == set(REGIONS) and len(head) == 19, head
    out, years = {}, []
    for line in lines[2:]:
        cells = [c.strip() for c in line.rstrip(";").split(";")]
        assert len(cells) == 19 and cells[1] == "year", line
        year = int(cells[0])
        if year >= datetime.date.today().year:
            continue  # a year still running is not a year
        years.append(year)
        for region, v in zip(head[2:], cells[2:]):
            assert low <= float(v) <= high, (name, year, region, v)
            out[year, region] = v
        parts = [float(out[year, r]) for r in REGIONS if r != "Deutschland"]
        assert min(parts) <= float(out[year, "Deutschland"]) <= max(parts), (name, year)
        a, b = sorted(float(out[year, r]) for r in ("Thueringen", "Sachsen-Anhalt"))
        assert a - 0.1 <= float(out[year, "Thueringen/Sachsen-Anhalt"]) <= b + 0.1, (name, year)
    assert years == list(range(first, years[-1] + 1)) and years[-1] >= 2025, (name, years[:2], years[-2:])
    return out, years[-1]


def main():
    data, last = {}, {}
    for name, (path, first, low, high) in MEASURES.items():
        data[name], last[name] = parse(fetch(path), first, low, high, name)
    newest = last["mean_temperature_c"]
    assert all(newest - 1 <= y <= newest for y in last.values()), last  # a late file leaves blanks for one year
    rows = []
    for dwd, (region, kind, _, _) in REGIONS.items():
        temp = lambda y: float(data["mean_temperature_c"][y, dwd])
        base = sum(temp(y) for y in range(1961, 1991)) / 30
        for y in range(1881, newest + 1):
            r = {"region": region, "region_type": kind, "year": y,
                 **{m: data[m].get((y, dwd), "") for m in MEASURES}}
            r["temperature_vs_1961_1990_c"] = f"{temp(y) - base:.2f}".replace("-0.00", "0.00")
            if r["hot_days"]:
                assert float(r["hot_days"]) <= float(r["summer_days"]), r
                assert float(r["ice_days"]) <= float(r["frost_days"]), r
            rows.append(r)
    assert len({(r["region"], r["year"]) for r in rows}) == len(rows) >= 2465, len(rows)
    head = ["region", "region_type", "year", "mean_temperature_c", "temperature_vs_1961_1990_c",
            "rainfall_mm", "sunshine_hours", "hot_days", "summer_days", "frost_days", "ice_days"]
    regions = [{"region": n, "region_type": k, "states_covered": s, "iso_codes": c, "dwd_name": d}
               for d, (n, k, s, c) in REGIONS.items()]
    for name, header, table in [("climate", head, rows), ("regions", list(regions[0]), regions)]:
        with open(ROOT / "data" / f"{name}.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=header, lineterminator="\n")
            w.writeheader()
            w.writerows(table)
    print(f"{len(rows)} rows, {len(REGIONS)} regions, 1881-{newest}; last year per file {last}")


if __name__ == "__main__":
    main()
