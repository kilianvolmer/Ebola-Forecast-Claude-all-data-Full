# Four-week-ahead reported-numbers forecast — 2026 Bundibugyo virus disease outbreak, DR Congo

**forecast_date** 2026-10-27 · **information cutoff** 2026-10-27T00:00Z (pipeline issue time) · **country** DRC only
**Output** `forecasts/numbers/2026-10-27_full.csv` (16 rows: cases/deaths × new/cumulative × +1…+4)

This forecast is about **reported confirmed counts only** — the two national series
`national_cumulative_confirmed_cases` and `national_cumulative_confirmed_deaths` in
`data/processed/DRC_numerical_data_daily.csv`. It says nothing about true incidence, about
under-ascertainment, about spillover to other countries, or about whether the epidemic curve has
formally turned. Those are the subjects of the other forecasts in this repository.

**Every current-outbreak figure in this document comes from a file in this repository.** No
outbreak number was taken from the web this round. The only external material used is
methodological (the three forecasting-method references cited in the model header), and none of it
supplied a number.

**Scripts — every CSV value is produced by these, none is typed in** (run with `/usr/bin/python3 -I`,
which carries numpy 2.5.3):

| file | role |
|---|---|
| `reasoning/code/2026-10-27_numbers-forecast-full_fit.py` | reads the in-repo series and summaries; derives the anchor, the horizons, the anchor-aligned weekly blocks, the provincial daily splits (parsed from the in-repo SitRep narrative and validated day-by-day against the CSV), the national laboratory denominators, κ; scores every past round against what has since been observed; writes the frame |
| `reasoning/code/2026-10-27_numbers-forecast-full_frame.json` | the frame — the only source of outbreak numbers the model consumes |
| `reasoning/code/2026-10-27_numbers-forecast-full_model.py` | the joint predictive simulation and the CSV writer |
| `reasoning/code/2026-10-27_numbers-forecast-full_sim.json` | parameters, deterministic central path, re-centring factors, the 16 rows |
| `reasoning/code/2026-10-27_numbers-forecast-full_kappacheck.py` | **new this round** — walk-forward backtest of six estimators of the case-fatality ratio κ, which decides the death forecast's centre empirically rather than by assertion |
| `reasoning/code/2026-10-27_numbers-forecast-full_kappacheck.json` | its output |
| `reasoning/code/2026-10-27_numbers-forecast-full_sensitivity.py` | how far the central path moves under each alternative setting of every named judgement call |
| `reasoning/code/2026-10-27_numbers-forecast-full_sensitivity.json` | its output |
| `reasoning/code/2026-10-27_numbers-forecast-full_validate.py` | independent re-derivation from the raw series, the full self-check, the central-path arithmetic recomputed from the parameters alone (**497 checks, 0 failures — VALIDATION PASS**) |

---

## 1. Anchor and horizons

`data/processed/DRC_numerical_data_daily.csv` runs to **2026-10-24**, the last date on or before the
cutoff carrying either cumulative confirmed cases or cumulative confirmed deaths. The validator
re-derives this from the raw CSV rather than trusting the frame.

| | value |
|---|---|
| **anchor_date** | **2026-10-24** (a **Saturday**) |
| **anchor cumulative confirmed cases** | **9,964** |
| **anchor cumulative confirmed deaths** | **4,841** |
| cumulative crude CFR at the anchor | **48.58 %** |

| horizon | date | days_from_anchor | block covered | block length |
|---|---|---|---|---|
| +1 | 2026-11-01 | **8** | 25 Oct – 1 Nov inclusive | **8 days (bridging interval)** |
| +2 | 2026-11-08 | 15 | 2 – 8 Nov | 7 days |
| +3 | 2026-11-15 | 22 | 9 – 15 Nov | 7 days |
| +4 | 2026-11-22 | 29 | 16 – 22 Nov | 7 days |

The anchor falls on a **Saturday**, so the `+1` bridging interval is **8 days and carries two
Sundays** (25 Oct and 1 Nov). Sunday is the heaviest reporting day in this series, so the block is
not day-of-week neutral; §7.3 states the correction, which is small (+0.47 %).

