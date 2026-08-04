#!/usr/bin/env python3
"""
2026-08-04 COMBINED BDBV2026 forecast -- STEP 2/2: one Monte-Carlo frame, five CSVs.

Writes (append-only, never touches anything else):
  forecasts/all/numbers/2026-08-04_full.csv
  forecasts/all/turning_points/2026-08-04_full.csv
  forecasts/all/spread/2026-08-04_full.csv
  forecasts/all/underreporting/2026-08-04_full.csv
  forecasts/all/future_underreporting/2026-08-04_full.csv

ONE shared frame:
  forecast_date  2026-08-04   (run context)
  anchor         DRC 3802 confirmed cases / 1707 confirmed deaths on 2026-08-02
                 (data/processed/DRC_numerical_data_daily.csv; INSP SitRep N°080)
                 Uganda 20 confirmed cases / 2 confirmed deaths, unchanged since
                 2026-06-21 (data/processed/uganda/*, Africa CDC briefs 74-76
                 for 30-31 Jul and 1 Aug 2026 via data/spread-summaries)
  anchor_date    2026-08-02  (Sunday = this outbreak's reporting week-ending)
  horizons       +1..+4 = 2026-08-09/16/23/30, days_from_anchor 7/14/21/28
  affected set   DRC only  (Uganda MoH declared its outbreak over on 2026-07-28)
  neighbours     DRC+Uganda land neighbours minus the affected set (10)

All five deliverables are drawn from the SAME simulation arrays so that they are
coherent by construction (see reasoning/2026-08-04_all-forecast-full.md).

Method sources (methods/parameters only -- every outbreak figure is in-repo):
  * generation interval 15.3 +/- 9.3 d: WHO Ebola Response Team, NEJM 2014
    https://www.nejm.org/doi/full/10.1056/NEJMoa1411100
  * r -> Rt with gamma generation interval: Wallinga & Lipsitch, Proc R Soc B 2007
    https://royalsocietypublishing.org/doi/10.1098/rspb.2006.3754
  * damped/logistic deceleration + ensemble spread for EVD short-term forecasts:
    Multi-model forecasts of the DRC EVD epidemic 2019
    https://pmc.ncbi.nlm.nih.gov/articles/PMC7482568/
  * CFR-based case-ascertainment deconvolution (Nishiura et al. 2009 as
    implemented in epiverse-trace/cfr): https://epiverse-trace.github.io/cfr/
  * historical BDBV severity: 2007 Uganda (CDC EID 2010)
    https://wwwnc.cdc.gov/eid/article/16/12/10-0627_article  and
    2012 Isiro DRC (PLOS ONE 2015)
    https://journals.plos.org/plosone/article?id=10.1371%2Fjournal.pone.0129333
  * reporting-delay nowcasting / right truncation: Hoehle & an der Heiden 2014
    https://pubmed.ncbi.nlm.nih.gov/24930473/ ; chain-ladder baseline
    https://www.epinowcast.org/posts/2025-08-17-baselinenowcast/
  * importation as a Poisson hazard driven by infectious prevalence x mobility x
    point-of-entry detection: https://www.evmodelers.org/publication/26fanimp/
    and the qualitative DRC->Tanzania framework
    https://www.ncbi.nlm.nih.gov/pmc/articles/PMC9620938/
"""
import csv
import datetime as dt
import math
import os

import numpy as np
from scipy import optimize, stats

RNG = np.random.default_rng(20260804)
N = 200_000

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
OUT = os.path.join(ROOT, "forecasts/all")
STAMP = "2026-08-04"

FORECAST_DATE = dt.date(2026, 8, 4)
ANCHOR_DATE = dt.date(2026, 8, 2)
HORIZ = [dt.date(2026, 8, 9), dt.date(2026, 8, 16), dt.date(2026, 8, 23), dt.date(2026, 8, 30)]
DFA = [(h - ANCHOR_DATE).days for h in HORIZ]          # 7, 14, 21, 28
CURRENT_WEEK_ENDING = ANCHOR_DATE                       # most recent reporting week

# ---- anchors (in-repo) ------------------------------------------------------
ANCHOR = {"DRC": {"cases": 3802, "deaths": 1707}, "Uganda": {"cases": 20, "deaths": 2}}

