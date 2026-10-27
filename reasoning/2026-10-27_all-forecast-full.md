# 2026 Bundibugyo virus disease, DR Congo — combined five-deliverable forecast
### forecast_date 2026-10-27 · information cutoff 2026-10-27T00:00Z · anchor 2026-10-24

One pass, one shared frame, five CSVs. Every number in the CSVs is produced by code under
`reasoning/code/2026-10-27_all-forecast-full_*`; nothing is typed in by hand.

| deliverable | path | rows |
|---|---|---|
| 3.1 Numbers | `forecasts/all/numbers/2026-10-27_full.csv` | 16 |
| 3.2 Turning points | `forecasts/all/turning_points/2026-10-27_full.csv` | 40 |
| 3.3 Spillover | `forecasts/all/spread/2026-10-27_full.csv` | 80 |
| 3.4 Underreporting | `forecasts/all/underreporting/2026-10-27_full.csv` | 6 |
| 3.5 Late reporting | `forecasts/all/future_underreporting/2026-10-27_full.csv` | 18 |

**Code (all under `reasoning/code/`, prefix `2026-10-27_all-forecast-full_`)**

| script | what it does | output |
|---|---|---|
| `_explore.py` | first read of the series; gap and null audit, weekly table, slopes | stdout |
| `_score_prior.py` | scores the four previous rounds against the realised series | `_score_prior.json` |
| `_calibration.py` | turns that score into the growth correction applied this round | `_calibration.json` |
| `_fit.py` | shared frame, day-of-week factors, NB log-linear trend windows, weights | `_fit.json` |
| `_model.py` | joint Monte-Carlo predictive model → Numbers **and** Turning points | `_draws.json` |
| `_underreporting.py` | 3.4 nowcast and 3.5 backfill from one delay/ascertainment model | `_underreporting.json` |
| `_spread.py` | 3.3 neighbour hazard model | `_spread.json` |
| `_sensitivity.py` | re-runs the model moving one judgment call at a time | `_sensitivity.json` |
| `_write_csv.py` | writes the five CSVs from those JSONs | the 5 CSVs |
| `_coherence.py` | the Step-4 reconciliation arithmetic | `_coherence.json` |
| `_validate.py` | structural and coherence self-check on the written CSVs | stdout |

> **Note on the shipped validator.** `scripts/bdbv2026_validate_all.py` is hard-wired to
> the 2026-07-28 round (its own `FD`/`AD`, a two-country spec with 12- and 36-row
> underreporting files, and Kenya rather than Uganda in the neighbour list). Run as-is it
> reports `ALL CHECKS PASSED` **against the 2026-07-28 files**, not against this round's.
> It does not apply here, so an equivalent check for this round's spec was written as
> `reasoning/code/2026-10-27_all-forecast-full_validate.py`; its output is in §11.

---

## 1. Sources

### 1.1 Current-outbreak counts — in-repo only

* **`data/processed/DRC_numerical_data_daily.csv`** — the reference national series.
  156 dated rows 2026-05-14 → **2026-10-24**; columns `national_cumulative_confirmed_cases`,
  `national_cumulative_confirmed_deaths`, `national_cumulative_recovered_cases`,
  `national_suspected_cases_in_isolation`. No row carries a value dated after the cutoff.
  **Anchor 2026-10-24: 9 964 confirmed cases, 4 841 confirmed deaths, 2 670 recovered,
  1 008 suspected in isolation.**
  Rows exist but are **null for 2026-10-07 and 2026-10-08** (no INSP numeric grid those
  days); eight calendar days before 2026-08-06 have no row at all. Both are handled as
  **exposure intervals**, never interpolated into fake daily values.
* **`data/processed/DRC_numerical_data_daily_metadata.json`** — provenance. The anchor row
  comes from the `insp_fallback` block, INSP SitRep **N°163** for 24 October 2026
  (`https://insp.cd/sitrep-n163-mve-bdbv-24-10-2026/`), values 9 964 / 4 841 / 2 670 / 1 008.
  The GitHub mirror (`INRB-UMIE/BDBV2026-Data`) was one SitRep behind at 2026-10-21
  (9 765 / 4 727), which is why the fallback was needed.
* **`data/processed/uganda/numerical_data_uganda_cases.csv`**, `…_numerical_values.csv` —
  Uganda's cases in this outbreak: **20 cumulative confirmed (15 imported, 5 local),
  2 deaths**, series 2026-05-15 → 2026-07-28, **no new confirmed case after 2026-06-21**.
  Used only in 3.3.
* **`data/spread-summaries/spread_summary.json`** (90 geography records, to 2026-10-24) —
  active health zones at the anchor, and the four facts that moved this round:
  **Mahagi** (Ituri, opposite the Ugandan crossing at Goli) **re-affected 2026-10-21**, its
  first confirmed case since 27 July; **Nord-Ubangi** (8th province, CAR border) now at
  three cases; **Nigeria** (not a neighbour) confirmed its first case 2026-10-20 in a
  woman who travelled from Uganda on 3 October; **Kenya** (not a neighbour) at nine
  confirmed cases with eight secondary infections, all among already-quarantined contacts.
* **`data/context-summaries/context_summary.json`** (332 records, to 2026-10-24) — daily
  INSP operational detail: the laboratory series used in §3.3 below, the Nord-Ubangi
  containment failures, the Bunia community-engagement strike, the Wamba concealed-patient
  finding, the Kavimvira unswabbed repatriated bodies, the safe-burial performance figures.
* **`data/npi-summaries/npi_summary.json`** (207 records, to 2026-10-24) and
  **`data/pharma-summaries/pharma_summary.json`** (145 records, to 2026-10-24) — the
  'STOP EBOLA' campaign, the Bolebole transit-centre suspension, Ervebo frontline
  vaccination and its stockouts, the Partners therapeutic trial, the Tumaini ring trial.
* **`data/web_research/`** — `effectiveness_summary.json` (122), `acceptance_summary.json`
  (152), `other_findings_summary.json` (93), `flexible_summary.json` (300), to 2026-10-26.
* **`data/raw/bdbv2026_mobility_data/`** and `data/processed/README_bdbv2026_mobility_data.md`
  — the only *measured* cross-border movement in the repository:
  `processed/cross_border__poe_passengers__static.csv`, seven DRC→Uganda points of entry
  carrying **4 357 passengers/day** (Kamango/Busunga 1 308, Mutwanga/Mpondwe 1 047,
  Mahagi/Goli 593, Aru/Vurra 566, Ariwara/Odramacaku 448, Boga/Ntoroko 264,
  Binza/Busanza 131), retrieved 2026-05-18. Static; no PoE data exist for any other
  neighbour, which is recorded as an unassessed driver in §6.5.
* **`forecasts/all/*/2026-09-29_full.csv` … `2026-10-20_full.csv`** and
  **`reasoning/2026-10-20_all-forecast-full.md`** — the four previous rounds, scored in §2.

### 1.2 Method, parameter and context inputs from the web (cited; no count taken from them)

All of the following are already held in the repository's `web_research` summaries, with
their URLs and dates; they are used for method, parameters and qualitative context only.

* **medRxiv 2026.07.28.26359159, posted 30 July 2026** (`flexible_summary.json`,
  "real-time forecast model evaluation") — rolling-origin evaluation on this outbreak's own
  series: a Bayesian negative-binomial "surveillance-maturity" model **systematically
  underpredicted**, and a *prospective quality-gated empirical recalibration* raised 80%
  case coverage from 60.0% → 80.0% at 7 days and 41.0% → 76.9% at 14 days, and death
  coverage from 33.3% → 95.6%. This is the published precedent for the empirical
  recalibration applied in §4.1.
* **medRxiv 2026.09.29.26364338, posted 5 October 2026** (Institute for Disease Modeling) —
  spatial branching process calibrated to the INSP series: posterior median **R0 2.63,
  infection fatality ratio 0.46, latest realised Rt 1.11**, between-zone jump probability
  0.19, PCR access 0.60 in laboratory-served zones vs 0.29 in unserved zones. Rt 1.11 at a
  ~14-day generation interval is ≈ **+5.4 %/week**; used as an independent cross-check in
  §4.8 and as the upper CFR anchor in §7.2. Its calibration horizon is 2 August 2026, so it
  is context, not a reason to move the centre.
* **medRxiv 2026.08.12.26360244, posted 12 August 2026** — incidence-weighted force-of-infection
  hazard model for first health-zone cases; top-10 hit rate 42.6% vs 29.5% baseline;
  at its final origin the highest-hazard unaffected zone (Rethy, Ituri) carried ~75%
  probability of a first case within 14 days. Used as qualitative support for continued
  geographic expansion.
* **EClinicalMedicine, 'Bundibugyo virus disease evidence map', published 3 September 2026**
  (`https://pmc.ncbi.nlm.nih.gov/articles/PMC13571551/`) — meta-analysed historical BDBV
  case fatality ratio **32.8% (95% CI 25.8–40.2)** over 29 primary studies and 1 593
  probable or confirmed cases; incubation 2–21 days. Lower CFR anchor in §7.2.
* **epiforecasts `BVDOutbreakSize`** (`https://github.com/epiforecasts/BVDOutbreakSize`) —
  live renewal-process nowcast of true outbreak size including unreported infections.
  Noted as an existing external estimate; no number taken from it.
