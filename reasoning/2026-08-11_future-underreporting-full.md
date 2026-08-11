# Reporting-delay / backfill nowcast — most recent reporting week
## 2026 Bundibugyo virus disease outbreak, DR Congo (+ cross-border Uganda)

| field | value |
|---|---|
| `forecast_date` | **2026-08-11** |
| `current_week_ending` | **2026-08-09** (ISO week 32, Mon 2026-08-03 → Sun 2026-08-09) |
| `anchor_date` | **DRC 2026-08-08** (last row of the in-repo DRC series = INSP SitRep N° 085, reporting day 2026-08-07); **Uganda 2026-07-28** (dashboard as-of date) |
| affected countries | **DRC** (active transmission, 53 of 140 health zones, five provinces). **Uganda** retained per task, but has **no active transmission** — outbreak declared over 2026-07-28 (see §2). France / Germany excluded (single imported / medevac cases, no local transmission). |
| horizons | `+1` 2026-08-16 · `+2` 2026-08-23 · `+3` 2026-08-30 · `+4` 2026-09-06 |
| output | `forecasts/future_underreporting/2026-08-11_full.csv` (36 rows = 18 per country) |
| model | `reasoning/2026-08-11_future-underreporting-full_model.py` (seed 20260811, 400 000 draws) |
| self-check | `reasoning/2026-08-11_future-underreporting-full_check.py` — ALL CHECKS PASSED |

**What is estimated.** For the cohort of **true occurrences** falling in the week
ending 2026-08-09 (symptom onset for cases, date of death for deaths):
`unreported_this_week` = share not in that week's reports as of the anchor;
`late_report_fraction` = incremental share arriving as **late reports** in each of
the following four weeks; `still_unreported_fraction` = cumulative share still
missing. This is **recoverable reporting delay / backfill**, not the permanent
undercount. The `+4` residual is the *bridge* to the separately estimated
permanent undercount (§7).

**Headline (medians, fractions of the week-32 TRUE cohort).**

| country | metric | `unreported_this_week` (90%) | Σ late `+1..+4` | `still_unreported_+4` (90%) |
|---|---|---|---|---|
| DRC | cases | **0.972** (0.938–0.990) | 0.360 | **0.612** (0.488–0.727) |
| DRC | deaths | **0.901** (0.837–0.946) | 0.453 | **0.448** (0.340–0.559) |
| Uganda | cases | **0.959** (0.812–0.995) | 0.787 | **0.172** (0.064–0.344) |
| Uganda | deaths | **0.978** (0.889–0.995) | 0.593 | **0.385** (0.223–0.567) |

---

## 1. Sources

### 1.1 In-repo numerical time series (all outbreak figures trace here)

| file | what is used |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | national cumulative confirmed cases / confirmed deaths / recoveries / suspected-case indicators by report date, **2026-05-14 → 2026-08-08**. Last row 2026-08-08: **4 209 confirmed cases, 1 916 confirmed deaths, 828 recoveries, 595 suspected cases in isolation.** |
| `data/processed/DRC_numerical_data_daily_metadata.json` | provenance: <https://raw.githubusercontent.com/INRB-UMIE/BDBV2026-Data/main/data/insp_sitrep/processed/> (`latest_date` 2026-08-08, `latest_value` 4 209 / 1 916 / 828). Also the INSP fallback records that pin the SitRep numbers and URLs: N° 083 <https://insp.cd/sitrep-n083-mve-b_05-08-2026/>, N° 084 <https://insp.cd/sitrep-n084-mvebdb-06-08-2026/>, N° 085 <https://insp.cd/sitrep-n085-mvebdb-07-08-2026/>. |
| `data/processed/uganda/numerical_data_uganda_cases.csv`, `..._numerical_values.csv`, `..._metadata.json` | Uganda: **0 new confirmed cases every day 2026-06-22 → 2026-07-28**; 20 cumulative confirmed, 2 deaths, 18 recoveries, **0 contacts under follow-up**, 2 482 persons tested, 5 465 travellers screened. `dashboard_as_of_date` **2026-07-28**, `dashboard_updated_relative` "Updated 10 days ago" — the dashboard has not moved since the end-of-outbreak declaration. |
| git vintages of the DRC series (commits `29aaf8c` 2026-07-28, `238abde` 2026-08-04, `dad9334` 2026-08-11) | **empirical revision test** — see §3.2. |

**Three data-quality defects in the current week had to be repaired** (all repairs
traced to in-repo files, authoritative source preferred):

* the **2026-08-05** row carries only `national_suspected_cases_under_investigation`
  = 14 673 (the SitRep N° 083 grid scrape failed for the confirmed columns);
* the **2026-08-06** row is a **mis-parsed grid** — `5` cases / `53` deaths / `3`
  recoveries / `4` suspected / `2` in isolation, i.e. not cumulative values at all
  (the metadata's `insp_gap_fallbacks` entry for 2026-08-06 shows exactly these
  five numbers being lifted from SitRep N° 084);
* there is **no row for 2026-08-07** (the SitRep N° 085 fallback returned
  `"values": {}`), and the 2026-08-08 row carries SitRep N° 085's numbers, whose
  **reporting day is 7 August** — a one-day dating ambiguity, handled in the model
  by drawing `cut_0` from {4, 5} (§4).

The missing cumulative values are recovered from `data/spread-summaries/spread_summary.json`,
which quotes the SitReps directly: **N° 083 (reporting day 5 Aug) 4 053 / 1 850**;
**N° 084 (6 Aug) 4 120 / 1 887**; **N° 085 (7 Aug) 4 209 / 1 916** — the last of
which reconciles exactly with the CSV's 2026-08-08 row, confirming the dating
offset rather than a missing day of transmission.

### 1.2 In-repo qualitative summaries (the reporting-dynamics signal)

