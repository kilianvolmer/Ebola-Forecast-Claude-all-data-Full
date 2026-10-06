#!/usr/bin/env python3
"""
2026-10-06 DRC numbers forecast -- STAGE 1: evidence extraction and diagnostics.

Every current-outbreak figure is read from in-repo files only:
  data/processed/DRC_numerical_data_daily.csv   national cumulative confirmed cases / deaths
  data/spread-summaries/spread_summary.json     INSP SitRep narratives -> daily provincial case splits
  data/npi-summaries/npi_summary.json           INSP daily laboratory denominators by province

Writes reasoning/code/2026-10-06_numbers-forecast-full_frame.json -- the ONLY source of outbreak
numbers that the model script consumes.  No forecast values are produced here.

Also scores the previous run (forecasts/numbers/2026-09-29_full.csv) against what has since been
observed, including a partial score of its +1 horizon (2026-10-04, series only runs to 2026-10-02).

Run:  python3 reasoning/code/2026-10-06_numbers-forecast-full_fit.py
"""
import csv
import datetime as dt
import json
import math
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "reasoning", "code", "2026-10-06_numbers-forecast-full_frame.json")

FORECAST_DATE = dt.date(2026, 10, 6)
CUTOFF = "2026-10-06T00:00:00Z"
PREV_CSV = os.path.join(ROOT, "forecasts", "numbers", "2026-09-29_full.csv")


# ----------------------------------------------------------------------------- series
def load_series():
    path = os.path.join(ROOT, "data", "processed", "DRC_numerical_data_daily.csv")
    C, D = {}, {}
    for r in csv.DictReader(open(path)):
        if r["nom"] != "DRC":
            continue
        d = dt.date.fromisoformat(r["date"])
        if d > FORECAST_DATE:                      # information cut-off guard
            continue
        if r["national_cumulative_confirmed_cases"]:
            C[d] = int(r["national_cumulative_confirmed_cases"])
        if r["national_cumulative_confirmed_deaths"]:
            D[d] = int(r["national_cumulative_confirmed_deaths"])
    return C, D


# ------------------------------------------------------- provincial daily case splits
MON = {"May": 5, "June": 6, "July": 7, "August": 8, "September": 9, "October": 10}
CANON = {
    "Ituri": "Ituri", "North Kivu": "North Kivu",
    "Haut-Uélé": "Haut-Uele", "Haut-Uele": "Haut-Uele",
    "Tshopo": "Tshopo",
    "Bas-Uélé": "Bas-Uele", "Bas-Uele": "Bas-Uele", "Bas Uélé": "Bas-Uele", "Bas Uele": "Bas-Uele",
    "South Kivu": "South Kivu",
    "Sud Ubangi": "Sud Ubangi", "Sud-Ubangi": "Sud Ubangi",
}


def parse_provincial_splits():
    """Parse the per-SitRep 'new cases by province' clause out of the national spread narrative.

    Only days whose provincial split sums exactly to the reported national daily total are kept.
    """
    path = os.path.join(ROOT, "data", "spread-summaries", "spread_summary.json")
    j = json.load(open(path))
    nat = [r for r in j if r.get("country") == "DRC" and r.get("location_level") == "country"][0]
    text = nat["spread_description"]
    out, dropped = {}, []
    for c in re.split(r"(?=INSP's situation report N)", text)[1:]:
        m = re.match(r"INSP's situation report N°(\d+) for the reporting day of "
                     r"(\d{1,2}) (\w+) 2026 records ([\d,]+) new confirmed cases", c)
        if not m:
            continue
        day = dt.date(2026, MON[m.group(3)], int(m.group(2)))
        total = int(m.group(4).replace(",", ""))
        cut = len(c)
        for marker in (" health zone", " health area", "affected health"):
            k = c.find(marker)
            if k > 0:
                cut = min(cut, k)
        seg = c[:cut]
        counts = {}
        for p, cn in CANON.items():
            mm = re.search(re.escape(p) + r"\s*\((\d+)\)", seg) or \
                 re.search(re.escape(p) + r"\s+(\d+)(?!\s*of)", seg)
            if mm:
                counts[cn] = counts.get(cn, 0) + int(mm.group(1))
        if sum(counts.values()) == total and total > 0:
            out[day] = counts
        else:
            dropped.append((day.isoformat(), total, sum(counts.values())))
    return out, dropped