* Context and qualitative inputs, all with dates in the summaries: Africa CDC's
  "30 to 40 percent of cases detected" (AP via The Canadian Press, 21 August 2026); WHO's
  "two to four times official figures" (STAT/AP, 22 July 2026); "only about a third"
  (AP via PBS News, 13 October 2026); the North Kivu military governor's **package of 13
  anti-Ebola measures announced 19 October 2026** (Radio Moto, 21 October 2026) and the
  four-passenger rule's 33–67% fare rise on Butembo routes (Radio Moto, 22 October 2026);
  the **open-ended Nia-Nia "grève sèche" from Friday 23 October** suspending surveillance,
  RCCE and IPC in the zone (Radio Okapi, 24 October 2026; Actualité.cd, 25 October 2026);
  the **Bafwasende machete attack of 24 October** that killed a nurse, with responders
  withdrawn under police guard (Reuters via ThePrint, 26 October 2026); **MSF closing the
  Elikya treatment centre in Bunia on 31 October** citing sufficient remaining capacity and
  a drop in cases in some localities (Radio Okapi, 20 October 2026); the **Ania reference
  health centre (Aru, Ituri) closed after ~15 nosocomial cases** (Radio Okapi, 26 October
  2026); **Uganda clearing all 60 contacts of the Kenyan transit case with no secondary
  infection** and reporting no case in the border district of Kasese (Daily Monitor and
  Al Jazeera/AFP-Reuters, 25 October 2026); the **Tumaini ring-vaccination trial launched
  in Bunia on 23 October 2026** (AFP via the Jamaica Observer).
* **Independent confirmation of the anchor.** Reuters via ThePrint, 26 October 2026, reports
  the DRC public health institute giving **9 964 confirmed cases and a fatality rate of about
  48.6 percent** — identical to the in-repo series (4 841 / 9 964 = 0.4858). Radio Moto
  (26 October) and Al Jazeera (26 October) quote the *previous* SitRep (9 816 / 4 757 and
  ">9 800 / >4 700"). The disagreement is a reporting-lag artefact, not a conflict; the
  in-repo series is used throughout.

### 1.3 Safety boundary

Only population-level surveillance quantities, published epidemiological summaries and
forecasting methods are used. No laboratory, sampling, diagnostic, clinical-treatment,
dosing or protocol detail is sought, stored or reproduced; where a source mixes such
material with public-health context, only the high-level epidemiological finding is taken
(for example "a therapeutic trial has enrolled 520 participants across five treatment
centres" and "the Tumaini ring trial began on 23 October", with no procedural content).

---

## 2. What the previous rounds did, and the one correction that matters most

`_score_prior.py` scores every published `type = new` row of the 2026-09-29, 2026-10-06,
2026-10-13 and 2026-10-20 rounds against the series as it now stands.

**A bug in the first draft of this script had to be fixed before anything else.** That
draft compared the published `new` quantiles at +2…+4 — which are **7-day** increments —
with `cum[horizon] − cum[anchor]`, the whole anchor-to-horizon increment. Only the `+1`
row is an anchor-to-horizon bridging interval. The effect was dramatic and entirely
spurious: it reported *"mean percentile 91.6, median 100.0, 90% coverage 0.35"* and a
*"median obs/median-forecast of 2.63"*, i.e. it claimed the previous rounds had been wrong
by a factor of 2.6. The corrected script compares each `+k≥2` row with
`cum[horizon] − cum[horizon − 7 days]`, and scales partial windows by the **day-of-week-neutral**
elapsed share rather than the raw day count.

Corrected result (20 scored window-metric pairs):

```
all 20 scored horizons: mean percentile 84.1, median 86.4, 90% coverage 0.90,
                        median obs/median-forecast 1.241
  cases  : n 10  mean percentile 82.0  90% coverage 1.00  median obs/med 1.220
  deaths : n 10  mean percentile 86.2  90% coverage 0.80  median obs/med 1.315
  +1     : n  8  mean pct 78.9  cov 0.88  med ratio 1.152
  +2     : n  6  mean pct 83.5  cov 1.00  med ratio 1.250
  +3     : n  4  mean pct 89.5  cov 1.00  med ratio 1.380
  +4     : n  2  mean pct 95.4  cov 0.50  med ratio 1.629
```

So the intervals have been roughly right (90% coverage 0.90 against a nominal 0.90) but
the **centres have been consistently low, and increasingly so with horizon**. Both of the
two rows that fell outside the 90% band are deaths.

The immediately preceding round, scored on the six observed days of its +1 window:

| metric | median (scaled to 0.86/0.85 of the window) | observed | ratio | percentile |
|---|---|---|---|---|
| cases | 412 | 412 | **1.000** | 50.0 — on the nose |
| deaths | 185 | 239 | **1.292** | 100.0 — **outside the 90% band** |

Its +1 turning-point call: for cases it set `W_now` = 486/week and the realised
day-of-week-neutral week equivalent was 478 (ratio 0.985) — squarely `continued_trend`,
which it gave 0.66. For deaths it set `W_now` = 221/week against a realised week equivalent
of 281 (ratio 1.273); it had put only 0.14 on `reacceleration`.

Its spillover call was borne out: ANY_NEIGHBOUR imported at +1 was 0.072, Uganda 0.057, and
**no land-border neighbour reported a confirmed case** in the week. The two confirmations
that did occur were in non-neighbours (Nigeria's first case on 20 October; Kenya rising to
nine).

### 2.1 Turning the score into a correction (`_calibration.py`)

Regressing `log(observed / published median)` on the number of weeks from each round's
anchor to that window's **centre**, two ways:

| metric | n | pooled intercept a | pooled slope b (/wk) | **within-round slope b (/wk)** | R² (FE) |
|---|---|---|---|---|---|
| cases | 10 | +0.0701 | +0.0803 | **+0.0503** | 0.95 |
| deaths | 10 | +0.0604 | +0.1185 | **+0.1391** | 0.87 |

Round level intercepts (fixed effects):

* cases: 2026-09-29 **+0.185**, 2026-10-06 +0.104, 2026-10-13 +0.082, 2026-10-20 **−0.025**
* deaths: 2026-09-29 +0.033, 2026-10-06 −0.056, 2026-10-13 +0.056, 2026-10-20 **+0.187**

The pooled slope is confounded with round age (the older rounds contribute most of the
long-horizon rows and were anchored on the low week to 2026-09-26). The **within-round**
slope is the part that carries over to a new anchor, so that is the one used.

**What is applied, and what deliberately is not:**

* **Growth, applied.** `cases_growth_shift = 0.45 × 0.0503 = +0.0226 /week`
  (`CALIB_SHRINK = 0.45`, capped at ±0.045). The shrink is 0.45 because the four rounds
  share observation weeks — the week to 2026-10-25 is scored in all four — so the effective
  sample is ~4–6 independent pairs, not 20; and because the most recent case call landed
  exactly on its median.
* **Level, NOT applied** (`cases_level_log_shift = 0.0`). The case round intercepts fall
  monotonically to −0.025: the level estimator has already been corrected and the most
  recent round's level was, if anything, slightly high.
* **Deaths beyond cases, applied but heavily capped.** `0.45 × (0.1391 − 0.0503) = 0.0399`
  per week is first capped at `DC_DRIFT_CAP_WK = 0.020` — the death:case ratio drift
  actually realised in the series (+1.9 %/wk over the last four anchor-aligned weeks,
  +2.0 %/wk over the last eight) — and then halved, giving **+1.0 %/week**. The halving is
  because the 2026-10-20 deaths miss was largely an *anchor-week artefact of the same
  mean-reverting structure*: that round anchored on a week whose death:case ratio was
  0.455, this round anchors on a week at 0.550, a symmetric error the reversion itself
  already handles. Applying the uncapped 4.0 %/wk would lift the +4 deaths median by a
  further 11.8% (§4.9) and put the ratio above any week observed since August.

**One further correction found this round.** The first patch added the calibration to the
documented BMA centre but *not* to the simulated paths, so the model's regime line said
+3.0 %/wk while its own draws still carried +0.74 %/wk — which mechanically inflated
`peak_decline` and `plateau`. It is fixed, and `_model.py` now carries the assertion
`abs(mean(gC)*7 − gC_bma) < 2e-3` so the two cannot drift apart again.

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
| **2026-10-24** | **509** | **280** | **0.550** | 140 |

Log-slopes of the weekly counts:

| window | cases | deaths |
|---|---|---|
| 3 weeks | **+7.97 %/wk** | **+11.61 %/wk** |
| 4 weeks | +2.89 %/wk | +8.34 %/wk |
| 5 weeks | +5.07 %/wk | +7.08 %/wk |
| 8 weeks | −2.24 %/wk | −1.19 %/wk |
| 10 weeks | −2.33 %/wk | −2.65 %/wk |

The short windows say growth, the long windows say decline — the long ones are still
carrying the late-July peak (856 cases in the week to 25 July). The honest summary is a
**broad plateau around 460–510 confirmed cases a week with a recent upward tilt**, and a
death count that has risen four weeks running.

### 3.2 The recent rise is not a testing artefact — and that matters

`context_summary.json` carries INSP's daily national laboratory line. Summing it:

| period | samples analysed | /day | positives | positivity |
|---|---|---|---|---|
| 13–18 Oct (6 d) | 2 728 | 454.7 | 406 | 14.9% |
| 19, 20, 23, 24 Oct (4 d) | 1 938 | **484.5** | 300 | **15.5%** |

Two things follow.

1. **The confirmed-case series *is* the daily positives line.** Positives on 19, 20, 23 and
   24 October were 85, 67, 60 and 88; the series increments for exactly those report days
   are 9 637−9 552 = **85**, 9 704−9 637 = **67**, 9 876−9 816 = **60**, 9 964−9 876 = **88**.
   Confirmations enter the same day's SitRep. This is a strong in-repo check that the
   reported series carries **no standing laboratory backlog** — which is why §8 puts the
   recoverable delay in the *field* legs (alert → sample) rather than the laboratory leg.
2. **Testing rose 6.6% while positivity held at ~15%.** If testing were outrunning
   transmission, positivity would fall. Flat positivity on a larger denominator means the
   testable pool grew at least as fast as the testing did. The suspected-cases-in-isolation
   column agrees: ~900 through mid-October, then 1 029, 1 041, 1 091, 1 130, 1 018, 1 008 on
   19–24 October.

### 3.3 Where it is coming from

WHO's trend analysis for 19 October (in `context_summary.json`): transmission active in
**50 of 66** health zones affected since the start, incidence **increasing in 31 zones and
decreasing in 21**, the largest increases **Mandima +148.3%, Mambasa +275.0%,
Mabalako +113.6%, Oicha +64.7%, Beni +22.8%** — concentrated on the Ituri–North Kivu axis
that faces Uganda. Ituri's relative contribution is described as declining with a slight
rebound, North Kivu as elevated but fluctuating, Haut-Uélé stable with a slight increase,
Tshopo with renewed upward activity. Geographic expansion continues: **Mahagi** re-affected
21 October after three months; **Nord-Ubangi** at three cases as the eighth province.

### 3.4 What pulls each way inside the four-week window

**Up.** Rising testing at flat positivity and a rising suspect pipeline (§3.2);
31 health zones with increasing incidence; nosocomial amplification in at least three
places (the **Ania** reference centre at Aru closed after ~15 cases including health
workers; Kitsombiro and Kasingiri in Alimbongo still closed with further infections among
already-quarantined staff; Kitatumba with 15 of 122 providers exposed); concealment and
containment failure (five hidden patients found by village committees at Bakanja/Wamba on
23 October; a confirmed case escaped isolation at Wapinda, Nord-Ubangi, which has neither
a treatment centre nor an isolation facility; three confirmed patients escaped at
Bafwasende); safe-burial refusal (North Kivu carried 50 of 61 burials over on 24 October
for want of family consent).

**Down.** The North Kivu package of 13 measures in force since 19 October — gatherings,
concerts, nightclubs, sports and political demonstrations suspended, funerals capped, four
passengers per vehicle — is open-ended and bites on a province carrying roughly 43% of
national notifications; fares on Butembo routes rose 33–67%, which is evidence the rule is
being enforced. Katwa's surveillance pillar reported fewer out-of-facility deaths
week-on-week on 21 October. MSF is closing the ~100-bed Elikya centre in Bunia on
31 October, explicitly citing sufficient remaining capacity and falling cases in some
localities.

**Down, but on *reporting* rather than transmission.** The open-ended Nia-Nia strike from
23 October suspends epidemiological surveillance outright in that zone, with a 48-hour
ultimatum at Rwampara; Bunia's community-engagement strike held Ituri's RCCE reporting
completeness at 13 of 28 health zones on 20 October; Bafwasende's responders are sheltering
under police guard; the Bolebole transit centre was suspended on 24 October.

---

## 4. Deliverable 3.1 — Numbers

### 4.1 Trend: Bayesian model average over seven windows, each shrunk toward flat, then recalibrated

`_fit.py` fits, for each of seven look-back windows W ∈ {14, 21, 28, 35, 42, 56, 70} days,
a negative-binomial log-linear model on the **interval** increments,
E[y_i] = exp(a + b t_i) · E_i, where E_i is the window's day-of-week **exposure** (so the
2026-10-07/08 nulls and the pre-August gaps enter as longer intervals, never as
interpolated days). Day-of-week factors are estimated on 1-day increments since
2026-08-06 and shrunk 70% toward 1. The 2026-07-22 reconciliation (+369 cases, +236 deaths
in one day) is excluded from every window.

