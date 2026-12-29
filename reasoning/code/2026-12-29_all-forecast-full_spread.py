#!/usr/bin/env python3
"""
2026-12-29 combined forecast - Deliverable 3.3 (cross-border spillover from DRC).

Nine land-border neighbours + ANY_NEIGHBOUR.  The weekly ANY hazard kappa is a Gamma-Poisson
posterior on the event-free stretch since Uganda's last confirmed case, scaled by current DRC
incidence; it is then allocated across neighbours by a
pressure x movement x entry-restriction x detection x exit-leak model with sub-linear exponents.

Run with /usr/local/bin/python3.13 (numpy).
Outputs  forecasts/all/spread/2026-12-29_full.csv
         reasoning/code/2026-12-29_all-forecast-full_spread.json
"""
import json, math, os, csv, datetime as dt
import numpy as np

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
CODE = os.path.join(ROOT, "reasoning", "code")
TAG = "2026-12-29_all-forecast-full"
FRAME = json.load(open(os.path.join(CODE, TAG + "_frame.json")))
SIM = json.load(open(os.path.join(CODE, TAG + "_sim.json")))

FORECAST_DATE = FRAME["forecast_date"]
CUTOFF = dt.date.fromisoformat(FRAME["information_cutoff"])
ANCHOR_DATE = FRAME["anchor_date"]
HZ = FRAME["horizon_dates"]
DFA = FRAME["days_from_anchor"]
ANCHOR_WEEK = FRAME["weeks"][-1]["cases"]        # 435 confirmed cases in the 7 days to the anchor

SEED, N = 20261229, 600_000

# ---------------------------------------------------------------- base rate (section 6.1)
UGANDA_LAST_CASE = dt.date(2026, 6, 21)      # data/processed/uganda/numerical_data_uganda_cases.csv
EVENT_FREE_DAYS = (dt.date.fromisoformat(ANCHOR_DATE) - UGANDA_LAST_CASE).days
EVENT_FREE_WEEKS = EVENT_FREE_DAYS / 7.0
OBS_EVENTS = 0.60        # Kenya + Nigeria index cases, both via Uganda, neither a land-border
                         #   neighbour; counted at 0.3 each
PRIOR_A, PRIOR_B = 1.2, 9.0    # Gamma prior on the weekly ANY hazard

# KAPPA_UPLIFT 1.18 -> 1.25.  Up, and all dated inside this window:
#  * Radio Okapi 2026-12-28 - several health checkpoints at the entry and exit of Beni city and
#    territory, and the Oicha-zone posts at Mavivi, Oicha and Katsana (southern exit of
#    Eringeti), ABANDONED since about 25 December because surveillance agents have not been
#    paid; travellers pass without temperature checks, handwashing stations dry or damaged.
#    These sit on the main land exits of the North Kivu epicentre, which feeds the measured
#    Kamango/Busunga (9 158/wk) and Mutwanga/Mpondwe (7 326/wk) crossings into Uganda.
#  * In-repo INSP: North Kivu point-of-entry report completeness 87.0% -> 78.3% over 26-27 Dec
#    with only 16 of 23 strategic sites declared; Haut-Uele 5 of 17 (29%); Sud-Ubangi only
#    46.6% of points activated, 3 of 7 non-functional; Tshopo 13 of 26 (50%) on Sunday 27 Dec
#    because 13 private river ports close for tax reasons.
#  * North Kivu now carries ~70% of national incidence and is the Uganda-facing province; a
#    confirmed case notified at Watsa (Haut-Uele) on 27 Dec was imported from Beni, showing
#    long-range exportation out of the same focus.
#  * Flowminder (18 Dec): ~10.5% of affected-zone subscribers away daily 23 Dec - 4 Jan against
#    9.4% ordinarily, peaking 28 December, i.e. inside the +1 window.
#  * South Sudan PHSA (22 Dec): 5 163 people arrived from the DRC at Nabanga, Ibba County in
#    early December with a second wave of ~2 100 being verified, many citing fear of Ebola;
#    crossings at Kaya reached their highest daily number on 5 December.
# Down: 26.7 event-free weeks for the land-border set; Kenya declared free 23 December and
# Nigeria 7 December; Kisangani imposed a mandatory 24-hour pre-boarding health clearance at
# the airport and river ports on 24 December; Ituri declared 61-62 of 62 point-of-entry sites
# on 24 and 26 December with 96% of 149 958 passages screened; Bas-Uele screened 97.5-98.6%.
# The uplift stays modest because Flowminder measures INTERNAL movement, not border crossings.
KAPPA_UPLIFT = 1.25
INCIDENCE_EXP = 0.65

