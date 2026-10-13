#!/usr/bin/env python3
"""
2026 Bundibugyo virus disease (DRC) - combined five-deliverable forecast, forecast_date 2026-10-13.

STAGE 2 of 4: the single shared Monte Carlo from which ALL FIVE deliverables are read.

  3.1 numbers              - reported new / cumulative confirmed cases and deaths
  3.2 turning points       - regime probabilities, classified path by path on the SAME paths
  3.3 spillover            - per-neighbour importation / local-transmission probabilities,
                             driven by the SAME simulated prevalence and the SAME r_C draws
  3.4 underreporting       - reporting-rate nowcast at the anchor (shared r_C / r_D draws)
  3.5 late reporting       - recent-week backfill scenarios

Every judgment call is a named parameter in the P block below, with the evidence it rests on
in the comment beside it.  No forecast value is typed in anywhere: all CSV numbers are read
off the simulation by  ..._write_csv.py .

Writes  reasoning/code/2026-10-13_all-forecast-full_draws.json
Run with:  /usr/bin/python3.13 reasoning/code/2026-10-13_all-forecast-full_model.py
"""
import json, math, os, datetime as dt
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FIT = os.environ.get("FIT_IN") or os.path.join(ROOT, "reasoning", "code", "2026-10-13_all-forecast-full_fit.json")
OUT = os.environ.get("DRAWS_OUT") or os.path.join(ROOT, "reasoning", "code", "2026-10-13_all-forecast-full_draws.json")

F = json.load(open(FIT))
rng = np.random.default_rng(20261013)

N = 100_000          # paths for numbers / turning points / underreporting / late reporting
NSP = 25_000         # paths used for the spillover surface (sub-sample of the same paths)

anchor = dt.date(*map(int, F["anchor_date"].split("-")))
HZ = [dt.date(*map(int, h["date"].split("-"))) for h in F["horizons"]]
IDX = [(h - anchor).days for h in HZ]            # 8, 15, 22, 29
TMAX = IDX[-1]
A_CASES, A_DEATHS = F["anchor_cases"], F["anchor_deaths"]
W_NOW_C = F["weekly"][-1]["cases"]               # observed 7-day new cases ending the anchor
W_NOW_D = F["weekly"][-1]["deaths"]

dowC = np.array(F["dow_cases"])
dowD = np.array(F["dow_deaths"])
KER = np.array(F["cfr_kernel"]["weights"])

# ==================================================================================
#  P  - every judgment call, named
# ==================================================================================
P = {}

# ---- 3.1 trend mixture ------------------------------------------------------------
# BMA weights over the eight nested negative-binomial windows.  Derived, not typed:
#   w = 0.5 * (flat prior over the eight windows)
#     + 0.5 * (softmax of each window's NB log-likelihood on the LAST 21 PUBLISHED DAYS).
# Rationale: every window now reproduces the realised 7-day total to within 5% (unlike last
# round), so there is no endpoint ground to down-weight any of them; but the 21-day local
# score is what distinguishes "the decline continues" from "the decline has stalled", and the
# flat half stops a single 4-week window taking 54% of the weight.
P["bma_local_window_days"] = 21
P["bma_flat_share"] = 0.50

# Damping of the fitted growth rate.  tau(t) = T*(1-exp(-t/T)); tau(29)/29 = 0.79.
# Damping a DECLINE means the decline flattens rather than accelerates - the conservative
# choice in an outbreak whose three-week decline has stalled and whose second province is
# growing.
P["damp_T"] = 60.0

# Level triangulation at the anchor (cases/day, day-of-week neutral).
#   (a) BMA fitted level at the anchor            - embeds the eight-window trend
#   (b) realised day-of-week-neutral 7-day mean   - what the last week actually did
#   (c) mean of the 14-day and 21-day local fits  - recent momentum
P["level_weights"] = {"bma": 0.30, "realised7": 0.40, "local": 0.30}
P["eps_level_sd"] = 0.085     # sd of the log level draw; the three estimators span 61.7-67.4

# Latent random walk on the log daily mean
P["rw_sd"] = 0.023            # per day

# Regime step: a change in response performance or in transmission, in either direction
P["step_prob"] = 0.33         # per path over the whole 29-day window
P["step_sd"] = 0.018          # per day, N(0, sd) added to the growth rate
P["step_start_lo"], P["step_start_hi"] = 5, 25

# Corrections to the reported-count slope (per day, drawn independently per path)
P["trunc_mean"], P["trunc_sd"] = 0.0003, 0.0010
# Ascertainment drift.  NET NEUTRAL this round: laboratory volume +6.6% (378 -> 403
# samples/day) with positivity DOWN 17.1% -> 15.4%, contact follow-up recovered to a mean
# 81.4% (79.7/80.4/82.0/80.0/83.5/83.1/81.0 over 04-10 Oct) and every validated suspect was
# investigated on every day; against that, only 42-53% of investigated suspects were referred,
# Ituri transmitted no alert data on 8 and 10 October, two Ituri points of control are closed
# by insecurity and AFC/M23 closed four axes around Kanyabayonga.  The two directions now
# cancel, so the mean is 0 and the sd carries the uncertainty.
P["asc_mean"], P["asc_sd"] = 0.0000, 0.0050
# Reconciliation / harmonisation batches in the reported stream
P["batch_up_weekly"], P["batch_up_median"], P["batch_up_sd"] = 0.10, 0.08, 0.25
P["batch_dn_weekly"], P["batch_dn_size"] = 0.06, 0.05