Case fits at the anchor (`_fit.json`):

| window | n points | raw growth %/wk | se %/wk | weight | shrunk %/wk |
|---|---|---|---|---|---|
| 14 d | 14 | −8.12 | 9.61 | 0.079 | −2.28 |
| 21 d | 19 | +2.22 | 5.51 | 0.170 | +1.20 |
| 28 d | 26 | +2.09 | 3.42 | 0.167 | +1.58 |
| 35 d | 33 | +4.85 | 2.46 | 0.157 | +4.15 |
| 42 d | 40 | +2.27 | 1.87 | 0.170 | +2.07 |
| 56 d | 54 | −2.19 | 1.21 | 0.130 | −2.11 |
| 70 d | 68 | −2.23 | 0.87 | 0.128 | −2.19 |

Weights are half equal and half a softmax of each window's log-likelihood on the most
recent 21 days. Shrinkage is normal-normal toward 0 with `GROWTH_PRIOR_SD_WK = 0.060`
(a mature filovirus outbreak running ~500 confirmed cases/week does not plausibly change
its sustained weekly growth by more than ~±12 %/wk; 0.060 puts that at 2 sd). The
weighted mean of the shrunk slopes is **+0.736 %/week**.

**Plus the empirical recalibration of §2.1: +2.265 %/week.** Central weekly growth of
reported confirmed cases: **gC = +3.00 %/week.** Posterior sds are inflated by
`GROWTH_SE_INFLATE = 1.45`.

For context, the deaths series' own BMA slope is +3.27 %/wk — it is *not* used as a free
trend (see §4.4).

### 4.2 Level

`L0` is a blend of three day-of-week-neutral per-day estimators at the anchor:

```
L0 = 0.40 × BMA intercept (69.1/day) + 0.35 × 7-day rate (72.7/day) + 0.25 × 14-day rate (70.4/day)
   = 70.71 cases/day  =  495.0 confirmed cases/week
```

against an observed 509 in the week to the anchor. Multiplicative uncertainty
`LEVEL_LOG_SD = 0.055`. No calibration level shift is applied, for the reason in §2.1.

### 4.3 Simulation

400 000 paths over the 29 days 2026-10-25 → 2026-11-22 (`_model.py`, seed 20261027):

* per-path growth drawn from the BMA mixture **plus the calibration shift**, plus a daily
  random walk (`GROWTH_RW_SD_DAY = 0.0075`, widened from 0.0065 because the +4 horizon of
  the previous rounds covered only 1 of 2 scored observations inside its 90% band);
* a one-off regime step somewhere in the window (`P_REGIME_STEP = 0.33`, sd 7.5 %/wk);
* a shared daily reporting-activity multiplier (`SHARED_DAY_LOG_SD = 0.055`) applied to
  both metrics, which is what reproduces their observed same-day co-movement;
* day-of-week factors; negative-binomial observation noise with k estimated on the last
  56 days (k_cases 34.8, k_deaths 29.3);
* `+1` covers days 1…8 (an 8-day bridging interval, because the anchor is a Saturday and
  the first horizon Sunday is 2026-11-01); `+2…+4` are the three following 7-day windows.
  Asserted in code: the day counts per window are exactly [8, 7, 7, 7].

### 4.4 Deaths are modelled as cases × a mean-reverting death:case ratio

Deaths are **not** given their own free log-linear trend. On the 13 clean anchor-aligned
weeks the weekly log death:case ratio has an AR(1) coefficient of ~0.02 and a log sd of
0.079, which is about what pure counting noise on ~500 cases and ~250 deaths a week
already produces; extrapolating the deaths series' own +8…+12 %/wk short-window slope
would be extrapolating that noise. Empirically the contemporaneous ratio is also the
tighter relation: over the last 12 weeks the same-week ratio spans 0.447–0.561 while the
one-week-lagged ratio spans 0.376–0.668. That is what one expects when a large share of
deaths are community deaths confirmed by post-mortem swab — the same report creates a
confirmed case *and* a confirmed death on the same day.

So λ_D(d) = λ_C(d) × ρ(d), with log ρ an Ornstein–Uhlenbeck path:

```
log ρ(d) = log ρ̄ + (log ρ₀ − log ρ̄)·exp(−φ d/7) + δ·d
ρ₀ = 0.5383   (0.40 × BMA ratio + 0.35 × 7-day ratio 0.5501 + 0.25 × 14-day ratio 0.5122)
ρ̄ = 0.5048   (13-week anchor-aligned geometric mean, log sd 0.0791), drawn with sd 0.035
φ  ~ U(0.35, 1.60) per week   — slowed from (0.50, 2.00); a faster snap back to ρ̄ is what
                                produced the 2026-10-20 deaths miss in the opposite direction
δ  ~ N(+0.010, 0.015) per week — the capped, halved calibration drift of §2.1
```

Median reported death:case by horizon: 0.532, 0.521, 0.522, 0.526.

### 4.5 Reporting-layer events priced into the window

