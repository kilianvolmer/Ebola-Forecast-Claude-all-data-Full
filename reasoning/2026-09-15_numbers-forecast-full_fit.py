#!/usr/bin/env python3
"""
2026-09-15 numbers forecast - evidence / diagnostics script.

Rebuilds the DRC and Uganda reported-CONFIRMED series from in-repo files only,
reconciles the DRC daily cumulative series against the INSP SitRep narration held
in data/spread-summaries/spread_summary.json, parses the provincial laboratory
record out of data/npi-summaries/npi_summary.json, and prints the growth / CFR
diagnostics used to set the model parameters.

Writes: reasoning/2026-09-15_numbers-forecast-full_frame.json

Sources (all in-repo):
  data/processed/DRC_numerical_data_daily.csv          (+ *_metadata.json)
  data/spread-summaries/spread_summary.json
  data/npi-summaries/npi_summary.json
  data/processed/uganda/*.csv, numerical_data_uganda_metadata.json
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
NPI = os.path.join(REPO, "data/npi-summaries/npi_summary.json")
UG_CASES = os.path.join(REPO, "data/processed/uganda/numerical_data_uganda_cases.csv")
UG_SNAP = os.path.join(REPO, "data/processed/uganda/numerical_data_uganda_numerical_values.csv")
UG_META = os.path.join(REPO, "data/processed/uganda/numerical_data_uganda_metadata.json")
OUT = os.path.join(REPO, "reasoning/2026-09-15_numbers-forecast-full_frame.json")

FORECAST_DATE = dt.date(2026, 9, 15)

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

bad = [(a, b) for a, b in zip(dates, dates[1:])
       if cum[b][0] < cum[a][0] or cum[b][1] < cum[a][1]]
print(f"  non-monotone pairs: {len(bad)} {bad}")

tail = [d for d in dates if (dates[-1] - d).days <= 45]
gaps = [(str(a), str(b), (b - a).days) for a, b in zip(tail, tail[1:]) if (b - a).days > 1]
print(f"  gaps in last 45 days: {gaps}")
consec = 1
for a, b in zip(dates[::-1], dates[::-1][1:]):
    if (a - b).days == 1:
        consec += 1
    else:
        break
print(f"  consecutive daily report-days ending at the anchor: {consec}")

# provenance of the two newest rows
meta = json.load(open(DRC_META))
gh = meta["github"]["files"]["insp_sitrep__national_cumulative_confirmed_cases__daily.csv"]
print(f"  GitHub mirror latest: {gh['latest_date']} = {gh['latest_value']}  ({gh['raw_url']})")
print(f"  INSP fallback: {meta['insp_fallback']['date']} "
      f"n{meta['insp_fallback']['report_number']} {meta['insp_fallback']['values']} "
      f"{meta['insp_fallback']['post_url']}")
for fb in meta["insp_gap_fallbacks"]:
    if fb["date"] >= "2026-09-11":
        print(f"  INSP gap fallback: {fb['date']} n{fb['report_number']} {fb['values']} {fb['post_url']}")

# --------------------------------------------------------------------------
# 2. Reconcile against the INSP SitRep narration in spread_summary.json
# --------------------------------------------------------------------------
spread = json.load(open(SPREAD))
drc_country = [r for r in spread if r.get("location") == "DRC"
               and r.get("location_level") == "country"][0]
text = drc_country["spread_description"]

MONTHS = {"January": 1, "February": 2, "March": 3, "April": 4, "May": 5, "June": 6,
          "July": 7, "August": 8, "September": 9, "October": 10}
# Split the narration into one segment per SitRep, then read the cumulative pair and
# the provincial breakdown out of each segment (the two appear in either order).
HEAD = re.compile(
    r"situation report N[°o]\s*0*(\d+)\s*for the reporting day of\s*(\d{1,2})\s+(\w+)\s+(\d{4})")
PROVS = ["Ituri", "North Kivu", "Haut-Uélé", "Tshopo", "Bas Uélé", "South Kivu", "Sud Ubangi"]
narr = {}
heads = list(HEAD.finditer(text))
for i, m in enumerate(heads):
    num, day, mon, yr = m.groups()
    if mon not in MONTHS:
        continue
    d = dt.date(int(yr), MONTHS[mon], int(day))
    seg = text[m.end(): heads[i + 1].start() if i + 1 < len(heads) else len(text)]
    # stop the segment at the next source's narration if one intervenes
    cut = re.search(r"(WHO's weekly external situation report|Africa CDC's executive situation)", seg)
    if cut:
        seg = seg[: cut.start()]
    cm = re.search(r"cumulative(?:\s+total)?(?:\s+since the start of the outbreak)?"
                   r"\s+(?:reaches|reaching|to)\s+([\d,  ]+?)\s+confirmed cases"
                   r"\s+and\s+([\d,  ]+?)\s+confirmed deaths", seg)
    if not cm:
        continue
    newc = re.search(r"records\s+(?:the arrival[^.]{0,160}?and\s+)?([\d,]+)\s+new confirmed cases", seg)
    prov = dict(re.findall(
        r"(Ituri|North Kivu|Haut-Uélé|Tshopo|Bas Uélé|South Kivu|Sud Ubangi)\s*\((\d+)\)", seg))
    narr[d] = {
        "sitrep": int(num),
        "cum_cases": int(cm.group(1).replace(",", "").replace(" ", "").replace(" ", "")),
        "cum_deaths": int(cm.group(2).replace(",", "").replace(" ", "").replace(" ", "")),
        "new_cases_narrated": int(newc.group(1).replace(",", "")) if newc else None,
        "provinces": {k: int(v) for k, v in prov.items()},
    }
print(f"\nINSP narration parsed for {len(narr)} report-days ({min(narr)} -> {max(narr)})")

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
        ok = n["cum_cases"] == cum[d][0] and n["cum_deaths"] == cum[d][1]
        mismatch += 0 if ok else 1
        print(f" {d}  n{n['sitrep']:>4}   {cum[d][0]:7d}   {n['cum_cases']:8d}"
              f"   {cum[d][1]:7d}   {n['cum_deaths']:8d}  {dC:3d}  "
              f"{str(n['new_cases_narrated']):>8}  {dD:3d}" + ("" if ok else "   <-- MISMATCH"))
    else:
        print(f" {d}  (no narration)   {cum[d][0]:7d}            {cum[d][1]:7d}"
              f"             {dC:3d}            {dD:3d}")
print(f"  mismatches in last 14 days: {mismatch}")

ANCHOR_DATE = dates[-1]
ANCHOR_C, ANCHOR_D = cum[ANCHOR_DATE]
print(f"\nANCHOR  DRC  {ANCHOR_DATE} ({ANCHOR_DATE.strftime('%A')})  cases={ANCHOR_C}  "
      f"deaths={ANCHOR_D}  cum CFR={ANCHOR_D / ANCHOR_C:.4%}")

# --------------------------------------------------------------------------
# 3. "Organic" daily new cases/deaths: fill gaps evenly, strip the 22-Jul lump
# --------------------------------------------------------------------------
LUMP_DATE = dt.date(2026, 7, 22)
LUMP_CASES, LUMP_DEATHS = 272, 174   # WHO quantification (context_summary.json)

daily_c, daily_d = {}, {}
for a, b in zip(dates, dates[1:]):
    n = (b - a).days
    dc = (cum[b][0] - cum[a][0]) / n
    dd = (cum[b][1] - cum[a][1]) / n
    for k in range(n):
        day = a + dt.timedelta(days=k + 1)
        daily_c[day] = dc
        daily_d[day] = dd
daily_c[LUMP_DATE] -= LUMP_CASES
daily_d[LUMP_DATE] -= LUMP_DEATHS
days = sorted(daily_c)


def block(d0, d1, series):
    return sum(v for k, v in series.items() if d0 < k <= d1)


# --------------------------------------------------------------------------
# 4. Sunday week-ending blocks (the outbreak's verified reporting week-ending)
# --------------------------------------------------------------------------
sundays = [d for d in days if d.weekday() == 6]
print("\nSunday week-ending blocks (organic, 22-Jul lump removed):")
print(" week ending    cases  deaths   caseratio  deathratio   kappa")
sun_blocks = []
for a, b in zip(sundays, sundays[1:]):
    if (b - a).days != 7:
        continue
    sun_blocks.append((b, block(a, b, daily_c), block(a, b, daily_d)))
for i, (b, c, k) in enumerate(sun_blocks):
    if i == 0:
        print(f" {b}  {c:7.0f} {k:7.0f}        -           -      {k / c:.3f}")
    else:
        pc, pk = sun_blocks[i - 1][1], sun_blocks[i - 1][2]
        print(f" {b}  {c:7.0f} {k:7.0f}     {c / pc:.3f}       {k / pk:.3f}   {k / c:.3f}")

# --------------------------------------------------------------------------
# 5. Non-overlapping 7-day blocks ending at the anchor (DOW-balanced)
# --------------------------------------------------------------------------
print("\nNon-overlapping 7-day blocks ending at the anchor (DOW-balanced):")
prev, ab = None, []
for j in range(7, -1, -1):
    b = ANCHOR_DATE - dt.timedelta(days=7 * j)
    a = b - dt.timedelta(days=7)
    c, k = block(a, b, daily_c), block(a, b, daily_d)
    r = f"{c / prev:.3f}" if prev else "  -  "
    print(f"  {a} -> {b}   cases {c:6.1f}  deaths {k:6.1f}   ratio {r}   kappa {k / c:.3f}")
    ab.append((b, c, k))
    prev = c

ratios = [math.log(ab[i][1] / ab[i - 1][1]) for i in range(1, len(ab))]
mr = sum(ratios) / len(ratios)
sd_r = (sum((x - mr) ** 2 for x in ratios) / (len(ratios) - 1)) ** 0.5
print(f"  sd(log weekly case ratio) over {len(ratios)} ratios = {sd_r:.4f}")
lr1 = math.log(ab[-1][1] / ab[-2][1])
lr2 = math.log(ab[-1][1] / ab[-3][1]) / 2
lr3 = math.log(ab[-1][1] / ab[-4][1]) / 3
print(f"  1-week log ratio  = {lr1:+.4f}/wk  (x{math.exp(lr1):.3f})")
print(f"  2-week mean       = {lr2:+.4f}/wk  (x{math.exp(lr2):.3f})")
print(f"  3-week mean       = {lr3:+.4f}/wk  (x{math.exp(lr3):.3f})")
# straight line through the 8 block totals
n8 = len(ab)
mx = sum(range(n8)) / n8
my = sum(b[1] for b in ab) / n8
slope = (sum((i - mx) * (ab[i][1] - my) for i in range(n8))
         / sum((i - mx) ** 2 for i in range(n8)))
print(f"  linear slope through the {n8} block totals = {slope:+.1f} cases/week on a mean of {my:.0f}")

# rolling 7-day totals
roll_c, roll_d = [], []
for end in days:
    if (end - days[0]).days < 7:
        continue
    roll_c.append((end, block(end - dt.timedelta(days=7), end, daily_c)))
    roll_d.append((end, block(end - dt.timedelta(days=7), end, daily_d)))
print("\nRolling 7-day organic totals, last 28 windows:")
print("  cases : " + " ".join(f"{c:.0f}" for _, c in roll_c[-28:]))
print("  deaths: " + " ".join(f"{k:.0f}" for _, k in roll_d[-28:]))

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
    sl = (sum((p[0] - mx) * (p[1] - my) for p in pts) / sum((p[0] - mx) ** 2 for p in pts))
    return sl * 7, math.exp(my - sl * mx) * 7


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
#    (2026-09-06 = SitRep n.115 is absent from the narration: its 82 cases are
#     allocated by the mean provincial share of the adjacent days 09-05/09-07)
# --------------------------------------------------------------------------
IMPUTE_DAY = dt.date(2026, 9, 6)
if IMPUTE_DAY not in narr:
    a, b = narr[dt.date(2026, 9, 5)], narr[dt.date(2026, 9, 7)]
    ta, tb = sum(a["provinces"].values()), sum(b["provinces"].values())
    tot06 = cum[IMPUTE_DAY][0] - cum[dt.date(2026, 9, 5)][0]
    share = {}
    for p in set(a["provinces"]) | set(b["provinces"]):
        share[p] = 0.5 * (a["provinces"].get(p, 0) / ta + b["provinces"].get(p, 0) / tb)
    imputed = {p: share[p] * tot06 for p in share}
    print(f"\n  2026-09-06 (n.115 not in the narration): {tot06} cases allocated by "
          f"the mean 09-05/09-07 share -> "
          + ", ".join(f"{p} {v:.1f}" for p, v in sorted(imputed.items(), key=lambda x: -x[1])))
else:
    imputed = {}

print("\nProvincial new confirmed cases, non-overlapping 7-day blocks ending at the anchor:")
prov_blocks = []
for j in range(4, -1, -1):
    b = ANCHOR_DATE - dt.timedelta(days=7 * j)
    a = b - dt.timedelta(days=7)
    tot = {p: 0.0 for p in PROVS}
    nd = 0
    for d, n in narr.items():
        if a < d <= b:
            nd += 1
            for p, v in n["provinces"].items():
                tot[p] += v
    if a < IMPUTE_DAY <= b and imputed:
        nd += 1
        for p, v in imputed.items():
            tot[p] += v
    prov_blocks.append((str(b), {p: round(v, 1) for p, v in tot.items()}, nd))
    print(f"  {a} -> {b}  ({nd} days)  "
          + "  ".join(f"{p} {tot[p]:.0f}" for p in PROVS if tot[p])
          + f"   total {sum(tot.values()):.0f}")

print("\n  week-on-week provincial ratios (last two complete blocks):")
t1, t2 = prov_blocks[-2][1], prov_blocks[-1][1]
for p in PROVS:
    if t1[p] > 0 and t2[p] > 0:
        print(f"    {p:12s} {t1[p]:6.1f} -> {t2[p]:6.1f}   x{t2[p] / t1[p]:.3f}"
              f"   log {math.log(t2[p] / t1[p]):+.4f}")
    elif t1[p] or t2[p]:
        print(f"    {p:12s} {t1[p]:6.1f} -> {t2[p]:6.1f}")
print("  North Kivu three-block log ratios: "
      + ", ".join(f"{math.log(prov_blocks[i][1]['North Kivu'] / prov_blocks[i-1][1]['North Kivu']):+.4f}"
                  for i in range(2, 5)))
print("  Ituri     three-block log ratios: "
      + ", ".join(f"{math.log(prov_blocks[i][1]['Ituri'] / prov_blocks[i-1][1]['Ituri']):+.4f}"
                  for i in range(2, 5)))

# --------------------------------------------------------------------------
# 8. Deaths / cases: contemporaneous and lag-solved kappa
# --------------------------------------------------------------------------
print("\nMarginal deaths per notified case (organic), trailing windows at the anchor:")
for w in (7, 14, 21, 28, 35):
    a = ANCHOR_DATE - dt.timedelta(days=w)
    c, k = block(a, ANCHOR_DATE, daily_c), block(a, ANCHOR_DATE, daily_d)
    print(f"  {w:2d} d: cases {c:7.1f}  deaths {k:7.1f}  kappa {k / c:.4f}")

print("\nLag-solved kappa, D_w = kappa*(0.65*C_w + 0.35*C_(w-1)), anchor-aligned blocks:")
ks = []
for i in range(1, len(ab)):
    Cw, Dw, Cp = ab[i][1], ab[i][2], ab[i - 1][1]
    kk = Dw / (0.65 * Cw + 0.35 * Cp)
    ks.append(kk)
    print(f"  block ending {ab[i][0]}  C={Cw:6.1f}  Cprev={Cp:6.1f}  D={Dw:6.1f}  kappa={kk:.4f}")
print(f"  mean of last 6 = {sum(ks[-6:]) / 6:.4f}; last 3 = {sum(ks[-3:]) / 3:.4f}; "
      f"last 2 = {sum(ks[-2:]) / 2:.4f}")

# --------------------------------------------------------------------------
# 9. Laboratory denominators, parsed from the INSP narration in npi_summary.json
# --------------------------------------------------------------------------
npi = json.load(open(NPI))
MON = {"August": 8, "September": 9}
NUMWORD = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7,
           "eight": 8, "nine": 9, "ten": 10, "eleven": 11, "twelve": 12, "thirteen": 13,
           "fourteen": 14, "fifteen": 15}


def num(s):
    s = s.strip().replace(",", "").replace(" ", "").replace(" ", "")
    return int(s) if s.isdigit() else NUMWORD.get(s.lower())


lab = {}
# form A: "<Province> recorded N new positive results ... among M new samples ... analysed"
formA = re.compile(r"(Ituri|North Kivu|Haut-Uele) (?:recorded )?([\w,]+)"
                   r"(?:[^.]{0,80}?)among ([\w,]+) (?:new )?samples? (?:received and )?analysed")
# form B: "M samples were received and analysed in <Province> (N positive, ...)"
formB = re.compile(r"([\d  ,]+) (?:samples were|in )?[^.]{0,40}?"
                   r"(?:analysed|analyzed) in (Ituri|North Kivu|Haut-Uele) \((\w[\w ]*) positive")
# form C: "N samples ... in <Province> (M positive, p%)" / "M in North Kivu (N positive, p%)"
formC = re.compile(r"([\d  ,]+) (?:samples (?:were )?(?:received and )?analys\w+ )?in "
                   r"(Ituri|North Kivu|Haut-Uele) \(([\w]+) positive")
sentA = re.compile(r"INSP reported that on (\d{1,2}) (August|September) 2026[,]? (.*?)$")
for rec in npi:
    for s in re.split(r"(?<=\.)\s+", rec.get("npi_description", "") or ""):
        m = sentA.match(s.strip())
        if not m or "sample" not in s:
            continue
        day, mon, body = m.groups()
        d = dt.date(2026, MON[mon], int(day))
        ent = lab.setdefault(d, {})
        for p, pos, samp in formA.findall(body):
            a, b = num(pos), num(samp)
            if a is not None and b is not None:
                ent[p] = (a, b)
        for samp, p, pos in formC.findall(body):
            a, b = num(pos), num(samp)
            if a is not None and b is not None and p not in ent:
                ent[p] = (a, b)

labdays = sorted(lab)
print(f"\nINSP laboratory record parsed from npi_summary.json ({len(lab)} days, "
      f"{min(lab)} -> {max(lab)}):")
for d in labdays[-10:]:
    print(f"  {d}  " + "  ".join(f"{p} {v[0]}/{v[1]}" for p, v in lab[d].items()))

print("\nDenominator test (in-repo framework: >=5 pp positivity change or >=20% volume change):")
W1 = [d for d in labdays if dt.date(2026, 8, 31) <= d <= dt.date(2026, 9, 5)]
W2 = [d for d in labdays if dt.date(2026, 9, 6) <= d <= dt.date(2026, 9, 12)]
print(f"  window A {W1[0]}..{W1[-1]} ({len(W1)} reported days), "
      f"window B {W2[0]}..{W2[-1]} ({len(W2)} reported days)")
print("  province      A pos/samples  A pos%  A/day |  B pos/samples  B pos%  B/day | "
      "vol change  pos-pt change")
labtest = {}
for p in ("Ituri", "North Kivu", "Haut-Uele"):
    a = [lab[d][p] for d in W1 if p in lab[d]]
    b = [lab[d][p] for d in W2 if p in lab[d]]
    if not a or not b:
        continue
    ap, asx = sum(x[0] for x in a), sum(x[1] for x in a)
    bp, bs = sum(x[0] for x in b), sum(x[1] for x in b)
    apd, bpd = asx / len(a), bs / len(b)
    labtest[p] = {"A_pos": ap, "A_samples": asx, "A_days": len(a),
                  "B_pos": bp, "B_samples": bs, "B_days": len(b),
                  "vol_change": bpd / apd - 1, "pos_pt_change": (bp / bs - ap / asx) * 100}
    print(f"  {p:12s} {ap:5d}/{asx:5d}  {ap / asx * 100:5.1f}%  {apd:5.1f} | "
          f"{bp:5d}/{bs:5d}  {bp / bs * 100:5.1f}%  {bpd:5.1f} | "
          f"{bpd / apd - 1:+7.1%}    {(bp / bs - ap / asx) * 100:+6.2f} pp")

# --------------------------------------------------------------------------
# 10. Uganda
# --------------------------------------------------------------------------
ug_rows = list(csv.DictReader(open(UG_CASES)))
ug_last_new = max(dt.date.fromisoformat(r["date"]) for r in ug_rows
                  if int(r["new_confirmed_cases"]) > 0)
ug_series_end = max(dt.date.fromisoformat(r["date"]) for r in ug_rows)
snap = list(csv.DictReader(open(UG_SNAP)))[-1]
ug_meta = json.load(open(UG_META))
UG_ANCHOR_DATE = dt.date.fromisoformat(snap["date"])
UG_C, UG_D = int(snap["cumulative_confirmed_cases"]), int(snap["cumulative_deaths"])
print(f"\nUGANDA anchor {UG_ANCHOR_DATE}: cases={UG_C} deaths={UG_D} "
      f"recoveries={snap['recoveries']} active_contacts={snap['active_contacts_under_follow_up']} "
      f"admissions={snap['current_admissions']} tested={snap['total_persons_tested']}")
print(f"  last new confirmed case {ug_last_new}; case series ends {ug_series_end}; "
      f"{(FORECAST_DATE - ug_last_new).days} days since last case; "
      f"dashboard '{ug_meta['dashboard_updated_relative']}'")

# --------------------------------------------------------------------------
# 11. Horizons
# --------------------------------------------------------------------------
d = FORECAST_DATE
while d.weekday() != 6:
    d += dt.timedelta(days=1)
H = [d + dt.timedelta(days=7 * i) for i in range(4)]
print("\nHorizons (Sunday week-endings on/after forecast_date):")
for i, hd in enumerate(H, 1):
    print(f"  +{i}  {hd} {hd.strftime('%A')}   DRC days_from_anchor={(hd - ANCHOR_DATE).days}"
          f"   Uganda days_from_anchor={(hd - UG_ANCHOR_DATE).days}")

# --------------------------------------------------------------------------
# 12. Write the frame
# --------------------------------------------------------------------------
frame = {
    "forecast_date": str(FORECAST_DATE),
    "drc": {
        "anchor_date": str(ANCHOR_DATE),
        "anchor_cases": ANCHOR_C,
        "anchor_deaths": ANCHOR_D,
        "anchor_cfr": ANCHOR_D / ANCHOR_C,
        "trailing7_cases_organic": ab[-1][1],
        "trailing7_deaths_organic": ab[-1][2],
        "anchor_blocks": [[str(b), c, k] for b, c, k in ab],
        "sunday_blocks": [[str(b), c, k] for b, c, k in sun_blocks],
        "sd_log_weekly_ratio": sd_r,
        "log_ratio_1wk": lr1, "log_ratio_2wk": lr2, "log_ratio_3wk": lr3,
        "linear_slope_cases_per_week": slope,
        "fits": fits,
        "dow": {names[i]: DOW[i] for i in range(7)},
        "prov_blocks": prov_blocks,
        "kappa_lag_solved": ks,
        "lab_denominator_test": labtest,
    },
    "uganda": {
        "anchor_date": str(UG_ANCHOR_DATE), "anchor_cases": UG_C, "anchor_deaths": UG_D,
        "last_new_case": str(ug_last_new), "series_end": str(ug_series_end),
        "days_since_last_case": (FORECAST_DATE - ug_last_new).days,
        "dashboard_updated_relative": ug_meta["dashboard_updated_relative"],
    },
    "horizons": [str(x) for x in H],
}
json.dump(frame, open(OUT, "w"), indent=1)
print(f"\nwrote {OUT}")
