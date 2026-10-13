# Four-week-ahead reported-numbers forecast — 2026 Bundibugyo virus disease outbreak, DR Congo

**forecast_date** 2026-10-13 · **information cutoff** 2026-10-13 (UTC, pipeline issue time) · **country** DRC only
**Output** `forecasts/numbers/2026-10-13_full.csv` (16 rows: cases/deaths × new/cumulative × +1…+4)

This forecast is about **reported confirmed counts only** — the two national series
`national_cumulative_confirmed_cases` and `national_cumulative_confirmed_deaths` in
`data/processed/DRC_numerical_data_daily.csv`. It says nothing about true incidence, about
under-ascertainment, about spillover to other countries, or about whether the epidemic curve has
formally turned.

**Scripts — every CSV value is produced by these, none is typed in** (run with `/usr/bin/python3`,
which carries numpy 2.5.3):

| file | role |
|---|---|
| `reasoning/code/2026-10-13_numbers-forecast-full_fit.py` | reads the in-repo series and summaries; derives the anchor, the horizons, the anchor-aligned weekly blocks, the provincial daily splits and weekly blocks, the national and provincial laboratory denominators, the community post-mortem share of deaths; scores every past round; writes the frame |
| `reasoning/code/2026-10-13_numbers-forecast-full_frame.json` | the frame — the only source of outbreak numbers the model consumes |
| `reasoning/code/2026-10-13_numbers-forecast-full_model.py` | the joint predictive simulation and the CSV writer |
| `reasoning/code/2026-10-13_numbers-forecast-full_sim.json` | parameters, deterministic central path, re-centring factors, the 16 rows |
| `reasoning/code/2026-10-13_numbers-forecast-full_sensitivity.py` | how far the median moves under each alternative setting of every named judgement call |
| `reasoning/code/2026-10-13_numbers-forecast-full_validate.py` | independent re-derivation from the raw series, the full self-check, the central-path arithmetic recomputed from scratch, naive-benchmark placement (**126 checks, 0 failures — VALIDATION PASS**) |

---

## 1. Anchor and horizons

`data/processed/DRC_numerical_data_daily.csv` runs to **2026-10-10**, the last date on or before
the cutoff carrying either cumulative confirmed cases or cumulative confirmed deaths. The validator
re-derives this from the raw CSV rather than trusting the frame.

| | value |
|---|---|
| **anchor_date** | **2026-10-10** (a Saturday) |
| **anchor cumulative confirmed cases** | **8,978** |
| **anchor cumulative confirmed deaths** | **4,336** |
| cumulative crude CFR at the anchor | **48.30 %** |

| horizon | date | days_from_anchor | block covered | block length |
|---|---|---|---|---|
| +1 | 2026-10-18 | **8** | 11 – 18 Oct inclusive | **8 days (bridging)** |
| +2 | 2026-10-25 | 15 | 19 – 25 Oct | 7 days |
| +3 | 2026-11-01 | 22 | 26 Oct – 1 Nov | 7 days |
| +4 | 2026-11-08 | 29 | 2 – 8 Nov | 7 days |

**Provenance and cross-checks (all in-repo).** The INSP SitRep narrative reproduced in
`data/spread-summaries/spread_summary.json` (DRC country record) matches the CSV on every day of
the anchor week. SitRep n°149 for the reporting day of 10 October records *"64 new confirmed cases
… Ituri (30), North Kivu (25), Haut-Uélé (7) and Tshopo (2) — with 21 confirmed deaths of the day
(13 community deaths and 8 deaths in Ebola treatment centres). The country reaches 8,978 confirmed
cases and 4,336 confirmed deaths (case fatality 48.3 %)"* — the CSV row exactly.

Two independent cross-checks inside the repo:

* **WHO AFRO weekly external situation report 21** (data as of 4 October 2026, quoted in
  `spread_summary.json`): *"487 confirmed cases and 224 confirmed deaths were reported in the week
  ending 4 October, taking the cumulative national total to 8,603 confirmed cases including 4,148
  deaths (case fatality 48.2 %)."* The series gives cum(2026-10-04) − cum(2026-09-27) =
  8,603 − 8,116 = **487** and 4,148 − 3,924 = **224**. Exact match, and it independently validates
  the two-day jump across 3 October discussed below.
