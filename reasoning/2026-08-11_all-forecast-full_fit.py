#!/usr/bin/env python3
"""
2026-08-11 combined BDBV2026 forecast set -- STEP 1: data assembly and fits.

Every outbreak figure below is traced to an in-repo file:
  * data/processed/DRC_numerical_data_daily.csv                 (INSP national cumulative confirmed cases/deaths, by reporting day)
  * data/processed/DRC_numerical_data_daily_metadata.json       (provenance; report numbers / URLs / date labels)
  * data/processed/uganda/numerical_data_uganda_cases.csv       (Uganda daily new / cumulative confirmed cases)
  * data/processed/uganda/numerical_data_uganda_numerical_values.csv (Uganda snapshot incl. 2 confirmed deaths)
  * data/spread-summaries/spread_summary.json                   (INSP SitRep N deg 080-085 + Africa CDC briefs 77-82 narratives:
                                                                 the 2026-08-05 / -06 / -07 national cumulatives)
  * data/context-summaries/context_summary.json                 (WHO weekly sitreps 11 & 12: batch-reconciliation volumes)
No figure is taken from memory or from the web.

Run:  python3 reasoning/2026-08-11_all-forecast-full_fit.py
"""
import csv, json, datetime as dt, math, os
import numpy as np

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full/"
D = lambda s: dt.date.fromisoformat(s)

# ---------------------------------------------------------------- 1. DRC daily
rows = list(csv.DictReader(open(ROOT + "data/processed/DRC_numerical_data_daily.csv")))
daily = {}
for r in rows:
    c, d = r["national_cumulative_confirmed_cases"], r["national_cumulative_confirmed_deaths"]
    if c and d:
        daily[D(r["date"])] = (int(c), int(d))

# --- artifact removal -------------------------------------------------------
# 2026-08-06 row = (5, 53, 3, 4, 2): a failed SitRep-grid parse of INSP N deg 084
# (metadata.json insp_gap_fallbacks entry for 2026-08-06). Not cumulative national
# values -> drop.
ART = D("2026-08-06")
assert daily[ART] == (5, 53), daily[ART]
del daily[ART]

# --- date-label reconciliation ---------------------------------------------
# The GitHub mirror labels INSP SitRep N deg 085 as 2026-08-08, but INSP's own post
# (insp.cd/sitrep-n085-mvebdb-07-08-2026, recorded in the metadata insp_fallback
# block for date 2026-08-07) and Africa CDC executive brief No. 82 ("for the
# reporting date of 7 August 2026, reports 4,209 cumulative confirmed cases,
# 1,916 confirmed deaths", spread_summary.json record 0) both put those values on
# reporting day 2026-08-07.  National MoH / WHO-family sources outrank the
# aggregator's date label -> re-key 4209/1916 to 2026-08-07.
assert daily[D("2026-08-08")] == (4209, 1916)
del daily[D("2026-08-08")]
daily[D("2026-08-07")] = (4209, 1916)

# --- gap fills from the in-repo INSP SitRep narratives ---------------------
# spread_summary.json record 0 (DRC national), verbatim:
#   N deg 083 / reporting day 5 Aug 2026: 4,053 cumulative confirmed cases and 1,850
#     confirmed deaths (INSP; Africa CDC brief No. 80 gives 1,851 -> INSP retained)
#   N deg 084 / reporting day 6 Aug 2026: 4,120 cumulative confirmed cases and 1,887
#     confirmed deaths
daily[D("2026-08-05")] = (4053, 1850)
daily[D("2026-08-06")] = (4120, 1887)

dates = sorted(daily)
ANCHOR = dates[-1]
assert ANCHOR == D("2026-08-07"), ANCHOR
CUM_C, CUM_D = daily[ANCHOR]

FORECAST_DATE = D("2026-08-11")
# horizons = next four Sunday reporting week-endings on/after forecast_date
HORIZ = [D("2026-08-16"), D("2026-08-23"), D("2026-08-30"), D("2026-09-06")]
for h in HORIZ:
    assert h.weekday() == 6, h
DFA = [(h - ANCHOR).days for h in HORIZ]

print("=" * 78)
print("anchor", ANCHOR, "cum cases", CUM_C, "cum deaths", CUM_D,
      "cum CFR %.4f" % (CUM_D / CUM_C))
print("forecast_date", FORECAST_DATE, "horizons", [str(h) for h in HORIZ], "dfa", DFA)

# ------------------------------------------------ 2. daily new (interpolated)
newc, newd = {}, {}
for a, b in zip(dates[:-1], dates[1:]):
    gap = (b - a).days
    dc = (daily[b][0] - daily[a][0]) / gap
    dd = (daily[b][1] - daily[a][1]) / gap
    for i in range(1, gap + 1):
        newc[a + dt.timedelta(days=i)] = dc
        newd[a + dt.timedelta(days=i)] = dd

