#!/usr/bin/env python3
"""
2026-10-27 numbers forecast (DRC, Bundibugyo virus disease 2026) -- STEP 1: FIT / FRAME.

Reads ONLY in-repo files.  Derives, and writes to the frame JSON that the model script
consumes:

  * the anchor (date + the two cumulative confirmed series values),
  * the four horizon Sundays and their block lengths,
  * anchor-aligned (Saturday-ending) non-overlapping weekly blocks of new confirmed
    cases and new confirmed deaths, straight from the CSV,
  * rolling 7-day sums and day-of-week factors,
  * the provincial daily case split parsed out of the in-repo INSP SitRep narrative,
    validated day-by-day against the CSV, and aggregated to weekly provincial blocks,
  * the national laboratory denominators (samples analysed / positives) parsed out of
    the in-repo INSP narrative, and the Chiu & Ndeffo-Mbah ascertainment index,
  * trailing paces and log-linear rate estimators,
  * a score of EVERY past forecast round in forecasts/numbers/ against what has since
    been observed.

Run:  /usr/bin/python3 -I reasoning/code/2026-10-27_numbers-forecast-full_fit.py
"""
import csv, json, math, os, re, datetime as dt

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
SER  = os.path.join(ROOT, "data/processed/DRC_numerical_data_daily.csv")
SPR  = os.path.join(ROOT, "data/spread-summaries/spread_summary.json")
CTX  = os.path.join(ROOT, "data/context-summaries/context_summary.json")
FC   = os.path.join(ROOT, "forecasts/numbers")
OUT  = os.path.join(ROOT, "reasoning/code/2026-10-27_numbers-forecast-full_frame.json")

FORECAST_DATE = "2026-10-27"
CUTOFF        = dt.date(2026, 10, 27)

# ---------------------------------------------------------------------------------
# 1. the series
# ---------------------------------------------------------------------------------
cases, deaths, iso = {}, {}, {}
for r in csv.DictReader(open(SER)):
    d = dt.date.fromisoformat(r["date"])
    if r["national_cumulative_confirmed_cases"]:
        cases[d] = int(r["national_cumulative_confirmed_cases"])
    if r["national_cumulative_confirmed_deaths"]:
        deaths[d] = int(r["national_cumulative_confirmed_deaths"])
    if r["national_suspected_cases_in_isolation"]:
        iso[d] = int(r["national_suspected_cases_in_isolation"])

anchor_date = max(d for d in set(cases) | set(deaths) if d <= CUTOFF)
ANCHOR_C, ANCHOR_D = cases[anchor_date], deaths[anchor_date]

# horizons: the first four Sundays STRICTLY after forecast_date
fd = dt.date.fromisoformat(FORECAST_DATE)
h1 = fd + dt.timedelta(days=(6 - fd.weekday()) % 7 or 7)      # next Sunday, strictly after
horizons = []
for k in range(4):
    hd = h1 + dt.timedelta(days=7 * k)
    dfa = (hd - anchor_date).days
    horizons.append({"horizon": f"+{k+1}", "date": hd.isoformat(),
                     "days_from_anchor": dfa,
                     "block_days": dfa if k == 0 else 7})

# ---------------------------------------------------------------------------------
# 2. anchor-aligned weekly blocks, rolling sums, day-of-week factors
# ---------------------------------------------------------------------------------
def block(series, end, days=7):
    s = end - dt.timedelta(days=days)
    if s in series and end in series:
        return series[end] - series[s]
    return None

weekly = []
for i in range(14, -1, -1):
    end = anchor_date - dt.timedelta(days=7 * i)
    c, k = block(cases, end), block(deaths, end)
    if c is None or k is None:
        continue
    weekly.append({"end": end.isoformat(), "cases": c, "deaths": k,
                   "kappa": k / c if c else None})

def pace(series, days):
    a = block(series, anchor_date, days)
    b = block(series, anchor_date - dt.timedelta(days=days), days)
    if a is None or b is None:
        return None
    return {"days": days, "recent": a, "previous": b, "ratio": a / b,
            "log_per_week": math.log(a / b) / (days / 7.0)}

paces = {"cases":  [pace(cases, d)  for d in (14, 21, 28)],
         "deaths": [pace(deaths, d) for d in (14, 21, 28)]}

