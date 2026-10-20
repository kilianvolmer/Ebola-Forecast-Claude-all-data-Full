# Reporting-delay / backfill nowcast — most recent reporting week
## 2026 Bundibugyo virus disease outbreak, Democratic Republic of the Congo

| | |
|---|---|
| **forecast_date** | **2026-10-20** (Tuesday) |
| **information cutoff** | 2026-10-20T00:00:00Z |
| **current_week_ending** | **2026-10-18** (Sunday) — ISO week **2026-W42**, Mon 2026-10-12 → Sun 2026-10-18 |
| **anchor_date** | **2026-10-18** — INSP SitRep **N°157**, cumulative **9,552** confirmed cases / **4,602** confirmed deaths |
| **country** | DRC only |
| **output** | `forecasts/future_underreporting/2026-10-20_full.csv` — 18 rows (2 metrics × (1 + 4 + 4)) |

> **Read horizon 0 with care this week.** `anchor_date` **equals** `current_week_ending` for the
> first time since the 2026-09-01 vintage: all seven report-days of the cohort week are in the
> repository, so **`cut_0 = 6`** against `cut_0 = 5` in the vintages of 09-08 … 10-13. Horizon 0 is
> therefore **not** directly comparable with last week's headline. On the previous vintages'
> publication-based convention (`cut_0 = 5`) this week's numbers would be **0.892** for cases and
> **0.567** for deaths — i.e. essentially unchanged from 2026-10-13's 0.894 / 0.572. `still_+4` is
> invariant to the convention and is the number to compare across vintages (§8, §9).

> **What this is.** For the cohort of DRC cases whose **symptom onset** (and deaths whose **date of
> death**) falls inside ISO week 42 **and that will eventually be reported as confirmed**, this note
> estimates the fraction **not** yet in the national totals as of the end of that week
> (`unreported_this_week`, horizon 0), the **incremental** fraction arriving as late reports in each
> of the next four reporting weeks (`late_report_fraction`, +1…+4), and the **cumulative** fraction
> still missing at the end of each of those weeks (`still_unreported_fraction`).
>
> **Denominator.** Every fraction is of the **eventually-reported** week-42 cohort. Occurrences that
> are **never** reported are excluded; they are the subject of the separate permanent
> under-reporting task (`forecasts/underreporting/`). So `still_unreported_fraction` at **+4** is the
> share of *recoverable* reports still in flight after four weeks — **very late reports, not
> never-reported ones** — and must **not** be read as a permanent undercount.
>
> **What this is not.** Not a four-week count forecast. The counts in §7 are context only.

---

## 1. Sources

### 1.1 In-repo — every current-outbreak figure in this note traces to one of these

| File | What was used | Coverage used |
|---|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | national cumulative confirmed cases / deaths by INSP SitRep **data day**; every weekly total and every daily increment in §3 | 2026-05-14 → **2026-10-18** (9,552 / 4,602) |
| `data/processed/DRC_numerical_data_daily_metadata.json` | anchor provenance: `insp_fallback` records SitRep **N°157** for data day **2026-10-18**, values 9,552 / 4,602, post `https://insp.cd/sitrep-n157-mve-bdbv-18-10-2026/`, PDF `SitRep_MVEBDB_157_18_10_2026.pdf`. The GitHub mirror (`INRB-UMIE/BDBV2026-Data`) runs only to **2026-10-16** (9,415); 10-17 and 10-18 come from the INSP fallback | — |
| `data/spread-summaries/spread_summary.json` | per-SitRep **national daily line** for N°150–N°157 (data days 2026-10-11 → 2026-10-18): new confirmations, community post-mortem deaths, intra-treatment-centre deaths, stated day totals and stated cumulative totals; `report_history` (publication lag, 28 consecutive SitReps); the WHO AFRO weekly external situation report 21 line; country record DRC `active`, last confirmed case **2026-10-18** | INSP to **2026-10-18** |
| `data/context-summaries/context_summary.json` | 37 `surveillance_data_quality` records: national samples analysed and positivity by data day, the national alert table (notified / verified / validated / investigated), contact-follow-up completeness, province-level reporting outages, point-of-entry completeness, the Ituri "deaths to be allocated" backlog; plus `health_system`, `security_access`, `community_behavior` for the cohort week; and the WHO anchors (onset→death median 8 d on 1,052 deaths; the 26 July reconciliation split; the 26 active laboratories / >4,700 samples per day capacity) | INSP to **2026-10-18** |
| `data/npi-summaries/npi_summary.json` | Ituri, North Kivu, Haut-Uélé, Tshopo and Bas-Uélé safe-burial alerts, burials carried out, bodies swabbed and **bodies carried over to the following day**, for every cohort-week day | to 2026-10-18 |
| `data/pharma-summaries/pharma_summary.json` | screened for backlog / turnaround / retrospective language; it is also the file that states the publication convention in words ("INSP reported for **18 October 2026** (reported **19 October 2026**)"). One cohort-week hit used qualitatively: INSP for 16 October reports that Ituri's vaccination data of the day were **not transmitted** | to 2026-10-18 |
| `data/web_research/flexible_summary.json` | the delay anchors (record 264 Ebengo *et al.*; record 253 IDM; record 195 Nyman; record 144 Nash *et al.*), all unchanged from the previous vintage; `date_accessed` maxima **2026-10-20** | to 2026-10-20 |
| `data/web_research/other_findings_summary.json` | the North Kivu province-wide **"Stop Ebola" day of Monday 19 October 2026** (Radio Okapi and Radio Moto, both 19 Oct 2026, French; ACP 19 Oct) — the one piece of forward-looking reporting-environment evidence published before the cutoff that bears on reporting week +1 | to 2026-10-19 |
| `data/web_research/{acceptance,effectiveness}_summary.json`, `screened_sources.json`, `flexible_screened_sources.json` | screened; refreshed this round (`date_accessed` maxima 2026-10-20). No further reporting-delay content beyond the above | to 2026-10-20 |
| `data/raw/bdbv2026_mobility_data/` + `data/processed/README_bdbv2026_mobility_data.md` | manifest `checked_at` **2026-07-27T00:18:32Z**, unchanged; the newest component predates the cohort week by **11 weeks** | — |
| `forecasts/future_underreporting/2026-10-13_full.csv`, `reasoning/2026-10-13_future-underreporting-full.md` (and the 09-22 / 09-29 / 10-06 / 09-01 vintages) | the previous vintages, used as a **prior** and as an **ex-post test** (§8), not copied. **No `prior_forecasts/` mount is present** (checked: neither `./prior_forecasts` nor `/home/user/prior_forecasts` exists), so the in-repo copies were used | — |

**Re-sync note.** The repository was re-synced before this round, so the series and all
`data/*-summaries/` and `data/web_research` files were re-read from scratch. The overlapping part of
the series is **unchanged**: the 2026-10-13 vintage's anchor (2026-10-10 = 8,978 / 4,336) and the
day before it (2026-10-09 = 8,914 / 4,315) are byte-identical in the re-synced file, so no past data
day has been restated and the previous vintage's arithmetic still stands on the current data.

**Mobility note.** The mirror carries **no cohort-week reporting signal** and contributes nothing
quantitative here. Its only bearing is structural: the corridors it maps are the same peripheral
areas where INSP reports the weakest upward data flow — a qualitative argument for a fat right tail,
not a model input.

### 1.2 Web — methods, delay anchors and forecast context (no current-outbreak counts taken from here)

- **Ebengo DM, Akilimali P, Mbala-Kingebeni P, et al.** *Early epidemiological and spatial
  assessment of the Bundibugyo Ebola virus outbreak 2026.* Epidemiological.org, posted 2026-06-12.
  <https://www.epidemiological.org/t/early-epidemiological-and-spatial-assessment-of-the-bundibugyo-ebola-virus-outbreak-2026/15>
  (held in-repo in `flexible_summary.json`, `date_accessed` 2026-10-20; fetched and verified at the
  2026-10-13 vintage). **The only direct onset-to-REPORT measurement for this outbreak.**
  Onset→sample **Weibull(shape 1.157, scale 4.859), mean 4.6 d, n = 249**; onset→first result
  **Gamma(shape 5.335, rate 0.620), mean 8.6 d, n = 313**, both on onsets 5–25 May 2026; 56.8% of
  patients tested within 3 days of onset; 34% of results returned within 7 days of sampling; the
  onset→sample delay fell from about 20 days in late April to 5–10 days from May onward. *Only these
  population-level surveillance-delay statistics were taken; no laboratory, diagnostic or clinical
  content was read, extracted or used.*
- **NEJM correspondence, *Clinical Characteristics of Patients Infected with Bundibugyo Virus, DRC
  2026*** — <https://www.nejm.org/doi/full/10.1056/NEJMc2608070> (verified at the 2026-10-06
  vintage; the full text returns HTTP 403 and the statistic was verified then from the indexed
  abstract text, and is carried forward unchanged). Among **129** patients who tested positive and
  had both dates recorded, the delay from **symptom onset to sample collection** had **mean 7.4 d
  (95% CrI 5.3–13.5)** and **median 4.8 d (95% CrI 3.5–7.8)**. *Only this population-level
  surveillance-delay statistic was taken.*
- **Akhmetzhanov AR, Lee H, Jung S, Kayano T, Yuan B, Nishiura H.** *Analyzing and forecasting the
  Ebola incidence in North Kivu, the Democratic Republic of the Congo from 2018–19 in real time.*
  Epidemics 2019;27:123–131. DOI 10.1016/j.epidem.2019.05.002 (verified 2026-10-13, carried
  forward). Mean reporting delay **11.6 d (95% CI 11.3–11.9)**, time-varying.
