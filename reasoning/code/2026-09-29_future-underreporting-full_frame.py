#!/usr/bin/env python3
"""
Frame builder for the 2026-09-29 DRC late-reporting (backfill) nowcast.

Reads ONLY in-repo current-outbreak sources and writes
reasoning/2026-09-29_future-underreporting-full_frame.json, which the model
script consumes.  Nothing here is typed in by hand except the dates fixed by
the pipeline runtime contract; every count is derived from

  * data/processed/DRC_numerical_data_daily.csv   (cumulative confirmed cases/deaths)
  * data/spread-summaries/spread_summary.json     (per-SitRep national daily split:
                                                   community post-mortem deaths vs
                                                   intra-treatment-centre deaths)
  * data/context-summaries/context_summary.json   (daily national samples analysed
                                                   and positives, for the
                                                   "confirmations == same-day lab
                                                   positives" identity check)
"""
import csv
import datetime as dt
import json
import os
import re
from collections import OrderedDict

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
OUT = os.path.join(ROOT, "reasoning", "code", "2026-09-29_future-underreporting-full_frame.json")

# ---------------------------------------------------------------- contract
FORECAST_DATE = dt.date(2026, 9, 29)          # pipeline runtime contract
CUTOFF = "2026-09-29T01:00Z"                  # shared issue time
COUNTRY = "DRC"

# current_week_ending = latest Sunday on or before forecast_date
CURRENT_WEEK_ENDING = FORECAST_DATE - dt.timedelta(days=(FORECAST_DATE.weekday() + 1) % 7)
assert CURRENT_WEEK_ENDING.weekday() == 6, CURRENT_WEEK_ENDING
COHORT_MONDAY = CURRENT_WEEK_ENDING - dt.timedelta(days=6)

HORIZON_WEEK_ENDINGS = {k: (CURRENT_WEEK_ENDING + dt.timedelta(days=7 * k)).isoformat()
                        for k in range(0, 5)}

# ---------------------------------------------------------------- daily series
def read_series():
    path = os.path.join(ROOT, "data", "processed", "DRC_numerical_data_daily.csv")
    rows = list(csv.DictReader(open(path)))
    cases, deaths = OrderedDict(), OrderedDict()
    for r in rows:
        d = dt.date.fromisoformat(r["date"])
        c = r["national_cumulative_confirmed_cases"]
        k = r["national_cumulative_confirmed_deaths"]
        if c:
            cases[d] = int(c)
        if k:
            deaths[d] = int(k)
    return cases, deaths


def week_end(d):
    return d + dt.timedelta(days=(6 - d.weekday()))


def weekly_increments(cum):
    """Weekly total of new reports, allocating each observed jump to the week of
    the later data day.  Gaps in the daily series are therefore absorbed into the
    week that contains the next observation, which is what the published weekly
    totals do as well."""
    days = sorted(cum)
    out, last = {}, None
    for d in days:
        if last is not None:
            out[week_end(d)] = out.get(week_end(d), 0) + (cum[d] - cum[last])
        last = d
    return out


# ------------------------------------------- per-SitRep national death split
NAT_RX = re.compile(
    r"situation report N°(\d+) for the reporting day of (\d{1,2} \w+ 2026) records "
    r"([\d, ]+) new confirmed cases?(?: of Bundibugyo virus disease)? nationally"
)
MONTHS = {m: i + 1 for i, m in enumerate(
    ["January", "February", "March", "April", "May", "June", "July", "August",
     "September", "October", "November", "December"])}
NUMWORD = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6,
           "seven": 7, "eight": 8, "nine": 9, "ten": 10, "eleven": 11, "twelve": 12}


def _num(tok):
    tok = tok.strip().replace(",", "").replace(" ", "")
    if tok.isdigit():
        return int(tok)
    return NUMWORD.get(tok.lower())


