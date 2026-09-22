#!/usr/bin/env python3
"""
2026-09-22 numbers forecast - evidence / diagnostics.

Rebuilds the DRC and Uganda series from IN-REPO files only, reconciles the
processed daily CSV against the INSP SitRep narration held in
data/spread-summaries/spread_summary.json, parses the provincial daily case
splits and the INSP daily laboratory denominators, and writes
2026-09-22_numbers-forecast-full_frame.json.

No web figures. No remembered numbers.
"""
import json, csv, re, datetime, math, os

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
OUT  = os.path.join(ROOT, "reasoning", "2026-09-22_numbers-forecast-full_frame.json")
FORECAST_DATE = datetime.date(2026, 9, 22)

# ------------------------------------------------------------------ 1. CSV
rows = list(csv.DictReader(open(os.path.join(ROOT, "data/processed/DRC_numerical_data_daily.csv"))))
csv_series = {}
for r in rows:
    if r["national_cumulative_confirmed_cases"] and r["national_cumulative_confirmed_deaths"]:
        csv_series[datetime.date.fromisoformat(r["date"])] = (
            int(r["national_cumulative_confirmed_cases"]),
            int(r["national_cumulative_confirmed_deaths"]))
csv_days = sorted(csv_series)
print(f"CSV: {len(csv_days)} usable report-days {csv_days[0]} -> {csv_days[-1]}")
bad = [(csv_days[i-1], csv_days[i]) for i in range(1, len(csv_days))
       if csv_series[csv_days[i]][0] < csv_series[csv_days[i-1]][0]
       or csv_series[csv_days[i]][1] < csv_series[csv_days[i-1]][1]]
print("non-monotone pairs:", bad)
gaps = [(csv_days[i-1], csv_days[i], (csv_days[i]-csv_days[i-1]).days)
        for i in range(1, len(csv_days)) if (csv_days[i]-csv_days[i-1]).days > 1]
print("gaps:", gaps)
print("consecutive daily run ending at CSV tail:",
      max(n for n in range(1, len(csv_days)+1)
          if all((csv_days[-i]-csv_days[-i-1]).days == 1 for i in range(1, n))))

# --------------------------------------------- 2. INSP narration (spread)
spread = json.load(open(os.path.join(ROOT, "data/spread-summaries/spread_summary.json")))
drc = [r for r in spread if r.get("location") == "DRC" and r.get("location_level") == "country"][0]
desc = drc["spread_description"]

MONTHS = {"May":5, "June":6, "July":7, "August":8, "September":9, "October":10}
sitrep_pat = re.compile(
    r"situation report N.0?(\d+) for the reporting day of (\d{1,2}) (May|June|July|August|September|October) 2026"
    r"(.{0,1600}?)(?=INSP's situation report|WHO's weekly external|Africa CDC|$)", re.S)

CUM = re.compile(r"([1-9][\d  ,]{3,7}) confirmed cases (?:and|including) ([1-9][\d  ,]{2,7})(?: confirmed)? deaths")
NEWC = re.compile(r"records ([\d  ,]+) new confirmed cases")
PROVLIST = re.compile(r"notified in (.{0,320}?)(?:, while|;|\.\s)", re.S)
PROVPAIR = re.compile(r"([A-Z][A-Za-z\-\u00e9\u00c9]*(?: [A-Z][A-Za-z\-\u00e9\u00c9]*)?)\s*\((\d+)\)")
def canon(p):
    p = p.strip().replace("Haut-Uele", "Haut-U\u00e9l\u00e9").replace("Bas-Uele", "Bas-U\u00e9l\u00e9")
    return {"Bas Uélé": "Bas-Uélé", "Haut Uélé": "Haut-Uélé", "Sud-Ubangi": "Sud Ubangi"}.get(p, p)

