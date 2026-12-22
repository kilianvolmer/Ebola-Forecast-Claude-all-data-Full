# Four-week-ahead reported-numbers forecast — 2026 Bundibugyo virus disease outbreak, DR Congo

**forecast_date** 2026-12-22 · **information cutoff** 2026-12-22T00:58:00Z · **country** DRC
**anchor** 2026-12-18 (a **Friday**) — **13,566** cumulative confirmed cases,
**6,800** cumulative confirmed deaths
**output** `forecasts/numbers/2026-12-22_full.csv` (16 rows)

| horizon | date | weekday | days from anchor | block |
|---|---|---|---|---|
| +1 | 2026-12-27 | Sunday | **9** | **9 days**, Sat 19 Dec – Sun 27 Dec (**day 1 already reported**) |
| +2 | 2027-01-03 | Sunday | 16 | 7 days, Mon 28 Dec – Sun 3 Jan |
| +3 | 2027-01-10 | Sunday | 23 | 7 days, Mon 4 Jan – Sun 10 Jan |
| +4 | 2027-01-17 | Sunday | 30 | 7 days, Mon 11 Jan – Sun 17 Jan |

This forecast is about **reported confirmed counts only**. It is not a statement about true
incidence, about under-ascertainment, about spread to new provinces or countries, or about
whether the epidemic curve has turned.

**The headline of this round.** Three things moved together, all in the same direction.
(i) The anchor week printed **408** confirmed cases, the lowest weekly block since late
September and **6.4 %** below the EWMA level fitted to the six weeks before it — and the fall
is **entirely Ituri** (199 → 122 while North Kivu held at 277 → 276). (ii) The **2026-12-15
round's +1 horizon, day-of-week completed, came in at 488 cases against a published median of
519 and 276 deaths against 315**: cases just inside the 50 % interval, deaths *outside the
70 %* interval. The κ raise of that round (to 0.6079) was an over-correction, and the standing
walk-forward rule has already taken it back to **0.5702**. (iii) A walk-forward check built for
this round finds that in the six past blocks that sat as far below their own EWMA as this one
does, **the EWMA predictor ran hot by 5.2 %**; a shrunken 2.0 % of that is applied to the level.
Against the previous round's forecast for the same dates, cumulative cases move **−0.5 % to
−1.0 %** and cumulative deaths **−1.1 % to −2.3 %**.

Pulling the other way, and the reason the medians are not lower still: **19 December is already
reported** and printed **71 cases and 43 deaths**, above the anchor week's daily means of 58.3
and 32.1. That day is used as an observed first day of the +1 block, not forecast.

---

## 0. Sources

### 0.1 In repository — the only source of current-outbreak counts

| file | what is taken from it |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | **every** cumulative case and death figure: the anchor, the Friday-ending weekly blocks, the daily increments, the day-of-week tables, the isolation pool. |
| `data/processed/DRC_numerical_data_daily_metadata.json` | the `insp_fallback` record for **2026-12-19** (SitRep N°219), whose grid parse returned `71` / `43` where the cumulative columns were expected — the reason the 19 Dec row of the CSV carries blanks. Used as one of the two in-repo routes to that day's increment (§1.2). |
| `data/spread-summaries/spread_summary.json` | the INSP national sentence for each reporting day — the **19 December** national line (71 new confirmed cases, 43 confirmed deaths, 28 community / 15 treatment-centre, cumulative 13,637 / 6,843); the **provincial** daily splits used for the Ituri / North Kivu weekly blocks and the shares behind A6, A7 and A11; the community-death share behind the deaths lag. |
| `data/context-summaries/context_summary.json` | laboratory reporting completeness and positivity, surveillance-quality and security/access narrative, the inter-pillar reporting divergences recorded in §4.4. |
| `data/npi-summaries/npi_summary.json` | contact follow-up rates and denominators; the death-alert / safe-burial / post-mortem-swab lines used in §6 (A1) and §8.5. |
| `data/pharma-summaries/pharma_summary.json`, `data/web_research/effectiveness_summary.json` | **population-level** vaccination coverage and the fact that experimental treatment and post-exposure prophylaxis continue (§5). **Product names, regimens, dosing, trial design and any other operational clinical or laboratory detail in those files are outside this task's safety boundary; they were not opened for content, not summarised and not used.** |
| `data/web_research/{acceptance,other_findings,flexible,screened_sources}.json` | screened external material — qualitative context and artefact sizing only. **No number from it enters the model's level, rate or κ.** |
| `data/raw/bdbv2026_mobility_data/`, `data/processed/README_bdbv2026_mobility_data.md` | read; **not used** — see §12. |
| `data/processed/uganda/` | read; the Uganda series ends 2026-07-28 at 20 confirmed cases and 2 deaths. DRC-only forecast; not used. |
| `forecasts/numbers/*_full*.csv` | the 22 previously published rounds, scored in §2 and §9.1. Treated as a prior, not copied. |
| `reasoning/2026-12-15_numbers-forecast-full.md` | the previous round's method, re-fitted here, not copied. |

No `prior_forecasts/` mount exists in this repository; the previous round is read from
`forecasts/numbers/2026-12-15_full.csv` and `reasoning/2026-12-15_numbers-forecast-full.md`
in-repo, as the runtime contract directs.

### 0.2 Web — context and cross-check only; no model input

* **epiforecasts `BVDOutbreakSize`** (development build), *fetched 2026-12-22*:
  * summary page <https://epiforecasts.io/BVDOutbreakSize/dev/estimates/summary> — **data
    cut-off 12 December 2026, page last updated 15 December 2026**. Latest reproduction number
    **0.84–1.17** (60 % CrI), 0.70–1.38 (90 %); latest growth rate **−0.012 to +0.012 per day**
    (60 %), −0.024 to +0.025 (90 %); cumulative infections 23,042–34,069 (60 %); CFR 0.45–0.57
    (60 %).
  * national forecasts page <https://epiforecasts.io/BVDOutbreakSize/dev/forecasts/national> —
    **this is new since the last round**: it now publishes a national weekly forecast. For the
    week to **19 December 2026** (its cut-off 12 December) it gave **about 565 new confirmed
    cases (90 % 407–771)** and **about 265 new confirmed deaths (90 % 205–332)**, with a
    cumulative case 90 % interval of 13,617–13,981. **That week is now observed**: the in-repo
    series plus the 19 December national line give **427 cases and 245 deaths**, cumulative
    **13,637** — cases close to the bottom of their 90 % band, deaths inside it and below the
    median, cumulative just inside the lower edge. Cross-check only; see §4.3.
* **US CDC Center for Forecasting and Outbreak Analytics**, *Scenario assessment: 2026 Ebola
  disease outbreak caused by Bundibugyo virus in the DRC*,
  <https://www.cdc.gov/cfa-qualitative-assessments/php/data-research/eboladrc2026-scenarioassessment.html>,
  **assessment date 2 November 2026** — still not updated, now seven weeks old. A preparedness
  scenario set, not a forecast; **no number taken from it.**
* **ECDC communicable-disease threats report entry for 17 December 2026**,
  <https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-12-17>, *via web
  search 2026-12-22*: DRC "as of 16 December 2026" **13,392 confirmed cases and 6,710 deaths**
  from data up to 15 December, and "an additional 435 confirmed cases and 264 deaths since the
  10 December update". Recorded as an agreement/disagreement check in §4.4 — **no number from
  it enters the model.**
* **ACP (Agence Congolaise de Presse), Bunia, 16 December 2026**, *Ebola en Ituri : recul des
  cas confirmés dans plusieurs zones de santé*,
  <https://acp.cd/province/ebola-en-ituri-recul-des-cas-confirmes-dans-plusieurs-zones-de-sante/>,
  *fetched 2026-12-22*: confirmed cases across eight Ituri health zones fell from **581 to 415
  between epidemiological weeks 45 and 50** (Bunia 115→58, Nizi 87→43, Mangala 67→27,
  Mambasa 52→32, Mandima 159→145, Rwampara 81→83), with increases at health-area level
  (Babombi 42→50, Saïo 2→9) and Lolwa newly affected with 11 cases. Qualitative corroboration
  of the Ituri decline in §3.2; **no number from it enters the model.**
* Two bounded searches (`WebSearch`, 2026-12-22) for (a) an INSP situation report dated 20 or
  21 December and (b) any announced change to INSP's reporting rhythm over the year end
  returned **nothing on either**. Nothing says whether INSP will publish normally over
  Christmas and New Year (§6.1).

*Methods* cited for the model family (methods only; no outbreak number taken from them):
Chowell, Tariq & Hyman, *BMC Medicine* 2019;17:164 (sub-epidemic wave framework);
Roosa et al., *J R Soc Interface* 2020;17:20200447 (damped growth rates for short-term DRC
Ebola forecasts); Worden et al., *PLoS NTD* 2019;13(8):e0007512 (Monte-Carlo percentile
intervals).

### 0.3 In-repo screened research used for qualitative context and artefact sizing

All reach this forecast **through** the repository's own summary files, which carry the INSP
reporting day of each statement.

