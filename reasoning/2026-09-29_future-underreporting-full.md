# Reporting-delay / backfill nowcast — most recent reporting week
## 2026 Bundibugyo virus disease outbreak, Democratic Republic of the Congo

| | |
|---|---|
| **forecast_date** | **2026-09-29** (Tuesday) |
| **information cutoff** | 2026-09-29T01:00Z |
| **current_week_ending** | **2026-09-27** (Sunday) — ISO week **2026-W39**, Mon 2026-09-21 → Sun 2026-09-27 |
| **anchor_date** | **2026-09-26** — INSP SitRep **N°135**, cumulative **8,067** confirmed cases / **3,901** confirmed deaths |
| **country** | DRC only |
| **output** | `forecasts/future_underreporting/2026-09-29_full.csv` — 18 rows (2 metrics × (1 + 4 + 4)) |

> **What this is.** For the cohort of DRC cases whose **symptom onset** (and deaths whose **date of
> death**) falls inside ISO week 39 **and that will eventually be reported as confirmed**, this note
> estimates the fraction **not** yet in the national totals published by the end of that week
> (`unreported_this_week`, horizon 0), the **incremental** fraction arriving as late reports in each
> of the next four reporting weeks (`late_report_fraction`, +1…+4), and the **cumulative** fraction
> still missing at the end of each of those weeks (`still_unreported_fraction`).
>
> **Denominator.** Every fraction is of the **eventually-reported** week-39 cohort. Occurrences that
> are **never** reported are excluded here; they are the subject of the separate permanent
> under-reporting task (`forecasts/underreporting/`). So `still_unreported_fraction` at **+4** is the
> share of *recoverable* reports still in flight after four weeks — **very late reports, not
> never-reported ones** — and must **not** be added to, or read as, a permanent undercount.
> **This differs from the 2026-09-22 vintage**, whose fractions were of TRUE occurrences and were
> multiplied by an imported ascertainment ceiling `alpha`; §8 restates that vintage on the present
> denominator so the two can be compared.
>
> **What this is not.** Not a four-week count forecast. The counts in §7 are context only.

---

## 1. Sources

### 1.1 In-repo — every current-outbreak figure in this note traces to one of these

| File | What was used | Coverage used |
|---|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | national cumulative confirmed cases / deaths by INSP SitRep **data day**; all weekly and daily increments in §3 | 2026-05-14 → **2026-09-26** (8,067 / 3,901) |
| `data/processed/DRC_numerical_data_daily_metadata.json` | provenance of the anchor row: `insp_fallback` for 2026-09-26 = SitRep **N°135**, `https://insp.cd/sitrep-n135-mve-bdbv-26-09-2026/`; 49 recorded GitHub-vs-parser conflicts, none in the cohort week | — |
| `data/spread-summaries/spread_summary.json` | per-SitRep **national** daily line: new confirmations, community post-mortem deaths, intra-treatment-centre deaths (SitReps N°123–N°135, data days 2026-09-14 → 2026-09-26); country record DRC `active`, last confirmed case 2026-09-26; latest `date_report` **2026-09-27** (= data day 09-26) | INSP to **2026-09-26** |
| `data/context-summaries/context_summary.json` | 32 `surveillance_data_quality` records: daily national samples analysed and positives, contact-follow-up completeness, pillar-reporting completeness, post-mortem swab coverage, WHO onset→death interval, laboratory-network size; plus `security_access`, `community_behavior`, `funding_resources` for the cohort week | INSP to **2026-09-26**, AfroWHO to 2026-09-20, AfricaCDC to 2026-09-21 |
| `data/npi-summaries/npi_summary.json`, `data/pharma-summaries/pharma_summary.json` | screened for backlog / turnaround / retrospective language; the only backlog episodes found are North Kivu, 2–14 June 2026 (cleared) — no cohort-week signal | to 2026-09-26 |
| `data/web_research/flexible_summary.json` | pooled onset→death estimate 9.3 d (95% CI 8.5–10.1); WHO IHR EC "3–4× larger than surveillance"; the epiforecasts live nowcast; the Nyman open-source nowcast (publication lag); Pathoplexus submission-lag note | to 2026-09-29 |
| `data/web_research/{acceptance,effectiveness,other_findings}_summary.json`, `screened_sources.json`, `flexible_screened_sources.json` | screened; no additional cohort-week reporting-delay signal beyond §3 | to 2026-09-29 |
| `data/raw/bdbv2026_mobility_data/` + `data/processed/README_bdbv2026_mobility_data.md` | manifest `checked_at` **2026-07-27T00:18Z**; newest component is the Flowminder April-2026 relocation table (HDX resources updated 2026-07-01); IOM DTM weekly ends 2025-12-22; short-trip snapshots end 2026-06-08 | — |
| `forecasts/future_underreporting/2026-09-22_full.csv`, `reasoning/2026-09-22_future-underreporting-full.md` | the previous vintage, used as a **prior and as an ex-post test** (§8), not copied | — |

**Mobility note.** The mobility mirror carries **no cohort-week reporting signal**: it has been
unchanged since `checked_at` 2026-07-27 and its most recent component predates week 39 by five
months. Its only bearing here is structural — the corridors it maps (Ituri mining zones; the seven
DRC→Uganda points of entry) are the same peripheral, insecure areas where INSP reports the weakest
upward data flow, which is a qualitative argument for a fat right tail, not a quantitative input.

### 1.2 Web — methods, delay anchors and forecast context (no current-outbreak counts taken from here)

- **NEJM correspondence, *Clinical Characteristics of Patients Infected with Bundibugyo Virus, DRC
  2026*** — <https://www.nejm.org/doi/full/10.1056/NEJMc2608070> (accessed 2026-09-29). **The single
  individual-level delay measurement available for this outbreak**: among **129** patients who
  tested positive and had both dates recorded, the delay from **symptom onset to sample collection**
  had **median 4.8 d (95% CrI 3.5–7.8)** and **mean 7.4 d (5.3–13.5)**, which the authors attribute
  to early shortfalls in diagnostic capacity, delays in care-seeking, or both. *Only this
  population-level surveillance-delay statistic was taken from this source; no clinical or
  laboratory-procedure content was read, extracted or used.*
- **Tariq A, Roosa K, Mizumoto K, Chowell G.** *Assessing reporting delays and the effective
  reproduction number: the Ebola epidemic in DRC, May 2018–January 2019.* Epidemics 2019;26:128–133.
  <https://doi.org/10.1016/j.epidem.2019.01.003> (accessed 2026-09-29). DRC-EVD-specific **upper**
  anchor: mean onset→report delay fell from 17.4 weeks at outbreak onset to **3.3 weeks (≈23 d)** by
  September 2018 as surveillance matured.
