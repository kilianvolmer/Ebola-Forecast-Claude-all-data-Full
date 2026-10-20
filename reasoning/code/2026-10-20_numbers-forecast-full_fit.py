#!/usr/bin/env python3
"""
2026-10-20 numbers forecast (DRC, Bundibugyo 2026) -- STEP 1: FIT / FRAME BUILDER.

Reads ONLY in-repo files.  Produces `..._frame.json`, the single structured object that
the model script consumes.  No forecast value is typed anywhere; every number below is
either read from the repository or computed from repository numbers.

Outputs:
  reasoning/code/2026-10-20_numbers-forecast-full_frame.json
"""
import csv, json, math, re, os, datetime as dt

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
OUT  = os.path.join(ROOT, "reasoning/code/2026-10-20_numbers-forecast-full_frame.json")

FORECAST_DATE = dt.date(2026, 10, 20)      # pipeline runtime contract
CUTOFF        = dt.date(2026, 10, 20)      # information cutoff 2026-10-20T00:00Z

# ----------------------------------------------------------------------------------
# 1. The national series -- the only authority on current-outbreak counts
# ----------------------------------------------------------------------------------
SERIES = os.path.join(ROOT, "data/processed/DRC_numerical_data_daily.csv")

def load_series():
    cases, deaths = {}, {}
    with open(SERIES) as f:
        for r in csv.DictReader(f):
            if r["nom"] != "DRC":
                continue
            d = dt.date.fromisoformat(r["date"])
            if d > CUTOFF:
                continue
            c = r["national_cumulative_confirmed_cases"].strip()
            k = r["national_cumulative_confirmed_deaths"].strip()
            if c:
                cases[d] = int(c)
            if k:
                deaths[d] = int(k)
    return cases, deaths

cases, deaths = load_series()

anchor_date = max(d for d in set(cases) | set(deaths))
anchor_cases = cases[anchor_date]
anchor_deaths = deaths[anchor_date]

# horizons: first four Sundays strictly after forecast_date
hz, d = [], FORECAST_DATE + dt.timedelta(days=1)
while len(hz) < 4:
    if d.weekday() == 6:
        hz.append(d)
    d += dt.timedelta(days=1)
days_from_anchor = [(h - anchor_date).days for h in hz]
block_days = [days_from_anchor[0]] + [7, 7, 7]

# ----------------------------------------------------------------------------------
# 2. Anchor-aligned weekly blocks (anchor_date is a Sunday -> day-of-week balanced)
# ----------------------------------------------------------------------------------
def blocks(series, end, n):
    out = []
    for i in range(n, 0, -1):
        b = end - dt.timedelta(days=7 * i)
        a = end - dt.timedelta(days=7 * (i - 1))
        if b in series and a in series:
            out.append({"end": a.isoformat(), "value": series[a] - series[b],
                        "imputed": False})
        else:
            out.append({"end": a.isoformat(), "value": None, "imputed": True})
    return out

case_blocks  = blocks(cases,  anchor_date, 12)
death_blocks = blocks(deaths, anchor_date, 12)
assert all(b["value"] is not None for b in case_blocks[-10:]), "weekly blocks need no imputation"

# pace comparisons needing no weekly alignment at all
def pace(series, end, ndays):
    a, b, c = end, end - dt.timedelta(days=ndays), end - dt.timedelta(days=2 * ndays)
    if not all(x in series for x in (a, b, c)):
        return None
    recent, prior = series[a] - series[b], series[b] - series[c]
    return {"days": ndays, "recent": recent, "prior": prior,
            "ratio": recent / prior,
            "r_per_week": math.log(recent / prior) / (ndays / 7.0)}

paces = {m: [pace(s, anchor_date, n) for n in (14, 21, 28)]
         for m, s in (("cases", cases), ("deaths", deaths))}

def loglin(vals):
    """log-linear weekly growth rate + fitted level at the last block."""
    y = [math.log(v) for v in vals]
    x = list(range(len(vals)))
    mx, my = sum(x) / len(x), sum(y) / len(y)
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    sxx = sum((a - mx) ** 2 for a in x)
    r = sxy / sxx
    a0 = my - r * mx
    res = [b - (a0 + r * a) for a, b in zip(x, y)]
    sd = math.sqrt(sum(e * e for e in res) / max(1, len(res) - 2))
    return {"r": r, "level_at_last": math.exp(a0 + r * x[-1]), "resid_sd": sd}

