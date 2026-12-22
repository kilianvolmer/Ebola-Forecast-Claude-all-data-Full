#!/usr/bin/env python3
"""
2026-12-22 combined forecast — Deliverable 3.3 (cross-border spillover from DRC).

Nine land-border neighbours + ANY_NEIGHBOUR.  The weekly ANY hazard kappa is a Gamma-Poisson
posterior on the event-free stretch since Uganda's last confirmed case, scaled by current DRC
incidence; it is then allocated across neighbours by a
pressure x movement x entry-restriction x detection x exit-leak model with sub-linear exponents.

Run with /usr/local/bin/python3.13 (numpy).
Outputs  forecasts/all/spread/2026-12-22_full.csv
         reasoning/code/2026-12-22_all-forecast-full_spread.json
"""
import json, math, os, csv, datetime as dt
import numpy as np

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
CODE = os.path.join(ROOT, "reasoning", "code")
TAG  = "2026-12-22_all-forecast-full"
FRAME = json.load(open(os.path.join(CODE, TAG + "_frame.json")))
EXT   = json.load(open(os.path.join(CODE, TAG + "_externals.json")))

FORECAST_DATE = FRAME["forecast_date"]
CUTOFF        = dt.date.fromisoformat(FRAME["information_cutoff"])
ANCHOR_DATE   = FRAME["anchor_date"]
HZ            = FRAME["horizon_dates"]
DFA           = FRAME["days_from_anchor"]
ANCHOR_WEEK   = FRAME["weeks"][-1]["cases"]            # 408 confirmed cases in the anchor week

SEED, N = 20261222, 600_000

# ---------------------------------------------------------------- base rate (section 6.1)
UGANDA_LAST_CASE = dt.date(2026, 6, 21)      # data/processed/uganda/numerical_data_uganda_cases.csv
EVENT_FREE_DAYS  = (dt.date.fromisoformat(ANCHOR_DATE) - UGANDA_LAST_CASE).days
EVENT_FREE_WEEKS = EVENT_FREE_DAYS / 7.0
OBS_EVENTS       = 0.60        # Kenya + Nigeria index cases, both via Uganda, neither a
                               #   land-border neighbour; counted at 0.3 each
PRIOR_A, PRIOR_B = 1.2, 9.0    # Gamma prior on the weekly ANY hazard
# KAPPA_UPLIFT 1.15 -> 1.18.  The only MEASURED movement signal inside this window points up:
# Flowminder's Vodacom brief (18 December 2026) puts about 10.5% of the subscribers of the 71
# affected health zones away from their usual zone on a given day between 23 December and
# 4 January against 9.4% ordinarily (+11% and +13% in the two analysed end-of-year periods),
# with Mandima at 13.6% -> 22.7%; the rise starts about 20 December and ends in the first week
# of January, so it covers +1 to +3 almost exactly.  The brief measures INTERNAL movement, not
# border crossings, which is why the uplift is small.  Detection on the far side also fell:
# an Ebola screening centre run by Medair at a border crossing in Morobo county, Central
# Equatoria (South Sudan) was burned down on 23 November 2026 (Insecurity Insight brief of
# 18 December 2026).  Down: 25.7 event-free weeks; Nigeria declared Ebola-free on 7 December;
# Kenya's 42-day countdown, begun 12 November, ends 23 December; Uganda's outbreak long over;
# traveller screening at 98-99% of recorded passengers where it is reported.
KAPPA_UPLIFT     = 1.18
INCIDENCE_EXP    = 0.65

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

# ---------------------------------------------------------------- allocation (section 6.2)
NEIGHBOURS = ["Angola","Burundi","Central African Republic","Republic of the Congo","Rwanda",
              "South Sudan","Tanzania","Uganda","Zambia"]