# ---- DRC current state, from the fit script --------------------------------
L0_ORG = 528.0        # organic (batch-adjusted) new confirmed cases, wk ending 2026-08-02
LPREV_ORG = 567.0     # organic new confirmed cases, wk ending 2026-07-26
D0_ORG = 250.0        # organic new confirmed deaths, wk ending 2026-08-02

R_NOW_MU, R_NOW_SD = 0.045, 0.105     # weekly log-growth of organic cases now
R_INF_MU, R_INF_SD = -0.020, 0.060    # level the growth rate reverts to
PHI = 0.75                            # weekly mean reversion
NB_SIZE_C, NB_SIZE_D = 70.0, 55.0     # weekly negative-binomial size
CFR_MU, CFR_SD = 0.520, 0.055         # effective lagged CFR (pooled 3-wk estimate 0.547)

QS = [0.05, 0.25, 0.50, 0.75, 0.95]

# ---- turning-point regime bands (net change at the END of +k vs now) -------
# each is a k-scaled per-week band, so horizons are comparable
B_REACCEL = lambda k: 1.35 * math.exp(0.05 * k)   # net upward beyond current trend
B_DECLINE = lambda k: math.exp(-0.06 * k)         # sustained net decline
B_PLATEAU = lambda k: math.exp(0.02 * k)          # upper edge of "net near-zero"


# ============================ helpers ======================================
def fit_beta(med, lo, hi, plo=0.05, phi_=0.95):
    """Beta(a,b) matching a median and a (plo, phi_) interval."""
    def obj(p):
        a, b = np.exp(p)
        d = stats.beta(a, b)
        return [d.ppf(0.5) - med, (d.ppf(phi_) - d.ppf(plo)) - (hi - lo)]
    s = optimize.fsolve(obj, np.log([4.0, 4.0]), full_output=False)
    a, b = np.exp(s)
    return stats.beta(a, b)


def q(arr, axis=0):
    return np.quantile(arr, QS, axis=axis)


def row_int(v):
    return [int(max(0, round(x))) for x in v]


def asc(v):
    """Force lo90<=lo50<=median<=hi50<=hi90 (arrays already ordered by QS)."""
    v = list(v)
    for i in range(1, len(v)):
        if v[i] < v[i - 1]:
            v[i] = v[i - 1]
    return v


# ======================= 1. DRC epidemic simulation =========================
def simulate_drc():
    L0 = RNG.normal(L0_ORG, 0.05 * L0_ORG, N)
    L0 = np.clip(L0, 0.6 * L0_ORG, 1.4 * L0_ORG)
    r1 = RNG.normal(R_NOW_MU, R_NOW_SD, N)
    rinf = RNG.normal(R_INF_MU, R_INF_SD, N)

    # regime shocks: a new provincial epicentre igniting (as Haut-Uele/Tshopo did
    # in July and North Kivu is doing now) vs the Ituri turn generalising
    up = RNG.random(N) < 0.10
    dn = RNG.random(N) < 0.10
    up_mag = RNG.uniform(0.10, 0.30, N) * up
    dn_mag = -RNG.uniform(0.08, 0.25, N) * dn
    k_up = RNG.integers(1, 4, N)
    k_dn = RNG.integers(1, 4, N)

    r = np.zeros((N, 4))
    for k in range(1, 5):
        w = PHI ** (k - 1)
        r[:, k - 1] = w * r1 + (1 - w) * rinf
        r[:, k - 1] += up_mag * (k >= k_up) + dn_mag * (k >= k_dn)

    mu = L0[:, None] * np.exp(np.cumsum(r, axis=1))          # organic case means
    mu = np.maximum(mu, 1.0)

    # ---- deaths: effective lagged CFR on 0.55*prev + 0.45*current -----------
    cfr0 = np.clip(RNG.normal(CFR_MU, CFR_SD, N), 0.36, 0.68)
    dcfr = RNG.normal(-0.005, 0.015, (N, 4))
    cfr = np.clip(cfr0[:, None] + np.cumsum(dcfr, axis=1), 0.30, 0.72)
    mprev = np.concatenate([np.full((N, 1), L0_ORG), mu[:, :3]], axis=1)
    lam = cfr * (0.55 * mprev + 0.45 * mu)                   # organic death means
    lam0 = np.clip(cfr0, 0.36, 0.68) * (0.55 * LPREV_ORG + 0.45 * L0_ORG)

    # ---- observation: NB noise + retrospective batch/harmonisation inflow ----
    def nb(mean, size):
        p = size / (size + mean)
        return RNG.negative_binomial(size, p)

    obs_c = nb(mu, NB_SIZE_C).astype(float)
    obs_d = nb(lam, NB_SIZE_D).astype(float)

    # Retrospective-reconciliation ("batch") inflow. Calibration: over the four
    # weeks to the anchor, documented batch additions were 272 + ~12 = 284 of
    # 2 178 reported cases (13%), but that average is dominated by the single
    # 2026-07-22 harmonisation, so the model uses a routine few-per-cent inflow
    # every week plus an occasional lump (P=0.12/wk), mean total ~10%.
    def batch(lump_med, routine_lo, routine_hi, p_lump=0.12):
        b = RNG.uniform(routine_lo, routine_hi, (N, 4))
        lump = RNG.random((N, 4)) < p_lump
        b += lump * np.exp(RNG.normal(math.log(lump_med), 0.55, (N, 4)))
        return b

    rep_c = obs_c + np.round(mu * batch(0.30, 0.025, 0.075))
    rep_d = obs_d + np.round(lam * batch(0.32, 0.030, 0.090))

    return dict(mu=mu, lam=lam, lam0=lam0, rep_c=rep_c, rep_d=rep_d, cfr=cfr, r=r)


