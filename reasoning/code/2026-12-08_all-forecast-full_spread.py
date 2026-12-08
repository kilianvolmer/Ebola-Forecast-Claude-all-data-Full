#!/usr/bin/env python3
"""
2026-12-08 combined forecast — Deliverable 3.3 (cross-border spillover from DRC).

Nine land-border neighbours + ANY_NEIGHBOUR.  The weekly ANY hazard kappa is a
Gamma-Poisson posterior on the event-free stretch since Uganda's last confirmed case,
scaled by current DRC incidence; it is then allocated across neighbours by a
pressure x movement x detection x exit-leak model with sub-linear exponents.

Run with /usr/local/bin/python3.13 (numpy).
Outputs  forecasts/all/spread/2026-12-08_full.csv
         reasoning/code/2026-12-08_all-forecast-full_spread.json
"""
import json, math, os, csv, datetime as dt
import numpy as np

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
CODE = os.path.join(ROOT, "reasoning", "code")
TAG  = "2026-12-08_all-forecast-full"
FRAME = json.load(open(os.path.join(CODE, TAG + "_frame.json")))

FORECAST_DATE = FRAME["forecast_date"]
CUTOFF        = dt.date.fromisoformat(FRAME["information_cutoff"])
ANCHOR_DATE   = FRAME["anchor_date"]
HZ            = FRAME["horizon_dates"]
DFA           = FRAME["days_from_anchor"]
ANCHOR_WEEK   = FRAME["weeks"][-1]["cases"]            # 480 confirmed cases in the anchor week

SEED, N = 20261208, 600_000

# ---------------------------------------------------------------- base rate (§6.1)
UGANDA_LAST_CASE = dt.date(2026, 6, 21)      # data/processed/uganda/numerical_data_uganda_cases.csv
EVENT_FREE_DAYS  = (dt.date.fromisoformat(ANCHOR_DATE) - UGANDA_LAST_CASE).days
EVENT_FREE_WEEKS = EVENT_FREE_DAYS / 7.0
OBS_EVENTS       = 0.60        # Kenya + Nigeria index cases, both via Uganda, neither confirmed there
PRIOR_A, PRIOR_B = 1.2, 9.0    # Gamma prior on the weekly ANY hazard
KAPPA_UPLIFT     = 1.10
INCIDENCE_EXP    = 0.65

# mean weekly DRC confirmed cases over the event-free stretch, from the in-repo series
import csv as _csv
rows = list(_csv.DictReader(open(os.path.join(ROOT, "data/processed/DRC_numerical_data_daily.csv"))))
cum = {dt.date.fromisoformat(r["date"]): int(r["national_cumulative_confirmed_cases"])
       for r in rows if r["national_cumulative_confirmed_cases"]}
c0 = cum[max(d for d in cum if d <= UGANDA_LAST_CASE)]
c1 = cum[dt.date.fromisoformat(ANCHOR_DATE)]
MEAN_WEEKLY = (c1 - c0) / EVENT_FREE_DAYS * 7.0

kappa_raw = (PRIOR_A + OBS_EVENTS) / (PRIOR_B + EVENT_FREE_WEEKS)
inc_scale = (ANCHOR_WEEK / MEAN_WEEKLY) ** INCIDENCE_EXP
KAPPA     = KAPPA_UPLIFT * kappa_raw * inc_scale

# ---------------------------------------------------------------- allocation (§6.2)
NEIGHBOURS = ["Angola","Burundi","Central African Republic","Republic of the Congo","Rwanda",
              "South Sudan","Tanzania","Uganda","Zambia"]