# Province share of the anchor week's national confirmed cases (Dirichlet centres), measured in
# _externals.py from three estimators and reused verbatim by the Numbers' death:case ratio, so
# the two deliverables share one geography:
#   (a) ECDC week 2026-12-09..12-15 (national totals reproduce the in-repo series exactly at
#       2026-12-08 and 2026-12-15): Nord-Kivu 0.610, Ituri 0.358, Haut-Uele 0.028
#   (b) the in-repo INSP laboratory line over days of the anchor week (new-sample positives +
#       post-mortem positives, 14/16/17 December): Nord-Kivu 0.642, Ituri 0.326
#   (c) the previous ECDC week: Nord-Kivu 0.604, Ituri 0.362
#   blend 0.45 / 0.40 / 0.15 -> Nord-Kivu 0.622, Ituri 0.346, Haut-Uele 0.028
ZERO_PROV_FLOOR = 0.002
_map = {"Ituri": "Ituri", "North Kivu": "Nord-Kivu", "Haut-Uele": "Haut-Uele", "Tshopo": "Tshopo"}
PROV_SHARE = {k: max(EXT["province_shares_blended"][e], ZERO_PROV_FLOOR) for k, e in _map.items()}
for p0 in ("Nord-Ubangi", "Bas-Uele", "Sud-Ubangi"):
    PROV_SHARE[p0] = ZERO_PROV_FLOOR
_z = sum(PROV_SHARE.values())
PROV_SHARE = {k: v / _z for k, v in PROV_SHARE.items()}
DIRICHLET_CONC = 120.0

# province under-ascertainment multiplier: reported confirmed cases -> true border pressure.
# Ituri 1.15 HELD (six burial workers attacked in the week to 21 December; 507 of 4 658
# contacts unseen on 16 December, 422 of them in Mandima, 260 displaced).  North Kivu RAISED
# 1.15 -> 1.20: three petrol-bomb attacks on Beni health facilities on 16 December, the third
# on the MSF treatment centre in 40 days; an IRC household survey (18-26 November, published
# 16 December) finds 44.7% delaying or avoiding care and only 14.4% willing to use the alert
# line; five confirmed patients and about 1 000 high-risk contacts fled Mabalako.  Haut-Uele
# cut 1.70 -> 1.55 (point-of-entry report completeness recovered 29% -> 76% by 19 December),
# Tshopo 1.90 -> 2.00 (11 suspected cases not isolated in Kabondo as of 18 December; more than
# twenty community deaths in one Makiso health area on 14 December).
PROV_UNDERASC = {"Ituri":1.15, "North Kivu":1.20, "Haut-Uele":1.55, "Tshopo":2.00,
                 "Nord-Ubangi":2.80, "Bas-Uele":2.40, "Sud-Ubangi":2.30}

# share of a province's cases arising in health zones adjoining neighbour i
BORDER_SHARE = {
    # Ituri -> Uganda RAISED 0.22 -> 0.26.  Ariwara is back in the active register with a
    # confirmed case to 2026-12-19 (it had been quiet since 2026-11-24); Ariwara/Odramacaku is
    # one of the seven measured DRC->Uganda crossings (3 137 passengers a week).  Mahagi
    # (last 12-01), Aru (11-27) and Tchomia (10-29) remain quiet, which caps the rise.
    # North Kivu held at 0.64: Beni, Oicha, Mutwanga, Kyondo, Kalunguta, Vuhovi, Mabalako,
    # Katwa and Musienene are all active to 2026-12-19 and Butembo and Masereka to 12-18.
    "Uganda":                   {"Ituri":0.26, "North Kivu":0.64},
    # Ituri -> South Sudan 0.10 -> 0.12 on the same Ariwara reactivation (Aru territory sits on
    # the Ingbokolo / South Sudan axis); Haut-Uele held at 0.34, Watsa active to 2026-12-18.
    "South Sudan":              {"Ituri":0.12, "Haut-Uele":0.34, "Bas-Uele":0.10},
    # Rwanda held at 0.07: Kibirizi (Rutshuru) is still carried active on its 2026-11-22 case
    # and no North Kivu zone south of Lubero has notified since.
    "Rwanda":                   {"North Kivu":0.07},
    "Central African Republic": {"Bas-Uele":0.60, "Nord-Ubangi":0.85, "Sud-Ubangi":0.40,
                                 "Haut-Uele":0.08, "Tshopo":0.05},
    "Republic of the Congo":    {"Nord-Ubangi":0.15, "Sud-Ubangi":0.40, "Tshopo":0.15},
    "Burundi":                  {}, "Tanzania": {}, "Zambia": {}, "Angola": {},
}
PRESSURE_FLOOR_FRAC = 0.008          # floor as a fraction of the national weekly count
# Nord-Ubangi residual: cut 2.0 -> 1.5.  ECDC's 2026-12-15 table moves the province from 10 to
# 11 cumulative confirmed cases - its first new confirmation in four weeks - but the in-repo
# active register still carries its last health-zone confirmation at 2026-11-10 and the
# province is listed as "silent".  The residual stands for the suspect pipeline on the Ubangi.
PROV_MIN_WEEKLY = {"Nord-Ubangi": 1.5}
# weekly passengers DRC -> Uganda, data/raw/bdbv2026_mobility_data (Ituri 13 097 + N Kivu 17 403)
MOVEMENT = {"Uganda":1.00, "Rwanda":0.45, "Burundi":0.27, "South Sudan":0.22,
            "Republic of the Congo":0.16, "Central African Republic":0.14,
            "Tanzania":0.10, "Zambia":0.08, "Angola":0.08}
