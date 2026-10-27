# Reporting-delay / backfill nowcast — most recent reporting week
## 2026 Bundibugyo virus disease outbreak, Democratic Republic of the Congo

| | |
|---|---|
| **forecast_date** | **2026-10-27** (Tuesday) |
| **information cutoff** | 2026-10-27T00:00:00Z |
| **current_week_ending** | **2026-10-25** (Sunday) — ISO week **2026-W43**, Mon 2026-10-19 → Sun 2026-10-25 |
| **anchor_date** | **2026-10-24** — INSP SitRep **N°163**, cumulative **9,964** confirmed cases / **4,841** confirmed deaths |
| **country** | DRC only |
| **output** | `forecasts/future_underreporting/2026-10-27_full.csv` — 18 rows (2 metrics × (1 + 4 + 4)) |

> **Headline.** Of the week-43 cohort that will eventually be reported as confirmed,
> **90.1%** of cases (90% interval 0.830–0.950) and **58.5%** of deaths (0.467–0.702) were **not
> yet** in the national totals at the end of that week. Four weeks of backfill recover
> 0.901 − 0.058 = **0.843** of the cases (94% of everything the delay will ever return) and
> 0.585 − 0.048 = **0.537** of the deaths (92%).

> **The cut is unambiguous this week, unlike last week.** `anchor_date` (2026-10-24, a Saturday) is
> **not** `current_week_ending` (2026-10-25). Both defensible readings of horizon 0 — "as of the
> anchor" and "published by `current_week_ending`" — land on the **same** data day, so
> **`cut_0 = 5`** on both (§2.3). Horizon 0 is therefore directly comparable with the 2026-10-20
> vintage's published `cut0_5` counterfactual (cases **0.892**, deaths **0.567**) and with the
> 2026-10-13 published headline (0.894 / 0.572) — **not** with last week's published 0.842 / 0.462,
> which were computed at `cut_0 = 6` because that vintage's anchor fell on the Sunday.
> On a matched cut the case headline moved **+0.009** and the death headline **+0.018** (§8.3).

> **What this is.** For the cohort of DRC cases whose **symptom onset** (and deaths whose **date of
> death**) falls inside ISO week 43 **and that will eventually be reported as confirmed**, this note
> estimates the fraction **not** yet in the national totals as of the end of that week
> (`unreported_this_week`, horizon 0), the **incremental** fraction arriving as late reports in each
> of the next four reporting weeks (`late_report_fraction`, +1…+4), and the **cumulative** fraction
> still missing at the end of each of those weeks (`still_unreported_fraction`).
>
> **Denominator.** Every fraction is of the **eventually-reported** week-43 cohort. Occurrences that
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
| `data/processed/DRC_numerical_data_daily.csv` | national cumulative confirmed cases / deaths by INSP SitRep **data day**; every weekly total, every daily increment and the anchor in §2–§3 | 2026-05-14 → **2026-10-24** (9,964 / 4,841) |
| `data/processed/DRC_numerical_data_daily_metadata.json` | anchor provenance: `insp_fallback` records SitRep **N°163** for data day **2026-10-24**, values 9,964 / 4,841, post `https://insp.cd/sitrep-n163-mve-bdbv-24-10-2026/`, PDF `SitRep_MVEBDB_163_24_10_2026.pdf`. The GitHub mirror (`INRB-UMIE/BDBV2026-Data`) runs only to **2026-10-21**; 10-22 → 10-24 come from the INSP fallback | — |
| `data/spread-summaries/spread_summary.json` | per-SitRep **national daily line** for N°158–N°163 (data days 2026-10-19 → 2026-10-24): new confirmations, community post-mortem deaths, intra-treatment-centre deaths, stated day totals, stated cumulative totals, samples analysed and positives; `report_history` (publication lag, 33 SitReps since 2026-09-20); the **WHO weekly external situation report 23** line used as the independent cross-check of §3.8 | INSP to **2026-10-24**; WHO as of 2026-10-19 |
| `data/context-summaries/context_summary.json` | the national alert table (notified / verified / validated / **investigated**), the per-day **uninvestigated** suspected-case counts, contact-follow-up completeness, provincial reporting outages, the Bunia community-engagement strike, Nord-Ubangi sample transport, and WHO's 19 October laboratory-network line | INSP to **2026-10-24** |
| `data/npi-summaries/npi_summary.json` | Ituri, North Kivu, Haut-Uélé, Tshopo and Bas-Uélé safe-burial alerts, burials carried out, bodies swabbed, bodies **carried over to the following day**, and the refusal/resistance narrative, for every observed cohort-week day | to 2026-10-24 |
| `data/pharma-summaries/pharma_summary.json` | screened for backlog / turnaround / retrospective language; it is also the file that states the publication convention in words ("INSP reported for **24 October 2026** (reported **25 October 2026**)") | to 2026-10-24 |
| `data/web_research/flexible_summary.json` | the delay anchors (Ebengo *et al.*; IDM; Nash *et al.*), unchanged from the previous vintages | — |
| `data/web_research/other_findings_summary.json` | the four pre-cutoff reporting-environment items of §3.6: the **Bafwasende** killing of 24 October, the North Kivu **four-passenger rule** and fare rises, the North Kivu **ban on concerts and gatherings** of 19 October, and the **five circulating national totals** item | to 2026-10-26 |
| `data/web_research/{acceptance,effectiveness}_summary.json`, `screened_sources.json`, `flexible_screened_sources.json` | screened; no further reporting-delay content beyond the above | to 2026-10-27 |
| `data/raw/bdbv2026_mobility_data/` + `data/processed/README_bdbv2026_mobility_data.md` | manifest `checked_at` **2026-07-27T00:18:32Z**, unchanged; the newest component predates the cohort Monday by **12 weeks** | — |
| `forecasts/future_underreporting/2026-10-20_full.csv`, `reasoning/2026-10-20_future-underreporting-full.md`, `reasoning/code/2026-10-20_future-underreporting-full_{frame,sensitivity}.json` (and the 10-13 / 10-06 / 09-29 vintages) | the previous vintages, used as a **prior** and as an **ex-post test** (§8), not copied. **No `prior_forecasts/` mount is present** (checked: `./prior_forecasts`, `/home/user/prior_forecasts`, `/prior_forecasts` all absent), so the in-repo copies were used | — |

**Revision check.** The series is monotone non-decreasing throughout and **no past data day has been
restated**: the 2026-10-20 vintage's anchor (2026-10-18 = 9,552 / 4,602) and 2026-10-11
(9,066 / 4,381) are unchanged in the re-synced file, so that vintage's arithmetic still stands on
the current data (`frame.revision_check`; re-asserted independently in `_check.py`).

**The 2026-10-07 / 2026-10-08 gap.** Both rows carry recoveries and suspected-cases-in-isolation but
**no** cumulative confirmed case or death value, so their daily increments are unresolvable. They
are excluded from the backlog-dump screen and the day-of-week profile. The bracketing cumulative
values (2026-10-06 = 8,728 / 4,205 and 2026-10-09 = 8,914 / 4,315) still give the week-41 total
exactly: 9,066 − 8,603 = **463** cases, asserted in `_check.py`. **Both days fall outside the cohort
week and outside the previous week's Mon–Sat comparison window, so the gap does not touch any
number in this forecast.**

**Mobility note.** The mirror carries **no cohort-week reporting signal** and contributes nothing
quantitative. Its only bearing is structural: the corridors it maps are the same peripheral areas
where INSP reports the weakest upward data flow — a qualitative argument for a fat right tail, not a
model input.

**Safety boundary.** Only population-level surveillance and reporting-delay statistics were taken
from any source. Where a source also contains laboratory, diagnostic, clinical or other operational
material, those portions were not read, extracted, summarised or used.

### 1.2 Web — methods, delay anchors and forecast context (no current-outbreak counts taken from here)

- **Ebengo DM, Akilimali P, Mbala-Kingebeni P, et al.** *Early epidemiological and spatial
  assessment of the Bundibugyo Ebola virus outbreak 2026.* Epidemiological.org, posted 2026-06-12.
  <https://www.epidemiological.org/t/early-epidemiological-and-spatial-assessment-of-the-bundibugyo-ebola-virus-outbreak-2026/15>
  (held in-repo in `flexible_summary.json`; fetched and verified at the 2026-10-13 vintage, carried
  forward unchanged). **The only direct onset-to-REPORT measurement for this outbreak.**
  Onset→sample **Weibull(shape 1.157, scale 4.859), mean 4.6 d, n = 249**; onset→first result
  **Gamma(shape 5.335, rate 0.620), mean 8.6 d, n = 313**, both on onsets 5–25 May 2026. *Only these
  population-level surveillance-delay statistics were taken.*
- **NEJM correspondence, *Clinical Characteristics of Patients Infected with Bundibugyo Virus, DRC
  2026*** — <https://www.nejm.org/doi/full/10.1056/NEJMc2608070> (verified at the 2026-10-06
  vintage from the indexed abstract text; the full text returns HTTP 403; carried forward
  unchanged). Among **129** patients who tested positive and had both dates recorded, the delay from
  **symptom onset to sample collection** had **mean 7.4 d (95% CrI 5.3–13.5)** and **median 4.8 d
  (95% CrI 3.5–7.8)**. *Only this population-level surveillance-delay statistic was taken.*
