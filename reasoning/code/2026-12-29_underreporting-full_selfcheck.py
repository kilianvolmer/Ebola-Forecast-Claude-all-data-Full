#!/usr/bin/env python3
# =========================================================================================
# SELF-CHECK for forecasts/underreporting/2026-12-29_full.csv.
# Re-reads the CSV FROM DISK and re-derives the anchor FROM THE SERIES: nothing is taken on
# trust from the model run.  Every check is an assertion; the script prints a count.
# =========================================================================================
import csv
import datetime as dt
import json
import os

REPO = "/home/user/Ebola-Forecast-Claude-all-data-Full"
CSV_PATH = os.path.join(REPO, "forecasts", "underreporting", "2026-12-29_full.csv")
PREV_CSV = os.path.join(REPO, "forecasts", "underreporting", "2026-12-22_full.csv")
SRC = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")
DIAG = os.path.join(REPO, "reasoning", "code",
                    "2026-12-29_underreporting-full_diagnostics.json")
SENS = os.path.join(REPO, "reasoning", "code",
                    "2026-12-29_underreporting-full_sensitivity.json")
CUTOFF = "2026-12-29T01:14:00Z"
FORECAST_DATE = "2026-12-29"

HDR = ["forecast_date", "anchor_date", "country", "metric", "quantity",
       "lo90", "lo80", "lo70", "lo60", "lo50", "lo40", "lo30", "lo20", "lo10",
       "median", "hi10", "hi20", "hi30", "hi40", "hi50", "hi60", "hi70", "hi80", "hi90"]
n = 0


def chk(cond, msg):
    global n
    assert cond, "FAILED: " + msg
    n += 1


# --- re-derive the anchor from the series -------------------------------------------------
cut = dt.date.fromisoformat(CUTOFF[:10])
rows = list(csv.DictReader(open(SRC)))
cands = [r for r in rows
         if dt.date.fromisoformat(r["date"]) <= cut
         and (r["national_cumulative_confirmed_cases"].strip()
              or r["national_cumulative_confirmed_deaths"].strip())]
anchor_row = cands[-1]
ANCHOR = anchor_row["date"]
C_T = int(anchor_row["national_cumulative_confirmed_cases"])
D_T = int(anchor_row["national_cumulative_confirmed_deaths"])
chk(ANCHOR == "2026-12-25", "anchor re-derived from the series is 2026-12-25")
chk((C_T, D_T) == (14001, 7066), "anchor counts re-derived from the series")
chk(rows[-2]["date"] == "2026-12-26"
    and rows[-2]["national_cumulative_confirmed_cases"].strip() == ""
    and rows[-2]["national_cumulative_confirmed_deaths"].strip() == "",
    "the 2026-12-26 series row carries no cumulative confirmed case/death figure")
chk(rows[-1]["date"] == "2026-12-27"
    and rows[-1]["national_cumulative_confirmed_cases"].strip() == ""
    and rows[-1]["national_cumulative_confirmed_deaths"].strip() == "",
    "the final series row carries no cumulative confirmed case/death figure")
# monotone, deaths never above cases, over every usable row
pc = pk = -1
for r in rows:
    c, k = (r["national_cumulative_confirmed_cases"].strip(),
            r["national_cumulative_confirmed_deaths"].strip())
    if not c or not k:
        continue
    chk(int(c) >= pc and int(k) >= pk and int(k) <= int(c),
        "series monotone and deaths<=cases at " + r["date"])
    pc, pk = int(c), int(k)

# --- header, shape, dtypes ----------------------------------------------------------------
raw = open(CSV_PATH).read().splitlines()
hdr = raw[0].split(",")
chk(hdr == HDR, "header matches the contract exactly")
chk(open(PREV_CSV).read().splitlines()[0].split(",") == HDR,
    "header is byte-identical to the previous round's")
chk("horizon" not in hdr and "days_from_anchor" not in hdr, "no horizon columns")
body = [r.split(",") for r in raw[1:] if r.strip()]
chk(len(body) == 6, "exactly 6 data rows")
for r in body:
    chk(len(r) == 24, "24 fields per row")
    chk(r[0] == FORECAST_DATE, "forecast_date on every row")
    chk(r[1] == ANCHOR, "anchor_date equals the series-derived anchor on every row")
    chk(r[2] == "DRC", "country = DRC on every row")
chk(sorted(set(r[3] for r in body)) == ["cases", "deaths"], "metrics are cases and deaths")
chk(sorted(set(r[4] for r in body))
    == ["reporting_rate", "underreporting_factor", "underreporting_rate"],
    "the three quantities are present")
for m in ("cases", "deaths"):
    chk(len([r for r in body if r[3] == m]) == 3, "three rows for " + m)

