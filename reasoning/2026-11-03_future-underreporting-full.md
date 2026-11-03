# Reporting-delay / backfill nowcast — most recent reporting week
## 2026 Bundibugyo virus disease outbreak, Democratic Republic of the Congo

| | |
|---|---|
| **forecast_date** | **2026-11-03** (Tuesday) |
| **information cutoff** | 2026-11-03T00:00:00Z |
| **current_week_ending** | **2026-11-01** (Sunday) — ISO week **2026-W44**, Mon 2026-10-26 → Sun 2026-11-01 |
| **anchor_date** | **2026-10-31** — INSP SitRep **N°170**, cumulative **10 467** confirmed cases / **5 103** confirmed deaths |
| **country** | DRC only |
| **output** | `forecasts/future_underreporting/2026-11-03_full.csv` — 18 rows (2 metrics × (1 + 4 + 4)) |

> **Headline.** Of the week-44 cohort that will eventually be reported as confirmed,
> **90.2 %** of cases (90 % interval 0.833–0.950) and **62.0 %** of deaths (0.495–0.738) were **not
> yet** in the national totals at the end of that week. Four weeks of backfill recover
> 0.902 − 0.066 = **0.836** of the cases (93 % of everything the delay will ever return) and
> 0.620 − 0.071 = **0.549** of the deaths (89 %).

> **The cut is the same as last week, so the comparison is direct.** `cut_0 = 5` on both the
> anchor-based and the publication-based reading again (§2.3), exactly as at the 2026-10-27
> vintage. No convention adjustment is needed: cases moved **+0.001** (0.901 → 0.902) and deaths
> **+0.035** (0.585 → 0.620); the four-week residual `still_unreported_+4` moved **+0.008** for
> cases (0.058 → 0.066) and **+0.023** for deaths (0.048 → 0.071).

> **What drove it: a measured retrospective death harmonisation.** On **29 October 2026** INSP and
> the Ituri incident-management system carried out a data-harmonisation exercise covering **97 %**
> of the province's health zones that raised Ituri's cumulative confirmed deaths from **3 436 to
> 3 750** (+**314**, 8.4 % of the province's post-revision total) and took the national cumulative
> to **5 372** in SitRep N°169 — and SitRep N°170 then reported **5 103**, i.e. the revision was
> **withdrawn** (§3.2). That is the first direct, in-outbreak measurement of the retrospective
> death-attribution channel this deliverable has ever had, and it is what lifts `q_deaths` and the
> deaths' beyond-four-weeks mass (§5.4 items 7 and 9).

> **What this is.** For the cohort of DRC cases whose **symptom onset** (and deaths whose **date of
> death**) falls inside ISO week 44 **and that will eventually be reported as confirmed**, this note
> estimates the fraction **not** yet in the national totals as of the end of that week
> (`unreported_this_week`, horizon 0), the **incremental** fraction arriving as late reports in each
> of the next four reporting weeks (`late_report_fraction`, +1…+4), and the **cumulative** fraction
> still missing at the end of each of those weeks (`still_unreported_fraction`).
>
> **Denominator.** Every fraction is of the **eventually-reported** week-44 cohort. Occurrences that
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
| `data/processed/DRC_numerical_data_daily.csv` | national cumulative confirmed cases / deaths by INSP SitRep **data day**; every weekly total, every daily increment and the anchor in §2–§3 | 2026-05-14 → **2026-10-31** (10 467 / 5 103) |
| `data/processed/DRC_numerical_data_daily_metadata.json` | anchor provenance: `insp_gap_fallbacks` records SitRep **N°170** for data day **2026-10-31**, values 10 467 / 5 103, post `https://insp.cd/sitrep-n170-mve-bdbv-31-10-2026/`. **The same structure records SitRep N°169 for data day 2026-10-30 with cumulative deaths 5 372** — the harmonisation value the processed series does not carry (§3.2). The GitHub mirror (`INRB-UMIE/BDBV2026-Data`) runs only to **2026-10-29** (10 351 / 5 026); 10-30 → 10-31 come from the INSP fallback | — |
| `data/spread-summaries/spread_summary.json` | per-SitRep **national daily line** for N°164–N°170 (data days 2026-10-25 → 2026-10-31): new confirmations, community post-mortem deaths, intra-treatment-centre deaths, stated day totals, stated cumulative totals, samples analysed and positives; `report_history` (publication lag, 40 SitReps since 2026-09-20) | INSP to **2026-10-31** |
| `data/context-summaries/context_summary.json` | the **Ituri harmonisation** record of §3.2; the national alert and investigation tables; the Tshopo health-personnel strike; the Tshopo burial/post-mortem stoppage; the Bas-Uélé providers' strike; provincial reporting outages; WHO's 19 October laboratory-network line | INSP to **2026-10-31**; Africa CDC to 2026-11-01 |
| `data/npi-summaries/npi_summary.json` | Ituri, North Kivu, Tshopo, Haut-Uélé and Bas-Uélé safe-burial alerts, burials carried out, bodies swabbed, burials **postponed to the following day**, swab failures, and the national contact-follow-up series, for every observed cohort-week day | to 2026-10-31 |
| `data/pharma-summaries/pharma_summary.json` | the publication convention in words ("INSP reported for **26 October 2026** (reported **27 October 2026**)"); Africa CDC's brief published **1 November 2026** for reporting date 30 October, including the burning of a building of the Bafwasende treatment centre | to 2026-11-01 |
| `data/web_research/flexible_summary.json` | the delay anchors (Ebengo *et al.*; IDM; Nash *et al.*), unchanged from the previous vintages | — |
| `data/web_research/other_findings_summary.json` | the two pre-cutoff reporting-environment items of §3.8: the **incompatible national tolls at the turn of November** (which independently names the retrospective adjustment mechanism, and whose US-CDC and AP figures reproduce the in-repo series exactly at two data days) and the Kasindi data-quality caveat | to 2026-11-02 |
| `data/web_research/{acceptance,effectiveness}_summary.json`, `screened_sources.json`, `flexible_screened_sources.json` | screened; no further reporting-delay content beyond the above | to 2026-11-03 |
| `data/raw/bdbv2026_mobility_data/` + `data/processed/README_bdbv2026_mobility_data.md` | manifest `checked_at` **2026-07-27T00:18:32Z**, unchanged; the newest component predates the cohort Monday by **13 weeks** | — |
| `forecasts/future_underreporting/2026-10-27_full.csv`, `reasoning/2026-10-27_future-underreporting-full.md`, `reasoning/code/2026-10-27_future-underreporting-full_{frame,sensitivity}.json` (and the 10-20 / 10-13 vintages) | the previous vintages, used as a **prior** and as an **ex-post test** (§8), not copied. **No `prior_forecasts/` mount is present** (checked: `./prior_forecasts`, `/home/user/prior_forecasts`, `/prior_forecasts`, `<repo>/prior_forecasts` — all absent; `frame.prior_forecasts_mount`), so the in-repo copies were used | — |

**Revision check.** The **processed** series is monotone non-decreasing throughout and **no past data
day has been restated**: the 2026-10-27 vintage's anchor (2026-10-24 = 9 964 / 4 841), 2026-10-18
(9 552 / 4 602), 2026-10-11 (9 066 / 4 381) and 2026-09-27 (8 116 / 3 924) are all unchanged in the
re-synced file, so those vintages' arithmetic still stands (`frame.series_integrity.revision_check`;
re-asserted independently in `_check.py`). **The source narrative is a different matter this week:
see §3.2.**

**The 2026-10-30 blank death cell.** The processed row for 2026-10-30 carries cases 10 414 but **no**
death value (`frame.series_integrity.rows_with_one_metric_missing`), because SitRep N°169 published a
cumulative death total (5 372) that the next report contradicted. The two-day increment resolves
exactly: 5 103 − 5 026 = **77** = 32 (30 Oct) + 45 (31 Oct), the two stated day totals
(`frame.narrative_vs_series`), so the cohort-week death total is unaffected. The 2026-10-07 /
2026-10-08 rows still carry no cumulative value at all; both fall outside this cohort week and
outside the comparison window.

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
  **symptom onset to sample collection** had **mean 7.4 d (95 % CrI 5.3–13.5)** and **median 4.8 d
  (95 % CrI 3.5–7.8)**. *Only this population-level surveillance-delay statistic was taken.*
- **Akhmetzhanov AR, Lee H, Jung S, Kayano T, Yuan B, Nishiura H.** *Analyzing and forecasting the
  Ebola incidence in North Kivu, DRC, 2018–19 in real time.* Epidemics 2019;27:123–131,
  DOI 10.1016/j.epidem.2019.05.002 (verified 2026-10-13, carried forward). Mean reporting delay
  **11.6 d (95 % CI 11.3–11.9)**, time-varying — the slow external anchor.
- **Tariq A, Roosa K, Mizumoto K, Chowell G.** *Assessing reporting delays and the effective
  reproduction number: the Ebola epidemic in DRC, May 2018–January 2019.* Epidemics
  2019;26:128–133, DOI 10.1016/j.epidem.2019.01.003. Mean reporting delay falling to **1.7 weeks ≈
  11.9 d** over that epidemic's last four weeks. Plausibility context, not a model parameter.
- **epiforecasts, *BVDOutbreakSize*** — <https://epiforecasts.io/BVDOutbreakSize/stable/>
  (**re-fetched 2026-11-03**: "Last updated: **1 October 2026**", "Data as of: **27 September
  2026**", i.e. **unchanged since the 2026-10-20 vintage and still carrying no week-42/43/44
  information**). It publishes **no numerical reporting-delay distribution** and **no nowcast or
  backfill estimate**; its only named delay prior remains an onset-to-death gamma from a reanalysis
  of the 2012 Isiro line list, whose implied onset-to-report mean near **4 d** is the fast external
  anchor.
