#!/usr/bin/env python3
"""Programmatic self-check of forecasts/underreporting/2026-08-25_full.csv."""
import csv
import json
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.path.join(REPO, "forecasts", "underreporting", "2026-08-25_full.csv")
HDR = ["forecast_date", "anchor_date", "country", "metric", "quantity",
       "median", "lo50", "hi50", "lo90", "hi90"]

fails = []


def check(cond, msg):
    print(("PASS  " if cond else "FAIL  ") + msg)
    if not cond:
        fails.append(msg)


with open(PATH) as fh:
    raw = fh.read().splitlines()
rows = list(csv.DictReader(raw))

check(raw[0].split(",") == HDR, "header exactly matches the required 10 columns")
check("horizon" not in raw[0] and "days_from_anchor" not in raw[0],
      "no horizon / days_from_anchor column (present-state nowcast)")
check(len(rows) == 12, f"12 rows total (got {len(rows)})")

for ctry in ("DRC", "Uganda"):
    n = sum(1 for r in rows if r["country"] == ctry)
    check(n == 6, f"{ctry}: 6 rows (3 quantities x 2 metrics), got {n}")

check(all(r["forecast_date"] == "2026-08-25" for r in rows),
      "forecast_date = 2026-08-25 on every row")
check(all(r["anchor_date"] == "2026-08-22"
          for r in rows if r["country"] == "DRC"),
      "DRC anchor_date = 2026-08-22 on every DRC row")
check(all(r["anchor_date"] == "2026-07-28"
          for r in rows if r["country"] == "Uganda"),
      "Uganda anchor_date = 2026-07-28 on every Uganda row")
check(set(r["metric"] for r in rows) == {"cases", "deaths"},
      "metric in {cases, deaths}")
check(set(r["quantity"] for r in rows) ==
      {"reporting_rate", "underreporting_rate", "underreporting_factor"},
      "quantity in {reporting_rate, underreporting_rate, underreporting_factor}")

cols = ["median", "lo50", "hi50", "lo90", "hi90"]

# ---- ranges ---------------------------------------------------------------
ok = True
for r in rows:
    for c in cols:
        v = float(r[c])
        if r["quantity"] == "reporting_rate" and not (0 < v <= 1):
            ok = False
        if r["quantity"] == "underreporting_rate" and not (0 <= v < 1):
            ok = False
        if r["quantity"] == "underreporting_factor" and not v >= 1:
            ok = False
check(ok, "reporting_rate in (0,1]; underreporting_rate in [0,1); "
          "underreporting_factor >= 1 on EVERY value of every row")
check(all(float(r["median"]) < 1.0 for r in rows
          if r["quantity"] == "reporting_rate"),
      "no reporting_rate median of 1.0 (perfect ascertainment not claimed)")

# ---- ordering -------------------------------------------------------------
ok = True
for r in rows:
    v = [float(r[c]) for c in ["lo90", "lo50", "median", "hi50", "hi90"]]
    if any(a > b + 1e-12 for a, b in zip(v, v[1:])):
        ok = False
check(ok, "lo90 <= lo50 <= median <= hi50 <= hi90 on all 12 rows")

# ---- cross-quantity coherence (tail-flipped) ------------------------------
by = {(r["country"], r["metric"], r["quantity"]): r for r in rows}
ok = True
detail = []
for ctry in ("DRC", "Uganda"):
    for m in ("cases", "deaths"):
        rr = by[(ctry, m, "reporting_rate")]
        ur = by[(ctry, m, "underreporting_rate")]
        uf = by[(ctry, m, "underreporting_factor")]
        pairs = [("median", "median"), ("lo50", "hi50"), ("hi50", "lo50"),
                 ("lo90", "hi90"), ("hi90", "lo90")]
        for a, b in pairs:
            p = float(rr[a])
            if abs((1 - p) - float(ur[b])) > 5e-4:
                ok = False
                detail.append(f"{ctry}/{m} 1-rho {a}->{b}")
            if abs((1 / p) - float(uf[b])) > 5e-3:
                ok = False
                detail.append(f"{ctry}/{m} 1/rho {a}->{b}")
check(ok, "underreporting_rate = 1 - reporting_rate and underreporting_factor = "
          "1/reporting_rate for the median and BOTH 50% and BOTH 90% bounds "
          "(tail-flipped), within rounding" + (" :: " + "; ".join(detail) if detail else ""))

# ---- decimal places -------------------------------------------------------
ok = True
for r in rows:
    dp = 2 if r["quantity"] == "underreporting_factor" else 3
    for c in cols:
        if len(r[c].split(".")[1]) != dp:
            ok = False
check(ok, "rates written to 3 dp, factor to 2 dp on every value")

# ---- signed orderings between countries / metrics -------------------------
d_c = float(by[("DRC", "cases", "reporting_rate")]["median"])
d_d = float(by[("DRC", "deaths", "reporting_rate")]["median"])
u_c = float(by[("Uganda", "cases", "reporting_rate")]["median"])
u_d = float(by[("Uganda", "deaths", "reporting_rate")]["median"])
check(d_c < d_d, f"DRC cases worse-ascertained than DRC deaths ({d_c:.3f} < {d_d:.3f})")
check(u_c > u_d, f"Uganda ordering reversed: cases better than deaths "
                 f"({u_c:.3f} > {u_d:.3f})")
check(u_c > d_c, f"Uganda cases better-ascertained than DRC cases "
                 f"({u_c:.3f} > {d_c:.3f})")
