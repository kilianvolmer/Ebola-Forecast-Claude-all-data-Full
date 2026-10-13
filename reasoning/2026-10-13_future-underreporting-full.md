# Reporting-delay / backfill nowcast — most recent reporting week
## 2026 Bundibugyo virus disease outbreak, Democratic Republic of the Congo

| | |
|---|---|
| **forecast_date** | **2026-10-13** (Tuesday) |
| **information cutoff** | 2026-10-13T00:00:00Z |
| **current_week_ending** | **2026-10-11** (Sunday) — ISO week **2026-W41**, Mon 2026-10-05 → Sun 2026-10-11 |
| **anchor_date** | **2026-10-10** — INSP SitRep **N°149**, cumulative **8,978** confirmed cases / **4,336** confirmed deaths |
| **country** | DRC only |
| **output** | `forecasts/future_underreporting/2026-10-13_full.csv` — 18 rows (2 metrics × (1 + 4 + 4)) |

> **What this is.** For the cohort of DRC cases whose **symptom onset** (and deaths whose **date of
> death**) falls inside ISO week 41 **and that will eventually be reported as confirmed**, this note
> estimates the fraction **not** yet in the national totals published by the end of that week
> (`unreported_this_week`, horizon 0), the **incremental** fraction arriving as late reports in each
> of the next four reporting weeks (`late_report_fraction`, +1…+4), and the **cumulative** fraction
> still missing at the end of each of those weeks (`still_unreported_fraction`).
>
> **Denominator.** Every fraction is of the **eventually-reported** week-41 cohort. Occurrences that
> are **never** reported are excluded; they are the subject of the separate permanent
> under-reporting task (`forecasts/underreporting/`). So `still_unreported_fraction` at **+4** is the
> share of *recoverable* reports still in flight after four weeks — **very late reports, not
> never-reported ones** — and must **not** be added to, or read as, a permanent undercount.
>
> **What this is not.** Not a four-week count forecast. The counts in §7 are context only.

---

## 1. Sources

### 1.1 In-repo — every current-outbreak figure in this note traces to one of these

| File | What was used | Coverage used |
|---|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | national cumulative confirmed cases / deaths by INSP SitRep **data day**; every weekly total and every daily increment in §3 | 2026-05-14 → **2026-10-10** (8,978 / 4,336) |
| `data/processed/DRC_numerical_data_daily_metadata.json` | anchor provenance: `insp_fallback` records SitRep **N°149** for data day **2026-10-10**, values 8,978 / 4,336, post `https://insp.cd/sitrep-n149-mve-bdbv-10-10-2026/`, PDF `SitRep_MVEBDB_149_10_10_2026.pdf`. `github_parser_conflicts` resolves 2026-10-01 / 10-04 / 10-05 / 10-06 in favour of the GitHub values (the parser values for those days were 4 and 2, i.e. province counts, not totals) | — |
| `data/spread-summaries/spread_summary.json` | per-SitRep **national daily line** for N°143–N°149 (data days 2026-10-04 → 2026-10-10): new confirmations, community post-mortem deaths, intra-treatment-centre deaths, stated day totals and stated cumulative totals; `report_history` (publication lag, 20 consecutive SitReps); the WHO AFRO weekly external situation report 21 line; country record DRC `active`, last confirmed case **2026-10-10** | INSP to **2026-10-10** |
| `data/context-summaries/context_summary.json` | 36 `surveillance_data_quality` records: national samples analysed and positivity by data day, national alert volume / verification / validation, contact-follow-up completeness, province-level reporting outages, point-of-entry completeness; plus `health_system`, `security_access`, `community_behavior` for the cohort week; and the WHO anchors (onset→death median 8 d on 1,052 deaths; the 26 July reconciliation split; the 26 active laboratories / >4,700 samples per day capacity) | INSP to **2026-10-10**, WHO to 2026-10-04 |
| `data/npi-summaries/npi_summary.json` | Ituri, North Kivu, Haut-Uélé and Tshopo safe-burial alerts, burials carried out, bodies swabbed and **bodies carried over to the following day**, for every cohort-week day | to 2026-10-10 |
| `data/pharma-summaries/pharma_summary.json` | screened for backlog / turnaround / retrospective language. One cohort-week hit: INSP for **10 October** reports that *retrospective entry of the Haut-Uélé vaccination data into the DHIS2 Tracker had started* after training of the provincial data managers — evidence that the DHIS2 retrospective-entry channel is live, used qualitatively only (it concerns vaccination data, not case or death counts) | to 2026-10-10 |
| `data/web_research/flexible_summary.json` | **the key new delay anchor this vintage** (record 264): Ebengo DM *et al.*, *Early epidemiological and spatial assessment of the Bundibugyo Ebola virus outbreak 2026*, Epidemiological.org, posted **2026-06-12**, `date_accessed` **2026-10-13** — onset→sample **Weibull(1.157, 4.859), mean 4.6 d, n = 249**; onset→**first result** **Gamma(5.335, rate 0.620), mean 8.6 d, n = 313**; 56.8% tested within 3 d of onset; 34% of results back within 7 d of sampling; onset→sample fell from ~20 d in late April to 5–10 d from May onward. Also: the Nyman open-source nowcast (two-day median lag from data date to public availability); the pooled onset→death 9.3 d (95% CI 8.5–10.1); the IDM spatial model's onset→death mean 12 d and its PCR-access probabilities 0.60 (laboratory-served zones) vs 0.29 (unserved); the WHO IHR Emergency Committee's "true size 3–4× surveillance" triangulation | to 2026-10-13 |
| `data/web_research/{acceptance,effectiveness,other_findings}_summary.json`, `screened_sources.json`, `flexible_screened_sources.json` | screened; refreshed this round (`date_accessed` maxima 2026-10-13). No further reporting-delay content beyond the above | to 2026-10-13 |
| `data/raw/bdbv2026_mobility_data/` + `data/processed/README_bdbv2026_mobility_data.md` | manifest `checked_at` **2026-07-27T00:18:32Z**, unchanged; the newest component predates the cohort week by eleven weeks | — |
| `forecasts/future_underreporting/2026-10-06_full.csv`, `reasoning/2026-10-06_future-underreporting-full.md` | the previous vintage, used as a **prior** and as an **ex-post test** (§8), not copied. **No `prior_forecasts/` mount is present** (checked: neither `./prior_forecasts` nor `/home/user/prior_forecasts` exists), so the in-repo copies were used | — |

**Mobility note.** The mirror carries **no cohort-week reporting signal** and contributes nothing
quantitative here. Its only bearing is structural: the corridors it maps (Ituri mining zones, the
DRC→Uganda points of entry) are the same peripheral, insecure areas where INSP reports the weakest
upward data flow — a qualitative argument for a fat right tail, not a model input.

### 1.2 Web — methods, delay anchors and forecast context (no current-outbreak counts taken from here)

- **Ebengo DM, Akilimali P, Mbala-Kingebeni P, et al.** *Early epidemiological and spatial
  assessment of the Bundibugyo Ebola virus outbreak 2026.* Epidemiological.org, posted 2026-06-12.
  <https://www.epidemiological.org/t/early-epidemiological-and-spatial-assessment-of-the-bundibugyo-ebola-virus-outbreak-2026/15>
  (fetched and verified **2026-10-13**; also held in-repo in `flexible_summary.json`). **The only
  direct onset-to-REPORT measurement for this outbreak.** Onset→sample **Weibull(shape 1.157,
  scale 4.859), mean 4.6 d, n = 249**; onset→first result **Gamma(shape 5.335, rate 0.620),
  mean 8.6 d, n = 313**, both on onsets 5–25 May 2026; 56.8% of patients tested within 3 days of
  onset; 34% of results returned within 7 days of sampling; the onset→sample delay fell from about
  20 days in late April to 5–10 days from May onward. *Only these population-level
  surveillance-delay statistics were taken; no laboratory, diagnostic or clinical content was read,
  extracted or used.*
- **NEJM correspondence, *Clinical Characteristics of Patients Infected with Bundibugyo Virus, DRC
  2026*** — <https://www.nejm.org/doi/full/10.1056/NEJMc2608070> (verified at the 2026-10-06 vintage;
  the full text returns HTTP 403 and the statistic was verified then from the indexed abstract
  text, and is carried forward unchanged). Among **129** patients who tested positive and had both
  dates recorded, the delay from **symptom onset to sample collection** had **mean 7.4 d (95% CrI
  5.3–13.5)** and **median 4.8 d (95% CrI 3.5–7.8)**. *Only this population-level surveillance-delay
  statistic was taken.*
- **Akhmetzhanov AR, Lee H, Jung S, Kayano T, Yuan B, Nishiura H.** *Analyzing and forecasting the
  Ebola incidence in North Kivu, the Democratic Republic of the Congo from 2018–19 in real time.*
  Epidemics 2019;27:123–131. DOI 10.1016/j.epidem.2019.05.002 (re-verified **2026-10-13**). Mean
  reporting delay **11.6 d (95% CI 11.3–11.9)**, time-varying. **Correction to the previous
  vintage:** the 2026-10-06 note attributed this figure to an unnamed "North Kivu 2018–2020"
  estimate; it is Akhmetzhanov *et al.* 2019 and covers 2018–19. The number itself is unchanged.
