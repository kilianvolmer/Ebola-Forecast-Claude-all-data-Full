# 2026 Bundibugyo virus disease, DR Congo — combined five-deliverable forecast
### forecast_date 2026-11-17 · information cutoff 2026-11-17 · anchor 2026-11-14

One pass, one shared frame, five CSVs. Everything below is reproducible from the scripts
listed in §1.4; every current-outbreak count traces to a file in this repository; every
web input carries a URL and a date.

---

## 0. The frame (derived once, reused everywhere)

| field | value | derivation |
|---|---|---|
| `forecast_date` | **2026-11-17** | pipeline runtime contract (current UTC date) |
| information cutoff | **2026-11-17** | the shared issue time; nothing published later is used |
| `anchor_date` | **2026-11-14** | latest date ≤ cutoff on which `DRC_numerical_data_daily.csv` reports either cumulative metric |
| anchor, cases | **11 376** | `national_cumulative_confirmed_cases`, 2026-11-14 |
| anchor, deaths | **5 568** | `national_cumulative_confirmed_deaths`, 2026-11-14 |
| anchor, recovered | 3 083 | `national_cumulative_recovered_cases`, 2026-11-14 (context only) |
| `+1` | **2026-11-22**, `days_from_anchor` **8** | first Sunday strictly after 2026-11-17 |
| `+2` | **2026-11-29**, **15** | |
| `+3` | **2026-12-06**, **22** | |
| `+4` | **2026-12-13**, **29** | |
| `current_week_ending` | **2026-11-15** | latest Sunday on or before 2026-11-17 |
| window lengths | **[8, 7, 7, 7]** days | asserted in `_model.py`; `+1` is a bridging interval |
| `country` | **DRC** | the forecast country; neighbours enter only through 3.3 |
| neighbour set | **Angola, Burundi, Central African Republic, Republic of the Congo, Rwanda, South Sudan, Tanzania, Uganda, Zambia** | DRC's nine land-border neighbours |

`horizon_week_ending` in 3.5 equals `horizon_date` at the same `+k` (2026-11-15 + 7k), and
`forecast_date`, `anchor_date`, `days_from_anchor` and `horizon_date` are byte-identical
across all five CSVs — checked in `_validate.py`.

Kenya (9 confirmed cases, last 2026-10-19), Nigeria (1 case, 2026-10-20), Switzerland,
the United Kingdom, Germany and France have recorded cases or medical evacuations in this
outbreak but share **no land border with DRC**, so none appears in the spillover CSV.

---

## 1. Sources

### 1.1 Current-outbreak counts — in-repo only

* **`data/processed/DRC_numerical_data_daily.csv`** — the reference series for every count
  in every deliverable. Columns used: `national_cumulative_confirmed_cases`,
  `national_cumulative_confirmed_deaths`, `national_cumulative_recovered_cases`,
  `national_suspected_cases_in_isolation`. Extends 2026-05-14 → **2026-11-14**; gaps at
  2026-10-07/08 (cases and deaths blank) and 2026-11-02 (row absent) are handled as longer
  *intervals*, never interpolated into the fit.
  `DRC_numerical_data_daily_metadata.json` confirms the upstream source
  (`INRB-UMIE/BDBV2026-Data`, INSP sitrep processed CSVs) and `latest_value` 11 376 / 5 568.
* **`data/processed/uganda/numerical_data_uganda_cases.csv`** and
  `numerical_data_uganda_metadata.json` — Uganda's May–July 2026 cases in this outbreak:
  cumulative **20** confirmed, series end 2026-07-28, dashboard "updated 112 days ago".
  Uganda's last confirmed case is **2026-06-21**; this is the base-rate clock for 3.3.
* **`data/spread-summaries/spread_summary.json`** — INSP SitReps N°178–N°184 (reporting days
  8–14 November 2026) give the daily national totals, the province split and the
  health-zone split used throughout; also the affected-location register (status, first and
  last confirmed case date) used for the spillover border shares.
* **`data/context-summaries/context_summary.json`** — INSP/WHO/Africa CDC daily operational
  record: laboratory throughput and positivity, contact follow-up, safe-burial and
  post-mortem swab performance, point-of-entry completeness, strikes, security incidents.
* **`data/npi-summaries/npi_summary.json`**, **`data/pharma-summaries/pharma_summary.json`** —
  response measures, Uganda's border package, the Ervebo frontline campaign and the trials.
* **`data/raw/bdbv2026_mobility_data/`** with
  **`data/processed/README_bdbv2026_mobility_data.md`** — the only *measured* cross-border
  movement table in the repository: DRC → Uganda point-of-entry passengers per week by DRC
  health zone (Ariwara 3 137; Aru 3 964; Binza 919; Boga 1 846; Kamango 9 158;
  Mahagi 4 150; Mutwanga 7 326; total ≈ 30 500/week, `retrieved_on 2026-05-18`).
* **Prior forecasts** `forecasts/all/*/2026-09-29…2026-11-10_full.csv` and
  `reasoning/2026-11-10_all-forecast-full.md` — scored in §2, used as a prior, not copied.

### 1.2 Method, parameter and context inputs from the web (cited; no count taken from them)

| what it is used for | source | URL | date |
|---|---|---|---|
| **trend anchor + outbreak-size cross-check**: latest growth rate −0.002…+0.006/day (30% CrI), R 0.97–1.09 (30%), 0.76–1.40 (90%); cumulative infections 20 118–24 013 (30% CrI) against 10 532 confirmed; CFR 0.49–0.55 (30%) | epiforecasts **BVDOutbreakSize** stable report, data as of 2026-11-01, last updated 2026-11-06 | https://epiforecasts.io/BVDOutbreakSize/stable/estimates/summary (also github.com/epiforecasts/BVDOutbreakSize; Zenodo DOI 10.5281/zenodo.23588453) | retrieved **2026-11-17** |
| genome-based reproduction number for the established-response phase: **R = 0.86 (95% HPD 0.73–0.99)** for 15 Jun – 27 Sep 2026 (split at 1 Aug: 0.95 before, 0.70 after) | virological.org, phylodynamic R thread | https://virological.org/t/reproduction-number-of-the-2026-bundibugyo-virus-disease-outbreak-over-time-phylodynamic-estimates-from-genomes-collected-up-to-6-september-2026/1047/4 | 2026-10-25 |
| **generation time** gamma, mean **15.3 d**, SD 9.3 — used for every Rt proxy | R0/generation-interval analysis | https://pmc.ncbi.nlm.nih.gov/articles/PMC13380055/ | 2026-07-07 |
| historical BDBV **CFR 32.8% (95% CI 25.8–40.2)** (an *ascertained* CFR, so an upper bound on a true population CFR) | 'Bundibugyo virus disease evidence map', EClinicalMedicine | https://pmc.ncbi.nlm.nih.gov/articles/PMC13571551/ | 2026-09-03 |
| modelled **infection fatality ratio 0.46** (the upper literature anchor for CFR_true) | decentralised-PCR modelling preprint | https://www.medrxiv.org/content/10.64898/2026.09.29.26364338v1.full | 2026-10-05 |
| historical under-ascertainment benchmark for BDBV (2007 Uganda reanalysis: ~15%, 95% CrI 2.7–31.7) | Emerging Infectious Diseases early release | (EID Oct 2026 issue, early release 2026-09-16) | 2026-09-16 |
| true epidemic size **2–4×** reported (WHO) | STAT News (AP) | https://www.statnews.com/2026/07/22/congo-ebola-outbreak-1000-deaths/ | 2026-07-22 |
| **30–40% of cases detected** (Africa CDC, Yap Boum); "about three times" | The Canadian Press (AP) 2026-08-21; ABC News (AP) 2026-09-02 | — | 2026-08/09 |
| true size **3–4×** surveillance (WHO Secretariat triangulation) | WHO EB/triangulation note recorded in `flexible_summary.json` | — | 2026-08-12 |
| **80% of new cases detected outside health surveillance**; **>65% of deaths in the community** (Africa CDC); AP's contrasting "about one third" | Al Jazeera 2026-11-15; ABC News (AP) 2026-11-15; L'Economiste Maghrebin 2026-11-16 | https://www.aljazeera.com/news/2026/11/15/africa-cdc-says-ebola-outbreak-in-dr-congo-still-not-under-control · https://abcnews.com/International/wireStory/ebola-outbreak-remains-control-congo-6-months-response-138153553 | 2026-11-15/16 |
| zones brought under control (Mongbwalu, Nyankunde, Nizi, Rwampara, Butembo), Bunia declining, **"up to 500 new cases still reported weekly"**, ~3 000 recoveries | Radio Okapi, WHO (Chikwe Ihekweazu) | https://www.radiookapi.net/2026/11/16/actualite/sante/ebola-en-rdc-pres-de-3-000-guerisons-enregistrees-en-six-mois-selon-loms | 2026-11-16 |
| Tshopo >42 days and parts of Bas-Uele >30 days without a case; transmission persists on the Wamba–Bolebole axis, southern Ituri and northern North Kivu; ~2 000 beds in 109 centres; 400–500 cases/week | Actualite.cd (joint WHO/INSP press conference, Bunia, 12 Nov) | https://actualite.cd/2026/11/13/ebola-en-rdc-malgre-le-renforcement-de-la-riposte-la-transmission-reste-active-dans | 2026-11-13 |
| **Mambasa resurgence**: ~20 new confirmed cases a week for three weeks, 28 treatment beds, patients held in non-specialised centres | Radio Okapi | https://www.radiookapi.net/2026/11/12/actualite/sante/recrudescence-des-cas-debola-mambasa-les-capacites-de-prise-en-charge | 2026-11-12 |
| **Cantine-Aloya attack**: >1 000 contacts lost to follow-up, 3 confirmed cases untraced; 81 attacks on health structures verified | Radio Okapi 2026-11-12; Actualite.cd 2026-11-14/15; Xinhua 2026-11-13 | https://www.radiookapi.net/2026/11/12/actualite/sante/ebola-en-rdc-loms-alerte-sur-limpact-de-linsecurite-sur-la-riposte | 2026-11-12…16 |
| **~3/4 of Beni patients infected in a health facility**; ~2/3 of last month's deaths in communities (MSF, 12 Nov) | Actualite.cd | https://actualite.cd/2026/11/14/ebola-msf-deplore-les-conditions-de-travail-des-prestataires-engages-dans-la-riposte-en | 2026-11-14 |
| Katwa daily new cases fell from ~15 to 2–3; residents "have stopped resisting" | Radio Moto | https://www.radiomoto.net/2026/11/10/butembo-baisse-des-cas-debola-a-katwa-un-signal-encourageant-selon-le-docteur-papy-mafuta/ | 2026-11-10 |
| Butembo: hospital beds ~20% occupied while the morgue exceeds 100% | Radio Moto | https://www.radiomoto.net/2026/11/05/nord-kivu-le-docteur-esdras-masingo-inquiet-de-la-faible-frequentation-des-structures-sanitaires-dans-la-zone-de-sante-de-butembo/ | 2026-11-05 |
| **Butembo and Katwa treatment/transit centre staff on strike** over two months' arrears; civil society says the epidemic is not mastered there | Radio Okapi | https://www.radiookapi.net/2026/11/15/actualite/sante/la-societe-civile-de-butembo-alerte-sur-les-risques-lies-la-greve-des | 2026-11-15 |
| national totals corroborating the in-repo series (11 376 / 5 568 as of 14 Nov, 68 health zones, 8 provinces) | Outlook India | — | 2026-11-16 |
| Ituri cases falling but resistance persisting at the PK 47 / PK 51 mining sites and vandalism at Niania | Radio Okapi | https://www.radiookapi.net/2026/11/16/actualite/sante/ebola-en-ituri-baisse-des-cas-positifs-mais-les-risques-de-propagation | 2026-11-16 |
| Uganda's 1 November border package (non-essential DRC nationals returned, 21-day self-funded quarantine for returning Ugandans, no transit), strengthened surveillance | Africa CDC, via `npi_summary.json` | — | 2026-11-01…04 |

