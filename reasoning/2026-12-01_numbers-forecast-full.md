# Four-week-ahead reported-numbers forecast — 2026 Bundibugyo virus disease outbreak, DR Congo

**forecast_date** 2026-12-01 · **information cutoff** 2026-12-01T01:00Z · **country** DRC
**anchor** 2026-11-29 (a **Sunday**) — **12,366** cumulative confirmed cases, **6,082**
cumulative confirmed deaths
**output** `forecasts/numbers/2026-12-01_full.csv` (16 rows)

| horizon | date | weekday | days from anchor | block |
|---|---|---|---|---|
| +1 | 2026-12-06 | Sunday | **7** | 7 days, Mon 30 Nov – Sun 6 Dec |
| +2 | 2026-12-13 | Sunday | 14 | 7 days, Mon 7 Dec – Sun 13 Dec |
| +3 | 2026-12-20 | Sunday | 21 | 7 days, Mon 14 Dec – Sun 20 Dec |
| +4 | 2026-12-27 | Sunday | 28 | 7 days, Mon 21 Dec – Sun 27 Dec |

This forecast is about **reported confirmed counts only**. It is not a statement about true
incidence, about under-ascertainment, about spread to new provinces or countries, or about
whether the epidemic curve has turned.

**The headline of this round.** The series turned **up** for two consecutive weeks
(442 → 454 → **480**) and, for the first time since early October, three of the seven
national rate estimators are positive. The central path nonetheless stays **flat**, at
about **468 cases/week**, and the reason is not inertia — it is that the strongest new
evidence *agrees with flat and disagrees with the printed 480*. The anchor week's six
parsed laboratory days fall on exactly the same weekdays as those parsed for the week
ending 15 November, so for the first time the two weeks can be compared **like for like**:
testing throughput **fell 7.1 %** while positivity **rose 13.5 %**, and positives per
parsed day rose **5.4 %**. Carry that 5.4 % onto the 15 November week's full total and the
implied weekly level is **442 × 1.0538 = 465.8**, which lands within **0.4 %** of the
**467.4** the EWMA produces from the case series alone. Two independent routes, one number,
and both of them about **3 % below** the printed 480.

---

## 0. Sources

### 0.1 In repository — the only source of current-outbreak counts

| file | what is taken from it |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | **every** case and death figure in this forecast: the anchor, the weekly blocks, the daily increments, the day-of-week table, the suspected-in-isolation pool. |
| `data/processed/DRC_numerical_data_daily_metadata.json` | column definitions. |
| `data/spread-summaries/spread_summary.json` | the INSP national SitRep sentence for each reporting day, carrying the **provincial split** of that day's new confirmations and the **community-death / treatment-centre-death split**. Parsed day by day and validated against the CSV. |
| `data/context-summaries/context_summary.json` | the **national laboratory denominator** (samples analysed and positivity per day), laboratory functionality, bed occupancy, security / strike / supply / surveillance narrative. |
| `data/npi-summaries/npi_summary.json` | the **national contact-follow-up rate** and contacts under follow-up per day, by province; ring opening, household and health-facility decontamination, safe-and-dignified-burial coverage. |
| `data/pharma-summaries/pharma_summary.json` | the vaccination narrative (coverage levels only; §5). |
| `data/web_research/{flexible,effectiveness,other_findings,acceptance}_summary.json` | screened external material, newest entries **accessed 2026-12-01**, inside the cutoff. Used for qualitative context and artefact sizing. **No number from it enters the model's level, rate or κ.** |
| `data/raw/bdbv2026_mobility_data/`, `data/processed/README_bdbv2026_mobility_data.md` | read; **not used** — see §12. |
| `data/processed/uganda/` | read; the Uganda series ends 2026-07-28 at 20 confirmed cases, with no new case since 2026-07-26 and the Uganda outbreak declared over on 2026-08-26. DRC-only forecast; not used. |
| `forecasts/numbers/*_full*.csv`, `reasoning/2026-11-24_numbers-forecast-full.md` | the previous rounds, scored in §2. Treated as a prior, not copied. |

No `prior_forecasts/` mount exists in this repository; the previous round is read from
`forecasts/numbers/2026-11-24_full.csv` in-repo, as the runtime contract directs.

### 0.2 Web — context and cross-check only; no model input

* **US CDC Center for Forecasting and Outbreak Analytics**, *Scenario assessment: 2026
  Ebola disease outbreak caused by Bundibugyo virus in the DRC*,
  <https://www.cdc.gov/cfa-qualitative-assessments/php/data-research/eboladrc2026-scenarioassessment.html>,
  **assessment date 2 November 2026** (indicators as of 30 October), *fetched 2026-12-01* —
  **still not updated**, now four weeks old. Scenario C (very large, sustained outbreak)
  most likely at moderate confidence; several indicators consistent with Scenario B; none
  with Scenario A. On the trend: reported cases "may have stabilized", with the caveat that
  this may reflect reporting lags or declining case reporting while growth continues in
  some health zones and the outbreak spreads to new ones. A preparedness scenario set, not
  a forecast; **no number taken from it.**
* **epiforecasts `BVDOutbreakSize`** (Abbott, Sherratt, Brand, Funk), rendered summary,
  <https://epiforecasts.io/BVDOutbreakSize/stable/estimates/summary>, **data cut-off
  24 November 2026, page last updated 27 November 2026**, *fetched 2026-12-01* (also
  recorded in-repo in `data/web_research/flexible_summary.json`, accessed 2026-12-01).
  This is the only live public model of this outbreak. Latest reproduction number
  **0.92–1.05** (30 % CrI), 0.84–1.14 (60 %), 0.72–1.36 (90 %); latest growth rate
  **−0.006 to +0.003 per day** (30 %), −0.012 to +0.010 (60 %), **−0.023 to +0.024** (90 %).
  **It publishes no national weekly case or death forecast** — only health-zone forecasts
  (week to 1 December: Beni ≈ 81, 90 % 41–155; Bunia ≈ 68, 29–133; Mandima ≈ 43, 14–100;
  28 of 68 zones at even odds or better of reporting a case). It also states its own
  convergence caveats. **No number is taken from it**; it is used as a cross-check in §4.7
  and in §11.
* One bounded search for a published **national weekly** case forecast for this outbreak
  returned none (`WebSearch`, 2026-12-01); the hits were the CDC scenario pages, the June
  2026 CDC MMWR scenario projections and WHO situation reports. As in each previous round,
  **no external forecast of DRC reported weekly counts exists to compare against.**

*Methods* cited for the model family (methods only; no outbreak number taken from them):
Chowell, Tariq & Hyman, *BMC Medicine* 2019;17:164 (sub-epidemic wave framework);
Roosa et al., *J R Soc Interface* 2020;17:20200447 (damped growth rates for short-term DRC
Ebola forecasts); Worden et al., *PLoS NTD* 2019;13(8):e0007512 (Monte-Carlo percentile
intervals).

### 0.3 In-repo screened research used for qualitative context and artefact sizing

All of the following reach this forecast **through** `data/web_research/`; URLs and dates
are those recorded in the repository's own `source_history` fields.

| date | source | what is used |
|---|---|---|
| 25 Nov 2026 | Radio Moto, <https://www.radiomoto.net/2026/11/25/les-zones-de-sante-de-butembo-et-katwa-rassurent-sur-la-bonne-evolution-de-la-riposte-contre-ebola/> | At the Butembo/Katwa press briefing of 25 November, care providers and hygienists **confirmed the strike but said agents have resumed work**, demands still pending. The unlimited strike of the Butembo, Katwa and Musienene treatment and transit centres, running since 12 November, was the stated basis for raising **A1** last round. → **A1 lowered**. |
| 24 Nov 2026 | WHO Director-General, X, <https://x.com/DrTedros/status/2125204374259454343> | WHO staff and Congolese health-ministry colleagues **safely evacuated** from the hospital at **Akwe (Ituri)** after sheltering for over three days. The dated disruption that justified **A6 = 0.70** last round has closed. → **A6 lowered**. |
| 30 Nov 2026 | AP via The Philadelphia Inquirer, <https://inquirer.com/news/nation-world/congo-ebola-outbreak-6000-dead-attacks-health-workers-hospitals-20261130.html> | MSF: the response is **concentrated in some areas at the expense of other hotspots**, the **North Kivu response is too slow**, **Haut-Uélé is being overlooked**, and facilities lacking essential supplies are **becoming transmission sites**. → **A8 raised**; **A7 re-read as chronic, not acute**. |
| 27 Nov 2026 | WHO news release, <https://www.who.int/news/item/27-11-2026-who-issues-updated-ebola-response-recommendations--calling-for-improved-security-and-accelerated-research> | Updated Temporary Recommendations (dated 25 November); the IHR Emergency Committee **deeply concerned** by continued transmission and the high death toll; WHO has verified **at least 94 attacks on health care** since the PHEIC was declared six months earlier. → **A8**. |
| 28 Nov 2026 | Radio Okapi, <https://www.radiookapi.net/2026/11/28/actualite/sante/ebola-bafwasende-les-autorites-preparent-la-reprise-des-activites-de> | Ebola response activities in **Bafwasende (Tshopo)** suspended since end-October after violence against health teams; a provincial delegation on the ground ~10 days preparing a restart. → **A9**. |
| 28 Nov 2026 | ACP, <https://acp.cd/science-sante-environnement/hausse-des-cas-ebola-la-construction-dun-centre-de-traitement-supplementaire-recommandee-a-beni/> | Beni Urban Youth Parliament, citing data published 27 November to 25 November: **Beni health zone had 187 active cases**, the most of North Kivu's 18 affected health zones, with reception capacity appearing insufficient. → **A8**. |
| 30 Nov 2026 | ACP, <https://acp.cd/province/ebola-a-tchomia-26-jours-sans-nouveau-cas-la-vigilance-communautaire-simpose-medecin-chef-de-zone/> | **Tchomia (Ituri)**: 26 days without a notified case; cumulative 87 confirmed, 36 deaths. Consistent with the series' falling Ituri block. |
| 30 Nov 2026 | Reuters via Yahoo News, <https://www.yahoo.com/news/science/articles/ebola-bundibugyo-treatment-prevention-trials-123759710.html> | The PARTNERS therapeutic trial has recruited **more than 1,000 patients** with 28 days of follow-up each; **mortality among trial participants ≈ 21 % against ≈ 50 % across the wider outbreak**. The EBO-PEP prophylaxis trial has enrolled more than 800. Used **only** as the population-level finding in §5; no regimen, dose or procedural detail is taken, used or recorded. |
| 28 Nov – 1 Dec 2026 | Al Jazeera/AFP, <https://www.aljazeera.com/news/2026/11/28/>; AFP via Free Malaysia Today (1 Dec 2026); Euronews/AFP (30 Nov 2026) | Candidate-vaccine trials opening: a trial announced by the Uganda Virus Research Institute on 27 November (enrolment target 224), and a trial beginning in **Bunia on 30 November 2026**. Population-level scale only; see §5. |
| 25 Nov 2026 | CongoQuotidien, <https://www.congoquotidien.com/2026/11/25/ebola-nord-kivu-nouvelles-notifications/> | Relays a Council of Ministers briefing: national follow-up rate 82.6 %, and 71 of 109 national new cases on 17 November in North Kivu. Corroborates the provincial shift; the in-repo CSV remains the count of record. |
| 30 Nov 2026 | Health Cluster DRC bulletin via ReliefWeb, <https://reliefweb.int/attachments/4b6cf515-d659-4d50-bb83-51135295ecc3/Bulletin_Cluster_Sante_Octobre_2026_V_final.pdf> | October 2026 programme data; context only. |