narr = {}          # date -> dict(sitrep, cum_cases, cum_deaths, new_cases, prov{})
for m in sitrep_pat.finditer(desc):
    n   = int(m.group(1))
    d   = datetime.date(2026, MONTHS[m.group(3)], int(m.group(2)))
    txt = m.group(4)
    rec = {"sitrep": n}
    cm = CUM.search(txt)
    if cm:
        cc = int(re.sub(r"[^\d]", "", cm.group(1))); dd = int(re.sub(r"[^\d]", "", cm.group(2)))
        if cc > 1000:
            rec["cum_cases"], rec["cum_deaths"] = cc, dd
    nm = NEWC.search(txt)
    if nm: rec["new_cases"] = int(re.sub(r"[^\d]", "", nm.group(1)))
    # provincial split: the only "<Province> (n)" pairs in an INSP block are the day's
    # provincial case counts (health-zone counts are written "28/36", percentages "(37.1%)")
    prov = {}
    for a, b in PROVPAIR.findall(txt[:700]):
        c = canon(a)
        if c in ("Ituri", "North Kivu", "Haut-Uélé", "Tshopo", "Bas-Uélé", "South Kivu", "Sud Ubangi"):
            prov.setdefault(c, int(b))
    if prov: rec["prov"] = prov
    narr[d] = rec

nd = sorted(narr)
print(f"\nnarrated SitReps: {len(nd)}  {nd[0]} -> {nd[-1]}  (latest n°{narr[nd[-1]]['sitrep']})")

# ---- reconcile last 14 CSV days against narration
print("\nreconciliation (CSV vs INSP narration), last 14 report-days:")
mismatch = 0
for d in csv_days[-14:]:
    r = narr.get(d, {})
    c, dt = csv_series[d]
    prev = csv_days[csv_days.index(d)-1]
    dc, dd = c - csv_series[prev][0], dt - csv_series[prev][1]
    ok = ""
    if "cum_cases" in r:
        if r["cum_cases"] != c or r["cum_deaths"] != dt:
            ok = "  ***MISMATCH***"; mismatch += 1
        else:
            ok = "  match"
    else:
        ok = "  (no narration)"
    print(f"  {d} n°{r.get('sitrep','--')}  cum {c}/{dt}  d {dc:+4d}/{dd:+4d}  "
          f"narr {r.get('cum_cases','-')}/{r.get('cum_deaths','-')} newc={r.get('new_cases','-')}{ok}")
print("mismatches in last 14 days:", mismatch)

# ---- anchor: latest reliable cumulative pair anywhere in the repo
anchor_csv_date = csv_days[-1]
extra = [d for d in nd if d > anchor_csv_date and "cum_cases" in narr[d]]
if extra:
    ad = max(extra)
    A_CASES, A_DEATHS = narr[ad]["cum_cases"], narr[ad]["cum_deaths"]
    # consistency: CSV tail + narrated daily increment must equal the narrated cumulative
    step = (A_CASES - csv_series[anchor_csv_date][0], A_DEATHS - csv_series[anchor_csv_date][1])
    print(f"\nanchor extended beyond CSV: {ad} n°{narr[ad]['sitrep']} {A_CASES}/{A_DEATHS}; "
          f"increment over CSV tail {anchor_csv_date} = {step[0]} cases / {step[1]} deaths "
          f"(narrated new cases {narr[ad].get('new_cases')}, provincial sum {sum(narr[ad].get('prov',{}).values())})")
else:
    ad, (A_CASES, A_DEATHS) = anchor_csv_date, csv_series[anchor_csv_date]
ANCHOR_DATE = ad

# full daily cumulative series = CSV + any narrated extra days
series = dict(csv_series)
for d in nd:
    if d > anchor_csv_date and "cum_cases" in narr[d]:
        series[d] = (narr[d]["cum_cases"], narr[d]["cum_deaths"])
days = sorted(series)

def cum(d):
    """cumulative at date d, linearly interpolated across the (old) gaps"""
    if d in series: return series[d]
    lo = max([x for x in days if x < d], default=None)
    hi = min([x for x in days if x > d], default=None)
    if lo is None or hi is None: return None
    f = (d - lo).days / (hi - lo).days
    return (series[lo][0] + f*(series[hi][0]-series[lo][0]),
            series[lo][1] + f*(series[hi][1]-series[lo][1]))

# ---- anchor-aligned 7-day blocks (organic: strip the 22 July harmonisation)
LUMP_DATE, LUMP_C, LUMP_D = datetime.date(2026, 7, 22), 272, 174   # WHO-quantified batch
def block(end, n=7):
    a, b = cum(end - datetime.timedelta(days=n)), cum(end)
    if a is None or b is None: return None
    c, d = b[0]-a[0], b[1]-a[1]
    if end - datetime.timedelta(days=n) < LUMP_DATE <= end:
        c -= LUMP_C; d -= LUMP_D
    return c, d