| event | probability | size | where |
|---|---|---|---|
| strike already running at the anchor | `P_STRIKE_RUNNING = 0.60` | 6.0 ± 3.5% loss, 1–2 weeks, 50% caught up after | week +1 |
| a further stoppage later | `P_STRIKE_NEW_LATER = 0.25` | same | weeks +2/+3 |
| backlog / reconciliation release | `P_BACKLOG = 0.15` | +12 ± 6% | any one week |

The strike loss is kept small deliberately. Nia-Nia is one health zone of Mambasa
territory and the Bunia stoppage is of the community-engagement pillar only, not of the
laboratory, whose national throughput *rose* over the same days (§3.2). And the previous
round priced a week-+1 reporting dip that **did not occur** — the anchor week reported 509
confirmed cases against 477. Resulting mean weekly multipliers: **0.968, 0.988, 1.013, 1.007**.

### 4.6 Intervention effects: assessed, and the pharmaceutical one set to zero

* **Non-pharmaceutical, included.** The North Kivu package of 13 measures (19 October,
  open-ended) is given `P_NPI_TRANSMISSION = 0.45` of a `NPI_GROWTH_EFFECT = 1.5 %/week`
  reduction in growth, starting only from **day 14** (2026-11-07), because a transmission
  effect cannot show in *reported confirmed cases* before roughly two generation intervals.
  North Kivu is ~43% of national notifications, and the fare evidence says the rule is
  being enforced; against that, the same province is where nosocomial chains are still
  igniting, and the previous "Stop Ebola" day drew public criticism as an admission of
  failure. 0.45 × 1.5 %/wk is a deliberately modest central effect.
* **Pharmaceutical, assessed and set to ZERO** (`PHARMA_GROWTH_EFFECT = 0.0`). No vaccine or
  therapeutic is approved against Bundibugyo virus. Ervebo use is frontline-only and
  research/compassionate: at the anchor Beni had vaccinated 600 of a 7 105 zonal target
  (8.4%) with **zero doses in stock** (INSP, 20 October); Ituri's frontline campaign was
  suspended on 19 October pending national research-committee validation at a cumulative
  1 260–1 613 people; Bas-Uélé's vaccines, funds and ultra-cold chain were still
  insufficient on 22–24 October. The **Tumaini** ring-vaccination trial enrolled its first
  participants in Bunia on **23 October** — four days before the forecast date. The
  **Partners** therapeutic trial has enrolled 520 participants across five treatment
  centres since 2 July: ~32/week against ~500 confirmed cases/week, i.e. **~6% of cases**,
  with no efficacy result against Bundibugyo virus reported inside the cutoff. Even a large
  mortality benefit confined to 6% of cases would move weekly reported deaths by low single
  digits, well inside the noise. Zero mean is the honest call, and the uncertainty bands
  already span it.

### 4.7 Ascertainment inside the window

The Numbers forecast **reported** counts, so ascertainment enters only as *drift*:
`ASCERT_DRIFT_MEAN_DAY = 0.0`, `ASCERT_DRIFT_SD_DAY = 0.0020` — **stable ascertainment
assumed**, symmetric band. Up: testing throughput rising at flat positivity (§3.2);
contacts under follow-up rose to 37 552 on 24 October with the follow-up rate at 87.1%,
against 79.7% on 20 October. Down: the strikes and the Bafwasende withdrawal; Nord-Ubangi
with no treatment or isolation facility and unclassifiable alerts; Bas-Uélé's
point-of-entry network still non-functional; Tshopo's river ports unscreened on Sundays.

### 4.8 Result (medians; all nineteen quantiles are in the CSV)

| metric | type | +1 (8 d, 11-01) | +2 (11-08) | +3 (11-15) | +4 (11-22) |
|---|---|---|---|---|---|
| cases | new | **556** [90%: 462–665] | **514** [404–648] | **540** [402–728] | **548** [381–799] |
| cases | cumulative | **10 520** [10 426–10 629] | **11 036** [10 862–11 237] | **11 578** [11 303–11 919] | **12 127** [11 711–12 685] |
| deaths | new | **296** [240–362] | **268** [205–345] | **282** [204–388] | **288** [194–429] |
| deaths | cumulative | **5 137** [5 081–5 203] | **5 406** [5 306–5 524] | **5 689** [5 533–5 884] | **5 979** [5 744–6 293] |

As weekly-equivalent rates (dividing the 8-day +1 window by its day-of-week exposure):
cases **488, 514, 540, 548** per week against `W_now` = 495; deaths **257, 268, 282, 288**
against `W_now` = 266. The +1 dip is the strike; thereafter the +3.0 %/wk trend carries,
less the NPI effect from day 14.

**Interval width.** The 90% width of new cases goes 203 → 244 → 326 → 418 (as a share of
the median: 0.37 → 0.47 → 0.60 → 0.76). Three things widen it with horizon: the trend
uncertainty compounds linearly in log space (posterior sd ≈ 3 %/wk × k weeks), the growth
random walk accumulates as √days, and the one-off regime step has more room to act. The
negative-binomial observation noise is the only component that does *not* grow. The +1
window is additionally the narrowest in *relative* terms because it is 8 days rather than 7,
so observation noise averages over more days. Cumulative intervals are much narrower in
relative terms than `new` intervals, because a cumulative quantile is anchored on 9 964
already-banked cases.

**Joint distribution, not added quantiles.** `new` and `cumulative` come from the *same*
paths: on every path cumulative = anchor + Σ new. Quantiles are then taken of each. At +1
this makes cumulative quantile = anchor + new quantile exactly (verified in `_validate.py`
for all 19 levels, both metrics); at +2…+4 it does not, and the CSV's cumulative +2 90%
upper of 11 237 is correctly **less** than 10 629 + 648 = 11 277, because the paths that
deliver a high +1 are not the same paths that deliver a high +2.

### 4.9 Sanity checks against independent benchmarks

| benchmark for the week to 2026-11-22 | cases |
|---|---|
| last week persists | 509 |
| mean of the last three weeks | 473 |
| extrapolation of the 4-week trend (+6.3 %/wk) | 655 |
| extrapolation of the 8-week trend (−1.3 %/wk) | 482 |
| IDM spatial model, Rt 1.11 ⇒ +5.4 %/wk (calibrated to 2 Aug) | 632 |
| **this forecast** | **548** |

The median sits between persistence and the recent-trend extrapolation, below the two
growth-based benchmarks and above the two decline-based ones.

`_sensitivity.py` moves one judgment call at a time (60 000 draws each; a BASE re-run at
the end of the sweep reproduces BASE exactly, confirming no leakage between variants).
Deviation of the **+4 new** median:

| variant | cases | deaths |
|---|---|---|
| no calibration correction | −8.0% | −8.0% |
| full calibration (shrink 1.0, +5.03 %/wk) | +10.8% | +10.8% |
| growth prior sd 0.040 / 0.090 | −0.7% / +0.4% | −0.7% / +0.3% |
| level all on the 7-day rate / all on the BMA intercept | +2.9% / −2.4% | +3.1% / −2.1% |
| NPI effect certain at 3 %/wk / no NPI effect | −3.8% / +1.1% | −3.8% / +1.0% |
| no strike / strike certain and twice as deep | −0.2% / +0.2% | +0.0% / +0.0% |
| ρ pinned at the anchor / ρ snaps back (φ 2–4) | +0.0% / +0.0% | +5.9% / −0.3% |
| no death:case drift / uncapped 4.0 %/wk drift | +0.0% / +0.0% | −3.5% / **+11.8%** |
| backlog twice as likely | +0.4% | +0.3% |

The calibration correction is by far the largest single lever, which is why §2.1 documents
its derivation and its caps in full. The strike nets out by +4 because of the catch-up.

---

## 5. Deliverable 3.2 — Turning points

### 5.1 Current dynamics, on **new** counts only (never cumulative)

* **New confirmed cases.** Weekly: 395 → 477 → 434 → 477 → **509**. Three-week log slope
  **+7.97 %/wk**, five-week +5.07 %/wk, eight-week −2.24 %/wk. Day-of-week-neutral daily
  rate 72.7/day over 7 days, 70.4/day over 14, 67.8/day over 28 — i.e. the short rate is
  above the long rate, the signature of a mild upturn. Implied doubling time at the
  model's central +3.0 %/wk is **23.1 weeks**; at the three-week slope, 8.7 weeks. An Rt
  proxy at a 14-day generation interval, Rt ≈ exp(r·T_g), is **1.062** centrally and 1.173
  at the three-week slope — just above threshold, and consistent with the IDM model's
  realised Rt of 1.11 for August. Realised five-week log sd of the weekly counts, U_cases = **0.099**.
* **New confirmed deaths.** Weekly: 202 → 213 → 222 → 225 → **280**. Three-week slope
  **+11.61 %/wk**, five-week +7.08 %/wk, eight-week −1.19 %/wk. The latest week is a
  clear step up, but it is +9% on the ratio expectation (509 × 0.505 = 257) against a
  Poisson sd of ~16 on 257, i.e. ~1.4 sd — inside noise. The deaths:cases ratio for that
  week, 0.550, is the highest since 15 August and sits against a 13-week geometric mean of
  0.5048 with a log sd of 0.079. Realised five-week log sd, U_deaths = **0.125** — deaths
  are the noisier series, and that is why their regime split is more diffuse.

### 5.2 How the probabilities come out of the Numbers distribution

The **same 400 000 paths** that produce §4.8. For each path and each horizon k the window
count is converted to a day-of-week-neutral weekly rate (so the 8-day +1 window is
comparable with a 7-day week), and the net log change at the **endpoint** is

