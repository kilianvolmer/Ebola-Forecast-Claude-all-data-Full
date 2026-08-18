#!/usr/bin/env python3
"""
2026-08-18 combined BDBV2026 forecast set -- STEP 1: EVIDENCE ASSEMBLY AND FITS.

Everything numeric that the Monte Carlo needs is derived here from in-repo files
only, and written to reasoning/2026-08-18_all-forecast-full_fit.json.

In-repo sources
---------------
  data/processed/DRC_numerical_data_daily.csv          DRC national cumulative
                                                       CONFIRMED cases / deaths
  data/processed/DRC_numerical_data_daily_metadata.json  provenance + INSP fallbacks
  data/processed/uganda/numerical_data_uganda_cases.csv       Uganda daily/cumulative
  data/processed/uganda/numerical_data_uganda_numerical_values.csv  Uganda snapshot
  data/spread-summaries/spread_summary.json            INSP N.080-N.093 / AfricaCDC
                                                       74-83 narratives (used to
                                                       repair the mirrored CSV)
  data/context-summaries/context_summary.json          surveillance-quality signals
  data/npi-summaries/npi_summary.json                  laboratory / PoE / burial
  data/pharma-summaries/pharma_summary.json            no licensed BDBV MCM
  data/raw/bdbv2026_mobility_data/...flowminder__outflow_202604__static.matrix.csv
  data/raw/bdbv2026_mobility_data/...cross_border__poe_passengers__static.csv

Method references (web; no outbreak figure taken from them) are listed in
reasoning/2026-08-18_all-forecast-full.md section 9.
"""
import csv, json, math, os, datetime as dt

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full/"
OUT = ROOT + "reasoning/2026-08-18_all-forecast-full_fit.json"

FORECAST_DATE = "2026-08-18"          # run context (Tuesday)
D = dt.date.fromisoformat

# --------------------------------------------------------------------------- #
# 1.  DRC daily reported-confirmed series, after the three documented repairs   #
# --------------------------------------------------------------------------- #
# The mirrored CSV (data/processed/DRC_numerical_data_daily.csv) needs three
# repairs before it can be used.  Every repair is sourced to an in-repo narrative
# statement in data/spread-summaries/spread_summary.json (record 0, "DRC") which
# quotes INSP situation reports N.083-N.093 and Africa CDC briefs No. 80-85.
#
#  (a) 2026-08-05 missing, 2026-08-06 corrupt ("5,53,3,4,,2" -- an INSP grid
#      mis-parse recorded in the metadata's insp_gap_fallbacks).  Replaced by the
#      narrative values (N.083: 4 053 / 1 850; N.084: 4 120 / 1 887).
#  (b) the row labelled 2026-08-08 carries 4 209 / 1 916, which INSP N.085 and
#      Africa CDC brief No. 82 both attribute to the reporting day 7 August; the
#      true 8 August values (INSP N.086 / Africa CDC No. 83) are 4 294 / 1 960.
#      The label is corrected and the missing day inserted.
#  (c) the rows for 2026-08-12/13/14 have the deaths and recoveries columns
#      transposed by the fallback parser (metadata insp_gap_fallbacks records
#      deaths 634/749/777 against recoveries 2 184/2 214/2 272).  The narrative
#      gives cumulative confirmed deaths 2 184 / 2 214 / 2 272 on those days,
#      monotone between 2 128 (08-11) and 2 325 (08-15); the transposition is
#      undone.
DAILY = {  # reporting day -> (cumulative confirmed cases, cumulative confirmed deaths)
    "2026-06-21": (1048,  267), "2026-06-22": (1094,  277), "2026-06-23": (1118,  291),
    "2026-06-24": (1155,  304), "2026-06-25": (1203,  321), "2026-06-27": (1274,  360),
    "2026-06-29": (1333,  399), "2026-06-30": (1406,  438), "2026-07-01": (1460,  452),
    "2026-07-02": (1502,  473), "2026-07-03": (1528,  492), "2026-07-04": (1561,  506),
    "2026-07-05": (1624,  521), "2026-07-06": (1708,  580), "2026-07-07": (1759,  600),
    "2026-07-08": (1792,  625), "2026-07-09": (1830,  648), "2026-07-10": (1873,  672),
    "2026-07-11": (1926,  702), "2026-07-12": (1963,  719), "2026-07-13": (2011,  754),
    "2026-07-14": (2073,  796), "2026-07-15": (2124,  828), "2026-07-17": (2267,  893),
    "2026-07-18": (2344,  930), "2026-07-19": (2423,  967), "2026-07-20": (2473,  999),
    "2026-07-21": (2536, 1033), "2026-07-22": (2905, 1269), "2026-07-23": (2973, 1309),
    "2026-07-24": (3075, 1354), "2026-07-25": (3200, 1405), "2026-07-26": (3262, 1437),
    "2026-07-27": (3360, 1487), "2026-07-30": (3605, 1587), "2026-07-31": (3674, 1621),
    "2026-08-01": (3748, 1657), "2026-08-02": (3802, 1707), "2026-08-03": (3874, 1751),
    "2026-08-04": (3973, 1801),
    "2026-08-05": (4053, 1850),   # repair (a) INSP N.083
    "2026-08-06": (4120, 1887),   # repair (a) INSP N.084
    "2026-08-07": (4209, 1916),   # repair (b) INSP N.085 / AfricaCDC No. 82
    "2026-08-08": (4294, 1960),   # repair (b) INSP N.086 / AfricaCDC No. 83
    "2026-08-09": (4381, 2011), "2026-08-10": (4449, 2061), "2026-08-11": (4566, 2128),
    "2026-08-12": (4665, 2184),   # repair (c)
    "2026-08-13": (4727, 2214),   # repair (c)
    "2026-08-14": (4843, 2272),   # repair (c)
    "2026-08-15": (4945, 2325),   # INSP N.093 (metadata insp_fallback)
}