- **Tariq A, Roosa K, Mizumoto K, Chowell G.** *Assessing reporting delays and the effective
  reproduction number: the Ebola epidemic in DRC, May 2018–January 2019.* Epidemics
  2019;26:128–133. DOI 10.1016/j.epidem.2019.01.003 (citation re-confirmed 2026-10-13; the
  publisher page would not render, so the specific figures — mean reporting delay falling 81.1%
  from **17.4 weeks (95% CI 13–24.1)** in May 2018 to **3.3 weeks (2.7–4.2)** by September 2018 and
  **1.7 weeks (95% CI 1.6–1.9) ≈ 11.9 d** over the last four epidemic weeks — are carried from the
  2026-10-06 verification and are **not** re-verified today. They are plausibility context, not
  model parameters.)
- **epiforecasts, *BVDOutbreakSize*** — <https://epiforecasts.io/BVDOutbreakSize/stable/>
  (fetched 2026-10-13; the stable page states **"Data as of: 27 September 2026", last updated
  1 October 2026**, so it has **not** been rebuilt over the cohort week and carries no week-41
  information). A live joint Bayesian renewal model for this outbreak that jointly estimates
  ascertainment per surveillance stream. Its onset-to-report prior, taken from the 2012 Isiro BDBV
  line-list reanalysis with an implied mean near **4 d**, remains the fast external anchor.
- **WHO AFRO weekly external situation report 21** (data as of 2026-10-04) — read **through the
  in-repo `spread_summary.json`**, not fetched: 64 affected health zones across seven provinces with
  Alimbongo (Nord-Kivu) newly affected, and **487 confirmed cases / 224 confirmed deaths in the week
  ending 4 October**, cumulative 8,603 / 4,148. Those two weekly figures are **identical** to the
  W40 totals computed from `DRC_numerical_data_daily.csv` (§3.1) — an independent cross-check with
  no disagreement to record.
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
  the occurrence-day weights only). All accessed 2026-10-13 or earlier in this pipeline.

**No remembered or invented delay distribution is used.** Every delay parameter in §5 is either
computed from an in-repo file or pinned to a citation above, and each is a named entry of `PARAMS`
in the model script carrying its own justification string **and its 2026-10-06 value**.

### 1.3 Scripts written for this vintage

| Path | Role |
|---|---|
| `reasoning/code/2026-10-13_future-underreporting-full_frame.py` | builds the frame from the in-repo sources only; parses the per-SitRep national daily split, national samples/positives, the safe-burial queue and the national alert table; runs the laboratory-identity check, the narrative-vs-series reconciliation and the backlog-dump screen |
| `reasoning/code/2026-10-13_future-underreporting-full_frame.json` | its output — **every observed number quoted below** |
| `reasoning/code/2026-10-13_future-underreporting-full_model.py` | 400,000-draw Monte-Carlo nowcast; **writes the CSV**; every judgement call is a named, documented entry of `PARAMS` carrying its 2026-10-06 value |
| `reasoning/code/2026-10-13_future-underreporting-full_diagnostics.json` | `p_k`, the conditional weekly delay PMF, marginal delay CDFs, both calibration checks, and the parameter dictionary with justifications |
| `reasoning/code/2026-10-13_future-underreporting-full_sensitivity.py` / `.json` | fourteen scenario re-runs (§9), including the architecture check and the new `ebengo_shape` bound |
| `reasoning/code/2026-10-13_future-underreporting-full_implied_counts.py` / `.json` | implied late case/death counts (§7, context only) |
| `reasoning/code/2026-10-13_future-underreporting-full_check.py` | self-check, 375 assertions (§10) |

Reproduce with (**`/usr/bin/python3.13`** — the default `python3` on this image is 3.11 and has no
NumPy; 3.13 carries NumPy 2.5.3 and SciPy 1.18.1):

```
/usr/bin/python3.13 -I reasoning/code/2026-10-13_future-underreporting-full_frame.py
/usr/bin/python3.13 -I reasoning/code/2026-10-13_future-underreporting-full_model.py
/usr/bin/python3.13 -I reasoning/code/2026-10-13_future-underreporting-full_implied_counts.py
/usr/bin/python3.13 -I reasoning/code/2026-10-13_future-underreporting-full_sensitivity.py
/usr/bin/python3.13 -I reasoning/code/2026-10-13_future-underreporting-full_check.py
```

---

## 2. Frame

### 2.1 Country

**DRC only.** `spread_summary.json` country record: status `active`, last confirmed case
**2026-10-10**; cases notified during the cohort week from Ituri, North Kivu, Haut-Uélé, Tshopo and
Bas-Uélé, with Sud-Ubangi and South Kivu also inside the reporting frame (64 health zones in seven
provinces as of 4 October). Uganda (outbreak declared over 2026-07-28 / 2026-08-25), France,
Germany and Kenya do not enter this deliverable; other countries enter only through the separate
spillover forecast.

### 2.2 Week and anchor

`current_week_ending` = the latest Sunday on or before `forecast_date` 2026-10-13 = **2026-10-11**
(ISO week 2026-W41, Mon 2026-10-05 → Sun 2026-10-11). `anchor_date` = the latest date on or before
the cutoff on which the DRC series reports either cumulative confirmed cases or deaths =
**2026-10-10** (the last row of the series), anchoring **8,978 / 4,336**. The metadata's
`insp_fallback` block records exactly those values for SitRep **N°149**, data day 2026-10-10. The
anchor is **one day short** of `current_week_ending` — one day shorter than at the 2026-10-06
vintage, where it was two.

**Three gaps in the processed CSV, all resolved.** The CSV has **no row for 2026-10-03** and **blank
cumulative case/death columns for 2026-10-07 and 2026-10-08** (SitReps N°146 and N°147 state the
day's split but no cumulative total). The per-SitRep narrative in `spread_summary.json` supplies the
daily values for 2026-10-04 → 2026-10-10, and running them forward from the CSV's 2026-10-04
cumulative **closes exactly** on the two days the CSV does report
(`frame.narrative_series_reconciliation`):

```
8,603 +62 +63 +59 +58 +69 = 8,914  = CSV 2026-10-09   then +64 = 8,978 = CSV 2026-10-10
4,148 +30 +27 +37 +33 +40 = 4,315  = CSV 2026-10-09   then +21 = 4,336 = CSV 2026-10-10
```

so the cohort week is fully resolved day by day with nothing invented. 2026-10-03 remains
unresolvable at day level (no SitRep N°142 in the corpus) but lies in the **previous** week, whose
7-day total is known from the cumulative difference and is independently confirmed by WHO (§3.1).

### 2.3 Cut convention — this week it is **observed**, not assumed

INSP publishes the SitRep for data day *D* on *D+1*. `report_history` in `spread_summary.json`
shows a **1-day lag on all 20 INSP SitReps for data days 2026-09-20 → 2026-10-10**, including
weekends (`frame.insp_publication_lag`); the single 2-day row is the known N°141 filename quirk, not
a publication delay. So

```
cut_k = 5 + 7k  days after Monday 2026-10-05
cut_0 =  5  ->  data day Sat 2026-10-10, published Sun 2026-10-11 = current_week_ending
cut_1 = 12  ->  data day Sat 2026-10-17, published Sun 2026-10-18
cut_2 = 19  ->  data day Sat 2026-10-24, published Sun 2026-10-25
cut_3 = 26  ->  data day Sat 2026-10-31, published Sun 2026-11-01
cut_4 = 33  ->  data day Sat 2026-11-07, published Sun 2026-11-08
```

`p_k` is therefore exactly "everything published up to and including `horizon_week_ending`", and
`horizon_week_ending` at +k equals `current_week_ending + 7k` = 2026-10-18 / 10-25 / 11-01 / 11-08,
matching the pipeline's horizon dates.

**The improvement over 2026-10-06.** That vintage's cut_0 was the *assumed* publication of data day
Sat 2026-10-03, one day beyond its anchor, and it was the single largest lever in its sensitivity
analysis. A week later the corpus still contains **no SitRep N°142 and no data day 2026-10-03**, and
the processed series still has no row for it — on the evidence now available that publication never
happened, so that vintage's true cut_0 was offset 4, which its own `cut0_4` scenario priced
(§8.1). **This vintage's cut_0 is a publication that is in the corpus** (N°149, `date_report`
2026-10-11) and whose data day **is the anchor**; the model asserts both
(`frame.contract.cut0_data_day_is_anchor` and `…cut0_sitrep_published_in_corpus`, both `true`).

### 2.4 Horizons

| horizon | horizon_week_ending | meaning |
|---|---|---|
| 0 | 2026-10-11 | already in the national totals published inside the cohort week |
| +1 | 2026-10-18 | late reports arriving in week 42 |
| +2 | 2026-10-25 | late reports arriving in week 43 |
| +3 | 2026-11-01 | late reports arriving in week 44 |
| +4 | 2026-11-08 | late reports arriving in week 45 |

---

## 3. Evidence

All numbers in this section are reproduced by `_frame.py` into `_frame.json`.

### 3.1 Daily reconstruction of the cohort week (SitReps N°144–N°149)