def loglin(vals):
    """OLS slope of ln(block) on block index; returns (slope/week, level at last block)."""
    n = len(vals); xs = list(range(n)); ys = [math.log(v) for v in vals]
    mx, my = sum(xs) / n, sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx
    a = my - b * mx
    return b, math.exp(a + b * (n - 1))

fits = {}
for n in (3, 4, 5, 6, 8, 10):
    if len(weekly) >= n:
        bc, lc = loglin([w["cases"] for w in weekly[-n:]])
        bd, ld = loglin([w["deaths"] for w in weekly[-n:]])
        fits[f"last{n}"] = {"cases_slope": bc, "cases_level": lc,
                            "deaths_slope": bd, "deaths_level": ld}

# daily increments (1-day only; multi-day rows are flagged)
days_sorted = sorted(cases)
daily = {}
for i, d in enumerate(days_sorted):
    if i == 0:
        continue
    prev = days_sorted[i - 1]
    gap = (d - prev).days
    daily[d.isoformat()] = {"cases": cases[d] - cases[prev],
                            "deaths": deaths[d] - deaths[prev], "gap": gap}

# day-of-week factors over the last 4 complete anchor-aligned weeks, using ONLY 1-day rows
dow_sum = [0.0] * 7; dow_n = [0] * 7
start = anchor_date - dt.timedelta(days=27)
for ds, v in daily.items():
    d = dt.date.fromisoformat(ds)
    if start <= d <= anchor_date and v["gap"] == 1:
        dow_sum[(d.weekday() + 1) % 7] += v["cases"]      # 0 = Sunday
        dow_n[(d.weekday() + 1) % 7] += 1
dow_mean = [dow_sum[i] / dow_n[i] if dow_n[i] else None for i in range(7)]
grand = sum(x for x in dow_sum) / sum(dow_n)
dow_factor = [m / grand if m else None for m in dow_mean]

# rolling 7-day sums of new confirmed cases / deaths (needs both endpoints present)
rolling = []
d = anchor_date - dt.timedelta(days=34)
while d <= anchor_date:
    c, k = block(cases, d), block(deaths, d)
    if c is not None:
        rolling.append({"end": d.isoformat(), "cases": c, "deaths": k})
    d += dt.timedelta(days=1)

# ---------------------------------------------------------------------------------
# 3. provincial daily split, parsed out of the in-repo INSP SitRep narrative
# ---------------------------------------------------------------------------------
spread = json.load(open(SPR))
narr = None
for e in spread:
    if str(e.get("location")) == "DRC" and e.get("location_level") == "country":
        narr = e["spread_description"]
assert narr

MONTH = {m: i + 1 for i, m in enumerate(
    ["January","February","March","April","May","June","July","August",
     "September","October","November","December"])}
NAMES = {"ituri": "Ituri", "north kivu": "North Kivu", "nord-kivu": "North Kivu",
         "nord kivu": "North Kivu", "haut-uele": "Haut-Uele", "haut-uélé": "Haut-Uele",
         "haut-uele": "Haut-Uele", "tshopo": "Tshopo", "bas-uele": "Other",
         "bas-uélé": "Other", "nord-ubangi": "Other", "sud-ubangi": "Other",
         "sud ubangi": "Other", "south kivu": "Other", "sud-kivu": "Other"}
PROVS = ["Ituri", "North Kivu", "Haut-Uele", "Tshopo", "Other"]

# Split the narrative into per-SitRep segments and read the explicit province list of
# the form "... notified in four provinces - Ituri (41), North Kivu (25) and Haut-Uele (2) -".
# Only that construction is accepted; the death breakdowns ("4 in Ituri, 3 in Nord-Kivu")
# use a different form and are deliberately not matched here.
seg_starts = [(m.start(), m.group(1))
              for m in re.finditer(r"reporting day of (\d{1,2} \w+ 2026)", narr)]
PROV_LIST_RE = re.compile(
    r"(?:in|from)\s+(?:two|three|four|five|six|seven|eight|nine|\d+)\s+"
    r"(?:of\s+the\s+\w+\s+affected\s+)?provinces?\s*[-\u2013]\s*"
    r"([^.;]{5,240}?)\s*[-\u2013]\s*(?:with|together|alongside|including|and\s+\d+\s+confirmed)",
    re.I)