def _crosscheck_against_mirror():
    """Assert that every unrepaired day equals the mirrored CSV, so the repairs
    are the only difference between this series and the repository file."""
    path = ROOT + "data/processed/DRC_numerical_data_daily.csv"
    repaired = {"2026-08-05", "2026-08-06", "2026-08-07", "2026-08-08",
                "2026-08-12", "2026-08-13", "2026-08-14"}
    n = 0
    with open(path) as fh:
        for row in csv.DictReader(fh):
            d = row["date"]
            if d in DAILY and d not in repaired:
                c = row["national_cumulative_confirmed_cases"]
                k = row["national_cumulative_confirmed_deaths"]
                assert int(c) == DAILY[d][0], (d, c, DAILY[d])
                assert int(k) == DAILY[d][1], (d, k, DAILY[d])
                n += 1
    return n


CROSSCHECKED_DAYS = _crosscheck_against_mirror()

ANCHOR_DATE = "2026-08-15"
ANCHOR_CASES, ANCHOR_DEATHS = DAILY[ANCHOR_DATE]

# --------------------------------------------------------------------------- #
# 2.  Shared frame                                                             #
# --------------------------------------------------------------------------- #
fd = D(FORECAST_DATE)
# the next four Sunday reporting week-endings on/after forecast_date
first_sun = fd + dt.timedelta(days=(6 - fd.weekday()) % 7)
HORIZONS = [(first_sun + dt.timedelta(days=7 * i)).isoformat() for i in range(4)]
DFA = [(D(h) - D(ANCHOR_DATE)).days for h in HORIZONS]
assert all(D(h).weekday() == 6 for h in HORIZONS)
# most recent reporting week (Mon-Sun) -- the anchor Saturday sits inside it
CURRENT_WEEK_END = (D(ANCHOR_DATE) + dt.timedelta(days=(6 - D(ANCHOR_DATE).weekday()) % 7)).isoformat()


# --------------------------------------------------------------------------- #
# 3.  Weekly (Mon-Sun) reporting-week series, with linear fill of missing       #
#     week-boundary days                                                       #
# --------------------------------------------------------------------------- #
def cum_on(day):
    """Cumulative (cases, deaths) on `day`, linearly interpolated across the gaps
    that the INSP mirror leaves (no report published)."""
    if day in DAILY:
        return DAILY[day]
    ds = sorted(DAILY)
    lo = max((x for x in ds if x < day), default=None)
    hi = min((x for x in ds if x > day), default=None)
    if lo is None or hi is None:
        return None
    w = (D(day) - D(lo)).days / (D(hi) - D(lo)).days
    return tuple(DAILY[lo][i] + w * (DAILY[hi][i] - DAILY[lo][i]) for i in (0, 1))


