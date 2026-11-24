# Four-week-ahead reported-numbers forecast — 2026 Bundibugyo virus disease outbreak, DR Congo

**forecast_date** 2026-11-24 · **information cutoff** 2026-11-24T00:00Z · **country** DRC
**anchor** 2026-11-20 (a **Friday**) — **11,762** cumulative confirmed cases, **5,775** cumulative
confirmed deaths
**output** `forecasts/numbers/2026-11-24_full.csv` (16 rows)

| horizon | date | weekday | days from anchor | block |
|---|---|---|---|---|
| +1 | 2026-11-29 | Sunday | **9** | **9 days**, Sat 21 Nov – Sun 29 Nov (bridging) |
| +2 | 2026-12-06 | Sunday | 16 | 7 days, Mon 30 Nov – Sun 6 Dec |
| +3 | 2026-12-13 | Sunday | 23 | 7 days, Mon 7 Dec – Sun 13 Dec |
| +4 | 2026-12-20 | Sunday | 30 | 7 days, Mon 14 Dec – Sun 20 Dec |

This forecast is about **reported confirmed counts only**. It is not a statement about true
incidence, about under-ascertainment, about spread to new provinces or countries, or about whether
the epidemic curve has turned.

**The headline of this round.** The central path stays **flat**, with a marginally larger downward
tilt than last round (−0.43 %/week against −0.24 %), and that tilt is derived, not chosen. Three
things moved and none of them moved the answer much: (i) every one of the seven national rate
estimators is now negative, where last round three of seven were positive; (ii) the laboratory
evidence, which was the decisive argument in each of the last two rounds, is **neutral** this round
— the apparent 15 % fall in national positivity is entirely an artefact of which four days of each
week INSP's narrative happens to report, and the full weeks are 438 then 446 cases on unchanged
testing effort; (iii) an unusual concentration of **dated reporting stoppages** now sits at the
start of the +1 block, which widens the left tail without moving the median.

---

## 0. Sources

### 0.1 In repository — the only source of current-outbreak counts

| file | what is taken from it |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | **every** case and death figure in this forecast: the anchor, the weekly blocks, the daily increments, the day-of-week factors, the suspected-in-isolation pool. |
| `data/processed/DRC_numerical_data_daily_metadata.json` | column definitions. |
| `data/spread-summaries/spread_summary.json` | the INSP national SitRep sentence for each reporting day, carrying the **provincial split** of that day's new confirmations and the **community-death / treatment-centre-death split**. Parsed day by day and validated against the CSV. |
| `data/context-summaries/context_summary.json` | the **national laboratory denominator** (samples analysed and positivity per day), bed occupancy, security/strike/supply/surveillance narrative, and WHO's 15 November statement on DHIS2 completeness. |
| `data/npi-summaries/npi_summary.json` | the **national contact-follow-up rate** and contacts under follow-up per day; ring opening, decontamination, safe-and-dignified-burial coverage. |
| `data/pharma-summaries/pharma_summary.json` | the vaccination narrative. |
| `data/web_research/{flexible,effectiveness,other_findings,acceptance}_summary.json` | screened external material, newest entries dated **2026-11-23**, inside the cutoff. Used for qualitative context and artefact sizing. **No number from it enters the model's level, rate or κ.** |
| `data/raw/bdbv2026_mobility_data/`, `data/processed/README_bdbv2026_mobility_data.md` | read; **not used** — see §12. |
| `data/processed/uganda/` | read; the Uganda series ends 2026-07-28 at 20 confirmed cases with no new case since 2026-07-26. DRC-only forecast; not used. |
| `forecasts/numbers/*_full*.csv`, `reasoning/2026-11-17_numbers-forecast-full.md` | the previous rounds, scored in §2. Treated as a prior, not copied. |

### 0.2 Web — context and cross-check only; no model input

* US CDC Center for Forecasting and Outbreak Analytics, *Scenario assessment: 2026 Ebola disease
  outbreak caused by Bundibugyo virus in the DRC*,
  <https://www.cdc.gov/cfa-qualitative-assessments/php/data-research/eboladrc2026-scenarioassessment.html>,
  **assessment date 2 November 2026** (indicators as of 30 October), *fetched 2026-11-24* — still
  the latest edition, i.e. **not updated in the three weeks since last round**. Scenario C (very
  large, sustained outbreak) most likely; several indicators consistent with Scenario B; **no**
  indicator consistent with Scenario A. On the trend it says the outbreak "may have stabilized based
  on reported cases" while growth continues in some areas, cases are spreading to new areas, and the
  apparent stabilisation may reflect reporting lags. This is a preparedness scenario set, not a
  forecast; no number is taken from it. It is the only public scenario analysis for this outbreak,
  and the published central path here — flat, with the fan spanning both a sustained decline and a
  re-acceleration — sits where that assessment sits.
* One bounded search for a published weekly-case forecast for this outbreak returned none
  (`WebSearch`, 2026-11-24). No external forecast of DRC reported counts exists to compare against.

*Methods* cited for the model family (methods only; no outbreak number taken from them):
Chowell, Tariq & Hyman, *BMC Medicine* 2019;17:164 (sub-epidemic wave framework);
Roosa et al., *J R Soc Interface* 2020;17:20200447 (damped growth rates for short-term DRC Ebola
forecasts); Worden et al., *PLoS NTD* 2019;13(8):e0007512 (Monte-Carlo percentile intervals).

### 0.3 In-repo screened research used for qualitative context and artefact sizing

All of the following reach this forecast **through** `data/web_research/`; the URLs and dates are
those recorded in the repository's own `source_history` fields.

| date | source | what is used |
|---|---|---|
| 15 Nov 2026 | WHO AFRO report, `context_summary.json` (`2026-11-15_afro_who_reports.pdf`) | "Case counts for the most recent weeks are systematically incomplete, so the apparent recent decline cannot be taken at face value": DHIS2 confirmed cases **by week of symptom onset** peaked late July–mid August, stayed above 400/week to mid-September and have declined gradually since, to **370 in week 43 and 306 in week 44**, but weeks 44–46 are incomplete (onset-to-report delay median 5 days, 90th percentile 14 days). |
| 20 Nov 2026 | WHO *Disease Outbreak News* via ReliefWeb, <https://reliefweb.int/report/democratic-republic-congo/disease-outbreak-news-ebola-disease-caused-bundibugyo-virus-democratic-republic-congo-kenya-and-nigeria-20-november-2026> | Third IHR Emergency Committee met 17 November; on 18 November the Director-General determined the event **continues to constitute a PHEIC**; updated Temporary Recommendations "in the coming days". |
| 16 Nov 2026 | Radio Okapi, <https://www.radiookapi.net/2026/11/16/actualite/sante/rdc-la-guerre-et-ebola-aggravent-une-crise-alimentaire-qui-menace-30> | WHO emergency programme director Chikwe Ihekweazu: Mongbwalu, Nyankunde, Nizi, Rwampara (Ituri) and Butembo (North Kivu) brought under control; transmission still high in Bunia although new cases there are declining; progress "real but fragile and not enough"; **"up to 500 new cases still reported weekly"**. |
| 13 Nov 2026 | Actualite.cd, <https://actualite.cd/2026/11/13/ebola-en-rdc-malgre-le-renforcement-de-la-riposte-la-transmission-reste-active-dans> | Incident manager Dr Steeve Ahuka: **"Tshopo has gone more than 42 days without a case"**, parts of Bas-Uele more than 30 days, transmission persisting around Mambasa and Beni. Contradicted by the series — see §4.4. |
| 22–23 Nov 2026 | WHO DG's X post via Al Jazeera, <https://www.aljazeera.com/news/2026/11/23/who-chief-calls-for-peace-amid-heavy-fighting-in-ebola-hit-dr-congo-region>; Senego/RFI, <https://senego.com/rdc-une-equipe-de-riposte-contre-ebola-evacuee-apres-pres-de-48-heures-bloquee_2027214.html> | Heavy fighting from 21–22 November near a hospital in the **Mangala health zone (Djugu, Ituri)**; a WHO/partner response team sheltered in the maternity ward for close to **48 hours** and was evacuated to Bunia on the evening of 23 November; hospital activities and the wider response reported disrupted. Attributed to army–CRP (Thomas Lubanga) clashes in Djugu. → artefact **A6**. |
| 20 Nov 2026 | Radio Okapi, <https://www.radiookapi.net/2026/11/20/actualite/sante/riposte-contre-ebola-les-agents-disiro-annoncent-une-greve-pour-reclamer> | Staff of the **Isiro** Ebola treatment centre (Haut-Uélé) announced on 19 November a **"grève sèche"** from Saturday **21 November** over unpaid August–November salaries, suspending services until a satisfactory response; no outlet reports whether it began, and no government reaction. → artefact **A7**. |
| 12–22 Nov 2026 | Radio Moto, <https://www.radiomoto.net/2026/11/12/nord-kivu-ebola-des-prestataires-des-cte-de-butembo-katwa-et-musienene-entament-une-greve-illimitee/>; Radio Okapi 15 Nov; CongoQuotidien 22 Nov | **Unlimited strike** of providers at the Butembo, Katwa and Musienene treatment and transit centres (North Kivu) from 12 November over two months of arrears, still reported on 22 November. → artefact **A1**. |
| 17–20 Nov 2026 | Radio Moto, <https://www.radiomoto.net/2026/11/17/ituri-des-fosa-suspendent-les-soins-suite-aux-menaces-de-mort-a-lwemba/>; Radio Okapi, <https://www.radiookapi.net/2026/11/20/actualite/sante/insecurite-et-ebola-entrainent-la-fermeture-de-plusieurs-structures> | All health facilities of the **Lwemba** health area (Mambasa, Ituri) suspended services after death and arson threats, no resumption reported as of 23 November; a health-authority assessment of 19 November finds **7 of 17 public health centres closed in Mambasa-Centre** and four private health posts stopped, the Juhudi health centre at Niania burnt and Bafwakoa closed after an ADF attack; Bafwasende (Tshopo) interrupted more than three weeks. → artefacts **A1/A6**. |
| 23 Nov 2026 | Actualite.cd, via `acceptance_summary.json` | First confirmed case in the **Kibirizi health zone** (CEPROMI health area, Kanyabayonga, Rutshuru, North Kivu); the reference health centre locked down. → artefact **A9**. |
| 23 Nov 2026 | Œil d'Afrique, <https://oeildafrique.com/2026/11/23/rdc-ebola-rutshuru-kanyabayonga/> | Wapinda health zone (Nord-Ubangi) local actors say the response there has been abandoned, with no isolation unit and no treatment centre. Single outlet relaying a local advocacy group. → artefact **A9**. |
| 18–23 Nov 2026 | `other_findings_summary.json` (TASS, Al Jazeera, Newsweek, Contagion Live, TIME, AFP, Anadolu, CongoQuotidien, Reuters) | **Flagged, not resolved:** outlets published materially different national tolls over six days with different attributions and cut-offs. Recorded in §4.5; the in-repo CSV wins. |
| 17–18 Nov 2026 | Radio Okapi, <https://www.radiookapi.net/2026/11/18/...> (mining funding, via `other_findings_summary.json`) | US$1.1 million raised by mining-sector actors handed to the response on 17 November; no companies, provinces, breakdown or disbursement schedule given. Not in the central path. |

