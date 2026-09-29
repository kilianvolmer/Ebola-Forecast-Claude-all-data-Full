#!/usr/bin/env python3
"""
2026-09-29 combined five-deliverable BDBV forecast for DRC — STAGE 1: FIT.

Reads only in-repo current-outbreak data:
  data/processed/DRC_numerical_data_daily.csv   (national cumulative confirmed cases / deaths)
and the provincial / community-death daily splits quoted in
  data/spread-summaries/spread_summary.json     (INSP SitRep N deg 129-135, reporting days 2026-09-20..26)
which are transcribed here as literal constants with their SitRep number (see PROV_7D / COMM_7D).

Outputs reasoning/2026-09-29_all-forecast-full_fit.json used by the model stage.

No web source supplies any current-outbreak figure.
"""
import csv, json, math, datetime as dt
from pathlib import Path

ROOT = Path("/home/user/Ebola-Forecast-Claude-all-data-Full")
SERIES = ROOT / "data/processed/DRC_numerical_data_daily.csv"
OUT = ROOT / "reasoning/2026-09-29_all-forecast-full_fit.json"

FORECAST_DATE = dt.date(2026, 9, 29)
CUTOFF = "2026-09-29T01:00Z"

# ---------------------------------------------------------------- load series
def load():
    C, D = {}, {}
    with open(SERIES) as f:
        for r in csv.DictReader(f):
            d = dt.date.fromisoformat(r["date"])
            if r["national_cumulative_confirmed_cases"]:
                C[d] = int(r["national_cumulative_confirmed_cases"])
            if r["national_cumulative_confirmed_deaths"]:
                D[d] = int(r["national_cumulative_confirmed_deaths"])
    return C, D

C, D = load()
anchor_date = max(d for d in C if d in D)          # both metrics present
assert anchor_date == max(C) == max(D)
A_C, A_D = C[anchor_date], D[anchor_date]

# monotonicity check
def mono(S):
    ks = sorted(S)
    return [(str(a), str(b), S[b] - S[a]) for a, b in zip(ks, ks[1:]) if S[b] < S[a]]

# ---------------------------------------------------------------- increments
def increments(S):
    """[(end_date, interval_days, increment)] over consecutive observed days."""
    ks = sorted(S)
    out = []
    for a, b in zip(ks, ks[1:]):
        out.append((b, (b - a).days, S[b] - S[a]))
    return out

INC_C, INC_D = increments(C), increments(D)

# The single documented data-reconciliation batch: 2026-07-22 (+369 cases, +236 deaths in one day).
# WHO quantified 272/839 cases (32.4%) and 174/470 deaths (37.0%) of that week as reconciliation,
# not new infections.  Excluded from every trend fit (both metrics).
BATCH_DAYS = {dt.date(2026, 7, 22)}

# ---------------------------------------------------------------- day of week
def dow_factors(INC, start):
    """Empirical-Bayes-shrunk multiplicative day-of-week factors on 1-day intervals."""
    tot, n = {}, {}
    for (d, gap, inc) in INC:
        if gap != 1 or d < start or d in BATCH_DAYS:
            continue
        tot[d.weekday()] = tot.get(d.weekday(), 0) + inc
        n[d.weekday()] = n.get(d.weekday(), 0) + 1
    mean = sum(tot.values()) / sum(n.values())
    raw = {k: (tot[k] / n[k]) / mean for k in tot}
    SHRINK = 0.5                       # judgment: halve the empirical deviation
    f = {k: 1 + SHRINK * (v - 1) for k, v in raw.items()}
    s = sum(f[k] * n[k] for k in f) / sum(n.values())
    return {k: v / s for k, v in f.items()}, raw

DOW_C, DOW_C_raw = dow_factors(INC_C, dt.date(2026, 8, 1))
DOW_D, DOW_D_raw = dow_factors(INC_D, dt.date(2026, 8, 1))

