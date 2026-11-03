# 2026 Bundibugyo virus disease, DR Congo — combined five-deliverable forecast
### forecast_date 2026-11-03 · information cutoff 2026-11-03T00:00Z · anchor 2026-10-31

One pass, one shared frame, five CSVs. Every number in the CSVs is produced by code under
`reasoning/code/2026-11-03_all-forecast-full_*`; nothing is typed in by hand.

| deliverable | path | rows |
|---|---|---|
| 3.1 Numbers | `forecasts/all/numbers/2026-11-03_full.csv` | 16 |
| 3.2 Turning points | `forecasts/all/turning_points/2026-11-03_full.csv` | 40 |
| 3.3 Spillover | `forecasts/all/spread/2026-11-03_full.csv` | 80 |
| 3.4 Underreporting | `forecasts/all/underreporting/2026-11-03_full.csv` | 6 |
| 3.5 Late reporting | `forecasts/all/future_underreporting/2026-11-03_full.csv` | 18 |

**Code (all under `reasoning/code/`, prefix `2026-11-03_all-forecast-full_`)**

| script | what it does | output |
|---|---|---|
| `_explore.py` | first read of the series; gap/null audit, weekly table, slopes | stdout |
| `_score_prior.py` | scores the five previous rounds against the realised series | `_score_prior.json` |
| `_calibration.py` | turns that score into this round's growth correction | `_calibration.json` |
| `_fit.py` | shared frame, day-of-week factors, NB log-linear trend windows, weights | `_fit.json` |
| `_model.py` | joint Monte-Carlo predictive model → Numbers **and** Turning points | `_draws.json` |
| `_underreporting.py` | 3.4 nowcast and 3.5 backfill from one delay/ascertainment model | `_underreporting.json` |
| `_spread.py` | 3.3 neighbour hazard model | `_spread.json` |
| `_benchmarks.py` | independent benchmarks for the +4 week | `_benchmarks.json` |
| `_sensitivity.py` | re-runs the model moving one judgment call at a time | `_sensitivity.json` |
| `_write_csv.py` | writes the five CSVs from those JSONs | the 5 CSVs |
| `_coherence.py` | the Step-4 reconciliation arithmetic | `_coherence.json` |
| `_validate.py` | structural and coherence self-check on the written CSVs | stdout |

> **Two environment notes.** (i) `scripts/bdbv2026_validate_all.py` is hard-wired to the
> 2026-07-28 round (its own `FORECAST_DATE`/anchor, a two-country spec with 12- and 36-row
> underreporting files, Kenya rather than Uganda in the neighbour list). It does not apply
> here, so the equivalent check for this round's spec is `_validate.py`; its output is §11.
> (ii) **scipy is not installed in this environment** (only numpy). Two functions that the
> previous round took from scipy are therefore implemented here in numpy and unit-tested:
> `gammaln` in `_fit.py` (via `math.lgamma`), and the regularised lower incomplete gamma
> `gammainc_P` in `_underreporting.py` (series for x < a+1, Lentz continued fraction
> otherwise), checked against the closed forms P(1,x)=1−e^−x and P(2,x)=1−(1+x)e^−x at
> eight points; max |error| **7.8 × 10⁻¹⁶**, printed on every run.

---

## 1. Sources

### 1.1 Current-outbreak counts — in-repo only

* **`data/processed/DRC_numerical_data_daily.csv`** — the reference national series.
  163 dated rows 2026-05-14 → **2026-10-31**; 161 carry a case value and 160 a death value.
  **Anchor 2026-10-31: 10 467 confirmed cases, 5 103 confirmed deaths**, 2 824 recovered,
  980 suspected in isolation. `anchor_date` is the latest date ≤ cutoff on which the series
  reports either cumulative confirmed cases or deaths; here both are reported on 2026-10-31.
  * Rows exist but are **null for 2026-10-07 and 2026-10-08** (both columns) and
    **null for deaths only on 2026-10-30**. Eight calendar days before 2026-08-06 have no
    row at all. All are handled as **exposure intervals**, never interpolated: the deaths
    series therefore carries a 2-day interval 2026-10-29 → 2026-10-31 (+77, 38.5/day,
    squarely in line with the surrounding days). **Change from the previous round:** cases
    and deaths no longer share an observation grid, so `_explore.py` and `_fit.py` index
    every series on its own dates (`_fit.py` already did; `_explore.py` was rewritten).
* **`data/processed/DRC_numerical_data_daily_metadata.json`** — provenance. The anchor row
  comes from the `insp_fallback` block, INSP **SitRep N°170** for 31 October 2026
  (`https://insp.cd/sitrep-n170-mve-bdbv-31-10-2026/`,
  `…/final_draft_SitRep_MVE_RDC_N_170_31-10-2026.pdf`), values 10 467 / 5 103 / 2 824 / 980.
  The GitHub mirror (`INRB-UMIE/BDBV2026-Data`) stops at 2026-10-29 (10 351 / 5 026), which
  is why the fallback was needed.
* **`data/processed/uganda/numerical_data_uganda_cases.csv`** and
  `…_numerical_values.csv` — Uganda's cases in this outbreak: **20 cumulative confirmed
  (15 imported, 5 local), 2 deaths**, series 2026-05-15 → 2026-07-28, **no new confirmed
  case after 2026-06-21**. Used only in 3.3.
* **`data/spread-summaries/spread_summary.json`** (92 geography records, to 2026-11-01) —
  the DRC national record reproduces INSP SitReps N°166–N°170 day by day and is the source
  of the province-by-province split of new confirmations used in 3.3, of the affected-zone
  counts, and of the harmonisation fact in §2.3.
* **`data/context-summaries/context_summary.json`** (349 records, to 2026-11-01),
  **`data/npi-summaries/npi_summary.json`** (226, to 2026-11-01),
  **`data/pharma-summaries/pharma_summary.json`** (158, to 2026-11-01) — daily INSP and
  Africa CDC operational detail: the laboratory/positivity line, the community-vs-facility
  split of confirmed deaths, safe-burial and swab performance, the strikes and security
  incidents, the vaccination and trial state, Uganda's new border measures.
* **`data/web_research/`** — `flexible_summary.json` (322), `other_findings_summary.json`
  (102), `effectiveness_summary.json` (130), `acceptance_summary.json` (171), to 2026-11-03.
* **`data/raw/bdbv2026_mobility_data/`** and `data/processed/README_bdbv2026_mobility_data.md`
  — the only *measured* cross-border movement in the repository:
  `processed/cross_border__poe_passengers__static.csv`, seven DRC→Uganda points of entry
  carrying **4 357 passengers/day** (Kamango/Busunga 1 308, Mutwanga/Mpondwe 1 047,
  Mahagi/Goli 593, Aru/Vurra 566, Ariwara/Odramacaku 448, Boga/Ntoroko 264,
  Binza/Busanza 131), retrieved 2026-05-18. Static; no PoE table exists for any other
  neighbour, which is recorded as an unassessed driver in §6.5.
* **`forecasts/all/*/2026-09-29_full.csv` … `2026-10-27_full.csv`** and
  **`reasoning/2026-10-27_all-forecast-full.md`** — the five previous rounds, scored in §2.
  (`prior_forecasts/` is not mounted in this container; the previous rounds are read from
  `forecasts/all/` in the repository itself.)

### 1.2 Method, parameter and context inputs from the web (cited; no count taken from them)

All are held in the repository's `web_research` summaries with their URLs and dates, and
are used for method, parameters and qualitative context only.

* **Virological.org, INRB Kinshasa with Africa CDC, Gates Foundation and partners,
  "Reproduction number of the 2026 Bundibugyo virus disease outbreak over time",
  update posted 25 October 2026** (`flexible_summary.json`, topic "phylodynamic
  reproduction number, update to 5 October 2026 genomes";
  `https://virological.org/t/reproduction-number-of-the-2026-bundibugyo-virus-disease-outbreak-over-time-phylodynamic-estimates-from-genomes-collected-up-to-6-september-2026/1047`).
  Delphy 1.4.1 on 838 BDBV genomes collected 2 May – 5 October 2026 (817 DRC, 20 Uganda,
  1 medevac in Germany; 90% from seven Ituri health zones). Periods: P1 (pre-declaration)
  **R = 1.94 (95% HPD 1.57–2.31)**, P2 (15 May–15 Jun) R = 1.27 (1.00–1.56), **P3
  (established response) R = 0.86 (0.73–0.99)**, lowest in August (0.70); a possible
  late-September rise is explicitly *not* established. Generation time **gamma, mean
  15.3 d, SD 9.3 d** (the West African EVD serial interval, as none is estimated for BDBV).
  This is the new independent read this round: it is used (a) as the generation time in the
  NPI-lag argument of §4.6, (b) as a benchmark in §4.9, and (c) as one of the three reasons
  the empirical growth recalibration is shrunk harder in §2.2.
