# Reporting-delay / backfill nowcast — most recent reporting week
## 2026 Bundibugyo virus disease outbreak, Democratic Republic of the Congo

| | |
|---|---|
| **forecast_date** | **2026-11-10** (Tuesday) |
| **information cutoff** | 2026-11-10T00:00:00Z |
| **current_week_ending** | **2026-11-08** (Sunday) — ISO week **2026-W45**, Mon 2026-11-02 → Sun 2026-11-08 |
| **anchor_date** | **2026-11-07** — INSP SitRep **N°177**, cumulative **10 920** confirmed cases / **5 323** confirmed deaths |
| **country** | DRC only |
| **output** | `forecasts/future_underreporting/2026-11-10_full.csv` — 18 rows (2 metrics × (1 + 4 + 4)) |

> **Headline.** Of the week-45 cohort that will eventually be reported as confirmed,
> **89.6 %** of cases (90 % interval 0.822–0.947) and **60.1 %** of deaths (0.474–0.724) were **not
> yet** in the national totals at the end of that week. Four weeks of backfill recover
> 0.896 − 0.062 = **0.834** of the cases (**93 %** of everything the delay will ever return) and
> 0.601 − 0.071 = **0.530** of the deaths (**88 %**).

> **The cut is 5 for the third week running, so the comparison with 2026-11-03 is direct.** Cases
> moved **−0.006** (0.902 → 0.896) and deaths **−0.019** (0.620 → 0.601); `still_unreported_+4`
> moved **−0.004** for cases (0.066 → 0.062) and **0.000** for deaths (0.071 → 0.071).

> **What drove it: last week's two big calls were tested, and both came back.** (1) The Ituri
> death-harmonisation of 29 October (+314 deaths, stated national cumulative 5 372 in SitRep
> N°169) was withdrawn the next day and, **seven days later at the anchor, has still not been
> re-applied** — the series runs 5 103 → 5 126 → 5 198 → 5 230 → 5 267 → 5 302 → 5 323 on the
> pre-harmonisation path with no cohort-week increment anywhere near the backlog-dump screen
> (§3.2). That trims `q_deaths` 0.215 → 0.200 and pushes its timing further out, `H_deaths`' >+4
> mass 0.33 → 0.36. (2) Last week's testing **squeeze reversed**: samples analysed per day
> 450.4 → 460.0 like-for-like with pooled positivity 14.34 % → 13.65 % (§3.5), so the regime
> premium unwinds +0.030 → +0.020. (3) A measurable new fact: the **burial queue roughly halved**,
> 0.556 d → 0.227–0.347 d (§3.7), which speeds the community post-mortem channel.

> **What this is.** For the cohort of DRC cases whose **symptom onset** (and deaths whose **date of
> death**) falls inside ISO week 45 **and that will eventually be reported as confirmed**, this note
> estimates the fraction **not** yet in the national totals as of the end of that week
> (`unreported_this_week`, horizon 0), the **incremental** fraction arriving as late reports in each
> of the next four reporting weeks (`late_report_fraction`, +1…+4), and the **cumulative** fraction
> still missing at the end of each of those weeks (`still_unreported_fraction`).
>
> **Denominator.** Every fraction is of the **eventually-reported** week-45 cohort. Occurrences that
> are **never** reported are excluded; they are the subject of the separate permanent
> under-reporting task (`forecasts/underreporting/`). `still_unreported_fraction` at **+4** is the
> share of *recoverable* reports still in flight after four weeks — **very late reports, not
> never-reported ones** — and must **not** be read as a permanent undercount.
>
> **What this is not.** Not a four-week count forecast. The counts in §7 are context only.

---

## 1. Sources

### 1.1 In-repo — every current-outbreak figure in this note traces to one of these

| File | What was used | Coverage used |
|---|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | national cumulative confirmed cases / deaths by INSP SitRep **data day**; every weekly total, every daily increment and the anchor in §2–§3 | 2026-05-14 → **2026-11-07** (10 920 / 5 323), 169 rows |
| `data/processed/DRC_numerical_data_daily_metadata.json` | anchor provenance: `insp_gap_fallbacks` / `insp_fallback` record SitRep **N°177** for data day **2026-11-07**, values 10 920 / 5 323, post `https://insp.cd/sitrep-n177-mve-bdbv-07-11-2026/`. The GitHub mirror (`INRB-UMIE/BDBV2026-Data`) runs to **2026-11-06** (10 878 / 5 302); the anchor day comes from the INSP fallback | — |
| `data/spread-summaries/spread_summary.json` | per-SitRep **national daily line** for N°165–N°177 (data days 2026-10-26 → 2026-11-07): new confirmations, community post-mortem deaths, intra-treatment-centre deaths, stated day totals, stated cumulative totals, samples analysed and positives; `report_history` (publication lag, 46 SitReps since 2026-09-20); WHO external situation report 24 (data as of 1 November) | INSP to **2026-11-07** |
| `data/context-summaries/context_summary.json` | the national alert / investigation table (3, 5, 6 November), the national contact-follow-up series, the laboratory-pending items, the provinces that stopped transmitting, Tshopo's post-mortem failures, the Bafwasende suspension, the ADF attack of 5–6 November, the Africa CDC carry-over of the Ituri harmonisation | to **2026-11-07** |
| `data/npi-summaries/npi_summary.json` | Ituri, North Kivu, Tshopo and Haut-Uélé safe-burial alerts, burials carried out, bodies swabbed, burials **postponed to the following day** and swab failures for 1, 3, 4 and 5 November | to 2026-11-07 |
| `data/pharma-summaries/pharma_summary.json` | the publication convention in words (INSP reported for *7 November 2026 (reported 8 November 2026)*) and the case-management balance note of SitRep N°177 | to 2026-11-08 |
| `data/web_research/flexible_summary.json` | the delay anchors (Ebengo *et al.*; epiforecasts BVDOutbreakSize; the pooled EVD onset-to-death estimate), unchanged from previous vintages — this directory was **not re-synced** this round (files dated 2026-11-03) | — |
| `data/web_research/other_findings_summary.json` | the reporting-environment items carried forward from the previous vintage (incompatible national tolls at the turn of November; the Kasindi data-quality caveat) | to 2026-11-02 |
| `data/web_research/{acceptance,effectiveness}_summary.json`, `screened_sources.json`, `flexible_screened_sources.json` | screened; no further reporting-delay content | to 2026-11-03 |
| `data/raw/bdbv2026_mobility_data/` + `data/processed/README_bdbv2026_mobility_data.md` | manifest `checked_at` **2026-07-27T00:18:32Z**, unchanged; the newest component predates the cohort Monday by **14 weeks** | — |
| `forecasts/future_underreporting/2026-11-03_full.csv`, `reasoning/2026-11-03_future-underreporting-full.md`, `reasoning/code/2026-11-03_future-underreporting-full_*` (and the 10-27 / 10-20 vintages) | the previous vintages, used as a **prior** and as an **ex-post test** (§8), not copied. **No `prior_forecasts/` mount is present** (checked `prior_forecasts`, `<repo>/prior_forecasts`, `/home/user/prior_forecasts`, `/prior_forecasts` — all absent; `frame.prior_forecasts_mount`), so the in-repo copies were used | — |

**Revision check.** The processed series is monotone non-decreasing in cases throughout and the
past data days this pipeline has quoted are **unchanged**: 2026-10-31 = 10 467 / 5 103,
2026-10-24 = 9 964 / 4 841, 2026-10-18 = 9 552 / 4 602, 2026-10-11 = 9 066 / 4 381
(`frame.series_integrity.revision_check`, re-asserted independently in `_check.py`).

**One cell did change, and in the safe direction.** At the 2026-11-03 vintage the row for
**2026-10-30** carried cases 10 414 but **no** death value, because SitRep N°169 had published a
cumulative death total (5 372) that the next report contradicted. The re-synced file now carries
**5 058** there — the **pre-harmonisation** value — and the increments close exactly:
5 058 − 5 026 = **32** (N°169's own stated day total) and 5 103 − 5 058 = **45** (N°170's). So the
file gained a value rather than having one altered, `rows_with_one_metric_missing` is now **empty**,
and the +314 has never been carried in the processed series. The 2026-10-07 / 2026-10-08 rows still
carry no cumulative value at all; both are far outside this cohort week.

**The 2026-11-02 gap, handled explicitly.** There is **no row for 2026-11-02** in the processed
series and **no INSP report for that data day** in the repository: the SitRep numbering runs
N°171 (1 November) straight to N°173 (3 November), and `report_history` has a publication on
2026-11-02 for data day 2026-11-01 and then nothing until 2026-11-04 for data day 2026-11-03
(`frame.insp_publication_lag.cohort_data_days_without_report = ["2026-11-02", "2026-11-08"]`).
**The Monday's counts are not lost**: the 2026-11-03 report carries a **two-day** increment of
**136 cases and 72 deaths**, of which its own stated day totals are 62 and 34, leaving
**74 cases and 38 deaths for Monday 2026-11-02** (`frame.publication_gap_2026_11_02`). Both
implied values sit squarely inside the week's range, the cohort-week Mon→Sat totals are therefore
complete, and **the cut at horizon 0 is unaffected**, because everything through 2026-11-07 is in
the anchor's cumulative. *Honest caveat:* the 3 November report quotes a contact-follow-up rate of
**84.4 %** for "the previous reporting day" against the **84.0 %** published for 1 November, which
is consistent with a 2 November report having existed and being absent from the **corpus** rather
than from INSP. Both readings are carried in §5.4 item 2.

**Mobility note.** The mirror carries **no cohort-week reporting signal** and contributes nothing
quantitative; it is 14 weeks stale. Its only bearing is structural: the corridors it maps are the
same peripheral areas where INSP reports the weakest upward data flow — a qualitative argument for
a fat right tail, not a model input.

**Safety boundary.** Only population-level surveillance and reporting-delay statistics were taken
from any source. Where a source also contains laboratory, diagnostic, clinical or other
operational-protocol material, those portions were not read, extracted, summarised or used, and
nothing in this note or in the code depends on them.

### 1.2 Web — methods, delay anchors and forecast context (no current-outbreak counts taken from here)

