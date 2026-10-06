# Reporting-delay / backfill nowcast — most recent reporting week
## 2026 Bundibugyo virus disease outbreak, Democratic Republic of the Congo

| | |
|---|---|
| **forecast_date** | **2026-10-06** (Tuesday) |
| **information cutoff** | 2026-10-06T00:00:00Z |
| **current_week_ending** | **2026-10-04** (Sunday) — ISO week **2026-W40**, Mon 2026-09-28 → Sun 2026-10-04 |
| **anchor_date** | **2026-10-02** — INSP SitRep **N°141**, cumulative **8,442** confirmed cases / **4,080** confirmed deaths |
| **country** | DRC only |
| **output** | `forecasts/future_underreporting/2026-10-06_full.csv` — 18 rows (2 metrics × (1 + 4 + 4)) |

> **What this is.** For the cohort of DRC cases whose **symptom onset** (and deaths whose **date of
> death**) falls inside ISO week 40 **and that will eventually be reported as confirmed**, this note
> estimates the fraction **not** yet in the national totals published by the end of that week
> (`unreported_this_week`, horizon 0), the **incremental** fraction arriving as late reports in each
> of the next four reporting weeks (`late_report_fraction`, +1…+4), and the **cumulative** fraction
> still missing at the end of each of those weeks (`still_unreported_fraction`).
>
> **Denominator.** Every fraction is of the **eventually-reported** week-40 cohort. Occurrences that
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
| `data/processed/DRC_numerical_data_daily.csv` | national cumulative confirmed cases / deaths by INSP SitRep **data day**; every daily and weekly increment in §3 | 2026-05-14 → **2026-10-02** (8,442 / 4,080) |
| `data/processed/DRC_numerical_data_daily_metadata.json` | provenance of the cohort-week rows. Every day 2026-09-27 → 2026-10-02 appears in `github_parser_conflicts` with `preferred_source: "github"` and `resolution: "github_retained"`; the retained values (8,116/3,924 … 8,442/4,080) are exactly the SitRep narrative totals, the discarded parser values being daily increments or sample counts. `insp_fallback` records SitRep **N°141**, post `https://insp.cd/sitrep-n141-mve-bdbv-01-10-2026/`, PDF `SitRep_MVEBDB_141_02_10_2026.pdf` | — |
| `data/spread-summaries/spread_summary.json` | per-SitRep **national** daily line (N°136–N°141, data days 2026-09-27 → 2026-10-02): new confirmations, community post-mortem deaths, intra-treatment-centre deaths, stated cumulative totals, samples analysed and positives; `report_history` (publication lag); country record DRC `active`, last confirmed case **2026-10-02** | INSP to **2026-10-02** |
| `data/context-summaries/context_summary.json` | 34 `surveillance_data_quality` records: national alert volume / verification / validation / investigation, national positivity and samples analysed, contact-follow-up completeness, point-of-entry and pillar reporting completeness, province-level reporting outages; plus `health_system`, `security_access`, `community_behavior` for the cohort week; and the WHO anchors (onset→death median 8 d on 1,052 deaths; the 26 July reconciliation split; the 26 active laboratories / >4,700 samples per day capacity) | INSP to **2026-10-02**, WHO/AfricaCDC to 2026-10-01 |
| `data/npi-summaries/npi_summary.json` | Ituri and North Kivu safe-burial alerts, burials carried out, bodies swabbed, bodies carried over from the previous day and bodies not swabbed, for every cohort-week day | to 2026-10-02 |
| `data/pharma-summaries/pharma_summary.json` | screened for backlog / turnaround / retrospective language; no cohort-week reporting-delay signal | to 2026-10-02 |
| `data/web_research/flexible_summary.json` | pooled onset→death 9.3 d (95% CI 8.5–10.1); the Nyman open-source nowcast (publication lag); the EID 2007-Uganda BDBV reanalysis; ACLED conflict counts | to 2026-09-29 |
| `data/web_research/{acceptance,effectiveness,other_findings}_summary.json`, `screened_sources.json`, `flexible_screened_sources.json` | screened. **These five files were last refreshed on 2026-09-29** (`date_accessed` maxima), so they carry no cohort-week signal; the web citations of §1.2 were therefore fetched directly | to 2026-09-29 |
| `data/raw/bdbv2026_mobility_data/` + `data/processed/README_bdbv2026_mobility_data.md` | manifest `checked_at` **2026-07-27T00:18:32Z**, unchanged; newest component predates the cohort week by ten weeks | — |
| `forecasts/future_underreporting/2026-09-29_full.csv`, `reasoning/2026-09-29_future-underreporting-full.md` | the previous vintage, used as a **prior** and as an **ex-post test** (§8), not copied. No `prior_forecasts/` mount was present; the in-repo copies were used | — |

**Mobility note.** The mirror carries **no cohort-week reporting signal** and contributes nothing
quantitative here. Its only bearing is structural: the corridors it maps (Ituri mining zones, the
DRC→Uganda points of entry) are the same peripheral, insecure areas where INSP reports the weakest
upward data flow — a qualitative argument for a fat right tail, not a model input.

### 1.2 Web — methods, delay anchors and forecast context (no current-outbreak counts taken from here)

- **NEJM correspondence, *Clinical Characteristics of Patients Infected with Bundibugyo Virus, DRC
  2026*** — <https://www.nejm.org/doi/full/10.1056/NEJMc2608070> (verified 2026-10-06; the full text
  now returns HTTP 403, and the statistic below was re-verified from the indexed abstract text).
  **The only individual-level delay measurement available for this outbreak**: among **129** patients
  who tested positive and had both dates recorded, the delay from **symptom onset to sample
  collection** had **mean 7.4 d (95% CrI 5.3–13.5)** and **median 4.8 d (95% CrI 3.5–7.8)**. *Only
  this population-level surveillance-delay statistic was taken; no clinical or laboratory-procedure
  content was read, extracted or used.*
- **Tariq A, Roosa K, Mizumoto K, Chowell G.** *Assessing reporting delays and the effective
  reproduction number: the Ebola epidemic in DRC, May 2018–January 2019.* Epidemics 2019;26:128–133.
  <https://doi.org/10.1016/j.epidem.2019.01.003> (verified 2026-10-06). DRC-EVD anchor: the mean
  reporting delay fell **81.1%** from **17.4 weeks (95% CI 13–24.1)** in May 2018 to **3.3 weeks
  (2.7–4.2)** by September 2018, and stood at **1.7 weeks (95% CI 1.6–1.9) ≈ 11.9 d** over the last
  four epidemic weeks of the series.
- **North Kivu 2018–2020 reporting-delay estimate** (same journal family; accessed 2026-10-06): mean
  reporting delay **11.6 d (95% CI 11.3–11.9)**. Independent agreement with Tariq's mature-phase
  value, and the main plausibility band on the case channel.
- **epiforecasts, *BVDOutbreakSize*** — <https://epiforecasts.io/BVDOutbreakSize/v1/analysis> and
  <https://epiforecasts.io/BVDOutbreakSize/stable/> (fetched 2026-10-06; stable page "Data as of:
  27 September 2026", analysis page data as of 6 September 2026, last updated 9 September 2026). A
  live joint Bayesian renewal model for **this** outbreak. It draws its **onset-to-report delay from
  a reanalysis of the 2012 Isiro BDBV line list, as a Gamma with "priors centred on the reanalysis
  posterior (implied mean about 4 d)"**, and jointly estimates time-varying ascertainment
  (logit-scale hyperprior centred near a 75% reporting fraction). **This is a materially faster
  anchor than Tariq / North Kivu** and is the main reason this vintage widens the regime factor and
  opens its lower clip (§5.3).
- **WHO Disease Outbreak News 2026-DON618** —
  <https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON618> (published 2026-09-25,
  data as of 2026-09-23; fetched 2026-10-06). Used only as an external cross-check: 7,890 confirmed
  cases / 3,799 deaths as of 23 September, **identical to the 2026-09-23 row of
  `DRC_numerical_data_daily.csv`**. No DON or WHO situation report was published between 2026-09-26
  and the cutoff (WHO outbreak page fetched 2026-10-06), so there is no WHO weekly epidemic curve
  covering the cohort week.
