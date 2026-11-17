# Reporting-delay / backfill nowcast — most recent reporting week
## 2026 Bundibugyo virus disease outbreak, Democratic Republic of the Congo

| | |
|---|---|
| **forecast_date** | **2026-11-17** (Tuesday) |
| **information cutoff** | 2026-11-17T00:00:00Z |
| **current_week_ending** | **2026-11-15** (Sunday) — ISO week **2026-W46**, Mon 2026-11-09 → Sun 2026-11-15 |
| **anchor_date** | **2026-11-14** — INSP SitRep **N°184**, cumulative **11 376** confirmed cases / **5 568** confirmed deaths |
| **country** | DRC only |
| **output** | `forecasts/future_underreporting/2026-11-17_full.csv` — 18 rows (2 metrics × (1 + 4 + 4)) |

> **Headline.** Of the week-46 cohort that will eventually be reported as confirmed,
> **89.8 %** of cases (90 % interval 0.828–0.948) and **61.0 %** of deaths (0.484–0.731) were **not
> yet** in the national totals at the end of that week. Four weeks of backfill recover
> 0.898 − 0.066 = **0.832** of the cases (**93 %** of everything the delay will ever return) and
> 0.610 − 0.083 = **0.527** of the deaths (**86 %**).

> **The cut is 5 for the fourth week running, so the comparison with 2026-11-10 is direct.** Cases
> moved **+0.002** (0.896 → 0.898) and deaths **+0.009** (0.601 → 0.610); `still_unreported_+4`
> moved **+0.004** for cases (0.062 → 0.066) and **+0.012** for deaths (0.071 → 0.083).

> **What drove it: the two halves of the system moved in opposite directions, hard.** (1) The
> **laboratory sped up by a lot** — samples analysed per day 460.0 → **594.2 (+29.2 %)** like-for-like
> with pooled positivity 13.65 % → **11.24 % (−2.41 pt)** (§3.5). That is the largest timeliness
> improvement any vintage of this note has measured, and it halves the regime premium, +0.020 →
> **+0.010**. (2) The **burial / post-mortem channel slowed by as much** — the postponed-burial queue
> lengthened 0.287 d → **0.469 d (+63.5 %)** and swabbing throughput fell 133.0 → **93.3 bodies a day
> (−29.8 %)**, with Tshopo swabbing **no body at all on four of six cohort days** (§3.7). The two
> cancel for cases, which is why the case headline barely moves; for deaths the burial side wins,
> which is why the death headline rises despite a much larger intra-treatment-centre share.
> (3) The composition shares moved together and mechanistically: `w_cte` 0.354 → **0.382** because
> community deaths that escape the swab leave the **confirmed** numerator, and `w_pm` 0.312 →
> **0.318** because its three-week downtrend stopped. (4) Two **direct** measurements of specimen-side
> right-truncation appear for the first time: on the anchor day **118 of North Kivu's 250 samples
> (47.2 %) were still being processed** and Nord-Ubangi's laboratory was **non-operational with 51
> samples blocked** (§3.6).

> **What this is.** For the cohort of DRC cases whose **symptom onset** (and deaths whose **date of
> death**) falls inside ISO week 46 **and that will eventually be reported as confirmed**, this note
> estimates the fraction **not** yet in the national totals as of the end of that week
> (`unreported_this_week`, horizon 0), the **incremental** fraction arriving as late reports in each
> of the next four reporting weeks (`late_report_fraction`, +1…+4), and the **cumulative** fraction
> still missing at the end of each of those weeks (`still_unreported_fraction`).
>
> **Denominator.** Every fraction is of the **eventually-reported** week-46 cohort. Occurrences that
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
| `data/processed/DRC_numerical_data_daily.csv` | national cumulative confirmed cases / deaths by INSP SitRep **data day**; every weekly total, every daily increment and the anchor in §2–§3 | 2026-05-14 → **2026-11-14** (11 376 / 5 568), 176 DRC rows |
| `data/processed/DRC_numerical_data_daily_metadata.json` | anchor provenance: `insp_fallback` records SitRep **N°184** for data day **2026-11-14**, post `https://insp.cd/sitrep-n184-mve-bdbv-14-11-2026/`. **The GitHub mirror (`INRB-UMIE/BDBV2026-Data`) itself now runs to 2026-11-14 at 11 376 / 5 568** — last week it lagged the INSP fallback by a day; `github_parser_conflicts` records the 2026-10-30 death cell resolved to the **pre-harmonisation** 5 058 and the 2026-11-06 off-by-one | — |
| `data/spread-summaries/spread_summary.json` | per-SitRep **national daily line** for N°178–N°184 (data days 2026-11-08 → 2026-11-14): new confirmations, community post-mortem deaths, intra-treatment-centre deaths, stated day and cumulative totals, affected health zones and areas; `report_history` (publication lag, 53 SitReps since 2026-09-20) | INSP to **2026-11-14** |
| `data/context-summaries/context_summary.json` | the **cohort-week testing line** (the spread narrative stopped carrying it after 2026-11-07, §3.5), the national contact-follow-up series and its moving denominator, the alert-table provincial coverage, the investigation→isolation cascade, the explicit laboratory-pending counts, the point-of-entry tables, the security and stoppage items | to **2026-11-14** |
| `data/npi-summaries/npi_summary.json` | safe-burial alerts, burials carried out, bodies swabbed, swab failures and burials **postponed to the following day** for Ituri, North Kivu, Haut-Uélé, Tshopo, Bas-Uélé and Sud-Ubangi on every cohort day, and the same for the previous week so the queue is read like-for-like | to 2026-11-14 |
| `data/pharma-summaries/pharma_summary.json` | the publication convention in words — INSP reported *"for 14 November 2026 (reported 15 November 2026)"* — which fixes the publication-based cut (§2.3) | to 2026-11-15 |
| `data/web_research/flexible_summary.json` | **re-synced this round** (entries dated 2026-11-17): the delay anchors (Ebengo *et al.*; the pooled EVD onset-to-death estimate), the epiforecasts BVDOutbreakSize re-read of 17 November, and a **new** Research Square preprint on surveillance under epidemic load (§1.2) | to 2026-11-17 |
| `data/web_research/other_findings_summary.json` | **re-synced**: the incompatible national tolls of the first half of November (one of which reproduces the anchor exactly), the community-death-share dispute, the Lolwa arson and Fataki suspension of 8 November | to 2026-11-16 |
| `data/web_research/{acceptance,effectiveness}_summary.json`, `screened_sources.json`, `flexible_screened_sources.json` | screened; no further reporting-delay content | to 2026-11-17 |
| `data/raw/bdbv2026_mobility_data/` + `data/processed/README_bdbv2026_mobility_data.md` | manifest `checked_at` **2026-07-27T00:18:32Z**, unchanged; the newest component predates the cohort Monday by **15 weeks** | — |
| `forecasts/future_underreporting/2026-11-10_full.csv`, `2026-11-03_full.csv` and the matching reasoning files | the previous vintages, used as a **prior** and as an **ex-post test** (§8), not copied. **No `prior_forecasts/` mount is present** (checked `prior_forecasts`, `<repo>/prior_forecasts`, `/home/user/prior_forecasts`, `/prior_forecasts` — all absent; `frame.prior_forecasts_mount`), so the in-repo copies were used | — |

**Revision check — nothing has been restated.** The processed series is monotone non-decreasing in
cases throughout, no row carries one metric only, and every past data day this pipeline has quoted
is unchanged: 2026-11-07 = 10 920 / 5 323, 2026-11-01 = 10 532 / 5 126, 2026-10-31 = 10 467 / 5 103,
2026-10-30 deaths = 5 058, 2026-10-24 = 9 964 / 4 841, 2026-10-18 = 9 552 / 4 602, 2026-10-11 =
9 066 / 4 381 (`frame.series_integrity.revision_check`, re-asserted independently in `_check.py`).

**The cohort week has no publication gap.** Last week's missing data day (2026-11-02) has no
counterpart this week: SitReps **N°179–N°184** exist for all six cohort data days 9–14 November,
each published the following day, and the series carries a row for each. Only the cohort **Sunday**
(2026-11-15) is absent, from both the series and the SitRep record
(`frame.right_truncation`, `frame.insp_publication_lag`).

**Mobility note.** The mirror carries **no cohort-week reporting signal** and contributes nothing
quantitative; it is 15 weeks stale. Its only bearing is structural: the corridors it maps are the
same peripheral areas (Bas-Uélé, Nord-/Sud-Ubangi, Tshopo) where INSP reports the weakest upward
data flow — a qualitative argument for a fat right tail, not a model input.

**Safety boundary.** Only population-level surveillance and reporting-delay statistics were taken
from any source. Where a source also contains laboratory, diagnostic, clinical or other
operational-protocol material, those portions were not read, extracted, summarised or used, and
nothing in this note or in the code depends on them.

### 1.2 Web — methods, delay anchors and forecast context (no current-outbreak counts taken from here)

- **UK Health Security Agency / GOV.UK, *Outbreaks under monitoring: week 45 (week ending
  8 November 2026)*** —
  <https://www.gov.uk/government/publications/outbreaks-under-monitoring-in-2026/outbreaks-under-monitoring-week-45-week-ending-8-november-2026>
  (published **12 November 2026**; **fetched 2026-11-17**). Reports **11 042 confirmed cases and
  5 387 confirmed deaths** in DRC **as of 9 November 2026**, *an increase of **510 confirmed cases
  and 261 deaths*** on the previous report, across **67 health zones in 8 provinces**, with a recent
  national 7-day average of **65–67 new cases per day** and North Kivu's 7-day average (31) having
  overtaken Ituri's (29) as of 7 November. The in-repo series carries **exactly** 11 042 / 5 387 at
  data day 2026-11-09, and exactly 510 / 261 as the 1 → 9 November increment (10 532 → 11 042,
  5 126 → 5 387) — an independent external confirmation of both the level **and** the increments of
  the reference series across the cohort Monday. A **week 46 page does not yet exist** (searched
  2026-11-17). *No current-outbreak figure in this note is taken from this page; it is used only to
  check the in-repo series.*
- **"Working harder, losing ground: surveillance under epidemic load in the first three months of
  the 2026 Bundibugyo outbreak in the DR Congo, a retrospective analysis of situation reports"**,
  Research Square preprint, posted **10 November 2026** (not peer reviewed),
  DOI <https://doi.org/10.21203/rs.3.rs-11498099/v1> (held in-repo in
  `data/web_research/flexible_summary.json`, accessed 2026-11-17). **New this vintage and directly
  on point.** Over 89 national INSP reporting dates to 31 August 2026 it estimates that alert volume
  rose **81 % per 30 days** while alert-investigation coverage **fell** (OR 0.50, 0.34–0.73),
  **reported laboratory throughput rose** (IRR 1.56, 1.41–1.73), and — the finding this note uses —
  **sixteen multi-day reporting intervals contained 42 % of cumulative reported case growth**, the
  authors concluding that *unequal reporting intervals shaped the administrative epidemic curve*.
  That is independent, quantified support for treating the published series as a **report-date**
  series whose increments are an administrative artefact as much as an epidemiological one, and for
  the batch channel `q` (§5.2). *Only population-level surveillance statistics were taken.*