**Deliberately not used.** The repository's screened research also contains laboratory-assay and
vaccine-construct material. That is operational biological-methods content, outside this task's
safety boundary; it was not opened for content, not summarised and not used. Nothing in this
forecast depends on it. Where a source mixes safe population-level findings with such content (for
example the laboratory narrative), only the high-level counts of *samples analysed* and *positivity*
are taken.

### 0.4 Scripts (all under `reasoning/code/`, all run with `/usr/bin/python3 -I`)

| script | role | output |
|---|---|---|
| `2026-11-24_numbers-forecast-full_fit.py` | frame: anchor, horizons, Friday-ending weekly blocks, paces, log-linear fits, day-of-week factors, provincial daily/weekly splits, laboratory denominators (with a day-by-day check against the CSV), isolation pool, contact follow-up, and a score of every past round | `..._frame.json` |
| `2026-11-24_numbers-forecast-full_ratecheck.py` | walk-forward one-block and multi-block backtest of 16/20 estimators of the national weekly series; provincial-sum vs national; sign stability; lag-1 autocorrelation | `..._ratecheck.json` |
| `2026-11-24_numbers-forecast-full_kappacheck.py` | walk-forward backtest of ten estimators of κ; community-death share | `..._kappacheck.json` |
| `2026-11-24_numbers-forecast-full_scoreprior.py` | re-scores every past round's horizons with a **day-of-week-aware** completion of partly observed blocks | `..._scoreprior.json` |
| `2026-11-24_numbers-forecast-full_evidence.py` | **new this round** — the derived indicator arithmetic quoted in §4, including the laboratory-dilution test and its subset-representativeness check | `..._evidence.json` |
| `2026-11-24_numbers-forecast-full_model.py` | the forecast: central path, width calibration, 400,000-path simulation, **writes the CSV** | `forecasts/numbers/2026-11-24_full.csv`, `..._sim.json` |
| `2026-11-24_numbers-forecast-full_validate.py` | independent self-check of the published CSV against the raw series | `..._validate.json` |
| `2026-11-24_numbers-forecast-full_sensitivity.py` | how far the answer moves under each alternative judgement | `..._sensitivity.json` |

No forecast value is typed into any script. Every published number is produced by `..._model.py`
from named constants, and every named constant has its basis in a comment beside it.

---

## 1. Anchor and horizons — verified

`..._validate.py` re-derives the anchor from `DRC_numerical_data_daily.csv` without reference to the
runtime contract: the latest date on or before the cutoff reporting either cumulative confirmed cases
or cumulative confirmed deaths is **2026-11-20**, with **11,762 cases / 5,775 deaths**
(cumulative CFR 0.4910). This agrees with the pipeline contract. All four horizon dates are Sundays
strictly after the forecast date, and `days_from_anchor` is **9 / 16 / 23 / 30**.

**The anchor is a Friday**, which has two consequences the previous five rounds did not have:

1. **The +1 block spans nine days** (Sat 21 Nov – Sun 29 Nov) and contains **two Saturdays** (the
   lightest reporting day, factor 0.840) and **two Sundays** (the heaviest, 1.140). Those nearly
   cancel: the raw nine-day day-of-week multiplier is **0.9978**, against 1.0266 for last round's
   eight-day Saturday-anchored block. The day-of-week term is therefore essentially neutral this
   round (§7.2).
2. **The whole weekly series is re-cut Friday-ending.** Every Friday boundary from 2026-07-10 to
   2026-11-20 is present in the CSV, giving **20** complete blocks; 2026-06-26 is absent and simply
   truncates the history. Re-cutting changes the block values, so the backtests of §3 and §8 are
   re-run on the re-cut series rather than carried over.

**Calendar gaps** in the last ten weeks: 2026-10-07 and 2026-10-08 (recoveries reported, cases and
deaths not) and 2026-11-02 (no row at all). None of the three is a Friday block boundary, so no
weekly block is affected. The 2 November hole still costs the day-of-week estimator one Monday
(2 Nov has no increment) and one Tuesday (3 Nov absorbs two days), which is why the estimation
window stays at 35 days; Monday and Tuesday then have four observations each and every other
weekday five.

