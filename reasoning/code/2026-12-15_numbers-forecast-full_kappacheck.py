#!/usr/bin/env python3
"""
2026-11-17 numbers forecast (DRC, Bundibugyo virus disease 2026) -- STEP 1c: KAPPA.

kappa = reported CONFIRMED DEATHS per reported CONFIRMED CASE in the same anchor-aligned (SATURDAY-ending)
weekly block.  Two things are decided here, both from in-repo data only:

 (a) WHICH estimator of kappa to carry into the forecast.  Nine candidates are run
     through a walk-forward, one-block-ahead backtest over every block for which a
     prediction can be made, and the one with the lowest error is used.  This is the same
     procedure as the 2026-11-03 round, re-run on the block that has since closed.

 (b) The COMMUNITY-DEATH SHARE, parsed out of the in-repo INSP national SitRep sentence
     ("... with N community deaths confirmed by post-mortem swab ... and M deaths of
     confirmed cases in treatment centres ..., for K confirmed deaths").  A community
     death confirmed by post-mortem swab is notified as a case and as a death on the same
     day, so the larger that share, the shorter the effective case->death reporting lag.

Reads  : data/processed/DRC_numerical_data_daily.csv
         data/spread-summaries/spread_summary.json
Writes : reasoning/code/2026-12-15_numbers-forecast-full_kappacheck.json

Run: /usr/bin/python3 -I reasoning/code/2026-12-15_numbers-forecast-full_kappacheck.py
"""
import csv, json, math, os, re
import datetime as dt

ROOT   = "/home/user/Ebola-Forecast-Claude-all-data-Full"
SERIES = os.path.join(ROOT, "data/processed/DRC_numerical_data_daily.csv")
SPREAD = os.path.join(ROOT, "data/spread-summaries/spread_summary.json")
OUT    = os.path.join(ROOT, "reasoning/code/2026-12-15_numbers-forecast-full_kappacheck.json")
ANCHOR = dt.date(2026, 12, 12)
CUTOFF = dt.date(2026, 12, 15)

C, D = {}, {}
for r in csv.DictReader(open(SERIES)):
    if r["nom"] != "DRC":
        continue
    d = dt.date.fromisoformat(r["date"])
    if d > CUTOFF:
        continue
    if r["national_cumulative_confirmed_cases"]:
        C[d] = int(r["national_cumulative_confirmed_cases"])
    if r["national_cumulative_confirmed_deaths"]:
        D[d] = int(r["national_cumulative_confirmed_deaths"])

BLOCKS = []
for i in range(28, -1, -1):
    e = ANCHOR - dt.timedelta(days=7 * i); s = e - dt.timedelta(days=7)
    if s in C and e in C and s in D and e in D:
        cc, dd = C[e] - C[s], D[e] - D[s]
        if cc > 0:
            BLOCKS.append({"end": e.isoformat(), "cases": cc, "deaths": dd,
                           "kappa": dd / cc})
K = [b["kappa"] for b in BLOCKS]

# --------------------------------------------------------------- nine estimators
def est_last(k):            return k[-1]
def est_mean2(k):           return sum(k[-2:]) / 2
def est_mean3(k):           return sum(k[-3:]) / 3
def est_mean4(k):           return sum(k[-4:]) / 4
def est_mean6(k):           return sum(k[-6:]) / 6
def est_mean8(k):           return sum(k[-8:]) / min(8, len(k))
def est_all(k):             return sum(k) / len(k)
def est_ewma(k, a=0.35):
    v = k[0]
    for x in k[1:]:
        v = a * x + (1 - a) * v
    return v
def est_published_hedge(k):
    """Halfway between the latest block and the trailing six-block mean: the estimator
    carried by the 2026-10-13 .. 2026-11-03 rounds.  Kept in the field so this round's
    choice is comparable with the previous rounds' choice."""
    return 0.5 * k[-1] + 0.5 * (sum(k[-6:]) / min(6, len(k)))
def est_pooled6(k, b=BLOCKS):
    """Deaths/cases POOLED over the last six blocks (a weighted, not a simple, mean --
    the big weeks count more).  Not a function of k alone."""
    sel = b[-6:]
    return sum(x["deaths"] for x in sel) / sum(x["cases"] for x in sel)

