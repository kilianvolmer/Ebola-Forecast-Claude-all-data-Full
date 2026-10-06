#!/usr/bin/env python3
"""Round the simulated regime probabilities, repair the coherence identities exactly,
write forecasts/turning_points/2026-10-06_full.csv and self-check it."""
import csv, json, os, sys

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
SIM = os.path.join(ROOT, "reasoning/code/2026-10-06_turning-point-forecast-full_sim.json")
FIT = os.path.join(ROOT, "reasoning/code/2026-10-06_turning-point-forecast-full_fit.json")
OUTDIR = os.path.join(ROOT, "forecasts/turning_points")
HEADER = ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric",
          "event", "horizon", "horizon_date", "probability"]
COMPONENTS = ["plateau", "peak_decline", "reacceleration"]


def round_components(d):
    """Round the three change components to 2 dp so that they sum to the 2-dp rounding of
    their own total; put the rounding residual on the largest component."""
    raw = {k: d[k] for k in COMPONENTS}
    tot = sum(raw.values())
    tot_r = round(tot, 2)
    out = {k: round(v, 2) for k, v in raw.items()}
    resid = round(tot_r - sum(out.values()), 2)
    if abs(resid) >= 0.005:
        big = max(out, key=lambda k: raw[k])
        out[big] = round(out[big] + resid, 2)
    out["any_substantial_change"] = round(sum(out.values()), 2)
    out["continued_trend"] = round(1.0 - out["any_substantial_change"], 2)
    return out


def main():
    sim, fit = json.load(open(SIM)), json.load(open(FIT))
    fd = fit["forecast_date"]; ad = fit["anchor_date"]
    rows = []
    for metric in ("cases", "deaths"):
        for i, h in enumerate(fit["horizons"]):
            t = str(h["days_from_anchor"])
            r = round_components(sim["classes"][metric][t])
            for ev in ("continued_trend", "any_substantial_change",
                       "plateau", "peak_decline", "reacceleration"):
                rows.append([fd, ad, h["days_from_anchor"], "DRC", metric, ev,
                             h["horizon"], h["horizon_date"], f"{r[ev]:.2f}"])

    os.makedirs(OUTDIR, exist_ok=True)
    path = os.path.join(OUTDIR, f"{fd}_full.csv")
    v = 1
    while os.path.exists(path):
        v += 1
        path = os.path.join(OUTDIR, f"{fd}_full_v{v}.csv")
    with open(path, "w", newline="") as f:
        w = csv.writer(f); w.writerow(HEADER); w.writerows(rows)

    # ------------------------------- self-check -------------------------------
    got = list(csv.DictReader(open(path)))
    assert got and list(got[0].keys()) == HEADER, "header mismatch"
    assert len(got) == 40, f"expected 40 rows, got {len(got)}"
    ok = True
    for metric in ("cases", "deaths"):
        for h in fit["horizons"]:
            sel = {r["event"]: float(r["probability"]) for r in got
                   if r["metric"] == metric and r["horizon"] == h["horizon"]}
            assert len(sel) == 5, sel
            a = sel["continued_trend"] + sel["any_substantial_change"]
            b = sel["any_substantial_change"] - sum(sel[k] for k in COMPONENTS)
            bad = abs(a - 1) > 0.0101 or abs(b) > 0.0101 or \
                  any(not (0.0 <= x <= 1.0) for x in sel.values())
            ok &= not bad
            print(f"  {metric:<6} {h['horizon']} {h['horizon_date']} d={h['days_from_anchor']:>2} "
                  f"cont={sel['continued_trend']:.2f} any={sel['any_substantial_change']:.2f} "
                  f"plat={sel['plateau']:.2f} peak={sel['peak_decline']:.2f} "
                  f"reacc={sel['reacceleration']:.2f} "
                  f"| sum={a:.2f} comp_resid={b:+.2f} {'OK' if not bad else 'FAIL'}")
    assert {r["country"] for r in got} == {"DRC"}
    print(f"\nself-check {'PASSED' if ok else 'FAILED'} — 40 rows, header exact")
    print("wrote", path)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
