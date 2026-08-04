#!/usr/bin/env python3
"""Self-check for the 2026-08-04 combined BDBV forecast set (forecasts/all/*)."""
import csv
import datetime as dt
import itertools
import os
import sys

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
OUT = os.path.join(ROOT, "forecasts/all")
STAMP = "2026-08-04"

FD = "2026-08-04"
AD = "2026-08-02"
CWE = "2026-08-02"
HZ = {"+1": ("2026-08-09", "7"), "+2": ("2026-08-16", "14"),
      "+3": ("2026-08-23", "21"), "+4": ("2026-08-30", "28")}
ANCHOR = {"DRC": {"cases": 3802, "deaths": 1707}, "Uganda": {"cases": 20, "deaths": 2}}
PRESCRIBED = {"Republic of the Congo", "Central African Republic", "South Sudan",
              "Rwanda", "Burundi", "Tanzania", "Zambia", "Angola", "Kenya"}

fails, warns = [], []


def chk(cond, msg):
    (fails if not cond else warns.__self__ if False else fails).append(msg) if not cond else None


def bad(msg):
    fails.append(msg)


def load(name):
    p = os.path.join(OUT, name, f"{STAMP}_full.csv")
    with open(p) as fh:
        rd = csv.DictReader(fh)
        return p, rd.fieldnames, list(rd)


def asc_ok(r, keys=("lo90", "lo50", "median", "hi50", "hi90")):
    v = [float(r[k]) for k in keys]
    return all(v[i] <= v[i + 1] + 1e-12 for i in range(len(v) - 1))


# ------------------------------- numbers ------------------------------------
p, hdr, rows = load("numbers")
exp = ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric", "type",
       "horizon", "horizon_date", "median", "lo50", "hi50", "lo90", "hi90"]
if hdr != exp:
    bad(f"numbers header {hdr}")
for c in ("DRC", "Uganda"):
    n = sum(1 for r in rows if r["country"] == c)
    if n != 16:
        bad(f"numbers: {c} has {n} rows, expected 16")
for r in rows:
    if (r["forecast_date"], r["anchor_date"]) != (FD, AD):
        bad(f"numbers frame {r}")
    if (r["horizon_date"], r["days_from_anchor"]) != HZ[r["horizon"]]:
        bad(f"numbers horizon mismatch {r}")
    if not asc_ok(r):
        bad(f"numbers interval order {r}")
    if any(int(r[k]) < 0 for k in ("median", "lo50", "hi50", "lo90", "hi90")):
        bad(f"numbers negative {r}")
    if r["type"] == "cumulative" and int(r["lo90"]) < ANCHOR[r["country"]][r["metric"]]:
        bad(f"numbers cumulative < anchor {r}")
# cumulative median == anchor + running sum of weekly-new medians
for c, m in itertools.product(("DRC", "Uganda"), ("cases", "deaths")):
    new = {r["horizon"]: int(r["median"]) for r in rows
           if r["country"] == c and r["metric"] == m and r["type"] == "new"}
    cum = {r["horizon"]: int(r["median"]) for r in rows
           if r["country"] == c and r["metric"] == m and r["type"] == "cumulative"}
    run = ANCHOR[c][m]
    for h in ("+1", "+2", "+3", "+4"):
        run += new[h]
        if cum[h] != run:
            bad(f"numbers additivity {c}/{m}/{h}: cum {cum[h]} != anchor+sum {run}")
    # widening: 90% width must be non-decreasing in horizon
    wds = [int(r["hi90"]) - int(r["lo90"]) for h in ("+1", "+2", "+3", "+4")
           for r in rows if r["country"] == c and r["metric"] == m
           and r["type"] == "new" and r["horizon"] == h]
    if any(wds[i] > wds[i + 1] for i in range(3)):
        warns.append(f"numbers 90% width not monotone for {c}/{m}/new: {wds}")
    if c == "Uganda" and any(int(r["hi90"]) == 0 for r in rows
                             if r["country"] == c and r["metric"] == m):
        bad(f"numbers Uganda hi90 collapsed to 0 for {m}")
# CFR in band
cc = {r["horizon"]: int(r["median"]) for r in rows
      if r["country"] == "DRC" and r["metric"] == "cases" and r["type"] == "cumulative"}