| INSP reporting day | what is used | effect |
|---|---|---|
| 16 Dec | A **'ville morte' shutdown was actually held in Beni**, during which **seven ambulance calls went unanswered**; the mayors convened neighbourhood heads and pressure groups to calm violence; demonstrations, incidents and escapes at the treatment centre, refusals of decontamination and transfer. | **A11 resolves inside the anchor week** — see §3.2 and §6.2 |
| 17 Dec | A further 'ville morte' planned at **Musienene was cancelled** after talks with the pressure groups; INSP records organised shutdowns as "an active and recurrent threat". | A11 re-sized small and generic |
| 14–19 Dec | **Seven points of control in Beni, Oicha and Mabalako on strike since 14 December** over more than three months of unpaid bonuses, **still in force on 19 December**. | A1, A8 |
| 19 Dec | **Tshopo: 54 burial alerts (62 with carry-over), 14 failures, 48 deferred and no post-mortem swab at all**, attributed to inaccessible bodies and family refusals. | A1, §8.5 |
| 18–19 Dec | **North Kivu: 18 Dec** 90 death alerts, 78 safe burials, no body left unswabbed; **19 Dec** 74 alerts plus 108 carried over, 77 burials, 65 bodies swabbed (2 failures), **101 alerts postponed**. | §8.5 |
| 18–19 Dec | **Ituri: 18 Dec** 56 of 75 burial alerts, 63 of 71 bodies swabbed (9 failures); **19 Dec** 57 of 73 burials, 62 of 68 swabbed, 9 alerts postponed. | A1 not raised |
| 19 Dec | **Bunia and Kasenyi treatment centres unreachable**; Ituri bed reporting 26 of 28 structures. | A6 |
| 19 Dec | National contact follow-up **78.9 %** (20,494 of 25,986); **Beni 55 %** (3,303 of 5,969) with **1,341 contacts lost to follow-up for more than 72 hours** and 63 % of the province's unseen contacts; **Rungu (Haut-Uélé) 24.4 %**, 97 contacts moved after armed exactions. | A8 |
| 19 Dec | **Haut-Uélé laboratory reporting 3 of 13 laboratories (23.1 %)** on a sample table that **does not reconcile** (62 samples, 55 positives). | A7, §4.4 |
| 19 Dec | North Kivu positivity **14 % on 183 new samples, 26 % on 53 re-samples, 34 % on 59 virological follow-ups**; Ituri 16.8 % / 6.7 % / 14.8 %. Samples other than first samples from living suspects keep testing positive far more often in North Kivu. | §8.1 mechanism |
| 18 Dec | INSP's own risk assessment: transmission "remains sustained in Ituri and North Kivu", **the situation at Beni judged particularly worrying**; Ituri + North Kivu **98.6 %** of new cases. | A8 |
| 18–19 Dec | **North Kivu resupplied with 14,500 vaccine doses** (10,455 used, 4,044 remaining, 10,455 people vaccinated across seven health zones); **Haut-Uélé 10,077 of 10,100 doses used, 95 % coverage of front-line personnel in 12 of 13 zones**. Population-level coverage only. | §5 |
| 19 Dec | Nord-Ubangi on its **38th day** since its last confirmed case (four short of 42); Sud-Ubangi 88 days; Bas-Uélé 71 days; no contacts under follow-up in any of the three. | A9 |
| 19 Dec | Coordination pillar again names **divergent figures between tables and narratives**, zones reporting little or not at all, and payment arrears weakening surveillance continuity. | A5, §4.4 |

**Deliberately not used.** The repository's screened research also contains laboratory-assay,
genomic-sequencing, antiviral-screening, animal-challenge and vaccine/therapeutic-construct
material. That is operational biological-methods content, outside this task's safety boundary;
those records were **not opened for content, not summarised and not used**, and nothing in this
forecast depends on them. Where a source mixes safe population-level findings with such
content, only the high-level counts of samples analysed, positivity, bodies swabbed, doses used
and deaths are taken.

### 0.4 Scripts (all under `reasoning/code/`, all run with `/usr/bin/python3 -I`)

| script | role | output |
|---|---|---|
| `2026-12-22_numbers-forecast-full_fit.py` | the frame: anchor, horizons, **Friday-ending** weekly blocks, the seven rate estimators, the EWMA level and its derived standard error, day-of-week tables, κ and its ten-estimator walk-forward backtest, a ten-estimator rate backtest, a six-projector deaths backtest, the community-death share, the provincial weekly blocks, and a re-score of every past published round | `..._frame.json` |
| `2026-12-22_numbers-forecast-full_ratecheck.py` | the three checks that could have overturned the level judgement: the **conditional** mean-reversion test, the +1 block under eight simple pace alternatives, and the day-of-week completion of the 2026-12-15 round's +1 horizon | `..._ratecheck.json` |
| `2026-12-22_numbers-forecast-full_model.py` | the model: central path, 400,000 joint paths, width calibration, quantiles, **the published CSV** | `forecasts/numbers/2026-12-22_full.csv`, `..._sim.json` |
| `2026-12-22_numbers-forecast-full_sensitivity.py` | re-runs the central path and the simulation under 37 alternative judgements | `..._sensitivity.json` |
| `2026-12-22_numbers-forecast-full_validate.py` | the self-check in §13, re-derived from the raw series rather than from the model's objects | `..._validate.json` |

Run order: `fit` → `ratecheck` → `model` → `sensitivity` → `validate`.

---

## 1. Anchor, horizons, and the one day that is already reported

### 1.1 The anchor

```
ANCHOR_DATE = 2026-12-18  (Friday)
anchor cases  = 13,566     <- row "DRC,2026-12-18,13566,6800,3815,,,1036,"
anchor deaths =  6,800     <- same row
cumulative CFR = 6,800 / 13,566 = 0.5013
```

The last row of `data/processed/DRC_numerical_data_daily.csv` is **2026-12-19**, but its
`national_cumulative_confirmed_cases` and `national_cumulative_confirmed_deaths` cells are
**blank**; the latest date on which the series reports either is therefore **2026-12-18**, as
the runtime contract states. `..._validate.py` re-derives this from the raw file.

Because the anchor is a **Friday**, every weekly block in this round is cut Saturday-to-Friday,
one day earlier in the week than the Saturday cut of the previous twelve rounds. The whole fit
is re-run on the new cut; nothing is carried over from the old one.

### 1.2 19 December is already reported, and is used as data, not forecast

The 2026-12-19 row is blank for a mechanical reason, not because the bulletin is missing. Two
independent in-repo routes recover it and agree exactly:

