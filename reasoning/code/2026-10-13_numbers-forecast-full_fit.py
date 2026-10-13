#!/usr/bin/env python3
"""
2026-10-13 numbers forecast (DRC, reported CONFIRMED cases/deaths) -- FIT STAGE.

Reads ONLY in-repo files.  Derives:
  * the anchor (date + cumulative confirmed cases/deaths) from data/processed/DRC_numerical_data_daily.csv
  * the four Sunday horizons strictly after forecast_date, and days_from_anchor
  * daily new confirmed cases/deaths, including the two CSV gap days (2026-10-07, 2026-10-08)
    recovered from the INSP SitRep narrative held in data/spread-summaries/spread_summary.json
  * anchor-aligned weekly blocks for cases and deaths
  * provincial daily splits (from the same narrative) and provincial weekly blocks
  * national daily laboratory denominators (samples analysed / positives) from data/npi-summaries/npi_summary.json
  * the community post-mortem share of confirmed deaths
  * a score of every past round in forecasts/numbers/ against what has since been observed
and writes the frame JSON that the model consumes.

NOTHING in this file is a forecast value; it is all measurement.
"""
import csv, json, re, os, math, datetime as dt
from collections import OrderedDict

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
SERIES = os.path.join(ROOT, "data/processed/DRC_numerical_data_daily.csv")
SPREAD = os.path.join(ROOT, "data/spread-summaries/spread_summary.json")
NPI    = os.path.join(ROOT, "data/npi-summaries/npi_summary.json")
CTX    = os.path.join(ROOT, "data/context-summaries/context_summary.json")
OUT    = os.path.join(ROOT, "reasoning/code/2026-10-13_numbers-forecast-full_frame.json")

FORECAST_DATE = dt.date(2026, 10, 13)
CUTOFF        = dt.date(2026, 10, 13)   # information cutoff = pipeline issue time (UTC date)
D = dt.date.fromisoformat

# ---------------------------------------------------------------- 1. series
def read_series():
    cases, deaths = OrderedDict(), OrderedDict()
    with open(SERIES) as f:
        for r in csv.DictReader(f):
            d = D(r["date"])
            if r["national_cumulative_confirmed_cases"].strip():
                cases[d] = int(r["national_cumulative_confirmed_cases"])
            if r["national_cumulative_confirmed_deaths"].strip():
                deaths[d] = int(r["national_cumulative_confirmed_deaths"])
    return cases, deaths

cases, deaths = read_series()
obs_dates = sorted(set(cases) | set(deaths))
anchor_date = max(d for d in obs_dates if d <= CUTOFF)
anchor_cases, anchor_deaths = cases[anchor_date], deaths[anchor_date]

# ---------------------------------------------------------------- 2. horizons
def sundays_after(d, n):
    out, x = [], d + dt.timedelta(days=1)
    while len(out) < n:
        if x.weekday() == 6:
            out.append(x)
        x += dt.timedelta(days=1)
    return out

horizon_dates = sundays_after(FORECAST_DATE, 4)
days_from_anchor = [(h - anchor_date).days for h in horizon_dates]
block_days = [days_from_anchor[0]] + [7, 7, 7]

# ---------------------------------------------------------------- 3. SitRep narrative: daily national + provincial
spread = json.load(open(SPREAD))
nat = [e for e in spread if e.get("location") == "DRC" and e.get("country") in (None, "DRC")]
narr = max((e["spread_description"] for e in nat), key=len)

MONTH = {"May":5,"June":6,"July":7,"August":8,"September":9,"October":10}
PROVNAME = {"Ituri":"Ituri","North Kivu":"North Kivu","Nord-Kivu":"North Kivu",
            "Haut-Uele":"Haut-Uele","Haut-Uélé":"Haut-Uele","Tshopo":"Tshopo",
            "Bas-Uele":"Bas-Uele","Bas-Uélé":"Bas-Uele","South Kivu":"South Kivu",
            "Sud-Ubangi":"Sud Ubangi","Sud Ubangi":"Sud Ubangi"}