print("\nanchor-aligned 7-day blocks ending %s (organic):" % ANCHOR_DATE)
blocks = []
for k in range(9, -1, -1):
    e = ANCHOR_DATE - datetime.timedelta(days=7*k)
    b = block(e)
    if b is None: continue
    blocks.append((e, b[0], b[1]))
prev = None
for e, c, d in blocks:
    r = c/prev if prev else float("nan")
    print(f"  {e} ({e.strftime('%a')})  cases {c:7.1f}  deaths {d:7.1f}  ratio {r:5.3f}  kappa {d/c:5.3f}")
    prev = c
cases_b = [b[1] for b in blocks]; deaths_b = [b[2] for b in blocks]
lr = [math.log(cases_b[i]/cases_b[i-1]) for i in range(1, len(cases_b))]
mu = sum(lr)/len(lr); sd = (sum((x-mu)**2 for x in lr)/(len(lr)-1))**0.5
print(f"  sd(log weekly case ratio) over {len(lr)} ratios = {sd:.4f}")
for k in (1, 2, 3, 4):
    print(f"  mean log ratio last {k} week(s) = {sum(lr[-k:])/k:+.4f}  (x{math.exp(sum(lr[-k:])/k):.3f})")

def ols(y):
    n = len(y); xb = (n-1)/2; yb = sum(y)/n
    sxy = sum((i-xb)*(y[i]-yb) for i in range(n)); sxx = sum((i-xb)**2 for i in range(n))
    return sxy/sxx, yb + (sxy/sxx)*((n-1)-xb)
for w in (5, 6, 8, len(cases_b)):
    if w <= len(cases_b):
        s, lvl = ols([math.log(v) for v in cases_b[-w:]])
        sd_, lvd = ols([math.log(v) for v in deaths_b[-w:]])
        print(f"  log-linear over last {w} blocks: cases r={s:+.4f}/wk level={math.exp(lvl):7.1f} | "
              f"deaths r={sd_:+.4f}/wk level={math.exp(lvd):6.1f}")

# ---- trailing kappa
print("\ntrailing kappa (deaths/cases, contemporaneous, organic):")
for n in (7, 14, 21, 28, 35):
    b = block(ANCHOR_DATE, n)
    print(f"  {n:2d} d: cases {b[0]:7.1f}  deaths {b[1]:7.1f}  kappa {b[1]/b[0]:.4f}")
print(f"cumulative CFR at anchor: {A_DEATHS/A_CASES*100:.2f}%")

# ---- day-of-week multipliers over the last 35 days
dow = {i: [] for i in range(7)}
for i in range(35):
    d = ANCHOR_DATE - datetime.timedelta(days=i)
    p = d - datetime.timedelta(days=1)
    if d in series and p in series:
        dow[d.weekday()].append(series[d][0]-series[p][0])
mean_all = sum(sum(v) for v in dow.values())/sum(len(v) for v in dow.values())
DOW = {i: (sum(v)/len(v))/mean_all for i, v in dow.items() if v}
print("\nday-of-week multipliers (last 35 d):",
      {['Mon','Tue','Wed','Thu','Fri','Sat','Sun'][k]: round(v, 3) for k, v in sorted(DOW.items())})

# ------------------------------------------------- 3. provincial weekly
PROVS = ["Ituri", "North Kivu", "Haut-Uélé", "Tshopo", "Bas-Uélé", "South Kivu", "Sud Ubangi"]
print("\nprovincial weekly totals from the INSP narration (anchor-aligned):")
prov_weeks = []
for k in range(3, -1, -1):
    e = ANCHOR_DATE - datetime.timedelta(days=7*k)
    tot = {p: 0 for p in PROVS}; miss = []
    for j in range(7):
        d = e - datetime.timedelta(days=j)
        r = narr.get(d)
        if r and "prov" in r:
            for p, v in r["prov"].items():
                tot[p] = tot.get(p, 0) + v
        else:
            miss.append(d)
    prov_weeks.append((e, tot, miss, sum(tot.values())))
    nat = block(e)
    print(f"  week to {e}: " + "  ".join(f"{p} {tot.get(p,0)}" for p in PROVS if tot.get(p, 0)) +
          f"  | narrated sum {sum(tot.values())} vs national block {nat[0]:.0f}"
          + (f"  [missing narration: {[str(x) for x in miss]}]" if miss else ""))