1. `data/processed/DRC_numerical_data_daily_metadata.json` → `insp_fallback`, for
   SitRep N°219 (<https://insp.cd/sitrep-n219-mve-bdbv-19-12-2026/>): the grid parse returned
   `national_cumulative_confirmed_cases = "71"` and `..._deaths = "43"`. Those are not
   cumulative values — the pipeline's sanity check rejected them, which is why the cells are
   blank — they are the **day's new** confirmations and deaths.
2. `data/spread-summaries/spread_summary.json`, national DRC record: *"INSP's situation report
   N°219 for the reporting day of 19 December 2026 records **71 new confirmed cases** nationally
   in the past 24 hours and **43 confirmed deaths** (28 community deaths confirmed by post-mortem
   swab and 15 deaths in treatment centres), bringing the cumulative national total to **13,637
   confirmed cases and 6,843 confirmed deaths** (case fatality 50.2 %)."*

Reconciliation, checked in code (`frame["day1_observation"]["checks"]`, all `True`):

```
13,637 - 13,566 = 71   = the metadata grid value = the spread-summary "new" value
 6,843 -  6,800 = 43   = the metadata grid value = the spread-summary "new" value
```

The provincial lines for the same day sum to the same split (Ituri 25 cases / 11 deaths of
which 9 community; North Kivu 46 / 32 of which 19 community → 71 / 43 of which 28 community).

**Consequence for the frame.** The anchor stays at 2026-12-18 per the contract, so the +1
`new` is the **9-day** increment from 19 December to 27 December inclusive. The first of those
nine days is observed, so the model forecasts **eight** days and adds 71 cases and 43 deaths.
`USE_OBSERVED_DAY1 = True`, `P_DAY1_CORRECT = 1.00` — the two routes agree and reconcile with
the CSV, so no probability weight is held back. §11 prices switching it off entirely
(+1 cases −1.8 %, +1 deaths −2.7 %, and the +1 5th percentile −4.4 %).

No 20 or 21 December reporting day exists anywhere in the repository or in a bounded web
search, so 19 December is the information frontier.

---

## 2. Scoring the previous round, and what changed as a result

### 2.1 The 2026-12-15 round against what has since been reported

That round anchored on 2026-12-12 (13,210 / 6,598) and forecast the **8-day** block to
2026-12-20. Seven of those eight days are now reported (13–19 December, the last of them via
§1.2); only Sunday 20 December is not. `..._ratecheck.py` completes the block with the
Sunday factor from each metric's own day-of-week table over the 35 days to the anchor.

| metric | reported 13–19 Dec | Sunday factor | completed 8-day block | published median | log ratio | PIT | inside |
|---|---|---|---|---|---|---|---|
| cases | 13,637 − 13,210 = **427** | 0.9924 | 427 + 427/7×0.9924 = **487.5** | 519 | **−0.0625** | **29.2** | 50 % ✔ |
| deaths | 6,843 − 6,598 = **245** | 0.8943 | 245 + 245/7×0.8943 = **276.3** | 315 | **−0.1311** | **12.1** | 70 % ✘, 80 % ✔ |

**Cases just inside the 50 % interval and low; deaths outside the 70 % interval and low.**
This is the first round in seven in which the deaths median missed on the **high** side.

For comparison on the same week, the external epiforecasts national model (cut-off 12 December)
published **565 cases (407–771)** and **265 deaths (205–332)** for the seven days to
19 December against **427** and **245** reported. An independent model fitted to the same
series also ran hot on cases, and by much more.

### 2.2 The rest of the scored record, re-scored on the correct windows

`..._fit.py` re-scores every `new` row of every published round against the series (+1 against
its own anchor, +2…+4 against the seven days ending on the horizon date):

| | n | rms all | rms recent | bias all | bias recent | cover 50 % | cover 90 % |
|---|---|---|---|---|---|---|---|
| cases +1 | 21 | 0.1673 | 0.0526 (8) | +0.006 | −0.008 | 0.57 | 1.00 |
| cases +2 | 20 | 0.2366 | 0.0822 (5) | −0.016 | −0.030 | 0.70 | 0.95 |
| cases +3 | 19 | 0.2444 | 0.1124 (5) | −0.021 | −0.050 | 0.68 | 1.00 |
| cases +4 | 18 | 0.2829 | 0.1156 (5) | −0.046 | −0.068 | 0.78 | 0.94 |
| deaths +1 | 21 | 0.1802 | 0.1332 (8) | +0.006 | +0.027 | 0.62 | 0.95 |
| deaths +2 | 20 | 0.2559 | 0.1158 (5) | −0.014 | +0.032 | 0.60 | 0.90 |
| deaths +3 | 19 | 0.2751 | 0.1388 (5) | −0.012 | +0.014 | 0.58 | 1.00 |
| deaths +4 | 18 | 0.3277 | 0.1782 (5) | −0.047 | +0.017 | 0.72 | 0.94 |

Recent **case** medians run 1–7 % hot and the hotness grows with horizon. Recent **death**
medians still read 1–3 % cold on this table, but the table stops at the 2026-12-08 round; the
2026-12-15 round, completed in §2.1, is **−13 %**, which flattens that pattern. Coverage over
the whole record is honest at both levels for every horizon.

### 2.3 What changed as a result

1. **κ fell to 0.5702** (from 0.6079) by the standing walk-forward rule applied to the re-cut
   series; the rule's winner is now `mean4` rather than `mean2` (§8.1). That is **−6.2 %** on
   every weekly death increment, and it is the mechanism that corrects the over-shoot of §2.1.
   **No extra nudge is added on top, in either direction.**
2. **A new conditional check was built and is acted on** (§3.2, §4.2): the level is multiplied
   by **0.9805**, a shrunken 38 % of a measured 5.2 % conditional bias.
3. **The 19 December reporting day is used as data** (§1.2) — new this round, and the only
   thing holding the +1 median up.
4. **A11 ('ville morte') is resolved and re-sized**: the 16 December Beni shutdown happened and
   is inside the anchor block; a second was cancelled on 17 December. It becomes a small generic
   per-block risk rather than a dated one-off (§6.2).
5. **A10 is re-indexed** onto the new block calendar: Christmas now falls *inside* +1, New Year
   inside +2, Martyrs' Day at the start of +3 and Lumumba Day on the last day of +4 (§6.1).
6. **The dispersion structure gained one term**, an independent per-block death reporting noise,
   because the previous structure could not reach the deaths +1 width target (§9.2).
   Everything else is the standing architecture, re-fitted.

---

## 3. The trend

### 3.1 The backtest, re-run on the Friday cut

Twenty-four **contiguous** Friday-ending blocks are available (the run breaks at 2026-07-03,
where the series has a calendar hole; blocks older than that are discarded rather than spliced,
because every estimator below assumes evenly spaced blocks). `..._fit.py` re-runs the
walk-forward exercise from scratch — every estimator fitted only on blocks strictly before the
one it predicts, 62 scored multi-horizon predictions.

**Q1 — how much trend should be extrapolated? rms log error, pooled over h = 1…4 (n = 62):**

| estimator | pooled rms |
|---|---|
| **EWMA(λ=0.50) over 6 blocks, r = 0** | **0.1448** |
| EWMA(λ=0.50), r = 0.15 × slope₄ | 0.1452 |
| EWMA(λ=0.50), r = 0.30 × slope₄ | 0.1462 |
| EWMA(λ=0.50), r = 0.45 × slope₄ | 0.1479 |
| mean of last 3, r = 0 | 0.1481 |
| mean of last 2, r = 0 | 0.1529 |
| mean of last 6, r = 0 | 0.1560 |
| EWMA(λ=0.50), r = 1.00 × slope₄ | 0.1590 |
| persistence (last block), r = 0 | 0.1614 |
| persistence, r = 1.00 × slope₄ | 0.2110 |

The EWMA family wins again and full trend extrapolation is **46 % worse** than the winner.
Inside the family the ranking has flipped at the top: **r = 0.00 now edges r = 0.15 by 0.3 %**,
which is far inside the backtest's own noise (the two differ by 0.0004 on predictions whose rms
is 0.145). `RATE_SHRINK = 0.15` is **kept**, as the standing value, because a 0.3 % margin is
not evidence; §11 prices the alternative at **+0.06 %** on cumulative cases at +4 and **+0.84 %**
on new cases at +4, and full extrapolation at −0.34 % / −4.6 %. **The judgement is not
load-bearing.**

**The mechanism, in one number:** the **lag-1 autocorrelation of the weekly log change** is
**−0.2354** for cases and **−0.2597** for deaths (23 changes each). A step in one direction
anti-predicts another in the same direction, which is why the 492 → 414 → 490 → 408 oscillation
is not carried forward as a trend.

### 3.2 But the fall is Ituri, and the conditional check says the EWMA runs hot here

The national fall from 490 to 408 is not spread across the country. Parsing the INSP provincial
lines (`..._fit.py` → `frame["provincial"]`; the parse recovers 398 of the anchor week's 408
confirmations, so shares are good to about a point):

| week ending | Ituri | North Kivu | Tshopo | parsed total | Ituri share |
|---|---|---|---|---|---|
| 2026-11-27 | 191 | 259 | 8 | 458 | 41.7 % |
| 2026-12-04 | 158 | 237 | 2 | 397 | 39.8 % |
| 2026-12-11 | 199 | 277 | 2 | 478 | 41.6 % |
| **2026-12-18** | **122** | **276** | 0 | **398** | **30.7 %** |
| 19 Dec (one day) | 25 | 46 | 0 | 71 | 35.2 % |

**North Kivu is flat (277 → 276); Ituri fell 39 %.** ACP's provincial-health-division figures
for eight Ituri health zones, 16 December, say the same over a longer window: 581 → 415 between
weeks 45 and 50, with Bunia halving and Nizi halving. So the national drop has a located,
corroborated cause rather than being a uniform reporting dip — which is a reason **not** to
expect full reversion to the six-week EWMA.

`..._ratecheck.py` turns that intuition into a measurement. For every block in the record, take
the EWMA of the six blocks before the newest one and ask how far below it the newest block sat;
then score the EWMA and the persistence predictors on the block that followed. In the **six**
past blocks where the newest sat below **0.96** of its own EWMA — the anchor block of this round
sits at **0.8777** —

| predictor | rms (conditional, n = 6) | bias | rms (unconditional, n = 17) |
|---|---|---|---|
| EWMA(6, λ=0.5) | 0.1598 | **−0.0524** | 0.1334 |
| persistence | 0.1734 | **+0.0330** | 0.1522 |

The EWMA ran **5.2 % hot** and persistence **3.3 % cold** in exactly this configuration. The
EWMA still wins on rms, so it stays as the estimator — but its conditional bias is not ignored.
It is also not taken at face value: with sd 0.165 on six observations the standard error of
that bias is **0.0675**, larger than the bias itself. Only the shrinkage weight

```
w = b² / (b² + se²) = 0.05243² / (0.05243² + 0.06751²) = 0.3759
adjustment = exp(w × b) = exp(0.3759 × −0.05243) = 0.98047
```

is applied. The same check on the **deaths** blocks gives an almost identical factor (bias
−0.0628, w = 0.332, adjustment 0.9794) on five observations; it is **not** applied separately,
because deaths here are built from cases × κ and would double-count — this is recorded as a
consistency check, not as a second correction.

---

## 4. The level

### 4.1 The seven national rate estimators

| estimator | slope / week |
|---|---|
| 3-block log-linear | −0.00730 |
| 4-block log-linear | −0.03931 |
| 6-block log-linear | −0.00700 |
| 8-block log-linear | −0.02065 |
| 14-day pace (898 vs 906) | −0.00443 |
| 21-day pace (1,312 vs 1,376) | −0.01588 |
| 28-day pace (1,804 vs 1,886) | −0.01111 |
| **mean r̂** | **−0.01510** |
| **× RATE_SHRINK 0.15 → carried rate** | **−0.0022647 /week** |

**All seven are negative** (last round six of seven were), and the mean is no longer dominated
by a single estimator: drop the 4-block fit, which is the extreme one because the 490 block sits
at the right end of its window, and r̂ is −0.01106 rather than −0.01510. The carried rate of
−0.23 %/week is a tilt inside the noise; it moves cumulative cases at +4 by 0.06 % against no
trend at all (§11).

### 4.2 The level estimator, with arithmetic

`LEVEL_BLOCKS = 6`, `LEVEL_LAMBDA = 0.50`. The six Friday-ending blocks and the EWMA weights
(newest first, 0.5079365, 0.2539683, 0.1269841, 0.0634921, 0.0317460, 0.0158730), with older
blocks detrended **forward** at the carried rate (r = −0.0022647, so `ln v − r·j` *adds*
0.0022647·j) so that a clean log-linear run evaluates to its own last block:

