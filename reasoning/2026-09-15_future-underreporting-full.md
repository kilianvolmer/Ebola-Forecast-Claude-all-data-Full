# Reporting-delay / backfill nowcast — most recent reporting week
## 2026 Bundibugyo virus disease outbreak, DR Congo (+ Uganda, conditional)

| field | value |
|---|---|
| `forecast_date` | **2026-09-15** |
| `current_week_ending` | **2026-09-13** (ISO week 37, Mon 2026-09-07 → Sun 2026-09-13) |
| `anchor_date` | **DRC 2026-09-12** — last data day in the repo, INSP SitRep **N° 121**, published 2026-09-13. **Uganda 2026-07-28** — dashboard as-of date, now frozen 49 days. |
| affected countries | **DRC** — active transmission, now **62 of 167 health zones in SEVEN provinces** (Sud Ubangi added 2026-09-10). **Uganda** — retained per task but has **no active transmission**: MoH declared the outbreak over **2026-07-28**; WHO external SitRep 17 (data as of 2026-09-06) lists its status as **"ended"**. Its 18 rows are an explicitly **conditional re-introduction-detection profile** (§2, §3.6). France and Germany excluded (single imported / medevac case, no local transmission). |
| horizons | `+1` 2026-09-20 · `+2` 2026-09-27 · `+3` 2026-10-04 · `+4` 2026-10-11 |
| output | `forecasts/future_underreporting/2026-09-15_full.csv` — 36 rows (18 per country) |
| model | `reasoning/2026-09-15_future-underreporting-full_model.py` (seed 20260915, 400 000 draws), parameters in `..._frame.json`, diagnostics in `..._diagnostics.json` |
| implied counts | `reasoning/2026-09-15_future-underreporting-full_implied_counts.py` (→ `..._implied_counts.json`) |
| self-check | `reasoning/2026-09-15_future-underreporting-full_check.py` — **595 checks, ALL PASSED** |

**What is estimated.** For the cohort of **true occurrences** in the week ending
2026-09-13 (symptom onset for cases, date of death for deaths):
`unreported_this_week` = the share **not** in that week's reports as of the
anchor; `late_report_fraction` = the **incremental** share arriving as late
reports in each of the four following weeks; `still_unreported_fraction` = the
cumulative share still missing. This is **recoverable reporting delay /
backfill**. It is *not* the permanent undercount, and it is *not* a four-week
count forecast. The `+4` residual is the **bridge** to the separately estimated
permanent undercount (§7).

**Headline (medians, fractions of the week-37 TRUE cohort).**

| country | metric | `unreported_this_week` (90%) | Σ late `+1..+4` | `still_unreported_+4` (90%) |
|---|---|---|---|---|
| DRC | cases | **0.957** (0.922–0.979) | 0.331 | **0.626** (0.511–0.731) |
| DRC | deaths | **0.832** (0.763–0.889) | 0.406 | **0.426** (0.316–0.542) |
| Uganda | cases | **0.918** (0.712–0.995) | 0.777 | **0.141** (0.048–0.302) |
| Uganda | deaths | **0.955** (0.822–0.995) | 0.584 | **0.371** (0.217–0.546) |

> **Directly comparable with last week.** The 2026-09-08 vintage also had
> `cut_0 = 5` (its anchor was the Saturday data day too), so horizon 0 is
> like-for-like this time: DRC cases **0.957 → 0.957** (flat) and DRC deaths
> **0.841 → 0.832** (a 0.009 improvement). `still_+4` moved 0.625 → **0.626**
> for cases and 0.429 → **0.426** for deaths.

---

## 1. Sources

### 1.1 In-repo numerical series (every outbreak figure traces here)

| file | what is used |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | national cumulative confirmed cases / deaths / recoveries by report date, **2026-05-14 → 2026-09-12**. The week-37 rows need no repair. `national_cumulative_suspected_cases` has still not advanced since 2026-08-04, so the suspected-case channel contributes nothing. |
| `data/processed/DRC_numerical_data_daily_metadata.json` | provenance. `github` block: <https://raw.githubusercontent.com/INRB-UMIE/BDBV2026-Data/main/data/insp_sitrep/processed/>, `latest_date` **2026-09-10**, `latest_value` **7 022 cases / 3 398 deaths**. `insp_fallback` (the anchor row, 2026-09-12): SitRep **N° 121**, post <https://insp.cd/sitrep-n121-mvebdb-12-09-2026/>, PDF <https://insp.cd/wp-content/uploads/2026/09/SitRep_MVEBDB_121_12_09_2026.pdf>, **7 200 / 3 475**. The two 09-11 and 09-12 rows come from the INSP parse rather than the GitHub mirror, and both match the SitRep narrative in `spread_summary.json` exactly (§3.1) — cross-validated. |
| `data/processed/uganda/numerical_data_uganda_cases.csv`, `..._numerical_values.csv`, `..._metadata.json` | Uganda: **0 new confirmed cases on every day 2026-06-22 → 2026-07-28**; 20 cumulative confirmed, 2 deaths, 18 recoveries, **0 contacts under follow-up**, `latest_total_persons_tested` **3 525** (unchanged for a fourth vintage — no retroactive edit observed). `dashboard_as_of_date` **2026-07-28**, `dashboard_updated_relative` **"Updated 49 days ago"**. |
| `forecasts/underreporting/2026-09-08_full.csv` | the separately estimated **permanent** undercount, imported as `alpha` (§4). **This is the newest such vintage in the repo — there is no 2026-09-15 one** — so its DRC anchor (2026-09-05) is **seven days behind** this note's (2026-09-12); the concentration divisor is widened from 1.06 to **1.12** for that staleness (§4). Values: DRC cases `reporting_rate` **0.413** (90% 0.313–0.537), DRC deaths **0.624** (0.516–0.737), Uganda cases **0.874** (0.721–0.956), Uganda deaths **0.665** (0.486–0.803). |
| `forecasts/future_underreporting/2026-09-08_full.csv` | the immediately preceding vintage of this same product, used only for the like-for-like comparison of §5. |

### 1.2 In-repo qualitative summaries (the reporting-dynamics signal)

| file | reporting-dynamics content used |
|---|---|
| `data/spread-summaries/spread_summary.json` (79 records; INSP data days to **2026-09-12**, WHO external SitReps **16 and 17** now present, plus a backfilled report **13**) | SitRep-level national cumulative totals and the daily new-confirmation / community-post-mortem-death / intra-CTE-death split for **N° 116–121 (7–12 Sep)** — the week-37 reconstruction of §3.1; WHO external SitRep **17** (data as of **2026-09-06**) for the 21-day provincial trends, the seven-province geography and the Uganda/France closed-outbreak status; the two new records **77 (Sud Ubangi)** and **78 (Bulu)**. |
| `data/context-summaries/context_summary.json` (231 records; INSP to **2026-09-12**) | WHO's batch-reporting quantification for the week to 26 July; the unallocated Ituri treatment-centre death queue (366 → 387 → 408); the daily alert-volume, verification and contact-follow-up series 7–12 Sep; the point-of-entry completeness log; INSP's standing data-quality footnotes; WHO's 8-day median onset→death; the new record **225 (Sud Ubangi transmits no surveillance data)**. |
| `data/npi-summaries/npi_summary.json` (174 records, to **2026-09-12**) | provincial laboratory throughput and positivity 7–10 Sep; Ituri and North Kivu death-alert, safe-and-dignified-burial and post-mortem-swab counts including files carried over; the transport/inputs failures at Mandima, Fataki, Kilo and Nia-Nia; WHO's 25-laboratory / >3 180-samples-a-day capacity statement of 6 September. |
| `data/pharma-summaries/pharma_summary.json` (103 records, to **2026-09-12**) | bed capacity / occupancy, and — used here — the **publication convention**, stated repeatedly as *"INSP reported for N September 2026 (reported N+1 September 2026)"*. This is what fixes `cut_k` (§2). |
| `data/web_research/{other_findings,flexible,effectiveness,acceptance}_summary.json` | directional cross-checks on `alpha` only (§7) and the Uganda end-of-outbreak record. |
| `data/raw/bdbv2026_mobility_data/README_bdbv2026_mobility_data.md` + `manifest.json` | structural detection-lag context. **Snapshot unchanged for the seventh consecutive run** (`checked_at` 2026-07-27T00:18:32Z, hash `62c051…`, 68 files) — structure, not new temporal signal. Used in §3.5: OSRM road times put **Buta 20.3 h from Bunia**, **Ganga 4.6 h from Buta**, **Viadana 8.4 h from Buta** and **Wamba 3.2 h from Isiro**; the cross-border vector gives **Mutwanga/Mpondwe 7 326 passengers/week**, Kamango/Busunga 9 158, Mahagi/Goli 4 150. Sud Ubangi is **not in the 44-zone IDP matrix and not adjacent to the epicentre in any of the mirrored matrices** — which is itself the point (§3.5). |
| `reasoning/2026-09-08_future-underreporting-full.md` | prior, **updated not copied**; every parameter is re-derived below and the deltas are itemised in §6. |