* **medRxiv 2026.07.28.26359159, posted 30 July 2026** (`flexible_summary.json`, "real-time
  forecast model evaluation") — rolling-origin evaluation on this outbreak's own series: a
  Bayesian negative-binomial model **systematically underpredicted**, and a prospective
  quality-gated empirical recalibration raised 80% case coverage from 60.0% → 80.0% at
  7 days and 41.0% → 76.9% at 14 days, and death coverage from 33.3% → 95.6%. The published
  precedent for the empirical recalibration of §2.2.
* **medRxiv 2026.09.29.26364338, posted 5 October 2026** (Institute for Disease Modeling) —
  spatial branching process calibrated to the INSP series: posterior median R0 2.63,
  **infection fatality ratio 0.46**, latest realised Rt 1.11, PCR access 0.60 in
  laboratory-served zones vs 0.29 in unserved zones. Upper CFR anchor in §7.2.
* **EClinicalMedicine, "Bundibugyo virus disease evidence map", published 3 September 2026**
  (`https://pmc.ncbi.nlm.nih.gov/articles/PMC13571551/`) — meta-analysed historical BDBV
  case fatality ratio **32.8% (95% CI 25.8–40.2)** over 29 primary studies and 1 593
  probable or confirmed cases. Lower CFR anchor in §7.2.
* **epiforecasts `BVDOutbreakSize`** (`https://epiforecasts.io/BVDOutbreakSize/stable/`,
  Zenodo record 23588453, 23 October 2026) — a live renewal-process nowcast of true
  outbreak size including unreported infections, linked from WHO's event page. Noted as an
  existing external estimate; **no number is taken from it**.
* **Africa CDC situation reports Nos 153, 154 and 159 (published 26, 27 October and
  1 November 2026)** and **WHO**, via `context_summary.json`, `npi_summary.json`,
  `spread_summary.json` — Uganda's border package (§6.1), Kenya's and Nigeria's clusters,
  the propagation of the Ituri mortality harmonisation (§2.3).
* Underreporting statements: Africa CDC "30 to 40 percent of cases detected" (AP via The
  Canadian Press, 21 August 2026); WHO "two to four times official figures" (STAT/AP,
  22 July 2026); "only about a third" (AP via PBS News, 13 October 2026); *Geographical*,
  26 October 2026, "three to four times". Community-death share statements inside this
  cutoff: AP via CBS19, 27 October 2026, "at least half of recorded deaths occurred among
  people not admitted to treatment centres"; AP via NBC News, 31 October 2026 and The
  Manila Times, 1 November 2026, quoting WHO's Dr Patrick Otim at "about one third …
  outside treatment centres, before testing"; Actualité.cd, 2 November 2026, relaying JED
  and citing WHO's 16 July "about two thirds in communities". The three are mutually
  inconsistent on a comparable denominator, so §7.1 uses INSP's own daily split instead and
  only widens the sd to reflect the disagreement.
* **Independent confirmation of the anchor.** AP copy carried by NBC News (31 October 2026)
  and The Manila Times (1 November 2026) reports Congo's Ebola deaths topping 5 000, and
  AP via CBS19 (27 October 2026) reports the outbreak topping 10 000 cases — both
  consistent with the in-repo series (10 467 / 5 103 on 31 October). Where a web source
  disagrees with the series it is the series that is used; the one live disagreement
  (the harmonised death total of 5 372) is handled explicitly in §2.3 and §4.5.

### 1.3 Safety boundary

Only population-level surveillance quantities, published epidemiological summaries and
forecasting methods are used. No laboratory, sampling, diagnostic, clinical-treatment,
dosing, or protocol detail is sought, stored or reproduced. Where a source mixes such
material with public-health context, only the high-level epidemiological finding is taken —
for example "frontline vaccination in Beni has reached 1 000 of a 7 105 target" and "four
therapeutic or vaccine studies are enrolling in Ituri", with no procedural content, and the
case-management items reported for Kenya are recorded only as "therapeutics are in use in a
nine-case cluster outside DRC", which is the only level at which they bear on a
population-level forecast of DRC counts.

---

## 2. Scoring the previous rounds, and what changed as a result

### 2.1 The score (`_score_prior.py` → `_score_prior.json`)

Every published `type = new` row of the 2026-09-29, 2026-10-06, 2026-10-13, 2026-10-20 and
2026-10-27 rounds is compared with the series as it now stands. The `+1` row is an
anchor-to-horizon bridging interval; `+k ≥ 2` rows are the **7 days ending** `horizon_date`,
and are compared with `cum[h] − cum[h − 7 d]`. Windows that run past the last observation
are scaled by the **day-of-week-neutral** elapsed share and scored only if ≥ 80% elapsed.

```
all 28 scored horizons: mean percentile 82.1, median 84.5, 90% coverage 0.86,
                        median obs/median-forecast 1.220
  cases  : n 14  mean percentile 79.7  90% coverage 1.00  median obs/med 1.210
  deaths : n 14  mean percentile 84.5  90% coverage 0.71  median obs/med 1.289
  +1     : n 10  mean pct 77.1  cov 0.90  med ratio 1.129
  +2     : n  8  mean pct 79.6  cov 0.88  med ratio 1.211
  +3     : n  6  mean pct 87.8  cov 0.83  med ratio 1.342
  +4     : n  4  mean pct 90.8  cov 0.75  med ratio 1.467
```

**The immediately preceding round (2026-10-27).** Its `+1` window 2026-10-25 → 2026-11-01 is
88% elapsed for cases and 87% for deaths at this cutoff:

| metric | published +1 median, scaled | observed (7 d to 10-31) | ratio | percentile |
|---|---|---|---|---|
| cases | 487 | **503** | 1.033 | 61.9 — inside |
| deaths | 257 | **262** | 1.019 | 57.0 — inside |

That round was the **first to carry the empirical growth recalibration** (+2.265 %/wk). It
landed close to the middle of its own band for both metrics. Its turning-point `+1` call
for cases set `W_now` = 509/wk against a realised 503 (ratio 0.988) — `continued_trend`,
which it gave 0.62. For deaths it set `W_now` = 280/wk against a realised 262 (ratio 0.936),
i.e. inside the `continued_trend`/`plateau` region it had weighted most heavily; it had put
0.27 on `peak_decline`, which did not materialise as a *sustained* decline.

Its spillover call was again borne out: ANY_NEIGHBOUR imported at +1 was 0.075 and Uganda
0.057; **no land-border neighbour reported a confirmed BDBV case in the week**. The only
movement outside DRC was in non-neighbours — Kenya stayed at nine confirmed cases with no
new case up to 1 November, and Nigeria's single imported case was medevaced to Switzerland
on 26 October (Switzerland therefore appears in `spread_summary.json` as "active" from a
medevac, and is correctly **not** a neighbour row).

**The one calibration failure is deaths coverage.** 90% coverage was 1.00 for cases but
**0.71 for deaths**, and every one of the four deaths misses was **above hi90**. That is the
single most important fact in the score and it drives the structural change in §4.5.

### 2.2 Turning the score into a correction (`_calibration.py`)

Regressing `log(observed / published median)` on weeks from each round's anchor to that
window's **centre**, with round fixed effects (which separate each round's *level* bias from
the *within-round growth* bias that carries over to a new anchor):

| metric | n | pooled a | pooled b (/wk) | **within-round b (/wk)** | R² |
|---|---|---|---|---|---|
| cases (5 rounds) | 14 | +0.0578 | +0.0740 | **+0.0440** | 0.87 |
| deaths (5 rounds) | 14 | +0.0570 | +0.1014 | **+0.1004** | 0.71 |

Round level intercepts, cases: 2026-09-29 **+0.213**, 10-06 +0.125, 10-13 +0.086,
10-20 −0.029, **10-27 +0.007**. Deaths: +0.119, −0.002, +0.061, +0.103, **−0.038**.

The applied slope is fitted on the **four pre-correction rounds only** (`+0.0440` cases,
`+0.1004` deaths), because the 2026-10-27 round's published medians already contain
+2.265 %/wk and pooling its residual into the estimate of *further* correction needed would
double-count.

**`CALIB_SHRINK` is cut 0.45 → 0.35**, for three reasons that are all new inside this cutoff:

1. the 2026-10-27 round, the first that carried the correction, came in at percentile 61.9
   (cases) and 57.0 (deaths) on `+1` — the correction removed most of the bias and a larger
   one is not indicated;
2. the four pre-correction rounds all anchored inside the 2026-09-26 trough (395 cases/week)
   and the recovery from it to ~505/week, so much of their measured slope bias is *that
   episode*, not a permanent property of the estimator; the series has since gone flat
   (477, 509, 503);
3. the independent phylodynamic estimate for the established-response period is
   **R = 0.86 (95% HPD 0.73–0.99)**, i.e. below one, which argues against adding much growth
   on top of an already-flat fit.

What is applied:

* **Growth: `cases_growth_shift = 0.35 × 0.0440 = +0.0154 /week`** (cap ±0.045).
* **Level: NOT applied** (`cases_level_log_shift = 0.0`). The case round intercepts fall
  monotonically to +0.007 at the last round: the level estimator is already unbiased.
* **Deaths beyond cases:** `0.35 × (0.1004 − 0.0440) = 0.0198 /wk`, capped at
  `DC_DRIFT_CAP_WK = 0.020` (the ratio drift actually realised: the weekly death:case ratio
  slope over the last four anchor-aligned weeks is +2.0 %/wk) and then halved by
  `DC_DRIFT_HALVING = 0.50` → **+0.99 %/week** of drift in the reported death:case ratio.

### 2.3 The new fact this round — the Ituri mortality harmonisation

`spread_summary.json` reproduces INSP's own national cumulative line for each SitRep:

| SitRep | data of | cumulative confirmed cases | cumulative confirmed deaths | case fatality |
|---|---|---|---|---|
| N°167 | 28 Oct | 10 274 | 4 992 | 48.6% |
| N°168 | 29 Oct | 10 351 | 5 026 | 48.6% |
| **N°169** | **30 Oct** | **10 414** | **5 372** | **51.6%** |
| N°170 | 31 Oct | 10 467 | **5 103** | 48.8% |

N°169 states that its totals "incorporate a data-harmonisation exercise carried out on
29 October 2026 for Ituri Province, affecting 97% of its health zones and raising its
cumulative death count from 3 436 to 3 750" (+314). Africa CDC carried the revision into its
continental brief of **1 November 2026**. N°170, the next day, published **5 103** — which is
exactly the pre-harmonisation basis (5 058) plus that day's 45 confirmed deaths. The
in-repo series records a **null** for deaths on 2026-10-30 and 5 103 on 2026-10-31.

So the harmonised basis was published once and withdrawn. Three consequences, all handled
explicitly rather than hidden:

* the **anchor stays at 5 103**, the in-repo series value (data discipline: the series is
  the reference for all counts);
* 5 372 − 5 103 = **269** is an *announced but un-banked* retrospective addition to the
  reported confirmed-death series, and §4.5 prices it as a dated one-off step with
  `P_HARMON_STEP = 0.30`;
* it is **not** underreporting (3.4), because it concerns deaths that will probably be
  reported, and it is **not** in the 3.5 cohort either, because it backfills *old* cohorts
  rather than the week to 2026-11-01. What it does update in 3.5 is the share of deaths
  that reach the series only through a later reconciliation (§8.1).

This is also the direct remedy for the one calibration failure in §2.1: a 30% chance of a
+269 step is exactly the kind of upper-tail mass whose absence put four deaths observations
above hi90.

---

## 3. Current state — the read that drives everything

### 3.1 Seven-day windows ending on the anchor weekday (Saturday)

| week ending | confirmed cases | confirmed deaths | deaths : cases | recovered |
|---|---|---|---|---|
| 2026-09-12 | 596 | 300 | 0.503 | 164 |
| 2026-09-19 | 472 | 224 | 0.475 | 167 |
| 2026-09-26 | 395 | 202 | 0.511 | 191 |
| 2026-10-03 | 477 | 213 | 0.447 | 159 |
| 2026-10-10 | 434 | 222 | 0.512 | 127 |
| 2026-10-17 | 477 | 225 | 0.472 | 174 |
| 2026-10-24 | 509 | 280 | 0.550 | 140 |
| **2026-10-31** | **503** | **262** | **0.521** | 154 |

Log-slopes of the weekly counts:

| window | cases | deaths |
|---|---|---|
| 3 weeks | +2.65 %/wk | +7.61 %/wk |
| 4 weeks | +5.08 %/wk | +7.16 %/wk |
| 5 weeks | +2.66 %/wk | +6.46 %/wk |
| 8 weeks | −0.40 %/wk | +0.63 %/wk |
| 10 weeks | −1.40 %/wk | −0.75 %/wk |

Day-of-week-neutral rates at the anchor: cases 71.86/day over 7 d, 72.29 over 14 d, 70.90
over 21 d, 68.68 over 28 d; deaths 37.43, 38.71, 36.52, 35.32. The honest summary is a
**plateau around 480–510 confirmed cases a week**, with a short-window tilt up that the
longer windows do not confirm, and a death count that rose four weeks running and then fell
back (280 → 262). The realised five-week log sd of weekly counts is now **U_cases = 0.063**
(it was 0.099 at the previous anchor — the last five weeks are unusually tight) and
**U_deaths = 0.118**.

### 3.2 The series *is* the daily laboratory positives line — checked again

`context_summary.json` and `spread_summary.json` carry INSP's daily national laboratory
line. For the five days 27–31 October: samples analysed 474, 488, 430, 439, 421 with
positives 52, 78, 77, 63, 53 (positivity 11.0%, 16.0%, 17.9%, 14.4%, 12.6%). The series'
own daily increments for those report days are **52, 81, 77, 63, 53**. Four of the five
match exactly; 28 October differs by 3 (INSP's own "78 new confirmed cases" line and its own
cumulative 10 274 differ by 3 that day — an internal inconsistency in the source, recorded
here and not resolved).

Two things follow, both important downstream:

