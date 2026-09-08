# Reporting-delay / backfill nowcast — most recent reporting week
## 2026 Bundibugyo virus disease outbreak, DR Congo (+ Uganda, conditional)

| field | value |
|---|---|
| `forecast_date` | **2026-09-08** |
| `current_week_ending` | **2026-09-06** (ISO week 36, Mon 2026-08-31 → Sun 2026-09-06) |
| `anchor_date` | **DRC 2026-09-05** — last reporting day in the repo, INSP SitRep **N° 114**, published 2026-09-06. **Uganda 2026-07-28** — dashboard as-of date, frozen for 42 days. |
| affected countries | **DRC** — active transmission, **61 of 151 health zones** in six provinces. **Uganda** — retained per task but has **no active transmission**: MoH declared the outbreak over **2026-07-28**, WHO's end-of-outbreak declaration followed in late August; its 18 rows are an explicitly **conditional re-introduction-detection profile** (§2, §6). France and Germany excluded (single imported / medevac case, no local transmission). |
| horizons | `+1` 2026-09-13 · `+2` 2026-09-20 · `+3` 2026-09-27 · `+4` 2026-10-04 |
| output | `forecasts/future_underreporting/2026-09-08_full.csv` — 36 rows (18 per country) |
| model | `reasoning/2026-09-08_future-underreporting-full_model.py` (seed 20260908, 400 000 draws), parameters in `..._frame.json`, diagnostics in `..._diagnostics.json` |
| implied counts | `reasoning/2026-09-08_future-underreporting-full_implied_counts.py` |
| self-check | `reasoning/2026-09-08_future-underreporting-full_check.py` — **494 checks, ALL PASSED** |

**What is estimated.** For the cohort of **true occurrences** in the week ending
2026-09-06 (symptom onset for cases, date of death for deaths):
`unreported_this_week` = the share **not** in that week's reports as of the
anchor; `late_report_fraction` = the **incremental** share arriving as late
reports in each of the four following weeks; `still_unreported_fraction` = the
cumulative share still missing. This is **recoverable reporting delay /
backfill**. It is *not* the permanent undercount, and it is *not* a four-week
count forecast. The `+4` residual is the **bridge** to the separately estimated
permanent undercount (§7).

**Headline (medians, fractions of the week-36 TRUE cohort).**

| country | metric | `unreported_this_week` (90%) | Σ late `+1..+4` | `still_unreported_+4` (90%) |
|---|---|---|---|---|
| DRC | cases | **0.957** (0.924–0.979) | 0.332 | **0.625** (0.514–0.729) |
| DRC | deaths | **0.841** (0.774–0.897) | 0.412 | **0.429** (0.322–0.542) |
| Uganda | cases | **0.917** (0.711–0.995) | 0.775 | **0.142** (0.049–0.298) |
| Uganda | deaths | **0.955** (0.823–0.995) | 0.583 | **0.372** (0.221–0.542) |

> **Read horizon 0 with care.** The current reporting week is **one report-day
> short**: the repo holds SitReps N° 109–114 (reporting days 31 Aug – 5 Sep) but
> not the Sunday 6 September report, so **`cut_0 = 5`**, against `cut_0 = 6` in
> last week's vintage. Horizon 0 is therefore not directly comparable with the
> 2026-09-01 note; `still_unreported_+4` is (it is invariant to the convention).
> On a matched `cut_0 = 6` convention this week's horizon 0 would be **0.937**
> (DRC cases) and **0.792** (DRC deaths), against 0.944 and 0.828 last week —
> i.e. the underlying pipeline got **faster**, especially for deaths (§5).

---

## 1. Sources

### 1.1 In-repo numerical series (every outbreak figure traces here)