cd = {r["horizon"]: int(r["median"]) for r in rows
      if r["country"] == "DRC" and r["metric"] == "deaths" and r["type"] == "cumulative"}
for h in cc:
    cfr = cd[h] / cc[h]
    if not (0.42 <= cfr <= 0.56):
        bad(f"numbers implied cumulative CFR {h} = {cfr:.3f} outside [0.42,0.56]")
print(f"numbers OK-ish: DRC cumCFR path "
      f"{[round(cd[h]/cc[h],3) for h in ('+1','+2','+3','+4')]}")

# ---------------------------- turning points --------------------------------
p, hdr, rows = load("turning_points")
exp = ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric", "event",
       "horizon", "horizon_date", "probability"]
if hdr != exp:
    bad(f"turning_points header {hdr}")
for c in ("DRC", "Uganda"):
    n = sum(1 for r in rows if r["country"] == c)
    if n != 40:
        bad(f"turning_points: {c} has {n} rows, expected 40")
tp = {}
for r in rows:
    if (r["forecast_date"], r["anchor_date"]) != (FD, AD):
        bad(f"tp frame {r}")
    if (r["horizon_date"], r["days_from_anchor"]) != HZ[r["horizon"]]:
        bad(f"tp horizon mismatch {r}")
    v = float(r["probability"])
    if not (0.0 <= v <= 1.0):
        bad(f"tp prob out of range {r}")
    if v in (0.0, 1.0):
        bad(f"tp non-interior probability {r}")
    if len(r["probability"].split(".")[-1]) != 2:
        bad(f"tp not 2dp {r}")
    tp[(r["country"], r["metric"], r["horizon"], r["event"])] = v
for c, m, h in itertools.product(("DRC", "Uganda"), ("cases", "deaths"),
                                 ("+1", "+2", "+3", "+4")):
    s = sum(tp[(c, m, h, e)] for e in
            ("continued_trend", "plateau", "peak_decline", "reacceleration"))
    if abs(s - 1.0) > 1e-9:
        bad(f"tp regimes sum {c}/{m}/{h} = {s}")
    a = tp[(c, m, h, "any_substantial_change")]
    b = sum(tp[(c, m, h, e)] for e in ("plateau", "peak_decline", "reacceleration"))
    if abs(a - b) > 1e-9:
        bad(f"tp any_substantial_change {c}/{m}/{h}: {a} != {b}")
    if abs(tp[(c, m, h, "continued_trend")] + a - 1.0) > 1e-9:
        bad(f"tp continued+any != 1 {c}/{m}/{h}")
for c, h in itertools.product(("DRC", "Uganda"), ("+1", "+2", "+3", "+4")):
    if tp[(c, "deaths", h, "any_substantial_change")] > tp[(c, "cases", h, "any_substantial_change")] + 1e-9:
        bad(f"tp deaths change > cases change {c}/{h}")
print("turning_points OK: DRC cases any_substantial_change "
      f"{[tp[('DRC','cases',h,'any_substantial_change')] for h in ('+1','+2','+3','+4')]}")

# -------------------------------- spread ------------------------------------
p, hdr, rows = load("spread")
exp = ["forecast_date", "anchor_date", "days_from_anchor", "source_countries",
       "neighbour_country", "event", "horizon", "horizon_date", "probability"]
if hdr != exp:
    bad(f"spread header {hdr}")
sp, nbs = {}, set()
for r in rows:
    if (r["forecast_date"], r["anchor_date"]) != (FD, AD):
        bad(f"spread frame {r}")
    if (r["horizon_date"], r["days_from_anchor"]) != HZ[r["horizon"]]:
        bad(f"spread horizon mismatch {r}")
    v = float(r["probability"])
    if not (0.0 < v < 1.0):
        bad(f"spread non-interior {r}")
    sp[(r["neighbour_country"], r["event"], r["horizon"])] = v
    nbs.add(r["neighbour_country"])
missing = PRESCRIBED - nbs
if missing:
    bad(f"spread missing prescribed neighbours {missing}")
