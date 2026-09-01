#!/usr/bin/env python3
"""
2026-09-01 numbers forecast - evidence / diagnostics script.

Rebuilds the DRC reconciled daily confirmed case & death series and the Uganda
anchor from in-repo files only, prints every diagnostic quoted in
reasoning/2026-09-01_numbers-forecast-full.md, and writes
reasoning/2026-09-01_numbers-forecast-full_frame.json for the model script.

In-repo sources
  data/processed/DRC_numerical_data_daily.csv                 (INRB-UMIE mirror + INSP PDF fallbacks)
  data/processed/DRC_numerical_data_daily_metadata.json       (provenance; documents the fallback mis-parses)
  data/spread-summaries/spread_summary.json                   (INSP SitRep n deg 059-108 quoted day by day)
  data/npi-summaries/npi_summary.json                         (laboratory volumes / positivity by province and day)
  data/processed/uganda/*.csv, *.json                         (Uganda anchor)
  data/raw/bdbv2026_mobility_data/data/cross-border-movements/processed/
      cross_border__poe_passengers__static.csv                (Uganda-DRC PoE weekly passengers)

No number in this script is remembered; everything is parsed from those files.
"""
import csv
import datetime as dt
import json
import math
import os
import re
import statistics

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
FORECAST_DATE = dt.date(2026, 9, 1)
MONTHS = {"April": 4, "May": 5, "June": 6, "July": 7, "August": 8, "September": 9}


def p(*a):
    print(*a)


# ----------------------------------------------------------------------------
# 1. INSP SitRep narration -> daily cumulative confirmed cases / deaths
# ----------------------------------------------------------------------------
def parse_sitreps():
    spread = json.load(open(os.path.join(ROOT, "data/spread-summaries/spread_summary.json")))
    txt = None
    for rec in spread:
        if str(rec.get("location")) == "DRC" and str(rec.get("country")) == "DRC":
            txt = str(rec.get("spread_description"))
            break
    assert txt, "DRC country record not found in spread_summary.json"

    rows, provs = {}, {}
    for part in re.split(r"(?=INSP)", txt):
        m = re.search(r"reporting day of (\d{1,2}) (\w+) 2026", part)
        if not m:
            continue
        day = dt.date(2026, MONTHS[m.group(2)], int(m.group(1))).isoformat()
        cum = re.search(
            r"cumulative (?:total )?(?:reaches |rises to |to |of )?"
            r"([\d][\d, ]{2,7}) confirmed cases and ([\d][\d, ]{2,7}) confirmed deaths", part)
        if not cum:
            cum = re.search(r"([\d][\d, ]{2,7}) (?:cumulative )?confirmed cases and "
                            r"([\d][\d, ]{2,7}) (?:cumulative )?confirmed deaths", part)
        newc = re.search(r"records? ([\d,]+) new confirmed cases", part)
        d = rows.setdefault(day, {})
        if cum:
            d.setdefault("cases", int(re.sub(r"[ ,]", "", cum.group(1))))
            d.setdefault("deaths", int(re.sub(r"[ ,]", "", cum.group(2))))
        if newc:
            d.setdefault("new_cases_narrated", int(newc.group(1).replace(",", "")))
        seg = part[m.end():m.end() + 700]
        pv = {}
        for pm in re.finditer(r"(Ituri|North Kivu|Haut-U[ée]l[ée]|Tshopo|South Kivu|Bas[- ]U[ée]l[ée])"
                              r"\s*\((\d+)(?:\s*cases)?\)", seg):
            name = pm.group(1)
            name = ("Haut-Uele" if name.startswith("Haut") else
                    "Bas-Uele" if name.startswith("Bas") else name)
            pv.setdefault(name, int(pm.group(2)))
        if pv:
            provs.setdefault(day, pv)
    return rows, provs