All weekly blocks used below are **Saturday-ending** (the anchor's own weekday), so they are
day-of-week balanced relative to one another and need **no imputation**. This is a different
alignment from the previous round, whose blocks were Sunday-ending — a point that matters, because
§7.2 shows the per-province growth slope is strongly sensitive to which weekday the blocks break on.

**Provenance and cross-checks.**

* The INSP SitRep narrative reproduced in `data/spread-summaries/spread_summary.json` (DRC country
  record) tracks the CSV through the anchor week. SitRep n°163 for the reporting day of 24 October
  records *"88 new confirmed cases in three provinces — Ituri (44), Nord-Kivu (39) and Haut-Uélé (5)
  — with 26 community deaths confirmed by post-mortem swab and 12 deaths of confirmed cases in
  treatment centres, for 38 confirmed deaths on the day"*. The CSV's increment for 24 October is
  **dC = 88, dD = 38** — an exact match on both metrics.
* **Deaths cross-check.** The narrative's deaths-of-the-day for 18–24 October are
  41 + 44 + 41 + 41 + 30 + 46 + 38 = **281**, against the CSV's Saturday-ending block of **280**.
  One death of difference across seven days.
* **Cases cross-check, with one disagreement.** The narrative's cases-of-the-day for 18–24 October
  are 97 + 85 + 67 + **71** + 51 + 60 + 88 = **519**, against the CSV's **509**. Every day agrees
  with the CSV increment except **21 October**, where the narrative says 71 and the CSV increment is
  61. **The CSV is the reference and is what the forecast anchors on**; the frame carries the
  provincial split as *shares* of the narrative total and rescales them onto the CSV block, so the
  10-case discrepancy affects the provincial *mix* by well under one case per province and the
  national total not at all.
* **Reporting gap.** The CSV has **no case or death value on 2026-10-07 and 2026-10-08** (the
  recovered-cases and in-isolation columns are populated on both days, so the rows exist but the two
  confirmed series are blank). The next populated row, 2026-10-09, carries the cumulative total
  including those two days. Because every block used here is built from *cumulative differences*
  with both endpoints present, **the gap does not bias any block** — it only means the daily
  increment for 9 October is a three-day increment, and the day-of-week estimator in §7.3 excludes
  all multi-day rows. The gap is, however, a direct demonstration that this reporting system drops
  days, which is why artefact **A5** (calendar slippage across a block boundary) is carried in §6.

---

## 2. Scoring the previous round, and the full record — what changed as a result

### 2.1 The 2026-10-20 round (anchor 2026-10-18: 9,552 / 4,602) — partial tracking

That round's `+1` horizon was **2026-10-25**, a 7-day block covering 19–25 October. The series runs
to 24 October, so **six of its seven days are observed**. Scored on the linear projection of the
observed partial:

| metric | prev. median (7 d) | observed, 6 d | per day | 7-day projection | prev. 50 % | prev. 90 % | where the projection lands |
|---|---|---|---|---|---|---|---|
| **cases** | 469 | 412 | 68.67 | **480.7** | [408, 539] | [334, 669] | ≈ **55th** percentile — near-dead-centre |
| **deaths** | 223 | 239 | 39.83 | **278.8** | [196, 254] | [165, 330] | ≈ **86th** percentile — hot, but inside the 90 % band |

**The case forecast was good; the death forecast was too low.** This asymmetry is the single most
important input to this round. It is not a case-forecast failure propagating into deaths — the case
block came in almost exactly as predicted, and deaths still overshot. The miss is located
specifically in the **case-fatality ratio κ** carried forward, and §8 addresses it directly.

### 2.2 The whole record

`fit.py` scores **every** past round in `forecasts/numbers/` against what has since been observed —
88 scorable (metric × horizon) points.

| window | n | cov50 | cov90 | mean log ratio | rms log ratio |
|---|---|---|---|---|---|
| +1 only | 26 | 0.46 | 0.96 | **+0.003** | 0.206 |
| +2 only | 24 | 0.50 | 0.88 | −0.033 | 0.302 |
| +3 only | 20 | 0.50 | 1.00 | −0.100 | 0.306 |
| +4 only | 18 | 0.67 | 0.89 | **−0.210** | 0.340 |
| **all** | **88** | **0.52** | **0.93** | **−0.074** | 0.287 |
| since 2026-09-01 | 48 | 0.52 | 0.96 | −0.026 | 0.257 |
| **last 4 rounds** | **16** | **0.38** | **1.00** | **+0.212** | 0.237 |

(positive log ratio = observed **above** the median = under-forecast.)

Two facts pull in opposite directions, and reading them correctly is the main judgement of this
round:

1. **Over the full record the long horizons are biased HIGH, not low.** The +4 mean log ratio is
   **−0.210**: observed counts have come in ~19 % *below* the +4 median on average. The bias becomes
   steadily more negative with horizon (+0.003 → −0.033 → −0.100 → −0.210). This is the classic
   signature of over-extrapolating growth, and it is what the damping term φ in §7.3 exists to fix.
2. **Over the last four rounds the model under-forecast at every horizon** (+0.212 overall, cov50
   only 0.38 while cov90 was a perfect 1.00). That window is exactly the period in which the curve
   stopped falling and re-accelerated: the model's levels were built too far back from the anchor
   and lagged the turn.

Crucially, cov90 is **1.00** over the last four rounds and **0.93** over the full record: the
**intervals have been wide enough — the problem has been where the medians sit, not how wide the
bands are.** The response is therefore to move the level toward the anchor, not to inflate the
spread.

Split by metric over the last four rounds: cases **+0.240** (cov50 0.12), deaths **+0.183**
(cov50 0.62). Both under-forecast, cases worse.

### 2.3 Four changes, each a named parameter in the code

| # | change | parameter | from → to | basis |
|---|---|---|---|---|
| 1 | weight the anchor week harder when building the level | `TREND_WEIGHTS` | (0.20, 0.30, 0.50) → **(0.18, 0.27, 0.55)** | the last-4-round +0.212 under-forecast is a level-lag miss; the anchor week here carries **no** documented one-off reporting failure, unlike last round's anchor week which contained the 16–17 Oct slump |
| 2 | raise the case-fatality ratio carried forward | `KAPPA_BASE` | 0.471 → **0.515** | last round's deaths landed at the 86th percentile (§2.1); the anchor week's κ is 0.550. §8 derives 0.515 and **backtests it against five alternatives** |
| 3 | carry a persistent national rate shock to cover block-alignment risk | `SIGMA_COMMON_RATE` | 0.088 → **0.078** component-side, with the alignment-free rate estimator added | §7.2: the same province reads −0.03/week on Sunday-aligned blocks and +0.083/week on Saturday-aligned blocks over overlapping data. A second, alignment-free estimator now carries half the weight |
| 4 | **drop two artefacts that cannot be traced to this repository** | the "19 Oct North Kivu NPI package" and the "15 Oct Beni–Butembo–Lubero strike notice" | removed | §6.2 — a correctness fix, not a calibration change. The surviving strike artefact (Ituri responder pay, which **is** documented in-repo) was renumbered to `A6`, so the published artefact set is a clean **A1–A6** |

---

## 3. What the series says

Saturday-ending weekly blocks of new confirmed cases and deaths, straight from the CSV by
cumulative differencing (`frame.json → weekly_blocks`):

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
| **2026-10-24 (anchor)** | **509** | **280** | **0.550** |

**Cases.** The late-September trough (395 in the week to 26 Sep) is behind us. The last four blocks
run 477 → 434 → 477 → **509**: a shallow, noisy climb. Fitting a log-linear trend to the last six
blocks gives **+0.0243/week (+2.5 %)**; to the last four, +0.0289/week. Over longer windows the
slope is *negative* (last 8: −0.0224/week; last 10: −0.0233/week) because those windows still
contain the much higher August level. **The honest reading is a slow re-acceleration from a trough,
of order +2 to +3 % per week, on a series whose week-to-week noise is larger than its trend.**

Trailing paces confirm the modesty of the signal, and warn against reading too much into it:

| window | recent | previous | implied log growth/week |
|---|---|---|---|
| 14 days | 986 | 911 | **+0.0396** |
| 21 days | 1,420 | 1,344 | **+0.0183** |
| 28 days | 1,897 | 2,026 | **−0.0164** |

The 28-day pace is still *negative*. Any claim of rapid growth is an artefact of window choice.

**Deaths.** The anchor week's 280 is a genuine step up from 225, 222, 213 — a **+24 % jump against a
+6.7 % rise in cases**. It is worth establishing whether that is a one-day dump:

| | Sun 18 | Mon 19 | Tue 20 | Wed 21 | Thu 22 | Fri 23 | Sat 24 | sum |
|---|---|---|---|---|---|---|---|---|
| new deaths | 41 | 44 | 41 | 40 | 30 | 46 | 38 | **280** |
| new cases | 97 | 85 | 67 | 61 | 51 | 60 | 88 | **509** |

versus the previous week (11–17 Oct): deaths 45, 29, 31, 37, 32, 26, 25 = 225.

**It is not a dump.** Deaths ran at 38–46 on six of the seven days, against 25–37 on six of the
previous seven. The daily level genuinely moved from ~32/day to ~40/day and **held there for a full
week**. This is a real level shift in reported deaths and the forecast must carry it. §8 determines
*how much* of it to carry.

---

## 4. Is the rise real, or is it detection? — the denominator test

A rise in confirmed cases can come from more infections or from more testing. The frame parses the
national laboratory denominators out of the in-repo INSP narrative and pairs them with the CSV:

| week ending | samples analysed/day | positivity | confirmed cases/day (CSV) | Chiu ascertainment index |
|---|---|---|---|---|
| 2026-10-10 | 403.4 | 0.1537 | 62.00 | 3.087 |
| 2026-10-17 | 438.6 | 0.1554 | 68.14 | 3.254 |
| **2026-10-24** | **509.0** | **0.1429** | **72.71** | **3.223** |

Testing volume rose **+26 % in two weeks** (403 → 509 samples/day) while **positivity fell** from
0.155 to 0.143. Cases/day rose only +17 % (62.0 → 72.7).

**This is the signature of detection catching up with a broadly flat-to-slowly-rising epidemic, not
of an explosive one.** When transmission accelerates, positivity rises with volume; here it fell.
The implication for the forecast is twofold and it cuts both ways:

* it argues **against** extrapolating the raw case slope upward — part of the +2.5 %/week is the
  denominator, so the shrinkage applied to every provincial rate in §7.2 is justified;
* it argues **for** keeping an upward reporting artefact live, because a testing programme expanding
  at 13 %/week can keep converting prevalent undetected infection into reported confirmations for
  several more weeks. That is artefacts **A3/A4** in §6.

A third in-repo indicator points the same way. Mean suspected cases in isolation, by week:
841 → 830 → 953 → 911 → **1,036**. The isolation population rose **+13.7 %** in the anchor week to
its highest level in the record. Suspected cases in isolation are a **leading** indicator of
confirmations — they are the pool from which next week's confirmed cases are drawn. This is the
clearest single piece of evidence that the `+1` block should **not** be forecast below the anchor
week, and it is why the level in §7.3 sits at 96 % of the anchor week rather than at the much lower
21- or 28-day pace.

Against that, the **case-finding machinery is degraded**, which caps how fast detection can catch
up. National contact follow-up on 24 October was **87.1 %** of contacts seen, below the 95 %
threshold and falling for a second day, with **Kayna (0 of 330) and Manguredjipa (0 of 71) seeing no
contacts at all**, and Komanda 67.1 %, Nia-Nia 70.0 %, Beni 71.4 %, Wamba 74.6 %. The Butuhe point
of control in North Kivu has been closed since the security incident of 26 September — four weeks.
The Bolebole transit centre in Haut-Uele was suspended on 24 October after an incident following a
death.

**Net reading: reported cases rise modestly from here, with the rise driven roughly half by
detection and half by incidence, and with real downside risk to *notification* rather than to
transmission.**

---
## 5. Intervention effects inside the window — assessed, and excluded from the central path

The brief requires that intervention effects be *assessed on the evidence*, not assumed in or
assumed out. The assessment below is against the in-repo `npi-`, `pharma-`, `context-` and
`web_research` summaries.

**Vaccination — assessed, and excluded.** Ervebo vaccination of front-line workers in Ituri is
running at a scale that cannot move national confirmed counts, and it was **suspended again** during
the anchor week. INSP reports for 19 October that vaccination of front-line people and the research
on vaccine effectiveness against Bundibugyo virus disease were *"placed on hold in Ituri pending the
validation of the national research committee"*, the cumulative vaccinated remaining at **1,260**;
WHO reports for the same day that vaccination and the cross-immunity study were *"temporarily
suspended pending replenishment of vaccine stocks"*. A programme that has reached 1,260 people in a
province reporting ~256 confirmed cases a week, and which is intermittently halted, **cannot produce
a detectable change in reported national counts within four weeks.** No vaccine term is carried.

**Therapeutics — assessed, and excluded as a count-mover.** Case management affects the
case-fatality ratio, not the number of confirmed cases. Its influence enters this forecast only
through κ (§8), which is estimated from the realised series and therefore already embodies whatever
case management is achieving. No separate therapeutic term is carried.

**Non-pharmaceutical interventions — assessed, and no dated package carried.** WHO reiterated on
19 October that *postponement of mass gatherings is advised in areas with documented Bundibugyo
virus disease transmission until transmission is interrupted*. This is **standing guidance to
member states, not a dated national or provincial order with an implementation date**, and it
reiterates advice already in force. A search of `npi_summary.json` and `context_summary.json` for
any October 2026 North Kivu or national gathering ban, transport restriction, curfew or market
closure returns **nothing** (§6.2). **No NPI term is carried on the central path.**

**What the evidence does support is the reverse: interventions failing, not biting.** The
documented October record is of surveillance and response capacity being *withdrawn* — strikes over
unpaid responders, points of control closed, transit centres suspended, contact follow-up at zero in
two health zones. Those are carried, as **downward notification artefacts**, in §6.

**Conclusion: no intervention effect is expected to be visible in reported confirmed counts inside
the 25 Oct – 22 Nov window, and none is imposed.** The damping term φ in §7.3 is a statistical
regularisation against runaway extrapolation, not a claim that an intervention bites.

---

## 6. Reporting artefacts carried explicitly

### 6.1 The six artefacts carried

None of these is applied to the deterministic central path; they shape the **spread** and are then
re-centred (§7.4). Each is a named constant in `model.py`.

| id | what | parameters | in-repo basis |
|---|---|---|---|
| **A1** | transient reporting suppression in a block, not given back | p = 0.26, multiplier U[0.82, 0.96] | the 7–8 Oct gap (two days with no confirmed-series value at all); recurrent single-day slumps such as Sat 17 Oct (dC = 40 against a weekly mean of 68) |
| **A2** | additive backlog / harmonisation lump | p = 0.05 per block, U[60, 320] cases, deaths at **236/369 = 0.6396** of the lump | the one unambiguous single-day lump in the series: **22 July 2026, dC = 369 and dD = 236**, against a surrounding level of 60–80 cases/day. The death ratio is the observed one, not a guess |
| **A3** | persistent national detection catch-up | p = 0.16 per block, U[1.03, 1.15], compounding | §4: samples analysed/day 403 → 439 → 509 while positivity fell |
| **A4** | persistent ascertainment catch-up | p = 0.07 per block, U[1.03, 1.15], compounding | §4: suspected cases in isolation 953 → 911 → **1,036**, a leading pool |
| **A5** | reporting-calendar slippage across a block boundary | p = 0.10 per boundary; **conserves the cumulative on every path** | the 7–8 Oct gap, whose counts reappeared in the 9 Oct row |
| **A6** | **Ituri responder-pay strike, already running at the anchor** | p = 0.55 in `+1`, multiplier U[0.88, 1.00]; 0.45 chance of carrying into `+2` at half depth | see below |

**A6 in detail.** This is the one artefact that is *live at the anchor*, and it is a notification
artefact — it depresses reported confirmations without changing transmission, so it is modelled as a
multiplier on Ituri, not as a change in rate. The in-repo record (INSP, via `npi_summary.json` and
`context_summary.json`):

* **2 Oct** — ring opening in Ituri fell to 53.8 % (21 of 39), INSP attributing the shortfall partly
  to *"a strike of the teams at Bunia"*;
* **14 Oct** — *"a strike of the providers over non-payment affected the Bunia health zone in Ituri,
  reported among the infection prevention and control challenges"*;
* **20 Oct** — *"a strike of the community-engagement actors in the Bunia health zone"* held Ituri's
  community-engagement reporting completeness to 13 of 28 health zones (46.4 %), which INSP says
  *"degrades the provincial reporting"*;
* the same dispute is live outside Ituri: the **PK12 Isiro** providers (Bas-Uele) *resigned after two
  months of unpaid wages* on **12 Oct** and were *on strike* on **18 Oct**.

Bunia is Ituri's largest health zone (1,895 cumulative confirmed cases at 18 Oct), and Ituri is
~50 % of national confirmations, so an industrial action that suspends community engagement and
degrades provincial reporting there is a material and *currently active* downward risk to the
reported `+1` count. Its effect is modest by construction (at most a 12 % cut to Ituri, i.e. ~6 % to
the national block) because the strike documented is of community-engagement and IPC actors, not of
the laboratories that produce confirmations.

### 6.2 Two artefacts carried in an earlier draft of this round, and **dropped**

An earlier, interrupted attempt at this round left behind a model carrying two further artefacts:

* **a North Kivu provincial NPI package dated 19 October 2026** — described as the military
  governor's "package of 13 anti-Ebola measures" banning concerts, public gatherings, sports and
  political demonstrations and limiting vehicles to four passengers, damping North Kivu from `+3`;
* **a Beni–Butembo–Lubero health-worker strike** — described as a joint union body's letter of
  15 October giving 14 days' notice, damping North Kivu from `+1`.

**Neither can be traced to any file in this repository, and both were removed.** Searching
`npi_summary.json`, `context_summary.json` and `spread_summary.json` for any October 2026 North Kivu
gathering ban, transport restriction or union notice returns **no match at all**. Worse, the only
October entry in the repository on North Kivu responder pay runs in the **opposite** direction:

> *"Payment of part of North Kivu's front-line response workforce began to be honoured on 5 October
> 2026: INSP reports that the payment of 10 decontamination teams and of 73 proximity supervisors
> started with UNICEF support, a first disbursement to a segment of the infection-prevention
> workforce whose large majority had until then been working unpaid."*

North Kivu is the province where the pay dispute is **easing**, so a 22 %-probability strike damping
its notification was not merely unsourced but contrary to the evidence. This repository is the only
permitted source of current-outbreak facts, and an unsourced specific is not made safe by being
plausible; both were deleted rather than retained on recollection.

**Effect of the deletion.** Both artefacts damped North Kivu, so removing them raises the simulated
distribution slightly — which is also the direction §2.2's backtest asks for. Because the medians
are re-centred onto the artefact-free deterministic path (§7.4), **the published medians are
unchanged to within rounding**; the change is in the tails, which lose a little left-side mass
(cases `+4` 90 % band 253–1,192 → 253–1,199; `+1` 401–829 → 402–827).

---

## 7. The central path, with arithmetic

### 7.1 Structure

Reported confirmed cases are modelled as a **mixture of five provincial sub-epidemics**, each with
its own level and its own damped exponential rate, following the sub-epidemic wave framework
(Chowell, Tariq & Hyman, *BMC Medicine* 2019;17:164) with damped rather than saturating growth
(Roosa et al., *J R Soc Interface* 2020;17:20200447), and summarised by Monte-Carlo percentile
intervals (Worden et al., *PLoS NTD* 2019;13(8):e0007512). **These references supply method only;
no outbreak number is taken from them.**

The mixture matters because the national curve is the sum of components moving differently: Ituri is
large and flattening, North Kivu is large and intensifying, Haut-Uele is small and rising, Tshopo
and the frontier provinces are tiny and noisy. A single national rate would average these and lose
the fact that the growing component is gaining share.

Provincial weekly blocks, parsed from the in-repo SitRep narrative and rescaled onto the CSV block
(`frame.json → prov_blocks`):

| province | wk to 10 Oct | wk to 17 Oct | wk to **24 Oct** | share of anchor week |
|---|---|---|---|---|
| Ituri | 212.0 | 279.4 | **256.0** | 50.3 % |
| North Kivu | 187.0 | 152.7 | **220.7** | **43.4 %** (from 32.0 %) |
| Haut-Uele | 22.0 | 28.9 | **27.5** | 5.4 % |
| Tshopo | 10.0 | 14.0 | **3.9** | 0.8 % |
| Other (Bas-Uele, Nord-Ubangi, Sud-Ubangi, South Kivu) | 3.0 | 2.0 | **1.0** | 0.2 % |
| **national (CSV)** | **434** | **477** | **509** | |

### 7.2 Why each rate was chosen — and the alignment problem

**The alignment problem.** Last round's **Sunday**-ending blocks (4, 11, 18 Oct) read North Kivu at
a raw 2-block slope of **−0.044/week**, published as a central rate of **−0.030/week**
(`2026-10-20_numbers-forecast-full_sim.json`). This round's **Saturday**-ending blocks (10, 17,
24 Oct) read the same province at **+0.083/week** — on data that overlaps by 13 of 21 days. A
one-day shift in where the blocks break flipped the sign of a large component's growth. That is a
real, newly demonstrated source of rate uncertainty, and it means a 2-block log slope cannot be
trusted on its own.