### 1.3 Method and delay-parameter sources from the web (methods only)

All fetched or verified **in this run, 2026-09-15**. No current-outbreak figure
comes from the web; no delay parameter is recalled from memory.

| source | used for |
|---|---|
| McGough SF, Johansson MA, Lipsitch M, Menzies NA. **Nowcasting by Bayesian Smoothing (NobBS)**, PLOS Comput Biol 2020;16(4):e1007735 — <https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1007735> | model skeleton. Re-verified verbatim this run: "Let n_{t,d} be the number of cases reported for week t with delay d"; "At week t = T, only the cases reported with delay d = 0 are observable; cases reported with longer delays will be known in future weeks"; "log(λ_{t,d}) = α_t + β_d"; "β_d ~ Dirichlet(θ)"; and the limitation that "the estimated probability of a case occurring with delay = d is assumed to apply to all reporting weeks in the moving window". |
| **NEW THIS RUN** — Höhle M, an der Heiden M. **Bayesian nowcasting during the STEC O104:H4 outbreak in Germany, 2011**, Biometrics 2014;70(4):993–1002 — author preprint <https://staff.math.su.se/hoehle/pubs/hoehle_anderheiden2014-preprint.pdf> (PDF fetched and text extracted 2026-09-15) | the *reason this note re-specifies the delay every week rather than pooling*. Verbatim: "A Bayesian approach to the prediction of occurred-but-not-yet-reported events is developed for application in real-time public health surveillance"; "right-truncation of the reporting delay distribution **under an assumption of time-homogeneity** can be handled in a conjugate prior-posterior framework using the generalized Dirichlet distribution"; and, decisively, "**changes in the delay distribution occurred due to intervention measures**. As a consequence, we extend the Bayesian analysis to a hierarchical model". A DRC response that added three laboratories, a seventh province and an 8-point swing in Ituri swab coverage inside one week is exactly the non-time-homogeneous case. |
| **Nowcast-It: a practical toolbox for real-time adjustment of reporting delays in epidemic surveillance** — <https://pmc.ncbi.nlm.nih.gov/articles/PMC12737790/> | (i) "Weekly time intervals are mostly used as a compromise between maximizing temporal resolution and reducing reporting irregularities in batch-reported daily counts and inaccuracies in retrospectively ascertained dates of onset" → weekly cohort with daily occurrence weights; (ii) the moving window *m*, because "it is more likely for the reporting patterns to be similar (stationary) across few weeks or days than across the entirety of the epidemic period" → the delay is calibrated on weeks 34–37 only; (iii) for sudden jumps, "replacing the last data point … as the running median of the previous three data points" → the harmonisation channel is modelled **separately** (`q`, `H_k`) rather than force-fitted; (iv) "The 95% prediction limits are derived using the statistical estimations introduced by Lawless, modified by assuming non-stationary reporting delay probabilities."  **(v) New this run and load-bearing:** the toolbox's worked example is "the weekly incidence curve of the Ebola epidemic in the DRC", and it takes as "true" the "incidence reported **eight weeks later (n=8)** for the same dates of onset", noting that the horizon at which incidence is true "varies for different epidemics (two weeks later, eight weeks later, four months later, etc) and needs to be identified based on the reporting practices". For **DRC Ebola surveillance specifically, four weeks is not the end of backfill** — which is why the conditional delay PMF keeps ~8–9% of mass beyond `+4` (§4.1). |
| Charniga K, et al. **Best practices for estimating and reporting epidemiological delay distributions**, PLOS Comput Biol 2024;20(10):e1012520 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC11516000/> | re-verified verbatim this run: "We recommend always analyzing delay distributions as forward distributions and accounting for potential biases (i.e., censoring and right truncation)"; "Not accounting for right truncation can lead to underestimation of the mean delay"; "Epidemiological data are almost always doubly interval-censored due to discretization of the end points of the intervals being measured" (hence the **+0.5-day** continuity correction); "Do not adjust for right truncation and dynamical bias at the same time early in an outbreak as doing this can lead to overadjustment of the downward bias and therefore to overestimation of the delay" — so the growth tilt is applied **only** to occurrence-day weights *inside* the cohort week. |
| **baselinenowcast** (epinowcast) — <https://www.epinowcast.org/posts/2025-08-17-baselinenowcast/> | re-verified: "The chain ladder approach, adapted from actuarial science, uses historical reporting patterns to estimate not-yet-reported cases", from a reporting triangle whose "rows are 'reference times', e.g. symptom onset date or date of hospital admissions and columns are reporting delays". Cited for the **negative** result: that input does not exist for this outbreak (§3.2). |
| Akhmetzhanov AR, Lee H, Jung S-M, Kayano T, Yuan B, Nishiura H. **Analyzing and forecasting the Ebola incidence in North Kivu, DRC, 2018–19 in real time**, Epidemics 2019;27:123–31 — <https://www.sciencedirect.com/science/article/pii/S1755436519300234> (publisher 403s the fetcher; parameters re-verified 2026-09-15 by search of the same article) | central mature-response anchor: onset→report **Weibull, mean ≈ 11.6–11.7 d (95% CI 11.3–11.9)**. *Authorship corrected this run*: the previous vintage credited Chowell; the North Kivu paper is Akhmetzhanov/Nishiura, and Chowell is the Tariq et al. co-author below. |
| Tariq A, Roosa K, Mizumoto K, Chowell G. **Assessing reporting delays and the effective reproduction number: the Ebola epidemic in DRC, May 2018–January 2019**, Epidemics 2019;26:128–33 — <https://www.sciencedirect.com/science/article/pii/S175543651830166X> (publisher 403s the fetcher; re-verified 2026-09-15 by search, dataset at <https://data.mendeley.com/datasets/smg7gw2xhz/1>) | delay **trajectory**: "the average reporting delay exhibited 81.1% decline from May 2018 to September 2018" and "the average reporting delay for the last 4 epidemic weeks is at 1.7 weeks (95% CI: 1.6, 1.9)" = 11.9 d. |
| Mizumoto K, et al. **Spatial variability in the reproduction number of EVD, DRC, Jan–Sep 2019**, Eurosurveillance 2019;24(42):1900588 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC6807257/> | re-verified verbatim: "a decline in the reporting delay from an average of **25.7 (CI: 17.4–36.04) days in February 2019 to 11.02 (CI: 10.28–11.8) days in September 2019**" — the upper end of the plausible range. |
| Vossler H, et al. **Analysis of individual-level data from the 2018–2020 Ebola outbreak in DRC**, Sci Rep 2022;12:5534 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC8972744/> | "Removal defined as either a death/recovery at home or transfer to an Ebola treatment center (ETC)", average onset→removal **6.0 d in wave 1 falling to 4.6–4.7 d in wave 3**. The **floor** on the front end of the case delay. |
| *The impact of diagnostic delays and timeliness of response on Ebola disease outbreak-level case-fatality ratios in Uganda (2000–2023): a rapid systematic review and meta-analysis* — <https://pmc.ncbi.nlm.nih.gov/articles/PMC12605935/> (re-verified 2026-09-15) | the **species-matched** delay anchor. Verbatim for **Bundibugyo 2007**: "Mean delay onset to confirmation: **7.4 days (range 2–16)**" (Towner et al. 2008); Gulu 2000 "Lab turnaround fell from ~6 days to <48 h by week 5"; Mubende 2022 "~6 h sample-to-result turnaround". Basis of the Uganda parameters and of the DRC case-delay median. |