| file | what is used |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | national cumulative confirmed cases / deaths / recoveries by report date, **2026-05-14 → 2026-09-05**. Week-36 rows used as-is (see §3.1). **Unlike the 2026-09-01 vintage, this snapshot needs no repairs** — the three mis-mapped rows of 27, 29 and 30 August (which last week's note had to fix by hand) now read **5 863 / 2 824**, **6 041 / 2 911** and **6 100 / 2 950**, matching the SitReps. `national_cumulative_suspected_cases` has still not advanced since 2026-08-04, so the suspected-case channel contributes nothing. |
| `data/processed/DRC_numerical_data_daily_metadata.json` | provenance. `github` block: <https://raw.githubusercontent.com/INRB-UMIE/BDBV2026-Data/main/data/insp_sitrep/processed/>, `latest_date` **2026-09-05**, `latest_value` **6 604 cases / 3 175 deaths**. `insp_fallback` (the anchor row): SitRep **N° 114**, post <https://insp.cd/sitrep-n114-mvebdb-06-09-2026/>, PDF <https://insp.cd/wp-content/uploads/2026/09/SitRep_MVEBDB_114_05_09_2026.pdf>. |
| `data/processed/uganda/numerical_data_uganda_cases.csv`, `..._numerical_values.csv`, `..._metadata.json` | Uganda: **0 new confirmed cases on every day 2026-06-22 → 2026-07-28**; 20 cumulative confirmed, 2 deaths, 18 recoveries, **0 contacts under follow-up**, `latest_total_persons_tested` **3 525** (unchanged from the previous two vintages — no retroactive edit observed). `dashboard_as_of_date` **2026-07-28**, `dashboard_updated_relative` **"Updated 42 days ago"**. |
| `forecasts/underreporting/2026-09-08_full.csv` | the separately estimated **permanent** undercount, imported as `alpha` (§4). **Same `forecast_date` and identical anchors** (DRC **2026-09-05**, Uganda **2026-07-28**), so no staleness allowance is needed and the concentration divisor stays at **1.06**. Values: DRC cases `reporting_rate` **0.413** (90% 0.313–0.537), DRC deaths **0.624** (0.516–0.737), Uganda cases **0.874** (0.721–0.956), Uganda deaths **0.665** (0.486–0.803). |

### 1.2 In-repo qualitative summaries (the reporting-dynamics signal)

| file | reporting-dynamics content used |
|---|---|
| `data/spread-summaries/spread_summary.json` (77 records; INSP reporting days to **2026-09-05**, WHO external SitRep **15** now present) | SitRep-level national cumulative totals and the daily new-confirmation / community-post-mortem-death / intra-CTE-death split for **N° 109–114 (31 Aug – 5 Sep)** — the week-36 reconstruction of §3.1; WHO external SitRep **15** (data as of **2026-08-23**) for the provincial 21-day trends and the Uganda/France closed-outbreak status. |
| `data/context-summaries/context_summary.json` (215 records; INSP to **2026-09-05**) | WHO's batch-reporting quantification for the week to 26 July; the unallocated Ituri treatment-centre death queue (339 → 366); the daily alert-volume and contact-follow-up series 31 Aug – 5 Sep; the point-of-entry completeness log; INSP's standing data-quality footnotes; WHO's 8-day median onset→death. |
| `data/npi-summaries/npi_summary.json` (167 records, to **2026-09-05**) | provincial laboratory throughput and the living/deceased split of each day's positives 31 Aug – 5 Sep; Ituri and North Kivu death-alert, safe-and-dignified-burial and post-mortem-swab counts including files carried over; the strike log. |
| `data/pharma-summaries/pharma_summary.json` | bed capacity / occupancy, and the publication convention ("for 5 September 2026 (reported 6 September 2026)"). |
| `data/web_research/{other_findings,flexible,effectiveness,acceptance}_summary.json` | directional cross-checks on `alpha` only (§7) and the Uganda end-of-outbreak record. |
| `data/raw/bdbv2026_mobility_data/README_bdbv2026_mobility_data.md` + `manifest.json` | structural detection-lag context. **Snapshot unchanged for the sixth consecutive run** (`checked_at` 2026-07-27T00:18:32Z, hash `62c051…`, 68 files) — structure, not new temporal signal. Used in §3.5: OSRM road times put **Buta 20.3 h from Bunia** and **Ganga 4.6 h from Buta**, **Wamba 3.2 h from Isiro**, **Kayna (the week's new health zone) 2.3 h from Butembo**; the cross-border vector gives **Mutwanga/Mpondwe 7 326 passengers/week**, Kamango/Busunga 9 158, Mahagi/Goli 4 150. |
| `reasoning/2026-09-01_future-underreporting-full.md` | prior, **updated not copied**; every parameter is re-derived below and the deltas are itemised in §6. |

### 1.3 Method and delay-parameter sources from the web (methods only)

All fetched or verified **in this run, 2026-09-08**. No current-outbreak figure
comes from the web; no delay parameter is recalled from memory.

| source | used for |
|---|---|
| McGough SF, Johansson MA, Lipsitch M, Menzies NA. **Nowcasting by Bayesian Smoothing (NobBS)**, PLOS Comput Biol 2020;16(4):e1007735 — <https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1007735> | model skeleton. Verified verbatim: "Let n_{t,d} be the number of cases reported for week t with delay d"; "at week t = T, only the cases reported with delay d = 0 are observable; cases reported with longer delays will be known in future weeks"; the intensity "log(λ_{t,d}) = α_t + β_d"; "Since β_d represents a probability vector containing delays = 0, …, D, we place on it a Dirichlet prior"; and the acknowledged limitation that "the estimated probability of delay d is assumed to apply to all reporting weeks in the moving window". |
| **Nowcast-It: a practical toolbox for real-time adjustment of reporting delays in epidemic surveillance** — <https://pmc.ncbi.nlm.nih.gov/articles/PMC12737790/> | (i) "Weekly time intervals are mostly used as a compromise between maximizing temporal resolution and reducing reporting irregularities in batch-reported daily counts and inaccuracies in retrospectively ascertained dates of onset" → weekly cohort with daily occurrence weights; (ii) the moving window *m*, because "it is more likely for the reporting patterns to be similar (stationary) across few weeks or days than across the entirety of the epidemic period" → the delay is calibrated on weeks 33–36 only; (iii) for sudden jumps the guidance is to treat them as outliers or to "replace the last data point … as the running median of the previous three data points" → the harmonisation channel is modelled **separately** (`q`, `H_k`) rather than force-fitted; (iv) "The 95% prediction limits are derived using the statistical estimations introduced by Lawless, modified by assuming non-stationary reporting delay probabilities." |
| Charniga K, et al. **Best practices for estimating and reporting epidemiological delay distributions**, PLOS Comput Biol 2024;20(10):e1012520 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC11516000/> | verbatim: "We recommend always analyzing delay distributions as forward distributions and accounting for potential biases (i.e., censoring and right truncation)"; "Not accounting for right truncation can lead to underestimating the mean delay"; "Epidemiological data are almost always doubly interval-censored due to discretization of the end points of the intervals being measured" (hence the **+0.5-day** continuity correction); "Do not adjust for right truncation and dynamical bias at the same time early in an outbreak as doing this can lead to overadjustment" — so the growth tilt is applied **only** to occurrence-day weights *inside* the cohort week. |
| **baselinenowcast** (epinowcast) — <https://www.epinowcast.org/posts/2025-08-17-baselinenowcast/> | verbatim: an "empirically-driven chain ladder method" that "uses historical reporting patterns to estimate not-yet-reported cases" from a "reporting triangle … indexed by reference date (rows) and delay (columns)". Cited for the **negative** result: that input does not exist for this outbreak (§3.2), which is why the delay PMF is specified from evidence rather than fitted. |
| Akhmetzhanov AR / Chowell G, et al. **Analyzing and forecasting the Ebola incidence in North Kivu, DRC, 2018–19 in real time**, Epidemics 2019;27:123–31 — <https://www.sciencedirect.com/science/article/pii/S1755436519300234> (publisher page 403 to the fetcher; parameters re-verified 2026-09-08 by web search of the same article) | central mature-response anchor: onset→report **Weibull, mean 11.7 d (95% CI 11.6–11.7), sd 7.0 d (6.9–7.1)**, selected over gamma / lognormal / exponential. |
| Tariq A, Roosa K, Mizumoto K, Chowell G. **Assessing reporting delays and the effective reproduction number: the Ebola epidemic in DRC, May 2018–January 2019**, Epidemics 2019;26:128–33 — <https://www.sciencedirect.com/science/article/pii/S175543651830166X> (re-verified 2026-09-08 by search) | delay **trajectory**: an **81.1% decline** in the average reporting delay from May to September 2018, with **the last four epidemic weeks at 1.7 weeks (95% CI 1.6–1.9)** = 11.9 d. |
| Mizumoto K, et al. **Spatial variability in the reproduction number of EVD, DRC, Jan–Sep 2019**, Eurosurveillance 2019;24(42):1900588 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC6807257/> | verbatim: "a decline in the reporting delay from an average of **25.7 (CI: 17.4–36.04) days in February 2019 to 11.02 (CI: 10.28–11.8) days in September 2019**" — the upper end of the plausible range. |
| Vossler H, et al. **Analysis of individual-level data from the 2018–2020 Ebola outbreak in DRC**, Sci Rep 2022;12:5534 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC8972744/> | verbatim: "Removal defined as either a death/recovery at home or transfer to an Ebola treatment center (ETC)", with average onset→removal **6.0 d in wave 1 falling to 4.6–4.7 d in wave 3**. The **floor** on the front end of the case delay. |
| **NEW THIS RUN** — *The impact of diagnostic delays and timeliness of response on Ebola disease outbreak-level case-fatality ratios in Uganda (2000–2023): a rapid systematic review and meta-analysis* — <https://pmc.ncbi.nlm.nih.gov/articles/PMC12605935/> (fetched 2026-09-08) | the first **species-matched** delay anchor in this series. Verbatim for the **Bundibugyo 2007** outbreak: "**Mean delay onset to confirmation: 7.4 days (range 2–16)**"; also Gulu 2000 RT-PCR turnaround "from approximately six days at the epidemic's onset to under 48 h by week 5", and Mubende 2022 mobile GeneXpert "sample-to-result turnaround times … approximately six hours". This is what pulls the DRC case-delay median **down** this week and it is the basis of the Uganda parameters. |

### 1.4 External figures used only as directional cross-checks

From `data/web_research/other_findings_summary.json`, not used as model inputs:
WHO's "two to four times official figures" (STAT/AP, 22 July 2026) and Africa
CDC's Yap Boum — "only 30–40% of cases have been detected" (AP, 21 August 2026).
The imported DRC case `alpha` of **0.420** still sits just above the top of
Boum's range.

---

## 2. Frame

**DRC — active, still expanding, reported case flow rebounding.** INSP SitRep
N° 114 (reporting day 2026-09-05): **6 604 confirmed cases, 3 175 confirmed
deaths** (crude CFR 48.1%); **61 of 151 health zones** in six provinces
(Ituri 28/36, North Kivu 16/34, Haut-Uélé 6/13, Tshopo 7/23, South Kivu 1/34,
Bas-Uélé 3/11). One new health zone inside the cohort week: **Kayna (North
Kivu), 4 September** — the 61st. WHO external SitRep **15** (data as of
2026-08-23) is now in the snapshot: 5 584 cases / 2 680 deaths, **563 new cases
and 302 new deaths since report 14** — exactly the repo's week-34 increment, and
with **no retrospective-reconciliation quantification**, i.e. WHO identified no
batch content in that week. Its 21-day provincial comparison has **Ituri −13.4%
cases** but **North Kivu +32.5%**, **Haut-Uélé +122.2%** and Tshopo newly
affected in two more zones: the epidemic is redistributing towards the provinces
with the thinnest confirmation capacity.

**Uganda — retained in the CSV, but the outbreak is closed.** MoH declared it
over on **2026-07-28** (no confirmed case since 21–22 June 2026); WHO's
end-of-outbreak declaration followed in late August, and WHO SitRep 15 already
lists Uganda's 20 confirmed cases / 2 deaths (plus 1 probable case and 1 probable
death) as **historical totals** with "controlled" status. Uganda's expected
week-36 true cohort is therefore **zero** and its implied late counts are **0**.
Its 18 rows answer a *conditional* question: **if** a BDBV occurrence had
happened in Uganda in week 36 under the current post-declaration regime, how
would it fill in? The regime is not vacuous — Africa CDC keeps calling for
sustained cross-border readiness at Mahagi, Aru and Ariwara, and the DRC-side
zones on the Uganda axis (Mutwanga on Mpondwe, Beni, Butembo, Katwa, Biena,
Manguredjipa, now Kayna) are all actively transmitting.

**Excluded and noted:** **France** (single imported confirmed case, discharged
2026-07-04; WHO SitRep 15 records 50 consecutive case-free days and treats the
episode as over) and **Germany** (single medically evacuated humanitarian
worker). Both are single imported / medevac events with no local transmission.

**Current week and anchor.** ISO week 36 = Mon 2026-08-31 → Sun 2026-09-06, so
`current_week_ending = 2026-09-06`. The repo's DRC series ends at the reporting
day **2026-09-05** (SitRep N° 114, published 6 September), so the anchor covers
**6 of the week's 7 report-days** and **`cut_0 = 5`** (Saturday, index 5 counting
Monday = 0). Horizon 0 is measured as of the anchor, the same convention as every
previous vintage; what differs from last week is that the anchor no longer
coincides with the week's end. §5 gives the matched `cut_0 = 6` counterfactual.