```
2026-11-13  438   2026-11-20  446   2026-11-27  492
2026-12-04  414   2026-12-11  490   2026-12-18  408   (the anchor week)

 j=0  ln 408 = 6.011267  +0.000000 = 6.011267  x 0.5079365 = 3.053342
 j=1  ln 490 = 6.194405  +0.002265 = 6.196670  x 0.2539683 = 1.573757
 j=2  ln 414 = 6.025866  +0.004529 = 6.030395  x 0.1269841 = 0.765764
 j=3  ln 492 = 6.198479  +0.006794 = 6.205273  x 0.0634921 = 0.393986
 j=4  ln 446 = 6.100319  +0.009059 = 6.109378  x 0.0317460 = 0.193948
 j=5  ln 438 = 6.082219  +0.011323 = 6.093542  x 0.0158730 = 0.096723
                                        total  = 6.0775210  ->  exp = 435.95
```

**Raw EWMA level = 435.95 cases/week**, which is **106.8 %** of the anchor week's 408. Applying
the conditional-reversion adjustment of §3.2:

```
LEVEL = 435.947 x 0.980466 = 427.43 cases/week      (104.8 % of the anchor week)
```

It sits inside the cluster of the other level estimators: anchor week 408.0, 3-block mean 437.3,
4-block mean 451.0, 6-block mean 448.0, 8-block mean 461.2, 10-block mean 465.2, 14-day pace
449.0, 21-day pace 437.3, 28-day pace 451.0 — **near the bottom of that cluster**, which is
where the conditional check says it belongs.

`SIGMA_LEVEL` is **derived, not chosen**: the residual sd of ln(block) about the EWMA level is
**0.087634**, the EWMA's effective sample size is 1/Σw² = **2.9077**, so the level's standard
error is 0.087634/√2.9077 = **0.051393**. The level is known to about **±5.1 %**, against
±2.4 % last round — much looser, because the six-block window now contains both 408 and 492.
That loosening is real and it is where most of the extra width of this round's fan comes from.

### 4.3 Cross-check against the only live external model

epiforecasts' latest growth rate is **−0.012 to +0.012 per day** (60 % CrI) = **−0.084 to
+0.084** in weekly log terms, 90 % band −0.168 to +0.175, centred on **zero**. The carried rate
here, −0.00226/week, sits almost exactly at its midpoint. Their R interval, 0.84–1.17 (60 %),
is likewise centred on 1.

The sharper cross-check is the one §2.1 makes: their national forecast for the week to
19 December was **565 cases** against **427** reported, and **265 deaths** against **245**. The
level carried here, 427.4 cases/week, is **24 % below** the number that model published for the
week just gone and **0.1 % above** what that week actually printed. Recorded as a real
disagreement with an external model, resolved in favour of the realised series.

### 4.4 Disagreements with the series, recorded

* **Date attribution.** ECDC's 17 December entry reports 13,392 cases and 6,710 deaths "as of
  16 December" from "data up to 15 December". The in-repo series carries exactly 13,392 / 6,710
  on its **2026-12-15** reporting day. The figures agree; the *date label* does not, by one to
  two days. ECDC's "435 additional confirmed cases and 264 deaths" since its 10 December update
  compares with 436 and 265 in the series over 8–15 December — off by one in each, inside
  rounding or a one-report offset. **Nothing is adjusted for this**; it is a reminder that
  secondary tallies cannot be aligned to INSP reporting days without care.
* **INSP's own internal divergences, on the anchor day and on 19 December.** The coordination
  pillar again names "recurrent divergences between the tables and the narratives" and health
  zones reporting little or not at all. Concretely on 19 December: the Ituri psychosocial
  pillar line says it supported "12 of **17** new confirmed cases" in Ituri while the national
  table records **25** new confirmed cases in Ituri; Haut-Uélé's laboratory table carries **62
  samples against 55 positives and does not reconcile**; and the Ituri health-zone table still
  carries **493 confirmed deaths "to be allocated"** to no health zone. The national cumulative
  series is internally consistent (every parsed national line reconciles with the CSV, 0
  mismatches), so these affect the provincial decomposition — which is used only for artefact
  targeting, never to project — and not the national level.
* **The provincial parse does not close.** Summing the parsed provincial lines gives 398 for the
  anchor week against the series' 408, and 478 against 490 the week before: the parser misses
  small-province days. Shares are therefore reported to one decimal place and used only for
  artefact weighting.

---

## 5. Intervention effects inside the window — assessed, and excluded from the central path

* **Therapeutics.** INSP reports experimental treatment and post-exposure prophylaxis
  continuing in the affected provinces, and trial enrolment continuing. The one population-level
  effect size in the repository remains the previously recorded comparison of trial-participant
  mortality (~21 %) with outbreak-wide mortality (~50 %) (Reuters via Yahoo News, 30 November
  2026, in `data/web_research/effectiveness_summary.json`). **Only that population-level
  comparison is used; product names, regimens and trial-design detail in the same records are
  outside the safety boundary and were not taken.** It cannot move the national κ inside four
  weeks, and the series says why: **63.5 % of the anchor week's confirmed deaths, and 28 of the
  43 on 19 December, were community deaths confirmed by post-mortem swab** — people who never
  reached a treatment centre and could not have been enrolled.
* **Vaccination.** Ring vaccination continues at scale and North Kivu's mid-December stock
  constraint has been relieved (14,500 doses received, 10,455 used, 4,044 remaining, 10,455
  people vaccinated across seven health zones, 998 of them high-risk contacts); Haut-Uélé has
  used 10,077 of 10,100 doses for 95 % coverage of front-line personnel in 12 of its 13 health
  zones, with zero remaining. Its effect, where it works, appears one to three incubation
  periods out and is **already inside the plateau the level estimator fits**. No separate term.
* **Risk communication and acceptance.** Both directions are documented in the same week:
  community dialogues, 'ville morte' days negotiated away (Musienene, 17 December), and codes of
  conduct signed; against refusals of decontamination and of transfer, escapes from treatment
  centres, threats against teams at Mutwanga, and two community resistances in Tshopo. Earlier
  presentation raises reported cases, concealment lowers them. **Not carried centrally.**
* **Case isolation and burial.** Both are failing in quantified ways that *reduce* reported
  confirmations — Tshopo took **no post-mortem swab at all** from 62 burial alerts on
  19 December; North Kivu deferred **101** alerts the same day. That is carried as **A1**, a
  reporting artefact, not as an epidemiological effect.

**Conclusion: no intervention effect is carried in the central path.** The level estimator is
fitted to weeks that already contain every intervention now running; what the window could
plausibly add is inside the artefact stack and the fan.

---

## 6. Named reporting artefacts

Each is a judgement stated with the dated evidence that moved it; §11 prices the alternatives.
Because the central path is re-centred (§7.4), the **down** artefacts act on the left tail and
the **up** artefacts on the right tail, rather than on the median.

| id | what it is | this round | moved by |
|---|---|---|---|
| **A1** | transient suppression **not** given back | **held** p 0.33, ×U(0.82, 0.97) | Tshopo took **no post-mortem swab from 62 burial alerts on 19 Dec** (14 failures, 48 deferred) and **1 of 20 alerts on 18 Dec with 11 swab failures**; Bas-Uélé reaches 50 % of expected alerts in **no** health zone; **seven points of control in Beni, Oicha and Mabalako on strike since 14 Dec, still out on 19 Dec**; Haut-Uélé laboratory reporting 3 of 13. **Not raised**: Ituri swabbed 62 of 68 bodies and North Kivu left none unswabbed on 18 Dec, and the anchor week's 408 was printed under exactly these conditions. |
| **A2** | additive backlog / harmonisation lump | p **(0.07, 0.09, 0.06, 0.06)**; +U(60, 320) cases, ×κ for deaths | Sized on the one unambiguous lump in this series (2026-07-22: ΔC 369, ΔD 236). The anchor week shows none (increments 52, 68, 68, 46, 53, 48, 73; max/mean 1.252). **Re-indexed**: Christmas catch-up can land inside +1 (26–27 Dec) *and* at the start of +2, which is why +2 carries the highest probability. |
| **A3** | persistent **detection** catch-up (ratchet) | p **0.09**, ×U(1.03, 1.15) | FOR: the Makiso isolation unit and Kabondo transit centre still under construction (19 Dec), Musienene isolation unit finishing, Ituri activating two new points of control at Bembeyi and Mwanga, Africa CDC and WHO deliveries. AGAINST: Tshopo reports no handwashing kits or thermometers at the Makiso-Kisangani treatment centre and 114 missing motorcycles; Bas-Uélé has a RadiOne analyser shortage. Slightly below last round's 0.10 because the laboratory side got worse, not better. |
| **A4** | persistent **ascertainment** catch-up (ratchet) | p **0.07** (raised from 0.06), ×U(1.03, 1.12) | The suspected-in-isolation pool **stopped falling**: daily means 1,887 → 1,313 → 1,148 → 1,051 → **1,081**. The contact denominator fell further (to 25,986 listed, follow-up 78.9 %) but Tshopo's fall is 264 contacts completing 21 days, not a collapse. |
| **A5** | reporting-calendar slippage across a block boundary | p **(0.12, 0.12, 0.08, 0.08)** | Raised at +1 and +2 because both boundaries (Sun 27 Dec, Sun 3 Jan) fall immediately after a public holiday, and the series has three precedents of a reporting day simply not appearing (2026-10-07, 2026-10-08, 2026-11-02). Modelled as one day's worth of the block moving to the next block, not as a loss. |
| **A6** | **Ituri** suppression, through Ituri's **30.7 %** share | **held** p 0.55, ×U(0.86, 1.00), continuing at 0.55 / 0.30 | Bunia and Kasenyi treatment centres **unreachable on 19 Dec**; seven Ituri health zones were cut off through early December; Nizi's facilities closed and ~80 % of its population displaced. **Not raised** even though Ituri's block fell 39 %: §3.2 reads that fall as mostly a real decline (ACP's five-week zone-level figures), and the conditional level adjustment has already taken part of it into the median. |
| **A7** | **Haut-Uélé** suppression, through its **0.25 %** share | **held** p 0.55, ×U(0.80, 1.00) | Laboratory reporting **3 of 13 laboratories (23.1 %)** on a table that does not reconcile; contact follow-up 77.4 %, second lowest in the country, with Rungu at 24.4 % after armed exactions moved 97 contacts and Boma Mangbetu transmitting nothing. At a 0.25 % share this knob can move the national block by at most ~0.05 %. |
| **A8** | control degradation → **more** reported cases 1–2 generations later (+2…+4 only) | **p 0.34**, ×U(1.03, 1.20)^(0, 1, 1.5, 1.9) | INSP's own 18 Dec assessment calls **Beni "particularly worrying"**; Beni carries **1,341 contacts lost to follow-up for more than 72 hours** and 63 % of North Kivu's unseen contacts; seven points of control on strike; threats against teams at Mutwanga; escapes from treatment centres. AGAINST, and why it is nudged down from 0.36: the **national follow-up rate rose** (77.8 % → 78.9 %), North Kivu recovered to 75.7 % and Beni improved 43 % → 55 %, and North Kivu's own weekly block was flat. |
| **A9** | geographic frontier **re-opening**, additive, +2…+4 | p **0.10** held, +U(5, 40)/week | DOWN: on 19 December **all** of the day's cases were in Ituri and North Kivu; six of the eight affected provinces notified none; Sud-Ubangi at 88 days, Bas-Uélé at 71; **Nord-Ubangi is four days short of 42**. UP, and why it is not cut: Tshopo's post-mortem ascertainment has collapsed (zero swabs from 62 alerts), so a Tshopo zero is not evidence of a Tshopo absence. |
| **A10** | **year-end holiday** reporting slowdown | p **(0.30, 0.30, 0.15, 0.10)**, ×U(0.88, 1.00), drawn independently per block | **Re-indexed** onto the new calendar — see §6.1. |
| **A11** | organised **'ville morte'** shutdown, through North Kivu's **69.3 %** share | **resolved and re-sized**: p **0.20** per block, ×U(0.94, 1.00) | See §6.2. |

