#!/usr/bin/env python3
"""
2026-09-08 numbers forecast - evidence / diagnostics script.

Rebuilds the DRC and Uganda reported-confirmed series from in-repo files only,
reconciles the DRC daily cumulative series against the INSP SitRep narration held
in data/spread-summaries/spread_summary.json, and prints the growth / CFR
diagnostics used to set the model parameters.

Writes: reasoning/2026-09-08_numbers-forecast-full_frame.json
"""
import csv
import json
import math
import os
import re
import datetime as dt
from collections import OrderedDict

REPO = "/home/user/Ebola-Forecast-Claude-all-data-Full"
DRC_CSV = os.path.join(REPO, "data/processed/DRC_numerical_data_daily.csv")
DRC_META = os.path.join(REPO, "data/processed/DRC_numerical_data_daily_metadata.json")
SPREAD = os.path.join(REPO, "data/spread-summaries/spread_summary.json")
UG_CASES = os.path.join(REPO, "data/processed/uganda/numerical_data_uganda_cases.csv")
UG_SNAP = os.path.join(REPO, "data/processed/uganda/numerical_data_uganda_numerical_values.csv")
UG_META = os.path.join(REPO, "data/processed/uganda/numerical_data_uganda_metadata.json")
OUT = os.path.join(REPO, "reasoning/2026-09-08_numbers-forecast-full_frame.json")

FORECAST_DATE = dt.date(2026, 9, 8)

# --------------------------------------------------------------------------
# 1. DRC daily cumulative confirmed cases / deaths, straight from the CSV
# --------------------------------------------------------------------------
cum = OrderedDict()
with open(DRC_CSV) as fh:
    for row in csv.DictReader(fh):
        d = dt.date.fromisoformat(row["date"])
        c = row["national_cumulative_confirmed_cases"].strip()
        k = row["national_cumulative_confirmed_deaths"].strip()
        if c and k:
            cum[d] = (int(c), int(k))

dates = sorted(cum)
print(f"DRC CSV: {len(dates)} usable report-days {dates[0]} -> {dates[-1]}")

# monotonicity check
bad = [(a, b) for a, b in zip(dates, dates[1:])
       if cum[b][0] < cum[a][0] or cum[b][1] < cum[a][1]]
print(f"  non-monotone pairs: {len(bad)} {bad}")

# gaps in the last 45 days
tail = [d for d in dates if (dates[-1] - d).days <= 45]
gaps = [(a, b, (b - a).days) for a, b in zip(tail, tail[1:]) if (b - a).days > 1]
print(f"  gaps in last 45 days: {gaps}")

# --------------------------------------------------------------------------
# 2. Reconcile against the INSP SitRep narration in spread_summary.json
# --------------------------------------------------------------------------
spread = json.load(open(SPREAD))
drc_country = [r for r in spread if r.get("location") == "DRC"
               and r.get("location_level") == "country"][0]
text = drc_country["spread_description"]

MONTHS = {"January": 1, "February": 2, "March": 3, "April": 4, "May": 5, "June": 6,
          "July": 7, "August": 8, "September": 9, "October": 10}
pat = re.compile(
    r"situation report N[°o]\s*0*(\d+)\s*for the reporting day of\s*(\d{1,2})\s+(\w+)\s+(\d{4})"
    r"(.{0,1200}?)national cumulative(?:\s+total)?\s+(?:reaches|to)\s+([\d,]+)\s+confirmed cases"
    r"\s+and\s+([\d,]+)\s+confirmed deaths",
    re.S)
narr = {}
for m in pat.finditer(text):
    num, day, mon, yr, mid, cc, dd = m.groups()
    if mon not in MONTHS:
        continue
    d = dt.date(int(yr), MONTHS[mon], int(day))
    newc = re.search(r"records\s+([\d,]+)\s+new confirmed cases", mid)
    prov = dict(re.findall(r"(Ituri|North Kivu|Haut-Uélé|Tshopo|South Kivu|Bas Uélé)\s*\((\d+)\)", mid))
    narr[d] = {
        "sitrep": int(num),
        "cum_cases": int(cc.replace(",", "")),
        "cum_deaths": int(dd.replace(",", "")),
        "new_cases_narrated": int(newc.group(1).replace(",", "")) if newc else None,
        "provinces": {k: int(v) for k, v in prov.items()},
    }

