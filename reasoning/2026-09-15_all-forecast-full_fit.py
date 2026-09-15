#!/usr/bin/env python3
"""
2026 Bundibugyo virus disease — combined five-deliverable forecast, forecast_date 2026-09-15.

STEP 1 of 3: series integrity, weekly aggregation, day-of-week factors,
negative-binomial log-linear trend fits over nested windows, growth -> Rt,
provincial decomposition, community-death share, laboratory positivity.

Outbreak data: IN-REPO ONLY
  data/processed/DRC_numerical_data_daily.csv          (INSP SitRep daily national cumulatives)
  data/processed/DRC_numerical_data_daily_metadata.json (provenance)
  data/spread-summaries/spread_summary.json             (INSP/WHO narrative, provincial splits)
  data/processed/uganda/*                               (Uganda MoH dashboard)

Method / parameter sources (web, method only — no outbreak figures):
  Wallinga & Lipsitch, Proc R Soc B 274:599 (2007)  R = (1 + r*Tg/kappa)^kappa
    https://royalsocietypublishing.org/doi/10.1098/rspb.2006.3754
  Nash et al., Lancet Infect Dis (7 Aug 2024): pooled EVD serial interval 15.4 d (13.2-17.5),
    incubation 8.5 d, onset-to-death 9.3 d
    https://www.thelancet.com/article/S1473-3099(24)00374-8/abstract
  WHO Ebola Response Team, NEJM 371:1481 (2014): serial interval mean 15.3 d, sd 9.3 d
    https://www.nejm.org/doi/full/10.1056/NEJMoa1411100

Writes reasoning/2026-09-15_all-forecast-full_fit.json
"""
import csv, json, math, re, os, datetime as dt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "reasoning", "2026-09-15_all-forecast-full_fit.json")

FORECAST_DATE = dt.date(2026, 9, 15)
ANCHOR = dt.date(2026, 9, 12)          # latest reliable DRC reporting day (INSP SitRep n.121)
BATCH_ARTEFACT = dt.date(2026, 7, 22)  # WHO-quantified data-reconciliation batch — excluded from fits

# ---------------------------------------------------------------- data load
def load_drc():
    path = os.path.join(ROOT, "data", "processed", "DRC_numerical_data_daily.csv")
    rows = []
    with open(path) as fh:
        for r in csv.DictReader(fh):
            if r["national_cumulative_confirmed_cases"]:
                rows.append((dt.date.fromisoformat(r["date"]),
                             int(r["national_cumulative_confirmed_cases"]),
                             int(r["national_cumulative_confirmed_deaths"])))
    rows.sort()
    return rows

series = load_drc()
assert series[-1][0] == ANCHOR, series[-1]
anchor_cases, anchor_deaths = series[-1][1], series[-1][2]

# integrity: strict monotonicity
non_mono = [(str(b[0]), a[1], b[1], a[2], b[2])
            for a, b in zip(series, series[1:]) if b[1] < a[1] or b[2] < a[2]]

cum = {d: (c, k) for d, c, k in series}

# ---------------------------------------------------------------- weekly (Sunday-ending)
def sundays(first, last):
    d = first
    while d.weekday() != 6:
        d += dt.timedelta(days=1)
    out = []
    while d <= last:
        out.append(d)
        d += dt.timedelta(days=7)
    return out

weeks = []
sun = sundays(dt.date(2026, 6, 1), ANCHOR)
prev = None
for s in sun:
    if s in cum:
        if prev is not None:
            weeks.append(dict(week_ending=str(s), obs_to=str(s),
                              cases=cum[s][0] - cum[prev][0],
                              deaths=cum[s][1] - cum[prev][1],
                              days=(s - prev).days))
        prev = s
# right-truncated current week (ends 2026-09-13, observed to the anchor 2026-09-12)
cur_week_end = dt.date(2026, 9, 13)
partial = dict(week_ending=str(cur_week_end), obs_to=str(ANCHOR),
               cases=cum[ANCHOR][0] - cum[dt.date(2026, 9, 6)][0],
               deaths=cum[ANCHOR][1] - cum[dt.date(2026, 9, 6)][1],
               days=(ANCHOR - dt.date(2026, 9, 6)).days)

