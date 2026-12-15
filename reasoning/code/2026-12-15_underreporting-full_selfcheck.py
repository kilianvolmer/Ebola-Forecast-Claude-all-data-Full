#!/usr/bin/env python3
# =========================================================================================
# SELF-CHECK for forecasts/underreporting/2026-12-15_full.csv
# Re-reads the CSV FROM DISK, re-derives the anchor FROM THE SERIES, and validates every
# contract rule independently of the model script.
# =========================================================================================
import csv
import datetime as dt
import os

REPO = "/home/user/Ebola-Forecast-Claude-all-data-Full"
CSV_PATH = os.path.join(REPO, "forecasts", "underreporting", "2026-12-15_full.csv")
PREV_PATH = os.path.join(REPO, "forecasts", "underreporting", "2026-12-08_full.csv")
SRC = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")
CUTOFF_DATE = dt.date(2026, 12, 15)
FORECAST_DATE = "2026-12-15"

HDR = ["forecast_date", "anchor_date", "country", "metric", "quantity",
       "lo90", "lo80", "lo70", "lo60", "lo50", "lo40", "lo30", "lo20", "lo10",
       "median",
       "hi10", "hi20", "hi30", "hi40", "hi50", "hi60", "hi70", "hi80", "hi90"]

ok = []


def check(cond, msg):
    assert cond, "FAILED: " + msg
    ok.append(msg)


# --- re-derive the anchor from the series, independently -----------------------------------
anchor = None
anchor_vals = None
with open(SRC) as fh:
    for r in csv.DictReader(fh):
        c = r["national_cumulative_confirmed_cases"].strip()
        k = r["national_cumulative_confirmed_deaths"].strip()
        if not c and not k:
            continue
        if dt.date.fromisoformat(r["date"]) <= CUTOFF_DATE:
            anchor = r["date"]
            anchor_vals = (c, k)
check(anchor == "2026-12-12", "anchor re-derived from the series = 2026-12-12 (%s)" % anchor)
check(anchor_vals == ("13210", "6598"),
      "anchor values re-derived from the series = 13,210 cases / 6,598 deaths")

# --- read the CSV from disk ----------------------------------------------------------------
with open(CSV_PATH) as fh:
    rdr = list(csv.reader(fh))
hdr, body = rdr[0], rdr[1:]
check(hdr == HDR, "header matches the contract exactly")
check("horizon" not in hdr and "days_from_anchor" not in hdr,
      "no horizon / days_from_anchor column (present-state nowcast)")
check(len(body) == 6, "exactly 6 rows")

with open(PREV_PATH) as fh:
    prev_hdr = next(csv.reader(fh))
check(prev_hdr == hdr, "header is byte-identical to the previous round's CSV")

tab = {}
for r in body:
    check(r[0] == FORECAST_DATE, "forecast_date = %s on every row" % FORECAST_DATE)
    check(r[1] == anchor, "anchor_date = the series-derived anchor on every row")
    check(r[2] == "DRC", "country = DRC on every row")
    check(r[3] in ("cases", "deaths"), "metric in {cases, deaths}")
    check(r[4] in ("reporting_rate", "underreporting_rate", "underreporting_factor"),
          "quantity in the three allowed values")
    tab[(r[3], r[4])] = [float(x) for x in r[5:]]
check(len(tab) == 6, "6 distinct metric x quantity combinations")

for (m, q), v in sorted(tab.items()):
    for a, b in zip(v, v[1:]):
        check(a <= b + 1e-12, "ascending lo90..hi90 for %s/%s" % (m, q))
    if q == "reporting_rate":
        check(all(0.0 < x <= 1.0 for x in v), "reporting_rate in (0,1] for %s" % m)
    elif q == "underreporting_rate":
        check(all(0.0 <= x < 1.0 for x in v), "underreporting_rate in [0,1) for %s" % m)
    else:
        check(all(x >= 1.0 for x in v), "underreporting_factor >= 1 for %s" % m)

# --- decimal places -------------------------------------------------------------------------
for r in body:
    nd = 3 if r[4] != "underreporting_factor" else 2
    for x in r[5:]:
        check(len(x.split(".")[1]) == nd,
              "%s printed to %d dp" % (r[4], nd))

# --- the three quantities are ONE distribution under the stated monotone transforms ----------
for m in ("cases", "deaths"):
    rr = tab[(m, "reporting_rate")]
    ur = tab[(m, "underreporting_rate")]
    uf = tab[(m, "underreporting_factor")]
    for i in range(19):
        j = 18 - i
        check(abs(ur[i] - (1.0 - rr[j])) < 5e-4,
              "%s: underreporting_rate[%d] = 1 - reporting_rate[%d]" % (m, i, j))
        check(abs(uf[i] - (1.0 / rr[j])) < 5e-3,
              "%s: underreporting_factor[%d] = 1 / reporting_rate[%d]" % (m, i, j))

# --- the case/death difference is in the expected direction ----------------------------------
check(tab[("cases", "reporting_rate")][9] < tab[("deaths", "reporting_rate")][9],
      "cases are less completely reported than deaths (rho_C < rho_D at the median)")
check(tab[("cases", "underreporting_factor")][9] > tab[("deaths", "underreporting_factor")][9],
      "the case underreporting factor exceeds the death one at the median")

print("SELF-CHECK PASSED -- %d assertions" % len(ok))
for m in ("cases", "deaths"):
    print("  %-6s reporting_rate %.3f [%.3f, %.3f]   factor x%.2f [%.2f, %.2f]"
          % (m, tab[(m, "reporting_rate")][9], tab[(m, "reporting_rate")][0],
             tab[(m, "reporting_rate")][18], tab[(m, "underreporting_factor")][9],
             tab[(m, "underreporting_factor")][0], tab[(m, "underreporting_factor")][18]))