**Deliberately not used.** The repository's screened research also contains
laboratory-assay, genomic-sequencing and vaccine/therapeutic-construct material. That is
operational biological-methods content, outside this task's safety boundary; it was not
opened for content, not summarised and not used. Nothing in this forecast depends on it.
Where a source mixes safe population-level findings with such content (for example the
laboratory narrative), only the high-level counts of **samples analysed** and
**positivity** are taken.

### 0.4 Scripts (all under `reasoning/code/`, all run with `/usr/bin/python3 -I`)

| script | role | output |
|---|---|---|
| `2026-12-01_numbers-forecast-full_fit.py` | frame: anchor, horizons, **Sunday-ending** weekly blocks, paces, log-linear fits, day-of-week table, provincial daily/weekly splits, laboratory denominators (with a day-by-day check against the CSV), isolation pool, contact follow-up, and a generic score of every past round | `..._frame.json` |
| `2026-12-01_numbers-forecast-full_ratecheck.py` | walk-forward one-block and multi-block backtest of 16/20 estimators of the national weekly series; provincial-sum vs national; sign stability; lag-1 autocorrelation | `..._ratecheck.json` |
| `2026-12-01_numbers-forecast-full_kappacheck.py` | walk-forward backtest of ten estimators of κ; κ dispersion; community-death share | `..._kappacheck.json` |
| `2026-12-01_numbers-forecast-full_scoreprior.py` | re-scores every past round's horizons with a **day-of-week-aware** completion of partly observed blocks | `..._scoreprior.json` |
| `2026-12-01_numbers-forecast-full_evidence.py` | the derived indicator arithmetic quoted in §4, including the **like-for-like** laboratory test and the laboratory-route level estimate | `..._evidence.json` |
| `2026-12-01_numbers-forecast-full_model.py` | the forecast: central path, width calibration, 400,000-path simulation, **writes the CSV** | `forecasts/numbers/2026-12-01_full.csv`, `..._sim.json` |
| `2026-12-01_numbers-forecast-full_validate.py` | independent self-check of the published CSV against the raw series | `..._validate.json` |
| `2026-12-01_numbers-forecast-full_sensitivity.py` | how far the answer moves under each alternative judgement, for cases **and** deaths | `..._sensitivity.json` |

No forecast value is typed into any script. Every published number is produced by
`..._model.py` from named constants, and every named constant has its basis in a comment
beside it.

---

## 1. Anchor and horizons — verified

`..._validate.py` re-derives the anchor from `DRC_numerical_data_daily.csv` without
reference to the runtime contract: the latest date on or before the cutoff reporting either
cumulative confirmed cases or cumulative confirmed deaths is **2026-11-29**, with
**12,366 cases / 6,082 deaths** (cumulative CFR 0.4918). This agrees with the pipeline
contract. All four horizon dates are Sundays strictly after the forecast date, and
`days_from_anchor` is **7 / 14 / 21 / 28**.

**The anchor is a Sunday**, which has three consequences:

1. **The +1 block is exactly seven days** (Mon 30 Nov – Sun 6 Dec). There is no bridging
   interval to stretch or compress this round; every one of the four blocks is a full
   calendar week.
2. **The day-of-week term is exactly inert.** The factors are renormalised to mean 1 over
   the seven weekdays, so the mean factor over any seven consecutive days is 1 by
   construction. `DOW_MULT` evaluates to `[1.0, 1.0, 1.0, 1.0]` and the model prints it.
   `DOW_SHRINK` has no effect; the sensitivity run confirms a 0.0 % move at +4.
3. **The weekly series is re-cut Sunday-ending**, restoring the alignment used up to the
   2026-11-17 round. Every Sunday boundary from 2026-07-12 to 2026-11-29 is present in the
   CSV — **21 consecutive complete blocks**. The two missing Sundays (2026-06-28,
   2026-07-05) truncate the history before that. The backtests of §3 and §8 are re-run from
   scratch on the re-cut series.

**Calendar gaps** anywhere in the last ten weeks: 2026-10-07 and 2026-10-08 (recoveries
reported, cases and deaths not) and 2026-11-02 (no row at all). **None is a Sunday**, so no
weekly block is affected. The 2 November hole still costs the day-of-week table one Monday
and one Tuesday, which is why Monday and Tuesday rest on four observations and every other
weekday on five — immaterial this round, because the table is inert (§1.2); it enters only
through `..._scoreprior.py`, where it completes the partly observed blocks of *previous*
rounds.

---

## 2. Scoring the previous round, and what changed as a result

### 2.1 Last week's forecast against what has since been observed

The 2026-11-24 round anchored on 2026-11-20 (11,762 / 5,775) and published a +1 for Sunday
2026-11-29, a **nine-day** block (Sat 21 – Sun 29 Nov). That block has now **closed
completely** — no completion rule is needed:

```
cases  12,366 − 11,762 = 604   against a published median of 581  → log ratio +0.039, PIT 59.2
deaths  6,082 −  5,775 = 307   against a published median of 310  → log ratio −0.010, PIT 47.9
```

Both land **inside the 50 % interval** (cases 521–650, deaths 277–347) and close to its
centre. The round's mean log ratio is **+0.0145** and its rms **0.0283** — the lowest rms of any
round in the record, although on the two observations its +1 has so far resolved rather
than a full set of eight. Deaths were within **1 %**.

The 2026-11-17 round's +2 also closed exactly: cases 480 against a median of 470
(log ratio +0.021), deaths 250 against 248 (+0.008); both inside the 50 % interval.

### 2.2 The whole record, by horizon

From `..._frame.json` (generic scorer) and `..._scoreprior.json` (day-of-week-aware):

| horizon | n | cov 50 % | cov 90 % | mean log ratio | rms log ratio | mean PIT |
|---|---|---|---|---|---|---|
| +1 (all rounds) | 38 | 0.58 | 0.97 | **+0.0002** | **0.1799** | 50.7 |
| +1 (last 8 rounds) | 18 | 0.72 | 1.00 | +0.039 | 0.1135 | 56.5 |
| +1 (last 4 rounds) | 8 | 0.88 | 1.00 | −0.044 | 0.0842 | 41.7 |
| +2 (last 6 rounds) | 10 | 1.00 | 1.00 | −0.039 | 0.0964 | 45.6 |
| +3 (last 6 rounds) | 8 | 1.00 | 1.00 | −0.049 | 0.1221 | 45.9 |
| +4 (last 6 rounds) | 6 | 1.00 | 1.00 | **−0.105** | 0.1305 | 41.4 |
| +2 / +3 / +4 (all rounds) | 36 / 34 / 32 | 0.64 / 0.62 / 0.75 | 0.92 / 1.00 / 0.94 | −0.021 / −0.024 / −0.064 | 0.2568 / 0.2729 / **0.3187** | — |

Three facts, all acted on below:

* **The +1 record is now almost exactly unbiased over its whole length**: mean log ratio
  +0.0002 across 38 observations, mean PIT 50.7. There is no systematic correction to make.
* **The +4 recent record is running 10 % hot** (mean log ratio −0.105 over six rounds),
  i.e. the published +4 medians have been *above* the outcomes. That is the one horizon
  where the model family has a visible residual bias, and it is an argument *against*
  letting the median drift up with horizon — which is what re-centring prevents (§7.4).
* **The intervals remain too wide** in the recent record: 50 % coverage of 1.00 at +2, +3
  and +4 against nominal 0.50, and 90 % coverage of 1.00 everywhere. This is why the width
  target blends the recent record in at 50 % (§9.1) and why the published fan narrows
  slightly relative to last round.

