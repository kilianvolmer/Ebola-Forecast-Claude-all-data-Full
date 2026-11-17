#!/usr/bin/env python3
"""
2026-11-17 combined forecast — Deliverable 3.3 (cross-border spillover to DRC's nine
land-border neighbours).

A Poisson-hazard model: one national ANY hazard kappa from the observed event history,
allocated across neighbours by border pressure x movement x entry restriction x detection
x exit leak, with a shared lognormal factor giving the nine positive dependence.

Run with /usr/local/bin/python3.13 (numpy).

Outputs
  forecasts/all/spread/2026-11-17_full.csv               (80 rows)
  reasoning/code/2026-11-17_all-forecast-full_spread.json
"""
import csv, json, math, os, datetime as dt
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CODE = os.path.join(ROOT, "reasoning", "code")
FRAME = json.load(open(os.path.join(CODE, "2026-11-17_all-forecast-full_frame.json")))
SERIES = os.path.join(ROOT, "data", "processed", "DRC_numerical_data_daily.csv")

SEED = 20261117
N = 400_000
rng = np.random.default_rng(SEED)

FDATE, ANCHOR = FRAME["forecast_date"], FRAME["anchor_date"]
HOR = FRAME["horizons"]
anchor_d = dt.date.fromisoformat(ANCHOR)

NEIGHBOURS = ["Angola", "Burundi", "Central African Republic", "Republic of the Congo",
              "Rwanda", "South Sudan", "Tanzania", "Uganda", "Zambia"]

# =============================================================================
# JUDGMENT CALLS
# =============================================================================
LAST_NEIGHBOUR_CASE = dt.date(2026, 6, 21)   # Uganda's last confirmed case in this outbreak
OBS_EVENTS = 0.60      # two "half events": the Kenya index transited Kampala by road
                       # (2 Oct) and Nigeria's index travelled from Uganda (3 Oct); neither
                       # was confirmed by a neighbour, and Nigeria's source is unresolved
PRIOR_A, PRIOR_B = 1.2, 9.0                  # Gamma prior on the weekly ANY hazard
KAPPA_UPLIFT = 1.10
PRESSURE_EXP, MOVEMENT_EXP = 0.65, 0.75      # sub-linear: stop one neighbour taking ~93%
SHARED_FACTOR_LOG_SD = 0.45                  # positive dependence across the nine
FLOOR_SHARE = 0.008                          # min border pressure, share of national weekly

# province shares of new confirmed cases in the week to the anchor (INSP SitReps N°178-184:
# Ituri 244, Nord-Kivu 163, Haut-Uele 37, Tshopo 11, Nord-Ubangi 1 of 456), with Tshopo,
# Nord-Ubangi, Bas-Uele and Sud-Ubangi lifted above their reported shares because their
# ascertainment failed outright on days of that week.
PROV_SHARE = {"Ituri": 0.520, "North Kivu": 0.348, "Haut-Uele": 0.079, "Tshopo": 0.030,
              "Nord-Ubangi": 0.012, "Bas-Uele": 0.007, "Sud-Ubangi": 0.004}
DIRICHLET_CONC = 120.0

# reported cases -> true border pressure, by province
UNDERASC = {"Ituri": 1.00, "North Kivu": 1.15, "Haut-Uele": 1.40, "Tshopo": 1.80,
            "Bas-Uele": 2.20, "Nord-Ubangi": 2.80, "Sud-Ubangi": 2.30}

# share of a province's cases arising in health zones adjoining / funnelling to neighbour i
BORDER_SHARE = {
    "Uganda":                   {"Ituri": 0.22, "North Kivu": 0.62},
    "South Sudan":              {"Ituri": 0.09, "Haut-Uele": 0.30},
    "Rwanda":                   {"North Kivu": 0.06},
    "Central African Republic": {"Bas-Uele": 0.60, "Nord-Ubangi": 0.85, "Sud-Ubangi": 0.40,
                                 "Haut-Uele": 0.08, "Tshopo": 0.05},
    "Republic of the Congo":    {"Nord-Ubangi": 0.15, "Sud-Ubangi": 0.40, "Tshopo": 0.15},
    "Burundi": {}, "Tanzania": {}, "Zambia": {}, "Angola": {},
}
# cross-border movement index; only Uganda is measured (mobility mirror, PoE passengers)
MOVEMENT = {"Uganda": 1.00, "Rwanda": 0.45, "Burundi": 0.25, "South Sudan": 0.22,
            "Republic of the Congo": 0.16, "Central African Republic": 0.14,
            "Tanzania": 0.10, "Zambia": 0.08, "Angola": 0.08}
ENTRY_RESTRICTION = {n: 1.00 for n in NEIGHBOURS}
ENTRY_RESTRICTION["Uganda"] = 0.70           # 1 Nov package: non-essential DRC nationals
                                             # returned, 21-day quarantine, no transit
DETECTION = {"Uganda": 0.86, "Rwanda": 0.80, "Burundi": 0.55, "Tanzania": 0.55,
             "Zambia": 0.55, "Republic of the Congo": 0.50,
             "Central African Republic": 0.50, "Angola": 0.45, "South Sudan": 0.35}