| data day | SitRep | new cases | community PM deaths | intra-CTE deaths | new deaths | samples analysed | positives | positivity |
|---|---|---|---|---|---|---|---|---|
| 2026-10-04 *(W40 Sun)* | 143 | 59 | 23 | 11 | 34 | 331 | 59 | 17.8% |
| **2026-10-05** Mon | 144 | 62 | 20 | 10 | **30** | 311 | 62 | 19.9% |
| **2026-10-06** Tue | 145 | 63 | 17 | 10 | **27** | 523 | 63 | 12.0% |
| **2026-10-07** Wed | 146 | 59 | 26 | 11 | **37** | 393 | 59 | 15.0% |
| **2026-10-08** Thu | 147 | 58 | 14 | 19 | **33** | 390 | 58 | 14.9% |
| **2026-10-09** Fri | 148 | 69 | 30 | 10 | **40** | 431 | 69 | 16.0% |
| **2026-10-10** Sat | 149 | 64 | 13 | 8 | **21** | 445 | 64 | 14.3% |
| **cohort Mon–Sat total** | | **375** | **120** | **68** | **188** | **2,493** | **375** | **15.04%** |

Reconciliation, all from the series: 375 = 8,978 − 8,603 and 188 = 4,336 − 4,148; and the death
split closes **exactly on all six days** against INSP's own stated day total
(`frame.cohort_week_narrative.split_closes`, 6/6). Weekly totals from the series:
cases 572 (W37), 475 (W38), 383 (W39), **487 (W40)**, 427.2 (W41, 7-day-equivalent);
deaths 284, 222, 192, **224**, 220.0. **WHO AFRO's weekly external situation report 21 reports
exactly 487 / 224 for the week ending 4 October** — the in-repo series and WHO agree with no
discrepancy.

### 3.2 A structural finding, re-verified on a third week: the case series is a **laboratory-result-date** series

On **every one of the six** cohort-week data days — and on **14 of 14** days across the two weeks for
which INSP publishes a national denominator — the daily rise in national cumulative confirmed cases
**equals** the number of samples testing positive that same day (`_frame.py`, `lab_identity_check`):

| data day | 10-05 | 10-06 | 10-07 | 10-08 | 10-09 | 10-10 |
|---|---|---|---|---|---|---|
| new confirmed cases (series/narrative) | 62 | 63 | 59 | 58 | 69 | 64 |
| positives that day (INSP) | 62 | 63 | 59 | 58 | 69 | 64 |

Consequences for the delay model, unchanged and now confirmed on a third week:

1. There is **no national aggregation lag** between a positive result and its appearance in the
   cumulative total. The whole occurrence-to-report delay sits **upstream** of the result:
   onset → care-seeking (or death) → alert → specimen → analysis. It does **not** follow that the
   specimen→result step is zero — a sample analysed on day *D* may have been collected days
   earlier; that step is what `case_specimen_to_count_median` prices.
2. The published series **never revises backwards** — monotone non-decreasing throughout, no past
   data day restated in place. A reporting triangle `n_{t,d}` therefore **cannot** be formed from the
   repository (§4.1, §5.1).
3. Deaths enter by two channels only — community deaths confirmed by post-mortem swab and deaths
   inside a treatment centre — and the arithmetic closes exactly every day (§3.1). There is no
   third, slower channel inside the routine series.
4. **The identity held on both days the epicentre dropped out of the national alert table**
   (8 and 10 October, §3.4). Case confirmation runs on the laboratory channel, which did not
   interrupt; it is the *alert* channel that interrupted. That is why this week's province-level
   outages are priced in `q` rather than in the routine delay.

### 3.3 Magnitude of right-truncation

One day (Sun 2026-10-11) lies outside the observed part — against two days a week ago. Over the six
most recent complete weeks the **Mon–Sat share** of the week was, from the series
(`frame.right_truncation.window_weeks`),

- cases 0.88566, 0.86007, 0.89860, 0.87158, 0.87206, 0.87885 → **mean 0.87780**
- deaths 0.85556, 0.81522, 0.87676, 0.85135, 0.88021, 0.84821 → **mean 0.85455**

(the W40 row uses the week total from the cumulative difference and the Sunday value 59 / 34 from
SitRep N°143, since 2026-10-03 has no row), so the **7-day-equivalent announced volume** of week 41 is

```
cases  375 / 0.87780 = 427.2
deaths 188 / 0.85455 = 220.0
```

against W40 actuals of **487 / 224**: **−12.3%** and **−1.8%**. **The report-date series has given
back most of W40's rebound on the case side and is flat on deaths.** The four-week report-date path
is 475 → 383 → 487 → 427.2; a log-linear fit through it gives **−0.0078 per week**, i.e. essentially
flat with large week-to-week noise.

*This step affects only the context counts of §7 and the occurrence tilt — not the CSV fractions,
which depend on the delay distribution and the cut, never on an observed count.*

### 3.4 Is the week faster or slower? — the ascertainment signature reversed **again**, now to the fast side

| | W40 days with a national denominator (28, 29, 30 Sep, 1, 2, 4 Oct) | W41 Mon–Sat (5–10 Oct) |
|---|---|---|
| samples analysed | 380, 328, 474, 452, 323, 331 → **2,288** | 311, 523, 393, 390, 431, 445 → **2,493** |
| mean samples/day | **381.3** | **415.5** (**+9.0%**) |
| positives | 385 | 375 |
| mean confirmations/day | 64.2 | 62.5 (**−2.7%**) |
| pooled positivity | **16.83%** | **15.04%** (**−10.6% relative**) |

**More tests per day, a lower positive fraction and flat confirmations** is the signature of specimen
collection *keeping pace* with incidence — the mirror image of the contraction signature that drove
the 2026-10-06 vintage to raise `q` and shift the regime factor slow. This is the **third reversal
in three weeks** (W39 improving → W40 contracting → W41 improving), which is itself the strongest
argument for moving `q` in small steps (§8.3).

**The one-day alert backlog did not recur.** National alert verification across the cohort week
(`frame.national_alerts`): **100%** on 6 October (3,035 alerts, 494 validated, 16.3%), **100%** on
7 October (3,197 / 506 / 15.8%), **100%** on 8 October (1,722 / 270 / 15.6%), **97.1%** on 9 October
(3,149 raised, 3,059 verified, 473 validated / 15.5%) and **97.6%** on 10 October (1,713 / 310 /
18.5%). Against the **57.9%** verification collapse of 30 September that produced last vintage's
quantified ≈38-confirmation deferral, there is **no comparable case-side deferral this week**.

**Contact follow-up improved**: 80.4% (5 Oct), 82.0%, 80.0%, 83.5%, 83.1%, 81.0% (10 Oct), against
73.1–82.0% the week before — still far short of the 95% requirement, with North Kivu lowest
(76.0–80.2%).

**Province-level reporting outages — the slow-side counterweight, all INSP, all inside the cohort week:**

- **Ituri, which holds about 74% of cumulative confirmed cases, transmitted no alert data at all for
  8 October and no updated alert or contact-follow-up data for 10 October**, so the national alert
  and contact-follow-up figures of those two days exclude the epicentre. (The alert volumes of 1,722
  and 1,713 on those days against ~3,100 on the others are that absence.)
- **Sud-Ubangi** transmitted nothing on 8, 9 and 10 October; **South Kivu** nothing on 4 and
  6 October, with point-of-entry completeness 55.6%.
- **Ituri's community-engagement reporting** covered 10–11 of its 28 affected health zones
  (**36–39.3%**) on every day of the week.
- **Haut-Uélé**: "weak data reporting from Boma Mangbetu and Pawa" repeated on 5, 6 and 7–10 October;
  only **3 of 7** health zones transmitted IPC data on 9 October; point-of-entry completeness 70.0%.
- **Bas-Uélé**: its continuity-of-care pillar transmitted **nothing at all** on 9 and 10 October; only
  19 of 41 notification sites are functional points of control (46.3%) and none of its 11 points of
  entry is reinforced, on every day of the week.
- **WHO for 4 October**: only **201 of 750 expected community alerts** reported (**26.8%**).
- **North Kivu**: ambulance-data completeness **57%** listed among case-management concerns on 9 and
  10 October.

### 3.5 No backlog dump inside the cohort week

Resolvable single-day increments 2026-08-01 → 2026-10-10 (`frame.backlog_dump_screen`, n = 66):
cases mean **75.11**, sd **16.72** (mean + 2sd = **108.5**); deaths mean **38.44**, sd **10.66**
(mean + 2sd = **59.8**). Week 41's daily increments are **62, 63, 59, 58, 69, 64** cases and
**30, 27, 37, 33, 40, 21** deaths — maxima **69** and **40**, **zero exceedances**. The week is
unusually *flat*: the case increments span only 58–69. There is no discrete reconciliation event to
net out.

The one hard quantification of the batch channel remains WHO's own for the week to **26 July 2026**:
of the **839** additional confirmed cases and **470** additional confirmed deaths reported since
19 July, **272 cases (32.4%)** and **174 deaths (37.0%)** were identified through **retrospective
data reconciliation (batch reporting)**. Those two percentages remain the *upper* anchors for `q`
and the reason `q_deaths > q_cases`.

### 3.6 Delay-shape evidence

**Fast side (case channel).**
- No laboratory queue: WHO for 20 September 2026 reports **26 active laboratories** and combined
  capacity **>4,700 samples/day** against 415.5/day actually analysed — an order of magnitude of
  headroom, and throughput **rose** this week.
