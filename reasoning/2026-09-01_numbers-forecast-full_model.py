#!/usr/bin/env python3
"""
2026-09-01 four-week-ahead numbers forecast - Monte-Carlo model and CSV writer.

Reads reasoning/2026-09-01_numbers-forecast-full_frame.json (written by
..._fit.py, which derives every number from in-repo files) and writes
forecasts/numbers/2026-09-01_full.csv.

Structure
  DRC     damped-rate stochastic block model on Sunday-to-Sunday 7-day blocks.
          rho -> rho*exp(r); r -> r*phi each block, so the growth rate decays
          geometrically toward zero rather than a saturating curve terminating
          the epidemic (Roosa et al., J R Soc Interface 17:20200447, 2020, whose
          2019 DRC Ebola decline-phase evaluation reached only 80.6% PI coverage
          and warned a Richards curve "would have failed to capture the continued
          endemic state observed"). Monte-Carlo growth-plus-noise ensemble and
          percentile prediction intervals follow Worden et al., PLoS NTD
          13(8):e0007512, 2019; parameter uncertainty is propagated into the
          forecast by ensemble simulation in the sense of Chowell, Infect Dis
          Model 2(3):379-398, 2017.
          Deaths: D_w = kappa*(0.65*C_w + 0.35*C_{w-1}) - a near-contemporaneous
          mapping licensed by a median onset-to-death of 8 days (IQR 7-11; Bah
          et al., NEJM 371:40-47, 2014) against a mean serial interval /
          generation time of 15.3 +/- 9.3 days (WHO Ebola Response Team, NEJM
          371(16):1481-1495, 2014), and by the fact that most fatal cases in this
          outbreak are ascertained at or after death by post-mortem swab.
          Reporting artefacts are modelled explicitly: a strictly one-sided
          upward reconciliation lump, a death-only harmonisation, and a
          suppression process with partial recovery in the following block.

  Uganda  closed chain; a re-importation hazard only. Median 0 at every horizon,
          non-zero upper bounds.

Run: python3 reasoning/2026-09-01_numbers-forecast-full_model.py
"""
import csv
import datetime as dt
import json
import math
import os
import random

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
FRAME = os.path.join(ROOT, "reasoning/2026-09-01_numbers-forecast-full_frame.json")
OUT = os.path.join(ROOT, "forecasts/numbers/2026-09-01_full.csv")
SEED = 20260901
NDRAW = 200_000

# --------------------------------------------------------------------------
# DRC parameters (every value justified in the .md, section 5)
# --------------------------------------------------------------------------
LAM0_MED, LAM0_LSD, LAM0_LO, LAM0_HI = 532.0, 0.10, 330.0, 845.0
R1_MU, R1_SD, R1_LO, R1_HI = -0.080, 0.19, -0.52, 0.40
PHI_MU, PHI_SD, PHI_LO, PHI_HI = 0.90, 0.15, 0.60, 1.12
PROC_LSD = 0.14                       # per-block process noise, cases
DEATH_LSD = 0.09                      # extra per-block noise on deaths
KAPPA_MED, KAPPA_LSD, KAPPA_LO, KAPPA_HI = 0.520, 0.10, 0.40, 0.70
W_NOW, W_LAG = 0.65, 0.35

LUMP_P, LUMP_MED, LUMP_LSD = 0.13, 80.0, 0.85     # retrospective case+death reconciliation
LUMP_DSHARE = (0.45, 0.75)
DLUMP_P, DLUMP_MED, DLUMP_LSD = 0.18, 12.0, 0.70  # death-only harmonisation
SUPP_P, SUPP_LO, SUPP_HI, SUPP_BACK = 0.22, 0.70, 0.93, 0.55

# --------------------------------------------------------------------------
# Uganda parameters
# --------------------------------------------------------------------------
UG_HAZARD_WK = 0.075          # P(a new confirmed importation-seeded case appears) per week
UG_RISK_START = "2026-08-29"  # in-repo evidence rules out a Ugandan case through 28 Aug
UG_GEOM_CONT = 0.55           # cluster size ~ geometric, mean 1/(1-0.55) = 2.2
UG_DPC = 0.35                 # deaths per confirmed case in a fresh cluster
UG_NEWCASE_HI90_FLOOR = 2
UG_NEWDEATH_HI90_FLOOR = 1