- **Kayiwa J, et al.** *Early Action Review of Detection, Notification, and Response Timeliness
  during Cross-Border Bundibugyo Virus Disease Outbreak, Uganda, 2026.* Emerg Infect Dis
  2026;32(10):1543–1550. <https://doi.org/10.3201/eid3210.261411> (fetched 2026-10-06). 7-1-7
  intervals for **Uganda** on 20 cases: detection 6 d, notification <1 d, response completion 2 d.
  Outbreak-level, not case-level, and for the other country — recorded as context, **not used as a
  parameter**.
- **MMWR Notes from the Field**, Kabasele D, et al., DRC, August 2026. MMWR 2026;75:554–556,
  <https://www.cdc.gov/mmwr/volumes/75/wr/mm7535e1.htm> (published 2026-09-10; fetched 2026-10-06).
  Gives no onset-to-notification interval; confirms **alerts investigated within 24 h at 83%**
  against a >90% target (5 Aug 2026) and **59% of confirmed deaths occurring outside a treatment
  unit** (21 Aug 2026). Used as corroboration of §3.7, not as a parameter.
- **actualite.cd**, *RDC-Ebola: le bilan dépasse les 4 000 morts, selon l'INSP*, 2026-10-02,
  <https://actualite.cd/2026/10/02/rdc-ebola-le-bilan-depasse-les-4-000-morts-selon-linstitut-national-de-sante-publique>
  (fetched 2026-10-06). The publisher's own statement that its figures "**restent évolutives et
  peuvent être ajustées après consolidation, validation et harmonisation des informations rapportées
  par les provinces et les équipes de la riposte**". It carries the **2026-09-30** data-day totals
  (8,300 / 4,018) on **2 October** — an external confirmation of the two-day public lag.
- **beto.cd**, *Ebola en RDC : 1 792 cas confirmés et 625 décès au 8 juillet*, published 2026-07-09,
  <https://beto.cd/ebola-rdc-bilan-1792-cas-625-deces-8-juillet/> (fetched 2026-10-06): "**Les
  données, précise l'INSP, ont été réactualisées après nettoyage et harmonisation de la base
  DHIS2.**" The direct description of the harmonisation channel `q`.
- **Nyman R.** *Nowcasting outbreak case and death counts from open-source reporting …* medRxiv,
  posted 2026-09-08 (in-repo summary, `flexible_summary.json`). Estimates that **the compiled
  official figure becomes public a median of two days after its data date** — the cross-check on the
  cut convention of §2.3.
- **Method references.** McGough SF, Johansson MA, Lipsitch M, Menzies NA, *Nowcasting by Bayesian
  Smoothing*, PLOS Comput Biol 2020;16(4):e1007735,
  <https://doi.org/10.1371/journal.pcbi.1007735> (occurrence-intensity × delay-PMF decomposition;
  delay-0 completeness across its case studies runs from ~4% to >80%). Höhle M, an der Heiden M,
  *Bayesian nowcasting during the STEC O104:H4 outbreak*, Biometrics 2014;70(4):993–1002,
  <https://doi.org/10.1111/biom.12194> (treating `p_k` as a right-truncated delay CDF rather than an
  empirical completion ratio). van de Kassteele J, Eilers PHC, Wallinga J, *Nowcasting … constrained
  P-spline smoothing*, Epidemiology 2019;30(5):737–745,
  <https://doi.org/10.1097/EDE.0000000000001050> (unimodal-in-delay, near-zero-at-a-maximum-delay
  shape constraints — satisfied by construction by the lognormal components). Park SW,
  Akhmetzhanov AR, Charniga K, et al., *Best practices for estimating and reporting epidemiological
  delay distributions*, <https://arxiv.org/pdf/2405.08841> (the +0.5-day double-interval-censoring
  continuity correction; and the rule that the growth tilt is applied to the occurrence-day weights
  only). All accessed 2026-10-06 or earlier in this pipeline.

**No remembered or invented delay distribution is used.** Every delay parameter in §5 is either
computed from an in-repo file or pinned to a citation above, and each is a named entry of `PARAMS`
in the model script carrying its own justification string.

### 1.3 Scripts written for this vintage

| Path | Role |
|---|---|
| `reasoning/code/2026-10-06_future-underreporting-full_frame.py` | builds the frame from the in-repo sources only; parses the per-SitRep national daily split, national samples/positives, Ituri burial operations and national alert verification; runs the laboratory-identity check and the backlog-dump screen |
| `reasoning/code/2026-10-06_future-underreporting-full_frame.json` | its output — **every observed number quoted below** |
| `reasoning/code/2026-10-06_future-underreporting-full_model.py` | 400,000-draw Monte-Carlo nowcast; **writes the CSV**; every judgement call is a named, documented entry of `PARAMS` |
| `reasoning/code/2026-10-06_future-underreporting-full_diagnostics.json` | `p_k`, the conditional weekly delay PMF, marginal delay CDFs, the NEJM calibration check, and the parameter dictionary with justifications |
| `reasoning/code/2026-10-06_future-underreporting-full_sensitivity.py` / `.json` | eleven scenario re-runs (§9), including the architecture check |
| `reasoning/code/2026-10-06_future-underreporting-full_implied_counts.py` / `.json` | implied late case/death counts (§7, context only) |
| `reasoning/code/2026-10-06_future-underreporting-full_check.py` | self-check (§10) |

Reproduce with:

```
python3 reasoning/code/2026-10-06_future-underreporting-full_frame.py
python3 reasoning/code/2026-10-06_future-underreporting-full_model.py
python3 reasoning/code/2026-10-06_future-underreporting-full_implied_counts.py
python3 reasoning/code/2026-10-06_future-underreporting-full_sensitivity.py
python3 reasoning/code/2026-10-06_future-underreporting-full_check.py
```

---

## 2. Frame

### 2.1 Country

**DRC only.** `spread_summary.json` country record: status `active`, last confirmed case
**2026-10-02**; cases notified during the cohort week from Ituri, North Kivu, Haut-Uélé and Tshopo,
with Bas-Uélé, South Kivu and Sud Ubangi also in the reporting frame. Uganda (outbreak declared over
2026-07-28 / 2026-08-25), France and Germany do not enter this deliverable; other countries enter
only through the separate spillover forecast.

### 2.2 Week and anchor

`current_week_ending` = the latest Sunday on or before `forecast_date` 2026-10-06 = **2026-10-04**
(ISO week 2026-W40, Mon 2026-09-28 → Sun 2026-10-04). `anchor_date` = the latest date on or before
the cutoff on which the DRC series reports either cumulative confirmed cases or deaths =
**2026-10-02** (the last row of the series), anchoring **8,442 / 4,080**. The narrative national line
of `spread_summary.json` for SitRep N°141 states exactly those two cumulative totals for that data
day, and the metadata retains the GitHub values for the same date. The anchor is **two days short**
of `current_week_ending` — one day shorter than at the 2026-09-29 vintage, and the right-truncation
this note prices.

*A dating quirk, recorded and resolved.* INSP's post URL for N°141 is `…-01-10-2026` while its PDF is
`SitRep_MVEBDB_141_02_10_2026.pdf` and its narrative says "for the reporting day of 2 October 2026".
The series indexes it at **2026-10-02**, consistent with the narrative and the PDF, and its totals
reconcile with the daily increments either side. The frame's `insp_publication_lag` block therefore
shows one apparent 2-day lag that is this filename quirk, not a publication delay.

### 2.3 Cut convention

