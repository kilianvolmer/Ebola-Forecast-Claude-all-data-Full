# Reporting-delay / backfill nowcast — most recent reporting week
## 2026 Bundibugyo virus disease outbreak, DR Congo (+ cross-border Uganda)

| field | value |
|---|---|
| `forecast_date` | **2026-08-18** |
| `current_week_ending` | **2026-08-16** (ISO week 33, Mon 2026-08-10 → Sun 2026-08-16) |
| `anchor_date` | **DRC 2026-08-15** (last row of the in-repo DRC series = INSP SitRep N° 093, reporting day 2026-08-15, published 2026-08-16); **Uganda 2026-07-28** (dashboard as-of date, frozen) |
| affected countries | **DRC** (active transmission; 55 of 151 health zones, now **six** provinces). **Uganda** retained per task, but has **no active transmission** — outbreak declared over 2026-07-28 (§2). France / Germany excluded (single imported / medevac cases, no local transmission). |
| horizons | `+1` 2026-08-23 · `+2` 2026-08-30 · `+3` 2026-09-06 · `+4` 2026-09-13 |
| output | `forecasts/future_underreporting/2026-08-18_full.csv` (36 rows = 18 per country) |
| model | `reasoning/2026-08-18_future-underreporting-full_model.py` (seed 20260818, 400 000 draws) |
| self-check | `reasoning/2026-08-18_future-underreporting-full_check.py` — **ALL CHECKS PASSED** |

**What is estimated.** For the cohort of **true occurrences** falling in the week
ending 2026-08-16 (symptom onset for cases, date of death for deaths):
`unreported_this_week` = share not in that week's reports as of the anchor;
`late_report_fraction` = incremental share arriving as **late reports** in each of
the following four weeks; `still_unreported_fraction` = cumulative share still
missing. This is **recoverable reporting delay / backfill**, not the permanent
undercount. The `+4` residual is the *bridge* to the separately estimated
permanent undercount (§7).

**Headline (medians, fractions of the week-33 TRUE cohort).**

| country | metric | `unreported_this_week` (90%) | Σ late `+1..+4` | `still_unreported_+4` (90%) |
|---|---|---|---|---|
| DRC | cases | **0.962** (0.928–0.984) | 0.352 | **0.610** (0.483–0.727) |
| DRC | deaths | **0.865** (0.800–0.915) | 0.438 | **0.427** (0.320–0.537) |
| Uganda | cases | **0.958** (0.810–0.995) | 0.794 | **0.165** (0.061–0.331) |
| Uganda | deaths | **0.978** (0.887–0.995) | 0.599 | **0.380** (0.222–0.559) |

---

## 1. Sources

### 1.1 In-repo numerical time series (all outbreak figures trace here)

| file | what is used |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | national cumulative confirmed cases / confirmed deaths / recoveries / suspected-case indicators by report date, **2026-05-14 → 2026-08-15**. Last row 2026-08-15: **4 945 confirmed cases, 2 325 confirmed deaths, 1 040 recoveries.** |
| `data/processed/DRC_numerical_data_daily_metadata.json` | provenance. `github` block: <https://raw.githubusercontent.com/INRB-UMIE/BDBV2026-Data/main/data/insp_sitrep/processed/> with `latest_date` **2026-08-11**, `latest_value` **4 566 / 2 128 / 918**. `insp_fallback` (the anchor row): SitRep **N° 093**, <https://insp.cd/sitrep-n093-mvebdb-15-08-2026/>, PDF <https://insp.cd/wp-content/uploads/2026/08/SitRep_MVEBDB_093_15_08_2026.pdf>, values 4 945 / 2 325 / 1 040. `insp_gap_fallbacks`: **N° 090** <https://insp.cd/sitrep-n090-mvebdb-12-08-2026/>, **N° 091** <https://insp.cd/sitrep-n091-mvebdb-13-08-2026/>, **N° 092** <https://insp.cd/sitrep-n092-mvebdb-14-08-2026/>. |
| `data/processed/uganda/numerical_data_uganda_cases.csv`, `..._numerical_values.csv`, `..._metadata.json` | Uganda: **0 new confirmed cases every day 2026-06-22 → 2026-07-28**; 20 cumulative confirmed, 2 deaths, 18 recoveries, **0 contacts under follow-up**, 2 482 persons tested, 5 465 travellers screened. `dashboard_as_of_date` **2026-07-28**; `dashboard_updated_relative` **"Updated 21 days ago"** (it read "10 days ago" a week ago — the only change in the whole Uganda block). |
| git vintages of the DRC series (`29aaf8c` 2026-07-28, `238abde` 2026-08-04, `dad9334` 2026-08-11, `9bf9b96` 2026-08-18) | **empirical revision test** — §3.2. |

**Three data-quality defects in the current vintage had to be repaired.** All are
asserted (not assumed) by the check script, and every replacement value is quoted
verbatim in `data/spread-summaries/spread_summary.json`, i.e. traced to the INSP
SitRep itself rather than to an aggregator:

1. the **2026-08-06** row is a mis-parsed grid — `5` cases / `53` deaths / `3`
   recoveries / `4` suspected / `2` in isolation, not cumulative values at all;
2. the row dated **2026-08-08** in fact carries **SitRep N° 085, whose reporting
   day is 7 August** (4 209 / 1 916); the true 8 August report (**N° 086**,
   4 294 / 1 960) has **no row at all**. From **2026-08-09 onward the CSV dates
   match the SitRep reporting days one-for-one**, which is what makes this week's
   `cut_0` unambiguous (§2);