```
r = log( rate_k / W_now ),   W_now = L0 × 7   (cases 495.0/wk, deaths 266.4/wk)
```

The current regime extrapolates as `μ_k = m × centre_k` where centre_k is the number of
weeks from the centre of the anchor week to the centre of window k (1.071, 2.143, 3.143,
4.143) and `m` is the model's own central growth: **m_cases = +3.00 %/wk** and
**m_deaths = m_cases + the ratio drift = +4.00 %/wk**. Classification, mutually exclusive
and exhaustive by construction:

```
continued_trend : |r − μ_k| ≤ b_k
reacceleration  : not continued AND r > μ_k + b_k AND r > +θ_k
peak_decline    : not continued AND r < μ_k − b_k AND r < −θ_k
plateau         : everything else (including up-then-down paths, since r is the endpoint)
```

with `b_k = max(0.105 + 0.022k, 0.90·U)` and `θ_k = max(0.115 + 0.027k, 0.90·U)`. The floor
at 0.90 × the realised five-week weekly log sd is what stops an ordinary sawtooth week
being scored as a change of dynamics. This round the floors do not bind for cases
(0.90 × 0.099 = 0.089 < 0.105) and bind marginally for deaths at +1
(0.90 × 0.125 = 0.112 > 0.105).

Path weights are summed in each bin — the median is never classified on its own. Rounding
to 2 dp is repaired so that `plateau + peak_decline + reacceleration = any_substantial_change`
and `continued_trend = 1 − any_substantial_change` hold exactly in the CSV.

### 5.3 Result

**Cases**

| horizon | μ_k | band b_k | median rate ÷ W_now | P(rate > W_now) | continued | any | plateau | peak_decline | reacceleration |
|---|---|---|---|---|---|---|---|---|---|
| +1 | +3.2% | 0.105 | 0.986 | 0.45 | **0.62** | 0.38 | 0.12 | 0.18 | 0.08 |
| +2 | +6.4% | 0.127 | 1.038 | 0.61 | **0.62** | 0.38 | 0.13 | 0.11 | 0.14 |
| +3 | +9.4% | 0.149 | 1.091 | 0.69 | **0.60** | 0.40 | 0.13 | 0.08 | 0.19 |
| +4 | +12.4% | 0.171 | 1.107 | 0.69 | **0.57** | 0.43 | 0.16 | 0.08 | 0.19 |

**Deaths**

| horizon | μ_k | band b_k | median rate ÷ W_now | P(rate > W_now) | continued | any | plateau | peak_decline | reacceleration |
|---|---|---|---|---|---|---|---|---|---|
| +1 | +4.3% | 0.112 | 0.966 | 0.39 | **0.55** | 0.45 | 0.12 | 0.27 | 0.06 |
| +2 | +8.6% | 0.127 | 1.006 | 0.51 | **0.53** | 0.47 | 0.20 | 0.18 | 0.09 |
| +3 | +12.6% | 0.149 | 1.058 | 0.62 | **0.53** | 0.47 | 0.22 | 0.12 | 0.13 |
| +4 | +16.6% | 0.171 | 1.081 | 0.63 | **0.50** | 0.50 | 0.24 | 0.12 | 0.14 |

Reading it. For **cases** the risk is front-loaded on the *downside* and back-loaded on the
*upside*: `peak_decline` falls 0.18 → 0.08 because the only thing that can produce a sharp
near-term drop in the reported curve is the strike suppression of week +1, while
`reacceleration` rises 0.08 → 0.19 because a genuine upward regime shift needs time to show
through two generation intervals. The series is defined on *reported* counts, so a reporting
artefact legitimately moves these numbers — the +1 `peak_decline` mass is substantially a
reporting-dip probability, not a transmission call.

For **deaths** every cell is more diffuse (U_deaths = 0.125 against U_cases = 0.099) and
`continued_trend` never exceeds 0.55. The high +1 `peak_decline` of 0.27 is the mirror image
of the anchor week: the model's central path takes reported weekly deaths from 280 back to
~257–268 as ρ reverts from 0.538 toward ~0.52, and with a one-week log sd of 0.125 roughly a
quarter of paths land more than 11.5% below `W_now`. `plateau` grows with horizon
(0.12 → 0.24) because as μ_k rises to +16.6% a flat outcome becomes an increasingly clear
departure from the regime line rather than a continuation of it.

Non-monotonicity across horizons is expected and permitted: these are point-in-time
probabilities, not cumulative ones.

---

## 6. Deliverable 3.3 — Spillover

### 6.1 The base rate is still the dominant fact

Uganda's last confirmed case in this outbreak was **2026-06-21**
(`data/processed/uganda/numerical_data_uganda_cases.csv`, cumulative stuck at 20). **No
land-border neighbour has reported a confirmed BDBV case between then and the anchor** —
125 days, **17.857 weeks** — while DRC ran 395–651 confirmed cases a week throughout.

Two "half events" sit in that window, both importations that crossed or originated in
Uganda and that **Uganda did not confirm**: the Kenya index case transited Kampala by road
on 2 October and flew out of Entebbe on 3 October; Nigeria's index case travelled from
Uganda on 3 October and was confirmed in Abuja on 20 October. Four incompatible accounts of
where she was infected are circulating (AP via PBS News 20 October; Uganda's health ministry
says she only transited after a business trip to eastern Congo; WHO says the source is
unknown). They are counted as **`OBS_EVENTS = 0.60`**, cut from 0.75 in the first draft of
the model because Uganda closed out **all 60 contacts** it traced around the Kenyan transit
case on 25 October with **no secondary infection** and no case in the border district of
Kasese, and because all eight Kenyan secondary cases arose inside quarantine. Neither
near-miss produced a confirmed case in a land-border neighbour.

```
Gamma(1.2, 9.0) prior on the weekly ANY hazard, updated with 0.60 events in 17.857 weeks
κ_raw = (1.2 + 0.60) / (9.0 + 17.857) = 0.06702 /week
κ     = 1.18 × 0.06702 = 0.07909 /week          (KAPPA_UPLIFT = 1.18)
```

The 1.18 uplift is for what changed after the base period. **Up:** Mahagi re-affected on the
Ugandan border on 21 October; the Ania nosocomial cluster at **Aru**, which faces both
Uganda and South Sudan; WHO's 19 October trend analysis putting the largest health-zone
increases on the Uganda-facing axis (Mandima, Mambasa, Mabalako, Oicha, Beni); Nord-Ubangi
on the CAR border with three cases, no treatment or isolation facility, a confirmed case
escaped and a family at Yakoma refusing isolation; Bas-Uélé's point-of-entry network still
non-functional; three bodies repatriated from Burundi and Kinshasa to the Kavimvira crossing
at Uvira on 20 October, **none swabbed**. **Down:** the one proven exportation chain
(Kenya) stayed inside quarantine; Uganda's contact follow-up closed clean; the North Kivu
movement package has been in force since 19 October.

### 6.2 Allocation across the nine neighbours

```
λ_i ∝ pressure_i^0.65 × movement_i^0.75 × detection_i × exit_leak_i ,  normalised to sum to κ
```

* **pressure_i** = weekly national confirmed cases (509) × province share (Dirichlet,
  concentration 120, centred Ituri 0.470, North Kivu 0.430, Haut-Uélé 0.055, Tshopo 0.028,
  Bas-Uélé 0.010, Nord-Ubangi 0.006, Sud-Ubangi 0.001) × the share of that province's cases
  arising in health zones adjoining neighbour i × a relative under-ascertainment adjustment
  (Ituri 1.00, North Kivu 1.10, Haut-Uélé 1.30, Tshopo 1.45, Bas-Uélé 2.20, Nord-Ubangi 2.60,
  Sud-Ubangi 2.00) that converts reported cases into *true* border pressure. A floor of
  0.8% of the national weekly count keeps every neighbour non-zero, justified by
  demonstrated long-range internal movement.
* **movement_i** is measured only for Uganda (§1.1, 4 357 passengers/day across seven PoEs,
  every one opposite an actively transmitting health zone); the other eight are corridor
  judgments (Rwanda 0.45, Burundi 0.25, South Sudan 0.22, Rep. of the Congo 0.16, CAR 0.14,
  Tanzania 0.10, Zambia 0.08, Angola 0.08) and are flagged as unmeasured in §6.5.
* **detection_i** = P(an importation becomes an officially confirmed, reported case):
  Uganda 0.82, Rwanda 0.80, Burundi/Tanzania/Zambia 0.55, Rep. of the Congo and CAR 0.50,
  Angola 0.45, South Sudan 0.35.
* **exit_leak_i** = P(an infected traveller leaves DRC undetected): CAR 0.95,
  Rep. of the Congo 0.85, South Sudan 0.75, Burundi/Tanzania/Zambia/Angola 0.70,
  Uganda/Rwanda 0.55.
* The **sub-linear exponents** (0.65 on pressure, 0.75 on movement) matter: without them,
  multiplying four factors that all favour Uganda puts ~93% of the hazard on one neighbour,
  which contradicts WHO's assessment that CAR is at particularly high importation risk
  together with Uganda and South Sudan.

Resulting mean weekly hazards: Uganda 0.0610, Rwanda 0.0069, South Sudan 0.0037, CAR 0.0029,
Burundi 0.0014, Rep. of the Congo 0.0013, Tanzania 0.0007, Zambia 0.0006, Angola 0.0005.