---

## 3. Evidence and arithmetic

### 3.1 Week-36 reconstruction — reconciles exactly, no in-week retrospective content

From `spread_summary.json` (SitReps N° 108–114), cross-checked against
`DRC_numerical_data_daily.csv`:

| reporting day | SitRep | cum. cases | Δ | cum. deaths | Δ | community PM-swab deaths | intra-CTE deaths |
|---|---|---|---|---|---|---|---|
| 08-30 (Sun) | 108 | 6 100 | — | 2 950 | — | 19 | 20 |
| 08-31 (Mon) | 109 | 6 186 | +86 | 3 007 | +57 | 43 | 14 |
| 09-01 (Tue) | 110 | 6 250 | +64 | 3 039 | +32 | 25 | 7 |
| 09-02 (Wed) | 111 | 6 342 | +92 | 3 072 | +33 | 24 | 9 |
| 09-03 (Thu) | 112 | 6 436 | +94 | 3 095 | +23 | 17 | 6 |
| 09-04 (Fri) | 113 | 6 522 | +86 | 3 134 | +39 | 30 | 9 |
| 09-05 (Sat) | 114 | 6 604 | +82 | 3 175 | +41 | 32 | 9 |

86+64+92+94+86+82 = **504** = 6 604 − 6 100, and 57+32+33+23+39+41 = **225** =
3 175 − 2 950; every day's community + intra-CTE split also sums to that day's
death total. **No identifiable retrospective content anywhere in week 36 so far,
for either metric** — the second consecutive such week, and the sixth
consecutive week without a harmonisation dump.

Weekly increments (last report of each ISO week, differenced):

| ISO week | span | new confirmed cases | new confirmed deaths | deaths/cases |
|---|---|---|---|---|
| 30 | 07-20 … 07-26 | **839** | **470** | 0.560 |
| 31 | 07-27 … 08-02 | 540 | 270 | 0.500 |
| 32 | 08-03 … 08-09 | 579 | 304 | 0.525 |
| 33 | 08-10 … 08-16 | 640 | 367 | 0.573 |
| 34 | 08-17 … 08-23 | 563 | 302 | 0.536 |
| 35 | 08-24 … 08-30 | 516 | 270 | 0.523 |
| **36** | **08-31 … 09-05 (6 of 7 days)** | **504** | **225** | 0.446 |

**Truncation adjustment for the missing Sunday** (`..._implied_counts.py`): the
Sunday share of a week's flow, measured on weeks 33–35, is **0.83** of a mean day
for cases and **0.97** for deaths (Sundays 76/70/59 cases and 53/38/39 deaths).
Applied to week 36's 84.0 cases and 37.5 deaths per day, the 7-day equivalents
are **≈ 574 cases** and **≈ 261 deaths**. So the reported case flow has
**turned back up** — 640 → 563 → 516 → **574** (×1.11 on week 35) — while deaths
are flat to slightly down, 367 → 302 → 270 → **261** (×0.97). This is the
principal reason the growth tilt is re-centred above zero (§4).

*Ex-post calibration of the previous vintage.* Last week's note observed all
seven of week 35's report-days and needed no truncation adjustment, so there is
no new out-of-sample test of the Sunday factor this run; the three prior tests
(week 32 → −1.6% / −3.8%, week 33 → +2.8% / −0.3%, week 34 → −0.5% / +2.0%)
stand and remain unbiased at the few-per-cent level.

### 3.2 A reporting triangle still does not exist, so backfill must be measured from the narrative

