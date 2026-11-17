# Four-week-ahead reported-numbers forecast — 2026 Bundibugyo virus disease outbreak, DR Congo

**forecast_date** 2026-11-17 · **information cutoff** 2026-11-17T00:00Z · **country** DRC
**anchor** 2026-11-14 — **11,376** cumulative confirmed cases, **5,568** cumulative confirmed deaths
**output** `forecasts/numbers/2026-11-17_full.csv` (16 rows)

| horizon | date | weekday | days from anchor | block |
|---|---|---|---|---|
| +1 | 2026-11-22 | Sunday | 8 | **8 days**, Sun 15 Nov – Sun 22 Nov (bridging) |
| +2 | 2026-11-29 | Sunday | 15 | 7 days, Mon 23 Nov – Sun 29 Nov |
| +3 | 2026-12-06 | Sunday | 22 | 7 days, Mon 30 Nov – Sun 6 Dec |
| +4 | 2026-12-13 | Sunday | 29 | 7 days, Mon 7 Dec – Sun 13 Dec |

This forecast is about **reported confirmed counts only**. It is not a statement about true
incidence, about under-ascertainment, about spread to new provinces or countries, or about
whether the epidemic curve has turned.

**The headline of this round:** the previous round's central decline has been withdrawn. The
central path is now **flat**. That is not a hedge — it is what a walk-forward backtest of this
series says, and it is corroborated by the laboratory denominator, by WHO's own public
description of the current level, and by the only published scenario assessment.

---

## 0. Sources

### 0.1 In repository — the only source of current-outbreak counts

| file | what is taken from it |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | **every** case and death figure in this forecast: the anchor, the weekly blocks, the daily increments, the day-of-week factors, the suspected-in-isolation pool. |
| `data/processed/DRC_numerical_data_daily_metadata.json` | column definitions. |
| `data/spread-summaries/spread_summary.json` | the INSP national SitRep sentence for each reporting day, carrying the **provincial split** of that day's new confirmations and the **community-death / treatment-centre-death split**. Parsed day by day and validated against the CSV. |
| `data/context-summaries/context_summary.json` | the **national laboratory denominator** (samples analysed and positivity per day), bed occupancy, strike/supply/security/surveillance narrative. |
| `data/npi-summaries/npi_summary.json` | the **national contact-follow-up rate** and contacts under follow-up per day; ring opening, decontamination, safe-and-dignified-burial coverage. |
| `data/pharma-summaries/pharma_summary.json` | the vaccination narrative. |
| `data/web_research/{flexible,effectiveness,other_findings,acceptance}_summary.json` | screened external material, newest entries dated **2026-11-16**, inside the cutoff. Used for qualitative corroboration and for one disagreement (§4.4). **No number from it enters the model.** |
| `data/raw/bdbv2026_mobility_data/`, `data/processed/README_bdbv2026_mobility_data.md` | read; **not used** — see §12. |
| `data/processed/uganda/` | read; DRC-only forecast, not used. |
| `forecasts/numbers/*_full*.csv`, `reasoning/2026-11-10_numbers-forecast-full.md` | the previous rounds, scored in §2. Treated as a prior, not copied. |

### 0.2 Web — cross-check and context only; no model input

* ECDC, *Ebola disease outbreak in the Democratic Republic of the Congo and Uganda*,
  <https://www.ecdc.europa.eu/en/ebola-outbreak-democratic-republic-congo-and-uganda>,
  page last updated 13 November 2026 16:20 — **11,197 confirmed cases and 5,471 deaths in DRC,
  data up to 11 November 2026**. The in-repo CSV row for 2026-11-11 is **11,197 / 5,471**, an
  exact match. *Fetched 2026-11-17.*
* US CDC Center for Forecasting and Outbreak Analytics, *Scenario assessment: 2026 Ebola disease
  outbreak caused by Bundibugyo virus in the DRC*,
  <https://www.cdc.gov/cfa-qualitative-assessments/php/data-research/eboladrc2026-scenarioassessment.html>,
  assessment date **2 November 2026** (indicators as of 30 October) — **Scenario C** (very large,
  sustained outbreak, case counts keep rising) most likely with moderate confidence, several
  indicators consistent with **Scenario B** (transmission continues in several clusters, new cases
  do not clearly decline), and **Scenario A (case counts fall steadily) explicitly "not currently
  supported"**. *Fetched 2026-11-17.* This is a preparedness scenario set, not a forecast, and no
  number is taken from it; it is cited because it is the only public scenario analysis for this
  outbreak and because it says a declining central path is the one reading the evidence does not
  support.
* In-repo screened research, `data/web_research/effectiveness_summary.json`, entry dated
  2026-11-16 citing Radio Okapi (16 November 2026,
  <https://www.radiookapi.net/2026/11/16/actualite/sante/rdc-la-guerre-et-ebola-aggravent-une-crise-alimentaire-qui-menace-30>
  and a companion report the same day): WHO emergency programme director **Chikwe Ihekweazu** says
  outbreaks at Mongbwalu, Nyankunde, Nizi and Rwampara (Ituri) and Butembo (North Kivu) are under
  control, transmission remains high in Bunia although new cases there are declining, progress is
  "real but fragile and not enough", with **"up to 500 new cases still reported weekly"**. That is
  an independent, public description of exactly the level this forecast carries.
* In-repo screened research, same file, citing AP via ABC News / Medical Xpress and Al Jazeera,
  both 15 November 2026,
  <https://abcnews.com/International/wireStory/ebola-outbreak-remains-control-congo-6-months-response-138153553>
  — Africa CDC puts **more than 80% of new cases as arising outside contact lists**, over 65% of
  deaths in the community, and "experts see little chance of bringing the outbreak under control
  within the next year."
* In-repo screened research, `data/web_research/flexible_summary.json`, Research Square preprint
  posted 10 November 2026 (not peer reviewed), <https://doi.org/10.21203/rs.3.rs-11498099/v1>,
  *"Working harder, losing ground: surveillance under epidemic load…"* — over the first three
  months, alert volume rose 81% per 30 days while alert-investigation coverage fell (OR 0.50,
  0.34–0.73), **reported laboratory throughput rose (IRR 1.56, 1.41–1.73) and test positivity
  fell**. That is a published description of the same mechanism this round measures in the anchor
  week (§4.1), framed as surveillance running to stand still rather than as falling incidence.
* In-repo screened research, same file, Research Square preprint posted 13 November 2026 (not peer
  reviewed), <https://doi.org/10.21203/rs.3.rs-11339111/v1> — health-zone funnel-plot analysis
  giving province-summed CFR of **58.5% (North Kivu, 95% CI 56.1–60.8)** against **38.3% (Ituri,
  37.1–39.5)**, with highly significant between-province heterogeneity. Used in §8.4 to *test* and
  then *reject* a provincial case-mix term for κ.

*Methods* cited for the model family (methods only; no outbreak number taken from them):
Chowell, Tariq & Hyman, *BMC Medicine* 2019;17:164 (sub-epidemic wave framework);
Roosa et al., *J R Soc Interface* 2020;17:20200447 (damped growth rates for short-term DRC Ebola
forecasts); Worden et al., *PLoS NTD* 2019;13(8):e0007512 (Monte-Carlo percentile intervals).