# ---- deaths ride the case path -----------------------------------------------------
# cfr_inc(0) is deconvolved from the series, not assumed: blend of the 7/14/21/28-day
# deconvolutions.  They are unusually close this round (0.4708 / 0.4841 / 0.4859 / 0.4682),
# so the blend is near-flat.
P["cfr_blend"] = {"7": 0.30, "14": 0.30, "21": 0.25, "28": 0.15}
P["cfr0_sd"] = 0.038
P["cfr_lo"], P["cfr_hi"] = 0.36, 0.64
P["cfr_rw_sd"] = 0.005        # log random walk per day
# Case-mix drift: North Kivu (cumulative confirmed CFR 1,075/1,883 = 57.1%) took 43.1% of the
# week's notifications against Ituri's (3,074/6,639 = 46.3%) 48.8%, up from 33%/63% a week
# earlier.  Share-weighted provincial CFR = 0.504 against a national cumulative 0.483.
P["mix_mean"], P["mix_sd"] = 0.0004, 0.0008

# ---- 3.2 turning-point bands -------------------------------------------------------
# U = residual sd of log weekly new reported confirmed counts about a log-linear trend over
# the last eight complete weeks (estimated in the fit stage, not chosen here).
P["band_frac"] = 0.60
P["band_floor_abs"] = 0.09        # absolute floor carried over from previous rounds
P["band_floor_U_mult"] = 0.90     # ... but never narrower than 0.90 of ONE typical weekly
#   fluctuation: "the current regime persists" must cover an outcome that differs from the
#   regime's own central path by no more than the weekly noise of the reported series.  With
#   the fitted trend now almost flat the first term (0.60*(|m|+U)) would otherwise fall below
#   the weekly noise and classify ordinary sawtooth as a change in dynamics.

# ---- 3.4 underreporting ------------------------------------------------------------
# Cases: WHO 2nd IHR Emergency Committee report (28 Aug 2026) "3 to 4 times larger"
# (r in [0.250, 0.333]); Africa CDC detection 30-40% (21 Aug), restated 3x (2 Sep).
# Nudged UP from last round's 0.290 because this week's ascertainment signals are net
# positive (see asc_mean above).
P["rC_median"], P["rC_sigma"] = 0.295, 0.30
# Deaths: r_D = a_c / (a_c(1-s) + s), with s the community-death share of confirmed deaths.
P["s_mean"], P["s_sd"] = 0.655, 0.033     # 143/222 = 0.644 (7 d); 234/348 = 0.672 (11 d)
P["swab_mean"], P["swab_sd"] = 0.620, 0.085   # Ituri 68-79% of sampling attempts succeed;
#   North Kivu swabbed every alerted body on 5 and 8 Oct but carried 51 then 37 bodies over
#   and completed only 52-64% of expected burials on 9-10 Oct; Tshopo 3 of 8 on 7 Oct;
#   Bas-Uele community-death alerting "weak and late", no safe burial at all on 6 Oct.
P["alert_a"], P["alert_b"] = 9.0, 5.5         # Beta, mean 0.621: North Kivu notified 41.4%
#   and 60.9% of EXPECTED community alerts on 7 and 10 Oct; Ituri transmitted no alert data
#   at all on 8 and 10 Oct; Sud-Ubangi none on 8, 9 and 10 Oct.
# True-CFR prior for the joint reweighting (EClinicalMedicine pooled BDBV CFR 32.8%,
# 95% CI 25.8-40.2, over 1,593 cases; EID 2007 reanalysis 31.4% pre- / 25.1% post-control)
P["trueCFR_median"], P["trueCFR_sigma"] = 0.330, 0.25
P["trueCFR_lo"], P["trueCFR_hi"] = 0.20, 0.60

# ---- 3.5 late reporting ------------------------------------------------------------
# Post-mortem share of new case confirmations in the 7 days to the anchor: 143 of 434 = 32.9%
P["pm_mean"] = 143.0 / 434.0
P["pm_conc"] = 40.0                       # Beta concentration
P["live_mean_mu"], P["live_mean_sd"], P["live_cv"] = 6.0, 1.2, 0.58
P["pm_mean_mu"], P["pm_mean_sd"], P["pm_cv"] = 11.5, 1.8, 0.43
# Deaths: intra-CTE deaths are same-day; community deaths are swabbed at the burial alert,
# but North Kivu now carries bodies over from one day to the next (51 on 8->9 Oct, 37 on
# 9->10 Oct) and Tshopo could not swab 5 of 7 expected bodies on 5 Oct, so the mean is
# lengthened from 3.2 to 3.5 days.
P["death_mean_mu"], P["death_mean_sd"], P["death_cv"] = 3.5, 1.0, 0.85
P["epsC_a"], P["epsC_b"] = 2.25, 22.75    # dragged channel, cases: mean 0.090
P["epsD_a"], P["epsD_b"] = 2.53, 19.47    # dragged channel, deaths: mean 0.115
P["h_a"], P["h_b"] = 2.4, 5.6             # weekly catch-up hazard of the dragged channel

