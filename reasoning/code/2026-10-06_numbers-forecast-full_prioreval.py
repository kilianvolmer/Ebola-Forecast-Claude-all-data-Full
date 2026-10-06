"""Evaluate the previous runs' horizons that the new data now covers (fully or partly).
Observed series runs to 2026-10-02; the 2026-09-29 run's +1 horizon is 2026-10-04, so the
last two days are estimated with day-of-week factors fitted on the last 28 observed days."""
import csv, os, datetime as dt, collections

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
cum_c, cum_d = {}, {}
for r in csv.DictReader(open(os.path.join(ROOT, "data/processed/DRC_numerical_data_daily.csv"))):
    d = dt.date.fromisoformat(r["date"])
    if r["national_cumulative_confirmed_cases"]: cum_c[d] = int(r["national_cumulative_confirmed_cases"])
    if r["national_cumulative_confirmed_deaths"]: cum_d[d] = int(r["national_cumulative_confirmed_deaths"])
LAST = max(cum_c)

def daily(cum):
    ds = sorted(cum); out = {}
    for a, b in zip(ds, ds[1:]):
        g = (b - a).days
        for k in range(g): out[a + dt.timedelta(days=k + 1)] = (cum[b] - cum[a]) / g
    return out
dc, dd = daily(cum_c), daily(cum_d)

def dow_factors(s):
    w = collections.defaultdict(list)
    for i in range(28):
        d = LAST - dt.timedelta(days=i); w[d.weekday()].append(s[d])
    m = {k: sum(v) / len(v) for k, v in w.items()}
    g = sum(m.values()) / 7
    return {k: v / g for k, v in m.items()}
FC, FD = dow_factors(dc), dow_factors(dd)
base_c = sum(dc[LAST - dt.timedelta(days=i)] for i in range(7)) / 7
base_d = sum(dd[LAST - dt.timedelta(days=i)] for i in range(7)) / 7
print(f"last observed {LAST}: cum {cum_c[LAST]} / {cum_d[LAST]};"
      f" anchor-week daily mean cases {base_c:.2f}, deaths {base_d:.2f}")

def estimate(target):
    c, d = cum_c[LAST], cum_d[LAST]; note = []
    x = LAST
    while x < target:
        x += dt.timedelta(days=1)
        c += base_c * FC[x.weekday()]; d += base_d * FD[x.weekday()]
        note.append(f"{x} ({x.strftime('%a')}) +{base_c*FC[x.weekday()]:.1f}c/+{base_d*FD[x.weekday()]:.1f}d")
    return c, d, note

COLS = ["lo90","lo80","lo70","lo60","lo50","lo40","lo30","lo20","lo10","median",
        "hi10","hi20","hi30","hi40","hi50","hi60","hi70","hi80","hi90"]
def place(row, x):
    v = [int(row[c]) for c in COLS]
    k = sum(1 for y in v if y < x)
    return COLS[k] if k < len(COLS) else ">hi90", (COLS[k-1] if k else "<lo90")

for run, horizons in (("2026-09-29", ("+1",)), ("2026-09-22", ("+2",))):
    f = os.path.join(ROOT, f"forecasts/numbers/{run}_full.csv")
    if not os.path.exists(f): continue
    rows = list(csv.DictReader(open(f)))
    for r in rows:
        if r["horizon"] not in horizons or r.get("country", "DRC") != "DRC": continue
        if not all(c in r for c in COLS):
            print(f"{run}: header lacks the full decile set - skipped"); break
        td = dt.date.fromisoformat(r["horizon_date"])
        ec, ed, note = estimate(td)
        obs = ec if r["metric"] == "cases" else ed
        if r["type"] == "new":
            a_c, a_d = cum_c[dt.date.fromisoformat(r["anchor_date"])], cum_d[dt.date.fromisoformat(r["anchor_date"])]
            obs = obs - (a_c if r["metric"] == "cases" else a_d)
        med = int(r["median"])
        up, _ = place(r, obs)
        print(f"{run} {r['metric']:6s} {r['type']:10s} {r['horizon']} {r['horizon_date']}:"
              f" median {med:6d}  observed/est {obs:8.1f}  -> lands just above {up:6s}"
              f"  (median error {100*(med/obs-1):+.1f}%)")
        if note and r["metric"] == "cases" and r["type"] == "new":
            print("      day-of-week completion:", "; ".join(note))