- **Tariq A, Roosa K, Mizumoto K, Chowell G.** *Assessing reporting delays and the effective
  reproduction number: the Ebola epidemic in DRC, May 2018–January 2019.* Epidemics
  2019;26:128–133. DOI 10.1016/j.epidem.2019.01.003 (citation confirmed 2026-10-13; the figures —
  mean reporting delay falling from **17.4 weeks (95% CI 13–24.1)** in May 2018 to **1.7 weeks (95%
  CI 1.6–1.9) ≈ 11.9 d** over the last four epidemic weeks — are carried from that verification and
  are plausibility context, not model parameters).
- **epiforecasts, *BVDOutbreakSize*** — <https://epiforecasts.io/BVDOutbreakSize/stable/>
  (**fetched 2026-10-20**: the stable page still states **"Data as of: 27 September 2026", last
  updated 1 October 2026**, i.e. it has **not** been rebuilt in three weeks and carries no week-41
  or week-42 information). A live joint Bayesian renewal model for this outbreak that jointly
  estimates the ascertainment of each surveillance stream and accounts for time-varying
  ascertainment and reporting delays; its only named delay prior is an onset-to-death gamma from a
  reanalysis of the 2012 Isiro line list, whose implied onset-to-report mean near **4 d** remains the
  fast external anchor.
- **Nash RK, Bhatia S, Morgenstern C, et al.** *Ebola virus disease mathematical models and
  epidemiological parameters: a systematic review.* Lancet Infect Dis, 7 August 2024 (in-repo
  `flexible_summary.json` record 144). Pooled symptom-onset-to-death **9.3 d (95% CI 8.5–10.1)**,
  with the authors' own caveat that most included studies concern Zaire ebolavirus.
- **A targeted search for an independent nowcast or right-truncation analysis of this outbreak
  covering October 2026 returned none** (WebSearch, 2026-10-20). The closest public material is
  outbreak situation reporting and a preprint of conditional six-month projections that does not
  address reporting delay. No current-outbreak counts were taken from any search result.
- **Method references.** McGough SF, Johansson MA, Lipsitch M, Menzies NA, *Nowcasting by Bayesian
  Smoothing*, PLOS Comput Biol 2020;16(4):e1007735, <https://doi.org/10.1371/journal.pcbi.1007735>
  (occurrence-intensity × delay-PMF decomposition; delay-0 completeness across its case studies runs
  from ~4% to >80%). Höhle M, an der Heiden M, *Bayesian nowcasting during the STEC O104:H4
  outbreak*, Biometrics 2014;70(4):993–1002, <https://doi.org/10.1111/biom.12194> (treating `p_k` as
  a right-truncated delay CDF rather than an empirical completion ratio). van de Kassteele J,
  Eilers PHC, Wallinga J, *Nowcasting … constrained P-spline smoothing*, Epidemiology
  2019;30(5):737–745, <https://doi.org/10.1097/EDE.0000000000001050> (unimodal-in-delay,
  near-zero-at-a-maximum-delay shape constraints — satisfied by construction by the lognormal
  components). Park SW, Akhmetzhanov AR, Charniga K, et al., *Best practices for estimating and
  reporting epidemiological delay distributions*, <https://arxiv.org/pdf/2405.08841> (the +0.5-day
  double-interval-censoring continuity correction; and the rule that the growth tilt is applied to
  the occurrence-day weights only). All accessed 2026-10-20 or earlier in this pipeline.

**No remembered or invented delay distribution is used.** Every delay parameter in §5 is either
computed from an in-repo file or pinned to a citation above, and each is a named entry of `PARAMS`
in the model script carrying its own justification string **and its 2026-10-13 value**.

### 1.3 Scripts written for this vintage

| Path | Role |
|---|---|
| `reasoning/code/2026-10-20_future-underreporting-full_frame.py` | builds the frame from the in-repo sources only; parses the per-SitRep national daily split, national samples/positives, the national alert table, the safe-burial queue; runs the laboratory-identity check, the narrative-vs-series reconciliation, the backlog-dump screen and the day-of-week screen |
| `reasoning/code/2026-10-20_future-underreporting-full_frame.json` | its output — **every observed number quoted below** |
| `reasoning/code/2026-10-20_future-underreporting-full_model.py` | 400,000-draw Monte-Carlo nowcast; **writes the CSV**; every judgement call is a named entry of `PARAMS` carrying its 2026-10-13 value |
| `reasoning/code/2026-10-20_future-underreporting-full_diagnostics.json` | `p_k`, the conditional weekly delay PMF, marginal delay CDFs, both calibration checks, the median identity residuals, and the parameter dictionary with justifications |
| `reasoning/code/2026-10-20_future-underreporting-full_sensitivity.py` / `.json` | fifteen scenario re-runs (§9), including the architecture check, the `cut0_5` vintage-comparable run and the `ebengo_shape` bound |
| `reasoning/code/2026-10-20_future-underreporting-full_implied_counts.py` / `.json` | implied late case/death counts (§7, context only) |
| `reasoning/code/2026-10-20_future-underreporting-full_check.py` | self-check, **1,046 assertions** (§10) |

Reproduce with (`/usr/bin/python3` is 3.13.16 on this image, with NumPy 2.5.3 / SciPy 1.18.1):

```
/usr/bin/python3 -I reasoning/code/2026-10-20_future-underreporting-full_frame.py
/usr/bin/python3 -I reasoning/code/2026-10-20_future-underreporting-full_model.py
/usr/bin/python3 -I reasoning/code/2026-10-20_future-underreporting-full_sensitivity.py
/usr/bin/python3 -I reasoning/code/2026-10-20_future-underreporting-full_implied_counts.py
/usr/bin/python3 -I reasoning/code/2026-10-20_future-underreporting-full_check.py
```

---

## 2. Frame

### 2.1 Country

**DRC only.** `spread_summary.json` country record: status `active`, last confirmed case
**2026-10-18**; cases notified during the cohort week from Ituri, North Kivu, Haut-Uélé, Tshopo and
**Nord-Ubangi**, which became the **eighth affected province** on 16 October through its Wapinda
health zone, re-basing the national count to **66 of 178 affected health zones (37.1%)**. Uganda
(outbreak declared over), France, Germany and Kenya do not enter this deliverable; other countries
enter only through the separate spillover forecast.

### 2.2 Week and anchor

`current_week_ending` = the latest Sunday on or before `forecast_date` 2026-10-20 = **2026-10-18**
(ISO week 2026-W42, Mon 2026-10-12 → Sun 2026-10-18). `anchor_date` = the latest date on or before
the cutoff on which the DRC series reports either cumulative confirmed cases or deaths =
**2026-10-18** (the last row of the series), anchoring **9,552 / 4,602**. The metadata's
`insp_fallback` block records exactly those values for SitRep **N°157**, data day 2026-10-18.

**The anchor now coincides with the week's end.** Every vintage from 09-08 to 10-13 had an anchor
one or two days short of `current_week_ending`; this week it is the Sunday itself, so the cohort
**report** week is complete. The processed CSV has a row for **all seven** cohort days, with no
blank cumulative columns (contrast the 10-07 / 10-08 blanks and the missing 10-03 row that the two
previous vintages had to reconstruct).

**Narrative-vs-series reconciliation, 7 of 7 days.** The per-SitRep daily lines close exactly
against the series on every cohort day for deaths (`frame.cohort_week_daily`,
`deaths_narrative_equals_series` true 7/7) and on six of seven for cases; the one case discrepancy
is **1 unit** and is inherited from SitRep N°150 (data day 2026-10-11), whose headline reads 9,065
while "the report's narrative and health-zone table give 9,066" — the series carries 9,066.

### 2.3 Cut convention — **`cut_0 = 6`**, and why it matters more than anything else this week

Horizon 0 is measured **as of the anchor**, the convention used in every vintage of this note. With
the anchor on the Sunday,

```
cut_k = 6 + 7k  days after Monday 2026-10-12
cut_0 =  6  ->  data day Sun 2026-10-18 = current_week_ending = the anchor
cut_1 = 13  ->  data day Sun 2026-10-25
cut_2 = 20  ->  data day Sun 2026-11-01
cut_3 = 27  ->  data day Sun 2026-11-08
cut_4 = 34  ->  data day Sun 2026-11-15
```

and `horizon_week_ending` at +k equals `current_week_ending + 7k` = 2026-10-25 / 11-01 / 11-08 /
11-15, matching the pipeline's horizon dates. The model refuses to run unless the frame confirms
both `cut0_data_day_is_anchor` and `cut0_data_day_is_current_week_ending` (both `true`).

**The one in-repo precedent is the 2026-09-01 vintage**, which faced exactly this configuration
(anchor 2026-08-30 = `current_week_ending`, published 31 August) and likewise set `cut_0 = 6`,
flagging that horizon 0 was not comparable with the `cut_0 = 5` vintages and publishing the `cut_0 =
5` counterfactual. This note does the same.

**The alternative reading, and the number for it.** INSP publishes the SitRep for data day *D* on
*D+1*: the lag is 1 day on **26 of 28** SitReps for data days 2026-09-20 → 2026-10-18
(`frame.insp_publication_lag`); the two 2-day rows are the known N°141 filename quirk and **data day
Sunday 2026-10-11, published Tuesday 2026-10-13** — a Sunday report that skipped the Monday. So the
last SitRep *published on or before* Sunday 2026-10-18 carries data day **Sat 2026-10-17**, i.e.
`cut_0 = 5`. A reader who prefers "published by `current_week_ending`" should use the `cut0_5`
scenario: **cases 0.892, deaths 0.567** (§9). That is also the number directly comparable with the
2026-10-13 headline of 0.894 / 0.572 — i.e. **on a matched cut, essentially nothing moved**.