PROV_LIST_FALLBACK = re.compile(
    r"(?:in|from)\s+(?:two|three|four|five|six|seven|eight|nine|\d+)\s+"
    r"(?:of\s+the\s+\w+\s+affected\s+)?provinces?\s*[-\u2013]\s*([^.;]{5,240})", re.I)
PAIR_RE = re.compile(r"([A-Za-z\u00C0-\u00ff\-\' ]{3,16})\s*\((\d{1,3})\)")

prov_daily, parse_notes = {}, []
for i, (pos, dstr) in enumerate(seg_starts):
    end = seg_starts[i + 1][0] if i + 1 < len(seg_starts) else len(narr)
    seg = narr[pos:end]
    dd, mm, yy = dstr.split()
    day = dt.date(int(yy), MONTH[mm], int(dd))
    mnat = re.search(r"(?:records?|reports?)\s+(\d{1,4})\s+new confirmed cases", seg)
    nat = int(mnat.group(1)) if mnat else None
    m = PROV_LIST_RE.search(seg) or PROV_LIST_FALLBACK.search(seg)
    if not m:
        continue
    comp = {p: 0 for p in PROVS}
    ok = True
    hits = 0
    for pm in PAIR_RE.finditer(m.group(1)):
        nm = pm.group(1).strip().lower().replace("\u00e9", "e").replace("\u00c9", "e")
        if nm.startswith("and "):
            nm = nm[4:].strip()
        if nm in NAMES:
            comp[NAMES[nm]] += int(pm.group(2)); hits += 1
        else:
            ok = False
    if not hits or not ok:
        parse_notes.append(f"{day}: province list not fully recognised -> skipped")
        continue
    tot = sum(comp.values())
    if nat is not None and tot != nat:
        parse_notes.append(f"{day}: parsed province sum {tot} != narrative national {nat}"
                           " -> skipped")
        continue
    prov_daily[day.isoformat()] = {"components": comp, "narrative_total": nat,
                                   "parsed_total": tot}

# validate each parsed day against the CSV one-day increment where the CSV has one
for ds, v in sorted(prov_daily.items()):
    if ds in daily and daily[ds]["gap"] == 1:
        v["csv_daily"] = daily[ds]["cases"]
        v["agrees_with_csv"] = (v["parsed_total"] == daily[ds]["cases"])
    else:
        v["csv_daily"] = None
        v["agrees_with_csv"] = None

# weekly provincial blocks, anchor-aligned.  The CSV national block is the authority on
# the LEVEL; the narrative supplies only the composition (shares).
prov_blocks = []
for w in weekly[-6:]:
    end = dt.date.fromisoformat(w["end"])
    dates = [end - dt.timedelta(days=j) for j in range(6, -1, -1)]
    if not all(d.isoformat() in prov_daily for d in dates):
        prov_blocks.append({"end": w["end"], "national_block": w["cases"],
                            "components": None, "narr_total": None})
        continue
    agg = {p: sum(prov_daily[d.isoformat()]["components"][p] for d in dates) for p in PROVS}
    nt = sum(agg.values())
    shares = {p: agg[p] / nt for p in PROVS}
    prov_blocks.append({"end": w["end"], "national_block": w["cases"],
                        "narr_total": nt, "raw_counts": agg, "shares": shares,
                        "components": {p: shares[p] * w["cases"] for p in PROVS}})

# an alignment-free provincial rate: the first 10 vs the last 11 parsed days of the
# 21-day window ending at the anchor (centres 10.5 days = 1.5 weeks apart)
win = [anchor_date - dt.timedelta(days=j) for j in range(20, -1, -1)]
win = [d for d in win if d.isoformat() in prov_daily]
half = 10
af_rate = {}
if len(win) == 21:
    A = win[:half]; B = win[half:]
    for p in PROVS + ["TOTAL"]:
        a = sum((sum(prov_daily[d.isoformat()]["components"].values()) if p == "TOTAL"
                 else prov_daily[d.isoformat()]["components"][p]) for d in A) / len(A)
        b = sum((sum(prov_daily[d.isoformat()]["components"].values()) if p == "TOTAL"
                 else prov_daily[d.isoformat()]["components"][p]) for d in B) / len(B)
        gap_weeks = ((sum((d - win[0]).days for d in B) / len(B))
                     - (sum((d - win[0]).days for d in A) / len(A))) / 7.0
        af_rate[p] = {"first_per_day": a, "last_per_day": b, "gap_weeks": gap_weeks,
                      "log_per_week": (math.log(b / a) / gap_weeks) if a > 0 and b > 0 else None}