1. **There is no standing laboratory backlog.** Confirmations enter the same day's SitRep,
   which is why §8 puts the recoverable delay in the *field* legs (alert → investigation →
   sampling) rather than the laboratory leg, and why §4.5 prices a *reconciliation* release
   rather than a laboratory catch-up.
2. **Testing eased slightly while positivity eased slightly.** 450.4 samples/day at 14.3%
   over 27–31 October, against 484.5/day at 15.4% over 19–24 October. A 7% fall in testing
   with a 1.1-point fall in positivity is a mildly soft signal, not a testing artefact in
   either direction. Suspected cases in isolation: 1 052, 1 101, 1 002, 980 over 28–31
   October against ~900–1 130 through the month — flat.

### 3.3 Where it is coming from

INSP's own daily province split of **new** confirmed cases, 28–31 October (SitReps N°167–170):

| province | 28 Oct | 29 Oct | 30 Oct | 31 Oct | total | share |
|---|---|---|---|---|---|---|
| Ituri | 40 | 28 | 34 | 32 | 134 | 49.4% |
| North Kivu | 30 | 45 | 25 | 18 | 118 | 43.5% |
| Haut-Uélé | 6 | 3 | 4 | 3 | 16 | 5.9% |
| Tshopo | 2 | 1 | 0 | 0 | 3 | 1.1% |
| **total** | **78** | **77** | **63** | **53** | **271** | |

Geography at the anchor: **67 of 178 health zones (37.6%) affected in eight provinces** —
Ituri 28/36, North Kivu 17/34, Haut-Uélé 7/13, Tshopo 7/23, Bas-Uélé 4/11, South Kivu 1/34,
Sud-Ubangi 1/16, Nord-Ubangi 2/11 — and 246 of 3 104 health areas (7.9%). **No new health
zone was affected in the 24 hours of 29, 30 or 31 October**, the first three-day pause in
some time. The one new entry inside the week is **Yakoma (Nord-Ubangi)**, which appears in
the cumulative table of N°167 with three cases and takes the province from 3 to 6 confirmed
cases and from 1 to 2 affected zones. Urban transmission continues in the four Kisangani
health zones of Tshopo (Makiso-Kisangani 37 cases, Kabondo 20, Mangobo, Tshopo 5). WHO's
most recent published 21-day trend analysis in the repository is still the one for
19 October (largest increases Mandima +148.3%, Mambasa +275.0%, Mabalako +113.6%,
Oicha +64.7%, Beni +22.8%); no newer one is held inside this cutoff.

### 3.4 What pulls each way inside the four-week window

**Up.** Nosocomial and containment failures continue: two confirmed cases remain absconded
at Bafwasende and a building of its treatment centre was burned down in the night of 30–31
October; a confirmed patient escaped isolation at HGR Wapinda (Nord-Ubangi, which has
neither a treatment centre nor an isolation facility); three of Ituri's four validated live
alerts at the Bela point of control (Mandima) refused transfer on 30 October, so only one
reached a treatment centre. Only **220 of 494 investigated suspected cases (45%) were
transferred** to a transit or treatment centre on 31 October. North Kivu's treatment and
transit centres are at **87.3% occupancy (358 of 410 beds)** with **143 of 501 patients cared
for outside them**. Contact follow-up is **86.6% nationally** and below 80% in North Kivu
(79.3%, 66.2% at Beni), Haut-Uélé (79.4%) and Tshopo (73.0%). Safe burials are incomplete
everywhere (Ituri 66 of 91 expected, 13 swab failures; North Kivu 58 on 79 alerts with 48
postponed, 38 at Beni). Traveller volumes through the monitored crossings rose from 286 879
(25 Oct) to **318 649 (30 Oct)**.

**Down.** The North Kivu package of 13 measures has been in force since 19 October and
nothing inside this cutoff reports it lifted; North Kivu is ~43.5% of new confirmations.
Ituri's treatment centres are at only 37% occupancy after 88 admissions against 101 exits,
which is consistent with falling pressure there. Free-of-charge care was launched in four
priority Ituri health zones (Bunia, Mongbwalu, Nyankunde, Rwampara). Positivity fell to
12.6% on 31 October. No new health zone in three days. 21 patients were declared cured on
31 October.

**Down, but on *reporting* rather than transmission.** An open strike of health personnel
with assaults on the teams in Tshopo (contact follow-up 73.0%, the country's lowest three
days running); the Kasenyi treatment centre (Ituri) transmitting no case-management data on
30 and 31 October because its providers are on strike; Bas-Uélé providers on strike with
PK12 Isiro and PK25 Koteli threatening to follow; Nord-Ubangi's alert data carried as "not
available" on both 29 and 30 October; Sud-Ubangi with the lowest screening coverage in the
country (85%) and its Zongo control point not operational.

---

## 4. Deliverable 3.1 — Numbers

### 4.1 Trend: Bayesian model average over seven windows, each shrunk toward flat, then recalibrated

`_fit.py` fits, for each look-back window W ∈ {14, 21, 28, 35, 42, 56, 70} days, a
negative-binomial log-linear model on the **interval** increments,
E[y_i] = exp(a + b t_i) · E_i, where E_i is the window's day-of-week **exposure** (so the
2026-10-07/08 nulls, the deaths-only null of 2026-10-30 and the pre-August gaps enter as
longer intervals, never as interpolated days). Day-of-week factors are estimated on 1-day
increments since 2026-08-06 and shrunk 70% toward 1 (cases: Mon 0.983, Tue 0.957, Wed 1.052,
Thu 0.972, Fri 1.023, Sat 1.019, Sun 0.994). The 2026-07-22 reconciliation (+369 cases,
+236 deaths in one day) is excluded from every window. Estimated NB dispersion on the last
56 days: k_cases 31.9, k_deaths 38.3.

Case fits at the anchor (`_fit.json`), with normal–normal shrinkage toward 0 at
`GROWTH_PRIOR_SD_WK = 0.060`:

| window | raw growth %/wk | se %/wk | weight | shrunk %/wk |
|---|---|---|---|---|
| 14 d | −11.91 | 9.87 | 0.081 | −3.21 |
| 21 d | −3.28 | 5.38 | 0.202 | −1.82 |
| 28 d | +1.69 | 3.68 | 0.150 | +1.22 |
| 35 d | +1.74 | 2.53 | 0.153 | +1.47 |
| 42 d | +3.89 | 1.92 | 0.124 | +3.53 |
| 56 d | −0.67 | 1.24 | 0.149 | −0.64 |
| 70 d | −1.36 | 0.89 | 0.142 | −1.33 |

Weights are half equal and half a softmax of each window's log-likelihood on the most recent
21 days. The weighted mean of the shrunk slopes is **−0.063 %/week** — essentially flat, and
*lower* than last round's +0.74 %/wk because the last two weeks (509, 503) ended the
recovery. **Plus the empirical recalibration of §2.2, +1.539 %/week.**

**Central weekly growth of reported confirmed cases: gC = +1.48 %/week.**
Posterior sds are inflated by `GROWTH_SE_INFLATE = 1.45`.

For context, the deaths series' own BMA slope is +2.90 %/wk — it is *not* used as a free
trend (see §4.4).

### 4.2 Level

`L0` is a blend of three day-of-week-neutral per-day estimators at the anchor:

```
L0 = 0.40 × BMA intercept (69.23/day) + 0.35 × 7-day rate (71.86/day) + 0.25 × 14-day rate (72.29/day)
   = 70.91 cases/day  =  496.4 confirmed cases/week
```

against an observed 503 in the week to the anchor. Multiplicative uncertainty
`LEVEL_LOG_SD = 0.055`. No calibration level shift is applied (§2.2).

### 4.3 Simulation

400 000 paths over the 29 days 2026-11-01 → 2026-11-29 (`_model.py`, seed 20261103):

* per-path growth drawn from the BMA mixture **plus the calibration shift**, plus a daily
  random walk (`GROWTH_RW_SD_DAY = 0.0075`);
* a one-off regime step somewhere in the window (`P_REGIME_STEP = 0.33`, sd 7.5 %/wk);
* a shared daily reporting-activity multiplier (`SHARED_DAY_LOG_SD = 0.055`) applied to both
  metrics, which reproduces their observed same-day co-movement on the SitRep;
* day-of-week factors; negative-binomial observation noise;
* `+1` covers days 1…8 (an 8-day bridging interval, because the anchor is a Saturday and the
  first horizon Sunday is 2026-11-08); `+2…+4` are the three following 7-day windows.
  Asserted in code: the day counts per window are exactly [8, 7, 7, 7].

### 4.4 Deaths are modelled as cases × a mean-reverting death:case ratio

On the 13 clean anchor-aligned weeks the weekly log death:case ratio has an AR(1)
coefficient near zero and a log sd of 0.074 — about what pure counting noise on ~500 cases
and ~260 deaths a week already produces. So λ_D(d) = λ_C(d) × ρ(d), with log ρ an
Ornstein–Uhlenbeck path:

```
log ρ(d) = log ρ̄ + (log ρ₀ − log ρ̄)·exp(−φ d/7) + δ·d
ρ₀ = 0.5367   (0.40 × BMA ratio 0.5516 + 0.35 × 7-day ratio 0.5209 + 0.25 × 14-day ratio 0.5356, in logs)
ρ̄ = 0.5096   (13-week anchor-aligned geometric mean, log sd 0.0743), drawn with sd 0.035
φ  ~ U(0.35, 1.60) per week
δ  ~ N(+0.0099, 0.015) per week — the capped, halved calibration drift of §2.2
```

ρ₀ − ρ̄ is much smaller this round (0.537 vs 0.510) than last (0.538 vs 0.505 at a higher
anchor week), so the reversion transient is milder. Median reported death:case by horizon:
0.544, 0.532, 0.532, 0.534.

### 4.5 Reporting-layer events priced into the window

| event | probability | size | where |
|---|---|---|---|
| strike already running at the anchor | `P_STRIKE_RUNNING = 0.55` | 4.5 ± 3.0% loss, 1–2 weeks, 50% caught up after | week +1 |
| a further stoppage later | `P_STRIKE_NEW_LATER = 0.25` | same | weeks +2/+3 |
| backlog / reconciliation release (cases and deaths) | `P_BACKLOG = 0.15` | +12 ± 6% | any one week |
| **Ituri mortality harmonisation step (deaths only)** | **`P_HARMON_STEP = 0.30`** | **+269 × lognormal(0, 0.30)**, one week, arrival weights (0.40, 0.27, 0.20, 0.13) | any one week |

The strike loss is cut from 6.0% to 4.5%: what is actually struck is Tshopo and Bas-Uélé
(together ~1.5% of new confirmations over 28–31 October) plus one of Ituri's 29
case-management structures, and the previous round priced 6% for its week +1 against a
realised fall of 1.2% (509 → 503). Resulting mean weekly multipliers:
**0.979, 0.993, 1.010, 1.006**.

**The harmonisation step** is the structural addition this round. It is added to new deaths
in the week it lands, *after* the negative-binomial draw, and never flows through ρ — it is
a reporting-basis revision, not transmission and not a change in severity. Because
P = 0.30 < 0.5, no step sits on the median path: the medians stay anchored on the in-repo
series, and the step shows in the upper quantiles. Realised arrival probabilities:
P(step in week k) = 0.120, 0.081, 0.060, 0.040; P(step by +k) = 0.120, 0.201, 0.261, 0.300.

### 4.6 Intervention effects: assessed, and the pharmaceutical one set to zero

