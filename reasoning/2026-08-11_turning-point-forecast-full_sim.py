#!/usr/bin/env python3
"""
Monte-Carlo regime classifier for the DRC arm, forecast_date 2026-08-11.

Regimes are classified on the NET CHANGE AT THE HORIZON ENDPOINT versus the anchor week,
using the reported weekly confirmed-case (or death) incidence ratio rho_k = I_k / I_0:

  reacceleration   rho_k >= 1.25                       (marked step up)
  peak_decline     rho_k <= 0.82 AND the decline continues into the following week
                   (rho_{k+1} <= 1.05 * rho_k) AND endpoint below the running max
  plateau          rho_k in [0.82, 1.25] but the path made an excursion outside that band
                   at some earlier week (rise-then-fall-back / fall-then-recover), OR
                   rho_k in [0.82, 0.95] (a step down to a lower shelf that holds)
  continued_trend  everything else - the present high-level plateau simply persists

Dynamics: weekly log-growth g_t = phi*g_{t-1} + delta + eps_t, AR(1) phi = 0.35.
Reporting-artifact hazards (backfill up, strike/disruption down) are applied on top and
partially revert, which is what generates the rise-then-fall-back plateau paths.
Deaths are a lagged convolution of the case path (0.45/0.35/0.20 at 1/2/3-week lags)
times a drifting reported CFR, which structurally enforces the case-to-death lag.
"""
import random, math, statistics

random.seed(20260811)
N = 300_000
HOR = 5          # simulate 5 weeks so the "+4" horizon can test a continuing decline

BASE = dict(
    g0_mu=0.04, g0_sd=0.06,       # current weekly log-growth of reported cases (near flat, mild tilt)
    delta_mu=-0.045, delta_sd=0.050,   # control drift per week (response scale-up), uncertain
    phi=0.35, sigma=0.13,         # AR(1) persistence and weekly innovation sd
    p_backfill=0.15, backfill_mu=0.25, backfill_sd=0.10,
    p_disrupt=0.20, disrupt_mu=-0.20, disrupt_sd=0.08,
    revert=0.65,                  # fraction of an artifact that unwinds the following week
    d_lag=(0.45, 0.35, 0.20),
    cfr_sd=0.05,
    p_attach=0.20, attach_mu=0.18,
    p_swab=0.18, swab_mu=-0.16,
)

# Thresholds.  The anchor regime is ALREADY a three-week plateau at high incidence, so
# `continued_trend` is the wide neighbourhood a reader would call "the same picture" and
# `plateau` is reserved for a shift to a materially LOWER shelf that is not a sustained
# decline (or a large excursion that returns).  See the reasoning .md, section 3.2.
HI = 1.22       # reacceleration: weekly incidence >= 1.22x the anchor week (r ~ +0.028/d, Rt ~ 1.5)
LO = 0.75       # candidate peak_decline: <= 0.75x (r ~ -0.041/d, Rt ~ 0.82)
SHELF = 0.88    # lower edge of the "same picture" band (r ~ -0.018/d, Rt ~ 0.92)


def classify(rho, k):
    """rho: list of length HOR+1, rho[0] == 1.0.  Return regime at horizon k (1-indexed)."""
    r = rho[k]
    if r >= HI:
        return "reacceleration"
    if r <= LO:
        nxt = rho[k + 1] if k + 1 < len(rho) else r
        below_max = r < max(rho[:k]) * 0.999
        if nxt <= r * 1.05 and below_max:
            return "peak_decline"
        return "plateau"                      # a dip that does not persist nets to plateau
    if r <= SHELF:
        return "plateau"                      # step down to a materially lower shelf
    # inside the "same picture" band: only a LARGE earlier excursion counts as a shape change
    if any(rho[j] >= HI or rho[j] <= LO for j in range(1, k)):
        return "plateau"
    return "continued_trend"