**Deliberately not used.** The repository's screened research also contains laboratory-assay and
vaccine-construct preprints. Those are operational biological-methods material, outside this
task's safety boundary; they were not opened for content, not summarised and not used. Nothing in
this forecast depends on them.

### 0.3 Scripts (all under `reasoning/code/`, all run with `/usr/bin/python3 -I`)

| script | role | output |
|---|---|---|
| `2026-11-17_numbers-forecast-full_fit.py` | frame: anchor, horizons, weekly blocks, paces, log-linear fits, day-of-week factors, provincial daily/weekly splits, laboratory denominators, isolation pool, contact follow-up, and a score of every past round | `..._frame.json` |
| `2026-11-17_numbers-forecast-full_ratecheck.py` | **new this round** — walk-forward one-block and multi-block backtest of sixteen estimators of the national weekly series; provincial-sum vs national; sign stability; lag-1 autocorrelation | `..._ratecheck.json` |
| `2026-11-17_numbers-forecast-full_kappacheck.py` | walk-forward backtest of ten estimators of κ; community-death share | `..._kappacheck.json` |
| `2026-11-17_numbers-forecast-full_scoreprior.py` | re-scores every past round's horizons with a **day-of-week-aware** completion of partly observed blocks | `..._scoreprior.json` |
| `2026-11-17_numbers-forecast-full_model.py` | the forecast: central path, width calibration, 400,000-path simulation, **writes the CSV** | `forecasts/numbers/2026-11-17_full.csv`, `..._sim.json` |
| `2026-11-17_numbers-forecast-full_validate.py` | independent self-check of the published CSV against the raw series | `..._validate.json` |
| `2026-11-17_numbers-forecast-full_sensitivity.py` | how far the answer moves under each alternative judgement | `..._sensitivity.json` |

No forecast value is typed into any script. Every published number is produced by
`..._model.py` from named constants, and every named constant has its basis in a comment beside it.

---

## 1. Anchor and horizons — verified

`..._validate.py` re-derives the anchor from `DRC_numerical_data_daily.csv` without reference to the
runtime contract: the latest date on or before the cutoff reporting either cumulative confirmed
cases or cumulative confirmed deaths is **2026-11-14**, with **11,376 cases / 5,568 deaths**. This
agrees with the pipeline contract. All four horizon dates are Sundays, and `days_from_anchor` is
8 / 15 / 22 / 29.

Because the anchor is a **Saturday**, the +1 block spans **eight** days (Sun 15 Nov – Sun 22 Nov)
and carries **two Sundays** — the heaviest reporting day in this series. Handled explicitly in §7.2.

**Calendar gaps** in the last ten weeks: 2026-10-07, 2026-10-08 (recoveries reported, cases and
deaths not) and 2026-11-02 (no row at all). All three predate the anchor week. The 2 November hole
is now 12 days behind the anchor; it still costs the day-of-week estimator one Monday and one
Tuesday, which is why the estimation window stays at 35 days rather than 28.

**The anchor week is complete and self-consistent.** Unlike last round, the INSP national sentence
exists for all seven days (8–14 November) and the narrative totals reconcile **exactly** with the
CSV: 70 + 52 + 72 + 83 + 57 + 62 + 60 = **456**, and the CSV weekly increment is 11,376 − 10,920 =
**456**. Deaths likewise: 31 + 33 + 46 + 38 + 34 + 27 + 36 = **245** = 5,568 − 5,323. No rescaling
and no imputation anywhere in the anchor week.

---

## 2. Scoring the previous rounds, and what changed as a result

`..._scoreprior.py` completes a partly observed block with **day-of-week weights** rather than
linearly, because the 2026-11-10 round's +1 block (Sun 8 Nov – Sun 15 Nov, 8 days) is observed only
to Sat 14 Nov and the missing day is a **Sunday**.

### 2.1 The two most recent rounds

| round | horizon | metric | published median | observed | PIT |
|---|---|---|---|---|---|
| 2026-11-03 | +1 (8 Nov) | cases | 580 | **523** (exact) | 31.6 |
| 2026-11-03 | +1 (8 Nov) | deaths | 303 | **251** (exact) | 17.0 |
| 2026-11-10 | +1 (15 Nov) | cases | 518 | **535.0** (7 of 8 days, dow-completed) | 56.4 |
| 2026-11-10 | +1 (15 Nov) | deaths | 259 | **287.5** (7 of 8 days, dow-completed) | 70.9 |

The 11-03 round ran **hot** (it was the last round still carrying momentum from the late-October
rise). The 11-10 round, one week later, ran **cold** on both metrics and markedly so on deaths —
its implied κ was 259/518 = 0.500 against a realised 287.5/535.0 = 0.537.

### 2.2 The whole record, by horizon

| horizon | n | cov 50 % | cov 90 % | mean log ratio | rms log ratio | mean PIT |
|---|---|---|---|---|---|---|
| +1 (all rounds) | 34 | 0.53 | 0.97 | +0.006 | **0.190** | 52.0 |
| +1 (last 8 rounds) | 18 | 0.56 | 1.00 | **+0.057** | 0.147 | 59.9 |
| +1 (last 4 rounds) | 8 | 0.75 | 1.00 | +0.015 | 0.126 | 52.4 |
| +2 (last 6 rounds) | 12 | 0.83 | 1.00 | **+0.058** | 0.150 | 56.7 |
| +3 (last 6 rounds) | 10 | 0.70 | 1.00 | **+0.138** | 0.236 | 61.3 |
| +4 (last 6 rounds) | 8 | **1.00** | 1.00 | **+0.154** | 0.196 | 61.7 |
| +2 / +3 / +4 (all rounds) | 32 / 30 / 28 | 0.59 / 0.57 / 0.71 | 0.91 / 1.00 / 0.93 | −0.026 / −0.023 / −0.049 | 0.271 / 0.286 / **0.336** | — |

Two facts, and this round acts on both:

* **The recent rounds were biased LOW at +2…+4**, by 6 %, 14 % and 15 %. They were the rounds that
  projected declines which did not arrive. The 2026-11-10 round published a +4 weekly median of 430
  against an anchor week of 453.
* **The recent rounds' intervals were too WIDE.** 90 % coverage was 1.00 at every horizon over the
  last six rounds, and 50 % coverage ran 0.56 / 0.83 / 0.70 / 1.00 against a nominal 0.50.

### 2.3 What I changed, and why — and what it is worth

| # | change | from | to | basis | worth at +4 |
|---|---|---|---|---|---|
| 1 | **The projection device: provincial mixture → national series** | 5-component damped-rate mixture | national EWMA level + near-zero rate | §3 backtest; the provincial story reversed in one week | architecture, see below |
| 2 | **`RATE_SHRINK`** | ≈0.45 effective (−2.08 %/wk) | **0.15 (−0.24 %/wk)** | §3 backtest; lag-1 autocorrelation −0.204 | **the whole revision** |
| 3 | **κ estimator, same selection rule (lowest backtest rms)** | `mean6` = 0.4977 | **`mean4` = 0.5235** | §8.1 | +5.2 % on deaths |
| 4 | **Width targets** | (0.190, 0.265, 0.315, 0.365) | **(0.165, 0.215, 0.244, 0.269)**, computed in code | §9, from the two scored records | −13 % to −26 % fan width |
| 5 | **A3/A4 raised, A5/A7 cut, A9 added** | — | — | §6, all from the anchor week's in-repo evidence | tail shape only |