PROV_RE = r"(" + "|".join(sorted((re.escape(k) for k in PROVNAME), key=len, reverse=True)) + r")\s*\(?(\d+)\)?"

# split the narrative into per-SitRep chunks keyed by their reporting day
chunks = re.split(r"(?=INSP's situation report N°\d+ for the reporting day of )", narr)
sitreps = {}            # date -> {cum_cases, cum_deaths, new_cases, prov:{}}
for ch in chunks:
    m = re.match(r"INSP's situation report N°(\d+) for the reporting day of (\d{1,2}) (\w+) 2026", ch)
    if not m:
        continue
    day = dt.date(2026, MONTH[m.group(3)], int(m.group(2)))
    rec = {"sitrep": int(m.group(1))}
    mc = re.search(r"(?:national cumulative total to|cumulative total to|country reaches|country to|"
                   r"Democratic Republic of the Congo reaches|DRC cumulative total to)\s+"
                   r"([\d,\s]+?)\s+(?:cumulative\s+)?confirmed cases(?: including)?\s+and\s+"
                   r"([\d,\s]+?)\s+confirmed deaths", ch)
    if mc:
        rec["cum_cases"]  = int(mc.group(1).replace(",", "").replace(" ", ""))
        rec["cum_deaths"] = int(mc.group(2).replace(",", "").replace(" ", ""))
    mn = re.search(r"records\s+(\d+)\s+new confirmed cases", ch)
    if mn:
        rec["new_cases_day"] = int(mn.group(1))
    # Provincial split of the day's new confirmations.  The provinces are listed as "Name (n)"
    # in the lead segment, before the narrative moves on to the deaths ("alongside", "plus",
    # "together with") or to the cumulative ("taking", "reaches").  A split is kept only when it
    # sums exactly to the day's reported new-case count.
    head = re.split(r"\b(?:alongside|plus|together with|taking the|taking it|reaches|[Cc]umulative totals reach|while \d+ patients)\b", ch)[0]
    prov = {}
    for pm in re.finditer(PROV_RE, head):
        nm = PROVNAME[pm.group(1)]
        prov[nm] = prov.get(nm, 0) + int(pm.group(2))
    if prov and (rec.get("new_cases_day") is None or sum(prov.values()) == rec["new_cases_day"]):
        rec["prov"] = prov
        rec["prov_sum_ok"] = (rec.get("new_cases_day") is not None)
    sitreps[day] = rec

# ---------------------------------------------------------------- 4. gap filling
# 2026-10-07 and 2026-10-08 are blank in the CSV but carried by the SitRep narrative (n°146, n°147).
gap_filled = {}
for d in (dt.date(2026,10,7), dt.date(2026,10,8)):
    if d not in cases and d in sitreps and "cum_cases" in sitreps[d]:
        cases[d]  = sitreps[d]["cum_cases"]
        deaths[d] = sitreps[d]["cum_deaths"]
        gap_filled[str(d)] = [cases[d], deaths[d]]

# 2026-10-03: NO SitRep was published that day (n°141 covers 2 Oct, n°143 covers 4 Oct).
# n°143 states 59 new confirmed cases and 23+11 = 34 confirmed deaths FOR 4 October, while the
# cumulative moved 8,442 -> 8,603 (+161) and 4,080 -> 4,148 (+68) over the two days, so the
# 3 October day is 161-59 = 102 cases and 68-34 = 34 deaths.  IMPUTE_1003 selects the convention.
IMPUTE_1003 = "sitrep"      # 'sitrep' | 'even'
c0, c1 = cases[dt.date(2026,10,2)], cases[dt.date(2026,10,4)]
d0, d1 = deaths[dt.date(2026,10,2)], deaths[dt.date(2026,10,4)]
if IMPUTE_1003 == "sitrep":
    imp_c, imp_d = c1 - 59, d1 - 34
else:
    imp_c, imp_d = (c0 + c1) / 2.0, (d0 + d1) / 2.0
