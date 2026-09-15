#!/usr/bin/env python3
"""
STEP 2 of 3 — Monte-Carlo regime classifier for the 2026 Bundibugyo outbreak, DRC arm.
forecast_date 2026-09-15, anchor 2026-09-12.

Why a THREE-COMPARTMENT model this round.  The national curve is now the sum of two
provincial curves moving in opposite directions at similar magnitude (Ituri 48.6% of the
anchor week and falling ~19% week-on-week on matched blocks; North Kivu 44.7% and rising
~40%).  A single AR(1) on the national log-growth cannot represent the *compositional*
acceleration this produces: as North Kivu's share rises, the national growth rate drifts
toward North Kivu's own rate even with both provincial rates held constant.  That drift is
a mechanical consequence of the anchor composition, not a free parameter, so it is
simulated rather than assumed.

Compartments, seeded from the matched Mon-Sat block 7-12 September (INSP sitreps N116-N121,
recorded in data/spread-summaries/spread_summary.json) rescaled to the week-ending-13-Sep
day-of-week nowcast of 582 confirmed cases:
    Ituri  48.6%   North Kivu 44.7%   Rest (Haut-Uele, Tshopo, Bas-Uele, Sud-Ubangi) 6.7%

Deaths are a lagged convolution of the artifact-free national case path, with a compressed
lag because ~68% of confirmed deaths in the anchor week were community post-mortem swabs
(the death IS the detection event), plus death-specific ascertainment artifacts.

Classification follows the task definition: the NET change at the horizon endpoint versus
the current (anchor) trajectory.  Paths that rise then fall back, or fall then recover, net
to `plateau`.  Nothing is forced monotone across horizons.

Usage:  python3 2026-09-15_turning-point-forecast-full_sim.py
Output: reasoning/2026-09-15_turning-point-forecast-full_sim.json  (+ console report)
"""
import json, math, os, random

REPO = "/home/user/Ebola-Forecast-Claude-all-data-Full"
OUT = os.path.join(REPO, "reasoning", "2026-09-15_turning-point-forecast-full_sim.json")
NPATH = 400_000
HMAX = 6            # simulate to +6 so the +4 classification can test persistence at +5/+6
SEED = 20260915

# ---------------------------------------------------------------- anchor state
W0 = 582.2                                    # w/e 13 Sep day-of-week nowcast, cases
D0 = 288.8                                    # w/e 13 Sep day-of-week nowcast, deaths
SHARE = {"ituri": 0.486, "nk": 0.447, "rest": 0.067}

# anchor regime g0 (weekly multiplicative growth the four regimes are defined against).
# cases : weekly 563 -> 516 -> 586 -> ~582; matched 7-day 1.059, 14-day 1.057, 21-day 0.955;
#         r(21d) +0.0091/d, r(28d) +0.0023/d, renewal Rt 1.06.  A high shelf tilting up.
# deaths: weekly 302 -> 270 -> 276 -> ~289; matched 7-day 1.136 but 21-day 0.846;
#         r(14d) +0.0113/d (CI straddles 0), renewal Rt 1.05.  Decline ended, now flat-to-up.
G0_C, G0_D = 1.020, 1.020
LG0_C, LG0_D = math.log(G0_C), math.log(G0_D)

# ---------------------------------------------------------------- classification bands
# widths carried over in spirit from the previous rounds and rescaled to each series' own
# weekly log-ratio spread (cases 0.106, deaths 0.143 over the six clean weeks w/e 2 Aug-13 Sep;
# ratio 1.35, applied to the death bands).
BAND = {
    "cases":  dict(half=0.075, edge=0.095, dlev=0.22, persist_up=1.06, persist_dn=0.98),
    "deaths": dict(half=0.101, edge=0.128, dlev=0.30, persist_up=1.08, persist_dn=0.97),
}

