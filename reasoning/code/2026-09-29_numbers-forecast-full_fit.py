#!/usr/bin/env python3
"""
2026-09-29 DRC numbers forecast -- STAGE 1: evidence extraction and diagnostics.

Reads only in-repo files for every current-outbreak figure:
  data/processed/DRC_numerical_data_daily.csv        national cumulative confirmed cases / deaths
  data/spread-summaries/spread_summary.json          INSP SitRep narratives -> daily provincial case splits
  data/npi-summaries/npi_summary.json                INSP daily laboratory denominators by province

Writes reasoning/code/2026-09-29_numbers-forecast-full_frame.json, which is the ONLY input the
model script consumes for outbreak numbers.  No forecast values are produced here.

Run:  python3 reasoning/code/2026-09-29_numbers-forecast-full_fit.py
"""
import csv
import datetime as dt
import json
import math
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "reasoning", "code", "2026-09-29_numbers-forecast-full_frame.json")

FORECAST_DATE = dt.date(2026, 9, 29)
CUTOFF = "2026-09-29T01:00Z"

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

    Each INSP SitRep sentence starts 'INSP's situation report N<num> for the reporting day of
    <date> records <N> new confirmed cases ...'.  The provincial clause always precedes the first
    mention of 'health zone'/'health area' (the affected-health-zone tally), so the search window
    is truncated there to avoid picking up 'Tshopo 7 of 23'-style denominators.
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
            # the laboratory sentences contain ';' inside '(34 positive; 29.3%)', so they are
            # located by their opening phrase and read as a bounded window instead of split.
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
        body = s[m.end():]            # drop the '... 2026' date prefix so the year is not read as a count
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