cases_f  = dict(cases);  cases_f[dt.date(2026,10,3)]  = imp_c
deaths_f = dict(deaths); deaths_f[dt.date(2026,10,3)] = imp_d

def cum(series, d):
    return series[d]

def block(series, end, days):
    return cum(series, end) - cum(series, end - dt.timedelta(days=days))

# ---------------------------------------------------------------- 5. weekly blocks aligned on the anchor
weekly = []
for k in range(10, -1, -1):
    end = anchor_date - dt.timedelta(days=7 * k)
    start = end - dt.timedelta(days=7)
    if start not in cases_f or end not in cases_f:
        continue
    weekly.append({
        "end": str(end),
        "cases":  round(block(cases_f, end, 7), 1),
        "deaths": round(block(deaths_f, end, 7), 1),
    })
for i in range(1, len(weekly)):
    weekly[i]["case_ratio"]  = round(weekly[i]["cases"]  / weekly[i-1]["cases"], 4)
    weekly[i]["death_ratio"] = round(weekly[i]["deaths"] / weekly[i-1]["deaths"], 4)
for w in weekly:
    w["kappa"] = round(w["deaths"] / w["cases"], 4)

# multi-day pace blocks that do NOT need the 2026-10-03 imputation
def clean_block(series, end, days):
    s = end - dt.timedelta(days=days)
    if s in series and end in series:
        return series[end] - series[s]
    return None

pace = {}
for n in (7, 14, 21, 28):
    pace[f"cases_{n}d"]   = clean_block(cases,  anchor_date, n)
    pace[f"deaths_{n}d"]  = clean_block(deaths, anchor_date, n)
    pace[f"cases_prev{n}d"]  = clean_block(cases,  anchor_date - dt.timedelta(days=n), n)
    pace[f"deaths_prev{n}d"] = clean_block(deaths, anchor_date - dt.timedelta(days=n), n)

# ---------------------------------------------------------------- 6. log-linear trends on weekly blocks
def loglin(vals):
    n = len(vals)
    xs = list(range(n))
    ys = [math.log(v) for v in vals]
    mx, my = sum(xs)/n, sum(ys)/n
    sxy = sum((x-mx)*(y-my) for x, y in zip(xs, ys))
    sxx = sum((x-mx)**2 for x in xs)
    b = sxy/sxx
    a = my - b*mx
    fit = math.exp(a + b*(n-1))
    resid = [y - (a + b*x) for x, y in zip(xs, ys)]
    sd = math.sqrt(sum(r*r for r in resid)/max(1, n-2))
    return b, fit, sd

trends = {}
for w in (4, 5, 6, 8, 10):
    if len(weekly) >= w:
        bc, fc, sc = loglin([x["cases"]  for x in weekly[-w:]])
        bd, fd, sd_ = loglin([x["deaths"] for x in weekly[-w:]])
        trends[f"last{w}"] = {"cases_r": round(bc,4), "cases_fit": round(fc,1), "cases_resid_sd": round(sc,4),
                              "deaths_r": round(bd,4), "deaths_fit": round(fd,1)}

ratios_c = [math.log(weekly[i]["case_ratio"])  for i in range(1, len(weekly))]
ratios_d = [math.log(weekly[i]["death_ratio"]) for i in range(1, len(weekly))]
def mean(v): return sum(v)/len(v)
def sd(v):
    m = mean(v); return math.sqrt(sum((x-m)**2 for x in v)/max(1, len(v)-1))
def acf1(v):
    m = mean(v); n = len(v)
    num = sum((v[i]-m)*(v[i+1]-m) for i in range(n-1))
    den = sum((x-m)**2 for x in v)
    return num/den if den else 0.0