### 1.4 External figures used only as directional cross-checks

From `data/web_research/other_findings_summary.json`, not used as model inputs:
WHO's "two to four times official figures" (STAT/AP, 22 July 2026) and Africa
CDC's Yap Boum — "only 30–40% of cases have been detected" (AP, 21 August 2026).
The imported DRC case `alpha` of **0.413** still sits just above the top of
Boum's range. No current-outbreak count in this note comes from the web.

---

## 2. Frame

**DRC — active, geographically expanding again, reported case flow flat.** INSP
SitRep N° 121 (data day 2026-09-12): **7 200 confirmed cases, 3 475 confirmed
deaths** (crude CFR 48.3%). The outbreak reached a **seventh province** on
10 September — **Sud Ubangi**, through **Bulu health zone** — and the national
denominator was simultaneously restated from 151 to 167 health zones, so the
country now stands at **62 of 167 affected**. WHO external SitRep **17** (data as
of 2026-09-06) reports **6 686 / 3 226**, "586 confirmed cases and 276 confirmed
deaths more than in report 16" — **exactly the repo's week-36 report-date
increment** (6 686 − 6 100 = 586; 3 226 − 2 950 = 276) — and its 21-day count of
**1 665** cases for 17 Aug–6 Sep is exactly 6 686 − 5 021 in the same series. The
21-day comparison is **−5.3% nationally** but **Ituri −18.3%**, **North Kivu
+47.4%** (its highest incidence of the outbreak, past 1 000 cumulative cases) and
**Haut-Uélé +14.0%**: the epidemic keeps redistributing towards the provinces with
the thinnest confirmation and reporting capacity, and week 37's own daily
notifications confirm it (North Kivu took **53.8%** of confirmations on 10 Sep and
**54.9%** on 11 Sep).

**Uganda — retained in the CSV, but the outbreak is closed.** MoH declared it over
on **2026-07-28** (no confirmed case since 21 June 2026); WHO SitRep 17 now lists
Uganda's status as **"ended"**, with 20 confirmed cases / 2 deaths plus 1 probable
case and 1 probable death as historical totals. Uganda's expected week-37 true
cohort is therefore **zero** and its implied late counts are **0**. Its 18 rows
answer a *conditional* question: **if** a BDBV occurrence had happened in Uganda in
week 37 under the current post-declaration regime, how would it fill in? The regime
is not vacuous — Africa CDC keeps calling for sustained cross-border readiness at
Mahagi, Aru and Ariwara, and **Mutwanga**, the DRC zone on the Mpondwe corridor
(7 326 passengers/week in the mobility mirror), was still confirming cases on
2026-09-12. (Mahagi itself has now passed to *silent*, last case 27 July.)

**Excluded and noted:** **France** (single imported confirmed case; WHO SitRep 17
status "ended") and **Germany** (single medically evacuated humanitarian worker).
Both are single imported / medevac events with no local transmission.

**Current week, anchor and the `cut_k` convention.** ISO week 37 = Mon 2026-09-07
→ Sun 2026-09-13, so `current_week_ending = 2026-09-13`. The repo's DRC series ends
at the **data day 2026-09-12** (SitRep N° 121). INSP's publication convention,
stated verbatim throughout `pharma_summary.json` as *"reported for N September 2026
(reported N+1 September 2026)"*, means that report was **published on Sunday
2026-09-13** — i.e. inside the cohort week. So

> `cut_k = 5 + 7k` days after Monday 2026-09-07 — the data days Sat **09-12**,
> **09-19**, **09-26**, **10-03**, **10-10**, whose SitReps are published on
> **09-13, 09-20, 09-27, 10-04, 10-11** = exactly `current_week_ending` and the
> four `horizon_week_ending`s.

`p_k` is therefore precisely *"everything published up to and including
horizon_week_ending(k)"*, and `cut_0 = 5` is not an artefact of a missing report:
it is the true state of the published record at the end of week 37. Because the
2026-09-08 vintage used the same `cut_0 = 5`, horizon 0 is **directly comparable**
this week (unlike last week, when it was not).

---

## 3. Evidence and arithmetic

### 3.1 Week-37 reconstruction — reconciles exactly, a seventh clean week

From `spread_summary.json` (SitReps N° 115–121), cross-checked line by line
against `DRC_numerical_data_daily.csv` (asserted in the check script):

| data day | SitRep | cum. cases | Δ | cum. deaths | Δ | community PM-swab deaths | intra-CTE deaths |
|---|---|---|---|---|---|---|---|
| 09-06 (Sun) | 115 | 6 686 | — | 3 226 | — | — | — |
| 09-07 (Mon) | 116 | 6 757 | +71 | 3 267 | +41 | 31 | 10 |
| 09-08 (Tue) | 117 | 6 843 | +86 | 3 310 | +43 | 19 | 24 |
| 09-09 (Wed) | 118 | 6 942 | +99 | 3 349 | +39 | 29 | 10 |
| 09-10 (Thu) | 119 | 7 022 | +80 | 3 398 | +49 | 31 | 18 |
| 09-11 (Fri) | 120 | 7 113 | +91 | 3 437 | +39 | 32 | 7 |
| 09-12 (Sat) | 121 | 7 200 | +87 | 3 475 | +38 | 28 | 10 |

71+86+99+80+91+87 = **514** = 7 200 − 6 686, and 41+43+39+49+39+38 = **249** =
3 475 − 3 226; every day's community + intra-CTE split sums to that day's death
total (170 + 79 = 249). **No identifiable retrospective content anywhere in week 37
so far, for either metric** — the third consecutive such week and the **seventh
consecutive week without a harmonisation dump**.

Weekly increments (last report of each ISO week, differenced):

| ISO week | span | new confirmed cases | new confirmed deaths | deaths/cases |
|---|---|---|---|---|
| 30 | 07-20 … 07-26 | **839** | **470** | 0.560 |
| 31 | 07-27 … 08-02 | 540 | 270 | 0.500 |
| 32 | 08-03 … 08-09 | 579 | 304 | 0.525 |
| 33 | 08-10 … 08-16 | 640 | 367 | 0.573 |
| 34 | 08-17 … 08-23 | 563 | 302 | 0.536 |
| 35 | 08-24 … 08-30 | 516 | 270 | 0.523 |
| 36 | 08-31 … 09-06 | **586** | **276** | 0.471 |
| **37** | **09-07 … 09-12 (6 of 7 days)** | **514** | **249** | 0.484 |

