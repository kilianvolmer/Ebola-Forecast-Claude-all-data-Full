# Four-week-ahead reported-numbers forecast — 2026 Bundibugyo virus disease outbreak, DR Congo

**forecast_date** 2026-12-08 · **information cutoff** 2026-12-08T01:00Z · **country** DRC
**anchor** 2026-12-05 (a **Saturday**) — **12,758** cumulative confirmed cases,
**6,332** cumulative confirmed deaths
**output** `forecasts/numbers/2026-12-08_full.csv` (16 rows)

| horizon | date | weekday | days from anchor | block |
|---|---|---|---|---|
| +1 | 2026-12-13 | Sunday | **8** | **8 days**, Sun 6 Dec – Sun 13 Dec |
| +2 | 2026-12-20 | Sunday | 15 | 7 days, Mon 14 Dec – Sun 20 Dec |
| +3 | 2026-12-27 | Sunday | 22 | 7 days, Mon 21 Dec – Sun 27 Dec |
| +4 | 2027-01-03 | Sunday | 29 | 7 days, Mon 28 Dec – Sun 3 Jan |

This forecast is about **reported confirmed counts only**. It is not a statement about true
incidence, about under-ascertainment, about spread to new provinces or countries, or about
whether the epidemic curve has turned.

**The headline of this round.** The case series printed **440** in the anchor week against
497 the week before — a 12.2 % step down — and the deaths series printed **276**, its
highest weekly total since early September. Both moves are real and both are mean-reverting
on this series' own history, so the central path is **flat on cases at about 456/week** and
**flat-to-slightly-up on deaths at about 254–266/week**, with the implied death-to-case
ratio κ raised 7 % to 0.5611. Two independent routes agree on the case level to within
0.5 %: the EWMA of the case blocks gives **456.6**, and a laboratory route built from the
published positivity and the recovered testing denominator gives **454.6** — and that
second route is what says the fall from 497 to 440 is **not** a testing-contraction
artefact (throughput fell only 2.5 % on the same five weekdays while positivity fell 6.2 %).

---

## 0. Sources

### 0.1 In repository — the only source of current-outbreak counts

| file | what is taken from it |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | **every** case and death figure in this forecast: the anchor, the Saturday-ending weekly blocks, the daily increments, the day-of-week table, the suspected-in-isolation pool. |
| `data/processed/DRC_numerical_data_daily_metadata.json` | column definitions. |
| `data/spread-summaries/spread_summary.json` | the INSP national SitRep sentence for each reporting day, carrying the **provincial split** of that day's new confirmations and the **community-death / treatment-centre-death split**. Parsed day by day and validated against the CSV. |
| `data/context-summaries/context_summary.json` | the **national laboratory positivity** (and, to 30 November, the denominator), laboratory functionality, sampling and burial failures, the security / strike / supply / surveillance narrative. |
| `data/npi-summaries/npi_summary.json` | the **national contact-follow-up rate** and contacts under follow-up per day, by province. |
| `data/pharma-summaries/pharma_summary.json` | the vaccination and trial narrative (population-level coverage statements only; §5). |
| `data/web_research/{effectiveness,other_findings,flexible,acceptance}_summary.json` | screened external material, newest entries **accessed 2026-12-08**, inside the cutoff. Used for qualitative context and artefact sizing. **No number from it enters the model's level, rate or κ.** |
| `data/raw/bdbv2026_mobility_data/`, `data/processed/README_bdbv2026_mobility_data.md` | read; **not used** — see §12. |
| `data/processed/uganda/` | read; the Uganda series ends 2026-07-28 at 20 confirmed cases and that outbreak was declared over on 2026-08-26. DRC-only forecast; not used. |
| `forecasts/numbers/*_full*.csv`, `reasoning/2026-12-01_numbers-forecast-full.md` | the previous rounds, scored in §2. Treated as a prior, not copied. |

No `prior_forecasts/` mount exists in this repository; the previous round is read from
`forecasts/numbers/2026-12-01_full.csv` in-repo, as the runtime contract directs.

### 0.2 Web — context and cross-check only; no model input

* **epiforecasts `BVDOutbreakSize`**, development build,
  <https://epiforecasts.io/BVDOutbreakSize/dev/estimates/summary>, **data cut-off
  4 December 2026, page last updated 8 December 2026**, *fetched 2026-12-08*. The only
  live public model of this outbreak, and the only external source in this round that is
  more recent than the previous one. Latest reproduction number **0.98–1.12** (30 % CrI),
  0.90–1.23 (60 %), 0.77–1.48 (90 %); latest growth rate **−0.002 to +0.009 per day**
  (30 %), −0.008 to +0.016 (60 %), **−0.019 to +0.031** (90 %). It publishes **no national
  weekly case or death forecast** — only a health-zone forecast for the week to
  11 December. Cross-check only; see §4.5.
  The *stable* build (<https://epiforecasts.io/BVDOutbreakSize/stable/estimates/summary>,
  data to 24 November, page updated 27 November, *fetched 2026-12-08*) is unchanged from
  last round: R 0.92–1.05 (30 %), growth −0.006 to +0.003/day.
* **US CDC Center for Forecasting and Outbreak Analytics**, *Scenario assessment: 2026
  Ebola disease outbreak caused by Bundibugyo virus in the DRC*,
  <https://www.cdc.gov/cfa-qualitative-assessments/php/data-research/eboladrc2026-scenarioassessment.html>,
  **assessment date 2 November 2026** (indicators as of 30 October), *fetched 2026-12-08* —
  **still not updated**, now five weeks old. Scenario C most likely at moderate confidence;
  reported case growth "may have stabilized", with the caveat that this may reflect
  reporting lags. A preparedness scenario set, not a forecast; **no number taken from it.**
  Its cumulative figures (10,498 cases / 5,107 deaths as of 31 October) differ slightly
  from the in-repo series (10,467 / 5,103); recorded in §4.6.
* Two bounded searches (`WebSearch`, 2026-12-08) for (a) a published **national weekly**
  case or death forecast for this outbreak and (b) any announced change to INSP's
  reporting rhythm over the end-of-year holidays returned **nothing on either**. As in
  every previous round, **no external forecast of DRC reported weekly counts exists to
  compare against**, and nothing says whether INSP will publish normally over Christmas
  and New Year.

*Methods* cited for the model family (methods only; no outbreak number taken from them):
Chowell, Tariq & Hyman, *BMC Medicine* 2019;17:164 (sub-epidemic wave framework);
Roosa et al., *J R Soc Interface* 2020;17:20200447 (damped growth rates for short-term DRC
Ebola forecasts); Worden et al., *PLoS NTD* 2019;13(8):e0007512 (Monte-Carlo percentile
intervals).

### 0.3 In-repo screened research used for qualitative context and artefact sizing

All of the following reach this forecast **through** `data/web_research/`; URLs and dates
are those recorded in the repository's own `source_history` fields, all **accessed
2026-12-08**.

| date | source | what is used |
|---|---|---|
| 7 Dec 2026 | Radio Okapi, relaying the WHO Director-General's post on WHO DRC's X account of 6 Dec | In the preceding week WHO **evacuated or repositioned 31 staff isolated in seven health zones in Ituri**, with further evacuations at **Wamba (Haut-Uélé)** and Uvira (South Kivu); recent clashes forced **74,000 people to flee in North Kivu and 40,000 in Ituri**; frontline teams are limiting their movements. → **A6 up, A7 up, A8 up.** |
| 7 Dec 2026 | Actualite.cd (Clément Muamba); Bloomberg via The Spokesman-Review, <https://www.spokesman.com/stories/2026/dec/07/ebola-deaths-reach-three-month-high-as-violence-th/>; ABC News, <https://abcnews.com/Health/drc-ebola-outbreak-risk-becoming-impossible-chief-warns/story?id=138719658>; <https://x.com/DrTedros/status/2129501070065828112> (6 Dec) | **Two drivers** working for a company contracted by WHO to transport Ebola response supplies **killed in an armed attack on the night of 5–6 December**. → **A1 up.** |
| 7 Dec 2026 | Bloomberg via The Spokesman-Review (Jason Gale) | On Bloomberg's own analysis of Congolese situation reports, **280 confirmed deaths in the seven days through 3 December**, the highest weekly toll since early September. **Reconciles exactly with the in-repo series** (6,258 − 5,978 = 280). → §8.1. |
| 7 Dec 2026 | Radio Okapi and ABC News, relaying the health ministry's post on X | **Four provinces** (South Kivu, Sud-Ubangi, Bas-Uélé, Nord-Ubangi) **past 42 days without a case**, together 28 cases / 7 deaths (~0.2 % of the national total); **Ituri and North Kivu 94.1 %** of cases in the last 21 days; of 69 health zones ever affected, **46 still reporting, 17 past 42 days, 6 at 21–42 days**. → **A9 down.** |
| 6 Dec 2026 | KT Press, <https://www.ktpress.rw/2026/12/dr-congo-has-traced-only-27-of-750000-suspected-ebola-contacts/>, relaying Africa CDC (Dr Wessam Mankoula) at a briefing of 3 December | About **200,000 contacts identified against ~750,000 expected (27 %)**, and **only 11 % of newly detected cases came from people already on contact lists**. → **A8.** |
| 4 Dec 2026 | ACP, <https://acp.cd/science-sante-environnement/ebola-en-rdc-linsecurite-freine-la-riposte-24-membres-dafrica-cdc-evacues/> | **24 Africa CDC members evacuated.** → **A1/A6.** |
| 30 Nov 2026 | medRxiv preprint (Tamuzi & Luyindula), <https://doi.org/10.64898/2026.11.27.26369138>, data to 17 November | Gravity-kernel metapopulation analysis: latest Cori Rt **1.06 (95 % CrI 0.97–1.15)** with incidence described as **plateaued at roughly 440–510 cases per week**; geographic expansion slowing. An independent published statement of the plateau level, and of the frontier closing. → §4.5, **A9.** |
| 8 Dec 2026 | Actualite.cd, <https://actualite.cd/2026/12/08/rdc-ebola-les-rumeurs-reculent-mais-les-resistances-communautaires-persistent-apres-six> | Risk-communication coverage grown from 3 to **31 health zones (~56 % of target)**; rumour share of community feedback roughly **halved (70 % → 35–40 %)**; contact follow-up still short of the 95 % target. → §5, §6 (A8, both sides). |
| 7–8 Dec 2026 | Premium Times, <https://www.premiumtimesng.com/health/health-news/930674-nigeria-declares-end-of-ebola-outbreak.html>; Arab News (AFP) | **Nigeria declared Ebola-free** on 7 December. No effect on DRC counts; recorded so the spillover context is not confused with the DRC series. |
| 5 Dec 2026 | Radio Okapi, <https://www.radiookapi.net/2026/12/05/actualite/sante/beni-huit-nouveaux-patients-gueris-debola-oicha-le-bilan-passe-58>; MediaCongo (4 Dec) | Discharge cohorts at Oicha (North Kivu) and Biakato (Ituri); Oicha health zone given as 200 confirmed cases including 86 deaths. Context only. |