INSP publishes a **report-date** cumulative that only moves forward, and no past
date is revised in place. The consequence is structural: the input that
`baselinenowcast` and NobBS require — counts indexed by *reference date* × *delay*
— **is not observable for this outbreak**, and realised backfill of an occurrence
week cannot be read off the series, because late reports appear as increments on
later report dates, indistinguishable from current flow. The delay PMF must
therefore be assembled from (i) WHO's explicit batch quantification, (ii) INSP's
onset-curve completeness statements, (iii) the observable operational workflow
(alerts, swabs, laboratory throughput, files carried over), and (iv) the cited
DRC / Bundibugyo EVD literature — §3.3–§3.6.

### 3.3 The batch / harmonisation channel: a **sixth** clean week, and now 45 days overdue

> **WHO external situation report 11 (data as of 2026-07-26):** of the **839
> additional confirmed cases and 470 additional confirmed deaths** reported since
> 19 July, **272 cases and 174 deaths were identified through retrospective data
> reconciliation (batch reporting)** and "therefore do not necessarily represent
> new infections or deaths that occurred during the reporting period".

> **WHO report 12 (data as of 2026-08-02):** the much smaller increases are
> attributed to **"the absence of the large retrospective data reconciliation
> that had inflated the previous week's rise"**.

That remains the only authoritative measurement of the batch channel — batch
share **272/839 = 0.324** of the week's case reports and **174/470 = 0.370** of
its death reports — and the 22 July single-day consolidation (**+369 cases /
+236 deaths**, CSV 07-21 → 07-22, against a typical daily +60/+35) remains the
only directly observed dump. WHO report 15 (now present) quantifies no new batch.

Recalibrating `q` — the share of ever-reported occurrences that arrive **only**
through harmonisation — on current reporting volumes:

| accumulation window | cases reported | q from WHO's 272 | q from the 22-Jul dump (369) | deaths reported | q from WHO's 174 | q from the dump (236) |
|---|---|---|---|---|---|---|
| 4 wk (wk33–36) | 2 223 | 0.122 | 0.166 | 1 164 | 0.149 | 0.203 |
| 5 wk (wk32–36) | 2 802 | 0.097 | 0.132 | 1 468 | 0.119 | 0.161 |

→ priors **q(cases) = 0.130** (bracket 0.097–0.166) and **q(deaths) = 0.155**
(bracket 0.119–0.203), essentially unchanged in level from last week's 0.128 /
0.152, with the Beta concentration **loosened again, 40 → 36 and 38 → 34**. That
widening is the honest response to a sixth clean week: it is now genuinely
ambiguous whether six clean weeks mean an unusually deep pending pool about to
land, or that INSP's continuous DHIS2 cleaning has replaced the episodic dump.
The observed cadence was 28 May → 16 June → 22 July (≈ 4–5 weeks); **45 days had
elapsed by the anchor and 48 by the forecast date**. Last week's note put the
window at 31 Aug – 10 Sep; 31 Aug – 5 Sep passed without it, so the remaining
window is ≈ **6–17 September**, straddling **+1** (week to 09-13) and **+2**
(09-20) of this cohort. `H_k` is set accordingly (§4).

**Death *attribution* backlog is still growing but much more slowly.** Confirmed
deaths that occurred in Ituri treatment centres and are still "to be allocated"
by health zone: **339 (31 Aug) → 345 (1 Sep) → 354 (3 Sep) → 361 (4 Sep) → 366
(5 Sep)** — **+27 across 31 Aug–5 Sep against 54 intra-CTE deaths announced over
the same days (50%)**, versus **+96 against ~121 (≈ 80%)** across 23–30 August.
These deaths *are* in the national count; what lags is their geographic
attribution. National death counting is fast; death attribution is not — and the
attribution queue is now filling at half the rate it was.

### 3.4 Right-truncation of the current week

* **Mechanical truncation.** The anchor covers **6 of 7** report-days
  (`cut_0 = 5`); an occurrence on Saturday 5 September has a 0.5-day availability
  window and one on Sunday 6 September has none at all. Even with a *complete*
  report week, an occurrence week is not complete: averaged over the cohort's
  occurrence days, the routine delay CDF at `cut_0` is **0.125** for cases and
  **0.306** for deaths, i.e. only about **one in eight** of the cohort's
  *eventually-reported* cases could physically be in print.
* **Both authorities flag the most recent period incomplete.** INSP carries
  standing footnotes that figures "are liable to change after harmonisation of
  data across the levels of the health pyramid", that **deaths among confirmed
  cases are underestimated because diagnostic confirmation is late** (since
  25 May), and that "the fluctuations of an epidemic curve … must be interpreted
  with caution because of notification delays and the progressive consolidation
  of the data", with the most recent period "explicitly flagged as potentially
  incomplete". WHO shades the most recent epidemiological week of its curve as
  "incomplete because of reporting delays" in reports 11 and 12, and cautioned on
  23 August that the 3.1% 21-day decline in reported cases should be read with
  care "given … the potential influence of reporting delays and retrospective
  data reconciliation".
* **Occurrence-date completeness has not been re-measured and is now five weeks
  stale.** The last published measurement is for the data of **3 August**: INSP's
  symptom-onset curve rested on **3 066 confirmed cases with vital status and
  date of symptom onset** against a cumulative of 3 874 ⇒ onset coverage
  **79.1%**. On 27 July: onset 2 567/3 360 = **76.4%**, notification-week
  2 931/3 360 = **87.2%**, mortality pyramid **864 of 1 487 confirmed deaths =
  58.1%**. No newer figure appears in this snapshot.
* **A 50.2% alert spike that INSP itself cannot vouch for.** On **31 August**
  alerts jumped from 1 628 to **2 445 (+50.2%)** with validated suspected cases
  from 258 to 454, and INSP stated that this "requires a verification of the
  completeness and of the temporal scope of the reporting"; Africa CDC repeated
  the caution. The volume then swung 1 705 (−30.3%) → 2 610 (+53.1%) → 1 792
  (−31.3%) → 2 144 (+19.6%) → 1 628 (−24.1%). A ±50% day-to-day swing in the
  input stream is direct evidence that the *timing* of what reaches the national
  picture is unstable within the cohort week.
* **Whole provinces and pillars intermittently invisible inside the week.**
  **South Kivu transmitted nothing at all on 3 and 5 September**; Bas-Uélé filed
  no point-of-entry report on 4 September and published no completeness indicator
  on 3 or 5 September; Haut-Uélé appears in none of the infection-prevention,
  risk-communication or logistics sections on 1–4 September; North Kivu's
  infection-prevention reporting covered only 7 of 15 health zones on 5 September.

### 3.5 Delay-shape evidence (fast lab catch-up vs long drag)

*Faster — and this week the front-end composition moved the right way for cases:*

* **The deceased-at-confirmation share fell.** Living / deceased split of new
  positives:

  | | Ituri | North Kivu | combined |
  |---|---|---|---|
  | week 35 (26–30 Aug) | 92/266 = **34.6%** | 47/83 = **56.6%** | 139/349 = **39.8%** |
  | week 36 (31 Aug–5 Sep) | 87/310 = **28.1%** | 82/164 = **50.0%** | **169/474 = 35.7%** |

  A **−4.1-point** shift *out of* the channel that by construction carries the
  longest onset→report delay (a case first ascertained post-mortem cannot have
  been reported before the patient died). This is the single most important
  delay-relevant change of the week for cases, and it reverses last week's move.