print("\nper-day provincial split vs national daily delta (last 21 report-days):")
nsplitbad = 0
for d in days[-21:]:
    r = narr.get(d, {})
    prev = max([x for x in days if x < d], default=None)
    if prev is None: continue
    dc = series[d][0] - series[prev][0]
    ps = sum(r.get("prov", {}).values()) if "prov" in r else None
    flag = ""
    if ps is not None and (d - prev).days == 1:
        if ps != dc: flag = "  ***"; nsplitbad += 1
    print(f"  {d} n\u00b0{r.get('sitrep','--')}  national delta {dc:4d}  provincial sum "
          f"{ps if ps is not None else '-'}  {r.get('prov', {})}{flag}")
print("provincial-sum mismatches in that window:", nsplitbad)

# ------------------------------------------------- 4. laboratory denominators
npi = json.load(open(os.path.join(ROOT, "data/npi-summaries/npi_summary.json")))
lab_txt = "\n".join((e.get("npi_description") or "") for e in npi)
lab_txt += "\n" + "\n".join((e.get("context_description") or "")
                            for e in json.load(open(os.path.join(ROOT, "data/context-summaries/context_summary.json"))))

lab = {}   # date -> {prov: (samples, positives)}
WORD = {"one":1,"two":2,"three":3,"four":4,"five":5,"six":6,"seven":7,"eight":8,"nine":9,"ten":10,
        "eleven":11,"twelve":12,"thirteen":13,"fourteen":14,"fifteen":15,"sixteen":16,"seventeen":17,
        "eighteen":18,"nineteen":19,"twenty":20}
def num(s):
    s = s.strip().replace(" ", "").replace(",", "")
    if s.isdigit(): return int(s)
    return WORD.get(s.lower())

# form A: "INSP reported that on D September 2026, NNN samples were ... in Ituri (NN positive, p%), NNN in North Kivu (NN positive, p%)"
formA = re.compile(r"INSP reported that on (\d{1,2}) (August|September) 2026,? ([\d ]+) (?:new )?samples were (?:received and )?analysed in Ituri \((\d+) positive[^)]*\)(.{0,450}?)(?:\.\s|\.$|$)", re.S)
for m in formA.finditer(lab_txt):
    d = datetime.date(2026, MONTHS[m.group(2)], int(m.group(1)))
    rec = lab.setdefault(d, {})
    rec["Ituri"] = (num(m.group(3)), int(m.group(4)))
    for pm in re.finditer(r"([\d ]+|[a-z]+) (?:samples )?in (North Kivu|Haut-Uele|Haut-Uélé|Tshopo|Bas-Uele|Bas-Uélé|South Kivu)"
                          r"(?: \((\d+|[a-z]+) positive[^)]*\))?", m.group(5)):
        p = pm.group(2).replace("Haut-Uele","Haut-Uélé").replace("Bas-Uele","Bas-Uélé")
        s = num(pm.group(1)); pos = num(pm.group(3)) if pm.group(3) else 0
        if s: rec[p] = (s, pos or 0)
    for pm in re.finditer(r"([\d ]+|[a-z]+) at the Isiro laboratory for (Haut-Uele|Haut-Uélé|Bas-Uele|Bas-Uélé)"
                          r"(?: \((\d+|[a-z]+) positive[^)]*\))?", m.group(5)):
        p = pm.group(2).replace("Haut-Uele","Haut-Uélé").replace("Bas-Uele","Bas-Uélé")
        s = num(pm.group(1)); pos = num(pm.group(3)) if pm.group(3) else 0
        if s: rec[p] = (s, pos or 0)

# form B: "INSP reported that on D Month 2026 Ituri recorded NN new positive results (...) among NNN new samples ... , North Kivu NN (...) among NNN samples"
formB = re.compile(r"INSP reported that on (\d{1,2}) (August|September) 2026 Ituri recorded (\d+) new positive results"
                   r"[^)]*\) among ([\d ]+) new samples[^,]*,(.{0,550}?)(?:\.\s|\.$|$)", re.S)