WEEK_ENDS = ["2026-06-28", "2026-07-05", "2026-07-12", "2026-07-19",
             "2026-07-26", "2026-08-02", "2026-08-09", "2026-08-16"]
weekly = []
for i, we in enumerate(WEEK_ENDS):
    prev = (D(we) - dt.timedelta(days=7)).isoformat()
    a, b = cum_on(prev), cum_on(we)
    if we == CURRENT_WEEK_END:                      # right-truncated cohort week
        b = DAILY[ANCHOR_DATE]
        days_in_hand = (D(ANCHOR_DATE) - D(prev)).days
    else:
        days_in_hand = 7
    weekly.append(dict(week_ending=we, days_in_hand=days_in_hand,
                       cum_cases=b[0], cum_deaths=b[1],
                       new_cases=b[0] - a[0], new_deaths=b[1] - a[1]))

# ---- day-of-week right-truncation factor for the cohort week ---------------- #
# The cohort week (Mon 08-10 - Sun 08-16) has Mon-Sat in hand.  Measure the
# Mon-Sat share of a COMPLETE reporting week on the weeks whose daily coverage is
# complete and that carry no documented retrospective batch: ISO weeks 28, 29, 31,
# 32 (week 30 carried WHO's documented 272-case / 174-death reconciliation).
SHARE_WEEKS = ["2026-07-12", "2026-07-19", "2026-08-02", "2026-08-09"]
shares_c, shares_d = [], []
for we in SHARE_WEEKS:
    start_prev = (D(we) - dt.timedelta(days=7)).isoformat()
    sat = (D(we) - dt.timedelta(days=1)).isoformat()
    a, s, b = cum_on(start_prev), cum_on(sat), cum_on(we)
    shares_c.append((s[0] - a[0]) / (b[0] - a[0]))
    shares_d.append((s[1] - a[1]) / (b[1] - a[1]))


def mean(x):
    return sum(x) / len(x)


def sd(x):
    m = mean(x)
    return math.sqrt(sum((v - m) ** 2 for v in x) / (len(x) - 1))


F_MONSAT_C, F_MONSAT_D = mean(shares_c), mean(shares_d)
SD_MONSAT_C, SD_MONSAT_D = sd(shares_c), sd(shares_d)

coh = weekly[-1]
COHORT_FULLWEEK_CASES = coh["new_cases"] / F_MONSAT_C
COHORT_FULLWEEK_DEATHS = coh["new_deaths"] / F_MONSAT_D

# ---- retrospective-batch adjustment ---------------------------------------- #
# week 30 (ending 07-26): WHO weekly external situation report 11/12 document a
#   large retrospective data reconciliation of 272 cases and 174 deaths.
# week 31 (ending 08-02): WHO states the reconciliation "did not recur"; the only
#   documented retrospective death units are 9 (North Kivu reclassification) and
#   4 (Haut-Uele 30 -> 34).
# weeks 32-33: only small documented corrections (North Kivu -2 death units on
#   4 Aug; the 6 Aug cover/key-message split; the 15 Aug Makiso omission
#   footnote; the 12 Aug Haut-Uele harmonisation).  Allow 2 % of cases and 4 %
#   of deaths.
BATCH = {"2026-07-26": (272, 174), "2026-08-02": (0, 13)}
organic = []
for w in weekly:
    we = w["week_ending"]
    nc = w["new_cases"] if we != CURRENT_WEEK_END else COHORT_FULLWEEK_CASES
    nd = w["new_deaths"] if we != CURRENT_WEEK_END else COHORT_FULLWEEK_DEATHS
    if we in BATCH:
        oc, od = nc - BATCH[we][0], nd - BATCH[we][1]
    elif we in ("2026-08-09", "2026-08-16"):
        oc, od = nc * 0.98, nd * 0.96
    else:
        oc, od = nc, nd
    organic.append(dict(week_ending=we, reported_cases=nc, reported_deaths=nd,
                        organic_cases=oc, organic_deaths=od))


# --------------------------------------------------------------------------- #
# 4.  Growth fits on the organic weekly series                                 #
# --------------------------------------------------------------------------- #
def ols_slope(y):
    n = len(y)
    xb = (n - 1) / 2
    yb = mean(y)
    num = sum((i - xb) * (y[i] - yb) for i in range(n))
    den = sum((i - xb) ** 2 for i in range(n))
    return num / den


