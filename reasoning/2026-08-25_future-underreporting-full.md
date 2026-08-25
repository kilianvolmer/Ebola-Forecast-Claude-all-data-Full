# Reporting-delay / backfill nowcast — most recent reporting week
## 2026 Bundibugyo virus disease outbreak, DR Congo (+ cross-border Uganda)

| field | value |
|---|---|
| `forecast_date` | **2026-08-25** |
| `current_week_ending` | **2026-08-23** (ISO week 34, Mon 2026-08-17 → Sun 2026-08-23) |
| `anchor_date` | **DRC 2026-08-22** (last reporting day present in the repo = INSP SitRep N° 0100, reporting day 2026-08-22, published 2026-08-23); **Uganda 2026-07-28** (dashboard as-of date, frozen) |
| affected countries | **DRC** (active transmission; 57 of 151 health zones in six provinces). **Uganda** retained per task, but has **no active transmission** — outbreak declared over 2026-07-28 (§2). France / Germany excluded (single imported / medevac cases, no local transmission). |
| horizons | `+1` 2026-08-30 · `+2` 2026-09-06 · `+3` 2026-09-13 · `+4` 2026-09-20 |
| output | `forecasts/future_underreporting/2026-08-25_full.csv` (36 rows = 18 per country) |
| model | `reasoning/2026-08-25_future-underreporting-full_model.py` (seed 20260825, 400 000 draws) |
| self-check | `reasoning/2026-08-25_future-underreporting-full_check.py` — **ALL CHECKS PASSED** |

**What is estimated.** For the cohort of **true occurrences** falling in the week
ending 2026-08-23 (symptom onset for cases, date of death for deaths):
`unreported_this_week` = share not in that week's reports as of the anchor;
`late_report_fraction` = incremental share arriving as **late reports** in each of
the following four weeks; `still_unreported_fraction` = cumulative share still
missing. This is **recoverable reporting delay / backfill**, not the permanent
undercount, and it is not a four-week count forecast. The `+4` residual is the
*bridge* to the separately estimated permanent undercount (§7).

**Headline (medians, fractions of the week-34 TRUE cohort).**

| country | metric | `unreported_this_week` (90%) | Σ late `+1..+4` | `still_unreported_+4` (90%) |
|---|---|---|---|---|
| DRC | cases | **0.961** (0.928–0.983) | 0.335 | **0.626** (0.507–0.734) |
| DRC | deaths | **0.860** (0.795–0.912) | 0.434 | **0.426** (0.318–0.539) |
| Uganda | cases | **0.966** (0.814–0.995) | 0.809 | **0.157** (0.058–0.320) |
| Uganda | deaths | **0.982** (0.890–0.995) | 0.607 | **0.375** (0.220–0.550) |

---

## 1. Sources

### 1.1 In-repo numerical time series (all outbreak figures trace here)

| file | what is used |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | national cumulative confirmed cases / confirmed deaths / recoveries / suspected-case indicators by report date, **2026-05-14 → 2026-08-22**. Correctly mapped rows used as-is include 08-16 (5 021 cases), 08-17 (5 105 / 2 420), 08-19 (5 290 / 2 516) and 08-20 (5 375 / 2 557). |
| `data/processed/DRC_numerical_data_daily_metadata.json` | provenance. `github` block: <https://raw.githubusercontent.com/INRB-UMIE/BDBV2026-Data/main/data/insp_sitrep/processed/>, `latest_date` **2026-08-20**, `latest_value` **5 375 / 2 557 / 1 167**. `insp_fallback` (the anchor row): SitRep **N° 0100**, <https://insp.cd/sitrep-n0100-mvebdb-22-08-2026/>, PDF <https://insp.cd/wp-content/uploads/2026/08/100.pdf>. `insp_gap_fallbacks` supply 08-16 (**N° 094**, <https://insp.cd/sitrep-n094-mvebdb-16-08-2026/>), 08-18 (**N° 096**, <https://insp.cd/sitrep-n096-mvebdb-18-08-2026/>) and 08-21 (**N° 099**, <https://insp.cd/sitrep-n099-mvebdb-21-08-2026/>). |
| `data/processed/uganda/numerical_data_uganda_cases.csv`, `..._numerical_values.csv`, `..._metadata.json` | Uganda: **0 new confirmed cases every day 2026-06-22 → 2026-07-28**; 20 cumulative confirmed, 2 deaths, 18 recoveries, **0 contacts under follow-up**, 5 465 travellers screened. `dashboard_as_of_date` **2026-07-28**; `dashboard_updated_relative` **"Updated 28 days ago"** (21 a week ago). `latest_total_persons_tested` is now **3 525**, where the *same* as-of date carried **2 482** in the previous vintage (`reasoning/2026-08-18_future-underreporting-full.md` §1.1) — a retroactive revision of a frozen dashboard (§3.6). |
| `forecasts/underreporting/2026-08-25_full.csv` | the separately estimated permanent undercount, imported as `alpha` (§4). **Same forecast date and same anchors** as this note (DRC 2026-08-22, Uganda 2026-07-28). |

**Three data-quality defects in the current CSV vintage had to be repaired.** All
are asserted (not assumed) by the check script, and every replacement value is
quoted verbatim in `data/spread-summaries/spread_summary.json`, i.e. traced to the
INSP SitRep itself rather than to an aggregator:

1. the **2026-08-18** row carries the confirmed-death value **2 476** in the
   *recovered-cases* column and has no death value at all;
2. the **2026-08-21** row has **cases and deaths transposed** — `2 606` under
   cases and `5 458` under recovered, where the SitRep gives 5 458 cases and
   2 606 deaths;
3. the **2026-08-22** row (the anchor) carries **deaths 2 642 under the case
   column** and recoveries 1 200 under recovered; **the cumulative case value is
   absent from the CSV entirely**. SitRep N° 0100 gives **5 514 confirmed cases**.

Recoveries reconcile independently against `pharma_summary.json` (1 061 national
cumulative recoveries for 16 August; 1 000 provincial in Ituri on 17 August),
which is what pins the column identification.

Unlike the previous three vintages, **no reporting-triangle check on past dates
was run this week**: the task explicitly forbids git operations, so the
"no past date is ever revised" finding of §3.2 is carried forward as a documented
prior from the four earlier vintages rather than re-verified here. This is stated
as a limitation in §6.

### 1.2 In-repo qualitative summaries (the reporting-dynamics signal)

| file | reporting-dynamics content used |
|---|---|
| `data/context-summaries/context_summary.json` (204 records; INSP report dates to **2026-08-22**, AfroWHO and Africa CDC to **2026-08-16**) | the growing unallocated-death queue; the pillar-by-pillar non-reporting log for 17–22 Aug; contact-follow-up and alert series; WHO's 16 August assessment. |
| `data/spread-summaries/spread_summary.json` (73 records; INSP publication dates to **2026-08-23**) | SitRep-level national cumulative totals and daily new confirmations/deaths for **N° 094–0100 (16–22 Aug)** with the community / treatment-centre split of every day's deaths; **WHO external situation report 14 (data as of 2026-08-16)**; Africa CDC executive brief **No. 91** (reporting date 16 Aug, published 17 Aug); the two retrospective case additions of the week. |
| `data/npi-summaries/npi_summary.json` (151 records, to **2026-08-23**) | provincial laboratory throughput and positivity 16–22 Aug with the living/deceased split of confirmations; death-alert and post-mortem-swab counts; safe-and-dignified-burial completion; IPC ring opening; the strike log. |
| `data/pharma-summaries/pharma_summary.json` (78 records, to **2026-08-23**) | bed capacity and occupancy by province 16–22 Aug; admissions, discharges, recoveries and the **14 patients who absconded** on 21 August. |
| `data/web_research/{other_findings,effectiveness,flexible,acceptance}_summary.json` | external cross-checks on `alpha` only — see §1.4. |
| `data/raw/bdbv2026_mobility_data/README_bdbv2026_mobility_data.md` + `manifest.json` | structural detection-lag context. **Snapshot unchanged for the fourth consecutive run** (`checked_at` 2026-07-27T00:18:32Z, same 68-file hash `62c051…`), so it contributes structure, not new temporal signal — but it acquired new relevance this week: **Mutwanga**, which became the 57th affected health zone on 21 August, is the DRC-side zone of the **Mpondwe** crossing, the busiest Uganda–DRC point of entry in the mirror at **7 326 passengers/week** (`cross_border__poe_passengers__static.csv`; Kamango/Busunga 9 158, Mahagi/Goli 4 150, Aru/Vurra 3 964, Ariwara/Odramacaku 3 137). |
| `reasoning/2026-08-18_future-underreporting-full.md` | prior, updated (not copied); parameter-by-parameter deltas in §6, ex-post calibration in §3.1. |

