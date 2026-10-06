"""Self-check of forecasts/numbers/2026-10-06_full.csv plus two calibration checks:
(a) pseudo-prospective one-step error of the model's own level+rate recipe,
(b) scenario coverage: where named deterministic scenarios land in the published bands.
"""
import csv, math, os, datetime as dt

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
CSV  = os.path.join(ROOT, "forecasts/numbers/2026-10-06_full.csv")
COLS = ["lo90","lo80","lo70","lo60","lo50","lo40","lo30","lo20","lo10","median",
        "hi10","hi20","hi30","hi40","hi50","hi60","hi70","hi80","hi90"]
HDR  = ("forecast_date,anchor_date,days_from_anchor,country,metric,type,horizon,horizon_date,"
        + ",".join(COLS))

raw = open(CSV).read().strip().split("\n")
assert raw[0] == HDR, "header mismatch"
rows = list(csv.DictReader(raw))
assert len(rows) == 16, len(rows)
print("header OK, 16 rows OK")

ANCHOR_DATE = dt.date(2026, 10, 2)
ANCHOR = {"cases": 8442, "deaths": 4080}
EXP_DAYS = {"+1": 9, "+2": 16, "+3": 23, "+4": 30}
EXP_DATE = {"+1": "2026-10-11", "+2": "2026-10-18", "+3": "2026-10-25", "+4": "2026-11-01"}

tab = {}
for r in rows:
    assert r["country"] == "DRC" and r["forecast_date"] == "2026-10-06"
    assert r["anchor_date"] == "2026-10-02"
    assert int(r["days_from_anchor"]) == EXP_DAYS[r["horizon"]]
    assert r["horizon_date"] == EXP_DATE[r["horizon"]]
    v = [int(r[c]) for c in COLS]
    assert all(x >= 0 for x in v), ("negative", r)
    assert all(a <= b for a, b in zip(v, v[1:])), ("not ascending", r)
    tab[(r["metric"], r["type"], r["horizon"])] = v
print("ordering, non-negativity, dates, days_from_anchor OK")

for m in ("cases", "deaths"):
    for i, c in enumerate(COLS):
        a = ANCHOR[m] + tab[(m, "new", "+1")][i]
        assert a == tab[(m, "cumulative", "+1")][i], (m, c, a, tab[(m,"cumulative","+1")][i])
    for h in ("+1", "+2", "+3", "+4"):
        assert all(x >= ANCHOR[m] for x in tab[(m, "cumulative", h)])
    for h1, h2 in (("+1","+2"), ("+2","+3"), ("+3","+4")):
        assert all(a <= b for a, b in zip(tab[(m,"cumulative",h1)], tab[(m,"cumulative",h2)]))
print("+1 cumulative identity, cumulative >= anchor, monotone across horizons OK")

# median must be internally plausible: new sums bracket the cumulative median
for m in ("cases", "deaths"):
    s = ANCHOR[m] + sum(tab[(m, "new", h)][9] for h in ("+1","+2","+3","+4"))
    print(f"  {m}: anchor + sum of new medians = {s};  published +4 cumulative median ="
          f" {tab[(m,'cumulative','+4')][9]}  (quantiles do not add: difference"
          f" {tab[(m,'cumulative','+4')][9]-s:+d})")

# ------------------------------------------------- (a) pseudo-prospective check
cum = {}
for r in csv.DictReader(open(os.path.join(ROOT, "data/processed/DRC_numerical_data_daily.csv"))):
    d = dt.date.fromisoformat(r["date"])
    if r["national_cumulative_confirmed_cases"]:
        cum[d] = int(r["national_cumulative_confirmed_cases"])
ds = sorted(cum); dcs = {}
for a, b in zip(ds, ds[1:]):
    g = (b - a).days
    for k in range(g):
        dcs[a + dt.timedelta(days=k + 1)] = (cum[b] - cum[a]) / g
def blk(end):
    return sum(dcs.get(end - dt.timedelta(days=i), 0.0) for i in range(7))

def loglin(y):
    n = len(y); xb = (n - 1) / 2
    ly = [math.log(v) for v in y]; yb = sum(ly) / n
    s = sum((i - xb) * (ly[i] - yb) for i in range(n)) / sum((i - xb) ** 2 for i in range(n))
    return s, math.exp(yb + (n - 1 - xb) * s)

SHRINK_W, RATE = 0.40, -0.05609
print("\n(a) pseudo-prospective one-step-ahead check of the LEVEL0 + central-rate recipe")
errs = []
for k in range(7, 0, -1):                       # origins: 7 Fridays back to 1 back
    org = ANCHOR_DATE - dt.timedelta(days=7 * k)
    hist = [blk(org - dt.timedelta(days=7 * j)) for j in range(7, -1, -1)]
    if min(hist) <= 0:
        continue
    _, f6 = loglin(hist[-6:]); _, f8 = loglin(hist[-8:])
    lvl = math.exp((1 - SHRINK_W) * math.log(hist[-1]) + SHRINK_W * math.log(0.5 * (f6 + f8)))
    pred = lvl * math.exp(RATE)                 # one 7-day block ahead
    obs = blk(org + dt.timedelta(days=7))
    e = math.log(obs / pred); errs.append(e)
    print(f"  origin {org}: level0 {lvl:6.1f}  pred {pred:6.1f}  obs {obs:6.0f}  log-err {e:+.4f}")
mu = sum(errs) / len(errs)
sd = math.sqrt(sum((e - mu) ** 2 for e in errs) / (len(errs) - 1))
print(f"  n={len(errs)}  mean log-err {mu:+.4f}  sd {sd:.4f}   "
      f"(published +1 effective log-sd 0.212 over a 9-day block)")

# --------------------------------------------------- (b) scenario coverage
def place(vals, x):
    lo = sum(1 for v in vals if v < x)
    return COLS[min(lo, len(COLS) - 1)] if lo < len(COLS) else ">hi90"

LEVEL0 = 443.8
DEL = [9 / 7, 1.0, 1.0, 1.0]
def path(r, phi=1.0, lvl=LEVEL0):
    lam = lvl / ((1 - math.exp(-r)) / r) if abs(r) > 1e-9 else lvl
    rr, out = r, []
    for D in DEL:
        f = (math.exp(rr * D) - 1) / rr if abs(rr) > 1e-9 else D
        out.append(lam * f); lam *= math.exp(rr * D); rr *= phi ** D
    return out

print("\n(b) where named deterministic scenarios fall in the published new-case bands")
SCEN = {
    "persistence at the raw anchor week (453/wk, r=0)":      path(0.0, 1.0, 453.0),
    "28d-vs-28d rate  r=-0.0466, undamped":                  path(-0.0466),
    "21d-vs-21d rate  r=-0.0731, undamped":                  path(-0.0731),
    "last-4-block regression r=-0.1087, undamped":           path(-0.1087),
    "14d-vs-14d rate  r=-0.1384, undamped":                  path(-0.1384),
    "resurgence r=+0.050, undamped":                         path(+0.050),
    "strong resurgence r=+0.120, undamped":                  path(+0.120),
}
for name, p in SCEN.items():
    cells = [place(tab[("cases", "new", f"+{i+1}")], p[i]) for i in range(4)]
    cumv = 8442; cumcells = []
    for i in range(4):
        cumv += p[i]; cumcells.append(place(tab[("cases", "cumulative", f"+{i+1}")], cumv))
    print(f"  {name:52s} new {[round(x) for x in p]} -> {cells};  cum +4 {round(cumv)} -> {cumcells[-1]}")
print("\nALL CHECKS PASSED")