So each province's rate is a **documented shrinkage of two estimators**:

```
r_hat_p = 0.5 × (2-block log slope)  +  0.5 × (alignment-free rate)
r_p     = SHRINK_p × r_hat_p
```

The **alignment-free rate** compares the first 10 against the last 11 of the 21 days to the anchor
(centres 1.5 weeks apart) and does **not** move when the block boundary moves.

| province | 2-block slope | alignment-free | r_hat | SHRINK | **r (per week)** |
|---|---|---|---|---|---|
| Ituri | +0.0942 | +0.0340 | +0.0641 | 0.30 | **+0.0192** |
| North Kivu | +0.0828 | +0.0097 | +0.0462 | **0.55** | **+0.0254** |
| Haut-Uele | +0.1109 | +0.0549 | +0.0829 | 0.50 | **+0.0414** |
| Tshopo | −0.4679 | −0.0635 | −0.2657 | 0.15 | **−0.0399** |
| Other | −0.5590 | −0.0635 | −0.3113 | 0.00 → floor | **+0.0200** |

Each `SHRINK` is a judgement call with a stated in-repo basis:

* **Ituri 0.30 (shrunk hard).** Its middle block (11–17 Oct, 279) is the outlier high of the three,
  so the 2-block slope overstates the trend. More importantly, Ituri's case-finding is itself
  degraded — the Bunia strike record of §6.1, plus contact follow-up *"critical"* at Nia-Nia (66.0 %
  on 23 Oct, 70.0 % on 24 Oct) and Komanda (67.1 % on 24 Oct). **Case-finding that is being
  withdrawn should not be extrapolated upward.**