- **North Kivu 2018–2020 reporting-delay estimate** (via
  <https://www.sciencedirect.com/science/article/pii/S175543651830166X>, accessed 2026-09-29): mean
  reporting delay **11.6 d (95% CI 11.3–11.9)**; onset→isolation for living patients averaged
  **4.1 d** (24 Aug–1 Oct 2019) falling to **3.2 d** (2 Oct–12 Nov 2019). Used as an independent
  plausibility band on the living-case channel.
- **McGough SF, Johansson MA, Lipsitch M, Menzies NA.** *Nowcasting by Bayesian Smoothing.* PLOS
  Comput Biol 2020;16(4):e1007735. <https://doi.org/10.1371/journal.pcbi.1007735> (accessed
  2026-09-29). Source of the **occurrence intensity × delay PMF** decomposition; its case studies
  bracket delay-0 completeness from ~4% (dengue, Puerto Rico) to >80% (US ILI).
- **Höhle M, an der Heiden M.** *Bayesian nowcasting during the STEC O104:H4 outbreak.* Biometrics
  2014;70(4):993–1002. <https://doi.org/10.1111/biom.12194> (accessed 2026-09-29). Justification for
  treating `p_k` as a **right-truncated delay CDF** rather than an empirical completion ratio.
- **van de Kassteele J, Eilers PHC, Wallinga J.** *Nowcasting … constrained P-spline smoothing.*
  Epidemiology 2019;30(5):737–745. <https://doi.org/10.1097/EDE.0000000000001050> (accessed
  2026-09-29). Source of the **unimodal-in-delay / near-zero-at-a-maximum-delay** shape constraints,
  satisfied by construction by the lognormal components.
- **Tariq A, Yan P, Bleichrodt A, Chowell G.** *Nowcast-It.* Viruses 2025;17(12):1598.
  <https://doi.org/10.3390/v17121598> (accessed 2026-09-29). Reverse-time-hazard estimator for
  right-truncated delays, demonstrated on DRC Ebola situation reports — i.e. on this data shape.
- **Park SW, Akhmetzhanov AR, Charniga K, et al.** *Best practices for estimating and reporting
  epidemiological delay distributions.* <https://arxiv.org/pdf/2405.08841> (accessed 2026-09-29).
  Source of the **+0.5-day double-interval-censoring continuity correction**, and of the rule that a
  growth tilt is applied to the occurrence-day weights only, never jointly with the truncation
  correction.
- **epiforecasts, *BVDOutbreakSize*** — <https://epiforecasts.io/BVDOutbreakSize/stable/> (fetched
  2026-09-29; page reflects data to 2026-09-16). Live joint Bayesian renewal nowcast for this
  outbreak that states it models "time-varying ascertainment and reporting delays" but publishes no
  numerical delay distribution on the public page, so it could not be used as a quantitative anchor.
- **Nyman R.** *Nowcasting outbreak case and death counts from open-source reporting …* medRxiv
  2026-09-08, <https://www.medrxiv.org/content/10.64898/2026.09.05.26362336v1.full> (in-repo summary;
  accessed 2026-09-29). Estimates that **the compiled official figure becomes public a median of two
  days after its data date**, a cross-check on the publication-lag convention of §2.3.
- **WHO Disease Outbreak News 2026-DON616**,
  <https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON616> (fetched 2026-09-29).
  Used only as an external **cross-check** on the in-repo series (5,794 confirmed cases / 2,786
  deaths as of 26 Aug 2026 — identical to the 2026-08-26 row of
  `DRC_numerical_data_daily.csv`) and for the phrase "periodic data backlog reconciliation".

**No remembered or invented delay distribution is used.** Every delay parameter in §5 is either
computed from an in-repo file or pinned to one of the citations above; each is a named entry in
`PARAMS` in the model script, carrying its own justification string.

### 1.3 Scripts written for this vintage

| Path | Role |
|---|---|
| `reasoning/code/2026-09-29_future-underreporting-full_frame.py` | builds the frame from the in-repo sources only; parses the per-SitRep national death split and the daily national samples/positives; runs the laboratory-identity check |
| `reasoning/code/2026-09-29_future-underreporting-full_frame.json` | its output — every observed number quoted below |
| `reasoning/code/2026-09-29_future-underreporting-full_model.py` | 400,000-draw Monte-Carlo nowcast; writes the CSV and the diagnostics; every judgement call is a named, documented entry in `PARAMS` |
| `reasoning/code/2026-09-29_future-underreporting-full_diagnostics.json` | `p_k`, the conditional weekly delay PMF, marginal delay CDFs, the NEJM calibration check, and the full parameter dictionary with justifications |
| `reasoning/code/2026-09-29_future-underreporting-full_implied_counts.py` / `.json` | implied late case/death counts (§7, context only) |
| `reasoning/code/2026-09-29_future-underreporting-full_sensitivity.py` / `.json` | eight scenario re-runs (§9) |
| `reasoning/code/2026-09-29_future-underreporting-full_check.py` | self-check (§10) |

Reproduce with:
`python3 reasoning/code/2026-09-29_future-underreporting-full_frame.py && python3 reasoning/code/2026-09-29_future-underreporting-full_model.py && python3 reasoning/code/2026-09-29_future-underreporting-full_implied_counts.py && python3 reasoning/code/2026-09-29_future-underreporting-full_sensitivity.py && python3 reasoning/code/2026-09-29_future-underreporting-full_check.py`

---

## 2. Frame

### 2.1 Country

**DRC only.** `spread_summary.json` country record: status `active`, last confirmed case
**2026-09-26**; SitRep N°135 still shows Ituri 28/36 health zones, North Kivu 16/34, Haut-Uélé 7/13
affected, with Tshopo, Bas-Uélé, South Kivu and Sud Ubangi also reporting. Uganda (outbreak declared
over by MoH 2026-07-28 and by WHO 2026-08-25), France and Germany do not enter this deliverable;
other countries enter only through the separate spillover forecast.

### 2.2 Week and anchor

`current_week_ending` = the latest Sunday on or before `forecast_date` 2026-09-29 = **2026-09-27**
(ISO week 2026-W39, Mon 2026-09-21 → Sun 2026-09-27). `anchor_date` = the latest date on or before
the cutoff on which the DRC series reports either cumulative confirmed cases or deaths =
**2026-09-26**, anchors **8,067 / 3,901**. Both in-repo sources agree at that date: the last row of
`DRC_numerical_data_daily.csv`, the `insp_fallback` block of the metadata (SitRep N°135), and the
narrative national line in `spread_summary.json` all give 8,067 / 3,901. The anchor is **one day
short** of `current_week_ending`, which is exactly the right-truncation this note prices.