- **UK Health Security Agency / GOV.UK, *Outbreaks under monitoring: week 44 (week ending
  1 November 2026)*** — <https://www.gov.uk/government/publications/outbreaks-under-monitoring-in-2026/outbreaks-under-monitoring-week-44-week-ending-1-november-2026>
  (page updated 5 November 2026; **fetched 2026-11-10**). Reports **10 532 confirmed cases and
  5 126 confirmed deaths** in DRC as of 1 November 2026, *an increase of **472 confirmed cases and
  239 confirmed deaths*** on the previous report. The in-repo series carries **exactly** 10 532 /
  5 126 at data day 2026-11-01 **and exactly 472 / 239** as that week's totals
  (`frame.weekly_totals_from_series["2026-11-01"]`) — an independent external confirmation of both
  the level **and the weekly increments** of the reference series, and of the completed week-44
  denominator used in §3.8 and §8. *No current-outbreak figure in this note is taken from this
  page; it is used only to check the in-repo series.*
- **epiforecasts, *BVDOutbreakSize*** — <https://epiforecasts.io/BVDOutbreakSize/stable/>
  (**re-fetched 2026-11-10**: "Last updated: **6 November 2026**", "Data as of: **1 November
  2026**" — it has advanced since the previous vintage but still stops at the cohort week's eve).
  It publishes **no numerical reporting-delay distribution, no nowcast of incomplete recent weeks
  and no backfill or right-truncation estimate**; it states only that the model accounts for
  reporting delays and cites an onset-to-death reanalysis for its delay priors without giving
  parameter values. Its implied onset-to-report mean near **4 d** remains the fast external anchor.
- **A targeted search for an independent nowcast, backfill or right-truncation analysis of this
  outbreak returned none again** (WebSearch, **2026-11-10**) — the **fourth consecutive** vintage.
  The search surfaced only outbreak background, situation-report syntheses (one preprint covering
  14 May – 14 July states it used reporting dates without interpolation and publishes no delay
  distribution) and national monitoring pages. **No current-outbreak counts were taken from any
  search result.**
- **Ebengo DM, Akilimali P, Mbala-Kingebeni P, et al.** *Early epidemiological and spatial
  assessment of the Bundibugyo Ebola virus outbreak 2026.* Epidemiological.org, posted 2026-06-12.
  <https://www.epidemiological.org/t/early-epidemiological-and-spatial-assessment-of-the-bundibugyo-ebola-virus-outbreak-2026/15>
  (held in-repo in `flexible_summary.json`; fetched and verified at the 2026-10-13 vintage, carried
  forward unchanged). **The only direct onset-to-REPORT measurement for this outbreak.**
  Onset→sample **Weibull(shape 1.157, scale 4.859), mean 4.6 d, n = 249**; onset→first result
  **Gamma(shape 5.335, rate 0.620), mean 8.6 d, n = 313**, on onsets 5–25 May 2026. *Only these
  population-level surveillance-delay statistics were taken.*
- **NEJM correspondence, *Clinical Characteristics of Patients Infected with Bundibugyo Virus, DRC
  2026*** — <https://www.nejm.org/doi/full/10.1056/NEJMc2608070> (verified at the 2026-10-06
  vintage from the indexed abstract text; the full text returns HTTP 403; carried forward). Among
  **129** patients with both dates recorded, **symptom onset to sample collection** had **mean
  7.4 d (95 % CrI 5.3–13.5)** and **median 4.8 d (95 % CrI 3.5–7.8)**. *Only this population-level
  surveillance-delay statistic was taken.*
- **Akhmetzhanov AR, Lee H, Jung S, Kayano T, Yuan B, Nishiura H.** *Analyzing and forecasting the
  Ebola incidence in North Kivu, DRC, 2018–19 in real time.* Epidemics 2019;27:123–131,
  DOI 10.1016/j.epidem.2019.05.002 (verified 2026-10-13, carried forward). Mean reporting delay
  **11.6 d (95 % CI 11.3–11.9)** — the slow external anchor.
- **Tariq A, Roosa K, Mizumoto K, Chowell G.** *Assessing reporting delays and the effective
  reproduction number: the Ebola epidemic in DRC, May 2018–January 2019.* Epidemics
  2019;26:128–133, DOI 10.1016/j.epidem.2019.01.003. Mean reporting delay falling to **1.7 weeks ≈
  11.9 d** over that epidemic's last four weeks. Plausibility context, not a model parameter.
- **Method references.** McGough SF, Johansson MA, Lipsitch M, Menzies NA, *Nowcasting by Bayesian
  Smoothing*, PLOS Comput Biol 2020;16(4):e1007735,
  <https://doi.org/10.1371/journal.pcbi.1007735> (occurrence-intensity × delay-PMF decomposition;
  delay-0 completeness across its case studies runs from ~4 % to >80 %). Höhle M, an der Heiden M,
  *Bayesian nowcasting during the STEC O104:H4 outbreak*, Biometrics 2014;70(4):993–1002,
  <https://doi.org/10.1111/biom.12194> (treating `p_k` as a right-truncated delay CDF rather than
  an empirical completion ratio). van de Kassteele J, Eilers PHC, Wallinga J, *Nowcasting …
  constrained P-spline smoothing*, Epidemiology 2019;30(5):737–745,
  <https://doi.org/10.1097/EDE.0000000000001050> (unimodal-in-delay, near-zero-at-a-maximum-delay
  shape constraints — satisfied by construction by the lognormal components). Park SW,
  Akhmetzhanov AR, Charniga K, et al., *Best practices for estimating and reporting epidemiological
  delay distributions*, <https://arxiv.org/pdf/2405.08841> (the +0.5-day double-interval-censoring
  continuity correction; the rule that the growth tilt applies to the occurrence-day weights only).
  All accessed 2026-11-10 or earlier in this pipeline.

**No remembered or invented delay distribution is used.** Every delay parameter in §5 is either
computed from an in-repo file or pinned to a citation above, and each is a named entry of `PARAMS`
in the model script carrying its own justification string **and its 2026-11-03 value**.

### 1.3 Scripts written for this vintage

| Path | Role |
|---|---|
| `reasoning/code/2026-11-10_future-underreporting-full_frame.py` | builds the frame from in-repo sources only: parses the per-SitRep national daily line, samples/positivity, the composition shares, the burial/swab lines, the publication-lag table, the laboratory-identity check, the narrative-vs-series reconciliation, the backlog-dump screen and the 2026-11-02 gap recovery. Fails loudly if the week, anchor or cut cannot be established |
| `reasoning/code/2026-11-10_future-underreporting-full_frame.json` | its output — **every observed number quoted below** |
| `reasoning/code/2026-11-10_future-underreporting-full_model.py` | 400 000-draw Monte-Carlo nowcast; **writes the CSV**; every judgement call is a named entry of `PARAMS` with its justification and its 2026-11-03 value. SciPy is absent on this image, so the normal CDF (Hart/West) and the regularised incomplete gamma (Numerical-Recipes series / continued fraction) are implemented in NumPy and checked against closed-form values in `_check.py` |
| `reasoning/code/2026-11-10_future-underreporting-full_diagnostics.json` | `p_k`, the conditional weekly delay PMF, marginal delay CDFs, the calibration anchors, the median identity residuals and the parameter dictionary with justifications |
| `reasoning/code/2026-11-10_future-underreporting-full_sensitivity.py` / `.json` | twenty-two scenario re-runs (§9), including the architecture check and both cut conventions |
| `reasoning/code/2026-11-10_future-underreporting-full_implied_counts.py` / `.json` | implied late case/death counts (§7, context only), the ex-post test of the previous vintage's completion rule, and the burial-queue cross-check |
| `reasoning/code/2026-11-10_future-underreporting-full_handcheck.py` / `.json` | reproduces every `p_k` from the tabulated delay CDF by log-linear interpolation, i.e. by a different numerical route from the model's own lognormal evaluation (§5.6) |
| `reasoning/code/2026-11-10_future-underreporting-full_check.py` | self-check, **1 750 assertions** (§10) |

Reproduce with (**NumPy only; no SciPy on this image**; the default `python3` on this image is
3.11 without NumPy, so the NumPy-carrying interpreter is named explicitly):

```
/usr/bin/python3.13 -I reasoning/code/2026-11-10_future-underreporting-full_frame.py
/usr/bin/python3.13 -I reasoning/code/2026-11-10_future-underreporting-full_model.py
/usr/bin/python3.13 -I reasoning/code/2026-11-10_future-underreporting-full_handcheck.py
/usr/bin/python3.13 -I reasoning/code/2026-11-10_future-underreporting-full_sensitivity.py
/usr/bin/python3.13 -I reasoning/code/2026-11-10_future-underreporting-full_implied_counts.py
/usr/bin/python3.13 -I reasoning/code/2026-11-10_future-underreporting-full_check.py
```

---

## 2. Frame

### 2.1 Country

**DRC only.** `spread_summary.json` country record: status `active`, most recent confirmed case
date advancing daily to **2026-11-07**; cases notified during the cohort week from Ituri,
North Kivu, Haut-Uélé, Tshopo and Nord-Ubangi, with **67** of 178 health zones across **eight**
provinces affected and health areas rising 246 → **247** on 3 November. Other countries enter only
through the separate spillover forecast.

### 2.2 Week and anchor

`current_week_ending` is the latest Sunday on or before `forecast_date`: **2026-11-08**
(recomputed independently in `_check.py` and asserted to be a Sunday). The cohort is therefore
**Mon 2026-11-02 → Sun 2026-11-08**, ISO week **2026-W45**.

`anchor_date` is the latest date on or before the cutoff on which the series reports either
cumulative confirmed cases or deaths: **2026-11-07**, carrying **10 920 / 5 323**. Both are
reproduced from `data/processed/DRC_numerical_data_daily.csv` by `_frame.py` and, independently,
by `_check.py`; the pipeline contract's stated anchor agrees with the file. Provenance in
`..._metadata.json`: INSP SitRep **N°177** for data day 2026-11-07.

**The cohort REPORT week is six of seven days in the series and five of seven in the narrative.**
2026-11-08 is not in the series at all and no SitRep for that data day exists in the repository;
2026-11-02 has no SitRep and no series row, but its counts are carried inside the 2026-11-03
cumulative (§1.1). So **the cumulative total at the anchor covers Mon→Sat in full**, and only the
cohort Sunday is missing.

### 2.3 Cut convention — **`cut_0 = 5`**, and the two readings agree for the third week running