### 2.3 What I changed, and what it is worth

| # | change | from | to | basis | worth at +4 |
|---|---|---|---|---|---|
| 1 | **Block alignment** | Friday-ending, +1 = 9 days | **Sunday-ending, +1 = 7 days** | the anchor moved to a Sunday (§1) | re-cuts every input; the day-of-week term becomes inert |
| 2 | **Carried rate** | −0.0045 /wk | **+0.00065 /wk** | r̂ moved from −0.0303 to **+0.0043** as three of seven estimators turned positive; `RATE_SHRINK` unchanged at 0.15 | +0.0 % (the whole 0.00→1.00 span moves +4 cumulative by 0.2 %) |
| 3 | **κ estimator**, same selection rule (lowest backtest rms) | `mean3` = 0.5319 | **`mean2` = 0.52363** | §8.1 | −0.1 % on deaths |
| 4 | **κ random-walk sd** | typed 0.050 | **derived, 0.08568/√2 = 0.06058** | §8.2 — an AR(1) fit to ln κ | widens the deaths fan ~5 % at every horizon |
| 5 | **A1 lowered** | 0.35 | **0.30** | §6 — the Butembo/Katwa/Musienene strike ended on 25 November | left tail only |
| 6 | **A4 lowered** | 0.10 | **0.07** | §4.3 — the isolation pool collapsed, 1,951 → 1,180/day | tail shape only |
| 7 | **A6 lowered** | 0.70 | **0.45** | §6 — the Akwe hospital siege resolved; Ituri's laboratories back to 100 % | left tail only |
| 8 | **A7 lowered** | 0.50 | **0.35** | §6 — Haut-Uélé's deficit is chronic (already inside LEVEL), not a dated acute stoppage | left tail only |
| 9 | **A8 raised** | 0.25 | **0.30** | §6 — national contact follow-up fell 85.1 % → 74.4 % over four days | right tail at +2…+4 |

**The honest accounting.** `..._sensitivity.json` re-runs the **previous round's
conventions in full** (κ = `mean3`, κ walk sd 0.050, A1 0.35 / A4 0.10 / A6 0.70 / A7 0.50
/ A8 0.25) on today's data: deterministic cumulative at +4 would be **14,238 cases /
7,074 deaths** against this round's **14,238 / 7,064** — **identical on cases** and
**−0.14 % on deaths**. None of this round's parameter choices moves the central path. What
moved it is only the data: the level moved from 450.99 (Friday-cut) to **467.38**
(Sunday-cut, on blocks 442 / 454 / 480).

Concretely, for the week ending **2026-12-13** (the previous round's +3, this round's +2):

| | 2026-11-24 round | 2026-12-01 round | change |
|---|---|---|---|
| new confirmed cases, median | 455 | **478** | **+5.1 %** |
| new confirmed deaths, median | 244 | **251** | **+2.9 %** |

and for the week ending **2026-12-20** (both rounds' +3/+4):

| | 2026-11-24 round | 2026-12-01 round | change |
|---|---|---|---|
| new confirmed cases, median | 454 | **478** | +5.3 % |
| new confirmed deaths, median | 244 | **253** | +3.7 % |

---

## 3. The trend: the backtest, re-run on the re-cut series

Because the anchor moved to a Sunday, `..._ratecheck.py` re-runs the walk-forward backtest
from scratch on the **Sunday-cut** series (21 blocks, **46** scored multi-horizon
predictions, every estimator fitted only on blocks strictly before the one it predicts).

**Q1 — how much trend should be extrapolated? rms log error, pooled over h = 1…4 (n = 46):**

| estimator | h=1 | h=2 | h=3 | h=4 | **pooled** |
|---|---|---|---|---|---|
| **EWMA(λ=0.50) over 6 blocks, r = 0** | **0.1094** | 0.1361 | **0.1494** | 0.1523 | **0.1364** |
| EWMA(λ=0.35), r = 0 | 0.1111 | **0.1345** | 0.1497 | 0.1555 | 0.1372 |
| EWMA(λ=0.50), r = 0.30 × slope₆ | 0.1107 | 0.1416 | 0.1532 | **0.1457** | 0.1375 |
| EWMA(λ=0.50), r = 0.15 × slope₄ | 0.1104 | 0.1393 | 0.1524 | 0.1588 | 0.1398 |
| mean of last 3, r = 0 | 0.1175 | 0.1362 | 0.1518 | 0.1568 | 0.1400 |
| mean of last 4, r = 0 | 0.1163 | 0.1377 | 0.1548 | 0.1563 | 0.1408 |
| persistence (last block), r = 0 | 0.1156 | 0.1537 | 0.1651 | 0.1647 | 0.1495 |
| EWMA(λ=0.50), r = 0.45 × slope₄ | 0.1141 | 0.1515 | 0.1706 | 0.1924 | 0.1571 |
| persistence, r = 1.00 × slope₄ | 0.1464 | 0.2225 | 0.2697 | 0.3306 | 0.2452 |

The conclusion is unchanged. **Zero trend wins pooled and at h = 1 and h = 3**; at h = 2 the
winner (0.1345) is also an r = 0 estimator; at h = 4 the only estimator that beats r = 0 is
EWMA with 0.30 × slope₆, by 4 % (0.1457 against 0.1523), which is inside the noise of 46
tests. Within an estimator family the error rises **monotonically** with the amount of trend
carried (r = 0 → 0.1364 pooled, 0.15×sl₄ → 0.1398, 0.30×sl₄ → 0.1469, 0.45×sl₄ → 0.1571,
full → 0.2452), and full extrapolation is **1.8× worse pooled and 2.2× worse at h = 4**.

**The mechanism**, in one number: the **lag-1 autocorrelation of the national weekly log
change is −0.1639** over 20 changes. Last week's direction *anti*-predicts next week's —
which is the single most important thing to hold on to when a series that has just printed
two consecutive rises (442 → 454 → 480, log changes +0.0268, +0.0557) tempts one to carry
the third.

**The one place the ranking is close, reported because it cuts the other way.** Over the
**last eight** scored blocks only, plain **persistence** (rms 0.0478) is within 2 % of the
six-block damped EWMA (0.0470), and in the thin Q2 check persistence was the best of the
three one-block projectors (rms 0.0412 against 0.0473 national-damped and 0.0519
provincial-sum) — because all three under-predicted the anchor week:

```
week ending   observed   prov_sum    national    persistence
2026-11-15       442       452.6       452.0        458.0
2026-11-22       454       438.5       438.7        442.0
2026-11-29       480       443.3       447.1        454.0
```

Carrying persistence instead of the EWMA would put the level at **480** rather than 467.4,
**+3.0 %**. The sensitivity run prices exactly that (`LEVEL_BLOCKS = 1`): cumulative cases
at +4 move from 14,238 to **14,289**, **+0.4 %**. The EWMA is kept because it wins the
pooled backtest over 46 predictions at every horizon, and because the independent
laboratory route (§4.1) lands on the EWMA's number, not on persistence's.

**Q2 — does the provincial decomposition earn its place?** Predicting each of the last three
national blocks from the blocks before it: provincial-sum rms **0.0519**, national damped
**0.0473**, national persistence **0.0412**. Three points is thin and is reported as thin,
but there is still no evidence the decomposition helps. **Sign stability** of the weekly log
change: Ituri keeps its sign 2 of 4 times, North Kivu 3 of 4, Haut-Uélé **0 of 4**, Tshopo
1 of 4, "Other" 0 of 4, the national series 3 of 4.

**Conclusion carried into the model.** `RATE_SHRINK = 0.15`, unchanged for the fourth
round. Zero is again the optimum; 0.15 is kept so the path is not flat purely by
construction and so the directional evidence has somewhere to land.
`..._sensitivity.json` shows the whole span of shrink from 0.00 to 1.00 moves cumulative
cases at +4 by **−0.03 % to +0.16 %** — this knob is nowhere near where the uncertainty
lives.

---

## 4. The level, and what the evidence says about direction

### 4.1 The laboratory denominator — **like-for-like for the first time, and mildly positive**

The 2026-11-24 round could not read the laboratory evidence because the parsed days of two
adjacent weeks fell on different weekdays, and this series has a 1.35:1 heaviest-to-lightest
day-of-week ratio. **This round the problem disappears.** Two new regular expressions were
needed (INSP moved the date to *after* the positivity phrase from 25 November and dropped
the year from 28 November), and with them **all six** reporting days of the anchor week
parse — Tue 24 Nov to Sun 29 Nov — which is **exactly** the weekday set parsed for the week
ending **15 November**. Those two weeks can be compared with no day-composition correction
at all:

| week ending | parsed days | samples/day | positivity | positives/day |
|---|---|---|---|---|
| 2026-11-15 | Tue…Sun (6) | 567.7 | 0.1145 | 65.00 |
| **2026-11-29** | **Tue…Sun (6)** | **527.3** | **0.1299** | **68.50** |
| ratio | — | **0.9289** | **1.1345** | **1.0538** |

Three readings follow, in increasing order of usefulness:

1. **The rise is not a testing artefact.** Throughput **fell 7.1 %**. A wider net cannot
   explain more confirmations when the net got smaller.
2. **Nor is it only concentration of the suspect pool.** If the number of confirmable people
   presenting were unchanged and the throughput move were pure concentration, positivity
   would move exactly inversely with effort: 0.1145 / 0.9289 = **0.1233**. Observed
   **0.1299** — **5.4 % above** that, which is precisely the 5.4 % rise in positives per
   parsed day. So about **5.4 % more confirmable disease over two weeks**, ≈ **+2.7 %/week**.
3. **An independent estimate of the level.** The ratio 1.0538 is day-composition-free, so
   applying it to the 15 November week's **full seven-day CSV total** gives a weekly level
   that never passes through the anchor week's printed number:

```
442 × 1.0538 = 465.8 cases/week          (laboratory route)
EWMA(6, λ=0.50) on the case series        = 467.4 cases/week   (§4.6)
anchor week as printed                    = 480
```

The two routes agree to **0.4 %** and both sit **about 3 % below** the printed 480. That is
the single strongest piece of evidence in this round, and it is what makes the flat central
path a *conclusion* rather than a default.

**The naive comparison, shown so the reader can see what was avoided.** Against the
immediately preceding week (ending 22 November, only **two** parsed days, Mon 16 and
Thu 19), positivity appears to leap from 0.0927 to 0.1299, a ratio of **1.40**, on effort
down 15 %. That would read as a 40 % surge. It is a two-day subset, one of whose days
(19 November, 43 cases on 753 samples) is the single lowest-positivity, highest-throughput
day in the parsed record. The like-for-like figure of 1.13 is the one used.

**Validation.** On every one of the six parsed anchor-week days the national laboratory
positives **exactly equal** that day's CSV increment of cumulative confirmed cases
(66, 68, 87, 78, 64, 48 — summing to 411, with 23 November's 69 completing the week's 480).
The laboratory line and the case line are the same quantity measured two ways, and they
agree.

### 4.2 Laboratory **functionality** — a restorable deficit, recorded both ways

* **Ituri**: 13 of 15 laboratories functional on 25 November (the Nizi and Lita sites
  suspended for insecurity), back to **15 of 15 (100 %)** on 28 November.
* **Haut-Uélé**: only **3 of 13** laboratories functional on 25, 28 and 29 November (23 %
  of health zones covered).
* **Bas-Uélé**: at the Buta laboratory on 26 November, **26 of 50 samples (52 %)** declared
  non-conforming, attributed to missing accompanying forms and haemolysis; 24 analysed.
* **Nord-Ubangi**: 21 samples still under analysis in the health zones on 26 November.

This is a genuinely two-sided indicator: national throughput is **down** (no step-up in
train, argues against A3), but there is a large **restorable** deficit that could convert
into reported cases if it is fixed (argues for A3). The two readings offset and **A3 does
not move** (§6).

### 4.3 The suspected-cases-in-isolation pool — **collapsed**

Weekly mean of `national_suspected_cases_in_isolation`:

| week ending | 2026-11-08 | 2026-11-15 | 2026-11-22 | **2026-11-29** |
|---|---|---|---|---|
| mean per day | 1,015.7 | 1,323.3 | 1,950.7 | **1,180.0** |

A ratio of **0.605**, and the anchor week's daily values are tight (1,161, 1,092, 1,248,
1,183, 1,160, 1,222, 1,194). The surge that the last two rounds held **A4** at 0.10 for —
on the possibility that it was a reservoir of future confirmations — has emptied without
producing a confirmation surge. **A4 is lowered to 0.07**, not to zero, because contacts
under follow-up moved the other way (§4.4).