I take the anchor-based reading as the more faithful one for this deliverable: an occurrence is
"reported" when it has entered the national cumulative total, which the series dates by **data
day**; the Monday publication is dissemination of the Sunday state. It is also the more robust one,
because it does not depend on whether a particular Sunday report slips — and this corpus shows
Sunday reports *do* slip.

**A complete report week is not a complete occurrence week.** With a case onset-to-publication
median near 8 days, an occurrence on Sunday 18 October still has only **0.5 days** of delay
available at `cut_0`, and one on Monday 12 October has 6.5 (§5.2). With the harmonisation channel
switched off, so that only the routine channel contributes, the model's median reported share at
`cut_0` is **0.184** for cases and **0.647** for deaths (`_sensitivity.json`, `no_batch`) — i.e.
even with every report-day in hand, fewer than one in five of the cohort's eventually-reported cases
could physically be in print.

### 2.4 Horizons

| horizon | horizon_week_ending | meaning |
|---|---|---|
| 0 | 2026-10-18 | already in the national totals as of the week's end |
| +1 | 2026-10-25 | late reports arriving in week 43 |
| +2 | 2026-11-01 | late reports arriving in week 44 |
| +3 | 2026-11-08 | late reports arriving in week 45 |
| +4 | 2026-11-15 | late reports arriving in week 46 |

---

## 3. Evidence

All numbers in this section are reproduced by `_frame.py` into `_frame.json`.

### 3.1 Daily reconstruction of the cohort week (SitReps N°151–N°157)

| data day | SitRep | new cases | community PM deaths | intra-CTE deaths | new deaths | samples analysed | positives | positivity |
|---|---|---|---|---|---|---|---|---|
| 2026-10-11 *(W41 Sun)* | 150 | 88 | 37 | 8 | 45 | 423 | 88 | 20.8% |
| **2026-10-12** Mon | 151 | 79 | 18 | 11 | **29** | 419 | 79 | 18.9% |
| **2026-10-13** Tue | 152 | 68 | 20 | 11 | **31** | 394 | 68 | 17.3% |
| **2026-10-14** Wed | 153 | 65 | 22 | 15 | **37** | 506 | 65 | 12.8% |
| **2026-10-15** Thu | 154 | 71 | 18 | 14 | **32** | 462 | 71 | 15.4% |
| **2026-10-16** Fri | 155 | 67 | 18 | 8 | **26** | 455 | 65 | 14.3% |
| **2026-10-17** Sat | 156 | 40 | 9 | 16 | **25** | 411 | 40 | 9.7% |
| **2026-10-18** Sun | 157 | 97 | 30 | 11 | **41** | 500 | 97 | 19.4% |
| **cohort Mon–Sun total** | | **487** | **135** | **86** | **221** | **3,147** | **485** | **15.41%** |

Reconciliation, all from the series: 486 = 9,552 − 9,066 (the 1-unit gap against the narrative 487
is the N°150 headline/table discrepancy of §2.2) and 221 = 4,602 − 4,381 **exactly**; and the death
split closes **exactly on all seven days** against INSP's own stated day total
(`frame.cohort_week_daily.death_split_closes`, 7/7). Weekly totals from the series
(`frame.weekly_totals_from_series`):

| week ending | 09-13 | 09-20 | 09-27 | 10-04 | 10-11 | **10-18** |
|---|---|---|---|---|---|---|
| cases | 572 | 475 | 383 | 487 | 463 | **486** |
| deaths | 284 | 222 | 192 | 224 | 233 | **221** |

**Three essentially flat weeks**: 487 → 463 → 486 cases (+5.0% on the week) and 224 → 233 → 221
deaths (−5.2%).

### 3.2 A structural finding, re-verified on a fourth week: the case series is a **laboratory-result-date** series

On six of the seven cohort-week days the daily rise in national cumulative confirmed cases **equals**
the number of samples testing positive that same day (`frame.lab_identity_check`):

| data day | 10-12 | 10-13 | 10-14 | 10-15 | 10-16 | 10-17 | 10-18 |
|---|---|---|---|---|---|---|---|
| new confirmed cases | 79 | 68 | 65 | 71 | **67** | 40 | 97 |
| positives that day (INSP) | 79 | 68 | 65 | 71 | **65** | 40 | 97 |

The single non-identical day, **16 October, differs by exactly 2** — the two confirmations of
**Nord-Ubangi**, the newly affected eighth province, which does not appear in the national
positivity line (that line gives Ituri 44, Haut-Uélé 7, North Kivu 14 = 65; the SitRep's provincial
split is Ituri 44, North Kivu 14, Haut-Uélé 7, Nord-Ubangi 2 = 67). The identity therefore holds
everywhere it can be measured, for the fourth consecutive week. Consequences for the delay model,
unchanged:

1. There is **no national aggregation lag** between a positive result and its appearance in the
   cumulative total. The whole occurrence-to-report delay sits **upstream** of the result:
   onset → care-seeking (or death) → alert → validation → investigation → specimen → analysis. It
   does **not** follow that the specimen→result step is zero; that step is what
   `case_specimen_to_count_median` prices.
2. The published series **never revises backwards** — monotone non-decreasing throughout, no past
   data day restated in place (confirmed again on the re-synced file, §1.1). A reporting triangle
   `n_{t,d}` therefore **cannot** be formed from the repository (§4.1).
3. Deaths enter by two channels only — community deaths confirmed by post-mortem swab and deaths
   inside a treatment centre — and the arithmetic closes exactly every day. There is no third,
   slower channel inside the routine series.

### 3.3 Magnitude of right-truncation — at its structural minimum for this series

**Zero report-days of the cohort week are unobserved** (7 of 7 present, `frame.right_truncation`).
No 7-day-equivalent scaling is needed and none is done — which removes the one step that has missed
in each of the last three vintages (§8.1). The remaining truncation is purely the delay-vs-window
truncation of §2.3: even with every report-day in hand, only about **1 case in 6** of the
eventually-reported cohort is in print by the week's end.

### 3.4 Is the week faster or slower? — throughput up, positivity flat, and a **new** case-side queue

| | W41 (Mon–Sun, 7 days) | W42 (Mon–Sun, 7 days) |
|---|---|---|
| samples analysed | 2,916 | **3,147** |
| mean samples/day | 416.6 | **449.6** (**+7.9%**) |
| positives | 463 | 485 |
| confirmations (series) | 463 | **486** (**+5.0%**) |
| pooled positivity | 15.88% | **15.41%** (−3.0% relative) |

For the first time this is a **full seven-day against seven-day** comparison. More tests per day,
marginally lower positivity and slightly more confirmations is a stable-to-improving ascertainment
signature — the same direction as last week, but much smaller in magnitude.

**National alert table, all seven cohort days** (`frame.national_alerts`):

| data day | alerts | verified | % | validated | investigated | **left uninvestigated** |
|---|---|---|---|---|---|---|
| 10-12 | 3,098 | 3,047 | 98.4% | 522 | 496 | **26** |
| 10-13 | 3,140 | 3,080 | 98.1% | 513 | 506 | **7** |
| 10-14 | 4,048 | 3,988 | 98.5% | 612 | 612 | 0 |
| 10-15 | 3,779 | 3,421 | **90.5%** | 545 | 528 | **17** |
| 10-16 | 3,320 | 3,289 | 99.1% | 530 | 513 | **17** |
| 10-17 | 2,659 | 2,651 | 99.7% | 458 | 450 | **8** |
| 10-18 | 3,244 | 3,241 | 99.9% | 474 | 468 | **6** |

Two slow-side findings here are **new this week**:

- **A case-side deferral channel that did not exist a week ago.** Validated suspected cases were
  left **uninvestigated** on six of the seven days, **all of them in Ituri** — 26, 7, 0, 17, 17, 8
  and 6, **81 for the week** (`frame.case_side_deferral`). At the week's own confirmation yield of
  487 confirmations per 3,654 validated suspects (**13.33%**), that is about **10.8 deferred
  confirmations = 2.2% of the 486-case cohort**. This is the case-side analogue of last week's
  burial-queue quantification, and it is the first such quantity on the case side in this series of
  vintages. A week ago INSP recorded *all* validated suspects investigated on every cohort day.
- **Alert verification fell to 90.5% on 15 October** (358 alerts unverified), after six weeks in
  which only one day had fallen below 95%.

**Contact follow-up deteriorated slightly**: 77.6% (12 Oct), 81.8%, 78.0%, 79.2%, 79.1%, 80.0%,
76.9% (18 Oct), against 80.0–83.5% the week before, with Ituri at **69.9%** on 16 and 18 October,
Bunia at **24.9–27.7%**, Nia-Nia 57.1%, and Manguredjipa (North Kivu) at **0.0%** (0 of 215) on
17 October.

**Province-level reporting outages, all INSP, all inside the cohort week:**

- **South Kivu** transmitted no surveillance data at all on **13, 14, 15 and 16 October**;
- **Sud-Ubangi** transmitted no alert data on **12, 16, 17 and 18 October** (all indicators carried
  as "not available");
- **Ituri's community-engagement reporting** covered **10 of its 28 affected health zones
  (35.7–36%)** on every day of the week;
- **Bas-Uélé**: only **19–20 of 41** notification sites are functional points of control (46.3%,
  48.8% from 16 Oct), none of its 11 points of entry reinforced, the national border-hygiene service
  non-operational, points of control lacking water, mobility and connectivity;