Where web figures conflict with the series (e.g. Al Jazeera's 10 444 infections / 5 376
deaths "as of Monday", 3 Nov, against 10 532 / 5 126 on 1 Nov in the series), **the in-repo
series wins** and the disagreement is recorded in §3.4. One substantive disagreement is
noted and *not* resolved: Dr Ahuka's statement that **Tshopo has gone more than 42 days
without a case** (12 Nov) is contradicted by INSP's own SitReps N°182–184, which record
2 + 2 + 5 = 9 new confirmed cases in Tshopo on 12–14 November. The series and the SitReps
are the reference; the statement is treated as referring to particular Kisangani zones.

### 1.3 Safety boundary

Only population-level surveillance quantities, published epidemiological summaries and
forecasting methods are used. Sources that mix safe public-health context with
operational biological, laboratory, clinical or protocol detail were read only for the
high-level epidemiological finding (counts, coverage percentages, delays, completeness
rates); nothing operational is reproduced here, and nothing in this file or in the CSVs is
actionable at an individual level. Vaccination is discussed only as population coverage
against a stated target.

### 1.4 Code (all under `reasoning/code/`, prefix `2026-11-17_all-forecast-full_`)

| script | what it does | artefact |
|---|---|---|
| `_score_prior.py` | scores every published `type=new` row of the seven previous rounds | `_score_prior.json` |
| `_frame.py` | shared frame, weekly windows, slopes, day-of-week factors, NB dispersion, BMA trend fit | `_frame.json` |
| `_model.py` | 400 000-path simulation → **Numbers** and **Turning points** CSVs | `_sim.json` |
| `_underreporting.py` | **Underreporting** nowcast and **Late reporting** cohort model → two CSVs | `_underreporting.json` |
| `_spread.py` | **Spillover** hazard model → spread CSV | `_spread.json` |
| `_sensitivity.py` | independent benchmarks + one-at-a-time sensitivity of the +4 median | `_sensitivity.json` |
| `_validate.py` | the self-check in §11, run on the written CSVs | stdout |

`_frame.py`, `_score_prior.py` and `_validate.py` run on any Python 3.11+;
`_model.py`, `_underreporting.py`, `_spread.py` and `_sensitivity.py` need numpy and were
run with `/usr/local/bin/python3.13`. Seed **20261117** throughout.

---

## 2. Scoring the previous rounds, and what changed as a result

### 2.1 The score (`_score_prior.py` → `_score_prior.json`)

Every `type = new` row of the rounds 2026-09-29 … 2026-11-10 is compared with the series as
it now stands. `+1` rows are the anchor→horizon bridging interval; `+k ≥ 2` rows are the
7 days ending `horizon_date`. Windows running past 2026-11-14 are scaled by the elapsed
share and scored only when ≥ 80% elapsed. **52 horizons scored.**

```
all 52      mean percentile 67.8   median 76.7   90% coverage 0.923   median obs/median 1.150
  cases 26  mean 66.6   coverage 1.000   median ratio 1.157
  deaths 26 mean 68.9   coverage 0.846   median ratio 1.134
  +1  16    mean 66.7   cov 0.938   ratio 1.094
  +2  14    mean 61.6   cov 0.929   ratio 1.108
  +3  12    mean 69.6   cov 0.917   ratio 1.256
  +4  10    mean 76.1   cov 0.900   ratio 1.279
```

Round by round (mean percentile / 90% coverage / median obs÷median):

| round | n | mean pct | cov90 | median ratio |
|---|---|---|---|---|
| 2026-09-29 | 8 | 89.6 | 0.88 | 1.343 |
| 2026-10-06 | 16 | 81.7 | 0.94 | 1.247 |
| 2026-10-13 | 8 | 78.4 | 0.88 | 1.161 |
| 2026-10-20 | 8 | 60.0 | 0.88 | 1.054 |
| 2026-10-27 | 6 | 29.0 | 1.00 | 0.888 |
| 2026-11-03 | 4 | 22.1 | 1.00 | 0.913 |
| **2026-11-10** | 2 | **65.1** | 1.00 | **1.050** |

**The previous round, resolved as far as the data allow.** Its `+1` window (2026-11-08 →
2026-11-15) is 87.5% elapsed: observed 456 cases and 245 deaths in the seven days to
2026-11-14, scaled to the 8-day window **521.1** and **280.0**.

| metric | published median | scaled observed | ratio | percentile |
|---|---|---|---|---|
| cases | 509 | 521.1 | 1.024 | **58.7** |
| deaths | 260 | 280.0 | 1.077 | **71.4** |

Its **turning point** calls resolve likewise. For cases, that round set `W_now` = 455.6/wk
and `μ₊₁` = −3.7% with a band of ±0.105 in log; the realised weekly-equivalent rate was
456.0, i.e. `r` = +0.001, so |r − μ| = 0.038 < 0.105 → **`continued_trend`**, the bin it
weighted **0.65**. For deaths, `W_now` = 227.5 and the realised rate 245 gives r = +0.074,
|r − μ| = 0.108, a whisker outside the band of 0.105 and below θ = 0.142 → **`plateau`**,
a bin it weighted only **0.09**. That is a boundary case, not a clean miss, but it is the
right way round to report it.

Its **spillover** call was borne out again: ANY_NEIGHBOUR imported at +1 was 0.062 and
Uganda 0.047; **no land-border neighbour reported a confirmed BDBV case**, and WHO's
external situation report 25 (data to 2026-11-07) leaves Kenya at nine cases (last
2026-10-19) and Nigeria at one.

### 2.2 The calibration regression, and why I apply **no** growth shift this round

Regressing `log(observed ÷ published median)` on weeks from the round's anchor to the
window centre, with round fixed effects:

| metric | pooled b (/wk) | within-round b (/wk) | pre-block (≤10-20) | post-block (≥10-27) |
|---|---|---|---|---|
| cases | +0.0416 | +0.0115 | **+0.0213** (20 windows) | **−0.0896** (6 windows) |
| deaths | +0.0726 | +0.0447 | **+0.0499** | **−0.0094** |

Round intercepts, cases: +0.283, +0.194, +0.124, −0.047, −0.110, −0.102, **+0.017**;
deaths: +0.240, +0.115, +0.095, +0.046, −0.177, −0.179, **+0.049**.

The sequence has now **changed sign twice**. The rounds that extrapolated growth into a
fall (10-27, 11-03) over-predicted; the round that extrapolated a fall into a flat week
(11-10) under-predicted, and its intercept is back above zero. The two blocks disagree by
0.11 log/wk and the post-block rests on five within-round degrees of freedom. There is no
sign-stable bias to correct. **`CALIB_GROWTH_SHIFT_WK = 0.0`** (last round applied
−0.0066/wk). What the record *does* support is a different lesson: the series mean-reverts
around a slowly-moving plateau, and every round that trusted a short-window slope paid for
it. That lesson is implemented as structure, not as a shift — see §4.1.

### 2.3 Nine changes carried into this round

1. **No growth recalibration** (§2.2).
2. **Trend sources are averaged as a mixture, not a linear blend**, so disagreement between
   them *widens* the predictive band instead of shrinking it (§4.1).
3. **A new external trend anchor**: the epiforecasts BVDOutbreakSize posterior, retrieved
   inside this cutoff, enters with weight 0.20 (§4.1).
4. **The anchor-week "suppression dip" is dropped** — the previous round priced it at
   P = 0.55, and the week that followed refutes it (§3.2) — and replaced by a
   *forward-looking* strike-suppression term tied to stoppages that began 12–15 November.
5. **`P_HARMON_STEP` 0.18 → 0.12** on another sixteen SitReps published on the
   un-harmonised basis (§4.5).
6. **The deaths regime extrapolation now carries the death:case ratio's own mean reversion**
   (§5.2). Last round it did not, which charged ratio reversion to `peak_decline`.
7. **Underreporting**: a third, down-weighted likelihood from the epiforecasts
   outbreak-size interval; `q_c` cut on the fall in the community share of reported deaths
   (§7).
8. **Late reporting**: the cases' contact-list ("fast") share cut 0.26 → 0.22 on Africa
   CDC's 80%-outside-surveillance statement; the deaths' fast share raised 0.34 → 0.37 on
   treatment-centre deaths rising from 35.7% to 40.4% of reported confirmed deaths (§8).
9. **Spillover**: Uganda's border pressure re-allocated toward North Kivu (the
   Mutwanga–Beni–Oicha corridor carried 104 of the 139 health-zone-attributed North Kivu
   cases of the anchor week) and away from Ituri (Mahagi and Aru reported none); Nord-Ubangi
   lifted (§6).

---

## 3. Current state — the read that drives everything

### 3.1 Seven-day windows ending on the anchor weekday (Saturday)

| week ending | confirmed cases | confirmed deaths | deaths ÷ cases |
|---|---|---|---|
| 2026-09-26 | 395 | 202 | 0.511 |
| 2026-10-03 | 477 | 213 | 0.447 |
| 2026-10-10 | 434 | 222 | 0.512 |
| 2026-10-17 | 477 | 225 | 0.472 |
| 2026-10-24 | 509 | 280 | 0.550 |
| 2026-10-31 | 503 | 262 | 0.521 |
| 2026-11-07 | 453 | 220 | 0.486 |
| **2026-11-14** | **456** | **245** | **0.537** |

Log-slopes of the weekly counts (`_frame.json → slopes`):

| window | cases | deaths |
|---|---|---|
| 3 weeks | **−4.79 %/wk** | −3.30 %/wk |
| 4 weeks | −4.25 | −5.59 |
| 5 weeks | −2.04 | −0.71 |
| 6 weeks | +0.23 | +1.03 |
| 8 weeks | **+1.51** | +2.69 |
| 10 weeks | −0.72 | +0.11 |
| 13 weeks | −1.58 | −1.46 |

Day-of-week-neutral rates at the anchor: cases **65.14/day** over 7 d, 64.93 over 14 d,
67.24 over 21 d, 68.61 over 28 d; deaths 35.00, 33.21, 34.62, 35.96. The 7-day and 14-day
case rates are now **the same** — the short rate has stopped falling. Realised five-week
log sd of the weekly counts: **U_cases = 0.0539**, **U_deaths = 0.1014**.

**The headline fact of this round: two flat weeks, 453 then 456.** The previous round
forecast the week to 2026-11-15 at a weekly-equivalent 446 and the series delivered 456.

### 3.2 Was the previous week's fall real, and has it continued? — the test the data now answer

The 2026-11-10 round left the question open at P = 0.55 that the anchor week was
*suppressed* rather than genuinely lower. The week 8–14 November settles most of it:

* **Testing rose and yield fell.** WHO (data to 7 November) records 3 328 samples tested
  nationally during 1–7 November, 439 (13.2%) positive, against 2 900 samples and 17.2%
  the week before. INSP's daily laboratory line for the five reported days 10–14 November
  gives **2 971 samples analysed by the laboratories that transmitted their data with 334
  positive — 11.2%**, i.e. **594/day against 475/day** a week earlier, a **25% rise in
  throughput at a falling positivity**. The daily positive counts (72, 83, 57, 62, 60) equal
  the series' daily increments exactly, so the laboratory line *is* the confirmed-case line
  and the laboratory leg is not the bottleneck.
* **Case finding recovered.** National contact follow-up, which collapsed to 69.8% on
  7 November, ran **85.5 / 80.9 / 82.6 / 83.8 / 83.1 %** on 10–14 November — still below
  INSP's 95% threshold, but no longer in free fall.
* **No catch-up surge arrived.** If the previous week had been suppressed, the recovery of
  follow-up would have produced a visible rebound. Weekly confirmations went 453 → 456.

**So the fall of late October is real and has flattened, not continued.** That is why the
dip model is dropped and why the central trend is flatter than the 3- and 4-week slopes.

Two caveats are priced instead. (i) **The contact denominator moved violently**: contacts
under follow-up fell from 33 828 across six provinces on 13 November to **25 864 across
five on 14 November**, a one-day loss of 7 964 (−23.5%) driven by Ituri (11 510 → 5 298,
−54%), so the published rates "are not comparable between the two days" (INSP). (ii) **New
stoppages began inside the cohort week**: Butembo and Katwa treatment/transit centre staff
struck over two months' arrears (Radio Okapi, 15 Nov), the Kasenyi treatment centre in Ituri
remained struck from 8 November, and the **Yakoma laboratory in Nord-Ubangi was
non-operational on 14 November with 51 samples blocked and no sample taken at all in the
province that day**.