print(f"\nINSP narration parsed for {len(narr)} report-days "
      f"({min(narr)} -> {max(narr)})")

print("\nReconciliation, last 14 report-days (CSV vs INSP narration):")
print(" date        sitrep  CSVcum_c  INSPcum_c  CSVcum_d  INSPcum_d  dC  narrated  dD")
mismatch = 0
for d in dates[-14:]:
    n = narr.get(d)
    i = dates.index(d)
    prev = dates[i - 1]
    dC = cum[d][0] - cum[prev][0]
    dD = cum[d][1] - cum[prev][1]
    if n:
        ok_c = n["cum_cases"] == cum[d][0]
        ok_d = n["cum_deaths"] == cum[d][1]
        if not (ok_c and ok_d):
            mismatch += 1
        print(f" {d}  n{n['sitrep']:>4}   {cum[d][0]:7d}   {n['cum_cases']:8d}"
              f"   {cum[d][1]:7d}   {n['cum_deaths']:8d}  {dC:3d}  "
              f"{str(n['new_cases_narrated']):>8}  {dD:3d}"
              + ("" if ok_c and ok_d else "   <-- MISMATCH"))
    else:
        print(f" {d}  (no narration)  {cum[d][0]:7d}  {cum[d][1]:7d}  {dC:3d} {dD:3d}")
print(f"  mismatches in last 14 days: {mismatch}")

ANCHOR_DATE = dates[-1]
ANCHOR_C, ANCHOR_D = cum[ANCHOR_DATE]
print(f"\nANCHOR  DRC  {ANCHOR_DATE}  cases={ANCHOR_C}  deaths={ANCHOR_D}  "
      f"cum CFR={ANCHOR_D / ANCHOR_C:.4%}")

# --------------------------------------------------------------------------
# 3. Daily "organic" new cases/deaths: fill gaps evenly, strip the 22-Jul lump
# --------------------------------------------------------------------------
LUMP_DATE = dt.date(2026, 7, 22)
LUMP_CASES, LUMP_DEATHS = 272, 174   # WHO quantification, context_summary.json

daily_c, daily_d = {}, {}
for a, b in zip(dates, dates[1:]):
    n = (b - a).days
    dc = (cum[b][0] - cum[a][0]) / n
    dd = (cum[b][1] - cum[a][1]) / n
    for k in range(n):
        day = a + dt.timedelta(days=k + 1)
        daily_c[day] = dc
        daily_d[day] = dd
# remove the harmonisation batch from the organic series
daily_c[LUMP_DATE] -= LUMP_CASES
daily_d[LUMP_DATE] -= LUMP_DEATHS

days = sorted(daily_c)


def block(d0, d1, series):
    """sum of series over (d0, d1] i.e. days d0+1 .. d1"""
    return sum(v for k, v in series.items() if d0 < k <= d1)


# --------------------------------------------------------------------------
# 4. Sunday week-ending blocks (verified week-ending, see reasoning §3)
# --------------------------------------------------------------------------
sundays = [d for d in days if d.weekday() == 6]
print("\nSunday week-ending blocks (organic, 22-Jul lump removed):")
print(" week ending    cases  deaths   caseratio  deathratio   kappa")
blocks = []
for a, b in zip(sundays, sundays[1:]):
    if (b - a).days != 7:
        continue
    c = block(a, b, daily_c)
    k = block(a, b, daily_d)
    blocks.append((b, c, k))
for i, (b, c, k) in enumerate(blocks):
    if i == 0:
        print(f" {b}  {c:7.0f} {k:7.0f}        -           -      {k / c:.3f}")
    else:
        pc, pk = blocks[i - 1][1], blocks[i - 1][2]
        print(f" {b}  {c:7.0f} {k:7.0f}     {c / pc:.3f}       {k / pk:.3f}   {k / c:.3f}")

ratios = [math.log(blocks[i][1] / blocks[i - 1][1]) for i in range(1, len(blocks))]
sd_r = (sum((x - sum(ratios) / len(ratios)) ** 2 for x in ratios) / (len(ratios) - 1)) ** 0.5
print(f"  sd(log weekly case ratio) over {len(ratios)} ratios = {sd_r:.3f}")