**Truncation adjustment for the missing Sunday** (`..._implied_counts.py`). The
Sunday share *of a whole week's flow*, measured on weeks 33–36, is
0.1187 / 0.1243 / 0.1143 / 0.1399 → mean **0.1243** for cases and
0.1444 / 0.1258 / 0.1444 / 0.1848 → mean **0.1499** for deaths. Hence

* cases: 514 / (1 − 0.1243) = **≈ 587** — against week 36's 586, i.e. **×1.00, flat**;
* deaths: 249 / (1 − 0.1499) = **≈ 293** — against week 36's 276, i.e. **×1.06**.

*Ex-post calibration of the previous vintage.* The 2026-09-08 note predicted week
36 at **574 cases / 261 deaths**; the realised week was **586 / 276**, so it was
**−2.0%** on cases and **−5.4%** on deaths. The death miss is explained: week 36's
own Sunday was unusually heavy (51 of 276 = 18.5%), and folding week 36 into the
calibration window lifts the death Sunday share from 0.1382 to **0.1499**, which
removes most of the bias. Cases remain unbiased at the two-per-cent level across
four out-of-sample tests (wk32 −1.6%, wk33 +2.8%, wk34 −0.5%, wk36 −2.0%).

### 3.2 A reporting triangle still does not exist, so backfill must be measured from the narrative

INSP publishes a **report-date** cumulative that only moves forward, and no past
date is revised in place (verified again this week: every date earlier than
2026-09-06 holds exactly the value it held in the 2026-09-08 snapshot). The
consequence is structural: the input that `baselinenowcast` and NobBS require —
counts indexed by *reference date* × *delay* — **is not observable for this
outbreak**, and realised backfill of an occurrence week cannot be read off the
series, because late reports appear as increments on later report dates,
indistinguishable from current flow. The delay PMF must therefore be assembled
from (i) WHO's explicit batch quantification, (ii) INSP's onset-curve
completeness statements, (iii) the observable operational workflow (alerts,
verification, swabs, laboratory throughput, files carried over), and (iv) the
cited DRC / Bundibugyo EVD literature — §3.3–§3.6. Höhle & an der Heiden's finding
that "changes in the delay distribution occurred due to intervention measures" is
the methodological warrant for re-specifying, not pooling, week by week.

### 3.3 The batch / harmonisation channel: a **seventh** clean week, now 52 days overdue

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
only directly observed dump. **WHO report 17 quantifies no new batch**: its 586 /
276 is the whole of week 36's report-date increment with nothing set aside.

Recalibrating `q` — the share of ever-reported occurrences that arrive **only**
through harmonisation — on current reporting volumes (week 37 at its 7-day
equivalent):

| accumulation window | cases reported | q from WHO's 272 | q from the 22-Jul dump (369) | deaths reported | q from WHO's 174 | q from the dump (236) |
|---|---|---|---|---|---|---|
| 4 wk (wk34–37) | 2 252 | 0.121 | 0.164 | 1 141 | 0.152 | 0.207 |
| 5 wk (wk33–37) | 2 892 | 0.094 | 0.128 | 1 508 | 0.115 | 0.156 |

→ priors **q(cases) = 0.128** (bracket 0.094–0.164) and **q(deaths) = 0.152**
(bracket 0.115–0.207), essentially unchanged in level from last week's 0.130 /
0.155, with the Beta concentration **loosened a third time, 36 → 33 and 34 → 31**.
That widening is the honest response to a seventh clean week: it is now genuinely
ambiguous whether seven clean weeks mean an unusually deep pending pool about to
land, or that INSP's continuous DHIS2 cleaning has replaced the episodic dump. The
observed cadence was 28 May → 16 June → 22 July (≈ 4–5 weeks); **52 days had
elapsed by the anchor and 55 by the forecast date**. Last week's remaining window
was 6–17 September; 6–12 September passed clean, so the remaining window is
≈ **13–24 September**, straddling **+1** (week to 09-20) and **+2** (09-27) of this
cohort. `H_k` is nudged forward accordingly (§4).

**One batch-like event did occur, on the laboratory side.** On 10 September
Haut-Uélé analysed **236 samples** against 19, 3 and 21 on the three preceding
days, at a positivity of **2.5%** — a ten-fold, low-yield volume spike that is the
signature of a peripheral sample backlog being cleared rather than of new alerting.
It surfaced 6 positives. This is direct in-week evidence that batch catch-up in this
outbreak now happens through the *laboratory* and the provincial pipeline rather
than through a single national DHIS2 dump, which is why `q` is held near its level
even after seven clean weeks.

**Death *attribution* backlog is growing again.** Confirmed deaths that occurred in
Ituri treatment centres and are still "to be allocated" by health zone: **366
(5 Sep) → 387 (7 Sep) → 408 (8 Sep)** — **+42 across three reporting days against
~30 Ituri intra-CTE deaths announced on 7–8 September**, i.e. the queue grew
*faster* than the flow into it, against **+27 against 54 (50%)** across 31 Aug–5 Sep
and **+96 against ~121 (≈80%)** across 23–30 August. These deaths *are* in the
national count; what lags is their geographic attribution. National death counting
is fast; death attribution is not — and the attribution queue has stopped draining.
(No figure is published for 9–12 September in this snapshot.)

### 3.4 Right-truncation of the current week

* **Mechanical truncation.** The published record at week-end covers **6 of 7**
  occurrence days (`cut_0 = 5`); an occurrence on Saturday 12 September has a
  0.5-day availability window and one on Sunday 13 September has none at all.
  Even so, the binding constraint is not the calendar: averaged over the cohort's
  occurrence days, the routine delay CDF at `cut_0` is **0.129** for cases and
  **0.312** for deaths, i.e. only about **one in eight** of the cohort's
  *eventually-reported* cases could physically be in print.
* **Both authorities flag the most recent period incomplete.** INSP carries
  standing footnotes that figures "are liable to change after harmonisation of
  data across the levels of the health pyramid", that **deaths among confirmed
  cases are underestimated because diagnostic confirmation is late** (since
  25 May), and that "the fluctuations of an epidemic curve … must be interpreted
  with caution because of notification delays and the progressive consolidation
  of the data", with the most recent period "explicitly flagged as potentially
  incomplete". WHO, for 6 September, cautions that the 21-day national decline
  (cases −5.3%, deaths −9.9%) "should be interpreted cautiously given reporting
  delays and retrospective data reconciliation".
* **Alert verification deteriorated sharply — this week's single largest
  truncation signal.** Like-for-like over six INSP reporting days, alerts verified
  fell from **11 109 / 12 324 = 90.1%** in week 36 to **9 600 / 11 744 = 81.7%** in
  week 37, on an essentially unchanged volume (2 054 → **1 957 alerts/day**). On
  **8 September only 1 389 of 2 140 (64.9%)** were verified — more than a third of
  the day's alerts left unresolved. An unverified alert is, by construction, an
  occurrence whose classification is *pending*, not absent: it is recoverable
  delay, and it is the mechanism that puts mass into `+1` rather than into the
  permanent residual.
* **Occurrence-date completeness has not been re-measured and is now six weeks
  stale.** The last published measurement is for the data of **3 August**: INSP's
  symptom-onset curve rested on **3 066 confirmed cases with vital status and
  date of symptom onset** against a cumulative of 3 874 ⇒ onset coverage
  **79.1%**. On 27 July: onset 2 567/3 360 = **76.4%**, notification-week
  2 931/3 360 = **87.2%**, mortality pyramid **864 of 1 487 confirmed deaths =
  58.1%**. No newer figure appears in this snapshot.