EXIT_LEAK = {"Central African Republic": 0.95, "Republic of the Congo": 0.85,
             "South Sudan": 0.75, "Burundi": 0.70, "Tanzania": 0.70, "Zambia": 0.70,
             "Angola": 0.70, "Uganda": 0.55, "Rwanda": 0.55}
P_ONWARD = {"South Sudan": 0.40, "Central African Republic": 0.38,
            "Republic of the Congo": 0.32, "Uganda": 0.30, "Burundi": 0.27, "Rwanda": 0.26,
            "Tanzania": 0.22, "Zambia": 0.20, "Angola": 0.20}
CONFIRM_BY_LAG = [0.03, 0.20, 0.50, 0.72]    # P(an onward case is confirmed within m weeks)

# =============================================================================
# base rate
weeks_event_free = (anchor_d - LAST_NEIGHBOUR_CASE).days / 7.0
kappa_raw = (PRIOR_A + OBS_EVENTS) / (PRIOR_B + weeks_event_free)

cases = {}
with open(SERIES) as f:
    for r in csv.DictReader(f):
        if r["national_cumulative_confirmed_cases"]:
            cases[dt.date.fromisoformat(r["date"])] = int(r["national_cumulative_confirmed_cases"])
mean_weekly_since = ((cases[anchor_d] - cases[LAST_NEIGHBOUR_CASE])
                     / (anchor_d - LAST_NEIGHBOUR_CASE).days * 7.0)
W_NOW = FRAME["weeks"][-1]["cases"]                     # 456
incidence_scale = (W_NOW / mean_weekly_since) ** PRESSURE_EXP
kappa = KAPPA_UPLIFT * kappa_raw * incidence_scale

# ---------------------------------------------------- allocation (Monte Carlo)
provs = list(PROV_SHARE)
alpha = np.array([PROV_SHARE[p] * DIRICHLET_CONC for p in provs])
pshare = rng.dirichlet(alpha, N)                        # N x provinces

floor = FLOOR_SHARE * W_NOW
pressure = np.zeros((N, len(NEIGHBOURS)))
for i, nb in enumerate(NEIGHBOURS):
    acc = np.zeros(N)
    for j, p in enumerate(provs):
        bs = BORDER_SHARE[nb].get(p, 0.0)
        if bs:
            acc += W_NOW * pshare[:, j] * bs * UNDERASC[p]
    pressure[:, i] = np.maximum(acc, floor)

weights = np.zeros((N, len(NEIGHBOURS)))
for i, nb in enumerate(NEIGHBOURS):
    weights[:, i] = (pressure[:, i] ** PRESSURE_EXP
                     * (MOVEMENT[nb] * ENTRY_RESTRICTION[nb]) ** MOVEMENT_EXP
                     * DETECTION[nb] * EXIT_LEAK[nb])
lam = kappa * weights / weights.sum(axis=1, keepdims=True)      # weekly hazard per neighbour

zeta = np.exp(rng.normal(-0.5 * SHARED_FACTOR_LOG_SD ** 2, SHARED_FACTOR_LOG_SD, (N, 1)))
lam = lam * zeta

# ---------------------------------------------------- imported / local probabilities
weeks_to = [h["days_from_anchor"] / 7.0 for h in HOR]
# the event window opens at the information cutoff, not the anchor
cutoff_offset = (dt.date.fromisoformat(FDATE) - anchor_d).days / 7.0
weeks_exposed = [w - cutoff_offset for w in weeks_to]

surv = np.ones((N, len(NEIGHBOURS)))
p_imp = np.zeros((4, len(NEIGHBOURS)))
p_any_imp = np.zeros(4)
p_loc = np.zeros((4, len(NEIGHBOURS)))
p_any_loc = np.zeros(4)

prev = 0.0
first_import_wk = np.zeros((N, len(NEIGHBOURS), 4))
for k in range(4):
    dur = weeks_exposed[k] - prev
    step_surv = np.exp(-lam * dur)
    first_import_wk[:, :, k] = surv * (1.0 - step_surv)
    surv = surv * step_surv
    prev = weeks_exposed[k]
    imp = 1.0 - surv
    p_imp[k] = imp.mean(axis=0)
    p_any_imp[k] = (1.0 - np.prod(surv, axis=1)).mean()

    # local transmission: an import in week j seeds an onward case confirmed by week k
    loc = np.zeros((N, len(NEIGHBOURS)))
    for j in range(k + 1):
        conf = CONFIRM_BY_LAG[k - j]
        po = np.array([P_ONWARD[nb] for nb in NEIGHBOURS])[None, :]
        loc += first_import_wk[:, :, j] * po * conf
    loc = np.minimum(loc, imp)
    p_loc[k] = loc.mean(axis=0)
    p_any_loc[k] = (1.0 - np.prod(1.0 - loc, axis=1)).mean()