EST = {"last": est_last, "mean2": est_mean2, "mean3": est_mean3, "mean4": est_mean4,
       "mean6": est_mean6, "mean8": est_mean8, "all": est_all, "ewma35": est_ewma,
       "published_hedge": est_published_hedge, "pooled6": est_pooled6}

MIN_HISTORY = 6          # need at least six closed blocks before a prediction is scored
res = {}
for name, f in EST.items():
    errs = []
    for t in range(MIN_HISTORY, len(K)):
        hist_k, hist_b = K[:t], BLOCKS[:t]
        pred = f(hist_k, hist_b) if name == "pooled6" else f(hist_k)
        errs.append(math.log(K[t] / pred))
    res[name] = {
        "n_tests": len(errs),
        "rms_log_error": math.sqrt(sum(e * e for e in errs) / len(errs)),
        "mean_abs_log_error": sum(abs(e) for e in errs) / len(errs),
        "mean_log_error": sum(errs) / len(errs),
        "value_now": (f(K, BLOCKS) if name == "pooled6" else f(K)),
    }

BEST_RMS = min(res, key=lambda n: res[n]["rms_log_error"])
BEST_MAE = min(res, key=lambda n: res[n]["mean_abs_log_error"])

# --- dispersion of kappa one block ahead, for the simulation's kappa noise ----------
one_ahead = [math.log(K[t] / K[t - 1]) for t in range(1, len(K))]
sd_one_ahead = math.sqrt(sum(x * x for x in one_ahead) / len(one_ahead))
sd_level = math.sqrt(sum((math.log(x) - sum(math.log(y) for y in K[-8:]) / 8) ** 2
                         for x in K[-8:]) / 8)

# ------------------------------------- community-death share, from the INSP narrative
RE_CD = re.compile(r"reporting day of (\d{1,2}) (\w+) 2026 records \d+ new confirmed cases?"
                   r"[^.;]{0,200}?with ([\w\s-]+?) community deaths confirmed by post-mortem "
                   r"swab[^.;]{0,160}?and ([\w\s-]+?) deaths? of confirmed cases in "
                   r"treatment centres?")
WORD = {"one":1,"two":2,"three":3,"four":4,"five":5,"six":6,"seven":7,"eight":8,
        "nine":9,"ten":10,"eleven":11,"twelve":12}
MON = {m: i + 1 for i, m in enumerate(
    ["January","February","March","April","May","June","July","August","September",
     "October","November","December"])}
def num(tok):
    tok = tok.strip().lower()
    if tok.isdigit():
        return int(tok)
    return WORD.get(tok)

# INSP changed the wording of the national sentence at the start of November 2026, to
# "... together with 34 confirmed deaths (18 community deaths confirmed by post-mortem
#  swab, ... and 16 deaths of confirmed cases in treatment centres, ...)".  RE_CD2 reads
# that form; without it the anchor week would contribute a single day.
RE_CD2 = re.compile(r"reporting day of (\d{1,2}) (\w+) 2026 records \d+ new confirmed cases?"
                    r"[^;]{0,300}?together with ([\w\s-]+?) confirmed deaths \(([\w\s-]+?) "
                    r"community deaths confirmed by post-mortem swab[^;]{0,200}?and "
                    r"([\w\s-]+?) deaths?(?: of confirmed cases)? in treatment centres?")

# INSP changed the wording AGAIN from 10 November 2026, to the dash form
# "... records 72 new confirmed cases and 46 confirmed deaths nationally - 30 community
#  deaths and 16 deaths in treatment centres - notified in four of the eight affected
#  provinces ...", in which "together with" is gone and "confirmed by post-mortem swab"
# is sometimes dropped.  RE_CD3 reads that form.  Without it five of the anchor week's
# seven days would be lost and the community share would be measured on two days.
RE_CD3 = re.compile(r"reporting day of (\d{1,2}) (\w+) 2026 records \d+ new confirmed "
                    r"cases? and ([\w\s-]+?) confirmed deaths(?: nationally)? - "
                    r"([\w\s-]+?) community deaths(?: confirmed by post-mortem swab)? "
                    r"and ([\w\s-]+?) deaths? in treatment centres?")