# ================= 2. Uganda re-introduction simulation =====================
# Uganda's episode was declared over on 2026-07-28; the forecast quantity is a
# re-introduction. Hazard: 15 detected importations in 2026-05-11..06-19
# (2.69/wk) collapsed to 0 in the 6.14 weeks to the anchor after Uganda closed
# official crossings, suspended cross-border transport/flights and stood up
# mobile labs at Bwera and Arua. Jeffreys posterior on period 2 alone:
# mean 0.081/wk, median 0.037/wk, 95th pct 0.313/wk. Structural upward pressure
# (4 357 passengers/day into Uganda across 7 PoEs; active DRC border zones
# Mahagi/Aru/Ariwara/Tchomia; WHO "high risk of re-introduction") keeps the
# central rate near the posterior mean.
LAM_IMP_SHAPE, LAM_IMP_SCALE = 1.5, 0.050      # Gamma: mean .075/wk, sd .061
P_LOCAL_GIVEN_IMP = 0.30                       # onward generation given importation
UGA_CFR = 0.20                                 # confirmed CFR for a Uganda case


def simulate_uganda():
    lam = RNG.gamma(LAM_IMP_SHAPE, LAM_IMP_SCALE, N)
    imp = RNG.poisson(lam[:, None] * np.ones((1, 4)))        # importations per week
    local_ev = (RNG.random((N, 4)) < P_LOCAL_GIVEN_IMP) & (imp > 0)
    sec = local_ev * (1 + RNG.poisson(1.8, (N, 4)))          # secondary cases

    new_c = imp.astype(float).copy()
    # secondary cases surface one or two weeks after the index week
    lag = RNG.integers(1, 3, (N, 4))
    for k in range(4):
        for L in (1, 2):
            tgt = k + L
            if tgt < 4:
                m = (lag[:, k] == L)
                new_c[m, tgt] += sec[m, k]
    new_d = RNG.binomial(new_c.astype(int), UGA_CFR).astype(float)

    cum_imp = np.cumsum(imp, axis=1) > 0
    cum_loc = np.cumsum(sec, axis=1) > 0
    return dict(new_c=new_c, new_d=new_d, cum_imp=cum_imp, cum_loc=cum_loc,
                imp=imp, sec=sec)