- **UK Health Security Agency / GOV.UK, *Outbreaks under monitoring: week 41 (week ending 11 October
  2026)*** — <https://www.gov.uk/government/publications/outbreaks-under-monitoring-in-2026/outbreaks-under-monitoring-week-41-week-ending-11-october-2026>
  (surfaced by this vintage's search, accessed 2026-11-03). Reports **9 066 confirmed cases and
  4 381 confirmed deaths** in DRC as of 11 October 2026, *"an increase of 463 confirmed cases and
  233 deaths"* on the previous report. The in-repo series carries **exactly** 9 066 / 4 381 at data
  day 2026-10-11 **and exactly 463 / 233** as that week's totals
  (`frame.weekly_totals_from_series["2026-10-11"]`) — an independent external confirmation of both
  the level **and the weekly increments** of the reference series. *No current-outbreak figure in
  this note is taken from this page; it is used only to check the in-repo series.*
- **A targeted search for an independent nowcast, backfill or right-truncation analysis of this
  outbreak returned none again** (WebSearch, 2026-11-03) — the **third consecutive** vintage. The
  search surfaced only background material on detection delay and a preprint covering 14 May –
  14 July that states it used reporting dates without interpolation and publishes no delay
  distribution. **No current-outbreak counts were taken from any search result.**
- **Method references.** McGough SF, Johansson MA, Lipsitch M, Menzies NA, *Nowcasting by Bayesian
  Smoothing*, PLOS Comput Biol 2020;16(4):e1007735,
  <https://doi.org/10.1371/journal.pcbi.1007735> (occurrence-intensity × delay-PMF decomposition;
  delay-0 completeness across its case studies runs from ~4 % to >80 %). Höhle M, an der Heiden M,
  *Bayesian nowcasting during the STEC O104:H4 outbreak*, Biometrics 2014;70(4):993–1002,
  <https://doi.org/10.1111/biom.12194> (treating `p_k` as a right-truncated delay CDF rather than an
  empirical completion ratio). van de Kassteele J, Eilers PHC, Wallinga J, *Nowcasting … constrained
  P-spline smoothing*, Epidemiology 2019;30(5):737–745,
  <https://doi.org/10.1097/EDE.0000000000001050> (unimodal-in-delay, near-zero-at-a-maximum-delay
  shape constraints — satisfied by construction by the lognormal components). Park SW, Akhmetzhanov
  AR, Charniga K, et al., *Best practices for estimating and reporting epidemiological delay
  distributions*, <https://arxiv.org/pdf/2405.08841> (the +0.5-day double-interval-censoring
  continuity correction; the rule that the growth tilt applies to the occurrence-day weights only).
  All accessed 2026-11-03 or earlier in this pipeline.

**No remembered or invented delay distribution is used.** Every delay parameter in §5 is either
computed from an in-repo file or pinned to a citation above, and each is a named entry of `PARAMS`
in the model script carrying its own justification string **and its 2026-10-27 value**.

### 1.3 Scripts written for this vintage

| Path | Role |
|---|---|
| `reasoning/code/2026-11-03_future-underreporting-full_frame.py` | builds the frame from in-repo sources only; parses the per-SitRep national daily line, samples/positivity, the national alert and investigation table, the safe-burial queue and swabs, the Ituri harmonisation record; runs the laboratory-identity check, the narrative-vs-series reconciliation, the backlog-dump screen, the publication-lag table. Fails loudly if an anchor sentence cannot be located or a stated number is absent from it |
| `reasoning/code/2026-11-03_future-underreporting-full_frame.json` | its output — **every observed number quoted below** |
| `reasoning/code/2026-11-03_future-underreporting-full_model.py` | 400 000-draw Monte-Carlo nowcast; **writes the CSV**; every judgement call is a named entry of `PARAMS` carrying its justification and its 2026-10-27 value. SciPy is absent on this image, so the normal CDF (Hart/West rational approximation) and the regularised incomplete gamma (Numerical-Recipes series / continued fraction) are implemented in NumPy inside the script and checked against closed-form values in `_check.py` |
| `reasoning/code/2026-11-03_future-underreporting-full_diagnostics.json` | `p_k`, the conditional weekly delay PMF, marginal delay CDFs, both calibration checks, the median identity residuals, and the parameter dictionary with justifications |
| `reasoning/code/2026-11-03_future-underreporting-full_sensitivity.py` / `.json` | nineteen scenario re-runs (§9), including the architecture check and both cut-convention runs |
| `reasoning/code/2026-11-03_future-underreporting-full_implied_counts.py` / `.json` | implied late case/death counts (§7, context only), plus the ex-post test of last vintage's completion rule |
| `reasoning/code/2026-11-03_future-underreporting-full_handcheck.py` / `.json` | reproduces every `p_k` from the tabulated delay CDF by log-linear interpolation, i.e. by a different numerical route from the model's own lognormal evaluation (§5.6) |
| `reasoning/code/2026-11-03_future-underreporting-full_check.py` | self-check, **1 581 assertions** (§10) |

Reproduce with (NumPy only; **no SciPy on this image**):

```
python3 -I reasoning/code/2026-11-03_future-underreporting-full_frame.py
python3 -I reasoning/code/2026-11-03_future-underreporting-full_model.py
python3 -I reasoning/code/2026-11-03_future-underreporting-full_sensitivity.py
python3 -I reasoning/code/2026-11-03_future-underreporting-full_implied_counts.py
python3 -I reasoning/code/2026-11-03_future-underreporting-full_handcheck.py
python3 -I reasoning/code/2026-11-03_future-underreporting-full_check.py
```

---

## 2. Frame

### 2.1 Country

**DRC only.** `spread_summary.json` country record: status `active`, most recent confirmed case date
advancing daily to **2026-10-31**; cases notified during the cohort week from Ituri, Nord-Kivu,
Haut-Uélé and Tshopo, with **67** of 178 health zones across **eight** provinces affected (up from
66 when Yakoma, Nord-Ubangi, entered the table on 28 October). Other countries enter only through
the separate spillover forecast.

### 2.2 Week and anchor

`current_week_ending` is the latest Sunday on or before `forecast_date`: **2026-11-01**
(recomputed independently in `_check.py`, and asserted to be a Sunday). The cohort is therefore
**Mon 2026-10-26 → Sun 2026-11-01**, ISO week **2026-W44**.

`anchor_date` is the latest date on or before the cutoff on which the series reports either
cumulative confirmed cases or deaths: **2026-10-31**, carrying **10 467 / 5 103**. Both are
reproduced from `data/processed/DRC_numerical_data_daily.csv` by `_frame.py` and, independently, by
`_check.py`. Provenance in `..._metadata.json`: INSP SitRep **N°170** for data day 2026-10-31.

**The cohort REPORT week is six of seven days** — `2026-11-01` is not in the series at all
(`frame.right_truncation.cohort_report_days_missing = ["2026-11-01"]`), and no SitRep for that data
day exists in the repository (`frame.insp_publication_lag.cohort_sunday_published = null`). That
matters twice: for the cut (§2.3) and for §7's 7-day-equivalent scaling.

### 2.3 Cut convention — **`cut_0 = 5`**, and the two readings agree for the second week running

Horizon 0 is measured **as of the anchor**, the convention used in every vintage of this note:

```
cut_k = 5 + 7k  days after Monday 2026-10-26
cut_0 =  5  ->  data day Sat 2026-10-31  = the anchor
cut_1 = 12  ->  data day Sat 2026-11-07
cut_2 = 19  ->  data day Sat 2026-11-14
cut_3 = 26  ->  data day Sat 2026-11-21
cut_4 = 33  ->  data day Sat 2026-11-28
```

and `horizon_week_ending` at +k equals `current_week_ending + 7k` = 2026-11-08 / 11-15 / 11-22 /
11-29, i.e. `days_from_anchor` = **8 / 15 / 22 / 29**, matching the pipeline's horizon dates exactly;
horizon 0 is evaluated at the anchor itself, i.e. `days_from_anchor` = 0, also as the pipeline
specifies.

Two readings are defensible and this week they again coincide:

1. *Anchor-based* — the latest data day carrying a cumulative total on or before the cutoff is
   **2026-10-31**, day 5 of the cohort week.
2. *Publication-based* ("reported **by** `current_week_ending`") — INSP publishes the SitRep for
   data day *D* on *D+1*: the lag is **1 day on 39 of the 40** SitReps for data days 2026-09-20 →
   2026-10-31, the single exception being data day Sunday **2026-10-11**, published Tuesday
   **2026-10-13** (`frame.insp_publication_lag`). The SitRep for data day 2026-10-31 was published
   on **Sunday 2026-11-01**, i.e. **on** `current_week_ending`, and no report for data day
   2026-11-01 exists in the repository.

Both give `cut_0 = 5`. The model refuses to run unless the frame confirms `cut0_data_day_is_anchor`
**and** that the anchor's SitRep was published on or before `current_week_ending` — both hold.

The only remaining alternative is a **spec-literal** one: "the state of the data at the end of
Sunday 2026-11-01". That reading is published as the **`cut0_6`** scenario (§9): cases **0.856**,
deaths **0.527**. It is not the base case, because nothing dated 2026-11-01 exists in the repository
and counting it would be asserting a figure that has not been published.

**A structural floor on the headline.** Because the cohort Sunday has **−0.5 days** of delay
available at `cut_0`, its occurrences cannot be reported at horizon 0 under *any* delay shape. With
this week's occurrence weights that alone bounds `p_0 ≤ 0.859`, i.e.
`unreported_this_week ≥ 0.141` for both metrics
(`_handcheck.json → structural_ceiling_on_p0`). The rest of the headline is the delay distribution.

