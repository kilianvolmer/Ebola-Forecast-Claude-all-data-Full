#!/usr/bin/env python3
"""
Monte-Carlo regime classifier for the 2026-08-18 turning-point forecast (DRC arm).

The anchor regime this week is RENEWED GROWTH, not a plateau (see the analysis script):
weekly confirmed-case rate 77.2 -> 77.1 -> 82.7 -> ~91.5/day (day-of-week-corrected),
r(14 d) = +0.0281/day [+0.0006, +0.0557], r(21 d) = +0.0127/day, Rt proxy 1.21-1.50.
`continued_trend` therefore means "growth continues at broadly the present pace".

Classification is on the TWO-WEEK CENTRED GROWTH RATIO around the horizon week,
ghat_k = sqrt(I_{k+1} / I_{k-1}) with I_0 = the anchor week.  A two-week window is the
minimum over which a reader of the curve can say the SHAPE has changed rather than that
one week was noisy; classifying on the single-week ratio turns ordinary week-to-week
variation into spurious regime change.

  continued_trend  ghat_k in (LO_C, HI_C)     growth persists at broadly the current pace
  plateau          ghat_k in [LO_P, LO_C]     levelled off; OR an excursion outside the
                                              bands that has returned by the horizon
  peak_decline     ghat_k < LO_P AND the decline continues into the next week
                                              AND the endpoint is below the running maximum
  reacceleration   ghat_k >= HI_C             markedly faster growth than now

Weekly log-growth is an AR(1) around an uncertain control drift; per-week reporting-artifact
hazards (harmonisation backfill up, strike/disruption suppression down) are layered on and
mostly unwind the following week, which is what generates excursion-and-return `plateau`
paths.  Deaths are a lagged convolution of the case path, which enforces the case-to-death
lag structurally rather than by fiat.

Methods: Wallinga & Lipsitch 2007 (r -> R); Nash et al. 2024 (SI 15.4 d, onset-to-death 9.3 d);
Parag & Donnelly 2022 (upward R-changes take 5-10x longer to detect than downward ones).
"""
import random, math, statistics

random.seed(20260818)
N = 300_000
H = 4          # horizons
WEEKS = H + 2  # two extra weeks: the two-week centred measure at +4 needs week +5, and the
               # "decline continues" test at +4 needs week +6

# ---- anchor growth, calibrated in the analysis script -------------------------------------
G0_CASES = 1.10     # weekly growth factor now (WoW 1.072 then ~1.106 DOW-corrected; r21 -> 1.093)
G0_DEATHS = 1.15    # WoW 1.126 then ~1.173 DOW-corrected; r21 = +0.0197/d -> 1.148/week
L0_C = math.log(G0_CASES)
L0_D = math.log(G0_DEATHS)

# classification bands on the two-week centred growth ratio.  `exc_lo`/`exc_hi` are the wider
# thresholds an EARLIER week must breach before a return inside the band is scored as a
# visible excursion-and-return (`plateau`) rather than as `continued_trend`: the spec's
# "large excursion that returns", not any small wobble outside the classification band.
BANDS_C = dict(lo_p=0.92, lo_c=1.03, hi_c=1.20, exc_lo=0.88, exc_hi=1.26)
BANDS_D = dict(lo_p=0.95, lo_c=1.07, hi_c=1.26, exc_lo=0.91, exc_hi=1.32)

# AR(1) on weekly log-growth.  The observed weekly log-ratios have sd 0.106, but part of that
# is the regime signal we are trying to classify (the harmonisation week, the plateau, the
# re-acceleration) rather than noise; pure Poisson noise on ~580 cases/week contributes only
# ~0.058.  SIGMA is set below the raw sd so the drift term carries the regime component.
PHI = 0.30
SIGMA = 0.095

# control drift per week on the log-growth.  Empirically the weekly log-growth of this
# outbreak has NO downward trend (OLS slope over the nine observed weekly log-ratios is
# +0.008/week), so the prior is only mildly negative and wide.
DELTA_MU = -0.022
DELTA_SD = 0.058

# per-week reporting-artifact hazards
P_BACKFILL, A_BACKFILL = 0.15, 0.22    # harmonisation dump (22 Jul: +298 cases in a day)
P_DISRUPT, A_DISRUPT = 0.22, 0.18      # strike / access loss suppressing notifications
P_DISRUPT_W1 = 0.32                    # strikes are LIVE at forecast_date (Nizi + Kasenyi CTEs
                                       # stopped 12-13 Aug; decontamination and PoE strikes)
P_UNWIND = 0.65                        # fraction of artifacts that reverse the following week

# deaths: lagged convolution weights on the case path (1/2/3-week lags)
LAGW = (0.45, 0.35, 0.20)
P_ATTACH, A_ATTACH = 0.20, 0.20        # retrospective death attachment
P_SWAB, A_SWAB = 0.18, 0.16            # post-mortem swab throughput ceiling
SIGMA_D = 0.09                         # extra idiosyncratic death noise


def classify(ratios, b):
    """ratios[0..WEEKS-1] are weekly growth ratios for weeks +1..+5.
    Returns a regime label for each horizon 1..H (index 0..H-1)."""
    logs = [math.log(r) for r in ratios]
    lvl = [1.0]                                  # lvl[j] = level of week j relative to anchor week
    for j in range(WEEKS):
        lvl.append(lvl[-1] * ratios[j])
    # two-week centred growth ratio around horizon week k (1-indexed) = sqrt(I_{k+1}/I_{k-1})
    ghat = [math.sqrt(lvl[k + 1] / lvl[k - 1]) for k in range(1, WEEKS)]
    out = []
    for k in range(H):
        g = ghat[k]
        below_max = lvl[k + 1] < max(lvl[: k + 2]) - 1e-12
        excursion = any((ghat[j] < b["exc_lo"] or ghat[j] >= b["exc_hi"]) for j in range(k))
        if g >= b["hi_c"]:
            out.append("reacceleration")
        elif g < b["lo_p"]:
            # a clear peak followed by SUSTAINED decline: the following week must not rebound
            if k + 1 < len(ghat) and ghat[k + 1] <= 1.05 * g and below_max:
                out.append("peak_decline")
            else:
                out.append("plateau")
        elif g >= b["lo_c"]:
            out.append("plateau" if excursion else "continued_trend")
        else:
            out.append("plateau")
    return out