# ---- 3.3 spillover -----------------------------------------------------------------
P["neighbours"] = ["Angola", "Burundi", "Central African Republic", "Republic of the Congo",
                   "Rwanda", "South Sudan", "Tanzania", "Uganda", "Zambia"]
# share of the combined eight-neighbour hazard (Uganda carries its own, calibrated separately)
P["weights"] = {
    "South Sudan": 0.330,              # Haut-Uele still 22 cases/week (Wamba, Pawa, Boma
    #   Mangbetu, Isiro); IOM DTM 119,986 movements at 8 South Sudan flow-monitoring points
    #   in Aug 2026.  Trimmed from 0.370: Dungu silent since 18 September (22 days).
    "Central African Republic": 0.175,  # RAISED from 0.125.  Bas-Uele has re-ignited on the
    #   CAR frontier - Dakwa newly affected 8 Oct, Ganga 9 Oct, province 10 -> 13 cases in
    #   8 days - with 0 of 11 points of entry reinforced, the border-hygiene programme
    #   non-operational, the provincial health division out of diesel and contacts reported
    #   concealed; weakest readiness of any neighbour (38%).
    "Rwanda": 0.150,                   # trimmed from 0.165: North Kivu is now 43% of national
    #   notifications and growing, but AFC/M23 closed four axes around Kanyabayonga from
    #   3 October and Rutshuru suspended three more from 5 October, cutting the Kayna-Goma
    #   corridor (148.6 road-minutes); Goma silent since May; readiness 94%.
    "Republic of the Congo": 0.140,    # raised from 0.130: Tshopo/Kisangani re-ignited
    #   (Makiso-Kisangani, Mangobo, Kabondo, 48 -> 59 cases in 8 days) on the Congo-river
    #   corridor, with ten private river ports of Kisangani unscreened on Sundays.
    "Burundi": 0.075,
    "Tanzania": 0.055,
    "Zambia": 0.038,
    "Angola": 0.037,
}
# controlled reproduction number after an importation, anchored on the BDBV readiness
# self-assessment in the WHO 2nd IHR EC report (Q3 2026): Rwanda 94%, Zambia 70%,
# South Sudan 65%, Angola 64%, Tanzania 53%, Rep. of Congo 50%, CAR 38%; none for Burundi.
P["Rc"] = {"Central African Republic": 0.90, "South Sudan": 0.80, "Burundi": 0.65,
           "Republic of the Congo": 0.60, "Tanzania": 0.50, "Angola": 0.45,
           "Zambia": 0.40, "Uganda": 0.35, "Rwanda": 0.25}
P["offspring_k"] = 0.18                 # Althaus 2015 EVD dispersion; Lloyd-Smith 2005 law
P["geo_uplift_8"] = 1.90                # was 1.75.  Raised although event-free exposure grew,
#   because the outbreak produced a CONFIRMED exportation on 3 October (Kenya, via Beni ->
#   Kampala -> Entebbe) that cleared two countries' port-health screening undetected.
P["geo_uplift_UG"] = 1.85               # was 1.50, same event: the exported case spent
#   2-3 October inside Uganda undetected, and the two largest Uganda-bound corridors in the
#   in-repo point-of-entry file (Kamango/Busunga 1,308 passengers/day, Mutwanga/Mpondwe
#   1,047/day) sit in North Kivu health zones that are all still notifying.
P["uganda_last_case_cum"] = 1118        # DRC cumulative confirmed cases at 2026-06-23, the
#   first published day after Uganda's last confirmed case (22 June 2026)
# One-off transit-linked hazard for Uganda: the Kenya-confirmed case travelled Beni -> road
# to Kampala (2 Oct) -> Entebbe -> Nairobi (3 Oct) while symptomatic.  Kenya traced 57-66
# contacts for the comparable exposure.  P(>=1 onward case | one index) at Rc 0.35 is 0.177;
# the Ugandan leg covers roughly a quarter of that index's symptomatic period, so
# lambda_transit = 0.25 * 0.177 = 0.044, spread over 2026-10-11 .. 2026-10-28.
P["lambda_transit"] = 0.044
P["transit_window"] = 18                # days from the anchor over which it is spread
P["prob_floor"] = 0.001

if os.environ.get("P_OVERRIDE"):
    P.update(json.loads(os.environ["P_OVERRIDE"]))

# ==================================================================================
#  1. trend mixture
# ==================================================================================
def bma_weights(fits, series_key):
    obs = {dt.date(*map(int, k.split("-"))): v for k, v in F[series_key].items()}
    dow = dowC if series_key == "daily_new_cases_last30" else dowD
    lls = []
    for f in fits:
        ll = 0.0
        for i in range(P["bma_local_window_days"]):
            day = anchor - dt.timedelta(days=i)
            if day not in obs:
                continue
            mu = math.exp(f["a"] + f["b"] * (-i)) * dow[day.weekday()]
            y, phi = float(obs[day]), f["phi"]
            ll += (math.lgamma(y + phi) - math.lgamma(phi) - math.lgamma(y + 1)
                   + phi * math.log(phi / (phi + mu)) + y * math.log(mu / (phi + mu)))
        lls.append(ll)
    m = max(lls)
    e = [math.exp(x - m) for x in lls]
    s = sum(e)
    loc = [x / s for x in e]
    flat = 1.0 / len(fits)
    return [P["bma_flat_share"] * flat + (1 - P["bma_flat_share"]) * x for x in loc]


