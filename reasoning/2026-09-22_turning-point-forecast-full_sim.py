#!/usr/bin/env python3
"""
Turning-point / regime-change simulation for the 2026 Bundibugyo (BDBV) outbreak.
forecast_date = 2026-09-22.

DRC: two-component stochastic model of the REPORTED weekly confirmed-case and
confirmed-death series (Ituri epicentre vs rest-of-country), with a weekly
random walk on each component's growth rate plus an explicit reporting-artifact
process.  Each simulated path is classified at each of the four weekly horizon
ENDPOINTS into one of four mutually exclusive, exhaustive regimes.

Outbreak figures:
  data/processed/DRC_numerical_data_daily.csv            (INSP daily national cumulative)
Structural parameters (province split, provincial 21-day ratios):
  data/context-summaries/context_summary.json            (risk_assessment / DRC:
  WHO situation interpretation for 13 Sep 2026; INSP key messages 17-19 Sep 2026)
Generation interval / onset-to-death priors:
  data/web_research/flexible_summary.json  ->  Nash et al., Lancet Infect Dis 2024,
  https://doi.org/10.1016/s1473-3099(24)00374-8  (serial interval 15.4 d,
  onset-to-death 9.3 d)

Uganda is handled analytically (see the reasoning .md): its chain is quiescent
and formally closed, so no path simulation is run.

Usage:  python3 <this file>            # base run, writes *_sim.json
        python3 <this file> --sens     # base run + sensitivity variants
"""
import csv, math, datetime as dt, random, json, statistics, sys

REPO = '/home/user/Ebola-Forecast-Claude-all-data-Full'
NSIM = 200000
SEED = 20260922

# ----------------------------------------------------------------- data ----
CUM = {}
with open(f'{REPO}/data/processed/DRC_numerical_data_daily.csv') as fh:
    for r in csv.DictReader(fh):
        d = dt.date.fromisoformat(r['date'])
        def _g(k):
            v = r[k]
            return int(v) if v not in (None, '') else None
        CUM[d] = (_g('national_cumulative_confirmed_cases'),
                  _g('national_cumulative_confirmed_deaths'))
ANCHOR = max(CUM)

def cval(d, i):
    dd = d
    for _ in range(8):
        if dd in CUM and CUM[dd][i] is not None:
            return CUM[dd][i]
        dd -= dt.timedelta(days=1)
    raise KeyError(d)

def week(end, i):
    return cval(end, i) - cval(end - dt.timedelta(days=7), i)

WEEK_ENDS = [ANCHOR - dt.timedelta(days=7 * k) for k in range(0, 12)][::-1]
WC = [week(e, 0) for e in WEEK_ENDS]
WD = [week(e, 1) for e in WEEK_ENDS]
gm = lambda v: math.exp(sum(math.log(x) for x in v) / len(v))
B0_C = gm(WC[-3:])          # smoothed current reported level, cases  (~555/wk)
B0_D = gm(WD[-3:])          # smoothed current reported level, deaths (~270/wk)
DCR  = B0_D / B0_C

FORECAST_DATE = dt.date(2026, 9, 22)
HORIZ = [dt.date(2026, 9, 27), dt.date(2026, 10, 4),
         dt.date(2026, 10, 11), dt.date(2026, 10, 18)]
REGIMES = ('continued_trend', 'plateau', 'peak_decline', 'reacceleration')

# ----------------------------------------------------------- base config ---
BASE = dict(
    # WHO 13 Sep 2026: national cases -6.1%, Ituri -25.0% over 24 Aug-13 Sep vs
    # the preceding 21 days.  INSP 17-19 Sep: Ituri = 56.1 / 63.0 / 65.5 % of
    # the day's new confirmed cases -> share of new cases ~0.62.
    share_it=0.62, share_sd=0.05,
    nat_ratio_21d=0.939, it_ratio_21d=0.750,
    r_it_sd=0.0055, r_rs_sd=0.0075,
    sd_rw=0.0055,                 # weekly increment sd on each component's r
    mu_it=-0.0008,                # Ituri: follow-up 87-94%, beds 43% occupied
    p_nk_control=0.45,            # P(North Kivu response gets ahead of spread)
    mu_rs_ctrl=-0.0042, mu_rs_amp=+0.0012,
    sd_obs_c=0.121, sd_obs_d=0.163,   # from last 9 weekly windows in-repo
    # Persistent reporting/ascertainment regime (3-state, sticky).  A sustained
    # testing or alert-pipeline scale-up, or a sustained reporting degradation,
    # shifts the REPORTED curve without any change in transmission.
    p_enter_up=0.07, p_enter_dn=0.09, p_stay=0.62,
    art_up_lvl=0.20, art_dn_lvl=-0.18,
    lag_w=1.4,                    # reported-death lag behind reported cases
    dcr_sd=0.06,
)