* **Contact follow-up improved and the base grew.** 89.0% (1 Sep), 86.5%, 88.5%,
  86.0%, **85.7% (5 Sep)** — mean **87.1%** against week 35's 84.0% — on a base
  rising from 20 711 to 25 500 contacts to follow.
* **Alert volume up and every validated suspected case investigated.** Mean
  **2 054 alerts/day** (31 Aug – 5 Sep) against ≈ 1 959 in week 35; validated
  suspected cases 454/348/433/345/399/286, **100% investigated on every day**.
* **Diagnostic capacity remains far beyond demand.** WHO (23 Aug): 22 active
  laboratories, 42 RadiOne point-of-care PCR and nine RT-PCR platforms, "capacity
  exceeding 3 036 samples per day" against 3 435 specimens tested in 15–21 August
  (≈ 400–500/day). Week 36 throughput was 1 789 Ituri + 905 North Kivu + 147
  peripheral samples ≈ 470/day — still a third of capacity. The North Kivu
  backlog that dominated June–July has been cleared since 5 July.
* **North Kivu safe-and-dignified-burial swabbing is now essentially complete**:
  45 of 46 bodies (97.8%) on 3 Sep, 44/44 (100%) on 4 Sep, 43/43 (100%) on 5 Sep.

*Slower — and this week the deterioration is concentrated in ascertainment, not turnaround:*

* **Ituri post-mortem swab coverage collapsed**: **338 of 577 death alerts =
  58.6%** over 31 Aug – 5 Sep, against week 35's pooled **250/354 = 70.6%**, with
  **108 bodies not swabbed because of community resistance** in six days (9, 42,
  11, 9, 7 and 30) at Bambu, Fataki, Mandima, Nyankunde, Rwampara, Nia-Nia,
  Tchomia and Mangala. A body released unswabbed is not a *delayed* confirmed
  death; it is a candidate for the permanent undercount.
* **North Kivu positivity doubled on lower volume**: **164 of 905 = 18.1%** on
  151 samples/day, against week 35's **83 of 911 = 9.1%** on 182/day. Falling
  volume with rising positivity is the signature of a net narrowing relative to
  transmission — in exactly the province WHO says is accelerating (+32.5%).
* **Tshopo cannot reach its own cases**: no ring could be opened around the
  province's 20th, 21st and 22nd confirmed cases (community resistance for the
  first, **no usable address** for the other two), 3–4 September.
* **Ituri's border surveillance is effectively down**: **1 of 11 strategic
  crossings functional (9.1%)** on 2, 3 and 4 September, with eight points of
  control **on strike for non-payment**; nationally only **31.8% of strategic
  points of entry and control functional** on 5 September, and Haut-Uélé's Doko,
  Dusu, Apodo, Aungba and Gossamu transmitting nothing "for lack of connection".
* **Peripheral geography.** OSRM road times (mobility mirror) put **Buta 20.3 h
  from Bunia**, **Ganga 4.6 h from Buta**, **Viadana 8.4 h from Buta** and
  **Wamba 3.2 h from Isiro**: local testing at Buta and Isiro has cut sample
  transport inside Bas-Uélé and Haut-Uélé, but those provinces remain 10–20 h from
  the epicentre's data machinery, which is why the delay tail is kept heavy.
* **The EWARS caveat still applies**: in the 2018–20 DRC response investigation
  began within two hours for 96.6% of alerts, yet ~92% of alerts failed the case
  definition "because of a time lag of days between symptom onset … and the
  symptoms that were actually present". **The binding delay is onset→alert, not
  the laboratory** — which is why abundant testing capacity does not translate
  one-for-one into a shorter delay.

*Deaths specifically — the compositional evidence that they backfill fast:*

* **The intra-CTE (fast) share of announced deaths fell again**: 14/57, 7/32,
  9/33, 6/23, 9/39, 9/41 → **54 of 225 = 24.0%**, against week 35's **99/270 =
  36.7%** and week 34's **43.4%**. Deaths inside a treatment or transit centre
  appear in the same day's patient-movement table, so the fast channel is
  shrinking.
* **But the channel that replaced it is also short.** INSP's daily "community
  deaths confirmed by swab" **is** that day's deceased-positive laboratory output
  (31 Aug: Ituri 21 + North Kivu 21 + Haut-Uélé 1 = 43, exactly the day's
  community figure; and likewise on the other five days), and the burial pillars
  handle death alerts within the day with only 6–21 files carried over (Ituri 10
  on 3 Sep, 6 on 4 Sep, 7 on 5 Sep; North Kivu 21 on 3 Sep, 16 on 4 Sep). So a
  community death that is alerted and swabbed reaches the national count in
  roughly **1–4 days**, not the ~10 days the previous vintage assumed.
* **The long tail is real but narrow**: deaths never alerted at the time and
  surfaced only by later record review (the Mongbwalu precedent: a retrospective
  review surfaced 45 previously unnotified community deaths), and retrospective
  attachment of earlier deaths (North Kivu, 2 August: the cumulative advanced 23
  although only 14 deaths occurred in the 24 hours, **nine being earlier deaths
  attached retrospectively**).
* **WHO's mortality timing**: "more than half (55.4%) of all confirmed deaths
  continue to occur outside designated treatment facilities" and "a median
  interval of eight days from symptom onset to death" (2 August 2026) — the
  8-day figure is what places the *case* post-mortem channel ~3.5 d behind the
  living channel.

*Confounder — testing scale-up.* Scale-up simultaneously **accelerates** catch-up
for the current cohort and **surfaces older backlog**, making the current week
look more complete than it is. This is why the harmonisation channel is modelled
separately from the routine delay and why the growth tilt is not set as high as
the observed ×1.11 rebound in reported cases.

### 3.6 Uganda

* 0 new confirmed cases on every day **2026-06-22 → 2026-07-28**; 20 cumulative
  confirmed, 2 deaths, 18 recoveries, **0 contacts under follow-up**.
* **Outbreak declared over by MoH on 2026-07-28**; WHO's end-of-outbreak
  declaration followed in late August and WHO SitRep 15 already treats Uganda's
  figures as historical. Any later confirmed case is a **re-introduction**.
* Laboratory back end fast: mobile laboratories at **Bwera and Arua** with stated
  **turnaround under 24 h**, plus CPHL Wandegeya and UVRI Entebbe on a national
  integrated sample-transport network; the systematic review adds Mubende 2022
  point-of-care turnaround of **~6 h**.
* Front end slow and purely passive: with zero contacts under follow-up, an
  occurrence would be found by care-seeking or point-of-entry alerting. Uganda's
  own last case gives the only in-repo interval — onset **15 June**, entered
  Uganda 19 June, isolated 20 June, confirmed **21 June** = **6 days
  onset→confirmation** — and the second Ugandan case was treated for suspected
  malaria before deteriorating. The species-matched Bundibugyo-2007 mean of
  **7.4 d (range 2–16)** brackets it.