- The result day **is** the report day (§3.2), on 14 of 14 measurable days.
- Alert verification 97.1–100% on every cohort day; **all** validated suspects investigated.
- No backlog dump; the flattest week of increments in the series.

**Slow side (death channel) — the clearest new signal of the week, and it is measured.**
North Kivu's safe-burial pillar, which a week ago swabbed 43 of 45 alerts (95.6%) on 30 September
and 51 of 51 (100%) on 2 October, has developed a **standing queue of bodies**
(`frame.burial_queue`):

| data day | alerts | carried in | expected | burials carried out | bodies swabbed | **carried over to next day** |
|---|---|---|---|---|---|---|
| 2026-10-05 | 45 | 42 | 87 | 45 | 45 | — |
| 2026-10-08 | 58 | — | 58 | 56 (no swab failure) | 58 | **51** |
| 2026-10-09 | 36 | 51 | 87 | 50 (64.9%) | 36 | **37** |
| 2026-10-10 | 64 | 37 | 101 | 53 (52.5%) | 64 | **48** |

Ituri's queue is small but persistent: 96 / 100 / 106 / 99 / 91 / 108 alerts per day of which
**8.0/day on average were carried over from the previous day** (6, 8, 8, 8, 10, 8), with burial
completion **57.6–78.0%** and **22–32% failures** on four of the six days, attributed to resistance
at Bambu, Mambasa, Mangala, Fataki, Mandima, Komanda, Nyankunde, Mongbwalu and Nia-Nia.

Little's law on the two provinces that publish the queue:

```
North Kivu   48 bodies / 50.75 swabs per day = 0.946 d of queue
Ituri         8.0       / 69.17              = 0.116 d
swab-weighted national                         0.467 d     (about 0.05 d a week ago)
```

**And its size in confirmed deaths.** Across the cohort week the two provinces swabbed **618**
bodies while **120** community post-mortem deaths were confirmed nationally — a **19.42%**
confirmation rate per body swabbed (an upper-leaning figure: the numerator is national, the
denominator two provinces; adding Haut-Uélé's, Tshopo's and Bas-Uélé's handful of daily swabs would
put it near 18%). The **56 bodies in the queue at the cut** (48 North Kivu, stated; 8 Ituri, the
province's own mean carry-in used as a proxy because INSP does not state its 10 October end-of-day
figure) therefore carry

```
56 x 0.1942 = 10.9 expected confirmed community deaths
10.9 / 220.0 = 4.9% of the 7-day-equivalent death cohort
```

deferred past 10 October. **This is the single most concrete late-reporting quantity available this
week, and unlike last week's it is on the death side.** Because the queue is *persistent* (51 → 37 →
48 on three consecutive days) rather than a one-day collapse that cleared, it argues for a longer
`death_to_pm_result` **and** a later-weighted `H_deaths`, not just extra mass at +1.

**Further slow-side items, death channel.** INSP states for **5, 6 and 7 October** that "the upward
reporting of community-death alerts in Bas-Uélé remains **weak and late**, so deaths occurring in
the community continue to be **ascertained incompletely and with delay**" — an explicit publisher
statement of death-reporting delay. Tshopo swabbed only **3 of 8** expected bodies (37.5%) on
7 October. Ituri's ring opening ran at 59.5–64.7% on 9–10 October.

**Security and access, both metrics.** Butuhe point of control (North Kivu) non-functional since the
26 September incident that killed a provider, still closed on 6, 7, 9 and 10 October; Avakubi and
Zunguluka (Ituri) non-functional for insecurity on 9 and 10 October; a decontamination team assaulted
at the Boikeni health centre on 7 October; a safe-burial team assaulted at Bundji on 8–9 October; the
surveillance focal point of Kabondo health zone (Tshopo) seriously wounded with machete blows during
an investigation on 6 October, and a response team attacked while tracing contacts around a
community death there.

**Occurrence-vs-report gap, acknowledged by the publishers.** WHO shades the most recent
epidemiological week of its onset curve as incomplete because of reporting delays and has repeatedly
warned that 21-day comparisons must be read against "reporting delays and retrospective data
reconciliation". INSP states its figures "restent évolutives et peuvent être ajustées après
consolidation, validation et harmonisation". The publishers themselves cannot date most confirmed
cases by onset — which is why the delay has to be **constructed** (§5.1).

### 3.7 Composition of the cohort week

| quantity | W38 | W39 | W40 (6 obs. days) | **W41 (Mon–Sat)** | direction |
|---|---|---|---|---|---|
| intra-CTE deaths / all deaths | 86/222 = **38.74%** | 69/192 = **35.94%** | 59/190 = **31.05%** | **68/188 = 36.17%** | **back up** |
| community PM deaths / all deaths | 61.3% | 64.1% | 68.9% | 63.8% | back down |
| community PM deaths / new confirmations | 136/475 = **28.63%** | 123/383 = **32.11%** | 131/385 = **34.03%** | **120/375 = 32.00%** | **back down** |

Both movements are **fast-side** and both **reverse the direction the 2026-10-06 vintage read off
them**: a larger share of deaths now enters on the day it occurs, and a slightly smaller share of
case confirmations arrives only through the post-mortem route. The three-week pooled values
(W39–W41) are **34.39%** and **32.72%**. Because the intra-CTE share has now moved in both
directions within four weeks (38.7 → 35.9 → 31.1 → 36.2) with no trend, this vintage sets `w_cte`
**between** the cohort and the pooled value and **widens** its prior rather than chasing the latest
week (§5.4).

---

## 4. What the permitted evidence does **not** let me assess

1. **Realised backfill.** No reporting triangle exists: the report-date series never revises
   backwards (§3.2) and the occurrence-date curve is published only as a shaded figure, never as a
   per-vintage table. The delay PMF is **constructed** from the observed ascertainment channels, not
   **fitted**, and cannot be validated against observed completion — not now, and not in four weeks.
   Only the partial-week completion step and the cut convention have ex-post tests (§8.1).
2. **Onset dates.** There is no line list in the repository, and the publishers have onset dates for
   only a minority of confirmed cases — Ebengo *et al.* report onset recorded for **41.9%** of early
   positives. Both individual-level anchors (NEJM n = 129; Ebengo n = 249 / 313) are **early-phase**
   measurements of this outbreak, taken when the affected geography was three health zones rather
   than 64.
3. **The current specimen→result interval.** The laboratory identity (§3.2) pins result→count at
   zero but says nothing about how long a sample waits before analysis today. Ebengo's early-phase
   figures imply about 4 days (8.6 − 4.6); capacity today is tenfold demand, which should be much
   shorter, but there is no current measurement. This is carried in
   `case_specimen_to_count_median` and bounded by the `ebengo_shape` scenario (§9).
4. **Whether the week's flatness is real incidence or an ascertainment ceiling.** §3.5 rules out a
   discrete dump and §3.4 gives an improving-ascertainment signature, but nothing in the permitted
   evidence settles how much of W41's −12% on cases is a genuine fall in occurrences. It is carried
   in `q`, in the occurrence tilt `r` and in the regime factor, not resolved.
5. **The next harmonisation batch.** Its size and week are unobservable; the Dirichlet on `H`
   randomises the week and §9's `big_batch` bounds the size.
6. **Date-of-death dating for bodies that queue.** A body swabbed two days after the burial alert
   may have an uncertain date of death, which both lengthens and blurs the death-delay tail. Priced
   through the lognormal tail and `q_deaths`, not measured.
7. **Sub-national heterogeneity.** The IDM spatial model puts PCR access at 0.60 in
   laboratory-served zones against 0.29 in unserved ones — a direct statement that the delay in
   Mandima or Pawa is not the delay in Bunia or Beni. The national series does not support a
   stratified delay; the mixture weights here are national.
8. **The Ituri end-of-day burial queue on 10 October.** INSP states North Kivu's (48) but not
   Ituri's; the province's own mean carry-in (8.0) is used as a proxy and flagged as such in the
   frame (`queue_at_cut_is_proxy`).
9. **Mobility.** The mirror is eleven weeks stale (§1.1) and contributes nothing quantitative.
10. **Sunday 2026-10-11.** The anchor stops on Saturday; the cohort's seventh day is unobserved.
    Unlike a week ago this does **not** touch cut_0 (§2.3), only the §7 context counts.

---

## 5. Model

### 5.1 Why an analytic single-week nowcast rather than a fitted triangle

NobBS, the chain ladder and the reverse-time-hazard estimator all need `n_{t,d}` = occurrences of
week *t* first reported at delay *d*. **This outbreak publishes no such triangle** (§3.2, §4.1). The
decomposition those methods formalise (McGough et al. 2020; Höhle & an der Heiden 2014) is therefore
applied **analytically** to the single week-41 cohort, with every ingredient pinned to §3 or §1.2.

### 5.2 Estimator

For each metric and each of **400,000** draws (`_model.py`, seed **20261013**, 8 chunks of 50,000):

```
p_k = (1 - q) * E_u[ F_routine(cut_k - u + 0.5) ]  +  q * Hcum_k

unreported_this_week      = 1 - p_0
late_report_fraction_+k   = p_k - p_{k-1}
still_unreported_+k       = 1 - p_k
```