### 2.3 Cut convention

INSP publishes the SitRep for data day *D* on *D+1*: the corpus's newest `report_history` entry is
`date_report` **2026-09-27** carrying `2026-09-26_INSP_report.pdf`, and the same D / D+1 pairing
holds for every day 2026-09-18 → 2026-09-26. So the last SitRep **published inside** week 39 is the
one for data day **Saturday 2026-09-26** — SitRep N°135 — and

```
cut_k = 5 + 7k  days after Monday 2026-09-21
cut_0 =  5  ->  data day Sat 2026-09-26, published Sun 2026-09-27 = current_week_ending
cut_1 = 12  ->  data day Sat 2026-10-03, published Sun 2026-10-04
cut_2 = 19  ->  data day Sat 2026-10-10, published Sun 2026-10-11
cut_3 = 26  ->  data day Sat 2026-10-17, published Sun 2026-10-18
cut_4 = 33  ->  data day Sat 2026-10-24, published Sun 2026-10-25
```

so `p_k` is exactly "everything published up to and including `horizon_week_ending`", and
`horizon_week_ending` at +k equals `current_week_ending + 7k` = 2026-10-04 / 10-11 / 10-18 / 10-25,
matching the pipeline's horizon dates. Unlike the 2026-09-22 vintage, **the cut_0 data day is the
anchor row itself** — nothing here is projected forward to reach it.

Two caveats are carried into §9 rather than resolved. (a) The corpus, assembled at
2026-09-29T01:00Z, contains **no SitRep for data day 2026-09-27**, although a strict D+1 rule would
have published one on 2026-09-28; either INSP skipped the Sunday data day or the publication lag is
longer at weekends. (b) Nyman (2026) puts the median lag from data date to public availability at
**two** days rather than one. Both point the same way — if anything cut_0 is *generous*, so
`unreported_this_week` is if anything understated. The cut convention is the single largest
convention-level lever (§9).

### 2.4 Horizons

| horizon | horizon_week_ending | meaning |
|---|---|---|
| 0 | 2026-09-27 | already in the national totals published inside the cohort week |
| +1 | 2026-10-04 | late reports arriving in week 40 |
| +2 | 2026-10-11 | late reports arriving in week 41 |
| +3 | 2026-10-18 | late reports arriving in week 42 |
| +4 | 2026-10-25 | late reports arriving in week 43 |

---

## 3. Evidence

### 3.1 Daily reconstruction of the cohort week (SitReps N°129–N°135)

All rows are reproduced by `_frame.py` from `DRC_numerical_data_daily.csv` (increments) and
`spread_summary.json` (splits); `lab_*` from `context_summary.json`.

| data day | SitRep | new cases | community PM deaths | intra-CTE deaths | new deaths | samples analysed | positives |
|---|---|---|---|---|---|---|---|
| 2026-09-20 *(W38 Sun)* | 129 | 61 | 22 | 11 | 33 | 365* | 61 |
| 2026-09-21 | 130 | 40 | 14 | 13 | 27 | 383* | 40 |
| 2026-09-22 | 131 | 47 | 13 | 7 | 20 | n/p | — |
| 2026-09-23 | 132 | 70 | 11 | 9 | 20 | 453 | 70 |
| 2026-09-24 | 133 | 56 | 23 | 11 | 34 | 446 | 56 |
| 2026-09-25 | 134 | 43 | 10 | 9 | 19 | 474 | 43 |
| 2026-09-26 | 135 | 78 | 34 | 15 | 49 | 422 | 78 |
| **cut_0 total (Mon–Sat)** | | **334** | **105** | **64** | **169** | | |

\* sum of the published provincial denominators; the provinces reported as "all negative" without a
denominator are not all captured, so these two are lower bounds (the true 19–21 Sep figures are ~292,
~395, ~384).

Reconciliation: 334 = 8,067 − 7,733; 169 = 3,901 − 3,732; 105 + 64 = 169. Every SitRep "new
confirmed cases nationally" equals the corresponding daily increment of the processed series on all
thirteen days 2026-09-14 → 2026-09-26.

### 3.2 A structural finding: the case series is a **laboratory-result-date** series

On **every one of the seven** cohort-period data days for which INSP publishes both numbers, the
daily rise in national cumulative confirmed cases **equals** the number of samples testing positive
that same day (`_frame.py`, `lab_identity_check`, 7/7):

| data day | 09-19 | 09-20 | 09-21 | 09-23 | 09-24 | 09-25 | 09-26 |
|---|---|---|---|---|---|---|---|
| new confirmed cases (series) | 58 | 61 | 40 | 70 | 56 | 43 | 78 |
| positives that day (INSP) | 58 | 61 | 40 | 70 | 56 | 43 | 78 |

This matters a great deal for the delay model:

1. There is **no national aggregation lag** between a positive result and its appearance in the
   cumulative total. The whole occurrence-to-report delay sits **upstream** of the result:
   onset → care-seeking (or death) → specimen → analysis.
2. The published series **never revises backwards** — it is monotone non-decreasing throughout, and
   no past data day is restated in place. A reporting triangle `n_{t,d}` therefore **cannot** be
   formed from the repository (§5.1).
3. Deaths enter by two channels only, and the arithmetic closes exactly every day: community deaths
   confirmed by post-mortem swab (reported on the **result** day) **+** deaths inside a treatment
   centre (reported as "confirmed deaths **of the day**"). There is no third, slower channel inside
   the routine series.

### 3.3 Magnitude of right-truncation

Only Sunday 2026-09-27 lies outside cut_0. Over the six full weeks W33–W38 the Sunday share of the
week was, from the processed series,

- cases 0.1187, 0.1243, 0.1143, 0.1399, 0.1014, 0.1284 → **mean 0.12120**
- deaths 0.1444, 0.1258, 0.1444, 0.1848, 0.1232, 0.1486 → **mean 0.14523**

so the **7-day-equivalent announced volume** of week 39 is

```
cases  334 / (1 - 0.12120) = 380.1
deaths 169 / (1 - 0.14523) = 197.7
```

against W38 actuals of **475 / 222**: **−20.0%** and **−10.9%**. Like-for-like Mon–Sat, 334 vs 414
cases (**−19.3%**) and 169 vs 189 deaths (**−10.6%**).

*Ex-post calibration of this step.* The 2026-09-22 vintage projected W38 at **470.3 cases / 220.9
deaths** from a 6-day total of 414 / 189; the realised week was **475 / 222** — errors of **−1.0%**
and **−0.5%**. The Sunday-share completion is therefore accurate to about one percent, and the same
method is reused here with the Sunday shares re-estimated on the window now ending at W38.

### 3.4 Is the fall real incidence, or contracting ascertainment? — the signal **reversed** this week