rows = list(csv.DictReader(open(os.path.join(ROOT, "data/processed/DRC_numerical_data_daily.csv"))))
cum = {dt.date.fromisoformat(r["date"]): int(r["national_cumulative_confirmed_cases"])
       for r in rows if r["national_cumulative_confirmed_cases"]}
c0 = cum[max(d for d in cum if d <= UGANDA_LAST_CASE)]
c1 = cum[dt.date.fromisoformat(ANCHOR_DATE)]
MEAN_WEEKLY = (c1 - c0) / EVENT_FREE_DAYS * 7.0

kappa_raw = (PRIOR_A + OBS_EVENTS) / (PRIOR_B + EVENT_FREE_WEEKS)
inc_scale = (ANCHOR_WEEK / MEAN_WEEKLY) ** INCIDENCE_EXP
KAPPA = KAPPA_UPLIFT * kappa_raw * inc_scale

# ---------------------------------------------------------------- allocation (section 6.2)
NEIGHBOURS = ["Angola", "Burundi", "Central African Republic", "Republic of the Congo",
              "Rwanda", "South Sudan", "Tanzania", "Uganda", "Zambia"]

# Province share of the anchor week's national confirmed cases (Dirichlet centres).  This is
# the IDENTICAL object that sets the Numbers' province-mix death:case ratio (PROV_CASES in
# _model.py), taken from the in-repo INSP daily province counts for 21-27 December:
# Nord-Kivu 278, Ituri 112, Tshopo 4, Haut-Uele 4 of the series' own 398-case week.
ZERO_PROV_FLOOR = 0.002
_m = {"Ituri": "Ituri", "North Kivu": "Nord-Kivu", "Haut-Uele": "Haut-Uele", "Tshopo": "Tshopo"}
PROV_CASES = SIM["PROV_CASES"]
_tot = sum(PROV_CASES.values())
PROV_SHARE = {k: max(PROV_CASES[v] / _tot, ZERO_PROV_FLOOR) for k, v in _m.items()}
for p0 in ("Nord-Ubangi", "Bas-Uele", "Sud-Ubangi"):
    PROV_SHARE[p0] = ZERO_PROV_FLOOR
_z = sum(PROV_SHARE.values())
PROV_SHARE = {k: v / _z for k, v in PROV_SHARE.items()}
DIRICHLET_CONC = 120.0

# province under-ascertainment multiplier: reported confirmed cases -> true border pressure.
#  North Kivu 1.20 -> 1.25: Beni/Oicha checkpoints abandoned; 'timid' strike of the Oicha
#    decontamination team and a 72-hour strike ultimatum from the Oicha surveillance pillar
#    (26 Dec); Biena/Lubero agents decide to strike over eight months of arrears (27 Dec);
#    provincial contact follow-up 65.4% with Mutwanga 30.4% and Beni 60.1% (1 107 contacts
#    never seen); 74 burial alerts deferred, 57 of them at Beni; arson at the Butsili health
#    centre, Beni, on 26 Dec; MSF puts nearly two thirds of deaths around Butembo in the
#    community.
#  Ituri 1.15 -> 1.20: Bunia, Mandima, Mambasa and Nia-Nia transmitted no contact-follow-up
#    data on 27 Dec; 12% post-mortem swab failures on 26 Dec; burial teams attacked at Teturi
#    (18 Dec) and Lwemba (25 Dec); CODECO attacks on Drodro on 18 and 22 Dec suspended seven
#    humanitarian organisations; IOM's water contract for 21 points of control terminated.
#  Haut-Uele 1.55 -> 1.75: point-of-entry completeness back to 5 of 17 (29%); no contact data
#    at all on 26 Dec; Rungu at 45.6% follow-up with 99 contacts never seen; vaccination halted
#    on a budget overrun.
#  Tshopo 2.00 -> 2.60: Ebola confirmed on the island of Kisanga (Makiso-Kisangani) on 26 Dec
#    after more than 30 community deaths since late November, with no case figure published
#    and the province's table still recording no new confirmed case; 87% of validated alerts
#    not isolated; no safe burial and no swab at all on 26 Dec with 73 alerts deferred.
#  Bas-Uele 2.40 -> 2.60 (no health zone reaches 50% of its expected alerts; supervisors on
#    strike; no burial and no swab on 27 Dec); Sud-Ubangi 2.30 -> 2.40 (46.6% of points
#    activated); Nord-Ubangi held at 2.80.
PROV_UNDERASC = {"Ituri": 1.20, "North Kivu": 1.25, "Haut-Uele": 1.75, "Tshopo": 2.60,
                 "Nord-Ubangi": 2.80, "Bas-Uele": 2.60, "Sud-Ubangi": 2.40}

