"""Monte-Carlo four-week-ahead forecast of REPORTED CONFIRMED Ebola (Bundibugyo virus)
cases and deaths, DR Congo and Uganda, forecast_date 2026-07-28.

All outbreak figures come from the repository:
  data/processed/DRC_numerical_data_daily.csv                     (INSP sitreps, DRC)
  data/processed/uganda/numerical_data_uganda_numerical_values.csv (Uganda MoH dashboard)
  data/processed/uganda/numerical_data_uganda_cases.csv
  data/{context,spread,npi,pharma}-summaries/*.json, data/web_research/*.json
  data/raw/bdbv2026_mobility_data/data/cross-border-movements/processed/
      cross_border__poe_passengers__static.csv

Method references (see the reasoning note for full citations):
  Nouvellet et al. 2018 Epidemics 22:29-35 - log-linear growth + branching projection
  WHO Ebola Response Team 2014 NEJM 371:1481 - EVD serial interval 15.3 +/- 9.3 d
  MacNeil et al. 2010 Emerg Infect Dis 16(12) - BDBV Uganda 2007-08 CFR 40% (43 acute confirmed)
  Kratz et al. 2015 PLoS ONE - BDBV Isiro DRC 2012, 62 cases / 34 deaths, CFR 54.8%

Writes: forecasts/numbers/2026-07-28_full.csv
"""
import numpy as np
import pandas as pd

REPO = "/home/user/Ebola-Forecast-Claude-all-data-Full"
RNG = np.random.default_rng(20260728)
NSIM = 200_000

FORECAST_DATE = pd.Timestamp("2026-07-28")
HORIZONS = [pd.Timestamp(x) for x in
            ("2026-08-02", "2026-08-09", "2026-08-16", "2026-08-23")]  # Sunday week-endings

# ---------------------------------------------------------------------------
# 1. ANCHORS  (in-repo, most authoritative source per country)
# ---------------------------------------------------------------------------
drc = pd.read_csv(f"{REPO}/data/processed/DRC_numerical_data_daily.csv", parse_dates=["date"])
drc = drc.sort_values("date")
DRC_ANCHOR_DATE = drc["date"].iloc[-1]                                   # 2026-07-25
DRC_C0 = int(drc["national_cumulative_confirmed_cases"].iloc[-1])        # 3200
DRC_D0 = int(drc["national_cumulative_confirmed_deaths"].iloc[-1])       # 1405

uga = pd.read_csv(f"{REPO}/data/processed/uganda/numerical_data_uganda_numerical_values.csv",
                  parse_dates=["date"])
UGA_ANCHOR_DATE = uga["date"].iloc[-1]                                   # 2026-07-21
UGA_C0 = int(uga["cumulative_confirmed_cases"].iloc[-1])                 # 20
UGA_D0 = int(uga["cumulative_deaths"].iloc[-1])                          # 2

DRC_DAYS = [(h - DRC_ANCHOR_DATE).days for h in HORIZONS]                # 8, 15, 22, 29
UGA_DAYS = [(h - UGA_ANCHOR_DATE).days for h in HORIZONS]                # 12, 19, 26, 33
DRC_BLOCK = np.diff([0] + DRC_DAYS)                                      # 8, 7, 7, 7

# ---------------------------------------------------------------------------
# 2. DRC CASE ENGINE
#    lambda(t) = lambda0 * exp( (a/k)(1 - e^{-k t}) ),  a = r1/7 (daily log-growth at
#    the anchor), k = -ln(phi)/7 (weekly damping of the growth rate).
#    Calibration (reasoning/2026-07-28_numbers-forecast-full_fit.py, backlog-adjusted):
#      28-day log-linear fit: lambda0 = 91.3/d, weekly r = 0.221 (ratio 1.247)
#      21-day fit:            lambda0 = 94.1/d, weekly r = 0.255 (ratio 1.290)
#      14-day fit:            lambda0 =104.7/d, weekly r = 0.407 (ratio 1.502)
#      deaths 28-day fit:     lambda0 = 46.7/d, weekly r = 0.200 (ratio 1.221)
# ---------------------------------------------------------------------------
LAM0_MED, LAM0_LOGSD = 95.0, 0.09
R1_MEAN, R1_SD, R1_LO, R1_HI = 0.22, 0.115, -0.15, 0.50     # weekly log-growth at anchor
PHI_MEAN, PHI_SD, PHI_LO, PHI_HI = 0.80, 0.16, 0.38, 1.08   # weekly damping of r
BLOCK_LOGSD = 0.13                                          # weekly process/report noise

