#!/usr/bin/env python3
"""Anchor, growth read and anchor-regime estimation for the 2026-10-06 turning-point round.

Every current-outbreak count comes from data/processed/DRC_numerical_data_daily.csv.
Provincial / laboratory daily numbers come from the in-repo qualitative summaries
(data/npi-summaries/npi_summary.json, data/spread-summaries/spread_summary.json) and are
re-derived here by parsing those JSONs, not typed in.

Writes reasoning/code/2026-10-06_turning-point-forecast-full_fit.json
"""
import csv, json, math, os, re, datetime as dt
import numpy as np
from scipy.optimize import minimize

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
OUT = os.path.join(ROOT, "reasoning/code/2026-10-06_turning-point-forecast-full_fit.json")

FORECAST_DATE = dt.date(2026, 10, 6)
CUTOFF = "2026-10-06T00:00:00Z"

# ---------------------------------------------------------------- series ----
def load_cum():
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
    """Per-day new counts; a k-day reporting gap is spread evenly over the k days."""
    ks = sorted(S)
    out = {}
    for i in range(1, len(ks)):
        gap = (ks[i] - ks[i - 1]).days
        inc = S[ks[i]] - S[ks[i - 1]]
        for j in range(gap):
            out[ks[i - 1] + dt.timedelta(days=j + 1)] = inc / gap
    return out


def roll7(nd, end):
    return sum(nd.get(end - dt.timedelta(days=k), np.nan) for k in range(7))


# ------------------------------------------------- negative-binomial fit ----
def nb_loglin(days, y, dow=True):
    """NB2 log-linear fit  log mu = a + r*t (+ day-of-week).  Returns r, se(r), k."""
    t = np.array([(d - days[0]).days for d in days], float)
    t = t - t.mean()
    X = [np.ones_like(t), t]
    if dow:
        w = np.array([d.weekday() for d in days])
        for j in range(1, 7):
            X.append((w == j).astype(float))
    X = np.vstack(X).T
    y = np.asarray(y, float)

    def nll(p):
        beta, lk = p[:-1], p[-1]
        k = math.exp(lk)                       # NB2 dispersion: var = mu + mu^2/k
        mu = np.exp(np.clip(X @ beta, -20, 20))
        from scipy.special import gammaln
        return -np.sum(gammaln(y + k) - gammaln(k) - gammaln(y + 1)
                       + k * np.log(k / (k + mu)) + y * np.log(mu / (k + mu)))

    p0 = np.zeros(X.shape[1] + 1)
    p0[0] = math.log(max(y.mean(), 1e-3))
    p0[-1] = math.log(20.0)
    res = minimize(nll, p0, method="Nelder-Mead",
                   options=dict(maxiter=60000, maxfev=60000, xatol=1e-9, fatol=1e-9))
    res = minimize(nll, res.x, method="BFGS", options=dict(maxiter=5000))
    p = res.x
    # numerical Hessian -> se
    h = 1e-5
    n = len(p)
    H = np.zeros((n, n))
    f0 = nll(p)
    for i in range(n):
        for j in range(i, n):
            ei, ej = np.zeros(n), np.zeros(n)
            ei[i] = h; ej[j] = h
            H[i, j] = H[j, i] = (nll(p + ei + ej) - nll(p + ei - ej)
                                 - nll(p - ei + ej) + nll(p - ei - ej)) / (4 * h * h)
    try:
        V = np.linalg.inv(H)
        se = math.sqrt(abs(V[1, 1]))
    except np.linalg.LinAlgError:
        se = float("nan")
    return float(p[1]), float(se), float(math.exp(p[-1])), float(f0)


def re_combine(est, ses):
    """DerSimonian-Laird random-effects combination of window estimates."""
    est, ses = np.array(est, float), np.array(ses, float)
    w = 1.0 / ses ** 2
    mu_f = float(np.sum(w * est) / np.sum(w))
    Q = float(np.sum(w * (est - mu_f) ** 2))
    df = len(est) - 1
    C = float(np.sum(w) - np.sum(w ** 2) / np.sum(w))
    tau2 = max(0.0, (Q - df) / C) if C > 0 else 0.0
    w2 = 1.0 / (ses ** 2 + tau2)
    mu_r = float(np.sum(w2 * est) / np.sum(w2))
    se_r = float(math.sqrt(1.0 / np.sum(w2)))
    return mu_r, se_r, math.sqrt(tau2), Q, df


# --------------------------------------------- provincial / lab parsing ----
MONTHS = {m: i + 1 for i, m in enumerate(
    ["January", "February", "March", "April", "May", "June", "July",
     "August", "September", "October", "November", "December"])}