# ---------------------------------------------------------------------------------
# 4. national laboratory denominators -> Chiu ascertainment index
# ---------------------------------------------------------------------------------
ctx = json.load(open(CTX))
lab_text = narr + "\n" + "\n".join(e.get("context_description", "") or "" for e in ctx)
lab = {}
# (a) the "Of N samples analysed, X (p%)" form inside a dated SitRep segment
for i, (pos, dstr) in enumerate(seg_starts):
    end = seg_starts[i + 1][0] if i + 1 < len(seg_starts) else len(narr)
    seg = narr[pos:end]
    m = re.search(r"[Oo]f ([\d\s]{3,6}) samples analysed, ([\d\s]{1,5}) \(([\d.]+)%\)", seg)
    if not m:
        m = re.search(r"([\d\s]{3,6}) samples were analysed with ([\d\s]{1,5}) positive", seg)
    if m:
        dd, mm, yy = dstr.split()
        day = dt.date(int(yy), MONTH[mm], int(dd))
        lab[day.isoformat()] = {"samples": int(m.group(1).replace(" ", "")),
                                "positives": int(m.group(2).replace(" ", "")),
                                "src": "sitrep"}
# (b) the "p% [nationally] on D Month [2026] (x of N [samples analysed])" form used by
#     the INSP national-positivity narrative reproduced in the context summaries.
#     Parsed ONLY inside sentences that are explicitly about sample positivity, so that
#     unrelated "x of N" percentages (point-of-entry screening, alert validation,
#     reporting completeness) can never be mistaken for a laboratory denominator.
POS_SENT = [t for t in re.split(r"(?<=[.])\s+", lab_text)
            if re.search(r"positivit", t, re.I) and re.search(r"sample", t, re.I)]
for sent in POS_SENT:
    for m in re.finditer(r"(\d{1,2}\.\d)\s*%\s*(?:nationally\s*)?on "
                         r"(\d{1,2}) ([A-Z][a-z]+)(?: 2026)?\s*\((\d{1,4}) of (\d{2,5})",
                         sent):
        mm = m.group(3)
        if mm not in MONTH:
            continue
        pos, nsamp = int(m.group(4)), int(m.group(5))
        if nsamp < 50 or pos > nsamp:
            continue
        if abs(100.0 * pos / nsamp - float(m.group(1))) > 1.0:   # the stated % must agree
            continue
        day = dt.date(2026, MONTH[mm], int(m.group(2))).isoformat()
        lab.setdefault(day, {"samples": nsamp, "positives": pos, "src": "context"})

lab_weeks = []
for w in weekly[-5:]:
    end = dt.date.fromisoformat(w["end"])
    dates = [(end - dt.timedelta(days=j)).isoformat() for j in range(6, -1, -1)]
    have = [d for d in dates if d in lab]
    if len(have) < 7:
        lab_weeks.append({"end": w["end"], "days": len(have), "complete": False})
        continue
    s = sum(lab[d]["samples"] for d in have)
    p = sum(lab[d]["positives"] for d in have)
    cpd = w["cases"] / 7.0
    pos_csv = w["cases"] / s                       # positivity on the CSV's own block
    lab_weeks.append({"end": w["end"], "days": 7, "complete": True,
                      "samples": s, "samples_per_day": s / 7.0,
                      "narrative_positives": p, "positivity_narrative": p / s,
                      "positivity_csv": pos_csv, "cases_per_day": cpd,
                      "chiu_index": math.sqrt(pos_csv * cpd)})

# isolation occupancy (a leading load indicator, not a forecast metric)
iso_weeks = []
for w in weekly[-5:]:
    end = dt.date.fromisoformat(w["end"])
    vals = [iso[end - dt.timedelta(days=j)] for j in range(6, -1, -1)
            if (end - dt.timedelta(days=j)) in iso]
    if len(vals) == 7:
        iso_weeks.append({"end": w["end"], "mean_in_isolation": sum(vals) / 7.0})