INSP publishes the SitRep for data day *D* on *D+1*. The `report_history` of
`spread_summary.json` shows a **1-day lag on every SitRep N°130–N°141** (data days 2026-09-20 →
2026-10-02), **including weekends**: data day Sat 26 Sep published Sun 27 Sep, data day Sun 27 Sep
published Mon 28 Sep. The 2026-09-29 vintage flagged as an open caveat that its corpus held no
SitRep for data day 2026-09-27 and wondered whether INSP skips Sunday data days. **It does not** —
the corpus now holds that SitRep (N°136, `date_report` 2026-09-28). That caveat is closed, and the
cut convention is confirmed rather than assumed.

So the last SitRep **published inside** week 40 is the one for data day **Saturday 2026-10-03**, and

```
cut_k = 5 + 7k  days after Monday 2026-09-28
cut_0 =  5  ->  data day Sat 2026-10-03, published Sun 2026-10-04 = current_week_ending
cut_1 = 12  ->  data day Sat 2026-10-10, published Sun 2026-10-11
cut_2 = 19  ->  data day Sat 2026-10-17, published Sun 2026-10-18
cut_3 = 26  ->  data day Sat 2026-10-24, published Sun 2026-10-25
cut_4 = 33  ->  data day Sat 2026-10-31, published Sun 2026-11-01
```

so `p_k` is exactly "everything published up to and including `horizon_week_ending`", and
`horizon_week_ending` at +k equals `current_week_ending + 7k` = 2026-10-11 / 10-18 / 10-25 / 11-01,
matching the pipeline's horizon dates. **Unlike the 2026-09-29 vintage, the cut_0 data day is one
day beyond the anchor** (Sat 10-03 vs anchor Fri 10-02). This does not affect the delay arithmetic —
`p_0` depends on the delay CDF and the cut day, not on an observed count — but it does mean the
horizon-0 window contains one data day nobody has seen, and §9 bounds that with the `cut0_4`
scenario.

Two cross-checks both say cut_0 is, if anything, **generous**, so `unreported_this_week` is if
anything understated: (a) Nyman (2026) puts the median lag from data date to **public** availability
at two days, not one; (b) wire and Congolese press copy of **2 October** carried the **30 September**
data-day totals 8,300 / 4,018 (actualite.cd, §1.2).

### 2.4 Horizons

| horizon | horizon_week_ending | meaning |
|---|---|---|
| 0 | 2026-10-04 | already in the national totals published inside the cohort week |
| +1 | 2026-10-11 | late reports arriving in week 41 |
| +2 | 2026-10-18 | late reports arriving in week 42 |
| +3 | 2026-10-25 | late reports arriving in week 43 |
| +4 | 2026-11-01 | late reports arriving in week 44 |

---

## 3. Evidence

All numbers in this section are reproduced by `_frame.py` into `_frame.json`.

### 3.1 Daily reconstruction of the cohort week (SitReps N°137–N°141)

| data day | SitRep | new cases | community PM deaths | intra-CTE deaths | new deaths | samples analysed | positives | positivity |
|---|---|---|---|---|---|---|---|---|
| 2026-09-27 *(W39 Sun)* | 136 | 49 | 18 | 5 | 23 | n/p | — | — |
| **2026-09-28** | 137 | 55 | 17 | 13 | 30 | 380 | 55 | 14.5% |
| **2026-09-29** | 138 | 53 | 22 | 6 | 28 | 328 | 53 | 16.2% |
| **2026-09-30** | 139 | 76 | 28 | 8 | 36 | 474 | 76 | 16.0% |
| **2026-10-01** | 140 | 76 | 19 | 5 | 24 | 452 | 76 | 16.8% |
| **2026-10-02** | 141 | 66 | 22 | 16 | 38 | 323 | 66 | 20.4% |
| **cut-to-anchor total (Mon–Fri)** | | **326** | **108** | **48** | **156** | **1,957** | **326** | **16.66%** |

Reconciliation, all from the series: 326 = 8,442 − 8,116; 156 = 4,080 − 3,924; and the death split
closes **exactly on all five days** (17+13=30, 22+6=28, 28+8=36, 19+5=24, 22+16=38; 108+48=156). The
narrative "new confirmed cases nationally" equals the daily increment of the processed series on
every day of both weeks.

### 3.2 A structural finding, re-verified: the case series is a **laboratory-result-date** series

On **every one of the five** cohort-week data days (and 9 of 9 days across both weeks for which INSP
publishes a national denominator), the daily rise in national cumulative confirmed cases **equals**
the number of samples testing positive that same day (`_frame.py`, `lab_identity_check`, 5/5):

| data day | 09-28 | 09-29 | 09-30 | 10-01 | 10-02 |
|---|---|---|---|---|---|
| new confirmed cases (series) | 55 | 53 | 76 | 76 | 66 |
| positives that day (INSP) | 55 | 53 | 76 | 76 | 66 |

Consequences for the delay model, unchanged from last vintage and now confirmed on a second week:

1. There is **no national aggregation lag** between a positive result and its appearance in the
   cumulative total. The whole occurrence-to-report delay sits **upstream** of the result:
   onset → care-seeking (or death) → alert → specimen → analysis.
2. The published series **never revises backwards** — monotone non-decreasing throughout, no past
   data day restated in place. A reporting triangle `n_{t,d}` therefore **cannot** be formed from the
   repository (§4.1, §5.1).
3. Deaths enter by two channels only — community deaths confirmed by post-mortem swab (reported on
   the **result** day) and deaths inside a treatment centre (reported as "confirmed deaths of the
   day") — and the arithmetic closes exactly every day (§3.1). There is no third, slower channel
   inside the routine series.

### 3.3 Magnitude of right-truncation

Two days (Sat 10-03, Sun 10-04) lie outside the observed part. Over the six full weeks W34–W39 the
**Mon–Fri share** of the week was, from the processed series,

- cases 0.7762, 0.6996, 0.7201, 0.7465, 0.7495, 0.6684 → **mean 0.72672**
- deaths 0.7550, 0.6741, 0.6667, 0.7430, 0.7478, 0.6250 → **mean 0.70190**

so the **7-day-equivalent announced volume** of week 40 is

```
cases  326 / 0.72672 = 448.6
deaths 156 / 0.70190 = 222.3
```

against W39 actuals of **383 / 192**: **+17.1%** and **+15.8%**. **The report-date series has turned
back up.** Weekly totals from the series: cases 586 (W36), 572 (W37), 475 (W38), 383 (W39), 448.6
(W40, 7-day-equivalent); deaths 276, 284, 222, 192, 222.3.

*Ex-post calibration of this step.* The 2026-09-29 vintage projected W39 at **380.1 cases / 197.7
deaths** from a 6-day total of 334 / 169; the realised week was **383 / 192** — errors of **−0.8%**
and **+3.0%**. The partial-week completion is accurate to a few percent, which is the only step of
this note that has an ex-post test; the delay distribution itself does not (§4.1).

### 3.4 Is the rebound real incidence, or is it catch-up? — the ascertainment signature **reversed back**

The 2026-09-29 vintage argued that W39's fall came with *improving* ascertainment (rising throughput,
falling positivity) and **lowered** `q` on that basis. Inside week 40 that signature reverses again.

| | W39 days with a national denominator (23, 24, 25, 26 Sep) | W40 Mon–Fri (28 Sep – 2 Oct) |
|---|---|---|
| samples analysed | 453, 446, 474, 422 → **1,795** | 380, 328, 474, 452, 323 → **1,957** |
| mean samples/day | **448.8** | **391.4** (**−12.8%**) |
| positives | 247 | 326 (**+32%**) |
| pooled positivity | **13.76%** | **16.66%** (**+21% relative**) |

**Fewer tests per day, a higher positive fraction, and more confirmations** is the signature of
specimen collection *not keeping pace* with incidence — occurrences queueing behind a contracting
testing front, not a system working through a queue. (Had the laboratories been draining a backlog,
samples analysed would have risen, not fallen.) This vintage therefore **raises** `q` back above the
2026-09-29 value rather than lowering it.