fitsC, fitsD = F["fits_cases"], F["fits_deaths"]
wC = bma_weights(fitsC, "daily_new_cases_last30")
wD = bma_weights(fitsD, "daily_new_deaths_last30")
bbarC = sum(w * f["b"] for w, f in zip(wC, fitsC))
bbarD = sum(w * f["b"] for w, f in zip(wD, fitsD))
levelC_bma = sum(w * f["level"] for w, f in zip(wC, fitsC))
levelD_bma = sum(w * f["level"] for w, f in zip(wD, fitsD))

# level target L0 (derived)
realised7 = F["trailing_per_day"]["7"]["cases"]
local_mean = 0.5 * (F["local_cases"]["14"]["level"] + F["local_cases"]["21"]["level"])
LW = P["level_weights"]
L0 = LW["bma"] * levelC_bma + LW["realised7"] * realised7 + LW["local"] * local_mean
eps_level_mean = math.log(L0 / levelC_bma) - 0.5 * P["eps_level_sd"] ** 2

cb = P["cfr_blend"]
CFR0 = sum(cb[k] * F["cfr_deconvolved"][k] for k in cb)

# ==================================================================================
#  2. the shared simulation of daily reported new confirmed cases and deaths
# ==================================================================================
wsel = rng.choice(len(fitsC), size=N, p=np.array(wC) / sum(wC))
a_draw = np.empty(N)
b_draw = np.empty(N)
phi_draw = np.empty(N)
for j, f in enumerate(fitsC):
    m = wsel == j
    n = int(m.sum())
    if n == 0:
        continue
    cov = np.array(f["cov"])
    L = np.linalg.cholesky(cov + 1e-14 * np.eye(2))
    z = rng.standard_normal((n, 2))
    ab = np.array([f["a"], f["b"]]) + z @ L.T
    a_draw[m], b_draw[m] = ab[:, 0], ab[:, 1]
    phi_draw[m] = f["phi"]

a_draw += rng.normal(eps_level_mean, P["eps_level_sd"], N)
b_draw += rng.normal(P["trunc_mean"], P["trunc_sd"], N)
b_draw += rng.normal(P["asc_mean"], P["asc_sd"], N)

# regime step
has_step = rng.random(N) < P["step_prob"]
step_size = rng.normal(0.0, P["step_sd"], N) * has_step
step_day = rng.integers(P["step_start_lo"], P["step_start_hi"] + 1, N)

t = np.arange(1, TMAX + 1)
tau = P["damp_T"] * (1.0 - np.exp(-t / P["damp_T"]))
dow_idx = np.array([(anchor + dt.timedelta(days=int(k))).weekday() for k in t])

# latent random walk
rw = np.cumsum(rng.normal(0.0, P["rw_sd"], (N, TMAX)), axis=1)

log_mu = (a_draw[:, None] + b_draw[:, None] * tau[None, :] + rw)
# damped step contribution: integral of the step rate from step_day onward, damped the same way
step_tau = np.maximum(tau[None, :] - P["damp_T"] * (1.0 - np.exp(-step_day[:, None] / P["damp_T"])), 0.0)
log_mu += step_size[:, None] * step_tau
mu_lat = np.exp(log_mu)                                   # latent day-of-week-neutral mean
mu_obs = mu_lat * dowC[dow_idx][None, :]

# observation layer: negative binomial  (Poisson-Gamma)
g = rng.gamma(shape=phi_draw[:, None], scale=mu_obs / phi_draw[:, None])
newC_sim = rng.poisson(g).astype(np.float64)

# reconciliation / harmonisation batches in the reported stream
pu = P["batch_up_weekly"] / 7.0
pd_ = P["batch_dn_weekly"] / 7.0
up = rng.random((N, TMAX)) < pu
dn = rng.random((N, TMAX)) < pd_
up_sz = np.exp(rng.normal(math.log(1 + P["batch_up_median"]), P["batch_up_sd"], (N, TMAX))) - 1.0
newC_sim = newC_sim * (1.0 + np.maximum(up_sz, -0.5) * up) * (1.0 - P["batch_dn_size"] * dn)
newC_sim = np.maximum(np.round(newC_sim), 0.0)

# ---- deaths ride the same latent case path ----------------------------------------
hist = {dt.date(*map(int, k.split("-"))): v for k, v in F["neutral_daily_cases"].items()}
LK = len(KER)
pre = np.array([hist.get(anchor - dt.timedelta(days=i), realised7) for i in range(LK)])

cfr0 = np.clip(rng.normal(CFR0, P["cfr0_sd"], N), P["cfr_lo"], P["cfr_hi"])
cfr_rw = np.cumsum(rng.normal(0.0, P["cfr_rw_sd"], (N, TMAX)), axis=1)
mix = rng.normal(P["mix_mean"], P["mix_sd"], N)
cfr_t = cfr0[:, None] * np.exp(cfr_rw + mix[:, None] * t[None, :])
cfr_t = np.clip(cfr_t, P["cfr_lo"], P["cfr_hi"])

conv = np.zeros((N, TMAX))
for l in range(LK):
    for k in range(TMAX):
        src = k - l
        if src >= 0:
            conv[:, k] += KER[l] * mu_lat[:, src]
        else:
            conv[:, k] += KER[l] * pre[-src - 1]