# ---------------------------------------------------------------- NB trend fit
def nb_fit(INC, dowf, start, anchor):
    """
    Negative-binomial log-linear fit to interval increments:
        y_i ~ NB(mu_i, phi),  mu_i = exposure_i * exp(a + b * t_i)
    exposure = sum of day-of-week factors over the interval (so reporting gaps
    merge with their catch-up day and dow composition is handled).
    t = days from anchor (<=0), IRLS-style Newton on (a, b), then method-of-moments phi.
    Returns level/day at anchor, growth/day, and the asymptotic covariance of (a,b).
    """
    rows = []
    for (d, gap, inc) in INC:
        if d < start or d in BATCH_DAYS or inc < 0:
            continue
        expo = sum(dowf[((d - dt.timedelta(days=k)).weekday())] for k in range(gap))
        rows.append(((d - anchor).days, expo, inc))
    if len(rows) < 6:
        return None
    a, b = math.log(sum(r[2] for r in rows) / sum(r[1] for r in rows)), 0.0
    phi = 30.0
    for _ in range(200):
        g = [0.0, 0.0]; H = [[0.0, 0.0], [0.0, 0.0]]
        for (t, e, y) in rows:
            mu = e * math.exp(a + b * t)
            w = mu / (1 + mu / phi)            # NB weight
            r = (y - mu) / (1 + mu / phi)
            g[0] += r;      g[1] += r * t
            H[0][0] += w;   H[0][1] += w * t
            H[1][0] += w * t; H[1][1] += w * t * t
        det = H[0][0] * H[1][1] - H[0][1] * H[1][0]
        if abs(det) < 1e-12:
            break
        da = (g[0] * H[1][1] - g[1] * H[0][1]) / det
        db = (H[0][0] * g[1] - H[1][0] * g[0]) / det
        a += da; b += db
        # moment update for phi
        s = 0.0
        for (t, e, y) in rows:
            mu = e * math.exp(a + b * t)
            s += (y - mu) ** 2 / max(mu, 1e-9)
        chi = s / max(len(rows) - 2, 1)
        mbar = sum(e * math.exp(a + b * t) for (t, e, y) in rows) / len(rows)
        phi = max(3.0, mbar / max(chi - 1.0, 1e-3))
        if abs(da) < 1e-10 and abs(db) < 1e-10:
            break
    det = H[0][0] * H[1][1] - H[0][1] * H[1][0]
    cov = [[H[1][1] / det, -H[0][1] / det], [-H[1][0] / det, H[0][0] / det]]
    return dict(n=len(rows), a=a, b=b, phi=phi, cov=cov,
                level=math.exp(a), growth_week=math.exp(b * 7) - 1)

WINDOW_STARTS = ["2026-07-13", "2026-07-27", "2026-08-03", "2026-08-10",
                 "2026-08-17", "2026-08-24", "2026-08-31", "2026-09-07"]

fits = {"cases": {}, "deaths": {}}
for s in WINDOW_STARTS:
    d0 = dt.date.fromisoformat(s)
    fits["cases"][s] = nb_fit(INC_C, DOW_C, d0, anchor_date)
    fits["deaths"][s] = nb_fit(INC_D, DOW_D, d0, anchor_date)

# ---------------------------------------------------------------- R from r
# Wallinga & Lipsitch 2007 with gamma generation interval; WHO Ebola Response Team
# NEJM 2014 / Nash et al. LID 2024: mean 15.3 d, sd 9.3 d  => kappa = (15.3/9.3)^2
TG, SD = 15.3, 9.3
KAPPA = (TG / SD) ** 2
def R_of_r(r):
    return (1 + r * TG / KAPPA) ** KAPPA

# ---------------------------------------------------------------- weekly table
def weekly(S, end, n):
    out = []
    for k in range(n):
        b = end - dt.timedelta(days=7 * k)
        a = b - dt.timedelta(days=7)
        if a in S and b in S:
            out.append((str(b), S[b] - S[a]))
    return list(reversed(out))

