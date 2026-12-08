#!/usr/bin/env python3
"""
2026-11-17 numbers forecast (DRC, Bundibugyo virus disease 2026) -- STEP 1b: RATE CHECK.

NEW THIS ROUND.  The 2026-11-10 round asserted a central decline of -2.08%/week, built
out of a provincial decomposition in which Ituri was falling on all three of its rate
estimators (-0.106 / -0.099 / -0.111) and had printed three consecutive weekly declines.
One week later that story has reversed: Ituri printed 244 against 207 (+18%) and North
Kivu printed 163 against 217 (-25%), and the alignment-free provincial rates flipped
sign (Ituri -0.111 -> +0.069, North Kivu -0.080 -> -0.218).  The national block barely
moved (453 -> 456).

So the question this script answers, with the series rather than with judgement, is:

  (Q1) how much weekly trend, if any, should be extrapolated one block ahead?
  (Q2) does projecting five provincial components separately beat projecting the
       national block directly?

Both are settled by a walk-forward, one-block-ahead backtest on the anchor-aligned (SATURDAY-ending)
national weekly blocks of *reported confirmed cases*: every estimator is fitted only on
blocks strictly before the one it predicts, and scored by rms log error.

Input : reasoning/code/2026-12-08_numbers-forecast-full_frame.json
Output: reasoning/code/2026-12-08_numbers-forecast-full_ratecheck.json

Run: /usr/bin/python3 -I reasoning/code/2026-12-08_numbers-forecast-full_ratecheck.py
"""
import json, math, os

ROOT  = "/home/user/Ebola-Forecast-Claude-all-data-Full"
FRAME = os.path.join(ROOT, "reasoning/code/2026-12-08_numbers-forecast-full_frame.json")
OUT   = os.path.join(ROOT, "reasoning/code/2026-12-08_numbers-forecast-full_ratecheck.json")

F = json.load(open(FRAME))
WEEKLY = F["weekly_blocks"]
CASES = [b["cases"] for b in WEEKLY]
ENDS  = [b["end"] for b in WEEKLY]
PROVS = ["Ituri", "North Kivu", "Haut-Uele", "Tshopo", "Other"]

# Provincial weekly blocks, oldest -> newest, only the fully-formed ones.
PB = [b for b in F["prov_blocks"] if b.get("components")]
PB_ENDS = [b["end"] for b in PB]


# ---------------------------------------------------------------- estimators
def loglin_slope(v):
    """OLS slope of ln(value) on block index; v oldest -> newest."""
    n = len(v)
    if n < 2:
        return 0.0
    xb = (n - 1) / 2.0
    ys = [math.log(max(x, 0.5)) for x in v]
    yb = sum(ys) / n
    sxy = sum((i - xb) * (y - yb) for i, y in enumerate(ys))
    sxx = sum((i - xb) ** 2 for i in range(n))
    return sxy / sxx


def ewma_level(v, lam):
    """Exponentially weighted mean of ln(value), newest weight lam."""
    w, tot, acc = 1.0, 0.0, 0.0
    for x in reversed(v):
        acc += w * math.log(max(x, 0.5))
        tot += w
        w *= (1 - lam)
    return math.exp(acc / tot)


def est_persistence(v):
    return v[-1]


def est_meank(k):
    def f(v):
        return sum(v[-k:]) / len(v[-k:])
    return f


def est_loglin(k):
    """Level and slope from the last k blocks, extrapolated one block forward."""
    def f(v):
        w = v[-k:]
        if len(w) < 2:
            return w[-1]
        sl = loglin_slope(w)
        n = len(w)
        yb = sum(math.log(max(x, 0.5)) for x in w) / n
        lvl = math.exp(yb + sl * (n - 1 - (n - 1) / 2.0))     # fitted value at last block
        return lvl * math.exp(sl)
    return f


def est_damped(k, shrink, lam=0.5):
    """EWMA level at the last block, carried forward at a SHRUNK log-linear slope.
    This is the family the published model belongs to; `shrink` is the knob under test."""
    def f(v):
        w = v[-max(k, 2):]
        sl = loglin_slope(w) * shrink
        # detrend the EWMA forward at the same (shrunk) slope so a clean log-linear run
        # evaluates to its own last block
        n = len(w)
        wt, tot, acc = 1.0, 0.0, 0.0
        for j, x in enumerate(reversed(w)):
            acc += wt * (math.log(max(x, 0.5)) + sl * j)
            tot += wt
            wt *= (1 - lam)
        return math.exp(acc / tot) * math.exp(sl)
    return f