tab = {(r[3], r[4]): [float(x) for x in r[5:]] for r in body}
raw_tab = {(r[3], r[4]): r[5:] for r in body}

for (m, q), vals in tab.items():
    for a, b in zip(vals, vals[1:]):
        chk(a <= b + 1e-12, "ascending lo90..hi90 in %s/%s" % (m, q))
    if q == "reporting_rate":
        for v in vals:
            chk(0.0 < v <= 1.0, "reporting_rate in (0,1] for " + m)
    elif q == "underreporting_rate":
        for v in vals:
            chk(0.0 <= v < 1.0, "underreporting_rate in [0,1) for " + m)
    else:
        for v in vals:
            chk(v >= 1.0, "underreporting_factor >= 1 for " + m)
    nd = 2 if q == "underreporting_factor" else 3
    for s in raw_tab[(m, q)]:
        chk(len(s.split(".")[1]) == nd, "%s printed to %d dp in %s" % (q, nd, m))

# --- the three quantities are ONE distribution under the monotone transforms --------------
for m in ("cases", "deaths"):
    rr = tab[(m, "reporting_rate")]
    ur = tab[(m, "underreporting_rate")]
    uf = tab[(m, "underreporting_factor")]
    for i in range(19):
        chk(abs(ur[i] - (1.0 - rr[18 - i])) <= 5e-4,
            "underreporting_rate[%d] = 1 - reporting_rate[%d] for %s" % (i, 18 - i, m))
        chk(abs(uf[i] - (1.0 / rr[18 - i])) <= 5e-3,
            "underreporting_factor[%d] = 1/reporting_rate[%d] for %s" % (i, 18 - i, m))
    chk(abs(ur[9] - (1.0 - rr[9])) <= 5e-4, "median maps to median (rate) for " + m)
    chk(abs(uf[9] - (1.0 / rr[9])) <= 5e-3, "median maps to median (factor) for " + m)

# --- case/death ordering, consistent with the mechanism -----------------------------------
chk(tab[("cases", "reporting_rate")][9] < tab[("deaths", "reporting_rate")][9],
    "cases are LESS completely ascertained than deaths (median)")
chk(tab[("cases", "underreporting_factor")][9] > tab[("deaths", "underreporting_factor")][9],
    "the case factor exceeds the death factor (median)")

# --- every CSV value is the model's own posterior quantile --------------------------------
d = json.load(open(DIAG))
chk(d["anchor_date"] == ANCHOR and d["anchor_cases"] == C_T and d["anchor_deaths"] == D_T,
    "the diagnostics agree with the series-derived anchor")
chk(d["cutoff"] == CUTOFF, "the diagnostics carry the contract cutoff")
for m, key in (("cases", "rho_C_quantiles"), ("deaths", "rho_D_quantiles")):
    post = d["posterior"][key]
    chk(len(post) == 19, "19 stored posterior quantiles for " + m)
    for i, v in enumerate(post):
        chk(abs(round(v, 3) - tab[(m, "reporting_rate")][i]) < 1e-9,
            "CSV reporting_rate[%d] is the rounded posterior quantile for %s" % (i, m))

# --- the implied corrected totals quoted in the reasoning file ----------------------------
chk(abs(C_T / tab[("cases", "reporting_rate")][9] - d["implied"]["cases"]) < 60,
    "implied corrected cases reproduce from the CSV median")
chk(abs((D_T / d["priors"]["harm_D"][0]) / tab[("deaths", "reporting_rate")][9]
        - d["implied"]["deaths_ever_reported"]) < 30,
    "implied corrected deaths reproduce from the CSV median")

# --- the sensitivity BASE row reproduces the published medians ----------------------------
s = json.load(open(SENS))
base = [r for r in s["rows"] if r["variant"].startswith("BASE")][0]
chk(abs(base["case_factor"] - tab[("cases", "underreporting_factor")][9]) <= 0.02,
    "the 120k sensitivity BASE reproduces the published case factor")
chk(abs(base["death_factor"] - tab[("deaths", "underreporting_factor")][9]) <= 0.02,
    "the 120k sensitivity BASE reproduces the published death factor")

print("self-check PASSED: %d assertions" % n)
print("  anchor %s  (%d confirmed cases / %d confirmed deaths), re-derived from the series"
      % (ANCHOR, C_T, D_T))
for m in ("cases", "deaths"):
    rr = tab[(m, "reporting_rate")]
    ur = tab[(m, "underreporting_rate")]
    uf = tab[(m, "underreporting_factor")]
    print("  %-6s reporting rate %.3f [%.3f, %.3f] | underreporting rate %.3f [%.3f, %.3f]"
          " | factor x%.2f [%.2f, %.2f]"
          % (m, rr[9], rr[0], rr[18], ur[9], ur[0], ur[18], uf[9], uf[0], uf[18]))