cv = [b["value"] for b in case_blocks]
dv = [b["value"] for b in death_blocks]
fits = {"cases":  {f"last{n}": loglin(cv[-n:]) for n in (4, 5, 6, 8, 10)},
        "deaths": {f"last{n}": loglin(dv[-n:]) for n in (4, 5, 6, 8, 10)}}

logratios = {"cases":  [math.log(cv[i] / cv[i - 1]) for i in range(1, len(cv))],
             "deaths": [math.log(dv[i] / dv[i - 1]) for i in range(1, len(dv))]}

# ----------------------------------------------------------------------------------
# 3. Provincial daily splits, parsed from the in-repo INSP SitRep narrative
#    (data/spread-summaries/spread_summary.json, DRC country record)
#    Every parsed day is validated against the CSV daily increment.
# ----------------------------------------------------------------------------------
spread = json.load(open(os.path.join(ROOT, "data/spread-summaries/spread_summary.json")))
drc_rec = [x for x in spread if x.get("location") == "DRC" and x.get("country") == "DRC"][0]
narr = drc_rec["spread_description"]

MONTHS = {m: i + 1 for i, m in enumerate(
    ["January", "February", "March", "April", "May", "June", "July", "August",
     "September", "October", "November", "December"])}
PROV_CANON = {"ituri": "Ituri", "north kivu": "North Kivu", "nord kivu": "North Kivu",
              "haut-uele": "Haut-Uele", "haut-uélé": "Haut-Uele", "tshopo": "Tshopo",
              "bas-uele": "Other", "bas-uélé": "Other",
              "sud-ubangi": "Other", "sud ubangi": "Other",
              "nord-ubangi": "Other", "nord ubangi": "Other",
              "south kivu": "Other", "sud-kivu": "Other"}

chunks = re.split(r"(?=INSP[\u2019']s situation report)", narr)
PROV_RE = re.compile(r"(Ituri|North Kivu|Nord Kivu|Haut-U[e\u00e9]l[e\u00e9]|Tshopo|Bas-U[e\u00e9]l[e\u00e9]|Sud-?[ ]?Ubangi|Nord-?[ ]?Ubangi|South Kivu|Sud-Kivu)\s*\((\d+)\)")
# the province list always precedes the first mention of the day's deaths
CUT_RE = re.compile(r"confirmed deaths (?:in|occurred)|intra-CTE|deaths in (?:Ebola )?treatment centres|further confirmed deaths|alongside \d+ confirmed|plus \d+ confirmed|with \d+ confirmed deaths|together with \d+ confirmed")

prov_daily = {}
for ch in chunks:
    m = re.search(r"reporting day of (\d+) (\w+) 2026", ch)
    if not m:
        continue
    day = dt.date(2026, MONTHS[m.group(2)], int(m.group(1)))
    nm = re.search(r"records ([\d,]+) new confirmed cases", ch)
    if not nm:
        continue
    nat = int(nm.group(1).replace(",", ""))
    cut = CUT_RE.search(ch)
    head = ch[:cut.start()] if cut else ch[:600]
    split = {}
    for pr, n in PROV_RE.findall(head):
        key = PROV_CANON.get(pr.strip().lower())
        if key:
            split[key] = split.get(key, 0) + int(n)
    prov_daily[day.isoformat()] = {"national_narrative": nat, "split": split,
                                   "split_sum": sum(split.values())}

# ---- validate the narrative against the CSV ------------------------------------
# A day is accepted when (a) its provincial split sums exactly to the narrative's own
# national count, and (b) the narrative national counts reconcile with the CSV over the
# shortest run of consecutive narrative days bounded by two dates present in the CSV.
# (b) covers the 7-8 October rows that the CSV leaves blank but the SitRep narrative carries.
csv_dates = sorted(cases)
narr_days = sorted(dt.date.fromisoformat(d) for d in prov_daily)
reconciled = set()
for i, day in enumerate(narr_days):
    prev = day - dt.timedelta(days=1)
    if day in cases and prev in cases:
        if abs(prov_daily[day.isoformat()]["national_narrative"] - (cases[day] - cases[prev])) <= 1:
            reconciled.add(day)
        continue
    # day not directly bracketed: walk back/forward to the nearest CSV dates
    lo = day
    while lo - dt.timedelta(days=1) not in cases and (lo - dt.timedelta(days=1)).isoformat() in prov_daily:
        lo -= dt.timedelta(days=1)
    hi = day
    while hi not in cases and (hi + dt.timedelta(days=1)).isoformat() in prov_daily:
        hi += dt.timedelta(days=1)
    base = lo - dt.timedelta(days=1)
    if base in cases and hi in cases:
        span = [base + dt.timedelta(days=k) for k in range(1, (hi - base).days + 1)]
        if all(d2.isoformat() in prov_daily for d2 in span):
            tot = sum(prov_daily[d2.isoformat()]["national_narrative"] for d2 in span)
            if abs(tot - (cases[hi] - cases[base])) <= 1:
                reconciled.update(span)