### 4.4 Contact follow-up — the clearest deterioration of the round

The national rate fell on four consecutive days before a partial recovery:

| date | 23 Nov | 24 Nov | 25 Nov | 26 Nov | 27 Nov | 28 Nov | 29 Nov |
|---|---|---|---|---|---|---|---|
| national follow-up rate | 77.6 % | 85.1 % | 82.1 % | 79.2 % | 77.6 % | **74.4 %** | 77.8 % |
| contacts under follow-up | 31,924 | 35,105 | 46,424 | 35,472 | 37,674 | 45,944 | 38,832 |

Weekly mean **0.8113 → 0.7911** while the contact pool **grew 14.5 %** (33,849 → 38,768 per
day). The threshold INSP measures against is 95 %, and the rate has not reached it once.
(Two of these seven days, 26 and 27 November, needed a new INSP sentence form — "fell
further to" — added to `..._fit.py`; without it the anchor week would have been measured on
five days. The indicator is evidence only and enters no model quantity.)

The provincial split matters more than the national number. **North Kivu**, which now prints
**53 %** of the national block, holds the largest and fastest-growing share of the pool —
16,155 → 16,455 → 17,581 → 17,412 → **19,098** contacts across 25–29 November — at the
country's **lowest** rate every single day (67.8 %, 73.9 %, 71.7 %, 73.7 %, 71.5 %). Ituri
ran 89.9 % → 83.4 % → 82.4 % → 73.7 % → 83.5 %.

North Kivu's ring opening across the same five days: 63.9 %, 66.7 %, 51.9 %, 73.0 %,
**47.0 %**; household decontamination 42.1 %, 44.8 %, **25.0 %**, 52.9 %, 40.0 %. Ituri's
own indicators, by contrast, **recovered** (rings 10/18, 17/27, 22/29, 16/22, 21/26;
households 12/17, 28/40, 39/52, 39/42, 30).

This is the basis for **raising A8** (§6) — a control-degradation mechanism that pushes
*more* reported cases one to two generations later, i.e. at +2…+4, not at +1.

### 4.5 The provincial picture — the epicentre has moved

| province | wk end 11-15 | wk end 11-22 | wk end 11-29 | share now | share of the +26 move |
|---|---|---|---|---|---|
| Ituri | 227 | 199 | **185** | 0.385 | −54 % |
| **North Kivu** | 169 | 227 | **255** | **0.531** | **+108 %** |
| Haut-Uélé | 35 | 27 | 30 | 0.062 | +12 % |
| Tshopo | 10 | 1 | 10 | 0.021 | +35 % |
| Other | 1 | 0 | 0 | 0.000 | 0 % |

The national block's +26 is North Kivu's +28 minus Ituri's −14 plus smaller moves. North
Kivu has now overtaken Ituri and prints a majority of confirmations for the first time.
Corroborating outside the series: Beni health zone had **187 active cases** on 25 November,
the most of North Kivu's 18 affected health zones (ACP, 28 Nov); epiforecasts puts Beni
highest in its health-zone forecast for the week to 1 December (≈ 81, 90 % 41–155); INSP
reports a health centre at Ngongolyo (Beni) vandalised with an attempted arson on
29 November. On the Ituri side, Tchomia reported **26 days without a case** on 30 November.

**This is not carried as a provincial projection.** §3 Q2 shows the decomposition does not
beat the national series, and Haut-Uélé's sign is stable 0 of 4 times. The provincial shares
are used **only** to target the province-specific artefacts A6 (Ituri, 38.5 % of the block)
and A7 (Haut-Uélé, 6.2 %), and to decide, qualitatively, that the risk at +2…+4 is skewed
**up** rather than down — which is what A8 encodes.

### 4.6 The level estimator, with arithmetic

`LEVEL_BLOCKS = 6`, `LEVEL_LAMBDA = 0.50` — the backtest winner of §3. The six
Sunday-ending blocks and the EWMA weights (newest first, 0.5079, 0.2540, 0.1270, 0.0635,
0.0317, 0.0159):

```
2026-10-25  508     2026-11-01  472     2026-11-08  458
2026-11-15  442     2026-11-22  454     2026-11-29  480   (the anchor week)

ln 480 = 6.173786   ln 454 = 6.118097   ln 442 = 6.091310
ln 458 = 6.126869   ln 472 = 6.156979   ln 508 = 6.230481

older blocks detrended FORWARD at the carried rate (+0.0006512/week), j = blocks back:
 0.5079×(6.173786+0.000000) = 3.135666
 0.2540×(6.118097+0.000651) = 1.554162
 0.1270×(6.091310+0.001302) = 0.773762
 0.0635×(6.126869+0.001954) = 0.389180
 0.0317×(6.156979+0.002605) = 0.195259
 0.0159×(6.230481+0.003256) = 0.099116
                      total = 6.147145        →  exp = 467.38 cases/week
```

**LEVEL = 467.38**, which is **97.4 %** of the anchor week's 480 and sits inside the cluster
of national level estimators: anchor week 480.0, 14-day pace 467.0, 21-day pace 458.7,
28-day pace 458.5, 3-block log-linear 477.7, 4-block 470.0, 6-block 454.2, 8-block 459.6,
10-block 475.6. It is also within **0.4 %** of the independent laboratory-route estimate of
465.8 (§4.1).

The **rate** is the mean of the same seven national slope estimators as the last four
rounds, shrunk by 0.15:

| estimator | slope / week |
|---|---|
| 3-block log-linear | **+0.04124** |
| 4-block log-linear | **+0.01675** |
| 6-block log-linear | −0.01245 |
| 8-block log-linear | −0.00638 |
| 14-day pace (934 vs 900) | **+0.01854** |
| 21-day pace (1,376 vs 1,438) | −0.01469 |
| 28-day pace (1,834 vs 1,929) | −0.01263 |
| **mean r̂** | **+0.00434** |
| **× RATE_SHRINK 0.15 → carried rate** | **+0.00065** |

**Three of seven are now positive**, where last round all seven were negative. The estimators
span −1.5 % to +4.1 % per week on the same seven weeks of the same series. This is not a
direction; it is the same non-identification as every previous round, now straddling zero
rather than sitting on one side of it. The carried rate of **+0.065 %/week** is, in honesty,
a tilt inside the noise.

`SIGMA_LEVEL` is **derived, not chosen**: the residual sd of ln(block) about the EWMA level
is **0.04495** — much smaller than last round's 0.0861, because the Sunday cut produces a
far tighter six-block window (442–508) than the Friday cut did (438–538) — the EWMA's
effective sample size is 1/Σw² = **2.908**, so the level's standard error is
0.04495/√2.908 = **0.02636**. The level itself is known to about **±2.6 %** this round,
against ±5 % last round. That tightening is real and it is the reason the fan can narrow
without any change to the width machinery.