### 1.3 Method and delay-parameter sources from the web (methods only)

Every item below was **fetched or verified in this run (2026-08-25)**; no
current-outbreak figure comes from the web and no delay parameter is recalled
from memory.

| source | used for |
|---|---|
| McGough SF, Johansson MA, Lipsitch M, Menzies NA. **Nowcasting by Bayesian Smoothing (NobBS)**. PLOS Comput Biol 2020;16(4):e1007735 — <https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1007735> (fetched 2026-08-25) | model skeleton. Verified verbatim: the data form a *T*×*D* reporting triangle in which "at time t=T, only the cases reported with delay d = 0 are observable; cases reported with longer delays … will be known in future weeks"; the intensity is "log(λ_{t,d}) = α_t + β_d" with α_t the occurrence signal and β_d the delay probability vector, given a "β_d ~ Dirichlet(θ_1, …, θ_D)" prior; *D* is set from domain knowledge (e.g. "D at 10 weeks, since over 99% of cases … were reported within 10 weeks"). |
| Charniga K, et al. **Best practices for estimating and reporting epidemiological delay distributions**. PLOS Comput Biol 2024;20(10):e1012520 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC11516000/> (fetched 2026-08-25) | "We recommend always analyzing delay distributions as forward distributions and accounting for potential biases (i.e., censoring and right truncation)"; "Not accounting for right truncation can lead to underestimation of the mean delay"; "Epidemiological data are almost always doubly interval-censored due to discretization of the end points" (hence the **+0.5-day** availability correction, applied as a continuity correction on daily-censored endpoints rather than as midpoint imputation); and "Avoid adjusting for right truncation and dynamical bias at the same time" — so the growth tilt is applied **only** to occurrence-day weights *inside* the cohort week, never jointly with the truncation correction. |
| **Nowcast-It: a practical toolbox for real-time adjustment of reporting delays in epidemic surveillance** — <https://pmc.ncbi.nlm.nih.gov/articles/PMC12737790/> (fetched 2026-08-25; preprint <https://www.medrxiv.org/content/10.1101/2025.08.19.25333998.full.pdf>) | (i) "Weekly time intervals are mostly used as a compromise between maximizing temporal resolution and reducing reporting irregularities in batch-reported daily counts and inaccuracies in retrospectively ascertained dates of onset" → weekly cohort with daily occurrence weights; (ii) the moving window *m*, because "it is more likely for the reporting patterns to be similar (stationary) across few weeks or days than across the entirety of the epidemic period" → the delay is calibrated on the most recent weeks only; (iii) for jumps where "there is also no way of knowing if there was a sharp rise in the disease in the community or a sudden ramp-up of case reporting in the system" the guidance is to exclude or smooth rather than force-fit → the harmonisation channel is modelled **separately** (`q`, `H_k`); (iv) prediction limits assume **non-stationary reporting-delay probabilities**. |
| **baselinenowcast** (epinowcast), post of **17 August 2025** — <https://www.epinowcast.org/posts/2025-08-17-baselinenowcast/> (fetched 2026-08-25) | the chain-ladder baseline "uses historical reporting patterns to estimate not-yet-reported cases" and requires a **reporting triangle** (rows = reference time, columns = delay). Cited here for the *negative* result: that input does not exist for this outbreak (§3.2), which is why the delay PMF is specified rather than estimated, and why the authors' advice on "tuning it for your context" is implemented as evidence-driven parameter setting. |
| Chowell G, et al. **Analyzing and forecasting the Ebola incidence in North Kivu, DRC, 2018–19 in real time**. Epidemics 2019 — <https://www.sciencedirect.com/science/article/pii/S1755436519300234> (publisher page again returned HTTP 403 to the fetcher; parameters re-verified 2026-08-25 by web search of the same article) | central **mature-response** anchor: Weibull onset→report **mean 11.7 d (95% CI 11.6–11.7), sd 7.0 d (6.9–7.1)**. Implied (computed here): shape 1.72, scale 13.1, median 10.6 d, F(7 d)=0.29, F(14 d)=0.67, F(21 d)=0.89. |
| Tariq A, Roosa K, Mizumoto K, Chowell G. **Assessing reporting delays and the effective reproduction number: the Ebola epidemic in DRC, May 2018–January 2019**. Epidemics 2019;26:128–33 — <https://www.sciencedirect.com/science/article/pii/S175543651830166X> (publisher 403; re-verified 2026-08-25 by web search) | delay **trajectory**: an **81.1% decline** in the average reporting delay from May 2018 to September 2018, with the **last four epidemic weeks at 1.7 weeks (95% CI 1.6–1.9)**. Lower bound of the plausible range for a maturing response. |
| Mizumoto K, et al. **Spatial variability in the reproduction number of EVD, DRC, Jan–Sep 2019**. Eurosurveillance 2019;24(42):1900588 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC6807257/> (fetched 2026-08-25) | verbatim: "a decline in the reporting delay from an average of **25.7 (CI: 17.4–36.04) days in February 2019 to 11.02 (CI: 10.28–11.8) days in September 2019**" — brackets an **active-wave** response, the upper end of the plausible range. |
| Vossler H, Akilimali P, Pan Y, KhudaBukhsh WR, Kenah E, Rempała GA. **Analysis of individual-level data from the 2018–2020 Ebola outbreak in DRC**. Sci Rep 2022;12:5534 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC8972744/> (fetched 2026-08-25) | **new to this run.** Individual-level removal times (symptom onset → death/recovery at home or transfer to a treatment centre): "the average removal time was statistically different with the shortening of the removal time from wave 1 to wave 3 by an average of 1.4 days (from 6 days in wave 1 to 4.6 days in wave 3)". Used as a **floor** on the front end of the case delay: onset→report cannot plausibly be shorter than removal (~5–6 d) plus sampling, laboratory and national aggregation. |
| Atkins KE, et al. **Under-reporting and case fatality estimates for emerging epidemics**. BMJ Open 2015 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC4707560/> (fetched 2026-08-25) | case and death completeness differ **and differ in direction by setting**: "confirmed Ebola cases are 72–95% more likely to be reported than confirmed deaths" in Sierra Leone and 7–20% in Guinea, whereas in Liberia "confirmed Ebola deaths are 55–64% more likely to be reported than confirmed cases". Justifies separate PMFs and separate `alpha` per metric, and the fact that Uganda's imported ordering is the reverse of DRC's. |

### 1.4 External figures used only as directional cross-checks on `alpha`

