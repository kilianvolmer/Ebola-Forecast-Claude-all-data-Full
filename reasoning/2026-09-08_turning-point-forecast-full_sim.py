#!/usr/bin/env python3
"""
Monte-Carlo regime classifier for the DRC arm of the 2026 BDBV turning-point
forecast, forecast_date 2026-09-08.

Structure
---------
An unobserved weekly *infection/transmission* path is simulated as an AR(1) in
weekly log-growth around a drift drawn per path from a three-state mixture that
encodes the epidemiological branches actually in play (Ituri-led control
reasserts / Ituri-North Kivu handover nets flat / North Kivu becomes a second
epicentre).  Reported cases are that path times case-reporting artifacts;
reported deaths are a lagged convolution of the same path times death-specific
artifacts, plus a decaying term carrying the currently observed
deaths-falling-faster-than-cases divergence.  Enforcing the lag structurally is
what makes the death regime-change probabilities come out below the case ones
without a hand correction.

Volatility is calibrated to this series' own weekly log-ratio spread
(cases sd 0.109, deaths sd 0.160 over the six clean weeks w/e 2 Aug - 6 Sep),
not assumed.

Classification is an ENDPOINT comparison at each horizon: the two-week centred
weekly growth at the horizon and the level departure from the counterfactual
continuation of the anchor trajectory.  Probabilities are therefore not forced
monotone in k.

Method sources (no current-outbreak numbers from the web):
 * AR(1)-in-log-growth with a mixture drift: standard stochastic-epidemic
   forecasting practice; the "oscillating phase" behaviour it is meant to
   reproduce is documented for the 2018-20 DRC epidemic in Roosa et al.,
   J R Soc Interface 2020;17:20200447
   https://royalsocietypublishing.org/rsif/article/17/169/20200447
 * Generation interval gamma(mean 15.3 d, sd 9.3 d): WHO Ebola Response Team,
   NEJM 2014;371:1481-95  https://www.nejm.org/doi/full/10.1056/NEJMoa1411100
"""

import json
import math
import random
from pathlib import Path

random.seed(20260908)
REPO = Path("/home/user/Ebola-Forecast-Claude-all-data-Full")

N = 400_000
WEEKS = 6                       # simulate to +6 so the +4 classification can look ahead

# ---------------------------------------------------------------- anchor state
G0_C = 0.99                     # anchor weekly growth, cases  (see reasoning 3.7)
G0_D = 0.93                     # anchor weekly growth, deaths
LG0_C, LG0_D = math.log(G0_C), math.log(G0_D)

E0_C = math.log(568.0 / 516.0)  # last observed weekly log-ratio, cases  (+0.096)
E0_D = math.log(258.0 / 270.0)  # last observed weekly log-ratio, deaths (-0.045)

PHI = 0.35                      # AR(1) persistence of weekly log-growth

# drift mixture (weekly log-growth of the underlying transmission path)
MIX = [
    (0.22, -0.090, 0.050),      # Ituri-led control reasserts, North Kivu contained
    (0.45, +0.005, 0.050),      # handover shelf: Ituri flat, NK grows, nets ~flat
    (0.33, +0.095, 0.050),      # NK becomes a second epicentre / national reacceleration
]
SIG = 0.102                     # innovation sd -> within-path weekly sd ~0.109

# death-specific: deaths are currently falling faster than cases; that gap decays
DGAP0 = LG0_D - LG0_C           # -0.062/week
DGAP_HALFLIFE = 3.0             # weeks
SIG_D_EXTRA = 0.105             # extra idiosyncratic death noise -> total sd ~0.16
LAGW = (0.55, 0.30, 0.15)       # 1/2/3-week case-to-death lag weights (compressed:
                                # ~75% of confirmed deaths are community post-mortem
                                # swabs, i.e. the death IS the detection event)

# artifact hazards per week, sized from documented events in this series
A_DUMP_P, A_DUMP_M = 0.09, +0.13        # harmonisation / backlog dump (+369 on 22 Jul)
A_SUPP_P, A_SUPP_M, A_SUPP_UNWIND = 0.12, -0.11, 0.65   # provincial non-reporting / lab backlog
A_IGN_P, A_IGN_M = 0.10, +0.12          # new weakly-controlled focus ignites
                                        # (Ganga 24 Aug, Biena+Manguredjipa 26 Aug, Kayna 4 Sep)