def national_daily_split():
    """Community post-mortem deaths and intra-treatment-centre deaths per SitRep
    data day, parsed out of the narrative national lines of spread_summary.json."""
    j = json.load(open(os.path.join(ROOT, "data", "spread-summaries", "spread_summary.json")))
    out = {}
    for rec in j:
        for s in re.split(r"(?<=[.!?])\s+", rec["spread_description"]):
            m = NAT_RX.search(s)
            if not m:
                continue
            day, month, year = m.group(2).split()
            date = dt.date(int(year), MONTHS[month], int(day))
            newc = _num(m.group(3))
            cpm = re.search(r"([\w,]+) community deaths? confirmed by post-mortem swab", s)
            cte = re.search(r"([\w,]+) (?:confirmed )?intra-CTE (?:confirmed )?deaths?", s)
            if cte is None:
                cte = re.search(r"([\w,]+) further confirmed deaths? occurred in treatment centres", s)
            rowd = {"sitrep": int(m.group(1)), "new_cases": newc}
            if cpm:
                rowd["community_pm_deaths"] = _num(cpm.group(1))
            if cte:
                rowd["cte_deaths"] = _num(cte.group(1))
            tot = re.search(r"(?:giving|for) ([\w,]+) confirmed deaths for the day", s) or \
                  re.search(r"for ([\w,]+) confirmed deaths of the day", s)
            if tot:
                rowd["new_deaths_stated"] = _num(tot.group(1))
            out[date] = rowd
    return out


# --------------------------------------- daily national samples and positives
POS_RX = re.compile(
    r"national positivity of ([\d.]+)% on ([\d ]+) samples analysed")
POS_RX2 = re.compile(
    r"([\d.]+)% nationally \(([\d ]+) positives among ([\d ]+) samples")


# provincial forms, e.g. "25.2% in Ituri (38 positives among 151 samples received and
# analysed)", "12.1% in North Kivu (14 of 116)", "26.3% in Haut-Uele (five of 19 ...)"
PROV_A = re.compile(r"in (Ituri|North Kivu|Haut-Uele|Tshopo|Bas-Uele|Sud Ubangi) "
                    r"\(([\w ]+?) positives? among ([\d ]+) samples")
PROV_B = re.compile(r"in (Ituri|North Kivu|Haut-Uele|Tshopo|Bas-Uele|Sud Ubangi) "
                    r"\(([\w ]+?) of (\w+)")
ALLNEG = re.compile(r"(Ituri|North Kivu|Haut-Uele|Tshopo|Bas-Uele)'s ([\w ]+?) samples? "
                    r"(?:and [\w'\- ]+? samples? )?all return(?:ing|ed) negative")
ONENEG = re.compile(r"the (?:single|one) (?:Bas-Uele |Tshopo |Haut-Uele |Sud Ubangi )?sample"
                    r"[\w ,]*? being negative")


def national_lab_days():
    """Daily national samples analysed and positives.  Two publication forms are
    parsed: the national one-liner (23-26 Sep) and the province-by-province form
    (13, 19, 20, 21 Sep).  Both come from INSP via
    data/context-summaries/context_summary.json."""
    j = json.load(open(os.path.join(ROOT, "data", "context-summaries", "context_summary.json")))
    out = {}
    for rec in j:
        if rec.get("category") != "surveillance_data_quality":
            continue
        for s in re.split(r"(?<=[.!?])\s+", rec["context_description"]):
            if "positivity" not in s:
                continue
            # a sentence may carry two days ("... on 20 September ...; on 21 September ...")
            for chunk in re.split(r";\s*(?=on \d{1,2} September)", s):
                dm = re.search(r"on (\d{1,2}) September 2026", chunk) or \
                     re.search(r"on (\d{1,2}) September", chunk)
                if not dm:
                    continue
                date = dt.date(2026, 9, int(dm.group(1)))
                m = POS_RX.search(chunk)
                m2 = POS_RX2.search(chunk)
                if m2:
                    out[date] = {"samples": int(m2.group(3).replace(" ", "")),
                                 "positives": int(m2.group(2).replace(" ", "")),
                                 "positivity_pct": float(m2.group(1)),
                                 "form": "national"}
                    continue
                if m:
                    n = int(m.group(2).replace(" ", ""))
                    out[date] = {"samples": n, "positivity_pct": float(m.group(1)),
                                 "positives": round(n * float(m.group(1)) / 100.0),
                                 "form": "national"}
                    continue
                if date in out:
                    continue
                pos = samp = 0
                seen = set()
                for rx in (PROV_A, PROV_B):
                    for g in rx.finditer(chunk):
                        prov, p, n = g.group(1), _num(g.group(2)), _num(g.group(3))
                        if prov in seen or p is None or n is None:
                            continue
                        seen.add(prov)
                        pos += p
                        samp += n
                for g in ALLNEG.finditer(chunk):
                    n = _num(g.group(2))
                    if g.group(1) not in seen and n is not None:
                        seen.add(g.group(1))
                        samp += n
                if seen:
                    out[date] = {"samples": samp, "positives": pos, "provinces": sorted(seen),
                                 "form": "provincial_sum"}
    return out