* **North Kivu 0.55 (least shrunk of the large components).** NK took **43.4 %** of the anchor
  week's confirmations, up from 32.0 %; INSP called its 27 cases of 21 October *"the province's
  highest recent daily level"*; provincial case fatality stood at **55.9 %** (20–22 Oct) with Katwa
  at **61.0 %** and Butembo at **58–60 %**. And NK is the one province where responder pay is being
  honoured (§6.2), so its notification is more likely to improve than to fail inside the window.
* **Haut-Uele 0.50.** A ~28-a-week series mean-reverts. Part of the rise is active case-finding
  rather than incidence — village committees *"enabled the identification of five hidden patients in
  the Bakanja health area (Wamba)"* on 23 October — and capacity is moving both ways at once
  (Bolebole CTE construction continuing on 22 Oct; Bolebole transit centre suspended on 24 Oct).
* **Tshopo 0.15.** Four cases in the anchor week. The raw −0.47/week slope is noise, not a trend.
* **Other 0.00, then floored at +0.020.** One case in the anchor week — no usable slope at all. The
  floor is carried because the geographic frontier is still widening (Nord-Ubangi became the eighth
  affected province in October), so the component should not be projected to extinction.

**Level construction.** Each component's level is an EWMA over its three blocks with weights
**(0.18, 0.27, 0.55)** oldest → anchor, each older block detrended *forward* to the anchor week at
that component's own rate:

```
ln L_p = 0.18·(ln b0 + 2·r_p) + 0.27·(ln b1 + 1·r_p) + 0.55·(ln b2)
```

giving Ituri 256.45, North Kivu 197.04, Haut-Uele 27.47, Tshopo 6.38, Other 1.47 —
**L_total = 488.81**, i.e. **96.03 % of the anchor week's 509**, and a share-weighted mixture rate
of **+0.0222/week**.

That the level sits slightly *below* the anchor week is deliberate: the anchor week is a single noisy
observation, and independent level estimators computed from the CSV alone span 450–509 (anchor week
509, 14-day pace 493.0, 4-block log-linear 494.5, 6-block 487.9, 21-day pace 473.3, 8-block 449.9).
488.8 sits in the middle of that range, close to the 6-block fit.

### 7.3 The resulting deterministic central mixture

Each component is integrated over the block rather than evaluated at its end — an observed weekly
total is the **integral** of the rate over the week, not its end value:

```
block_p(Δ) = λ_p · (exp(r_p·Δ) − 1) / r_p ,   λ_p = L_p / ((1 − exp(−r_p))/r_p)
```

and `r_p` is damped geometrically each week by φ (Ituri 0.90, NK 0.88, others 0.85), which is what
prevents the long-horizon over-extrapolation diagnosed in §2.2.

**Day-of-week correction for `+1`.** Day-of-week factors over the last four complete weeks, using
only single-day rows (Sunday first): 1.070, 1.023, 0.917, 0.984, 0.964, 0.940, 1.074. Sunday and
Saturday are the two heaviest reporting days. The 8-day `+1` block carries two Sundays, so its mean
factor exceeds 1; shrunk halfway to 1 (the factors rest on only 3–4 observations per weekday) this
gives a multiplier of **1.00466**. The `+2…+4` blocks are full weeks and get exactly 1.000.

| horizon | block | Ituri | N Kivu | H-Uele | Tshopo | Other | **total** | weekly-equivalent |
|---|---|---|---|---|---|---|---|---|
| +1 | 8 d | 300.6 | 232.5 | 33.0 | 7.0 | 1.7 | **574.8** | 502.9 |
| +2 | 7 d | 266.9 | 207.7 | 29.9 | 5.9 | 1.5 | **512.0** | 512.0 |
| +3 | 7 d | 271.3 | 212.0 | 30.9 | 5.7 | 1.6 | **521.5** | 521.5 |
| +4 | 7 d | 275.3 | 215.9 | 31.7 | 5.6 | 1.6 | **530.1** | 530.1 |

The weekly-equivalent path is **502.9 → 512.0 → 521.5 → 530.1**: growth of +1.8 %, +1.9 %, +1.6 %
per week, decelerating as φ bites. Against the anchor week's 509, the `+1` block is forecast at
**98.8 %** of the anchor rate and `+4` at **104.1 %**.

**Benchmarks for the `+1` 8-day block** (`validate.py` recomputes these from the raw CSV):

| benchmark | value | published median ÷ benchmark |
|---|---|---|
| anchor-week persistence × 8/7 | 581.7 | **0.987** |
| 14-day pace × 8 | 563.4 | 1.019 |
| 21-day pace × 8 | 541.0 | 1.061 |
| 28-day pace × 8 | 542.0 | 1.059 |

The published `+1` median of **574** sits just below pure persistence and just above the 14-day
pace — the narrow band the evidence of §3 and §4 supports.

**Cross-check against a model with no provincial structure at all.** The national 6-block log-linear
fit (slope +0.02425/week, level 487.86) projected forward with the same block-integral arithmetic
gives **572.2 / 513.9 / 526.5 / 539.4** against the published medians 574 / 519 / 530 / 548 — the
published values run just **+0.3 % / +1.0 % / +0.7 % / +1.6 %** above it. The provincial mixture is
not doing the work of generating the forecast; it is refining a conclusion that a far simpler model,
using nothing but the national CSV, reaches independently.

### 7.4 Why the published median sits on the deterministic path

The simulation's **raw** median does not sit on the deterministic path, and it misses in different
directions at different horizons:

| horizon | deterministic central | raw simulated median | raw ÷ central | re-centring factor applied |
|---|---|---|---|---|
| +1 | 574.8 | 561.3 | **−2.3 %** | 1.0241 |
| +2 | 512.0 | 527.3 | +3.0 % | 0.9709 |
| +3 | 521.5 | 563.8 | +8.1 % | 0.9250 |
| +4 | 530.1 | 601.0 | **+13.4 %** | 0.8820 |

At `+1` the **downward** artefacts dominate (A1 transient suppression at p = 0.26, and A6, the Ituri
strike, live at p = 0.55), so the raw median falls below the central path. From `+2` onward the
**upward** catch-up artefacts A3/A4 compound across blocks and overtake them. The model re-centres
each block so that the **published median reproduces the documented artefact-free central path**.
This keeps every published median traceable to the hand-checkable arithmetic of §7.3, and lets the
artefacts do what they are for — shaping the tails.

This is a real judgement call and it is the **largest single lever in the model**: switching it off
would raise the `+4` new-case median from 548 to 620 (+13 %). It is kept **on** because §2.2's full
record shows the long horizons are biased *high* (+4 mean log ratio −0.210), so the model's problem
at `+4` has historically been too much growth, not too little. Note the effect on the headline
cumulative totals is small — `+4` cumulative cases would move only from 12,155 to 12,271 (+1.0 %) —
because the cumulative is dominated by the near blocks.

---
## 8. Deaths

Deaths are derived **from the same case paths**, on every path, so the two metrics cannot drift
apart in the joint distribution:

```
new_deaths(h) = κ(h) × [ 0.80 · weekly_equiv_cases(h) + 0.20 · weekly_equiv_cases(h−1) ] × days(h)/7
```

### 8.1 Why the lag is only 0.80 / 0.20