ratio_stats = {
    "cases_mean_last2": round(mean(ratios_c[-2:]),4), "cases_mean_last3": round(mean(ratios_c[-3:]),4),
    "cases_mean_last4": round(mean(ratios_c[-4:]),4), "cases_mean_last5": round(mean(ratios_c[-5:]),4),
    "cases_mean_last8": round(mean(ratios_c[-8:]),4), "cases_sd_last8": round(sd(ratios_c[-8:]),4),
    "deaths_mean_last2": round(mean(ratios_d[-2:]),4), "deaths_mean_last3": round(mean(ratios_d[-3:]),4),
    "deaths_mean_last5": round(mean(ratios_d[-5:]),4), "deaths_sd_last8": round(sd(ratios_d[-8:]),4),
}
# lag-1 autocorrelation of residuals around the 8-block log-linear trend
if len(weekly) >= 8:
    v = [math.log(x["cases"]) for x in weekly[-8:]]
    b, _, _ = loglin([x["cases"] for x in weekly[-8:]])
    a = mean(v) - b*mean(list(range(8)))
    res_c = [v[i] - (a + b*i) for i in range(8)]
    ratio_stats["cases_resid_acf1_8blk"] = round(acf1(res_c), 4)
    v = [math.log(x["deaths"]) for x in weekly[-8:]]
    b, _, _ = loglin([x["deaths"] for x in weekly[-8:]])
    a = mean(v) - b*mean(list(range(8)))
    res_d = [v[i] - (a + b*i) for i in range(8)]
    ratio_stats["deaths_resid_acf1_8blk"] = round(acf1(res_d), 4)

# ---------------------------------------------------------------- 7. provincial weekly blocks
prov_days = {d: r["prov"] for d, r in sitreps.items() if "prov" in r}
PROVS = ["Ituri", "North Kivu", "Haut-Uele", "Tshopo", "Bas-Uele", "Sud Ubangi", "South Kivu"]
prov_weeks = []
for k in range(4, -1, -1):
    end = anchor_date - dt.timedelta(days=7*k)
    days = [end - dt.timedelta(days=j) for j in range(7)]
    have = [d for d in days if d in prov_days]
    tot = {p: 0 for p in PROVS}
    for d in have:
        for p, v in prov_days[d].items():
            tot[p] = tot.get(p, 0) + v
    prov_weeks.append({"end": str(end), "days_parsed": len(have), "tot": tot,
                       "sum": sum(tot.values())})

# ---------------------------------------------------------------- 8. national laboratory denominators
npi = json.load(open(NPI))
lab = {}
for e in npi:
    for s in re.split(r"(?<=\.)\s+(?=[A-Z])", e["npi_description"]):
        m = re.search(r"on (\d{1,2}) (September|October) 2026,\s*([\d\s]+)\s*new samples were analysed and\s+(\d+)\s+were positive", s)
        if m:
            d = dt.date(2026, MONTH[m.group(2)], int(m.group(1)))
            lab[d] = (int(m.group(3).replace(" ", "")), int(m.group(4)))
lab_weeks = []
for k in range(3, -1, -1):
    end = anchor_date - dt.timedelta(days=7*k)
    days = [end - dt.timedelta(days=j) for j in range(7)]
    have = [d for d in days if d in lab]
    if have:
        n = sum(lab[d][0] for d in have); p = sum(lab[d][1] for d in have)
        lab_weeks.append({"end": str(end), "days": len(have), "samples": n, "positives": p,
                          "samples_per_day": round(n/len(have), 1),
                          "positivity": round(100*p/n, 2)})

# ---------------------------------------------------------------- 9. score every past round
fdir = os.path.join(ROOT, "forecasts/numbers")
QS = ["lo90","lo80","lo70","lo60","lo50","lo40","lo30","lo20","lo10","median",
      "hi10","hi20","hi30","hi40","hi50","hi60","hi70","hi80","hi90"]
QL = [0.05,0.10,0.15,0.20,0.25,0.30,0.35,0.40,0.45,0.50,
      0.55,0.60,0.65,0.70,0.75,0.80,0.85,0.90,0.95]
