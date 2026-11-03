# Four-week-ahead reported-numbers forecast — 2026 Bundibugyo virus disease outbreak, DR Congo

**forecast_date** 2026-11-03 · **information cutoff** 2026-11-03T00:00Z (pipeline issue time) · **country** DRC only
**Output** `forecasts/numbers/2026-11-03_full.csv` (16 rows: cases/deaths × new/cumulative × +1…+4)

This forecast is about **reported confirmed counts only** — the two national series
`national_cumulative_confirmed_cases` and `national_cumulative_confirmed_deaths` in
`data/processed/DRC_numerical_data_daily.csv`. It says nothing about true incidence, about
under-ascertainment, about spillover to other countries, or about whether the epidemic curve has
formally turned. Those are the subjects of the other forecasts in this repository.

**Every current-outbreak figure in this document comes from a file in this repository.** Two web
sources are cited, both only as external cross-checks or methodological context, and neither
supplied a number used in the model (§0.1).

**Scripts — every CSV value is produced by these; none is typed in** (run with `/usr/bin/python3 -I`,
which carries numpy):

| file | role |
|---|---|
| `reasoning/code/2026-11-03_numbers-forecast-full_fit.py` | reads the in-repo series and summaries; derives the anchor, the horizons, the Saturday-ending weekly blocks, the provincial daily/weekly splits (parsed from the in-repo INSP SitRep narrative and validated day-by-day against the CSV), the national laboratory denominators, the isolation pool, the day-of-week factors; scores every past round against what has since been observed; writes the frame |
| `reasoning/code/2026-11-03_numbers-forecast-full_frame.json` | the frame — the only source of outbreak numbers the model consumes |
| `reasoning/code/2026-11-03_numbers-forecast-full_kappacheck.py` | walk-forward backtest of **nine** estimators of the case-fatality ratio κ; decides the death forecast's centre empirically |
| `reasoning/code/2026-11-03_numbers-forecast-full_kappacheck.json` | its output |
| `reasoning/code/2026-11-03_numbers-forecast-full_model.py` | the joint predictive simulation and the CSV writer |
| `reasoning/code/2026-11-03_numbers-forecast-full_sim.json` | parameters, deterministic central path, re-centring factors, the 16 rows |
| `reasoning/code/2026-11-03_numbers-forecast-full_sensitivity.py` | how far the central path moves under each alternative setting of every named judgement call, plus a structure-free national cross-check |
| `reasoning/code/2026-11-03_numbers-forecast-full_sensitivity.json` | its output |
| `reasoning/code/2026-11-03_numbers-forecast-full_validate.py` | independent re-derivation from the raw series, the full self-check, the central-path arithmetic recomputed from the parameters alone (**862 checks, 0 failures — VALIDATION PASS**) |

---

## 0. Sources

### 0.1 In repository (the only source of current-outbreak counts)

| file | what was taken from it |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | **every** case and death count: the anchor, all weekly blocks, all trailing paces, the day-of-week factors, the suspected-in-isolation pool. Series runs 2026-05-14 → **2026-10-31**. |
| `data/spread-summaries/spread_summary.json` | the INSP SitRep narrative: daily provincial splits of confirmed cases and of confirmed deaths (community vs treatment-centre), SitRep n°157 – n°170, i.e. reporting days 18–31 Oct |
| `data/context-summaries/context_summary.json` | national laboratory denominators and positivity; contact-follow-up rates; bed occupancy; alert investigation; strike and supply reports |
| `data/npi-summaries/npi_summary.json`, `data/pharma-summaries/pharma_summary.json` | the intervention assessment in §5 |
| `data/web_research/flexible_summary.json` | the Tumaini vaccine platform trial record used in §5 (institutional context only) |
| `data/processed/README_bdbv2026_mobility_data.md`, `data/raw/bdbv2026_mobility_data/` | read and **not used numerically**: every mobility dataset is static or ends in April 2026 (OSRM routing March 2026; IOM DTM weekly to 2025-12-22; Flowminder relocations to 2026-04; short-trip cohorts to 2026-06-08). The README itself says the static matrices "contribute model structure, not temporal signal". Nothing in them moves a four-week national reported-count forecast, so no mobility term is carried. |
| `forecasts/numbers/*.csv`, `reasoning/2026-10-27_numbers-forecast-full.md` + its code | the previous rounds, scored in §2. Treated as a prior, not copied. |

There is no `prior_forecasts/` mount in this checkout; the previous rounds were taken from
`forecasts/numbers/` in the repository itself.

### 0.2 Web (cross-check and method only — no model input)

* **ECDC, "Ebola disease outbreak caused by Bundibugyo virus – Multi-country – 2026"**,
  <https://www.ecdc.europa.eu/en/public-health-events/2026-EIP-00026>, update of 30 October 2026,
  accessed 2026-11-03. Reports **10,274 confirmed cases and 4,992 deaths** for DRC on the data of
  28 October 2026. The in-repo CSV row for 2026-10-28 is **10,274 / 4,992** — an **exact match on
  both metrics**, confirming the repository series is the same series the international bulletins
  publish. *No disagreement with the DRC series was found.*
* Two searches for a published four-week projection of this outbreak (WHO/ECDC/Africa CDC and the
  modelling literature) returned **none for the November 2026 window**; the only modelling items
  retrievable were a June 2026 WHO geographic-risk study and a preprint whose landing page returned
  HTTP 403. **No external forecast was available to anchor against**, so the benchmarks in §7.3 and
  §8.2 are internal (persistence, trailing paces, structure-free fits).

---

## 1. Anchor and horizons

`data/processed/DRC_numerical_data_daily.csv` runs to **2026-10-31**, the last date on or before the
cutoff carrying either cumulative confirmed cases or cumulative confirmed deaths. The validator
re-derives this from the raw CSV rather than trusting the frame.

| | value |
|---|---|
| **anchor_date** | **2026-10-31** (a **Saturday**) |
| **anchor cumulative confirmed cases** | **10,467** |
| **anchor cumulative confirmed deaths** | **5,103** |
| cumulative crude CFR at the anchor | **48.75 %** |

| horizon | date | days_from_anchor | block covered | block length |
|---|---|---|---|---|
| +1 | 2026-11-08 | **8** | 1 – 8 Nov inclusive | **8 days (bridging interval)** |
| +2 | 2026-11-15 | 15 | 9 – 15 Nov | 7 days |
| +3 | 2026-11-22 | 22 | 16 – 22 Nov | 7 days |
| +4 | 2026-11-29 | 29 | 23 – 29 Nov | 7 days |

The anchor falls on a **Saturday**, so the `+1` bridging interval is **8 days and carries two
Sundays** (1 Nov and 8 Nov). Sunday is much the heaviest reporting day in this series, so the block
is not day-of-week neutral; §7.3 states the correction (+1.44 %).

All weekly blocks used below are **Saturday-ending** — the anchor's own weekday, and the same
alignment as the previous round, so the boundary-shift problem that dominated last round's rate
discussion does not recur this week.

**Provenance and cross-checks.**

* **Deaths cross-check — exact.** The SitRep narrative's confirmed deaths of the day for 25–31 Oct
  are 46 + 41 + 32 + 32 + 34 + 32 + **45** = **262**, against the CSV's Saturday-ending block of
  **262**. An exact match across all seven days.