oc = [w["organic_cases"] for w in organic]
od = [w["organic_deaths"] for w in organic]
growth_cases = {f"{k}wk": ols_slope([math.log(v) for v in oc[-k:]]) for k in (2, 3, 4, 5)}
growth_deaths = {f"{k}wk": ols_slope([math.log(v) for v in od[-k:]]) for k in (2, 3, 4, 5)}

# ---- provincial decomposition of the last two weeks ------------------------ #
# Daily provincial confirmations quoted verbatim in the in-repo INSP/AfricaCDC
# narratives (spread_summary.json record 0 and npi_summary.json record 5).
PROV_DAILY = {  # reporting day -> {province: new confirmed}
    "2026-08-03": {"Ituri": 58, "North Kivu": 6, "Haut-Uele": 7, "Tshopo": 1},   # 72 total
    "2026-08-04": {"Ituri": 85, "North Kivu": 10, "Haut-Uele": 4},               # 99
    "2026-08-05": {"Ituri": 61, "North Kivu": 11, "Haut-Uele": 7, "Tshopo": 1},  # 80
    "2026-08-06": {"Ituri": 42, "North Kivu": 11, "Haut-Uele": 13, "Tshopo": 1}, # 67
    "2026-08-07": {"Ituri": 73, "North Kivu": 12, "Haut-Uele": 4},               # 89
    "2026-08-08": {"Ituri": 68, "North Kivu": 10, "Haut-Uele": 7},               # 85
    "2026-08-09": {"Ituri": 57, "North Kivu": 15, "Haut-Uele": 15},              # 87
    "2026-08-10": {"Ituri": 53, "North Kivu": 15},                               # 68 (Haut-Uele silent)
    "2026-08-11": {"Ituri": 98, "North Kivu": 18, "Haut-Uele": 2},               # 118
    "2026-08-12": {"Ituri": 67, "North Kivu": 25, "Haut-Uele": 6, "Tshopo": 1, "Bas-Uele": 1},  # 100
    "2026-08-13": {"Ituri": 41, "North Kivu": 16, "Haut-Uele": 4, "Tshopo": 1},  # 62
    "2026-08-14": {"Ituri": 85, "North Kivu": 19, "Haut-Uele": 12},              # 116
    "2026-08-15": {"Ituri": 89, "North Kivu": 8, "Haut-Uele": 3, "Tshopo": 1},   # 101
}
wk32_days = ["2026-08-0%d" % d for d in range(3, 10)]
wk33_days = ["2026-08-1%d" % d for d in range(0, 6)]
prov = {}
for p in ("Ituri", "North Kivu", "Haut-Uele", "Tshopo", "Bas-Uele"):
    w32 = sum(PROV_DAILY[d].get(p, 0) for d in wk32_days)
    w33 = sum(PROV_DAILY[d].get(p, 0) for d in wk33_days) * 7.0 / 6.0
    prov[p] = dict(wk32=w32, wk33_scaled=w33,
                   log_growth=(math.log(w33 / w32) if w32 > 0 and w33 > 0 else None))
tot32 = sum(v["wk32"] for v in prov.values())
prov_weighted = sum((v["wk32"] / tot32) * v["log_growth"]
                    for v in prov.values() if v["log_growth"] is not None)

# ---- r -> Rt (Wallinga & Lipsitch 2007, gamma generation interval) ---------- #
GI_MEAN, GI_SD = 15.3, 9.3           # WHO Ebola Response Team, NEJM 2014
_a = (GI_MEAN / GI_SD) ** 2
_b = GI_SD ** 2 / GI_MEAN


def r_to_R(r_week):
    return (1.0 + (r_week / 7.0) * _b) ** _a


# ---- effective (incremental) CFR on the organic weekly series --------------- #
# deaths_k / (0.55 * cases_{k-1} + 0.45 * cases_k):  a ~4-day report lag.
cfr_eff = []
for i in range(1, len(organic)):
    denom = 0.55 * oc[i - 1] + 0.45 * oc[i]
    cfr_eff.append(od[i] / denom)
CFR_EFF_RECENT = mean(cfr_eff[-3:])