ESTIMATORS = {
    "persistence(last)":        est_persistence,
    "mean2":                    est_meank(2),
    "mean3":                    est_meank(3),
    "mean4":                    est_meank(4),
    "mean6":                    est_meank(6),
    "loglin3":                  est_loglin(3),
    "loglin4":                  est_loglin(4),
    "loglin6":                  est_loglin(6),
    "loglin8":                  est_loglin(8),
    "damped4_shrink0.00":       est_damped(4, 0.00),
    "damped4_shrink0.15":       est_damped(4, 0.15),
    "damped4_shrink0.30":       est_damped(4, 0.30),
    "damped4_shrink0.45":       est_damped(4, 0.45),
    "damped4_shrink0.60":       est_damped(4, 0.60),
    "damped4_shrink1.00":       est_damped(4, 1.00),
    "damped6_shrink0.00":       est_damped(6, 0.00),
    "damped6_shrink0.30":       est_damped(6, 0.30),
    "damped6_shrink0.45":       est_damped(6, 0.45),
    "damped6_shrink0.60":       est_damped(6, 0.60),
    "damped6_shrink1.00":       est_damped(6, 1.00),
}

MIN_HISTORY = 8        # need at least 8 blocks before the first scored prediction, so
                       # loglin8 and mean6 are on the same footing as persistence


def backtest(series, estimators, min_hist=MIN_HISTORY, label=""):
    rows = {k: [] for k in estimators}
    for t in range(min_hist, len(series)):
        hist = series[:t]
        obs = series[t]
        if obs is None or obs <= 0:
            continue
        for k, f in estimators.items():
            pred = f(hist)
            if pred and pred > 0:
                rows[k].append(math.log(obs / pred))
    out = {}
    for k, lr in rows.items():
        if not lr:
            continue
        n = len(lr)
        out[k] = {"n": n, "rms_log": math.sqrt(sum(x * x for x in lr) / n),
                  "mean_log": sum(lr) / n,
                  "mean_abs_log": sum(abs(x) for x in lr) / n}
    return out


NAT = backtest(CASES, ESTIMATORS)

# ---- Q1b: the same backtest restricted to the recent plateau (last 8 scored blocks) ----
NAT_RECENT = {}
rows = {k: [] for k in ESTIMATORS}
for t in range(max(MIN_HISTORY, len(CASES) - 8), len(CASES)):
    hist, obs = CASES[:t], CASES[t]
    for k, f in ESTIMATORS.items():
        p = f(hist)
        if p and p > 0:
            rows[k].append(math.log(obs / p))
for k, lr in rows.items():
    if lr:
        n = len(lr)
        NAT_RECENT[k] = {"n": n, "rms_log": math.sqrt(sum(x * x for x in lr) / n),
                         "mean_log": sum(lr) / n}

# -------------------------- Q1c: MULTI-block-ahead backtest (what +2..+4 actually need)
# Persistence wins at one block ahead, but it inherits the whole of one block's noise.
# At h = 2..4 a level estimator that averages two or three blocks may do better, and a
# shrunk trend may start to pay (or to hurt more).  Each estimator is given a level
# function and a per-block log rate, and predicts block t+h as level * exp(h * rate).
def level_persist(v):   return v[-1]
def level_mean2(v):     return sum(v[-2:]) / 2.0
def level_mean3(v):     return sum(v[-3:]) / 3.0
def level_mean4(v):     return sum(v[-4:]) / 4.0
def level_ewma(lam):
    return lambda v: ewma_level(v[-6:], lam)

