#!/usr/bin/env python3
"""
Turning-point forecast, 2026-10-06 round - scoring of the PREVIOUS round.

Scores forecasts/turning_points/2026-09-29_full.csv against what the in-repo
national series has since reported, using the 2026-09-29 round's OWN published
classification rule (its reasoning file, section 5.3):

    excess = ln( L(t) / (B0 * e^{r0 t}) )           B0 = 404.5/wk, r0 = -0.02286/day (cases)
    g      = ln( L(t) / L(t-14) ) / 14              B0 = 206.4/wk, r0 = -0.01803/day (deaths)
    reacceleration : excess >= +0.25 and g >= +0.002
    peak_decline   : excess <= -0.25 and g <= r0 - 0.010
    plateau        : (|g| <= 0.008 and excess >= +0.10) or (excess >= +0.25 and g < +0.002)
    continued_trend: otherwise

Its +1 horizon is 2026-10-04.  The in-repo series currently ends 2026-10-02, so
the +1 week is 6 of its 8 days complete; the two missing days are filled at the
mean daily increment of the last 7 reported days and the result is reported as
an estimate, with the fully observed 7-day window ending 2026-10-02 shown too.
"""
import csv, math, os, datetime as dt

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
SERIES = os.path.join(ROOT, "data/processed/DRC_numerical_data_daily.csv")
PRIOR = os.path.join(ROOT, "forecasts/turning_points/2026-09-29_full.csv")

PRIOR_ANCHOR = dt.date(2026, 9, 26)
PRIOR = dict(path=PRIOR,
             cases=dict(B0=404.5, r0=-0.02286),
             deaths=dict(B0=206.4, r0=-0.01803))


def cum():
    out = {"cases": {}, "deaths": {}}
    with open(SERIES) as fh:
        for r in csv.DictReader(fh):
            d = dt.date.fromisoformat(r["date"])
            for k, col in (("cases", "national_cumulative_confirmed_cases"),
                           ("deaths", "national_cumulative_confirmed_deaths")):
                v = r[col].strip()
                if v:
                    out[k][d] = int(v)
    return out


def classify(excess, g, r0):
    if excess >= 0.25 and g >= 0.002:
        return "reacceleration"
    if excess <= -0.25 and g <= r0 - 0.010:
        return "peak_decline"
    if (abs(g) <= 0.008 and excess >= 0.10) or (excess >= 0.25 and g < 0.002):
        return "plateau"
    return "continued_trend"


def main():
    cm = cum()
    last = max(cm["cases"])
    print(f"series ends {last}")
    filed = {}
    with open(PRIOR["path"]) as fh:
        for r in csv.DictReader(fh):
            filed[(r["metric"], r["horizon"], r["event"])] = float(r["probability"])

    for metric in ("cases", "deaths"):
        c = cm[metric]
        B0, r0 = PRIOR[metric]["B0"], PRIOR[metric]["r0"]
        # mean daily increment of the last 7 reported days
        md = (c[last] - c[last - dt.timedelta(days=7)]) / 7.0
        print(f"\n=== {metric} === prior B0 {B0}/wk  r0 {r0:+.5f}/day  "
              f"mean daily last 7d {md:.1f}")

        for label, end, est in (
                ("observed week ending 2026-10-02 (t=+6d)", dt.date(2026, 10, 2), False),
                ("prior +1 week ending 2026-10-04 (t=+8d)", dt.date(2026, 10, 4), True)):
            t = (end - PRIOR_ANCHOR).days

            def C(d):
                if d in c:
                    return float(c[d])
                return float(c[last]) + md * (d - last).days
            L = C(end) - C(end - dt.timedelta(days=7))
            L14 = C(end - dt.timedelta(days=14)) - C(end - dt.timedelta(days=21))
            cont = B0 * math.exp(r0 * t)
            excess = math.log(L / cont)
            g = math.log(L / L14) / 14.0
            cls = classify(excess, g, r0)
            tag = "  (2 days estimated)" if est else ""
            print(f"  {label}{tag}")
            print(f"    realised weekly   {L:.0f}   14-day-earlier week {L14:.0f}")
            print(f"    continuation pred {cont:.0f}   excess {excess:+.3f}   "
                  f"g {g:+.5f}/day")
            print(f"    -> prior-rule class: {cls}"
                  f"   (prior filed P = {filed[(metric,'+1',cls)]:.2f};"
                  f" filed continued_trend {filed[(metric,'+1','continued_trend')]:.2f})")
            # Brier-style contribution over the 4 exclusive classes
            bs = 0.0
            for ev in ("continued_trend", "plateau", "peak_decline", "reacceleration"):
                p = filed[(metric, "+1", ev)]
                bs += (p - (1.0 if ev == cls else 0.0)) ** 2
            print(f"    Brier score (4-class, +1): {bs:.3f}")


if __name__ == "__main__":
    main()