Horizon 0 is measured **as of the anchor**, the convention used in every vintage of this note:

```
cut_k = 5 + 7k  days after Monday 2026-11-02
cut_0 =  5  ->  data day Sat 2026-11-07  = the anchor
cut_1 = 12  ->  data day Sat 2026-11-14
cut_2 = 19  ->  data day Sat 2026-11-21
cut_3 = 26  ->  data day Sat 2026-11-28
cut_4 = 33  ->  data day Sat 2026-12-05
```

and `horizon_week_ending` at +k equals `current_week_ending + 7k` = 2026-11-15 / 11-22 / 11-29 /
12-06, i.e. `days_from_anchor` = **8 / 15 / 22 / 29**, matching the pipeline's horizon dates
exactly; horizon 0 is evaluated at the anchor itself (`days_from_anchor` = 0), also as specified.

Two readings are defensible and this week they again coincide:

1. *Anchor-based* — the latest data day carrying a cumulative total on or before the cutoff is
   **2026-11-07**, day 5 of the cohort week.
2. *Publication-based* ("reported **by** `current_week_ending`") — INSP publishes the SitRep for
   data day *D* on *D+1*: the lag is **1 day on 45 of the 46** SitReps for data days 2026-09-20 →
   2026-11-07, the single exception being data day Sunday **2026-10-11**, published Tuesday
   **2026-10-13** (`frame.insp_publication_lag`). The report for data day 2026-11-07 was published
   on **Sunday 2026-11-08**, i.e. **on** `current_week_ending`, and no report for data day
   2026-11-08 exists in the repository.

Both give `cut_0 = 5`. The model refuses to run unless the frame confirms `cut0_data_day_is_anchor`
**and** that the anchor's SitRep was published on or before `current_week_ending` — both hold.

The only remaining alternative is a **spec-literal** one: "the state of the data at the end of
Sunday 2026-11-08". That reading is published as the **`cut0_6`** scenario (§9): cases **0.847**,
deaths **0.505**. It is not the base case, because nothing dated 2026-11-08 exists in the
repository and counting it would assert a figure that has not been published.

**A structural floor on the headline.** Because the cohort Sunday has **−0.5 days** of delay
available at `cut_0`, its occurrences cannot be reported at horizon 0 under *any* delay shape. With
this week's occurrence weights that alone bounds `p_0 ≤ 0.8614`, i.e.
`unreported_this_week ≥ 0.1386` for both metrics
(`_handcheck.json → structural_floor_on_unreported_this_week`; asserted in `_check.py`). The rest
of the headline is the delay distribution.

### 2.4 Horizons

| horizon | horizon_week_ending | cut data day | days from anchor | meaning |
|---|---|---|---|---|
| 0 | 2026-11-08 | 2026-11-07 | 0 | already in the national totals as of the week's end |
| +1 | 2026-11-15 | 2026-11-14 | 8 | late reports arriving in week 46 |
| +2 | 2026-11-22 | 2026-11-21 | 15 | late reports arriving in week 47 |
| +3 | 2026-11-29 | 2026-11-28 | 22 | late reports arriving in week 48 |
| +4 | 2026-12-06 | 2026-12-05 | 29 | late reports arriving in week 49 |

---

## 3. Evidence

All numbers in this section are produced by `_frame.py` into `_frame.json`, from in-repo files only.

### 3.1 Daily reconstruction of the cohort week (SitReps N°173–N°177, plus the recovered Monday)

| data day | SitRep | new cases | community PM deaths | intra-CTE deaths | day deaths | samples analysed | positives | positivity |
|---|---|---|---|---|---|---|---|---|
| **2026-11-02** Mon | *none in repo* | **74** *(recovered)* | n/p | n/p | **38** *(recovered)* | n/p | n/p | n/p |
| **2026-11-03** Tue | 173 | 62 | 18 | 16 | **34** | 441 | 62 | 14.1 % |
| **2026-11-04** Wed | 174 | 73 | 23 | 9 | **32** | 526 | 73 | 13.8 % |
| **2026-11-05** Thu | 175 | 62 | 22 | 15 | **37** | 454 | 62 | 13.7 % |
| **2026-11-06** Fri | 176 | 76 | 22 | 13 | **35** | 456 | 76 | 16.7 % |
| **2026-11-07** Sat | 177 | 41 | 12 | 9 | **21** | 423 | 41 | 9.7 % |
| **cohort Mon–Sat total** | | **388** | **97** *(Tue–Sat)* | **62** *(Tue–Sat)* | **197** | **2 300** *(Tue–Sat)* | **314** | **13.65 %** |
| *2026-11-08 Sun* | *—* | *not published before the cutoff* | | | | | | |

Reconciliation against the series: 10 920 − 10 532 = **388** cases and 5 323 − 5 126 = **197**
deaths Mon→Sat. The death split closes **exactly on all five published days** against INSP's own
stated day total (`frame.death_split_check`, 5/5; and 7/7 on the previous week). The Monday's
recovered 74 / 38 are the two-day increment (136 / 72) less 2026-11-03's stated day totals (62 / 34).

Weekly totals from the series (`frame.weekly_totals_from_series`), all complete weeks:

| week ending | 09-13 | 09-20 | 09-27 | 10-04 | 10-11 | 10-18 | 10-25 | **11-01** |
|---|---|---|---|---|---|---|---|---|
| cases | 572 | 475 | 383 | 487 | 463 | 486 | 508 | **472** |
| deaths | 284 | 222 | 192 | 224 | 233 | 221 | 285 | **239** |

**W44 came in below W43 on both metrics** (472 / 239 against 508 / 285) and is confirmed exactly by
UKHSA week 44 (§1.2). The like-for-like partial comparison is Mon→Sat against Mon→Sat: cases
**407 → 388** (−4.7 % on the week, log **−0.00683**/day) and deaths **216 → 197** (−8.8 %, log
**−0.01315**/day). **Both metrics are negative for the second week running and are now only
0.0063/day apart**, against 0.0127/day a week ago — which is why the occurrence tilt moves slightly
more negative with a *narrower* prior (§5.4 item 10).

### 3.2 The Ituri harmonisation did **not** come back — the week's decisive evidence

`frame.harmonisation_followup`:

```
SitRep N°169 (data day 2026-10-30) stated national cumulative deaths  5 372   <- carries +314 Ituri
SitRep N°170 (data day 2026-10-31) stated national cumulative deaths  5 103   <- withdrawn
processed series 2026-10-30 ... 2026-11-07:
  5 058, 5 103, 5 126,  [no row 11-02],  5 198, 5 230, 5 267, 5 302, 5 323
days since the withdrawal at the anchor                                   7
any cohort-week death increment above mean + 2 sd (57.0)?               none
```

So **seven full days after being published and withdrawn, the +314 has not re-entered the series**,
and the backlog-dump screen finds no exceedance on either metric in the cohort week (§3.6). Three
consequences for this forecast:

1. **The channel's measured *delivery* is zero so far.** Last week's note read the exercise as a
   direct measurement of the size of the retrospective death-attribution channel and raised
   `q_deaths` to 0.215 accordingly. One week of follow-up says the channel is real but did not
   deliver into the next reporting week. `q_deaths` is trimmed to **0.200** (§5.4 item 7).
2. **Whatever it delivers, it delivers late.** A channel that announces, withdraws and then stays
   silent for a week has its mass beyond +1 and +2 by construction. `H_deaths`' >+4 mass goes
   0.33 → **0.36** (§5.4 item 9). These two moves very nearly cancel in `still_unreported_+4`,
   which is why that number is flat at 0.071 while the death headline falls.
3. **The processed series' integrity improved.** Where the previous vintage found a blank death
   cell at 2026-10-30, the re-synced file carries the pre-harmonisation 5 058 and the two day
   increments close exactly (§1.1). The source's capacity to revise is unchanged; the reference
   series' refusal to carry the revision is now explicit rather than implicit.

### 3.3 The case series is still a **laboratory-result-date** series

On the cohort days that resolve to a single day, the daily rise in national cumulative confirmed
cases equals that day's national positives (`frame.lab_identity_check`):

| data day | 11-02+11-03 | **11-04** | **11-05** | 11-06 | 11-07 |
|---|---|---|---|---|---|
| series increment | 136 *(2 days)* | **73** | **62** | 75 | 42 |
| positives that day (INSP) | 62 *(11-03 only)* | **73** | **62** | 76 | 41 |
| break | *span* | 0 | 0 | **−1** | **+1** |

The only break is a **single off-by-one** in the published cumulative on 2026-11-06 (narrative
10 879, series 10 878) that **reverses the next day** (`frame.cum_stated_vs_series`: the five case
gaps are 0, 0, 0, −1, 0 and all five death gaps are 0, and both narrative and series land on
10 920 / 5 323 at the anchor). It is a transcription-level artefact, not a backfill event.

Consequences for the delay model, unchanged in structure from previous vintages:

1. There is **no national aggregation lag** between a positive result and its appearance in the
   cumulative total. The whole occurrence-to-report delay sits **upstream** of the result:
   onset → care-seeking (or death) → alert → verification → validation → investigation → specimen →
   analysis. The specimen→result step is not therefore zero; that step is what
   `case_specimen_to_count_median` prices. The alternative reading — a materially longer aggregation
   step — is the **`slow_aggregation`** scenario of §9 (case headline 0.911).
2. A reporting triangle `n_{t,d}` **cannot** be formed from the processed repository, so the delay
   distribution is **constructed**, not fitted (§4.1).
3. Deaths enter by two channels only, and the arithmetic closes exactly every published day (§3.1).

### 3.4 Magnitude of right-truncation

Two distinct truncations compound again this week:

- **Report-side**: the anchor's cumulative covers Mon→Sat in full; the cohort Sunday is absent, and
  one cohort day (2026-11-02) is covered only as part of a two-day increment.
- **Delay-vs-window**: at `cut_0` the delay available to each occurrence day runs
  **5.5, 4.5, 3.5, 2.5, 1.5, 0.5, −0.5 days** (Mon → Sun). Against a case onset-to-publication
  median near **8.0 days** (§5.5), almost none of the week's cases can physically be in print. With
  the batch channel switched off so only the routine channel contributes, the model's median
  reported share at `cut_0` is **0.123** for cases and **0.502** for deaths
  (`_sensitivity.json`, `no_batch`: `unreported_this_week` 0.877 / 0.498) — i.e. **fewer than one in
  eight** of the cohort's eventually-reported cases could be in the totals.