- **Akhmetzhanov AR, Lee H, Jung S, Kayano T, Yuan B, Nishiura H.** *Analyzing and forecasting the
  Ebola incidence in North Kivu, DRC, 2018–19 in real time.* Epidemics 2019;27:123–131,
  DOI 10.1016/j.epidem.2019.05.002 (verified 2026-10-13, carried forward; re-surfaced by this
  vintage's search, below). Mean reporting delay **11.6 d (95% CI 11.3–11.9)**, time-varying; its
  nowcasts captured later observed values within 95% intervals except where reported incidence
  changed abruptly — the slow external anchor, and a direct warning about this estimator class.
- **Tariq A, Roosa K, Mizumoto K, Chowell G.** *Assessing reporting delays and the effective
  reproduction number: the Ebola epidemic in DRC, May 2018–January 2019.* Epidemics
  2019;26:128–133, DOI 10.1016/j.epidem.2019.01.003 (citation confirmed 2026-10-13). Mean reporting
  delay falling from 17.4 weeks early in that epidemic to **1.7 weeks ≈ 11.9 d** over its last four
  epidemic weeks. Plausibility context, not a model parameter.
- **epiforecasts, *BVDOutbreakSize*** — <https://epiforecasts.io/BVDOutbreakSize/stable/> (last
  fetched at the 2026-10-20 vintage: "Data as of: 27 September 2026", last updated 1 October 2026,
  i.e. it still carried no week-41/42 information then). Its only named delay prior is an
  onset-to-death gamma from a reanalysis of the 2012 Isiro line list, whose implied onset-to-report
  mean near **4 d** remains the fast external anchor. **This vintage's search (2026-10-27) surfaced
  no newer epiforecasts output**; the most recent published epiforecasts figure found was its
  13 June ascertainment statement, which is not a delay estimate.
- **Nash RK, Bhatia S, Morgenstern C, et al.** *Ebola virus disease mathematical models and
  epidemiological parameters: a systematic review.* Lancet Infect Dis, 7 August 2024 (in-repo
  `flexible_summary.json`). Pooled symptom-onset-to-death **9.3 d (95% CI 8.5–10.1)**.
- **UK Health Security Agency / GOV.UK, *Outbreaks under monitoring: week 39 (week ending 27
  September 2026)*** — <https://www.gov.uk/government/publications/outbreaks-under-monitoring-in-2026/outbreaks-under-monitoring-week-39-week-ending-27-september-2026>
  (surfaced by this vintage's search, 2026-10-27). Reports **8,116 confirmed cases and 3,924
  confirmed deaths** in DRC as of 27 September 2026. The in-repo series carries **exactly** 8,116 /
  3,924 at data day 2026-09-27 — a **second, independent external confirmation** that the reference
  series is the official count, alongside WHO's §3.8 cross-check. *No current-outbreak figure in
  this note is taken from this page; it is used only to check the in-repo series.*
- **A targeted search for an independent nowcast, backfill or right-truncation analysis of this
  outbreak covering October 2026 again returned none** (WebSearch, 2026-10-27). The closest public
  material remains a September 2026 preprint that reconstructs case and death curves from
  open-source reporting, anchors them to the latest official figure and projects forward
  (<https://sciety.org/articles/activity/10.64898/2026.09.05.26362336>); the search snippet does not
  show it publishing a reporting-delay distribution, and it is recorded here unverified at source.
  **No current-outbreak counts were taken from any search result.**
- **A discordant external claim, surfaced and NOT adopted.** The same search returned secondhand
  copy (news aggregators relaying an Africa CDC social-media post) attributing to Africa CDC the
  statement that the average delay from first symptoms to **care-seeking** fell from about 10 days
  in mid-May to **1–2 days by 31 August 2026**. It is not used, for three reasons: it is not
  verified at source; it measures **care-seeking**, which is only the first of several steps in this
  model's living channel (onset → care-seeking/alert → validation → investigation → specimen), so it
  is not comparable with an onset→specimen median; and it conflicts with the two individual-level
  anchors measured **on this outbreak** (NEJM median 4.8 d, n = 129; Ebengo median 3.5 d, n = 249).
  A reader who believes it should read the **`fast_cases`** scenario of §9 (onset→specimen anchor
  25% lower): cases `unreported_this_week` **0.875** instead of 0.901.
- **Method references.** McGough SF, Johansson MA, Lipsitch M, Menzies NA, *Nowcasting by Bayesian
  Smoothing*, PLOS Comput Biol 2020;16(4):e1007735,
  <https://doi.org/10.1371/journal.pcbi.1007735> (occurrence-intensity × delay-PMF decomposition;
  delay-0 completeness across its case studies runs from ~4% to >80%). Höhle M, an der Heiden M,
  *Bayesian nowcasting during the STEC O104:H4 outbreak*, Biometrics 2014;70(4):993–1002,
  <https://doi.org/10.1111/biom.12194> (treating `p_k` as a right-truncated delay CDF rather than an
  empirical completion ratio). van de Kassteele J, Eilers PHC, Wallinga J, *Nowcasting … constrained
  P-spline smoothing*, Epidemiology 2019;30(5):737–745,
  <https://doi.org/10.1097/EDE.0000000000001050> (unimodal-in-delay, near-zero-at-a-maximum-delay
  shape constraints — satisfied by construction by the lognormal components). Park SW, Akhmetzhanov
  AR, Charniga K, et al., *Best practices for estimating and reporting epidemiological delay
  distributions*, <https://arxiv.org/pdf/2405.08841> (the +0.5-day double-interval-censoring
  continuity correction; the rule that the growth tilt applies to the occurrence-day weights only).
  All accessed 2026-10-27 or earlier in this pipeline.

**No remembered or invented delay distribution is used.** Every delay parameter in §5 is either
computed from an in-repo file or pinned to a citation above, and each is a named entry of `PARAMS`
in the model script carrying its own justification string **and its 2026-10-20 value**.

### 1.3 Scripts written for this vintage

| Path | Role |
|---|---|
| `reasoning/code/2026-10-27_future-underreporting-full_frame.py` | builds the frame from in-repo sources only; parses the per-SitRep national daily split, samples/positives, the national alert and **investigation** table, the safe-burial queue; runs the laboratory-identity check, the narrative-vs-series reconciliation, the backlog-dump screen, the day-of-week screen, the publication-lag table and the WHO cross-check. Fails loudly if an anchor sentence cannot be located |
| `reasoning/code/2026-10-27_future-underreporting-full_frame.json` | its output — **every observed number quoted below** |
| `reasoning/code/2026-10-27_future-underreporting-full_model.py` | 400,000-draw Monte-Carlo nowcast; **writes the CSV**; every judgement call is a named entry of `PARAMS` carrying its justification and its 2026-10-20 value |
| `reasoning/code/2026-10-27_future-underreporting-full_diagnostics.json` | `p_k`, the conditional weekly delay PMF, marginal delay CDFs, both calibration checks, the median identity residuals, and the parameter dictionary with justifications |
| `reasoning/code/2026-10-27_future-underreporting-full_sensitivity.py` / `.json` | seventeen scenario re-runs (§9), including the architecture check, the `cut0_6` / `cut0_4` convention runs and the `ebengo_shape` bound |
| `reasoning/code/2026-10-27_future-underreporting-full_implied_counts.py` / `.json` | implied late case/death counts (§7, context only) |
| `reasoning/code/2026-10-27_future-underreporting-full_handcheck.py` / `.json` | **new this vintage** — reproduces every `p_k` from the tabulated delay CDF, the cut and `q` by log-linear interpolation, i.e. by a different numerical route from the model's own lognormal evaluation (§5.6) |
| `reasoning/code/2026-10-27_future-underreporting-full_check.py` | self-check, **1,184 assertions** (§10) |

Reproduce with (NumPy 2.4.6 / SciPy 1.17.1 on this image):

```
python3 -I reasoning/code/2026-10-27_future-underreporting-full_frame.py
python3 -I reasoning/code/2026-10-27_future-underreporting-full_model.py
python3 -I reasoning/code/2026-10-27_future-underreporting-full_sensitivity.py
python3 -I reasoning/code/2026-10-27_future-underreporting-full_implied_counts.py
python3 -I reasoning/code/2026-10-27_future-underreporting-full_handcheck.py
python3 -I reasoning/code/2026-10-27_future-underreporting-full_check.py
```

**Provenance note on this run.** An earlier attempt at this vintage was interrupted by a container
restart after writing the CSV and the scripts but before writing this note. Everything was
re-verified from scratch rather than taken on trust: `_frame.py` was re-run and its output is
**byte-identical** to the interrupted run's `frame.json`; `_model.py` was re-run and reproduced the
CSV **byte-identically**; `_sensitivity.py`, `_implied_counts.py` and `_check.py` were re-run and
pass. Two things were added at verification: the independent `_handcheck.py` of §5.6, and a
correction to one justification string in `_model.py` (an earlier draft described the providers of
the PK12 Isiro point of control in Bas-Uélé as "on strike for non-payment"; the in-repo record says
they **resigned** after two months of unpaid wages, reported for data day **2026-10-12**, i.e.
before the cohort week — it is standing context for Bas-Uélé's weak upward flow, not cohort-week
evidence, and is not counted as such). The correction is text-only; re-running the model after it
reproduced the CSV byte-identically.

---

## 2. Frame

### 2.1 Country

**DRC only.** `spread_summary.json` country record: status `active`, most recent confirmed case date
advancing daily to **2026-10-24**; cases notified during the cohort week from Ituri, Nord-Kivu,
Haut-Uélé, Tshopo and Nord-Ubangi, with 66 of 178 health zones across **eight** provinces affected.
Other countries enter only through the separate spillover forecast.

### 2.2 Week and anchor

`current_week_ending` is the latest Sunday on or before `forecast_date`: **2026-10-25**
(recomputed independently in `_check.py`, and asserted to be a Sunday). The cohort is therefore
**Mon 2026-10-19 → Sun 2026-10-25**, ISO week **2026-W43**.