scored = []
for fn in sorted(os.listdir(fdir)):
    if not fn.endswith(".csv"):
        continue
    with open(os.path.join(fdir, fn)) as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        if r["type"] != "new" or r["country"] != "DRC":
            continue
        hd, ad = D(r["horizon_date"]), D(r["anchor_date"])
        src = cases if r["metric"] == "cases" else deaths
        if ad not in src:
            continue
        nd = int(r["days_from_anchor"]) if r["horizon"] == "+1" else 7
        start = hd - dt.timedelta(days=nd)
        # fully observed?
        if hd in src and start in src:
            obs = src[hd] - src[start]; partial = 0
        else:
            # partial: use the latest observed date inside the block, pro-rate to the block length
            inside = [d for d in src if start < d <= hd]
            if not inside or start not in src:
                continue
            last = max(inside)
            got  = src[last] - src[start]
            got_days = (last - start).days
            if got_days < max(3, nd - 4):
                continue
            obs = got * nd / got_days; partial = 1
        med = float(r["median"])
        have = [(q, l) for q, l in zip(QS, QL) if q in r and r[q].strip() != ""]
        pct = None
        for q, l in have:
            if obs <= float(r[q]):
                pct = l; break
        if pct is None:
            pct = 0.99
        scored.append({"file": fn, "metric": r["metric"], "horizon": r["horizon"],
                       "horizon_date": r["horizon_date"], "observed": round(obs,1),
                       "median": med, "logratio": round(math.log(obs/med), 4),
                       "pct_bucket": pct, "partial": partial,
                       "in50": 1 if float(r["lo50"]) <= obs <= float(r["hi50"]) else 0,
                       "in90": 1 if float(r["lo90"]) <= obs <= float(r["hi90"]) else 0})

summary = {}
for h in ["+1","+2","+3","+4"]:
    sub = [s for s in scored if s["horizon"] == h]
    if sub:
        summary[h] = {"n": len(sub),
                      "cov50": round(sum(s["in50"] for s in sub)/len(sub), 3),
                      "cov90": round(sum(s["in90"] for s in sub)/len(sub), 3),
                      "mean_logratio": round(mean([s["logratio"] for s in sub]), 4),
                      "sd_logratio": round(sd([s["logratio"] for s in sub]), 4)}
recent = [s for s in scored if s["file"] >= "2026-09-01"]
summary["recent_since_0901"] = {"n": len(recent),
                                "cov50": round(sum(s["in50"] for s in recent)/len(recent), 3),
                                "cov90": round(sum(s["in90"] for s in recent)/len(recent), 3),
                                "mean_logratio": round(mean([s["logratio"] for s in recent]), 4)}
last_round = [s for s in scored if s["file"].startswith("2026-10-06")]

# ---------------------------------------------------------------- 10. community post-mortem share of deaths
ctx = json.load(open(CTX))
pm_txt = [e["context_description"] for e in ctx
          if e.get("category") == "community_behavior" and "post-mortem" in e["context_description"]]

# ---------------------------------------------------------------- 11. write the frame
frame = {
    "forecast_date": str(FORECAST_DATE),
    "cutoff": str(CUTOFF),
    "anchor_date": str(anchor_date),
    "anchor_cases": anchor_cases,
    "anchor_deaths": anchor_deaths,
    "anchor_cfr": round(anchor_deaths/anchor_cases, 4),
    "horizon_dates": [str(h) for h in horizon_dates],
    "days_from_anchor": days_from_anchor,
    "block_days": block_days,
    "gap_filled_from_sitrep_narrative": gap_filled,
    "impute_1003": {"convention": IMPUTE_1003, "cum_cases": imp_c, "cum_deaths": imp_d,
                    "day_cases": imp_c - c0, "day_deaths": imp_d - d0},
    "weekly_blocks": weekly,
    "pace": pace,
    "trends": trends,
    "ratio_stats": ratio_stats,
    "prov_weeks": prov_weeks,
    "lab_weeks": lab_weeks,
    "daily_new_last21": {str(d): [cases[d] - cases[p], deaths[d] - deaths[p]]
                         for d, p in ((x, x - dt.timedelta(days=1)) for x in sorted(cases))
                         if d >= anchor_date - dt.timedelta(days=20) and p in cases},
    "prior_scoring": {"by_horizon": summary, "last_round": last_round, "all": scored},
}
with open(OUT, "w") as f:
    json.dump(frame, f, indent=1)