The 2026-09-22 vintage argued that a material part of W38's fall was contracting ascertainment
(testing throughput falling while positivity rose, INSP explicitly citing "a fall in reporting
completeness in several health zones" on 19 Sep, two provinces transmitting no alert data). **Inside
the cohort week that signature reverses.**

| | 13 Sep | 19 Sep | 20 Sep | 21 Sep | 23 Sep | 24 Sep | 25 Sep | 26 Sep |
|---|---|---|---|---|---|---|---|---|
| national samples analysed | ~387 | ~292 | ~395 | ~384 | **453** | **446** | **474** | **422** |
| national positivity | — | — | — | — | **15.5%** | **12.6%** | **9.1%** | **18.5%** |
| Ituri positivity | 20.9% | 25.2% | 29.3% | 11.0% | 12.1% | 17.3% | 9.8% | 26.9% |
| Ituri samples | 211 | 151 | 116 | 172 | 257 | 202 | 315 | 212 |

Throughput is **up by roughly a quarter**: a mean of about **436** samples/day over the cohort-week
days with a published denominator (21, 23, 24, 25, 26 Sep), against ~292 and ~395 on 19–20 Sep and
~387 on 13 Sep. Ituri's positivity roughly **halved** over the same days. More testing with a lower positive fraction is the signature of **improving**
ascertainment alongside a genuine fall in incidence, not of contraction. Consequently this vintage
**does not** raise the harmonisation share `q` for a contraction the way the previous one did — it
lowers it for cases (0.145 → 0.110) and marginally for deaths (0.165 → 0.155).

Counter-signals persist, and they are what keeps the right tail fat rather than what drives the
central estimate — all INSP, inside the cohort week:

- "weak entry of alerts in the DHIS2 Tracker in Ituri" and "late handling of alerts by North Kivu's
  alert cells" on **24, 25 and 26 September**;
- North Kivu's community-alert notification at 50.4% / 47.6% / 42.0% of expected on 22–24 Sep,
  81.1% on 25 Sep, then **collapsing to 20.6% (134 of 650) on 26 September**;
- Ituri's community-engagement reporting covering only **9–10 of its 28 health zones (32–36%)** all
  week; on **25 September** "only three of Haut-Uélé's seven health zones transmit their reports
  regularly"; Haut-Uélé, Bas-Uélé, South Kivu and Sud Ubangi absent from the 26 Sep point-of-entry
  table;
- contact follow-up 84.5% (21 Sep) → **78.3% (22 Sep)**, INSP stating that no province followed up
  all of its contacts;
- the Avakubi point of control **closed for insecurity** on 23–26 September.

### 3.5 No backlog dump inside the cohort week

Daily increments 2026-08-01 → 2026-09-26: cases mean **77.1**, sd **16.9** (mean + 2sd = 111.0);
deaths mean **40.1**, sd **10.5** (mean + 2sd = 61.1). Week 39's largest daily increments are
**78 cases** and **49 deaths** (both 26 Sep) — comfortably below threshold. The last true
reconciliation dump was **2026-07-22 (+369 cases in one day)**, nine weeks ago; WHO attributed the
following week's much smaller proportional rise to "the absence of the large retrospective data
reconciliation that had inflated the previous week's rise". Week 39 therefore contains **no backlog
inflation to net out**, and its deficit relative to a full week is genuine truncation.

The one hard quantification of the batch channel remains WHO's own for the week to **26 July 2026**:
of the **839** additional confirmed cases and **470** additional confirmed deaths reported since
19 July, **272 cases (32.4%)** and **174 deaths (37.0%)** were identified through **retrospective
data reconciliation (batch reporting)**. Those two percentages are the *upper* anchors for `q` and
the reason `q_deaths > q_cases` (§5.4). Since mid-August the visible retrospective additions have
been single items (Tshopo +1 case on 19 Aug; Haut-Uélé +1 on 22 Aug), while WHO DON 2026-DON616
(26 Aug) still describes reconciliation as **periodic**.

### 3.6 Delay-shape evidence

**Fast side.**
- No laboratory queue: WHO for **20 September 2026** reports **26 active laboratories** and a
  combined capacity of **>4,700 samples/day** against an actual ~420–475 samples/day analysed — an
  order of magnitude of headroom. Catch-up is field/lab reconciliation, not a queue drain.
- The result day *is* the report day (§3.2), so there is no aggregation step to wait for.
- **38% of the week's deaths occurred inside a treatment centre** (64/169), and those are published
  as "confirmed deaths of the day" in the same day's SitRep. The intra-CTE share has been **rising**
  (W36 25.0%, W37 32.0%, W38 38.7%, W39 37.9%), which mechanically speeds up death reporting.

**Slow side.**
- Post-mortem ascertainment slips and carries over: Ituri on **22 Sep** left **19 of 104 death
  alerts unswabbed (18.3%)**; on **24 Sep** it worked **72 safe-burial alerts including 11 carried
  over from the previous day**, completing 54 burials (75.0%) and 52 swabs with **9 swab failures**;
  Beni recorded **4 swab failures on 25 Sep** after the Katula cemetery incident, and one further
  failure at Katwa on 26 Sep "because of a strong community resistance".
- Transport is a named constraint for the burial and IPC teams of **Kilo, Nia-Nia, Mandima, Fataki
  and Damas** on 22–24 September, with bodies "consequently left unswabbed for want of inputs and of
  teams".
- Retrospective **death attribution** is the documented weak point: INSP applied provincial death
  corrections at Katwa (+14 deaths) and Butembo (+2) and raised Haut-Uélé from 30 to 34 on 2 Aug,
  and added 11 North Kivu deaths on 27 Jul; the Ituri block of treatment-centre deaths carried as
  "to be allocated" by health zone grew from 130 (18 Aug) to **408 (8 Sep)**. That block is a
  *within-total* allocation problem and does not inflate national backfill, but it is a direct
  indicator that provincial death registers lag.

**Occurrence-vs-report gap, acknowledged by the publishers.** WHO shades the most recent
epidemiological week of its symptom-onset curve as incomplete because of reporting delays; INSP
repeats that its epidemic curve "must be interpreted with caution because of notification delays and
the progressive consolidation of the data", and that its onset curve rests on only **3,066**
confirmed cases with vital status and a date of symptom onset recorded. The publishers themselves
cannot date most confirmed cases by onset — which is why the delay has to be **constructed** (§5.1).

### 3.7 Composition of the cohort week

| quantity | W37 | W38 | W39 (Mon–Sat) |
|---|---|---|---|
| community post-mortem deaths / all deaths | 193/284 = **68.0%** | 136/222 = **61.3%** | 105/169 = **62.1%** |
| intra-CTE deaths / all deaths | 91/284 = **32.0%** | 86/222 = **38.7%** | 64/169 = **37.9%** |
| community PM deaths / new confirmations | 193/572 = **33.7%** | 136/475 = **28.6%** | 105/334 = **31.4%** |

(The W37 row is WHO's weekly split, which reconciles with the daily INSP series summed over the same
week; `_frame.py` recovers only part of W37 from the narrative, so the W37 column is quoted from the
2026-09-22 note's reconciliation rather than recomputed.)

Roughly **three in ten** confirmations are post-mortem — cases that enter the count only after
onset → death → burial alert → swab → result — and roughly **four in ten** deaths are intra-CTE and
enter the same day. These two shares drive the whole difference between the case and death profiles.

---

## 4. What the permitted evidence does **not** let me assess

1. **Realised backfill.** No reporting triangle exists: the report-date series never revises
   backwards (§3.2) and the occurrence-date curve is published only as a shaded figure, never as a
   per-vintage table. The delay PMF is therefore **constructed** from the observed ascertainment
   channels, not **fitted**, and cannot be validated against observed completion. Only the
   Sunday-completion step has an ex-post test (§3.3).
2. **Onset dates.** There is no line list, and the publishers themselves have onset dates for only a
   minority of confirmed cases. The single individual-level anchor (NEJM, 129 patients) is an
   **early-phase** measurement.
3. **True decline vs ascertainment change.** §3.4 argues the cohort week's fall is mostly real, but
   nothing in the permitted evidence settles it; it is carried in `q`, in the occurrence tilt `r`
   and in the regime factor, not resolved.
4. **The next harmonisation batch.** Its size and week are unobservable; the Dirichlet on `H`
   randomises the week, and §9's `big_batch` scenario bounds the size.
5. **Death-of-death dating for bodies found late.** A decomposed or late-discovered body may have an
   uncertain date of death, which both lengthens and blurs the death-delay tail. This is priced
   through the lognormal tail and `q_deaths`, not measured.
6. **Sub-national heterogeneity.** The delay in Mandima (25 confirmations on 26 Sep, **20 of them
   community deaths**) is plainly longer than in Bunia (5 confirmations, all living), but the
   national series does not support a stratified delay; the mixture weights are national.
7. **Mobility.** The mirror is two months stale (§1.1) and contributes nothing quantitative.

---

## 5. Model

### 5.1 Why an analytic single-week nowcast rather than a fitted triangle

NobBS, the chain ladder and the reverse-time-hazard estimator all need `n_{t,d}` = occurrences of
week *t* first reported at delay *d*. **This outbreak publishes no such triangle** (§3.2, §4.1). The
decomposition those methods formalise is therefore applied **analytically** to the single week-39
cohort, with every ingredient pinned to §3 or to §1.2.

### 5.2 Estimator

For each metric and each of **400,000** draws (`_model.py`, seed 20260929):

```
p_k = (1 - q) * E_u[ F_routine(cut_k - u + 0.5) ]  +  q * H_k

unreported_this_week      = 1 - p_0
late_report_fraction_+k   = p_k - p_{k-1}
still_unreported_+k       = 1 - p_k
```

- **`u`** — occurrence day in the cohort week, `0` = Mon 2026-09-21 … `6` = Sun 2026-09-27, weighted
  by `exp(r·u)` and normalised. At cut_0 the days have `5.5, 4.5, 3.5, 2.5, 1.5, 0.5, −0.5` days of
  delay available, so **Sunday's occurrences are structurally unreportable at horizon 0** — about a
  seventh of the cohort before any delay is applied.
- **`+0.5`** — the double-interval-censoring continuity correction (Park/Charniga et al.).
- **`F_routine`** — the occurrence → national-cumulative delay CDF, a two-component lognormal mixture
  whose components are the ascertainment channels **actually observed in week 39** (§3.7). Each
  component is unimodal in delay and effectively zero at a maximum delay, per van de Kassteele et al.
  Each component is itself the **sum of two stages**, approximated as a lognormal by
  **Fenton–Wilkinson moment matching**.
- **`q`, `H_k`** — the discrete national **harmonisation / batch-reconciliation** channel: a share
  `q` of the eventually-reported cohort reaches the national total only through DHIS2 cleaning and
  provincial reconciliation, delivered in weekly lumps `H` (Dirichlet over +1, +2, +3, +4, >+4, with
  `H_0 = 0`). Because `H` sums to one over those five buckets, `p_k → 1`: the denominator is the
  eventually-reported cohort, with **no ascertainment ceiling** (§0).

Because every quantity is formed **per draw**, the coherence identities hold **exactly on every
draw** (asserted in the script) and the published numbers are marginal quantiles of that joint
distribution.

### 5.3 Routine delay distributions

**Cases** — occurrence = symptom onset; event = appearance in the national confirmed total.

| component | weight | stage 1 | stage 2 | justification |
|---|---|---|---|---|
| **living at confirmation** | `1 − w_pm` ≈ 0.695 | onset → specimen, lognormal median drawn ~LN(ln 4.6, 0.19) clipped [3.0, 7.8], sdlog U(0.72, 1.05) | specimen → national count, median U(0.6, 1.9), sdlog U(0.50, 0.95) | Stage 1 anchored on **NEJM: median 4.8 d (95% CrI 3.5–7.8), mean 7.4 d** for 129 positive patients; centred slightly below 4.8 because that sample also contains post-mortem confirmations, modelled separately. Stage 2 is short because the result day **is** the report day (§3.2) and capacity exceeds demand tenfold; its upper bound reflects the named transport constraints at Kilo, Nia-Nia, Mandima, Fataki and Damas. Independent plausibility: North Kivu 2018–19 onset→isolation averaged 3.2–4.1 d. |
| **deceased at confirmation (post-mortem swab)** | `w_pm` ~ Beta(mean **0.305**, conc 30) | onset → death, median U(7.2, 9.6), sdlog U(0.45, 0.75) | death → post-mortem result, median U(1.5, 3.4), sdlog U(0.65, 1.05) | Weight from the observed 105/334 (W39), 136/475 (W38), 193/572 (W37). Onset→death from **WHO: median 8 d** on 1,052 deaths analysed (in-repo, 2 Aug 2026) and the pooled literature estimate **9.3 d (8.5–10.1)**. Death→result from the burial-pillar evidence of §3.6 (alerts largely cleared within the day, 11 of 72 carried over on 24 Sep, samples "received and analysed" the same day). |

**Deaths** — occurrence = date of death; event = appearance in the national death total.

| component | weight | delay | justification |
|---|---|---|---|
| **intra-treatment-centre death** | `w_cte` ~ Beta(mean **0.36**, conc 25) | lognormal median U(0.35, 1.00), sdlog U(0.50, 0.95) | Observed 64/169 (W39), 86/222 (W38), 91/284 (W37) — a rising trend. INSP's SitRep for data day *D* lists the confirmed deaths **of that day**, and the series is indexed by data day, so this is same-day to next-day. The mean is set a little below the two most recent weeks because some intra-CTE deaths are of patients confirmed only at or after death and so inherit the post-mortem step. |
| **community death, post-mortem swab** | `1 − w_cte` | **the same physical channel as the case post-mortem stage 2**, drawn once and shared: median U(1.5, 3.4), sdlog U(0.65, 1.05) | Sharing the draw keeps the two metrics coherent: a week in which bodies are swabbed slowly is a week in which both post-mortem case confirmations and community-death reports are slow. |

**System-wide timeliness regime.** A single multiplicative factor `exp(N(0, 0.14))`, clipped to
[0.70, 1.45], scales **every reporting-side median** (onset→specimen, specimen→result,
death→post-mortem result, intra-CTE death→report) — but **not** the biological onset→death interval.
It prices the two facts that the delay distribution is constructed rather than fitted, and that the
only individual-level anchor is an early-phase measurement whose two successors point in opposite
directions (far more laboratory capacity and rising throughput shorten it; expansion into Haut-Uélé,
Tshopo, Bas-Uélé and Sud Ubangi, where INSP reports weak DHIS2 alert entry and irregular
transmission of reports, lengthens it).

### 5.4 The harmonisation channel and the occurrence tilt

| parameter | value | justification |
|---|---|---|
| `q_cases` | Beta(mean **0.110**, conc 28) | Lowered from the previous vintage's 0.145 on the §3.4 reversal. Upper anchor: WHO's reconciliation week, 272/839 = **32.4%** of added cases — an exceptional, non-recurring dump. |
| `q_deaths` | Beta(mean **0.155**, conc 25) | Higher than cases, because WHO's same reconciliation split 174/470 = **37.0%** for deaths, and because retrospective **death** corrections recur in the INSP record (§3.6). |
| `H_cases` | Dirichlet(14 × [0.26, 0.25, 0.17, 0.12, **0.20**]) over (+1, +2, +3, +4, >+4) | Front-loaded because there is no laboratory queue to drain; a fifth of the batch mass beyond +4 for the zones that transmit irregularly (§3.4). |
| `H_deaths` | Dirichlet(13 × [0.22, 0.23, 0.18, 0.13, **0.24**]) | Slower: retrospective death *attribution* is intrinsically slower than case confirmation. |
| `r` (occurrence tilt) | N(**−0.010**, 0.020) per day ≈ −6.8%/week | Between the report-date declines (W37→W38 −17.0% cases / −21.8% deaths; W38→W39 7-day-equivalent −20.0% / −10.9%) and WHO's milder 21-day comparison to 6 Sep (−5.3% / −9.9%); kept close to flat because the tilt only reweights seven occurrence days, and the sd spans renewed growth. |

### 5.5 Calibration check against the only individual-level anchor

The model's implied **median onset → specimen collection**, pooled over both case channels, is
**6.4 days** (`_diagnostics.json`, `nejm_calibration`). The NEJM 95% credible interval on that median
is **3.5–7.8 days**, so the constructed mixture sits **inside** the only individual-level measurement
available for this outbreak — in its upper half, which is the intended direction now that the
outbreak has spread into provinces with weaker upward data flow than the early Bunia cohort.

**Resulting marginal routine delay CDFs** (medians across draws, `_diagnostics.json`):

| series | median | mean | F(0.5 d) | F(1.5) | F(2.5) | F(3.5) | F(5.5) | F(7.5) | F(10.5) | F(14.5) | F(21.5) | F(28.5) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **DRC cases** | **7.97 d** | **10.12 d** | 0.000 | 0.022 | 0.080 | 0.158 | 0.321 | 0.469 | 0.644 | 0.796 | 0.921 | 0.966 |
| **DRC deaths** | **1.50 d** | **2.53 d** | 0.148 | 0.499 | 0.679 | 0.785 | 0.894 | 0.942 | 0.974 | 0.989 | 0.997 | 0.999 |

*Consistency with the DRC-EVD literature.* The case mean of **10.1 days** sits just below the North
Kivu 2018–2020 estimate of **11.6 d (95% CI 11.3–11.9)** and well below Tariq et al.'s mature-phase
2018 anchor of **3.3 weeks (~23 d)** — the intended direction for a response that publishes a
**daily** national SitRep and runs 26 laboratories where North Kivu 2018 had weekly WHO SitReps and
a handful of laboratories. The lognormal tails are wide enough that draws with a ~20-day mean remain
inside the posterior, which is a large part of why the 90% band on `still_unreported_+4` spans
0.020–0.092 for cases. The death marginal is much shorter (median 1.5 d) because 38% of the week's
deaths occur inside a treatment centre and are published the same day (§3.2, §3.6).

---

## 6. Results

### 6.1 Cumulative reported share of the week-39 cohort, `p_k` (medians)

| series | p_0 | p_+1 | p_+2 | p_+3 | p_+4 |
|---|---|---|---|---|---|
| DRC cases | **0.106** | 0.545 | 0.803 | 0.908 | 0.954 |
| DRC deaths | **0.470** | 0.848 | 0.913 | 0.946 | 0.967 |

### 6.2 The conditional weekly delay PMF (this *is* the delay distribution)

| series | lag 0 | +1 | +2 | +3 | +4 | >+4 |
|---|---|---|---|---|---|---|
| **DRC cases** | **0.106** | 0.436 | 0.255 | 0.104 | 0.044 | **0.046** |
| **DRC deaths** | **0.470** | 0.371 | 0.060 | 0.029 | 0.017 | **0.033** |

Read: of the week-39 cases that will ever be confirmed, only **11%** are in that week's own reports,
**44%** arrive in the first following week, and about **5%** take longer than four weeks. Deaths
report on time **4.4× more often** (47%) because intra-treatment-centre deaths enter the same day's
table and community post-mortem confirmations follow within a couple of days — but their small
residual tail is the harder one, because it is retrospective **attribution** rather than laboratory
confirmation. Lag-0 completeness of 0.11 for cases sits near the low (dengue, ~4%) end of the NobBS
case studies rather than the high (US ILI, >80%) end — appropriate for a system whose
onset-to-publication median is about a week against a six-day observation window.

### 6.3 Deliverable fractions — medians and 90% intervals (full 10%…90% bands in the CSV)

**Cases**

| quantity | horizon | week ending | median | 90% interval |
|---|---|---|---|---|
| `unreported_this_week` | 0 | 2026-09-27 | **0.894** | 0.822 – 0.945 |
| `late_report_fraction` | +1 | 2026-10-04 | 0.436 | 0.359 – 0.509 |
| `late_report_fraction` | +2 | 2026-10-11 | 0.255 | 0.196 – 0.312 |
| `late_report_fraction` | +3 | 2026-10-18 | 0.104 | 0.067 – 0.146 |
| `late_report_fraction` | +4 | 2026-10-25 | 0.044 | 0.023 – 0.075 |
| `still_unreported_fraction` | +1 | 2026-10-04 | 0.455 | 0.334 – 0.576 |
| `still_unreported_fraction` | +2 | 2026-10-11 | 0.197 | 0.122 – 0.290 |
| `still_unreported_fraction` | +3 | 2026-10-18 | 0.092 | 0.047 – 0.157 |
| `still_unreported_fraction` | **+4** | 2026-10-25 | **0.046** | 0.020 – 0.092 |

**Deaths**

| quantity | horizon | week ending | median | 90% interval |
|---|---|---|---|---|
| `unreported_this_week` | 0 | 2026-09-27 | **0.530** | 0.421 – 0.640 |
| `late_report_fraction` | +1 | 2026-10-04 | 0.371 | 0.300 – 0.443 |
| `late_report_fraction` | +2 | 2026-10-11 | 0.060 | 0.025 – 0.117 |
| `late_report_fraction` | +3 | 2026-10-18 | 0.029 | 0.009 – 0.076 |
| `late_report_fraction` | +4 | 2026-10-25 | 0.017 | 0.004 – 0.057 |
| `still_unreported_fraction` | +1 | 2026-10-04 | 0.152 | 0.071 – 0.269 |
| `still_unreported_fraction` | +2 | 2026-10-11 | 0.087 | 0.035 – 0.180 |
| `still_unreported_fraction` | +3 | 2026-10-18 | 0.054 | 0.019 – 0.126 |
| `still_unreported_fraction` | **+4** | 2026-10-25 | **0.033** | 0.009 – 0.089 |

**Coherence.** The identities hold **exactly on every draw** (asserted in `_model.py`). The published
numbers are **marginal quantiles**, and quantiles do not add, so the medians satisfy them only
approximately: cases 0.436 + 0.255 + 0.104 + 0.044 + 0.046 = 0.885 against `unreported_this_week`
0.894 (residual **+0.009**); deaths 0.371 + 0.060 + 0.029 + 0.017 + 0.033 = 0.510 against 0.530
(residual **+0.020**). The self-check prints every residual; the largest is 0.020. At **every**
quantile level `still_unreported` is non-increasing in *k* and no larger than `unreported_this_week`,
which is automatic because those inequalities hold draw by draw.

**Speed of backfill.** Four weeks recover **0.894 − 0.046 = 0.848** of the cohort's cases — **95%**
of everything the delay will ever return — and **0.530 − 0.033 = 0.497** of the deaths, **94%**.
For cases the half-life of the missing mass is a little over a week: 0.894 → 0.455 at +1 → 0.197 at
+2. For deaths almost all of the recovery happens in the **first** following week: 0.530 → 0.152.

---

## 7. Implied late counts (context only — the deliverable is fractions)

From `_implied_counts.py`. The eventually-reported cohort is obtained by deconvolving the
7-day-equivalent announced volume with the §6.2 delay PMF under a constant weekly growth rate
(`announced_W = C_W · Σ_j f_j e^{−ρ j}`), with the >+4 mass placed at 5.5 weeks.

| | cases | deaths |
|---|---|---|
| announced Mon–Sat (observed) | 334 | 169 |
| 7-day-equivalent announced volume | 380.1 | 197.7 |
| weekly log-growth used, ρ (report-date) | −0.223 | −0.116 |
| deconvolution deflator | 1.530 | 1.115 |
| **implied eventually-reported week-39 cohort** | **248** | **177** |
| of the cohort, reported **by 2026-09-27** | 27 | 85 |
| late at +1 / +2 / +3 / +4 | 109 / 64 / 26 / 11 | 67 / 11 / 5 / 3 |
| **recoverable over +1…+4** | **210** | **86** |
| arriving after +4 | 12 | 6 |

The deflator is very sensitive to the assumed weekly growth. Using the model's own central
occurrence tilt instead (ρ = −0.07/week) gives cohorts of **336 cases** and **186 deaths**, with
36 / 89 reported on time and 284 / 90 recoverable over +1…+4. **The CSV fractions are unaffected** —
only these context counts move. A useful sanity check: of the 169 deaths announced Mon–Sat, the model
says about 85 (50%) are deaths that occurred in that same week, which is what a ~1.7-day median
death-reporting delay against a six-day window implies.

---

## 8. Comparison with the previous vintage, and what changed

`forecasts/future_underreporting/2026-09-22_full.csv` used a **different denominator** (fractions of
TRUE occurrences, multiplied by an imported ascertainment ceiling `alpha`: DRC cases 0.420, deaths
0.631) and a **different header** (median, lo50, hi50, lo90, hi90) and included Uganda. Per the
runtime contract I follow the current definition. To compare like with like, the previous note's own
**conditional** weekly delay PMF (its §5.2 — the same object as §6.2 here) is restated on this
vintage's denominator:

| | lag 0 | +1 | +2 | +3 | +4 | >+4 | ⇒ `unreported_this_week` | ⇒ `still_+4` |
|---|---|---|---|---|---|---|---|---|
| cases, 2026-09-22 vintage | 0.110 | 0.422 | 0.228 | 0.103 | 0.052 | 0.087 | 0.890 | 0.087 |
| **cases, this vintage** | **0.106** | 0.436 | 0.255 | 0.104 | 0.044 | **0.046** | **0.894** | **0.046** |
| deaths, 2026-09-22 vintage | 0.272 | 0.401 | 0.134 | 0.068 | 0.039 | 0.087 | 0.728 | 0.087 |
| **deaths, this vintage** | **0.470** | 0.371 | 0.060 | 0.029 | 0.017 | **0.033** | **0.530** | **0.033** |

**How the earlier cohort has since filled in, as far as the data show.** The repository does not
publish an occurrence-date table, so the week-38 cohort's realised backfill **cannot be observed**
(§4.1). What *is* observable is the truncation-completion step, and it verified well: the
2026-09-22 vintage projected W38 at 470.3 cases / 220.9 deaths from a 6-day total; realised 475 /
222 (−1.0% / −0.5%). Its cut-convention assumption (INSP D+1, cut_0 = the Saturday data day) is also
confirmed by the corpus (§2.3).

**What I changed, and why.**

1. **Denominator** — the task definition now excludes never-reported occurrences, so `alpha` is
   **not** applied. `still_+4` is now purely recoverable delay, and must not be added to a permanent
   undercount. This is the single biggest numerical difference in the CSV.
2. **Cases: essentially confirmed** (0.890 → 0.894 on a like-for-like basis), but now anchored on an
   external individual-level measurement (NEJM onset→specimen median 4.8 d) rather than on
   constructed component medians, and with the **>+4 tail roughly halved** (0.087 → 0.046) because
   the ascertainment signal improved inside the cohort week (§3.4) and no dump occurred (§3.5).
3. **Deaths: materially faster** (0.728 → 0.530). This is the consequence of the §3.2 identity check,
   which was not done in the previous vintage: the daily series is a **result-date / same-day**
   series, community post-mortem deaths enter on the result day and intra-treatment-centre deaths on
   the day of death, and the two channels exhaust the death total exactly every day. The previous
   vintage's marginal death delay (median 3.75 d, mean 9.26 d) was built as if there were a further
   national aggregation step; there is not.
4. **`q` lowered** for cases (0.145 → 0.110) and marginally for deaths (0.165 → 0.155), because the
   contraction argument that justified raising it a week ago reversed (§3.4).
5. **Wider intervals.** The 90% band on the case headline widens from 0.062 to 0.123, and on deaths
   from 0.128 to 0.219, through an explicit **regime factor** (§5.3). The previous bands were too
   tight for a delay distribution that is constructed rather than fitted.

---

## 9. Sensitivity (`_sensitivity.json`)

Medians of `unreported_this_week` / `still_+4`:

| scenario | cases | deaths |
|---|---|---|
| **base** | **0.894 / 0.046** | **0.530 / 0.033** |
| `cut0_6` — Sunday 09-27 data day also counted | 0.843 / 0.043 | 0.420 / 0.033 |
| `cut0_4` — only the Friday 09-25 data day counted | 0.935 / 0.049 | 0.637 / 0.033 |
| `fast_cases` — onset→specimen anchor 25% lower | 0.864 / 0.038 | — |
| `slow_cases` — onset→specimen anchor 25% higher | 0.916 / 0.057 | — |
| `no_batch` — harmonisation channel off (q = 0) | 0.880 / 0.028 | 0.442 / 0.001 |
| `big_batch` — harmonisation channel doubled | 0.907 / 0.063 | 0.617 / 0.068 |
| `flat_growth` — no occurrence tilt | 0.896 / 0.046 | 0.535 / 0.033 |

The **cut convention** is by far the largest lever (±5 points for cases, ±11 for deaths), which is
why §2.3 pins it to the corpus's own publication record and flags the two ways it could be
*generous*. The harmonisation channel is the second lever, and it matters much more for deaths than
for cases. The occurrence tilt is almost irrelevant, as expected for a seven-day reweighting.

---

## 10. Self-check

`python3 reasoning/code/2026-09-29_future-underreporting-full_check.py` → **PASSED**.

- header exactly
  `forecast_date,anchor_date,current_week_ending,country,metric,quantity,horizon,horizon_week_ending,lo90,lo80,lo70,lo60,lo50,lo40,lo30,lo20,lo10,median,hi10,hi20,hi30,hi40,hi50,hi60,hi70,hi80,hi90`
- **18 rows**, 9 per metric (1 + 4 + 4); `country` = DRC on every row; `horizon` = `0` only for
  `unreported_this_week` and `+1`…`+4` otherwise; `horizon_week_ending` = `current_week_ending + 7k`
  on every row; no duplicate (metric, quantity, horizon)
- every value in **[0, 1]** and written to **3 decimal places**
- ordering `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90` on all 18 rows
- coherence identities hold **exactly on every Monte-Carlo draw** (asserted in the model) and within
  **0.020** on the medians (residuals printed by the check: cases +0.009, deaths +0.020)
- `still_unreported` non-increasing in *k* and ≤ `unreported_this_week` at **every** quantile level
- frame reconciles with the in-repo series: `anchor_date` 2026-09-26, anchor 8,067 / 3,901,
  `current_week_ending` 2026-09-27, horizon week endings 2026-10-04 … 2026-10-25, and the
  laboratory-identity check holds on 7 of 7 available days
- every current-outbreak figure traces to `data/processed/DRC_numerical_data_daily.csv`,
  `data/processed/DRC_numerical_data_daily_metadata.json`,
  `data/spread-summaries/spread_summary.json` or `data/context-summaries/context_summary.json`;
  every web input carries a URL and an access date in §1.2.

## 11. Main uncertainties, ranked

1. **The cut convention** (§2.3, §9): ±5 points for cases and ±11 for deaths. Both known deviations
   (no SitRep for data day 09-27 in a corpus assembled 2026-09-29T01:00Z; Nyman's median two-day
   publication lag) point towards `unreported_this_week` being, if anything, **understated**.
2. **The delay PMF is constructed, not fitted** (§4.1). It is consistent with the one individual-level
   anchor (§5.5) and with the DRC-EVD literature, but it cannot be validated against realised
   backfill, now or later, from this repository.
3. **Deaths' central estimate rests on the §3.2 identity.** Seven exact matches out of seven is
   strong, but it is seven days of one series; if some intra-treatment-centre deaths are in fact
   entered a day or two after the death, the death headline rises towards the previous vintage's.
4. **Truncation vs true decline** (§3.4). The reversal of the throughput/positivity signature is the
   main reason `q` was lowered; if the cohort week's fall is instead partly contraction after all,
   the late fractions at +2…+4 are understated.
5. **The next harmonisation batch.** One dump of the 26-July size would move the +1…+4 late mass
   sharply; `big_batch` (§9) bounds it at about +0.02 for cases and +0.09 for deaths on `still_+4`.
6. **Testing scale-up cuts both ways.** Rising throughput accelerates catch-up (front-loading `H`),
   but active case-finding and re-sampling also **surface older occurrences**, lengthening the
   apparent delay of the cohorts reached back into. The net effect on one recent week is modest but
   signed ambiguously.
7. **Sub-national heterogeneity is averaged away** (§4.6). Mandima's 26 September burst (25
   confirmations, 20 of them community deaths) is a slow-delay slice inside a national mixture.
8. **A data-quality artefact worth flagging, though it does not affect this forecast.** In
   `DRC_numerical_data_daily.csv` the column `national_suspected_cases_in_isolation` takes the values
   453 / 446 / 474 on 2026-09-23 / 24 / 25 — **exactly** the national *samples analysed* on those
   days — against 885 on 2026-09-22. The parser appears to have picked up the laboratory indicator
   rather than the isolation indicator on those three rows. The confirmed-case and confirmed-death
   columns used here are unaffected and reconcile with the SitRep narrative on every day of the
   cohort week.