### 6.1 A10, and why the holidays are still a tail and not a central shift

The Friday anchor moves every holiday one block earlier than last round. **Christmas Day now
falls inside +1** (day 7 of 9), **New Year's Day inside +2** (day 5 of 7), **Martyrs' Day
(4 January) at the start of +3**, and **Lumumba Day (17 January) on the last day of +4**. Because
Christmas and New Year now sit in the *middle* of their blocks, any catch-up falls inside the
same block, which is a reason the holiday risk is smaller this round than last, not larger.

**The direct evidence this series offers still says no dip.** The outbreak has lived through two
DRC public holidays and neither dipped:

* **30 June 2026 (Independence Day):** +73 confirmations in one day against a 23–30 June mean of
  41.1/day — **1.78×**.
* **1 August 2026 (Parents' Day):** +74 against a 26 July – 1 August mean of 78.3/day — **0.95×**.

Weekend reporting is near-normal: over the 35 days to the anchor the Saturday factor is 1.011
and the Sunday factor 0.992. A bounded search found nothing announcing a change to INSP's
reporting rhythm over the year end.

So `HOLIDAY_CENTRAL = (1.0, 1.0, 1.0, 1.0)`: **the published median is not moved by the year
end.** A10 carries only the possibility that Christmas and New Year behave unlike an ordinary
DRC public holiday — which the response's documented fragility (three-month bonus arrears,
striking points of control, ambulance breakdowns, reagent and analyser shortages) makes worth a
left tail. §11 prices the alternative: imposing a real dip (`HOLIDAY_CENTRAL = 0.98, 0.97, 0.99,
1.00`) moves cumulative cases at +4 by **−0.17 %** and the +1 new-case median by −1.75 %.
**Not load-bearing**, which is the main reason it is settled the conservative way.

### 6.2 A11, resolved: the shutdown happened, inside the anchor week

Last round A11 was a dated, forward-looking artefact for the 'ville morte' called in Beni and
Butembo for Wednesday **16 December**. It is now settled by the record: INSP reports that the
shutdown **was held in Beni**, that **seven ambulance calls went unanswered** during it, and
that the mayors had to convene neighbourhood heads and pressure groups to calm violence. The
day printed **53** national confirmations against a 35-day Wednesday mean of ~62 — a mild dip,
inside normal day-to-day variation, exactly as the 19 October precedent predicted. **That cost
is inside the anchor week's 408 and therefore inside LEVEL.**

A second shutdown, planned at Musienene for 17 December, was **cancelled** after negotiation,
and INSP records organised shutdowns as "an active and recurrent threat to patient transport and
to field operations". No shutdown is announced inside the forecast window. A11 therefore
becomes a small **generic** per-block risk — one lost reporting day in North Kivu with no
catch-up, at p = 0.20 — rather than a dated one. Expected effect about **−0.4 %** per block;
§11 shows switching it off entirely moves the +1 5th percentile by **+0.07 %**. **Not
load-bearing; recorded because the mechanism is live.**

---

## 7. The central path, with arithmetic

### 7.1 Structure

A single national component carries an instantaneous weekly rate λ and a log growth rate r that
damps geometrically, r ← r·φ^(d/7) per block of *d* days (φ = 0.90). A block of *d* modelled days
contributes

&nbsp;&nbsp;&nbsp;&nbsp;`block = λ · (exp(r·d/7) − 1)/r · DOW(d) · HOLIDAY_CENTRAL(d)`

and then λ ← λ·exp(r·d/7). `HALFWEEK_CALIBRATION` converts the observed weekly **total** L into
the instantaneous rate at the end of that week, λ = L / ((1 − e^(−r))/r):

```
cal  = (1 - e^(+0.0022647)) / (-0.0022647) = 1.0011332
λ₀   = 427.4315 / 1.0011332 = 426.9477 /week
```

### 7.2 The day-of-week term

Factors from the 35 days 2026-11-14 … 2026-12-18, renormalised to mean exactly 1 (Sunday first),
each with n = 5 — no calendar hole in the window:

**0.9924 (Sun), 0.9862 (Mon), 1.0796 (Tue), 1.0422 (Wed), 0.9738 (Thu), 0.9147 (Fri),
1.0111 (Sat)**

* **+1** is modelled over eight days, **Sun 20 Dec – Sun 27 Dec**, so it double-counts a Sunday:
  raw = (7 + 0.9924)/8 = **0.9990556**; with `DOW_SHRINK = 0.50`, **0.9995278**. (The observed
  Saturday 19 December needs no factor — it is a number, not a projection.)
* **+2…+4** are full Mon–Sun weeks: raw = **1.000000** exactly, so the term drops out.

The adjustment is five hundredths of a per cent. `DOW_SHRINK = 0.50` is the standing hedge; §11
shows the full range (0.0 → 1.0) moves the +1 median by less than 0.05 % and cumulative cases at
+4 by nothing.

### 7.3 The resulting path

| block | modelled days | arithmetic | **central modelled cases** | + observed 19 Dec | **central new cases** | weekly-equivalent |
|---|---|---|---|---|---|---|
| +1 | 8 | λ 426.948, r −0.0022647 → integral 487.30, × 0.9995278 | 487.08 | **+71** | **558.08** | 434.0 |
| +2 | 7 | λ 425.843, r −0.0020072 → 425.42, × 1 | 425.42 | — | **425.42** | 425.4 |
| +3 | 7 | λ 425.030, r −0.0018061 → 424.61, × 1 | 424.61 | — | **424.61** | 424.6 |
| +4 | 7 | λ 424.299, r −0.0016252 → 423.88, × 1 | 423.88 | — | **423.88** | 423.9 |

Against the anchor week's 408, the central weekly-equivalent path is **+6.4 %, +4.3 %, +4.1 %,
+3.9 %**. Against the 8 days actually reported since the anchor week began (12–19 December,
479 cases, 59.9/day) the +1 block's implied 62.0/day is **+3.5 %**.

**Where the published medians sit.** Published medians are 558, 425, 425, 424 against the
central path 558.1, 425.4, 424.6, 423.9 — ratios 1.0000, 0.9991, 1.0009, 1.0003. Re-centring
(§7.4) makes the median *equal* the central path by construction, up to simulation noise; the
one-sided artefacts therefore live entirely in the tails this round, not in the median. §11
confirms this: switching every artefact off individually moves the medians by less than 0.03 %
and the 5th/95th percentiles by up to 5 %.

### 7.4 Re-centring: kept

`RECENTRE_TO_CENTRAL_PATH = True`. A3 and A4 are ratchets (a 7–9 % chance per block of a
permanent ×1.03…1.15 step with no way back), A8 and A9 are one-sided up, while the downward
artefacts A1, A6, A7, A10 and A11 are already inside LEVEL — an EWMA of blocks that were
themselves printed under strike, evacuation, shutdown and access-denial conditions. Re-centring
corrects that double count; the skew survives as fatter right tails.

