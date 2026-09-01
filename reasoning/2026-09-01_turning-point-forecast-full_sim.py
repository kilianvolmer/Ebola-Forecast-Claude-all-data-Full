#!/usr/bin/env python3
"""
Monte-Carlo regime classifier for the 2026-09-01 turning-point round (DR Congo).

The anchor regime this week is a SHALLOW, DECELERATING DECLINE off the week-ending
16 August peak (640 -> 563 -> 516 confirmed cases; 367 -> 302 -> 270 confirmed
deaths).  Classification is therefore relative to a declining trajectory:

  continued_trend  the shallow decline persists at roughly its current pace
  plateau          the decline stalls / the curve levels off relative to now
  peak_decline     the decline consolidates into a clear, sustained, steeper
                   fall (the "epidemic decisively turning over" regime)
  reacceleration   incidence turns back up markedly

Classification statistic: the two-week centred weekly log-growth at the horizon
endpoint, ghat_k = 0.5*(logI_{k+1} - logI_{k-1}), with I_0 = week ending
2026-08-30.  Six weeks are simulated so the +4 classification can test weeks +5
and +6 (the "sustained" requirement inside peak_decline).  Deviations are always
measured against the COUNTERFACTUAL CONTINUATION of the anchor growth rate
(base + w*g0), not against the anchor level, so that a path merely continuing
the present decline is never scored as a change.

Weekly log-growth is AR(1) around an uncertain drift drawn from a two-state
mixture: with probability p_control the response has taken hold and the decline
is a genuine, steepening decline phase (as in the 2018-20 DRC epidemic, Roosa et
al. 2020, where the decline phase ran ~9 weeks once it began); otherwise the
curve levels on a new shelf.  Per-week reporting-artifact hazards are sized from
this series' own documented events (the 22 July harmonisation dump of +369 cases;
the 22 August incomplete reporting day).  Deaths are a lagged convolution of the
artifact-free case path, which enforces the case-to-death lag structurally.
"""
import numpy as np

RNG_SEED = 20260901
N = 400_000
W = 6  # weeks simulated

# ---------------------------------------------------------------- anchor state
I0_C = 516.0                     # confirmed cases, week ending 2026-08-30
I0_D = 270.0                     # confirmed deaths, week ending 2026-08-30
G0_C = np.log(516.0 / 563.0)     # -0.0872   current weekly log-growth, cases
G0_D = np.log(270.0 / 302.0)     # -0.1120   current weekly log-growth, deaths

# ------------------------------------------------------------------ bands
# cases  (sd of the six observed weekly log-ratios = 0.112)
BANDS_C = dict(peak=0.85, cont_hi=0.96, plat_hi=1.05)
# deaths (sd = 0.147) -- bands widened to that series' own noise
BANDS_D = dict(peak=0.83, cont_hi=0.955, plat_hi=1.06)

EXCURSION = 0.25     # |log| departure from the continued-trend path that counts
                     # as a visible excursion (which, if it reverts, is a plateau)
OUTRUN = 0.35        # |log| by which a decline must have outrun the continued
                     # trend for a still-falling curve to count as peak_decline