### 3.3 Where the cases are coming from

INSP's province split of **new** confirmed cases, SitReps N°178–184 (8–14 November):

| province | 8 | 9 | 10 | 11 | 12 | 13 | 14 | total | share | previous week |
|---|---|---|---|---|---|---|---|---|---|---|
| Ituri | 40 | 30 | 44 | 37 | 25 | 40 | 28 | **244** | **53.5%** | 48.4% |
| North Kivu | 23 | 17 | 24 | 41 | 26 | 7 | 25 | **163** | **35.7%** | 44.6% |
| Haut-Uélé | 5 | 5 | 3 | 5 | 4 | 13 | 2 | **37** | **8.1%** | 6.1% |
| Tshopo | 2 | 0 | 0 | 0 | 2 | 2 | 5 | **11** | **2.4%** | 0.6% |
| Nord-Ubangi | 0 | 0 | 1 | 0 | 0 | 0 | 0 | **1** | 0.2% | 0.3% |
| **total** | | | | | | | | **456** | | 453 |

Health-zone totals over the same week (from the zone-level SitRep lines; 390 of the 456 are
zone-attributed in those lines):

```
Mandima 75 · Beni 65 · Bunia 49 · Mangala 34 · Mambasa 25 · Oicha 21 · Mutwanga 18 ·
Nizi 12 · Rwampara 10 · Katwa 9 · Lita 8 · Pawa 8 · Watsa 7 · Kalunguta 6 · Masereka 5 ·
Isiro 5 · Vuhovi 5 · Mongbwalu 4 · Boma Mangbetu 4 · Kabondo 4 · Mabalako 4 · Butembo 2 ·
Komanda 2 · Musienene 2 · Wamba 2 · Makiso-Kisangani 2 · Lubero 2
```

**Mandima (75) is now the single largest zone, ahead of Beni (65).** With Mambasa (25) and
Mangala (34) it forms a southern-Ituri forest-and-mining axis of 134 cases a week — exactly
the resurgence Radio Okapi reported on 12 November and that INSP's own meeting at Mambasa
on 9 November described as "an increase of cases at Mambasa, Salama, Mputu and Binase" with
weak adherence to safe burial and swabbing. Against it, **Butembo (2) and Katwa (9)** have
collapsed from the zones that drove North Kivu in September, consistent with the Katwa
clinician's "15 → 2 or 3 a day" and with WHO's 16 November statement that Butembo,
Mongbwalu, Nyankunde, Nizi and Rwampara are controlled. **Watsa (Haut-Uélé)** is new, its
first confirmed case dated 2026-11-11.

### 3.4 What pulls each way inside the four-week window

**Down.** Several large foci are being closed out (WHO 16 Nov); testing up 25% at falling
positivity; Katwa 15 → 2–3 cases/day; Ituri ring opening reached 47/47 on 12 November; the
North Kivu package of 13 measures has been in force since 19 October; the Ervebo frontline
campaign reached 3 352 people in five North Kivu health zones by 14 November, which matters
specifically because MSF reports ~3/4 of Beni patients were infected in a health facility.

**Up.** Mandima/Mambasa resurgence against 28 treatment beds, with patients held in
non-specialised centres; Watsa and Nord-Ubangi as new foci, the latter with a
non-operational laboratory; **>1 000 contacts lost to follow-up and three confirmed cases
untraced after the Cantine-Aloya attack**; 80% of new cases detected outside surveillance
(Africa CDC); North Kivu ring activation at 26.7–38.7% with household decontamination
16.7–41.9%; 16 of 20 priority facilities with no functional triage zone; community
resistance at the PK 47/PK 51 mining sites and at Bafwasende.

**Reporting rather than transmission.** The Butembo/Katwa and Kasenyi strikes; the Yakoma
laboratory stoppage; the Ituri contact-denominator collapse; Tshopo's safe burials failing
outright on 11, 12 and 13 November (0 of 7, 0 of 1, 0 of 5, no body swabbed); Bas-Uélé with
22 post-mortem swabs a day but **no burial team at all**; point-of-entry completeness 56% in
South Kivu and 64–82% in Bas-Uélé.

---

## 4. Deliverable 3.1 — Numbers

`forecasts/all/numbers/2026-11-17_full.csv` — 16 rows. Produced by `_model.py`, 400 000
paths over the 29 days 2026-11-15 → 2026-12-13, seed 20261117.

### 4.1 Trend: a BMA on the series, then a **mixture** with two external anchors

`_frame.py` fits, for each look-back window W ∈ {14, 21, 28, 35, 42, 56, 70} days, a
negative-binomial log-linear model on the **interval** increments,
E[y] = exp(a + b·t)·E, where E is the window's day-of-week exposure (so the 2026-10-07/08
nulls and the missing 2026-11-02 row enter as longer intervals, never as interpolated days).
Day-of-week factors come from 1-day increments since 2026-08-06, shrunk 70% toward 1. The
2026-07-22 reconciliation (+369 cases, +236 deaths in one day) is excluded from every
window. Estimated NB dispersion on the last 56 days: **k_cases 32.0, k_deaths 42.4**.

Each window's slope is shrunk toward flat by a normal–normal update at
`GROWTH_PRIOR_SD_WK = 0.055`, and the windows are weighted half equally, half by a softmax
of each fit's log-likelihood **evaluated on one common set** (the increments of the last
21 days), so a short window is not rewarded for having fewer points to explain:

| window | raw %/wk | se %/wk | weight | shrunk %/wk | intercept /day |
|---|---|---|---|---|---|
| 14 d | −3.34 | 10.70 | 0.148 | −0.68 | 62.44 |
| 21 d | −7.16 | 5.43 | 0.181 | −3.59 | 59.68 |
| 28 d | −5.73 | 3.51 | 0.175 | −4.04 | 60.54 |
| 35 d | −3.38 | 2.52 | 0.150 | −2.78 | 62.59 |
| 42 d | −1.07 | 2.00 | 0.125 | −0.94 | 65.51 |
| 56 d | +1.23 | 1.26 | 0.100 | +1.17 | 69.59 |
| 70 d | −0.97 | 0.89 | 0.121 | −0.95 | 64.96 |

Weighted mean of the shrunk slopes: **BMA = −2.005 %/week**.

That BMA is then **mixed** (not linearly blended) with two anchors. On each path one of
three sources is drawn:

| source | weight | centre | sd | why |
|---|---|---|---|---|
| BMA on the in-repo series | **0.65** | −2.005 %/wk | its own posterior × `GROWTH_SE_INFLATE` 1.30 | the reported series is the forecast target |
| epiforecasts BVDOutbreakSize latest growth rate | **0.20** | **+1.41 %/wk** (+0.002/day) | **0.070 /wk** (trimmed from its 90% CrI −0.019…+0.025/day, because it is fitted to the same series) | an independent nowcast inside the cutoff, jointly fitting suspected cases, deaths, confirmed cases and exportations |
| a flat anchor | **0.15** | 0 %/wk | 0.040 /wk | the series has oscillated about a plateau for eight weeks (U_cases 0.054) and every round that trusted a short slope was punished (§2.2) |

A mixture is the honest choice here: the three disagree by 3.4 percentage points a week,
and a linear blend would have reported a *narrower* band than any one of them.

Two further named, evidence-tied, one-sided effects are added on top:

| effect | probability | size | evidence |
|---|---|---|---|
| `CONTROL_EFFECT` | **0.45** | **−1.2 %/wk** | WHO 16 Nov: Mongbwalu, Nyankunde, Nizi, Rwampara, Butembo controlled; Tshopo >42 d and parts of Bas-Uélé >30 d case-free (Ahuka, 12 Nov); Katwa 15 → 2–3/day |
| `RESURGENCE_EFFECT` | **0.40** | **+1.2 %/wk** | Mandima 75 cases in the anchor week; Mambasa ~20/wk rising for three weeks against 28 beds; Watsa and Nord-Ubangi new foci; >1 000 contacts lost at Cantine-Aloya |

They nearly cancel in the mean (−0.54 + 0.48 = −0.06 %/wk) and widen the distribution,
which is the intended behaviour: the evidence genuinely points both ways.

**Central weekly growth of reported confirmed cases: g = −1.10 %/week.**
Rt proxy at the published generation time (15.3 d): **Rt ≈ 0.976** centrally
(0.898 at the 3-week slope, 1.033 at the 8-week slope). Implied halving time ≈ 63 weeks —
i.e. a plateau with a slight downward tilt, not a decline.

### 4.2 Level

```
L0 = 0.40 × BMA intercept (63.03/day) + 0.35 × 7-day rate (65.14) + 0.25 × 14-day rate (64.93)
   = 64.25 cases per day-of-week-neutral day  =  449.7 confirmed cases/week
```
against 456 observed in the week to the anchor. Multiplicative uncertainty
`LEVEL_LOG_SD = 0.055` (the three estimators span 63.0–65.1/day, 3.3%; cut from 0.060 last
round because the anchor week is no longer under suspicion of suppression). No calibration
level shift is applied.

### 4.3 Simulation

Per path: a growth draw from the §4.1 mixture; a daily growth random walk
(`GROWTH_RW_SD_DAY = 0.0075`); a one-off regime step somewhere in the window
(`P_REGIME_STEP = 0.33`, sd 7.5 %/wk); a shared daily reporting-activity multiplier
(`SHARED_DAY_LOG_SD = 0.055`) applied to both metrics, which reproduces their observed
same-day co-movement on the SitRep; an ascertainment drift
(`ASCERT_DRIFT_MEAN_DAY = 0`, sd 0.0020/day — **stable ascertainment assumed**, ±1.4 %/wk
at 1 sd); day-of-week factors; negative-binomial observation noise. `+1` covers days 1…8
(the anchor is a Saturday and the first horizon Sunday is 2026-11-22); `+2…+4` are the three
following 7-day windows. Window day counts asserted as **[8, 7, 7, 7]**; day-of-week
exposures **[7.999, 7, 7, 7]** (cases) and **[8.016, 7, 7, 7]** (deaths).

### 4.4 Deaths = cases × a mean-reverting death:case ratio

On the 13 clean anchor-aligned weeks the weekly log death:case ratio has a geometric mean
**ρ̄ = 0.5067** with log sd 0.070 — about what counting noise on ~460 cases and ~235 deaths
a week already produces. So λ_D(d) = λ_C(d)·ρ(d) with log ρ an Ornstein–Uhlenbeck path:

```
log ρ(d) = log ρ̄ + (log ρ₀ − log ρ̄)·exp(−φ·d/7) + δ·d/7
ρ₀ = 0.5323   (0.40 × BMA ratio 0.5414 + 0.35 × 7-day ratio 0.5373 + 0.25 × 14-day 0.5116, in logs)
ρ̄ = 0.5067    drawn with sd 0.035
φ  ~ U(0.35, 1.60) per week
δ  ~ N(0, 0.015) per week        (RHO_DRIFT_MEAN = 0: the deaths-specific calibration need is ~0)
```

ρ₀ sits **above** ρ̄ this round (0.5323 vs 0.5067), so the reversion transient is mildly
*downward*. The anchor week's 245 deaths are 6.0% above the ratio expectation
456 × 0.5067 = 231.1, which is 0.92 Poisson sd — high, but noise, not a severity change.
Median reported death:case by horizon: **0.525, 0.515, 0.512, 0.511**.

### 4.5 Reporting-layer events priced into the window

| event | probability | size | where |
|---|---|---|---|
| **strike-related notification suppression** | `P_STRIKE = 0.45` | 4.0 ± 3.0% of notifications (clipped 0–14%) | week +1 |
| … persisting into +2 | `P_STRIKE_PERSIST = 0.50` | same loss | week +2 |
| … catch-up when it ends | `STRIKE_CATCHUP = 0.45` | 45% of what was suppressed, 60/40 over the two weeks after | +2/+3 (or +3/+4) |
| backlog / reconciliation release (both metrics) | `P_BACKLOG = 0.15` | +10 ± 5% | any one week |
| **Ituri mortality harmonisation step (deaths only)** | **`P_HARMON_STEP = 0.12`** | **+314 × lognormal(0, 0.30)**, one week, arrival weights (0.30, 0.27, 0.23, 0.20) | any one week |