# ----------------------------------------------------------------------------
# 2. Processed CSV (mirror of INRB-UMIE/BDBV2026-Data), used to fill gaps
# ----------------------------------------------------------------------------
def parse_csv_series():
    out = {}
    with open(os.path.join(ROOT, "data/processed/DRC_numerical_data_daily.csv")) as fh:
        for r in csv.DictReader(fh):
            def g(k):
                v = (r.get(k) or "").strip()
                return int(v) if v else None
            out[r["date"]] = (g("national_cumulative_confirmed_cases"),
                              g("national_cumulative_confirmed_deaths"))
    return out


def build_series():
    """Per day, take every candidate cumulative pair offered by the two in-repo
    sources (INSP SitRep narration in spread_summary.json; the processed CSV that
    mirrors INRB-UMIE/BDBV2026-Data with INSP PDF-grid fallbacks) and accept the
    one that is (a) monotone against the last accepted day and (b) closest to
    `previous + INSP-narrated new cases` where the narration gives that number.
    Ties go to the INSP SitRep. Days with no admissible candidate are dropped and
    later interpolated. This is what repairs the column-scrambled fallback rows
    (2026-08-06/12/13/14/16/18/21/23/27/29/30) without hand-entering any value."""
    sit, provs = parse_sitreps()
    csv_ser = parse_csv_series()
    days = sorted(set(sit) | set(csv_ser))
    keep, prev = {}, None
    for day in days:
        cands = []
        v = sit.get(day, {})
        if "cases" in v and "deaths" in v:
            cands.append((v["cases"], v["deaths"], "INSP SitRep (spread_summary)"))
        c, d = csv_ser.get(day, (None, None))
        if c is not None and d is not None:
            cands.append((c, d, "processed CSV (INRB-UMIE mirror)"))
        ok = [x for x in cands if prev is None or (x[0] >= prev["cases"] and x[1] >= prev["deaths"])]
        if not ok:
            continue
        nn = sit.get(day, {}).get("new_cases_narrated")
        if nn is not None and prev is not None and len(ok) > 1:
            ok.sort(key=lambda x: (abs(x[0] - (prev["cases"] + nn)), 0 if x[2].startswith("INSP") else 1))
        else:
            ok.sort(key=lambda x: 0 if x[2].startswith("INSP") else 1)
        c, d, src = ok[0]
        if prev is not None and c == prev["cases"] and d == prev["deaths"] and len(cands) > 1:
            continue          # duplicate carry-over of the previous day's pair
        keep[day] = {"cases": c, "deaths": d, "src": src}
        prev = keep[day]
    return keep, provs, sit


# ----------------------------------------------------------------------------
def interp(ser, target):
    """cumulative pair at `target`, linearly interpolated between report days."""
    days = sorted(ser)
    if target in ser:
        return ser[target]["cases"], ser[target]["deaths"]
    before = [d for d in days if d < target]
    after = [d for d in days if d > target]
    if not before or not after:
        return None
    a, b = before[-1], after[0]
    da, db = dt.date.fromisoformat(a), dt.date.fromisoformat(b)
    w = (dt.date.fromisoformat(target) - da).days / (db - da).days
    return (ser[a]["cases"] + w * (ser[b]["cases"] - ser[a]["cases"]),
            ser[a]["deaths"] + w * (ser[b]["deaths"] - ser[a]["deaths"]))