# ------------------------------------------------------------- provincial lab volumes
NUMWORD = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7,
           "eight": 8, "nine": 9, "ten": 10, "eleven": 11, "twelve": 12, "thirteen": 13,
           "fourteen": 14, "fifteen": 15, "sixteen": 16, "seventeen": 17, "eighteen": 18,
           "nineteen": 19, "twenty": 20, "thirty": 30}


def _num(tok):
    tok = tok.replace(" ", "").replace(",", "")
    if tok.isdigit():
        return int(tok)
    return NUMWORD.get(tok.lower())


def parse_lab_volumes():
    """Daily samples-analysed per province from the INSP laboratory sentences in npi_summary.json."""
    path = os.path.join(ROOT, "data", "npi-summaries", "npi_summary.json")
    j = json.load(open(path))
    sents = []

    def walk(o):
        if isinstance(o, dict):
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
        elif isinstance(o, str):
            for mm in re.finditer(r"INSP reported that on \d{1,2} \w+ 2026, ", o):
                seg = o[mm.start():mm.start() + 900]
                nxt = min([k for k in (seg.find(" INSP reported", 5), seg.find(" WHO reported", 5),
                                       seg.find(" Africa CDC", 5)) if k > 0] or [len(seg)])
                seg = seg[:nxt]
                if "sample" in seg:
                    sents.append(seg)

    walk(j)
    res = {}
    for s in sents:
        m = re.match(r"INSP reported that on (\d{1,2}) (\w+) 2026", s)
        if not m or m.group(2) not in MON:
            continue
        day = dt.date(2026, MON[m.group(2)], int(m.group(1)))
        body = s[m.end():]
        rec = {}
        NUM = r"([\d][\d ,]*|\b[a-z]+\b)"
        m0 = re.search(NUM + r" new samples were analysed", body)
        if m0:
            rec["national"] = _num(m0.group(1))
        pats = [
            (NUM + r" samples (?:were )?(?:received and )?analysed in Ituri", "Ituri"),
            (NUM + r" in North Kivu", "North Kivu"),
            (NUM + r"(?: samples)?(?: received and analysed)?(?: at the Isiro laboratory)? (?:for|in) Haut-Uele", "Haut-Uele"),
            (NUM + r"(?: samples)?(?: received and analysed)?(?: at the Isiro laboratory)? (?:for|in) Tshopo", "Tshopo"),
            (NUM + r"(?: samples)?(?: received and analysed)?(?: at the Isiro laboratory)? (?:for|in) Bas-Uele", "Bas-Uele"),
        ]
        for pat, prov in pats:
            mm = re.search(pat, body)
            if mm:
                v = _num(mm.group(1))
                if v is not None:
                    rec[prov] = v
        if rec:
            res[day] = rec
    return res


# ----------------------------------------------- provincial cumulative case/death series
def parse_provincial_cumulatives():
    """Provincial cumulative confirmed cases/deaths from the per-province INSP narratives.

    Used only to measure each province's OWN realised weekly kappa (= new confirmed deaths /
    new confirmed cases).  No clinical interpretation is placed on these ratios: they are
    ascertainment ratios of one reported stream against another.
    """
    path = os.path.join(ROOT, "data", "spread-summaries", "spread_summary.json")
    j = json.load(open(path))
    out = {}
    for name in ("Ituri", "North Kivu", "Haut-Uele"):
        key = {"Haut-Uele": "Haut-Uélé"}.get(name, name)
        recs = [r for r in j if r.get("province") == key and r.get("location_level") == "province"] \
            or [r for r in j if r.get("location") == key]
        if not recs:
            continue
        ser = {}
        for m in re.finditer(r"reporting day of (\d{1,2}) (\w+) 2026[^.]{0,400}?"
                             r"([\d,]+) cumulative confirmed cases and ([\d,]+) confirmed deaths",
                             recs[0]["spread_description"]):
            if m.group(2) not in MON:
                continue
            d = dt.date(2026, MON[m.group(2)], int(m.group(1)))
            ser[d] = (int(m.group(3).replace(",", "")), int(m.group(4).replace(",", "")))
        out[name] = ser
    return out