def wk_sum(series, end, days=7):
    return sum(series.get(end - dt.timedelta(days=i), 0.0) for i in range(days))

WEEKS = [D(s) for s in ("2026-06-28", "2026-07-05", "2026-07-12", "2026-07-19",
                        "2026-07-26", "2026-08-02")]
print("\n--- DRC reporting weeks (Mon-Sun), reported confirmed --------------")
print(f"{'wk_end':11s} {'iso':>3s} {'cumC':>6s} {'newC':>6s} {'cumD':>6s} {'newD':>5s} {'cumCFR':>7s}")
wkC, wkD = [], []
for w in WEEKS:
    cC = daily[w][0] if w in daily else None
    if cC is None:  # 2026-06-28 not a reporting day -> linear interpolation
        cC = round(daily[D("2026-06-27")][0] + (daily[D("2026-06-29")][0] - daily[D("2026-06-27")][0]) / 2)
        cD = round(daily[D("2026-06-27")][1] + (daily[D("2026-06-29")][1] - daily[D("2026-06-27")][1]) / 2)
    else:
        cD = daily[w][1]
    nC, nD = wk_sum(newc, w), wk_sum(newd, w)
    wkC.append(nC); wkD.append(nD)
    print(f"{str(w):11s} {w.isocalendar()[1]:3d} {cC:6d} {nC:6.0f} {cD:6d} {nD:5.0f} {cD/cC:7.4f}")

# week 32 (2026-08-03 .. 2026-08-09): only 5 reporting days observed (Mon-Fri)
W32_OBS_C = daily[D("2026-08-07")][0] - daily[D("2026-08-02")][0]
W32_OBS_D = daily[D("2026-08-07")][1] - daily[D("2026-08-02")][1]
print(f"{'2026-08-09':11s} {32:3d} {'':6s} {W32_OBS_C:6d}*{'':5s} {W32_OBS_D:5d}*  (Mon-Fri only, 5/7 days)")

# ---------------------------------- 3. right-truncation (day-of-week) factor
# Mon-Fri share of a complete reporting week, from the non-batch weeks 28, 29, 31.
mf = []
for w in (D("2026-07-12"), D("2026-07-19"), D("2026-08-02")):
    fri = w - dt.timedelta(days=2)
    mfC = wk_sum(newc, fri, 5); mfD = wk_sum(newd, fri, 5)
    mf.append((w, mfC / wk_sum(newc, w), mfD / wk_sum(newd, w)))
    print(f"  Mon-Fri share wk ending {w}: cases {mf[-1][1]:.3f} deaths {mf[-1][2]:.3f}")
MF_C = float(np.mean([m[1] for m in mf]))
MF_D = float(np.mean([m[2] for m in mf]))
W32_NOW_C = W32_OBS_C / MF_C
W32_NOW_D = W32_OBS_D / MF_D
print(f"  mean Mon-Fri share: cases {MF_C:.3f} deaths {MF_D:.3f}")
print(f"  week-32 full-week NOWCAST (reported basis): cases {W32_NOW_C:.0f} deaths {W32_NOW_D:.0f}")

# ------------------------------------------------- 4. batch / retrospective
# WHO weekly sitrep 11 (data to 2026-07-26, context_summary.json): "of the 839
# additional confirmed cases and 470 additional confirmed deaths reported since
# 19 July, 272 cases and 174 deaths were identified through retrospective data
# reconciliation".
BATCH30 = (272, 174)
# WHO weekly sitrep 12 (data to 2026-08-02): the 16.6% / 18.8% rises were lower
# "because that week included a large retrospective data reconciliation that did
# not recur" -> week 31 organic on cases; documented retrospective death units on
# 2026-08-02 = 9 (North Kivu) + 4 (Haut-Uele 30->34).
BATCH31 = (0, 13)
# week 32: documented corrections are small (North Kivu provincial total exceeded
# its health-zone sum by 2 death units, corrected 4 Aug; the 6 Aug deck announces
# 15 new deaths on the cover against a +37 cumulative move) -> allow 2% cases,
# 5% deaths.
BATCH32 = (0.02 * W32_NOW_C, 0.05 * W32_NOW_D)

orgC = [wkC[i] for i in range(len(wkC))]
orgD = [wkD[i] for i in range(len(wkD))]
orgC[4] -= BATCH30[0]; orgD[4] -= BATCH30[1]
orgC[5] -= BATCH31[0]; orgD[5] -= BATCH31[1]
orgC.append(W32_NOW_C - BATCH32[0]); orgD.append(W32_NOW_D - BATCH32[1])
lbl = [str(w) for w in WEEKS] + ["2026-08-09*"]
print("\n--- organic (batch-stripped, truncation-adjusted) weekly ----------")
for l, a, b in zip(lbl, orgC, orgD):
    print(f"  {l:12s} cases {a:7.1f}  deaths {b:7.1f}")