**The anchor week is complete and reconciles with the narrative.** The INSP national sentence exists
for all seven days (14–20 November) and the case totals reconcile **exactly** with the CSV:
60 + 56 + 72 + 109 + 67 + 43 + 39 = **446**, and the CSV weekly increment is 11,762 − 11,316 =
**446**. Deaths reconcile on six of seven days; on 16 November the narrative says 39 confirmed deaths
and the CSV increment is 37, a two-death disagreement recorded here and not smoothed (the narrative
week sums to 245 against the CSV's 243).

---

## 2. Scoring the previous rounds, and what changed as a result

### 2.1 Last week's forecast against what has since been observed

The 2026-11-17 round anchored on 2026-11-14 (11,376 / 5,568) and published a +1 for Sunday
2026-11-22, an **eight-day** block (Sun 15 – Sun 22 Nov). The series now runs to Friday 20 November,
so **six of those eight days are observed**: 11,762 − 11,376 = **386 cases** and 5,775 − 5,568 =
**207 deaths**. `..._scoreprior.py` completes the block with day-of-week weights rather than
linearly, because the two missing days are a Saturday (0.840) and a Sunday (1.140):

```
block weights (Sun…Sun) = 1.140+1.076+1.113+1.083+0.861+0.887+0.840+1.140 = 8.140
observed weights (Sun 15 → Fri 20)                                        = 6.160
completion factor = 8.140 / 6.160 = 1.3214
cases  386 × 1.3214 = 510.0   against a published median of 540  → log ratio −0.057, PIT 36.7
deaths 207 × 1.3214 = 273.5   against a published median of 281  → log ratio −0.027, PIT 42.9
```

Both land **inside the 50 % interval** (cases 482–606, deaths 253–314). The 2026-11-17 round ran
about **5.7 % hot on cases and 2.7 % hot on deaths**, which is as close as this task has come.

The 2026-11-10 round's horizons are now further resolved:

| round | horizon | metric | published median | observed | PIT | in 50 % |
|---|---|---|---|---|---|---|
| 2026-11-10 | +1 (15 Nov) | cases | 518 | **512** (exact) | 47.5 | yes |
| 2026-11-10 | +1 (15 Nov) | deaths | 259 | **270** (exact) | 59.2 | yes |
| 2026-11-10 | +2 (22 Nov) | cases | 441 | **460.1** (5 of 7 days, dow-completed) | 56.4 | yes |
| 2026-11-10 | +2 (22 Nov) | deaths | 223 | **253.8** (5 of 7 days, dow-completed) | 69.3 | yes |
| 2026-11-17 | +1 (22 Nov) | cases | 540 | **510.0** (6 of 8 days, dow-completed) | 36.7 | yes |
| 2026-11-17 | +1 (22 Nov) | deaths | 281 | **273.5** (6 of 8 days, dow-completed) | 42.9 | yes |

### 2.2 The whole record, by horizon

From `..._frame.json` (generic scorer) and `..._scoreprior.json` (day-of-week-aware):

| horizon | n | cov 50 % | cov 90 % | mean log ratio | rms log ratio | mean PIT |
|---|---|---|---|---|---|---|
| +1 (all rounds) | 36 | 0.56 | 0.97 | +0.000 | **0.1845** | 50.8 |
| +1 (last 8 rounds) | 18 | 0.61 | 1.00 | +0.064 | 0.1356 | 60.6 |
| +1 (last 4 rounds) | 8 | 0.88 | 1.00 | **−0.050** | 0.0820 | 40.6 |
| +2 (last 6 rounds) | 10 | 0.90 | 1.00 | +0.007 | 0.1411 | 51.2 |
| +3 (last 6 rounds) | 8 | **1.00** | 1.00 | −0.049 | 0.1051 | 45.1 |
| +4 (last 6 rounds) | 6 | **1.00** | 1.00 | −0.043 | 0.0946 | 46.4 |
| +2 / +3 / +4 (all rounds) | 34 / 32 / 30 | 0.62 / 0.59 / 0.73 | 0.91 / 1.00 / 0.93 | −0.021 / −0.030 / −0.058 | 0.2651 / 0.2788 / **0.3264** | — |

Two facts, both acted on below:

* **The low bias at +2…+4 is gone.** Last round the recent record was biased low by 6 %, 14 % and
  15 % at +2, +3 and +4; it is now **−0.7 %, −4.9 %, −4.3 %** — slightly *hot*. That is what the
  flat-architecture change of last round was for, and it removes the only argument there was for
  letting the simulated median drift upward (§7.4).
* **The intervals remain too wide** in the recent record: 50 % coverage of 0.90 / 1.00 / 1.00 at
  +2…+4 and 90 % coverage of 1.00 at every horizon against nominal 0.50 and 0.90.

### 2.3 What I changed, and what it is worth

| # | change | from | to | basis | worth at +4 |
|---|---|---|---|---|---|
| 1 | **Block alignment** | Saturday-ending | **Friday-ending**, +1 = 9 days | the anchor moved to a Friday (§1) | re-cuts the inputs; see §4.6 |
| 2 | **Carried rate** | −0.0024 /wk | **−0.0043 /wk** | r̂ moved from −0.0160 to −0.0303 as all seven estimators turned negative; `RATE_SHRINK` unchanged at 0.15 | −0.2 % |
| 3 | **κ estimator**, same selection rule (lowest backtest rms) | `mean4` = 0.5235 | **`mean3` = 0.5319** | §8.1 | +0.4 % on deaths |
| 4 | **Width: stop de-biasing the recent record** | de-biased | **raw** | §9.1 — the one-off correction was tied to last round's architecture change; there is no architecture change this round | +3 % on the +1 fan (log sd 0.1652 → 0.1702), ~0 at +4 |
| 5 | **A7 re-targeted** | Tshopo (1.6 % of the block) | **Haut-Uélé** (4.7 %) | §6 — the Isiro treatment-centre strike announced for 21 November | tail shape only |
| 6 | **A6 raised at +1, A1 raised, A9 raised** | 0.60 / 0.30 / 0.15 | **0.70 / 0.35 / 0.20** | §6 — all from dated, in-repo evidence inside the +1 block | tail shape only |

**The honest accounting.** `..._sensitivity.json` re-runs the previous round's conventions on
today's data: deterministic cumulative at +4 would be **13,673 cases / 6,764 deaths** against this
round's **13,673 / 6,792** — identical on cases and −0.4 % on deaths. The architecture change of
last round has fully converged; nothing in this round's parameter choices moves the central path.
What moved it is only the data: the level fell from 463.5 (Saturday-cut) to **451.0**
(Friday-cut, and three weeks of 464 / 438 / 446).

Concretely, for the week ending **2026-12-13** (the previous round's +4, this round's +3):

| | 2026-11-17 round | 2026-11-24 round | change |
|---|---|---|---|
| new confirmed cases, median | 469 | **455** | −3.0 % |
| new confirmed deaths, median | 248 | **244** | −1.6 % |

---

## 3. The trend: the backtest, re-run on the re-cut series

The architecture adopted last round — a single national component, an EWMA level, a trend shrunk
almost to zero, provincial shares kept only to target artefacts — was justified by a walk-forward
backtest of the Saturday-cut series. Because the anchor moved to a Friday, `..._ratecheck.py` re-runs
that backtest from scratch on the **Friday-cut** series (20 blocks, 42 scored multi-horizon
predictions, every estimator fitted only on blocks strictly before the one it predicts).

**Q1 — how much trend should be extrapolated? rms log error, pooled over h = 1…4 (n = 42):**

| estimator | h=1 | h=2 | h=3 | h=4 | **pooled** |
|---|---|---|---|---|---|
| **EWMA(λ=0.50) over 6 blocks, r = 0** | **0.1294** | **0.1607** | **0.1730** | 0.1743 | **0.1587** |
| EWMA(λ=0.35), r = 0 | 0.1308 | 0.1571 | 0.1712 | 0.1795 | 0.1589 |
| EWMA(λ=0.50), r = 0.30 × slope₆ | 0.1307 | 0.1690 | 0.1825 | 0.1674 | 0.1621 |
| mean of last 4, r = 0 | 0.1331 | 0.1618 | 0.1794 | 0.1824 | 0.1634 |
| EWMA(λ=0.50), r = 0.15 × slope₄ | 0.1316 | 0.1642 | 0.1772 | 0.1839 | 0.1635 |
| persistence (last block), r = 0 | 0.1408 | 0.1876 | 0.2014 | 0.1729 | 0.1759 |
| EWMA(λ=0.50), r = 0.30 × slope₄ | 0.1344 | 0.1699 | 0.1865 | 0.2022 | 0.1725 |
| EWMA(λ=0.50), r = 0.45 × slope₄ | 0.1378 | 0.1776 | 0.2001 | 0.2271 | 0.1851 |
| persistence, r = 1.00 × slope₄ | 0.1805 | 0.2623 | 0.3240 | 0.3842 | 0.2898 |

The conclusion is unchanged and now stronger: **zero trend is the best at every horizon**, error
rises monotonically with the amount of trend carried, and full extrapolation is 1.8× worse pooled and
2.2× worse at h = 4. On the last eight scored blocks only, the ranking is the same
(shrink 0.00 → 0.0771, 0.15 → 0.0867, 0.30 → 0.0971, 0.45 → 0.1099, 1.00 → 0.1340).

**The mechanism**, in one number: the **lag-1 autocorrelation of the national weekly log change is
−0.1823** over 19 changes. Last week's direction *anti*-predicts next week's.

**Q2 — does the provincial decomposition earn its place?** Predicting each of the last three
national blocks from the blocks before it: provincial-sum damped rms **0.0927**, national damped
**0.0881**, national persistence **0.0923**. Three points is thin and is reported as thin, but
there is still no evidence the decomposition helps. **Sign stability is worse than ever:** Ituri's
weekly log change keeps its sign **0 of 4** times, Haut-Uélé **0 of 4**, Tshopo 1 of 4, "Other"
1 of 4, and the national series itself 1 of 4.

**Conclusion carried into the model.** `RATE_SHRINK = 0.15`, unchanged. Zero is again the optimum
at every horizon; 0.15 is kept, as last round, so the path is not flat purely by construction and so
the directional evidence has somewhere to land. `..._sensitivity.json` shows the whole span of
shrink from 0.00 to 1.00 moves cumulative cases at +4 by **−1.2 % to +0.2 %**, so this knob is not
where the uncertainty lives.

---

## 4. The level, and what the evidence says about direction

### 4.1 The laboratory denominator — **neutral this round**, and that matters

In each of the last two rounds the laboratory line was the decisive argument: the 2026-11-10 round
read flat throughput with falling positivity as less disease; the 2026-11-17 round read a 28.7 %
step-up in throughput as buying the whole of that fall. This round the test is run again
(`..._evidence.py`) and comes out **neutral**, for a reason that had to be checked rather than
assumed.

| week ending | days parsed | samples analysed / day | positivity | confirmed / day (CSV, full week) |
|---|---|---|---|---|
| 2026-10-16 | 4 | 454.2 | 0.1480 | 71.6 |
| 2026-10-23 | 4 | 468.8 | 0.1504 | 65.9 |
| 2026-10-30 | 7 | 457.9 | 0.1669 | 76.9 |
| 2026-11-06 | 4 | 453.8 | 0.1460 | 66.3 |
| 2026-11-13 | 4 | 584.2 | 0.1172 | 62.6 |
| **2026-11-20** | **4** | **577.5** | **0.1000** | **63.7** |

Taken at face value this looks decisive: effort fell 1.2 % while positivity fell 14.7 %, so the
pure-dilution prediction at unchanged confirmable inflow is 0.1172 / 0.9884 = **0.1186** against an
observed **0.1000** — **15.7 % below**, i.e. apparently much less disease.

**It is not decisive, because the parsed subsets are unrepresentative in opposite directions.** The
parsed positives *are* the CSV daily case increments (verified day by day in
`frame.json → lab_vs_csv`: all four anchor-week days agree exactly), so the only independent content
in the comparison is the samples denominator. And:

```
week ending 2026-11-13: parsed days 10,11,12,13 Nov -> 68.50 cases/day vs the full week's 62.57  (+9.5 %)
week ending 2026-11-20: parsed days 14,15,16,19 Nov -> 57.75 cases/day vs the full week's 63.71  (−9.4 %)
mean day-of-week factor of the parsed days: 0.9861 and 0.9791 — essentially identical
```

The two subsets are biased by **+9.5 % and −9.4 %**, which is the whole of the apparent 15.7 %
move, and it is not a weekday effect. What survives is the clean statement:

> **National testing effort HELD the 29 % step it took the week before** (584.2 → 577.5 samples/day,
> including the largest single testing day in the parsed series, **753 samples on 19 November**),
> while the full-week case count was **flat** (438 → 446). Positivity across the full weeks is
> therefore roughly flat too.

So the argument that tilted the last two rounds is simply absent this round. The reading is a wide
net holding a flat count — consistent with flat incidence, and equally consistent with a modest
underlying decline offset by more detection. **It does not identify a direction**, and the central
path does not pretend otherwise.

One sub-signal is recorded but not carried: North Kivu's **new-sample** positivity collapsed inside
the week, from 16.0 % (15 Nov) to 2.7 % (3 of 113, 19 Nov) and 4 % (of 128, 20 Nov), while its
post-mortem positivity stayed at 30–37 %, and its reported daily cases went 71 → 28 → 16 → 15. INSP's
own narrative reads this as "detection continues to occur largely at or after death". That is a real
decline signal in one province over three days — and §3's sign-stability table (North Kivu 2 of 4,
Ituri 0 of 4) is the reason it does not become a trend assertion.