### 6.3 Local transmission

`local_transmission` is the importation hazard convolved with an onward-spread probability
and a confirmation lag:

```
P_local(k) = Σ_{j≤k} P(first import in week j) × P_onward,i × P(onward case confirmed within k−j weeks)
P_onward  : Uganda 0.34, South Sudan 0.40, CAR 0.38, Rep. Congo 0.32, Burundi 0.27, Rwanda 0.26,
            Tanzania 0.22, Zambia 0.20, Angola 0.20
confirm-by-lag : [0.03, 0.20, 0.50, 0.72]
```

Uganda's own experience calibrates `P_onward` (5 of its 20 cases were locally acquired).
Kenya's October cluster calibrates it in both directions: eight secondary cases from a
single importation, but **all of them already in quarantine when symptoms appeared**, so
the chain stayed traceable. `P_local ≤ P_imported` is enforced path-wise and again on the
rounded CSV values.

### 6.4 ANY_NEIGHBOUR and the dependence assumption

The nine hazards share **one common lognormal factor** ζ ~ LN(−σ²/2, σ²) with
`SHARED_FACTOR_LOG_SD = 0.45`, applied to every neighbour's λ before the exponential. The
justification is that the drivers really are common: DRC incidence, regional mobility and
the regional screening posture move together. This makes the neighbours **positively
dependent**, so ANY sits strictly inside the Fréchet bounds rather than at the independent
product:

| horizon | max_i p_i | **ANY** | Σ_i p_i |
|---|---|---|---|
| +1 | 0.059 | **0.075** | 0.078 |
| +2 | 0.113 | **0.144** | 0.149 |
| +3 | 0.164 | **0.206** | 0.218 |
| +4 | 0.212 | **0.264** | 0.283 |

(local transmission: ANY = 0.001 / 0.006 / 0.018 / 0.035, bounded by max 0.001 / 0.005 /
0.014 / 0.028 and Σ 0.009 / 0.013 / 0.023 / 0.042.) The bounds are checked on the **rounded**
CSV values in `_write_csv.py` and again in `_validate.py`, because 3-dp rounding of very
small probabilities can otherwise break them.

### 6.5 Full table, and the drivers I could not assess

| neighbour | imported +1…+4 | local +1…+4 |
|---|---|---|
| Uganda | 0.059 · 0.113 · 0.164 · 0.212 | 0.001 · 0.005 · 0.014 · 0.028 |
| Rwanda | 0.007 · 0.014 · 0.021 · 0.027 | 0.001 · 0.001 · 0.001 · 0.003 |
| South Sudan | 0.004 · 0.007 · 0.011 · 0.015 | 0.001 · 0.001 · 0.001 · 0.002 |
| Central African Republic | 0.003 · 0.006 · 0.009 · 0.011 | 0.001 · 0.001 · 0.001 · 0.002 |
| Burundi | 0.001 · 0.003 · 0.004 · 0.006 | 0.001 · 0.001 · 0.001 · 0.001 |
| Republic of the Congo | 0.001 · 0.003 · 0.004 · 0.005 | 0.001 · 0.001 · 0.001 · 0.001 |
| Tanzania | 0.001 · 0.001 · 0.002 · 0.003 | 0.001 · 0.001 · 0.001 · 0.001 |
| Angola | 0.001 · 0.001 · 0.001 · 0.002 | 0.001 · 0.001 · 0.001 · 0.001 |
| Zambia | 0.001 · 0.001 · 0.002 · 0.002 | 0.001 · 0.001 · 0.001 · 0.001 |
| **ANY_NEIGHBOUR** | **0.075 · 0.144 · 0.206 · 0.264** | **0.001 · 0.006 · 0.018 · 0.035** |

No probability is written below 0.001: impossibility is never asserted.

**Drivers I could not assess.** (i) Cross-border passenger volumes for the eight
neighbours other than Uganda — the repository's only measured PoE table is DRC→Uganda, so
those eight movement weights are judgments; (ii) informal and river crossings generally,
and specifically the Ubangi crossings facing CAR and Republic of the Congo, where
Nord-Ubangi's and Sud-Ubangi's traffic is unquantified; (iii) each neighbour's *current*
screening and laboratory readiness, which is reported qualitatively but not as a coverage
rate — Kenya's 97.7% contact-tracing figure is the only quantified non-DRC performance
number in the repository, and Kenya is not a neighbour; (iv) the incubation state of any
traveller already across a border at the cutoff; (v) whether the Nigeria case was infected
in Uganda or in DRC — the governments disagree publicly and WHO records the source as
unknown, which is precisely why it is counted as a fraction of an event rather than as one.

**DRC is the source country and appears in no neighbour row.** Kenya (9 cases), Nigeria
(1 case), France and Germany have all recorded cases in this outbreak but share no land
border with DRC, so none of them is in this CSV.

---

## 7. Deliverable 3.4 — Underreporting (present-state nowcast at the anchor 2026-10-24)

The quantity is the share of true cases (by symptom onset) and true deaths (by date of
death) **up to 2026-10-24** that is **never** reported as confirmed. Reports still pending
are not underreporting; they are §8.

### 7.1 Deaths: community-death arithmetic

```
r_D = f_f · q_f + (1 − f_f) · q_c
```

* `f_f` = share of **true** deaths occurring in care, N(0.185, 0.045) truncated [0.08, 0.34].
  Raised from 0.160 in the previous round: WHO's weekly comparison for 12–18 October records
  deaths in treatment facilities **rising 13.2% (76 → 86)** while community deaths **fell
  14.0% (157 → 135)**, taking the community share of *reported* deaths from 67.4% to
  **61.1%**; treatment capacity also expanded inside the cutoff. The *true* facility share
  must still sit well below the *reported* facility share (~0.39), because facility deaths
  are nearly all confirmed and community deaths are not.
* `q_f` = P(a death in care is reported as a confirmed death), N(0.930, 0.040).
* `q_c` = P(a community death becomes a confirmed death — alert raised **and** body swabbed
  **and** result returned), N(0.430, 0.150) truncated [0.10, 0.90]. The INSP record inside
  the cutoff: Ituri performed 51 of 87 safe-burial alerts (58.6%) on 21 October and 56 of 78
  (71.8%) on 24 October with 20–22 bodies left unswabbed, attributing the failures to
  resistance at Bambu, Mangala, Fataki and Mandima; Tshopo could perform none of six alerts
  on 21 October and left nine bodies unswabbed on 20 October for want of the families;
  South Kivu swabbed 0 of 3 bodies repatriated to the Kavimvira crossing; Bas-Uélé performed
  no safe burial at all on 21–22 October; North Kivu carried 50 of 61 burials over on
  24 October for want of family consent.
* The draws are re-weighted by a Gaussian likelihood on the **observed community share of
  reported deaths**, centred 0.630 with sd 0.055 (WHO 12–18 Oct: 61.1%; INSP daily: 29 of 44
  = 65.9% on 19 October, 23 of 41 = 56.1% on 20 October; widened for the earlier, higher IOM
  0.72 and Africa CDC "≥60%" statements).

Weighted posterior medians: f_f 0.190, q_c 0.386, modelled community share of reported
deaths 0.638 (against the 0.630 datum).

### 7.2 Cases: CFR triangulation, then the direct statements

```
r_C = r_D × CFR_true / CFR_reported
```

* `CFR_reported` is the **eventual** reported CFR among reported cases, approximated as
  deaths(anchor) / cases(anchor − L) with L ~ U{8,…,16} days. The crude same-day ratio
  4 841/9 964 = **0.486** understates it (deaths are still pending among recent cases); the
  resolved-case ratio 4 841/(4 841+2 670) = **0.645** overstates it (recoveries are reported
  late). The lag grid runs 0.514 (L=8) to 0.555 (L=16); weighted median **0.529**.
* `CFR_true` is the true **population** case fatality, N(0.395, 0.070) truncated [0.25, 0.58].
  **Widened this round** to span two literature anchors that disagree by 13 percentage
  points: the EClinicalMedicine evidence map's pooled historical BDBV CFR of **32.8%
  (95% CI 25.8–40.2)** — which is an *ascertained* CFR and therefore an upper bound on a
  true population CFR whose denominator also holds the milder infections that never reach
  surveillance — against the IDM spatial model's posterior median **infection fatality ratio
  of 0.46**. This outbreak's own severe ascertained presentation (North Kivu reported
  57–58%) pulls up. Weighted posterior median 0.378.
* Two likelihoods are then applied to `r_C` directly: a Gaussian centred **0.333** with sd
  0.075 (Africa CDC's "only 30 to 40 percent of cases have been detected", 21 August; AP via
  PBS News, 13 October, "only about a third"), and a soft box on [0.25, 0.50] with softness
  0.055 and weight 0.6 (WHO's "two to four times official figures", 22–25 July; Geographical,
  26 October, "three to four times").
* The community-death datum and the direct statements are evidence about the **same draw**,
  so a single joint weight `w = w_community × w_statement × w_box` is applied and **both
  metrics are read off the same weighted posterior**. That is what keeps the two rows
  mutually consistent.

### 7.3 Result

