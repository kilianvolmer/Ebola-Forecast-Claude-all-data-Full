# 2026 Bundibugyo virus disease, DR Congo — combined five-deliverable forecast
### forecast_date 2026-12-01 · information cutoff 2026-12-01T01:00Z · anchor 2026-11-29

The five deliverables are produced in **one pass on one shared frame**. The Numbers
distribution and the turning-point probabilities are read off the **same 400 000 simulated
paths**; the underreporting nowcast and the late-reporting backfill are the two halves of one
partition of the missing reports and are computed in one script from one posterior; the
spillover table is scaled by the same anchor-week incidence and allocated by the same
province / health-zone read that drives the Numbers.

---

## 0. The frame (derived once, reused everywhere)

Produced by `reasoning/code/2026-12-01_all-forecast-full_frame.py` → `_frame.json`.

| item | value | how |
|---|---|---|
| `forecast_date` | **2026-12-01** | pipeline runtime contract |
| information cutoff | **2026-12-01T01:00Z** | shared issue time; nothing published later is used |
| `anchor_date` | **2026-11-29** | latest date ≤ cutoff on which `data/processed/DRC_numerical_data_daily.csv` reports either cumulative confirmed cases or deaths |
| anchor, cases | **12 366** | `national_cumulative_confirmed_cases` on 2026-11-29 |
| anchor, deaths | **6 082** | `national_cumulative_confirmed_deaths` on 2026-11-29 |
| horizons `+1..+4` | **2026-12-06, 2026-12-13, 2026-12-20, 2026-12-27** | the first four Sundays strictly after `forecast_date` (2026-12-01 is a Tuesday) |
| `days_from_anchor` | **7, 14, 21, 28** | 2026-11-29 → each horizon |
| window lengths | **7, 7, 7, 7** days | the anchor is itself a Sunday, so the `+1` bridging interval is exactly one week |
| day-of-week exposures | cases and deaths **7.002, 7.002, 7.002, 7.002** | day-of-week factors shrunk 70 % toward 1; a whole week is very nearly neutral by construction |
| `current_week_ending` | **2026-11-29** | latest Sunday ≤ `forecast_date`; **equal to `anchor_date` this round**; cohort week 2026-11-23 … 2026-11-29 |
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

**This round's frame is unusually clean**: the anchor falls on a Sunday, so all four windows are
exactly seven days, `days_from_anchor` is 7/14/21/28, `current_week_ending` coincides with
`anchor_date`, and the weekly windows used for the trend read line up exactly with the forecast
windows. No bridging-interval arithmetic is needed anywhere.

---

## 1. Sources

### 1.1 Current-outbreak counts — in-repo only

* `data/processed/DRC_numerical_data_daily.csv` — **the reference for every count in this
  forecast**. Last row 2026-11-29: **12 366 confirmed cases, 6 082 confirmed deaths**, 3 421
  recovered, 1 194 suspected cases in isolation. The series is unrevised at the previous
  round's anchor (2026-11-20 is still 11 762 / 5 775), so no restatement has to be absorbed.
* `data/processed/uganda/numerical_data_uganda_cases.csv` — Uganda's May–July 2026 cases in
  this outbreak: cumulative 20 confirmed, **last new case 2026-06-21**, dashboard as of
  2026-07-28. This fixes the spillover base rate.
* `data/processed/uganda/numerical_data_uganda_numerical_values.csv` — Uganda's 2026-07-21/28
  snapshot: 20 cases, **15 imported / 5 local**, 2 deaths, 18 recoveries, 831 contacts listed,
  2 105 inbound and 1 714 outbound travellers, 5 465 travellers screened. The 15:5
  imported:local split calibrates `P_onward` for Uganda.
* `data/spread-summaries/spread_summary.json` — the active / silent / ended register of 98
  locations (59 active at the cutoff), which gives the border geography of §3.3 and §6.2.
* `data/context-summaries/context_summary.json`, `data/npi-summaries/npi_summary.json`,
  `data/pharma-summaries/pharma_summary.json` — the daily INSP / Africa CDC / WHO operational
  record quoted throughout §3–§8 (laboratory throughput and positivity, burial and swabbing
  completion, contact follow-up, community-death split, bed occupancy, strikes, access,
  vaccination). In-repo INSP reports now run through **data of 2026-11-29** (screened
  2026-12-01); the AfroWHO series stops at data of 2026-11-15.
* `data/web_research/{acceptance,effectiveness,other_findings,flexible}_summary.json` — the
  screened public record, every item carrying its outlet, URL and publication date; the latest
  sources in it are published 2026-11-30 and 2026-12-01, inside the cutoff.
* `data/raw/bdbv2026_mobility_data/` with `data/processed/README_bdbv2026_mobility_data.md` —
  the only **measured** cross-border volumes in the repository: DRC→Uganda point-of-entry
  passengers, 7 health zones, ≈ **30 500 per week** (Kamango/Busunga 9 158, Mutwanga/Mpondwe
  7 326, Mahagi/Goli 4 150, Aru/Vurra 3 964, Ariwara/Odramacaku 3 137, Boga/Ntoroko 1 846,
  Binza/Busanza 919; Ituri 13 097, North Kivu 17 403). Retrieved 2026-05-18.
* `reasoning/2026-11-24_all-forecast-full.md` and `forecasts/all/*/2026-11-24_full.csv` — the
  previous round, treated as a prior to be **scored**, not copied (§2).

### 1.2 Method, parameter and context inputs from the web (cited; no current-outbreak count taken from them)

| input | used for | source, date |
|---|---|---|
| epiforecasts **BVDOutbreakSize** posterior, **data as of 2026-11-24**, page last updated 2026-11-27, retrieved 2026-12-01 (and re-read directly at the cutoff) | external growth anchor (§4.1), underreporting box (§7.2), benchmark (§4.9) | https://epiforecasts.io/BVDOutbreakSize/stable/estimates/summary ; release DOI 10.5281/zenodo.23588453 |
| **Imperial College London / INRB** modelled Rt, ascertainment and two-week projections, data as of 2026-11-08 | underreporting likelihood (§7.2) and an out-of-sample check (§4.9) | WHO Member State briefing deck, 2026-11-11, https://apps.who.int/gb/MSPI/pdf_files/2026/11/Item1_11-11.pdf |
| gamma generation time **mean 15.3 d, SD 9.3** | the Rt proxy and R-based benchmarks | New Microbes and New Infections, 2026-06-12; INRB/INSP zone-invasion model, 2026-07-13 |
| **phylodynamic R**: P1 1.94, P2 1.27, P3 (15 Jun – 27 Sep) 0.86 (0.73–0.99), 0.70 after 1 Aug | independent benchmark | Virological.org, INRB Kinshasa-led consortium, posted 2026-10-25 (838 genomes to 2026-10-05) |
| **EClinicalMedicine** meta-analysed historical BDBV CFR **32.8 % (95 % CI 25.8–40.2)** | `CFR_true` prior (§7.2) | EClinicalMedicine, 2026-09-03 |
| BMC Infect Dis scoping review: historical BDBV CFR **25–51 %**; no licensed vaccine or therapeutic for BDBV | `CFR_true` prior; pharmaceutical effect = 0 (§4.6) | BMC Infectious Diseases, 2026-07-09; US CDC MMWR, 2026-06-11 (25–50 %) |
| modelled **IFR 0.46**, R0 2.63 | upper end of `CFR_true`; context | medRxiv 10.64898/2026.09.29.26364338, posted 2026-10-05 |
| WHO "true scale **two to four times** official figures"; Africa CDC "only **30 to 40 percent** of cases detected"; AP "confirmed cases are only about **a third**" | direct likelihoods on the case reporting rate (§7.2) | STAT/AP 2026-07-22; AP 2026-08-21 and 2026-09-02; restated by Reuters via Daily Maverick 2026-11-29 |
| Africa CDC data of **2026-11-05**: **more than 60 %** of deaths occur outside health facilities and **fewer than 15 %** of new confirmed cases come from known contact lists | community-death datum (§7.1) and the "fast" share of the delay mixture (§8.1) | Reuters via The Business Standard 2026-11-23 and via Daily Maverick 2026-11-29 |
| **Reuters satellite-cemetery excess-mortality analysis**: Bunia excess deaths >1 000 in early November against an official Bunia Ebola toll of **707**; Mongbwalu excess 25 % above the official toll by August at the largest cemetery alone | a soft one-sided floor on the **death** reporting rate (§7.1) | Reuters via The Business Standard 2026-11-23; via Daily Maverick 2026-11-29 |
| US CDC CFA scenario assessment: **Scenario C most likely, moderate confidence**, indicators as of 2026-10-30, page unchanged at the cutoff (published/updated 2026-11-02) | sanity check on the central trend and on `CONTROL_EFFECT` (§4.6) | https://www.cdc.gov/cfa-qualitative-assessments/php/data-research/eboladrc2026-scenarioassessment.html |
| **Third IHR Emergency Committee**, meeting 2026-11-17, PHEIC maintained 2026-11-18, **Temporary Recommendations dated 2026-11-25 and published 2026-11-27**: five risk groups, with **all nine DRC land-border neighbours in group 3, risk "High"**; Uganda moved out of the affected-State category | the regional risk posture (§6), `entry_restriction` and neighbour preparedness | WHO Temporary Recommendations PDF 2026-11-25; WHO news release 2026-11-27; via ReliefWeb 2026-11-27 |
| WHO EC chaired by Lucille Blumberg "deeply concerned by continued transmission and the high death toll" | qualitative check on `RESURGENCE_EFFECT` (§4.1) | AP via Philadelphia Inquirer 2026-11-30; Euronews/AFP 2026-11-30 |
| **>100 killed in late-November attacks**: ≥44 civilians in Ituri (IS-linked), 66 in North Kivu (ADF, incl. 3 health workers); staff evacuated from an Ituri hospital; MONUSCO escorting health workers in Bunia; WHO verifies **≥94 attacks on health care since 17 May 2026**; DRC Health Cluster records **96 attacks Jan–Oct 2026** (39 structures, 21 ambulances) | `RESURGENCE_EFFECT`, `DISRUPT`, `exit_leak` (§4.1, §4.5, §6.2) | Euronews/AFP 2026-11-30; AP via Philadelphia Inquirer 2026-11-30; WHO news release 2026-11-27; Health Cluster DRC bulletin via ReliefWeb 2026-11-30 |
| **ACLED**: >half of 2026 ADF activity in Mambasa territory (>700 civilian deaths); 16 ADF events in Haut-Uele since March 2026 against one before; new strongholds in Lubero; spread into Tshopo; mining-site activity double all previous years combined | geography of `RESURGENCE_EFFECT` and the Watsa/Durba mobility read (§6.2) | ACLED expert comment, 2026-11-26 |
| Beni health zone: **187 active cases** on data to 2026-11-25, the highest of North Kivu's 18 affected zones; an additional treatment centre requested | province split (§6.2), `RESURGENCE_EFFECT` | ACP 2026-11-28; CongoQuotidien 2026-11-25 |
| Butembo and Katwa zones report a **favourable trend** at a 2026-11-25 briefing; community-based safe-burial teams trained in eight Butembo health areas; **Tchomia 26 days with no new case** on 2026-11-30 | `CONTROL_EFFECT` (§4.1), Uganda border share (§6.2) | Radio Moto 2026-11-25; ACP 2026-11-30 |
| UNHCR DRC refugee dashboard, October 2026: **1 320 375** Congolese refugees and asylum-seekers in the region (Uganda 658 984, Burundi 148 489, Rwanda 45 432, Zambia 42 667); Ugandan reception centres at ~190 % of capacity | `movement` weights (§6.2) | UNHCR via ReliefWeb, posted 2026-11-30 |
| Gavi advance purchase commitment with the Serum Institute of India for **1.5 m doses** of the ChAdOx1 BDBV candidate, conditional on trial success; Uganda opened a Moderna mRNA BDBV Phase 1 trial on 2026-11-27; results expected early 2027 | pharmaceutical effect assessed and set to **zero** (§4.6) | Al Jazeera with AFP 2026-11-28; AFP via Free Malaysia Today 2026-12-01 |
| MSF six-month verdict (2026-11-12): unpaid and untrained responders, idle ambulances, chronically understaffed surveillance | `DISRUPT` and ascertainment (§4.5, §4.7) | Radio Okapi 2026-11-13; Actualite.cd 2026-11-14; restated by AP 2026-11-30 |

Two searches run at the cutoff found **no confirmed BDBV case in any DRC land-border
neighbour** since Uganda's last case of 2026-06-21; ECDC's event register for this outbreak
lists only Uganda (over), Kenya (last case 2026-10-20) and Nigeria (one case, 2026-10-20)
outside DRC, plus medical evacuations.

### 1.3 Safety boundary

Everything used here is population-level: reported counts, aggregate laboratory throughput and
positivity, burial and contact-follow-up completion rates, bed occupancy, published
epidemiological parameters (CFR, IFR, generation time, R), reporting-delay structure, mobility
and refugee volumes, and public response / access / security context. No laboratory method,
sampling or handling procedure, diagnostic protocol, clinical management, dose or regimen, or
experimental design is used, summarised or stored, and none is needed for any quantity in the
five CSVs. Where an in-repo summary or a web source mixes operational detail with a
population-level finding, only the finding is used — for example, the 2026-11-30 ACP report
from Beni is used only for the population-level statement that a treatment centre reports more
cures than deaths and that most patients now arrive early; its clinical content is not used,
summarised or stored. Items whose substance is operational biology (for example the EBO-BOOST
antibody-titre item in `flexible_summary.json`) are skipped entirely rather than partially read.

### 1.4 Code (all under `reasoning/code/`, prefix `2026-12-01_all-forecast-full_`)

| script | output | what it does |
|---|---|---|
| `_frame.py` | `_frame.json` | the shared frame; day-of-week factors; weekly windows; NB log-linear fits over seven look-back windows and the BMA; log-slopes; realised log sd; death:case ratios (flat and EWMA); recent increments and the isolation census |
| `_score_prior.py` | `_score_prior.json` | scores every previous round's `new` rows against the series as it now stands; the calibration regression |
| `_model.py` | `forecasts/all/numbers/…`, `forecasts/all/turning_points/…`, `_sim.json` | **3.1 and 3.2 from one 400 000-path simulation** |
| `_sensitivity.py` | `_sensitivity.json` | 31 one-at-a-time variants of the named judgment calls, plus independent benchmarks for the `+4` week |
| `_bands.py` | `_bands.json` | the turning-point bands expressed as net level changes; Rt proxies; the interval-width table |
| `_spread.py` | `forecasts/all/spread/…`, `_spread.json` | **3.3** |
| `_underreporting.py` | `forecasts/all/underreporting/…`, `forecasts/all/future_underreporting/…`, `_underreporting.json` | **3.4 and 3.5**, and the bridge between them |
| `_externals.py` | `_externals.json` | the external-benchmark arithmetic quoted in §2, §4.9 and §7 |
| `_validate.py` | `_validate.json` | the self-check, run on the written CSVs |