def classify(path, k, lg0, b):
    """Regime at horizon k as the NET change at the endpoint vs the anchor trajectory.
    path[0] = anchor week (log level), path[k] = horizon k."""
    g_k = math.exp(0.5 * (path[k + 1] - path[k - 1]))          # 2-week centred weekly growth
    g_n = math.exp(0.5 * (path[k + 2] - path[k]))              # the following week, for persistence
    delta = path[k] - path[0] - k * lg0                        # level departure from the g0 counterfactual
    lg = math.log(g_k)
    up_sustained = (lg > lg0 + b["edge"] and g_n > b["persist_up"])
    dn_sustained = (lg < lg0 - b["edge"] and g_n < b["persist_dn"])
    if up_sustained or (delta > +0.30 and g_k >= 1.02):
        return "reacceleration"
    if dn_sustained or (delta < -0.30 and g_k <= 0.99):
        return "peak_decline"
    if (lg0 - b["half"]) <= lg <= (lg0 + b["half"]) and abs(delta) <= b["dlev"]:
        return "continued_trend"
    return "plateau"

# ---------------------------------------------------------------- scenario definition
BASE = dict(
    # compartment drifts (weekly log-growth), drawn once per path
    mu_i=-0.080, sd_i=0.060,     # Ituri: matched block ln(0.806) = -0.216; WHO 21-day -18.3% ~ -0.065/wk
    mu_n=+0.140, sd_n=0.090,     # North Kivu: matched block ln(1.402) = +0.338; WHO 21-day +47.4% ~ +0.129/wk
    mu_r=+0.000, sd_r=0.080,     # rest: Haut-Uele matched 0.963, Tshopo/Bas-Uele/Sud-Ubangi sporadic
    phi=0.35,                    # AR(1) persistence of weekly innovations
    p_nk_control=0.12,           # per-week hazard that North Kivu's growth is broken
    mu_n_after=-0.020, sd_n_after=0.060,
    p_it_stall=0.15,             # per-week hazard that Ituri's decline stalls
    mu_i_after=+0.010, sd_i_after=0.060,
    # reporting artifacts on the national reported case series
    p_dump=0.06, a_dump=0.10,          # harmonisation backfill (demonstrated: +369 cases, 22 Jul)
    p_supp=0.12, a_supp=-0.07, unwind=0.65,   # provincial suppression (Damas HZ suspension from 13 Sep;
                                              # South Kivu / Bas-Uele / Sud-Ubangi non-reporting)
    p_ignite=0.10, a_ignite=0.05,      # new-focus ignition, persistent (Kayna 4 Sep, Bulu 10 Sep, Savo IDP site)
    # deaths
    lagw=(0.50, 0.32, 0.18),           # 1/2/3-week lag weights on the artifact-free case path
    gap0=+0.020, gap_hl=3.0,           # deaths catching up to cases, decaying with a 3-week half-life
    p_dret=0.10, a_dret=0.07,          # retrospective attachment (387->408 unallocated Ituri deaths)
    p_dsup=0.15, a_dsup=-0.08, d_unwind=0.60,  # swab-access suppression (14 bodies unswabbed at
                                               # Fataki/Mandima; 40% of intercepted bodies swabbed 12 Sep)
    sig=0.0800, sigd=0.0900,           # innovation sd, solved below
)