- **Tshopo**: point-of-entry/control reporting completeness collapsed to **44.4%** on Sunday
  12 October (ten private river ports of Makiso-Kisangani closed on Sundays), and Bafwasende health
  zone "has not reported for four days" as of 16–18 October;
- **Ituri ring opening** 36.4% (11 Oct) and **18.4%** (13 Oct) of expected rings.

### 3.5 No backlog dump — but a one-day *negative* outlier that reverses the next day

Resolvable single-day increments 2026-08-01 → 2026-10-18 (`frame.backlog_dump_screen`, n = 76):
cases mean **74.90**, sd **16.73** (mean + 2sd = **108.35**, mean − 2sd = **41.44**); deaths mean
**37.78**, sd **10.24** (mean + 2sd = **58.25**). Week 42's increments are **78, 68, 65, 71, 67, 40,
97** cases and **29, 31, 37, 32, 26, 25, 41** deaths — **zero high exceedances** on either metric,
so there is no discrete reconciliation event to net out.

There is one **low** exceedance: **Saturday 17 October, 40 cases**, just below mean − 2sd, followed
by **Sunday 18 October, 97 cases**. The two days together give **137 = 68.5/day**, right at the
weekly mean. The day-of-week screen (`frame.day_of_week_profile_since_2026_09_01`, daily increments
since 1 September) shows **no systematic weekend effect** — Mon 65.5, Tue 62.9, Wed 78.8, Thu 73.8,
Fri 71.0, Sat 73.0, Sun 70.6 — so 17 October is an idiosyncratic one-day dip, not a recurring
pattern, and roughly 25–30 confirmations appear to have moved from the Saturday into the Sunday.
**That matters for `cut_0`**: the last day inside the cut is a catch-up day, which marginally
*raises* `p_0` rather than lowering it. It is not modelled explicitly — the model works in
occurrence time, not report time — but it is a reason not to treat the 97 of 18 October as a dump.

The one hard quantification of the batch channel remains WHO's own for the week to **26 July 2026**:
of the **839** additional confirmed cases and **470** additional confirmed deaths reported since
19 July, **272 cases (32.4%)** and **174 deaths (37.0%)** were identified through **retrospective
data reconciliation (batch reporting)**. Those two percentages remain the *upper* anchors for `q`
and the reason `q_deaths > q_cases`.

### 3.6 Delay-shape evidence

**Fast side (case channel).**
- No laboratory queue: WHO for 20 September 2026 reports **26 active laboratories** and combined
  capacity **>4,700 samples/day** against 449.6/day actually analysed — an order of magnitude of
  headroom, and throughput rose again.
- The result day **is** the report day (§3.2), on every day it can be measured.
- Alert verification ≥ 98% on six of seven cohort days, 99.9% on the last.
- No backlog dump; and **the cut now covers all seven report-days**.

**Fast side (death channel).**
- The intra-treatment-centre share of confirmed deaths is at a **four-week high**, 86/221 =
  **38.91%** (W41 32.62%, W40 31.05%, W39 35.94%). Those deaths enter the same day's table.
- The community/intra-CTE split closes exactly on 7 of 7 days.

**Slow side (death channel) — the burial queue persists, slightly smaller.**
`frame.burial_queue`, from INSP's own safe-burial tables:

| data day | North Kivu: alerts + carried in | burials | bodies swabbed | **carried over** | Ituri: alerts (carried in) | bodies swabbed / expected |
|---|---|---|---|---|---|---|
| 10-12 | 59 + 45 | 63 | 59 | 41 | 113 (5) | 76 / 102 |
| 10-13 | 39 | 39 | 39 | — | 113 (15) | 88 / 96 |
| 10-14 | 49 | — | — | 50 pending | 94 (2) | 64 / 81 |
| 10-15 | 57 + 50 | 62 | 57 | 45 | 102 (14) | 69 / 90 |
| 10-16 | 104 (incl. 45) | 60 | 59 | 44 | 99 (14) | 75 / 92 |
| 10-17 | 58 + 44 | 55 | 58 | 47 | 89 | 65 / 79 |
| **10-18** | 55 + 47 | 62 | 55 | **40** | 76 | 51 / 67 |

Little's law on the two provinces that publish the queue:

```
North Kivu   40 bodies / 54.5 swabs per day = 0.73 d of queue   (0.95 d a week ago)
Ituri        10.0      / 69.7               = 0.14 d            (0.12 d)
swab-weighted national  50 / 124.2          = 0.40 d            (0.467 d)
```

**And its size in confirmed deaths.** Across the cohort week the two provinces swabbed **815** bodies
while **135** community post-mortem deaths were confirmed nationally — a **16.56%** confirmation rate
per body swabbed. The **50 bodies in the queue at the cut** (40 North Kivu, stated; 10.0 Ituri, the
province's own mean carry-in used as a proxy because INSP does not state its 18 October end-of-day
figure) therefore carry

```
50 x 0.1656 = 8.3 expected confirmed community deaths
8.3 / 221   = 3.8% of the week-42 death cohort
```

deferred past 18 October — against 10.9 and 4.9% a week ago. **The queue is persistent but no longer
growing.**

**The refusal tail, by contrast, is fatter.** Ituri could not swab **119 of the 607 bodies**
(19.6%) it handled across the cohort week, with 32 recorded resistances at Bambu, Nia-Nia, Tchomia,
Mangala and Mandima on 13 October alone and 26 of 102 bodies unswabbed on 12 October; its burial
completion ran 57.9–83.1%. At Bafwasende (Tshopo) a body was **forcibly taken from a Red Cross
burial team on 14 October**, swabbing refusals and threats continued on 16–18 October, and
investigations around that province's confirmed cases 65–70 remained blocked. INSP repeats on
**13, 14, 15, 16, 17 and 18 October — six consecutive days, against three a week ago** — that the
upward reporting of community death alerts in Bas-Uélé remains weak.

**A new, large death-attribution signal.** INSP's **Ituri health-zone table of 16 October carries
493 confirmed deaths as still "to be allocated"** — deaths that occurred in the province's treatment
centres and are awaiting classification by health zone — against **223 and 233 in late August**.
This is *sub-national allocation*, so it does not by itself move the national total that this
deliverable forecasts; but it is a direct, published measure of how far behind death attribution
runs in the epicentre, and it is the kind of record whose later correction shows up as retrospective
death reporting. It is used qualitatively, in `q_deaths` and in §11, and not as a count.

**Security and access, both metrics.** Butuhe point of control (North Kivu) still closed since the
26 September incident that killed a provider; the Bundji cemetery road (Beni) impassable on
16 October; burial and decontamination teams escorted by the military governor on 12, 13, 15 and
16 October; threats persisting against providers on the Butembo axis.

**A forward-looking item for week +1.** North Kivu — about a quarter of cumulative confirmed cases —
held a province-wide **"Stop Ebola" day on Monday 19 October**, the first day of reporting week +1,
with markets, shops, filling stations and schools closed and motorcycle taxis scarce across Beni,
Butembo, Oicha, Lubero-centre and Kasindi-Lubiriha (Radio Okapi, Radio Moto and ACP, all 19 October
2026, in-repo `other_findings_summary.json`). Whether that slows or raises notification is genuinely
ambiguous — response teams kept their escorts — so it is priced only as a **0.01 shift of batch mass
from +1 to +2** in `H` (§5.4).

**Occurrence-vs-report gap, acknowledged by the publishers.** WHO shades the most recent
epidemiological week of its onset curve as incomplete because of reporting delays and warns that
21-day comparisons must be read against "reporting delays and retrospective data reconciliation".
INSP states its figures "restent évolutives et peuvent être ajustées après consolidation, validation
et harmonisation". The publishers themselves cannot date most confirmed cases by onset — which is
why the delay has to be **constructed** (§5.1).

### 3.7 Composition of the cohort week

| quantity | W39 | W40 (6 obs. days) | W41 *(complete)* | **W42 (complete)** | direction |
|---|---|---|---|---|---|
| intra-CTE deaths / all deaths | 69/192 = **35.94%** | 59/190 = **31.05%** | 76/233 = **32.62%** | **86/221 = 38.91%** | **up, 4-week high** |
| community PM deaths / all deaths | 64.1% | 68.9% | 67.4% | **61.1%** | down |
| community PM deaths / new confirmations | 123/383 = **32.11%** | 131/385 = **34.03%** | 157/463 = **33.91%** | **135/487 = 27.72%** | **down, 4-week low** |

*Provenance.* The W41 and W42 columns are computed by this vintage's frame from the SitRep
narrative (`frame.composition`, 7 of 7 days with a split in each week). The **W39 and W40 columns
are carried from the 2026-10-13 frame**: those weeks' SitReps use an older narrative format that
this vintage's parser does not cover, and W40 in any case has only six resolvable days (no SitRep
for data day 2026-10-03). They are shown for trend context only; no parameter is set from them
alone.

Both movements are **fast-side**: a larger share of deaths now enters on the day it occurs, and a
smaller share of case confirmations arrives only through the post-mortem route. Note that the W41
figures here are the **complete-week** values; the 2026-10-13 vintage, working from six days, read
36.17% and 32.00% — the Sunday moved the intra-CTE share by **3.5 points in the opposite direction**
(§8.1). Because both shares have oscillated in both directions over four weeks, this vintage again
sets each **between** the cohort value and the pooled value (§5.4).

---

## 4. What the permitted evidence does **not** let me assess

1. **Realised backfill.** No reporting triangle exists: the report-date series never revises
   backwards (§3.2) and the occurrence-date curve is published only as a shaded figure, never as a
   per-vintage table. The delay PMF is **constructed** from the observed ascertainment channels, not
   **fitted**, and cannot be validated against observed completion — not now, and not in four weeks.
   Only the cut convention and the composition inputs have ex-post tests (§8.1).