# --------------------------------------------------------- 5. growth windows
def loglin(y):
    y = np.asarray(y, float); t = np.arange(len(y))
    return float(np.polyfit(t, np.log(y), 1)[0])

print("\n--- weekly log-linear growth on organic cases ---------------------")
for n in (5, 4, 3, 2):
    print(f"  last {n} weeks: r = {loglin(orgC[-n:]):+.4f} /wk")
print("\n--- weekly log-linear growth on organic deaths --------------------")
for n in (5, 4, 3, 2):
    print(f"  last {n} weeks: r = {loglin(orgD[-n:]):+.4f} /wk")

# ---- provincial decomposition (INSP daily provincial confirmations, in-repo)
# spread_summary.json record 0 / context_summary.json:
#   30 Jul Ituri 52 NK 15 HU  6 | 31 Jul Ituri 53 NK 12 HU 4 | 1 Aug Ituri 49 NK 22 HU 3
#    2 Aug Ituri 39 NK 18 HU  1 |  3 Aug Ituri 58 NK 12 HU 2 | 4 Aug Ituri 85 NK 10 HU 4
#    5 Aug total 80, NK 13.8% of the day (~11), HU 7 lab positives, Tshopo 1 -> Ituri ~61
#    6 Aug Ituri 42 NK 11 HU 13 Tshopo 1 | 7 Aug Ituri 73 NK 12 HU 4
prov32 = {"Ituri": 58 + 85 + 61 + 42 + 73, "North Kivu": 12 + 10 + 11 + 11 + 12,
          "Haut-Uele": 2 + 4 + 7 + 13 + 4, "Tshopo": 0 + 0 + 1 + 1 + 0}
assert sum(prov32.values()) == W32_OBS_C, (prov32, W32_OBS_C)
# week-31 provincial totals: North Kivu 101 stated by INSP for 4 Aug ("week 31 was
# North Kivu's highest week since the beginning of the outbreak with 101 cases
# notified after 82 in week 30"); Haut-Uele 22 and Tshopo 2 from the daily lines;
# Ituri = national 540 - 101 - 22 - 2.
prov31 = {"North Kivu": 101, "Haut-Uele": 22, "Tshopo": 2, "Ituri": 540 - 101 - 22 - 2}
print("\n--- provincial weekly cases: week 31 vs week-32 nowcast -----------")
tot32 = 0.0
for p in ("Ituri", "North Kivu", "Haut-Uele", "Tshopo"):
    n32 = prov32[p] / MF_C
    tot32 += n32
    print(f"  {p:11s} wk31 {prov31[p]:5d}  wk32~ {n32:6.1f}  ratio {n32/max(prov31[p],1):+.3f}"
          f"  (share wk31 {prov31[p]/540:.3f})")
print(f"  {'TOTAL':11s} wk31 {540:5d}  wk32~ {tot32:6.1f}  ratio {tot32/540:.3f}")
wgt = sum((prov31[p] / 540) * math.log(max(prov32[p] / MF_C, 0.5) / max(prov31[p], 1))
          for p in prov31)
print(f"  share-weighted log growth wk31->wk32: {wgt:+.4f} /wk")

# --------------------------------------- 6. Rt proxy (Wallinga & Lipsitch 2007)
# gamma generation interval, mean 15.3 d, SD 9.3 d (WHO Ebola Response Team,
# NEJM 2014).  R = (1 + r*b)^a with a = (mu/sd)^2, b = sd^2/mu, r per DAY.
MU, SD = 15.3, 9.3
a, b = (MU / SD) ** 2, SD ** 2 / MU
def r2R(r_wk):
    return (1 + (r_wk / 7) * b) ** a
print("\n--- r -> Rt (gamma GI mean 15.3 d SD 9.3 d) ------------------------")
for r in (-0.05, 0.0, 0.02, 0.035, 0.05, 0.10, 0.15):
    print(f"  r = {r:+.3f}/wk -> Rt = {r2R(r):.3f}"
          + (f"  doubling {math.log(2)/r:6.1f} wk" if r > 0 else ""))

# ----------------------------------------------------- 7. CFR functional fit
print("\n--- weekly deaths / (0.55*cases_{k-1} + 0.45*cases_k), organic -----")
vals = []
for i in range(1, len(orgC)):
    den = 0.55 * orgC[i - 1] + 0.45 * orgC[i]
    v = orgD[i] / den
    vals.append(v)
    print(f"  {lbl[i]:12s} {orgD[i]:7.1f} / {den:7.1f} = {v:.4f}")