def run(p, n=NPATH, seed=SEED, want_spread=False):
    rnd = random.Random(seed)
    gauss = rnd.gauss
    counts = {m: [dict(continued_trend=0, plateau=0, peak_decline=0, reacceleration=0)
                  for _ in range(HMAX + 1)] for m in ("cases", "deaths")}
    lr_c, lr_d = [], []
    w1, w2, w3 = p["lagw"]
    for _ in range(n):
        di = gauss(p["mu_i"], p["sd_i"])
        dn = gauss(p["mu_n"], p["sd_n"])
        dr = gauss(p["mu_r"], p["sd_r"])
        nk_broken = it_stalled = False
        Li = math.log(W0 * SHARE["ituri"])
        Ln = math.log(W0 * SHARE["nk"])
        Lr = math.log(W0 * SHARE["rest"])
        ei = en = er = 0.0
        true_c = [math.log(W0)]                      # artifact-free national case path
        rep_c = [math.log(W0)]                       # reported case path
        carry = 0.0                                  # suppression carried into the next week
        for t in range(1, HMAX + 3):
            if not nk_broken and rnd.random() < p["p_nk_control"]:
                nk_broken = True
                dn = gauss(p["mu_n_after"], p["sd_n_after"])
            if not it_stalled and rnd.random() < p["p_it_stall"]:
                it_stalled = True
                di = gauss(p["mu_i_after"], p["sd_i_after"])
            ei = p["phi"] * ei + gauss(0, p["sig"])
            en = p["phi"] * en + gauss(0, p["sig"])
            er = p["phi"] * er + gauss(0, p["sig"] * 1.6)
            Li += di + ei
            Ln += dn + en
            Lr += dr + er
            tot = math.exp(Li) + math.exp(Ln) + math.exp(Lr)
            true_c.append(math.log(tot))
            # reported = true + artifacts
            a = carry
            carry = 0.0
            if rnd.random() < p["p_dump"]:
                a += p["a_dump"]
            if rnd.random() < p["p_supp"]:
                a += p["a_supp"]
                carry = -p["a_supp"] * p["unwind"]
            if rnd.random() < p["p_ignite"]:
                # persistent level shift: fold into the "rest" compartment
                Lr = math.log(math.exp(Lr) * math.exp(p["a_ignite"]) + 1e-9)
            rep_c.append(true_c[-1] + a)
        # ---- deaths: lagged convolution of the artifact-free case path
        rep_d = [math.log(D0)]
        dcarry = 0.0
        for t in range(1, HMAX + 3):
            g = (w1 * (true_c[t] - true_c[t-1])
                 + w2 * (true_c[max(t-2, 0)] - true_c[max(t-3, 0)])
                 + w3 * (true_c[max(t-3, 0)] - true_c[max(t-4, 0)]))
            g += p["gap0"] * (0.5 ** ((t - 1) / p["gap_hl"]))
            g += gauss(0, p["sigd"])
            a = dcarry
            dcarry = 0.0
            if rnd.random() < p["p_dret"]:
                a += p["a_dret"]
            if rnd.random() < p["p_dsup"]:
                a += p["a_dsup"]
                dcarry = -p["a_dsup"] * p["d_unwind"]
            rep_d.append(rep_d[-1] + g + a)
        if want_spread:
            lr_c.append(rep_c[1] - rep_c[0]); lr_d.append(rep_d[1] - rep_d[0])
        for k in range(1, HMAX + 1):
            counts["cases"][k][classify(rep_c, k, LG0_C, BAND["cases"])] += 1
            counts["deaths"][k][classify(rep_d, k, LG0_D, BAND["deaths"])] += 1
    out = {m: [None] + [{e: counts[m][k][e] / n for e in counts[m][k]} for k in range(1, HMAX + 1)]
           for m in counts}
    if want_spread:
        def sd(v):
            mu = sum(v) / len(v)
            return math.sqrt(sum((x - mu) ** 2 for x in v) / (len(v) - 1))
        out["_spread"] = (sd(lr_c), sd(lr_d))
    return out