- **epiforecasts, *BVDOutbreakSize*** — <https://epiforecasts.io/BVDOutbreakSize/stable/estimates/summary>
  (in-repo record re-read **2026-11-17**: "data as of **1 November 2026**", "last updated
  **6 November 2026**" — it has **not** advanced since the previous vintage and stops two weeks
  before the cohort). It publishes **no numerical reporting-delay distribution, no nowcast of
  incomplete recent weeks and no backfill or right-truncation estimate**. Its latest growth-rate
  posterior (**−0.002 to 0.006 per day** at 30 %, −0.019 to 0.025 at 90 %) is used only as a
  cross-check on this note's flat occurrence tilt (§5.4 item 1). Its implied onset-to-report mean
  near **4 d** remains the fast external anchor.
- **A targeted search for an independent nowcast, backfill or right-truncation analysis of this
  outbreak returned none again** (WebSearch, **2026-11-17**) — the **fifth consecutive** vintage.
  The search surfaced outbreak background, a September 2026 open-source curve-reconstruction
  preprint that anchors to the latest official figure and does **not** model right-truncation, an
  August 2026 preprint noting that results are tagged to the reporting date so that processing
  accumulated samples produces abrupt confirmed-case jumps, and the US CDC scenario assessment
  cautioning that recent stabilisation "may reflect reporting lags". All are qualitative
  corroboration of this note's framing; **no current-outbreak counts were taken from any search
  result** and none supplies a delay distribution.
- **Ebengo DM, Akilimali P, Mbala-Kingebeni P, et al.** *Early epidemiological and spatial
  assessment of the Bundibugyo Ebola virus outbreak 2026.* Epidemiological.org, posted 2026-06-12.
  <https://www.epidemiological.org/t/early-epidemiological-and-spatial-assessment-of-the-bundibugyo-ebola-virus-outbreak-2026/15>
  (held in-repo in `flexible_summary.json`; fetched and verified at the 2026-10-13 vintage, carried
  forward unchanged). **The only direct onset-to-REPORT measurement for this outbreak.**
  Onset→sample **Weibull(shape 1.157, scale 4.859), mean 4.6 d, n = 249**; onset→first result
  **Gamma(shape 5.335, rate 0.620), mean 8.6 d, median 8.07 d, n = 313**, on onsets 5–25 May 2026.
  *Only these population-level surveillance-delay statistics were taken.*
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
  All accessed 2026-11-17 or earlier in this pipeline.

**No remembered or invented delay distribution is used.** Every delay parameter in §5 is either
computed from an in-repo file or pinned to a citation above, and each is a named entry of `PARAMS`
in the model script carrying its own justification string **and its 2026-11-10 value**.

### 1.3 Scripts written for this vintage

| Path | Role |
|---|---|
| `reasoning/code/2026-11-17_future-underreporting-full_frame.py` | builds the frame from in-repo sources only: the daily line, the **cohort-week testing line recovered from the context/npi summaries** now that the spread narrative no longer carries it, the composition shares, the burial/swab lines **for both weeks**, the publication-lag table and its pharma-summary cross-check, the laboratory-identity check, the narrative-vs-series reconciliation, the backlog-dump screen, the explicit laboratory-pending counts and the health-zone entry/reactivation events. Fails loudly if the week, anchor or cut cannot be established |
| `reasoning/code/2026-11-17_future-underreporting-full_frame.json` | its output — **every observed number quoted below** |
| `reasoning/code/2026-11-17_future-underreporting-full_model.py` | 400 000-draw Monte-Carlo nowcast; **writes the CSV**; every judgement call is a named entry of `PARAMS` with its justification and its 2026-11-10 value. SciPy is absent on this image, so the normal CDF (Hart/West) and the regularised incomplete gamma (Numerical-Recipes series / continued fraction) are implemented in NumPy and checked against closed-form values in `_check.py` |
| `reasoning/code/2026-11-17_future-underreporting-full_diagnostics.json` | `p_k`, the conditional weekly delay PMF, marginal delay CDFs, the calibration anchors, the median identity residuals and the parameter dictionary with justifications |
| `reasoning/code/2026-11-17_future-underreporting-full_sensitivity.py` / `.json` | twenty-seven scenario re-runs (§9), including the architecture check and both cut conventions |
| `reasoning/code/2026-11-17_future-underreporting-full_implied_counts.py` / `.json` | implied late case/death counts (§7, context only), the ex-post test of the previous vintage's completion rule, and the burial-queue cross-check |
| `reasoning/code/2026-11-17_future-underreporting-full_handcheck.py` / `.json` | reproduces every `p_k` from the tabulated delay CDF by log-linear interpolation, i.e. by a different numerical route from the model's own lognormal evaluation (§5.6) |
| `reasoning/code/2026-11-17_future-underreporting-full_check.py` | self-check, **1 802 assertions** (§10) |

Reproduce with (**NumPy only; no SciPy on this image**; the default `python3` on this image is
3.11 without NumPy, so the NumPy-carrying interpreter is named explicitly):

```
/usr/bin/python3.13 -I reasoning/code/2026-11-17_future-underreporting-full_frame.py
/usr/bin/python3.13 -I reasoning/code/2026-11-17_future-underreporting-full_model.py
/usr/bin/python3.13 -I reasoning/code/2026-11-17_future-underreporting-full_handcheck.py
/usr/bin/python3.13 -I reasoning/code/2026-11-17_future-underreporting-full_sensitivity.py
/usr/bin/python3.13 -I reasoning/code/2026-11-17_future-underreporting-full_implied_counts.py
/usr/bin/python3.13 -I reasoning/code/2026-11-17_future-underreporting-full_check.py
```

---

## 2. Frame

### 2.1 Country

**DRC only.** `spread_summary.json` country record: status `active`, most recent confirmed case
date advancing daily to **2026-11-14**; cases notified during the cohort week from Ituri,
North Kivu, Haut-Uélé, Tshopo and Nord-Ubangi, with **68** of 178 health zones across **eight**
provinces affected (67 → 68 on 11 November, §3.9) and health areas 247 → **248**. Other countries
enter only through the separate spillover forecast.

### 2.2 Week and anchor

`current_week_ending` is the latest Sunday on or before `forecast_date`: **2026-11-15**
(recomputed independently in `_check.py` and asserted to be a Sunday, and to fall in ISO week 46).
The cohort is therefore **Mon 2026-11-09 → Sun 2026-11-15**, ISO week **2026-W46**.

`anchor_date` is the latest date on or before the cutoff on which the series reports either
cumulative confirmed cases or deaths: **2026-11-14**, carrying **11 376 / 5 568**. Both are
reproduced from `data/processed/DRC_numerical_data_daily.csv` by `_frame.py` and, independently,
by `_check.py`; the pipeline contract's stated series end agrees with the file. Provenance in
`..._metadata.json`: INSP SitRep **N°184** for data day 2026-11-14.

**The cohort REPORT week is six of seven days in both the series and the narrative.** Every day
Mon → Sat has a series row *and* a SitRep (N°179–N°184); only the cohort Sunday 2026-11-15 is
missing from both. So **the cumulative total at the anchor covers Mon→Sat in full**, with no
two-day span to unpick — an improvement on last week, which lost its Monday to a publication gap.

### 2.3 Cut convention — **`cut_0 = 5`**, and the two readings agree for the fourth week running

Horizon 0 is measured **as of the anchor**, the convention used in every vintage of this note:

```
cut_k = 5 + 7k  days after Monday 2026-11-09
cut_0 =  5  ->  data day Sat 2026-11-14  = the anchor
cut_1 = 12  ->  data day Sat 2026-11-21
cut_2 = 19  ->  data day Sat 2026-11-28
cut_3 = 26  ->  data day Sat 2026-12-05
cut_4 = 33  ->  data day Sat 2026-12-12
```

and `horizon_week_ending` at +k equals `current_week_ending + 7k` = 2026-11-22 / 11-29 / 12-06 /
12-13, i.e. `days_from_anchor` = **8 / 15 / 22 / 29**, matching the pipeline's horizon dates
exactly; horizon 0 is evaluated at the anchor itself (`days_from_anchor` = 0), also as specified.

Two readings are defensible and this week they again coincide:

1. *Anchor-based* — the latest data day carrying a cumulative total on or before the cutoff is
   **2026-11-14**, day 5 of the cohort week.
2. *Publication-based* ("reported **by** `current_week_ending`") — INSP publishes the SitRep for
   data day *D* on *D+1*: the lag is **1 day on 52 of the 53** SitReps for data days 2026-09-20 →
   2026-11-14, the single exception being data day Sunday **2026-10-11**, published Tuesday
   **2026-10-13** (`frame.insp_publication_lag`). The report for data day 2026-11-14 was published
   on **Sunday 2026-11-15** — stated twice over, by `report_history` and by the pharma summary's
   own wording *"for 14 November 2026 (reported 15 November 2026)"*
   (`frame.publication_convention_pharma`) — i.e. **on** `current_week_ending`, and no report for
   data day 2026-11-15 exists in the repository.

Both give `cut_0 = 5`. The model refuses to run unless the frame confirms `cut0_data_day_is_anchor`
**and** that the anchor's SitRep was published on or before `current_week_ending` — both hold.

The only remaining alternative is a **spec-literal** one: "the state of the data at the end of
Sunday 2026-11-15". That reading is published as the **`cut0_6`** scenario (§9): cases **0.850**,
deaths **0.515**. It is not the base case, because nothing dated 2026-11-15 exists in the
repository and counting it would assert a figure that has not been published.

**A structural floor on the headline.** Because the cohort Sunday has **−0.5 days** of delay
available at `cut_0`, its occurrences cannot be reported at horizon 0 under *any* delay shape. With
this week's occurrence weights — which are **exactly uniform at 1/7**, the occurrence tilt being
flat (§5.4 item 1) — that alone bounds `p_0 ≤ 6/7 = 0.8571`, i.e.
`unreported_this_week ≥ 1/7 = 0.1429` for both metrics
(`_handcheck.json → structural_floor_on_unreported_this_week`; asserted in `_check.py`). The rest
of the headline is the delay distribution.

### 2.4 Horizons

| horizon | horizon_week_ending | cut data day | days from anchor | meaning |
|---|---|---|---|---|
| 0 | 2026-11-15 | 2026-11-14 | 0 | already in the national totals as of the week's end |
| +1 | 2026-11-22 | 2026-11-21 | 8 | late reports arriving in week 47 |
| +2 | 2026-11-29 | 2026-11-28 | 15 | late reports arriving in week 48 |
| +3 | 2026-12-06 | 2026-12-05 | 22 | late reports arriving in week 49 |
| +4 | 2026-12-13 | 2026-12-12 | 29 | late reports arriving in week 50 |

---

## 3. Evidence