**Deliberately not used.** The repository's screened research also contains
laboratory-assay, genomic-sequencing, animal-challenge and vaccine/therapeutic-construct
material (for example a bioRxiv ferret-challenge preprint of 30 November). That is
operational biological-methods content, outside this task's safety boundary; it was not
opened for content, not summarised and not used. Nothing in this forecast depends on it.
Where a source mixes safe population-level findings with such content (for example the
laboratory narrative), only the high-level counts of **samples analysed** and
**positivity** are taken.

### 0.4 Scripts (all under `reasoning/code/`, all run with `/usr/bin/python3 -I`)

| script | role | output |
|---|---|---|
| `2026-12-08_numbers-forecast-full_fit.py` | frame: anchor, horizons, **Saturday-ending** weekly blocks, paces, log-linear fits, day-of-week table, provincial daily/weekly splits, laboratory denominators (checked day by day against the CSV), isolation pool, contact follow-up, and a generic score of every past round | `..._frame.json` |
| `2026-12-08_numbers-forecast-full_ratecheck.py` | walk-forward backtest of 20 one-block and 16 multi-horizon rate estimators on the Saturday cut; provincial-vs-national test; lag-1 autocorrelation | `..._ratecheck.json` |
| `2026-12-08_numbers-forecast-full_kappacheck.py` | walk-forward backtest of ten κ estimators; community-death share by week | `..._kappacheck.json` |
| `2026-12-08_numbers-forecast-full_scoreprior.py` | day-of-week-aware re-scoring of every past round, **split by metric** this round | `..._scoreprior.json` |
| `2026-12-08_numbers-forecast-full_deathcheck.py` | **new this round**: the deaths side checked three ways — mean reversion, κ-route vs direct-deaths-EWMA, and a deaths-only projector backtest | `..._deathcheck.json` |
| `2026-12-08_numbers-forecast-full_evidence.py` | **rebuilt this round**: the laboratory route, with the testing denominator *recovered* from the published positivity because INSP stopped printing it on 1 December | `..._evidence.json` |
| `2026-12-08_numbers-forecast-full_model.py` | the model: central path, 400,000 joint paths, quantiles, **the published CSV** | `forecasts/numbers/2026-12-08_full.csv`, `..._sim.json` |
| `2026-12-08_numbers-forecast-full_sensitivity.py` | re-runs the central path and the simulation under 22 + 23 alternative judgements | `..._sensitivity.json` |
| `2026-12-08_numbers-forecast-full_validate.py` | the self-check in §13, re-derived from the raw CSV | `..._validate.json` |

---

## 1. Anchor and horizons — and the partial-week problem, handled explicitly

**The series stops three days before the forecast date.** The last row of
`data/processed/DRC_numerical_data_daily.csv` is **2026-12-05**, while `forecast_date` is
2026-12-08. The agent contract fixes the anchor as *"the latest date on or before the
cutoff on which the DRC series reports either cumulative confirmed cases or deaths"*, so:

```
ANCHOR_DATE = 2026-12-05  (Saturday)
anchor cases  = 12,758     <- row "DRC,2026-12-05,12758,6332,3596,,,1019,"
anchor deaths =  6,332     <- same row
cumulative CFR = 6,332 / 12,758 = 0.4963
```

Both figures trace to a single row of the in-repo CSV, and `..._validate.py` re-derives
them from that file independently of the model.

**This is the ordinary state of this task, not an anomaly.** Across the twenty previous
rounds the gap between the forecast date and the last reported day has been 2–4 days and
`days_from_anchor` at +1 has been 7, 8 or 9 on fourteen of them. What is different is only
that the anchor lands on a **Saturday**, so:

* the anchor-aligned weekly blocks are cut **Saturday-ending** (the previous round cut them
  Sunday-ending, the one before Friday-ending). 28 consecutive complete Saturday blocks are
  available, ending 2026-05-30 … 2026-12-05; the first missing Saturday boundary going back
  is 2026-05-16, which truncates the history before 2026-05-23. None of the other ten
  calendar holes in the series falls on a Saturday, so no block in the usable history is
  broken;
* the **+1 block is eight days**, Sun 6 Dec – Sun 13 Dec inclusive, with
  `days_from_anchor = 8`. The first two of those days (6 and 7 December) have *already
  happened* at the issue time but are not in the repository, so +1 is a two-day nowcast
  bolted onto a six-day forecast;
* because that block runs Sunday-to-Sunday it contains **two Sundays**, so the day-of-week
  multiplier is no longer identically 1 (§7.2). Blocks +2…+4 are full Mon–Sun calendar
  weeks and their multiplier is exactly 1.

**A note on the frame supplied to this run.** The run was framed with
`anchor_date = 2026-12-06` and `days_from_anchor = 7, 14, 21, 28`. There is **no 2026-12-06
row in the series**, so an anchor on that date would have no traceable value and would
violate the data-discipline rule that every current-outbreak figure traces to an in-repo
file. The anchor is therefore 2026-12-05 with `days_from_anchor = 8, 15, 22, 29`, which is
the contract's own definition and the convention of all twenty previous rounds. The horizon
dates are unchanged: 2026-12-13, 2026-12-20, 2026-12-27 and 2027-01-03, the first four
Sundays strictly after 2026-12-08.

**Calendar gaps in the last ten weeks:** 2026-10-07, 2026-10-08, 2026-11-02. None is a
Saturday.

**The window crosses the year end** — Christmas Day (Fri 25 Dec) sits inside +3 and New
Year's Day (Fri 1 Jan) inside +4. That is new to this task and is handled as a named
artefact, A10 (§6).

---

## 2. Scoring the previous round, and what changed as a result

### 2.1 The 2026-12-01 round against what has since been observed

That round anchored on 2026-11-29 (12,366 / 6,082) and forecast the 7-day block to
2026-12-06. Six of those seven days are now observed (30 Nov – 5 Dec); the seventh
(6 December) is not, so `..._scoreprior.py` completes the block with day-of-week weights:

| metric | observed, 30 Nov – 5 Dec | day-of-week-completed block | published median | log ratio | PIT |
|---|---|---|---|---|---|
| cases | 12,758 − 12,366 = **392** | **451.9** | 472 | −0.0435 | **38.7** |
| deaths | 6,332 − 6,082 = **250** | **288.2** | 249 | +0.1459 | **82.6** |

**Cases came in low, deaths came in high, and both by more than the round's own
uncertainty would suggest at the middle of the fan.** That is the single most informative
fact available this round, and it points in a specific direction: the *ratio* of deaths to
cases was the thing the previous model got wrong, not the overall scale.

### 2.2 The whole record, by horizon and by metric

From `..._frame.json` (all rounds) and `..._scoreprior.json` (recent rounds, day-of-week
completed). All figures are rms log error of the published median for `new`:

| horizon | all rounds, cases | all rounds, deaths | recent, cases | recent, deaths | n (all / recent) |
|---|---|---|---|---|---|
| +1 | 0.1716 | 0.1827 | **0.0743** | **0.1280** | 20 / 8 |
| +2 | 0.2418 | 0.2612 | 0.0899 | 0.1238 | 19 / 5 |
| +3 | 0.2510 | 0.2814 | 0.1255 | 0.1408 | 18 / 4 |
| +4 | 0.2900 | 0.3352 | 0.1286 | 0.2063 | 17 / 3 |

Coverage over the whole record: 50 % intervals 64 %, 90 % intervals 96 % (n = 148).
Mean PIT at +1 over all 40 observations: 51.2 — unbiased. The bias at the long horizons is
negative (+4 mean log ratio −0.047 cases, −0.052 deaths), i.e. **the published +4 medians
have run about 5 % hot**.

**Deaths are the harder metric at every horizon, in both records, by 6–72 %.** The previous
six rounds pooled the two metrics into one width target. That is the thing this round
changes (§9).

### 2.3 What changed as a result

1. **κ raised 7.2 %**, 0.5236 → 0.5611, by the standing walk-forward rule applied to the
   re-cut series (§8.1). The previous round's deaths miss was a κ miss.
2. **Width targets split by metric** (§9), narrowing the case fan by about 12 % at +1 and
   widening the deaths fan by about 5 %, both towards what the record actually shows.
3. **A new deaths cross-check script** (`..._deathcheck.py`), so the raised κ is checked
   against a route that does not use κ at all (§8.2).