Run with `/usr/local/bin/python3.13` (the interpreter that carries numpy here; scipy is not
installed and is not used). Seeds: **20261201** everywhere; `N_PATHS = 400 000` for 3.1/3.2
(120 000 for the sensitivity variants), 600 000 for 3.3, 400 000 posterior draws for 3.4 and
60 000 delay scenarios for 3.5.

---

## 2. Scoring the previous rounds, and what changed as a result

### 2.1 The score (`_score_prior.py` → `_score_prior.json`)

Every `type = new` row of the rounds 2026-09-29 … 2026-11-24 is compared with the series as it
now stands. `+1` rows are the anchor→horizon bridging interval, `+k ≥ 2` the 7 days ending
`horizon_date`; partial windows are scaled by their elapsed **day-of-week exposure** share and
scored only at ≥ 0.80 elapsed. **68 horizons scored**, and because the anchor is a Sunday this
round every window that has opened is fully elapsed — there are **no provisional rows**.

```
all 68      mean percentile 63.5   median 71.2   90% coverage 0.941   median obs/median 1.108
  cases 34  mean 63.0   coverage 1.000   median ratio 1.131
  deaths 34 mean 64.0   coverage 0.882   median ratio 1.106
  +1  20    mean 65.5   cov 0.950   ratio 1.079
  +2  18    mean 62.4   cov 0.944   ratio 1.105
  +3  16    mean 63.9   cov 0.938   ratio 1.152
  +4  14    mean 61.5   cov 0.929   ratio 1.157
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
| 2026-11-10 | 6 | 65.4 | 1.00 | 1.077 |
| 2026-11-17 | 4 | 63.2 | 1.00 | 1.093 |
| **2026-11-24** | **2** | **76.0** | **1.00** | **1.110** |

**The previous round (2026-11-24) in full.** Its `+1` window (2026-11-20 → 2026-11-29) is now
complete. Published medians 544 cases and 289 deaths; observed **604** and **307**
(`_externals.json → previous_round_plus1`):

| metric | published median | observed | ratio | percentile |
|---|---|---|---|---|
| cases | 544 | **604** | **1.110** | 81.9 |
| deaths | 289 | **307** | **1.062** | 70.0 |

Both inside the published 90 % band (449–656 and 238–364), both above the median, cases close
to the `hi70` level of 612. Its **turning-point** calls resolve as `continued_trend` for both
metrics, the bin it weighted 0.71: for cases the realised weekly-equivalent rate is
604 ÷ 9.000 × 7 = **469.8** against `W_now` = 442.7, so r = log(469.8/442.7) = **+0.059**, and
|r − μ₊₁| = |0.059 − (−0.012)| = 0.071 < b₁ = 0.127; for deaths 307 ÷ 9.012 × 7 = **238.5**
against `W_now` = 241.0 gives r = **−0.010**, |r − μ| = |−0.010 + 0.058| = 0.048 < 0.127. Both
land in the modal bin, and in both cases the realised value sits in the **upper** part of the
`continued_trend` band for cases and the middle for deaths.

Its **spillover** call was borne out for the twenty-third consecutive week: ANY_NEIGHBOUR
imported at `+1` was 0.042 and **no land-border neighbour reported a confirmed BDBV case**
between the cutoff and 2026-11-29.

Its **underreporting** and **late-reporting** calls cannot be scored — no ground truth exists —
but the two external anchors that bear on them both moved **against** the low case reporting
rate it published (0.345): epiforecasts' 30 % credible interval for cumulative infections now
implies a case reporting rate of **0.448–0.534** (`_externals.json`), and the
Imperial/INRB slide of 2026-11-11 puts detection at **46 % (45–48 %)** of infections. §7.2
responds.

### 2.2 The calibration regression, and why I again apply **no** growth shift

Regressing `log(observed ÷ published median)` on weeks from the round's anchor to the window
centre, with round fixed effects:

| metric | pooled b (/wk) | post-block (rounds ≥ 2026-10-27) |
|---|---|---|
| cases | **+0.0080** | **−0.0173** (16 windows) |
| deaths | **+0.0329** | **+0.0030** |

Round intercepts, cases: +0.290, +0.202, +0.131, −0.045, −0.137, −0.118, **+0.044, +0.044,
+0.100**; deaths: +0.265, +0.140, +0.120, +0.057, −0.206, −0.208, **+0.033, +0.015, +0.042**.

Two things have changed since last round. First, the post-block slope that was **−0.1008**/wk
for cases a week ago is now **−0.0173**/wk: it was dominated by the two rounds (2026-10-27,
2026-11-03) that extrapolated a decline into weeks that turned out flat, and four more windows
have diluted it almost to zero. Second, the **round intercepts of the last three rounds are
all positive** (+0.044, +0.044, +0.100 for cases), i.e. those rounds published medians roughly
4–10 % below what arrived. So the durable finding is not a slope bias but a **level** bias: the
level estimator was anchored too far back while the short rate stopped falling.

**`CALIB_GROWTH_SHIFT_WK = 0.0` again**, and no mechanical level shift, because the sign of the
intercept block flips (the three rounds before these were −0.045, −0.137, −0.118) and I will
not take a level correction from five within-round degrees of freedom. The sensitivity table
prices both candidate shifts: the post-block slope would move the `+4` median **−6.2 %**, the
pooled slope **+2.8 %** — both now small enough that the choice is no longer the dominant lever
it was last round. Instead the lesson is implemented **structurally**, in two named places:

1. **The level estimator is re-weighted toward the most recent week** (§4.2:
   `W_LEVEL_7D` 0.35 → **0.40**, `W_LEVEL_BMA` 0.40 → **0.35**). Sensitivity: the old weights
   would give a `+4` median 0.4 % lower; the extreme "all on the 7-day rate" +2.4 %.
2. **The reporting-suppression term is cut** (§4.5: `P_DISRUPT` 0.65 → **0.55**, loss
   6.0 ± 3.5 % → **4.5 ± 2.8 %**), because the single largest stoppage behind last round's
   value — the Butembo/Katwa/Musienene dry strike — is reported settled.

### 2.3 Seven changes carried into this round

1. **No growth recalibration** (§2.2) — unchanged, now on 68 scored horizons.
2. **The level estimator leans on the last seven days** (§2.2, §4.2), the structural answer to
   three consecutive rounds of positive intercepts.
3. **The epiforecasts anchor has turned slightly negative**: its latest growth rate moved from
   −0.010…+0.011/day (data to 2026-11-18, 60 % CrI) to **−0.006…+0.003/day** (data to
   2026-11-24, 30 % CrI), so the anchor's centre falls from +0.35 %/wk to **−1.05 %/wk** and its
   latest R to **0.92–1.05** (30 % CrI) — the first snapshot in the series whose 30 % interval
   for R lies almost entirely below one. Weight held at 0.20; its sd trimmed from the implied
   0.100/wk to **0.075**/wk (last round 0.070) because its joint fit now **passes** convergence
   with warnings rather than failing.
4. **The named one-sided effects tilt toward resurgence**: `P_CONTROL` 0.50 → **0.42** and
   `P_RESURGENCE` 0.42 → **0.52**, sizes ±1.4 → **±1.5 %/wk**, because the week's evidence moved
   that way (§3.4, §4.1): weekly cases 442 → 454 → **480**, national positivity back to
   11–13 %, North Kivu's confirmed patients at beds 148 → **185** across 24–29 November, Beni at
   187 active cases, contact follow-up down to 74.4 %, and a sharp escalation of armed violence.
5. **`DISRUPT` is cut** (§4.5, §2.2) and `P_BACKLOG` 0.18 → **0.17**.
6. **`P_HARMON_STEP` 0.11 → 0.09.** The Ituri +314 mortality harmonisation still has not landed
   and nine further SitReps have been published on the un-harmonised basis; the only standing
   argument the other way (Contagion Live, 2026-11-22, suspected cases and deaths "temporarily
   excluded… pending data standardisation") is now nine days old with no repetition. The
   Bayesian update of 0.11 against its own first-week arrival weight gives
   0.11 × 0.70 ÷ (1 − 0.11 × 0.30) = **0.0796**; 0.09 splits that against the standing mechanism.
7. **Underreporting moves up for both metrics** (§7): the case reporting rate 0.345 → **0.369**
   and the death reporting rate 0.475 → **0.498**, on three new pieces of evidence — the
   Imperial/INRB 46 % detection estimate, the widened-and-raised epiforecasts interval, and the
   Reuters satellite excess-mortality read at Bunia, which bounds the death reporting rate away
   from the bottom of the range in the best-covered zone. The community-death datum rises
   0.605 → **0.630**, and the late-reporting "fast" shares fall (cases 0.22 → 0.19, deaths
   0.37 → 0.34) on Africa CDC's "fewer than 15 % of new confirmed cases from known contact
   lists" and on facility deaths being 15 of 47 on 2026-11-27.

---

## 3. Current state — the read that drives everything

### 3.1 Seven-day windows ending Sunday (identical to the forecast windows)

| week ending | confirmed cases | confirmed deaths | deaths ÷ cases |
|---|---|---|---|
| 2026-09-06 | 586 | 276 | 0.471 |
| 2026-09-13 | 572 | 284 | 0.497 |
| 2026-09-20 | 475 | 222 | 0.467 |
| 2026-09-27 | 383 | 192 | 0.501 |
| 2026-10-04 | 487 | 224 | 0.460 |
| 2026-10-11 | 463 | 233 | 0.503 |
| 2026-10-18 | 486 | 221 | 0.455 |
| 2026-10-25 | 508 | 285 | 0.561 |
| 2026-11-01 | 472 | 239 | 0.506 |
| 2026-11-08 | 458 | 228 | 0.498 |
| 2026-11-15 | 442 | 239 | 0.541 |
| 2026-11-22 | 454 | 239 | 0.526 |
| **2026-11-29** | **480** | **250** | **0.521** |

Log-slopes of the weekly counts (`_frame.json → slopes`):

| window | cases | deaths |
|---|---|---|
| 3 weeks | **+4.21 %/wk** | +2.28 %/wk |
| 4 weeks | +1.69 | +2.80 |
| 5 weeks | +0.25 | +1.38 |
| 6 weeks | −1.24 | −1.72 |
| 8 weeks | −0.64 | +0.70 |
| 10 weeks | +0.64 | +1.76 |
| 13 weeks | −1.13 | −0.17 |

Day-of-week-neutral rates at the anchor: cases **68.55/day** over 7 d, **66.70** over 14 d,
65.51 over 21 d, 65.48 over 28 d, 65.87 over 35 d; deaths 35.71, 34.92, 34.66, 34.14, 34.14.
Realised five-week log sd of the weekly counts: **U_cases = 0.0325, U_deaths = 0.0326** — the
lowest of any round so far, and almost identical between the metrics.

**The headline fact of this round: the plateau has tilted up.** The weekly case count has risen
for two consecutive weeks (442 → 454 → **480**) and is the highest since the 508 of the week to
2026-10-25; the 7-day rate now stands **4.7 % above** the 28-day rate, having been 0.9 % *below*
it last round. Deaths follow (239 → 239 → **250**). Against that: 480 is only +1.3 standard
deviations above the five-week mean of 461.2, and the Poisson standard deviation on 480 alone
is 21.9 (4.6 %), so one week of +5.7 % is **not** on its own a regime change — which is exactly
what the BMA and the turning-point bands encode.

### 3.2 Is the upturn real? What the laboratory line says

National samples analysed and positives, from INSP's daily laboratory line (in-repo summaries):

| date | samples | positive | positivity | series increment |
|---|---|---|---|---|
| 2026-11-24 | 514 | 66 | 12.8 % (INSP prints 12.4 %) | 66 |
| 2026-11-25 | 369 | 68 | — (INSP prints 13.5 %) | 68 |
| 2026-11-26 | 750 | 87 | 11.6 % (INSP prints 10.9 %) | 87 |
| 2026-11-27 | 566 | 78 | 13.8 % (INSP prints 12.1 %) | 78 |
| 2026-11-28 | 546 | 64 | 11.7 % | 64 |

The daily positives **equal the series' daily increments exactly** (66, 68, 87, 78, 64), so the
laboratory line *is* the confirmed-case line, as in every previous round. INSP's own printed
positivity differs slightly from positives ÷ samples because the denominator "covers only the
laboratories that transmitted their data" (its words, for 2026-11-28); I use the counts, not the
printed ratios. Against the previous round's six days to 2026-11-20 (3 612 samples, 386
positives, **10.7 %**), the five days to 2026-11-28 give 2 745 samples, 363 positives,
**13.2 %**. **Positivity has risen about 2.5 points on broadly similar throughput, and the
product — confirmations — has risen with it.** That is the central read: the testing side
corroborates a genuine, modest upturn rather than a reporting artefact.

Province detail points the same way and locates it. On 2026-11-27 North Kivu returned **73
positives of 333 samples (21.9 %)** — 14.3 % on 217 new samples, 44.7 % on 38 re-samples and
32.1 % on 78 samples taken from deaths — against Ituri's 25 of 166. On 2026-11-28 North Kivu
ran **22 % positivity on new samples** against Ituri's 17.9 % (15 of 84). A week earlier North
Kivu's new-sample positivity had been 2.7–4 %. **The upturn is a North Kivu upturn.**

Three caveats are carried rather than hidden. (i) The **last day of the series, 2026-11-29, is
low (48)** against a seven-day mean of 68.6; INSP published no national laboratory total for
that day in the in-repo summaries, and North Kivu had transmitted **no alert data at all** on
2026-11-28 before resuming on 2026-11-29 with 1 666 alerts. A single low Sunday after a
province reporting gap is exactly the kind of point the day-of-week factors (Sunday 0.991) and
the negative-binomial noise are meant to absorb, and §4.2's level blend does not let it drive
the forecast. (ii) **The suspected-case census in isolation fell by 40 %** between the two
weeks — mean 1 951/day in the seven days to 2026-11-22 against **1 180/day** in the seven to
2026-11-29 — while the provincial bed lines show the opposite (North Kivu 601 → 699 patients at
beds over 24–29 November, Ituri 335 → 367). The national column and the provincial lines
disagree; I treat the national column as a reporting-basis change and use the provincial lines,
which are internally consistent and are what §3.3 quotes. (iii) INSP's own national totals are
assembled only from the provinces and laboratories that transmit, and three of them (North Kivu
on 28 November, Sud-Ubangi's contact indicators throughout, South Kivu on 29 November) did not.

### 3.3 Where the cases are, and the border geography

From the in-repo zone register (`spread_summary.json`, 59 active locations at the cutoff) and
the daily provincial lines:

* **North Kivu — now the pressure centre.** Confirmed patients at beds rose 148 → 152 → 159 →
  167 → **185** over 24–29 November with total patients 601 → **699**, 30 critical; **Beni**
  held **187 active cases** on data to 25 November, the highest of the province's 18 affected
  zones, and the external health-zone forecast for the week to 1 December puts Beni highest at
  **≈ 81 confirmed cases (90 %: 41–155)**. Active to the anchor: Beni, Butembo, Katwa, Oicha,
  Kyondo, Masereka, Mutwanga, Kalunguta, Mabalako, Lubero, Biena, Vuhovi, Musienene, and
  **Kibirizi (Rutshuru), newly active 2026-11-22** — the first zone south of Lubero to notify
  since May. Ring opening and household decontamination are failing there: 16 of 34 rings
  (47 %) and 12 of 30 households (40 %) on 29 November. Butembo and Katwa, by contrast, reported
  a favourable trend at their 25 November briefing and have trained community burial teams in
  eight health areas.
* **Ituri — still the largest cumulative burden, but flat.** Confirmed patients at beds 131 →
  **138** over the same days, overall bed occupancy 31–36 % with confirmed beds only 23–25 %
  occupied; the psychosocial pillar covered 30 new confirmed cases on 29 November across 15
  health zones. **Mandima** is reported by civil society at about **710 confirmed cases and 455
  deaths** with still no standard treatment centre (ACP, 29 November), up from 627/445 a
  fortnight earlier. **Ariwara became newly active on 2026-11-23** and **Aru** stayed active to
  2026-11-27 — the two Aru-territory zones that carry the measured Vurra (3 964/wk) and
  Odramacaku (3 137/wk) crossings. **Tchomia** reported **26 days without a new case** on
  30 November (last confirmed 2026-10-29) and **Mahagi**'s last case is 2026-11-04, so the Lake
  Albert corridor is cooling while the Aru corridor is not. Avakubi (Nia-Nia) and Iga-Barriere
  (Nizi) points of control remain non-functional for insecurity; about **4 000 people displaced
  by war from Nizi** are arriving in Bunia.
* **Haut-Uélé** — Watsa (the Durba/Kibali gold-mine axis), Pawa, Wamba, Boma Mangbetu and Rungu
  all active to 25–28 November; Isiro to 19 November. Only **3 of 13 laboratories functional
  (23 %)** on 25 and 29 November; a response vehicle stoned and families withdrawing consent to
  post-mortem sampling on 29 November; **0 of 2** bodies intercepted at its points of control
  swabbed or secured that day, which INSP itself flags as a critical health-security gap.
* **Tshopo** — Kabondo and Makiso-Kisangani active to 26–29 November, Bafwasende interrupted
  since the killing of a nurse (first moves toward resumption reported 28 November). Point-of-
  entry completeness fell from 100 % on 25–27 November to **56 %** on 29 November.
* **Nord-Ubangi** — Wapinda and Yakoma, on the Ubangi facing the Central African Republic.
  **No confirmed case under care on 28 or 29 November** (32 patients, all suspects; cumulative 8
  confirmed since the structures opened), against 13 confirmed in isolation on 17 November.
  Suspect beds at 95–108 % occupancy.
* **Bas-Uélé** — silent for confirmed cases; 44–51 suspects isolated in ordinary health
  establishments across nine health zones, treatment-centre construction at 60 %, no safe burial
  at all on 26 or 27 November, and the PK12 Isiro point of control **destroyed by striking
  motorcyclists** on 25–26 November.

Border-relevant active transmission therefore sits on: the **Uganda** axis (North Kivu's
Mutwanga–Beni–Oicha corridor, which carries the two largest measured crossings — Busunga 9 158
and Mpondwe 7 326 passengers a week — plus Ituri's Aru/Ariwara and the Bunia hub); the **South
Sudan** axis (Aru territory, and Haut-Uélé's Watsa); and the **CAR** axis (Nord-Ubangi's Yakoma
and Wapinda, now with no confirmed case under care). Rwanda's channel (Goma / South Kivu) has
had no case since 2026-05-29, but Kibirizi's activation moves North Kivu transmission ~70 km
closer to it.

### 3.4 What pulls each way inside the four-week window

**Up.** Weekly cases 442 → 454 → 480 on rising positivity (§3.2); North Kivu's new-sample
positivity 2.7–4 % → 14–22 % in a week; its confirmed patients at beds 148 → 185; Beni with 187
active cases, an insufficient treatment centre by its own civil society's account, and the
highest external zone forecast; Kibirizi and Ariwara newly active; Mandima at ~710 cases and
455 deaths with no standard treatment centre; **national contact follow-up down to 74.4 % on
28 November** (from 81.2 % on 20 November), North Kivu alone at 71.5 % on 29 November;
Africa CDC's finding that **fewer than 15 %** of new confirmed cases come from known contact
lists; ring opening at 47 % and household decontamination at 40 % in North Kivu; **>100 killed
in late-November attacks** across Ituri and North Kivu with teams evacuated and MONUSCO
escorting in Bunia; the attempted arson of the Ngongolio health centre in Beni on 29 November
minutes after treatment-centre staff visited; 4 000 displaced arriving in Bunia from an affected
zone; ADF activity concentrated in exactly the territories the epidemic has extended into; the
WHO Emergency Committee "deeply concerned by continued transmission and the high death toll".

**Down.** Butembo and Katwa reporting a favourable trend with community burial teams in eight
health areas; Tchomia 26 days case-free and Mahagi quiet since 4 November; Ituri's confirmed-bed
occupancy at only 23–25 % with all 15 laboratories functional again on 28 November after two
were suspended for insecurity on 25 November; North Kivu completing 89 of 122 burial alerts and
swabbing 79 bodies on 27 November, and 71 burials on 29 November with one failure; the external
nowcast's latest R 30 % interval (0.92–1.05) below one for the first time; the Beni treatment
centre reporting more cures than deaths and earlier presentation; a US$50 m World Bank social
support project launched in Bunia on 26 November.

**Reporting rather than transmission.** North Kivu transmitting **no alert data at all** on
28 November; Sud-Ubangi's contact indicators carried as "not available" throughout; Tshopo's
point-of-entry completeness falling 100 % → 56 %; strike movements at Tchomia (Ituri),
Bas-Uele (providers, plus the destroyed PK12 Isiro control point) and Tshopo (health agents at
the Alabul and Des Saints centres), and a providers' strike with demotivated community relays
in Sud-Ubangi; unpaid bonuses "signalled in several provinces" on 29 November and the
non-payment of North Kivu's psychosocial actors; against which the IHR Emergency Committee's
new Temporary Recommendation of 25 November makes timely remuneration of response personnel an
explicit obligation, and the Butembo/Katwa/Musienene dry strike — the largest single stoppage
of the previous round — is reported settled.

---

## 4. Deliverable 3.1 — Numbers

`forecasts/all/numbers/2026-12-01_full.csv` — 16 rows. Produced by `_model.py`, 400 000 paths
over the 28 days 2026-11-30 → 2026-12-27, seed 20261201.

### 4.1 Trend: a BMA on the series, then a **mixture** with two external anchors

`_frame.py` fits, for each look-back window W ∈ {14, 21, 28, 35, 42, 56, 70} days, a
negative-binomial log-linear model on the **interval** increments, E[y] = exp(a + b·t)·E, where
E is the window's day-of-week exposure — so the 2026-10-07/08 nulls and the missing 2026-11-02
row enter as longer intervals and are never interpolated. Day-of-week factors come from 1-day
increments since 2026-08-06, shrunk 70 % toward 1 (cases: Mon 0.995, Tue 1.001, Wed 1.024,
Thu 0.987, Fri 1.006, Sat 0.998, Sun 0.991). The 2026-07-22 reconciliation (+369 cases,
+236 deaths in one day) is excluded from every window. Estimated NB dispersion on the last
56 days: **k_cases 30.6, k_deaths 63.2**.

Each slope is shrunk toward flat by a normal–normal update at `GROWTH_PRIOR_SD_WK = 0.055`, and
the windows are weighted half equally, half by a softmax of each fit's log-likelihood
**evaluated on one common set** (the increments of the last 21 days):

| window | raw %/wk | se %/wk | weight | shrunk %/wk | intercept /day |
|---|---|---|---|---|---|
| 14 d | −4.81 | 10.13 | 0.106 | −1.12 | 63.23 |
| 21 d | +0.52 | 5.52 | 0.153 | +0.26 | 66.02 |
| 28 d | +0.22 | 3.75 | 0.153 | +0.15 | 65.66 |
| 35 d | −0.69 | 2.59 | 0.151 | −0.56 | 64.64 |
| 42 d | −1.66 | 1.95 | 0.147 | −1.47 | 63.59 |
| 56 d | −1.01 | 1.31 | 0.150 | −0.96 | 64.67 |
| 70 d | +0.51 | 0.91 | 0.140 | +0.49 | 67.95 |

Weighted mean of the shrunk slopes: **BMA = −0.435 %/week** (posterior log sd 0.0291/wk,
inflated ×1.30 to 0.0378 in the simulation). Note the 14-day fit is *negative* (−4.81 %/wk)
although the weekly series rose: it is dominated by the three high days of 26–28 November
followed by the low 29 November, and it carries the smallest weight (0.106) because the
common-set likelihood prefers the longer windows.

That BMA is then **mixed** (not linearly blended) with two anchors. On each path one source is
drawn:

| source | weight | centre | sd | why |
|---|---|---|---|---|
| BMA on the in-repo series | **0.65** | −0.435 %/wk | 0.0378 /wk | the reported series is the forecast target |
| epiforecasts BVDOutbreakSize latest growth rate (data to 2026-11-24) | **0.20** | **−1.045 %/wk** (−0.0015/day, centre of its 30 % CrI −0.006…+0.003/day) | **0.075 /wk**, trimmed from the 0.100/wk its 90 % CrI implies, because it is fitted to the same series | an independent nowcast inside the cutoff, jointly fitting suspected cases, deaths, confirmed cases and exportations |
| flat anchor | **0.15** | 0 %/wk | 0.040 /wk | the series has oscillated about a plateau for eleven weeks and every round that trusted a short slope was punished (§2.2) |

A mixture rather than a blend: the three disagree, and a blend would report a *narrower* band
than the widest of them. Mixture mean **−0.492 %/wk**.

Two named, evidence-tied, one-sided effects are added on top:

| effect | probability | size | evidence |
|---|---|---|---|
| `CONTROL_EFFECT` | **0.42** (was 0.50) | **−1.5 %/wk** | Butembo and Katwa reporting a favourable trend with community burial teams in eight health areas; Tchomia 26 days case-free and Mahagi quiet since 4 November; Ituri's confirmed beds only 23–25 % occupied with 15/15 laboratories functional; North Kivu 89 of 122 burial alerts completed and 79 bodies swabbed on 27 November; the external latest-R 30 % interval 0.92–1.05 |
| `RESURGENCE_EFFECT` | **0.52** (was 0.42) | **+1.5 %/wk** | two consecutive rising weeks on rising positivity; North Kivu new-sample positivity 2.7–4 % → 14–22 % and confirmed patients at beds 148 → 185; Beni at 187 active cases and the highest external zone forecast; Kibirizi and Ariwara newly active; contact follow-up 81.2 % → 74.4 %; fewer than 15 % of cases from contact lists; ring opening 47 % and household decontamination 40 % in North Kivu; >100 killed in late-November attacks with teams evacuated; the Ngongolio arson |

Their means nearly cancel but now tilt **up** (−0.63 + 0.78 = **+0.15 %/wk**), where last round
they tilted down. They also widen the distribution, which is the intended behaviour: the
evidence genuinely points both ways.

**Central weekly growth of reported confirmed cases: g = −0.343 %/week.**
Rt proxy at the published generation time (gamma, mean 15.3 d), from `_bands.py`:
**Rt ≈ 0.993** centrally, 1.094 at the 3-week slope, 1.037 at the 4-week, 0.973 at the 6-week,
1.014 at the 10-week and 0.975 at the 13-week. Implied halving time at the central growth:
**202 weeks** — i.e. a flat curve, not a decline; the 3-week slope implies a 16.8-week doubling
time.

### 4.2 Level

```
L0 = 0.35 × BMA intercept (65.17) + 0.40 × 7-day rate (68.55) + 0.25 × 14-day rate (66.70)
   = 22.810 + 27.420 + 16.675 = 66.906 cases per day-of-week-neutral day
   = 468.3 confirmed cases/week