NUMWORD = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6,
           "seven": 7, "eight": 8, "nine": 9, "ten": 10, "eleven": 11, "twelve": 12}


def parse_date(s):
    d, m, y = s.split()
    return dt.date(int(y), MONTHS[m], int(d))


def n(tok):
    tok = tok.replace(",", "").replace(" ", "").replace(" ", "")
    if tok.lower() in NUMWORD:
        return NUMWORD[tok.lower()]
    return int(tok)


def lab_series():
    """National daily samples analysed + positives, from npi_summary.json."""
    recs = json.load(open(os.path.join(ROOT, "data/npi-summaries/npi_summary.json")))
    txt = ""
    for r in recs:
        t = r.get("npi_description", "") or ""
        if "new samples were analysed" in t:
            txt = t
            break
    pat = re.compile(r"on (\d{1,2} \w+ 2026), ([\d\s,]+|[a-z]+) new samples were analysed and "
                     r"([\d\s,]+|[a-z]+) were positive")
    out = {}
    for d, s, p in pat.findall(txt):
        out[parse_date(d)] = (n(s), n(p))
    # provincial lines of the same record: "<k> samples received and analysed in <Prov> (<j> positive"
    prov = {}
    for m in re.finditer(r"on (\d{1,2} \w+ 2026),(.{0,900}?)(?=INSP reported that on |WHO reported|$)",
                         txt, re.S):
        d = parse_date(m.group(1)); body = m.group(2)
        pp = {}
        for pm in re.finditer(r"([\d\s,]+|[a-z]+) (?:new )?samples?(?: were| received and)[^.;]*?"
                              r"\bin ([A-Z][\w\- ]+?)\b\s*\(([^)]*)\)", body):
            pass
        prov[d] = pp
    return out, prov


def prov_positives():
    """Per-province daily positives, parsed out of the national laboratory record."""
    recs = json.load(open(os.path.join(ROOT, "data/npi-summaries/npi_summary.json")))
    txt = ""
    for r in recs:
        t = r.get("npi_description", "") or ""
        if "new samples were analysed" in t:
            txt = t
            break
    chunks = re.split(r"INSP reported that ", txt)
    out = {}
    for ch in chunks:
        m = re.match(r"on (\d{1,2} \w+ 2026)", ch)
        if not m:
            continue
        d = parse_date(m.group(1))
        if d < dt.date(2026, 9, 13):
            continue
        rec = {}
        # "<k> samples received and analysed in Ituri (31 positive; 9.8%)" / "(all negative)"
        for pm in re.finditer(
                r"([\d\s,]+|[a-z]+)\s+(?:new\s+)?samples?\s+(?:were\s+)?(?:received and\s+)?"
                r"analysed\s+(?:at the \w+ laboratory\s+)?(?:for|in)\s+([A-Z][A-Za-z\- ]*?)\s*\(([^)]*)\)", ch):
            prov = pm.group(2).strip()
            body = pm.group(3)
            pos = 0
            pm2 = re.search(r"([\d]+|[a-z]+) positive", body)
            if pm2:
                pos = n(pm2.group(1))
            elif "negative" in body:
                pos = 0
            rec[prov] = pos
        # alternative ordering: "<k> in North Kivu (nine positive; 6.7%)"
        for pm in re.finditer(r"([\d\s,]+|[a-z]+)\s+(?:samples\s+)?in\s+([A-Z][A-Za-z\- ]*?)\s*\(([^)]*)\)", ch):
            prov = pm.group(2).strip()
            if prov in rec:
                continue
            body = pm.group(3)
            pos = 0
            pm2 = re.search(r"([\d]+|[a-z]+) positive", body)
            if pm2:
                pos = n(pm2.group(1))
            elif "negative" in body:
                pos = 0
            rec[prov] = pos
        if rec:
            out[d] = rec
    return out