All numbers in this section are produced by `_frame.py` into `_frame.json`, from in-repo files only.

### 3.1 Daily reconstruction of the cohort week (SitReps N°179–N°184)

| data day | SitRep | new cases | community PM deaths | intra-CTE deaths | day deaths | samples analysed | positives | positivity |
|---|---|---|---|---|---|---|---|---|
| **2026-11-09** Mon | 179 | 52 | 19 | 14 | **33** | *n/p* | *n/p* | *n/p* |
| **2026-11-10** Tue | 180 | 72 | 30 | 16 | **46** | 603 | 72 | 11.9 % |
| **2026-11-11** Wed | 181 | 83 | 28 | 10 | **38** | 647 | 83 | 12.8 % |
| **2026-11-12** Thu | 182 | 57 | 19 | 15 | **34** | 602 | 57 | 9.5 % |
| **2026-11-13** Fri | 183 | 62 | 14 | 13 | **27** | 485 | 62 | 12.8 % |
| **2026-11-14** Sat | 184 | 60 | 14 | 22 | **36** | 634 | 60 | 9.5 % |
| **cohort Mon–Sat total** | | **386** | **124** | **90** | **214** | **2 971** *(Tue–Sat)* | **334** | **11.24 %** |
| *2026-11-15* Sun | *—* | *not published before the cutoff* | | | | | | |

Reconciliation against the series: 11 376 − 10 990 = **386** cases and 5 568 − 5 354 = **214**
deaths Mon→Sat. The death split closes **exactly on all six cohort days** against INSP's own stated
day total, and on **12 of 12** days across the cohort week and the previous week
(`frame.death_split_check`).

Weekly totals from the series (`frame.weekly_totals_from_series`), all complete weeks:

| week ending | 09-13 | 09-20 | 09-27 | 10-04 | 10-11 | 10-18 | 10-25 | 11-01 | **11-08** |
|---|---|---|---|---|---|---|---|---|---|
| cases | 572 | 475 | 383 | 487 | 463 | 486 | 508 | 472 | **458** |
| deaths | 284 | 222 | 192 | 224 | 233 | 221 | 285 | 239 | **228** |

**Week 45 is now complete and came in below week 44 on both metrics** (458 / 228 against 472 / 239),
confirmed externally by UKHSA week 45's 510 / 261 across 1 → 9 November (§3.9). The like-for-like
partial comparison is Mon→Sat against Mon→Sat: cases **388 → 386** (−0.5 % on the week, log
**−0.00074**/day) and deaths **197 → 214** (+8.6 %, log **+0.01182**/day). **The two metrics have
re-diverged and now straddle zero**, which is why the occurrence tilt goes to exactly flat with a
*wider* prior (§5.4 item 1).

### 3.2 The Ituri harmonisation still has not come back — fourteen days on

`frame.harmonisation_followup`:

```
SitRep N°169 (data day 2026-10-30) stated national cumulative deaths  5 372   <- carries +314 Ituri
SitRep N°170 (data day 2026-10-31) stated national cumulative deaths  5 103   <- withdrawn
processed series 2026-11-08 ... 2026-11-14:
  5 354, 5 387, 5 433, 5 471, 5 505, 5 532, 5 568
days since the withdrawal at the anchor                                  14
any cohort-week death increment above mean + 2 sd (56.4)?               none
```

So **fourteen full days after being published and withdrawn, the +314 has not re-entered the
series**, and the backlog-dump screen finds no exceedance on either metric in the cohort week
(§3.8). Two consequences, in opposite directions:

1. **Delivery is still zero.** Two weeks of follow-up say the channel does not deliver at +1 or +2.
   `H_deaths`' >+4 mass goes 0.36 → **0.39** (§5.4 item 12).
2. **The stock it would have to clear kept growing** (§3.7b). `q_deaths` therefore rises slightly,
   0.200 → **0.208**, with a wider prior (§5.4 item 10). The two moves reinforce rather than cancel
   this week, which is why the death `still_+4` rises 0.071 → **0.083**.

### 3.3 The case series is still a **laboratory-result-date** series — and the identity is now clean on every day

On **all six** cohort days the daily rise in the national cumulative confirmed cases equals that
day's published national positives (`frame.lab_identity_check`):

| data day | 11-09 | 11-10 | 11-11 | 11-12 | 11-13 | 11-14 |
|---|---|---|---|---|---|---|
| series increment | 52 | 72 | 83 | 57 | 62 | 60 |
| positives that day | 52 | 72 | 83 | 57 | 62 | 60 |
| break | 0 | 0 | 0 | 0 | 0 | 0 |

**6/6**, against 2 clean days (and one off-by-one that reversed) a week ago. The stated cumulative
totals also match the series on **every** cohort day for **both** metrics — all twelve gaps are
zero (`frame.cum_stated_vs_series`), where last week carried a transient −1.

Consequences for the delay model, unchanged in structure:

1. There is **no national aggregation lag** between a positive result and its appearance in the
   cumulative total. The whole occurrence-to-report delay sits **upstream** of the result:
   onset → care-seeking (or death) → alert → verification → validation → investigation → specimen →
   analysis. The specimen→result step is not therefore zero; that step is what
   `case_specimen_to_count_median` prices, and §3.6 now measures its same-day incompleteness
   directly. The alternative reading — a materially longer aggregation step — is the
   **`slow_aggregation`** scenario of §9 (case headline 0.913).
2. A reporting triangle `n_{t,d}` **cannot** be formed from the processed repository, so the delay
   distribution is **constructed**, not fitted (§4.1).
3. Deaths enter by two channels only, and the arithmetic closes exactly every published day (§3.1).

### 3.4 Magnitude of right-truncation

Two distinct truncations compound again this week:

- **Report-side**: the anchor's cumulative covers Mon→Sat in full; only the cohort Sunday is absent.
- **Delay-vs-window**: at `cut_0` the delay available to each occurrence day runs
  **5.5, 4.5, 3.5, 2.5, 1.5, 0.5, −0.5 days** (Mon → Sun). Against a case onset-to-publication
  median of **8.06 days** (§5.5), almost none of the week's cases can physically be in print. With
  the batch channel switched off so only the routine channel contributes, the model's median
  reported share at `cut_0` is **0.121** for cases and **0.496** for deaths
  (`_sensitivity.json`, `no_batch`: `unreported_this_week` 0.879 / 0.504) — i.e. **about one in
  eight** of the cohort's eventually-reported cases could be in the totals.

### 3.5 Is the week faster or slower? — **the laboratory sped up by 29 %**

**The single clearest change of the week** (`frame.testing`, like-for-like Tue→Sat because the
cohort Monday carries no published sample line):

| | W45 (Tue–Sat) | W46 (Tue–Sat) | change |
|---|---|---|---|
| samples analysed | 2 300 | **2 971** | +29.2 % |
| mean samples/day | 460.0 | **594.2** | **+29.2 %** |
| positives | 314 | **334** | +6.4 % |
| pooled positivity | 13.65 % | **11.24 %** | **−2.41 pt** |

More throughput at materially lower yield is the unambiguous signature of faster confirmation, and
it continues last week's reversal rather than contradicting it. The direction matches the Research
Square preprint's estimate of rising laboratory throughput over the outbreak's first three months
(IRR 1.56 per 30 days, §1.2).

**Two caveats, both priced.** (i) The published denominators now explicitly include **control
re-samples and follow-up tests** as well as new suspects — Ituri on 10 November is quoted at 18.3 %
positivity among new suspects, 13.8 % among re-samples and 23.0 % among follow-up tests; North Kivu
on 13 November at 78 new, 35 control re-samples and 37 from deaths. (ii) INSP states that the
national sample totals cover **only the laboratories that transmitted their data**. So part of the
rise is re-testing and part is coverage; the regime charge is cut from the mechanical −0.033 to
**−0.020** on that account (§5.4 item 2).

**Where the testing line now lives.** The spread narrative stopped carrying the samples/positivity
sentence after SitRep N°177 (data day 2026-11-07). The cohort-week figures are therefore parsed out
of `context_summary.json` and `npi_summary.json` by `_frame.py`, and **validated** against the
series: the extracted positives equal the series increments on all five Tue–Sat days (§3.3).

**The alert chain got harder to read, not easier.** The uninvestigated-validated-suspect count that
drove last week's charge is **not published at all** in the cohort week. What is published is the
**alert table losing provinces**: seven of eight on 10 and 13 November, **six of eight on 11, 12 and
14 November**, with all of Haut-Uélé's alert indicators carried as *"not available"* on 11 November
and as **zero** on 12 November although the province transmitted its contact data and 12 of its 13
points of control reported the same day; Nord-Ubangi's carried as zero on 14 November although it
reported 154 contacts followed at 100 %; Sud-Ubangi lapsing on 11 November and returning on
14 November with no contact data (`frame.qualitative_evidence.alert_table_coverage`,
`...transmission_outages`). The isolation cascade is unchanged and poor: **306 of 562** investigated
suspects transferred on 10 November (54.4 %), **267 of 522** on 11 November (51.1 %), **210 of 349**
on 12 November (60.2 %). And on 14 November the Ituri point-of-entry narrative reports 23 living
alerts and 14 lifeless bodies while the indicator table of the same report records five and three —
**the published alert figures do not reconcile within the report itself**.

**Contact follow-up: a better rate on a collapsing base.** 79.7 % (9 Nov), 85.5 % (10), 80.9 % (11),
82.6 % (12), 83.8 % (13), 83.1 % (14) — mean **82.6 %** against **81.2 %** over the previous week's
published Mon→Sat days. But the denominator ran **33 900 → 36 863 → 38 645 → 36 990 → 33 828 →
25 864**, a fall of **7 964 contacts (23.5 %) in a single day** on 14 November driven by Ituri
dropping **11 510 → 5 298 (−54 %)**, across five or six reporting provinces that change daily, and
INSP itself states the published rates *"are not comparable between the two days"*
(`frame.qualitative_evidence.contact_followup`). A rising rate on a collapsing base is a
reporting-integrity signal, not an improvement; it is charged **+0.008**.

**Security and stoppage.** Nord-Ubangi's Yakoma laboratory **non-operational at the anchor** (§3.6);
Tshopo carrying a stock-out of buffer reagent and a near stock-out of generator diesel, plus
*"persistent insecurity and threats against the response teams"* in Bafwasende, Kabondo and Mangobo
on 10–13 November; Bas-Uélé sending **no sample** to the Isiro laboratory on 14 November; a health
centre **burned at Lolwa** and the response **suspended at Fataki** after militia clashes in Ituri on
8 November (`data/web_research/other_findings_summary.json`, Africanews 2026-11-12 / Entrevue
2026-11-11); the Kasenyi treatment-centre staff on strike for non-payment on 8–9 November and
Tshopo's public-agent strike continuing. Charged **+0.010**, up from +0.004.

**Net reading.** The regime factor is a named **scorecard** that sums to **+0.010**
(§5.4 item 2) against +0.020 last week.