```
against **480** observed in the anchor week — a 2.4 % shrink toward the three-week mean of
458.7, which is the right amount for a +1.3-sd week. The weights are the one structural change
this round (§2.2): 0.40 on the 7-day rate instead of 0.35, 0.35 on the BMA intercept instead of
0.40. Multiplicative uncertainty `LEVEL_LOG_SD = 0.060`, raised from 0.055 because the three
estimators now span 65.17–68.55/day (5.2 %) against 1.2 % last round. No calibration level
shift is applied.

### 4.3 Simulation

Per path: a growth draw from the §4.1 mixture; a daily growth random walk
(`GROWTH_RW_SD_DAY = 0.0075`); a one-off regime step somewhere in the window
(`P_REGIME_STEP = 0.33`, sd 7.5 %/wk); a shared daily reporting-activity multiplier
(`SHARED_DAY_LOG_SD = 0.055`) applied to both metrics, which reproduces their observed same-day
co-movement on the SitRep; an ascertainment drift (`ASCERT_DRIFT_MEAN_DAY = 0`, sd
**0.0024/day** — **stable ascertainment assumed**, ±1.7 %/wk at 1 sd); day-of-week factors;
negative-binomial observation noise at k_cases 30.6 and k_deaths 63.2. Window day counts
asserted as **[7, 7, 7, 7]**, exposures **[7.002, 7.002, 7.002, 7.002]** for both metrics.

### 4.4 Deaths = cases × a mean-reverting death:case ratio

On the 13 Sunday-aligned weeks the weekly death:case ratio has run
0.471, 0.497, 0.467, 0.501, 0.460, 0.503, 0.455, 0.561, 0.506, 0.498, 0.541, 0.526, **0.521**,
with a flat geometric mean of **0.4996**, an EWMA geometric mean at a 6-week half-life of
**0.5073**, and log sd 0.0633 — about what counting noise on ~460 cases and ~240 deaths a week
already produces. So λ_D(d) = λ_C(d)·ρ(d) with log ρ an Ornstein–Uhlenbeck path:

```
log ρ(d) = log ρ̄ + (log ρ₀ − log ρ̄)·exp(−φ·d/7) + δ·d/7
ρ₀ = 0.5220   (0.35 × BMA ratio 0.5222 + 0.40 × 7-day ratio 0.5209 + 0.25 × 14-day 0.5235, in logs)
ρ̄ = 0.5073    EWMA geometric mean of the 13 weekly ratios, half-life 6 weeks; drawn with sd 0.035
φ  ~ U(0.35, 1.60) per week
δ  ~ N(0, 0.015) per week        (RHO_DRIFT_MEAN = 0)
```

ρ₀ sits **above** ρ̄ (0.5220 vs 0.5073), so the transient is mildly downward: −2.8 % in the
ratio, about half of it inside the first week at the mean reversion rate. The anchor week's 250
deaths are 4.3 % above the flat-mean expectation 480 × 0.4996 = 239.8, which is 0.66 Poisson sd
— noise, not a severity change. Median reported death:case by horizon:
**0.518, 0.513, 0.511, 0.510**.

### 4.5 Reporting-layer events priced into the window

| event | probability | size | where |
|---|---|---|---|
| **`DISRUPT`** — strike + armed-access + province reporting gaps | **0.55** (was 0.65) | **4.5 ± 2.8 %** of notifications (clipped 0–15 %) | week `+1` |
| … persisting into `+2` | **0.55** (was 0.60) | the same loss | week `+2` |
| … catch-up when it ends | **0.45** of what was lost, weights (0.45, 0.35, 0.20) over the following windows, weight past `+4` dropped | | `+2…+4` |
| backlog / reconciliation release (both metrics) | **0.17** | +10 ± 5 % | any one week |
| **Ituri mortality harmonisation step (deaths only)** | **0.09** | **+314 × lognormal(0, 0.30)**, one week, arrival weights (0.30, 0.27, 0.23, 0.20) | any one week |

`DISRUPT` is **forward-looking** and its evidence is dated inside the cutoff: North Kivu
transmitting no alert data at all on 28 November; Tshopo's point-of-entry completeness falling
100 % → 56 % on 29 November; the Bas-Uele providers' strike with the PK12 Isiro control point
destroyed on 25–26 November; strike movements at Tchomia and in Tshopo's assessed facilities;
Sud-Ubangi's providers' strike and unavailable contact data; unpaid bonuses "signalled in
several provinces" on 29 November; Avakubi, Iga-Barriere and Butuhe non-functional for
insecurity; and the escalation of armed violence with teams evacuated from an Ituri hospital.
A bottom-up check on the 4.5 % central loss: Bas-Uele and Tshopo together are ~1.4 % of national
confirmations, Sud-Ubangi and Nord-Ubangi ~1 %, Haut-Uélé ~3.2 % partially affected, and a
one-day province-level transmission gap in North Kivu is ~6 % of a week in that province
(~2.5 % of national) — a plausible central loss of 3–6 %. It is **cut from last round**
because the Butembo/Katwa/Musienene dry strike, which alone accounted for ~3.6 % of national
confirmations there, is reported settled (Radio Moto, 25 November, a press briefing by the two
zones reporting a favourable trend). Persistence is 0.55 because the pay dispute is chronic —
the IHR Emergency Committee made timely remuneration a *new* obligation on 25 November, which is
an admission that it is unresolved. Catch-up is 0.45, not 1.0, because what is lost is case
*finding*, only partly recoverable: an unvisited contact may surface later as a community case
or a swabbed community death, but some never do — and that part belongs in §7, not §8.
Mean weekly reporting multiplier: **0.979, 0.993, 1.012, 1.010** (four-window mean 0.998).

**The harmonisation step, cut 0.11 → 0.09** — see §2.3(6). Realised arrival probabilities:
P(step by `+k`) = 0.027, 0.051, 0.072, **0.090**.

### 4.6 Intervention effects: assessed, not assumed

* **Non-pharmaceutical — included, inside `CONTROL_EFFECT`.** A transmission change reaches the
  *reported* confirmed series after about one generation interval (15.3 d) plus the
  onset-to-report delay (median mean 9.9 d, §8), i.e. ~25 days, so the North Kivu package in
  force since 19 October and the burial work of early November are already inside the fitted
  trend and are not double-counted. What is still ahead is the zone-level closure the response
  describes — Butembo and Katwa's own favourable read, Tchomia's 26 case-free days, the
  community burial teams in eight Butembo health areas — which is what `CONTROL_EFFECT` prices
  at 0.42 × 1.5 %/wk. The countervailing non-pharmaceutical facts (ring opening at 47 %,
  household decontamination at 40 %, contact follow-up at 74.4 %, the closed control points, the
  Ngongolio arson) are priced in `RESURGENCE_EFFECT` and `DISRUPT`.
* **Pharmaceutical — assessed and set to ZERO** (`PHARMA_GROWTH_EFFECT_WK = 0.0`). No vaccine or
  therapeutic is approved against Bundibugyo virus. Coverage is small and supply-constrained:
  INSP's vaccination pillar records a cumulative **4 828 persons vaccinated** as of
  2026-11-19 with 671 of 5 500 doses received remaining, and a cumulative 828 people given
  post-exposure prophylaxis in Tshopo as of 2026-11-25 and 2026-11-29 (unchanged between those
  dates) — against an estimated ~33 500 true cases (§7). The trial pipeline moved inside the
  cutoff (Uganda opened a Moderna mRNA BDBV Phase 1 trial on 27 November; Gavi signed a
  conditional 1.5 m-dose purchase commitment for the ChAdOx1 candidate; results expected early
  2027), but **none of it can produce an efficacy signal inside four weeks**, and the IHR
  Emergency Committee itself frames the research recommendation as accelerating trials rather
  than deploying products. A zero mean is the honest call; the sensitivity table prices a
  −2 %/wk pharmaceutical effect at **−7.1 %** on the `+4` median, well inside the published band.

### 4.7 Ascertainment inside the window

The Numbers forecast **reported** counts, so ascertainment enters only as drift:
`ASCERT_DRIFT_MEAN_DAY = 0.0` — **stable ascertainment assumed** — with sd 0.0024/day, a
symmetric ±1.7 %/wk band at 1 sd. Up: Ituri back to 15/15 laboratories on 28 November after two
insecurity suspensions; national throughput 369–750 samples/day; North Kivu honouring all 16
ambulance calls on 27 November and completing 89 of 122 burial alerts; alert volume up 47 % in
a day on North Kivu's return; a workshop at Beni recommending closure of private facilities that
sequester suspected patients. Down: contact follow-up 81.2 % → 74.4 %; Haut-Uélé at 3/13
laboratories with 0 of 2 intercepted bodies swabbed; Tshopo's point-of-entry completeness at
56 %; Sud-Ubangi's contact data unavailable; Bas-Uele with no burial on 26 or 27 November and
nine unauthorised departures from isolation on 24 November; "poor network coverage in several
remote areas delays the transmission of surveillance data" listed as a national bottleneck on
29 November. The two sides are close to balanced, which is why the mean drift is zero.

### 4.8 Result (medians; all nineteen quantiles are in the CSV)

| metric | type | `+1` (12-06) | `+2` (12-13) | `+3` (12-20) | `+4` (12-27) |
|---|---|---|---|---|---|
| cases | new | **456** [90 %: 376–550] | **461** [365–579] | **469** [347–626] | **467** [318–676] |
| cases | cumulative | **12 822** [12 742–12 916] | **13 285** [13 134–13 462] | **13 757** [13 510–14 053] | **14 225** [13 850–14 700] |
| deaths | new | **237** [194–295] | **237** [186–310] | **240** [175–337] | **239** [160–366] |
| deaths | cumulative | **6 319** [6 276–6 377] | **6 558** [6 476–6 730] | **6 803** [6 667–7 074] | **7 048** [6 840–7 398] |

Because every window is seven days, the `new` medians *are* the weekly-equivalent rates: cases
**456, 461, 469, 467** per week against `W_now` = 468.3 and the anchor week's 480; deaths
**237, 237, 240, 239** against `W_now` = 244.5 and 250. The shallow dip at `+1` and recovery by
`+3` is the `DISRUPT` term and its catch-up: the mean reporting multiplier runs 0.979, 0.993,
1.012, 1.010. The path is essentially flat, a little below the anchor week, which is what a
+1.3-sd week mean-reverting against a −0.34 %/wk central trend produces.

**Interval width.** The 90 % width of `new` cases, as a share of the median, goes
**0.38 → 0.46 → 0.60 → 0.77**; for deaths **0.43 → 0.52 → 0.68 → 0.86**. Four things widen it
with horizon: trend uncertainty compounds linearly in log space; the growth random walk
accumulates as √days; the one-off regime step has more room to act; and the harmonisation step's
arrival probability rises from 0.027 to 0.090. The negative-binomial observation noise is the
only component that does *not* grow. Deaths are wider than cases at every horizon by the
death:case ratio's own drift (sd 1.5 %/wk) plus the harmonisation tail — visible as the
2026-12-13 deaths cumulative hi90 of 6 730 against hi80 6 646, an 84-death step that is the
~5 % branch in which the +314 lands by `+2`.

**Joint distribution, not added quantiles.** `new` and `cumulative` come from the same paths: on
every path cumulative = anchor + Σ new. At `+1` that makes each cumulative quantile exactly
anchor + the `new` quantile (verified at all 19 levels for both metrics in `_validate.py`:
cases lo90 12 742 = 12 366 + 376, hi90 12 916 = 12 366 + 550; deaths lo90 6 276 = 6 082 + 194,
hi90 6 377 = 6 082 + 295). At `+2…+4` it does not, and the cases cumulative `+2` hi90 of 13 462
is correctly *less* than 12 916 + 579 = 13 495, because the paths that deliver a high `+1` are
not the paths that deliver a high `+2`. Cumulative quantiles are ≥ the anchor and non-decreasing
across horizons at every level.

### 4.9 Independent benchmarks (`_sensitivity.py` → `_sensitivity.json`)

For the week ending **2026-12-27** (`+4`):

| benchmark | cases | deaths |
|---|---|---|
| last week persists | 480 | 250 |
| mean of the last three weeks | 458.7 | 242.7 |
| 3-week trend extrapolated | 566.1 | 273.5 |
| 4-week trend extrapolated | 513.3 | 279.2 |
| 5-week trend extrapolated | 484.8 | 264.1 |
| 6-week trend extrapolated | 456.7 | 233.2 |
| 8-week trend extrapolated | 467.9 | 253.7 |
| 10-week trend extrapolated | 492.5 | 268.0 |
| 13-week trend extrapolated | 458.6 | 248.3 |
| epiforecasts R = 0.985 (30 % CrI centre, data to 2026-11-24) | 466.9 | 243.2 |
| epiforecasts growth rate −0.0015/day | 460.3 | 239.7 |
| epiforecasts R low 0.72 / high 1.36 | 263.1 / 842.6 | 137.0 / 438.9 |
| **this forecast (median)** | **467** | **239** |
| **this forecast (90 % band)** | **318–676** | **160–366** |

The median is bracketed from both sides: below persistence and the 3-, 4-, 5- and 10-week trend
extrapolations, above the 6- and 13-week trends and the three-week mean, and within 0.2 % of
both the 8-week trend and the epiforecasts latest-R benchmark. **The one tension left, stated
rather than hidden**: the epiforecasts latest-R *extremes* (0.72 and 1.36), compounded over four
weeks, give 263 and 843 against my band of 318–676 — both outside it. That is by construction:
I trim that anchor's sd from the 0.100/wk its 90 % CrI implies to 0.075/wk, because it is fitted
to the same reported series and several of its sub-fits still exceed the 1 % divergence
threshold (isolation fit 94 divergences, cases fit 23; exports fit bulk/tail ESS 27/19). A
reader who prefers the untrimmed interval should widen my band by roughly a quarter at `+4`.

**An out-of-sample check on the other external model** (`_externals.json → imperial_check`).
The Imperial/INRB slide of 2026-11-11 (data to 2026-11-08) projected **1 880 new cases
(1 480–2 370)** over the following two weeks at **46 % detection**. The series delivered
**896** new confirmed cases over 2026-11-08 → 2026-11-22. Read as a projection of *infections*,
1 880 × 0.46 = 864.8 reported-equivalent, a ratio of **1.036** — strikingly good. Read as a
projection of *reported* cases it is 2.1 × too high. The slide does not say which, so I use it
only for §7.2 (where it enters as a detection fraction with a down-weighted likelihood) and not
as a growth anchor, and I note that its own national Rt of 1.25 (1.09–1.42) is far above both
my central 0.99 and the epiforecasts 0.92–1.05.

### 4.10 Sensitivity (one judgment call at a time, 120 000 paths each)

Deviation of the **`+4` new** median against the 400 000-path base; `BASE2` reproduces the base
to −0.2 %, which is the Monte-Carlo floor at the smaller path count and the scale against which
the small entries below should be read.

| variant | cases | deaths |
|---|---|---|
| BMA only (no external anchors) | 0.0 % | 0.0 % |
| no epiforecasts anchor | +0.2 % | 0.0 % |
| epiforecasts weight doubled (0.40) | −0.6 % | −0.4 % |
| **post-block calibration applied (−0.0173/wk)** | **−6.2 %** | **−6.3 %** |
| **pooled calibration applied (+0.008/wk)** | **+2.8 %** | **+2.5 %** |
| previous round's level weights (0.40/0.35/0.25) | −0.4 % | −0.4 % |
| level all on the 7-day rate / all on the BMA intercept | +2.4 % / −2.8 % | +2.1 % / −2.9 % |
| growth se inflate 1.0 / 1.6 | −0.2 % / −0.2 % | −0.4 % / −0.4 % |
| previous round's effect probabilities (0.50 / 0.42) | −1.1 % | −1.3 % |
| **no control effect / control certain at 3 %/wk** | **+2.1 % / −8.4 %** | **+2.1 % / −8.4 %** |
| **no resurgence / resurgence certain at 3 %/wk** | **−3.0 % / +7.9 %** | **−2.9 % / +7.9 %** |
| no disruption / disruption certain and twice as deep | −0.9 % / +1.7 % | −0.8 % / +1.7 % |
| no backlog / backlog twice as likely | −0.6 % / +0.2 % | −0.4 % / +0.4 % |
| no harmonisation / at 0.18 / certain | −0.2 % | −0.8 % / +0.4 % / **+6.7 %** |
| death:case drift ±2 %/wk | −0.2 % | **+7.1 % / −7.1 %** |
| `ρ̄` = flat 13-week mean / 3-week half-life / no reversion | −0.2 % | −1.7 % / +0.8 % / **+2.1 %** |
| no regime step | −0.2 % | −0.4 % |
| ascertainment drift sd doubled | −0.2 % | 0.0 % |
| pharmaceutical effect −2 %/wk | **−7.1 %** | **−7.1 %** |

The two largest levers on the centre remain the near-symmetric pair `CONTROL_EFFECT` /
`RESURGENCE_EFFECT`, which is the right place for this round's uncertainty to sit. The two
calibration variants now **straddle** the base by −6 % and +3 %, which is the quantitative
statement of §2.2's "the sign is not stable" — a year ago this single choice moved the `+4`
median by a third. The harmonisation step, the death:case drift and the choice of ρ̄ are
deaths-only.

---

## 5. Deliverable 3.2 — Turning points

`forecasts/all/turning_points/2026-12-01_full.csv` — 40 rows. **The probabilities come from the
same 400 000 paths as §4.8, classified individually; the median is never classified on its own.**

### 5.1 Current dynamics, on **new** counts only (never cumulative)

* **New confirmed cases.** Weekly: 508 → 472 → 458 → 442 → 454 → **480**. Three-week log slope
  **+4.21 %/wk**, four-week +1.69, five-week +0.25, six-week −1.24, eight-week −0.64, ten-week
  +0.64, thirteen-week −1.13. The 7-day day-of-week-neutral rate is **68.55/day** against 66.70
  over 14 days and 65.48 over 28 days: **the short rate is now above the long rate, having been
  below it last round**. **Doubling/halving:** at the central −0.343 %/wk the implied halving
  time is 202 weeks — flat; at the 3-week slope the implied doubling time is 16.8 weeks.
  **Rt proxy** at Tg = 15.3 d: **0.993** centrally, 1.094 (3-week), 1.037 (4-week), 0.973
  (6-week), 1.014 (10-week); the external case-based nowcast puts latest R at 0.92–1.05 (30 %
  CrI) and 0.72–1.36 (90 %), and the genome-based estimate at 0.86 for 15 Jun – 27 Sep.
  Realised five-week log sd **U_cases = 0.0325**.
* **New confirmed deaths.** Weekly: 285 → 239 → 228 → 239 → 239 → **250**. Three-week slope
  **+2.28 %/wk**, four-week +2.80, six-week −1.72, eight-week +0.70, ten-week +1.76. The last
  week is up 4.6 % on the one before; 250 is 4.3 % above the flat-ratio expectation
  480 × 0.4996 = 239.8, which is 0.66 Poisson sd — the ratio's own noise, not a severity change.
  The week's ratio, 0.521, is the fifth highest of the 13 and sits just below the EWMA target.
  Realised five-week log sd **U_deaths = 0.0326** — essentially identical to the cases', and the
  lowest for either metric in any round.

The one-line read: **the plateau has tilted up, led by North Kivu, and corroborated from the
testing side; deaths carry the same signal through a ratio that is close to its own recent
mean.**

### 5.2 How the probabilities come out of the Numbers distribution

For each path and horizon k the window count is converted to a day-of-week-neutral weekly rate
(trivially, since every window is seven days) and the **net** log change at the endpoint is
`r = log(rate_k / W_now)`, with `W_now` = L0 × 7 = **468.3/wk** for cases and `W_now` × ρ₀ =
**244.5/wk** for deaths. The current regime extrapolates as

```
cases   μ_k = g × centre_k ,                            g = log(1 − 0.00343) = −0.003436 /wk
deaths  μ_k = g × centre_k + [log ρ(centre_k) − log ρ₀]
centre_k = weeks from the centre of the anchor week (2026-11-26) to the centre of window k
         = 1.0, 2.0, 3.0, 4.0