prov_ok = {}
for ds, rec in prov_daily.items():
    day = dt.date.fromisoformat(ds)
    prev = day - dt.timedelta(days=1)
    rec["csv_increment"] = (cases[day] - cases[prev]) if (day in cases and prev in cases) else None
    rec["matches_csv"] = day in reconciled
    rec["split_complete"] = bool(rec["split"]) and rec["split_sum"] == rec["national_narrative"]
    if rec["matches_csv"] and rec["split_complete"]:
        prov_ok[ds] = rec["split"]

# provincial weekly blocks = (provincial share of the parsed days of that week)
#                            x (national weekly block from the CSV)
PROVS = ["Ituri", "North Kivu", "Haut-Uele", "Tshopo", "Other"]
prov_blocks = []
for b in case_blocks[-6:]:
    end = dt.date.fromisoformat(b["end"])
    days = [end - dt.timedelta(days=i) for i in range(6, -1, -1)]
    tot = {p: 0 for p in PROVS}
    parsed = 0
    for dd in days:
        s = prov_ok.get(dd.isoformat())
        if s:
            parsed += 1
            for p in PROVS:
                tot[p] += s.get(p, 0)
    ssum = sum(tot.values())
    if parsed >= 5 and ssum > 0:
        prov_blocks.append({"end": b["end"], "national_block": b["value"],
                            "parsed_days": parsed,
                            "shares": {p: tot[p] / ssum for p in PROVS},
                            "components": {p: tot[p] / ssum * b["value"] for p in PROVS}})
    else:
        prov_blocks.append({"end": b["end"], "national_block": b["value"],
                            "parsed_days": parsed, "shares": None, "components": None})

# ----------------------------------------------------------------------------------
# 4. Laboratory denominators (the detection / denominator test)
#    data/context-summaries/context_summary.json -- daily national & provincial
#    "X% on D Month 2026 (p of N samples analysed)" sentences.
# ----------------------------------------------------------------------------------
ctx = json.load(open(os.path.join(ROOT, "data/context-summaries/context_summary.json")))
WORDNUM = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7,
           "eight": 8, "nine": 9, "ten": 10, "eleven": 11, "twelve": 12}

def num(tok):
    tok = tok.replace(" ", "").replace("\xa0", "").replace(" ", "").replace(",", "")
    if tok.isdigit():
        return int(tok)
    return WORDNUM.get(tok.strip().lower())

lab_nat, lab_prov = {}, {}
MONTH_ALT = "|".join(MONTHS)
NAT_RE = re.compile(
    r"(\d+\.?\d*)\s*%\s*(?:on|for)\s*(\d+)\s*(" + MONTH_ALT + r")?\s*(?:2026)?\s*"
    r"\(\s*([A-Za-z0-9,\s\u202f\xa0]+?)\s+of\s+([A-Za-z0-9,\s\u202f\xa0]+?)"
    r"(?:\s+(?:new\s+)?samples[A-Za-z\s]*)?\s*\)")
PROVPOS_RE = re.compile(
    r"(Ituri|North Kivu|Haut-U[e\u00e9]l[e\u00e9]|Tshopo|Bas-U[e\u00e9]l[e\u00e9])\s+"
    r"(?:at|highest at)\s+(\d+\.?\d*)\s*%\s*\(\s*([A-Za-z0-9,\s]+?)\s+of\s+([A-Za-z0-9,\s\u202f\xa0]+?)\s*\)")
PROVPCT_RE = re.compile(
    r"(Ituri|North Kivu|Haut-U[e\u00e9]l[e\u00e9]|Tshopo|Bas-U[e\u00e9]l[e\u00e9])\s+"
    r"(?:at|highest at)\s+(\d+\.?\d*)\s*%(?!\s*\()")