| metric | quantity | lo90 | lo50 | **median** | hi50 | hi90 |
|---|---|---|---|---|---|---|
| cases | reporting_rate | 0.254 | 0.307 | **0.346** | 0.386 | 0.445 |
| cases | underreporting_rate | 0.555 | 0.614 | **0.654** | 0.693 | 0.746 |
| cases | underreporting_factor | 2.25 | 2.59 | **2.89** | 3.26 | 3.94 |
| deaths | reporting_rate | 0.364 | 0.437 | **0.491** | 0.546 | 0.631 |
| deaths | underreporting_rate | 0.369 | 0.454 | **0.509** | 0.563 | 0.636 |
| deaths | underreporting_factor | 1.59 | 1.83 | **2.04** | 2.29 | 2.75 |

The three quantities are monotone transforms of **one** distribution:
`underreporting_rate = 1 − reporting_rate` and `underreporting_factor = 1/reporting_rate`,
with the bounds swapped (lo90 of the rate maps from hi90 of the reporting rate). Checked at
all 19 levels in `_validate.py`.

Implied at the anchor: **~28 800 true cases** against 9 964 reported, **~9 860 true deaths**
against 4 841 reported, an implied true cumulative CFR of **0.342** — inside the
EClinicalMedicine 95% CI (0.258–0.402) and well below the ascertained 0.486.

Movement from the previous round: cases 0.353 → **0.346**, deaths 0.490 → **0.491**, with
wider case bands. The small downward move in case ascertainment is the net of the
Nord-Ubangi and Bafwasende containment failures, the Nia-Nia and Bunia strikes and the
concealed patients at Wamba against the rising testing throughput.

### 7.4 Signals I could not assess

(i) No serological or capture–recapture study of this outbreak exists in the repository, so
there is no direct estimate of unascertained infections — the one seroprevalence item is
from different provinces and a different period and measures assay seroreactivity, not
confirmed infection; (ii) the suspected-case column has been blank since late May, so
"suspected cases never tested" cannot be quantified nationally — only the daily
alert-investigation rates, which are themselves incomplete; (iii) no age/sex breakdown of
deaths is published, so differential ascertainment by group is unassessable; (iv) the
`national_suspected_cases_under_investigation` column is empty for the whole post-August
series; (v) care-seeking avoidance is documented qualitatively (concealment at Bakanja,
refusal of isolation at Yakoma, flight from a school at Pawa) but never with a denominator.

---

## 8. Deliverable 3.5 — Late reporting (cohort week 2026-10-19 → 2026-10-25)

`current_week_ending = 2026-10-25`, the latest Sunday on or before the forecast date. The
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

The *fast* share is held near 0.30 because Africa CDC reports **more than 70% of new cases
arising outside known contacts**; follow-up of the contacts that *are* listed reached 87.1%
(32 697 of 37 552) on 24 October. The *mid* mean is short because §3.2 shows the laboratory
leg is not the bottleneck — results enter the same day's SitRep — so the delay sits in the
alert and sampling legs. The *slow* share is held up by the concealment evidence (five
hidden patients found at Bakanja on 23 October) and by late presentation. The
*reconciliation* component exists because one actually happened: +369 cases and +236 deaths
entered the series on a single day, 2026-07-22. Each component mean carries a lognormal
multiplier with log sd 0.22.

**Deaths** — three components: fast 0.36 ± 0.08 (mean 1.5 d — the person was already a
confirmed case or died in a treatment centre, so the death enters the same or the next
SitRep; raised from 0.33 because facility deaths are now 38.9% of reported deaths against
~28% in early September), slow (mean 5.5 d — community death needing a post-mortem swab,
transport and confirmation), reconciliation 0.06 (mean 26 d).

Median mean delay: **cases 9.73 days, deaths 5.34 days.**

### 8.2 Result (medians; 90% intervals in brackets)

| metric | quantity | h | median |
|---|---|---|---|
| cases | unreported_this_week | 0 | **0.840** [0.767 – 0.898] |
| cases | late_report_fraction | +1 | **0.482** [0.392 – 0.558] |
| cases | late_report_fraction | +2 | 0.212 [0.142 – 0.280] |
| cases | late_report_fraction | +3 | 0.078 [0.042 – 0.122] |
| cases | late_report_fraction | +4 | 0.033 [0.014 – 0.060] |
| cases | still_unreported_fraction | +1 | **0.356** [0.239 – 0.483] |
| cases | still_unreported_fraction | +2 | 0.141 [0.071 – 0.238] |
| cases | still_unreported_fraction | +3 | 0.061 [0.024 – 0.128] |
| cases | still_unreported_fraction | +4 | **0.028** [0.008 – 0.070] |
| deaths | unreported_this_week | 0 | **0.577** [0.483 – 0.676] |
| deaths | late_report_fraction | +1 | **0.443** [0.383 – 0.496] |
| deaths | late_report_fraction | +2 | 0.079 [0.032 – 0.151] |
| deaths | late_report_fraction | +3 | 0.020 [0.007 – 0.045] |
| deaths | late_report_fraction | +4 | 0.011 [0.003 – 0.021] |
| deaths | still_unreported_fraction | +1 | **0.130** [0.061 – 0.234] |
| deaths | still_unreported_fraction | +2 | 0.051 [0.015 – 0.097] |
| deaths | still_unreported_fraction | +3 | 0.029 [0.006 – 0.062] |
| deaths | still_unreported_fraction | +4 | **0.017** [0.002 – 0.044] |

The identities `unreported_this_week = Σ late_report_+k + still_unreported_+4` and
`still_unreported_+k = unreported_this_week − Σ_{j≤k} late_report_+j` hold **exactly on
every scenario** (maximum path-wise residual 1.1 × 10⁻¹⁶). Quantiles are then taken of the
scenarios, so at the median level the first identity is off by +0.007 for both metrics —
expected, and reported rather than papered over. At every quantile level
`still_unreported` is non-increasing in k and ≤ `unreported_this_week`; enforced in the
writer and checked in `_validate.py`.

### 8.3 Reading

Deaths backfill about twice as fast as cases (mean delay 5.3 d vs 9.7 d) and start from a
much lower right-truncation (0.577 vs 0.840), because a large share of deaths belong to
people who were already confirmed cases, whereas a case must first be found. By +4,
97.2% of the cases that will *ever* be reported and 98.3% of such deaths have arrived — but
that is a share of the *eventually reported* cohort, not of the true cohort (§9.3).

**Signals I could not assess.** (i) The repository contains no line list, so the delay
distribution cannot be estimated from onset-to-report pairs — it is built from the
component structure above and the operational evidence, not fitted; (ii) no reporting-delay
distribution is published for this outbreak by INSP or WHO; (iii) the share of the
reconciliation component is anchored on a single observed event (2026-07-22); (iv) whether
the Nia-Nia strike will produce a *catch-up* release or a permanent loss of those
notifications is genuinely unknown, and is handled in §4.5 as a 50% catch-up rather than
being pushed into the delay distribution.

---

## 9. Cross-deliverable coherence (Step 4)

All arithmetic in this section is produced by `_coherence.py` from the five written CSVs.

### 9.1 Numbers ↔ turning points

They come from **one** object: the 400 000-path predictive distribution in `_draws.json`.
`_model.py` computes the Numbers quantiles and the regime probabilities in the same
function, from the same `newC`/`newD` arrays, with the same day-of-week exposures and the
same `W_now`. No path is classified by its median; every path is binned and the weights
summed. The consistency assertion `abs(mean(gC)·7 − gC_bma) < 2e-3` guarantees the regime
line μ_k is the same trend the paths carry — the bug §2.1 describes is exactly the failure
this assertion now prevents.

The two deliverables therefore agree cell by cell: cases `P(rate > W_now)` = 0.45, 0.61,
0.69, 0.69 against median rate ratios 0.986, 1.038, 1.091, 1.107; deaths 0.39, 0.51, 0.62,
0.63 against 0.966, 1.006, 1.058, 1.081.

### 9.2 Numbers ↔ underreporting

The Numbers forecast **reported** counts, so ascertainment enters them only as *drift*, and
**stable ascertainment is assumed** (`ASCERT_DRIFT_MEAN_DAY = 0`, sd 0.0020/day — a
symmetric ±1.4 %/week band at 1 sd). Nothing in 3.4 is applied as a multiplier to 3.1;
3.4 describes the *level* of ascertainment at the anchor, 3.1 assumes that level persists.

The death-to-case relationship stays consistent with the two metrics' **different**
reporting rates. Deaths are reported 0.491/0.346 = **1.42×** as completely as cases, so the
reported CFR must sit well above the true one, and it does, stably across the window:

| | anchor | +1 | +2 | +3 | +4 |
|---|---|---|---|---|---|
| reported new deaths : cases | 0.550 (obs) | 0.532 | 0.521 | 0.522 | 0.526 |
| reported **cumulative** CFR | 0.486 | 0.488 | 0.490 | 0.491 | 0.493 |
| implied **true** cumulative CFR | 0.342 | 0.345 | 0.346 | 0.347 | 0.348 |

The implied true CFR moves by 0.006 across four weeks and stays inside the
EClinicalMedicine 95% CI throughout — i.e. the Numbers path does not quietly imply a drift
in ascertainment that 3.4 denies.

### 9.3 Late reporting ↔ underreporting