### 4.7 Cross-check against the only live external model

epiforecasts' `BVDOutbreakSize` (data to 24 November, page updated 27 November) puts the
latest growth rate at **−0.006 to +0.003 per day** (30 % CrI), **−0.023 to +0.024** (90 %),
and the latest reproduction number at **0.92–1.05** (30 %), 0.72–1.36 (90 %). In weekly log
terms its 90 % band is **−0.161 to +0.168**. The carried rate here, **+0.00065/week**, sits
essentially at the centre of that band, and the published fan (§9) is comfortably wider than
the growth-rate band alone, as it must be since it also carries observation noise and the
artefact stack. The agreement is a sanity check, not an input: **no number from that page
enters this model.**

### 4.8 Disagreements with the series, recorded

* The CDC scenario assessment of 2 November says reported cases "may have stabilized", with
  the caveat that this may reflect reporting lags. The series since then has printed 472,
  458, 442, 454, 480 — stabilisation with a late upward wobble. No disagreement.
* **A disagreement that persists:** INSP's cumulative count of infected front-line personnel
  in Haut-Uélé has been published as 53 (21 Nov), 60 (22 Nov), 53 (26, 27 and 29 Nov).
  Internally inconsistent; cannot be used for trend; not used.
* **A second:** on 25 November CongoQuotidien, relaying a Council of Ministers briefing,
  reports 1,743 patients in isolation nationally, against the CSV's figures of 1,248 and
  1,183 for 25 and 26 November. The briefing appears to carry an older cut
  (17 November's CSV value is 1,743 exactly). **The in-repo CSV is the count of record.**

---

## 5. Intervention effects inside the window — assessed, and excluded from the central path

**Pharmaceutical — excluded, with the reasoning stated.**

* *Vaccination.* `pharma_summary.json` records cumulative Ervebo coverage by 20 November of
  ≈ 4,169 at Bunia and 549 at Mongbwalu (Ituri), 14,968 in Tshopo (provincial coverage
  ≈ 100 %), 3,522 of 4,428 registered in Haut-Uélé (79.5 %), ≈ 2,099 in Bas-Uélé, and
  **4,828 in North Kivu against a provincial target of 36,070** — i.e. **13 %** of target in
  the province that now prints 53 % of national confirmations, with repeated stock-outs
  (Bas-Uélé exhausted from 8 October; a pre-stock-out alert in Ituri on 17 November;
  671 of 5,500 doses remaining in North Kivu on 19 November). The campaign is overwhelmingly
  **frontline providers**, not rings around cases. Even a fully effective vaccine delivered
  at this coverage, to this population, cannot move national *reported* counts inside four
  weeks.
* *Therapeutics and trials.* The PARTNERS trial has recruited more than 1,000 patients and
  reports mortality of about **21 % among participants against roughly 50 % across the wider
  outbreak** (Reuters, 30 Nov). Two candidate-vaccine trials opened at the end of the
  window's start (Uganda, announced 27 Nov, target 224; Bunia, first injections
  30 Nov). **No procedural, dose or design detail is used, recorded or inferred here** —
  only the population-level scale. Even on the most favourable reading, the arithmetic does
  not reach the national series inside four weeks: **62.8 % of this week's confirmed deaths
  were community deaths** confirmed by post-mortem swab (§8.2), i.e. people who never
  reached a treatment centre at all, and a trial enrolling ~1,000 patients cumulatively
  since August cannot move a κ that has sat in 0.455–0.561 for twelve consecutive weeks.
  κ is therefore carried from the series, not adjusted downward (§8.1), and the
  sensitivity run shows the entire plausible κ range moves +4 cumulative deaths by
  **−0.2 % to +0.1 %**.

**Non-pharmaceutical — the net effect is in the *artefacts*, both ways, not in the central
path.** Ring opening, decontamination, safe-and-dignified burial and contact follow-up are
all measured daily in `npi_summary.json` and all sit far below their own thresholds; they
are deteriorating in North Kivu and recovering in Ituri (§4.4). A deterioration of control
raises future reported cases (A8, raised); a deterioration of *reporting capacity* lowers
them (A1/A6/A7, all lowered this round as their dated causes resolved). Neither is carried
as a trend, because the series cannot identify one.

**There is no evidence in the data supporting a turning point inside the window**, and none
is imposed. The three-week trajectory 442 → 454 → 480 is flat-to-mildly-rising; the
laboratory route says +2.7 %/week over two weeks; the backtest says carrying any of it makes
the forecast worse. A flat path is what survives.

---

## 6. Named reporting artefacts

Every one is a **reporting** mechanism: something that moves the *reported* count without a
corresponding move in disease, or a control change that moves reported cases one to two
generations later. All probabilities and sizes are in `..._model.py` beside the evidence
that sets them.

| id | what | applies at | p | size | direction |
|---|---|---|---|---|---|
| A1 | transient reporting suppression, not given back | every block | **0.30** ↓ | ×U(0.82, 0.97) | down |
| A2 | additive backlog / harmonisation lump | every block | 0.05 | +U(60, 320) cases | up |
| A3 | persistent detection catch-up (ratchet) | every block | 0.10 | ×U(1.03, 1.15) | up |
| A4 | persistent ascertainment catch-up (ratchet) | every block | **0.07** ↓ | ×U(1.03, 1.15) | up |
| A5 | reporting-calendar slippage of one day | block boundaries | 0.08 | ±1 day's count | either |
| A6 | Ituri suppression (38.5 % of the block) | +1, decaying | **0.45** ↓ | ×U(0.86, 1.00) on Ituri | down |
| A7 | Haut-Uélé suppression (6.2 % of the block) | +1, decaying | **0.35** ↓ | ×U(0.60, 1.00) on Haut-Uélé | down |
| A8 | control degradation → more reported cases later | +2…+4 | **0.30** ↑ | ×U(1.03, 1.20)^(0,1,1.5,1.9) | up |
| A9 | geographic frontier re-opening | +2…+4 | 0.20 | +U(5, 40) cases/week | up |

**A1 lowered, 0.35 → 0.30.** The *breadth* of unpaid-salary disputes is unchanged — INSP
records for 24 November strike movements at Tchomia (Ituri) and a providers' strike with
demotivated community relays in Sud-Ubangi; for 25–26 November the **destruction** of the
PK12 Isiro point of control (Viadana, Bas-Uélé) by striking motorcycle-taxi drivers; for
24 and 29 November the non-payment of North Kivu's mental-health and psychosocial actors;
and for 29 November delays in field providers' bonuses "signalled in several provinces".
But the **single largest stoppage has ended**: the unlimited strike of the Butembo, Katwa
and Musienene treatment and transit centres, running since 12 November in the province that
now prints 53 % of the block, was confirmed over with agents back at work at the
25 November press briefing (Radio Moto, 25 Nov).

**A4 lowered, 0.10 → 0.07.** §4.3 — the isolation pool collapsed by 40 % without producing a
confirmation surge.

**A6 lowered, 0.70 → 0.45.** Last round's 0.70 rested on a dated disruption *already
observed inside* that round's +1 block. It has closed: the WHO Director-General reported on
24 November that staff were safely evacuated from the hospital at Akwe after sheltering for
over three days. Ituri's own indicators then recovered (laboratories 15/15 on 28 November,
rings 75.9 % on 27 November, households 75.0 % / 92.9 % on 27–28 November). Not taken lower:
the Avakubi (Nia-Nia) and Iga Barrière (Nizi) points of control underwent a temporary
stoppage for insecurity on 27 November, Tchomia strike movements continue, and about
**4,000 people displaced by war from the Nizi health zone** arrived in Bunia on 28 November.

**A7 lowered, 0.50 → 0.35.** Last round's 0.50 was the announced Isiro treatment-centre
"grève sèche" from 21 November. **No source in the repository reports whether it began**,
and Haut-Uélé's block went *up* (27 → 30), so no acute stoppage is visible in the counts.
What *is* documented is chronic under-resourcing — 3 of 13 laboratories functional, no
nursery in the affected health zones on 16, 28 and 29 November, MSF saying on 30 November
that the province "is being overlooked" — and chronic suppression is already **inside LEVEL**
rather than a shock to it.

**A8 raised, 0.25 → 0.30.** §4.4, the best-measured deterioration of the round, plus MSF's
30 November verdict (response concentrated at the expense of other hotspots, North Kivu too
slow, facilities lacking supplies becoming transmission sites), WHO's 27 November count of
at least 94 verified attacks on health care, and Beni's 187 active cases against reception
capacity reported as insufficient. Held at 0.30 rather than higher because Ituri's own
control indicators recovered this week and North Kivu's safe-and-dignified-burial completion
was strong (52/77, 92/94, 89/122, 62/71, and 71 burials on 29 November).

**A9 held, 0.20, +U(5, 40)/week.** This week's frontier re-opening is already **inside** the
anchor block and therefore inside LEVEL: Tshopo went from 1 confirmed case to 10, with INSP
decontaminating the households of cases 110, 111, 113, 114 and 117 at Makiso and Kabondo and
the Central Mosque morgue. A9 carries *further* re-opening: Nord-Ubangi's 32 suspect beds
100 % occupied on 28 November with 19 samples from newly admitted suspects; Bafwasende
(Tshopo) suspended since end-October with a restart being prepared (Radio Okapi, 28 Nov);
Buta's 52 % sample non-conformity; and epiforecasts' 28-of-68 health zones at even odds or
better of reporting a case in the week to 1 December.