Recorded in `data/web_research/other_findings_summary.json`, not used as inputs:
WHO's "two to four times official figures" (STAT/AP, 22 July 2026); and — **new
this week** — Associated Press copy carried by The Canadian Press
(**21 August 2026**, <https://www.thecanadianpressnews.ca/health/here-s-data-that-shows-congo-s-ebola-outbreak-is-on-track-to-surpass-history/article_27e1e5fb-74c0-5050-9397-1b20e6f4b66e.html>)
quoting Africa CDC's **Yap Boum: only 30–40% of cases have been detected**, which
the wire reads as an outbreak "three times the currently known size". The imported
DRC case `alpha` of **0.420** now sits just above the top of that stated range —
closer to it than last week's 0.439 was.

---

## 2. Frame

**DRC — active, still expanding, epicentre easing.** INSP SitRep N° 0100
(reporting day 2026-08-22): **5 514 confirmed cases, 2 642 confirmed deaths
(crude CFR 47.9%), 1 200 recoveries**; **57 of 151 health zones** in six provinces
(Ituri 28/36, North Kivu 13/34, Haut-Uélé 6/13, Tshopo 7/23, South Kivu 1/34,
Bas-Uélé 2/11). Two extensions occurred inside week 34: **Viadana (Bas-Uélé) on
18 August** (56th zone) and **Mutwanga (North Kivu) on 21 August** (57th).

WHO external situation report 14 (data as of **2026-08-16**) records 5 021 cases
and 2 378 deaths, 47 of 55 zones with transmission in the last 21 days, and states
that the outbreak "has not yet entered a clear declining phase", is now the
**largest Bundibugyo virus disease outbreak ever recorded and the second-largest
Ebola disease outbreak on record**, with a seven-day moving average above 90
confirmed cases/day over the first 95 days. Its 21-day provincial comparison is
sharply divergent: **Ituri −4.8% cases and −12.6% deaths**, but **North Kivu
+72.4% and +82.1%**, **Haut-Uélé +156.4% and +100.0%**, **Tshopo +80.0% cases**.
The epidemic is shifting out of the best-surveilled province into the worst — the
single most important qualitative fact for this week's delay estimate.

**Uganda — retained in the CSV, but no active transmission.** The Ministry of
Health **declared the outbreak over on 2026-07-28**; the dashboard has been frozen
at that date for four weeks. Africa CDC's briefs through **No. 83** (reporting
date 8 August) state that Uganda's figures — 20 confirmed cases, 2 deaths, 18
recoveries, one affected district — are "retained only as historical cumulative
totals for continental reporting" and are excluded from DRC operational
indicators. Uganda's 18 rows are therefore an explicitly **conditional
re-introduction-detection profile**: *if* a BDBV occurrence had happened in Uganda
in week 34 under the current post-declaration regime, this is how it would be
reported. Its expected week-34 true cohort is **zero**, so implied late counts are
**0**. The regime is not vacuous — Africa CDC repeats that Mahagi, Aru and Ariwara
require sustained cross-border readiness "even though Uganda's outbreak has been
declared over", and **Mutwanga**, the DRC-side zone of the Mpondwe crossing
(7 326 passengers/week in the in-repo mobility mirror), became affected on
21 August.

**Excluded and noted:** **France** (single imported confirmed case, notified
2026-06-24, discharged 2026-07-04, no secondary transmission) and **Germany**
(single medically evacuated humanitarian worker). Both are single imported /
medevac events without local transmission.

