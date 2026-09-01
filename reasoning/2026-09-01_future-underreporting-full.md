# Reporting-delay / backfill nowcast — most recent reporting week
## 2026 Bundibugyo virus disease outbreak, DR Congo (+ cross-border Uganda)

| field | value |
|---|---|
| `forecast_date` | **2026-09-01** |
| `current_week_ending` | **2026-08-30** (ISO week 35, Mon 2026-08-24 → Sun 2026-08-30) |
| `anchor_date` | **DRC 2026-08-30** (last reporting day present in the repo = INSP SitRep N° 108, reporting day 2026-08-30, published 2026-08-31); **Uganda 2026-07-28** (dashboard as-of date, frozen) |
| affected countries | **DRC** (active transmission; 60 of 151 health zones in six provinces). **Uganda** retained per task, but has **no active transmission** — MoH declared the outbreak over 2026-07-28 and **WHO declared Uganda Ebola-free on 27 August 2026**, inside this cohort week (§2). France / Germany excluded (single imported / medevac cases, no local transmission). |
| horizons | `+1` 2026-09-06 · `+2` 2026-09-13 · `+3` 2026-09-20 · `+4` 2026-09-27 |
| output | `forecasts/future_underreporting/2026-09-01_full.csv` (36 rows = 18 per country) |
| model | `reasoning/2026-09-01_future-underreporting-full_model.py` (seed 20260901, 400 000 draws) |
| self-check | `reasoning/2026-09-01_future-underreporting-full_check.py` — **88 checks, ALL PASSED** |

**What is estimated.** For the cohort of **true occurrences** falling in the week
ending 2026-08-30 (symptom onset for cases, date of death for deaths):
`unreported_this_week` = share not in that week's reports as of the anchor;
`late_report_fraction` = incremental share arriving as **late reports** in each of
the following four weeks; `still_unreported_fraction` = cumulative share still
missing. This is **recoverable reporting delay / backfill**, not the permanent
undercount, and it is not a four-week count forecast. The `+4` residual is the
*bridge* to the separately estimated permanent undercount (§7).

**Headline (medians, fractions of the week-35 TRUE cohort).**

| country | metric | `unreported_this_week` (90%) | Σ late `+1..+4` | `still_unreported_+4` (90%) |
|---|---|---|---|---|
| DRC | cases | **0.944** (0.899–0.974) | 0.314 | **0.630** (0.514–0.736) |
| DRC | deaths | **0.828** (0.750–0.890) | 0.406 | **0.422** (0.315–0.535) |
| Uganda | cases | **0.971** (0.816–0.995) | 0.817 | **0.154** (0.057–0.312) |
| Uganda | deaths | **0.985** (0.892–0.995) | 0.612 | **0.373** (0.220–0.545) |

> **Read horizon 0 with care this week.** For the first time in this series of
> vintages the current reporting week is **complete** — all seven of its
> report-days are in the repo (`cut_0 = 6`, against `cut_0 = 5` in the four
> previous runs). Horizon 0 is therefore **not** directly comparable with earlier
> vintages; `still_unreported_+4` is (it is invariant to the convention). On the
> previous vintages' `cut_0 = 5` convention this week's numbers would be
> **0.962** (DRC cases) and **0.869** (DRC deaths) — see §5.

---

## 1. Sources

### 1.1 In-repo numerical time series (all outbreak figures trace here)

| file | what is used |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | national cumulative confirmed cases / deaths / recoveries and suspected-case indicators by report date, **2026-05-14 → 2026-08-30**. Correctly-mapped week-35 rows used as-is: **08-26 (5 794 / 2 786)** and **08-28 (5 945 / 2 862)**. |
| `data/processed/DRC_numerical_data_daily_metadata.json` | provenance. `github` block: <https://raw.githubusercontent.com/INRB-UMIE/BDBV2026-Data/main/data/insp_sitrep/processed/>, `latest_date` **2026-08-28**, `latest_value` **5 945 / 2 862 / 1 327**. `insp_fallback` (the anchor row): SitRep **N° 108**, <https://insp.cd/sitrep-n108-mvebdb-30-08-2026/>, PDF <https://insp.cd/wp-content/uploads/2026/08/SitRep_MVEBDB_108_30_08_2026.pdf>. `insp_gap_fallbacks` supply 08-27 (**N° 105**, <https://insp.cd/sitrep-n105-mvebdb-27-08-2026/>) and 08-29 (**N° 107**, <https://insp.cd/sitrep-n107-mvebdb-29-08-2026/>). |
| `data/processed/uganda/numerical_data_uganda_cases.csv`, `..._numerical_values.csv`, `..._metadata.json` | Uganda: **0 new confirmed cases every day 2026-06-22 → 2026-07-28** (57 zero-days); 20 cumulative confirmed, 2 deaths, 18 recoveries, **0 contacts under follow-up**, 5 465 travellers screened. `dashboard_as_of_date` **2026-07-28**; `dashboard_updated_relative` **"Updated 35 days ago"** (a five-week lapse). `latest_total_persons_tested` is **3 525, unchanged from the previous vintage** — so unlike last week, **no retroactive edit of the frozen dashboard is observed this run** (§3.6). |
| `forecasts/underreporting/2026-09-01_full.csv` | the separately estimated permanent undercount, imported as `alpha` (§4). **Same forecast date and same anchors** as this note (DRC 2026-08-30, Uganda 2026-07-28). |

**Four data-quality defects in the current CSV vintage had to be repaired.** All
are asserted (not assumed) by the check script, and every replacement value is
quoted verbatim in `data/spread-summaries/spread_summary.json`, i.e. traced to
the INSP SitRep itself rather than to an aggregator. The `insp_gap_fallbacks`
block of the metadata shows the mechanism: the parser writes the grid values it
finds into the columns in a fixed order, so when an indicator is missing the rest
shift left.

1. the **2026-08-27** row carries the confirmed-death value **2 824** in the
   *cases* column and has no case value at all (SitRep N° 105: **5 863** cases);
2. the **2026-08-29** row carries the death value **2 911** in the *cases* column
   (SitRep N° 107: **6 041** cases);
3. the **2026-08-30** row (the anchor) carries the cumulative **case** value
   **6 100** in the *recovered-cases* column and the day's **39 new deaths** in
   the *cases* column (SitRep N° 108: **6 100 cases / 2 950 deaths**);
4. `national_cumulative_suspected_cases` has not advanced since 2026-08-04, so
   the suspected-case channel contributes nothing this week.

The repaired series is confirmed by an independent identity: the announced daily
new confirmations and the announced daily deaths each sum **exactly** to the
cumulative advance across week 35 (§3.1), which no mis-mapped column could do.

### 1.2 In-repo qualitative summaries (the reporting-dynamics signal)