**The honest accounting.** `..._sensitivity.json` re-runs *all* of the previous round's conventions
together on today's data: cumulative at +4 would be **13,262 cases / 6,536 deaths** against this
round's **13,292 / 6,570** — a difference of **+0.2 % / +0.5 %**. So on *today's* anchor the
architecture change is nearly free. What the change buys is not a different number today; it is
that the forecast no longer asserts a direction the series cannot identify. The reason this round
sits ~8 % above the previous round at the shared horizons is almost entirely that the previous
round projected −2.08 %/week from 2026-11-07 and this round projects ≈0 from 2026-11-14.

Concretely, for the week ending **2026-12-06** (the previous round's +4, this round's +3):

| | 2026-11-10 round | 2026-11-17 round | change |
|---|---|---|---|
| new confirmed cases, median | 430 | **469** | +9.1 % |
| new confirmed deaths, median | 217 | **248** | +14.3 % |

Of the +9.1 % on cases, about +2 points is the higher level (EWMA 463.5 against the previous
round's 453.7) and about +7 points is the removal of three weeks of −2.08 %/week compounding. Of
the +14.3 % on deaths, +9.1 is the cases and +5.2 is κ (0.5235/0.4977).

---

## 3. The decisive new evidence: a backtest of the trend itself

The 2026-11-10 round published a central decline because **Ituri** was falling on all three of its
rate estimators (−0.106 / −0.099 / −0.111) and had printed three consecutive weekly declines
(279.4 → 256.0 → 234.4 → 207.1). One week later:

| week ending | Ituri | North Kivu | Haut-Uélé | Tshopo | Other | CSV total | days parsed |
|---|---|---|---|---|---|---|---|
| 2026-10-10 | 212.0 | 187.0 | 22.0 | 10.0 | 3.0 | 434 | 7 |
| 2026-10-17 | 279.4 | 152.7 | 28.9 | 14.0 | 2.0 | 477 | 7 |
| 2026-10-24 | 256.0 | 220.7 | 27.5 | 3.9 | 1.0 | 509 | 7 |
| 2026-10-31 | 234.4 | 229.4 | 24.1 | 15.1 | 0.0 | 503 | 7 |
| 2026-11-07 | 207.1 | 216.8 | 26.6 | 2.4 | 0.0 | 453 | 6 (×1.2112) |
| **2026-11-14** | **244.0** | **163.0** | **37.0** | **11.0** | **1.0** | **456** | **7 (×1.0000)** |

Ituri **+17.8 %**, North Kivu **−24.8 %**, Haut-Uélé **+39.1 %**, and the national block **+0.7 %**.
The alignment-free provincial rates flipped sign in one week: Ituri −0.111 → **+0.069**, North Kivu
−0.080 → **−0.218**. The provincial decomposition was redistributing noise, not measuring trends.

So `..._ratecheck.py` put the question to the series. Every estimator is fitted only on blocks
strictly before the one it predicts, scored by rms log error, with at least eight blocks of history.

**Q1 — how much trend should be extrapolated? Pooled over h = 1…4 (n = 26 scored predictions):**

| estimator | h=1 | h=2 | h=3 | h=4 | **pooled** |
|---|---|---|---|---|---|
| **EWMA(λ=0.50) over 6 blocks, r = 0** | 0.1163 | 0.0800 | 0.1022 | 0.0760 | **0.0970** |
| EWMA(λ=0.35), r = 0 | 0.1225 | 0.0815 | 0.1003 | 0.0664 | 0.0978 |
| EWMA(λ=0.50), r = 0.15 × slope₄ | 0.1154 | 0.0811 | 0.1156 | 0.1124 | 0.1067 |
| mean of last 4, r = 0 | 0.1354 | 0.1050 | 0.1083 | 0.0590 | 0.1095 |
| persistence (last block), r = 0 | **0.1121** | 0.0929 | 0.1179 | 0.1192 | 0.1101 |
| EWMA(λ=0.50), r = 0.30 × slope₄ | 0.1153 | 0.0867 | 0.1347 | 0.1529 | 0.1216 |
| EWMA(λ=0.50), r = 0.45 × slope₄ | 0.1159 | 0.0962 | 0.1576 | 0.1950 | 0.1402 |
| persistence, r = 1.00 × slope₄ | 0.1418 | 0.1925 | 0.2997 | 0.4057 | 0.2618 |

The error **rises monotonically with the amount of trend carried**, and at h = 4 full extrapolation
is five times worse than none. The one-block-ahead table (all 20 estimators) tells the same story:
persistence 0.1121, shrink 0.15 → 0.1158, 0.30 → 0.1176, 0.45 → 0.1215, 1.00 → 0.1505; every
log-linear extrapolation ranks at the bottom.

**The mechanism**, in one number: the **lag-1 autocorrelation of the national weekly log change is
−0.204** over 15 changes. Last week's direction *anti*-predicts next week's. The series
mean-reverts around a level; it does not trend.

**Q2 — does the provincial decomposition earn its place?** Predicting each of the last three
national blocks from the blocks before it: provincial-sum damped projection rms 0.0761, national
damped 0.0785, plain national persistence **0.0610**. Three points is thin and is reported as thin,
but there is no evidence the decomposition helps. Sign stability confirms it: every province's
weekly log change keeps its sign **exactly 2 times out of 4** (Tshopo, 0 of 4).

**Conclusion carried into the model.** The projection device is national. `RATE_SHRINK = 0.15` —
zero is the pooled optimum, 0.15 was the best non-zero value and the best of all at h = 1, and it
is kept rather than 0.00 so that the path is not flat purely by construction and so that the
laboratory evidence of §4.1 has somewhere to land. The provincial shares survive only to target the
two province-specific reporting artefacts.

---

## 4. The level, and whether the flat week is real

### 4.1 The laboratory denominator — the strongest single piece of evidence this round

Parsed from `context_summary.json` (and note that INSP changed the wording again on 10 November, so
`..._fit.py` carries a fifth regular expression; without it the anchor week would have parsed one
laboratory day instead of four):

| week ending | days parsed | samples analysed / day | positivity | confirmed / day (CSV) |
|---|---|---|---|---|
| 2026-10-17 | 5 | 445.6 | 0.1387 | 68.1 |
| 2026-10-24 | 4 | 494.0 | 0.1670 | 72.7 |
| 2026-10-31 | 6 | 448.8 | 0.1660 | 71.9 |
| 2026-11-07 | 4 | 453.8 | 0.1460 | 64.7 |
| **2026-11-14** | **4** | **584.2** | **0.1172** | **65.1** |

The parsed positives on 10–13 November are 72, 83, 57, 62 — **identical** to the CSV daily
increments on those dates, so the laboratory line and the case line are the same quantity measured
two ways, and the samples figure is a clean measure of effort.

Testing effort stepped up **28.7 %** (453.8 → 584.2 samples/day) and positivity fell **19.7 %**
(0.1460 → 0.1172). Do the arithmetic that matters:

> If the number of genuinely confirmable people presenting were **unchanged** and the extra 28.7 %
> of swabs were pure dilution of the suspect pool, positivity would fall to
> 0.1460 / 1.2876 = **0.1134**. It printed **0.1172** — **3.4 % above** the pure-dilution
> prediction.

So the flat anchor week is **not** a testing-driven illusion masking a decline. It is almost exactly
what a constant confirmable inflow plus a widened net produces, with a hair more disease found than
dilution alone explains. **This reverses the reading the previous round took.** Last round, testing
was flat (448.8 → 453.8) while positivity fell 12 %, and that was correctly read as evidence of
less disease; it was the single argument that tilted its central path down. This round the fall in
positivity is bought entirely by the rise in throughput, and the argument evaporates.

The in-repo preprint of 10 November (§0.2) describes precisely this pattern over the outbreak's
first three months — throughput up (IRR 1.56 per 30 days), positivity down, alert-investigation
coverage down — and reads it as surveillance under load, not as containment.

### 4.2 The suspected-cases-in-isolation pool — the leading indicator turned up

Weekly means of `national_suspected_cases_in_isolation` (CSV): 953.3 → 911.1 → 1036.3 → 1011.7 →
1014.8 → **1221.1**. Flat for four weeks, then a **20 %** step, with 1,676 / 1,538 / 1,055 / 1,681
on 11–14 November against about 1,000 before. The pipeline into confirmation is filling, not
emptying. This is why artefact A4 is raised from 0.05 to 0.10 and why no decline is imposed.

### 4.3 Contact follow-up did not continue to collapse

Weekly means of the national rate (`npi_summary.json`; a sixth regular expression was needed, INSP
changed this wording on 10 November too): 0.8735 (4 days) → 0.8509 (7) → 0.8172 (5) → **0.8318**
(5). Daily on 9–14 November: 79.7, 85.5, 80.9, 82.6, 83.8, 83.1 %.

The previous round built an upward artefact (A8) partly on a one-day fall to **75.4 % on
6 November**. That day did not repeat; the rate recovered and sat in the low 80s. The previous
round was right to size A8 small for exactly that reason. INSP itself warns the published rates are
not comparable day to day because provinces drop in and out of the denominator (contacts under
follow-up ran 36,863 → 38,645 → 36,990 → 33,828 → 25,864 across five reporting provinces on 10–14
November), so this indicator is treated as "no further deterioration", not as improvement.

### 4.4 One disagreement with the series, recorded

The response's incident manager, Dr Steeve Ahuka, is reported (Actualite.cd, 13 November 2026,
via `data/web_research/effectiveness_summary.json`,
<https://actualite.cd/2026/11/13/ebola-en-rdc-malgre-le-renforcement-de-la-riposte-la-transmission-reste-active-dans>)
as saying at a 12 November Bunia press conference that **"Tshopo has gone more than 42 days without
a case"**. The in-repo series and the INSP national SitRep sentences record Tshopo confirmations on
**8 Nov (2), 12 Nov (2), 13 Nov (2) and 14 Nov (5)** — eleven in the anchor week. The two cannot
both be about the same quantity; most likely the statement is about a particular health zone or a
particular chain. **Per the data discipline the CSV wins**, and Tshopo is carried at its CSV level.
It is 2.4 % of the national block, so the published numbers barely notice either way — but the
disagreement is recorded rather than smoothed over.

### 4.5 The level estimator, with arithmetic

`LEVEL_BLOCKS = 6`, `LEVEL_LAMBDA = 0.50` — the backtest winner of §3. Weights, newest first:
0.5079, 0.2540, 0.1270, 0.0635, 0.0317, 0.0159. Older blocks are detrended forward at the carried
rate (−0.0024/week), which moves the answer by 0.2 % and is kept only so a clean log-linear run
would evaluate to its own last block.

```
ln 456 = 6.12249   ln 453 = 6.11589   ln 503 = 6.22059
ln 509 = 6.23245   ln 477 = 6.16752   ln 434 = 6.07304

0.5079×6.12249 + 0.2540×(6.11589+0.0024) + 0.1270×(6.22059+0.0048)
 + 0.0635×(6.23245+0.0072) + 0.0317×(6.16752+0.0096) + 0.0159×(6.07304+0.0120)
= 6.13886                                   →  exp = 463.46 cases/week
```

**LEVEL = 463.46**, which is **101.6 %** of the anchor week's 456 and sits inside the tight cluster
of national level estimators: anchor week 456.0, 14-day pace 454.5, 21-day pace 470.7, 28-day pace
480.3, 3-block log-linear 447.6, 4-block 449.3, 6-block 473.9, 8-block 486.4, 10-block 459.4.

The **rate** is the mean of seven national slope estimators, shrunk by 0.15:

| estimator | slope / week |
|---|---|
| 3-block log-linear | −0.04905 |
| 4-block log-linear | −0.04346 |
| 6-block log-linear | +0.00230 |
| 8-block log-linear | +0.01494 |
| 14-day pace (909 vs 1,012) | −0.05367 |
| 21-day pace (1,412 vs 1,420) | −0.00188 |
| 28-day pace (1,921 vs 1,783) | +0.01864 |
| **mean r̂** | **−0.01603** |
| **× RATE_SHRINK 0.15 → carried rate** | **−0.00240** |

The spread of the estimators — from −5.4 % to +1.9 % per week on the same seven weeks of the same
series — is the quantitative statement that this series does not contain a direction.

`SIGMA_LEVEL` is **derived, not chosen**: residual sd of ln(block) about the EWMA level is 0.0597,
the EWMA's effective sample size is 1/Σw² = 2.908, so the level's standard error is
0.0597/√2.908 = **0.0350**.

---

## 5. Intervention effects inside the window — assessed, and excluded from the central path

**Pharmaceutical — excluded.** `pharma_summary.json` describes an Ervebo campaign aimed at
frontline providers, not population or ring vaccination at scale, running at 15–23 % of its own
targets and affected by intermittent vaccine availability. The in-repo screened research adds that
on 2 November WHO expert groups recommended adding two Bundibugyo-specific candidates (ChAdOx1 with
the Serum Institute of India; Moderna's mRNA-1469) to the INRB-led TUMAINI trial, that Congolese
regulatory approval was still required, and that **results are expected in early 2027** — after
this window (Al Jazeera 4 November 2026; Radio Okapi 6 November 2026, both via
`data/web_research/effectiveness_summary.json`). Outlook India (16 November 2026) reports North
Kivu holding **247 doses** with 10,000 more urgently requested, unverified and contradicted by an
earlier provincial briefing. Nothing here can bend a national reported-case curve inside four
weeks. **No pharmaceutical effect in the central path.**

**Non-pharmaceutical — excluded, and the direction is down not up.** North Kivu ring opening ran
2/17 (11.8 %) on 10 Nov, 12/31 (38.7 %) on 12 Nov, 7/21 (33.3 %) on 13 Nov and 8/30 (26.7 %) on
14 Nov, against 56–67 % a week earlier, with "a marked deficit in the direct provision of household
decontamination kits" and 7 of the 42 households of 11 November's confirmed cases decontaminated.
Nationally, 16 of 20 priority health establishments have no functional triage zone and 17 of 20 no
water supply over 72 hours (11–13 Nov). **No NPI improvement in the central path.**

**One genuine candidate for improvement, and why it is still excluded.** On 11 November the Health
Minister told the National Assembly that provider strikes are slowing the response, that the
government will now **pay response workers directly**, and that staff records will be digitised
(Actualite.cd 14 November 2026; corroborated by Al Jazeera 15 November and L'Economiste Maghrébin
16 November, all via `data/web_research/other_findings_summary.json`). A real settlement of the
strikes would raise reported counts, not lower them, by restoring notification. But no outlet gives
a start date, a budget, a coverage target or a payment schedule, and none reports that striking
providers accepted; and on 13 November INSP still records the Kasenyi treatment-centre providers on
strike. So it does not enter the central path. It is one of the reasons A6 is allowed to **decay**
across the window rather than persist.

---

## 6. Named reporting artefacts

None of A1–A7 moves the published median (§7.3); they shape the distribution around it. A8 and A9
are upper-tail mechanisms.

| | artefact | probability | effect | in-repo basis |
|---|---|---|---|---|
| **A1** | transient reporting suppression, not given back | 0.30 per block | ×U(0.82, 0.97) | strikes in four provinces over unpaid salaries (8 Nov); September salaries unpaid in Ituri and Haut-Uélé, North Kivu three months in arrears (9 Nov) |
| **A2** | additive backlog / harmonisation lump | 0.05 per block | +U(60, 320) cases, ×(236/369) of that in deaths | the one unambiguous lump in the series, 22 Jul 2026 (ΔC = 369, ΔD = 236) |
| **A3** | persistent **detection** catch-up | **0.10** per block (was 0.07) | ×U(1.03, 1.15), persists | laboratory throughput stepped up 28.7 % in the anchor week; a further step converts into cases |
| **A4** | persistent **ascertainment** catch-up | **0.10** per block (was 0.05) | ×U(1.03, 1.15), persists | isolation pool 1,015 → 1,221 (+20 %), with 1,676/1,538/1,055/1,681 on 11–14 Nov |
| **A5** | reporting-calendar slippage | **0.08** per boundary (was 0.12) | moves one reporting day's counts into the next block; applied into +1 and out of +4 | the anchor week has **all seven** reporting days and narrative = CSV exactly; the 2 Nov hole is 12 days behind |
| **A6** | **Ituri responder-pay strike**, through Ituri's 53.5 % share | 0.60, continuing at 0.50 into +2 and 0.30 into +3 | ×U(0.86, 1.00) on the Ituri share, decaying | Kasenyi treatment-centre providers on strike 8, 9, 11, 12 and 13 Nov; IPC disrupted at Tchomia 8–11 Nov; four Nia-Nia control points idle on two months' arrears; three epicentre control points (Base Yedi, Pont Shari, Bavamazuwa 2) struck on 12 Nov over unpaid September–October bonuses |
| **A7** | Kisangani laboratory constraint, through Tshopo's 2.4 % share | **0.25** (was 0.45), continuing at 0.30 | ×U(0.70, 1.00) on the Tshopo share | Tshopo printed **11** confirmations in the anchor week against 2.4 the week before: the stock-out evidently eased. At a 2.4 % share this is now immaterial either way |
| **A8** | **control degradation** (upward, +2…+4 only) | 0.25 | ×U(1.03, 1.20) at +2, compounding to the powers 1.5 and 1.9 at +3 and +4; one draw per path | NK ring opening collapsed to 11.8–38.7 %; ADF killed at Mabalako (44 bodies counted) and attempted to set fire to the Beni treatment centre, Aloya massacres caused suspects and contacts to be lost to follow-up (8 Nov); the Mabitane health centre at Lolwa was burnt down (9 Nov); >80 attacks on health services verified by WHO in six months. **Held at last round's size** because contact follow-up recovered to ~83 % (§4.3) |
| **A9** | **NEW — geographic frontier re-opening** (upward, additive, +2…+4) | 0.15 | +U(5, 35) cases per block, one draw per path | Nord-Ubangi notified its first confirmation of this window on 10 Nov with facility IPC scorecards of 16.1 %, 19.4 %, 22.5 % and 37.9 % and "insufficiency of communication credit for contact follow-up and active case finding" (14 Nov); UNHCR notified the repatriation of **1,003 refugees** from Burundi into South Kivu on 12 Nov, "a mass return through a province whose points of entry have no isolation capacity"; strikes, payment delays and insecurity listed as causes of non-functional points of entry nationally on 11–13 Nov |

A8 and A9 live almost entirely in the upper half of the fan: at a 25 % and 15 % path probability
neither can move a median.

---

## 7. The central path, with arithmetic

### 7.1 Structure

A single national component carries an instantaneous weekly rate λ and a log growth rate r that
damps geometrically, r ← r·φ per week (φ = 0.90). A block of *d* days contributes

&nbsp;&nbsp;&nbsp;&nbsp;`block = λ · (exp(r·d/7) − 1)/r · DOW(d)`

`HALFWEEK_CALIBRATION` converts the observed weekly **total** L into the instantaneous rate at the
end of that week, λ = L / ((1 − e^(−r))/r), so integrating the rate back over the week reproduces L.
Here λ₀ = 463.46 / 1.00120 = **462.91/week**.

### 7.2 The day-of-week term

Factors from a 35-day window, renormalised to mean exactly 1 over the seven weekdays (Sunday
first): **1.213, 1.0788, 0.944, 1.0584, 0.9272, 0.9535, 0.8252** (n = 5, 4, 4, 5, 5, 5, 5). Each
rests on four or five observations, so the block multiplier is shrunk **halfway** to 1.

The +1 block runs Sun 15 Nov → Sun 22 Nov, i.e. Sun, Mon, Tue, Wed, Thu, Fri, Sat, **Sun**:

```
mean(1.213, 1.0788, 0.944, 1.0584, 0.9272, 0.9535, 0.8252, 1.213) = 8.2131/8 = 1.02664
shrunk:  1 + 0.50 × 0.02664 = 1.01331
```

The +2…+4 blocks are full weeks and get exactly **1.000**.

### 7.3 The resulting path

| block | days | arithmetic | **central new cases** | weekly-equivalent |
|---|---|---|---|---|
| +1 | 8 | 462.91 × (e^(−0.00240×8/7) − 1)/(−0.00240) × 1.01331 | **535.3** | 468.4 |
| +2 | 7 | λ and r advanced one block, integrated over 7 days | **461.1** | 461.1 |
| +3 | 7 | ″ | **460.2** | 460.2 |
| +4 | 7 | ″ | **459.4** | 459.4 |

Against the anchor week's 456, the weekly-equivalent central path is **+2.7 %, +1.1 %, +0.9 %,
+0.7 %** — flat, with the small positive offset being the EWMA's mean reversion toward the 503 and
509 of late October, not a growth assertion.

**Why the published medians sit 0.9–2.1 % above this path.** The published medians are 540, 470,
469, 469 against a central path of 535.3, 461.1, 460.2, 459.4 — ratios 1.009, 1.019, 1.019, 1.021.
That gap is **entirely A2 and A5**, which are applied after the re-centring step: A5 moves one
reporting day of the anchor week into +1 on 8 % of paths, and A2 adds an occasional lump.

**On re-centring, which had to be re-argued this round.** `RECENTRE_TO_CENTRAL_PATH = True` forces
the simulated median onto the deterministic path. §2.2 is an argument *against* it — the recent
rounds' medians landed below the outcome. I ran it both ways. With re-centring **off**, the
simulated median runs 0.964 / 1.031 / 1.068 / 1.082 of the central path and the published
weekly-equivalent median would **rise** 452 → 475 → 491 → 497 across the window. That is not
evidence of growth; it is the model's own one-sided-up mechanisms leaking into the median. A3 and
A4 are ratchets — a 10 % chance per block of a permanent ×1.03…1.15 step with no way back — so by
+4 about a third of paths carry at least one. Worse, the downward artefacts are **double-counted**
against the level: LEVEL is an EWMA of blocks that were themselves printed under strike conditions,
so A1's and A6's average effect is already inside it. Re-centring is the correction for that double
count. The record's low bias is therefore answered **in the central path** — flat instead of
−2.08 %/week — and not by letting artefact skew push the median. The skew is not discarded; it
reappears as a fatter right tail, which is where a control-degradation story belongs.

---

## 8. Deaths

### 8.1 κ, decided by backtest

κ = confirmed deaths per confirmed case in the **same** Saturday-ending block. Ten estimators,
walk-forward, one block ahead, 15 scorable blocks (`..._kappacheck.py`):

| estimator | rms log error | mean abs log error | bias | value now |
|---|---|---|---|---|
| **mean4** | **0.0728** | 0.0653 | +0.0006 | **0.52348** |
| all | 0.0733 | **0.0623** | +0.0010 | 0.5077 |
| ewma(0.35) | 0.0763 | 0.0677 | +0.0050 | 0.5150 |
| mean2 | 0.0764 | 0.0655 | +0.0045 | 0.5115 |
| pooled6 | 0.0764 | 0.0664 | −0.0028 | 0.5134 |
| mean3 | 0.0774 | 0.0674 | +0.0016 | 0.5146 |
| mean6 *(last round's choice)* | 0.0776 | 0.0675 | +0.0006 | 0.5129 |
| published_hedge | 0.0838 | 0.0713 | +0.0050 | 0.5251 |
| mean8 | 0.0847 | 0.0735 | +0.0007 | 0.5044 |
| last | 0.0998 | 0.0876 | +0.0104 | 0.5373 |

The **selection rule is unchanged** (lowest rms log error) — it picks `mean4` this round only
because the field re-ordered after the anchor week printed κ = 0.5373. **κ = 0.52348.**

Honesty about the margin: `mean4` beats `all` by 0.7 % on rms and loses to it by 4.8 % on mean
absolute error, over 15 tests. The two differ by 3.1 % in value (0.5235 vs 0.5077), which is 0.5 %
of cumulative deaths at +4 (§11). This is the least well-identified judgement in the forecast, and
it is the reason the deaths fan is uniformly wider than the cases fan.

The weekly κ series: 0.5104, 0.4689, 0.5034, 0.4746, 0.5114, 0.4465, 0.5115, 0.4717, 0.5501,
0.5209, 0.4857, **0.5373**. One-block-ahead log churn 0.1134; sd of the log *level* over the last
eight blocks only **0.0649**. κ is strongly mean-reverting, so the churn is split: a common level
draw at sd 0.0649 and a per-block random walk at sd 0.050, truncated to (0.34, 0.70), which
contains all 21 observed blocks. Carrying the whole churn as a walk would give κ a four-block sd of
0.20, three times its observed level dispersion.

### 8.2 The lag, derived from the community-death share

Community deaths confirmed by post-mortem swab are notified as a case and as a death on the **same**
day; only treatment-centre deaths lag. Weekly share from the INSP national sentence:

| week ending | days | community | treatment centre | share |
|---|---|---|---|---|
| 2026-10-24 | 2 | 31 | 10 | 0.756 |
| 2026-10-31 | 7 | 148 | 70 | 0.679 |
| 2026-11-07 | 4 | 64 | 36 | 0.640 |
| **2026-11-14** | **7** | **146** | **99** | **0.596** |

A steady fall, so the effective lag is lengthening. The weights are **derived** from it:

```
LAG_W_CURRENT = community_share + (1 − community_share) × SAME_BLOCK_CENTRE_FRACTION
              = 0.5959 + 0.4041 × 0.40 = 0.7576        LAG_W_PREV = 0.2424
```

`SAME_BLOCK_CENTRE_FRACTION = 0.40` is the share of treatment-centre deaths whose case was
confirmed inside the same block; 0.40 reproduces the 0.78/0.22 split the previous round used at a
community share of 0.640, so the weights move with the data rather than with a new judgement. The
sensitivity run shows the extremes (0.0 and 1.0) move cumulative deaths at +4 by **less than 0.1 %**.

### 8.3 The central death path

`deaths_h = κ · (0.7576 · weekly_h + 0.2424 · weekly_{h−1}) · days_h/7`, with weekly_{−1} = 456.

| block | arithmetic | **central new deaths** |
|---|---|---|
| +1 | 0.52348 × (0.7576×468.42 + 0.2424×456) × 8/7 = 0.52348 × 465.40 × 1.1429 | **278.4** |
| +2 | 0.52348 × (0.7576×461.14 + 0.2424×468.42) × 1 | **242.3** |
| +3 | 0.52348 × (0.7576×460.21 + 0.2424×461.14) × 1 | **241.0** |
| +4 | 0.52348 × (0.7576×459.37 + 0.2424×460.21) × 1 | **240.6** |

Published medians 281, 248, 248, 248 are 0.9–3.1 % above these (A2/A5 plus the small convexity of
the κ walk). Implied cumulative CFR moves 0.4895 → 0.4909 → 0.4923 → 0.4940 → **0.4958**, a drift
of 0.6 points across the window, consistent with κ = 0.523 sitting above the cumulative ratio.

### 8.4 Assessed and **not** carried: a provincial case-mix term

The in-repo funnel-plot preprint of 13 November (§0.2) gives province-summed CFR of 58.5 % in North
Kivu against 38.3 % in Ituri, which is a large, statistically clear difference and would make
national κ a function of the provincial mix. Test it on the anchor week: North Kivu's share **fell**
from 47.8 % to 35.7 % and Ituri's **rose** from 45.7 % to 53.5 %, so a mix term predicts κ should
have **fallen**. It rose, 0.4857 → 0.5373. The mix argument does not survive the weekly data — the
same verdict as last round, now against a published CFR estimate rather than a cumulative ratio.
**No mix term is added.**

---

## 9. Dependence across horizons, and how the bands widen

All sixteen rows come from **one** simulation of 400,000 joint paths (seed 20261117). On every path
`cumulative_h = 11,376 (or 5,568) + Σ_{j≤h} new_j`; the CSV reports the marginal quantiles of that
single joint distribution. Quantiles do not add, which is why only at +1 does
`cumulative = anchor + new` quantile by quantile — and the code enforces that identity exactly, by
constructing the +1 cumulative row as `anchor + the +1 new row`.

**Shared across horizons** (and so making the cumulative fan narrower than four independent blocks
would be): the national rate draw and its damping, the national level draw, the persistent
catch-ups A3/A4, the κ level and its random walk, the A6/A7 strike-and-laboratory states, and the
single per-path draws of A8 and A9.
**Independent across horizons:** the per-block process noise and the per-block A1/A2/A5 draws.

### 9.1 The width targets are computed, not typed

```
target_h = sqrt( 0.50 × recent_h²  +  0.50 × all_h² ) ,  with a minimum step of 0.025
```

* `all_h` — rms log error of the published median over the **whole** record of this task:
  **0.190 / 0.271 / 0.286 / 0.336** (n = 34 / 32 / 30 / 28). It spans the July–September
  growth-and-transition regime as well as the plateau.
* `recent_h` — the same over the **last eight scored +1s and the last six rounds at +2…+4**, with
  the mean log ratio removed: **0.135 / 0.138 / 0.192 / 0.121**. The bias is removed because the
  bias *was* this model family projecting declines that did not arrive, and that is precisely what
  this round has changed; leaving it in would charge this round for a mistake it has corrected.

| h | all record | recent, de-biased | **target** | achieved, cases | achieved, deaths |
|---|---|---|---|---|---|
| +1 | 0.190 | 0.135 | **0.165** | 0.175 | 0.191 |
| +2 | 0.271 | 0.138 | **0.215** | 0.206 | 0.230 |
| +3 | 0.286 | 0.192 | **0.244** | 0.239 | 0.264 |
| +4 | 0.336 | 0.121 | **0.269** | 0.273 | 0.298 |

The minimum step binds only at +4, where the recent sample (n = 8) happened to be unusually tight;
without it the fan would have narrowed from +3 to +4, which no mechanism supports.

Two scalars — one on the rate dispersion (which compounds with horizon) and one on the per-block
process noise (which does not) — are solved against this vector by three probe runs, because the
marginal log-variance is very nearly additive in its sources. Solution: **rate_scale 0.5009,
noise_scale 1.3459**. The implied effective per-block noise is 0.085 × 1.346 = **0.114 per week**,
which is almost exactly the 0.112 one-block-ahead rms of the best estimator in §3 — an independent
confirmation that the block-noise component is right. The rate dispersion is halved, which is where
the narrowing comes from.

**So the bands are 13 % / 19 % / 23 % / 26 % narrower than last round's**, because the scored
record says the last six rounds' 90 % intervals covered **100 %** of outcomes at every horizon
against a nominal 90 %, and because the series has been a plateau for nine blocks in which the best
estimator achieves 0.08–0.12. Half the variance is still taken from the cross-regime record, which
is what protects against a turn or a re-acceleration that the plateau estimate cannot see.

**Why the bands widen with horizon:** (i) the rate draw integrates over more weeks, (ii)
independent block noise accumulates, (iii) A8 adds a compounding right tail at +2…+4 and A9 an
additive one, (iv) κ's random walk adds to deaths. Deaths are uniformly wider than cases because
they inherit the whole case distribution and add κ's level and walk on top. The +1 band is wider
relative to its horizon than it would otherwise be because that block is **eight days, not seven**,
and because it sits inside an active strike (A6) whose size is genuinely unknown.

---

## 10. The forecast

**New confirmed cases** (+1 covers 8 days, +2…+4 cover 7)

| h | date | lo90 | lo70 | lo50 | lo30 | **median** | hi30 | hi50 | hi70 | hi90 |
|---|---|---|---|---|---|---|---|---|---|---|
| +1 | 2026-11-22 | 409 | 453 | 482 | 506 | **540** | 577 | 606 | 646 | 726 |
| +2 | 2026-11-29 | 339 | 383 | 411 | 435 | **470** | 508 | 539 | 582 | 669 |
| +3 | 2026-12-06 | 322 | 369 | 401 | 429 | **469** | 514 | 552 | 605 | 708 |
| +4 | 2026-12-13 | 305 | 357 | 392 | 423 | **469** | 521 | 566 | 628 | 749 |

**Cumulative confirmed cases** (anchor 11,376)

| h | date | lo90 | lo50 | **median** | hi50 | hi90 |
|---|---|---|---|---|---|---|
| +1 | 2026-11-22 | 11,785 | 11,858 | **11,916** | 11,982 | 12,102 |
| +2 | 2026-11-29 | 12,181 | 12,299 | **12,394** | 12,501 | 12,685 |
| +3 | 2026-12-06 | 12,553 | 12,729 | **12,872** | 13,036 | 13,309 |
| +4 | 2026-12-13 | 12,900 | 13,147 | **13,349** | 13,584 | 13,987 |

**New confirmed deaths**

| h | date | lo90 | lo70 | lo50 | lo30 | **median** | hi30 | hi50 | hi70 | hi90 |
|---|---|---|---|---|---|---|---|---|---|---|
| +1 | 2026-11-22 | 217 | 239 | 253 | 265 | **281** | 299 | 314 | 336 | 394 |
| +2 | 2026-11-29 | 180 | 202 | 217 | 230 | **248** | 269 | 286 | 311 | 376 |
| +3 | 2026-12-06 | 169 | 194 | 211 | 226 | **248** | 273 | 294 | 325 | 401 |
| +4 | 2026-12-13 | 159 | 187 | 206 | 223 | **248** | 277 | 303 | 340 | 426 |

**Cumulative confirmed deaths** (anchor 5,568)

| h | date | lo90 | lo50 | **median** | hi50 | hi90 |
|---|---|---|---|---|---|---|
| +1 | 2026-11-22 | 5,785 | 5,821 | **5,849** | 5,882 | 5,962 |
| +2 | 2026-11-29 | 5,982 | 6,048 | **6,102** | 6,168 | 6,322 |
| +3 | 2026-12-06 | 6,171 | 6,273 | **6,359** | 6,464 | 6,666 |
| +4 | 2026-12-13 | 6,349 | 6,494 | **6,618** | 6,767 | 7,030 |

The full ladder (10 %…90 % central intervals) is in the CSV.

**In words.** The median says the DRC keeps reporting a little under **470 confirmed cases and
about 248 confirmed deaths a week** through mid-December — essentially the anchor week's 456 and
245, with no turning point asserted in either direction. That is within WHO's own public
description of "up to 500 new cases still reported weekly" (16 November) and sits between the CDC's
Scenario B and Scenario C, which is where the published evidence sits. The 90 % interval for the
week ending 13 December runs from **305** cases (33 % below the anchor week — a decline this series
has not sustained for four consecutive weeks) to **749** (64 % above it: the A8/A9 world, in which
the collapse in North Kivu ring opening, the ADF violence and the newly affected provinces convert
into reported cases).

---

## 11. Sensitivity — how far the answer moves under each alternative judgement

From `..._sensitivity.json`. Deterministic central cumulative at +4 under the published settings:
**13,292 cases / 6,570 deaths**.

| alternative judgement | +4 cum cases | +4 cum deaths |
|---|---|---|
| **published** | **13,292** | **6,570** |
| `RATE_SHRINK = 0.00` — the backtest's pooled optimum, no trend at all | 13,307 (+0.1 %) | 6,578 |
| `RATE_SHRINK = 0.30` | 13,277 (−0.1 %) | 6,563 |
| `RATE_SHRINK = 0.45` — what last round's shrinkages amounted to | 13,262 (−0.2 %) | 6,556 |
| `RATE_SHRINK = 1.00` — full trend extrapolation | 13,208 (−0.6 %) | 6,530 |
| `LEVEL_BLOCKS = 1` — persistence, the anchor week alone | 13,261 (−0.2 %) | 6,555 |
| `LEVEL_BLOCKS = 4` / `= 8` | 13,293 / 13,291 | 6,571 / 6,570 |
| `LEVEL_LAMBDA = 0.35` / `= 0.65` | 13,305 / 13,277 | 6,577 / 6,563 |
| `PHI = 1.00` / `= 0.75` | 13,291 / 13,293 | 6,570 / 6,571 |
| `HALFWEEK_CALIBRATION = False` | 13,294 | 6,572 |
| no day-of-week term / raw unshrunk factors | 13,285 / 13,299 | 6,567 / 6,574 |
| κ = `all` (0.5077, lowest mean-abs-error) | 13,292 | **6,540 (−0.5 %)** |
| κ = `mean6` (0.5129, last round's choice) | 13,292 | 6,550 (−0.3 %) |
| κ = `last` (0.5373, the anchor week alone) | 13,292 | **6,597 (+0.4 %)** |
| lag 0.0 / 1.0 (both extremes of `SAME_BLOCK_CENTRE_FRACTION`) | 13,292 | 6,570 / 6,571 |
| **all of the 2026-11-10 round's conventions together** | **13,262 (−0.2 %)** | **6,536 (−0.5 %)** |

The central path is extraordinarily insensitive: the full span across every alternative is
**13,208–13,307 cases (±0.4 %)** and **6,530–6,597 deaths (±0.5 %)**. That is reassuring about the
**level** — it is pinned by the data, and none of these knobs is where the real uncertainty lives.
Note in particular that `RATE_SHRINK` barely matters *today* precisely because r̂ is already near
zero; it mattered enormously last round, when r̂ was −0.105 in Ituri. The lesson is about the
method, not about this week's number.

The real uncertainty is in the **spread** and in the **median convention**, where the choices bite:

| spread scenario | +1 lo5–med–hi95 | +4 lo5–med–hi95 | log sd |
|---|---|---|---|
| **published** (50/50 variance blend) | 409–540–726 | **304–469–751** | 0.174 / 0.206 / 0.240 / 0.274 |
| `WIDTH_RECENT_WEIGHT = 0.00` — whole record only (the previous rounds' basis) | 391–541–756 | 269–470–835 | 0.199 / 0.244 / 0.295 / 0.344 |
| `WIDTH_RECENT_WEIGHT = 0.25` | 395–541–749 | 289–469–786 | 0.194 / 0.227 / 0.266 / 0.305 |
| `WIDTH_RECENT_WEIGHT = 0.75` | 426–539–696 | 320–468–723 | 0.150 / 0.184 / 0.216 / 0.248 |
| `WIDTH_RECENT_WEIGHT = 1.00` — recent plateau record only | 439–539–674 | 338–468–695 | 0.132 / 0.165 / 0.192 / 0.219 |
| `WIDTH_CALIBRATION = False` — untuned prior dispersions | 405–540–733 | 240–471–925 | 0.180 / 0.261 / 0.338 / 0.410 |
| `RECENTRE_TO_CENTRAL_PATH = False` | 391–**516**–695 | 322–**497**–795 | unchanged |
| `A8_P = 0.00` / `A8_P = 0.50` | 408–540–726 / 409–540–725 | 301–469–742 / 304–469–747 | unchanged |
| `A9_P = 0.00` | 409–540–726 | 303–466–747 | unchanged |
| `A3_P`/`A4_P` back to 0.07/0.05 | 409–540–723 | 304–469–750 | unchanged |

Two things worth saying plainly. First, the **width blend is the biggest single judgement in this
forecast**: it moves the +4 90 % interval from 269–835 to 338–695, a factor of 1.6 in width.
Second, once the width is pinned by calibration, the artefact **probabilities reshape the fan but
do not resize it** — doubling A8 moves the +4 95th percentile from 742 to 747, because the
calibration re-solves the two scalars to hit the same target. That is honest about what A8 and A9
do: they decide *where* the tail mass sits, not how much there is.

---

## 12. Where the data were too thin for a defensible forecast

* **The direction of the national trend.** Seven slope estimators on the same series run from
  −5.4 % to +1.9 % per week, the lag-1 autocorrelation of the weekly log change is −0.204, and the
  best estimator of the next four blocks carries no trend at all. **This forecast does not know
  which way the curve is going**, and says so by publishing a flat median with a fan wide enough to
  contain both a sustained decline and a re-acceleration.
* **The provincial decomposition.** It is now used for nothing but artefact targeting, and that is
  as far as it should be pushed. Ituri's "unanimous three-estimator decline" of one week ago became
  +17.8 % the next week; every province's weekly change keeps its sign 2 times in 4. The week
  ending 2026-11-07 still rests on six of seven narrative days rescaled by 1.2112.
* **κ.** `mean4` (0.5235) and `all` (0.5077) are separated by 0.7 % of rms over 15 tests and point
  3.1 % apart. I carry the rms winner because that is the standing rule, but this is a coin-toss
  margin and it is the largest single driver of the deaths numbers.
* **Whether the anchor week's testing step-up persists.** The 28.7 % jump in samples analysed rests
  on four parsed days against four in the week before. If it is a one-off reporting change rather
  than real capacity, the dilution arithmetic of §4.1 is weaker than it looks. A3 carries the
  upside; nothing carries a downside, because a reversal would show up as the plateau continuing.
* **Tshopo and "Other".** Blocks of 11 and 1 are not a series, and the incident manager's public
  statement about Tshopo directly contradicts the series (§4.4). Both are carried at CSV level with
  artefacts rather than projected.
* **The direct-payment announcement.** A real end to the provider strikes would *raise* reported
  counts by restoring notification. There is no start date, budget or schedule, and INSP still
  recorded the Kasenyi strike on 13 November, so it is not in the central path at all — only in
  A6's decay.
* **Mobility data.** `data/raw/bdbv2026_mobility_data/` was read; its newest layers (Flowminder
  relocations to April 2026, IOM DTM Ituri round 14 of January 2026, static point-of-entry
  passenger counts) predate this phase of the outbreak by six months or more. The Science report of
  12 November uses mobility for the **early** spatial expansion of 10 May – 1 June 2026, which is
  not this window. There is no defensible way to map any of it onto *reported confirmed counts*
  four weeks ahead, and nothing from it enters the model.
* **Not forecast here at all:** true incidence, under-ascertainment, whether the curve has turned,
  and spread to other provinces or countries. This file is about reported confirmed counts in DRC.

---

## 13. Self-check

`..._validate.py` re-reads the published CSV and the raw series independently of the model and
confirms:

* the anchor re-derives from the CSV as **2026-11-14, 11,376 cases / 5,568 deaths**;
* **16 rows**, header byte-for-byte equal to the required schema, `country` = DRC on every row;
* all four horizon dates are **Sundays**, with `days_from_anchor` = 8 / 15 / 22 / 29 consistent with
  the dates; `new` at +1 covers the **8-day** bridging interval and 7 days at +2…+4;
* every value is a **non-negative integer** and every row's 19 quantiles are **ascending**
  (lo90 ≤ lo80 ≤ … ≤ median ≤ … ≤ hi90);
* `+1 cumulative = anchor + +1 new` at **every one of the 19 quantile levels**, for both metrics;
* cumulative quantiles are **≥ anchor** and **non-decreasing across horizons** at every level;
* implied cumulative CFR 0.4909 → 0.4923 → 0.4940 → 0.4958 against an anchor of 0.4895;
* published median ÷ central path: cases 1.009 / 1.019 / 1.019 / 1.021, deaths 1.009 / 1.023 /
  1.029 / 1.031 — the A2/A5 premium of §7.3 and nothing else.

`ALL CHECKS PASSED`.