The strike term is **forward-looking**, not a re-reading of the anchor week. Its evidence:
the Butembo and Katwa treatment and transit centres struck over two months' arrears
(Radio Okapi, 15 Nov); the Kasenyi treatment centre in Ituri has been struck since
8 November; three Ituri points of control struck over unpaid September/October bonuses on
12 November; the Yakoma laboratory was non-operational on 14 November with 51 samples
blocked. Against it, the health minister announced direct payment of response workers and
payroll digitisation on 16 November, which is why persistence is only 0.50 and the loss is
4% rather than the 5.5% the previous round used for a national-scale event. Catch-up is 45%
rather than 1.0 because what is lost is case *finding*, only partly recoverable: an unvisited
contact may surface later as a community case or a swabbed community death, but some never do.
Mean weekly reporting multiplier: **0.985, 0.997, 1.011, 1.007** — deliberately near-neutral
on the centre, two-sided on the shape.

**The harmonisation step, cut 0.18 → 0.12.** INSP SitRep N°169 (data of 30 October)
published a national cumulative of 5 372 confirmed deaths after a harmonisation covering 97%
of Ituri's health zones that raised the province from 3 436 to 3 750 (+314); N°170 reverted,
and **sixteen further SitReps (N°169 … N°184, data to 14 November) have been published on
the un-harmonised basis**, which the in-repo series follows. A Bayesian update of last
round's 0.18 against its own first-week arrival weight of 0.34 gives
0.18 × 0.66 ÷ (1 − 0.18 × 0.34) = **0.127**; set to **0.12**. Realised arrival
probabilities: P(step by +k) = 0.036, 0.068, 0.096, **0.120**.

### 4.6 Intervention effects: assessed, not assumed

* **Non-pharmaceutical — included, inside `CONTROL_EFFECT`.** The North Kivu package of
  13 measures has been in force since 19 October; a transmission change then reaches the
  *reported* confirmed series after about one generation interval (15.3 d) plus the
  onset-to-report delay (median mean 10.1 d, §8), i.e. from roughly 13 November — so most of
  it is already inside the fitted trend, and it is not double-counted as a separate term.
  What is still ahead is the zone-level closure WHO described on 16 November, which is what
  `CONTROL_EFFECT` prices at 0.45 × 1.2 %/wk.
* **Pharmaceutical — assessed and set to ZERO** (`PHARMA_GROWTH_EFFECT = 0.0`). No vaccine
  or therapeutic is approved against Bundibugyo virus; Ervebo is licensed against *Zaire
  ebolavirus* and its use here is frontline/compassionate and research. Coverage is small and
  supply-constrained: 3 352 people vaccinated in five North Kivu health zones by 14 November
  against a provincial target of 36 070, with **247 of 3 600 doses left and an urgent request
  for 10 000 more**; 8 497 vaccinated nationally across 15 health zones as of 19 October
  (WHO, 1 Nov), with coverage of 14.9% in Bas-Uélé and 16.8% of Beni's frontline target.
  The TUMAINI trial of Bundibugyo-specific candidates plus Ervebo launched at Bunia on
  23 October and can produce no efficacy signal inside a four-week window; two further
  Bundibugyo-specific candidates were only recommended for addition on 4 November. Against
  any benefit, vaccine rumours were reported on 4 November to have brought *routine*
  immunisation almost to a halt in one Haut-Uélé health area. A zero mean is the honest call;
  the sensitivity table prices a −2 %/wk pharmaceutical effect at −7.2% on the +4 median, so
  the bands comfortably span it.

### 4.7 Ascertainment inside the window

The Numbers forecast **reported** counts, so ascertainment enters only as drift:
`ASCERT_DRIFT_MEAN_DAY = 0.0` — **stable ascertainment assumed** — with sd 0.0020/day, a
symmetric ±1.4 %/wk band at 1 sd. Up: testing throughput +25% at falling positivity,
Ituri's 15 laboratories all functioning with three more proximity laboratories planned,
contact follow-up recovering to the low 80s. Down: the Ituri contact denominator losing 54%
in a day, Tshopo's burials failing outright, Bas-Uélé with no burial team, 80% of cases found
outside surveillance, the Cantine-Aloya contact loss.

### 4.8 Result (medians; all nineteen quantiles are in the CSV)

| metric | type | +1 (8 d, 11-22) | +2 (11-29) | +3 (12-06) | +4 (12-13) |
|---|---|---|---|---|---|
| cases | new | **502** [90%: 419–600] | **439** [347–555] | **439** [325–600] | **433** [294–647] |
| cases | cumulative | **11 878** [11 795–11 976] | **12 318** [12 168–12 498] | **12 759** [12 519–13 067] | **13 193** [12 834–13 689] |
| deaths | new | **264** [217–335] | **226** [175–309] | **225** [163–335] | **222** [147–364] |
| deaths | cumulative | **5 832** [5 785–5 903] | **6 061** [5 976–6 312] | **6 292** [6 155–6 608] | **6 523** [6 316–6 909] |

As weekly-equivalent rates (dividing the 8-day +1 window by its exposure of 7.999 for cases
and 8.016 for deaths): cases **439, 439, 439, 433** per week against `W_now` = 456; deaths
**231, 226, 225, 222** against 245. The decline is far gentler than the 3-week slope
(−4.8 %/wk) because the BMA pools seven windows and shrinks each toward flat, because the
epiforecasts anchor pulls up, and because the two most recent weeks were flat. The small
non-monotonicity at +3 (439 vs 439 at +2, and 1 case higher before rounding) is the strike
catch-up arriving: the mean reporting multiplier peaks at 1.011 in that week.

**Interval width.** The 90% width of `new` cases, as a share of the median, goes
**0.36 → 0.47 → 0.63 → 0.82**; for deaths **0.45 → 0.59 → 0.76 → 0.98**. Three things widen
it with horizon: trend uncertainty compounds linearly in log space; the growth random walk
accumulates as √days; the one-off regime step has more room to act. The negative-binomial
observation noise is the only component that does *not* grow, and the `+1` window is
additionally narrowest in relative terms because it is 8 days rather than 7, so observation
noise averages over more days. Deaths are wider than cases at every horizon by the
death:case ratio's own drift (sd 1.5 %/wk) plus the harmonisation tail — the latter is
visible as the 2026-11-29 cumulative hi90 of 6 312 against hi80 6 165, a 147-death step that
is the 6.8% branch in which the +314 lands by +2.

**Joint distribution, not added quantiles.** `new` and `cumulative` come from the same
paths: on every path cumulative = anchor + Σ new. At `+1` that makes each cumulative
quantile exactly anchor + the `new` quantile (verified at all 19 levels for both metrics in
`_validate.py`: e.g. cases lo90 11 795 = 11 376 + 419 and hi90 11 976 = 11 376 + 600). At
`+2…+4` it does not, and the CSV's cases cumulative `+2` hi90 of 12 498 is correctly *less*
than 11 976 + 555 = 12 531, because the paths that deliver a high `+1` are not the paths that
deliver a high `+2`. Cumulative quantiles are ≥ the anchor and non-decreasing across
horizons at every level.

### 4.9 Independent benchmarks (`_sensitivity.py` → `_sensitivity.json`)

For the week ending **2026-12-13** (+4):

| benchmark | cases | deaths |
|---|---|---|
| last week persists | 456 | 245 |
| mean of the last three weeks | 470.7 | 242.3 |
| 3-week trend extrapolated | 372.1 | 213.2 |
| 4-week trend extrapolated | 380.9 | 193.0 |
| 5-week trend extrapolated | 418.6 | 237.9 |
| 8-week trend extrapolated | 485.1 | 273.5 |
| 13-week trend extrapolated | 426.9 | 230.5 |
| phylodynamic R = 0.86 (15 Jun – 27 Sep window) | 342.6 | 184.1 |
| epiforecasts R = 1.03 (30% CrI centre) | 482.3 | 259.1 |
| epiforecasts R low 0.76 / high 1.40 | 271.0 / 862.9 | 145.6 / 463.6 |
| **this forecast (median)** | **433.0** | **222.0** |
| **this forecast (90% band)** | **294–647** | **147–364** |

The median is bracketed from both sides: above the 3-, 4- and 13-week trend extrapolations
and the genome-based benchmark, below persistence, the three-week mean, the 8-week trend and
the epiforecasts-R benchmark. The two independent model reads of "where is R now" disagree
by a lot — the genome-based P3 estimate of 0.86 (and 0.70 for the post-1-August split) against
the epiforecasts case-based 0.97–1.09 — and the forecast sits between them, nearer the middle.
Both ends are inside the 90% band (271 and 482 against 294–647 — the R = 0.76 end at 271
falls just below lo90, a 8% gap that is the one tension left and is stated rather than hidden).

### 4.10 Sensitivity (one judgment call at a time, 120 000 paths each)

Deviation of the **+4 new** median; a BASE re-run at the end reproduces BASE exactly.

| variant | cases | deaths |
|---|---|---|
| BMA only (no external anchors) | −2.8% | −3.2% |
| no epiforecasts anchor | −1.6% | −1.8% |
| epiforecasts weight doubled (0.40) | +1.9% | +1.8% |
| previous round's calibration (−0.66 %/wk) | −2.3% | −2.7% |
| growth se inflate 1.0 / 1.6 | −0.2% / +0.2% | −0.5% / +0.5% |
| level all on the 7-day rate / all on the BMA intercept | +1.4% / −1.9% | +1.4% / −1.8% |
| **no control effect / control certain at 3 %/wk** | **+2.1% / −8.8%** | **+1.8% / −9.0%** |
| **no resurgence / resurgence certain at 3 %/wk** | **−1.6% / +9.7%** | **−1.8% / +9.5%** |
| no strike / strike certain and twice as deep | −0.5% / +1.2% | −0.5% / +0.9% |
| no backlog / backlog twice as likely | −0.5% / +0.2% | −0.5% / 0.0% |
| **no harmonisation step / at 0.18 / certain** | 0.0% | **−0.9% / +0.5% / +6.8%** |
| death:case drift ±2 %/wk | 0.0% | **+7.7% / −7.2%** |
| no regime step | 0.0% | 0.0% |
| ascertainment drift sd doubled | 0.0% | 0.0% |
| pharmaceutical effect −2 %/wk | −7.2% | −7.2% |

The two largest levers on the centre are the symmetric pair `CONTROL_EFFECT` /
`RESURGENCE_EFFECT`, which is the right place for the uncertainty to sit this round: the
evidence for each is named, dated and roughly balanced. The harmonisation step and the
death:case drift are deaths-only and act mainly on the tail.

---

## 5. Deliverable 3.2 — Turning points

`forecasts/all/turning_points/2026-11-17_full.csv` — 40 rows. **The probabilities come from
the same 400 000 paths as §4.8, classified individually; the median is never classified on
its own.**

### 5.1 Current dynamics, on **new** counts only (never cumulative)

* **New confirmed cases.** Weekly: 477 → 509 → 503 → 453 → **456**. Three-week log slope
  **−4.79 %/wk**, four-week −4.25, five-week −2.04, eight-week **+1.51**. The 7-day and
  14-day day-of-week-neutral rates are now equal (65.14 and 64.93/day) against 68.61 over
  28 days: the short rate has stopped falling, which is exactly what two flat weeks look
  like. Rt proxy at Tg = 15.3 d: **0.976** at the model's central −1.10 %/wk, 0.898 at the
  three-week slope, 1.033 at the eight-week slope. Realised five-week log sd
  **U_cases = 0.0539** — the lowest of the recent rounds, i.e. the curve is quiet.