* **Non-pharmaceutical, included.** The North Kivu package of 13 measures (in force since
  19 October, open-ended; gatherings, concerts, nightclubs, sports and political
  demonstrations suspended, funerals capped, four passengers per vehicle) is given
  `P_NPI_TRANSMISSION = 0.45` of a `NPI_GROWTH_EFFECT = 1.5 %/week` reduction in growth,
  starting from **day 7** (2026-11-07). The lag argument now uses the phylodynamic
  generation time of **15.3 days** plus the onset-to-report delay of §8 (median mean 9.7 d
  for cases): a transmission change on 19 October begins to bend the *reported* curve from
  roughly 4–13 November. North Kivu carried 43.5% of new confirmations over 28–31 October.
* **Pharmaceutical, assessed and set to ZERO** (`PHARMA_GROWTH_EFFECT = 0.0`). No vaccine or
  therapeutic is approved against Bundibugyo virus. Ervebo use remains frontline-only and
  research/compassionate: at the anchor Ituri had vaccinated a cumulative **2 448** frontline
  people, Beni **1 000 of a 7 105 zonal target (14.1%)** with 1 600 of 2 600 doses remaining
  and the ultra-cold chain only just installed, Haut-Uélé's campaign stopped on 27 October
  after the Isiro cold-chain generator failed, and Bas-Uélé's compassionate vaccination
  **ended** on 30 October at 1 943 of 13 202 targeted (14.7%) with its ultra-cold-chain units
  still not commissioned. Four studies (Partners, EBO-PEP, Oracle, Tumaini, plus the BRAVO
  observational study) are enrolling, with no efficacy result against Bundibugyo virus
  inside the cutoff. A few thousand frontline vaccinations against ~500 confirmed cases a
  week cannot move the reported counts inside four weeks. Zero mean is the honest call and
  the bands already span it.

### 4.7 Ascertainment inside the window

The Numbers forecast **reported** counts, so ascertainment enters only as *drift*:
`ASCERT_DRIFT_MEAN_DAY = 0.0`, `ASCERT_DRIFT_SD_DAY = 0.0020` — **stable ascertainment
assumed**, symmetric ±1.4 %/week band at 1 sd. Up: free-of-charge care launched in four
priority Ituri health zones; 98% of 272 771 travellers screened nationally; Bas-Uélé's
active case search covering 95.1% of its structures. Down: the Tshopo, Kasenyi and Bas-Uélé
strikes; Nord-Ubangi absent from the alert table two days running; Sud-Ubangi's 15%
screening refusals and non-operational Zongo control point; contact follow-up at 86.6% and
falling in three provinces; testing volume down 7%.

### 4.8 Result (medians; all nineteen quantiles are in the CSV)

| metric | type | +1 (8 d, 11-08) | +2 (11-15) | +3 (11-22) | +4 (11-29) |
|---|---|---|---|---|---|
| cases | new | **560** [90%: 466–668] | **503** [396–630] | **516** [380–688] | **519** [351–744] |
| cases | cumulative | **11 027** [10 933–11 135] | **11 532** [11 360–11 726] | **12 051** [11 773–12 372] | **12 572** [12 147–13 083] |
| deaths | new | **304** [246–590] | **268** [205–510] | **276** [198–471] | **279** [184–453] |
| deaths | cumulative | **5 407** [5 349–5 693] | **5 687** [5 576–6 015] | **5 984** [5 798–6 340] | **6 285** [6 006–6 692] |

As weekly-equivalent rates (dividing the 8-day +1 window by its day-of-week exposure of
7.994): cases **490, 503, 516, 519** per week against `W_now` = 496; deaths **264, 268, 276,
279** against `W_now` = 266. The +1 dip is the strike; thereafter the +1.48 %/wk trend
carries, less the NPI effect from day 7.

**Interval width.** For **cases** the 90% width of `new` goes 202 → 234 → 308 → 393 (as a
share of the median 0.36 → 0.47 → 0.60 → 0.76). Three things widen it with horizon: trend
uncertainty compounds linearly in log space, the growth random walk accumulates as √days,
and the one-off regime step has more room to act. The negative-binomial observation noise is
the only component that does *not* grow, and the +1 window is additionally the narrowest in
relative terms because it is 8 days rather than 7, so observation noise averages over more
days.

For **deaths** the relative width of `new` *falls* with horizon (1.13 → 1.14 → 0.99 → 0.96)
— the opposite of cases — and that is entirely the harmonisation step: its arrival
probability in week k declines 0.120 → 0.040, so the upper tail it creates shrinks faster
than the trend uncertainty grows. The cliff between hi70 (368) and hi90 (590) at +1 is the
boundary of that 12% mixture branch and is genuine, not an artefact. The **cumulative**
deaths width, by contrast, grows normally (344 → 439 → 542 → 686), because the *cumulative*
probability that the step has landed rises to 0.30.

**Joint distribution, not added quantiles.** `new` and `cumulative` come from the *same*
paths: on every path cumulative = anchor + Σ new. At +1 this makes cumulative quantile =
anchor + new quantile exactly (verified at all 19 levels for both metrics in `_validate.py`);
at +2…+4 it does not, and the CSV's cumulative +2 90% upper of 11 726 is correctly **less**
than 11 135 + 630 = 11 765, because the paths that deliver a high +1 are not the paths that
deliver a high +2. Cumulative quantiles are ≥ anchor and non-decreasing across horizons at
every level.

### 4.9 Sanity checks against independent benchmarks (`_benchmarks.py`)

For the week to **2026-11-29** (+4):

| benchmark | cases | deaths |
|---|---|---|
| last week persists | 503 | 262 |
| mean of the last three weeks | 496 | 256 |
| 3-week trend extrapolated | 562 | 359 |
| 4-week trend extrapolated | 621 | 352 |
| 8-week trend extrapolated | 495 | 269 |
| phylodynamic R = 0.86 (Tg 15.3 d) | 378 | 197 |
| phylodynamic R = 0.73 (HPD low) | 277 | 144 |
| phylodynamic R = 0.99 (HPD high) | 494 | 257 |
| **this forecast (median)** | **519** | **279** |
| **this forecast (90% band)** | **351–744** | **184–453** |

The median sits between persistence and the 3-week trend, below both short-window
extrapolations and above all three phylodynamic benchmarks. **The one genuine tension is at
the bottom:** the R = 0.73 HPD-low benchmark (277 cases) sits *below* our lo90 of 351. That
is deliberate. The phylodynamic estimate is built on genomes to 5 October, 90% of them from
seven Ituri health zones, and the authors caution that estimates near the last genome date
are unreliable; an R of 0.73 sustained would already have roughly halved the reported weekly
count relative to late September, and the reported series instead went 477 → 509 → 503. We
forecast the **reported** series, and the reported series has not fallen. The R = 0.86
central benchmark (378) is comfortably inside our 90% band.

`_sensitivity.py` moves one judgment call at a time (60 000 draws each; a BASE re-run at the
end reproduces BASE exactly, confirming no leakage between variants). Deviation of the
**+4 new** median:

| variant | cases | deaths |
|---|---|---|
| no calibration correction | −5.6% | −5.4% |
| full calibration (shrink 1.0, +4.40 %/wk) | +11.4% | +11.5% |
| previous round's shrink 0.45 (+1.98 %/wk) | +1.7% | +1.8% |
| growth prior sd 0.040 / 0.090 | +0.2% / −0.2% | +0.4% / +0.0% |
| level all on the 7-day rate / all on the BMA intercept | +1.3% / −2.3% | +1.4% / −2.2% |
| NPI effect certain at 3 %/wk / no NPI effect | −6.0% / +1.9% | −5.8% / +2.2% |
| no strike / strike certain and twice as deep | +0.0% / +0.2% | +0.4% / +0.4% |
| ρ pinned at the anchor / ρ snaps back (φ 2–4) | +0.0% / +0.0% | +5.0% / +0.0% |
| no death:case drift / uncapped 4.0 %/wk drift | +0.0% / +0.2% | −3.2% / +12.2% |
| ascertainment drift sd doubled | +0.2% | +0.4% |
| backlog twice as likely | +0.4% | +0.4% |
| **no harmonisation step (P = 0)** | +0.0% | **−1.1%** |
| **harmonisation step at P = 0.60** | +0.0% | **+1.4%** |
| **harmonisation step certain (P = 1)** | +0.0% | **+3.2%** |

The calibration correction and the NPI effect are the two largest levers on the centre. The
harmonisation step moves the **median** by only −1.1% to +3.2% across its whole plausible
range, which is the behaviour intended: it is an upper-tail object, not a centre shift.

---

## 5. Deliverable 3.2 — Turning points

### 5.1 Current dynamics, on **new** counts only (never cumulative)

* **New confirmed cases.** Weekly: 477 → 434 → 477 → 509 → **503**. Three-week log slope
  **+2.65 %/wk**, four-week +5.08 %/wk, five-week +2.66 %/wk, eight-week −0.40 %/wk. The
  day-of-week-neutral daily rate is 71.86/day over 7 days, 72.29 over 14 and 68.68 over 28,
  i.e. the short and medium rates have converged — the mild upturn of the previous round has
  stalled. Implied doubling time at the model's central +1.48 %/wk is **47 weeks**; at the
  three-week slope, 26 weeks. An Rt proxy at the phylodynamic generation time of 15.3 days,
  Rt ≈ exp(r·T_g), is **1.032** centrally and 1.058 at the three-week slope — just above
  threshold on the reported series, against the genome-based P3 estimate of 0.86. Realised
  five-week log sd of weekly counts, **U_cases = 0.063** (0.099 last round).
* **New confirmed deaths.** Weekly: 213 → 222 → 225 → 280 → **262**. Three-week slope
  **+7.61 %/wk**, five-week +6.46 %/wk, eight-week +0.63 %/wk. The 280 of the week to
  24 October now looks like a single high week rather than a step: 262 is 2.5% above the
  ratio expectation (503 × 0.5096 = 256) against a Poisson sd of ~16, i.e. 0.4 sd. The
  week's death:case ratio, 0.521, is back close to the 13-week geometric mean of 0.5096.
  Realised five-week log sd, **U_deaths = 0.118** — deaths remain the noisier series.

### 5.2 How the probabilities come out of the Numbers distribution

The **same 400 000 paths** that produce §4.8, classified individually; the median is never
classified on its own. For each path and horizon k the window count is converted to a
day-of-week-neutral weekly rate (so the 8-day +1 window is comparable with a 7-day week),
and the net log change at the **endpoint** is

```
r = log( rate_k / W_now ),   W_now = L0 × 7   (cases 496.4/wk, deaths 266.4/wk)
```

The current regime extrapolates as `μ_k = m × centre_k`, centre_k being weeks from the
centre of the anchor week to the centre of window k (1.071, 2.143, 3.143, 4.143), with
**m_cases = +1.48 %/wk** and **m_deaths = m_cases + the ratio drift = +2.47 %/wk**.
Classification, mutually exclusive and exhaustive by construction:

```
continued_trend : |r − μ_k| ≤ b_k
reacceleration  : not continued AND r > μ_k + b_k AND r > +θ_k
peak_decline    : not continued AND r < μ_k − b_k AND r < −θ_k
plateau         : everything else (including up-then-down paths, since r is the endpoint)
```