### 4.2 The suspected-cases-in-isolation pool — up again, hard

Weekly means of `national_suspected_cases_in_isolation` (CSV): 914.0 → 1024.4 → 1016.3 → 1009.8 →
1125.3 → **1812.1**, a further **+61.0 %**, with 1,722 / 2,079 / 2,036 on 18–20 November.

Last round a 20 % step in this pool was the basis for raising artefact A4. This round the step is
three times larger and A4 is nevertheless **held** at 0.10, because the laboratory composition of
exactly those days shows the extra pool resolving as **negatives**: North Kivu returned 2.7 %
positivity on 113 new samples and **0 % on 130 follow-up controls** on 19 November and 4 % on 128 new
samples on 20 November. A bigger isolation pool that is mostly testing negative is not visibly a
reservoir of future confirmations. Both readings are recorded; the sensitivity run shows doubling A4
to 0.20 moves the +4 95th percentile from 720 to 721.

### 4.3 Contact follow-up — flat, at an inadequate level

Weekly means of the national rate (`npi_summary.json`): 0.8516 (7 days) → 0.8253 (6) → 0.8320 (4) →
**0.8315** (6), i.e. **−0.1 %**. Daily across the anchor week: 83.1, 85.1, 81.6, 82.6, (18 Nov not
parsed; reported next day as 79.2), 85.3, 81.2 % — against INSP's own 95 % threshold on every day.
Contacts under follow-up rose from 25,864 (14 Nov) to 35,643 (20 Nov) as provinces re-entered the
denominator, which INSP warns makes the rates not comparable day to day. Treated as **no further
deterioration**, not as improvement. Three new regular expressions were needed because INSP inverted
the sentence from 17 November; without them the indicator would have frozen on 16 November.

### 4.4 One disagreement with the series, recorded again

Incident manager Dr Steeve Ahuka is reported saying on 12 November that **"Tshopo has gone more than
42 days without a case"**. The in-repo series and the INSP national sentences record Tshopo
confirmations on **15 Nov (1)** and **17 Nov (1)**, and 7 in the anchor week once 14 November's 5 are
included. The two cannot be about the same quantity. **Per the data discipline the CSV wins**, and
Tshopo is carried at its CSV level. At 1.6 % of the block the published numbers barely notice either
way, but the disagreement is recorded rather than smoothed over — as it was last round.

### 4.5 A second, larger disagreement: the public tolls do not agree with each other

`other_findings_summary.json` flags, for 18–23 November, that outlets published materially different
national totals with different attributions: 11,197 / 5,471 (CongoQuotidien, 20 Nov);
11,376 / 5,568 attributed to WHO (AFP via Arab News, 18 Nov); 11,613 / 5,678 as of 17 November
(Al Jazeera 23 Nov, Newsweek, Contagion Live 22 Nov); "more than 11,700 / more than 5,700" as of
19 November (TIME, 21 Nov). Those are **the in-repo CSV's own values at four different cut-off
dates** — 11-11, 11-14, 11-17 and 11-19/20 — which is reassuring about the series rather than
alarming: the public disagreement is about *as-of* dates, not about the numbers. The forecast uses
the CSV.

### 4.6 The level estimator, with arithmetic

`LEVEL_BLOCKS = 6`, `LEVEL_LAMBDA = 0.50` — the backtest winner of §3. The six Friday-ending blocks
and the EWMA weights (newest first, 0.5079, 0.2540, 0.1270, 0.0635, 0.0317, 0.0159):

```
2026-10-16  501     2026-10-23  461     2026-10-30  538
2026-11-06  464     2026-11-13  438     2026-11-20  446   (the anchor week)

ln 446 = 6.100319   ln 438 = 6.082219   ln 464 = 6.139885
ln 538 = 6.287859   ln 461 = 6.133398   ln 501 = 6.216606

older blocks detrended FORWARD at the carried rate (−0.004545/week), j = blocks back:
 0.5079×6.100319 + 0.2540×(6.082219−0.004545) + 0.1270×(6.139885−0.009090)
 + 0.0635×(6.287859−0.013635) + 0.0317×(6.133398−0.018180) + 0.0159×(6.216606−0.022725)
= 3.098352 + 1.543729 + 0.778611 + 0.398413 + 0.193852 + 0.098483
= 6.111440                                      →  exp = 450.99 cases/week
```

**LEVEL = 450.99**, which is **101.1 %** of the anchor week's 446 and sits inside the cluster of
national level estimators: anchor week 446.0, 14-day pace 442.0, 21-day pace 449.3, 28-day pace
471.5, 3-block log-linear 440.4, 4-block 428.2, 6-block 444.5, 8-block 459.8, 10-block 468.9.

The **rate** is the mean of the same seven national slope estimators as last round, shrunk by 0.15:

| estimator | slope / week |
|---|---|
| 3-block log-linear | −0.01978 |
| 4-block log-linear | −0.06203 |
| 6-block log-linear | −0.02523 |
| 8-block log-linear | −0.00665 |
| 14-day pace (884 vs 1,002) | −0.06265 |
| 21-day pace (1,348 vs 1,500) | −0.03561 |
| 28-day pace (1,886 vs 1,887) | −0.00013 |
| **mean r̂** | **−0.03030** |
| **× RATE_SHRINK 0.15 → carried rate** | **−0.00454** |

**This is the first round in which all seven are negative.** It is still not a direction: they span
−6.3 % to −0.01 % per week on the same seven weeks of the same series, the lag-1 autocorrelation of
the weekly log change is −0.18, and the backtest says carrying any of it makes the forecast worse at
every horizon. What has changed is that the *sign* is no longer contested, which is why the carried
rate is −0.43 %/week instead of last round's −0.24 %.