2. **Onset dates.** There is no line list in the repository, and the publishers have onset dates for
   only a minority of confirmed cases — Ebengo *et al.* report onset recorded for **41.9%** of early
   positives. Both individual-level anchors (NEJM n = 129; Ebengo n = 249 / 313) are **early-phase**
   measurements of this outbreak, taken when the affected geography was three health zones rather
   than 66 across eight provinces.
3. **The current specimen→result interval.** The laboratory identity pins result→count at zero but
   says nothing about how long a sample waits before analysis today. Ebengo's early-phase figures
   imply about 4 days (8.6 − 4.6); capacity today is tenfold demand, which should be much shorter,
   but there is no current measurement. Carried in `case_specimen_to_count_median`, bounded by the
   `ebengo_shape` scenario (§9).
4. **Whether Saturday 17 October's dip and Sunday 18 October's rebound are reporting or incidence.**
   §3.5 rules out a dump and shows no day-of-week pattern, but nothing in the permitted evidence
   settles which day the ~25–30 displaced confirmations actually occurred in.
5. **The next harmonisation batch.** Its size and week are unobservable; the Dirichlet on `H`
   randomises the week and §9's `big_batch` bounds the size.
6. **Date-of-death dating for bodies that queue**, and the disposition of the **119 Ituri bodies not
   swabbed**. Most of those are likely *never-reported* (the under-reporting task), but an unknown
   share is recovered later; priced through the lognormal tail and `q_deaths`, not measured.
7. **Whether the 493 "deaths to be allocated" in Ituri are already inside the national total.** The
   table is a health-zone allocation table; the national cumulative death count is published
   separately and reconciles daily with the two-channel split (§3.1), which suggests they are. Used
   qualitatively only.
8. **Sub-national heterogeneity.** The IDM spatial model puts PCR access at 0.60 in
   laboratory-served zones against 0.29 in unserved ones — a direct statement that the delay in
   Mandima or Pawa is not the delay in Bunia or Beni. The national series does not support a
   stratified delay; the mixture weights here are national.
9. **The effect of the 19 October "Stop Ebola" day**, whose sign is ambiguous (§3.6).
10. **Mobility.** The mirror is 11 weeks stale (§1.1) and contributes nothing quantitative.
11. **An independent weekly cross-check.** The corpus holds **no WHO AFRO weekly external situation
    report newer than No. 21** (data as of 4 October), so unlike the previous vintage there is no
    second source against which to check W41's or W42's weekly totals. The series is the only
    witness; no disagreement can be recorded either way.

---

## 5. Model

### 5.1 Why an analytic single-week nowcast rather than a fitted triangle

NobBS, the chain ladder and the reverse-time-hazard estimator all need `n_{t,d}` = occurrences of
week *t* first reported at delay *d*. **This outbreak publishes no such triangle** (§3.2, §4.1). The
decomposition those methods formalise (McGough et al. 2020; Höhle & an der Heiden 2014) is therefore
applied **analytically** to the single week-42 cohort, with every ingredient pinned to §3 or §1.2.

### 5.2 Estimator

For each metric and each of **400,000** draws (`_model.py`, seed **20261020**, 8 chunks of 50,000):

```
p_k = (1 - q) * E_u[ F_routine(cut_k - u + 0.5) ]  +  q * Hcum_k

unreported_this_week      = 1 - p_0
late_report_fraction_+k   = p_k - p_{k-1}
still_unreported_+k       = 1 - p_k
```

- **`u`** — occurrence day in the cohort week, `0` = Mon 2026-10-12 … `6` = Sun 2026-10-18, weighted
  by `exp(r·u)` and normalised. At `cut_0 = 6` the seven days have `6.5, 5.5, 4.5, 3.5, 2.5, 1.5,
  0.5` days of delay available — one more than in the previous five vintages.
- **`+0.5`** — the double-interval-censoring continuity correction (Park / Charniga et al.).
- **`F_routine`** — the occurrence → national-cumulative delay CDF: a two-component lognormal
  mixture whose components are the ascertainment channels **actually observed in week 42** (§3.7).
  Each component is unimodal in delay and effectively zero at a maximum delay (van de Kassteele et
  al.), and each is itself the **sum of two stages**, approximated as a lognormal by
  **Fenton–Wilkinson moment matching**.
- **`q`, `Hcum_k`** — the discrete national **harmonisation / batch-reconciliation** channel: a
  share `q` of the eventually-reported cohort reaches the national total only through DHIS2 cleaning
  and provincial reconciliation, delivered in weekly lumps `H` (Dirichlet over +1, +2, +3, +4, >+4,
  with `H_0 = 0`). Because `H` sums to one over those five buckets, `p_k → 1`: the denominator is
  the eventually-reported cohort, with **no ascertainment ceiling**.

Because every quantity is formed **per draw**, the coherence identities hold **exactly on every
draw** (asserted in the script with `atol=1e-9`), and the published numbers are marginal quantiles of
that joint distribution.

### 5.3 Routine delay distributions

**Cases** — occurrence = symptom onset; event = appearance in the national confirmed total.

| component | weight | stage 1 | stage 2 | justification |
|---|---|---|---|---|
| **living at confirmation** | `1 − w_pm` ≈ 0.700 | onset → specimen: median ~ LN(ln **4.4**, 0.19) clipped [3.0, 7.8]; sdlog U(0.72, 1.05) | specimen → national count: median U(**0.55**, **1.80**); sdlog U(0.50, 0.95) | **Unchanged from 2026-10-13.** Stage 1 sits between the two anchors for this outbreak: NEJM's median **4.8 d (95% CrI 3.5–7.8)** on 129 positives, and Ebengo *et al.*'s onset→sample **Weibull(1.157, 4.859)**, whose median is `4.859·(ln2)^(1/1.157) = 3.54 d`. The clip *is* the NEJM credible interval. Stage 2 is short because the result day **is** the report day (§3.2) and laboratory head-room is tenfold demand. |
| **deceased at confirmation (post-mortem swab)** | `w_pm` ~ Beta(mean **0.300**, conc **27**) | onset → death: median U(7.2, 9.6); sdlog U(0.45, 0.75) — **not** scaled by the regime factor, it is biological | death → post-mortem result: median U(1.8, 4.1); sdlog U(0.68, 1.08) | `w_pm` **lowered 0.322 → 0.300** on the post-mortem share of confirmations falling to a four-week low of 27.72% (§3.7), set between the cohort value (0.277) and the two-week pooled value (0.307) and with the prior widened (conc 30 → 27). Onset→death from **WHO: median 8 d** on 1,052 deaths and the pooled literature **9.3 d (8.5–10.1)**. Death→result **held** (§5.4). |

**Deaths** — occurrence = date of death; event = appearance in the national death total.

| component | weight | delay | justification |
|---|---|---|---|
| **intra-treatment-centre death** | `w_cte` ~ Beta(mean **0.370**, conc 22) | lognormal median U(0.35, 1.00); sdlog U(0.50, 0.95) | **Raised 0.350 → 0.370** on the intra-CTE share reaching a four-week high of 38.91% (§3.7), set between the cohort value (0.389) and the two-week pooled value (0.357), prior left deliberately wide (sd ≈ 0.100) because the share has run 0.359 → 0.311 → 0.326 → 0.389 with no trend. INSP's SitRep for data day *D* lists the confirmed deaths **of that day** and the two channels close exactly on 7 of 7 days, so this is same-day to next-day. |
| **community death, post-mortem swab** | `1 − w_cte` | **the same physical channel as the case post-mortem stage 2**, drawn once and shared: median U(1.8, 4.1); sdlog U(0.68, 1.08) | Sharing the draw keeps the two metrics coherent: a week in which bodies queue is a week in which both post-mortem case confirmations and community-death reports are slow. |

**System-wide timeliness regime.** A single multiplicative factor `exp(N(0.00, 0.150))`, clipped to
**[0.68, 1.50]**, scales **every reporting-side median** but **not** the biological onset→death
interval. Realised: median **1.0000**, 5th–95th **0.781–1.279**. **Held neutral and unchanged**:
this week's fast signals (throughput +7.9%, positivity flat, verification ≥98% on six of seven days,
laboratory identity intact) and slow signals (the 90.5% verification day, the Ituri investigation
queue on six of seven days, contact follow-up down ~2 points, an eighth province) point both ways
and are each priced where they act — not twice over here.

### 5.4 The harmonisation channel and the occurrence tilt