# --------------------------------------------------------------------------
# 5. Trailing 7-day totals ending at the anchor (all DOW-balanced)
# --------------------------------------------------------------------------
print("\nTrailing 7-day totals (organic), windows ending:")
roll_c, roll_d = [], []
for end in days:
    if (end - days[0]).days < 7:
        continue
    roll_c.append((end, block(end - dt.timedelta(days=7), end, daily_c)))
    roll_d.append((end, block(end - dt.timedelta(days=7), end, daily_d)))
for (e, c), (_, k) in list(zip(roll_c, roll_d))[-28:]:
    print(f"  {e} {e.strftime('%a')}  cases {c:6.1f}   deaths {k:6.1f}")

R7_C = roll_c[-1][1]
R7_D = roll_d[-1][1]
print(f"\n  anchor trailing-7 cases = {R7_C:.1f}, deaths = {R7_D:.1f}")

# ratios of successive non-overlapping trailing-7 windows ending at anchor
print("\nNon-overlapping 7-day blocks ending at the anchor (DOW-balanced):")
prev = None
anchor_blocks = []
for j in range(6, -1, -1):
    b = ANCHOR_DATE - dt.timedelta(days=7 * j)
    a = b - dt.timedelta(days=7)
    c = block(a, b, daily_c)
    k = block(a, b, daily_d)
    r = f"{c / prev:.3f}" if prev else "  -  "
    print(f"  {a} -> {b}   cases {c:6.1f}  deaths {k:6.1f}   ratio {r}   kappa {k / c:.3f}")
    anchor_blocks.append((b, c, k))
    prev = c

ab = anchor_blocks
lr2 = math.log(ab[-1][1] / ab[-2][1])
lr3 = math.log(ab[-1][1] / ab[-3][1]) / 2
lr4 = math.log(ab[-1][1] / ab[-4][1]) / 3
print(f"\n  1-week log ratio  = {lr2:+.4f}/wk  (x{math.exp(lr2):.3f})")
print(f"  2-week mean       = {lr3:+.4f}/wk  (x{math.exp(lr3):.3f})")
print(f"  3-week mean       = {lr4:+.4f}/wk  (x{math.exp(lr4):.3f})")

# --------------------------------------------------------------------------
# 6. Day-of-week multipliers and DOW-adjusted log-linear fits
# --------------------------------------------------------------------------
win = [d for d in days if (ANCHOR_DATE - d).days < 35 and d != LUMP_DATE]
by_dow = {i: [] for i in range(7)}
mean_all = sum(daily_c[d] for d in win) / len(win)
for d in win:
    by_dow[d.weekday()].append(daily_c[d])
DOW = {i: (sum(v) / len(v)) / mean_all for i, v in by_dow.items()}
names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
print("\nDay-of-week multipliers, last 35 days (organic new cases):")
print("  " + "  ".join(f"{names[i]} {DOW[i]:.3f}" for i in range(7)))


def loglin(series, ndays, adj):
    pts = []
    for j in range(ndays):
        d = ANCHOR_DATE - dt.timedelta(days=j)
        v = series[d]
        if adj:
            v = v / DOW[d.weekday()]
        if v > 0:
            pts.append(((d - ANCHOR_DATE).days, math.log(v)))
    n = len(pts)
    if n < 4:
        return None, None
    mx = sum(p[0] for p in pts) / n
    my = sum(p[1] for p in pts) / n
    sxy = sum((p[0] - mx) * (p[1] - my) for p in pts)
    sxx = sum((p[0] - mx) ** 2 for p in pts)
    slope = sxy / sxx
    intercept = my - slope * mx
    return slope * 7, math.exp(intercept) * 7   # per-week rate, weekly level at anchor