mu_D = cfr_t * conv * dowD[dow_idx][None, :]
phiD = np.full(N, float(np.mean([f["phi"] for f in fitsD])))
gD = rng.gamma(shape=phiD[:, None], scale=mu_D / phiD[:, None])
newD_sim = rng.poisson(gD).astype(np.float64)
newD_sim = newD_sim * (1.0 + np.maximum(up_sz, -0.5) * up) * (1.0 - P["batch_dn_size"] * dn)
newD_sim = np.maximum(np.round(newD_sim), 0.0)

cumC_sim = A_CASES + np.cumsum(newC_sim, axis=1)
cumD_sim = A_DEATHS + np.cumsum(newD_sim, axis=1)

# ==================================================================================
#  3.1 numbers
# ==================================================================================
QL = [5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60, 65, 70, 75, 80, 85, 90, 95]


def qrow(x):
    return [float(np.percentile(x, q)) for q in QL]


numbers = {}
bounds = [(0, IDX[0])] + [(IDX[i - 1], IDX[i]) for i in range(1, 4)]
for metric, newm, cumm in (("cases", newC_sim, cumC_sim), ("deaths", newD_sim, cumD_sim)):
    for hi, (lo, up_) in enumerate(bounds):
        nw = newm[:, lo:up_].sum(axis=1)
        numbers[(metric, "new", hi)] = qrow(nw)
        numbers[(metric, "cumulative", hi)] = qrow(cumm[:, up_ - 1])

# ==================================================================================
#  3.2 turning points - classified PATH BY PATH on the same simulation
# ==================================================================================
Uc = F["U_cases"]["resid_sd"]
Ud = F["U_deaths"]["resid_sd"]

# deterministic (noise-free) path of the SAME model, used only to place the regime centres
det_logmu = levelC_bma + 0.0            # placeholder, replaced below
det_mu = np.exp(math.log(levelC_bma) + eps_level_mean + 0.5 * P["eps_level_sd"] ** 2
                + bbarC * tau)          # E[level] * damped mean growth
det_convs = np.zeros(TMAX)
for l in range(LK):
    for k in range(TMAX):
        det_convs[k] += KER[l] * (det_mu[k - l] if k - l >= 0 else pre[l - k - 1])
det_D = CFR0 * np.exp(P["mix_mean"] * t) * det_convs

tp = {}
for metric, sim, W_now, U, detser in (("cases", newC_sim, W_NOW_C, Uc, det_mu),
                                      ("deaths", newD_sim, W_NOW_D, Ud, det_D)):
    rows = {}
    for hi, idx in enumerate(IDX):
        Wk = sim[:, idx - 7:idx].sum(axis=1)
        x = np.log(np.maximum(Wk, 1.0) / W_now)
        Wdet = detser[idx - 7:idx].sum()                      # dow factors sum to 7
        mk = math.log(Wdet / W_now)
        wk = max(P["band_frac"] * (abs(mk) + U), P["band_floor_abs"], P["band_floor_U_mult"] * U)
        assert mk + wk < U + 1e-12 or mk > 0, "regime partition must stay ordered"
        hi_band = min(mk + wk, U)                             # guard: keep the partition ordered
        peak = float(np.mean(x <= mk - wk))
        cont = float(np.mean((x > mk - wk) & (x <= hi_band)))
        plat = float(np.mean((x > hi_band) & (x <= U)))
        reac = float(np.mean(x > U))
        rows[hi] = {"m": mk, "w": wk, "U": U, "hi_band": hi_band,
                    "thr_peak": float(W_now * math.exp(mk - wk)),
                    "thr_cont": float(W_now * math.exp(hi_band)),
                    "thr_plateau": float(W_now * math.exp(U)),
                    "peak_decline": peak, "continued_trend": cont,
                    "plateau": plat, "reacceleration": reac,
                    "any_substantial_change": peak + plat + reac,
                    "median_W": float(np.median(Wk))}
    tp[metric] = rows

# ==================================================================================
#  3.4 underreporting - one reporting-rate distribution per metric, shared with 3.3
# ==================================================================================
rC = rng.lognormal(math.log(P["rC_median"]), P["rC_sigma"], N)
rC = np.clip(rC, 0.02, 1.0)
s_draw = np.clip(rng.normal(P["s_mean"], P["s_sd"], N), 0.30, 0.92)
swab = np.clip(rng.normal(P["swab_mean"], P["swab_sd"], N), 0.10, 0.99)
alert = rng.beta(P["alert_a"], P["alert_b"], N)
a_c = np.clip(alert * swab, 0.02, 0.999)
rD = a_c / (a_c * (1.0 - s_draw) + s_draw)
rD = np.clip(rD, 0.02, 1.0)

reported_cfr = A_DEATHS / A_CASES
true_cfr = reported_cfr * rC / rD
lo, hi = P["trueCFR_lo"], P["trueCFR_hi"]
z = (np.log(true_cfr) - math.log(P["trueCFR_median"])) / P["trueCFR_sigma"]
wgt = np.exp(-0.5 * z ** 2) / true_cfr
wgt = np.where((true_cfr >= lo) & (true_cfr <= hi), wgt, 0.0)
wgt /= wgt.sum()

