#!/usr/bin/env python3
"""Self-check on the five written CSVs for 2026-12-22."""
import csv, json, math, os, datetime as dt

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
CODE = os.path.join(ROOT, "reasoning", "code")
TAG  = "2026-12-22_all-forecast-full"
FR   = json.load(open(os.path.join(CODE, TAG + "_frame.json")))
FD, AD = FR["forecast_date"], FR["anchor_date"]
HZ, DFA, CWE = FR["horizon_dates"], FR["days_from_anchor"], FR["current_week_ending"]
ANCH = {"cases": FR["anchor_cases"], "deaths": FR["anchor_deaths"]}

QL = ["lo90","lo80","lo70","lo60","lo50","lo40","lo30","lo20","lo10","median",
      "hi10","hi20","hi30","hi40","hi50","hi60","hi70","hi80","hi90"]
NB = ["Angola","Burundi","Central African Republic","Republic of the Congo","Rwanda",
      "South Sudan","Tanzania","Uganda","Zambia"]

ok, fail = 0, []
def chk(c, msg):
    global ok
    if c: ok += 1
    else: fail.append(msg)

def load(sub):
    p = os.path.join(ROOT, "forecasts/all", sub, FD + "_full.csv")
    with open(p) as f:
        rd = csv.DictReader(f)
        return rd.fieldnames, list(rd)

# ------------------------------------------------------------------ 3.1 Numbers
hdr, rows = load("numbers")
chk(hdr == ["forecast_date","anchor_date","days_from_anchor","country","metric","type",
            "horizon","horizon_date"] + QL, "numbers header")
chk(len(rows) == 16, "numbers row count %d" % len(rows))
num = {}
for r in rows:
    chk(r["forecast_date"] == FD and r["anchor_date"] == AD and r["country"] == "DRC",
        "numbers frame " + str(r))
    k = int(r["horizon"]); chk(int(r["days_from_anchor"]) == DFA[k-1], "numbers dfa")
    chk(r["horizon_date"] == HZ[k-1], "numbers horizon_date")
    q = [int(r[c]) for c in QL]
    chk(all(q[i] <= q[i+1] for i in range(18)), "numbers ordering " + str(r))
    chk(all(v >= 0 for v in q), "numbers non-negative")
    num[(r["metric"], r["type"], k)] = q
for m in ("cases","deaths"):
    a = ANCH[m]
    chk(num[(m,"cumulative",1)] == [a + v for v in num[(m,"new",1)]],
        "+1 cumulative == anchor + +1 new (%s)" % m)
    for k in range(1,5):
        chk(all(v >= a for v in num[(m,"cumulative",k)]), "cumulative >= anchor (%s +%d)" % (m,k))
    for k in range(2,5):
        chk(all(c >= p for c, p in zip(num[(m,"cumulative",k)], num[(m,"cumulative",k-1)])),
            "cumulative non-decreasing (%s +%d)" % (m,k))

# ------------------------------------------------------------------ 3.2 Turning points
hdr, rows = load("turning_points")
chk(hdr == ["forecast_date","anchor_date","days_from_anchor","country","metric","event",
            "horizon","horizon_date","probability"], "tp header")
chk(len(rows) == 40, "tp row count %d" % len(rows))
tp = {}
for r in rows:
    chk(r["forecast_date"] == FD and r["anchor_date"] == AD and r["country"] == "DRC", "tp frame")
    k = int(r["horizon"]); chk(int(r["days_from_anchor"]) == DFA[k-1], "tp dfa")
    chk(r["horizon_date"] == HZ[k-1], "tp horizon_date")
    p = float(r["probability"]); chk(0.0 <= p <= 1.0, "tp range")
    chk(len(r["probability"].split(".")[1]) == 2, "tp 2dp " + r["probability"])
    tp[(r["metric"], r["event"], k)] = p