# ---------------------------------------------------------- regimes -------
# The DRC anchor regime is a HIGH-LEVEL PLATEAU WITH A SLOW DOWNWARD DRIFT:
# national r = -0.0045/day (weekly ratio 0.969; Rt ~0.94 at a 14-day generation
# interval), the net of Ituri declining (r = -0.0137) and the rest of the
# country growing (r = +0.0105).  Regimes are therefore defined as the NET
# change at the horizon endpoint versus that path, using two statistics of the
# 2-week-smoothed reported weekly series:
#   m = mean growth rate from the anchor to the horizon  (net change vs now)
#   g = growth rate over the 2 weeks ending at the horizon (state at the endpoint)
# Continuation of the anchor regime gives m ~ -0.0045 and g ~ -0.004..-0.001,
# which falls in `continued_trend` at every horizon by construction.
# The bands are asymmetric about the anchor rate r0 = -0.0045/day so that a
# path simply continuing the anchor regime always lands in `continued_trend`,
# and each change class requires a departure larger than the minimum effect the
# reported series can resolve over the lead (2-week-smoothed log sd ~0.09).
R0_NAT = -0.0045
REACC_M, REACC_G, REACC_LVL = 0.004, 0.004, 1.10     # net up and still rising
PEAK_M,  PEAK_G,  PEAK_LVL  = -0.013, -0.013, 0.85   # clear, sustained decline
PLAT_M,  PLAT_G,  PLAT_LVL  = -0.0015, 0.004, 0.92   # decline demonstrably stopped
NW = 8

def classify(lvl, m, g):
    """lvl = 2-wk-smoothed level at the horizon / smoothed anchor level;
       m = mean growth rate anchor->horizon; g = growth rate over the last 2 wk."""
    if m >= REACC_M and g >= REACC_G and lvl >= REACC_LVL:
        return 'reacceleration'
    if m <= PEAK_M and g <= PEAK_G and lvl <= PEAK_LVL:
        return 'peak_decline'
    if m >= PLAT_M and abs(g) <= PLAT_G and lvl >= PLAT_LVL and m < REACC_M:
        return 'plateau'
    return 'continued_trend'

def run(cfg, nsim=NSIM, seed=SEED):
    rnd = random.Random(seed)
    share0 = cfg['share_it']
    r_it0 = math.log(cfg['it_ratio_21d']) / 21.0
    r_rs0 = math.log((cfg['nat_ratio_21d'] - share0 * cfg['it_ratio_21d'])
                     / (1 - share0)) / 21.0
    counts = {m: [dict.fromkeys(REGIMES, 0) for _ in HORIZ] for m in ('cases', 'deaths')}
    lvls = {m: [[] for _ in HORIZ] for m in ('cases', 'deaths')}

    def cf_path(days):
        return share0 * math.exp(r_it0 * days) + (1 - share0) * math.exp(r_rs0 * days)

    for _ in range(nsim):
        share = min(0.80, max(0.42, rnd.gauss(share0, cfg['share_sd'])))
        r_it = rnd.gauss(r_it0, cfg['r_it_sd'])
        r_rs = rnd.gauss(r_rs0, cfg['r_rs_sd'])
        mu_rs = cfg['mu_rs_ctrl'] if rnd.random() < cfg['p_nk_control'] else cfg['mu_rs_amp']
        dcr = DCR * math.exp(rnd.gauss(0.0, cfg['dcr_sd']))

        lat_it, lat_rs = share, 1.0 - share
        lat = [1.0]
        for _w in range(NW):
            r_it += rnd.gauss(cfg['mu_it'], cfg['sd_rw'])
            r_rs += rnd.gauss(mu_rs, cfg['sd_rw'])
            lat_it *= math.exp(r_it * 7)
            lat_rs *= math.exp(r_rs * 7)
            lat.append(lat_it + lat_rs)

        # sticky 3-state reporting/ascertainment regime, log level shift
        art_state, art = 0, [0.0]
        for _w in range(NW):
            if art_state == 0:
                u = rnd.random()
                if u < cfg['p_enter_up']:
                    art_state = +1
                elif u < cfg['p_enter_up'] + cfg['p_enter_dn']:
                    art_state = -1
            elif rnd.random() > cfg['p_stay']:
                art_state = 0
            base_shift = (cfg['art_up_lvl'] if art_state > 0 else
                          cfg['art_dn_lvl'] if art_state < 0 else 0.0)
            art.append(base_shift * (1.0 if base_shift == 0 else
                                     math.exp(rnd.gauss(0.0, 0.25))))

        rep_c = [B0_C * math.exp(art[w] + rnd.gauss(0.0, cfg['sd_obs_c']) * (w > 0))
                 * (lat[w] if w <= NW else 1.0) for w in range(NW + 1)]
        rep_d = []
        for w in range(NW + 1):
            wl = max(w - cfg['lag_w'], 0.0)
            i0 = int(wl); i1 = min(i0 + 1, NW); fr = wl - i0
            lat_d = lat[i0] * (1 - fr) + lat[i1] * fr
            rep_d.append(B0_C * dcr * lat_d
                         * math.exp(art[w] + rnd.gauss(0.0, cfg['sd_obs_d']) * (w > 0)))

        def smooth(series, w, win):
            """Trailing moving average of length `win` weeks, in week units."""
            def at(x):
                x = max(0.0, min(float(NW), x))
                i0 = int(x); i1 = min(i0 + 1, NW); fr = x - i0
                return series[i0] * (1 - fr) + series[i1] * fr
            k = max(2, int(round(win * 2)))
            xs = [w - win * i / (k - 1) for i in range(k)]
            return sum(at(x) for x in xs) / k

        for hi, hd in enumerate(HORIZ):
            days = (hd - ANCHOR).days
            wpos = days / 7.0
            for metric, series, base, win in (('cases', rep_c, B0_C, 2.0),
                                              ('deaths', rep_d, B0_D, 2.0)):
                lvl = smooth(series, wpos, win) / base
                back = min(2.0, wpos)
                lvl_b = smooth(series, wpos - back, win) / base
                g = math.log(lvl / lvl_b) / (back * 7)
                m = math.log(lvl) / days
                counts[metric][hi][classify(lvl, m, g)] += 1
                lvls[metric][hi].append(lvl)

    out = {}
    for metric in ('cases', 'deaths'):
        out[metric] = {}
        for hi, hd in enumerate(HORIZ):
            n = sum(counts[metric][hi].values())
            p = {k: counts[metric][hi][k] / n for k in REGIMES}
            p['any_substantial_change'] = 1 - p['continued_trend']
            out[metric][f'+{hi+1}'] = dict(
                horizon_date=str(hd), days_from_anchor=(hd - ANCHOR).days,
                median_level_vs_anchor=round(statistics.median(lvls[metric][hi]), 3),
                **{k: round(v, 4) for k, v in p.items()})
    return out, (r_it0, r_rs0)