# ---- residual dispersion of the weekly organic log fits -------------------- #
def resid_sd(y):
    n = len(y)
    ly = [math.log(v) for v in y]
    s = ols_slope(ly)
    xb, yb = (n - 1) / 2, mean(ly)
    return math.sqrt(sum((ly[i] - (yb + s * (i - xb))) ** 2 for i in range(n)) / (n - 2))


RESID_SD_C = resid_sd(oc[-5:])
RESID_SD_D = resid_sd(od[-5:])

# --------------------------------------------------------------------------- #
# 5.  Uganda                                                                   #
# --------------------------------------------------------------------------- #
# data/processed/uganda/numerical_data_uganda_cases.csv  : cumulative 20, last new
#   confirmed case 2026-06-21, series ends 2026-07-28 (dashboard as-of date).
# data/processed/uganda/numerical_data_uganda_numerical_values.csv (2026-07-28):
#   20 confirmed cases, 2 deaths, 15 imported / 5 local, 18 recoveries,
#   0 contacts under follow-up, 821/831 contacts completed 21-day follow-up,
#   2 482 persons tested, 5 465 travellers screened.
# spread_summary.json (Uganda record, status "ended"): MoH declared the outbreak
#   over on 2026-07-28; Africa CDC briefs Nos. 74-83 (to reporting day 08-08)
#   retain 20 / 2 as historical continental totals only.
UGA_CASES, UGA_DEATHS = 20, 2
UGA_LAST_CASE = "2026-06-21"
UGA_LAST_CONFIRMING_SOURCE = "2026-08-08"   # Africa CDC executive brief No. 83
uga_rows = list(csv.DictReader(open(ROOT + "data/processed/uganda/numerical_data_uganda_cases.csv")))
assert int(uga_rows[-1]["cumulative_confirmed_cases"]) == UGA_CASES
assert uga_rows[-1]["date"] == "2026-07-28"

# ---- importation-hazard posterior ------------------------------------------ #
# Period 1: 15 detected importations, 2026-05-11 .. 2026-06-19 (5.571 weeks).
# Period 2: 0 importations, 2026-06-19 .. anchor 2026-08-15.
P1_WEEKS = 39.0 / 7.0
P1_IMPORTS = 15
P2_WEEKS = (D(ANCHOR_DATE) - D("2026-06-19")).days / 7.0
LAM_P1 = P1_IMPORTS / P1_WEEKS
JEFFREYS_SHAPE, JEFFREYS_RATE = 0.5, P2_WEEKS      # Gamma(0.5, T) posterior on 0 events
JEFFREYS_MEAN = JEFFREYS_SHAPE / JEFFREYS_RATE

# --------------------------------------------------------------------------- #
# 6.  Cross-border mobility structure (in-repo mirror)                         #
# --------------------------------------------------------------------------- #
POE = {}
for row in csv.DictReader(open(ROOT + "data/raw/bdbv2026_mobility_data/data/"
                                     "cross-border-movements/processed/"
                                     "cross_border__poe_passengers__static.csv")):
    POE[row["nom"]] = int(row["mean_daily_passengers"])
POE_TOTAL_DAILY = sum(POE.values())

# Flowminder April-2026 CDR relocation matrix (estimated relocations 2026-03 ->
# 2026-04, persons).  Rows = currently/recently affected health zones; columns =
# the DRC health zones that physically border each neighbour.  The resulting
# shares are used ONLY as a relative ordering cross-check on the importation
# hazards; empty cells are redactions (count < 15), not zeros.
FLOW = ROOT + ("data/raw/bdbv2026_mobility_data/data/flowminder/processed/"
               "flowminder__outflow_202604__static.matrix.csv")
with open(FLOW) as fh:
    rd = csv.reader(fh)
    hdr = next(rd)
    zones = hdr[1:]
    M = {r[0]: {zones[i]: (float(v) if v not in ("", "NA") else None)
                for i, v in enumerate(r[1:])} for r in rd}
AFFECTED_ZONES = [
    "Bunia", "Rwampara", "Mongbwalu", "Nizi", "Bambu", "Damas", "Drodro", "Fataki",
    "Kilo", "Komanda", "Lita", "Lolwa", "Mambasa", "Mandima", "Nia Nia", "Nyankunde",
    "Tchomia", "Aru", "Aungba", "Gety", "Logo", "Adja", "Mahagi", "Ariwara",
    "Beni", "Butembo", "Katwa", "Musienene", "Kalunguta", "Kyondo", "Masereka",
    "Mabalako", "Lubero", "Isiro", "Wamba", "Pawa", "Gombari", "Boma Mangbetu",
    "Makiso Kisangani", "Kabondo", "Bafwasende", "Wanierukula", "Buta"]