### 3.5 Is the week faster or slower? — **the testing squeeze reversed**

**The single clearest change of the week** (`frame.testing`, like-for-like Tue→Sat because the
cohort week has no SitRep for its Monday):

| | W44 (Tue–Sat) | W45 (Tue–Sat) | change |
|---|---|---|---|
| samples analysed | 2 252 | **2 300** | +2.1 % |
| mean samples/day | 450.4 | **460.0** | **+2.1 %** |
| positives | 323 | **314** | −2.8 % |
| pooled positivity | 14.34 % | **13.65 %** | **−0.69 pt** |

Rising throughput with *falling* yield is the opposite of last week's signature (−14.0 % throughput
with +1.55 pt positivity), which is what the previous vintage's +0.030 regime premium was mostly
bought for. That premium is therefore unwound by a point (§5.4 item 2).

**The investigation line is the week's contradiction.** INSP published a usable national or
provincial investigation line on only **two** of the five published cohort days
(`frame.qualitative_evidence.investigation`):

| data day | what was published |
|---|---|
| **2026-11-03** | Ituri: 1 394 alerts, **all 230** validated suspects investigated (100 %), none left uninvestigated. North Kivu: 2 022 alerts, **all 238** validated suspects investigated. → **0 of 468 deferred** |
| **2026-11-05** | alert verification stated at **99.9 %** |
| **2026-11-06** | 4 176 alerts in six provinces, **3 855 (92.3 %) verified**, 506 (13.1 %) validated as suspected cases; **the narrative says all 506 were investigated (100 %) while the alert table of the same report records 262 not investigated** (149 North Kivu, 99 Ituri, 13 Haut-Uélé, 1 Sud-Ubangi) — *"the investigation coverage published for the day is internally inconsistent"* |

The W44 comparator was **141 of 1 678 validated suspects (8.4 %)** deferred across its three days
with a national line. This week the two readable days give either **0 %** (narrative) or
**262 / 974 = 26.9 %** (table). A mid-point reading is worse than W44's, and an internally
inconsistent report is itself a reporting-quality signal; both are priced at +0.012 in the regime
scorecard, not more, because the evidence contradicts itself.

**Contact follow-up deteriorated.** 83.9 % (3 Nov), 82.7 % (4 Nov), 82.6 % (5 Nov), **75.4 %**
(6 Nov) — mean **81.2 %** against **85.7 %** over W44's Mon→Sat (84.5, 85.4, 87.2, 84.5, 85.8,
86.6) and 85.4 % over its full seven days. INSP itself flags that the 7.2-point fall on 6 November
is **not comparable**, because Sud-Ubangi stopped transmitting contact data and Nord-Ubangi fell to
no contact at all, so the denominator moved from 38 054 across six provinces to 33 053 across five
(`frame.qualitative_evidence.contact_followup`). That is why this is worth +0.006 and no more.

**Provinces dropping in and out.** Nord-Ubangi's alert indicators were *"not available"* on
3 November, the province returned on 5 November with four alerts, and disappeared again on
6 November; Sud-Ubangi transmitted nothing at all on 5 November and returned partly on 6 November;
Bafwasende (Tshopo) response activities are **suspended for insecurity** with its data unavailable
on 5 and 6 November. Laboratory-side, the Buta laboratory could analyse **none** of the four
samples received on 3 November and only four of nine on 4 November because of a generator failure,
the remainder *"staying pending"*; North Kivu left **four of 302 received samples unanalysed** on
6 November (`frame.qualitative_evidence.lab_pending`).

**Security.** An ADF attack during the night of 5–6 November in Beni territory caused the flight of
patients, **among them high-risk Ebola contacts**, from an observation site; the Avakubi point of
control (Mambasa, Ituri) remained non-functional for insecurity; the Bas-Uélé providers' strike
still closed five points of control of the Viadana health zone on 3, 4 and 5 November.

**Net reading.** The regime factor is a named **scorecard** that sums to **+0.020**
(§5.4 item 2) against +0.030 last week.

### 3.6 No backlog dump anywhere in the cohort week

Screening all 1-day-resolvable daily increments since 2026-08-01 (`frame.backlog_dump_screen`):

| | n | mean | sd | mean+2sd | mean−2sd | cohort-week increments | exceedances |
|---|---|---|---|---|---|---|---|
| cases | 94 | 73.66 | 16.55 | **106.76** | 40.56 | 73, 62, 75, 42 *(11-02/03 unresolvable)* | **none** |
| deaths | 94 | 37.45 | 9.80 | **57.04** | 17.86 | 32, 37, 35, 21 *(11-02/03 unresolvable)* | **none** |

No day in the cohort week is a high or a low outlier on either metric — and crucially, nothing of
the size the withdrawn Ituri harmonisation would have produced (+314 ≈ 5.5 × mean + 2 sd on the
death screen).

### 3.7 Delay-shape evidence on the death channel — the queue halved, the tail did not

**(a) The postponed-burial queue shortened sharply.** `frame.burial_queue`, from the two provinces
that publish both postponed burials and bodies swabbed:

| | 3 Nov | 4 Nov | 5 Nov |
|---|---|---|---|
| Ituri: burials carried out / alerts | 83 / 115 | 53 / 90 | 69 / 102 |
| Ituri: postponed | 6 | 16 | 15 |
| Ituri: bodies swabbed | 75 | 49 | 75 of 84 |
| North Kivu: burials / alerts | 56 / 81 | 71 / 100 | 64 |
| North Kivu: postponed (to next day) | 23 | 25 | *n/p* |
| North Kivu: bodies swabbed | 53 | 69 | 61 |
| **Little's law depth (postponed / swabbed)** | **(6+23)/(75+53) = 0.227 d** | **(16+25)/(49+69) = 0.347 d** | *n/a* |

Against **0.556 d** at last week's cut, that is a fall of roughly **40 %**. Swabbing throughput also
rose: adding Tshopo (0, 2, 1) and Haut-Uélé (*n/p*, 6, 4) gives about **128 / 126 / 141** bodies a
day against about **108** a day a week ago. At the matched days' confirmation yield per body swabbed
(63 community post-mortem confirmations per 384 bodies swabbed = **16.4 %**), the 41-body queue on
4 November holds about **6.7** expected confirmed community deaths, **3.4 %** of the 197-death
observed cohort — against 12.0 and 5.6 % a week ago (`_implied_counts.json → queue_cross_check`).

**(b) The slow tail did not improve.** Tshopo left **seven bodies unswabbed on 3 November** *"for
want of application of the provincial decree"*, managed **one** complete burial and **one** swab on
5 November, and on 6 November INSP lists *"a low remounting of alerts, above all of deaths"* among
the province's case-management challenges, the province having notified 124 alerts of which five
were validated. In Bas-Uélé *"three complete safe and dignified burials could not be carried out"*
on 3 November under the providers' strike. Ituri recorded **22** body-swab failures on 4 November
and **16** on 5 November (11 on 1 November).

So the death channel this week is **a shorter queue in front of the same closed doors**: the
median of the community post-mortem component is cut, its dispersion is not (§5.4 item 5).

### 3.8 Composition of the cohort week — and the ex-post correction, now measured on the matched window

| | W43 (complete) | **W44 (complete)** | W44 (Tue–Sat) | **W45 (Tue–Sat)** | pooled W44c + W45obs |
|---|---|---|---|---|---|
| post-mortem share of confirmations `w_pm` | 0.3552 | **0.3305** | 0.3313 | **0.3089** | 0.3218 |
| intra-treatment-centre share of deaths `w_cte` | 0.3566 | **0.3515** | 0.3886 | **0.3899** | 0.3668 |

**The partial-week bias is now measured on the matched window, and the two shares behave
completely differently** (`frame.composition.sunday_correction_*`):

| correction (partial → complete) | `w_pm` | `w_cte` |
|---|---|---|
| W43, Mon–Sat → complete | +0.0140 | −0.0434 |
| W44, Mon–Sat → complete | **−0.0037** | −0.0235 |
| **W44, Tue–Sat → complete** (the matched window for this week) | **−0.0008** | **−0.0371** |

`w_cte` has a consistent **negative** partial-week bias on all three readings — Sundays carry
relatively fewer intra-treatment-centre deaths. `w_pm` does **not**: the matched correction is
−0.0008, essentially zero, and last vintage's +0.0140 (n = 1) was noise. **That is a direct
ex-post refutation of a judgement the previous note made, and it is corrected in §5.4 item 3.**

Applying the matched corrections to this week's Tue–Sat readings gives **`w_pm` ≈ 0.308** and
**`w_cte` ≈ 0.353**.

### 3.9 Independent cross-checks on the series

- **UKHSA week 44** (fetched 2026-11-10) gives **10 532 / 5 126** as of 1 November 2026 and an
  increase of **472 cases and 239 deaths**; the in-repo series carries exactly those cumulative
  values at that data day **and exactly 472 / 239** as that week's totals. Level *and* weekly
  increments confirmed externally.
- **Internal reconciliation**: the community / intra-CTE death split closes **5/5** on published
  cohort days and **7/7** on the previous week; the stated cumulative totals match the series on
  every cohort day except the single −1 of §3.3; the two-day 11-02/11-03 increment resolves
  exactly into 74 + 62 cases and 38 + 34 deaths.
- **No disagreement with the reference series is outstanding.** The only external figure that ever
  conflicted — the 5 372 death toll reported by one outlet at the turn of November
  (`other_findings_summary.json`) — is the withdrawn harmonisation of §3.2, and the series has
  stayed on the pre-harmonisation path ever since.

---

## 4. What the permitted evidence does **not** let me assess

1. **No reporting triangle, therefore no fitted delay.** The processed series is report-date and
   does not revise backwards, so `n_{t,d}` cannot be formed and the delay distribution cannot be
   estimated from the data. It is **constructed** from individual-level anchors and checked against
   them (§5.5). This remains the single largest epistemic limitation.
2. **No occurrence-date denominator, ever.** The repository publishes no onset-date or
   date-of-death line list, so the week-45 cohort is never directly observable and this forecast
   **cannot be scored ex post**, now or later. §8.1 scores only what *is* observable.