# ------------------------------------- national daily samples / positivity / death streams
def parse_national_daily():
    """Daily national samples analysed, positivity, and the community-vs-intra-CTE death split,
    read out of the national INSP SitRep narrative in spread_summary.json."""
    path = os.path.join(ROOT, "data", "spread-summaries", "spread_summary.json")
    j = json.load(open(path))
    nat = [r for r in j if r.get("country") == "DRC" and r.get("location_level") == "country"][0]
    text = nat["spread_description"]
    rows = {}
    for c in re.split(r"(?=INSP's situation report N)", text)[1:]:
        m = re.match(r"INSP's situation report N°(\d+) for the reporting day of "
                     r"(\d{1,2}) (\w+) 2026 records ([\d,]+) new confirmed cases", c)
        if not m or m.group(3) not in MON:
            continue
        day = dt.date(2026, MON[m.group(3)], int(m.group(2)))
        rec = {"new_cases": int(m.group(4).replace(",", ""))}
        mm = (re.search(r"([\d,]+) samples (?:were )?analysed[^.]{0,90}?\(?([\d.]+)% positivity", c)
              or re.search(r"of ([\d,]+) samples analysed[^.]{0,90}?\(([\d.]+)% positivity", c))
        if mm:
            rec["samples"] = int(mm.group(1).replace(",", ""))
            rec["positivity_pct"] = float(mm.group(2))
        mm = re.search(r"including ([\d,]+) community deaths? confirmed by post-mortem swab", c)
        if mm:
            rec["community_pm_deaths"] = int(mm.group(1).replace(",", ""))
        mm = re.search(r"(\d+) confirmed deaths of the day", c)
        if mm:
            rec["deaths_of_day"] = int(mm.group(1))
        rows[day] = rec
    return rows


# --------------------------------------------------------------- scoring previous run
def score_previous(C, D, anchor_date):
    """Score forecasts/numbers/2026-09-29_full.csv against the observed series.

    Its anchor was 2026-09-26 and its +1 horizon 2026-10-04, which the series does not yet reach,
    so the +1 row is scored two ways:
      (a) observed-to-date   : the realised increment 2026-09-27..2026-10-02 (6 of 8 days)
      (b) pace-extrapolated  : that increment scaled to the full 8-day block by observed daily pace
    """
    if not os.path.exists(PREV_CSV):
        return {"available": False}
    rows = list(csv.DictReader(open(PREV_CSV)))
    QCOLS = ["lo90", "lo80", "lo70", "lo60", "lo50", "lo40", "lo30", "lo20", "lo10",
             "median", "hi10", "hi20", "hi30", "hi40", "hi50", "hi60", "hi70", "hi80", "hi90"]
    QLEV = [5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60, 65, 70, 75, 80, 85, 90, 95]
    prev_anchor = dt.date.fromisoformat(rows[0]["anchor_date"])
    out = {"available": True, "prev_anchor_date": prev_anchor.isoformat(),
           "prev_anchor_cases": C[prev_anchor], "prev_anchor_deaths": D[prev_anchor],
           "series_runs_to": anchor_date.isoformat(), "rows": []}
    for r in rows:
        if r["type"] != "new" or r["horizon"] != "+1":
            continue
        hd = dt.date.fromisoformat(r["horizon_date"])
        full_days = (hd - prev_anchor).days
        obs_days = (anchor_date - prev_anchor).days
        series = C if r["metric"] == "cases" else D
        obs = series[anchor_date] - series[prev_anchor]
        pace = obs / obs_days
        extrap = obs + pace * (full_days - obs_days)
        qs = [float(r[c]) for c in QCOLS]

        def pit(x):
            """percentile of the forecast distribution at which x falls (linear in the 19 knots)"""
            if x <= qs[0]:
                return 5.0 * x / qs[0] if qs[0] > 0 else 0.0
            if x >= qs[-1]:
                return 95.0 + 5.0 * min(1.0, (x - qs[-1]) / max(1.0, qs[-1] * 0.2))
            for i in range(len(qs) - 1):
                if qs[i] <= x <= qs[i + 1]:
                    w = (x - qs[i]) / (qs[i + 1] - qs[i]) if qs[i + 1] > qs[i] else 0.0
                    return QLEV[i] + w * (QLEV[i + 1] - QLEV[i])
            return 50.0
        out["rows"].append({
            "metric": r["metric"], "horizon": r["horizon"], "horizon_date": r["horizon_date"],
            "forecast_block_days": full_days, "observed_days": obs_days,
            "median_forecast": float(r["median"]),
            "observed_to_date": obs,
            "observed_daily_pace": round(pace, 2),
            "forecast_daily_pace": round(float(r["median"]) / full_days, 2),
            "pace_extrapolated_block": round(extrap, 1),
            "pit_pct_observed_to_date_vs_prorated_median": round(
                100 * obs / (float(r["median"]) * obs_days / full_days), 1),
            "pit_pct_of_forecast_dist_extrapolated": round(pit(extrap), 1),
        })
    return out