* **New confirmed deaths.** Weekly: 225 → 280 → 262 → 220 → **245**. Three-week slope
  **−3.30 %/wk**, four-week −5.59, eight-week +2.69. The last week is **up 11.4%** on the
  one before. The 245 is 6.0% *above* the ratio expectation (456 × 0.5067 = 231.1) against a
  Poisson sd of 15.2, i.e. 0.92 sd — so the rebound is the ratio's own noise, not a severity
  change. The week's ratio, 0.537, is the highest since 24 October. Realised five-week log
  sd **U_deaths = 0.1014**: deaths remain roughly twice as noisy as cases.

The honest one-line read: **cases are on a plateau with a slight downward tilt; deaths are
the same signal carried through a noisier ratio.**

### 5.2 How the probabilities come out of the Numbers distribution

For each path and horizon k the window count is converted to a day-of-week-neutral weekly
rate (so the 8-day `+1` window is comparable with a 7-day week) and the **net** log change at
the endpoint is `r = log(rate_k / W_now)`, with `W_now` = L0 × 7 = **449.7/wk** for cases and
`W_now` × ρ₀ = **239.4/wk** for deaths. The current regime extrapolates as

```
cases   μ_k = m_c × centre_k ,                       m_c = log(1 − 0.0110) = −0.01108 /wk
deaths  μ_k = m_c × centre_k + [log ρ(centre_k) − log ρ₀]
centre_k = weeks from the centre of the anchor week to the centre of window k
         = 1.071, 2.143, 3.143, 4.143
```

The deaths term is the change this round. The death:case ratio's reversion from ρ₀ = 0.5323
to ρ̄ = 0.5067 at the mean OU rate φ̄ = 0.975/wk is **a property of the deaths series itself**
(ρ̄ is estimated from 13 weeks of it), so a deaths curve that falls by that much relative to
cases is the current regime *continuing*, not a turning point. The resulting offsets are
−0.032, −0.043, −0.047, −0.048, giving μ_d = **−0.044, −0.067, −0.082, −0.094**. Last round
omitted this and charged the reversion to `peak_decline`.

Classification, mutually exclusive and exhaustive by construction:

```
continued_trend : |r − μ_k| ≤ b_k
reacceleration  : not continued AND r > μ_k + b_k AND r > +θ_k
peak_decline    : not continued AND r < μ_k − b_k AND r < −θ_k
plateau         : everything else (including up-then-down paths, since r is the endpoint)
b_k = max(0.105 + 0.022k, 0.90·U)     θ_k = max(0.115 + 0.027k, 0.90·U)
```

The U floor binds for neither metric (0.90 × 0.0539 = 0.049 and 0.90 × 0.1014 = 0.091, both
below b₁ = 0.127). Rounding to 2 dp is repaired on the largest of the three change bins so
that `plateau + peak_decline + reacceleration = any_substantial_change` and
`continued_trend = 1 − any_substantial_change` hold **exactly** in the CSV.

**What the bands mean when the regime is near-flat.** Converting the log bands to net level
changes of the weekly rate against the anchor-week rate (computed in `_sensitivity.py`'s
companion print; exact values from `_sim.json`):

**cases**

| horizon | `peak_decline` | `continued_trend` | `plateau` | `reacceleration` |
|---|---|---|---|---|
| +1 | below −13.2% | −13.0% … +12.2% | +12.2% … +15.3%, and the sliver −13.2% … −13.0% | above +15.3% |
| +2 | below −15.9% | −15.9% … +13.3% | +13.3% … +18.4% (lower side empty) | above +18.4% |
| +3 | below −18.6% | −18.6% … +14.6% | +14.6% … +21.7% (lower side empty) | above +21.7% |
| +4 | below −21.3% | −21.3% … +15.8% | +15.8% … +25.0% (lower side empty) | above +25.0% |

**deaths**

| horizon | `peak_decline` | `continued_trend` | `plateau` | `reacceleration` |
|---|---|---|---|---|
| +1 | below −15.7% | −15.7% … +8.7% | +8.7% … +15.3% | above +15.3% |
| +2 | below −19.4% | −19.4% … +8.5% | +8.5% … +18.4% | above +18.4% |
| +3 | below −22.3% | −22.3% … +9.3% | +9.3% … +21.7% | above +21.7% |
| +4 | below −25.0% | −25.0% … +10.4% | +10.4% … +25.0% | above +25.0% |

This is why **`plateau` is small (0.05–0.08) for cases**: when the current regime is itself
nearly flat, "net near-zero change" *is* the continuing regime and is absorbed by
`continued_trend`; from +2 onward the lower plateau side is empty altogether (μ_k − b_k
falls below −θ_k), so all that is left is the shell between +13% and +18…+25%. That is the
correct behaviour of the four-regime scheme under a plateau, not a defect — and it is the
structural difference from the previous round, whose central regime was a −3.4 %/wk decline
and whose `plateau` bin therefore meant "the decline stalls". For **deaths** the whole band
sits lower (μ_d is more negative because the death:case ratio is reverting down), so the
`plateau` shell starts at only +8.5…+10.4% and is correspondingly wider in probability
(0.08–0.12): on the deaths curve, "the fall stalls" remains a real and distinguishable
outcome.

### 5.3 Result

**Cases**

| horizon | μ_k | b_k | median rate ÷ W_now | P(rate > W_now) | continued | any | plateau | peak_decline | reacceleration |
|---|---|---|---|---|---|---|---|---|---|
| +1 | −0.012 | 0.127 | 0.977 | 0.42 | **0.75** | 0.25 | 0.05 | 0.14 | 0.06 |
| +2 | −0.024 | 0.149 | 0.976 | 0.43 | **0.71** | 0.29 | 0.06 | 0.14 | 0.09 |
| +3 | −0.035 | 0.171 | 0.976 | 0.45 | **0.66** | 0.34 | 0.07 | 0.16 | 0.11 |
| +4 | −0.046 | 0.193 | 0.963 | 0.43 | **0.61** | 0.39 | 0.08 | 0.18 | 0.13 |

**Deaths**

| horizon | μ_k | b_k | median rate ÷ W_now | P(rate > W_now) | continued | any | plateau | peak_decline | reacceleration |
|---|---|---|---|---|---|---|---|---|---|
| +1 | −0.044 | 0.127 | 0.963 | 0.37 | **0.70** | 0.30 | 0.08 | 0.14 | 0.08 |
| +2 | −0.067 | 0.149 | 0.944 | 0.36 | **0.66** | 0.34 | 0.10 | 0.15 | 0.09 |
| +3 | −0.082 | 0.171 | 0.940 | 0.38 | **0.61** | 0.39 | 0.12 | 0.16 | 0.11 |
| +4 | −0.094 | 0.193 | 0.927 | 0.37 | **0.57** | 0.43 | 0.11 | 0.20 | 0.12 |

**Reading it.** `continued_trend` — now meaning "the plateau with a slight downward tilt
persists" — erodes from 0.75 to 0.61 (cases) and 0.70 to 0.57 (deaths) as the horizon
lengthens, the ordinary decay of a point-in-time regime call. `reacceleration` **rises**
across horizons (0.06 → 0.13 for cases), the mirror image of the previous round: when the
central regime is flat rather than declining, a rebound no longer has to overcome an
established downward trend, and the longer the horizon the more room a new focus has to
show up in the reported curve. That is the probabilistic expression of Mandima, Mambasa,
Watsa and the 1 000 lost contacts. `peak_decline` also rises (0.14 → 0.18, 0.14 → 0.20):
there is roughly a one-in-five chance by +4 that the curve breaks decisively below the
plateau, which is what WHO's zone-closure picture would deliver if the Ituri axis follows
Butembo and Katwa.

The probabilities are **not** required to be monotone across horizons and here the small
non-monotonicity is only in `peak_decline` for deaths (0.14, 0.15, 0.16, 0.20) and
`plateau` (0.08, 0.10, 0.12, 0.11), which is Monte-Carlo noise at the 2-dp rounding level.

**The harmonisation counterfactual.** `_sim.json` records the regimes on the 88% of paths
with no +314 step: deaths `continued_trend` 0.73 / 0.68 / 0.63 / 0.59 and `reacceleration`
0.05 / 0.06 / 0.09 / 0.10, against the published 0.70 / 0.66 / 0.61 / 0.57 and
0.08 / 0.09 / 0.11 / 0.12. So about **0.02–0.03 of the published deaths `reacceleration`
is the reporting artefact** and the rest is epidemiological — a smaller artefact share than
last round's 0.05, because P fell 0.18 → 0.12. The spec defines the regimes on the reported
series and states that reporting artefacts can legitimately change them; the
transmission-only read is published alongside for a reader who wants it.

---

## 6. Deliverable 3.3 — Spillover

`forecasts/all/spread/2026-11-17_full.csv` — 80 rows (9 neighbours + `ANY_NEIGHBOUR`,
each × 2 events × 4 horizons). Produced by `_spread.py`.

### 6.1 The base rate

Uganda's last confirmed case in this outbreak was **2026-06-21**
(`data/processed/uganda/numerical_data_uganda_cases.csv`, cumulative stuck at 20; its
outbreak was declared over on 2026-07-28). **No land-border neighbour has reported a
confirmed BDBV case between then and the anchor — 146 days, 20.857 weeks — while DRC ran a
mean 495.2 confirmed cases a week over that stretch.**

Two "half events" remain in the window, both importations that crossed or originated in
Uganda and that Uganda did not confirm: the Kenya index case, who transited Kampala by road
on 2 October and flew out of Entebbe on 3 October; and Nigeria's index case, who travelled
from Uganda on 3 October and was confirmed in Abuja on 20 October, her source of infection
still unresolved. Nothing inside this cutoff changes the count (WHO external situation
report 25, data to 7 November: Kenya nine cases with the last on 19 October and all eight
secondary cases already in quarantine when they developed symptoms; Nigeria one case, 62
contacts, none symptomatic). **`OBS_EVENTS = 0.60`.**

```
Gamma(1.2, 9.0) prior on the weekly ANY hazard, updated with 0.60 events in 20.857 weeks
κ_raw = (1.2 + 0.60) / (9.0 + 20.857)                        = 0.06029 /week
incidence scaling = (456 / 495.2)^0.65                       = 0.9478
κ     = 1.10 × 0.06029 × 0.9478                              = 0.06286 /week
```

`KAPPA_UPLIFT` is **kept at 1.10**. Up: **Mutwanga notified 18 confirmed cases in the anchor
week** — it is the DRC health zone of the Mpondwe crossing, the busiest measured corridor in
the mirror at 7 326 passengers a week — and Beni (65) and Oicha (21) feed the same axis;
Yakoma (Nord-Ubangi), on the Ubangi facing CAR, stays active with its laboratory
non-operational; Watsa (Haut-Uélé) is a new focus; point-of-entry detection keeps failing
(none of the four lifeless bodies intercepted at Ituri's crossings on 12 November was
swabbed or secured, only two of five validated living alerts were transferred, South Kivu's
completeness is 56% with no isolation arrangement at Kavimvira, Kalundu Port or Baraka, and
UNHCR notified the voluntary repatriation of **1 003 Congolese refugees from Burundi**
through that province on 12 November). Down: Uganda's 1 November border package remains in
force; Kenya's chain is closed out and Nigeria's contacts cleared; several Ituri and North
Kivu foci are controlled; the DRC incidence fall is carried explicitly by the κ scaling.

### 6.2 Allocation across the nine neighbours

```
λ_i ∝ pressure_i^0.65 × (movement_i × entry_restriction_i)^0.75 × detection_i × exit_leak_i ,
      normalised to κ
```