# ---- province share of the anchor week's national confirmed cases (Dirichlet centres) ----
# 2026-12-08: the split is now MEASURED, not judged.  _externals.py differences the ECDC
# province tables of 2026-11-26 (data to 2026-11-24) and 2026-12-03 (data to 2026-12-01),
# whose NATIONAL totals reproduce the in-repo series exactly at both dates, and takes the
# province shares of the latest ECDC week, blended with the preceding (8-day) window.
#   latest week  : North Kivu 0.540, Ituri 0.389, Haut-Uele 0.054, Tshopo 0.017, others 0
#   preceding    : North Kivu 0.495, Ituri 0.443, Haut-Uele 0.056, Tshopo 0.006, others 0
# NORTH KIVU IS NOW THE LEADING PROVINCE FOR INCIDENCE, which is the single largest change
# in this deliverable: North Kivu is the province that carries the two busiest measured
# crossings into Uganda (Kamango/Busunga 9 158 and Mutwanga/Mpondwe 7 326 passengers a week).
EXT = json.load(open(os.path.join(CODE, TAG + "_externals.json")))
SHARE_W_LATEST = 0.70          # weight on the latest ECDC week against the one before
ZERO_PROV_FLOOR = 0.002        # provinces with no new confirmed case in either ECDC week
_map = {"Ituri": "Ituri", "North Kivu": "Nord-Kivu", "Haut-Uele": "Haut-Uele",
        "Tshopo": "Tshopo", "Nord-Ubangi": "Nord Ubangi", "Bas-Uele": "Bas-Uele",
        "Sud-Ubangi": "Sud Ubangi"}
_lat = EXT["province_case_shares_latest_week"]
_prv = EXT["province_case_shares_prev_week"]
PROV_SHARE = {}
for k, e in _map.items():
    v = SHARE_W_LATEST * _lat[e] + (1 - SHARE_W_LATEST) * _prv[e]
    PROV_SHARE[k] = max(v, ZERO_PROV_FLOOR)
_z = sum(PROV_SHARE.values())
PROV_SHARE = {k: v / _z for k, v in PROV_SHARE.items()}
DIRICHLET_CONC = 120.0
# province under-ascertainment multiplier: reported cases -> true border pressure
PROV_UNDERASC = {"Ituri":1.00, "North Kivu":1.15, "Haut-Uele":1.60, "Tshopo":1.80,
                 "Nord-Ubangi":2.80, "Bas-Uele":2.40, "Sud-Ubangi":2.30}
# share of a province's cases arising in health zones adjoining neighbour i
BORDER_SHARE = {
    # Ituri -> Uganda lifted 0.23 -> 0.25: MAHAGI is active again in the zone register with a
    # confirmed case on 2026-12-01 (it had been quiet since 2026-11-04) and carries the measured
    # Goli crossing (4 150 passengers/wk); Aru stayed active to 2026-11-27 and Ariwara to
    # 2026-11-24, the two Aru-territory zones carrying Vurra (3 964/wk) and Odramacaku
    # (3 137/wk).  Against that, Tchomia's last confirmed case is still 2026-10-29.
    # North Kivu held at 0.64: Beni, Oicha, Mutwanga, Kyondo, Mabalako, Kalunguta and
    # Musienene are all active to 2026-12-05 on the Mutwanga-Beni-Oicha axis.
    "Uganda":                   {"Ituri":0.25, "North Kivu":0.64},
    # Ituri -> South Sudan lifted 0.10 -> 0.11 for the same reason: Aru territory (Aru, Ariwara)
    # is the Ituri ground that faces South Sudan, and both zones are active at the anchor.
    "South Sudan":              {"Ituri":0.11, "Haut-Uele":0.34, "Bas-Uele":0.10},
    # Rwanda 0.06 -> 0.07 on Kibirizi (Rutshuru territory) becoming newly active on 2026-11-22,
    # the first North Kivu zone south of Lubero to notify since May.
    "Rwanda":                   {"North Kivu":0.07},
    "Central African Republic": {"Bas-Uele":0.60, "Nord-Ubangi":0.85, "Sud-Ubangi":0.40,
                                 "Haut-Uele":0.08, "Tshopo":0.05},
    "Republic of the Congo":    {"Nord-Ubangi":0.15, "Sud-Ubangi":0.40, "Tshopo":0.15},
    "Burundi":                  {}, "Tanzania": {}, "Zambia": {}, "Angola": {},
}
PRESSURE_FLOOR_FRAC = 0.008          # floor of the national weekly count: no neighbour is zero
# Province-level floor on weekly CONFIRMED-case pressure, used where the prevalent confirmed
# caseload in isolation implies more border pressure than the week's new confirmations do.
# Nord-Ubangi: cut again 4.0 -> 2.5.  The ECDC province tables show the province at exactly
# 10 cumulative confirmed cases on 2026-11-16, 2026-11-24 AND 2026-12-01 - no new confirmed
# case for more than a fortnight - and INSP reports 9 suspected cases in isolation and NO
# confirmed case under care on 2026-12-05.  The residual 2.5/week stands for the suspect
# pipeline on the Ubangi, not for a prevalent confirmed caseload.
PROV_MIN_WEEKLY = {"Nord-Ubangi": 2.5}
# weekly passengers DRC -> Uganda, data/raw/bdbv2026_mobility_data (Ituri 13 097 + N Kivu 17 403)
# Burundi lifted 0.25 -> 0.27 on the documented organised movements through South Kivu
# (1 008 Congolese repatriated from Burundi on 2026-11-26; 52 Burundians repatriated
# on 2026-11-25) and the UNHCR October-2026 stock of 148 489 Congolese refugees in Burundi.
MOVEMENT = {"Uganda":1.00, "Rwanda":0.45, "Burundi":0.27, "South Sudan":0.22,
            "Republic of the Congo":0.16, "Central African Republic":0.14,
            "Tanzania":0.10, "Zambia":0.08, "Angola":0.08}