# ---------------------------------------------------- write CSV
def fix(seq):
    """non-decreasing across horizons, floored at 0.001, rounded to 3 dp"""
    out, prev = [], 0.0
    for v in seq:
        v = max(float(v), prev, 0.001)
        out.append(v)
        prev = v
    return [round(v, 3) for v in out]

rows = []
for i, nb in enumerate(NEIGHBOURS):
    imp = fix(p_imp[:, i])
    loc = fix(p_loc[:, i])
    loc = [min(a, b) for a, b in zip(loc, imp)]
    rows.append((nb, imp, loc))
imp_any = fix(p_any_imp)
loc_any = fix(p_any_loc)
loc_any = [min(a, b) for a, b in zip(loc_any, imp_any)]

# ANY bounds: max_i p_i <= ANY <= min(1, sum_i p_i)
for ev, anyv, idx in (("imported_case", imp_any, 1), ("local_transmission", loc_any, 2)):
    for k in range(4):
        mx = max(r[idx][k] for r in rows)
        sm = min(1.0, sum(r[idx][k] for r in rows))
        anyv[k] = round(min(max(anyv[k], mx), sm), 3)
imp_any = fix(imp_any)
loc_any = fix(loc_any)
loc_any = [min(a, b) for a, b in zip(loc_any, imp_any)]

SPATH = os.path.join(ROOT, "forecasts", "all", "spread")
os.makedirs(SPATH, exist_ok=True)
HEAD = ("forecast_date,anchor_date,days_from_anchor,source_countries,neighbour_country,"
        "event,horizon,horizon_date,probability")
with open(os.path.join(SPATH, f"{FDATE}_full.csv"), "w", newline="") as f:
    f.write(HEAD + "\n")
    for nb, imp, loc in rows + [("ANY_NEIGHBOUR", imp_any, loc_any)]:
        for ev, vals in (("imported_case", imp), ("local_transmission", loc)):
            for k in range(4):
                f.write(",".join([FDATE, ANCHOR, str(HOR[k]["days_from_anchor"]), "DRC", nb,
                                  ev, HOR[k]["horizon"], HOR[k]["horizon_date"],
                                  f"{vals[k]:.3f}"]) + "\n")

diag = dict(
    seed=SEED, weeks_event_free=round(weeks_event_free, 3), obs_events=OBS_EVENTS,
    kappa_raw=round(kappa_raw, 5), mean_weekly_since=round(mean_weekly_since, 1),
    W_now=W_NOW, incidence_scale=round(incidence_scale, 4),
    kappa=round(kappa, 5), kappa_uplift=KAPPA_UPLIFT,
    cutoff_offset_weeks=round(cutoff_offset, 4),
    weeks_exposed=[round(w, 4) for w in weeks_exposed],
    mean_pressure={nb: round(float(pressure[:, i].mean()), 2) for i, nb in enumerate(NEIGHBOURS)},
    mean_hazard_wk={nb: round(float(lam[:, i].mean()), 5) for i, nb in enumerate(NEIGHBOURS)},
    hazard_share={nb: round(float(lam[:, i].mean() / lam.mean(axis=0).sum()), 4)
                  for i, nb in enumerate(NEIGHBOURS)},
    imported={nb: imp for nb, imp, _ in rows} | {"ANY_NEIGHBOUR": imp_any},
    local={nb: loc for nb, _, loc in rows} | {"ANY_NEIGHBOUR": loc_any},
    any_bounds=dict(
        imported_max=[max(r[1][k] for r in rows) for k in range(4)],
        imported_sum=[round(sum(r[1][k] for r in rows), 3) for k in range(4)],
        local_max=[max(r[2][k] for r in rows) for k in range(4)],
        local_sum=[round(sum(r[2][k] for r in rows), 3) for k in range(4)]),
    params=dict(PROV_SHARE=PROV_SHARE, UNDERASC=UNDERASC, BORDER_SHARE=BORDER_SHARE,
                MOVEMENT=MOVEMENT, ENTRY_RESTRICTION=ENTRY_RESTRICTION,
                DETECTION=DETECTION, EXIT_LEAK=EXIT_LEAK, P_ONWARD=P_ONWARD,
                CONFIRM_BY_LAG=CONFIRM_BY_LAG,
                SHARED_FACTOR_LOG_SD=SHARED_FACTOR_LOG_SD, FLOOR_SHARE=FLOOR_SHARE),
)
with open(os.path.join(CODE, "2026-11-17_all-forecast-full_spread.json"), "w") as f:
    json.dump(diag, f, indent=1)

print("event-free weeks", round(weeks_event_free, 3), " kappa_raw", round(kappa_raw, 5))
print("mean weekly since last neighbour case", round(mean_weekly_since, 1),
      " W_now", W_NOW, " incidence scale", round(incidence_scale, 4))
print("kappa", round(kappa, 5), "/week")
print("hazard share:", {k: round(v, 3) for k, v in diag["hazard_share"].items()})
print()
for nb, imp, loc in rows + [("ANY_NEIGHBOUR", imp_any, loc_any)]:
    print(f"  {nb:28s} imported {imp}   local {loc}")
print()
print("ANY bounds", diag["any_bounds"])
