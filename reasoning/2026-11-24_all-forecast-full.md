# 2026 Bundibugyo virus disease, DR Congo — combined five-deliverable forecast
### forecast_date 2026-11-24 · information cutoff 2026-11-24 · anchor 2026-11-20

The five deliverables are produced in **one pass on one shared frame**. The Numbers
distribution and the turning-point probabilities come from the **same 400 000 simulated
paths**; the underreporting nowcast and the late-reporting backfill are two halves of one
partition of the missing reports; the spillover table is scaled by the same anchor-week
incidence and allocated by the same province/health-zone read that drives the Numbers.

---

## 0. The frame (derived once, reused everywhere)

Produced by `reasoning/code/2026-11-24_all-forecast-full_frame.py` → `_frame.json`.

| item | value | how |
|---|---|---|
| `forecast_date` | **2026-11-24** | pipeline runtime contract |
| information cutoff | **2026-11-24** | shared issue time; nothing published later is used |
| `anchor_date` | **2026-11-20** | latest date ≤ cutoff on which `data/processed/DRC_numerical_data_daily.csv` reports either cumulative confirmed cases or deaths |
| anchor, cases | **11 762** | `national_cumulative_confirmed_cases` on 2026-11-20 |
| anchor, deaths | **5 775** | `national_cumulative_confirmed_deaths` on 2026-11-20 |
| horizons `+1..+4` | **2026-11-29, 2026-12-06, 2026-12-13, 2026-12-20** | the first four Sundays strictly after `forecast_date` |
| `days_from_anchor` | **9, 16, 23, 30** | 2026-11-20 → each horizon |
| window lengths | **9, 7, 7, 7** days | `+1` is the anchor→horizon bridging interval |
| day-of-week exposures | cases **9.000, 7.001, 7.001, 7.001**; deaths **9.012, 7.001, 7.001, 7.001** | day-of-week factors, shrunk 70% to 1 |
| `current_week_ending` | **2026-11-22** | latest Sunday ≤ `forecast_date`; cohort week 2026-11-16 … 2026-11-22 |
| `horizon_week_ending` | = `horizon_date` at the same `+k` | by construction |
| country | **DRC** only | other countries enter only through 3.3 |

Neighbour set (3.3): **Angola, Burundi, Central African Republic, Republic of the Congo,
Rwanda, South Sudan, Tanzania, Uganda, Zambia** — DRC's nine land-border neighbours, plus the
`ANY_NEIGHBOUR` aggregate. DRC is never a neighbour row. Kenya and Nigeria (importations) and
Germany, Czechia, France, the United Kingdom, the Netherlands and Switzerland (medical
evacuations and one travel-associated case) share no border with DRC and are not neighbours.

Intervals everywhere: median plus the central 10%…90% intervals, `loX`/`hiX` = the
(50 − X/2)th / (50 + X/2)th percentiles, ascending.

---

## 1. Sources

### 1.1 Current-outbreak counts — in-repo only

* `data/processed/DRC_numerical_data_daily.csv` — **the reference for every count in this
  forecast**. Last row 2026-11-20: 11 762 confirmed cases, 5 775 confirmed deaths, 3 240
  recovered, 2 036 suspected cases in isolation. The series as it now stands is unrevised at
  the previous round's anchor (2026-11-14 = 11 376 / 5 568), so no restatement has to be
  absorbed this week.
* `data/processed/uganda/numerical_data_uganda_cases.csv` — Uganda's May–July 2026 cases in
  this outbreak: cumulative 20 confirmed, **last new case 2026-06-21**, dashboard as of
  2026-07-28. This fixes the spillover base rate.
* `data/processed/uganda/numerical_data_uganda_numerical_values.csv` — Uganda's 2026-07-21/28
  snapshot: 20 cases, 15 imported / 5 local, 2 deaths, 18 recoveries, 831 contacts listed,
  2 105 inbound and 1 714 outbound travellers, 5 465 travellers screened. The 15:5
  imported:local split calibrates `P_onward` for Uganda.
* `data/spread-summaries/spread_summary.json` — the active/silent/ended register of 96
  locations, which gives the border geography (§6).
* `data/context-summaries/context_summary.json`, `data/npi-summaries/npi_summary.json`,
  `data/pharma-summaries/pharma_summary.json` — the daily INSP / Africa CDC / WHO operational
  record quoted throughout §3–§8 (laboratory throughput and positivity, burial and swabbing
  completion, contact follow-up, community-death split, bed occupancy, strikes, access).
* `data/raw/bdbv2026_mobility_data/` with `data/processed/README_bdbv2026_mobility_data.md` —
  the only **measured** cross-border volumes in the repository: DRC→Uganda point-of-entry
  passengers, 7 health zones, ≈ **30 500 per week** (Kamango/Busunga 9 158, Mutwanga/Mpondwe
  7 326, Mahagi/Goli 4 150, Aru/Vurra 3 964, Ariwara/Odramacaku 3 137, Boga/Ntoroko 1 846,
  Binza/Busanza 919; Ituri 13 097, North Kivu 17 403). Retrieved 2026-05-18.
* `reasoning/2026-11-17_all-forecast-full.md` and `forecasts/all/*/2026-11-17_full.csv` — the
  previous round, treated as a prior to be scored, not copied (§2).

### 1.2 Method, parameter and context inputs from the web (cited; no count taken from them)

All of these are already mirrored in `data/web_research/` with their URLs and access dates;
none supplies a current-outbreak case or death count.