BORDER_ZONES = {
    "Uganda": ["Aru", "Ariwara", "Mahagi", "Tchomia", "Boga", "Kamango", "Mutwanga",
               "Binza", "Nyarambe", "Logo", "Rwanguba"],
    "South Sudan": ["Aba", "Faradje", "Doruma", "Dungu", "Ariwara", "Aru"],
    "Central African Republic": ["Bondo", "Ango", "Monga", "Bili (Bas-Uele)", "Yakoma",
                                 "Gbadolite", "Libenge", "Zongo", "Businga"],
    "Rwanda": ["Goma", "Nyiragongo", "Rutshuru", "Rwanguba", "Kirotshe", "Ibanda",
               "Kadutu", "Bagira", "Kabare", "Katana", "Minova"],
    "Burundi": ["Uvira", "Ruzizi", "Nundu", "Lemera", "Fizi"],
    "Tanzania": ["Fizi", "Kalemie", "Nyemba", "Moba", "Kabambare", "Uvira"],
    "Zambia": ["Kasenga", "Sakania", "Kipushi", "Pweto", "Moba", "Kilwa", "Lubumbashi"],
    "Angola": ["Muanda", "Kahemba", "Kasaji", "Dilolo", "Tshikapa", "Lukula",
               "Kimvula", "Kenge"],
    "Republic of the Congo": ["Bolobo", "Kwamouth", "Mbandaka", "Bikoro", "Lukolela",
                              "Binza Meteo", "Kintambo", "Lingwala", "Kokolo", "Makala",
                              "Bandalungwa"],
}
mob = {}
for country, bzs in BORDER_ZONES.items():
    s = 0.0
    for a in AFFECTED_ZONES:
        if a not in M:
            continue
        for b in bzs:
            if b in zones and b != a:
                v = M[a].get(b)
                if v:
                    s += v
    mob[country] = s
mob_total = sum(mob.values())
MOB_SHARE = {k: (v / mob_total if mob_total else 0.0) for k, v in mob.items()}
# the single largest new channel: Buta (Bas-Uele, affected since 2026-08-01) -> Bondo
BUTA_TO_CAR = sum(M["Buta"].get(b) or 0 for b in BORDER_ZONES["Central African Republic"])
GOMBARI_TO_SSD = sum(M["Gombari"].get(b) or 0 for b in BORDER_ZONES["South Sudan"])