# ---------------------------------------------------------------- day-of-week factors
# empirical-Bayes shrinkage (0.5) of mean daily increment by weekday toward 1,
# estimated on single-day intervals from 2026-08-01 (post-batch, mature reporting).
dow_num = [0.0] * 7
dow_den = [0] * 7
for a, b in zip(series, series[1:]):
    if (b[0] - a[0]).days != 1 or b[0] < dt.date(2026, 8, 1) or b[0] == BATCH_ARTEFACT:
        continue
    dow_num[b[0].weekday()] += b[1] - a[1]
    dow_den[b[0].weekday()] += 1
raw_mean = sum(dow_num) / sum(dow_den)
dow_raw = [(dow_num[i] / dow_den[i]) / raw_mean for i in range(7)]
SHRINK = 0.5
dow = [1.0 + SHRINK * (x - 1.0) for x in dow_raw]
# renormalise so the seven factors average exactly 1
m = sum(dow) / 7
dow = [x / m for x in dow]

# ---------------------------------------------------------------- NB log-linear trend fits
def nb_loglinear(points, t0):
    """points = [(date, y, exposure_days)]; fit log mu = a + b*(t - t0) + log(exposure)
    by IRLS Poisson then a method-of-moments NB dispersion, returning the
    quasi-/NB-corrected asymptotic covariance of (a, b)."""
    xs = [((p[0] - t0).days) for p in points]
    ys = [p[1] for p in points]
    ex = [p[2] for p in points]
    a, b = math.log(max(sum(ys) / sum(ex), 1e-6)), 0.0
    for _ in range(200):
        mu = [ex[i] * math.exp(a + b * xs[i]) for i in range(len(xs))]
        s0 = sum(mu); s1 = sum(mu[i] * xs[i] for i in range(len(xs)))
        s2 = sum(mu[i] * xs[i] * xs[i] for i in range(len(xs)))
        g0 = sum(ys[i] - mu[i] for i in range(len(xs)))
        g1 = sum((ys[i] - mu[i]) * xs[i] for i in range(len(xs)))
        det = s0 * s2 - s1 * s1
        if abs(det) < 1e-12:
            break
        da = (s2 * g0 - s1 * g1) / det
        db = (-s1 * g0 + s0 * g1) / det
        a += da; b += db
        if abs(da) < 1e-12 and abs(db) < 1e-12:
            break
    mu = [ex[i] * math.exp(a + b * xs[i]) for i in range(len(xs))]
    n, p = len(xs), 2
    # NB dispersion phi (mu + mu^2/phi) by moment matching on Pearson residuals
    def chi(phi):
        return sum((ys[i] - mu[i]) ** 2 / (mu[i] + mu[i] ** 2 / phi) for i in range(n)) - (n - p)
    lo, hi = 1.0, 5000.0
    if chi(hi) > 0:
        phi = hi
    elif chi(lo) < 0:
        phi = lo
    else:
        for _ in range(200):
            mid = math.sqrt(lo * hi)
            if chi(mid) > 0:
                lo = mid
            else:
                hi = mid
        phi = math.sqrt(lo * hi)
    w = [mu[i] / (1.0 + mu[i] / phi) for i in range(n)]
    s0 = sum(w); s1 = sum(w[i] * xs[i] for i in range(n)); s2 = sum(w[i] * xs[i] ** 2 for i in range(n))
    det = s0 * s2 - s1 * s1
    cov = ((s2 / det, -s1 / det), (-s1 / det, s0 / det))
    return dict(a=a, b=b, phi=phi, n=n,
                se_a=math.sqrt(cov[0][0]), se_b=math.sqrt(cov[1][1]), cov_ab=cov[0][1],
                level_per_day=math.exp(a), growth_per_week=math.exp(b * 7) - 1.0)

def increments(metric_idx, start):
    pts = []
    for a, b in zip(series, series[1:]):
        if b[0] <= start or b[0] > ANCHOR:
            continue
        if a[0] < BATCH_ARTEFACT <= b[0]:
            continue  # drop the interval containing the 2026-07-22 reconciliation batch
        pts.append((b[0], b[metric_idx] - a[metric_idx], (b[0] - a[0]).days))
    return pts