`anchor_date` is the latest date on or before the cutoff on which the series reports either
cumulative confirmed cases or deaths: **2026-10-24**, carrying **9,964 / 4,841**. These are the
figures given in the task frame and they are reproduced from
`data/processed/DRC_numerical_data_daily.csv` by both `_frame.py` and, independently,
`_check.py`. Provenance in `..._metadata.json`: INSP SitRep **N°163** for data day 2026-10-24.

**The cohort REPORT week is six of seven days** — `2026-10-25` is not in the series at all
(`frame.right_truncation.cohort_report_days_missing = ["2026-10-25"]`). That matters twice: for the
cut (§2.3) and for §7's 7-day-equivalent scaling, which returns this vintage after being retired
last week.

### 2.3 Cut convention — **`cut_0 = 5`**, and this week the two readings agree

Horizon 0 is measured **as of the anchor**, the convention used in every vintage of this note:

```
cut_k = 5 + 7k  days after Monday 2026-10-19
cut_0 =  5  ->  data day Sat 2026-10-24  = the anchor
cut_1 = 12  ->  data day Sat 2026-10-31
cut_2 = 19  ->  data day Sat 2026-11-07
cut_3 = 26  ->  data day Sat 2026-11-14
cut_4 = 33  ->  data day Sat 2026-11-21
```

and `horizon_week_ending` at +k equals `current_week_ending + 7k` = 2026-11-01 / 11-08 / 11-15 /
11-22, i.e. `days_from_anchor` = 8 / 15 / 22 / 29, matching the pipeline's horizon dates exactly.

**Why this is not the judgement call it was last week.** Two readings are defensible and this week
they coincide:

1. *Anchor-based* — the latest data day carrying a cumulative total on or before the cutoff is
   **2026-10-24**, day 5 of the cohort week.
2. *Publication-based* ("reported **by** `current_week_ending`") — INSP publishes the SitRep for
   data day *D* on *D+1*: the lag is **1 day on 32 of the 33** SitReps for data days 2026-09-20 →
   2026-10-24, the single exception being data day Sunday **2026-10-11**, published Tuesday
   **2026-10-13** (`frame.insp_publication_lag`). The SitRep for data day 2026-10-24 was published
   on **Sunday 2026-10-25** (`frame.insp_publication_lag.anchor_data_day_published`), and the one
   for data day 2026-10-25 appears on 26 October, **after** `current_week_ending`. So the last
   SitRep published on or before the Sunday also carries data day 2026-10-24.

Both give `cut_0 = 5`. The model refuses to run unless the frame confirms `cut0_data_day_is_anchor`
**and** that the anchor's SitRep was published on or before `current_week_ending` — both hold.

The only remaining alternative is a **spec-literal** one: "the state of the data at the end of
Sunday 2026-10-25", treating the cohort Sunday's own occurrences as having half a day of reporting
available even though their SitRep does not exist until 26 October. That reading is published as
the **`cut0_6`** scenario (§9): cases **0.853**, deaths **0.482**. I do not take it as the base case,
because nothing dated 2026-10-25 exists in the repository and counting it would be asserting a
figure that has not been published.

**A structural floor on the headline.** Because the cohort Sunday has **−0.5 days** of delay
available at `cut_0`, its occurrences cannot be reported at horizon 0 under *any* delay shape. With
this week's occurrence weights, that alone bounds `p_0 ≤ 0.853`, i.e.
`unreported_this_week ≥ 0.147` for both metrics
(`_handcheck.json → structural_ceiling_on_p0`). The rest of the headline is the delay distribution.

### 2.4 Horizons

| horizon | horizon_week_ending | cut data day | meaning |
|---|---|---|---|
| 0 | 2026-10-25 | 2026-10-24 | already in the national totals as of the week's end |
| +1 | 2026-11-01 | 2026-10-31 | late reports arriving in week 44 |
| +2 | 2026-11-08 | 2026-11-07 | late reports arriving in week 45 |
| +3 | 2026-11-15 | 2026-11-14 | late reports arriving in week 46 |
| +4 | 2026-11-22 | 2026-11-21 | late reports arriving in week 47 |

---

## 3. Evidence

All numbers in this section are produced by `_frame.py` into `_frame.json`, from in-repo files only.

### 3.1 Daily reconstruction of the cohort week (SitReps N°158–N°163)

| data day | SitRep | new cases | community PM deaths | intra-CTE deaths | new deaths | samples analysed | positives | positivity |
|---|---|---|---|---|---|---|---|---|
| **2026-10-19** Mon | 158 | 85 | 29 | 15 | **44** | 514 | 85 | 16.5% |
| **2026-10-20** Tue | 159 | 67 | 23 | 18 | **41** | 462 | 67 | 14.5% |
| **2026-10-21** Wed | 160 | 71 *(series 61)* | 23 | 18 | **41** *(series 40)* | 580 | 71 | 12.3% |
| **2026-10-22** Thu | 161 | 51 | 12 | 18 | **30** | 545 | 51 | 9.4% |
| **2026-10-23** Fri | 162 | 60 | 31 | 15 | **46** | 450 | 60 | 13.3% |
| **2026-10-24** Sat | 163 | 88 | 26 | 12 | **38** | 512 | 88 | 17.2% |
| **cohort Mon–Sat total** | | **422** *(series 412)* | **144** | **96** | **240** *(series 239)* | **3,063** | **422** | **13.78%** |
| *2026-10-25 Sun* | *—* | *not published before the cutoff* | | | | | | |

Reconciliation against the series: 9,964 − 9,552 = **412** cases and 4,841 − 4,602 = **239** deaths
Mon–Sat. The death split closes **exactly on all six observed days** against INSP's own stated day
total (`frame.narrative_vs_series`, 6/6), and the stated day total equals the series increment on
**5 of 6** days. The single break is 21 October (§3.2).

Weekly totals from the series (`frame.weekly_totals_from_series`), all complete weeks:

| week ending | 09-13 | 09-20 | 09-27 | 10-04 | 10-11 | **10-18** |
|---|---|---|---|---|---|---|
| cases | 572 | 475 | 383 | 487 | 463 | **486** |
| deaths | 284 | 222 | 192 | 224 | 233 | **221** |

**Three essentially flat complete weeks** (487 → 463 → 486 cases; 224 → 233 → 221 deaths). The
like-for-like partial comparison is Mon–Sat against Mon–Sat: cases **389 → 412** (+5.9% on the week,
log +0.0082/day) and deaths **180 → 239** (+32.8%, log +0.0404/day). The two metrics disagree
sharply, which is why the occurrence tilt is a shrunken compromise with a widened prior (§5.4), and
why §7 shows three growth scenarios.

### 3.2 The case series is still a **laboratory-result-date** series — and the 21 October break

On **five of the six** observed cohort days the daily rise in national cumulative confirmed cases
**equals** that day's national positives (`frame.lab_identity_check`):

| data day | 10-19 | 10-20 | **10-21** | 10-22 | 10-23 | 10-24 |
|---|---|---|---|---|---|---|
| series increment | 85 | 67 | **61** | 51 | 60 | 88 |
| positives that day (INSP) | 85 | 67 | **71** | 51 | 60 | 88 |

**21 October breaks the identity in the direction opposite to a lag.** SitRep N°160 states 71 new
confirmations and 71 of 580 samples positive, yet the national cumulative rises by only 61
(9,704 → 9,765), and the same day's stated 41 deaths meet a series increment of 40. Nothing catches
up on 22, 23 or 24 October (51/51, 60/60, 88/88). Ten positives were therefore **removed from**, not
deferred into, the national count — the signature of repeat positives on already-confirmed cases
rather than of an aggregation lag. The alternative reading (a genuine one-day aggregation lag) is
priced in the **`lab_lag`** scenario of §9, not in the base case; it would raise the case headline
from 0.901 to 0.914.

Consequences for the delay model, unchanged from previous vintages:

1. There is **no national aggregation lag** between a positive result and its appearance in the
   cumulative total. The whole occurrence-to-report delay sits **upstream** of the result:
   onset → care-seeking (or death) → alert → verification → validation → investigation → specimen →
   analysis. It does not follow that the specimen→result step is zero; that step is what
   `case_specimen_to_count_median` prices.
2. The published series **never revises backwards** — monotone non-decreasing, no past data day
   restated. A reporting triangle `n_{t,d}` therefore **cannot** be formed from the repository
   (§4.1); the delay distribution is **constructed**, not fitted.
3. Deaths enter by two channels only — community deaths confirmed by post-mortem swab, and deaths
   inside a treatment centre — and the arithmetic closes exactly every day. There is no third,
   slower channel inside the routine series.

### 3.3 Magnitude of right-truncation

Two distinct truncations compound this week:

- **Report-side**: six of seven cohort report-days are in the series; Sunday 2026-10-25 is absent.
  This is the normal state for a Saturday anchor (it was absent in the 09-08 … 10-13 vintages too),
  and it is why §7's 7-day-equivalent step returns.
- **Delay-vs-window**: at `cut_0` the delay available to each occurrence day runs
  **5.5, 4.5, 3.5, 2.5, 1.5, 0.5, −0.5 days** (Mon → Sun). Against a case onset-to-publication
  median near **8.1 days** (§5.5), almost none of the week's cases can physically be in print. With
  the harmonisation channel switched off so only the routine channel contributes, the model's median
  reported share at `cut_0` is **0.117** for cases and **0.508** for deaths
  (`_sensitivity.json`, `no_batch`: `unreported_this_week` 0.883 / 0.492) — i.e. **fewer than one in
  eight** of the cohort's eventually-reported cases could be in the totals.

### 3.4 Is the week faster or slower? — throughput up, positivity down, backlog up

**Testing throughput rose again, and positivity fell** (`frame.testing`, plus the matched Mon–Sat
recomputation from the 10-20 frame):