for nb in nbs:
    n = sum(1 for r in rows if r["neighbour_country"] == nb)
    if n != 8:
        bad(f"spread: {nb} has {n} rows, expected 8")
    for ev in ("imported_case", "local_transmission"):
        seq = [sp[(nb, ev, h)] for h in ("+1", "+2", "+3", "+4")]
        if any(seq[i] > seq[i + 1] + 1e-12 for i in range(3)):
            bad(f"spread not non-decreasing {nb}/{ev}: {seq}")
    for h in ("+1", "+2", "+3", "+4"):
        if sp[(nb, "local_transmission", h)] > sp[(nb, "imported_case", h)] + 1e-12:
            bad(f"spread local > imported {nb}/{h}")
ind = sorted(nbs - {"ANY_NEIGHBOUR"})
for ev, h in itertools.product(("imported_case", "local_transmission"),
                               ("+1", "+2", "+3", "+4")):
    ps = [sp[(n, ev, h)] for n in ind]
    a = sp[("ANY_NEIGHBOUR", ev, h)]
    if not (max(ps) - 1e-9 <= a <= sum(ps) + 1e-9):
        bad(f"spread ANY bounds {ev}/{h}: max {max(ps):.4f} <= {a:.4f} <= sum {sum(ps):.4f}")
print(f"spread OK: {len(ind)} neighbours + ANY; ANY imported +4 = "
      f"{sp[('ANY_NEIGHBOUR','imported_case','+4')]:.4f}")

# ---------------------------- under-reporting -------------------------------
p, hdr, rows = load("underreporting")
exp = ["forecast_date", "anchor_date", "country", "metric", "quantity",
       "median", "lo50", "hi50", "lo90", "hi90"]
if hdr != exp:
    bad(f"underreporting header {hdr}")
for c in ("DRC", "Uganda"):
    n = sum(1 for r in rows if r["country"] == c)
    if n != 6:
        bad(f"underreporting: {c} has {n} rows, expected 6")
ur = {}
for r in rows:
    if (r["forecast_date"], r["anchor_date"]) != (FD, AD):
        bad(f"ur frame {r}")
    if not asc_ok(r):
        bad(f"ur interval order {r}")
    ur[(r["country"], r["metric"], r["quantity"])] = {k: float(r[k]) for k in
                                                     ("median", "lo50", "hi50", "lo90", "hi90")}
for c, m in itertools.product(("DRC", "Uganda"), ("cases", "deaths")):
    rr = ur[(c, m, "reporting_rate")]
    uu = ur[(c, m, "underreporting_rate")]
    ff = ur[(c, m, "underreporting_factor")]
    if abs(rr["median"] + uu["median"] - 1.0) > 0.002:
        bad(f"ur rate complement {c}/{m}")
    if abs(1.0 / rr["median"] - ff["median"]) > 0.02:
        bad(f"ur factor transform {c}/{m}: 1/{rr['median']} vs {ff['median']}")
    # mirrored tails: hi90 of the rate <-> lo90 of the underreporting rate
    if abs(rr["hi90"] + uu["lo90"] - 1.0) > 0.002 or abs(rr["lo90"] + uu["hi90"] - 1.0) > 0.002:
        bad(f"ur tail mirroring {c}/{m}")
    if rr["median"] >= 1.0:
        bad(f"ur reporting_rate = 1 {c}/{m}")
for m in ("cases", "deaths"):
    if ur[("Uganda", m, "underreporting_rate")]["median"] > ur[("DRC", m, "underreporting_rate")]["median"]:
        bad(f"ur Uganda under-reporting > DRC for {m}")
print("underreporting OK: DRC cases rr "
      f"{ur[('DRC','cases','reporting_rate')]['median']}, deaths rr "
      f"{ur[('DRC','deaths','reporting_rate')]['median']}; implied true CFR "
      f"{1707/3802*ur[('DRC','cases','reporting_rate')]['median']/ur[('DRC','deaths','reporting_rate')]['median']:.3f}")

# ---------------------------- late reporting --------------------------------
p, hdr, rows = load("future_underreporting")
exp = ["forecast_date", "anchor_date", "current_week_ending", "country", "metric",
       "quantity", "horizon", "horizon_week_ending", "median", "lo50", "hi50", "lo90", "hi90"]
if hdr != exp:
    bad(f"future_underreporting header {hdr}")
for c in ("DRC", "Uganda"):
    n = sum(1 for r in rows if r["country"] == c)
    if n != 18:
        bad(f"future_underreporting: {c} has {n} rows, expected 18")