print("\nLog-linear fits of the daily organic rate (windows end at the anchor):")
print(" window   cases r/wk raw   cases r/wk DOW-adj   level(adj)/wk   deaths r/wk DOW-adj   level")
fits = {}
for w in (7, 10, 14, 21, 28):
    rr, _ = loglin(daily_c, w, False)
    ra, la = loglin(daily_c, w, True)
    rd, ld = loglin(daily_d, w, True)
    fits[w] = {"cases_raw": rr, "cases_adj": ra, "level_cases": la,
               "deaths_adj": rd, "level_deaths": ld}
    print(f"  {w:3d} d     {rr:+.3f}            {ra:+.3f}              {la:6.0f}"
          f"            {rd:+.3f}          {ld:6.0f}")

# --------------------------------------------------------------------------
# 7. Provincial decomposition from the INSP narration
# --------------------------------------------------------------------------
print("\nProvincial new confirmed cases, non-overlapping 7-day blocks ending at the anchor:")
provs = ["Ituri", "North Kivu", "Haut-Uélé", "Tshopo", "Bas Uélé", "South Kivu"]
prov_blocks = []
for j in range(3, -1, -1):
    b = ANCHOR_DATE - dt.timedelta(days=7 * j)
    a = b - dt.timedelta(days=7)
    tot = {p: 0 for p in provs}
    nd = 0
    for d, n in narr.items():
        if a < d <= b:
            nd += 1
            for p, v in n["provinces"].items():
                tot[p] += v
    prov_blocks.append((b, tot, nd))
    print(f"  {a} -> {b}  ({nd} narrated days)  "
          + "  ".join(f"{p} {tot[p]}" for p in provs)
          + f"   total {sum(tot.values())}")

if len(prov_blocks) >= 2:
    print("\n  week-on-week provincial ratios (last two complete blocks):")
    _, t1, _ = prov_blocks[-2]
    _, t2, _ = prov_blocks[-1]
    for p in provs:
        if t1[p] > 0:
            print(f"    {p:12s} {t1[p]:4d} -> {t2[p]:4d}   x{t2[p] / t1[p]:.3f}")
        else:
            print(f"    {p:12s} {t1[p]:4d} -> {t2[p]:4d}")

# --------------------------------------------------------------------------
# 8. Deaths / cases: contemporaneous and lag-solved kappa
# --------------------------------------------------------------------------
print("\nMarginal deaths per notified case (organic), trailing windows at the anchor:")
for w in (7, 14, 21, 28, 35):
    a = ANCHOR_DATE - dt.timedelta(days=w)
    c = block(a, ANCHOR_DATE, daily_c)
    k = block(a, ANCHOR_DATE, daily_d)
    print(f"  {w:2d} d: cases {c:7.1f}  deaths {k:7.1f}  kappa {k / c:.3f}")

print("\nLag-solved kappa, D_w = kappa*(0.65*C_w + 0.35*C_(w-1)), anchor-aligned blocks:")
ks = []
for i in range(1, len(ab)):
    Cw, Dw = ab[i][1], ab[i][2]
    Cp = ab[i - 1][1]
    kk = Dw / (0.65 * Cw + 0.35 * Cp)
    ks.append(kk)
    print(f"  block ending {ab[i][0]}  C={Cw:6.1f}  Cprev={Cp:6.1f}  D={Dw:6.1f}  kappa={kk:.3f}")
print(f"  mean of last 6 = {sum(ks[-6:]) / len(ks[-6:]):.3f}; last 2 = {sum(ks[-2:]) / 2:.3f}")

# --------------------------------------------------------------------------
# 9. Uganda
# --------------------------------------------------------------------------
ug_rows = list(csv.DictReader(open(UG_CASES)))
ug_last_new = max(dt.date.fromisoformat(r["date"]) for r in ug_rows
                  if int(r["new_confirmed_cases"]) > 0)
ug_series_end = max(dt.date.fromisoformat(r["date"]) for r in ug_rows)
snap = list(csv.DictReader(open(UG_SNAP)))[-1]
ug_meta = json.load(open(UG_META))
UG_ANCHOR_DATE = dt.date.fromisoformat(snap["date"])
UG_C = int(snap["cumulative_confirmed_cases"])
UG_D = int(snap["cumulative_deaths"])
print(f"\nUGANDA anchor {UG_ANCHOR_DATE}: cases={UG_C} deaths={UG_D} "
      f"recoveries={snap['recoveries']} active_contacts={snap['active_contacts_under_follow_up']} "
      f"admissions={snap['current_admissions']}")