# ---------------------------------------------------------------- report
print(f"anchor {anchor_date}  cases {anchor_cases}  deaths {anchor_deaths}  CFR {anchor_deaths/anchor_cases:.4f}")
print("horizons", [str(h) for h in horizon_dates], "days_from_anchor", days_from_anchor)
print("gap-filled from narrative:", gap_filled)
print("2026-10-03 imputed:", frame["impute_1003"])
print("\nweekly blocks (anchor-aligned, Saturdays):")
for w in weekly:
    print(f"  {w['end']}  cases {w['cases']:>7}  x{w.get('case_ratio','  -  ')}"
          f"   deaths {w['deaths']:>6}  x{w.get('death_ratio','  -  ')}   kappa {w['kappa']}")
print("\npace (no 10-03 imputation needed):")
for k in sorted(pace): print("  ", k, pace[k])
print("\ntrends:")
for k, v in trends.items(): print("  ", k, v)
print("\nratio stats:", json.dumps(ratio_stats))
print("\nprovincial weekly blocks:")
for p in prov_weeks:
    print("  ", p["end"], "days", p["days_parsed"], "sum", p["sum"], p["tot"])
print("\nlab weeks:")
for l in lab_weeks: print("  ", l)
print("\nprior scoring by horizon:")
for k, v in summary.items(): print("  ", k, v)
print("\nlast round (2026-10-06):")
for s in last_round: print("  ", s)
print("\nframe ->", OUT)

# ---------------------------------------------------------------- 8b. provincial laboratory
# denominators for Ituri and North Kivu.  Two narrative forms are parsed; a province-day is kept
# only when the parsed positive count equals that province's SitRep case count for the same day,
# which validates the parse.  Tshopo / Bas-Uele are NOT parsed: the "n of N" narrative form
# collides with contact-tracing figures in those provinces.
plab = {}
for f_, key in ((NPI, "npi_description"), (CTX, "context_description")):
    for e in json.load(open(f_)):
        for s in re.split(r"(?<=\.)\s+(?=[A-Z])", e[key]):
            mm = re.search(r"on (\d{1,2}) (September|October) 2026", s)
            if not mm:
                continue
            dd = dt.date(2026, MONTH[mm.group(2)], int(mm.group(1)))
            for pm in re.finditer(r"([\d\s]+)\s+samples?(?:\s+received and)?\s+analysed\s+in\s+"
                                  r"(Ituri|North Kivu)\s*\((\d+)\s+positive", s):
                plab.setdefault(dd, {})[pm.group(2)] = (int(pm.group(1).replace(" ", "")),
                                                        int(pm.group(3)))
            # elliptical continuation: "... in Ituri (33 positive ...) and 265 in North Kivu (30 positive"
            for pm in re.finditer(r"(\d+)\s+in\s+(Ituri|North Kivu)\s*\((\d+)\s+positive", s):
                plab.setdefault(dd, {}).setdefault(pm.group(2), (int(pm.group(1)), int(pm.group(3))))
            for pm in re.finditer(r"(Ituri|North Kivu)\s+at\s+[\d.]+%\s*\((\d+)\s+of\s+(\d+)\)", s):
                plab.setdefault(dd, {}).setdefault(pm.group(1), (int(pm.group(3)), int(pm.group(2))))

prov_lab_weeks = []
for k in (1, 0):
    end = anchor_date - dt.timedelta(days=7 * k)
    days = [end - dt.timedelta(days=j) for j in range(7)]
    rec = {"end": str(end)}
    for p in ("Ituri", "North Kivu"):
        have = [d for d in days if d in plab and p in plab[d] and d in prov_days and p in prov_days[d]
                and plab[d][p][1] == prov_days[d][p]]
        if have:
            n = sum(plab[d][p][0] for d in have)
            pos = sum(plab[d][p][1] for d in have)
            rec[p] = {"days": len(have), "samples": n, "positives": pos,
                      "samples_per_day": round(n/len(have), 1),
                      "positivity_pct": round(100*pos/n, 2),
                      "cases_per_day": round(pos/len(have), 2),
                      # Chiu & Ndeffo-Mbah ascertainment index: undiagnosed prevalence ~
                      # sqrt(positivity x case rate)
                      "chiu": round(math.sqrt((pos/n) * (pos/len(have))), 4)}
    prov_lab_weeks.append(rec)