| file | reporting-dynamics content used |
|---|---|
| `data/context-summaries/context_summary.json` (209 records; INSP reporting days to **2026-08-30**, Africa CDC to **2026-08-28**) | the growing unallocated-death queue (280 → 314 → 329); the daily contact-follow-up and alert series for 23–30 Aug; the point-of-entry reporting-completeness log; the standing INSP data-quality footnotes. |
| `data/spread-summaries/spread_summary.json` (76 records; INSP reporting days to **2026-08-30**) | SitRep-level national cumulative totals and daily new confirmations/deaths for **N° 101–108 (23–30 Aug)** with the community / treatment-centre split of every day's deaths; **WHO external situation report 14 (data as of 2026-08-16)**, still the newest; the three health-zone extensions of the week. |
| `data/npi-summaries/npi_summary.json` (160 records, to **2026-08-30**) | provincial laboratory throughput, positivity and the living/deceased split of confirmations 26–30 Aug; Ituri death-alert and post-mortem-swab counts; decontamination coverage; the strike log. |
| `data/pharma-summaries/pharma_summary.json` (82 records, to **2026-08-30**) | bed capacity and occupancy by province 25–30 Aug; admissions, exits, recoveries; the explicit publication convention ("for 30 August 2026 (reported 31 August 2026)"). |
| `data/web_research/{other_findings,effectiveness,flexible,acceptance}_summary.json` | external cross-checks on `alpha` only, and the WHO end-of-outbreak declaration for Uganda — see §1.4. |
| `data/raw/bdbv2026_mobility_data/README_bdbv2026_mobility_data.md` + `manifest.json` | structural detection-lag context. **Snapshot unchanged for the fifth consecutive run** (`checked_at` 2026-07-27T00:18:32Z, same 68-file hash `62c051…`), so it contributes structure, not new temporal signal. Relevant this week because the three new health zones sit on cross-border axes: **Mutwanga/Mpondwe 7 326 passengers/week**, Kamango/Busunga 9 158, Mahagi/Goli 4 150, Aru/Vurra 3 964, Ariwara/Odramacaku 3 137 (`cross_border__poe_passengers__static.csv`). |
| `reasoning/2026-08-25_future-underreporting-full.md` | prior, updated (not copied); parameter-by-parameter deltas in §6, ex-post calibration in §3.1. |

### 1.3 Method and delay-parameter sources from the web (methods only)

Every item below was **fetched or verified in this run (2026-09-01)**; no
current-outbreak figure comes from the web and no delay parameter is recalled
from memory.

| source | used for |
|---|---|
| McGough SF, Johansson MA, Lipsitch M, Menzies NA. **Nowcasting by Bayesian Smoothing (NobBS)**. PLOS Comput Biol 2020;16(4):e1007735 — <https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1007735> (fetched 2026-09-01) | model skeleton. Verified verbatim: the goal is "estimates for the total number of cases eventually reported, N_t, based on an incomplete set of observed cases with delay d, n_{t,d}"; right truncation means "at week t = T, only the cases reported with delay d = 0 are observable; cases reported with longer delays will be known in future weeks"; the intensity is "a simple log-linear equation where α_t represents the true epidemiologic signal for week t and β_d as the probability of reporting with delay = d", with "a Dirichlet prior of length D" on β_d; D "can be fixed at some value D thought to represent a very long delay". |
| Charniga K, et al. **Best practices for estimating and reporting epidemiological delay distributions**. PLOS Comput Biol 2024;20(10):e1012520 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC11516000/> (fetched 2026-09-01) | verbatim: "We recommend always analyzing delay distributions as forward distributions and accounting for potential biases (i.e., censoring and right truncation)"; "Not accounting for right truncation can lead to underestimating the mean delay"; "Epidemiological data are almost always doubly interval-censored due to discretization of the end points" (hence the **+0.5-day** continuity correction on daily-censored endpoints); "Do not adjust for right truncation and dynamical bias at the same time early in an outbreak as doing this can lead to overadjustment" — so the growth tilt is applied **only** to occurrence-day weights *inside* the cohort week. |
| **Nowcast-It: a practical toolbox for real-time adjustment of reporting delays in epidemic surveillance** — <https://pmc.ncbi.nlm.nih.gov/articles/PMC12737790/> (fetched 2026-09-01) | (i) "Weekly time intervals are mostly used as a compromise between maximizing temporal resolution and reducing reporting irregularities in batch-reported daily counts and inaccuracies in retrospectively ascertained dates of onset" → weekly cohort with daily occurrence weights; (ii) the moving window *m*, because "it is more likely for the reporting patterns to be similar (stationary) across few weeks or days than across the entirety of the epidemic period" → the delay is calibrated on the most recent weeks only; (iii) for jumps that could be either disease or reporting, the guidance is to exclude or replace ("replacing the last data point with the running median of the previous three data points") → the harmonisation channel is modelled **separately** (`q`, `H_k`) rather than force-fitted; (iv) prediction limits are derived "by assuming non-stationary reporting delay probabilities". |
| **baselinenowcast** (epinowcast), post of **17 August 2025** — <https://www.epinowcast.org/posts/2025-08-17-baselinenowcast/> (fetched 2026-09-01) | verbatim: it "implements an empirically-driven chain ladder nowcasting method" that "uses historical reporting patterns to estimate not-yet-reported cases" and requires a "reporting triangle" where "rows are 'reference times' … and columns are reporting delays". Cited for the *negative* result: that input does not exist for this outbreak (§3.2), which is why the delay PMF is specified rather than estimated, and why the authors' advice on "tuning it for your context" is implemented as evidence-driven parameter setting. |
| Chowell G, et al. **Analyzing and forecasting the Ebola incidence in North Kivu, DRC, 2018–19 in real time**. Epidemics 2019;27:123–31 — <https://www.sciencedirect.com/science/article/pii/S1755436519300234> (publisher page again returned HTTP 403 to the fetcher; parameters re-verified 2026-09-01 by web search of the same article) | central **mature-response** anchor: Weibull onset→report **mean 11.7 d (95% CI 11.6–11.7), sd 7.0 d (6.9–7.1)**. Implied (computed here): shape 1.72, scale 13.1, median 10.6 d, F(7 d)=0.29, F(14 d)=0.67, F(21 d)=0.89. |
| Tariq A, Roosa K, Mizumoto K, Chowell G. **Assessing reporting delays and the effective reproduction number: the Ebola epidemic in DRC, May 2018–January 2019**. Epidemics 2019;26:128–33 — <https://www.sciencedirect.com/science/article/pii/S175543651830166X> (publisher 403; re-verified 2026-09-01 by web search) | delay **trajectory**: an **81.1% decline** in the average reporting delay from May 2018 to September 2018, with the **last four epidemic weeks at 1.7 weeks (95% CI 1.6–1.9)**. Lower bound of the plausible range for a maturing response. |
| Mizumoto K, et al. **Spatial variability in the reproduction number of EVD, DRC, Jan–Sep 2019**. Eurosurveillance 2019;24(42):1900588 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC6807257/> (fetched 2026-09-01) | verbatim: "a decline in the reporting delay from an average of **25.7 (CI: 17.4–36.04) days in February 2019 to 11.02 (CI: 10.28–11.8) days in September 2019**" — brackets an **active-wave** response, the upper end of the plausible range. |
| Vossler H, Akilimali P, Pan Y, KhudaBukhsh WR, Kenah E, Rempała GA. **Analysis of individual-level data from the 2018–2020 Ebola outbreak in DRC**. Sci Rep 2022;12:5534 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC8972744/> (fetched 2026-09-01) | verbatim: "Removal defined as either a death/recovery at home or transfer to an Ebola treatment center (ETC)", and "the average removal time was statistically different with the shortening of the removal time from wave 1 to wave 3 by an average of 1.4 days (from 6 days in wave 1 to 4.6 days in wave 3)". Used as a **floor** on the front end of the case delay. |
| Atkins KE, et al. **Under-reporting and case fatality estimates for emerging epidemics**. BMJ Open 2015 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC4707560/> (fetched 2026-09-01) | case and death completeness differ **and differ in direction by setting**: "confirmed Ebola cases are 72–95% more likely to be reported than confirmed deaths" in Sierra Leone and 7–20% in Guinea, whereas in Liberia "confirmed Ebola deaths are 55–64% more likely to be reported than confirmed cases". Justifies separate PMFs and separate `alpha` per metric, and the fact that Uganda's ordering is the reverse of DRC's. |
| **NEW THIS RUN** — Ilunga Kalenga O, et al. **Evaluation of Early Warning, Alert and Response System for Ebola Virus Disease, DRC, 2018–2020**. Emerg Infect Dis 2021;27(12) — <https://wwwnc.cdc.gov/eid/article/27/12/21-0290_article> (fetched 2026-09-01) | why back-end (laboratory / investigation) gains buy less delay reduction than they appear to: verbatim, "An investigation was initiated within 2 hours from the time of alert for 188,184 (96.6%) alerts", "the median time from alert transmission to the arrival of the investigation team on site was 11 minutes (IQR 10–15 minutes)", but "approximately 92% of our alerts did not meet the suspected case definition because of a time lag of days between symptom onset, on which the alert launch was based, and the symptoms that were actually present in these patients during investigation", and EWARS required "242 alerts notified and 38 alerts validated for each case detected". **The binding delay is the onset→alert front end, not the laboratory back end** — this is the reason the case-delay median is *not* nudged down on this week's laboratory improvements. |