**Current week and anchor.** ISO week 34 = Mon 2026-08-17 → Sun 2026-08-23;
`current_week_ending = 2026-08-23`. It is the most recent reporting week with
data, and it is **itself right-truncated**: the anchor represents **6 of its 7
report-days** (Mon 17 – Sat 22 Aug; the 23 August report is not in the repo — the
newest INSP publication date present, 2026-08-23, is the *publication* of the
22 August SitRep, as `pharma_summary.json` states explicitly, "for 22 August 2026
(reported 23 August 2026)"). Horizon 0 is measured **as of the anchor**, the
convention of all four previous vintages, so the single unpublished in-week
report-day falls into the `+1` increment. `cut_0 = 5` exactly (Saturday, index 5
counting Monday = 0) — **the same as last week**, so the two vintages are directly
comparable without a convention adjustment.

---

## 3. Evidence and arithmetic

### 3.1 Weekly reported increments (recomputed by `..._check.py`)

Cumulative at the last report of each ISO week, differenced (defects repaired):

| ISO week | span | last report used | new confirmed cases | new confirmed deaths | deaths/cases |
|---|---|---|---|---|---|
| 28 | 07-06 … 07-12 | 07-12 | 339 | 198 | 0.584 |
| 29 | 07-13 … 07-19 | 07-19 | 460 | 248 | 0.539 |
| 30 | 07-20 … 07-26 | 07-26 | **839** | **470** | 0.560 |
| 31 | 07-27 … 08-02 | 08-02 | 540 | 270 | 0.500 |
| 32 | 08-03 … 08-09 | 08-09 | 579 | 304 | 0.525 |
| 33 | 08-10 … 08-16 | 08-16 | **640** | **367** | 0.573 |
| **34** | **08-17 … 08-23** | **08-22 (day 6 of 7)** | **493** | **264** | **0.535** |

**Ex-post calibration of the previous vintage.** Last week's note projected week
33's 7-day equivalent at ≈ **658 cases / 366 deaths** from the 6 report-days then
in hand; the week closed at **640 / 367**, i.e. the truncation adjustment was
**2.8% high on cases and 0.3% low on deaths**. Combined with the previous week's
result (1.6% low / 3.8% low), the truncation arithmetic is unbiased at the
few-per-cent level in both directions — the only out-of-sample check this pipeline
can make on itself.

Week-34 daily reconstruction (all from `spread_summary.json`, SitReps N° 094–0100):

| reporting day | cum. cases | Δ | cum. deaths | Δ | community PM-swab deaths | treatment-centre deaths |
|---|---|---|---|---|---|---|
| 08-16 (Sun) | 5 021 | — | 2 378 | — | 30 | 23 |
| 08-17 (Mon) | 5 105 | +84 | 2 420 | +42 | 29 | 13 |
| 08-18 (Tue) | 5 208 | +103 | 2 476 | +56 | 35 | 21 |
| 08-19 (Wed) | 5 290 | +82 (81 new **+1 retrospective**, Tshopo) | 2 516 | +40 | 23 | 17 |
| 08-20 (Thu) | 5 375 | +85 | 2 557 | +41 | 18 | 23 |
| 08-21 (Fri) | 5 458 | +83 | 2 606 | +49 | 27 | 22 |
| 08-22 (Sat) | 5 514 | +56 (55 new **+1 retrospective**, Haut-Uélé) | 2 642 | +36 | 23 | 13 |

**The reported flow fell for the first time in this outbreak.** On matched Mon–Sat
windows: **493 cases against week 33's 564 (×0.874)** and **264 deaths against 314
(×0.841)**. The 7-day equivalents (deflating by week 33's observed Sunday shares
of 11.9% and 14.4%) are ≈ **560 cases / 308 deaths** against 640 / 367.

Two cautions against reading that as pure incidence decline. First, WHO's own
21-day breakdown (§2) has the fall confined to Ituri while North Kivu and
Haut-Uélé accelerate. Second, **Saturday 22 August is visibly a degraded reporting
day**: 1 164 alerts against 1 588–1 904 earlier in the week; Ituri analysed 173 new
samples against 265–389; eight Ituri health zones failed to transmit
contact-follow-up data at all, collapsing the national contacts-to-follow
denominator from 23 492 to 17 127; point-of-entry reporting completeness fell to
45% (Haut-Uélé), 55.5% (South Kivu), 77.3% (Tshopo) and 42.1% (Bas-Uélé). The
55-case day is therefore part signal, part artefact. The growth prior is centred
well above the observed decline accordingly (§4).

### 3.2 The report-date series is still never revised — so backfill must be measured from the narrative

Across the four previous vintages of `data/processed/DRC_numerical_data_daily.csv`
(2026-07-28, 08-04, 08-11, 08-18) the diffs were purely additive, with a single
exception (a suspected-cases-under-investigation value for 2026-08-02). **No past
date's confirmed cases or deaths has ever been revised**: INSP publishes a
*report-date* cumulative that only moves forward. This week that finding could not
be re-verified — the run is forbidden to use git — so it is carried forward as a
prior and flagged in §6.

The consequence for method stands either way: **a reporting triangle is not
observable in the numerical data** (the exact input baselinenowcast and NobBS
require), and realised backfill of an *occurrence* week cannot be read off the
series, because late reports appear as increments on later report dates,
indistinguishable from current flow. It must be measured from (i) WHO's explicit
batch quantification, (ii) INSP's onset/notification-week curve completeness, and
(iii) the footnoted retrospective additions — §3.3–§3.5 — with the routine delay
anchored on the cited DRC EVD literature rather than fitted.

### 3.3 The batch/harmonisation channel: no dump for a **fourth** consecutive week, and now overdue

> **WHO external situation report 11 (data as of 2026-07-26):** of the **839
> additional confirmed cases and 470 additional confirmed deaths** reported since
> 19 July, **272 cases and 174 deaths were identified through retrospective data
> reconciliation (batch reporting)** and "therefore do not necessarily represent
> new infections or deaths that occurred during the reporting period".

> **WHO external situation report 12 (data as of 2026-08-02):** the much smaller
> increases are attributed to **"the absence of the large retrospective data
> reconciliation that had inflated the previous week's rise"**.

**No WHO external situation report 13 is present in this snapshot**; the series
jumps to **report 14 (data as of 2026-08-16)**, which contains provincial 21-day
comparisons but **no new batch quantification**. So 272/174 remains the only
authoritative measurement of the batch channel, and the 22-July single-day
consolidation (**+369 cases / +236 deaths**, CSV 07-21 → 07-22) the only
directly-observed dump.

Arithmetic:

* batch share of week-30 case reports = **272/839 = 0.324**; deaths **174/470 = 0.370**;
* de-batched week 30 = 567 cases / 296 deaths;
* **weeks 31, 32, 33 and 34 are all clean for cases.** In week 34 the only
  identifiable retrospective case content is the **Tshopo harmonisation of
  19 August** (cumulative 14 → 15, one retrospective case) and the **Haut-Uélé data
  correction of 22 August** (+1, explicitly "not counted among the day's 55 new
  confirmations"): **2 of 493, i.e. 0.4%**;
* **for deaths, week 34 reconciles exactly**: the six announced daily totals
  (42+56+40+41+49+36) sum to **264**, precisely the cumulative advance
  2 378 → 2 642. Week 33 still showed an in-week drip (+44 against 29 announced on
  8 Aug; +56 against 53 on 12 Aug). This week the pending attribution work went
  somewhere else instead — see below.
* **the unallocated Ituri treatment-centre death queue exploded**: confirmed
  deaths that occurred in Ituri treatment centres and are still "to be allocated"
  by health zone ran **130 (15 Aug) → 187 (19 Aug) → 206 (20 Aug) → 223 (21 Aug)
  → 233 (22 Aug)**. That is **+103 across the week against ~132 treatment-centre
  deaths announced over 16–22 August**: essentially the entire week's
  treatment-centre mortality entered the *national* count without being
  attributed, and the queue is **not draining**. National death counting is fast;
  death *attribution* is not.

**Four consecutive clean weeks mean four cohorts' harmonisation backlog is
pending, and the next consolidation is overdue.** The observed cadence is
28 May → 16 June → 22 July (Africa CDC records "one additional case and 25 deaths
added as backlog data on 16 June"), i.e. roughly 4–5 weeks. **34 days had elapsed
by 25 August**, so the next national reconciliation falls around **26 August –
5 September** — inside horizon **+1** (week ending 08-30) and **+2** (09-06) of
*this* cohort. Last week's note placed it at 19–26 August and it did **not** fire,
which is itself information: the pending pool is larger and the timing has slipped
one week later in calendar time but is now one week *earlier* in cohort time.
Mass is moved into `+1/+2` accordingly, but stays spread, because a consolidation
only a week after the occurrence week can capture only the part of the cohort
already sitting in the provincial databases.

Recalibrating `q` on the **current** reporting volumes (week 34 at its 7-day
equivalent):

| accumulation window | cases reported | q from WHO's 272 | q from the 22-Jul dump (369) | deaths reported | q from WHO's 174 | q from the dump (236) |
|---|---|---|---|---|---|---|
| 4 wk (wk31–34) | 2 334 | 0.117 | 0.158 | 1 249 | 0.139 | 0.189 |
| 5 wk (wk30–34) | 3 173 | 0.086 | 0.116 | 1 719 | 0.101 | 0.137 |

→ priors **q(cases) = 0.130** (Beta, conc 45 ⇒ 90% ≈ 0.05–0.22) and
**q(deaths) = 0.155** (conc 42 ⇒ 90% ≈ 0.07–0.25), each nudged ~0.005 **up** from
last week's 0.125 / 0.150: the denominators grew slightly, but a fourth clean week
means the per-cohort pending backlog is deeper than when 272/369 were measured.

### 3.4 Right-truncation of the current week

* **Mechanical truncation is identical to last week.** The anchor covers **6 of 7**
  report-days (`cut_0 = 5`). With a routine onset→report delay whose median is
  ~9.1 d, essentially nothing of a Friday–Sunday occurrence can yet be in print.
* **Both authorities flag the most recent period incomplete.** WHO shades the most
  recent epidemiological week in reports 11 and 12; INSP carries standing
  footnotes that figures "are liable to change after harmonisation of data across
  the levels of the health pyramid", that **deaths among confirmed cases are
  underestimated because diagnostic confirmation is late** (since 25 May), and
  that data are updated by a **continuous DHIS2 cleaning and harmonisation
  process** (since 18 June), with "the most recent period of the curve … explicitly
  flagged as potentially incomplete".
* **Occurrence-date completeness lags the report dimension by ~20 points, and has
  not been re-measured.** The most recent published measurement is still for the
  data of **3 August**: INSP's symptom-onset curve rests on **3 066 confirmed cases
  with vital status and date of symptom onset** against a cumulative of 3 874 ⇒
  onset coverage **79.1%** (demographic pyramids 3 415, 88.2%). On 27 July: onset
  2 567/3 360 = **76.4%**, notification-week 2 931/3 360 = 87.2%, mortality pyramid
  **864 confirmed deaths (58.1%)**. **No newer measurement appears in this
  snapshot** — three weeks stale now — so the working assumption remains ~79–81%
  onset coverage improving ~2–3 points a week. The 58.1% mortality-pyramid figure
  is the direct evidence that **death attribution backfills more slowly than case
  counting**, and §3.3's 130 → 233 queue is this week's confirmation of it.
* **Whole pillars and provinces are intermittently invisible inside the week.**
  **Haut-Uélé transmitted no alert data at all on 19 August** (national alert
  picture reduced to five provinces) and no point-of-entry data on 19–22 August;
  **South Kivu transmitted nothing for 16 August**; infection-prevention reporting
  covered only **9 of Ituri's 14 health zones** on 16–18 Aug and **7 of North
  Kivu's 12** on 17, 19, 20 and 22 Aug; the security pillar received nothing from
  four provinces on 18 August; **eight Ituri health zones failed to transmit
  contact-follow-up data on 22 August**. These are the day-level equivalents of
  the unobserved triangle cells.

### 3.5 Delay-shape evidence (fast lab catch-up vs long drag)

*Faster — the cleanest ascertainment signal of the outbreak so far:*

* **Ituri test positivity fell while sample volume rose.** New samples analysed /
  new positives in Ituri: **287/52 (18.1%) on 17 Aug, 307/82 (26.7%) on 18 Aug,
  265/56 (21.1%) on 19 Aug, 344/63 (18.3%) on 20 Aug, 389/62 (15.9%) on 21 Aug,
  173/35 (20.2%) on 22 Aug** — volume-weighted **19.8%** on 1 765 samples, against
  week 33's **27.2% as published** (249/80, 284/57, 336/93, 288/89, 248/63).
  *INSP changed convention mid-series*: for 12–14 August the numerator folds in
  re-samples of already-confirmed patients (80 = 67 new + 13 re-samples; 57 = 41 +
  16; 93 = 85 + 8), whereas from 15 August it reports new positives among new
  samples with re-collected specimens separate. Removing the re-samples from both
  numerator and denominator gives a like-for-like week-33 figure of **25.2%** on
  1 368 samples. So on either basis positivity fell — 27.2% → 19.8% as published,
  25.2% → 19.8% like-for-like — while **mean daily samples rose from 274–281 to
  294**. Falling positivity on rising volume is the one pattern that
  unambiguously means the net is widening faster than transmission.
* **Diagnostic decentralisation.** WHO (16 Aug) counts **19 testing laboratories**
  in place with deployment continuing in Ituri and Haut-Uélé; Bas-Uélé samples are
  now transported to the Rad-One site (19–20 Aug).
* **Haut-Uélé acquired treatment capacity for the first time**: 52 beds of the
  Wamba and Isiro general referral hospitals allocated on 18 August, bringing the
  province from **no standardised Ebola treatment centre at all** to **130 beds**.
* **Congestion eased where it was worst.** Ituri occupancy 46.3–57.1% of 965–996
  beds through the week (against 186% at Bambu and 200% at Nizi in week 33); North
  Kivu's suspected-case beds fell from **103.5% (17 Aug) to 81.1% (22 Aug)**.
* **Alert investigation held.** Of validated suspected cases: 73.9% (17 Aug),
  99.7% (18), 89.3% (19), 79.4% (20), **100% (21)**, 93.4% (22) — mean ≈ 89%, the
  same as week 33.

*Slower / long tail:*

* **The epidemic is moving into the weakest surveillance.** WHO's 21-day
  comparison: North Kivu **+72.4%** cases, Haut-Uélé **+156.4%**, Tshopo **+80%**,
  against Ituri **−4.8%**. Positivity in the new foci is extreme on tiny
  denominators — **53.3% in Haut-Uélé (8 of 15) and 50.0% in Bas-Uélé (1 of 2) on
  18 August**, 31.2% in Haut-Uélé on 20 August — the classic signature of testing
  far below need.
* **Contact follow-up is stuck below threshold and collapsing in the periphery.**
  National 84.0% (18 Aug), 82.9% (19), 85.5% (20), 84.4% (21), 83.4% (22); within
  that, **Haut-Uélé 56.6–77.9%** and **Bas-Uélé 18.7–59.5%** all week.
* **IPC ring opening collapsed further.** Only **21 of 97** rings opened in Ituri
  on 16 August and **7 of 152 (4.6%)** on 17 August, INSP attributing it to the
  **decontamination workers' strike**, insufficient teams, insecurity and addresses
  that could not be found. Detection stays care-seeking-driven.
* **Post-mortem ascertainment remains ~a third of the epicentre and half the
  second province.** Living/deceased split of Ituri's new confirmations across
  17–22 Aug: 27/25, 53/29, 43/13, 57/6, 45/17, 23/12 → **102 of 350 (29.1%)
  deceased**, essentially unchanged from week 33's 28.1%. North Kivu 18–22 Aug:
  **43 of 81 (53.1%)** deceased. Cases first ascertained at death have by
  construction the longest onset→report delays.
* **Strikes broadened.** Decontamination workers (Ituri, 16–17 Aug); **six
  Haut-Uélé points of control** on strike for non-payment all week (16–22 Aug);
  North Kivu decontamination teams claiming June–July pay; risk-communication
  actors in North Kivu and Tshopo unpaid for three months; only **36.0% of
  strategic points of entry/control functional nationally** on 22 August (9 of 25;
  Ituri 1 of 11).
* **Resistance and loss to follow-up.** Refusals or reluctance at Bambu, Nyankunde,
  Rwampara, Aru, Fataki, Katwa, Butembo, Kalunguta and Beni; a burial team
  **chased with machetes at Kilo** (22 Aug); the Bundji cemetery road impassable;
  and **14 patients absconded from Ituri treatment centres on 21 August**.

*Deaths specifically (structurally different):*

* **Treatment-centre share of announced confirmed deaths: 109 of 264 = 41.3%**
  (31.0%, 37.5%, 42.5%, 56.1%, 44.9%, 36.1% on 17–22 Aug), against ~43% in week 33
  and WHO's 37.2% for week 30. Deaths inside a treatment or transit centre appear
  in the **same day's patient-movement table**, so this is the fast channel; it is
  stable, not improving.
* **But the attribution queue is growing, not draining** (§3.3): 130 → 233
  unallocated Ituri treatment-centre deaths in seven days.
* **Post-mortem swab coverage improved slightly.** Ituri death alerts → bodies
  swabbed: **58/85 (68.2%) 17 Aug, 56/103 (54.4%) 18 Aug, 62/82 (75.6%) 19 Aug,
  45/82 (54.9%) 20 Aug, 60 of the 76 bodies handled (78.9%) 21 Aug** — pooled
  **281/445 = 63.1%** against week 33's **253/416 = 60.8%**. North Kivu is near
  ceiling: 43/44, 47 (no failure), 53/54, 46/49, **44/44 (100%)**, 33/34 ≈ 96%.
  Haut-Uélé swabbed all or nearly all of its (few) death alerts. Bas-Uélé failed
  both of its: the body was **removed by relatives** at Buta (17 Aug) and a Likati
  death alert produced **no swab and no burial through family opposition**
  (19 Aug).
* **INSP's standing footnote** still says outright that confirmed-case deaths are
  underestimated because confirmation is late.

*Confounder — testing scale-up.* Scale-up simultaneously **accelerates** catch-up
for the current cohort and **surfaces older backlog**. The de-batched weekly case
series runs 567 (wk30) → 540 (wk31) → 579 (wk32) → 640 (wk33) → ~560 (wk34, 7-day
equivalent): ×0.95, ×1.07, ×1.11, **×0.875**. Because ~29% of Ituri's confirmations
and ~53% of North Kivu's are post-mortem, a material share of each week's reports
belongs to earlier occurrence weeks — which would make the current week look more
complete than it is. This is the main reason the harmonisation channel is modelled
separately and the growth prior is centred above the observed decline.

### 3.6 Uganda

* 0 new confirmed cases every day **2026-06-22 → 2026-07-28**; 20 cumulative
  confirmed, 2 deaths, 18 recoveries, **0 contacts under follow-up** (all 831
  contacts completed 21 days by 13 July).
* **Outbreak declared over 2026-07-28.** Any later confirmed case is a
  **re-introduction**.
* Laboratory back end fast: mobile laboratories at **Bwera and Arua** with stated
  **turnaround under 24 h**, plus CPHL Wandegeya and UVRI Entebbe. The Nature
  Medicine brief on Uganda's index case records a laboratory turnaround from
  sample receipt to reporting of **5 hours**.
* Front end slow and purely passive: with **zero contacts under follow-up**, a new
  occurrence would be found by care-seeking or point-of-entry alerting. Uganda's
  own last case gives the only in-repo interval: onset **15 June**, entered Uganda
  19 June, isolated 20 June, confirmed **21 June** — **6 days onset→confirmation**;
  the second Ugandan case was treated for suspected malaria before deteriorating.
* Residual consolidation channel — and it is **directly observed this week**. The
  dashboard's as-of date has not moved since 28 July, yet the **persons-tested
  figure for that same frozen date rose from 2 482 to 3 525 (+42%)** between the
  2026-08-18 vintage and this one, while every case, death, contact and traveller
  figure stayed identical. Uganda's dashboard therefore **does backfill
  retroactively** — denominators at least — which is exactly the behaviour a small
  non-zero `q` represents. WHO also still carries **21 cases (20 confirmed + 1
  probable) and 3 deaths** against the dashboard's 20 and 2.
* **The publication cadence has now been lapsed for four weeks**
  (`dashboard_updated_relative` = "Updated 28 days ago"). Because the dashboard is
  demonstrably still being *edited*, the `cut_0 ~ U{1,…,5}` window of the previous
  runs is kept, with a **10% probability of `cut_0 = 0`** added for the lapse. That
  is why Uganda's horizon-0 interval is very wide (0.814–0.995) and why its
  headline `unreported_this_week` is *higher* than DRC's despite a far better
  pipeline: for Uganda the number is about the **publication window**, not
  ascertainment — and 0.809 of it is recovered within four weeks, against 0.335
  for DRC cases.
* **Cross-border exposure rose inside the week**: **Mutwanga**, the DRC-side zone
  of the **Mpondwe** crossing (**7 326 passengers/week** in the in-repo mobility
  mirror), became the 57th affected health zone on 21 August.

---

## 4. Model and delay PMF

Implemented in `reasoning/2026-08-25_future-underreporting-full_model.py`
(seed 20260825, 400 000 Monte-Carlo draws). Structure = the standard nowcasting
decomposition (occurrence intensity × reporting-delay PMF; NobBS), applied
**analytically to a single occurrence week** because no reporting triangle is
observable (§3.2). For horizon k with cut-off `cut_k` days after Monday
2026-08-17:

```
p_k = alpha * [ (1 - q) * E_u[ F_routine(cut_k - u + 0.5) ] + q * H_k ]

unreported_this_week    = 1 - p_0
late_report_fraction_+k = p_k - p_{k-1}
still_unreported_+k     = 1 - p_k
```

* **`cut_0 = 5`** for DRC (Saturday 2026-08-22). `cut_k = 6 + 7k` for k = 1…4
  (13, 20, 27, 34), i.e. the Sundays 08-30, 09-06, 09-13, 09-20. Uganda:
  `cut_0 = 0` with probability 0.10, else `U{1,…,5}`.
* **`alpha`** — fraction of true occurrences **ever** captured (the permanent
  ascertainment level), **imported** from `forecasts/underreporting/2026-08-25_full.csv`
  so that the `+4` residual is a genuine bridge and not a second, independent
  claim: DRC cases **0.420** (90% 0.315–0.553; factor 2.38), DRC deaths **0.639**
  (0.529–0.752; 1.56), Uganda cases **0.868** (0.709–0.955; 1.15), Uganda deaths
  **0.661** (0.476–0.801; 1.51). This is the **same-day, same-pipeline** estimate
  and its anchors (DRC **2026-08-22**, Uganda **2026-07-28**) match this run's
  exactly, so no staleness allowance is needed; the concentration is divided by
  **1.06**, the same small allowance as previous runs for a *cumulative-outbreak*
  ascertainment being applied to a single recent week's cohort. Vintage history:
  DRC cases 0.400 → 0.434 → 0.440 → 0.439 → **0.420** (this week's one material
  move, −0.019) and DRC deaths 0.550 → 0.621 → 0.625 → 0.640 → **0.639** (flat).
  The DRC case value now sits just above Africa CDC's stated 30–40% detection
  (§1.4) and inside WHO's two-to-four-times multiplier.
* **`q`** — share of ever-reported occurrences arriving **only** via database
  harmonisation / batch reporting: **0.130** for cases (Beta conc 45) and
  **0.155** for deaths (conc 42), calibrated in §3.3.
* **`F_routine`** — routine occurrence → national-report delay.
  * **DRC cases:** lognormal, median **9.1 d** (draw-level log-sd 0.20, clipped
    5–19 d), s ~ U(0.70, 1.10). Marginally: **mean ≈ 14 d, median 9.1 d,
    F(7 d) = 0.39, F(14 d) = 0.68, F(21 d) = 0.81**. F(14) sits at Chowell et al.'s
    mature-response Weibull (0.67) while the tail is deliberately heavier (0.81 vs
    0.89 at 21 d), representing the North Kivu / Haut-Uélé / Tshopo / Bas-Uélé
    periphery where the epidemic is now growing fastest and confirmation capacity
    is thinnest. Nudged **down** 0.2 d from last week's 9.3 d for the falling
    positivity on rising volume, 19 laboratories, Haut-Uélé's first 130 beds and
    the easing of congestion — but no further, because IPC ring opening collapsed
    to 4.6%, alert verification dipped to 74.9%, the post-mortem share held at
    ~29% (Ituri) / ~53% (North Kivu), two more zones became affected, 14 patients
    absconded, and the strike footprint widened. The floor is Vossler et al.'s
    onset→removal of 4.6–6.0 d plus sampling, laboratory and national aggregation.
    The single wide lognormal is a deliberate mixture approximation (§6).
  * **DRC deaths:** explicit **two-component mixture** (marginally: mean ≈ 11.5 d,
    median 5.2 d, F(2 d) = 0.23, F(7 d) = 0.58, F(14 d) = 0.77).
    *Fast* (death of an already-confirmed patient in a treatment/transit centre,
    in the same day's patient-movement table): weight `w_fast` ~ Beta(mean
    **0.35**, conc 22 ⇒ 90% ≈ 0.19–0.52), lognormal median **1.8 d** (clipped
    0.8–4.5), s ~ U(0.45, 0.80). Held at 0.35: the observed treatment-centre share
    was **41.3%** this week against ~43% last week, and the weight stays below the
    observation because most treatment-centre deaths are of newly confirmed cases
    and because the unallocated pool grew 130 → 233.
    *Slow* (community death → alert → post-mortem swab → laboratory →
    attribution): lognormal median **9.8 d** (clipped 5–22), s ~ U(0.75, 1.20)
    ⇒ mean ≈ 15.5 d. Nudged down 0.2 d from 10.0 d on the swab-coverage
    improvement (63.1% vs 60.8% pooled in Ituri; ~96% in North Kivu), with the
    tail kept heavy for Bas-Uélé's two failed death investigations, the 12 Ituri
    swab failures of 22 August and the 58.1% coverage of INSP's mortality pyramid.
  * **Uganda cases:** lognormal median **6.0 d** (the observed onset→confirmation
    interval of Uganda's own last case), wide (clipped 2–16), s ~ U(0.55, 1.00).
    **Uganda deaths:** median **7.5 d** (clipped 2.5–20), s ~ U(0.60, 1.05).
    Both unchanged — the Ugandan evidence base is unchanged.
* **`H_k`** — cumulative harmonisation delivery, Dirichlet (concentration 14) on
  weekly shares (+1, +2, +3, +4, >+4):
  * DRC cases **(0.18, 0.26, 0.20, 0.14, 0.22)** — moved forward again from last
    week's (0.16, 0.24, 0.22, 0.16, 0.22) because the 4–5-week cadence is now
    **overdue** (34 days since 22 July), putting the next reconciliation at
    26 Aug – 5 Sep, i.e. in **+1/+2** of this cohort. The >+4 residual is held at
    0.22 because an early consolidation catches only part of the cohort.
  * DRC deaths **(0.20, 0.26, 0.19, 0.13, 0.22)** — still slightly more
    front-loaded than cases, because provincial death reclassification is
    continuous and the 130 → 233 unallocated pool is live work-in-progress, even
    though week 34 itself showed no national in-week drip.
  * Uganda **(0.45, 0.30, 0.13, 0.07, 0.05)** — fast, small channel (unchanged).
* **Occurrence-day weights** ∝ exp(r·u), r ~ N(**−0.006**, 0.016)/day for DRC
  (≈ ×0.96/week, 90% ≈ ×0.82–×1.12), down from last week's N(+0.015, 0.016)
  because the de-batched weekly flow fell ×0.87 (cases) and ×0.84 (deaths) on
  matched Mon–Sat windows; the centre is put **well above** the observed decline
  because WHO says transmission "has not yet entered a clear declining phase",
  North Kivu and Haut-Uélé are accelerating, and Saturday 22 August is a degraded
  reporting day (§3.1). Flat for Uganda. Per Charniga et al., the growth tilt is
  applied **only** to the occurrence-day weights, never jointly with the
  truncation correction.

Because `p_k` is monotone in k within every draw, `still_unreported` medians are
monotone and the coherence identities hold exactly; median `late_report_+k` is set
to the difference of the **rounded (3-dp)** `still_unreported` medians, so the
identities hold exactly *as published* rather than merely to within rounding.
Intervals are the empirical quantiles of the increments, widened where needed to
contain that median. All values clipped to [0.005, 0.995].

### 4.1 Implied conditional weekly delay PMF (share of **eventually-reported** occurrences)

| country / metric | α (ever reported) | lag 0 | +1 | +2 | +3 | +4 | >+4 |
|---|---|---|---|---|---|---|---|
| DRC cases | 0.420 | 0.092 | 0.407 | 0.214 | 0.112 | 0.064 | 0.110 |
| DRC deaths | 0.639 | 0.218 | 0.388 | 0.152 | 0.088 | 0.052 | 0.103 |
| Uganda cases | 0.868 | 0.039 | 0.672 | 0.172 | 0.061 | 0.028 | 0.029 |
| Uganda deaths | 0.661 | 0.027 | 0.584 | 0.206 | 0.086 | 0.042 | 0.055 |

Read as: of every 100 DRC cases of this cohort that will **ever** be reported,
~9 were in the SitReps available at the anchor, ~41 arrive in the week to
30 August, ~21 in the week to 6 September, ~11 in +3, ~6 in +4 and ~11 only later.
The deaths PMF keeps a materially larger lag-0 mass (~22 per 100) with a similar
far tail.

---

## 5. Results (fractions of the week-34 TRUE cohort; medians)

| country | metric | `unreported_this_week` (90%) | late +1 | +2 | +3 | +4 | Σ late | `still_unreported_+4` (90%) |
|---|---|---|---|---|---|---|---|---|
| DRC | cases | **0.961** (0.928–0.983) | 0.171 | 0.090 | 0.047 | 0.027 | **0.335** | **0.626** (0.507–0.734) |
| DRC | deaths | **0.860** (0.795–0.912) | 0.248 | 0.097 | 0.056 | 0.033 | **0.434** | **0.426** (0.318–0.539) |
| Uganda | cases | **0.966** (0.814–0.995) | 0.583 | 0.149 | 0.053 | 0.024 | **0.809** | **0.157** (0.058–0.320) |
| Uganda | deaths | **0.982** (0.890–0.995) | 0.386 | 0.136 | 0.057 | 0.028 | **0.607** | **0.375** (0.220–0.550) |

At least half of the recoverable backfill arrives in week **+1** for every series
(0.171 of 0.335 for DRC cases, 0.248 of 0.434 for DRC deaths). DRC cases carry by
far the largest never-recovered residual — 0.626 of the cohort still missing at
+4, i.e. roughly **65% of the case gap is not recoverable within four weeks**;
for DRC deaths the recoverable and non-recoverable halves are almost exactly equal
(0.434 recovered against 0.426 still missing).

**Vintage comparison — and what actually moved.** Both vintages used `cut_0 = 5`,
so the columns are directly comparable with no convention adjustment.

| series | horizon 0 last week | horizon 0 now | `still_+4` last week | `still_+4` now |
|---|---|---|---|---|
| DRC cases | 0.962 | **0.961** | 0.610 | **0.626** |
| DRC deaths | 0.865 | **0.860** | 0.427 | **0.426** |
| Uganda cases | 0.958 | **0.966** | 0.165 | **0.157** |
| Uganda deaths | 0.978 | **0.982** | 0.380 | **0.375** |

Attribution, computed by re-running this week's delay model with the **previous**
`alpha` held fixed:

* **DRC cases** — this week's delay-model updates alone give horizon 0 **0.960**
  and `still_+4` **0.609**, i.e. they moved the estimate by only −0.002 / −0.001.
  Switching `alpha` 0.439 → 0.420 then moves them to 0.961 / **0.626**. So
  **essentially the entire +0.016 rise in the four-week residual is the imported
  permanent-undercount revision, not the delay dynamics** — which, if anything,
  improved marginally.
* **DRC deaths** — delay-model updates give 0.860 / 0.425 (from 0.865 / 0.427);
  the `alpha` change (0.640 → 0.639) is immaterial. The small improvement comes
  from the swab-coverage gain and the slightly faster slow channel.
* **Uganda** — the moves are the 10% `cut_0 = 0` mass (horizon 0 up) and the
  slightly better imported `alpha` (`still_+4` down).

Sensitivities computed by the model script: with `cut_0 = 6` (all seven
report-days credited) horizon 0 is **0.943 / 0.818** for DRC cases/deaths; with
`cut_0 = 4` it is **0.976 / 0.900**. The `+4` residual is invariant to the
convention (0.626 / 0.426 in all three), which is why consumers comparing vintages
should compare that column rather than horizon 0.

### 5.1 Implied late counts (illustrative context only — **not** a count forecast)

Under a steady-state convolution with weekly growth ×0.96 and the PMF of §4.1
(computed in the model script):

* **DRC cases** — 493 reported in the week's first 6 report-days (7-day equivalent
  ≈ 575). The current cohort supplies ~8.5% of the reports appearing in its own
  week ⇒ ~**49** week-34 occurrences reported on time; implied **true** week-34
  cohort ≈ **1 260** cases (α = 0.420 ⇒ ~530 will ever be reported). Implied late
  arrivals: **+1 ≈ 215, +2 ≈ 115, +3 ≈ 60, +4 ≈ 35** (≈ 420 in total), with
  ≈ **790** never reported.
* **DRC deaths** — 264 reported in 6 days (7-day equivalent ≈ 308); cohort share
  of its own week's reports ~20.3% ⇒ ~**63** on time; implied true cohort ≈
  **450** deaths. Implied late arrivals **+1 ≈ 110, +2 ≈ 45, +3 ≈ 25, +4 ≈ 15**
  (≈ 195), with ≈ **190** never reported.
* Sensitivity to the assumed steady-state growth: at ×1.00 the implied true
  cohorts collapse to the plain multiplier values **1 370 cases / 480 deaths**
  (= 575 × 2.38 and 308 × 1.56); at last week's ×1.11 they would be lower again.
  The growth correction, not the delay PMF, spreads this range, so the counts
  should be read as **≈ 1 250–1 400 true cases and ≈ 450–480 true deaths** in
  week 34 — a **fall** on week 33's ≈ 1 500–1 900 / 570–700, driven partly by the
  lower reported flow and partly by the growth sign flipping.
* Sanity checks: the implied true cohort gives a true CFR of 450/1 260 = **35.7%**
  (35.0% at ×1.00) against the reported crude 47.9% — the expected direction
  (cases worse ascertained than deaths); and the reported 7-day-equivalent flow
  times the imported multipliers sits inside the range above.
* **Uganda: 0**, its expected week-34 true cohort being zero.

---

## 6. Main uncertainties

1. **The anchor's coverage of the week remains the largest single term.**
   Horizon 0 is measured as of 2026-08-22, i.e. 6 of 7 report-days; the convention
   choice (as-of-anchor vs as-of-week-end) moves DRC cases' horizon 0 by 0.018 and
   deaths' by 0.042 (§5). There is no SitRep dating ambiguity this week.
2. **No observable reporting triangle — and this week, no revision test either.**
   The routine delay cannot be fitted in-outbreak and is imported from five cited
   DRC EVD studies whose responses differ in maturity from this one. On top of
   that, the run is forbidden to use git, so the "INSP never revises a past
   report-date value" finding could not be re-verified against the previous
   vintage; it is carried forward as a prior from four earlier runs. If INSP has
   begun revising past dates, a triangle would become partially observable and
   the whole approach could be tightened. The 90% intervals span roughly a factor
   of two in the mean delay, but the *shape* (one wide lognormal standing in for a
   mixture over Ituri's core, North Kivu's urban zones and the Haut-Uélé /
   Tshopo / Bas-Uélé periphery) remains an approximation that will understate both
   the very short and the very long tails.
3. **The epidemic is migrating into the provinces with the worst surveillance, and
   the model handles that only through a heavy tail.** WHO's 21-day figures have
   Ituri at −4.8% while North Kivu is +72.4% and Haut-Uélé +156.4%; positivity of
   53.3% in Haut-Uélé and 50.0% in Bas-Uélé on 18 August says those provinces are
   testing far below need, and Bas-Uélé's contact follow-up ran 18.7–59.5% all
   week. A composition shift of this size argues the *average* case delay may be
   lengthening even while Ituri's shortens — the opposite direction to the 0.2 d
   improvement applied. This is the single most likely way this week's estimate is
   too optimistic.
4. **The harmonisation channel is episodic, overdue, and its timing is a guess.**
   Four consecutive clean weeks mean an unusually large pending backlog; the
   4–5-week cadence points at 26 August – 5 September, i.e. horizons +1/+2 for this
   cohort. Last week's note predicted 19–26 August and was wrong. If the dump
   fires late and reaches into week 34, `+1`/`+2` are understated; if it slips past
   20 September, the `+4` residual is overstated by up to ~0.04 for cases. Dumps
   can also be **negative** — Haut-Uélé's 12 August harmonisation net *removed*
   about two cases.
5. **`alpha` is an imported input, not an estimate of this note, and every
   reported fraction scales with it.** It is same-day and same-anchor this run
   (2026-08-22), which removes the staleness concern, but its −0.019 case revision
   this week moved the `+4` residual by +0.017 on its own — more than the entire
   delay-model update. A downward `alpha` revision moves mass from "recoverable"
   into "never reported", not the reverse. The external cross-check now cuts
   *below* the imported value: Africa CDC's Yap Boum puts detection at 30–40%
   (AP, 21 Aug), against α = 0.420. If the truth is nearer 0.35, `still_+4` for
   cases would be ~0.69 rather than 0.626.
6. **Testing scale-up cuts both ways, and this week it is genuinely ambiguous.**
   Ituri positivity fell from 27.2% to 19.8% on rising volume — normally an
   unambiguous ascertainment gain — but the same week saw ~29% of Ituri and ~53%
   of North Kivu confirmations made post-mortem, meaning a large share of the
   reports belong to earlier occurrence weeks and inflate apparent current-week
   completeness. This is why the case delay moved only 0.2 d.
7. **Saturday 22 August contaminates the truncation arithmetic.** The anchor day is
   also the week's weakest reporting day (1 164 alerts, 173 Ituri samples, eight
   Ituri health zones silent on contacts). If the 55-case / 36-death day is mostly
   artefact rather than incidence, then both the observed week-34 total and the
   inferred growth rate are too low, and horizon 0 is understated.
8. **Deaths' occurrence date is itself uncertain, and `w_fast` is the single most
   influential death parameter.** A community death is often dated by its alert or
   swab. Moving `w_fast` from 0.35 to 0.29 would raise deaths' horizon 0 by roughly
   0.02–0.03; the observed weekly series (31–56% within week 34 alone) is volatile
   enough that this is a real possibility. Separately, the 130 → 233 unallocated
   queue means the *sub-national* death picture is far less complete than the
   national one this note models.
9. **Uganda is conditional and thinly evidenced.** Its estimate rests on one
   observed 6-day onset→confirmation interval, a dashboard frozen for 28 days, and
   one directly observed retroactive edit to that frozen dashboard. Its horizon-0
   number is dominated by the publication window rather than by ascertainment, and
   the implied counts are zero.

---

## 7. Relation to permanent underreporting (kept separate)

This note estimates **recoverable delay**: of the week-34 true cohort, the share
missing from the reports in hand that will arrive **later** as late reports. It is
not the permanent undercount, and it is not a four-week count forecast.

* The **bridge** is `still_unreported_fraction` at **+4**: DRC cases **0.626**,
  DRC deaths **0.426**, Uganda cases 0.157, Uganda deaths 0.375 — the share still
  missing once four weeks of backfill have run.
* By construction that residual is anchored to the separately estimated permanent
  undercount through `alpha` (1 − α = **0.580** for DRC cases, **0.361** for DRC
  deaths, `forecasts/underreporting/2026-08-25_full.csv`), plus the sliver of the
  delay distribution and the harmonisation channel that lands **after** +4 (the
  ">+4" column of §4.1: 0.110 of ever-reported cases and 0.103 of ever-reported
  deaths, i.e. 0.420 × 0.110 = 0.046 and 0.639 × 0.103 = 0.066 of the true
  cohorts). The residual therefore exceeds 1 − α by exactly that sliver, and
  legitimately so: some genuinely recoverable reports arrive after 20 September.
  (0.580 + 0.046 = 0.626 for cases; 0.361 + 0.066 = 0.427 ≈ 0.426 for deaths.)
* Read together: for DRC cases, ~4% of this week's true cases are in the reports
  we have, ~34% will arrive as late reports by 20 September, and ~63% remains
  missing at that point — of which the large majority (0.580 of 0.626) is the
  permanent undercount rather than slow reporting. For DRC deaths the recoverable
  and non-recoverable halves are almost exactly equal (0.434 / 0.426), which is
  the practical difference between a case pipeline that depends on laboratory
  confirmation and a death pipeline that also depends on retrospective
  attribution.
* **The week-on-week story is therefore about the permanent undercount, not the
  delay.** The delay dynamics improved very slightly for both metrics; the
  four-week residual for cases rose 0.610 → 0.626 almost entirely because the
  separately estimated case ascertainment fell 0.439 → 0.420.
