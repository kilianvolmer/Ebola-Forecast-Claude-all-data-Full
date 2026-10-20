# Four-week-ahead reported-numbers forecast — 2026 Bundibugyo virus disease outbreak, DR Congo

**forecast_date** 2026-10-20 · **information cutoff** 2026-10-20T00:00Z (pipeline issue time) · **country** DRC only
**Output** `forecasts/numbers/2026-10-20_full.csv` (16 rows: cases/deaths × new/cumulative × +1…+4)

This forecast is about **reported confirmed counts only** — the two national series
`national_cumulative_confirmed_cases` and `national_cumulative_confirmed_deaths` in
`data/processed/DRC_numerical_data_daily.csv`. It says nothing about true incidence, about
under-ascertainment, about spillover to other countries, or about whether the epidemic curve has
formally turned.

**Scripts — every CSV value is produced by these, none is typed in** (run with `/usr/bin/python3 -I`,
which carries numpy):

| file | role |
|---|---|
| `reasoning/code/2026-10-20_numbers-forecast-full_fit.py` | reads the in-repo series and summaries; derives the anchor, the horizons, the anchor-aligned weekly blocks, the provincial daily splits (parsed from the in-repo SitRep narrative and validated day-by-day against the CSV), the national and provincial laboratory denominators, κ; scores every past round; writes the frame |
| `reasoning/code/2026-10-20_numbers-forecast-full_frame.json` | the frame — the only source of outbreak numbers the model consumes |
| `reasoning/code/2026-10-20_numbers-forecast-full_model.py` | the joint predictive simulation and the CSV writer |
| `reasoning/code/2026-10-20_numbers-forecast-full_sim.json` | parameters, deterministic central path, re-centring factors, the 16 rows |
| `reasoning/code/2026-10-20_numbers-forecast-full_sensitivity.py` | how far the central path moves under each alternative setting of every named judgement call |
| `reasoning/code/2026-10-20_numbers-forecast-full_validate.py` | independent re-derivation from the raw series, the full self-check, the central-path arithmetic recomputed from the parameters alone (**225 checks, 0 failures — VALIDATION PASS**) |

---

## 1. Anchor and horizons

`data/processed/DRC_numerical_data_daily.csv` runs to **2026-10-18**, the last date on or before the
cutoff carrying either cumulative confirmed cases or cumulative confirmed deaths. The validator
re-derives this from the raw CSV rather than trusting the frame.

| | value |
|---|---|
| **anchor_date** | **2026-10-18** (a **Sunday**) |
| **anchor cumulative confirmed cases** | **9,552** |
| **anchor cumulative confirmed deaths** | **4,602** |
| cumulative crude CFR at the anchor | **48.18 %** |

| horizon | date | days_from_anchor | block covered | block length |
|---|---|---|---|---|
| +1 | 2026-10-25 | **7** | 19 – 25 Oct inclusive | **7 days (bridging interval)** |
| +2 | 2026-11-01 | 14 | 26 Oct – 1 Nov | 7 days |
| +3 | 2026-11-08 | 21 | 2 – 8 Nov | 7 days |
| +4 | 2026-11-15 | 28 | 9 – 15 Nov | 7 days |

**The anchor falls on a Sunday, so the `+1` bridging interval is exactly 7 days** and every weekly
block used below is day-of-week balanced and needs **no imputation at all**. That is a material
simplification against the previous three rounds, each of which bridged 8 or 9 days and had to
impute at least one missing reporting day.

**Provenance and cross-checks.**

* The INSP SitRep narrative reproduced in `data/spread-summaries/spread_summary.json` (DRC country
  record) matches the CSV on every day of the anchor week. SitRep n°157 for the reporting day of
  18 October records *"97 new confirmed cases in the DRC, reported from three provinces — North Kivu
  (48), Ituri (42) and Haut-Uélé (7) — together with 41 confirmed deaths of the day (30 community
  deaths confirmed by post-mortem swab and 11 deaths in Ebola treatment centres). The country
  reaches 9,552 cumulative confirmed cases and 4,602 confirmed deaths (case fatality 48.2 %)"* —
  the CSV row exactly.
* The narrative's **deaths-of-the-day for 12–18 October sum to 29+31+37+32+26+25+41 = 221**, exactly
  the CSV's anchor-week death block. The narrative's **cases-of-the-day sum to 487 against the CSV's
  486**, the one-unit difference being SitRep n°150's own stated narrative/table discrepancy for
  11 October (9,065 in the narrative, 9,066 in the health-zone table and in the CSV).