# generation interval (Nash 2024 / WHO ERT 2014): mean 15.3 d, sd 9.3 d -> gamma kappa
TG_MEAN, TG_SD = 15.3, 9.3
KAPPA = (TG_MEAN / TG_SD) ** 2

def growth_to_R(b_per_day):
    v = 1.0 + b_per_day * TG_MEAN / KAPPA
    return v ** KAPPA if v > 0 else float("nan")

WINDOW_STARTS = [dt.date(2026, 7, 13), dt.date(2026, 7, 27), dt.date(2026, 8, 3),
                 dt.date(2026, 8, 10), dt.date(2026, 8, 17), dt.date(2026, 8, 24),
                 dt.date(2026, 8, 31)]
fits = {}
for st in WINDOW_STARTS:
    for name, idx in (("cases", 1), ("deaths", 2)):
        f = nb_loglinear(increments(idx, st), ANCHOR)
        f["start"] = str(st); f["metric"] = name
        f["Rt"] = growth_to_R(f["b"])
        fits[f"{st}|{name}"] = f

# ---------------------------------------------------------------- trailing rates
def trailing(idx, ndays):
    """idx 0 = cases, 1 = deaths in the `cum` dict."""
    d0 = ANCHOR - dt.timedelta(days=ndays)
    return (cum[ANCHOR][idx] - cum[d0][idx]) / ndays
trail = {f"{n}d": dict(cases=trailing(0, n), deaths=trailing(1, n)) for n in (7, 10, 14, 21, 28)}

# ---------------------------------------------------------------- provincial decomposition
def provincial():
    path = os.path.join(ROOT, "data", "spread-summaries", "spread_summary.json")
    d = json.load(open(path))
    txt = [x for x in d if x["location"] == "DRC" and x["location_level"] == "country"][0]["spread_description"]
    months = {m: i + 1 for i, m in enumerate(
        ["January", "February", "March", "April", "May", "June", "July", "August",
         "September", "October", "November", "December"])}
    out = {}
    for part in re.split(r"(?=INSP's situation report N°\d+ for the reporting day of )", txt):
        m = re.match(r"INSP's situation report N°(\d+) for the reporting day of (\d+) (\w+) 2026", part)
        if not m:
            continue
        date = dt.date(2026, months[m.group(3)], int(m.group(2)))
        seg = part[:1900]
        prov = {}
        for pm in re.finditer(
                r"(Ituri|North Kivu|Haut-Uélé|Tshopo|Bas[- ]Uélé|South Kivu|Sud Ubangi)\s*\((\d+)\)", seg):
            key = pm.group(1).replace("Bas Uélé", "Bas-Uélé")
            prov.setdefault(key, int(pm.group(2)))
        cm = re.search(r"(\d+) community deaths confirmed by (?:post-mortem )?swab", seg)
        tm = re.search(r"(\d+) (?:confirmed )?(?:deaths inside|intra-CTE deaths|confirmed intra-CTE deaths)", seg)
        out[str(date)] = dict(sitrep=int(m.group(1)), prov=prov,
                              community=int(cm.group(1)) if cm else None,
                              cte=int(tm.group(1)) if tm else None)
    return out

prov_daily = provincial()

def prov_window(d0, d1):
    """provincial new cases summed over (d0, d1]  (d0 exclusive)."""
    tot = {}
    for k, v in prov_daily.items():
        d = dt.date.fromisoformat(k)
        if d0 < d <= d1:
            for p, n in v["prov"].items():
                tot[p] = tot.get(p, 0) + n
    return tot

# three consecutive ~week windows on the provincial series
W3 = prov_window(dt.date(2026, 8, 23), dt.date(2026, 8, 30))   # 7 d
W2 = prov_window(dt.date(2026, 8, 30), dt.date(2026, 9, 6))    # 7 d (09-06 is a WHO day, narrative gap)
W1 = prov_window(dt.date(2026, 9, 6), ANCHOR)                  # 6 d (09-07..09-12)

