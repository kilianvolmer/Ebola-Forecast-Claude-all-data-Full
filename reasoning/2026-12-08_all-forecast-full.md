# 2026 Bundibugyo virus disease, DR Congo — combined five-deliverable forecast
### forecast_date 2026-12-08 · information cutoff 2026-12-08T00:00Z · anchor 2026-12-05

The five deliverables are produced in **one pass on one shared frame**. The Numbers
distribution and the turning-point probabilities are read off the **same 400 000 simulated
paths**; the underreporting nowcast and the late-reporting backfill are the two halves of one
partition of the missing reports and are computed in one script from one posterior; the
spillover table is scaled by the same anchor-week incidence and allocated by the same province
split that sets the death:case ratio in the Numbers.

---

## 0. The frame (derived once, reused everywhere)

Produced by `reasoning/code/2026-12-08_all-forecast-full_frame.py` → `_frame.json`.

| item | value | how |
|---|---|---|
| `forecast_date` | **2026-12-08** | pipeline runtime contract |
| information cutoff | **2026-12-08** | shared issue time; nothing published later is used |
| `anchor_date` | **2026-12-05** | latest date ≤ cutoff on which `data/processed/DRC_numerical_data_daily.csv` reports either cumulative confirmed cases or deaths |
| anchor, cases | **12 758** | `national_cumulative_confirmed_cases` on 2026-12-05 |
| anchor, deaths | **6 332** | `national_cumulative_confirmed_deaths` on 2026-12-05 |
| horizons `+1..+4` | **2026-12-13, 2026-12-20, 2026-12-27, 2027-01-03** | the first four Sundays strictly after `forecast_date` (2026-12-08 is a Tuesday) |
| `days_from_anchor` | **8, 15, 22, 29** | 2026-12-05 → each horizon |
| window lengths | **8, 7, 7, 7** days | the anchor is a **Saturday**, so the `+1` bridging interval is eight days |
| day-of-week exposures | cases **7.993, 7.001, 7.001, 7.001**; deaths **7.997, 7.001, 7.001, 7.001** | day-of-week factors shrunk 70 % toward 1 |
| `current_week_ending` | **2026-12-06** | latest Sunday ≤ `forecast_date`; cohort week 2026-11-30 … 2026-12-06 |
| `horizon_week_ending` | = `horizon_date` at the same `+k` | by construction |
| country | **DRC** only | other countries enter only through 3.3 |

Neighbour set (3.3): **Angola, Burundi, Central African Republic, Republic of the Congo,
Rwanda, South Sudan, Tanzania, Uganda, Zambia** — DRC's nine land-border neighbours, plus the
`ANY_NEIGHBOUR` aggregate. DRC is never a neighbour row. Kenya and Nigeria (importations) and
Germany, Czechia, France, the United Kingdom, the Netherlands and Switzerland (medical
evacuations and one travel-associated case) share no land border with DRC and are not
neighbours.

Intervals everywhere: median plus the central 10 %…90 % intervals, `loX`/`hiX` = the
(50 − X/2)th / (50 + X/2)th percentiles, ascending.

### 0.1 The partial-week issue, handled explicitly

The task frame handed to this run proposed `anchor_date` = 2026-12-06 with
`days_from_anchor` = 7/14/21/28. **The series does not support that anchor.**
`data/processed/DRC_numerical_data_daily.csv` ends at **2026-12-05**, and the in-repo INSP
record confirms that this is not a gap in the extraction but the genuine edge of the data: the
situation reports published on 2026-12-06 carry *reporting day 2026-12-05* throughout
(`data/pharma-summaries/pharma_summary.json`, five separate items worded "INSP reported for
5 December 2026 (reported 6 December 2026)…"). There is no 2026-12-06 reporting day inside the
cutoff.

The agent specification fixes `anchor_date` as the latest date on or before the cutoff on which
the series reports a cumulative value, and the self-check requires `+1` cumulative = anchor +
`+1` new at every quantile — which only has meaning for an **observed** anchor. Anchoring on
2026-12-06 would have required nowcasting the anchor itself and would have put a modelled
number into the one column that must trace to an in-repo file. **I therefore anchor on
2026-12-05 and carry `days_from_anchor` = 8/15/22/29.** Everything else in the handed frame is
kept exactly: `forecast_date` 2026-12-08, the four horizon dates, and
`current_week_ending` = 2026-12-06.

Three consequences are carried openly rather than smoothed away:

1. **`+1` is an 8-day window** (2026-12-06 → 2026-12-13 inclusive), so its `new` medians are
   ~8/7 of a weekly rate. All weekly-equivalent readings in this file divide by the window's
   day-of-week exposure (7.993 for cases, 7.997 for deaths), not by 7.
2. **The trend windows end on Saturdays this round** (the anchor weekday), so the weekly table
   in §3.1 is Saturday-aligned and is *not* directly comparable with the Sunday-aligned table
   of the 2026-12-01 round. Where a comparison matters I give both.
3. **The late-reporting cohort week (2026-11-30 … 2026-12-06) extends one day past the
   anchor.** 3.5 reports *fractions of a cohort*, derived from the delay model and the
   within-week onset geometry, never from an observed count for that week, so the missing day
   does not bias them; it is stated again in §8.

---

## 1. Sources

### 1.1 Current-outbreak counts — in-repo only

* `data/processed/DRC_numerical_data_daily.csv` — **the reference for every count in this
  forecast**. Last row 2026-12-05: **12 758 confirmed cases, 6 332 confirmed deaths**, 3 596
  recovered, 1 019 suspected cases in isolation. The series is unrevised at the previous
  round's anchor (2026-11-29 is still 12 366 / 6 082), so no restatement has to be absorbed.
* `data/processed/uganda/numerical_data_uganda_cases.csv` — Uganda's May–July 2026 cases in
  this outbreak: cumulative 20 confirmed, **last new case 2026-06-21**, dashboard as of
  2026-07-28. This fixes the spillover base rate.
* `data/processed/uganda/numerical_data_uganda_numerical_values.csv` — Uganda's 2026-07-21/28
  snapshot: 20 cases, **15 imported / 5 local**, 2 deaths, 831 contacts listed, 2 105 inbound
  and 1 714 outbound travellers, 5 465 travellers screened. The 15:5 split calibrates
  `P_onward` for Uganda.
* `data/spread-summaries/spread_summary.json` — the active / silent / ended register of 98
  locations (**59 active** at the cutoff; INSP entries run to data of 2026-12-06), which gives
  the border geography of §3.3 and §6.2.
* `data/context-summaries/context_summary.json`, `data/npi-summaries/npi_summary.json`,
  `data/pharma-summaries/pharma_summary.json` — the daily INSP record quoted throughout §3–§8
  (laboratory throughput and positivity, burial and swabbing completion, contact follow-up,
  community-death split, bed occupancy, strikes, access, vaccination coverage). In-repo INSP
  reports now run through **data of 2026-12-05**; the AfroWHO series stops at data of
  2026-11-15 and the Africa CDC series at 2026-11-17.
* `data/web_research/{acceptance,effectiveness,other_findings,flexible}_summary.json` — the
  screened public record, each item carrying its outlet, URL and publication date.
* `data/raw/bdbv2026_mobility_data/` with `data/processed/README_bdbv2026_mobility_data.md` —
  the only **measured** cross-border volumes in the repository: DRC→Uganda point-of-entry
  passengers, 7 health zones, ≈ **30 500 per week** (Kamango/Busunga 9 158, Mutwanga/Mpondwe
  7 326, Mahagi/Goli 4 150, Aru/Vurra 3 964, Ariwara/Odramacaku 3 137, Boga/Ntoroko 1 846,
  Binza/Busanza 919; Ituri 13 097, North Kivu 17 403). Retrieved 2026-05-18; unchanged.
* `reasoning/2026-12-01_all-forecast-full.md` and `forecasts/all/*/2026-12-01_full.csv` — the
  previous round, treated as a prior to be **scored**, not copied (§2).

### 1.2 Method, parameter and context inputs from the web (cited; arithmetic in `_externals.py`)

| input | used for | source, date |
|---|---|---|
| **ECDC CDTR event register, province tables** — 2026-11-19 update (totals reproduce the in-repo series at 2026-11-16), 2026-11-26 update (data to 2026-11-24), **2026-12-03 update (data to 2026-12-01)**. Retrieved 2026-12-08 | the **province incidence split** (§3.3, §6.2) and the **province-mix death:case ratio** that sets `rho_bar` (§4.4) | https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026 and its dated sub-pages |
| ECDC: "Data reported by DRC on confirmed cases and deaths are **under continuous review and harmonisation**"; "gaps in information and limited contact follow-up mean the outbreak in DRC is **likely larger than currently reported**" | the retrospective-reconciliation term (§4.5) and a qualitative check on §7 | same page, 2026-12-03 |
| ECDC, outside DRC: Uganda 20 cases, Kenya 9, Nigeria 1 (evacuated to Switzerland); secondary transmission in Uganda and Kenya | spillover base rate and `P_onward` (§6.1, §6.3) | same page, 2026-12-03 |
| epiforecasts **BVDOutbreakSize** posterior, **data as of 2026-11-24**, page last updated **2026-11-27** — i.e. **not refreshed since the previous round**; re-read at this cutoff | external growth anchor at reduced weight (§4.1), underreporting box (§7.2), benchmark (§4.9) | https://epiforecasts.io/BVDOutbreakSize/stable/estimates/summary |
| **Imperial College London / INRB** modelled Rt 1.25 (1.09–1.42), ascertainment 46 % (45–48 %), two-week projection 1 880 (1 480–2 370), data as of 2026-11-08 | underreporting likelihood (§7.2) and an out-of-sample check (§4.9) | WHO Member State briefing deck, 2026-11-11, https://apps.who.int/gb/MSPI/pdf_files/2026/11/Item1_11-11.pdf |
| gamma generation time **mean 15.3 d, SD 9.3** | the Rt proxy and R-based benchmarks | New Microbes and New Infections, 2026-06-12; INRB/INSP zone-invasion model, 2026-07-13 |
| **phylodynamic R**: P1 1.94, P2 1.27, P3 (15 Jun – 27 Sep) 0.86 (0.73–0.99), 0.70 after 1 Aug | independent benchmark | Virological.org, INRB Kinshasa-led consortium, posted 2026-10-25 (838 genomes to 2026-10-05) |
| **EClinicalMedicine** meta-analysed historical BDBV CFR **32.8 % (95 % CI 25.8–40.2)** | `CFR_true` prior (§7.2) | EClinicalMedicine, 2026-09-03 |
| BMC Infect Dis scoping review: historical BDBV CFR **25–51 %**; **no licensed vaccine or therapeutic for BDBV** | `CFR_true` prior; pharmaceutical effect = 0 (§4.6) | BMC Infectious Diseases, 2026-07-09; US CDC MMWR, 2026-06-11 (25–50 %) |
| modelled **IFR 0.46**, R0 2.63 | upper end of `CFR_true`; context | medRxiv 10.64898/2026.09.29.26364338, posted 2026-10-05 |
| WHO "true scale **two to four times** official figures"; Africa CDC "only **30 to 40 percent** of cases detected"; AP "confirmed cases are only about **a third**" | direct likelihoods on the case reporting rate (§7.2) | STAT/AP 2026-07-22; AP 2026-08-21 and 2026-09-02; restated by Reuters via Daily Maverick 2026-11-29 |
| Africa CDC data of **2026-11-05**: **more than 60 %** of deaths occur outside health facilities; **fewer than 15 %** of new confirmed cases come from known contact lists | the community-death prior (§7.1) and the "fast" share of the case delay mixture (§8.1) | Reuters via The Business Standard 2026-11-23 and via Daily Maverick 2026-11-29 |
| **Reuters satellite-cemetery excess-mortality analysis**: Bunia excess deaths >1 000 in early November against an official Bunia Ebola toll of **707** | a soft one-sided floor on the **death** reporting rate (§7.1) | Reuters via The Business Standard 2026-11-23; via Daily Maverick 2026-11-29 |
| US CDC CFA scenario assessment: **Scenario C most likely, moderate confidence**, indicators as of 2026-10-30, page unchanged at this cutoff (published/updated 2026-11-02) | sanity check on the central trend and on `CONTROL_EFFECT` (§4.6) | https://www.cdc.gov/cfa-qualitative-assessments/php/data-research/eboladrc2026-scenarioassessment.html |
| **Third IHR Emergency Committee**, meeting 2026-11-17, PHEIC maintained 2026-11-18, Temporary Recommendations dated 2026-11-25 and published 2026-11-27: **all nine DRC land-border neighbours in group 3, risk "High"**; timely remuneration of response personnel made an explicit obligation | the regional risk posture (§6), `entry_restriction`, and the reading of the pay dispute in `DISRUPT` (§4.5) | WHO Temporary Recommendations PDF 2026-11-25; WHO news release 2026-11-27; via ReliefWeb 2026-11-27 |
| AFP, 2026-11-30: death toll past 6 000 at 12 254 cases / 6 025 deaths; **"the number of cases has risen rapidly in North Kivu in recent weeks"**; >100 killed in late-November ADF/IS-linked attacks including three health workers; MSF: the North Kivu response is too slow | corroborates the North Kivu shift (§3.3, §6.2) and `RESURGENCE_EFFECT` / `DISRUPT` | Euronews/AFP 2026-11-30; AP via Philadelphia Inquirer 2026-11-30; EWN 2026-11-30 |
| Gavi advance purchase commitment with the Serum Institute of India for 1.5 m doses of the ChAdOx1 BDBV candidate, conditional on trial success; Uganda opened a Moderna mRNA BDBV Phase 1 trial on 2026-11-27 | pharmaceutical effect assessed and set to **zero** (§4.6) | Al Jazeera with AFP 2026-11-28; AFP via Free Malaysia Today 2026-12-01 |
| UNHCR DRC refugee dashboard, October 2026: 1 320 375 Congolese refugees and asylum-seekers in the region (Uganda 658 984, Burundi 148 489, Rwanda 45 432, Zambia 42 667) | `movement` weights (§6.2) | UNHCR via ReliefWeb, posted 2026-11-30 |

Two searches run at the cutoff found **no confirmed BDBV case in any DRC land-border
neighbour** since Uganda's last case of 2026-06-21; ECDC's register, re-read on 2026-12-03,
lists only Uganda (over, 20 cases), Kenya (9, last case 2026-10-20) and Nigeria (1, 2026-10-20)
outside DRC, plus medical evacuations to the EU/EEA and Switzerland.

**The external province tables are only ever used as shares.** `_externals.py` asserts that
each ECDC snapshot's national totals equal the in-repo series on the same date
(11 504 / 5 630 at 2026-11-16; 12 021 / 5 904 at 2026-11-24; 12 484 / 6 162 at 2026-12-01 — all
three assertions pass), so no current-outbreak *level* is taken from the web; only the
decomposition of a level the repository already carries.

### 1.3 Safety boundary

Everything used here is population-level: reported counts, aggregate laboratory throughput and
positivity, burial and contact-follow-up completion rates, bed occupancy, cumulative numbers of
persons vaccinated, published epidemiological parameters (CFR, IFR, generation time, R),
reporting-delay structure, mobility and refugee volumes, and public response / access /
security context. No laboratory method, sampling or handling procedure, diagnostic protocol,
clinical management, dose or regimen, or experimental design is used, summarised or stored, and
none is needed for any quantity in the five CSVs. Where an in-repo summary or a web source
mixes operational detail with a population-level finding, only the finding is used — for
example, the INSP vaccination lines are used only for the population-level statement that a
given cumulative number of people has been vaccinated in a province and that the activity is
framed as operational research; their product, schedule and handling content is not read,
summarised or stored. Items whose substance is operational biology are skipped entirely rather
than partially read.

### 1.4 Code (all under `reasoning/code/`, prefix `2026-12-08_all-forecast-full_`)

| script | output | what it does |
|---|---|---|
| `_frame.py` | `_frame.json` | the shared frame; day-of-week factors; weekly windows; NB log-linear fits over seven look-back windows and the BMA; log-slopes; realised log sd; death:case ratios; recent increments and the isolation census |
| `_lagscan.py` | `_lagscan.json` | the death:case lag scan that justifies the contemporaneous ratio formulation (§4.4) |
| `_externals.py` | `_externals.json` | all web-derived arithmetic: the ECDC province increments and shares, the mix-implied death:case ratio and its one-week drift, the epiforecasts and Imperial read-outs, the Reuters bound, the spillover base rate, and the previous round's partial `+1` score |
| `_score_prior.py` | `_score_prior.json` | scores every previous round's `new` rows against the series as it now stands; the calibration regression |
| `_model.py` | `forecasts/all/numbers/…`, `forecasts/all/turning_points/…`, `_sim.json` | **3.1 and 3.2 from one 400 000-path simulation** |
| `_sensitivity.py` | `_sensitivity.json` | 35 one-at-a-time variants of the named judgment calls, plus independent benchmarks for the `+4` week |
| `_bands.py` | `_bands.json` | the turning-point bands expressed as net level changes; Rt proxies; the interval-width table |
| `_spread.py` | `forecasts/all/spread/…`, `_spread.json` | **3.3** |
| `_underreporting.py` | `forecasts/all/underreporting/…`, `forecasts/all/future_underreporting/…`, `_underreporting.json` | **3.4 and 3.5**, and the bridge between them |
| `_validate.py` | `_validate.json` | the self-check, run on the written CSVs |

Run with `/usr/local/bin/python3.13` (numpy 2.5.3; scipy is not installed and is not used).
Seeds: **20261208** everywhere; `N_PATHS = 400 000` for 3.1/3.2 (120 000 for the sensitivity
variants), 600 000 for 3.3, 400 000 posterior draws for 3.4 and 60 000 delay scenarios for 3.5.

---

## 2. Scoring the previous rounds, and what changed as a result

### 2.1 The score (`_score_prior.py` → `_score_prior.json`)

Every `type = new` row of the rounds 2026-09-29 … 2026-12-01 is compared with the series as it
now stands. `+1` rows are the anchor→horizon bridging interval, `+k ≥ 2` the 7 days ending
`horizon_date`; partial windows are scaled by their elapsed **day-of-week exposure** share and
scored only at ≥ 0.80 elapsed.

```
all 76      mean percentile 64.9   median 71.2   90% coverage 0.947   median obs/median 1.110
  cases 38  mean 62.8   coverage 1.000   median ratio 1.110
  deaths 38 mean 66.9   coverage 0.895   median ratio 1.111
  +1  22    mean 66.1   cov 0.955   ratio 1.079
  +2  20    mean 64.2   cov 0.950   ratio 1.105
  +3  18    mean 65.0   cov 0.944   ratio 1.152
  +4  16    mean 63.8   cov 0.938   ratio 1.157
```

Round by round (mean percentile / 90 % coverage / median obs ÷ median):

| round | n | mean pct | cov90 | median ratio |
|---|---|---|---|---|
| 2026-09-29 | 8 | 90.0 | 0.88 | 1.348 |
| 2026-10-06 | 16 | 81.7 | 0.94 | 1.272 |
| 2026-10-13 | 8 | 78.4 | 0.88 | 1.164 |
| 2026-10-20 | 8 | 59.0 | 0.88 | 1.063 |
| 2026-10-27 | 8 | 25.6 | 1.00 | 0.851 |
| 2026-11-03 | 8 | 23.6 | 1.00 | 0.892 |
| 2026-11-10 | 8 | 68.9 | 1.00 | 1.114 |
| 2026-11-17 | 6 | 66.8 | 1.00 | 1.093 |
| 2026-11-24 | 4 | 78.1 | 1.00 | 1.110 |
| **2026-12-01** | **2** | **72.2** | **1.00** | **1.230** |

**The previous round (2026-12-01) in detail.** Its `+1` window was 2026-11-29 → 2026-12-06;
the series covers six of those seven days, so the comparison is made on the elapsed part
(`_externals.json → previous_round_plus1_partial`):

| metric | published median (7 d) | scaled to 6 d | observed 6 d | ratio | percentile (exposure-scaled) |
|---|---|---|---|---|---|
| cases | 456 | 390.9 | **392** | **1.003** | 50.5 |
| deaths | 237 | 203.1 | **250** | **1.231** | 94.0 |

**Cases were forecast almost exactly right; deaths were forecast 23 % too low.** The whole of
the miss is the death:case ratio: the realised ratio over the elapsed window was
250 ÷ 392 = **0.638** against the 237 ÷ 456 = **0.520** the previous round implied — a **+22.7 %**
ratio miss (`_externals.json → previous_round_ratio_miss`). The case level, the case trend and
the reporting-layer terms all behaved.

### 2.2 The calibration regression, and why the fix is structural rather than mechanical

Regressing `log(observed ÷ published median)` on weeks from the round's anchor to the window
centre, with round fixed effects:

| metric | pooled b (/wk) | post-block (rounds ≥ 2026-10-27) |
|---|---|---|
| cases | **+0.0081** | **−0.0098** (18 windows) |
| deaths | **+0.0451** | **+0.0416** |

Round intercepts, **cases**: +0.290, +0.202, +0.131, −0.045, −0.137, −0.118, +0.053, +0.036,
+0.078, **−0.002**; **deaths**: +0.240, +0.114, +0.095, +0.034, −0.231, −0.233, +0.052, +0.049,
+0.117, **+0.188**.

Two different diagnoses:

* **Cases.** The intercepts have no stable sign and the newest is essentially zero (−0.002);
  the pooled and post-block slopes straddle zero. **`CALIB_GROWTH_SHIFT_WK = 0.0` again**, and
  no level shift. The sensitivity table prices both candidate shifts at −3.6 % and +3.1 % on
  the `+4` median — small, and of opposite sign.
* **Deaths.** The intercepts are positive in each of the last four rounds and *rising*:
  +0.052, +0.049, +0.117, **+0.188**. That is not noise; it is a model defect. The defect is
  identifiable: the previous rounds drove deaths off cases times a death:case ratio
  mean-reverting to a **13-week EWMA**, and that backward-looking target was dragged down by
  the summer while the national ratio drifted up. I do **not** apply the +0.0416/wk deaths
  calibration slope — compounded over the window it would raise the `+4` deaths median by
  19 %, and the slope is contaminated by exactly the target I am about to replace. Instead:

### 2.3 Seven changes carried into this round

1. **`rho_bar` is no longer a single EWMA.** It is a geometric blend of three estimators
   (§4.4): the realised death:case ratio of the last four anchor-aligned weeks (**0.5490**),
   a **province-mix-implied** ratio built from the ECDC province tables (**0.5460**), and the
   13-week EWMA (**0.5233**), at weights **0.45 / 0.40 / 0.15**. Result
   **`rho_bar` = 0.5439** against 0.5073 last round, +7.2 %.
2. **The ratio carries a small positive mean drift, derived not typed.** The same province-mix
   calculation run on the *previous* ECDC week's case shares gives 0.5400, so the one-week
   log drift produced by the shift toward North Kivu alone is **+0.01106/wk**; damped by 0.40
   (North Kivu's share cannot keep rising at last week's pace) this gives
   **`RHO_DRIFT_MEAN_WK` = +0.00442/wk** (§4.4).
3. **The deaths interval is widened to the dispersion the data show.** `RHO_BAR_SD` is set to
   **0.065**, the weekly log sd of the death:case ratio implied by the realised five-week log
   sds, √(U_deaths² − U_cases²) = √(0.0805² − 0.0481²) = **0.0646**; `RHO_DRIFT_SD_WK`
   0.015 → **0.022**; the OU rate is slowed to φ ~ U(0.30, 1.50).
4. **The province split is now measured, not judged** (§6.2). ECDC's dated province tables give
   the two most recent weekly increments; North Kivu's share of new confirmed cases went
   **0.495 → 0.540** while Ituri's went **0.443 → 0.389**. North Kivu is now the leading
   province for incidence for the first time in this outbreak.
5. **The epiforecasts anchor is down-weighted, 0.20 → 0.15**, because the page has *not* been
   refreshed: its data still stop at 2026-11-24, **11 days** before this anchor. Its sd is
   trimmed less than last round (0.075 → 0.085/wk) for the same reason.
6. **The named one-sided effects tilt back toward control**: `P_CONTROL` 0.42 → **0.50** and
   `P_RESURGENCE` 0.52 → **0.44**, on the week's evidence (§3.4): confirmed patients at beds
   fell in every reporting province over 1–5 December, North Kivu's total occupancy fell
   74 % → 63 %, national contact follow-up recovered to 81.3 %, and Ituri's follow-up rate rose
   to 93.3 %.
7. **The deaths reconciliation step is re-framed and cut** (`P_HARMON_STEP` 0.09 → **0.07**,
   size 314 → **220**, log sd 0.30 → 0.35). The specific Ituri block the previous rounds
   carried as pending **landed on 2026-10-29** — INSP reports the harmonisation of that date
   raising Ituri's cumulative deaths from 3 436 to 3 750 (`context_summary.json`, reported
   2026-11-01; Africa CDC carried it on the same day). What remains is the generic mechanism:
   ECDC's standing "continuous review and harmonisation" note and the 2026-07-22 national
   reconciliation (+369 cases / +236 deaths) that is in the series itself.