3. the **2026-08-12 / 13 / 14** rows have the **confirmed-death column
   mis-mapped**: they carry `634 / 749 / 777` under deaths while the true
   cumulative deaths **2 184 / 2 214 / 2 272** sit in the recovered-cases column
   (the 2026-08-15 row is correctly mapped — its 1 040 recoveries reconcile with
   the pharma summary's 1 006 for 14 August plus 34 discharges on 15 August).

### 1.2 In-repo qualitative summaries (the reporting-dynamics signal)

| file | reporting-dynamics content used |
|---|---|
| `data/context-summaries/context_summary.json` (193 records, report dates to **2026-08-15**; 26 in category `surveillance_data_quality`) | WHO's batch-reporting quantification (report 11) and its absence since (report 12); INSP/WHO incomplete-most-recent-period flags; DHIS2-extract coverage of the onset curve; the mid-August unallocated-death and non-reporting-province records; per-day alert, laboratory, contact and point-of-entry indicators for 8–15 Aug. |
| `data/spread-summaries/spread_summary.json` (71 records, INSP report dates to **2026-08-16**, i.e. the publication date of the 15 August SitRep) | SitRep-level national and provincial cumulative totals and daily new confirmations/deaths for **N° 086–093 (8–15 Aug)**, including the community / treatment-centre split of each day's deaths; WHO external situation reports **11 (data as of 2026-07-26)** and **12 (data as of 2026-08-02)**; Africa CDC briefs to No. 85; Uganda's end-of-outbreak record. |
| `data/npi-summaries/npi_summary.json` | national and Ituri laboratory throughput 8–15 Aug with the living/deceased split of Ituri confirmations; safe-and-dignified-burial and post-mortem-swab counts 10–15 Aug; strike reports. |
| `data/pharma-summaries/pharma_summary.json` | Ituri bed capacity **991** with **548 patients (55.3%)** for 15 Aug; CTE saturation (Bambu 186%, Nizi 200% on 13 Aug; Wamba transit centre >4× capacity); recoveries 1 006 (14 Aug) → 1 040 (15 Aug). |
| `data/web_research/{other_findings,flexible,effectiveness,acceptance}_summary.json` | WHO's "two to four times official figures" (STAT/AP, 22 July 2026); ECDC CDTR "outbreak is likely larger than currently reported" — used only as directional cross-checks on `alpha`. |
| `data/raw/bdbv2026_mobility_data/README_bdbv2026_mobility_data.md` + `manifest.json` | structural detection-lag context (Uganda–DRC point-of-entry volumes 3 100–9 200 passengers/week; IOM DTM and Flowminder relocation matrices for Ituri/North Kivu). **Snapshot unchanged for the third consecutive run** (`checked_at` 2026-07-27T00:18:32Z, same 68-file hash `62c051…`), so it contributes structure, not new temporal signal. |
| `reasoning/2026-08-11_future-underreporting-full.md` | prior, updated (not copied); the parameter-by-parameter deltas are in §6. |

### 1.3 Method and delay-parameter sources from the web (methods only)

Every item below was **fetched or verified in this run (2026-08-18)**; no
current-outbreak figure comes from the web and no delay parameter is recalled
from memory.

| source | used for |
|---|---|
| McGough SF, Johansson MA, Lipsitch M, Menzies NA. **Nowcasting by Bayesian Smoothing (NobBS)**. PLOS Comput Biol 2020;16(4):e1007735 — <https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1007735> (fetched 2026-08-18) | model skeleton. Verified statements: the data are a *T*×*D* reporting triangle in which "at week *t = T*, only the cases reported with delay *d* = 0 are observable"; the intensity factorises as "λ_{t,d} = exp(α_t + β_d)" with α_t the occurrence signal and β_d the delay probability; the nowcast target is the **unobserved cells** of the truncated triangle; *D* is set from domain knowledge / the moving window. |
| **Nowcast-It: a practical toolbox for real-time adjustment of reporting delays in epidemic surveillance** — <https://pmc.ncbi.nlm.nih.gov/articles/PMC12737790/> (fetched 2026-08-18; journal version <https://www.mdpi.com/1999-4915/17/12/1598>) | (i) "weekly time intervals are mostly used as a compromise between maximizing temporal resolution and reducing reporting irregularities in **batch-reported** daily counts" → weekly cohort with daily occurrence weights; (ii) non-stationarity handled by a moving window *m* because "it is more likely for the reporting patterns to be similar (stationary) across few weeks or days than across the entirety of the epidemic period" → the delay is calibrated on the most recent weeks only; (iii) for spikes that "suggest reporting surges rather than epidemiologic changes" the guidance is to exclude/smooth rather than force-fit → the harmonisation channel is modelled **separately** (`q`, `H_k`) instead of being folded into the routine delay. |
| Charniga K, et al. **Best practices for estimating and reporting epidemiological delay distributions**. PLOS Comput Biol 2024;20(10):e1012520 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC11516000/> (fetched 2026-08-18) | "always analyzing delay distributions as forward distributions and accounting for potential biases (i.e., censoring and right truncation)"; "not accounting for right truncation can lead to underestimating the mean delay"; doubly interval-censored daily dates (hence the **+0.5-day** continuity correction); "avoid adjusting for right truncation and dynamical bias at the same time" — so the growth tilt is applied **only** to occurrence-day weights inside the cohort week. |
| Chowell G, et al. **Analyzing and forecasting the Ebola incidence in North Kivu, DRC, 2018–19 in real time**. Epidemics 2019 — <https://www.sciencedirect.com/science/article/pii/S1755436519300234> (publisher page returned HTTP 403 to the fetcher this run; parameters re-verified 2026-08-18 via web search of the same article) | central **mature-response** anchor: Weibull onset→report **mean 11.7 d (95% CI 11.6–11.7), sd 7.0 d (6.9–7.1)**, selected over gamma / lognormal / exponential. Implied (computed here): shape 1.72, scale 13.1, median 10.6 d, F(7 d) = 0.29, F(14 d) = 0.67, F(21 d) = 0.89. |
| Tariq A, Roosa K, Mizumoto K, Chowell G. **Assessing reporting delays and the effective reproduction number: the Ebola epidemic in DRC, May 2018–January 2019**. Epidemics 2019;26:128–33 — <https://www.sciencedirect.com/science/article/pii/S175543651830166X> (verified 2026-08-18 via web search) | delay **trajectory**: an **81.1% decline** in the average reporting delay from May 2018 to September 2018, with the **last four epidemic weeks at 1.7 weeks (95% CI 1.6–1.9)**. Lower bound of the plausible range for a maturing response. |
| Mizumoto K, et al. **Spatial variability in the reproduction number of EVD, DRC, Jan–Sep 2019**. Eurosurveillance 2019;24(42):1900588 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC6807257/> (fetched 2026-08-18) | same-outbreak decline "from an average of **25.7 (CI: 17.4–36.04) days in February 2019 to 11.02 (CI: 10.28–11.8) days in September 2019**" — brackets an **active-wave** response, the upper end of the plausible range. |
| Atkins KE, et al. **Under-reporting and case fatality estimates for emerging epidemics**. BMJ Open 2015 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC4707560/> (fetched 2026-08-18) | case and death completeness differ **and differ in direction by setting**: "confirmed Ebola cases are 72–95% more likely to be reported than confirmed deaths in Sierra Leone and 7–20% more likely to be reported in Guinea", whereas in Liberia "confirmed Ebola deaths are 55–64% more likely to be reported than confirmed cases". Justifies separate PMFs and separate `alpha` per metric, and the fact that the imported Uganda ordering (deaths worse than cases) is the opposite of DRC's. |

---

## 2. Frame

**DRC — active, and geographically widening.** INSP SitRep N° 093 (reporting day
2026-08-15): **4 945 confirmed cases, 2 325 confirmed deaths (crude CFR 47.0%),
1 040 recoveries**; Ituri 84.8% of cumulative cases and 88.1% of the day's new
cases; **55 of 151 health zones in six provinces** (Ituri 28/36, North Kivu 12/34,
Haut-Uélé 6/13, Tshopo 7/23, South Kivu 1/34, **Bas-Uélé 1/11**). Two extensions
occurred inside week 33: **Bas-Uélé became the sixth affected province on
12 August** (one case, Buta health zone) and **Tshopo health zone** became the 55th
affected zone on 13 August. Cases were confirmed on every reporting day of week 33.

**Uganda — retained in the CSV, but no active transmission.** The Ministry of
Health **declared the outbreak over on 2026-07-28**; WHO external situation
report 12 (data as of 2026-08-02) records **42 days elapsed** since the last case
of 21 June 2026, all contacts having completed 21-day follow-up; Africa CDC briefs
through No. 83 (reporting date 8 August) repeat that Uganda's figures are
"retained only as historical cumulative totals for continental reporting" and are
excluded from DRC operational indicators. Uganda's 18 rows are therefore an
explicitly **conditional re-introduction-detection profile**: *if* a BDBV
occurrence had happened in Uganda in week 33 under the current post-declaration
regime, this is how it would be reported. Its expected week-33 true cohort is
**zero**, so implied late counts are **0**. The regime is not vacuous — Africa CDC
repeats that Mahagi, Aru and Ariwara require sustained cross-border readiness
"even though Uganda's outbreak has been declared over", and the in-repo mobility
mirror puts 3 100–9 200 weekly passengers through those points of entry.

**Excluded and noted:** **France** (single imported confirmed case, notified
2026-06-24, discharged 2026-07-04, no secondary transmission; status "silent" in
`spread_summary.json`) and **Germany** (single medically evacuated humanitarian
worker; not in WHO's country summary table). Both are single imported / medevac
events without local transmission.

**Current week and anchor.** ISO week 33 = Mon 2026-08-10 → Sun 2026-08-16;
`current_week_ending = 2026-08-16`. It is the most recent reporting week with
data, and it is **itself right-truncated**: the anchor represents **6 of its 7
report-days** (Mon 10 – Sat 15 Aug; the 16 August report is not in the repo — the
newest INSP publication date present is 2026-08-16, which is the *publication* of
the 15 August SitRep). Horizon 0 is measured **as of the anchor**, the convention
of all three previous vintages, so the single unpublished in-week report-day falls
into the `+1` increment. Unlike last week there is **no dating ambiguity**: the
metadata's fallback record, the post URL `sitrep-n093-mvebdb-15-08-2026` and
`spread_summary.json` all place SitRep N° 093 on the reporting day of 15 August,
and the CSV rows 08-10 … 08-15 match the SitRep reporting days one-for-one. Hence
`cut_0 = 5` exactly (Saturday, index 5 counting Monday = 0), against `{4, 5}` last
week.

---

## 3. Evidence and arithmetic

### 3.1 Weekly reported increments (recomputed by `..._check.py`)

Cumulative at the last report of each ISO week, differenced (with the three
defects of §1.1 repaired):

| ISO week | span | last report used | new confirmed cases | new confirmed deaths | deaths/cases |
|---|---|---|---|---|---|
| 28 | 07-06 … 07-12 | 07-12 | 339 | 198 | 0.584 |
| 29 | 07-13 … 07-19 | 07-19 | 460 | 248 | 0.539 |
| 30 | 07-20 … 07-26 | 07-26 | **839** | **470** | 0.560 |
| 31 | 07-27 … 08-02 | 08-02 | 540 | 270 | 0.500 |
| 32 | 08-03 … 08-09 | 08-09 | **579** | **304** | 0.525 |
| **33** | **08-10 … 08-16** | **08-15 (day 6 of 7)** | **564** | **314** | **0.557** |

**Ex-post calibration of the previous vintage.** Last week's note projected week
32's 7-day equivalent at ≈ 570 cases / 293 deaths from the 5 report-days then in
hand; the week closed at **579 / 304**, i.e. the truncation adjustment was **1.6%
low on cases and 3.8% low on deaths**. That is the only out-of-sample check this
pipeline can make on its own truncation arithmetic, and it supports the current
treatment (if anything it says the correction should be marginally larger).

Week-33 daily reconstruction:

| reporting day | cum. cases | Δ | cum. deaths | Δ | source |
|---|---|---|---|---|---|
| 08-09 (Sun) | 4 381 | — | 2 011 | — | SitRep N° 087 (CSV) |
| 08-10 (Mon) | 4 449 | +68 | 2 061 | +50 | N° 088 (CSV) |
| 08-11 (Tue) | 4 566 | +117 | 2 128 | +67 | N° 089 (CSV) |
| 08-12 (Wed) | 4 665 | +99 | 2 184 | +56 | N° 090 (CSV cases; deaths from `spread_summary.json`) |
| 08-13 (Thu) | 4 727 | +62 | 2 214 | +30 | N° 091 (idem) |
| 08-14 (Fri) | 4 843 | +116 | 2 272 | +58 | N° 092 (idem) |
| 08-15 (Sat) | 4 945 | +102 | 2 325 | +53 | N° 093 (CSV) |

Daily cases **68, 117, 99, 62, 116, 102** (94.0/day, including the outbreak's
highest single day, **118 confirmations on 11 August**) and daily deaths
**50, 67, 56, 30, 58, 53** (52.3/day). Against week 32's 82.7 cases and 43.4
deaths per day that is **×1.136 and ×1.205 week-on-week**, with **no batch dump
anywhere in week 33** (§3.3) — so the acceleration is flow, not backfill. The
within-week series shows **no trend**, which is why the growth prior is centred
below the week-on-week ratio.

### 3.2 The report-date series is still never revised — so backfill must be measured from the narrative

Diffing the four git vintages of `data/processed/DRC_numerical_data_daily.csv`:

* `29aaf8c` → `238abde`: appended rows only;
* `238abde` → `dad9334`: appended rows plus exactly **one** revision, to
  2026-08-02's *suspected*-cases-under-investigation (14 466 → 14 050);
* `dad9334` → `9bf9b96` (this week): **seven appended rows and not a single
  change to any earlier date** — not even a suspect-side indicator.

So **no past date's confirmed cases or deaths has ever been revised**: INSP
publishes a *report-date* cumulative that only moves forward. Consequence for
method: **a reporting triangle is not observable in the numerical data**, and
realised backfill of an *occurrence* week cannot be read off the series (late
reports appear as increments on later report dates, indistinguishable from current
flow). It must be measured from (i) WHO's explicit batch quantification, (ii)
INSP's onset/notification-week curve completeness, and (iii) the footnoted
retrospective additions — which is what §3.3–§3.5 do, and why the routine delay is
anchored on the cited DRC EVD literature rather than fitted.

### 3.3 The batch/harmonisation channel: no dump for a third consecutive week

> **WHO external situation report 11 (data as of 2026-07-26):** of the **839
> additional confirmed cases and 470 additional confirmed deaths** reported since
> 19 July, **272 cases and 174 deaths were identified through retrospective data
> reconciliation (batch reporting)** and "therefore do not necessarily represent
> new infections or deaths that occurred during the reporting period"; the most
> recent epidemiological week of the curve is shaded incomplete.
> [`spread_summary.json`, `context_summary.json`]

> **WHO external situation report 12 (data as of 2026-08-02):** the much smaller
> increases (16.6% cases, 18.8% deaths) are attributed to **"the absence of the
> large retrospective data reconciliation that had inflated the previous week's
> rise"**; the most recent epidemiological week is again shaded incomplete.

**No WHO external situation report 13 is present in this snapshot** (the newest
`AfroWHO` report date across all four summary files is **2026-08-02**), so there is
no new authoritative batch measurement; Africa CDC's briefs run to reporting date
**2026-08-09** and INSP's to **2026-08-15**.

Arithmetic:

* batch share of week-30 case reports = **272/839 = 0.324**; deaths **174/470 = 0.370**;
* de-batched week 30 = 567 cases / 296 deaths (the 296 cross-checks exactly
  against WHO's independent "186 of the 296 confirmed deaths (62.8%) classified as
  community deaths");
* **week 31 ≈ 0% batch for cases** (WHO's own reading) and ~11.5% for deaths;
* **week 32** likewise clean for cases;
* **week 33 is clean for cases too, and identifiably so.** The only retrospective
  content is (a) Haut-Uélé's **cumulative harmonisation with the provincial
  management team on 12 August**, which *net removed* about two cases (115 cases on
  11 Aug + 6 new published as **119**) while *adding three deaths* (51 + 1
  community death published as **55**), and (b) the single **Makiso-Kisangani case
  of 14 August omitted from SitRep N° 092 and restored on 15 August** (the reason
  the cumulative rises by 102 against 101 new cases). Net identifiable
  retrospective case content is therefore **≈ −1 to +1 of 564, i.e. under 0.5%**.
* For **deaths** the drip is again visible: the cumulative advanced by **44 on
  8 August against 29 new deaths announced**, and by **56 on 12 August against 53
  announced**; and INSP carries **84 (12 Aug) → 98 (13 Aug) → 130 (15 Aug)
  confirmed deaths that occurred in Ituri treatment centres still "to be
  allocated" by health zone** — counted nationally but not yet attributed, the
  clearest published image of an attribution queue growing inside the week.

**Three consecutive clean weeks mean three cohorts' harmonisation backlog is
pending.** The consolidation cadence is 28 May → 16 June → 22 July (Africa CDC
records "one additional case and 25 deaths added as backlog data on 16 June"),
i.e. roughly 4–5 weeks, which places the next national reconciliation about
**19–26 August** — inside horizon **+1** (week ending 08-23) and spilling into
**+2** for *this* cohort, one week earlier in cohort time than for the week-32
cohort. Mass is moved accordingly in `H_k`, but stays spread, because a
consolidation only a week after the occurrence week can only capture the part of
the cohort already sitting in the provincial databases.

Recalibrating `q` on the **current** (larger) reporting volumes:

| accumulation window | cases reported | q from WHO's 272 | q from the 22-Jul dump (369) | deaths reported | q from WHO's 174 | q from the dump (236) |
|---|---|---|---|---|---|---|
| 4 wk (wk29–32) | 2 418 | 0.112 | 0.153 | 1 292 | 0.135 | 0.183 |
| 5 wk (wk28–32) | 2 757 | 0.099 | 0.134 | 1 490 | 0.117 | 0.158 |

→ priors **q(cases) = 0.125** (Beta, conc 45 ⇒ 90% ≈ 0.05–0.21) and
**q(deaths) = 0.150** (conc 42 ⇒ 90% ≈ 0.07–0.24), each ~0.02 below last week's
0.145 / 0.17 purely because the denominator grew while the dump sizes did not.

### 3.4 Right-truncation of the current week

* **Mechanical truncation is one report-day smaller than last week.** The anchor
  covers **6 of 7** report-days (`cut_0 = 5`, unambiguous) against 5 of 7
  (`cut_0 ∈ {4,5}`) on 2026-08-11. With a routine onset→report delay whose median
  is ~9.3 d, essentially nothing of a Friday–Sunday occurrence can yet be in print.
* **Both authorities flag the most recent period incomplete.** WHO shades the most
  recent epidemiological week in reports 11 and 12. INSP carries standing
  footnotes that figures "are liable to change after harmonisation of data across
  the levels of the health pyramid", that **deaths among confirmed cases are
  underestimated because diagnostic confirmation is late** (since 25 May), and
  that data are updated by a **continuous DHIS2 cleaning and harmonisation
  process** (since 18 June), with "the most recent period of the curve …
  explicitly flagged as potentially incomplete".
* **Occurrence-date completeness is measured, and lags the report dimension by
  ~20 points.** INSP's onset-date curve for the data of **3 August** rests on
  **3 066 confirmed cases with vital status and date of symptom onset** against a
  cumulative of 3 874 ⇒ onset coverage **79.1%**; the demographic pyramids rest on
  3 415 (88.2%). On 27 July: onset 2 567/3 360 = **76.4%**, notification-week
  2 931/3 360 = 87.2%, mortality pyramid **864 confirmed deaths (58.1%)**. **No
  newer measurement appears in this snapshot**, so the working assumption is
  ~79–81% onset coverage, improving ~2–3 points a week — i.e. the *occurrence*
  dimension is systematically less complete than the *report* dimension (~100%)
  and fills in later. The mortality-pyramid figure (58.1%) is the direct evidence
  that **death attribution backfills more slowly than case counting**.
* **Whole provinces are intermittently invisible inside the week.** **Tshopo
  transmitted no alert data at all on 13, 14 and 15 August** (INSP stating
  explicitly that the province "remains non-reporting"); the newly affected
  **Bas-Uélé has never transmitted surveillance data** (all alert indicators "not
  available" on 12, 13 and 14 August, "so the province's epidemiological picture
  cannot be monitored from the outset of its involvement"); **Haut-Uélé
  transmitted nothing whatsoever on 10 August** and on 15 August "transmitted no
  consolidated data because four of its health zones did not report". These are
  the day-level equivalents of the unobserved triangle cells.

### 3.5 Delay-shape evidence (fast lab catch-up vs long drag)

*Faster — the front end recovered from the week-32 dip:*

* **Alert investigation of validated suspected cases**: **100%** (10 Aug, 389
  validated), **99.7%** (11 Aug, 324), **87.2%** (286/328, 12 Aug), **94.5%**
  (312/330, 13 Aug), **82.9%** (334/403, 14 Aug), **80.5%** (306/380, 15 Aug) —
  mean ≈ 89%, against the **68.8%** national low of 7 August that was the last
  figure available to the previous vintage. Verification rates 90.7–97.1%.
* **Laboratory throughput up ~30%**: nationally **376 samples / 78 confirmations
  (10 Aug)** and **516 / 118 (11 Aug)** against 326–400 in week 32; Ituri analysed
  **249 (12 Aug), 284 (13 Aug), 336 (14 Aug), 288 (15 Aug)**.
* **Alert volume up**: 1 605, 1 542, 1 531, 1 679, 1 699, **1 730** per day
  (10–15 Aug) against 1 141–1 318 in week 32 — a wider net.
* **Treatment capacity expanded**: Ituri's installed beds rose from 833 to **991**
  (new Mongbwalu CTE inaugurated), occupancy **548/991 = 55.3%** on 15 August, with
  **116 admissions and 116 exits** in 24 hours and 30 of 32 ambulances available.
* **Contact follow-up stable and back above threshold**: 82.7%, 82.4%, 84.2%,
  82.6%, 83.2%, **85.3%** (20 791/24 383) on 10–15 August.

*Slower / long tail:*

* **A third of the epicentre's confirmations are now post-mortem.** Ituri's
  living/deceased split of new confirmations runs **58/9 (12 Aug), 36/5 (13 Aug),
  54/31 (14 Aug), 59/30 (15 Aug)** — the deceased share jumping from ~12–13% to
  **34–37%**. Cases first ascertained at death have, by construction, the longest
  onset→report delays, and this is the single strongest argument against
  shortening the case delay materially.
* **Test positivity is flat, not falling**: Ituri **32.1%, 20.1%, 27.7%, 30.9%**
  on 12–15 August against 20.8–36.8% in week 32 — testing is scaling *with*
  transmission rather than getting ahead of it.
* **Ring opening has collapsed**: only **23 of 115 rings** could be opened in
  Ituri on 14 August and **21 of 171** on 15 August, INSP citing addresses that
  could not be found. Detection therefore stays care-seeking-driven.
* **Non-reporting provinces** (§3.4) plus **Haut-Uélé's contact follow-up at
  61.6–69.7%** through the week, the weakest of the provinces.
* **Saturation where the cases are**: the CTE of **Bambu at 186%** and **Nizi at
  200%** for confirmed cases (13 Aug), the **Wamba transit centre at more than
  four times capacity**, North Kivu's suspected-case beds at **100–103%**, no
  standardised CTE in any of Haut-Uélé's six affected zones, and the Kisangani CTE
  down to 12 beds — congestion that delays admission, sampling and the
  patient-movement paperwork.
* **Strikes and non-payment, escalating**: the **Kasenyi Ebola treatment centre
  did not report at all on 12 August because of a strike**; a psychosocial-pillar
  strike was announced in North Kivu (10 and 11 Aug); on **15 August a strike over
  non-payment deprived six Haut-Uélé points of control of reporting**; providers
  remain unpaid in Ituri, North Kivu and Haut-Uélé. A live, asymmetric downside
  for the `+1` horizon.
* **Community resistance to burial and swabbing** continued at Mangala, Komanda,
  Rwampara, Nia-Nia, Tchomia, Mambasa and Mungamba, with one burial blocked for
  security at the Epulu/Zunguluka control point (15 Aug).

*Deaths specifically (structurally different — and materially faster this week):*

* **The treatment-centre share of announced confirmed deaths has risen sharply**:
  **25/53 (47.2%) on 12 Aug, 16/30 (53.3%) on 13 Aug, 20/58 (34.5%) on 14 Aug**
  — pooled **61/141 = 43.3%** — with the 15 August report naming **33 community
  deaths** against a cumulative advance of 53 (implying ~37.7%). Week 32 ran
  **31.8%, 28.8%, 32.7%, 27.6%**, and WHO's week-30 figure was 37.2%. Deaths
  inside a treatment or transit centre appear in the **same day's patient-movement
  table**, so this shifts weight into the fast channel.
* **But the fast channel is not instantaneous**: North Kivu's cleanest published
  split (2 Aug) shows most treatment-centre-associated deaths were of **newly
  confirmed** cases, which inherit the whole case-confirmation delay; and the
  **130 unallocated Ituri treatment-centre deaths** (§3.3) show that the national
  count moves before the attribution does.
* **The slow channel is slightly weaker than in week 32.** Ituri swabbed **52 of
  92 death alerts (56.5%) on 10 Aug, 42 of 64 (65.6%) on 11 Aug, 50 of 88 (56.8%)
  on 12 Aug, 40 of 77 (51.9%) on 13 Aug and 69 of 95 (72.6%) on 14 Aug — the last
  including 23 alerts carried over from the previous day** — against 59.5–76.8% in
  week 32; safe-burial completion ran 65–92%.
* **WHO's 8-day median onset-to-death interval** (report 12) means much of the
  death cohort is ascertained through the case pipeline, and INSP's standing
  footnote says outright that confirmed-case deaths are underestimated because
  confirmation is late.

*Confounder — testing scale-up.* Scale-up simultaneously **accelerates** catch-up
for the current cohort and **surfaces older backlog**. The de-batched weekly series
runs 460 (wk29) → 567 (wk30) → ~540 (wk31) → 579 (wk32) → ~658 (wk33, 7-day
equivalent): ×1.23, ×0.95, ×1.07, ×1.14. Part of the week-33 rise is genuinely
wider testing (516 samples on 11 August) reaching cases whose onsets lie in
earlier weeks, which would make the current week look more complete than it is —
one reason the harmonisation channel is modelled separately and the growth prior
is centred below the observed ratio.

### 3.6 Uganda

* 0 new confirmed cases every day **2026-06-22 → 2026-07-28**; 20 cumulative
  confirmed, 2 deaths, 18 recoveries, **0 contacts under follow-up** (all 831
  contacts completed 21 days by 13 July), 2 482 persons tested.
* **Outbreak declared over 2026-07-28**; WHO report 12 records 42 days elapsed
  since the 21 June case and the last patient discharged 16 July. Any later
  confirmed case is a **re-introduction**.
* Laboratory back end fast: mobile laboratories at **Bwera and Arua** with stated
  **turnaround under 24 h**, plus CPHL Wandegeya and UVRI Entebbe.
* Front end slow and now purely passive: with **zero contacts under follow-up**, a
  new occurrence would be found by care-seeking or point-of-entry alerting.
  Uganda's own last case gives the only in-repo interval: onset **15 June**,
  entered Uganda 19 June, isolated 20 June, confirmed **21 June** — **6 days
  onset→confirmation**; the second Ugandan case was treated for suspected malaria
  before deteriorating.
* Residual consolidation channel: WHO carries **21 cases (20 confirmed + 1
  probable) and 3 deaths** against the dashboard's 20 and 2; the affected
  health-worker count was revised 5 → 4; the date of last case was corrected
  5 June → 21 June; the countdown start is reported inconsistently (16 June vs
  16 July) — publication noise consistent with a small `q`.
* **The publication cadence has now been lapsed for three weeks**
  (`dashboard_updated_relative` = "Updated 21 days ago"). That is why Uganda's
  `cut_0` is short and its horizon-0 interval very wide.

---

## 4. Model and delay PMF

Implemented in `reasoning/2026-08-18_future-underreporting-full_model.py`
(seed 20260818, 400 000 Monte-Carlo draws). Structure = the standard nowcasting
decomposition (occurrence intensity × reporting-delay PMF; NobBS), applied
**analytically to a single occurrence week** because no reporting triangle is
observable (§3.2). For horizon k with cut-off `cut_k` days after Monday
2026-08-10:

```
p_k = alpha * [ (1 - q) * E_u[ F_routine(cut_k - u + 0.5) ] + q * H_k ]

unreported_this_week    = 1 - p_0
late_report_fraction_+k = p_k - p_{k-1}
still_unreported_+k     = 1 - p_k
```

* **`cut_0 = 5`** for DRC (Saturday 2026-08-15; no dating ambiguity this week,
  §2). `cut_k = 6 + 7k` for k = 1…4 (13, 20, 27, 34), i.e. the Sundays 08-23,
  08-30, 09-06, 09-13. Uganda: `cut_0 ~ U{1,…,5}`.
* **`alpha`** — fraction of true occurrences **ever** captured (the permanent
  ascertainment level), **imported** from
  `forecasts/underreporting/2026-08-18_full.csv` so that the `+4` residual is a
  genuine bridge and not a second, independent claim: DRC cases **0.439** (90%
  0.326–0.583; factor 2.28), DRC deaths **0.640** (0.533–0.752; 1.56), Uganda
  cases **0.861** (0.697–0.952; 1.16), Uganda deaths **0.656** (0.465–0.797;
  1.52). This is the **same-day, same-pipeline** estimate and its anchors
  (DRC **2026-08-15**, Uganda **2026-07-28**) match this run's exactly, so no
  staleness allowance is needed; the concentration is divided by **1.06**, the
  same small allowance as the previous runs for a *cumulative-outbreak*
  ascertainment being applied to a single recent week's cohort. The vintage
  history is DRC cases 0.400 → 0.434 → 0.440 → 0.439 (flat) and DRC deaths
  0.550 → 0.621 → 0.625 → **0.640** (the week's one material move: death
  ascertainment improved, which lowers this note's `+4` death residual by 0.013
  independently of anything in the delay model). The DRC case value sits inside WHO's
  independently stated **two-to-four-times** multiplier (STAT/AP, 22 July 2026)
  and ECDC's "likely larger than currently reported"; DRC deaths remain better
  ascertained than DRC cases, while the imported Uganda figures reverse that
  ordering — the setting-dependent direction Atkins et al. document, imported as
  given.
* **`q`** — share of ever-reported occurrences arriving **only** via database
  harmonisation / batch reporting: **0.125** for cases (Beta conc 45) and
  **0.150** for deaths (conc 42), calibrated in §3.3.
* **`F_routine`** — routine occurrence → national-report delay.
  * **DRC cases:** lognormal, median **9.3 d** (draw-level log-sd 0.20, clipped
    5–19 d), s ~ U(0.70, 1.10). Marginally: **mean 14.4 d, median 9.3 d,
    F(7 d) = 0.38, F(14 d) = 0.67, F(21 d) = 0.81**. F(14) coincides with
    Chowell et al.'s mature-response Weibull (0.67) while the tail is deliberately
    heavier (0.81 vs 0.89 at 21 d), representing the Haut-Uélé / Tshopo /
    Bas-Uélé extensions where confirmation capacity is absent. Nudged **down**
    0.2 d from last week's 9.5 d for the front-end recovery (alert investigation
    ~89% vs the 68.8% last observed, throughput +30%, 991 beds at 55% occupancy),
    but no further because positivity is flat, ring opening collapsed to 21 of
    171, three provinces went non-reporting inside the week and a third of Ituri
    confirmations are now post-mortem. The single wide lognormal is a deliberate
    mixture approximation (§6).
  * **DRC deaths:** explicit **two-component mixture** (marginally: mean 11.7 d,
    median 5.3 d, F(2 d) = 0.23, F(7 d) = 0.58, F(14 d) = 0.76).
    *Fast* (death of an already-confirmed patient in a treatment/transit centre,
    in the same day's patient-movement table): weight `w_fast` ~ Beta(mean
    **0.35**, conc 22 ⇒ 90% ≈ 0.19–0.52), lognormal median **1.8 d** (clipped
    0.8–4.5), s ~ U(0.45, 0.80). Raised from 0.29 because the observed
    treatment-centre share of announced deaths rose to a pooled **43.3%**
    (47.2 / 53.3 / 34.5% on 12–14 Aug), but set **below** that observed mean
    because most treatment-centre deaths are of newly confirmed cases and because
    130 Ituri treatment-centre deaths were still awaiting zone allocation.
    *Slow* (community death → alert → post-mortem swab → laboratory →
    attribution): lognormal median **10.0 d** (clipped 5–22), s ~ U(0.75, 1.20)
    ⇒ mean ≈ 16 d, grounded in the 52–73% swab coverage of Ituri death alerts,
    the 23 alerts carried over on 14 August, 65–92% burial completion and the
    58.1% coverage of INSP's mortality pyramid.
  * **Uganda cases:** lognormal median **6.0 d** (the observed onset→confirmation
    interval of Uganda's own last case), wide (clipped 2–16), s ~ U(0.55, 1.00).
    **Uganda deaths:** median **7.5 d** (clipped 2.5–20), s ~ U(0.60, 1.05).
    Both unchanged — the Ugandan evidence base is unchanged.
* **`H_k`** — cumulative harmonisation delivery, Dirichlet (concentration 14) on
  weekly shares (+1, +2, +3, +4, >+4):
  * DRC cases **(0.16, 0.24, 0.22, 0.16, 0.22)** — mass moved one week **earlier**
    than last week's (0.12, 0.24, 0.24, 0.18, 0.22) because the 4–5-week cadence
    (28 May, 16 June, 22 July) places the next national reconciliation about
    19–26 August, i.e. in **+1/+2** of this cohort; the residual >+4 mass is held
    at 0.22 because a consolidation that early catches only part of the cohort.
  * DRC deaths **(0.20, 0.24, 0.20, 0.14, 0.22)** — more front-loaded again,
    because provincial death reclassification is continuous and observable
    **inside** week 33 (the +44-vs-29 advance of 8 August, the +56-vs-53 of
    12 August, Haut-Uélé's +3, and the 84 → 98 → 130 unallocated Ituri
    treatment-centre deaths).
  * Uganda **(0.45, 0.30, 0.13, 0.07, 0.05)** — fast, small channel (unchanged).
* **Occurrence-day weights** ∝ exp(r·u), r ~ N(**0.015**, 0.016)/day for DRC
  (≈ ×1.11/week, 90% ≈ ×0.94–×1.30), up from last week's N(0.007, 0.016) because
  the de-batched weekly flow grew ×1.14 (cases) and ×1.21 (deaths) week-on-week;
  flat for Uganda. Per Charniga et al., the growth tilt is applied **only** to the
  occurrence-day weights, never jointly with the truncation correction.

Because `p_k` is monotone in k within every draw, `still_unreported` medians are
monotone and the coherence identities hold exactly; median `late_report_+k` is set
to the difference of the `still_unreported` medians and intervals are the
empirical quantiles of the increments, widened where needed to contain that
median. All values clipped to [0.005, 0.995].

### 4.1 Implied conditional weekly delay PMF (share of **eventually-reported** occurrences)

| country / metric | α (ever reported) | lag 0 | +1 | +2 | +3 | +4 | >+4 |
|---|---|---|---|---|---|---|---|
| DRC cases | 0.439 | 0.086 | 0.401 | 0.215 | 0.118 | 0.068 | 0.112 |
| DRC deaths | 0.640 | 0.211 | 0.391 | 0.150 | 0.089 | 0.054 | 0.104 |
| Uganda cases | 0.861 | 0.048 | 0.661 | 0.172 | 0.061 | 0.027 | 0.029 |
| Uganda deaths | 0.656 | 0.034 | 0.577 | 0.206 | 0.086 | 0.042 | 0.055 |

Read as: of every 100 DRC cases of this cohort that will **ever** be reported,
~9 were in the SitReps available at the anchor, ~40 arrive in the week to
23 August, ~22 in the week to 30 August, ~12 in +3, ~7 in +4 and ~11 only later.
The deaths PMF keeps a materially larger lag-0 mass (~21 per 100, up from ~16 last
week, via the enlarged fast treatment-centre channel) with a similar far tail.

---

## 5. Results (fractions of the week-33 TRUE cohort; medians)

| country | metric | `unreported_this_week` (90%) | late +1 | +2 | +3 | +4 | Σ late | `still_unreported_+4` (90%) |
|---|---|---|---|---|---|---|---|---|
| DRC | cases | **0.962** (0.928–0.984) | 0.176 | 0.094 | 0.052 | 0.030 | **0.352** | **0.610** (0.483–0.727) |
| DRC | deaths | **0.865** (0.800–0.915) | 0.250 | 0.096 | 0.057 | 0.035 | **0.438** | **0.427** (0.320–0.537) |
| Uganda | cases | **0.958** (0.810–0.995) | 0.569 | 0.148 | 0.053 | 0.024 | **0.794** | **0.165** (0.061–0.331) |
| Uganda | deaths | **0.978** (0.887–0.995) | 0.379 | 0.135 | 0.057 | 0.028 | **0.599** | **0.380** (0.222–0.559) |

At least half of the recoverable backfill arrives in week **+1** for every series
(0.176 of 0.352 for DRC cases, 0.250 of 0.438 for DRC deaths). DRC cases
carry the largest never-recovered residual (0.610 of the cohort still missing at
+4, i.e. roughly **63% of the case gap is not recoverable within four weeks**);
for DRC deaths the recoverable half is now slightly the larger one (0.438
recovered against 0.427 still missing).

**Vintage comparison (and what moved).**

| series | horizon 0 last week | horizon 0 now | at a common `cut_0 = 6` | `still_+4` last week | `still_+4` now |
|---|---|---|---|---|---|
| DRC cases | 0.972 | **0.962** | 0.946 → **0.944** | 0.612 | **0.610** |
| DRC deaths | 0.901 | **0.865** | 0.845 → **0.822** | 0.448 | **0.427** |

So for **cases** almost the whole change is mechanical — one extra report-day in
hand (`cut_0` 4/5 → 5); at a common convention the estimate moved only 0.002. For
**deaths** there is a genuine improvement of ~0.023 at a common convention, of
which ~0.019 comes from this run's delay-model updates — dominated by the
treatment-centre share of announced deaths rising from ~30% to ~43%, `w_fast`
0.29 → 0.35 — and ~0.004 from the imported ascertainment (0.625 → 0.640); the
two were separated by re-running with the previous `alpha` held fixed.
Sensitivities computed by the model script: with `cut_0 = 6` (all seven
report-days credited) horizon 0 is **0.944 / 0.822** for DRC cases/deaths; with
`cut_0 = 4` it is **0.977 / 0.904**. The `+4` residual is invariant to the
convention (0.610 / 0.427 in all three), which is why consumers comparing vintages
should compare that column rather than horizon 0.

### 5.1 Implied late counts (illustrative context only — **not** a count forecast)

Under a steady-state convolution with weekly growth ×1.11 and the PMF of §4.1
(computed in the model script):

* **DRC cases** — 564 reported in the week's first 6 report-days (7-day equivalent
  ≈ 658). The current cohort supplies ~10.5% of the reports appearing in its own
  week ⇒ ~**69** week-33 occurrences reported on time; implied **true** week-33
  cohort ≈ **1 830** cases (α = 0.439 ⇒ ~800 will ever be reported). Implied late
  arrivals: **+1 ≈ 320, +2 ≈ 175, +3 ≈ 95, +4 ≈ 55** (≈ 645 in total), with
  ≈ **1 115** never reported.
* **DRC deaths** — 314 reported in 6 days (7-day equivalent ≈ 366); cohort share
  of its own week's reports ~24.9% ⇒ ~**91** on time; implied true cohort ≈
  **675** deaths. Implied late arrivals **+1 ≈ 170, +2 ≈ 65, +3 ≈ 40, +4 ≈ 25**
  (≈ 295), with ≈ **290** never reported.
* Sensitivity of these counts to the assumed steady-state growth: at ×1.045
  (last week's figure) the implied true cohorts are **1 635 cases / 615 deaths**;
  at ×1.00 they collapse to the plain multiplier values **1 500 / 570**
  (= 658 × 2.28 and 366 × 1.56). The growth correction, not the delay PMF, is what
  spreads this range, so the counts should be read as **≈ 1 500–1 900 true cases
  and ≈ 570–700 true deaths** in week 33.
* Sanity checks: the implied true cohort gives a true CFR of 675/1 830 = **36.9%**
  (38.2% at ×1.00) against the reported crude 47.0%, the expected direction (cases
  worse ascertained than deaths); and the reported 7-day-equivalent flow times the
  imported multipliers (1 500 / 571) sits inside the range above.
* **Uganda: 0**, its expected week-33 true cohort being zero.

---

## 6. Main uncertainties

1. **The anchor's coverage of the week remains the largest single term, but is
   smaller than last week.** Horizon 0 is measured as of 2026-08-15, i.e. 6 of 7
   report-days; the convention choice (as-of-anchor vs as-of-week-end) moves DRC
   cases' horizon 0 by 0.018 and deaths' by 0.042 (§5). Unlike last week there is
   no SitRep dating ambiguity to add on top.
2. **No observable reporting triangle.** INSP has still never revised a past
   report-date value (§3.2 — this week the diff is purely additive), so the routine
   delay cannot be fitted in-outbreak and is imported from four cited DRC EVD
   studies whose responses differ in maturity from this one. The 90% intervals
   span roughly a factor of two in the mean delay, but the *shape* (one wide
   lognormal standing in for a mixture over Ituri's core zones, the North Kivu
   urban zones and the Haut-Uélé / Tshopo / Bas-Uélé extensions) remains an
   approximation that will understate both the very short and the very long tails.
3. **The harmonisation channel is episodic and its timing is a guess.** Three
   consecutive clean weeks mean an unusually large pending backlog, and the
   4–5-week cadence points at 19–26 August, i.e. horizon +1 for this cohort. If it
   fires then and reaches into week 33, `+1` is understated; if it slips past
   13 September, the `+4` residual is overstated by up to ~0.04 for cases. Dumps
   can also be **negative** — Haut-Uélé's 12 August harmonisation net *removed*
   about two cases.
4. **`alpha` is an imported input, not an estimate of this note, and every
   reported fraction scales with it.** It is same-day and same-anchor this run
   (2026-08-15), which removes the staleness concern, but its vintage-to-vintage
   drift in this pipeline (DRC cases 0.400 → 0.434 → 0.440 → 0.439; deaths
   0.550 → 0.621 → 0.625 → 0.640) has at times been comparable to a whole week's
   late-report budget, and an upward revision moves mass from "never reported"
   into "recoverable", not the reverse — this week's death revision did exactly
   that, lowering `still_unreported_+4` for deaths by 0.013 on its own. A
   cross-check: the parallel restricted-data pipeline
   (`forecasts/all/underreporting/2026-08-18_full.csv`, same anchor) gives
   **0.392** for DRC cases and **0.577** for deaths — 0.05–0.06 lower, which
   would raise `still_unreported_+4` by roughly the same amount and lower Σ late
   slightly. That pipeline's figure was **not** used, to keep the bridge
   internally consistent with this pipeline's permanent-undercount estimate.
5. **Testing scale-up cuts both ways, and hard this week.** National throughput
   rose ~30% and the alert net widened to 1 730 alerts/day, which shortens the
   current cohort's delay — but it also surfaces older cases (a third of Ituri's
   confirmations on 14–15 August were post-mortem), which inflates apparent
   current-week flow and would, if mis-attributed, make the current week look more
   complete than it is. This is the main reason the case-delay median was moved
   only 0.2 d.
6. **Strikes, saturation and insecurity are a live, asymmetric downside for +1.**
   The Kasenyi CTE's non-reporting strike (12 Aug), the six Haut-Uélé control
   points silenced by a pay strike (15 Aug), CTE occupancy of 186–200% at Bambu and
   Nizi, and continuing attacks/refusals around burial teams could delay both the
   fast treatment-centre death channel and the swabbing pipeline in exactly the
   week where most backfill is expected.
7. **Deaths' occurrence date is itself uncertain, and `w_fast` is the single most
   influential death parameter.** A community death is often dated by its alert or
   swab, and WHO's 8-day median onset-to-death interval means much of the death
   cohort is ascertained through the case pipeline. Moving `w_fast` from 0.35 back
   to 0.29 would raise deaths' horizon 0 by roughly 0.02–0.03; the observed weekly
   series (28–33% in week 32, 34–53% in week 33) is volatile enough that this is a
   real possibility.
8. **Three provinces are structurally unmeasured.** Tshopo transmitted no alert
   data on 13–15 August, Bas-Uélé has never reported since becoming affected on
   12 August, and Haut-Uélé went dark for a whole day. Their case volumes are
   small (1–12/day) but their delays are the longest, and none of that is in the
   observed within-week series.
9. **Uganda is conditional and thinly evidenced.** Its estimate rests on one
   observed 6-day onset→confirmation interval, a dashboard frozen for 21 days and a
   lapsed publication cadence; the 90% interval for horizon 0 (0.812–0.995) is
   wide on purpose, and the implied counts are zero.

---

## 7. Relation to permanent underreporting (kept separate)

This note estimates **recoverable delay**: of the week-33 true cohort, the share
missing from the reports in hand that will arrive **later** as late reports. It is
not the permanent undercount, and it is not a four-week count forecast.

* The **bridge** is `still_unreported_fraction` at **+4**: DRC cases **0.610**,
  DRC deaths **0.427**, Uganda cases 0.165, Uganda deaths 0.380 — the share still
  missing once four weeks of backfill have run.
* By construction that residual is anchored to the separately estimated permanent
  undercount through `alpha` (1 − α = **0.561** for DRC cases, **0.360** for DRC
  deaths, `forecasts/underreporting/2026-08-18_full.csv`), plus the sliver of the
  delay distribution and the harmonisation channel that lands **after** +4 (the
  ">+4" column of §4.1: 0.112 of ever-reported cases and 0.104 of ever-reported
  deaths, i.e. 0.439 × 0.112 = 0.049 and 0.640 × 0.104 = 0.067 of the true
  cohorts). The residual therefore exceeds 1 − α by exactly that sliver, and
  legitimately so: some genuinely recoverable reports arrive after 13 September.
  (0.561 + 0.049 = 0.610 for cases; 0.360 + 0.067 = 0.427 for deaths.)
* Read together: for DRC cases, ~4% of this week's true cases are in the reports
  we have, ~35% will arrive as late reports by 13 September, and ~61% remains
  missing at that point — of which the large majority is the permanent undercount
  rather than slow reporting. For DRC deaths the recoverable and non-recoverable
  halves are now almost exactly equal, with recovery marginally ahead
  (0.438 / 0.427), which is the practical
  difference between a case pipeline that depends on laboratory confirmation and a
  death pipeline that also depends on retrospective attribution — a pipeline that
  got measurably faster this week as more deaths occurred inside treatment centres.