* **Congo Quotidien, 12 October 2026** (French), citing the North Kivu provincial response
  coordination (`data/web_research/effectiveness_summary.json` entry 86,
  <https://www.congoquotidien.com/2026/10/12/ebola-nord-kivu-25-nouveaux-cas/>): 25 new confirmed
  cases in North Kivu in a single day across nine health zones — the same 25 that SitRep n°149
  books for 10 October. Used as corroboration only; no count in this forecast comes from the web.

**Gaps in the CSV, and how they are handled** (all in `..._fit.py`, parameter `IMPUTE_1003`):

* **2026-10-07 and 2026-10-08** are blank in the CSV's two confirmed-count columns but carried by
  the SitRep narrative in the same repository (n°146: 8,787 / 4,242; n°147: 8,845 / 4,275). They are
  filled from the narrative. This is a CSV-assembly gap, not a reporting gap.
* **2026-10-03** is a genuine reporting gap: no SitRep was published (n°141 covers 2 Oct, n°143
  covers 4 Oct). The cumulative moved 8,442 → 8,603 (+161 cases) and 4,080 → 4,148 (+68 deaths) over
  the two days, while n°143 states 59 new confirmed cases and 23 + 11 = 34 confirmed deaths **for 4
  October**, so 3 October carried 161 − 59 = **102 cases** and 68 − 34 = **34 deaths**. That is the
  `IMPUTE_1003 = "sitrep"` convention. The alternative even split (8,522.5 / 4,114) is carried in
  the sensitivity table (§11) and moves the +4 cumulative median by **+0.2 %** — it is not a
  material judgement call.

**Disagreements with the series, flagged and not resolved.**
`data/web_research/other_findings_summary.json` entry 74 (12 October 2026) records news-reported
government totals running behind WHO-sourced totals in early October; entry 0 (12 October) records
that contact-tracing coverage is quoted on two incompatible denominators (≈ 80 % of *listed*
contacts in INSP reporting against Africa CDC's 23 % of *expected* contacts, AP copy via NY1,
7 October 2026, <https://ny1.com/nyc/all-boroughs/ap-top-news/2026/10/07/ebola-creates-new-hot-spots-in-congo-as-responders-describe-chaotic-response>).
`data/context-summaries/context_summary.json` entry 194 records that pillar reporting into the
national SitRep is incomplete and uneven — Ituri transmitted no alert data at all for 8 October and
neither Ituri nor Sud-Ubangi for 10 October, and community-engagement completeness in Ituri was
36 – 39 % of health zones over 8 – 10 October. **None of these touch the two forecast metrics**,
whose daily rows are internally consistent with the SitRep narratives on every day of the anchor
week; they are the reason the artefact parameters A1 and A5 (§6) are not set to zero.

---

## 2. Scoring the previous round, and the full record — what changed as a result

### 2.1 The 2026-10-06 round

That run (`forecasts/numbers/2026-10-06_full_v2.csv`, anchor 2026-10-02: 8,442 / 4,080) placed its
+1 at 2026-10-11 over a 9-day block. The series now reaches 2026-10-10, so **8 of those 9 days are
observed**. Computed by `..._fit.py` and re-checked by `..._validate.py`:

| metric | +1 forecast median (9-day block) | observed 3 – 10 Oct (8 days) | pace extrapolated to 9 days | where that sits in the forecast |
|---|---|---|---|---|
| cases | 536 (59.6 /day) | **536 (67.0 /day)** | **603** | **≈ 75th percentile** |
| deaths | 261 (29.0 /day) | **256 (32.0 /day)** | **288** | **≈ 70th percentile** |

Both inside the 50 % interval, both above the median. **The previous run under-forecast again, for
the second round running, and for the same reason:** it imposed a continuing decline of
−0.0388 /week on a series that has stopped declining.

### 2.2 The whole record

All 78 scorable DRC "new" points from this repo's past rounds (partial final blocks pro-rated to the
full block length), by horizon:

| horizon | n | 50 % coverage | 90 % coverage | mean log(observed / median) | sd |
|---|---|---|---|---|---|
| +1 | 24 | 0.54 | 0.96 | **−0.012** | 0.212 |
| +2 | 20 | 0.45 | 0.85 | **−0.078** | 0.314 |
| +3 | 18 | 0.56 | 1.00 | **−0.163** | 0.249 |
| +4 | 16 | 0.63 | 0.88 | **−0.248** | 0.284 |
| all since 2026-09-01 | 38 | 0.55 | 0.95 | −0.093 | — |

So the **+1 median is now essentially unbiased**, while the longer horizons have on average sat too
*high* — but that long-horizon bias is concentrated in three rounds that extrapolated growth into a
decline (2026-07-28 at log-ratio −0.71, 2026-08-18 at −0.40, 2026-09-15 at −0.49). The two most
recent rounds erred the other way. The honest summary is **the medians have chased whatever the last
week did, in both directions**, and the interval widths have been about right (overall 50 %
coverage ≈ 0.55, 90 % coverage ≈ 0.92).

### 2.3 Four changes, each a named parameter in the code

1. **`CENTRAL_R` — stop imposing a decline that the series has stopped showing.** The mixture rate
   is **−0.00903 /week** (essentially flat), against −0.0388 last week and −0.0855 the week before.
   It is *derived* from the component rates, not chosen: §7.
2. **`USE_SHARE_x_NATIONAL = True` — a new, more faithful level construction.** Previous rounds built
   provincial levels by scaling the parsed SitRep days up to a week, which systematically mis-states
   a week with a missing reporting day (the week ending 2026-10-03 would come out at 437 instead of
   the national 477). The components are now built as *(provincial share of the parsed days) ×
   (national weekly block from the CSV)*, so the national series remains the sole authority on the
   level and the SitRep parse supplies only the composition. The resulting level,
   **L = 433.0 against an observed anchor week of 434 (ratio 0.998)**, is coherent with the
   independent 8-block log-linear fitted level of 428.4 and the 4-block mean of 444.5.
3. **`TREND_WEIGHTS = (0.15, 0.30, 0.55)`.** The anchor week is no longer an outlier (it sits between
   the 8-block fit and the 4-block mean), so the level is only mildly shrunk toward the two earlier
   weeks, and the oldest of the three — the week ending 2026-09-26, which carries the documented A1
   suppression episode — stays the lightest.
4. **`A5_SLIP_P = 0.12` — a new, explicitly modelled artefact.** Three of the last 30 CSV rows are
   missing a confirmed-count value (3, 7 and 8 October). A horizon date without a published
   cumulative shifts roughly one day of count across the block boundary. A5 carries that
   boundary jitter while conserving the cumulative on every path (§6).

**What did *not* change:** the model family (damped-rate sub-epidemic mixture over provincial
components, Monte-Carlo percentile intervals), the artefact set A1–A4, the short-lag death coupling,
and the decision to assume **no measurable pharmaceutical effect on reported counts inside the
window** (§5).

---

## 3. What the series says

Non-overlapping 7-day blocks ending at the anchor (a Saturday), so every block is day-of-week
balanced. Printed by `..._fit.py`; the two blocks that straddle 3 October use the `IMPUTE_1003`
convention of §1.

| block ending | new confirmed cases | ×prev | new confirmed deaths | ×prev | κ = D/C |
|---|---|---|---|---|---|
| 2026-08-01 | 548 | — | 252 | — | 0.460 |
| 2026-08-08 | 546 | 0.996 | 303 | 1.202 | 0.555 |
| 2026-08-15 | 651 | 1.192 | 365 | 1.205 | 0.561 |
| 2026-08-22 | 569 | 0.874 | 317 | 0.869 | 0.557 |
| 2026-08-29 | 527 | 0.926 | 269 | 0.849 | 0.510 |
| 2026-09-05 | 563 | 1.068 | 264 | 0.981 | 0.469 |
| 2026-09-12 | 596 | 1.059 | 300 | 1.136 | 0.503 |
| 2026-09-19 | 472 | 0.792 | 224 | 0.747 | 0.475 |
| 2026-09-26 | 395 | 0.837 | 202 | 0.902 | 0.511 |
| 2026-10-03 | 477 | 1.208 | 213 | 1.055 | 0.447 |
| **2026-10-10 (anchor)** | **434** | **0.910** | **222** | **1.042** | **0.512** |

**The decline has stalled.** The four blocks since mid-September run 472, 395, 477, 434 for cases
and 224, 202, 213, 222 for deaths. Estimators that need no imputation at all:

| comparison | cases | deaths |
|---|---|---|
| 14 days to 2026-10-10 vs the preceding 14 | **911 vs 867 = +5.1 %** (**+0.0248 /week**) | 435 vs 426 = +2.1 % (+0.0104 /week) |
| 21 days to 2026-10-10 vs the preceding 21 | 1,306 vs 1,631 = −19.9 % (−0.0741 /week) | 637 vs 788 = −19.2 % (−0.0709 /week) |
| 28 days to 2026-10-10 vs the preceding 28 | 1,778 vs 2,255 = −21.2 % (−0.0423 /week) | 861 vs 1,150 = −25.1 % (−0.0515 /week) |

Day-of-week-balanced log-linear fits ending at the anchor:

| window | cases r /week | fitted level at the anchor | residual sd | deaths r /week |
|---|---|---|---|---|
| **last 4 blocks** | **−0.0063** | **439.1** | 0.107 | **+0.0026** |
| last 5 blocks | −0.0624 | 415.1 | 0.135 | −0.0653 |
| last 6 blocks | −0.0614 | 415.7 | 0.117 | −0.0571 |
| **last 8 blocks** | **−0.0439** | **428.4** | 0.104 | −0.0566 |
| last 10 blocks | −0.0384 | 435.4 | 0.106 | −0.0560 |

Mean log weekly case ratio: last 2 **+0.047**, last 3 −0.028, last 4 −0.079, last 5 −0.052, last 8
−0.051. So the plausible range for the current national rate is roughly **−0.06 to +0.02 /week**,
and the *most recent* window (4 blocks, 14 days) sits at the flat end. The single week-to-week ratio
remains the noisy part: sd of the log weekly case ratio over the last eight ratios is **0.142**
(deaths 0.138); the lag-1 autocorrelation of the residuals around the 8-block trend is now only
−0.044 for cases (−0.128 for deaths), i.e. the strong mean reversion that justified heavy shrinkage
last week has weakened.

**The anchor week has no lump and no within-week drift.** Daily new confirmed cases 4 – 10 Oct ran
59, 62, 63, 59, 58, 69, 64 (= 434, sd 3.8) and deaths 34, 30, 27, 37, 33, 40, 21 (= 222). This is the
smoothest week of the outbreak; there is nothing in it to smooth away.

---

## 4. Is the plateau real, or is it detection? — the denominator test

Laboratory denominators are parsed out of `data/npi-summaries/npi_summary.json` and
`data/context-summaries/context_summary.json` by `..._fit.py`. **The provincial parse is validated
day by day against the SitRep provincial case counts** — a province-day is kept only when the
parsed positive count equals that province's confirmed-case count for the same day — which is why
only Ituri and North Kivu are used (in Tshopo and Bas-Uélé the narrative's "n of N" form collides
with contact-tracing figures and fails the check).

Matched weekly comparison, week ending 2026-10-03 (6 parsed days) against the anchor week (7 days):

| | samples/day | positivity | confirmed cases/day | Chiu ascertainment index |
|---|---|---|---|---|
| **Ituri** | 197.2 → **177.6** (**−9.9 %**) | 18.17 % → **17.06 %** (−1.11 pp) | 35.83 → **30.29** (**−15.5 %**) | 2.552 → 2.273 (**−10.9 %**) |
| **North Kivu** | 143.5 → **182.6** (**+27.2 %**) | 15.56 % → **14.63 %** (−0.93 pp) | 22.33 → **26.71** (**+19.6 %**) | 1.864 → 1.977 (**+6.0 %**) |
| **National** | 371.2 → **403.4** (**+8.7 %**) | 16.84 % → **15.37 %** (−1.47 pp) | 62.5 → **62.0** (−0.8 %) | 3.244 → 3.087 (**−4.8 %**) |

The ascertainment index is that of Chiu & Ndeffo-Mbah (*PLoS Comput Biol* 2021;17(9):e1009374,
<https://doi.org/10.1371/journal.pcbi.1009374>; undiagnosed prevalence ∝ √(positivity × case rate)),
computed on matched days only. The 5-percentage-point / 20 %-volume threshold framework used in
earlier rounds is that of the in-repo laboratory study (`flexible_summary.json` entry 71,
Preprints.org, 3 August 2026, <https://doi.org/10.20944/preprints202608.0100.v1>).

**This is the single most important reading in the forecast, and it cuts both ways:**

* **Ituri is genuinely declining.** Cases fell 15.5 % on 9.9 % *less* testing, but positivity fell
  as well (−1.11 pp), so the fall is not purely a testing artefact; the Chiu index puts the genuine
  decline at about **−11 % /week**, shallower than the raw −15.5 %.
* **North Kivu's reported rise is mostly detection.** Cases rose 19.6 % while testing rose 27.2 %
  and positivity *fell* 0.93 pp; the Chiu index rises only **+6 % /week**. Roughly two-thirds of
  North Kivu's reported growth is a larger denominator, not a larger epidemic.
* **Nationally the two almost cancel.** Reported cases per day are flat (−0.8 %) on 8.7 % more
  testing, i.e. the underlying pressure is falling slowly (Chiu −4.8 % /week) while the *reported*
  count stands still. A forecast of reported counts must track the reported count, not the index.

**Corroboration, and the one signal that cuts the other way:**

1. **Composition.** The provincial weekly blocks (share × national block, §7.1) go
   Ituri 256 → 273 → **212** and North Kivu 109 → 170 → **187**; North Kivu's share of the national
   week has gone 27.7 % → 35.7 % → **43.1 %**. MSF's 5 October update, reported by Al Jazeera on
   11 October 2026 (`effectiveness_summary.json` entry 86,
   <https://www.aljazeera.com/news/2026/10/11/ebola-spreads-in-eastern-drc-as-kenya-confirms-imported-case>),
   independently puts North Kivu at *"nearly 40 percent of newly confirmed cases nationwide, up from
   24 percent at the end of August"*.
2. **Geographic expansion has not stopped.** Alimbongo (North Kivu) became newly affected on
   2 October and Dakwa (Bas-Uélé) on 8 October, taking the outbreak to **65 of 167 health zones
   (38.9 %) in seven provinces**; WHO AFRO's situation report 21 notes 46 of the then-64 affected
   zones had reported a confirmed case in the preceding 21 days.
3. **Capacity is the brake on North Kivu's reported count, not transmission.** INSP records North
   Kivu CTE/CT bed occupancy of **87.2 % (9 Oct) and 94.9 % (10 Oct)** against Ituri's 30.6 – 35.5 %
   (`pharma_summary.json` entry 3); MSF's Butembo coordinator says treatment capacity *"has been
   stretched to its limit for weeks"* and MSF's 28 September figure is that **34 % of confirmed
   patients were treated in non-specialised health facilities**. In Ituri, alerts validated at the
   Mambasa crossings could not be referred on 9 and 10 October *for lack of places*
   (`context_summary.json` entry 19). A detection system at its ceiling cannot keep expanding its
   denominator at +27 % /week, which is why North Kivu's forecast rate is set far below its raw
   slope.
4. **Against all of this**, the Health Minister told a Kinshasa press conference on 2 October that
   *"the peak is really behind us"*, with 12 of 63 zones past 42 days without a case and 8 more at
   22 – 42 days (Radio Okapi, 3 October 2026,
   <https://www.radiookapi.net/2026/10/03/actualite/sante/ebola-baisse-du-nombre-de-nouveaux-cas-assure-le-ministre-de-la-sante>),
   and the World Bank's Africa health lead described *"very promising signs"* after a 5 October
   Bunia field visit (Radio Okapi, 6 October 2026). Africa CDC's Director-General, the same week,
   said *more than 70 % of new cases arise outside known contacts, at least 60 % of deaths occur
   outside treatment centres and only 23 % of expected contacts have been traced*, and could not say
   when the outbreak would end (AP via NY1, 7 October 2026). **No source reconciles the two
   readings.** The flat central path sits between them.

---

## 5. Intervention effects inside the window — assessed, and excluded from the central path

**Vaccination: no measurable effect on reported confirmed counts over the next 29 days.**
`data/pharma-summaries/pharma_summary.json` (entry 69) records **8,497 people vaccinated across 15
health zones in five provinces as of 4 October 2026** — frontline (PPL/TPL) and compassionate
vaccination with ERVEBO only, against a Bas-Uélé provincial target alone of 13,202. Within the
forecast window the deployment is going *backwards* in the epicentre: **in Ituri the vaccination of
frontline providers and the Ervebo/BDBV cross-immunity study remained suspended on 9 and 10 October
pending supply from the national EPI**, and **Bas-Uélé's provincial Ervebo stock was exhausted (0
doses) from 8 October**, with the provincial cumulative stuck at 1,500 of 13,202 (11.4 %) on both
9 and 10 October. Haut-Uélé launched vaccination in the Mayogo health area on 8 October and had used
399 of 500 doses by 10 October. Ituri supplies 48.9 % of the anchor week's confirmed cases and has
no vaccination running. **There is no basis for assuming a vaccine effect, and none is applied.**
The BRAVO Ervebo-effectiveness trial in frontline workers launched at the epicentre is recorded
in-repo as `too_early` (`effectiveness_summary.json` entry 72, 10 October 2026).

**Therapeutics: no effect on national κ.** The Partners, Oracle and EBO-PEP trials continued in
Ituri through 10 October; Tshopo records 439 people cumulatively given the experimental treatment,
of whom 40 were confirmed cases, and 399 given post-exposure prophylaxis. At tens of confirmed cases
these cannot move a national confirmed-death ratio within four weeks, and no κ drift is imposed.

**Non-pharmaceutical capacity is expanding, and mostly raises *detection*.** Katwa's CTE enlargement
was completed on 5 October, the standardised Isiro CTE was handed over by WHO on 8 October, and the
Musienene CTE, the Bafwasende CTE, the Konga-Konga isolation site and the Buta transit centre are
under construction; Bas-Uélé still has **no CTE and no ambulance** and isolates patients in
non-standardised transit centres. Decentralised PCR placement is modelled in-repo as the highest-
leverage intervention available, with Beni, Logo, Kyondo, Nyarambe and Butembo as top-ranked sites
(medRxiv, 5 October 2026, <https://www.medrxiv.org/content/10.64898/2026.09.29.26364338v1.full>).
Capacity that finds more cases pushes *reported* counts **up**, which is why it enters through the
upward artefacts A3 and A4 rather than through a downward step.

**Published forward-looking work, considered and not used numerically.** The CDC MMWR scenario
projections (<https://www.cdc.gov/mmwr/volumes/75/wr/mm7522e1.htm>) are three-month scenarios run
from 24 May 2026 data. The Epiforecasts real-time outbreak-size analysis
(<https://epiforecasts.io/BVDOutbreakSize/v1/analysis>) targets *true* outbreak size. The 5 October
IDM preprint reports a latest realised Rt of **1.11** (R0 2.63, generation interval mean 15.3 days,
SD 9.3) but is calibrated only to 2 August 2026 data and projects 540 days ahead. None of them is a
four-week forecast of *reported confirmed counts*, and none is used numerically here; the Rt > 1
posterior is noted as consistent with a flat-to-rising reported series rather than a turning one.

---

## 6. Reporting artefacts carried explicitly

Each is a named parameter in `..._model.py` with its own probability and magnitude. None is applied
to the central path; all of them shape the bands.

| id | process | parameterisation | evidence (all in-repo) |
|---|---|---|---|
| **A1** | **Reporting suppression** from a responder stoppage or an access/security incident — transient (one block), not given back, because a community death not swabbed at the time is never confirmed later | P = **0.18** per block, multiplier U(0.82, 0.96) | a decontamination team attacked by the population at the Boikeni health centre on 7 Oct and freed by the security services; the safe-burial team attacked at the Bundji quarter office 8–9 Oct; North Kivu's burial and decontamination teams able to work only under escort throughout 7–10 Oct; the surveillance focal point of Kabondo HZ (Tshopo) seriously wounded with machete blows during an investigation on 6 Oct; youths stoning a rapid-response team at Biakato (Ituri) on 9 Oct; two bodies seized from the Bunia ISTM treatment centre on 5 Oct; the Butuhe point of control closed since the fatal incident of 26 Sep; Avakubi and Zunguluka (Ituri) non-functional for insecurity on 9–10 Oct; AFC/M23 closing four axes around Kanyabayonga (11 Oct) |
| **A2** | **Backlog / harmonisation lump** — an additive one-off, not rescaled with the level | P = **0.05** per block, size U(60, 320) cases, deaths at 0.55 × the case lump | the single observed event, 22 July 2026: +369 confirmed cases and +236 confirmed deaths on one day (deaths/cases 0.64); eleven weeks with no repeat |
| **A3** | **North Kivu detection catch-up** — persistent (a level shift on the North Kivu component only, never given back) | P = **0.15** per block, multiplier U(1.05, 1.22) | NK samples/day +27.2 % week-on-week with positivity −0.93 pp; Katwa CTE enlargement completed 5 Oct and Musienene CTE under construction; vaccination announced for Butembo 12 Oct; MSF's 34 % of confirmed patients treated outside Ebola-equipped facilities — a detectable reservoir |
| **A4** | **National ascertainment catch-up** — persistent | P = **0.07** per block, multiplier U(1.03, 1.15) | Africa CDC, 6 Oct: only 23 % of expected contacts traced and >70 % of new cases outside known contacts; national contact follow-up 80.0–83.5 % of *listed* contacts over 5–10 Oct against a 95 % threshold, INSP itself calling it "fluctuating and deserving particular attention" |
| **A5** | **Reporting-calendar slippage** — a block-boundary jitter that conserves the cumulative: with probability P the horizon date carries no published cumulative, so ~1 day of count moves from that block into the next | P = **0.12** per boundary | 3 of the last 30 CSV rows (3, 7, 8 Oct) and 11 of ~150 rows overall carry no confirmed-count value; 2026-10-03 is a genuine no-SitRep day |

---

## 7. The central path, with arithmetic

### 7.1 Structure and component levels

A **damped-rate sub-epidemic mixture** over five provincial components of *reported confirmed
cases*. Each component *p* carries a weekly notification rate λ_p and a weekly log growth rate r_p;
over a block of Δ weeks it contributes `λ_p·(e^{r_pΔ}−1)/r_p`, then `λ_p ← λ_p·e^{r_pΔ}` and
`r_p ← r_p·φ_p^Δ`, so each rate decays geometrically toward zero rather than being held constant
over a 29-day horizon.

Sub-epidemic decomposition follows Chowell, Tariq & Hyman, *A novel sub-epidemic modeling framework
for short-term forecasting epidemic waves* (*BMC Medicine* 2019;17:164,
<https://doi.org/10.1186/s12916-019-1406-6>), whose explicit motivation is trajectories that
standard single-peak growth models cannot produce — including **steady incidence with sustained or
damped oscillations**, which is exactly what this series is now doing. The damped-rate rather than
saturating choice follows Roosa, Tariq, Yan, Hyman & Chowell, *Multi-model forecasts of the ongoing
Ebola epidemic in the Democratic Republic of Congo, March–October 2019* (*J R Soc Interface*
2020;17(169):20200447, <https://doi.org/10.1098/rsif.2020.0447>), who report that every model they
tested failed to predict the February 2019 resurgence. Monte-Carlo percentile intervals follow
Worden, Wannier, Hoff et al. (*PLoS Negl Trop Dis* 2019;13(8):e0007512). **400,000 paths, seed
20261013.**

**Component weekly blocks = (provincial share of the parsed SitRep days of that week) × (national
weekly block from the CSV).** Parsed days: 6/7, 6/7, 7/7 (the two missing days are 23 September and
3 October, both days on which the narrative's provincial sentence does not parse or no SitRep
exists).

| week ending | national block | Ituri | North Kivu | Haut-Uélé | Tshopo | Other |
|---|---|---|---|---|---|---|
| 2026-09-26 | 395 | 64.92 % → **256.4** | 27.69 % → **109.4** | 5.54 % → **21.9** | 0.92 % → **3.6** | 0.92 % → **3.6** |
| 2026-10-03 | 477 | 57.33 % → **273.5** | 35.73 % → **170.4** | 5.60 % → **26.7** | 1.33 % → **6.4** | 0 % → **0.0** |
| **2026-10-10 (anchor)** | **434** | 48.85 % → **212.0** | 43.09 % → **187.0** | 5.07 % → **22.0** | 2.30 % → **10.0** | 0.69 % → **3.0** |

`TREND_WEIGHTS = (0.15, 0.30, 0.55)` over those three blocks, each older block detrended forward to
the anchor week at that component's own central rate:

`L_p = exp( Σ_k w_k · [ ln(block_k) + r_p·(weeks from block k to the anchor) ] )`

| component | blocks (09-26 / 10-03 / 10-10) | **L (EWMA level)** | central **r** /week | φ |
|---|---|---|---|---|
| **Ituri** | 256.4 / 273.5 / **212.0** | **223.75** | **−0.085** | 0.90 |
| **North Kivu** | 109.4 / 170.4 / **187.0** | **176.60** | **+0.085** | 0.85 |
| **Haut-Uélé** | 21.9 / 26.7 / **22.0** | **23.02** | **−0.020** | 0.90 |
| **Tshopo** | 3.6 / 6.4 / **10.0** | **7.78** | **+0.060** | 0.85 |
| **Other** (Bas-Uélé + Sud Ubangi + South Kivu) | 3.6 / 0.0 / **3.0** | **1.86** | **+0.050** | 0.85 |
| **total** | 395 / 477 / **434** | **433.01** | **−0.00903** | — |

Worked example, Ituri: ln 256.45 + 2(−0.085) = 5.54694 − 0.17 = 5.37694; ln 273.48 + (−0.085) =
5.61120 − 0.085 = 5.52620; ln 212.00 = 5.35659.
0.15(5.37694) + 0.30(5.52620) + 0.55(5.35659) = 0.80654 + 1.65786 + 2.94613 = **5.41053**;
exp = **223.75**. A zero block is floored at 0.5 (`SMALL_BLOCK_FLOOR`) so the log stays finite.

The total level is **433.0 against an observed anchor week of 434 — ratio 0.998** — between the
8-block log-linear fitted level of 428.4 and the 4-block mean of 444.5, both independent estimators.
Case-share-weighted mixture rate:
(223.75(−0.085) + 176.60(+0.085) + 23.02(−0.020) + 7.78(+0.060) + 1.86(+0.050)) / 433.01 =
(−19.019 + 15.011 − 0.460 + 0.467 + 0.093) / 433.01 = **−3.909 / 433.01 = −0.00903 /week**.

**Half-week calibration.** An observed weekly *total* is the integral of the rate over the preceding
week, `λ_A·(1−e^{−r})/r`, not the rate at the week's end. `HALFWEEK_CALIBRATION = True` backs λ_A
out properly: Ituri 223.75 / 1.043718 = **214.38**; North Kivu 176.60 / 0.958694 = **184.21**.

### 7.2 Why each rate was chosen

* **Ituri −0.085 /week.** Weekly blocks 256.4 → 273.5 → 212.0. The raw 1-week log ratio,
  ln(212.0/273.48) = **−0.2545**, is a single-week reading and is rejected as noise; the 2-week slope
  ln(212.0/256.45)/2 = **−0.0952** and the denominator test puts the genuine decline at
  ln(2.2727/2.5519) = **−0.1159** (Chiu −10.9 %). Against those, −0.085 is a *shrunk* estimate,
  pulled toward zero because Ituri dipped to 395-level in late September and rebounded, because its
  own bed occupancy (30–35 %) leaves detection headroom, and because the province keeps re-acquiring
  closed zones (Adja reported a confirmed case again on 6 October). sd 0.105.
* **North Kivu +0.085 /week.** Weekly blocks 109.4 → 170.5 → 187.0; 1-week slope
  ln(187.0/170.45) = **+0.0927**, 2-week slope ln(187.0/109.38)/2 = **+0.2681**. The denominator
  test says most of that is testing: Chiu ln(1.9771/1.8644) = **+0.0587 /week**. The published rate sits between the Chiu index and the 1-week
  slope. It is not set higher because 87–95 % bed occupancy and MSF's "stretched to its limit" put a
  ceiling on how much more the province can detect, and not lower because the province added
  Alimbongo, now supplies 43 % of the national week, and has the weakest contact follow-up in the
  country (76.0–80.2 %). **Widest rate sd of the three substantial components, 0.200**, truncated
  to (−0.55, +0.50), which keeps both a repeat of the August surge and a collapse alive.
* **Haut-Uélé −0.020 /week.** 21.9 → 26.7 → 22.0; flat. Dungu newly affected, the standardised Isiro
  CTE handed over on 8 October and PPL vaccination launched at Mayogo — both of which *raise*
  detection — against no sign of growth in the count. sd 0.200.
* **Tshopo +0.060 /week.** 3.6 → 6.4 → 10.0. The raw slope is +0.27/week; shrunk hard because a
  10-a-week series mean-reverts, INSP describes notification as "sporadic", and the province's rapid-
  intervention teams were physically attacked on 6–7 October. sd 0.280.
* **Other +0.050 /week.** Bas-Uélé acquired Dakwa on 8 October and has no CTE, no ambulance and zero
  vaccine stock; Sud Ubangi and South Kivu are quiet. Single digits; the sd (0.330) dominates.

The mobility mirror (`data/raw/bdbv2026_mobility_data`, described in
`data/processed/README_bdbv2026_mobility_data.md`) is **static** — the newest Flowminder relocation
matrices cover March→April 2026 and the IOM DTM series ends 22 December 2025 — so nothing in it can
time a four-week count forecast. It is used for one structural point only: the April-2026 Flowminder
outflow matrix puts estimated relocations from the Ituri epicentre zones into exactly the North Kivu
zones now driving the national count (Mongbwalu → Katwa 290, Mambasa → Katwa 251, Mambasa → Beni
216, Bunia → Katwa 154, Bunia → Beni 126), which is why North Kivu's rate is kept positive rather
than assumed to revert.

### 7.3 The resulting deterministic central mixture

Printed by `..._model.py`:

| block | Ituri | North Kivu | Haut-Uélé | Tshopo | Other | **total** | weekly-equiv | × anchor week |
|---|---|---|---|---|---|---|---|---|
| anchor week (7 d) | 212.0 | 187.0 | 22.0 | 10.0 | 3.0 | **434** | 434.0 | 1.000 |
| **+1** 2026-10-18 (**8 d**) | 233.5 | 221.1 | 25.8 | 9.5 | 2.2 | **492.0** | **430.5** | 0.992 |
| **+2** 2026-10-25 (7 d) | 187.4 | 210.3 | 22.1 | 8.8 | 2.1 | **430.7** | 430.7 | 0.992 |
| **+3** 2026-11-01 (7 d) | 174.4 | 224.5 | 21.7 | 9.2 | 2.1 | **432.0** | 432.0 | 0.995 |
| **+4** 2026-11-08 (7 d) | 163.5 | 237.3 | 21.4 | 9.6 | 2.2 | **434.0** | 434.0 | 1.000 |

Worked example, Ituri at +1: λ_A = 223.75 / 1.043718 = **214.38**; Δ = 8/7 = 1.142857 weeks;
block = 214.38 × (e^{−0.085×1.142857} − 1)/(−0.085) = 214.38 × 1.089094 = **233.48**. Then
λ ← 214.38 × e^{−0.0971429} = 194.53 and r ← −0.085 × 0.90^{1.142857} = **−0.07640**, so the +2 block
is 194.53 × (e^{−0.07640} − 1)/(−0.07640) = 194.53 × 0.96327 = **187.38**.

**The path is flat, and its flatness is a cancellation, not a stasis.** Ituri's share falls from
48.9 % to 37.7 % while North Kivu's rises from 43.1 % to 54.7 % — the two cross between +1 and +2.
The national weekly equivalent moves −0.8 %, +0.0 %, +0.3 %, +0.5 % across the four blocks.

**Median cumulative confirmed cases (as published):** 8,978 → **9,476 → 9,923 → 10,372 → 10,821**.

### 7.4 Why the published median sits ~1–2 % above the deterministic central path

Summing five components whose rates vary **independently** makes the national total right-skewed, so
the raw simulated median of the sum sits away from the sum evaluated at the central rates.
`RECENTRE_TO_CENTRAL_PATH = True` rescales the case paths by the per-horizon factors
**[1.0130, 0.9862, 0.9648, 0.9405]** so that the simulated median reproduces the documented central
path exactly; only the *shape* of the distribution around it comes from the simulation. The additive
backlog lump **A2 is applied after the rescaling** — a reporting lump's size does not scale with the
level — and because it adds to 5 % of paths it lifts the median of the mixture slightly above the
central path: published medians 498 / 438 / 441 / 444 against central 492.0 / 430.7 / 432.0 / 434.0,
i.e. **×1.012 / ×1.017 / ×1.021 / ×1.023**. That ~2 % is the whole difference between §7.3 and the
CSV.

---

## 8. Deaths

New deaths in a block are `κ · Δ · (0.80·c_block + 0.20·c_previous_block)` in weekly-equivalent case
rates, derived from the **re-centred** case paths so cases and deaths stay coherent on every path.

**Why the lag is short.** INSP's own daily breakdown (`context_summary.json` entry 141) gives the
community post-mortem share of confirmed deaths as **63.0 % (6 Oct), 70.3 % (7 Oct), 42.4 % (8 Oct),
75.0 % (9 Oct), 61.9 % (10 Oct)** — a mean of about **62 %**, down from 70.4 % the week before. A
community death confirmed by post-mortem swab *is* one of that day's new confirmed cases: death and
case are reported on the same day and carry no lag at all. Only the intra-CTE stream lags, and by
days. Hence `LAG_W_CURRENT, LAG_W_PREV = 0.80, 0.20`, slightly less extreme than last week's
0.82/0.18 because the community share has fallen. The clinical anchors behind the short lag remain
median onset-to-death **8 days (IQR 7–11)** in laboratory-confirmed EVD (Bah EI et al., *NEJM* 2014)
against a mean serial interval of **15.3 ± 9.3 days** (WHO Ebola Response Team, *NEJM*
2014;371(16):1481–95, <https://www.nejm.org/doi/full/10.1056/NEJMoa1411100>) — the same generation
interval the in-repo IDM preprint uses.

**κ level.** Three estimators, blended 0.35 / 0.35 / 0.30 (`KAPPA_BASE_WEIGHTS`):

* lagged anchor: 222 / (0.80×434 + 0.20×477) = 222 / 442.6 = **0.50158**
* 28-day trailing: 861 / 1,778 = **0.48425**
* mean of the last five weekly blocks (0.5034, 0.4746, 0.5114, 0.4465, 0.5115): **0.48948**

κ_base = 0.35(0.50158) + 0.35(0.48425) + 0.30(0.48948) = 0.175553 + 0.169488 + 0.146844 =
**0.49189** — inside the 0.45–0.51 band the series has held for ten weeks. **No drift is imposed**:
the last five blocks show no trend in κ. κ is modelled **nationally**, not provincially: North Kivu's
*cumulative* CFR (58–59 %) reflects its earlier phase, and no clinical interpretation is placed on
the ratio at all — `flexible_summary.json` entry 38 (medRxiv,
<https://doi.org/10.64898/2026.07.28.26359162>) finds health-zone fatality ratios in this outbreak
"index surveillance heterogeneity, ascertainment and administrative reporting rather than biological
severity or care quality".

κ uncertainty: common log-sd 0.075 per path, a per-block random walk of log-sd 0.045 scaled by
√(days/7), truncated to [0.33, 0.68].

Worked example at +1: lagged measure = 0.80(430.54) + 0.20(434) = 344.43 + 86.80 = **431.23**
weekly-equivalent; deaths = 0.49189 × 431.23 × 8/7 = **242.4** (published median 245 — the A2 lift of
§7.4).

**Median new confirmed deaths:** **245 (8 days), 218, 219, 221.**
**Median cumulative confirmed deaths:** 4,336 → **4,581 → 4,804 → 5,033 → 5,263.**

Implied median cumulative CFR: **48.34 % → 48.41 % → 48.52 % → 48.64 %**, against 48.30 % at the
anchor — a drift of +0.34 pp over four weeks, driven entirely by the arithmetic of a κ of 0.49
accruing on top of a 48.3 % stock. The +4 value stays below the **53.8 %** recorded in the 2012
Isiro BDBV outbreak in DRC (Kratz T et al., *PLoS ONE* 2015;10(6):e0129333,
<https://doi.org/10.1371/journal.pone.0129333>) and above the **40 %** of 2007 Uganda (MacNeil A et
al., *Emerg Infect Dis* 2010;16(12):1969–1972, <https://doi.org/10.3201/eid1612.100627>).

---

## 9. Dependence across horizons, and how the bands widen

The four intervals come from **one joint predictive distribution** — 400,000 complete sample paths —
and the CSV reports its marginal quantiles. Dependence is deliberate and comes from six sources that
persist along a path:

1. a **persistent common national rate shock** ε ~ N(0, **0.110**) added to every component's rate,
   so the provinces stay coupled through national financing, workforce, security and reporting
   policy;
2. **component rate draws** (sd 0.105 Ituri, 0.200 North Kivu, 0.200 Haut-Uélé, 0.280 Tshopo, 0.330
   Other) and **damping draws** φ, both fixed for the whole path;
3. a **common level shock** (log-sd **0.085**) plus component level shocks, fixed for the whole path.
   0.085 is calibrated to the genuine spread among the level estimators: ln(455.5 / 428.4) = 0.061
   between the 14-day pace and the 8-block fit, widened for the 4-block mean;
4. **persistent artefacts A3 and A4**, level shifts never given back once drawn;
5. the **κ random walk**, which carries forward from block to block;
6. **A5 boundary slippage**, which is negatively correlated between adjacent blocks by construction
   (a day lost from one block is gained by the next), so it widens the marginals without inflating
   the cumulative.

Only the per-block process noise (common log-sd 0.095 plus component, each scaled by √(days/7)) and
the transient artefacts A1 and A2 are independent across blocks. Because cumulative counts are
accumulated *on each path*, `cumulative = anchor + Σ new` holds path-by-path, so the cumulative
quantiles are automatically ≥ the anchor and non-decreasing. **Quantiles do not add**: only at +1
does each cumulative quantile equal anchor + the matching new quantile (8,978 + 498 = 9,476 at the
median, and likewise at all 19 levels — enforced and checked). At +2 the cumulative median is 9,923,
whereas naively adding the two new medians gives 8,978 + 498 + 438 = 9,914.

**How the width changes, and why:**

| horizon | cases 90 % width / median | deaths 90 % width / median | this repo's past runs | the error actually realised |
|---|---|---|---|---|
| +1 (8 days) | **0.669** | 0.714 | 0.86 | 0.71 |
| +2 | **1.021** | 1.087 | 1.21 | 1.12 |
| +3 | **1.422** | 1.461 | 1.61 | 1.02 |
| +4 | **1.860** | 1.864 | 2.07 | 1.33 |

The last column is the 90 % width a lognormal would need to match the *realised* rms log error of
this repo's own past forecasts at each horizon (0.212 / 0.324 / 0.298 / 0.377 from §2.2). This run
sits between the widths past rounds actually used and the widths their realised errors imply. It is
narrower than past rounds for a stated reason: **the median is now essentially persistence**
(the +1 median of 498 is 1.001 × eight days at the 21-day pace, 0.957 × the 14-day pace and 0.980 ×
the 28-day pace; the +4 weekly median of 444 is 1.023 × the anchor week and 0.999 × the 28-day pace
× 7), which removes the "chasing the last week" error that generated most of the realised spread.

The +1 band is the narrowest because only one block of process noise has accumulated, scaled by
√(8/7) = 1.069 for the bridging interval. From +2 onward the bands widen roughly in proportion to
accumulated rate uncertainty — a path's rate error compounds, so by +4 a share-weighted rate spread
of about ±0.15 /week contributes on the order of ±0.55 in log before damping. The persistent
artefacts A3 and A4 compound the same way, which is why the upper tail is fatter than the lower: at
+4, hi90/median = 2.30 against lo90/median = 0.44.

---

## 10. The forecast

`forecasts/numbers/2026-10-13_full.csv` — anchor 2026-10-10, **8,978 cases / 4,336 deaths**.

| metric | type | +1 (2026-10-18, 8 d) | +2 (2026-10-25) | +3 (2026-11-01) | +4 (2026-11-08) |
|---|---|---|---|---|---|
| cases | **new** median [50 %] (90 %) | **498** [438–567] (364–697) | **438** [358–537] (269–716) | **441** [334–582] (227–854) | **444** [315–629] (194–1,020) |
| cases | **cumulative** median [50 %] (90 %) | **9,476** [9,416–9,545] (9,342–9,675) | **9,923** [9,798–10,070] (9,650–10,320) | **10,372** [10,153–10,641] (9,906–11,116) | **10,821** [10,484–11,261] (10,123–12,098) |
| deaths | **new** median [50 %] (90 %) | **245** [217–278] (183–358) | **218** [180–266] (137–374) | **219** [167–291] (115–435) | **221** [157–315] (98–510) |
| deaths | **cumulative** median [50 %] (90 %) | **4,581** [4,553–4,614] (4,519–4,694) | **4,804** [4,742–4,883] (4,670–5,039) | **5,033** [4,921–5,173] (4,799–5,422) | **5,263** [5,092–5,483] (4,910–5,892) |

**Against the previous round at the dates both cover** (2026-10-06 v2 medians, cumulative cases):
2026-10-18 9,377 → **9,476** (+1.1 %); 2026-10-25 9,758 → **9,923** (+1.7 %); 2026-11-01 10,122 →
**10,372** (+2.5 %). Deaths at 2026-11-01: 4,895 → **5,033** (+2.8 %). The revision is upward,
modest, and is the direct arithmetic consequence of replacing a −3.9 %/week decline with a flat path
after the series ran at the ~75th percentile of the previous forecast.

**Placed against naive benchmarks** (printed by `..._validate.py`, all inside the +1 90 % band):

| | 14-day pace | 21-day pace | 28-day pace |
|---|---|---|---|
| cases, 8-day block | 520.6 (median = 0.957 ×) | 497.5 (**1.001 ×**) | 508.0 (0.980 ×) |
| deaths, 8-day block | 248.6 (0.986 ×) | 242.7 (1.010 ×) | 246.0 (0.996 ×) |

---

## 11. Sensitivity — how far the median moves under each alternative judgement

`..._sensitivity.py`, deterministic central path only (the bands are unchanged). Cumulative cases at
+4 (2026-11-08); the published figure is **10,821**, and the published 50 % interval is
10,484 – 11,261, the 90 % interval 10,123 – 12,098.

| judgement call | alternative | +4 weekly block | +4 cumulative cases |
|---|---|---|---|
| — | **as published** | **434** | **10,767** (central) |
| 2026-10-03 imputation | even split instead of the n°143 attribution | 440 | 10,790 (+0.2 %) |
| North Kivu rate | Chiu-index +0.059 | 410 | 10,700 |
| North Kivu rate | flat 0.000 | 365 | 10,569 |
| North Kivu rate | raw 1-week slope +0.179 | 545 | 11,060 |
| North Kivu rate | raw 2-week slope +0.288 | 739 | **11,536** |
| Ituri rate | 2-week slope −0.075 | 441 | 10,789 |
| Ituri rate | Chiu-index −0.117 | 413 | 10,700 |
| Ituri rate | raw 1-week slope −0.168 | 385 | 10,606 |
| Ituri rate | flat 0.000 | 506 | 10,983 |
| TREND_WEIGHTS | anchor week only (0/0/1) | 443 | 10,791 |
| TREND_WEIGHTS | equal (⅓/⅓/⅓) | 419 | 10,709 |
| TREND_WEIGHTS | drop the A1-affected week (0/0.35/0.65) | 450 | 10,826 |
| damping φ | none (φ = 1) / 0.80 / 0.95 everywhere | 442 / 436 / 440 | 10,778 / 10,770 / 10,776 |
| κ | lagged-anchor only 0.5016 / 28-day only 0.4843 / last-5 only 0.4895 | — | deaths +4 cum 5,233 / 5,202 / 5,212 (published 5,263) |

**Reading:** every alternative except North Kivu at its raw 2-week slope lands inside the published
50 % interval; that one lands at about the 80th percentile. The North Kivu rate is by a wide margin
the dominant judgement call; the 2026-10-03 imputation, the damping and κ are not material.

---

## 12. Key assumptions, and where the data are too thin

1. **The series is treated as having plateaued, not as still declining.** This is the single largest
   change from the previous two rounds and the single largest risk. It rests on the last four weekly
   blocks (472, 395, 477, 434 — log-linear slope −0.006 /week), on the 14-day-versus-14-day
   comparison (+5.1 %), and on the fact that the two previous rounds, both of which imposed a
   decline, both under-forecast at the ~70th–75th percentile. If the longer-window estimators
   (8-block −0.044, 21-day grid −0.074) are the right ones, the realised path tracks the lower half
   of the bands; a sustained −0.195 /week would be needed to reach the +4 lo90 of 194.
2. **North Kivu is the forecast.** It is set at +0.085 /week — between its Chiu-index rate (+0.059)
   and its raw 1-week slope (+0.093), far below its 2-week slope (+0.268) — with the widest rate sd
   (0.200) and the fastest damping (φ = 0.85). The province supplies 43 % of the anchor week and
   crosses Ituri inside the window. §11 shows the +4 cumulative moving from 10,569 to 11,536 across
   the defensible range of this one number.
3. **The flat national path is a cancellation of two opposite trends, which is less stable than a
   genuinely flat epidemic.** Small errors of opposite sign in the Ituri and North Kivu rates add
   rather than cancel in the national total. This is carried through the independent component rate
   draws and is a reason the bands are not narrowed further at +2 to +4.
4. **No vaccine or treatment effect is assumed (§5).** The evidence supports neither assuming one nor
   calling one impossible — it supports saying that the deployment is too small, is suspended in the
   province that supplies half the cases, and is too recent to move reported confirmed counts within
   29 days.
5. **κ is modelled nationally and held flat**, with no clinical interpretation. If North Kivu's
   incident κ diverges again from the national value, the deaths bands absorb it through the common
   κ shock and the random walk rather than through structure.
6. **Right-truncation is not a factor in this series.** The national cumulative figures are a daily
   running total in the INSP SitReps and are not retrospectively back-filled by onset date, so a
   horizon-date value is what was reported on that date. The artefacts that *do* distort the curve —
   suppression episodes, detection catch-up, backlog lumps, missing reporting days — are carried
   explicitly as A1–A5.
7. **Where the data are too thin for a defensible component forecast.** Tshopo (10 a week), Bas-Uélé
   (3) and Sud Ubangi / South Kivu (0) are modelled essentially as flat with very wide dispersion,
   and their rates carry almost no information; together they are 3.0 % of the anchor week.
   Provincial laboratory denominators are usable **only for Ituri and North Kivu** — the Tshopo and
   Bas-Uélé narrative form fails the validation check against the SitRep case counts, so no
   denominator test is run for them. Provincial case splits do not parse for 13–19 September or
   23 September, which is why the level uses three weekly blocks and not more. The week ending
   2026-10-03 depends on the 3 October imputation (§1, §11). **Haut-Uélé's 53.8 % single-day
   positivity on 10 October (7 of 13 samples)** is a 13-sample denominator and is not used.
8. **The horizon date may carry no published value.** Every past Sunday in the window of comparison
   (20 and 27 September, 4 October) is present in the CSV, but 3, 7 and 8 October are not. A5 carries
   this at P = 0.12 per boundary. If a horizon date is genuinely unpublished, the forecast should be
   scored against the cumulative as reported for that date once the gap is filled, exactly as the
   2026-10-07 and 2026-10-08 gaps were filled here from the SitRep narrative.

---

## 13. Self-check

Run by `reasoning/code/2026-10-13_numbers-forecast-full_validate.py`, which re-derives the anchor,
the horizons and `days_from_anchor` from the raw `DRC_numerical_data_daily.csv` rather than from the
frame, and recomputes the central-path arithmetic from the parameters alone:
**126 checks passed, 0 failed — VALIDATION PASS.**

* header matches the required schema exactly; **16 data rows**; `country` = DRC on every row
* anchor re-derived as 2026-10-10 / 8,978 / 4,336; horizons 2026-10-18, -10-25, -11-01, -11-08, all
  Sundays, all strictly after `forecast_date`, with `days_from_anchor` 8 / 15 / 22 / 29
* `new` covers the **8-day bridging interval** at +1 and **7 days** at +2…+4
* every value a non-negative integer, ascending `lo90 ≤ … ≤ median ≤ … ≤ hi90` on all 16 rows
* cumulative ≥ anchor and non-decreasing across horizons at every one of the 19 quantile levels
* **+1 cumulative = anchor + +1 new at every one of the 19 levels**, both metrics
* the deterministic central path [492.0, 430.7, 432.0, 434.0] and the mixture rate −0.00903 are
  reproduced independently from the parameters
* all six naive benchmarks (14-, 21- and 28-day pace, both metrics) fall inside the +1 90 % band
* implied median cumulative CFR stays in 48.3–48.7 % at every horizon
* bands widen monotonically with horizon for both metrics
* every current-outbreak figure traces to an in-repo file; every web input is cited with URL and date