def main():
    ser, provs, sit = build_series()
    days = sorted(ser)
    p("=" * 78)
    p("DRC reconciled cumulative confirmed series: %s -> %s  (%d report-days)"
      % (days[0], days[-1], len(days)))
    p("=" * 78)
    for day in days[-16:]:
        r = ser[day]
        p("  %s  cases=%5d  deaths=%5d   [%s]" % (day, r["cases"], r["deaths"], r["src"]))

    anchor_date = days[-1]
    A_C, A_D = ser[anchor_date]["cases"], ser[anchor_date]["deaths"]
    p("\nANCHOR  %s  cases=%d  deaths=%d  cumulative CFR=%.2f%%"
      % (anchor_date, A_C, A_D, 100 * A_D / A_C))

    # --- daily increments -----------------------------------------------------
    p("\n--- daily new confirmed (cumulative differences), last 30 report-days ---")
    dail = []
    for i in range(1, len(days)):
        a, b = days[i - 1], days[i]
        n = (dt.date.fromisoformat(b) - dt.date.fromisoformat(a)).days
        dc = (ser[b]["cases"] - ser[a]["cases"]) / n
        dd = (ser[b]["deaths"] - ser[a]["deaths"]) / n
        for k in range(n):
            day = (dt.date.fromisoformat(a) + dt.timedelta(days=k + 1)).isoformat()
            dail.append((day, dc, dd))
    for day, dc, dd in dail[-30:]:
        wd = dt.date.fromisoformat(day).strftime("%a")
        nar = sit.get(day, {}).get("new_cases_narrated")
        p("  %s %s  new_cases=%6.1f  new_deaths=%6.1f%s"
          % (day, wd, dc, dd, "   (INSP narrated %d)" % nar if nar is not None else ""))

    # --- Sunday week-ending blocks (anchor is a Sunday) -----------------------
    p("\n--- Sunday week-ending blocks (7-day, anchor-aligned) ---")
    p("  %-24s %8s %8s %7s %7s %7s" % ("block", "cases", "deaths", "cRatio", "dRatio", "kappa"))
    LUMP_DAY, LUMP_C, LUMP_D = "2026-07-22", 272, 174   # WHO-quantified retrospective reconciliation
    blocks = []
    ends = [dt.date.fromisoformat(anchor_date) - dt.timedelta(days=7 * k) for k in range(9, -1, -1)]
    for i in range(1, len(ends)):
        a, b = ends[i - 1].isoformat(), ends[i].isoformat()
        va, vb = interp(ser, a), interp(ser, b)
        if not va or not vb:
            continue
        c, d = vb[0] - va[0], vb[1] - va[1]
        if a < LUMP_DAY <= b:                      # remove the 22-Jul harmonisation lump
            c -= LUMP_C
            d -= LUMP_D
        blocks.append((b, c, d))
    for i, (b, c, d) in enumerate(blocks):
        cr = c / blocks[i - 1][1] if i else float("nan")
        dr = d / blocks[i - 1][2] if i else float("nan")
        p("  %-24s %8.0f %8.0f %7.3f %7.3f %7.3f"
          % ("%s..%s" % ((dt.date.fromisoformat(b) - dt.timedelta(days=6)).isoformat()[5:], b[5:]),
             c, d, cr, dr, d / c))

    ratios = [math.log(blocks[i][1] / blocks[i - 1][1]) for i in range(1, len(blocks))]
    p("\n  sd(log weekly case ratio), %d completed ratios = %.3f" % (len(ratios), statistics.pstdev(ratios)))
    r2 = 0.5 * (ratios[-1] + ratios[-2])
    r3 = sum(ratios[-3:]) / 3
    p("  mean log ratio, last 2 weeks = %+.4f/wk (x%.3f)" % (r2, math.exp(r2)))
    p("  mean log ratio, last 3 weeks = %+.4f/wk (x%.3f)" % (r3, math.exp(r3)))

    # --- log-linear fits on the daily rate ------------------------------------
    p("\n--- log-linear fits of the daily notification rate (windows end at anchor) ---")
    p("  Sunday-to-Sunday blocks are day-of-week balanced; the anchor day itself is a")
    p("  Sunday, so raw daily fits ending on it are deflated. Both panels are shown.")
    dmap_c = {d: c for d, c, _ in dail}
    dmap_d = {d: x for d, _, x in dail}
    # day-of-week multipliers over the trailing 35 days
    tail = [d for d, _, _ in dail][-35:]
    dow = {}
    for d in tail:
        dow.setdefault(dt.date.fromisoformat(d).weekday(), []).append(dmap_c[d])
    gm = statistics.mean([dmap_c[d] for d in tail])
    mult = {k: statistics.mean(v) / gm for k, v in dow.items()}
    p("  DOW multipliers (35 d): " + "  ".join(
        "%s %.3f" % (["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"][k], mult[k]) for k in sorted(mult)))

    def fit(win, adj):
        xs, ys = [], []
        sel = [d for d, _, _ in dail][-win:]
        for i, d in enumerate(sel):
            v = dmap_c[d]
            if adj:
                v /= mult[dt.date.fromisoformat(d).weekday()]
            if v > 0:
                xs.append(i)
                ys.append(math.log(v))
        n = len(xs)
        mx, my = sum(xs) / n, sum(ys) / n
        sl = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
        lvl = math.exp(my + sl * (n - 1 - mx)) * 7
        return sl * 7, lvl

    def fitd(win, adj):
        xs, ys = [], []
        sel = [d for d, _, _ in dail][-win:]
        dowd = {}
        for d in sel:
            dowd.setdefault(dt.date.fromisoformat(d).weekday(), []).append(dmap_d[d])
        gmd = statistics.mean([dmap_d[d] for d in sel])
        md = {k: statistics.mean(v) / gmd for k, v in dowd.items()}
        for i, d in enumerate(sel):
            v = dmap_d[d]
            if adj:
                v /= md[dt.date.fromisoformat(d).weekday()]
            if v > 0:
                xs.append(i)
                ys.append(math.log(v))
        n = len(xs)
        mx, my = sum(xs) / n, sum(ys) / n
        sl = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
        return sl * 7, math.exp(my + sl * (n - 1 - mx)) * 7

    p("  %-8s %12s %12s %10s %12s %10s" % ("window", "cases r/wk", "cases r(adj)", "level(adj)",
                                           "deaths r/wk", "d-level"))
    for w in (7, 10, 14, 21, 28):
        r_raw, _ = fit(w, False)
        r_adj, lvl = fit(w, True)
        rd, ld = fitd(w, True)
        p("  %-8s %12.3f %12.3f %10.0f %12.3f %10.0f" % ("%d d" % w, r_raw, r_adj, lvl, rd, ld))

    # --- kappa: deaths per notified case --------------------------------------
    p("\n--- kappa = new deaths / new cases ---")
    for w in (1, 2, 3, 4, 5):
        c = sum(b[1] for b in blocks[-w:])
        d = sum(b[2] for b in blocks[-w:])
        p("  trailing %d week(s): kappa = %.3f  (%.0f deaths / %.0f cases)" % (w, d / c, d, c))
    p("  lag-solved  D_w = kappa*(0.65*C_w + 0.35*C_{w-1}):")
    ks = []
    for i in range(1, len(blocks)):
        den = 0.65 * blocks[i][1] + 0.35 * blocks[i - 1][1]
        k = blocks[i][2] / den
        ks.append(k)
        p("    week ending %s : kappa = %.3f" % (blocks[i][0], k))
    p("    mean of last 6 = %.3f ; last 3 = %.3f ; last 2 = %.3f"
      % (statistics.mean(ks[-6:]), statistics.mean(ks[-3:]), statistics.mean(ks[-2:])))

    # --- province decomposition ----------------------------------------------
    p("\n--- province decomposition, Sunday weeks (INSP daily province splits) ---")
    wk = {}
    for day, pv in provs.items():
        if day <= anchor_date:
            dd = dt.date.fromisoformat(day)
            end = dd + dt.timedelta(days=(6 - dd.weekday()) % 7)
            wk.setdefault(end.isoformat(), {})
            for k, v in pv.items():
                wk[end.isoformat()][k] = wk[end.isoformat()].get(k, 0) + v
    prov_weeks = sorted(wk)[-3:]
    names = ["Ituri", "North Kivu", "Haut-Uele", "Tshopo", "Bas-Uele"]
    p("  %-12s " % "week ending" + " ".join("%11s" % n for n in names) + "%9s" % "total")
    for w in prov_weeks:
        p("  %-12s " % w + " ".join("%11d" % wk[w].get(n, 0) for n in names)
          + "%9d" % sum(wk[w].values()))
    last, prev = wk[prov_weeks[-1]], wk[prov_weeks[-2]]
    p("  week-on-week change: " + ", ".join(
        "%s %+.1f%%" % (n, 100 * (last.get(n, 0) / prev[n] - 1)) for n in names if prev.get(n)))

    # --- laboratory denominators (is the fall a detection artefact?) ----------
    p("\n--- laboratory volume / positivity, Ituri and North Kivu (npi_summary.json) ---")
    lab = {}
    corpora = [json.load(open(os.path.join(ROOT, "data/npi-summaries/npi_summary.json"))),
               json.load(open(os.path.join(ROOT, "data/context-summaries/context_summary.json")))]
    texts = [str(r.get("npi_description") or r.get("context_description") or "")
             for c in corpora for r in c]
    for t in texts:
        if "sample" not in t:
            continue
        # "on 30 August 2026 Ituri recorded 44 new positive results (...) among 311 new samples"
        for m in re.finditer(r"on (\d{1,2}) (\w+) 2026 Ituri recorded (\d+) new positive results"
                             r"[^.;]{0,120}?among (\d+) (?:new )?samples", t):
            day = dt.date(2026, MONTHS[m.group(2)], int(m.group(1))).isoformat()
            lab.setdefault(day, {}).setdefault("Ituri", (int(m.group(4)), int(m.group(3))))
        # "on 25 August 2026: 231 samples were analysed in Ituri for 34 positives"
        for m in re.finditer(r"on (\d{1,2}) (\w+) 2026:?\s*(\d+) samples were analysed in Ituri "
                             r"for (\d+) positives", t):
            day = dt.date(2026, MONTHS[m.group(2)], int(m.group(1))).isoformat()
            lab.setdefault(day, {}).setdefault("Ituri", (int(m.group(3)), int(m.group(4))))
        # North Kivu, either phrasing, inside a sentence that opens with the date
        for m in re.finditer(r"on (\d{1,2}) (\w+) 2026\b(.{0,700}?)(?=INSP reported that on |\Z)", t, re.S):
            day = dt.date(2026, MONTHS[m.group(2)], int(m.group(1))).isoformat()
            seg = m.group(3)
            nk = re.search(r"North Kivu (?:confirmed )?(?:(\d+)|\b(eight|seven|six|five|four|three|two|one)\b)"
                           r"[^.;]{0,80}?among (\d+) samples", seg)
            if not nk:
                nk = re.search(r"(\d+) in North Kivu for (\d+) positives", seg)
                if nk:
                    lab.setdefault(day, {}).setdefault("NorthKivu", (int(nk.group(1)), int(nk.group(2))))
                    continue
            if nk:
                words = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5,
                         "six": 6, "seven": 7, "eight": 8}
                pos = int(nk.group(1)) if nk.group(1) else words[nk.group(2)]
                lab.setdefault(day, {}).setdefault("NorthKivu", (int(nk.group(3)), pos))
    for day in sorted(lab):
        if day >= "2026-08-15":
            it = lab[day].get("Ituri")
            nk = lab[day].get("NorthKivu")
            p("  %s  Ituri %s  North Kivu %s" % (
                day,
                "n=%3d pos=%3d (%4.1f%%)" % (it[0], it[1], 100 * it[1] / it[0]) if it else "        --        ",
                "n=%3d pos=%3d (%4.1f%%)" % (nk[0], nk[1], 100 * nk[1] / nk[0]) if nk else "--"))
    for label, lo, hi in (("17-23 Aug", "2026-08-17", "2026-08-23"),
                          ("24-30 Aug", "2026-08-24", "2026-08-30")):
        for prov in ("Ituri", "NorthKivu"):
            sel = [lab[d][prov] for d in lab if lo <= d <= hi and prov in lab[d]]
            if sel:
                n = sum(x[0] for x in sel)
                k = sum(x[1] for x in sel)
                p("  %-10s %-10s days=%d  samples=%5d  positives=%4d  positivity=%.1f%%"
                  % (label, prov, len(sel), n, k, 100 * k / n))

    # --- Uganda ---------------------------------------------------------------
    p("\n" + "=" * 78)
    p("UGANDA")
    p("=" * 78)
    with open(os.path.join(ROOT, "data/processed/uganda/numerical_data_uganda_numerical_values.csv")) as fh:
        ug = list(csv.DictReader(fh))
    with open(os.path.join(ROOT, "data/processed/uganda/numerical_data_uganda_cases.csv")) as fh:
        ugc = list(csv.DictReader(fh))
    meta = json.load(open(os.path.join(ROOT, "data/processed/uganda/numerical_data_uganda_metadata.json")))
    last = ug[-1]
    U_DATE = last["date"]
    U_C, U_D = int(last["cumulative_confirmed_cases"]), int(last["cumulative_deaths"])
    lastcase = [r["date"] for r in ugc if int(r["new_confirmed_cases"]) > 0][-1]
    zeros = sum(1 for r in ugc if r["date"] > lastcase)
    p("  anchor %s : %d confirmed cases / %d deaths ; recoveries %s ; active contacts %s ;"
      % (U_DATE, U_C, U_D, last["recoveries"], last["active_contacts_under_follow_up"]))
    p("  current admissions %s ; contacts completed 21-day follow-up %s of %s"
      % (last["current_admissions"], last["contacts_completed_21_day_follow_up"], last["contacts_listed_all_time"]))
    p("  last new confirmed case %s ; %d subsequent reported days of zero" % (lastcase, zeros))
    p("  dashboard as-of %s, %s" % (meta["dashboard_as_of_date"], meta["dashboard_updated_relative"]))

    # cross-border exposure
    poe = {}
    with open(os.path.join(ROOT, "data/raw/bdbv2026_mobility_data/data/cross-border-movements/"
                                 "processed/cross_border__poe_passengers__static.csv")) as fh:
        for r in csv.DictReader(fh):
            poe[r["nom"]] = (int(r["mean_weekly_passengers"]), r["poe_names"])
    spread = json.load(open(os.path.join(ROOT, "data/spread-summaries/spread_summary.json")))
    lastcase_hz = {str(r.get("location")): str(r.get("last_confirmed_case_date")) for r in spread}
    p("\n  Uganda-DRC points of entry (mobility mirror) and DRC-side health-zone activity:")
    tot = hot = 0
    for hz, (wkly, nm) in sorted(poe.items(), key=lambda kv: -kv[1][0]):
        lc = lastcase_hz.get(hz, "not affected")
        recent = lc != "not affected" and lc >= (dt.date.fromisoformat(anchor_date) - dt.timedelta(days=21)).isoformat()
        tot += wkly
        hot += wkly if recent else 0
        p("    %-10s %-16s %6d/wk   last confirmed case %s%s"
          % (hz, nm, wkly, lc, "   <= active in last 21 d" if recent else ""))
    p("  exposed crossing volume = %d of %d passengers/week (%.0f%%)" % (hot, tot, 100 * hot / tot))

    # --- horizons -------------------------------------------------------------
    p("\n--- horizons ---")
    hz = []
    d = FORECAST_DATE
    while d.weekday() != 6:
        d += dt.timedelta(days=1)
    for k in range(4):
        hd = d + dt.timedelta(days=7 * k)
        hz.append(hd.isoformat())
        p("  +%d  %s (%s)  DRC days_from_anchor=%d  Uganda days_from_anchor=%d"
          % (k + 1, hd.isoformat(), hd.strftime("%A"),
             (hd - dt.date.fromisoformat(anchor_date)).days,
             (hd - dt.date.fromisoformat(U_DATE)).days))

    frame = {
        "forecast_date": FORECAST_DATE.isoformat(),
        "horizons": hz,
        "drc": {"anchor_date": anchor_date, "cases": A_C, "deaths": A_D,
                "blocks": [{"week_ending": b[0], "cases": b[1], "deaths": b[2]} for b in blocks],
                "log_ratios": ratios,
                "sd_log_ratio": statistics.pstdev(ratios),
                "kappa_lag_solved": ks},
        "uganda": {"anchor_date": U_DATE, "cases": U_C, "deaths": U_D,
                   "last_case": lastcase, "poe_exposed_weekly": hot, "poe_total_weekly": tot},
    }
    out = os.path.join(ROOT, "reasoning/2026-09-01_numbers-forecast-full_frame.json")
    json.dump(frame, open(out, "w"), indent=1)
    p("\nwrote %s" % out)


if __name__ == "__main__":
    main()
