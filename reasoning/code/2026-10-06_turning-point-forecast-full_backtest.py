#!/usr/bin/env python3
"""Rolling-origin backtest of the turning-point CLASSIFIER on this outbreak's own history.

For every past anchor date with enough history, re-estimate r0 exactly as the live round
does, then look up what actually happened at +9/+16/+23/+30 days and classify it with the
same nearest-archetype rule.  Gives an empirical base rate for each regime at each horizon,
and the empirical sd of (m_realised - r0) - the quantity the simulation must reproduce.

Writes reasoning/code/2026-10-06_turning-point-forecast-full_backtest.json
"""
import csv, json, math, os, datetime as dt
import numpy as np

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
OUT = os.path.join(ROOT, "reasoning/code/2026-10-06_turning-point-forecast-full_backtest.json")
LAGS = [9, 16, 23, 30]

# archetype growth rates (per day) that define the class boundaries -- see fit/model docs
ARCH_PLAT = 0.0
ARCH_PEAK = -0.030     # halving 23 d: a decisively steeper, sustained fall
ARCH_REACC = +0.0165   # doubling 42 d: growth risen markedly


def load():
    rows = list(csv.DictReader(open(os.path.join(ROOT, "data/processed/DRC_numerical_data_daily.csv"))))
    C, D = {}, {}
    for r in rows:
        d = dt.date.fromisoformat(r["date"])
        if r["national_cumulative_confirmed_cases"]:
            C[d] = int(r["national_cumulative_confirmed_cases"])
        if r["national_cumulative_confirmed_deaths"]:
            D[d] = int(r["national_cumulative_confirmed_deaths"])
    return C, D


def daily_new(S):
    ks = sorted(S); out = {}
    for i in range(1, len(ks)):
        gap = (ks[i] - ks[i - 1]).days
        inc = S[ks[i]] - S[ks[i - 1]]
        for j in range(gap):
            out[ks[i - 1] + dt.timedelta(days=j + 1)] = inc / gap
    return out


def roll7(nd, end):
    v = [nd.get(end - dt.timedelta(days=k)) for k in range(7)]
    return None if any(x is None for x in v) else float(sum(v))


def wls_rate(nd, anchor, W):
    """Ordinary log-linear (OLS on log of daily counts, +0.5 offset) over a trailing window."""
    days = [anchor - dt.timedelta(days=k) for k in range(W - 1, -1, -1)]
    days = [d for d in days if d in nd]
    if len(days) < 10:
        return None, None
    t = np.array([(d - days[0]).days for d in days], float)
    y = np.log(np.array([max(nd[d], 0.5) for d in days], float))
    A = np.vstack([np.ones_like(t), t]).T
    beta, *_ = np.linalg.lstsq(A, y, rcond=None)
    resid = y - A @ beta
    s2 = float(resid @ resid) / max(len(t) - 2, 1)
    var = s2 * np.linalg.inv(A.T @ A)[1, 1]
    return float(beta[1]), float(math.sqrt(var))


def re_combine(est, ses):
    est, ses = np.array(est, float), np.array(ses, float)
    w = 1 / ses ** 2
    mu_f = float((w * est).sum() / w.sum())
    Q = float((w * (est - mu_f) ** 2).sum()); df = len(est) - 1
    C = float(w.sum() - (w ** 2).sum() / w.sum())
    tau2 = max(0.0, (Q - df) / C) if C > 0 else 0.0
    w2 = 1 / (ses ** 2 + tau2)
    return float((w2 * est).sum() / w2.sum()), float(math.sqrt(1 / w2.sum())), math.sqrt(tau2)


def b0_of(nd, anchor, r0):
    """Recency-weighted carry-forward of the last three weekly totals to the anchor."""
    out, wts = [], [0.2, 0.3, 0.5]
    for k in (2, 1, 0):
        w = roll7(nd, anchor - dt.timedelta(days=7 * k))
        if w is None or w <= 0:
            return None
        out.append(math.log(w) - r0 * (-7.0 * k))
    return math.exp(sum(a * b for a, b in zip(wts, out)))