# provincial cumulatives read from the narrative give the exact weekly totals
PROV_CUM = {  # (cases, deaths) as stated by INSP
    "2026-08-30": {"Ituri": (5016, None), "North Kivu": (836, None)},
    "2026-09-05": {"Ituri": (5326, 2398), "North Kivu": (1000, 659), "Haut-Uélé": (249, 105)},
    "2026-09-06": {"Ituri": (5365, None), "North Kivu": (1039, None), "Haut-Uélé": (253, None)},
    "2026-09-12": {"Ituri": (5615, 2559), "North Kivu": (1269, 786), "Haut-Uélé": (279, 115)},
}
prov_weekly = {
    "wk_to_2026-09-06": {"Ituri": 5365 - 5016, "North Kivu": 1039 - 836, "Haut-Uélé": 253 - 222},
    "part_2026-09-07_to_09-12_6d": {"Ituri": 5615 - 5365, "North Kivu": 1269 - 1039, "Haut-Uélé": 279 - 253},
}
prov_rate_per_day = {
    "wk_to_2026-08-30": {"Ituri": 361 / 7, "North Kivu": 108 / 7, "Haut-Uélé": 41 / 7},
    "wk_to_2026-09-06": {k: v / 7 for k, v in prov_weekly["wk_to_2026-09-06"].items()},
    "wk_to_2026-09-13_6d": {k: v / 6 for k, v in prov_weekly["part_2026-09-07_to_09-12_6d"].items()},
}
# incident death:case ratio by province, week to 2026-09-12
prov_incident_ratio = {
    "Ituri": (2559 - 2398) / (5615 - 5326),
    "North Kivu": (786 - 659) / (1269 - 1000),
    "Haut-Uélé": (115 - 105) / (279 - 249),
}

# ---------------------------------------------------------------- community-death share
def comm_share(d0, d1):
    c = t = 0
    for k, v in prov_daily.items():
        d = dt.date.fromisoformat(k)
        if d0 < d <= d1 and v["community"] is not None and v["cte"] is not None:
            c += v["community"]; t += v["community"] + v["cte"]
    return c / t if t else None, c, t

cs_6d = comm_share(dt.date(2026, 9, 6), ANCHOR)
cs_14d = comm_share(dt.date(2026, 8, 29), ANCHOR)

# ---------------------------------------------------------------- incident CFR
def inc_ratio(ndays):
    d0 = ANCHOR - dt.timedelta(days=ndays)
    return (cum[ANCHOR][1] - cum[d0][1]) / (cum[ANCHOR][0] - cum[d0][0])
incident_ratio = {f"{n}d": inc_ratio(n) for n in (7, 14, 21, 28)}

# ---------------------------------------------------------------- Uganda
ug_meta = json.load(open(os.path.join(ROOT, "data", "processed", "uganda",
                                      "numerical_data_uganda_metadata.json")))
ug_vals = list(csv.DictReader(open(os.path.join(ROOT, "data", "processed", "uganda",
                                                "numerical_data_uganda_numerical_values.csv"))))[-1]

# ---------------------------------------------------------------- Bayesian model averaging
# weights chosen in the .md (§4.2) and recorded here so the model script cannot drift from them
BMA = {"2026-07-13": 0.19, "2026-07-27": 0.12, "2026-08-03": 0.11, "2026-08-10": 0.10,
       "2026-08-17": 0.24, "2026-08-24": 0.15, "2026-08-31": 0.09}
assert abs(sum(BMA.values()) - 1.0) < 1e-9
b_hat = sum(w * fits[f"{k}|cases"]["b"] for k, w in BMA.items())
# Completeness/backlog slope correction.  The DRC series is a *publication-date* cumulative,
# so it is not right-truncated the way an onset-date series is; the residual bias is the
# small tendency of the newest published days to be supplemented later by reconciliation
# batches.  Kept deliberately small (half of the 2026-09-08 round) because the explicit
# batch-reconciliation term in the observation layer already carries most of that upside.
TRUNC_CORR_MEAN, TRUNC_CORR_SD = 0.0004, 0.0010
b_used = b_hat + TRUNC_CORR_MEAN