- **`u`** — occurrence day in the cohort week, `0` = Mon 2026-10-05 … `6` = Sun 2026-10-11, weighted
  by `exp(r·u)` and normalised. At cut_0 the seven days have `5.5, 4.5, 3.5, 2.5, 1.5, 0.5, −0.5`
  days of delay available, so **Sunday's occurrences are structurally unreportable at horizon 0** —
  about a seventh of the cohort before any delay is applied.
- **`+0.5`** — the double-interval-censoring continuity correction (Park / Charniga et al.).
- **`F_routine`** — the occurrence → national-cumulative delay CDF: a two-component lognormal mixture
  whose components are the ascertainment channels **actually observed in week 41** (§3.7). Each
  component is unimodal in delay and effectively zero at a maximum delay (van de Kassteele et al.),
  and each is itself the **sum of two stages**, approximated as a lognormal by **Fenton–Wilkinson
  moment matching**.
- **`q`, `Hcum_k`** — the discrete national **harmonisation / batch-reconciliation** channel: a share
  `q` of the eventually-reported cohort reaches the national total only through DHIS2 cleaning and
  provincial reconciliation, delivered in weekly lumps `H` (Dirichlet over +1, +2, +3, +4, >+4, with
  `H_0 = 0`). Because `H` sums to one over those five buckets, `p_k → 1`: the denominator is the
  eventually-reported cohort, with **no ascertainment ceiling**.

Because every quantity is formed **per draw**, the coherence identities hold **exactly on every
draw** (asserted in the script with `atol=1e-9`), and the published numbers are marginal quantiles of
that joint distribution.

### 5.3 Routine delay distributions

**Cases** — occurrence = symptom onset; event = appearance in the national confirmed total.

| component | weight | stage 1 | stage 2 | justification |
|---|---|---|---|---|
| **living at confirmation** | `1 − w_pm` ≈ 0.678 | onset → specimen: median ~ LN(ln **4.4**, 0.19) clipped [3.0, 7.8]; sdlog U(0.72, 1.05) | specimen → national count: median U(**0.55**, **1.80**); sdlog U(0.50, 0.95) | Stage 1 now sits between **two** anchors for this outbreak: NEJM's median **4.8 d (95% CrI 3.5–7.8)** on 129 positives, and Ebengo *et al.*'s onset→sample **Weibull(1.157, 4.859)** on 249, whose median is `4.859·(ln2)^(1/1.157) = 3.54 d` (mean 4.6 d). Centred below NEJM's point (whose sample also contains post-mortem confirmations, modelled separately) and above Ebengo's early-phase median (whose geography was three health zones against 64 now). The clip *is* the NEJM credible interval. Stage 2 shortened from U(0.6, 1.9) because the result day **is** the report day (§3.2, 14/14) and the one-day verification collapse that justified the old upper bound did not recur. |
| **deceased at confirmation (post-mortem swab)** | `w_pm` ~ Beta(mean **0.322**, conc 30) | onset → death: median U(7.2, 9.6); sdlog U(0.45, 0.75) — **not** scaled by the regime factor, it is biological | death → post-mortem result: median U(**1.8**, **4.1**); sdlog U(**0.68**, **1.08**) | Weight from the observed 120/375 (W41), 131/385 (W40), 123/383 (W39); the three-week pooled value is 0.3272 and the series is no longer rising, so the mean sits at the cohort value nudged towards the pooled value. Onset→death from **WHO: median 8 d** on 1,052 deaths (in-repo) and the pooled literature estimate **9.3 d (8.5–10.1)**, with the IDM model's 12 d mean above. Death→result **raised ~0.3–0.5 d** on the measured burial queue of §3.6. |

**Deaths** — occurrence = date of death; event = appearance in the national death total.

| component | weight | delay | justification |
|---|---|---|---|
| **intra-treatment-centre death** | `w_cte` ~ Beta(mean **0.350**, conc **22**) | lognormal median U(0.35, 1.00); sdlog U(0.50, 0.95) | Observed 68/188 (W41), 59/190 (W40), 69/192 (W39), 86/222 (W38); three-week pooled 0.3439. The share has moved in both directions within four weeks, so the mean is set **between** the cohort value and the pooled value and the concentration widened 25 → 22 (sd 0.091 → 0.100). INSP's SitRep for data day *D* lists the confirmed deaths **of that day** and the two channels close exactly on 6 of 6 days, so this is same-day to next-day. |
| **community death, post-mortem swab** | `1 − w_cte` | **the same physical channel as the case post-mortem stage 2**, drawn once and shared: median U(1.8, 4.1); sdlog U(0.68, 1.08) | Sharing the draw keeps the two metrics coherent: a week in which bodies queue is a week in which both post-mortem case confirmations and community-death reports are slow. |

**System-wide timeliness regime.** A single multiplicative factor `exp(N(0.00, 0.150))`, clipped to
**[0.68, 1.50]**, scales **every reporting-side median** (onset→specimen, specimen→count,
death→post-mortem result, intra-CTE death→report) but **not** the biological onset→death interval.
Realised: median **1.0005**, 5th–95th **0.781–1.280**.

Two changes from the 2026-10-06 vintage, both deliberate:
- **the mean returns to neutral** (+0.02 → 0.00) because every signal that justified the slow-side
  shift reversed inside the cohort week (§3.4: verification 97.1–100% against 57.9%; samples/day
  +9.0%; pooled positivity −10.6% relative; contact follow-up up). The offsetting slow-side items —
  the epicentre's two blank alert days and the North Kivu burial queue — are priced in `q` and in
  `death_to_pm_result`, not twice over here;
- **the sd narrows slightly** 0.155 → 0.150 because the spread the factor has to span is smaller:
  the corpus now holds a **direct onset→report measurement for this outbreak** (Ebengo's
  Gamma mean 8.6 d) sitting between epiforecasts' ~4 d prior and Akhmetzhanov's 11.6 d.

### 5.4 The harmonisation channel and the occurrence tilt