**A quantified one-day backlog inside the cohort week.** On **30 September** INSP reports **2,688
alerts raised and only 1,556 (57.9%) verified — the lowest verification share of the series** —
leaving **1,132 alerts unverified in a single day**; verification then recovered to **99.6%**
(2,393/2,402) on 1 October and **99.9%** (2,492/2,493) on 2 October. At the cohort week's own
conversion rates — validated share of verified alerts 425/1,556, 514/2,393, 405/2,492 (mean
**21.68%**), and confirmed share of validated suspects 76/514 and 66/405 (mean **15.54%**) — those
1,132 unverified alerts carry

```
1,132 x 0.2168 x 0.1554 = 38.1 expected confirmations
38.1 / 448.6 = 8.5% of the 7-day-equivalent cohort
```

deferred past their own day (`_frame.json`, `alert_backlog_arithmetic`). This is the single most
concrete late-reporting quantity available this week. Because it **cleared within a day**, it argues
for extra mass at **+1**, not for a long drag — which is how `H` is set (§5.4).

**Province-level reporting outages, all INSP, all inside the cohort week:**

- **Haut-Uélé, 29 September**: *every* indicator of the provincial alert table — alerts from living
  persons and from the dead, alerts verified, validated, invalidated, suspects investigated and
  suspects transferred — recorded as **zero**, while the province still reported **4 new confirmed
  cases** and 7 admissions. INSP repeats "weak data reporting from Pawa and Boma Mangbetu" on 28 and
  30 September and 1 and 2 October.
- **South Kivu, 2 October**: transmitted **no alert data at all**, absent from both the provincial
  alert table and the contact-follow-up list.
- **North Kivu**: community-alert notification **39.8%** (29 Sep), **42.6%** (30 Sep), **39.4%**
  (1 Oct) of the 650 expected, recovering to **71.7%** (2 Oct); total alert volume halved from
  **1,005 to 459** in a single day (28→29 Sep), with **none among the dead** on 29 September.
- **Ituri**: community-engagement reporting covering only **8–9 of its 28 affected health zones
  (29–32%)** every day of the week.
- **Contact follow-up**: 82.0% (28 Sep), 78.7%, 80.6%, 81.3%, then **73.1% on 2 October** — the
  weakest of the recent series, with **North Kivu at 60.2%** (8,793 of 14,595), against a 95%
  requirement. The published comparators fail to reconcile on 28 and 29 September and again on
  2 October, and the alert totals of 1 October disagree between the surveillance section (2,402) and
  the provincial table (2,441).
- **Pillar reporting, 2 October**: the security pillar's section carries its heading with no activity
  at all; 4 of Haut-Uélé's 7 health zones reported IPC activities; **2 of the 7 provincial health
  divisions** reported safeguarding.

### 3.5 No backlog dump inside the cohort week

Daily increments 2026-08-01 → 2026-10-02 (`_frame.py`, `backlog_dump_screen`): cases mean **76.9**,
sd **19.25** (mean + 2sd = **115.4**); deaths mean **39.66**, sd **12.10** (mean + 2sd = **63.9**).
Week 40's largest daily increments are **76 cases** and **38 deaths** — **zero exceedances**. The
rebound of §3.3 is therefore *distributed*, not a dump: there is no discrete reconciliation event to
net out, and the week's deficit relative to a full week is genuine truncation.

The last true dump was **2026-07-22 (+369 cases in one day)**, ten weeks ago. The one hard
quantification of the batch channel remains WHO's own for the week to **26 July 2026**: of the **839**
additional confirmed cases and **470** additional confirmed deaths reported since 19 July, **272
cases (32.4%)** and **174 deaths (37.0%)** were identified through **retrospective data
reconciliation (batch reporting)**. Those two percentages are the *upper* anchors for `q` and the
reason `q_deaths > q_cases`.

### 3.6 Delay-shape evidence

**Fast side.**
- No laboratory queue: WHO for 20 September 2026 reports **26 active laboratories** and combined
  capacity **>4,700 samples/day** against ~391/day actually analysed — an order of magnitude of
  headroom. Catch-up here is alert/field reconciliation, not a queue drain.
- The result day **is** the report day (§3.2): no aggregation step to wait for.
- The verification collapse of 30 September **cleared within one day** (§3.4).
- North Kivu's burial pillar is fast: **43 of 45** burial alerts led to a swab on 30 September
  (95.6%) and **51 of 51** on 2 October (100%).

**Slow side.**
- Ituri's burial pillar slips and carries over. Across the five cohort days it recorded **80.2
  safe-burial alerts per day**, of which **6.0 per day (7.48%) were carried over from the previous
  day**, acted on **62–73%** of them, and left **19 / 15 / – / 27 / 10** bodies **unswabbed** "for
  want of inputs and of teams at Mandima or following refusals by the families".
- On **2 October** the safe-burial teams lacked **means of transport at Kilo, Nia-Nia, Mandima,
  Damas and Fataki**, with resistance persisting at Bambu, Rwampara, Mangala and Fataki.
- On **28 September**, IPC and safe-burial activities were **suspended at Nizi for insecurity**.
- **New this week:** on **2 October** INSP attributes Ituri's ring opening falling to 53.8% partly to
  "**a strike of the teams at Bunia**" — industrial action in the provincial capital directly cutting
  field coverage.
- **Bas-Uélé, 2 October**: of three death alerts, one swab at Ganga and **no safe and dignified
  burial carried out at all**, with a failure recorded at Buta.
- About **half of investigated suspects go unreferred on the day**: 207 of 405 transferred (51.1%) on
  2 October.

**Occurrence-vs-report gap, acknowledged by the publishers.** WHO shades the most recent
epidemiological week of its onset curve as incomplete because of reporting delays and has repeatedly
warned that 21-day comparisons must be read against "reporting delays and retrospective data
reconciliation" (23 Aug, 6 Sep). INSP states its figures "restent évolutives et peuvent être ajustées
après consolidation, validation et harmonisation" (§1.2). The publishers themselves cannot date most
confirmed cases by onset — which is why the delay has to be **constructed** (§5.1).

### 3.7 Composition of the cohort week

| quantity | W38 | W39 | W40 (Mon–Fri) | direction |
|---|---|---|---|---|
| intra-CTE deaths / all deaths | 86/222 = **38.74%** | 69/192 = **35.94%** | 48/156 = **30.77%** | **falling** |
| community PM deaths / all deaths | 136/222 = 61.3% | 123/192 = 64.1% | 108/156 = 69.2% | rising |
| community PM deaths / new confirmations | 136/475 = **28.63%** | 123/383 = **32.11%** | 108/326 = **33.13%** | **rising** |

Both movements are **slow-side**: a smaller share of deaths enters on the day it occurs, and a larger
share of case confirmations arrives only through the post-mortem route. These two shares drive the
whole difference between the case and death profiles, and both have moved against the 2026-09-29
vintage's values. (The W37 row is not quoted: `_frame.py` recovers only part of that week's narrative
split and flags it `complete: false`.)

---

## 4. What the permitted evidence does **not** let me assess

1. **Realised backfill.** No reporting triangle exists: the report-date series never revises
   backwards (§3.2) and the occurrence-date curve is published only as a shaded figure, never as a
   per-vintage table. The delay PMF is **constructed** from the observed ascertainment channels, not
   **fitted**, and cannot be validated against observed completion — not now, and not in four weeks.
   Only the partial-week completion step has an ex-post test (§3.3, §8).
2. **Onset dates.** There is no line list, and the publishers have onset dates for only a minority of
   confirmed cases. The single individual-level anchor (NEJM, 129 patients) is an **early-phase**
   measurement of this outbreak.
3. **Rebound vs catch-up.** §3.4 gives a signature (fewer samples, higher positivity, more
   confirmations) that is consistent with contraction rather than with a backlog release, and §3.5
   rules out a discrete dump — but nothing in the permitted evidence settles how much of W40's +17%
   is W40 occurrences. It is carried in `q`, in the occurrence tilt `r` and in the regime factor, not
   resolved.