* **A seventh province with no surveillance pipeline at all.** Sud Ubangi's alert
  indicators — received, verified, validated, investigated, transferred — are
  carried as **'not available' on both 11 and 12 September**, and the province
  appears in none of the point-of-entry, infection-prevention, case-management,
  risk-communication or logistics sections; the listing of contacts around its
  first case was still under way on 11 September. Its index case is the single
  starkest delay observation in the repo: a 23-year-old man who **left South Kivu
  on 10 July 2026** and was **confirmed post-mortem on 10 September 2026**,
  having transited Kisangani (a room of the REKAPI polyclinic in Kabondo, Tshopo,
  was decontaminated after his passage).
* **Pillars and provinces intermittently invisible inside the week.** Bas-Uélé
  transmitted no point-of-entry report on 9 or 10 September and no logistics data
  at all on 9, 11 or 12 September, with case-management completeness of **38%
  (5 of 13)** on 12 September; alerts were reported by only **five of seven**
  provinces on 10 September; North Kivu's security pillar transmitted nothing on
  10 or 11 September; **five Haut-Uélé crossings (Dusu, Apodo, Aungba, Gossamu,
  Doko) failed to report on 12 September for want of network**; and the
  12 September report carries **two different national contact-follow-up figures —
  88.0% on its cover against 91.3% in its surveillance section**.
* **"Weak encoding of alerts in the DHIS2 Tracker in Ituri"** is listed as a
  named challenge on **both 11 and 12 September** — a data-entry, not a
  case-finding, failure, and therefore squarely recoverable delay.

### 3.5 Delay-shape evidence (fast lab catch-up vs long drag)

*Faster:*

* **The post-mortem-ascertained share of confirmations held steady**:
  **170 of 514 = 33.1%** in week 37 against **171/504 = 33.9%** in week 36 — the
  channel that by construction carries the longest onset→report delay (a case
  first ascertained post-mortem cannot have been reported before the patient died)
  neither grew nor shrank. After last week's 4.1-point improvement this is a
  consolidation, not a reversal.
* **Ituri post-mortem swab coverage recovered strongly**: **356 of 532 death
  alerts = 66.9%** over 7–12 September, against week 36's **338/577 = 58.6%**
  (+8.3 points). More important for *delay* rather than *loss*, the stated cause
  of failure shifted: week 36 recorded **108 bodies not swabbed because of
  community resistance** in six days, whereas week 37's named failures are "for
  lack of teams and of inputs" at Mandima and Fataki and lack of transport at
  Kilo, Nia-Nia, Mandima and Fataki. A body released unswabbed for want of a
  reagent is much more likely to be re-captured later than one released against
  community refusal.
* **North Kivu safe-and-dignified-burial swabbing is essentially complete**:
  **287 of 296 bodies (97.0%)** over 7–12 September, with a stable standing
  carry-over of only 19–24 files a day.
* **The intra-CTE (fast) share of announced deaths rose again**: 10/41, 24/43,
  10/39, 18/49, 7/39, 10/38 → **79 of 249 = 31.7%**, against week 36's **54/225 =
  24.0%**. Deaths inside a treatment or transit centre appear in the same day's
  patient-movement table, so the fast channel *expanded* by 7.7 points.
* **Laboratory throughput up and national positivity down**: **2 157 samples over
  7–10 September ≈ 539/day** against week 36's **2 891 over six days ≈ 482/day**,
  with national positivity falling **17.4% → 15.6%**. Ituri specifically ran
  **306 samples/day at 14.1% positivity** against 298/day at 17.3% — rising volume
  on falling positivity is the signature of a net *widening* relative to
  transmission. WHO (6 September) reports **25 active laboratories** (nine open
  RT-PCR, 16 RadiOne near-point-of-care) with "a combined testing capacity of more
  than 3 180 samples per day", up from 22 labs, new capacity at **Lita**, RadiOne
  "providing results in less than one hour", and the **first BDBV-specific
  molecular diagnostic listed under Emergency Use Listing**.