* **The publication channel is the dominant Ugandan uncertainty, and it is
  re-specified this run.** The dashboard has now been frozen **42 days**, so the
  previous vintages' "`cut_0 ~ U{1..5}`" treatment understates the fact that a
  *re-introduction after a formal end-of-outbreak declaration* is a high-profile
  event announced nationally the same day. The model now uses an explicit
  three-regime mixture: **0.35** immediate national announcement (`cut_0 = 6`),
  **0.50** the record reaches us only through a lagged bulletin (`U{1..5}`),
  **0.15** nothing published inside the cohort week (`cut_0 = 0`). This is the
  main reason Uganda's horizon 0 falls from 0.971/0.985 to 0.917/0.955 (§6).

---

## 4. Model and delay PMF

Implemented in `reasoning/2026-09-08_future-underreporting-full_model.py`
(seed 20260908, 400 000 Monte-Carlo draws), parameters in `..._frame.json`.
Structure = the standard nowcasting decomposition (occurrence intensity ×
reporting-delay PMF; NobBS / chain ladder), applied **analytically to a single
occurrence week** because no reporting triangle is observable (§3.2). For
horizon *k* with cut-off `cut_k` days after Monday 2026-08-31:

```
p_k = alpha * [ (1 - q) * E_u[ F_routine(cut_k - u + 0.5) ] + q * H_k ]

unreported_this_week    = 1 - p_0
late_report_fraction_+k = p_k - p_{k-1}
still_unreported_+k     = 1 - p_k
```

The identity `unreported_this_week = Σ_k late_+k + still_+4` is algebraic:
`Σ_{k=1..4}(p_k − p_{k−1}) + (1 − p_4) = 1 − p_0`.

* **`cut_0 = 5`** for DRC (Saturday 2026-09-05, the anchor); `cut_k = 5 + 7k`
  for *k* = 1…4 (12, 19, 26, 33), i.e. the Sundays 09-13, 09-20, 09-27, 10-04.
  Uganda: the three-regime publication mixture of §3.6.
* **`alpha`** — fraction of true occurrences **ever** captured, **imported** from
  `forecasts/underreporting/2026-09-08_full.csv` so the `+4` residual is a genuine
  bridge and not a second, independent claim: DRC cases **0.413**
  (90% 0.313–0.537), DRC deaths **0.624** (0.516–0.737), Uganda cases **0.874**
  (0.721–0.956), Uganda deaths **0.665** (0.486–0.803). That vintage carries the
  **same `forecast_date` and the same anchors** as this note (DRC 2026-09-05,
  Uganda 2026-07-28), so no staleness allowance is applied and the concentration
  divisor is **1.06**, the standing allowance for applying a *cumulative-outbreak*
  ascertainment level to a single recent week's cohort. Both DRC values moved down
  against the 2026-09-01 vintage (cases 0.420 → 0.413, deaths 0.645 → 0.624),
  consistent with this week's ascertainment deterioration (Ituri post-mortem swab
  coverage 70.6% → 58.6%, North Kivu positivity 9.1% → 18.1%). Centres are **not**
  re-estimated here: the permanent undercount is a separate task's product.
* **`q`** — **0.130** for cases (Beta conc 36) and **0.155** for deaths (conc 34),
  calibrated in §3.3 and asserted inside their brackets by the check script.