* **pressure_i** = 456 (the anchor week's national count) × a Dirichlet province share
  (concentration 120) × the share of that province's cases arising in zones adjoining
  neighbour i × a province under-ascertainment multiplier. Province centres:
  **Ituri 0.520, North Kivu 0.348, Haut-Uélé 0.079, Tshopo 0.030, Nord-Ubangi 0.012,
  Bas-Uélé 0.007, Sud-Ubangi 0.004** — the §3.3 split, with the last four lifted above their
  reported shares because their ascertainment failed outright on days of the week (Tshopo's
  burials 0 of 7, 0 of 1 and 0 of 5 with no body swabbed; Nord-Ubangi's laboratory blocked
  with 51 samples pending and no sample taken on 14 November; Bas-Uélé swabbing 22 bodies a
  day with no burial team at all; Sud-Ubangi's single death alert ending in a failed burial
  with no swab). Under-ascertainment multipliers: Ituri 1.00, North Kivu 1.15,
  Haut-Uélé 1.40, Tshopo 1.80, Bas-Uélé 2.20, Nord-Ubangi 2.80, Sud-Ubangi 2.30. A floor of
  0.8% of the national weekly count keeps every neighbour non-zero.
* **border shares**, from the active/silent zone register and the §3.3 zone counts:
  Uganda {**Ituri 0.22**, **North Kivu 0.62**} — raised for North Kivu because
  Mutwanga + Beni + Oicha carried 104 of the 139 zone-attributed North Kivu cases, and cut
  for Ituri because **Mahagi and Aru reported none in the week** (their last cases are
  2026-11-04 and 2026-10-25), leaving Bunia's hub role as the main Ituri→Uganda channel;
  South Sudan {Ituri 0.09, **Haut-Uélé 0.30**, raised because Watsa is now active};
  Rwanda {North Kivu 0.06}; CAR {Bas-Uélé 0.60, Nord-Ubangi 0.85, Sud-Ubangi 0.40,
  Haut-Uélé 0.08, Tshopo 0.05}; Republic of the Congo {Nord-Ubangi 0.15, Sud-Ubangi 0.40,
  Tshopo 0.15}; Burundi, Tanzania, Zambia, Angola: floor only.
* **movement_i** is measured only for Uganda (§1.1, ≈ 30 500 passengers/week, normalised to
  1.00); the other eight are corridor judgments (Rwanda 0.45, Burundi 0.25, South Sudan 0.22,
  Republic of the Congo 0.16, CAR 0.14, Tanzania 0.10, Zambia 0.08, Angola 0.08) and are
  flagged as unmeasured in §6.5.
* **entry_restriction_i** = **Uganda 0.70**, all others 1.00. It stays at 0.70 rather than
  lower because the measures apply at *formal* crossings while the documented failure mode of
  this outbreak is informal movement — the Kenya index case crossed Uganda by road undetected
  under screening already in place.
* **detection_i** = P(an importation becomes an officially confirmed, reported case):
  Uganda 0.86, Rwanda 0.80, Burundi/Tanzania/Zambia 0.55, Republic of the Congo and CAR 0.50,
  Angola 0.45, South Sudan 0.35.
* **exit_leak_i** = P(an infected traveller leaves DRC undetected): CAR 0.95, Republic of the
  Congo 0.85, South Sudan 0.75, Burundi/Tanzania/Zambia/Angola 0.70, Uganda/Rwanda 0.55.
* The **sub-linear exponents** (0.65 on pressure, 0.75 on movement) stop four factors that
  all favour Uganda from putting ~93% of the hazard on one neighbour, which would contradict
  WHO's standing assessment that the risk to all land-border neighbours is high.

Resulting shares of κ: **Uganda 71.6%**, Rwanda 8.2%, South Sudan 6.3%, CAR 6.0%,
Republic of the Congo 2.8%, Burundi 2.3%, Tanzania 1.1%, Zambia 1.0%, Angola 0.8%.

The exposure window opens at the **information cutoff**, not the anchor, so `+1` carries
8/7 − 3/7 = **0.714 weeks** of hazard and `+4` carries 3.714.

### 6.3 Local transmission

```
P_local(k) = Σ_{j≤k} P(first import in week j) × P_onward,i × P(onward case confirmed within k−j weeks)
P_onward : South Sudan 0.40, CAR 0.38, Rep. Congo 0.32, Uganda 0.30, Burundi 0.27,
           Rwanda 0.26, Tanzania 0.22, Zambia 0.20, Angola 0.20
confirm-by-lag : [0.03, 0.20, 0.50, 0.72]
```

Uganda's own experience calibrates `P_onward` (5 of its 20 cases were locally acquired); it
is held at 0.30 because the 21-day quarantine of returnees with a DRC travel history catches
part of an importation before it seeds onward cases. Kenya calibrates in both directions:
eight secondary cases from one importation, four of nine cases health workers — but all eight
tested positive while already in quarantine, so the chain stayed traceable.
`P_local ≤ P_imported` is enforced path-wise and again on the rounded CSV values.

### 6.4 ANY_NEIGHBOUR and the dependence assumption

The nine hazards share **one common lognormal factor** ζ ~ LN(−σ²/2, σ²) with
`SHARED_FACTOR_LOG_SD = 0.45`, applied to every neighbour's λ before the exponential. The
justification is that the nine are driven by the same unobserved things — DRC incidence and
its true-vs-reported gap, regional mobility, the regional screening posture — so they are
positively dependent, and a product of independent survivals would overstate the probability
that *at least one* neighbour sees a case. The factor is lognormal rather than a common
Poisson shock because the uncertainty it represents is multiplicative on the hazard. The
result sits strictly inside `max_i p_i ≤ ANY ≤ min(1, Σ_i p_i)`, checked on the **rounded**
CSV values in `_validate.py`:

```
imported_case      max 0.032 / 0.074 / 0.113 / 0.151
                   ANY 0.044 / 0.101 / 0.154 / 0.204
                   Σ   0.047 / 0.104 / 0.162 / 0.217
local_transmission max 0.001 / 0.002 / 0.008 / 0.016
                   ANY 0.001 / 0.003 / 0.011 / 0.023
                   Σ   0.009 / 0.010 / 0.016 / 0.027
```

### 6.5 Result and the drivers I could not assess

| neighbour | imported_case +1 · +2 · +3 · +4 | local_transmission +1 · +2 · +3 · +4 |
|---|---|---|
| **Uganda** | **0.032 · 0.074 · 0.113 · 0.151** | 0.001 · 0.002 · 0.008 · 0.016 |
| Rwanda | 0.004 · 0.009 · 0.014 · 0.019 | 0.001 · 0.001 · 0.001 · 0.002 |
| South Sudan | 0.003 · 0.007 · 0.011 · 0.014 | 0.001 · 0.001 · 0.001 · 0.002 |
| Central African Republic | 0.003 · 0.006 · 0.010 · 0.014 | 0.001 · 0.001 · 0.001 · 0.002 |
| Republic of the Congo | 0.001 · 0.003 · 0.005 · 0.007 | 0.001 · 0.001 · 0.001 · 0.001 |
| Burundi | 0.001 · 0.002 · 0.004 · 0.005 | 0.001 · 0.001 · 0.001 · 0.001 |
| Tanzania | 0.001 · 0.001 · 0.002 · 0.003 | 0.001 · 0.001 · 0.001 · 0.001 |
| Zambia | 0.001 · 0.001 · 0.002 · 0.002 | 0.001 · 0.001 · 0.001 · 0.001 |
| Angola | 0.001 · 0.001 · 0.001 · 0.002 | 0.001 · 0.001 · 0.001 · 0.001 |
| **ANY_NEIGHBOUR** | **0.044 · 0.101 · 0.154 · 0.204** | **0.001 · 0.003 · 0.011 · 0.023** |

No probability is written below 0.001: impossibility is never asserted. Every figure except
CAR's is below the previous round's — ANY_NEIGHBOUR imported goes 0.062 → **0.044** at +1 and
0.222 → **0.204** at +4, Uganda 0.047 → **0.032** and 0.173 → **0.151** — driven by the extra
event-free week (κ_raw 0.0624 → 0.0603), the incidence scaling (×0.948) and Uganda's share of
κ easing from 75.4% to 71.6% as North Kivu's share of national cases fell. **CAR rises**
(0.009 → 0.014 at +4), the one neighbour that does, because Nord-Ubangi stayed active with a
blocked laboratory and its pressure multiplier was lifted.

**Drivers I could not assess.** (i) Cross-border passenger volumes for the eight neighbours
other than Uganda — the repository's only measured table is DRC→Uganda, so those eight
movement weights are judgments; (ii) informal and river crossings generally, and the Ubangi
crossings facing CAR and Republic of the Congo in particular, where Nord-Ubangi's and
Sud-Ubangi's traffic is unquantified; (iii) each neighbour's *current* screening and
laboratory readiness as a coverage rate — ECDC describes South Sudan's and Rwanda's measures
qualitatively but gives no denominator, and Kenya (not a neighbour) is the only quantified
non-DRC performance series in the repository; (iv) how much of Uganda's formal-crossing
restriction is displaced into informal crossings rather than suppressed — the single biggest
uncertainty in the 0.70 entry factor; (v) the incubation state of any traveller already
across a border at the cutoff; (vi) whether Nigeria's index case was infected in Uganda or in
DRC, which is why that event counts as a fraction; (vii) the epidemiological consequence of
the 1 003-person repatriation from Burundi into South Kivu on 12 November, which is an
*inbound* movement through a province with no isolation capacity at its crossings and whose
reverse-direction implication for Burundi is unquantified.

---

## 7. Deliverable 3.4 — Underreporting (present-state nowcast at the anchor 2026-11-14)

`forecasts/all/underreporting/2026-11-17_full.csv` — 6 rows. The quantity is the share of
true cases (by symptom onset) and true deaths (by date of death) **up to 2026-11-14** that is
**never** reported as confirmed. Reports still pending are not underreporting; they are §8.

### 7.1 Deaths: community-death arithmetic

```
r_D = f_f · q_f + (1 − f_f) · q_c
```

* `f_f` = share of **true** deaths occurring in care, **N(0.185, 0.045)** truncated
  [0.08, 0.34], raised from last round's 0.175. The *reported* facility share rose this
  week: INSP's daily split for 8–14 November gives **99 of 245 (40.4%)** deaths of confirmed
  cases inside treatment centres, against 35.7% the week before. The *true* facility share
  must still sit well below the reported one, because facility deaths are nearly all
  confirmed and community deaths are not.
* `q_f` = P(a death in care is reported as a confirmed death), N(0.930, 0.040).
* `q_c` = P(a community death becomes a confirmed death — alert raised **and** body swabbed
  **and** result returned), **N(0.390, 0.150)** truncated [0.10, 0.90], cut from 0.405. The
  week's record: Ituri carried out 41 of 65 burial alerts (63%) on 12 November with 38 swabs
  and 8 failures, 67 of 13+16 alerts (59%) on 13 November with 23 swabs and **23 failures
  (20%)**, and 55 of 73 (59%) on 14 November with 44 swabs and 23 failures; **Tshopo carried
  out no burial at all and swabbed no body on 11, 12 or 13 November** (7, 1 and 5 alerts);
  **Bas-Uélé has no burial team**, swabbing 22 bodies at Buta on 13 November and 22 at Dakwa
  and Buta on 14 November with none handled by a dedicated team; Haut-Uélé lost two of seven
  death alerts to community resistance on both 12 and 13 November, including a body left
  unswabbed at Bolebole; Sud-Ubangi's single alert of 14 November ended in a failed burial
  with no swab.
* The draws are re-weighted by a Gaussian likelihood on the **observed community share of
  reported deaths**, centred **0.596** with sd **0.060**. The datum is INSP's own daily split
  over the full anchor week: community 22 + 19 + 30 + 28 + 19 + 14 + 14 = **146 of 245**
  (it was 0.643 at the previous anchor). The sd is held at 0.060 because the public
  statements still diverge three ways — Africa CDC "over 65 percent", MSF "nearly two-thirds
  in the past month", AP "about one-third" — and because the daily split itself swings
  0.39–0.74 across the week (22/31, 19/33, 30/46, 28/38, 19/34, 14/27, 14/36).

Weighted posterior medians: f_f **0.195**, q_c **0.3525**, modelled community share of
reported deaths **0.609** (against the 0.596 datum). **`reporting_rate` for deaths lands at
0.466**, against 0.478 last round. The move is entirely the community-share datum: within
this identification a *lower* community share of reported deaths is evidence that community
deaths are *harder* to confirm, so q_c falls (0.378 → 0.353) and r_D with it.

### 7.2 Cases: CFR triangulation, then the direct statements

```
r_C = r_D × CFR_true / CFR_reported
```

* `CFR_reported` is the **eventual** reported CFR among reported cases, approximated as
  deaths(anchor) ÷ cases(anchor − L) with L ~ U{8,…,16} days. The crude same-day ratio
  5 568 ÷ 11 376 = **0.4895** understates it (deaths are still pending among recent cases);
  the resolved-case ratio 5 568 ÷ (5 568 + 3 083) = 0.644 overstates it (recoveries are
  reported late). The lag grid runs **0.5119 (L = 8) to 0.5379 (L = 16)**, median **0.5287**.
* `CFR_true` is the true **population** case fatality, N(0.395, 0.072) truncated [0.25, 0.58],
  spanning the two literature anchors that disagree by 13 points: EClinicalMedicine's pooled
  historical BDBV CFR of **32.8% (95% CI 25.8–40.2)** — an *ascertained* CFR, therefore an
  upper bound on a true population CFR whose denominator also holds milder infections —
  against the modelled **infection fatality ratio 0.46**. Weighted posterior median **0.387**.
* Three likelihoods are then applied to `r_C` directly:
  (a) Gaussian centred **0.333**, sd 0.075 — Africa CDC's "30 to 40 percent detected" and
  AP's "only about a third";
  (b) a soft box on **[0.25, 0.50]**, softness 0.055, weight 0.60 — WHO's "two to four times"
  and the Secretariat triangulation's "three to four times";
  (c) **new this round**, a soft box on **[0.325, 0.677]**, softness 0.070, weight **0.45** —
  the epiforecasts BVDOutbreakSize 90% credible interval of 1.478–3.074× laboratory-confirmed
  cases (15 569–32 374 cumulative infections against 10 532 confirmed, data to 2026-11-01).
  It is weighted *down* for two stated reasons: the dashboard reports that the data moved the
  cumulative-infection estimate by only **−0.07 prior interquartile ranges**, i.e. it is
  prior-dominated; and its quantity is *infections*, which are ≥ symptomatic cases, so it is
  an upper bound on the underreporting factor rather than an estimate of it.
* The community-death datum and the direct statements are evidence about the **same draw**, so
  a single joint weight is applied and **both metrics are read off the same weighted
  posterior**. That keeps the two rows mutually consistent and makes
  r_D ÷ r_C = CFR_reported ÷ CFR_true hold by construction
  (0.4663 ÷ 0.3412 = **1.3666** against 0.5287 ÷ 0.3874 = **1.3647**, the 0.1% gap being
  3-dp rounding of separately-taken weighted quantiles).

### 7.3 Result

| metric | quantity | lo90 | lo50 | **median** | hi50 | hi90 |
|---|---|---|---|---|---|---|
| cases | reporting_rate | 0.256 | 0.305 | **0.341** | 0.380 | 0.439 |
| cases | underreporting_rate | 0.561 | 0.620 | **0.659** | 0.695 | 0.744 |
| cases | underreporting_factor | 2.28 | 2.63 | **2.93** | 3.28 | 3.90 |
| deaths | reporting_rate | 0.348 | 0.416 | **0.466** | 0.520 | 0.600 |
| deaths | underreporting_rate | 0.400 | 0.480 | **0.534** | 0.584 | 0.652 |
| deaths | underreporting_factor | 1.67 | 1.92 | **2.14** | 2.41 | 2.87 |

The three quantities are monotone transforms of **one** distribution:
`underreporting_rate = 1 − reporting_rate` and `underreporting_factor = 1 / reporting_rate`,
with the bounds swapped (the lo90 of the rate maps from the hi90 of the reporting rate).
Checked at all 19 levels in `_validate.py`.

Implied at the anchor: **~33 300 true cases** against 11 376 reported, **~11 940 true deaths**
against 5 568 reported, an implied true cumulative CFR of **0.358** — inside the
EClinicalMedicine 95% CI (0.258–0.402) and well below the ascertained 0.4895.

**The tension with epiforecasts, stated rather than smoothed away.** Its 30% credible
interval for cumulative infections, 20 118–24 013 against 10 532 confirmed, implies a
reporting rate of **0.439–0.524**; my hi90 for cases is **0.439**, i.e. the two distributions
touch at exactly one point and barely overlap. I keep the lower centre because (i) its
cumulative-infection posterior is prior-dominated by its own diagnostic, (ii) the direct
agency statements (Africa CDC, WHO, the Secretariat triangulation) all sit at 2.5–4×, and
(iii) the in-repo evidence points the same way: on 11, 12 and 13 November INSP records
post-mortem sample positivity far above living-suspect positivity (North Kivu 15%, 21% and
16% for samples from deaths against 10%, 6% and 4% for new samples; Ituri 19.2% against 12.0%
on 12 November), which INSP itself reads as showing "that a large share of infections is
ascertained only after death" — the signature of survivors going unascertained, which is
exactly what makes r_C < r_D.

### 7.4 Signals I could not assess

(i) No serological or capture–recapture study of this outbreak exists in the repository, so
there is no direct estimate of unascertained infections — the one seroprevalence item is
pre-outbreak, from different provinces, and its authors state seroreactivity on that assay is
not confirmed infection; (ii) `national_cumulative_suspected_cases` has been blank since
early August, so "suspected cases never tested" cannot be quantified nationally; only the
daily alert-investigation lines exist, and they are themselves incomplete — the alert table
covered seven of eight provinces on 13 November and six on 14 November, Sud-Ubangi's
point-of-entry indicators were "not determined" and Nord-Ubangi's "not applicable";
(iii) no age/sex breakdown of deaths is published, so differential ascertainment by group is
unassessable (children are reported to be a third of deaths, but with no denominator);
(iv) `national_suspected_cases_under_investigation` is empty for the whole post-August
series; (v) care-seeking avoidance is documented qualitatively — Butembo's hospital beds at
~20% occupancy while its morgue exceeds 100%, the Bachenze health centre's "marked decline in
attendance due to fear", the Mataba residents staying away — but never with a denominator;
(vi) the Africa CDC statement that 80% of new cases are detected outside health surveillance
measures *detection route*, not ascertainment, and is therefore used in §8, not here.

---

## 8. Deliverable 3.5 — Late reporting (cohort week 2026-11-09 → 2026-11-15)

`forecasts/all/future_underreporting/2026-11-17_full.csv` — 18 rows.
`current_week_ending = 2026-11-15`, the latest Sunday on or before the forecast date. The
cohort is the cases (by symptom onset) and deaths (by date of death) of those seven days
**that will eventually be reported as confirmed** — the recoverable delay only. What never
arrives is §7; the two partition the missing reports with no overlap. The cohort window
extends one day past the last observed date in the series, by design: the cohort is defined
by onset/death date, not by report date.

### 8.1 Delay model

**Cases** — a four-component gamma mixture of onset → appearance as a confirmed case:

| component | share | mean (d) | sd (d) | what it is |
|---|---|---|---|---|
| fast | **0.22 ± 0.06** | 4.5 | 2.5 | already a listed contact under follow-up |
| mid | remainder | **8.2** | 4.0 | community alert → investigation → sampling → laboratory |
| slow | 0.25 ± 0.07 | 15.0 | 8.0 | detected only at or after death, or retrospectively |
| reconciliation | 0.05 ± 0.025 | 26.0 | 14.0 | added only at a later data reconciliation |

The *fast* share is cut 0.26 → **0.22** on Africa CDC's statement (AP and Al Jazeera,
15 November) that **80% of new cases are detected outside health surveillance**, which is a
direct measurement of exactly this component; it is not set to 0.20 because "outside
surveillance" is a looser category than "not on a contact list". The *mid* mean is cut
8.5 → **8.2** because the laboratory leg improved: throughput rose 25% to ~594 samples a day,
all 15 of Ituri's laboratories functioned on 12 November with three further proximity
laboratories planned for Fataki, Bambu-mine and Mangala, and INSP's daily positives reproduce
the series' daily increments exactly. Each component mean carries a lognormal multiplier with
log sd 0.22.

