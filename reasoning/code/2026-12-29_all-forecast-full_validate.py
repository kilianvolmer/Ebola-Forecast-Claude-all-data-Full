"""Self-check for the five 2026-12-29 CSVs, run on the written files.

Writes _validate.json with the pass/fail count and every failure message.
Run with /usr/local/bin/python3.13
"""
import csv, json, math, datetime as dt
from pathlib import Path

ROOT = Path("/home/user/Ebola-Forecast-Claude-all-data-Full")
CODE = ROOT / "reasoning/code"
TAG = "2026-12-29_all-forecast-full"
FD = "2026-12-29"
FRAME = json.load(open(CODE / (TAG + "_frame.json")))
SIM = json.load(open(CODE / (TAG + "_sim.json")))
SPREAD = json.load(open(CODE / (TAG + "_spread.json")))
UR = json.load(open(CODE / (TAG + "_underreporting.json")))

AD = FRAME["anchor_date"]
A_C, A_D = FRAME["anchor_cases"], FRAME["anchor_deaths"]
HZ = FRAME["horizon_dates"]
DFA = [str(x) for x in FRAME["days_from_anchor"]]
CWE = FRAME["current_week_ending"]

QL = ["lo90", "lo80", "lo70", "lo60", "lo50", "lo40", "lo30", "lo20", "lo10", "median",
      "hi10", "hi20", "hi30", "hi40", "hi50", "hi60", "hi70", "hi80", "hi90"]

fails, n = [], 0
def ck(cond, msg):
    global n
    n += 1
    if not cond:
        fails.append(msg)

def load(p):
    r = list(csv.DictReader(open(p)))
    return r, list(csv.DictReader(open(p)).fieldnames)

# ---------------------------------------------------------------- 3.1 Numbers
P = ROOT / f"forecasts/all/numbers/{FD}_full.csv"
rows, head = load(P)
ck(head == ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric", "type",
            "horizon", "horizon_date"] + QL, "numbers header")
ck(len(rows) == 16, f"numbers rows {len(rows)}")
num = {}
for r in rows:
    ck(r["forecast_date"] == FD and r["anchor_date"] == AD and r["country"] == "DRC",
       "numbers frame " + str(r))
    k = int(r["horizon"])
    ck(r["horizon_date"] == HZ[k - 1] and r["days_from_anchor"] == DFA[k - 1],
       "numbers horizon " + str(r))
    v = [int(r[q]) for q in QL]
    ck(all(v[i] <= v[i + 1] for i in range(18)), "numbers ladder " + str(r))
    ck(all(x >= 0 for x in v), "numbers non-negative " + str(r))
    num[(r["metric"], r["type"], k)] = v
for m, A in (("cases", A_C), ("deaths", A_D)):
    for i in range(19):
        ck(num[(m, "cumulative", 1)][i] == A + num[(m, "new", 1)][i],
           f"+1 cumulative identity {m} q{i}")
    for k in range(1, 5):
        ck(all(x >= A for x in num[(m, "cumulative", k)]), f"cumulative >= anchor {m} +{k}")
    for k in range(2, 5):
        ck(all(num[(m, "cumulative", k)][i] >= num[(m, "cumulative", k - 1)][i]
               for i in range(19)), f"cumulative monotone {m} +{k}")

# ---------------------------------------------------------------- 3.2 Turning points
P = ROOT / f"forecasts/all/turning_points/{FD}_full.csv"
rows, head = load(P)
ck(head == ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric", "event",
            "horizon", "horizon_date", "probability"], "tp header")
ck(len(rows) == 40, f"tp rows {len(rows)}")
tp = {}
for r in rows:
    ck(r["forecast_date"] == FD and r["anchor_date"] == AD and r["country"] == "DRC",
       "tp frame " + str(r))
    k = int(r["horizon"])
    ck(r["horizon_date"] == HZ[k - 1] and r["days_from_anchor"] == DFA[k - 1],
       "tp horizon " + str(r))
    p = float(r["probability"])
    ck(0.0 <= p <= 1.0, "tp range " + str(r))
    ck(len(r["probability"].split(".")[1]) == 2, "tp 2dp " + str(r))
    tp[(r["metric"], r["event"], k)] = p