D_ATT_P, D_ATT_M = 0.10, +0.09          # retrospective death attachment (366 unallocated)
D_SWB_P, D_SWB_M, D_SWB_UNWIND = 0.14, -0.10, 0.60      # swab-access suppression
                                        # (30 bodies unswabbed 5 Sep, 42 on 1 Sep)

# classification bands
C_REACC_G, C_REACC_L = 1.08, 0.30
C_PEAK_G, C_PEAK_L = 0.91, -0.30
C_CONT_LO, C_CONT_HI, C_CONT_L = 0.93, 1.05, 0.18
D_REACC_G, D_REACC_L = 1.11, 0.40
D_PEAK_G, D_PEAK_L = 0.88, -0.40
D_CONT_LO, D_CONT_HI, D_CONT_L = 0.90, 1.07, 0.24

EVENTS = ("continued_trend", "plateau", "peak_decline", "reacceleration")


def draw_delta(rng):
    u = rng.random()
    c = 0.0
    for p, m, s in MIX:
        c += p
        if u <= c:
            return rng.gauss(m, s)
    return rng.gauss(MIX[-1][1], MIX[-1][2])


def classify(lev, k, lg0, reacc_g, reacc_l, peak_g, peak_l, clo, chi, cl):
    """lev = list of cumulative log-levels relative to the anchor week, index 0..WEEKS."""
    g = math.exp(0.5 * (lev[k + 1] - lev[k - 1]))          # 2-week centred weekly growth
    g_next = math.exp(0.5 * (lev[k + 2] - lev[k])) if k + 2 <= WEEKS else g
    dep = lev[k] - k * lg0                                  # departure from continued trend
    if g > reacc_g or (dep > reacc_l and g >= 1.0):
        return "reacceleration"
    if (g < peak_g and g_next <= 1.03 * g) or (dep < peak_l and g <= 0.98):
        return "peak_decline"
    if abs(dep) <= cl and clo <= g <= chi:
        return "continued_trend"
    return "plateau"


def run(n=N, mix=MIX, sig=SIG, phi=PHI, artifacts=True,
        cband=(C_CONT_LO, C_CONT_HI, C_CONT_L), seed=20260908):
    rng = random.Random(seed)
    cnt = {"cases": [{e: 0 for e in EVENTS} for _ in range(WEEKS + 1)],
           "deaths": [{e: 0 for e in EVENTS} for _ in range(WEEKS + 1)]}
    lr_c, lr_d = [], []            # realised weekly log-ratios, for the variance check
    for _ in range(n):
        u = rng.random()
        c = 0.0
        delta = mix[-1][1]
        for p, m, s in mix:
            c += p
            if u <= c:
                delta = rng.gauss(m, s)
                break
        eps = E0_C
        base = [0.0]               # clean transmission path, log level vs anchor week
        for _t in range(WEEKS + 2):
            eps = delta + phi * (eps - delta) + rng.gauss(0.0, sig)
            base.append(base[-1] + eps)

        # ---- reported cases = clean path + case artifacts
        lev_c = [0.0]
        carry = 0.0
        pend = 0.0
        for t in range(1, WEEKS + 3):
            shock = pend
            pend = 0.0
            if artifacts:
                if rng.random() < A_DUMP_P:
                    shock += A_DUMP_M
                if rng.random() < A_SUPP_P:
                    shock += A_SUPP_M
                    if rng.random() < A_SUPP_UNWIND:
                        pend = -A_SUPP_M
                if rng.random() < A_IGN_P:
                    carry += A_IGN_M
            lev_c.append(base[t] + carry + shock)

        # ---- reported deaths: lagged convolution of the clean path + death artifacts
        lev_d = [0.0]
        dcarry = 0.0
        dpend = 0.0
        for t in range(1, WEEKS + 3):
            conv = sum(w * base[max(t - j, 0)] for j, w in enumerate(LAGW, start=0))
            gap = DGAP0 * (0.5 ** ((t - 1) / DGAP_HALFLIFE))
            dcarry += gap
            shock = dpend
            dpend = 0.0
            if artifacts:
                if rng.random() < D_ATT_P:
                    shock += D_ATT_M
                if rng.random() < D_SWB_P:
                    shock += D_SWB_M
                    if rng.random() < D_SWB_UNWIND:
                        dpend = -D_SWB_M
            lev_d.append(conv + dcarry + shock + rng.gauss(0.0, SIG_D_EXTRA))

        for t in range(1, WEEKS + 1):
            lr_c.append(lev_c[t] - lev_c[t - 1])
            lr_d.append(lev_d[t] - lev_d[t - 1])

        for k in range(1, 5):
            cnt["cases"][k][classify(lev_c, k, LG0_C, C_REACC_G, C_REACC_L,
                                     C_PEAK_G, C_PEAK_L, *cband)] += 1
            cnt["deaths"][k][classify(lev_d, k, LG0_D, D_REACC_G, D_REACC_L,
                                      D_PEAK_G, D_PEAK_L,
                                      D_CONT_LO, D_CONT_HI, D_CONT_L)] += 1

    def sd(v):
        m = sum(v) / len(v)
        return math.sqrt(sum((x - m) ** 2 for x in v) / (len(v) - 1))

    out = {"cases": [], "deaths": [], "sd_cases": sd(lr_c), "sd_deaths": sd(lr_d)}
    for metric in ("cases", "deaths"):
        for k in range(1, 5):
            tot = sum(cnt[metric][k].values())
            out[metric].append({e: cnt[metric][k][e] / tot for e in EVENTS})
    return out