* **`F_routine`** — routine occurrence → national-report delay, specified as a
  mixture whose components are the ascertainment channels actually observed in
  week 36 rather than a single opaque lognormal.
  * **DRC cases** — two components.
    *Living at confirmation* (weight 1 − w, w ~ Beta(mean **0.357**, conc 24) =
    the observed deceased share of Ituri + North Kivu positives): lognormal
    median **7.0 d** (draw-level log-sd 0.25, clipped 4–12 d), s ~ U(0.55, 1.00).
    Floor = Vossler et al.'s onset→removal 4.6–6.0 d plus sampling, laboratory
    and national aggregation.
    *Deceased at confirmation / post-mortem swab* (weight w): median **10.5 d**
    (clipped 6.5–18), s ~ U(0.65, 1.20) — WHO's 8-day median onset→death plus
    swab, laboratory and report, with a heavy tail for the bodies lost to
    resistance and for the 10–20 h periphery.
    Marginally: **median 8.0 d, mean ≈ 12.2 d, F(7 d) = 0.44, F(14 d) = 0.74,
    F(21 d) = 0.86**. The mean sits just above Akhmetzhanov/Chowell's North Kivu
    **11.7 d**, Mizumoto's September-2019 **11.0 d** and Tariq's last-four-weeks
    **11.9 d**; the median sits just above the species-matched Bundibugyo-2007
    onset→confirmation mean of **7.4 d**.
    **Down ≈ 2.8 d in mean from last week's ~15 d**, on (i) the new
    species-matched anchor, (ii) the deceased-at-confirmation share falling
    39.8% → 35.7%, (iii) contact follow-up 84.0% → 87.1% on a larger base and
    alerts +4.8%, (iv) laboratory throughput at a third of capacity with the
    North Kivu backlog cleared since 5 July. Held *up* against those by the
    North Kivu positivity doubling, the Ituri crossings at 9.1%, the Tshopo rings
    that cannot be opened, and the EWARS onset→alert caveat.
  * **DRC deaths** — three components, indexed by **date of death**.
    *Fast* (death of an already-confirmed patient inside a treatment/transit
    centre, in the same day's patient-movement table): weight ~ Beta(mean
    **0.20**, conc 18), median **1.6 d** (clipped 0.7–4.0), s ~ U(0.45, 0.85).
    Set below the observed 24.0% intra-CTE share because many intra-CTE deaths
    are of patients only just confirmed and so inherit the case delay; **moved
    0.30 → 0.20** with the observed share (43.4% → 36.7% → 24.0%).
    *Medium* (community death → burial alert → post-mortem swab → laboratory →
    report): the remaining weight (≈ 0.60), median **4.0 d** (clipped 2–8),
    s ~ U(0.65, 1.10) — the operational evidence of §3.5.
    *Slow tail* (deaths never alerted at the time, surfaced by later community
    investigation, record review or re-sampling): weight ~ Beta(mean **0.20**,
    conc 16), median **16 d** (clipped 8–32), s ~ U(0.80, 1.35).
    Marginally: **median ≈ 4.0 d, mean ≈ 9.3 d (the 20% slow tail dominates the
    mean), F(2 d) = 0.26, F(7 d) = 0.68, F(14 d) = 0.84** — materially faster in
    the body than last week's median 5.8 d / F(7) 0.56. This is the
    substantive methodological change of this vintage and it rests on the
    identity between INSP's daily "community deaths confirmed by swab" and that
    day's deceased-positive laboratory output.
  * **Uganda cases** — lognormal median **6.0 d** (the observed onset→
    confirmation interval of Uganda's own last case; clipped 2–16),
    s ~ U(0.55, 1.00). **Uganda deaths** — median **7.5 d** (clipped 2.5–20),
    s ~ U(0.60, 1.05). Both unchanged in centre; the median jitter is widened to
    log-sd 0.25 to span the Bundibugyo-2007 range of 2–16 days.
* **`H_k`** — cumulative harmonisation delivery, Dirichlet (conc 13) on weekly
  shares (+1, +2, +3, +4, >+4):
  * DRC cases **(0.20, 0.26, 0.20, 0.13, 0.21)**, deaths **(0.21, 0.26, 0.19,
    0.13, 0.21)** — a touch further forward than last week's, because the
    remaining dump window (6–17 Sep) now sits squarely in **+1/+2** of this
    cohort. Kept peaked at **+2** rather than +1 because a consolidation only a
    week after the occurrence week captures only the part already sitting in the
    provincial databases.
  * Uganda **(0.45, 0.30, 0.13, 0.07, 0.05)** — fast, small channel, unchanged.
* **Occurrence-day weights** ∝ exp(r·u), **r ~ N(+0.002, 0.015)/day** for DRC
  (≈ ×1.014/week, 90% ≈ ×0.90–×1.16), against last week's N(−0.007, 0.015). The
  re-centring follows the case-flow rebound (516 → ≈574, ×1.11), WHO SitRep 15's
  North Kivu +32.5% and Haut-Uélé +122.2%, and the new health zone at Kayna — but
  is held well below +11%/week because part of the rebound is compositional (the
  shift back toward living-at-confirmation mechanically inflates the apparent
  current-week flow). Flat for Uganda. Per Charniga et al., the growth tilt is
  applied **only** to the occurrence-day weights, never jointly with the
  truncation correction.

Because `p_k` is monotone in *k* within every draw, `still_unreported` medians
are monotone and the coherence identities hold exactly; published median
`late_report_+k` values are the differences of the **rounded (3-dp)**
`still_unreported` medians, so the identities hold exactly *as published* rather
than merely to within rounding. Intervals are the empirical quantiles of the
increments, widened where necessary to contain the published median. All values
clipped to [0.005, 0.995].

### 4.1 Implied conditional weekly delay PMF (share of **eventually-reported** occurrences)

| country / metric | α (ever reported) | lag 0 | +1 | +2 | +3 | +4 | >+4 |
|---|---|---|---|---|---|---|---|
| DRC cases | 0.413 | 0.103 | 0.410 | 0.231 | 0.109 | 0.057 | 0.090 |
| DRC deaths | 0.624 | 0.254 | 0.410 | 0.137 | 0.070 | 0.042 | 0.088 |
| Uganda cases | 0.874 | 0.093 | 0.504 | 0.253 | 0.084 | 0.034 | 0.033 |
| Uganda deaths | 0.665 | 0.067 | 0.428 | 0.278 | 0.114 | 0.051 | 0.062 |

Read as: of every 100 DRC cases of this cohort that will **ever** be reported,
~10 were in the SitReps available at the anchor, ~41 arrive in the week to
13 September, ~23 in the week to 20 September, ~11 in +3, ~6 in +4 and ~9 only
later. The deaths PMF keeps a much larger lag-0 mass (~25 per 100) with a similar
far tail.

---

## 5. Results (fractions of the week-36 TRUE cohort; medians)

| country | metric | `unreported_this_week` (90%) | late +1 | +2 | +3 | +4 | Σ late | `still_unreported_+4` (90%) |
|---|---|---|---|---|---|---|---|---|
| DRC | cases | **0.957** (0.924–0.979) | 0.168 | 0.095 | 0.045 | 0.024 | **0.332** | **0.625** (0.514–0.729) |
| DRC | deaths | **0.841** (0.774–0.897) | 0.256 | 0.086 | 0.043 | 0.027 | **0.412** | **0.429** (0.322–0.542) |
| Uganda | cases | **0.917** (0.711–0.995) | 0.447 | 0.224 | 0.075 | 0.029 | **0.775** | **0.142** (0.049–0.298) |
| Uganda | deaths | **0.955** (0.823–0.995) | 0.287 | 0.186 | 0.076 | 0.034 | **0.583** | **0.372** (0.221–0.542) |

About half of DRC's recoverable backfill arrives in week **+1** (0.168 of 0.332
for cases, 0.256 of 0.412 for deaths). DRC **cases** carry by far the largest
non-recoverable residual — 0.625 of the cohort still missing at +4, so roughly
**two-thirds of the case gap is not recoverable within four weeks**. For DRC
**deaths** the recoverable and non-recoverable shares are now essentially even
(0.412 against 0.429), against 0.406 vs 0.422 last week.