### 3.6 Direct measurement of specimen-side right-truncation — new this vintage

For the first time the repository publishes, on dated days, how much of a day's laboratory work was
*unfinished when the report was compiled* (`frame.lab_pending_counts`):

| data day | what INSP reports | share |
|---|---|---|
| 2026-11-12 | **three of North Kivu's 309 samples of the day still being processed** | **1.0 %** |
| 2026-11-12 | 18 samples from Yakoma (Nord-Ubangi) pending; the province's laboratory being moved to Yakoma | — |
| 2026-11-13 | the same 18 Yakoma samples still pending | — |
| **2026-11-14** *(the anchor day)* | **118 of North Kivu's 250 samples of the day still being processed** | **47.2 %** |
| **2026-11-14** | the Yakoma laboratory *"remains non-operational, which blocks the analysis of **51** pending samples"*, and **no sample at all** could be taken in the province that day | — |

This does **not** calibrate a median — these are counts of samples of the day, not turnaround times
— but it does calibrate **dispersion**: a step whose same-day carry-over moves between **1 %** and
**47 %** within two days is wider than last week's prior allowed, which is why
`case_specimen_to_count_sdlog` is widened and its level left alone (§5.4 item 8). It is also the
cleanest single illustration in the whole record of why `unreported_this_week` for cases is near
0.9: on the anchor day itself, in the province with the second-largest burden, nearly half the day's
laboratory work had not produced a result.

### 3.7 Delay-shape evidence on the death channel — the queue lengthened and the floor fell away

**(a) The postponed-burial queue grew by about two thirds.** `frame.burial_queue`, Little's law on
the two provinces that publish both postponed burials and bodies swabbed, with the *same parser*
run over the previous week so the comparison is like-for-like:

| | 3 Nov | 4 Nov | | 11 Nov | 12 Nov | 13 Nov |
|---|---|---|---|---|---|---|
| Ituri postponed / swabbed | 6 / 75 | 16 / 49 | | 14 / 58 | 14 / 38 | 16 / 23 |
| North Kivu postponed / swabbed | 23 / 53 | 25 / 69 | | 29 / 7 | 16 / 57 | 15 / 49 |
| **depth (postponed / swabbed)** | **0.227 d** | **0.347 d** | | **0.662 d** | **0.316 d** | **0.431 d** |

Previous-week mean **0.287 d** → cohort-week mean **0.469 d**, **+63.5 %**
(`frame.burial_queue_summary`; the parser reproduces last vintage's 0.227 and 0.347 exactly, which
is itself a check on the reading). Swabbing throughput fell at the same time: **102, 83, 67, 98, 94,
116** bodies a day Mon→Sat across the reporting provinces, mean **93.3**, against **133.0** on the
previous week's readable days — **−29.8 %** (`frame.swab_throughput_summary`).

**(b) The floor fell away in the weak provinces.** Tshopo swabbed **no body at all** on 9, 11, 12 and
13 November (ten alerts and ten failures on the 9th *"attributed to the non-execution of the
provincial decree"*, seven alerts and seven failures on the 11th, nine failures on the 12th
*"attributed to community and family resistance"*, five alerts and none carried out on the 13th) and
left **five bodies unswabbed** on 14 November. Bas-Uélé performed **no safe and dignified burial on
any cohort day** — swabbing 22 bodies at Buta on 13 November and 22 at Dakwa and Buta on
14 November but handling **none** of the four community deaths signalled that day, INSP describing
*"an important gap in the upward reporting and management of community-death alerts"*. North Kivu
**secured six bodies without a swab** on 13 November and two on 14 November. Ituri's failure rate
ran **20 %** on both 13 and 14 November (23 failures of 13 + 16 alerts, then 23 of 73). Sud-Ubangi's
single death alert of 14 November ended in a failed burial with no swab. At the crossings, **none of
the four lifeless bodies intercepted in Ituri on 12 November was swabbed or secured (0 %)**, and on
14 November none of the three was.

So the death channel this week is **a longer queue in front of doors that are now shut in more
places**: the median of the community post-mortem component is raised and its dispersion widened
(§5.4 items 9–10), and the deaths that never reach a swab at all are pushed into `q_deaths` and the
>+4 tail.

### 3.8 No backlog dump anywhere in the cohort week

Screening all 1-day-resolvable daily increments since 2026-08-01 (`frame.backlog_dump_screen`):

| | n | mean | sd | mean+2sd | mean−2sd | cohort-week increments | exceedances |
|---|---|---|---|---|---|---|---|
| cases | 101 | 73.07 | 16.31 | **105.69** | 40.45 | 52, 72, 83, 57, 62, 60 | **none** |
| deaths | 101 | 37.28 | 9.58 | **56.44** | 18.12 | 33, 46, 38, 34, 27, 36 | **none** |

No day in the cohort week is a high or a low outlier on either metric — and nothing of the size the
withdrawn Ituri harmonisation would have produced (+314 ≈ 5.6 × mean + 2 sd on the death screen).

### 3.9 Composition of the cohort week — and the ex-post confirmation of last week's correction

| | W43 (complete) | W44 (complete) | **W45 (complete)** | **W46 (Mon–Sat)** | pooled W45c + W46obs |
|---|---|---|---|---|---|
| post-mortem share of confirmations `w_pm` | 0.3552 | 0.3305 | **0.3099** | **0.3212** | 0.3156 |
| intra-treatment-centre share of deaths `w_cte` | 0.3566 | 0.3515 | **0.3737** | **0.4206** | 0.3985 |

**The partial-week correction is now measured on four windows, and the two shares still behave
completely differently** (`frame.composition.sunday_correction_*`):

| correction (partial → complete) | `w_pm` | `w_cte` |
|---|---|---|
| W43, Mon–Sat → complete | +0.0140 | −0.0434 |
| W44, Mon–Sat → complete | −0.0037 | −0.0235 |
| W44, Tue–Sat → complete | −0.0008 | −0.0371 |
| **W45, Tue–Sat → complete** (new this vintage) | **+0.0010** | **−0.0163** |

`w_pm`'s correction is **essentially nil on both matched readings** (−0.0008 and +0.0010) — a direct
ex-post **confirmation** of the judgement this pipeline made a week ago, and a second refutation of
the single +0.0140 W43 reading it then discarded. `w_cte`'s correction is **negative on all four**,
mean **−0.0301**.

Applying them to this week's Mon–Sat readings gives **`w_pm` ≈ 0.321** (no correction needed) and
**`w_cte` ≈ 0.4206 − 0.0301 = 0.391**.

**Why `w_cte` jumped, and why it is not good news.** The rise is the arithmetic consequence of §3.7b:
when a community death is never swabbed it never becomes a **confirmed** death, so it leaves the
numerator *and* the denominator of the confirmed-death split, mechanically raising the
treatment-centre share. External reporting in the very same week puts community deaths at about
**65 % of all deaths** (Africa CDC and MSF, quoted by Al Jazeera and Actualité.cd, 13–16 November;
`data/web_research/other_findings_summary.json`) against the **58 %** of *confirmed* deaths INSP's
own split gives — and the AP copy of 15 November puts it at only about one third, so the external
figures do not agree with each other either. That gap, whichever end of it is right, is exactly the
population that can only ever be attributed retrospectively, which is why the faster routine channel
this parameter buys is paid for in `q_deaths` and `H_deaths`.

**Health-zone entries.** `frame.health_zone_events`: affected health zones ran 67, 67, **68**, 68,
68, 68 across the cohort week and health areas 247, 247, **248**, 248, 248, 248. **Watsa (Haut-Uélé)
entered on 11 November**, and on 12 November **Kambala (Ituri) recorded its first confirmed case
since 30 June 2026**. Both are routes by which pre-accumulated or previously unascertained chains
enter a national cumulative, which is why `q_cases` ticks back up (§5.4 item 11).

### 3.10 Independent cross-checks on the series

- **UKHSA week 45** (published 12 November, fetched 2026-11-17) gives **11 042 / 5 387** as of
  9 November 2026 and an increase of **510 cases and 261 deaths**; the in-repo series carries
  exactly those cumulative values at that data day and exactly 510 / 261 over 1 → 9 November. Level
  *and* increments confirmed externally, across the cohort Monday.
- **Outlook India, 16 November 2026** (`other_findings_summary.json`) gives **11 376 confirmed
  infections and 5 568 deaths as of 14 November across 68 health zones in eight provinces** — the
  anchor itself, reproduced exactly by an outlet that names no source. **Al Jazeera 11 November** and
  **Africanews 12 November** give 11 042 / 5 387 from data released on 11 November, which is the
  series' 2026-11-09 data day.
- **Internal reconciliation**: the community / intra-CTE death split closes **12/12**; the laboratory
  identity holds **6/6**; the stated cumulative totals match the series on **every** cohort day for
  **both** metrics.
- **Where the sources disagree with the reference series, it is flagged not resolved.** (i) The
  5 372 death toll of the turn of November remains the withdrawn Ituri harmonisation of §3.2 and the
  series has stayed on the pre-harmonisation path for fourteen days. (ii) Al Jazeera's 3 November
  figure of "about 10 444 infections and 5 376 deaths" from Africa CDC is incompatible with the
  series on any reading of the date. (iii) Al Jazeera (15 November) and L'Économiste Maghrébin
  (16 November) give "more than 11 200 cases and more than 5 500 deaths" with **no stated cut-off**.
  (iv) The community-death share is quoted at one third (AP) and at over 65 % (Africa CDC, MSF) in
  the same week. **None of these is used as a count anywhere**; (iv) enters only as the qualitative
  argument of §3.9.

---

## 4. What the permitted evidence does **not** let me assess

1. **No reporting triangle, therefore no fitted delay.** The processed series is report-date and
   does not revise backwards, so `n_{t,d}` cannot be formed and the delay distribution cannot be
   estimated from the data. It is **constructed** from individual-level anchors and checked against
   them (§5.5). This remains the single largest epistemic limitation.
2. **No occurrence-date denominator, ever.** The repository publishes no onset-date or
   date-of-death line list, so the week-46 cohort is never directly observable and this forecast
   **cannot be scored ex post**, now or later. §8.1 scores only what *is* observable.
3. **The investigation-deferral indicator vanished.** No count of validated suspects left
   uninvestigated is published on any cohort day. The alert table's shrinking provincial coverage is
   a proxy for it, not a measurement of it, and the two published alert tallies for Ituri on
   14 November contradict each other.
4. **Specimen turnaround is still not measured.** §3.6's pending counts are of *samples of the day*
   at report time, not of elapsed time from collection to result, so they constrain dispersion but
   not the median.
5. **Whether the +314 harmonisation will ever be re-applied, and when, is unknowable.** It was
   published, withdrawn within 24 hours and has been silent for fourteen days. The model treats it
   as evidence about the *size* and *lag* of the batch channel, not as a scheduled event.
6. **The burial queue rests on three days.** Ituri publishes no postponement count for 9, 10 or
   14 November and North Kivu none for 9 or 10 November, so the depth is measured on 11, 12 and
   13 November only — and those three readings differ by a factor of two (0.662, 0.316, 0.431).