### 2.4 Horizons

| horizon | horizon_week_ending | cut data day | days from anchor | meaning |
|---|---|---|---|---|
| 0 | 2026-11-01 | 2026-10-31 | 0 | already in the national totals as of the week's end |
| +1 | 2026-11-08 | 2026-11-07 | 8 | late reports arriving in week 45 |
| +2 | 2026-11-15 | 2026-11-14 | 15 | late reports arriving in week 46 |
| +3 | 2026-11-22 | 2026-11-21 | 22 | late reports arriving in week 47 |
| +4 | 2026-11-29 | 2026-11-28 | 29 | late reports arriving in week 48 |

---

## 3. Evidence

All numbers in this section are produced by `_frame.py` into `_frame.json`, from in-repo files only.

### 3.1 Daily reconstruction of the cohort week (SitReps N°165–N°170)

| data day | SitRep | new cases | community PM deaths | intra-CTE deaths | day deaths | samples analysed | positives | positivity |
|---|---|---|---|---|---|---|---|---|
| **2026-10-26** Mon | 165 | 81 | 28 | 13 | **41** | 383 | 81 | 21.1 % *(INSP states 21.4 %)* |
| **2026-10-27** Tue | 166 | 52 | 20 | 12 | **32** | 474 | 52 | 11.0 % |
| **2026-10-28** Wed | 167 | 78 *(series 81)* | 18 | 14 | **32** | 488 | 78 | 16.0 % |
| **2026-10-29** Thu | 168 | 77 | 20 | 14 | **34** | 430 | 77 | 17.9 % |
| **2026-10-30** Fri | 169 | 63 | 23 | 9 | **32** | 439 | 63 | 14.4 % |
| **2026-10-31** Sat | 170 | 53 | 26 | 19 | **45** | 421 | 53 | 12.6 % |
| **cohort Mon–Sat total** | | **404** *(series 407)* | **135** | **81** | **216** | **2 635** | **404** | **15.33 %** |
| *2026-11-01 Sun* | *—* | *not published before the cutoff* | | | | | | |

Reconciliation against the series: 10 467 − 10 060 = **407** cases and 5 103 − 4 887 = **216** deaths
Mon–Sat. The death split closes **exactly on all six observed days** against INSP's own stated day
total (`frame.insp_daily_line`, 6/6), and the stated day totals close exactly against the series on
the four days the series resolves individually **and across the 30–31 October pair**
(32 + 45 = 77 = 5 103 − 5 026). The only case-side break is 28 October (§3.3).

Weekly totals from the series (`frame.weekly_totals_from_series`), all complete weeks:

| week ending | 09-13 | 09-20 | 09-27 | 10-04 | 10-11 | 10-18 | **10-25** |
|---|---|---|---|---|---|---|---|
| cases | 572 | 475 | 383 | 487 | 463 | 486 | **508** |
| deaths | 284 | 222 | 192 | 224 | 233 | 221 | **285** |

**W43 came in above trend on both metrics** (508 / 285 against four preceding weeks near 480 / 225).
The like-for-like partial comparison is Mon–Sat against Mon–Sat: cases **412 → 407** (−1.2 % on the
week, log −0.0017/day) and deaths **239 → 216** (−9.6 %, log −0.0145/day). **For the first time the
two metrics agree in sign**, and their readings are only 0.0127/day apart against 0.032/day a week
ago — which is why the occurrence tilt turns slightly negative with a *narrower* prior (§5.4
item 10).

### 3.2 **The Ituri death harmonisation — the week's decisive evidence**

`frame.harmonisation`, from `data/context-summaries/context_summary.json`, with the SitRep values
independently present in `data/processed/DRC_numerical_data_daily_metadata.json`:

> INSP reports that a data-harmonisation exercise carried out on **29 October 2026** between the
> national data-management pillar and the provincial incident-management system of **Ituri**, which
> *"affects the data reported for **97 %** of the province's health zones"*, raised the province's
> cumulative deaths from **3 436 to 3 750**, *"bringing the national cumulative death total to
> **5 372**"*, so *"the province's series and the indicators derived from it are not comparable with
> those published in earlier situation reports"*. **Africa CDC carries the revision into its
> continental brief of 1 November 2026**, repeating the 3 436 → 3 750 figures and a national case
> fatality of 51.6 %.

Arithmetic:

```
added deaths                     = 3 750 - 3 436 = 314
share of Ituri's post-revision   = 314 / 3 750     = 8.37 %
national total in SitRep N°169   = 5 026 + 32 + 314 = 5 372   (data day 2026-10-30)
national total in SitRep N°170   = 5 026 + 32 +  45 = 5 103   (data day 2026-10-31)  <- the anchor
```

So the **+314 was published and then withdrawn within 24 hours**. The processed series leaves the
2026-10-30 death cell **blank** rather than carrying 5 372, and the anchor (5 103) is exactly the
pre-harmonisation path. Three consequences for this forecast:

1. **The retrospective death-attribution channel is now measured on this outbreak.** A single
   provincial exercise retroactively added 8.4 % of that province's eventual confirmed deaths.
   Ituri holds ~71 % of cumulative cases. This is a direct, in-outbreak lower bound on the share of
   any occurrence week's eventual deaths that arrives only through reconciliation, and it is what
   drives `q_deaths` 0.180 → **0.215** and `H_deaths`' >+4 mass 0.28 → **0.33** (§5.4).
2. **It arrives at lags far beyond four weeks.** The exercise rewrote deaths accumulated over
   *months*. That is an observation of this channel delivering outside the +1…+4 window, not inside
   it — which is why the reweighting went into `>+4` rather than into `+1`.
3. **The series' standing "never revises backwards" property survives in the processed file but not
   in the source.** No past data day of the processed CSV has been restated
   (`frame.series_integrity`), so a reporting triangle still cannot be formed (§4.1); but the
   *source* now demonstrably revises, which removes the previous vintages' implicit argument that
   the batch channel is small because nothing ever moves.

### 3.3 The case series is still a **laboratory-result-date** series — and the 28 October break is **backfill**

On **five of the six** observed cohort days the daily rise in national cumulative confirmed cases
**equals** that day's national positives (`frame.lab_identity_check`):

| data day | 10-26 | 10-27 | **10-28** | 10-29 | 10-30 | 10-31 |
|---|---|---|---|---|---|---|
| series increment | 81 | 52 | **81** | 77 | 63 | 53 |
| positives that day (INSP) | 81 | 52 | **78** | 77 | 63 | 53 |

**28 October breaks the identity by +3, in the BACKFILL direction** — the opposite of last week's
−10 break. INSP's own narrative explains it: *"the national count rises from 66 to 67 of 178
affected health zones and **Yakoma health zone (Nord-Ubangi Province) appears for the first time in
the cumulative table with 3 confirmed cases**"*, while the day's stated new confirmations are 78
(`frame.yakoma_retrospective_addition`). A newly listed health zone entering with cases already
accumulated is exactly the batch channel on the case side — small (3 cases, 0.7 % of the week), but
it is the first directly observable instance, and it is priced in `q_cases`, not in the routine
delay.

Consequences for the delay model, unchanged in structure from previous vintages:

1. There is **no national aggregation lag** between a positive result and its appearance in the
   cumulative total. The whole occurrence-to-report delay sits **upstream** of the result:
   onset → care-seeking (or death) → alert → verification → validation → investigation → specimen →
   analysis. The specimen→result step is not therefore zero; that step is what
   `case_specimen_to_count_median` prices. The alternative reading — a materially longer aggregation
   step — is the **`slow_aggregation`** scenario of §9 (case headline 0.917).
2. A reporting triangle `n_{t,d}` **cannot** be formed from the processed repository, so the delay
   distribution is **constructed**, not fitted (§4.1).
3. Deaths enter by two channels only, and the arithmetic closes exactly every day (§3.1).

### 3.4 Magnitude of right-truncation

Two distinct truncations compound again this week:

- **Report-side**: six of seven cohort report-days are in the series; Sunday 2026-11-01 is absent.
- **Delay-vs-window**: at `cut_0` the delay available to each occurrence day runs
  **5.5, 4.5, 3.5, 2.5, 1.5, 0.5, −0.5 days** (Mon → Sun). Against a case onset-to-publication
  median near **8.3 days** (§5.5), almost none of the week's cases can physically be in print. With
  the harmonisation channel switched off so only the routine channel contributes, the model's median
  reported share at `cut_0` is **0.116** for cases and **0.487** for deaths
  (`_sensitivity.json`, `no_batch`: `unreported_this_week` 0.884 / 0.513) — i.e. **fewer than one in
  eight** of the cohort's eventually-reported cases could be in the totals.

### 3.5 Is the week faster or slower? — **throughput down, positivity up**, and that is new

**The testing signal reversed** (`frame.testing`, both Mon–Sat means):

| | W43 (Mon–Sat) | W44 (Mon–Sat) | change |
|---|---|---|---|
| samples analysed | 3 063 | **2 635** | **−14.0 %** |
| mean samples/day | 510.5 | **439.2** | −14.0 % |
| positives | 422 | **404** | −4.3 % |
| pooled positivity | 13.78 % | **15.33 %** | **+1.55 pt** |

Falling throughput with *rising* yield is the signature of testing becoming scarcer relative to
need — the marginal case waits longer for a specimen. It is the exact opposite of last week's
+15.7 % throughput with falling positivity, which was the main thing holding the regime factor down
to +2 %. Laboratory head-room is not the constraint: WHO for 19 October reports **26 active
laboratories** and combined capacity **over 5 000 samples a day** against 439.2 actually analysed.