for m in ("cases","deaths"):
    for k in range(1,5):
        c, a_ = tp[(m,"continued_trend",k)], tp[(m,"any_substantial_change",k)]
        s = tp[(m,"plateau",k)] + tp[(m,"peak_decline",k)] + tp[(m,"reacceleration",k)]
        chk(abs(c + a_ - 1.0) < 1e-9, "tp continued+any=1 (%s +%d): %.2f" % (m,k,c+a_))
        chk(abs(a_ - s) < 1e-9, "tp any=sum of three (%s +%d): %.2f vs %.2f" % (m,k,a_,s))

# ------------------------------------------------------------------ 3.3 Spillover
hdr, rows = load("spread")
chk(hdr == ["forecast_date","anchor_date","days_from_anchor","source_countries",
            "neighbour_country","event","horizon","horizon_date","probability"], "spread header")
chk(len(rows) == 80, "spread row count %d" % len(rows))
sp = {}
for r in rows:
    chk(r["forecast_date"] == FD and r["anchor_date"] == AD and r["source_countries"] == "DRC",
        "spread frame")
    k = int(r["horizon"]); chk(int(r["days_from_anchor"]) == DFA[k-1], "spread dfa")
    chk(r["horizon_date"] == HZ[k-1], "spread horizon_date")
    chk(len(r["probability"].split(".")[1]) == 3, "spread 3dp")
    sp[(r["neighbour_country"], r["event"], k)] = float(r["probability"])
chk(sorted({r["neighbour_country"] for r in rows}) == sorted(NB + ["ANY_NEIGHBOUR"]),
    "spread neighbour set")
chk("DRC" not in {r["neighbour_country"] for r in rows}, "DRC never a neighbour row")
for nb in NB + ["ANY_NEIGHBOUR"]:
    for ev in ("imported_case","local_transmission"):
        v = [sp[(nb,ev,k)] for k in range(1,5)]
        chk(all(v[i] <= v[i+1] for i in range(3)), "spread non-decreasing %s %s" % (nb,ev))
        chk(all(0.0 <= x <= 1.0 for x in v), "spread range")
    for k in range(1,5):
        chk(sp[(nb,"local_transmission",k)] <= sp[(nb,"imported_case",k)],
            "local <= imported %s +%d" % (nb,k))
for ev in ("imported_case","local_transmission"):
    for k in range(1,5):
        mx = max(sp[(nb,ev,k)] for nb in NB)
        sm = min(1.0, round(sum(sp[(nb,ev,k)] for nb in NB), 10))
        a_ = sp[("ANY_NEIGHBOUR",ev,k)]
        chk(mx <= a_ + 1e-12 <= sm + 1e-12, "ANY bounds %s +%d: %.3f <= %.3f <= %.3f" % (ev,k,mx,a_,sm))

# ------------------------------------------------------------------ 3.4 Underreporting
hdr, rows = load("underreporting")
chk(hdr == ["forecast_date","anchor_date","country","metric","quantity"] + QL, "ur header")
chk(len(rows) == 6, "ur row count %d" % len(rows))
ur = {}
for r in rows:
    chk(r["forecast_date"] == FD and r["anchor_date"] == AD and r["country"] == "DRC", "ur frame")
    q = [float(r[c]) for c in QL]
    chk(all(q[i] <= q[i+1] + 1e-12 for i in range(18)), "ur ordering " + r["quantity"] + r["metric"])
    ur[(r["metric"], r["quantity"])] = q
    if r["quantity"] in ("reporting_rate","underreporting_rate"):
        chk(all(len(r[c].split(".")[1]) == 3 for c in QL), "ur 3dp")
    else:
        chk(all(len(r[c].split(".")[1]) == 2 for c in QL), "ur factor 2dp")
for m in ("cases","deaths"):
    rr = ur[(m,"reporting_rate")]
    chk(all(0.0 < v <= 1.0 for v in rr), "reporting_rate in (0,1]")
    for i in range(19):
        chk(abs(ur[(m,"underreporting_rate")][i] - (1.0 - rr[18-i])) < 1.5e-3,
            "ur rate transform %s %d" % (m,i))
        chk(abs(ur[(m,"underreporting_factor")][i] - 1.0 / rr[18-i]) < 1.5e-2,
            "ur factor transform %s %d" % (m,i))