4. Everything else is the standing architecture, re-fitted. No rule was changed to chase
   the miss.

---

## 3. The trend: the backtest, re-run on the Saturday cut

`..._ratecheck.py` re-runs the whole walk-forward exercise from scratch on the
**Saturday-ending** series — 28 blocks, 20 scored one-block predictions and **74** scored
multi-horizon predictions, every estimator fitted only on blocks strictly before the one it
predicts.

**Q1 — how much trend should be extrapolated? rms log error, pooled over h = 1…4 (n = 74):**

| estimator | h=1 | h=2 | h=3 | h=4 | **pooled** |
|---|---|---|---|---|---|
| **EWMA(λ=0.50) over 6 blocks, r = 0.15 × slope₄** | **0.2132** | **0.1465** | **0.1478** | 0.1968 | **0.1789** |
| EWMA(λ=0.50), r = 0 | 0.2169 | 0.1527 | 0.1592 | **0.1966** | 0.1837 |
| mean of last 2, r = 0 | 0.2176 | 0.1480 | 0.1556 | 0.2037 | 0.1840 |
| EWMA(λ=0.50), r = 0.30 × slope₄ | 0.2107 | 0.1473 | 0.1529 | 0.2194 | 0.1852 |
| EWMA(λ=0.50), r = 0.30 × slope₆ | 0.2118 | 0.1537 | 0.1607 | 0.2082 | 0.1856 |
| mean of last 3, r = 0 | 0.2215 | 0.1549 | 0.1752 | 0.2089 | 0.1921 |
| persistence (last block), r = 0 | 0.2188 | 0.1829 | 0.1612 | 0.2043 | 0.1935 |
| EWMA(λ=0.50), r = 0.45 × slope₄ | 0.2094 | 0.1551 | 0.1730 | 0.2587 | 0.2017 |
| persistence, r = 1.00 × slope₄ | 0.2547 | 0.3138 | 0.3955 | 0.5494 | 0.3876 |

**This is the first round in which a non-zero shrink wins the pooled test.** `0.15 × slope₄`
beats `r = 0` at h = 1, 2 and 3 and ties at h = 4. The margin is 2.6 % over 74 predictions
and is honestly inside the noise, which is why `RATE_SHRINK` is **kept at 0.15 and not
raised**: beyond 0.15 the error rises monotonically again (0.30 → 0.1852, 0.45 → 0.2017,
full → 0.3876, i.e. **2.2× worse pooled**).

The pooled errors are larger than last round's (0.179 against 0.136) for a mechanical
reason: the Saturday cut reaches back to 2026-05-30 and so includes the May–July growth
phase, where any flat estimator is badly wrong. Over the **last eight** scored blocks only,
the errors collapse to 0.059–0.081 and the ranking changes — a six-block **mean** wins
(0.0591), ahead of the damped EWMA (0.0703) and persistence (0.0806). That alternative is
priced in §11 (`LEVEL_BLOCKS = 8` and `LEVEL_LAMBDA = 0.35` both move cumulative cases at
+4 by ≤ 0.1 %).

**The mechanism, in one number:** the **lag-1 autocorrelation of the national weekly log
change is −0.2368** over 27 changes. A step down anti-predicts another step down. This is
the single most important fact for a round whose anchor week printed 440 against 497 (log
change −0.1218): the series' own history says **do not carry that step forward**. The same
statistic for deaths is **−0.1414** (§8.2), so the 276 print does not predict another rise
either.

**Q2 — does the provincial decomposition earn its place?** Predicting each of the last three
national blocks from the blocks before it: provincial-sum rms **0.0925**, national damped
**0.0889**, national persistence **0.0960**. Three points is thin and is reported as thin,
but there is again no evidence the decomposition helps. Sign stability of the weekly log
change over the last four changes: Ituri 0 of 4, North Kivu 2 of 4, Haut-Uélé 1 of 4,
Tshopo 0 of 4, national 0 of 4. **The provincial shares are therefore used only to target
province-specific reporting artefacts (A6, A7), never to project.**

**Conclusion carried into the model.** `RATE_SHRINK = 0.15`, unchanged for the fifth round.

---

## 4. The level, and what the evidence says about direction

### 4.1 The seven national rate estimators

| estimator | slope / week |
|---|---|
| 3-block log-linear | −0.00565 |
| 4-block log-linear | +0.00034 |
| 6-block log-linear | −0.01187 |
| 8-block log-linear | −0.01245 |
| 14-day pace (937 vs 901) | **+0.01959** |
| 21-day pace (1,382 vs 1,412) | −0.00716 |
| 28-day pace (1,838 vs 1,942) | −0.01376 |
| **mean r̂** | **−0.00442** |
| **× RATE_SHRINK 0.15 → carried rate** | **−0.00066 /week** |

**Six of the seven sit between −1.4 % and +0.1 % per week.** The single positive outlier is
the 14-day pace, which is driven entirely by the 497 block sitting in its numerator window.
The carried rate of −0.066 %/week is, in honesty, a tilt inside the noise — as it has been
in every round since mid-October.

### 4.2 The laboratory route — rebuilt, and it lands on the same number

From **1 December 2026** INSP stopped publishing the national sample denominator in the
form the previous rounds parsed, and published instead a run of dated positivity
percentages in a single sentence (`data/context-summaries/context_summary.json`):

> "national positivity among the samples analysed by the laboratories that transmitted
> their data was 10.7 % on 1 December 2026, 11.6 % on 2 December, 13.6 % on 3 December,
> 8.1 % on 4 December and 20.3 % on 5 December, when Ituri alone returned 26.9 % positivity
> on 108 new samples"