print(f"  last new confirmed case {ug_last_new}; case series ends {ug_series_end}; "
      f"{(FORECAST_DATE - ug_last_new).days} days since last case; "
      f"dashboard '{ug_meta['dashboard_updated_relative']}'")

# --------------------------------------------------------------------------
# 10. Horizons
# --------------------------------------------------------------------------
h = []
d = FORECAST_DATE
while d.weekday() != 6:
    d += dt.timedelta(days=1)
for i in range(4):
    h.append(d + dt.timedelta(days=7 * i))
print("\nHorizons (Sunday week-endings on/after forecast_date):")
for i, hd in enumerate(h, 1):
    print(f"  +{i}  {hd} {hd.strftime('%A')}   DRC days_from_anchor={(hd - ANCHOR_DATE).days}"
          f"   Uganda={(hd - UG_ANCHOR_DATE).days}")

# --------------------------------------------------------------------------
# 11. Laboratory denominators and death-ascertainment, parsed out of the
#     INSP daily laboratory narration held in npi_summary.json
# --------------------------------------------------------------------------
NPI = os.path.join(REPO, "data/npi-summaries/npi_summary.json")
npi = json.load(open(NPI))
MON = {"August": 8, "September": 9}
NUMWORD = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6,
           "seven": 7, "eight": 8, "nine": 9, "ten": 10, "eleven": 11,
           "twelve": 12, "thirteen": 13, "fourteen": 14, "fifteen": 15}


def num(s):
    s = s.strip().replace(",", "").replace(" ", "")
    if s.isdigit():
        return int(s)
    return NUMWORD.get(s.lower())


lab = {}
sent_pat = re.compile(r"INSP reported that on (\d{1,2}) (August|September) 2026 (.*?)$")
prov_pat = re.compile(
    r"(Ituri|North Kivu|Haut-Uele) (?:recorded )?([\w,]+)"
    r"(?:[^.]{0,80}?)among ([\w,]+) (?:new )?samples? (?:received and )?analysed")
for rec in npi:
    for s in re.split(r"(?<=\.)\s+", rec.get("npi_description", "")):
        m = sent_pat.match(s.strip())
        if not m or "samples" not in s:
            continue
        day, mon, body = m.groups()
        d = dt.date(2026, MON[mon], int(day))
        ent = lab.setdefault(d, {})
        for p, pos, samp in prov_pat.findall(body):
            a, b = num(pos), num(samp)
            if a is not None and b is not None:
                ent[p] = (a, b)

print("\nINSP laboratory record parsed from npi_summary.json "
      f"({len(lab)} days, {min(lab)} -> {max(lab)}):")
labdays = sorted(lab)
for d in labdays[-12:]:
    print(f"  {d}  " + "  ".join(f"{p} {v[0]}/{v[1]}" for p, v in lab[d].items()))

print("\nDenominator test, the two windows either side of 31 August 2026:")
W1 = [d for d in labdays if dt.date(2026, 8, 26) <= d <= dt.date(2026, 8, 30)]
W2 = [d for d in labdays if dt.date(2026, 8, 31) <= d <= dt.date(2026, 9, 5)]
print(f"  window A {W1[0]}..{W1[-1]} ({len(W1)} reported days), "
      f"window B {W2[0]}..{W2[-1]} ({len(W2)} reported days)")
print("  province      A pos/samples  A pos%  A/day |  B pos/samples  B pos%  B/day | "
      "vol change  pos-pt change")
for p in ("Ituri", "North Kivu", "Haut-Uele"):
    a = [lab[d][p] for d in W1 if p in lab[d]]
    b = [lab[d][p] for d in W2 if p in lab[d]]
    if not a or not b:
        continue
    ap, asx = sum(x[0] for x in a), sum(x[1] for x in a)
    bp, bs = sum(x[0] for x in b), sum(x[1] for x in b)
    apd, bpd = asx / len(a), bs / len(b)
    print(f"  {p:12s} {ap:5d}/{asx:5d}  {ap/asx*100:5.1f}%  {apd:5.1f} | "
          f"{bp:5d}/{bs:5d}  {bp/bs*100:5.1f}%  {bpd:5.1f} | "
          f"{bpd/apd-1:+7.1%}    {(bp/bs-ap/asx)*100:+6.2f} pp")