out = dict(
    forecast_date=str(FORECAST_DATE), anchor_date=str(ANCHOR),
    anchor=dict(DRC=dict(cases=anchor_cases, deaths=anchor_deaths),
                Uganda=dict(cases=20, deaths=2)),
    non_monotone=non_mono, weeks=weeks, partial_week=partial,
    dow_raw=dow_raw, dow_shrunk=dow, dow_n=dow_den,
    fits={k: v for k, v in fits.items()},
    trailing=trail, incident_ratio=incident_ratio,
    provincial_rate_per_day=prov_rate_per_day, provincial_weekly=prov_weekly,
    provincial_incident_ratio=prov_incident_ratio,
    community_death_share=dict(six_days=cs_6d[0], six_days_n=[cs_6d[1], cs_6d[2]],
                               fourteen_days=cs_14d[0], fourteen_days_n=[cs_14d[1], cs_14d[2]]),
    tg=dict(mean=TG_MEAN, sd=TG_SD, kappa=KAPPA),
    bma=BMA, b_hat=b_hat, b_used=b_used,
    g_week=math.exp(b_used * 7) - 1.0, Rt_hat=growth_to_R(b_used),
    trunc_corr=dict(mean=TRUNC_CORR_MEAN, sd=TRUNC_CORR_SD),
    uganda=dict(dashboard_as_of=ug_meta["dashboard_as_of_date"],
                cumulative_confirmed_cases=int(ug_vals["cumulative_confirmed_cases"]),
                cumulative_deaths=int(ug_vals["cumulative_deaths"]),
                total_persons_tested=int(ug_vals["total_persons_tested"]),
                last_confirmed_case="2026-06-21", status="ended (MoH 2026-07-28)"),
)

with open(OUT, "w") as fh:
    json.dump(out, fh, indent=1, default=str)

# ---------------------------------------------------------------- console report
print("non-monotone steps:", non_mono)
print("anchor", ANCHOR, anchor_cases, anchor_deaths, "cumulative CFR", round(anchor_deaths / anchor_cases, 4))
print("\nweekly (Sunday-ending)")
for w in weeks[-10:]:
    print("  ", w["week_ending"], w["cases"], w["deaths"], w["days"], "d",
          "ratio", round(w["deaths"] / w["cases"], 3))
print("  partial", partial)
fw = partial["cases"] / sum(dow[(dt.date(2026, 9, 7) + dt.timedelta(days=i)).weekday()] for i in range(6)) * 7
fwd = partial["deaths"] / sum(dow[(dt.date(2026, 9, 7) + dt.timedelta(days=i)).weekday()] for i in range(6)) * 7
print("  full-week equivalent (dow-corrected): cases %.0f  deaths %.0f" % (fw, fwd))
print("\ndow shrunk:", [round(x, 3) for x in dow], "n per dow", dow_den)
print("\nfits")
for st in WINDOW_STARTS:
    fc, fd = fits[f"{st}|cases"], fits[f"{st}|deaths"]
    print("  from %s n=%2d | cases lvl %6.1f/d  %+7.2f%%/wk Rt %.3f | deaths lvl %6.1f/d %+7.2f%%/wk Rt %.3f"
          % (st, fc["n"], fc["level_per_day"], 100 * fc["growth_per_week"], fc["Rt"],
             fd["level_per_day"], 100 * fd["growth_per_week"], fd["Rt"]))
print("\ntrailing per-day:", {k: (round(v["cases"], 1), round(v["deaths"], 1)) for k, v in trail.items()})
print("incident death:case ratio:", {k: round(v, 3) for k, v in incident_ratio.items()})
print("\nprovincial per-day:", json.dumps({k: {p: round(x, 1) for p, x in v.items()}
                                           for k, v in prov_rate_per_day.items()}, indent=1))
print("provincial incident death:case (wk to 09-12):",
      {k: round(v, 3) for k, v in prov_incident_ratio.items()})
print("community death share 6d %.3f (%d/%d), 14d %.3f (%d/%d)"
      % (cs_6d[0], cs_6d[1], cs_6d[2], cs_14d[0], cs_14d[1], cs_14d[2]))
print("\nBMA b_hat %.6f/day -> %+0.2f%%/wk ; with trunc corr %.6f -> %+0.2f%%/wk, Rt %.3f"
      % (b_hat, 100 * (math.exp(b_hat * 7) - 1), b_used, 100 * out["g_week"], out["Rt_hat"]))
print("wrote", OUT)