| input | used for | source, date |
|---|---|---|
| epiforecasts **BVDOutbreakSize** posterior, data as of **2026-11-18**, page updated 2026-11-22, retrieved 2026-11-24 | external growth anchor (§4.1), underreporting box (§7.2), benchmark (§4.9) | https://epiforecasts.io/BVDOutbreakSize/stable/estimates/summary (flexrun=20261124); release DOI 10.5281/zenodo.23588453 |
| gamma generation time **mean 15.3 d, SD 9.3** | the Rt proxy and R-based benchmarks | New Microbes and New Infections, 2026-06-12; INRB/INSP zone-invasion model, 2026-07-13 |
| **phylodynamic R**: P1 1.94, P2 1.27, **P3 (15 Jun – 27 Sep) 0.86 (0.73–0.99)**, 0.70 after 1 Aug | independent benchmark (§4.9) | Virological.org, INRB Kinshasa-led consortium, posted 2026-10-25 (838 genomes to 2026-10-05) |
| **EClinicalMedicine** meta-analysed historical BDBV CFR **32.8% (95% CI 25.8–40.2)** | `CFR_true` prior (§7.2) | EClinicalMedicine, 2026-09-03 |
| BMC Infect Dis scoping review: historical BDBV CFR **25–51%**; no licensed vaccine, therapeutic or validated point-of-care test for BDBV | `CFR_true` prior; pharmaceutical effect = 0 (§4.6) | BMC Infectious Diseases, 2026-07-09; US CDC MMWR, 2026-06-11 (25–50%) |
| modelled **IFR 0.46** | upper end of `CFR_true` | medRxiv decentralised-PCR placement model |
| WHO "true scale **two to four times** official figures"; Africa CDC "only **30 to 40 percent** of cases detected"; AP "confirmed cases are only about **a third**" | direct likelihoods on the case reporting rate (§7.2) | STAT/AP 2026-07-22; AP 2026-08-21 and 2026-09-02; AP via PBS 2026-10-13 |
| Africa CDC: **80% of new cases detected outside health surveillance** | the contact-list ("fast") share in the delay mixture (§8.1) | AP via ABC News / Medical Xpress, 2026-11-15 |
| US CDC scenario assessment: **Scenario C most likely, moderate confidence**; "none of the indicators … suggest the outbreak will be rapidly brought under control within the next three months" | sanity check on the central trend and on `CONTROL_EFFECT` (§4.6) | US CDC CFA, published/updated 2026-11-02, indicators as of 2026-10-30 |
| US CDC MMWR branching-process scenarios, **R0 2.51 (IQI 2.27–2.82)** | historical context only | MMWR 2026-06-11, https://www.cdc.gov/mmwr/volumes/75/wr/mm7522e1.htm |
| WHO stochastic SEIRD cross-border importation probabilities over 12 weeks (**Uganda 94.2%, South Sudan 69.3%, Rwanda 8.6%, Burundi 2.0%**) | the *ordering* of neighbours in §6.2, not the levels (the study's window began 2026-06-25, before 22 event-free weeks) | Lancet Infect Dis, 2026-06-25 |
| IFRC DREF updates: **CAR 64 suspected cases investigated, all negative; preparedness 42% → 68%** (MDRCF034, 2026-11-18); Burundi no confirmed cases to 2026-10-20 (MDRBI026); Republic of the Congo preparedness triggered 2026-10-09 on Sud-Ubangi, Likouala department, river routes to Betou/Dongou/Impfondo (MDRCG031) | neighbour detection and preparedness factors (§6.2) | IFRC via ReliefWeb, 2026-10-27/28 and 2026-11-19 |
| WHO Disease Outbreak News of **2026-11-20** (via ReliefWeb): third IHR Emergency Committee met **2026-11-17**, **PHEIC maintained 2026-11-18**, Temporary Recommendations of 2026-08-24 still in force; WHO continues to advise against travel or trade restrictions | the standing regional risk posture (§6) | WHO DON, 2026-11-20; the DON series index is https://www.who.int/emergencies/disease-outbreak-news (most recent indexed in-repo: 2026-DON625, 2026-11-06) |
| Uganda, **2026-11-19**: gathering bans in border districts, mandatory health assessment and 21-day quarantine for returning Ugandans, prosecution for irregular crossing, with the ministry stating cross-border movement **has increased** | `entry_restriction` and `P_onward` for Uganda (§6.2–6.3) | Uganda MoH statement relayed 2026-11-20; TIME 2026-11-21 on closures displacing travel to informal routes |
| Ervebo is licensed against *Zaire ebolavirus*; TUMAINI/MATUMAINI ring-vaccination trial of BDBV candidates launched Bunia 2026-10-23, two further BDBV-specific candidates recommended 2026-11-04, a second BDBV vaccine Phase 1 trial authorised by Health Canada (to 2026-11-24) | pharmaceutical effect assessed and set to zero (§4.6) | AFP/Radio Okapi/Health Policy Watch 2026-10-23 and 2026-11-04; Health Canada / ClinicalTrials.gov |

### 1.3 Safety boundary

Everything used here is population-level: reported counts, aggregate laboratory throughput and
positivity, burial and contact-follow-up completion rates, bed occupancy, published
epidemiological parameters (CFR, generation time, R), reporting-delay structure, mobility
volumes, and public response/access/security context. No laboratory method, sampling or
handling procedure, diagnostic protocol, clinical management, dose or regimen, or experimental
design is used, summarised or stored, and none is needed for any quantity in the five CSVs.
Where an in-repo summary mixes operational detail with a population-level finding, only the
finding is used (for example: "the Buta laboratory analysed 10 of 19 samples, 7 non-conforming"
is used as a throughput/quality statistic; nothing about how a sample is processed is used).

### 1.4 Code (all under `reasoning/code/`, prefix `2026-11-24_all-forecast-full_`)

| script | output | what it does |
|---|---|---|
| `_frame.py` | `_frame.json` | the shared frame; day-of-week factors; weekly windows; NB log-linear fits over seven look-back windows and the BMA; log-slopes; realised log sd; death:case ratios; recent increments and the isolation census |
| `_score_prior.py` | `_score_prior.json` | scores every previous round's `new` rows against the series as it now stands; the calibration regression |
| `_model.py` | `forecasts/all/numbers/…`, `forecasts/all/turning_points/…`, `_sim.json` | **3.1 and 3.2 from one 400 000-path simulation** |
| `_sensitivity.py` | `_sensitivity.json` | 28 one-at-a-time variants of the named judgment calls, plus independent benchmarks for the `+4` week |
| `_spread.py` | `forecasts/all/spread/…`, `_spread.json` | **3.3** |
| `_underreporting.py` | `forecasts/all/underreporting/…`, `forecasts/all/future_underreporting/…`, `_underreporting.json` | **3.4 and 3.5**, and the bridge between them |
| `_validate.py` | `_validate.json` | the self-check, run on the written CSVs |

Run with `/usr/local/bin/python3.13` (the interpreter that carries numpy here). Seeds: 20261124
everywhere; `N_PATHS = 400 000` for 3.1/3.2, 600 000 for 3.3, 400 000 draws for 3.4 and 60 000
delay scenarios for 3.5.

---

## 2. Scoring the previous rounds, and what changed as a result

### 2.1 The score (`_score_prior.py` → `_score_prior.json`)

Every `type = new` row of the rounds 2026-09-29 … 2026-11-17 is compared with the series as it
now stands. `+1` rows are the anchor→horizon bridging interval, `+k ≥ 2` the 7 days ending
`horizon_date`; partial windows are scaled by their elapsed **day-of-week exposure** share and
scored only at ≥ 0.80 elapsed. **52 horizons scored.**

```
all 52      mean percentile 67.0   median 76.7   90% coverage 0.923   median obs/median 1.149
  cases 26  mean 66.1   coverage 1.000   median ratio 1.158
  deaths 26 mean 67.9   coverage 0.846   median ratio 1.119
  +1  16    mean 65.8   cov 0.938   ratio 1.108
  +2  14    mean 60.7   cov 0.929   ratio 1.111
  +3  12    mean 68.8   cov 0.917   ratio 1.323
  +4  10    mean 75.5   cov 0.900   ratio 1.285
```

Round by round (mean percentile / 90% coverage / median obs ÷ median):

| round | n | mean pct | cov90 | median ratio |
|---|---|---|---|---|
| 2026-09-29 | 8 | 90.0 | 0.88 | 1.348 |
| 2026-10-06 | 16 | 81.7 | 0.94 | 1.272 |
| 2026-10-13 | 8 | 78.4 | 0.88 | 1.164 |
| 2026-10-20 | 8 | 59.0 | 0.88 | 1.063 |
| 2026-10-27 | 6 | 27.5 | 1.00 | 0.891 |
| 2026-11-03 | 4 | 18.9 | 1.00 | 0.892 |
| 2026-11-10 | 2 | 57.0 | 1.00 | 1.038 |

**The previous round (2026-11-17), as far as the data allow.** Its `+1` window
(2026-11-15 → 2026-11-22) is **0.750 elapsed** — below the 0.80 scoring threshold, so it is
reported as provisional, not scored. Observed 2026-11-15 → 2026-11-20: 386 confirmed cases and
207 confirmed deaths, scaled by exposure to the full 8-day window **514.6** and **276.4**:

| metric | published median | scaled observed | ratio | percentile |
|---|---|---|---|---|
| cases | 502 | 514.6 | **1.025** | 59.0 |
| deaths | 264 | 276.4 | **1.047** | 65.4 |

Its **turning-point** calls resolve the same way, provisionally. For cases it set
`W_now` = 449.7/wk and `μ₊₁` = −0.012 with `b₁` = 0.105 + 0.022 = 0.127; the realised
weekly-equivalent rate 514.6/7.997 × 7 = **450.5** gives `r` = log(450.5/449.7) = **+0.002**, so
|r − μ| = 0.014 ≪ 0.127 → **`continued_trend`**, the bin it weighted **0.75**. For deaths,
`W_now` = 239.4 and the realised 276.4/8.012 × 7 = **241.5** give r = +0.009, |r − μ| = 0.053
< 0.127 → **`continued_trend`**, weighted **0.70**. Both are the modal call; last round's deaths
`+1` was a boundary `plateau`, this round's is not.

Its **spillover** call was borne out again: ANY_NEIGHBOUR imported at `+1` was 0.044 and Uganda
0.032, and **no land-border neighbour reported a confirmed BDBV case** between the cutoff and
2026-11-20. Kenya discharged its last patient on 2026-11-11 and began the 42-day countdown on
2026-11-12; Nigeria's 62 contacts all completed follow-up; the ECDC register of events outside
Africa adds only medical evacuations (Germany, Czechia, France, UK, Netherlands, Switzerland).

### 2.2 The calibration regression, and why I again apply **no** growth shift

Regressing `log(observed ÷ published median)` on weeks from the round's anchor to the window
centre, with round fixed effects:

| metric | pooled b (/wk) | post-block (rounds ≥ 2026-10-27) |
|---|---|---|
| cases | **+0.0095** | **−0.1008** (12 windows) |
| deaths | **+0.0401** | **−0.0356** |

Round intercepts, cases: +0.287, +0.198, +0.128, −0.048, −0.113, −0.109, **+0.000**;
deaths: +0.250, +0.125, +0.105, +0.044, −0.185, −0.196, **+0.015**.

The sign is still not stable, and the post-block slope is dominated by the two rounds
(2026-10-27, 2026-11-03) that extrapolated a decline into weeks that turned out flat. The three
most recent round intercepts are ≈ 0. **`CALIB_GROWTH_SHIFT_WK = 0.0`** again, and no level
shift. The sensitivity table prices what applying the post-block slope would do: it would cut
the `+4` median by **−32%** for both metrics — far too large a correction to take from five
within-round degrees of freedom. The durable lesson is structural, not a shift: the series
mean-reverts about a slowly moving plateau, and every round that trusted a short-window slope
paid for it. That is implemented as the BMA-plus-mixture of §4.1.

### 2.3 Seven changes carried into this round

1. **No growth recalibration** (§2.2) — unchanged, now on one more week of evidence.
2. **The epiforecasts anchor is refreshed and is now flat**: its latest growth rate moved from
   −0.002…+0.006/day (data to 2026-11-01) to **−0.010…+0.011/day** (data to 2026-11-18), so the
   anchor's centre falls from +1.41 %/wk to **+0.35 %/wk** and its latest R from 0.97–1.09 to
   **0.86–1.16** (60% CrI). Weight held at 0.20.
3. **The strike term is replaced by one wider `DISRUPT` term at a higher probability and size**
   (0.45 → **0.65**, 4.0 ± 3.0% → **6.0 ± 3.5%**), because the industrial action spread and
   deepened inside the cutoff *and* armed access denial was added to it (§4.5). Catch-up is now
   spread over up to three following windows with weights (0.45, 0.35, 0.20), with weight
   falling past `+4` simply dropped rather than renormalised — last round's two-window 60/40
   split piled an implausible bump into one window.
4. **`P_HARMON_STEP` 0.12 → 0.11**: six more SitReps on the un-harmonised basis argue down, but
   an explicit statement that suspected cases and deaths are "temporarily excluded from
   official counts pending data standardisation, so totals are expected to change"
   (Contagion Live, to 2026-11-22) argues up. `P_BACKLOG` 0.15 → **0.18** on the same statement.
5. **The death:case OU target `ρ̄` is now an EWMA geometric mean of the 13 weekly ratios with a
   6-week half-life (0.5083)** instead of the flat 13-week mean (0.5024). The flat mean ignored
   that the ratio has sat above it for most of the last eight weeks, and charged the difference
   to the deaths regime extrapolation.
6. **Spillover: a province pressure floor from the prevalent confirmed caseload.** Nord-Ubangi
   notified almost no *new* confirmations in the anchor week yet held **13 confirmed cases in
   isolation** on 2026-11-17 with an 8.0-day average stay (≈ 11 confirmed/week) on the CAR
   border. Using new confirmations alone would have cut CAR's probability; the floor raises it
   (§6.2). CAR is the only neighbour whose probability rises this round.
7. **Late reporting: the component-mean dispersion is widened** (log sd 0.22 → **0.25**) and the
   cases' *slow* share raised 0.25 → **0.26**, on the Mambasa and Lwemba facility closures and
   the armed access denial at Mangala; the delay *means* are held, because the laboratory leg
   measurably improved in the provinces that produce ~97% of the cases (§8.1).

---

## 3. Current state — the read that drives everything

### 3.1 Seven-day windows ending on the anchor weekday (Friday)

| week ending | confirmed cases | confirmed deaths | deaths ÷ cases |
|---|---|---|---|
| 2026-09-25 | 375 | 176 | 0.469 |
| 2026-10-02 | 453 | 228 | 0.503 |
| 2026-10-09 | 472 | 235 | 0.498 |
| 2026-10-16 | 501 | 221 | 0.441 |
| 2026-10-23 | 461 | 267 | 0.579 |
| 2026-10-30 | 538 | 255 | 0.474 |
| 2026-11-06 | 464 | 244 | 0.526 |
| 2026-11-13 | 438 | 230 | 0.525 |
| **2026-11-20** | **446** | **243** | **0.545** |

Log-slopes of the weekly counts (`_frame.json → slopes`):

| window | cases | deaths |
|---|---|---|
| 3 weeks | −1.96 %/wk | −0.21 %/wk |
| 4 weeks | **−6.01** | −2.02 |
| 5 weeks | −2.68 | −2.87 |
| 6 weeks | −2.49 | −0.05 |
| 8 weeks | −0.66 | +0.70 |
| 10 weeks | +0.29 | +1.71 |
| 13 weeks | −1.17 | −0.56 |

Day-of-week-neutral rates at the anchor: cases **63.70/day** over 7 d, **63.13** over 14 d,
64.18 over 21 d, 67.34 over 28 d; deaths 34.71, 33.78, 34.14, 34.71. The 7- and 14-day case
rates are within 0.9% of each other for the second round running — the short rate stopped
falling four weeks ago and has not resumed. Realised five-week log sd of the weekly counts:
**U_cases = 0.0813**, **U_deaths = 0.0560** — the *reverse* of last round (0.0539 / 0.1014),
because the 538 of the week to 2026-10-30 is now inside the five-week case window while deaths
have run 267, 255, 244, 230, 243.

**The headline fact of this round: three near-flat weeks of cases (464, 438, 446) and of deaths
(244, 230, 243).** The previous round forecast the week to 2026-11-22 at a weekly-equivalent 439
and the six days available deliver 514.6 on an 8-day basis, i.e. ~450/week.

### 3.2 Is the plateau real? What the laboratory line says

National samples analysed and positives, from INSP's daily laboratory line (in-repo summaries):

| date | samples | positive | positivity |
|---|---|---|---|
| 2026-11-15 | 435 | 56 | 12.9% |
| 2026-11-16 | 488 | 72 | 14.8% |
| 2026-11-17 | 668 | 109 | 16.3% |
| 2026-11-18 | 643 | 67 | 10.4% |
| 2026-11-19 | 753 | 43 | 5.7% |
| 2026-11-20 | 625 | 39 | 6.2% |
| **total (6 d)** | **3 612** | **386** | **10.7%** |

The daily positives **equal the series' daily increments exactly** (56, 72, 109, 67, 43, 39), so
the laboratory line *is* the confirmed-case line. Throughput rose from ~594/day in the five
reported days of 10–14 November to **602/day** over these six, and WHO's weekly figures run
3 627 samples / 449 positives (12.4%) in week 45, **3 975 / 444 (11.2%) in week 46**, against
3 612 / 386 (10.7%) over the six days to 20 November. **Weekly positivity has fallen about 5% a
week on flat-to-rising throughput, and the product — confirmations — is flat.** That is the
central read: a plateau with a slight downward tilt, confirmed from the testing side.

**The last two days (43 and 39, ~33% below the 7-day mean of 63.7/day) are mostly real, not a
backlog.** Three in-repo facts say so: Ituri tested 320 samples on 20 November with **all 15 of
its laboratories operational and none in progress**; North Kivu's *new-sample* positivity fell
to **2.7% (3 of 113) on 19 November and 4% (of 128) on 20 November**, against 16.0% on
15 November and 22% on 17 November; and the pending volume that does exist is concentrated in
Bas-Uele (26 awaiting at Buta) and Nord-Ubangi (26 under analysis, 16 carried over), two
provinces that together produced under 1% of the week's confirmations.

Two caveats are carried rather than hidden. (i) **The 5.7%/6.2% national positivity is partly a
composition artefact**: North Kivu's 19 November denominator of 258 included **130 follow-up
control samples** (0% positive by construction) and its 20 November one included 37 re-samples,
so the national ratio is diluted; the cleaner new-sample signal still has Ituri hot (Bunia
13.6%, **Mandima 26.7%** on 19 November). (ii) **The suspected-case census in isolation nearly
doubled**: mean 1 125/day in the seven days to 2026-11-13 against **1 812/day** in the seven to
2026-11-20, peaking at 2 079 and 2 036 on 19–20 November. The in-repo operational record
attributes most of that to *capacity*, not to a confirmation queue — the Wapinda treatment
centre in Nord-Ubangi was being set up through 17–20 November (bed occupancy 82–160%), the
Mambasa treatment centre was officially launched on 12 November, community opposition to the
Mangothe (Beni) centre was settled on 12 November and to the Bulongo (Mutwanga) centre on
22 October, and the Biakato centre reached 80% completion. More suspects held and tested at a
falling yield is what expanding isolation capacity looks like.

### 3.3 Where the cases are, and the border geography

From the in-repo zone register (`spread_summary.json`) and the daily provincial lines:

* **Ituri** — epicentre, 68.3% of cumulative confirmed cases and **59.0% of new cases on
  20 November**. Active through the anchor: Bunia, Rwampara, Nyankunde, Nizi, Mongbwalu, Kilo,
  Lita, Mangala, Mandima, Nia-Nia, Mambasa, Fataki, Komanda, Drodro, Aru (to 11-17),
  Mahagi (to 11-04). Mandima alone carried **627 cumulative cases and 445 deaths (CFR 70.9%)**
  at 16 November; Mambasa was at 14 current cases against ~20 over the preceding three weeks.
* **North Kivu** — **38.5% of new cases on 20 November**, provincial lethality **55.9%**, above
  the national average. Beni, Butembo, Katwa, Oicha, Kyondo, Masereka, Mutwanga, Kalunguta,
  Mabalako, Lubero, Biena, Vuhovi, Musienene active. Butembo, Mongbwalu, Nyankunde, Nizi and
  Rwampara are described as controlled (WHO, 16 November; CongoQuotidien, 20 November), and
  Bunia's new cases "halved"; against that, Beni is reported with **rising cases and deaths**
  and the epiforecasts health-zone forecast for the week to 25 November puts **Beni highest at
  ≈ 92 confirmed cases (90%: 45–167)**, ahead of Mandima (≈ 55) and Bunia (≈ 51).
* **Haut-Uélé** — Watsa (first case 2026-11-11, active to 11-20, the Durba/Kibali gold-mine
  axis), Isiro, Wamba, Pawa, Boma Mangbetu, Rungu. Only **3 of 13 laboratories functional**
  (23.1%) on 15–17 November and no alert data transmitted at all on 17 November.
* **Tshopo** — Kisangani zones and Bafwasende; >42 days case-free at 12 November by the incident
  manager's account, but its health agents struck from 16 November and its contact-follow-up
  rate fell to **75.3%**, the country's lowest.
* **Nord-Ubangi** — Wapinda and Yakoma, on the Ubangi facing the Central African Republic.
  Almost no new confirmations in the anchor week, but **13 confirmed cases in isolation on
  17 November** (1 Wapinda, 12 Yakoma), bed occupancy 160%, burials failing for community
  resistance at Wapinda and mobility at Yakoma, and INSP calling a second testing platform
  "an absolute necessity".
* **Bas-Uélé** — silent since 2026-10-09 but with 48 suspected patients in ordinary health
  establishments, no functional treatment centre, an overheating laboratory with no cold chain
  and 7 of 19 samples non-conforming on 20 November.

Border-relevant active transmission therefore sits on: the **Uganda** axis (North Kivu's
Mutwanga–Beni–Oicha corridor, which carries the two largest measured crossings — Busunga 9 158
and Mpondwe 7 326 passengers a week — plus Ituri's Aru and the Bunia hub); the **South Sudan**
axis (Aru, and Haut-Uélé's newly active Watsa); and the **CAR** axis (Nord-Ubangi's Yakoma and
Wapinda). Rwanda's channel (Goma/South Kivu) has had no case since 2026-05-29.

### 3.4 What pulls each way inside the four-week window

**Down.** Weekly positivity falling on rising throughput (§3.2); North Kivu's new-sample
positivity at 2.7–4%; 20 of 68 affected health zones "no longer in epidemic status" and the
other 48 described as controlled (deputy response head, 19 November); Mongbwalu, Nyankunde,
Nizi, Rwampara and Butembo controlled and Bunia's new cases halved; Katwa down from ~15 to 2–3
cases a day; 30 laboratories with >5 000 samples/day of capacity, 27 reporting daily, new
laboratories planned at Yakoma and Pawa; safe-burial completion nationally 90.4% of 1 356
requests in week 46 with refusals down from 151 to 52; community safe-burial teams launched at
Beni (7 November) and trained at Makiso-Kisangani (18–20 November).

**Up.** Mandima at 26.7% positivity with a 70.9% zone CFR and a saturated treatment centre;
Beni with rising cases and deaths and the highest external zone forecast; **7 of 17 health
centres closed in Mambasa-Centre**, four private posts shut, the Juhudi centre at PK 51 burned,
Bafwakoa closed after an ADF attack and Lwemba's activities suspended from 16 November; Watsa
and Nord-Ubangi as new foci with the weakest laboratory and burial capacity in the country;
>1 000 contacts lost to follow-up and three confirmed cases unlocated after the Cantine-Aloya
attack; **more than 87 attacks on health care verified in DRC since 1 January 2026, increasing
since late October**; two thirds of Ituri's new confirmations arising outside the contact lists
(10 of 30 were known contacts on 16 November); contact follow-up 81.2% nationally on
20 November against a 95% threshold.

**Reporting rather than transmission.** The Butembo/Katwa/Musienene "greve seche" from
12 November, with the strikers ending even the minimum service around 17 November; the **Isiro
treatment-centre dry strike announced on 19 November to begin 21 November** over unpaid
August–November salaries; Tchomia (Ituri) struck from 10 to at least 20 November; a Bas-Uele
total strike that stopped a body being swabbed at the Pk25 Koteli control point on 20 November;
Tshopo's health agents halting routine services from 16 November; Mambasa community health
workers owed more than four months; the Bavamazuwa 2 control point inactive on 16 November; and
**armed access denial at Mangala/Fataki (Djugu), where a WHO-led team sheltered in a hospital
maternity ward from 21–22 November and was evacuated to Bunia on the evening of 23 November**
amid army–CRP clashes. Against all of it, the health minister announced direct payment of
response workers and payroll digitisation on 16 November, and mining-sector actors handed over
US$1.1 million on 17 November — but no settlement is reported, and Africa CDC said on
18 November that less than half of the US$2.9 billion pledged has been released.

---

## 4. Deliverable 3.1 — Numbers

`forecasts/all/numbers/2026-11-24_full.csv` — 16 rows. Produced by `_model.py`, 400 000 paths
over the 30 days 2026-11-21 → 2026-12-20, seed 20261124.

### 4.1 Trend: a BMA on the series, then a **mixture** with two external anchors

`_frame.py` fits, for each look-back window W ∈ {14, 21, 28, 35, 42, 56, 70} days, a
negative-binomial log-linear model on the **interval** increments, E[y] = exp(a + b·t)·E, where
E is the window's day-of-week exposure — so the 2026-10-07/08 nulls and the missing 2026-11-02
row enter as longer intervals and are never interpolated. Day-of-week factors come from 1-day
increments since 2026-08-06, shrunk 70% toward 1 (cases: Mon 0.994, Tue 1.001, Wed 1.025,
Thu 0.981, Fri 1.002, Sat 1.002, Sun 0.996). The 2026-07-22 reconciliation (+369 cases,
+236 deaths in one day) is excluded from every window. Estimated NB dispersion on the last
56 days: **k_cases 26.4, k_deaths 55.7**.

Each slope is shrunk toward flat by a normal–normal update at `GROWTH_PRIOR_SD_WK = 0.055`, and
the windows are weighted half equally, half by a softmax of each fit's log-likelihood
**evaluated on one common set** (the increments of the last 21 days), so a short window is not
rewarded for having fewer points to explain:

| window | raw %/wk | se %/wk | weight | shrunk %/wk | intercept /day |
|---|---|---|---|---|---|
| 14 d | −0.09 | 10.76 | 0.151 | −0.02 | 63.02 |
| 21 d | −1.01 | 6.07 | 0.154 | −0.46 | 62.99 |
| 28 d | −6.20 | 3.78 | 0.126 | −4.25 | 58.84 |
| 35 d | −3.07 | 2.69 | 0.147 | −2.48 | 61.78 |
| 42 d | −2.75 | 2.05 | 0.148 | −2.42 | 62.12 |
| 56 d | −0.98 | 1.35 | 0.142 | −0.93 | 64.88 |
| 70 d | +0.05 | 0.96 | 0.132 | +0.05 | 66.66 |

Weighted mean of the shrunk slopes: **BMA = −1.471 %/week** (posterior log sd 0.0337/wk,
inflated ×1.30 to **0.0438** in the simulation).

That BMA is then **mixed** (not linearly blended) with two anchors. On each path one source is
drawn:

| source | weight | centre | sd | why |
|---|---|---|---|---|
| BMA on the in-repo series | **0.65** | −1.471 %/wk | 0.0438 /wk | the reported series is the forecast target |
| epiforecasts BVDOutbreakSize latest growth rate (data to 2026-11-18) | **0.20** | **+0.35 %/wk** (+0.0005/day, centre of its 60% CrI −0.010…+0.011/day) | **0.070 /wk**, trimmed from its 90% CrI (−0.021…+0.024/day) because it is fitted to the same series | an independent nowcast inside the cutoff, jointly fitting suspected cases, deaths, confirmed cases and exportations |
| flat anchor | **0.15** | 0 %/wk | 0.040 /wk | the series has oscillated about a plateau for nine weeks and every round that trusted a short slope was punished (§2.2) |

A mixture rather than a blend: the three disagree by 1.8 points a week, and a blend would report
a *narrower* band than the widest of them. Mixture mean **−0.889 %/wk**.

Two named, evidence-tied, one-sided effects are added on top:

| effect | probability | size | evidence |
|---|---|---|---|
| `CONTROL_EFFECT` | **0.50** | **−1.4 %/wk** | 20 of 68 zones out of epidemic status (19 Nov); Mongbwalu, Nyankunde, Nizi, Rwampara, Butembo controlled and Bunia halved; North Kivu new-sample positivity 2.7–4%; national weekly positivity 12.4 → 11.2 → 10.7% on rising throughput; Katwa 15 → 2–3/day |
| `RESURGENCE_EFFECT` | **0.42** | **+1.4 %/wk** | Mandima 26.7% positivity, 627 cases / 445 deaths, saturated beds; Beni rising and the highest external zone forecast (≈ 92 for the week to 25 Nov); 7 of 17 Mambasa facilities closed and Lwemba suspended; Watsa and Nord-Ubangi new; >1 000 contacts lost at Cantine-Aloya; attacks on health care rising since late October; the new Djugu conflict |

Their means nearly cancel (−0.70 + 0.59 = −0.11 %/wk) and they widen the distribution, which is
the intended behaviour: the evidence genuinely points both ways, and `CONTROL_EFFECT` is given
the larger probability for the first time because the testing-side evidence (§3.2) now favours
it.

**Central weekly growth of reported confirmed cases: g = −1.000 %/week.**
Rt proxy at the published generation time (gamma, mean 15.3 d):
**Rt ≈ 0.978** centrally, 0.958 at the 3-week slope, 0.873 at the 4-week slope and 1.006 at the
10-week slope. Implied halving time ≈ 69 weeks — a plateau with a slight downward tilt, not a
decline.

### 4.2 Level

```
L0 = 0.40 × BMA intercept (62.917) + 0.35 × 7-day rate (63.702) + 0.25 × 14-day rate (63.131)
   = 25.167 + 22.296 + 15.783 = 63.245 cases per day-of-week-neutral day
   = 442.7 confirmed cases/week
```
against 446 observed in the week to the anchor. Multiplicative uncertainty
`LEVEL_LOG_SD = 0.055`; the three estimators span 62.92–63.70/day (1.2%), but the 21- and
28-day rates sit at 64.18 and 67.34, so the sd is held rather than cut. No calibration level
shift is applied.

### 4.3 Simulation

Per path: a growth draw from the §4.1 mixture; a daily growth random walk
(`GROWTH_RW_SD_DAY = 0.0075`); a one-off regime step somewhere in the window
(`P_REGIME_STEP = 0.33`, sd 7.5 %/wk); a shared daily reporting-activity multiplier
(`SHARED_DAY_LOG_SD = 0.055`) applied to both metrics, which reproduces their observed same-day
co-movement on the SitRep; an ascertainment drift (`ASCERT_DRIFT_MEAN_DAY = 0`, sd
**0.0024/day** — **stable ascertainment assumed**, ±1.7 %/wk at 1 sd, widened from 0.0020
because this round's two-sided evidence is wider); day-of-week factors; negative-binomial
observation noise. Window day counts asserted as **[9, 7, 7, 7]**, exposures **[9.000, 7.001,
7.001, 7.001]** (cases) and **[9.012, 7.001, 7.001, 7.001]** (deaths).

### 4.4 Deaths = cases × a mean-reverting death:case ratio

On the 13 anchor-aligned weeks the weekly death:case ratio has run
0.526, 0.471, 0.513, 0.477, 0.469, 0.503, 0.498, 0.441, 0.579, 0.474, 0.526, 0.525, **0.545**,
with a flat geometric mean of 0.5024 and log sd 0.0737 — about what counting noise on ~450 cases
and ~240 deaths a week already produces. So λ_D(d) = λ_C(d)·ρ(d) with log ρ an
Ornstein–Uhlenbeck path:

```
log ρ(d) = log ρ̄ + (log ρ₀ − log ρ̄)·exp(−φ·d/7) + δ·d/7
ρ₀ = 0.5443   (0.40 × BMA ratio 0.5496 + 0.35 × 7-day ratio 0.5449 + 0.25 × 14-day 0.5351, in logs)
ρ̄ = 0.5083    EWMA geometric mean of the 13 weekly ratios, half-life 6 weeks; drawn with sd 0.035
φ  ~ U(0.35, 1.60) per week
δ  ~ N(0, 0.015) per week        (RHO_DRIFT_MEAN = 0)
```

`ρ̄` is the one change here. The flat 13-week mean (0.5024) sits below eight of the last nine
weekly ratios; the 6-week-half-life EWMA (0.5083) keeps the reversion without asserting a target
the recent data do not support. ρ₀ still sits **above** ρ̄ (0.5443 vs 0.5083), so the transient
is mildly downward: −6.6% in the ratio, about half of it inside the first week at the mean
reversion rate. The anchor week's 243 deaths are 8.4% above the flat-mean expectation
446 × 0.5024 = 224.1, which is 1.26 Poisson sd — high, but noise, not a severity change; set
against ρ̄ = 0.5083 it is 7.2% above, 1.08 sd. Median reported death:case by horizon:
**0.531, 0.518, 0.515, 0.513**.

### 4.5 Reporting-layer events priced into the window

| event | probability | size | where |
|---|---|---|---|
| **`DISRUPT`** — strike + armed-access notification suppression | **0.65** | **6.0 ± 3.5%** of notifications (clipped 0–18%) | week `+1` |
| … persisting into `+2` | **0.60** | the same loss | week `+2` |
| … catch-up when it ends | **0.45** of what was lost, weights (0.45, 0.35, 0.20) over the following windows, weight past `+4` dropped | | `+2…+4` |
| backlog / reconciliation release (both metrics) | **0.18** | +10 ± 5% | any one week |
| **Ituri mortality harmonisation step (deaths only)** | **0.11** | **+314 × lognormal(0, 0.30)**, one week, arrival weights (0.30, 0.27, 0.23, 0.20) | any one week |

`DISRUPT` is **forward-looking** and its evidence is dated inside the cutoff and inside the `+1`
window itself: the Butembo/Katwa/Musienene dry strike from 12 November with the minimum service
withdrawn around 17 November; the **Isiro treatment-centre dry strike announced 19 November to
begin Saturday 21 November** (the second day of the `+1` window); Tchomia struck 10–20 November;
Bas-Uele's total strike blocking a post-mortem swab on 20 November; Tshopo's health agents from
16 November with contact follow-up at 75.3%; Mambasa community health workers owed four months;
and the **Mangala/Fataki access denial of 21–23 November**, in the four days of `+1` that are
already past at the cutoff but for which no data exist. A bottom-up check on the 6% central
loss: Butembo + Katwa + Musienene are ~9% of North Kivu's zone-attributed cases (≈3.6% of
national), Mangala ≈ 7.6% of national for part of a week, Mambasa's closures ≈ 5.6% partially,
Haut-Uélé ≈ 3.5% and Bas-Uele/Tshopo ≈ 1.4% — a plausible central loss of 4–7%. Persistence is
0.60 because no settlement is reported and the minister's 16 November payment announcement was
followed by *new* strikes. Catch-up is 0.45, not 1.0, because what is lost is case *finding*,
only partly recoverable: an unvisited contact may surface later as a community case or a swabbed
community death, but some never do — and that part belongs in §7, not §8.
Mean weekly reporting multiplier: **0.965, 0.984, 1.017, 1.013** (four-window mean 0.995).

**The harmonisation step, cut 0.12 → 0.11.** INSP SitRep N°169 (data of 30 October) published a
national cumulative of 5 372 confirmed deaths after a harmonisation covering 97% of Ituri's
health zones that raised the province from 3 436 to 3 750 (+314); N°170 reverted, and the
SitReps since — now through data of 20 November — have been published on the un-harmonised
basis, which the in-repo series follows. A Bayesian update of 0.12 against its own first-week
arrival weight gives 0.12 × 0.70 ÷ (1 − 0.12 × 0.30) = 0.087. Against that, Contagion Live
(to 22 November) reports suspected cases and deaths **temporarily excluded from official counts
pending data standardisation, so totals are expected to change**, and the repository's own
`national_cumulative_suspected_cases` column has been blank since early August; several outlets
carried incompatible national tolls through 23 November. The two updates are opposed; **0.11**
splits them. Realised arrival probabilities: P(step by `+k`) = 0.033, 0.062, 0.088, **0.109**.

### 4.6 Intervention effects: assessed, not assumed

* **Non-pharmaceutical — included, inside `CONTROL_EFFECT`.** A transmission change reaches the
  *reported* confirmed series after about one generation interval (15.3 d) plus the
  onset-to-report delay (median mean 9.9 d, §8), i.e. ~25 days, so the North Kivu package in
  force since 19 October and the ring/burial work of early November are already inside the
  fitted trend and are not double-counted. What is still ahead is the zone-level closure the
  response describes (20 of 68 zones out of epidemic status on 19 November), which is what
  `CONTROL_EFFECT` prices at 0.50 × 1.4 %/wk. The countervailing non-pharmaceutical facts — the
  Mambasa closures, the Lwemba shutdown, the Djugu access denial — are priced in
  `RESURGENCE_EFFECT` and `DISRUPT`.
* **Pharmaceutical — assessed and set to ZERO** (`PHARMA_GROWTH_EFFECT_WK = 0.0`). No vaccine or
  therapeutic is approved against Bundibugyo virus; Ervebo is licensed against *Zaire
  ebolavirus* and its use here is frontline/compassionate and research. Coverage is small and
  supply-constrained: the Bunia + Mongbwalu frontline campaign reached a cumulative **443 people
  by 17 November** (+38 at Bunia on 18 November), Ituri was under a pre-stock-out alert on
  vaccines on 17–18 November, and WHO recorded a national cumulative of 8 497 vaccinated
  across 15 health zones in five provinces as of 4 October 2026. The TUMAINI/MATUMAINI ring trial of BDBV candidates launched
  at Bunia on 23 October, two further BDBV-specific candidates were recommended for addition on
  4 November, and a second BDBV vaccine Phase 1 trial was authorised by Health Canada — none can
  produce an efficacy signal inside four weeks. Against any benefit, vaccine misinformation is
  reported circulating in Bunia and parents withdrew children from a school session on
  23 November believing a vaccination was planned. A zero mean is the honest call; the
  sensitivity table prices a −2 %/wk pharmaceutical effect at −7.5% on the `+4` median, well
  inside the published band.

### 4.7 Ascertainment inside the window

The Numbers forecast **reported** counts, so ascertainment enters only as drift:
`ASCERT_DRIFT_MEAN_DAY = 0.0` — **stable ascertainment assumed** — with sd 0.0024/day, a
symmetric ±1.7 %/wk band at 1 sd. Up: 30 laboratories with >5 000 samples/day of capacity and
27 reporting daily, new laboratories planned at Yakoma and Pawa, Ituri at 15/15 operational with
none in progress, safe-burial completion 90.4% with refusals down from 151 to 52, community
burial teams launched at Beni and trained at Makiso-Kisangani. Down: Haut-Uélé at 3/13
laboratories and no alert data on 17 November; Bas-Uele with 7 of 19 samples non-conforming, an
overheating laboratory and no cold chain; Nord-Ubangi needing a second platform; contact
follow-up at 81.2% and two thirds of Ituri's confirmations outside the contact lists; **0% of
suspected cases detected at the crossings transferred to care in five provinces on 19 November**
and no intercepted body swabbed outside Ituri and Bas-Uele.

### 4.8 Result (medians; all nineteen quantiles are in the CSV)

| metric | type | `+1` (9 d, 11-29) | `+2` (12-06) | `+3` (12-13) | `+4` (12-20) |
|---|---|---|---|---|---|
| cases | new | **544** [90%: 449–656] | **426** [328–551] | **435** [314–604] | **429** [284–652] |
| cases | cumulative | **12 306** [12 211–12 418] | **12 734** [12 566–12 934] | **13 171** [12 911–13 502] | **13 602** [13 217–14 125] |
| deaths | new | **289** [238–364] | **221** [168–303] | **225** [159–334] | **221** [143–362] |
| deaths | cumulative | **6 064** [6 013–6 139] | **6 288** [6 196–6 517] | **6 518** [6 371–6 823] | **6 748** [6 528–7 131] |

As weekly-equivalent rates (dividing the 9-day `+1` window by its exposure of 9.000 for cases
and 9.012 for deaths, then ×7): cases **423, 426, 435, 429** per week against `W_now` = 442.7 and
the anchor week's 446; deaths **224, 221, 225, 221** against `W_now` = 241.0 and 243. The small
non-monotonicity at `+3` is the `DISRUPT` catch-up arriving: the mean reporting multiplier peaks
at 1.017 in that window. The decline is far gentler than the 4-week slope (−6.0 %/wk) because the
BMA pools seven windows and shrinks each toward flat, because the epiforecasts anchor is flat
rather than negative, and because three of the last four weeks were flat.

**Interval width.** The 90% width of `new` cases, as a share of the median, goes
**0.38 → 0.52 → 0.67 → 0.86**; for deaths **0.44 → 0.61 → 0.78 → 0.99**. Four things widen it
with horizon: trend uncertainty compounds linearly in log space; the growth random walk
accumulates as √days; the one-off regime step has more room to act; and the harmonisation step's
arrival probability rises from 0.033 to 0.109. The negative-binomial observation noise is the
only component that does *not* grow, and the `+1` window is additionally narrowest in relative
terms because it is 9 days rather than 7, so observation noise averages over more days. Deaths
are wider than cases at every horizon by the death:case ratio's own drift (sd 1.5 %/wk) plus the
harmonisation tail — visible as the 2026-12-06 deaths cumulative hi90 of 6 517 against hi80
6 396, a 121-death step that is the ~6% branch in which the +314 lands by `+2`.

**Joint distribution, not added quantiles.** `new` and `cumulative` come from the same paths: on
every path cumulative = anchor + Σ new. At `+1` that makes each cumulative quantile exactly
anchor + the `new` quantile (verified at all 19 levels for both metrics in `_validate.py`:
cases lo90 12 211 = 11 762 + 449, hi90 12 418 = 11 762 + 656; deaths lo90 6 013 = 5 775 + 238,
hi90 6 139 = 5 775 + 364). At `+2…+4` it does not, and the cases cumulative `+2` hi90 of 12 934
is correctly *less* than 12 418 + 551 = 12 969, because the paths that deliver a high `+1` are
not the paths that deliver a high `+2`. Cumulative quantiles are ≥ the anchor and non-decreasing
across horizons at every level.

### 4.9 Independent benchmarks (`_sensitivity.py` → `_sensitivity.json`)

For the week ending **2026-12-20** (`+4`):

| benchmark | cases | deaths |
|---|---|---|
| last week persists | 446 | 243 |
| mean of the last three weeks | 449.3 | 239.0 |
| 3-week trend extrapolated | 409.7 | 240.9 |
| 4-week trend extrapolated | 341.9 | 222.7 |
| 5-week trend extrapolated | 397.0 | 214.5 |
| 6-week trend extrapolated | 400.3 | 242.5 |
| 8-week trend extrapolated | 433.5 | 250.4 |
| 10-week trend extrapolated | 451.5 | 261.3 |
| 13-week trend extrapolated | 424.0 | 237.2 |
| epiforecasts R = 1.01 (60% CrI centre, data to 2026-11-18) | 454.8 | 247.8 |
| epiforecasts growth rate +0.0005/day | 452.7 | 246.7 |
| epiforecasts R low 0.74 / high 1.35 | 247.1 / 803.3 | 134.6 / 437.7 |
| **this forecast (median)** | **429** | **221** |
| **this forecast (90% band)** | **284–652** | **143–362** |

The median is bracketed from both sides: above the 3-, 4-, 5- and 6-week trend extrapolations,
below persistence, the three-week mean, the 8-, 10- and 13-week trends and both epiforecasts
central benchmarks. **The one tension left, stated rather than hidden**: the epiforecasts latest-R
*extremes* (0.74 and 1.35), compounded over 4.29 weeks, give 247 and 803 against my band of
284–652 — both outside it. That is by construction: I trim that anchor's sd from the ±0.1375/wk
its 90% CrI implies to 0.070/wk, because it is fitted to the same reported series and its own
page reports failing convergence checks (worst R-hat 1.12 against a 1.05 threshold, lowest bulk
ESS 17 against 100, and a worse exports fit). A reader who prefers the untrimmed interval should
widen my band by roughly a third at `+4`.

### 4.10 Sensitivity (one judgment call at a time, 400 000 paths each)

Deviation of the **`+4` new** median; the `BASE2` re-run reproduces BASE exactly.

| variant | cases | deaths |
|---|---|---|
| BMA only (no external anchors) | −1.9% | −2.3% |
| no epiforecasts anchor | −0.9% | −0.9% |
| epiforecasts weight doubled (0.40) | +0.9% | +0.9% |
| **post-block calibration applied (−0.101/wk)** | **−32.2%** | **−32.1%** |
| growth se inflate 1.0 / 1.6 | −0.2% / +0.2% | −0.5% / 0.0% |
| level all on the 7-day rate / all on the BMA intercept | +0.7% / −0.5% | +0.5% / −0.5% |
| **no control effect / control certain at 3 %/wk** | **+2.8% / −8.4%** | **+2.7% / −8.6%** |
| **no resurgence / resurgence certain at 3 %/wk** | **−2.3% / +9.8%** | **−2.3% / +9.5%** |
| no disruption / disruption certain and twice as deep | −0.9% / +1.9% | −0.9% / +1.8% |
| no backlog / backlog twice as likely | −0.5% / +0.5% | −0.5% / +0.5% |
| no harmonisation / at 0.18 / certain | 0.0% | −0.9% / +0.5% / **+7.7%** |
| death:case drift ±2 %/wk | 0.0% | **+8.1% / −7.7%** |
| `ρ̄` = flat 13-week mean / 3-week half-life / no reversion | 0.0% | −1.4% / +0.9% / **+6.3%** |
| no regime step | 0.0% | 0.0% |
| ascertainment drift sd doubled | 0.0% | 0.0% |
| pharmaceutical effect −2 %/wk | −7.5% | −7.7% |

The two largest levers on the centre are the near-symmetric pair `CONTROL_EFFECT` /
`RESURGENCE_EFFECT`, which is the right place for this round's uncertainty to sit: the evidence
for each is named and dated and roughly balanced. The harmonisation step, the death:case drift
and the choice of `ρ̄` are deaths-only; note that the `ρ̄` choice moves the `+4` deaths median by
only 1.4% against the flat mean but by 6.3% against no reversion at all, which is why the
estimator is stated explicitly rather than left implicit.

---

## 5. Deliverable 3.2 — Turning points

`forecasts/all/turning_points/2026-11-24_full.csv` — 40 rows. **The probabilities come from the
same 400 000 paths as §4.8, classified individually; the median is never classified on its own.**

### 5.1 Current dynamics, on **new** counts only (never cumulative)

* **New confirmed cases.** Weekly: 461 → 538 → 464 → 438 → **446**. Three-week log slope
  **−1.96 %/wk**, four-week −6.01, five-week −2.68, eight-week −0.66, ten-week **+0.29**. The 7-
  and 14-day day-of-week-neutral rates are 63.70 and 63.13/day against 67.34 over 28 days: the
  short rate has stopped falling. **Doubling/halving:** at the central −1.000 %/wk the implied
  halving time is 69 weeks; at the 3-week slope 35 weeks; the 10-week slope implies slow growth.
  **Rt proxy** at Tg = 15.3 d: **0.978** centrally, 0.958 (3-week), 0.873 (4-week), 1.006
  (10-week); the external case-based nowcast puts latest R at 0.86–1.16 (60% CrI) and the
  genome-based estimate at 0.86 for 15 Jun – 27 Sep (0.70 after 1 August). Realised five-week log
  sd **U_cases = 0.0813**.
* **New confirmed deaths.** Weekly: 267 → 255 → 244 → 230 → **243**. Three-week slope
  **−0.21 %/wk**, four-week −2.02, eight-week +0.70, ten-week +1.71. The last week is up 5.7% on
  the one before; 243 is 7.2% above the ratio expectation 446 × 0.5083 = 226.7, which is 1.08
  Poisson sd — the ratio's own noise, not a severity change. The week's ratio, 0.545, is the
  highest of the 13. Realised five-week log sd **U_deaths = 0.0560** — this round deaths are
  *less* volatile than cases, the reverse of last round.

The one-line read: **cases are on a plateau with a slight downward tilt, now corroborated from
the testing side; deaths are the same signal carried through a ratio that is currently running
above its own recent mean.**

### 5.2 How the probabilities come out of the Numbers distribution

For each path and horizon k the window count is converted to a day-of-week-neutral weekly rate
(so the 9-day `+1` window is comparable with a 7-day week) and the **net** log change at the
endpoint is `r = log(rate_k / W_now)`, with `W_now` = L0 × 7 = **442.7/wk** for cases and
`W_now` × ρ₀ = **241.0/wk** for deaths. The current regime extrapolates as

```
cases   μ_k = g × centre_k ,                            g = log(1 − 0.01000) = −0.010051 /wk
deaths  μ_k = g × centre_k + [log ρ(centre_k) − log ρ₀]
centre_k = weeks from the centre of the anchor week (2026-11-17) to the centre of window k
         = 1.143, 2.286, 3.286, 4.286
```

giving **μ_cases = −0.0115, −0.0230, −0.0330, −0.0431**. The deaths offset is the death:case
ratio's reversion from ρ₀ = 0.5443 to ρ̄ = 0.5083 at the mean OU rate φ̄ = 0.975/wk, which is a
property of the deaths series itself (ρ̄ is estimated from 13 weeks of it), so a deaths curve that
falls by that much relative to cases is the current regime *continuing*, not a turning point. The
offsets are −0.0460, −0.0611, −0.0657, −0.0674, giving
**μ_deaths = −0.0575, −0.0841, −0.0987, −0.1105**.

Classification, mutually exclusive and exhaustive by construction:

```
continued_trend : |r − μ_k| ≤ b_k
reacceleration  : not continued AND r > μ_k + b_k AND r > +θ_k
peak_decline    : not continued AND r < μ_k − b_k AND r < −θ_k
plateau         : everything else (including up-then-down paths, since r is the endpoint)
b_k = max(0.105 + 0.022k, 0.90·U)     θ_k = max(0.115 + 0.027k, 0.90·U)
```

The U floor binds for neither metric (0.90 × 0.0813 = 0.073 and 0.90 × 0.0560 = 0.050, both below
b₁ = 0.127). Rounding to 2 dp is repaired on the largest change bin so that
`plateau + peak_decline + reacceleration = any_substantial_change` and
`continued_trend = 1 − any_substantial_change` hold **exactly** in the CSV.

**What the bands mean as net level changes of the weekly rate against `W_now`:**

**cases**

| horizon | `peak_decline` | `continued_trend` | `plateau` | `reacceleration` |
|---|---|---|---|---|
| +1 | below −13.2% | −12.9% … +12.2% | +12.2% … +15.3%, and the sliver −13.2% … −12.9% | above +15.3% |
| +2 | below −15.8% | −15.8% … +13.4% | +13.4% … +18.4% (lower side empty) | above +18.4% |
| +3 | below −18.5% | −18.5% … +14.8% | +14.8% … +21.7% (lower side empty) | above +21.7% |
| +4 | below −21.0% | −21.0% … +16.2% | +16.2% … +25.0% (lower side empty) | above +25.0% |

**deaths**

| horizon | `peak_decline` | `continued_trend` | `plateau` | `reacceleration` |
|---|---|---|---|---|
| +1 | below −16.8% | −16.8% … +7.2% | +7.2% … +15.3% | above +15.3% |
| +2 | below −20.8% | −20.8% … +6.7% | +6.7% … +18.4% | above +18.4% |
| +3 | below −23.6% | −23.6% … +7.5% | +7.5% … +21.7% | above +21.7% |
| +4 | below −26.2% | −26.2% … +8.6% | +8.6% … +25.0% | above +25.0% |

This is why **`plateau` is small for cases (0.04–0.08)**: when the current regime is itself nearly
flat, "net near-zero change" *is* the continuing regime and is absorbed by `continued_trend`; from
`+2` onward the lower plateau side is empty altogether (μ_k − b_k falls below −θ_k), so only the
shell between +13% and +18…+25% remains. For **deaths** the whole band sits lower (μ_d is more
negative because the ratio is reverting down), so the `plateau` shell starts at only +6.7…+8.6%
and is correspondingly wider in probability (0.07–0.13): on the deaths curve, "the fall stalls"
remains a real and distinguishable outcome.

### 5.3 Result

**Cases**

| horizon | μ_k | b_k | median rate ÷ W_now | P(rate > W_now) | continued | any | plateau | peak_decline | reacceleration |
|---|---|---|---|---|---|---|---|---|---|
| +1 | −0.012 | 0.127 | 0.956 | 0.34 | **0.71** | 0.29 | 0.04 | 0.20 | 0.05 |
| +2 | −0.023 | 0.149 | 0.962 | 0.40 | **0.66** | 0.34 | 0.05 | 0.20 | 0.09 |
| +3 | −0.033 | 0.171 | 0.982 | 0.47 | **0.62** | 0.38 | 0.07 | 0.17 | 0.14 |
| +4 | −0.043 | 0.193 | 0.969 | 0.45 | **0.57** | 0.43 | 0.08 | 0.20 | 0.15 |

**Deaths**

| horizon | μ_k | b_k | median rate ÷ W_now | P(rate > W_now) | continued | any | plateau | peak_decline | reacceleration |
|---|---|---|---|---|---|---|---|---|---|
| +1 | −0.058 | 0.127 | 0.932 | 0.27 | **0.71** | 0.29 | 0.07 | 0.16 | 0.06 |
| +2 | −0.084 | 0.149 | 0.917 | 0.30 | **0.64** | 0.36 | 0.10 | 0.18 | 0.08 |
| +3 | −0.099 | 0.171 | 0.934 | 0.36 | **0.59** | 0.41 | 0.13 | 0.17 | 0.11 |
| +4 | −0.111 | 0.193 | 0.917 | 0.36 | **0.54** | 0.46 | 0.13 | 0.20 | 0.13 |

**Reading it.** `continued_trend` — now meaning "the plateau with a slight downward tilt
persists" — erodes from 0.71 to 0.57 (cases) and 0.71 to 0.54 (deaths) as the horizon lengthens,
the ordinary decay of a point-in-time regime call. `reacceleration` **rises** across horizons
(0.05 → 0.15 for cases): when the central regime is flat rather than declining, a rebound no
longer has to overcome an established downtrend, and the longer the horizon the more room a new
focus has to show in the reported curve — the probabilistic expression of Mandima, Beni, Watsa,
Nord-Ubangi and the 1 000 lost contacts. `peak_decline` is **0.20 already at `+1`** for cases,
higher than last round's 0.14, and that is the `DISRUPT` term showing through: a `+1` week whose
notifications are suppressed ~3.5% on average (mean multiplier 0.965) pushes more paths below
μ − b. The spec defines the regimes on the **reported** series and states that reporting
artefacts can legitimately change them, so this is the intended behaviour, not a defect — but it
should be read as "a one-in-five chance the *reported* curve breaks ≥13% below the plateau at
`+1`", part of which would be the strikes and the Djugu access denial rather than transmission.
The non-monotonicity in `peak_decline` (0.20, 0.20, 0.17, 0.20) is the catch-up window at `+3`
lifting the centre back up; probabilities are not required to be monotone across horizons.

**The harmonisation counterfactual.** `_sim.json` records the deaths regimes on the 89% of paths
with no +314 step: `continued_trend` 0.73 / 0.66 / 0.60 / 0.56 and `reacceleration`
0.03 / 0.05 / 0.09 / 0.11, against the published 0.71 / 0.64 / 0.59 / 0.54 and
0.06 / 0.08 / 0.11 / 0.13. So about **0.02–0.03 of the published deaths `reacceleration` is the
reporting artefact** and the rest is epidemiological. The transmission-only read is published
alongside for a reader who wants it.

---

## 6. Deliverable 3.3 — Spillover

`forecasts/all/spread/2026-11-24_full.csv` — 80 rows (9 neighbours + `ANY_NEIGHBOUR`, each × 2
events × 4 horizons). Produced by `_spread.py`.

### 6.1 The base rate

Uganda's last confirmed case in this outbreak was **2026-06-21**
(`data/processed/uganda/numerical_data_uganda_cases.csv`, cumulative stuck at 20; its outbreak
was declared over on 2026-07-28). **No land-border neighbour has reported a confirmed BDBV case
between then and the anchor — 152 days, 21.714 weeks — while DRC ran a mean 493.4 confirmed
cases a week over that stretch** (11 762 − 1 048 over 152 days).

Two "half events" remain in the window, both importations that crossed or originated in Uganda
and that Uganda did not confirm: the Kenya index case, who transited Kampala by road on
2 October and flew out of Entebbe on 3 October; and Nigeria's index case, who travelled from
Uganda on 3 October and was confirmed in Abuja on 20 October, her source of infection still
unresolved. Nothing inside this cutoff changes the count: Kenya discharged its seventh and last
survivor on 11 November and started the 42-day countdown on 12 November with no case since
19 October, and Nigeria's 62 contacts all completed follow-up by 13 November.
**`OBS_EVENTS = 0.60`.**

```
Gamma(1.2, 9.0) prior on the weekly ANY hazard, updated with 0.60 events in 21.714 weeks
κ_raw = (1.2 + 0.60) / (9.0 + 21.714)                        = 0.05860 /week
incidence scaling = (446 / 493.4)^0.65                       = 0.9364
κ     = 1.10 × 0.05860 × 0.9364                              = 0.06037 /week
```

`KAPPA_UPLIFT` is **kept at 1.10**, because the two directions roughly offset. Up: Uganda's own
ministry stated on 19 November that **cross-border movement has increased** and moved from
screening to criminal sanction, which is an admission that the mobility driver is rising;
point-of-entry detection keeps failing (**0% of suspected cases transferred to care in North
Kivu, South Kivu, Tshopo, Haut-Uélé and Bas-Uele on 19 November**, no intercepted body swabbed
outside Ituri and Bas-Uele, and Ituri recorded its **73rd positive case at a point of control** —
a body intercepted at Mudzi Bala on 18 November, positive on 19 November); Mutwanga, Beni and
Oicha were all still active at the anchor on the busiest measured corridor; Yakoma held 12
confirmed cases in isolation on the CAR border; Watsa/Durba (the Kibali mine, with >400 supplier
businesses reported at risk) is a new focus with heavy labour mobility; and army–CRP fighting
from 22 November in Djugu adds fresh displacement in a border territory. Down: Uganda's
19 November package (gathering bans in border districts, mandatory health assessment and 21-day
quarantine for returnees, prosecution for irregular crossing); Kenya's and Nigeria's chains
closed out; CAR's preparedness level up from 42% to 68% with 64 suspected cases all negative;
Burundi and Republic of the Congo with validated national plans and funded DREF operations; and
the DRC incidence fall carried explicitly by the κ scaling (×0.936).

### 6.2 Allocation across the nine neighbours

```
λ_i ∝ pressure_i^0.65 × (movement_i × entry_restriction_i)^0.75 × detection_i × exit_leak_i ,
      normalised to κ
```

* **pressure_i** = 446 (the anchor week's national count) × a Dirichlet province share
  (concentration 120) × the share of that province's cases arising in zones adjoining neighbour
  i × a province under-ascertainment multiplier, with two floors. Province centres:
  **Ituri 0.545, North Kivu 0.395, Haut-Uélé 0.035, Tshopo 0.010, Nord-Ubangi 0.007,
  Bas-Uélé 0.004, Sud-Ubangi 0.004** — from INSP's 20 November split (Ituri 59.0%, North Kivu
  38.5% of the day's new cases) blended with the five anchor-week days on which both provinces'
  counts are published (Ituri 141, North Kivu 135 over 15, 16, 17, 19 and 20 November), and with
  the small provinces set from their laboratory lines (Haut-Uélé six positives of 30 samples on
  16 November and one of 14 on 19 November; Tshopo and Nord-Ubangi no positive on 16, 19 or
  20 November). Under-ascertainment multipliers, which convert *reported* cases into **true**
  border pressure: Ituri 1.00, North Kivu 1.15, Haut-Uélé **1.60** (3 of 13 laboratories
  functional, no alert data transmitted on 17 November, Isiro ETC struck from 21 November),
  Tshopo 1.80, Bas-Uélé **2.40** (no functional treatment centre, 48 suspects in ordinary
  facilities, overheating laboratory with no cold chain, a total strike blocking a swab),
  Nord-Ubangi 2.80, Sud-Ubangi 2.30.
  Floors: a general floor of 0.8% of the national weekly count keeps every neighbour non-zero;
  and a **province floor on weekly confirmed-case pressure from the prevalent confirmed
  caseload** — Nord-Ubangi at **11.0/week**, because INSP reports 13 confirmed cases in isolation
  there on 17 November (1 Wapinda, 12 Yakoma) with an 8.0-day average stay, i.e. ≈ 13 × 7/8
  confirmed cases a week, against the 3.1 its near-zero new confirmations would imply. The same
  check on the other provinces does not bind (Haut-Uélé's 29–36 confirmed in beds imply ≈ 25–31
  /week against 15.6 × 1.60 = 25; Ituri's and North Kivu's hospitalised-confirmed counts imply
  *less* than their reported incidence, because most confirmed deaths there are community deaths
  never admitted).
* **border shares**, from the active/silent zone register and the zone-level read of §3.3:
  Uganda {**Ituri 0.24**, **North Kivu 0.62**} — Ituri lifted slightly from 0.22 because Aru
  reported a case on 17 November and the Lake Albert corridor (Tchomia, Boga) is active though
  struck, North Kivu held at 0.62 on the Mutwanga–Beni–Oicha corridor;
  South Sudan {Ituri 0.10, **Haut-Uélé 0.34**, Bas-Uélé 0.10} — Haut-Uélé raised again because
  Watsa stayed active to the anchor and a body from Durba was intercepted at Apinaka on
  19 November; Rwanda {North Kivu 0.06}; CAR {Bas-Uélé 0.60, **Nord-Ubangi 0.85**,
  Sud-Ubangi 0.40, Haut-Uélé 0.08, Tshopo 0.05}; Republic of the Congo {Nord-Ubangi 0.15,
  Sud-Ubangi 0.40, Tshopo 0.15}; Burundi, Tanzania, Zambia, Angola: floor only.
* **movement_i** is measured only for Uganda (§1.1, ≈ 30 500 passengers/week, normalised to
  1.00); the other eight are corridor judgments (Rwanda 0.45, Burundi 0.25, South Sudan 0.22,
  Republic of the Congo 0.16, CAR 0.14, Tanzania 0.10, Zambia 0.08, Angola 0.08) and are flagged
  as unmeasured in §6.5.
* **entry_restriction_i** = **Uganda 0.70**, all others 1.00. Held at 0.70 despite the
  19 November tightening, because the measures apply at *formal* crossings while the documented
  failure mode of this outbreak is informal movement — the Kenya index case crossed Uganda by
  road undetected under screening already in place, the ministry itself says movement has
  increased, and TIME reported on 21 November that closures push travel onto informal routes.
* **detection_i** = P(an importation becomes an officially confirmed, reported case):
  Uganda 0.86, Rwanda 0.80, Burundi/Tanzania/Zambia 0.55, Republic of the Congo and CAR 0.50,
  Angola 0.45, South Sudan 0.35.
* **exit_leak_i** = P(an infected traveller leaves DRC undetected): CAR 0.95, Republic of the
  Congo 0.85, South Sudan 0.75, Burundi/Tanzania/Zambia/Angola 0.70, Uganda/Rwanda 0.55.
* The **sub-linear exponents** (0.65 on pressure, 0.75 on movement) stop four factors that all
  favour Uganda from putting ~93% of the hazard on one neighbour, which would contradict WHO's
  standing assessment that the risk to all land-border neighbours is high and the five-group
  reassessment of 17 November.

Resulting shares of κ: **Uganda 71.9%**, Rwanda 8.2%, **CAR 7.1%**, South Sudan 5.5%, Republic of
the Congo 2.6%, Burundi 2.1%, Tanzania 1.1%, Zambia 0.9%, Angola 0.7%. The ordering matches the
published WHO SEIRD study's (Uganda ≫ South Sudan > Rwanda > Burundi) except that CAR, which
that study did not include, now sits third.

The exposure window opens at the **information cutoff**, not the anchor, so `+1` carries
(9 − 4)/7 = **0.714 weeks** of hazard and `+4` carries 3.714.

### 6.3 Local transmission

```
P_local(k) = Σ_{j≤k} P(first import in week j) × P_onward,i × P(onward case confirmed within k−j weeks)
P_onward : South Sudan 0.40, CAR 0.38, Rep. Congo 0.32, Uganda 0.30, Burundi 0.27,
           Rwanda 0.26, Tanzania 0.22, Zambia 0.20, Angola 0.20
confirm-by-lag : [0.03, 0.20, 0.50, 0.72]
```

Uganda's own experience calibrates `P_onward` (5 of its 20 cases were locally acquired, i.e.
0.25 of cases from 15 importations); it is held at 0.30 because the 21-day quarantine of
returnees with a DRC travel history, now backed by prosecution, catches part of an importation
before it seeds onward cases. Kenya calibrates in both directions: eight secondary cases from
one importation and four of nine cases health workers — but all eight tested positive while
already in quarantine, so the chain stayed traceable, and Nigeria produced none at all from 62
contacts. `P_local ≤ P_imported` is enforced path-wise and again on the rounded CSV values.

### 6.4 ANY_NEIGHBOUR and the dependence assumption

The nine hazards share **one common lognormal factor** ζ ~ LN(−σ²/2, σ²) with
`SHARED_FACTOR_LOG_SD = 0.45`, applied to every neighbour's λ before the exponential. The
justification is that the nine are driven by the same unobserved things — DRC incidence and its
true-vs-reported gap, regional mobility, the regional screening posture — so they are positively
dependent, and a product of independent survivals would overstate the probability that *at least
one* neighbour sees a case. The factor is lognormal rather than a common Poisson shock because
the uncertainty it represents is multiplicative on the hazard. The result sits strictly inside
`max_i p_i ≤ ANY ≤ min(1, Σ_i p_i)`, checked on the **rounded** CSV values in `_validate.py`:

```
imported_case      max 0.030 / 0.071 / 0.110 / 0.146
                   ANY 0.042 / 0.097 / 0.149 / 0.197
                   Σ   0.044 / 0.100 / 0.155 / 0.209
local_transmission max 0.001 / 0.002 / 0.007 / 0.015
                   ANY 0.001 / 0.003 / 0.010 / 0.022
                   Σ   0.009 / 0.010 / 0.015 / 0.026
```

### 6.5 Result and the drivers I could not assess

| neighbour | imported_case +1 · +2 · +3 · +4 | local_transmission +1 · +2 · +3 · +4 |
|---|---|---|
| **Uganda** | **0.030 · 0.071 · 0.110 · 0.146** | 0.001 · 0.002 · 0.007 · 0.015 |
| Rwanda | 0.004 · 0.008 · 0.013 · 0.018 | 0.001 · 0.001 · 0.001 · 0.002 |
| **Central African Republic** | **0.003 · 0.007 · 0.012 · 0.016** | 0.001 · 0.001 · 0.001 · 0.002 |
| South Sudan | 0.002 · 0.006 · 0.009 · 0.012 | 0.001 · 0.001 · 0.001 · 0.002 |
| Republic of the Congo | 0.001 · 0.003 · 0.004 · 0.006 | 0.001 · 0.001 · 0.001 · 0.001 |
| Burundi | 0.001 · 0.002 · 0.003 · 0.005 | 0.001 · 0.001 · 0.001 · 0.001 |
| Tanzania | 0.001 · 0.001 · 0.002 · 0.002 | 0.001 · 0.001 · 0.001 · 0.001 |
| Zambia | 0.001 · 0.001 · 0.001 · 0.002 | 0.001 · 0.001 · 0.001 · 0.001 |
| Angola | 0.001 · 0.001 · 0.001 · 0.002 | 0.001 · 0.001 · 0.001 · 0.001 |
| **ANY_NEIGHBOUR** | **0.042 · 0.097 · 0.149 · 0.197** | **0.001 · 0.003 · 0.010 · 0.022** |

No probability is written below 0.001: impossibility is never asserted. Every figure except
CAR's is at or below the previous round's — ANY_NEIGHBOUR imported goes 0.044 → **0.042** at `+1`
and 0.204 → **0.197** at `+4`, Uganda 0.032 → **0.030** and 0.151 → **0.146** — driven by the
extra event-free week (κ_raw 0.0603 → 0.0586) and the incidence scaling (×0.936), which together
cut κ from 0.0629 to 0.0604/week; Uganda's share of κ is essentially unchanged (71.6% → 71.9%),
so its fall is the fall in κ itself. **CAR rises** (0.014 → 0.016 at `+4`), the
one neighbour that does, because of the Nord-Ubangi prevalent-caseload floor (§6.2).

**Drivers I could not assess.** (i) Cross-border passenger volumes for the eight neighbours other
than Uganda — the repository's only measured table is DRC→Uganda, so those eight movement weights
are judgments; (ii) informal and river crossings generally, and the Ubangi crossings facing CAR
and Republic of the Congo in particular, where Nord-Ubangi's and Sud-Ubangi's traffic is
unquantified even though the Republic of the Congo's own DREF names the Betou/Dongou/Impfondo
river routes as its trigger; (iii) each neighbour's *current* screening and laboratory readiness
as a coverage rate — CAR's "68% preparedness" is the only quantified readiness figure and its
components are not published; (iv) how much of Uganda's formal-crossing restriction, now
criminalised, is displaced into informal crossings rather than suppressed — the single biggest
uncertainty in the 0.70 entry factor, and the one its own ministry's statement that movement has
increased bears directly on; (v) the incubation state of any traveller already across a border at
the cutoff; (vi) whether Nigeria's index case was infected in Uganda or in DRC, which is why that
event counts as a fraction; (vii) the epidemiological consequence of displacement from the new
Djugu fighting of 22–23 November, which is inside the cutoff but has no quantified flow; and
(viii) the reverse-direction implication of the 1 003-person UNHCR repatriation from Burundi into
South Kivu on 12 November, through a province whose point-of-entry completeness is 56% with no
isolation arrangement at its crossings.

---

## 7. Deliverable 3.4 — Underreporting (present-state nowcast at the anchor 2026-11-20)

`forecasts/all/underreporting/2026-11-24_full.csv` — 6 rows. The quantity is the share of true
cases (by symptom onset) and true deaths (by date of death) **up to 2026-11-20** that is
**never** reported as confirmed. Reports still pending are not underreporting; they are §8.

### 7.1 Deaths: community-death arithmetic

```
r_D = f_f · q_f + (1 − f_f) · q_c
```

* `f_f` = share of **true** deaths occurring in care, **N(0.190, 0.045)** truncated [0.08, 0.34].
  The *reported* facility share was **94 of 243 (38.7%)** over the anchor week by INSP's daily
  split, and WHO's week 46 figures give 97 of 239 (40.6%), with deaths in treatment facilities
  rising from 79 to 97 while community deaths fell from 149 to 142. The *true* facility share
  must still sit well below the reported one, because facility deaths are nearly all confirmed
  and community deaths are not.
* `q_f` = P(a death in care is reported as a confirmed death), N(0.930, 0.040).
* `q_c` = P(a community death becomes a confirmed death — alert raised **and** body swabbed
  **and** result returned), **N(0.390, 0.150)** truncated [0.10, 0.90], held at last round's
  value. The week's record pulls both ways: nationally, safe-burial completion was **1 226 of
  1 356 requests (90.4%)** in week 46 with refusals down from 151 to 52 (Ituri 94.6%, North Kivu
  88.1%, Haut-Uélé 87.5%, Tshopo 62.2%, **Bas-Uele 0 of 6**); but Ituri swabbed 64 of 85 bodies
  on 15 November with **21 failures (24.7%)**, 85 of 107 on 16 November, 69 of 94 on 17 November
  and only **11 bodies on 18 November against 88 completed burials**; Nord-Ubangi carried out a
  burial with no swab on 16 November and on 19 November could perform neither of its two death
  alerts (community resistance at Wapinda, mobility at Yakoma), swabbing one body; and a
  Bas-Uele total strike stopped a body being swabbed at Pk25 Koteli on 20 November.
* The draws are re-weighted by a Gaussian likelihood on the **observed community share of
  reported deaths**, centred **0.605** with sd **0.060**. The datum is the average of INSP's own
  daily split over the anchor week — 14/36, 18/25, 20/39, 34/48, 24/37, 22/37, 17/23 =
  **149 of 243 (0.613)** — and WHO's week-46 weekly figure of **0.594**, the lowest weekly share
  since 17–23 August. The sd is held at 0.060 because the public statements still diverge — Africa CDC's own daily
  figures run 65.2% (10 November) and 71% (17 November) while WHO's Dr Otim was reported on
  31 October saying about **one third** of recorded deaths occurred outside treatment centres
  before testing — and because the daily split itself swings 0.389–0.739 across the anchor week
  (14/36, 18/25, 20/39, 34/48, 24/37, 22/37, 17/23).

Weighted posterior medians: f_f **0.196**, q_c **0.363**, q_f **0.930**, modelled community share
of reported deaths **0.614** (against the 0.605 datum). **`reporting_rate` for deaths lands at
0.475**, against 0.466 last round; the small rise is the community share stabilising (0.643 →
0.596 → 0.605) rather than continuing to fall. Effective sample size of the weighted posterior:
175 295 of 400 000.

### 7.2 Cases: CFR triangulation, then the direct statements

```
r_C = r_D × CFR_true / CFR_reported
```

* `CFR_reported` is the **eventual** reported CFR among reported cases, approximated as
  deaths(anchor) ÷ cases(anchor − L) with L ~ U{8,…,16} days. The crude same-day ratio
  5 775 ÷ 11 762 = **0.4910** understates it (deaths are still pending among recent cases); the
  resolved-case ratio 5 775 ÷ (5 775 + 3 240) = **0.6406** overstates it (recoveries are reported
  late). The lag grid runs **0.5132 (L = 8) to 0.5377 (L = 16)**, median **0.5255**.
* `CFR_true` is the true **population** case fatality, N(0.395, 0.072) truncated [0.25, 0.58],
  spanning the literature anchors that disagree by ~13 points: EClinicalMedicine's meta-analysed
  historical BDBV CFR of **32.8% (95% CI 25.8–40.2)** — an *ascertained* CFR, therefore an upper
  bound on a true population CFR whose denominator also holds milder infections — the BMC/CDC
  benchmark range of **25–51%**, and the modelled **infection fatality ratio 0.46**. Weighted
  posterior median **0.385**.
* Three likelihoods are then applied to `r_C` directly:
  (a) Gaussian centred **0.333**, sd 0.075 — Africa CDC's "30 to 40 percent detected" and AP's
  "only about a third";
  (b) a soft box on **[0.25, 0.50]**, softness 0.055, weight 0.60 — WHO's "two to four times";
  (c) a soft box on **[0.337, 0.687]**, softness 0.070, weight **0.45** — the epiforecasts
  BVDOutbreakSize 90% credible interval of 16 990–34 648 cumulative infections against 11 680
  laboratory-confirmed cases (data to 2026-11-18), i.e. 1.45–2.97×. It is weighted *down* for
  two stated reasons: its quantity is *infections*, which are ≥ symptomatic cases and include
  those not yet due to be reported, so it is an upper bound on the never-reported share rather
  than an estimate of it; and its own page reports failing convergence checks.
* The community-death datum and the direct statements are evidence about the **same draw**, so a
  single joint weight is applied and **both metrics are read off the same weighted posterior**.
  That keeps the two rows mutually consistent and makes r_D ÷ r_C = CFR_reported ÷ CFR_true hold
  by construction: **1.3749 against 0.5255 ÷ 0.3852 = 1.3645**, the 0.8% gap being 3-dp rounding
  of separately taken weighted quantiles.

### 7.3 Result

| metric | quantity | lo90 | lo50 | **median** | hi50 | hi90 |
|---|---|---|---|---|---|---|
| cases | reporting_rate | 0.261 | 0.309 | **0.345** | 0.384 | 0.442 |
| cases | underreporting_rate | 0.558 | 0.616 | **0.655** | 0.691 | 0.739 |
| cases | underreporting_factor | 2.26 | 2.61 | **2.90** | 3.23 | 3.83 |
| deaths | reporting_rate | 0.356 | 0.424 | **0.475** | 0.528 | 0.609 |
| deaths | underreporting_rate | 0.391 | 0.472 | **0.525** | 0.576 | 0.644 |
| deaths | underreporting_factor | 1.64 | 1.89 | **2.11** | 2.36 | 2.81 |

The three quantities are monotone transforms of **one** distribution:
`underreporting_rate = 1 − reporting_rate` and `underreporting_factor = 1 / reporting_rate`, with
the bounds swapped (the lo90 of the rate maps from the hi90 of the reporting rate). Checked at
all 19 levels in `_validate.py`.

Implied at the anchor: **≈ 34 100 true cases** against 11 762 reported, **≈ 12 200 true deaths**
against 5 775 reported, an implied true cumulative CFR of **0.357** — inside the
EClinicalMedicine 95% CI (0.258–0.402) and well below the ascertained 0.491.

**The tension with epiforecasts, now partly resolved.** Its 60% credible interval for cumulative
infections, 20 103–29 059 against 11 680 confirmed, implies a reporting rate of **0.402–0.581**;
my hi90 for cases is **0.442**, so the two distributions now genuinely overlap over
0.402–0.442 — last round they touched at a single point, because that interval was then
0.439–0.524 against my hi90 of 0.439. The overlap improved because the external interval widened
(the page's own 60% band for cumulative infections went from 18 036–26 620 to 20 103–29 059), not
because the two centres converged. I keep the lower centre because (i) its quantity is
infections, not symptomatic cases; (ii) the direct agency statements (Africa CDC, WHO, AP) all
sit at 2.5–4×; and (iii) the in-repo evidence points the same way: on 17 November North Kivu's
post-mortem positivity reached **37% (26 of 79 positives from deaths; 14 of 30 at Beni, 5 of 10 at
Mutwanga, 3 of 7 at Oicha)** against 22% among new samples from living patients, on 18 November
27% against 10.8%, and on 20 November **30% on 43 samples from deaths and 35% on 37 re-samples
against 4% on 128 new samples** — the signature of survivors going unascertained, which is exactly
what makes r_C < r_D.

### 7.4 Signals I could not assess

(i) No serological or capture–recapture study of this outbreak exists in the repository, so there
is no direct estimate of unascertained infections — the one seroprevalence item is pre-outbreak,
from different provinces, and its authors state seroreactivity on that assay is not confirmed
infection; (ii) `national_cumulative_suspected_cases` has been blank since early August and a
news report of 22 November states suspected cases and deaths are *temporarily excluded* from
official counts pending standardisation, so "suspected cases never tested" cannot be quantified
nationally; only the daily alert-investigation lines exist, and the national alert table covered
six of the eight affected provinces on 15, 16, 19 and 20 November with Haut-Uélé carried as zero
and Nord-Ubangi "not applicable"; (iii) no age/sex breakdown of deaths is published, so
differential ascertainment by group is unassessable; (iv)
`national_suspected_cases_under_investigation` is empty for the whole post-August series;
(v) care-seeking avoidance is documented qualitatively — Mambasa civil society says residents
still hide the sick and patients reach the treatment centre late, 84 rumours documented by the
IRC include "patients taken to treatment centres never return alive", Lwemba's facilities closed
under death threats — but never with a denominator; (vi) the Africa CDC statement that 80% of new
cases are detected outside health surveillance measures *detection route*, not ascertainment, and
is therefore used in §8, not here.

---

## 8. Deliverable 3.5 — Late reporting (cohort week 2026-11-16 → 2026-11-22)

`forecasts/all/future_underreporting/2026-11-24_full.csv` — 18 rows.
`current_week_ending = 2026-11-22`, the latest Sunday on or before the forecast date. The cohort
is the cases (by symptom onset) and deaths (by date of death) of those seven days **that will
eventually be reported as confirmed** — the recoverable delay only. What never arrives is §7; the
two partition the missing reports with no overlap. The cohort window extends two days past the
last observed date in the series, by design: the cohort is defined by onset/death date, not by
report date.

### 8.1 Delay model

**Cases** — a four-component gamma mixture of onset → appearance as a confirmed case:

| component | share | mean (d) | sd (d) | what it is |
|---|---|---|---|---|
| fast | **0.22 ± 0.06** | 4.5 | 2.5 | already a listed contact under follow-up |
| mid | remainder | **8.2** | 4.0 | community alert → investigation → sampling → laboratory |
| slow | **0.26 ± 0.07** | 15.0 | 8.0 | detected only at or after death, or retrospectively |
| reconciliation | 0.05 ± 0.025 | 26.0 | 14.0 | added only at a later data reconciliation |

The *fast* share is **held at 0.22**: Africa CDC's statement that 80% of new cases are detected
outside health surveillance still stands (15 November), national contact follow-up ran 81.2% on
20 November, and INSP records that only **10 of Ituri's 30 new confirmations on 16 November were
known contacts** — two thirds arising outside the contact lists, which is the direct measurement
of this component. The *mid* mean is **held at 8.2 d** rather than cut further: the laboratory
leg improved in the provinces that produce ~97% of the cases (Ituri 15/15 laboratories operational
with **none in progress** on 20 November; national capacity 30 laboratories and >5 000 samples/day
with 27 reporting daily; the daily positives still reproduce the series' increments exactly), but
it deteriorated in the new ones (Bas-Uele 26 pending with 7 of 19 non-conforming and no cold
chain; Nord-Ubangi 26 under analysis and 16 carried over, with a second platform called an
absolute necessity; Haut-Uélé 3 of 13 laboratories functional). The *slow* share is raised
0.25 → **0.26** on the Mambasa and Lwemba facility closures, the Niania centre burned, and North
Kivu's post-mortem positivity of 30–37% against 4–10.8% among new samples. Each component mean
carries a lognormal multiplier with log sd **0.25** (raised from 0.22) for the strike and
access-denial disruption now live in the reporting window.

**Deaths** — three components: fast **0.37 ± 0.08** (mean 1.5 d — the person was already a
confirmed case or died in a treatment centre), slow (mean 5.5 d — community death needing a
post-mortem swab, transport and confirmation), reconciliation 0.07 (mean 26 d). The fast share is
**held at 0.37**: deaths inside treatment centres were 94 of 243 (38.7%) of reported confirmed
deaths over the anchor week and 97 of 239 (40.6%) in WHO's week 46, essentially unchanged on last
round's 40.4%. The reconciliation share is **held** at 0.07: the Ituri +314 has still not landed,
but the mechanism is unambiguously live (the 2026-07-22 national reconciliation of +369 cases and
+236 deaths; Haut-Uélé's cumulative deaths raised by harmonisation on 2 August; North Kivu +23
deaths in a day on retrospective reclassification; and the 22 November statement that totals are
expected to change).

Within-week onsets are assumed uniform across the seven days (the curve is flat), so a case with
onset on day *j* has (6 − j) days to the cohort week end. Median mean delay: **cases 9.91 days,
deaths 5.35 days** (10.12 and 5.51 last round).

### 8.2 Result (medians; 90% intervals in brackets)

| metric | quantity | h | median |
|---|---|---|---|
| cases | unreported_this_week | 0 | **0.848** [0.765 – 0.910] |
| cases | late_report_fraction | +1 | **0.482** [0.372 – 0.565] |
| cases | late_report_fraction | +2 | 0.224 [0.136 – 0.301] |
| cases | late_report_fraction | +3 | 0.078 [0.039 – 0.133] |
| cases | late_report_fraction | +4 | 0.032 [0.012 – 0.063] |
| cases | still_unreported_fraction | +1 | **0.365** [0.228 – 0.520] |
| cases | still_unreported_fraction | +2 | 0.139 [0.063 – 0.252] |
| cases | still_unreported_fraction | +3 | 0.058 [0.020 – 0.133] |
| cases | still_unreported_fraction | +4 | **0.026** [0.007 – 0.072] |
| deaths | unreported_this_week | 0 | **0.555** [0.451 – 0.662] |
| deaths | late_report_fraction | +1 | **0.422** [0.358 – 0.480] |
| deaths | late_report_fraction | +2 | 0.072 [0.026 – 0.148] |
| deaths | late_report_fraction | +3 | 0.021 [0.008 – 0.047] |
| deaths | late_report_fraction | +4 | 0.012 [0.004 – 0.022] |
| deaths | still_unreported_fraction | +1 | **0.127** [0.059 – 0.237] |
| deaths | still_unreported_fraction | +2 | 0.055 [0.019 – 0.103] |
| deaths | still_unreported_fraction | +3 | 0.031 [0.008 – 0.068] |
| deaths | still_unreported_fraction | +4 | **0.018** [0.003 – 0.049] |

The identities `unreported_this_week = Σ late_report_+k + still_unreported_+4` and
`still_unreported_+k = unreported_this_week − Σ_{j≤k} late_report_+j` hold **exactly on every
scenario** (maximum path-wise residual 4.4 × 10⁻¹⁶, printed by `_underreporting.py`). Quantiles
are then taken of the scenarios, so at the median level the first identity is off by **+0.007
(cases)** and **+0.009 (deaths)** — expected, and reported rather than papered over. At every
quantile level `still_unreported` is non-increasing in k and ≤ `unreported_this_week`; enforced
in the writer and checked in `_validate.py`.

### 8.3 Reading

Deaths backfill about twice as fast as cases (mean delay 5.35 d vs 9.91 d) and start from a much
lower right-truncation (0.555 vs 0.848), because a large share of deaths belong to people who
were already confirmed cases or who died inside a treatment centre, whereas a case must first be
found. By `+4`, **97.4% of the cases that will *ever* be reported and 98.2% of such deaths have
arrived** — a share of the *eventually reported* cohort, not of the true cohort (§9.3). Against
last round, cases are marginally faster at the week end (0.848 vs 0.859 unreported) on the
laboratory improvement in Ituri, and deaths faster too (0.555 vs 0.575).

**Signals I could not assess.** (i) The repository contains no line list, so the delay
distribution cannot be estimated from onset-to-report pairs — it is built from the component
structure above and the operational evidence, not fitted; (ii) no reporting-delay distribution is
published for this outbreak by INSP or WHO; (iii) the reconciliation component's share rests on
three observed events plus one announced-but-unlanded standardisation; (iv) whether the
Butembo/Katwa/Musienene, Isiro, Tchomia, Bas-Uele and Tshopo stoppages will produce a *catch-up
release* or a permanent loss is genuinely unknown, and is handled in §4.5 as a 45% catch-up rather
than being pushed into the delay distribution; (v) how many of the >1 000 contacts lost at
Cantine-Aloya, and of the patients in the 11 closed Mambasa facilities, will later surface as
community cases or swabbed community deaths rather than never — the split that decides whether
those notifications belong in 3.5 or in 3.4; (vi) whether the near-doubling of the suspected-case
census in isolation (1 125 → 1 812/day) is expanded capacity, a widened case definition or a
confirmation queue; the in-repo laboratory record favours the first (§3.2), and the ±0.06 band on
the fast share plus the widened component-mean dispersion span the third.

---

## 9. Cross-deliverable coherence (Step 4)

### 9.1 Numbers ↔ turning points

They come from **one** object: the 400 000-path predictive distribution in `_model.py`. The
Numbers quantiles and the regime probabilities are computed in the same run from the same
`wc_adj` / `wd_adj` arrays; no path is classified by its median. The consistency is visible in
the published numbers: the median weekly-equivalent rate ÷ `W_now` is 0.956, 0.962, 0.982, 0.969
for cases, i.e. the median path sits comfortably inside the `continued_trend` band
(−12.9% … +12.2% at `+1`) at every horizon, and `continued_trend` is correspondingly the modal
regime (0.71 → 0.57). P(rate > `W_now`) is 0.34–0.47, the probabilistic restatement of "a plateau
with a slight downward tilt, suppressed a little at `+1` by the strikes". The same correspondence
holds for deaths (median ratio 0.932 → 0.917, P(>now) 0.27–0.36, `continued_trend` 0.71 → 0.54).

### 9.2 Numbers ↔ underreporting

The Numbers forecast **reported** counts, so ascertainment enters them only through *change* in
reporting over the window, not through its level. **I assume stable ascertainment**:
`ASCERT_DRIFT_MEAN_DAY = 0` with a symmetric ±1.7 %/wk band at 1 sd (§4.7). The nowcast in §7 is
therefore a statement about the *level* of ascertainment (cases 0.345, deaths 0.475) that is held
constant inside the four weeks, not a correction applied to the Numbers.

The **reported death-to-case relationship is kept consistent with the different ascertainment of
the two metrics**. The model's median reported death:case ratio over the window is 0.531 → 0.513,
against the 13-week geometric mean of 0.5024, the 6-week-half-life EWMA of 0.5083 and the anchor
week's 0.545. Those reported ratios are an *ascertainment-weighted* quantity: with r_C = 0.345 and
r_D = 0.475, the implied true ratio is 0.5024 × (0.345 ÷ 0.475) = **0.365** — and §7 independently
reports an implied true cumulative CFR of **0.357** on the cumulative totals, the 2% gap being the
onset-to-death lag between the two bases. Holding both reporting rates fixed is what makes the
reported ratio stable in the forecast; had I let case ascertainment improve inside the window, the
reported ratio would have had to fall faster than the OU reversion already does, and the data do
not show that.

### 9.3 Late reporting ↔ underreporting

The two partition the missing reports: §7 covers reports that never arrive, §8 the delay among
reports that do. Assuming the cohort's ascertainment matches §7, the implied share of the cohort
week's **true** cases and deaths reported by `+k` is `reporting_rate × (1 − still_unreported_+k)`:

| +k | cases | deaths |
|---|---|---|
| +1 | 0.345 × (1 − 0.365) = **0.219** | 0.475 × (1 − 0.127) = **0.414** |
| +2 | 0.345 × (1 − 0.139) = **0.297** | 0.475 × (1 − 0.055) = **0.449** |
| +3 | 0.345 × (1 − 0.058) = **0.325** | 0.475 × (1 − 0.031) = **0.460** |
| +4 | 0.345 × (1 − 0.026) = **0.336** | 0.475 × (1 − 0.018) = **0.466** |

These are plausible and internally consistent: each converges from below to its all-time reporting
rate (0.345 and 0.475) without crossing it, the convergence is faster for deaths (by `+2` the
cohort's deaths are at 95% of the long-run rate, cases at 86%), and the `+1` values are low in the
right way — a week after its own end, only about a fifth of the cohort's true cases and two fifths
of its true deaths are on the books. The deaths figure at `+1` (0.414) is close to double the
cases figure (0.219), the same 2:1 that the mean delays (5.35 d vs 9.91 d) and the truncations
(0.555 vs 0.848) express.

### 9.4 Late reporting ↔ numbers

Late reports arriving inside the horizon intervals are part of the reported counts in §4. The two
are kept consistent in three places. (i) The §8 delay distribution describes the *steady state*
that the §4 level estimate `L0` already embodies: `L0` is fitted on reported increments, which are
themselves the convolution of true onsets with that delay, so **no extra backlog is added on top**
— doing so would double-count. (ii) What §4 adds beyond the steady state is only the
**departures** from it: the `DISRUPT` suppression of 6% with 45% catch-up, the 18% backlog release
and the 11% harmonisation step, and the mean weekly reporting multiplier of 0.965, 0.984, 1.017,
1.013 is the whole of that departure. (iii) **The recent dip is read in the light of §8.** The
anchor week's last two days (43 and 39, ~33% below the 7-day mean) are the dip in question, and
§3.2 shows the laboratory leg is not the bottleneck where the cases are — Ituri had **none in
progress** on 20 November, the daily positives reproduce the increments exactly, and North Kivu's
new-sample positivity fell to 2.7–4% on high throughput. That is why §8's *mid* component mean was
held at 8.2 d rather than raised, and why §4 carries the two low days inside `L0` (a blend of the
BMA intercept with the 7- and 14-day rates) rather than adding a pending-confirmation catch-up.
`DISRUPT_CATCHUP = 0.45` matches §8's reading that what the strikes and the Djugu access denial
cost is case *finding*, of which only part is recoverable and the rest belongs in §7.

### 9.5 Spillover ↔ the rest

Same anchor (2026-11-20), same anchor-week national count (446), same hotspot read. The DRC
trajectory enters each neighbour's probability in three explicit places:

1. **Through κ.** The national incidence scaling `(446 / 493.4)^0.65 = 0.936` is taken from the
   same anchor week that sets `L0` in §4, so the 9.6% shortfall of the anchor week against the
   event-free-period mean is a 6.4% cut in the total spillover hazard. A `continued_trend` or
   `peak_decline` outcome in §5 would push κ further down over the following rounds; a
   `reacceleration` would push it up. The probabilities in §6 are conditioned on today's
   incidence, not on the forecast distribution — a deliberate simplification, since the hazard is
   dominated by the event-free base rate (22 weeks, 0.6 events) rather than by week-to-week
   incidence.
2. **Through the province split.** The same split that drives the §4 geography drives the §6
   allocation: Ituri's rise from 53.5% to 54.5% and North Kivu's rise from 35.7% to 39.5% of
   national cases both feed Uganda's pressure, while Haut-Uélé's fall from 8.1% to 3.5% is offset
   for South Sudan by Watsa staying active and by a higher under-ascertainment multiplier
   (1.40 → 1.60), and Nord-Ubangi's near-zero new confirmations are overridden for CAR by the
   prevalent-caseload floor.
3. **Through the zone-level read that §3.3 and §5.1 share.** Uganda's probability is carried
   mainly by the Mutwanga–Beni–Oicha corridor (the two largest measured crossings, Busunga 9 158
   and Mpondwe 7 326 passengers a week) plus the Bunia hub and Aru, not by Mahagi, whose last
   case is 2026-11-04. That is the same fact that makes North Kivu's curve look controlled in
   Butembo and Katwa but not in Beni — and the `peak_decline` probability of 0.20 at `+4` for
   cases is, geographically, mostly a statement about Ituri's Mandima/Mambasa axis, which is
   **not** a border axis, and partly a statement about the strikes, which are concentrated in the
   North Kivu zones already described as controlled. So a steeper national decline would not
   proportionally reduce Uganda's risk, and the spillover table is correspondingly flatter in the
   horizon than the Numbers.

Finally, §7's underreporting feeds §6 through the province under-ascertainment multipliers
(Ituri 1.00 up to Nord-Ubangi 2.80), which convert reported cases into *true* border pressure.
Their average, weighted by the province shares, is **1.11** — close to what a uniform
under-ascertainment would give from the national case reporting rate, and deliberately higher
where §7's own evidence of ascertainment failure is strongest (Haut-Uélé's 3-of-13 laboratories,
Bas-Uele's absent treatment centre, Nord-Ubangi's blocked analyses).

---

## 10. What changed this round, and why — summary

| | 2026-11-17 | **2026-11-24** | why |
|---|---|---|---|
| anchor | 11-14: 11 376 / 5 568 | **11-20: 11 762 / 5 775** | six more days of data |
| anchor-week counts | 456 / 245 | **446 / 243** | a third near-flat week |
| `+1` window | 8 days | **9 days** | the anchor is a Friday, the first Sunday is 11-29 |
| central growth, cases | −1.10 %/wk | **−1.00 %/wk** | flatter BMA (−1.47 vs −2.01) against a flatter epiforecasts anchor (+0.35 vs +1.41 %/wk) |
| Rt proxy | 0.976 | **0.978** | |
| `+4` new cases median | 433 (to 12-13) | **429 (to 12-20)**; 435 at 12-13 | +0.5% for the same week |
| `peak_decline`, cases `+1` | 0.14 | **0.20** | the strike/access `DISRUPT` term priced at 0.65 × 6% rather than 0.45 × 4% |
| `reacceleration`, cases | rising 0.06 → 0.13 | rising **0.05 → 0.15** | the same flat-regime mechanism, slightly stronger |
| `U_cases` / `U_deaths` | 0.054 / 0.101 | **0.081 / 0.056** | the 538 week entered the case window; deaths went quiet |
| ANY_NEIGHBOUR imported `+4` | 0.204 | **0.197** | one more event-free week, lower incidence |
| CAR imported `+4` | 0.014 | **0.016** | Nord-Ubangi's 13 confirmed in isolation on the CAR border |
| case reporting rate | 0.341 | **0.345** | community share stabilised; epiforecasts box widened |
| death reporting rate | 0.466 | **0.475** | community share of reported deaths 0.596 → 0.605 |
| cases `unreported_this_week` | 0.859 | **0.848** | Ituri's laboratory backlog cleared |
| deaths `unreported_this_week` | 0.575 | **0.555** | treatment-centre deaths steady at ~39–41% |

---

## 11. Self-check (`_validate.py`, run on the written CSVs)

```
969 CHECKS PASSED, 0 FAILED
```

* **Headers** exactly as specified for all five files; row counts **16 / 40 / 80 / 6 / 18**.
* **Shared frame** identical everywhere: `forecast_date` 2026-11-24, `anchor_date` 2026-11-20,
  `days_from_anchor` 9/16/23/30, `horizon_date` 2026-11-29, 2026-12-06, 2026-12-13, 2026-12-20;
  `current_week_ending` 2026-11-22 and `horizon_week_ending` = `horizon_date` at the same `+k`.
* **Interval ordering** `lo90 ≤ lo80 ≤ … ≤ median ≤ … ≤ hi90` on every row of Numbers,
  Underreporting and Late reporting.
* **Numbers**: cumulative ≥ anchor and non-decreasing across horizons at every level;
  `+1` cumulative = anchor + `+1` new at all 19 levels for both metrics; all values non-negative
  integers.
* **Turning points**: `continued_trend + any_substantial_change = 1` and
  `any = plateau + peak_decline + reacceleration` exactly, at 2 dp, for both metrics and all four
  horizons; regimes defined on **new** cases and **new** deaths; probabilities taken from the
  Numbers paths; non-monotonicity across horizons permitted and present.
* **Spillover**: nine land-border neighbours + `ANY_NEIGHBOUR`, DRC never a neighbour row;
  non-decreasing in k; `local ≤ imported` everywhere; `max_i p_i ≤ ANY ≤ min(1, Σ_i p_i)` on the
  rounded values at every horizon for both events; 3 dp.
* **Underreporting**: `underreporting_rate[q] = 1 − reporting_rate[mirror(q)]` and
  `underreporting_factor[q] = 1 / reporting_rate[mirror(q)]` at all 19 levels for both metrics,
  within rounding; `reporting_rate ∈ (0, 1]`; rates 3 dp, factor 2 dp.
* **Late reporting**: identities exact on every scenario (max residual 4.4 × 10⁻¹⁶); median
  identity gaps +0.007 (cases) and +0.009 (deaths), reported; `still_unreported` non-increasing in
  k and ≤ `unreported_this_week` at every quantile level; all fractions in [0, 1], 3 dp.
* **Step-4 relationships**: §9.1 (one distribution, verified by construction in `_model.py`),
  §9.2 (stable ascertainment stated; reported death:case consistent with r_C ≠ r_D), §9.3 (the
  implied cohort-reported shares printed by `_underreporting.py` and checked to converge to but
  not cross the all-time rates), §9.4 (no double-counted backlog; the dip read through §8), §9.5
  (same anchor, same province split, hazard scaled by the same anchor-week count).
* **Traceability**: every CSV value is produced by one of the scripts in §1.4 from the parameters
  named in §4–§8; every current-outbreak figure traces to
  `data/processed/DRC_numerical_data_daily.csv`, `data/processed/uganda/`,
  `data/spread-summaries/`, `data/context-summaries/`, `data/npi-summaries/`,
  `data/pharma-summaries/` or `data/raw/bdbv2026_mobility_data/`; every web input is cited with a
  URL or outlet and a date in §1.2.