`SIGMA_LEVEL` is **derived, not chosen**: residual sd of ln(block) about the EWMA level is **0.0861**
(higher than last round's 0.0597 because the Friday cut puts 538 next to 464 and 438), the EWMA's
effective sample size is 1/Σw² = **2.908**, so the level's standard error is
0.0861/√2.908 = **0.0505**. That number is worth holding on to: it says the level itself is known to
about ±5 %, which is the resolution limit of everything in §4.

---

## 5. Intervention effects inside the window — assessed, and excluded from the central path

**Pharmaceutical — excluded.** `pharma_summary.json` for 9–17 November: Ituri had 3,346 people
vaccinated with Ervebo between 19 September and 9 November, then 426 cumulatively at Bunia and
Mongbwalu with **nobody vaccinated on 15 November** and 10 people on 17 November; a national
cumulative of **3,901 vaccinated** with 1,598 of 5,500 doses remaining; North Kivu with
**3,352 vaccinated** (3,235 frontline workers, 117 contacts) and only **247 of 3,600 doses left**,
10,000 more needed, the shortage listed among the response's critical challenges; and a
pre-stock-out alert on vaccines in Ituri (17 Nov). This is frontline-worker vaccination at a few
thousand doses, not population or ring vaccination at scale. The Bundibugyo-specific candidates
added to the INRB-led TUMAINI trial on 2 November are expected to read out in early 2027, after this
window. **No pharmaceutical effect in the central path.**

**Non-pharmaceutical — excluded, and mixed in direction.** Ituri's ring opening *recovered*: 40 of
54 rings (74.1 %) on 15 November, 16 of 26 (61.5 %) on 17 November, 25 of 46 (54.3 %) on
20 November, with household decontamination at 96.3 % / 89.7 % / 94.2 % on those days. North Kivu's
did not: ring opening and decontamination were blocked by security on the Mabalako–Aloya axis and
west of Kalunguta, with **only 3 of 24 identified households decontaminated on 17 November** and the
same blockage repeated on 18 November. Nationally, four of the six reporting treatment centres of the
Bunia area were in confirmed stock-out of biohazard bags, chlorine and ceftriaxone on 17–18 November;
Bas-Uélé's 20 priority establishments all have dilapidated WASH infrastructure, 17 of 20 without a
72-hour water supply, with 130 of 632 providers (20.6 %) trained; the safeguarding complaint
mechanism is known in 3 of North Kivu's 34 health zones. **No NPI improvement in the central path.**

**Two candidates for an *upward* effect on reported counts, both excluded.** (i) The US$1.1 million
mining-sector contribution handed to the response on 17 November: no companies, provinces,
breakdown or disbursement schedule, single outlet. (ii) Any settlement of the pay disputes would
*raise* reported counts by restoring notification — but the arrears are spreading, not settling
(Isiro from 21 November; Mambasa community health workers reported owed more than four months on
22 November; Butembo/Katwa/Musienene unlimited strike still running on 22 November). Neither enters
the central path.

---

## 6. Named reporting artefacts

None of A1–A8 moves the published median; re-centring (§7.4) forces the simulated median of the
A1–A8 stack onto the deterministic central path by construction. They shape the distribution around
it. A2, A5 and A9 are applied after re-centring and are the whole of the gap between the central path
and the published median (§7.3).

| | artefact | probability | effect | in-repo basis |
|---|---|---|---|---|
| **A1** | transient reporting suppression, not given back | **0.35** per block (was 0.30) | ×U(0.82, 0.97) | raised on **breadth**: in the ten days to the cutoff, simultaneous stoppages in seven named localities across five provinces — Tchomia and Lwemba (Ituri), Butembo/Katwa/Musienene treatment and transit centres (North Kivu, unlimited strike from 12 Nov still reported 22 Nov), Buta and the Pk25 Koteli control point (Bas-Uélé, "grève sèche" 20 Nov), Bafwasende (Tshopo, >3 weeks), Isiro (Haut-Uélé) — plus **7 of 17 public health centres and 4 private posts closed in Mambasa-Centre**, one health centre burnt at Niania, one closed at Bafwakoa |
| **A2** | additive backlog / harmonisation lump | 0.05 per block | +U(60, 320) cases, ×(236/369) of that in deaths | the one unambiguous lump in the series, 22 Jul 2026 (ΔC = 369, ΔD = 236) |
| **A3** | persistent **detection** catch-up | 0.10 per block | ×U(1.03, 1.15), persists | throughput **held** its 29 % step (577.5 samples/day) and 19 Nov printed 753 samples, the largest parsed testing day |
| **A4** | persistent **ascertainment** catch-up | 0.10 per block (**not raised**) | ×U(1.03, 1.15), persists | isolation pool +61 % — but the laboratory composition of 19–20 Nov shows the extra pool resolving as negatives (§4.2) |
| **A5** | reporting-calendar slippage | 0.08 per boundary | moves one reporting day's counts into the next block; applied into +1 and out of +4 | the anchor week has all seven reporting days and the narrative case total equals the CSV exactly; only a two-death disagreement on 16 Nov; the 2 Nov hole is 18 days behind |
| **A6** | **Ituri suppression**, through Ituri's 44.4 % share | **0.70** at +1 (was 0.60), 0.55 into +2, 0.30 into +3 | ×U(0.86, 1.00) on the Ituri share, decaying | raised because the cause is **already observed inside the +1 block**: army–CRP fighting in Djugu from 21–22 Nov trapped a WHO/partner team in the Mangala hospital maternity ward for ~48 h (evacuated 23 Nov); Tchomia strike still reported 20 Nov; all Lwemba facilities suspended from 16 Nov with no resumption; Avakubi (Nia-Nia) point of control closed for insecurity; Bunia-area treatment-centre stock-outs |
| **A7** | **Haut-Uélé suppression** (re-targeted from Tshopo), through Haut-Uélé's 4.7 % share | **0.50**, continuing at 0.40 | ×U(0.60, 1.00) on the Haut-Uélé share | the Isiro Ebola treatment centre announced a **"grève sèche" from Saturday 21 November** over unpaid Aug–Nov salaries; no outlet reports whether it began and no government reaction, hence 0.50 and not higher. Corroborating strain: 59 cumulative infected front-line personnel (16 Nov), community refusal of decontamination at Watsa (15–16 Nov), post-mortem swabbing blocked at Boma Mangbetu (17 Nov), follow-up rate 77.4–78.2 % on 19–20 Nov, the national low. **Tshopo is dropped** as a target: 1.6 % of the block and no laboratory constraint reported |
| **A8** | **control degradation** (upward, +2…+4 only) | 0.25 | ×U(1.03, 1.20) at +2, compounding to the powers 1.5 and 1.9 at +3 and +4; one draw per path | NK ring opening blocked by security (3 of 24 households, 17 Nov); safeguarding mechanism known in 3 of 34 NK health zones; continuity-of-care pillar reporting no triage, no emergency service, no PPE and no absenteeism contingency across NK facilities; contact follow-up stuck at 81–85 % against 95 %; bodies moved between localities of the epicentre. **Held** at last round's size because Ituri's ring opening and decontamination recovered and contact follow-up did not deteriorate further |
| **A9** | **geographic frontier re-opening** (upward, additive, +2…+4) | **0.20** (was 0.15) | +U(5, 40) cases per block (was U(5,35)), one draw per path | Nord-Ubangi, with no treatment capacity of its own in October, held 27–29 patients incl. 13 confirmed in isolation at 160 % then 125 % bed occupancy on 17–20 Nov while its standard treatment centre was still being fitted out and an isolation tent was being installed at Ngama, with local actors saying Wapinda has no isolation unit at all (23 Nov); Bas-Uélé's Buta laboratory has overheating premises, no cold chain, 26 samples awaiting processing and declared **7 of 19 new samples non-conforming on 20 Nov**; Sud-Ubangi validated an inbound alert from the Republic of the Congo at Dongo (16 Nov); North Kivu notified its **first case in the Kibirizi health zone** (Kanyabayonga, Rutshuru) on 22–23 Nov |

### 6.1 Why the known disruptions are in the tail and not in the central path

A6 and A7 rest on *dated* events inside the +1 block, which is different from the chronic strike
background. The obvious question is whether the +1 central path should be discounted for them. The
bound, computed from the shares and the most aggressive plausible reductions:

```
Isiro ETC strike   : Haut-Uele share 0.0471 × 35 % reduction × 0.6 chance it actually began = 0.99 %
Djugu/Mangala      : Ituri share 0.4439 × ~10 % of Ituri × 50 % reduction × 3 of 9 days     = 0.74 %
                                                                               total ≈ 1.7 %
```

The Butembo/Katwa/Musienene strike (from 12 Nov), Lwemba (from 16 Nov), Tchomia and the Mambasa
closures (accumulated over three months) are already **inside** the anchor week and therefore inside
LEVEL. So the genuinely new increment is about **1.7 %**, against a level whose own standard error is
**5.05 %** (§4.6). Putting a 1.7 % point shift into the central path would require four more
undocumentable sub-share parameters to move the +1 median from 581 to 571, inside a 90 % interval of
443–776. It is therefore carried as **left-tail mass** (A1 raised to 0.35, A6 to 0.70, A7 re-targeted
to the 4.7 % share) rather than as a point shift, and this paragraph is the record of that choice.

---

## 7. The central path, with arithmetic

### 7.1 Structure

A single national component carries an instantaneous weekly rate λ and a log growth rate r that
damps geometrically, r ← r·φ per week (φ = 0.90). A block of *d* days contributes

&nbsp;&nbsp;&nbsp;&nbsp;`block = λ · (exp(r·d/7) − 1)/r · DOW(d)`

`HALFWEEK_CALIBRATION` converts the observed weekly **total** L into the instantaneous rate at the
end of that week, λ = L / ((1 − e^(−r))/r), so integrating the rate back over the week reproduces L:

```
cal  = (1 − e^(+0.004545)) / (−0.004545) = 1.002267
λ₀   = 450.99 / 1.002267 = 449.97 /week
```

### 7.2 The day-of-week term

Factors from a 35-day window (2026-10-17 … 2026-11-20), renormalised to mean exactly 1 over the
seven weekdays (Sunday first): **1.1397, 1.0759, 1.1130, 1.0833, 0.8607, 0.8874, 0.8399**
(n = 5, 4, 4, 5, 5, 5, 5; underlying day-means 76.8, 72.5, 75.0, 73.0, 58.0, 59.8, 56.6 cases).
Each factor rests on four or five observations, so the block multiplier is shrunk **halfway** to 1.

The +1 block runs Sat 21 Nov → Sun 29 Nov, i.e. Sat, Sun, Mon, Tue, Wed, Thu, Fri, Sat, **Sun**:

```
(0.8399 + 1.1397 + 1.0759 + 1.1130 + 1.0833 + 0.8607 + 0.8874 + 0.8399 + 1.1397) / 9 = 0.99774
shrunk:  1 + 0.50 × (−0.00226) = 0.99887
```

The two heavy Sundays and the two light Saturdays cancel almost exactly. The +2…+4 blocks are full
weeks and get exactly **1.000**. `..._sensitivity.json` confirms the term is immaterial this round:
dropping it entirely, or using the raw unshrunk factors, moves +4 cumulative by 0.0 %.

### 7.3 The resulting path

| block | days | arithmetic | **central new cases** | weekly-equivalent |
|---|---|---|---|---|
| +1 | 9 | 449.97 × (e^(−0.004545×9/7) − 1)/(−0.004545) × 0.99887 | **576.2** | 448.1 |
| +2 | 7 | λ and r advanced one block, integrated over 7 days | **446.5** | 446.5 |
| +3 | 7 | ″ | **444.8** | 444.8 |
| +4 | 7 | ″ | **443.3** | 443.3 |

Against the anchor week's 446, the weekly-equivalent central path is **+0.5 %, +0.1 %, −0.3 %,
−0.6 %** — flat, with a small downward drift that is the carried rate and nothing else.

**Why the published medians sit 0.8–2.5 % above this path.** Published medians are 581, 456, 455, 454
against a central path of 576.2, 446.5, 444.8, 443.3 — ratios **1.008, 1.021, 1.023, 1.024**. That
gap is **entirely A2, A5 and A9**, the three mechanisms applied after the re-centring step: A5 moves
one reporting day of the anchor week into +1 on 8 % of paths, A2 adds an occasional lump, and A9 adds
5–40 cases per block on 20 % of paths at +2…+4.

### 7.4 Re-centring: still on, and now with the record behind it

`RECENTRE_TO_CENTRAL_PATH = True`. A3 and A4 are ratchets (a 10 % chance per block of a permanent
×1.03…1.15 step with no way back), A8 and A9 are one-sided up, while the downward artefacts A1, A6
and A7 are already inside LEVEL — which is an EWMA of blocks that were themselves printed under
strike conditions. Re-centring is the correction for that double count. With it **off**, the
sensitivity run gives a published weekly-equivalent median path that **rises** 429 → 459 → 475 → 481
across the window, a 12 % climb: that is not evidence of growth, it is the model's own one-sided
mechanisms leaking into the median.

Last round this had to be argued against the record, because the published medians were landing
*below* the outcomes at +2…+4. This round the record agrees: the last four rounds' +1 medians have a
mean log ratio of **−0.050** and a mean PIT of **40.6**, i.e. slightly hot, and the recent +3/+4 bias
is −0.049 / −0.043. There is no longer any argument for letting the median drift up.

---

## 8. Deaths

### 8.1 κ, decided by backtest

κ = confirmed deaths per confirmed case in the **same** Friday-ending block. Ten estimators,
walk-forward, one block ahead, 14 scorable blocks (`..._kappacheck.py`):

| estimator | rms log error | mean abs log error | bias | value now |
|---|---|---|---|---|
| **mean3** | **0.0796** | 0.0625 | −0.0027 | **0.53193** |
| mean4 | 0.0799 | **0.0615** | −0.0046 | 0.51744 |
| mean6 | 0.0804 | 0.0629 | −0.0077 | 0.51501 |
| ewma(0.35) | 0.0810 | 0.0618 | −0.0073 | 0.52503 |
| all | 0.0812 | 0.0667 | −0.0309 | 0.51513 |
| pooled6 | 0.0814 | 0.0634 | −0.0086 | 0.51262 |
| mean8 | 0.0825 | 0.0679 | −0.0125 | 0.51136 |
| mean2 | 0.0832 | 0.0638 | −0.0054 | 0.53495 |
| published_hedge | 0.0913 | 0.0708 | −0.0054 | 0.52988 |
| last | 0.1111 | 0.0831 | −0.0022 | 0.54484 |

The **selection rule is unchanged** (lowest rms log error) and picks `mean3`:
(0.5259 + 0.5251 + 0.5448)/3 = **0.53193**.

**Honesty about the margin.** The top five estimators are separated by **2 % of rms** over 14 tests
and their values span 0.5150–0.5319 (**3.3 %**); `mean4` wins on mean absolute log error
(0.0615 against 0.0625). This is the least well-identified judgement in the forecast, and it is why
the deaths fan is uniformly wider than the cases fan. The sensitivity run puts the whole span at
**−0.5 % to +0.4 %** of cumulative deaths at +4 (6,759 to 6,816 against the published 6,792).

The weekly κ series over the last twelve Friday blocks: 0.4714, 0.5127, 0.4770, 0.4693, 0.5033,
0.4979, 0.4411, 0.5792, 0.4740, 0.5259, 0.5251, **0.5448**. One-block-ahead log churn **0.1224**;
sd of the log *level* over the last eight blocks only **0.0787**. κ is strongly mean-reverting, so
the churn is split: a common level draw at sd 0.0787 and a per-block random walk at sd 0.050,
truncated to (0.34, 0.70) — asserted in code to contain all 20 observed blocks.

Note that the anchor week's κ of 0.5448 is the second highest of the last twelve, and INSP's own
narrative explains why: on 20 November, 17 of 23 confirmed deaths (73.9 %) were community deaths, and
North Kivu's laboratory data show 30 % positivity on 43 samples taken from the dead and 35 % on
re-samples against **4 % on 128 new samples**, so "detection continues to occur largely at or after
death". A κ that drifts up while cases are flat is what preferential post-mortem ascertainment looks
like.

### 8.2 The lag, derived from the community-death share

Community deaths confirmed by post-mortem swab are notified as a case and as a death on the **same**
day; only treatment-centre deaths lag. Weekly share from the INSP national sentence (a fourth
regular expression, RE_CD4, was needed because INSP moved to the parenthetical form on 17 November;
without it only 14–16 November would have parsed and the share would have read 0.520 instead of
0.608, which would have **inverted** the direction of this indicator):

| week ending | days | community | treatment centre | share |
|---|---|---|---|---|
| 2026-10-30 | 7 | 150 | 72 | 0.676 |
| 2026-11-06 | 6 | 108 | 59 | 0.647 |
| 2026-11-13 | 7 | 144 | 86 | 0.626 |
| **2026-11-20** | **7** | **149** | **96** | **0.608** |

A continuing slow fall, so the effective lag keeps lengthening. The weights are **derived** from it:

```
LAG_W_CURRENT = community_share + (1 − community_share) × SAME_BLOCK_CENTRE_FRACTION
              = 0.6082 + 0.3918 × 0.40 = 0.7649        LAG_W_PREV = 0.2351
```

`SAME_BLOCK_CENTRE_FRACTION = 0.40` is carried unchanged from last round, so the weights move with
the data and not with a new judgement. The sensitivity run shows its extremes (0.0 and 1.0) move
cumulative deaths at +4 by **less than 0.1 %**.

### 8.3 The central death path

`deaths_h = κ · (0.7649 · weekly_h + 0.2351 · weekly_{h−1}) · days_h/7`, with weekly_{−1} = 446.

| block | arithmetic | **central new deaths** |
|---|---|---|
| +1 | 0.53193 × (0.7649×448.1 + 0.2351×446) × 9/7 = 0.53193 × 447.61 × 1.28571 | **306.2** |
| +2 | 0.53193 × (0.7649×446.5 + 0.2351×448.1) × 1 | **237.7** |
| +3 | 0.53193 × (0.7649×444.8 + 0.2351×446.5) × 1 | **236.8** |
| +4 | 0.53193 × (0.7649×443.3 + 0.2351×444.8) × 1 | **236.0** |

Published medians 310, 244, 244, 244 are 1.3–3.4 % above these (A2/A5/A9 plus the small convexity of
the κ walk). Implied cumulative CFR moves 0.4910 → 0.4930 → 0.4946 → 0.4963 → **0.4982**, a drift of
0.7 points across the window, consistent with κ = 0.532 sitting above the cumulative ratio.

### 8.4 Assessed and **not** carried: a provincial case-mix term — and this week it would have worked

The provincial shares flipped again, and exactly back:

| | week ending 2026-11-13 | anchor week 2026-11-20 |
|---|---|---|
| Ituri | 0.5492 | **0.4439** |
| North Kivu | 0.3432 | **0.4933** |
| Haut-Uélé | 0.0915 | 0.0471 |
| Tshopo | 0.0137 | 0.0157 |

Applying the published health-zone funnel-plot CFRs (58.5 % North Kivu, 38.3 % Ituri; Research Square
preprint of 13 November 2026, <https://doi.org/10.21203/rs.3.rs-11339111/v1>, not peer reviewed,
via `flexible_summary.json`) to those shares, a case-mix term would have predicted κ to rise from
0.4632 to 0.4890 — **and κ did rise, 0.5251 → 0.5448**. Last round the same test predicted a fall and
κ rose. So the mix term is now **1 for 2**, which is exactly what a coin is.

It is still not carried, for two reasons that are about forecasting rather than fit. First, the
*levels* are wrong by 12–14 % (the term predicts 0.46–0.49 where κ prints 0.525–0.545), so it would
have to be used as a ratio adjustment on top of an estimated κ, adding a parameter. Second and
decisively, **using it requires forecasting the provincial shares four weeks out**, and §3 shows
Ituri's weekly log change keeps its sign 0 times in 4 and North Kivu's 2 times in 4. A term whose
input cannot be forecast is not a forecasting term. **No mix term is added.**

---

## 9. Dependence across horizons, and how the bands widen

All sixteen rows come from **one** simulation of 400,000 joint paths (seed 20261124). On every path
`cumulative_h = 11,762 (or 5,775) + Σ_{j≤h} new_j`; the CSV reports the marginal quantiles of that
single joint distribution. Quantiles do not add, which is why only at +1 does
`cumulative = anchor + new` quantile by quantile — and the code enforces that identity exactly, by
constructing the +1 cumulative row as `anchor + the +1 new row`. The cumulative rows are then forced
to be ≥ anchor and non-decreasing across horizons at every quantile level (a no-op in practice; the
validator confirms it).

**Shared across horizons** (and so making the cumulative fan narrower than four independent blocks
would be): the national rate draw and its damping, the national level draw, the persistent
catch-ups A3/A4, the κ level and its random walk, the A6/A7 suppression states, and the single
per-path draws of A8 and A9.
**Independent across horizons:** the per-block process noise and the per-block A1/A2/A5 draws.

### 9.1 The width targets are computed, not typed

```
target_h = sqrt( 0.50 × recent_h²  +  0.50 × all_h² ) ,  with a minimum step of 0.025
```

* `all_h` — rms log error of the published median over the **whole** record of this task:
  **0.1845 / 0.2651 / 0.2788 / 0.3264** (n = 36 / 34 / 32 / 30). It spans the July–September
  growth-and-transition regime as well as the plateau.
* `recent_h` — the same over the **last eight scored +1s and the last six rounds at +2…+4**, from
  `..._scoreprior.json` with day-of-week-aware completion: **0.1356 / 0.1411 / 0.1051 / 0.0946**
  (n = 18 / 10 / 8 / 6), used **raw**.

**`WIDTH_DEBIAS_RECENT = False` is the one change to the width machinery.** Last round removed the
recent record's mean log ratio before blending, because that bias *was* this model family projecting
declines that did not arrive and the architecture had just been changed to stop doing that — a
one-off correction tied to a one-off change. There is no architecture change this round, so the
recent record's errors, bias included, are the right calibration input for the family that produced
them. It costs almost nothing, because at +3 and +4 the minimum step binds either way:

| h | all record | recent (raw) | recent bias | n | **target** | de-biased variant | achieved, cases | achieved, deaths |
|---|---|---|---|---|---|---|---|---|
| +1 | 0.1845 | 0.1356 | +0.064 | 18 | **0.1619** | 0.1553 | 0.1698 | 0.1913 |
| +2 | 0.2651 | 0.1411 | +0.007 | 10 | **0.2123** | 0.2123 | 0.2025 | 0.2355 |
| +3 | 0.2788 | 0.1051 | −0.049 | 8 | **0.2373** ← min step | 0.2373 | 0.2350 | 0.2680 |
| +4 | 0.3264 | 0.0946 | −0.043 | 6 | **0.2623** ← min step | 0.2623 | 0.2674 | 0.2995 |

The minimum step binds at +3 and +4, and it is what stops a thin recent sample (n = 8 and n = 6, and
those the rounds whose 90 % intervals covered 100 % of outcomes) from **narrowing** the fan with
horizon, which no mechanism supports in a series whose direction is not identified. Raising it to
0.040 would widen the +4 90 % interval from 298–719 to 284–749; the published setting is the
conservative-by-not-moving choice and is reported in the sensitivity table.

Two scalars — one on the rate dispersion (which compounds with horizon) and one on the per-block
process noise (which does not) — are solved against the target vector by three probe runs, because
the marginal log-variance is very nearly additive in its sources. Solution: **rate_scale 0.4749,
noise_scale 1.1566**, i.e. an effective per-block noise of 0.085 × 1.157 = **0.098 per week**.
Combined with the derived level error of 0.0505 that gives **0.110**, against the one-block-ahead rms
of the best estimator in §3 of **0.129**; the achieved +1 log sd is 0.170, the remainder being the
nine-day block, the rate draw and the artefact stack.

The resulting fan is within 3 % of last round's at every horizon
(0.170 / 0.203 / 0.235 / 0.267 against 0.175 / 0.206 / 0.239 / 0.273), which is the intended
outcome: the calibration inputs barely moved, so neither should the width.

**Why the bands widen with horizon:** (i) the rate draw integrates over more weeks, (ii) independent
block noise accumulates, (iii) A8 adds a compounding right tail at +2…+4 and A9 an additive one,
(iv) κ's random walk adds to deaths. Deaths are uniformly wider than cases because they inherit the
whole case distribution and add κ's level and walk on top. The **+1 band is unusually wide relative
to its horizon** — the 90 % interval is 443–776 on a median of 581, a ±28 % log half-width — because
that block is **nine days, not seven**, and because it opens inside a dated and genuinely unmeasured
set of reporting stoppages (A1 at 0.35, A6 at 0.70, A7 at 0.50; §6.1).

---

## 10. The forecast

**New confirmed cases** (+1 covers 9 days, +2…+4 cover 7)

| h | date | lo90 | lo70 | lo50 | lo30 | **median** | hi30 | hi50 | hi70 | hi90 |
|---|---|---|---|---|---|---|---|---|---|---|
| +1 | 2026-11-29 | 443 | 491 | 521 | 546 | **581** | 620 | 650 | 692 | 776 |
| +2 | 2026-12-06 | 332 | 373 | 400 | 423 | **456** | 492 | 521 | 563 | 648 |
| +3 | 2026-12-13 | 314 | 360 | 390 | 417 | **455** | 498 | 534 | 584 | 684 |
| +4 | 2026-12-20 | 298 | 348 | 381 | 411 | **454** | 504 | 546 | 604 | 719 |

**Cumulative confirmed cases** (anchor 11,762)

| h | date | lo90 | lo50 | **median** | hi50 | hi90 |
|---|---|---|---|---|---|---|
| +1 | 2026-11-29 | 12,205 | 12,283 | **12,343** | 12,412 | 12,538 |
| +2 | 2026-12-06 | 12,590 | 12,711 | **12,807** | 12,917 | 13,105 |
| +3 | 2026-12-13 | 12,949 | 13,127 | **13,271** | 13,435 | 13,711 |
| +4 | 2026-12-20 | 13,284 | 13,532 | **13,734** | 13,966 | 14,362 |

**New confirmed deaths**

| h | date | lo90 | lo70 | lo50 | lo30 | **median** | hi30 | hi50 | hi70 | hi90 |
|---|---|---|---|---|---|---|---|---|---|---|
| +1 | 2026-11-29 | 237 | 262 | 277 | 291 | **310** | 330 | 347 | 372 | 434 |
| +2 | 2026-12-06 | 175 | 198 | 213 | 226 | **244** | 265 | 282 | 307 | 372 |
| +3 | 2026-12-13 | 165 | 190 | 208 | 223 | **244** | 269 | 291 | 322 | 397 |
| +4 | 2026-12-20 | 156 | 183 | 203 | 219 | **244** | 273 | 298 | 334 | 420 |

**Cumulative confirmed deaths** (anchor 5,775)

| h | date | lo90 | lo50 | **median** | hi50 | hi90 |
|---|---|---|---|---|---|---|
| +1 | 2026-11-29 | 6,012 | 6,052 | **6,085** | 6,122 | 6,209 |
| +2 | 2026-12-06 | 6,203 | 6,275 | **6,334** | 6,405 | 6,563 |
| +3 | 2026-12-13 | 6,386 | 6,495 | **6,587** | 6,698 | 6,905 |
| +4 | 2026-12-20 | 6,560 | 6,712 | **6,842** | 6,996 | 7,268 |

The full ladder (10 %…90 % central intervals) is in the CSV.

**In words.** The median says the DRC keeps reporting about **455 confirmed cases and about 244
confirmed deaths a week** through 20 December — essentially the anchor week's 446 and 243, with no
turning point asserted in either direction. The +1 figure of 581 cases looks larger only because that
block is nine days; its weekly equivalent is 452. The level is within WHO's own public description of
"up to 500 new cases still reported weekly" (16 November) and sits between the CDC's Scenario B and
Scenario C, which is where the published evidence sits. The 90 % interval for the week ending
20 December runs from **298** cases (33 % below the anchor week — a sustained four-week decline, which
is what WHO's onset-week line list would imply if weeks 44–46 turn out to be nearly complete) to
**719** (61 % above it: the A8/A9 world, in which the North Kivu security blockages, the Mambasa
facility closures and the three newly affected provinces convert into reported cases).

---

## 11. Sensitivity — how far the answer moves under each alternative judgement

From `..._sensitivity.json`. Deterministic central cumulative at +4 under the published settings:
**13,673 cases / 6,792 deaths**.

| alternative judgement | +4 cum cases | +4 cum deaths |
|---|---|---|
| **published** | **13,673** | **6,792** |
| `RATE_SHRINK = 0.00` — the backtest's optimum at every horizon | 13,702 (+0.2 %) | 6,806 |
| `RATE_SHRINK = 0.30` | 13,644 (−0.2 %) | 6,778 |
| `RATE_SHRINK = 0.45` | 13,615 (−0.4 %) | 6,764 |
| `RATE_SHRINK = 1.00` — full trend extrapolation | 13,515 (−1.2 %) | 6,715 (−1.1 %) |
| `LEVEL_BLOCKS = 1` — persistence, the anchor week alone | 13,652 (−0.1 %) | 6,781 |
| `LEVEL_BLOCKS = 4` / `= 8` | 13,670 / 13,673 | 6,790 / 6,792 |
| `LEVEL_LAMBDA = 0.35` / `= 0.65` | 13,695 / 13,656 | 6,802 / 6,784 |
| `PHI = 1.00` / `= 0.75` | 13,671 / 13,675 | 6,791 / 6,793 |
| `HALFWEEK_CALIBRATION = False` | 13,677 | 6,794 |
| no day-of-week term / raw unshrunk factors | 13,673 / 13,672 | 6,792 / 6,791 |
| κ = `mean4` (0.5174, lowest mean-abs-error, last round's choice) | 13,673 | **6,764 (−0.4 %)** |
| κ = `all` (0.5151) / `mean6` (0.5150) | 13,673 | 6,760 / 6,759 (−0.5 %) |
| κ = `last` (0.5448, the anchor week alone) | 13,673 | **6,816 (+0.4 %)** |
| lag 0.0 / 1.0 (both extremes of `SAME_BLOCK_CENTRE_FRACTION`) | 13,673 | 6,792 / 6,791 |
| **all of the 2026-11-17 round's conventions together** | **13,673 (0.0 %)** | **6,764 (−0.4 %)** |

The central path is again extraordinarily insensitive: the full span across every alternative is
**13,515–13,702 cases (±1.2 %)** and **6,715–6,816 deaths (±1.1 %)**. The level is pinned by the
data and none of these knobs is where the real uncertainty lives.

The real uncertainty is in the **spread** and in the **median convention**:

| spread scenario | +1 lo5–med–hi95 | +4 lo5–med–hi95 | log sd |
|---|---|---|---|
| **published** (50/50 variance blend, recent record raw) | 443–581–776 | **298–454–720** | 0.170 / 0.203 / 0.235 / 0.267 |
| `WIDTH_RECENT_WEIGHT = 0.00` — whole record only | 420–582–817 | 265–455–794 | 0.202 / 0.244 / 0.288 / 0.334 |
| `WIDTH_RECENT_WEIGHT = 0.25` | 429–582–800 | 282–455–752 | 0.189 / 0.224 / 0.260 / 0.298 |
| `WIDTH_RECENT_WEIGHT = 0.75` | 459–581–749 | 319–454–686 | 0.150 / 0.181 / 0.206 / 0.232 |
| `WIDTH_RECENT_WEIGHT = 1.00` — recent plateau record only | 472–580–725 | 333–453–667 | 0.132 / 0.165 / 0.187 / 0.210 |
| `WIDTH_DEBIAS_RECENT = True` — last round's convention | 447–581–769 | 298–454–721 | 0.165 / 0.201 / 0.234 / 0.268 |
| `WIDTH_MIN_STEP = 0.040` | 448–581–767 | 284–455–749 | 0.164 / 0.211 / 0.252 / 0.294 |
| `WIDTH_CALIBRATION = False` — untuned prior dispersions | 429–582–801 | 228–456–912 | 0.189 / 0.276 / 0.350 / 0.422 |
| `RECENTRE_TO_CENTRAL_PATH = False` | 420–**551**–737 | 315–**481**–761 | unchanged |
| `A8_P = 0.00` / `A8_P = 0.50` | 443–581–775 / 442–581–776 | 295–454–711 / 297–454–717 | unchanged |
| `A9_P = 0.00` | 442–581–776 | 296–450–713 | unchanged |
| `A4_P = 0.20` — isolation pool read as a reservoir | 444–581–777 | 298–455–721 | unchanged |
| `A6_P = 0.60`, `A7_P = 0.25` — last round's sizes | 443–581–776 | 298–454–720 | unchanged |
| `A7` targeted at Tshopo (1.6 %) instead of Haut-Uélé (4.7 %) | 443–581–776 | 298–454–720 | unchanged |
| `A1_P = 0.00` — no transient reporting suppression | 446–581–781 | 298–454–721 | unchanged |

Two things worth saying plainly. First, the **width blend is still the biggest single judgement in
this forecast**: it moves the +4 90 % interval from 265–794 to 333–667, a factor of 1.6 in width.
Second, once the width is pinned by calibration, the artefact **probabilities reshape the fan but do
not resize it** — doubling A8, zeroing A9, doubling A4, reverting A6/A7 or re-targeting A7 all move
the +1 and +4 percentiles by at most a few cases, because the calibration re-solves the two scalars
to hit the same target. That is honest about what the artefacts do: they decide *where* the tail mass
sits, not how much there is. It is also the formal statement of §6.1 — the known Djugu and Isiro
disruptions move the shape of the left tail, not the median.

---

## 12. Where the data were too thin for a defensible forecast

* **The direction of the national trend.** All seven slope estimators are now negative, which is new,
  but they span −6.3 % to −0.01 % per week on the same seven weeks of the same series, the lag-1
  autocorrelation of the weekly log change is −0.18, and the best estimator of the next four blocks
  still carries no trend at all. **This forecast does not know which way the curve is going**, and
  says so by publishing a near-flat median with a fan wide enough to contain both a sustained decline
  and a re-acceleration.
* **The laboratory denominator.** The headline comparison (positivity 11.7 % → 10.0 % on flat effort)
  is **entirely an artefact of which four of seven days INSP's narrative reports**: the two parsed
  subsets are biased +9.5 % and −9.4 % against their own weeks (§4.1). The one defensible statement
  is that effort held its elevated level. Each week's figure rests on four parsed days, and that is
  the limit of what this indicator can support.
* **The provincial decomposition.** Used for nothing but artefact targeting. Ituri's share went
  53.5 % → 54.9 % → 44.4 % and North Kivu's 35.7 % → 34.3 % → 49.3 % in three weeks; Ituri's weekly
  log change keeps its sign 0 times in 4.
* **κ.** `mean3` (0.5319), `mean4` (0.5174), `mean6` (0.5150) and `all` (0.5151) are separated by 2 %
  of rms over 14 tests and point 3.3 % apart. I carry the rms winner because that is the standing
  rule, but this is a coin-toss margin and it is the largest single driver of the deaths numbers.
* **The isolation-pool surge.** A 61 % jump is large enough to matter and the data cannot say whether
  it is a reservoir of confirmations (A4 up) or a widened net catching negatives (A4 unchanged). The
  laboratory composition of 19–20 November points to the latter, on two provinces and two days.
  A4 is held and the disagreement is recorded.
* **The size of the known reporting disruptions.** Djugu, Isiro, Lwemba, Mambasa and Butembo are all
  documented and dated, but no source gives a case-notification effect. The §6.1 bound (≈1.7 % at +1)
  rests on invented sub-shares and is used only to show the effect is smaller than the level's own
  standard error, not as an estimate.
* **Tshopo, Bas-Uélé, Nord-Ubangi and Sud-Ubangi.** Blocks of 7 and 0 are not a series. Tshopo is
  carried at CSV level against the incident manager's contrary public statement (§4.4); the three
  newly affected provinces enter only through the additive A9.
* **Mobility data.** `data/raw/bdbv2026_mobility_data/` was read again. Its newest layers are
  Flowminder relocations to April 2026, Flowminder short-trip cohorts to 8 June 2026, IOM DTM Ituri
  round 14 of January 2026, OSRM travel times of March 2026 and static point-of-entry passenger
  counts of May 2026 — all six to eight months before this window. There is no defensible way to map
  any of it onto *reported confirmed counts* four weeks ahead, and nothing from it enters the model.
* **Uganda.** `data/processed/uganda/` ends 2026-07-28 at 20 confirmed cases and 2 deaths, with no
  new case since 26 July. DRC-only forecast; read and not used.
* **Not forecast here at all:** true incidence, under-ascertainment, whether the curve has turned, and
  spread to other provinces or countries. This file is about reported confirmed counts in DRC.

---

## 13. Self-check

`..._validate.py` re-reads the published CSV and the raw series independently of the model and
confirms:

* the anchor re-derives from the CSV as **2026-11-20, 11,762 cases / 5,775 deaths**;
* **16 rows**, header byte-for-byte equal to the required schema (and byte-identical to
  `forecasts/numbers/2026-11-17_full.csv`'s header), `country` = DRC on every row;
* all four horizon dates are **Sundays** strictly after the forecast date, with
  `days_from_anchor` = 9 / 16 / 23 / 30 consistent with the dates; `new` at +1 covers the **9-day**
  bridging interval and 7 days at +2…+4;
* every value is a **non-negative integer** and every row's 19 quantiles are **ascending**
  (lo90 ≤ lo80 ≤ … ≤ median ≤ … ≤ hi90);
* `+1 cumulative = anchor + +1 new` at **every one of the 19 quantile levels**, for both metrics
  (e.g. 11,762 + 443 = 12,205; 11,762 + 581 = 12,343; 11,762 + 776 = 12,538);
* cumulative quantiles are **≥ anchor** and **non-decreasing across horizons** at every level;
* implied cumulative CFR 0.4930 → 0.4946 → 0.4963 → 0.4982 against an anchor of 0.4910;
* published median ÷ central path: cases 1.008 / 1.021 / 1.023 / 1.024, deaths 1.013 / 1.027 /
  1.030 / 1.034 — the A2/A5/A9 premium of §7.3 and nothing else.

`ALL CHECKS PASSED`.