7. **The testing denominator is not stable.** The national sample totals cover only the laboratories
   that transmitted, and now mix new suspects, control re-samples and post-mortem samples without a
   stated split on most days, so +29.2 % is an upper reading of the throughput improvement.
8. **The contact-follow-up base is not interpretable as a trend.** It moved by −23.5 % in one day on
   a changing set of reporting provinces; INSP says so itself. It is used only as a direction.
9. **Sub-national delays are averaged away.** Ituri (≈ 69.1 % of cumulative cases), North Kivu, and
   the provinces whose channel has stopped certainly have different delay distributions; the model
   carries one national mixture.
10. **Report-day-of-week effects are not modelled**, though §3.9 now shows a *compositional* Sunday
    effect on `w_cte` four times over. That is handled through the `w_cte` prior, not a day-of-week
    delay term.
11. **No independent nowcast exists to benchmark against** (§1.2), for the fifth consecutive
    vintage; epiforecasts has not advanced since the previous vintage and stops two weeks before the
    cohort.
12. **Mobility data are 15 weeks stale** and carry no cohort-week reporting signal.
13. **Operational biological/clinical content was excluded by design** and nothing in this note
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

Per metric and per Monte-Carlo draw (400 000 draws, seed 20261117):

```
p_k = (1 - q) * E_u[ F_routine(cut_k - u + 0.5) ]  +  q * Hcum_k

unreported_this_week    = 1 - p_0
late_report_fraction_+k = p_k - p_{k-1}
still_unreported_+k     = 1 - p_k
```

with `u = 0 (Mon 2026-11-09) … 6 (Sun 2026-11-15)`, occurrence-day weights `w_u ∝ exp(r u)`, and
the +0.5-day double-interval-censoring continuity correction of Park *et al.* The coherence
identities therefore hold **exactly on every draw** (asserted at `atol = 1e-9` inside `_model.py`);
the published numbers are **marginal quantiles** of that joint distribution.

Two channels are mixed. `F_routine` is the routine surveillance pathway. `q` is the share of the
eventually-reported cohort that reaches the national total only through DHIS2 cleaning /
provincial reconciliation — a **batch** channel with no mass at lag 0 and its own weekly timing
`H` over (+1, +2, +3, +4, >+4). The Research Square preprint's finding that sixteen multi-day
reporting intervals carried 42 % of cumulative reported case growth (§1.2) is the best external
evidence that such a channel is real at this scale.

### 5.3 Routine delay distributions

**Cases** — a mixture of a living channel and a post-mortem channel, weighted by `w_pm`:

- living: onset → specimen (lognormal, median anchored at **4.4 d**, log-sd 0.19, clipped to the
  NEJM 95 % CrI on the median **[3.0, 7.8]**, component sd-log U(0.72, 1.05) so the component mean
  sits near the NEJM mean of 7.4 d), convolved (Fenton–Wilkinson) with specimen → national count
  (median U(0.55, 1.80) d, sd-log **U(0.55, 1.05)**);
- post-mortem: onset → death (median U(7.2, 9.6) d, sd-log U(0.45, 0.75) — **biological, and the one
  component NOT scaled by the regime factor**), convolved with death → post-mortem result.

**Deaths** — a mixture weighted by `w_cte`:

- intra-treatment-centre: death → report, median U(0.35, 1.00) d — same-day to next-day, because
  the community / intra-CTE split closes against INSP's own stated day total on **12 of 12**
  published days across two weeks;
- community: death → post-mortem result, median **U(2.00, 5.00) d**, sd-log **U(0.75, 1.28)** — the
  shared physical channel, **slowed and widened** this week (§5.4 items 9–10).

All reporting-side medians are multiplied by a **system-wide timeliness regime factor**
`g ~ LogNormal(0.010, 0.150)` clipped to [0.68, 1.50] (median **1.010**, 90 % 0.789–1.293). The
onset→death component is excluded from `g` because it is biology, not reporting.

### 5.4 The judgement calls, and what each rests on

Every entry below is a named `PARAMS` key in `_model.py` carrying its justification string and its
2026-11-10 value; the isolated effect of each is the corresponding `*_as_prev` scenario in §9.