with `b_k = max(0.105 + 0.022k, 0.90·U)` and `θ_k = max(0.115 + 0.027k, 0.90·U)`. This round
the U floor does not bind for cases (0.90 × 0.063 = 0.057 < 0.105) and binds marginally for
deaths at +1 (0.90 × 0.118 = 0.106 > 0.105). Rounding to 2 dp is repaired so that
`plateau + peak_decline + reacceleration = any_substantial_change` and
`continued_trend = 1 − any_substantial_change` hold exactly in the CSV.

### 5.3 Result

**Cases**

| horizon | μ_k | band b_k | median rate ÷ W_now | P(rate > W_now) | continued | any | plateau | peak_decline | reacceleration |
|---|---|---|---|---|---|---|---|---|---|
| +1 | +1.6% | 0.105 | 0.988 | 0.46 | **0.64** | 0.36 | 0.07 | 0.18 | 0.11 |
| +2 | +3.2% | 0.127 | 1.013 | 0.54 | **0.64** | 0.36 | 0.08 | 0.14 | 0.14 |
| +3 | +4.6% | 0.149 | 1.040 | 0.59 | **0.62** | 0.38 | 0.08 | 0.12 | 0.18 |
| +4 | +6.1% | 0.171 | 1.046 | 0.59 | **0.58** | 0.42 | 0.09 | 0.14 | 0.19 |

**Deaths**

| horizon | μ_k | band b_k | median rate ÷ W_now | P(rate > W_now) | continued | any | plateau | peak_decline | reacceleration |
|---|---|---|---|---|---|---|---|---|---|
| +1 | +2.6% | 0.106 | 0.991 | 0.48 | **0.52** | 0.48 | 0.09 | 0.20 | 0.19 |
| +2 | +5.3% | 0.127 | 1.006 | 0.51 | **0.52** | 0.48 | 0.13 | 0.18 | 0.17 |
| +3 | +7.7% | 0.149 | 1.036 | 0.57 | **0.53** | 0.47 | 0.14 | 0.15 | 0.18 |
| +4 | +10.2% | 0.171 | 1.047 | 0.58 | **0.52** | 0.48 | 0.16 | 0.15 | 0.17 |

**Reading it.**

*Cases.* `continued_trend` is higher than last round (0.64 vs 0.62 at +1) and `plateau` much
lower (0.07 vs 0.12), for a structural reason worth stating plainly: **the current regime is
itself nearly flat** (μ_1 = +1.6%), so a "net near-zero change" outcome *is* a continuation
of the trend and the rules assign it to `continued_trend`. The residual `plateau` mass is
only the narrow annulus between b_k (0.105) and θ_k (0.115) on the downside; it grows to
0.09 by +4 as μ_4 reaches +6.1% and a flat outcome starts to be a real departure. The
downside risk is front-loaded (`peak_decline` 0.18 at +1, driven by the week-+1 strike
suppression) and the upside back-loaded (`reacceleration` 0.11 → 0.19, because a genuine
upward regime shift needs ~2 generation intervals to show through). Because the regimes are
defined on *reported* counts, the +1 `peak_decline` mass is substantially a reporting-dip
probability, not a transmission call.

*Deaths.* `continued_trend` is ~0.52 at every horizon and `reacceleration` is flat at
0.17–0.19 — much higher than last round's 0.06–0.14. **Almost all of that increase is the
Ituri harmonisation step.** The model records the counterfactual directly
(`turning_points_deaths_no_harmon_step` in `_draws.json`): on the 70% of paths with no step,
the deaths regimes would be

| horizon | continued | plateau | peak_decline | reacceleration | median rate ÷ W_now |
|---|---|---|---|---|---|
| +1 | 0.59 | 0.10 | 0.23 | 0.08 | 0.971 |
| +2 | 0.57 | 0.14 | 0.20 | 0.10 | 0.991 |
| +3 | 0.57 | 0.15 | 0.16 | 0.13 | 1.021 |
| +4 | 0.54 | 0.17 | 0.16 | 0.14 | 1.032 |

So of the published `reacceleration` of 0.19 at +1, about **0.11 is the harmonisation step**
and 0.08 is epidemiological. That is the intended behaviour, not a bug: the spec defines the
regimes on the reported series and states that reporting artefacts can legitimately change
them. A +269 one-week addition to a ~266/week base is, on the reported curve of new confirmed
deaths, unambiguously a substantial upward change — and a reader who wants the
transmission-only read has the counterfactual table above.

Non-monotonicity across horizons is expected and permitted: these are point-in-time
probabilities, not cumulative ones.

---

## 6. Deliverable 3.3 — Spillover

### 6.1 The base rate, and the one large new fact

Uganda's last confirmed case in this outbreak was **2026-06-21**
(`data/processed/uganda/numerical_data_uganda_cases.csv`, cumulative stuck at 20; its
outbreak was declared over on 2026-07-28). **No land-border neighbour has reported a
confirmed BDBV case between then and the anchor** — 132 days, **18.857 weeks** — while DRC
ran 395–651 confirmed cases a week throughout.

Two "half events" remain in that window, both importations that crossed or originated in
Uganda and that Uganda did not confirm (the Kenya index case, who transited Kampala by road
on 2 October and flew out of Entebbe on 3 October; Nigeria's index case, who travelled from
Uganda on 3 October and was confirmed in Abuja on 20 October). Inside **this** cutoff, WHO
and Africa CDC report that genomic sequencing shows Nigeria's virus almost identical to
Kenya's index apart from one base pair, which Africa CDC reads as "a similar virus, mutual
infection or a common source". That links the two exportations to each other but still does
not place a confirmed case in a land-border neighbour, so the count stays at
**`OBS_EVENTS = 0.60`**.

```
Gamma(1.2, 9.0) prior on the weekly ANY hazard, updated with 0.60 events in 18.857 weeks
κ_raw = (1.2 + 0.60) / (9.0 + 18.857) = 0.06461 /week
κ     = 1.10 × 0.06461 = 0.07108 /week          (KAPPA_UPLIFT = 1.10, cut from 1.18)
```

**The uplift is cut because Uganda has closed its border to non-essential DRC travel.**
Africa CDC reports on **1 November 2026** that: non-essential travellers who are DRC
nationals entering Uganda are returned to DRC through the nearest point of entry at their
own cost; returning Ugandans with a DRC travel history undergo 21 days of quarantine at
their own cost; travellers with a DRC travel history may not transit Uganda by any means
including chartered flights; passenger locator forms are mandatory with no exemption for
diplomats or UN personnel; a no-fly list applies to contacts of active cases; and screening
at Entebbe and at all land crossings has been intensified, with strengthened community and
health-facility surveillance. Uganda is ~77% of the modelled ANY hazard, so a measure aimed
squarely at that corridor dominates everything else.

Against that, several things push up: **Nord-Ubangi doubled from three to six confirmed
cases** inside the week, with **Yakoma** — directly on the Ubangi facing CAR — appearing for
the first time in the cumulative table on 28 October, in a province that has no treatment
centre and no isolation facility, from which a confirmed patient escaped at HGR Wapinda, and
whose alert data were "not available" on both 29 and 30 October; Bas-Uélé's points of entry
in the health zones bordering Nord-Ubangi and CAR "remain to be trained" and its
control-point reporting is 64–73%; **Sud-Ubangi** reappeared in the national alert table on
30 October with the lowest screening coverage in the country (85% against 97%), 15% of its
travellers refusing screening (23.4% at Akula), its Libenge and Dongo control points not
reporting and its Zongo control point not operational; urban transmission continues in the
four Kisangani health zones; **South Kivu** notified bodies repatriated from Burundi at the
Kavimvira crossing on 28 and 30 October with **no swab taken**, and its Kavimvira, Kalundu
Port and Baraka points of entry have no isolation device at all; traveller volumes rose from
286 879 to 318 649 between 25 and 30 October. Also down: Kenya's cluster reported no new
case up to 1 November, and Mahagi — re-affected on 21 October opposite Goli — has reported
nothing since and stands at five cumulative cases.

### 6.2 Allocation across the nine neighbours

```
λ_i ∝ pressure_i^0.65 × (movement_i × entry_restriction_i)^0.75 × detection_i × exit_leak_i ,  normalised to κ
```

* **pressure_i** = weekly national confirmed cases (**503**, the week to the anchor) ×
  province share (Dirichlet, concentration 120, centred **Ituri 0.480, North Kivu 0.430,
  Haut-Uélé 0.058, Tshopo 0.020, Nord-Ubangi 0.006, Bas-Uélé 0.005, Sud-Ubangi 0.001**, taken
  from the 28–31 October split in §3.3) × the share of that province's cases arising in
  health zones adjoining neighbour i × a relative under-ascertainment adjustment
  (Ituri 1.00, North Kivu 1.10, Haut-Uélé 1.30, **Tshopo 1.55**, Bas-Uélé 2.20,
  Nord-Ubangi 2.60, **Sud-Ubangi 2.30**) that converts reported cases into *true* border
  pressure. A floor of 0.8% of the national weekly count keeps every neighbour non-zero.