def simulate(delta_bar=None, p_control=0.30, d_ctrl=(-0.160, 0.060),
             d_shelf=(-0.020, 0.060), phi=0.35, sigma=0.055,
             p_dump=0.09, dump=0.13,
             p_supp=0.12, supp=-0.11, p_unwind=0.65,
             p_ignite=0.08, ignite=0.12,
             artifacts=True, bands_c=None, bands_d=None,
             p_retro=0.10, retro=0.09, p_swab=0.10, swab=-0.09,
             sd_death=0.120, n=N, seed=RNG_SEED):
    rng = np.random.default_rng(seed)
    bands_c = bands_c or BANDS_C
    bands_d = bands_d or BANDS_D

    if delta_bar is None:
        ctrl = rng.random(n) < p_control
        delta = np.where(ctrl,
                         rng.normal(d_ctrl[0], d_ctrl[1], n),
                         rng.normal(d_shelf[0], d_shelf[1], n))
    else:
        delta = rng.normal(delta_bar, 0.070, n)

    # ---- latent (artifact-free) case path
    g = np.full(n, G0_C)
    logI = np.zeros((n, W + 1))
    latent = np.zeros((n, W + 1))
    logI[:, 0] = latent[:, 0] = np.log(I0_C)
    supp_carry = np.zeros(n)
    for w in range(1, W + 1):
        g = delta + phi * (g - delta) + rng.normal(0.0, sigma, n)
        # persistent ignition of a new weakly-controlled focus (Bas-Uele,
        # Haut-Uele, peripheral North Kivu: 48-63% contact follow-up, no CTE)
        ig = ((rng.random(n) < p_ignite) * ignite) if artifacts else 0.0
        latent[:, w] = latent[:, w - 1] + g + ig
        obs = latent[:, w].copy()
        if artifacts:
            obs = obs + supp_carry                       # unwind of last week's suppression
            dumped = (rng.random(n) < p_dump) * dump
            suppressed = (rng.random(n) < p_supp) * supp
            obs = obs + dumped + suppressed
            supp_carry = (rng.random(n) < p_unwind) * (-suppressed)
        logI[:, w] = obs

    # ---- deaths: lagged convolution of the artifact-free case growth, blended
    #      with the death series' own current growth, plus death-only artifacts
    gcase = np.diff(latent, axis=1)                       # (n, W)
    gd = np.zeros((n, W))
    for w in range(W):
        c1 = gcase[:, w - 1] if w - 1 >= 0 else np.full(n, G0_C)
        c2 = gcase[:, w - 2] if w - 2 >= 0 else np.full(n, G0_C)
        c3 = gcase[:, w - 3] if w - 3 >= 0 else np.full(n, G0_C)
        conv = 0.45 * c1 + 0.35 * c2 + 0.20 * c3
        own = G0_D * (0.55 ** w) + delta * (1 - 0.55 ** w)
        gd[:, w] = 0.60 * conv + 0.40 * own

    logD = np.zeros((n, W + 1))
    latentD = np.zeros((n, W + 1))
    logD[:, 0] = latentD[:, 0] = np.log(I0_D)
    dsupp_carry = np.zeros(n)
    for w in range(1, W + 1):
        latentD[:, w] = latentD[:, w - 1] + gd[:, w - 1] + rng.normal(0.0, sd_death, n)
        obs = latentD[:, w].copy()
        if artifacts:
            obs = obs + dsupp_carry
            up = (rng.random(n) < p_retro) * retro
            dn = (rng.random(n) < p_swab) * swab
            obs = obs + up + dn
            dsupp_carry = (rng.random(n) < 0.60) * (-dn)
        logD[:, w] = obs

    return classify(logI, bands_c, G0_C), classify(logD, bands_d, G0_D)


def classify(logI, b, g0):
    n = logI.shape[0]
    base = logI[:, 0]
    # counterfactual continuation of the present regime
    ref = base[:, None] + g0 * np.arange(W + 1)[None, :]
    dev = logI - ref
    out = {}
    for k in range(1, 5):
        gk = 0.5 * (logI[:, k + 1] - logI[:, k - 1])
        gk1 = 0.5 * (logI[:, min(k + 2, W)] - logI[:, k])
        exc = np.abs(dev[:, 1:k + 1]).max(axis=1) > EXCURSION
        outrun = dev[:, k] < -OUTRUN

        reacc = gk > np.log(b["plat_hi"])
        peak = (~reacc) & (
            ((gk <= np.log(b["peak"])) & (gk1 <= gk + 0.03))       # steep and sustained
            | (outrun & (gk <= np.log(b["cont_hi"])))              # already far below trend, still falling
        )
        plat = (~reacc) & (~peak) & (
            (gk >= np.log(b["cont_hi"]))                           # the decline has stalled
            | (exc & (gk > np.log(b["peak"])))                     # excursion that has reverted
        )
        cont = ~(reacc | peak | plat)
        out[k] = dict(
            continued_trend=float(cont.mean()),
            plateau=float(plat.mean()),
            peak_decline=float(peak.mean()),
            reacceleration=float(reacc.mean()),
        )
        out[k]["any_substantial_change"] = 1.0 - out[k]["continued_trend"]
    return out


