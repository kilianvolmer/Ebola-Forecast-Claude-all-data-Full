#!/usr/bin/env python3
"""
Monte-Carlo regime classifier for the DR Congo arm, run date 2026-08-25.

Anchor state (from ..._analysis.py, all figures traced to in-repo files):
  weekly confirmed cases, week ending Sunday, allocation A:
      540.8 (26 Jul) 540 (2 Aug) 579 (9 Aug) 640 (16 Aug) ~563-597 (23 Aug, 6/7 days)
  weekly confirmed deaths:
      271.8         270        304        367        ~302-313
  r(21 d) = +0.0044/d, Rt 1.07 [0.84, 1.34];  r(28 d) = +0.0041/d, Rt 1.06 [0.92, 1.22]
  no significant single change-point inside 42 days (max F = 2.61 on 2, n-4 df)
  => anchor regime g0 = 1.00/week: a FLAT HIGH SHELF, with an incipient,
     statistically unestablished downward inflection in the last (partial) week.

Because g0 = 1.00, `plateau` cannot mean "the growth flattens" (it already has).
It means: the curve visibly moves and then levels - an excursion that reverts, or
a step to a distinctly different level on which it then sits flat.  `peak_decline`
means the 16 August peak is followed by a decline that is still running at the
horizon.  `reacceleration` means the shelf breaks upward.

Weekly log-growth follows an AR(1) around an uncertain control drift, with
explicit per-week reporting-artifact hazards in both directions, calibrated on
documented in-repo events (22 Jul harmonisation +369/+236; NK deaths +13 on
2 Aug; Haut-Uele harmonisation 12 Aug; Tshopo +1 on 19 Aug; Haut-Uele +1 on
22 Aug; live strikes of decontamination workers and of six Haut-Uele points of
control 15-22 Aug; 8-11 Ituri health zones not transmitting on 16 and 22 Aug).
"""
import numpy as np

RNG = np.random.default_rng(20260825)
N = 400_000
H = 6                      # simulate 6 weeks so the +4 sustained-decline test can look ahead

I_MINUS2, I_MINUS1 = 579.0, 640.0        # weeks ending 9 and 16 Aug (complete)
D_MINUS2, D_MINUS1 = 304.0, 367.0
I0_MED, I0_SD = 580.0, 0.035             # week ending 23 Aug: 563 raw .. 597 artifact-adjusted
D0_MED, D0_SD = 307.0, 0.040             # 302 raw .. 313 artifact-adjusted