def tnorm(rng, mu, sd, lo, hi):
    while True:
        x = rng.gauss(mu, sd)
        if lo <= x <= hi:
            return x


def tlnorm(rng, med, lsd, lo, hi):
    while True:
        x = med * math.exp(rng.gauss(0.0, lsd))
        if lo <= x <= hi:
            return x


def pct(sorted_vals, q):
    n = len(sorted_vals)
    i = q * (n - 1)
    lo = int(math.floor(i))
    hi = min(lo + 1, n - 1)
    return sorted_vals[lo] + (i - lo) * (sorted_vals[hi] - sorted_vals[lo])


def simulate_drc(frame, ndraw=NDRAW, seed=SEED):
    rng = random.Random(seed)
    A_C = frame["drc"]["cases"]
    A_D = frame["drc"]["deaths"]
    last_block_cases = frame["drc"]["blocks"][-1]["cases"]

    newc = [[] for _ in range(4)]
    newd = [[] for _ in range(4)]
    cumc = [[] for _ in range(4)]
    cumd = [[] for _ in range(4)]
    cfr = [[] for _ in range(4)]

    for _ in range(ndraw):
        lam = tlnorm(rng, LAM0_MED, LAM0_LSD, LAM0_LO, LAM0_HI)
        r = tnorm(rng, R1_MU, R1_SD, R1_LO, R1_HI)
        phi = tnorm(rng, PHI_MU, PHI_SD, PHI_LO, PHI_HI)
        kap = tlnorm(rng, KAPPA_MED, KAPPA_LSD, KAPPA_LO, KAPPA_HI)

        prev_rep = float(last_block_cases)
        carry = 0.0
        cc, cd = float(A_C), float(A_D)
        for k in range(4):
            lam *= math.exp(r)
            r *= phi
            c_org = lam * math.exp(rng.gauss(0.0, PROC_LSD) - 0.5 * PROC_LSD ** 2)

            if rng.random() < SUPP_P:                    # under-reporting episode
                mult = rng.uniform(SUPP_LO, SUPP_HI)
                supp = c_org * (1.0 - mult)
                c_rep = c_org * mult
            else:
                supp = 0.0
                c_rep = c_org
            c_rep += SUPP_BACK * carry                   # partial recovery next block
            carry = supp

            lump_c = lump_d = 0.0
            if rng.random() < LUMP_P:                    # strictly one-sided upward
                lump_c = LUMP_MED * math.exp(rng.gauss(0.0, LUMP_LSD))
                lump_d = lump_c * rng.uniform(*LUMP_DSHARE)

            d_org = kap * (W_NOW * c_rep + W_LAG * prev_rep) \
                * math.exp(rng.gauss(0.0, DEATH_LSD) - 0.5 * DEATH_LSD ** 2)
            if rng.random() < DLUMP_P:
                d_org += DLUMP_MED * math.exp(rng.gauss(0.0, DLUMP_LSD))

            c_obs = c_rep + lump_c
            d_obs = d_org + lump_d
            prev_rep = c_rep

            cc += c_obs
            cd += d_obs
            newc[k].append(c_obs)
            newd[k].append(d_obs)
            cumc[k].append(cc)
            cumd[k].append(cd)
            cfr[k].append(cd / cc)

    for a in (newc, newd, cumc, cumd, cfr):
        for x in a:
            x.sort()
    return newc, newd, cumc, cumd, cfr