print(f"  mean of last 3: {np.mean(vals[-3:]):.4f}   last 4: {np.mean(vals[-4:]):.4f}")

# ------------------------------------------------------------- 8. dispersion
res = []
for n in (4, 5):
    y = np.log(np.asarray(orgC[-n:], float)); t = np.arange(n)
    p = np.polyfit(t, y, 1); res.append(float(np.std(y - np.polyval(p, t), ddof=1)))
print(f"\n--- residual SD of log organic weekly cases: {res} -> NB size ~ {1/np.mean(res)**2:.0f}")

# ------------------------------------------------------------------ 9. Uganda
ug = list(csv.DictReader(open(ROOT + "data/processed/uganda/numerical_data_uganda_cases.csv")))
last_new = max(D(r["date"]) for r in ug if int(r["new_confirmed_cases"]) > 0)
ug_cum = int(ug[-1]["cumulative_confirmed_cases"])
snap = list(csv.DictReader(open(ROOT + "data/processed/uganda/numerical_data_uganda_numerical_values.csv")))[-1]
print("\n--- Uganda ---------------------------------------------------------")
print(f"  series ends {ug[-1]['date']}, cumulative confirmed cases {ug_cum},"
      f" confirmed deaths {snap['cumulative_deaths']}")
print(f"  last day with a new confirmed case {last_new}"
      f"  ({(ANCHOR-last_new).days} days before the anchor)")
print(f"  imported {snap['imported_cases']} / local {snap['local_cases']},"
      f" recoveries {snap['recoveries']}, contacts listed {snap['contacts_listed_all_time']},"
      f" completed 21-day follow-up {snap['contacts_completed_21_day_follow_up']},"
      f" active contacts {snap['active_contacts_under_follow_up']},"
      f" persons tested {snap['total_persons_tested']}")

# Uganda importation hazard.  Period 1: 15 detected importations 2026-05-11
# (index case admitted Kampala) .. 2026-06-19 (last importation entered Uganda).
# Period 2: zero importations from 2026-06-19 to the anchor.
p1 = (D("2026-06-19") - D("2026-05-11")).days / 7
p2 = (ANCHOR - D("2026-06-19")).days / 7
print(f"  period 1: 15 importations / {p1:.2f} wk = {15/p1:.2f} per week")
print(f"  period 2: 0 importations / {p2:.2f} wk"
      f" -> Jeffreys Gamma(0.5, 1/{p2:.2f}): mean {0.5/p2:.4f},"
      f" median {0.5*1.0/p2*0.4549/0.5:.4f} (approx), 95th {1.9207/2/p2:.4f}")
from scipy import stats
post = stats.gamma(0.5, scale=1.0 / p2)
print(f"     exact: mean {post.mean():.4f} median {post.median():.4f}"
      f" q95 {post.ppf(0.95):.4f} q75 {post.ppf(0.75):.4f}")

# --------------------------------------------------- 10. cross-border volumes
poe = list(csv.DictReader(open(ROOT + "data/raw/bdbv2026_mobility_data/data/"
                               "cross-border-movements/processed/cross_border__poe_passengers__static.csv")))
tot = sum(float(r["mean_daily_passengers"]) for r in poe)
print("\n--- Uganda-bound point-of-entry passenger volumes (in-repo mirror) -")
for r in sorted(poe, key=lambda x: -float(x["mean_daily_passengers"])):
    print(f"  {r['nom']:12s} {float(r['mean_daily_passengers']):7.0f}/day"
          f"  {float(r['mean_weekly_passengers']):8.0f}/wk   {r['poe_names']}")
print(f"  TOTAL {tot:.0f} passengers/day into Uganda across 7 DRC border health zones")

json.dump({"anchor_date": str(ANCHOR), "cum_cases": CUM_C, "cum_deaths": CUM_D,
           "forecast_date": str(FORECAST_DATE), "horizons": [str(h) for h in HORIZ],
           "days_from_anchor": DFA, "weekly_organic_cases": orgC,
           "weekly_organic_deaths": orgD, "week_labels": lbl,
           "w32_obs_cases": W32_OBS_C, "w32_obs_deaths": W32_OBS_D,
           "mf_share_cases": MF_C, "mf_share_deaths": MF_D,
           "w32_nowcast_cases": W32_NOW_C, "w32_nowcast_deaths": W32_NOW_D,
           "uganda_cum_cases": ug_cum, "uganda_cum_deaths": int(snap["cumulative_deaths"]),
           "poe_daily_total": tot},
          open(ROOT + "reasoning/2026-08-11_all-forecast-full_fit.json", "w"), indent=1)
print("\nwrote reasoning/2026-08-11_all-forecast-full_fit.json")