| parameter | value (prev) | justification |
|---|---|---|
| `q_cases` | Beta(mean **0.140**, conc 26) — *was 0.135* | **Raised by a third of last week's step.** Three **new** up-weighting findings: (a) the Ituri investigation queue — 81 validated suspects left uninvestigated over the week, ≈ 10.8 deferred confirmations = **2.2%** of the cohort (§3.4); (b) **Nord-Ubangi became the eighth affected province on 16 October**, and a province reporting for the first time has no working upward flow — exactly the Sud-Ubangi and Bas-Uélé pattern of September; (c) alert verification fell to **90.5%** on 15 October. Holding it up further: South Kivu silent four days, Sud-Ubangi silent four days, Ituri community-engagement completeness 35.7%, contact follow-up down. Down-weighting: no backlog dump, verification ≥98% on six of seven days, throughput up, laboratory identity intact — but these are mostly the same items already priced a week ago. Upper anchor unchanged: WHO's reconciliation week, 272/839 = **32.4%**. |
| `q_deaths` | Beta(mean **0.165**, conc 23) — *unchanged* | **Explicit no-move, both sides named.** Up: Bas-Uélé's "weak upward reporting of community death alerts" on **six consecutive days** (three a week ago); Tshopo's swabbing refusals, the body taken from a burial team on 14 October and the blocked investigations of 16–18 October; the **493 Ituri deaths "to be allocated"** against 223/233 in late August. Down: the burial queue is slightly smaller (8.3 expected confirmed deaths at the cut = 3.8% of the cohort, against 10.9 = 4.9%), and the intra-CTE share rose — but that is priced in `w_cte`. Still above `q_cases` for the standing reason (WHO's split gives 174/470 = **37.0%** for deaths). |
| `H_cases` | Dirichlet(13 × [**0.27**, **0.26**, 0.17, 0.11, **0.19**]) — *was [0.29, 0.25, 0.17, 0.11, 0.18]* | 0.01 of mass moved from +1 to +2 for the **North Kivu "Stop Ebola" day of Monday 19 October** (§3.6), and 0.01 more left beyond +4 for the eighth province and the two provinces silent for four days each. |
| `H_deaths` | Dirichlet(12 × [**0.19**, **0.23**, 0.19, 0.13, 0.26]) — *was [0.20, 0.22, …]* | The same 0.01 "Stop Ebola" shift; otherwise unchanged. Retrospective death **attribution** remains intrinsically slower than case confirmation, and both findings that justified the later weighting a week ago persisted (a 40–47-body standing queue on the last three days; six consecutive days of "weak" Bas-Uélé community-death reporting). |
| `r` (occurrence tilt) | N(**+0.001**, 0.022) per day ≈ **+0.7%/week** — *was −0.002* | **Sign flips back, magnitude still ~0.** The last three **complete** weeks are 487 → 463 → 486 cases (log-linear fit ≈ −0.001 per week) and 224 → 233 → 221 deaths. A four-week fit (383, 487, 463, 486) gives +0.066/week but is dominated by W39's dip. ±2 sd spans −26% to +37% per week. A positive tilt puts marginally more cohort mass on the later days of the week, which have less delay available, so it marginally *raises* `unreported_this_week`; the sensitivity shows the effect is nil to three decimals. |

### 5.5 Calibration

**(a) Against the NEJM onset→specimen anchor.** The model's implied **living-channel onset →
specimen** median is **4.40 d**, against NEJM's point median of **4.8 d** and its 95% CrI of
**3.5–7.8 d** — inside the interval and below the point, which is the intended direction given that
the NEJM sample also contains post-mortem confirmations, modelled separately. Pooling both case
channels gives **6.87 d**, inside the NEJM upper bound of 7.8 d (`_diagnostics.json`,
`nejm_calibration`). The pooled figure is 0.18 d faster than a week ago, purely because `w_pm` fell.

**(b) Against the only direct onset→REPORT measurement for this outbreak.** Under the laboratory
identity (§3.2) the quantity Ebengo *et al.* measure — onset → **first result** — is exactly what the
model's case marginal estimates.

| | model (this vintage) | Ebengo *et al.* (early phase) |
|---|---|---|
| median | **7.80 d** | **8.07 d** |
| mean | 10.20 d | 8.61 d |
| F(3.5 d) | 0.178 | 0.049 |
| F(5.5 d) | 0.341 | 0.208 |
| F(7.5 d) | 0.481 | 0.435 |
| F(10.5 d) | 0.645 | 0.732 |
| F(14.5 d) | 0.789 | 0.928 |

**The medians agree to 0.27 d** (0.11 d a week ago; the model got 0.16 d faster because `w_pm`
fell). The model is faster in the body and fatter in the tail — deliberately: faster because the
result day is the report day and laboratory capacity is tenfold demand, against an early phase in
which only 34% of results returned within 7 days of sampling; fatter because the outbreak now spans
**66 health zones in eight provinces** with documented zero-flow zones, against the three zones of
the anchor window. It remains a **shape risk**, priced by §9's `ebengo_shape` scenario.

**Resulting marginal routine delay CDFs** (draw-averaged, `_diagnostics.json`):

| series | median | mean | F(0.5 d) | F(1.5) | F(2.5) | F(3.5) | F(5.5) | F(7.5) | F(10.5) | F(14.5) | F(21.5) | F(28.5) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **DRC cases** | **7.80 d** | **10.20 d** | 0.001 | 0.031 | 0.097 | 0.178 | 0.341 | 0.481 | 0.645 | 0.789 | 0.913 | 0.960 |
| **DRC deaths** | **1.67 d** | **3.13 d** | 0.156 | 0.467 | 0.629 | 0.732 | 0.848 | 0.906 | 0.949 | 0.974 | 0.990 | 0.995 |

*Consistency with the DRC-EVD literature.* The case mean of **10.2 d** sits just below
Akhmetzhanov's **11.6 d (11.3–11.9)** for North Kivu 2018–19 and Tariq's mature-phase **≈11.9 d**,
above this outbreak's own early-phase **8.6 d**, and well above the epiforecasts **~4 d** prior. The
death marginal is far shorter (median 1.67 d, **0.06 d faster** than a week ago) because a larger
share of the week's deaths occurred inside a treatment centre and are published the same day.

---

## 6. Results

### 6.1 Cumulative reported share of the week-42 cohort, `p_k` (medians)

| series | p_0 | p_+1 | p_+2 | p_+3 | p_+4 |
|---|---|---|---|---|---|
| DRC cases | **0.158** | 0.584 | 0.810 | 0.908 | 0.952 |
| DRC deaths | **0.538** | 0.827 | 0.898 | 0.937 | 0.961 |

### 6.2 The conditional weekly delay PMF (this *is* the delay distribution)

| series | lag 0 | +1 | +2 | +3 | +4 | >+4 |
|---|---|---|---|---|---|---|
| **DRC cases** | **0.158** | 0.421 | 0.223 | 0.095 | 0.042 | **0.048** |
| **DRC deaths** | **0.538** | 0.281 | 0.066 | 0.034 | 0.019 | **0.039** |

Read: of the week-42 cases that will ever be confirmed, about **16%** are in that week's own totals,
**42%** arrive in the first following week, and about **5%** take longer than four weeks. Deaths
report on time **3.4× more often** (54%) because intra-treatment-centre deaths enter the same day's
table and community post-mortem confirmations follow within a couple of days — but their small
residual tail is the harder one, because it is retrospective **attribution** and a **physical queue
of bodies** rather than laboratory confirmation. A lag-0 case completeness of 0.16 sits near the low
end of the NobBS case studies (~4% for dengue in Puerto Rico; >80% for US ILI) — appropriate for a
system whose onset-to-publication median is about eight days against a seven-day observation window.

### 6.3 Deliverable fractions — medians and 90% intervals (full 10%…90% bands in the CSV)

**Cases**

| quantity | horizon | week ending | median | 90% interval |
|---|---|---|---|---|
| `unreported_this_week` | 0 | 2026-10-18 | **0.842** | 0.749 – 0.912 |
| `late_report_fraction` | +1 | 2026-10-25 | 0.421 | 0.355 – 0.485 |
| `late_report_fraction` | +2 | 2026-11-01 | 0.223 | 0.165 – 0.283 |
| `late_report_fraction` | +3 | 2026-11-08 | 0.095 | 0.059 – 0.141 |
| `late_report_fraction` | +4 | 2026-11-15 | 0.042 | 0.021 – 0.076 |
| `still_unreported_fraction` | +1 | 2026-10-25 | 0.416 | 0.297 – 0.539 |
| `still_unreported_fraction` | +2 | 2026-11-01 | 0.190 | 0.115 – 0.284 |
| `still_unreported_fraction` | +3 | 2026-11-08 | 0.092 | 0.047 – 0.160 |
| `still_unreported_fraction` | **+4** | 2026-11-15 | **0.048** | 0.020 – 0.098 |

**Deaths**

| quantity | horizon | week ending | median | 90% interval |
|---|---|---|---|---|
| `unreported_this_week` | 0 | 2026-10-18 | **0.462** | 0.333 – 0.594 |
| `late_report_fraction` | +1 | 2026-10-25 | 0.281 | 0.205 – 0.361 |
| `late_report_fraction` | +2 | 2026-11-01 | 0.066 | 0.028 – 0.126 |
| `late_report_fraction` | +3 | 2026-11-08 | 0.034 | 0.011 – 0.088 |
| `late_report_fraction` | +4 | 2026-11-15 | 0.019 | 0.004 – 0.063 |
| `still_unreported_fraction` | +1 | 2026-10-25 | 0.173 | 0.083 – 0.301 |
| `still_unreported_fraction` | +2 | 2026-11-01 | 0.103 | 0.042 – 0.206 |
| `still_unreported_fraction` | +3 | 2026-11-08 | 0.063 | 0.022 – 0.144 |
| `still_unreported_fraction` | **+4** | 2026-11-15 | **0.039** | 0.012 – 0.104 |

**Coherence.** The identities hold **exactly on every draw** (asserted in `_model.py` at
`atol=1e-9`). The published numbers are **marginal quantiles**, and quantiles do not add, so the
medians satisfy them only approximately: cases 0.421 + 0.223 + 0.095 + 0.042 + 0.048 = 0.829 against
`unreported_this_week` 0.842 (residual **−0.013**); deaths 0.281 + 0.066 + 0.034 + 0.019 + 0.039 =
0.439 against 0.462 (residual **−0.023**). The self-check prints every residual; the largest is
**0.023**. At **every** quantile level `still_unreported` is non-increasing in *k* and no larger than
`unreported_this_week`, which is automatic because those inequalities hold draw by draw.

**Speed of backfill.** Four weeks recover **0.842 − 0.048 = 0.794** of the cohort's cases — **94%**
of everything the delay will ever return — and **0.462 − 0.039 = 0.423** of the deaths, **92%**. For
cases the missing mass halves in a little over a week: 0.842 → 0.416 at +1 → 0.190 at +2. For deaths
almost all of the recovery happens in the **first** following week: 0.462 → 0.173.

---

## 7. Implied late counts (context only — the deliverable is fractions)

From `_implied_counts.py`. The volume *announced* in a reporting week draws on several occurrence
weeks, so with a weekly cohort `C` growing at log rate `ρ` per week and the §6.2 PMF `f_j`
(the >+4 mass placed at 5.5 weeks), `announced_W = C_W · Σ_j f_j e^{−ρ j}`, hence
`C_W = announced_W / S`. **Unlike every vintage since 09-01, the announced volume needs no
7-day-equivalent scaling: it is the observed 486 / 221.** The deflator is sensitive to `ρ`, so three
values are shown; **the CSV fractions do not depend on `ρ` at all.**

| ρ (per week) | | cohort | on time | +1 | +2 | +3 | +4 | after +4 |
|---|---|---|---|---|---|---|---|---|
| **+0.007 (model's own tilt — central)** | cases | **492** | 79 | 210 | 111 | 47 | 21 | 24 |
| | deaths | **222** | 122 | 64 | 15 | 8 | 4 | 9 |
| +0.049 / −0.053 (report-date week on week) | cases | 524 | 84 | 224 | 119 | 51 | 22 | 26 |
| | deaths | 211 | 116 | 61 | 14 | 7 | 4 | 9 |
| 0 (flat) | cases | 486 | 78 | 207 | 110 | 47 | 21 | 24 |
| | deaths | 221 | 122 | 64 | 15 | 8 | 4 | 9 |

On the central row, **about 210 + 111 + 47 + 21 = 389 cases and 64 + 15 + 8 + 4 = 91 deaths** of the
week-42 cohort are expected to arrive as late reports over the four weeks to 2026-11-15, with about
24 cases and 9 deaths arriving later still.

**Two cross-checks against directly measured quantities.**
- The **8.3** confirmed community deaths estimated to be sitting in the burial queue at the cut
  (§3.6) are about **9%** of the 91 late deaths the model expects over +1…+4, and that queue
  typically clears within a day or two — consistent with the model putting **70%** of the deaths'
  late mass at +1.
- The **10.8** confirmations estimated to be deferred by the Ituri investigation queue (§3.4) are
  about **3%** of the 389 late cases — a small part of a much larger delay dominated by the
  onset→specimen interval, which is the right order: the investigation queue is a one-day deferral,
  not a multi-week one.
- Of the 221 deaths announced in the cohort week, the model says about **122 (55%)** are deaths that
  occurred in that same week — which is what a ~1.7-day median death-reporting delay against a
  seven-day observation window implies.

---

## 8. Comparison with the 2026-10-13 vintage, and what changed

### 8.1 What the series has since revealed — three ex-post tests, two of them failures worth acting on

The deliverable itself **cannot** be scored: the repository publishes no occurrence-date table, so
the week-41 cohort's realised backfill is unobservable now and will remain so (§4.1). Three things
*are* now observable.

**1. The cut convention held — the lever that broke two weeks ago did not break again.**
The 2026-10-13 note pinned `cut_0` to a publication that was in the corpus (N°149, data day
Sat 2026-10-10, `date_report` Sun 2026-10-11) whose data day was its anchor. `report_history` in the
re-synced corpus confirms that publication unchanged. **What the corpus now adds** is that the very
next Sunday report slipped: data day **2026-10-11 was published on Tuesday 2026-10-13**, skipping
the Monday — the second 2-day row in 28. That is a direct argument for the anchor-based convention
used here (§2.3), which does not depend on whether a particular Sunday report slips.

**2. The partial-week completion step missed again — a third consecutive miss, always the same way.**
The 2026-10-13 note projected W41 at **427.2 cases / 220.0 deaths** from the Mon–Sat total 375 / 188,
using a six-week mean Mon–Sat share of 0.87780 / 0.85455. The realised W41 is **463 / 233** — errors
of **−7.7%** and **−5.6%** (after −7.9% / −0.8% the week before, and −0.8% / +3.0% before that). The
realised Mon–Sat shares were **0.8099** and **0.8069**, far below the window the note used, because
**Sunday 11 October carried 88 cases and 45 deaths**, the largest single-day case figure since
mid-August.

**What I changed.** The completion step is **not used at all** this vintage: the cohort report week
is complete, the frame asserts it (`cohort_week_fully_observed`), and the one place a growth rate is
needed (the occurrence tilt, and §7's deflator) now uses **complete weeks only** (487, 463, 486).

**3. Reading composition off a partial week was misleading, and in one case the sign was wrong.**
The 2026-10-13 note set `w_cte` from its six observed W41 days at **0.3617** and described the
intra-CTE share as having "rebounded" from W40's 0.3105. The **complete** W41 value is **0.3262** —
the Sunday moved it 3.5 points in the **opposite** direction, so there was no rebound; the share was
essentially flat on W40 and the real rebound is this week's 0.3891. The same happened in the other
direction for `w_pm` (0.3200 from six days against **0.3391** complete).

**What I changed.** Composition is now computed on **complete weeks only**, and the frame asserts
that all seven cohort days carry a split (7/7). The model's defence against this class of error —
setting each share **between** the cohort value and the pooled value rather than at the cohort value
— was already in place and is kept, and it is why the headline moved so little on a matched cut
despite both shares moving materially.

### 8.2 Architecture check

Running this vintage's model with **every** judgement call — including the cut — reset to its
2026-10-13 value (`_sensitivity.py`, scenario `ALL_as_prev`, 120,000 draws) returns cases
`unreported_this_week` **0.894** and `still_+4` **0.050**, deaths **0.571** and **0.040**, against
that vintage's published **0.894 / 0.049** and **0.572 / 0.040**. Reproduced to Monte-Carlo noise.
The machine is unchanged, so the entire movement in this week's numbers is attributable to the named
parameter updates below and not to a code change.

### 8.3 Side by side, and what moved

| | lag 0 | +1 | +2 | +3 | +4 | >+4 | ⇒ `unreported_this_week` | ⇒ `still_+4` |
|---|---|---|---|---|---|---|---|---|
| cases, 2026-10-13 (`cut_0`=5) | 0.106 | 0.429 | 0.251 | 0.108 | 0.047 | 0.049 | 0.894 | 0.049 |
| cases, this vintage at **`cut_0`=5** (matched) | — | — | — | — | — | — | **0.892** | **0.051** |
| **cases, this vintage, published (`cut_0`=6)** | **0.158** | 0.421 | 0.223 | 0.095 | 0.042 | **0.048** | **0.842** | **0.048** |
| deaths, 2026-10-13 (`cut_0`=5) | 0.428 | 0.381 | 0.074 | 0.036 | 0.020 | 0.040 | 0.572 | 0.040 |
| deaths, this vintage at **`cut_0`=5** (matched) | — | — | — | — | — | — | **0.567** | **0.040** |
| **deaths, this vintage, published (`cut_0`=6)** | **0.538** | 0.281 | 0.066 | 0.034 | 0.019 | **0.039** | **0.462** | **0.039** |

**The headline fell 5.0 points for cases and 11.0 for deaths, and essentially all of that is the cut
convention.** On a matched cut the case headline moved by **−0.002** and the death headline by
**−0.005**. `still_+4`, which is invariant to the convention, moved by −0.001 on both metrics. This
is a week in which the delay distribution barely changed and the observation window widened by a day.

**What I changed, and why** (isolated effects from `_sensitivity.json`; each is base minus the
scenario that puts that parameter back at its 2026-10-13 value):

1. **`cut_0` 5 → 6**, because the anchor is now the Sunday (§2.3). Effect: cases 0.842 ← 0.892,
   deaths 0.462 ← 0.567. By far the largest single change, and it is arithmetic, not epidemiology.
2. **`w_pm` lowered** 0.322 → **0.300**, prior widened (conc 30 → 27), on the post-mortem share of
   confirmations falling to a four-week low of 27.7%. Effect in isolation (`w_pm_as_prev`): cases
   0.842 ← 0.846 — the lowering made the case channel **faster** by 0.004.
3. **`w_cte` raised** 0.350 → **0.370** on the intra-CTE share of deaths reaching a four-week high of
   38.9%. Effect in isolation (`w_cte_as_prev`): deaths 0.462 ← 0.468 — **faster** by 0.006.
4. **`q_cases` raised** 0.135 → **0.140** on the Ituri investigation queue, the eighth province and
   the 90.5% verification day. **`q_deaths` held** at 0.165 as an explicit no-move. Effect in
   isolation (`q_as_prev`): cases 0.842 ← 0.841, `still_+4` 0.048 ← 0.047.
5. **`death_to_pm_result` held** at U(1.8, 4.1) — last vintage's §11.4 lesson was that the deaths
   headline rests on two offsetting levers and should not be whipsawed. The measured queue shrank
   (0.40 d swab-weighted against 0.467 d) while the refusal tail grew (119 of 607 Ituri bodies
   unswabbed; a body taken from a burial team at Bafwasende). The two are of the same order and
   opposite sign.
6. **`H` shifted 0.01 from +1 to +2 on both metrics** for the North Kivu "Stop Ebola" day of
   19 October, with 0.01 more left beyond +4 on cases. Effect in isolation (`H_as_prev`): `still_+4`
   0.048 ← 0.047 for cases.
7. **The occurrence tilt flipped sign again**, −0.002 → **+0.001** per day, on the last three
   complete weeks. Effect (`tilt_as_prev`, `flat_growth`): nil to three decimals, as expected for a
   seven-day reweighting.
8. **The regime factor and every case-side routine-delay parameter were left untouched**, and said
   so explicitly, because the week's operational signals point both ways.
9. **The completion step and partial-week composition were retired** (§8.1), which is a methodology
   change rather than a parameter change and is only possible because the week is complete.

---

## 9. Sensitivity (`_sensitivity.json`, 120,000 draws per scenario)

Medians of `unreported_this_week` / `still_+4`:

| scenario | cases | deaths |
|---|---|---|
| **base (`cut_0` = 6)** | **0.842 / 0.048** | **0.462 / 0.039** |
| **`cut0_5`** — the publication-based convention; **the vintage-comparable number** | **0.892 / 0.051** | **0.567 / 0.040** |
| `cut0_7` — a notional extra day | 0.783 / 0.045 | 0.370 / 0.039 |
| `fast_cases` — onset→specimen anchor 25% lower | 0.805 / 0.041 | — |
| `slow_cases` — onset→specimen anchor 25% higher | 0.871 / 0.057 | — |
| `no_batch` — harmonisation channel off (q = 0) | 0.816 / 0.026 | 0.353 / 0.002 |
| `big_batch` — harmonisation channel doubled | 0.868 / 0.068 | 0.570 / 0.080 |
| `flat_growth` — no occurrence tilt | 0.841 / 0.048 | 0.461 / 0.039 |
| `w_pm_as_prev` — post-mortem share back at 0.322 | 0.846 / 0.049 | — (affects cases only) |
| `w_cte_as_prev` — intra-CTE share back at 0.350 | — (affects deaths only) | 0.468 / 0.039 |
| `q_as_prev` — q back at 0.135 / 0.165 | 0.841 / 0.047 | 0.461 / 0.039 |
| `H_as_prev` — batch timing back at last week's | 0.842 / 0.047 | 0.462 / 0.039 |
| `tilt_as_prev` — tilt back at −0.002/day | 0.841 / 0.048 | 0.460 / 0.039 |
| `ALL_as_prev` — every parameter *and the cut* at its 2026-10-13 value | 0.894 / 0.050 | 0.571 / 0.040 |
| **`ebengo_shape`** — case routine delay replaced by Gamma(5.335, 0.620) | **0.913 / 0.021** | — |

The **cut convention** is again the largest lever (−5.9 / +5.0 points for cases, −9.2 / +10.5 for
deaths), but unlike the 10-06 vintage both ends are evidenced rather than assumed: `cut_0 = 6` is
the anchor itself, `cut_0 = 5` is the last publication inside the week, and the two readings are
published side by side. The **delay shape** (`ebengo_shape`) is the second largest: taking this
outbreak's own early-phase onset→report gamma literally would raise the case headline to 0.913 and
cut `still_+4` to 0.021 — more missing now, recovered faster. The **harmonisation channel** matters
much more for deaths than for cases: switching it off drives the death `still_+4` essentially to
zero, the clearest statement that the death tail at +2…+4 is *attribution and a burial queue*, not
laboratory confirmation. The occurrence tilt is irrelevant to three decimals.

---

## 10. Self-check

`/usr/bin/python3 -I reasoning/code/2026-10-20_future-underreporting-full_check.py` →
**1,046 checks, PASSED (0 failures)**.

- header matches exactly
  `forecast_date,anchor_date,current_week_ending,country,metric,quantity,horizon,horizon_week_ending,lo90,lo80,lo70,lo60,lo50,lo40,lo30,lo20,lo10,median,hi10,hi20,hi30,hi40,hi50,hi60,hi70,hi80,hi90`
- **18 rows**, 9 per metric (1 + 4 + 4); exactly the required set of (metric, quantity, horizon)
  keys, no duplicates
- `forecast_date` 2026-10-20, `anchor_date` **2026-10-18** and `current_week_ending` **2026-10-18**,
  both **recomputed independently** from `DRC_numerical_data_daily.csv` (the anchor as the last date
  ≤ `forecast_date` carrying either cumulative series; the week-ending as the latest Sunday ≤
  `forecast_date`, and checked to be a Sunday); `country` = DRC on every row
- anchor values recomputed independently from the processed CSV: **9,552 / 4,602**
- `horizon` = `0` only for `unreported_this_week` and `+1`…`+4` otherwise; `horizon_week_ending` =
  `current_week_ending + 7k` on every row (2026-10-18, 10-25, 11-01, 11-08, 11-15)
- every value in **[0, 1]** and written to **3 decimal places**
- ordering `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90` on all 18 rows
- coherence identities hold **exactly on every Monte-Carlo draw** (asserted in the model at
  `atol=1e-9`) and within **0.023** on the medians; the check prints each residual
- `still_unreported` non-increasing in *k* and ≤ `unreported_this_week` at **all 19** quantile levels
  for both metrics
- frame reconciles with the in-repo series: 7 of 7 cohort report-days observed; the death split
  closes 7 of 7; the laboratory identity holds exactly on 6 of 7 days and the seventh differs by
  exactly the two Nord-Ubangi confirmations; no backlog-dump exceedance on either metric; the cohort
  week totals 486 / 221; `cut_0`'s data day is both the anchor and `current_week_ending`
- the architecture check reproduces the 2026-10-13 published medians within 0.005
- every current-outbreak figure traces to `data/processed/DRC_numerical_data_daily.csv`,
  `data/processed/DRC_numerical_data_daily_metadata.json`,
  `data/spread-summaries/spread_summary.json`, `data/context-summaries/context_summary.json`,
  `data/npi-summaries/npi_summary.json`, `data/pharma-summaries/pharma_summary.json` or
  `data/web_research/other_findings_summary.json`; every web input carries a URL and an access date
  in §1.2

---

## 11. Main uncertainties, ranked

1. **The cut convention** (§2.3, §9): ±5–6 points for cases and ±9–11 for deaths, and this week it
   is the *only* thing that moved the headline. Both readings are defensible, both are published,
   and `still_+4` — which is invariant to it — is the quantity to compare across vintages. If the
   consumer of this file reads horizon 0 as "published by `current_week_ending`", the right numbers
   are **0.892 / 0.567**.
2. **The delay shape, not just its level** (§5.5b, §9). The model's median matches this outbreak's
   own direct onset→report measurement to 0.27 d, but its body is faster and its tail fatter.
   Taken literally that gamma would put `unreported_this_week` for cases at **0.913** rather than
   0.842. Both readings are defensible; the gap is the honest width of the case headline and is why
   the 90% band runs 0.749–0.912.
3. **The delay PMF is constructed, not fitted** (§4.1). It is consistent with **two**
   individual-level anchors for this outbreak and sits inside the DRC-EVD literature range, but it
   cannot be validated against realised backfill from this repository, now or later.
4. **Both composition shares moved to four-week extremes in the same week, in opposite directions**
   (§3.7): post-mortem share of confirmations to a low (27.7%), intra-CTE share of deaths to a high
   (38.9%). Both make the system look faster. Having just seen a partial week reverse the sign of
   one of them (§8.1), I set each between the cohort and the pooled value — but if both extremes are
   real and persist, both headlines are 1–2 points too high; if both revert, 1–2 points too low.
5. **Whether the Ituri investigation queue is a new regime or a one-week artefact.** It is the first
   quantified case-side deferral in this series (81 suspects, ≈2.2% of the cohort) and it appeared
   on six of seven days in a week when the epicentre's contact follow-up also fell to 69.9%. If it
   persists or grows, `q_cases` is still too low; if it clears, 0.140 is a little high.
6. **The burial queue and the refusal tail moved in opposite directions** (§5.4 item 5), and
   `death_to_pm_result` was deliberately left alone. If the queue clears without the refusals
   easing, the death number is ~0.01–0.02 too high; if the queue grows again, too low.
7. **The 493 Ituri deaths "to be allocated"** (§3.6). Growing from ~230 to 493 in seven weeks is a
   large and explicit statement about death-attribution lag. I treat it as sub-national and
   therefore qualitative — but if any part of that backlog sits outside the national cumulative
   count, `q_deaths` is materially understated.
8. **The Saturday-17 dip / Sunday-18 rebound** (§3.5). The cut falls on the rebound day, which
   marginally flatters `p_0`; the model does not represent report-day effects at all.
9. **The North Kivu "Stop Ebola" day of 19 October** falls on the first day of week +1 in the
   province with about a quarter of cumulative cases, and its sign is ambiguous. Priced as a 0.01
   shift of batch mass from +1 to +2 only.
10. **No independent weekly cross-check this vintage** (§4.11): the corpus holds no WHO AFRO weekly
    report newer than No. 21 (data as of 4 October), so W41 and W42 rest on the INSP series alone.
11. **Sub-national heterogeneity is averaged away** (§4.8), and the geography widened again: 66
    health zones in **eight** provinces, with Nord-Ubangi reporting for the first time on 16 October.
12. **A data-quality note that does not affect this forecast.** SitRep N°150 (data day 2026-10-11)
    gives 9,065 in its headline and 9,066 in its narrative and health-zone table; the series carries
    9,066, which makes the narrative cohort-week case total 487 against the series' 486. Every
    fraction in the CSV is computed from the delay distribution and the cut, never from a count, so
    the 1-unit gap touches only §7's context numbers. The GitHub mirror lags the INSP fallback by two
    days (latest 2026-10-16); the two agree where they overlap.