MULTI = {
    "persist,  r=0":        (level_persist,     lambda v: 0.0),
    "mean2,    r=0":        (level_mean2,       lambda v: 0.0),
    "mean3,    r=0":        (level_mean3,       lambda v: 0.0),
    "mean4,    r=0":        (level_mean4,       lambda v: 0.0),
    "ewma.50,  r=0":        (level_ewma(0.50),  lambda v: 0.0),
    "ewma.35,  r=0":        (level_ewma(0.35),  lambda v: 0.0),
    "mean2, r=.15*sl4":     (level_mean2,       lambda v: 0.15 * loglin_slope(v[-4:])),
    "mean2, r=.30*sl4":     (level_mean2,       lambda v: 0.30 * loglin_slope(v[-4:])),
    "mean2, r=.45*sl4":     (level_mean2,       lambda v: 0.45 * loglin_slope(v[-4:])),
    "mean2, r=.30*sl6":     (level_mean2,       lambda v: 0.30 * loglin_slope(v[-6:])),
    "ewma.50, r=.15*sl4":   (level_ewma(0.50),  lambda v: 0.15 * loglin_slope(v[-4:])),
    "ewma.50, r=.30*sl4":   (level_ewma(0.50),  lambda v: 0.30 * loglin_slope(v[-4:])),
    "ewma.50, r=.45*sl4":   (level_ewma(0.50),  lambda v: 0.45 * loglin_slope(v[-4:])),
    "ewma.50, r=.30*sl6":   (level_ewma(0.50),  lambda v: 0.30 * loglin_slope(v[-6:])),
    "persist, r=.30*sl4":   (level_persist,     lambda v: 0.30 * loglin_slope(v[-4:])),
    "persist, r=1.0*sl4":   (level_persist,     lambda v: 1.00 * loglin_slope(v[-4:])),
}
MULTI_RES = {}
for h in (1, 2, 3, 4):
    rows = {k: [] for k in MULTI}
    for t in range(MIN_HISTORY, len(CASES) - h + 1):
        hist, obs = CASES[:t], CASES[t + h - 1]
        for k, (lf, rf) in MULTI.items():
            pred = lf(hist) * math.exp(h * rf(hist))
            if pred > 0:
                rows[k].append(math.log(obs / pred))
    MULTI_RES["h%d" % h] = {k: {"n": len(lr),
                                "rms_log": math.sqrt(sum(x * x for x in lr) / len(lr)),
                                "mean_log": sum(lr) / len(lr)}
                            for k, lr in rows.items() if lr}
# pooled rms over h=1..4, the single number used to pick the published level/rate pair
POOLED = {}
for k in MULTI:
    acc, n = 0.0, 0
    for h in ("h1", "h2", "h3", "h4"):
        v = MULTI_RES[h].get(k)
        if v:
            acc += v["rms_log"] ** 2 * v["n"]
            n += v["n"]
    if n:
        POOLED[k] = {"n": n, "rms_log": math.sqrt(acc / n)}

# ------------------------------------------------- Q2: provincial sum vs national
# Only six provincial blocks are parsed, so a walk-forward with MIN_HISTORY=8 is
# impossible.  Instead: for each of the last three provincial blocks, predict it two
# ways from the blocks before it and compare.  Three scored points is thin and is
# reported as such -- it is a tie-break, not a decision on its own.
PROV_VS_NAT = {"n_prov_blocks": len(PB), "rows": []}
for t in range(3, len(PB)):
    hist = PB[:t]
    obs = PB[t]["national_block"]
    # (a) sum of per-province damped projections, shrink 0.45 (last round's value)
    tot_a = 0.0
    for p in PROVS:
        v = [h["components"][p] for h in hist]
        tot_a += max(est_damped(4, 0.45)(v), 0.0)
    # (b) national damped projection, shrink 0.45, on the same blocks
    vn = [h["national_block"] for h in hist]
    tot_b = est_damped(4, 0.45)(vn)
    # (c) national persistence
    tot_c = vn[-1]
    PROV_VS_NAT["rows"].append({
        "end": PB[t]["end"], "observed": obs,
        "prov_sum_damped": tot_a, "nat_damped": tot_b, "nat_persistence": tot_c,
        "log_err_prov": math.log(obs / tot_a) if tot_a > 0 else None,
        "log_err_nat": math.log(obs / tot_b) if tot_b > 0 else None,
        "log_err_persist": math.log(obs / tot_c) if tot_c > 0 else None})
for key in ("prov", "nat", "persist"):
    lr = [r["log_err_" + key] for r in PROV_VS_NAT["rows"] if r["log_err_" + key] is not None]
    if lr:
        PROV_VS_NAT["rms_log_" + key] = math.sqrt(sum(x * x for x in lr) / len(lr))

# -------------------------------------- provincial weekly blocks: sign stability
# How often does a province's week-on-week log change keep its sign the next week?
SIGN = {}
for p in PROVS:
    v = [b["components"][p] for b in PB]
    d = [math.log(max(v[i + 1], 0.5) / max(v[i], 0.5)) for i in range(len(v) - 1)]
    same = sum(1 for i in range(len(d) - 1) if d[i] * d[i + 1] > 0)
    SIGN[p] = {"weekly_log_changes": [round(x, 4) for x in d],
               "n_pairs": len(d) - 1, "n_same_sign": same}