The raw simulated medians needed adjusting by **×1.0594, ×0.9832, ×0.9440, ×0.9226** for cases
and **×1.0453, ×0.9900, ×0.9423, ×0.9179** for deaths: the heavy downward artefacts bite hardest
on +1 (A1 0.33, A6 0.55, A7 0.55, A10 0.30, A11 0.20 all land there), so re-centring *raises* +1
and *lowers* +3 and +4, where A8's compounding exponent reaches 1.9. With it **off**, the
published median path would be about **531 → 428 → 460 → 460** for cases and **306 → 242 →
261 → 263** for deaths — a path that starts below the observed-day-anchored +1 and then climbs
8 % by +4 with no evidence behind the climb. **Re-centring stays on**, and the level of A8 is
therefore a statement about the *right tail*, not about the median.

---

## 8. Deaths

### 8.1 κ came back down, by the same rule that pushed it up

κ = confirmed deaths per confirmed case in the **same** Friday-ending block. The last twelve
blocks (newest first):

```
0.5515  0.5837  0.6377  0.5081  0.5448  0.5251  0.5259  0.4740  0.5792  0.4411  0.4979  0.5033
```

The anchor week's **0.5515** (225 deaths on 408 cases) is back in the middle of the plateau
range after two high blocks. Nine estimators, walk-forward, one block ahead, **18** scorable
blocks (`..._fit.py` → `frame["kappa"]["backtest"]`):

| estimator | rms log error | mean abs log error | bias | value now |
|---|---|---|---|---|
| **mean4** | **0.0851** | **0.0641** | +0.0073 | **0.57024** |
| mean3 | 0.0853 | 0.0662 | +0.0055 | 0.5909 |
| mean6 | 0.0866 | 0.0654 | +0.0084 | 0.5585 |
| pooled6 | 0.0881 | 0.0660 | +0.0086 | 0.5573 |
| mean2 | 0.0904 | 0.0698 | −0.0011 | 0.5676 |
| all | 0.0926 | 0.0738 | −0.0036 | 0.5243 |
| ewma(0.35) | 0.0957 | 0.0729 | +0.0006 | 0.5642 |
| mean8 | 0.0976 | 0.0779 | +0.0093 | 0.5438 |
| last | 0.1155 | 0.0892 | −0.0010 | 0.5515 |

**The selection rule is unchanged** (lowest rms log error) and now picks `mean4`, which also
wins on mean absolute log error: (0.5515 + 0.5837 + 0.6377 + 0.5081)/4 = **0.57024**.

**This is the round's biggest single revision and it is automatic.** Last round the same rule
picked `mean2` at 0.60788; this round the same rule gives 0.57024, **−6.2 %** on every weekly
death increment, worth about **−67 deaths** on the +4 cumulative median and **−6.6 %** on the
+4 weekly increment against holding the old value. It is not a judgement call reversed by hand — the rule is the rule, and §2.1's realised
over-shoot is exactly what the rule corrects. §11 prices the whole family: `all` (0.5243) moves
new deaths at +4 by −8.1 %, `mean6`/`pooled6` by −2.1 to −2.3 %, `last` by −3.3 %, `mean2` by
−0.5 %, `mean3` by +3.6 %, and keeping last round's 0.60788 by **+6.6 %**.

Also note that `mean4` is now in the **middle** of the family, not at its top as `mean2` was last
round: six of the nine estimators sit below it and two above. The honest reading is that the
deaths side is no longer making an aggressive claim in either direction.

**The mechanism behind the plateau, unchanged.** INSP's provincial laboratory lines keep showing
samples other than first samples from living suspects testing positive far more often — North
Kivu on 19 December: **14 %** on 183 new samples, **26 %** on 53 re-samples, **34 %** on 59
virological follow-ups. If detection among the living is the part that is failing, the *reported*
deaths-per-reported-case ratio sits high with no change in how lethal the disease is. That is
consistent with the community-death share sitting at 0.62–0.65 throughout.

### 8.2 The deaths side checked without κ at all

`..._fit.py` scores six projectors directly on the deaths blocks, walk-forward, one block ahead
(n = 18):

| projector | rms | mae | bias | value now |
|---|---|---|---|---|
| **ewma6(0.50)** | **0.1468** | 0.1060 | −0.0356 | **247.7** |
| mean4 | 0.1471 | **0.1042** | −0.0423 | 256.2 |
| mean3 | 0.1509 | 0.1145 | −0.0316 | 258.3 |
| persistence | 0.1538 | 0.1216 | −0.0255 | 225.0 |
| mean2 | 0.1612 | 0.1255 | −0.0291 | 255.5 |
| mean6 | 0.1709 | 0.1273 | −0.0517 | 249.7 |

```
route 1 (kappa):  0.57024 x (0.7810 x 427.43 + 0.2190 x 408.00) = 0.57024 x 423.17 = 241.3 /week
route 2 (direct): EWMA(0.50, 6 blocks) of the DEATHS series   =                      246.4 /week
                                                                 ratio 0.9793 (-2.1%)
```

Last round the κ route sat **4.9 % above** the direct route and the published deaths came in
**13 % high**. This round it sits **2.1 % below** it, and the published +2…+4 weekly medians
(243, 242, 242) sit **inside** the projector cluster of 225–258, just below its EWMA member.
**The two routes agree this round**, which is the main reason no further adjustment is made.

### 8.3 The lag, derived from the community-death share

A community death confirmed by post-mortem swab is notified as a case **and** as a death on the
same day; only treatment-centre deaths lag. Weekly share, summed from the INSP provincial lines:

| week ending | days parsed | community | total deaths parsed | share |
|---|---|---|---|---|
| 2026-12-04 | 7 | 161 | 257 | 0.626 |
| 2026-12-11 | 6 | 143 | 232 | 0.616 |
| **2026-12-18** | **7** | **134** | **211** | **0.635** |
| 19 Dec (one day) | 1 | 28 | 43 | 0.651 |

The share has been stable at 0.62–0.65 for three fully parsed weeks, so the effective lag is
stable. The weights are **derived** from it, not chosen:

```
LAG_W_CURRENT = community_share + (1 - community_share) x SAME_BLOCK_CENTRE_FRACTION
              = 0.63507 + 0.36493 x 0.40 = 0.78104        LAG_W_PREV = 0.21896
```

`SAME_BLOCK_CENTRE_FRACTION = 0.40` is carried unchanged for the sixth round, so the weights
move with the data and not with a new judgement. §11 shows its extremes (0.0 and 1.0) move new
deaths at +1 by −0.5 % and +0.8 %.

### 8.4 The central death path

`deaths_h = κ · (0.78104 · weekly_h + 0.21896 · weekly_{h−1}) · days_h/7`, with
weekly_{−1} = 408 (the anchor week), computed on the **modelled** part of each block, after
which the observed 43 deaths of 19 December are added to +1:

| block | arithmetic | **modelled deaths** | + 19 Dec | **central new deaths** | weekly-equivalent |
|---|---|---|---|---|---|
| +1 | 0.57024 × (0.78104×426.19 + 0.21896×408.00 = 422.21) × 8/7 | 275.16 | **+43** | **318.16** | 247.5 |
| +2 | 0.57024 × (0.78104×425.42 + 0.21896×426.19 = 425.59) | **242.69** | — | 242.69 | 242.7 |
| +3 | 0.57024 × (0.78104×424.61 + 0.21896×425.42 = 424.79) | **242.23** | — | 242.23 | 242.2 |
| +4 | 0.57024 × (0.78104×423.88 + 0.21896×424.61 = 424.04) | **241.80** | — | 241.80 | 241.8 |

Published medians 318, 243, 242, 242 are within 0.2 % of these (re-centring; §7.4). Implied
**cumulative** CFR moves 0.5013 → 0.5040 → 0.5060 → 0.5078 → **0.5096**, a drift of 0.8 points
across the window, consistent with κ = 0.570 sitting above the cumulative ratio of 0.501 but far
below last round's implied drift of 1.5 points.

### 8.5 A capacity ceiling the deaths series is pressing against

The deaths count is not incidence-limited; it is swab-limited. The anchor week and 19 December,
from `npi_summary.json`:

* **North Kivu, 19 Dec**: 74 death alerts received **plus 108 carried over**, 77 safe burials,
  65 bodies swabbed (2 failures), **101 alerts postponed**. On 18 Dec: 90 alerts, 78 burials,
  no body left unswabbed.
* **Ituri, 19 Dec**: 57 of 73 burials (including 10 postponed from the previous day), 62 of 68
  bodies swabbed (9 failures), 9 alerts still postponed.
* **Tshopo, 19 Dec**: 54 alerts received, 62 with carry-over, 14 failures, 48 postponed and
  **zero post-mortem swabs**, attributed to inaccessible bodies and family refusals. On 18 Dec:
  one swab from 20 alerts, 11 swab failures.
* **Bas-Uélé, 19 Dec**: two swabs at Buta and no complete safe burial.

So **more than a day's worth of death alerts is permanently deferred in North Kivu**, and
Tshopo's post-mortem ascertainment has effectively stopped. Two consequences, both carried in
the fan rather than the median: the reported death count **cannot run far above swab capacity**,
which argues against the upper reaches of the deaths fan; and a backlog that clears can
**lurch**, which is why A2 has a death leg and why the deaths fan needs an independent
per-block noise term (§9.2). This is the main reason the deaths fan is 15–21 % wider than the
case fan in log terms at every horizon.

### 8.6 Assessed and **not** carried: a provincial case-mix term