# ------------------------------------------------------------------ 3.5 Late reporting
hdr, rows = load("future_underreporting")
chk(hdr == ["forecast_date","anchor_date","current_week_ending","country","metric","quantity",
            "horizon","horizon_week_ending"] + QL, "lr header")
chk(len(rows) == 18, "lr row count %d" % len(rows))
lr = {}
for r in rows:
    chk(r["forecast_date"] == FD and r["anchor_date"] == AD and r["country"] == "DRC", "lr frame")
    chk(r["current_week_ending"] == CWE, "lr current_week_ending")
    q = [float(r[c]) for c in QL]
    chk(all(q[i] <= q[i+1] + 1e-12 for i in range(18)), "lr ordering " + str(r["quantity"]))
    chk(all(0.0 <= v <= 1.0 for v in q), "lr fractions in [0,1]")
    chk(all(len(r[c].split(".")[1]) == 3 for c in QL), "lr 3dp")
    if r["quantity"] == "unreported_this_week":
        chk(r["horizon"] == "0" and r["horizon_week_ending"] == CWE, "lr h0")
    else:
        k = int(r["horizon"]); chk(r["horizon_week_ending"] == HZ[k-1], "lr horizon_week_ending")
    lr[(r["metric"], r["quantity"], r["horizon"])] = q
for m in ("cases","deaths"):
    u0 = lr[(m,"unreported_this_week","0")]
    prev = u0
    for k in range(1,5):
        s = lr[(m,"still_unreported_fraction","+%d" % k)]
        chk(all(a <= b + 1e-12 for a, b in zip(s, prev)), "still non-increasing %s +%d" % (m,k))
        chk(all(a <= b + 1e-12 for a, b in zip(s, u0)), "still <= u0 %s +%d" % (m,k))
        prev = s

# ------------------------------------------------------------------ Step-4 relationships
SIM = json.load(open(os.path.join(CODE, TAG + "_sim.json")))
UND = json.load(open(os.path.join(CODE, TAG + "_underreporting.json")))
SPR = json.load(open(os.path.join(CODE, TAG + "_spread.json")))

chk(SIM["params"]["ASCERT_DRIFT_MEAN_DAY"] == 0.0, "stable ascertainment assumed")
chk(abs(UND["posterior"]["ratio_rD_over_rC"] - UND["posterior"]["cfr_rep_over_cfr_true"]) < 0.02,
    "r_D/r_C == CFR_rep/CFR_true")
chk(abs(SPR["base"]["anchor_week_cases"] - FR["weeks"][-1]["cases"]) < 1e-9,
    "spillover uses the same anchor week count as Numbers")
chk(SIM["frame"]["anchor_date"] == AD, "Numbers simulation uses the frame anchor")
chk(SPR["base"]["anchor"] == AD if "anchor" in SPR["base"] else True, "spillover anchor")
# the five CSVs must carry no value outside its declared precision, and the late-reporting
# median identity gap is reported rather than enforced
chk(abs(UND["median_identity_gap"]["cases"]) < 0.05 and abs(UND["median_identity_gap"]["deaths"]) < 0.05,
    "late-reporting median identity gap small (quantiles of scenarios, not of an identity)")
chk(UND["anchor"]["date"] == AD and UND["anchor"]["current_week_ending"] == CWE,
    "underreporting / late reporting use the frame anchor and current_week_ending")
EXT = json.load(open(os.path.join(CODE, TAG + "_externals.json")))
chk(all(a["cases_match"] and a["deaths_match"] for a in EXT["ecdc_national_checks"].values()),
    "every external ECDC snapshot reproduces the in-repo national series")
chk(abs(sum(EXT["province_shares_blended"].values()) - 1.0) < 1e-9, "blended province shares sum to 1")
chk(abs(SPR["allocation"]["province_share"]["North Kivu"]
        - EXT["province_shares_blended"]["Nord-Kivu"]
          / sum(max(EXT["province_shares_blended"][e], 0.002) for e in
                ("Nord-Kivu","Ituri","Haut-Uele","Tshopo")) * 1.0) < 0.05,
    "spillover province split is the same measured split as the Numbers ratio")