They **partition** the missing reports: 3.4 is what never arrives, 3.5 is the delay among
what does. The 3.5 delay distribution is explicitly *conditional on eventual reporting*, so
there is no double counting. Assuming the cohort week's ascertainment matches 3.4, the
implied share of the cohort's **true** events reported by +k is `reporting_rate × (1 − still_+k)`:

| metric | at week end | +1 | +2 | +3 | +4 | never | still pending at +4 |
|---|---|---|---|---|---|---|---|
| cases | 0.055 | 0.223 | 0.297 | 0.325 | **0.336** | 0.654 | 0.010 |
| deaths | 0.208 | 0.427 | 0.466 | 0.477 | **0.483** | 0.509 | 0.008 |

Each row sums to 1.000000 (never + reported-by-+4 + still-pending-at-+4). Plausibility: by
four weeks out, 33.6% of the cohort week's true cases and 48.3% of its true deaths have been
reported as confirmed — essentially the 3.4 reporting rates, minus the ~1% of each still in
the pipeline. That is the right shape: a cohort four weeks old should have realised nearly
all of its recoverable delay, so its reported share should converge on the long-run
ascertainment rate. It does.

### 9.4 Late reporting ↔ numbers

Late reports arriving inside the horizon windows **are** part of the reported counts in 3.1.
The two are kept consistent by construction: the Numbers model forecasts the *reported*
series directly, and in a stationary-delay regime the weekly reported count equals the
weekly eventually-reported cohort, so the delay distribution shifts no level. What 3.1 has
to price is the **departures** from stationarity, and it prices exactly the ones 3.5
identifies: the week-+1 strike suppression (`P = 0.60`, 6% loss, 50% caught up in +2/+3)
and the reconciliation release (`P = 0.15`, +12%), giving mean weekly multipliers of
**0.968, 0.988, 1.013, 1.007**. The 3.5 reconciliation component (5% of cases, 6% of
deaths, mean 26 days) is the same event seen from the cohort side.

**Reading the recent dip in light of 3.5.** The only visible discontinuity in the series is
the 2026-10-07/08 null pair. It cleared on 10-09 as a three-day increment of 186 cases and
110 deaths — **62.0 cases/day and 36.7 deaths/day**, squarely in line with the surrounding
days (10-06: 63; 10-10: 64). So it was a **publication gap, not a reporting dip and not a
backlog surge**, and it is handled as an exposure interval everywhere rather than as a
signal. There is no evidence of a standing backlog to release: §3.2 shows confirmations
entering the same day's SitRep.

### 9.5 Spillover ↔ the rest

Same anchor (2026-10-24), same hotspot read, same weekly count. 3.3's border pressure term
is built from **the same 509 confirmed cases in the anchor week** that 3.1 starts from, and
scales as pressure^0.65. If the reported series follows the Numbers medians (488, 514, 540,
548 per week), each neighbour's hazard scales by **×0.973, ×1.006, ×1.039, ×1.049** over
+1…+4 — a 5% rise by +4, which is small relative to the 1.18 uplift and well inside the
κ posterior, so the fixed-κ treatment is adequate at this horizon and is noted as an
approximation rather than hidden.

The DRC trajectory enters each neighbour through its *own* border, not through the national
total. Uganda's hazard is 77% of the ANY hazard because the pressure facing it is 209 of the
~305 total border-pressure units: 32% of Ituri's cases and 55% of North Kivu's arise in
zones adjoining Uganda, and those are exactly the provinces §3.3 identifies as carrying the
increase (Mandima +148%, Mambasa +275%, Mabalako +114%, Oicha +65%, Beni +23%), with Mahagi
re-affected on 21 October directly opposite the Goli crossing (593 passengers/day) and the
Ania nosocomial cluster at Aru opposite Vurra (566/day). CAR's hazard is small in absolute
terms but carries the highest *per-reported-case* weight in the model (Nord-Ubangi
ascertainment adjustment 2.60, Bas-Uélé 2.20, exit leak 0.95), which is the §3.1/§3.2 read
that those provinces' reported counts understate their true pressure most.

Conversely, the turning-point picture (§5.3: `reacceleration` rising to 0.19 for cases by
+4) is what makes the spillover probabilities *rise* across horizons faster than a flat
epidemic would imply, and the week-+1 reporting dip in 3.1/3.2 has no effect on 3.3,
correctly — a strike suppresses *notifications*, not *travel*.

---

## 10. What changed this round, and why

| | 2026-10-20 | **2026-10-27** | why |
|---|---|---|---|
| anchor | 10-18: 9 552 / 4 602 | **10-24: 9 964 / 4 841** | six more days of series |
| central case growth | ~+0.3 %/wk | **+3.00 %/wk** | +0.74 %/wk BMA **plus** the +2.27 %/wk empirical recalibration of §2.1 |
| +4 new cases median | 483 | **548** | the above, on a 3% higher level |
| +4 new deaths median | 217 | **288** | cases, plus ρ₀ 0.538 and a +1.0 %/wk ratio drift |
| deaths structure | ρ reverting, φ ∈ (0.5, 2.0) | ρ reverting, **φ ∈ (0.35, 1.60)**, ρ̄ sd 0.030 → 0.035, ρ₀ sd 0.040 → 0.045 | the only two rows outside the 90% band in the whole score were deaths |
| week-+1 reporting dip | priced, did not occur | priced **smaller** (0.60 × 6%) but as an event **already running** | Nia-Nia strike began 23 Oct; last round's dip assumption was wrong |
| cases reporting rate | 0.353 | **0.346** (wider) | containment failures vs rising throughput; CFR_true prior widened to span the EClinicalMedicine and IDM anchors |
| deaths reporting rate | 0.490 | **0.491** | f_f 0.160 → 0.185 on WHO's 12–18 Oct facility/community split |
| ANY imported +4 | 0.253 | **0.264** | Mahagi re-affected, Aru cluster, Nord-Ubangi uncontained — net of Uganda's clean contact close-out, which cut `OBS_EVENTS` 0.75 → 0.60 |

**And one methodological change that outranks all of them:** the previous round's prior-scoring
script compared 7-day forecast rows with whole-window observations, which made the four
previous rounds look wrong by a factor of 2.6. Corrected, they were low by ~24% at the median
with 0.90 coverage — a bias worth correcting, not a collapse. The correction applied here
(+2.27 %/wk on growth, nothing on level) follows directly from that corrected score.

---

## 11. Self-check

`python3 reasoning/code/2026-10-27_all-forecast-full_validate.py` → **ALL CHECKS PASSED**:

```
[anchor] 2026-10-24: confirmed cases 9964, confirmed deaths 4841  (data/processed/DRC_numerical_data_daily.csv)
[numbers]  16 rows
    cases   new medians     556    514    540    548   cumulative medians  10520  11036  11578  12127
    deaths  new medians     296    268    282    288   cumulative medians   5137   5406   5689   5979
[turning_points]  40 rows
    cases   continued 0.62 0.62 0.60 0.57 | any 0.38 0.38 0.40 0.43 | plateau 0.12 0.13 0.13 0.16 | peak 0.18 0.11 0.08 0.08 | reaccel 0.08 0.14 0.19 0.19
    deaths  continued 0.55 0.53 0.53 0.50 | any 0.45 0.47 0.47 0.50 | plateau 0.12 0.20 0.22 0.24 | peak 0.27 0.18 0.12 0.12 | reaccel 0.06 0.09 0.13 0.14
[spread]  80 rows
    ANY imported 0.075 0.144 0.206 0.264 | ANY local 0.001 0.006 0.018 0.035 | Uganda imported 0.059 0.113 0.164 0.212
[underreporting]  6 rows
    cases   reporting_rate median 0.346 [90% 0.254-0.445]  factor median 2.89
    deaths  reporting_rate median 0.491 [90% 0.364-0.631]  factor median 2.04
[future_underreporting]  18 rows
    cases   unreported_this_week median 0.840; sum(late medians)+still_+4 median = 0.833 (path-wise identity exact)
    deaths  unreported_this_week median 0.577; sum(late medians)+still_+4 median = 0.570 (path-wise identity exact)
[frame] forecast_date, anchor_date, days_from_anchor and horizon_date identical across every CSV that carries them
```

Explicitly verified:

* **Row counts** 16 / 40 / 80 / 6 / 18. **Headers** byte-for-byte as specified.
* **Shared frame** `forecast_date = 2026-10-27`, `anchor_date = 2026-10-24`,
  `days_from_anchor = 8/15/22/29`, `horizon_date = 2026-11-01/08/15/22` identical in every
  CSV that carries them; `current_week_ending = 2026-10-25` and
  `horizon_week_ending = current_week_ending + 7k = horizon_date`; every horizon date is a
  Sunday strictly after the forecast date.
* **Numbers** all 19 quantiles ascending in all 16 rows; all non-negative integers;
  cumulative ≥ anchor and non-decreasing across horizons at every quantile; at +1,
  cumulative = anchor + new at **every** quantile for both metrics.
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
  scenario (max residual 1.1 × 10⁻¹⁶) and off by +0.007 at the median level, as expected
  from quantiles of scenarios; `still_unreported` non-increasing in k and ≤
  `unreported_this_week` at every quantile level.
* **Traceability** every current-outbreak figure traces to `data/processed/`,
  `data/*-summaries/` or `data/web_research/` in this repository; every web input in §1.2
  carries its source and date; no forecast value is typed by hand — all five CSVs are
  written by `_write_csv.py` from the four model JSONs.
