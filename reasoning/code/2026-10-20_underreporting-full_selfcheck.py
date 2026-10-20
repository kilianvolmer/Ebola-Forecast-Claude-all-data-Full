#!/usr/bin/env python3
"""
Standalone contract self-check for forecasts/underreporting/2026-10-20_full.csv.

Independent of the model script: it re-derives anchor_date, the anchor counts and the crude
CFR directly from data/processed/DRC_numerical_data_daily.csv, then validates every item the
task's self-check asks for.  Run:  /usr/bin/python3 -I <this file>
"""
import csv
import datetime as dt
import os

REPO = "/home/user/Ebola-Forecast-Claude-all-data-Full"
SRC = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")
CSV_OUT = os.path.join(REPO, "forecasts", "underreporting", "2026-10-20_full.csv")
FORECAST_DATE = "2026-10-20"
CUTOFF_DATE = dt.date(2026, 10, 20)          # shared issue time 2026-10-20T00:00Z

HDR_TAIL = ["lo90", "lo80", "lo70", "lo60", "lo50", "lo40", "lo30", "lo20", "lo10",
            "median",
            "hi10", "hi20", "hi30", "hi40", "hi50", "hi60", "hi70", "hi80", "hi90"]
HEADER = ["forecast_date", "anchor_date", "country", "metric", "quantity"] + HDR_TAIL

fails = []


def chk(cond, msg):
    print(("  PASS  " if cond else "  FAIL  ") + msg)
    if not cond:
        fails.append(msg)


# ---- re-derive the anchor from the series, independently of the model script --------------
rows = []
with open(SRC) as fh:
    for r in csv.DictReader(fh):
        if r["nom"].strip() != "DRC":
            continue
        day = dt.date.fromisoformat(r["date"])
        if day > CUTOFF_DATE:
            continue
        c = r["national_cumulative_confirmed_cases"].strip()
        k = r["national_cumulative_confirmed_deaths"].strip()
        if not c and not k:
            continue
        rows.append((day, c, k))

ANCHOR = rows[-1][0].isoformat()
both = [(d, int(c), int(k)) for d, c, k in rows if c and k]
C_T, D_T = both[-1][1], both[-1][2]
print("=== standalone self-check, %s ===" % FORECAST_DATE)
print("anchor_date re-derived from the series: %s  (cases %d, deaths %d, crude CFR %.4f)"
      % (ANCHOR, C_T, D_T, D_T / C_T))
chk(ANCHOR == "2026-10-18", "anchor_date = 2026-10-18 (latest series date <= cutoff)")
chk((C_T, D_T) == (9552, 4602), "anchor counts = 9,552 confirmed cases / 4,602 confirmed deaths")
mono = all(both[i][1] >= both[i - 1][1] and both[i][2] >= both[i - 1][2]
           for i in range(1, len(both)))
chk(mono, "both cumulative curves monotone non-decreasing over every usable row")
chk(all(k <= c for _, c, k in both), "deaths <= cases on every usable row")

# ---- validate the emitted CSV -------------------------------------------------------------
with open(CSV_OUT) as fh:
    lines = [ln.rstrip("\n") for ln in fh if ln.strip()]
chk(lines[0] == ",".join(HEADER), "header matches the required contract exactly")
chk(len(lines) - 1 == 6, "exactly 6 data rows (got %d)" % (len(lines) - 1))
chk("horizon" not in lines[0] and "days_from_anchor" not in lines[0],
    "no horizon / days_from_anchor column (present-state nowcast)")

back = list(csv.DictReader(open(CSV_OUT)))
chk(all(r["forecast_date"] == FORECAST_DATE for r in back), "forecast_date on every row")
chk(all(r["anchor_date"] == ANCHOR for r in back), "anchor_date on every row")
chk(all(r["country"] == "DRC" for r in back), "country = DRC on every row")
chk(sorted({r["metric"] for r in back}) == ["cases", "deaths"], "metrics = {cases, deaths}")
chk(sorted({r["quantity"] for r in back}) ==
    ["reporting_rate", "underreporting_factor", "underreporting_rate"],
    "quantities = the three required")
chk(len({(r["metric"], r["quantity"]) for r in back}) == 6, "one row per metric x quantity")

for r in back:
    v = [float(r[c]) for c in HDR_TAIL]
    tag = "%s/%s" % (r["metric"], r["quantity"])
    chk(all(v[i] <= v[i + 1] + 1e-12 for i in range(len(v) - 1)),
        "%-36s ascending lo90 <= ... <= median <= ... <= hi90" % tag)
    if r["quantity"] == "reporting_rate":
        chk(all(0.0 < x <= 1.0 for x in v), "%-36s in (0,1]" % tag)
        chk(all(len(r[c].split(".")[1]) == 3 for c in HDR_TAIL), "%-36s 3 dp" % tag)
    elif r["quantity"] == "underreporting_rate":
        chk(all(0.0 <= x < 1.0 for x in v), "%-36s in [0,1)" % tag)
        chk(all(len(r[c].split(".")[1]) == 3 for c in HDR_TAIL), "%-36s 3 dp" % tag)
    else:
        chk(all(x >= 1.0 for x in v), "%-36s >= 1" % tag)
        chk(all(len(r[c].split(".")[1]) == 2 for c in HDR_TAIL), "%-36s 2 dp" % tag)

byk = {(r["metric"], r["quantity"]): r for r in back}
rev = list(reversed(HDR_TAIL))
for metric in ("cases", "deaths"):
    a = byk[(metric, "reporting_rate")]
    b = byk[(metric, "underreporting_rate")]
    c3 = byk[(metric, "underreporting_factor")]
    ok_r = ok_f = True
    for col, rcol in zip(HDR_TAIL, rev):
        p = float(a[col])
        ok_r = ok_r and abs(float(b[rcol]) - (1.0 - p)) <= 5e-4
        ok_f = ok_f and abs(float(c3[rcol]) - (1.0 / p)) <= 5e-3
    chk(ok_r, "%-7s underreporting_rate   = 1 - reporting_rate on every bound (swapped)"
        % metric)
    chk(ok_f, "%-7s underreporting_factor = 1 / reporting_rate on every bound (swapped)"
        % metric)
    chk(abs(float(b["median"]) - (1.0 - float(a["median"]))) <= 5e-4
        and abs(float(c3["median"]) - (1.0 / float(a["median"]))) <= 5e-3,
        "%-7s medians map to medians" % metric)

mc = float(byk[("cases", "reporting_rate")]["median"])
md = float(byk[("deaths", "reporting_rate")]["median"])
chk(mc < md, "cases under-ascertained more than deaths (rho_C %.3f < rho_D %.3f)" % (mc, md))
chk(1.0 / mc > 1.0 / md, "case factor %.2f > death factor %.2f" % (1.0 / mc, 1.0 / md))

print("\n%s  (%d failure(s))"
      % ("ALL SELF-CHECKS PASSED" if not fails else "SELF-CHECK FAILED", len(fails)))
for m in fails:
    print("   - " + m)
raise SystemExit(1 if fails else 0)