| parameter | value (prev) | justification |
|---|---|---|
| `q_cases` | Beta(mean **0.135**, conc 26) — *was 0.150* | **Lowered, modestly.** Down-weighting: the quantified alert backlog did not recur (verification 100/100/100/97.1/97.6% across 6–10 Oct); the contraction signature reversed (samples/day +9.0%, pooled positivity −10.6% relative, confirmations flat); contact follow-up 80.0–83.5%; zero backlog-dump exceedances. Holding it up: Ituri (≈74% of cumulative cases) transmitted **no alert data at all** for 8 Oct and none for 10 Oct; Sud-Ubangi silent 8–10 Oct; South Kivu silent 4 and 6 Oct; Ituri community-engagement completeness 36–39.3%; WHO records 201 of 750 expected community alerts (26.8%) on 4 Oct; the outbreak reached **64 health zones in seven provinces** with Alimbongo newly affected; and INSP reports retrospective DHIS2 entry only *starting* for Haut-Uélé on 10 Oct. Upper anchor unchanged: WHO's reconciliation week, 272/839 = **32.4%**. The move is about **half** the size of last week's, per §8.3. |
| `q_deaths` | Beta(mean **0.165**, conc 23) — *was 0.175* | Lowered **less** than cases, so the gap widens. Higher than cases for the standing reason (WHO's split gives 174/470 = **37.0%** for deaths; retrospective death corrections recur), and held up by two death-specific findings: the measured North Kivu burial queue worth ≈**10.9 confirmed community deaths ≈ 4.9%** of the 7-day-equivalent cohort (§3.6), and INSP's explicit "weak and late" statement for Bas-Uélé's community-death alerts on 5, 6 and 7 October. |
| `H_cases` | Dirichlet(13 × [**0.29**, 0.25, 0.17, 0.11, **0.18**]) — *was [0.28, …, 0.19]* | **Front-loaded a shade further.** The week's reporting interruptions were single-day province-level outages, not a queue: Ituri's alert table was blank for 8 October and the national stream was back at 3,149 alerts with 97.1% verification on 9 October; there is no laboratory queue to drain. About 18% of the batch mass is still left beyond +4 for the zones with no working upward flow (Pawa, Boma Mangbetu, Sud-Ubangi, South Kivu). |
| `H_deaths` | Dirichlet(12 × [**0.20**, 0.22, **0.19**, 0.13, **0.26**]) — *was [0.22, 0.22, 0.18, 0.13, 0.25]* | **Shifted slightly later, the opposite direction to cases.** Retrospective death **attribution** is intrinsically slower than case confirmation, and this week the death side acquired a **persistent** rather than one-day backlog: North Kivu carried 51 / 37 / 48 bodies over on three consecutive days; Bas-Uélé's community-death reporting is "weak and late" on three days and its continuity-of-care pillar transmitted nothing on 9 and 10 October. |
| `r` (occurrence tilt) | N(**−0.002**, 0.022) per day ≈ **−1.4%/week** — *was +0.008* | **Sign flips back, magnitude near zero.** The 7-day-equivalent is −12.3% cases / −1.8% deaths on W40, but W40 is a contaminated base (no SitRep for data day 2026-10-03, so its Sat+Sun carried 161 cases = 80.5/day against a Mon–Fri mean of 65.2/day). A log-linear fit through the last four weekly report-date totals (475, 383, 487, 427.2) gives **−0.0078/week = −0.0011/day**. −0.002/day is the honest reading of a series oscillating ±15% week on week; ±2 sd spans −27% to +34% per week. A negative tilt puts slightly more cohort mass on the earlier days of the week, which have more delay available, so it marginally *lowers* `unreported_this_week` — the sensitivity shows the effect is nil to three decimals. |

### 5.5 Calibration

**(a) Against the NEJM onset→specimen anchor (carried from the previous vintage).** The model's
implied **living-channel onset → specimen** median is **4.40 d**, against NEJM's point median of
**4.8 d** and its 95% CrI of **3.5–7.8 d** — inside the interval and below the point, which is the
intended direction given that the NEJM sample also contains post-mortem confirmations. Pooling both
case channels (where the post-mortem "specimen" is the post-mortem swab) gives **7.05 d**, still
inside the NEJM upper bound of 7.8 d (`_diagnostics.json`, `nejm_calibration`).

**(b) New this vintage — against the only direct onset→REPORT measurement for this outbreak.**
Under the laboratory identity (§3.2) the quantity Ebengo *et al.* measure — onset → **first result**
— is exactly what the model's case marginal estimates. Their estimate is Gamma(5.335, rate 0.620):
mean **8.61 d**, median **8.07 d**, sd 3.73 d.

| | model (this vintage) | Ebengo *et al.* (early phase) |
|---|---|---|
| median | **7.96 d** | **8.07 d** |
| mean | 10.33 d | 8.61 d |
| F(3.5 d) | 0.173 | 0.049 |
| F(5.5 d) | 0.332 | 0.208 |
| F(7.5 d) | 0.471 | 0.435 |
| F(10.5 d) | 0.637 | 0.732 |
| F(14.5 d) | 0.784 | 0.928 |

**The medians agree to 0.11 d.** The model is faster in the body and fatter in the tail. Both
differences are defensible and both are deliberate: faster in the body because today the result day
is the report day and laboratory capacity is tenfold demand, against an early phase in which only
34% of results returned within 7 days of sampling; fatter in the tail because the outbreak now spans
64 health zones in seven provinces with documented zero-flow zones, against the three zones of the
anchor window. It is nonetheless a **shape risk**, and §9's `ebengo_shape` scenario prices it: if the
early-phase gamma shape held exactly today, `unreported_this_week` for cases would be **0.952**
instead of 0.894, with a much thinner tail (`still_+4` 0.019 instead of 0.049).

**Resulting marginal routine delay CDFs** (draw-averaged, `_diagnostics.json`):

| series | median | mean | F(0.5 d) | F(1.5) | F(2.5) | F(3.5) | F(5.5) | F(7.5) | F(10.5) | F(14.5) | F(21.5) | F(28.5) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **DRC cases** | **7.96 d** | **10.33 d** | 0.001 | 0.030 | 0.094 | 0.173 | 0.332 | 0.471 | 0.637 | 0.784 | 0.910 | 0.960 |
| **DRC deaths** | **1.73 d** | **3.21 d** | 0.149 | 0.454 | 0.619 | 0.724 | 0.843 | 0.903 | 0.948 | 0.973 | 0.990 | 0.995 |

*Consistency with the DRC-EVD literature.* The case mean of **10.3 d** sits just below
Akhmetzhanov's **11.6 d (11.3–11.9)** for North Kivu 2018–19 and Tariq's mature-phase **1.7 weeks
(≈11.9 d)**, above this outbreak's own early-phase **8.6 d**, and well above the epiforecasts **~4 d**
prior. The death marginal is far shorter (median 1.73 d) because about a third of the week's deaths
occur inside a treatment centre and are published the same day — but it is **0.03 d slower** than a
week ago despite `w_cte` rising, because the burial queue lengthened the community channel.

---

## 6. Results

### 6.1 Cumulative reported share of the week-41 cohort, `p_k` (medians)

| series | p_0 | p_+1 | p_+2 | p_+3 | p_+4 |
|---|---|---|---|---|---|
| DRC cases | **0.106** | 0.538 | 0.792 | 0.902 | 0.951 |
| DRC deaths | **0.428** | 0.815 | 0.894 | 0.936 | 0.960 |

### 6.2 The conditional weekly delay PMF (this *is* the delay distribution)

| series | lag 0 | +1 | +2 | +3 | +4 | >+4 |
|---|---|---|---|---|---|---|
| **DRC cases** | **0.106** | 0.429 | 0.251 | 0.108 | 0.047 | **0.049** |
| **DRC deaths** | **0.428** | 0.381 | 0.074 | 0.036 | 0.020 | **0.040** |

Read: of the week-41 cases that will ever be confirmed, about **11%** are in that week's own
reports, **43%** arrive in the first following week, and about **5%** take longer than four weeks.
Deaths report on time **4.0× more often** (43%) because intra-treatment-centre deaths enter the same
day's table and community post-mortem confirmations follow within a couple of days — but their small
residual tail is the harder one, because it is retrospective **attribution** rather than laboratory
confirmation, and this week it is also a **physical queue of bodies**. A lag-0 case completeness of
0.11 sits near the low end of the NobBS case studies (~4% for dengue in Puerto Rico; >80% for US
ILI) — appropriate for a system whose onset-to-publication median is about eight days against a
six-day observation window.

### 6.3 Deliverable fractions — medians and 90% intervals (full 10%…90% bands in the CSV)

**Cases**

| quantity | horizon | week ending | median | 90% interval |
|---|---|---|---|---|
| `unreported_this_week` | 0 | 2026-10-11 | **0.894** | 0.822 – 0.946 |
| `late_report_fraction` | +1 | 2026-10-18 | 0.429 | 0.351 – 0.502 |
| `late_report_fraction` | +2 | 2026-10-25 | 0.251 | 0.192 – 0.309 |
| `late_report_fraction` | +3 | 2026-11-01 | 0.108 | 0.070 – 0.154 |
| `late_report_fraction` | +4 | 2026-11-08 | 0.047 | 0.025 – 0.081 |
| `still_unreported_fraction` | +1 | 2026-10-18 | 0.462 | 0.341 – 0.584 |
| `still_unreported_fraction` | +2 | 2026-10-25 | 0.208 | 0.131 – 0.305 |
| `still_unreported_fraction` | +3 | 2026-11-01 | 0.098 | 0.052 – 0.167 |
| `still_unreported_fraction` | **+4** | 2026-11-08 | **0.049** | 0.021 – 0.098 |

**Deaths**

| quantity | horizon | week ending | median | 90% interval |
|---|---|---|---|---|
| `unreported_this_week` | 0 | 2026-10-11 | **0.572** | 0.457 – 0.686 |
| `late_report_fraction` | +1 | 2026-10-18 | 0.381 | 0.309 – 0.453 |
| `late_report_fraction` | +2 | 2026-10-25 | 0.074 | 0.033 – 0.135 |
| `late_report_fraction` | +3 | 2026-11-01 | 0.036 | 0.012 – 0.090 |
| `late_report_fraction` | +4 | 2026-11-08 | 0.020 | 0.005 – 0.064 |
| `still_unreported_fraction` | +1 | 2026-10-18 | 0.185 | 0.091 – 0.312 |
| `still_unreported_fraction` | +2 | 2026-10-25 | 0.105 | 0.044 – 0.209 |
| `still_unreported_fraction` | +3 | 2026-11-01 | 0.064 | 0.023 – 0.145 |
| `still_unreported_fraction` | **+4** | 2026-11-08 | **0.040** | 0.012 – 0.104 |

**Coherence.** The identities hold **exactly on every draw** (asserted in `_model.py` at
`atol=1e-9`). The published numbers are **marginal quantiles**, and quantiles do not add, so the
medians satisfy them only approximately: cases 0.429 + 0.251 + 0.108 + 0.047 + 0.049 = 0.884 against
`unreported_this_week` 0.894 (residual **+0.010**); deaths 0.381 + 0.074 + 0.036 + 0.020 + 0.040 =
0.551 against 0.572 (residual **+0.021**). The self-check prints every residual; the largest is
**0.021** (0.024 a week ago). At **every** quantile level `still_unreported` is non-increasing in *k*
and no larger than `unreported_this_week`, which is automatic because those inequalities hold draw by
draw.

**Speed of backfill.** Four weeks recover **0.894 − 0.049 = 0.845** of the cohort's cases — **95%**
of everything the delay will ever return — and **0.572 − 0.040 = 0.532** of the deaths, **93%**. For
cases the half-life of the missing mass is a little over a week: 0.894 → 0.462 at +1 → 0.208 at +2.
For deaths almost all of the recovery happens in the **first** following week: 0.572 → 0.185.

---

## 7. Implied late counts (context only — the deliverable is fractions)

From `_implied_counts.py`. The volume *announced* in a reporting week draws on several occurrence
weeks, so with a weekly cohort `C` growing at log rate `ρ` per week and the §6.2 PMF `f_j`
(the >+4 mass placed at 5.5 weeks), `announced_W = C_W · Σ_j f_j e^{−ρ j}`, hence
`C_W = announced_W / S`. The deflator is very sensitive to `ρ`, so three values are shown;
**the CSV fractions do not depend on `ρ` at all.**

| | cases | deaths |
|---|---|---|
| announced Mon–Sat (observed) | 375 | 188 |
| 7-day-equivalent announced volume | 427.2 | 220.0 |

| ρ (per week) | | cohort | on time | +1 | +2 | +3 | +4 | after +4 |
|---|---|---|---|---|---|---|---|---|
| **−0.014 (model's own tilt — central)** | cases | **421** | 45 | 181 | 106 | 46 | 20 | 21 |
| | deaths | **222** | 95 | 85 | 16 | 8 | 4 | 9 |
| −0.131 / −0.018 (report-date growth) | cases | 339 | 36 | 145 | 85 | 37 | 16 | 17 |
| | deaths | 221 | 95 | 84 | 16 | 8 | 4 | 9 |
| 0 (flat) | cases | 432 | 46 | 185 | 108 | 47 | 20 | 21 |
| | deaths | 225 | 96 | 86 | 17 | 8 | 4 | 9 |

On the central row, **about 181 + 106 + 46 + 20 = 352 cases and 85 + 16 + 8 + 4 = 113 deaths** of the
week-41 cohort are expected to arrive as late reports over the four weeks to 2026-11-08, with about
21 cases and 9 deaths arriving later still.

A useful sanity check: of the 220 deaths in the 7-day-equivalent announced volume, the model says
about **95 (43%)** are deaths that occurred in that same week — which is what a ~1.7-day median
death-reporting delay against a six-day observation window implies. A second: the **10.9** confirmed
community deaths estimated to be sitting in the burial queue at the cut (§3.6) are about **10%** of
the 113 late deaths the model expects over +1…+4, and the queue typically clears within a day or two
— consistent with the model putting **75%** of the deaths' late mass at +1.

---

## 8. Comparison with the 2026-10-06 vintage, and what changed

### 8.1 What the series has since revealed — three ex-post tests, two of them failures worth acting on

The deliverable itself **cannot** be scored: the repository publishes no occurrence-date table, so
the week-40 cohort's realised backfill is unobservable now and will remain so (§4.1). Three things
*are* now observable.

**1. The cut convention — the previous vintage's largest lever broke against it.**
The 2026-10-06 note set `cut_0` to the *assumed* publication, on Sun 2026-10-04, of the SitRep for
data day Sat 2026-10-03, reasoning from a 1-day publication lag observed on twelve consecutive
SitReps. A week later **the corpus still holds no SitRep N°142 and no data day 2026-10-03**, the
processed CSV still has no row for that date, and `report_history` jumps from `2026-10-03 INSP
2026-10-01_n141_INSP_report.pdf` straight to `2026-10-05 INSP 2026-10-04_INSP_report.pdf`. On the
evidence now available, nothing was published inside week 40 after the N°141 release, so that
vintage's true cut_0 was offset **4**, not 5. Its own `cut0_4` sensitivity row is therefore the
better retrospective estimate of its own headline:

| | published 2026-10-06 | its `cut0_4` row (retrospectively the right cut) |
|---|---|---|
| cases `unreported_this_week` | 0.908 | **0.944** |
| deaths `unreported_this_week` | 0.573 | **0.675** |

i.e. the previous vintage **understated** `unreported_this_week` by roughly **3.6 points for cases
and 10 points for deaths**, exactly in the direction its §11.1 warned about.

**What I changed.** This vintage does not infer cut_0 from the lag rule alone. It pins cut_0 to a
publication **that is in the corpus** — N°149, data day Sat 2026-10-10, `date_report` Sun 2026-10-11
— whose data day **is the anchor**, and the model refuses to run otherwise
(`assert con["cut0_data_day_is_anchor"]`). The residual risk is now one-sided and small: a 0-day lag
has never occurred in 20 consecutive SitReps, so `cut0_6` (cases 0.844 / deaths 0.467) is remote;
`cut0_4` (0.935 / 0.673) corresponds only to the 10-10 SitRep having slipped to Monday, which
`report_history` says it did not.

**2. The partial-week completion step missed on cases, for the same reason.**
The 2026-10-06 note projected W40 at **448.6 cases / 222.3 deaths** from a Mon–Fri total of 326/156.
The realised week was **487 / 224** — errors of **−7.9%** and **−0.8%** (against −0.8% / +3.0% the
week before). The case miss is the missing 10-03 SitRep again: W40's Sat+Sun carried 161 cases
(80.5/day) against a Mon–Fri mean of 65.2/day, so the realised Mon–Fri share was 0.6694, at the very
bottom of the six-week window the note used (0.6684–0.7762).

**What I changed.** The completion step now uses **Mon–Sat** shares with a single unobserved day, so
the same error can be at most about a sixth as large; and it is used only for the §7 context counts
and the occurrence tilt, never for the CSV fractions.

**3. The ascertainment signal reversed for the third week running.**
W39 improving → W40 contracting → W41 improving (§3.4). The 2026-10-06 note's own lesson —
"a single week's throughput/positivity signature is too noisy to justify a large move in `q` in
either direction" — is confirmed and strengthened. **What I changed:** `q` moves back down by
**half** the size of last week's move (cases −0.015 against last week's +0.040; deaths −0.010
against +0.020), and `w_cte`, which was whipsawed by single-week anchoring (set to 0.312 on W40's
0.3105, then W41 came in at 0.3617), is now set between the cohort and the three-week pooled value
with a **wider** prior.

### 8.2 Architecture check

Running this vintage's model with **every** judgement call reset to its 2026-10-06 value
(`_sensitivity.py`, scenario `ALL_as_prev`, 120,000 draws) returns cases `unreported_this_week`
**0.907** and `still_+4` **0.053**, deaths **0.573** and **0.039**, against that vintage's published
**0.908 / 0.053** and **0.573 / 0.039**. Reproduced to Monte-Carlo noise. The machine is unchanged,
so the entire movement in this week's numbers is attributable to the named parameter updates below
and not to a code change.

### 8.3 Side by side, and what moved

| | lag 0 | +1 | +2 | +3 | +4 | >+4 | ⇒ `unreported_this_week` | ⇒ `still_+4` |
|---|---|---|---|---|---|---|---|---|
| cases, 2026-10-06 | 0.093 | 0.423 | 0.261 | 0.111 | 0.048 | 0.053 | 0.908 | 0.053 |
| **cases, this vintage** | **0.106** | 0.429 | 0.251 | 0.108 | 0.047 | **0.049** | **0.894** | **0.049** |
| deaths, 2026-10-06 | 0.428 | 0.390 | 0.068 | 0.033 | 0.019 | 0.039 | 0.573 | 0.039 |
| **deaths, this vintage** | **0.428** | 0.381 | 0.074 | 0.036 | 0.020 | **0.040** | **0.572** | **0.040** |

**What I changed, and why** (isolated effects from `_sensitivity.json`; each row is base minus the
scenario that puts that parameter back at its 2026-10-06 value):

1. **The cut is now evidentially pinned** rather than inferred (§8.1). No effect on the number this
   week — cut_0 is 5 in both vintages — but it removes the lever that broke last week.
2. **`q` lowered** — cases 0.150 → **0.135**, deaths 0.175 → **0.165** — on the reversed
   ascertainment signature and the non-recurrence of the alert backlog, at half last week's step
   size. Effect in isolation (`q_as_prev`): cases 0.894 ← 0.896, deaths 0.572 ← 0.577; `still_+4`
   0.049 ← 0.052 and 0.040 ← 0.042.
3. **`w_cte` raised** 0.312 → **0.350** and its prior widened (conc 25 → 22), on the intra-CTE share
   of deaths rebounding from 31.1% (W40) to 36.2% (W41). Effect in isolation (`w_cte_as_prev`):
   deaths 0.572 ← 0.583 — i.e. the raise **lowered** the death headline by 0.011.
4. **`death_to_pm_result` raised** U(1.5, 3.6) → U(1.8, 4.1), sdlog U(0.65,1.05) → U(0.68,1.08), on
   the **measured** North Kivu burial queue (48 bodies at the cut, Little's law 0.95 d; swab-weighted
   national queue 0.47 d against ~0.05 d a week ago). Effect in isolation (`pm_delay_as_prev`):
   deaths 0.572 ← 0.548 — i.e. the raise **lifted** the death headline by 0.024, almost exactly
   cancelling (3). **This is why the deaths headline barely moved while both of its main inputs
   moved materially**, and it is the most important thing to know about this week's death number.
5. **The regime factor returned to neutral and narrowed** — `exp(N(0.00, 0.150))` clipped
   [0.68, 1.50] against `exp(N(0.02, 0.155))` — on the reversed operational signature and on the
   arrival of a direct onset→report anchor for this outbreak. Effect in isolation
   (`regime_as_prev`): cases 0.894 ← 0.897, deaths 0.572 ← 0.576.
6. **The onset→specimen anchor lowered** ln 4.6 → ln **4.4**, splitting the difference between NEJM's
   median 4.8 d and Ebengo's implied 3.54 d. Effect in isolation (`onset_specimen_as_prev`):
   cases 0.894 ← 0.899.
7. **`case_specimen_to_count` shortened** U(0.6, 1.9) → U(0.55, 1.80), because the verification
   collapse that justified the old upper bound did not recur and throughput rose.
8. **`w_pm` lowered** 0.325 → **0.322** on the post-mortem share of confirmations falling back from
   34.0% to 32.0%.
9. **The occurrence tilt flipped sign again**, +0.008 → **−0.002** per day, on the report-date
   series giving back W40's rebound. Effect in isolation (`flat_growth`): nil to three decimals, as
   expected for a seven-day reweighting.
10. **`H_cases` front-loaded a shade, `H_deaths` pushed later**, the first because the week's
    interruptions were single-day, the second because the burial queue is persistent.
11. **A citation was corrected.** The "North Kivu 2018–2020, mean reporting delay 11.6 d" anchor of
    the previous note is **Akhmetzhanov AR et al., Epidemics 2019;27:123–131** and covers 2018–19;
    re-verified 2026-10-13. The value is unchanged; only the attribution was wrong.
12. **A new calibration was added** (§5.5b) against the only direct onset→report measurement for
    this outbreak, with its shape risk priced as a scenario rather than absorbed silently.

---

## 9. Sensitivity (`_sensitivity.json`, 120,000 draws per scenario)

Medians of `unreported_this_week` / `still_+4`:

| scenario | cases | deaths |
|---|---|---|
| **base** | **0.894 / 0.049** | **0.572 / 0.040** |
| `cut0_6` — a 0-day publication lag (never observed) | 0.844 / 0.046 | 0.467 / 0.039 |
| `cut0_4` — the 10-10 SitRep slips to Monday | 0.935 / 0.053 | 0.673 / 0.040 |
| `fast_cases` — onset→specimen anchor 25% lower | 0.863 / 0.042 | — |
| `slow_cases` — onset→specimen anchor 25% higher | 0.916 / 0.059 | — |
| `no_batch` — harmonisation channel off (q = 0) | 0.877 / 0.030 | 0.485 / 0.002 |
| `big_batch` — harmonisation channel doubled | 0.911 / 0.067 | 0.658 / 0.080 |
| `flat_growth` — no occurrence tilt | 0.894 / 0.049 | 0.573 / 0.040 |
| `w_cte_as_prev` — intra-CTE share back at 0.312 | 0.894 / 0.050 | 0.583 / 0.040 |
| `q_as_prev` — q back at 0.150 / 0.175 | 0.896 / 0.052 | 0.577 / 0.042 |
| `pm_delay_as_prev` — death→swab delay back at U(1.5, 3.6) | 0.894 / 0.046 | 0.548 / 0.038 |
| `regime_as_prev` — regime back at exp(N(0.02, 0.155)) | 0.897 / 0.051 | 0.576 / 0.040 |
| `onset_specimen_as_prev` — anchor back at 4.6 d | 0.899 / 0.051 | 0.572 / 0.040 |
| `ALL_as_prev` — every parameter at its 2026-10-06 value | 0.907 / 0.053 | 0.573 / 0.039 |
| **`ebengo_shape`** — case routine delay replaced by Gamma(5.335, 0.620) | **0.952 / 0.019** | — |

The **cut convention** is still the largest lever (−5.0 / +4.1 points for cases, −10.5 / +10.1 for
deaths), but unlike a week ago both ends are now remote: `report_history` records the N°149
publication on Sun 2026-10-11, and a 0-day lag has never occurred. The **delay shape**
(`ebengo_shape`) is the second largest and is **new information this vintage**: taking this
outbreak's own early-phase onset→report gamma literally would raise the case headline to 0.952 and
cut `still_+4` to 0.019 — i.e. more missing now, but recovered faster. The **harmonisation channel**
matters much more for deaths than for cases: switching it off drives the death `still_+4` essentially
to zero, which is the clearest statement that the death tail at +2…+4 is *attribution and a burial
queue*, not laboratory confirmation. The occurrence tilt is irrelevant to three decimals.

---

## 10. Self-check

`/usr/bin/python3.13 -I reasoning/code/2026-10-13_future-underreporting-full_check.py` →
**375 checks, PASSED (0 failures)**.

- header matches exactly
  `forecast_date,anchor_date,current_week_ending,country,metric,quantity,horizon,horizon_week_ending,lo90,lo80,lo70,lo60,lo50,lo40,lo30,lo20,lo10,median,hi10,hi20,hi30,hi40,hi50,hi60,hi70,hi80,hi90`
- **18 rows**, 9 per metric (1 + 4 + 4); exactly the required set of (metric, quantity, horizon)
  keys, no duplicates
- `forecast_date` 2026-10-13, `anchor_date` **2026-10-10** (recomputed from the processed CSV as the
  last date carrying either cumulative series, and checked ≤ `forecast_date`),
  `current_week_ending` **2026-10-11** (recomputed as the latest Sunday on or before
  `forecast_date`, and checked to be a Sunday), `country` = DRC on every row
- anchor values recomputed independently from `DRC_numerical_data_daily.csv`: **8,978 / 4,336**
- `horizon` = `0` only for `unreported_this_week` and `+1`…`+4` otherwise; `horizon_week_ending` =
  `current_week_ending + 7k` on every row (2026-10-11, 10-18, 10-25, 11-01, 11-08)
- every value in **[0, 1]** and written to **3 decimal places**
- ordering `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90` on all 18 rows
- coherence identities hold **exactly on every Monte-Carlo draw** (asserted in the model at
  `atol=1e-9`) and within **0.021** on the medians; the check prints each residual
- `still_unreported` non-increasing in *k* and ≤ `unreported_this_week` at **all 19** quantile levels
  for both metrics
- frame reconciles with the in-repo series: the narrative reconstruction of 2026-10-04 → 2026-10-10
  closes exactly on both days the CSV reports; the laboratory identity holds **6 of 6** cohort days;
  the death split closes 6 of 6; no backlog-dump exceedance; cut_0's data day is the anchor and its
  SitRep is in the corpus
- every current-outbreak figure traces to `data/processed/DRC_numerical_data_daily.csv`,
  `data/processed/DRC_numerical_data_daily_metadata.json`,
  `data/spread-summaries/spread_summary.json`, `data/context-summaries/context_summary.json`,
  `data/npi-summaries/npi_summary.json` or `data/pharma-summaries/pharma_summary.json`; every web
  input carries a URL and an access date in §1.2

---

## 11. Main uncertainties, ranked

1. **The delay shape, not just its level** (§5.5b, §9). The model's median matches this outbreak's
   own direct onset→report measurement to 0.11 d, but its body is faster and its tail fatter than
   that gamma. Taken literally the gamma would put `unreported_this_week` for cases at **0.952**
   rather than 0.894. Both readings are defensible; the gap is the honest width of the case headline
   and is why the 90% band runs 0.822–0.946.
2. **The cut convention** (§2.3, §8.1, §9): ±4–5 points for cases and ±10 for deaths. It is far
   better evidenced than a week ago — cut_0's SitRep is in the corpus and its data day is the anchor
   — but it remains the largest single arithmetic lever, and last week it is what went wrong.
3. **The delay PMF is constructed, not fitted** (§4.1). It is now consistent with **two**
   individual-level anchors for this outbreak (§5.5) and sits inside the DRC-EVD literature range,
   but it cannot be validated against realised backfill from this repository, now or later.
4. **Deaths' central estimate rests on two offsetting moves** (§8.3, items 3 and 4). `w_cte` rose
   (faster) and the burial-queue delay rose (slower), and they cancelled to within 0.001. If either
   reverses next week without the other, the deaths headline will move by 0.01–0.03 — so the
   stability of 0.573 → 0.572 is a coincidence, not a confirmation.
5. **Whether the burial queue is a transient or a new regime.** North Kivu went from ~100% same-day
   swabbing (30 Sep, 2 Oct) to carrying 37–51 bodies over on three consecutive days. If it persists
   or grows, both `death_to_pm_result` and `H_deaths` are still too fast; if it clears, this week's
   death headline is ~0.02 too high.
6. **Flat incidence vs an ascertainment ceiling** (§3.4, §4.4). §3.5 rules out a discrete dump and
   §3.4 gives an improving-ascertainment signature, but how much of W41's −12% on cases is a real
   fall in occurrences is not settled. If less of it is, `q` is understated and the +2…+4 late mass
   with it.
7. **The next harmonisation batch.** One dump of the 26-July size would move the +1…+4 mass sharply;
   `big_batch` bounds it at about +0.018 for cases and +0.040 for deaths on `still_+4`.
8. **The epicentre's blank alert days.** Ituri, with ~74% of cumulative cases, transmitted no alert
   data for 8 and 10 October. The laboratory identity held on both days, so case confirmation did
   not interrupt — but the alert channel feeds the *suspect* pipeline that generates next week's
   specimens, so a repeat would lengthen the delay for the **following** cohort rather than this one.
9. **Sub-national heterogeneity is averaged away** (§4.7). The IDM model's PCR-access split (0.60
   served vs 0.29 unserved zones) is a direct measure of how wrong a single national delay is for
   Pawa or Mandima; the national series does not support stratifying it.
10. **A data-quality note that does not affect this forecast.** The processed CSV has no row for
    2026-10-03 and blank cumulative columns for 2026-10-07 and 2026-10-08. The first sits in the
    previous week and is covered by the cumulative difference and by WHO's independent 487/224; the
    second two are reconstructed from the SitRep narrative and close exactly against the CSV on
    2026-10-09 and 2026-10-10 (§2.2). The `national_suspected_cases_in_isolation` column remains
    mis-parsed on 2026-09-23/24/25; the confirmed-case and confirmed-death columns used here are
    unaffected.