**The investigation backlog persisted at about the same rate, but with a worse worst day.** INSP
published a national investigation line on only **three** of the six cohort days
(`frame.case_side_deferral`):

| data day | 10-26 | 10-27 | 10-28 | 10-29 | 10-30 | 10-31 |
|---|---|---|---|---|---|---|
| validated as suspected | 581 | 632 | *n/p* | *n/p* | 465 | *n/p* |
| investigated | 557 | 614 | *n/p* | *n/p* | 366 | *n/p* |
| **uninvestigated** | **24** | **18** | *n/p* | *n/p* | **99** | *(Ituri 11 + N. Kivu 1)* |
| investigation rate | 95.9 % | 97.2 % | — | — | **78.7 %** | — |

Across the three days with a national line, **141 of 1 678 validated suspects (8.4 %)** were left uninvestigated, worth about
**16.5** deferred confirmations at the week's own yield (196 confirmations per 1 678 validated =
11.68 %), i.e. **8.4 %** of those days' confirmations — against **7.6 %** a week ago. On 30 October,
**86 of the 99** uninvestigated suspects were in North Kivu; on 31 October that province's gap had
collapsed to **1 of 211** and Ituri held the country's largest gap at 11
(`frame.cutday_province_investigation`).

**Alert verification recovered.** All **4 203** alerts notified in six provinces on 26 October were
verified (**100.0 %**) — the largest alert volume in the record — and 3 724 of 3 990 (**93.3 %**) on
27 October, with 266 pending (171 North Kivu, 95 Ituri) (`frame.national_alerts`). That is
materially better than W43's 84.2 % day with 972 alerts carried over in one province.

**Pointing both ways.** National contact follow-up averaged **85.7 %** across the cohort week
(84.5, 85.4, 87.2, 84.5, 85.8, 86.6) against **84.5 %** over the previous Mon–Sat window — a small
improvement nationally, but it conceals **Tshopo at 44.5–73.2 %, the lowest in the country every
single day**, which INSP attributes to a health-personnel strike and to aggressions and threats
against the response teams.

**Net reading.** The testing squeeze and the persistent short deferral are priced as a **+3 %
regime factor** on every reporting-side median (up from +2 %). The *persistent* part — the provinces
whose upward flow stopped altogether — is priced in `q` (§5.4).

### 3.6 No backlog dump **in the processed series**, but one in the source

Screening all resolvable daily increments since 2026-08-01 (`frame.backlog_dump_screen`):

| | n | mean | sd | mean+2sd | mean−2sd | cohort-week increments | exceedances |
|---|---|---|---|---|---|---|---|
| cases | 89 | 74.24 | 16.59 | 107.42 | 41.05 | 81, 52, 81, 77, 63, 53 | **none** |
| deaths | 87 | 37.87 | 9.83 | 57.53 | 18.22 | 41, 32, 32, 34 *(30–31 Oct unresolvable)* | **none** |

No day in the cohort week is a high or a low outlier on either metric. **But the +314 of §3.2 would
have been one**, by a factor of about six on the death screen, had the processed series carried it;
it is recorded in the screen as `narrative_dump_candidate`. That asymmetry — nothing in the series,
a large withdrawn jump in the source — is the single most important thing this week's evidence says
about the shape of the death delay.

### 3.7 Delay-shape evidence on the death channel

**(a) Two provinces stopped confirming community deaths for most of the cohort week.**
`frame.burial.tshopo`, `frame.burial.bas_uele`:

| Tshopo | 26 Oct | 27 Oct | 28 Oct | 29 Oct | 30 Oct | 31 Oct |
|---|---|---|---|---|---|---|
| safe-burial alerts | 10 | 10 | 6 | 11 | *n/p* | *n/p* |
| burials carried out | 1 | 1 | **0** | **0** | *n/p* | 5 |
| bodies swabbed | 2 | 1 | **0 of 6** | *n/p* | *n/p* | 1 |

INSP attributes the 28 October stoppage to *"the non-execution of the recommendations of the
provincial decree"*; the province is simultaneously under a health-personnel strike with
aggressions against the teams (27–31 October), and Africa CDC's brief published 1 November records
that **a building of the Bafwasende treatment centre was set on fire**. In **Bas-Uélé** a providers'
strike at Buta, Ganga and Viadana from 29 October left **no safe and dignified burial carried out on
29, 30 or 31 October**, with one body swabbed at Ganga. Roughly **four** bodies were swabbed in
Tshopo across the week against about **37** burial alerts.

**(b) The queue grew.** `frame.burial_queue`:

| | 26 Oct | 27 Oct | 28 Oct | 29 Oct | 30 Oct | **31 Oct (cut)** |
|---|---|---|---|---|---|---|
| N. Kivu burials postponed to next day | *n/s* | 37 | 40 | 40 | 42 | **48** *(38 at Beni)* |
| N. Kivu bodies swabbed | 55 | 57 | 67 | 47 | 51 | 59 |
| Ituri bodies swabbed | 40 | 58 | 58 | 40 | 56 | 59 |
| Ituri burials postponed | — | — | — | — | — | **12** |

Little's law: North Kivu 48 / 56.0 = **0.86 d** (0.83 d a week ago), Ituri 12 / 51.8 = **0.23 d**
(0.16 d), swab-weighted national 60 / 107.8 = **0.556 d** against **0.50 d** — **+11 %**. At the
week's confirmation rate per body swabbed (135 community post-mortem confirmations per 676 bodies
swabbed nationally = **19.97 %**), the queue at the cut holds about **12.0** expected confirmed
community deaths, **5.6 %** of the 216-death observed cohort (13.2 and 5.5 % a week ago).

**(c) The refusal tail persisted.** Ituri recorded **13–16 swab failures a day** on 28–31 October
(16.7–17 %) and 16 failed burials on 27 October, with resistance at **Bambu, Mangala and Mandima**;
Haut-Uélé records a family resistance preventing a burial on the cut day; the Bolebole community
(Pawa and Wamba, Haut-Uélé) refuses the activation of control points on both banks of the river and
**threatens the teams**.

### 3.8 Composition of the cohort week — and the ex-post correction

| | W41 (complete) | W42 (complete) | **W43 (now complete)** | **W44 (6 d)** | pooled W43+W44 |
|---|---|---|---|---|---|
| post-mortem share of confirmations `w_pm` | 0.3391 | 0.2772 | **0.3552** | **0.3342** | **0.3460** |
| intra-treatment-centre share of deaths `w_cte` | 0.3262 | 0.3891 | **0.3566** | **0.3750** | **0.3645** |

**The realised W43 Sunday moved both shares, and in the same direction as the one earlier
observation.** The 2026-10-27 vintage had to read W43 off six days: `w_pm` 0.3412 and `w_cte` 0.4000.
With the Sunday (SitRep N°164: 96 confirmations, 40 community post-mortem deaths, 6 intra-CTE
deaths) the complete week is `w_pm` **0.3552** (+0.0140) and `w_cte` **0.3566** (**−0.0434**). The
one earlier measurable instance — the 2026-10-13 vintage's six-day W41 reading of `w_cte` 0.3617
against a complete 0.3262 — was **−0.0355**. Two observations, same sign, mean **−0.0394**
(`frame.composition.measured_sunday_corrections`). Applying it to W44's six-day 0.3750 gives
**0.336**; the corresponding `w_pm` correction gives **0.348**.

So the previous vintage's `w_cte` of 0.390 was about **3.3 points too high** (deaths too fast) and
its `w_pm` of 0.320 about **3.5 points too low** (cases too fast). Both are corrected in §5.4.

### 3.9 Independent cross-checks on the series

- **GOV.UK week-41 outbreak monitoring** (accessed 2026-11-03) gives **9 066 / 4 381** as of
  11 October 2026 and an increase of **463 cases and 233 deaths** on the previous report; the
  in-repo series carries exactly 9 066 / 4 381 at that data day **and exactly 463 / 233** as that
  week's totals. Level *and* weekly increments confirmed externally.
- **The "incompatible national tolls" item** (in-repo `other_findings_summary.json`, 28 October –
  2 November, confidence high) records **US CDC as of 28 October** giving DRC **10 274 / 4 992** —
  the in-repo series at data day 2026-10-28 **exactly** — and **AP (NBC News, 31 October; Manila
  Times, 1 November)** giving **5 026 deaths among 10 351 infections with 2 788 recoveries** — the
  in-repo series at data day 2026-10-29 **exactly, including the recoveries column**. The one
  outlier, **Bastille Post (2 November)** at **5 372 deaths as of the Friday**, is the harmonisation
  value of §3.2, and that outlet is the only one that explains it, attributing the rise to *"a
  retrospective adjustment of data between the local data-processing team and the Ituri Province
  outbreak-management team"* and stating explicitly that it was **not a single-day surge**. So the
  apparent 350-death spread across outlets is **publication vintage plus one withdrawn
  harmonisation, not a conflicting count**, and there is no disagreement with the reference series
  to report. *(No current-outbreak figure in this note is taken from that item; it is used only to
  corroborate the series and the harmonisation mechanism.)*

---

## 4. What the permitted evidence does **not** let me assess

1. **No reporting triangle, therefore no fitted delay.** The processed series is report-date and
   still never revises backwards (§3.2 item 3), so `n_{t,d}` cannot be formed and the delay
   distribution cannot be estimated from the data. It is **constructed** from individual-level
   anchors and checked against them (§5.5). This remains the single largest epistemic limitation.
2. **No occurrence-date denominator, ever.** The repository publishes no onset-date or
   date-of-death line list, so the week-44 cohort is never directly observable and this forecast
   **cannot be scored ex post**, now or later. §8.1 scores only what *is* observable.