| file | reporting-dynamics content used |
|---|---|
| `data/context-summaries/context_summary.json` (180 records, report dates to **2026-08-08**; 24 in category `surveillance_data_quality`) | WHO's batch-reporting quantification; WHO/INSP incomplete-most-recent-week flags; DHIS2-extract coverage of the onset curve; per-day laboratory / alert / burial / contact indicators for 3–7 Aug; INSP's ranked challenges; internal inconsistencies of the 4–6 Aug reports. |
| `data/spread-summaries/spread_summary.json` | SitRep-level national and provincial cumulative totals and daily new confirmations/deaths for N° 081–085 (3–7 Aug); WHO external situation reports **11 (data as of 2026-07-26)** and **12 (data as of 2026-08-02)**; Uganda's end-of-outbreak record. |
| `data/npi-summaries/npi_summary.json` | alert volumes and carry-over, safe-and-dignified-burial and post-mortem-swab counts, laboratory throughput, strike reports, 3–7 Aug. |
| `data/pharma-summaries/pharma_summary.json` | Ituri bed occupancy 488 / 833 (59%) for 6 Aug; North Kivu intra-CTE mortality 39%. |
| `data/web_research/{other_findings,flexible,effectiveness,acceptance}_summary.json` | WHO's "two to four times official figures" (STAT/AP, 22 July 2026); ECDC CDTR "outbreak is likely larger than currently reported"; media/ministry figures used only as cross-checks. |
| `data/raw/bdbv2026_mobility_data/README_bdbv2026_mobility_data.md` + `manifest.json` | structural detection-lag context: Uganda–DRC point-of-entry passenger volumes (Kamango/Busunga 9 158 weekly, Mutwanga/Mpondwe 7 326, Mahagi/Goli 4 150, Aru/Vurra 3 964, Ariwara/Odramacaku 3 137), IOM DTM displacement matrices and Flowminder/CDR relocation matrices for Ituri/North Kivu. **Snapshot unchanged since the previous run** (`checked_at` 2026-07-27, same 68-file hash `62c051…`), so it contributes structure, not new temporal signal. |
| `reasoning/2026-08-04_future-underreporting-full.md` | prior, updated (not copied); the parameter-by-parameter deltas are set out in §6. |

### 1.3 Method and delay-parameter sources from the web (methods only)

Every figure below was **fetched or verified in this run** (2026-08-11) — none is
recalled from memory. No current-outbreak figure comes from the web.

| source | used for |
|---|---|
| McGough SF, Johansson MA, Lipsitch M, Menzies NA. **Nowcasting by Bayesian Smoothing (NobBS)**. PLOS Comput Biol 2020;16(4):e1007735 — <https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1007735> | model skeleton: reporting triangle `n_{t,d}` (t = occurrence week, d = delay), occurrence intensity × reporting-delay PMF, "occurred but not yet reported" as the unobserved cells of a right-truncated triangle; weekly aggregation; D from domain knowledge. |
| **Nowcast-It: a practical toolbox for real-time adjustment of reporting delays in epidemic surveillance** — <https://pmc.ncbi.nlm.nih.gov/articles/PMC12737790/> (fetched 2026-08-11) | (i) "weekly time intervals are mostly used as a compromise between maximizing temporal resolution and reducing reporting irregularities in **batch-reported** daily counts" → weekly cohort, daily occurrence weights; (ii) for weeks with outliers/backlogging the guidance is to **exclude or replace the problematic week rather than force-fit** → the harmonisation/batch channel is modelled **separately** (`q`, `H_k`) instead of being folded into the routine delay; (iii) reverse-time-hazard conditional-probability adjustment with a moving window `m` for non-stationary delays → justifies calibrating the delay on the most recent weeks only. |
| Charniga K, et al. **Best practices for estimating and reporting epidemiological delay distributions**. PLOS Comput Biol 2024;20(10):e1012520 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC11516000/> | analyse **forward** delays and adjust for right truncation; treat daily reporting as interval-censored (the `+0.5`-day continuity correction); do not correct truncation and dynamical bias simultaneously (growth tilt applied only to occurrence-day weights). |
| **Analyzing and forecasting the Ebola incidence in North Kivu, DRC, 2018–19 in real time**. Epidemics 2019 — <https://www.sciencedirect.com/science/article/pii/S1755436519300234> | central routine-delay anchor, verified this run: Weibull onset→report **mean 11.7 d (95% CI 11.6–11.7), sd 7.0 d (6.9–7.1)** (companion statement mean 11.6 d, sd moving 8.5 → 6.0 d) in a **mature** DRC EVD response. Implied median ≈ 10.7 d, F(7 d) ≈ 0.28, F(14 d) ≈ 0.67, F(21 d) ≈ 0.90. |
| Tariq A, Roosa K, Mizumoto K, Chowell G. **Assessing reporting delays and the effective reproduction number: the 2018–19 Ebola epidemic in DRC**. Epidemics 2019 — <https://www.sciencedirect.com/science/article/pii/S175543651830166X> | delay **trajectory**: mean **17.4 weeks (95% CI 13–24.1)** in May 2018 → **3.3 weeks (2.7–4.2)** in September 2018, with the last four epidemic weeks at **1.7 weeks (1.6–1.9)**. Upper end of the plausible range early in a response; ~12 d when mature. |
| Mizumoto K, et al. **Spatial variability in the reproduction number of EVD, DRC, Jan–Sep 2019**. Eurosurveillance 2019;24(42):1900588 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC6807257/> (fetched 2026-08-11) | same-outbreak decline "from an average of **25.7 (CI 17.4–36.04) days in February 2019 to 11.02 (CI 10.28–11.8) days in September 2019**" — brackets an active-wave response. |
| Atkins KE, et al. **Under-reporting and case fatality estimates for emerging epidemics**. BMJ 2015 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC4707560/> (fetched 2026-08-11) | case and death completeness differ **and differ in direction by setting**: Sierra Leone "confirmed Ebola cases are 72–95% more likely to be reported than confirmed deaths", Liberia "confirmed Ebola deaths are 55–64% more likely to be reported than confirmed cases", Guinea 7–20%. Justifies separate PMFs and separate `α` for cases and deaths, and the fact that the imported Uganda ordering (deaths worse than cases) is the opposite of DRC's. |
| ECDC epidemiological update, West Africa, 18 Dec 2014 (database-consolidation dumps and negative corrections) and the EWARS-evaluation paper PMC8632192 (alert-stream lags) | **carried forward from the 2026-08-04 note and not re-verified this run**; they are context, not load-bearing — the batch channel is calibrated on in-repo WHO/INSP measurements (§3.3). |

---

## 2. Frame

**DRC — active.** INSP SitRep N° 085 (reporting day 2026-08-07): **4 209 confirmed
cases, 1 916 confirmed deaths (crude CFR 45.5%), 828 recoveries**, Ituri 3 636
cases (86.4%), North Kivu 470, Haut-Uélé 91, Tshopo 9, South Kivu 3; **53 of 140
health zones** affected. Cases were confirmed on every reporting day of week 32.