# ---------------------------------------------------------------------------------
# 5. score every past round against what has since been observed
# ---------------------------------------------------------------------------------
QL = ["lo90","lo80","lo70","lo60","lo50","lo40","lo30","lo20","lo10","median",
      "hi10","hi20","hi30","hi40","hi50","hi60","hi70","hi80","hi90"]
QP = [5,10,15,20,25,30,35,40,45,50,55,60,65,70,75,80,85,90,95]

scores = []
for fn in sorted(os.listdir(FC)):
    if not fn.endswith(".csv"):
        continue
    for r in csv.DictReader(open(os.path.join(FC, fn))):
        if r["country"] != "DRC" or r["type"] != "new":
            continue
        hd = dt.date.fromisoformat(r["horizon_date"])
        if hd > anchor_date:
            continue
        nd = int(r["days_from_anchor"]) if r["horizon"] == "+1" else 7
        ser = cases if r["metric"] == "cases" else deaths
        obs = block(ser, hd, nd)
        if obs is None:
            continue
        have = [(q, p) for q, p in zip(QL, QP) if q in r and r[q] != ""]
        med = int(r["median"])
        pit = 0.0
        for q, p in have:
            if obs >= int(r[q]):
                pit = p / 100.0
        scores.append({"file": fn, "metric": r["metric"], "horizon": r["horizon"],
                       "horizon_date": r["horizon_date"], "block_days": nd,
                       "median": med, "observed": obs,
                       "log_ratio": math.log(obs / med) if med > 0 and obs > 0 else None,
                       "pit": pit,
                       "in50": int(r["lo50"]) <= obs <= int(r["hi50"]),
                       "in90": int(r["lo90"]) <= obs <= int(r["hi90"])})

def summarise(sel):
    if not sel:
        return None
    lrs = [s["log_ratio"] for s in sel if s["log_ratio"] is not None]
    return {"n": len(sel),
            "cov50": sum(s["in50"] for s in sel) / len(sel),
            "cov90": sum(s["in90"] for s in sel) / len(sel),
            "mean_log_ratio": sum(lrs) / len(lrs),
            "rms_log_ratio": math.sqrt(sum(x * x for x in lrs) / len(lrs))}

score_summary = {h: summarise([s for s in scores if s["horizon"] == h])
                 for h in ("+1", "+2", "+3", "+4")}
score_summary["all"] = summarise(scores)
score_summary["since_2026-09-01"] = summarise([s for s in scores if s["file"] >= "2026-09-01"])
score_summary["last4rounds"] = summarise(
    [s for s in scores if s["file"] >= "2026-09-29"])

# the previous round's +1 horizon (2026-10-25) is one day past the anchor: report the
# partial-block tracking instead of pretending it has been scored.
prev = {}
prow = {}
for r in csv.DictReader(open(os.path.join(FC, "2026-10-20_full.csv"))):
    if r["type"] == "new" and r["horizon"] == "+1":
        prow[r["metric"]] = r
pa = dt.date.fromisoformat("2026-10-18")
for metric, ser in (("cases", cases), ("deaths", deaths)):
    partial = ser[anchor_date] - ser[pa]
    ndays = (anchor_date - pa).days
    prev[metric] = {"prev_median_7d": int(prow[metric]["median"]),
                    "observed_days": ndays, "observed_partial": partial,
                    "per_day": partial / ndays,
                    "linear_7d_projection": partial / ndays * 7,
                    "prev_lo50": int(prow[metric]["lo50"]),
                    "prev_hi50": int(prow[metric]["hi50"]),
                    "prev_lo90": int(prow[metric]["lo90"]),
                    "prev_hi90": int(prow[metric]["hi90"])}

# ---------------------------------------------------------------------------------
frame = {
    "generated_by": "reasoning/code/2026-10-27_numbers-forecast-full_fit.py",
    "forecast_date": FORECAST_DATE, "cutoff": CUTOFF.isoformat(),
    "anchor": {"date": anchor_date.isoformat(), "weekday": anchor_date.strftime("%A"),
               "cases": ANCHOR_C, "deaths": ANCHOR_D,
               "cumulative_cfr": ANCHOR_D / ANCHOR_C},
    "horizons": horizons,
    "weekly_blocks": weekly,
    "kappa_blocks": weekly,
    "paces": paces, "loglin_fits": fits,
    "rolling7": rolling,
    "dow_mean_cases": dow_mean, "dow_factor": dow_factor, "dow_n": dow_n,
    "prov_daily": prov_daily, "prov_blocks": prov_blocks,
    "prov_parse_notes": parse_notes,
    "alignment_free_rate": af_rate,
    "lab_daily": lab, "lab_weeks": lab_weeks, "isolation_weeks": iso_weeks,
    "scores": scores, "score_summary": score_summary,
    "previous_round_partial": prev,
}
json.dump(frame, open(OUT, "w"), indent=1)