3. **The national investigation line is published on only three of six cohort days.** 28, 29 and
   31 October have no national validated/investigated figures in the corpus, so §3.5's deferral
   rate rests on half the week and is read against the previous week's six-day rate rather than a
   matched one.
4. **Specimen turnaround is not measured.** Samples analysed and positives are published daily; the
   time from collection to result is not.
5. **Whether the +314 harmonisation will be re-applied, and when, is unknowable.** It was published
   and withdrawn inside 24 hours. The model treats it as evidence about the *size* and *lag* of the
   batch channel, not as a scheduled event.
6. **Sub-national delays are averaged away.** Ituri (≈71 % of cumulative cases), North Kivu, and the
   provinces whose channel stopped altogether certainly have different delay distributions; the
   model carries one national mixture.
7. **Report-day-of-week effects are not modelled**, though the composition evidence of §3.8 now
   shows a *compositional* Sunday effect twice over (Sundays carry relatively more community
   post-mortem deaths). That is handled through the `w_pm` / `w_cte` priors, not through a
   day-of-week delay term.
8. **No independent nowcast exists to benchmark against** (§1.2), for the third consecutive vintage.
9. **Mobility data are 13 weeks stale** and carry no cohort-week reporting signal.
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

Per metric and per Monte-Carlo draw (400 000 draws, seed 20261103):

```
p_k = (1 - q) * E_u[ F_routine(cut_k - u + 0.5) ]  +  q * Hcum_k

unreported_this_week    = 1 - p_0
late_report_fraction_+k = p_k - p_{k-1}
still_unreported_+k     = 1 - p_k
```

with `u = 0 (Mon 2026-10-26) … 6 (Sun 2026-11-01)`, occurrence-day weights `w_u ∝ exp(r u)`, and the
+0.5-day double-interval-censoring continuity correction of Park *et al.* The coherence identities
therefore hold **exactly on every draw** (asserted at `atol = 1e-9` inside `_model.py`); the
published numbers are **marginal quantiles** of that joint distribution.

Two channels are mixed. `F_routine` is the routine surveillance pathway. `q` is the share of the
eventually-reported cohort that reaches the national total only through DHIS2 cleaning / provincial
reconciliation — a **batch** channel with no mass at lag 0 and its own weekly timing `H` over
(+1, +2, +3, +4, >+4). §3.2 is a direct observation of that channel in operation.

### 5.3 Routine delay distributions

**Cases** — a mixture of a living channel and a post-mortem channel, weighted by `w_pm`:

- living: onset → specimen (lognormal, median anchored at **4.4 d**, log-sd 0.19, clipped to the
  NEJM 95 % CrI on the median **[3.0, 7.8]**, component sd-log U(0.72, 1.05) so the component mean
  sits near the NEJM mean of 7.4 d), convolved (Fenton–Wilkinson) with specimen → national count
  (median U(0.55, 1.80) d, sd-log U(0.50, 0.95));
- post-mortem: onset → death (median U(7.2, 9.6) d, sd-log U(0.45, 0.75) — **biological, and the one
  component NOT scaled by the regime factor**), convolved with death → post-mortem result.

**Deaths** — a mixture weighted by `w_cte`:

- intra-treatment-centre: death → report, median U(0.35, 1.00) d — same-day to next-day, because the
  community/intra-CTE split closes against INSP's own stated day total on **6 of 6** observed days;
- community: death → post-mortem result, median **U(1.95, 4.90) d**, sd-log U(0.72, 1.20) — the
  shared physical channel, raised and widened this week (§5.4 item 5).

All reporting-side medians are multiplied by a **system-wide timeliness regime factor**
`g ~ LogNormal(0.030, 0.150)` clipped to [0.68, 1.50] (median **1.031**, 90 % 0.806–1.318). The
onset→death component is excluded from `g` because it is biology, not reporting.

### 5.4 The judgement calls, and what each rests on

Every entry below is a named `PARAMS` key in `_model.py` carrying its justification string and its
2026-10-27 value; the isolated effect of each is the corresponding `*_as_prev` scenario in §9.

| # | parameter | 10-27 → **11-03** | rests on | isolated effect (median) |
|---|---|---|---|---|
| 1 | `cut0_offset_days` | 5 → **5** | both readings land on data day 2026-10-31 (§2.3) | none; makes this week directly comparable with last |
| 2 | `regime_log_mean` | +0.020 → **+0.030** | testing throughput −14.0 % with positivity +1.55 pt (§3.5); deferral 8.4 % vs 7.4 %; Tshopo and Bas-Uélé strikes — **offset by** verification back to 100.0 % on the largest alert day of the record and North Kivu's gap collapsing 86 → 1 | cases 0.901 → 0.902; deaths 0.618 → 0.620 |
| 3 | `w_pm_mean` | 0.300 → 0.320 → **0.340** | **ex-post correction**: the realised W43 Sunday took `w_pm` to 0.3552, 3.5 points above the value the previous vintage used. Set between W44's six-day 0.3342 and the pooled 0.3460 / Sunday-corrected 0.3482, i.e. **no longer shaded down** toward the pooled value (§3.8) | cases 0.900 → 0.902 (**slower**) |
| 4 | `w_cte_mean` / `conc` | 0.390 / 18 → **0.358 / 16** | **ex-post correction**: complete W43 is 0.3566, not the 0.4000 six-day reading; the same six-day error has now been measured twice at −0.0355 and −0.0434. Set at the last complete week's value, between the Sunday-corrected 0.336 and the pooled 0.3645; prior widened because the correction itself rests on n = 2 (§3.8) | deaths 0.610 → 0.620 (**slower**) |
| 5 | `death_to_pm_result_median` / `sdlog` | U(1.85, 4.40) / U(0.70, 1.12) → **U(1.95, 4.90) / U(0.72, 1.20)** | Tshopo's and Bas-Uélé's **stopped** post-mortem channels (§3.7a) plus an +11 % queue (0.50 → 0.556 d) and a persistent 17 % swab-failure rate in Ituri. Central anchor 3.125 → 3.425 d (+9.6 %), of which the regime factor supplies +3 %, so the burial-channel-specific increment is ≈ +6.4 % against +3.7 % that the queue alone would justify — the balance is the two stopped provinces. Asymmetric widening (upper +0.50 d, lower +0.10 d) because a stoppage fattens the tail | deaths 0.608 → 0.620; `still_+4` 0.068 → 0.071 |
| 6 | `q_cases_mean` | 0.140 → 0.150 → **0.155** | the Yakoma +3 retrospective addition (§3.3) — the first observable case-side instance; deferral persisting at 8.4 %; the realised W43 Sunday's 107-of-249 investigation failure; Nord-Ubangi absent 28–29 Oct, Sud-Ubangi intermittent; strikes in Tshopo and Bas-Uélé. **Down-weighted** by: verification recovery, no case-side dump, identity holding 5/6. Upper anchor unchanged: WHO's 26 July reconciliation added 272 of 839 cases = **32.4 %** | cases `still_+4` 0.065 → 0.066 |
| 7 | `q_deaths_mean` / `conc` | 0.180 / 23 → **0.215 / 20** | **§3.2.** One Ituri exercise retroactively added **314 deaths = 8.4 %** of that province's post-revision total, across 97 % of its health zones; Ituri is ~71 % of the national burden; such exercises recur (WHO's 26 July split added 174 of 470 deaths = **37.0 %**, the standing upper anchor). Supported by the two stopped provincial channels. Widened because the channel moves in large discrete jumps that can be withdrawn within a day | deaths 0.603 → 0.620; `still_+4` 0.061 → 0.071 (with item 9) |
| 8 | `H_cases` | (0.25, 0.27, 0.17, 0.11, 0.20) → **(0.25, 0.26, 0.17, 0.11, 0.21)** | 0.01 from +2 beyond +4, for the provinces with no working upward flow at the cut (Tshopo and Bas-Uélé strikes with no stated end, Nord-Ubangi absent, Sud-Ubangi intermittent). Last week's shift towards +2 is **not** repeated: it was made for North Kivu's 19 October restriction package, and that province's own indicators recovered inside the cohort week | cases `still_+4` 0.065 → 0.066 |
| 9 | `H_deaths` | (0.18, 0.22, 0.19, 0.13, 0.28) → **(0.16, 0.20, 0.18, 0.13, 0.33)** | the largest reweighting in this series, and it follows directly from §3.2: the harmonisation rewrote deaths accumulated over **months** in one day, i.e. an observation of this channel delivering far beyond four weeks; and it was then withdrawn, so even arrival is not final | deaths `still_+4` 0.061 → 0.071 (with item 7) |
| 10 | `occurrence_tilt_r` mean / sd | +0.010 / 0.030 → **−0.005 / 0.025** | both Mon–Sat readings are now negative (cases −0.0017/day, deaths −0.0145/day) and only 0.0127/day apart (§3.1); W43 was above trend, so a mild pull-back is the natural reading. sd narrowed because the metrics agree | cases 0.905 → 0.902; deaths 0.627 → 0.620 |
| — | every case-side routine-delay parameter (`case_onset_to_specimen_*`, `case_specimen_to_count_*`, `onset_to_death_*`, `cte_death_to_report_*`, `regime_log_sd`, `regime_clip`, `w_pm_conc`, `q_cases_conc`) | **unchanged** | their anchors (NEJM, Ebengo, WHO, Nash) did not move, and the week's measured testing squeeze is carried by the regime factor so the anchors stay pinned to their citations | — |

### 5.5 Calibration

**(a) Against the NEJM onset→sample statistic.** The living channel's onset→specimen median draws to
**4.53 d** (point 4.8, 95 % CrI 3.5–7.8). The *pooled* case-side onset→specimen quantity, which mixes
in the post-mortem channel's whole onset-to-death interval, is **7.53 d** — necessarily longer, and
the reason the pooled figure must not be compared with NEJM's 4.8 directly.