**Implied counts for context** (`..._implied_counts.py`; these need the extra
ingredient of a week-36 seven-day reported flow, ≈ 574 cases / 261 deaths, and a
steady-state assumption that a week's eventual total equals its reported flow):

| DRC | true week-36 cohort | on time | late +1 | +2 | +3 | +4 | recoverable | still missing at +4 | of which never captured |
|---|---|---|---|---|---|---|---|---|---|
| cases | ≈ **1 390** | 60 | 234 | 132 | 63 | 33 | **461** | 869 | 816 (permanent) + 53 after +4 |
| deaths | ≈ **419** | 67 | 107 | 36 | 18 | 11 | **173** | 180 | 157 (permanent) + 22 after +4 |

So of the ~504 confirmed cases printed in week 36's six reports, only ~60
actually belong to week-36 onsets; ~461 more week-36 cases should surface over
the following four weeks, and ~869 will not within that window.

**Vintage comparison.** The two vintages use different `cut_0` (5 now, 6 last
week), so horizon 0 must be compared on a matched convention; the model script
computes the counterfactual on a separate RNG stream.

| series | horizon 0 last week (`cut_0`=6) | horizon 0 now, **matched** (`cut_0`=6) | horizon 0 now, **published** (`cut_0`=5) | `still_+4` last week | `still_+4` now |
|---|---|---|---|---|---|
| DRC cases | 0.944 | **0.937** | **0.957** | 0.630 | **0.625** |
| DRC deaths | 0.828 | **0.792** | **0.841** | 0.422 | **0.429** |
| Uganda cases | 0.971 | — (random `cut_0`) | **0.917** | 0.154 | **0.142** |
| Uganda deaths | 0.985 | — | **0.955** | 0.375 | **0.372** |

On the matched convention **DRC cases improved 0.007** (0.944 → 0.937) and **DRC
deaths improved 0.036** (0.828 → 0.792). The case move is small and is the net of
a faster delay (new species-matched anchor, deceased share down, contact
follow-up up) against a slightly lower `alpha` (0.420 → 0.413) and a marginally
larger `q`. The death move is large and deliberate: it is the re-specification of
the community-death channel from a ~10 d median to ~4 d, on the identity between
INSP's daily "community deaths confirmed by swab" and that day's
deceased-positive laboratory output (§3.5); a lower `alpha` (0.645 → 0.624) takes
back about a fifth of it. The `+4` residual **fell** for cases (0.630 → 0.625,
lighter delay tail) but **rose** for deaths (0.422 → 0.429), because the
same-day permanent-undercount vintage moved deaths' floor up from 0.355 to
0.376.

---

## 6. Parameter-by-parameter deltas from the 2026-09-01 prior

| parameter | 2026-09-01 | 2026-09-08 | why |
|---|---|---|---|
| `cut_0` (DRC) | 6 | **5** | the Sunday 6 Sep SitRep is not in the snapshot |
| case delay | single lognormal, median 9.4 d, mean ≈ 15 d | **two-component mixture, median 8.0 d, mean ≈ 12.2 d** | new species-matched anchor (Bundibugyo 2007, mean onset→confirmation 7.4 d); deceased-at-confirmation 39.8% → 35.7%; contact follow-up 84.0% → 87.1%; alerts +4.8%; testing at a third of capacity |
| death delay | fast 0.30 @ 1.8 d + slow 0.70 @ 9.6 d, median 5.8 d | **fast 0.20 @ 1.6 d + medium ~0.60 @ 4.0 d + slow 0.20 @ 16 d, median ≈ 4.0 d** | intra-CTE share 36.7% → 24.0%; "community deaths confirmed by swab" = same-day deceased-positive laboratory output; burial pillars carry over only 6–21 files/day; attribution queue growth halved (80% → 50% of intra-CTE deaths) |
| `q` cases / deaths | 0.128 / 0.152, conc 40 / 38 | **0.130 / 0.155, conc 36 / 34** | recalibrated on weeks 32–36 volumes (brackets 0.097–0.166 and 0.119–0.203); concentration loosened for a sixth clean week |
| `H_k` | cases (0.18→0.19, 0.26, 0.20, 0.13–0.14, 0.22) | **cases (0.20, 0.26, 0.20, 0.13, 0.21)**, deaths (0.21, 0.26, 0.19, 0.13, 0.21) | the remaining dump window (6–17 Sep) now sits in +1/+2 of this cohort |
| growth `r` | N(−0.007, 0.015)/day | **N(+0.002, 0.015)/day** | reported case flow rebounded 516 → ≈574 (×1.11); WHO North Kivu +32.5%, Haut-Uélé +122.2%; new zone at Kayna |
| `alpha` | imported from the 2026-09-01 underreporting vintage (DRC cases 0.420, deaths 0.645), conc ÷ 1.06 | **imported from the same-day 2026-09-08 vintage (DRC cases 0.413, deaths 0.624), conc ÷ 1.06** | that vintage shares this note's `forecast_date` and anchors exactly, so the bridge in §7 is now anchor-for-anchor rather than six days stale |
| Uganda `cut_0` | `U{1..5}`, P(0) = 0.15 | **0.35 → 6, 0.50 → U{1..5}, 0.15 → 0** | a re-introduction after a formal end-of-outbreak declaration is announced nationally the same day; the frozen dashboard is not the only channel |
| delay-parameter jitter | log-sd 0.18–0.20, narrow `s` ranges | **log-sd 0.25, wider `s` ranges** | the literature anchors span 7.4 d (BDBV 2007) to 11.7 d (North Kivu 2018–19) to 25.7 d (Feb 2019); the previous intervals were too tight for that spread |

---

## 7. The bridge to permanent underreporting — and what this is *not*

`still_unreported_+4` is the fraction of the week-36 true cohort still missing
four weeks on. It is **not** the permanent undercount; it is an upper bound on it,
because a little more arrives after +4. The separately estimated permanent
undercount (`forecasts/underreporting/2026-09-08_full.csv`, `underreporting_rate`
— same `forecast_date`, same anchors) and this note's residual:

| country | metric | permanent undercount (never captured) | `still_unreported_+4` | gap = arrives after +4 |
|---|---|---|---|---|
| DRC | cases | 0.587 | **0.625** | 0.038 |
| DRC | deaths | 0.376 | **0.429** | 0.053 |
| Uganda | cases | 0.126 | **0.142** | 0.016 |
| Uganda | deaths | 0.335 | **0.372** | 0.037 |

The check script asserts `still_+4 ≥ permanent` for all four series (and that the
gap stays below 0.12). Two distinctions matter for reading this note:

1. **Recoverable ≠ never reported.** DRC's headline 0.957 for cases means only
   that ~4% of week-36 onsets were in that week's SitReps; a third of the cohort
   arrives as late reports within four weeks. Unreported *this week* is
   overwhelmingly a timing statement.
2. **The residual is where the permanent undercount lives.** Of the 0.625 still
   missing at +4, 0.587 is the separately estimated share that will never be
   captured at all — cases in zones with no active case-finding, community deaths
   buried unswabbed (108 in Ituri in six days), the ~74–88% of expected contacts
   never listed. This note does not re-estimate that; it inherits it.

---

## 8. Main uncertainties

1. **No reporting triangle.** The single largest weakness. The delay PMF is
   *specified* from operational evidence and the literature, not *fitted* to
   reference-date × delay data, because that data does not exist for this
   outbreak. Every horizon-0 number is therefore only as good as the assumed
   onset→report distribution; the 90% intervals are wide for that reason.
2. **The death re-specification is the biggest single judgement in this run.**
   Moving the community-death channel median from ~10 d to ~4 d changed DRC deaths'
   matched horizon 0 by 0.036 (net of the lower `alpha`). It rests on an inference — that INSP's daily
   "community deaths confirmed by swab" equals that day's deceased-positive
   laboratory output — which is verified numerically on all six days of week 36
   but is not stated as such by INSP.
3. **Occurrence-date completeness is five weeks stale.** The last published
   onset-curve coverage is 79.1% (data of 3 August). If onset ascertainment has
   deteriorated with the shift into Bas-Uélé, Haut-Uélé and Tshopo, the true delay
   is longer than modelled.
4. **The harmonisation dump is 45 days overdue after six clean weeks.** Either a
   large batch lands in +1/+2 (in which case `q` is too small and `H_k` too flat)
   or the episodic regime has ended for good (in which case `q` is too large).
   The Beta concentration has been loosened twice for exactly this reason, but
   the bimodality is not representable in a single Beta.
5. **The case-flow rebound is ambiguous.** 516 → ≈574 could be transmission
   (North Kivu and Haut-Uélé are accelerating and Kayna is newly affected), or
   the composition shift back toward living-at-confirmation, or the aftermath of
   the unexplained 31 August +50.2% alert spike that INSP itself flagged for
   completeness verification. The growth prior straddles all three.
6. **`alpha` is imported, not estimated here.** It now shares this note's
   forecast date and anchors, which removes the staleness problem but not the
   dependence: if the permanent-undercount task is wrong, every number in this
   note moves with it, and the `+4` residual moves almost one-for-one.
7. **Uganda's rows are conditional on an event with expected count zero.** Their
   width (0.712–0.995 for cases at horizon 0) is dominated by the publication
   regime, not by epidemiology, and the regime weights (0.35 / 0.50 / 0.15) are a
   judgement about how a re-introduction would be announced, not a measurement.
8. **The steady-state step in the implied counts.** The count table in §5 assumes
   a week's eventual total equals its reported flow; with the flow rebounding
   ×1.11 that understates the cohort somewhat. The forecast itself is in
   fractions and does not depend on it.