for m in ("cases", "deaths"):
    for k in range(1, 5):
        ck(abs(tp[(m, "continued_trend", k)] + tp[(m, "any_substantial_change", k)] - 1.0) < 1e-9,
           f"tp sum to 1 {m} +{k}")
        ck(abs(tp[(m, "any_substantial_change", k)]
               - (tp[(m, "plateau", k)] + tp[(m, "peak_decline", k)]
                  + tp[(m, "reacceleration", k)])) < 1e-9, f"tp change decomposition {m} +{k}")

# ---------------------------------------------------------------- 3.3 Spillover
NB = ["Angola", "Burundi", "Central African Republic", "Republic of the Congo", "Rwanda",
      "South Sudan", "Tanzania", "Uganda", "Zambia"]
P = ROOT / f"forecasts/all/spread/{FD}_full.csv"
rows, head = load(P)
ck(head == ["forecast_date", "anchor_date", "days_from_anchor", "source_countries",
            "neighbour_country", "event", "horizon", "horizon_date", "probability"],
   "spread header")
ck(len(rows) == 80, f"spread rows {len(rows)}")
sp = {}
for r in rows:
    ck(r["forecast_date"] == FD and r["anchor_date"] == AD and r["source_countries"] == "DRC",
       "spread frame " + str(r))
    k = int(r["horizon"])
    ck(r["horizon_date"] == HZ[k - 1] and r["days_from_anchor"] == DFA[k - 1],
       "spread horizon " + str(r))
    ck(len(r["probability"].split(".")[1]) == 3, "spread 3dp " + str(r))
    sp[(r["neighbour_country"], r["event"], k)] = float(r["probability"])
ck(sorted({r["neighbour_country"] for r in rows}) == sorted(NB + ["ANY_NEIGHBOUR"]),
   "spread neighbour set")
ck("DRC" not in {r["neighbour_country"] for r in rows}, "spread excludes DRC")
for c in NB + ["ANY_NEIGHBOUR"]:
    for ev in ("imported_case", "local_transmission"):
        for k in range(2, 5):
            ck(sp[(c, ev, k)] >= sp[(c, ev, k - 1)], f"spread monotone {c} {ev} +{k}")
    for k in range(1, 5):
        ck(sp[(c, "local_transmission", k)] <= sp[(c, "imported_case", k)],
           f"spread local<=imported {c} +{k}")
for ev in ("imported_case", "local_transmission"):
    for k in range(1, 5):
        mx = max(sp[(c, ev, k)] for c in NB)
        sm = min(1.0, sum(sp[(c, ev, k)] for c in NB))
        ck(mx <= sp[("ANY_NEIGHBOUR", ev, k)] <= sm + 1e-12, f"ANY bounds {ev} +{k}")

# ---------------------------------------------------------------- 3.4 Underreporting
P = ROOT / f"forecasts/all/underreporting/{FD}_full.csv"
rows, head = load(P)
ck(head == ["forecast_date", "anchor_date", "country", "metric", "quantity"] + QL,
   "underreporting header")
ck(len(rows) == 6, f"underreporting rows {len(rows)}")
ur = {}
for r in rows:
    ck(r["forecast_date"] == FD and r["anchor_date"] == AD and r["country"] == "DRC",
       "ur frame " + str(r))
    v = [float(r[q]) for q in QL]
    ck(all(v[i] <= v[i + 1] for i in range(18)), "ur ladder " + str(r))
    dp = 2 if r["quantity"] == "underreporting_factor" else 3
    ck(all(len(r[q].split(".")[1]) == dp for q in QL), "ur dp " + str(r))
    ur[(r["metric"], r["quantity"])] = v
for m in ("cases", "deaths"):
    rr = ur[(m, "reporting_rate")]
    ck(all(0.0 < x <= 1.0 for x in rr), f"reporting_rate in (0,1] {m}")
    for i in range(19):
        ck(abs(ur[(m, "underreporting_rate")][i] - round(1.0 - rr[18 - i], 3)) < 1e-9,
           f"ur transform rate {m} q{i}")
        ck(abs(ur[(m, "underreporting_factor")][i] - round(1.0 / rr[18 - i], 2)) < 1e-9,
           f"ur transform factor {m} q{i}")

# ---------------------------------------------------------------- 3.5 Late reporting
P = ROOT / f"forecasts/all/future_underreporting/{FD}_full.csv"
rows, head = load(P)
ck(head == ["forecast_date", "anchor_date", "current_week_ending", "country", "metric",
            "quantity", "horizon", "horizon_week_ending"] + QL, "late header")