# retrospective database-harmonisation lumps (one observed 22 Jul: +272 cases / +174 deaths
# beyond the 97/62 notified that day; earlier DHIS2 cleanings 28 May and 17 Jun)
LUMP_P_WEEK, LUMP_MED, LUMP_LOGSD = 0.22, 170.0, 0.85
LUMP_DEATH_FRAC = (0.45, 0.80)                              # observed 174/272 = 0.64

# reporting suppression (repeated response-worker strikes in Bunia; insecurity)
SUPPRESS_P, SUPPRESS_RANGE, SUPPRESS_CARRY = 0.13, (0.40, 0.80), 0.5

# deaths: new deaths_h = kappa_h * blend(0.5 * cases_h + 0.5 * cases_{h-1})
# observed blend ratio: 0.454 (w/e 28 Jun), 0.491 (5 Jul), 0.600 (12 Jul), 0.621 (19 Jul),
# 0.601 for the 7 days ending at the anchor 25 Jul (backlog-adjusted)
KAPPA_PATH = np.array([0.595, 0.580, 0.566, 0.552])
KAPPA_LEVEL_SD, KAPPA_BLOCK_SD, KAPPA_CLIP = 0.070, 0.040, (0.30, 0.76)
CFR_BAND = (0.38, 0.58)   # cumulative confirmed CFR kept inside the BDBV-supported band


def truncnorm(mean, sd, lo, hi, n):
    x = RNG.normal(mean, sd, n)
    while True:
        bad = (x < lo) | (x > hi)
        if not bad.any():
            return x
        x[bad] = RNG.normal(mean, sd, bad.sum())


lam0 = LAM0_MED * np.exp(RNG.normal(0, LAM0_LOGSD, NSIM))
r1 = truncnorm(R1_MEAN, R1_SD, R1_LO, R1_HI, NSIM)
phi = truncnorm(PHI_MEAN, PHI_SD, PHI_LO, PHI_HI, NSIM)

a = r1 / 7.0
k = -np.log(phi) / 7.0
k = np.where(np.abs(k) < 1e-9, 1e-9, k)

def cum_log_growth(t):
    return (a / k) * (1.0 - np.exp(-k * t))

# expected new confirmations per day, summed inside each horizon block
day_edges = np.concatenate([[0], np.cumsum(DRC_BLOCK)])
block_mu = np.zeros((NSIM, 4))
for b in range(4):
    days = np.arange(day_edges[b] + 1, day_edges[b + 1] + 1)
    block_mu[:, b] = sum(lam0 * np.exp(cum_log_growth(float(t))) for t in days)

# the 7 days ending at the anchor, used as the lagged term for block 1 deaths
mu_block0 = sum(lam0 * np.exp(cum_log_growth(float(t))) for t in range(-6, 1))

# stochastic layers -----------------------------------------------------------
noise = np.exp(RNG.normal(0, BLOCK_LOGSD, (NSIM, 4)))
notified = block_mu * noise

lump_p = LUMP_P_WEEK * (DRC_BLOCK / 7.0)
lump_hit = RNG.random((NSIM, 4)) < lump_p
lump_sz = LUMP_MED * np.exp(RNG.normal(0, LUMP_LOGSD, (NSIM, 4)))
lump_cases = np.where(lump_hit, lump_sz, 0.0)
lump_dfrac = RNG.uniform(*LUMP_DEATH_FRAC, (NSIM, 4))

sup_hit = RNG.random((NSIM, 4)) < SUPPRESS_P
sup_mult = np.where(sup_hit, RNG.uniform(*SUPPRESS_RANGE, (NSIM, 4)), 1.0)

new_cases = np.zeros((NSIM, 4))
carry = np.zeros(NSIM)
for b in range(4):
    avail = notified[:, b] + carry
    rep = avail * sup_mult[:, b]
    carry = (avail - rep) * SUPPRESS_CARRY
    new_cases[:, b] = rep + lump_cases[:, b]

# deaths ----------------------------------------------------------------------
kappa = (KAPPA_PATH[None, :]
         + RNG.normal(0, KAPPA_LEVEL_SD, (NSIM, 1))
         + RNG.normal(0, KAPPA_BLOCK_SD, (NSIM, 4)))
kappa = np.clip(kappa, *KAPPA_CLIP)

# work on a 7-day-equivalent notification basis so the 8-day first block is comparable
notif_7d = np.zeros((NSIM, 5))
notif_7d[:, 0] = mu_block0
for b in range(4):
    notif_7d[:, b + 1] = (new_cases[:, b] - lump_cases[:, b]) * 7.0 / DRC_BLOCK[b]

new_deaths = np.zeros((NSIM, 4))
for b in range(4):
    blend = 0.5 * notif_7d[:, b + 1] + 0.5 * notif_7d[:, b]
    new_deaths[:, b] = kappa[:, b] * blend * DRC_BLOCK[b] / 7.0 \
        + lump_cases[:, b] * lump_dfrac[:, b]