| | W42 (Mon–Sat) | W43 (Mon–Sat) | change |
|---|---|---|---|
| samples analysed | 2,647 | **3,063** | **+15.7%** |
| mean samples/day | 441.2 | **510.5** | +15.7% |
| positives | 388 | **422** | +8.8% |
| pooled positivity | 14.66% | **13.78%** | −0.9 pt |

(On the frame's published basis — W43's six-day mean against W42's seven-day mean — the throughput
change is +13.5% and positivity 15.41% → 13.78%. Both bases say the same thing.) WHO for 19 October
reports **26 active laboratories** and combined capacity **over 5,000 samples a day** against 510.5
actually analysed, so laboratory head-room is not the binding constraint.

**But the detection chain acquired a measurable queue, and it is new.** Of the **3,124** alerts
validated as suspected cases across the six observed cohort days, **232 (7.4%)** were left
**uninvestigated on the day** (`frame.investigation`, `frame.case_side_deferral`):

| data day | 10-19 | 10-20 | 10-21 | 10-22 | 10-23 | 10-24 | week |
|---|---|---|---|---|---|---|---|
| validated as suspected | 556 | 663 | 481 | 451 | 549 | 424 | **3,124** |
| investigated | 533 | 656 | 469 | 410 | 449 | 375 | **2,892** |
| **uninvestigated** | 23 | 7 | 12 | 41 | **100** | 49 | **232** |
| investigation rate | 95.9% | 98.9% | 97.5% | 90.9% | **81.8%** | 88.4% | **92.6%** |

Against **81 of 3,654 (2.2%)** across the seven days of W42 — the queue **tripled** as a share and
moved out of Ituri: on 23 October **85 of the 100** uninvestigated suspects were in North Kivu, and
on 24 October **34 of 49**. At the week's own confirmation yield (422 confirmations per 3,124
validated = **13.51%**), 232 deferred suspects are worth about **31.3** deferred confirmations,
**7.6%** of the 412-case observed cohort, against 10.8 and 2.2% a week ago.

**Alert verification also slipped, with an explicitly named carried-over queue.** On 19 October all
**3,184** alerts in the six reporting provinces were verified and classified (100.0%). On 23 October
only **3,427 of 4,068 (84.2%)** were verified, the shortfall concentrated in North Kivu, which
carried **626 unverified of 2,074 including 972 alerts carried over from the previous day**
(`frame.national_alerts`, `frame.alert_source_sentences`). W42's worst day was a single 90.5%.

**The provincial alert table shrank through the week**: seven provinces reporting on 20 October,
five on 21–23 October, **four on 24 October**, with **Bas-Uélé, Sud-Ubangi and Tshopo** all carrying
every alert indicator as "not available" on the cut day (`frame.reporting_outages`). On 20 October
**213 of 3,856** alerts carried no definitive classification, **210 of them in Nord-Ubangi**, the
newly affected eighth province, whose samples must in any case be shipped out of the province to the
Gbadolite laboratory. Haut-Uélé's case-management data did not reach the national report on 20 or
24 October. INSP names a **strike of the community-engagement actors in the Bunia health zone** —
the epicentre's largest urban zone — as a cause of Ituri's community-engagement reporting covering
only **9 to 13 of its 28** affected health zones through the week.

**Pointing the other way**: national contact follow-up improved across the week
(77.8% → 79.7% → 84.8% → 89.1% → 88.4% → 87.1%) against 76.9–81.8% in W42, and the laboratory
identity still holds on five of six days.

**Net reading.** The short, clearing part of this deferral (most of it — the daily counts fall back
to 49 after 100 rather than accumulating) is priced as a **+2% regime factor** on every reporting-side
median. The persistent part — the provinces with no working upward flow — is priced in `q` (§5.4).

### 3.5 No backlog dump, and no daily outlier at all

Screening all 82 resolvable daily increments since 2026-08-01 (`frame.backlog_dump_screen`):

| | mean | sd | mean+2sd | mean−2sd | cohort-week increments | exceedances |
|---|---|---|---|---|---|---|
| cases | 74.44 | 16.59 | 107.62 | 41.25 | 85, 67, 61, 51, 60, 88 | **none** |
| deaths | 37.93 | 9.97 | 57.86 | 17.99 | 44, 41, 40, 30, 46, 38 | **none** |

No day in the cohort week is a high or a low outlier on either metric — a quieter week than W42,
which contained a −2sd Saturday and a rebound Sunday. **A backlog dump would show here and does
not**, which is the main argument against pushing `q` harder than §5.4 does. The day-of-week profile
since 2026-09-01 (cases/day: Mon 68.3, Tue 63.4, Wed 76.3, Thu 70.6, Fri 69.4, Sat 74.9, Sun 70.6)
is flat enough that the missing Sunday is not a systematically light day — relevant to §7, not to
the CSV.

### 3.6 Delay-shape evidence

**(a) The burial queue GREW — the death channel's physical bottleneck.** INSP's safe-burial tables
(`frame.burial`, `frame.burial_queue`):

| | 19 Oct | 20 Oct | 21 Oct | 22 Oct | 23 Oct | 24 Oct |
|---|---|---|---|---|---|---|
| North Kivu bodies swabbed | 52 | 66 | 64 | 59 | 60 | 61 |
| North Kivu burials carried over to next day | 44 | 57 | 45 | — | — | **50** |
| Ituri bodies swabbed | 86 | 53 | 50 | — | 47 | 56 |
| Ituri alerts carried in | 6 | 9 | — | 13 | 11 | 8 |

At the cut, North Kivu carried **50** safe and dignified burials over to the following day
explicitly "for lack of agreement of the families", against **40** at the W42 cut. Little's law on
the two provinces that publish a queue: North Kivu 50/60.3 = **0.83 d** (0.73 d a week ago), Ituri
9.4/58.4 = **0.16 d** (0.14 d), swab-weighted national 59.4/118.7 = **0.50 d** against **0.40 d** —
**+25%**. At the week's confirmation rate per body swabbed (132 community post-mortem confirmations
per 595 bodies swabbed on the five days both provinces publish = **22.18%**), the queue at the cut
holds about **13.2** expected confirmed community deaths, **5.5%** of the 239-death observed cohort,
against 8.3 and 3.8% a week ago.

**(b) The refusal tail also grew — and it is not a queue that clears on a fixed service rate.**
Ituri could not swab **18 of 104**, **18 of 71** and **20 of 70** bodies on 19–21 October; its burial
completion ran **58.6–73.9%**; and resistance is recorded at **Bambu, Mangala, Fataki and Mandima**
on the cut day itself (22 of 78 alerts not carried out, 28.2%). Haut-Uélé records two families
refusing both the burial and the swab at Isiro on 19 October and community resistance at Boma
Mangbetu and Legu on 22 October. Bas-Uélé carried out **no safe burial at all** on its alerts of
19 October, with "weak upward reporting of community-death alerts" listed again among its
challenges.

**(c) A security event on the cut day, bearing on the right tail.** A nurse was killed and a teacher
wounded by a machete-wielding mob at **Bafwasende (Tshopo) on 24 October 2026**; responders are
sheltering at the general hospital under police guard and the army briefly deployed
(Reuters copy carried by ThePrint and Al Jazeera, both 2026-10-26; Radio Okapi 2026-10-25;
actualite.cd 2026-10-26 — all held in-repo in `other_findings_summary.json`, all published before
the cutoff). Tshopo in addition transmitted **no alert data at all** for 24 October.

**(d) Week +1's reporting environment is degraded for the whole week, not for a day.** North Kivu's
military governor announced a package of 13 measures on **19 October**: a ban on concerts and other
public gatherings (extended by circular to sports competitions and political demonstrations) and a
**four-passenger rule** per vehicle, which has raised fares **33–67%** on routes out of Butembo
(Radio Moto, 2026-10-21 and 2026-10-22, in-repo). North Kivu holds about a quarter of cumulative
cases. This lengthens care-seeking and the movement of teams and specimens.

### 3.7 Composition of the cohort week

| | W40 *(6 d)* | W41 | W42 | **W43 *(6 d)*** | 2-week pooled (W42+W43) |
|---|---|---|---|---|---|
| post-mortem share of confirmations `w_pm` | 0.3403 | 0.3391 | **0.2772** | **0.3412** | **0.3069** |
| intra-treatment-centre share of deaths `w_cte` | 0.3105 | 0.3262 | 0.3891 | **0.4000** | **0.3948** |

`w_pm`: W42's 0.277 now looks like the outlier of four weeks rather than a new level — three of the
four readings sit near 0.34. `w_cte` has now risen in **three consecutive weeks**, which the
previous vintage could not say.