# share of a province's cases arising in health zones adjoining neighbour i
BORDER_SHARE = {
    # Uganda.  North Kivu 0.64 -> 0.66: Beni, Oicha, Mutwanga, Kyondo, Kalunguta, Vuhovi,
    # Katwa, Butembo and Lubero all carry a confirmed case to 2026-12-27 and Mabalako to
    # 12-26, and the Beni/Oicha exit checkpoints are abandoned.  Ituri 0.26 -> 0.23: the
    # Uganda-facing Ituri zones are ageing - Ariwara last 2026-12-19, Mahagi 12-01, Aru 11-27,
    # Tchomia 10-29 - and Ituri's share of national incidence has fallen to 0.281.
    "Uganda": {"Ituri": 0.23, "North Kivu": 0.66},
    # South Sudan.  Haut-Uele 0.34 -> 0.36: Watsa carries a confirmed case to 2026-12-27 (a
    # death imported from Beni, 20 contacts listed) and Isiro to 12-23.  Ituri 0.12 -> 0.11
    # with Ariwara ageing.  Bas-Uele held at 0.10.
    "South Sudan": {"Ituri": 0.11, "Haut-Uele": 0.36, "Bas-Uele": 0.10},
    # Rwanda 0.07 -> 0.06: Kibirizi (Rutshuru) last notified 2026-11-22, five weeks ago, and
    # no North Kivu zone south of Lubero has notified since.
    "Rwanda": {"North Kivu": 0.06},
    "Central African Republic": {"Bas-Uele": 0.60, "Nord-Ubangi": 0.85, "Sud-Ubangi": 0.40,
                                 "Haut-Uele": 0.08, "Tshopo": 0.05},
    "Republic of the Congo": {"Nord-Ubangi": 0.15, "Sud-Ubangi": 0.40, "Tshopo": 0.15},
    "Burundi": {}, "Tanzania": {}, "Zambia": {}, "Angola": {},
}
PRESSURE_FLOOR_FRAC = 0.008          # floor as a fraction of the national weekly count
# Residual weekly "true" incidence in provinces whose reported count is zero or near zero.
#  Nord-Ubangi 1.5 -> 0.8: the province passed the 42-day threshold on about 2026-12-21 and
#  stands at the 46th day since its last confirmed case tested negative.
#  Tshopo NEW at 8.0: the Kisanga island cluster (more than 30 community deaths since late
#  November, confirmed 26 December) is explicitly absent from the province's published
#  figures, so its reported 4 cases a week understate the province's true incidence.  8/week
#  is the weekly-equivalent of that cluster at a 0.6 death:case ratio over ~4.5 weeks, and it
#  is the same block the Numbers model prices as KISANGA.
PROV_MIN_WEEKLY = {"Nord-Ubangi": 0.8, "Tshopo": 8.0}
# weekly passengers DRC -> Uganda, data/raw/bdbv2026_mobility_data (Ituri 13 097 + N Kivu
# 17 403 across seven crossings).  South Sudan 0.22 -> 0.28 on the measured early-December
# arrivals at Nabanga (5 163 plus ~2 100) and the record daily crossings at Kaya on 5 December
# (South Sudan PHSA, 22 December 2026).
MOVEMENT = {"Uganda": 1.00, "Rwanda": 0.45, "South Sudan": 0.28, "Burundi": 0.27,
            "Republic of the Congo": 0.16, "Central African Republic": 0.14,
            "Tanzania": 0.11, "Zambia": 0.09, "Angola": 0.08}
ENTRY_RESTRICTION = {n: 1.00 for n in NEIGHBOURS}
ENTRY_RESTRICTION["Uganda"] = 0.70   # formal-crossing measures only; informal movement reported
# DETECTION = P(an imported case is officially CONFIRMED and reported in that country).
# South Sudan held at 0.32: the Medair border screening centre at Aboroto (Morobo county) was
# burned down on 2026-11-23, MSF suspended all activity in Yei County from 17 November for at
# least three months, only 7 of 15 isolation units are ready and 28 of 120 ambulance-crew
# posts are filled - but 114 alerts from 15 counties had been worked up with RT-PCR at the
# National Public Health Laboratory by 9 December, so the detection channel is not absent.
DETECTION = {"Uganda": 0.86, "Rwanda": 0.80, "Burundi": 0.55, "Tanzania": 0.55, "Zambia": 0.55,
             "Republic of the Congo": 0.50, "Central African Republic": 0.50,
             "Angola": 0.45, "South Sudan": 0.32}