cum_cases = DRC_C0 + np.cumsum(new_cases, axis=1)
cum_deaths = DRC_D0 + np.cumsum(new_deaths, axis=1)

# keep the implied cumulative confirmed CFR inside the data-supported band
for b in range(4):
    lo = CFR_BAND[0] * cum_cases[:, b]
    hi = CFR_BAND[1] * cum_cases[:, b]
    floor = DRC_D0 if b == 0 else cum_deaths[:, b - 1]
    cum_deaths[:, b] = np.clip(cum_deaths[:, b], np.maximum(lo, floor), np.maximum(hi, floor))
new_deaths = np.diff(np.column_stack([np.full(NSIM, DRC_D0), cum_deaths]), axis=1)

DRC = dict(new_cases=new_cases, cum_cases=cum_cases,
           new_deaths=new_deaths, cum_deaths=cum_deaths)

# ---------------------------------------------------------------------------
# 3. UGANDA ENGINE - importation hazard proportional to DRC confirmed incidence
#    Zero new Ugandan confirmed cases from 22 Jun to 25 Jul 2026 (Africa CDC briefs to
#    21 Jul and INSP/Africa CDC reporting to 25 Jul all record Uganda unchanged at
#    20/2), a period over which DRC reported 3,200 - 1,048 = 2,152 new confirmed cases.
#    Jeffreys Gamma(0.5, 2152) posterior for importations per DRC confirmed case,
#    times a control factor for the border measures documented in the repository
#    (PoE screening 80-96 activated points, mobile labs at Bwera/Arua, Kasenyi lab
#    from 23 Jul, all 831 contacts closed, medical-referral pathway shut).
#    Uganda's forecast blocks are 12/7/7/7 days from its 21 Jul dashboard anchor, but
#    22-25 Jul are already observed as zero, so only DRC cases forecast from 26 Jul
#    onward contribute exposure - no double counting of that window.
# ---------------------------------------------------------------------------
UGA_EXPOSURE_DRC_CASES = float(
    DRC_C0 - int(drc.loc[drc["date"] == pd.Timestamp("2026-06-21"),
                         "national_cumulative_confirmed_cases"].iloc[0]))   # 3200 - 1048
theta = RNG.gamma(shape=0.5, scale=1.0 / UGA_EXPOSURE_DRC_CASES, size=NSIM)
control = RNG.uniform(0.35, 0.95, NSIM)
drc_exposure = new_cases.copy()

uga_new_cases = np.zeros((NSIM, 4), dtype=np.int64)
uga_new_deaths = np.zeros((NSIM, 4), dtype=np.int64)
# CFR for a fresh importation. Uganda's realised confirmed CFR is 2/20 = 10% (WHO's
# all-case 3/21 = 14.3%), but those cases were caught inside a Kampala hospital and
# contact-tracing net; a re-importation now would come from an Ituri epicentre running
# a 43.9% confirmed CFR with >60% of deaths in the community. Beta(2.2, 5.5): mean
# 0.286, 90% range ~0.06-0.58, i.e. between Uganda's realised value and DRC's.
P_DEATH_A, P_DEATH_B = 2.2, 5.5
pdeath = RNG.beta(P_DEATH_A, P_DEATH_B, NSIM)
for b in range(4):
    mu = theta * control * drc_exposure[:, b]
    n_imp = RNG.poisson(mu)
    tot = np.zeros(NSIM, dtype=np.int64)
    mx = int(n_imp.max())
    for j in range(mx):                              # chain size per importation
        act = n_imp > j
        if not act.any():
            continue
        # 1 index case + onward transmission, R_eff ~ 0.33 (Uganda: 20 cases / 15 imports)
        sec = RNG.negative_binomial(0.5, 0.5 / (0.5 + 0.45), act.sum())
        tot[act] += 1 + np.minimum(sec, 40)
    uga_new_cases[:, b] = tot
    uga_new_deaths[:, b] = RNG.binomial(tot, pdeath)

uga_cum_cases = UGA_C0 + np.cumsum(uga_new_cases, axis=1)
uga_cum_deaths = UGA_D0 + np.cumsum(uga_new_deaths, axis=1)
UGA = dict(new_cases=uga_new_cases, cum_cases=uga_cum_cases,
           new_deaths=uga_new_deaths, cum_deaths=uga_cum_deaths)

# ---------------------------------------------------------------------------
# 4. QUANTILES -> CSV
# ---------------------------------------------------------------------------
QS = [0.05, 0.25, 0.50, 0.75, 0.95]