* **Contact follow-up stable to slightly better on a larger base**: 88.3, 86.5,
  84.4, 87.6, 87.5, 91.3% → mean **87.6%** (87.0% if the 12 September cover figure
  of 88.0% is preferred to its surveillance section's 91.3%), against week 36's
  **87.1%**, on a base rising from 24 719 to **26 816** contacts. WHO for
  31 Aug–6 Sep: 24 312 contacts requiring daily follow-up, **21 120 (86.9%) seen**,
  up from 84.6% in 25–30 August.
* **Every validated suspected case was investigated on every day**: 329, 408, 386,
  429, 372, 445 = **2 369 validated, 100% investigated**.

*Slower:*

* **Alert verification 90.1% → 81.7%** (§3.4) — the week's dominant adverse signal.
* **North Kivu positivity rose again on unchanged volume**: **143 of 586 = 24.4%**
  at 146 samples/day, against week 36's **164/905 = 18.1%** at 151/day and week
  35's 9.1%. A net that is *not* growing in the one province WHO says is
  accelerating **+47.4%** and that took >53% of each of the last two days'
  confirmations.
* **A seventh province with no pipeline, and a two-month-old index exposure**
  (§3.4). Sud Ubangi sits on the fluvial corridor, not the eastern road network;
  it is absent from every OD matrix in the mobility mirror that covers the
  epicentre (the IDP matrix is 44 zones of Ituri/North Kivu and neighbours; the
  cross-border vector is 7 zones on the Uganda axis).
* **Peripheral geography unchanged.** OSRM road times still put **Buta 20.3 h from
  Bunia**, **Ganga 4.6 h from Buta**, **Viadana 8.4 h from Buta**, **Wamba 3.2 h
  from Isiro**. Bas-Uélé notified a confirmed case on 11 September at Ganga
  "after more than 10 days" of silence — a peripheral province's reporting arrives
  in lumps, not a stream. The **Rubi Lisanga reference health centre in Buta was
  closed for 23 days**, interrupting the zone's priority activities.
* **Post-mortem ascertainment at the crossings failed on 12 September**: of five
  bodies intercepted at Ituri points of control (three at Kasenyi, Tchomia; two in
  Mahagi), **three passed without any swab document** — 40% swabbed in Ituri, 50%
  (three of six) nationally.
* **Points of entry still sub-functional**: only **18 of Tshopo's 30** planned
  points of control activated on 11 and 12 September (12 of 30 on 9 September);
  Haut-Uélé's reporting completeness **54.5% (6 of 11)**; South Kivu **55.5%**; the
  Avakubi crossing in Ituri still prevented from entering service by insecurity,
  although the indicator tables carry 100% functionality. 253 549 and 253 819
  travellers passed on 7 and 8 September for **seven alerts each day**.
* **The EWARS caveat still applies**: in the 2018–20 DRC response investigation
  began within two hours for 96.6% of alerts, yet ~92% of alerts failed the case
  definition "because of a time lag of days between symptom onset … and the
  symptoms that were actually present". **The binding delay is onset→alert, not
  the laboratory** — which is why abundant testing capacity does not translate
  one-for-one into a shorter delay.

*Deaths specifically.* The two structural facts carried over from last week's
re-specification both held in week 37: INSP's daily "community deaths confirmed by
swab" continues to equal that day's deceased-positive laboratory output, and the
burial pillars continue to clear death alerts within the day with only ~19–24
files carried over in North Kivu. So a community death that is alerted and swabbed
still reaches the national count in roughly **1–4 days**. The long tail remains
real but narrow: deaths never alerted at the time and surfaced by later record
review (the Mongbwalu precedent — a retrospective review surfaced 45 previously
unnotified community deaths) and retrospective attachment of earlier deaths (North
Kivu, 2 August: the cumulative advanced 23 although only 14 deaths occurred in the
24 hours, **nine being earlier deaths attached retrospectively**). WHO's mortality
timing — "more than half (55.4%) of all confirmed deaths continue to occur outside
designated treatment facilities" and "a median interval of eight days from symptom
onset to death" — is what places the *case* post-mortem channel ~3.5 d behind the
living channel.

*Confounder — testing scale-up.* Scale-up simultaneously **accelerates** catch-up
for the current cohort and **surfaces older backlog** (the Haut-Uélé 236-sample day
is this week's example), making the current week look more complete than it is.
This is why the harmonisation channel is modelled separately from the routine
delay, and why the growth tilt is set at zero rather than tracking the reported
flow.

### 3.6 Uganda

* 0 new confirmed cases on every day **2026-06-22 → 2026-07-28**; 20 cumulative
  confirmed, 2 deaths, 18 recoveries, **0 contacts under follow-up**;
  `latest_total_persons_tested` 3 525, unchanged.
* **Outbreak declared over by MoH on 2026-07-28**; **WHO SitRep 17 (data as of
  2026-09-06) now lists Uganda's status as "ended"**. Any later confirmed case is
  a **re-introduction**.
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
* **The publication channel remains the dominant Ugandan uncertainty.** The
  dashboard has now been frozen **49 days**, so the model keeps the explicit
  three-regime mixture introduced last week: **0.35** immediate national
  announcement (`cut_0 = 6`), **0.50** the record reaches us only through a lagged
  bulletin (`U{1..5}`), **0.15** nothing published inside the cohort week
  (`cut_0 = 0`). Nothing in this snapshot argues for changing those weights, so
  Uganda's numbers move only at the third decimal (§6).

---

## 4. Model and delay PMF

Implemented in `reasoning/2026-09-15_future-underreporting-full_model.py`
(seed 20260915, 400 000 Monte-Carlo draws), parameters in `..._frame.json`.
Structure = the standard nowcasting decomposition (occurrence intensity ×
reporting-delay PMF; NobBS / chain ladder), applied **analytically to a single
occurrence week** because no reporting triangle is observable (§3.2). For
horizon *k* with cut-off `cut_k` days after Monday 2026-09-07:

```
p_k = alpha * [ (1 - q) * E_u[ F_routine(cut_k - u + 0.5) ] + q * H_k ]

unreported_this_week    = 1 - p_0
late_report_fraction_+k = p_k - p_{k-1}
still_unreported_+k     = 1 - p_k
```

The identity `unreported_this_week = Σ_k late_+k + still_+4` is algebraic:
`Σ_{k=1..4}(p_k − p_{k−1}) + (1 − p_4) = 1 − p_0`.

* **`cut_0 = 5`** for DRC — the data day Saturday 2026-09-12, published Sunday
  2026-09-13 = `current_week_ending`; `cut_k = 5 + 7k` (12, 19, 26, 33) are the
  data days published on the four horizon week-endings (§2). Uganda: the
  three-regime publication mixture of §3.6.
* **`alpha`** — fraction of true occurrences **ever** captured, **imported** from
  `forecasts/underreporting/2026-09-08_full.csv` so the `+4` residual is a genuine
  bridge and not a second, independent claim: DRC cases **0.413**
  (90% 0.313–0.537), DRC deaths **0.624** (0.516–0.737), Uganda cases **0.874**
  (0.721–0.956), Uganda deaths **0.665** (0.486–0.803). **There is no 2026-09-15
  permanent-undercount vintage in the repo**, so this one is seven days stale
  against the DRC anchor; the concentration divisor is therefore widened from
  **1.06 to 1.12** — 1.06 being the standing allowance for applying a
  *cumulative-outbreak* ascertainment level to a single recent week's cohort, the
  remainder the staleness allowance. Centres are **not** re-estimated here: the
  permanent undercount is a separate task's product, and this note inherits it.
* **`q`** — **0.128** for cases (Beta conc 33) and **0.152** for deaths (conc 31),
  calibrated in §3.3 and asserted inside their brackets by the check script.
* **`F_routine`** — routine occurrence → national-report delay, specified as a
  mixture whose components are the ascertainment channels actually observed in
  week 37 rather than a single opaque lognormal.
  * **DRC cases** — two components.
    *Living at confirmation* (weight 1 − w, w ~ Beta(mean **0.331**, conc 24) =
    the observed post-mortem-ascertained share, 170/514): lognormal median
    **7.0 d** (draw-level log-sd 0.25, clipped 4–12 d), s ~ U(0.55, 1.00). Floor =
    Vossler et al.'s onset→removal 4.6–6.0 d plus sampling, laboratory and
    national aggregation.
    *Deceased at confirmation / post-mortem swab* (weight w): median **10.8 d**
    (clipped 6.5–**19**), s ~ U(0.65, **1.25**) — WHO's 8-day median onset→death
    plus swab, laboratory and report, with the tail **lengthened this run**
    (10.5 → 10.8 d centre, upper clip 18 → 19 d, upper s 1.20 → 1.25) for the
    seventh province with no pipeline, the fluvial-corridor geography and the
    8-point fall in alert verification.
    Marginally: **median 8.00 d, mean 12.41 d, F(7 d) = 0.442, F(14 d) = 0.740,
    F(21 d) = 0.860, F(28 d) = 0.916**. The mean sits just above
    Akhmetzhanov/Nishiura's North Kivu **11.6–11.7 d**, Mizumoto's September-2019
    **11.0 d** and Tariq's last-four-weeks **11.9 d**, and far below Mizumoto's
    February-2019 **25.7 d**; the median sits just above the species-matched
    Bundibugyo-2007 onset→confirmation mean of **7.4 d**. Net of a slightly
    smaller post-mortem weight (0.357 → 0.331) and a slightly heavier tail, the
    marginal mean is essentially unchanged from last week's ≈12.2 d.
  * **DRC deaths** — three components, indexed by **date of death**.
    *Fast* (death of an already-confirmed patient inside a treatment/transit
    centre, in the same day's patient-movement table): weight ~ Beta(mean
    **0.25**, conc 18), median **1.6 d** (clipped 0.7–4.0), s ~ U(0.45, 0.85).
    **Raised 0.20 → 0.25** with the observed intra-CTE share (24.0% → 31.7%), but
    still set below it because many intra-CTE deaths are of patients only just
    confirmed and so inherit the case delay.
    *Medium* (community death → burial alert → post-mortem swab → laboratory →
    report): the remaining weight (≈ 0.56), median **4.0 d** (clipped 2–8),
    s ~ U(0.65, 1.10) — the operational evidence of §3.5, unchanged.
    *Slow tail* (deaths never alerted at the time, surfaced by later community
    investigation, record review or re-sampling): weight ~ Beta(mean **0.19**,
    conc 16), median **16 d** (clipped 8–32), s ~ U(0.80, 1.35). **Trimmed
    0.20 → 0.19** on Ituri swab coverage 58.6% → 66.9% and North Kivu burial
    swabbing at 97.0%.
    Marginally: **median 3.75 d, mean 9.11 d, F(2 d) = 0.286, F(7 d) = 0.699,
    F(14 d) = 0.848** — a touch faster in the body than last week's median 4.0 d /
    F(7) 0.68, entirely from the fast-channel weight.
  * **Uganda cases** — lognormal median **6.0 d** (the observed onset→
    confirmation interval of Uganda's own last case; clipped 2–16),
    s ~ U(0.55, 1.00), marginal median 6.25 d / mean 8.59 d. **Uganda deaths** —
    median **7.5 d** (clipped 2.5–20), s ~ U(0.60, 1.05), marginal median 7.50 d /
    mean 11.09 d. Both unchanged; the Bundibugyo-2007 range of 2–16 days is spanned
    by the log-sd 0.25 median jitter.
* **`H_k`** — cumulative harmonisation delivery, Dirichlet (conc 13) on weekly
  shares (+1, +2, +3, +4, >+4):
  * DRC cases **(0.22, 0.27, 0.19, 0.12, 0.20)**, deaths **(0.23, 0.27, 0.18,
    0.12, 0.20)** — nudged one notch further forward than last week's
    (0.20, 0.26, 0.20, 0.13, 0.21), because the remaining dump window (13–24 Sep)
    now sits squarely in **+1/+2** of this cohort. Still peaked at **+2** rather
    than +1 because a consolidation only a week after the occurrence week captures
    only the part already sitting in the provincial databases.
  * Uganda **(0.45, 0.30, 0.13, 0.07, 0.05)** — fast, small channel, unchanged.
* **Occurrence-day weights** ∝ exp(r·u), **r ~ N(0.000, 0.015)/day** for DRC
  (≈ ×1.00/week, 90% ≈ ×0.90–×1.11), against last week's N(+0.002, 0.015). The
  re-centring to exactly zero follows the flat reported case flow (586 → ≈587,
  ×1.00) and holds the tension between WHO's −5.3% national 21-day change and its
  North Kivu +47.4% / Haut-Uélé +14.0% plus a seventh province. Flat for Uganda.
  Per Charniga et al., the growth tilt is applied **only** to the occurrence-day
  weights, never jointly with the truncation correction.

Because `p_k` is monotone in *k* within every draw, `still_unreported` medians are
monotone and the coherence identities hold exactly; published median
`late_report_+k` values are the differences of the **rounded (3-dp)**
`still_unreported` medians, so the identities hold exactly *as published* rather
than merely to within rounding. Intervals are the empirical quantiles of the
increments, widened where necessary to contain the published median. All values
clipped to [0.005, 0.995].

### 4.1 Implied conditional weekly delay PMF (share of **eventually-reported** occurrences)

| country / metric | α (ever reported) | lag 0 | +1 | +2 | +3 | +4 | >+4 |
|---|---|---|---|---|---|---|---|
| DRC cases | 0.412 | 0.105 | 0.413 | 0.230 | 0.106 | 0.055 | 0.091 |
| DRC deaths | 0.626 | 0.269 | 0.411 | 0.133 | 0.066 | 0.039 | 0.083 |
| Uganda cases | 0.888 | 0.092 | 0.504 | 0.253 | 0.084 | 0.034 | 0.033 |
| Uganda deaths | 0.671 | 0.067 | 0.427 | 0.278 | 0.114 | 0.051 | 0.063 |

Read as: of every 100 DRC cases of this cohort that will **ever** be reported,
~11 were in the SitReps published by 13 September, ~41 arrive in the week to
20 September, ~23 in the week to 27 September, ~11 in +3, ~6 in +4 and ~9 only
later. The deaths PMF keeps a much larger lag-0 mass (~27 per 100) with a similar
far tail. The ~8–9% beyond `+4` is deliberate and is the one parameter with direct
external support for *this* surveillance system: Nowcast-It treats DRC Ebola
incidence as "true" only **eight weeks** after onset (§1.3).

---

## 5. Results (fractions of the week-37 TRUE cohort; medians)

| country | metric | `unreported_this_week` (90%) | late +1 | +2 | +3 | +4 | Σ late | `still_unreported_+4` (90%) |
|---|---|---|---|---|---|---|---|---|
| DRC | cases | **0.957** (0.922–0.979) | 0.170 | 0.095 | 0.044 | 0.022 | **0.331** | **0.626** (0.511–0.731) |
| DRC | deaths | **0.832** (0.763–0.889) | 0.257 | 0.083 | 0.041 | 0.025 | **0.406** | **0.426** (0.316–0.542) |
| Uganda | cases | **0.918** (0.712–0.995) | 0.447 | 0.225 | 0.075 | 0.030 | **0.777** | **0.141** (0.048–0.302) |
| Uganda | deaths | **0.955** (0.822–0.995) | 0.287 | 0.186 | 0.076 | 0.035 | **0.584** | **0.371** (0.217–0.546) |

More than half of DRC's recoverable backfill arrives in week **+1** (0.170 of
0.331 for cases, 0.257 of 0.406 for deaths). DRC **cases** carry by far the
largest non-recoverable residual — 0.626 of the cohort still missing at +4, so
roughly **two-thirds of the case gap is not recoverable within four weeks**. For
DRC **deaths** the recoverable and non-recoverable shares remain close
(0.406 against 0.426).

**Implied counts for context** (`..._implied_counts.py`; these need the extra
ingredient of a week-37 seven-day reported flow, ≈ 587 cases / 293 deaths, and a
steady-state assumption that a week's eventual total equals its reported flow —
milder than in the two previous vintages now that the flow is flat):

| DRC | true week-37 cohort | on time | late +1 | +2 | +3 | +4 | recoverable | still missing at +4 | of which never captured |
|---|---|---|---|---|---|---|---|---|---|
| cases | ≈ **1 421** | 61 | 242 | 135 | 63 | 31 | **470** | 890 | 834 (permanent) + 55 after +4 |
| deaths | ≈ **469** | 79 | 121 | 39 | 19 | 12 | **191** | 200 | 176 (permanent) + 23 after +4 |

So of the ~514 confirmed cases printed in week 37's six reports, only ~61 actually
belong to week-37 onsets; ~470 more week-37 cases should surface over the following
four weeks, and ~890 will not within that window. Uganda's implied counts are **0**
by construction (expected true week-37 cohort = 0).

**Vintage comparison — like-for-like this week.** Both vintages use `cut_0 = 5`,
so horizon 0 is directly comparable; the model also computes the `cut_0 = 6`
counterfactual on a separate RNG stream for continuity with the older vintages.

| series | horizon 0, 2026-09-08 | horizon 0, **2026-09-15** | `cut_0 = 6` counterfactual (08→15) | `still_+4` (08→15) |
|---|---|---|---|---|
| DRC cases | 0.957 | **0.957** | 0.937 → **0.936** | 0.625 → **0.626** |
| DRC deaths | 0.841 | **0.832** | 0.792 → **0.781** | 0.429 → **0.426** |
| Uganda cases | 0.917 | **0.918** | — (random `cut_0`) | 0.142 → **0.141** |
| Uganda deaths | 0.955 | **0.955** | — | 0.372 → **0.371** |

**DRC cases are flat** — the week's good news (Ituri swab coverage +8.3 points,
laboratory throughput +12% on falling national positivity, post-mortem share
steady, contact follow-up stable on a larger base) is almost exactly offset by its
bad news (alert verification 90.1% → 81.7%, North Kivu positivity 18.1% → 24.4%,
a seventh province with no surveillance pipeline, a wider `alpha` for staleness).
**DRC deaths improved 0.009**, almost entirely from the fast intra-CTE channel
expanding 24.0% → 31.7%; the growing Ituri attribution queue takes part of that
back. This is the smallest week-on-week movement of the series so far, which is
what one should expect once the big methodological re-specifications (the
community-death channel, the species-matched case anchor) have already been made.

---

## 6. Parameter-by-parameter deltas from the 2026-09-08 prior

| parameter | 2026-09-08 | 2026-09-15 | why |
|---|---|---|---|
| `current_week` / anchor | wk36, DRC 2026-09-05 (SitRep 114) | **wk37, DRC 2026-09-12 (SitRep 121)** | new snapshot |
| `cut_0` (DRC) | 5 | **5** | unchanged — and now *justified* rather than apologised for: the Saturday data day is published on the Sunday week-ending, so `p_k` = "published by horizon_week_ending" exactly (§2) |
| case delay | mixture, median 8.0 d, mean ≈ 12.2 d; deceased weight 0.357, deceased median 10.5 d (clip 6.5–18) | **median 8.00 d, mean 12.41 d; deceased weight 0.331, deceased median 10.8 d (clip 6.5–19, s to 1.25)** | post-mortem-ascertained share 33.9% → 33.1%; tail lengthened for Sud Ubangi (no pipeline, 2-month-old index exposure), the fluvial corridor and alert verification 90.1% → 81.7% |
| death delay | fast 0.20 @ 1.6 d + medium ~0.60 @ 4.0 d + slow 0.20 @ 16 d, median 4.0 d | **fast 0.25 + medium ~0.56 + slow 0.19, median 3.75 d, mean 9.11 d** | intra-CTE share 24.0% → 31.7%; Ituri post-mortem swab coverage 58.6% → 66.9%; North Kivu burial swabbing 97.0% |
| `q` cases / deaths | 0.130 / 0.155, conc 36 / 34 | **0.128 / 0.152, conc 33 / 31** | recalibrated on weeks 33–37 volumes (brackets 0.094–0.164 and 0.115–0.207); concentration loosened a third time for a seventh clean week |
| `H_k` | cases (0.20, 0.26, 0.20, 0.13, 0.21) | **cases (0.22, 0.27, 0.19, 0.12, 0.20)**, deaths (0.23, 0.27, 0.18, 0.12, 0.20) | the remaining dump window has slid to 13–24 Sep, now squarely +1/+2 of this cohort |
| growth `r` | N(+0.002, 0.015)/day | **N(0.000, 0.015)/day** | reported case flow flat (586 → ≈587, ×1.00) against WHO's North Kivu +47.4% and a seventh province — the prior straddles both |
| `alpha` | imported from the **same-day** 2026-09-08 vintage, conc ÷ 1.06 | **imported from the 2026-09-08 vintage again (no newer one exists), conc ÷ 1.12** | the bridge is now seven days stale on the DRC side; centres untouched, spread widened |
| Sunday truncation factor | Sunday share measured on wk33–35 | **wk33–36** | week 36's realised Sunday (18.5% of the week's deaths) corrects the −5.4% death bias found ex post |
| Uganda | 0.35 / 0.50 / 0.15 publication mixture; delays 6.0 / 7.5 d | **unchanged** | nothing in the snapshot moved: dashboard still frozen (42 → 49 days), WHO status "controlled" → **"ended"**, totals identical |
| method sources | NobBS, Nowcast-It, Charniga, baselinenowcast, Akhmetzhanov, Tariq, Mizumoto, Vossler, Uganda review | **+ Höhle & an der Heiden 2014**; Nowcast-It's **eight-week** DRC-Ebola completeness horizon now cited for the `>+4` mass; Akhmetzhanov authorship corrected | see §1.3 |