**Deaths** — three components: fast **0.37 ± 0.08** (mean 1.5 d — the person was already a
confirmed case or died in a treatment centre), slow (mean 5.5 d — community death needing a
post-mortem swab, transport and confirmation), reconciliation 0.07 (mean 26 d). The fast
share is raised 0.34 → **0.37** because deaths inside treatment centres were **99 of 245
(40.4%)** of reported confirmed deaths over the anchor week against 35.7% the week before.
The reconciliation share is **held** at 0.07 rather than cut: the Ituri +314 has still not
landed, but the mechanism is unambiguously live (the 2026-07-22 national reconciliation of
+369 cases and +236 deaths; Haut-Uélé's cumulative deaths raised by harmonisation on
2 August; North Kivu +23 deaths in a day on retrospective reclassification).

Within-week onsets are assumed uniform across the seven days (the curve is flat), so a case
with onset on day *j* has (6 − j) days to the cohort week end.

Median mean delay: **cases 10.12 days, deaths 5.51 days** (10.10 and 5.63 last round).

### 8.2 Result (medians; 90% intervals in brackets)

| metric | quantity | h | median |
|---|---|---|---|
| cases | unreported_this_week | 0 | **0.859** [0.759 – 0.934] |
| cases | late_report_fraction | +1 | **0.469** [0.354 – 0.539] |
| cases | late_report_fraction | +2 | 0.231 [0.157 – 0.351] |
| cases | late_report_fraction | +3 | 0.083 [0.048 – 0.137] |
| cases | late_report_fraction | +4 | 0.033 [0.017 – 0.069] |
| cases | still_unreported_fraction | +1 | **0.386** [0.261 – 0.556] |
| cases | still_unreported_fraction | +2 | 0.146 [0.083 – 0.255] |
| cases | still_unreported_fraction | +3 | 0.062 [0.030 – 0.125] |
| cases | still_unreported_fraction | +4 | **0.028** [0.012 – 0.061] |
| deaths | unreported_this_week | 0 | **0.575** [0.463 – 0.705] |
| deaths | late_report_fraction | +1 | **0.437** [0.358 – 0.508] |
| deaths | late_report_fraction | +2 | 0.077 [0.045 – 0.157] |
| deaths | late_report_fraction | +3 | 0.020 [0.010 – 0.032] |
| deaths | late_report_fraction | +4 | 0.012 [0.004 – 0.022] |
| deaths | still_unreported_fraction | +1 | **0.137** [0.081 – 0.226] |
| deaths | still_unreported_fraction | +2 | 0.055 [0.021 – 0.100] |
| deaths | still_unreported_fraction | +3 | 0.033 [0.009 – 0.074] |
| deaths | still_unreported_fraction | +4 | **0.021** [0.005 – 0.053] |

The identities `unreported_this_week = Σ late_report_+k + still_unreported_+4` and
`still_unreported_+k = unreported_this_week − Σ_{j≤k} late_report_+j` hold **exactly on every
scenario** (maximum path-wise residual 1.1 × 10⁻¹⁶, printed by `_underreporting.py`).
Quantiles are then taken of the scenarios, so at the median level the first identity is off
by **+0.015 (cases)** and **+0.008 (deaths)** — expected, and reported rather than papered
over. At every quantile level `still_unreported` is non-increasing in k and ≤
`unreported_this_week`; enforced in the writer and checked in `_validate.py`.

### 8.3 Reading

Deaths backfill about twice as fast as cases (mean delay 5.5 d vs 10.1 d) and start from a
much lower right-truncation (0.575 vs 0.859), because a large share of deaths belong to
people who were already confirmed cases or who died inside a treatment centre, whereas a case
must first be found. By +4, **97.2% of the cases that will *ever* be reported and 97.9% of
such deaths have arrived** — a share of the *eventually reported* cohort, not of the true
cohort (§9.3). Against last round, cases are marginally slower at the week end (0.859 vs
0.860 unreported) despite the laboratory improvement, because the component that got worse is
the one that matters most for truncation — the contact-list share. Deaths are faster
(0.575 vs 0.589) because more of them are now occurring, and being counted, inside treatment
centres.