def qrow(sample):
    q = np.quantile(sample, QS)
    q = np.maximum(np.round(q), 0).astype(int)
    q = np.maximum.accumulate(q)                                  # enforce ordering
    return dict(median=q[2], lo50=q[1], hi50=q[3], lo90=q[0], hi90=q[4])

rows = []
for country, res, anchor_date, days, c0, d0 in (
        ("DRC", DRC, DRC_ANCHOR_DATE, DRC_DAYS, DRC_C0, DRC_D0),
        ("Uganda", UGA, UGA_ANCHOR_DATE, UGA_DAYS, UGA_C0, UGA_D0)):
    for metric, typ, key, floor in (("cases", "new", "new_cases", 0),
                                    ("cases", "cumulative", "cum_cases", c0),
                                    ("deaths", "new", "new_deaths", 0),
                                    ("deaths", "cumulative", "cum_deaths", d0)):
        for h in range(4):
            q = qrow(res[key][:, h])
            for kq in ("lo90", "lo50", "median", "hi50", "hi90"):
                q[kq] = max(q[kq], floor)
            rows.append(dict(
                forecast_date=FORECAST_DATE.date(), anchor_date=anchor_date.date(),
                days_from_anchor=days[h], country=country, metric=metric, type=typ,
                horizon=f"+{h+1}", horizon_date=HORIZONS[h].date(), **q))

out = pd.DataFrame(rows)[["forecast_date", "anchor_date", "days_from_anchor", "country",
                          "metric", "type", "horizon", "horizon_date",
                          "median", "lo50", "hi50", "lo90", "hi90"]]

# make cumulative rows exactly anchor + running sum of the weekly-new medians/quantiles
# (medians of sums differ slightly from sums of medians; re-derive from the paths)
for country, res, c0, d0 in (("DRC", DRC, DRC_C0, DRC_D0), ("Uganda", UGA, UGA_C0, UGA_D0)):
    for metric, nk, ck, base in (("cases", "new_cases", "cum_cases", c0),
                                 ("deaths", "new_deaths", "cum_deaths", d0)):
        med_new = [int(round(np.median(res[nk][:, h]))) for h in range(4)]
        run = base
        for h in range(4):
            run += med_new[h]
            m = ((out.country == country) & (out.metric == metric) &
                 (out.type == "cumulative") & (out.horizon == f"+{h+1}"))
            out.loc[m, "median"] = run
            mn = ((out.country == country) & (out.metric == metric) &
                  (out.type == "new") & (out.horizon == f"+{h+1}"))
            out.loc[mn, "median"] = med_new[h]
        # re-impose ordering after the median substitution
        for typ in ("new", "cumulative"):
            for h in range(4):
                m = ((out.country == country) & (out.metric == metric) &
                     (out.type == typ) & (out.horizon == f"+{h+1}"))
                r = out.loc[m].iloc[0]
                v = sorted([r.lo90, r.lo50, r["median"], r.hi50, r.hi90])
                lo90, lo50, med, hi50, hi90 = v
                med = r["median"]
                lo50 = min(lo50, med); lo90 = min(lo90, lo50)
                hi50 = max(hi50, med); hi90 = max(hi90, hi50)
                out.loc[m, ["lo90", "lo50", "median", "hi50", "hi90"]] = \
                    [lo90, lo50, med, hi50, hi90]

path = f"{REPO}/forecasts/numbers/2026-07-28_full.csv"
out.to_csv(path, index=False)
print(out.to_string(index=False))
print("\nwritten:", path)

# ---------------------------------------------------------------------------
# 5. DIAGNOSTICS
# ---------------------------------------------------------------------------
print("\n--- DRC implied cumulative confirmed CFR (median / 5th / 95th) ---")
for h in range(4):
    r = cum_deaths[:, h] / cum_cases[:, h]
    print(f"  {HORIZONS[h].date()}  {np.median(r):.3f}   "
          f"[{np.quantile(r,0.05):.3f}, {np.quantile(r,0.95):.3f}]")

print("\n--- DRC weekly-new confirmed cases, median (per 7 days) ---")
for h in range(4):
    print(f"  {HORIZONS[h].date()}  {np.median(new_cases[:,h])*7/DRC_BLOCK[h]:.0f}")

print("\n--- Uganda: probability of >=1 new confirmed case ---")
cumP = 0
for h in range(4):
    print(f"  in block {h+1}: {(uga_new_cases[:,h]>0).mean():.3f}   "
          f"cumulative by {HORIZONS[h].date()}: "
          f"{(uga_cum_cases[:,h]>UGA_C0).mean():.3f}")
print(f"  P(>=1 new confirmed death by 2026-08-23): "
      f"{(uga_cum_deaths[:,3]>UGA_D0).mean():.3f}")