def simulate_uganda(frame, horizons, ndraw=NDRAW, seed=SEED + 1):
    rng = random.Random(seed)
    A_C, A_D = frame["uganda"]["cases"], frame["uganda"]["deaths"]
    start = dt.date.fromisoformat(UG_RISK_START)
    prev = start
    days = []
    for h in horizons:
        hd = dt.date.fromisoformat(h)
        days.append(max(0, (hd - prev).days))
        prev = hd

    newc = [[] for _ in range(4)]
    newd = [[] for _ in range(4)]
    cumc = [[] for _ in range(4)]
    cumd = [[] for _ in range(4)]
    for _ in range(ndraw):
        cc, cd = A_C, A_D
        for k in range(4):
            lam = UG_HAZARD_WK * days[k] / 7.0
            nc = nd = 0
            if rng.random() < 1.0 - math.exp(-lam):
                n = 1
                while rng.random() < UG_GEOM_CONT:
                    n += 1
                nc = n
                nd = sum(1 for _ in range(n) if rng.random() < UG_DPC)
            cc += nc
            cd += nd
            newc[k].append(nc)
            newd[k].append(nd)
            cumc[k].append(cc)
            cumd[k].append(cd)
    for a in (newc, newd, cumc, cumd):
        for x in a:
            x.sort()
    return newc, newd, cumc, cumd, days


def quant_rows(samples):
    """median, lo50, hi50, lo90, hi90 as non-negative ints, ascending."""
    q = [pct(samples, p) for p in (0.50, 0.25, 0.75, 0.05, 0.95)]
    med, lo50, hi50, lo90, hi90 = [max(0, int(round(v))) for v in q]
    lo90 = min(lo90, lo50, med)
    lo50 = min(lo50, med)
    hi50 = max(hi50, med)
    hi90 = max(hi90, hi50)
    return med, lo50, hi50, lo90, hi90