```

giving **μ_cases = −0.0034, −0.0069, −0.0103, −0.0137**. The deaths offset is the death:case
ratio's reversion from ρ₀ = 0.5220 to ρ̄ = 0.5073 at the mean OU rate φ̄ = 0.975/wk, which is a
property of the deaths series itself (ρ̄ is estimated from 13 weeks of it), so a deaths curve
that falls by that much relative to cases is the current regime *continuing*, not a turning
point. The offsets are −0.0178, −0.0244, −0.0270, −0.0279, giving
**μ_deaths = −0.0212, −0.0313, −0.0373, −0.0416**.

Classification, mutually exclusive and exhaustive by construction:

```
continued_trend : |r − μ_k| ≤ b_k
reacceleration  : not continued AND r > μ_k + b_k AND r > +θ_k
peak_decline    : not continued AND r < μ_k − b_k AND r < −θ_k
plateau         : everything else (including up-then-down paths, since r is the endpoint)
b_k = max(0.105 + 0.022k, 0.90·U)     θ_k = max(0.115 + 0.027k, 0.90·U)
```

The band definition is held unchanged from the previous rounds so that the probabilities are
comparable across the series. The U floor binds for neither metric (0.90 × 0.0325 = 0.029 and
0.90 × 0.0326 = 0.029, far below b₁ = 0.127). Rounding to 2 dp is repaired on the largest change
bin so that `plateau + peak_decline + reacceleration = any_substantial_change` and
`continued_trend = 1 − any_substantial_change` hold **exactly** in the CSV.

**What the bands mean as net level changes of the weekly rate against `W_now`** (`_bands.py`):

**cases**

| horizon | `peak_decline` | `continued_trend` | `plateau` | `reacceleration` |
|---|---|---|---|---|
| +1 | below −13.2 % | −12.2 % … +13.2 % | −13.2 % … −12.2 % and +13.2 % … +15.3 % | above +15.3 % |
| +2 | below −15.5 % | −14.4 % … +15.3 % | −15.5 % … −14.4 % and +15.3 % … +18.4 % | above +18.4 % |
| +3 | below −17.8 % | −16.6 % … +17.4 % | −17.8 % … −16.6 % and +17.4 % … +21.7 % | above +21.7 % |
| +4 | below −20.0 % | −18.7 % … +19.6 % | −20.0 % … −18.7 % and +19.6 % … +25.0 % | above +25.0 % |

**deaths**

| horizon | `peak_decline` | `continued_trend` | `plateau` | `reacceleration` |
|---|---|---|---|---|
| +1 | below −13.8 % | −13.8 % … +11.2 % | +11.2 % … +15.3 % (lower side empty) | above +15.3 % |
| +2 | below −16.5 % | −16.5 % … +12.5 % | +12.5 % … +18.4 % (lower side empty) | above +18.4 % |
| +3 | below −18.8 % | −18.8 % … +14.3 % | +14.3 % … +21.7 % (lower side empty) | above +21.7 % |
| +4 | below −20.9 % | −20.9 % … +16.3 % | +16.3 % … +25.0 % (lower side empty) | above +25.0 % |

`plateau` is small for **cases** (0.05–0.07) because when the current regime is itself nearly
flat, "net near-zero change" *is* the continuing regime and is absorbed by `continued_trend`;
only the two thin shells outside the band and inside θ remain. **This round, unlike the last,
the cases' lower plateau shell is non-empty at every horizon** (μ_k − b_k > −θ_k), because the
extrapolated regime is much closer to flat than last round's −1.0 %/wk. For **deaths** the band
sits lower (μ_d is more negative because the ratio is reverting down), so the lower plateau side
is empty and the upper shell starts at only +11.2…+16.3 %, which is why the deaths `plateau`
probability (0.05–0.08) is slightly the larger of the two from `+2` onward.

### 5.3 Result

**Cases**

| horizon | μ_k | b_k | median rate ÷ W_now | P(rate > W_now) | continued | any | plateau | peak_decline | reacceleration |
|---|---|---|---|---|---|---|---|---|---|
| +1 | −0.003 | 0.127 | 0.973 | 0.41 | **0.72** | 0.28 | 0.05 | 0.16 | 0.07 |
| +2 | −0.007 | 0.149 | 0.984 | 0.46 | **0.72** | 0.28 | 0.05 | 0.14 | 0.09 |
| +3 | −0.010 | 0.171 | 1.001 | 0.50 | **0.67** | 0.33 | 0.06 | 0.14 | 0.13 |
| +4 | −0.014 | 0.193 | 0.997 | 0.49 | **0.62** | 0.38 | 0.07 | 0.16 | 0.15 |

**Deaths**

| horizon | μ_k | b_k | median rate ÷ W_now | P(rate > W_now) | continued | any | plateau | peak_decline | reacceleration |
|---|---|---|---|---|---|---|---|---|---|
| +1 | −0.021 | 0.127 | 0.969 | 0.39 | **0.71** | 0.29 | 0.05 | 0.16 | 0.08 |
| +2 | −0.031 | 0.149 | 0.969 | 0.42 | **0.69** | 0.31 | 0.06 | 0.16 | 0.09 |
| +3 | −0.037 | 0.171 | 0.982 | 0.46 | **0.64** | 0.36 | 0.08 | 0.15 | 0.13 |
| +4 | −0.042 | 0.193 | 0.977 | 0.46 | **0.59** | 0.41 | 0.08 | 0.18 | 0.15 |

**Reading it.** `continued_trend` — now meaning "the near-flat plateau, with the upturn neither
confirmed nor reversed, persists" — erodes from 0.72 to 0.62 (cases) and 0.71 to 0.59 (deaths)
as the horizon lengthens, the ordinary decay of a point-in-time regime call. It is **higher at
`+1` and `+2` than last round** (0.72/0.72 against 0.71/0.66) for two reasons that are both
visible in the table: the extrapolated regime is flatter, so fewer paths drift out of the band,
and the realised weekly volatility collapsed (U_cases 0.081 → 0.033), so the simulated paths
are tighter around their own trend. `reacceleration` **rises** across horizons (0.07 → 0.15 for
cases): when the central regime is flat, a rebound does not have to overcome an established
downtrend, and the longer the horizon the more room a new focus has to show in the reported
curve — the probabilistic expression of Beni, Kibirizi, Mandima, Ariwara and the collapse of
contact follow-up to 74 %. `peak_decline` is **0.16 already at `+1`** for cases, and that is
partly the `DISRUPT` term showing through: a `+1` week whose notifications are suppressed ~2 %
on average pushes some paths below μ − b. The spec defines the regimes on the **reported**
series and states that reporting artefacts can legitimately change them, so this is the
intended behaviour — but it should be read as "a one-in-six chance the *reported* curve breaks
≥13 % below the current level at `+1`", part of which would be the strikes and the province
reporting gaps rather than transmission. The non-monotonicity in `peak_decline`
(0.16, 0.14, 0.14, 0.16) is the catch-up window at `+2`/`+3` lifting the centre back up and then
the widening band at `+4` re-admitting the tail; probabilities are not required to be monotone
across horizons.

**The harmonisation counterfactual.** `_sim.json` records the deaths regimes on the 91 % of
paths with no +314 step: `continued_trend` 0.729 / 0.705 / 0.655 / 0.601 and `reacceleration`
0.057 / 0.073 / 0.110 / 0.133, against the published 0.71 / 0.69 / 0.64 / 0.59 and
0.08 / 0.09 / 0.13 / 0.15. So about **0.02 of the published deaths `reacceleration` is the
reporting artefact** and the rest is epidemiological. The transmission-only read is published
alongside for a reader who wants it.

---

## 6. Deliverable 3.3 — Spillover

`forecasts/all/spread/2026-12-01_full.csv` — 80 rows (9 neighbours + `ANY_NEIGHBOUR`, each × 2
events × 4 horizons). Produced by `_spread.py`.

### 6.1 The base rate

Uganda's last confirmed case in this outbreak was **2026-06-21**
(`data/processed/uganda/numerical_data_uganda_cases.csv`, cumulative stuck at 20; its outbreak
was declared over on 2026-07-28 and by WHO on 2026-08-27). **No land-border neighbour has
reported a confirmed BDBV case between then and the anchor — 161 days, 23.000 weeks — while DRC
ran a mean 492.1 confirmed cases a week over that stretch** (12 366 − 1 048 over 161 days).

Two "half events" remain in the window, both importations that crossed or originated in Uganda
and that Uganda did not confirm: the Kenya index case, who transited Kampala by road on
2 October and flew out of Entebbe on 3 October; and Nigeria's index case, who travelled from
Uganda on 3 October and was confirmed in Abuja on 20 October, her source of infection still
unresolved. Nothing inside this cutoff changes the count: ECDC's register, re-read at the
cutoff, still lists only Uganda (over), Kenya (last case 20 October, last patient discharged
11 November) and Nigeria (one case, contacts completed) outside DRC, plus medical evacuations.
**`OBS_EVENTS = 0.60`.**

```
Gamma(1.2, 9.0) prior on the weekly ANY hazard, updated with 0.60 events in 23.000 weeks
κ_raw = (1.2 + 0.60) / (9.0 + 23.000)                        = 0.05625 /week
incidence scaling = (480 / 492.1)^0.65                       = 0.9840
κ     = 1.10 × 0.05625 × 0.9840                              = 0.06088 /week
```

`KAPPA_UPLIFT` is **kept at 1.10**, because the two directions again roughly offset. Up:
Ituri recorded a **record 139 602 travellers** at its points of entry and control on
29 November and North Kivu 94 791, with 97 % screened in both and community refusals listed as a
national bottleneck; point-of-entry detection keeps failing at the margin (Haut-Uélé swabbed and
secured **0 of 2** bodies intercepted at its control points on 29 November, a gap INSP itself
flags as critical; Avakubi, Iga-Barriere and Butuhe remain non-functional for insecurity; the
PK12 Isiro control point was destroyed on 25–26 November); Beni, Oicha and Mutwanga are all
active on the busiest measured corridor; **Ariwara became newly active on 23 November** and Aru
remained active to 27 November, in the Ituri territory that faces both Uganda and South Sudan;
Watsa/Durba is a mining focus with heavy labour mobility and ACLED records ADF activity at
mining sites in 2026 at double the combined total of all previous years. Down: Uganda's
19 November package (gathering bans in border districts, mandatory health assessment and 21-day
quarantine for returnees, prosecution for irregular crossing) and its restriction on admitting
asylum-seekers from DRC; Kenya's and Nigeria's chains closed out; the third IHR Emergency
Committee's Temporary Recommendations of 25 November, which for the first time name all nine
land-border neighbours in a single "substantial connectivity" group at risk "High" with
quarterly reporting obligations; and the DRC incidence scaling itself (×0.984).

### 6.2 Allocation across the nine neighbours

```
λ_i ∝ pressure_i^0.65 × (movement_i × entry_restriction_i)^0.75 × detection_i × exit_leak_i ,
      normalised to κ