# --------------------------------------------------------------------------- #
# 7.  Model parameters chosen from the fits above (documented in the .md)       #
# --------------------------------------------------------------------------- #
PARAMS = dict(
    # ---- numbers ----------------------------------------------------------- #
    L0_mean=organic[-1]["organic_cases"],
    L0_sd_frac=0.07,                       # Mon-Sat scaling SD (3.8 %) + batch + noise
    r_now=0.085, r_now_sd=0.075,           # spans 4wk (+0.040) .. 2wk/provincial (+0.115)
    phi=0.75,
    r_inf=-0.015, r_inf_sd=0.060,
    p_up=0.12, up_lo=0.10, up_hi=0.30,
    p_dn=0.10, dn_lo=-0.25, dn_hi=-0.08,
    cfr_eff0=0.545, cfr_eff0_sd=0.055, cfr_eff_lo=0.35, cfr_eff_hi=0.70,
    cfr_drift=-0.006, cfr_drift_sd=0.014,
    lag_days=4,
    nb_size_cases=90.0, nb_size_deaths=70.0,
    batch_lo=0.02, batch_hi=0.07, batch_lump_p=0.10, batch_lump_med=0.28,
    # ---- under-reporting --------------------------------------------------- #
    cfr_obs_mean=0.495, cfr_obs_sd=0.033, cfr_obs_lo=0.42, cfr_obs_hi=0.58,
    cfr_true_a=16.5, cfr_true_b=31.4,      # median ~0.34, 90 % CI ~[0.24, 0.46]
    rr_deaths_a=11.5, rr_deaths_b=8.5,     # median ~0.577, 90 % CI ~[0.40, 0.75]
    uga_rr_cases_a=17.1, uga_rr_cases_b=2.65,
    uga_rr_deaths_a=12.6, uga_rr_deaths_b=3.35,
    # ---- late reporting ---------------------------------------------------- #
    Fnow_c_mean=F_MONSAT_C, Fnow_d_mean=F_MONSAT_D,
    Fnow_c_kappa=95.0, Fnow_d_kappa=80.0,  # Beta concentration (wide, skewed down)
    rho_c=0.88, rho_d=0.80, rho_kappa=22.0,
    F_max=0.995,
    uga_Fnow_c=0.78, uga_Fnow_d=0.80, uga_rho_c=0.88, uga_rho_d=0.85,
    # ---- spillover --------------------------------------------------------- #
    hazard_shape=1.6,
    lam_mean={"Uganda": 0.0720, "South Sudan": 0.0330,
              "Central African Republic": 0.0115, "Rwanda": 0.0130,
              "Kenya": 0.0055, "Burundi": 0.0052,
              "Republic of the Congo": 0.0050, "Tanzania": 0.0040,
              "Zambia": 0.0025, "Angola": 0.0025},
    p_local_given_import={"Uganda": 0.30, "South Sudan": 0.45,
                          "Central African Republic": 0.50, "Rwanda": 0.15,
                          "Kenya": 0.20, "Burundi": 0.35,
                          "Republic of the Congo": 0.35, "Tanzania": 0.30,
                          "Zambia": 0.30, "Angola": 0.30},
    # ---- turning-point regime bands (unchanged from 2026-07-28 onwards) ----- #
    band_plateau_lo=-0.06, band_plateau_hi=0.02,
    band_reaccel_base=0.05, band_reaccel_factor=1.35,
)

FIT = dict(
    forecast_date=FORECAST_DATE,
    anchor_date=ANCHOR_DATE,
    horizons=HORIZONS,
    days_from_anchor=DFA,
    current_week_ending=CURRENT_WEEK_END,
    affected_countries=["DRC"],
    countries=["DRC", "Uganda"],
    anchor=dict(DRC=dict(cases=ANCHOR_CASES, deaths=ANCHOR_DEATHS),
                Uganda=dict(cases=UGA_CASES, deaths=UGA_DEATHS)),
    crosschecked_days_vs_mirror=CROSSCHECKED_DAYS,
    weekly=weekly,
    organic=organic,
    monsat_shares=dict(cases=shares_c, deaths=shares_d,
                       mean_cases=F_MONSAT_C, mean_deaths=F_MONSAT_D,
                       sd_cases=SD_MONSAT_C, sd_deaths=SD_MONSAT_D),
    cohort_fullweek=dict(cases=COHORT_FULLWEEK_CASES, deaths=COHORT_FULLWEEK_DEATHS,
                         in_hand_cases=coh["new_cases"], in_hand_deaths=coh["new_deaths"],
                         days_in_hand=coh["days_in_hand"]),
    growth_cases=growth_cases, growth_deaths=growth_deaths,
    provincial=prov, provincial_weighted_log_growth=prov_weighted,
    Rt=dict(r_used=PARAMS["r_now"], Rt=r_to_R(PARAMS["r_now"]),
            Rt_2wk=r_to_R(growth_cases["2wk"]), Rt_4wk=r_to_R(growth_cases["4wk"]),
            doubling_time_weeks=math.log(2) / PARAMS["r_now"],
            gi_mean=GI_MEAN, gi_sd=GI_SD),
    cfr_eff_weekly=cfr_eff, cfr_eff_recent3=CFR_EFF_RECENT,
    resid_sd=dict(cases=RESID_SD_C, deaths=RESID_SD_D),
    uganda=dict(cases=UGA_CASES, deaths=UGA_DEATHS, last_case=UGA_LAST_CASE,
                last_confirming_source=UGA_LAST_CONFIRMING_SOURCE,
                declared_over="2026-07-28",
                p1_weeks=P1_WEEKS, p1_imports=P1_IMPORTS, p1_rate=LAM_P1,
                p2_weeks=P2_WEEKS, jeffreys_shape=JEFFREYS_SHAPE,
                jeffreys_rate=JEFFREYS_RATE, jeffreys_mean=JEFFREYS_MEAN),
    mobility=dict(poe_daily=POE, poe_total_daily=POE_TOTAL_DAILY,
                  flowminder_border_flow=mob, flowminder_border_share=MOB_SHARE,
                  buta_to_car_border=BUTA_TO_CAR, gombari_to_ssd_border=GOMBARI_TO_SSD),
    params=PARAMS,
)