4. **The next harmonisation batch.** Its size and week are unobservable; the Dirichlet on `H`
   randomises the week and §9's `big_batch` bounds the size.
5. **Date-of-death dating for bodies found late.** A decomposed or late-discovered body may have an
   uncertain date of death, which both lengthens and blurs the death-delay tail. Priced through the
   lognormal tail and `q_deaths`, not measured.
6. **Sub-national heterogeneity.** The delay in Mandima or Pawa is plainly longer than in Bunia or
   Beni, but the national series does not support a stratified delay; the mixture weights are
   national.
7. **The size of the 30 September deferral.** The 38.1 figure of §3.4 is an expectation under the
   week's own mean conversion rates, not an observation; the alerts were not followed individually.
8. **Mobility.** The mirror is ten weeks stale (§1.1) and contributes nothing quantitative.
9. **The cohort week's last two days.** The anchor stops on Friday; Saturday 10-03 — which is inside
   the horizon-0 window — and Sunday 10-04 are unobserved (§2.3, §9).

---

## 5. Model

### 5.1 Why an analytic single-week nowcast rather than a fitted triangle

NobBS, the chain ladder and the reverse-time-hazard estimator all need `n_{t,d}` = occurrences of
week *t* first reported at delay *d*. **This outbreak publishes no such triangle** (§3.2, §4.1). The
decomposition those methods formalise (McGough et al. 2020; Höhle & an der Heiden 2014) is therefore
applied **analytically** to the single week-40 cohort, with every ingredient pinned to §3 or §1.2.

### 5.2 Estimator

For each metric and each of **400,000** draws (`_model.py`, seed **20261006**, 8 chunks of 50,000):

```
p_k = (1 - q) * E_u[ F_routine(cut_k - u + 0.5) ]  +  q * Hcum_k

unreported_this_week      = 1 - p_0
late_report_fraction_+k   = p_k - p_{k-1}
still_unreported_+k       = 1 - p_k
```

- **`u`** — occurrence day in the cohort week, `0` = Mon 2026-09-28 … `6` = Sun 2026-10-04, weighted
  by `exp(r·u)` and normalised. At cut_0 the seven days have `5.5, 4.5, 3.5, 2.5, 1.5, 0.5, −0.5`
  days of delay available, so **Sunday's occurrences are structurally unreportable at horizon 0** —
  about a seventh of the cohort before any delay is applied.
- **`+0.5`** — the double-interval-censoring continuity correction (Park / Charniga et al.).
- **`F_routine`** — the occurrence → national-cumulative delay CDF: a two-component lognormal mixture
  whose components are the ascertainment channels **actually observed in week 40** (§3.7). Each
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
| **living at confirmation** | `1 − w_pm` ≈ 0.675 | onset → specimen: median ~ LN(ln 4.6, 0.19) clipped [3.0, 7.8]; sdlog U(0.72, 1.05) | specimen → national count: median U(0.6, 1.9); sdlog U(0.50, 0.95) | Stage 1 anchored on **NEJM: median 4.8 d (95% CrI 3.5–7.8), mean 7.4 d (5.3–13.5)** for 129 positive patients; the clip *is* the NEJM credible interval; centred slightly below 4.8 because that sample also contains post-mortem confirmations, modelled separately. sdlog chosen so mean/median = exp(s²/2) reproduces 7.4/4.8 at the centre. Stage 2 is short because the result day **is** the report day (§3.2) and capacity exceeds demand tenfold; its upper bound carries the named transport constraints and the 30 September verification collapse. |
| **deceased at confirmation (post-mortem swab)** | `w_pm` ~ Beta(mean **0.325**, conc 30) | onset → death: median U(7.2, 9.6); sdlog U(0.45, 0.75) — **not** scaled by the regime factor, it is biological | death → post-mortem result: median U(1.5, 3.6); sdlog U(0.65, 1.05) | Weight from the observed 108/326 (W40), 123/383 (W39), 136/475 (W38) — a *rising* series, so the mean sits between the cohort value 0.3313 and the three-week pooled 0.3100, leaning to the cohort. Onset→death from **WHO: median 8 d** on 1,052 deaths (in-repo, 2 Aug 2026) and the pooled literature estimate **9.3 d (8.5–10.1)**. Death→result from the burial-pillar evidence of §3.6 (7.48% of alerts carried over to the next day; North Kivu 95.6–100% same-day swab coverage), with the upper bound raised 3.4 → 3.6 for the 2 October transport failures and Bas-Uélé's zero-burial day. |

**Deaths** — occurrence = date of death; event = appearance in the national death total.

| component | weight | delay | justification |
|---|---|---|---|
| **intra-treatment-centre death** | `w_cte` ~ Beta(mean **0.312**, conc 25) | lognormal median U(0.35, 1.00); sdlog U(0.50, 0.95) | Observed 48/156 (W40), 69/192 (W39), 86/222 (W38) — a **falling** series, reversing the rise the 2026-09-29 vintage saw. INSP's SitRep for data day *D* lists the confirmed deaths **of that day** and the two channels close exactly on 5 of 5 days, so this is same-day to next-day. Set just above the cohort value (the three-week pooled share is 0.3561), then nudged down because some intra-CTE deaths are of patients confirmed only at or after death and so inherit the post-mortem step. |
| **community death, post-mortem swab** | `1 − w_cte` | **the same physical channel as the case post-mortem stage 2**, drawn once and shared: median U(1.5, 3.6); sdlog U(0.65, 1.05) | Sharing the draw keeps the two metrics coherent: a week in which bodies are swabbed slowly is a week in which both post-mortem case confirmations and community-death reports are slow. |

**System-wide timeliness regime.** A single multiplicative factor `exp(N(0.02, 0.155))`, clipped to
**[0.68, 1.50]**, scales **every reporting-side median** (onset→specimen, specimen→count,
death→post-mortem result, intra-CTE death→report) but **not** the biological onset→death interval.
Realised: median **1.020**, 5th–95th **0.791–1.316**.

Two changes from the 2026-09-29 vintage, both deliberate:
- **the mean is shifted +2% to the slow side** for the contraction signature of §3.4, the Bunia
  strike, the named transport failures, the Nizi suspension, and the Haut-Uélé and South Kivu
  reporting outages;
- **the sd is widened 0.14 → 0.155 and the lower clip opened 0.70 → 0.68** because the external
  anchors disagree by about a factor of three: epiforecasts' BVDOutbreakSize puts the onset-to-report
  mean near **4 d** (2012 Isiro line-list reanalysis) while Tariq et al. give **1.7 weeks ≈ 11.9 d**
  for a mature DRC-EVD response and North Kivu 2018–2020 gives **11.6 d**. The lower clip is opened
  so that draws can reach the fast anchor. The NEJM measurement for *this* outbreak — mean 7.4 d
  onset→**specimen**, i.e. before the result — is itself above the epiforecasts prior mean, which is
  why the central estimate stays near the slower anchors while the lower tail stays open.

### 5.4 The harmonisation channel and the occurrence tilt