```

* **pressure_i** = 480 (the anchor week's national count) × a Dirichlet province share
  (concentration 120) × the share of that province's cases arising in zones adjoining neighbour
  i × a province under-ascertainment multiplier, with two floors. Province centres this round:
  **Ituri 0.522, North Kivu 0.422, Haut-Uélé 0.032, Tshopo 0.009, Nord-Ubangi 0.006,
  Bas-Uélé 0.005, Sud-Ubangi 0.004** — North Kivu lifted from 0.395 and Ituri cut from 0.545, on
  INSP's late-November provincial lines (28 November: North Kivu notified 26 of the day's 64
  confirmed cases; 29 November: Ituri 30 and North Kivu 26 new confirmed cases in the
  psychosocial pillar's coverage lines; 27 November: North Kivu 73 positives of 333 samples
  against Ituri's 25 of 166) and on the external health-zone forecast for the week to 1 December
  (Beni ≈ 81 > Bunia ≈ 68 > Mandima ≈ 43). Under-ascertainment multipliers, which convert
  *reported* cases into **true** border pressure: Ituri 1.00, North Kivu 1.15, Haut-Uélé 1.60
  (3 of 13 laboratories functional, 0 of 2 intercepted bodies swabbed), Tshopo 1.80 (point-of-
  entry completeness 56 %), Bas-Uélé 2.40, Nord-Ubangi 2.80, Sud-Ubangi 2.30 (contact data
  unavailable throughout the week).
  Floors: a general floor of 0.8 % of the national weekly count keeps every neighbour non-zero;
  and a **province floor on weekly confirmed-case pressure**, **cut from 11.0 to 4.0 for
  Nord-Ubangi**, because the 13 confirmed cases in isolation that set last round's floor are
  gone — INSP reports 32 patients hospitalised there on 29 November, **all of them suspects and
  no confirmed case under care**, cumulative 8 confirmed since the structures opened. The
  residual 4.0/week stands for the suspect pipeline (19 samples taken from newly admitted
  suspects on 28 November), not a prevalent confirmed caseload.
* **border shares**, from the active/silent zone register and the zone-level read of §3.3:
  Uganda {**Ituri 0.23** (from 0.24: Tchomia 26 days case-free and Mahagi quiet since 4 November,
  but Ariwara newly active 23 November and Aru active to 27 November), **North Kivu 0.64**
  (from 0.62: Beni at 187 active cases, the Mutwanga–Beni–Oicha axis, and Kibirizi newly active
  22 November)};
  South Sudan {**Ituri 0.11** (from 0.10, same Aru-territory reason), **Haut-Uélé 0.34**,
  Bas-Uélé 0.10}; **Rwanda {North Kivu 0.07}** (from 0.06, on Kibirizi/Rutshuru);
  CAR {Bas-Uélé 0.60, Nord-Ubangi 0.85, Sud-Ubangi 0.40, Haut-Uélé 0.08, Tshopo 0.05};
  Republic of the Congo {Nord-Ubangi 0.15, Sud-Ubangi 0.40, Tshopo 0.15}; Burundi, Tanzania,
  Zambia, Angola: floor only.
* **movement_i** is measured only for Uganda (§1.1, ≈ 30 500 passengers/week, normalised to
  1.00); the other eight are corridor judgments (Rwanda 0.45, **Burundi 0.27** — raised from
  0.25 on the organised movements through South Kivu documented inside the cutoff, 1 008
  Congolese repatriated from Burundi on 26 November and 52 Burundians repatriated on
  25 November, and on UNHCR's October stock of 148 489 Congolese refugees in Burundi —
  South Sudan 0.22, Republic of the Congo 0.16, CAR 0.14, Tanzania 0.10, Zambia 0.08,
  Angola 0.08) and are flagged as unmeasured in §6.5.
* **entry_restriction_i** = **Uganda 0.70**, all others 1.00. Held at 0.70: the 19 November
  package applies at *formal* crossings while the documented failure mode of this outbreak is
  informal movement, and Uganda has now moved out of WHO's affected-State category into the
  connectivity group, which does not change its own measures.
* **detection_i** = P(an importation becomes an officially confirmed, reported case):
  Uganda 0.86, Rwanda 0.80, Burundi/Tanzania/Zambia 0.55, Republic of the Congo and CAR 0.50,
  Angola 0.45, South Sudan 0.35.
* **exit_leak_i** = P(an infected traveller leaves DRC undetected): CAR 0.95, Republic of the
  Congo 0.85, South Sudan 0.75, Burundi/Tanzania/Zambia/Angola 0.70, Uganda/Rwanda 0.55.
* The **sub-linear exponents** (0.65 on pressure, 0.75 on movement) stop four factors that all
  favour Uganda from putting ~93 % of the hazard on one neighbour, which would contradict WHO's
  25 November assessment that all nine land-border neighbours face "High" risk.

Resulting shares of κ: **Uganda 73.5 %**, Rwanda 9.4 %, South Sudan 5.6 %, **CAR 4.6 %**,
Burundi 2.2 %, Republic of the Congo 2.0 %, Tanzania 1.0 %, Zambia 0.9 %, Angola 0.7 %. The
ordering matches the published WHO SEIRD study's (Uganda ≫ South Sudan > Rwanda > Burundi)
except that Rwanda sits second on the measured Goma corridor and CAR, which that study did not
include, sits fourth.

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
returnees with a DRC travel history, now backed by prosecution, catches part of an importation
before it seeds onward cases. Kenya calibrates in both directions: eight secondary cases from
one importation and four of nine cases health workers — but all eight tested positive while
already in quarantine, so the chain stayed traceable, and Nigeria produced none at all from 62
contacts. `P_local ≤ P_imported` is enforced path-wise and again on the rounded CSV values.

### 6.4 ANY_NEIGHBOUR and the dependence assumption

The nine hazards share **one common lognormal factor** ζ ~ LN(−σ²/2, σ²) with
`SHARED_FACTOR_LOG_SD = 0.45`, applied to every neighbour's λ before the exponential. The
justification is that the nine are driven by the same unobserved things — DRC incidence and its
true-vs-reported gap, regional mobility, the regional screening posture, and now a single
WHO risk classification that applies the same obligations to all nine — so they are positively
dependent, and a product of independent survivals would overstate the probability that *at least
one* neighbour sees a case. The factor is lognormal rather than a common Poisson shock because
the uncertainty it represents is multiplicative on the hazard. The result sits strictly inside
`max_i p_i ≤ ANY ≤ min(1, Σ_i p_i)`, checked on the **rounded** CSV values in `_validate.py`:

```
imported_case      max 0.031 / 0.073 / 0.113 / 0.151
                   ANY 0.042 / 0.098 / 0.150 / 0.198
                   Σ   0.044 / 0.101 / 0.156 / 0.210