# ------------------------------------ console -------------------------------------
print(f"anchor {anchor_date} ({anchor_date.strftime('%A')})  cases={ANCHOR_C} deaths={ANCHOR_D} "
      f"CFR={ANCHOR_D/ANCHOR_C:.4%}")
print("horizons:", [(h["horizon"], h["date"], h["days_from_anchor"], h["block_days"])
                    for h in horizons])
print("\nanchor-aligned weekly blocks (Saturday-ending):")
for w in weekly[-10:]:
    print(f"  {w['end']}  cases {w['cases']:4d}  deaths {w['deaths']:4d}  kappa {w['kappa']:.4f}")
print("\npaces (log per week):")
for m in ("cases", "deaths"):
    for p in paces[m]:
        if p:
            print(f"  {m:6s} {p['days']:2d}d  {p['recent']:5d} vs {p['previous']:5d}  "
                  f"ratio {p['ratio']:.4f}  {p['log_per_week']:+.4f}")
print("\nlog-linear fits on the Saturday blocks:")
for k, v in fits.items():
    print(f"  {k}: cases {v['cases_slope']:+.4f}/wk level {v['cases_level']:.1f} | "
          f"deaths {v['deaths_slope']:+.4f}/wk level {v['deaths_level']:.1f}")
print("\nday-of-week factors (Sun..Sat):",
      [None if x is None else round(x, 3) for x in dow_factor], "n", dow_n)
print("\nprovincial weekly blocks (CSV level x narrative shares):")
for b in prov_blocks:
    if b["components"]:
        print(f"  {b['end']} nat {b['national_block']:4d} (narr {b['narr_total']}) " +
              " ".join(f"{p}={b['components'][p]:7.2f}" for p in PROVS))
    else:
        print(f"  {b['end']} nat {b['national_block']} -- not fully parsed")
print("\nalignment-free provincial rate (first 10 vs last 11 of the 21 days to the anchor):")
for p, v in af_rate.items():
    print(f"  {p:11s} {v['first_per_day']:6.2f}/d -> {v['last_per_day']:6.2f}/d over "
          f"{v['gap_weeks']:.3f} wk = {v['log_per_week']:+.4f}/wk")
print("\nparse notes:", parse_notes or "none")
print("\nlaboratory weeks:")
for lw in lab_weeks:
    if lw.get("complete"):
        print(f"  {lw['end']}  {lw['samples_per_day']:6.1f} samples/day  "
              f"positivity(csv) {lw['positivity_csv']:.4f}  cases/day {lw['cases_per_day']:5.2f}  "
              f"Chiu {lw['chiu_index']:.4f}")
    else:
        print(f"  {lw['end']}  incomplete ({lw['days']}/7 days)")
print("\nmean suspected cases in isolation, by week:", iso_weeks)
print("\nscore summary:")
for k, v in score_summary.items():
    if v:
        print(f"  {k:18s} n={v['n']:3d} cov50={v['cov50']:.2f} cov90={v['cov90']:.2f} "
              f"meanlog={v['mean_log_ratio']:+.3f} rmslog={v['rms_log_ratio']:.3f}")
print("\nprevious round (2026-10-20, +1 = 2026-10-25) -- partial tracking:")
for m, v in prev.items():
    print(f"  {m:6s} median(7d)={v['prev_median_7d']:4d}  observed {v['observed_partial']:4d} "
          f"over {v['observed_days']}d ({v['per_day']:.2f}/d) -> 7d projection "
          f"{v['linear_7d_projection']:.1f}   50%[{v['prev_lo50']},{v['prev_hi50']}] "
          f"90%[{v['prev_lo90']},{v['prev_hi90']}]")
print("\nwrote", OUT)