# ================= 3. under-reporting nowcast (present state) ===============
# Triangulated signals, all in-repo (see reasoning .md):
#  observed cumulative CFR 44.9% (1707/3802) and lag-adjusted ~51-53%, rising
#  32.1->36.6->39.9->44.1->44.9% (WHO attributes the rise to delayed detection,
#  late presentation and community deaths, not severity);
#  62.8% of confirmed deaths in 20-26 Jul occurred outside treatment facilities
#  (92.3% as of 5 Jul); only 15-32.4% of confirmed cases arise from registered
#  contact lists; national contact follow-up 13 420/17 828 (75.3%) with
#  Haut-Uele 52-81%, Tshopo 66%, Kabondo 0%; Ituri test positivity 23-27%
#  (down from 38-63%); mean IPC readiness 38.0% over 947 facilities.
def simulate_underreporting():
    rr_d_drc = fit_beta(0.58, 0.40, 0.76).rvs(N, random_state=RNG)
    cfr_true = fit_beta(0.34, 0.25, 0.47).rvs(N, random_state=RNG)     # BDBV history
    cfr_obs = np.clip(RNG.normal(0.480, 0.035, N), 0.40, 0.58)
    rr_c_drc = np.clip(rr_d_drc * cfr_true / cfr_obs, 0.05, 0.97)

    rr_c_uga = fit_beta(0.88, 0.72, 0.96).rvs(N, random_state=RNG)
    rr_d_uga = fit_beta(0.78, 0.55, 0.93).rvs(N, random_state=RNG)
    # Uganda under-reporting must not exceed DRC's
    rr_c_uga = np.maximum(rr_c_uga, rr_c_drc)
    rr_d_uga = np.maximum(rr_d_uga, rr_d_drc)
    return {("DRC", "cases"): rr_c_drc, ("DRC", "deaths"): rr_d_drc,
            ("Uganda", "cases"): rr_c_uga, ("Uganda", "deaths"): rr_d_uga}


# ================= 4. late reporting (recent-week backfill) =================
# Fractions are of the CURRENT week's TRUE cases, so they carry the permanent
# undercount of 3.4: still_unreported_+4 -> under-reporting_rate from above.
# F_now = share of that cohort's eventually-reported cases already reported at
# forecast_date (2 days after week end); remaining backfill is geometric with
# per-week catch-up rho. F_now / rho medians reflect: INSP and WHO shade only the
# MOST RECENT epi week as incomplete; Ituri/North Kivu lab turnaround ~1 day and
# the North Kivu backlog fully cleared, vs Haut-Uele alert investigation
# 8.9-11.5% within 24 h with ~40 alerts carried over daily, Tshopo 25-34% and no
# deck at all transmitted for 2026-08-02, and continuing DHIS2 harmonisation.
LATE_CFG = {
    ("DRC", "cases"):    dict(f_now=(0.55, 0.38, 0.70), rho=(0.60, 0.40, 0.78)),
    ("DRC", "deaths"):   dict(f_now=(0.50, 0.33, 0.66), rho=(0.56, 0.36, 0.75)),
    ("Uganda", "cases"): dict(f_now=(0.70, 0.50, 0.86), rho=(0.80, 0.58, 0.94)),
    ("Uganda", "deaths"): dict(f_now=(0.72, 0.52, 0.88), rho=(0.82, 0.60, 0.95)),
}


def late_quantities(rr, f_now, rho):
    """Return unreported_now, late_+1..4, still_+1..4 as fractions of true cases."""
    G = np.stack([1 - (1 - rho) ** k for k in range(1, 5)], axis=-1)   # cumulative
    F = f_now[..., None] + (1 - f_now)[..., None] * G
    unrep = 1 - rr * f_now
    Fprev = np.concatenate([f_now[..., None], F[..., :3]], axis=-1)
    late = rr[..., None] * (F - Fprev)
    still = 1 - rr[..., None] * F
    return unrep, late, still