EXIT_LEAK = {"Central African Republic": 0.95, "Republic of the Congo": 0.85,
             "South Sudan": 0.75, "Burundi": 0.70, "Tanzania": 0.70, "Zambia": 0.70,
             "Angola": 0.70, "Uganda": 0.55, "Rwanda": 0.55}
PRESSURE_EXP, MOVEMENT_EXP = 0.65, 0.75

# ---------------------------------------------------------------- local transmission (6.3)
P_ONWARD = {"South Sudan": 0.40, "Central African Republic": 0.38,
            "Republic of the Congo": 0.32, "Uganda": 0.30, "Burundi": 0.27, "Rwanda": 0.26,
            "Tanzania": 0.22, "Zambia": 0.20, "Angola": 0.20}
CONFIRM_BY_LAG = [0.03, 0.20, 0.50, 0.72]       # P(an onward case is confirmed within m weeks)

SHARED_FACTOR_LOG_SD = 0.45      # one common lognormal factor on every hazard: the dominant
                                 # unknowns (true DRC incidence near the borders, the real
                                 # intensity of informal crossing, regional detection) move all
                                 # nine the same way, so the events are POSITIVELY dependent
                                 # and ANY sits well below the independent sum.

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
    w.writerow(["forecast_date", "anchor_date", "days_from_anchor", "source_countries",
                "neighbour_country", "event", "horizon", "horizon_date", "probability"])
    for nb in NEIGHBOURS + ["ANY_NEIGHBOUR"]:
        for ev in ("imported_case", "local_transmission"):
            for k in range(4):
                w.writerow([FORECAST_DATE, ANCHOR_DATE, DFA[k], "DRC", nb, ev,
                            "+%d" % (k + 1), HZ[k], "%.3f" % final[nb][ev][k]])

diag = dict(
    base=dict(uganda_last_case=UGANDA_LAST_CASE.isoformat(), event_free_days=EVENT_FREE_DAYS,
              event_free_weeks=EVENT_FREE_WEEKS, obs_events=OBS_EVENTS,
              prior=[PRIOR_A, PRIOR_B], kappa_raw=kappa_raw,
              mean_weekly_cases_over_stretch=MEAN_WEEKLY, anchor_week_cases=ANCHOR_WEEK,
              W_now_cases_from_numbers=SIM["W_now_cases"],
              incidence_scaling=inc_scale, kappa_uplift=KAPPA_UPLIFT, kappa=KAPPA,
              expected_imports_by_plus4=KAPPA * WEEKS[3],
              hazard_weeks_by_horizon=WEEKS),
    allocation=dict(province_share=PROV_SHARE, province_cases_week=PROV_CASES,
                    dirichlet_conc=DIRICHLET_CONC,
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
                     "sum": [round(sum(final[nb][ev][k] for nb in NEIGHBOURS), 3)
                             for k in range(4)]}
                for ev in ("imported_case", "local_transmission")},
)
json.dump(diag, open(os.path.join(CODE, TAG + "_spread.json"), "w"), indent=1)

print("event-free %d days (%.3f wk); kappa_raw %.5f; mean weekly %.1f -> anchor week %d; "
      "incidence scaling %.4f; kappa %.5f/wk; expected imports by +4 %.3f" %
      (EVENT_FREE_DAYS, EVENT_FREE_WEEKS, kappa_raw, MEAN_WEEKLY, ANCHOR_WEEK, inc_scale,
       KAPPA, KAPPA * WEEKS[3]))
print("hazard weeks by horizon", [round(w, 3) for w in WEEKS])
print("province shares used:", {k: round(v, 4) for k, v in PROV_SHARE.items()})
print("\nshare of kappa:")
for nb, s in sorted(diag["allocation"]["share_of_kappa"].items(), key=lambda x: -x[1]):
    print("   %-26s %6.2f%%" % (nb, 100 * s))
print("\n%-26s %-30s %s" % ("neighbour", "imported_case", "local_transmission"))
for nb in NEIGHBOURS + ["ANY_NEIGHBOUR"]:
    print("%-26s %-30s %s" % (nb, final[nb]["imported_case"], final[nb]["local_transmission"]))
print("\nANY bounds:", json.dumps(diag["any_bounds"]))