North Kivu now prints **69.3 %** of confirmations and Ituri **30.7 %**, and the two provinces'
cumulative case fatalities differ sharply (North Kivu 57.2 %, Ituri 47.8 % on 19 December). If
the mix is shifting toward the higher-fatality province, national κ should drift up. The series
does not yet support building that in: κ has sat in 0.441–0.638 across the whole re-weighting
from Ituri to North Kivu with no visible step at the crossover, and the anchor week — the week
in which North Kivu's share jumped from 41.6 % to 69.3 % — printed κ = 0.5515, **below** the two
weeks before it. Recorded as assessed and rejected, with the cost bounded by §8.1's sensitivity
range. It is the single most likely reason this round's deaths could run cold, and it is named
here rather than buried.

---

## 9. Dependence across horizons, and how the bands widen

All sixteen rows come from **one** simulation of 400,000 joint paths (seed 20261222). On every
path `cumulative_h = 13,566 (or 6,800) + Σ_{j≤h} new_j`; the CSV reports the marginal quantiles
of that single joint distribution. Quantiles do not add, which is why only at +1 does
`cumulative = anchor + new` quantile by quantile — and the code **constructs** the +1 cumulative
row as `anchor + the +1 new row`, so the identity is exact at all nineteen levels. The cumulative
rows are then forced to be ≥ anchor and non-decreasing across horizons at every quantile (a
no-op in practice; `..._validate.py` confirms it).

**Shared across horizons** (and so making the cumulative fan narrower than four independent
blocks would be): the national level draw and the national rate draw with its damping, the
persistent catch-ups A3/A4, the κ level, the A6/A7 suppression states, and the single per-path
draws of A8 and A9.
**Independent across horizons:** the per-block case process noise, the per-block death reporting
noise, the κ walk, and the per-block A1/A2/A5/A10/A11 draws.

### 9.1 The width targets are computed, not typed, and split by metric

```
target_{m,h} = sqrt( 0.50 x recent_{m,h}²  +  0.50 x all_{m,h}² ) ,  min step 0.025
```

| h | all record | recent | n (all / recent) | raw | **target** | **achieved** | achieved/target |
|---|---|---|---|---|---|---|---|
| **cases** +1 | 0.1673 | 0.0526 | 21 / 8 | 0.1240 | **0.1240** | 0.1270 | +2.4 % |
| cases +2 | 0.2366 | 0.0822 | 20 / 5 | 0.1771 | **0.1771** | 0.1888 | +6.6 % |
| cases +3 | 0.2444 | 0.1124 | 19 / 5 | 0.1902 | **0.2021** ← min step | 0.1977 | −2.2 % |
| cases +4 | 0.2829 | 0.1156 | 18 / 5 | 0.2161 | **0.2271** ← min step | 0.2218 | −2.3 % |
| **deaths** +1 | 0.1802 | 0.1332 | 21 / 8 | 0.1584 | **0.1584** | 0.1542 | −2.6 % |
| deaths +2 | 0.2559 | 0.1158 | 20 / 5 | 0.1986 | **0.1986** | 0.2100 | +5.7 % |
| deaths +3 | 0.2751 | 0.1388 | 19 / 5 | 0.2179 | **0.2236** ← min step | 0.2303 | +3.0 % |
| deaths +4 | 0.3277 | 0.1782 | 18 / 5 | 0.2638 | **0.2638** | 0.2560 | −3.0 % |

Three free scalars cannot match eight targets exactly; the worst miss is +6.6 % at cases +2 and
every other horizon is within 3 %. **Against last round's fan the case fan is wider at +1 and
+2 (0.127 / 0.189 against 0.131 / 0.169 — +2 noticeably so) and narrower at +3 and +4**, and the
deaths fan is narrower at +1 and +4 and wider at +2 and +3. The widening at +2 is earned: the
six-block level window now spans 408–492 and `SIGMA_LEVEL` has more than doubled, from 0.0237 to
0.0514.

### 9.2 Solving the scalars

Marginal log-variance is very nearly additive in its sources, so probe runs at the corners
identify each source's contribution and the target vectors are solved by grid search.

**Cases — (rate_scale, noise_scale).** The per-block process noise is *not* free over the whole
line. Its natural scale is the residual sd of ln(block) about the fitted EWMA level,
**0.087634**, i.e. `noise_scale = 1.031` at `SIGMA_NOISE_BASE = 0.085`. But the named artefact
stack is itself a structured decomposition of that same week-to-week churn: with the stack on
and no process noise and no rate draw at all, the simulated +1 fan already has log sd **0.1187**
against a target of 0.1240. Stacking the full residual on top double-counts, and an unconstrained
two-scalar solve goes to the other extreme and drives the symmetric noise to **zero**. The
solve is therefore run with `noise_scale` bounded to **[0.40, 2.00] × 1.031**, a named judgement
with the floor chosen so that symmetric churn cannot vanish:

```
rate_scale  = 0.840  ->  implied sigma_rate         = 0.040  x 0.840 = 0.0336 /week
noise_scale = 0.415  ->  implied per-block process noise = 0.085 x 0.415 = 0.0353 /week
```

`noise_scale` lands exactly on its floor, which is the honest report: the artefact stack carries
most of the churn and the solver would take the rest to zero if allowed. §11 is the place to
read the alternative — the decomposition between "artefact" and "noise" affects the shape of the
fan, not the median.

**Deaths — (kappa_scale, dnoise_scale).** κ churn and case churn are **not** independent (a block
that prints few cases mechanically prints a high κ), and deaths carry reporting noise of their
own that cases do not share (§8.5). Two further probes identify each:

```
kappa_scale  = 0.395  ->  kappa common sd = 0.08511 x 0.395 = 0.0336
                          kappa walk sd   = 0.13750 x 0.395 = 0.0543
dnoise_scale = 1.460  ->  independent per-block death noise = 0.085 x 1.460 = 0.1241 /week
```

The death-specific noise term is **new this round**. Without it the deaths +1 fan came out at
log sd 0.110 against a target of 0.158 — 30 % too narrow — because +1 deaths are anchored by
*two* known quantities (the 43 deaths of 19 December and the anchor week that supplies 21.9 % of
the lag-weighted case rate) and κ dispersion alone could not be raised to fix +1 without
over-widening +3 and +4. Adding the term that §8.5 describes physically fixes the shape: the
deaths fit loss falls from 0.097 to 0.0029.

### 9.3 Why the bands widen with horizon

(i) the rate draw integrates over more weeks; (ii) A8 adds a compounding right tail at +2…+4 and
A9 an additive one; (iii) A2 adds a right tail everywhere, largest at +2; (iv) A10 adds a left
tail, largest at +1 and +2; (v) κ's walk accumulates for deaths. The **+1 block is the narrowest
despite being nine days long**, for three reasons that all point the same way: one of its nine
days is already reported, the lag weighting ties 21.9 % of its deaths to a week that is already
reported, and the rate draw has had least time to work. Deaths are uniformly **15–21 %** wider
than cases in log terms, which is what the scored record shows (recent +1 rms: deaths 0.1332
against cases 0.0526).

---

## 10. The forecast

`forecasts/numbers/2026-12-22_full.csv` — 16 rows, header exactly as specified.

**Cases, new** (+1 covers **9 days**, 19–27 Dec, of which 19 Dec is reported; +2…+4 cover 7 days each)

| h | date | lo90 | lo50 | **median** | hi50 | hi90 | weekly-equivalent median |
|---|---|---|---|---|---|---|---|
| +1 | 2026-12-27 | 464 | 519 | **558** | 599 | 705 | 434.0 |
| +2 | 2027-01-03 | 326 | 382 | **425** | 478 | 607 | 425 |
| +3 | 2027-01-10 | 317 | 376 | **425** | 485 | 607 | 425 |
| +4 | 2027-01-17 | 305 | 369 | **424** | 494 | 632 | 424 |

**Cases, cumulative**

| h | date | lo90 | lo50 | **median** | hi50 | hi90 |
|---|---|---|---|---|---|---|
| +1 | 2026-12-27 | 14,030 | 14,085 | **14,124** | 14,165 | 14,271 |
| +2 | 2027-01-03 | 14,400 | 14,486 | **14,554** | 14,636 | 14,807 |
| +3 | 2027-01-10 | 14,751 | 14,882 | **14,989** | 15,117 | 15,333 |
| +4 | 2027-01-17 | 15,085 | 15,270 | **15,423** | 15,602 | 15,902 |

**Deaths, new**

| h | date | lo90 | lo50 | **median** | hi50 | hi90 | weekly-equivalent median |
|---|---|---|---|---|---|---|---|
| +1 | 2026-12-27 | 251 | 288 | **318** | 353 | 417 | 247.3 |
| +2 | 2027-01-03 | 175 | 212 | **243** | 279 | 349 | 243 |
| +3 | 2027-01-10 | 168 | 208 | **242** | 283 | 359 | 242 |
| +4 | 2027-01-17 | 161 | 204 | **242** | 288 | 375 | 242 |

**Deaths, cumulative**

| h | date | lo90 | lo50 | **median** | hi50 | hi90 |
|---|---|---|---|---|---|---|
| +1 | 2026-12-27 | 7,051 | 7,088 | **7,118** | 7,153 | 7,217 |
| +2 | 2027-01-03 | 7,256 | 7,316 | **7,365** | 7,421 | 7,523 |
| +3 | 2027-01-10 | 7,453 | 7,541 | **7,612** | 7,695 | 7,835 |
| +4 | 2027-01-17 | 7,640 | 7,761 | **7,859** | 7,973 | 8,166 |