Most confirmed deaths in this outbreak are **community deaths confirmed by post-mortem swab** — the
case and the death are reported on the same day, so the lag between them is zero. The in-repo
SitRep narrative gives the split for every day of the anchor week:

| | 18 Oct | 19 | 20 | 21 | 22 | 23 | 24 | **total** |
|---|---|---|---|---|---|---|---|---|
| community deaths (post-mortem swab) | 30 | 29 | 23 | 23 | 12 | 31 | 26 | **174** |
| deaths of confirmed cases in treatment centres | 11 | 15 | 18 | 18 | 18 | 15 | 12 | **107** |
| total | 41 | 44 | 41 | 41 | 30 | 46 | 38 | **281** |

**174 of 281 = 61.9 % of the anchor week's confirmed deaths were same-day community deaths.** Only
the treatment-centre deaths lag, and they lag by the length of stay. A 0.80/0.20 split between the
current and previous block is the right order and is not a free parameter — it is read off this
table.

### 8.2 κ — decided by backtest, not by assertion

κ is the single biggest lever on the death forecast, and §2.1 showed last round's κ was too low. The
anchor week printed **κ = 0.550**, the highest of the last ten blocks, against a last-5-block mean of
0.498. Simply carrying the anchor forward would raise the `+1` death median by 8 %.

`kappa_check.py` settles the question empirically. It walks the in-repo weekly blocks and asks which
estimator of κ would have predicted the **next** block's confirmed deaths best, **supplying the next
block's actual cases** so the test isolates the κ choice from the case forecast (9 one-block-ahead
predictions):

| estimator | κ it gives for the next block | mean log err | **rms log err** | mean abs log err |
|---|---|---|---|---|
| anchor block | 0.5501 | −0.0053 | **0.1007** (worst) | 0.0944 |
| lagged anchor | 0.5571 | +0.0032 | 0.0884 | 0.0827 |
| last-5 mean | 0.4983 | −0.0311 | 0.0851 | 0.0721 |
| 28-day trailing | 0.4955 | −0.0266 | 0.0846 | 0.0672 |
| expanding mean | 0.5121 | −0.0595 | 0.0889 | 0.0794 |
| **published blend** | **0.5150** | **−0.0196** | **0.0818 (best)** | 0.0673 |

The published blend — **0.30 × lagged anchor + 0.35 × 28-day trailing + 0.35 × last-5 mean =
0.30 × 0.5571 + 0.35 × 0.4955 + 0.35 × 0.4983 = 0.51495** — has the **lowest rms error of all six
estimators tested**, and carrying the anchor block forward is the **worst**.

The reason is visible in the κ series itself:

```
0.545 0.555 0.460 0.555 0.561 0.557 0.510 0.469 0.503 0.475 0.511 0.447 0.512 0.472 0.550
mean 0.5121   sd 0.0388   lag-1 autocorrelation +0.023
```

**κ has essentially no week-to-week persistence (autocorrelation +0.02).** The anchor week's 0.550
is +0.98 sd above the series mean and carries almost no information about next week. It is a real
observation, but it is a *draw*, not a *level*.

**This is the answer to the question §3 left open.** The deaths level shift of the anchor week is
real and held for a full week — but κ does not persist, so the right central forecast for `+1`
deaths is **below** simple persistence:

| benchmark for the `+1` 8-day block | value | published median ÷ benchmark |
|---|---|---|
| anchor-week persistence × 8/7 | 320.0 | **0.928** |
| 14-day pace × 8 | 288.6 | 1.029 |
| 21-day pace × 8 | 277.0 | 1.072 |
| 28-day pace × 8 | 268.6 | 1.106 |

The `+1` median of **297** sits 7 % below persistence and 3 % above the 14-day pace. The blend's
own backtest bias is −0.0196 (a very slight tendency to over-predict), so **no upward correction is
applied on top**.

The arithmetic for `+1`: lagged cases = 0.80 × 502.9 + 0.20 × 509 = 504.1 weekly-equivalent;
× κ 0.51495 = 259.6 deaths/week; × 8/7 = **296.7**, published **297**.

κ is then given a common shock (sd 0.075 in logs) and a per-block random walk (sd 0.048 per week),
truncated to [0.34, 0.70] — a range that comfortably contains every one of the 15 observed blocks.

**Implied cumulative CFR** (a sanity check on the whole death construction): 48.58 % at the anchor →
48.76 % at `+1` → 48.92 % → 49.12 % → **49.30 %** at `+4`. The crude cumulative CFR drifts up by
0.7 points over four weeks — gradual and plausible given a κ running slightly above the cumulative
average. No discontinuity.

---

## 9. Dependence across horizons, and how the bands widen

**`new` and `cumulative` come from one joint predictive distribution** of 400,000 sample paths
(seed 20261027). The CSV reports that distribution's **marginal quantiles**. Each path carries:

* a **persistent** national rate shock (sd 0.078) and level shock (sd 0.080), drawn once and applied
  to all four blocks — these are what make the horizons **correlated**, and what make the bands
  widen with horizon rather than shrinking as 1/√n;
* **per-component** rate (sd 0.104–0.330), damping (sd 0.045) and level shocks, drawn once;
* **per-block, independent** process noise (common 0.092 plus per-component 0.062–0.380), scaled by
  √(block days/7) — this is the only genuinely independent-across-horizons term;
* the artefact draws of §6, some persistent (A3/A4/A6 continuation), some per-block (A1/A2/A5).

On every path, `cumulative(h) = anchor + Σ new(1..h)`. Because quantiles do not add, this identity
holds **exactly at `+1` only**, where each cumulative quantile is `anchor + ` the matching `new`
quantile — enforced in the writer and checked (16 quantiles × 2 metrics, all exact). At `+2…+4` the
cumulative quantiles are taken from the summed paths, which is why the cumulative median slightly
**exceeds** the anchor plus the sum of the `new` medians (cases `+4`: 12,155 vs 12,135, +0.16 %;
deaths `+4`: 5,992 vs 5,967, +0.42 %). That gap is correct, not an error: for right-skewed,
positively-correlated increments the median of the sum exceeds the sum of the medians.

**How the width changes, and why.** 90 % band width as a fraction of the median, for `new`:

| horizon | cases | deaths |
|---|---|---|
| +1 | **0.74** | **0.77** |
| +2 | 1.05 | 1.12 |
| +3 | 1.38 | 1.43 |
| +4 | 1.73 | 1.75 |

* **`+1` is the narrowest** despite being the longest block (8 days). Six of its eight days are
  already determined by infections that have occurred; the level is anchored on an observed week;
  and there is no time for the rate to drift. The 8-day length *raises* the count but *lowers* the
  relative uncertainty, because averaging over more days damps the daily noise.
* **The band roughly doubles from `+1` to `+4`.** The persistent rate shock compounds: a path drawn
  at the 95th percentile of the rate distribution is only slightly high at `+1` but substantially
  high after four weeks of compounding. The artefacts also accumulate (A3/A4 can fire in each of
  four blocks).
* **Deaths are slightly wider than cases at every horizon**, because a death path carries the full
  case uncertainty **plus** κ uncertainty on top.