# -- this round's additions ---------------------------------------------------------
PA = FR["post_anchor_obs"]
chk(PA["date"] == "2026-12-19" and PA["new_cases"] == 71 and PA["new_deaths"] == 43,
    "the 2026-12-19 post-anchor increment is read from the in-repo pipeline metadata")
chk(SIM["frame"]["post_anchor_obs"]["new_cases"] == PA["new_cases"],
    "Numbers conditions on the same post-anchor increment")
chk(tuple(SIM["params"]["HOLIDAY_WINDOWS"]) == (0, 1),
    "the end-of-year notification gap is priced into the windows containing 25 Dec and 1 Jan")
chk(tuple(SIM["params"]["MOBILITY_WINDOWS_CASES"]) == (2, 3),
    "the end-of-year mobility uplift reaches CONFIRMED cases only at +3 and +4")
chk(abs(UND["holiday_delay"]["p"] - SIM["params"]["P_HOLIDAY"]) < 1e-9,
    "late reporting and Numbers use ONE end-of-year probability")
chk(abs(UND["community_split_anchor_week"]["share"] - UND["params_underreporting"]["COMM_SHARE_DATUM"]) < 1e-9,
    "the underreporting community-share datum is the measured anchor-week split")
chk(abs((1.0 - UND["community_split_anchor_week"]["share"])
        - UND["params_late"]["DEATHS"]["fast"]["share_mean"]) < 0.01,
    "the late-reporting deaths fast share is the measured facility share of the same week")
chk(sum(b for _, b in UND["community_split_anchor_week"]["daily"])
    in (FR["weeks"][-1]["deaths"], FR["weeks"][-1]["deaths"] - 1, FR["weeks"][-1]["deaths"] + 1),
    "INSP daily death splits reconcile with the anchor week of the series to within one death")
chk(abs(SIM["ratio"]["rho_mix_implied"] - EXT["mix_implied_death_case_ratio"]) < 1e-9,
    "Numbers rho_bar uses the externals province-mix ratio")
chk(abs(SIM["ratio"]["rho_drift_from_mix_log_per_wk"]
        - EXT["mix_shift_log_per_week"] * SIM["params"]["RHO_DRIFT_MIX_DAMPING"]) < 1e-9,
    "Numbers rho drift derived from the province-mix shift")
for k in range(4):
    b = UND["cohort_true_reported_by_k"]["cases"][k]
    chk(0.0 < b < UND["reporting_rate_quantiles"]["cases"][9] + 1e-9,
        "cohort bridge cases +%d below the all-time rate" % (k+1))
    b = UND["cohort_true_reported_by_k"]["deaths"][k]
    chk(0.0 < b < UND["reporting_rate_quantiles"]["deaths"][9] + 1e-9,
        "cohort bridge deaths +%d below the all-time rate" % (k+1))
chk(max(max(v) for v in UND["path_identity_residuals"].values()) < 1e-10,
    "late-reporting identities exact on every scenario")

# shared-frame identity across every CSV that carries the columns
seen = []
for sub in ("numbers","turning_points","spread","underreporting","future_underreporting"):
    _, rs = load(sub)
    for r in rs:
        seen.append((r["forecast_date"], r["anchor_date"]))
chk(len(set(seen)) == 1 and set(seen) == {(FD, AD)}, "shared frame identical across CSVs")
for sub in ("numbers","turning_points","spread"):
    _, rs = load(sub)
    chk(all(int(r["days_from_anchor"]) == DFA[int(r["horizon"])-1] and
            r["horizon_date"] == HZ[int(r["horizon"])-1] for r in rs),
        "days_from_anchor / horizon_date identical in " + sub)

print("%d CHECKS PASSED, %d FAILED" % (ok, len(fail)))
for f in fail:
    print("  FAIL:", f)
json.dump({"passed": ok, "failed": fail}, open(os.path.join(CODE, TAG + "_validate.json"), "w"), indent=1)