### 1.4 External figures used only as directional cross-checks

Recorded in `data/web_research/other_findings_summary.json`, not used as inputs:
WHO's "two to four times official figures" (STAT/AP, 22 July 2026); Africa CDC's
**Yap Boum: only 30–40% of cases have been detected** (AP via The Canadian Press,
**21 August 2026**, <https://www.thecanadianpressnews.ca/health/here-s-data-that-shows-congo-s-ebola-outbreak-is-on-track-to-surpass-history/article_27e1e5fb-74c0-5050-9397-1b20e6f4b66e.html>).
Both are unchanged since last week; the imported DRC case `alpha` of **0.420**
still sits just above the top of Boum's stated range.

Uganda's status is also from this file (record 10): WHO declared Uganda
Ebola-free, most consistently dated **27 August 2026** — Euronews
(<https://www.euronews.com/health/2026/08/27/who-declares-uganda-ebola-free-after-42-days-without-new-cases>)
and AFP via Medical Xpress
(<https://medicalxpress.com/news/2026-08-declares-uganda-ebola-free.html>), both
27 Aug, with AFP quoting WHO's 42-day arithmetic from the 16 July discharge; the
file notes that Al Jazeera gives 26 and 31 August in two separate stories, and
flags the discrepancy as unresolved. The date matters here only because it falls
**inside the cohort week**.

---

## 2. Frame

**DRC — active, still expanding geographically, reported flow declining.** INSP
SitRep N° 108 (reporting day 2026-08-30): **6 100 confirmed cases, 2 950
confirmed deaths (crude CFR 48.4%)**; **60 of 151 health zones** in six provinces
(Ituri 28/36, North Kivu 15/34, Haut-Uélé 6/13, Tshopo 7/23, South Kivu 1/34,
Bas-Uélé 3/11). **Three extensions occurred inside week 35**: **Ganga
(Bas-Uélé) on 24 August** (58th zone) and **Biena and Manguredjipa (North Kivu)
on 26 August** (59th and 60th).

The newest WHO external situation report in this snapshot is still **report 14
(data as of 2026-08-16)** — **no report 15 is present**, exactly as report 13 was
absent last week. Report 14 records 5 021 cases and 2 378 deaths, states that the
outbreak "has not yet entered a clear declining phase", that it is the **largest
Bundibugyo virus disease outbreak ever recorded and the second-largest Ebola
disease outbreak on record**, and gives a sharply divergent 21-day provincial
comparison: **Ituri −4.8% cases and −12.6% deaths**, but **North Kivu +72.4% and
+82.1%**, **Haut-Uélé +156.4% and +100.0%**, **Tshopo +80.0% cases**. That
assessment is now two weeks stale but it is the only authoritative one available,
and the week-35 geography (all three new zones outside Ituri) is consistent with
it.

**Uganda — retained in the CSV, but no active transmission, and now formally
closed.** The Ministry of Health declared the outbreak over on 2026-07-28 and
**WHO declared Uganda Ebola-free on 27 August 2026** (§1.4) — i.e. on the Thursday
of this cohort week. The dashboard has been frozen at 2026-07-28 for five weeks.
Uganda's 18 rows are therefore an explicitly **conditional re-introduction-
detection profile**: *if* a BDBV occurrence had happened in Uganda in week 35
under the current post-declaration regime, this is how it would be reported. Its
expected week-35 true cohort is **zero**, so implied late counts are **0**. The
regime is not vacuous — Africa CDC repeats that Mahagi, Aru and Ariwara require
sustained cross-border readiness even with Uganda's outbreak declared over, and
the DRC-side zones on the Uganda axis (Mutwanga on Mpondwe; Beni, Butembo, Katwa,
and now Biena and Manguredjipa in North Kivu) are all actively transmitting.

**Excluded and noted:** **France** (single imported confirmed case, notified
2026-06-24, discharged 2026-07-04, no secondary transmission) and **Germany**
(single medically evacuated humanitarian worker). Both are single imported /
medevac events without local transmission; neither has a health-zone-level
transmission record in `spread_summary.json`.

**Current week and anchor — the structural change of this vintage.** ISO week 35
= Mon 2026-08-24 → Sun 2026-08-30; `current_week_ending = 2026-08-30`. Unlike
every previous vintage of this note, **the week is complete**: INSP SitReps
N° 102 (24 Aug) through N° 108 (30 Aug) are all present, one per reporting day,
and `pharma_summary.json` states the publication convention explicitly ("INSP
reported for 30 August 2026 (reported 31 August 2026)"). So **`cut_0 = 6`**
(Sunday, index 6 counting Monday = 0), against `cut_0 = 5` in the vintages of
07-28, 08-04, 08-11, 08-18 and 08-25. Horizon 0 is measured **as of the anchor**,
the same convention as before; what changed is that the anchor now coincides with
the week's end. §5 gives the `cut_0 = 5` counterfactual so the vintages can still
be compared.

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
| 34 | 08-17 … 08-23 | 08-23 | 563 | 302 | 0.536 |
| **35** | **08-24 … 08-30** | **08-30 (day 7 of 7)** | **516** | **270** | **0.523** |

**Ex-post calibration of the previous vintage.** Last week's note observed 6 of
week 34's 7 report-days (493 cases / 264 deaths) and projected the 7-day
equivalent at ≈ **560 cases / 308 deaths**. The week closed at **563 / 302**: the
truncation adjustment was **0.5% low on cases and 2.0% high on deaths**. Across
three vintages the errors are 1.6% low / 3.8% low, 2.8% high / 0.3% low, and
0.5% low / 2.0% high — unbiased at the few-per-cent level in both directions.
This is the only out-of-sample check this pipeline can make on itself, and it now
has three independent passes.

**Week-35 daily reconstruction** (all from `spread_summary.json`, SitReps
N° 101–108):

| reporting day | cum. cases | Δ | cum. deaths | Δ | community PM-swab deaths | treatment-centre deaths |
|---|---|---|---|---|---|---|
| 08-23 (Sun) | 5 584 | — | 2 680 | — | 16 | 22 |
| 08-24 (Mon) | 5 656 | +72 | 2 715 | +35 | 18 | 17 |
| 08-25 (Tue) | 5 713 | +57 | 2 744 | +29 | 11 | 18 |
| 08-26 (Wed) | 5 794 | +81 | 2 786 | +42 | 35 | 7 |
| 08-27 (Thu) | 5 863 | +69 | 2 824 | +38 | 23 | 15 |
| 08-28 (Fri) | 5 945 | +82 | 2 862 | +38 | 24 | 14 |
| 08-29 (Sat) | 6 041 | +96 | 2 911 | +49 | 41 | 8 |
| 08-30 (Sun) | 6 100 | +59 | 2 950 | +39 | 19 | 20 |

**Both metrics reconcile exactly.** 72+57+81+69+82+96+59 = **516** = 6 100 −
5 584, and 35+29+42+38+38+49+39 = **270** = 2 950 − 2 680. No day's total exceeds
its announcement, so there is **no identifiable retrospective content anywhere in
week 35, for either metric**. Week 34's deaths also reconciled exactly, but its
cases still carried two retrospective additions (the Tshopo harmonisation of
19 August and the Haut-Uélé data correction of 22 August, 2 of 563 = 0.4%); week
35 carries none.

**The reported flow has now fallen for two consecutive complete weeks:**
640 → 563 (**×0.880**) → 516 (**×0.917**) for cases and 367 → 302 (**×0.823**) →
270 (**×0.894**) for deaths. Unlike last week, this is a full-week-to-full-week
comparison with no truncation adjustment in it, and unlike last week the anchor
day is not a degraded reporting day (30 August: 1 628 alerts of which 94.7%
verified; 311 Ituri samples; 83.7% point-of-entry report completeness — all
mid-range for the week).

Two cautions against reading it as a clean incidence decline remain. First, all
three of the week's new health zones are **outside Ituri**, and WHO's last
published 21-day breakdown had Ituri falling while North Kivu, Haut-Uélé and
Tshopo accelerated. Second, and more directly relevant here, **the composition of
confirmations shifted toward the slowest ascertainment channel** (§3.5), which
mechanically lengthens delays and therefore *depresses* the apparent current-week
flow. The growth prior is centred above the observed decline accordingly (§4).

### 3.2 The report-date series is still never revised — so backfill must be measured from the narrative

INSP publishes a **report-date** cumulative that only moves forward. As in the
2026-08-25 vintage, this run is forbidden to use git, so the "no past date is
ever revised" finding of the four earlier vintages could not be re-verified
against the previous CSV snapshot; it is carried forward as a documented prior
and flagged in §6. The consequence for method stands either way: **a reporting
triangle is not observable in the numerical data** — exactly the input
`baselinenowcast` and NobBS require — and realised backfill of an *occurrence*
week cannot be read off the series, because late reports appear as increments on
later report dates, indistinguishable from current flow. It must be measured from
(i) WHO's explicit batch quantification, (ii) INSP's onset-curve completeness,
and (iii) the footnoted retrospective additions — §3.3–§3.5 — with the routine
delay anchored on the cited DRC EVD literature rather than fitted.

### 3.3 The batch/harmonisation channel: no dump for a **fifth** consecutive week, and now clearly overdue

> **WHO external situation report 11 (data as of 2026-07-26):** of the **839
> additional confirmed cases and 470 additional confirmed deaths** reported since
> 19 July, **272 cases and 174 deaths were identified through retrospective data
> reconciliation (batch reporting)** and "therefore do not necessarily represent
> new infections or deaths that occurred during the reporting period".

> **WHO external situation report 12 (data as of 2026-08-02):** the much smaller
> increases are attributed to **"the absence of the large retrospective data
> reconciliation that had inflated the previous week's rise"**.

**Neither report 13 nor report 15 is present in this snapshot**, and report 14
(data as of 16 Aug) contains no new batch quantification. So 272/174 remains the
only authoritative measurement of the batch channel, and the 22-July single-day
consolidation (**+369 cases / +236 deaths**, CSV 07-21 → 07-22) the only
directly-observed dump.

Arithmetic:

* batch share of week-30 case reports = **272/839 = 0.324**; deaths **174/470 = 0.370**;
* de-batched week 30 = 567 cases / 296 deaths;
* **weeks 31–35 are all clean for cases**, and week 35 is clean for **both**
  metrics with a zero residual (§3.1);
* **the unallocated Ituri treatment-centre death queue keeps growing**: confirmed
  deaths that occurred in Ituri treatment centres and are still "to be allocated"
  by health zone ran **233 (22 Aug) → 280 (25 Aug) → 314 (29 Aug) → 329
  (30 Aug)**. That is **+96 across 23–30 August against ~121 treatment-centre
  deaths announced over the same days** — again, roughly four-fifths of the
  week's treatment-centre mortality entered the *national* count without being
  attributed. Africa CDC's briefs on the data of 27 and 28 August explicitly call
  for discordant or "unventilated" data to be reconciled quickly. National death
  counting is fast; death *attribution* is not.

**Five consecutive clean weeks mean five cohorts' harmonisation backlog is
pending.** The observed cadence is 28 May → 16 June → 22 July (Africa CDC records
"one additional case and 25 deaths added as backlog data on 16 June"), i.e.
roughly 4–5 weeks. **39 days had elapsed by the anchor (30 August) and 41 by the
forecast date.** Last week's note put the next reconciliation in 26 August –
5 September; 26–30 August passed without it, so the window is now roughly
**31 August – 10 September**, straddling **+1** (week ending 09-06) and **+2**
(09-13) of *this* cohort.

Recalibrating `q` on the **current** reporting volumes:

| accumulation window | cases reported | q from WHO's 272 | q from the 22-Jul dump (369) | deaths reported | q from WHO's 174 | q from the dump (236) |
|---|---|---|---|---|---|---|
| 4 wk (wk32–35) | 2 298 | 0.118 | 0.161 | 1 243 | 0.140 | 0.190 |
| 5 wk (wk31–35) | 2 838 | 0.096 | 0.130 | 1 513 | 0.115 | 0.156 |

→ priors **q(cases) = 0.128** and **q(deaths) = 0.152**, essentially unchanged in
level from last week's 0.130 / 0.155 (the denominators grew as the pending pool
deepened, and the two effects offset), but with the Beta concentration
**loosened** from 45/42 to **40/38**. That widening is the honest response to the
fifth clean week: it is genuinely ambiguous whether five clean weeks mean an
unusually large pending backlog about to land, or that INSP's continuous DHIS2
cleaning has replaced the episodic dump altogether. The check script confirms
0.128 and 0.152 each lie inside their calibration brackets ([0.096, 0.161] and
[0.115, 0.190]).

### 3.4 Right-truncation of the current week

* **Mechanical truncation is at its minimum for this series.** The anchor covers
  **7 of 7** report-days (`cut_0 = 6`). But a complete *report* week is not a
  complete *occurrence* week: with a routine onset→report delay whose median is
  ~9.4 d, an occurrence on Sunday 30 August has an availability window of 0.5 days
  and one on Monday 24 August has 6.5 days. The model's median routine CDF at
  `cut_0` is **0.157** for cases and **0.319** for deaths — i.e. even with every
  report-day in hand, only about one in six of the cohort's *eventually-reported*
  cases could physically be in print.
* **Both authorities flag the most recent period incomplete.** INSP carries
  standing footnotes that figures "are liable to change after harmonisation of
  data across the levels of the health pyramid", that **deaths among confirmed
  cases are underestimated because diagnostic confirmation is late** (since
  25 May), and that "the fluctuations of an epidemic curve showing sustained
  transmission … must be interpreted with caution because of notification delays
  and the progressive consolidation of the data", with "the most recent period of
  the curve … explicitly flagged as potentially incomplete". WHO shades the most
  recent epidemiological week in reports 11 and 12.
* **Occurrence-date completeness has still not been re-measured — now four weeks
  stale.** The most recent published measurement remains that for the data of
  **3 August**: INSP's symptom-onset curve rests on **3 066 confirmed cases with
  vital status and date of symptom onset** against a cumulative of 3 874 ⇒ onset
  coverage **79.1%** (demographic pyramids 3 415, 88.2%). On 27 July: onset
  2 567/3 360 = **76.4%**, notification-week 2 931/3 360 = 87.2%, mortality
  pyramid **864 confirmed deaths (58.1%)**. **No newer measurement appears in
  this snapshot**, so the working assumption remains ~79–83% onset coverage
  improving ~2–3 points a week. The 58.1% mortality-pyramid figure is the direct
  evidence that **death attribution backfills more slowly than case counting**,
  and §3.3's 233 → 329 queue is this week's confirmation of it.
* **Whole pillars and provinces are still intermittently invisible inside the
  week.** Alerts were recorded in only **five of the six affected provinces** on
  25, 26, 29 and 30 August; **Haut-Uélé reported no contact-follow-up data at all
  on 25 August**; **11 Ituri health zones failed to transmit contact-follow-up
  data on 24 August** (six on 23 August); point-of-entry reporting completeness
  ran **80.1% (24 Aug), 81.9%, 83.2%, 89.5%, 84.8%, 80.8%, 83.7% (30 Aug)** with
  Bas-Uélé as low as **22.2%** and Haut-Uélé **36%**; only **1 of Ituri's 11**
  strategic crossings functioned without interruption on **every day** of the
  week. These are the day-level equivalents of the unobserved triangle cells.

### 3.5 Delay-shape evidence (fast lab catch-up vs long drag)

*Faster — all of it back-end:*

* **North Kivu positivity fell sharply on much higher volume.** New samples
  analysed / new positives, 26–30 Aug: 185/22, 185/13, 185/12, 157/28, 199/8 →
  **83 of 911 = 9.1%** on a mean of **182 samples/day**, against week 34's
  **107 of 791 = 13.5%** on 132/day. Falling positivity on rising volume is the
  one pattern that unambiguously means the net is widening faster than
  transmission.
* **Ituri positivity edged down** on flat volume: 152/52, 292/43, 358/66,
  342/61, 311/44 → **266 of 1 455 = 18.3%** (mean 291 samples/day) against week
  34's **350 of 1 765 = 19.8%** (294/day).
* **Alert volume rose ~21%.** Daily alerts 1 800, 2 371, 2 026, 2 033, 2 025,
  1 830, 1 628 (mean ≈ **1 959**) against week 34's 1 164–1 904 (mean ≈ 1 621);
  every validated suspected case was investigated on 24, 25, 26, 27, 28, 29 and
  30 August.
* **Ituri decontamination coverage of identified households improved** from
  **356/503 = 70.8%** (17–23 Aug) to **762/926 = 82.3%** (24–30 Aug), including
  165 of 173 on 25 August and 65 of 68 on 26 August.
* **Diagnostic decentralisation continued**: Tshopo's IMBOLO public-health
  laboratory equipment installed and JHPIEGO sampling kits delivered (26 Aug);
  Bas-Uélé now receiving and testing swabs locally at Buta on every day of the
  week; Tshopo isolation capacity up to 25 beds.
* **Ituri congestion stayed comfortable**: 49.9–56.4% occupancy of 978 beds all
  week.

**But the EWARS evaluation is why these gains are discounted** (§1.3): in the
2018–20 DRC response, investigation began within 2 hours for **96.6%** of 194 000
alerts and the median alert-to-arrival was **11 minutes**, yet ~92% of alerts
failed the case definition "because of a time lag of days between symptom onset …
and the symptoms that were actually present". The binding delay is
onset→alert, and none of the week's improvements touch it.

*Slower — and this week the front-end/composition signal dominates:*

* **The deceased-at-confirmation share rose sharply.** Living/deceased split of
  new confirmations:

  | | Ituri | North Kivu | combined |
  |---|---|---|---|
  | week 34 (17–22 Aug) | 102 / 350 = **29.1%** | 46 / 107 = **43.0%** | 148 / 457 = **32.4%** |
  | week 35 (26–30 Aug) | 92 / 266 = **34.6%** | 47 / 83 = **56.6%** | 139 / 349 = **39.8%** |

  A **+7.4-point** shift into the channel that, by construction, carries the
  longest onset→report delays: a case first ascertained by post-mortem swab
  cannot have been reported before the patient died. This is the single most
  important delay-relevant change of the week, and it is the reason the case
  delay is nudged **up** rather than down.
* **North Kivu treatment capacity went into over-saturation** just as the
  epidemic moved there: occupancy **103.9% (26 Aug) → 105.5% (27) → 107.3% (28)
  → 128.2% (30)** of 220 CTE/CT beds, with suspected cases of Butembo, Masereka,
  Vuhovi and Kalunguta isolated in facilities that are not treatment centres.
* **North Kivu decontamination collapsed**: **2 of 22** identified households on
  27 August (9%), **9 of 17** on 29 August, **4 of 14** on 30 August, and on
  26 August "no decontamination of the places of stay of confirmed cases was
  carried out and decontamination teams were lacking in the newly affected health
  zones".
* **Haut-Uélé is still testing far below need**: 33 positives among **103
  samples** across 26–30 August = **32.0%** positivity (including 11 of 11 =
  **100%** on 27 August).
* **Contact follow-up remains at or below threshold**: 80.9% (24 Aug), 84.6%,
  82.3%, 87.3%, 84.4%, 82.4%, 86.3% (30 Aug) — mean **84.0%**, essentially
  week 34's 83.9% — with **Bas-Uélé 48.2–63.3%** and **Haut-Uélé 57.4–78.6%** all
  week, INSP attributing it to insufficient dedicated teams. Africa CDC heads its
  briefs of 25–28 August "read the contact follow-up rate with caution".
* **Strikes and insecurity persisted or widened**: five to six Haut-Uélé points
  of control (Dusu, Apodo, Aungba, PK6 Niangara, Gossamu, Salisa) transmitted no
  data all week for non-payment; response teams were assaulted at Isiro and Pawa
  on 24 and 25 August; a Red Cross decontamination team was assaulted at Avenue
  Nganzi (23 Aug); two Ituri burial-team members were assaulted at Makabo and one
  died in a road accident (24–25 Aug); the Bundji cemetery road in Beni remained
  impassable every day 22–30 August; the Avakubi point of control was
  non-functional for security reasons.
* **Three more health zones became affected** (Ganga 24 Aug; Biena and
  Manguredjipa 26 Aug), all outside Ituri and all in the provinces with the
  thinnest confirmation capacity.

*Deaths specifically (structurally different, and moving the other way this week):*

* **Treatment-centre share of announced confirmed deaths FELL**: 17/35, 18/29,
  7/42, 15/38, 14/38, 8/49, 20/39 → **99 of 270 = 36.7%**, against week 34's
  **131 of 302 = 43.4%** on the matched full-week basis (and WHO's 37.2% for week
  30). Deaths inside a treatment or transit centre appear in the **same day's
  patient-movement table**, so this is the fast channel — and it shrank by
  6.7 points. The `w_fast` parameter follows it down (§4).
* **Post-mortem swab coverage improved** on the slow channel: Ituri swabbed 71 of
  86 death alerts (82.6%) on 25 Aug, 65 of 87 (74.7%) on 26 Aug, 66 of 98 (67.3%)
  on 27 Aug and 48 of 83 (57.8%) on 30 Aug — pooled **250/354 = 70.6%** against
  week 34's **281/445 = 63.1%**.
* **But post-mortem confirmation keeps being lost at the margins**: two bodies
  intercepted at Zunguluka could not be swabbed for security reasons (23 Aug);
  one at Mangina (24 Aug); only 1 of 3 intercepted bodies was swabbed (25 Aug);
  the body intercepted at Magambe was released by security before swabbing —
  **0% swabbed** (26 Aug); nine bodies could not be swabbed through community
  resistance on 30 August.
* **INSP's standing footnote** still says outright that confirmed-case deaths are
  underestimated because confirmation is late.

*Confounder — testing scale-up.* Scale-up simultaneously **accelerates** catch-up
for the current cohort and **surfaces older backlog**. The weekly case series
runs 567 (wk30, de-batched) → 540 → 579 → 640 → 563 → 516: ×0.95, ×1.07, ×1.11,
×0.880, ×0.917. Because ~35% of Ituri's confirmations and ~57% of North Kivu's
are now post-mortem, a materially larger share of each week's reports belongs to
earlier occurrence weeks than a month ago — which would make the current week
look *more* complete than it is. This is the main reason the harmonisation
channel is modelled separately and the growth prior is centred above the observed
decline.

### 3.6 Uganda

* 0 new confirmed cases every day **2026-06-22 → 2026-07-28**; 20 cumulative
  confirmed, 2 deaths, 18 recoveries, **0 contacts under follow-up** (all 831
  contacts completed 21 days by 13 July).
* **Outbreak declared over by the MoH on 2026-07-28 and by WHO on 2026-08-27.**
  Any later confirmed case is a **re-introduction**.
* Laboratory back end fast: mobile laboratories at **Bwera and Arua** with stated
  **turnaround under 24 h**, plus CPHL Wandegeya and UVRI Entebbe.
* Front end slow and purely passive: with **zero contacts under follow-up**, a new
  occurrence would be found by care-seeking or point-of-entry alerting. Uganda's
  own last case gives the only in-repo interval: onset **15 June**, entered Uganda
  19 June, isolated 20 June, confirmed **21 June** — **6 days onset→confirmation**;
  the second Ugandan case was treated for suspected malaria before deteriorating.
* Residual consolidation channel — **not directly observed this run**. Last week
  the frozen 2026-07-28 row's persons-tested figure had moved 2 482 → 3 525;
  this vintage it is **still 3 525**, so no new retroactive edit is visible. WHO
  also still carries **21 cases (20 confirmed + 1 probable) and 3 deaths** against
  the dashboard's 20 and 2, and The Independent (Uganda) reports the split as
  15 imported / 5 local. The small non-zero `q` is retained on that standing
  discrepancy but its concentration is loosened (40 → 36).
* **The publication cadence has now been lapsed for five weeks**
  (`dashboard_updated_relative` = "Updated 35 days ago"). The `cut_0 ~ U{1,…,5}`
  window of the previous runs is kept, with the probability of `cut_0 = 0` raised
  **0.10 → 0.15**. That is why Uganda's horizon-0 interval is very wide
  (0.816–0.995) and why its headline `unreported_this_week` is *higher* than
  DRC's despite a far better pipeline: for Uganda the number is about the
  **publication window**, not ascertainment — and 0.817 of it is recovered within
  four weeks, against 0.314 for DRC cases.

---

## 4. Model and delay PMF

Implemented in `reasoning/2026-09-01_future-underreporting-full_model.py`
(seed 20260901, 400 000 Monte-Carlo draws). Structure = the standard nowcasting
decomposition (occurrence intensity × reporting-delay PMF; NobBS), applied
**analytically to a single occurrence week** because no reporting triangle is
observable (§3.2). For horizon k with cut-off `cut_k` days after Monday
2026-08-24:

```
p_k = alpha * [ (1 - q) * E_u[ F_routine(cut_k - u + 0.5) ] + q * H_k ]

unreported_this_week    = 1 - p_0
late_report_fraction_+k = p_k - p_{k-1}
still_unreported_+k     = 1 - p_k
```

* **`cut_0 = 6`** for DRC (Sunday 2026-08-30 — the week is complete).
  `cut_k = 6 + 7k` for k = 1…4 (13, 20, 27, 34), i.e. the Sundays 09-06, 09-13,
  09-20, 09-27. Uganda: `cut_0 = 0` with probability 0.15, else `U{1,…,5}`.
* **`alpha`** — fraction of true occurrences **ever** captured (the permanent
  ascertainment level), **imported** from `forecasts/underreporting/2026-09-01_full.csv`
  so that the `+4` residual is a genuine bridge and not a second, independent
  claim: DRC cases **0.420** (90% 0.317–0.549; factor 2.38), DRC deaths **0.645**
  (0.535–0.757; 1.55), Uganda cases **0.872** (0.717–0.956; 1.15), Uganda deaths
  **0.664** (0.483–0.802; 1.51). This is the **same-day, same-pipeline** estimate
  and its anchors (DRC **2026-08-30**, Uganda **2026-07-28**) match this run's
  exactly, so no staleness allowance is needed; the concentration is divided by
  **1.06**, the same small allowance as previous runs for a *cumulative-outbreak*
  ascertainment being applied to a single recent week's cohort. Vintage history:
  DRC cases 0.400 → 0.434 → 0.440 → 0.439 → 0.420 → **0.420** (flat this week)
  and DRC deaths 0.550 → 0.621 → 0.625 → 0.640 → 0.639 → **0.645** (+0.006).
* **`q`** — share of ever-reported occurrences arriving **only** via database
  harmonisation / batch reporting: **0.128** for cases (Beta conc 40) and
  **0.152** for deaths (conc 38), calibrated in §3.3.
* **`F_routine`** — routine occurrence → national-report delay.
  * **DRC cases:** lognormal, median **9.4 d** (draw-level log-sd 0.20, clipped
    5–20 d), s ~ U(0.70, 1.15). Marginally: **mean ≈ 15 d, median 9.4 d,
    F(7 d) = 0.38, F(14 d) = 0.66, F(21 d) = 0.80**. F(14) sits just under
    Chowell et al.'s mature-response Weibull (0.67) while the tail is
    deliberately heavier (0.80 vs 0.89 at 21 d), representing the North Kivu /
    Haut-Uélé / Tshopo / Bas-Uélé periphery where the epidemic is now growing
    fastest and confirmation capacity is thinnest.
    **Nudged UP 0.3 d from last week's 9.1 d — the first upward move of the
    series** — because the deceased-at-confirmation share rose 32.4% → 39.8%
    (§3.5), North Kivu beds went to 128% over-saturation, North Kivu
    decontamination of confirmed cases' households collapsed to 9–29%,
    Haut-Uélé is still testing at 32% positivity on 103 samples, and three more
    health zones became affected. Held to +0.3 d because the back end genuinely
    improved (alerts +21%, North Kivu positivity 13.5% → 9.1% on higher volume,
    Ituri decontamination 70.8% → 82.3%, Tshopo and Bas-Uélé laboratory
    capacity) — but discounted per the EWARS evidence that the binding delay is
    onset→alert, not the laboratory. The floor is Vossler et al.'s onset→removal
    of 4.6–6.0 d plus sampling, laboratory and national aggregation. The single
    wide lognormal is a deliberate mixture approximation (§6).
  * **DRC deaths:** explicit **two-component mixture** (marginally: mean ≈ 11.9 d,
    median 5.8 d, F(2 d) = 0.21, F(7 d) = 0.56, F(14 d) = 0.75).
    *Fast* (death of an already-confirmed patient in a treatment/transit centre,
    in the same day's patient-movement table): weight `w_fast` ~ Beta(mean
    **0.30**, conc 22 ⇒ 90% ≈ 0.15–0.47), lognormal median **1.8 d** (clipped
    0.8–4.5), s ~ U(0.45, 0.80). **Moved 0.35 → 0.30** because the observed
    treatment-centre share fell 43.4% → 36.7%, keeping the same ~0.07 gap below
    the observation that the previous vintages used (most treatment-centre deaths
    are of newly confirmed cases and so inherit the whole case-confirmation
    delay) and because the unallocated Ituri pool grew 233 → 329.
    *Slow* (community death → alert → post-mortem swab → laboratory →
    attribution): lognormal median **9.6 d** (clipped 5–22), s ~ U(0.75, 1.20)
    ⇒ mean ≈ 15 d. Nudged down 0.2 d from 9.8 d on the swab-coverage improvement
    (70.6% vs 63.1% pooled in Ituri), with the tail kept heavy for the bodies
    lost to security and refusal at Zunguluka, Mangina and Magambe, the nine
    unswabbed bodies of 30 August, and the 58.1% coverage of INSP's mortality
    pyramid.
  * **Uganda cases:** lognormal median **6.0 d** (the observed onset→confirmation
    interval of Uganda's own last case), wide (clipped 2–16), s ~ U(0.55, 1.00).
    **Uganda deaths:** median **7.5 d** (clipped 2.5–20), s ~ U(0.60, 1.05).
    Both unchanged — the Ugandan evidence base is unchanged.
* **`H_k`** — cumulative harmonisation delivery, Dirichlet (concentration 13) on
  weekly shares (+1, +2, +3, +4, >+4):
  * DRC cases **(0.19, 0.26, 0.20, 0.13, 0.22)** — a touch further forward than
    last week's (0.18, 0.26, 0.20, 0.14, 0.22) because the cadence is now 39–41
    days overdue and the window has slipped to ~31 Aug – 10 Sep, i.e. **+1/+2** of
    this cohort. Kept peaked at **+2** rather than +1 because a consolidation only
    a week after the occurrence week captures only the part of the cohort already
    sitting in the provincial databases. The >+4 residual is held at 0.22.
  * DRC deaths **(0.20, 0.26, 0.19, 0.13, 0.22)** — still slightly more
    front-loaded than cases, because provincial death reclassification is
    continuous and the 233 → 329 unallocated pool is live work-in-progress, even
    though week 35 itself showed no national in-week drip.
  * Uganda **(0.45, 0.30, 0.13, 0.07, 0.05)** — fast, small channel (unchanged).
* **Occurrence-day weights** ∝ exp(r·u), r ~ N(**−0.007**, 0.015)/day for DRC
  (≈ ×0.953/week, 90% ≈ ×0.83–×1.09), a shade below last week's N(−0.006, 0.016).
  The centre is put **above** the observed ×0.88–×0.92 decline because WHO's last
  published assessment says transmission "has not yet entered a clear declining
  phase", all three of the week's new health zones are outside Ituri, and the
  rising post-mortem share mechanically depresses the apparent current-week flow.
  Flat for Uganda. Per Charniga et al., the growth tilt is applied **only** to the
  occurrence-day weights, never jointly with the truncation correction.

Because `p_k` is monotone in k within every draw, `still_unreported` medians are
monotone and the coherence identities hold exactly; median `late_report_+k` is set
to the difference of the **rounded (3-dp)** `still_unreported` medians, so the
identities hold exactly *as published* rather than merely to within rounding.
Intervals are the empirical quantiles of the increments, widened where needed to
contain that median. All values clipped to [0.005, 0.995].

### 4.1 Implied conditional weekly delay PMF (share of **eventually-reported** occurrences)

| country / metric | α (ever reported) | lag 0 | +1 | +2 | +3 | +4 | >+4 |
|---|---|---|---|---|---|---|---|
| DRC cases | 0.420 | 0.134 | 0.355 | 0.212 | 0.117 | 0.064 | 0.118 |
| DRC deaths | 0.645 | 0.267 | 0.326 | 0.160 | 0.090 | 0.054 | 0.104 |
| Uganda cases | 0.872 | 0.033 | 0.678 | 0.171 | 0.062 | 0.026 | 0.030 |
| Uganda deaths | 0.664 | 0.023 | 0.589 | 0.205 | 0.087 | 0.041 | 0.055 |

Read as: of every 100 DRC cases of this cohort that will **ever** be reported,
~13 were in the SitReps available at the anchor (up from ~9 last week, because
the anchor now covers the whole week), ~36 arrive in the week to 6 September,
~21 in the week to 13 September, ~12 in +3, ~6 in +4 and ~12 only later. The
deaths PMF keeps a materially larger lag-0 mass (~27 per 100) with a similar far
tail.

---

## 5. Results (fractions of the week-35 TRUE cohort; medians)

| country | metric | `unreported_this_week` (90%) | late +1 | +2 | +3 | +4 | Σ late | `still_unreported_+4` (90%) |
|---|---|---|---|---|---|---|---|---|
| DRC | cases | **0.944** (0.899–0.974) | 0.149 | 0.089 | 0.049 | 0.027 | **0.314** | **0.630** (0.514–0.736) |
| DRC | deaths | **0.828** (0.750–0.890) | 0.210 | 0.103 | 0.058 | 0.035 | **0.406** | **0.422** (0.315–0.535) |
| Uganda | cases | **0.971** (0.816–0.995) | 0.591 | 0.149 | 0.054 | 0.023 | **0.817** | **0.154** (0.057–0.312) |
| Uganda | deaths | **0.985** (0.892–0.995) | 0.391 | 0.136 | 0.058 | 0.027 | **0.612** | **0.373** (0.220–0.545) |

Roughly half of the recoverable backfill arrives in week **+1** for every series
(0.149 of 0.314 for DRC cases, 0.210 of 0.406 for DRC deaths). DRC cases carry by
far the largest never-recovered residual — 0.630 of the cohort still missing at
+4, i.e. **two-thirds of the case gap is not recoverable within four weeks**; for
DRC deaths the recoverable share slightly exceeds the non-recoverable one (0.406
against 0.422, i.e. essentially even).

**Vintage comparison.** The two vintages use different `cut_0` (6 now, 5 last
week), so horizon 0 must be compared on a matched convention. The model script
computes both.

| series | horizon 0 last week (`cut_0`=5) | horizon 0 now, **matched** (`cut_0`=5) | horizon 0 now, **published** (`cut_0`=6) | `still_+4` last week | `still_+4` now |
|---|---|---|---|---|---|
| DRC cases | 0.961 | **0.962** | **0.944** | 0.626 | **0.630** |
| DRC deaths | 0.860 | **0.869** | **0.828** | 0.426 | **0.422** |
| Uganda cases | 0.966 | — (Uganda's `cut_0` is random) | **0.971** | 0.157 | **0.154** |
| Uganda deaths | 0.982 | — | **0.985** | 0.375 | **0.373** |

On the matched convention:

* **DRC cases** — horizon 0 moved +0.001 (0.961 → 0.962). The +0.3 d delay
  lengthening pushes it up; the slightly smaller `q` and the identical `alpha`
  push it back. The `+4` residual rose +0.004, essentially all of it the small
  widening of the >+4 delay tail (0.110 → 0.118 of ever-reported cases) that the
  longer delay implies; `alpha` is unchanged at 0.420.
* **DRC deaths** — horizon 0 rose **+0.009** (0.860 → 0.869), and this is a real
  substantive move: `w_fast` fell 0.35 → 0.30 because the treatment-centre share
  of confirmed deaths fell 43.4% → 36.7%, i.e. **less of the week's mortality is
  now visible on the day it occurs**. The `+4` residual nonetheless fell −0.004,
  because the imported `alpha` improved 0.639 → 0.645. So for deaths the delay
  got *worse* while the permanent ascertainment got *slightly better*.
* **The −0.018 (cases) and −0.041 (deaths) drop in the published horizon 0 is the
  convention/data change, not an improvement in reporting.** Consumers comparing
  vintages should use the `still_+4` column, which is invariant to `cut_0`
  (0.630 / 0.422 under `cut_0` = 5, 6 or 7 alike).

Sensitivities computed by the model script: with `cut_0 = 5` horizon 0 is
**0.962 / 0.869** for DRC cases/deaths; with `cut_0 = 7` (a notional extra
report-day) it is **0.923 / 0.784**.

### 5.1 Implied late counts (illustrative context only — **not** a count forecast)

Under a steady-state convolution with weekly growth ×0.952 and the PMF of §4.1
(computed in the model script):

* **DRC cases** — 516 reported across the week's seven report-days. The current
  cohort supplies ~12.1% of the reports appearing in its own week ⇒ ~**63**
  week-35 occurrences reported on time; implied **true** week-35 cohort ≈
  **1 110** cases (α = 0.420 ⇒ ~467 will ever be reported). Implied late
  arrivals: **+1 ≈ 165, +2 ≈ 100, +3 ≈ 55, +4 ≈ 30** (≈ 350 in total), with
  ≈ **700** never reported.
* **DRC deaths** — 270 reported; cohort share of its own week's reports ~24.5% ⇒
  ~**66** on time; implied true cohort ≈ **385** deaths. Implied late arrivals
  **+1 ≈ 80, +2 ≈ 40, +3 ≈ 22, +4 ≈ 13** (≈ 155), with ≈ **163** never reported.
* Sensitivity to the assumed steady-state growth: at ×1.00 the implied true
  cohorts collapse to the plain multiplier values **1 230 cases / 420 deaths**
  (= 516 × 2.38 and 270 × 1.55). The growth correction, not the delay PMF,
  spreads this range, so the counts should be read as **≈ 1 100–1 250 true cases
  and ≈ 385–420 true deaths** in week 35 — a further **fall** on week 34's
  ≈ 1 250–1 400 / 450–480.
* Sanity checks: the implied true cohort gives a true CFR of 385/1 110 = **34.7%**
  (34.1% at ×1.00) against the reported crude 48.4% — the expected direction
  (cases worse ascertained than deaths); and the reported flow times the imported
  multipliers sits inside the range above.
* **Uganda: 0**, its expected week-35 true cohort being zero.

---

## 6. Main uncertainties

1. **The rising post-mortem share is the dominant judgement of this vintage, and
   it could be composition or it could be deterioration.** The deceased-at-
   confirmation share of Ituri + North Kivu confirmations rose 32.4% → 39.8% in a
   single week. If that is a genuine lengthening of the onset→report delay, the
   +0.3 d nudge is if anything too small. If it is instead a *denominator* effect
   — living-case confirmations falling faster than post-mortem ones because the
   epidemic really is receding — then the delay has not lengthened and horizon 0
   is overstated by roughly 0.01–0.02 for cases. The in-repo data cannot separate
   these, because the occurrence-date curve has not been re-published since
   3 August.
2. **The current week being complete is genuinely new, and it changes horizon 0
   by more than any parameter did.** The convention choice moves DRC cases'
   horizon 0 by 0.018 (0.944 vs 0.962) and deaths' by 0.041 (0.828 vs 0.869).
   Any vintage-to-vintage comparison that ignores this will read a reporting
   improvement that did not happen.
3. **No observable reporting triangle — and, again, no revision test.** The
   routine delay cannot be fitted in-outbreak and is imported from six cited DRC
   EVD studies whose responses differ in maturity from this one. The run is
   forbidden to use git, so the "INSP never revises a past report-date value"
   finding could not be re-verified against the previous snapshot; it is carried
   forward as a prior from five earlier runs. The 90% intervals span roughly a
   factor of two in the mean delay, but the *shape* (one wide lognormal standing
   in for a mixture over Ituri's core, North Kivu's urban zones and the
   Haut-Uélé / Tshopo / Bas-Uélé periphery) remains an approximation that will
   understate both the very short and the very long tails.
4. **The epidemic keeps migrating into the provinces with the worst surveillance,
   and the model handles that only through a heavy tail.** All three of the
   week's new zones are outside Ituri; North Kivu is in bed over-saturation at
   128% and decontaminated 9–29% of identified households; Haut-Uélé tested 103
   samples all week at 32% positivity; Bas-Uélé's contact follow-up ran 48–63%.
   A composition shift of this size argues the *average* case delay may be
   lengthening faster than the 0.3 d applied.
5. **The harmonisation channel is episodic, badly overdue, and its timing is a
   guess — and it may no longer exist.** Five consecutive clean weeks mean either
   an unusually large pending backlog or a permanent switch to continuous DHIS2
   cleaning. The 4–5-week cadence points at 31 August – 10 September, i.e.
   horizons +1/+2 for this cohort; last week's note predicted 26 Aug – 5 Sep and
   was wrong, and the week before that predicted 19–26 August and was also wrong.
   The concentration on `q` was loosened for exactly this reason. If the dump
   fires late and reaches into week 35, `+1`/`+2` are understated; if it never
   fires, the `+4` residual is understated by up to ~0.04 for cases. Dumps can
   also be **negative** — Haut-Uélé's 12 August harmonisation net *removed* about
   two cases.
6. **`alpha` is an imported input, not an estimate of this note, and every
   reported fraction scales with it.** It is same-day and same-anchor this run
   (2026-08-30), which removes the staleness concern that would otherwise have
   applied. The external cross-check still cuts *below* the imported case value:
   Africa CDC's Yap Boum puts detection at 30–40% (AP, 21 Aug) against
   α = 0.420. If the truth is nearer 0.35, `still_+4` for cases would be ~0.69
   rather than 0.630. A downward `alpha` revision moves mass from "recoverable"
   into "never reported", not the reverse.
7. **Testing scale-up cuts both ways and is again ambiguous.** North Kivu
   positivity fell 13.5% → 9.1% on a 38% higher sample volume — normally an
   unambiguous ascertainment gain — but the same province made 57% of its
   confirmations post-mortem, meaning a large share of those reports belong to
   earlier occurrence weeks and inflate apparent current-week completeness.
8. **`w_fast` remains the single most influential death parameter, and it moved
   this week.** Moving it from 0.30 back to 0.35 would lower deaths' horizon 0 by
   roughly 0.02–0.03; the observed daily series is volatile enough (the
   treatment-centre share ran 48.6%, 62.1%, 16.7%, 39.5%, 36.8%, 16.3% and 51.3%
   across the seven days of week 35 alone) that either value is defensible.
   Separately, a community death is often dated by its alert or swab rather than
   by the death itself, so the deaths cohort's *occurrence date* is itself
   uncertain; and the 233 → 329 unallocated queue means the *sub-national* death
   picture is far less complete than the national one this note models.
9. **Uganda is conditional and thinly evidenced, and thinner than last week.** Its
   estimate rests on one observed 6-day onset→confirmation interval and a
   dashboard frozen for 35 days; the one directly observed retroactive edit to
   that dashboard is now a vintage old and was not repeated. Its horizon-0 number
   is dominated by the publication window rather than by ascertainment, and the
   implied counts are zero. WHO's 27 August declaration arguably raises
   post-declaration surveillance attention (which would speed detection of a
   re-introduction) while making a dashboard restart less likely (which would slow
   its publication); these are treated as offsetting.

---

## 7. Relation to permanent underreporting (kept separate)

This note estimates **recoverable delay**: of the week-35 true cohort, the share
missing from the reports in hand that will arrive **later** as late reports. It is
not the permanent undercount, and it is not a four-week count forecast.

* The **bridge** is `still_unreported_fraction` at **+4**: DRC cases **0.630**,
  DRC deaths **0.422**, Uganda cases 0.154, Uganda deaths 0.373 — the share still
  missing once four weeks of backfill have run.
* By construction that residual is anchored to the separately estimated permanent
  undercount through `alpha` (1 − α = **0.580** for DRC cases, **0.355** for DRC
  deaths, `forecasts/underreporting/2026-09-01_full.csv`), plus the sliver of the
  delay distribution and the harmonisation channel that lands **after** +4 (the
  ">+4" column of §4.1: 0.118 of ever-reported cases and 0.104 of ever-reported
  deaths, i.e. 0.420 × 0.118 = 0.050 and 0.645 × 0.104 = 0.067 of the true
  cohorts). The residual therefore exceeds 1 − α by exactly that sliver, and
  legitimately so: some genuinely recoverable reports arrive after 27 September.
  (0.580 + 0.050 = 0.630 for cases; 0.355 + 0.067 = 0.422 for deaths — both
  identities are asserted by the check script.)
* Read together: for DRC cases, ~6% of this week's true cases are in the reports
  we have, ~31% will arrive as late reports by 27 September, and ~63% remains
  missing at that point — of which the large majority (0.580 of 0.630) is the
  permanent undercount rather than slow reporting. For DRC deaths ~17% is in
  hand, ~41% is recoverable and ~42% remains missing — the practical difference
  between a case pipeline that depends on laboratory confirmation and a death
  pipeline that also depends on retrospective attribution.
* **The week-on-week story is about the delay for deaths and about nothing much
  for cases.** On the matched convention, deaths' horizon 0 worsened by 0.009
  because the fast (treatment-centre) death channel shrank from 43.4% to 36.7% of
  the week's mortality, while their four-week residual improved slightly because
  the separately estimated death ascertainment rose 0.639 → 0.645. For cases both
  the delay dynamics and the permanent ascertainment were essentially flat; the
  large-looking fall in the published horizon 0 is entirely the arrival of a
  complete reporting week.