# ---------------------------------------------------------------- variance calibration
# Solve the innovation sd so the simulated REPORTED weekly log-ratio spread reproduces this
# series' own.  Observed over the six clean weeks w/e 2 Aug - 13 Sep (five of them fully
# reported, the sixth the day-of-week nowcast): sd = 0.106 for cases, 0.143 for deaths.
# Targets are set a little above that to leave room for artifact weeks that have not
# occurred lately, and far below the spread of the nine weeks that include the 22 July dump.
TGT_C, TGT_D = 0.125, 0.165
p = dict(BASE)
print("variance calibration (fixed point on the reported weekly log-ratio spread):")
for it in range(8):
    r = run(p, n=40_000, seed=SEED + 77 + it, want_spread=True)
    sc, sd_ = r["_spread"]
    print(f"  iter {it}: sig={p['sig']:.4f} sigd={p['sigd']:.4f} -> realised sd "
          f"cases {sc:.4f} (target {TGT_C}), deaths {sd_:.4f} (target {TGT_D})")
    if abs(sc - TGT_C) < 0.003 and abs(sd_ - TGT_D) < 0.003:
        break
    p["sig"] = max(0.01, p["sig"] * (TGT_C / sc) ** 0.75)
    p["sigd"] = max(0.01, p["sigd"] * (TGT_D / sd_) ** 0.9)
BASE["sig"], BASE["sigd"] = p["sig"], p["sigd"]
print(f"  solved: sig={BASE['sig']:.4f}, sigd={BASE['sigd']:.4f}")

# ---------------------------------------------------------------- base run
base = run(BASE)
print()
print("=" * 90)
print("BASE RUN  (400k paths)")
print("=" * 90)
for m in ("cases", "deaths"):
    print(f"\n{m.upper()}")
    print(f"  {'h':<4}{'continued':>11}{'plateau':>10}{'peak_dec':>10}{'reaccel':>10}{'ANY':>9}")
    for k in range(1, 5):
        r = base[m][k]
        any_ = r["plateau"] + r["peak_decline"] + r["reacceleration"]
        print(f"  +{k:<3}{r['continued_trend']:>11.3f}{r['plateau']:>10.3f}"
              f"{r['peak_decline']:>10.3f}{r['reacceleration']:>10.3f}{any_:>9.3f}")

# ---------------------------------------------------------------- sensitivities
SCEN = {
    "base": {},
    "NK control likely (p=0.30/wk)": dict(p_nk_control=0.30),
    "NK control unlikely (p=0.04/wk)": dict(p_nk_control=0.04),
    "NK drift half (+0.07/wk)": dict(mu_n=0.070),
    "NK drift at WHO 21-day (+0.129)": dict(mu_n=0.129),
    "NK drift at matched block (+0.30)": dict(mu_n=0.300),
    "Ituri decline at WHO 21-day (-0.065)": dict(mu_i=-0.065),
    "Ituri decline at matched block (-0.20)": dict(mu_i=-0.200),
    "Ituri stall likely (p=0.30/wk)": dict(p_it_stall=0.30),
    "no compartment split (all drift 0)": dict(mu_i=0.0, mu_n=0.0, mu_r=0.0,
                                               p_nk_control=0.0, p_it_stall=0.0),
    "artifacts off": dict(p_dump=0.0, p_supp=0.0, p_ignite=0.0, p_dret=0.0, p_dsup=0.0),
    "quieter weeks (sig x0.7)": dict(sig=BASE["sig"] * 0.7, sigd=BASE["sigd"] * 0.7),
    "noisier weeks (sig x1.35)": dict(sig=BASE["sig"] * 1.35, sigd=BASE["sigd"] * 1.35),
    "stronger persistence (phi 0.55)": dict(phi=0.55),
    "weaker persistence (phi 0.15)": dict(phi=0.15),
    "tighter continued band": None,
    "looser continued band": None,
    "death gap closed (gap0=0)": dict(gap0=0.0),
    "death lag longer (0.35/0.35/0.30)": dict(lagw=(0.35, 0.35, 0.30)),
}
print()
print("=" * 90)
print("SENSITIVITY ENVELOPE  (any_substantial_change, +1..+4)")
print("=" * 90)
print(f"{'scenario':<40}{'cases +1..+4':<28}{'deaths +1..+4'}")
env = {}
for name, over in SCEN.items():
    if name == "tighter continued band":
        old = {m: dict(BAND[m]) for m in BAND}
        for m in BAND:
            BAND[m]["half"] *= 0.7; BAND[m]["dlev"] *= 0.7
        r = run(BASE, n=150_000, seed=SEED + 5)
        for m in BAND:
            BAND[m] = old[m]
    elif name == "looser continued band":
        old = {m: dict(BAND[m]) for m in BAND}
        for m in BAND:
            BAND[m]["half"] *= 1.35; BAND[m]["dlev"] *= 1.35
        r = run(BASE, n=150_000, seed=SEED + 6)
        for m in BAND:
            BAND[m] = old[m]
    else:
        pp = dict(BASE); pp.update(over)
        r = run(pp, n=150_000, seed=SEED + 9)
    cs = [r["cases"][k]["plateau"] + r["cases"][k]["peak_decline"] + r["cases"][k]["reacceleration"]
          for k in range(1, 5)]
    ds = [r["deaths"][k]["plateau"] + r["deaths"][k]["peak_decline"] + r["deaths"][k]["reacceleration"]
          for k in range(1, 5)]
    env[name] = {"cases": [round(x, 3) for x in cs], "deaths": [round(x, 3) for x in ds],
                 "cases_comp": [{e: round(r["cases"][k][e], 3) for e in r["cases"][k]} for k in range(1, 5)],
                 "deaths_comp": [{e: round(r["deaths"][k][e], 3) for e in r["deaths"][k]} for k in range(1, 5)]}
    print(f"{name:<40}{' '.join(f'{x:.2f}' for x in cs):<28}{' '.join(f'{x:.2f}' for x in ds)}")