# systematic resampling to N equally-weighted draws, then shuffle onto the paths
cw = np.cumsum(wgt)
u0 = rng.random() / N
pos = u0 + np.arange(N) / N
sel = np.searchsorted(cw, pos)
perm = rng.permutation(N)
rC_r, rD_r = rC[sel][perm], rD[sel][perm]
true_cfr_r = reported_cfr * rC_r / rD_r

under = {}
for metric, r in (("cases", rC_r), ("deaths", rD_r)):
    under[metric] = {"reporting_rate": qrow(r)}

# ==================================================================================
#  3.5 late reporting - cohort week ending `current_week_ending`
# ==================================================================================
cwe = dt.date(*map(int, F["current_week_ending"].split("-")))
NS = 60_000


def gamma_cdf_vec(x, mean, cv):
    """P(X <= x) for a gamma with the given mean and coefficient of variation (vectorised)."""
    k = 1.0 / cv ** 2
    th = mean / k
    from math import lgamma
    return _lower_reg(k, np.maximum(x, 0.0) / th)


def _lower_reg(k, x):
    """regularised lower incomplete gamma P(k, x), k scalar array-compatible, x array"""
    x = np.asarray(x, dtype=float)
    k = np.asarray(k, dtype=float)
    out = np.zeros(np.broadcast(k, x).shape)
    kk, xx = np.broadcast_arrays(k, x)
    small = xx < kk + 1.0
    # series expansion
    if small.any():
        ks, xs = kk[small], xx[small]
        term = 1.0 / ks
        tot = term.copy()
        for n in range(1, 400):
            term = term * xs / (ks + n)
            tot = tot + term
            if np.all(np.abs(term) < 1e-14 * np.abs(tot)):
                break
        out[small] = tot * np.exp(-xs + ks * np.log(np.maximum(xs, 1e-300)) - _lg(ks))
    if (~small).any():
        kb, xb = kk[~small], xx[~small]
        tiny = 1e-300
        b = xb + 1.0 - kb
        c = np.full_like(b, 1.0 / tiny)
        d = 1.0 / np.where(np.abs(b) < tiny, tiny, b)
        h = d.copy()
        for i in range(1, 400):
            an = -i * (i - kb)
            b = b + 2.0
            d = an * d + b
            d = np.where(np.abs(d) < tiny, tiny, d)
            c = b + an / c
            c = np.where(np.abs(c) < tiny, tiny, c)
            d = 1.0 / d
            delta = d * c
            h = h * delta
            if np.all(np.abs(delta - 1.0) < 1e-14):
                break
        out[~small] = 1.0 - np.exp(-xb + kb * np.log(np.maximum(xb, 1e-300)) - _lg(kb)) * h
    return np.clip(out, 0.0, 1.0)


def _lg(a):
    from scipy.special import gammaln
    return gammaln(a)


gaps = np.array([(cwe - (cwe - dt.timedelta(days=6 - j))).days for j in range(7)], dtype=float)
gaps = np.array([6.0 - j for j in range(7)])     # days from each onset day to the week's end

pm = rng.beta(P["pm_mean"] * P["pm_conc"], (1 - P["pm_mean"]) * P["pm_conc"], NS)
mu_live = np.maximum(rng.normal(P["live_mean_mu"], P["live_mean_sd"], NS), 1.5)
mu_pm = np.maximum(rng.normal(P["pm_mean_mu"], P["pm_mean_sd"], NS), 4.0)
mu_dth = np.maximum(rng.normal(P["death_mean_mu"], P["death_mean_sd"], NS), 0.8)
epsC = rng.beta(P["epsC_a"], P["epsC_b"], NS)
epsD = rng.beta(P["epsD_a"], P["epsD_b"], NS)
hC = rng.beta(P["h_a"], P["h_b"], NS)
hD = rng.beta(P["h_a"], P["h_b"], NS)


def rho_cases(k):
    tot = np.zeros(NS)
    for g in gaps:
        x = g + 7.0 * k
        Flive = gamma_cdf_vec(np.full(NS, x), mu_live, P["live_cv"])
        Fpm = gamma_cdf_vec(np.full(NS, x), mu_pm, P["pm_cv"])
        tot += (1 - pm) * Flive + pm * Fpm
    Fk = tot / len(gaps)
    return (1 - epsC) * Fk + epsC * (1.0 - (1.0 - hC) ** k)


def rho_deaths(k):
    tot = np.zeros(NS)
    for g in gaps:
        x = g + 7.0 * k
        tot += gamma_cdf_vec(np.full(NS, x), mu_dth, P["death_cv"])
    Fk = tot / len(gaps)
    return (1 - epsD) * Fk + epsD * (1.0 - (1.0 - hD) ** k)


late = {}
for metric, fn in (("cases", rho_cases), ("deaths", rho_deaths)):
    rho = {k: fn(k) for k in range(5)}
    unrep = 1.0 - rho[0]
    rows = {"unreported_this_week": qrow(unrep)}
    for k in range(1, 5):
        rows["late_report_fraction_%d" % k] = qrow(rho[k] - rho[k - 1])
        rows["still_unreported_fraction_%d" % k] = qrow(1.0 - rho[k])
    rows["_identity_gap_median"] = float(
        np.median(unrep) - sum(np.median(rho[k] - rho[k - 1]) for k in range(1, 5))
        - np.median(1.0 - rho[4]))
    rows["_median_rho"] = {k: float(np.median(rho[k])) for k in range(5)}
    late[metric] = rows