| parameter | value | justification |
|---|---|---|
| `q_cases` | Beta(mean **0.150**, conc 26) | **Raised from 0.110.** The 2026-09-29 vintage lowered `q` on an improving-ascertainment signal that has now reversed (§3.4: samples/day −12.8%, pooled positivity +21% relative, confirmations +32%); the 30 September verification collapse defers ≈**38 confirmations ≈ 8.5%** of the 7-day-equivalent cohort; Haut-Uélé's zero-alert day, South Kivu's silent day and North Kivu's 39–43% community-alert notification; and INSP's own DHIS2-harmonisation language (§1.2). Upper anchor: WHO's reconciliation week, 272/839 = **32.4%**. |
| `q_deaths` | Beta(mean **0.175**, conc 23) | Higher than cases, as at every vintage: WHO's same split gives 174/470 = **37.0%** for deaths, and retrospective **death** corrections recur in the INSP record. Raised from 0.155 for the same four reasons plus the cohort week's own death-ascertainment slippage: Ituri left 19/15/–/27/10 bodies unswabbed, and Bas-Uélé on 2 October produced one swab and **no** safe burial from three death alerts. |
| `H_cases` | Dirichlet(13 × [**0.28**, 0.25, 0.17, 0.11, **0.19**]) over (+1, +2, +3, +4, >+4) | **Front-loaded slightly more** than 2026-09-29's [0.26, 0.25, 0.17, 0.12, 0.20] because the one quantified backlog of the cohort week **cleared within a day** (99.6% then 99.9% verification) and there is no laboratory queue to drain. About a fifth of the batch mass is left beyond +4 for the zones with no working upward flow (Pawa, Boma Mangbetu, South Kivu). |
| `H_deaths` | Dirichlet(12 × [0.22, 0.22, 0.18, 0.13, **0.25**]) | Slower, with a fatter beyond-+4 bucket: retrospective death **attribution** is intrinsically slower than case confirmation, and the week added an IPC/safe-burial strike at Bunia and named transport failures to the standing constraints. |
| `r` (occurrence tilt) | N(**+0.008**, 0.022) per day ≈ **+5.7%/week** | **Sign flipped** from 2026-09-29's −0.010/day. Report-date evidence: the 7-day-equivalent is +17.1% cases / +15.8% deaths on W39 = +0.0226 / +0.0210 log per day. That is roughly halved because (a) report-date growth overstates occurrence growth when ascertainment is contracting — part of W40's reported rise is catch-up of earlier occurrences — and (b) W39 was itself a dip, so the base is low. The sd spans −0.036 to +0.052 per day at ±2sd = −22% to +43% per week, covering both a renewed decline like W38→W39 (−19.4%) and a genuine resurgence. A positive tilt puts more cohort mass on the later days of the week, which have less delay available, so it *raises* `unreported_this_week`. |

### 5.5 Calibration against the only individual-level anchor

The model's implied **living-channel onset → specimen** median is **4.69 d**, against NEJM's point
median of **4.8 d** and its 95% CrI of **3.5–7.8 d** — inside the interval and just below the point,
which is the intended direction given that the NEJM sample also contains post-mortem confirmations.
Pooling both case channels (where the post-mortem "specimen" is the post-mortem swab, i.e.
onset→death→swab) gives **7.12 d**, still inside the NEJM upper bound of 7.8 d
(`_diagnostics.json`, `nejm_calibration`).

**Resulting marginal routine delay CDFs** (draw-averaged, `_diagnostics.json`):

| series | median | mean | F(0.5 d) | F(1.5) | F(2.5) | F(3.5) | F(5.5) | F(7.5) | F(10.5) | F(14.5) | F(21.5) | F(28.5) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **DRC cases** | **8.24 d** | **10.54 d** | 0.001 | 0.025 | 0.082 | 0.155 | 0.310 | 0.452 | 0.625 | 0.779 | 0.910 | 0.960 |
| **DRC deaths** | **1.70 d** | **2.92 d** | 0.138 | 0.457 | 0.637 | 0.748 | 0.867 | 0.922 | 0.961 | 0.981 | 0.993 | 0.997 |

*Consistency with the DRC-EVD literature.* The case mean of **10.5 d** sits just below Tariq et al.'s
mature-phase **1.7 weeks (≈11.9 d)** and the North Kivu 2018–2020 **11.6 d (11.3–11.9)**, and well
above the epiforecasts **~4 d** prior — the intended placement for a response that publishes a
**daily** national SitRep and runs 26 laboratories (which argues for faster than North Kivu 2018) but
has expanded into Haut-Uélé, Tshopo, Bas-Uélé, South Kivu and Sud Ubangi, where INSP documents zero
alert tables, silent provinces and weak DHIS2 entry (which argues the other way). The lognormal tails
are wide enough that draws near either external anchor remain inside the posterior, which is why the
90% band on `still_unreported_+4` spans 0.023–0.106 for cases. The death marginal is far shorter
(median 1.70 d) because about three in ten of the week's deaths occur inside a treatment centre and
are published the same day, and community post-mortem confirmations follow within a couple of days
(§3.2, §3.6).

---

## 6. Results

### 6.1 Cumulative reported share of the week-40 cohort, `p_k` (medians)

| series | p_0 | p_+1 | p_+2 | p_+3 | p_+4 |
|---|---|---|---|---|---|
| DRC cases | **0.093** | 0.518 | 0.783 | 0.897 | 0.947 |
| DRC deaths | **0.428** | 0.824 | 0.898 | 0.937 | 0.961 |

### 6.2 The conditional weekly delay PMF (this *is* the delay distribution)

| series | lag 0 | +1 | +2 | +3 | +4 | >+4 |
|---|---|---|---|---|---|---|
| **DRC cases** | **0.093** | 0.423 | 0.261 | 0.111 | 0.048 | **0.053** |
| **DRC deaths** | **0.428** | 0.390 | 0.068 | 0.033 | 0.020 | **0.039** |

Read: of the week-40 cases that will ever be confirmed, only about **9%** are in that week's own
reports, **42%** arrive in the first following week, and about **5%** take longer than four weeks.
Deaths report on time **4.6× more often** (43%) because intra-treatment-centre deaths enter the same
day's table and community post-mortem confirmations follow within a couple of days — but their small
residual tail is the harder one, because it is retrospective **attribution** rather than laboratory
confirmation. A lag-0 case completeness of 0.09 sits near the low end of the NobBS case studies
(~4% for dengue in Puerto Rico; >80% for US ILI) — appropriate for a system whose onset-to-publication
median is about eight days against a six-day observation window.

### 6.3 Deliverable fractions — medians and 90% intervals (full 10%…90% bands in the CSV)

**Cases**

| quantity | horizon | week ending | median | 90% interval |
|---|---|---|---|---|
| `unreported_this_week` | 0 | 2026-10-04 | **0.908** | 0.840 – 0.954 |
| `late_report_fraction` | +1 | 2026-10-11 | 0.423 | 0.341 – 0.500 |
| `late_report_fraction` | +2 | 2026-10-18 | 0.261 | 0.201 – 0.321 |
| `late_report_fraction` | +3 | 2026-10-25 | 0.111 | 0.072 – 0.160 |
| `late_report_fraction` | +4 | 2026-11-01 | 0.048 | 0.025 – 0.084 |
| `still_unreported_fraction` | +1 | 2026-10-11 | 0.482 | 0.359 – 0.604 |
| `still_unreported_fraction` | +2 | 2026-10-18 | 0.217 | 0.137 – 0.317 |
| `still_unreported_fraction` | +3 | 2026-10-25 | 0.103 | 0.054 – 0.175 |
| `still_unreported_fraction` | **+4** | 2026-11-01 | **0.053** | 0.023 – 0.106 |

**Deaths**

| quantity | horizon | week ending | median | 90% interval |
|---|---|---|---|---|
| `unreported_this_week` | 0 | 2026-10-04 | **0.573** | 0.455 – 0.687 |
| `late_report_fraction` | +1 | 2026-10-11 | 0.390 | 0.314 – 0.465 |
| `late_report_fraction` | +2 | 2026-10-18 | 0.068 | 0.027 – 0.131 |
| `late_report_fraction` | +3 | 2026-10-25 | 0.033 | 0.010 – 0.088 |
| `late_report_fraction` | +4 | 2026-11-01 | 0.019 | 0.004 – 0.066 |
| `still_unreported_fraction` | +1 | 2026-10-11 | 0.176 | 0.084 – 0.303 |
| `still_unreported_fraction` | +2 | 2026-10-18 | 0.102 | 0.041 – 0.206 |
| `still_unreported_fraction` | +3 | 2026-10-25 | 0.063 | 0.022 – 0.146 |
| `still_unreported_fraction` | **+4** | 2026-11-01 | **0.039** | 0.011 – 0.104 |