# -------------------------------------------------------------------------- main frame
def main():
    C, D = load_series()
    anchor_date = max(d for d in set(C) | set(D))
    anchor_cases, anchor_deaths = C[anchor_date], D[anchor_date]

    # four Sundays strictly after forecast_date
    horizons, d = [], FORECAST_DATE + dt.timedelta(days=1)
    while len(horizons) < 4:
        if d.weekday() == 6:
            horizons.append(d)
            d += dt.timedelta(days=7)
        else:
            d += dt.timedelta(days=1)

    # anchor-aligned non-overlapping 7-day blocks ending at the anchor
    blocks = []
    for k in range(11, -1, -1):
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
        """OLS slope of log(value) on block index, plus the fitted level at the last index."""
        n = len(vals)
        y = [math.log(v) for v in vals]
        xs = list(range(n))
        mx, my = mean(xs), mean(y)
        sxy = sum((xs[i] - mx) * (y[i] - my) for i in range(n))
        sxx = sum((x - mx) ** 2 for x in xs)
        b = sxy / sxx
        return b, math.exp(my + b * (xs[-1] - mx))

    fits = {}
    for w in (4, 5, 6, 8, 10):
        if len(blocks) >= w:
            rc, lc = loglin([b["cases"] for b in blocks[-w:]])
            rd_, ld = loglin([b["deaths"] for b in blocks[-w:]])
            fits[f"last{w}"] = {"cases_r": round(rc, 4), "cases_level": round(lc, 1),
                                "deaths_r": round(rd_, 4), "deaths_level": round(ld, 1)}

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
    lab_anchor, lA = lab_week(anchor_date)
    lab_prev, lP = lab_week(anchor_date - dt.timedelta(days=7))

    # denominator test (Tambe 2026 thresholds: 5 pp positivity, 20% volume) + Chiu-Ndeffo-Mbah index.
    # Positivity and volume are computed only over days on which BOTH the provincial case split and
    # the provincial laboratory denominator were published, so the two windows are matched.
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
        if p in ("South Kivu", "Sud Ubangi"):
            continue
        ca, cp = prov_anchor.get(p, 0), prov_prev.get(p, 0)
        rec = {"cases_anchor_week": ca, "cases_prev_week": cp}
        mca, mva, na = matched(anchor_date, p)
        mcp, mvp, npv = matched(anchor_date - dt.timedelta(days=7), p)
        rec.update({"matched_days_anchor": na, "matched_days_prev": npv,
                    "matched_cases_anchor": mca, "matched_samples_anchor": mva,
                    "matched_cases_prev": mcp, "matched_samples_prev": mvp})
        if mva > 0 and mvp > 0 and na and npv:
            pa, pp = mca / mva, mcp / mvp
            ra, rp = mca / na, mcp / npv          # cases per day
            va, vp = mva / na, mvp / npv          # samples per day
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

    # national matched denominator test
    nat_ca = sum(v for k, v in lab_anchor.items() if k != "national")
    nat_cp = sum(v for k, v in lab_prev.items() if k != "national")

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
        "kappa_trailing": {
            "7d": round((D[anchor_date] - D[anchor_date - dt.timedelta(days=7)]) /
                        (C[anchor_date] - C[anchor_date - dt.timedelta(days=7)]), 4),
            "14d": round((D[anchor_date] - D[anchor_date - dt.timedelta(days=14)]) /
                         (C[anchor_date] - C[anchor_date - dt.timedelta(days=14)]), 4),
            "21d": round((D[anchor_date] - D[anchor_date - dt.timedelta(days=21)]) /
                         (C[anchor_date] - C[anchor_date - dt.timedelta(days=21)]), 4),
            "28d": round((D[anchor_date] - D[anchor_date - dt.timedelta(days=28)]) /
                         (C[anchor_date] - C[anchor_date - dt.timedelta(days=28)]), 4),
        },
        "provincial_cases_anchor_week": prov_anchor,
        "provincial_cases_prev_week": prov_prev,
        "provincial_split_days_anchor_week": nA,
        "provincial_split_days_prev_week": nP,
        "provincial_split_sum_check": sum(prov_anchor.values()),
        "lab_samples_anchor_week": lab_anchor,
        "lab_samples_prev_week": lab_prev,
        "lab_days_anchor_week": lA,
        "lab_days_prev_week": lP,
        "denominator_test": denom,
        "national_matched_samples_anchor_week": nat_ca,
        "national_matched_samples_prev_week": nat_cp,
        "unparsed_sitrep_days": dropped,
    }
    json.dump(frame, open(OUT, "w"), indent=1, sort_keys=False)

    # ------------------------------------------------------------------ console report
    print(f"anchor {anchor_date} cases={anchor_cases} deaths={anchor_deaths} "
          f"cumCFR={frame['anchor_cfr_pct']}%")
    print("horizons:", [(h["horizon"], h["date"], h["days_from_anchor"]) for h in frame["horizons"]])
    print("\nanchor-aligned 7-day blocks")
    for i, b in enumerate(blocks):
        r = f"{math.exp(lr[i-1]):.3f}" if i else "   . "
        rd_ = f"{math.exp(lrd[i-1]):.3f}" if i else "   . "
        print(f"  {b['end']}  cases {b['cases']:4d} (x{r})   deaths {b['deaths']:4d} (x{rd_})  kappa {b['kappa']:.3f}")
    print("\nmean log weekly case ratio:", frame["mean_log_ratio_cases"])
    print("mean log weekly death ratio:", frame["mean_log_ratio_deaths"])
    print("sd(log weekly case ratio) last8 =", frame["sd_log_ratio_cases_last8"],
          " all =", frame["sd_log_ratio_cases_all"])
    print("log-linear fits:", json.dumps(fits))
    print("kappa trailing:", frame["kappa_trailing"])
    print(f"\nprovincial split: anchor week {nA}/7 days parsed, sum={sum(prov_anchor.values())} "
          f"(national block {blocks[-1]['cases']}); prev week {nP}/7 days, sum={sum(prov_prev.values())} "
          f"(national block {blocks[-2]['cases']})")
    print("  anchor week:", prov_anchor)
    print("  prev   week:", prov_prev)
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
    print("\nunparsed sitrep days (provincial split dropped):", dropped)
    print("\nframe written to", OUT)


if __name__ == "__main__":
    main()
