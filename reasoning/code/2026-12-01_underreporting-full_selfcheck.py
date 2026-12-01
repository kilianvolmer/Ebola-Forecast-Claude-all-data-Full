#!/usr/bin/env python3
# =========================================================================================
# SELF-CHECK for forecasts/underreporting/2026-12-01_full.csv
# Re-reads the emitted CSV from disk (nothing is taken from the model's memory) and validates
# every clause of the output contract.  Exits non-zero on any failure.
# =========================================================================================
import csv
import datetime as dt
import os
import sys

REPO = "/home/user/Ebola-Forecast-Claude-all-data-Full"
CSV_OUT = os.path.join(REPO, "forecasts", "underreporting", "2026-12-01_full.csv")
SRC = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")
FORECAST_DATE = "2026-12-01"
CUTOFF_DATE = "2026-12-01"

HDR_TAIL = ["lo90", "lo80", "lo70", "lo60", "lo50", "lo40", "lo30", "lo20", "lo10",
            "median",
            "hi10", "hi20", "hi30", "hi40", "hi50", "hi60", "hi70", "hi80", "hi90"]
HEADER = ["forecast_date", "anchor_date", "country", "metric", "quantity"] + HDR_TAIL

fails = []


def chk(cond, msg):
    if not cond:
        fails.append(msg)


# ---- anchor derived independently from the series ----------------------------------------
anchor = None
anchor_c = anchor_d = None
for r in csv.DictReader(open(SRC)):
    c = r["national_cumulative_confirmed_cases"].strip()
    k = r["national_cumulative_confirmed_deaths"].strip()
    if (c or k) and r["date"] <= CUTOFF_DATE:
        anchor = r["date"]
        if c:
            anchor_c = int(c)
        if k:
            anchor_d = int(k)
print("series-derived anchor_date=%s  cases=%d  deaths=%d" % (anchor, anchor_c, anchor_d))

raw = open(CSV_OUT).read().splitlines()
chk(raw[0] == ",".join(HEADER), "header mismatch:\n  got %s" % raw[0])
rows = list(csv.DictReader(open(CSV_OUT)))
chk(len(rows) == 6, "expected 6 rows, got %d" % len(rows))

want = {("cases", "reporting_rate"), ("cases", "underreporting_rate"),
        ("cases", "underreporting_factor"), ("deaths", "reporting_rate"),
        ("deaths", "underreporting_rate"), ("deaths", "underreporting_factor")}
got = set()
tab = {}
for r in rows:
    chk(r["forecast_date"] == FORECAST_DATE, "bad forecast_date %s" % r["forecast_date"])
    chk(r["anchor_date"] == anchor, "anchor_date %s != series anchor %s"
        % (r["anchor_date"], anchor))
    chk(r["country"] == "DRC", "country must be DRC")
    chk("horizon" not in r and "days_from_anchor" not in r, "forbidden horizon column")
    key = (r["metric"], r["quantity"])
    got.add(key)
    vals = [r[h] for h in HDR_TAIL]
    tab[key] = vals
    nums = [float(v) for v in vals]
    # decimals
    dec = 3 if r["quantity"] != "underreporting_factor" else 2
    for v in vals:
        chk(len(v.split(".")[1]) == dec,
            "%s %s: '%s' is not to %d dp" % (key[0], key[1], v, dec))
    # monotone ascending
    for i in range(1, len(nums)):
        chk(nums[i - 1] <= nums[i] + 1e-12,
            "%s %s not ascending at index %d (%g > %g)" % (key[0], key[1], i,
                                                           nums[i - 1], nums[i]))
    # ranges
    if r["quantity"] == "reporting_rate":
        for v in nums:
            chk(0.0 < v <= 1.0, "%s reporting_rate %g outside (0,1]" % (key[0], v))
    elif r["quantity"] == "underreporting_rate":
        for v in nums:
            chk(0.0 <= v < 1.0, "%s underreporting_rate %g outside [0,1)" % (key[0], v))
    else:
        for v in nums:
            chk(v >= 1.0, "%s underreporting_factor %g < 1" % (key[0], v))
chk(got == want, "metric x quantity set mismatch: %s" % (got ^ want))

# ---- the three quantities must be the SAME distribution under the monotone transforms -----
# underreporting_rate = 1 - reporting_rate (decreasing -> tails swap)
# underreporting_factor = 1 / reporting_rate (decreasing -> tails swap)
for metric in ("cases", "deaths"):
    rr = [float(v) for v in tab[(metric, "reporting_rate")]]
    ur = [float(v) for v in tab[(metric, "underreporting_rate")]]
    uf = [float(v) for v in tab[(metric, "underreporting_factor")]]
    for i in range(19):
        j = 18 - i
        chk(abs(ur[i] - (1.0 - rr[j])) <= 5e-4,
            "%s: underreporting_rate[%s]=%.3f != 1-reporting_rate[%s]=%.3f"
            % (metric, HDR_TAIL[i], ur[i], HDR_TAIL[j], 1.0 - rr[j]))
        chk(abs(uf[i] - (1.0 / rr[j])) <= 5e-3,
            "%s: underreporting_factor[%s]=%.2f != 1/reporting_rate[%s]=%.4f"
            % (metric, HDR_TAIL[i], uf[i], HDR_TAIL[j], 1.0 / rr[j]))
    # explicit median and 90% bound checks asked for in the contract
    chk(abs(ur[9] - (1.0 - rr[9])) <= 5e-4, "%s median transform" % metric)
    chk(abs(uf[9] - (1.0 / rr[9])) <= 5e-3, "%s median factor transform" % metric)
    chk(abs(ur[0] - (1.0 - rr[18])) <= 5e-4, "%s ur lo90 == 1 - rr hi90" % metric)
    chk(abs(uf[18] - (1.0 / rr[0])) <= 5e-3, "%s uf hi90 == 1 / rr lo90" % metric)

# ---- cases must be worse ascertained than deaths (justified in the reasoning file) --------
rrc = float(tab[("cases", "reporting_rate")][9])
rrd = float(tab[("deaths", "reporting_rate")][9])
chk(rrc < rrd, "case reporting rate should sit below the death reporting rate")

print("\nmedian reporting_rate: cases %.3f (factor %.2f) | deaths %.3f (factor %.2f)"
      % (rrc, 1 / rrc, rrd, 1 / rrd))
print("90%% factor interval: cases [%s, %s] | deaths [%s, %s]"
      % (tab[("cases", "underreporting_factor")][0],
         tab[("cases", "underreporting_factor")][18],
         tab[("deaths", "underreporting_factor")][0],
         tab[("deaths", "underreporting_factor")][18]))
print("implied corrected totals (series anchor / median rate): cases %.0f, deaths %.0f"
      % (anchor_c / rrc, anchor_d / rrd))

if fails:
    print("\nSELF-CHECK FAILED (%d):" % len(fails))
    for m in fails:
        print("  -", m)
    sys.exit(1)
print("\nSELF-CHECK PASSED: 6 rows, exact header, ranges, ordering, transform coherence, "
      "anchor matches the series, no horizon columns.")
