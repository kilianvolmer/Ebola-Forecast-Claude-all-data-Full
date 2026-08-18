#!/usr/bin/env python3
"""Self-check of forecasts/underreporting/2026-08-18_full.csv, plus prior calibration and the
arithmetic cross-checks quoted in reasoning/2026-08-18_underreporting-full.md."""
import csv, math, random
from collections import defaultdict

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full/"
CSV = ROOT + "forecasts/underreporting/2026-08-18_full.csv"
HDR = ["forecast_date", "anchor_date", "country", "metric", "quantity",
       "median", "lo50", "hi50", "lo90", "hi90"]
ok = True


def chk(cond, msg):
    global ok
    print(("PASS  " if cond else "FAIL  ") + msg)
    ok = ok and cond


rows = list(csv.reader(open(CSV)))
chk(rows[0] == HDR, f"header exactly {','.join(HDR)}")
chk(not any(c in rows[0] for c in ("horizon", "days_from_anchor")),
    "no horizon / days_from_anchor column (present-state nowcast)")
body = [dict(zip(HDR, r)) for r in rows[1:]]
chk(len(body) == 12, f"12 data rows (2 countries x 2 metrics x 3 quantities); got {len(body)}")

per_country = defaultdict(int)
for r in body:
    per_country[r["country"]] += 1
chk(all(v == 6 for v in per_country.values()), f"6 rows per country: {dict(per_country)}")
chk({r["metric"] for r in body} == {"cases", "deaths"}, "metric in {cases, deaths}")
chk({r["quantity"] for r in body} == {"reporting_rate", "underreporting_rate",
                                      "underreporting_factor"}, "quantity set correct")
chk({r["forecast_date"] for r in body} == {"2026-08-18"}, "forecast_date = 2026-08-18 on all rows")

# --- ranges, ordering, decimals ------------------------------------------------------------------
KEYS = ["lo90", "lo50", "median", "hi50", "hi90"]
for r in body:
    tag = f'{r["country"]}/{r["metric"]}/{r["quantity"]}'
    v = [float(r[k]) for k in KEYS]
    chk(all(v[i] <= v[i + 1] for i in range(4)),
        f"ordering lo90<=lo50<=median<=hi50<=hi90 :: {tag}")
    if r["quantity"] == "reporting_rate":
        chk(all(0.0 < x <= 1.0 for x in v), f"reporting_rate in (0,1] :: {tag}")
        chk(float(r["median"]) < 1.0, f"reporting_rate median != 1.0 :: {tag}")
    elif r["quantity"] == "underreporting_rate":
        chk(all(0.0 <= x < 1.0 for x in v), f"underreporting_rate in [0,1) :: {tag}")
    else:
        chk(all(x >= 1.0 for x in v), f"underreporting_factor >= 1 :: {tag}")
    dp = 2 if r["quantity"] == "underreporting_factor" else 3
    chk(all(len(r[k].split(".")[1]) == dp for k in KEYS), f"{dp} dp on every value :: {tag}")

# --- cross-quantity coherence, tails flipped -----------------------------------------------------
by = {(r["country"], r["metric"], r["quantity"]): r for r in body}
FLIP = {"median": "median", "lo50": "hi50", "hi50": "lo50", "lo90": "hi90", "hi90": "lo90"}
for (country, metric) in sorted({(r["country"], r["metric"]) for r in body}):
    rr = by[(country, metric, "reporting_rate")]
    ur = by[(country, metric, "underreporting_rate")]
    uf = by[(country, metric, "underreporting_factor")]
    for k in KEYS:
        p = float(rr[k])
        chk(abs(float(ur[FLIP[k]]) - (1.0 - p)) < 5e-4,
            f"underreporting_rate[{FLIP[k]}] == 1-reporting_rate[{k}] :: {country}/{metric}")
        chk(abs(float(uf[FLIP[k]]) - 1.0 / p) < 5e-3,
            f"underreporting_factor[{FLIP[k]}] == 1/reporting_rate[{k}] :: {country}/{metric}")

# --- per-country / per-metric differentiation ----------------------------------------------------
meds = {(r["country"], r["metric"]): float(r["median"])
        for r in body if r["quantity"] == "reporting_rate"}
chk(meds[("DRC", "cases")] != meds[("DRC", "deaths")], "DRC cases != DRC deaths")
chk(meds[("Uganda", "cases")] != meds[("Uganda", "deaths")], "Uganda cases != Uganda deaths")
chk(meds[("DRC", "cases")] != meds[("Uganda", "cases")], "DRC cases != Uganda cases")
chk(meds[("DRC", "cases")] < meds[("DRC", "deaths")],
    "DRC: cases worse ascertained than deaths (deaths ride the alert/SDB/post-mortem pipeline)")