### 6.1 Why the known disruptions are in the tail and not in the central path

Every dated stoppage above is an event that has either **already happened and resolved**
(Akwe, the Butembo/Katwa strike) or is **chronic and therefore already inside the six blocks
the EWMA averages** (Haut-Uélé's laboratory deficit, Avakubi's closure, the unpaid-salary
disputes). A stoppage that was in force while the anchor week was being reported is already
priced into the 480 that week printed. Adding it again to the forecast would double-count
it. What the artefacts carry is the *variance* around that: the chance that a stoppage
deepens, lifts, or is given back as a catch-up. That is why A1/A6/A7 widen the **left** tail
and A3/A4/A8/A9 the **right**, and why re-centring (§7.4) prevents either from silently
moving the median.

---

## 7. The central path, with arithmetic

### 7.1 Structure

A single national component carries an instantaneous weekly rate λ and a log growth rate r
that damps geometrically, r ← r·φ per week (φ = 0.90). A block of *d* days contributes

&nbsp;&nbsp;&nbsp;&nbsp;`block = λ · (exp(r·d/7) − 1)/r · DOW(d)`

`HALFWEEK_CALIBRATION` converts the observed weekly **total** L into the instantaneous rate
at the end of that week, λ = L / ((1 − e^(−r))/r), so integrating the rate back over the
week reproduces L:

```
cal  = (1 − e^(−0.0006512)) / 0.0006512 = 0.999674
λ₀   = 467.3818 / 0.999674 = 467.533 /week
```

### 7.2 The day-of-week term — inert

Factors from a 35-day window (2026-10-26 … 2026-11-29), renormalised to mean exactly 1 over
the seven weekdays (Sunday first): **0.9199, 1.0364, 1.1310, 1.1257, 0.9865, 0.9593,
0.8412** (n = 5, 4, 4, 5, 5, 5, 5; underlying day-means 60.8, 68.5, 74.8, 74.4, 65.2, 63.4,
55.6 cases). Every block is a full Mon–Sun week, so the raw multiplier is
(0.9199+1.0364+1.1310+1.1257+0.9865+0.9593+0.8412)/7 = **1.000000** at all four horizons,
and `DOW_SHRINK` cannot change a multiplier that is already 1. The model prints
`dow raw / shrunk : [1.0, 1.0, 1.0, 1.0] [1.0, 1.0, 1.0, 1.0]` and the sensitivity run
confirms a 0.0 % move at +4.

### 7.3 The resulting path

| block | days | arithmetic | **central new cases** | weekly-equivalent |
|---|---|---|---|---|
| +1 | 7 | 467.533 × (e^(+0.0006512) − 1)/(+0.0006512) × 1.000 | **467.69** | 467.69 |
| +2 | 7 | λ and r advanced one block, integrated over 7 days | **467.98** | 467.98 |
| +3 | 7 | ″ | **468.24** | 468.24 |
| +4 | 7 | ″ | **468.47** | 468.47 |

Against the anchor week's 480, the central path is **−2.6 %, −2.5 %, −2.5 %, −2.4 %**: flat,
sitting where the EWMA and the laboratory route both put the level, with a negligible upward
drift that is the carried rate and nothing else.

**Why the published medians sit 0.8–2.5 % above this path.** Published medians are
472, 478, 478, 480 against a central path of 467.7, 468.0, 468.2, 468.5 — ratios
**1.009, 1.021, 1.021, 1.025** (`..._validate.json` recomputes these from the published CSV).
That gap is **entirely A2, A5 and A9**, the three mechanisms applied *after* the re-centring
step: A5 moves one reporting day of the anchor week into +1 on 8 % of paths, A2 adds an
occasional lump, and A9 adds 5–40 cases per block on 20 % of paths at +2…+4. The published
weekly path is therefore **472 → 478 → 478 → 480**, i.e. flat with a +1.7 % drift across the
window, ending exactly on the anchor week's printed value.

### 7.4 Re-centring: kept, and now with a direct argument from the record

`RECENTRE_TO_CENTRAL_PATH = True`. A3 and A4 are ratchets (a 7–10 % chance per block of a
permanent ×1.03…1.15 step with no way back), A8 and A9 are one-sided up, while the downward
artefacts A1, A6 and A7 are already inside LEVEL — which is an EWMA of blocks that were
themselves printed under strike and insecurity conditions. Re-centring corrects that double
count; the skew survives as a fatter right tail.

With it **off**, the sensitivity run gives a published median path that **rises**
454 → 485 → 502 → 508 for cases and 242 → 252 → 264 → 268 for deaths, a **12 %** climb
across the window. That is not evidence of growth — it
is the model's own one-sided mechanisms leaking into the median. And the record says
precisely not to let that happen: the recent **+4** medians are already running **10 % hot**
(mean log ratio −0.105 over six rounds, mean PIT 41.4), while the **+1** record over all 38
observations is unbiased (+0.0002, mean PIT 50.7). The horizon where the fan would drift up
most is the horizon where the published medians have been too high. Re-centring stays on.

---

## 8. Deaths

### 8.1 κ, decided by backtest

κ = confirmed deaths per confirmed case in the **same** Sunday-ending block. Ten estimators,
walk-forward, one block ahead, **15** scorable blocks (`..._kappacheck.py`):

| estimator | rms log error | mean abs log error | bias | value now |
|---|---|---|---|---|
| **mean2** | **0.0657** | 0.0515 | −0.0074 | **0.52360** |
| mean4 | 0.0671 | **0.0501** | −0.0071 | 0.52147 |
| ewma(0.35) | 0.0695 | 0.0528 | −0.0119 | 0.52030 |
| mean3 | 0.0696 | 0.0509 | −0.0058 | 0.52931 |
| mean6 | 0.0718 | 0.0563 | −0.0103 | 0.52552 |
| pooled6 | 0.0729 | 0.0574 | −0.0114 | 0.52592 |
| published_hedge | 0.0745 | 0.0559 | −0.0088 | 0.52320 |
| mean8 | 0.0781 | 0.0629 | −0.0159 | 0.51390 |
| all | 0.0786 | 0.0640 | −0.0416 | 0.51660 |
| last | 0.0879 | 0.0738 | −0.0064 | 0.52080 |

The **selection rule is unchanged** (lowest rms log error) and picks `mean2`:
(0.5264 + 0.5208)/2 = **0.52360**.

**Honesty about the margin.** `mean2` is a two-block mean and therefore the noisiest member
of the leading group, and `mean4` again wins on mean *absolute* log error (0.0501 against
0.0515). But the cost of the choice has collapsed: the top five estimators now span
**0.5203–0.5293 (1.7 %)**, against 3.3 % last round. The sensitivity run prices the six
alternatives tested (`mean4`, `mean3`, `all`, `last`, `ewma35`, `mean6`), which between them
span 0.5166–0.5293: cumulative deaths at +4 move **−0.2 % to +0.1 %** (7,051 to 7,074
against the published 7,064).

The weekly κ series over the last twelve Sunday blocks: 0.4965, 0.4674, 0.5013, 0.4600,
0.5032, 0.4547, 0.5610, 0.5064, 0.4978, 0.5407, 0.5264, **0.5208**. The anchor week's 0.5208
is unremarkable — it is the fourth highest of the twelve, 3 % above the twelve-block mean of
0.5030, and it sits **below both** of the preceding two blocks (0.5407, 0.5264). Unlike last round, κ is not drifting up.

### 8.2 The lag, derived from the community-death share

A community death confirmed by post-mortem swab is notified as a case and as a death on the
**same** day; only treatment-centre deaths lag. Weekly share, parsed from the INSP national
sentence:

| week ending | days | community | treatment centre | share |
|---|---|---|---|---|
| 2026-11-01 | 7 | 132 | 68 | 0.660 |
| 2026-11-08 | 6 | 119 | 71 | 0.626 |
| 2026-11-15 | 7 | 142 | 97 | 0.594 |
| 2026-11-22 | 7 | 158 | 83 | 0.656 |
| **2026-11-29** | **7** | **157** | **93** | **0.628** |

No trend — the share has oscillated in 0.59–0.66 for five weeks — so the effective lag is
stable. The weights are **derived** from it:

```
LAG_W_CURRENT = community_share + (1 − community_share) × SAME_BLOCK_CENTRE_FRACTION
              = 0.6280 + 0.3720 × 0.40 = 0.7768        LAG_W_PREV = 0.2232
```

`SAME_BLOCK_CENTRE_FRACTION = 0.40` is carried unchanged for the third round, so the weights
move with the data and not with a new judgement. The sensitivity run shows its extremes
(0.0 and 1.0) move cumulative deaths at +4 by **less than 0.05 %**.

The 62.8 % community share also carries the §5 argument: nearly two-thirds of confirmed
deaths are of people who never reached a treatment centre, which is why a therapeutic trial
reporting 21 % mortality among its participants cannot move the national κ inside four
weeks.

### 8.3 κ's dispersion, derived this round

Last two rounds typed `KAPPA_RW_SD = 0.050`. This round it is **derived**. Over the 21
Sunday blocks the sd of the one-block-ahead log **change** in κ is **0.08568**, and the sd of
the log **level** over the last eight blocks is **0.05879**. For an AR(1) in ln κ,
Var(change) = 2·Var(level)·(1 − ρ), so

```
0.08568² = 2 × 0.05879² × (1 − ρ)   →   1 − ρ = 1.062   →   ρ = −0.06
```

κ is essentially **white noise about a level**, with no persistence to carry. Treating the
whole churn as a random walk would give κ a four-block sd of 0.171, nearly three times its
observed level dispersion. The churn is therefore split evenly **in variance** between the
common level draw (which does not accumulate) and a per-block walk (which does):