def classify(m, r0):
    b_peak = 0.5 * (ARCH_PEAK + r0)
    b_cont = 0.5 * (r0 + ARCH_PLAT)
    b_plat = 0.5 * (ARCH_PLAT + ARCH_REACC)
    if m <= b_peak:
        return "peak_decline"
    if m <= b_cont:
        return "continued_trend"
    if m < b_plat:
        return "plateau"
    return "reacceleration"


def main():
    C, D = load()
    last = max(C)
    res = {"archetypes": {"plateau": ARCH_PLAT, "peak_decline": ARCH_PEAK,
                          "reacceleration": ARCH_REACC},
           "lags": LAGS, "series_last": last.isoformat(), "metrics": {}}
    for name, S in [("cases", C), ("deaths", D)]:
        nd = daily_new(S)
        rows = []
        a = dt.date(2026, 7, 9)
        while a <= last - dt.timedelta(days=max(LAGS)):
            est, ses = [], []
            for W in (14, 21, 28, 42, 56):
                r, se = wls_rate(nd, a, W)
                if r is not None and se and se > 0:
                    est.append(r); ses.append(se)
            if len(est) >= 4:
                r0, se0, tau0 = re_combine(est, ses)
                B0 = b0_of(nd, a, r0)
                if B0:
                    row = {"anchor": a.isoformat(), "r0": r0, "se": se0, "tau": tau0, "B0": B0}
                    for L in LAGS:
                        W = roll7(nd, a + dt.timedelta(days=L))
                        if W and W > 0:
                            m = math.log(W / B0) / L
                            row[f"m_{L}"] = m
                            row[f"cls_{L}"] = classify(m, r0)
                            row[f"dev_{L}"] = m - r0
                    rows.append(row)
            a += dt.timedelta(days=1)
        summ = {}
        for L in LAGS:
            cls = [r[f"cls_{L}"] for r in rows if f"cls_{L}" in r]
            dev = [r[f"dev_{L}"] for r in rows if f"dev_{L}" in r]
            n = len(cls)
            summ[str(L)] = {
                "n": n,
                "freq": {k: round(sum(1 for c in cls if c == k) / n, 3) for k in
                         ("continued_trend", "plateau", "peak_decline", "reacceleration")},
                "dev_mean": round(float(np.mean(dev)), 5),
                "dev_sd": round(float(np.std(dev, ddof=1)), 5),
                "dev_abs_mean": round(float(np.mean(np.abs(dev))), 5),
            }
            summ[str(L)]["freq"]["any_substantial_change"] = round(
                1 - summ[str(L)]["freq"]["continued_trend"], 3)
        # restrict to the post-peak era (anchors from 2026-08-15) for a like-for-like read
        post = [r for r in rows if r["anchor"] >= "2026-08-15"]
        summ_post = {}
        for L in LAGS:
            cls = [r[f"cls_{L}"] for r in post if f"cls_{L}" in r]
            dev = [r[f"dev_{L}"] for r in post if f"dev_{L}" in r]
            if not cls:
                continue
            n = len(cls)
            summ_post[str(L)] = {
                "n": n,
                "freq": {k: round(sum(1 for c in cls if c == k) / n, 3) for k in
                         ("continued_trend", "plateau", "peak_decline", "reacceleration")},
                "dev_sd": round(float(np.std(dev, ddof=1)), 5),
            }
            summ_post[str(L)]["freq"]["any_substantial_change"] = round(
                1 - summ_post[str(L)]["freq"]["continued_trend"], 3)
        res["metrics"][name] = {"n_anchors": len(rows), "all": summ, "post_2026_08_15": summ_post,
                                "rows": rows}
    json.dump(res, open(OUT, "w"), indent=1)
    for name in ("cases", "deaths"):
        print(f"\n=== {name}  anchors={res['metrics'][name]['n_anchors']}")
        for L in LAGS:
            a = res["metrics"][name]["all"][str(L)]
            print(f"  +{L}d ALL  n={a['n']:>3} dev_sd={a['dev_sd']:.5f} "
                  f"cont={a['freq']['continued_trend']:.2f} plat={a['freq']['plateau']:.2f} "
                  f"peak={a['freq']['peak_decline']:.2f} reacc={a['freq']['reacceleration']:.2f} "
                  f"ANY={a['freq']['any_substantial_change']:.2f}")
        for L in LAGS:
            p = res["metrics"][name]["post_2026_08_15"].get(str(L))
            if p:
                print(f"  +{L}d POST n={p['n']:>3} dev_sd={p['dev_sd']:.5f} "
                      f"cont={p['freq']['continued_trend']:.2f} plat={p['freq']['plateau']:.2f} "
                      f"peak={p['freq']['peak_decline']:.2f} reacc={p['freq']['reacceleration']:.2f} "
                      f"ANY={p['freq']['any_substantial_change']:.2f}")
    print("\nwrote", OUT)