3. **The national investigation line exists on two of the five published cohort days, and one of
   those two contradicts itself.** 3 November gives 0 % deferral in the two main provinces,
   6 November gives 0 % or 26.9 % depending on whether the narrative or the table of the same
   report is believed. The true weekly deferral could plausibly be anywhere from 2 % to 25 %.
4. **Specimen turnaround is not measured.** Samples analysed and positives are published daily; the
   time from collection to result is not.
5. **Whether the +314 harmonisation will ever be re-applied, and when, is unknowable.** It was
   published, withdrawn within 24 hours and has been silent for seven days. The model treats it as
   evidence about the *size* and *lag* of the batch channel, not as a scheduled event.
6. **Whether 2026-11-02 was an INSP publication outage or a corpus gap cannot be settled.** The
   3 November report quotes a previous-reporting-day contact-follow-up rate (84.4 %) that does not
   match 1 November's published 84.0 %, which points to a 2 November report that the repository
   does not hold. The counts are unaffected either way.
7. **Burial and swab figures stop at 5 November.** No safe-burial line for 6 or 7 November is in
   the corpus, so the queue measurement rests on the first three cohort days.
8. **Sub-national delays are averaged away.** Ituri (≈ 69.7 % of cumulative cases), North Kivu, and
   the provinces whose channel has stopped certainly have different delay distributions; the model
   carries one national mixture.
9. **Report-day-of-week effects are not modelled**, though §3.8 now shows a *compositional* Sunday
   effect on `w_cte` three times over. That is handled through the `w_cte` prior, not through a
   day-of-week delay term.
10. **No independent nowcast exists to benchmark against** (§1.2), for the fourth consecutive
    vintage.
11. **Mobility data are 14 weeks stale** and carry no cohort-week reporting signal.
12. **Operational biological/clinical content was excluded by design** and nothing in this note
    depends on it.

---

## 5. Model

### 5.1 Why an analytic single-week nowcast rather than a fitted triangle

Because no triangle exists (§4.1). The estimator follows the Höhle / an der Heiden formulation —
treat `p_k` as a **right-truncated delay CDF** evaluated at the cut, not as an empirical completion
ratio — with the McGough *et al.* decomposition of occurrence intensity × delay PMF, and the
van de Kassteele shape constraints (unimodal in delay, effectively zero beyond a maximum delay),
which the lognormal components satisfy by construction.

### 5.2 Estimator

Per metric and per Monte-Carlo draw (400 000 draws, seed 20261110):

```
p_k = (1 - q) * E_u[ F_routine(cut_k - u + 0.5) ]  +  q * Hcum_k

unreported_this_week    = 1 - p_0
late_report_fraction_+k = p_k - p_{k-1}
still_unreported_+k     = 1 - p_k
```

with `u = 0 (Mon 2026-11-02) … 6 (Sun 2026-11-08)`, occurrence-day weights `w_u ∝ exp(r u)`, and
the +0.5-day double-interval-censoring continuity correction of Park *et al.* The coherence
identities therefore hold **exactly on every draw** (asserted at `atol = 1e-9` inside `_model.py`);
the published numbers are **marginal quantiles** of that joint distribution.

Two channels are mixed. `F_routine` is the routine surveillance pathway. `q` is the share of the
eventually-reported cohort that reaches the national total only through DHIS2 cleaning /
provincial reconciliation — a **batch** channel with no mass at lag 0 and its own weekly timing
`H` over (+1, +2, +3, +4, >+4).

### 5.3 Routine delay distributions

**Cases** — a mixture of a living channel and a post-mortem channel, weighted by `w_pm`:

- living: onset → specimen (lognormal, median anchored at **4.4 d**, log-sd 0.19, clipped to the
  NEJM 95 % CrI on the median **[3.0, 7.8]**, component sd-log U(0.72, 1.05) so the component mean
  sits near the NEJM mean of 7.4 d), convolved (Fenton–Wilkinson) with specimen → national count
  (median U(0.55, 1.80) d, sd-log U(0.50, 0.95));
- post-mortem: onset → death (median U(7.2, 9.6) d, sd-log U(0.45, 0.75) — **biological, and the one
  component NOT scaled by the regime factor**), convolved with death → post-mortem result.

**Deaths** — a mixture weighted by `w_cte`:

- intra-treatment-centre: death → report, median U(0.35, 1.00) d — same-day to next-day, because
  the community / intra-CTE split closes against INSP's own stated day total on **5 of 5** published
  cohort days and 7 of 7 the previous week;
- community: death → post-mortem result, median **U(1.85, 4.60) d**, sd-log U(0.72, 1.20) — the
  shared physical channel, **sped up but not narrowed** this week (§5.4 item 5).

All reporting-side medians are multiplied by a **system-wide timeliness regime factor**
`g ~ LogNormal(0.020, 0.150)` clipped to [0.68, 1.50] (median **1.020**, 90 % 0.797–1.306). The
onset→death component is excluded from `g` because it is biology, not reporting.

### 5.4 The judgement calls, and what each rests on

Every entry below is a named `PARAMS` key in `_model.py` carrying its justification string and its
2026-11-03 value; the isolated effect of each is the corresponding `*_as_prev` scenario in §9.

| # | parameter | 11-03 → **11-10** | rests on | isolated effect (median) |
|---|---|---|---|---|
| 1 | `cut0_offset_days` | 5 → **5** | both readings land on data day 2026-11-07 (§2.3) | none; makes this week directly comparable with last |
| 2 | `regime_log_mean` | +0.030 → **+0.020** | a named **scorecard** that sums exactly to the value (asserted in `_check.py`): testing throughput and positivity **−0.008** (+2.1 % samples/day with −0.69 pt positivity: last week's squeeze reversed, §3.5); investigation deferral **+0.012** (0 of 468 on 3 Nov vs a table-based 262 of 506 on 6 Nov that the same report's narrative contradicts); contact follow-up **+0.006** (81.2 % vs 85.7 %, part denominator-driven); publication/corpus gap **+0.006** (no report for data day 2026-11-02 — see §4.6 for the caveat); security and stoppage **+0.004** (Bafwasende suspended, ADF attack on an observation site, Bas-Uélé strike, Tshopo post-mortem near-stopped, Buta laboratory generator failure) | cases 0.897 → 0.896; deaths 0.603 → 0.601 |
| 3 | `w_pm_mean` | 0.340 → **0.312** | **ex-post correction in the opposite direction to last week's.** The matched Tue→Sat partial-week bias for W44 is **−0.0008**, i.e. essentially nil, so last vintage's +0.0140 (n = 1) was noise and its 0.340 was too high. Corrected cohort-week value **0.308**; pooled complete-W44 + cohort-week 0.3218; set between them (§3.8) | cases 0.900 → 0.896 (**faster**) |
| 4 | `w_pm_conc` | 25 → **22** | the cohort-week reading rests on five published days, not six | ≈ 0 on the median; widens the band |
| 5 | `death_to_pm_result_median` | U(1.95, 4.90) → **U(1.85, 4.60)** | the postponed-burial queue fell **0.556 → 0.227–0.347 d** and swabbing throughput rose ~108 → ~126–141 bodies/day (§3.7a). Central anchor 3.425 → **3.225 d** (−5.8 %), of which the regime unwind supplies ≈ −1.0 %. Deliberately a **smaller** cut than the queue alone would justify, because Tshopo's and Bas-Uélé's channels are still stopped and Ituri's swab failures rose to 22/16 a day (§3.7b) | deaths 0.610 → 0.601; `still_+4` 0.072 → 0.071 |
| 6 | `death_to_pm_result_sdlog` | U(0.72, 1.20) → **unchanged** | the dispersion is driven by stopped provinces, not by the queue, and no stoppage ended inside the cohort week | — |
| 7 | `w_cte_mean` / `conc` | 0.358 / 16 → **0.354 / 15** | the matched Tue→Sat correction for W44 is **−0.0371**, giving a corrected cohort-week 0.3528 against the last complete week's 0.3515; 0.354 is their midpoint. Prior widened because the cohort reading rests on five days (§3.8) | deaths 0.600 → 0.601 |
| 8 | `q_cases_mean` | 0.155 → **0.150** | **down** for the 2026-11-02 outage being absorbed **completely within 24 hours** — the first clean measurement of the national aggregation channel's catch-up speed, and it is **one day** — and for no new health zone entering the cumulative table with pre-accumulated cases (67 zones throughout); **up** for Nord-Ubangi and Sud-Ubangi dropping in and out of the alert table, Bafwasende's data unavailable, and the Buta laboratory's explicitly pending samples. Upper anchor unchanged: WHO's 26 July reconciliation added 272 of 839 cases = **32.4 %** | cases `still_+4` 0.063 → 0.062 |
| 9 | `q_deaths_mean` / `conc` | 0.215 / 20 → **0.200 / 18** | **§3.2**: the one measured instance of this channel delivered **nothing** in the following seven days. A trim, not a reversal, because the channel's existence is documented, because Tshopo's death ascertainment is explicitly weak so those deaths can only ever be attributed retrospectively, and because the WHO 26 July upper anchor (174 of 470 deaths = **37.0 %**) stands. Widened because the prior must now cover both "nothing at all" and "a 314-death exercise" | deaths 0.609 → 0.601; `still_+4` 0.076 → 0.071 (with item 11) |
| 10 | `occurrence_tilt_r` mean / sd | −0.005 / 0.025 → **−0.010 / 0.022** | both Mon→Sat readings are negative (cases −0.00683/day, deaths −0.01315/day) and only 0.0063/day apart (§3.1); W44 was itself below W43 | cases 0.897 → 0.896; deaths 0.604 → 0.601 |
| 11 | `H_deaths` | (0.16, 0.20, 0.18, 0.13, 0.33) → **(0.14, 0.19, 0.18, 0.13, 0.36)** | 0.03 moved from +1 and +2 into >+4, on §3.2's non-event: a channel that announces, withdraws and then stays silent for a week has its mass later than +1 or +2 | deaths `still_+4` 0.065 → 0.071 (with item 9) |
| 12 | `H_cases` | (0.25, 0.26, 0.17, 0.11, 0.21) → **unchanged** | the forces cancel: the 11-02 outage proves one-day catch-up (near horizons), Nord-/Sud-Ubangi intermittency and Bafwasende's stopped flow argue the other way | — |
| — | every remaining routine-delay parameter (`case_onset_to_specimen_*`, `case_specimen_to_count_*`, `onset_to_death_*`, `cte_death_to_report_*`, `regime_log_sd`, `regime_clip`, `q_cases_conc`) | **unchanged** | their anchors (NEJM, Ebengo, WHO, the pooled EVD onset-to-death estimate) did not move, and the week's measured reporting environment is carried by the regime factor so the anchors stay pinned to their citations | — |