---

## 3. Current state — the read that drives everything

### 3.1 Seven-day windows ending **Saturday** (identical to the forecast windows)

| week ending | confirmed cases | confirmed deaths | deaths ÷ cases |
|---|---|---|---|
| 2026-09-12 | 596 | 300 | 0.503 |
| 2026-09-19 | 472 | 224 | 0.475 |
| 2026-09-26 | 395 | 202 | 0.511 |
| 2026-10-03 | 477 | 213 | 0.447 |
| 2026-10-10 | 434 | 222 | 0.511 |
| 2026-10-17 | 477 | 225 | 0.472 |
| 2026-10-24 | 509 | 280 | 0.550 |
| 2026-10-31 | 503 | 262 | 0.521 |
| 2026-11-07 | 453 | 220 | 0.486 |
| 2026-11-14 | 456 | 245 | 0.537 |
| 2026-11-21 | 445 | 242 | 0.544 |
| 2026-11-28 | 497 | 246 | 0.495 |
| **2026-12-05** | **440** | **276** | **0.627** |

Log-slopes of the weekly counts (`_frame.json → slopes`):

| window | cases | deaths |
|---|---|---|
| 3 weeks | **−0.56 %/wk** | **+6.79 %/wk** |
| 4 weeks | +0.03 | +3.81 |
| 5 weeks | +0.28 | +4.68 |
| 6 weeks | −1.18 | +1.68 |
| 8 weeks | −1.24 | +0.78 |
| 10 weeks | −0.34 | +1.74 |
| 13 weeks | −0.59 | +0.69 |

Day-of-week-neutral rates at the anchor: cases **62.85/day** over 7 d, **66.92** over 14 d,
65.80 over 21 d, 65.64 over 28 d, 65.45 over 35 d; deaths **39.42**, 37.28, 36.37, 36.03,
35.11. Realised five-week log sd of the weekly counts: **U_cases = 0.0481, U_deaths = 0.0805**
(up from 0.0325 / 0.0326).

**The headline fact of this round: cases and deaths have come apart.** Cases fell 497 → 440
(−11 %) while deaths rose 246 → 276 (+12 %), so the reported death:case ratio jumped to
**0.627**, the highest of the thirteen weeks and +2.0 log-sd above the 13-week EWMA of 0.523.
§3.2 and §3.3 establish how much of that is a genuine level shift and how much is window noise.

### 3.2 Is it real? The laboratory line and the mortality line

National samples analysed and positives, from INSP's daily laboratory line (in-repo summaries):

| date | samples | positive | positivity | series increment |
|---|---|---|---|---|
| 2026-11-29 | 419 | 48 | 11.4 % | 48 |
| 2026-11-30 | 514 | 60 | 12.4 % | 60 |
| 2026-12-01 | 543 | 58 | 10.7 % | 58 |
| 2026-12-02 | 567 | 66 | 11.6 % | 66 |
| 2026-12-03 | 491 | 67 | 13.6 % | 67 |
| 2026-12-04 | 631 | 51 | 8.1 % | 51 |
| 2026-12-05 | 443 | 90 | 20.3 % | 90 |

The daily positives **equal the series' daily increments exactly** (48, 60, 58, 66, 67, 51, 90),
so the laboratory line *is* the confirmed-case line, as in every previous round. Over the
anchor week: **3 608 samples, 440 positives, 12.2 %**, against the previous round's five days to
2026-11-28 (2 745 samples, 363 positives, **13.2 %**). **Throughput is up and positivity is
down about one point: the fall in confirmations is not a testing artefact, and it is not a
testing-driven artefact either.** The one ragged day is 2026-12-05 — 443 samples with 90
positives (20.3 %), Ituri alone returning 26.9 % positivity on 108 new samples — which is why
the level estimator (§4.2) does not lean wholly on the last seven days.

The mortality line, same week (INSP daily confirmed deaths with the community split):

| date | confirmed deaths | community deaths | share |
|---|---|---|---|
| 2026-11-30 | 40 | 26 | 65.0 % |
| 2026-12-01 | 40 | 25 | 62.5 % |
| 2026-12-02 | 47 | 27 | 57.4 % |
| 2026-12-03 | 49 | 30 | 61.2 % |
| 2026-12-04 | 31 | 20 | 64.5 % |
| 2026-12-05 | 43 | 30 | 69.8 % |
| **total** | **250** | **158** | **63.2 %** |