---

## 7. The bridge to permanent underreporting — and what this is *not*

`still_unreported_+4` is the fraction of the week-37 true cohort still missing four
weeks on. It is **not** the permanent undercount; it is an upper bound on it,
because a little more arrives after +4. The separately estimated permanent
undercount (`forecasts/underreporting/2026-09-08_full.csv`, `underreporting_rate`)
and this note's residual:

| country | metric | permanent undercount (never captured) | `still_unreported_+4` | gap = arrives after +4 |
|---|---|---|---|---|
| DRC | cases | 0.587 | **0.626** | 0.039 |
| DRC | deaths | 0.376 | **0.426** | 0.050 |
| Uganda | cases | 0.126 | **0.141** | 0.015 |
| Uganda | deaths | 0.335 | **0.371** | 0.036 |

The check script asserts `still_+4 ≥ permanent` for all four series (and that the
gap stays below 0.12). Two distinctions matter for reading this note:

1. **Recoverable ≠ never reported.** DRC's headline 0.957 for cases means only
   that ~4% of week-37 onsets were in the SitReps published by 13 September; a
   third of the cohort arrives as late reports within four weeks. Unreported
   *this week* is overwhelmingly a timing statement, and this week the timing
   story is unusually visible: 2 144 of 11 744 alerts (18.3%) were left unverified
   inside the cohort week, and those are pending classifications, not losses.