chk(meds[("Uganda", "cases")] > meds[("Uganda", "deaths")],
    "Uganda: ordering reverses (WHO's 1 probable death is 1/3 of a 3-death total)")
chk(meds[("Uganda", "cases")] > meds[("DRC", "cases")], "Uganda ascertains cases better than DRC")

# --- anchors trace to the in-repo series ---------------------------------------------------------
drc = list(csv.DictReader(open(ROOT + "data/processed/DRC_numerical_data_daily.csv")))
last = [r for r in drc if r["national_cumulative_confirmed_cases"] == "4945"][0]
chk(last["date"] == "2026-08-15" and last["national_cumulative_confirmed_deaths"] == "2325"
    and last["national_cumulative_recovered_cases"] == "1040",
    "DRC anchor 2026-08-15 = 4,945 cases / 2,325 deaths / 1,040 recovered in-repo")
chk(last is drc[-1], "the 2026-08-15 row is the last row of the in-repo DRC series")
chk({r["anchor_date"] for r in body if r["country"] == "DRC"} == {"2026-08-15"},
    "DRC anchor_date = 2026-08-15 on all DRC rows")
ug = list(csv.DictReader(open(ROOT + "data/processed/uganda/"
                              "numerical_data_uganda_numerical_values.csv")))[-1]
chk(ug["date"] == "2026-07-28" and ug["cumulative_confirmed_cases"] == "20"
    and ug["cumulative_deaths"] == "2", "Uganda anchor 2026-07-28 = 20 cases / 2 deaths in-repo")
chk({r["anchor_date"] for r in body if r["country"] == "Uganda"} == {"2026-07-28"},
    "Uganda anchor_date = 2026-07-28 on all Uganda rows")

# --- arithmetic of the signals quoted in the reasoning file ---------------------------------------
print("\n--- signal arithmetic recomputed ---")
comm = [(34, 51), (31, 50), (50, 67), (28, 53), (14, 30), (38, 58), (33, 53)]   # 9-15 Aug, INSP
cs, ct = sum(a for a, _ in comm), sum(b for _, b in comm)
chk(abs(cs / ct - 0.6298) < 1e-3,
    f"pooled national community-death share 9-15 Aug = {cs}/{ct} = {cs/ct:.4f}")
swab = [(50, 82), (77, 85), (52, 92), (42, 64), (50, 88), (40, 77), (69, 95)]   # Ituri 8-14 Aug
ss, sa = sum(a for a, _ in swab), sum(b for _, b in swab)
chk(abs(ss / sa - 0.6518) < 1e-3,
    f"pooled Ituri post-mortem swabs / death alerts 8-14 Aug = {ss}/{sa} = {ss/sa:.4f}")
sdb = [(66, 82), (76, 85), (70, 92), (59, 64), (70, 88), (50, 77), (76, 95)]
ds, da = sum(a for a, _ in sdb), sum(b for _, b in sdb)
chk(abs(ds / da - 0.8010) < 1e-3, f"pooled Ituri SDB completion 8-14 Aug = {ds}/{da} = {ds/da:.4f}")
share_pre20jul = 999 / 2325
chk(abs(share_pre20jul - 0.4297) < 1e-3,
    f"share of cumulative deaths accrued on/before 20 Jul = 999/2325 = {share_pre20jul:.4f}")
blend = share_pre20jul * 0.54 + (1 - share_pre20jul) * 0.65
chk(abs(blend - 0.6027) < 2e-3, f"cumulative-weighted rho_out = {blend:.4f}")
g, f_ = 0.554, 0.65
inv = 0.955 * (g / (1 - g)) * ((1 - f_) / f_)
chk(abs(inv - 0.6388) < 2e-3, f"internal-consistency inversion rho_out = {inv:.4f}")
chk(abs(2325 / 4945 - 0.4702) < 1e-3, "crude confirmed CFR at anchor = 2325/4945 = 0.4702")
chk(abs(2325 / 3365 - 0.6909) < 1e-3, "resolved-case CFR at anchor = 2325/(2325+1040) = 0.6909")
chk(abs(3365 / 4945 - 0.6805) < 1e-3, "outcome-known share at anchor = 0.6805")
# contacts listed per case in the previous three weeks (Africa CDC framing, 10 Aug vs 15 Aug)
chk(abs(16862 / 1958 - 8.61) < 0.02, "Africa CDC 10 Aug: 16,862 listed / 1,958 cases = 8.6 per case")
cases_3wk = 4945 - 3200                                   # 25 Jul -> 15 Aug
chk(abs(24383 / cases_3wk - 13.97) < 0.05,
    f"15 Aug: 24,383 listed / {cases_3wk} cases in the previous 3 weeks = "
    f"{24383/cases_3wk:.1f} per case")