These six daily totals reproduce the series' death increments exactly. The community share,
**0.632**, is essentially identical to the 0.630 the previous round used, so **the deaths rise
is not a change in where deaths are being found.** What has changed is the *province mix* and
the *volume of death alerts being worked*: North Kivu received 77, 68, 80, 80, 88 and 88 death
alerts on 30 November – 5 December and swabbed 69, 58, 75 and 76 bodies on the days it
reported, while Ituri completed 263 of 361 burial alerts (73 %) with 19–23 % swab failures.

### 3.3 Where the cases are — the province split, now measured

Differencing the ECDC province tables (`_externals.json → province_increments`):

| province | cases 11-16→11-24 (8 d) | cases 11-24→12-01 (7 d) | deaths 11-24→12-01 | share of the latest week's cases | pooled 2-week death:case |
|---|---|---|---|---|---|
| **Nord-Kivu** | 256 | **250** | **162** | **0.540** | **0.629** |
| Ituri | 229 | 180 | 89 | 0.389 | 0.474 |
| Haut-Uélé | 29 | 25 | 5 | 0.054 | 0.296 |
| Tshopo | 3 | 8 | 2 | 0.017 | 0.364 |
| Bas-Uélé, Nord/Sud-Ubangi, Sud-Kivu | 0 | 0 | 0 | 0.000 | — |
| **national** | **517** | **463** | **258** | 1.000 | **0.543** |

**This is the single most consequential new fact of the round, and it explains the ratio jump
mechanically.** North Kivu's cumulative confirmed-case fatality is 56.6–56.8 % on every day
from 1 to 5 December against Ituri's 47.3–47.4 % and a national 49.4–49.6 % (INSP, quoted
verbatim in each of those reports; ECDC's cumulative tables give 1 941/3 431 = 56.6 % and
3 932/8 320 = 47.3 %, matching). Applying the two provinces' own pooled weekly ratios to the
latest week's case mix gives a **mix-implied national ratio of 0.546**, against 0.540 on the
previous week's mix — i.e. the mix shift alone has lifted the national ratio about 1.1 % in a
week, and will lift it further while North Kivu's share rises. The remaining gap between 0.546
and the anchor week's 0.627 is window noise: ECDC's own 24 Nov → 1 Dec week gives 0.557, and
the two ECDC weeks pooled give 0.543.

Zone geography at the cutoff (`spread_summary.json`, 59 active locations):

* **North Kivu — the pressure centre, but easing in the ward.** Beni, Oicha, Mutwanga, Kyondo,
  Musienene, Kalunguta and Mabalako all active to 2026-12-05; Butembo, Katwa and Masereka to
  12-04; Lubero, Vuhovi and Biena to 12-02/03; Kibirizi (Rutshuru) still carried active on its
  single case of 2026-11-22. Patients at beds fell **718 → 698 → 675 → 629 → 613** over
  1–5 December (confirmed 174 → 158), occupancy **74 % → 63 %**, with exits exceeding admissions
  on four of the five days. Ring opening ran 56–82 % and household decontamination 23–57 %, with
  gaps named at Katwa, Beni, Oicha, Mabalako and Mutwanga.
* **Ituri — still the largest cumulative burden, now clearly second for incidence.** 20 active
  zones including Bunia, Mongbwalu, Nizi, Rwampara, Mandima, Mambasa, Mangala, Lita (all to
  12-05), Nia-Nia (12-03), Rimba (12-02), **Mahagi active again with a case on 2026-12-01**
  after a month quiet, Drodro (12-01), Aru (11-27), Ariwara (11-24); Tchomia's last case is
  still 2026-10-29. Patients at beds **370 → 303 → 310 → 312**, confirmed **141 → 111**,
  occupancy 34 % → 29 %. Listed contacts fell from 17 568 to 6 756 (−62 %) over 1–5 December
  while the follow-up rate rose from 84.4 % to 93.3 %.
* **Haut-Uélé** — Watsa (the Durba/Kibali gold-mine axis) and **Isiro both active to 12-05**,
  Wamba and Pawa to 12-04, Boma Mangbetu to 12-02, Rungu to 11-25. Only **3 of 13 laboratories
  functional (23 %)** on 3 December; community resistance to ring opening and decontamination at
  Watsa; a response team refused access by security services to the Aero Matari point of control
  (Isiro) on 5 December where a body had been notified, so that alert could not be investigated.
* **Tshopo** — Kabondo and Makiso-Kisangani active to 12-05/11-26. **Sample collection collapsed
  on 4 December**: 2 of 19 validated suspected cases sampled (11 %), no post-mortem swab taken,
  none of 12 safe-burial alerts acted on; partial resumption on 5 December (2 burials, 2 swabs of
  13 death alerts). Two treating physicians arbitrarily arrested in Lubunga, 3–5 December.
* **Nord-Ubangi** — **10 cumulative confirmed cases at all three ECDC snapshots**: no new
  confirmed case for more than a fortnight; 9 suspects in isolation and no confirmed case under
  care on 5 December.
* **Bas-Uélé** — silent for confirmed cases (13 cumulative, unchanged); 46–48 suspects isolated;
  18 unauthorised exits from isolation on 3 December; 16 of 20 priority establishments still
  without a functional triage zone.
* **Sud-Ubangi** — ended for confirmed cases; contact-follow-up indicators carried as "not
  available" on every day of the anchor week.