```
KAPPA_RW_SD = 0.08568 / √2 = 0.06058
```

truncated with the level draw to (0.34, 0.70) — asserted in code to contain all 21 observed
blocks. The sensitivity run prices the two extremes: a **full** random walk at 0.0857 gives
a deaths log sd of 0.202 / 0.235 / 0.271 / 0.303, the walk **off** gives
0.183 / 0.204 / 0.233 / 0.260, and the published choice sits between them at
**0.192 / 0.221 / 0.253 / 0.284**. The middle is also the one that best matches the scored
record, in which deaths at +1 have an rms of 0.1249 against cases' 0.1008 — deaths genuinely
are the harder of the two metrics, and the published fan reflects that.

### 8.4 The central death path

`deaths_h = κ · (0.7768 · weekly_h + 0.2232 · weekly_{h−1}) · days_h/7`, with
weekly_{−1} = 480 (the anchor week):

| block | arithmetic | **central new deaths** |
|---|---|---|
| +1 | 0.52363 × (0.7768×467.69 + 0.2232×480.00) = 0.52363 × 470.44 | **246.33** |
| +2 | 0.52363 × (0.7768×467.98 + 0.2232×467.69) | **245.01** |
| +3 | 0.52363 × (0.7768×468.24 + 0.2232×467.98) | **245.15** |
| +4 | 0.52363 × (0.7768×468.47 + 0.2232×468.24) | **245.28** |

Published medians 249, 251, 253, 254 are 1.1–3.6 % above these (A2/A5/A9 plus the small
convexity of the κ walk; `kappa_mean_by_block` drifts 0.5256 → 0.5280 across the window
because the truncation is asymmetric about the base). Implied **cumulative** CFR moves
0.4918 → 0.4931 → 0.4944 → 0.4959 → **0.4974**, a drift of 0.56 points across the window,
consistent with κ = 0.5236 sitting above the cumulative ratio of 0.4918.

### 8.5 Assessed and **not** carried: a provincial case-mix term

North Kivu now prints 53 % of confirmations and Ituri 38.5 %, a reversal from four weeks
ago. If the two provinces had materially different death-per-case ratios, the national κ
would drift with the mix. The series does not support building that in: κ has sat in
0.455–0.561 across twelve weeks spanning the whole re-weighting from Ituri to North Kivu,
with no visible step, and §3 Q2 shows the provincial decomposition does not beat the
national series at predicting the national block in the first place. A provincial κ would
also need provincial deaths parsed to the same standard as provincial cases, which the INSP
sentence supplies only intermittently. Recorded as assessed and rejected, with the cost
bounded by §8.1's sensitivity range of ±0.2 %.

---

## 9. Dependence across horizons, and how the bands widen

All sixteen rows come from **one** simulation of 400,000 joint paths (seed 20261201). On
every path `cumulative_h = 12,366 (or 6,082) + Σ_{j≤h} new_j`; the CSV reports the marginal
quantiles of that single joint distribution. Quantiles do not add, which is why only at +1
does `cumulative = anchor + new` quantile by quantile — and the code **constructs** the +1
cumulative row as `anchor + the +1 new row`, so the identity is exact at all nineteen
levels. The cumulative rows are then forced to be ≥ anchor and non-decreasing across
horizons at every quantile (a no-op in practice; `..._validate.py` confirms it).

**Shared across horizons** (and so making the cumulative fan narrower than four independent
blocks would be): the national rate draw and its damping, the national level draw, the
persistent catch-ups A3/A4, the κ level and its walk, the A6/A7 suppression states, and the
single per-path draws of A8 and A9.
**Independent across horizons:** the per-block process noise and the per-block A1/A2/A5
draws.

### 9.1 The width targets are computed, not typed

```
target_h = sqrt( 0.50 × recent_h²  +  0.50 × all_h² ) ,  with a minimum step of 0.025
```

* `all_h` — rms log error of the published median over the **whole** record of this task:
  **0.1799 / 0.2568 / 0.2729 / 0.3187** (n = 38 / 36 / 34 / 32). It spans the July–September
  growth-and-transition regime as well as the plateau.
* `recent_h` — the same over the **last eight scored +1s and the last six rounds at +2…+4**,
  from `..._scoreprior.json`: **0.1135 / 0.0964 / 0.1221 / 0.1305** (n = 18 / 10 / 8 / 6),
  used **raw** (`WIDTH_DEBIAS_RECENT = False`, unchanged — there is no architecture change
  this round either, so the recent record's errors, bias included, are the right calibration
  input for the family that produced them).

| h | all record | recent (raw) | recent bias | n | **target** | achieved, cases | achieved, deaths |
|---|---|---|---|---|---|---|---|
| +1 | 0.1799 | 0.1135 | +0.039 | 18 | **0.1504** | 0.1610 | 0.1925 |
| +2 | 0.2568 | 0.0964 | −0.039 | 10 | **0.1940** | 0.1861 | 0.2214 |
| +3 | 0.2729 | 0.1221 | −0.049 | 8 | **0.2190** ← min step | 0.2161 | 0.2534 |
| +4 | 0.3187 | 0.1305 | −0.105 | 6 | **0.2440** ← min step | 0.2462 | 0.2838 |

The minimum step binds at +3 and +4 and is what stops a thin recent sample (n = 8 and n = 6,
and those the rounds whose 90 % intervals covered 100 % of outcomes) from **narrowing** the
fan with horizon, which no mechanism supports in a series whose direction is not identified
— and which this round is contested from the **up** side. Raising the step to 0.040 would
widen the +4 90 % interval for cases from 327–736 to 310–769; the published setting is the
conservative-by-not-moving choice and is priced in the sensitivity table.

Two scalars — one on the rate dispersion (which compounds with horizon) and one on the
per-block process noise (which does not) — are solved against the target vector by three
probe runs, because the marginal log-variance is very nearly additive in its sources.
Solution: **rate_scale 0.4280, noise_scale 1.1748**, i.e. an effective per-block noise of
0.085 × 1.175 = **0.0999 per week**. Combined with the derived level error of 0.0264 that
gives 0.1033, against the one-block-ahead rms of the best estimator in §3 of **0.1094** — a
close match, and the remainder of the achieved +1 log sd of 0.1610 is the rate draw and the
artefact stack.

**The fan is 3–8 % narrower than last round's** (0.161 / 0.186 / 0.216 / 0.246 against
0.170 / 0.203 / 0.235 / 0.267), from three causes, all data-driven and none a change of
rule: the +1 block is **7 days rather than 9**; the Sunday-cut six-block window is much
tighter, taking the derived level error from ±5.0 % to **±2.6 %** (§4.6); and the recent
scored record improved again (the last round scored rms 0.0283).

**Why the bands widen with horizon:** (i) the rate draw integrates over more weeks, (ii)
independent block noise accumulates, (iii) A8 adds a compounding right tail at +2…+4 and A9
an additive one, (iv) κ's walk adds to deaths. Deaths are uniformly **15–20 % wider** than
cases in log terms because they inherit the whole case distribution and add κ's level draw
and walk on top — which matches the scored record, where deaths at +1 have an rms of 0.1249
against cases' 0.1008.

---

## 10. The forecast

**New confirmed cases** (every block is 7 days)

| h | date | lo90 | lo70 | lo50 | lo30 | **median** | hi30 | hi50 | hi70 | hi90 |
|---|---|---|---|---|---|---|---|---|---|---|
| +1 | 2026-12-06 | 368 | 404 | 427 | 446 | **472** | 499 | 521 | 552 | 621 |
| +2 | 2026-12-13 | 358 | 398 | 424 | 446 | **478** | 512 | 540 | 579 | 661 |
| +3 | 2026-12-20 | 342 | 387 | 416 | 442 | **478** | 520 | 554 | 602 | 699 |
| +4 | 2026-12-27 | 327 | 375 | 408 | 437 | **480** | 528 | 569 | 625 | 736 |

**Cumulative confirmed cases** (anchor 12,366)

| h | date | lo90 | lo50 | **median** | hi50 | hi90 |
|---|---|---|---|---|---|---|
| +1 | 2026-12-06 | 12,734 | 12,793 | **12,838** | 12,887 | 12,987 |
| +2 | 2026-12-13 | 13,145 | 13,244 | **13,321** | 13,411 | 13,574 |
| +3 | 2026-12-20 | 13,536 | 13,686 | **13,808** | 13,950 | 14,191 |
| +4 | 2026-12-27 | 13,903 | 14,118 | **14,296** | 14,503 | 14,859 |

**New confirmed deaths**

| h | date | lo90 | lo70 | lo50 | lo30 | **median** | hi30 | hi50 | hi70 | hi90 |
|---|---|---|---|---|---|---|---|---|---|---|
| +1 | 2026-12-06 | 195 | 213 | 225 | 235 | **249** | 264 | 276 | 293 | 346 |
| +2 | 2026-12-13 | 185 | 207 | 222 | 234 | **251** | 271 | 287 | 311 | 374 |
| +3 | 2026-12-20 | 176 | 200 | 217 | 232 | **253** | 277 | 297 | 327 | 402 |
| +4 | 2026-12-27 | 166 | 194 | 213 | 229 | **254** | 282 | 306 | 342 | 425 |

**Cumulative confirmed deaths** (anchor 6,082)

| h | date | lo90 | lo50 | **median** | hi50 | hi90 |
|---|---|---|---|---|---|---|
| +1 | 2026-12-06 | 6,277 | 6,307 | **6,331** | 6,358 | 6,428 |
| +2 | 2026-12-13 | 6,480 | 6,538 | **6,586** | 6,644 | 6,800 |
| +3 | 2026-12-20 | 6,674 | 6,768 | **6,847** | 6,945 | 7,142 |
| +4 | 2026-12-27 | 6,859 | 6,995 | **7,111** | 7,253 | 7,505 |