def show(tag, c, d):
    def row(x):
        return "  ".join(f"{x[k]['any_substantial_change']:.2f}" for k in (1, 2, 3, 4))
    print(f"  {tag:34s} cases {row(c)}   deaths {row(d)}")


if __name__ == "__main__":
    print("=" * 96)
    print("BASE RUN")
    c, d = simulate()
    for name, res in (("cases", c), ("deaths", d)):
        print(f"  -- {name} --")
        print("    horizon  continued  plateau  peak_decline  reacceleration  any_change")
        for k in (1, 2, 3, 4):
            r = res[k]
            print(f"    +{k}        {r['continued_trend']:.3f}      {r['plateau']:.3f}"
                  f"    {r['peak_decline']:.3f}         {r['reacceleration']:.3f}"
                  f"           {r['any_substantial_change']:.3f}")

    print()
    print("=" * 96)
    print("SENSITIVITY ENVELOPE  (any_substantial_change, +1..+4)")
    runs = [
        ("base", dict()),
        ("no control state (p_control=0)", dict(p_control=0.0)),
        ("control state likely (p=0.50)", dict(p_control=0.50)),
        ("shelf drift 0 (d_shelf=0)", dict(d_shelf=(0.0, 0.060))),
        ("single drift -0.055", dict(delta_bar=-0.055)),
        ("single drift 0", dict(delta_bar=0.0)),
        ("artifacts off", dict(artifacts=False)),
        ("artifacts high", dict(p_dump=0.15, p_supp=0.20, p_ignite=0.12)),
        ("noisier weeks (sigma=0.085)", dict(sigma=0.085)),
        ("quieter weeks (sigma=0.035)", dict(sigma=0.035)),
        ("stronger persistence (phi=0.55)", dict(phi=0.55)),
        ("weak persistence (phi=0.15)", dict(phi=0.15)),
        ("no ignition hazard", dict(p_ignite=0.0)),
        ("double ignition hazard", dict(p_ignite=0.16)),
        ("tighter continued band", dict(bands_c=dict(peak=0.87, cont_hi=0.945, plat_hi=1.035))),
        ("looser continued band", dict(bands_c=dict(peak=0.82, cont_hi=0.975, plat_hi=1.07))),
        ("death artifacts high", dict(p_retro=0.18, p_swab=0.18)),
        ("death artifacts off", dict(p_retro=0.0, p_swab=0.0)),
        ("death noise low (0.08)", dict(sd_death=0.080)),
        ("death noise high (0.16)", dict(sd_death=0.160)),
    ]
    store = {}
    for tag, kw in runs:
        cc, dd = simulate(**kw)
        store[tag] = (cc, dd)
        show(tag, cc, dd)

    print()
    print("=" * 96)
    print("SPLITS")
    for tag in ("base", "no control state (p_control=0)", "control state likely (p=0.50)",
                "artifacts off", "artifacts high"):
        cc, dd = store[tag]
        for name, res in (("cases", cc), ("deaths", dd)):
            print(f"  [{tag}] {name}: cont "
                  + "/".join(f"{res[k]['continued_trend']:.2f}" for k in (1, 2, 3, 4))
                  + "  plat " + "/".join(f"{res[k]['plateau']:.2f}" for k in (1, 2, 3, 4))
                  + "  peak " + "/".join(f"{res[k]['peak_decline']:.2f}" for k in (1, 2, 3, 4))
                  + "  reacc " + "/".join(f"{res[k]['reacceleration']:.2f}" for k in (1, 2, 3, 4)))