ENTRY_RESTRICTION = {n: 1.00 for n in NEIGHBOURS}
ENTRY_RESTRICTION["Uganda"] = 0.70   # formal-crossing measures only; informal movement reported
# DETECTION = P(an imported case is officially CONFIRMED and reported in that country).
# South Sudan cut 0.35 -> 0.32: the Medair border Ebola screening centre at Aboroto (Lujulo
# payam, Morobo county, Central Equatoria) was burned down on 23 November 2026.
DETECTION = {"Uganda":0.86, "Rwanda":0.80, "Burundi":0.55, "Tanzania":0.55, "Zambia":0.55,
             "Republic of the Congo":0.50, "Central African Republic":0.50,
             "Angola":0.45, "South Sudan":0.32}
EXIT_LEAK = {"Central African Republic":0.95, "Republic of the Congo":0.85, "South Sudan":0.75,
             "Burundi":0.70, "Tanzania":0.70, "Zambia":0.70, "Angola":0.70,
             "Uganda":0.55, "Rwanda":0.55}
PRESSURE_EXP, MOVEMENT_EXP = 0.65, 0.75

# ---------------------------------------------------------------- local transmission (6.3)
P_ONWARD = {"South Sudan":0.40, "Central African Republic":0.38, "Republic of the Congo":0.32,
            "Uganda":0.30, "Burundi":0.27, "Rwanda":0.26, "Tanzania":0.22, "Zambia":0.20,
            "Angola":0.20}
CONFIRM_BY_LAG = [0.03, 0.20, 0.50, 0.72]       # P(an onward case is confirmed within m weeks)

SHARED_FACTOR_LOG_SD = 0.45      # one common lognormal factor on every hazard: the dominant
                                 # unknowns (true DRC incidence near the borders, the real
                                 # intensity of informal crossing, regional detection) move all
                                 # nine the same way, so the events are POSITIVELY dependent and
                                 # ANY sits well below the independent sum.

# the hazard exposure window opens at the INFORMATION CUTOFF, not at the anchor
WEEKS = [max(0.0, (dt.date.fromisoformat(h) - CUTOFF).days / 7.0) for h in HZ]

rng = np.random.default_rng(SEED)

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
    pl = [np.zeros(N) for _ in range(4)]
    for k in range(4):
        acc = np.zeros(N)
        for j in range(k + 1):
            lo = WEEKS[j - 1] if j > 0 else 0.0
            hi = WEEKS[j]
            p_first = np.exp(-l * lo) - np.exp(-l * hi)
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
print("province shares used:", {k: round(v, 4) for k, v in PROV_SHARE.items()})
print("\nshare of kappa:")
for nb, s in sorted(diag["allocation"]["share_of_kappa"].items(), key=lambda x: -x[1]):
    print("   %-26s %6.2f%%" % (nb, 100 * s))
print("\n%-26s %-30s %s" % ("neighbour", "imported_case", "local_transmission"))
for nb in NEIGHBOURS + ["ANY_NEIGHBOUR"]:
    print("%-26s %-30s %s" % (nb, final[nb]["imported_case"], final[nb]["local_transmission"]))
print("\nANY bounds:", json.dumps(diag["any_bounds"]))