# -------------------------------------------------------------------------- main frame
def main():
    C, D = load_series()
    anchor_date = max(d for d in set(C) | set(D))
    anchor_cases, anchor_deaths = C[anchor_date], D[anchor_date]

    horizons, d = [], FORECAST_DATE + dt.timedelta(days=1)
    while len(horizons) < 4:
        if d.weekday() == 6:
            horizons.append(d)
            d += dt.timedelta(days=7)
        else:
            d += dt.timedelta(days=1)

    blocks = []
    for k in range(12, -1, -1):
        e = anchor_date - dt.timedelta(days=7 * k)
        s = e - dt.timedelta(days=7)
        if s in C and e in C and s in D and e in D:
            blocks.append({"end": e.isoformat(), "cases": C[e] - C[s], "deaths": D[e] - D[s]})
    for b in blocks:
        b["kappa"] = round(b["deaths"] / b["cases"], 4)
    lr = [math.log(blocks[i]["cases"] / blocks[i - 1]["cases"]) for i in range(1, len(blocks))]
    lrd = [math.log(blocks[i]["deaths"] / blocks[i - 1]["deaths"]) for i in range(1, len(blocks))]

    def mean(x):
        return sum(x) / len(x)

    def sd(x):
        m = mean(x)
        return math.sqrt(sum((v - m) ** 2 for v in x) / (len(x) - 1))

    def loglin(vals):
        n = len(vals)
        y = [math.log(v) for v in vals]
        xs = list(range(n))
        mx, my = mean(xs), mean(y)
        sxy = sum((xs[i] - mx) * (y[i] - my) for i in range(n))
        sxx = sum((x - mx) ** 2 for x in xs)
        b = sxy / sxx
        resid = [y[i] - (my + b * (xs[i] - mx)) for i in range(n)]
        rsd = math.sqrt(sum(v * v for v in resid) / max(1, n - 2))
        return b, math.exp(my + b * (xs[-1] - mx)), rsd

    fits = {}
    for w in (3, 4, 5, 6, 8, 10):
        if len(blocks) >= w:
            rc, lc, sc = loglin([b["cases"] for b in blocks[-w:]])
            rd_, ld, sdd = loglin([b["deaths"] for b in blocks[-w:]])
            fits[f"last{w}"] = {"cases_r": round(rc, 4), "cases_level": round(lc, 1),
                                "cases_resid_sd": round(sc, 4),
                                "deaths_r": round(rd_, 4), "deaths_level": round(ld, 1),
                                "deaths_resid_sd": round(sdd, 4)}

    # WHO-style 21-day comparison on the same series
    def win(series, end, days):
        return series[end] - series[end - dt.timedelta(days=days)]
    w21_recent_c = win(C, anchor_date, 21)
    w21_prev_c = win(C, anchor_date - dt.timedelta(days=21), 21)
    w21_recent_d = win(D, anchor_date, 21)
    w21_prev_d = win(D, anchor_date - dt.timedelta(days=21), 21)
    who21 = {
        "cases_recent21": w21_recent_c, "cases_prev21": w21_prev_c,
        "cases_change_pct": round(100 * (w21_recent_c / w21_prev_c - 1), 1),
        "cases_r_per_week": round(math.log(w21_recent_c / w21_prev_c) / 3, 4),
        "deaths_recent21": w21_recent_d, "deaths_prev21": w21_prev_d,
        "deaths_change_pct": round(100 * (w21_recent_d / w21_prev_d - 1), 1),
        "deaths_r_per_week": round(math.log(w21_recent_d / w21_prev_d) / 3, 4),
    }

    splits, dropped = parse_provincial_splits()
    labs = parse_lab_volumes()

    def prov_week(end):
        acc, days = {}, 0
        for k in range(7):
            day = end - dt.timedelta(days=k)
            if day in splits:
                days += 1
                for p, v in splits[day].items():
                    acc[p] = acc.get(p, 0) + v
        return acc, days

    def lab_week(end):
        acc, days = {}, 0
        for k in range(7):
            day = end - dt.timedelta(days=k)
            if day in labs:
                days += 1
                for p, v in labs[day].items():
                    acc[p] = acc.get(p, 0) + v
        return acc, days

    prov_anchor, nA = prov_week(anchor_date)
    prov_prev, nP = prov_week(anchor_date - dt.timedelta(days=7))
    prov_prev2, nP2 = prov_week(anchor_date - dt.timedelta(days=14))
    lab_anchor, lA = lab_week(anchor_date)
    lab_prev, lP = lab_week(anchor_date - dt.timedelta(days=7))

    def matched(end, prov):
        s_cases = s_lab = n = 0
        for k in range(7):
            day = end - dt.timedelta(days=k)
            if day in splits and day in labs and prov in labs[day]:
                n += 1
                s_cases += splits[day].get(prov, 0)
                s_lab += labs[day][prov]
        return s_cases, s_lab, n

    denom = {}
    for p in set(prov_anchor) | set(prov_prev):
        if p in ("South Kivu",):
            continue
        ca, cp = prov_anchor.get(p, 0), prov_prev.get(p, 0)
        rec = {"cases_anchor_week": ca, "cases_prev_week": cp,
               "cases_prev2_week": prov_prev2.get(p, 0)}
        mca, mva, na = matched(anchor_date, p)
        mcp, mvp, npv = matched(anchor_date - dt.timedelta(days=7), p)
        rec.update({"matched_days_anchor": na, "matched_days_prev": npv,
                    "matched_cases_anchor": mca, "matched_samples_anchor": mva,
                    "matched_cases_prev": mcp, "matched_samples_prev": mvp})
        if mva > 0 and mvp > 0 and na and npv:
            pa, pp = mca / mva, mcp / mvp
            ra, rp = mca / na, mcp / npv
            va, vp = mva / na, mvp / npv
            rec.update({
                "positivity_anchor": round(100 * pa, 2), "positivity_prev": round(100 * pp, 2),
                "positivity_change_pp": round(100 * (pa - pp), 2),
                "samples_per_day_anchor": round(va, 1), "samples_per_day_prev": round(vp, 1),
                "volume_change_pct": round(100 * (va / vp - 1), 1),
                "chiu_index_anchor": round(math.sqrt(pa * ra), 4),
                "chiu_index_prev": round(math.sqrt(pp * rp), 4) if pp > 0 else None,
                "chiu_change_pct": (round(100 * (math.sqrt(pa * ra) / math.sqrt(pp * rp) - 1), 1)
                                    if pp > 0 and rp > 0 else None),
                "reported_change_pct": round(100 * (ca / cp - 1), 1) if cp else None,
            })
        denom[p] = rec

    nat_ca = sum(v for k, v in lab_anchor.items() if k != "national")
    nat_cp = sum(v for k, v in lab_prev.items() if k != "national")

    # ---- provincial weekly case blocks (only weeks whose 7 SitRep days all parse are kept) ----
    PROVS = ["Ituri", "North Kivu", "Haut-Uele", "Tshopo", "Bas-Uele", "Sud Ubangi"]
    prov_blocks = []
    for k in range(7, -1, -1):
        e = anchor_date - dt.timedelta(days=7 * k)
        acc, n = {}, 0
        for jd in range(7):
            day = e - dt.timedelta(days=jd)
            if day in splits:
                n += 1
                for p_, v in splits[day].items():
                    acc[p_] = acc.get(p_, 0) + v
        prov_blocks.append({"end": e.isoformat(), "days_parsed": n,
                            "counts": {p_: acc.get(p_, 0) for p_ in PROVS},
                            "total": sum(acc.values()), "complete": n == 7})

    # ---- provincial realised weekly kappa, from each province's own cumulative series ----
    prov_cum = parse_provincial_cumulatives()
    prov_kappa = {}
    for name, ser in prov_cum.items():
        rows = []
        for e in sorted(ser):
            s_ = e - dt.timedelta(days=7)
            if s_ in ser:
                dc = ser[e][0] - ser[s_][0]
                dd = ser[e][1] - ser[s_][1]
                if dc > 0:
                    rows.append({"end": e.isoformat(), "cases": dc, "deaths": dd,
                                 "kappa": round(dd / dc, 4)})
        prov_kappa[name] = rows[-8:]

    # anchor-week provincial deaths: measured where the province publishes a cumulative pair,
    # Ituri taken as the national residual (its own series has no 25 Sep point).
    aw = {}
    for name, ser in prov_cum.items():
        e, s_ = anchor_date, anchor_date - dt.timedelta(days=7)
        if e in ser and s_ in ser:
            aw[name] = {"cases": ser[e][0] - ser[s_][0], "deaths": ser[e][1] - ser[s_][1]}
    known_d = sum(v["deaths"] for v in aw.values())
    aw["Ituri_residual"] = {"cases": prov_anchor.get("Ituri", 0),
                            "deaths": blocks[-1]["deaths"] - known_d,
                            "note": "national block deaths minus the provinces with own series"}
    if prov_anchor.get("Ituri"):
        aw["Ituri_residual"]["kappa"] = round(aw["Ituri_residual"]["deaths"] / prov_anchor["Ituri"], 4)

    # ---- national daily samples / positivity / death-stream split ----
    nd = parse_national_daily()
    daily = []
    for jd in range(13, -1, -1):
        day = anchor_date - dt.timedelta(days=jd)
        if day in nd:
            r_ = dict(nd[day]); r_["date"] = day.isoformat()
            daily.append(r_)
    def wsum(end, *keys):
        """Sum the named fields over the 7 reporting days ending `end`, counting only the days on
        which EVERY named field is present, so the ratio of two sums is always matched-day."""
        tot = {k_: 0 for k_ in keys}
        n = 0
        for jd in range(7):
            day = end - dt.timedelta(days=jd)
            r_ = nd.get(day)
            if r_ and all(k_ in r_ for k_ in keys):
                n += 1
                for k_ in keys:
                    tot[k_] += r_[k_]
        tot["days"] = n
        return tot

    stream = {}
    for label, end in (("anchor_week", anchor_date),
                       ("prev_week", anchor_date - dt.timedelta(days=7))):
        ds = wsum(end, "community_pm_deaths", "deaths_of_day")
        sp = wsum(end, "samples", "new_cases")
        stream[label] = {
            "matched_death_days": ds["days"],
            "community_pm_deaths": ds["community_pm_deaths"],
            "deaths_of_day": ds["deaths_of_day"],
            "community_share_pct": (round(100 * ds["community_pm_deaths"] / ds["deaths_of_day"], 1)
                                    if ds["deaths_of_day"] else None),
            "matched_sample_days": sp["days"],
            "samples": sp["samples"], "cases_on_sample_days": sp["new_cases"],
            "positivity_pct": (round(100 * sp["new_cases"] / sp["samples"], 2)
                               if sp["samples"] else None),
        }

    prev_score = score_previous(C, D, anchor_date)

    frame = {
        "forecast_date": FORECAST_DATE.isoformat(),
        "information_cutoff": CUTOFF,
        "country": "DRC",
        "anchor_date": anchor_date.isoformat(),
        "anchor_cases": anchor_cases,
        "anchor_deaths": anchor_deaths,
        "anchor_cfr_pct": round(100 * anchor_deaths / anchor_cases, 2),
        "horizons": [{"horizon": f"+{i+1}", "date": h.isoformat(),
                      "days_from_anchor": (h - anchor_date).days}
                     for i, h in enumerate(horizons)],
        "blocks": blocks,
        "log_ratio_cases": [round(v, 4) for v in lr],
        "log_ratio_deaths": [round(v, 4) for v in lrd],
        "sd_log_ratio_cases_all": round(sd(lr), 4),
        "sd_log_ratio_cases_last8": round(sd(lr[-8:]), 4),
        "sd_log_ratio_deaths_last8": round(sd(lrd[-8:]), 4),
        "mean_log_ratio_cases": {f"last{k}": round(mean(lr[-k:]), 4) for k in (1, 2, 3, 4, 5, 8)},
        "mean_log_ratio_deaths": {f"last{k}": round(mean(lrd[-k:]), 4) for k in (1, 2, 3, 4, 5, 8)},
        "loglinear_fits": fits,
        "who21_comparison": who21,
        "kappa_trailing": {
            f"{k}d": round((D[anchor_date] - D[anchor_date - dt.timedelta(days=k)]) /
                           (C[anchor_date] - C[anchor_date - dt.timedelta(days=k)]), 4)
            for k in (7, 14, 21, 28)
        },
        "provincial_cases_anchor_week": prov_anchor,
        "provincial_cases_prev_week": prov_prev,
        "provincial_cases_prev2_week": prov_prev2,
        "provincial_split_days": {"anchor": nA, "prev": nP, "prev2": nP2},
        "provincial_split_sum_check": sum(prov_anchor.values()),
        "lab_samples_anchor_week": lab_anchor,
        "lab_samples_prev_week": lab_prev,
        "lab_days_anchor_week": lA,
        "lab_days_prev_week": lP,
        "denominator_test": denom,
        "national_matched_samples_anchor_week": nat_ca,
        "national_matched_samples_prev_week": nat_cp,
        "unparsed_sitrep_days": dropped,
        "provincial_blocks": prov_blocks,
        "provincial_weekly_kappa": prov_kappa,
        "anchor_week_provincial_deaths": aw,
        "national_daily_recent": daily,
        "death_stream_split": stream,
        "previous_run_score": prev_score,
    }
    json.dump(frame, open(OUT, "w"), indent=1, sort_keys=False)

    # ------------------------------------------------------------------ console report
    print(f"anchor {anchor_date} ({anchor_date.strftime('%A')}) cases={anchor_cases} "
          f"deaths={anchor_deaths} cumCFR={frame['anchor_cfr_pct']}%")
    print("horizons:", [(h["horizon"], h["date"], h["days_from_anchor"]) for h in frame["horizons"]])
    print("\nanchor-aligned 7-day blocks (end dates are Fridays)")
    for i, b in enumerate(blocks):
        r = f"{math.exp(lr[i-1]):.3f}" if i else "   . "
        rd_ = f"{math.exp(lrd[i-1]):.3f}" if i else "   . "
        print(f"  {b['end']}  cases {b['cases']:4d} (x{r})   deaths {b['deaths']:4d} (x{rd_})  kappa {b['kappa']:.3f}")
    print("\nmean log weekly case ratio:", frame["mean_log_ratio_cases"])
    print("mean log weekly death ratio:", frame["mean_log_ratio_deaths"])
    print("sd(log weekly case ratio) last8 =", frame["sd_log_ratio_cases_last8"],
          " all =", frame["sd_log_ratio_cases_all"],
          " deaths last8 =", frame["sd_log_ratio_deaths_last8"])
    print("\nlog-linear fits:")
    for k, v in fits.items():
        print("  ", k, v)
    print("\nWHO-style 21-day comparison:", json.dumps(who21))
    print("kappa trailing:", frame["kappa_trailing"])
    print(f"\nprovincial split: anchor week {nA}/7 days parsed, sum={sum(prov_anchor.values())} "
          f"(national block {blocks[-1]['cases']}); prev week {nP}/7 days, sum={sum(prov_prev.values())} "
          f"(national block {blocks[-2]['cases']})")
    print("  anchor week:", prov_anchor)
    print("  prev   week:", prov_prev)
    print("  prev2  week:", prov_prev2)
    print("\ndenominator test (samples, positivity, Chiu index):")
    for p, r in sorted(denom.items(), key=lambda kv: -kv[1]["cases_anchor_week"]):
        if r.get("positivity_anchor") is None:
            print(f"  {p:12s} cases {r['cases_prev_week']:4d} -> {r['cases_anchor_week']:4d}  (no lab denominator)")
            continue
        chiu = r['chiu_change_pct']
        chiu_s = f"{chiu:+6.1f}%" if chiu is not None else "   n/a"
        print(f"  {p:12s} cases {r['cases_prev_week']:4d} -> {r['cases_anchor_week']:4d} "
              f"({r['reported_change_pct']:+6.1f}%)  [{r['matched_days_prev']}d/{r['matched_days_anchor']}d matched]  "
              f"samples/day {r['samples_per_day_prev']:6.1f} -> {r['samples_per_day_anchor']:6.1f} "
              f"({r['volume_change_pct']:+5.1f}%)  pos {r['positivity_prev']:5.2f}% -> "
              f"{r['positivity_anchor']:5.2f}% ({r['positivity_change_pp']:+5.2f} pp)  Chiu {chiu_s}")
    print(f"  national matched samples: prev week {nat_cp}, anchor week {nat_ca}")
    print("\nunparsed sitrep days (provincial split dropped):", dropped[-6:])
    print("\nprovincial weekly case blocks (complete weeks only are usable):")
    for b in prov_blocks:
        flag = "" if b["complete"] else "   <-- INCOMPLETE, not usable"
        print(f"  {b['end']} [{b['days_parsed']}/7] " +
              "  ".join(f"{k}:{v}" for k, v in b["counts"].items()) +
              f"  total {b['total']}{flag}")
    print("\nprovincial realised weekly kappa (own cumulative series), last few:")
    for name, rows in prov_kappa.items():
        print(f"  {name}: " + ", ".join(f"{r['end']} {r['deaths']}/{r['cases']}={r['kappa']:.3f}" for r in rows[-4:]))
    print("  anchor-week provincial deaths:", json.dumps(aw))
    print("\ndeath-stream split (community post-mortem vs all confirmed deaths of the day):")
    print("  ", json.dumps(stream))
    print("\nnational daily samples / positivity (last 14 reporting days):")
    for r_ in daily:
        print(f"   {r_['date']} cases {r_.get('new_cases'):3d} samples {str(r_.get('samples')):>5s} "
              f"pos {str(r_.get('positivity_pct')):>5s}%  communityPM {str(r_.get('community_pm_deaths')):>3s} "
              f" deaths {str(r_.get('deaths_of_day')):>3s}")

    print("\n--- scoring of the previous run (2026-09-29) ---")
    if prev_score["available"]:
        print(f"  prev anchor {prev_score['prev_anchor_date']}: "
              f"cases {prev_score['prev_anchor_cases']}, deaths {prev_score['prev_anchor_deaths']}")
        for r in prev_score["rows"]:
            print(f"  {r['metric']:6s} {r['horizon']} ({r['horizon_date']}, {r['forecast_block_days']}d block): "
                  f"median {r['median_forecast']:.0f} ({r['forecast_daily_pace']}/d) vs observed "
                  f"{r['observed_to_date']} in {r['observed_days']}d ({r['observed_daily_pace']}/d) "
                  f"-> pace-extrapolated {r['pace_extrapolated_block']}, "
                  f"which sits at the ~{r['pit_pct_of_forecast_dist_extrapolated']}th pct of that forecast")
    print("\nframe written to", OUT)


if __name__ == "__main__":
    main()