ENTRY_RESTRICTION = {n: 1.00 for n in NEIGHBOURS}
ENTRY_RESTRICTION["Uganda"] = 0.70   # formal-crossing measures only; informal movement reported rising
DETECTION = {"Uganda":0.86, "Rwanda":0.80, "Burundi":0.55, "Tanzania":0.55, "Zambia":0.55,
             "Republic of the Congo":0.50, "Central African Republic":0.50,
             "Angola":0.45, "South Sudan":0.35}
EXIT_LEAK = {"Central African Republic":0.95, "Republic of the Congo":0.85, "South Sudan":0.75,
             "Burundi":0.70, "Tanzania":0.70, "Zambia":0.70, "Angola":0.70,
             "Uganda":0.55, "Rwanda":0.55}
PRESSURE_EXP, MOVEMENT_EXP = 0.65, 0.75

# ---------------------------------------------------------------- local transmission (§6.3)
P_ONWARD = {"South Sudan":0.40, "Central African Republic":0.38, "Republic of the Congo":0.32,
            "Uganda":0.30, "Burundi":0.27, "Rwanda":0.26, "Tanzania":0.22, "Zambia":0.20,
            "Angola":0.20}
CONFIRM_BY_LAG = [0.03, 0.20, 0.50, 0.72]       # P(an onward case is confirmed within m weeks)

SHARED_FACTOR_LOG_SD = 0.45                      # one common lognormal factor on every hazard

# ---------------------------------------------------------------- hazard exposure per horizon
# the exposure window opens at the INFORMATION CUTOFF, not at the anchor
WEEKS = [max(0.0, (dt.date.fromisoformat(h) - CUTOFF).days / 7.0) for h in HZ]

rng = np.random.default_rng(SEED)

# Dirichlet draws of the province split
provs = list(PROV_SHARE)
alpha = np.array([PROV_SHARE[p] * DIRICHLET_CONC for p in provs])
pshare = rng.dirichlet(alpha, N)