**Coherence.** The identities hold **exactly on every draw** (asserted in `_model.py`). The published
numbers are **marginal quantiles**, and quantiles do not add, so the medians satisfy them only
approximately: cases 0.423 + 0.261 + 0.111 + 0.048 + 0.053 = 0.896 against `unreported_this_week`
0.908 (residual **+0.012**); deaths 0.390 + 0.068 + 0.033 + 0.019 + 0.039 = 0.549 against 0.573
(residual **+0.024**). The self-check prints every residual; the largest is **0.024**. At **every**
quantile level `still_unreported` is non-increasing in *k* and no larger than `unreported_this_week`,
which is automatic because those inequalities hold draw by draw.

**Speed of backfill.** Four weeks recover **0.908 − 0.053 = 0.855** of the cohort's cases — **94%**
of everything the delay will ever return — and **0.573 − 0.039 = 0.534** of the deaths, **93%**. For
cases the half-life of the missing mass is a little over a week: 0.908 → 0.482 at +1 → 0.217 at +2.
For deaths almost all of the recovery happens in the **first** following week: 0.573 → 0.176.

---

## 7. Implied late counts (context only — the deliverable is fractions)

From `_implied_counts.py`. The volume *announced* in a reporting week draws on several occurrence
weeks, so with a weekly cohort `C` growing at log rate `ρ` per week and the §6.2 PMF `f_j`
(the >+4 mass placed at 5.5 weeks), `announced_W = C_W · Σ_j f_j e^{−ρ j}`, hence
`C_W = announced_W / S` with `S = Σ_j f_j e^{−ρ j}`. The deflator is very sensitive to `ρ`, so three
values are shown; **the CSV fractions do not depend on `ρ` at all.**

| | cases | deaths |
|---|---|---|
| announced Mon–Fri (observed) | 326 | 156 |
| 7-day-equivalent announced volume | 448.6 | 222.3 |