for m in formB.finditer(lab_txt):
    d = datetime.date(2026, MONTHS[m.group(2)], int(m.group(1)))
    rec = lab.setdefault(d, {})
    rec["Ituri"] = (num(m.group(4)), int(m.group(3)))
    for pm in re.finditer(r"(North Kivu|Haut-Uele|Haut-Uélé|Tshopo|Bas-Uele|Bas-Uélé|South Kivu) (\d+|[a-z]+)"
                          r"(?: \([^)]*\))? among ([\d ]+|[a-z]+) samples", m.group(5)):
        p = pm.group(1).replace("Haut-Uele","Haut-Uélé").replace("Bas-Uele","Bas-Uélé")
        s = num(pm.group(3)); pos = num(pm.group(2))
        if s is not None and pos is not None: rec[p] = (s, pos)

print("\nINSP daily laboratory record parsed for %d days; last 16:" % len(lab))
for d in sorted(lab)[-16:]:
    print("  ", d, {k: v for k, v in lab[d].items()})

def labwin(start, end, prov):
    S = P = n = 0
    for d in sorted(lab):
        if start <= d <= end and prov in lab[d]:
            S += lab[d][prov][0]; P += lab[d][prov][1]; n += 1
    return S, P, n

print("\ndenominator test (in-repo 5pp positivity / 20% volume framework):")
W = [("wk to 2026-08-29", datetime.date(2026,8,23), datetime.date(2026,8,29)),
     ("wk to 2026-09-05", datetime.date(2026,8,30), datetime.date(2026,9,5)),
     ("7-10 Sep (wk to 09-12, only days published)", datetime.date(2026,9,7), datetime.date(2026,9,12)),
     ("wk to 2026-09-19", datetime.date(2026,9,13), datetime.date(2026,9,19))]
labsum = {}
for prov in ["Ituri", "North Kivu", "Haut-Uélé", "Tshopo"]:
    print(" ", prov)
    for name, a, b in W:
        S, P, n = labwin(a, b, prov)
        if S:
            print(f"    {name}: {P}/{S} = {P/S*100:5.2f}%  on {n} reported days, {S/n:6.1f} samples/day")
            labsum[(prov, name)] = (S, P, n, S/n, P/S)

# Chiu & Ndeffo-Mbah (PLoS Comput Biol 2021;17(9):e1009374) ascertainment index:
#   undiagnosed infectious prevalence  proportional to  sqrt(positivity x reported case rate)
print("\nChiu & Ndeffo-Mbah sqrt(positivity x case-rate) index (relative to the 7-10 Sep window):")
for prov in ["Ituri", "North Kivu"]:
    ref = labsum.get((prov, "7-10 Sep (wk to 09-12, only days published)"))
    cur = labsum.get((prov, "wk to 2026-09-19"))
    if ref and cur and ref[4] and cur[4]:
        iref = math.sqrt(ref[4] * (ref[1]/ref[2]))
        icur = math.sqrt(cur[4] * (cur[1]/cur[2]))
        print(f"  {prov}: index {iref:.3f} -> {icur:.3f}  ({(icur/iref-1)*100:+.1f}%)  "
              f"while reported cases/day went {ref[1]/ref[2]:.1f} -> {cur[1]/cur[2]:.1f} "
              f"({(cur[1]/cur[2])/(ref[1]/ref[2])*100-100:+.1f}%)")

# ------------------------------------------------- 5. community vs CTE deaths
print("\ndeath composition from the narration (community post-mortem swab vs intra-CTE):")
cpat = re.compile(
    r"including ([\d ]+|[a-z]+) (?:confirmed )?community deaths(?: confirmed by post-mortem swab)?"
    r"(?:,? (?:together with|and)) ([\d ]+|[a-z]+) (?:confirmed )?(?:intra-CTE deaths|deaths inside Ebola treatment centres|confirmed intra-CTE deaths)")
comp = {}
for m in sitrep_pat.finditer(desc):
    d = datetime.date(2026, MONTHS[m.group(3)], int(m.group(2)))
    cm = cpat.search(m.group(4))
    if cm: comp[d] = (num(cm.group(1)), num(cm.group(2)))
print("  (death-composition parsed for %d SitRep days)" % len(comp))
for k in range(2, -1, -1):
    e = ANCHOR_DATE - datetime.timedelta(days=7*k)
    cc = sum(comp[e-datetime.timedelta(days=j)][0] for j in range(7) if e-datetime.timedelta(days=j) in comp)
    ct = sum(comp[e-datetime.timedelta(days=j)][1] for j in range(7) if e-datetime.timedelta(days=j) in comp)
    n  = sum(1 for j in range(7) if e-datetime.timedelta(days=j) in comp)
    if not n: print(f"  week to {e}: no narrated death composition"); continue
    print(f"  week to {e}: community {cc}, intra-CTE {ct}  ({n}/7 days narrated), community share "
          f"{cc/(cc+ct)*100:.1f}%")