2. **The residual is where the permanent undercount lives.** Of the 0.626 still
   missing at +4, 0.587 is the separately estimated share that will never be
   captured at all — cases in zones with no active case-finding, bodies released
   unswabbed, the contacts never listed (Sud Ubangi's first case's contacts were
   still being listed two days after confirmation). This note does not re-estimate
   that; it inherits it, and it inherits it a week stale.

---

## 8. Main uncertainties

1. **No reporting triangle.** The single largest weakness. The delay PMF is
   *specified* from operational evidence and the literature, not *fitted* to
   reference-date × delay data, because that data does not exist for this
   outbreak. Every horizon-0 number is therefore only as good as the assumed
   onset→report distribution; the 90% intervals are wide for that reason.
2. **`alpha` is now a week stale, and it drives the residual almost
   one-for-one.** No 2026-09-15 permanent-undercount vintage exists in the repo,
   so the bridge in §7 is anchored on 2026-09-05 data while this note is anchored
   on 2026-09-12. The concentration divisor was widened 1.06 → 1.12 to acknowledge
   that, but a widened prior is not the same as a current estimate: if the
   permanent-undercount task has moved since, `still_+4` moves with it.
3. **The verification collapse is ambiguous.** Alert verification fell 90.1% →
   81.7% with 64.9% on 8 September. Read as *delay*, the unverified alerts are
   pending and land in +1 (which is how the model treats them). Read as
   *capacity loss*, some of them are never resolved and belong in the permanent
   residual instead. The model's split between the two is a judgement, not a
   measurement, and it is the main reason DRC cases did not improve this week.
4. **The harmonisation dump is 52 days overdue after seven clean weeks.** Either
   a large batch lands in +1/+2 (in which case `q` is too small and `H_k` too flat)
   or the episodic regime has ended for good and been replaced by continuous
   provincial/laboratory catch-up of the Haut-Uélé-236-samples kind (in which case
   `q` is too large). The Beta concentration has now been loosened three times for
   exactly this reason, but the bimodality is not representable in a single Beta.
5. **Sud Ubangi is a single observation doing a lot of work.** One case, one
   province, zero surveillance data — but with a two-month interval between the
   index case's departure from South Kivu and his post-mortem confirmation. It is
   used only to lengthen the post-mortem tail (clip 18 → 19 d, upper s 1.20 →
   1.25), which is deliberately modest; if the fluvial corridor becomes a real
   transmission axis rather than a single importation, the tail is too light.
6. **Occurrence-date completeness is six weeks stale.** The last published
   onset-curve coverage is 79.1% (data of 3 August). If onset ascertainment has
   deteriorated with the shift into North Kivu, Haut-Uélé, Bas-Uélé, Tshopo and
   now Sud Ubangi, the true delay is longer than modelled.
7. **The death-attribution queue points the other way from the death delay.** The
   fast intra-CTE channel expanded (which shortens the modelled death delay) while
   the Ituri "to be allocated" block grew faster than its inflow (+42 in three days
   against ~30 intra-CTE deaths). The model treats attribution as a *geographic*
   lag that does not affect national death counting; if part of that queue actually
   reflects deaths entering the national total late, the death delay is understated.
8. **Uganda's rows are conditional on an event with expected count zero.** Their
   width (0.712–0.995 for cases at horizon 0) is dominated by the publication
   regime, not by epidemiology, and the regime weights (0.35 / 0.50 / 0.15) are a
   judgement about how a re-introduction would be announced, not a measurement.
9. **The steady-state step in the implied counts.** The count table in §5 assumes
   a week's eventual total equals its reported flow. With the flow now flat this is
   milder than in the last two vintages, but it still ignores that week 37's cohort
   is larger than week 37's *reports* by exactly the backfill being estimated. The
   forecast itself is in fractions and does not depend on it.