**(b) Against this outbreak's own direct onset→REPORT measurement.** Ebengo *et al.*'s
Gamma(5.335, 0.620) has mean **8.605 d**, median **8.074 d**. The model's marginal case delay has
median **8.31 d** — agreement to **0.23 d** — with mean 11.06 d. The two differ in shape: the model's
body is slower in the first three days (CDF at 3.5 d: 0.162 vs 0.049) and its tail fatter (at
14.5 d: 0.759 vs 0.928). Taking the gamma literally is the **`ebengo_shape`** scenario of §9
(headline **0.962**, `still_+4` **0.027**): more missing now, recovered faster. The gap between the
two is the honest width of the case headline and is why the 90 % band runs 0.833–0.950.

**(c) Against the external delay range.** The model's case marginal (median 8.3 d, mean 11.1 d) sits
between epiforecasts' Isiro-based ~4 d prior and Akhmetzhanov *et al.*'s 11.6 d mean for North Kivu
2018–19 / Tariq *et al.*'s terminal 11.9 d — inside the DRC-EVD literature range, nearer its slow
end, which is where a system with a named investigation backlog and falling test throughput belongs.

**(d) Deaths.** Marginal median **1.88 d**, mean 4.03 d — same-day/next-day treatment-centre deaths
mixed with a community post-mortem channel whose central anchor is 3.43 d. Of the deaths announced in
the cohort week, the model implies about **37 %** occurred in that same week (§7), against ~45 % a
week ago — the arithmetic consequence of a lower `w_cte` and a slower post-mortem channel.

**(e) Order-of-magnitude check on the >+4 death mass.** The model puts **7.1 %** of a week's
eventual deaths beyond four weeks. Applied to the ~5 100 confirmed deaths accumulated over the
epidemic's ~24 weeks, that is ≈ **364** deaths nationally arriving after four weeks. The Ituri
exercise alone would have delivered **314**, and Ituri is ~71 % of the burden (≈ 442 on a national
scale). So the raised >+4 mass is, if anything, still at the **low** end of what one observed
exercise implies — which is why §11 ranks the batch channel as the top uncertainty and why
`big_batch` (`still_+4` = 0.138) is the relevant upside scenario rather than a remote one.

### 5.6 An independent hand-check of the headline

`_handcheck.py` reproduces every `p_k` from three quantities only — the tabulated marginal delay
CDF, the cut, and `q`/`H` — using **log-linear interpolation** rather than the model's own lognormal
evaluation, i.e. a different numerical route. For cases at `cut_0 = 5`:

| occurrence day *u* | Mon 0 | Tue 1 | Wed 2 | Thu 3 | Fri 4 | Sat 5 | Sun 6 |
|---|---|---|---|---|---|---|---|
| delay available (d) | 5.5 | 4.5 | 3.5 | 2.5 | 1.5 | 0.5 | **−0.5** |
| `F(t)` cases | 0.316 | 0.248 | 0.162 | 0.087 | 0.027 | 0.001 | **0** |
| weight `w_u` | 0.1450 | 0.1443 | 0.1436 | 0.1429 | 0.1421 | 0.1414 | 0.1407 |

Weighted sum **0.1212**, × (1 − q = 0.845) = **0.1024** against the model's median `p_0` of
**0.0977** — a Jensen gap of 0.005, well inside the 0.02 tolerance. For deaths the same arithmetic
gives **0.3812** against **0.3802**. Every one of the ten `p_k` values reproduces within **0.012**
(`_handcheck.json`), and `_check.py` asserts it.

---

## 6. Results

### 6.1 Cumulative reported share of the week-44 cohort, `p_k` (medians)

| series | p_0 | p_+1 | p_+2 | p_+3 | p_+4 |
|---|---|---|---|---|---|
| DRC cases | **0.098** | 0.507 | 0.761 | 0.878 | 0.934 |
| DRC deaths | **0.380** | 0.742 | 0.839 | 0.895 | 0.929 |

### 6.2 The conditional weekly delay PMF (this *is* the delay distribution)

| series | lag 0 | +1 | +2 | +3 | +4 | >+4 |
|---|---|---|---|---|---|---|
| **DRC cases** | **0.098** | 0.407 | 0.250 | 0.114 | 0.053 | **0.066** |
| **DRC deaths** | **0.380** | 0.356 | 0.091 | 0.049 | 0.028 | **0.071** |

Read: of the week-44 cases that will ever be confirmed, about **10 %** are in that week's own totals,
**41 %** arrive in the first following week, and about **7 %** take longer than four weeks. Deaths
report on time **3.9×** more often (38 %) because intra-treatment-centre deaths enter the same day's
table and community post-mortem confirmations follow within a couple of days — but their residual
tail is now the **harder** one and, for the first time in this series of vintages, **larger than the
cases' tail** (0.071 vs 0.066), because it is retrospective **attribution** and a **physical queue of
bodies** rather than laboratory confirmation, and because §3.2 measured exactly that. A lag-0 case
completeness of 0.10 sits near the low end of the NobBS case studies (~4 % for dengue in Puerto Rico;
>80 % for US ILI), which is where a system with an ~8-day onset-to-publication median, a six-day
observation window and a seventh day not yet published belongs.

### 6.3 Deliverable fractions — medians and 90 % intervals (full 10 %…90 % bands in the CSV)

**Cases**

| quantity | horizon | week ending | median | 90 % interval |
|---|---|---|---|---|
| `unreported_this_week` | 0 | 2026-11-01 | **0.902** | 0.833 – 0.950 |
| `late_report_fraction` | +1 | 2026-11-08 | 0.407 | 0.327 – 0.484 |
| `late_report_fraction` | +2 | 2026-11-15 | 0.250 | 0.192 – 0.310 |
| `late_report_fraction` | +3 | 2026-11-22 | 0.114 | 0.075 – 0.162 |
| `late_report_fraction` | +4 | 2026-11-29 | 0.053 | 0.029 – 0.090 |
| `still_unreported_fraction` | +1 | 2026-11-08 | 0.493 | 0.369 – 0.614 |
| `still_unreported_fraction` | +2 | 2026-11-15 | 0.239 | 0.154 – 0.340 |
| `still_unreported_fraction` | +3 | 2026-11-22 | 0.122 | 0.066 – 0.198 |
| `still_unreported_fraction` | **+4** | 2026-11-29 | **0.066** | 0.030 – 0.124 |

**Deaths**

| quantity | horizon | week ending | median | 90 % interval |
|---|---|---|---|---|
| `unreported_this_week` | 0 | 2026-11-01 | **0.620** | 0.495 – 0.738 |
| `late_report_fraction` | +1 | 2026-11-08 | 0.355 | 0.278 – 0.432 |
| `late_report_fraction` | +2 | 2026-11-15 | 0.091 | 0.043 – 0.159 |
| `late_report_fraction` | +3 | 2026-11-22 | 0.049 | 0.018 – 0.112 |
| `late_report_fraction` | +4 | 2026-11-29 | 0.028 | 0.008 – 0.083 |
| `still_unreported_fraction` | +1 | 2026-11-08 | 0.258 | 0.138 – 0.406 |
| `still_unreported_fraction` | +2 | 2026-11-15 | 0.161 | 0.075 – 0.289 |
| `still_unreported_fraction` | +3 | 2026-11-22 | 0.106 | 0.044 – 0.212 |
| `still_unreported_fraction` | **+4** | 2026-11-29 | **0.071** | 0.026 – 0.161 |

**Coherence.** The identities hold **exactly on every draw**. The published numbers are **marginal
quantiles**, and quantiles do not add, so the medians satisfy them only approximately: cases
0.407 + 0.250 + 0.114 + 0.053 + 0.066 = 0.890 against `unreported_this_week` 0.902 (residual
**−0.012**); deaths 0.355 + 0.091 + 0.049 + 0.028 + 0.071 = 0.594 against 0.620 (residual
**−0.026**). At **every** quantile level `still_unreported` is non-increasing in *k* and no larger
than `unreported_this_week`, which is automatic because those inequalities hold draw by draw.

**Speed of backfill.** Four weeks recover **0.902 − 0.066 = 0.836** of the cohort's cases — **93 %**
of everything the delay will ever return — and **0.620 − 0.071 = 0.549** of the deaths, **89 %**. For
cases the missing mass roughly halves each week for two weeks (0.902 → 0.493 at +1 → 0.239 at +2);
for deaths **58 %** of the recovery happens in the **first** following week (0.620 → 0.258), after
which the residual decays slowly because what remains is attribution, a refusal-driven burial queue
and two provinces whose channel stopped — not laboratory confirmation.

---

## 7. Implied late counts (context only — the deliverable is fractions)

From `_implied_counts.py`. The volume *announced* in a reporting week draws on several occurrence
weeks, so with a weekly cohort `C` growing at log rate `ρ` per week and the §6.2 PMF `f_j` (the >+4
mass placed at 5.5 weeks), `announced_W = C_W · Σ_j f_j e^{−ρ j}`, hence `C_W = announced_W / S`.

**The completion rule has now been tested once, and it worked.** The 2026-10-27 vintage adopted the
**two-week** Mon–Sat share after the six-week rule had missed three times running. It projected a
complete W43 of **511.7 cases / 294.8 deaths**; the realised W43 is **508 / 285** — errors of
**−0.7 %** and **+3.4 %**. (The retired six-week rule would have given 481.8 / 282.4: −5.2 % on
cases, −0.9 % on deaths. Much better on cases, marginally worse on deaths; the two-week rule is kept
as central.) Realised Mon–Sat shares: W42 0.8004 / 0.8145, W43 **0.8110 / 0.8386**, pooled
**0.8058 / 0.8281**.