Border-relevant active transmission therefore sits on: the **Uganda** axis (North Kivu's
Mutwanga–Beni–Oicha corridor, which carries the two largest measured crossings — Busunga 9 158
and Mpondwe 7 326 passengers a week — plus Ituri's Mahagi, Aru and Ariwara and the Bunia hub);
the **South Sudan** axis (Aru territory and Haut-Uélé's Watsa/Isiro); and, much reduced, the
**CAR** axis (Nord-Ubangi now with no new confirmed case for a fortnight).

### 3.4 What pulls each way inside the four-week window

**Down (and this is the heavier side this round).** Confirmed patients at beds fell in both
major provinces over 1–5 December (North Kivu 174 → 158 with total occupancy 74 % → 63 %; Ituri
141 → 111 with occupancy 34 % → 29 %) and in Haut-Uélé (occupancy to 15 % on 5 December) and
Tshopo (17 → 5 patients); national suspected cases in isolation averaged 1 148/day in the anchor
week against 1 313 in the week before; weekly confirmations 497 → 440 on **higher** laboratory
throughput and **lower** positivity (§3.2); national contact follow-up recovered from 77.8 %
(29 Nov) to **81.3 %** (30 Nov), with Ituri at 93.3 % by 5 December; community burial and
mobile-response unit teams began training in Beni on 5 December with WHO support; vaccination of
frontline providers and contacts continued at scale (North Kivu cumulative 7 495 by 3 December,
Haut-Uélé 6 099, Bunia 4 892 and Mongbwalu 683, Tshopo 14 968).

**Up.** The 2026-12-05 spike (90 confirmations on 443 samples, 20.3 % positivity; Ituri 26.9 %
on new samples); **Mahagi and Isiro back in the active register**; Watsa still active on the
mining axis with community resistance to ring opening; North Kivu samples from deaths at
28–33 % positivity against 10–13 % on new samples from the living, i.e. detection still
arriving late; the Ituri contact denominator falling 62 % in four days, which removes a
case-finding channel even though the published rate improved; >100 killed in late-November ADF
and IS-linked attacks with three health workers among them; an attempted arson of the Ngongolyo
health centre (Beni) on 29 November; persistent security threats on the Butembo axis on
4–5 December.

**Reporting rather than transmission.** Tshopo's sampling collapse of 4 December; South Kivu
absent from the national alert table on every day 1–5 December; Sud-Ubangi's and Bas-Uélé's
contact indicators "not available" throughout; point-of-entry reporting completeness between
56 % (South Kivu) and 100 % (Tshopo on 5 December); a providers' strike at the Masereka transit
centre leaving North Kivu's ambulance data 63 % complete on 5 December; a protest over unpaid
response workers paralysing the Beni health-zone central office on 30 November; September and
October bonuses unpaid "in several provinces" with INSP recording "general demotivation" on
5 December; the Butuhe point of control (North Kivu, Uganda axis) still closed since the fatal
incident of 26 September, and Avakubi and Iga-Barriere still non-functional for insecurity.

---

## 4. Deliverable 3.1 — Numbers

`forecasts/all/numbers/2026-12-08_full.csv` — 16 rows. Produced by `_model.py`, 400 000 paths
over the 29 days 2026-12-06 → 2027-01-03, seed 20261208.

### 4.1 Trend: a BMA on the series, then a **mixture** with two external anchors

`_frame.py` fits, for each look-back window W ∈ {14, 21, 28, 35, 42, 56, 70} days, a
negative-binomial log-linear model on the **interval** increments, E[y] = exp(a + b·t)·E, where
E is the window's day-of-week exposure — so the 2026-10-07/08 nulls and the missing 2026-11-02
row enter as longer intervals and are never interpolated. Day-of-week factors come from 1-day
increments since 2026-08-06, shrunk 70 % toward 1 (cases: Mon 0.994, Tue 0.999, Wed 1.023,
Thu 0.988, Fri 1.001, Sat 1.004, Sun 0.992). The 2026-07-22 reconciliation (+369 cases,
+236 deaths in one day) is excluded from every window. Estimated NB dispersion on the last
56 days: **k_cases 29.8, k_deaths 71.0**.

Each slope is shrunk toward flat by a normal–normal update at `GROWTH_PRIOR_SD_WK = 0.055`, and
the windows are weighted half equally, half by a softmax of each fit's log-likelihood evaluated
on one common set (the increments of the last 21 days):

| window | raw %/wk | se %/wk | weight | shrunk %/wk | intercept /day |
|---|---|---|---|---|---|
| 14 d | −2.33 | 10.22 | 0.130 | −0.53 | 65.25 |
| 21 d | −0.17 | 5.57 | 0.147 | −0.09 | 65.62 |
| 28 d | +0.07 | 3.62 | 0.147 | +0.05 | 65.71 |
| 35 d | +0.24 | 2.67 | 0.146 | +0.20 | 65.77 |
| 42 d | −1.47 | 1.99 | 0.142 | −1.31 | 63.52 |
| 56 d | −1.53 | 1.27 | 0.142 | −1.45 | 63.35 |
| 70 d | −0.53 | 0.93 | 0.147 | −0.52 | 65.35 |

Weighted mean of the shrunk slopes: **BMA = −0.515 %/week** (posterior log sd 0.0295/wk,
inflated ×1.30 to 0.0383 in the simulation).

That BMA is then **mixed** (not linearly blended) with two anchors. On each path one source is
drawn:

| source | weight | centre | sd | why |
|---|---|---|---|---|
| BMA on the in-repo series | **0.70** (was 0.65) | −0.515 %/wk | 0.0383 /wk | the reported series is the forecast target, and it is now the only estimator that sees December |
| epiforecasts BVDOutbreakSize latest growth rate (data to 2026-11-24) | **0.15** (was 0.20) | −1.045 %/wk (−0.0015/day, centre of its 30 % CrI) | **0.085 /wk** (was 0.075), trimmed from the 0.100/wk its 90 % CrI implies | an independent nowcast, but its page has **not been refreshed** since 2026-11-27 and its data stop 11 days before the anchor |
| flat anchor | **0.15** | 0 %/wk | 0.040 /wk | the series has oscillated about a plateau for twelve weeks and every round that trusted a short slope was punished (§2.2) |

A mixture rather than a blend: the three disagree, and a blend would report a *narrower* band
than the widest of them. Mixture mean **−0.519 %/wk**.

Two named, evidence-tied, one-sided effects are added on top:

| effect | probability | size | evidence |
|---|---|---|---|
| `CONTROL_EFFECT` | **0.50** (was 0.42) | **−1.5 %/wk** | confirmed patients at beds falling in every reporting province over 1–5 December (North Kivu 174 → 158, occupancy 74 % → 63 %; Ituri 141 → 111; Haut-Uélé to 15 % occupancy; Tshopo 17 → 5); national contact follow-up 77.8 % → 81.3 % and Ituri to 93.3 %; laboratory positivity 13.2 % → 12.2 % on higher throughput; community burial and mobile-response teams trained at Beni from 5 December; vaccination of frontline providers and contacts continuing at scale |
| `RESURGENCE_EFFECT` | **0.44** (was 0.52) | **+1.5 %/wk** | the 2026-12-05 spike (90 confirmations, 20.3 % positivity, Ituri 26.9 % on new samples); Mahagi and Isiro active again; Watsa active on the mining axis with resistance to ring opening; post-mortem positivity 28–33 % against 10–13 % among the living; the Ituri contact denominator down 62 % in four days; >100 killed in late-November attacks; the Ngongolyo arson attempt; persistent threats on the Butembo axis |

Their means now tilt **down** (−0.75 + 0.66 = **−0.09 %/wk**), where last round they tilted up.

**Central weekly growth of reported confirmed cases: g = −0.607 %/week.**
Rt proxy at the published generation time (gamma, mean 15.3 d), from `_bands.py`:
**Rt ≈ 0.987** centrally, 0.988 at the 3-week slope, 1.001 at the 4-week, 1.006 at the 5-week,
0.974 at the 6-week, 0.973 at the 8-week and 0.987 at the 13-week. Implied **halving time at
the central growth: 114 weeks** — a flat-to-barely-declining curve, not a decline.

### 4.2 Level

```
L0 = 0.35 × BMA intercept (64.95) + 0.40 × 7-day rate (62.85) + 0.25 × 14-day rate (66.92)
   = 22.732 + 25.140 + 16.731 = 64.603 cases per day-of-week-neutral day
   = 452.2 confirmed cases/week
```
against **440** observed in the anchor week — a 2.8 % lift back toward the three-week mean of
460.7, which is right for a week that is 0.9 sd below that mean and that contains the
reporting-gap Sunday of 2026-11-29 (48 confirmations, after North Kivu transmitted no alert
data at all on 28 November). The weights are **unchanged** from last round, whose case-level
intercept scored −0.002 — the estimator is calibrated and there is no reason to move it.
Multiplicative uncertainty `LEVEL_LOG_SD = 0.065`, raised from 0.060 because the three
estimators now span 62.85–66.92/day (**6.5 %**) against 5.2 % last round.

### 4.3 Simulation

Per path: a growth draw from the §4.1 mixture; a daily growth random walk
(`GROWTH_RW_SD_DAY = 0.0075`); a one-off regime step somewhere in the window
(`P_REGIME_STEP = 0.33`, sd 7.5 %/wk); a shared daily reporting-activity multiplier
(`SHARED_DAY_LOG_SD = 0.055`) applied to both metrics, which reproduces their observed same-day
co-movement on the SitRep; an ascertainment drift (`ASCERT_DRIFT_MEAN_DAY = 0`, sd
0.0024/day — **stable ascertainment assumed**, ±1.7 %/wk at 1 sd); day-of-week factors;
negative-binomial observation noise at k_cases 29.8 and k_deaths 71.0. Window day counts
asserted as **[8, 7, 7, 7]**, exposures **[7.993, 7.001, 7.001, 7.001]** for cases and
**[7.997, 7.001, 7.001, 7.001]** for deaths.

### 4.4 Deaths = cases × a mean-reverting death:case ratio — **rebuilt this round**

Why the contemporaneous relationship and not a lag (`_lagscan.py` → `_lagscan.json`): a lag
scan on 7-day rolling windows over the last ten weeks gives the tightest log sd of
deaths ÷ cases at a lag of **2–3 days** (0.0724 at 2 d, 0.0739 at 3 d), against 0.0769 at lag 0
and rising steadily thereafter to 0.0984 at 7 days and 0.1499 at 14 days. There is therefore no material lagged structure to exploit
at weekly resolution, and the previous rounds' contemporaneous formulation stands.

```
λ_D(d) = λ_C(d) · ρ(d)
log ρ(d) = log ρ̄ + (log ρ₀ − log ρ̄)·exp(−φ·d/7) + δ·d/7
```

| quantity | value | how |
|---|---|---|
| ρ₀ | **0.6022** | 0.35 × log(BMA ratio 39.46/64.95) + 0.40 × log(7-day 39.42/62.85) + 0.25 × log(14-day 37.28/66.92), the same weights as the level |
| realised 4-week ratio | **0.5490** | (245+242+246+276) ÷ (456+445+497+440) = 1 009 ÷ 1 838 |
| province-mix ratio | **0.5460** | Σ (latest-week case share) × (province pooled 2-week death:case): 0.540×0.629 + 0.389×0.474 + 0.054×0.296 + 0.017×0.364 |
| 13-week EWMA (6-wk half-life) | **0.5233** | the previous rounds' sole estimator |
| **ρ̄** | **0.5439** | geometric blend at weights 0.45 / 0.40 / 0.15 |
| δ (drift) | **+0.00442 /wk** | log(0.5460 ÷ 0.5400) × 0.40 — the one-week province-mix shift, damped |
| sd on ρ̄ | **0.065** | √(U_deaths² − U_cases²) = √(0.0805² − 0.0481²) = 0.0646 |
| φ | ~ U(0.30, 1.50) /wk | slowed from U(0.35, 1.60) |
| sd on δ | 0.022 /wk | raised from 0.015 |

ρ₀ sits **above** ρ̄ (0.6022 vs 0.5439), so the transient is downward: **0.102 in log terms**
(log 0.6022 − log 0.5439), of which the `+1` window centre realises **57 %** at the mean
reversion rate φ̄ = 0.90/wk, partly offset by the +0.44 %/wk drift. Median reported death:case by horizon: **0.583, 0.566, 0.561, 0.559** —
coming down from the anchor week's 0.627 but settling **above** the mix-implied 0.546, not at
it, because the mix is still moving.

A plain cross-check that the result is not an artefact of the machinery: the anchor week's
276 deaths against 440 cases is consistent with a stable ratio of ~0.55 applied to the *previous*
week's 497 cases (497 × 0.55 = 273), i.e. with deaths trailing cases by the two to three days the
lag scan finds. On the same reading the `+1` window's deaths should sit near
450 × 0.56 ≈ 252/week — which is what the model produces (255.6).

### 4.5 Reporting-layer events priced into the window

| event | probability | size | where |
|---|---|---|---|
| **`DISRUPT`** — strike + armed-access + province reporting gaps | **0.57** (was 0.55) | 4.5 ± 2.8 % of notifications (clipped 0–15 %) | week `+1` |
| … persisting into `+2` | 0.55 | the same loss | week `+2` |
| … catch-up when it ends | 0.45 of what was lost, weights (0.45, 0.35, 0.20) over the following windows, weight past `+4` dropped | | `+2…+4` |
| backlog / reconciliation release (both metrics) | 0.17 | +10 ± 5 % | any one week |
| **retrospective mortality reconciliation (deaths only)** | **0.07** (was 0.09) | **+220 × lognormal(0, 0.35)**, one week, arrival weights (0.30, 0.27, 0.23, 0.20) | any one week |

`DISRUPT` is **forward-looking** and every piece of its evidence is dated inside the cutoff:
Tshopo sampling 2 of 19 validated suspects and taking no post-mortem swab on 4 December; South
Kivu absent from the national alert table on all five December days; Sud-Ubangi's and
Bas-Uélé's contact indicators "not available" throughout; the Masereka providers' strike leaving
North Kivu's ambulance data 63 % complete on 5 December; the Beni health-zone office paralysed
by a pay protest on 30 November; September/October bonuses unpaid with "general demotivation"
recorded on 5 December; investigation teams refused access by security services (Aero Matari,
5 December); Butuhe, Avakubi and Iga-Barriere points of control still non-functional. It is
lifted a little from last round because the Tshopo sampling collapse is a new, dated, total
stoppage in a province that was fully reporting a week earlier.
A bottom-up check on the 4.5 % central loss: Tshopo is ~1.7 % of national confirmations and lost
roughly a day and a half of case-finding; Bas-Uélé and the two Ubangis together are <1 %;
Haut-Uélé at 3/13 laboratories is ~5.4 % partially affected; a one-day provincial ambulance and
transit gap in North Kivu is ~2 % of national. A plausible central loss of 3–6 %.
Mean weekly reporting multiplier: **0.978, 0.992, 1.012, 1.010** (four-window mean 0.998).

Realised arrival probabilities for the mortality reconciliation: P(step by `+k`) = 0.021, 0.040,
0.056, **0.071**.

### 4.6 Intervention effects: assessed, not assumed

* **Non-pharmaceutical — included, inside `CONTROL_EFFECT`.** A transmission change reaches the
  *reported* confirmed series after about one generation interval (15.3 d) plus the
  onset-to-report delay (median mean 9.9 d, §8), i.e. ~25 days, so the North Kivu package in
  force since 19 October and the burial work of November are already inside the fitted trend and
  are not double-counted. What is still ahead is the ward-level closure the response describes —
  the fall in confirmed patients at beds in every province over 1–5 December, the recovery of
  contact follow-up to 81.3 % nationally and 93.3 % in Ituri, the new community burial and
  mobile-response teams at Beni — which is what `CONTROL_EFFECT` prices at 0.50 × 1.5 %/wk. The
  countervailing non-pharmaceutical facts (ring opening at 56–82 %, household decontamination at
  23–57 %, the closed control points, the Tshopo arrests) are priced in `RESURGENCE_EFFECT` and
  `DISRUPT`.
* **Pharmaceutical — assessed and set to ZERO** (`PHARMA_GROWTH_EFFECT_WK = 0.0`). There is no
  licensed vaccine or therapeutic against Bundibugyo virus (BMC Infect Dis 2026-07-09; US CDC
  MMWR 2026-06-11; ECDC restates it on 2026-12-03). The vaccination programme in the field uses
  a product licensed against a *different* ebolavirus species, is directed at frontline
  providers and listed contacts, and INSP itself records it under "operational research on the
  efficacy of the vaccine against MVE-BDBV" and under a named study. Coverage has grown
  substantially since last round — INSP cumulative totals of 7 495 persons in North Kivu by
  3 December, 6 099 in Haut-Uélé, 4 892 at Bunia and 683 at Mongbwalu, 14 968 in Tshopo — but
  against an estimated ~34 300 true cases (§7) and a population at risk in the millions, and
  with stock repeatedly falling to near zero (North Kivu down to four doses on 3 December;
  Haut-Uélé to zero before 4 000 doses arrived at Durba on 4 December), **no efficacy signal
  against BDBV can emerge inside four weeks**. A zero mean is the honest call; the sensitivity
  table prices a −2 %/wk pharmaceutical effect at **−7.2 %** on the `+4` median, well inside the
  published band.

### 4.7 Ascertainment inside the window

The Numbers forecast **reported** counts, so ascertainment enters only as drift:
`ASCERT_DRIFT_MEAN_DAY = 0.0` — **stable ascertainment assumed** — with sd 0.0024/day, a
symmetric ±1.7 %/wk band at 1 sd. Up: laboratory throughput 443–631 samples/day with Ituri
testing everything received; national contact follow-up back to 81.3 %; a GeneXpert instrument
received and installed in Nord-Ubangi on 3–4 December; North Kivu honouring 21 of 22 ambulance
calls on 5 December. Down: Tshopo's sampling collapse and arrested clinicians; Haut-Uélé at
3/13 laboratories with an alert that could not be investigated for refused access; the Ituri
contact denominator down 62 % in four days; South Kivu absent from the alert table all week;
Sud-Ubangi's and Bas-Uélé's contact indicators unavailable. The two sides are close to
balanced, which is why the mean drift is zero.

### 4.8 Result (medians; all nineteen quantiles are in the CSV)

| metric | type | `+1` (12-13, **8 d**) | `+2` (12-20) | `+3` (12-27) | `+4` (01-03) |
|---|---|---|---|---|---|
| cases | new | **502** [90 %: 413–606] | **443** [345–564] | **449** [328–611] | **446** [299–657] |
| cases | cumulative | **13 260** [13 171–13 364] | **13 705** [13 543–13 895] | **14 156** [13 898–14 472] | **14 604** [14 220–15 100] |
| deaths | new | **292** [240–362] | **251** [191–333] | **252** [179–362] | **250** [162–391] |
| deaths | cumulative | **6 624** [6 572–6 694] | **6 877** [6 777–7 025] | **7 133** [6 970–7 369] | **7 388** [7 144–7 731] |

Because `+1` is eight days, its `new` median is **not** a weekly rate. Divided by the window
exposure and re-expressed per week the medians are: cases **439.6, 443.0, 449.0, 446.0** against
`W_now` = 452.2 and the anchor week's 440; deaths **255.6, 251.0, 251.9, 250.0** against
`W_now` = 272.3 and the anchor week's 276. The case path is flat; the deaths path steps down
about 7 % at `+1` and is then flat, which is the ρ transient (§4.4) and nothing else.

**Interval width.** The 90 % width of `new` cases, as a share of the median, goes
**0.38 → 0.49 → 0.63 → 0.80**; for deaths **0.42 → 0.57 → 0.73 → 0.92**. Four things widen it
with horizon: trend uncertainty compounds linearly in log space; the growth random walk
accumulates as √days; the one-off regime step has more room to act; and the reconciliation
step's arrival probability rises from 0.021 to 0.071. The negative-binomial observation noise is
the only component that does *not* grow. Deaths are wider than cases at every horizon by the
death:case ratio's own dispersion — this round deliberately set to the 0.065 weekly log sd the
data imply (§2.3(3)) — plus the reconciliation tail.

**Joint distribution, not added quantiles.** `new` and `cumulative` come from the same paths: on
every path cumulative = anchor + Σ new. At `+1` that makes each cumulative quantile exactly
anchor + the `new` quantile (verified at all 19 levels for both metrics in `_validate.py`:
cases lo90 13 171 = 12 758 + 413, hi90 13 364 = 12 758 + 606; deaths lo90 6 572 = 6 332 + 240,
hi90 6 694 = 6 332 + 362). At `+2…+4` it does not, and the cases cumulative `+2` hi90 of 13 895
is correctly *less* than 13 364 + 564 = 13 928, because the paths that deliver a high `+1` are
not the paths that deliver a high `+2`. Cumulative quantiles are ≥ the anchor and non-decreasing
across horizons at every level.

### 4.9 Independent benchmarks (`_sensitivity.py` → `_sensitivity.json`)

For the week ending **2027-01-03** (`+4`, centre 4.143 weeks after the anchor week's centre):

| benchmark | cases | deaths |
|---|---|---|
| last week persists | 440 | 276 |
| mean of the last three weeks | 460.7 | 254.7 |
| 3-week trend extrapolated | 429.8 | 362.4 |
| 4-week trend extrapolated | 440.6 | 322.2 |
| 5-week trend extrapolated | 445.1 | 333.6 |
| 6-week trend extrapolated | 418.9 | 295.7 |
| 8-week trend extrapolated | 417.9 | 285.0 |
| 10-week trend extrapolated | 433.9 | 296.4 |
| 13-week trend extrapolated | 429.3 | 283.9 |
| epiforecasts R = 0.985 (30 % CrI centre, data to 2026-11-24) | 427.6 | 268.2 |
| epiforecasts growth rate −0.0015/day | 421.3 | 264.3 |
| epiforecasts R low 0.72 / high 1.36 | 236.1 / 788.1 | 148.1 / 494.3 |
| **this forecast (median)** | **446** | **250** |
| **this forecast (90 % band)** | **299–657** | **162–391** |

For **cases** the median is bracketed from both sides: above the 6-, 8-, 10- and 13-week trend
extrapolations and both epiforecasts readings, below the 3-week mean and the 5-week trend, and
within 1.2 % of the 4-week trend.

For **deaths** the median of 250 sits **below every trend benchmark**, and this is stated rather
than hidden. The reason is that all of those benchmarks extrapolate the *deaths series' own*
slope (+0.7 % to +6.8 %/wk) from the anchor week's 276 while holding nothing else fixed; at
+6.8 %/wk the implied death:case ratio at `+4` would be 362 ÷ 446 = **0.81**, which no province
mix can produce (the highest province ratio in the data is North Kivu's 0.629). The benchmarks
that respect the case curve bracket the forecast correctly: the 3-week mean 254.7, the ratio
applied to the 3-week mean case count (460.7 × 0.549 = 253), and the ratio applied to the
anchor-week case count (440 × 0.549 = 242). My 250 sits inside that 242–255 range, and the
upper half of the published band (hi50 296, hi90 391) covers the persistence and trend readings.
This is the deliberate correction of §2.2's deaths bias: the deaths median is now at the top of
the ratio-consistent range rather than at the bottom (the previous round's `+4` deaths median of
239 would have been 242 on this round's case path), and the relative 90 % width of the deaths
band is 7–9 % greater at `+2…+4` than the previous round's (0.566 / 0.726 / 0.916 against
0.52 / 0.68 / 0.86); at `+1` it is a shade narrower (0.418 against 0.43) only because this
round's `+1` window is eight days rather than seven, which mechanically damps the counting
noise.

**An out-of-sample check on the other external model** (`_externals.json → imperial_check`).
The Imperial/INRB slide of 2026-11-11 (data to 2026-11-08) projected 1 880 new cases
(1 480–2 370) over the following two weeks at 46 % detection. The series delivered **896** new
confirmed cases over 2026-11-08 → 2026-11-22. Read as a projection of *infections*,
1 880 × 0.46 = 864.8 reported-equivalent, a ratio of **1.036**. Read as a projection of
*reported* cases it is 2.1 × too high. The slide does not say which, so it is used only in §7.2
and not as a growth anchor.

### 4.10 Sensitivity (one judgment call at a time, 120 000 paths each)

Deviation of the **`+4` new** median against the 400 000-path base; `BASE2` reproduces the base
exactly at this path count, which is the scale against which the small entries should be read.

| variant | cases | deaths |
|---|---|---|
| BMA only (no external anchors) | −0.2 % | 0.0 % |
| no epiforecasts anchor | +0.2 % | 0.0 % |
| previous round's epiforecasts weight (0.20) | 0.0 % | 0.0 % |
| post-block calibration applied (−0.0098/wk) | −3.6 % | −3.6 % |
| pooled calibration applied (+0.0081/wk) | +3.1 % | +2.8 % |
| level all on the 7-day rate / all on the BMA intercept / all on the 14-day rate | −2.7 % / +0.7 % / +3.6 % | −2.4 % / +0.4 % / +2.8 % |
| previous round's `LEVEL_LOG_SD` (0.060) | 0.0 % | 0.0 % |
| growth se inflate 1.0 / 1.6 | 0.0 % / 0.0 % | 0.0 % / 0.0 % |
| previous round's effect probabilities (0.42 / 0.52) | +0.9 % | +0.8 % |
| **no control effect / control certain at 3 %/wk** | **+2.9 % / −8.1 %** | **+2.8 % / −8.0 %** |
| **no resurgence / resurgence certain at 3 %/wk** | **−2.5 % / +9.0 %** | **−2.4 % / +8.8 %** |
| no disruption / disruption certain and twice as deep | −0.4 % / +2.0 % | −0.8 % / +1.6 % |
| no backlog / backlog twice as likely | −0.2 % / +0.4 % | −0.4 % / +0.4 % |
| no reconciliation step / previous round's (0.09 × 314) / certain | 0.0 % | −0.8 % / 0.0 % / **+7.6 %** |
| **ρ̄ from the EWMA alone (the previous rounds' estimator)** | 0.0 % | **−3.6 %** |
| ρ̄ from the province mix alone / from the realised four weeks alone | 0.0 % | +0.4 % / +0.8 % |
| previous round's `RHO_BAR_SD` (0.035) | 0.0 % | 0.0 % |
| ρ drift ±2 %/wk (mix drift off) | 0.0 % | **+6.0 % / −8.8 %** |
| previous round's reversion rate / effectively no reversion | 0.0 % | 0.0 % / **+7.6 %** |
| no regime step | 0.0 % | 0.0 % |
| ascertainment drift sd doubled | 0.0 % | 0.0 % |
| pharmaceutical effect −2 %/wk | **−7.2 %** | **−7.2 %** |

The two largest levers on the centre remain the near-symmetric pair `CONTROL_EFFECT` /
`RESURGENCE_EFFECT`, which is the right place for this round's uncertainty to sit. The two
calibration variants again **straddle** the base. The deaths-only block makes the §2 decision
auditable: reverting to the previous rounds' EWMA-only target would cut the `+4` deaths median
by **3.6 %**, i.e. roughly a third of the way back toward the bias that has now shown up in four
consecutive rounds, while the remaining 7–9 % lever sits on the ρ drift, which is the quantity
the province-mix evidence actually constrains.

---

## 5. Deliverable 3.2 — Turning points

`forecasts/all/turning_points/2026-12-08_full.csv` — 40 rows. **The probabilities come from the
same 400 000 paths as §4.8, classified individually; the median is never classified on its own.**

### 5.1 Current dynamics, on **new** counts only (never cumulative)

* **New confirmed cases.** Weekly (Saturday-aligned): 503 → 453 → 456 → 445 → 497 → **440**.
  Three-week log slope **−0.56 %/wk**, four-week +0.03, five-week +0.28, six-week −1.18,
  eight-week −1.24, ten-week −0.34, thirteen-week −0.59. The 7-day day-of-week-neutral rate is
  **62.85/day** against 66.92 over 14 days and 65.64 over 28 days: **the short rate is now
  6.1 % below the four-week rate, having been 4.7 % above it last round.**
  **Doubling/halving:** at the central −0.607 %/wk the implied halving time is **114 weeks** —
  flat; no look-back window implies a doubling time under two years in either direction.
  **Rt proxy** at Tg = 15.3 d: **0.987** centrally, 0.988 (3-week), 1.001 (4-week), 0.974
  (6-week), 0.973 (8-week); the external case-based nowcast puts latest R at 0.92–1.05 (30 %
  CrI) and 0.72–1.36 (90 %), and the genome-based estimate at 0.86 for 15 Jun – 27 Sep.
  Realised five-week log sd **U_cases = 0.0481**.
* **New confirmed deaths.** Weekly: 262 → 220 → 245 → 242 → 246 → **276**. Three-week slope
  **+6.79 %/wk**, four-week +3.81, five-week +4.68, six-week +1.68, eight-week +0.78,
  thirteen-week +0.69. The last week is up 12.2 % on the one before. 276 is **15 % above** the
  flat-ratio expectation 440 × 0.549 = 241.5, which is 2.2 Poisson sd — too large to call
  counting noise, and §3.3 locates most of it in the province mix (North Kivu 54 % of the
  latest ECDC week's cases at a 0.629 ratio against Ituri's 0.474) plus the two-to-three-day
  lag behind the previous week's higher case count. Realised five-week log sd
  **U_deaths = 0.0805**, 1.7 × the cases'.

The one-line read: **cases have turned gently down from a twelve-week plateau while deaths have
jumped, and the jump is a province-mix and timing effect rather than a second epidemic wave;
each metric is read on its own series.**

### 5.2 How the probabilities come out of the Numbers distribution

For each path and horizon k the window count is converted to a day-of-week-neutral weekly rate
(dividing by that window's exposure and multiplying by 7 — this is what makes the 8-day `+1`
window comparable with the rest) and the **net** log change at the endpoint is
`r = log(rate_k / W_now)`, with `W_now` = L0 × 7 = **452.2/wk** for cases and `W_now` × ρ₀ =
**272.3/wk** for deaths. The current regime extrapolates as

```
cases   μ_k = g × centre_k ,                            g = log(1 − 0.00607) = −0.006090 /wk
deaths  μ_k = g × centre_k + [log ρ(centre_k) − log ρ₀]
centre_k = weeks from the centre of the anchor week to the centre of window k
         = 1.071, 2.143, 3.143, 4.143      (exact in days; the +1 window is 8 days)
```

giving **μ_cases = −0.0065, −0.0130, −0.0191, −0.0252**. The deaths offset is the ratio's
reversion from ρ₀ = 0.6022 toward ρ̄ = 0.5439 at the mean OU rate φ̄ = 0.90/wk with the
+0.00442/wk drift. Because ρ̄ is estimated from the deaths series and the province mix, a deaths
curve that falls by that much *relative to cases* is the current regime **continuing**, not a
turning point. The offsets are −0.0583, −0.0776, −0.0819, −0.0811, giving
**μ_deaths = −0.0648, −0.0906, −0.1010, −0.1063**.

Classification, mutually exclusive and exhaustive by construction:

```
continued_trend : |r − μ_k| ≤ b_k
reacceleration  : not continued AND r > μ_k + b_k AND r > +θ_k
peak_decline    : not continued AND r < μ_k − b_k AND r < −θ_k
plateau         : everything else (including up-then-down paths, since r is the endpoint)
b_k = max(0.105 + 0.022k, 0.90·U)     θ_k = max(0.115 + 0.027k, 0.90·U)
```

The band definition is held unchanged from previous rounds so the probabilities stay comparable
across the series. The U floor binds for neither metric (0.90 × 0.0481 = 0.043 and
0.90 × 0.0805 = 0.072, both below b₁ = 0.127). Rounding to 2 dp is repaired on the largest
change bin so that `plateau + peak_decline + reacceleration = any_substantial_change` and
`continued_trend = 1 − any_substantial_change` hold **exactly** in the CSV.

**What the bands mean as net level changes of the weekly rate against `W_now`** (`_bands.py`):

**cases**

| horizon | `peak_decline` | `continued_trend` | `plateau` | `reacceleration` |
|---|---|---|---|---|
| +1 | below −13.2 % | −12.5 % … +12.8 % | −13.2 %…−12.5 % and +12.8 %…+15.3 % | above +15.3 % |
| +2 | below −15.5 % | −15.0 % … +14.6 % | −15.5 %…−15.0 % and +14.6 %…+18.4 % | above +18.4 % |
| +3 | below −17.8 % | −17.3 % … +16.4 % | −17.8 %…−17.3 % and +16.4 %…+21.7 % | above +21.7 % |
| +4 | below −20.0 % | −19.6 % … +18.3 % | −20.0 %…−19.6 % and +18.3 %…+25.0 % | above +25.0 % |

**deaths**

| horizon | `peak_decline` | `continued_trend` | `plateau` | `reacceleration` |
|---|---|---|---|---|
| +1 | below −17.5 % | −17.5 % … +6.4 % | +6.4 % … +15.3 % (lower side empty) | above +15.3 % |
| +2 | below −21.3 % | −21.3 % … +6.0 % | +6.0 % … +18.4 % (lower side empty) | above +18.4 % |
| +3 | below −23.8 % | −23.8 % … +7.2 % | +7.2 % … +21.7 % (lower side empty) | above +21.7 % |
| +4 | below −25.9 % | −25.9 % … +9.1 % | +9.1 % … +25.0 % (lower side empty) | above +25.0 % |

Reading the deaths row: a deaths rate that simply *holds* at this week's 276/wk (r = 0) is inside
`continued_trend`, because the band runs from −17.5 % to +6.4 %. `plateau` for deaths is the
band between "a bit above where we are" and "a genuine rebound", and it is wider than the cases'
because the extrapolated deaths regime is further from flat. `plateau` is small for **cases**
(0.04–0.07) because when the current regime is itself nearly flat, "net near-zero change" *is*
the continuing regime and is absorbed by `continued_trend`.

### 5.3 Result

**Cases**

| horizon | μ_k | b_k | median rate ÷ `W_now` | P(rate > now) | continued | any | plateau | peak_decline | reacceleration |
|---|---|---|---|---|---|---|---|---|---|
| +1 | −0.007 | 0.127 | 0.972 | 0.40 | **0.72** | 0.28 | 0.04 | 0.17 | 0.07 |
| +2 | −0.013 | 0.149 | 0.980 | 0.44 | **0.69** | 0.31 | 0.06 | 0.15 | 0.10 |
| +3 | −0.019 | 0.171 | 0.993 | 0.48 | **0.65** | 0.35 | 0.06 | 0.16 | 0.13 |
| +4 | −0.025 | 0.193 | 0.986 | 0.47 | **0.60** | 0.40 | 0.07 | 0.18 | 0.15 |

**Deaths**

| horizon | μ_k | b_k | median rate ÷ `W_now` | P(rate > now) | continued | any | plateau | peak_decline | reacceleration |
|---|---|---|---|---|---|---|---|---|---|
| +1 | −0.065 | 0.127 | 0.939 | 0.30 | **0.72** | 0.28 | 0.09 | 0.13 | 0.06 |
| +2 | −0.091 | 0.149 | 0.922 | 0.30 | **0.64** | 0.36 | 0.12 | 0.17 | 0.07 |
| +3 | −0.101 | 0.171 | 0.925 | 0.35 | **0.60** | 0.40 | 0.14 | 0.16 | 0.10 |
| +4 | −0.106 | 0.193 | 0.918 | 0.37 | **0.56** | 0.44 | 0.13 | 0.19 | 0.12 |

**Reading it.** For cases, `continued_trend` — "the gentle post-plateau decline persists" —
erodes 0.72 → 0.60 across the horizons, the ordinary decay of a point-in-time regime call, and
`reacceleration` rises 0.07 → 0.15 because a flat regime gives a rebound no downtrend to
overcome and the longer the horizon the more room a new focus (Mahagi, Isiro, Watsa, the
2026-12-05 Ituri positivity spike) has to show in the reported curve. `peak_decline` of
0.17 at `+1` is partly the `DISRUPT` term showing through: a `+1` week whose notifications are
suppressed ~2 % on average pushes some paths below μ − b. The spec defines the regimes on the
**reported** series and states that reporting artefacts can legitimately change them, so this is
intended behaviour — it should be read as "a one-in-six chance the *reported* case curve ends
≥13 % below the current level at `+1`", part of which would be Tshopo, South Kivu and the pay
disputes rather than transmission.

For deaths, `continued_trend` is the same 0.72 at `+1` but falls faster (0.56 by `+4`) and the
change mass sits differently: `plateau` is 0.09–0.14 (the "deaths hold above the reverting
ratio" branch) and `peak_decline` 0.13–0.19, while `reacceleration` stays the lowest of any bin
(0.06–0.12) because a deaths rate 15 % above today's would require a ratio of ~0.72 that no
province mix supports. P(deaths rate > now) is 0.30–0.37, i.e. the model gives roughly one
chance in three that deaths do **not** come off this week's level — which is the honest
expression of a week that was 2.2 Poisson sd high.

**The reconciliation counterfactual.** `_sim.json` records the deaths regimes on the 93 % of
paths with no reconciliation step: `continued_trend` 0.732 / 0.656 / 0.609 / 0.565 and
`reacceleration` 0.035 / 0.050 / 0.081 / 0.104, against the published 0.72 / 0.64 / 0.60 / 0.56
and 0.06 / 0.07 / 0.10 / 0.12. So about **0.02 of the published deaths `reacceleration` is the
reporting artefact** and the rest is epidemiological. The transmission-only read is published
alongside for a reader who wants it.

---

## 6. Deliverable 3.3 — Spillover

`forecasts/all/spread/2026-12-08_full.csv` — 80 rows (9 neighbours + `ANY_NEIGHBOUR`, each × 2
events × 4 horizons). Produced by `_spread.py`, 600 000 draws, seed 20261208.

### 6.1 The base rate

Uganda's last confirmed case in this outbreak was **2026-06-21**
(`data/processed/uganda/numerical_data_uganda_cases.csv`, cumulative stuck at 20; its outbreak
was declared over on 2026-07-28 and by WHO on 2026-08-27). **No land-border neighbour has
reported a confirmed BDBV case between then and the anchor — 167 days, 23.857 weeks — while DRC
ran a mean 490.8 confirmed cases a week over that stretch** (12 758 − 1 048 over 167 days).

Two "half events" remain in the window, both importations that crossed or originated in Uganda
and that Uganda did not confirm: the Kenya index case, who transited Kampala by road on
2 October and flew out of Entebbe on 3 October; and Nigeria's index case, who travelled from
Uganda on 3 October and was confirmed in Abuja on 20 October. ECDC's register, re-read at this
cutoff (update of 2026-12-03), still lists only Uganda (20, over), Kenya (9, last case
2026-10-20) and Nigeria (1) outside DRC, plus medical evacuations. **`OBS_EVENTS = 0.60`.**

```
Gamma(1.2, 9.0) prior on the weekly ANY hazard, updated with 0.60 events in 23.857 weeks
κ_raw = (1.2 + 0.60) / (9.0 + 23.857)                        = 0.05478 /week
incidence scaling = (440 / 490.8)^0.65                       = 0.9314
κ     = 1.10 × 0.05478 × 0.9314                              = 0.05613 /week
```

`KAPPA_UPLIFT` is **kept at 1.10**, because the two directions again roughly offset. Up:
record traveller volumes at the points of entry (North Kivu 104 205 on 30 November with 97.4 %
screened; Ituri 164 151 with 97 %); three strategic points of control still non-functional —
**Butuhe, on the North Kivu/Uganda axis, closed since the fatal incident of 26 September, so
that crossing has been without health control of travellers for more than two months**, plus
Avakubi and Iga-Barriere; a response team refused access to a notified body at Aero Matari on
5 December; **Mahagi active again** (it carries the measured Goli crossing, 4 150/wk) and
Aru/Ariwara active to 11-24/11-27; Watsa and Isiro active on the South Sudan axis, Watsa being a
mining focus with heavy labour mobility; and the province mix shifting onto the busiest measured
corridor. Down: Uganda's 19 November package (gathering bans in border districts, mandatory
health assessment and 21-day quarantine for returnees, prosecution for irregular crossing);
Kenya's and Nigeria's chains closed out; the IHR Emergency Committee's Temporary Recommendations
of 25 November naming all nine land-border neighbours in one "substantial connectivity" group at
risk "High" with quarterly reporting obligations; and the DRC incidence scaling itself (×0.931).

### 6.2 Allocation across the nine neighbours

```
λ_i ∝ pressure_i^0.65 × (movement_i × entry_restriction_i)^0.75 × detection_i × exit_leak_i ,
      normalised to κ
```

* **pressure_i** = 440 (the anchor week's national count) × a Dirichlet province share
  (concentration 120) × the share of that province's cases arising in zones adjoining neighbour
  i × a province under-ascertainment multiplier, with two floors.
  **Province centres are now measured** (§3.3): the ECDC weekly increments give North Kivu
  0.540 and Ituri 0.389 in the latest week against 0.495 and 0.443 in the one before; the
  model uses a 0.70/0.30 blend of the two with a 0.002 floor on the provinces that recorded no
  new confirmed case in either week, renormalised:
  **North Kivu 0.523, Ituri 0.403, Haut-Uélé 0.054, Tshopo 0.014, Nord-Ubangi / Bas-Uélé /
  Sud-Ubangi 0.002 each.** Last round's judged centres were Ituri 0.522 / North Kivu 0.422 —
  **the two have swapped.**
  Under-ascertainment multipliers, which convert *reported* cases into **true** border pressure:
  Ituri 1.00, North Kivu 1.15, Haut-Uélé 1.60 (3 of 13 laboratories functional), Tshopo 1.80
  (the 4 December sampling collapse), Bas-Uélé 2.40, Nord-Ubangi 2.80, Sud-Ubangi 2.30 (contact
  data unavailable all week). Their province-weighted average is **1.09**.
  Floors: a general floor of 0.8 % of the national weekly count keeps every neighbour non-zero;
  and a province floor on weekly confirmed-case pressure for Nord-Ubangi, **cut again 4.0 → 2.5**
  because ECDC carries the province at exactly 10 cumulative confirmed cases on all three
  snapshot dates and INSP reports no confirmed case under care on 5 December.
* **border shares**, from the active/silent zone register and §3.3:
  Uganda {**Ituri 0.25** (up from 0.23: Mahagi active again on 2026-12-01 with the Goli crossing,
  Aru and Ariwara active, against Tchomia quiet since 2026-10-29), **North Kivu 0.64** (held:
  Beni, Oicha, Mutwanga, Kyondo, Mabalako, Kalunguta and Musienene all active to 2026-12-05)};
  South Sudan {Ituri 0.11, Haut-Uélé 0.34, Bas-Uélé 0.10}; **Rwanda {North Kivu 0.07}**;
  CAR {Bas-Uélé 0.60, Nord-Ubangi 0.85, Sud-Ubangi 0.40, Haut-Uélé 0.08, Tshopo 0.05};
  Republic of the Congo {Nord-Ubangi 0.15, Sud-Ubangi 0.40, Tshopo 0.15}; Burundi, Tanzania,
  Zambia, Angola: floor only.
* **movement_i** is measured only for Uganda (§1.1, ≈ 30 500 passengers/week, normalised to
  1.00); the other eight are corridor judgments (Rwanda 0.45, Burundi 0.27, South Sudan 0.22,
  Republic of the Congo 0.16, CAR 0.14, Tanzania 0.10, Zambia 0.08, Angola 0.08) and are flagged
  as unmeasured in §6.5.
* **entry_restriction_i** = **Uganda 0.70**, all others 1.00. Held at 0.70: Uganda's measures
  apply at *formal* crossings while the documented failure mode is informal movement, and the
  Butuhe point of control on the DRC side of that axis has been closed for ten weeks.
* **detection_i** = P(an importation becomes an officially confirmed, reported case):
  Uganda 0.86, Rwanda 0.80, Burundi/Tanzania/Zambia 0.55, Republic of the Congo and CAR 0.50,
  Angola 0.45, South Sudan 0.35.
* **exit_leak_i** = P(an infected traveller leaves DRC undetected): CAR 0.95, Republic of the
  Congo 0.85, South Sudan 0.75, Burundi/Tanzania/Zambia/Angola 0.70, Uganda/Rwanda 0.55.
* The **sub-linear exponents** (0.65 on pressure, 0.75 on movement) stop four factors that all
  favour Uganda from putting ~95 % of the hazard on one neighbour, which would contradict WHO's
  25 November assessment that all nine land-border neighbours face "High" risk.

Resulting shares of κ: **Uganda 74.9 %** (was 73.5 %), **Rwanda 10.2 %** (9.4 %),
South Sudan 5.2 % (5.6 %), CAR 3.5 % (4.6 %), Burundi 2.1 %, Republic of the Congo 1.7 %,
Tanzania 1.0 %, Zambia 0.8 %, Angola 0.7 %. Uganda and Rwanda rise because the province mix
moved onto North Kivu; CAR falls further because Nord-Ubangi has now gone a fortnight with no
new confirmed case.

The exposure window opens at the **information cutoff**, not the anchor, so `+1` carries
(7 − 2)/7 = **0.714 weeks** of hazard and `+4` carries 3.714.

### 6.3 Local transmission

```
P_local(k) = Σ_{j≤k} P(first import in week j) × P_onward,i × P(onward case confirmed within k−j weeks)
P_onward : South Sudan 0.40, CAR 0.38, Rep. Congo 0.32, Uganda 0.30, Burundi 0.27,
           Rwanda 0.26, Tanzania 0.22, Zambia 0.20, Angola 0.20
confirm-by-lag : [0.03, 0.20, 0.50, 0.72]
```

Uganda's own experience calibrates `P_onward` (5 of its 20 cases were locally acquired, i.e.
0.25 of cases from 15 importations); it is held at 0.30 because the 21-day quarantine of
returnees with a DRC travel history catches part of an importation before it seeds onward cases.
Kenya calibrates in both directions: eight secondary cases from one importation, but all tested
positive while already in quarantine, so the chain stayed traceable; Nigeria produced none at
all from 44 identified contacts. ECDC's 2026-12-03 statement that secondary transmission
occurred in Uganda and Kenya but not elsewhere is consistent with these values.
`P_local ≤ P_imported` is enforced path-wise and again on the rounded CSV values.

### 6.4 ANY_NEIGHBOUR and the dependence assumption

The nine hazards share **one common lognormal factor** ζ ~ LN(−σ²/2, σ²) with
`SHARED_FACTOR_LOG_SD = 0.45`, applied to every neighbour's λ before the exponential. The
justification is that the nine are driven by the same unobserved things — DRC incidence and its
true-vs-reported gap, regional mobility, the regional screening posture, and a single WHO risk
classification that applies the same obligations to all nine — so they are positively dependent,
and a product of independent survivals would overstate the probability that *at least one*
neighbour sees a case. The factor is lognormal rather than a common Poisson shock because the
uncertainty it represents is multiplicative on the hazard. The result sits strictly inside
`max_i p_i ≤ ANY ≤ min(1, Σ_i p_i)`, checked on the **rounded** CSV values in `_validate.py`:

```
imported_case      max 0.029 / 0.069 / 0.107 / 0.142
                   ANY 0.039 / 0.091 / 0.139 / 0.184
                   Σ   0.041 / 0.094 / 0.144 / 0.194
local_transmission max 0.001 / 0.002 / 0.007 / 0.015
                   ANY 0.001 / 0.003 / 0.010 / 0.020
                   Σ   0.009 / 0.010 / 0.015 / 0.024
```

### 6.5 Result and the drivers I could not assess

| neighbour | imported_case +1 · +2 · +3 · +4 | local_transmission +1 · +2 · +3 · +4 |
|---|---|---|
| **Uganda** | **0.029 · 0.069 · 0.107 · 0.142** | 0.001 · 0.002 · 0.007 · 0.015 |
| Rwanda | 0.004 · 0.010 · 0.015 · 0.021 | 0.001 · 0.001 · 0.001 · 0.002 |
| South Sudan | 0.002 · 0.005 · 0.008 · 0.011 | 0.001 · 0.001 · 0.001 · 0.001 |
| Central African Republic | 0.001 · 0.003 · 0.005 · 0.007 | 0.001 · 0.001 · 0.001 · 0.001 |
| Burundi | 0.001 · 0.002 · 0.003 · 0.004 | 0.001 · 0.001 · 0.001 · 0.001 |
| Republic of the Congo | 0.001 · 0.002 · 0.003 · 0.004 | 0.001 · 0.001 · 0.001 · 0.001 |
| Tanzania | 0.001 · 0.001 · 0.001 · 0.002 | 0.001 · 0.001 · 0.001 · 0.001 |
| Zambia | 0.001 · 0.001 · 0.001 · 0.002 | 0.001 · 0.001 · 0.001 · 0.001 |
| Angola | 0.001 · 0.001 · 0.001 · 0.001 | 0.001 · 0.001 · 0.001 · 0.001 |
| **ANY_NEIGHBOUR** | **0.039 · 0.091 · 0.139 · 0.184** | **0.001 · 0.003 · 0.010 · 0.020** |

No probability is written below 0.001: impossibility is never asserted. ANY_NEIGHBOUR imported
at `+4` falls 0.198 → **0.184** on last round: κ moved 0.0609 → 0.0561, because the extra
event-free week cut κ_raw from 0.0563 to 0.0548 and the incidence scaling fell from 0.984 to
0.931 on the lower anchor week. Within that total, **Rwanda is the one neighbour that rises**
(0.021 at `+4`, from 0.021 — flat in the printed 3 dp but up 8 % in share) and **Uganda holds
almost all of the mass** (74.9 % of κ, up from 73.5 %), both for the same reason: North Kivu has
become the leading province for incidence. **CAR falls again** (0.010 → 0.007) on Nord-Ubangi's
fortnight without a new confirmed case.

**Drivers I could not assess.** (i) Cross-border passenger volumes for the eight neighbours
other than Uganda — the repository's only measured table is DRC→Uganda, so those eight movement
weights are judgments informed only by refugee *stocks*, which are not crossing *flows*;
(ii) informal and river crossings generally, and the Ubangi crossings facing CAR and Republic of
the Congo in particular; (iii) each neighbour's *current* screening and laboratory readiness as
a coverage rate — the WHO grouping of 25 November assigns all nine the same label and publishes
no indicator behind it; (iv) how much of Uganda's formal-crossing restriction is displaced into
informal crossings rather than suppressed — the single biggest uncertainty in the 0.70 entry
factor, and one that the ten-week closure of the Butuhe control point on the DRC side makes
harder, not easier, to judge; (v) the incubation state of any traveller already across a border
at the cutoff; (vi) whether Nigeria's index case was infected in Uganda or in DRC, which is why
that event counts as a fraction; (vii) the epidemiological consequence of the late-November
displacement following the attacks that killed >100; and (viii) what proportion of the
104 205 daily North Kivu travellers of 30 November and the 164 151 in Ituri cross at the three
non-functional control points, which the reports do not break out.

---

## 7. Deliverable 3.4 — Underreporting (present-state nowcast at the anchor 2026-12-05)

`forecasts/all/underreporting/2026-12-08_full.csv` — 6 rows. The quantity is the share of true
cases (by symptom onset) and true deaths (by date of death) **up to 2026-12-05** that is
**never** reported as confirmed. Reports still pending are not underreporting; they are §8.

### 7.1 Deaths: community-death arithmetic, with the excess-mortality floor

```
r_D = f_f · q_f + (1 − f_f) · q_c
```

* `f_f` = share of **true** deaths occurring in care, **N(0.200, 0.045)** truncated [0.08, 0.36],
  up from 0.190. The *reported* facility share over the six daily splits of the anchor week was
  **92 of 250 (36.8 %)**, against the single 31.9 % split that set last round's value. The *true*
  facility share must sit well below the reported one, because facility deaths are nearly all
  confirmed and community deaths are not.
* `q_f` = P(a death in care is reported as a confirmed death), N(0.930, 0.040).
* `q_c` = P(a community death becomes a confirmed death — alert raised **and** body swabbed
  **and** result returned), **N(0.400, 0.150)** truncated [0.10, 0.90], up from 0.390. North
  Kivu — now the province generating 63 % of the deaths — received 77, 68, 80, 80, 88 and 88
  death alerts on 30 November – 5 December and swabbed 69, 58, 75 and 76 bodies on the days it
  reported, i.e. ~0.85 swabs per alert; Ituri completed 263 of 361 burial alerts (73 %) with
  19–23 % swab failures. Against that, Tshopo took **no** post-mortem swab on 4 December and 2
  of 13 on 5 December, Bas-Uélé took 0–11 a day with one day at zero attributed to low community
  engagement, and Haut-Uélé lost one alert to refused access on 5 December. The +0.010 is the
  net of a better-covered dominant province against a worse-covered periphery.
* The draws are re-weighted by a Gaussian likelihood on the **observed community share of
  reported deaths**, centred **0.632** with sd **0.050** (last round 0.630 ± 0.065). The datum is
  158 of the 250 confirmed deaths of 30 November – 5 December; the sd is tightened because **six**
  daily splits now fall inside the anchor week against one last round. It is consistent with
  Africa CDC's data of 5 November that more than 60 % of deaths occur outside health facilities.
* A soft one-sided likelihood on `r_D`, box **[0.36, 1.00]** with softness 0.050 and weight
  **0.35**, from the Reuters satellite-cemetery analysis (Bunia excess deaths >1 000 in early
  November against an official Bunia Ebola toll of 707, i.e. an under-ascertainment factor of at
  most **1.41** and a death reporting rate of at least **0.707** *in Bunia*). It is weighted down
  and applied as a national floor at 0.36 rather than at 0.707 for two stated reasons: excess
  deaths include indirect mortality, and Bunia is the best-covered zone in the country.

Weighted posterior medians: f_f **0.201**, q_c **0.405**, q_f **0.929**, modelled community
share of reported deaths **0.634** (against the 0.632 datum). **`reporting_rate` for deaths
lands at 0.511**, against 0.498 last round. Effective sample size of the weighted posterior:
**162 390 of 400 000**.

### 7.2 Cases: CFR triangulation, then the direct statements and two model-based anchors

```
r_C = r_D × CFR_true / CFR_reported
```

* `CFR_reported` is the **eventual** reported CFR among reported cases, approximated as
  deaths(anchor) ÷ cases(anchor − L) with L ~ U{8,…,16} days. The crude same-day ratio
  6 332 ÷ 12 758 = **0.4963** understates it (deaths are still pending among recent cases); the
  resolved-case ratio 6 332 ÷ (6 332 + 3 596) = **0.6378** overstates it (recoveries are reported
  late). The lag grid runs **0.5167 (L = 8) to 0.5401 (L = 16)**, median **0.5297** — up from
  0.5237 last round, which is the same ratio drift §3.3 locates in the province mix.
* `CFR_true` is the true **population** case fatality, N(0.395, 0.072) truncated [0.25, 0.58],
  **held**, spanning the literature anchors that disagree by ~13 points: EClinicalMedicine's
  meta-analysed historical BDBV CFR of **32.8 % (95 % CI 25.8–40.2)** — an *ascertained* CFR and
  therefore an upper bound on a true population CFR — the BMC/CDC benchmark range of
  **25–51 %**, and the modelled infection fatality ratio **0.46**. Weighted posterior median
  **0.387**. *Tension stated:* the epiforecasts posterior puts the outbreak CFR at 0.49–0.55
  (30 % CrI), which is a deaths-per-*infection* quantity and sits above my whole prior; I do not
  move the prior for it because it is estimated jointly with the very ascertainment quantity it
  would be used to pin down.
* Four likelihoods are then applied to `r_C` directly, all **unchanged** because none of their
  sources moved inside this cutoff (the epiforecasts page has not been refreshed since
  2026-11-27):
  (a) Gaussian centred **0.333**, sd **0.080** — Africa CDC's "30 to 40 percent detected" and
  AP's "only about a third";
  (b) a soft box on **[0.25, 0.50]**, softness 0.055, weight **0.55** — WHO's "two to four times";
  (c) a soft box on **[0.334, 0.698]**, softness 0.070, weight **0.50** — the epiforecasts 90 %
  credible interval of 17 228–36 013 cumulative infections against **12 021** laboratory-confirmed
  cases in the same data (`_externals.py` asserts that this denominator equals the in-repo series
  at 2026-11-24, which it does);
  (d) a soft box on **[0.45, 0.48]**, softness 0.065, weight **0.28** — Imperial College
  London / INRB, via the WHO Member State deck of 2026-11-11, estimating **46 % (45–48 %)** of
  infections detected nationally, down-weighted because its quantity is a share of *infections*
  and the deck publishes no method.
* The community-death datum, the `r_D` floor and the four `r_C` likelihoods are evidence about
  the **same draw**, so a single joint weight is applied and **both metrics are read off the same
  weighted posterior**. That makes r_D ÷ r_C = CFR_reported ÷ CFR_true hold by construction:
  **1.3750 against 0.5297 ÷ 0.3873 = 1.3674**, the 0.6 % gap being the separate weighted
  quantiles of two correlated quantities.

### 7.3 Result

| metric | quantity | lo90 | lo50 | **median** | hi50 | hi90 |
|---|---|---|---|---|---|---|
| cases | reporting_rate | 0.288 | 0.336 | **0.372** | 0.409 | 0.464 |
| cases | underreporting_rate | 0.536 | 0.591 | **0.628** | 0.664 | 0.712 |
| cases | underreporting_factor | 2.15 | 2.44 | **2.69** | 2.97 | 3.47 |
| deaths | reporting_rate | 0.393 | 0.461 | **0.511** | 0.564 | 0.644 |
| deaths | underreporting_rate | 0.356 | 0.436 | **0.489** | 0.539 | 0.607 |
| deaths | underreporting_factor | 1.55 | 1.77 | **1.96** | 2.17 | 2.55 |

The three quantities are monotone transforms of **one** distribution:
`underreporting_rate = 1 − reporting_rate` and `underreporting_factor = 1 / reporting_rate`,
with the bounds swapped (the lo90 of the rate maps from the hi90 of the reporting rate).
Checked at all 19 levels in `_validate.py`.

Implied at the anchor: **≈ 34 300 true cases** against 12 758 reported, **≈ 12 400 true deaths**
against 6 332 reported, an implied true cumulative CFR of **0.361** — inside the
EClinicalMedicine 95 % CI (0.258–0.402) and well below the ascertained 0.496.

Movement against last round is small and in the same direction as before: cases
0.369 → **0.372**, deaths 0.498 → **0.511**. The death rate moves more because two of its three
inputs moved (the facility share and q_c) while the case rate is pinned by four external
likelihoods that did not move at all. My case hi90 of 0.464 still overlaps the epiforecasts
30 % interval for the case reporting rate (0.448–0.534) only at its bottom edge; my median
remains the lower of the two, for the three stated reasons: its quantity is infections rather
than symptomatic cases; the direct agency statements all sit at 2.5–4×; and the in-repo
laboratory evidence points the same way — North Kivu's samples from deaths ran 28–33 % positive
in the anchor week against 10–13 % among new samples from the living, the signature of survivors
going unascertained, which is exactly what makes r_C < r_D.

### 7.4 Signals I could not assess

(i) No serological or capture–recapture study of this outbreak exists in the repository, so
there is no direct estimate of unascertained infections; (ii) `national_cumulative_suspected_cases`
has been blank since early August, so "suspected cases never tested" cannot be quantified
nationally — only the daily alert-investigation lines exist, and in the anchor week South Kivu
was absent from the national alert table on every day and Sud-Ubangi's and Bas-Uélé's contact
indicators were "not available" throughout; (iii) no age/sex breakdown of deaths is published, so
differential ascertainment by group is unassessable; (iv) the **collapse of the contact
denominator** — nationally 39 496 → 28 319 over 1–5 December, with Ituri's listed contacts
falling 17 568 → 6 756 (−62 %) while its follow-up rate rose 84.4 % → 93.3 % — is consistent
with a clean-out of completed 21-day follow-ups *and* with a loss of case-finding reach, and the
repository contains nothing that separates the two; (v) care-seeking avoidance is documented
qualitatively (fear of internment in treatment centres, "disease of shame" stigma and beliefs
that the response seeks money, listed for the Ubangi crossings on 5 December; 18 unauthorised
exits from isolation in Bas-Uélé on 3 December) but never with a denominator; (vi) the Reuters
excess-mortality analysis cannot be decomposed into direct and indirect mortality, which is why
it enters only as a soft floor; (vii) the Africa CDC statement that fewer than 15 % of new cases
come from contact lists measures *detection route*, not ascertainment, and is therefore used in
§8, not here.

---

## 8. Deliverable 3.5 — Late reporting (cohort week 2026-11-30 → 2026-12-06)

`forecasts/all/future_underreporting/2026-12-08_full.csv` — 18 rows.
`current_week_ending = 2026-12-06`, the latest Sunday on or before the forecast date. **The
cohort week ends one day after the anchor** (§0.1): the series stops at 2026-12-05. That does not
bias these fractions, because every quantity here is a *fraction of the cohort* produced by the
delay model and the within-week onset geometry — no observed count for the cohort week enters
the calculation. It does mean the right-truncation is measured to 2026-12-06, so the first day of
the cohort has 6 days of exposure to reporting and the last has 0, exactly as in a round whose
anchor is itself a Sunday.

The cohort is the cases (by symptom onset) and deaths (by date of death) of those seven days
**that will eventually be reported as confirmed** — the recoverable delay only. What never
arrives is §7; the two partition the missing reports with no overlap.

### 8.1 Delay model

**Cases** — a four-component gamma mixture of onset → appearance as a confirmed case:

| component | share | mean (d) | sd (d) | what it is |
|---|---|---|---|---|
| fast | **0.19 ± 0.06** | 4.5 | 2.5 | already a listed contact under follow-up |
| mid | remainder | **8.2** | 4.0 | community alert → investigation → sampling → laboratory |
| slow | **0.25 ± 0.07** | 15.0 | 8.0 | detected only at or after death, or retrospectively |
| reconciliation | 0.05 ± 0.025 | 26.0 | 14.0 | added only at a later data reconciliation |

The *fast* share is **held at 0.19**: Africa CDC's finding that fewer than 15 % of new confirmed
cases arise from known contact lists is unchanged, and the week's two signals offset — national
contact follow-up recovered to 81.3 % and Ituri's to 93.3 %, but the Ituri contact *denominator*
fell 62 % and North Kivu, the province now generating most cases, sat at 71.5 % on 29 November.
The *mid* mean is **held at 8.2 d**: the laboratory leg is sound where the cases are (national
throughput 443–631 samples/day; Ituri testing everything received on 1, 4 and 5 December; the
daily positives still reproduce the series' increments exactly) but weak in the periphery
(Haut-Uélé 3/13 laboratories, Bas-Uélé 9–14 samples a day, Nord-Ubangi 1–10). The *slow* share is
**held at 0.25**: the post-mortem-versus-living positivity gap is where it was a week ago
(28–42 % on samples from deaths against 10–20 % on new samples from the living). Each component
mean carries a lognormal multiplier with log sd **0.27** (raised from 0.26) for the province-level
reporting gaps live in the window — Tshopo sampled 2 of 19 validated suspects on 4 December and
took no post-mortem swab, South Kivu was absent from the national alert table every day, and
Sud-Ubangi and Bas-Uélé carried contact indicators as "not available".

**Deaths** — three components: fast **0.36 ± 0.08** (mean 1.5 d — the person was already a
confirmed case or died in a treatment centre), slow (mean 5.5 d — community death needing a
post-mortem swab, transport and confirmation), reconciliation **0.06** (mean 26 d). The fast
share rises from 0.34 because deaths inside treatment centres were **92 of the 250 confirmed
deaths of 30 November – 5 December (36.8 %)**, six daily splits inside the cohort week, against
the single 31.9 % split that set last round's value. The reconciliation share is cut 0.07 → 0.06
for the reason in §2.3(7).

Within-week onsets are assumed uniform across the seven days (the curve is nearly flat), so a
case with onset on day *j* has (6 − j) days to the cohort week end. Median mean delay:
**cases 9.94 days, deaths 5.18 days** (9.94 and 5.46 last round — deaths get faster because more
of them are now facility deaths).

### 8.2 Result (medians; 90 % intervals in brackets)

| metric | quantity | h | median |
|---|---|---|---|
| cases | unreported_this_week | 0 | **0.853** [0.759 – 0.918] |
| cases | late_report_fraction | +1 | **0.485** [0.362 – 0.571] |
| cases | late_report_fraction | +2 | 0.226 [0.128 – 0.312] |
| cases | late_report_fraction | +3 | 0.077 [0.036 – 0.140] |
| cases | late_report_fraction | +4 | 0.031 [0.011 – 0.064] |
| cases | still_unreported_fraction | +1 | **0.364** [0.216 – 0.542] |
| cases | still_unreported_fraction | +2 | 0.137 [0.060 – 0.259] |
| cases | still_unreported_fraction | +3 | 0.058 [0.019 – 0.137] |
| cases | still_unreported_fraction | +4 | **0.026** [0.006 – 0.075] |
| deaths | unreported_this_week | 0 | **0.555** [0.444 – 0.669] |
| deaths | late_report_fraction | +1 | **0.428** [0.360 – 0.488] |
| deaths | late_report_fraction | +2 | 0.072 [0.023 – 0.156] |
| deaths | late_report_fraction | +3 | 0.019 [0.006 – 0.049] |
| deaths | late_report_fraction | +4 | 0.011 [0.002 – 0.021] |
| deaths | still_unreported_fraction | +1 | **0.120** [0.049 – 0.243] |
| deaths | still_unreported_fraction | +2 | 0.048 [0.013 – 0.099] |
| deaths | still_unreported_fraction | +3 | 0.027 [0.004 – 0.063] |
| deaths | still_unreported_fraction | +4 | **0.015** [0.002 – 0.045] |

The identities `unreported_this_week = Σ late_report_+k + still_unreported_+4` and
`still_unreported_+k = unreported_this_week − Σ_{j≤k} late_report_+j` hold **exactly on every
scenario** (maximum path-wise residual 4.7 × 10⁻¹⁶, printed by `_underreporting.py`). Quantiles
are then taken of the scenarios, so at the median level the first identity is off by **+0.008
(cases)** and **+0.011 (deaths)** — expected, and reported rather than papered over. At every
quantile level `still_unreported` is non-increasing in k and ≤ `unreported_this_week`; enforced
in the writer and checked in `_validate.py`.

### 8.3 Reading

Deaths backfill about twice as fast as cases (mean delay 5.18 d vs 9.94 d) and start from a much
lower right-truncation (0.555 vs 0.853), because a large share of deaths belong to people who
were already confirmed cases or who died inside a treatment centre, whereas a case must first be
found. By `+4`, **97.4 % of the cases that will *ever* be reported and 98.5 % of such deaths have
arrived** — a share of the *eventually reported* cohort, not of the true cohort (§9.3). Against
last round, cases are unchanged at the week end (0.854 → 0.853) and deaths are marginally
**faster** (0.568 → 0.555), entirely because the facility share of reported deaths rose from one
observed day at 31.9 % to six days at 36.8 %.

**Signals I could not assess.** (i) The repository contains no line list, so the delay
distribution cannot be estimated from onset-to-report pairs — it is built from the component
structure above and the operational evidence, not fitted; (ii) no reporting-delay distribution is
published for this outbreak by INSP or WHO; (iii) the reconciliation component's share rests on
three observed events plus ECDC's standing harmonisation note; (iv) whether the Tshopo sampling
stoppage, the Masereka strike and the South Kivu and Sud-Ubangi reporting gaps will produce a
*catch-up release* or a permanent loss is genuinely unknown, and is handled in §4.5 as a 45 %
catch-up rather than being pushed into the delay distribution; (v) how many of the contacts lost
when Ituri's listed total fell 62 % will later surface as community cases or swabbed community
deaths rather than never — the split that decides whether those notifications belong in 3.5 or in
3.4; (vi) the cohort week's own counts are one day short of complete, so no empirical check of
`unreported_this_week` against a later revision of this week is possible at this cutoff.

---

## 9. Cross-deliverable coherence (Step 4)

### 9.1 Numbers ↔ turning points

They come from **one** object: the 400 000-path predictive distribution in `_model.py`. The
Numbers quantiles and the regime probabilities are computed in the same run from the same
`wc_adj` / `wd_adj` arrays; no path is classified by its median. The consistency is visible in
the published numbers: the median weekly rate ÷ `W_now` is 0.972, 0.980, 0.993, 0.986 for cases,
i.e. the median path sits near the centre of the `continued_trend` band (−12.5 % … +12.8 % at
`+1`) at every horizon, and `continued_trend` is correspondingly the modal regime (0.72 → 0.60).
P(rate > `W_now`) is 0.40–0.48, the probabilistic restatement of "flat, a little below the level
estimate, with the `+1` week suppressed slightly by the reporting gaps". For deaths the median
ratio runs 0.939 → 0.918 and P(>now) 0.30–0.37, which is the same ρ transient that produces the
`new` medians of 255.6 → 250.0 per week: the two are the same arithmetic viewed twice.

### 9.2 Numbers ↔ underreporting

The Numbers forecast **reported** counts, so ascertainment enters them only through *change* in
reporting over the window, not through its level. **I assume stable ascertainment**:
`ASCERT_DRIFT_MEAN_DAY = 0` with a symmetric ±1.7 %/wk band at 1 sd (§4.7). The nowcast in §7 is
therefore a statement about the *level* of ascertainment (cases 0.372, deaths 0.511) that is held
constant inside the four weeks, not a correction applied to the Numbers.

The **reported death-to-case relationship is kept consistent with the different ascertainment of
the two metrics**. The model's median reported death:case ratio over the window is 0.583 → 0.559,
against the anchor week's 0.627, the realised four-week 0.549 and the province-mix 0.546. Those
reported ratios are an *ascertainment-weighted* quantity: with r_C = 0.372 and r_D = 0.511, the
implied **true** weekly death:case ratio is 0.549 × (0.372 ÷ 0.511) = **0.400** — and §7
independently reports an implied true cumulative CFR of **0.361** on the cumulative totals. The
10 % gap between the two is larger than last round's 1.7 %, and it is the same fact as §3.3: the
*weekly* ratio has been drifting up with the province mix while the *cumulative* ratio still
carries the whole epidemic, so the current-week true ratio should sit above the cumulative one.
Both sit inside the `CFR_true` prior's support (0.25–0.58). Holding both reporting rates fixed is
what makes the reported ratio stable in the forecast; had I let case ascertainment improve inside
the window, the reported ratio would have had to fall faster than the OU reversion already does,
and the data do not show that.

### 9.3 Late reporting ↔ underreporting

The two partition the missing reports: §7 covers reports that never arrive, §8 the delay among
reports that do. Assuming the cohort's ascertainment matches §7, the implied share of the cohort
week's **true** cases and deaths reported by `+k` is `reporting_rate × (1 − still_unreported_+k)`
(`_underreporting.json → cohort_true_reported_by_k`):

| +k | cases | deaths |
|---|---|---|
| +1 | 0.372 × (1 − 0.364) = **0.236** | 0.511 × (1 − 0.120) = **0.450** |
| +2 | 0.372 × (1 − 0.137) = **0.321** | 0.511 × (1 − 0.048) = **0.487** |
| +3 | 0.372 × (1 − 0.058) = **0.351** | 0.511 × (1 − 0.027) = **0.498** |
| +4 | 0.372 × (1 − 0.026) = **0.362** | 0.511 × (1 − 0.015) = **0.504** |

These are plausible and internally consistent: each converges from below to its all-time
reporting rate (0.372 and 0.511) without crossing it, the convergence is faster for deaths (by
`+2` the cohort's deaths are at 95 % of the long-run rate, cases at 86 %), and the `+1` values are
low in the right way — a week after its own end, only about a quarter of the cohort's true cases
and not quite half of its true deaths are on the books. The deaths figure at `+1` (0.450) is
1.91 × the cases figure (0.236), close to the ratio that the mean delays (5.18 d vs 9.94 d) and
the truncations (0.555 vs 0.853) express. `_validate.py` checks at every horizon that the bridge
value is strictly positive and strictly below the all-time rate.

### 9.4 Late reporting ↔ numbers

Late reports arriving inside the horizon intervals are part of the reported counts in §4. The two
are kept consistent in three places. (i) The §8 delay distribution describes the *steady state*
that the §4 level estimate `L0` already embodies: `L0` is fitted on reported increments, which are
themselves the convolution of true onsets with that delay, so **no extra backlog is added on
top** — doing so would double-count. (ii) What §4 adds beyond the steady state is only the
**departures** from it: the `DISRUPT` suppression of 4.5 % with 45 % catch-up, the 17 % backlog
release and the 7 % mortality reconciliation, and the mean weekly reporting multiplier of 0.978,
0.992, 1.012, 1.010 is the whole of that departure. (iii) **The recent dip is read in the light
of §8.** The dip in question is the case week itself, 497 → 440. §8's component means are *held*
rather than raised because the laboratory leg is demonstrably not the bottleneck where the cases
are: throughput rose to 3 608 samples in the anchor week from 2 745 in the five days before, and
positivity *fell* from 13.2 % to 12.2 %. A backlog-driven dip would show the opposite — flat or
falling throughput with positivity holding. §4 therefore carries the dip inside `L0` (a blend of
the BMA intercept with the 7- and 14-day rates, which lifts the central weekly rate back to 452.2
against the observed 440) rather than adding a pending-confirmation catch-up.
`DISRUPT_CATCHUP = 0.45` matches §8's reading that what the Tshopo stoppage and the province
reporting gaps cost is partly case *finding*, of which only part is recoverable and the rest
belongs in §7. Symmetrically, the +12 % rise in deaths is **not** attributed to a backlog release:
the community share of reported deaths is flat at 0.632 and the province tables locate the rise
in the mix (§3.3), not in a queue clearing.

### 9.5 Spillover ↔ the rest

Same anchor (2026-12-05), same anchor-week national count (440, asserted equal in
`_validate.py`), same province read. The DRC trajectory enters each neighbour's probability in
three explicit places:

1. **Through κ.** The national incidence scaling `(440 / 490.8)^0.65 = 0.931` is taken from the
   same anchor week that sets `L0` in §4, so the anchor week's 10.4 % shortfall against the
   event-free-period mean is a 6.9 % cut in the total spillover hazard — four times larger than
   last round's 1.6 % cut, which is the direct consequence of the case dip in §3.1. The
   probabilities in §6 are conditioned on today's incidence, not on the forecast distribution — a
   deliberate simplification, since the hazard is dominated by the event-free base rate
   (23.9 weeks, 0.6 events) rather than by week-to-week incidence. A `reacceleration` outcome in
   §5 would push κ up in the following rounds; a `peak_decline` would push it down.
2. **Through the province split — and this round it is the same measured split in both
   deliverables.** The ECDC province increments that give North Kivu 0.540 of the latest week's
   cases are what sets `rho_bar` in §4.4 (through the province death:case ratios) *and* what sets
   the Dirichlet centres in §6.2. There is no second, separately judged geography. North Kivu's
   rise feeds Uganda's pressure directly (its border share there, 0.64, is the largest single
   term in the model) and Rwanda's through Kibirizi; Ituri's fall pulls the other way but is
   partly offset by Mahagi's return to the active register; and Nord-Ubangi's fortnight without a
   new confirmed case is what cuts CAR again.
3. **Through the zone-level read that §3.3 and §5.1 share.** Uganda's probability is carried
   mainly by the Mutwanga–Beni–Oicha corridor (the two largest measured crossings, Busunga 9 158
   and Mpondwe 7 326 passengers a week, with the Butuhe control point on that axis closed for ten
   weeks) plus Mahagi, Aru/Ariwara and the Bunia hub, not by Tchomia (quiet since 2026-10-29).
   The `reacceleration` probability of 0.15 at `+4` for cases is, geographically, mostly a
   statement about Beni, Mahagi, Isiro and Watsa — and three of those four **are** border axes,
   which is why Uganda's and Rwanda's shares of κ rose even as the total hazard fell.

Finally, §7's underreporting feeds §6 through the province under-ascertainment multipliers
(Ituri 1.00 up to Nord-Ubangi 2.80), whose province-weighted average is **1.09** — close to what a
uniform under-ascertainment would give from the national case reporting rate, and deliberately
higher where §7's own evidence of ascertainment failure is strongest (Haut-Uélé's 3-of-13
laboratories, Tshopo's sampling collapse, Sud-Ubangi's missing contact data).

---

## 10. What changed this round, and why — summary

| | 2026-12-01 | **2026-12-08** | why |
|---|---|---|---|
| anchor | 11-29: 12 366 / 6 082 | **12-05: 12 758 / 6 332** | six more days of data; the anchor is a Saturday |
| `+1` window | 7 days | **8 days** | the anchor is a Saturday and the horizons are Sundays |
| anchor-week counts | 480 / 250 (Sun weeks) | **440 / 276** (Sat weeks) | cases down 11 %, deaths up 12 % |
| previous `+1`, scored | cases 604 vs 544 (pct 82) | **cases 392 vs 391 (pct 50.5); deaths 250 vs 203 (pct 94.0)** | cases exact, deaths 23 % low |
| death:case ratio target `rho_bar` | 0.5073 (EWMA only) | **0.5439** (0.45 realised-4wk / 0.40 province-mix / 0.15 EWMA) + **0.44 %/wk** drift | four rounds of under-forecast deaths, diagnosed to the EWMA target (§2.2) |
| `RHO_BAR_SD` | 0.035 | **0.065** | set to √(U_d² − U_c²), the dispersion the data show |
| central growth, cases | −0.34 %/wk | **−0.61 %/wk** | the short rate fell below the long rate |
| Rt proxy | 0.993 | **0.987** | |
| `+4` new cases median | 467 (to 12-27) | **446 (to 01-03)**; 449 at 12-27 | −3.9 % for the same week |
| `+4` new deaths median | 239 (to 12-27) | **250 (to 01-03)**; 252 at 12-27 | +5.4 % for the same week, on the new ratio target |
| `U_cases` / `U_deaths` | 0.033 / 0.033 | **0.048 / 0.081** | the two metrics came apart |
| `continued_trend`, cases `+1` | 0.72 | **0.72** | unchanged |
| `continued_trend`, deaths `+4` | 0.59 | **0.56** | a larger ρ transient to traverse |
| province split (incidence) | Ituri 0.522 / NK 0.422 (judged) | **NK 0.540 / Ituri 0.389 (measured)** | ECDC province tables differenced |
| ANY_NEIGHBOUR imported `+4` | 0.198 | **0.184** | one more event-free week and a 10 % lower anchor week |
| Uganda share of κ | 73.5 % | **74.9 %** | the mix moved onto the busiest measured corridor |
| CAR imported `+4` | 0.010 | **0.007** | Nord-Ubangi at 10 cumulative cases on all three ECDC dates |
| case reporting rate | 0.369 | **0.372** | no external likelihood moved |
| death reporting rate | 0.498 | **0.511** | facility share 31.9 % → 36.8 %; q_c 0.390 → 0.400 |
| cases `unreported_this_week` | 0.854 | **0.853** | unchanged |
| deaths `unreported_this_week` | 0.568 | **0.555** | fast share 0.34 → 0.36 on six daily facility splits |

---

## 11. Self-check (`_validate.py`, run on the written CSVs)

```
974 CHECKS PASSED, 0 FAILED
```

* **Headers** exactly as specified for all five files; row counts **16 / 40 / 80 / 6 / 18**.
* **Shared frame** identical everywhere: `forecast_date` 2026-12-08, `anchor_date` 2026-12-05,
  `days_from_anchor` 8/15/22/29, `horizon_date` 2026-12-13, 2026-12-20, 2026-12-27, 2027-01-03;
  `current_week_ending` 2026-12-06 and `horizon_week_ending` = `horizon_date` at the same `+k`.
* **Interval ordering** `lo90 ≤ lo80 ≤ … ≤ median ≤ … ≤ hi90` on every row of Numbers,
  Underreporting and Late reporting.
* **Numbers**: cumulative ≥ anchor and non-decreasing across horizons at every level;
  `+1` cumulative = anchor + `+1` new at all 19 levels for both metrics; all values non-negative
  integers.
* **Turning points**: `continued_trend + any_substantial_change = 1` and
  `any = plateau + peak_decline + reacceleration` exactly, at 2 dp, for both metrics and all four
  horizons; regimes defined on **new** cases and **new** deaths; probabilities taken from the
  Numbers paths; non-monotonicity across horizons permitted and present (cases `peak_decline`
  0.17, 0.15, 0.16, 0.18; deaths `plateau` 0.09, 0.12, 0.14, 0.13).
* **Spillover**: nine land-border neighbours + `ANY_NEIGHBOUR`, DRC never a neighbour row;
  non-decreasing in k; `local ≤ imported` everywhere; `max_i p_i ≤ ANY ≤ min(1, Σ_i p_i)` on the
  rounded values at every horizon for both events; 3 dp.
* **Underreporting**: `underreporting_rate[q] = 1 − reporting_rate[mirror(q)]` and
  `underreporting_factor[q] = 1 / reporting_rate[mirror(q)]` at all 19 levels for both metrics,
  within rounding; `reporting_rate ∈ (0, 1]`; rates 3 dp, factor 2 dp.
* **Late reporting**: identities exact on every scenario (max residual 4.7 × 10⁻¹⁶); median
  identity gaps +0.008 (cases) and +0.011 (deaths), reported; `still_unreported` non-increasing in
  k and ≤ `unreported_this_week` at every quantile level; all fractions in [0, 1], 3 dp.
* **Step-4 relationships**: §9.1 (one distribution, verified by construction in `_model.py`),
  §9.2 (stable ascertainment asserted in `_validate.py`; reported death:case consistent with
  r_C ≠ r_D, checked as r_D/r_C = CFR_rep/CFR_true within 0.02), §9.3 (the implied cohort-reported
  shares checked to converge to but not cross the all-time rates), §9.4 (no double-counted
  backlog; the dip read through §8 and through the laboratory line), §9.5 (same anchor, same
  measured province split in Numbers and Spillover, hazard scaled by the same anchor-week count,
  asserted equal).
* **External inputs**: `_validate.py` re-asserts that every ECDC province snapshot reproduces the
  in-repo national series on its date, that the Numbers `rho_bar` uses the externals' province-mix
  ratio, and that the ρ drift equals the externals' one-week mix shift times the stated damping.
* **Traceability**: every CSV value is produced by one of the scripts in §1.4 from the parameters
  named in §4–§8; every current-outbreak figure traces to
  `data/processed/DRC_numerical_data_daily.csv`, `data/processed/uganda/`,
  `data/spread-summaries/`, `data/context-summaries/`, `data/npi-summaries/`,
  `data/pharma-summaries/` or `data/raw/bdbv2026_mobility_data/`; every web input is cited with a
  URL or outlet and a date in §1.2, and all arithmetic done on web inputs is in `_externals.py`.