def show(tag, res):
    print(f"\n### {tag}   (within-path weekly log-ratio sd: cases {res['sd_cases']:.3f}, "
          f"deaths {res['sd_deaths']:.3f}; observed 0.109 / 0.160)")
    for metric in ("cases", "deaths"):
        print(f"  {metric}")
        for k in range(4):
            r = res[metric][k]
            anyc = r["plateau"] + r["peak_decline"] + r["reacceleration"]
            print(f"    +{k+1}: cont {r['continued_trend']:.3f}  plat {r['plateau']:.3f}  "
                  f"peak {r['peak_decline']:.3f}  reacc {r['reacceleration']:.3f}  "
                  f"| any {anyc:.3f}")


base = run()
show("BASE", base)

sens = {}
sens["no reacceleration state (p3=0, mass to shelf)"] = run(
    n=150_000, mix=[(0.22, -0.090, 0.05), (0.78, 0.005, 0.05)], seed=11)
sens["reacceleration state likely (p3=0.50)"] = run(
    n=150_000, mix=[(0.15, -0.090, 0.05), (0.35, 0.005, 0.05), (0.50, 0.095, 0.05)], seed=12)
sens["control state likely (p1=0.40)"] = run(
    n=150_000, mix=[(0.40, -0.090, 0.05), (0.40, 0.005, 0.05), (0.20, 0.095, 0.05)], seed=13)
sens["single drift 0.00"] = run(n=150_000, mix=[(1.0, 0.0, 0.075)], seed=14)
sens["single drift +0.03"] = run(n=150_000, mix=[(1.0, 0.03, 0.075)], seed=15)
sens["artifacts off"] = run(n=150_000, artifacts=False, seed=16)
sens["quieter weeks (sig 0.075)"] = run(n=150_000, sig=0.075, seed=17)
sens["noisier weeks (sig 0.135)"] = run(n=150_000, sig=0.135, seed=18)
sens["stronger persistence (phi 0.55)"] = run(n=150_000, phi=0.55, seed=19)
sens["weaker persistence (phi 0.15)"] = run(n=150_000, phi=0.15, seed=20)
sens["tighter continued band"] = run(n=150_000, cband=(0.95, 1.03, 0.14), seed=21)
sens["looser continued band"] = run(n=150_000, cband=(0.91, 1.07, 0.24), seed=22)

print("\n\n=== SENSITIVITY: any_substantial_change, +1..+4 ===")
print(f"{'scenario':44s} {'cases':28s} deaths")
for tag, r in [("base", base)] + list(sens.items()):
    cs = " ".join(f"{1-r['cases'][k]['continued_trend']:.2f}" for k in range(4))
    dsx = " ".join(f"{1-r['deaths'][k]['continued_trend']:.2f}" for k in range(4))
    print(f"{tag:44s} {cs:28s} {dsx}")

print("\n=== SENSITIVITY: peak_decline / reacceleration composition (cases, +1..+4) ===")
for tag, r in [("base", base)] + list(sens.items()):
    pk = " ".join(f"{r['cases'][k]['peak_decline']:.2f}" for k in range(4))
    ra = " ".join(f"{r['cases'][k]['reacceleration']:.2f}" for k in range(4))
    pl = " ".join(f"{r['cases'][k]['plateau']:.2f}" for k in range(4))
    print(f"{tag:44s} peak {pk}  reacc {ra}  plat {pl}")

out = REPO / "reasoning" / "2026-09-08_turning-point-forecast-full_sim.json"
out.write_text(json.dumps({"base": base, "sensitivity": sens}, indent=1))
print(f"\nwritten -> {out}")