def show(tag, out):
    print(f'--- {tag} ---')
    for metric in ('cases', 'deaths'):
        for h in ('+1', '+2', '+3', '+4'):
            d = out[metric][h]
            print(f'  {metric:6s} {h} {d["horizon_date"]} d={d["days_from_anchor"]:2d} '
                  f'lvl={d["median_level_vs_anchor"]:.2f} cont={d["continued_trend"]:.3f} '
                  f'plat={d["plateau"]:.3f} peak={d["peak_decline"]:.3f} '
                  f'reacc={d["reacceleration"]:.3f} any={d["any_substantial_change"]:.3f}')

base_out, (r_it0, r_rs0) = run(BASE)
print(f'anchor={ANCHOR}  B0_cases={B0_C:.1f}/wk  B0_deaths={B0_D:.1f}/wk  DCR={DCR:.3f}')
print(f'r_Ituri={r_it0:+.5f}/d  r_rest={r_rs0:+.5f}/d  '
      f'r_national={BASE["share_it"]*r_it0+(1-BASE["share_it"])*r_rs0:+.5f}/d')
show('BASE', base_out)

payload = dict(seed=SEED, nsim=NSIM, anchor=str(ANCHOR), forecast_date=str(FORECAST_DATE),
               B0_cases=B0_C, B0_deaths=B0_D, dcr=DCR, r_ituri=r_it0, r_rest=r_rs0,
               week_ends=[str(e) for e in WEEK_ENDS], weekly_cases=WC, weekly_deaths=WD,
               thresholds=dict(r0_nat=R0_NAT,
                               reacc=(REACC_M, REACC_G, REACC_LVL),
                               peak=(PEAK_M, PEAK_G, PEAK_LVL),
                               plateau=(PLAT_M, PLAT_G, PLAT_LVL)),
               config=BASE, base=base_out)

if '--sens' in sys.argv:
    sens = {}
    variants = {
        'S1_nk_uncontrolled': dict(p_nk_control=0.25),
        'S2_nk_controlled':   dict(p_nk_control=0.65),
        'S3_volatile_r':      dict(sd_rw=0.0085),
        'S4_ituri_share_77':  dict(share_it=0.77),
        'S5_more_artifacts':  dict(p_enter_up=0.11, p_enter_dn=0.13, p_stay=0.70),
        'S6_no_artifacts':    dict(p_enter_up=0.0, p_enter_dn=0.0),
        'S7_flat_national':   dict(nat_ratio_21d=1.000),
        'S8_faster_decline':  dict(nat_ratio_21d=0.880, it_ratio_21d=0.700),
    }
    for tag, ov in variants.items():
        cfg = dict(BASE); cfg.update(ov)
        o, _ = run(cfg, nsim=60000, seed=SEED + 1)
        sens[tag] = o
        show(tag, o)
    payload['sensitivity'] = sens

with open(f'{REPO}/reasoning/2026-09-22_turning-point-forecast-full_sim.json', 'w') as fh:
    json.dump(payload, fh, indent=2)
print('\nwrote reasoning/2026-09-22_turning-point-forecast-full_sim.json')