print()
print("composition envelope for CASES across all scenarios:")
for e in ("continued_trend", "plateau", "peak_decline", "reacceleration"):
    lo = min(min(s["cases_comp"][k][e] for k in range(4)) for s in env.values())
    hi = max(max(s["cases_comp"][k][e] for k in range(4)) for s in env.values())
    print(f"  {e:<18} {lo:.2f} .. {hi:.2f}")
print("composition envelope for DEATHS across all scenarios:")
for e in ("continued_trend", "plateau", "peak_decline", "reacceleration"):
    lo = min(min(s["deaths_comp"][k][e] for k in range(4)) for s in env.values())
    hi = max(max(s["deaths_comp"][k][e] for k in range(4)) for s in env.values())
    print(f"  {e:<18} {lo:.2f} .. {hi:.2f}")

# ---------------------------------------------------------------- deterministic composition check
print()
print("=" * 90)
print("DETERMINISTIC COMPOSITION CHECK (no noise) — the mechanical handover effect")
print("=" * 90)
for lab, gi, gn in [("Ituri -10%/wk, NK +15%/wk", 0.90, 1.15),
                    ("Ituri -8%/wk,  NK +13%/wk (WHO 21-day)", 0.92, 1.13),
                    ("Ituri -19%/wk, NK +40%/wk (matched block)", 0.806, 1.402),
                    ("Ituri -10%/wk, NK flat", 0.90, 1.00),
                    ("Ituri flat,    NK +15%/wk", 1.00, 1.15)]:
    i, n_, r_ = W0 * SHARE["ituri"], W0 * SHARE["nk"], W0 * SHARE["rest"]
    tot = [i + n_ + r_]
    for _ in range(4):
        i *= gi; n_ *= gn
        tot.append(i + n_ + r_)
    ratios = [tot[j + 1] / tot[j] for j in range(4)]
    print(f"  {lab:<42} weekly totals " + " ".join(f"{t:.0f}" for t in tot)
          + "   WoW " + " ".join(f"{x:.3f}" for x in ratios))

with open(OUT, "w") as f:
    json.dump({"base": {m: [None] + [{e: round(base[m][k][e], 4) for e in base[m][k]}
                                     for k in range(1, HMAX + 1)] for m in ("cases", "deaths")},
               "params": {k: v for k, v in BASE.items()},
               "bands": BAND, "g0": {"cases": G0_C, "deaths": G0_D},
               "sensitivity": env}, f, indent=1)
print(f"\nwrote {OUT}")