# INSP changed the wording AGAIN from 17 November 2026, to the PARENTHETICAL form
# "... records 109 new confirmed cases and 48 confirmed deaths (34 community deaths and
#  14 in treatment centres) in four provinces - Nord-Kivu (71), Ituri (35) ...", in which
# the dash separators are gone, "confirmed by post-mortem swab" is dropped and the
# treatment-centre figure is not followed by the word "deaths".  RE_CD4 reads that form.
# Without it only 14-16 November would parse and the anchor week's community share would
# be measured on three days out of seven -- and, as it happens, would read 0.520 instead
# of the 0.635 the full week gives, i.e. the missing pattern would have inverted the
# direction of the single indicator that sets the case->death lag weights.
RE_CD4 = re.compile(r"reporting day of (\d{1,2}) (\w+) 2026 records \d+ new confirmed "
                    r"cases? and ([\w\s-]+?) confirmed deaths \(([\w\s-]+?) community "
                    r"deaths(?: confirmed by post-mortem swab)? and ([\w\s-]+?) "
                    r"(?:deaths? )?in treatment centres?\)")

cd = {}
for rec in json.load(open(SPREAD)):
    for s in re.split(r"(?<=[.;])\s+", rec.get("spread_description") or ""):
        m = RE_CD.search(s)
        if m and MON.get(m.group(2)):
            a, b = num(m.group(3)), num(m.group(4))
            if a is not None and b is not None:
                cd[dt.date(2026, MON[m.group(2)], int(m.group(1)))] = {"community": a,
                                                                       "centre": b}
        m = RE_CD2.search(s)
        if m and MON.get(m.group(2)):
            a, b = num(m.group(4)), num(m.group(5))
            if a is not None and b is not None:
                cd[dt.date(2026, MON[m.group(2)], int(m.group(1)))] = {"community": a,
                                                                       "centre": b}
        m = RE_CD3.search(s)
        if m and MON.get(m.group(2)):
            a, b = num(m.group(4)), num(m.group(5))
            if a is not None and b is not None:
                cd[dt.date(2026, MON[m.group(2)], int(m.group(1)))] = {"community": a,
                                                                       "centre": b}
        m = RE_CD4.search(s)
        if m and MON.get(m.group(2)):
            a, b, tot = num(m.group(4)), num(m.group(5)), num(m.group(3))
            if a is not None and b is not None:
                cd[dt.date(2026, MON[m.group(2)], int(m.group(1)))] = {"community": a,
                                                                       "centre": b,
                                                                       "narrative_total": tot}

CD_WEEKS = []
for i in range(5, -1, -1):
    e = ANCHOR - dt.timedelta(days=7 * i); s = e - dt.timedelta(days=6)
    ds = [d for d in cd if s <= d <= e]
    if ds:
        com = sum(cd[d]["community"] for d in ds); cen = sum(cd[d]["centre"] for d in ds)
        CD_WEEKS.append({"week_ending": e.isoformat(), "days": len(ds), "community": com,
                         "centre": cen, "community_share": com / (com + cen) if com + cen else None})

json.dump({"generated_by": os.path.basename(__file__),
           "blocks": BLOCKS, "estimators": res,
           "best_by_rms": BEST_RMS, "best_by_mae": BEST_MAE,
           "sd_log_one_block_ahead": sd_one_ahead, "sd_log_level_last8": sd_level,
           "community_death_daily": {d.isoformat(): v for d, v in sorted(cd.items())
                                     if d >= ANCHOR - dt.timedelta(days=41)},
           "community_death_weeks": CD_WEEKS,
           "summary": res}, open(OUT, "w"), indent=1)

print("weekly blocks (end, cases, deaths, kappa) -- last 12:")
for b in BLOCKS[-12:]:
    print("   %s %5d %5d  %.4f" % (b["end"], b["cases"], b["deaths"], b["kappa"]))
print("\nkappa estimators (walk-forward, one block ahead, n tests = %d):" % res["last"]["n_tests"])
for n in sorted(res, key=lambda x: res[x]["rms_log_error"]):
    v = res[n]
    print("   %-16s rms %.4f  mae %.4f  bias %+.4f   value_now %.4f"
          % (n, v["rms_log_error"], v["mean_abs_log_error"], v["mean_log_error"], v["value_now"]))
print("\nbest by rms:", BEST_RMS, " best by mae:", BEST_MAE)
print("sd log one-block-ahead %.4f ; sd log level last 8 %.4f" % (sd_one_ahead, sd_level))
print("\ncommunity-death share by week:")
for w in CD_WEEKS:
    print("   %s days %d community %3d centre %3d share %.3f"
          % (w["week_ending"], w["days"], w["community"], w["centre"], w["community_share"]))
print("\nwrote", OUT)