The full nineteen-column ladder for all sixteen rows is in
`forecasts/numbers/2026-12-01_full.csv`.

**What this says in one line.** Reported confirmed cases run flat at about **470–480 a
week** through December, taking the cumulative count to roughly **14,300 (90 %:
13,900–14,900)** by 27 December, with deaths flat at about **250 a week** and a cumulative
**7,111 (90 %: 6,859–7,505)**. The 90 % band at +4 spans **327 to 736** cases in a week,
i.e. everything from a clear sustained decline to a renewed acceleration — because nothing
in the data identifies which.

---

## 11. Sensitivity — how far the answer moves under each alternative judgement

From `..._sensitivity.json`. **Central path**, measured as cumulative at +4 (published
14,238 cases / 7,064 deaths on the deterministic path):

| alternative judgement | cases | vs published | deaths | vs published |
|---|---|---|---|---|
| **published** | 14,238 | — | 7,064 | — |
| RATE_SHRINK = 0.00 (backtest optimum: no trend) | 14,234 | −0.0 % | 7,062 | −0.0 % |
| RATE_SHRINK = 0.45 | 14,246 | +0.1 % | 7,068 | +0.1 % |
| RATE_SHRINK = 1.00 (full extrapolation) | 14,261 | +0.2 % | 7,075 | +0.2 % |
| **LEVEL_BLOCKS = 1 (persistence: the anchor week's 480 alone)** | **14,289** | **+0.4 %** | **7,089** | **+0.4 %** |
| LEVEL_BLOCKS = 4 / 8 | 14,235 / 14,239 | −0.0 / +0.0 % | 7,062 / 7,064 | −0.0 / +0.0 % |
| LEVEL_LAMBDA = 0.35 / 0.65 | 14,233 / 14,250 | −0.0 / +0.1 % | 7,061 / 7,070 | −0.0 / +0.1 % |
| PHI = 1.00 / 0.75 | 14,239 / 14,238 | +0.0 / +0.0 % | 7,064 / 7,064 | +0.0 / +0.0 % |
| HALFWEEK_CALIBRATION = False | 14,238 | +0.0 % | 7,064 | +0.0 % |
| DOW_SHRINK = 1.0 (raw factors; inert) | 14,238 | +0.0 % | 7,064 | +0.0 % |
| κ = mean4 / mean3 / all / last / ewma35 / mean6 | 14,238 | 0.0 % | 7,060 / 7,074 / **7,051** / 7,058 / 7,058 / 7,067 | −0.2 % … +0.1 % |
| SAME_BLOCK_CENTRE_FRACTION = 0.0 / 1.0 | 14,238 | 0.0 % | 7,065 / 7,062 | +0.0 / −0.0 % |
| **ALL of the 2026-11-24 round's conventions together** | **14,238** | **0.0 %** | **7,074** | **+0.1 %** |

The central path is **extremely well identified this round**: the entire span of every
level, rate, damping, calibration and κ judgement moves cumulative cases at +4 by **at most
0.4 %** and deaths by at most 0.4 %. The uncertainty is not in these knobs.

**Spread** (new cases, 5th / 50th / 95th percentile, at +1 and at +4):

| alternative judgement | +1 | +4 | log sd |
|---|---|---|---|
| **published (50/50 variance blend)** | 369 / 472 / 620 | 326 / 480 / 738 | 0.161 / 0.186 / 0.217 / 0.248 |
| WIDTH_RECENT_WEIGHT = 0.00 (whole record only) | 348 / 473 / 655 | 284 / 481 / 827 | 0.193 / 0.231 / 0.279 / 0.326 |
| WIDTH_RECENT_WEIGHT = 1.00 (recent plateau only) | 391 / 470 / 574 | 369 / 479 / 685 | 0.124 / 0.144 / 0.167 / 0.188 |
| WIDTH_CALIBRATION = False (untuned priors) | 358 / 472 / 638 | 250 / 482 / 930 | 0.177 / 0.248 / 0.326 / 0.400 |
| **RECENTRE = False (let the artefact skew move the median)** | 355 / **454** / 598 | 345 / **508** / 780 | 0.161 / 0.185 / 0.217 / 0.248 |
| WIDTH_MIN_STEP = 0.040 | 372 / 471 / 613 | 310 / 480 / 769 | 0.155 / 0.191 / 0.234 / 0.276 |
| A8_P = 0.00 / 0.60 | 368 / 472 / 620 | 321 / 480 / 728 … 324 / 479 / 730 | ≈ unchanged |
| A9_P = 0.00 | 369 / 472 / 620 | 323 / **475** / 733 | ≈ unchanged |
| A1_P = 0.00 | 371 / 472 / 625 | 327 / 480 / 739 | ≈ unchanged |
| A6_P = 0.70, A7_P = 0.50 (last round's values) | 368 / 472 / 619 | 326 / 480 / 738 | ≈ unchanged |

**Where the uncertainty actually lives: the width blend.** Weighting the whole record alone
gives a +4 90 % interval of 284–827; weighting the recent plateau alone gives 369–685. The
published 50/50 blend gives **327–736**. That single choice is worth more than every other
judgement in the forecast combined, and it is made by rule, not by eye.

For deaths the κ-walk choice also matters: a full random walk at the observed churn gives
+4 of 160 / 254 / 433, the walk off gives 175 / 253 / 411, and the published derived value
gives **166 / 254 / 426**.

---

## 12. Where the data were too thin for a defensible forecast

* **Province-level forecasts.** Not published and not attempted. Haut-Uélé's weekly log
  change keeps its sign **0 of 4** times, Tshopo 1 of 4 and "Other" 0 of 4; Tshopo swung
  10 → 1 → 10 in three weeks. The provincial decomposition does not beat the national series
  even at one block ahead (§3 Q2, n = 3 and reported as thin). Provincial shares are used
  only to target A6 and A7.
* **Mobility data.** `data/raw/bdbv2026_mobility_data/` was read along with its description.
  Every dataset in it is **static or ends long before the forecast window**: the OSRM
  travel-time matrix is a single March 2026 routing run; the cross-border passenger file is
  a static mean from an 18 May 2026 report; the IOM DTM displacement matrices end
  2025-12-22; the Flowminder relocation matrices cover March–April 2026; the short-trip
  snapshots end 2026-06-08. Nothing in the mirror post-dates June 2026, so none of it can
  inform a four-week-ahead forecast of reported counts in December. **Read, not used.**
* **A reported-vs-true-burden multiplier.** Out of scope for this task by construction (it
  forecasts *reported* counts) and not identified by the series. epiforecasts puts cumulative
  infections at roughly 1.4–3.0× laboratory-confirmed cases, and Africa CDC has been quoted
  at 30–40 % detection; these are recorded as context and **used nowhere**.
* **The effect of the trials opening inside the window.** Enrolment counts are public;
  the fraction of national confirmed deaths occurring among enrolled patients is not, and
  cannot be recovered from the series. §5 bounds the effect from the other side — 62.8 % of
  confirmed deaths are community deaths — and carries κ from the data.
* **Haut-Uélé's health-worker infection count.** Published inconsistently (53 / 60 / 53) and
  excluded from every calculation.
* **Whether the announced Isiro strike began.** No source in the repository says. A7 carries
  the uncertainty rather than resolving it.
* **Laboratory coverage before 2026-10-19.** The INSP narrative does not supply national
  denominators in a parseable form earlier than that, so the like-for-like test of §4.1 can
  reach back only two weeks. It is a two-point comparison and is reported as one.

---

## 13. Self-check

Run by `..._validate.py`, which re-derives the anchor from the raw CSV without reference to
the runtime contract and re-reads the published file:

* anchor re-derived independently: **2026-11-29, 12,366 cases / 6,082 deaths** ✓
* header matches the specified 19-column format exactly ✓
* **16 rows**, one per metric × type × horizon, no duplicates, `country = DRC` ✓
* horizon dates are the first four Sundays strictly after 2026-12-01, with
  `days_from_anchor` = 7 / 14 / 21 / 28, each consistent with the dates ✓
* `new` covers **7 days at +1** (the anchor is a Sunday, so there is no bridging interval)
  and 7 days at +2…+4 ✓
* all values non-negative integers; all nineteen quantiles ascending in every row ✓
* `+1 cumulative = anchor + +1 new` at **every one of the nineteen quantile levels**, for
  cases and for deaths ✓
* cumulative quantiles ≥ anchor and non-decreasing across horizons at every level ✓
* every current-outbreak figure traces to `data/processed/DRC_numerical_data_daily.csv` or
  to an in-repo summary parsed from it; every web input carries a URL and a date in §0.2–0.3
  and enters **no** model quantity ✓
* every published value is produced by `..._model.py` from named constants; no forecast value
  is typed into any script ✓

Implied readings, recomputed from the published CSV by the validator: median weekly new
cases **472 / 478 / 478 / 480**; median weekly new deaths **249 / 251 / 253 / 254**;
published median ÷ central path **1.009 / 1.021 / 1.021 / 1.025** for cases and
**1.011 / 1.024 / 1.032 / 1.036** for deaths; implied cumulative CFR
**0.4931 / 0.4944 / 0.4959 / 0.4974** against the anchor's 0.4918; 90 % interval half-widths
in log terms **0.262 / 0.307 / 0.357 / 0.406** for cases and
**0.287 / 0.352 / 0.413 / 0.470** for deaths.