# ==================================================================================
#  3.3 spillover - driven by the SAME prevalence paths and the SAME r_C draws
# ==================================================================================
sp_idx = np.arange(NSP)
psi = (mu_lat[sp_idx, :] / (W_NOW_C / 7.0)) * (P["rC_median"] / rC_r[sp_idx])[:, None]

weeks_8 = A_CASES / W_NOW_C                                   # current-week equivalents
haz8 = 0.5 / weeks_8 * P["geo_uplift_8"]                      # Jeffreys Gamma(0.5, exposure)
weeks_ug = (A_CASES - P["uganda_last_case_cum"]) / W_NOW_C
hazug = 0.5 / weeks_ug * P["geo_uplift_UG"]

TG, SDG = F["generation_interval"]["mean"], F["generation_interval"]["sd"]


def first_event_time(cumhaz, u):
    """first day index (1-based) at which the cumulative hazard crosses -log(u); 0 = none"""
    thr = -np.log(u)[:, None]
    hit = cumhaz >= thr
    idx = np.where(hit.any(axis=1), hit.argmax(axis=1) + 1, 0)
    return idx


spill = {}
imp_time = {}
loc_time = {}
for nb in P["neighbours"]:
    if nb == "Uganda":
        base = hazug
    else:
        base = haz8 * P["weights"][nb]
    lam = base / 7.0 * psi                                     # daily hazard, per path
    ch = np.cumsum(lam, axis=1)
    u = rng.random(NSP)
    T = first_event_time(ch, u)

    Rc = P["Rc"][nb]
    kk = P["offspring_k"]
    q = 1.0 - (1.0 + Rc / kk) ** (-kk)                         # P(>=1 onward case)
    m_eff = Rc / q                                             # expected offspring | >=1
    onw = rng.random(NSP) < q
    # lag to the FIRST secondary confirmation: min of m_eff gamma(TG, SDG) serial intervals
    v = rng.random(NSP)
    lagq = 1.0 - (1.0 - v) ** (1.0 / m_eff)
    kgi = (TG / SDG) ** 2
    thg = SDG ** 2 / TG
    from scipy.stats import gamma as _g
    lag = _g.ppf(lagq, kgi, scale=thg)
    Tloc = np.where(onw & (T > 0), T + np.ceil(lag), 0)

    if nb == "Uganda":
        wlen = P["transit_window"]
        prof = np.zeros(TMAX)
        tt = np.arange(1, wlen + 1)
        shape = tt * np.exp(-tt / 6.0)
        prof[:wlen] = P["lambda_transit"] * shape / shape.sum()
        cht = np.cumsum(prof)[None, :] * np.ones((NSP, 1))
        ut = rng.random(NSP)
        Tt = first_event_time(cht, ut)
        T = np.where((T == 0) | ((Tt > 0) & (Tt < T)), np.where(Tt > 0, Tt, T), T)
        Tloc = np.where((Tloc == 0) | ((Tt > 0) & (Tt < Tloc)), np.where(Tt > 0, Tt, Tloc), Tloc)

    imp_time[nb] = T
    loc_time[nb] = Tloc
    spill[nb] = {}
    for hi, idx in enumerate(IDX):
        pi = float(np.mean((T > 0) & (T <= idx)))
        pl = float(np.mean((Tloc > 0) & (Tloc <= idx)))
        spill[nb][hi] = {"imported_case": pi, "local_transmission": min(pl, pi)}

spill["ANY_NEIGHBOUR"] = {}
for hi, idx in enumerate(IDX):
    anyimp = np.zeros(NSP, dtype=bool)
    anyloc = np.zeros(NSP, dtype=bool)
    for nb in P["neighbours"]:
        anyimp |= (imp_time[nb] > 0) & (imp_time[nb] <= idx)
        anyloc |= (loc_time[nb] > 0) & (loc_time[nb] <= idx)
    spill["ANY_NEIGHBOUR"][hi] = {"imported_case": float(anyimp.mean()),
                                  "local_transmission": float(anyloc.mean())}

# ==================================================================================
#  diagnostics and output
# ==================================================================================
diag = {
    "bma_weights_cases": wC, "bma_weights_deaths": wD,
    "bbar_cases_per_week": math.exp(7 * bbarC) - 1.0,
    "bbar_deaths_per_week": math.exp(7 * bbarD) - 1.0,
    "R_cases": (1 + bbarC * TG / ((TG / SDG) ** 2)) ** ((TG / SDG) ** 2),
    "R_deaths": (1 + bbarD * TG / ((TG / SDG) ** 2)) ** ((TG / SDG) ** 2),
    "level_estimators": {"bma": levelC_bma, "realised7": realised7, "local": local_mean},
    "L0": L0, "eps_level_mean": eps_level_mean,
    "CFR0": CFR0,
    "median_weekly_case_path": [W_NOW_C] + [float(np.median(newC_sim[:, i - 7:i].sum(axis=1))) for i in IDX],
    "median_weekly_death_path": [W_NOW_D] + [float(np.median(newD_sim[:, i - 7:i].sum(axis=1))) for i in IDX],
    "weekly_log_sd_cases": [float(np.std(np.log(np.maximum(newC_sim[:, i - 7:i].sum(axis=1), 1)))) for i in IDX],
    "weekly_log_sd_deaths": [float(np.std(np.log(np.maximum(newD_sim[:, i - 7:i].sum(axis=1), 1)))) for i in IDX],
    "implied_true_cfr": {"median": float(np.median(true_cfr_r)),
                         "q05": float(np.percentile(true_cfr_r, 5)),
                         "q95": float(np.percentile(true_cfr_r, 95))},
    "rD_over_rC": float(np.median(rD_r) / np.median(rC_r)),
    "reported_cfr": reported_cfr,
    "implied_true_cases": float(A_CASES / np.median(rC_r)),
    "implied_true_deaths": float(A_DEATHS / np.median(rD_r)),
    "hazard_8_weekly": haz8, "hazard_UG_weekly": hazug,
    "exposure_weeks_8": weeks_8, "exposure_weeks_UG": weeks_ug,
    "spill_local_q": {nb: 1.0 - (1.0 + P["Rc"][nb] / P["offspring_k"]) ** (-P["offspring_k"])
                      for nb in P["neighbours"]},
}