* **Cases cross-check — one day of disagreement.** The narrative's cases of the day are
  96 + 81 + 52 + **78** + 77 + 63 + 53 = **500**, against the CSV's **503**. Every day agrees with
  the CSV increment except **28 October**, where the national SitRep narrative says 78 (Ituri 40,
  Nord-Kivu 30, Haut-Uélé 6, Tshopo 2) and the CSV increment is 81. **The CSV is the reference and
  is what the forecast anchors on**; the frame carries the provincial split as *shares* of the
  narrative total and rescales them onto the CSV block (factor 503/500 = 1.0060), so the three-case
  discrepancy affects the provincial mix by well under one case per province and the national total
  not at all.
* **A missing cell in the series.** The CSV has **no confirmed-deaths value at all for
  2026-10-30** (the row exists — cases 10,414, recovered 2,803, in isolation 1,002 — but the deaths
  cell is blank). The 31 Oct row at 5,103 absorbs both days. Because every block used here is built
  from *cumulative differences* with both endpoints present, the gap biases no block; the narrative
  resolves it as 32 deaths on 30 Oct and 45 on 31 Oct, which sums to the CSV's two-day increment of
  77. It is also the direct in-repo evidence for artefact **A5** (§6).
* The earlier **7–8 October** gap (two days with no confirmed-series value at all) is still in the
  series and is why the day-of-week estimator uses single-day rows only.

---

## 2. Scoring the previous rounds, and what changed as a result

### 2.1 The 2026-10-27 round (anchor 2026-10-24: 9,964 / 4,841) — scored, and it was accurate

That round's `+1` horizon was **2026-11-01**, an 8-day block covering 25 Oct – 1 Nov. The series now
runs to 31 Oct, so **seven of its eight days are observed**. Scored on the linear projection of the
observed partial (`fit.py`, `scores`):

| metric | prev. median (8 d) | observed, 7 d | 8-day projection | prev. 50 % band | where it lands |
|---|---|---|---|---|---|
| **cases** | 574 | 503 | 503 × 8/7 = **574.9** | [496, 666] | ≈ **50th percentile** (log ratio **+0.001**) |
| **deaths** | 297 | 262 | 262 × 8/7 = **299.4** | [260, 342] | ≈ **51st percentile** (log ratio **+0.008**) |

**Both metrics landed essentially on the median.** This is the best-calibrated round in the record
(mean log ratio +0.005, rms 0.006). The two changes made last round — moving the level toward the
anchor and raising κ from 0.471 to 0.515 on backtest evidence — were both vindicated.

### 2.2 The whole record, and the trend in it

`fit.py` scores **every** past round in `forecasts/numbers/` against what has since been observed —
**108** scorable (metric × horizon) points on `new`.

| window | n | cov50 | cov90 | mean log ratio | rms log ratio |
|---|---|---|---|---|---|
| +1 only | 30 | 0.50 | 0.97 | **+0.014** | 0.198 |
| +2 only | 28 | 0.54 | 0.89 | −0.009 | 0.286 |
| +3 only | 26 | 0.50 | 1.00 | −0.014 | 0.306 |
| +4 only | 24 | 0.62 | 0.92 | −0.057 | 0.366 |
| **all** | **108** | **0.54** | **0.94** | **−0.014** | 0.290 |
| since 2026-09-01 | 68 | 0.54 | 0.97 | +0.054 | 0.272 |
| last 4 rounds | 28 | 0.64 | 1.00 | +0.183 | 0.216 |

(positive log ratio = observed **above** the median = under-forecast.)

The headline of last round was a conflict: a long-horizon high bias over the full record against a
short-run under-forecast over the last four rounds. **That conflict has now resolved, and the
resolution is the main input to this round.** Per round, mean log ratio on `new`:

| round | n | mean log ratio |
|---|---|---|
| 2026-09-22 | 8 | −0.015 |
| **2026-09-29** | 8 | **+0.398** ← forecast a continuing decline exactly at the trough |
| 2026-10-06 | 16 | +0.239 |
| 2026-10-13 | 6 | +0.142 |
| 2026-10-20 | 4 | +0.111 |
| **2026-10-27** | 2 | **+0.005** |

The under-forecast has fallen **monotonically** from +0.398 to +0.005 as successive rounds moved the
level toward the anchor. The "last 4 rounds +0.183" figure is dominated by the two oldest rounds in
that window; the newest round has no bias left. **The record no longer asks for a further upward
level correction, and none is applied.** Coverage is close to nominal (cov50 0.54 vs 0.50, cov90
0.94 vs 0.90), so the bands are **not widened** either; the two spread parameters are trimmed by
about 5 % for the specific, stated reasons in §7.2 and §9, which is a change of no practical size.

### 2.3 Five changes this round, each a named parameter in the code

| # | change | parameter | from → to | basis |
|---|---|---|---|---|
| 1 | use **four** parsed provincial weekly blocks, not three | `TREND_WEIGHTS` | (0.18, 0.27, 0.55) → **(0.08, 0.15, 0.27, 0.50)** | a fourth fully-parsed Saturday-ending provincial block is now available (week ending 31 Oct); the anchor week keeps ~half the weight because §2.1 says the level construction is not what the record asks to change |
| 2 | blend **three** rate estimators, not two | `RATE_BLEND_W` | (0.5, 0.5) → **(⅓, ⅓, ⅓)** | a 4-block OLS slope is added to the 2-block slope and the alignment-free rate; §7.2 shows the first two disagree in sign for three of the five components, which is exactly the instability the third estimator is for |
| 3 | **cut the two detection catch-up artefacts** | `A3_P`, `A4_P` | 0.16 → **0.09**, 0.07 → **0.05** | §4: the evidence that justified them last round has **reversed**. Samples analysed per day went 388 → 446 → **494 → 449**; positivity went 0.158 → 0.139 → 0.167 → **0.166**. Fewer tests at the same positivity is not detection catching up. The isolation pool also stopped rising (1,036 → 1,012). |
| 4 | **add** a laboratory supply/equipment artefact | **`A7`** (new) | — | §6: INSP for 31 Oct reports the Beni laboratory (North Kivu) signalling supply needs and the Kisangani laboratory (Tshopo) in pre-stockout with equipment out of order and power interrupted. A downward notification artefact on those two provinces only. |
| 5 | κ chosen by a **nine-estimator** backtest and set to a hedge | `KAPPA_ESTIMATOR` | blend 0.30/0.35/0.35 (0.515) → **published_hedge (0.5233)** | §8.2: the nominal winner (14-day trailing, 0.536) and last round's blend (0.511) are separated by rms 0.0717 vs 0.0741 over only 11 tests — inside sampling noise. A 50/50 hedge of the two ties the best rms **and has the lowest mean absolute log error of all nine**. |

---

## 3. What the series says

Saturday-ending weekly blocks of new confirmed cases and deaths, straight from the CSV by
cumulative differencing (`frame.json → weekly_blocks`; re-derived independently by `validate.py`):