# Variance budget.  The five observed complete-week log-ratios (+0.162, -0.001,
# +0.070, +0.100, -0.096) have sd 0.099, and that sd ALREADY contains the
# reporting artifacts.  So the transmission innovation sigma and the artifact
# hazards are set so their combined weekly sd lands near 0.10:
#   artifact sd = sqrt(.12*.88*.15^2 + .20*.80*.14^2) = 0.074;  sqrt(.074^2+.075^2)=0.105.
def simulate(delta_mu=-0.035, delta_sd=0.060, phi=0.35, sigma=0.075,
             p_dump=0.12, dump=0.15,
             p_supp=0.20, p_supp1=0.28, supp=-0.14, p_unwind=0.65,
             p_dth_attach=0.16, p_dth_supp=0.15,
             g_re=1.10, g_pk=0.93, band=0.070, level_band=0.30, exc_band=0.17,
             g_re_d=1.12, g_pk_d=0.91, band_d=0.085,
             n=N, seed=None):
    rng = np.random.default_rng(seed) if seed is not None else RNG
    I0 = I0_MED * np.exp(rng.normal(0, I0_SD, n))
    D0 = D0_MED * np.exp(rng.normal(0, D0_SD, n))
    x_prev = np.log(I0 / I_MINUS1)                     # current weekly log-growth state
    delta = rng.normal(delta_mu, delta_sd, n)

    Ic = np.empty((n, H + 1)); Ic[:, 0] = I0
    Id = np.empty((n, H + 1)); Id[:, 0] = D0
    x_hist = np.empty((n, H))
    dump_prev = np.zeros(n, bool)
    supp_prev = np.zeros(n, bool)

    true_c = np.empty((n, H))                          # artifact-free case path (drives deaths)
    cur_true = I0.copy()

    for t in range(H):
        eps = rng.normal(0, sigma, n)
        x = delta + phi * (x_prev - delta) + eps
        x_prev = x
        x_hist[:, t] = x
        cur_true = cur_true * np.exp(x)
        true_c[:, t] = cur_true

        # reporting artifacts on top of the transmission path
        art = np.zeros(n)
        d_now = rng.random(n) < p_dump
        art += np.where(d_now, dump, 0.0)
        art -= np.where(dump_prev & ~d_now, dump, 0.0)          # dumps do not persist
        pr_s = p_supp1 if t == 0 else p_supp
        s_now = rng.random(n) < pr_s
        art += np.where(s_now, supp, 0.0)
        unwind = supp_prev & ~s_now & (rng.random(n) < p_unwind)
        art -= np.where(unwind, supp, 0.0)
        dump_prev, supp_prev = d_now, s_now

        Ic[:, t + 1] = cur_true * np.exp(art)

    # deaths: lagged convolution of the case path (1/2/3-week weights 0.45/0.35/0.20)
    # blended 60:40 with the death series' own current growth, plus its own artifacts
    hist_c = np.column_stack([np.full(n, I_MINUS2), np.full(n, I_MINUS1), I0])
    own_g = np.log(D0 / D_MINUS1)
    cur_d = D0.copy()
    for t in range(H):
        c_all = np.column_stack([hist_c, true_c[:, :t + 1]])     # ..., t
        lag1 = c_all[:, -1]; lag2 = c_all[:, -2]; lag3 = c_all[:, -3]
        p1 = c_all[:, -2]; p2 = c_all[:, -3]; p3 = c_all[:, -4]
        g_conv = np.log((0.45 * lag1 + 0.35 * lag2 + 0.20 * lag3) /
                        (0.45 * p1 + 0.35 * p2 + 0.20 * p3))
        g = 0.60 * g_conv + 0.40 * own_g
        own_g = 0.55 * own_g + 0.45 * g                          # own growth relaxes toward g
        cur_d = cur_d * np.exp(g + rng.normal(0, 0.09, n))
        art = np.where(rng.random(n) < p_dth_attach, 0.18, 0.0) \
            + np.where(rng.random(n) < p_dth_supp, -0.16, 0.0)
        Id[:, t + 1] = cur_d * np.exp(art)

    def classify(P, prev1, prev2, g_re, g_pk, band, level_band):
        """P[:, 0] = anchor week (w/e 23 Aug), P[:, k] = horizon k (k = 1..6).

        `full` prepends the two complete observed weeks, so column 0 = w/e 9 Aug,
        1 = w/e 16 Aug, 2 = anchor w/e 23 Aug, 2+k = horizon k.  Returns 4 x 4.
        """
        out = np.zeros((4, 4))
        full = np.column_stack([np.full(len(P), prev2), np.full(len(P), prev1), P])
        # index into `full`: anchor week is column 2, horizon k is column 2+k
        for k in range(1, 5):
            j = 2 + k
            ghat = np.sqrt(full[:, j + 1] / full[:, j - 1])       # two-week centred ratio
            ghat_next = np.sqrt(full[:, j + 2] / full[:, j])
            runmax = full[:, : j + 1].max(axis=1)
            level = full[:, j] / full[:, 2]
            # excursion detection over the intervening weeks
            exc = np.zeros(len(P), bool)
            for m in range(1, k + 1):
                jm = 2 + m
                gm = np.sqrt(full[:, jm + 1] / full[:, jm - 1])
                exc |= np.abs(np.log(gm)) > exc_band
            reacc = ghat >= g_re
            peak = (~reacc) & (ghat <= g_pk) & (ghat_next <= 1.03 * ghat) & (full[:, j] < runmax)
            cont = (~reacc) & (~peak) & (np.abs(np.log(ghat)) <= band) \
                   & (np.abs(np.log(level)) <= level_band) & (~exc)
            plat = ~(reacc | peak | cont)
            out[k - 1] = [cont.mean(), plat.mean(), peak.mean(), reacc.mean()]
        return out

    rc = classify(Ic, I_MINUS1, I_MINUS2, g_re, g_pk, band, level_band)
    rd = classify(Id, D_MINUS1, D_MINUS2, g_re_d, g_pk_d, band_d, level_band)
    return rc, rd