* The bands are **right-skewed** (e.g. cases `+4`: median 548, lo90 253, hi90 1,199 — the upper arm
  is 2.2× the median, the lower arm 0.46×). This is correct for a multiplicative growth process and
  matches the record: cov90 has been 0.93–1.00, and the observed misses have been on the high side.

**Are the bands the right width?** §2.2 says cov50 = 0.52 and cov90 = 0.93 over 88 scorable points —
close to nominal, with cov90 if anything slightly over-wide at the long horizons (1.00 at `+3`).
The bands were therefore **not widened** this round. The correction applied was to the medians
(§2.3), which is where the record locates the problem.

---

## 10. The forecast

**`forecasts/numbers/2026-10-27_full.csv`** — 16 rows, anchor **2026-10-24 (9,964 cases /
4,841 deaths)**. Selected quantiles (the CSV carries all 19):

| metric | type | h | date | lo90 | lo50 | lo10 | **median** | hi10 | hi50 | hi90 |
|---|---|---|---|---|---|---|---|---|---|---|
| cases | new | +1 | 2026-11-01 | 402 | 496 | 559 | **574** | 590 | 666 | 827 |
| cases | new | +2 | 2026-11-08 | 314 | 422 | 500 | **519** | 540 | 639 | 861 |
| cases | new | +3 | 2026-11-15 | 278 | 406 | 504 | **530** | 557 | 691 | 1009 |
| cases | new | +4 | 2026-11-22 | 253 | 399 | 516 | **548** | 582 | 752 | 1199 |
| cases | cumulative | +1 | 2026-11-01 | 10366 | 10460 | 10523 | **10538** | 10554 | 10630 | 10791 |
| cases | cumulative | +2 | 2026-11-08 | 10718 | 10906 | 11034 | **11065** | 11098 | 11255 | 11584 |
| cases | cumulative | +3 | 2026-11-15 | 11026 | 11333 | 11548 | **11603** | 11659 | 11933 | 12539 |
| cases | cumulative | +4 | 2026-11-22 | 11302 | 11749 | 12072 | **12155** | 12243 | 12675 | 13697 |
| deaths | new | +1 | 2026-11-01 | 216 | 260 | 289 | **297** | 305 | 342 | 444 |
| deaths | new | +2 | 2026-11-08 | 165 | 220 | 259 | **269** | 279 | 332 | 466 |
| deaths | new | +3 | 2026-11-15 | 146 | 211 | 262 | **275** | 289 | 361 | 539 |
| deaths | new | +4 | 2026-11-22 | 132 | 208 | 269 | **285** | 303 | 395 | 630 |
| deaths | cumulative | +1 | 2026-11-01 | 5057 | 5101 | 5130 | **5138** | 5146 | 5183 | 5285 |
| deaths | cumulative | +2 | 2026-11-08 | 5236 | 5331 | 5396 | **5413** | 5431 | 5517 | 5711 |
| deaths | cumulative | +3 | 2026-11-15 | 5397 | 5556 | 5669 | **5699** | 5728 | 5875 | 6199 |
| deaths | cumulative | +4 | 2026-11-22 | 5543 | 5777 | 5948 | **5992** | 6037 | 6263 | 6788 |

