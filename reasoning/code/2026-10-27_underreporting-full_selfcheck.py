#!/usr/bin/env python3
# =========================================================================================
# STANDALONE contract self-check for forecasts/underreporting/2026-10-27_full.csv
#
# Independent of the model script: it re-derives anchor_date from the series itself and
# re-checks every requirement of the task contract against the CSV on disk.
#   run:  /usr/bin/python3 -I reasoning/code/2026-10-27_underreporting-full_selfcheck.py
# =========================================================================================
import csv
import datetime as dt
import os

REPO = "/home/user/Ebola-Forecast-Claude-all-data-Full"
SRC = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")
CSV = os.path.join(REPO, "forecasts", "underreporting", "2026-10-27_full.csv")
FORECAST_DATE = "2026-10-27"
CUTOFF_DATE = dt.date(2026, 10, 27)

TAIL = ["lo90", "lo80", "lo70", "lo60", "lo50", "lo40", "lo30", "lo20", "lo10",
        "median",
        "hi10", "hi20", "hi30", "hi40", "hi50", "hi60", "hi70", "hi80", "hi90"]
HEADER = ["forecast_date", "anchor_date", "country", "metric", "quantity"] + TAIL

fails = []


def chk(cond, msg):
    print(("  PASS  " if cond else "  FAIL  ") + msg)
    if not cond:
        fails.append(msg)


# --- 1. re-derive the anchor from the series, independently of the model script ------------
rows = []
with open(SRC) as fh:
    for r in csv.DictReader(fh):
        c = r["national_cumulative_confirmed_cases"].strip()
        k = r["national_cumulative_confirmed_deaths"].strip()
        if (c or k) and dt.date.fromisoformat(r["date"]) <= CUTOFF_DATE:
            rows.append((r["date"], c, k))
ANCHOR = rows[-1][0]
both = [(d_, int(c), int(k)) for d_, c, k in rows if c and k]
C_T, D_T = both[-1][1], both[-1][2]
mono = all(both[i][1] >= both[i - 1][1] and both[i][2] >= both[i - 1][2]
           for i in range(1, len(both)))
dle = all(k <= c for _, c, k in both)
print("=== re-derived from data/processed/DRC_numerical_data_daily.csv ===")
print("anchor_date = %s ; cumulative confirmed cases %d ; confirmed deaths %d" %
      (ANCHOR, C_T, D_T))
chk(ANCHOR == "2026-10-24", "anchor_date re-derived independently = 2026-10-24")
chk((C_T, D_T) == (9964, 4841), "anchor values re-derived = 9,964 cases / 4,841 deaths")
chk(mono, "both cumulative curves monotone on every usable row")
chk(dle, "deaths <= cases on every usable row")

# --- 2. the CSV contract -------------------------------------------------------------------
print("\n=== contract checks on %s ===" % CSV)
with open(CSV) as fh:
    lines = [ln.rstrip("\n") for ln in fh if ln.strip()]
chk(lines[0] == ",".join(HEADER), "header matches the required contract exactly")
chk(len(lines) - 1 == 6, "exactly 6 data rows (got %d)" % (len(lines) - 1))
chk("horizon" not in lines[0] and "days_from_anchor" not in lines[0],
    "no horizon / days_from_anchor column (present-state nowcast)")

back = list(csv.DictReader(open(CSV)))
chk(all(r["forecast_date"] == FORECAST_DATE for r in back),
    "forecast_date = %s on every row" % FORECAST_DATE)
chk(all(r["anchor_date"] == ANCHOR for r in back),
    "anchor_date = %s on every row" % ANCHOR)
chk(all(r["country"] == "DRC" for r in back), "country = DRC on every row")
chk(sorted({r["metric"] for r in back}) == ["cases", "deaths"],
    "metrics exactly {cases, deaths}")
chk(sorted({r["quantity"] for r in back}) ==
    ["reporting_rate", "underreporting_factor", "underreporting_rate"],
    "quantities exactly {reporting_rate, underreporting_rate, underreporting_factor}")
chk(len({(r["metric"], r["quantity"]) for r in back}) == 6, "one row per metric x quantity")

for r in back:
    v = [float(r[c]) for c in TAIL]
    tag = "%s/%s" % (r["metric"], r["quantity"])
    chk(all(v[i] <= v[i + 1] + 1e-12 for i in range(len(v) - 1)),
        "%-36s ascending lo90 <= ... <= median <= ... <= hi90" % tag)
    if r["quantity"] == "reporting_rate":
        chk(all(0.0 < x <= 1.0 for x in v), "%-36s in (0,1]" % tag)
        chk(all(len(r[c].split(".")[1]) == 3 for c in TAIL), "%-36s 3 dp" % tag)
    elif r["quantity"] == "underreporting_rate":
        chk(all(0.0 <= x < 1.0 for x in v), "%-36s in [0,1)" % tag)
        chk(all(len(r[c].split(".")[1]) == 3 for c in TAIL), "%-36s 3 dp" % tag)
    else:
        chk(all(x >= 1.0 for x in v), "%-36s >= 1" % tag)
        chk(all(len(r[c].split(".")[1]) == 2 for c in TAIL), "%-36s 2 dp" % tag)

# --- 3. the three quantities are ONE distribution under the monotone transforms -------------
byk = {(r["metric"], r["quantity"]): r for r in back}
rev = list(reversed(TAIL))
for metric in ("cases", "deaths"):
    a, b, c3 = (byk[(metric, "reporting_rate")], byk[(metric, "underreporting_rate")],
                byk[(metric, "underreporting_factor")])
    ok_r = ok_f = True
    worst_r = worst_f = 0.0
    for col, rcol in zip(TAIL, rev):
        p = float(a[col])
        dr = abs(float(b[rcol]) - (1.0 - p))
        df = abs(float(c3[rcol]) - (1.0 / p))
        worst_r, worst_f = max(worst_r, dr), max(worst_f, df)
        ok_r = ok_r and dr <= 5e-4
        ok_f = ok_f and df <= 5e-3
    chk(ok_r, "%-7s underreporting_rate[loX]   = 1 - reporting_rate[hiX] "
              "(max dev %.1e)" % (metric, worst_r))
    chk(ok_f, "%-7s underreporting_factor[loX] = 1 / reporting_rate[hiX] "
              "(max dev %.1e)" % (metric, worst_f))
    chk(abs(float(b["median"]) - (1.0 - float(a["median"]))) <= 5e-4,
        "%-7s medians map to medians (rate)" % metric)
    chk(abs(float(c3["median"]) - (1.0 / float(a["median"]))) <= 5e-3,
        "%-7s medians map to medians (factor)" % metric)

mc = float(byk[("cases", "reporting_rate")]["median"])
md = float(byk[("deaths", "reporting_rate")]["median"])
chk(mc < md, "cases under-ascertained more than deaths (rho_C %.3f < rho_D %.3f)" % (mc, md))
chk(1.0 / mc > 1.0 / md, "case factor %.2f > death factor %.2f" % (1.0 / mc, 1.0 / md))

print("\n%s  (%d failure(s))"
      % ("ALL CHECKS PASSED" if not fails else "CHECKS FAILED", len(fails)))
for m in fails:
    print("   - " + m)