**Both readings rest on six days, and last week proved that is dangerous.** The 2026-10-13 vintage
read `w_cte` off six W41 days at 0.3617; the complete W41 value is **0.3262** — the Sunday moved it
3.5 points *in the opposite direction*. (W40's reading above is itself a six-day one.) So neither
share is set at its cohort value: each is set **between** the partial cohort week and the pooled /
last-complete value, and both Beta priors are **widened** for the partial-week risk (§5.4).

### 3.8 Independent cross-checks on the series

- **WHO weekly external situation report 23**, data as of **19 October 2026**, reports cumulative
  **9,637 / 4,646** and **1,466 confirmed cases / 692 confirmed deaths** over 29 September –
  19 October. The in-repo series gives **exactly** 9,637 / 4,646 at 2026-10-19 and exactly
  1,466 / 692 over the same window (`frame.who_cross_check.agrees_with_series = true`). **This
  resolves the previous vintage's uncertainty #10** (no independent weekly cross-check available).
- **GOV.UK week-39 outbreak monitoring** gives 8,116 / 3,924 as of 27 September 2026; the series
  carries exactly 8,116 / 3,924 at that data day (§1.2).
- **The "five circulating national totals" item** (in-repo `other_findings_summary.json`, 23–26
  October) flags Reuters at 9,964, Radio Moto at 9,816 / 4,757 / 2,635, Al Jazeera at ">9,800 cases
  and >4,700 deaths", AFP at ">9,700 cases, >4,600 deaths" and AP at "at least 4,000 deaths".
  **Every one of the specific figures matches a specific data day of the in-repo series** — 9,964 /
  4,841 is data day 24 October; 9,816 / 4,757 / 2,635 is data day **22 October exactly**, including
  the recoveries column. So the apparent discrepancy is **publication vintage lag, not a conflicting
  count**, and there is no disagreement with the reference series to report.

---

## 4. What the permitted evidence does **not** let me assess

1. **No reporting triangle, therefore no fitted delay.** The series is report-date and never revises
   backwards (§3.2), so `n_{t,d}` cannot be formed and the delay distribution cannot be estimated
   from the data. It is **constructed** from individual-level anchors and checked against them
   (§5.5). This is the single largest epistemic limitation of this deliverable.
2. **No occurrence-date denominator, ever.** The repository publishes no onset-date or
   date-of-death line list, so the week-43 cohort is never directly observable and this forecast
   **cannot be scored ex post**, now or later. §8.1 scores only what *is* observable.
3. **Specimen turnaround is not measured.** Samples analysed and positives are published daily;
   the time from collection to result is not. The `case_specimen_to_count` component rests on the
   laboratory identity (§3.2) plus the capacity head-room, not on a measured turnaround.
4. **The 21 October 10-case break cannot be resolved** (§3.2). Removal and deferral are observably
   different only if a later catch-up appears; none did within the window, which favours removal but
   does not prove it.
5. **Sub-national delays are averaged away.** The national series is the only one with a daily
   cumulative; Ituri (72.2% of cumulative cases), North Kivu, and the silent peripheral provinces
   certainly have different delay distributions, and the model carries one national mixture.
6. **Report-day-of-week effects are not modelled.** The profile is flat enough (§3.5) that this is
   second-order, but the cut falls on a Saturday that was the week's highest case day (88).
7. **No independent nowcast exists to benchmark against** (§1.2): the targeted search returned none
   for this outbreak for October 2026, for the second consecutive week.
8. **Mobility data are 12 weeks stale** and carry no cohort-week reporting signal.
9. **Whether the investigation backlog is a level shift or a one-week spike** is unknowable from one
   week of data; §11 ranks it as the main live uncertainty.
10. **Operational biological/clinical content was excluded by design** and nothing in this note
    depends on it.

---

## 5. Model

### 5.1 Why an analytic single-week nowcast rather than a fitted triangle

Because no triangle exists (§4.1). The estimator follows the Höhle/an der Heiden formulation —
treat `p_k` as a **right-truncated delay CDF** evaluated at the cut, not as an empirical completion
ratio — with the McGough *et al.* decomposition of occurrence intensity × delay PMF, and the
van de Kassteele shape constraints (unimodal in delay, effectively zero beyond a maximum delay),
which the lognormal components satisfy by construction.

### 5.2 Estimator

Per metric and per Monte-Carlo draw (400,000 draws, seed 20261027):

```
p_k = (1 - q) * E_u[ F_routine(cut_k - u + 0.5) ]  +  q * Hcum_k

unreported_this_week    = 1 - p_0
late_report_fraction_+k = p_k - p_{k-1}
still_unreported_+k     = 1 - p_k
```

with `u = 0 (Mon 2026-10-19) … 6 (Sun 2026-10-25)`, occurrence-day weights `w_u ∝ exp(r u)`, and the
+0.5-day double-interval-censoring continuity correction of Park *et al.* The coherence identities
therefore hold **exactly on every draw** (asserted at `atol = 1e-9` inside `_model.py`); the
published numbers are **marginal quantiles** of that joint distribution.

Two channels are mixed. `F_routine` is the routine surveillance pathway. `q` is the share of the
eventually-reported cohort that reaches the national total only through DHIS2 cleaning / provincial
reconciliation — a **batch** channel with no mass at lag 0 and its own weekly timing `H` over
(+1, +2, +3, +4, >+4).

### 5.3 Routine delay distributions

**Cases** — a mixture of a living channel and a post-mortem channel, weighted by `w_pm`:

- living: onset → specimen (lognormal, median anchored at **4.4 d**, log-sd 0.19, clipped to the
  NEJM 95% CrI on the median **[3.0, 7.8]**, component sd-log U(0.72, 1.05) so the component mean
  sits near the NEJM mean of 7.4 d), convolved (Fenton–Wilkinson) with specimen → national count
  (median U(0.55, 1.80) d, sd-log U(0.50, 0.95));
- post-mortem: onset → death (median U(7.2, 9.6) d, sd-log U(0.45, 0.75) — **biological, and the one
  component NOT scaled by the regime factor**; WHO's 1,052-death analysis gives a median of 8 days,
  Nash *et al.* pool 9.3 d), convolved with death → post-mortem result.

**Deaths** — a mixture weighted by `w_cte`:

- intra-treatment-centre: death → report, median U(0.35, 1.00) d — same-day to next-day, because the
  community/intra-CTE split closes against INSP's own stated day total on **6 of 6** observed days;
- community: death → post-mortem result, median **U(1.85, 4.40) d**, sd-log U(0.70, 1.12) — the
  shared physical channel, raised and widened this week (§5.4 item 5).

All reporting-side medians are multiplied by a **system-wide timeliness regime factor**
`g ~ LogNormal(0.020, 0.150)` clipped to [0.68, 1.50] (median 1.020, 90% 0.797–1.305). The
onset→death component is excluded from `g` because it is biology, not reporting.

### 5.4 The judgement calls, and what each rests on

Every entry below is a named `PARAMS` key in `_model.py` carrying its justification string and its
2026-10-20 value; the isolated effect of each is the corresponding `*_as_prev` scenario in §9.

| # | parameter | 10-20 → **10-27** | rests on | isolated effect |
|---|---|---|---|---|
| 1 | `cut0_offset_days` | 6 → **5** | both readings agree on data day 2026-10-24 (§2.3) | the dominant arithmetic difference vs last week's published number |
| 2 | `regime_log_mean` | 0.00 → **+0.020** | the 7.4%-vs-2.2% investigation deferral and the 84.2% verification day, **offset** by +15.7% throughput and falling positivity (§3.4) | cases 0.898 → 0.901; deaths 0.582 → 0.585 |
| 3 | `w_pm_mean` / `conc` | 0.300 / 27 → **0.320 / 25** | set between W43's 0.341 and the two-week pooled 0.307; prior widened because the share reversed 6 points within a week and this reading is six days (§3.7) | cases 0.898 → 0.901 (**slower**) |
| 4 | `w_cte_mean` / `conc` | 0.370 / 22 → **0.390 / 18** | set between the last **complete** week (0.3891) and the partial cohort week (0.4000); three-week rising trend; prior widened for the 3.5-point partial-week error measured at 10-13 (§3.7) | deaths 0.592 → 0.585 (**faster**) |
| 5 | `death_to_pm_result_median` / `sdlog` | U(1.8, 4.1) / U(0.68, 1.08) → **U(1.85, 4.40) / U(0.70, 1.12)** | last vintage's explicit **hold is released**: queue and refusal tail now move the **same** way (§3.6a, b). Central anchor 2.95 → 3.125 d (+5.9%), of which the regime factor supplies +2%, so the burial-channel-specific increment is ≈ +3.9% against a measured +25% queue growth on a queue that is ~0.5 d of a ~3 d interval (+3.3%). Asymmetric widening prices the fatter refusal tail and the Bafwasende withdrawal | deaths 0.578 → 0.585 |
| 6 | `q_cases_mean` | 0.140 → **0.150** | the persistent part of §3.4's backlog: 31.3 deferred confirmations (7.6% of the cohort) concentrated in North Kivu, the alert table shrinking 7 → 4 provinces, 210 unclassifiable Nord-Ubangi alerts, the Bunia strike, Haut-Uélé's missing case-management days. **Down-weighted** by: no backlog dump, throughput up, laboratory identity holding 5/6, contact follow-up improving. Upper anchor unchanged: WHO's 26 July reconciliation added 272 of 839 cases = **32.4%** | cases `still_+4` 0.056 → 0.058 |
| 7 | `q_deaths_mean` | 0.165 → **0.180** | last vintage's hold released; higher than cases because WHO's same reconciliation added 174 of 470 deaths = **37.0%** and retrospective death corrections recur. Driven by the grown burial queue (13.2 expected confirmed deaths, 5.5% of the cohort), the four-province refusal tail, and Bafwasende + Tshopo's silent cut day | deaths `still_+4` 0.044 → 0.048 |
| 8 | `H_cases` | (0.27, 0.26, 0.17, 0.11, 0.19) → **(0.25, 0.27, 0.17, 0.11, 0.20)** | 0.02 off +1 into +2 for a week-+1 environment degraded for the **whole week** (§3.6d), 0.01 more beyond +4 for the zones with no working upward flow | cases `still_+4` 0.056 → 0.058 |
| 9 | `H_deaths` | (0.19, 0.23, 0.19, 0.13, 0.26) → **(0.18, 0.22, 0.19, 0.13, 0.28)** | 0.02 into >+4: the standing burial queue is attributed to families' refusal, which does not clear on a fixed service rate | deaths `still_+4` 0.045 → 0.048 |
| 10 | `occurrence_tilt_r` mean / sd | +0.001 / 0.022 → **+0.010 / 0.030** | the two metrics' Mon–Sat readings are 0.032/day apart (§3.1); the death reading is shrunk because 180 deaths is a noisy base and because a positive tilt *raises* the headline | nil to three decimals (`flat_growth`: 0.899 / 0.581) |
| — | every case-side routine-delay parameter (`case_onset_to_specimen_*`, `case_specimen_to_count_*`, `onset_to_death_*`, `cte_death_to_report_*`, `regime_log_sd`, `regime_clip`) | **unchanged** | their anchors (NEJM, Ebengo, WHO, Nash) did not move, and the week's measured short deferral is carried by the regime factor so the anchors stay pinned to their citations | — |

### 5.5 Calibration

**(a) Against the NEJM onset→sample statistic.** The living channel's onset→specimen median draws to
**4.49 d** (point 4.8, 95% CrI 3.5–7.8). The *pooled* case-side onset→specimen quantity, which mixes
in the post-mortem channel's whole onset-to-death interval, is **7.19 d** — necessarily longer, and
the reason the pooled figure must not be compared with NEJM's 4.8 directly.

**(b) Against this outbreak's own direct onset→REPORT measurement.** Ebengo *et al.*'s
Gamma(5.335, 0.620) has mean **8.605 d**, median **8.074 d**. The model's marginal case delay has
median **8.08 d** — agreement to **0.01 d** — with mean 10.59 d. The two differ in shape: the model's
body is slower in the first three days (CDF at 3.5 d: 0.169 vs 0.049) and its tail fatter (at
14.5 d: 0.774 vs 0.928). Taking the gamma literally is the **`ebengo_shape`** scenario of §9
(headline **0.957**, `still_+4` **0.025**): more missing now, recovered faster. The gap between the
two is the honest width of the case headline and is why the 90% band runs 0.830–0.950.

**(c) Against the external delay range.** The model's case marginal (median 8.1 d, mean 10.6 d) sits
between epiforecasts' Isiro-based ~4 d prior and Akhmetzhanov *et al.*'s 11.6 d mean for North Kivu
2018–19 / Tariq *et al.*'s terminal 11.9 d — i.e. inside the DRC-EVD literature range, nearer its
slow end, which is where a system with a named, growing investigation backlog belongs.

**(d) Deaths.** Marginal median **1.67 d**, mean 3.37 d — same-day/next-day treatment-centre deaths
mixed with a community post-mortem channel whose central anchor is 3.1 d. Of the deaths announced in
the cohort week, the model implies about **45%** occurred in that same week (§7), consistent with a
~1.7-day median against a seven-day window.

### 5.6 An independent hand-check of the headline

`_handcheck.py` reproduces every `p_k` from three quantities only — the tabulated marginal delay
CDF, the cut, and `q`/`H` — using **log-linear interpolation** rather than the model's own lognormal
evaluation, i.e. a different numerical route. For cases at `cut_0 = 5`:

| occurrence day *u* | Mon 0 | Tue 1 | Wed 2 | Thu 3 | Fri 4 | Sat 5 | Sun 6 |
|---|---|---|---|---|---|---|---|
| delay available (d) | 5.5 | 4.5 | 3.5 | 2.5 | 1.5 | 0.5 | **−0.5** |
| `F(t)` cases | 0.326 | 0.256 | 0.169 | 0.091 | 0.028 | 0.001 | **0** |
| weight `w_u` | 0.1386 | 0.1400 | 0.1414 | 0.1428 | 0.1443 | 0.1457 | 0.1472 |

Weighted sum **0.1221**, × (1 − q = 0.85) = **0.1038** against the model's median `p_0` of
**0.0990** — a Jensen gap of 0.005, well inside the 0.02 tolerance. For deaths the same arithmetic
gives **0.4147** against **0.4145**. Every one of the ten `p_k` values reproduces within **0.011**
(`_handcheck.json`), and `_check.py` asserts it.

---

## 6. Results

### 6.1 Cumulative reported share of the week-43 cohort, `p_k` (medians)

| series | p_0 | p_+1 | p_+2 | p_+3 | p_+4 |
|---|---|---|---|---|---|
| DRC cases | **0.099** | 0.518 | 0.776 | 0.890 | 0.942 |
| DRC deaths | **0.415** | 0.792 | 0.878 | 0.924 | 0.952 |

### 6.2 The conditional weekly delay PMF (this *is* the delay distribution)

| series | lag 0 | +1 | +2 | +3 | +4 | >+4 |
|---|---|---|---|---|---|---|
| **DRC cases** | **0.099** | 0.416 | 0.254 | 0.112 | 0.050 | **0.058** |
| **DRC deaths** | **0.415** | 0.372 | 0.080 | 0.041 | 0.022 | **0.048** |

Read: of the week-43 cases that will ever be confirmed, about **10%** are in that week's own totals,
**42%** arrive in the first following week, and about **6%** take longer than four weeks. Deaths
report on time **4.2× more often** (42%) because intra-treatment-centre deaths enter the same day's
table and community post-mortem confirmations follow within a couple of days — but their residual
tail is the harder one, because it is retrospective **attribution** and a **physical queue of
bodies** rather than laboratory confirmation. A lag-0 case completeness of 0.10 sits near the low
end of the NobBS case studies (~4% for dengue in Puerto Rico; >80% for US ILI), which is where a
system with an ~8-day onset-to-publication median, a six-day observation window and a seventh day
not yet published belongs.

### 6.3 Deliverable fractions — medians and 90% intervals (full 10%…90% bands in the CSV)

**Cases**

| quantity | horizon | week ending | median | 90% interval |
|---|---|---|---|---|
| `unreported_this_week` | 0 | 2026-10-25 | **0.901** | 0.830 – 0.950 |
| `late_report_fraction` | +1 | 2026-11-01 | 0.416 | 0.335 – 0.493 |
| `late_report_fraction` | +2 | 2026-11-08 | 0.254 | 0.194 – 0.315 |
| `late_report_fraction` | +3 | 2026-11-15 | 0.112 | 0.072 – 0.160 |
| `late_report_fraction` | +4 | 2026-11-22 | 0.050 | 0.027 – 0.086 |
| `still_unreported_fraction` | +1 | 2026-11-01 | 0.482 | 0.356 – 0.605 |
| `still_unreported_fraction` | +2 | 2026-11-08 | 0.224 | 0.141 – 0.324 |
| `still_unreported_fraction` | +3 | 2026-11-15 | 0.110 | 0.059 – 0.183 |
| `still_unreported_fraction` | **+4** | 2026-11-22 | **0.058** | 0.026 – 0.112 |

**Deaths**

| quantity | horizon | week ending | median | 90% interval |
|---|---|---|---|---|
| `unreported_this_week` | 0 | 2026-10-25 | **0.585** | 0.467 – 0.702 |
| `late_report_fraction` | +1 | 2026-11-01 | 0.372 | 0.296 – 0.446 |
| `late_report_fraction` | +2 | 2026-11-08 | 0.080 | 0.037 – 0.144 |
| `late_report_fraction` | +3 | 2026-11-15 | 0.041 | 0.014 – 0.097 |
| `late_report_fraction` | +4 | 2026-11-22 | 0.022 | 0.006 – 0.069 |
| `still_unreported_fraction` | +1 | 2026-11-01 | 0.208 | 0.106 – 0.340 |
| `still_unreported_fraction` | +2 | 2026-11-08 | 0.122 | 0.054 – 0.231 |
| `still_unreported_fraction` | +3 | 2026-11-15 | 0.076 | 0.029 – 0.163 |
| `still_unreported_fraction` | **+4** | 2026-11-22 | **0.048** | 0.016 – 0.119 |

**Coherence.** The identities hold **exactly on every draw**. The published numbers are **marginal
quantiles**, and quantiles do not add, so the medians satisfy them only approximately: cases
0.416 + 0.254 + 0.112 + 0.050 + 0.058 = 0.890 against `unreported_this_week` 0.901 (residual
**−0.011**); deaths 0.372 + 0.080 + 0.041 + 0.022 + 0.048 = 0.563 against 0.585 (residual
**−0.022**). At **every** quantile level `still_unreported` is non-increasing in *k* and no larger
than `unreported_this_week`, which is automatic because those inequalities hold draw by draw.

**Speed of backfill.** Four weeks recover **0.901 − 0.058 = 0.843** of the cohort's cases — **94%**
of everything the delay will ever return — and **0.585 − 0.048 = 0.537** of the deaths, **92%**. For
cases the missing mass roughly halves each week for two weeks (0.901 → 0.482 at +1 → 0.224 at +2);
for deaths almost two-thirds of the recovery happens in the **first** following week
(0.585 → 0.208), after which the residual decays slowly because what remains is attribution and a
refusal-driven burial queue, not laboratory confirmation.

---

## 7. Implied late counts (context only — the deliverable is fractions)

From `_implied_counts.py`. The volume *announced* in a reporting week draws on several occurrence
weeks, so with a weekly cohort `C` growing at log rate `ρ` per week and the §6.2 PMF `f_j` (the >+4
mass placed at 5.5 weeks), `announced_W = C_W · Σ_j f_j e^{−ρ j}`, hence `C_W = announced_W / S`.

**The 7-day-equivalent step returns this vintage, and it is the step that has historically missed.**
The 2026-10-13 vintage under-projected W41 by 7.7% using a **six-week** mean Mon–Sat share, the
third consecutive miss in the same direction, always because the Sunday carried more than that
window implied. The two realised Sundays since then confirm it: Mon–Sat shares of **0.8099** (W41)
and **0.8004** (W42) for cases, **0.8069** and **0.8145** for deaths, against a six-week mean of
0.8552 / 0.8463. **So the central rule here is the TWO-week share**, not the six-week one:

| completion rule | Mon–Sat share (cases / deaths) | 7-day-equivalent announced |
|---|---|---|
| **two-week share (central)** | 0.8052 / 0.8107 | **511.7 / 294.8** |
| six-week share | 0.8552 / 0.8463 | 481.8 / 282.4 |
| flat Sunday (7/6) | 0.857 / 0.857 | 480.7 / 278.8 |

| ρ (per week) | | cohort | on time | +1 | +2 | +3 | +4 | after +4 |
|---|---|---|---|---|---|---|---|---|
| **+0.070 (model's own tilt — central)** | cases | **578** | 58 | 243 | 149 | 65 | 29 | 34 |
| | deaths | **316** | 134 | 120 | 26 | 13 | 7 | 16 |
| +0.057 cases / +0.284 deaths (Mon–Sat week on week) | cases | 566 | 57 | 238 | 145 | 64 | 28 | 33 |
| | deaths | 372 | 158 | 141 | 31 | 15 | 9 | 18 |
| 0 (flat) | cases | 512 | 51 | 216 | 132 | 58 | 26 | 30 |
| | deaths | 295 | 125 | 112 | 24 | 12 | 7 | 15 |

On the central row, about **243 + 149 + 65 + 29 = 486 cases** and **120 + 26 + 13 + 7 = 166 deaths**
of the week-43 cohort are expected to arrive as late reports over the four weeks to 2026-11-22, with
about **34 cases** and **16 deaths** arriving later still. **The CSV fractions do not depend on `ρ`,
on the completion rule, or on any number in this section.**

**Three cross-checks against directly measured quantities.**
- The **13.2** confirmed community deaths estimated to be sitting in the burial queue at the cut
  (§3.6a) are **7.9%** of the 166 late deaths the model expects over +1…+4 — consistent with the
  model putting **72%** of the deaths' late mass at +1, since that queue is ~0.5 d deep on a service
  rate of ~119 bodies/day and the rest of the late mass is attribution, not queueing.
- The **31.3** confirmations estimated to be deferred by the investigation backlog (§3.4) are
  **6.4%** of the 486 late cases — the right order for a deferral whose daily counts fall back
  rather than accumulate, against a delay dominated by the onset→specimen interval.
- Of the deaths announced in the cohort week, the model says about **45%** are deaths that occurred
  in that same week, against 55% a week ago — the arithmetic consequence of one fewer report-day
  plus a slightly slower post-mortem channel.

---

## 8. Comparison with the 2026-10-20 vintage, and what changed

### 8.1 What the series has since revealed — five ex-post tests

The deliverable itself **cannot** be scored (§4.2). Five things *are* now observable, and three of
them are direct tests of judgements the previous note flagged.

**1. No backward revision; last week's arithmetic stands.** 2026-10-18 is still 9,552 / 4,602 and
2026-10-11 still 9,066 / 4,381 in the re-synced file; the series is monotone throughout. The W42
cohort total of 486 / 221 the previous note used has not moved. *Changed in response:* nothing —
this is the assumption of §3.2 item 2 holding for a fifth consecutive week.

**2. The investigation backlog — previous uncertainty #5 — did NOT clear. It tripled and moved
province.** The previous note wrote: *"If it persists or grows, `q_cases` is still too low; if it
clears, 0.140 is a little high."* It grew from **81 of 3,654 (2.2%)** validated suspects left
uninvestigated across seven W42 days to **232 of 3,124 (7.4%)** across six W43 days, and its locus
moved from Ituri to North Kivu (85 of 100 on 23 October, 34 of 49 on 24 October), alongside 972
alerts carried over unverified in that province. *Changed in response:* `q_cases` raised by **twice**
last week's step, 0.140 → **0.150**, and the short, clearing part of the same deferral priced
separately in the regime factor (0.000 → +0.020), the first time that factor has moved off neutral
in this series of vintages.

**3. The burial queue vs refusal tail — previous uncertainty #6 — stopped offsetting.** The previous
note deliberately **held** `death_to_pm_result` because the queue was shrinking while refusals grew.
This week both move the same way: the queue grew (swab-weighted Little's-law 0.40 → **0.50 d**;
North Kivu's carry-over 40 → **50** bodies at the cut) **and** the refusal tail grew across four
provinces, with a killing at Bafwasende on the cut day. *Changed in response:* the hold is released
— `death_to_pm_result_median` U(1.8, 4.1) → **U(1.85, 4.40)**, sd-log widened asymmetrically — and
`q_deaths` raised 0.165 → **0.180**.

**4. The North Kivu "Stop Ebola" day of 19 October — previous uncertainty #9 — did NOT degrade
reporting, and that is a mark against the lever I used for it.** The previous note shifted 0.01 of
batch mass from +1 to +2 for it. 19 October is now observed: **85** confirmations (the week's
second-highest day), **514** samples analysed (its highest until the 21st), and **3,184** alerts
notified of which **100.0%** were verified and classified — the single best verification day of the
cohort week. *Changed in response:* I examined this week's larger 0.02 `H_cases` shift on the same
grounds and **kept it**, but only because the evidence is different in kind — not a one-day event but
a province-wide package of movement restrictions running through the whole of week +1, three
provinces silent on the cut day, and a withdrawal of responders at Bafwasende. The reader should
know that the last time this lever was moved the feared effect did not materialise, and that the
lever is nearly inert anyway: `H_as_prev` moves `still_+4` by **0.002** for cases.

**5. The missing weekly cross-check — previous uncertainty #10 — is resolved, and the series
passes.** WHO's weekly external situation report 23 (data as of 19 October) reproduces the in-repo
series **exactly** on four independent quantities (§3.8), and the GOV.UK week-39 summary reproduces
it exactly at 27 September. *Changed in response:* the previous note's caveat that W41/W42 rested on
the INSP series alone is withdrawn.

**6. The partial-week completion step returns, and uses the lesson rather than the old rule.** The
previous vintage retired the step because its week was complete; this week's cohort week is six of
seven days, so it is needed again. Instead of the six-week mean share that missed three times
running, §7 uses the **two-week** share (0.805 / 0.811), which raises the 7-day-equivalent announced
volume to 511.7 / 294.8 rather than 481.8 / 282.4. This affects §7 only, never the CSV.

### 8.2 Architecture check

Running this vintage's model with **every** judgement call — including the cut — reset to its
2026-10-20 value (`_sensitivity.py`, scenario `ALL_as_prev`, 120,000 draws) returns cases
`unreported_this_week` **0.842** / `still_+4` **0.048** and deaths **0.461** / **0.039**, against
that vintage's published **0.842 / 0.048** and **0.462 / 0.039**. Reproduced to Monte-Carlo noise.
The machine is unchanged, so the entire movement in this week's numbers is attributable to the named
parameter updates of §5.4 and not to a code change.

### 8.3 Side by side, and what moved

| | lag 0 | +1 | +2 | +3 | +4 | >+4 | ⇒ `unreported_this_week` | ⇒ `still_+4` |
|---|---|---|---|---|---|---|---|---|
| cases, 2026-10-20 **published** (`cut_0`=6) | 0.158 | 0.421 | 0.223 | 0.095 | 0.042 | 0.048 | 0.842 | 0.048 |
| cases, 2026-10-20 at `cut_0`=5 (**matched**) | 0.108 | 0.430 | 0.249 | 0.106 | 0.046 | 0.051 | **0.892** | **0.051** |
| **cases, this vintage, published (`cut_0`=5)** | **0.099** | 0.416 | 0.254 | 0.112 | 0.050 | **0.058** | **0.901** | **0.058** |
| cases, this vintage at `cut_0`=6 (last week's convention) | — | — | — | — | — | — | 0.853 | 0.055 |
| deaths, 2026-10-20 **published** (`cut_0`=6) | 0.538 | 0.281 | 0.066 | 0.034 | 0.019 | 0.039 | 0.462 | 0.039 |
| deaths, 2026-10-20 at `cut_0`=5 (**matched**) | 0.433 | 0.377 | 0.074 | 0.036 | 0.020 | 0.040 | **0.567** | **0.040** |
| **deaths, this vintage, published (`cut_0`=5)** | **0.415** | 0.372 | 0.080 | 0.041 | 0.022 | **0.048** | **0.585** | **0.048** |
| deaths, this vintage at `cut_0`=6 (last week's convention) | — | — | — | — | — | — | 0.482 | 0.048 |

**Against the published headline the case number rose 5.9 points and the death number 12.3 — but
most of that is the cut moving back from 6 to 5.** Decomposing: holding this week's parameters and
putting the cut back at 6 gives 0.853 / 0.482, so the convention accounts for **+0.048** of the case
move and **+0.103** of the death move, leaving **+0.011** and **+0.020** of genuine change. The
matched-cut comparison agrees: **+0.009** for cases (0.892 → 0.901) and **+0.018** for deaths
(0.567 → 0.585).

**`still_+4`, which is invariant to the convention, is the number to compare across vintages, and it
moved more than usual: +0.007 for cases (0.051 → 0.058) and +0.008 for deaths (0.040 → 0.048).** That
is the real signal of the week — a **slower tail**, driven almost entirely by the two `q` increases
and the `H` reweighting, i.e. by the backlog evidence of §3.4 and §3.6 rather than by anything in the
routine delay. Across the three previous vintages `still_+4` ran 0.053 → 0.049 → 0.048 for cases
and 0.039 → 0.040 → 0.039 for deaths — week-on-week moves of at most 0.004, and never on both
metrics in the same direction. This is the first vintage in which the persistent-backlog channel
moved materially on both metrics at once.

---

## 9. Sensitivity (`_sensitivity.json`, 120,000 draws per scenario)

Medians of `unreported_this_week` / `still_+4`:

| scenario | cases | deaths |
|---|---|---|
| **base (`cut_0` = 5, both readings agree)** | **0.901 / 0.058** | **0.585 / 0.048** |
| `cut0_6` — the spec-literal "end of Sunday" reading; also last week's convention | 0.853 / 0.055 | 0.482 / 0.048 |
| `cut0_4` — a notional day less | 0.939 / 0.061 | 0.684 / 0.049 |
| `fast_cases` — onset→specimen anchor 25% lower | 0.875 / 0.051 | — |
| `slow_cases` — onset→specimen anchor 25% higher | 0.921 / 0.067 | — |
| `lab_lag` — 21 October read as a genuine aggregation lag (§3.2) | 0.914 / 0.059 | — |
| `no_batch` — harmonisation channel off (q = 0) | 0.883 / 0.034 | 0.492 / 0.004 |
| `big_batch` — harmonisation channel doubled | 0.919 / 0.080 | 0.678 / 0.095 |
| `flat_growth` — no occurrence tilt | 0.899 / 0.058 | 0.581 / 0.048 |
| `regime_as_prev` — regime back at neutral | 0.898 / 0.057 | 0.582 / 0.048 |
| `w_pm_as_prev` — post-mortem share back at 0.300 | 0.898 / 0.057 | — |
| `w_cte_as_prev` — intra-CTE share back at 0.370 | — | 0.592 / 0.049 |
| `q_as_prev` — q back at 0.140 / 0.165 | 0.900 / 0.056 | 0.578 / 0.044 |
| `H_as_prev` — batch timing back at last week's | 0.901 / 0.056 | 0.586 / 0.045 |
| `death_pm_as_prev` — burial channel back at U(1.8, 4.1) | — | 0.578 / 0.047 |
| `tilt_as_prev` — tilt back at +0.001/day | 0.899 / 0.058 | 0.581 / 0.048 |
| `ALL_as_prev` — every parameter *and the cut* at its 2026-10-20 value | 0.842 / 0.048 | 0.461 / 0.039 |
| **`ebengo_shape`** — case routine delay replaced by Gamma(5.335, 0.620) | **0.957 / 0.025** | — |

The **cut convention** remains the largest lever (−4.8 / +3.8 points for cases, −10.3 / +9.9 for
deaths) — but this week it is **not a judgement call**, because both defensible readings land on the
same data day and only the spec-literal reading differs (§2.3). The **delay shape**
(`ebengo_shape`) is the second largest and is a genuine open question: this outbreak's own
early-phase onset→report gamma would put the case headline at **0.957** with `still_+4` of only
0.025 — much more missing now, recovered much faster. The **harmonisation channel** again matters
far more for deaths than for cases: switching it off drives the death `still_+4` to **0.004**, the
clearest statement that the death tail at +2…+4 is *attribution and a burial queue*, not laboratory
confirmation. Note that no single parameter **update made this week** moves either headline by more
than **0.007** (the largest are `w_cte`, `q` and the burial channel, all on deaths); the week's
movement is the *accumulation* of seven small, same-signed updates, which is why §8.3 decomposes it
rather than attributing it to one lever.

---

## 10. Self-check

`python3 -I reasoning/code/2026-10-27_future-underreporting-full_check.py` →
**1,184 checks, PASSED (0 failures)**.

- header matches exactly
  `forecast_date,anchor_date,current_week_ending,country,metric,quantity,horizon,horizon_week_ending,lo90,lo80,lo70,lo60,lo50,lo40,lo30,lo20,lo10,median,hi10,hi20,hi30,hi40,hi50,hi60,hi70,hi80,hi90`
- **18 rows**, 9 per metric (1 + 4 + 4); exactly the required set of (metric, quantity, horizon)
  keys, no duplicates; **row ordering identical to `forecasts/future_underreporting/2026-10-20_full.csv`**
  (asserted by reading that file)
- `forecast_date` 2026-10-27, `anchor_date` **2026-10-24** and `current_week_ending` **2026-10-25**,
  the latter two **recomputed independently** from `DRC_numerical_data_daily.csv`; `country` = DRC on
  every row
- anchor values recomputed independently from the processed CSV: **9,964 / 4,841**
- `horizon` = `0` only for `unreported_this_week` and `+1`…`+4` otherwise; `horizon_week_ending` =
  `current_week_ending + 7k` on every row (2026-10-25, 11-01, 11-08, 11-15, 11-22), and
  `days_from_anchor` = 8 / 15 / 22 / 29 at +1…+4 as the task frame specifies
- every value in **[0, 1]** and written to **3 decimal places**
- ordering `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90` on all 18 rows
- coherence identities hold **exactly on every Monte-Carlo draw** (asserted at `atol = 1e-9`) and
  within **0.022** on the medians; the check prints each residual
- `still_unreported` non-increasing in *k* and ≤ `unreported_this_week` at **all 19** quantile levels
  for both metrics
- frame reconciles with the in-repo series: 6 of 7 cohort report-days observed and the missing one
  is 2026-10-25; the death split closes 6/6 against INSP's own day total; the laboratory identity
  holds on 5/6 and the sixth is a **10-positive break in the non-lag direction**; no backlog-dump
  exceedance on either metric; cohort week Mon–Sat totals 412 / 239; the 10-07/10-08 gap rows carry
  no cumulative value and the week-41 total across them is still exactly 463; `cut_0`'s data day is
  the anchor **and** its SitRep was published on or before `current_week_ending`
- the **hand-check** reproduces all ten `p_k` from the tabulated delay CDF by a different numerical
  route, within 0.011
- the architecture check reproduces the 2026-10-20 published medians within 0.005
- every parameter in the diagnostics carries a justification string **and** its 2026-10-20 value
- every current-outbreak figure traces to `data/processed/DRC_numerical_data_daily.csv`,
  `data/processed/DRC_numerical_data_daily_metadata.json`,
  `data/spread-summaries/spread_summary.json`, `data/context-summaries/context_summary.json`,
  `data/npi-summaries/npi_summary.json`, `data/pharma-summaries/pharma_summary.json` or
  `data/web_research/other_findings_summary.json`; every web input carries a URL and a date in §1.2

---

## 11. Main uncertainties, ranked

1. **Whether the investigation backlog is a level shift or a spike** (§3.4, §8.1). It is the single
   largest piece of new evidence this week: 7.4% of validated suspects left uninvestigated against
   2.2%, concentrated in North Kivu, with 972 alerts carried over unverified in one province on one
   day. The daily series (23, 7, 12, 41, 100, 49) falls back rather than accumulating, which is why
   most of it is priced as a short regime effect rather than as `q`. If it is a level shift, both
   `q_cases` (0.150) and the regime factor (+2%) are too low and `still_+4` for cases is nearer the
   0.080 of `big_batch`; if 23 October was a one-day failure, 0.150 is a point or two high.
2. **The delay shape, not just its level** (§5.5b, §9). The model's median matches this outbreak's
   own direct onset→report measurement to **0.01 d**, but its body is slower and its tail fatter.
   Taken literally that gamma gives `unreported_this_week` **0.957** and `still_+4` **0.025** —
   simultaneously a *higher* headline and a *faster* backfill. The gap is the honest width of the
   case headline and is why the 90% band runs 0.830–0.950.
3. **The delay PMF is constructed, not fitted** (§4.1), and cannot be validated against realised
   backfill from this repository, now or later (§4.2). Two individual-level anchors for this
   outbreak and the DRC-EVD literature range are all the discipline there is.
4. **Both composition shares were read off six days** (§3.7), and the one measured instance of that
   error (the 2026-10-13 vintage's `w_cte`) was 3.5 points in the wrong direction. Both priors were
   widened for it; if both six-day readings are right and persist, the case headline is ~0.003 too
   low and the death headline ~0.007 too high.
5. **The burial queue is refusal-driven, so Little's law flatters it** (§3.6a, b). A queue held by
   families' refusal of agreement does not drain at the swabbing service rate, and the 0.50-day
   Little's-law figure is therefore a *lower bound* on the delay it imposes. This is priced
   qualitatively in the asymmetric widening of `death_to_pm_result_sdlog` and in `H_deaths`' heavier
   >+4 mass, not in the central anchor.
6. **The Bafwasende killing landed on the cut day** (§3.6c) and its reporting consequences are
   almost entirely in week +1 and beyond, i.e. in the part of the distribution that the evidence can
   least constrain. Tshopo is a small share of cases, but it was already a refusal hotspot.
7. **The 21 October 10-case break** (§3.2) is read as removal rather than deferral. The `lab_lag`
   scenario shows the alternative costs **+0.013** on the case headline.
8. **Week +1's environment is assumed degraded** (§3.6d, §8.1 test 4) on the strength of a
   province-wide restriction package, three silent provinces and a security withdrawal — but the one
   comparable judgement made last week proved unnecessary. The lever is nearly inert (0.002 on
   `still_+4`), so this is a transparency note more than a risk.
9. **The occurrence tilt is a compromise between two metrics that disagree by 0.032/day** (§3.1,
   §5.4 item 10). Its effect on the CSV is nil to three decimals, but it does drive §7's deflator,
   which is why §7 shows three growth scenarios spanning cohorts of 512–578 cases and 295–372 deaths.
10. **Sub-national heterogeneity is averaged away** (§4.5) across eight provinces, 66 health zones
    and a national series dominated by Ituri at 72.2% of cumulative cases.
11. **A data-quality note that does not affect this forecast.** The narrative cohort-week case total
    (422) exceeds the series total (412) by the 21 October break, and the narrative death total
    (240) exceeds the series total (239) by one. Every fraction in the CSV is computed from the
    delay distribution and the cut, never from a count, so these gaps touch only §7's context
    numbers. The GitHub mirror lags the INSP fallback by three days (latest 2026-10-21); the two
    agree where they overlap.