WK_C = weekly(C, anchor_date, 12)
WK_D = weekly(D, anchor_date, 12)

# ---------------------------------------------------------------- trailing rates
def trailing(S, end, days):
    a = end - dt.timedelta(days=days)
    return (S[end] - S[a]) / days if a in S else None

TRAIL = {m: {d: trailing(S, anchor_date, d) for d in (7, 14, 21, 28)}
         for m, S in (("cases", C), ("deaths", D))}
PREV7 = {m: (S[anchor_date - dt.timedelta(days=7)] - S[anchor_date - dt.timedelta(days=14)]) / 7
         for m, S in (("cases", C), ("deaths", D))}

# ---------------------------------------------------------------- in-repo provincial / community splits
# INSP SitRep N deg 129..135, reporting days 2026-09-20 .. 2026-09-26, transcribed from
# data/spread-summaries/spread_summary.json (DRC national + provincial entries).
PROV_7D = {                  # new confirmed cases, 2026-09-20 .. 2026-09-26
    "2026-09-20": dict(Ituri=34, NordKivu=23, HautUele=4, Tshopo=0, BasUele=0, SudUbangi=0, total=61),
    "2026-09-21": dict(Ituri=19, NordKivu=13, HautUele=5, Tshopo=3, BasUele=0, SudUbangi=0, total=40),
    "2026-09-22": dict(Ituri=35, NordKivu=11, HautUele=0, Tshopo=0, BasUele=0, SudUbangi=1, total=47),
    "2026-09-23": dict(Ituri=31, NordKivu=31, HautUele=6, Tshopo=1, BasUele=1, SudUbangi=0, total=70),
    "2026-09-24": dict(Ituri=35, NordKivu=17, HautUele=3, Tshopo=0, BasUele=1, SudUbangi=0, total=56),
    "2026-09-25": dict(Ituri=31, NordKivu=9,  HautUele=3, Tshopo=0, BasUele=0, SudUbangi=0, total=43),
    "2026-09-26": dict(Ituri=57, NordKivu=17, HautUele=3, Tshopo=0, BasUele=1, SudUbangi=0, total=78),
}
PROV_PREV7 = {               # 2026-09-13 .. 2026-09-19, same source (SitRep N deg 122-128)
    "Ituri": 298, "NordKivu": 133, "HautUele": 28, "Tshopo": 11, "BasUele": 2, "SudUbangi": 0, "total": 472}
COMM_7D = {                  # community deaths confirmed by post-mortem swab / intra-CTE deaths
    "2026-09-20": (22, 11), "2026-09-21": (14, 13), "2026-09-22": (13, 7), "2026-09-23": (11, 9),
    "2026-09-24": (23, 11), "2026-09-25": (10, 9),  "2026-09-26": (34, 15)}
COMM_PREV7 = (137, 87)       # 2026-09-13..19, prior round's transcription of SitRep N deg 122-128
# national samples analysed / positives, INSP daily (in-repo context_summary.json)
LAB_7D = {"2026-09-20": (395, 61), "2026-09-21": (384, 40), "2026-09-23": (453, 70),
          "2026-09-24": (446, 56), "2026-09-25": (474, 43), "2026-09-26": (422, 78)}
LAB_PREV = {"2026-09-13": (387, 58), "2026-09-19": (292, 58)}
# national contact-follow-up rate, INSP daily
FOLLOWUP = {"2026-09-19": .799, "2026-09-20": .814, "2026-09-21": .845, "2026-09-22": .783,
            "2026-09-23": .834, "2026-09-24": .792, "2026-09-25": .778, "2026-09-26": .747}

prov7 = {k: sum(v[k] for v in PROV_7D.values()) for k in
         ("Ituri", "NordKivu", "HautUele", "Tshopo", "BasUele", "SudUbangi", "total")}
comm7 = sum(a for a, b in COMM_7D.values()); cte7 = sum(b for a, b in COMM_7D.values())