def run(delta_mu=DELTA_MU, delta_sd=DELTA_SD, sigma=SIGMA, phi=PHI,
        l0c=L0_C, l0d=L0_D, p_bf=P_BACKFILL, p_ds=P_DISRUPT, p_ds1=P_DISRUPT_W1,
        artifacts=True, n=N, unwind=P_UNWIND):
    cnt_c = [{k: 0 for k in ("continued_trend", "plateau", "peak_decline", "reacceleration")}
             for _ in range(H)]
    cnt_d = [dict(x) for x in cnt_c]
    for _ in range(n):
        delta = random.gauss(delta_mu, delta_sd)
        # ---- case path
        x = l0c
        base, ratios_c = [], []
        carry = 0.0
        for w in range(WEEKS):
            mu = l0c + delta * (w + 1)
            x = mu + phi * (x - (l0c + delta * w)) + random.gauss(0, sigma)
            base.append(x)
            shock = carry
            carry = 0.0
            if artifacts:
                pd_ = p_ds1 if w == 0 else p_ds
                if random.random() < p_bf:
                    shock += A_BACKFILL
                    if random.random() < unwind:
                        carry -= A_BACKFILL
                if random.random() < pd_:
                    shock -= A_DISRUPT
                    if random.random() < unwind:
                        carry += A_DISRUPT
            ratios_c.append(math.exp(x + shock))
        # ---- death path: lagged convolution of the case log-growth
        ratios_d = []
        carry_d = 0.0
        for w in range(WEEKS):
            lags = [base[w - 1 - j] if w - 1 - j >= 0 else l0c for j in range(3)]
            conv = sum(wt * lg for wt, lg in zip(LAGW, lags))
            # blend the lagged case signal with the death series' own current level
            y = 0.60 * conv + 0.40 * l0d + random.gauss(0, SIGMA_D)
            shock = carry_d
            carry_d = 0.0
            if artifacts:
                if random.random() < P_ATTACH:
                    shock += A_ATTACH
                    if random.random() < unwind:
                        carry_d -= A_ATTACH
                if random.random() < P_SWAB:
                    shock -= A_SWAB
                    if random.random() < unwind:
                        carry_d += A_SWAB
            ratios_d.append(math.exp(y + shock))
        for k, lab in enumerate(classify(ratios_c, BANDS_C)):
            cnt_c[k][lab] += 1
        for k, lab in enumerate(classify(ratios_d, BANDS_D)):
            cnt_d[k][lab] += 1
    def norm(c):
        return [{k: v / n for k, v in h.items()} for h in c]
    return norm(cnt_c), norm(cnt_d)


def show(tag, c, d):
    def line(h):
        return " ".join(f"{h[k]:.2f}" for k in
                        ("continued_trend", "plateau", "peak_decline", "reacceleration"))
    anyc = [1 - h["continued_trend"] for h in c]
    anyd = [1 - h["continued_trend"] for h in d]
    print(f"{tag:<28} cases any {' '.join(f'{x:.2f}' for x in anyc)}"
          f"   deaths any {' '.join(f'{x:.2f}' for x in anyd)}")
    return anyc, anyd


print("=" * 100)
print("BASE RUN  (order: continued_trend plateau peak_decline reacceleration)")
print("=" * 100)
c, d = run()
for k in range(H):
    print(f"  +{k+1} cases : cont {c[k]['continued_trend']:.3f}  plat {c[k]['plateau']:.3f}  "
          f"peak {c[k]['peak_decline']:.3f}  reacc {c[k]['reacceleration']:.3f}  "
          f"| any {1-c[k]['continued_trend']:.3f}")
for k in range(H):
    print(f"  +{k+1} deaths: cont {d[k]['continued_trend']:.3f}  plat {d[k]['plateau']:.3f}  "
          f"peak {d[k]['peak_decline']:.3f}  reacc {d[k]['reacceleration']:.3f}  "
          f"| any {1-d[k]['continued_trend']:.3f}")

print()
print("=" * 100)
print("SENSITIVITY")
print("=" * 100)
NS = 120_000
show("base", c, d)
scen = [
    ("no control drift (d=0)", dict(delta_mu=0.0)),
    ("strong control (d=-0.06)", dict(delta_mu=-0.06)),
    ("no control, wide (sd=.09)", dict(delta_mu=0.0, delta_sd=0.09)),
    ("artifacts off", dict(artifacts=False)),
    ("artifacts high", dict(p_bf=0.22, p_ds=0.30, p_ds1=0.40)),
    ("lower current growth 1.06", dict(l0c=math.log(1.06))),
    ("higher current growth 1.16", dict(l0c=math.log(1.16))),
    ("noisier weeks (s=0.15)", dict(sigma=0.15)),
    ("quieter weeks (s=0.08)", dict(sigma=0.08)),
    ("no artifact reversion", dict(unwind=0.0)),
    ("stronger persistence phi=.5", dict(phi=0.50)),
]
for tag, kw in scen:
    cc, dd = run(n=NS, **kw)
    show(tag, cc, dd)