### 5.5 Calibration

**(a) Against the NEJM onset→sample statistic.** The living channel's onset→specimen median draws
to **4.49 d** (NEJM point 4.8, 95 % CrI 3.5–7.8). The *pooled* case-side onset→specimen quantity,
which mixes in the post-mortem channel's whole onset-to-death interval, is necessarily longer and
must not be compared with 4.8 directly.

**(b) Against this outbreak's own direct onset→REPORT measurement.** Ebengo *et al.*'s
Gamma(5.335, 0.620) has mean **8.605 d**, median **8.074 d**. The model's marginal case delay has
median **8.015 d** — agreement to **0.06 d**, closer than any previous vintage. The two still
differ in shape: the model's body is slower in the first days (CDF at 3.5 d: 0.171 vs 0.049) and
its tail fatter (at 14.5 d: 0.773 vs 0.928). Taking the gamma literally is the **`ebengo_shape`**
scenario of §9 (headline **0.952**, `still_+4` **0.026**): more missing now, recovered faster. The
gap between the two is the honest width of the case headline and is why the 90 % band runs
0.822–0.947.

**(c) Against the external delay range.** The model's case marginal (median 8.0 d) sits between
epiforecasts' Isiro-based ~4 d prior and Akhmetzhanov *et al.*'s 11.6 d mean for North Kivu
2018–19 / Tariq *et al.*'s terminal 11.9 d — inside the DRC-EVD literature range, nearer its slow
end, which is where a system with a contested investigation backlog belongs.