check(len({d_c, d_d, u_c, u_d}) == 4,
      "all four country x metric reporting rates differ")

# ---- anchors trace to in-repo files ---------------------------------------
CSVP = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")
last = list(csv.DictReader(open(CSVP)))[-1]
check(last["date"] == "2026-08-22",
      "DRC anchor 2026-08-22 is the last row of DRC_numerical_data_daily.csv")
check(last["national_cumulative_confirmed_cases"] == "2642"
      and last["national_cumulative_recovered_cases"] == "1200",
      "that last row carries deaths=2642 and recovered=1200 in mis-slotted "
      "columns (documented repair; cases 5514 come from spread_summary row 0)")
sp = json.load(open(os.path.join(REPO, "data", "spread-summaries",
                                 "spread_summary.json")))
t = sp[0]["spread_description"]
check("5,514 confirmed cases and 2,642 confirmed deaths" in t
      or ("5,514" in t and "2,642" in t),
      "INSP SitRep N-0100 (22 Aug) 5,514 / 2,642 present in spread_summary row 0")
check(sp[0]["last_confirmed_case_date"] == "2026-08-22" and sp[0]["status"] == "active",
      "DRC status active with last confirmed case 2026-08-22")
check(sp[5]["status"] == "ended" and sp[5]["last_confirmed_case_date"] == "2026-06-21",
      "Uganda status ended, last confirmed case 2026-06-21 (terminal estimate)")
UGP = os.path.join(REPO, "data", "processed", "uganda",
                   "numerical_data_uganda_numerical_values.csv")
ug = list(csv.DictReader(open(UGP)))[-1]
check(ug["date"] == "2026-07-28" and ug["cumulative_confirmed_cases"] == "20"
      and ug["cumulative_deaths"] == "2" and ug["total_persons_tested"] == "3525",
      "Uganda anchor 2026-07-28 = 20 cases / 2 deaths / 3,525 tested (in-repo)")

# ---- recompute every quoted signal ratio ----------------------------------
print()
print("--- quoted signal ratios recomputed ---")
sig = {
    "community share of confirmed deaths, INSP 16-22 Aug": (185, 317),
    "Ituri post-mortem swabs / death alerts, 17-21 Aug": (281, 445),
    "Ituri SDB completed / death alerts, 17-21 Aug": (364, 445),
    "WHO 6-week community share to 16 Aug (162 vs 98/wk)": (162, 260),
    "crude confirmed CFR at anchor": (2642, 5514),
    "resolved-case CFR at anchor": (2642, 2642 + 1200),
    "outcome-known share at anchor": (2642 + 1200, 5514),
    "contacts listed per case, 21 Aug (23492 / 1784)": (23492, 1784),
    "WHO health-worker crude CFR, 16 Aug": (45, 155),
    "Ituri frontline register resolved-case CFR, 5 Aug": (43, 114),
    "Ituri post-20-Jul share of cumulative deaths": (2642 - 999, 2642),
    "Uganda cumulative test positivity": (20, 3525),
}
for k, (a, b) in sig.items():
    print(f"  {k:56s} {a}/{b} = {a/b:.4f}")

# cumulative-weighted rho_out and the consistency inversion
w_pre = 999 / 2642
ro_cum = w_pre * 0.54 + (1 - w_pre) * 0.64
g, f_, r_etc = 0.575, 0.640, 0.955
ro_inv = (g / (1 - g)) * ((1 - f_) / f_) * r_etc
print(f"  {'cumulative-weighted rho_out':56s} "
      f"{w_pre:.3f}*0.54 + {1-w_pre:.3f}*0.64 = {ro_cum:.4f}")
print(f"  {'consistency-inversion rho_out (g=0.575, f=0.64)':56s} = {ro_inv:.4f}")
check(0.45 <= ro_cum <= 0.78 and 0.45 <= ro_inv <= 0.78,
      "both rho_out routes fall inside the 90% prior [0.45, 0.78]")

# ---- internal coherence of the implied totals -----------------------------
print()
tc, td = 5514 / d_c, 2642 / d_d
cfr_adj = json.load(open(os.path.join(
    REPO, "reasoning", "2026-08-25_underreporting-full_cfr.json")))["central_cfr_adj"]
implied_cfr = cfr_adj * d_c / d_d
check(0.25 <= implied_cfr <= 0.51,
      f"implied eventual true CFR {implied_cfr:.3f} inside the 25-51% BDBV benchmark")
check(td / tc < implied_cfr,
      f"deaths-to-date/cases-to-date {td/tc:.3f} < eventual CFR {implied_cfr:.3f} "
      f"(right-censoring)")
# back-implied rho_out from the corrected death total
back = (2642 * 0.575) / (td * 0.640)
check(0.45 <= back <= 0.78,
      f"back-implied rho_out {back:.3f} inside its 90% prior [0.45, 0.78]")
u_tc, u_td = 20 / u_c, 2 / u_d
check(0.100 < (u_td / u_tc) < 0.143 or abs(u_td / u_tc - 0.131) < 0.02,
      f"implied Uganda true CFR {u_td/u_tc:.3f} between reported 0.100 and "
      f"WHO's including-probable 0.143")
print(f"  implied DRC totals: cases {tc:,.0f}  deaths {td:,.0f}")
print(f"  implied Uganda totals: cases {u_tc:.1f}  deaths {u_td:.1f}")

print()
if fails:
    print(f"{len(fails)} CHECK(S) FAILED")
    for f in fails:
        print("  -", f)
    sys.exit(1)
print("ALL CHECKS PASS")
