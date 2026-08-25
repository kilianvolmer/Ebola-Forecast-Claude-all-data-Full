"""
Independent validator for forecasts/numbers/2026-08-25_full.csv.

Re-reads the written CSV and re-derives both anchors from the repository
WITHOUT importing the model script, then runs every self-check listed in
reasoning/2026-08-25_numbers-forecast-full.md section 11.

Run:  python3 reasoning/2026-08-25_numbers-forecast-full_validate.py
"""
import csv, json, re, datetime as dt
from pathlib import Path

ROOT = Path("/home/user/Ebola-Forecast-Claude-all-data-Full")
CSV = ROOT / "forecasts/numbers/2026-08-25_full.csv"
D = dt.date.fromisoformat
FORECAST_DATE = D("2026-08-25")

fails = []
def chk(cond, msg):
    print(("  ok   " if cond else "  FAIL ") + msg)
    if not cond:
        fails.append(msg)

# ------------------------------------------------- re-derive DRC anchor ------
print("A. DRC anchor re-derived from the repository")
spread = json.load(open(ROOT / "data/spread-summaries/spread_summary.json"))
drc = next(r for r in spread if r["location"] == "DRC" and r["location_level"] == "country")
txt = drc["spread_description"]
m = re.search(r"situation report N.0?100 for the reporting day of 22 August 2026(.{0,3000}?)"
              r"national cumulative total reaches ([\d, ]+) confirmed cases and ([\d, ]+) confirmed deaths",
              txt, re.S)
chk(m is not None, "INSP SitRep n.100 (reporting day 22 August 2026) found in spread_summary.json")
anchor_c = int(m.group(2).replace(",", "").replace(" ", ""))
anchor_d = int(m.group(3).replace(",", "").replace(" ", ""))
print(f"       -> INSP n.100, 22 Aug 2026: {anchor_c} confirmed cases / {anchor_d} confirmed deaths")
chk(drc["last_confirmed_case_date"] == "2026-08-22" and drc["status"] == "active",
    f"DRC record: status={drc['status']}, last_confirmed_case_date={drc['last_confirmed_case_date']}")

# corroboration: the delivered CSV carries 2642 (deaths) and 1200 (recovered) for
# 22 Aug in mis-parsed columns, and 5458/2606 for 21 Aug, also transposed.
meta = json.load(open(ROOT / "data/processed/DRC_numerical_data_daily_metadata.json"))
fb = meta["insp_fallback"]
chk(fb["date"] == "2026-08-22" and fb["values"].get("national_cumulative_confirmed_cases") == "2642",
    "metadata insp_fallback for 2026-08-22 carries the mis-parsed value 2642 "
    "(= the sitrep's DEATH total), confirming the CSV grid mis-parse")
chk(fb["post_url"] == "https://insp.cd/sitrep-n0100-mvebdb-22-08-2026/",
    f"sitrep URL {fb['post_url']}")

# the CSV's own last usable case/death pair, for reference
rows_csv = list(csv.DictReader(open(ROOT / "data/processed/DRC_numerical_data_daily.csv")))
last_clean = [r for r in rows_csv
              if r["national_cumulative_confirmed_cases"] and r["national_cumulative_confirmed_deaths"]][-1]
print(f"       (delivered CSV's last row with both columns parsed: {last_clean['date']} "
      f"{last_clean['national_cumulative_confirmed_cases']}/{last_clean['national_cumulative_confirmed_deaths']})")

# --------------------------------------------- re-derive Uganda anchor -------
print("\nB. Uganda anchor re-derived from the repository")
snap = list(csv.DictReader(open(ROOT / "data/processed/uganda/numerical_data_uganda_numerical_values.csv")))[-1]
uga_c, uga_d, uga_date = int(snap["cumulative_confirmed_cases"]), int(snap["cumulative_deaths"]), snap["date"]
print(f"       -> dashboard snapshot {uga_date}: {uga_c} confirmed cases / {uga_d} deaths")
cases = list(csv.DictReader(open(ROOT / "data/processed/uganda/numerical_data_uganda_cases.csv")))
last_new = [r for r in cases if int(r["new_confirmed_cases"]) > 0][-1]["date"]
zeros = sum(1 for r in cases if r["date"] > last_new)
chk(last_new == "2026-06-21", f"last new Ugandan confirmed case {last_new}")
chk(zeros >= 37, f"{zeros} reported days of zero new confirmed cases after it, to {cases[-1]['date']}")
uga_meta = json.load(open(ROOT / "data/processed/uganda/numerical_data_uganda_metadata.json"))
chk(uga_meta["dashboard_as_of_date"] == "2026-07-28",
    f"dashboard as-of {uga_meta['dashboard_as_of_date']} ({uga_meta['dashboard_updated_relative']})")
uga_rec = next(r for r in spread if r["location"] == "Uganda")
chk(uga_rec["status"] == "ended" and uga_rec["last_confirmed_case_date"] == "2026-06-21",
    f"Uganda spread record: {uga_rec['status']}, last case {uga_rec['last_confirmed_case_date']}")

# ------------------------------------------------------------ the CSV -------
print("\nC. Written CSV")
HEADER = ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric",
          "type", "horizon", "horizon_date", "median", "lo50", "hi50", "lo90", "hi90"]
with open(CSV) as f:
    rd = csv.reader(f)
    header = next(rd)
    raw = [r for r in rd]