# ------------------------------------------------- 6. Uganda
ug = list(csv.DictReader(open(os.path.join(ROOT, "data/processed/uganda/numerical_data_uganda_cases.csv"))))
ugv = list(csv.DictReader(open(os.path.join(ROOT, "data/processed/uganda/numerical_data_uganda_numerical_values.csv"))))
ugm = json.load(open(os.path.join(ROOT, "data/processed/uganda/numerical_data_uganda_metadata.json")))
last_new = max(r["date"] for r in ug if int(r["new_confirmed_cases"]) > 0)
UG_DATE = datetime.date.fromisoformat(ugv[-1]["date"])
UG_C, UG_D = int(ugv[-1]["cumulative_confirmed_cases"]), int(ugv[-1]["cumulative_deaths"])
print(f"\nUganda: anchor {UG_DATE} {UG_C} confirmed cases / {UG_D} confirmed deaths; "
      f"last new confirmed case {last_new}; dashboard {ugm['dashboard_as_of_text']} "
      f"({ugm['dashboard_updated_relative']}); zero-run {sum(1 for r in ug if r['date']>last_new)} reported days")

poe = list(csv.DictReader(open(os.path.join(ROOT,
    "data/raw/bdbv2026_mobility_data/data/cross-border-movements/processed/cross_border__poe_passengers__static.csv"))))
hz = {r["location"]: r for r in spread if r.get("location_level") == "health_zone"}
tot = exposed = 0
print("Uganda-DRC points of entry (mobility mirror) vs DRC health-zone last-confirmed-case date:")
for r in poe:
    w = int(r["mean_weekly_passengers"]); tot += w
    z = hz.get(r["nom"]); last = z["last_confirmed_case_date"] if z else None
    age = (ANCHOR_DATE - datetime.date.fromisoformat(last)).days if last else None
    hot = age is not None and age <= 21
    if hot: exposed += w
    print(f"  {r['nom']:10s} ({r['poe_names']:14s}) {w:6d}/wk  last case {last}  "
          f"{'age '+str(age)+'d' if age is not None else 'never affected':>16s}  {'EXPOSED' if hot else ''}")
print(f"  exposed weekly crossing volume {exposed} of {tot} = {exposed/tot*100:.1f}%")

# ------------------------------------------------- 7. horizons
def sundays(n=4):
    d = FORECAST_DATE
    while d.weekday() != 6: d += datetime.timedelta(days=1)
    return [d + datetime.timedelta(days=7*i) for i in range(n)]
H = sundays()
print("\nhorizons (Sunday week-endings on/after forecast_date %s):" % FORECAST_DATE)
for i, h in enumerate(H, 1):
    print(f"  +{i} {h} ({h.strftime('%a')})  DRC days_from_anchor {(h-ANCHOR_DATE).days}  "
          f"Uganda days_from_anchor {(h-UG_DATE).days}")

frame = {
    "forecast_date": str(FORECAST_DATE),
    "drc": {"anchor_date": str(ANCHOR_DATE), "cum_cases": A_CASES, "cum_deaths": A_DEATHS,
            "csv_tail_date": str(anchor_csv_date),
            "csv_tail": list(csv_series[anchor_csv_date]),
            "anchor_sitrep": narr[ANCHOR_DATE]["sitrep"],
            "blocks": [[str(e), c, d] for e, c, d in blocks],
            "sd_log_ratio": sd,
            "prov_weeks": [[str(e), t, [str(x) for x in miss]] for e, t, miss, _ in prov_weeks],
            "dow": {str(k): v for k, v in DOW.items()},
            "lab": {f"{p}|{n}": list(v) for (p, n), v in labsum.items()}},
    "uganda": {"anchor_date": str(UG_DATE), "cum_cases": UG_C, "cum_deaths": UG_D,
               "last_new_case": last_new,
               "poe_exposed_share": exposed/tot, "poe_total_weekly": tot, "poe_exposed_weekly": exposed},
    "horizons": [str(h) for h in H],
}
json.dump(frame, open(OUT, "w"), indent=1, ensure_ascii=False)
print("\nwrote", OUT)