# --------------------------------------------------------------- main ------
def main():
    C, D = load_cum()
    anchor = max(max(C), max(D))
    res = {"forecast_date": FORECAST_DATE.isoformat(), "cutoff": CUTOFF,
           "anchor_date": anchor.isoformat(),
           "anchor_cases": C[anchor], "anchor_deaths": D[anchor],
           "series_first": min(C).isoformat(), "series_last": max(C).isoformat(),
           "n_rows": len(C)}

    horizons = []
    d = FORECAST_DATE + dt.timedelta(days=1)
    while len(horizons) < 4:
        if d.weekday() == 6:
            horizons.append(d)
        d += dt.timedelta(days=1)
    res["horizons"] = [{"horizon": f"+{i+1}", "horizon_date": h.isoformat(),
                        "days_from_anchor": (h - anchor).days} for i, h in enumerate(horizons)]

    ndC, ndD = daily_new(C), daily_new(D)
    res["weekly"] = {}
    for name, nd in [("cases", ndC), ("deaths", ndD)]:
        w = []
        for k in range(0, 10):
            end = anchor - dt.timedelta(days=7 * k)
            w.append({"week_ending": end.isoformat(), "new": round(roll7(nd, end), 1)})
        res["weekly"][name] = list(reversed(w))
        # rolling 7-day sums, last 21 days
        res.setdefault("roll7", {})[name] = [
            {"date": (anchor - dt.timedelta(days=k)).isoformat(),
             "roll7": round(roll7(nd, anchor - dt.timedelta(days=k)), 1)} for k in range(20, -1, -1)]

    # ---- NB log-linear growth fits on DAILY counts over trailing windows ----
    WINDOWS = [14, 21, 28, 42, 56]
    res["fits"] = {}
    r0 = {}
    for name, nd in [("cases", ndC), ("deaths", ndD)]:
        rows = []
        est, ses = [], []
        for W in WINDOWS:
            days = [anchor - dt.timedelta(days=k) for k in range(W - 1, -1, -1)]
            days = [d for d in days if d in nd]
            y = [nd[d] for d in days]
            if min(y) < 0 or len(days) < 12:
                continue
            r, se, k, _ = nb_loglin(days, y, dow=(W >= 21))
            rows.append({"window_days": W, "n": len(days), "r_per_day": r, "se": se,
                         "weekly_ratio": math.exp(7 * r),
                         "halving_days": (math.log(2) / -r) if r < 0 else None,
                         "nb_k": k})
            est.append(r); ses.append(se)
        mu, se_mu, tau, Q, df = re_combine(est, ses)
        rows_sorted = rows
        res["fits"][name] = {"windows": rows_sorted,
                             "r0_random_effects": mu, "se_r0": se_mu, "tau": tau,
                             "Q": Q, "df": df}
        r0[name] = mu

    # ---- anchor level B0: NB fit over 28 days, fitted weekly rate at anchor ----
    res["B0"] = {}
    for name, nd in [("cases", ndC), ("deaths", ndD)]:
        W = 28
        days = [anchor - dt.timedelta(days=k) for k in range(W - 1, -1, -1)]
        days = [d for d in days if d in nd]
        y = np.array([nd[d] for d in days], float)
        t = np.array([(d - days[0]).days for d in days], float)
        tc = t - t.mean()
        # weighted log-linear through the daily counts, weights tilted to recency
        lam = 0.035                                     # exponential recency weight per day
        w = np.exp(lam * (t - t.max()))
        A = np.vstack([np.ones_like(tc), tc]).T
        Wm = np.diag(w)
        beta = np.linalg.solve(A.T @ Wm @ A, A.T @ Wm @ np.log(np.maximum(y, 0.5)))
        fitted_anchor_daily = math.exp(beta[0] + beta[1] * (t[-1] - t.mean()))
        raw7 = roll7(nd, anchor)
        res["B0"][name] = {"fitted_daily_at_anchor": fitted_anchor_daily,
                           "fitted_weekly_at_anchor": 7 * fitted_anchor_daily,
                           "raw_last7": raw7,
                           "mean_last14": sum(nd[anchor - dt.timedelta(days=k)] for k in range(14)) / 2.0,
                           "recency_lambda": lam,
                           "wls_slope_per_day": float(beta[1])}

    # ---- weekly observation noise: residual sd of log weekly counts about trend ----
    for name, nd in [("cases", ndC), ("deaths", ndD)]:
        ws = [roll7(nd, anchor - dt.timedelta(days=7 * k)) for k in range(0, 8)]
        ws = np.array(list(reversed(ws)), float)
        tt = np.arange(len(ws)) * 7.0
        b = np.polyfit(tt, np.log(ws), 1)
        resid = np.log(ws) - np.polyval(b, tt)
        res["fits"][name]["weekly_log_sd"] = float(np.std(resid, ddof=2))
        res["fits"][name]["weekly_series_8"] = [round(float(x), 1) for x in ws]

    # ---- change-point scan on 7-day non-overlapping weekly case/death counts ----
    for name, nd in [("cases", ndC), ("deaths", ndD)]:
        ws = [roll7(nd, anchor - dt.timedelta(days=7 * k)) for k in range(0, 9)]
        ws = np.array(list(reversed(ws)), float)
        tt = np.arange(len(ws)) * 7.0
        ly = np.log(ws)
        b0 = np.polyfit(tt, ly, 1)
        sse0 = float(np.sum((ly - np.polyval(b0, tt)) ** 2))
        best = None
        for cp in range(2, len(ws) - 1):
            b1 = np.polyfit(tt[:cp + 1], ly[:cp + 1], 1)
            b2 = np.polyfit(tt[cp:], ly[cp:], 1)
            sse = float(np.sum((ly[:cp + 1] - np.polyval(b1, tt[:cp + 1])) ** 2)
                        + np.sum((ly[cp:] - np.polyval(b2, tt[cp:])) ** 2))
            if best is None or sse < best["sse"]:
                best = {"cp_index": cp,
                        "cp_week_ending": (anchor - dt.timedelta(days=7 * (len(ws) - 1 - cp))).isoformat(),
                        "slope_before": float(b1[0]), "slope_after": float(b2[0]), "sse": sse}
        res["fits"][name]["changepoint"] = {"sse_no_break": sse0, **best}

    # ---- laboratory throughput / positivity (in-repo qualitative summaries) ----
    lab, _ = lab_series()
    labrows = [{"date": d.isoformat(), "samples": s, "positives": p,
                "positivity": round(100.0 * p / s, 1)} for d, (s, p) in sorted(lab.items())]
    res["lab_daily"] = labrows
    # weekly, non-overlapping, ending at anchor
    labw = []
    for k in range(0, 3):
        end = anchor - dt.timedelta(days=7 * k)
        days = [end - dt.timedelta(days=j) for j in range(7)]
        s = sum(lab[d][0] for d in days if d in lab)
        p = sum(lab[d][1] for d in days if d in lab)
        nd_ = sum(1 for d in days if d in lab)
        labw.append({"week_ending": end.isoformat(), "days_with_data": nd_,
                     "samples": s, "positives": p,
                     "positivity": round(100.0 * p / s, 1) if s else None})
    res["lab_weekly"] = list(reversed(labw))

    # ---- provincial blocs ----
    pp = prov_positives()
    BLOC_A = ["Ituri", "Haut-Uele", "Haut-Uélé", "Tshopo"]
    BLOC_B = ["North Kivu", "Nord-Kivu", "Bas-Uele", "Bas-Uélé", "Sud Ubangi", "Sud-Ubangi"]
    blocs = {}
    for d, rec in sorted(pp.items()):
        a = sum(v for k, v in rec.items() if k in BLOC_A)
        b = sum(v for k, v in rec.items() if k in BLOC_B)
        blocs[d] = (a, b, sum(rec.values()))
    res["prov_daily_positives"] = {d.isoformat(): rec for d, rec in sorted(pp.items())}
    bw = []
    for k in range(0, 3):
        end = anchor - dt.timedelta(days=7 * k)
        days = [end - dt.timedelta(days=j) for j in range(7)]
        A = sum(blocs[d][0] for d in days if d in blocs)
        B = sum(blocs[d][1] for d in days if d in blocs)
        nd_ = sum(1 for d in days if d in blocs)
        bw.append({"week_ending": end.isoformat(), "days_with_data": nd_, "blocA": A, "blocB": B,
                   "total": A + B, "sA": (A / (A + B)) if (A + B) else None})
    bw = list(reversed(bw))
    res["bloc_weekly"] = bw
    if len(bw) >= 3 and bw[0]["blocA"] and bw[0]["blocB"]:
        rA = math.log(bw[-1]["blocA"] / bw[0]["blocA"]) / 14.0
        rB = math.log(bw[-1]["blocB"] / bw[0]["blocB"]) / 14.0
        res["bloc_rates_14d"] = {"r_A": rA, "r_B": rB, "delta": rB - rA,
                                 "sA_anchor": bw[-1]["sA"]}

    json.dump(res, open(OUT, "w"), indent=1)
    print(json.dumps({k: res[k] for k in ["anchor_date", "anchor_cases", "anchor_deaths",
                                          "horizons", "B0", "bloc_weekly", "bloc_rates_14d",
                                          "lab_weekly"]}, indent=1))
    for m in ("cases", "deaths"):
        f = res["fits"][m]
        print(f"\n== {m}: r0={f['r0_random_effects']:+.5f}/d se={f['se_r0']:.5f} tau={f['tau']:.5f} "
              f"weekly_log_sd={f['weekly_log_sd']:.4f}")
        for w in f["windows"]:
            print(f"   W={w['window_days']:>2}d r={w['r_per_day']:+.5f} se={w['se']:.5f} "
                  f"wk_ratio={w['weekly_ratio']:.3f} nb_k={w['nb_k']:.1f}")
        print("   weekly(8):", f["weekly_series_8"])
        print("   changepoint:", json.dumps(f["changepoint"]))
    print("\nwrote", OUT)


if __name__ == "__main__":
    main()
