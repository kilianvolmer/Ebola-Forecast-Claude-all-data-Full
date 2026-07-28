"""Diagnostic fit for the 2026-07-28 BDBV numbers forecast.

Reads data/processed/DRC_numerical_data_daily.csv (INSP sitrep series mirrored from
INRB-UMIE/BDBV2026-Data) and estimates the backlog-adjusted daily new-confirmation
rate and its log-linear growth rate.  Prints diagnostics only; no files written.
"""
import numpy as np
import pandas as pd

REPO = "/home/user/Ebola-Forecast-Claude-all-data-Full"
df = pd.read_csv(f"{REPO}/data/processed/DRC_numerical_data_daily.csv", parse_dates=["date"])
df = df.sort_values("date").reset_index(drop=True)

c = df.set_index("date")["national_cumulative_confirmed_cases"].astype(float)
d = df.set_index("date")["national_cumulative_confirmed_deaths"].astype(float)

# --- 1. daily increments, with the 22 July 2026 database harmonisation split out ---
# INSP (sitrep for 22 July, reported 23 July) states that cumulative confirmed cases
# rose 2,536 -> 2,905 and deaths 1,033 -> 1,269 mainly because the harmonised Ituri and
# North Kivu provincial databases were integrated, and reported 97 new confirmed cases
# and 62 new confirmed deaths as the notifications of the previous 24 hours.
# Source: data/context-summaries/context_summary.json (surveillance_data_quality, DRC)
#         data/spread-summaries/spread_summary.json  (DRC country record)
HARMON_DATE = pd.Timestamp("2026-07-22")
HARMON_CASES_NOTIFIED, HARMON_DEATHS_NOTIFIED = 97, 62

def increments(series, notified_override=None):
    dates = series.index
    rows = []
    for i in range(1, len(dates)):
        t0, t1 = dates[i - 1], dates[i]
        gap = (t1 - t0).days
        tot = series.iloc[i] - series.iloc[i - 1]
        if notified_override and t1 == HARMON_DATE:
            tot = notified_override            # backlog-adjusted
        rows.append(dict(date=t1, gap=gap, total=tot, per_day=tot / gap))
    return pd.DataFrame(rows)

ic = increments(c, HARMON_CASES_NOTIFIED)
idd = increments(d, HARMON_DEATHS_NOTIFIED)
print("--- last 24 days, backlog-adjusted daily new confirmed cases / deaths ---")
m = ic.merge(idd, on="date", suffixes=("_cases", "_deaths"))
print(m.tail(24).to_string(index=False))

# --- 2. weekly (Sunday week-ending) cumulative and weekly-new, backlog-adjusted ---
sundays = pd.date_range("2026-05-17", "2026-07-19", freq="W-SUN")
print("\n--- week-ending (Sunday) cumulative confirmed, interpolated where the day is missing ---")
cs = c.reindex(pd.date_range(c.index.min(), c.index.max())).interpolate("time")
ds = d.reindex(pd.date_range(d.index.min(), d.index.max())).interpolate("time")
wk = pd.DataFrame({"cum_cases": cs.reindex(sundays), "cum_deaths": ds.reindex(sundays)})
wk["new_cases"] = wk["cum_cases"].diff()
wk["new_deaths"] = wk["cum_deaths"].diff()
wk["cfr_cum"] = wk["cum_deaths"] / wk["cum_cases"]
wk["d_over_c_same_week"] = wk["new_deaths"] / wk["new_cases"]
print(wk.round(3).to_string())

print("\nweek-on-week growth ratio of weekly-new confirmed cases:")
print((wk["new_cases"] / wk["new_cases"].shift(1)).round(3).to_string())

# --- 3. log-linear (Poisson-style, IRLS-free weighted OLS on logs) fit of the
#        backlog-adjusted daily new-case rate over the last 4 weeks -------------
def loglin(inc, start, end, label):
    sub = inc[(inc["date"] >= start) & (inc["date"] <= end)].copy()
    # centre a multi-day gap on the midpoint of the days it covers
    sub["tmid"] = [(row.date - pd.Timedelta(days=(row.gap - 1) / 2) - end).days
                   for row in sub.itertuples()]
    sub = sub[sub["per_day"] > 0]
    x, y, w = sub["tmid"].values, np.log(sub["per_day"].values), sub["total"].values
    W = w / w.sum()
    xb, yb = (W * x).sum(), (W * y).sum()
    slope = (W * (x - xb) * (y - yb)).sum() / (W * (x - xb) ** 2).sum()
    inter = yb - slope * xb
    resid = y - (inter + slope * x)
    sd = np.sqrt((W * resid ** 2).sum() * len(x) / (len(x) - 2))
    se = sd / np.sqrt(((W * (x - xb) ** 2).sum()) * len(x))
    print(f"\n{label}  n={len(x)}  window {start.date()}..{end.date()}")
    print(f"  daily growth r = {slope:.4f}/day  (weekly {slope*7:+.3f}, "
          f"ratio {np.exp(slope*7):.3f}, doubling {np.log(2)/slope:.1f} d)")
    print(f"  rate at {end.date()}: lambda0 = {np.exp(inter):.1f}/day")
    print(f"  residual sd(log) = {sd:.3f}   approx se(slope) = {se:.4f}/day")
    return np.exp(inter), slope, sd

END = pd.Timestamp("2026-07-25")
for wdays in (14, 21, 28):
    loglin(ic, END - pd.Timedelta(days=wdays), END, f"CASES last {wdays}d")
for wdays in (21, 28):
    loglin(idd, END - pd.Timedelta(days=wdays), END, f"DEATHS last {wdays}d")

# --- 4. deaths-to-cases ratios used to pin the CFR multiplier -------------------
print("\n--- weekly new deaths / blend(0.5*new cases this week + 0.5*last week) ---")
blend = 0.5 * wk["new_cases"] + 0.5 * wk["new_cases"].shift(1)
print((wk["new_deaths"] / blend).round(3).to_string())