PROV_LAB = {"ituri": "Ituri", "north kivu": "North Kivu", "haut-uele": "Haut-Uele",
            "haut-uélé": "Haut-Uele", "tshopo": "Tshopo",
            "bas-uele": "Bas-Uele", "bas-uélé": "Bas-Uele"}

lab_sentences = []
for x in ctx:
    t = x.get("context_description", "") or ""
    if "positivity" not in t.lower():
        continue
    for s_ in re.split(r"(?<=[.;])\s+", t):
        lab_sentences.append(s_)

for s_ in lab_sentences:
    # national daily: "<pct>% on <day> [Month] [2026] (<pos> of <n> samples ...)"
    for mm in NAT_RE.finditer(s_):
        mo = MONTHS.get(mm.group(3)) if mm.group(3) else None
        if mo is None:
            dm = re.search(r"(" + MONTH_ALT + r")\s*2026", s_)
            mo = MONTHS.get(dm.group(1)) if dm else None
        p, n = num(mm.group(4)), num(mm.group(5))
        if mo and p is not None and n:
            key = dt.date(2026, mo, int(mm.group(2))).isoformat()
            lab_nat.setdefault(key, {"pos": p, "n": n})
    # provincial: attribute each provincial clause to the date marker that precedes it
    marks = [(m2.start(), dt.date(2026, MONTHS[m2.group(2)], int(m2.group(1))).isoformat())
             for m2 in re.finditer(r"(\d+)\s+(" + MONTH_ALT + r")(?:\s+2026)?", s_)]
    def date_for(pos):
        prev = [d for st, d in marks if st <= pos]
        return prev[-1] if prev else (marks[0][1] if marks else None)
    for m2 in PROVPOS_RE.finditer(s_):
        day = date_for(m2.start())
        pp, nn = num(m2.group(3)), num(m2.group(4))
        key = PROV_LAB.get(m2.group(1).strip().lower())
        if day and key and pp is not None and nn:
            lab_prov.setdefault(day, {}).setdefault(key, {"pos": pp, "n": nn})

# complete the provincial denominators where only a percentage was published,
# using that province's confirmed-case count for the day: N = round(cases / pct)
lab_prov_filled = {}
for s_ in lab_sentences:
    marks = [(m2.start(), dt.date(2026, MONTHS[m2.group(2)], int(m2.group(1))).isoformat())
             for m2 in re.finditer(r"(\d+)\s+(" + MONTH_ALT + r")(?:\s+2026)?", s_)]
    if not marks:
        continue
    for m2 in PROVPCT_RE.finditer(s_):
        prev = [d for st, d in marks if st <= m2.start()]
        day = prev[-1] if prev else marks[0][1]
        key = PROV_LAB.get(m2.group(1).strip().lower())
        if not key or key in lab_prov.get(day, {}):
            continue
        sp = prov_ok.get(day)
        f = float(m2.group(2)) / 100.0
        if sp and key in sp and f > 0:
            lab_prov_filled.setdefault(day, {})[key] = {
                "pos": sp[key], "n": int(round(sp[key] / f)), "derived": True}

def lab_week(end_iso, prov=None):
    end = dt.date.fromisoformat(end_iso)
    days = [(end - dt.timedelta(days=i)).isoformat() for i in range(6, -1, -1)]
    pos = n = k = 0
    for ds in days:
        rec = None
        if prov is None:
            rec = lab_nat.get(ds)
        else:
            rec = (lab_prov.get(ds, {}).get(prov)
                   or lab_prov_filled.get(ds, {}).get(prov))
        if rec:
            pos += rec["pos"]; n += rec["n"]; k += 1
    if k == 0 or n == 0:
        return None
    return {"days": k, "pos": pos, "n": n, "positivity": pos / n,
            "cases_per_day": pos / k, "samples_per_day": n / k,
            "chiu": math.sqrt((pos / n) * (pos / k))}

lab_weeks = {"national": {b["end"]: lab_week(b["end"]) for b in case_blocks[-4:]}}
for p in ("Ituri", "North Kivu"):
    lab_weeks[p] = {b["end"]: lab_week(b["end"], p) for b in case_blocks[-4:]}

# ----------------------------------------------------------------------------------
# 5. kappa = confirmed deaths / confirmed cases, weekly
# ----------------------------------------------------------------------------------
kappa_blocks = [{"end": c["end"], "cases": c["value"], "deaths": k["value"],
                 "kappa": k["value"] / c["value"]}
                for c, k in zip(case_blocks, death_blocks) if c["value"] and k["value"]]