* **border shares**, from the active/silent health-zone list in `spread_summary.json`:
  Uganda {Ituri 0.30 (cut from 0.32 — Mahagi has reported nothing since 21 October and
  Ituri's 31 October confirmations were all in inland zones), North Kivu 0.55 (Beni, Oicha,
  Mutwanga, Mabalako, Kalunguta, Kyondo all active 29–31 October)}; South Sudan
  {Ituri 0.10, Haut-Uélé 0.25 (cut from 0.35 — Dungu and Gombari, the zones nearest that
  border, are both *silent*, last cases 18 September and 20 August)}; Rwanda
  {North Kivu 0.06 (cut from 0.08 — none of North Kivu's Rwanda-facing zones is transmitting;
  Goma's only case dates from 25 May and its episode is closed)}; CAR {Bas-Uélé 0.60,
  Nord-Ubangi 0.85, Sud-Ubangi 0.40, Haut-Uélé 0.08, Tshopo 0.05}; Republic of the Congo
  {Nord-Ubangi 0.15, Sud-Ubangi 0.40, Tshopo 0.15}; Burundi, Tanzania, Zambia, Angola: none
  (floor only).
* **movement_i** is measured only for Uganda (§1.1); the other eight are corridor judgments
  (Rwanda 0.45, Burundi 0.25, South Sudan 0.22, Rep. of the Congo 0.16, CAR 0.14,
  Tanzania 0.10, Zambia 0.08, Angola 0.08) and are flagged as unmeasured in §6.5.
* **entry_restriction_i** — new this round — multiplies movement: **Uganda 0.70**, all others
  1.00. It is 0.70 rather than lower because the measures apply at *formal* crossings and the
  documented failure mode of this outbreak is informal movement (the Kenya index case crossed
  Uganda by road undetected on 2 October under screening that was already in place;
  Sud-Ubangi records 15% of travellers simply refusing screening).
* **detection_i** = P(an importation becomes an officially confirmed, reported case):
  **Uganda 0.86** (raised from 0.82 on the new surveillance package), Rwanda 0.80,
  Burundi/Tanzania/Zambia 0.55, Rep. of the Congo and CAR 0.50, Angola 0.45, South Sudan 0.35.
* **exit_leak_i** = P(an infected traveller leaves DRC undetected): CAR 0.95,
  Rep. of the Congo 0.85, South Sudan 0.75, Burundi/Tanzania/Zambia/Angola 0.70,
  Uganda/Rwanda 0.55.
* The **sub-linear exponents** (0.65 on pressure, 0.75 on movement) stop four factors that
  all favour Uganda from putting ~93% of the hazard on one neighbour, which would contradict
  WHO's assessment that CAR is at particularly high importation risk together with Uganda and
  South Sudan.

Resulting mean weekly hazards: Uganda 0.0532, Rwanda 0.0063, South Sudan 0.0039, CAR 0.0027,
Burundi 0.0016, Rep. of the Congo 0.0014, Tanzania 0.0008, Zambia 0.0007, Angola 0.0005.

### 6.3 Local transmission

```
P_local(k) = Σ_{j≤k} P(first import in week j) × P_onward,i × P(onward case confirmed within k−j weeks)
P_onward  : South Sudan 0.40, CAR 0.38, Rep. Congo 0.32, Uganda 0.30, Burundi 0.27, Rwanda 0.26,
            Tanzania 0.22, Zambia 0.20, Angola 0.20
confirm-by-lag : [0.03, 0.20, 0.50, 0.72]
```

Uganda's own experience calibrates `P_onward` (5 of its 20 cases were locally acquired); it
is cut 0.34 → 0.30 because a 21-day quarantine of returnees with a DRC travel history catches
part of an importation before it seeds onward cases. Kenya's cluster calibrates in both
directions: eight secondary cases from one importation, four of the nine Kenyan cases health
workers — but all eight tested positive **while already in quarantine**, so the chain stayed
traceable, and Kenya has reported no new case up to 1 November. `P_local ≤ P_imported` is
enforced path-wise and again on the rounded CSV values.

### 6.4 ANY_NEIGHBOUR and the dependence assumption

The nine hazards share **one common lognormal factor** ζ ~ LN(−σ²/2, σ²) with
`SHARED_FACTOR_LOG_SD = 0.45`, applied to every neighbour's λ before the exponential. The
justification is that the drivers really are common: DRC incidence, regional mobility and the
regional screening posture move together, and the whole region is operating under one Africa
CDC readiness framework. This makes the neighbours **positively dependent**, so ANY sits
strictly inside the Fréchet bounds rather than at the independent product:

| horizon | max_i p_i | **ANY imported** | Σ_i p_i |
|---|---|---|---|
| +1 | 0.052 | **0.068** | 0.071 |
| +2 | 0.100 | **0.131** | 0.136 |
| +3 | 0.145 | **0.188** | 0.198 |
| +4 | 0.188 | **0.241** | 0.259 |

Local transmission: ANY = 0.001 / 0.005 / 0.015 / 0.029, bounded by max 0.001 / 0.004 /
0.011 / 0.021 and Σ 0.009 / 0.012 / 0.019 / 0.031. The bounds are checked on the **rounded**
CSV values in `_write_csv.py` and again in `_validate.py`, because 3-dp rounding of very
small probabilities can otherwise break them.

### 6.5 Full table, and the drivers I could not assess

| neighbour | imported +1…+4 | local +1…+4 |
|---|---|---|
| Uganda | 0.052 · 0.100 · 0.145 · 0.188 | 0.001 · 0.004 · 0.011 · 0.021 |
| Rwanda | 0.006 · 0.013 · 0.019 · 0.025 | 0.001 · 0.001 · 0.001 · 0.002 |
| South Sudan | 0.004 · 0.008 · 0.011 · 0.015 | 0.001 · 0.001 · 0.001 · 0.002 |
| Central African Republic | 0.003 · 0.005 · 0.008 · 0.011 | 0.001 · 0.001 · 0.001 · 0.001 |
| Burundi | 0.002 · 0.003 · 0.005 · 0.006 | 0.001 · 0.001 · 0.001 · 0.001 |
| Republic of the Congo | 0.001 · 0.003 · 0.004 · 0.006 | 0.001 · 0.001 · 0.001 · 0.001 |
| Tanzania | 0.001 · 0.002 · 0.002 · 0.003 | 0.001 · 0.001 · 0.001 · 0.001 |
| Zambia | 0.001 · 0.001 · 0.002 · 0.003 | 0.001 · 0.001 · 0.001 · 0.001 |
| Angola | 0.001 · 0.001 · 0.002 · 0.002 | 0.001 · 0.001 · 0.001 · 0.001 |
| **ANY_NEIGHBOUR** | **0.068 · 0.131 · 0.188 · 0.241** | **0.001 · 0.005 · 0.015 · 0.029** |

No probability is written below 0.001: impossibility is never asserted.

**Drivers I could not assess.** (i) Cross-border passenger volumes for the eight neighbours
other than Uganda — the repository's only measured PoE table is DRC→Uganda, so those eight
movement weights are judgments; (ii) informal and river crossings generally, and specifically
the Ubangi crossings facing CAR and Republic of the Congo, where Nord-Ubangi's and
Sud-Ubangi's traffic is unquantified and where the Zongo control point is not even
operational; (iii) each neighbour's *current* screening and laboratory readiness as a
coverage rate — Kenya's is the only quantified non-DRC performance series in the repository
(742 858 travellers screened at 27 points of entry by 1 November, 587 alerts investigated,
608 samples tested from 27 of 47 counties at 1.48% positivity) and Kenya is not a neighbour;
(iv) how much of Uganda's formal-crossing restriction will be displaced into informal
crossings rather than suppressed, which is the single biggest uncertainty in the 0.70 entry
factor; (v) the incubation state of any traveller already across a border at the cutoff;
(vi) whether Nigeria's index case was infected in Uganda or in DRC — WHO records the source
as unknown and the travel route as still under investigation, which is why that event is
counted as a fraction rather than as one.

**DRC is the source country and appears in no neighbour row.** Kenya (9 cases), Nigeria
(1 case), Switzerland (1 medevac, 26 October), France and Germany have all recorded cases in
this outbreak but share no land border with DRC, so none is in this CSV.

---

## 7. Deliverable 3.4 — Underreporting (present-state nowcast at the anchor 2026-10-31)

The quantity is the share of true cases (by symptom onset) and true deaths (by date of death)
**up to 2026-10-31** that is **never** reported as confirmed. Reports still pending are not
underreporting; they are §8.

### 7.1 Deaths: community-death arithmetic

```
r_D = f_f · q_f + (1 − f_f) · q_c
```

* `f_f` = share of **true** deaths occurring in care, N(0.185, 0.045) truncated [0.08, 0.34].
  The *reported* facility share is essentially unchanged from the previous round (39.2% over
  28–31 October against 38.9% for WHO's 12–18 October week), so this parameter is unchanged.
  The *true* facility share must sit well below the reported one, because facility deaths are
  nearly all confirmed and community deaths are not.
* `q_f` = P(a death in care is reported as a confirmed death), N(0.930, 0.040).
* `q_c` = P(a community death becomes a confirmed death — alert raised **and** body swabbed
  **and** result returned), **N(0.420, 0.150)** truncated [0.10, 0.90], nudged down from 0.430
  on the INSP record for 30–31 October: Ituri carried out 66 of 91 expected safe burials
  (72.5%), swabbed 59 of 78 bodies and recorded **13 swab failures (16.7%)**, postponing 12
  burials; North Kivu carried out 58 burials on 79 alerts and postponed 48 (38 at Beni);
  Haut-Uélé 3 of 4, with a family resistance blocking a burial at Isiro; **Tshopo carried out
  no safe burial and swabbed none of six bodies on 28 October and none of 11 alerts on
  29 October** before resuming with five burials and a single swab on 31 October; Bas-Uélé
  carried out none at all on 30 October; and **none of the four lifeless bodies intercepted at
  the country's points of entry was swabbed**, three of them in South Kivu.
* The draws are re-weighted by a Gaussian likelihood on the **observed community share of
  reported deaths**, centred **0.608** with sd **0.060**. The datum is INSP's own daily split
  of confirmed deaths into community deaths confirmed by post-mortem swab and deaths of
  confirmed cases inside treatment centres: 18/32 (28 Oct), 20/34 (29 Oct), 23/32 (30 Oct),
  26/45 (31 Oct) = **87 of 143 = 0.608**. The sd is widened from 0.055 because the public
  statements inside this cutoff diverge three ways on a related but differently defined
  quantity (§1.2: "about one third", "at least half", "about two thirds").

Weighted posterior medians: f_f 0.194, q_c 0.369, modelled community share of reported deaths
0.621 (against the 0.608 datum).

### 7.2 Cases: CFR triangulation, then the direct statements

```
r_C = r_D × CFR_true / CFR_reported
```

* `CFR_reported` is the **eventual** reported CFR among reported cases, approximated as
  deaths(anchor) / cases(anchor − L) with L ~ U{8,…,16} days. The crude same-day ratio
  5 103/10 467 = **0.488** understates it (deaths are still pending among recent cases); the
  resolved-case ratio 5 103/(5 103+2 824) = **0.644** overstates it (recoveries are reported
  late). The lag grid runs 0.5167 (L=8) to 0.5459 (L=16); weighted median **0.5295**.
* `CFR_true` is the true **population** case fatality, N(0.395, 0.070) truncated [0.25, 0.58],
  spanning the two literature anchors that disagree by 13 points: the EClinicalMedicine
  evidence map's pooled historical BDBV CFR of **32.8% (95% CI 25.8–40.2)** — an *ascertained*
  CFR, therefore an upper bound on a true population CFR whose denominator also holds milder
  infections — against IDM's posterior median **infection fatality ratio 0.46**. Weighted
  posterior median **0.3816**.
* Two likelihoods are then applied to `r_C` directly: a Gaussian centred **0.333** with sd
  0.075 (Africa CDC "30 to 40 percent detected"; AP via PBS News "only about a third"), and a
  soft box on [0.25, 0.50] with softness 0.055 and weight 0.6 (WHO "two to four times";
  *Geographical* "three to four times").
* The community-death datum and the direct statements are evidence about the **same draw**, so
  a single joint weight `w = w_community × w_statement × w_box` is applied and **both metrics
  are read off the same weighted posterior**. That is what keeps the two rows mutually
  consistent and what makes r_D/r_C = CFR_reported/CFR_true hold by construction
  (0.479/0.342 = 1.40 against 0.5295/0.3816 = 1.388, the small gap being 3-dp rounding of
  weighted quantiles).

### 7.3 Result

| metric | quantity | lo90 | lo50 | **median** | hi50 | hi90 |
|---|---|---|---|---|---|---|
| cases | reporting_rate | 0.250 | 0.303 | **0.342** | 0.382 | 0.441 |
| cases | underreporting_rate | 0.559 | 0.618 | **0.658** | 0.697 | 0.750 |
| cases | underreporting_factor | 2.27 | 2.62 | **2.92** | 3.30 | 4.00 |
| deaths | reporting_rate | 0.354 | 0.426 | **0.479** | 0.534 | 0.618 |
| deaths | underreporting_rate | 0.382 | 0.466 | **0.521** | 0.574 | 0.646 |
| deaths | underreporting_factor | 1.62 | 1.87 | **2.09** | 2.35 | 2.82 |

The three quantities are monotone transforms of **one** distribution:
`underreporting_rate = 1 − reporting_rate` and `underreporting_factor = 1/reporting_rate`,
with the bounds swapped (lo90 of the rate maps from hi90 of the reporting rate). Checked at
all 19 levels in `_validate.py`.

Implied at the anchor: **~30 600 true cases** against 10 467 reported, **~10 650 true deaths**
against 5 103 reported, an implied true cumulative CFR of **0.348** — inside the
EClinicalMedicine 95% CI (0.258–0.402) and well below the ascertained 0.488. Two caveats on
those implied totals, both one-directional: the numerator for deaths uses the *published*
5 103, so if the harmonised 5 372 is the right basis the implied true deaths would be ~11 215
and the implied true CFR ~0.366; and both numerators exclude the reports still pending from
the most recent cohorts (§8), so both implied totals are, if anything, slightly low.

Movement from the previous round: cases 0.346 → **0.342**, deaths 0.491 → **0.479**. The
deaths fall is the net of `q_c` 0.430 → 0.420 (swab failures, Tshopo's two-day interruption,
four unswabbed bodies at points of entry) and the community-share datum moving 0.630 → 0.608.

### 7.4 Signals I could not assess

(i) No serological or capture–recapture study of this outbreak exists in the repository, so
there is no direct estimate of unascertained infections — the one seroprevalence item (medRxiv
2026.10.20.26366019, 22 October 2026) is pre-outbreak, from different provinces, and its
authors state explicitly that seroreactivity on that assay is not confirmed infection;
(ii) the `national_cumulative_suspected_cases` column has been blank since early August, so
"suspected cases never tested" cannot be quantified nationally — only the daily
alert-investigation rates, which are themselves incomplete (two provinces transmitted no alert
data at all on 31 October); (iii) no age/sex breakdown of deaths is published, so differential
ascertainment by group is unassessable; (iv) `national_suspected_cases_under_investigation` is
empty for the whole post-August series; (v) care-seeking avoidance is documented qualitatively
(transfer refusals at the Bela control point, five discharges against medical advice from
Ituri's centres on 31 October, two in North Kivu, the "response has ended" rumour that forced
a radio denial at Bunia on 30 October) but never with a denominator.

---

## 8. Deliverable 3.5 — Late reporting (cohort week 2026-10-26 → 2026-11-01)

`current_week_ending = 2026-11-01`, the latest Sunday on or before the forecast date. The
cohort is the cases (by symptom onset) and deaths (by date of death) of those seven days
**that will eventually be reported as confirmed** — the recoverable delay only. What never
arrives is §7; the two partition the missing reports with no overlap.

### 8.1 Delay model

**Cases** — a four-component mixture of onset → appearance as a confirmed case:

| component | share | mean (d) | sd (d) | what it is |
|---|---|---|---|---|
| fast | 0.30 ± 0.07 | 4.5 | 2.5 | already a listed contact under follow-up |
| mid | remainder | 8.0 | 4.0 | community alert → investigation → sampling → laboratory |
| slow | 0.25 ± 0.07 | 15.0 | 8.0 | detected only at or after death, or retrospectively |
| reconciliation | 0.05 ± 0.025 | 26.0 | 14.0 | added only at a later data reconciliation |

The *fast* share is held near 0.30 because Africa CDC reports more than 70% of new cases
arising outside known contacts; follow-up of the contacts that *are* listed was 86.6%
(31 621 of 36 517) on 31 October. The *mid* mean is short because §3.2 shows the laboratory
leg is not the bottleneck — results enter the same day's SitRep — so the delay sits in the
alert, investigation and transfer legs, where the gap is visible (220 of 494 investigated
suspects transferred on 31 October). Each component mean carries a lognormal multiplier with
log sd 0.22.

**Deaths** — three components: fast 0.36 ± 0.08 (mean 1.5 d — the person was already a
confirmed case or died in a treatment centre), slow (mean 5.5 d — community death needing a
post-mortem swab, transport and confirmation), **reconciliation 0.07** (mean 26 d), raised
from 0.06 on direct new evidence that retrospective death reconciliation is active and large:
the Ituri harmonisation of 29 October moved that province's cumulative deaths 3 436 → 3 750
across 97% of its health zones. That particular +314 backfills *old* cohorts and so is not in
this cohort week; what it updates is the probability that any given confirmed death reaches
the national series only through a later reconciliation.

Median mean delay: **cases 9.74 days, deaths 5.55 days** (deaths 5.34 → 5.55 on the
reconciliation change).

### 8.2 Result (medians; 90% intervals in brackets)

| metric | quantity | h | median |
|---|---|---|---|
| cases | unreported_this_week | 0 | **0.840** [0.767 – 0.899] |
| cases | late_report_fraction | +1 | **0.482** [0.393 – 0.557] |
| cases | late_report_fraction | +2 | 0.213 [0.141 – 0.280] |
| cases | late_report_fraction | +3 | 0.078 [0.042 – 0.121] |
| cases | late_report_fraction | +4 | 0.033 [0.014 – 0.060] |
| cases | still_unreported_fraction | +1 | **0.357** [0.238 – 0.483] |
| cases | still_unreported_fraction | +2 | 0.141 [0.071 – 0.238] |
| cases | still_unreported_fraction | +3 | 0.061 [0.024 – 0.128] |
| cases | still_unreported_fraction | +4 | **0.029** [0.008 – 0.070] |
| deaths | unreported_this_week | 0 | **0.581** [0.486 – 0.678] |
| deaths | late_report_fraction | +1 | **0.438** [0.379 – 0.491] |
| deaths | late_report_fraction | +2 | 0.080 [0.033 – 0.151] |
| deaths | late_report_fraction | +3 | 0.022 [0.009 – 0.047] |
| deaths | late_report_fraction | +4 | 0.013 [0.004 – 0.023] |
| deaths | still_unreported_fraction | +1 | **0.138** [0.068 – 0.241] |
| deaths | still_unreported_fraction | +2 | 0.058 [0.021 – 0.104] |
| deaths | still_unreported_fraction | +3 | 0.033 [0.009 – 0.069] |
| deaths | still_unreported_fraction | +4 | **0.020** [0.004 – 0.049] |

The identities `unreported_this_week = Σ late_report_+k + still_unreported_+4` and
`still_unreported_+k = unreported_this_week − Σ_{j≤k} late_report_+j` hold **exactly on every
scenario** (maximum path-wise residual 1.1 × 10⁻¹⁶). Quantiles are then taken of the
scenarios, so at the median level the first identity is off by +0.005 (cases) and +0.008
(deaths) — expected, and reported rather than papered over. At every quantile level
`still_unreported` is non-increasing in k and ≤ `unreported_this_week`; enforced in the writer
and checked in `_validate.py`.

### 8.3 Reading

Deaths backfill about twice as fast as cases (mean delay 5.6 d vs 9.7 d) and start from a much
lower right-truncation (0.581 vs 0.840), because a large share of deaths belong to people who
were already confirmed cases, whereas a case must first be found. By +4, 97.1% of the cases
that will *ever* be reported and 98.0% of such deaths have arrived — a share of the
*eventually reported* cohort, not of the true cohort (§9.3).

**Signals I could not assess.** (i) The repository contains no line list, so the delay
distribution cannot be estimated from onset-to-report pairs — it is built from the component
structure above and the operational evidence, not fitted; (ii) no reporting-delay distribution
is published for this outbreak by INSP or WHO; (iii) the reconciliation component's share
rests on two observed events (2026-07-22 nationally, 2026-10-29 for Ituri) and on the smaller
provincial harmonisations recorded for Haut-Uélé and North Kivu in early August; (iv) whether
the Tshopo and Kasenyi stoppages will produce a *catch-up* release or a permanent loss of
those notifications is genuinely unknown, and is handled in §4.5 as a 50% catch-up rather than
being pushed into the delay distribution.

---

## 9. Cross-deliverable coherence (Step 4)

All arithmetic in this section is produced by `_coherence.py` from the five written CSVs and
the model JSONs; the printed output is in `_coherence.json`.

### 9.1 Numbers ↔ turning points

They come from **one** object: the 400 000-path predictive distribution in `_draws.json`.
`_model.py` computes the Numbers quantiles and the regime probabilities in the same function,
from the same `newC`/`newD` arrays, with the same day-of-week exposures and the same `W_now`.
No path is classified by its median; every path is binned and the weights summed. The
assertion `abs(mean(gC)·7 − gC_bma) < 2e-3` guarantees the regime line μ_k is the same trend
the paths carry.

The two deliverables therefore agree cell by cell:

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| cases median weekly-equivalent | 490 | 503 | 516 | 519 |
| cases median ÷ W_now (496) | 0.988 | 1.013 | 1.040 | 1.046 |
| cases P(rate > W_now) | 0.46 | 0.54 | 0.59 | 0.59 |
| deaths median weekly-equivalent | 264 | 268 | 276 | 279 |
| deaths median ÷ W_now (266) | 0.991 | 1.006 | 1.036 | 1.047 |
| deaths P(rate > W_now) | 0.48 | 0.51 | 0.57 | 0.58 |

The harmonisation step is in **both**: it is in `newD`, so it widens the Numbers upper
quantiles for deaths *and* it produces the deaths `reacceleration` mass of §5.3. The two could
not disagree about it even in principle, because there is only one array.

### 9.2 Numbers ↔ underreporting

The Numbers forecast **reported** counts, so ascertainment enters them only as *drift*, and
**stable ascertainment is assumed** (`ASCERT_DRIFT_MEAN_DAY = 0`, sd 0.0020/day — a symmetric
±1.4 %/week band at 1 sd). Nothing in 3.4 is applied as a multiplier to 3.1; 3.4 describes the
*level* of ascertainment at the anchor and 3.1 assumes that level persists.

The death-to-case relationship stays consistent with the two metrics' **different** reporting
rates. Deaths are reported 0.479/0.342 = **1.40×** as completely as cases, so the reported CFR
must sit well above the true one, and it does:

| | anchor | +1 | +2 | +3 | +4 |
|---|---|---|---|---|---|
| reported new deaths : cases | 0.521 (obs) | 0.543 | 0.533 | 0.535 | 0.538 |
| reported **cumulative** CFR | 0.488 | 0.490 | 0.493 | 0.497 | 0.500 |
| implied **true** cumulative CFR | 0.348 | 0.350 | 0.352 | 0.355 | 0.357 |

The implied true CFR moves by 0.009 across four weeks and stays inside the EClinicalMedicine
95% CI (0.258–0.402) throughout — i.e. the Numbers path does not quietly imply a drift in
ascertainment that 3.4 denies. Part of that 0.009 is the harmonisation mixture rather than
epidemiology: it is a change in the *reported* numerator at an unchanged true denominator. On
the 70% of paths with no step, the median cumulative deaths are 5 401 / 5 666 / 5 939 / 6 216
(`median_cum_deaths_no_step` in `_draws.json`) against median cumulative cases of 11 027 /
11 532 / 12 051 / 12 572, i.e. a reported cumulative CFR of 0.490 / 0.491 / 0.493 / **0.494**
rather than 0.490 / 0.493 / 0.497 / 0.500 — so roughly two thirds of the apparent CFR drift
across the window is the step, and only ~0.004 is the epidemiology of the ρ path.

### 9.3 Late reporting ↔ underreporting

They **partition** the missing reports: 3.4 is what never arrives, 3.5 the delay among what
does. The 3.5 delay distribution is explicitly *conditional on eventual reporting*, so there
is no double counting. Assuming the cohort week's ascertainment matches 3.4, the implied share
of the cohort's **true** events reported by +k is `reporting_rate × (1 − still_+k)`:

| metric | at week end | +1 | +2 | +3 | +4 | never | still pending at +4 |
|---|---|---|---|---|---|---|---|
| cases | 0.055 | 0.220 | 0.294 | 0.321 | **0.332** | 0.658 | 0.010 |
| deaths | 0.201 | 0.413 | 0.451 | 0.463 | **0.469** | 0.521 | 0.010 |

Each row sums to 1.000000 (never + reported-by-+4 + still-pending-at-+4). Plausibility: by
four weeks out, 33.2% of the cohort week's true cases and 46.9% of its true deaths have been
reported as confirmed — essentially the 3.4 reporting rates (0.342 and 0.479) minus the ~1%
of each still in the pipeline. That is the right shape: a cohort four weeks old should have
realised nearly all of its recoverable delay, so its reported share should converge on the
long-run ascertainment rate. It does.

The 269-death harmonisation sits in **neither** cell and is accounted for explicitly: it is
not "never reported" (3.4 counts a death as reported if it is *ever* confirmed, and r_D is
built from confirmation probabilities, not from the published count), and it is not in the
3.5 cohort because it backfills deaths that occurred weeks earlier. It enters only 3.1/3.2,
as a reporting-basis event, and 3.5 only through the reconciliation share.

### 9.4 Late reporting ↔ numbers

Late reports arriving inside the horizon windows **are** part of the reported counts in 3.1.
The two are kept consistent by construction: the Numbers model forecasts the *reported* series
directly, and in a stationary-delay regime the weekly reported count equals the weekly
eventually-reported cohort, so the delay distribution shifts no level. What 3.1 has to price
is the **departures** from stationarity, and it prices exactly the ones 3.5 identifies — the
week-+1 strike suppression (P = 0.55, 4.5% loss, 50% caught up in +2/+3), the generic
reconciliation release (P = 0.15, +12%), and the dated Ituri harmonisation step for deaths
(P = 0.30, +269) — giving mean weekly multipliers of **0.979, 0.993, 1.010, 1.006** plus the
additive deaths step. The 3.5 reconciliation components (5% of cases, **7%** of deaths, mean
26 days) are the same mechanism seen from the cohort side.

**Reading the recent dip in light of 3.5.** The only visible discontinuity in the case series
is the 2026-10-07/08 null pair; it cleared on 10-09 as a three-day increment of 186 cases and
110 deaths — 62.0 cases/day and 36.7 deaths/day, squarely in line with the surrounding days
(10-06: 63; 10-10: 64). So it was a **publication gap, not a reporting dip and not a backlog
surge**, and it is handled as an exposure interval everywhere. The one-day fall in the last
week (10-31: 53 confirmations against 63, 77, 81 on the three previous days) is *not* read as
a turn: it is a Saturday, the Saturday day-of-week factor is 1.019 so it is not a weekend
artefact, but a single day at 53 against a 7-day mean of 71.9 is well inside the
negative-binomial noise (k = 31.9), and the 10-30 deaths null means the 10-31 death figure
covers two days. §3.2 shows no standing laboratory backlog to release.

### 9.5 Spillover ↔ the rest

Same anchor (2026-10-31), same hotspot read, same weekly count. 3.3's border pressure term is
built from **the same 503 confirmed cases in the anchor week** that 3.1 starts from, and
scales as pressure^0.65. If the reported series follows the Numbers medians (490, 503, 516,
519 per week), each neighbour's hazard scales by **×0.984, ×1.000, ×1.017, ×1.021** over
+1…+4 — a 2% rise by +4, well inside the κ posterior, so the fixed-κ treatment is adequate at
this horizon and is noted as an approximation rather than hidden.

The DRC trajectory enters each neighbour through its *own* border, not through the national
total. Uganda's hazard is 75% of the ANY hazard because the pressure facing it is 203 of the
~286 total border-pressure units: 30% of Ituri's cases and 55% of North Kivu's arise in zones
adjoining Uganda, and North Kivu — 43.5% of new confirmations over 28–31 October, still
near treatment-centre saturation at 87.3% with 143 of 501 patients outside the centres — is
the Uganda-facing one. CAR's
hazard is small in absolute terms but carries the highest *per-reported-case* weight in the
model (Nord-Ubangi ascertainment adjustment 2.60, Sud-Ubangi 2.30, Bas-Uélé 2.20, exit leak
0.95), which is exactly the §3.3/§4.7 read that those provinces' reported counts understate
their true pressure most — Nord-Ubangi contributed **no alert data at all** on 29 and
30 October while doubling its case count.

Conversely, the turning-point picture (§5.3: cases `reacceleration` rising to 0.19 by +4) is
what makes the spillover probabilities rise across horizons slightly faster than a flat
epidemic would imply, and the week-+1 reporting dip in 3.1/3.2 has no effect on 3.3,
correctly — a strike suppresses *notifications*, not *travel*. The deaths harmonisation step
likewise has no spillover effect: it changes a published cumulative, not an infection.

---

## 10. What changed this round, and why

| | 2026-10-27 | **2026-11-03** | why |
|---|---|---|---|
| anchor | 10-24: 9 964 / 4 841 | **10-31: 10 467 / 5 103** | seven more days of series |
| scored +1 of the previous round | — | cases pct 61.9, deaths pct 57.0 | the +2.27 %/wk recalibration worked |
| calibration shrink | 0.45 | **0.35** | the corrected round landed near the middle; the pre-correction rounds' slope is partly the Sept trough; phylodynamic R = 0.86 |
| central case growth | +3.00 %/wk | **+1.48 %/wk** | BMA fell to −0.06 %/wk (the recovery ended at 509/503) and the correction fell to +1.54 %/wk |
| +4 new cases median | 548 | **519** | the above |
| +4 new deaths median | 288 | **279** | cases, plus ρ₀ 0.537 against ρ̄ 0.510 (a much smaller gap than last round) |
| **deaths upper tail** | ordinary | **bimodal: 30% chance of a +269 step** | the Ituri harmonisation of 29 Oct, published in SitRep N°169 and withdrawn in N°170; and the one calibration failure (deaths 90% coverage 0.71, all four misses above hi90) |
| deaths `reacceleration` | 0.06 → 0.14 | **0.19 → 0.17** | of which ~0.11 at +1 is the harmonisation step; the no-step counterfactual is 0.08 → 0.14 |
| week-+1 reporting dip | 0.60 × 6.0% | **0.55 × 4.5%** | last round priced 6% and the week fell 1.2%; what is struck now is ~1.5% of notifications plus one Ituri structure |
| NPI effect start | day 14 | **day 7** | the package is now 12 days old at the anchor; lag re-derived from the phylodynamic Tg of 15.3 d plus the §8 report delay |
| cases reporting rate | 0.346 | **0.342** | small net of containment failures against free-of-charge care and screening coverage |
| deaths reporting rate | 0.491 | **0.479** | `q_c` 0.430 → 0.420 (16.7% swab failures, Tshopo's two-day burial stop, four unswabbed bodies at PoEs) and the community-share datum 0.630 → 0.608 |
| ANY imported +4 | 0.264 | **0.241** | Uganda's 1 Nov border closure to non-essential DRC travel (uplift 1.18 → 1.10, entry factor 0.70, detection 0.82 → 0.86, P_onward 0.34 → 0.30), net of Nord-Ubangi doubling and Sud-Ubangi's screening collapse |
| deaths reconciliation share in 3.5 | 0.06 | **0.07** | the 29 Oct Ituri harmonisation is direct evidence that this channel is live |

---

## 11. Self-check

`python3 -I reasoning/code/2026-11-03_all-forecast-full_validate.py` → **ALL CHECKS PASSED**:

```
[anchor] 2026-10-31: confirmed cases 10467, confirmed deaths 5103  (data/processed/DRC_numerical_data_daily.csv)
[numbers]  16 rows
    cases   new medians     560    503    516    519   cumulative medians  11027  11532  12051  12572
    deaths  new medians     304    268    276    279   cumulative medians   5407   5687   5984   6285
[turning_points]  40 rows
    cases   continued 0.64 0.64 0.62 0.58 | any 0.36 0.36 0.38 0.42 | plateau 0.07 0.08 0.08 0.09 | peak 0.18 0.14 0.12 0.14 | reaccel 0.11 0.14 0.18 0.19
    deaths  continued 0.52 0.52 0.53 0.52 | any 0.48 0.48 0.47 0.48 | plateau 0.09 0.13 0.14 0.16 | peak 0.20 0.18 0.15 0.15 | reaccel 0.19 0.17 0.18 0.17
[spread]  80 rows
    ANY imported 0.068 0.131 0.188 0.241 | ANY local 0.001 0.005 0.015 0.029 | Uganda imported 0.052 0.100 0.145 0.188
[underreporting]  6 rows
    cases   reporting_rate median 0.342 [90% 0.250-0.441]  factor median 2.92
    deaths  reporting_rate median 0.479 [90% 0.354-0.618]  factor median 2.09
[future_underreporting]  18 rows
    cases   unreported_this_week median 0.840; sum(late medians)+still_+4 median = 0.835 (path-wise identity exact)
    deaths  unreported_this_week median 0.581; sum(late medians)+still_+4 median = 0.573 (path-wise identity exact)
[frame] forecast_date, anchor_date, days_from_anchor and horizon_date identical across every CSV that carries them
```

Explicitly verified:

* **Row counts** 16 / 40 / 80 / 6 / 18. **Headers** byte-for-byte as specified.
* **Shared frame** `forecast_date = 2026-11-03`, `anchor_date = 2026-10-31`,
  `days_from_anchor = 8/15/22/29`, `horizon_date = 2026-11-08/15/22/29` identical in every CSV
  that carries them; `current_week_ending = 2026-11-01` and
  `horizon_week_ending = current_week_ending + 7k = horizon_date`; every horizon date is a
  Sunday strictly after the forecast date.
* **Numbers** all 19 quantiles ascending in all 16 rows; all non-negative integers; cumulative
  ≥ anchor and non-decreasing across horizons at every quantile; at +1, cumulative = anchor +
  new at **every** quantile for both metrics (checked at all 19 levels).
* **Turning points** `continued_trend + any_substantial_change = 1` and
  `any_substantial_change = plateau + peak_decline + reacceleration` exactly, in all eight
  metric × horizon cells; all probabilities in [0, 1] at 2 dp; derived from the Numbers
  distribution by path classification; non-monotone across horizons, as permitted.
* **Spillover** 9 neighbours + ANY_NEIGHBOUR, 2 events, 4 horizons; DRC is `source_countries`
  and appears in **no** neighbour row; non-decreasing across +1…+4; `local ≤ imported`
  everywhere; `max_i p_i ≤ ANY ≤ min(1, Σ_i p_i)` for both events at all four horizons,
  checked on the rounded values; 3 dp; floor 0.001.
* **Underreporting** 6 rows; `underreporting_rate = 1 − reporting_rate` and
  `underreporting_factor = 1/reporting_rate` with bounds swapped, at all 19 levels for both
  metrics; `reporting_rate ∈ (0, 1]`; rates 3 dp, factor 2 dp.
* **Late reporting** 18 rows; fractions in [0, 1] at 3 dp; the two identities exact on every
  scenario (max residual 1.1 × 10⁻¹⁶) and off by +0.005 / +0.008 at the median level, as
  expected from quantiles of scenarios; `still_unreported` non-increasing in k and ≤
  `unreported_this_week` at every quantile level.
* **Numerical dependencies** `gammaln` and `gammainc_P` are implemented in numpy because scipy
  is unavailable; `gammainc_P` is unit-tested against closed forms on every run (max error
  7.8 × 10⁻¹⁶, printed by `_underreporting.py`).
* **Traceability** every current-outbreak figure traces to `data/processed/`,
  `data/*-summaries/` or `data/web_research/` in this repository; every web input in §1.2
  carries its source and date; no forecast value is typed by hand — all five CSVs are written
  by `_write_csv.py` from the four model JSONs.