pressure = {}
floor = PRESSURE_FLOOR_FRAC * ANCHOR_WEEK
for nb in NEIGHBOURS:
    bs = BORDER_SHARE[nb]
    v = np.zeros(N)
    for j, p in enumerate(provs):
        if p in bs:
            w = np.maximum(ANCHOR_WEEK * pshare[:, j], PROV_MIN_WEEKLY.get(p, 0.0))
            v += w * bs[p] * PROV_UNDERASC[p]
    pressure[nb] = np.maximum(v, floor)

w_raw = {nb: (pressure[nb] ** PRESSURE_EXP)
             * ((MOVEMENT[nb] * ENTRY_RESTRICTION[nb]) ** MOVEMENT_EXP)
             * DETECTION[nb] * EXIT_LEAK[nb] for nb in NEIGHBOURS}
tot = sum(w_raw.values())
lam = {nb: KAPPA * w_raw[nb] / tot for nb in NEIGHBOURS}      # per week, per path

zeta = np.exp(rng.normal(-0.5 * SHARED_FACTOR_LOG_SD ** 2, SHARED_FACTOR_LOG_SD, N))

P_imp = {nb: [] for nb in NEIGHBOURS}
P_loc = {nb: [] for nb in NEIGHBOURS}
surv_any = [np.ones(N) for _ in range(4)]
loc_none = [np.ones(N) for _ in range(4)]

for nb in NEIGHBOURS:
    l = lam[nb] * zeta
    for k in range(4):
        P_imp[nb].append(1.0 - np.exp(-l * WEEKS[k]))
    # local transmission: first import in sub-interval j, then onward + confirmation by k
    pl = [np.zeros(N) for _ in range(4)]
    for k in range(4):
        acc = np.zeros(N)
        for j in range(k + 1):
            lo = WEEKS[j - 1] if j > 0 else 0.0
            hi = WEEKS[j]
            p_first = np.exp(-l * lo) - np.exp(-l * hi)      # first import inside (lo, hi]
            acc += p_first * P_ONWARD[nb] * CONFIRM_BY_LAG[k - j]
        pl[k] = np.minimum(acc, P_imp[nb][k])
    for k in range(4):
        P_loc[nb].append(pl[k])
        surv_any[k] = surv_any[k] * np.exp(-lam[nb] * zeta * WEEKS[k])
        loc_none[k] = loc_none[k] * (1.0 - pl[k])

res = {}
for nb in NEIGHBOURS:
    res[nb] = {"imported_case": [float(P_imp[nb][k].mean()) for k in range(4)],
               "local_transmission": [float(P_loc[nb][k].mean()) for k in range(4)]}
res["ANY_NEIGHBOUR"] = {
    "imported_case": [float((1.0 - surv_any[k]).mean()) for k in range(4)],
    "local_transmission": [float((1.0 - loc_none[k]).mean()) for k in range(4)]}

# ---------------------------------------------------------------- write, with the guarantees
def fix(seq):
    out, prev = [], 0.0
    for v in seq:
        x = max(round(v, 3), 0.001, prev)
        out.append(x); prev = x
    return out

final = {}
for nb in NEIGHBOURS + ["ANY_NEIGHBOUR"]:
    imp = fix(res[nb]["imported_case"])
    loc = fix(res[nb]["local_transmission"])
    loc = [min(l, i) for l, i in zip(loc, imp)]
    for k in range(1, 4):
        loc[k] = max(loc[k], loc[k - 1])
    final[nb] = {"imported_case": imp, "local_transmission": loc}

# ANY bounds, enforced on the ROUNDED values
for ev in ("imported_case", "local_transmission"):
    for k in range(4):
        mx = max(final[nb][ev][k] for nb in NEIGHBOURS)
        sm = min(1.0, sum(final[nb][ev][k] for nb in NEIGHBOURS))
        final["ANY_NEIGHBOUR"][ev][k] = round(min(max(final["ANY_NEIGHBOUR"][ev][k], mx), sm), 3)
    for k in range(1, 4):
        final["ANY_NEIGHBOUR"][ev][k] = max(final["ANY_NEIGHBOUR"][ev][k],
                                            final["ANY_NEIGHBOUR"][ev][k - 1])