# --- implied totals and their internal coherence ---------------------------------------------------
print("\n--- implied totals (context only) ---")
rC, rD = meds[("DRC", "cases")], meds[("DRC", "deaths")]
tc, td = 4945 / rC, 2325 / rD
CFR_ADJ = 0.5255
print(f"implied DRC true cases  ~ {tc:.0f};  true deaths ~ {td:.0f}")
true_cfr = CFR_ADJ * rC / rD
chk(0.25 <= true_cfr <= 0.51,
    f"implied eventual true CFR = CFR_adj*rho_C/rho_D = {true_cfr:.4f} inside BDBV 0.25-0.51")
chk(td / tc < true_cfr,
    f"deaths-to-date/cases-to-date ({td/tc:.4f}) < eventual true CFR ({true_cfr:.4f}) "
    "(right-censoring: outcome-known share only 0.68)")
implied_out = (2325 * g) / (td * f_)
chk(0.45 <= implied_out <= 0.77,
    f"back-implied rho_out = (2325*{g})/({td:.0f}*{f_}) = {implied_out:.3f} inside its 90% prior")
ugc, ugd = meds[("Uganda", "cases")], meds[("Uganda", "deaths")]
chk(abs((2 / ugd) / (20 / ugc) - 0.131) < 0.02,
    f"implied Uganda true CFR = {(2/ugd)/(20/ugc):.3f} (reported 0.100, WHO incl. probable 0.143)")

# ==================================================================================================
# prior calibration: the split-normal must reproduce the median and BOTH stated 90% bounds
# ==================================================================================================
print("\n--- prior calibration (split-normal honours all three elicited numbers) ---")
Z95 = 1.6448536269514722


def logitnorm(m, lo, hi):
    lg = lambda x: math.log(x / (1 - x)); mu = lg(m)
    return mu, (mu - lg(lo)) / Z95, (lg(hi) - mu) / Z95


def dl(p):
    mu, sl, sh = p; u = random.gauss(0, 1)
    return 1 / (1 + math.exp(-(mu + u * (sl if u < 0 else sh))))


def lognorm(m, lo, hi):
    mu = math.log(m)
    return mu, (mu - math.log(lo)) / Z95, (math.log(hi) - mu) / Z95


def dln(p):
    mu, sl, sh = p; u = random.gauss(0, 1)
    return math.exp(mu + u * (sl if u < 0 else sh))


random.seed(18)
n = 200_000
SPEC01 = {"f": (0.65, 0.56, 0.74), "rho_etc": (0.955, 0.895, 0.990),
          "rho_out": (0.60, 0.45, 0.77), "resid": (0.92, 0.845, 0.985),
          "pre_D": (0.970, 0.935, 0.992), "pre_C": (0.975, 0.945, 0.995),
          "c_true": (0.38, 0.28, 0.50), "cfr_u": (0.15, 0.04, 0.35),
          "p_prob": (0.70, 0.30, 0.96)}
for nm, (m, lo, hi) in SPEC01.items():
    v = sorted(dl(logitnorm(m, lo, hi)) for _ in range(n))
    got = (v[n // 2], v[int(0.05 * n)], v[int(0.95 * n)])
    chk(all(abs(a - b) < 0.006 for a, b in zip(got, (m, lo, hi))),
        f"{nm:8s} spec (med,q05,q95)=({m},{lo},{hi})  got "
        f"({got[0]:.3f},{got[1]:.3f},{got[2]:.3f})")
SPECPOS = {"CFR_adj": (0.5255, 0.500, 0.585), "WHO_mult": (2.8, 1.70, 4.80),
           "U_C": (2.6, 0.35, 8.0)}
for nm, (m, lo, hi) in SPECPOS.items():
    v = sorted(dln(lognorm(m, lo, hi)) for _ in range(n))
    got = (v[n // 2], v[int(0.05 * n)], v[int(0.95 * n)])
    rel = max(abs(a - b) / b for a, b in zip(got, (m, lo, hi)))
    chk(rel < 0.02, f"{nm:8s} spec (med,q05,q95)=({m},{lo},{hi})  got "
                    f"({got[0]:.3f},{got[1]:.3f},{got[2]:.3f})")

print("\n" + ("ALL CHECKS PASSED" if ok else "*** SOME CHECKS FAILED ***"))