out = {
    "frame": {"forecast_date": F["forecast_date"], "anchor_date": F["anchor_date"],
              "anchor_cases": A_CASES, "anchor_deaths": A_DEATHS,
              "current_week_ending": F["current_week_ending"],
              "horizons": F["horizons"], "country": "DRC"},
    "P": {k: v for k, v in P.items()},
    "quantile_levels": QL,
    "numbers": {"%s|%s|%d" % k: v for k, v in numbers.items()},
    "turning_points": {m: {str(k): v for k, v in rows.items()} for m, rows in tp.items()},
    "spillover": {nb: {str(k): v for k, v in rows.items()} for nb, rows in spill.items()},
    "underreporting": under,
    "late_reporting": late,
    "diagnostics": diag,
}
with open(OUT, "w") as f:
    json.dump(out, f, indent=1)

# ---- console -----------------------------------------------------------------------
print("L0 = %.2f cases/day (bma %.2f, realised7 %.2f, local %.2f) -> %.1f/week"
      % (L0, levelC_bma, realised7, local_mean, 7 * L0))
print("BMA growth cases %+.2f%%/wk (R %.3f), deaths %+.2f%%/wk (R %.3f)"
      % (100 * diag["bbar_cases_per_week"], diag["R_cases"],
         100 * diag["bbar_deaths_per_week"], diag["R_deaths"]))
print("BMA weights cases ", [round(x, 3) for x in wC])
print("BMA weights deaths", [round(x, 3) for x in wD])
print("CFR0 = %.4f" % CFR0)
print("median weekly case path ", [round(x) for x in diag["median_weekly_case_path"]])
print("median weekly death path", [round(x) for x in diag["median_weekly_death_path"]])
print("\nnumbers medians:")
for metric in ("cases", "deaths"):
    for typ in ("new", "cumulative"):
        print("  %-10s %-10s" % (metric, typ),
              [int(round(numbers[(metric, typ, h)][9])) for h in range(4)],
              " 90%%: ", [(int(round(numbers[(metric, typ, h)][0])), int(round(numbers[(metric, typ, h)][18]))) for h in range(4)])
print("\nturning points:")
for metric in ("cases", "deaths"):
    print(" ", metric, "U=%.4f" % tp[metric][0]["U"])
    for h in range(4):
        r = tp[metric][h]
        print("   +%d m %+.4f w %.4f thr(peak/cont/plateau) %4.0f/%4.0f/%4.0f  "
              "cont %.3f plat %.3f peak %.3f reac %.3f  medianW %4.0f"
              % (h + 1, r["m"], r["w"], r["thr_peak"], r["thr_cont"], r["thr_plateau"],
                 r["continued_trend"], r["plateau"], r["peak_decline"], r["reacceleration"],
                 r["median_W"]))
print("\nunderreporting medians: cases r=%.3f deaths r=%.3f  true CFR %.3f  rD/rC %.3f"
      % (under["cases"]["reporting_rate"][9], under["deaths"]["reporting_rate"][9],
         diag["implied_true_cfr"]["median"], diag["rD_over_rC"]))
print("implied true burden: %.0f cases, %.0f deaths" % (diag["implied_true_cases"], diag["implied_true_deaths"]))
print("\nlate reporting medians:")
for m in ("cases", "deaths"):
    print("  ", m, "unrep %.3f" % late[m]["unreported_this_week"][9],
          "late", [round(late[m]["late_report_fraction_%d" % k][9], 3) for k in range(1, 5)],
          "still", [round(late[m]["still_unreported_fraction_%d" % k][9], 3) for k in range(1, 5)],
          "gap %.4f" % late[m]["_identity_gap_median"])
print("\nspillover (imported / local at +1..+4):")
for nb in P["neighbours"] + ["ANY_NEIGHBOUR"]:
    print("  %-28s" % nb,
          [round(spill[nb][h]["imported_case"], 3) for h in range(4)],
          [round(spill[nb][h]["local_transmission"], 3) for h in range(4)])
print("\nhazards: 8-neighbour %.4f/wk (exposure %.2f wk), Uganda %.4f/wk (exposure %.2f wk)"
      % (haz8, weeks_8, hazug, weeks_ug))
print("wrote", OUT)