def main():
    cases, deaths = read_series()
    anchor_date = max(max(cases), max(deaths))
    frame = {
        "forecast_date": FORECAST_DATE.isoformat(),
        "information_cutoff": CUTOFF,
        "country": COUNTRY,
        "anchor_date": anchor_date.isoformat(),
        "anchor": {"cases": cases[anchor_date], "deaths": deaths[anchor_date]},
        "current_week_ending": CURRENT_WEEK_ENDING.isoformat(),
        "cohort_monday": COHORT_MONDAY.isoformat(),
        "iso_week": CURRENT_WEEK_ENDING.strftime("%G-W%V"),
        "horizon_week_endings": HORIZON_WEEK_ENDINGS,
    }

    wc = weekly_increments(cases)
    wd = weekly_increments(deaths)
    frame["weekly_reported"] = [
        {"week_ending": w.isoformat(), "iso_week": w.strftime("%G-W%V"),
         "new_cases": wc[w], "new_deaths": wd.get(w, 0),
         "complete": w <= anchor_date and w != CURRENT_WEEK_ENDING}
        for w in sorted(wc)
    ]

    # Sunday share of a full reporting week (used only for the 7-day-equivalent
    # context volume, never for the delay distribution itself).
    sun = {"cases": [], "deaths": []}
    for w in sorted(wc):
        mon = w - dt.timedelta(days=6)
        sat = w - dt.timedelta(days=1)
        if not (mon - dt.timedelta(days=1) in cases and sat in cases and w in cases):
            continue
        if w < dt.date(2026, 8, 10) or w >= CURRENT_WEEK_ENDING:
            continue           # use the stable, post-scale-up weeks only
        tot_c = cases[w] - cases[mon - dt.timedelta(days=1)]
        sun_c = cases[w] - cases[sat]
        tot_d = deaths[w] - deaths[mon - dt.timedelta(days=1)]
        sun_d = deaths[w] - deaths[sat]
        sun["cases"].append({"week_ending": w.isoformat(), "share": sun_c / tot_c})
        sun["deaths"].append({"week_ending": w.isoformat(), "share": sun_d / tot_d})
    frame["sunday_share"] = {
        m: {"weeks": v, "mean": sum(x["share"] for x in v) / len(v)} for m, v in sun.items()}

    # cohort week, Mon -> anchor_date (the cut_0 data day)
    prev = COHORT_MONDAY - dt.timedelta(days=1)
    frame["cohort_week_observed"] = {
        "from": COHORT_MONDAY.isoformat(), "to": anchor_date.isoformat(),
        "days_observed": (anchor_date - COHORT_MONDAY).days + 1,
        "new_cases": cases[anchor_date] - cases[prev],
        "new_deaths": deaths[anchor_date] - deaths[prev],
    }
    # like-for-like Mon..Sat of the previous week
    pm, ps = COHORT_MONDAY - dt.timedelta(days=7), anchor_date - dt.timedelta(days=7)
    frame["previous_week_like_for_like"] = {
        "from": pm.isoformat(), "to": ps.isoformat(),
        "new_cases": cases[ps] - cases[pm - dt.timedelta(days=1)],
        "new_deaths": deaths[ps] - deaths[pm - dt.timedelta(days=1)],
    }

    split = national_daily_split()
    lab = national_lab_days()
    rows = []
    for k in range(0, 14):
        d = COHORT_MONDAY - dt.timedelta(days=7) + dt.timedelta(days=k)
        if d > anchor_date:
            break
        prevd = d - dt.timedelta(days=1)
        row = {"data_day": d.isoformat()}
        if d in cases and prevd in cases:
            row["new_cases_series"] = cases[d] - cases[prevd]
        if d in deaths and prevd in deaths:
            row["new_deaths_series"] = deaths[d] - deaths[prevd]
        row.update({k2: v for k2, v in split.get(d, {}).items()})
        if d in lab:
            row["lab_samples"] = lab[d]["samples"]
            row["lab_positives"] = lab[d]["positives"]
        rows.append(row)
    frame["daily_reconstruction"] = rows

    # identity check: national new confirmations == same-day national lab positives
    checks = [{"data_day": r["data_day"], "new_cases_series": r.get("new_cases_series"),
               "lab_positives": r.get("lab_positives")}
              for r in rows if r.get("lab_positives") is not None
              and r.get("new_cases_series") is not None]
    frame["lab_identity_check"] = {
        "rows": checks,
        "n_matched": sum(1 for c in checks if c["new_cases_series"] == c["lab_positives"]),
        "n": len(checks),
        "meaning": ("Where both are published the daily increase in national cumulative "
                    "confirmed cases equals the number of samples testing positive that same "
                    "day.  The national confirmed-case series is therefore a LABORATORY-RESULT-"
                    "DATE series: there is no national aggregation lag between a positive "
                    "result and its appearance in the cumulative total, and the whole "
                    "occurrence-to-report delay sits upstream of the result "
                    "(onset -> care-seeking or death -> specimen -> analysis)."),
    }

    # death composition, cohort week and the two preceding weeks
    comp = {}
    for label, (a, b) in {
        "W37": (dt.date(2026, 9, 7), dt.date(2026, 9, 13)),
        "W38": (dt.date(2026, 9, 14), dt.date(2026, 9, 20)),
        "W39_mon_sat": (COHORT_MONDAY, anchor_date),
    }.items():
        cpm = cte = nc = 0
        ok = True
        d = a
        while d <= b:
            s = split.get(d)
            if not s or "community_pm_deaths" not in s or "cte_deaths" not in s:
                ok = False
            else:
                cpm += s["community_pm_deaths"]
                cte += s["cte_deaths"]
                nc += s["new_cases"]
            d += dt.timedelta(days=1)
        comp[label] = {"complete": ok, "community_pm_deaths": cpm, "cte_deaths": cte,
                       "deaths_total": cpm + cte, "new_cases": nc,
                       "cte_share_of_deaths": (cte / (cpm + cte)) if cpm + cte else None,
                       "pm_share_of_confirmations": (cpm / nc) if nc else None}
    frame["death_composition"] = comp

    json.dump(frame, open(OUT, "w"), indent=1)
    print("wrote", OUT)
    print(json.dumps({k: frame[k] for k in
                      ["anchor_date", "anchor", "current_week_ending", "iso_week",
                       "cohort_week_observed", "previous_week_like_for_like",
                       "death_composition"]}, indent=1))
    print("sunday share means:", {m: round(frame["sunday_share"][m]["mean"], 5)
                                  for m in ("cases", "deaths")})
    print("lab identity:", frame["lab_identity_check"]["n_matched"], "/",
          frame["lab_identity_check"]["n"])
    for c in frame["lab_identity_check"]["rows"]:
        print("   ", c)


if __name__ == "__main__":
    main()
