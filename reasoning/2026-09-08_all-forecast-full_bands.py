#!/usr/bin/env python3
"""Diagnostic: distribution of the latent net log-change x_k and the regime split under
several tolerance settings.  Used to choose the continued_trend tolerance c in
w_k = c*(m_k + ln 1.05) for the 2026-09-08 turning-point deliverable."""
import json, math, os
import numpy as np

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
FIT = json.load(open(os.path.join(ROOT, "reasoning/2026-09-08_all-forecast-full_fit.json")))
RNG = np.random.default_rng(20260908)
NP = 200_000
DAYS = [8, 15, 22, 29]
TDAMP = 42.0
U = math.log(1.05)

WIN = ["2026-07-13", "2026-07-27", "2026-08-03", "2026-08-10", "2026-08-17", "2026-08-24"]
WGT = np.array([0.18, 0.14, 0.12, 0.10, 0.31, 0.15])
fa = np.array([FIT["fits"][w + "|cases"]["a"] for w in WIN])
fb = np.array([FIT["fits"][w + "|cases"]["b"] for w in WIN])
fsb = np.array([FIT["fits"][w + "|cases"]["se_b"] for w in WIN])
print("window betas/day:", np.round(fb, 6), " weekly:", np.round(100 * (np.exp(fb * 7) - 1), 2))
print("weighted mean beta %.6f ; weighted median beta %.6f"
      % (np.average(fb, weights=WGT),
         np.interp(0.5, np.cumsum(WGT[np.argsort(fb)]), np.sort(fb))))

wsel = RNG.choice(6, size=NP, p=WGT)
beta = fb[wsel] + fsb[wsel] * RNG.standard_normal(NP) + RNG.normal(0.0008, 0.0010, NP)
b_hat = float(np.average(fb, weights=WGT)) + 0.0008
t = np.arange(1, 30)
tau = TDAMP * (1 - np.exp(-t / TDAMP))
rw = np.cumsum(RNG.normal(0, 0.020, (NP, 29)), axis=1)
has = RNG.random(NP) < 0.22
sd = RNG.integers(5, 26, NP)
sr = RNG.normal(0, 0.015, NP) * has
step = np.maximum(t[None, :] - sd[:, None], 0) * sr[:, None]
lat = np.exp(beta[:, None] * tau[None, :] + rw + step)
Wnow = 7.0

for c in (0.45, 0.55, 0.65, 0.75, 0.85):
    print("\n--- c = %.2f ---" % c)
    for i, d in enumerate(DAYS):
        x = np.log(lat[:, d - 7:d].sum(axis=1) / Wnow)
        m = b_hat * TDAMP * (1 - math.exp(-d / TDAMP))
        w = c * (m + U)
        pd_ = x <= -U
        pl_ = (~pd_) & (x <= m - w)
        re_ = x > m + w
        ct_ = ~(pd_ | pl_ | re_)
        print("  +%d  m=%.4f w=%.4f  bands: pd<=%.4f  pl<=%.4f  ct<=%.4f | "
              "ct %.3f re %.3f pl %.3f pd %.3f  (any %.3f)  x med %.4f sd %.4f"
              % (i + 1, m, w, -U, m - w, m + w,
                 ct_.mean(), re_.mean(), pl_.mean(), pd_.mean(),
                 1 - ct_.mean(), np.median(x), x.std()))