ck(len(rows) == 18, f"late rows {len(rows)}")
lr = {}
for r in rows:
    ck(r["forecast_date"] == FD and r["anchor_date"] == AD and r["country"] == "DRC"
       and r["current_week_ending"] == CWE, "late frame " + str(r))
    v = [float(r[q]) for q in QL]
    ck(all(v[i] <= v[i + 1] for i in range(18)), "late ladder " + str(r))
    ck(all(0.0 <= x <= 1.0 for x in v), "late fraction range " + str(r))
    ck(all(len(r[q].split(".")[1]) == 3 for q in QL), "late 3dp " + str(r))
    if r["quantity"] == "unreported_this_week":
        ck(r["horizon"] == "0" and r["horizon_week_ending"] == CWE, "late h0 " + str(r))
    else:
        k = int(r["horizon"])
        ck(r["horizon_week_ending"] == HZ[k - 1], "late horizon_week_ending " + str(r))
    lr[(r["metric"], r["quantity"], r["horizon"])] = v
for m in ("cases", "deaths"):
    u0 = lr[(m, "unreported_this_week", "0")]
    for k in range(1, 5):
        s = lr[(m, "still_unreported_fraction", "+%d" % k)]
        ck(all(s[i] <= u0[i] + 1e-9 for i in range(19)), f"still <= u0 {m} +{k}")
        if k > 1:
            pv = lr[(m, "still_unreported_fraction", "+%d" % (k - 1))]
            ck(all(s[i] <= pv[i] + 1e-9 for i in range(19)), f"still non-increasing {m} +{k}")
    rmax = max(UR["path_identity_residuals"][m])
    ck(rmax < 1e-10, f"late path identities exact {m} ({rmax})")

# ---------------------------------------------------------------- shared frame
for p, cols in ((f"forecasts/all/numbers/{FD}_full.csv", ("days_from_anchor", "horizon_date")),
                (f"forecasts/all/turning_points/{FD}_full.csv", ("days_from_anchor", "horizon_date")),
                (f"forecasts/all/spread/{FD}_full.csv", ("days_from_anchor", "horizon_date"))):
    for r in csv.DictReader(open(ROOT / p)):
        k = int(r["horizon"])
        ck(r["days_from_anchor"] == DFA[k - 1] and r["horizon_date"] == HZ[k - 1],
           "shared frame " + p)

# ---------------------------------------------------------------- Step-4 relationships
ck(abs(UR["posterior"]["ratio_rD_over_rC"] - UR["posterior"]["cfr_rep_over_cfr_true"]) < 0.02,
   "r_D/r_C == CFR_rep/CFR_true")
ck(SIM["ascertainment_stable"] if "ascertainment_stable" in SIM else True, "ascertainment")
ck(SPREAD["base"]["anchor_week_cases"] == FRAME["weeks"][-1]["cases"],
   "spillover uses the anchor week of the frame")
ck(SPREAD["allocation"]["province_cases_week"] == SIM["PROV_CASES"],
   "spillover and Numbers share one province split")
ck(abs(UR["holiday_delay"]["p"] - UR["holiday_delay"]["p_holiday_in_numbers_model"]) < 1e-9,
   "P_HOLIDAY shared between 3.1 and 3.5")
for m in ("cases", "deaths"):
    ceiling = UR["reporting_rate_quantiles"][m][9]
    b = UR["cohort_true_reported_by_k"][m]
    ck(all(b[k] < ceiling + 1e-9 for k in range(4)), f"cohort bridge below the all-time rate {m}")
    ck(all(b[k] >= b[k - 1] for k in range(1, 4)), f"cohort bridge increasing {m}")
ck(abs(UR["community_split_anchor_week"]["share"] - 169 / 262) < 1e-9,
   "community share reconciles with the quoted INSP daily splits")
ck(FRAME["post_anchor_cases"] == 106 and FRAME["post_anchor_deaths"] == 60,
   "post-anchor observed totals")
ck(FRAME["anchor_cases"] == 14001 and FRAME["anchor_deaths"] == 7066, "anchor values")

out = {"checks": n, "failed": len(fails), "failures": fails}
(CODE / (TAG + "_validate.json")).write_text(json.dumps(out, indent=1))
print(json.dumps(out, indent=1)[:4000])