**Signals I could not assess.** (i) The repository contains no line list, so the delay
distribution cannot be estimated from onset-to-report pairs — it is built from the component
structure above and the operational evidence, not fitted; (ii) no reporting-delay
distribution is published for this outbreak by INSP or WHO; (iii) the reconciliation
component's share rests on three observed events; (iv) whether the Butembo/Katwa and Kasenyi
stoppages and the Yakoma laboratory blockage will produce a *catch-up release* or a permanent
loss is genuinely unknown, and is handled in §4.5 as a 45% catch-up rather than being pushed
into the delay distribution; (v) how many of the >1 000 contacts lost at Cantine-Aloya will
later surface as community cases or swabbed community deaths rather than never — the split
that decides whether those notifications belong in 3.5 or in 3.4; (vi) the Ituri
contact-denominator collapse of 14 November (−54% in a day) could be either completed
follow-ups closing out (which would mean *faster* reporting ahead) or a reporting failure
(slower); the two are indistinguishable in the published tables, and the ±0.06 band on the
fast share spans both.

---

## 9. Cross-deliverable coherence (Step 4)

### 9.1 Numbers ↔ turning points

They come from **one** object: the 400 000-path predictive distribution in `_model.py`. The
Numbers quantiles and the regime probabilities are computed in the same run from the same
`wc_adj` / `wd_adj` arrays; no path is classified by its median. The consistency is visible
in the published numbers: the median weekly-equivalent rate ÷ `W_now` is 0.977, 0.976, 0.976,
0.963 for cases, i.e. the median path sits comfortably inside the `continued_trend` band at
every horizon, and `continued_trend` is correspondingly the modal regime (0.75 → 0.61).
P(rate > `W_now`) is 0.42–0.45 throughout, which is the probabilistic restatement of "a
plateau with a slight downward tilt": the forecast is close to a coin flip on whether any
given week comes in above or below the anchor week, with the coin tipped slightly down.
The same correspondence holds for deaths (median ratio 0.963 → 0.927, P(>now) 0.36–0.38,
`continued_trend` 0.70 → 0.57).

### 9.2 Numbers ↔ underreporting

The Numbers forecast **reported** counts, so ascertainment enters them only through *change*
in reporting over the window, not through its level. **I assume stable ascertainment**:
`ASCERT_DRIFT_MEAN_DAY = 0` with a symmetric ±1.4 %/wk band at 1 sd (§4.7). The nowcast in
§7 is therefore a statement about the *level* of ascertainment (cases 0.341, deaths 0.466)
that is held constant inside the four weeks, not a correction applied to the Numbers.

The **reported death-to-case relationship is kept consistent with the different
ascertainment of the two metrics**. The model's median reported death:case ratio over the
window is 0.525 → 0.511, against the 13-week geometric mean of 0.5067 and the anchor week's
0.537. Those reported ratios are an *ascertainment-weighted* quantity: with r_C = 0.341 and
r_D = 0.466, the implied true ratio is 0.5067 × (0.341 ÷ 0.466) = **0.371** — and indeed §7
reports an implied true cumulative CFR of 0.358 on the cumulative totals, the small gap being
the onset-to-death lag between the two bases. Holding both reporting rates fixed is what
makes the reported ratio stable in the forecast; had I let case ascertainment improve inside
the window, the reported ratio would have had to fall, and it does not in the data.

### 9.3 Late reporting ↔ underreporting

The two partition the missing reports: §7 covers reports that never arrive, §8 the delay
among reports that do. Assuming the cohort's ascertainment matches §7, the implied share of
the cohort week's **true** cases and deaths reported by `+k` is
`reporting_rate × (1 − still_unreported_+k)`:

| +k | cases | deaths |
|---|---|---|
| +1 | 0.341 × (1 − 0.386) = **0.209** | 0.466 × (1 − 0.137) = **0.402** |
| +2 | 0.341 × (1 − 0.146) = **0.291** | 0.466 × (1 − 0.055) = **0.440** |
| +3 | 0.341 × (1 − 0.062) = **0.320** | 0.466 × (1 − 0.033) = **0.451** |
| +4 | 0.341 × (1 − 0.028) = **0.331** | 0.466 × (1 − 0.021) = **0.456** |

These are plausible and internally consistent: each converges from below to its all-time
reporting rate (0.341 and 0.466) without crossing it, the convergence is faster for deaths
(by +2 the cohort's deaths are already at 94% of the long-run rate, cases at 85%), and the
+1 values are low in the right way — a week after its own end, only about a fifth of the
cohort's true cases and two fifths of its true deaths are on the books. The deaths figure at
+1 (0.402) is almost exactly double the cases figure (0.209), which is the same 2:1 that the
mean delays (5.5 d vs 10.1 d) and the truncations (0.575 vs 0.859) express.

### 9.4 Late reporting ↔ numbers

Late reports arriving inside the horizon intervals are part of the reported counts in §4.
The two are kept consistent in three places. (i) The §8 delay distribution describes the
*steady state* that the §4 level estimate `L0` already embodies: `L0` is fitted on reported
increments, which are themselves the convolution of true onsets with that delay, so no extra
backlog is added on top — doing so would double-count. (ii) What §4 adds beyond the steady
state is only the **departures** from it: the strike suppression of 4% with 45% catch-up, the
15% backlog release and the 12% harmonisation step, and the mean weekly reporting multiplier
of 0.985, 0.997, 1.011, 1.007 is the whole of that departure. (iii) **The recent dip is read
in the light of §8**: the anchor week's 456 is *not* treated as suppressed, because the
diagnostics that would show suppression point the other way (throughput +25%, positivity
down, follow-up recovered), and the §8 cohort model confirms that the laboratory leg is not
the bottleneck — the *mid* component mean was cut, not raised. The §4.5 strike term is
forward-looking for exactly this reason, and `STRIKE_CATCHUP = 0.45` matches §8's reading
that what is lost is case *finding*, of which only part is recoverable and the rest belongs
in §7.

### 9.5 Spillover ↔ the rest

Same anchor (2026-11-14), same anchor-week national count (456), same hotspot read. The DRC
trajectory enters each neighbour's probability in three explicit places:

1. **Through κ.** The national incidence scaling `(456 / 495.2)^0.65 = 0.948` is taken from
   the same anchor week that sets `L0` in §4, so the 8% fall in weekly confirmed cases is a
   5% fall in the total spillover hazard. A `continued_trend` or `peak_decline` outcome in
   §5 would push κ further down over the following rounds; a `reacceleration` would push it
   up. The probabilities in §6 are conditioned on today's incidence, not on the forecast
   distribution — a deliberate simplification, since the hazard is dominated by the
   event-free base rate, not by week-to-week incidence.
2. **Through the province split.** The §3.3 split that drives the §4 geography drives the
   §6 allocation: North Kivu's fall from 44.6% to 35.7% of national cases cuts Rwanda's and
   part of Uganda's pressure, while Haut-Uélé's rise from 6.1% to 8.1% and Watsa's activation
   raise South Sudan's, and Nord-Ubangi's persistence raises CAR's.
3. **Through the zone-level read that §3.3 and §5.1 share.** Uganda's probability is now
   carried mainly by the Mutwanga–Beni–Oicha corridor (104 of 139 zone-attributed North Kivu
   cases, against the measured 7 326 + 9 158 + 919 passengers a week through Mpondwe,
   Busunga and Busanza), not by Ituri's Lake Albert crossings, because Mahagi and Aru
   reported no case in the anchor week. That is the same fact that makes North Kivu's own
   curve look controlled in Butembo and Katwa but not in Beni — and the `peak_decline`
   probability of 0.18 at +4 for cases is, geographically, mostly a statement about Ituri's
   Mandima axis, which is *not* a border axis. So a steeper national decline would not
   proportionally reduce Uganda's risk, and the spillover table is correspondingly flatter in
   the horizon than the Numbers.

Finally, §7's underreporting feeds §6 through the province under-ascertainment multipliers
(Ituri 1.00 up to Nord-Ubangi 2.80), which convert reported cases into *true* border
pressure. Their average, weighted by the province shares, is 1.16 — close to the ratio one
would get from the national case reporting rate if under-ascertainment were uniform, and
deliberately higher where §7's own evidence of ascertainment failure is strongest.

---

## 10. What changed this round, and why — summary

| | 2026-11-10 | **2026-11-17** | why |
|---|---|---|---|
| anchor | 11-07: 10 920 / 5 323 | **11-14: 11 376 / 5 568** | one week of data |
| anchor-week counts | 453 / 220 | **456 / 245** | flat, not falling |
| central growth, cases | −3.42 %/wk | **−1.10 %/wk** | two flat weeks; no calibration shift; the epiforecasts anchor |
| Rt proxy | 0.928 | **0.976** | |
| +4 new cases median | 410 (to 12-06) | **433 (to 12-13)**; 439 at 12-06 | +7.1% for the same week |
| `continued_trend`, cases +4 | 0.52 (a decline) | **0.61 (a plateau)** | the regime being continued has changed |
| `reacceleration`, cases | falling 0.11 → 0.08 | **rising 0.06 → 0.13** | a rebound no longer has to overcome a downtrend |
| ANY_NEIGHBOUR imported +4 | 0.222 | **0.204** | one more event-free week, lower incidence |
| case reporting rate | 0.343 | **0.341** | lower q_c, offset by the epiforecasts box |
| death reporting rate | 0.478 | **0.466** | community share of reported deaths 0.643 → 0.596 |
| cases `unreported_this_week` | 0.860 | **0.859** | laboratory up, contact-list share down |
| deaths `unreported_this_week` | 0.589 | **0.575** | treatment-centre deaths 35.7% → 40.4% |

---

## 11. Self-check (`_validate.py`, run on the written CSVs)

```
ALL 274 CHECKS PASSED
```

* **Headers** exactly as specified for all five files; row counts **16 / 40 / 80 / 6 / 18**.
* **Shared frame** identical everywhere: `forecast_date` 2026-11-17, `anchor_date`
  2026-11-14, `days_from_anchor` 8/15/22/29, `horizon_date` 2026-11-22/29, 2026-12-06/13;
  `current_week_ending` 2026-11-15 and `horizon_week_ending` = `horizon_date` at the same +k.
* **Interval ordering** `lo90 ≤ lo80 ≤ … ≤ median ≤ … ≤ hi90` on every row of Numbers,
  Underreporting and Late reporting.
* **Numbers**: cumulative ≥ anchor and non-decreasing across horizons at every level;
  `+1` cumulative = anchor + `+1` new at all 19 levels for both metrics; all values
  non-negative integers.
* **Turning points**: `continued_trend + any_substantial_change = 1` and
  `any = plateau + peak_decline + reacceleration` exactly, at 2 dp, for both metrics and all
  four horizons; regimes defined on **new** cases and **new** deaths; probabilities taken
  from the Numbers paths.
* **Spillover**: nine land-border neighbours + `ANY_NEIGHBOUR`; non-decreasing in k;
  `local ≤ imported` everywhere; `max_i p_i ≤ ANY ≤ min(1, Σ_i p_i)` on the rounded values at
  every horizon for both events; 3 dp.
* **Underreporting**: `underreporting_rate[q] = 1 − reporting_rate[mirror(q)]` and
  `underreporting_factor[q] = 1 / reporting_rate[mirror(q)]` at all 19 levels for both
  metrics, within rounding; `reporting_rate ∈ (0, 1]`.
* **Late reporting**: identities exact on every scenario (max residual 1.1 × 10⁻¹⁶); median
  identity gaps +0.015 (cases) and +0.008 (deaths), reported; `still_unreported` non-increasing
  in k and ≤ `unreported_this_week` at every quantile level; all fractions in [0, 1].
* **Step-4 relationships**: §9.1 (one distribution), §9.2 (stable ascertainment stated;
  reported death:case consistent with r_C ≠ r_D), §9.3 (the implied cohort-reported shares
  printed by `_validate.py` and tabulated above), §9.4 (no double-counted backlog; the dip
  read through §8), §9.5 (same anchor, same province split, hazard scaled by the same
  anchor-week count).
* **Traceability**: every CSV value is produced by one of the five scripts in §1.4 from the
  parameters named in §4–§8; every current-outbreak figure traces to
  `data/processed/DRC_numerical_data_daily.csv`, `data/processed/uganda/`,
  `data/spread-summaries/` or `data/context-summaries/`; every web input is cited with a URL
  and a date in §1.2.