lr = {}
for r in rows:
    if (r["forecast_date"], r["anchor_date"], r["current_week_ending"]) != (FD, AD, CWE):
        bad(f"lr frame {r}")
    if r["horizon"] == "0":
        if r["horizon_week_ending"] != CWE:
            bad(f"lr horizon-0 week ending {r}")
    elif r["horizon_week_ending"] != HZ[r["horizon"]][0]:
        bad(f"lr horizon week ending {r}")
    if not asc_ok(r):
        bad(f"lr interval order {r}")
    for k in ("median", "lo50", "hi50", "lo90", "hi90"):
        if not (0.0 <= float(r[k]) <= 1.0):
            bad(f"lr fraction out of [0,1] {r}")
        if len(r[k].split(".")[-1]) != 3:
            bad(f"lr not 3dp {r}")
    lr[(r["country"], r["metric"], r["quantity"], r["horizon"])] = float(r["median"])
for c, m in itertools.product(("DRC", "Uganda"), ("cases", "deaths")):
    un = lr[(c, m, "unreported_this_week", "0")]
    late = [lr[(c, m, "late_report_fraction", f"+{k}")] for k in range(1, 5)]
    still = [lr[(c, m, "still_unreported_fraction", f"+{k}")] for k in range(1, 5)]
    if abs(sum(late) + still[3] - un) > 0.003:
        bad(f"lr identity {c}/{m}: sum(late) {sum(late):.3f} + still+4 {still[3]:.3f} "
            f"!= unreported_now {un:.3f}")
    run = un
    for k in range(4):
        run -= late[k]
        if abs(run - still[k]) > 0.003:
            bad(f"lr running identity {c}/{m}/+{k+1}: {run:.3f} vs {still[k]:.3f}")
    if any(still[i] < still[i + 1] - 1e-9 for i in range(3)):
        bad(f"lr still_unreported not non-increasing {c}/{m}: {still}")
    urr = ur[(c, m, "underreporting_rate")]["median"]
    if still[3] < urr - 0.005:
        bad(f"lr still+4 {still[3]:.3f} < underreporting_rate {urr:.3f} for {c}/{m}")
    if still[3] > 3 * urr:
        bad(f"lr still+4 not same order as underreporting_rate {c}/{m}")
print("late_reporting OK: DRC cases unreported_now "
      f"{lr[('DRC','cases','unreported_this_week','0')]}, still+4 "
      f"{lr[('DRC','cases','still_unreported_fraction','+4')]}")

# ---------------------------- cross-file frame ------------------------------
frames = []
for name in ("numbers", "turning_points", "spread", "underreporting", "future_underreporting"):
    _, _, rr_ = load(name)
    frames.append({(r.get("forecast_date"), r.get("anchor_date")) for r in rr_})
if len(set(map(frozenset, frames))) != 1:
    bad(f"shared frame differs across files: {frames}")

# spillover <-> numbers coherence for Uganda
_, _, nrows = load("numbers")
_, _, srows = load("spread")
p_imp4 = float([r for r in srows if r["neighbour_country"] == "Uganda"
                and r["event"] == "imported_case" and r["horizon"] == "+4"][0]["probability"])
ug_hi90 = int([r for r in nrows if r["country"] == "Uganda" and r["metric"] == "cases"
               and r["type"] == "cumulative" and r["horizon"] == "+4"][0]["hi90"])
if p_imp4 > 0.05 and ug_hi90 <= ANCHOR["Uganda"]["cases"]:
    bad("Uganda P(imported by +4) > 0.05 but numbers hi90 cumulative == anchor")
ug_any4 = None
_, _, trows = load("turning_points")
ug_any4 = float([r for r in trows if r["country"] == "Uganda" and r["metric"] == "cases"
                 and r["event"] == "any_substantial_change" and r["horizon"] == "+4"][0]["probability"])
if abs(ug_any4 - p_imp4) > 0.05:
    warns.append(f"Uganda any_substantial_change +4 {ug_any4} vs P(imported by +4) "
                 f"{p_imp4:.3f} differ by >0.05")

print()
for wmsg in warns:
    print("WARN:", wmsg)
if fails:
    print(f"\n{len(fails)} FAILURES:")
    for f in fails:
        print("  FAIL:", f)
    sys.exit(1)
print("\nALL CHECKS PASSED")