| block ending | new confirmed cases | new confirmed deaths | κ = deaths/cases |
|---|---|---|---|
| 2026-08-29 | 527 | 269 | 0.510 |
| 2026-09-05 | 563 | 264 | 0.469 |
| 2026-09-12 | 596 | 300 | 0.503 |
| 2026-09-19 | 472 | 224 | 0.475 |
| 2026-09-26 | 395 | 202 | 0.511 |
| 2026-10-03 | 477 | 213 | 0.447 |
| 2026-10-10 | 434 | 222 | 0.512 |
| 2026-10-17 | 477 | 225 | 0.472 |
| 2026-10-24 | 509 | 280 | 0.550 |
| **2026-10-31 (anchor)** | **503** | **262** | **0.521** |

**Cases — the climb has flattened into a plateau.** The last three blocks are 477 → 509 → **503**:
the anchor week is **1.2 % below** the week before it. Log-linear fits over different windows
disagree in the familiar way, and the disagreement is the honest description of the signal:

| window | slope (log/week) | implied level at the anchor |
|---|---|---|
| last 3 blocks | **+0.0265** | 509.5 |
| last 4 blocks | +0.0508 | 517.8 |
| last 6 blocks | +0.0428 | 516.5 |
| last 8 blocks | **−0.0040** | 473.1 |
| last 10 blocks | −0.0140 | 462.2 |

Trailing paces say the same thing — positive on short windows, flat on long ones:

| window | recent | previous | implied log growth/week |
|---|---|---|---|
| 14 days | 1,012 | 911 | **+0.0526** |
| 21 days | 1,489 | 1,306 | +0.0437 |
| 28 days | 1,923 | 1,940 | **−0.0022** |

**The reading carried forward is a plateau at roughly 500–510 reported confirmed cases a week with
a slight upward drift of order 1 % per week**, because the short-window growth is driven by the
single low block of 434 in the week to 10 October and the 28-day pace is already flat. §7 does not
impose a turning point in either direction; the near-zero national rate is what the mixture
produces, not what is assumed.

**Deaths.** The anchor week's 262 is down from 280 but above the 213 / 222 / 225 run of early
October; the 14-day level is 271 a week. The within-week pattern shows no single-day dump:

| | Sun 25 | Mon 26 | Tue 27 | Wed 28 | Thu 29 | Fri 30 | Sat 31 | sum |
|---|---|---|---|---|---|---|---|---|
| new confirmed deaths (narrative) | 46 | 41 | 32 | 32 | 34 | 32 | **45** | **262** |
| of which community (post-mortem swab) | 40 | 28 | 20 | 18 | 20 | 23 | 26 | 175 |
| of which in treatment centres | 6 | 13 | 12 | 14 | 14 | 9 | 19 | 87 |
| new confirmed cases (CSV) | 96 | 81 | 52 | 81 | 77 | 63 | 53 | 503 |

Deaths ran 32–46 on every day of the week. **175 of 262 (66.8 %) were community deaths confirmed by
post-mortem swab** — reported the same day as the case — which is what fixes the case→death lag in
§8.1.

---

## 4. Is the plateau real, or is it detection? — the denominator test, which has flipped

A change in confirmed cases can come from infections or from testing. The frame parses the national
laboratory denominators out of the in-repo INSP narrative and pairs them with the CSV
(`frame.json → lab_weeks`; 3–6 reporting days parsed per week, the days INSP published a national
positivity figure):

| week ending | days parsed | samples analysed/day | positivity | confirmed cases/day (CSV) |
|---|---|---|---|---|
| 2026-10-10 | 3 | 388.3 | 0.158 | 62.0 |
| 2026-10-17 | 5 | 445.6 | 0.139 | 68.1 |
| 2026-10-24 | 4 | 494.0 | 0.167 | 72.7 |
| **2026-10-31** | **6** | **448.8** | **0.166** | **71.9** |

**This is the opposite of last round's signature.** Last round testing volume was climbing (403 →
439 → 509 samples/day on a 7-day parse) while positivity fell — detection catching up with a flat
epidemic. This round volume **fell** by about 9 % in the anchor week while positivity **held** at
0.166. Fewer tests at an unchanged positivity does not generate extra reported cases; it means
reported confirmations are being held up by testing throughput rather than pushed up by it.

Two consequences, and they point the same way:

* the upward catch-up artefacts **A3/A4 are cut** (0.16 → 0.09 and 0.07 → 0.05), because the
  mechanism they represent is not operating;
* the risk to the reported count is now weighted toward **notification failure**, which is why a new
  laboratory-constraint artefact **A7** is added in §6.

The third in-repo leading indicator agrees. Mean suspected cases in isolation, by week:
841.0 → 829.7 → 953.3 → 911.1 → 1,036.3 → **1,011.7**. The pool from which next week's confirmations
are drawn **stopped rising** in the anchor week after a sharp climb. It is still near its record
level, which is why the `+1` block is not forecast below the anchor week — but it no longer argues
for acceleration.

Against that, the **case-finding machinery remains degraded**, in both directions:

* national contact follow-up was **84.5 % (29 Oct) → 85.8 % (30 Oct) → 86.6 % (31 Oct)**, below the
  95 % threshold on every day, with Tshopo at 68.6–73.2 % and North Kivu at 79.3–81.7 %;
* Ituri covered only **15 of its 28 affected health zones (53.6 %)** with active case search on
  29, 30 and 31 October, and left 11 validated suspects uninvestigated on 31 Oct — the largest such
  gap in the country that day;
* North Kivu's treatment and transit centres stood at **88.0 % of 410 beds** on 30 Oct with **145 of
  506 patients (28.7 %) cared for outside them**, and **86 of the 99** validated suspected cases
  left uninvestigated nationally that day were in North Kivu;
* the Kasenyi treatment centre in Ituri **transmitted no case-management data on 30 or 31 October**
  because of a strike of its providers.

**Net reading: the reported national count sits on a plateau; the balance of risk to the *reported*
number over the next four weeks is on the notification side, not the transmission side.**

---

## 5. Intervention effects inside the window — assessed, and excluded from the central path

The brief requires intervention effects be *assessed on the evidence*, not assumed in or out. The
assessment is against the in-repo `npi-`, `pharma-`, `context-` and `web_research` summaries.

**Vaccination — assessed, and excluded.** Vaccination in Ituri has reached a cumulative population
in the low thousands in a province reporting ~234 confirmed cases a week, and has been repeatedly
interrupted. A programme at that scale cannot produce a detectable change in reported **national**
confirmed counts within four weeks. No vaccine term is carried.