def run(p, n=N, metric="cases"):
    out = {m: [dict() for _ in range(HOR + 1)] for m in ("cases", "deaths")}
    counts = {m: [dict(continued_trend=0, reacceleration=0, plateau=0, peak_decline=0)
                  for _ in range(HOR + 1)] for m in ("cases", "deaths")}
    for _ in range(n):
        g = random.gauss(p["g0_mu"], p["g0_sd"])
        delta = random.gauss(p["delta_mu"], p["delta_sd"])
        # ---- case path (log weekly incidence relative to the anchor week)
        logI = [0.0]
        carry = 0.0
        for _w in range(HOR):
            g = p["phi"] * g + (1 - p["phi"]) * delta + random.gauss(0, p["sigma"])
            art = 0.0
            if random.random() < p["p_backfill"]:
                art += random.gauss(p["backfill_mu"], p["backfill_sd"])
            if random.random() < p["p_disrupt"]:
                art += random.gauss(p["disrupt_mu"], p["disrupt_sd"])
            step = g + art - carry * p["revert"]
            carry = art
            logI.append(logI[-1] + step)
        rho_c = [math.exp(x) for x in logI]
        # ---- death path: lagged convolution of the case path x drifting reported CFR
        w1, w2, w3 = p["d_lag"]
        logC = 0.0
        rho_d = [1.0]
        carry_d = 0.0
        for k in range(1, HOR + 1):
            drive = (w1 * rho_c[max(k - 1, 0)] + w2 * rho_c[max(k - 2, 0)] + w3 * rho_c[max(k - 3, 0)])
            logC += random.gauss(0, p["cfr_sd"])
            art = 0.0
            if random.random() < p["p_attach"]:
                art += abs(random.gauss(p["attach_mu"], 0.08))
            if random.random() < p["p_swab"]:
                art -= abs(random.gauss(-p["swab_mu"], 0.07))
            eff = art - carry_d * p["revert"]
            carry_d = art
            rho_d.append(drive * math.exp(logC + eff))
        for m, rho in (("cases", rho_c), ("deaths", rho_d)):
            for k in range(1, HOR + 1):
                counts[m][k][classify(rho, k)] += 1
    res = {}
    for m in ("cases", "deaths"):
        res[m] = []
        for k in range(1, 5):
            c = counts[m][k]
            tot = sum(c.values())
            res[m].append({kk: v / tot for kk, v in c.items()})
    return res


def show(tag, res):
    for m in ("cases", "deaths"):
        row = []
        for k in range(4):
            d = res[m][k]
            row.append(d["plateau"] + d["peak_decline"] + d["reacceleration"])
        print(f"  {tag:<34} {m:<7} any_change " + " ".join(f"{v:.2f}" for v in row))


print("=== base run: full regime split ===")
res = run(BASE)
for m in ("cases", "deaths"):
    print(f"\n-- {m} --")
    print(f"{'hor':>4} {'cont':>7} {'plat':>7} {'peak':>7} {'reacc':>7} {'any':>7}")
    for k in range(4):
        d = res[m][k]
        any_ = d["plateau"] + d["peak_decline"] + d["reacceleration"]
        print(f"{'+'+str(k+1):>4} {d['continued_trend']:>7.3f} {d['plateau']:>7.3f} "
              f"{d['peak_decline']:>7.3f} {d['reacceleration']:>7.3f} {any_:>7.3f}")

print("\n=== sensitivity ===")
SENS = {
    "no control drift (delta=0)":            dict(delta_mu=0.0),
    "strong control (delta=-0.08)":          dict(delta_mu=-0.08),
    "weak control (delta=-0.02)":            dict(delta_mu=-0.02),
    "artifacts off":                         dict(p_backfill=0.0, p_disrupt=0.0, p_attach=0.0, p_swab=0.0),
    "artifacts high (.25/.30)":              dict(p_backfill=0.25, p_disrupt=0.30),
    "higher current tilt (g0=+0.10)":        dict(g0_mu=0.10),
    "zero current tilt (g0=0.00)":           dict(g0_mu=0.00),
    "noisier weeks (sigma=0.17)":            dict(sigma=0.17),
    "quieter weeks (sigma=0.10)":            dict(sigma=0.10),
    "no artifact reversion":                 dict(revert=0.0),
}
for tag, over in SENS.items():
    p = dict(BASE); p.update(over)
    show(tag, run(p, n=120_000))