if __name__ == "__main__":
    main()


# --------------------------------------------------------------------------
# VARIANT STUDY (run with argument "variants"): how much of the short-horizon
# dev_sd is real regime movement and how much is an artefact of the "now"
# estimator B0 and of the single-week horizon read?
# --------------------------------------------------------------------------
def b0_weighted(nd, anchor, r0, wts, nweeks):
    acc, tot = 0.0, 0.0
    for k in range(nweeks):
        w = roll7(nd, anchor - dt.timedelta(days=7 * k))
        if w is None or w <= 0:
            return None
        acc += wts[k] * (math.log(w) + r0 * 7.0 * k)
        tot += wts[k]
    return math.exp(acc / tot)


def slope_window(nd, end, W=14):
    days = [end - dt.timedelta(days=k) for k in range(W - 1, -1, -1)]
    days = [d for d in days if d in nd]
    if len(days) < 10:
        return None
    t = np.array([(d - days[0]).days for d in days], float)
    y = np.log(np.array([max(nd[d], 0.5) for d in days], float))
    A = np.vstack([np.ones_like(t), t]).T
    beta, *_ = np.linalg.lstsq(A, y, rcond=None)
    return float(beta[1])


def variants():
    C, D = load()
    last = max(C)
    B0VARIANTS = {
        "w3_rec(.5,.3,.2)": ([0.5, 0.3, 0.2], 3),
        "w3_equal":         ([1 / 3, 1 / 3, 1 / 3], 3),
        "w4_equal":         ([0.25] * 4, 4),
        "w4_rec(.4,.3,.2,.1)": ([0.4, 0.3, 0.2, 0.1], 4),
    }
    print("\n########## VARIANT STUDY — sd of (statistic - r0) by horizon")
    for name, S in [("cases", C), ("deaths", D)]:
        nd = daily_new(S)
        print(f"\n--- {name}")
        for vname, (wts, nw) in B0VARIANTS.items():
            out = {L: [] for L in LAGS}
            outg = {L: [] for L in LAGS}
            a = dt.date(2026, 8, 15)
            while a <= last - dt.timedelta(days=max(LAGS)):
                est, ses = [], []
                for W in (14, 21, 28, 42, 56):
                    r, se = wls_rate(nd, a, W)
                    if r is not None and se and se > 0:
                        est.append(r); ses.append(se)
                if len(est) >= 4:
                    r0, _, _ = re_combine(est, ses)
                    B0 = b0_weighted(nd, a, r0, wts, nw)
                    if B0:
                        for L in LAGS:
                            W7 = roll7(nd, a + dt.timedelta(days=L))
                            if W7 and W7 > 0:
                                out[L].append(math.log(W7 / B0) / L - r0)
                            g = slope_window(nd, a + dt.timedelta(days=L), 14)
                            if g is not None:
                                outg[L].append(g - r0)
                a += dt.timedelta(days=1)
            s = " ".join(f"+{L}d m_sd={np.std(out[L], ddof=1):.4f}" for L in LAGS)
            print(f"  B0={vname:<22} {s}")
        s = " ".join(f"+{L}d g_sd={np.std(outg[L], ddof=1):.4f} (n={len(outg[L])})" for L in LAGS)
        print(f"  slope-at-horizon (14d)   {s}")


if __name__ == "__main__" and __import__("sys").argv[-1] == "variants":
    variants()