**A vaccine efficacy trial — assessed, and excluded.** `data/web_research/flexible_summary.json`
records ClinicalTrials.gov **NCT07842107** (the "Tumaini" Phase 2/3 platform trial in contact
cases), first posted 25 September 2026, status *not yet recruiting*, estimated start 20 October
2026, single site Bunia, estimated enrolment 3,810, primary completion April 2027
(<https://clinicaltrials.gov/api/v2/studies/NCT07842107>, in-repo record dated 2026-10-20). A trial
beginning enrolment at one site, with completion five months beyond the forecast window, cannot
move national reported counts by 29 November. No trial term is carried. (Only the trial's
existence, scale, site and timetable are used; nothing about its procedures is relevant to a count
forecast and none is used.)

**Therapeutics — assessed, and excluded as a count-mover.** Case management affects the
case-fatality ratio, not the number of confirmed cases. Its influence enters only through κ (§8),
which is estimated from the realised series and therefore already embodies whatever case management
is achieving.

**Non-pharmaceutical interventions — assessed, and no dated package carried.** A search of
`npi_summary.json` and `context_summary.json` for any late-October or early-November 2026 national
or provincial gathering ban, transport restriction, curfew or market closure with an implementation
date returns **nothing**. Standing WHO advice to postpone mass gatherings in areas with documented
transmission is reiterated guidance, not a dated order, and was already in force. **No NPI term is
carried.**

**What the evidence does support is the reverse: response capacity being withdrawn, not applied.**
The documented late-October record is of a strike suspending one treatment centre's reporting,
unpaid September providers, laboratories short of supplies, contact follow-up below threshold,
beds at saturation and transfer refusals at points of control. Those are carried — as **downward
notification artefacts** — in §6.

**Conclusion: no intervention effect is expected to be visible in reported confirmed counts inside
the 1 – 29 November window, and none is imposed.** The damping term φ in §7.3 is a statistical
regularisation against runaway extrapolation, not a claim that an intervention bites.

---

## 6. Reporting artefacts carried explicitly

None of these is applied to the deterministic central path; they shape the **spread** and are then
re-centred (§7.4). Each is a named constant in `model.py`.

| id | what | parameters | in-repo basis |
|---|---|---|---|
| **A1** | transient reporting suppression in a block, not given back | p = 0.26, multiplier U[0.82, 0.96] | the 7–8 Oct gap (two days with no confirmed-series value at all); recurrent single-day slumps such as Sat 17 Oct (dC = 40 against a weekly mean of 68) |
| **A2** | additive backlog / harmonisation lump | p = 0.05 per block, U[60, 320] cases, deaths at **236/369 = 0.6396** of the lump | the one unambiguous single-day lump in the series: **22 July 2026, dC = 369 and dD = 236**, against a surrounding level of 60–80 cases/day. The death ratio is the observed one, not a guess |
| **A3** | persistent national detection catch-up | **p = 0.09** (was 0.16), U[1.03, 1.15], compounding | §4: samples/day **fell** 494 → 449 in the anchor week with positivity flat at 0.166 |
| **A4** | persistent ascertainment catch-up | **p = 0.05** (was 0.07), U[1.03, 1.15], compounding | §4: suspected cases in isolation 1,036.3 → **1,011.7** — the leading pool stopped rising |
| **A5** | reporting-calendar slippage across a block boundary | p = 0.10 per boundary; **conserves the cumulative on every path** | the CSV carries **no confirmed-deaths value for 2026-10-30**, the 31 Oct row absorbing both days; and the earlier 7–8 Oct gap |
| **A6** | **Ituri responder-pay strike, running at the anchor** | p = 0.55 in `+1`, multiplier U[0.88, 1.00]; 0.45 chance of carrying into `+2` at half depth | see below |
| **A7** | **laboratory supply/equipment constraint (new this round)** | p = 0.30 in `+1`; multiplier U[0.90, 1.00] on North Kivu and U[0.75, 1.00] on Tshopo; 0.40 chance of carrying into `+2` at half depth | see below |

**A6 in detail.** This artefact is *live at the anchor* and is a notification artefact — it
depresses reported confirmations without changing transmission, so it is a multiplier on Ituri, not
a change in rate. The in-repo record (INSP, via `context_summary.json` / `npi_summary.json`):

* **30 Oct** — *"the Kasenyi treatment centre not reporting because of the strike of its
  providers"*, and INSP *"again listing the non-payment of the providers for the month of September
  among the challenges of Ituri's point-of-entry and point-of-control pillar"*;
* **31 Oct** — the same, *"leaving the province's case-management reporting completeness at 28 of
  29 structures"*;
* the same pay dispute has interrupted work in Bunia repeatedly through October.

Its effect is modest by construction (at most a 12 % cut to Ituri, i.e. ~5 % to the national block),
because what is documented is a treatment centre's reporting and community-engagement/IPC work, not
the laboratories that produce confirmations.

**A7 in detail.** INSP reports for **31 October** that *"the Beni laboratory in North Kivu signals
needs in … kits, in printer cartridges and in sample racks, and … the Kisangani laboratory in
Tshopo is in pre-stockout … with two modules of its Radione platform out of order and its solar
power supply interrupted in the evening by a failing regulator."* A laboratory running below
capacity cannot produce confirmations, so this is a downward notification artefact on exactly the
two provinces named. It is kept small for North Kivu (Beni is one of two laboratories serving the
province; Butembo is the other and is not reported as constrained) and larger for Tshopo (one
laboratory, 3.0 % of the anchor week's confirmations).

---

## 7. The central path, with arithmetic

### 7.1 Structure

Reported confirmed cases are modelled as a **mixture of five provincial sub-epidemics**, each with
its own level and its own damped exponential rate, following the sub-epidemic wave framework
(Chowell, Tariq & Hyman, *BMC Medicine* 2019;17:164) with damped rather than saturating growth
(Roosa et al., *J R Soc Interface* 2020;17:20200447), summarised by Monte-Carlo percentile intervals
(Worden et al., *PLoS NTD* 2019;13(8):e0007512). **These references supply method only; no outbreak
number is taken from them.**

The mixture matters more this round than in any previous one, because the two large components are
now moving in **opposite directions** and the national plateau is their sum. Provincial weekly
blocks, parsed from the in-repo SitRep narrative and rescaled onto the CSV block
(`frame.json → prov_blocks`):

| province | wk to 10 Oct | wk to 17 Oct | wk to 24 Oct | wk to **31 Oct** | share of anchor week |
|---|---|---|---|---|---|
| Ituri | 213.5 | 280.6 | 256.0 | **234.4** | 46.6 % (from 58.8 % three weeks ago) |
| North Kivu | 188.3 | 153.3 | 220.7 | **229.4** | **45.6 %** |
| Haut-Uele | 22.2 | 29.1 | 27.5 | **24.1** | 4.8 % |
| Tshopo | 10.1 | 14.0 | 3.9 | **15.1** | 3.0 % |
| Other (Bas-Uele, the Ubangis, South Kivu) | 0.0 | 2.0 | 1.0 | **0.0** | 0.0 % |
| **national (CSV)** | **434** | **477** | **509** | **503** | |

**Ituri, the epicentre, has now declined for two consecutive weeks (280.6 → 256.0 → 234.4, −16.5 %),
while North Kivu has risen to within five cases of it.** A single national rate would average these
and lose the fact that the shrinking component is the larger one.

### 7.2 Why each rate was chosen

Each province's rate is a **documented shrinkage of three estimators**:

```
r_hat_p = (1/3)·(2-block log slope) + (1/3)·(4-block OLS log slope) + (1/3)·(alignment-free rate)
r_p     = SHRINK_p × r_hat_p
```

The **alignment-free rate** compares the first 10 against the last 11 of the 21 days to the anchor
(centres 1.5 weeks apart) and does **not** move when the weekly block boundary moves. The third
estimator was added because the first two disagree *in sign* for three of the five components —
exactly the instability that made last round's North Kivu rate flip sign on a one-day boundary
shift.

| province | 2-block slope | 4-block OLS | alignment-free | r_hat | SHRINK | **r (per week)** |
|---|---|---|---|---|---|---|
| Ituri | −0.0878 | +0.0193 | −0.1152 | −0.0613 | 0.55 | **−0.0337** |
| North Kivu | +0.2035 | +0.0960 | +0.1135 | +0.1377 | 0.45 | **+0.0620** |
| Haut-Uele | −0.0906 | +0.0206 | −0.1129 | −0.0610 | 0.45 | **−0.0274** |
| Tshopo | +0.0385 | −0.0057 | −0.1040 | −0.0237 | 0.20 | **−0.0047** |
| Other | −0.6921 | −0.0711 | −0.8812 | −0.5481 | 0.00 → floor | **+0.0200** |

Each `SHRINK` is a judgement call with a stated in-repo basis:

* **Ituri 0.55 (raised from 0.30).** Last round Ituri's estimators pointed *up* while its
  case-finding was degrading, so the upward slope was shrunk hard. This round two of the three
  estimators point *down* and the decline is visible in the raw blocks. The slope is still shrunk
  by nearly half, because part of the fall is notification rather than incidence: the Kasenyi
  treatment centre reported nothing on 30 and 31 Oct, September providers are still unpaid, active
  case search covered only 15 of 28 affected health zones (53.6 %) on each of 29–31 Oct, and
  11 validated suspects went uninvestigated on 31 Oct. **A notification-driven decline can reverse,
  so it is not extrapolated at face value.**
* **North Kivu 0.45 (cut from 0.55).** NK rises on **all three** estimators and took 45.6 % of the
  anchor week's parsed confirmations. It is shrunk *below* Ituri because its response system is at
  saturation and cannot keep converting growth into *reported* confirmations: beds at 88.0 % with
  28.7 % of patients outside the centres (30 Oct), 86 of the national 99 uninvestigated validated
  suspects in NK (30 Oct), contact follow-up 79–82 %, community alerts notified at 63–82 % of
  expected, and the Beni laboratory signalling supply needs (31 Oct).
* **Haut-Uele 0.45.** A ~24–29-a-week series mean-reverts; falling on two of three estimators;
  reporting partial (only five of seven affected health zones transmitted infection-prevention data
  on 31 Oct, the security pillar transmitted none, contact follow-up 68.9 % at Boma Mangbetu and
  71.1 % at Wamba on 30 Oct).
* **Tshopo 0.20.** 15 cases in the anchor week against 4 the week before; the estimators disagree in
  sign. The Kisangani laboratory was in pre-stockout with equipment out of order on 31 Oct, which
  caps confirmations.
* **Other 0.00, then floored at +0.020.** **Zero** cases in the anchor week's parsed narrative, so
  no usable slope at all. The floor is kept because the geographic frontier has not closed.

**Level construction.** Each component's level is an EWMA over its four blocks with weights
**(0.08, 0.15, 0.27, 0.50)** oldest → anchor, each older block detrended *forward* to the anchor
week at that component's own rate:

```
ln L_p = 0.08·(ln b0 + 3·r_p) + 0.15·(ln b1 + 2·r_p) + 0.27·(ln b2 + 1·r_p) + 0.50·(ln b3)
```

giving **Ituri 238.02, North Kivu 221.02, Haut-Uele 24.95, Tshopo 10.00, Other 0.75** —
**L_total = 494.74**, i.e. **98.36 % of the anchor week's 503**, and a share-weighted mixture rate
of **+0.01002/week (+1.0 %)**.

Worked example (Ituri): Σw·ln b = 0.08·ln 213.5 + 0.15·ln 280.6 + 0.27·ln 256.0 + 0.50·ln 234.4 =
0.42917 + 0.84787 + 1.49720 + 2.72854 = **5.50278**; the detrend term is r·(0.08·3 + 0.15·2 +
0.27·1) = −0.0337 × 0.81 = **−0.02730**; ln L = 5.47548, **L = 238.02**.

That the level sits slightly *below* the anchor week is deliberate: the anchor week is one noisy
observation, and independent level estimators computed from the CSV alone span 462–518 (anchor week
503, 14-day pace 506.0, 3-block fit 509.5, 4-block 517.8, 6-block 516.5, 21-day pace 496.3, 8-block
473.1, 10-block 462.2). 494.7 sits in the middle of that range.

`SIGMA_COMMON_RATE` is trimmed 0.078 → **0.074** because the anchor is again a Saturday (no boundary
shift this round) and the rate now rests on three estimators; `SIGMA_COMMON_LEVEL` 0.080 → **0.078**
to match the estimator spread above (sd of logs 0.041, range ln(517.8/462.2) = 0.114). Both are
~5 % changes, i.e. essentially no change in width — which is what §2.2's coverage record asks for.

### 7.3 The resulting deterministic central mixture

Each component is integrated over the block rather than evaluated at its end — an observed weekly
total is the **integral** of the rate over the week, not its end value:

```
block_p(Δ) = λ_p · (exp(r_p·Δ) − 1) / r_p ,   λ_p = L_p / ((1 − exp(−r_p))/r_p)
```

and `r_p` is damped geometrically each week by φ (Ituri 0.90, North Kivu **0.86**, others 0.85).
North Kivu's φ is tightened from 0.88 on the saturation evidence of §7.2.

**Day-of-week correction for `+1`.** Day-of-week factors over the last four weeks, using only
single-day rows (Sunday first): **1.2296, 1.1066, 0.9041, 0.9981, 0.9595, 0.9161, 0.8860**. Sunday
is much the heaviest reporting day (Sunday case counts 59, 88, 97, 96 against a Saturday run of
64, 40, 88, 53). The 8-day `+1` block carries two Sundays, so its mean factor is 1.0287; shrunk
halfway to 1 (the factors rest on only 3–4 observations per weekday) this gives a multiplier of
**1.01435**. The `+2…+4` blocks are full weeks and get exactly 1.000.

| horizon | block | Ituri | N Kivu | H-Uele | Tshopo | Other | **total** | weekly-equivalent |
|---|---|---|---|---|---|---|---|---|
| +1 | 8 d | 266.1 | 273.8 | 28.1 | 11.5 | 0.9 | **580.5** | 507.9 |
| +2 | 7 d | 221.9 | 251.1 | 23.6 | 9.9 | 0.8 | **507.3** | 507.3 |
| +3 | 7 d | 215.7 | 263.6 | 23.1 | 9.9 | 0.8 | **513.0** | 513.0 |
| +4 | 7 d | 210.2 | 274.8 | 22.7 | 9.8 | 0.8 | **518.4** | 518.4 |

The weekly-equivalent path is **507.9 → 507.3 → 513.0 → 518.4**: essentially flat, +1.1 % and
+1.1 % per week at `+3` and `+4` as φ bites. Against the anchor week's 503, `+1` runs at **101.0 %**
of the anchor rate and `+4` at **103.1 %**. Inside that flat national total, **Ituri falls 234 →
210 a week (−10 %) and North Kivu rises 229 → 275 (+20 %)** — the forecast is a plateau produced by
two components cancelling, not by an assumption of stasis.

**Benchmarks for the `+1` 8-day block** (`validate.py` recomputes these from the raw CSV):

| benchmark | value | published median ÷ benchmark |
|---|---|---|
| anchor-week persistence × 8/7 | 574.9 | **1.009** |
| 14-day pace × 8 | 578.3 | 1.003 |
| 21-day pace × 8 | 567.2 | 1.023 |
| 28-day pace × 8 | 549.4 | 1.056 |

The published `+1` median of **580** is within 1 % of both pure persistence and the 14-day pace —
the narrow band the evidence of §3 and §4 supports.

**Cross-check against a model with no provincial structure at all** (`sensitivity.json →
national_only_cross_check`): one level and one rate from a national log-linear fit to the CSV
blocks, pushed through the same block-integral, damping and day-of-week arithmetic, gives `+4`
cumulative cases of **12,327 (10-block fit) … 12,897 (4-block fit)**. The published mixture's
deterministic `+4` cumulative is **12,586** — inside that range and near its centre. The provincial
structure is refining a conclusion a far simpler model reaches independently, not generating it.

### 7.4 Why the published median sits on the deterministic path

The simulation's **raw** median does not sit on the deterministic path, and it misses in different
directions at different horizons:

| horizon | deterministic central | raw ÷ central | re-centring factor applied |
|---|---|---|---|
| +1 | 580.5 | −3.7 % | **1.0387** |
| +2 | 507.3 | +1.2 % | 0.9882 |
| +3 | 513.0 | +5.1 % | 0.9511 |
| +4 | 518.4 | **+9.2 %** | 0.9156 |

At `+1` the **downward** artefacts dominate (A1 at p = 0.26, A6 at p = 0.55, A7 at p = 0.30), so the
raw median falls below the central path. From `+2` onward the right skew of the compounding rate
distribution overtakes them. The model re-centres each block so the **published median reproduces
the documented artefact-free central path**, which keeps every published median traceable to the
hand-checkable arithmetic of §7.3 and lets the artefacts do what they are for — shaping the tails.

This is a real judgement call. It is kept **on** because §2.2's full record shows the long horizons
biased slightly *high* (+4 mean log ratio −0.057 over 24 points): the model's historical problem at
`+4` has been too much growth, not too little. The re-centring is **less aggressive than last
round** (0.9156 at `+4` against 0.8820), because this round's central rate is already near zero and
needs less restraint. Re-running the model with `RECENTRE_TO_CENTRAL_PATH = False` and nothing
else changed moves the `+4` **new**-case median from 535 to **584 (+9.2 %)** but the `+4`
**cumulative** median only from 12,640 to **12,698 (+0.46 %)**, because the cumulative is
dominated by the near blocks.

---

## 8. Deaths

Deaths are derived **from the same case paths**, on every path, so the two metrics cannot drift
apart in the joint distribution:

```
new_deaths(h) = κ(h) × [ 0.80 · weekly_equiv_cases(h) + 0.20 · weekly_equiv_cases(h−1) ] × days(h)/7
```

### 8.1 Why the lag is only 0.80 / 0.20

Most confirmed deaths in this outbreak are **community deaths confirmed by post-mortem swab** — the
case and the death are notified on the same day, so the lag between them is zero. The in-repo
SitRep narrative gives the split for every day of the anchor week (table in §3):
**175 of 262 = 66.8 % of the anchor week's confirmed deaths were same-day community deaths.** Only
the treatment-centre deaths lag. An 0.80/0.20 split between the current and previous block is the
right order and is read off that table, not chosen freely. The sensitivity table shows the choice
barely matters: 1.00/0.00 moves `+4` cumulative deaths by +0.03 %, 0.60/0.40 by −0.03 %.

### 8.2 κ — decided by backtest, not by assertion

`kappacheck.py` walks the in-repo weekly blocks and asks which estimator of κ, computable at the end
of block *t*, would have predicted block *t+1*'s confirmed deaths best, **supplying block *t+1*'s
actual cases** so the test isolates the κ choice from the case forecast (**11** one-block-ahead
predictions, **nine** estimators):

| estimator | κ it gives now | mean log err | **rms log err** | mean abs log err |
|---|---|---|---|---|
| **published hedge** (½ × 14-day trailing + ½ × last round's blend) | **0.5233** | −0.0151 | **0.0717 (tied best)** | **0.0564 (best)** |
| 14-day trailing | 0.5356 | −0.0135 | 0.0717 | 0.0578 |
| blend 0.40/0.30/0.30 | 0.5122 | −0.0156 | 0.0741 | 0.0580 |
| blend 0.30/0.35/0.35 (last round's) | 0.5109 | −0.0164 | 0.0741 | 0.0571 |
| blend 0.25/0.35/0.40 | 0.5100 | −0.0169 | 0.0744 | 0.0573 |
| 28-day trailing | 0.5143 | −0.0166 | 0.0779 | 0.0601 |
| last-5-block mean | 0.5001 | −0.0205 | 0.0781 | 0.0639 |
| expanding mean | 0.5126 | −0.0463 | 0.0806 | 0.0674 |
| lagged anchor | 0.5196 | −0.0099 | 0.0851 | 0.0801 |
| anchor block | 0.5209 | −0.0127 | 0.0933 (worst) | 0.0856 |

The nominal winner on rms is the 14-day trailing ratio (0.5356), but it beats last round's blend by
0.0717 vs 0.0741 over only **11** tests — inside sampling noise. **The published κ is a 50/50 hedge
of the two**, which ties the best rms and has the lowest mean absolute log error of all nine:

```
κ = 0.50 × 0.53557 + 0.50 × 0.51095 = 0.52326
```

Carrying the anchor block forward is again the **worst** estimator, and the reason is visible in the
κ series itself:

```
0.545 0.555 0.460 0.555 0.561 0.557 0.510 0.469 0.503 0.475 0.511 0.447 0.512 0.472 0.550 0.521
mean 0.5126   sd 0.0389   lag-1 autocorrelation +0.039
```

**κ has essentially no week-to-week persistence.** The 16-block mean is 0.5126; the published 0.5233
sits 0.3 sd above it, carrying a little — not all — of the elevated last fortnight.

**A provincial case-mix term was assessed and rejected.** North Kivu's *cumulative* case fatality
(55.9 %) exceeds Ituri's (46.7 %), so NK's rising share would mechanically lift national κ. But in
the anchor week itself the two provinces' *weekly* ratios were **Ituri 128/233 = 0.549** and
**North Kivu 120/228 = 0.526** — Ituri higher. The mix argument does not survive contact with the
weekly data, so no mix term is added. (Haut-Uele: 14/24 = 0.583; the three provincial weekly deaths
sum to 128 + 120 + 14 = 262, the CSV block exactly.)

**Benchmarks for the `+1` 8-day death block:**

| benchmark | value | published median ÷ benchmark |
|---|---|---|
| anchor-week persistence × 8/7 | 299.4 | **1.012** |
| 14-day pace × 8 | 309.7 | 0.978 |
| 21-day pace × 8 | 292.2 | 1.037 |
| 28-day pace × 8 | 282.6 | 1.072 |

The `+1` median of **303** sits between persistence and the 14-day pace. The arithmetic:
lagged cases = 0.80 × 507.9 + 0.20 × 503 = 506.9 weekly-equivalent; × κ 0.52326 = 265.2 deaths/week;
× 8/7 = **303.1**, published **303**.

κ is then given a common shock (sd 0.075 in logs) and a per-block random walk (sd 0.048 per week),
truncated to [0.34, 0.70] — a range that comfortably contains every one of the 16 observed blocks
(min 0.447, max 0.561).

**Implied cumulative CFR** (a sanity check on the whole death construction): 48.75 % at the anchor →
**48.94 % → 49.14 % → 49.36 % → 49.54 %** at `+4`. The crude cumulative CFR drifts up by 0.8 points
over four weeks — gradual and arithmetically necessary given a κ of 0.523 running above the
cumulative average of 0.488. No discontinuity.

---

## 9. Dependence across horizons, and how the bands widen

**`new` and `cumulative` come from one joint predictive distribution** of 400,000 sample paths
(seed 20261103). The CSV reports that distribution's **marginal quantiles**. Each path carries:

* a **persistent** national rate shock (sd 0.074) and level shock (sd 0.078), drawn once and applied
  to all four blocks — these are what make the horizons **correlated**, and what make the bands
  widen with horizon rather than shrinking as 1/√n;
* **per-component** rate (sd 0.104–0.330), damping (sd 0.045) and level shocks, drawn once;
* **per-block, independent** process noise (common 0.092 plus per-component 0.062–0.380), scaled by
  √(block days/7) — the only genuinely independent-across-horizons term;
* the artefact draws of §6, some persistent (A3/A4 compounding, A6/A7 continuation), some per-block
  (A1/A2/A5).

On every path, `cumulative(h) = anchor + Σ new(1..h)`. Because quantiles do not add, this identity
holds **exactly at `+1` only**, where each cumulative quantile is `anchor + ` the matching `new`
quantile — enforced in the writer and checked by `validate.py` (19 quantiles × 2 metrics, all
exact). At `+2…+4` the cumulative quantiles are taken from the summed paths, which is why the
cumulative median slightly **exceeds** the anchor plus the sum of the `new` medians (cases `+4`:
12,640 vs 12,618, +0.17 %; deaths `+4`: 6,262 vs 6,238, +0.38 %). That gap is correct, not an
error: for right-skewed, positively-correlated increments the median of the sum exceeds the sum of
the medians.

**How the width changes, and why.** 90 % band width as a fraction of the median, for `new`:

| horizon | cases | deaths |
|---|---|---|
| +1 | **0.74** | **0.77** |
| +2 | 1.07 | 1.12 |
| +3 | 1.42 | 1.45 |
| +4 | 1.79 | 1.79 |

* **`+1` is the narrowest** despite being the longest block (8 days). Seven of its eight days reflect
  infections that have already occurred; the level is anchored on an observed week; there is no time
  for the rate to drift. The 8-day length *raises* the count but *lowers* the relative uncertainty,
  because averaging over more days damps the daily noise.
* **The band more than doubles from `+1` to `+4`.** The persistent rate shock compounds: a path at
  the 95th percentile of the rate distribution is only slightly high at `+1` but substantially high
  after four weeks. The artefacts accumulate too (A3/A4 can fire in each of four blocks).
* **Deaths are slightly wider than cases at every horizon**, because a death path carries the full
  case uncertainty **plus** κ uncertainty on top.
* The bands are **right-skewed** (cases `+4`: median 535, lo90 247, hi90 1,203 — the upper arm is
  2.25× the median, the lower arm 0.46×). This is correct for a multiplicative growth process and
  matches the record: cov90 has run 0.94 overall and 1.00 over the last four rounds, with the
  observed misses on the high side.

**Are the bands the right width?** §2.2 says cov50 = 0.54 and cov90 = 0.94 over 108 scorable points —
close to nominal, slightly over-wide. The bands were therefore **not widened**; the two ~5 %
reductions in §7.2 are the only change: re-running at last round's 0.078 / 0.080 widens the `+4`
90 % case band from 247–1,203 to 244–1,216, i.e. by **1.6 %**, and leaves every median unmoved.

---

## 10. The forecast

**`forecasts/numbers/2026-11-03_full.csv`** — 16 rows, anchor **2026-10-31 (10,467 cases /
5,103 deaths)**. Selected quantiles (the CSV carries all 19):

| metric | type | h | date | lo90 | lo50 | lo10 | **median** | hi10 | hi50 | hi90 |
|---|---|---|---|---|---|---|---|---|---|---|
| cases | new | +1 | 2026-11-08 | 406 | 501 | 564 | **580** | 596 | 672 | 835 |
| cases | new | +2 | 2026-11-15 | 311 | 417 | 495 | **515** | 535 | 636 | 860 |
| cases | new | +3 | 2026-11-22 | 274 | 399 | 496 | **521** | 549 | 684 | 1014 |
| cases | new | +4 | 2026-11-29 | 247 | 389 | 504 | **535** | 569 | 740 | 1203 |
| cases | cumulative | +1 | 2026-11-08 | 10873 | 10968 | 11031 | **11047** | 11063 | 11139 | 11302 |
| cases | cumulative | +2 | 2026-11-15 | 11221 | 11409 | 11538 | **11570** | 11603 | 11760 | 12094 |
| cases | cumulative | +3 | 2026-11-22 | 11524 | 11828 | 12044 | **12098** | 12155 | 12431 | 13060 |
| cases | cumulative | +4 | 2026-11-29 | 11796 | 12234 | 12556 | **12640** | 12727 | 13162 | 14220 |
| deaths | new | +1 | 2026-11-08 | 220 | 265 | 296 | **303** | 311 | 349 | 453 |
| deaths | new | +2 | 2026-11-15 | 167 | 222 | 261 | **272** | 282 | 336 | 472 |
| deaths | new | +3 | 2026-11-22 | 146 | 211 | 262 | **276** | 290 | 364 | 547 |
| deaths | new | +4 | 2026-11-29 | 131 | 206 | 267 | **284** | 302 | 396 | 640 |
| deaths | cumulative | +1 | 2026-11-08 | 5323 | 5368 | 5399 | **5406** | 5414 | 5452 | 5556 |
| deaths | cumulative | +2 | 2026-11-15 | 5504 | 5600 | 5668 | **5685** | 5703 | 5791 | 5988 |
| deaths | cumulative | +3 | 2026-11-22 | 5665 | 5825 | 5941 | **5971** | 6001 | 6151 | 6485 |
| deaths | cumulative | +4 | 2026-11-29 | 5811 | 6045 | 6218 | **6262** | 6309 | 6541 | 7084 |

**In words.** Reported confirmed cases stay on a plateau — **580** in the 8 days to 8 November
(≈ 508/week, essentially the anchor week's pace), then **515 → 521 → 535** a week, reaching
**≈ 12,640 cumulative by 29 November**. Reported confirmed deaths track them — **303** in the 8 days
to 8 November (≈ 265/week), then **272 → 276 → 284**, reaching **≈ 6,262 cumulative by
29 November**. The `+4` 90 % interval spans 11,796–14,220 cases and 5,811–7,084 deaths. Behind the
flat national total, Ituri is forecast to keep falling and North Kivu to keep rising, each by
~10–20 % over the window.

**Against last week's forecast, at the three overlapping dates:**

| date | metric | 2026-10-27 round | **this round** | change |
|---|---|---|---|---|
| 2026-11-08 | cum. cases | 11,065 | **11,047** | −0.16 % |
| 2026-11-08 | cum. deaths | 5,413 | **5,406** | −0.13 % |
| 2026-11-15 | cum. cases | 11,603 | **11,570** | −0.28 % |
| 2026-11-15 | cum. deaths | 5,699 | **5,685** | −0.25 % |
| 2026-11-22 | cum. cases | 12,155 | **12,098** | −0.47 % |
| 2026-11-22 | cum. deaths | 5,992 | **5,971** | −0.35 % |

**The track is essentially unchanged — revised down by a quarter to a half of one percent, widening
slightly with horizon.** That is the right outcome: last round's `+1` landed on the median, the
anchor week came in 1.2 % below the week before it, and the mechanism that argued for upward
pressure (expanding testing) has reversed. The story of this round is **stability in the national
number with a visible change of composition underneath it.**

---

## 11. Sensitivity — how far the central path moves under each alternative judgement

`sensitivity.py` re-runs the deterministic central path under every alternative setting of every
named judgement call. Base deterministic `+4` cumulative cases = **12,586** (the published median is
12,640 after simulation); `+4` cumulative deaths = **6,210** (published 6,262).

| judgement call | alternative | `+4` new cases | `+4` cum. cases | Δ cum. |
|---|---|---|---|---|
| North Kivu rate | raw 2-block slope, unshrunk | 750.3 | 13,206 | **+4.9 %** |
| North Kivu rate | alignment-free, unshrunk | 587.0 | 12,777 | +1.5 % |
| North Kivu rate | flat 0.000 | 453.7 | 12,397 | −1.5 % |
| Ituri rate | raw 2-block slope, unshrunk | 472.9 | 12,443 | −1.1 % |
| Ituri rate | alignment-free, unshrunk | 453.8 | 12,380 | **−1.6 %** |
| Ituri rate | flat 0.000 | 552.8 | 12,690 | +0.8 % |
| Haut-Uele / Tshopo / Other rate | any alternative | 511–524 | 12,564–12,602 | ±0.2 % |
| single national rate | 14-day pace | 619.2 | 12,883 | **+2.4 %** |
| single national rate | 28-day pace | 486.4 | 12,495 | −0.7 % |
| single national rate | log-linear last 4 | 614.3 | 12,869 | +2.2 % |
| single national rate | log-linear last 10 | 461.8 | 12,421 | **−1.3 %** |
| rate blend weights | 2-block slope only | 541.8 | 12,648 | +0.5 % |
| rate blend weights | 4-block OLS only | 547.3 | 12,676 | +0.7 % |
| rate blend weights | alignment-free only | 476.6 | 12,459 | −1.0 % |
| `TREND_WEIGHTS` | anchor week only (0,0,0,1) | 529.6 | 12,629 | +0.3 % |
| `TREND_WEIGHTS` | flat (0.25 each) | 504.4 | 12,530 | −0.4 % |
| `TREND_WEIGHTS` | as last round | 521.0 | 12,599 | +0.1 % |
| damping φ | none (φ = 1) | 525.6 | 12,597 | +0.1 % |
| damping φ | hard (φ = 0.75) | 515.8 | 12,582 | −0.0 % |
| half-week calibration | off | 513.9 | 12,571 | −0.1 % |
| day-of-week adjustment | off | 518.4 | 12,578 | −0.1 % |

**The `+4` cumulative case total is robust: −1.6 % to +2.4 % across every defensible rate estimator**,
the one exception being the completely unshrunk North Kivu 2-block slope (+4.9 %), which is the
single estimator this round's evidence most directly argues against (§7.2). No judgement call other
than the North Kivu rate moves the headline by more than ~2 %.

κ alternatives → `+4` **cumulative confirmed deaths** (deterministic, published 6,210):

| κ setting | `+4` cum. deaths | Δ |
|---|---|---|
| 14-day trailing (0.5356) | 6,236 | +0.4 % |
| **published hedge (0.5233)** | **6,210** | — |
| anchor block (0.5209) | 6,205 | −0.1 % |
| lagged anchor (0.5196) | 6,203 | −0.1 % |
| 28-day trailing (0.5143) | 6,191 | −0.3 % |
| expanding mean (0.5126) | 6,188 | −0.4 % |
| blend 0.30/0.35/0.35, last round's (0.5109) | 6,184 | −0.4 % |
| last-5-block mean (0.5001) | 6,161 | −0.8 % |

The whole span of defensible κ estimators moves the `+4` cumulative death total by less than 1.3 %,
because the cumulative is dominated by the anchor.

---

## 12. Where the data were too thin for a defensible forecast

* **The "Other" component** (Bas-Uele, the Ubangis, South Kivu) reported **zero** confirmed cases in
  the anchor week's parsed narrative, so it has no usable slope at all. It is held at a floor rate
  of +0.020/week and contributes under 1 case a week to every block. Any statement about those
  provinces individually would not be supportable from this data; the component exists only so the
  national total is not projected as if the frontier had closed.
* **Tshopo** moved 14.0 → 3.9 → 15.1 in three weeks on a base of a dozen cases. Its rate is shrunk
  to 0.20 of an estimator blend that itself disagrees in sign. The province's contribution is ~10 a
  week and the sensitivity table shows every alternative setting moves the national `+4` total by
  under 0.1 %, so nothing in this forecast rests on it.
* **The 28 October case count** disagrees between the CSV (81) and the national SitRep narrative
  (78). The CSV is used; the discrepancy is 0.6 % of the anchor week and is absorbed by the
  rescaling of the provincial shares.
* **Laboratory denominators are parsed for only 3–6 reporting days per week**, because INSP does not
  publish a national positivity figure every day in the summarised narrative. The week-to-week
  comparison in §4 is therefore between unequal samples of days; it is used qualitatively (volume
  down, positivity flat) and no model parameter is set from the denominator series arithmetically.
* **Mobility data contribute nothing.** Every dataset in `data/raw/bdbv2026_mobility_data` is static
  or ends by June 2026 at the latest (§0.1). There is no mobility signal from the forecast window.
* **No external forecast exists for this window** to benchmark against (§0.2), so all benchmarks in
  §7.3 and §8.2 are internal.

---

## 13. Self-check

Run by `reasoning/code/2026-11-03_numbers-forecast-full_validate.py` — **862 checks, 0 failures,
VALIDATION PASS**. It covers:

* anchor and horizons **re-derived from the raw CSV**, not from the frame: anchor 2026-10-31
  (Saturday), 10,467 / 5,103; horizons the first four Sundays strictly after 2026-11-03, with
  `days_from_anchor` 8/15/22/29 and block lengths 8/7/7/7;
* the Saturday-ending weekly blocks recomputed from raw cumulative differences and compared with the
  frame; the absence of the 2026-10-30 deaths cell confirmed directly;
* provincial narrative blocks reconciled with the CSV blocks (components sum exactly to the CSV
  block after rescaling; the narrative total is within 3 % of the CSV block in every parsed week);
* the deterministic central path, every component rate and every component level **recomputed from
  the published parameters alone** and matched to `sim.json` to 1e-9; κ matched to the backtest
  winner;
* the published CSV: header string identical to the specification, 16 rows, 16 distinct
  metric × type × horizon combinations, every value a non-negative integer, all 19 quantiles
  ascending in every row;
* `+1` cumulative = anchor + `+1` new at **every one of the 19 quantiles** for both metrics;
  cumulative ≥ anchor and non-decreasing across horizons at every quantile; the cumulative median at
  `+4` above (and within 2 % of) anchor + the sum of the `new` medians;
* benchmark sanity: the `+1` medians within a stated band of 8/7 × anchor-week persistence, and the
  implied cumulative CFR at `+4` within 1.5 points of the anchor's 48.75 %.

This forecast covers reported **counts** only — not curve-shape change, not spillover, not
under-ascertainment.