def main():
    frame = json.load(open(FRAME))
    horizons = frame["horizons"]
    fdate = frame["forecast_date"]

    # ---------------- DRC ----------------
    dnewc, dnewd, dcumc, dcumd, dcfr = simulate_drc(frame)
    A_C, A_D = frame["drc"]["cases"], frame["drc"]["deaths"]
    a_date = frame["drc"]["anchor_date"]

    drc = {"cases": {"new": [], "cumulative": []}, "deaths": {"new": [], "cumulative": []}}
    run_c, run_d = A_C, A_D
    for k in range(4):
        mc = quant_rows(dnewc[k])
        md = quant_rows(dnewd[k])
        drc["cases"]["new"].append(mc)
        drc["deaths"]["new"].append(md)
        run_c += mc[0]
        run_d += md[0]
        cc = list(quant_rows(dcumc[k]))
        cd = list(quant_rows(dcumd[k]))
        # cumulative median must equal anchor + running sum of block-new medians
        cc[0], cd[0] = run_c, run_d
        for arr in (cc, cd):
            arr[1] = min(arr[1], arr[0])           # lo50 <= median
            arr[2] = max(arr[2], arr[0])           # hi50 >= median
            arr[3] = min(arr[3], arr[1])
            arr[4] = max(arr[4], arr[2])
        cc[3] = max(cc[3], A_C)                    # cumulative can never fall below the anchor
        cd[3] = max(cd[3], A_D)
        cc[1] = max(cc[1], cc[3])
        cd[1] = max(cd[1], cd[3])
        drc["cases"]["cumulative"].append(tuple(cc))
        drc["deaths"]["cumulative"].append(tuple(cd))

    # ---------------- Uganda ----------------
    unewc, unewd, ucumc, ucumd, udays = simulate_uganda(frame, horizons)
    U_C, U_D = frame["uganda"]["cases"], frame["uganda"]["deaths"]
    u_date = frame["uganda"]["anchor_date"]
    ug = {"cases": {"new": [], "cumulative": []}, "deaths": {"new": [], "cumulative": []}}
    for k in range(4):
        mc = list(quant_rows(unewc[k]))
        md = list(quant_rows(unewd[k]))
        mc[4] = max(mc[4], UG_NEWCASE_HI90_FLOOR)     # documented floors: a real hazard
        md[4] = max(md[4], UG_NEWDEATH_HI90_FLOOR)    # must not display zero upside
        ug["cases"]["new"].append(tuple(mc))
        ug["deaths"]["new"].append(tuple(md))
        cc = list(quant_rows(ucumc[k]))
        cd = list(quant_rows(ucumd[k]))
        cc[0], cd[0] = U_C + sum(x[0] for x in ug["cases"]["new"]), \
            U_D + sum(x[0] for x in ug["deaths"]["new"])
        cc[4] = max(cc[4], U_C + UG_NEWCASE_HI90_FLOOR)
        cd[4] = max(cd[4], U_D + UG_NEWDEATH_HI90_FLOOR)
        for arr, base in ((cc, U_C), (cd, U_D)):
            arr[3] = max(arr[3], base)
            arr[1] = max(arr[1], arr[3])
            arr[1] = min(arr[1], arr[0])
            arr[2] = max(arr[2], arr[0])
            arr[4] = max(arr[4], arr[2])
        ug["cases"]["cumulative"].append(tuple(cc))
        ug["deaths"]["cumulative"].append(tuple(cd))

    # monotone (non-narrowing) upper bounds on Uganda's new rows
    for metric, floor in (("cases", UG_NEWCASE_HI90_FLOOR), ("deaths", UG_NEWDEATH_HI90_FLOOR)):
        hi = floor
        for k in range(4):
            row = list(ug[metric]["new"][k])
            hi = max(hi, row[4])
            row[4] = hi
            ug[metric]["new"][k] = tuple(row)

    # ---------------- write ----------------
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    hdr = ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric",
           "type", "horizon", "horizon_date", "median", "lo50", "hi50", "lo90", "hi90"]
    rows = []
    for country, res, adate in (("DRC", drc, a_date), ("Uganda", ug, u_date)):
        for metric in ("cases", "deaths"):
            for typ in ("new", "cumulative"):
                for k in range(4):
                    med, lo50, hi50, lo90, hi90 = res[metric][typ][k]
                    dfa = (dt.date.fromisoformat(horizons[k]) - dt.date.fromisoformat(adate)).days
                    rows.append([fdate, adate, dfa, country, metric, typ,
                                 "+%d" % (k + 1), horizons[k],
                                 med, lo50, hi50, lo90, hi90])
    with open(OUT, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(hdr)
        w.writerows(rows)
    print("wrote %s  (%d rows)" % (OUT, len(rows)))

    # ---------------- report ----------------
    print("\nDRC anchor %s: %d cases / %d deaths (CFR %.2f%%)" % (a_date, A_C, A_D, 100 * A_D / A_C))
    for metric in ("cases", "deaths"):
        for typ in ("new", "cumulative"):
            print("  %-6s %-11s " % (metric, typ) + " | ".join(
                "+%d %s [%s-%s] (%s-%s)" % ((k + 1,) + res_fmt(drc[metric][typ][k]))
                for k in range(4)))
    print("\nimplied cumulative CFR, path-consistent percentiles")
    for k in range(4):
        s = dcfr[k]
        print("  +%d %s : 5%% %.1f%%  25%% %.1f%%  50%% %.1f%%  75%% %.1f%%  95%% %.1f%%"
              % (k + 1, horizons[k], 100 * pct(s, .05), 100 * pct(s, .25),
                 100 * pct(s, .50), 100 * pct(s, .75), 100 * pct(s, .95)))
    print("\nweekly-equivalent new-case medians: " +
          ", ".join(str(drc["cases"]["new"][k][0]) for k in range(4)) +
          "  (observed anchor block %d)" % frame["drc"]["blocks"][-1]["cases"])
    print("weekly-equivalent new-death medians: " +
          ", ".join(str(drc["deaths"]["new"][k][0]) for k in range(4)) +
          "  (observed anchor block %d)" % frame["drc"]["blocks"][-1]["deaths"])

    print("\nUganda anchor %s: %d cases / %d deaths ; at-risk days per block %s"
          % (u_date, U_C, U_D, udays))
    for k in range(4):
        pc = sum(1 for x in ucumc[k] if x > U_C) / len(ucumc[k])
        pd = sum(1 for x in ucumd[k] if x > U_D) / len(ucumd[k])
        print("  +%d P(>=1 new confirmed case)=%.1f%%  P(>=1 new confirmed death)=%.1f%%"
              % (k + 1, 100 * pc, 100 * pd))

    # ---------------- scenario coverage audit ----------------
    print("\nscenario coverage audit (DRC cumulative cases) - undamped constant-rate paths")
    lam_last = frame["drc"]["blocks"][-1]["cases"]
    scen = [("flat at the observed anchor block (516/wk)", lam_last, 0.0),
            ("2-week block ratio, undamped (-0.108/wk)", lam_last, -0.1077),
            ("3-week block ratio, undamped (-0.038/wk)", lam_last, -0.0384),
            ("DOW-adj 14-day fit (499/wk, -0.071)", 499, -0.071),
            ("DOW-adj 21-day fit (498/wk, -0.085)", 498, -0.085),
            ("DOW-adj 28-day fit (524/wk, -0.039)", 524, -0.039),
            ("DOW-adj 10-day fit (547/wk, +0.126)", 547, 0.126),
            ("province mixture (Ituri -9.3%, NK -10.7%, rest flat)", None, None),
            ("prior run's central path (-0.05/wk from 585)", 585, -0.05),
            ("renewed undamped growth +0.20/wk", lam_last, 0.20),
            ("sustained undamped decline -0.25/wk", lam_last, -0.25),
            ("sustained undamped decline -0.40/wk", lam_last, -0.40)]
    for name, lvl, r in scen:
        cum, vals = A_C, []
        if lvl is None:
            it, nk, rest = 361.0, 108.0, 47.0
            for _ in range(4):
                it *= 0.907
                nk *= 0.893
                cum += it + nk + rest
                vals.append(cum)
        else:
            lam = lvl
            for _ in range(4):
                lam *= math.exp(r)
                cum += lam
                vals.append(cum)
        tags = []
        for k, v in enumerate(vals):
            lo50, hi50 = pct(dcumc[k], .25), pct(dcumc[k], .75)
            lo90, hi90 = pct(dcumc[k], .05), pct(dcumc[k], .95)
            tags.append("%5.0f %s" % (v, "50%" if lo50 <= v <= hi50 else
                                      "90%" if lo90 <= v <= hi90 else "OUT"))
        print("  %-52s %s" % (name, "  ".join(tags)))

    # ---------------- self-check ----------------
    ok = True
    with open(OUT) as fh:
        rd = list(csv.DictReader(fh))
    assert len(rd) == 32, "expected 32 rows"
    by = {}
    for r in rd:
        by.setdefault((r["country"], r["metric"], r["type"]), []).append(r)
    for key, rs in by.items():
        rs.sort(key=lambda x: x["horizon"])
        assert len(rs) == 4
        prev_w50 = prev_w90 = -1
        for r in rs:
            v = {k: int(r[k]) for k in ("median", "lo50", "hi50", "lo90", "hi90")}
            if not (v["lo90"] <= v["lo50"] <= v["median"] <= v["hi50"] <= v["hi90"]):
                ok = False
                print("ORDER FAIL", key, r["horizon"], v)
            if min(v.values()) < 0:
                ok = False
            w50, w90 = v["hi50"] - v["lo50"], v["hi90"] - v["lo90"]
            if w50 < prev_w50 or w90 < prev_w90:
                ok = False
                print("WIDTH FAIL", key, r["horizon"], w50, prev_w50, w90, prev_w90)
            prev_w50, prev_w90 = w50, w90
    for country, base_c, base_d in (("DRC", A_C, A_D), ("Uganda", U_C, U_D)):
        for metric, base in (("cases", base_c), ("deaths", base_d)):
            new = sorted(by[(country, metric, "new")], key=lambda x: x["horizon"])
            cum = sorted(by[(country, metric, "cumulative")], key=lambda x: x["horizon"])
            run = base
            for n, c in zip(new, cum):
                run += int(n["median"])
                if int(c["median"]) != run:
                    ok = False
                    print("SUM FAIL", country, metric, c["horizon"], c["median"], run)
                if int(c["lo90"]) < base:
                    ok = False
                    print("ANCHOR FAIL", country, metric, c["horizon"])
    for k in range(4):
        c = int(drc["cases"]["cumulative"][k][0])
        d = int(drc["deaths"]["cumulative"][k][0])
        if not (0.44 <= d / c <= 0.56):
            ok = False
            print("CFR FAIL", k, d / c)
    print("\nself-check: %s" % ("PASS" if ok else "FAIL"))


def res_fmt(t):
    return (t[0], t[1], t[2], t[3], t[4])


if __name__ == "__main__":
    main()