`..._evidence.py` **recovers** the denominator. On every day the previous rounds could
check, the parsed national laboratory **positives equalled that day's CSV increment of
cumulative confirmed cases exactly** (25 of 25 in the anchor window of the 2026-12-01
round; **22 of the 25** days in the last six weeks here. Of the three exceptions, one
(2026-11-03) has no single-day CSV increment at all because of the 2 November calendar
hole, and the other two are off by 3 (2026-10-28) and 1 (2026-11-06). Treating the CSV daily increment as the day's positives gives

&nbsp;&nbsp;&nbsp;&nbsp;`implied samples analysed = CSV daily increment ÷ published positivity`

which uses the *positivity*, not the case count, to say whether a change in confirmations
came from testing **more** or from a higher **share** of tests returning positive.

The comparison is **like for like**: 1–5 December are Tue–Sat, and so are 24–28 November.

| | Tue–Sat 24–28 Nov | Tue–Sat 1–5 Dec | ratio |
|---|---|---|---|
| samples analysed / day | 549.0 (published) | **535.3** (implied) | **×0.9751, −2.5 %** |
| positivity | 13.22 % | **12.40 %** | ×0.9380, −6.2 % |
| positives / day | 72.6 | 66.4 | ×0.9146, −8.5 % |

**The reading.** The fall in confirmations is **not** a testing-contraction artefact:
throughput barely moved. It is a genuine fall in the share of tests returning positive. Two
caveats, both recorded: the 5 December day is odd (positivity 20.3 % on an implied 443
samples, the lowest throughput and the highest positivity of the week, with Ituri alone at
26.9 % on 108 new samples), and INSP's own phrase is "the laboratories *that transmitted
their data*", so the denominator is a reporting subset, not the country.

Carrying the like-for-like ratio onto the previous week's full total:

```
implied weekly level = 497 × 0.9146 = 454.6 cases/week
```

against the EWMA's **456.6** from the case series alone — a gap of **0.5 %**. Two
independent routes, one number, for the second round running.

### 4.3 The level estimator, with arithmetic

`LEVEL_BLOCKS = 6`, `LEVEL_LAMBDA = 0.50`. The six Saturday-ending blocks and the EWMA
weights (newest first, 0.5079, 0.2540, 0.1270, 0.0635, 0.0317, 0.0159):

```
2026-10-31  503   2026-11-07  453   2026-11-14  456
2026-11-21  445   2026-11-28  497   2026-12-05  440   (the anchor week)

older blocks detrended FORWARD at the carried rate (-0.0006634/week), j = blocks back:
 j=0  ln 440 = 6.086775  +0.000000 = 6.086775  x 0.5079365 = 3.0916951
 j=1  ln 497 = 6.208590  -0.000663 = 6.207927  x 0.2539683 = 1.5766163
 j=2  ln 445 = 6.098074  -0.001327 = 6.096748  x 0.1269841 = 0.7741902
 j=3  ln 456 = 6.122493  -0.001990 = 6.120503  x 0.0634921 = 0.3886033
 j=4  ln 453 = 6.115892  -0.002653 = 6.113239  x 0.0317460 = 0.1940711
 j=5  ln 503 = 6.220590  -0.003317 = 6.217273  x 0.0158730 = 0.0986869
                                        total  = 6.1238628   ->  exp = 456.63
```

**LEVEL = 456.63 cases/week**, which is **103.8 %** of the anchor week's 440 and sits inside
the cluster of national level estimators: anchor week 440.0, 14-day pace 468.5, 21-day pace
460.7, 28-day pace 459.5, 3-block log-linear 457.4, 4-block 459.2, 6-block 451.4, 8-block
451.7, 10-block 461.3. It is also within 0.5 % of the laboratory route's 454.6, and inside
the 440–510 plateau range an independent medRxiv analysis reports for the same series
(§0.3).

`SIGMA_LEVEL` is **derived, not chosen**: the residual sd of ln(block) about the EWMA level
is **0.05574**, the EWMA's effective sample size is 1/Σw² = **2.908**, so the level's
standard error is 0.05574/√2.908 = **0.03269**. The level is known to about **±3.3 %**,
against ±2.6 % last round — wider because the six-block window (440–503) is less tight than
the Sunday cut's was.

### 4.4 The provincial picture — the epicentre has consolidated

Parsed from the INSP national SitRep sentence, validated against the CSV (7 of 7 days
parsed for each of the last four blocks):

| block ending | Ituri | North Kivu | Haut-Uélé | Tshopo | Other | national |
|---|---|---|---|---|---|---|
| 2026-11-14 | 244 | 163 | 37 | 11 | 1 | 456 |
| 2026-11-21 | 194 | 227 | 22 | 2 | 0 | 445 |
| 2026-11-28 | 197 | 253 | 38 | 9 | 0 | 497 |
| **2026-12-05** | **171** | **253** | **14** | **2** | **0** | **440** |

North Kivu is now **57.5 %** of the block and Ituri **38.9 %**; Haut-Uélé has collapsed to
**3.2 %** (from 7.6 %) and Tshopo to 0.45 %. "Other" has printed **zero for three
consecutive weeks**. Ituri + North Kivu over the last three blocks = 1,295 of 1,382 =
**93.7 %**, which matches the health ministry's own 94.1 % for the last 21 days almost
exactly.

These shares are used **only** to target A6 and A7. They are not projected (§3, Q2).

### 4.5 Cross-check against the only live external model

The epiforecasts dev build (data to **4 December**, page updated **8 December**) puts the
latest growth rate at **−0.002 to +0.009 per day** (30 % CrI), −0.019 to +0.031 (90 %) —
in weekly log terms a 30 % band of **−0.014 to +0.063** and a 90 % band of **−0.133 to
+0.217**. It has moved **up** since its 24-November cut (R 0.92–1.05 → 0.98–1.12).

The carried rate here, **−0.00066/week**, sits inside its 30 % band but **below its
midpoint of about +0.025/week**. That is a real, if small, disagreement and it is recorded
as one: if its midpoint were carried for four weeks the +4 week would be 456 × e^0.098 =
**503** rather than 456, which sits between this forecast's **hi20 (498) and hi30 (514)**
on the +4 `cases/new` row — at about its 62nd percentile, comfortably inside the published
fan but above its middle. The
published fan is comfortably wider than the external growth-rate band alone, as it must be
since it also carries observation noise and the artefact stack. **No number from that page
enters this model**; the in-repo series' own seven estimators do, and six of them are
negative.

The independent medRxiv gravity-kernel analysis (data to 17 November) reports Cori
Rt = 1.06 (0.97–1.15) and incidence "plateaued at roughly 440–510 cases per week" — the
same plateau, from a third direction.

### 4.6 Disagreements with the series, recorded

* **Resolved in the series' favour.** Radio Okapi's relay of the WHO Director-General
  (6 December) states that "more than 95 percent of new cases are reported in North Kivu".
  The in-repo parsed split puts North Kivu at **57.5 %** of the anchor week. The health
  ministry's own statement of 7 December gives **Ituri *and* North Kivu together** at
  94.1 % of the last 21 days, which the series reproduces at 93.7 %. The ">95 % North Kivu"
  phrasing appears to be the two-province figure mis-attributed to one province. **The
  in-repo CSV is the count of record.**
* **Reconciles exactly.** Bloomberg's independent count of 280 confirmed deaths in the seven
  days through 3 December equals the series' 6,258 − 5,978 = 280. No disagreement.
* **A small standing difference.** CDC's scenario page cites 10,498 confirmed cases and
  5,107 deaths as of 31 October; the series gives 10,467 and 5,103 — +0.30 % and +0.08 %.
  Different cut or inclusion rule; not material and not used.
* **A reporting-lag spread, not a disagreement.** In the first eight days of December,
  outlets published national tolls spanning roughly two weeks of lag (12,254 / 12,484 /
  ~12,400 / 12,617 / 12,668) mostly without flagging their cut-off dates. Every one of
  those figures is a row of the in-repo series on its own date. Recorded so that a reader
  comparing this forecast against a news figure checks the date first.
* **Contact tracing published on three incompatible denominators within four days** (27 %
  of expected ever identified; 77.7 % of listed contacts reached in North Kivu; "still
  insufficient" with no rate). Flagged, not resolved; used only qualitatively in A8.

---

## 5. Intervention effects inside the window — assessed, and excluded from the central path

The task requires assessing which intervention effects the evidence supports *within the
forecast window*, rather than assuming or excluding them. The assessment:

* **Therapeutics.** The PARTNERS trial has recruited more than 1,000 patients, with
  mortality among participants around 21 % against roughly 50 % across the wider outbreak
  (Reuters via Yahoo News, published 30 November 2026, recorded in
  `data/web_research/effectiveness_summary.json`,
  <https://www.yahoo.com/news/science/articles/ebola-bundibugyo-treatment-prevention-trials-123759710.html>).
  **Only that population-level mortality comparison is used.** The same records also carry
  product names, regimens and trial-design detail; none of it is taken, summarised or
  recorded here, and nothing in this forecast depends on it. **It cannot
  move the national κ inside four weeks**, and the reason is in the series: **62.3 % of the
  anchor week's confirmed deaths were community deaths confirmed by post-mortem swab** —
  people who never reached a treatment centre and could not have been enrolled. For the
  national confirmed-death count to fall 10 %, roughly a third of all treatment-centre
  deaths would have to be averted within the window.
* **Vaccination.** Ring vaccination continues and candidate-vaccine trials are opening, but
  coverage reporting is itself unreliable — INSP has carried an unreconciled gap between
  the Excel files and DHIS2 for Tshopo for weeks. Ring vaccination's effect, where it
  works, appears 1–3 incubation periods out and is **already inside the plateau the level
  estimator fits**. No separate term.
* **Risk communication.** Coverage grew from 3 to 31 health zones (~56 % of target) and the
  rumour share of community feedback roughly halved (Actualite.cd, 8 December). This is the
  clearest *positive* movement of the round. It is a **slow** mechanism acting on
  care-seeking, and in the direction of *more* reported cases (earlier presentation) as
  much as fewer. Not carried as a central-path term; it is one of the reasons A8 is not
  raised further.
* **Case isolation and burial.** Both are failing in places in ways that *reduce* reported
  confirmations (Tshopo, 4 December: two of 19 validated suspected cases sampled, none of
  12 burial alerts acted on; Bas-Uélé, 4 December: one death alert, no burial, no swab).
  That is carried as **A1**, a reporting artefact, not as an epidemiological effect.

**Conclusion: no intervention effect is carried in the central path.** The level estimator
is fitted to weeks that already contain every intervention now running; what the window
could plausibly add is inside the artefact stack and the fan.

---

## 6. Named reporting artefacts

Each is a judgement; each is stated with the dated evidence that moved it; §11 prices the
alternatives. Artefacts A1, A6, A7 (down) and A3, A4, A8, A9, A10 shape the distribution;
because the central path is re-centred (§7.4), the **down** artefacts act on the left tail
and the **up** artefacts on the right tail, rather than on the median.

| id | what it is | this round | moved by |
|---|---|---|---|
| **A1** | transient suppression **not** given back | p 0.30 → **0.33**, ×U(0.82, 0.97) | Two drivers carrying WHO-contracted response supplies **killed 5–6 Dec**; 24 Africa CDC members evacuated (4 Dec); Tshopo sample collection collapsed 4 Dec; Bas-Uélé death alert unsampled 4 Dec; response team **refused access** at Aero Matari (Isiro) 5 Dec. Each is a confirmation that never enters the count and is never recovered. Not raised further because the anchor week's 440 was itself printed under these conditions. |
| **A2** | additive backlog / harmonisation lump | p **0.05** at +1…+3, **0.09 at +4**; U(60, 320) cases, ×0.6396 deaths | Sized on the one unambiguous lump in this series (2026-07-22: ΔC 369, ΔD 236). The anchor week shows none — daily increments 48, 60, 58, 66, 67, 51, 90, max/mean 1.43, and the parsed laboratory positives equal the CSV increment on every parsed day. **+4 raised** because that is where a catch-up for any Christmas-period slowdown would land (A10). |
| **A3** | persistent **detection** catch-up | p **0.10** held, ×U(1.03, 1.15) | FOR: three further laboratories planned for Fataki, Bambu-Mine and Mangala (Ituri, 1 Dec); a GeneXpert installed at Yakoma (4 Dec); 80 health workers to be deployed to Mahagi/Aru rapid-response teams (2 Dec). AGAINST: none is operating — Nord-Ubangi still awaits kits and reagents — and implied throughput was flat (−2.5 %). The two offset. |
| **A4** | persistent **ascertainment** catch-up | p 0.07 → **0.06** | The suspected-cases-in-isolation pool fell for a second week, 1,312.9 → **1,148.4** per day (CSV column `national_suspected_cases_in_isolation`). The reservoir of unresolved suspects keeps shrinking. Not zero: ~36,000 contacts remain under follow-up. |
| **A5** | reporting-calendar slippage | p **0.08** held | The anchor week has all seven reporting days and the last calendar hole is 33 days back. What matters here is the three-day data lag: a late row for 6–7 December arriving after the cut and being carried into +1, which is exactly A5's "slip-in" leg. |
| **A6** | **Ituri** suppression, through Ituri's 38.9 % share | p 0.45 → **0.60**, ×U(0.86, 1.00), continuing at 0.55/0.30 with shrinkage | WHO **evacuated or repositioned 31 staff isolated in seven Ituri health zones** in the week to 6 Dec; **40,000 newly displaced** in Ituri; frontline teams limiting movements. Ituri's own block fell 197 → 171 (−13.2 %). |
| **A7** | **Haut-Uélé** suppression, through its **3.2 %** share | p 0.35 → **0.55** | Further WHO evacuations at **Wamba**; only **3 of 13** Haut-Uélé laboratories functional (3 Dec); access refused at Aero Matari (5 Dec). The province's block fell 38 → 14 (−63 %). **Because the share is now 3.2 %, this knob can move the national block by at most ~1.3 % even when it fires** — recorded for completeness, not because it is load-bearing. |
| **A8** | control degradation → **more** reported cases 1–2 generations later (+2…+4 only) | p 0.30 → **0.32**, ×U(1.03, 1.20)^(0, 1, 1.5, 1.9) | AGAINST: the one daily in-repo indicator **improved** — national contact follow-up 0.7881 → **0.8094** weekly mean, no day below 0.778. FOR, and it wins narrowly: ~**114,000 newly displaced** in the week to 6 Dec; Africa CDC's 3 Dec briefing puts contacts ever identified at 27 % of expected and says **only 11 %** of new cases came from existing contact lists; the WHO DG called insecurity the main obstacle on 6 Dec. |
| **A9** | geographic frontier **re-opening**, additive, +2…+4 | p 0.20 → **0.10**, U(5, 40)/week | The first clear **contraction** signal of the outbreak: four provinces and **17 of 69 health zones** past 42 days without a case, six more at 21–42 days; the series agrees (Tshopo 9 → 2, "Other" zero for three weeks); an independent gravity-kernel analysis reports expansion slowing. Not zero: **46 of 69 zones still reporting**. |
| **A10** | **year-end holiday** reporting slowdown, +3 and +4 only | **NEW**, p **0.35**, ×U(0.86, 0.99), drawn independently per block | See below. |

### 6.1 A10, and why the holidays are a tail and not a central shift

Block +3 contains Christmas Day (Fri 25 Dec) and block +4 New Year's Day (Fri 1 Jan). Both
adjoin a weekend, and in both blocks the affected days sit at the **end** of the block, so
any catch-up lands in the *next* block — for +4, outside the window entirely. Structurally
that is a reason to expect reported counts to be depressed at +3 and +4.

**Against that, the only direct evidence this series offers says no.** The outbreak began in
May 2026 and has lived through two DRC public holidays, and neither dipped:

* **30 June 2026 (Independence Day):** +73 confirmations in one day, against a
  23–30 June mean of 41.1/day. **1.78× the weekly mean.**
* **1 August 2026 (Parents' Day):** +74, against a 26 July – 1 August mean of 78.3/day.
  **0.95× — essentially normal.**

Weekend reporting is likewise near-normal (Saturday factor 0.961, Sunday 0.927 over the 35
days to the anchor). A bounded search found nothing announcing a change to INSP's reporting
rhythm over the year end.

So `HOLIDAY_CENTRAL = (1.0, 1.0, 1.0, 1.0)`: **the published median is not moved by the year
end.** A10 carries only the possibility that Christmas and New Year behave unlike an
ordinary DRC public holiday — which the response's documented fragility (unpaid field
bonuses, fuel shortages, and now lethal attacks on its transport contractors) makes worth a
left tail. It is applied **before** re-centring, so it reshapes the lower half of the fan
at +3 and +4 without shifting the median, and A2's +4 probability is raised to 0.09 to carry
the matching catch-up on the other side.

§11 prices the alternative for a reader who disagrees: imposing a real dip
(`HOLIDAY_CENTRAL = 1, 1, 0.98, 0.96`) moves cumulative cases at +4 from 14,644 to **14,617,
−0.2 %**, and cumulative deaths from 7,388 to 7,375. **The judgement is not load-bearing**,
which is the main reason it is settled the conservative way.

*(4 January, Martyrs' Day, falls after the window closes.)*

---

## 7. The central path, with arithmetic

### 7.1 Structure

A single national component carries an instantaneous weekly rate λ and a log growth rate r
that damps geometrically, r ← r·φ per week (φ = 0.90). A block of *d* days contributes

&nbsp;&nbsp;&nbsp;&nbsp;`block = λ · (exp(r·d/7) − 1)/r · DOW(d) · HOLIDAY_CENTRAL(d)`

`HALFWEEK_CALIBRATION` converts the observed weekly **total** L into the instantaneous rate
at the end of that week, λ = L / ((1 − e^(−r))/r), so integrating the rate back over the
week reproduces L:

```
cal  = (1 − e^(+0.0006634)) / (−0.0006634) = 1.000332
λ₀   = 456.6252 / 1.000332 = 456.4737 /week
```

### 7.2 The day-of-week term — live again, and small

Factors from the 35 days 2026-11-01 … 2026-12-05, renormalised to mean exactly 1 over the
seven weekdays (Sunday first): **0.9274, 0.9648, 1.1631, 1.0891, 0.9640, 0.9305, 0.9610**
(n = 5, 4, 4, 5, 5, 5, 5; the 2026-11-02 hole removes one Monday and one Tuesday).

* **+1** is eight days Sun…Sun, so it double-counts a Sunday:
  raw = (7 + 0.9274)/8 = **0.99093**; with `DOW_SHRINK = 0.50`, **0.99546**.
* **+2…+4** are full Mon–Sun weeks: raw = **1.000000** exactly, so the term drops out.

`DOW_SHRINK = 0.50` is the right hedge because **the pattern itself is not stable**: over
these 35 days Sunday is the *lightest* weekday (0.927) and Tuesday the heaviest (1.163),
whereas over the ten weeks to the same date Sunday is the *heaviest*. Halving the
adjustment costs at most half of a 0.9 % effect on one block; §11 shows the full range
(`DOW_SHRINK` 0.0 → 1.0) moves cumulative cases at +4 by less than 0.05 %.

### 7.3 The resulting path

| block | days | arithmetic | **central new cases** | weekly-equivalent |
|---|---|---|---|---|
| +1 | 8 | 456.4737 × (e^(−0.0006634×8/7) − 1)/(−0.0006634) = 521.487, × 0.99546 | **519.12** | 454.23 |
| +2 | 7 | λ, r advanced one block (λ 456.128, r −0.000588), integrated over 7 days | **455.99** | 455.99 |
| +3 | 7 | λ 455.860, r −0.000529 | **455.74** | 455.74 |
| +4 | 7 | λ 455.618, r −0.000476 | **455.51** | 455.51 |

Against the anchor week's 440, the central weekly-equivalent path is **+3.2 %, +3.6 %,
+3.5 %, +3.5 %**: flat, sitting where the EWMA and the laboratory route both put the level.

**Why the published medians sit 0.7–2.9 % above this path.** Published medians are
523, 463, 463, 469 against a central path of 519.1, 456.0, 455.7, 455.5 — ratios
**1.0075, 1.0154, 1.0159, 1.0296** (`..._validate.json` recomputes these from the published
CSV). That gap is **entirely A2, A5 and A9**, the three mechanisms applied *after* the
re-centring step: A5 moves one reporting day of the anchor week into +1 on 8 % of paths, A2
adds an occasional lump (9 % at +4), and A9 adds 5–40 cases per block on 10 % of paths at
+2…+4. The published weekly-equivalent path is therefore **457.6 → 463 → 463 → 469**: flat,
with a +2.5 % drift across the window.

### 7.4 Re-centring: kept, and what it does this round

`RECENTRE_TO_CENTRAL_PATH = True`. A3 and A4 are ratchets (a 6–10 % chance per block of a
permanent ×1.03…1.15 step with no way back), A8 and A9 are one-sided up, while the downward
artefacts A1, A6, A7 and A10 are already inside LEVEL — which is an EWMA of blocks that were
themselves printed under strike, insecurity and evacuation conditions. Re-centring corrects
that double count; the skew survives as fatter tails.

**This round the correction runs the other way at +1 than it did last round.** The raw
simulated medians needed adjusting by **×1.0444, ×0.9862, ×0.9799, ×0.9555**: the heavy
downward artefacts (A1 at 0.33, A6 at 0.60, A7 at 0.55) bite hardest on +1, so re-centring
*raises* +1 and *lowers* +2…+4. With it **off**, the published median path would be
**501 → 469 → 473 → 490** for cases and 282 → 261 → 267 → 277 for deaths — a path that
*starts at persistence and climbs 12 % by +4*. That is not evidence of growth; it is the
model's one-sided mechanisms leaking into the median, at the horizon where the record says
the published medians have already run about 5 % hot (+4 mean log ratio −0.047 cases,
−0.052 deaths). **Re-centring stays on**, and the raise of A6 and A7 is therefore a
statement about the *left tail*, not about the median — which is the honest reading of
evidence describing disruptions that mostly happened *inside the anchor week*.

---

## 8. Deaths

### 8.1 κ jumped, and the jump survives three checks

κ = confirmed deaths per confirmed case in the **same** Saturday-ending block. The last
twelve blocks:

```
0.4746  0.5114  0.4465  0.5115  0.4717  0.5501  0.5209  0.4857  0.5373  0.5438  0.4950  0.6273
```

The anchor week's **0.6273** (276 deaths on 440 cases) is the **highest of all 28 blocks**;
the previous maximum in the plateau regime was 0.5501. Ten estimators, walk-forward, one
block ahead, **22** scorable blocks (`..._kappacheck.py`):

| estimator | rms log error | mean abs log error | bias | value now |
|---|---|---|---|---|
| **mean2** | **0.0955** | **0.0793** | +0.0134 | **0.56112** |
| mean3 | 0.1062 | 0.0870 | +0.0217 | 0.5554 |
| last | 0.1073 | 0.0878 | +0.0095 | 0.6273 |
| published_hedge | 0.1117 | 0.0926 | +0.0305 | 0.5811 |
| mean4 | 0.1173 | 0.0937 | +0.0307 | 0.5508 |
| ewma(0.35) | 0.1238 | 0.0983 | +0.0432 | 0.5540 |
| pooled6 | 0.1471 | 0.1061 | +0.0460 | 0.5336 |
| mean6 | 0.1586 | 0.1097 | +0.0564 | 0.5350 |
| mean8 | 0.1873 | 0.1325 | +0.0804 | 0.5290 |
| all | 0.2229 | 0.1792 | +0.1775 | 0.4780 |

The **selection rule is unchanged** (lowest rms log error) and picks `mean2`:
(0.4950 + 0.6273)/2 = **0.56112**. Unlike the last two rounds, mean2 also wins on mean
*absolute* log error, so there is no split decision to report.

**Three checks on the jump, because it rests on one week:**

1. **The deaths count is independently confirmed.** Bloomberg's own analysis of Congolese
   situation reports gives **280 confirmed deaths in the seven days through 3 December**;
   the in-repo series gives 6,258 − 5,978 = **280 exactly**. The deaths are real, not a
   parsing artefact.
2. **It is not purely block alignment.** Deaths lag cases, so a week with falling cases
   mechanically prints a high ratio. Re-computing κ against **lag-weighted** cases
   (0.774 × this week + 0.226 × last week) still leaves the anchor week highest at
   **0.6094**, against a next-highest of 0.5580. Alignment explains about 3 of the 7 points
   of excess; roughly 4 points are not alignment.
3. **It has a mechanism, and it is an ascertainment mechanism, not a lethality one.** INSP
   reports that post-mortem and repeat samples keep testing positive far more often than
   new samples from living suspects (North Kivu, 3 December: 42 % on deaths and 62 % on
   re-samples against 20 % on new samples). If detection among the living is the part that
   is failing, the *reported* deaths-per-reported-case ratio rises with no change in how
   lethal the disease is. That is consistent with the community-death share holding steady
   at 62 % while κ rises.

`mean2` damps the outlier by averaging it with 0.4950. §11 prices the whole span: `all`
(0.4780) moves cumulative deaths at +4 by −2.1 %, `last` (0.6273) by +1.7 %, and simply not
updating κ at all (last round's 0.5236) by **−0.9 %** — which, read the other way, means the
κ raise adds about **70 deaths** to the +4 cumulative median and about **6.7 %** to each
weekly increment.

### 8.2 The deaths side checked without κ at all

`..._deathcheck.py` asks the deaths blocks three questions directly.

**(a) Do deaths mean-revert too?** Lag-1 autocorrelation of the weekly log change:
**cases −0.2368, deaths −0.1414** (n = 27 changes each). Yes — weaker than cases, but
negative. The 276 print does not predict another rise.

**(b) Do two independent routes agree?**

```
route 1 (kappa):  0.56112 x (0.7739 x 456.63 + 0.2261 x 440) = 0.56112 x 453.1 = 254.2 /week
route 2 (direct): EWMA(0.50, 6 blocks) of the DEATHS series  =                   259.5 /week
                                                               ratio 0.9796 (-2.1%)
```

**(c) Which deaths projector would have scored best?** Walk-forward, one block ahead,
n = 20, on the deaths blocks alone:

| projector | rms | mae | bias | value now |
|---|---|---|---|---|
| **mean2** | **0.2442** | 0.1680 | +0.0073 | **261.0** |
| mean3 | 0.2444 | **0.1524** | +0.0127 | 254.7 |
| ewma6(0.50) | 0.2473 | 0.1508 | +0.0293 | 259.5 |
| persistence | 0.2531 | 0.1702 | +0.0096 | 276.0 |
| mean4 | 0.2676 | 0.1577 | +0.0234 | 252.2 |
| mean6 | 0.3273 | 0.2018 | +0.0520 | 248.5 |

The deaths projectors cluster at **252–261 per week**; only persistence says 276, and it is
the worst of the group on rms. The published path's weekly-equivalents (254.6, 260, 262,
266) sit at the bottom of that cluster at +1 and in its upper half at +2…+4. **Recorded as
the honest tension of this round:** the κ route is ~2 % below the direct deaths EWMA at +1.
Both are inside each other's noise, and the published +1 deaths 90 % interval (236–389)
puts the observed-run rate — 307 deaths over the last 8 days — at roughly the 65th
percentile.

### 8.3 The lag, derived from the community-death share

A community death confirmed by post-mortem swab is notified as a case **and** as a death on
the same day; only treatment-centre deaths lag. Weekly share, parsed from the INSP national
sentence:

| week ending | days | community | treatment centre | share |
|---|---|---|---|---|
| 2026-10-31 | 7 | 148 | 70 | 0.679 |
| 2026-11-07 | 6 | 108 | 64 | 0.628 |
| 2026-11-14 | 7 | 146 | 99 | 0.596 |
| 2026-11-21 | 7 | 158 | 86 | 0.648 |
| 2026-11-28 | 7 | 161 | 85 | 0.654 |
| **2026-12-05** | **7** | **172** | **104** | **0.623** |

No trend — the share has oscillated in 0.596–0.679 for six weeks — so the effective lag is
stable. The weights are **derived** from it:

```
LAG_W_CURRENT = community_share + (1 − community_share) × SAME_BLOCK_CENTRE_FRACTION
              = 0.6232 + 0.3768 × 0.40 = 0.7739        LAG_W_PREV = 0.2261
```

`SAME_BLOCK_CENTRE_FRACTION = 0.40` is carried unchanged for the fourth round, so the
weights move with the data and not with a new judgement. §11 shows its extremes (0.0 and
1.0) move cumulative deaths at +4 by **less than 0.05 %**.

### 8.4 The central death path

`deaths_h = κ · (0.7739 · weekly_h + 0.2261 · weekly_{h−1}) · days_h/7`, with
weekly_{−1} = 440 (the anchor week):

| block | arithmetic | **central new deaths** | weekly-equivalent |
|---|---|---|---|
| +1 | 0.56112 × (0.7739×454.23 + 0.2261×440.00) = 0.56112 × 451.01, × 8/7 | **289.23** | 253.07 |
| +2 | 0.56112 × (0.7739×455.99 + 0.2261×454.23) = 0.56112 × 455.60 | **255.64** | 255.64 |
| +3 | 0.56112 × (0.7739×455.74 + 0.2261×455.99) = 0.56112 × 455.80 | **255.76** | 255.76 |
| +4 | 0.56112 × (0.7739×455.51 + 0.2261×455.74) = 0.56112 × 455.56 | **255.63** | 255.63 |

Published medians 291, 260, 262, 266 are 0.6–4.1 % above these (A2/A5/A9 plus the small
convexity of the κ walk; `kappa_mean_by_block` drifts 0.5623 → 0.5643 across the window
because the truncation is asymmetric about the base). Implied **cumulative** CFR moves
0.4963 → 0.4987 → 0.5009 → 0.5033 → **0.5060**, a drift of 0.97 points across the window,
consistent with κ = 0.5611 sitting well above the cumulative ratio of 0.4963.

### 8.5 κ's dispersion, and why it is cut

Over the 28 Saturday blocks the sd of the one-block-ahead log **change** in κ is **0.1496**
and the sd of the log **level** over the last eight blocks is **0.0841**. For an AR(1) in
ln κ, Var(change) = 2·Var(level)·(1 − ρ), so 1 − ρ = 1.582 → **ρ = −0.58**: κ overshoots and
reverts rather than drifting. The churn is split evenly in variance between a common level
draw (which does not accumulate) and a per-block walk (which does):
`KAPPA_RW_SD = 0.1496/√2 = 0.1058`.

Both figures are much larger than last round's (0.0857 / 0.0588) because the Saturday cut
reaches into the May–July growth phase, where κ climbed from 0.18 to 0.55 as deaths caught
up with a fast-growing case count. That is a different regime, and left unchecked it would
publish a deaths fan **25–32 % wider** than the realised record supports (§11:
`KAPPA_SCALE_CALIBRATION = False` gives deaths log sd 0.208 / 0.250 / 0.285 / 0.330 against
targets of 0.158 / 0.204 / 0.229 / 0.278). It is therefore **scaled**, not used raw — see
§9.2.

`KAPPA_TRUNC = (0.36, 0.78)` is asserted in code to contain the last **16** blocks
(2026-08-22 … 2026-12-05, range 0.4465–0.6273), the whole plateau regime. The 12 blocks
before that (0.1768–0.5607) are **deliberately excluded**: letting the simulation wander
back to κ = 0.2 would assert a regime change nothing supports. The upper bound of 0.78
leaves genuine headroom above the anchor week's 0.6273 for the ascertainment mechanism of
§8.1(iii) to continue.

### 8.6 Assessed and **not** carried: a provincial case-mix term

North Kivu now prints 57.5 % of confirmations and Ituri 38.9 %. If the two provinces had
materially different death-per-case ratios, the national κ would drift with the mix. The
series does not support building that in: κ has sat in 0.447–0.627 across sixteen weeks
spanning the whole re-weighting from Ituri to North Kivu with no visible step at the
crossover, and §3 Q2 shows the provincial decomposition does not beat the national series
at predicting the national block in the first place. A provincial κ would also need
provincial deaths parsed to the same standard as provincial cases, which the INSP sentence
supplies only intermittently. Recorded as assessed and rejected, with the cost bounded by
§8.1's sensitivity range of ±2.1 %.

---

## 9. Dependence across horizons, and how the bands widen

All sixteen rows come from **one** simulation of 400,000 joint paths (seed 20261208). On
every path `cumulative_h = 12,758 (or 6,332) + Σ_{j≤h} new_j`; the CSV reports the marginal
quantiles of that single joint distribution. Quantiles do not add, which is why only at +1
does `cumulative = anchor + new` quantile by quantile — and the code **constructs** the +1
cumulative row as `anchor + the +1 new row`, so the identity is exact at all nineteen
levels. The cumulative rows are then forced to be ≥ anchor and non-decreasing across
horizons at every quantile (a no-op in practice; `..._validate.py` confirms it).

**Shared across horizons** (and so making the cumulative fan narrower than four independent
blocks would be): the national rate draw and its damping, the national level draw, the
persistent catch-ups A3/A4, the κ level and its walk, the A6/A7 suppression states, and the
single per-path draws of A8 and A9.
**Independent across horizons:** the per-block process noise and the per-block A1/A2/A5/A10
draws.

### 9.1 The width targets are computed, not typed — and split by metric this round

```
target_{m,h} = sqrt( 0.50 × recent_{m,h}²  +  0.50 × all_{m,h}² ) ,  min step 0.025
```

| h | all record | recent (raw) | recent bias | n | **target** | **achieved** |
|---|---|---|---|---|---|---|
| **cases** +1 | 0.1716 | 0.0743 | +0.004 | 20 / 8 | **0.1322** | 0.1434 |
| cases +2 | 0.2418 | 0.0899 | −0.047 | 19 / 5 | **0.1824** | 0.1721 |
| cases +3 | 0.2510 | 0.1255 | −0.065 | 18 / 4 | **0.2074** ← min step | 0.2031 |
| cases +4 | 0.2900 | 0.1286 | −0.082 | 17 / 3 | **0.2324** ← min step | 0.2367 |
| **deaths** +1 | 0.1827 | 0.1280 | +0.027 | 20 / 8 | **0.1578** | 0.1697 |
| deaths +2 | 0.2612 | 0.1238 | −0.010 | 19 / 5 | **0.2044** | 0.2035 |
| deaths +3 | 0.2814 | 0.1408 | −0.002 | 18 / 4 | **0.2294** ← min step | 0.2332 |
| deaths +4 | 0.3352 | 0.2063 | −0.007 | 17 / 3 | **0.2783** | 0.2800 |

**Why split by metric** — the one architecture change of the round. The gap between the two
records is large, persistent, and in the same direction at every horizon and in both the
whole and the recent record. Pooling them (the last six rounds' convention) publishes a case
fan about 14 % too wide at +1 and a deaths fan about 5 % too narrow; §11 prices the pooled
alternative (+1 cases 90 % interval 412–679 rather than 419–667).

`WIDTH_DEBIAS_RECENT` stays **False**. There *is* an architecture change this round, so the
standing argument for False is weaker — but the change is a re-targeting of the same
simulator, not a new error process, and de-biasing a recent sample of n = 3–8 would remove
more signal than bias. The minimum step binds at +3 and +4 either way, and it is what stops
a thin recent sample from *narrowing* the fan with horizon, which no mechanism supports.

**Fit quality, reported honestly.** Two scalars cannot match four targets exactly: the
solved fan is **8 % wider than target at +1**, 6 % narrower at +2, 2 % narrower at +3 and
2 % wider at +4 for cases. The +1 overshoot is the artefact stack's own floor — A1 at 0.33
and A2's lump at 0.05 put dispersion into +1 that no reduction of the rate or noise scalars
can remove — and over-wide at the shortest horizon is the safer error.

### 9.2 Solving for the three scalars

Marginal log-variance is very nearly additive in its sources, so three probe runs at
(rate_scale, noise_scale) = (0,0), (1,0), (0,1) identify each source's contribution and the
case target vector is solved by grid search:

```
rate_scale  = 0.4280 (last round) -> 0.3461
noise_scale = 1.1748 (last round) -> 0.8635
   implied per-block process noise = 0.085 x 0.8635 = 0.0734 /week
```

Then, holding that solution fixed, two further probes at κ dispersion scale 0 and 1 identify
the variance κ contributes, and the deaths target vector is solved in closed form:

```
KAPPA_SCALE = 0.4674
   implied kappa common sd = 0.0841 x 0.4674 = 0.0393
   implied kappa walk sd   = 0.1058 x 0.4674 = 0.0494
```

**Why the cut is principled and not a fudge.** κ churn and case churn are **not
independent**: a block that prints few cases mechanically prints a high κ — exactly what the
anchor week does. Stacking the full κ churn on top of the full case churn therefore adds
variance that the realised errors say is not there. Calibrating the deaths fan to the
deaths-only scored record removes that double count. The clearest evidence that this is the
right object to calibrate: once `KAPPA_SCALE` is solved, the *choice* of κ dispersion
becomes almost irrelevant — §11 shows that a full random walk at 0.0857 and a pure level
draw with the walk switched off produce deaths fans within 3 % of the published one,
because the scale simply re-solves.

### 9.3 Why the bands widen with horizon

(i) the rate draw integrates over more weeks; (ii) independent block noise accumulates;
(iii) A8 adds a compounding right tail at +2…+4 and A9 an additive one; (iv) A10 adds a left
tail at +3 and +4; (v) κ's walk adds to deaths. Deaths are uniformly **15–18 % wider** than
cases in log terms, which is what the scored record shows (recent +1 rms: deaths 0.1280
against cases 0.0743).

**Against last round's fan**, for cases this round is narrower at every horizon
(0.143 / 0.172 / 0.203 / 0.237 against 0.161 / 0.186 / 0.216 / 0.246) and for deaths
slightly narrower at +1…+3 and slightly wider at +4 (0.170 / 0.204 / 0.233 / 0.280 against
0.192 / 0.221 / 0.253 / 0.284). Three causes, all data-driven: the metric split (§9.1), a
recent scored record that keeps improving on cases, and — pulling the other way — a wider
derived level error (±3.3 % against ±2.6 %) because the Saturday-cut six-block window is
less tight.

---

## 10. The forecast

`forecasts/numbers/2026-12-08_full.csv` — 16 rows, header exactly as specified.

**Cases, new** (+1 covers **8 days**, 6–13 Dec; +2…+4 cover 7 days each)

| h | date | lo90 | lo50 | **median** | hi50 | hi90 | weekly-equivalent median |
|---|---|---|---|---|---|---|---|
| +1 | 2026-12-13 | 419 | 479 | **523** | 571 | 667 | 457.6 |
| +2 | 2026-12-20 | 356 | 416 | **463** | 517 | 627 | 463 |
| +3 | 2026-12-27 | 340 | 407 | **463** | 531 | 664 | 463 |
| +4 | 2027-01-03 | 328 | 403 | **469** | 553 | 719 | 469 |

**Cases, cumulative**

| h | date | lo90 | lo50 | **median** | hi50 | hi90 |
|---|---|---|---|---|---|---|
| +1 | 2026-12-13 | 13,177 | 13,237 | **13,281** | 13,329 | 13,425 |
| +2 | 2026-12-20 | 13,583 | 13,676 | **13,748** | 13,831 | 13,987 |
| +3 | 2026-12-27 | 13,967 | 14,106 | **14,219** | 14,351 | 14,576 |
| +4 | 2027-01-03 | 14,337 | 14,535 | **14,698** | 14,889 | 15,218 |

**Deaths, new**

| h | date | lo90 | lo50 | **median** | hi50 | hi90 | weekly-equivalent median |
|---|---|---|---|---|---|---|---|
| +1 | 2026-12-13 | 236 | 268 | **291** | 318 | 389 | 254.6 |
| +2 | 2026-12-20 | 200 | 233 | **260** | 293 | 375 | 260 |
| +3 | 2026-12-27 | 189 | 229 | **262** | 303 | 403 | 262 |
| +4 | 2027-01-03 | 182 | 226 | **266** | 319 | 469 | 266 |

**Deaths, cumulative**

| h | date | lo90 | lo50 | **median** | hi50 | hi90 |
|---|---|---|---|---|---|---|
| +1 | 2026-12-13 | 6,568 | 6,600 | **6,623** | 6,650 | 6,721 |
| +2 | 2026-12-20 | 6,786 | 6,842 | **6,887** | 6,942 | 7,101 |
| +3 | 2026-12-27 | 6,994 | 7,083 | **7,157** | 7,250 | 7,447 |
| +4 | 2027-01-03 | 7,197 | 7,326 | **7,437** | 7,575 | 7,823 |

### 10.1 Revision against the 2026-12-01 round, on the three dates both cover

| date | metric | prior median (cum.) | this round | move | prior 90 % width | this round |
|---|---|---|---|---|---|---|
| 2026-12-13 | cases | 13,321 | **13,281** | −0.30 % | 429 | 248 |
| 2026-12-13 | deaths | 6,586 | **6,623** | +0.56 % | 320 | 153 |
| 2026-12-20 | cases | 13,808 | **13,748** | −0.43 % | 655 | 404 |
| 2026-12-20 | deaths | 6,847 | **6,887** | +0.58 % | 468 | 315 |
| 2026-12-27 | cases | 14,296 | **14,219** | −0.54 % | 956 | 609 |
| 2026-12-27 | deaths | 7,111 | **7,157** | +0.65 % | 646 | 453 |

On weekly-equivalent **new** counts the revision is larger: cases **−3.1 % to −4.3 %**,
deaths **+1.4 % to +3.1 %**. That is exactly the shape of the previous round's error
(cases low at PIT 38.7, deaths high at PIT 82.6), and it comes from two changes and nothing
else: a lower level (456.6 against 467.4, because the anchor week printed 440) and a higher
κ (0.5611 against 0.5236). The intervals narrow partly because each date is now one week
closer and partly because of the metric-specific width targeting (§9.1).

---

## 11. Sensitivity — how far the answer moves under each alternative judgement

Cumulative at +4 on the deterministic central path (published: **14,644 cases / 7,388
deaths**; `..._sensitivity.json`):

| alternative judgement | cases | deaths |
|---|---|---|
| **published** | 14,644 | 7,388 |
| RATE_SHRINK = 0.00 (no trend at all) | 14,648 (+0.0 %) | 7,390 (+0.0 %) |
| RATE_SHRINK = 0.45 | 14,636 (−0.1 %) | 7,384 (−0.1 %) |
| RATE_SHRINK = 1.00 (full trend extrapolation) | 14,621 (−0.2 %) | 7,376 (−0.2 %) |
| **LEVEL_BLOCKS = 1 (persistence: the anchor week's 440 alone)** | **14,576 (−0.5 %)** | **7,352 (−0.5 %)** |
| LEVEL_BLOCKS = 4 / 8 | 14,642 / 14,646 (±0.0 %) | 7,387 / 7,389 |
| LEVEL_LAMBDA = 0.35 / 0.65 | 14,654 / 14,631 (±0.1 %) | 7,394 / 7,381 |
| PHI = 1.00 / 0.75 | 14,644 / 14,645 (±0.0 %) | 7,388 (±0.0 %) |
| DOW_SHRINK = 0.0 / 1.0 | 14,647 / 14,642 (±0.0 %) | 7,390 / 7,387 |
| **HOLIDAY_CENTRAL = (1, 1, 0.98, 0.96)** | **14,617 (−0.2 %)** | **7,375 (−0.2 %)** |
| κ = mean4 (0.5508) | 14,644 | 7,369 (−0.3 %) |
| κ = mean3 (0.5554) | 14,644 | 7,377 (−0.1 %) |
| κ = mean6 (0.5350) | 14,644 | 7,339 (−0.7 %) |
| κ = all (0.4780, includes the growth phase) | 14,644 | 7,232 (−2.1 %) |
| **κ = last (the anchor week alone, 0.6273)** | 14,644 | **7,513 (+1.7 %)** |
| **κ not updated at all (last round's 0.5236)** | 14,644 | **7,318 (−0.9 %)** |
| SAME_BLOCK_CENTRE_FRACTION = 0.0 / 1.0 | 14,644 | 7,387 / 7,390 (±0.0 %) |
| all of the 2026-12-01 round's artefact settings together | 14,644 | 7,369 (−0.3 %) |

**Nothing on the central path moves the answer by more than half a percent except κ.** The
largest single alternative is κ = `all` at −2.1 %, and the honest headline is that the
whole leading group of κ estimators (0.5350–0.6273) spans only **−0.7 % to +1.7 %** of the
+4 cumulative.

Spread (new cases at +1 and +4, 5th / 50th / 95th percentile):

| alternative judgement | +1 (8 days) | +4 | cases log sd |
|---|---|---|---|
| **published** | 420 / 523 / 666 | 328 / 469 / 719 | 0.143 / 0.172 / 0.204 / 0.237 |
| WIDTH_RECENT_WEIGHT = 0.00 (whole record only) | 387 / 525 / 725 | 293 / 471 / 781 | 0.191 / 0.221 / 0.260 / 0.299 |
| WIDTH_RECENT_WEIGHT = 1.00 (recent record only) | 436 / 521 / 631 | 360 / 467 / 688 | 0.117 / 0.142 / 0.168 / 0.196 |
| WIDTH_CALIBRATION = False (untuned priors) | 395 / 524 / 712 | 239 / 473 / 935 | 0.179 / 0.262 / 0.341 / 0.415 |
| **width targets pooled across metrics (last six rounds)** | 412 / 523 / 679 | 317 / 469 / 735 | 0.153 / 0.184 / 0.219 / 0.255 |
| WIDTH_MIN_STEP = 0.040 | 424 / 523 / 658 | 312 / 469 / 744 | 0.136 / 0.179 / 0.221 / 0.264 |
| **RECENTRE_TO_CENTRAL_PATH = False** | 402 / **501** / 639 | 343 / **490** / 749 | 0.144 / 0.171 / 0.204 / 0.236 |
| A8_P = 0.00 / 0.60 | 420 / 523 / 667 · 419 / 523 / 667 | 323 / 468 / 706 · 326 / 469 / 709 | — |
| A9_P = 0.00 / 0.20 | 420 / 523 / 666 · 420 / 523 / 666 | 327 / 466 / 715 · 330 / 471 / 721 | — |
| A10_P = 0.00 / 0.70 with U(0.78, 0.97) | 420 / 523 / 665 · 419 / 523 / 668 | 329 / 468 / 719 · 330 / 468 / 718 | — |
| A1_P = 0.00 | 424 / 523 / 673 | 329 / 469 / 721 | — |
| A6_P back to 0.45, A7_P to 0.35 | 420 / 523 / 665 | 328 / 469 / 719 | — |

And for deaths:

| alternative judgement | +1 | +4 | deaths log sd |
|---|---|---|---|
| **published** | 237 / 292 / 389 | 182 / 266 / 468 | 0.169 / 0.201 / 0.232 / 0.279 |
| **KAPPA_SCALE_CALIBRATION = False** (κ dispersion raw) | 218 / 293 / 421 | 162 / 268 / 487 | **0.208 / 0.250 / 0.285 / 0.330** |
| κ walk as a full random walk at 0.0857 | 237 / 292 / 388 | 183 / 266 / 467 | 0.169 / 0.200 / 0.231 / 0.277 |
| κ walk off (a pure level draw) | 234 / 292 / 393 | 185 / 265 / 465 | 0.175 / 0.201 / 0.227 / 0.271 |
| WIDTH_RECENT_WEIGHT = 0.00 / 1.00 | 220 / 293 / 425 · 249 / 290 / 364 | 160 / 268 / 501 · 204 / 264 / 452 | 0.207 … / 0.146 … |

**The three judgements that actually matter**, in order: (1) how much weight the recent
record gets in the width target — the whole range moves the +1 90 % interval from
387–725 to 436–631; (2) whether the median is re-centred — without it the whole path tilts
up, +1 from 523 to 501 and +4 from 469 to 490; (3) κ. Every artefact probability, taken one
at a time, moves the published numbers by less than 1 %.

---

## 12. Where the data were too thin for a defensible forecast

* **Any holiday effect.** This series has never been observed over a Christmas or New Year,
  and no source says whether INSP will publish normally. Two DRC public holidays inside the
  series show no dip, so the central path assumes none; A10 carries the alternative as a
  left tail. **If reporting does pause over 25–27 December and 1–3 January, the +3 and
  especially +4 published medians will be too high**, and the +4 catch-up will land after
  the window closes. This is the single largest known unmodelled risk in the +4 row.
* **The mobility data** (`data/raw/bdbv2026_mobility_data/`, 68 files, manifest
  `checked_at` 2026-07-27) were read together with
  `data/processed/README_bdbv2026_mobility_data.md`. **Every component ends well before
  the forecast window**: the OSRM travel-time and road-distance matrices are a single
  static routing run (`period: 2026-03`); the cross-border passenger vector is a static
  mean from a report dated 18 May 2026; the IOM DTM relocation matrices run weekly only to
  **2025-12-22**; the Flowminder CDR relocation matrices describe relocations **2026-03 →
  2026-04**; and the short-trip cohort snapshots end **2026-06-08**. The README also flags
  that the March Flowminder inflow file is byte-identical to the outflow file and must not
  be used for directional features. Nothing in the mirror speaks to December 2026, and the
  quantities are movements between health zones rather than anything that maps onto a
  national *reported* weekly count. **Read, and not used** — the reason is data coverage,
  not a judgement about mobility.
* **The provincial decomposition** is parsed cleanly (7 of 7 days for each of the last four
  blocks) but does not beat the national series at predicting the national block (§3 Q2,
  n = 3). It is used only for artefact targeting.
* **Deaths by province** are published only intermittently in the INSP national sentence, so
  a provincial κ cannot be built to the same standard as provincial cases (§8.6).
* **Laboratory throughput after 30 November** is *recovered*, not published (§4.2). The
  recovery is validated on 23 of 25 recent days where both quantities exist, but it is an
  inference, and it rests on INSP's own caveat that the denominator covers only "the
  laboratories that transmitted their data".
* **Contact-tracing performance** is published on at least three incompatible denominators
  (§4.6). Only the in-repo daily rate from the NPI summary is used, and only qualitatively.
* **The +1 block's first two days** (6–7 December) have already happened but are not in the
  repository. Nothing in the repository constrains them; they are forecast, not nowcast
  from data, and the three-day lag is itself a reason the +1 interval is not narrower.

---

## 13. Self-check

Run by `..._validate.py`, which re-derives the anchor and the blocks from the raw CSV
independently of the model:

* **anchor re-derived from `data/processed/DRC_numerical_data_daily.csv`: 2026-12-05,
  cases 12,758, deaths 6,332** — matches the CSV's `anchor_date` and the +1 identity.
* header matches the specification exactly; **16 data rows**; 16 distinct
  metric × type × horizon combinations; `country` = DRC on every row; `forecast_date` =
  2026-12-08 on every row.
* horizon dates 2026-12-13, 2026-12-20, 2026-12-27, 2027-01-03 — all **Sundays**, all
  strictly after the forecast date — with `days_from_anchor` 8, 15, 22, 29, each consistent
  with `horizon_date − anchor_date`.
* `new` at +1 covers the **8-day** bridging interval 6–13 December; `new` at +2…+4 covers
  the 7 days ending each horizon date.
* every value is a **non-negative integer**; all nineteen quantiles **ascend** on every row.
* **+1 cumulative = anchor + +1 new at all nineteen quantile levels** (constructed that way
  in code, then verified).
* cumulative quantiles are **≥ anchor** and **non-decreasing across horizons** at every
  quantile level.
* every current-outbreak figure traces to `data/processed/DRC_numerical_data_daily.csv`;
  every web input carries a URL and a date in §0.2–0.3; no number from a web source enters
  the level, the rate or κ.

**ALL CHECKS PASSED.**