**Uganda — retained in the CSV, but no active transmission.** The Ministry of
Health **declared the outbreak over on 2026-07-28** (Africa CDC executive briefs
No. 71 and No. 74–82 for reporting dates 27 July – 7 August: Uganda's figures are
"retained only as historical cumulative totals for continental reporting", no
patient in isolation, no contact under follow-up); WHO external situation report 12
(data as of 2026-08-02) records **42 days elapsed** since the last case of
**21 June 2026**. Uganda's 18 rows are therefore an explicitly **conditional
re-introduction-detection profile**: *if* a BDBV occurrence had happened in Uganda
in week 32 under the current post-declaration regime, this is how it would be
reported. Its expected week-32 true cohort is **zero**, so implied late counts are
**0**. The regime is not vacuous — Africa CDC repeats for every reporting date from
30 July to 7 August that Mahagi, Aru and Ariwara require sustained cross-border
readiness "even though Uganda's outbreak has been declared over", and the in-repo
mobility mirror puts 3 100–9 200 weekly passengers through those points of entry.

**Excluded and noted:** **France** (single imported confirmed case, notified
2026-06-24, discharged 2026-07-04, no secondary transmission; WHO reports 12 keeps
it unchanged) and **Germany** (single medically evacuated humanitarian worker, not
in WHO's country summary table). Both are single imported/medevac events without
local transmission.

**Current week and anchor.** ISO week 32 = Mon 2026-08-03 → Sun 2026-08-09;
`current_week_ending = 2026-08-09`. It is the most recent reporting week with data,
and it is **itself right-truncated**: the anchor represents **5 of its 7
report-days** (Mon 3 – Fri 7 Aug; the 8 and 9 August reports do not exist in the
repo). Horizon 0 is measured **as of the anchor**, the convention of the
2026-07-28 vintage (anchor = day 5 of 7) — so the two unpublished in-week
report-days fall into the `+1` increment. This matters and is quantified in §5.

---

## 3. Evidence and arithmetic

### 3.1 Weekly reported increments (computed by `..._check.py`)

Cumulative at the last report of each ISO week, differenced:

| ISO week | span | last report used | new confirmed cases | new confirmed deaths | deaths/cases |
|---|---|---|---|---|---|
| 27 | 06-29 … 07-05 | 07-05 | 350 | 161 | 0.460 |
| 28 | 07-06 … 07-12 | 07-12 | 339 | 198 | 0.584 |
| 29 | 07-13 … 07-19 | 07-19 | 460 | 248 | 0.539 |
| 30 | 07-20 … 07-26 | 07-26 | **839** | **470** | 0.560 |
| 31 | 07-27 … 08-02 | 08-02 | 540 | 270 | 0.500 |
| **32** | **08-03 … 08-09** | **08-08 (day 5 of 7)** | **407** | **209** | **0.514** |

Week-32 daily reconstruction (CSV rows plus the SitRep values recovered in §1.1):

| reporting day | cum. cases | Δ | cum. deaths | Δ | source |
|---|---|---|---|---|---|
| 08-02 (Sun) | 3 802 | — | 1 707 | — | SitRep N° 080 (CSV) |
| 08-03 (Mon) | 3 874 | +72 | 1 751 | +44 | SitRep N° 081 (CSV) |
| 08-04 (Tue) | 3 973 | +99 | 1 801 | +50 | SitRep N° 082 (CSV) |
| 08-05 (Wed) | 4 053 | +80 | 1 850 | +49 | SitRep N° 083 (`spread_summary.json`) |
| 08-06 (Thu) | 4 120 | +67 | 1 887 | +37 | SitRep N° 084 (`spread_summary.json`) |
| 08-07 (Fri) | 4 209 | +89 | 1 916 | +29 | SitRep N° 085 (`spread_summary.json`; = CSV row dated 08-08) |

Daily cases **72, 99, 80, 67, 89** and daily deaths **44, 50, 49, 37, 29** —
**no backlog dump anywhere in week 32**, and 81.4 cases/day against week 31's
77.1/day (≈ ×1.05/week). The deaths/cases ratio of 0.514 sits on the de-batched
week-30 value of 0.522 (§3.3) and week 31's 0.500, not on the dump-inflated 0.560.

### 3.2 The report-date series is never revised — so backfill must be measured from the narrative

Diffing the three git vintages of `data/processed/DRC_numerical_data_daily.csv`:

* `29aaf8c` (2026-07-28) → `238abde` (2026-08-04): **only appended rows**, no change
  to any earlier date;
* `238abde` → `dad9334` (2026-08-11): appended rows, plus exactly **one** revision —
  2026-08-02's `national_suspected_cases_under_investigation` **14 466 → 14 050**.

So **no past date's confirmed cases or deaths was ever revised**: INSP publishes a
*report-date* cumulative that only moves forward, and only the suspect-side
indicators get restated. Consequence for method: **a reporting triangle is not
observable in the numerical data**, and realised backfill of an *occurrence* week
cannot be read off the series (late reports appear as increments on later report
dates, indistinguishable from current flow). It must therefore be measured from
(i) WHO's explicit batch quantification, (ii) INSP's onset/notification-week
curves and their completeness, and (iii) the footnoted retrospective additions —
which is what §3.3–§3.5 do. This is also why the routine delay is anchored on the
cited DRC EVD literature rather than fitted.

### 3.3 The key measurement: WHO's own quantification of batch reporting, and its absence since

> **WHO external situation report 11 (data as of 2026-07-26):** of the **839
> additional confirmed cases and 470 additional confirmed deaths** reported since
> the update of 19 July 2026, **272 cases and 174 deaths were identified through
> retrospective data reconciliation (batch reporting)** and "therefore do not
> necessarily represent new infections or deaths that occurred during the reporting
> period"; the most recent epidemiological week of its curve is shaded as
> incomplete because of reporting delays.
> [`spread_summary.json`, `context_summary.json`]

> **WHO external situation report 12 (data as of 2026-08-02):** "Since report 11 of
> 26 July 2026 an additional **540 confirmed cases and 270 confirmed deaths** were
> reported, increases of **16.6% and 18.8%**" — increases WHO attributes to **"the
> absence of the large retrospective data reconciliation that had inflated the
> previous week's rise"**; the most recent epidemiological week is again shaded as
> incomplete.

Arithmetic:

* batch share of week-30 case reports = **272/839 = 0.324**; deaths = **174/470 = 0.370**;
* de-batched week-30 flow = **567 cases / 296 deaths** (ratio 0.522). The 296
  cross-checks against WHO's independent statement that "in the seven reporting
  days from 20 to 26 July, **186 of the 296 confirmed deaths (62.8%) were
  classified as community deaths** and 110 (37.2%) occurred in designated
  treatment or care centres" — 470 − 174 = 296 exactly;
* **week 31 ≈ 0% batch for cases** (WHO's own reading) and **~11.5% for deaths**
  (identifiable INSP additions: North Kivu +11 on 27 Jul, Haut-Uélé +7 integrated
  30 Jul, North Kivu +9 earlier deaths and Haut-Uélé 30→34 on 2 Aug ⇒ ~31 of 270);
* **week 32 is again "clean" for cases** — identifiable retrospective content is
  Haut-Uélé's **+13 cases on 6 August reported without any health-zone breakdown**
  (against a provincial flow of 2–7/day) and Wanie-Rukula still "awaiting
  harmonisation with the provincial health division" on 5–7 Aug: order **1–2%** of
  407. For **deaths** the drip is again visible **inside the week**: on **4 August**
  the national cumulative advanced by **50 although 52 confirmed deaths were
  reported**, because North Kivu's published provincial total had exceeded the sum
  of its health zones by two and the gap "has been absorbed in this edition"; the
  **6 August** report announces **15** new confirmed deaths on its cover and **42**
  in its key messages against a cumulative advance of **+37**; Haut-Uélé's deaths
  rose 41 → 44 in the same edition.

**Two consecutive clean weeks mean two cohorts' harmonisation backlog is still
pending.** The consolidation cadence is 28 May → 16 June → 22 July (Africa CDC
records "one additional case and 25 deaths added as backlog data on 16 June"), i.e.
roughly 4–5 weeks, which places the next national reconciliation about **19–26
August** — inside horizons **+2/+3** for this cohort (weeks ending 08-23, 08-30).

### 3.4 Right-truncation of the current week

* **Both authorities flag the most recent period as incomplete.** WHO shades the
  most recent epidemiological week of its curve as incomplete because of reporting
  delays in reports 11 and 12. INSP repeats in **every** report of 3–7 August that
  "the fluctuations of an epidemic curve showing sustained transmission over weeks
  26 to 31 must be interpreted with caution because of **notification delays and
  the progressive consolidation of the data**", with "**the most recent period of
  the curve … explicitly flagged as potentially incomplete**". INSP has carried a
  standing footnote since 25 May that **deaths among confirmed cases are
  underestimated because diagnostic confirmation is late**, and since 18 June that
  data are updated by a **continuous DHIS2 cleaning and harmonisation process**.
* **Occurrence-date completeness is measured, and improving slowly.** INSP's
  onset-date curve for the data of 3 August rests on **3 066 confirmed cases with
  vital status and date of symptom onset** and its pyramids on **3 415 cases with
  age and sex**, against a cumulative of 3 874 ⇒ onset coverage **79.1%**
  (3 066/3 874), demographic coverage 88.2%. On 27 July the same measurements were
  **2 567/3 360 = 76.4%** for onset, 2 931/3 360 = 87.2% for the notification-week
  curve, 2 837/3 360 = 84.4% for the pyramid and **864 confirmed deaths (58.1%)**
  for the mortality pyramid. So the *occurrence* dimension is systematically less
  complete than the *report* dimension (79% vs ~100%) and fills in later — coverage
  gained 2.7 points in a week while 514 cases were added.
* **Mechanical truncation is much stronger than in the previous vintage.** The
  anchor covers **5 of 7** report-days (cut₀ ∈ {4,5} days after the Monday) against
  **7 of 7** (cut₀ = 6) on 2026-08-04. With a routine onset→report delay whose
  median is ~9.5 d, almost nothing of a Thursday–Sunday occurrence can yet be in
  print.
* **Within-week pending work is published.** South Kivu ended the day with **5
  examinations pending (3 Aug), 16 (4 Aug) and 5 (5 Aug)**; North Kivu with **one
  analysis pending (3 Aug)** and "incompletely reported" laboratory results on 6
  and 7 August; **Tshopo received and unpacked 12 samples from Bas-Uele on 3 and 4
  August and returned no result at all**, and transmitted **nothing** on 4 August
  and no alert/laboratory/IPC data on 7 August; **Haut-Uélé has 1 of 13 planned
  laboratories operational**. Ituri postponed **11 bodies to the following day** on
  5 August. These are the day-level equivalents of the unobserved triangle cells.

### 3.5 Delay-shape evidence (fast lab catch-up vs long drag)

*Faster:*

* **Laboratory throughput and decentralisation.** 19 diagnostic laboratories and
  testing units operational across the five provinces plus INRB Kinshasa/Goma (WHO,
  26 July), up from 16 (19 July) and 14 (12 July); nationally **360 samples
  analysed on 6 August** (67 confirmations) and **326 on 7 August** (89
  confirmations, 27.3% positivity). Haut-Uélé's Ebola laboratory had its **solar
  power system installed and commissioned on 4 August** and the machine for the
  Wamba laboratory is available with installation scheduled (3 August); Tshopo
  briefed biologists and Red Cross members on biosafety, swabbing and transport
  (4 August).
* **Ituri apparent test positivity stays far below the peak**: **23.3% (3 Aug),
  36.8% (4 Aug), 20.8% (6 Aug)** on sample volumes of 275, 247 and 202, against the
  **51.3% peak of 25 July** — testing is keeping pace with transmission rather
  than falling behind.
* **South Kivu reports 94% of samples analysed within a day of collection**
  (3, 4 and 5 August) — a rare explicit turnaround measurement.
* **Alert carry-over stays small**: of the alerts managed nationally, **19 were
  carried over on 3 Aug** (1 290 managed, 1 271 new), 163 on 4 Aug and **7 on
  5 Aug** (1 288 managed, 1 281 new) — against 238 carried over on 31 July.
* **Treatment-centre congestion has eased**: Ituri occupancy **488 of 833 installed
  beds (59%)** for 6 August, against 76–82% in mid-July, so admission and
  patient-movement reporting is no longer throughput-limited.
* **Post-mortem swab coverage of Ituri death alerts improved**: **63 of 83 (75.9%)
  on 4 Aug** and **53 of 69 (76.8%) on 5 Aug** against 47.9% (1 Aug) and 60.6%
  (2 Aug); North Kivu swabbed **all 33 (5 Aug)** and **43 (6 Aug)** bodies notified.

*Slower / long tail:*

* **The epicentre's 24-hour alert investigation deteriorated inside week 32**:
  Ituri investigated **344 of 556 alerts (61.9%) on 3 Aug**, **279 of 569 (49.0%)
  on 4 Aug** and 352 of 458 (76.9%) on 5 Aug; nationally 82.3% (3 Aug), **65.6%**
  by table / 71.2% by narrative (4 Aug), 90.3% (5 Aug), and on **7 August only 305
  of the 443 validated suspected cases (68.8%) were investigated**, INSP itself
  "describing surveillance performance as weak" (its 6 August challenge quotes an
  alert-investigation rate of 27.8%). This is the *front end* of the delay and it
  is worse than in week 31 (84.1–92.0%).
* **Whole provinces intermittently invisible**: Tshopo transmitted no deck at all
  for 4 August and no alert, laboratory or IPC data for 7 August; North Kivu's
  laboratory results were incompletely reported on 6 and 7 August and its
  IPC/burial reporting covered **5 of 11 health zones** on 7 August (alert
  reporting 25 of 34 zones on 2 August); **Ituri's burial reporting covered only 10
  of its 29 health zones (34%) on 7 August**; Haut-Uélé presented **no alert table
  for 5 August** and reported from 4 of its 5 affected zones.
* **Confirmation capacity still missing where cases are**: "installation of
  proximity laboratories (Rwampara, Fataki, Bambu-mine, Boga and Mambasa)" is
  INSP's **seventh-ranked challenge** on 3 and 4 August with the stated impact
  **"long confirmation delays and undetected transmission"**; the research pillar
  **began drafting a protocol specifically on the delay in returning laboratory
  results** (4 August).
* **Contact tracing below target**, so detection stays care-seeking-driven:
  national follow-up **75.3% (4 Aug), 77.7% (5 Aug), 83.7% (6 Aug), 83.4% (7 Aug)**
  against a 95% operational threshold; Haut-Uélé **49.9–53.2%**; Bunia 44.8% and
  Mangala 51.2% concentrating two thirds of Ituri's unseen contacts; Bambu, Damas,
  Kambala, Kilo and Lolwa carry cumulative cases with **no contact listed at all**.
* **Insecurity and industrial action, escalating**: INSP's **first-ranked**
  challenge on 3 August remains "reluctance towards post-mortem sampling, community
  resistance and insecurity targeting the burial teams", impact **"delayed
  confirmation, under-estimation of cases and disruption of key activities"**; on
  **5 August** a hygienists' strike with demonstration at the CTE/CME of Bunia,
  unpaid providers in North Kivu (including police guarding health facilities), an
  announced psychosocial-pillar strike at Beni and reported demotivation in Tshopo
  and South Kivu, with the stated impact of "interrupting or slowing admissions to
  Ebola treatment centres and response activities". A live downside risk to the
  **+1** horizon specifically.
* **Structural mobility**: the in-repo mobility mirror (static) documents
  3 100–9 200 weekly passengers at the Ituri/North Kivu points of entry and
  substantial intra-Ituri displacement — mining and cross-border populations whose
  cases surface late, consistent with WHO's observation that in newly reporting
  zones transmission had been going on "for several weeks before the first cases
  were confirmed".

*Deaths specifically (structurally different):*

* **The two modes are both measured this week.** Of the confirmed deaths reported
  each day, **community deaths confirmed by post-mortem swab** were **30 of 44
  (66.7%) on 3 Aug** (INSP's own analysis gives 28/44 = 63.6%), **37 of 52 (71.2%)
  on 4 Aug** and **33 of 49 (67.3%) on 5 Aug**; **treatment-centre deaths** were
  14, 15, 16 and — on 7 August — **8 of 29** (the report splitting them as "21 new
  and 8 in treatment centres"). So the raw treatment-centre share is **~28–33%**,
  *below* WHO's 37.2% for week 30, and part of it still needs post-mortem swabbing.
* **Deaths of newly confirmed cases inherit the whole case-confirmation delay.**
  North Kivu's 2 August breakdown (5 of 14 confirmed deaths in treatment/transit
  centres, **9 among newly confirmed cases**) is the cleanest published split; WHO
  adds (2 Aug) a **median interval of 8 days from symptom onset to death, with
  almost half of deaths within the first week of illness**, so a large share of
  deaths occurs before or around confirmation.
* **Ascertainment at death remains substantial but eased**: community deaths were
  **102 of 289 validated suspected cases (35.3%) on 3 Aug**, 89 of 267 (33.3%) on
  4 Aug, **79 of 282 (28.0%) on 5 Aug** and 89 of 443 (20.1%) on 7 Aug, against the
  record **44.7% on 2 August**.
* **Retrospective death attribution is continuous**, as quantified in §3.3
  (−2 absorbed on 4 Aug, the +37/15/42 inconsistency on 6 Aug, Haut-Uélé +3), and
  historically large: at Mongbwalu a retrospective record review surfaced **45
  previously unnotified community deaths** alongside 57 hospital deaths.

*Confounder — testing scale-up.* A scale-up simultaneously **accelerates** catch-up
for the current cohort and **surfaces older backlog**. The de-batched weekly series
runs 460 (wk29) → 567 (wk30) → ~535 (wk31) → ~570 (wk32, 7-day equivalent), i.e.
×1.23, ×0.94, ×1.07: part of week 30's level was ascertainment, and part of the
apparent flattening since is the absence of a dump rather than a fall in
transmission. INSP still reads its curve as **sustained transmission over weeks 26
to 31**, and North Kivu's own notification-week series peaked in week 31 (101
cases, after 82 in week 30). This is why the harmonisation channel is modelled
separately from the routine delay and why the growth prior is centred low and wide.

### 3.6 Uganda

* 0 new confirmed cases every day **2026-06-22 → 2026-07-28**; 20 cumulative
  confirmed, 2 deaths, 18 recoveries, **0 contacts under follow-up** (all 831
  contacts completed 21 days by 13 July), 2 482 persons tested.
* **Outbreak declared over 2026-07-28**; WHO report 12 records 42 days elapsed
  since the 21 June case. Any later confirmed case is a **re-introduction**.
* Laboratory back end fast: mobile laboratories at **Bwera and Arua** with stated
  **turnaround under 24 h**, plus CPHL Wandegeya and UVRI Entebbe.
* Front end slow and now purely passive: with **zero contacts under follow-up**, a
  new occurrence would be found by care-seeking or point-of-entry alerting. Uganda's
  own last case gives the only in-repo interval: onset **15 June**, entered Uganda
  19 June, isolated 20 June, confirmed **21 June** — **6 days onset→confirmation**;
  the second Ugandan case was treated for suspected malaria before deteriorating.
* Residual consolidation channel: WHO carries **21 cases (20 confirmed + 1
  probable) and 3 deaths** against the dashboard's 20 and 2; the affected
  health-worker count was revised 5 → 4; the date of last case was corrected
  5 June → 21 June; the 42-day countdown start is reported inconsistently
  (16 June vs 16 July). One media item even projects an "Ebola-free" declaration
  "around 27 August 2026", against the MoH's 28 July declaration — publication
  noise consistent with a small `q`.
* **The publication cadence itself has lapsed**: the dashboard has not moved for
  11 days ("Updated 10 days ago" as of the snapshot). That is the reason Uganda's
  `cut_0` is short and its horizon-0 interval very wide.

---

## 4. Model and delay PMF

Implemented in `reasoning/2026-08-11_future-underreporting-full_model.py`
(seed 20260811, 400 000 Monte-Carlo draws). Structure = the standard nowcasting
decomposition (occurrence intensity × reporting-delay PMF; NobBS / Höhle & an der
Heiden), applied **analytically to a single occurrence week** because no reporting
triangle is observable (§3.2). For horizon k with cut-off `cut_k` days after Monday
2026-08-03:

```
p_k = alpha * [ (1 - q) * E_u[ F_routine(cut_k - u + 0.5) ] + q * H_k ]

unreported_this_week    = 1 - p_0
late_report_fraction_+k = p_k - p_{k-1}
still_unreported_+k     = 1 - p_k
```

* **`cut_0` ∈ {4, 5}** (equal probability) for DRC — SitRep N° 085's reporting day
  is Friday 7 August (index 4) while the processed series dates it 8 August
  (index 5). `cut_k = 6 + 7k` for k = 1…4 (13, 20, 27, 34), i.e. the Sundays
  08-16, 08-23, 08-30, 09-06. Uganda: `cut_0 ~ U{1,…,5}`.
* **`alpha`** — fraction of true occurrences **ever** captured, i.e. the permanent
  ascertainment level, **imported** from `forecasts/underreporting/2026-08-11_full.csv`
  — the **same-day, same-pipeline** estimate, whose anchors (DRC **2026-08-08**,
  Uganda **2026-07-28**) match this run's exactly, so no staleness adjustment is
  needed — so that the `+4` residual is a genuine bridge rather than a second,
  independent claim: DRC cases **0.440** (90% 0.329–0.581; factor 2.27), DRC deaths
  **0.625** (0.518–0.740; 1.60), Uganda cases **0.853** (0.685–0.950; 1.17), Uganda
  deaths **0.651** (0.454–0.793; 1.54). (Previous vintage, for reference: 0.434 /
  0.621 / 0.845 / 0.637 — the week's movement in ascertainment is small, +0.006 for
  DRC cases and +0.004 for DRC deaths.) Implemented as Beta draws whose **median**
  and 5%/95% points reproduce those quantiles, with the concentration divided by
  **1.06** — the same small allowance as the previous run for the imported figure
  being a *cumulative-outbreak* ascertainment applied here to a single recent week's
  cohort. The DRC case value sits inside WHO's independently stated
  **two-to-four-times** multiplier (STAT/AP, 22 July 2026) and ECDC's "likely larger
  than currently reported"; DRC deaths remain better ascertained than DRC cases
  (community-death alert stream, safe-burial swabbing), while the imported Uganda
  figures reverse that ordering — the setting-dependent direction Atkins et al.
  document, imported as given.
* **`q`** — share of ever-reported occurrences arriving **only** via database
  harmonisation / batch reporting. Recalibrated on the same two authoritative
  measurements as last week but divided by the **current** (larger) weekly volumes:

  | accumulation window | cases reported | q from WHO's 272 | q from the INSP 22-Jul dump (369) | deaths reported | q from WHO's 174 | q from the dump (236) |
  |---|---|---|---|---|---|---|
  | 4 wk (wk28–31) | 2 178 | 0.125 | 0.169 | 1 186 | 0.147 | 0.199 |
  | 5 wk (wk27–31) | 2 528 | 0.108 | 0.146 | 1 347 | 0.129 | 0.175 |

  → priors **q(cases) = 0.145** (Beta, conc 45 ⇒ 90% ≈ 0.07–0.24) and
  **q(deaths) = 0.17** (conc 42 ⇒ 90% ≈ 0.09–0.27), slightly below last week's
  0.16/0.20 purely because the denominator grew while dump sizes did not.
* **`F_routine`** — routine occurrence → national-report delay.
  * **DRC cases:** lognormal, median **9.5 d** (draw-level log-sd 0.20, clipped
    5–19 d), s ~ U(0.70, 1.10) ⇒ mean ≈ 13–14 d. This sits just above the verified
    mature-response anchors (Chowell Weibull mean 11.7 d / median ≈ 10.7 d; Tariq's
    1.7 weeks for the most recent weeks) and well below the active-wave anchors
    (Mizumoto 25.7 d; Tariq 3.3 weeks). Nudged **up** from last week's 9.0 d
    because the epicentre's 24-hour alert investigation fell to 49–77% and Ituri's
    burial/laboratory reporting completeness dropped, and nudged **down** from the
    active-wave values for 19 laboratories, low alert carry-over, 59% bed occupancy
    and South Kivu's 94% same-day analysis. The single wide lognormal is a
    deliberate mixture approximation (§6).
  * **DRC deaths:** explicit **two-component mixture**.
    *Fast* (death of an already-confirmed patient in a treatment/transit centre,
    appearing in the same day's patient-movement table): weight `w_fast` ~
    Beta(mean **0.29**, conc 22 ⇒ 90% ≈ 0.15–0.45), lognormal median **1.8 d**
    (clipped 0.8–4.5), s ~ U(0.45, 0.80). The weight is set at the bottom of the
    observed 28–33% treatment-centre share because North Kivu's split shows most
    treatment-centre-associated deaths were *newly confirmed* cases and because
    part of those deaths still require post-mortem swabbing.
    *Slow* (community death → alert → post-mortem swab → laboratory →
    attribution): lognormal median **10.0 d** (clipped 5–22), s ~ U(0.75, 1.20)
    ⇒ mean ≈ 16 d, grounded in the 66.7–71.2% community-death share of confirmed
    deaths, 59.5–76.8% swab coverage of Ituri death alerts, 34% zone-level burial
    reporting completeness on 7 August, and INSP's first-ranked challenge naming
    "delayed confirmation" as its impact.
  * **Uganda cases:** lognormal median **6.0 d** (the observed onset→confirmation
    interval of Uganda's own last case), wide (clipped 2–16), s ~ U(0.55, 1.00).
    **Uganda deaths:** median **7.5 d** (clipped 2.5–20), s ~ U(0.60, 1.05).
* **`H_k`** — cumulative harmonisation delivery, Dirichlet (concentration 14) on
  weekly shares (+1, +2, +3, +4, >+4):
  * DRC cases **(0.12, 0.24, 0.24, 0.18, 0.22)** — mass moved one week **earlier**
    than last week's (0.10, 0.16, 0.24, 0.24, 0.26) because the 4–5-week cadence
    (28 May, 16 June, 22 July) now places the next national reconciliation about
    19–26 August, i.e. in **+2/+3** of this cohort; +1 stays non-zero for the
    pending Wanie-Rukula integration and the un-broken-down Haut-Uélé +13.
  * DRC deaths **(0.16, 0.24, 0.20, 0.16, 0.24)** — more front-loaded, because
    provincial death reclassification is continuous and observable **inside** week
    32 (§3.3).
  * Uganda **(0.45, 0.30, 0.13, 0.07, 0.05)** — fast, small channel (unchanged).
* **Occurrence-day weights** ∝ exp(r·u), r ~ N(**0.007**, 0.016)/day for DRC
  (≈ ×1.05/week, 90% ≈ ×0.90–×1.23), lower than last week's N(0.013, 0.018)
  because the de-batched weekly flow is now roughly flat and the within-week daily
  series (72, 99, 80, 67, 89) shows no trend; flat for Uganda.

Because `p_k` is monotone in k within every draw, `still_unreported` medians are
monotone and the coherence identities hold exactly; median `late_report_+k` is set
to the difference of the `still_unreported` medians and intervals are the empirical
quantiles of the increments, widened where needed to contain that median. All
values clipped to [0.005, 0.995].

### 4.1 Implied conditional weekly delay PMF (share of **eventually-reported** occurrences)

| country / metric | α (ever reported) | lag 0 | +1 | +2 | +3 | +4 | >+4 |
|---|---|---|---|---|---|---|---|
| DRC cases | 0.440 | 0.065 | 0.402 | 0.216 | 0.125 | 0.074 | 0.118 |
| DRC deaths | 0.625 | 0.158 | 0.405 | 0.161 | 0.097 | 0.063 | 0.116 |
| Uganda cases | 0.853 | 0.048 | 0.661 | 0.173 | 0.062 | 0.027 | 0.029 |
| Uganda deaths | 0.651 | 0.033 | 0.577 | 0.206 | 0.087 | 0.042 | 0.055 |

Read as: of every 100 DRC cases of this cohort that will **ever** be reported, ~7
were in the SitReps available at the anchor, ~40 arrive in the week to 16 August,
~22 in the week to 23 August, ~13 in +3, ~7 in +4 and ~12 only later. The deaths
PMF keeps a materially larger lag-0 mass (~16 per 100, via the fast
treatment-centre channel) but a similar far tail (~12 per 100 after +4) and a
flatter +2…+4 profile.

---

## 5. Results (fractions of the week-32 TRUE cohort; medians)

| country | metric | `unreported_this_week` (90%) | late +1 | +2 | +3 | +4 | Σ late | `still_unreported_+4` (90%) |
|---|---|---|---|---|---|---|---|---|
| DRC | cases | **0.972** (0.938–0.990) | 0.177 | 0.095 | 0.055 | 0.033 | **0.360** | **0.612** (0.488–0.727) |
| DRC | deaths | **0.901** (0.837–0.946) | 0.253 | 0.101 | 0.060 | 0.039 | **0.453** | **0.448** (0.340–0.559) |
| Uganda | cases | **0.959** (0.812–0.995) | 0.564 | 0.147 | 0.053 | 0.023 | **0.787** | **0.172** (0.064–0.344) |
| Uganda | deaths | **0.978** (0.889–0.995) | 0.376 | 0.134 | 0.056 | 0.027 | **0.593** | **0.385** (0.223–0.567) |

Half of the recoverable backfill arrives in week **+1** for every series. DRC cases
carry the largest never-recovered residual (0.612 of the cohort still missing at
+4, i.e. roughly **two-thirds of the case gap is not recoverable**), DRC deaths the
most balanced split (0.453 recovered within four weeks, 0.448 still missing).

**Sensitivity — the anchor, not the epidemiology, drives the headline change.**
Re-running with `cut_0 = 6` (i.e. crediting all seven report-days of week 32, the
convention available to the 2026-08-04 vintage whose anchor was a Sunday) gives
`unreported_this_week` = **0.946** for DRC cases and **0.845** for DRC deaths —
within 0.004 of last week's 0.947 / 0.842. So the movement to 0.972 / 0.901 is
**almost entirely the two missing in-week report-days**, not a deterioration in
surveillance; the `+4` residual barely moved (0.613 → 0.612 cases, 0.454 → 0.448
deaths), while the *recoverable* share rose (Σ late 0.334 → 0.360 for cases,
0.388 → 0.453 for deaths) because more of the same gap is now judged to be delay
rather than permanent loss — the truncation puts more mass inside the +1…+4 window,
the harmonisation mass moved a week earlier, and the fast death channel was trimmed
from 0.33 to 0.29. Consumers comparing vintages should compare the
`still_unreported_+4` column, which is anchor-robust, rather than horizon 0.

### 5.1 Implied late counts (illustrative context only — **not** a count forecast)

Under a steady-state convolution with weekly growth ×1.045 and the PMF of §4.1
(computed in the model script):

* **DRC cases** — 407 reported in the week's first 5 report-days (7-day equivalent
  ≈ 570). The current cohort supplies ~7.1% of the reports appearing in its own
  week ⇒ ~**40** week-32 occurrences reported on time; implied **true** week-32
  cohort ≈ **1 420** cases (α = 0.440 ⇒ ~625 will ever be reported). Implied late
  arrivals: **+1 ≈ 251, +2 ≈ 135, +3 ≈ 78, +4 ≈ 46** (≈ 510 in total), with
  ≈ **870** never reported.
* **DRC deaths** — 209 reported in 5 days (7-day equivalent ≈ 293); cohort share of
  its own week's reports ~17.1% ⇒ ~**50** on time; implied true cohort ≈ **507**
  deaths. Implied late arrivals **+1 ≈ 128, +2 ≈ 51, +3 ≈ 31, +4 ≈ 20** (≈ 230),
  with ≈ **227** never reported.
* Sanity checks: the implied true cohort gives a true CFR of 507/1 417 = **35.8%**
  against the reported crude 45.5%, the expected direction (cases are worse
  ascertained than deaths); and 570 × 2.27 = 1 294 from the imported multiplier is
  within 10% of the 1 417 that the growth-adjusted convolution implies.
* **Uganda: 0**, its expected week-32 true cohort being zero.

---

## 6. Main uncertainties

1. **The anchor's coverage of the week (largest single term).** Horizon 0 is
   measured as of 2026-08-08, i.e. 5 of 7 report-days, and the {4,5} dating
   ambiguity of SitRep N° 085 alone moves DRC cases' horizon 0 by ~0.008. The
   convention choice (as-of-anchor vs as-of-week-end) moves it by 0.025 (§5).
2. **No observable reporting triangle.** INSP never revises a past report-date
   value (§3.2), so the routine delay cannot be fitted in-outbreak and is imported
   from four cited DRC EVD studies whose responses differ in maturity from this
   one. The 90% intervals span roughly a factor of two in the mean delay, but the
   *shape* (a single lognormal standing in for a mixture over Ituri's core zones,
   the North Kivu urban zones and the Haut-Uélé/Tshopo extensions) remains an
   approximation that will understate both the very short and the very long tails.
3. **The harmonisation channel is episodic and its timing is a guess.** Two
   consecutive clean weeks mean an unusually large pending backlog, but whether it
   lands in +1, +2, +3, +4 or after depends on when the next national consolidation
   is convened. If it fires early (Tshopo/Haut-Uélé mini-harmonisations already
   pending), +1 is understated; if it slips past 6 September, the `+4` residual is
   overstated by up to ~0.04 for cases. Dumps can also be **negative** (North
   Kivu −2 deaths on 4 August; Butembo −1 case on 2 August).
4. **`alpha` is an imported input, not an estimate of this note.** It is now
   same-day and same-anchor (2026-08-08), which removes last week's staleness
   concern, but its own vintage-to-vintage drift in this pipeline (DRC cases 0.400 →
   0.434 → 0.440; deaths 0.550 → 0.621 → 0.625) has at times been comparable to a
   whole week's late-report budget. Because every reported fraction scales with
   `alpha`, a future upward revision of ascertainment would move mass from "never
   reported" into "recoverable", not the reverse. A cross-check: the parallel
   restricted-data pipeline's same-day estimate
   (`forecasts/all/underreporting/2026-08-11_full.csv`, anchor 2026-08-07) gives
   0.419 for DRC cases and 0.585 for deaths — 0.02–0.04 lower, which would raise
   `still_unreported_+4` by roughly the same amount and lower Σ late slightly. That
   pipeline's figure was **not** used, to keep the bridge internally consistent
   with this pipeline's permanent-undercount estimate.
5. **Strikes and insecurity are a live, asymmetric downside for +1.** The Bunia
   hygienists' strike, unpaid providers in North Kivu, the announced Beni
   psychosocial strike and the attacks on burial teams could delay the fast
   treatment-centre death channel and the swabbing pipeline in exactly the week
   where most backfill is expected.
6. **Deaths' occurrence date is itself uncertain.** The cohort is defined by date
   of death, but a community death is often dated by its alert or swab, and WHO's
   8-day median onset-to-death interval means much of the death cohort is
   ascertained through the case pipeline. The fast/slow weight (0.29) is the single
   most influential death parameter: moving it to 0.37 (WHO's week-30
   treatment-centre share) would lower `unreported_this_week` for deaths by roughly
   0.02.
7. **Uganda is conditional and thinly evidenced.** Its estimate rests on one
   observed 6-day onset→confirmation interval, a frozen dashboard and a lapsed
   publication cadence; the 90% interval for horizon 0 (0.815–0.995) is wide on
   purpose, and the implied counts are zero.
8. **Testing scale-up cuts both ways** (§3.5): it shortens the current cohort's
   delay while surfacing older cases whose occurrence weeks are earlier, which
   inflates apparent current-week flow and would, if mis-attributed, make the
   current week look more complete than it is.

---

## 7. Relation to permanent underreporting (kept separate)

This note estimates **recoverable delay**: of the week-32 true cohort, the share
missing from the reports in hand that will arrive **later** as late reports. It is
not the permanent undercount, and it is not a four-week count forecast.

* The **bridge** is `still_unreported_fraction` at **+4**: DRC cases **0.612**,
  DRC deaths **0.448**, Uganda cases 0.172, Uganda deaths 0.385 — the share still
  missing once four weeks of backfill have run.
* By construction that residual is anchored to the separately estimated permanent
  undercount through `alpha` (1 − α = **0.560** for DRC cases, **0.375** for DRC
  deaths, `forecasts/underreporting/2026-08-11_full.csv`), plus the sliver of the
  delay distribution and the harmonisation channel that lands **after** +4 (the
  ">+4" column of §4.1: 0.118 of ever-reported cases and 0.116 of ever-reported
  deaths). The residual therefore exceeds 1 − α slightly, and legitimately so: some
  genuinely recoverable reports arrive after 6 September.
* Read together: for DRC cases, ~3% of this week's true cases are in the reports we
  have, ~36% will arrive as late reports by 6 September, and ~61% remains missing at
  that point — of which the large majority is the permanent undercount rather than
  slow reporting. For DRC deaths the recoverable and non-recoverable halves are
  almost equal (0.453 / 0.448), which is the practical difference between a case
  pipeline that depends on laboratory confirmation and a death pipeline that also
  depends on retrospective attribution.