**(d) Deaths.** Marginal median **1.86 d** — same-day/next-day treatment-centre deaths mixed with a
community post-mortem channel whose central anchor is 3.23 d. Of the deaths announced in the cohort
week, the model implies about **37 %** occurred in that same week (85 of the 226.9 7-day-equivalent
announced deaths in §7's central row), essentially unchanged from a week ago: the shorter burial
queue is offset by the slightly lower `w_cte` and by the trimmed batch channel.

**(e) Order-of-magnitude check on the >+4 death mass.** The model puts **7.1 %** of a week's
eventual deaths beyond four weeks. Applied to the ~5 300 confirmed deaths accumulated over the
epidemic's ~25 weeks, that is ≈ **376** deaths nationally arriving after four weeks. The Ituri
exercise alone would have delivered **314**, and Ituri is ~70 % of the burden. So the >+4 mass
remains at the **low** end of what one observed exercise implies — which is why §11 still ranks the
batch channel as the top uncertainty and why `big_batch` (`still_+4` = 0.140) is the relevant
upside scenario rather than a remote one.

### 5.6 An independent hand-check of the headline

`_handcheck.py` reproduces every `p_k` from three quantities only — the tabulated marginal delay
CDF, the cut, and `q`/`H` — using **log-linear interpolation** rather than the model's own
lognormal evaluation, i.e. a different numerical route. For cases at `cut_0 = 5`:

| occurrence day *u* | Mon 0 | Tue 1 | Wed 2 | Thu 3 | Fri 4 | Sat 5 | Sun 6 |
|---|---|---|---|---|---|---|---|
| delay available (d) | 5.5 | 4.5 | 3.5 | 2.5 | 1.5 | 0.5 | **−0.5** |
| `F(t)` cases | 0.3308 | 0.2527 | 0.1712 | 0.0922 | 0.0288 | 0.0010 | **0** |
| `F(t)` deaths | 0.8099 | 0.7613 | 0.6940 | 0.5970 | 0.4458 | 0.1499 | **0** |
| weight `w_u` | 0.1472 | 0.1457 | 0.1443 | 0.1428 | 0.1414 | 0.1400 | 0.1386 |

Cases: weighted sum **0.1276**, × (1 − q = 0.850) = **0.1085** against the model's median `p_0` of
**0.1044** — a Jensen gap of 0.004, well inside the 0.02 tolerance. Deaths: 0.4995 × 0.800 =
**0.3996** against **0.3987**. Every one of the ten `p_k` values reproduces within **0.0093**
(`_handcheck.json`), and `_check.py` asserts it.

---

## 6. Results

### 6.1 Cumulative reported share of the week-45 cohort, `p_k` (medians)

| series | p_0 | p_+1 | p_+2 | p_+3 | p_+4 |
|---|---|---|---|---|---|
| DRC cases | **0.104** | 0.524 | 0.774 | 0.886 | 0.938 |
| DRC deaths | **0.399** | 0.758 | 0.847 | 0.898 | 0.929 |

### 6.2 The conditional weekly delay PMF (this *is* the delay distribution)

| series | lag 0 | +1 | +2 | +3 | +4 | >+4 |
|---|---|---|---|---|---|---|
| **DRC cases** | **0.104** | 0.417 | 0.246 | 0.109 | 0.050 | **0.062** |
| **DRC deaths** | **0.399** | 0.352 | 0.083 | 0.044 | 0.026 | **0.071** |

Read: of the week-45 cases that will ever be confirmed, about **10 %** are in that week's own
totals, **42 %** arrive in the first following week, and about **6 %** take longer than four weeks.
Deaths report on time **3.8×** more often (40 %) because intra-treatment-centre deaths enter the
same day's table and community post-mortem confirmations follow within a couple of days — but their
residual tail remains the **harder** one and, for the second vintage running, **larger than the
cases' tail** (0.071 vs 0.062), because what is left is retrospective **attribution** and a
refusal-driven physical queue rather than laboratory confirmation. A lag-0 case completeness of 0.10
sits near the low end of the NobBS case studies (~4 % for dengue in Puerto Rico; >80 % for US ILI),
which is where a system with an ~8-day onset-to-publication median and an unpublished cohort Sunday
belongs.

### 6.3 Deliverable fractions — medians and 90 % intervals (full 10 %…90 % bands in the CSV)

**Cases**

| quantity | horizon | week ending | median | 90 % interval |
|---|---|---|---|---|
| `unreported_this_week` | 0 | 2026-11-08 | **0.896** | 0.822 – 0.947 |
| `late_report_fraction` | +1 | 2026-11-15 | 0.417 | 0.337 – 0.494 |
| `late_report_fraction` | +2 | 2026-11-22 | 0.246 | 0.187 – 0.307 |
| `late_report_fraction` | +3 | 2026-11-29 | 0.109 | 0.070 – 0.157 |
| `late_report_fraction` | +4 | 2026-12-06 | 0.050 | 0.027 – 0.086 |
| `still_unreported_fraction` | +1 | 2026-11-15 | 0.476 | 0.349 – 0.600 |
| `still_unreported_fraction` | +2 | 2026-11-22 | 0.226 | 0.142 – 0.327 |
| `still_unreported_fraction` | +3 | 2026-11-29 | 0.114 | 0.061 – 0.189 |
| `still_unreported_fraction` | **+4** | 2026-12-06 | **0.062** | 0.028 – 0.118 |

**Deaths**

| quantity | horizon | week ending | median | 90 % interval |
|---|---|---|---|---|
| `unreported_this_week` | 0 | 2026-11-08 | **0.601** | 0.474 – 0.724 |
| `late_report_fraction` | +1 | 2026-11-15 | 0.352 | 0.273 – 0.430 |
| `late_report_fraction` | +2 | 2026-11-22 | 0.083 | 0.038 – 0.148 |
| `late_report_fraction` | +3 | 2026-11-29 | 0.044 | 0.016 – 0.107 |
| `late_report_fraction` | +4 | 2026-12-06 | 0.026 | 0.007 – 0.079 |
| `still_unreported_fraction` | +1 | 2026-11-15 | 0.242 | 0.123 – 0.396 |
| `still_unreported_fraction` | +2 | 2026-11-22 | 0.153 | 0.067 – 0.287 |
| `still_unreported_fraction` | +3 | 2026-11-29 | 0.102 | 0.040 – 0.214 |
| `still_unreported_fraction` | **+4** | 2026-12-06 | **0.071** | 0.024 – 0.164 |

**Coherence.** The identities hold **exactly on every draw**. The published numbers are **marginal
quantiles**, and quantiles do not add, so the medians satisfy them only approximately: cases
0.417 + 0.246 + 0.109 + 0.050 + 0.062 = 0.884 against `unreported_this_week` 0.896 (residual
**−0.012**); deaths 0.352 + 0.083 + 0.044 + 0.026 + 0.071 = 0.576 against 0.601 (residual
**−0.025**). At **every** quantile level `still_unreported` is non-increasing in *k* and no larger
than `unreported_this_week`, which is automatic because those inequalities hold draw by draw.

**Speed of backfill.** Four weeks recover **0.896 − 0.062 = 0.834** of the cohort's cases — **93 %**
of everything the delay will ever return — and **0.601 − 0.071 = 0.530** of the deaths, **88 %**.
For cases the missing mass roughly halves each week for two weeks (0.896 → 0.476 at +1 → 0.226 at
+2); for deaths **60 %** of the recovery happens in the **first** following week (0.601 → 0.242),
after which the residual decays slowly because what remains is attribution and a refusal-driven
burial queue, not laboratory confirmation.

---

## 7. Implied late counts (context only — the deliverable is fractions)

From `_implied_counts.py`. The volume *announced* in a reporting week draws on several occurrence
weeks, so with a weekly cohort `C` growing at log rate `ρ` per week and the §6.2 PMF `f_j` (the >+4
mass placed at 5.5 weeks), `announced_W = C_W · Σ_j f_j e^{−ρ j}`, hence `C_W = announced_W / S`.

**The completion rule was tested again and this time it over-shot.** The 2026-11-03 vintage used
the two-week Mon–Sat share (0.8058 / 0.8281) and projected a complete W44 of **505.1 cases /
260.8 deaths**; the realised W44 is **472 / 239** — errors of **+7.0 %** and **+9.1 %**. The
retired six-week rule (0.8552 / 0.8463) would have given **475.9 / 255.2**: **+0.8 %** on cases and
**+6.8 %** on deaths, better on both. The reason is visible in the realised shares: the Sunday of
W44 was unusually light.

| week ending | 10-11 | 10-18 | 10-25 | **11-01** |
|---|---|---|---|---|
| realised Mon–Sat share, cases | 0.8099 | 0.8004 | 0.8110 | **0.8623** |
| realised Mon–Sat share, deaths | 0.8069 | 0.8145 | 0.8386 | **0.9038** |

The two-week pooled share is kept as central because it is the rule in force and it now
incorporates the high W44 Sunday, but the six-week alternative is published beside it.

| completion rule | Mon–Sat share (cases / deaths) | 7-day-equivalent announced |
|---|---|---|
| **two-week share (central)** | 0.8357 / 0.8683 | **464.3 / 226.9** |
| six-week share | 0.8378 / 0.8479 | 463.2 / 232.4 |
| flat Sunday (6/7) | 0.8571 / 0.8571 | 452.7 / 229.8 |

| ρ (per week) | | cohort | on time | +1 | +2 | +3 | +4 | after +4 |
|---|---|---|---|---|---|---|---|---|
| **−0.070 (model's own tilt — central)** | cases | **412** | 43 | 172 | 101 | 45 | 21 | 25 |
| | deaths | **213** | 85 | 75 | 18 | 9 | 5 | 15 |
| −0.048 cases / −0.092 deaths (metric-specific) | cases | 430 | 45 | 179 | 106 | 47 | 21 | 27 |
| | deaths | 207 | 82 | 73 | 17 | 9 | 5 | 15 |
| 0 (flat) | cases | 470 | 49 | 196 | 115 | 51 | 23 | 29 |
| | deaths | 233 | 93 | 82 | 19 | 10 | 6 | 16 |

On the central row, about **172 + 101 + 45 + 21 = 339 cases** and **75 + 18 + 9 + 5 = 107 deaths**
of the week-45 cohort are expected to arrive as late reports over the four weeks to 2026-12-06,
with about **25 cases** and **15 deaths** arriving later still. **The CSV fractions do not depend on
`ρ`, on the completion rule, or on any number in this section.**

**Two cross-checks against directly measured quantities.**
- The **6.7** confirmed community deaths estimated to be sitting in the postponed-burial queue on
  4 November (§3.7a) are **6.3 %** of the 107 late deaths the model expects over +1…+4 — consistent
  with the model putting **70 %** of the deaths' late mass at +1, since the queue is only ~0.35 d
  deep on a service rate of ~126 bodies/day and the rest of the late mass is attribution, not
  queueing. The queue's share of the late mass fell with the queue itself (9.0 % a week ago).
- The investigation backlog on the table reading of 6 November — **262** uninvestigated validated
  suspects at that day's confirmation yield of 76/506 = **15.0 %** — implies about **39** deferred
  confirmations on that one day, **11.6 %** of the 339 late cases expected over +1…+4. That is the
  right order for a single bad day inside a delay dominated by the onset→specimen interval, and it
  is why item 2 of §5.4 charges the investigation signal +0.012 rather than treating the 26.9 %
  figure as the week's deferral rate.

---

## 8. Comparison with the 2026-11-03 vintage, and what changed

### 8.1 What the series has since revealed — six ex-post tests

The deliverable itself **cannot** be scored (§4.2). Six things *are* now observable.

**1. The Ituri harmonisation did not come back — the biggest call of the previous vintage is
partly walked back.** The previous note raised `q_deaths` 0.180 → 0.215 and `H_deaths`' >+4 mass
0.28 → 0.33 on the strength of a single published-then-withdrawn exercise. Seven days later the
series is still on the pre-harmonisation path and no cohort-week increment approaches the dump
screen (§3.2). *Changed in response:* `q_deaths` → **0.200** with a wider prior, and `H_deaths`'
>+4 mass → **0.36**. Those two nearly cancel in `still_+4` (0.071 → 0.071), which is the honest
result: **the channel looks smaller but slower, not absent**.

**2. Previous uncertainty #7 — whether the testing squeeze was a supply fall or a demand fall — is
answered by its reversal.** Throughput recovered (+2.1 % like-for-like) while positivity fell
(−0.69 pt). A one-week squeeze that unwinds with yield falling looks like supply noise, not a
regime shift. *Changed in response:* `regime_log_mean` +0.030 → **+0.020**, with the whole value now
published as a named scorecard.

**3. Previous uncertainty #6 — that both composition shares rested on a Sunday correction estimated
from n = 2 — is answered, and the correction was wrong on one of the two shares.** On the matched
Tue→Sat window the W44 bias is **−0.0008** for `w_pm` (not the +0.0140 the previous vintage
inferred from W43) and **−0.0371** for `w_cte` (consistent in sign with both earlier readings).
*Changed in response:* `w_pm` cut 0.340 → **0.312** — the single largest contributor to the case
headline's fall — and `w_cte` held at **0.354** on the now-matched correction.

**4. Previous uncertainty #5 — the burial queue versus the refusal tail — separated cleanly this
week.** The queue halved (0.556 → 0.227–0.347 d) while Tshopo's and Bas-Uélé's channels stayed
shut and Ituri's swab failures rose. *Changed in response:* `death_to_pm_result_median` cut to
**U(1.85, 4.60)** while its sd-log was left at last week's widened value.

**5. §7's completion rule was tested and over-shot on both metrics** (+7.0 % cases, +9.1 % deaths)
because W44's Sunday was unusually light. *Changed in response:* the rule is kept as central but the
six-week alternative, which would have been better on both, is published beside it and the realised
share series is tabulated.

**6. The processed series gained a value and lost none.** The 2026-10-30 death cell, blank at the
previous vintage, now carries the pre-harmonisation 5 058 and the increments close exactly; every
previously quoted data day is unchanged (§1.1). *Changed in response:* nothing in the model; the
`rows_with_one_metric_missing` caveat is retired.

### 8.2 Architecture check

Running this vintage's model with **every** judgement call — including the cut — reset to its
2026-11-03 value (`_sensitivity.py`, scenario `ALL_as_prev`, 120 000 draws) returns cases
`unreported_this_week` **0.903** / `still_+4` **0.066** and deaths **0.620** / **0.071**, against
that vintage's published **0.902 / 0.066** and **0.620 / 0.071**. Reproduced to Monte-Carlo noise
(≤ 0.001). The machine is unchanged — including the NumPy replacements for SciPy's normal CDF and
incomplete gamma, separately checked against closed-form values in `_check.py` — so the entire
movement in this week's numbers is attributable to the named parameter updates of §5.4.

### 8.3 Side by side, and what moved

| | lag 0 | +1 | +2 | +3 | +4 | >+4 | ⇒ `unreported_this_week` | ⇒ `still_+4` |
|---|---|---|---|---|---|---|---|---|
| cases, 2026-11-03 published (`cut_0` = 5) | 0.098 | 0.407 | 0.250 | 0.114 | 0.053 | 0.066 | 0.902 | 0.066 |
| **cases, this vintage (`cut_0` = 5)** | **0.104** | 0.417 | 0.246 | 0.109 | 0.050 | **0.062** | **0.896** | **0.062** |
| cases, this vintage at `cut_0` = 6 | — | — | — | — | — | — | 0.847 | 0.059 |
| deaths, 2026-11-03 published (`cut_0` = 5) | 0.380 | 0.355 | 0.091 | 0.049 | 0.028 | 0.071 | 0.620 | 0.071 |
| **deaths, this vintage (`cut_0` = 5)** | **0.399** | 0.352 | 0.083 | 0.044 | 0.026 | **0.071** | **0.601** | **0.071** |
| deaths, this vintage at `cut_0` = 6 | — | — | — | — | — | — | 0.505 | 0.070 |

**The cut did not move, so nothing here is a convention artefact.** Decomposing with the
`*_as_prev` scenarios of §9:

- **cases −0.006**: `w_pm` **−0.004**, regime **−0.001**, tilt **−0.001**, `q` ≈ 0. Sum −0.006.
- **deaths −0.019**: `death_to_pm` **−0.009**, `q_deaths` **−0.008**, tilt **−0.003**, regime
  **−0.002**, `w_cte` **+0.001**. Sum −0.021, the rest Monte-Carlo noise.
- **deaths `still_+4` 0.000**: `q_deaths` **−0.005**, `H_deaths` **+0.006**. They cancel.

Across the five previous vintages `still_+4` ran 0.053 → 0.049 → 0.048 → 0.058 → 0.066 for cases
and 0.039 → 0.040 → 0.039 → 0.048 → 0.071 for deaths. This is the first vintage in that series in
which **neither** residual rose, and the deaths' residual still exceeds the cases'.

---

## 9. Sensitivity (`_sensitivity.json`, 120 000 draws per scenario)

Medians of `unreported_this_week` / `still_+4`:

| scenario | cases | deaths |
|---|---|---|
| **base (`cut_0` = 5, both readings agree)** | **0.896 / 0.062** | **0.601 / 0.071** |
| `cut0_6` — the spec-literal "end of Sunday" reading | 0.847 / 0.059 | 0.505 / 0.070 |
| `cut0_4` — a notional day less | 0.936 / 0.066 | 0.694 / 0.071 |
| `fast_cases` — onset→specimen anchor 25 % lower | 0.869 / 0.055 | — |
| `slow_cases` — onset→specimen anchor 25 % higher | 0.917 / 0.072 | — |
| `slow_aggregation` — specimen→count median raised to U(0.80, 2.40) | 0.911 / 0.063 | — |
| `no_batch` — batch channel off (q = 0) | 0.877 / 0.037 | 0.498 / 0.006 |
| `big_batch` — batch channel roughly doubled | 0.915 / 0.085 | 0.703 / 0.140 |
| `q_deaths_at_harmonisation_rate` — `q_deaths` set literally to the Ituri 8.4 % | — | 0.542 / 0.032 |
| `q_deaths_at_who_upper_anchor` — `q_deaths` at the WHO 37.0 % reconciliation rate | — | 0.688 / 0.129 |
| `flat_growth` — no occurrence tilt | 0.898 / 0.062 | 0.606 / 0.071 |
| `tilt_cases_only` — tilt at the cases' own reading | 0.896 / 0.062 | 0.603 / 0.071 |
| `tilt_deaths_only` — tilt at the deaths' own reading | 0.895 / 0.062 | 0.600 / 0.071 |
| `regime_as_prev` — regime back at +3 % | 0.897 / 0.063 | 0.603 / 0.071 |
| `w_pm_as_prev` — post-mortem share back at 0.340 | 0.900 / 0.063 | — |
| `w_cte_as_prev` — intra-CTE share back at 0.358 | — | 0.600 / 0.071 |
| `q_as_prev` — q back at 0.155 / 0.215 | 0.896 / 0.063 | 0.609 / 0.076 |
| `H_as_prev` — batch timing back at last week's | 0.896 / 0.062 | 0.601 / 0.065 |
| `death_pm_as_prev` — burial channel back at U(1.95, 4.90) | — | 0.610 / 0.072 |
| `tilt_as_prev` — tilt back at −0.005/day | 0.897 / 0.062 | 0.604 / 0.071 |
| `ALL_as_prev` — every parameter *and the cut* at its 2026-11-03 value | 0.903 / 0.066 | 0.620 / 0.071 |
| **`ebengo_shape`** — case routine delay replaced by Gamma(5.335, 0.620) | **0.952 / 0.026** | — |

*(A dash means the scenario does not act on that metric; `ebengo_shape` bypasses the regime factor
and so produces no death row.)*

The **cut convention** remains the largest single lever (−4.9 / +4.0 points for cases, −9.6 / +9.3
for deaths) — but it is not a judgement call this week, because both defensible readings land on
the same data day and only the spec-literal reading differs (§2.3). The **delay shape**
(`ebengo_shape`) is the second largest for cases and a genuine open question. The **batch channel**
still dominates the death tail: switching it off drives the death `still_+4` to **0.006**, doubling
it to **0.140** — the clearest possible statement that the death residual at +2…+4 and beyond is
*attribution and a burial queue*, not laboratory confirmation. The two literal readings of the
channel's size bracket the death headline at **0.542** (the Ituri 8.4 %) and **0.688** (the WHO
37.0 %); the chosen 0.200 sits between them, nearer the lower.

---

## 10. Self-check

`/usr/bin/python3.13 -I reasoning/code/2026-11-10_future-underreporting-full_check.py` →
**1 750 checks, PASSED (0 failures)**.

- header matches exactly
  `forecast_date,anchor_date,current_week_ending,country,metric,quantity,horizon,horizon_week_ending,lo90,lo80,lo70,lo60,lo50,lo40,lo30,lo20,lo10,median,hi10,hi20,hi30,hi40,hi50,hi60,hi70,hi80,hi90`
- **18 rows**, 9 per metric (1 + 4 + 4); exactly the required set of (metric, quantity, horizon)
  keys, no duplicates; **row ordering identical to `forecasts/future_underreporting/2026-11-03_full.csv`**
  (asserted by reading that file)
- `forecast_date` 2026-11-10, `anchor_date` **2026-11-07** and `current_week_ending` **2026-11-08**,
  the latter two **recomputed independently** from `DRC_numerical_data_daily.csv`; `country` = DRC
  on every row
- anchor values recomputed independently from the processed CSV: **10 920 / 5 323**
- `horizon` = `0` only for `unreported_this_week` and `+1`…`+4` otherwise; `horizon_week_ending` =
  `current_week_ending + 7k` on every row (2026-11-08, 11-15, 11-22, 11-29, 12-06), and
  `days_from_anchor` = 8 / 15 / 22 / 29 at +1…+4 as the pipeline frame specifies
- every value in **[0, 1]** and written to **3 decimal places**
- ordering `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90` on all 18 rows
- coherence identities hold **exactly on every Monte-Carlo draw** (asserted at `atol = 1e-9`, on
  fresh draws inside the check) and within **0.025** on the medians; the check prints each residual
- `still_unreported` non-increasing in *k* and ≤ `unreported_this_week` at **all 19** quantile
  levels for both metrics
- both published medians are ≥ the structural floor of **0.1386** implied by the unpublished
  cohort Sunday
- frame reconciles with the in-repo series: cohort Mon→Sat totals **388 / 197**; previous week
  like-for-like **407 / 216**; complete W44 **472 / 239** and W43 **508**; the 2026-11-02 row and
  SitRep are both absent and the Monday recovers as **74 / 38** from the two-day increment
  **136 / 72**; the death split closes 5/5; the laboratory identity holds on 11-04 and 11-05 and the
  only break is a −1 on 11-06 reversing to +1 on 11-07; no backlog-dump exceedance on either metric;
  `cut_0`'s data day is the anchor **and** its SitRep was published on or before
  `current_week_ending`; publication lag is 1 day on 45 of 46 reports with the single 2026-10-11
  exception; no `prior_forecasts/` mount exists
- series integrity: monotone in cases throughout; 2026-10-31, 2026-10-24, 2026-10-18 and
  2026-10-11 all unrestated; 2026-10-30 deaths **5 058** with increments 32 and 45; SitRep N°169's
  stated 5 372 recorded and **not** re-applied in the cohort week
- composition: complete-W44 `w_pm` 0.3305 / `w_cte` 0.3515, cohort-week 0.3089 / 0.3899; all three
  measured `w_cte` partial-week corrections negative; the matched Tue→Sat `w_cte` correction
  −0.0371 and the matched `w_pm` correction within ±0.005 of zero
- testing: like-for-like throughput up and positivity down
- the regime **scorecard sums exactly to `regime_log_mean`**
- the NumPy replacements for SciPy are checked against closed-form values: the normal CDF at six
  points to 1e-10, and the regularised lower incomplete gamma against `1 − e^{−x}` (a = 1) and
  `erf(√x)` (a = ½) at four points to 2e-9
- the **hand-check** reproduces all ten `p_k` from the tabulated delay CDF by a different numerical
  route, within **0.0093**
- the architecture check reproduces the 2026-11-03 published medians within 0.006
- calibration: the living channel's onset→specimen median lies inside the NEJM 95 % CrI, and the
  case marginal delay median lies within 1 day of this outbreak's own onset→report measurement and
  inside the external DRC-EVD range
- every parameter in the diagnostics carries a justification string **and** its 2026-11-03 value
- every current-outbreak figure traces to `data/processed/DRC_numerical_data_daily.csv`,
  `data/processed/DRC_numerical_data_daily_metadata.json`,
  `data/spread-summaries/spread_summary.json`, `data/context-summaries/context_summary.json`,
  `data/npi-summaries/npi_summary.json` or `data/pharma-summaries/pharma_summary.json`; every web
  input carries a URL and a date in §1.2

---

## 11. Main uncertainties, ranked

1. **How much of the week-45 death cohort will arrive only through a reconciliation exercise, and
   when.** The one measured exercise (+314 deaths across 97 % of Ituri's health zones) was
   withdrawn and has delivered nothing in seven days. `q_deaths` was trimmed to 0.200 and its mass
   pushed further out, but §5.5e still shows that one such exercise, scaled nationally, is of the
   same order as everything the model's whole >+4 death backfill would have accumulated to date.
   If exercises of that size recur, `big_batch` (`still_+4` = **0.140**) is nearer the truth; if
   the withdrawal means the figures were simply wrong, `q_deaths_at_harmonisation_rate`
   (`still_+4` = 0.032) is. This remains the widest live uncertainty and is why the death
   `still_+4` band runs 0.024–0.164.
2. **The delay shape, not just its level** (§5.5b, §9). The model's median now matches this
   outbreak's own direct onset→report measurement to **0.06 d**, but its body is slower and its
   tail fatter. Taken literally that gamma gives `unreported_this_week` **0.952** and `still_+4`
   **0.026** — simultaneously a *higher* headline and a *faster* backfill.
3. **The delay PMF is constructed, not fitted** (§4.1), and cannot be validated against realised
   backfill from this repository, now or later (§4.2).
4. **The investigation evidence contradicts itself on the cut-adjacent day** (§3.5, §4.3). On
   6 November the narrative and the table of the same report give 0 % and 51.8 % deferral of that
   day's validated suspects. The regime scorecard splits the difference; if the table is right and
   persists, the case headline is understated by roughly the size of the `regime_as_prev` move or
   more.
5. **The two stopped provincial channels may be a stoppage or a deferral.** Tshopo swabbed one body
   on 5 November against seven refused on 3 November; Bafwasende's response is suspended outright.
   Whether those deaths become very late confirmed deaths (this deliverable) or never-reported ones
   (the separate under-reporting task) is not determinable from the repository, and the split
   materially affects the `still_+4` denominator.
6. **`w_pm` is now on a three-week downtrend and the model follows it only part way.** 0.3552 →
   0.3305 → 0.3089; `w_pm_mean` is set at 0.312. If the trend continues the case headline is a
   little too high; if it was a five-day artefact, `w_pm_as_prev` (0.900) is nearer.
7. **The burial-queue improvement rests on three days.** No safe-burial line for 6 or 7 November is
   in the corpus (§4.7), and the two measured depths (0.227 d, 0.347 d) differ by half. If the
   queue rebuilt over the weekend, `death_pm_as_prev` (0.610) is nearer than the base case.
8. **The 2026-11-02 gap's nature is unresolved** (§4.6). It is charged +0.006 in the regime
   scorecard as a publication outage; under the corpus-gap reading that is an over-charge. The
   whole regime factor is worth only ~0.001–0.002 on either headline, so this does not move the
   deliverable, but it does mean the scorecard's total is softer than its arithmetic looks.
9. **The occurrence tilt is still a compromise between two metrics** 0.0063/day apart (§3.1). Its
   effect on the CSV is 0.003 or less (`tilt_cases_only` / `tilt_deaths_only` in §9), but it drives
   §7's deflator, which is why §7 shows three growth scenarios spanning cohorts of 412–470 cases
   and 207–233 deaths.
10. **Sub-national heterogeneity is averaged away** across eight provinces, 67 health zones and a
    national series dominated by Ituri at ~69.7 % of cumulative cases.
11. **A data-quality note that does not affect this forecast.** The narrative cumulative at
    2026-11-06 (10 879) is one above the series (10 878), and the discrepancy reverses at the
    anchor. Every fraction in the CSV is computed from the delay distribution and the cut, never
    from a count, so this touches only §7's context numbers. The GitHub mirror lags the INSP
    fallback by one day (latest 2026-11-06) and the two agree where they overlap.