| ρ (per week) | | cohort | on time | +1 | +2 | +3 | +4 | after +4 |
|---|---|---|---|---|---|---|---|---|
| **+0.056 (model's own tilt — central)** | cases | **494** | 46 | 212 | 131 | 56 | 24 | 27 |
| | deaths | **234** | 102 | 93 | 16 | 8 | 5 | 9 |
| +0.158 / +0.147 (report-date growth) | cases | 583 | 55 | 249 | 154 | 66 | 28 | 31 |
| | deaths | 251 | 110 | 100 | 18 | 9 | 5 | 10 |
| 0 (flat) | cases | 449 | 42 | 192 | 118 | 51 | 22 | 24 |
| | deaths | 222 | 97 | 89 | 16 | 8 | 4 | 9 |

On the central row, **about 212 + 131 + 56 + 24 = 423 cases and 93 + 16 + 8 + 5 = 122 deaths** of the
week-40 cohort are expected to arrive as late reports over the four weeks to 2026-11-01, with about
27 cases and 9 deaths arriving later still.

A useful sanity check: of the 222 deaths in the 7-day-equivalent announced volume, the model says
about **102 (46%)** are deaths that occurred in that same week — which is what a ~1.7-day median
death-reporting delay against a six-day observation window implies.

---

## 8. Comparison with the 2026-09-29 vintage, and what changed

### 8.1 What the series has since revealed

The deliverable itself **cannot** be scored: the repository publishes no occurrence-date table, so
the week-39 cohort's realised backfill is unobservable now and will remain so (§4.1). Three things
*are* now observable, and all three bear on the method:

1. **The partial-week completion step verified again.** The 2026-09-29 note projected W39 at
   **380.1 cases / 197.7 deaths** from a Mon–Sat total of 334 / 169. The realised week was **383 /
   192** — errors of **−0.8%** and **+3.0%** (against −1.0% / −0.5% the week before). The method is
   good to a few percent; the deaths error is the larger of the two in both weeks, which is why this
   vintage uses a six-week window for the share rather than a shorter one.
2. **The cut convention is confirmed, and its one open caveat is closed.** The 2026-09-29 note could
   not tell whether INSP skips Sunday data days, because its corpus held no SitRep for data day
   2026-09-27. The corpus now holds it (N°136, published 2026-09-28), and the publication lag is
   **exactly one day on all twelve SitReps N°130–N°141**. The `cut_k = 5 + 7k` convention therefore
   rests on the corpus's own publication record rather than on an assumption.
3. **The ascertainment signal reversed again, within one week.** The 2026-09-29 vintage lowered `q`
   from 0.145 to 0.110 on rising throughput and falling positivity. One week later throughput has
   fallen 12.8% and pooled positivity has risen 21% relative (§3.4). **The lesson I take is that a
   single week's throughput/positivity signature is too noisy to justify a large move in `q` in
   either direction** — so this vintage moves `q` back up but only to 0.150, below the 0.145→0.110
   round trip's starting point plus the same step, and widens the regime factor instead of narrowing
   the central estimate.

### 8.2 Architecture check

Running this vintage's model with **every** judgement call reset to its 2026-09-29 value
(`_sensitivity.py`, scenario `ALL_as_prev`) reproduces that vintage's published medians exactly:
cases `unreported_this_week` **0.894** and `still_+4` **0.046**; deaths **0.530** and **0.033**. The
machine is unchanged, so the entire movement in this week's numbers is attributable to the named
parameter updates below and not to a code change.

### 8.3 Side by side, and what moved

| | lag 0 | +1 | +2 | +3 | +4 | >+4 | ⇒ `unreported_this_week` | ⇒ `still_+4` |
|---|---|---|---|---|---|---|---|---|
| cases, 2026-09-29 | 0.106 | 0.436 | 0.255 | 0.104 | 0.044 | 0.046 | 0.894 | 0.046 |
| **cases, this vintage** | **0.093** | 0.423 | 0.261 | 0.111 | 0.048 | **0.053** | **0.908** | **0.053** |
| deaths, 2026-09-29 | 0.470 | 0.371 | 0.060 | 0.029 | 0.017 | 0.033 | 0.530 | 0.033 |
| **deaths, this vintage** | **0.428** | 0.390 | 0.068 | 0.033 | 0.020 | **0.039** | **0.573** | **0.039** |

**What I changed, and why.**

1. **`q` raised** — cases 0.110 → **0.150**, deaths 0.155 → **0.175** — because the contraction
   signature that justified lowering it a week ago has reversed (§3.4), and because the cohort week
   contains a *quantified* one-day backlog worth ≈8.5% of a week's confirmations. Effect in
   isolation (`q_as_prev`): cases 0.908 → 0.903, deaths 0.572 → 0.562; `still_+4` 0.053 → 0.047 and
   0.039 → 0.034.
2. **`w_cte` lowered** 0.36 → **0.312**, on the observed intra-CTE share of deaths falling from
   38.7% (W38) to 35.9% (W39) to 30.8% (W40). This is the single largest contributor to the deaths
   headline. Effect in isolation (`w_cte_as_prev`): deaths 0.572 → 0.560.
3. **`w_pm` raised** 0.305 → **0.325**, on the post-mortem share of confirmations rising from 28.6%
   to 32.1% to 33.1%. Both (2) and (3) are slow-side moves read straight off §3.7.
4. **The occurrence tilt flipped sign**, −0.010 → **+0.008** per day, on the report-date rebound
   (+17.1% cases / +15.8% deaths on a 7-day-equivalent basis), halved for the contraction confound.
   Effect in isolation (`flat_growth`): cases 0.908 → 0.906, deaths 0.572 → 0.568 — nearly
   irrelevant, as expected for a seven-day reweighting.
5. **The regime factor was widened and shifted slightly slow** — `exp(N(0.02, 0.155))` clipped
   [0.68, 1.50] against `exp(N(0, 0.14))` clipped [0.70, 1.45] — because a genuinely fast external
   anchor for *this* outbreak surfaced this week (epiforecasts' ~4 d Isiro-based prior, §1.2) that
   disagrees with Tariq and North Kivu by a factor of three, and because the cohort week added a
   Bunia strike, named transport failures and two province-level reporting outages. Resulting 90%
   band widths: the **tails widen on both metrics** — `still_+4` from 0.072 to **0.083** for cases
   and from 0.080 to **0.093** for deaths — and the deaths headline widens from 0.219 to **0.232**.
   The *case* headline band narrows marginally, 0.123 → **0.114**, not because the model became
   more confident but because its median has moved up to 0.908 and the quantity is bounded above by
   1; on the complementary scale (the reported share `p_0`) that band is 0.046–0.160, against
   0.055–0.178 a week ago.
6. **`death_to_pm_result` upper bound raised** 3.4 → 3.6 days for the 2 October transport failures
   and Bas-Uélé's zero-burial day.
7. **`H` front-loaded slightly** for cases, because the week's one measurable backlog cleared inside
   a day; and the `>+4` bucket for deaths nudged up 0.24 → 0.25 for the strike and transport
   constraints.
8. **Nothing was carried over on trust.** The NEJM, Tariq and North Kivu anchors were each
   re-verified against their sources this vintage (§1.2); the NEJM full text now returns HTTP 403,
   and the statistic was re-verified from the indexed abstract text rather than taken from the
   previous note.

---

## 9. Sensitivity (`_sensitivity.json`, 120,000 draws per scenario)

Medians of `unreported_this_week` / `still_+4`:

| scenario | cases | deaths |
|---|---|---|
| **base** | **0.908 / 0.053** | **0.572 / 0.039** |
| `cut0_6` — Sunday 2026-10-04 data day also counted | 0.862 / 0.050 | 0.465 / 0.039 |
| `cut0_4` — only the anchor data day Fri 2026-10-02 counted | 0.944 / 0.056 | 0.675 / 0.039 |
| `fast_cases` — onset→specimen anchor 25% lower | 0.882 / 0.045 | — |
| `slow_cases` — onset→specimen anchor 25% higher | 0.927 / 0.064 | — |
| `no_batch` — harmonisation channel off (q = 0) | 0.891 / 0.030 | 0.480 / 0.001 |
| `big_batch` — harmonisation channel doubled | 0.924 / 0.074 | 0.665 / 0.080 |
| `flat_growth` — no occurrence tilt | 0.906 / 0.053 | 0.568 / 0.039 |
| `w_cte_as_prev` — intra-CTE share back at 0.36 | 0.908 / 0.053 | 0.560 / 0.039 |
| `q_as_prev` — q back at 0.110 / 0.155 | 0.903 / 0.047 | 0.562 / 0.034 |
| `ALL_as_prev` — every parameter at its 2026-09-29 value | 0.894 / 0.046 | 0.530 / 0.033 |

The **cut convention** is again by far the largest lever (±4.6 points for cases, ±10.7 for deaths),
and it matters more this vintage than last because cut_0 now sits one day beyond the anchor:
`cut0_4` is the honest "what if nothing is published for Saturday 10-03" bound. The harmonisation
channel is the second lever and matters much more for deaths than for cases — switching it off drives
the death `still_+4` essentially to zero, which is the clearest statement that the death tail at +2…+4
is *attribution*, not confirmation. The occurrence tilt is almost irrelevant.

---

## 10. Self-check

`python3 reasoning/code/2026-10-06_future-underreporting-full_check.py` → **PASSED (0 failures)**.

- header matches exactly
  `forecast_date,anchor_date,current_week_ending,country,metric,quantity,horizon,horizon_week_ending,lo90,lo80,lo70,lo60,lo50,lo40,lo30,lo20,lo10,median,hi10,hi20,hi30,hi40,hi50,hi60,hi70,hi80,hi90`
- **18 rows**, 9 per metric (1 + 4 + 4); exactly the required set of (metric, quantity, horizon)
  keys, no duplicates
- `forecast_date` 2026-10-06, `anchor_date` 2026-10-02 (checked to be the last date of the series),
  `current_week_ending` 2026-10-04 (checked to be the latest Sunday on or before `forecast_date`),
  `country` = DRC on every row
- `horizon` = `0` only for `unreported_this_week` and `+1`…`+4` otherwise; `horizon_week_ending` =
  `current_week_ending + 7k` on every row (2026-10-04, 10-11, 10-18, 10-25, 11-01)
- every value in **[0, 1]** and written to **3 decimal places**
- ordering `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90` on all 18 rows
- coherence identities hold **exactly on every Monte-Carlo draw** (asserted in the model at
  `atol=1e-9`) and within **0.024** on the medians; the check prints each residual
- `still_unreported` non-increasing in *k* and ≤ `unreported_this_week` at **all 19** quantile levels
  for both metrics
- frame reconciles with the in-repo series: anchor 8,442 / 4,080 at 2026-10-02; the laboratory
  identity holds 5 of 5 cohort days; the death split closes 5 of 5; no backlog-dump exceedance
- every current-outbreak figure traces to `data/processed/DRC_numerical_data_daily.csv`,
  `data/processed/DRC_numerical_data_daily_metadata.json`,
  `data/spread-summaries/spread_summary.json`, `data/context-summaries/context_summary.json` or
  `data/npi-summaries/npi_summary.json`; every web input carries a URL and an access date in §1.2

---

## 11. Main uncertainties, ranked

1. **The cut convention** (§2.3, §9): ±4.6 points for cases and ±10.7 for deaths, and this week the
   cut_0 data day (Sat 2026-10-03) is **not observed**. Both known deviations — Nyman's median
   two-day lag to public availability, and the 2 October press carrying the 30 September totals —
   point the same way, so `unreported_this_week` is if anything **understated**.
2. **The delay PMF is constructed, not fitted** (§4.1). It is consistent with the one
   individual-level anchor for this outbreak (§5.5) and sits inside the DRC-EVD literature range,
   but it cannot be validated against realised backfill from this repository, now or later.
3. **The external anchors disagree by a factor of three.** epiforecasts' ~4 d Isiro-based prior
   against Tariq's 1.7 weeks and North Kivu's 11.6 d. The regime factor spans both, which is a large
   part of why the case `still_+4` band runs 0.023–0.106; but the central estimate is a judgement
   that this outbreak's 2026-specific NEJM measurement (mean 7.4 d to *specimen*) rules out the fast
   anchor for the living channel.
4. **Deaths' central estimate rests on the §3.2 identity** and on `w_cte`. Ten exact daily matches
   across two weeks is strong, but if some intra-treatment-centre deaths are in fact entered a day or
   two after the death, the death headline rises further; and `w_cte` has now moved in both
   directions within three weeks (38.7 → 35.9 → 30.8%), so a reversion would pull it back towards
   0.56.
5. **Rebound vs catch-up** (§3.4, §4.3). §3.5 rules out a discrete dump and §3.4 argues the signature
   is contraction, but how much of W40's +17% is W40 occurrences is not settled. If more of it is
   catch-up than assumed, `q` is understated and the +2…+4 late mass with it.
6. **The next harmonisation batch.** One dump of the 26-July size would move the +1…+4 mass sharply;
   `big_batch` bounds it at about +0.02 for cases and +0.04 for deaths on `still_+4`.
7. **Testing contraction cuts both ways.** Falling throughput lengthens the delay for current
   occurrences, but when throughput recovers, active case-finding and re-sampling **surface older
   occurrences**, which lengthens the apparent delay of the cohorts reached back into. The net effect
   on one recent week is modest but signed ambiguously.
8. **Sub-national heterogeneity is averaged away** (§4.6). Haut-Uélé with an all-zero alert table and
   South Kivu transmitting nothing are slow-delay slices inside a national mixture dominated by Ituri
   and North Kivu.
9. **A data-quality artefact worth flagging, which does not affect this forecast.** The
   `national_suspected_cases_in_isolation` column of `DRC_numerical_data_daily.csv` was mis-parsed on
   2026-09-23/24/25 (picking up the laboratory indicator); the metadata resolves those rows in favour
   of the GitHub values. The confirmed-case and confirmed-death columns used here are unaffected and
   reconcile with the SitRep narrative on every day of both weeks.