os.makedirs(os.path.dirname(OUT), exist_ok=True)
json.dump(FIT, open(OUT, "w"), indent=1)

if __name__ == "__main__":
    print(f"cross-checked {CROSSCHECKED_DAYS} unrepaired days against the mirrored CSV")
    print(f"anchor {ANCHOR_DATE}: {ANCHOR_CASES} confirmed cases / {ANCHOR_DEATHS} confirmed deaths"
          f"  (cum CFR {ANCHOR_DEATHS/ANCHOR_CASES:.4f})")
    print(f"horizons {HORIZONS}  days_from_anchor {DFA}  current_week_ending {CURRENT_WEEK_END}")
    print("\nweekly reporting weeks (Mon-Sun):")
    for w, o in zip(weekly, organic):
        print(f"  {w['week_ending']}  in-hand {w['days_in_hand']}d  "
              f"new {w['new_cases']:7.1f}c /{w['new_deaths']:7.1f}d  "
              f"reported-full {o['reported_cases']:7.1f}/{o['reported_deaths']:7.1f}  "
              f"organic {o['organic_cases']:7.1f}/{o['organic_deaths']:7.1f}")
    print(f"\nMon-Sat shares cases {['%.4f' % s for s in shares_c]} mean {F_MONSAT_C:.4f} sd {SD_MONSAT_C:.4f}")
    print(f"Mon-Sat shares deaths {['%.4f' % s for s in shares_d]} mean {F_MONSAT_D:.4f} sd {SD_MONSAT_D:.4f}")
    print(f"cohort week full-week nowcast: {COHORT_FULLWEEK_CASES:.1f} cases / "
          f"{COHORT_FULLWEEK_DEATHS:.1f} deaths (naive pro-rata "
          f"{coh['new_cases']*7/coh['days_in_hand']:.1f} / {coh['new_deaths']*7/coh['days_in_hand']:.1f})")
    print(f"\norganic weekly log growth  cases  {{ {', '.join('%s: %+.4f' % (k, v) for k, v in growth_cases.items())} }}")
    print(f"organic weekly log growth  deaths {{ {', '.join('%s: %+.4f' % (k, v) for k, v in growth_deaths.items())} }}")
    print(f"provincial: {json.dumps({k: {kk: (round(vv, 4) if isinstance(vv, float) else vv) for kk, vv in v.items()} for k, v in prov.items()})}")
    print(f"share-weighted provincial log growth {prov_weighted:.4f}")
    print(f"Rt at r_now={PARAMS['r_now']}: {r_to_R(PARAMS['r_now']):.3f}; "
          f"at 2wk {r_to_R(growth_cases['2wk']):.3f}; at 4wk {r_to_R(growth_cases['4wk']):.3f}")
    print(f"weekly effective CFR {['%.3f' % v for v in cfr_eff]}  mean(last 3) {CFR_EFF_RECENT:.3f}")
    print(f"residual sd of organic log fits: cases {RESID_SD_C:.4f} deaths {RESID_SD_D:.4f}")
    print(f"\nUganda hazard: period1 {LAM_P1:.3f}/wk over {P1_WEEKS:.2f} wk; "
          f"period2 {P2_WEEKS:.2f} wk with 0 events; Jeffreys mean {JEFFREYS_MEAN:.4f}/wk")
    print(f"PoE passengers into Uganda: {POE_TOTAL_DAILY}/day over {len(POE)} zones")
    print("Flowminder affected-zone -> border-zone shares:")
    for k in sorted(MOB_SHARE, key=lambda z: -MOB_SHARE[z]):
        print(f"   {k:26s} flow {mob[k]:9.0f}  share {MOB_SHARE[k]:.4f}")
    print(f"   Buta -> CAR-border zones {BUTA_TO_CAR:.0f};  Gombari -> SSD-border zones {GOMBARI_TO_SSD:.0f}")
    print(f"\nwrote {OUT}")