| completion rule | Mon–Sat share (cases / deaths) | 7-day-equivalent announced |
|---|---|---|
| **two-week share (central)** | 0.8058 / 0.8281 | **505.1 / 260.8** |
| six-week share | 0.8552 / 0.8463 | 475.9 / 255.2 |
| flat Sunday (7/6) | 0.857 / 0.857 | 474.8 / 252.0 |

| ρ (per week) | | cohort | on time | +1 | +2 | +3 | +4 | after +4 |
|---|---|---|---|---|---|---|---|---|
| **−0.035 (model's own tilt — central)** | cases | **479** | 47 | 195 | 120 | 55 | 25 | 32 |
| | deaths | **256** | 97 | 91 | 23 | 12 | 7 | 18 |
| −0.012 cases / −0.101 deaths (Mon–Sat week on week) | cases | 500 | 49 | 203 | 125 | 57 | 26 | 33 |
| | deaths | 233 | 89 | 83 | 21 | 11 | 7 | 17 |
| 0 (flat) | cases | 511 | 50 | 208 | 128 | 58 | 27 | 34 |
| | deaths | 268 | 102 | 95 | 24 | 13 | 8 | 19 |

On the central row, about **195 + 120 + 55 + 25 = 395 cases** and **91 + 23 + 12 + 7 = 134 deaths**
of the week-44 cohort are expected to arrive as late reports over the four weeks to 2026-11-29, with
about **32 cases** and **18 deaths** arriving later still. **The CSV fractions do not depend on `ρ`,
on the completion rule, or on any number in this section.**

**Three cross-checks against directly measured quantities.**
- The **12.0** confirmed community deaths estimated to be sitting in the burial queue at the cut
  (§3.7b) are **9.0 %** of the 134 late deaths the model expects over +1…+4 — consistent with the
  model putting **68 %** of the deaths' late mass at +1, since that queue is ~0.56 d deep on a
  service rate of ~108 bodies/day and the rest of the late mass is attribution, not queueing.
- The investigation backlog implies about **16.5** deferred confirmations over the three observed
  days, ≈ **33** scaled to six days, i.e. **8.4 %** of the 395 late cases — the right order for a
  deferral whose daily counts fall back rather than accumulate, against a delay dominated by the
  onset→specimen interval.
- The Ituri harmonisation's **314** deaths are **17.2×** one week's modelled >+4 death backfill
  (18.3). The epidemic has run about 24 weeks and Ituri is ~71 % of it, so one exercise covering
  97 % of that province's health zones is of the same order as — and, scaled nationally, somewhat
  larger than — everything the model's current >+4 mass would have accumulated to date (§5.5e).

---

## 8. Comparison with the 2026-10-27 vintage, and what changed

### 8.1 What the series has since revealed — six ex-post tests

The deliverable itself **cannot** be scored (§4.2). Six things *are* now observable.

**1. The processed series still does not revise backwards — but the source does, and that is the
headline finding.** 2026-10-24 is still 9 964 / 4 841 and 2026-10-18 still 9 552 / 4 602. But SitRep
N°169 published a national cumulative of 5 372 on 30 October, carrying the +314 Ituri harmonisation,
and SitRep N°170 reported 5 103 the next day (§3.2). *Changed in response:* `q_deaths` 0.180 →
**0.215** and `H_deaths`' >+4 mass 0.28 → **0.33** — between them, +0.010 on the death headline and
+0.010 on `still_+4`.

**2. Previous uncertainty #1 — whether the investigation backlog was a level shift or a spike — is
answered "neither".** It neither cleared nor exploded: 8.4 % across the three cohort days with a
national line against 7.4 % over six W43 days. But the **realised W43 Sunday**, which the previous
vintage could not see, was the worst day on record for this indicator — **107 of 249** validated
suspects left uninvestigated, only 142 investigated (57.0 %) — taking complete-W43 to **339 of 3 373
(10.1 %)** rather than the 7.4 % the previous note quoted. *Changed in response:* `q_cases` 0.150 →
**0.155** and the regime factor +0.020 → **+0.030** (the latter mostly for the testing squeeze).

**3. Previous uncertainty #4 — both composition shares read off six days — is now measured twice,
and the previous vintage was wrong in BOTH directions.** `w_cte` at 0.390 was ~3.3 points too high
(complete W43 is 0.3566); `w_pm` at 0.320 was ~3.5 points too low (complete W43 is 0.3552). The
previous note had written: *"if both six-day readings are right and persist, the case headline is
~0.003 too low and the death headline ~0.007 too high."* The sign on deaths was right, the magnitude
understated. *Changed in response:* `w_cte` cut to **0.358** and widened; `w_pm` raised to **0.340**;
and the whole six-day → seven-day correction is now estimated from the two realised Sundays rather
than shaded towards a pooled value (§3.8).

**4. Previous uncertainty #5 — the burial queue vs the refusal tail — escalated past queueing into
outright stoppage.** Tshopo swabbed ~4 bodies against ~37 alerts and carried out no burial at all on
28 and 29 October; Bas-Uélé carried out none on 29–31 October under a providers' strike. The
queue itself grew from 0.50 to 0.556 d. *Changed in response:* `death_to_pm_result_median`
U(1.85, 4.40) → **U(1.95, 4.90)**, sd-log widened again.

**5. Previous uncertainty #8 — week +1's environment assumed degraded for North Kivu's restriction
package — did NOT materialise, for the second time this lever has been used.** North Kivu's own
indicators recovered inside the cohort week: verification back to 100 % on 26 October, the
investigation gap falling from 86 to 1 between 30 and 31 October. *Changed in response:* the
`H_cases` shift towards +2 was **not** repeated; this week's 0.01 goes beyond +4 instead, on the
different evidence of two strikes with no stated end.

**6. §7's completion rule was tested and passed on cases (−0.7 %), marginally over-shot on deaths
(+3.4 %).** *Changed in response:* kept, with the six-week comparison published alongside.

### 8.2 Architecture check

Running this vintage's model with **every** judgement call — including the cut — reset to its
2026-10-27 value (`_sensitivity.py`, scenario `ALL_as_prev`, 120 000 draws) returns cases
`unreported_this_week` **0.901** / `still_+4` **0.058** and deaths **0.586** / **0.049**, against
that vintage's published **0.901 / 0.058** and **0.585 / 0.048**. Reproduced to Monte-Carlo noise.
The machine is unchanged — including the NumPy replacements for SciPy's normal CDF and incomplete
gamma, which are separately checked against closed-form values in `_check.py` — so the entire
movement in this week's numbers is attributable to the named parameter updates of §5.4.

### 8.3 Side by side, and what moved

| | lag 0 | +1 | +2 | +3 | +4 | >+4 | ⇒ `unreported_this_week` | ⇒ `still_+4` |
|---|---|---|---|---|---|---|---|---|
| cases, 2026-10-27 published (`cut_0` = 5) | 0.099 | 0.416 | 0.254 | 0.112 | 0.050 | 0.058 | 0.901 | 0.058 |
| **cases, this vintage (`cut_0` = 5)** | **0.098** | 0.407 | 0.250 | 0.114 | 0.053 | **0.066** | **0.902** | **0.066** |
| cases, this vintage at `cut_0` = 6 | — | — | — | — | — | — | 0.856 | 0.063 |
| deaths, 2026-10-27 published (`cut_0` = 5) | 0.415 | 0.372 | 0.080 | 0.041 | 0.022 | 0.048 | 0.585 | 0.048 |
| **deaths, this vintage (`cut_0` = 5)** | **0.380** | 0.356 | 0.091 | 0.049 | 0.028 | **0.071** | **0.620** | **0.071** |
| deaths, this vintage at `cut_0` = 6 | — | — | — | — | — | — | 0.527 | 0.071 |

**The cut did not move, so nothing here is a convention artefact.** The case headline is flat
(+0.001) and the death headline rose **+0.035**. Decomposing the death move with the `*_as_prev`
scenarios of §9: `q_deaths` **+0.017**, `death_to_pm` **+0.012**, `w_cte` **+0.010**, regime
**+0.002**, offset by the tilt **−0.007** — sum +0.034, the rest Monte-Carlo noise.

**`still_+4` is the number to compare across vintages, and it moved more than usual on both
metrics: +0.008 for cases (0.058 → 0.066) and +0.023 for deaths (0.048 → 0.071).** Across the four
previous vintages `still_+4` ran 0.053 → 0.049 → 0.048 → 0.058 for cases and 0.039 → 0.040 → 0.039 →
0.048 for deaths. This vintage's death move is **three times** the largest previous week-on-week
move, and it is almost entirely `q_deaths` (+0.010) and `H_deaths` (+0.010) — i.e. the Ituri
harmonisation, and nothing else. **For the first time the deaths' >+4 residual exceeds the cases'.**

---

## 9. Sensitivity (`_sensitivity.json`, 120 000 draws per scenario)

Medians of `unreported_this_week` / `still_+4`:

| scenario | cases | deaths |
|---|---|---|
| **base (`cut_0` = 5, both readings agree)** | **0.902 / 0.066** | **0.620 / 0.071** |
| `cut0_6` — the spec-literal "end of Sunday" reading | 0.856 / 0.063 | 0.527 / 0.071 |
| `cut0_4` — a notional day less | 0.940 / 0.070 | 0.710 / 0.072 |
| `fast_cases` — onset→specimen anchor 25 % lower | 0.877 / 0.059 | — |
| `slow_cases` — onset→specimen anchor 25 % higher | 0.922 / 0.076 | — |
| `slow_aggregation` — specimen→count median raised to U(0.80, 2.40) | 0.917 / 0.068 | — |
| `no_batch` — harmonisation channel off (q = 0) | 0.884 / 0.041 | 0.513 / 0.007 |
| `big_batch` — harmonisation channel doubled | 0.921 / 0.089 | 0.726 / 0.138 |
| `q_deaths_at_harmonisation_rate` — `q_deaths` set literally to the Ituri 8.4 % | — | 0.555 / 0.032 |
| `flat_growth` — no occurrence tilt | 0.903 / 0.066 | 0.622 / 0.071 |
| `regime_as_prev` — regime back at +2 % | 0.901 / 0.066 | 0.618 / 0.071 |
| `w_pm_as_prev` — post-mortem share back at 0.320 | 0.900 / 0.065 | — |
| `w_cte_as_prev` — intra-CTE share back at 0.390 | — | 0.610 / 0.071 |
| `q_as_prev` — q back at 0.150 / 0.180 | 0.902 / 0.065 | 0.603 / 0.061 |
| `H_as_prev` — batch timing back at last week's | 0.902 / 0.065 | 0.620 / 0.061 |
| `death_pm_as_prev` — burial channel back at U(1.85, 4.40) | — | 0.608 / 0.068 |
| `tilt_as_prev` — tilt back at +0.010/day | 0.905 / 0.066 | 0.627 / 0.071 |
| `ALL_as_prev` — every parameter *and the cut* at its 2026-10-27 value | 0.901 / 0.058 | 0.586 / 0.049 |
| **`ebengo_shape`** — case routine delay replaced by Gamma(5.335, 0.620) | **0.962 / 0.027** | — |

*(A dash means the scenario does not act on that metric; `ebengo_shape` also neutralises the regime
factor, so its death row is a side effect and is not read.)*

The **cut convention** remains the largest single lever (−4.6 / +3.8 points for cases, −9.3 / +9.0
for deaths) — but it is not a judgement call this week, because both defensible readings land on the
same data day and only the spec-literal reading differs (§2.3). The **delay shape**
(`ebengo_shape`) is the second largest for cases and a genuine open question. The
**harmonisation channel** now dominates the death tail: switching it off drives the death
`still_+4` to **0.007**, doubling it to **0.138** — the clearest possible statement that the death
residual at +2…+4 and beyond is *attribution and a burial queue*, not laboratory confirmation.
`q_deaths_at_harmonisation_rate` shows the other side: reading the Ituri 8.4 % as the whole of `q`
would put the death headline at 0.555 and `still_+4` at 0.032. The chosen 0.215 sits between that
literal reading and the WHO 37.0 % upper anchor.

---

## 10. Self-check

`python3 -I reasoning/code/2026-11-03_future-underreporting-full_check.py` →
**1 581 checks, PASSED (0 failures)**.

- header matches exactly
  `forecast_date,anchor_date,current_week_ending,country,metric,quantity,horizon,horizon_week_ending,lo90,lo80,lo70,lo60,lo50,lo40,lo30,lo20,lo10,median,hi10,hi20,hi30,hi40,hi50,hi60,hi70,hi80,hi90`
- **18 rows**, 9 per metric (1 + 4 + 4); exactly the required set of (metric, quantity, horizon)
  keys, no duplicates; **row ordering identical to `forecasts/future_underreporting/2026-10-27_full.csv`**
  (asserted by reading that file)
- `forecast_date` 2026-11-03, `anchor_date` **2026-10-31** and `current_week_ending` **2026-11-01**,
  the latter two **recomputed independently** from `DRC_numerical_data_daily.csv`; `country` = DRC on
  every row
- anchor values recomputed independently from the processed CSV: **10 467 / 5 103**
- `horizon` = `0` only for `unreported_this_week` and `+1`…`+4` otherwise; `horizon_week_ending` =
  `current_week_ending + 7k` on every row (2026-11-01, 11-08, 11-15, 11-22, 11-29), and
  `days_from_anchor` = 8 / 15 / 22 / 29 at +1…+4 as the task frame specifies
- every value in **[0, 1]** and written to **3 decimal places**
- ordering `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90` on all 18 rows
- coherence identities hold **exactly on every Monte-Carlo draw** (asserted at `atol = 1e-9`) and
  within **0.026** on the medians; the check prints each residual
- `still_unreported` non-increasing in *k* and ≤ `unreported_this_week` at **all 19** quantile levels
  for both metrics
- frame reconciles with the in-repo series: 6 of 7 cohort report-days observed and the missing one
  is 2026-11-01; the death split closes 6/6 against INSP's own day total and the stated day totals
  close against the series individually on four days and across the 30–31 October pair
  (32 + 45 = 77); the laboratory identity holds on 5/6 and the sixth is a **+3 break in the backfill
  direction**; no backlog-dump exceedance in the processed series on either metric; cohort week
  Mon–Sat totals 407 / 216; the 2026-10-30 death cell is blank and the 2026-10-07/08 rows carry no
  cumulative value; `cut_0`'s data day is the anchor **and** its SitRep was published on or before
  `current_week_ending`; no `prior_forecasts/` mount exists
- the Ituri harmonisation figures (3 436 → 3 750, +314, national 5 372, withdrawn) are asserted
  against both `context_summary.json` and `DRC_numerical_data_daily_metadata.json`
- the NumPy replacements for SciPy are checked against closed-form values: the normal CDF at six
  points to 1e-12, the regularised incomplete gamma at three points to 2e-4
- the **hand-check** reproduces all ten `p_k` from the tabulated delay CDF by a different numerical
  route, within 0.012
- the architecture check reproduces the 2026-10-27 published medians within 0.005
- every parameter in the diagnostics carries a justification string **and** its 2026-10-27 value
- every current-outbreak figure traces to `data/processed/DRC_numerical_data_daily.csv`,
  `data/processed/DRC_numerical_data_daily_metadata.json`,
  `data/spread-summaries/spread_summary.json`, `data/context-summaries/context_summary.json`,
  `data/npi-summaries/npi_summary.json`, `data/pharma-summaries/pharma_summary.json` or
  `data/web_research/other_findings_summary.json`; every web input carries a URL and a date in §1.2

---

## 11. Main uncertainties, ranked

1. **How much of the week-44 death cohort will arrive only through a harmonisation exercise, and
   when.** §3.2 measured one exercise at **+314 deaths across 97 % of Ituri's health zones**, then
   watched it be withdrawn within 24 hours. The model raised `q_deaths` to 0.215 and the >+4 mass to
   0.33, but §5.5e shows that one such exercise, scaled nationally, is already larger than the
   model's whole accumulated >+4 death backfill for the epidemic to date. If exercises of that size
   recur, `big_batch` (`still_+4` = **0.138**) is nearer the truth than the base case; if the
   withdrawal means the figures were simply wrong, `q_deaths_at_harmonisation_rate`
   (`still_+4` = 0.032) is. This is by far the widest live uncertainty and is why the death
   `still_+4` band runs 0.026–0.161.
2. **The delay shape, not just its level** (§5.5b, §9). The model's median matches this outbreak's
   own direct onset→report measurement to **0.23 d**, but its body is slower and its tail fatter.
   Taken literally that gamma gives `unreported_this_week` **0.962** and `still_+4` **0.027** —
   simultaneously a *higher* headline and a *faster* backfill.
3. **The delay PMF is constructed, not fitted** (§4.1), and cannot be validated against realised
   backfill from this repository, now or later (§4.2).
4. **Half the week's investigation data are missing** (§4.3). The national line exists for 26, 27
   and 30 October only, and those three days span 95.9 %, 97.2 % and 78.7 % investigation rates, so
   the 8.4 % weekly figure could plausibly be anywhere between 5 % and 12 %.
5. **The two stopped provincial channels may be a stoppage or a deferral.** Tshopo resumed burials
   on 31 October; Bas-Uélé had not by the cut. Whether the ~33 unswabbed Tshopo bodies of the cohort
   week become very late confirmed deaths (this deliverable) or never-reported ones (the separate
   under-reporting task) is not determinable from the repository, and the split materially affects
   the `still_+4` denominator.
6. **Both composition shares still rest on six days** (§3.8), now corrected by a Sunday adjustment
   estimated from **two** realised Sundays. If that correction is itself biased, `w_cte` is the most
   exposed parameter: moving it back to 0.390 shifts the death headline by −0.010.
7. **The testing squeeze may be a supply fall or a demand fall.** Samples/day fell 14 % while
   positivity rose 1.55 points (§3.5); that is consistent with scarcer testing (slower reporting,
   priced here) but also with more targeted testing of a shrinking, better-identified pool (which
   would be neutral or faster). The repository publishes no testing-denominator breakdown that
   separates them.
8. **The Yakoma +3 is a single observation** (§3.3). It is the only directly observable case-side
   backfill event in the record, and three cases is far too small a sample to calibrate `q_cases`
   from; it supports the direction, not the level.
9. **The occurrence tilt is a compromise between two metrics 0.0127/day apart** (§3.1). Its effect
   on the CSV is 0.003 or less, but it drives §7's deflator, which is why §7 shows three growth
   scenarios spanning cohorts of 479–511 cases and 233–268 deaths.
10. **Sub-national heterogeneity is averaged away** across eight provinces, 67 health zones and a
    national series dominated by Ituri at ~71 % of cumulative cases — the very province whose
    mortality series was rewritten this week.
11. **A data-quality note that does not affect this forecast.** The narrative cohort-week case total
    (404) is three below the series total (407) because of the Yakoma addition; the narrative death
    total (216) matches the series exactly. Every fraction in the CSV is computed from the delay
    distribution and the cut, never from a count, so these gaps touch only §7's context numbers. The
    GitHub mirror lags the INSP fallback by two days (latest 2026-10-29) and the two agree where
    they overlap.