# ============================ 5. spillover =================================
# Weekly importation hazards (per week) for each neighbour of the affected set.
# Uganda's hazard comes from the Uganda simulation above (shared frame).
# Others: structural priors anchored on (a) proximity of ACTIVE transmission,
# (b) movement corridors named in the in-repo evidence, (c) preparedness.
NEIGHBOURS = [
    # name,                       weekly hazard, P(local | imported), basis tag
    ("South Sudan",               0.0205, 0.45, "WHO names South Sudan with Uganda as high-risk; "
     "Ariwara-Aru-Mahagi corridor to Eastern Equatoria; active Aru/Ariwara/Adja; "
     "readiness improved (tabletop 13 Jun, 2 ETUs assessed, 80+ HCW ToT, repeat assessment up)"),
    ("Rwanda",                    0.0100, 0.15, "North Kivu Butembo/Beni/Katwa axis growing +31%/wk and "
     "extending south (Lubero first case 2 Aug on the RN2 to Goma); Goma silent since 25 May; strong system"),
    ("Central African Republic",  0.0060, 0.50, "northward push into Haut-Uele (61 cases) and Tshopo; "
     "Bas-Uele (CAR border) at minimum readiness only from 26 Jul; weakest neighbour health system"),
    ("Kenya",                     0.0050, 0.20, "no DRC land border; air hub and northern trucking corridor "
     "via Uganda; isolation units assessed and SOPs finalised 12 Jul; France/Germany show air exportation"),
    ("Burundi",                   0.0050, 0.35, "South Kivu adjacency (Uvira-Gatumba) but South Kivu silent "
     "52 days; 55 contacts under follow-up there from a Tshopo-imported death"),
    ("Republic of the Congo",     0.0040, 0.35, "Congo-river corridor Kisangani->Kinshasa->Brazzaville; "
     "Tshopo stalled at 7 cases, 13+ days without a case"),
    ("Tanzania",                  0.0038, 0.30, "lake adjacency to South/North Kivu only; completed a repeat "
     "readiness assessment with significant improvement (WHO 19 Jul)"),
    ("Zambia",                    0.0024, 0.30, "borders Haut-Katanga/Tanganyika, no affected province adjacent"),
    ("Angola",                    0.0024, 0.30, "borders Kongo-Central/Kwango/Lunda, no affected province adjacent"),
]


# ============================== writers ====================================
def w(path, header, rows):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="") as fh:
        wr = csv.writer(fh)
        wr.writerow(header)
        wr.writerows(rows)
    print(f"wrote {path}  ({len(rows)} rows)")