# deceased-at-confirmation share, from the same narration
dec_pat = re.compile(r"(Ituri|North Kivu|Haut-Uele)[^.]{0,40}?"
                     r"\(([\w]+) living and ([\w]+) deceased\)")
dec = {}
for rec in npi:
    for s in re.split(r"(?<=\.)\s+", rec.get("npi_description", "")):
        m = sent_pat.match(s.strip())
        if not m:
            continue
        day, mon, body = m.groups()
        d = dt.date(2026, MON[mon], int(day))
        for p, lv, dv in dec_pat.findall(body):
            a, b = num(lv), num(dv)
            if a is not None and b is not None:
                dec.setdefault(d, {})[p] = (a, b)
print("\nDeceased-at-confirmation share among new positives:")
for p in ("Ituri", "North Kivu"):
    for label, W in (("A 26-30 Aug", W1), ("B 31 Aug-5 Sep", W2)):
        v = [dec[d][p] for d in W if d in dec and p in dec[d]]
        if v:
            liv, dead = sum(x[0] for x in v), sum(x[1] for x in v)
            print(f"  {p:12s} {label:16s} {dead}/{liv+dead} = {dead/(liv+dead)*100:.1f}%")

# community vs intra-CTE confirmed deaths, from the country spread narration
cd_pat = re.compile(r"records\s+[\d,]+\s+new confirmed cases[^.]{0,120}?"
                    r"\((\d+)\s+community deaths confirmed by (?:post-mortem )?swab"
                    r"\s+and\s+(\d+)\s+intra-CTE deaths")
print("\nConfirmed deaths by place of death (INSP daily narration):")
tot_com = tot_cte = 0
for d in sorted(narr):
    if (ANCHOR_DATE - d).days > 6 or d > ANCHOR_DATE:
        continue
    seg = re.search(r"situation report N[°o]\s*0*" + str(narr[d]["sitrep"]) + r"\b.{0,600}?"
                    r"\((\d+)\s+community deaths confirmed by (?:post-mortem )?swab"
                    r"\s+and\s+(\d+)\s+intra-CTE deaths", text, re.S)
    if seg:
        com, cte = int(seg.group(1)), int(seg.group(2))
        tot_com += com
        tot_cte += cte
        print(f"  {d}  community {com:3d}  intra-CTE {cte:3d}  total {com+cte:3d}")
print(f"  anchor week: community {tot_com}, intra-CTE {tot_cte}, total {tot_com+tot_cte}"
      f"  -> community share {tot_com/(tot_com+tot_cte)*100:.1f}%")

frame = {
    "forecast_date": FORECAST_DATE.isoformat(),
    "drc": {
        "anchor_date": ANCHOR_DATE.isoformat(),
        "anchor_cases": ANCHOR_C,
        "anchor_deaths": ANCHOR_D,
        "anchor_cfr": ANCHOR_D / ANCHOR_C,
        "trailing7_cases_organic": R7_C,
        "trailing7_deaths_organic": R7_D,
        "anchor_blocks": [[b.isoformat(), c, k] for b, c, k in ab],
        "sunday_blocks": [[b.isoformat(), c, k] for b, c, k in blocks],
        "sd_log_weekly_ratio": sd_r,
        "log_ratio_1wk": lr2, "log_ratio_2wk": lr3, "log_ratio_3wk": lr4,
        "fits": fits,
        "dow": {names[i]: DOW[i] for i in range(7)},
        "prov_blocks": [[b.isoformat(), t, nd] for b, t, nd in prov_blocks],
        "kappa_lag_solved": ks,
    },
    "uganda": {
        "anchor_date": UG_ANCHOR_DATE.isoformat(),
        "anchor_cases": UG_C,
        "anchor_deaths": UG_D,
        "last_new_case": ug_last_new.isoformat(),
        "series_end": ug_series_end.isoformat(),
        "days_since_last_case": (FORECAST_DATE - ug_last_new).days,
    },
    "horizons": [hd.isoformat() for hd in h],
}
with open(OUT, "w") as fh:
    json.dump(frame, fh, indent=1)
print(f"\nwrote {OUT}")