Implied cumulative CFR along the median path: 0.5013 (anchor) → 0.5040 → 0.5060 → 0.5078 →
0.5096.

### 10.1 Revision against the 2026-12-15 round, on the three dates both cover

| date | | 2026-12-15 round | this round | change |
|---|---|---|---|---|
| 2026-12-27 | cumulative cases | 14,190 | **14,124** | **−66 (−0.47 %)** |
| | cumulative deaths | 7,195 | **7,118** | **−77 (−1.07 %)** |
| | new cases, weekly-equivalent | 457 | **434** | −5.0 % |
| | new deaths, weekly-equivalent | 279 | **247** | −11.4 % |
| 2027-01-03 | cumulative cases | 14,662 | **14,554** | **−108 (−0.74 %)** |
| | cumulative deaths | 7,489 | **7,365** | **−124 (−1.66 %)** |
| | new cases (7 days) | 462 | **425** | −8.0 % |
| | new deaths (7 days) | 283 | **243** | −14.1 % |
| 2027-01-10 | cumulative cases | 15,135 | **14,989** | **−146 (−0.96 %)** |
| | cumulative deaths | 7,789 | **7,612** | **−177 (−2.27 %)** |
| | new cases (7 days) | 462 | **425** | −8.0 % |
| | new deaths (7 days) | 285 | **242** | −15.1 % |

The revision is down on both metrics and roughly twice as large on deaths, which is exactly the
direction and the ratio §2.1's realised over-shoot asked for. Decomposing the case revision:
−1.9 % from the level (435.95 → 427.43, the conditional adjustment) and the rest from the EWMA
itself falling as the 408 block entered the window. Decomposing the death revision: −6.2 % from
κ and the rest inherited from cases.

---

## 11. Sensitivity — how far the answer moves under each alternative judgement

`..._sensitivity.py` re-runs the central path and a 60,000-path simulation under 37 alternatives.
Full table in `..._sensitivity.json`; the rows that matter:

| alternative | cum cases +4 | cum deaths +4 | new cases +1 | new deaths +4 |
|---|---|---|---|---|
| **κ = `all` (0.5243)** | +0.00 % | −1.04 % | +0.00 % | **−8.06 %** |
| **κ = last round's 0.60788** | +0.00 % | +0.85 % | +0.00 % | **+6.60 %** |
| κ = `mean3` (0.5909) | +0.00 % | +0.47 % | +0.00 % | +3.63 % |
| κ = `last` (0.5515) | +0.00 % | −0.43 % | +0.00 % | −3.29 % |
| κ = `mean2` (0.5676) | +0.00 % | −0.06 % | +0.00 % | −0.47 % |
| **no conditional level adjust (435.95)** | +0.23 % | +0.24 % | **+1.74 %** | +1.99 % |
| **level = anchor block (408)** | −0.52 % | −0.55 % | **−3.97 %** | −4.55 % |
| level = 6-block mean (448.0) | +0.55 % | +0.58 % | +4.20 % | +4.81 % |
| level = 14-day pace (449.0) | +0.57 % | +0.61 % | +4.40 % | +5.05 % |
| `RATE_SHRINK` = 0.00 (the backtest's new winner) | +0.06 % | +0.06 % | +0.21 % | +0.80 % |
| `RATE_SHRINK` = 1.00 (full extrapolation) | −0.34 % | −0.35 % | −1.19 % | −4.42 % |
| **19 Dec day NOT used** | −0.06 % | −0.10 % | **−1.76 %** | −0.03 % |
| re-centring OFF | +0.27 % | +0.34 % | −4.91 % | +8.76 % |
| holiday dip imposed centrally | −0.17 % | −0.19 % | −1.75 % | −0.22 % |
| `DOW_SHRINK` 0.0 ↔ 1.0 | ±0.00 % | ±0.00 % | ±0.04 % | ±0.00 % |
| `SAME_BLOCK_CENTRE_FRACTION` 0.0 ↔ 1.0 | ±0.00 % | −0.05/+0.09 % | +0.00 % | +0.03/−0.04 % |
| `DAMP_PHI` 0.70 ↔ 1.00 | ±0.01 % | ±0.01 % | +0.00 % | +0.15/−0.09 % |

With re-centring on, **no individual artefact moves a median by more than 0.03 %**; they move the
tails instead. The largest tail effects are A8 (switching it off narrows the +4 95th percentile
by 5.4 % and the +4 deaths 95th by 3.9 %), A2 (off: −4.0 % on the +4 95th percentile; doubled:
+3.2 %), A1 (off: +3.1 % on the +1 5th percentile), and A5 (off: +1.5 % on the +1 5th
percentile).

**The three load-bearing judgements of this round, in order:**
1. **κ** — the span of defensible values moves the +4 weekly deaths by −8 % to +7 %. The rule
   picks a value in the middle of the family, and §8.2's two independent routes agree to 2.1 %.
2. **The level** — persistence (408) against the 14-day pace (449) is a 9 % span, moving the +1
   median by −4 % to +4 %. The published level sits at 427.4, nearer the low end, because of the
   conditional check in §3.2.
3. **Whether the 19 December day is used** — worth +1.8 % on the +1 case median, +2.7 % on the
   +1 death median, and 4.4 % on the +1 5th percentile. It is used because two in-repo routes
   agree and reconcile against the CSV.

---

## 12. Where the data were too thin for a defensible forecast

* **The laboratory route to the level is still dead.** INSP last published a national sample
  denominator on 30 November 2026. The provincial route is not a substitute: on 19 December
  Haut-Uélé reported from **3 of 13 laboratories** on a table that carries 62 samples and 55
  positives and **does not reconcile**, Tshopo analysed a handful of samples, and the Ituri and
  North Kivu lines report positivity on new samples, re-samples and virological follow-ups with
  inconsistent denominators from day to day. No week-on-week national comparison can be built.
  **The level rests on the case series alone.** The one thing the provincial lines do say is
  that North Kivu's first-sample positivity (14 % on 183 samples on 19 December) is far below its
  re-sample and follow-up positivity, which is a statement about *who* is being tested rather
  than about the level.
* **The provincial decomposition is not used to project.** It does not close against the national
  series (398 of 408 in the anchor week), deaths by province are published only intermittently,
  and the one-week Ituri move (199 → 122) is a single observation. It is used only to weight
  A6, A7 and A11 and to inform the §3.2 reading, never as a predictor.
* **The conditional mean-reversion correction rests on six observations.** Its measured bias of
  −5.2 % is smaller than its own standard error of 6.8 %. That is precisely why only 37.6 % of
  it is applied and why §11 prices zero adjustment (+0.23 % on the +4 cumulative) alongside it.
  A reader who rejects the correction entirely should read the medians about 2 % higher.
* **The deaths lag is parsed from three fully covered weeks.** The community-death share is
  stable across them (0.616–0.635), but the parse recovers 211 of the anchor week's 225 deaths,
  so the share is good to about two points. The sensitivity to that is negligible (§8.3).
* **Mobility data: read, not used.** `data/raw/bdbv2026_mobility_data/` is a stale snapshot —
  `checked_at` 2026-07-27, IDP weekly matrices ending 2025-12-22, Flowminder relocations to
  2026-04, cohort short-trip windows ending 2026-06-08, OSRM a single static routing run. None
  of it has been refreshed since July, none of it is dated inside the forecast window, and none
  of it can inform a four-week forecast of *reported* national counts. Recorded as read and
  rejected.
* **No external forecast of DRC reported weekly counts existed to compare against for
  twenty-two rounds; one now does.** epiforecasts' national page is used as a cross-check in
  §4.3 and §2.1 only. Its one scoreable week ran 32 % high on cases, which is a reason to
  cross-check it rather than to defer to it.
* **Whether INSP publishes normally over Christmas and New Year is unknown.** Nothing in the
  repository or in a bounded web search addresses it. It is carried in A5 and A10, in the tails.

---

## 13. Self-check

`..._validate.py` re-derives everything from `data/processed/DRC_numerical_data_daily.csv` and
the published CSV, not from the model's own objects. All checks pass:

| check | result |
|---|---|
| anchor re-derived from the series = 2026-12-18, cases 13,566, deaths 6,800 | **PASS** |
| header matches the specification exactly | **PASS** |
| 16 rows; metric × type × horizon gives 16 distinct keys | **PASS** |
| horizon dates = the first four Sundays strictly after 2026-12-22 (27 Dec, 3 Jan, 10 Jan, 17 Jan) | **PASS** |
| `days_from_anchor` = 9, 16, 23, 30 | **PASS** |
| `country` = DRC, `forecast_date` = 2026-12-22, `anchor_date` = 2026-12-18 on every row | **PASS** |
| all 19 quantiles non-negative integers, ascending lo90 ≤ … ≤ median ≤ … ≤ hi90 on all 16 rows | **PASS** |
| `+1` cumulative = anchor + `+1` new at all 19 levels, both metrics | **PASS** |
| cumulative ≥ anchor and non-decreasing across horizons at every quantile | **PASS** |
| `new` covers the 9-day bridging interval at +1 and 7 days at +2…+4 | **PASS** (§1.2, §7.3) |

Every published number traces to the method: the medians are the central path of §7.3 and §8.4
(re-centred, §7.4), the fans are the calibrated simulation of §9, the level is the arithmetic of
§4.2, the rate is §4.1, κ is the backtest of §8.1, the artefact stack is §6, and the 71 cases and
43 deaths of 19 December are the in-repo reconciliation of §1.2.