* **Independent, outside the repo:** UKHSA's *Outbreaks under monitoring — week 41 (week ending
  11 October 2026)*, updated 15 October 2026
  (<https://www.gov.uk/government/publications/outbreaks-under-monitoring-in-2026/outbreaks-under-monitoring-week-41-week-ending-11-october-2026>),
  states *"As of 11 October 2026, 9,066 confirmed cases and 4,381 confirmed deaths have been
  reported in the DRC."* The in-repo CSV row for 2026-10-11 is **9,066 / 4,381** — an exact match.
  Used as corroboration only; no count in this forecast comes from the web.

**Gaps in the CSV, and how they are handled.** **2026-10-07 and 2026-10-08** remain blank in the
CSV's two confirmed-count columns. They fall strictly *inside* the Sunday-aligned block ending
2026-10-11, whose two endpoints (2026-10-04 and 2026-10-11) are both present, so **the weekly blocks
used by this forecast require no imputation of them**. For the provincial split of that week the fit
script accepts the narrative's 7 and 8 October days only because the narrative's three-day run
7+8+9 October (59+58+69 = 186) reconciles exactly with the CSV increment 8,914 − 8,728 = 186.
2026-10-03, which the previous round had to impute, is now present in the CSV (8,544 / 4,114) and
agrees with the imputation that round used.

**Disagreements with the series, flagged and not resolved.**
`data/web_research/other_findings_summary.json` entry 74 (updated 19 October 2026) records that
news-reported Ministry-of-Health totals and WHO-sourced totals continue to differ for near-identical
dates; the same entry records Radio Okapi (19 October 2026) citing a Ministry epidemiological report
with data as of 17 October giving **9,455 confirmed cases, 4,561 deaths, 2,530 recoveries, 925
patients hospitalised and a 48.2 % CFR** — which is the in-repo CSV row for 2026-10-17 exactly.
Entry 83 records the North Kivu governor giving **1,252 deaths and "about 60 %" case fatality as of
17 October** with no stated geographic scope, against the 48.2 % national figure for the same date;
the outlet does not say whether this is a provincial figure. Entry 0 records contact-tracing
coverage quoted on two incompatible denominators (≈ 80 % of *listed* contacts in INSP reporting
against Africa CDC's 23 % of *expected* contacts). **None of these touch the two forecast metrics**,
whose daily rows are internally consistent with the SitRep narratives on every day of the anchor
week; they are among the reasons the artefact parameters A1 and A4 (§6) are not set to zero.

---

## 2. Scoring the previous round, and the full record — what changed as a result

### 2.1 The 2026-10-13 round (anchor 2026-10-10: 8,978 / 4,336)

Its `+1` horizon was 2026-10-18 over an 8-day block — a horizon that has now fully passed.
Computed by `..._fit.py` and re-checked by `..._validate.py`:

| metric | +1 forecast median | 50 % interval | observed 11–18 Oct | PIT | inside 50 % | inside 90 % |
|---|---|---|---|---|---|---|
| cases | 498 | 438 – 567 | **574** (9,552 − 8,978) | **0.767** | **no** (just above hi50 = 567) | yes |
| deaths | 245 | 217 – 278 | **266** (4,602 − 4,336) | **0.671** | yes | yes |

**The previous round under-forecast for the third round running**, by +14.2 % in log for cases and
+8.2 % for deaths — but by much less than the two rounds before it, and the deaths point landed
inside the 50 % interval. The residual miss is a *level* miss, not a trend miss: that round built
its level on the **Saturday**-aligned week 4–10 October (434 confirmed cases), which turns out to
have been the lowest-boundary week available. The Sunday-aligned weeks around it are 487, 463 and
486.

### 2.2 The whole record

All 88 scorable DRC "new" points from this repo's past rounds (for `+k > 1` the observed value is the
7-day increase ending the horizon date), by horizon:

| horizon | n | 50 % coverage | 90 % coverage | mean log(observed / median) | rms log ratio |
|---|---|---|---|---|---|
| +1 | 26 | 0.46 | 0.96 | **+0.003** | 0.206 |
| +2 | 24 | 0.50 | 0.88 | −0.033 | 0.302 |
| +3 | 20 | 0.50 | 1.00 | −0.100 | 0.306 |
| +4 | 18 | 0.67 | 0.89 | −0.210 | 0.340 |
| all since 2026-09-01 | 48 | 0.52 | 0.96 | −0.026 | 0.257 |

The `+1` median is unbiased over 26 points. The long-horizon negative bias is concentrated in the
three early rounds that extrapolated growth into a decline. Overall 50 % coverage of 0.52 and 90 %
coverage of 0.96 say the intervals have been **slightly too wide at the tails and about right in the
middle**, with the `+4` 50 % interval clearly too wide (0.67 coverage).

### 2.3 Five changes, each a named parameter in the code

1. **Sunday-aligned weekly blocks, no imputation, 7-day bridge.** The anchor is a Sunday, so the
   blocks are 487 / 463 / 486 (weeks ending 4, 11 and 18 October) and the `+1` block is a clean week.
   Direct consequence: the forecast *level* rises from last round's 433 to **474.5** — a +9.6 %
   mechanical correction that is most of the answer to the repeated under-forecasting (§7.1).
2. **`CENTRAL_R` per component re-estimated on the new blocks.** Ituri goes from −0.085 to
   **−0.015**; North Kivu from **+0.085 to −0.030**. The provincial reversal is not a change of mind
   about the province — it is what three day-of-week-balanced weeks show (§7.2), and it is
   corroborated outside the repo by MSF's own "nearly 40 %" figure for North Kivu's share as of
   5 October, which matches the 38.7 % this parse gives for the week ending 4 October.
3. **`SIGMA_COMMON_RATE` 0.110 → 0.088.** The `+4` 50 % coverage of 0.67 over 18 past points says
   the long-horizon 50 % interval has been too wide; this is the single lever that narrows +3/+4
   without touching +1. Published 90 % widths per median: 0.714 / 1.019 / 1.344 / 1.672 (last round
   0.669 / 1.021 / 1.422 / 1.860).
4. **`A6` — a new, dated, in-window artefact.** The North Kivu province-wide **"Stop Ebola" day of
   19 October 2026** falls on the *first day of the +1 block* and is the only calendar event inside
   the window that is certain to have happened (§6).
5. **`A7` — a new, dated, in-window risk.** The Beni–Butembo–Lubero health-worker unions' letter of
   15 October gives the North Kivu governor **14 days**, i.e. a strike would begin around
   **29 October — inside the +2 block** (§6).

**What did *not* change:** the model family (damped-rate sub-epidemic mixture over provincial
components, Monte-Carlo percentile intervals), the artefact set A1–A5, the short-lag death coupling,
and the decision to assume **no measurable pharmaceutical effect on reported counts inside the
window** (§5).

---

## 3. What the series says

Non-overlapping 7-day blocks ending at the anchor (a Sunday), every block day-of-week balanced and
computed from the CSV alone (`..._validate.py` re-derives them from the raw file):

| block ending | new confirmed cases | ×prev | new confirmed deaths | ×prev | κ = D/C |
|---|---|---|---|---|---|
| 2026-08-16 | 640 | — | 367 | — | 0.573 |
| 2026-08-23 | 563 | 0.880 | 302 | 0.823 | 0.536 |
| 2026-08-30 | 516 | 0.917 | 270 | 0.894 | 0.523 |
| 2026-09-06 | 586 | 1.136 | 276 | 1.022 | 0.471 |
| 2026-09-13 | 572 | 0.976 | 284 | 1.029 | 0.497 |
| 2026-09-20 | 475 | 0.830 | 222 | 0.782 | 0.467 |
| 2026-09-27 | 383 | 0.806 | 192 | 0.865 | 0.501 |
| 2026-10-04 | 487 | 1.272 | 224 | 1.167 | 0.460 |
| 2026-10-11 | 463 | 0.951 | 233 | 1.040 | 0.503 |
| **2026-10-18 (anchor)** | **486** | **1.050** | **221** | **0.948** | **0.455** |

**The series has been on a plateau for three weeks and a shallow one for four.** The last three
blocks are 487, 463, 486 for cases (mean 478.7, range ±2.5 %) and 224, 233, 221 for deaths. This is
the flattest stretch of the outbreak.

Estimators of the current rate, from the frame:

| estimator | cases | deaths |
|---|---|---|
| 14 days to 2026-10-18 vs the preceding 14 | 949 vs 870 = **+9.1 %** (**+0.0435 /week**) | 454 vs 416 = +9.1 % (+0.0437 /week) |
| 21 days vs the preceding 21 | 1,436 vs 1,430 = +0.4 % (**+0.0014 /week**) | 678 vs 698 = −2.9 % (−0.0097 /week) |
| 28 days vs the preceding 28 | 1,819 vs 2,149 = −15.4 % (**−0.0417 /week**) | 870 vs 1,052 = −17.3 % (−0.0475 /week) |
| log-linear fit, last 4 blocks | +0.0664 /week (level 500.0) | +0.0461 (232.5) |
| log-linear fit, last 5 blocks | +0.0235 /week (level 479.1) | +0.0185 (226.1) |
| log-linear fit, last 6 blocks | −0.0186 /week (level 452.9) | −0.0273 (212.8) |
| log-linear fit, last 8 blocks | **−0.0273 /week** (level **447.4**) | −0.0370 (209.4) |
| log-linear fit, last 10 blocks | −0.0339 /week (level 439.7) | −0.0524 (201.3) |
| mean log weekly ratio, last 2 / 4 / 6 / 8 | −0.001 / +0.006 / −0.031 / −0.018 | −0.007 / −0.001 / −0.037 / −0.039 |

**So the defensible range for the current national rate is about −0.045 to +0.045 /week, and every
estimator that uses three weeks or more sits between −0.034 and +0.002.** The published mixture rate
is **−0.0106 /week** (§7.1) — inside that range and close to its centre.

**Within the anchor week there is one documented reporting disturbance and no lump.** Daily new
confirmed cases 12–18 Oct ran 78, 68, 65, 71, 67, **40**, **97**. The 17 October dip and the
18 October spike are concentrated in **North Kivu** (27, 25, 28, 22, **14**, **9**, **48**), and INSP
records for 16 October that *"the absence of data on patient movements, bed occupancy and ambulances
for the day prevents the pressure on the province's treatment and transit centres from being
appreciated"*, with only 7 of North Kivu's 14 health zones transmitting community-engagement data
(`context_summary.json`). Netting the shortfall of 16–17 October against the 18 October catch-up
leaves roughly **4 cases** outstanding on a week of 486, so the anchor block is used as reported and
is not adjusted; the episode is carried in the band through A1 and A5 instead.

---

## 4. Is the plateau real, or is it detection? — the denominator test

`..._fit.py` parses the daily national and provincial laboratory denominators out of
`data/context-summaries/context_summary.json` (INSP's daily "X % positivity (p of N samples
analysed)" reporting, relayed with Africa CDC for 25 September). For the two most recent weeks the
**national series is complete, 7 days of 7**, and its weekly positive total reproduces the CSV block
almost exactly — **463 against 463** for the week ending 11 October and **485 against 486** for the
anchor week (the single unit is Nord-Ubangi's 2 confirmations of 16 October, which the narrative's
national positivity line does not carry, against the 11 October narrative/table discrepancy of 1 in
the other direction). That is an independent check on the parse.

| week ending | national samples/day | positivity | confirmed cases/day | Chiu ascertainment index |
|---|---|---|---|---|
| 2026-10-04 (6 d) | 381.3 | 16.83 % | 64.17 | 3.286 |
| 2026-10-11 (7 d) | **416.6** | 15.88 % | 66.14 | 3.241 |
| **2026-10-18 (7 d)** | **449.6** (**+7.9 %**) | **15.41 %** (−0.47 pp) | **69.29** (+4.8 %) | **3.268** |

The ascertainment index is that of Chiu & Ndeffo-Mbah (*PLoS Comput Biol* 2021;17(9):e1009374,
<https://doi.org/10.1371/journal.pcbi.1009374>; undiagnosed prevalence ∝ √(positivity × case rate)).

**The reading this week is unusually clean, and it says "flat".**

* **Testing volume is still expanding** — 381 → 417 → **450 samples/day**, +7.9 % in the last week —
  and INSP records national diagnostic capacity of **26 active laboratories and more than 4,700
  samples a day as of 4 October** (`context_summary.json`), so the expansion is not near a ceiling.
* **Positivity is falling gently** — 16.83 % → 15.88 % → 15.41 %.
* **The two almost exactly cancel.** The Chiu index runs 3.286 → 3.241 → 3.268, a two-week slope of
  **−0.0028 /week**: statistically indistinguishable from flat. Reported counts are flat because the
  underlying pressure is flat, not because a growing epidemic is being masked by a shrinking
  denominator or a shrinking epidemic flattered by a growing one.

Provincially the denominators are only 4–5 days of 7 (INSP publishes a province's percentage without
its denominator on many days; where only a percentage is given and that province's confirmed-case
count for the day is known, `..._fit.py` recovers N = round(cases / pct) and flags it `derived`), so
the provincial indices are noisy and are used qualitatively only: Ituri 2.600 → 2.730 → 2.666
(flat), North Kivu 1.892 → 2.141 → 1.748 (up then down, net −4 %/week over two weeks).

**The qualitative record is consistent with a plateau that is not yet a turn:**

1. **WHO's own 15 October assessment**, as relayed by Radio Okapi on 16 October 2026
   (`effectiveness_summary.json` entry 96,
   <https://www.radiookapi.net/2026/10/16/actualite/sante/ebola-plus-de-9-000-cas-et-4-410-deces-en-rdc-un-deuxieme-cas-confirme-au>):
   the outbreak expanded rapidly in July and August and *the picture now varies by area — some zones
   are declining while new flare-ups occur elsewhere, without a durable fall in transmission at
   national level.* That is a plateau description, and it is the single most directly relevant
   forward-looking statement available inside the cutoff.
2. **Geographic expansion has not stopped.** **Nord-Ubangi became the eighth affected province on
   16 October** through its newly affected Wapinda health zone, taking the national count to **66 of
   178 affected health zones (37.1 %)** (SitRep n°155, in-repo narrative).
3. **Local declines are real but partial.** Tchomia health zone (Ituri) reported 21 consecutive days
   without a new confirmed case as of 15 October (`effectiveness_summary.json` entry 98, Radio
   Okapi); the Health Minister said on 2 October that *"the peak is really behind us"*.
4. **Against that**, Africa CDC's position that more than 70 % of new cases arise outside known
   contacts and only 23 % of expected contacts are traced is unretracted
   (`other_findings_summary.json` entry 0), and North Kivu's community-engagement coverage collapsed
   to **40.5 %, 40.9 % and 17.9 % of expected** on 15, 16 and 17 October.

**No source reconciles the two readings. The near-flat central path sits between them**, and the
bands are wide enough to contain both a resumed rise and a genuine turn.

---

## 5. Intervention effects inside the window — assessed, and excluded from the central path

**Vaccination: no measurable effect on reported confirmed counts over the next 28 days.** The
deployment expanded inside the window — an **Ervebo frontline campaign was launched at Beni (North
Kivu) on 16 October 2026**, opened by the national response coordinator and targeting health
professionals, surveillance and case-management teams, safe-burial responders, laboratory staff and
body-transport workers (`effectiveness_summary.json` entry 100; ACP 16 October 2026,
<https://acp.cd/province/nord-kivu-lancement-a-beni-de-la-vaccination-contre-ebola-avec-le-vaccin-ervebo/>;
Radio Okapi 19 October 2026), following the Butembo announcement of 11–12 October
(entry 88, Radio Moto). But the deployment is simultaneously going *backwards* elsewhere:
`context_summary.json` records **Bas-Uélé's provincial Ervebo stock at zero doses continuously from
8 October to at least 13 October**, with cumulative provincial coverage stalled at 1,500 of a 13,202
target (11.4 %), and records the **Ituri stock-out that halted vaccination and the Ervebo/Bundibugyo
cross-immunity research in the epicentre from 30 September**. The campaigns reach **frontline
workers**, who are a very small fraction of confirmed cases — INSP records that *none* of North
Kivu's last 28 confirmed cases as of 15 October, and none of its last 22 as of 16 October, was a
frontline worker. **There is no basis for assuming a vaccine effect on reported counts within
28 days, and none is applied.**

**Therapeutics: no effect on national κ.** Trials and post-exposure prophylaxis continue in Ituri and
Tshopo at a scale of hundreds of people against a national weekly confirmed-case count near 480. No
κ drift is imposed.

**Non-pharmaceutical measures mostly move *detection*, in both directions, and are carried as
artefacts rather than as a step in the central path:**

* **Upward (A3/A4):** national testing volume +7.9 %/week with 26 laboratories and >4,700/day of
  capacity; the standards-compliant Isiro treatment centre handed over by WHO on 8 October; the
  Musienene centre announced; periodic home visits introduced in Wamba (Haut-Uélé) because residents
  feared going to hospital (`effectiveness_summary.json` entry 107).
* **Downward (A1/A7):** a **providers' strike for non-payment stopped work in the Bunia health zone
  on 14 October**; **72 of 97 implementing structures were barred from field operations** pending
  financial accreditation, announced 15–16 October (`effectiveness_summary.json` entry 106;
  `other_findings_summary.json` entry 78 — Reuters via Internazionale, 16 October 2026, on >US$700 m
  of response funding without clear accounting); the University of Kisangani suspended all clinical
  internships for 30 days from 14 October citing insufficient PPE (entry 102); safe-burial coverage
  ran 57.7–83.1 % of alerts with **17–24 % of bodies not swabbed** on 14–18 October; a rupture of
  infection-prevention consumables, PPE and surveillance tools at North Kivu's points of control on
  17 October; five refusals of transfer to the Butembo treatment centre unresolved on 18 October.
  **None of these is applied to the central path**; all of them are why A1 sits at P = 0.20.

**Published forward-looking work, considered and not used numerically.** The CDC MMWR scenario
projections (<https://www.cdc.gov/mmwr/volumes/75/wr/mm7522e1.htm>) are three-month branching-process
scenarios run from May 2026 data and conditioned on isolation levels; the Epiforecasts real-time
outbreak-size analysis (<https://epiforecasts.io/BVDOutbreakSize/v1/analysis>) targets *true*
outbreak size, not reported counts. Neither is a four-week forecast of reported confirmed counts and
neither is used numerically here.

---

## 6. Reporting artefacts carried explicitly

Each is a named parameter in `..._model.py` with its own probability and magnitude. **None is applied
to the central path; all of them shape the bands.**

| id | process | parameterisation | evidence (all in-repo unless a URL is given) |
|---|---|---|---|
| **A1** | **Transient reporting suppression** from a responder stoppage, a stock-out or an access/security incident — not given back, because a community death not swabbed at the time is never confirmed later | P = **0.20** per block, multiplier U(0.82, 0.96) | providers' strike for non-payment stopping work in Bunia HZ on 14 Oct; North Kivu case-management reporting failing altogether on 16 Oct; Haut-Uélé transmitting no admission or bed-occupancy data for 17 Oct and losing two points of entry on 18 Oct; rupture of IPC consumables, PPE and surveillance tools at North Kivu's points of control on 17 Oct; 21–31 safe burials failing per day with 17–24 % of bodies unswabbed, 14–18 Oct; organised opposition to the response in Beni HZ and persistent resistance at Kanyabayonga; **72 of 97 implementing structures barred from the field from 15–16 Oct** |
| **A2** | **Backlog / harmonisation lump** — an additive one-off, not rescaled with the level | P = **0.05** per block, size U(60, 320) cases, deaths at 0.55 × the case lump | the single observed event, 22 July 2026: +369 confirmed cases and +236 confirmed deaths on one day (deaths/cases 0.64); twelve weeks with no repeat |
| **A3** | **National detection catch-up** — persistent (a level shift never given back) | P = **0.12** per block, multiplier U(1.03, 1.15) | national samples/day 381 → 417 → **450** (+7.9 %/week) with positivity *falling*; 26 active laboratories and >4,700 samples/day of capacity as of 4 Oct against ~450/day used; new Isiro CTE in service 8 Oct; Musienene CTE announced |
| **A4** | **Ascertainment catch-up / detectable reservoir** — persistent | P = **0.07** per block, multiplier U(1.03, 1.15) | Africa CDC: only 23 % of expected contacts traced and >70 % of new cases outside known contacts; MSF: 34 % of confirmed patients treated in non-specialised facilities; North Kivu community-engagement coverage 40.5 % / 40.9 % / 17.9 % of expected on 15–17 Oct; point-of-entry detection at **four alerts across five provinces for 275,498 travellers** on 16 Oct |
| **A5** | **Reporting-calendar slippage** — block-boundary jitter that conserves the cumulative: with probability P the horizon date carries no published cumulative, so ~1 day of count moves into the next block | P = **0.10** per boundary | 2 of the last 30 CSV rows (7 and 8 Oct) and 11 of ~150 rows overall carry no confirmed-count value |
| **A6** | **The North Kivu province-wide "Stop Ebola" day of 19 October 2026** — the *first day of the +1 block*, and the only calendar event inside the window that certainly happened. A fraction *f* of one North Kivu day's notifications is displaced, of which a share *c* is recovered inside the same block | **applied on every path**; f ~ U(**−0.10**, **0.70**), c ~ U(0.30, 0.80). Expected net effect on the +1 national block ≈ **−0.7 %** (0.30 × 24.2 North Kivu cases/day × 0.45 unrecovered ≈ 3.3 cases on a block of ~470) | Radio Okapi and ACP (19 October 2026) report markets, small shops, filling stations and schools closed and motorcycle taxis scarce across **Beni, Butembo, Oicha, Lubero-centre and Kasindi-Lubiriha**, socio-economic activity largely halted in Lubero town, and the army deployed to enforce it; one resident said police should instead have cleared the road so people could visit sick relatives (`other_findings_summary.json` entries 80 and 81). **f is allowed to be negative** because a day organised by the province as a response-intensification day could raise house-to-house detection rather than lower it; the evidence does not settle the sign, only that something happened |
| **A7** | **Beni–Butembo–Lubero health-worker strike** — a suppression of the North Kivu component beginning in the **+2** block | P = **0.30** that it starts; multiplier U(0.70, 0.92) on North Kivu at +2; with probability 0.50 it continues into +3 at half the depth; never given back | Radio Okapi, 18 October 2026 (`effectiveness_summary.json` entry 101, <https://www.radiookapi.net/2026/10/18/actualite/sante/les-syndicats-de-sante-de-beni-butembo-lubero-donnent-un-preavis-de-greve>): the joint union body wrote to the North Kivu governor on **15 October** giving **14 days** to supply PPE to all facilities in Ebola-affected areas and extend the risk allowance beyond treatment-centre staff, before launching a strike; the governor had not responded as of 18 October. **14 days from 15 October is 29 October — inside the +2 block (26 Oct – 1 Nov).** P = 0.30 because most such ultimatums in this outbreak have been settled or allowed to lapse |

---

## 7. The central path, with arithmetic

### 7.1 Structure and component levels

A **damped-rate sub-epidemic mixture** over five provincial components of *reported confirmed cases*.
Each component *p* carries a weekly notification rate λ_p and a weekly log growth rate r_p; over a
block of Δ weeks it contributes `λ_p·(e^{r_pΔ}−1)/r_p`, then `λ_p ← λ_p·e^{r_pΔ}` and
`r_p ← r_p·φ_p^Δ`, so each rate decays geometrically toward zero rather than being held constant
over a 28-day horizon.

Sub-epidemic decomposition follows Chowell, Tariq & Hyman, *A novel sub-epidemic modeling framework
for short-term forecasting epidemic waves* (*BMC Medicine* 2019;17:164,
<https://doi.org/10.1186/s12916-019-1406-6>), whose explicit motivation is trajectories that standard
single-peak growth models cannot produce — including **steady incidence with sustained or damped
oscillations**, which is what this series is now doing. The damped-rate rather than saturating choice
follows Roosa, Tariq, Yan, Hyman & Chowell, *Multi-model forecasts of the ongoing Ebola epidemic in
the Democratic Republic of Congo, March–October 2019* (*J R Soc Interface* 2020;17(169):20200447,
<https://doi.org/10.1098/rsif.2020.0447>), who report that every model they tested failed to predict
the February 2019 resurgence. Monte-Carlo percentile intervals follow Worden, Wannier, Hoff et al.
(*PLoS Negl Trop Dis* 2019;13(8):e0007512). **400,000 paths, seed 20261020.**

**Component weekly blocks = (provincial share of the parsed SitRep days of that week) × (national
weekly block from the CSV)**, so the national series remains the sole authority on the level and the
SitRep parse supplies only the composition. A day enters the parse only if its provincial split sums
exactly to the narrative's own national count *and* the narrative reconciles with the CSV over the
shortest run of consecutive days bounded by two CSV dates. Parsed days: 6/7, 7/7, 7/7.

| week ending | national block | Ituri | North Kivu | Haut-Uélé | Tshopo | Other |
|---|---|---|---|---|---|---|
| 2026-10-04 | 487 | 54.8 % → **266.9** | 38.7 % → **188.5** | 4.9 % → **24.0** | 1.6 % → **7.6** | 0 % → **0.0** |
| 2026-10-11 | 463 | 52.9 % → **245.0** | 39.3 % → **182.0** | 5.2 % → **24.0** | 1.9 % → **9.0** | 0.6 % → **3.0** |
| **2026-10-18 (anchor)** | **486** | 54.6 % → **265.5** | 35.5 % → **172.6** | 6.6 % → **31.9** | 2.9 % → **14.0** | 0.4 % → **2.0** |

**Independent corroboration of the composition:** MSF's 5 October update, reported by Al Jazeera on
11 October 2026 (`effectiveness_summary.json` entry 86,
<https://www.aljazeera.com/news/2026/10/11/ebola-spreads-in-eastern-drc-as-kenya-confirms-imported-case>),
puts North Kivu at *"nearly 40 percent of newly confirmed cases nationwide, up from 24 percent at the
end of August"* — against the **38.7 %** this parse gives for the week ending 4 October and **39.3 %**
for the week ending 11 October. The parse and MSF's independent count agree.

`TREND_WEIGHTS = (0.20, 0.30, 0.50)` over those three blocks, each older block detrended forward to
the anchor week at that component's own central rate:

`L_p = exp( Σ_k w_k · [ ln(block_k) + r_p·(weeks from block k to the anchor) ] )`

| component | blocks (10-04 / 10-11 / 10-18) | **L (EWMA level)** | λ at the anchor | central **r** /week | φ |
|---|---|---|---|---|---|
| **Ituri** | 266.9 / 245.0 / **265.5** | **256.72** | 254.80 | **−0.015** | 0.90 |
| **North Kivu** | 188.5 / 182.0 / **172.6** | **174.79** | 172.19 | **−0.030** | 0.88 |
| **Haut-Uélé** | 24.0 / 24.0 / **31.9** | **29.49** | 30.84 | **+0.090** | 0.85 |
| **Tshopo** | 7.6 / 9.0 / **14.0** | **11.71** | 12.36 | **+0.110** | 0.85 |
| **Other** (Bas-Uélé + Nord/Sud-Ubangi + South Kivu) | 0.0 / 3.0 / **2.0** | **1.81** | 1.88 | **+0.080** | 0.85 |
| **total** | 487 / 463 / **486** | **474.52** | — | **−0.01055** | — |

Worked example, Ituri: ln 266.9 + 2(−0.015) = 5.58691 − 0.030 = 5.55691; ln 245.0 + (−0.015) =
5.50126 − 0.015 = 5.48626; ln 265.5 = 5.58164.
0.20(5.55691) + 0.30(5.48626) + 0.50(5.58164) = 1.111382 + 1.645878 + 2.790820 = **5.548080**;
exp = **256.72**. A zero block is floored at 0.5 (`SMALL_BLOCK_FLOOR`) so the log stays finite, which
is why the "Other" component's first block enters as 0.5 rather than 0.

Case-share-weighted mixture rate:
(256.72(−0.015) + 174.79(−0.030) + 29.49(+0.090) + 11.71(+0.110) + 1.81(+0.080)) / 474.52 =
(−3.8508 − 5.2437 + 2.6541 + 1.2881 + 0.1448) / 474.52 = **−5.0075 / 474.52 = −0.01055 /week**.

**The total level of 474.5 is 0.976 × the observed anchor week of 486** and sits essentially on the
14-day pace (474.5/week), between the 5-block log-linear level (479.1) and the 4-block mean (454.8),
and above the 8-block level (447.4). Every one of those is an independent estimator computed from the
CSV alone.

**Half-week calibration.** An observed weekly *total* is the integral of the rate over the preceding
week, `λ_A·(1−e^{−r})/r`, not the rate at the week's end. `HALFWEEK_CALIBRATION = True` backs λ_A out
properly: Ituri 256.72 / 1.007540 = **254.80**; North Kivu 174.79 / 1.015151 = **172.19**.

### 7.2 Why each rate was chosen

The single-week provincial slopes in this outbreak are **extremely sensitive to the week boundary**
— Ituri notified 23 cases on 4 October and 56 on 11 October, so moving the boundary by one day moves
Ituri's weekly block by ~30 — which is the whole reason the rates below are shrunk hard toward zero
and the level uses a three-block EWMA rather than the last week alone.

* **Ituri −0.015 /week.** Weekly blocks 266.9 → 245.0 → 265.5. The raw 1-week log ratio is
  ln(265.5/245.0) = **+0.0802**, the 2-week slope ln(265.5/266.9)/2 = **−0.0026**, and the Ituri Chiu
  index over the same two weeks is +0.0125/week — all three say *flat*. −0.015 is a small negative
  tilt applied because the province's longer history is one of decline (it supplied 73–75 % of
  cumulative cases but only 53–55 % of the last three weeks), because 12 of 63 zones were past 42 days
  without a case on 2 October and Tchomia reached 21 days on 15 October, and because Ituri's bed
  occupancy of 37–41 % leaves no detection pressure pushing the count up. It is *not* set to the
  8-block national rate (−0.027) because Ituri's own three blocks show no such decline. sd 0.105.
* **North Kivu −0.030 /week.** Weekly blocks 188.5 → 182.0 → 172.6; 1-week slope **−0.0528**, 2-week
  slope **−0.0439**, Chiu two-week slope −0.040. The published rate is **shrunk toward zero from all
  three**, because: North Kivu's share is still 35–40 % and MSF reports it rose from 24 % at the end
  of August; the AP/NY1 reporting of a 58 % provincial CFR and half the province's 34 health zones
  affected is unretracted; its treatment beds for suspected cases are reported nearly full (WHO,
  15 October); and the week's low readings on 16–17 October coincide with a documented reporting
  failure. **Widest rate sd of the two large components, 0.180**, truncated to (−0.55, +0.50), which
  keeps both a repeat of the September surge and a faster collapse alive. §11 shows the +4 cumulative
  moving only −0.4 % to +1.8 % across the full defensible range of this number.
* **Haut-Uélé +0.090 /week.** 24.0 → 24.0 → 31.9; 1-week slope +0.286, 2-week +0.142. Shrunk to about
  two-thirds of the 2-week slope because a 30-a-week series mean-reverts and because part of the rise
  is new capacity finding cases: the standards-compliant **Isiro treatment centre entered service on
  8 October**, and periodic home visits were introduced at Wamba because residents feared going to
  hospital. Against that, the province's reporting is itself incomplete (no admission or bed-occupancy
  data for 17 October; two points of entry silent on 18 October). sd 0.220.
* **Tshopo +0.110 /week.** 7.6 → 9.0 → 14.0; 1-week slope +0.440. Shrunk hard: a 14-a-week series
  mean-reverts, but the rise is corroborated qualitatively — the University of Kisangani suspended all
  clinical internships for 30 days on 14 October citing the *"resurgence of Ebola in Tshopo"* and a
  post-mortem-confirmed death in its own emergency unit, and INSP assessed ten frontline workers
  around a confirmed case at the Rekapi polyclinic on 17 October. sd 0.280.
* **Other +0.080 /week.** 0.0 → 3.0 → 2.0. **Nord-Ubangi became the eighth affected province on
  16 October** (Wapinda HZ); Bas-Uélé still had no standards-compliant treatment centre on 11–12
  October and zero Ervebo stock. Single digits; the sd (0.330) dominates.

The mobility mirror (`data/raw/bdbv2026_mobility_data`, described in
`data/processed/README_bdbv2026_mobility_data.md`) is **static** — the Flowminder relocation matrices
cover March→April 2026, the IOM DTM series ends 2025-12-22 and the short-trip snapshots end
2026-06-08 — so nothing in it can time a four-week count forecast. It is used for one structural point
only: the April-2026 Flowminder outflow matrix puts estimated relocations from the Ituri epicentre
zones straight into the North Kivu zones that drive that province's count (Mongbwalu → Katwa 290,
Komanda → Katwa 286, Komanda → Oicha 268, Mambasa → Katwa 251, Mambasa → Beni 216, Bunia → Katwa 154),
which is why North Kivu's rate is shrunk toward zero rather than taken at its raw slope.

### 7.3 The resulting deterministic central mixture

Printed by `..._model.py` and recomputed from the parameters alone by `..._validate.py`:

| block | Ituri | North Kivu | Haut-Uélé | Tshopo | Other | **total** | × anchor week |
|---|---|---|---|---|---|---|---|
| anchor week (7 d) | 265.5 | 172.6 | 31.9 | 14.0 | 2.0 | **486** | 1.000 |
| **+1** 2026-10-25 | 252.9 | 169.6 | 32.3 | 13.1 | 2.0 | **469.8** | 0.967 |
| **+2** 2026-11-01 | 249.3 | 164.9 | 35.1 | 14.5 | 2.1 | **465.9** | 0.959 |
| **+3** 2026-11-08 | 246.1 | 160.9 | 37.6 | 15.8 | 2.2 | **462.7** | 0.952 |
| **+4** 2026-11-15 | 243.3 | 157.4 | 40.0 | 17.0 | 2.4 | **460.0** | 0.946 |

Worked example, Ituri at +1: λ_A = 256.72 / 1.007540 = **254.80**; Δ = 1 week;
block = 254.80 × (e^{−0.015} − 1)/(−0.015) = 254.80 × 0.992540 = **252.90**. Then
λ ← 254.80 × e^{−0.015} = 251.01 and r ← −0.015 × 0.90 = −0.01350, so the +2 block is
251.01 × (e^{−0.0135} − 1)/(−0.0135) = 251.01 × 0.993286 = **249.32**.

**The path is a shallow decline — the mixture rate is −1.06 %/week and the realised
block-on-block steps are −0.8 %, −0.7 % and −0.6 % — and its shallowness is a cancellation.** Ituri's share
drifts from 53.8 % to 52.9 % and North Kivu's from 36.1 % to 34.2 %, while Haut-Uélé's rises from
6.9 % to 8.7 % and Tshopo's from 2.8 % to 3.7 %. The national weekly total moves −3.3 %, −0.8 %,
−0.7 %, −0.6 % across the four blocks.

**Median cumulative confirmed cases (as published):** 9,552 → **10,021 → 10,501 → 10,979 → 11,460**.

### 7.4 Why the published median sits ~0–3 % above the deterministic central path

Summing five components whose rates vary **independently** makes the national total right-skewed, so
the raw simulated median of the sum sits away from the sum evaluated at the central rates.
`RECENTRE_TO_CENTRAL_PATH = True` rescales the case paths by the per-horizon factors
**[1.0094, 0.9876, 0.9294, 0.8781]** so that the simulated median reproduces the documented central
path exactly; only the *shape* of the distribution around it comes from the simulation. The additive
backlog lump **A2 is applied after the rescaling** — a reporting lump's size does not scale with the
level — and because it adds to 5 % of paths it lifts the median of the mixture slightly above the
central path: published medians **469 / 473 / 471 / 476** against central 469.8 / 465.9 / 462.7 /
460.0, i.e. ×0.998 / ×1.015 / ×1.018 / ×1.035. That is the whole difference between §7.3 and the CSV.

---

## 8. Deaths

New deaths in a block are `κ · Δ · (0.80·c_block + 0.20·c_previous_block)` in weekly-equivalent case
rates, derived from the **re-centred** case paths so cases and deaths stay coherent on every path.

**Why the lag is short.** INSP's own daily breakdown for the anchor week gives the community
post-mortem share of confirmed deaths as **62.1 % (12 Oct), 64.5 %, 59.5 %, 56.2 %, 69.2 %, 36.0 %
and 73.2 % (18 Oct) — 135 of 221 for the week, 61.1 %**. A community death confirmed by post-mortem
swab *is* one of that day's new confirmed cases: death and case are reported on the same day and
carry no lag at all. Only the intra-treatment-centre stream lags, and by days. Hence
`LAG_W_CURRENT, LAG_W_PREV = 0.80, 0.20`. The clinical anchors behind the short lag remain median
onset-to-death **8 days (IQR 7–11)** in laboratory-confirmed EVD (Bah EI et al., *NEJM* 2014) against
a mean serial interval of **15.3 ± 9.3 days** (WHO Ebola Response Team, *NEJM* 2014;371(16):1481–95,
<https://www.nejm.org/doi/full/10.1056/NEJMoa1411100>).

**κ level.** Three estimators, blended 0.35 / 0.35 / 0.30 (`KAPPA_BASE_WEIGHTS`):

* lagged anchor: 221 / (0.80 × 486 + 0.20 × 463) = 221 / 481.4 = **0.45908**
* 28-day trailing: 870 / 1,819 = **0.47828**
* mean of the last five weekly blocks (222/475 = 0.4674, 192/383 = 0.5013, 224/487 = 0.4600,
  233/463 = 0.5032, 221/486 = 0.4547): **0.47732**

κ_base = 0.35(0.45908) + 0.35(0.47828) + 0.30(0.47732) = 0.160678 + 0.167398 + 0.143196 =
**0.47127** — at the lower edge of the 0.455–0.503 band the series has held for seven weeks, and
below last round's 0.49189, because the anchor week's κ of 0.455 is the lowest of the ten. **No drift
is imposed**: the last five blocks show no trend. κ is modelled **nationally**, not provincially, and
no clinical interpretation is placed on the ratio at all — `flexible_summary.json` entry 38 (medRxiv,
<https://doi.org/10.64898/2026.07.28.26359162>) finds health-zone fatality ratios in this outbreak
"index surveillance heterogeneity, ascertainment and administrative reporting rather than biological
severity or care quality", which is also how the North Kivu governor's unscoped "about 60 %" of
17 October (§1) is treated — flagged, not used.

κ uncertainty: common log-sd 0.070 per path, a per-block random walk of log-sd 0.045 scaled by
√(days/7), truncated to [0.33, 0.68].

Worked example at +1: lagged measure = 0.80(469.8) + 0.20(486) = 375.84 + 97.20 = **473.04**
weekly-equivalent; deaths = 0.47127 × 473.04 × 1 = **222.9** (published median **223**).

**Median new confirmed deaths:** **223, 225, 225, 228.**
**Median cumulative confirmed deaths:** 4,602 → **4,825 → 5,055 → 5,288 → 5,524.**

Implied median cumulative CFR: **48.15 % → 48.14 % → 48.16 % → 48.20 %**, against 48.18 % at the
anchor — essentially flat, because a κ of 0.471 accruing on top of a 48.18 % stock barely moves it.
The +4 value stays below the **53.8 %** recorded in the 2012 Isiro BDBV outbreak in DRC (Kratz T et
al., *PLoS ONE* 2015;10(6):e0129333, <https://doi.org/10.1371/journal.pone.0129333>) and above the
**40 %** of 2007 Uganda (MacNeil A et al., *Emerg Infect Dis* 2010;16(12):1969–1972,
<https://doi.org/10.3201/eid1612.100627>).

---

## 9. Dependence across horizons, and how the bands widen

The four intervals come from **one joint predictive distribution** — 400,000 complete sample paths —
and the CSV reports its marginal quantiles. Dependence is deliberate and comes from seven sources
that persist along a path:

1. a **persistent common national rate shock** ε ~ N(0, **0.088**) added to every component's rate,
   so the provinces stay coupled through national financing, workforce, security and reporting
   policy;
2. **component rate draws** (sd 0.105 Ituri, 0.180 North Kivu, 0.220 Haut-Uélé, 0.280 Tshopo, 0.330
   Other) and **damping draws** φ, both fixed for the whole path;
3. a **common level shock** (log-sd **0.075**) plus component level shocks, fixed for the whole path.
   0.075 is calibrated to the genuine spread among the independent level estimators —
   ln(479.1/447.4) = 0.0685 between the 5-block and 8-block log-linear levels;
4. **persistent artefacts A3 and A4**, level shifts never given back once drawn;
5. the **κ random walk**, which carries forward from block to block;
6. **A7**, which once fired carries into the next block on half the paths;
7. **A5 boundary slippage**, negatively correlated between adjacent blocks by construction (a day
   lost from one block is gained by the next), so it widens the marginals without inflating the
   cumulative.

Only the per-block process noise (common log-sd 0.090 plus component, each scaled by √(days/7)),
the transient artefacts A1 and A2, and the one-off A6 are independent across blocks. Because
cumulative counts are accumulated *on each path*, `cumulative = anchor + Σ new` holds path-by-path,
so the cumulative quantiles are automatically ≥ the anchor and non-decreasing. **Quantiles do not
add**: only at +1 does each cumulative quantile equal anchor + the matching new quantile
(9,552 + 469 = 10,021 at the median, and likewise at all 19 levels — enforced and checked). At +2 the
cumulative median is 10,501, whereas naively adding the two new medians gives 9,552 + 469 + 473 =
10,494.

**How the width changes, and why:**

| horizon | cases 90 % width / median | deaths 90 % width / median | last round | the 90 % width this repo's realised rms log error implies |
|---|---|---|---|---|
| +1 (7 days) | **0.714** | 0.740 | 0.669 | 0.69 |
| +2 | **1.019** | 1.084 | 1.021 | 1.04 |
| +3 | **1.344** | 1.396 | 1.422 | 1.05 |
| +4 | **1.672** | 1.706 | 1.860 | 1.19 |

The last column is the 90 % width a lognormal would need to match the *realised* rms log error of
this repo's own past forecasts at each horizon (0.206 / 0.302 / 0.306 / 0.340 from §2.2).

* **+1 is set to the realised +1 error almost exactly** (its 50 % width of 0.279 × median corresponds to
  a lognormal σ of **0.206**, against a realised rms log error of **0.206**). It is *wider* than last round's 0.669 despite covering
  7 days rather than 8, for two stated reasons: the anchor week contains a documented North Kivu
  reporting failure and catch-up (daily cases 40 then 97 on 17–18 October), and the block's first day
  carries the A6 "Stop Ebola" event.
* **+2 matches the realised +2 error.**
* **+3 and +4 are deliberately wider than the realised errors.** Those realised figures come from
  18–20 highly correlated points, and the flat national path here is a *cancellation* of a flat Ituri,
  a declining North Kivu and a rising Haut-Uélé/Tshopo: small errors of opposite sign in the
  components add rather than cancel in the national total. They are nonetheless narrowed from last
  round (1.422 → 1.344 and 1.860 → 1.672), because the `+4` 50 % coverage of 0.67 over 18 past points
  says the long-horizon 50 % interval had been too wide.
* The bands widen with horizon because a path's rate error compounds and because A3, A4 and A7 are
  persistent; the upper tail is fatter than the lower for the same reason — at +4,
  hi90/median = 2.14 against lo90/median = 0.47.

---

## 10. The forecast

`forecasts/numbers/2026-10-20_full.csv` — anchor 2026-10-18, **9,552 cases / 4,602 deaths**.

| metric | type | +1 (2026-10-25) | +2 (2026-11-01) | +3 (2026-11-08) | +4 (2026-11-15) |
|---|---|---|---|---|---|
| cases | **new** median [50 %] (90 %) | **469** [408–539] (334–669) | **473** [387–578] (291–773) | **471** [363–611] (250–883) | **476** [348–651] (222–1,018) |
| cases | **cumulative** median [50 %] (90 %) | **10,021** [9,960–10,091] (9,886–10,221) | **10,501** [10,367–10,659] (10,209–10,934) | **10,979** [10,749–11,258] (10,486–11,766) | **11,460** [11,113–11,899] (10,728–12,748) |
| deaths | **new** median [50 %] (90 %) | **223** [196–254] (165–330) | **225** [186–275] (141–385) | **225** [174–292] (121–435) | **228** [167–313] (107–496) |
| deaths | **cumulative** median [50 %] (90 %) | **4,825** [4,798–4,856] (4,767–4,932) | **5,055** [4,991–5,134] (4,919–5,292) | **5,288** [5,176–5,427] (5,052–5,680) | **5,524** [5,354–5,735] (5,170–6,137) |

**Against the previous round at the dates both cover** (2026-10-13 medians, cumulative):

| date | 2026-10-13 round | **this round** | change |
|---|---|---|---|
| cases, 2026-10-25 | 9,923 | **10,021** | +1.0 % |
| cases, 2026-11-01 | 10,372 | **10,501** | +1.2 % |
| cases, 2026-11-08 | 10,821 | **10,979** | +1.5 % |
| deaths, 2026-11-08 | 5,263 | **5,288** | +0.5 % |

**Almost all of that revision is the anchor, not the forecast.** The series beat last round's `+1`
median by 76 cases (574 observed against 498). Applying last round's `+2` weekly median of 438 from
the *realised* anchor would give 9,552 + 438 = 9,990 at 2026-10-25; this round publishes 10,021, a
forward weekly level only **+0.3 %** higher. The weekly level itself moved from 438 to 469 (+7 %)
because the Sunday-aligned anchor week (486) is 12 % above the Saturday-aligned one last round used
(434) — a boundary effect, not a change of epidemiological view.

**Placed against naive benchmarks** (printed by `..._sensitivity.py` and checked by
`..._validate.py`; all six fall inside the +1 90 % band and all six inside the 50 % band):

| | 14-day pace | 21-day pace | 28-day pace | anchor week |
|---|---|---|---|---|
| cases, 7-day block | 474.5 (median = **0.988 ×**) | 478.7 (0.980 ×) | 454.7 (1.031 ×) | 486 (0.965 ×) |
| deaths, 7-day block | 227.0 (0.982 ×) | 226.0 (0.987 ×) | 217.5 (1.025 ×) | 221 (1.009 ×) |

**The +1 median is persistence to within 3.5 % on every benchmark.** That is deliberate: §2.2 shows
the `+1` median has been unbiased over 26 points and that every large past error came from imposing a
trend the week-to-week data did not support.

---

## 11. Sensitivity — how far the central path moves under each alternative judgement

`..._sensitivity.py`, deterministic central path only (the bands are unchanged). Cumulative cases at
+4 (2026-11-15); the published central figure is **11,410** (median 11,460), the published 50 %
interval 11,113 – 11,899 and the 90 % interval 10,728 – 12,748.

| judgement call | alternative | +4 weekly block | +4 cumulative cases | change |
|---|---|---|---|---|
| — | **as published** | **460.0** | **11,410** | — |
| Ituri rate | raw 1-week log ratio +0.0802 | 582.1 | 11,746 | **+2.9 %** |
| Ituri rate | 2-week slope −0.0026 | 473.1 | 11,448 | +0.3 % |
| Ituri rate | flat 0.000 | 476.1 | 11,456 | +0.4 % |
| Ituri rate | national 8-block −0.0273 | 447.5 | 11,374 | −0.3 % |
| Ituri rate | national 10-block −0.0339 | 441.1 | 11,356 | −0.5 % |
| North Kivu rate | raw 1-week slope −0.0528 | 445.7 | 11,368 | −0.4 % |
| North Kivu rate | 2-week slope −0.0439 | 451.1 | 11,384 | −0.2 % |
| North Kivu rate | flat 0.000 | 481.1 | 11,472 | +0.5 % |
| North Kivu rate | rising +0.060 (the MSF/AP/WHO qualitative reading) | 532.2 | 11,614 | **+1.8 %** |
| Haut-Uélé rate | raw 1-week slope +0.286 | 508.7 | 11,531 | +1.1 % |
| Haut-Uélé rate | flat 0.000 | 447.7 | 11,376 | −0.3 % |
| Tshopo rate | raw 1-week slope +0.440 | 507.9 | 11,521 | +1.0 % |
| TREND_WEIGHTS | anchor week only (0, 0, 1) | 473.2 | 11,461 | +0.4 % |
| TREND_WEIGHTS | equal thirds | 457.0 | 11,399 | −0.1 % |
| TREND_WEIGHTS | heavier on the anchor week (0.10, 0.25, 0.65) | 463.2 | 11,422 | +0.1 % |
| damping φ | none (φ = 1) / 0.80 / 0.95 everywhere | 459.7 / 461.8 / 460.2 | 11,410 / 11,413 / 11,411 | ≤ 0.03 % |
| half-week calibration | off | 461.5 | 11,418 | +0.1 % |
| one national rate, no mixture | 14-day pace +0.0435 | 574.7 | 11,734 | **+2.8 %** |
| one national rate, no mixture | 21-day pace +0.0014 | 481.0 | 11,473 | +0.6 % |
| one national rate, no mixture | 8-block fit −0.0273 | 426.0 | 11,314 | −0.8 % |
| one national rate, no mixture | 28-day pace −0.0417 | 400.9 | 11,240 | **−1.5 %** |
| κ | lagged-anchor only 0.4591 / 28-day only 0.4783 / last-5 only 0.4773 / anchor block only 0.4547 | — | +4 cum deaths 5,458 / 5,493 / 5,492 / 5,449 (published central 5,480, median 5,524) | ≤ 0.6 % |

**Reading: this is by a wide margin the most robust round in the repo.** The full defensible range of
every single judgement call moves the +4 cumulative by at most **−1.5 % to +2.9 %**, against a
published 50 % interval of −3.0 %/+3.8 % and a 90 % interval of −6.4 %/+11.2 % around the median. **Every alternative lands
inside the published 50 % interval.** That is a direct consequence of the central path being near
persistence: when the rate is near zero, errors in the rate have little four-week leverage. The
dominant calls are the Ituri rate at its raw 1-week ratio and the national 14-day pace — the two
upside alternatives — and the 28-day pace is the only material downside.

---

## 12. Key assumptions, and where the data are too thin

1. **The series is treated as being on a plateau with a shallow downward tilt (−1.1 %/week), not as
   declining and not as resuming growth.** This rests on three day-of-week-balanced weekly blocks of
   487 / 463 / 486, on the 21-day comparison (+0.4 %), on the national Chiu ascertainment index being
   flat (−0.003/week) while testing volume expands 7.9 %/week, and on WHO's own 15 October statement
   that some zones are declining while new flare-ups occur elsewhere **without a durable fall in
   transmission at national level**. The main risk is the 14-day comparison (+9.1 %) and the 4-block
   log-linear fit (+6.6 %/week): if the series is in fact re-accelerating, the realised path tracks
   the upper half of the bands. A sustained **undamped** −0.20 /week — weekly counts falling by about a fifth every week for
   four weeks — is what it takes to put the +4 block at the lo90 of 222, and +0.16 /week puts it at
   the hi90 of 1,018 (computed with `..._sensitivity.py`'s central-path function at φ = 1). Under
   the model's own damping no constant rate reaches either bound; those paths arise only through a
   steep rate draw combined with the artefacts.
2. **No province carries the forecast this round.** Unlike the previous round, where North Kivu's rate
   moved the +4 cumulative across a ±4.5 % range, §11 shows no single component moving it by more than
   3 %. The forecast's weakest point is therefore the *level*, not any rate: the anchor-week level of
   486 and the EWMA level of 474.5 differ by 2.4 %, and the 8-block level of 447.4 is 5.7 % below.
3. **The provincial single-week slopes are not trustworthy and are not used raw.** Ituri notified 23
   cases on 4 October and 56 on 11 October; moving the weekly boundary one day moves Ituri's block by
   about 33 cases, i.e. ~7 % of the national week. This is why `TREND_WEIGHTS` spreads the level over
   three blocks and why every component rate is shrunk toward zero from its raw slope.
4. **No vaccine or treatment effect is assumed (§5).** The evidence supports neither assuming one nor
   calling one impossible: the Beni and Butembo campaigns are real and new, but they target frontline
   workers, who account for **none of North Kivu's last 28 confirmed cases**, and Ituri and Bas-Uélé
   were in stock-out through much of the preceding fortnight.
5. **Two dated in-window events are modelled explicitly rather than ignored.** The North Kivu
   "Stop Ebola" day of **19 October** (A6, the first day of the +1 block, sign not settled by the
   evidence and therefore allowed to go either way) and the Beni–Butembo–Lubero strike ultimatum
   expiring about **29 October** (A7, inside the +2 block, P = 0.30). Neither is in the central path.
6. **κ is modelled nationally and held flat**, with no clinical interpretation and no provincial
   structure. The North Kivu governor's unscoped "about 60 %" case fatality of 17 October is flagged
   in §1 and not used.
7. **Right-truncation is not a factor in this series.** The national cumulative figures are a daily
   running total in the INSP SitReps and are not retrospectively back-filled by onset date, so a
   horizon-date value is what was reported on that date. The artefacts that *do* distort the curve —
   suppression episodes, detection catch-up, backlog lumps, missing reporting days, the two dated
   events — are carried explicitly as A1–A7.
8. **Where the data are too thin for a defensible component forecast.** Tshopo (14 a week), and
   "Other" — Bas-Uélé, Nord-Ubangi, Sud-Ubangi, South Kivu (2 a week combined) — are modelled as
   weakly rising with very wide dispersion, and their rates carry almost no information; together they
   are 3.3 % of the anchor week. Provincial daily splits parse reliably only from **2 October onward**
   (before that the narrative form in the re-synced `spread_summary.json` does not carry per-province
   counts), which is why the level uses three weekly blocks and not more. Provincial laboratory
   denominators cover only 4–5 days of 7 even for Ituri and North Kivu, so **only the national
   denominator test (7/7 days for the last two weeks) is relied on**; the provincial Chiu indices are
   reported for colour and no parameter is set from them. Haut-Uélé's occasional very high daily
   positivity (25.0 % on 16 October, 7 of 28) rests on denominators in the twenties and is not used.
9. **The horizon date may carry no published value.** Every past Sunday in the comparison window (27
   September, 4, 11 and 18 October) is present in the CSV, but 7 and 8 October are not. A5 carries this
   at P = 0.10 per boundary. If a horizon date is genuinely unpublished, the forecast should be scored
   against the cumulative as reported for that date once the gap is filled.

---

## 13. Self-check

Run by `reasoning/code/2026-10-20_numbers-forecast-full_validate.py`, which re-derives the anchor,
the horizons and `days_from_anchor` from the raw `DRC_numerical_data_daily.csv` rather than from the
frame, and recomputes the central-path arithmetic from the parameters alone:
**225 checks passed, 0 failed — VALIDATION PASS.**

* header matches the required schema exactly; **16 data rows**; `country` = DRC on every row
* anchor re-derived as 2026-10-18 / 9,552 / 4,602; horizons 2026-10-25, -11-01, -11-08, -11-15, all
  Sundays, all strictly after `forecast_date`, with `days_from_anchor` 7 / 14 / 21 / 28
* `new` covers the **7-day bridging interval** at +1 and **7 days** at +2…+4
* every value a non-negative integer, ascending `lo90 ≤ … ≤ median ≤ … ≤ hi90` on all 16 rows
* cumulative ≥ anchor and non-decreasing across horizons at every one of the 19 quantile levels
* **+1 cumulative = anchor + +1 new at every one of the 19 levels**, both metrics
* the deterministic central path [469.8, 465.9, 462.7, 460.0], the total level 474.52 and the mixture
  rate −0.01055 are reproduced independently from the parameters
* the weekly case and death blocks are re-derived from the raw series and match the frame
* all six naive benchmarks (14-, 21- and 28-day pace, both metrics) fall inside the +1 90 % band
* implied median cumulative CFR stays in 48.14 – 48.20 % at every horizon
* 90 % bands widen monotonically with horizon for both metrics and both types
* every current-outbreak figure traces to an in-repo file; every web input is cited with URL and date