# national Chiu index on the same weekly grid
for lw in lab_weeks:
    lw["cases_per_day"] = round(lw["positives"] / lw["days"], 2)
    lw["chiu"] = round(math.sqrt((lw["positivity"]/100.0) * lw["positives"]/lw["days"]), 4)

print("\nprovincial laboratory denominators (parse validated against the SitRep case counts):")
for r_ in prov_lab_weeks:
    print("  ", r_["end"], json.dumps({k: v for k, v in r_.items() if k != "end"}))
if len(prov_lab_weeks) == 2:
    a_, b_ = prov_lab_weeks
    for p in ("Ituri", "North Kivu"):
        if p in a_ and p in b_:
            print(f"   {p}: samples/day {a_[p]['samples_per_day']} -> {b_[p]['samples_per_day']}"
                  f" ({100*(b_[p]['samples_per_day']/a_[p]['samples_per_day']-1):+.1f}%),"
                  f" positivity {a_[p]['positivity_pct']} -> {b_[p]['positivity_pct']}"
                  f" ({b_[p]['positivity_pct']-a_[p]['positivity_pct']:+.2f} pp),"
                  f" cases/day {a_[p]['cases_per_day']} -> {b_[p]['cases_per_day']}"
                  f" ({100*(b_[p]['cases_per_day']/a_[p]['cases_per_day']-1):+.1f}%),"
                  f" Chiu {a_[p]['chiu']} -> {b_[p]['chiu']}"
                  f" ({100*(b_[p]['chiu']/a_[p]['chiu']-1):+.1f}%)")
n0, n1 = lab_weeks[-2], lab_weeks[-1]
print(f"   NATIONAL: samples/day {n0['samples_per_day']} -> {n1['samples_per_day']}"
      f" ({100*(n1['samples_per_day']/n0['samples_per_day']-1):+.1f}%),"
      f" positivity {n0['positivity']} -> {n1['positivity']} ({n1['positivity']-n0['positivity']:+.2f} pp),"
      f" cases/day {n0['cases_per_day']} -> {n1['cases_per_day']}"
      f" ({100*(n1['cases_per_day']/n0['cases_per_day']-1):+.1f}%),"
      f" Chiu {n0['chiu']} -> {n1['chiu']} ({100*(n1['chiu']/n0['chiu']-1):+.1f}%)")

# community post-mortem share of confirmed deaths, last reporting days
pm_share = {}
for e in json.load(open(CTX)):
    if e.get("category") != "community_behavior":
        continue
    for s in re.split(r"(?<=\.)\s+(?=[A-Z])", e["context_description"]):
        # only count a figure that the source itself labels with its own percentage,
        # e.g. "14 of 33 on 8 October (42.4%)"
        for pm in re.finditer(r"(\d+) of (?:the )?(\d+)(?:[^().]{0,60}?)"
                              r"on (\d{1,2}) (September|October)(?: 2026)?\s*\((\d+\.\d+)%\)", s):
            dd = dt.date(2026, MONTH[pm.group(4)], int(pm.group(3)))
            pm_share[str(dd)] = float(pm.group(5))
print("\ncommunity post-mortem share of confirmed deaths (%):",
      json.dumps({k: pm_share[k] for k in sorted(pm_share) if k >= '2026-09-26'}))

frame["prov_lab_weeks"] = prov_lab_weeks
frame["lab_weeks"] = lab_weeks
frame["pm_share"] = pm_share
with open(OUT, "w") as f:
    json.dump(frame, f, indent=1)