# ---------------------------------------------------------------- incident death:case ratio
def ratio(S1, S2, end, days):
    a = end - dt.timedelta(days=days)
    return (S2[end] - S2[a]) / (S1[end] - S1[a])

RATIO = {d: ratio(C, D, anchor_date, d) for d in (7, 14, 21, 28)}

res = dict(
    forecast_date=str(FORECAST_DATE), cutoff=CUTOFF,
    anchor_date=str(anchor_date), anchor_cases=A_C, anchor_deaths=A_D,
    series_first=str(min(C)), series_last=str(max(C)),
    non_monotone_cases=mono(C), non_monotone_deaths=mono(D),
    cum_cfr=A_D / A_C,
    dow_cases=DOW_C, dow_cases_raw=DOW_C_raw, dow_deaths=DOW_D,
    weekly_cases=WK_C, weekly_deaths=WK_D,
    trailing=TRAIL, prev7=PREV7,
    fits={m: {k: (None if v is None else {kk: v[kk] for kk in
                  ("n", "a", "b", "phi", "cov", "level", "growth_week")})
              for k, v in fits[m].items()} for m in fits},
    R_by_window={m: {k: (None if v is None else R_of_r(v["b"])) for k, v in fits[m].items()} for m in fits},
    prov_7d=prov7, prov_prev7=PROV_PREV7,
    community_deaths_7d=comm7, cte_deaths_7d=cte7,
    community_share_7d=comm7 / (comm7 + cte7),
    community_share_prev7=COMM_PREV7[0] / sum(COMM_PREV7),
    lab_7d=LAB_7D, lab_prev=LAB_PREV, followup=FOLLOWUP,
    incident_ratio=RATIO,
    generation_interval=dict(mean=TG, sd=SD, kappa=KAPPA),
)
OUT.write_text(json.dumps(res, indent=1, default=str))

# ---------------------------------------------------------------- console
print("anchor", anchor_date, A_C, "cases /", A_D, "deaths ; cum CFR %.4f" % (A_D / A_C))
print("non-monotone steps:", res["non_monotone_cases"], res["non_monotone_deaths"])
print("\nweekly new (Sat-ending)  cases:", WK_C[-8:])
print("weekly new (Sat-ending) deaths:", WK_D[-8:])
print("\ntrailing/day:", json.dumps(TRAIL), " prev 7d:", json.dumps(PREV7))
print("dow cases (shrunk):", {k: round(v, 4) for k, v in sorted(DOW_C.items())})
print("dow deaths(shrunk):", {k: round(v, 4) for k, v in sorted(DOW_D.items())})
print("\n%-12s %4s %10s %10s %8s | %10s %10s" % ("window", "n", "lvl_C", "g/wk_C", "Rt_C", "lvl_D", "g/wk_D"))
for s in WINDOW_STARTS:
    fc, fd = fits["cases"][s], fits["deaths"][s]
    print("%-12s %4d %10.2f %+9.2f%% %8.3f | %10.2f %+9.2f%%" % (
        s, fc["n"], fc["level"], 100 * fc["growth_week"], R_of_r(fc["b"]), fd["level"], 100 * fd["growth_week"]))
print("\nprovincial 7d to anchor:", prov7, "\nprovincial prev 7d:", PROV_PREV7)
print("community deaths 7d %d / %d = %.3f (prev %.3f)" % (comm7, comm7 + cte7, comm7 / (comm7 + cte7),
                                                          COMM_PREV7[0] / sum(COMM_PREV7)))
print("incident death:case ratio", {k: round(v, 4) for k, v in RATIO.items()})
print("lab: last-week samples/day %.0f, positivity %.3f ; 19 Sep 292/58=%.3f" % (
    sum(a for a, b in LAB_7D.values()) / len(LAB_7D),
    sum(b for a, b in LAB_7D.values()) / sum(a for a, b in LAB_7D.values()), 58 / 292))
print("wrote", OUT)