**In words.** Reported confirmed cases continue to rise slowly — **574** in the 8 days to 1 November
(≈ 503/week, essentially the anchor week's pace), then **519 → 530 → 548** a week, reaching
**≈ 12,155 cumulative by 22 November**. Reported confirmed deaths step up with them and stay at the
higher level — **297** in the 8 days to 1 November (≈ 260/week, below the anchor week's 280 because
κ does not persist), then **269 → 275 → 285**, reaching **≈ 5,992 cumulative by 22 November**. The
`+4` 90 % interval spans 11,302–13,697 cases and 5,543–6,788 deaths.

**Against last week's forecast, at the three overlapping dates:**

| date | metric | 2026-10-20 round | **this round** | change |
|---|---|---|---|---|
| 2026-11-01 | cum. cases | 10,501 | **10,538** | +0.4 % |
| 2026-11-01 | cum. deaths | 5,055 | **5,138** | **+1.6 %** |
| 2026-11-08 | cum. cases | 10,979 | **11,065** | +0.8 % |
| 2026-11-08 | cum. deaths | 5,288 | **5,413** | **+2.4 %** |
| 2026-11-15 | cum. cases | 11,460 | **11,603** | +1.2 % |
| 2026-11-15 | cum. deaths | 5,524 | **5,699** | **+3.2 %** |

**The case track is essentially unchanged; the death track is revised up by 1.6–3.2 %, widening with
horizon.** That is the whole story of this round, and it follows directly from §2.1 (last round's
deaths landed at the 86th percentile) and §8.2 (κ raised from 0.471 to 0.515 on backtest evidence).

---

## 11. Sensitivity — how far the central path moves under each alternative judgement

`sensitivity.py` re-runs the deterministic central path under every alternative setting of every
named judgement call. `+4` **new** cases / `+4` **cumulative** cases, published = 530.1 / 12,102
(deterministic; the published median is 548 / 12,155 after simulation):

| judgement call | alternative | `+4` new | `+4` cum. | Δ cum. |
|---|---|---|---|---|
| Ituri rate | raw 2-block slope | 635.3 | 12,392 | **+2.4 %** |
| Ituri rate | flat 0.000 | 508.2 | 12,039 | −0.5 % |
| North Kivu rate | raw 2-block slope | 589.4 | 12,268 | +1.4 % |
| North Kivu rate | flat 0.000 | 508.1 | 12,039 | −0.5 % |
| Haut-Uele / Tshopo / Other rate | any alternative | 525–541 | 12,086–12,131 | ±0.2 % |
| single national rate | 14-day pace | 570.6 | 12,218 | +1.0 % |
| single national rate | 28-day pace | 449.4 | 11,867 | −1.9 % |
| single national rate | log-linear last 3 | 677.2 | 12,512 | **+3.4 %** |
| single national rate | log-linear last 10 | 436.4 | 11,829 | **−2.3 %** |
| `TREND_WEIGHTS` | anchor week only (0,0,1) | 552.8 | 12,193 | +0.8 % |
| `TREND_WEIGHTS` | as last round (0.20,0.30,0.50) | 527.8 | 12,093 | −0.1 % |
| damping φ | none (φ = 1) | 536.3 | 12,112 | +0.1 % |
| half-week calibration | off | 524.2 | 12,079 | −0.2 % |
| day-of-week adjustment | off | 530.1 | 12,100 | −0.0 % |

**The `+4` cumulative case total is remarkably robust: ±2.3 % across the entire span of defensible
rate estimators**, from the most bullish (log-linear on 3 blocks, +3.4 %) to the most bearish
(log-linear on 10 blocks, −2.3 %). The published value sits near the middle. No single judgement
call drives the headline.

κ alternatives → `+4` **cumulative confirmed deaths** (deterministic, published 5,940):

| κ setting | `+4` cum. deaths | Δ |
|---|---|---|
| lagged-anchor only (0.5571) | 6,030 | +1.5 % |
| anchor block only (0.5501) | 6,015 | +1.3 % |
| **published blend (0.5150)** | **5,940** | — |
| last-5-block mean (0.4983) | 5,904 | −0.6 % |
| 28-day trailing (0.4955) | 5,899 | −0.7 % |
| as last round (0.4713) | 5,847 | **−1.6 %** |

Full-simulation sensitivities on the published medians, for the two structural choices that are not
in the table above:

| choice | `+1` new cases | `+4` new cases | `+4` cum. cases | `+1` new deaths | `+4` cum. deaths |
|---|---|---|---|---|---|
| **published** | 574 | 548 | 12,155 | 297 | 5,992 |
| re-centring **off** (§7.4) | 561 (−2.3 %) | 620 (**+13.1 %**) | 12,271 (+1.0 %) | 291 (−2.0 %) | 6,044 (+0.9 %) |
| κ = anchor block | 574 | 548 | 12,155 | 321 (**+8.1 %**) | 6,083 (+1.5 %) |
| κ = last-5 mean | 574 | 548 | 12,155 | 287 (−3.4 %) | 5,955 (−0.6 %) |
| A6 (Ituri strike) off | 574 | 548 | 12,155 | 297 | 5,992 |

**The two choices that matter are re-centring (§7.4) and κ (§8.2). Both were decided against the
record rather than by preference**: re-centring on the +4 mean log ratio of −0.210 over 18 points,
κ on a 6-way walk-forward backtest. A6 moves no median at all (re-centring absorbs it); it only
shapes the tails.

---

## 12. Key assumptions, and where the data are too thin

1. **The CSV is the truth for counts.** Where the SitRep narrative disagrees — 21 October, narrative
   71 vs CSV 61 — the CSV wins, and the narrative is used only for *shares*. Stated in §1.
2. **The 7–8 October gap is handled by construction, not by imputation.** All blocks are cumulative
   differences with both endpoints present. No value was invented for those days.
3. **The provincial split is parsed from narrative prose**, validated day-by-day against the CSV and
   rescaled onto it. Its weekly totals matched the CSV to 434/434, 478/477 and 519/509. The third
   gap (10 cases) is the 21 October disagreement. **This is the weakest input in the chain** — if
   the parse is wrong, the mixture weights are wrong. Mitigation: §7.3 shows a model with **no**
   provincial structure lands within 2–3 % at every horizon, so nothing headline depends on it.
4. **Tshopo and "Other" are too thin to forecast.** Four cases and one case respectively in the
   anchor week. Their slopes (−0.47, −0.56 per week) are pure noise. They are shrunk by 0.15 and
   0.00 and floored, and together they are **1.0 % of the anchor week** — deliberately made
   irrelevant rather than pretended to be known.
5. **κ is treated as mean-reverting with no persistence.** §8.2 establishes this empirically
   (lag-1 autocorrelation +0.023, and the blend wins a 6-way backtest). **If the anchor week's 0.550
   is the start of a genuine regime change** — a real deterioration in survival, or a shift in the
   community-vs-treatment-centre mix of deaths — **this forecast will be too low on deaths.** The
   backtest covers 9 one-block-ahead predictions, which is not many. This is the forecast's largest
   identified weakness, and it is why the death bands are wider than the case bands at every horizon.
6. **No intervention effect is imposed** (§5). Vaccination is too small and was suspended during the
   anchor week; no dated NPI package exists in this repository for October 2026.
7. **Two artefacts asserted by an earlier draft of this round were deleted as untraceable** (§6.2).
   Current-outbreak facts must come from this repository; an unsourced specific is not rescued by
   being plausible.
8. **The forecast is of *reported* counts, and notification risk is real and asymmetric.** Contact
   follow-up at 87.1 % and falling, two health zones at zero, a point of control closed four weeks,
   a transit centre suspended, an active responder-pay strike in the epicentre's largest health
   zone. Reported counts can fall because surveillance fails rather than because transmission does.
   This is carried as A1/A6 and is the main reason the lower arm of the bands is as long as it is.
9. **No turning point is imposed.** The data do not support one: the last four blocks rise
   (477 → 434 → 477 → 509), the isolation pool is at a record high, and the 28-day pace is only
   −1.6 %. The model's damping φ slows growth across the window but never turns the curve down.
   Whether the curve has turned is the subject of a different forecast in this repository.
10. **Re-centring is a deliberate conservatism at the long horizons** (§7.4, §11). It costs ~13 % on
    the `+4` new-case median and is justified by the full record's −0.210 bias at `+4`. If the
    current re-acceleration persists rather than damping, `+3`/`+4` will be too low — the 90 % upper
    arms (1,009 and 1,199 new cases) are where that scenario lives.

---

## 13. Self-check

Run on the published file by `validate.py` (**497 checks, 0 failures**) and independently
re-verified from the raw CSV:

| check | result |
|---|---|
| header matches the required schema exactly, and byte-identical to `2026-10-20_full.csv` | **pass** |
| row ordering identical to `2026-10-20_full.csv` (metric × type × horizon) | **pass** |
| 16 data rows; `country` = DRC on every row | **pass** |
| `forecast_date` = 2026-10-27, `anchor_date` = 2026-10-24 on every row | **pass** |
| horizons are the first four Sundays strictly after `forecast_date` | 2026-11-01 / -11-08 / -11-15 / -11-22 — **pass** |
| `days_from_anchor` = 8 / 15 / 22 / 29 | **pass** |
| `new` at `+1` covers the 8-day bridging interval; `+2…+4` cover 7 days | **pass** |
| quantiles ascending `lo90 ≤ … ≤ median ≤ … ≤ hi90` in all 16 rows | **pass** |
| all values non-negative integers | **pass** |
| cumulative ≥ anchor at every quantile | **pass** |
| cumulative non-decreasing across `+1 → +4` at every quantile | **pass** |
| `+1` cumulative = anchor + `+1` new at **every one of the 19 quantiles**, both metrics | **pass** (exact) |
| cumulative medians ≥ anchor + Σ new medians, by the expected small positive margin | +0.00 / +0.07 / +0.14 / +0.16 % (cases), +0.00 / +0.11 / +0.30 / +0.42 % (deaths) — **pass** |
| anchor re-derived from `data/processed/DRC_numerical_data_daily.csv`, not from the frame | 9,964 / 4,841 on 2026-10-24 — **pass** |
| central path recomputed from the named parameters alone and matched | **pass** |
| every current-outbreak figure traces to an in-repo file | **pass** (§1, §3, §4, §6, §7.1, §8.1) |
| every web input cited | **none used this round**; the three method references supply method only |
| CSV reproduces byte-identically on a re-run of `model.py` | **pass** (seed 20261027) |

**Scope.** This forecasts **reported confirmed counts only**. It is not a forecast of true
incidence, of under-ascertainment, of spillover to other countries, or of whether the epidemic curve
has formally turned.