local_transmission max 0.001 / 0.002 / 0.008 / 0.016
                   ANY 0.001 / 0.003 / 0.010 / 0.022
                   Σ   0.009 / 0.010 / 0.016 / 0.026
```

### 6.5 Result and the drivers I could not assess

| neighbour | imported_case +1 · +2 · +3 · +4 | local_transmission +1 · +2 · +3 · +4 |
|---|---|---|
| **Uganda** | **0.031 · 0.073 · 0.113 · 0.151** | 0.001 · 0.002 · 0.008 · 0.016 |
| Rwanda | 0.004 · 0.010 · 0.015 · 0.021 | 0.001 · 0.001 · 0.001 · 0.002 |
| South Sudan | 0.002 · 0.006 · 0.009 · 0.012 | 0.001 · 0.001 · 0.001 · 0.002 |
| Central African Republic | 0.002 · 0.005 · 0.008 · 0.010 | 0.001 · 0.001 · 0.001 · 0.001 |
| Burundi | 0.001 · 0.002 · 0.004 · 0.005 | 0.001 · 0.001 · 0.001 · 0.001 |
| Republic of the Congo | 0.001 · 0.002 · 0.003 · 0.005 | 0.001 · 0.001 · 0.001 · 0.001 |
| Tanzania | 0.001 · 0.001 · 0.002 · 0.002 | 0.001 · 0.001 · 0.001 · 0.001 |
| Zambia | 0.001 · 0.001 · 0.001 · 0.002 | 0.001 · 0.001 · 0.001 · 0.001 |
| Angola | 0.001 · 0.001 · 0.001 · 0.002 | 0.001 · 0.001 · 0.001 · 0.001 |
| **ANY_NEIGHBOUR** | **0.042 · 0.098 · 0.150 · 0.198** | **0.001 · 0.003 · 0.010 · 0.022** |

No probability is written below 0.001: impossibility is never asserted. ANY_NEIGHBOUR imported
is essentially unchanged on last round (0.042 → 0.042 at `+1`, 0.197 → **0.198** at `+4`): the
extra event-free week cuts κ_raw from 0.0586 to 0.0563, and the incidence scaling rose from
0.936 to 0.984 on the higher anchor week, so κ moved 0.0604 → **0.0609**. Within that total,
**Rwanda rises** (0.018 → 0.021 at `+4`) on Kibirizi's activation, **South Sudan is flat to
slightly up** (0.012 → 0.012) with Aru territory active, **Uganda is almost unchanged**
(0.146 → 0.151), and **CAR falls** (0.016 → **0.010**), the one material move, because
Nord-Ubangi's prevalent confirmed caseload went from 13 in isolation to zero.

**Drivers I could not assess.** (i) Cross-border passenger volumes for the eight neighbours
other than Uganda — the repository's only measured table is DRC→Uganda, so those eight movement
weights are judgments informed only by refugee *stocks*, which are not crossing *flows*;
(ii) informal and river crossings generally, and the Ubangi crossings facing CAR and Republic of
the Congo in particular; (iii) each neighbour's *current* screening and laboratory readiness as
a coverage rate — the WHO grouping of 25 November assigns all nine the same label and publishes
no indicator behind it; (iv) how much of Uganda's formal-crossing restriction is displaced into
informal crossings rather than suppressed — the single biggest uncertainty in the 0.70 entry
factor; (v) the incubation state of any traveller already across a border at the cutoff;
(vi) whether Nigeria's index case was infected in Uganda or in DRC, which is why that event
counts as a fraction; (vii) the epidemiological consequence of the late-November displacement —
about 4 000 people from Nizi into Bunia, and the populations displaced by the attacks that
killed >100 — none of which has a quantified cross-border flow; and (viii) the reverse-direction
implication of the 1 008-person UNHCR repatriation from Burundi into South Kivu on 26 November,
through a province whose crossings still have no isolation arrangement and whose point-of-entry
completeness was 56 % on 29 November.

---

## 7. Deliverable 3.4 — Underreporting (present-state nowcast at the anchor 2026-11-29)

`forecasts/all/underreporting/2026-12-01_full.csv` — 6 rows. The quantity is the share of true
cases (by symptom onset) and true deaths (by date of death) **up to 2026-11-29** that is
**never** reported as confirmed. Reports still pending are not underreporting; they are §8.

### 7.1 Deaths: community-death arithmetic, now with an excess-mortality floor

```
r_D = f_f · q_f + (1 − f_f) · q_c
```

* `f_f` = share of **true** deaths occurring in care, **N(0.190, 0.045)** truncated [0.08, 0.34].
  The *reported* facility share was **15 of 47 (31.9 %)** on 2026-11-27, the only daily split
  published inside the anchor week, against 40.6 % in WHO's week 46. The *true* facility share
  must sit well below the reported one, because facility deaths are nearly all confirmed and
  community deaths are not.
* `q_f` = P(a death in care is reported as a confirmed death), N(0.930, 0.040).
* `q_c` = P(a community death becomes a confirmed death — alert raised **and** body swabbed
  **and** result returned), **N(0.390, 0.150)** truncated [0.10, 0.90], held. The week's record
  pulls both ways: North Kivu processed 122 burial alerts on 27 November with 89 complete
  burials and 79 bodies swabbed, and 71 burials on 29 November with one failure; Ituri carried
  out 47 of 89 (52.8 %) on 24 November and 69 of 100 (69 %) on 26 November with only 17 bodies
  swabbed; Haut-Uélé lost swabs to family withdrawal of consent on 23, 25 and 29 November and
  swabbed **0 of 2** bodies intercepted at its control points; Bas-Uélé carried out **no** safe
  burial at all on 26 or 27 November, explicitly attributing it to weak upward reporting of
  community-death alerts.
* The draws are re-weighted by a Gaussian likelihood on the **observed community share of
  reported deaths**, centred **0.630** with sd **0.065** (last round 0.605 ± 0.060). The datum
  is the mean of the four most recent INSP daily splits (16 Nov 0.513, 19 Nov 0.595, 20 Nov
  0.739, 27 Nov 0.681 → 0.632), set against WHO's week-46 weekly figure of 0.594 and Africa
  CDC's data of 5 November, restated by Reuters on 29 November, that **more than 60 %** of
  deaths still occur outside health facilities. The sd is widened to 0.065 because only one
  daily split falls inside the anchor week.
* **New this round:** a soft one-sided likelihood on `r_D` itself, box **[0.36, 1.00]** with
  softness 0.050 and weight **0.35**, from the Reuters satellite-cemetery analysis. Reuters
  compared new graves in 2026 with the preceding epidemic-free year at Bunia's three main
  cemeteries and reports excess deaths **>1 000 in early November against an official Bunia
  Ebola toll of 707**, i.e. an under-ascertainment factor of at most **1.41** and a death
  reporting rate of at least **0.707** *in Bunia*. It is weighted down to 0.35 and applied as a
  national floor at 0.36 rather than at 0.707 for two stated reasons: excess deaths include the
  indirect mortality that UNICEF measured as a ~42 % fall in essential health-service use in the
  four main hotspots, so not all of the excess is Ebola; and Bunia is the best-covered zone in
  the country, while the national rate also has to carry Mandima, Mambasa, Haut-Uélé and
  Bas-Uélé.

Weighted posterior medians: f_f **0.194**, q_c **0.393**, q_f **0.930**, modelled community
share of reported deaths **0.636** (against the 0.630 datum). **`reporting_rate` for deaths
lands at 0.498**, against 0.475 last round. Effective sample size of the weighted posterior:
**189 039 of 400 000**.

### 7.2 Cases: CFR triangulation, then the direct statements and two model-based anchors

```
r_C = r_D × CFR_true / CFR_reported
```

* `CFR_reported` is the **eventual** reported CFR among reported cases, approximated as
  deaths(anchor) ÷ cases(anchor − L) with L ~ U{8,…,16} days. The crude same-day ratio
  6 082 ÷ 12 366 = **0.4918** understates it (deaths are still pending among recent cases); the
  resolved-case ratio 6 082 ÷ (6 082 + 3 421) = **0.6400** overstates it (recoveries are reported
  late). The lag grid runs **0.5145 (L = 8) to 0.5375 (L = 16)**, median **0.5237**.
* `CFR_true` is the true **population** case fatality, N(0.395, 0.072) truncated [0.25, 0.58],
  **held**, spanning the literature anchors that disagree by ~13 points: EClinicalMedicine's
  meta-analysed historical BDBV CFR of **32.8 % (95 % CI 25.8–40.2)** — an *ascertained* CFR,
  therefore an upper bound on a true population CFR whose denominator also holds milder
  infections — the BMC/CDC benchmark range of **25–51 %**, and the modelled infection fatality
  ratio **0.46**. Weighted posterior median **0.391**. *Tension stated:* the epiforecasts
  posterior puts the outbreak CFR at 0.49–0.55 (30 % CrI), which is a deaths-per-*infection*
  quantity and sits above my whole prior; I do not move the prior for it because it is estimated
  jointly with the very ascertainment quantity it would be used to pin down.
* Four likelihoods are then applied to `r_C` directly:
  (a) Gaussian centred **0.333**, sd **0.080** — Africa CDC's "30 to 40 percent detected" and
  AP's "only about a third", both restated inside the cutoff;
  (b) a soft box on **[0.25, 0.50]**, softness 0.055, weight **0.55** — WHO's "two to four
  times", restated by Reuters on 29 November;
  (c) a soft box on **[0.334, 0.698]**, softness 0.070, weight **0.50** (up from 0.45) — the
  epiforecasts 90 % credible interval of 17 228–36 013 cumulative infections against **12 021**
  laboratory-confirmed cases in the same data (`_externals.py` asserts that this denominator
  equals the in-repo series at 2026-11-24, which it does). Its weight rises because its joint
  fit now **passes** convergence with warnings (worst R-hat 1.02, lowest bulk ESS 60, no
  divergent transitions) rather than failing;
  (d) **new:** a soft box on **[0.45, 0.48]**, softness 0.065, weight **0.28** — Imperial College
  London / INRB, via the WHO Member State deck of 2026-11-11, estimating **46 % (45–48 %)** of
  infections detected nationally with data to 2026-11-08. It is weighted down because its
  quantity is a share of *infections* (hence an upper bound on the never-reported share of
  *symptomatic cases*), because the deck publishes no method, and because the same slide's
  national Rt of 1.25 is far above both other estimates.
* The community-death datum, the `r_D` floor and the four `r_C` likelihoods are evidence about
  the **same draw**, so a single joint weight is applied and **both metrics are read off the
  same weighted posterior**. That keeps the two rows mutually consistent and makes
  r_D ÷ r_C = CFR_reported ÷ CFR_true hold by construction: **1.3507 against
  0.5237 ÷ 0.3909 = 1.3395**, the 0.8 % gap being the separate weighted quantiles of two
  correlated quantities.

### 7.3 Result

| metric | quantity | lo90 | lo50 | **median** | hi50 | hi90 |
|---|---|---|---|---|---|---|
| cases | reporting_rate | 0.285 | 0.333 | **0.369** | 0.406 | 0.461 |
| cases | underreporting_rate | 0.539 | 0.594 | **0.631** | 0.667 | 0.715 |
| cases | underreporting_factor | 2.17 | 2.46 | **2.71** | 3.00 | 3.51 |
| deaths | reporting_rate | 0.380 | 0.447 | **0.498** | 0.552 | 0.633 |
| deaths | underreporting_rate | 0.367 | 0.448 | **0.502** | 0.553 | 0.620 |
| deaths | underreporting_factor | 1.58 | 1.81 | **2.01** | 2.24 | 2.63 |

The three quantities are monotone transforms of **one** distribution:
`underreporting_rate = 1 − reporting_rate` and `underreporting_factor = 1 / reporting_rate`,
with the bounds swapped (the lo90 of the rate maps from the hi90 of the reporting rate).
Checked at all 19 levels in `_validate.py`.

Implied at the anchor: **≈ 33 500 true cases** against 12 366 reported, **≈ 12 200 true deaths**
against 6 082 reported, an implied true cumulative CFR of **0.364** — inside the
EClinicalMedicine 95 % CI (0.258–0.402) and well below the ascertained 0.492.

**The tension with epiforecasts, now largely resolved.** Its 30 % credible interval for
cumulative infections, 22 492–26 813 against 12 021 confirmed, implies a case reporting rate of
**0.448–0.534**, and its 60 % interval **0.405–0.592**; my hi90 for cases is **0.461**, so my
upper tail now overlaps its *central* 30 % interval rather than only its 90 % one. Last round
the two overlapped only over 0.402–0.442. My median is still the lower of the two, for three
stated reasons: (i) its quantity is infections, not symptomatic cases; (ii) the direct agency
statements (Africa CDC, WHO, AP) all sit at 2.5–4× and were all restated inside this cutoff;
and (iii) the in-repo evidence points the same way — on 27 November North Kivu's post-mortem
positivity was **32.1 % (of 78 samples from deaths)** and its control re-sample positivity
**44.7 %**, against 14.3 % among 217 new samples from living patients, the signature of
survivors going unascertained, which is exactly what makes r_C < r_D. But I have moved toward
it, by +0.024 on the case rate and +0.023 on the death rate.

### 7.4 Signals I could not assess

(i) No serological or capture–recapture study of this outbreak exists in the repository, so
there is no direct estimate of unascertained infections; (ii) `national_cumulative_suspected_cases`
has been blank since early August and a news report of 22 November states suspected cases and
deaths are *temporarily excluded* from official counts pending standardisation, so "suspected
cases never tested" cannot be quantified nationally — only the daily alert-investigation lines
exist, and on 28 November the national alert table covered six of the eight affected provinces
with North Kivu absent altogether; (iii) no age/sex breakdown of deaths is published, so
differential ascertainment by group is unassessable; (iv)
`national_suspected_cases_under_investigation` is empty for the whole post-August series, and
the `national_suspected_cases_in_isolation` column fell 40 % between the two weeks in a way the
provincial bed lines contradict (§3.2), so it cannot be used either; (v) care-seeking avoidance
is documented qualitatively — private facilities in Beni are reported to *sequester* suspected
patients, with a workshop on 28 November recommending their closure, and private providers in
Butembo and Katwa are reported to lose their fee when a patient is transferred — but never with
a denominator; (vi) the Reuters excess-mortality analysis cannot be decomposed into direct and
indirect mortality, which is why it enters only as a soft floor; (vii) the Africa CDC statement
that fewer than 15 % of new cases come from contact lists measures *detection route*, not
ascertainment, and is therefore used in §8, not here.

---

## 8. Deliverable 3.5 — Late reporting (cohort week 2026-11-23 → 2026-11-29)

`forecasts/all/future_underreporting/2026-12-01_full.csv` — 18 rows.
`current_week_ending = 2026-11-29`, the latest Sunday on or before the forecast date, which this
round **coincides with `anchor_date`**: the cohort week is exactly the last seven days of
observed data. The cohort is the cases (by symptom onset) and deaths (by date of death) of those
seven days **that will eventually be reported as confirmed** — the recoverable delay only. What
never arrives is §7; the two partition the missing reports with no overlap.

### 8.1 Delay model

**Cases** — a four-component gamma mixture of onset → appearance as a confirmed case:

| component | share | mean (d) | sd (d) | what it is |
|---|---|---|---|---|
| fast | **0.19 ± 0.06** (was 0.22) | 4.5 | 2.5 | already a listed contact under follow-up |
| mid | remainder | **8.2** | 4.0 | community alert → investigation → sampling → laboratory |
| slow | **0.25 ± 0.07** (was 0.26) | 15.0 | 8.0 | detected only at or after death, or retrospectively |
| reconciliation | 0.05 ± 0.025 | 26.0 | 14.0 | added only at a later data reconciliation |

The *fast* share is **cut to 0.19**: Africa CDC's data of 5 November, restated by Reuters on
29 November, put **fewer than 15 %** of new confirmed cases as arising from known contact lists,
and national contact follow-up fell to **74.4 %** on 28 November and 77.8 % on 29 November, with
North Kivu — the province now leading notifications — at **71.5 %**. The *mid* mean is **held at
8.2 d**: the laboratory leg is sound where the cases are (Ituri 15/15 laboratories functional on
28 November after two insecurity suspensions on 25 November, "none left in process" on
26 November; national throughput 369–750 samples/day; the daily positives still reproduce the
series' increments exactly) but weak in the periphery (Haut-Uélé 3/13; Bas-Uélé 37 samples under
analysis on 25 November; Nord-Ubangi 21 under analysis on 26 November). The *slow* share is cut
0.26 → **0.25** because the post-mortem-versus-living positivity gap narrowed: 28–34 % on
samples from deaths against 13–22 % on new samples from the living, where a week earlier it was
30–37 % against 4–10.8 %. Each component mean carries a lognormal multiplier with log sd **0.26**
(raised from 0.25) for the province-level reporting gaps now live in the window — North Kivu
transmitted no alert data at all on 28 November and Tshopo's point-of-entry completeness fell to
56 % on 29 November.

**Deaths** — three components: fast **0.34 ± 0.08** (was 0.37; mean 1.5 d — the person was
already a confirmed case or died in a treatment centre), slow (mean 5.5 d — community death
needing a post-mortem swab, transport and confirmation), reconciliation 0.07 (mean 26 d). The
fast share is cut because deaths inside treatment centres were **15 of the 47 confirmed deaths
of 27 November (31.9 %)**, the only anchor-week split, against 40.6 % in WHO's week 46. The
reconciliation share is **held** at 0.07: the Ituri +314 has still not landed, but the mechanism
is unambiguously live — WHO states explicitly (for 15 November) that "retrospectively added
cases enter the cumulative totals only", which is why its weekly and cumulative series do not
reconcile, and the 2026-07-22 national reconciliation of +369 cases and +236 deaths is in the
series itself.

Within-week onsets are assumed uniform across the seven days (the curve is nearly flat), so a
case with onset on day *j* has (6 − j) days to the cohort week end. Median mean delay:
**cases 9.94 days, deaths 5.46 days** (9.91 and 5.35 last round).

### 8.2 Result (medians; 90 % intervals in brackets)

| metric | quantity | h | median |
|---|---|---|---|
| cases | unreported_this_week | 0 | **0.854** [0.763 – 0.917] |
| cases | late_report_fraction | +1 | **0.485** [0.366 – 0.570] |
| cases | late_report_fraction | +2 | 0.227 [0.131 – 0.310] |
| cases | late_report_fraction | +3 | 0.077 [0.037 – 0.138] |
| cases | late_report_fraction | +4 | 0.031 [0.011 – 0.063] |
| cases | still_unreported_fraction | +1 | **0.365** [0.220 – 0.536] |
| cases | still_unreported_fraction | +2 | 0.138 [0.061 – 0.255] |
| cases | still_unreported_fraction | +3 | 0.058 [0.019 – 0.133] |
| cases | still_unreported_fraction | +4 | **0.026** [0.006 – 0.072] |
| deaths | unreported_this_week | 0 | **0.568** [0.456 – 0.679] |
| deaths | late_report_fraction | +1 | **0.430** [0.364 – 0.488] |
| deaths | late_report_fraction | +2 | 0.075 [0.026 – 0.157] |
| deaths | late_report_fraction | +3 | 0.021 [0.008 – 0.050] |
| deaths | late_report_fraction | +4 | 0.012 [0.004 – 0.023] |
| deaths | still_unreported_fraction | +1 | **0.130** [0.058 – 0.249] |
| deaths | still_unreported_fraction | +2 | 0.055 [0.019 – 0.106] |
| deaths | still_unreported_fraction | +3 | 0.031 [0.007 – 0.069] |
| deaths | still_unreported_fraction | +4 | **0.018** [0.003 – 0.050] |

The identities `unreported_this_week = Σ late_report_+k + still_unreported_+4` and
`still_unreported_+k = unreported_this_week − Σ_{j≤k} late_report_+j` hold **exactly on every
scenario** (maximum path-wise residual 4.4 × 10⁻¹⁶, printed by `_underreporting.py`). Quantiles
are then taken of the scenarios, so at the median level the first identity is off by **+0.007
(cases)** and **+0.010 (deaths)** — expected, and reported rather than papered over. At every
quantile level `still_unreported` is non-increasing in k and ≤ `unreported_this_week`; enforced
in the writer and checked in `_validate.py`.

### 8.3 Reading

Deaths backfill about twice as fast as cases (mean delay 5.46 d vs 9.94 d) and start from a much
lower right-truncation (0.568 vs 0.854), because a large share of deaths belong to people who
were already confirmed cases or who died inside a treatment centre, whereas a case must first be
found. By `+4`, **97.4 % of the cases that will *ever* be reported and 98.2 % of such deaths have
arrived** — a share of the *eventually reported* cohort, not of the true cohort (§9.3). Against
last round, both metrics are marginally **slower** at the week end (cases 0.848 → 0.854, deaths
0.555 → 0.568), entirely because the fast shares were cut on new evidence about detection route
and about where deaths occur; the delay *means* of the components are unchanged for cases and
deaths alike.

**Signals I could not assess.** (i) The repository contains no line list, so the delay
distribution cannot be estimated from onset-to-report pairs — it is built from the component
structure above and the operational evidence, not fitted; (ii) no reporting-delay distribution
is published for this outbreak by INSP or WHO; (iii) the reconciliation component's share rests
on three observed events plus WHO's statement that retrospective additions enter the cumulative
totals only; (iv) whether the Bas-Uélé, Tshopo, Sud-Ubangi and Tchomia stoppages and the North
Kivu alert-transmission gap will produce a *catch-up release* or a permanent loss is genuinely
unknown, and is handled in §4.5 as a 45 % catch-up rather than being pushed into the delay
distribution; (v) how many of the contacts lost when follow-up fell from 81.2 % to 74.4 % will
later surface as community cases or swabbed community deaths rather than never — the split that
decides whether those notifications belong in 3.5 or in 3.4; (vi) whether the 40 % fall in the
national suspected-cases-in-isolation column is a basis change, a definitional change or a real
fall; the provincial bed lines say the first, and the ±0.06 band on the fast share plus the
widened component-mean dispersion span the alternatives.

---

## 9. Cross-deliverable coherence (Step 4)

### 9.1 Numbers ↔ turning points

They come from **one** object: the 400 000-path predictive distribution in `_model.py`. The
Numbers quantiles and the regime probabilities are computed in the same run from the same
`wc_adj` / `wd_adj` arrays; no path is classified by its median. The consistency is visible in
the published numbers: the median weekly rate ÷ `W_now` is 0.973, 0.984, 1.001, 0.997 for cases,
i.e. the median path sits near the centre of the `continued_trend` band (−12.2 % … +13.2 % at
`+1`) at every horizon, and `continued_trend` is correspondingly the modal regime (0.72 → 0.62).
P(rate > `W_now`) is 0.41–0.50, the probabilistic restatement of "flat, with the `+1` week
suppressed a little by the reporting gaps". The same correspondence holds for deaths (median
ratio 0.969 → 0.977, P(>now) 0.39–0.46, `continued_trend` 0.71 → 0.59).

### 9.2 Numbers ↔ underreporting

The Numbers forecast **reported** counts, so ascertainment enters them only through *change* in
reporting over the window, not through its level. **I assume stable ascertainment**:
`ASCERT_DRIFT_MEAN_DAY = 0` with a symmetric ±1.7 %/wk band at 1 sd (§4.7). The nowcast in §7 is
therefore a statement about the *level* of ascertainment (cases 0.369, deaths 0.498) that is
held constant inside the four weeks, not a correction applied to the Numbers. Note that §7's
revision this round is a revision of the *level*, not of any trend, so it leaves the Numbers
untouched by construction — which is the right behaviour, because nothing in the week's evidence
says ascertainment *changed*, only that it was better than I had estimated all along.

The **reported death-to-case relationship is kept consistent with the different ascertainment of
the two metrics**. The model's median reported death:case ratio over the window is 0.518 → 0.510,
against the 13-week geometric mean of 0.4996, the 6-week-half-life EWMA of 0.5073 and the anchor
week's 0.521. Those reported ratios are an *ascertainment-weighted* quantity: with r_C = 0.369
and r_D = 0.498, the implied **true** weekly death:case ratio is
0.4996 × (0.369 ÷ 0.498) = **0.370** — and §7 independently reports an implied true cumulative
CFR of **0.364** on the cumulative totals, a 1.7 % gap that is the onset-to-death lag between the
two bases. Holding both reporting rates fixed is what makes the reported ratio stable in the
forecast; had I let case ascertainment improve inside the window, the reported ratio would have
had to fall faster than the OU reversion already does, and the data do not show that.

### 9.3 Late reporting ↔ underreporting

The two partition the missing reports: §7 covers reports that never arrive, §8 the delay among
reports that do. Assuming the cohort's ascertainment matches §7, the implied share of the cohort
week's **true** cases and deaths reported by `+k` is `reporting_rate × (1 − still_unreported_+k)`
(`_underreporting.json → cohort_true_reported_by_k`):

| +k | cases | deaths |
|---|---|---|
| +1 | 0.369 × (1 − 0.365) = **0.234** | 0.498 × (1 − 0.130) = **0.433** |
| +2 | 0.369 × (1 − 0.138) = **0.318** | 0.498 × (1 − 0.055) = **0.471** |
| +3 | 0.369 × (1 − 0.058) = **0.348** | 0.498 × (1 − 0.031) = **0.483** |
| +4 | 0.369 × (1 − 0.026) = **0.359** | 0.498 × (1 − 0.018) = **0.489** |

These are plausible and internally consistent: each converges from below to its all-time
reporting rate (0.369 and 0.498) without crossing it, the convergence is faster for deaths (by
`+2` the cohort's deaths are at 95 % of the long-run rate, cases at 86 %), and the `+1` values
are low in the right way — a week after its own end, only about a quarter of the cohort's true
cases and two fifths of its true deaths are on the books. The deaths figure at `+1` (0.433) is
1.85 × the cases figure (0.234), close to the ratio that the mean delays (5.46 d vs 9.94 d) and
the truncations (0.568 vs 0.854) express. `_validate.py` checks at every horizon that the bridge
value is strictly positive and strictly below the all-time rate.

### 9.4 Late reporting ↔ numbers

Late reports arriving inside the horizon intervals are part of the reported counts in §4. The
two are kept consistent in three places. (i) The §8 delay distribution describes the *steady
state* that the §4 level estimate `L0` already embodies: `L0` is fitted on reported increments,
which are themselves the convolution of true onsets with that delay, so **no extra backlog is
added on top** — doing so would double-count. (ii) What §4 adds beyond the steady state is only
the **departures** from it: the `DISRUPT` suppression of 4.5 % with 45 % catch-up, the 17 %
backlog release and the 9 % harmonisation step, and the mean weekly reporting multiplier of
0.979, 0.993, 1.012, 1.010 is the whole of that departure. (iii) **The recent dip is read in the
light of §8.** The dip in question this round is a single day — 48 confirmations on 2026-11-29
against a seven-day mean of 68.6 — and it follows the day on which North Kivu transmitted no
alert data at all. §8's component means are *held* rather than raised because the laboratory leg
is not the bottleneck where the cases are (Ituri 15/15 functional, none in process; the daily
positives reproduce the increments exactly), and §4 carries the low day inside `L0` (a blend of
the BMA intercept with the 7- and 14-day rates, so one day moves it by at most ~0.4 %) rather
than adding a pending-confirmation catch-up. `DISRUPT_CATCHUP = 0.45` matches §8's reading that
what the strikes and the province reporting gaps cost is partly case *finding*, of which only
part is recoverable and the rest belongs in §7. Symmetrically, the +5.7 % rise in the anchor
week is **not** attributed to a backlog release: the laboratory line shows positivity rising on
similar throughput (§3.2), which is a real-incidence signature, not a queue clearing.

### 9.5 Spillover ↔ the rest

Same anchor (2026-11-29), same anchor-week national count (480, asserted equal in
`_validate.py`), same hotspot read. The DRC trajectory enters each neighbour's probability in
three explicit places:

1. **Through κ.** The national incidence scaling `(480 / 492.1)^0.65 = 0.984` is taken from the
   same anchor week that sets `L0` in §4, so the anchor week's 2.5 % shortfall against the
   event-free-period mean is a 1.6 % cut in the total spillover hazard — four-fifths smaller
   than last round's 6.4 % cut, which is the direct consequence of the upturn in §3.1. The
   probabilities in §6 are conditioned on today's incidence, not on the forecast distribution —
   a deliberate simplification, since the hazard is dominated by the event-free base rate
   (23 weeks, 0.6 events) rather than by week-to-week incidence. A `reacceleration` outcome in
   §5 would push κ up in the following rounds; a `peak_decline` would push it down.
2. **Through the province split.** The same split that drives the §4 geography drives the §6
   allocation: North Kivu's rise from 39.5 % to 42.2 % of national cases feeds Uganda's pressure
   directly (its border share there is the largest single term in the model), while Ituri's fall
   from 54.5 % to 52.2 % pulls the other way, and Nord-Ubangi's confirmed caseload going to zero
   is what halves CAR's probability.
3. **Through the zone-level read that §3.3 and §5.1 share.** Uganda's probability is carried
   mainly by the Mutwanga–Beni–Oicha corridor (the two largest measured crossings, Busunga
   9 158 and Mpondwe 7 326 passengers a week) plus Aru/Ariwara and the Bunia hub, not by Mahagi
   (last case 2026-11-04) or Tchomia (26 days case-free). That is the same fact that makes North
   Kivu's curve look controlled in Butembo and Katwa but not in Beni — and the
   `reacceleration` probability of 0.15 at `+4` for cases is, geographically, mostly a statement
   about Beni and Kibirizi, which **are** border axes, which is why Uganda's and Rwanda's numbers
   did not fall with the extra event-free week while CAR's did.

Finally, §7's underreporting feeds §6 through the province under-ascertainment multipliers
(Ituri 1.00 up to Nord-Ubangi 2.80), which convert reported cases into *true* border pressure.
Their average, weighted by the province shares, is **1.11** — close to what a uniform
under-ascertainment would give from the national case reporting rate, and deliberately higher
where §7's own evidence of ascertainment failure is strongest (Haut-Uélé's 3-of-13 laboratories
and 0-of-2 intercepted bodies, Bas-Uélé's absent burials, Sud-Ubangi's missing contact data).

---

## 10. What changed this round, and why — summary

| | 2026-11-24 | **2026-12-01** | why |
|---|---|---|---|
| anchor | 11-20: 11 762 / 5 775 | **11-29: 12 366 / 6 082** | nine more days of data |
| anchor-week counts | 446 / 243 | **480 / 250** | two consecutive rising weeks |
| `+1` window | 9 days | **7 days** | the anchor is a Sunday |
| previous `+1`, scored | — | cases 604 vs 544 (pct 81.9), deaths 307 vs 289 (pct 70.0) | both inside the band, both high |
| central growth, cases | −1.00 %/wk | **−0.34 %/wk** | flatter BMA (−0.44 vs −1.47), a now slightly negative epiforecasts anchor (−1.05 vs +0.35 %/wk), and effects tilting up |
| Rt proxy | 0.978 | **0.993** | |
| `+4` new cases median | 429 (to 12-20) | **467 (to 12-27)**; 469 at 12-20 | +9.3 % for the same week |
| `U_cases` / `U_deaths` | 0.081 / 0.056 | **0.033 / 0.033** | five very similar weeks |
| `continued_trend`, cases `+1` | 0.71 | **0.72** | flatter regime, lower realised volatility |
| `peak_decline`, cases `+1` | 0.20 | **0.16** | `DISRUPT` cut from 0.65 × 6 % to 0.55 × 4.5 % |
| ANY_NEIGHBOUR imported `+4` | 0.197 | **0.198** | one more event-free week against higher incidence |
| CAR imported `+4` | 0.016 | **0.010** | Nord-Ubangi's confirmed cases in isolation 13 → 0 |
| Rwanda imported `+4` | 0.018 | **0.021** | Kibirizi (Rutshuru) newly active 2026-11-22 |
| case reporting rate | 0.345 | **0.369** | Imperial/INRB 46 % detection; the epiforecasts interval rose |
| death reporting rate | 0.475 | **0.498** | community share 0.605 → 0.630; the Reuters Bunia excess-mortality floor |
| cases `unreported_this_week` | 0.848 | **0.854** | fast share cut 0.22 → 0.19 on "fewer than 15 % from contact lists" |
| deaths `unreported_this_week` | 0.555 | **0.568** | fast share cut 0.37 → 0.34 on 15 of 47 facility deaths on 27 November |

---

## 11. Self-check (`_validate.py`, run on the written CSVs)

```
969 CHECKS PASSED, 0 FAILED
```

* **Headers** exactly as specified for all five files; row counts **16 / 40 / 80 / 6 / 18**.
* **Shared frame** identical everywhere: `forecast_date` 2026-12-01, `anchor_date` 2026-11-29,
  `days_from_anchor` 7/14/21/28, `horizon_date` 2026-12-06, 2026-12-13, 2026-12-20, 2026-12-27;
  `current_week_ending` 2026-11-29 and `horizon_week_ending` = `horizon_date` at the same `+k`.
* **Interval ordering** `lo90 ≤ lo80 ≤ … ≤ median ≤ … ≤ hi90` on every row of Numbers,
  Underreporting and Late reporting.
* **Numbers**: cumulative ≥ anchor and non-decreasing across horizons at every level;
  `+1` cumulative = anchor + `+1` new at all 19 levels for both metrics; all values non-negative
  integers.
* **Turning points**: `continued_trend + any_substantial_change = 1` and
  `any = plateau + peak_decline + reacceleration` exactly, at 2 dp, for both metrics and all four
  horizons; regimes defined on **new** cases and **new** deaths; probabilities taken from the
  Numbers paths; non-monotonicity across horizons permitted and present (cases `peak_decline`
  0.16, 0.14, 0.14, 0.16).
* **Spillover**: nine land-border neighbours + `ANY_NEIGHBOUR`, DRC never a neighbour row;
  non-decreasing in k; `local ≤ imported` everywhere; `max_i p_i ≤ ANY ≤ min(1, Σ_i p_i)` on the
  rounded values at every horizon for both events; 3 dp.
* **Underreporting**: `underreporting_rate[q] = 1 − reporting_rate[mirror(q)]` and
  `underreporting_factor[q] = 1 / reporting_rate[mirror(q)]` at all 19 levels for both metrics,
  within rounding; `reporting_rate ∈ (0, 1]`; rates 3 dp, factor 2 dp.
* **Late reporting**: identities exact on every scenario (max residual 4.4 × 10⁻¹⁶); median
  identity gaps +0.007 (cases) and +0.010 (deaths), reported; `still_unreported` non-increasing
  in k and ≤ `unreported_this_week` at every quantile level; all fractions in [0, 1], 3 dp.
* **Step-4 relationships**: §9.1 (one distribution, verified by construction in `_model.py`),
  §9.2 (stable ascertainment asserted in `_validate.py`; reported death:case consistent with
  r_C ≠ r_D, checked as r_D/r_C = CFR_rep/CFR_true within 0.02), §9.3 (the implied cohort-reported
  shares checked to converge to but not cross the all-time rates), §9.4 (no double-counted
  backlog; the dip read through §8), §9.5 (same anchor, same province split, hazard scaled by the
  same anchor-week count, asserted equal).
* **Traceability**: every CSV value is produced by one of the scripts in §1.4 from the parameters
  named in §4–§8; every current-outbreak figure traces to
  `data/processed/DRC_numerical_data_daily.csv`, `data/processed/uganda/`,
  `data/spread-summaries/`, `data/context-summaries/`, `data/npi-summaries/`,
  `data/pharma-summaries/` or `data/raw/bdbv2026_mobility_data/`; every web input is cited with a
  URL or outlet and a date in §1.2, and the arithmetic done on web inputs is in `_externals.py`.