def main():
    drc = simulate_drc()
    uga = simulate_uganda()
    rr = simulate_underreporting()

    # ------------------------- 3.1 numbers ---------------------------------
    rows = []
    hdr = ("forecast_date,anchor_date,days_from_anchor,country,metric,type,horizon,"
           "horizon_date,median,lo50,hi50,lo90,hi90").split(",")

    def emit(country, metric, typ, k, vals):
        lo90, lo50, med, hi50, hi90 = asc(vals)
        rows.append([FORECAST_DATE, ANCHOR_DATE, DFA[k], country, metric, typ,
                     f"+{k+1}", HORIZ[k], int(round(med)), int(round(lo50)),
                     int(round(hi50)), int(round(lo90)), int(round(hi90))])

    for country, newc, newd in (("DRC", drc["rep_c"], drc["rep_d"]),
                                ("Uganda", uga["new_c"], uga["new_d"])):
        for metric, arr in (("cases", newc), ("deaths", newd)):
            cum = ANCHOR[country][metric] + np.cumsum(arr, axis=1)
            new_med = []
            for k in range(4):
                vals = asc(q(arr[:, k]))
                new_med.append(int(round(vals[2])))
                emit(country, metric, "new", k, vals)
            # cumulative median is exactly anchor + running sum of the weekly-new
            # medians; the interval bounds stay the simulated cumulative quantiles
            run = ANCHOR[country][metric]
            for k in range(4):
                run += new_med[k]
                vals = asc(np.maximum(q(cum[:, k]), ANCHOR[country][metric]))
                vals[2] = min(max(run, vals[1]), vals[3])
                emit(country, metric, "cumulative", k, vals)
    # Uganda: keep a non-degenerate upper tail rather than a hard zero
    for r_ in rows:
        if r_[3] == "Uganda" and r_[5] == "new" and r_[12] == 0:
            r_[12] = 1
        if r_[3] == "Uganda" and r_[5] == "cumulative":
            r_[12] = max(r_[12], ANCHOR["Uganda"][r_[4]] + 1)
    # sort: country, metric, type, horizon
    order = {"cases": 0, "deaths": 1}
    rows.sort(key=lambda x: (x[3] != "DRC", order[x[4]], x[5] != "new", x[6]))
    w(os.path.join(OUT, "numbers", f"{STAMP}_full.csv"), hdr, rows)

    # --------------------- 3.2 turning points ------------------------------
    hdr2 = ("forecast_date,anchor_date,days_from_anchor,country,metric,event,horizon,"
            "horizon_date,probability").split(",")
    rows2 = []

    def classify(ratio, k):
        reac = ratio > B_REACCEL(k)
        dec = (~reac) & (ratio < B_DECLINE(k))
        plat = (~reac) & (~dec) & (ratio <= B_PLATEAU(k))
        cont = ~(reac | dec | plat)
        return dict(reacceleration=reac.mean(), peak_decline=dec.mean(),
                    plateau=plat.mean(), continued_trend=cont.mean())

    drc_reg = {}
    for metric, num, den in (("cases", drc["mu"], np.full(N, L0_ORG)),
                             ("deaths", drc["lam"], drc["lam0"])):
        for k in range(4):
            drc_reg[(metric, k)] = classify(num[:, k] / den, k + 1)
    # enforce: death regime change <= case regime change at the same horizon
    for k in range(4):
        pc = drc_reg[("cases", k)]
        pd_ = drc_reg[("deaths", k)]
        anyc = 1 - pc["continued_trend"]
        anyd = 1 - pd_["continued_trend"]
        if anyd > anyc:
            s = anyc / anyd
            for e in ("reacceleration", "peak_decline", "plateau"):
                pd_[e] *= s
            pd_["continued_trend"] = 1 - sum(pd_[e] for e in
                                             ("reacceleration", "peak_decline", "plateau"))

    # Uganda regimes, from the re-introduction simulation
    uga_reg = {}
    nc = uga["new_c"]
    nd = uga["new_d"]
    for metric, arr in (("cases", nc), ("deaths", nd)):
        for k in range(4):
            wk = arr[:, k]
            had_before = (arr[:, :k].sum(axis=1) > 0) if k > 0 else np.zeros(N, bool)
            zero = wk == 0
            cont = zero & ~had_before                       # still no transmission
            dec = zero & had_before                         # cluster peaked and ended
            plat = wk == 1                                  # single isolated case
            reac = wk >= 2                                  # cluster / rebound
            uga_reg[(metric, k)] = dict(
                continued_trend=cont.mean(), peak_decline=dec.mean(),
                plateau=plat.mean(), reacceleration=reac.mean())
    for k in range(4):
        pc, pd_ = uga_reg[("cases", k)], uga_reg[("deaths", k)]
        anyc, anyd = 1 - pc["continued_trend"], 1 - pd_["continued_trend"]
        if anyd > anyc and anyd > 0:
            s = anyc / anyd
            for e in ("reacceleration", "peak_decline", "plateau"):
                pd_[e] *= s
            pd_["continued_trend"] = 1 - sum(pd_[e] for e in
                                             ("reacceleration", "peak_decline", "plateau"))

    FLOOR, CEIL = 0.01, 0.99
    for country, reg in (("DRC", drc_reg), ("Uganda", uga_reg)):
        for metric in ("cases", "deaths"):
            for k in range(4):
                p = dict(reg[(metric, k)])
                for e in list(p):
                    p[e] = min(max(p[e], FLOOR), CEIL)
                s = sum(p.values())
                p = {e: v / s for e, v in p.items()}
                anyc = p["reacceleration"] + p["plateau"] + p["peak_decline"]
                for e, v in (("continued_trend", p["continued_trend"]),
                             ("any_substantial_change", anyc),
                             ("plateau", p["plateau"]),
                             ("peak_decline", p["peak_decline"]),
                             ("reacceleration", p["reacceleration"])):
                    rows2.append([FORECAST_DATE, ANCHOR_DATE, DFA[k], country, metric,
                                  e, f"+{k+1}", HORIZ[k], f"{v:.2f}"])
    # re-balance after 2dp rounding so the four regimes sum to exactly 1.00
    by = {}
    for r_ in rows2:
        by.setdefault((r_[3], r_[4], r_[6]), {})[r_[5]] = r_
    for key, grp in by.items():
        vals = {e: float(grp[e][8]) for e in
                ("continued_trend", "plateau", "peak_decline", "reacceleration")}
        diff = round(1.0 - sum(vals.values()), 2)
        if abs(diff) >= 0.005:
            big = max(vals, key=vals.get)
            vals[big] = round(vals[big] + diff, 2)
            grp[big][8] = f"{vals[big]:.2f}"
        grp["any_substantial_change"][8] = (
            f"{vals['plateau'] + vals['peak_decline'] + vals['reacceleration']:.2f}")

    # after 2dp rounding, re-impose "death regime change <= case regime change"
    for country in ("DRC", "Uganda"):
        for k in range(4):
            hz = f"+{k+1}"
            gc, gd = by[(country, "cases", hz)], by[(country, "deaths", hz)]
            anyc = float(gc["any_substantial_change"][8])
            anyd = float(gd["any_substantial_change"][8])
            if anyd > anyc:
                # move the excess from the largest non-continued regime to continued_trend
                excess = round(anyd - anyc, 2)
                order_ = sorted(("plateau", "peak_decline", "reacceleration"),
                                key=lambda e: -float(gd[e][8]))
                for e in order_:
                    v = float(gd[e][8])
                    take = min(excess, round(v - FLOOR, 2))
                    if take > 0:
                        gd[e][8] = f"{v - take:.2f}"
                        excess = round(excess - take, 2)
                    if excess <= 0:
                        break
                newany = sum(float(gd[e][8]) for e in
                             ("plateau", "peak_decline", "reacceleration"))
                gd["any_substantial_change"][8] = f"{newany:.2f}"
                gd["continued_trend"][8] = f"{1 - newany:.2f}"
    w(os.path.join(OUT, "turning_points", f"{STAMP}_full.csv"), hdr2, rows2)

    # -------------------------- 3.3 spillover ------------------------------
    hdr3 = ("forecast_date,anchor_date,days_from_anchor,source_countries,"
            "neighbour_country,event,horizon,horizon_date,probability").split(",")
    rows3 = []
    SRC = "DRC"
    p_imp = {}
    p_loc = {}
    p_imp["Uganda"] = [uga["cum_imp"][:, k].mean() for k in range(4)]
    p_loc["Uganda"] = [uga["cum_loc"][:, k].mean() for k in range(4)]
    for name, lam, pl, _ in NEIGHBOURS:
        p_imp[name] = [1 - math.exp(-lam * (k + 1)) for k in range(4)]
        p_loc[name] = [pl * p for p in p_imp[name]]
    names = ["Uganda"] + [n for n, *_ in NEIGHBOURS]
    for name in names:
        for ev, series in (("imported_case", p_imp[name]), ("local_transmission", p_loc[name])):
            run = 0.0
            for k in range(4):
                v = min(max(series[k], 0.0005), 0.995)
                v = max(v, run)                      # cumulative -> non-decreasing
                run = v
                rows3.append([FORECAST_DATE, ANCHOR_DATE, DFA[k], SRC, name, ev,
                              f"+{k+1}", HORIZ[k], v])
    # local <= imported, elementwise
    idx3 = {(r_[4], r_[5], r_[6]): r_ for r_ in rows3}
    for name in names:
        for k in range(4):
            a = idx3[(name, "imported_case", f"+{k+1}")]
            b = idx3[(name, "local_transmission", f"+{k+1}")]
            b[8] = min(b[8], a[8])
    # ANY_NEIGHBOUR
    for ev in ("imported_case", "local_transmission"):
        run = 0.0
        for k in range(4):
            ps = [idx3[(n, ev, f"+{k+1}")][8] for n in names]
            v = 1 - np.prod([1 - p for p in ps])
            v = max(min(v, 0.995), run)
            run = v
            rows3.append([FORECAST_DATE, ANCHOR_DATE, DFA[k], SRC, "ANY_NEIGHBOUR", ev,
                          f"+{k+1}", HORIZ[k], v])
    for r_ in rows3:
        r_[8] = f"{r_[8]:.4f}"
    w(os.path.join(OUT, "spread", f"{STAMP}_full.csv"), hdr3, rows3)

    # ---------------------- 3.4 under-reporting ----------------------------
    hdr4 = ("forecast_date,anchor_date,country,metric,quantity,median,lo50,hi50,"
            "lo90,hi90").split(",")
    rows4 = []
    for country in ("DRC", "Uganda"):
        for metric in ("cases", "deaths"):
            r_ = rr[(country, metric)]
            qr = asc(q(r_))                                   # reporting_rate
            qu = asc(q(1 - r_))                               # underreporting_rate
            qf = asc(q(1 / r_))                               # underreporting_factor
            rows4.append([FORECAST_DATE, ANCHOR_DATE, country, metric, "reporting_rate"]
                         + [f"{qr[2]:.3f}", f"{qr[1]:.3f}", f"{qr[3]:.3f}",
                            f"{qr[0]:.3f}", f"{qr[4]:.3f}"])
            rows4.append([FORECAST_DATE, ANCHOR_DATE, country, metric, "underreporting_rate"]
                         + [f"{qu[2]:.3f}", f"{qu[1]:.3f}", f"{qu[3]:.3f}",
                            f"{qu[0]:.3f}", f"{qu[4]:.3f}"])
            rows4.append([FORECAST_DATE, ANCHOR_DATE, country, metric, "underreporting_factor"]
                         + [f"{qf[2]:.2f}", f"{qf[1]:.2f}", f"{qf[3]:.2f}",
                            f"{qf[0]:.2f}", f"{qf[4]:.2f}"])
    w(os.path.join(OUT, "underreporting", f"{STAMP}_full.csv"), hdr4, rows4)

    # -------------------- 3.5 late reporting -------------------------------
    hdr5 = ("forecast_date,anchor_date,current_week_ending,country,metric,quantity,"
            "horizon,horizon_week_ending,median,lo50,hi50,lo90,hi90").split(",")
    rows5 = []
    for country in ("DRC", "Uganda"):
        for metric in ("cases", "deaths"):
            cfg = LATE_CFG[(country, metric)]
            r_ = rr[(country, metric)]
            f_now = fit_beta(*cfg["f_now"]).rvs(N, random_state=RNG)
            rho = fit_beta(*cfg["rho"]).rvs(N, random_state=RNG)
            unrep, late, still = late_quantities(r_, f_now, rho)
            # exactly-coherent medians from the median-parameter path
            m_rr = np.median(r_)
            m_un, m_late, m_still = late_quantities(
                np.array([m_rr]), np.array([np.median(f_now)]), np.array([np.median(rho)]))

            def out(qty, hz, hwe, sample, med):
                v = asc(q(sample))
                med = min(max(med, v[0]), v[4])
                rows5.append([FORECAST_DATE, ANCHOR_DATE, CURRENT_WEEK_ENDING, country,
                              metric, qty, hz, hwe, f"{med:.3f}", f"{v[1]:.3f}",
                              f"{v[3]:.3f}", f"{v[0]:.3f}", f"{v[4]:.3f}"])

            out("unreported_this_week", "0", CURRENT_WEEK_ENDING, unrep, float(m_un[0]))
            for k in range(4):
                out("late_report_fraction", f"+{k+1}", HORIZ[k], late[:, k],
                    float(m_late[0, k]))
            for k in range(4):
                out("still_unreported_fraction", f"+{k+1}", HORIZ[k], still[:, k],
                    float(m_still[0, k]))
    w(os.path.join(OUT, "future_underreporting", f"{STAMP}_full.csv"), hdr5, rows5)

    # ------------------------- diagnostics ---------------------------------
    print("\n=== diagnostics ===")
    cumc = ANCHOR["DRC"]["cases"] + np.cumsum(drc["rep_c"], axis=1)
    cumd = ANCHOR["DRC"]["deaths"] + np.cumsum(drc["rep_d"], axis=1)
    for k in range(4):
        print(f"  DRC +{k+1}: new cases med {np.median(drc['rep_c'][:,k]):7.1f} | "
              f"cum {np.median(cumc[:,k]):8.1f} | new deaths {np.median(drc['rep_d'][:,k]):6.1f} | "
              f"cum {np.median(cumd[:,k]):7.1f} | implied cumCFR {np.median(cumd[:,k])/np.median(cumc[:,k]):.3f}")
    print(f"  DRC organic mu medians: {[round(float(np.median(drc['mu'][:,k])),1) for k in range(4)]}")
    print(f"  P(weekly organic cases at +4 < now) = {(drc['mu'][:,3] < L0_ORG).mean():.3f}")
    print(f"  Uganda P(>=1 new confirmed case by +k) = "
          f"{[round(float(uga['cum_imp'][:,k].mean()),4) for k in range(4)]}")
    print(f"  Uganda P(local transmission by +k)     = "
          f"{[round(float(uga['cum_loc'][:,k].mean()),4) for k in range(4)]}")
    for key in rr:
        print(f"  rr {key}: median {np.median(rr[key]):.3f}  "
              f"90% [{np.quantile(rr[key],0.05):.3f}, {np.quantile(rr[key],0.95):.3f}]")
    print(f"  implied true CFR (median rr): "
          f"{ANCHOR['DRC']['deaths']/ANCHOR['DRC']['cases'] * np.median(rr[('DRC','cases')])/np.median(rr[('DRC','deaths')]):.3f}")


if __name__ == "__main__":
    main()