# ----------------------------------------------------------------------------------
# 6. Score every past round of this task against what has since been reported
# ----------------------------------------------------------------------------------
def observed_new(a_date, h_date):
    """reported increase over (a_date, h_date]; None if either endpoint missing."""
    if a_date in cases and h_date in cases and a_date in deaths and h_date in deaths:
        return cases[h_date] - cases[a_date], deaths[h_date] - deaths[a_date]
    return None

QL = ["lo90","lo80","lo70","lo60","lo50","lo40","lo30","lo20","lo10","median",
      "hi10","hi20","hi30","hi40","hi50","hi60","hi70","hi80","hi90"]
QP = [5,10,15,20,25,30,35,40,45,50,55,60,65,70,75,80,85,90,95]

def pit(row, obs):
    """PIT of `obs` in the row's quantile ladder; older rounds carry only
    median/lo50/hi50/lo90/hi90, so the ladder is built from whatever is present."""
    have = [(p, q) for p, q in zip(QP, QL) if q in row and row[q] not in ("", None)]
    pp = [p for p, _ in have]
    v = [float(row[q]) for _, q in have]
    if obs <= v[0]:
        return 0.0
    if obs >= v[-1]:
        return 1.0
    for i in range(len(v) - 1):
        if v[i] <= obs <= v[i + 1]:
            if v[i + 1] == v[i]:
                return pp[i] / 100.0
            f = (obs - v[i]) / (v[i + 1] - v[i])
            return (pp[i] + f * (pp[i + 1] - pp[i])) / 100.0
    return None

scores = []
fdir = os.path.join(ROOT, "forecasts/numbers")
for fn in sorted(os.listdir(fdir)):
    if not fn.endswith("_full.csv") and not re.match(r".*_full_v\d\.csv$", fn):
        continue
    for r in csv.DictReader(open(os.path.join(fdir, fn))):
        if r["country"] != "DRC" or r["type"] != "new":
            continue
        a = dt.date.fromisoformat(r["anchor_date"])
        h = dt.date.fromisoformat(r["horizon_date"])
        # the previous anchor for a "+k>1" row is the previous horizon date
        prev = h - dt.timedelta(days=7) if r["horizon"] != "+1" else a
        if prev not in cases or h not in cases or prev not in deaths or h not in deaths:
            continue
        obs = (cases[h] - cases[prev]) if r["metric"] == "cases" else (deaths[h] - deaths[prev])
        med = float(r["median"])
        scores.append({"file": fn, "forecast_date": r["forecast_date"],
                       "metric": r["metric"], "horizon": r["horizon"],
                       "horizon_date": r["horizon_date"], "median": med,
                       "observed": obs, "log_ratio": math.log(obs / med) if obs > 0 and med > 0 else None,
                       "pit": pit(r, obs),
                       "in50": float(r["lo50"]) <= obs <= float(r["hi50"]),
                       "in90": float(r["lo90"]) <= obs <= float(r["hi90"])})

def agg(sel):
    sel = [s for s in sel if s["log_ratio"] is not None]
    if not sel:
        return None
    lr = [s["log_ratio"] for s in sel]
    m = sum(lr) / len(lr)
    return {"n": len(sel), "mean_log_ratio": m,
            "rms_log_ratio": math.sqrt(sum(v * v for v in lr) / len(lr)),
            "sd_log_ratio": math.sqrt(sum((v - m) ** 2 for v in lr) / max(1, len(lr) - 1)),
            "cov50": sum(s["in50"] for s in sel) / len(sel),
            "cov90": sum(s["in90"] for s in sel) / len(sel)}

score_summary = {"by_horizon": {h: agg([s for s in scores if s["horizon"] == h])
                                for h in ("+1", "+2", "+3", "+4")},
                 "recent": agg([s for s in scores if s["forecast_date"] >= "2026-09-01"]),
                 "all": agg(scores)}
prior_round = [s for s in scores if s["file"] == "2026-10-13_full.csv"]