path = os.path.join(ROOT, "forecasts/all/spread", FORECAST_DATE + "_full.csv")
os.makedirs(os.path.dirname(path), exist_ok=True)
with open(path, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["forecast_date","anchor_date","days_from_anchor","source_countries",
                "neighbour_country","event","horizon","horizon_date","probability"])
    for nb in NEIGHBOURS + ["ANY_NEIGHBOUR"]:
        for ev in ("imported_case","local_transmission"):
            for k in range(4):
                w.writerow([FORECAST_DATE, ANCHOR_DATE, DFA[k], "DRC", nb, ev,
                            "+%d" % (k + 1), HZ[k], "%.3f" % final[nb][ev][k]])

diag = dict(
    base=dict(uganda_last_case=UGANDA_LAST_CASE.isoformat(), event_free_days=EVENT_FREE_DAYS,
              event_free_weeks=EVENT_FREE_WEEKS, obs_events=OBS_EVENTS,
              prior=[PRIOR_A, PRIOR_B], kappa_raw=kappa_raw,
              mean_weekly_cases_over_stretch=MEAN_WEEKLY, anchor_week_cases=ANCHOR_WEEK,
              incidence_scaling=inc_scale, kappa_uplift=KAPPA_UPLIFT, kappa=KAPPA,
              hazard_weeks_by_horizon=WEEKS),
    allocation=dict(province_share=PROV_SHARE, dirichlet_conc=DIRICHLET_CONC,
                    province_underascertainment=PROV_UNDERASC, border_share=BORDER_SHARE,
                    movement=MOVEMENT, entry_restriction=ENTRY_RESTRICTION,
                    detection=DETECTION, exit_leak=EXIT_LEAK,
                    pressure_exp=PRESSURE_EXP, movement_exp=MOVEMENT_EXP,
                    pressure_floor_frac=PRESSURE_FLOOR_FRAC,
                    province_min_weekly=PROV_MIN_WEEKLY,
                    share_of_kappa={nb: float((lam[nb] / KAPPA).mean()) for nb in NEIGHBOURS}),
    local=dict(p_onward=P_ONWARD, confirm_by_lag=CONFIRM_BY_LAG),
    dependence=dict(shared_factor_log_sd=SHARED_FACTOR_LOG_SD),
    raw=res, written=final,
    any_bounds={ev: {"max": [max(final[nb][ev][k] for nb in NEIGHBOURS) for k in range(4)],
                     "any": final["ANY_NEIGHBOUR"][ev],
                     "sum": [round(sum(final[nb][ev][k] for nb in NEIGHBOURS), 3) for k in range(4)]}
                for ev in ("imported_case","local_transmission")},
)
json.dump(diag, open(os.path.join(CODE, TAG + "_spread.json"), "w"), indent=1)

print("event-free %d days (%.3f wk); kappa_raw %.5f; mean weekly %.1f -> anchor week %d; "
      "incidence scaling %.4f; kappa %.5f/wk" %
      (EVENT_FREE_DAYS, EVENT_FREE_WEEKS, kappa_raw, MEAN_WEEKLY, ANCHOR_WEEK, inc_scale, KAPPA))
print("hazard weeks by horizon", [round(w, 3) for w in WEEKS])
print("\nshare of kappa:")
for nb, s in sorted(diag["allocation"]["share_of_kappa"].items(), key=lambda x: -x[1]):
    print("   %-26s %6.2f%%" % (nb, 100 * s))
print("\n%-26s %-30s %s" % ("neighbour", "imported_case", "local_transmission"))
for nb in NEIGHBOURS + ["ANY_NEIGHBOUR"]:
    print("%-26s %-30s %s" % (nb, final[nb]["imported_case"], final[nb]["local_transmission"]))
print("\nANY bounds:", json.dumps(diag["any_bounds"]))