vn = [b["national_block"] for b in PB]
dn = [math.log(vn[i + 1] / vn[i]) for i in range(len(vn) - 1)]
SIGN["national"] = {"weekly_log_changes": [round(x, 4) for x in dn],
                    "n_pairs": len(dn) - 1,
                    "n_same_sign": sum(1 for i in range(len(dn) - 1) if dn[i] * dn[i + 1] > 0)}

# lag-1 autocorrelation of the national weekly log change, over the whole series:
# a value at or below zero means last week's direction carries no information about
# next week's, which is the quantitative form of "do not extrapolate the trend".
dall = [math.log(CASES[i + 1] / CASES[i]) for i in range(len(CASES) - 1)]
mb = sum(dall) / len(dall)
num = sum((dall[i] - mb) * (dall[i + 1] - mb) for i in range(len(dall) - 1))
den = sum((x - mb) ** 2 for x in dall)
AC1 = num / den

json.dump({"generated_by": "reasoning/code/2026-12-08_numbers-forecast-full_ratecheck.py",
           "weekly_blocks_cases": dict(zip(ENDS, CASES)),
           "national_backtest_all": NAT,
           "national_backtest_recent8": NAT_RECENT,
           "multi_horizon": MULTI_RES, "multi_horizon_pooled": POOLED,
           "prov_vs_nat": PROV_VS_NAT,
           "prov_block_ends": PB_ENDS,
           "sign_stability": SIGN,
           "lag1_autocorr_weekly_log_change": AC1,
           "n_weekly_blocks": len(CASES)}, open(OUT, "w"), indent=1)

print("national weekly blocks (n=%d):" % len(CASES), list(zip(ENDS, CASES))[-8:])
print("\nQ1  one-block-ahead backtest, ALL scored blocks (n=%d):"
      % max(v["n"] for v in NAT.values()))
for k, v in sorted(NAT.items(), key=lambda kv: kv[1]["rms_log"]):
    print("   %-22s rms %.4f  mean %+.4f  mae %.4f  (n=%d)"
          % (k, v["rms_log"], v["mean_log"], v["mean_abs_log"], v["n"]))
print("\nQ1b same, last 8 scored blocks only:")
for k, v in sorted(NAT_RECENT.items(), key=lambda kv: kv[1]["rms_log"]):
    print("   %-22s rms %.4f  mean %+.4f  (n=%d)" % (k, v["rms_log"], v["mean_log"], v["n"]))
print("\nQ1c multi-block-ahead backtest, rms log error by horizon:")
print("   %-22s %7s %7s %7s %7s | %7s" % ("estimator", "h=1", "h=2", "h=3", "h=4", "pooled"))
for k, v in sorted(POOLED.items(), key=lambda kv: kv[1]["rms_log"]):
    cells = []
    for h in ("h1", "h2", "h3", "h4"):
        r = MULTI_RES[h].get(k)
        cells.append("%7.4f" % r["rms_log"] if r else "      -")
    print("   %-22s %s | %7.4f (n=%d)" % (k, " ".join(cells), v["rms_log"], v["n"]))

print("\nQ2  provincial sum vs national projection (n=%d, THIN):" % len(PROV_VS_NAT["rows"]))
for r in PROV_VS_NAT["rows"]:
    print("   %s obs %4d  prov_sum %6.1f  nat %6.1f  persist %6.1f"
          % (r["end"], r["observed"], r["prov_sum_damped"], r["nat_damped"], r["nat_persistence"]))
print("   rms log: prov %.4f  nat %.4f  persistence %.4f"
      % (PROV_VS_NAT["rms_log_prov"], PROV_VS_NAT["rms_log_nat"], PROV_VS_NAT["rms_log_persist"]))
print("\nsign stability of weekly log changes:")
for k, v in SIGN.items():
    print("   %-12s %s  same-sign %d of %d"
          % (k, v["weekly_log_changes"], v["n_same_sign"], v["n_pairs"]))
print("\nlag-1 autocorrelation of national weekly log change: %+.4f (n=%d changes)"
      % (AC1, len(dall)))
print("\nwrote", OUT)