# ----------------------------------------------------------------------------------
# 7. Write the frame
# ----------------------------------------------------------------------------------
frame = {
    "generated_by": "reasoning/code/2026-10-20_numbers-forecast-full_fit.py",
    "forecast_date": FORECAST_DATE.isoformat(),
    "cutoff": CUTOFF.isoformat(),
    "series_file": "data/processed/DRC_numerical_data_daily.csv",
    "series_last_date": max(cases).isoformat(),
    "anchor": {"date": anchor_date.isoformat(), "weekday": anchor_date.strftime("%A"),
               "cases": anchor_cases, "deaths": anchor_deaths,
               "cfr": anchor_deaths / anchor_cases},
    "horizons": [{"horizon": f"+{i+1}", "date": h.isoformat(),
                  "days_from_anchor": days_from_anchor[i], "block_days": block_days[i]}
                 for i, h in enumerate(hz)],
    "case_blocks": case_blocks, "death_blocks": death_blocks,
    "paces": paces, "loglin_fits": fits, "log_weekly_ratios": logratios,
    "mean_logratio": {m: {f"last{n}": sum(v[-n:]) / n for n in (2, 3, 4, 6, 8)}
                      for m, v in logratios.items()},
    "prov_daily_parsed": prov_daily, "prov_blocks": prov_blocks,
    "lab_national_daily": lab_nat, "lab_provincial_daily": lab_prov,
    "lab_provincial_derived": lab_prov_filled, "lab_weeks": lab_weeks,
    "kappa_blocks": kappa_blocks,
    "prior_round_scores": prior_round, "score_summary": score_summary,
    "all_scores_n": len(scores),
}
json.dump(frame, open(OUT, "w"), indent=1, sort_keys=False)

# ----------------------------------------------------------------------------------
# console report
# ----------------------------------------------------------------------------------
print(f"anchor {anchor_date} ({anchor_date.strftime('%A')})  cases={anchor_cases}  deaths={anchor_deaths}  cfr={anchor_deaths/anchor_cases:.4f}")
print("horizons:", [(f"+{i+1}", h.isoformat(), days_from_anchor[i], block_days[i]) for i, h in enumerate(hz)])
print("\nweekly blocks (Sunday-ending, no imputation):")
for c, k in zip(case_blocks[-10:], death_blocks[-10:]):
    print(f"  {c['end']}  cases {c['value']:4d}   deaths {k['value']:4d}   kappa {k['value']/c['value']:.3f}")
print("\npaces:")
for m in ("cases", "deaths"):
    for p in paces[m]:
        if p: print(f"  {m:6s} {p['days']:2d}d  {p['recent']:5d} vs {p['prior']:5d}  ratio {p['ratio']:.4f}  r={p['r_per_week']:+.4f}/wk")
print("\nlog-linear fits:")
for m in ("cases", "deaths"):
    for k, v in fits[m].items():
        print(f"  {m:6s} {k:7s} r={v['r']:+.4f}/wk  level={v['level_at_last']:7.1f}  resid_sd={v['resid_sd']:.3f}")
print("\nmean log weekly ratio:", {m: {k: round(v, 4) for k, v in d.items()} for m, d in frame["mean_logratio"].items()})
print("\nprovincial weekly blocks:")
for b in prov_blocks:
    if b["components"]:
        print(f"  {b['end']} nat={b['national_block']:4d} parsed={b['parsed_days']}  " +
              "  ".join(f"{p}={b['components'][p]:6.1f}({b['shares'][p]*100:4.1f}%)" for p in PROVS))
    else:
        print(f"  {b['end']} nat={b['national_block']} parsed={b['parsed_days']}  -- insufficient parse")
print("\nlab weeks:")
for grp, dd in lab_weeks.items():
    for e, v in dd.items():
        if v: print(f"  {grp:11s} {e}  days={v['days']} samples/day={v['samples_per_day']:6.1f} pos={v['positivity']*100:5.2f}% cases/day={v['cases_per_day']:5.2f} chiu={v['chiu']:.4f}")
print("\nprior round (2026-10-13) scores:")
for s in prior_round:
    print(f"  {s['metric']:6s} {s['horizon']} {s['horizon_date']} median={s['median']:7.1f} observed={s['observed']:5d} log_ratio={s['log_ratio']:+.4f} PIT={s['pit']:.3f} in50={s['in50']} in90={s['in90']}")
print("\nscore summary (all scorable 'new' points, n=%d):" % len(scores))
for h, v in score_summary["by_horizon"].items():
    if v: print(f"  {h}: n={v['n']:3d} mean_lr={v['mean_log_ratio']:+.3f} rms={v['rms_log_ratio']:.3f} cov50={v['cov50']:.2f} cov90={v['cov90']:.2f}")
print("  recent:", {k: round(v, 3) for k, v in score_summary["recent"].items()})
print("\nframe ->", OUT)