def show(tag, rc, rd):
    print(f"\n--- {tag}")
    for lbl, r in (("cases ", rc), ("deaths", rd)):
        anyc = r[:, 1] + r[:, 2] + r[:, 3]
        print(f"  {lbl}  cont {r[:,0].round(2)}  plat {r[:,1].round(2)}  "
              f"peak {r[:,2].round(2)}  reacc {r[:,3].round(2)}  ANY {anyc.round(2)}")


base_c, base_d = simulate()
show("BASE  delta ~ N(-0.035, 0.060), phi 0.35, sigma 0.11", base_c, base_d)

for tag, kw in [
    ("no control drift (delta = 0)",                 dict(delta_mu=0.0)),
    ("strong control (delta = -0.075/wk)",           dict(delta_mu=-0.075)),
    ("no control, wide (sd_delta = 0.09)",           dict(delta_mu=0.0, delta_sd=0.090)),
    ("artifacts off",                                dict(p_dump=0.0, p_supp=0.0, p_supp1=0.0,
                                                          p_dth_attach=0.0, p_dth_supp=0.0)),
    ("artifacts high (dump .22 / supp .35/.45)",     dict(p_dump=0.22, p_supp=0.35, p_supp1=0.45)),
    ("anchor week high (I0 = 620, D0 = 330)",        dict()),
    ("noisier weeks (sigma = 0.15)",                 dict(sigma=0.15)),
    ("quieter weeks (sigma = 0.08)",                 dict(sigma=0.08)),
    ("stronger persistence (phi = 0.55)",            dict(phi=0.55)),
    ("no artifact reversion (p_unwind = 0)",         dict(p_unwind=0.0)),
    ("tighter continued band (0.055)",               dict(band=0.055, band_d=0.070)),
    ("looser continued band (0.090)",                dict(band=0.090, band_d=0.105)),
    ("peak threshold 0.91 (stricter)",               dict(g_pk=0.91, g_pk_d=0.89)),
    ("reacc threshold 1.07 (looser)",                dict(g_re=1.07, g_re_d=1.09)),
    ("tight level band (0.22)",                      dict(level_band=0.22)),
    ("wide level band (0.40)",                       dict(level_band=0.40)),
]:
    if tag.startswith("anchor week high"):
        globals()['I0_MED'], globals()['D0_MED'] = 620.0, 330.0
        c, d = simulate(**kw)
        globals()['I0_MED'], globals()['D0_MED'] = 580.0, 307.0
    else:
        c, d = simulate(**kw)
    show(tag, c, d)

print("\n" + "=" * 78)
print("BASE detail (rows = +1..+4)")
print(f"{'h':>3} {'cont':>6} {'plat':>6} {'peak':>6} {'reacc':>6} {'ANY':>6}   "
      f"| {'cont':>6} {'plat':>6} {'peak':>6} {'reacc':>6} {'ANY':>6}")
for k in range(4):
    c, d = base_c[k], base_d[k]
    print(f"+{k+1:>2} {c[0]:6.2f} {c[1]:6.2f} {c[2]:6.2f} {c[3]:6.2f} "
          f"{c[1]+c[2]+c[3]:6.2f}   | {d[0]:6.2f} {d[1]:6.2f} {d[2]:6.2f} {d[3]:6.2f} "
          f"{d[1]+d[2]+d[3]:6.2f}")