chk(header == HEADER, "header matches the required column list exactly")
chk(len(raw) == 32, f"{len(raw)} rows (32 expected)")

rows = []
for r in raw:
    rows.append(dict(forecast_date=r[0], anchor_date=r[1], days=int(r[2]), country=r[3],
                     metric=r[4], type=r[5], horizon=r[6], horizon_date=r[7],
                     median=int(r[8]), lo50=int(r[9]), hi50=int(r[10]),
                     lo90=int(r[11]), hi90=int(r[12])))
key = {(r["country"], r["metric"], r["type"], r["horizon"]): r for r in rows}
chk(len(key) == 32, "no duplicate country x metric x type x horizon key")
chk(all(r["forecast_date"] == "2026-08-25" for r in rows), "forecast_date is 2026-08-25 on every row")

# horizons: the next four Sunday week-endings on/after forecast_date
want, h = [], FORECAST_DATE
while len(want) < 4:
    if h.weekday() == 6:
        want.append(h)
    h += dt.timedelta(days=1)
got = sorted({D(r["horizon_date"]) for r in rows})
chk(got == want, f"horizon dates are the next four Sundays: {[str(x) for x in got]}")

anchors = {"DRC": (D("2026-08-22"), anchor_c, anchor_d),
           "Uganda": (D(uga_date), uga_c, uga_d)}
for c, (ad, ac, adth) in anchors.items():
    chk(all(r["anchor_date"] == str(ad) for r in rows if r["country"] == c),
        f"{c} anchor_date == re-derived {ad}")
    chk(all(r["days"] == (D(r["horizon_date"]) - ad).days for r in rows if r["country"] == c),
        f"{c} days_from_anchor == horizon_date - anchor_date on every row")
    chk(sum(1 for r in rows if r["country"] == c) == 16, f"{c} has 16 rows")

print("\nD. Ordering, sign and integrality")
bad = [r for r in rows if not (r["lo90"] <= r["lo50"] <= r["median"] <= r["hi50"] <= r["hi90"])]
chk(not bad, "lo90 <= lo50 <= median <= hi50 <= hi90 on all 32 rows")
neg = [r for r in rows if min(r["lo90"], r["lo50"], r["median"], r["hi50"], r["hi90"]) < 0]
chk(not neg, "all quantiles are non-negative integers")

print("\nE. Interval widths non-decreasing with the horizon")
for c in ("DRC", "Uganda"):
    for metric in ("cases", "deaths"):
        for typ in ("new", "cumulative"):
            for lo, hi, tag in (("lo90", "hi90", "90%"), ("lo50", "hi50", "50%")):
                w = [key[(c, metric, typ, f"+{b+1}")][hi] - key[(c, metric, typ, f"+{b+1}")][lo]
                     for b in range(4)]
                chk(all(x <= y for x, y in zip(w, w[1:])),
                    f"{c:6s} {metric:6s} {typ:10s} {tag} widths {w}")

print("\nF. Cumulative consistency")
for c, (ad, ac, adth) in anchors.items():
    for metric, a in (("cases", ac), ("deaths", adth)):
        run = a
        for b in range(4):
            run += key[(c, metric, "new", f"+{b+1}")]["median"]
            cum = key[(c, metric, "cumulative", f"+{b+1}")]
            chk(cum["median"] == run,
                f"{c:6s} {metric:6s} cumulative median at +{b+1} = anchor + sum(new medians) = {run}")
            chk(min(cum["lo90"], cum["lo50"], cum["median"], cum["hi50"], cum["hi90"]) >= a,
                f"{c:6s} {metric:6s} cumulative +{b+1}: every quantile >= anchor {a}")

print("\nG. Implied CFR from the written integers")
print("   (corner ratios deliberately mix the case and death extremes of DIFFERENT paths,")
print("    so they bracket the path-consistent band reported in the write-up, 47.4%-53.0%)")
for b in range(4):
    cc = key[("DRC", "cases", "cumulative", f"+{b+1}")]
    cd = key[("DRC", "deaths", "cumulative", f"+{b+1}")]
    med = cd["median"] / cc["median"]
    lo = cd["lo90"] / cc["hi90"]
    hi = cd["hi90"] / cc["lo90"]
    marg = ((cd["median"] - anchor_d) / (cc["median"] - anchor_c))
    chk(0.44 <= med <= 0.55 and 0.45 <= marg <= 0.65,
        f"+{b+1} cumulative CFR median {med:.1%} (corner bracket {lo:.1%}-{hi:.1%}); "
        f"marginal deaths/case since anchor {marg:.3f}")
chk(anchor_d / anchor_c > 0.45, f"anchor cumulative CFR {anchor_d/anchor_c:.2%}")

print("\nH. Uganda upside is not collapsed to zero")
for b in range(4):
    chk(key[("Uganda", "cases", "new", f"+{b+1}")]["hi90"] >= 1
        and key[("Uganda", "deaths", "new", f"+{b+1}")]["hi90"] >= 1,
        f"+{b+1} Uganda new-case hi90 = {key[('Uganda','cases','new',f'+{b+1}')]['hi90']}, "
        f"new-death hi90 = {key[('Uganda','deaths','new',f'+{b+1}')]['hi90']}")

print("\n" + ("VALIDATION PASS" if not fails else f"VALIDATION FAIL ({len(fails)} checks)"))
for f_ in fails:
    print("  -", f_)