| # | parameter | 11-10 → **11-17** | rests on | isolated effect (median) |
|---|---|---|---|---|
| 1 | `occurrence_tilt_r_mean` | −0.010 → **0.000** | the two like-for-like Mon→Sat readings **re-diverged and now straddle zero** (cases −0.00074/day, deaths +0.01182/day, gap 0.0126/day against 0.0063 a week ago), midpoint +0.0055; against that, the first complete-week comparison is negative on both (W45 458/228 vs W44 472/239 = −0.0043 and −0.0067/day). Flat is the compromise, and it is where epiforecasts' latest growth-rate posterior sits (−0.002 to 0.006/day at 30 %) | cases 0.896 → 0.898; deaths 0.605 → 0.610 |
| 2 | `regime_log_mean` | +0.020 → **+0.010** | a named **scorecard** that sums exactly to the value (asserted in `_check.py`): testing **−0.020** (+29.2 % throughput with −2.41 pt positivity, §3.5; sized as ln 1.292 × the laboratory step's ~15 % share of the ~8-day case delay ≈ −0.033, then discounted for re-samples and partial laboratory coverage); alert-table and investigation **+0.012** (the deferral indicator is gone and the alert table lost a province on three of six days; the isolation cascade still loses ~half its investigated suspects; Ituri's own point-of-entry tallies contradict each other on 14 November); contact follow-up **+0.008** (rate 82.6 % vs 81.2 % but the base collapsed 23.5 % in a day); publication **0.000** (down from +0.006 — **no gap at all** this week); security and stoppage **+0.010** (Yakoma laboratory non-operational with 51 blocked samples at the anchor, Tshopo reagent and fuel stock-outs, Bas-Uélé sending no sample, the Lolwa arson and Fataki suspension, two strikes) | cases 0.900 → 0.898; deaths 0.611 → 0.610 |
| 3 | `regime_log_sd` | 0.150 → **unchanged** | the indicators point in opposite directions again — laboratory +29 %, burial queue +64 %, contact base −23.5 % — so the honest width does not narrow | — |
| 4 | `w_pm_mean` | 0.312 → **0.318** | the three-week downtrend **stopped**: 0.3552, 0.3305, 0.3099, then **0.3212** this week, with a measured partial-week correction of essentially nil (§3.9). Corrected cohort 0.321; pooled with complete W45 0.3156; set between them. Higher `w_pm` is a **slower** setting for cases | cases 0.897 → 0.898 |
| 5 | `w_pm_conc` | 22 → **25** | the cohort reading rests on **six** published days, not five | ≈ 0 on the median; narrows the band slightly |
| 6 | `w_cte_mean` | 0.354 → **0.382** | **the largest move of the vintage.** Cohort Mon–Sat 0.4206; the partial-week correction is negative on all four measured windows, mean −0.0301, giving 0.391; midpoint with complete W45's 0.3737 is 0.383 (§3.9). Mechanistically it is **post-mortem ascertainment failing**, not fewer community deaths — so it is paid for in items 12 and 13 | deaths 0.619 → 0.610 (**faster**) |
| 7 | `w_cte_conc` | 15 → **16** | six days rather than five, but still wide because the daily readings run 0.424, 0.348, 0.263, 0.441, 0.481, 0.611 | — |
| 8 | `case_specimen_to_count_sdlog` | U(0.50,0.95) → **U(0.55,1.05)** | §3.6: the same-day carry-over of the laboratory step is **measured** at 1.0 % on 12 November and **47.2 % on the anchor day**. Level unchanged, because these are counts of samples of the day, not turnaround times | cases 0.896 → 0.898; widens the band |
| 9 | `death_to_pm_result_median` | U(1.85,4.60) → **U(2.00,5.00)** | queue depth **0.287 → 0.469 d (+63.5 %)** and swab throughput **133.0 → 93.3/day (−29.8 %)**, like-for-like with the same parser (§3.7a). Central anchor 3.225 → **3.500 d (+8.5 %)**, of which the regime unwind returns ≈ −1.0 %. Deliberately smaller than the queue alone would justify, because part of the apparent queue is a **stoppage** priced in item 12 | deaths 0.599 → 0.610 |
| 10 | `death_to_pm_result_sdlog` | U(0.72,1.20) → **U(0.75,1.28)** | the provinces pulled an order of magnitude apart inside one week: Ituri 44 swabs on the anchor day, North Kivu 67 → **7** → 50, Haut-Uélé 2–13, Tshopo **0 on four of six days** (§3.7b) | widens the death band |
| 11 | `q_cases_mean` | 0.150 → **0.155** | UP: a **new health zone** (Watsa, 11 November, 67 → 68 zones, 247 → 248 areas) and a **reactivated** one (Kambala, first case since 30 June) entered inside the cohort week, and the alert table lost a province on three of six days. DOWN: no publication outage, and the laboratory identity holds 6/6. Upper anchor unchanged (WHO 26 July: 272 of 839 cases = 32.4 %) | cases `still_+4` 0.065 → 0.066 |
| 12 | `q_deaths_mean` / `conc` | 0.200 / 18 → **0.208 / 17** | the channel's **size** grew while its **delivery** stayed at zero: fourteen days of silence after the withdrawn exercise (§3.2) against Tshopo at zero swabs on four of six days, Bas-Uélé with no burial on any cohort day, North Kivu securing bodies without a swab, Ituri at a 20 % failure rate, and 0 % of the bodies intercepted at Ituri's crossings swabbed (§3.7b). Upper anchor unchanged (WHO 26 July: 174 of 470 deaths = 37.0 %) | deaths 0.606 → 0.610; `still_+4` 0.080 → 0.083 |
| 13 | `H_deaths` | (0.14,0.19,0.18,0.13,0.36) → **(0.12,0.17,0.18,0.14,0.39)** | 0.03 further into >+4, on a second week of the same non-event. A channel silent for fourteen days has its mass later than +1 or +2; a death never swabbed can only enter by reconciliation, on an administrative timetable | deaths `still_+4` 0.077 → 0.083 |
| 14 | `H_cases` | (0.25,0.26,0.17,0.11,0.21) → **(0.27,0.27,0.16,0.10,0.20)** | slightly **nearer**: both dated laboratory blockages have stated near-term remedies (the Nord-Ubangi laboratory being **moved to Yakoma**; all 15 of Ituri's laboratories functioning on 12 November with three further proximity laboratories planned) and national throughput is up 29 %. Held back by the alert table losing a province and Bafwasende still stopped | cases `still_+4` 0.068 → 0.066 |
| 15 | `cut0_offset_days` | 5 → **5** | both readings land on data day 2026-11-14 (§2.3) | none; makes this week directly comparable with last |
| — | every remaining parameter (`case_onset_to_specimen_*`, `case_specimen_to_count_median`, `onset_to_death_*`, `cte_death_to_report_*`, `regime_clip`, `q_cases_conc`) | **unchanged** | their anchors (NEJM, Ebengo, WHO, the pooled EVD onset-to-death estimate) did not move, and the week's measured reporting environment is carried by the regime factor so the anchors stay pinned to their citations | — |

### 5.5 Calibration

**(a) Against the NEJM onset→sample statistic.** The living channel's onset→specimen median draws
to **4.45 d** (NEJM point 4.8, 95 % CrI 3.5–7.8). The *pooled* case-side onset→specimen quantity,
which mixes in the post-mortem channel's whole onset-to-death interval, is necessarily longer and
must not be compared with 4.8 directly.

**(b) Against this outbreak's own direct onset→REPORT measurement.** Ebengo *et al.*'s
Gamma(5.335, 0.620) has mean **8.605 d**, median **8.074 d**. The model's marginal case delay has
median **8.058 d** — agreement to **0.02 d**, closer than any previous vintage. The two still
differ in shape: the model's body is slower in the first days (CDF at 3.5 d: 0.171 vs 0.049) and
its tail fatter (at 14.5 d: 0.765 vs 0.928). Taking the gamma literally is the **`ebengo_shape`**
scenario of §9 (headline **0.953**, `still_+4` **0.026**): more missing now, recovered faster. The
gap between the two is the honest width of the case headline and is why the 90 % band runs
0.828–0.948.

**(c) Against the external delay range.** The model's case marginal (median 8.06 d) sits between
epiforecasts' Isiro-based ~4 d prior and Akhmetzhanov *et al.*'s 11.6 d mean for North Kivu
2018–19 / Tariq *et al.*'s terminal 11.9 d — inside the DRC-EVD literature range, nearer its slow
end, which is where a system with a contested alert table belongs.

**(d) Deaths.** Marginal median **1.80 d** — same-day/next-day treatment-centre deaths mixed with a
community post-mortem channel whose central anchor is 3.50 d. Of the deaths announced in the cohort
week, the model implies about **40 %** occurred in that same week (97 of the 242.0 7-day-equivalent
announced deaths in §7's central row), up from ~37 % a week ago: the higher `w_cte` more than
offsets the slower burial channel in the *announced-week* arithmetic even though it does not in the
headline, because the two statistics weight the channels differently.

**(e) Order-of-magnitude check on the >+4 death mass.** The model puts **8.3 %** of a week's
eventual deaths beyond four weeks. Applied to the ~5 570 confirmed deaths accumulated over the
epidemic's ~26 weeks, that is ≈ **460** deaths nationally arriving after four weeks. The Ituri
exercise alone would have delivered **314**, and Ituri is ~69 % of the burden. So the >+4 mass is
now roughly of the same order as what one observed exercise implies — closer than at any previous
vintage, but still at the low end, which is why §11 still ranks the batch channel as the top
uncertainty and why `big_batch` (`still_+4` = 0.154) remains the relevant upside scenario.

### 5.6 An independent hand-check of the headline

`_handcheck.py` reproduces every `p_k` from three quantities only — the tabulated marginal delay
CDF, the cut, and `q`/`H` — using **log-linear interpolation** rather than the model's own
lognormal evaluation, i.e. a different numerical route. For `cut_0 = 5`:

| occurrence day *u* | Mon 0 | Tue 1 | Wed 2 | Thu 3 | Fri 4 | Sat 5 | Sun 6 |
|---|---|---|---|---|---|---|---|
| delay available (d) | 5.5 | 4.5 | 3.5 | 2.5 | 1.5 | 0.5 | **−0.5** |
| `F(t)` cases | 0.3300 | 0.2521 | 0.1706 | 0.0916 | 0.0284 | 0.0010 | **0** |
| `F(t)` deaths | 0.7972 | 0.7511 | 0.6883 | 0.5991 | 0.4583 | 0.1617 | **0** |
| weight `w_u` | 0.1429 | 0.1429 | 0.1429 | 0.1429 | 0.1429 | 0.1429 | 0.1429 |

Cases: weighted sum **0.1248**, × (1 − q = 0.845) = **0.1055** against the model's median `p_0` of
**0.1016** — a Jensen gap of 0.004, well inside the 0.02 tolerance. Deaths: 0.4937 × 0.792 =
**0.3910** against **0.3901**. Every one of the ten `p_k` values reproduces within **0.0097**
(`_handcheck.json`), and `_check.py` asserts it.

---

## 6. Results

### 6.1 Cumulative reported share of the week-46 cohort, `p_k` (medians)

| series | p_0 | p_+1 | p_+2 | p_+3 | p_+4 |
|---|---|---|---|---|---|
| DRC cases | **0.102** | 0.521 | 0.769 | 0.881 | 0.934 |
| DRC deaths | **0.390** | 0.737 | 0.826 | 0.881 | 0.917 |

### 6.2 The conditional weekly delay PMF (this *is* the delay distribution)

| series | lag 0 | +1 | +2 | +3 | +4 | >+4 |
|---|---|---|---|---|---|---|
| **DRC cases** | **0.102** | 0.416 | 0.245 | 0.109 | 0.051 | **0.066** |
| **DRC deaths** | **0.390** | 0.340 | 0.083 | 0.048 | 0.030 | **0.083** |

Read: of the week-46 cases that will ever be confirmed, about **10 %** are in that week's own
totals, **42 %** arrive in the first following week, and about **7 %** take longer than four weeks.
Deaths report on time **3.8×** more often (39 %) because intra-treatment-centre deaths enter the
same day's table and community post-mortem confirmations follow within a couple of days — but their
residual tail remains the **harder** one and, for the third vintage running, **larger than the
cases' tail** (0.083 vs 0.066), with the gap now widening, because what is left is retrospective
**attribution** and a refusal-driven physical queue rather than laboratory confirmation. A lag-0
case completeness of 0.10 sits near the low end of the NobBS case studies (~4 % for dengue in
Puerto Rico; >80 % for US ILI), which is where a system with an ~8-day onset-to-publication median
and an unpublished cohort Sunday belongs.

### 6.3 Deliverable fractions — medians and 90 % intervals (full 10 %…90 % bands in the CSV)

**Cases**

| quantity | horizon | week ending | median | 90 % interval |
|---|---|---|---|---|
| `unreported_this_week` | 0 | 2026-11-15 | **0.898** | 0.828 – 0.948 |
| `late_report_fraction` | +1 | 2026-11-22 | 0.416 | 0.337 – 0.492 |
| `late_report_fraction` | +2 | 2026-11-29 | 0.245 | 0.186 – 0.306 |
| `late_report_fraction` | +3 | 2026-12-06 | 0.109 | 0.071 – 0.156 |
| `late_report_fraction` | +4 | 2026-12-13 | 0.051 | 0.028 – 0.086 |
| `still_unreported_fraction` | +1 | 2026-11-22 | 0.479 | 0.355 – 0.601 |
| `still_unreported_fraction` | +2 | 2026-11-29 | 0.231 | 0.147 – 0.330 |
| `still_unreported_fraction` | +3 | 2026-12-06 | 0.119 | 0.065 – 0.194 |
| `still_unreported_fraction` | **+4** | 2026-12-13 | **0.066** | 0.030 – 0.124 |

**Deaths**

| quantity | horizon | week ending | median | 90 % interval |
|---|---|---|---|---|
| `unreported_this_week` | 0 | 2026-11-15 | **0.610** | 0.484 – 0.731 |
| `late_report_fraction` | +1 | 2026-11-22 | 0.340 | 0.261 – 0.417 |
| `late_report_fraction` | +2 | 2026-11-29 | 0.083 | 0.040 – 0.146 |
| `late_report_fraction` | +3 | 2026-12-06 | 0.048 | 0.018 – 0.113 |
| `late_report_fraction` | +4 | 2026-12-13 | 0.030 | 0.009 – 0.087 |
| `still_unreported_fraction` | +1 | 2026-11-22 | 0.263 | 0.137 – 0.424 |
| `still_unreported_fraction` | +2 | 2026-11-29 | 0.174 | 0.078 – 0.319 |
| `still_unreported_fraction` | +3 | 2026-12-06 | 0.119 | 0.048 – 0.241 |
| `still_unreported_fraction` | **+4** | 2026-12-13 | **0.083** | 0.030 – 0.185 |

**Coherence.** The identities hold **exactly on every draw**. The published numbers are **marginal
quantiles**, and quantiles do not add, so the medians satisfy them only approximately: cases
0.416 + 0.245 + 0.109 + 0.051 + 0.066 = 0.887 against `unreported_this_week` 0.898 (residual
**−0.011**); deaths 0.340 + 0.083 + 0.048 + 0.030 + 0.083 = 0.584 against 0.610 (residual
**−0.026**). At **every** quantile level `still_unreported` is non-increasing in *k* and no larger
than `unreported_this_week`, which is automatic because those inequalities hold draw by draw.

**Speed of backfill.** Four weeks recover **0.898 − 0.066 = 0.832** of the cohort's cases — **93 %**
of everything the delay will ever return — and **0.610 − 0.083 = 0.527** of the deaths, **86 %**.
For cases the missing mass roughly halves each week for two weeks (0.898 → 0.479 at +1 → 0.231 at
+2); for deaths the **first** following week alone returns 0.610 − 0.263 = **0.347**, i.e. **66 %** of everything the four weeks recover (0.610 → 0.263),
after which the residual decays slowly because what remains is attribution and a refusal-driven
burial queue, not laboratory confirmation.

---

## 7. Implied late counts (context only — the deliverable is fractions)

From `_implied_counts.py`. The volume *announced* in a reporting week draws on several occurrence
weeks, so with a weekly cohort `C` growing at log rate `ρ` per week and the §6.2 PMF `f_j` (the >+4
mass placed at 5.5 weeks), `announced_W = C_W · Σ_j f_j e^{−ρ j}`, hence `C_W = announced_W / S`.

**The completion rule was tested again and this time it was accurate.** The 2026-11-10 vintage used
the two-week Mon–Sat share (0.8357 / 0.8683) and projected a complete W45 of **464.3 cases /
226.9 deaths**; the realised W45 is **458 / 228** — errors of **+1.4 %** and **−0.5 %**, against
+7.0 % / +9.1 % the vintage before. The retired six-week rule (0.8378 / 0.8479) would have given
463.2 / 232.4: +1.1 % and +1.9 %, slightly worse on deaths. The two-week rule is kept.

| week ending | 10-11 | 10-18 | 10-25 | 11-01 | **11-08** |
|---|---|---|---|---|---|
| realised Mon–Sat share, cases | 0.8099 | 0.8004 | 0.8110 | 0.8623 | **0.8472** |
| realised Mon–Sat share, deaths | 0.8069 | 0.8145 | 0.8386 | 0.9038 | **0.8640** |

| completion rule | Mon–Sat share (cases / deaths) | 7-day-equivalent announced |
|---|---|---|
| **two-week share (central)** | 0.8548 / 0.8844 | **451.5 / 242.0** |
| six-week share | 0.8347 / 0.8462 | 462.4 / 252.9 |
| flat Sunday (6/7) | 0.8571 / 0.8571 | 450.3 / 249.7 |

| ρ (per week) | | cohort | on time | +1 | +2 | +3 | +4 | after +4 |
|---|---|---|---|---|---|---|---|---|
| **0.000 (model's own tilt — central)** | cases | **457** | 46 | 190 | 112 | 50 | 23 | 30 |
| | deaths | **249** | 97 | 84 | 21 | 12 | 7 | 21 |
| −0.005 cases / +0.083 deaths (metric-specific) | cases | 453 | 46 | 188 | 111 | 49 | 23 | 30 |
| | deaths | 274 | 107 | 93 | 23 | 13 | 8 | 23 |
| 0 (flat) | cases | 457 | 46 | 190 | 112 | 50 | 23 | 30 |
| | deaths | 249 | 97 | 84 | 21 | 12 | 7 | 21 |

On the central row, about **190 + 112 + 50 + 23 = 375 cases** and **84 + 21 + 12 + 7 = 124 deaths**
of the week-46 cohort are expected to arrive as late reports over the four weeks to 2026-12-13,
with about **30 cases** and **21 deaths** arriving later still. **The CSV fractions do not depend on
`ρ`, on the completion rule, or on any number in this section.**

**Two cross-checks against directly measured quantities.**
- The postponed-burial queue stood at **31 bodies** on 13 November. At the cohort week's own
  confirmation yield per body swabbed (124 community post-mortem confirmations / 560 bodies swabbed
  over the six matched days = **22.1 %**), that queue holds about **6.9** expected confirmed
  community deaths, **3.2 %** of the 214-death observed cohort and **5.5 %** of the 124 late deaths
  the model expects over +1…+4 — consistent with the model putting **68 %** of the deaths' late mass
  at +1, since the queue is only ~0.47 d deep on a service rate of ~93 bodies/day and the rest of
  the late mass is attribution, not queueing.
- The **51 samples blocked at Yakoma** on the anchor day, at the cohort week's national positivity
  of 11.24 %, imply about **5.7** confirmations held outside the anchor — **1.5 %** of the 375 late
  cases expected over +1…+4, and the right order for one small province's laboratory being down for
  three days inside a delay dominated by the onset→specimen interval. The **118 of North Kivu's 250
  samples** still in process on the anchor day imply about **13** more at the same positivity, i.e.
  roughly 19 confirmations of a single day's work sitting behind the cut in just those two places.

---

## 8. Comparison with the 2026-11-10 vintage, and what changed

### 8.1 What the series has since revealed — six ex-post tests

The deliverable itself **cannot** be scored (§4.2). Six things *are* now observable.

**1. The Ituri harmonisation still has not come back, and the stock it would clear grew.** The
previous note trimmed `q_deaths` to 0.200 and read the channel as "smaller but slower". Fourteen
days on, delivery remains zero (§3.2) while the never-swabbed population visibly grew (§3.7b).
*Changed in response:* `q_deaths` → **0.208** with a wider prior **and** `H_deaths`' >+4 mass →
**0.39**. This week the two moves **reinforce** rather than cancel, which is the honest result:
**the channel looks larger and later**.

**2. Previous uncertainty #7 — whether the testing squeeze's reversal was noise — is answered
emphatically.** Throughput did not merely recover, it rose **29.2 %** like-for-like while positivity
fell **2.41 pt** (§3.5). *Changed in response:* `regime_log_mean` +0.020 → **+0.010**, with the
testing component charged −0.020 on an explicit arithmetic (§5.4 item 2).

**3. Previous uncertainty #6 — that `w_pm`'s correction rested on a single matched window — is
answered, and the previous vintage's judgement was right.** The W45 matched correction is
**+0.0010**, confirming the ≈ 0 reading and refuting the +0.0140 W43 outlier for a second time
(§3.9). *Changed in response:* nothing structural; `w_pm` simply follows the data up to **0.318**
because the downtrend stopped.

**4. Previous uncertainty #7 of that note — "the burial-queue improvement rests on three days; if
the queue rebuilt over the weekend, `death_pm_as_prev` is nearer" — is answered: it rebuilt, and
then some.** 0.287 → 0.469 d with throughput down 29.8 % (§3.7a). *Changed in response:*
`death_to_pm_result_median` → **U(2.00, 5.00)** and its sd-log widened. The previous note's own
flagged downside was the one that happened.

**5. §7's completion rule was tested and was accurate this time** (+1.4 % cases, −0.5 % deaths,
against +7.0 % / +9.1 % the vintage before). *Changed in response:* the two-week rule is retained
as central and the six-week alternative is no longer better on both metrics.

**6. The reference series got cleaner, not dirtier.** The GitHub mirror now runs to the anchor day
itself (last week it lagged by one); the laboratory identity holds 6/6 (2/2 plus a reversing −1 last
week); the stated cumulative totals match the series on every cohort day for both metrics; the
death split closes 12/12; and no past data day has been restated. *Changed in response:* nothing in
the model; the publication-outage charge in the regime scorecard falls to **zero**.

### 8.2 Architecture check

Running this vintage's model with **every** judgement call — including the cut — reset to its
2026-11-10 value (`_sensitivity.py`, scenario `ALL_as_prev`, 120 000 draws) returns cases
`unreported_this_week` **0.895** / `still_+4` **0.062** and deaths **0.601** / **0.071**, against
that vintage's published **0.896 / 0.062** and **0.601 / 0.071**. Reproduced to Monte-Carlo noise
(≤ 0.001). The machine is unchanged — including the NumPy replacements for SciPy's normal CDF and
incomplete gamma, separately checked against closed-form values in `_check.py` — so the entire
movement in this week's numbers is attributable to the named parameter updates of §5.4.

### 8.3 Side by side, and what moved

| | lag 0 | +1 | +2 | +3 | +4 | >+4 | ⇒ `unreported_this_week` | ⇒ `still_+4` |
|---|---|---|---|---|---|---|---|---|
| cases, 2026-11-10 published (`cut_0` = 5) | 0.104 | 0.417 | 0.246 | 0.109 | 0.050 | 0.062 | 0.896 | 0.062 |
| **cases, this vintage (`cut_0` = 5)** | **0.102** | 0.416 | 0.245 | 0.109 | 0.051 | **0.066** | **0.898** | **0.066** |
| cases, this vintage at `cut_0` = 6 | — | — | — | — | — | — | 0.850 | 0.063 |
| deaths, 2026-11-10 published (`cut_0` = 5) | 0.399 | 0.352 | 0.083 | 0.044 | 0.026 | 0.071 | 0.601 | 0.071 |
| **deaths, this vintage (`cut_0` = 5)** | **0.390** | 0.340 | 0.083 | 0.048 | 0.030 | **0.083** | **0.610** | **0.083** |
| deaths, this vintage at `cut_0` = 6 | — | — | — | — | — | — | 0.515 | 0.082 |

**The cut did not move, so nothing here is a convention artefact.** Decomposing with the
`*_as_prev` scenarios of §9 (each is base − scenario):

- **cases +0.002**: tilt **+0.002**, `case_specimen_to_count_sdlog` **+0.002**, `w_pm` **+0.001**,
  regime **−0.002**, `q` ≈ 0. Sum +0.003, the rest Monte-Carlo noise.
- **deaths +0.009**: `death_to_pm` **+0.011**, tilt **+0.005**, `q_deaths` **+0.004**, `H` **+0.001**,
  regime **−0.001**, `w_cte` **−0.009**. Sum +0.011, the rest noise and the sd-log widening.
- **deaths `still_+4` +0.012**: `H_deaths` **+0.006**, `q_deaths` **+0.003**, the burial channel
  **+0.002**. They reinforce, where last week they cancelled.
- **cases `still_+4` +0.004**: `w_pm`, the wider laboratory sd-log and `q` push up, `H_cases`
  **−0.002** pushes down.

Across the six previous vintages `still_+4` ran 0.053 → 0.049 → 0.048 → 0.058 → 0.066 → 0.062 for
cases and 0.039 → 0.040 → 0.039 → 0.048 → 0.071 → 0.071 for deaths. Both residuals rise this week,
and the deaths' residual is now **26 % above** the cases'.

---

## 9. Sensitivity (`_sensitivity.json`, 120 000 draws per scenario)

Medians of `unreported_this_week` / `still_+4`:

| scenario | cases | deaths |
|---|---|---|
| **base (`cut_0` = 5, both readings agree)** | **0.898 / 0.066** | **0.610 / 0.083** |
| `cut0_6` — the spec-literal "end of Sunday" reading | 0.850 / 0.063 | 0.515 / 0.082 |
| `cut0_4` — a notional day less | 0.937 / 0.070 | 0.700 / 0.084 |
| `fast_cases` — onset→specimen anchor 25 % lower | 0.872 / 0.059 | — |
| `slow_cases` — onset→specimen anchor 25 % higher | 0.919 / 0.076 | — |
| `slow_aggregation` — specimen→count median raised to U(0.80, 2.40) | 0.913 / 0.068 | — |
| `spec_to_count_sd_as_prev` — laboratory dispersion back at last week's | 0.896 / 0.066 | — |
| `no_batch` — batch channel off (q = 0) | 0.879 / 0.043 | 0.504 / 0.010 |
| `big_batch` — batch channel roughly doubled | 0.916 / 0.087 | 0.707 / 0.154 |
| `q_deaths_at_harmonisation_rate` — `q_deaths` set literally to the Ituri 8.4 % | — | 0.547 / 0.038 |
| `q_deaths_at_who_upper_anchor` — `q_deaths` at the WHO 37.0 % reconciliation rate | — | 0.691 / 0.143 |
| `flat_growth` — no occurrence tilt and no tilt uncertainty | 0.898 / 0.066 | 0.609 / 0.083 |
| `tilt_cases_only` — tilt at the cases' own reading (−0.00074) | 0.898 / 0.066 | 0.609 / 0.083 |
| `tilt_deaths_only` — tilt at the deaths' own reading (+0.01182) | 0.901 / 0.066 | 0.615 / 0.083 |
| `tilt_complete_week` — tilt at the complete-week W45-vs-W44 mean (−0.00552) | 0.897 / 0.066 | 0.607 / 0.083 |
| `regime_as_prev` — regime back at +2 % | 0.900 / 0.067 | 0.611 / 0.083 |
| `w_pm_as_prev` — post-mortem share back at 0.312 | 0.897 / 0.066 | — |
| `w_cte_as_prev` — intra-CTE share back at 0.354 | — | 0.619 / 0.083 |
| `w_cte_at_cohort_reading` — intra-CTE share at the raw cohort 0.4206 | — | 0.597 / 0.082 |
| `w_cte_at_africacdc_share` — intra-CTE share at 0.350, the Africa CDC/MSF community reading | — | 0.619 / 0.083 |
| `q_as_prev` — q back at 0.150 / 0.200 | 0.898 / 0.065 | 0.606 / 0.080 |
| `H_as_prev` — batch timing back at last week's | 0.898 / 0.068 | 0.609 / 0.077 |
| `death_pm_as_prev` — burial channel back at U(1.85, 4.60) | — | 0.599 / 0.081 |
| `death_pm_full_queue_move` — burial median raised by the full +63.5 % queue reading | — | 0.617 / 0.084 |
| `tilt_as_prev` — tilt back at −0.010/day | 0.896 / 0.066 | 0.605 / 0.083 |
| `ALL_as_prev` — every parameter *and the cut* at its 2026-11-10 value | 0.895 / 0.062 | 0.601 / 0.071 |
| **`ebengo_shape`** — case routine delay replaced by Gamma(5.335, 0.620) | **0.953 / 0.026** | — |

*(A dash means the scenario does not act on that metric; `ebengo_shape` bypasses the regime factor
and so produces no death row.)*

The **cut convention** remains the largest single lever (−4.8 / +3.9 points for cases, −9.5 / +9.0
for deaths) — but it is not a judgement call this week, because both defensible readings land on
the same data day and only the spec-literal reading differs (§2.3). The **delay shape**
(`ebengo_shape`) is the second largest for cases and a genuine open question. The **batch channel**
still dominates the death tail: switching it off drives the death `still_+4` to **0.010**, doubling
it to **0.154** — the clearest possible statement that the death residual at +2…+4 and beyond is
*attribution and a burial queue*, not laboratory confirmation. The two literal readings of the
channel's size bracket the death headline at **0.547** (the Ituri 8.4 %) and **0.691** (the WHO
37.0 %); the chosen 0.208 sits between them, nearer the lower. The **burial channel** is the
largest death-side judgement this week: holding it at last week's value would have put the death
headline at **0.599** instead of 0.610, and taking the queue measurement literally would have put
it at **0.617**.

---

## 10. Self-check

`/usr/bin/python3.13 -I reasoning/code/2026-11-17_future-underreporting-full_check.py` →
**1 802 checks, PASSED (0 failures)**.

- header matches exactly
  `forecast_date,anchor_date,current_week_ending,country,metric,quantity,horizon,horizon_week_ending,lo90,lo80,lo70,lo60,lo50,lo40,lo30,lo20,lo10,median,hi10,hi20,hi30,hi40,hi50,hi60,hi70,hi80,hi90`
- **18 rows**, 9 per metric (1 + 4 + 4); exactly the required set of (metric, quantity, horizon)
  keys, no duplicates; **row ordering identical to `forecasts/future_underreporting/2026-11-10_full.csv`**
  (asserted by reading that file)
- `forecast_date` 2026-11-17, `anchor_date` **2026-11-14** and `current_week_ending` **2026-11-15**,
  the latter two **recomputed independently** from `DRC_numerical_data_daily.csv`; `country` = DRC
  on every row
- anchor values recomputed independently from the processed CSV: **11 376 / 5 568**
- `horizon` = `0` only for `unreported_this_week` and `+1`…`+4` otherwise; `horizon_week_ending` =
  `current_week_ending + 7k` on every row (2026-11-15, 11-22, 11-29, 12-06, 12-13), and
  `days_from_anchor` = 8 / 15 / 22 / 29 at +1…+4 as the pipeline frame specifies
- every value in **[0, 1]** and written to **3 decimal places**
- ordering `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90` on all 18 rows
- coherence identities hold **exactly on every Monte-Carlo draw** (asserted at `atol = 1e-9`, on
  fresh draws inside the check) and within **0.026** on the medians; the check prints each residual
- `still_unreported` non-increasing in *k* and ≤ `unreported_this_week` at **all 19** quantile
  levels for both metrics
- both published medians are ≥ the structural floor of **1/7 = 0.1429** implied by the unpublished
  cohort Sunday at a flat occurrence tilt
- frame reconciles with the in-repo series: cohort Mon→Sat totals **386 / 214**; previous week
  like-for-like **388 / 197**; complete W45 **458 / 228** and W44 **472 / 239**; all six cohort data
  days present in both the series and the SitRep record with only the Sunday missing; the death
  split closes **12/12**; the laboratory identity holds **6/6** with positives 52/72/83/57/62/60;
  every stated-vs-series gap is zero; no backlog-dump exceedance on either metric; `cut_0`'s data
  day is the anchor **and** its SitRep was published on or before `current_week_ending`, confirmed
  independently by the pharma summary's wording; publication lag is 1 day on 52 of 53 reports with
  the single 2026-10-11 exception; no `prior_forecasts/` mount exists
- series integrity: monotone in cases throughout; 2026-11-07, 2026-11-01, 2026-10-31, 2026-10-30,
  2026-10-24, 2026-10-18 and 2026-10-11 all unrestated; no row carries one metric only; SitRep
  N°169's stated 5 372 recorded and **not** re-applied fourteen days on
- composition: complete-W45 `w_pm` 0.3099 / `w_cte` 0.3737, cohort-week 0.3212 / 0.4206 from
  124/386 and 90/214; all four measured `w_cte` partial-week corrections negative with mean
  −0.0301; both matched `w_pm` corrections within ±0.005 of zero; `w_cte_mean` **is** the midpoint
  of the corrected cohort reading and complete W45 (asserted arithmetically)
- testing: like-for-like throughput **+29.17 %** and positivity **−2.41 pt**, on totals 2 971/334
  against 2 300/314
- burial channel: the parser reproduces the previous vintage's 0.227 and 0.347 depths exactly;
  cohort mean 0.469 against 0.287, **+63.5 %**; swab throughput 93.3 against 133.0, **−29.8 %**
- the direct specimen-side measurements: 51 Yakoma samples blocked on the anchor day, 18 on the
  12th and 13th; North Kivu 3 of 309 in process on the 12th and **118 of 250 (47.2 %)** on the 14th
- the regime **scorecard sums exactly to `regime_log_mean`**, with the publication charge at zero
  and the testing charge negative
- the NumPy replacements for SciPy are checked against closed-form values: the normal CDF at six
  points to 1e-10, and the regularised lower incomplete gamma against `1 − e^{−x}` (a = 1) and
  `erf(√x)` (a = ½) at four points to 2e-9
- the **hand-check** reproduces all ten `p_k` from the tabulated delay CDF by a different numerical
  route, within **0.0097**, and its structural floor equals 1/7 exactly
- the architecture check reproduces the 2026-11-10 published medians within 0.001
- calibration: the living channel's onset→specimen median lies inside the NEJM 95 % CrI, and the
  case marginal delay median (8.058 d) lies within 0.02 d of this outbreak's own onset→report
  measurement and inside the external DRC-EVD range
- the previous vintage's completion rule is scored: **+1.38 %** on cases and **−0.48 %** on deaths
- every parameter in the diagnostics carries a justification string **and** its 2026-11-10 value
- every current-outbreak figure traces to `data/processed/DRC_numerical_data_daily.csv`,
  `data/processed/DRC_numerical_data_daily_metadata.json`,
  `data/spread-summaries/spread_summary.json`, `data/context-summaries/context_summary.json`,
  `data/npi-summaries/npi_summary.json` or `data/pharma-summaries/pharma_summary.json`; every web
  input carries a URL and a date in §1.2

---

## 11. Main uncertainties, ranked

1. **How much of the week-46 death cohort will arrive only through a reconciliation exercise, and
   when.** The one measured exercise (+314 deaths across 97 % of Ituri's health zones) has now
   delivered nothing for fourteen days, while the stock of never-swabbed deaths it would have to
   clear measurably grew (§3.7b). `q_deaths` was raised to 0.208 and its mass pushed further out,
   and §5.5e shows that one such exercise, scaled nationally, is now of the same order as the
   model's whole >+4 death backfill. If exercises of that size recur, `big_batch`
   (`still_+4` = **0.154**) is nearer the truth; if the withdrawal means the figures were simply
   wrong, `q_deaths_at_harmonisation_rate` (`still_+4` = 0.038) is. This remains the widest live
   uncertainty and is why the death `still_+4` band runs 0.030–0.185.
2. **Whether the unswabbed deaths are LATE or NEVER.** Tshopo swabbed no body on four of six cohort
   days; Bas-Uélé buried none at all; Ituri's crossings swabbed none of the bodies they intercepted.
   Whether those deaths become very late *confirmed* deaths (this deliverable) or never-reported
   ones (the separate under-reporting task) is **not determinable from the repository**, and the
   split moves `still_+4` directly. This rose from fifth to second place this week.
3. **The delay shape, not just its level** (§5.5b, §9). The model's median now matches this
   outbreak's own direct onset→report measurement to **0.02 d**, but its body is slower and its tail
   fatter. Taken literally that gamma gives `unreported_this_week` **0.953** and `still_+4`
   **0.026** — simultaneously a *higher* headline and a *faster* backfill.
4. **The delay PMF is constructed, not fitted** (§4.1), and cannot be validated against realised
   backfill from this repository, now or later (§4.2).
5. **The testing improvement may be partly compositional.** +29.2 % throughput is measured on
   denominators that now mix new suspects, control re-samples and post-mortem samples, and that
   cover only the laboratories that transmitted (§4.7). If the new-suspect throughput rose much less
   than 29 %, the regime charge is too generous and `regime_as_prev` (cases 0.900) is nearer.
6. **The burial queue rests on three days that differ by a factor of two** (0.662, 0.316, 0.431,
   §4.6). `death_pm_as_prev` (0.599) and `death_pm_full_queue_move` (0.617) bracket the death
   headline on this account alone.
7. **`w_cte` moved 0.028 in one week on a volatile daily series** (0.263 to 0.611 across six days).
   The scenarios bracket it at 0.597 (raw cohort reading) and 0.619 (last week's value, which is
   also where the Africa CDC/MSF community share would put it). The interpretation in §3.9 — that
   the rise is ascertainment failure, not a change in where people die — is a judgement the
   repository supports but does not prove.
8. **The investigation-deferral indicator has disappeared** (§4.3). The alert table's provincial
   coverage is being used as a proxy; if the underlying deferral is much worse than that proxy
   suggests, the case headline is understated by roughly the size of the `regime_as_prev` move.
9. **The occurrence tilt is a compromise between two metrics now 0.0126/day apart and of opposite
   sign** (§3.1). Its effect on the CSV is ≤ 0.005 (`tilt_cases_only` / `tilt_deaths_only` in §9),
   but it drives §7's deflator, which is why §7 shows cohorts of 453–457 cases and 249–274 deaths.
10. **Sub-national heterogeneity is averaged away** across eight provinces, 68 health zones and a
    national series dominated by Ituri at ~69.1 % of cumulative cases — although North Kivu's 7-day
    average overtook Ituri's in the week before the cohort (UKHSA week 45), so the national mixture
    is shifting towards a province whose post-mortem channel swung from 67 swabs to seven and back
    inside four days.
11. **External tolls for the same dates still disagree by hundreds of deaths** (§3.10). None is used
    as a count here, and the one outlet that reproduces the anchor exactly (Outlook India,
    16 November: 11 376 / 5 568 as of 14 November) names no source.
