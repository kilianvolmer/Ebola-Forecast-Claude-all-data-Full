# Four-week-ahead reported-numbers forecast — 2026 Bundibugyo virus disease outbreak, DR Congo

**forecast_date** 2026-12-29 · **information cutoff** 2026-12-29T01:14:00Z · **country** DRC
**anchor** 2026-12-25 (a **Friday**) — **14,001** cumulative confirmed cases,
**7,066** cumulative confirmed deaths
**output** `forecasts/numbers/2026-12-29_full.csv` (16 rows)

| horizon | date | weekday | days from anchor | block |
|---|---|---|---|---|
| +1 | 2027-01-03 | Sunday | **9** | **9 days**, Sat 26 Dec – Sun 3 Jan (**days 1–2 already reported**) |
| +2 | 2027-01-10 | Sunday | 16 | 7 days, Mon 4 Jan – Sun 10 Jan |
| +3 | 2027-01-17 | Sunday | 23 | 7 days, Mon 11 Jan – Sun 17 Jan |
| +4 | 2027-01-24 | Sunday | 30 | 7 days, Mon 18 Jan – Sun 24 Jan |

This forecast is about **reported confirmed counts only**. It is not a statement about true
incidence, under-ascertainment, spread to new provinces or countries, or whether the epidemic
curve has turned.

**The headline of this round.** The series did what last round's central path said it would,
and the revision is correspondingly small. (i) The **2026-12-22 round's +1 horizon is now fully
observed**: **575 cases against a published median of 558** and **339 deaths against 318** —
both inside the 50 % interval (PIT 61 and 66), the first round in several where neither metric
missed. (ii) The anchor week printed **435** cases and **266** deaths, up from 408 / 225, and
the six-block EWMA level now sits at **436.2**, essentially on top of the anchor week itself
(ratio 1.003), so the conditional mean-reversion correction that bit last round **does not
trigger** this round. (iii) Two reporting days after the anchor are already published —
**26 and 27 December** — and they contain the single largest **reconciliation lump** of the
whole outbreak on the measure used here: on 26 December the national cumulative rose by **81
cases and 48 deaths** while the sitrep's own "past 24 hours" line reported **47 and 34**, a
**+34 / +14** retrospective addition located almost entirely in **North Kivu**. The lump stays
in the forecast (the reported series did move), but it is stripped out of the *pace* signal,
which then reads **−15.9 %** on cases and **−23.6 %** on deaths against the anchor week's daily
mean and pulls the modelled level down **4.4 %** at +1, decaying to **1.8 %** by +4.

Net against the previous round on the three dates both cover: **cumulative cases move −0.07 %
to +0.02 %** and **cumulative deaths +0.19 % to +0.37 %**.

---

## 0. Sources

### 0.1 In repository — the only source of current-outbreak counts

| file | what is taken from it |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | **every** cumulative case and death figure: the anchor, the Friday-ending weekly blocks, the daily increments, the day-of-week tables, the isolation pool, the recovered series. |
| `data/processed/DRC_numerical_data_daily_metadata.json` | the `insp_fallback` record for **2026-12-27** (SitRep N°227, <https://insp.cd/sitrep-n227-mve-bdbv-27-12-2026/>), whose grid parse returned `59` / `26` where the cumulative columns were expected — the reason the 27 Dec row of the CSV carries blanks. One of the two in-repo routes to that day (§1.2). |
| `data/spread-summaries/spread_summary.json` | the INSP national sentence for each reporting day — the **26 December** line (47 new confirmed cases, 34 deaths, 14 community / 20 treatment-centre, cumulative 14,082 / 7,114) and the **27 December** line (59 new, 26 deaths, 17 community / 9 centre, cumulative 14,141 / 7,139); the **provincial** daily lines and cumulatives used to locate the 26 Dec lump in North Kivu and to build the Ituri / North Kivu weekly blocks; the community-death share behind the deaths lag. |
| `data/context-summaries/context_summary.json` | contact-follow-up completeness and its shifting perimeter, laboratory positivity and sample backlogs, the Kisanga (Tshopo) confirmation, the Beni morgue, security incidents, partner withdrawals, surveillance-quality narrative. |
| `data/npi-summaries/npi_summary.json` | alert volumes and validation rates, burial-alert and post-mortem-swab counts by province, ring opening and decontamination, points-of-entry throughput, the Oicha decontamination strike. |
| `data/pharma-summaries/pharma_summary.json`, `data/web_research/effectiveness_summary.json` | **population-level** vaccination coverage counts and the fact that experimental treatment and post-exposure prophylaxis continue (§5). **Product names, regimens, dosing, trial design and any other operational clinical or laboratory detail in those files are outside this task's safety boundary; they were not opened for content, not summarised and not used.** |
| `data/web_research/{acceptance,other_findings,flexible,screened_sources}.json` | screened external material — qualitative context and artefact sizing only. **No number from it enters the model's level, rate or κ.** |
| `data/raw/bdbv2026_mobility_data/`, `data/processed/README_bdbv2026_mobility_data.md` | read; **not used** — see §12. |
| `data/processed/uganda/` | read; the Uganda series ends 2026-07-28 at 20 confirmed cases and 2 deaths. DRC-only forecast; not used. |
| `forecasts/numbers/*_full*.csv` | the 23 previously published rounds, scored in §2 and §9.1. Treated as a prior, not copied. |
| `reasoning/2026-12-22_numbers-forecast-full.md` | the previous round's method, re-fitted here, not copied. |

No `prior_forecasts/` mount exists in this repository; the previous rounds are read from
`forecasts/numbers/` and `reasoning/` in-repo, as the runtime contract directs.

### 0.2 Web — context and cross-check only; no model input

* **epiforecasts `BVDOutbreakSize`** (development build), *fetched 2026-12-29*:
  * <https://epiforecasts.io/BVDOutbreakSize/dev/estimates/summary> — **data cut-off
    18 December 2026, page last updated 22 December 2026**. Reproduction number **0.64–1.33**
    (90 % CrI; 30 % 0.85–1.01); growth rate **−0.031 to +0.022 per day** (90 %; 30 % −0.011 to
    +0.001); cumulative infections 19,996–39,907 (90 %); CFR 0.40–0.62 (90 %, 30 % 0.49–0.54).
  * <https://epiforecasts.io/BVDOutbreakSize/dev/forecasts/national> — its national weekly
    forecast for the week to **25 December 2026**: **≈468 new confirmed cases (90 % 344–634)**
    and **≈241 new confirmed deaths (90 % 190–306)**, cumulative by 25 Dec 13,910–14,200 cases
    and 6,990–7,106 deaths. **That week is now observed**: the in-repo series gives **435 cases
    and 266 deaths**, cumulative **14,001 / 7,066** — every one inside its 90 % band, cases
    7.6 % below their median and deaths 10.4 % above. Cross-check only; see §4.3.
* **ECDC communicable-disease threats report entry for 23 December 2026**,
  <https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-12-23>, *fetched
  2026-12-29*: DRC "as of 22 December 2026" **13,759 confirmed cases and 6,917 deaths** from
  data up to 21 December, an increase of **367 cases and 207 deaths** since the 17 December
  update. The in-repo series carries **exactly 13,759 / 6,917 on its 2026-12-21 reporting day**,
  and 13,759 − 13,392 = **367**, 6,917 − 6,710 = **207**. Values agree exactly; only the *date
  label* differs by one day (§4.4). **No number from it enters the model.**
* **ECDC entry for 17 December 2026**,
  <https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-12-17>, *fetched
  2026-12-29*: 13,392 / 6,710 "as of 16 December", data to 15 December — the series' 15 December
  row. Same one-day label offset. Next ECDC update scheduled 7 January 2027.
* **CDC MMWR, *Modeled Scenario Projections for the Ebola Disease Outbreak Caused by Bundibugyo
  Virus, 2026***, 75(22):285–289, <https://www.cdc.gov/mmwr/volumes/75/wr/mm7522e1.htm>,
  *fetched 2026-12-29*. **Read and rejected as a forecast input**: it is an early-release
  scenario set published 5 June 2026, calibrated to deaths as of 24 May 2026 and projecting only
  to 22 August 2026. Seven months stale relative to this window; **no number taken.**
* **US CDC Center for Forecasting and Outbreak Analytics**, *Scenario assessment: 2026 Ebola
  disease outbreak caused by Bundibugyo virus in the DRC*,
  <https://www.cdc.gov/cfa-qualitative-assessments/php/data-research/eboladrc2026-scenarioassessment.html>,
  assessment date 2 November 2026 — still not updated, now eight weeks old. **No number taken.**
* A bounded `WebSearch` (2026-12-29) for any newer numeric forecast of DRC reported weekly
  counts returned nothing beyond the above.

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
| 26 Dec | **Ebola confirmed on the island of Kisanga at Kisangani (Tshopo) after more than 30 community deaths**, announced by the provincial Minister of Health, **with no number of cases communicated**; Tshopo's published table still records no new confirmed case that day. | **A2 raised**, A9 raised (§6) |
| 23 Dec | The **morgue of the Beni general referral hospital is saturated** — 36 bodies carried in report, national incident-management support to decongest it. | A2 death leg, §8.5 |
| 25–27 Dec | **North Kivu burial backlog**: 25 Dec 78 alerts + 62 carried over, 65 burials, 77 postponed; 26 Dec 79 burials, 65 bodies swabbed, **76 postponed (60 at Beni)**; 27 Dec 76 burials, **65 postponed (57 at Beni)**. | A2 death leg, §8.5 |
| 27 Dec | **National contact follow-up collapses to 71.2 %** (16,400 of 23,018): North Kivu **65.4 %**, Mutwanga **30.4 %**, Beni **60.1 %** with **1,107 contacts never seen**, on an **influx of 1,137 new contacts**. Ituri's published 91.3 % rests on a reduced perimeter — Bunia, Mandima, Mambasa and Nia-Nia transmitted no follow-up data. | **A8 raised to 0.40** |
| 27 Dec | **North Kivu laboratory positivity rising**: 21 % on new samples (25/117) against 19.2 % on 24 Dec and 16 % on 22 Dec; 34 % on re-samplings, 36 % on deaths; **238 samples received, 208 analysed, 30 in progress**. | A8, A2, §8.1 |
| 27 Dec | **Ituri laboratory positivity falling**: 9.0 % on new samples (7/78) against 16.9 % on 22 Dec, on an unchanged 186-sample throughput. | corroborates the Ituri-located pace dip (§3.2) |
| 27 Dec | **North Kivu isolation capacity near saturation**: 674 patients, 454 of 562 beds occupied, **suspected-case beds 249 of 273 (91 %)**, 132 admissions against 63 exits of which only two recoveries; intra-centre mortality judged high. | A8, §8.5 |
| 24–27 Dec | **Vaccination contracting**: Haut-Uélé **stopped** for a budget overrun at 10,077 vaccinated (95 % coverage, no doses left); Ituri frontline-provider vaccination **closed since 24 December** at 6,360 of a target 8,000 (79.5 %); North Kivu down to **130 of 14,500 doses** (14,369 vaccinated, 3,277 of them contacts). Population-level coverage only. | **A8 raised**, §5 |
| 22–24 Dec | **Partner drawdowns**: PALM withdrawing from Nord-Ubangi; MSF reducing treatment-centre staffing in Tshopo. | A8 |
| 24 Dec | **Tshopo: 87 % of validated alerts are not isolated**; refusal of transfer and of isolation named first among the constraints. | A1, A9 |
| 24–26 Dec | **Security against the response**: a safe-burial team refused to deploy at Banase/Zunguluka (Ituri) for insecurity; FARDC soldiers assaulted the FONER point-of-control staff at Mambasa and damaged its equipment; the Butsili health centre (Beni) was vandalised and nurses at Masereka threatened with weapons. | A1, A6, A11 |
| 26 Dec | **Drinking water cut at 21 Ituri points of control** after IOM's supplier contract was terminated. | A6 |
| 25–27 Dec | **Reporting heterogeneity**: Ituri community-engagement reporting 6 of 28 health zones (21.4 %) on 25 Dec; Haut-Uélé **3 of 13 laboratories (23.1 %)** every day; Bas-Uélé no health zone reaching 50 % of expected alerts; Sud-Ubangi 46.6 % of control points activated. | A1, A5, A7 |
| 24–27 Dec | **Alert and validation volumes falling**: 5,362 alerts / 585 validated (24 Dec) → 4,150 / 291 (25 Dec) → 5,006 / 466 (26 Dec) → **3,953 / 361 (27 Dec)**; suspected-in-isolation weekly mean 1,058 → 891 (excluding the 26 Dec reporting outlier of 229). | **A4 lowered to 0.05** |
| 27 Dec | **Oicha**: a limited strike of the decontamination team; 26 of 75 rings opened in North Kivu. | A8, A11 |
| 23–27 Dec | **Nord-Ubangi** past the 42-day threshold (46th day on 27 Dec); Sud-Ubangi 96 days, Bas-Uélé 79 days; but **bodies arriving unalerted into Nord-Ubangi from Bas-Uélé and Tshopo**. | A9 |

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
| `2026-12-29_numbers-forecast-full_fit.py` | the frame: anchor, horizons, the two recovered reporting days, **Friday-ending** weekly blocks, seven rate estimators, the EWMA level and its derived standard error, day-of-week tables, κ and its nine-estimator walk-forward backtest, a ten-estimator rate backtest, a six-projector deaths backtest, the conditional mean-reversion check, the first cut of the post-anchor regression, the community-death share, the provincial weekly blocks, and a re-score of every past published round | `..._frame.json` |
| `2026-12-29_numbers-forecast-full_postanchor.py` | the estimator that decides how much the two observed days move the level: the walk-forward regression at h = 1…4, with the observed days removed from the h = 1 target so no mechanical overlap enters the slope | `..._postanchor.json` |
| `2026-12-29_numbers-forecast-full_ratecheck.py` | the checks that could have overturned the level judgement: the **reconciliation-lump census** over all 135 reporting days, the +1 block under seven pace alternatives, the previous round's +1 re-scored with and without the lump, and the level cluster | `..._ratecheck.json` |
| `2026-12-29_numbers-forecast-full_model.py` | the model: central path, 400,000 joint paths, width calibration, quantiles, **the published CSV** | `forecasts/numbers/2026-12-29_full.csv`, `..._sim.json` |
| `2026-12-29_numbers-forecast-full_sensitivity.py` | re-runs the central path and a 60,000-path simulation under 50 alternative judgements | `..._sensitivity.json` |
| `2026-12-29_numbers-forecast-full_validate.py` | the self-check in §13, re-derived from the raw series rather than from the model's objects | `..._validate.json` |

Run order: `fit` → `postanchor` → `ratecheck` → `model` → `sensitivity` → `validate`.

---

## 1. Anchor, horizons, and the two days that are already reported

### 1.1 The anchor

```
ANCHOR_DATE = 2026-12-25  (Friday)
anchor cases  = 14,001     <- row "DRC,2026-12-25,14001,7066,3945,,,846,"
anchor deaths =  7,066     <- same row
cumulative CFR = 7,066 / 14,001 = 0.50468
```

The last rows of `data/processed/DRC_numerical_data_daily.csv` are 2026-12-26 and 2026-12-27,
but their `national_cumulative_confirmed_cases` and `..._deaths` cells are **blank**; the latest
date on which the series reports either is therefore **2026-12-25**, as the runtime contract
states. `..._validate.py` re-derives this from the raw file.

The anchor is a **Friday** for the second round running, so the weekly cut is unchanged from
last round (Saturday-to-Friday) and the whole fit is directly comparable.

### 1.2 26 and 27 December are already reported, and are used as data, not forecast

Both rows are blank for a mechanical reason, not because the bulletins are missing. Routes and
checks, all in `..._fit.py` → `frame["observed_after_anchor"]["checks"]`:

1. `data/spread-summaries/spread_summary.json`, national DRC record:
   * *"situation report N°226 for the reporting day of **26 December 2026** (published 27 December
     2026) reports **47 new confirmed cases** … together with **34 confirmed deaths** (14 community
     deaths confirmed by post-mortem swab and 20 deaths in treatment centres). Cumulatively the
     country has recorded **14,082 confirmed cases and 7,114 confirmed deaths** (case fatality
     50.5 %)."*
   * *"situation report N°227 for the reporting day of **27 December 2026** (published 28 December
     2026) reports **59 new confirmed cases** … together with **26 confirmed deaths** (17 community
     and 9 in treatment centres). Cumulatively … **14,141 confirmed cases and 7,139 confirmed
     deaths**."*
2. `data/processed/DRC_numerical_data_daily_metadata.json` → `insp_fallback` for SitRep N°227:
   the grid parse returned `national_cumulative_confirmed_cases = "59"` and `..._deaths = "26"`.
   Those are the **day's new** values, not cumulatives — which is why the pipeline's sanity check
   rejected them and left the cells blank. They match the spread summary exactly.
3. The provincial lines for the same two days reconcile with the national ones:
   27 Dec Ituri 12 + North Kivu 46 + Haut-Uélé 1 = **59** cases; the provincial cumulatives move
   Ituri 8,841 → 8,853 and North Kivu 4,469 → 4,515.

**Consequence for the frame.** The anchor stays at 2026-12-25 per the contract, so the +1 `new`
is the **9-day** increment from 26 December to 3 January inclusive. The first **two** of those
nine days are observed, so the model forecasts **seven** days (Mon 28 Dec – Sun 3 Jan, a full
Monday-to-Sunday week) and adds the observed

```
14,141 - 14,001 = 140 cases        7,139 - 7,066 = 73 deaths
```

`USE_OBSERVED_DAYS = True`. §11 prices switching it off entirely (+1 cases −3.3 %, +1 deaths
−1.0 %, and the +1 5th percentile −10.6 %).

**One inconsistency, recorded.** 7,114 + 26 = 7,140 against the 7,139 stated for 27 December:
the series' own death chain is off by one across those two sitreps. The **stated cumulative**
(7,139) is used, because a cumulative series is what is being forecast. One death either way is
0.01 % of the anchor.

No 28 December reporting day exists anywhere in the repository (the highest sitrep number
present is N°227) and nothing published before the cutoff carries one, so 27 December is the
information frontier.

### 1.3 The 26 December reconciliation lump, located

The 26 December cumulative jump does **not** equal the day's notified total:

```
cases:   14,082 - 14,001 = 81   against 47 notified  ->  lump = +34
deaths:   7,114 -  7,066 = 48   against 34 notified  ->  lump = +14
```

The provincial lines place it: North Kivu's cumulative rose 4,399 → 4,469 (**+70** against 37
notified, i.e. **+33**) and 2,526 → 2,569 (**+43** against 29 notified, i.e. **+14**); Ituri
8,830 → 8,841 (+11 against 10 notified, +1). So **the lump is North Kivu's**, in the week its
laboratory carried 26–38 samples in progress and its burial teams were deferring 60–80 alerts a
day with 36 bodies held at the Beni morgue.

`..._ratecheck.py` censuses every reporting day on which both the sitrep's "past 24 hours"
number and the cumulative delta exist (**n = 135**): only **13** diverge at all, only **two** by
10 or more, and since 1 October the divergences are **−10, +3, +1, −1, +1** and then **+34**.
**The 26 December lump is the largest in the record on this measure.** That is the evidence on
which §4.2 strips it out of the pace signal while keeping it in the forecast.

---

## 2. Scoring the previous rounds, and what changed as a result

### 2.1 The 2026-12-22 round's +1, now fully observed

That round anchored on 2026-12-18 (13,566 / 6,800) and forecast the 9-day block to 2026-12-27.
All nine days are now reported.

| metric | observed 19–27 Dec | published median | log ratio | PIT | inside |
|---|---|---|---|---|---|
| cases | 14,141 − 13,566 = **575** | 558 | **+0.0300** | **61.2** | 50 % ✔ |
| deaths | 7,139 − 6,800 = **339** | 318 | **+0.0639** | **66.4** | 50 % ✔ |

**Both metrics inside the 50 % interval and both slightly low.** Excluding the 26 December
lump the same block would have printed 541 cases (−3.1 % against the median) and 325 deaths
(+2.2 %) — so the *underlying* case path was marginally over-forecast and the *deaths* path was
right either way. This is the best-scored +1 of the last four rounds and it is the main reason
this round's architecture is re-fitted rather than re-designed.

### 2.2 The rest of the scored record

`..._fit.py` re-scores every `new` row of every published round against the series (+1 against
its own anchor, +2…+4 against the seven days ending on the horizon date), using the extended
series that includes the two recovered reporting days:

| | n | rms all | rms recent | bias all | bias recent | cover 50 % | cover 90 % |
|---|---|---|---|---|---|---|---|
| cases +1 | 23 | 0.1602 | 0.0476 (8) | +0.005 | −0.018 | 0.61 | 1.00 |
| cases +2 | 22 | 0.2265 | 0.0598 (5) | −0.020 | −0.031 | 0.73 | 0.95 |
| cases +3 | 21 | 0.2341 | 0.0732 (5) | −0.027 | −0.020 | 0.71 | 1.00 |
| cases +4 | 20 | 0.2696 | 0.0892 (5) | −0.049 | −0.047 | 0.80 | 0.95 |
| deaths +1 | 23 | 0.1743 | 0.1102 (8) | +0.003 | −0.005 | 0.61 | 0.96 |
| deaths +2 | 22 | 0.2448 | 0.1045 (5) | −0.019 | **+0.017** | 0.64 | 0.91 |
| deaths +3 | 21 | 0.2618 | 0.1071 (5) | −0.013 | **+0.062** | 0.62 | 1.00 |
| deaths +4 | 20 | 0.3109 | 0.1589 (5) | −0.041 | **+0.048** | 0.75 | 0.95 |

Overall coverage across all 228 scored rows: **51.3 % at the 50 % level and 72.8 % at the 90 %
level**. The 90 % under-coverage is historical (the first ten rounds, when the fan was much narrower);
from the 2026-10-06 round onward the 90 % intervals contain **all 92** scored observations.

The standing pattern is sharper this round than last: recent **case** medians run **2–5 % hot**
at every horizon, while recent **death** medians run **1.7–6.2 % cold** at +2…+4. Mechanically
that says the architecture has been applying a κ that is too low relative to what the series
then printed. **Both of this round's death-side changes (§8.1, §8.2) move in that direction and
neither is a hand adjustment.**

### 2.3 What changed as a result

1. **The conditional mean-reversion correction does not fire.** The anchor block sits at
   **0.9999** of its own six-block EWMA, far above the 0.96 trigger; last round it sat at 0.878.
   The level is the raw EWMA (§4.2).
2. **A new estimator replaces it: the post-anchor pace regression** (§4.2, §3.2), measured
   walk-forward at four horizons, applied with its own shrinkage and with the 26 December lump
   stripped out of the signal. This is the round's largest single judgement.
3. **κ rose to 0.58221** (from 0.57024) by the standing rule, which now picks `mean3` rather
   than `mean4` (§8.1): **+2.1 %** on every weekly death increment.
4. **The deaths leg carries its own post-anchor factor** (§8.2), because the same regression run
   on the deaths blocks finds the signal at h = 1 only. Worth **+1.7 % to +2.2 %** on deaths at
   +2…+4 against propagating the case adjustment through κ.
5. **A2 (additive backlog lump) is raised and re-sized** on the 26 December lump and on the
   Kisanga cluster; **A8 (control degradation) raised to 0.40** on the contact-follow-up
   collapse and the vaccination stoppages; **A4 lowered to 0.05** because the ascertainment
   machine is shrinking; **A9 raised to 0.14**; A10 re-indexed onto the new calendar (§6).
6. **The day-of-week term vanishes.** All four modelled blocks are full Monday-to-Sunday weeks,
   so the factor is exactly 1.000 at every horizon and `DOW_SHRINK` is irrelevant (§7.2).

---

## 3. The trend

### 3.1 The backtest

Twenty-five contiguous Friday-ending blocks are available (the run breaks at 2026-07-03, where
the series has a calendar hole; older blocks are discarded rather than spliced, because every
estimator assumes evenly spaced blocks). `..._fit.py` re-runs the walk-forward exercise from
scratch — every estimator fitted only on blocks strictly before the one it predicts, 66 scored
multi-horizon predictions.

**How much trend should be extrapolated? rms log error, pooled over h = 1…4 (n = 66):**

| estimator | pooled rms |
|---|---|
| **EWMA(λ=0.50) over 6 blocks, r = 0** | **0.1409** |
| EWMA(λ=0.50), r = 0.15 × slope₄ | 0.1413 |
| EWMA(λ=0.50), r = 0.30 × slope₄ | 0.1424 |
| mean of last 3, r = 0 | 0.1440 |
| EWMA(λ=0.50), r = 0.45 × slope₄ | 0.1441 |
| mean of last 2, r = 0 | 0.1487 |
| mean of last 6, r = 0 | 0.1520 |
| EWMA(λ=0.50), r = 1.00 × slope₄ | 0.1551 |
| persistence (last block), r = 0 | 0.1581 |
| persistence, r = 1.00 × slope₄ | 0.2066 |

The EWMA family wins again and full trend extrapolation is **10 % worse** than the winner.
`RATE_SHRINK = 0.15` is **kept** as the standing value; it is 0.3 % worse than r = 0 in the
backtest, which is inside the noise, and §11 prices both (r = 0: +0.07 % on cumulative cases at
+4; full extrapolation: −0.41 %). **Not load-bearing.**

**The mechanism, in one number:** the **lag-1 autocorrelation of the weekly log change** is
**−0.2447** for cases and **−0.2829** for deaths (24 changes each). A step in one direction
anti-predicts another in the same direction, which is why the 492 → 414 → 490 → 408 → 435
oscillation is not carried forward as a trend.

### 3.2 The two observed days, and where their shortfall sits

The notified pace over 26–27 December was **106 cases in two days = 53.0/day**, against the
anchor week's **435/7 = 62.1/day** — **−14.7 %** (log −0.1591). For deaths, **60 in two days =
30.0/day** against **38.0/day** — **−21.1 %** (log −0.2364).

The provincial lines locate it. Parsing the INSP provincial daily lines
(`..._fit.py` → `frame["provincial"]`; the parse recovers 431 of the anchor week's 435
confirmations, so shares are good to about a point):

| week ending | Ituri | North Kivu | Tshopo | parsed total | Ituri share |
|---|---|---|---|---|---|
| 2026-11-27 | 191 | 259 | 8 | 458 | 41.7 % |
| 2026-12-04 | 158 | 237 | 2 | 397 | 39.8 % |
| 2026-12-11 | 199 | 277 | 2 | 478 | 41.6 % |
| 2026-12-18 | 122 | 276 | 0 | 398 | 30.7 % |
| **2026-12-25** | **132** | **295** | **4** | **431** | **30.6 %** |
| 26–27 Dec (2 days) | 22 | 83 | 0 | 105 | 21.0 % |

**North Kivu's notified pace held** (83 over two days = 41.5/day against the anchor week's
42.1/day, −1.4 %) while **Ituri's fell 42 %** (22 = 11.0/day against 18.9/day). Two independent
in-repo readings point the same way: Ituri's **first-sample laboratory positivity fell from
16.9 % on 22 December to 9.0 % on 27 December** on unchanged throughput (186 samples both days),
while **North Kivu's rose from 16 % to 21 %** with 30 samples still in progress. So the dip is
Ituri-located and at least partly real rather than a uniform reporting artefact — but it is
also two days, in the week in which Ituri lost the follow-up returns of Bunia, Mandima, Mambasa
and Nia-Nia and the drinking water of 21 of its control points. That tension is why the signal
is used through a shrunken, horizon-decaying regression rather than at face value.

---

## 4. The level

### 4.1 The seven national rate estimators

| estimator | slope / week |
|---|---|
| 3-block log-linear | −0.05953 |
| 4-block log-linear | −0.00347 |
| 6-block log-linear | −0.01480 |
| 8-block log-linear | −0.00830 |
| 14-day pace (843 vs 904) | −0.03493 |
| 21-day pace (1,333 vs 1,352) | −0.00472 |
| 28-day pace (1,747 vs 1,840) | −0.01297 |
| **mean r̂** | **−0.01982** |
| **× RATE_SHRINK 0.15 → carried rate** | **−0.0029724 /week** |

**All seven are negative**, as they were last round. The mean is pulled by the 3-block
log-linear fit (−0.0595, the extreme member because 490 sits at the left end of its window);
dropping it gives r̂ = −0.01320. The carried rate of −0.30 %/week is a tilt inside the noise: it
moves cumulative cases at +4 by 0.07 % against no trend at all (§11).

### 4.2 The level estimator, with arithmetic

`LEVEL_BLOCKS = 6`, `LEVEL_LAMBDA = 0.50`. The six Friday-ending blocks and the EWMA weights
(newest first, 0.5079365, 0.2539683, 0.1269841, 0.0634921, 0.0317460, 0.0158730), with older
blocks detrended **forward** at the carried rate (r = −0.0029724, so `ln v − r·j` *adds*
0.0029724·j) so that a clean log-linear run evaluates to its own last block:

```
2026-11-20  446   2026-11-27  492   2026-12-04  414
2026-12-11  490   2026-12-18  408   2026-12-25  435   (the anchor week)

 j=0  ln 435 = 6.075346  +0.000000 = 6.075346  x 0.5079365 = 3.085890
 j=1  ln 408 = 6.011267  +0.002972 = 6.014240  x 0.2539683 = 1.527426
 j=2  ln 490 = 6.194405  +0.005945 = 6.200350  x 0.1269841 = 0.787346
 j=3  ln 414 = 6.025866  +0.008917 = 6.034783  x 0.0634921 = 0.383161
 j=4  ln 492 = 6.198479  +0.011889 = 6.210368  x 0.0317460 = 0.197155
 j=5  ln 446 = 6.100319  +0.014862 = 6.115181  x 0.0158730 = 0.097066
                                        total  = 6.0780437  ->  exp = 436.175
```

**LEVEL = 436.175 cases/week**, which is **100.3 %** of the anchor week's 435. The conditional
mean-reversion check of last round is re-run and **does not trigger**: the anchor block sits at
**0.9999** of the EWMA of the six blocks before it, against the 0.96 threshold.

It sits at the bottom of the cluster of the other level estimators: anchor week 435.0, 3-block
mean 444.3, 4-block mean 436.8, 6-block mean 447.5, 8-block mean 448.4, 10-block mean 458.6,
14-day pace 421.5, 21-day pace 444.3, 28-day pace 436.8.

`SIGMA_LEVEL` is **derived, not chosen**: the residual sd of ln(block) about the EWMA level is
**0.089216**, the EWMA's effective sample size is 1/Σw² = **2.9077**, so the level's standard
error is 0.089216/√2.9077 = **0.052320**. The level is known to about **±5.2 %**, essentially
unchanged from last round's ±5.1 %, because the six-block window still spans 408–492.

**The post-anchor adjustment.** `..._postanchor.py` asks, walk-forward over every Friday-ending
block in the record: given that the first two days after a block end ran at ratio ρ to that
block's own daily mean, what did the days *still to be forecast* then do relative to the EWMA?
Formally, with `x = ln(obs₂ / (block/7 × 2))`,

* at **h = 1** the target is the block's **remaining five days** (the first two are already
  observed, so including them would build a mechanical 2/7 correlation into the slope);
* at **h = 2…4** the target is the whole block.

| h | n | slope b | se | t | r² | shrink w = b²/(b²+se²) | effective slope w·b | **factor exp(w·b·x)** |
|---|---|---|---|---|---|---|---|---|
| 1 | 19 | +0.3204 | 0.1222 | +2.62 | 0.288 | 0.873 | 0.2797 | **0.95646** |
| 2 | 18 | +0.2201 | 0.1547 | +1.42 | 0.112 | 0.669 | 0.1473 | **0.97683** |
| 3 | 17 | +0.2026 | 0.1574 | +1.29 | 0.099 | 0.624 | 0.1263 | **0.98010** |
| 4 | 16 | +0.2032 | 0.1790 | +1.14 | 0.084 | 0.563 | 0.1144 | **0.98196** |

with **x = ln(106 / 124.286) = −0.15914** — the *notified* pace, i.e. with the 26 December lump
removed (`STRIP_LUMP_FROM_PACE_SIGNAL = True`). The justification is the census of §1.3: the
historical x values are cumulative deltas, and on 122 of 135 reporting days a cumulative delta
*is* the notified number; the 26 December lump is the largest exception in the record, so
feeding it into an estimator calibrated on lump-free days would read a one-off North Kivu
back-posting as current pace.

**This is the round's single most load-bearing judgement.** §11 prices it: using the cumulative
x instead (keeping the lump in the signal) raises the +1 case median by **+6.1 %**; switching
the adjustment off entirely raises it by **+3.4 %**; halving its strength raises it by +1.7 %.
A reader who rejects the lump argument should read the +1 median about 6 % higher and the +4
cumulative 0.5 % higher.

The level cluster for the **9-day +1 block**, for orientation (`..._ratecheck.json`):

| basis | +1 cases | +1 deaths |
|---|---|---|
| take the two observed days at face value and scale them | 511 | 283 |
| 14-day pace | 562 | 319 |
| anchor-block pace | 575 | 339 |
| raw EWMA level, no post-anchor adjustment | 576 | 327 |
| 3-block mean | 584 | 332 |
| last 9 days scaled | 587 | 337 |
| 6-block mean | 588 | 329 |
| **published central path** | **556** | **313** |

The published path sits below the whole "ignore the two days" cluster and well above "believe
them completely", which is what a shrunken regression should produce.

### 4.3 Cross-check against the only live external model

epiforecasts' latest growth rate is **−0.031 to +0.022 per day** (90 % CrI) = **−0.217 to
+0.154** in weekly log terms, with a 30 % interval of −0.011 to +0.001/day (weekly −0.077 to
+0.007). The carried rate here, −0.00297/week, sits inside the inner interval. Their R interval
is centred on 1 and their CFR 30 % interval (0.49–0.54) brackets the implied cumulative CFR
here (0.505 → 0.514) while sitting just below the block-level κ of 0.582.

Their one scoreable week this round (to 25 December, from a 18 December cut-off) published
**468 cases** against **435** reported and **241 deaths** against **266**. Both inside their
90 % bands; their cases ran 7.6 % hot and their deaths 10.4 % cold — the same direction, on an
independent model, as the bias table in §2.2 finds in this one. That coincidence is part of why
the death-side changes of §8.1 and §8.2 are accepted rather than damped.

### 4.4 Disagreements with the series, recorded

* **ECDC agrees on values, disagrees on date labels.** Its 23 December entry reports 13,759
  cases and 6,917 deaths "as of 22 December" from "data up to 21 December"; the in-repo series
  carries exactly those two numbers on its **2026-12-21** reporting day, and its stated
  increments (367 / 207) match the series exactly. **Nothing is adjusted**; it is a reminder
  that secondary tallies cannot be aligned to INSP reporting days without care.
* **The 26 December death chain is off by one** (§1.2): 7,114 + 26 = 7,140 against the stated
  7,139 on 27 December. The stated cumulative is used.
* **The 26 December cumulative jump does not equal the notified total** (§1.3). This is treated
  as a genuine feature of the reported series, not a parse error, because the provincial lines
  reproduce it exactly and the stated case-fatality percentages (50.5 %) are internally
  consistent with the jumped cumulatives.
* **INSP's own internal divergences.** The coordination pillar again names heterogeneous
  completeness and promptness and discrepancies between tables and narratives; on 26–27 December
  Ituri's contact table lost its four largest health zones, Haut-Uélé reported from 3 of 13
  laboratories on a table that does not reconcile, and North Kivu's community-engagement pillar
  left 18 of 29 incidents unresolved. These affect the provincial decomposition — used only for
  artefact targeting, never to project — and not the national level.
* **The provincial parse does not close.** It gives 431 against the series' 435 in the anchor
  week. Shares are reported to one decimal and used only for artefact weighting.

---

## 5. Intervention effects inside the window — assessed, and excluded from the central path

* **Vaccination is contracting, and that is the one intervention change this round.** On the
  evidence in the repository: **Haut-Uélé's campaign is stopped** for a budget overrun after
  10,077 people vaccinated (95 % of its pre-registered target, no doses remaining); **Ituri's
  frontline-provider vaccination closed on 24 December** at 6,360 of a target 8,000 (79.5 %);
  **North Kivu has 130 of its 14,500 doses left** after vaccinating 14,369 people, of whom 3,277
  were contacts. Only population-level coverage counts are taken; product, regimen and trial
  design are outside the safety boundary and were not used. A *reduction* in vaccination cannot
  lower reported cases inside four weeks and could raise them at +3/+4; it is carried in **A8**,
  not in the central path.
* **Therapeutics.** INSP reports experimental treatment and post-exposure prophylaxis
  continuing, with documented refusals (high-risk contacts at Kisanga, Tshopo; 80 of 1,092
  people under prophylaxis in Tshopo had already interrupted it). The one population-level
  effect size in the repository remains the previously recorded comparison of trial-participant
  mortality (~21 %) with outbreak-wide mortality (~50 %) (Reuters via Yahoo News, 30 November
  2026, in `data/web_research/effectiveness_summary.json`). It cannot move the national κ inside
  four weeks, and the series says why: **63.8 % of the anchor week's confirmed deaths** were
  community deaths confirmed by post-mortem swab — people who never reached a treatment centre.
* **Risk communication and acceptance.** Both directions are documented in the same days:
  282 of 285 community feedback items resolved within 48 hours in Ituri on 22 December and
  43,832 home visits in North Kivu on 27 December, against a rumour at Beni of "a vaccine
  reserved for the rich", refusals of decontamination and safe burial, and 87 % of Tshopo's
  validated alerts left unisolated. **Not carried centrally.**
* **Case isolation and burial.** Both are constrained in quantified ways — North Kivu's
  suspected-case beds 91 % full, 57–76 burial alerts postponed per day, the Beni morgue holding
  36 bodies — and these *limit* reported confirmations and reported deaths. Carried as **A1**
  and as the deaths capacity ceiling of §8.5, not as an epidemiological effect.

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
| **A1** | transient suppression **not** given back | **held** p 0.33, ×U(0.84, 0.98) *(range narrowed from (0.82, 0.97))* | Tshopo: **87 % of validated alerts not isolated** (24 Dec), refusals of prophylaxis at Kisanga; Bas-Uélé: no health zone reaching 50 % of expected alerts, 2 of 5 samples non-conforming on 27 Dec; Haut-Uélé: 3 of 13 laboratories; 21 Ituri control points without drinking water. **Not raised**: Ituri swabbed 58 of 65 and 37 of 40 bodies on 26–27 Dec and North Kivu 65 each day with no failure, and the anchor week's 435 was printed under these conditions. |
| **A2** | additive backlog / harmonisation lump | **raised and re-sized**: p **(0.14, 0.16, 0.12, 0.10)**; **+U(20, 120)** cases, with its own deaths leg ×U(0.35, 0.80) | The **26 Dec +34 / +14 North Kivu lump** (§1.3) is the largest of the outbreak on this measure and it landed one day after the anchor; North Kivu carried **30 samples in progress** on 27 Dec and **57–76 postponed burial alerts** a day with **36 bodies at the Beni morgue**; and **Ebola was confirmed on Kisanga island (Kisangani) on 26 Dec after more than 30 community deaths with no case count published**, while Tshopo's table still shows no new confirmed case. The range is anchored on those two concrete candidates (34 realised; "more than 30 deaths" pending) rather than on the single July 2026 harmonisation (ΔC 369) that last round used; §11 prices last round's sizing at **+3.8 %** on the +4 95th percentile. The deaths leg is additive and drawn at the lump's own fatality ratio (the 26 Dec lump: 14/34 = 0.41), not at the block's κ, and the lump is removed from the case rate that feeds deaths so it is not counted twice. |
| **A3** | persistent **detection** catch-up (ratchet) | p **0.08**, ×U(1.03, 1.14) | FOR: the Makiso isolation unit and Kabondo transit centre still under construction, four triage units delivered to Mutwanga and Oicha, 116 of 146 Tshopo facilities with IPC kits. AGAINST: PPE pre-rupture in Tshopo, the Ituri water cut, the Beni training-hub deficit. Slightly below last round's 0.09. |
| **A4** | persistent **ascertainment** catch-up (ratchet) | **lowered** p **0.05** (from 0.07), ×U(1.03, 1.12) | The ascertainment machine is shrinking, not catching up: alerts 5,362 → 4,150 → 5,006 → **3,953** and validated suspects 585 → 291 → 466 → **361** on 24–27 Dec; the suspected-in-isolation weekly mean fell 1,058 → 891 (excluding the 26 Dec reporting outlier of 229). |
| **A5** | reporting-calendar slippage across a block boundary | p **(0.10, 0.08, 0.08, 0.08)** | Lower than last round at +1 because the +1 boundary (Sun 3 Jan) is two days after New Year rather than immediately after a holiday. The series has four precedents of a reporting day not appearing in the CSV (2026-10-07, 2026-10-08, 2026-11-02, and 26–27 Dec, recovered here). Modelled as one day's worth of the block moving to the next block, not as a loss; applied to cases and deaths together. |
| **A6** | **Ituri** suppression, through Ituri's **30.6 %** share | **held** p 0.55, ×U(0.86, 1.00), continuing at 0.55 / 0.30 | A **safe-burial team refused to deploy at Banase/Zunguluka for insecurity** (24 Dec); **FARDC soldiers assaulted the FONER point-of-control staff at Mambasa** and damaged its equipment (25 Dec); **drinking water cut at 21 points of control** (26 Dec); **Bunia, Mandima, Mambasa and Nia-Nia transmitted no follow-up data** (27 Dec); community-engagement reporting 6 of 28 health zones (21.4 %) on 25 Dec. **Not raised** despite Ituri's two-day pace fall, because §4.2's regression has already taken part of that into the median and Ituri's falling laboratory positivity says part of it is real. |
| **A7** | **Haut-Uélé** suppression, through its **0.23 %** share | **held** p 0.55, ×U(0.80, 1.00) | 3 of 13 laboratories reporting (23.1 %) on every day of the window; Rungu follow-up 45.6 % with 99 contacts never seen at day 4; point-of-entry completeness 5 of 17 posts (29 %); vaccination stopped for a budget overrun. At a 0.23 % share this knob can move the national block by at most ~0.05 %. |
| **A8** | control degradation → **more** reported cases 1–2 generations later (+2…+4 only) | **raised to p 0.40** (from 0.34), ×U(1.03, 1.20)^(0, 1, 1.5, 1.9) | **National contact follow-up fell to 71.2 % on 27 Dec** (North Kivu 65.4 %, Mutwanga 30.4 %, Beni 60.1 % with 1,107 contacts never seen) **on an influx of 1,137 new contacts**; 26 of 75 rings opened in North Kivu; a decontamination-team strike at Oicha; **North Kivu first-sample positivity 16 % → 19.2 % → 21 %**; suspected-case beds 91 % full with intra-centre mortality judged high; **vaccination stopped in Haut-Uélé, closed in Ituri, 130 doses left in North Kivu**; PALM withdrawing from Nord-Ubangi and MSF reducing staffing in Tshopo; a health centre vandalised at Butsili and nurses threatened at Masereka. This is a materially worse control picture than last round, and it is the main up-side risk in the fan. |
| **A9** | geographic frontier **re-opening**, additive, +2…+4 | **raised** p **0.14** (from 0.10), +U(5, 40)/week | UP: **Kisanga island (Tshopo)**, and **bodies arriving unalerted into Nord-Ubangi from Bas-Uélé and Tshopo**, and Haut-Uélé notifying cases again on 23 and 27 Dec after a quiet spell. DOWN: Sud-Ubangi 96 days and Bas-Uélé 79 days since their last confirmed case, Nord-Ubangi past 42 days with no contacts under follow-up. Kisanga's main weight sits in A2 (a dated additive lump) rather than here, to avoid double counting. |
| **A10** | **year-end holiday** reporting slowdown | p **(0.22, 0.12, 0.08, 0.08)**, ×U(0.90, 1.00), drawn independently per block | **Re-indexed** — see §6.1. |
| **A11** | organised **'ville morte'** shutdown or strike, through North Kivu's **68.4 %** share | **held** p **0.20** per block, ×U(0.94, 1.00) | No shutdown is announced inside the window, but INSP records organised shutdowns as "an active and recurrent threat" and two live strikes sit in the record: the **Oicha decontamination team** (27 Dec) and a **staff strike in Tshopo** (27 Dec). Expected effect about −0.4 % per block. |

### 6.1 A10, and why the holidays are still a tail and not a central shift

The Friday anchor puts **New Year's Day (1 January) inside the +1 modelled week** (day 5 of 7),
**Martyrs' Day (4 January) on the first day of +2** and **Lumumba Day (17 January) on the last
day of +3**. Because New Year sits in the middle of its block, any catch-up falls inside the
same block.

**What this outbreak's own holidays did.** Christmas Day 2026 printed **55** confirmations
against the 19–25 December daily mean of 62.1 (**0.89×**) and Boxing Day **47** notified
(**0.76×**) — a real but mild dip, the first the series has shown at a public holiday; against
that, **30 June (Independence Day)** printed 1.78× the surrounding daily mean and **1 August
(Parents' Day)** 0.95×. The Christmas dip is *already inside* the post-anchor adjustment of
§4.2, which is fitted on exactly those two days; moving the median again for the year end would
double-count it. So `HOLIDAY_CENTRAL = (1.0, 1.0, 1.0, 1.0)` and A10 carries only the
possibility that New Year behaves worse than Christmas did. §11 prices the alternative
(imposing 0.98, 0.99, 1.00, 1.00 centrally): −1.5 % on the +1 median and −0.08 % on cumulative
cases at +4. **Not load-bearing.**

Weekend reporting is near-normal over the 35 days to the anchor: the Saturday factor is 1.051
and the Sunday factor 1.047, against a Monday factor of 0.922.

---

## 7. The central path, with arithmetic

### 7.1 Structure

A single national component carries an instantaneous weekly rate λ and a log growth rate r that
damps geometrically, r ← r·φ^(d/7) per block of *d* days (φ = 0.90). A block of *d* modelled days
contributes

&nbsp;&nbsp;&nbsp;&nbsp;`block = λ · (exp(r·d/7) − 1)/r · DOW(d) · HOLIDAY_CENTRAL(d) · POST_ANCHOR(h)`

and then λ ← λ·exp(r·d/7). `HALFWEEK_CALIBRATION` converts the observed weekly **total** L into
the instantaneous rate used by that integral:

```
cal  = (1 - e^(-r)) / r = (1 - e^(+0.0029724)) / (-0.0029724) = 1.0014876
λ₀   = 436.1751 / 1.0014876 = 435.5272 /week
```

### 7.2 The day-of-week term

Factors from the 35 days 2026-11-21 … 2026-12-25, renormalised to mean exactly 1 (Sunday first),
each with n = 5: **1.0473 (Sun), 0.9223 (Mon), 0.9598 (Tue), 0.9848 (Wed), 1.0661 (Thu),
0.9692 (Fri), 1.0505 (Sat)**.

All four modelled blocks are **full Monday-to-Sunday weeks** (+1's modelled part is Mon 28 Dec –
Sun 3 Jan), so the raw factor is **exactly 1.000000** at every horizon and the term drops out.
`DOW_SHRINK` is irrelevant this round; §11 confirms both extremes move nothing.

### 7.3 The resulting case path

| block | modelled days | arithmetic | **modelled cases** | + observed 26–27 Dec | **central new cases** |
|---|---|---|---|---|---|
| +1 | 7 | λ 435.527, r −0.0029724 → integral 434.880, × PA 0.95646 | 415.95 | **+140** | **555.95** |
| +2 | 7 | λ 434.234, r −0.0026752 → 433.654, × PA 0.97683 | **423.61** | — | 423.61 |
| +3 | 7 | λ 433.075, r −0.0024077 → 432.554, × PA 0.98010 | **423.94** | — | 423.94 |
| +4 | 7 | λ 432.033, r −0.0021669 → 431.565, × PA 0.98196 | **423.78** | — | 423.78 |

Against the anchor week's 435, the modelled weekly path is **−4.4 %, −2.6 %, −2.5 %, −2.6 %**.
Against the nine days actually reported since the anchor week began (19–27 December, 575 cases,
63.9/day) the +1 modelled block's 59.4/day is **−7.0 %**; against the lump-free 541 (60.1/day),
**−1.1 %**.

**Where the published medians sit.** Published medians are 556, 424, 424, 424 against the central
path 555.95, 423.61, 423.94, 423.78 — ratios 1.0001, 1.0009, 1.0001, 1.0005. Re-centring (§7.4)
makes the median *equal* the central path by construction up to simulation noise; the one-sided
artefacts therefore live entirely in the tails, not in the median. §11 confirms it: switching
every artefact off individually moves the medians by less than 0.03 %.

### 7.4 Re-centring: kept

`RECENTRE_TO_CENTRAL_PATH = True`. A3 and A4 are ratchets (a 5–8 % chance per block of a
permanent ×1.03…1.14 step with no way back), A8 and A9 are one-sided up, A2 is additive up,
while the downward artefacts A1, A6, A7, A10 and A11 are already inside LEVEL — an EWMA of weeks
that were themselves printed under strike, evacuation, access-denial and backlog conditions.
Re-centring corrects that double count; the skew survives as fatter right tails.

The raw simulated medians needed adjusting by **×1.0416, ×0.9547, ×0.9306, ×0.9107** for cases
and **×1.0298, ×0.9657, ×0.9345, ×0.9119** for deaths: the heavy downward artefacts bite hardest
on +1 (A1 0.33, A6 0.55, A7 0.55, A10 0.22, A11 0.20 all land there), so re-centring *raises* +1
and *lowers* +3 and +4, where A8's compounding exponent reaches 1.9. With it **off**, §11 shows
the +1 median would fall 3.0 % and the +4 median rise 9.7 % — a path that climbs 13 % from +1 to
+4 with no evidence behind the climb. **Re-centring stays on**, and the level of A8 is therefore
a statement about the *right tail*, not about the median.

---

## 8. Deaths

### 8.1 κ rose, by the same rule that lowered it last round

κ = confirmed deaths per confirmed case in the **same** Friday-ending block. The last twelve
blocks (newest first):

```
0.6115  0.5515  0.5837  0.6377  0.5081  0.5448  0.5251  0.5259  0.4740  0.5792  0.4411  0.4979
```

The anchor week's **0.6115** (266 deaths on 435 cases) is the highest of the last twelve. Nine
estimators, walk-forward, one block ahead, **19** scorable blocks
(`..._fit.py` → `frame["kappa"]["backtest"]`):

| estimator | rms log error | mean abs log error | bias | value now |
|---|---|---|---|---|
| **mean3** | **0.0834** | **0.0645** | +0.0070 | **0.58221** |
| mean4 | 0.0844 | 0.0644 | +0.0106 | 0.5961 |
| mean6 | 0.0868 | 0.0667 | +0.0128 | 0.5729 |
| pooled6 | 0.0883 | 0.0674 | +0.0131 | 0.5713 |
| mean2 | 0.0896 | 0.0701 | +0.0029 | 0.5815 |
| ewma(0.35) | 0.0949 | 0.0733 | +0.0048 | 0.5950 |
| all | 0.0968 | 0.0780 | +0.0047 | 0.5278 |
| mean8 | 0.0988 | 0.0802 | +0.0157 | 0.5610 |
| last | 0.1149 | 0.0900 | +0.0045 | 0.6115 |

**The selection rule is unchanged** (lowest rms log error) and now picks `mean3`:
(0.6115 + 0.5515 + 0.5837)/3 = **0.58221**, **+2.1 %** on last round's 0.57024. It also wins on
mean absolute log error, and `mean2` (0.5815) is within 0.1 % of it, so the two best estimators
of the family agree. **Every estimator's backtest bias is positive**, i.e. realised κ has run
*above* each of them, which is the same direction as §2.2's finding that published death medians
run cold. §11 prices the whole family: `all` (0.5278) moves new deaths at +4 by −9.4 %, `mean8`
by −3.6 %, `mean6`/`pooled6` by −1.6 to −1.9 %, last round's 0.57024 by −2.1 %, `mean4` by
+2.4 %, `ewma35` by +2.2 % and `last` by +5.0 %.

**The mechanism behind the high κ, unchanged.** INSP's provincial laboratory lines keep showing
samples other than first samples from living suspects testing positive far more often — North
Kivu on 27 December: **21 %** on 117 new samples, **34 %** on 38 re-samples, **36 %** on 53
samples from deaths. If detection among the living is the part that is failing, the *reported*
deaths-per-reported-case ratio sits high with no change in how lethal the disease is. That is
consistent with the community-death share sitting at 0.62–0.64 throughout.

### 8.2 The deaths leg carries its own post-anchor factor

Running the §4.2 regression on the **deaths** blocks finds the signal at h = 1 only:

| h | slope | se | t | shrink w | effective slope | factor at x = −0.23639 |
|---|---|---|---|---|---|---|
| 1 | +0.2735 | 0.1846 | +1.48 | 0.687 | 0.1878 | **0.95657** |
| 2 | +0.1161 | 0.2109 | +0.55 | 0.233 | 0.0270 | **0.99363** |
| 3 | −0.0809 | 0.2281 | −0.35 | 0.112 | −0.0090 | **1.00214** |
| 4 | +0.0871 | 0.2828 | +0.31 | 0.087 | +0.0076 | **0.99822** |

At **h = 1 the two metrics agree to within 0.01 %** (0.95657 against 0.95646) — a strong
independent check on §4.2, since the two x values (−0.1591 and −0.2364) and the two slopes were
estimated separately. Beyond h = 1 the deaths signal disappears. Carrying the *case* adjustment
into deaths through κ would impose on deaths a persistence the deaths data reject, so the deaths
leg is multiplied by **deaths-factor / cases-factor = (1.00011, 1.01720, 1.02249, 1.01656)**.
The mechanism is in the series: 63.8 % of confirmed deaths are **community deaths confirmed by
post-mortem swab**, a pipeline largely separate from living-case notification, so a dip in case
notification need not carry into death ascertainment. §11 prices switching this off: **−1.6 %**
on new deaths at +4 and −0.17 % on the +4 cumulative. `DEATHS_USE_OWN_POST_ANCHOR = True`.

### 8.3 The lag, derived from the community-death share

A community death confirmed by post-mortem swab is notified as a case **and** as a death on the
same day; only treatment-centre deaths lag. Weekly share, summed from the INSP provincial lines:

| week ending | days parsed | community | total deaths parsed | share |
|---|---|---|---|---|
| 2026-12-04 | 7 | 161 | 257 | 0.626 |
| 2026-12-11 | 6 | 143 | 232 | 0.616 |
| 2026-12-18 | 7 | 134 | 211 | 0.635 |
| **2026-12-25** | **7** | **162** | **254** | **0.638** |
| 26 Dec | 1 | 14 | 34 | 0.412 |
| 27 Dec | 1 | 16 | 25 | 0.640 |

The share has been stable at 0.62–0.64 for four fully parsed weeks. The weights are **derived**
from it, not chosen:

```
LAG_W_CURRENT = community_share + (1 - community_share) x SAME_BLOCK_CENTRE_FRACTION
              = 0.63780 + 0.36220 x 0.40 = 0.78268        LAG_W_PREV = 0.21732
```

`SAME_BLOCK_CENTRE_FRACTION = 0.40` is carried unchanged for the seventh round, so the weights
move with the data and not with a new judgement. §11 shows its extremes (0.0 and 1.0) move new
deaths at +1 by −0.5 % and +0.7 %.

### 8.4 The central death path

`deaths_h = κ · (0.78268 · weekly_h + 0.21732 · weekly_{h−1}) · days_h/7 · PA_ratio_h`, with
weekly_{−1} = **398**, the seven days 21–27 December as *notified* (50 + 69 + 47 + 71 + 55 + 47
+ 59), i.e. lump-free, consistent with §4.2; the observed 73 deaths of 26–27 December are then
added to +1.

| block | arithmetic | **modelled deaths** | + 26–27 Dec | **central new deaths** |
|---|---|---|---|---|
| +1 | 0.58221 × (0.78268×415.95 + 0.21732×398 = 412.05) × 1.00011 | 239.93 | **+73** | **312.93** |
| +2 | 0.58221 × (0.78268×423.61 + 0.21732×415.95 = 421.95) × 1.01720 | **249.89** | — | 249.89 |
| +3 | 0.58221 × (0.78268×423.94 + 0.21732×423.61 = 423.87) × 1.02249 | **252.33** | — | 252.33 |
| +4 | 0.58221 × (0.78268×423.78 + 0.21732×423.94 = 423.82) × 1.01656 | **250.84** | — | 250.84 |

Published medians 313, 250, 252, 251 are within 0.1 % of these (re-centring; §7.4). Implied
**cumulative** CFR moves 0.5047 → 0.5069 → 0.5093 → 0.5118 → **0.5141**, a drift of 0.94 points
across the window, consistent with κ = 0.582 sitting above the cumulative ratio of 0.505.
§11 prices using 432 (lump kept) as weekly_{−1}: **+1.4 %** on new deaths at +1 only.

**The deaths side checked without κ at all.** `..._fit.py` scores six projectors directly on the
deaths blocks, walk-forward, one block ahead (n = 19): `mean4` rms 0.1434 (value now 260.2),
`ewma6(0.50)` 0.1438 (**257.1**), `mean3` 0.1470 (259.0), persistence 0.1545 (266.0), `mean2`
0.1572 (245.5), `mean6` 0.1670 (255.7).

```
route 1 (kappa, +2 block):  0.58221 x 421.95 x 1.01720 = 249.9 /week
route 2 (direct):           EWMA(0.50, 6 blocks) of the DEATHS series = 257.1 /week
                                                        ratio 0.972 (-2.8%)
```

Last round the κ route sat 2.1 % below the direct route and the realised deaths came in 6.4 %
above the published median. This round the gap is 2.8 % in the same direction, and the published
+2…+4 medians (250, 252, 251) sit **inside** the projector cluster of 245.5–266.0. Without the
deaths-own post-anchor factor of §8.2 the gap would have been 4.4 %.

### 8.5 A capacity ceiling the deaths series is pressing against

The deaths count is not incidence-limited; it is swab- and burial-limited. From
`npi_summary.json` and `context_summary.json`:

* **North Kivu**: 25 Dec — 78 alerts plus 62 carried over, 65 burials, 73 bodies swabbed,
  **77 postponed**; 26 Dec — 79 burials, 65 swabbed, **76 postponed, 60 of them at Beni**;
  27 Dec — 76 burials for 76 alerts, **65 postponed, 57 at Beni**. The **Beni general referral
  hospital morgue is saturated** (36 bodies carried in report on 23 Dec) and needed national
  support to decongest.
* **Ituri**: 26 Dec — 76 alerts, 56 burials (74 %), 58 of 65 bodies swabbed; 27 Dec — 45 alerts,
  37 burials (82 %), 37 of 40 swabbed. Functioning, with 5–11 alerts postponed per day.
* **Tshopo**: 22 Dec — only 5 of 14 post-mortem swabs carried out because of family refusals, 10
  of 35 suspects sampled; 24 Dec — **87 % of validated alerts not isolated**; a forced burial
  without safe-and-dignified burial at Kabondo.
* **Ituri points of control**, 24 Dec: of six alerts, one lifeless body intercepted and **none
  swabbed**, after the burial team refused to deploy at Banase/Zunguluka for insecurity.

Two consequences, both carried in the fan rather than the median: the reported death count
**cannot run far above swab and burial capacity**, which argues against the upper reaches of the
deaths fan; and a backlog that clears can **lurch** — which is exactly what 26 December was, and
why A2 has a death leg and why the deaths fan needs an independent per-block noise term (§9.2).

### 8.6 Assessed and **not** carried: a provincial case-mix term

North Kivu prints **68.4 %** of confirmations against Ituri's **30.6 %**, and the two provinces'
cumulative case fatalities differ sharply (North Kivu 57.3 %, Ituri 47.9 % on 27 December). If
the mix keeps shifting toward the higher-fatality province, national κ should drift up. The
series supports the *direction* — the anchor week, in which North Kivu's share rose again,
printed the highest κ of the last twelve blocks — but κ has sat in 0.441–0.638 across the whole
re-weighting with no visible step at the crossover, and `mean3` already carries two-thirds of
the high recent blocks. Recorded as assessed and **rejected as a separate term**, with its cost
bounded by §8.1's sensitivity range. If it is real, this round's deaths will again run cold.

---

## 9. Dependence across horizons, and how the bands widen

All sixteen rows come from **one** simulation of 400,000 joint paths (seed 20261229). On every
path `cumulative_h = 14,001 (or 7,066) + Σ_{j≤h} new_j`; the CSV reports the marginal quantiles
of that single joint distribution. Quantiles do not add, which is why only at +1 does
`cumulative = anchor + new` quantile by quantile — and the code **constructs** the +1 cumulative
row as `anchor + the +1 new row`, so the identity is exact at all nineteen levels. The cumulative
rows are then forced to be ≥ anchor and non-decreasing across horizons at every quantile (a
no-op in practice; `..._validate.py` confirms it).

**Shared across horizons** (and so making the cumulative fan narrower than four independent
blocks would be): the national level draw and the national rate draw with its damping, the
persistent catch-ups A3/A4, the κ level draw, the A6/A7 suppression states, and the single
per-path draws of A8 and A9.
**Independent across horizons:** the per-block case process noise, the per-block death reporting
noise, the κ walk, and the per-block A1/A2/A5/A10/A11 draws.

### 9.1 The width targets are computed, not typed, and split by metric

```
target_{m,h} = sqrt( 0.50 x recent_{m,h}²  +  0.50 x all_{m,h}² ) ,  min step 0.025
```

| h | all record | recent | n (all / recent) | raw | **target** | **achieved** | achieved/target |
|---|---|---|---|---|---|---|---|
| **cases** +1 | 0.1602 | 0.0476 | 23 / 8 | 0.1182 | **0.1182** | 0.1156 | −2.2 % |
| cases +2 | 0.2265 | 0.0598 | 22 / 5 | 0.1656 | **0.1656** | 0.1733 | +4.7 % |
| cases +3 | 0.2341 | 0.0732 | 21 / 5 | 0.1734 | **0.1906** ← min step | 0.1914 | +0.4 % |
| cases +4 | 0.2696 | 0.0892 | 20 / 5 | 0.2008 | **0.2156** ← min step | 0.2128 | −1.3 % |
| **deaths** +1 | 0.1743 | 0.1102 | 23 / 8 | 0.1458 | **0.1458** | 0.1373 | −5.8 % |
| deaths +2 | 0.2448 | 0.1045 | 22 / 5 | 0.1882 | **0.1882** | 0.2003 | +6.4 % |
| deaths +3 | 0.2618 | 0.1071 | 21 / 5 | 0.2000 | **0.2132** ← min step | 0.2187 | +2.6 % |
| deaths +4 | 0.3109 | 0.1589 | 20 / 5 | 0.2469 | **0.2469** | 0.2402 | −2.7 % |

Four free scalars cannot match eight targets exactly; the worst miss is +6.4 % at deaths +2.
The deaths +1 fan lands 5.8 % below its historical target, and that is defensible rather than a
miscalibration: **two of the nine days of the +1 block are already reported** and the lag
weighting ties a further **21.7 %** of the block's death rate to a week that is also reported,
whereas the historical target was earned on +1 blocks with at most one observed day.

Against last round's fan **both fans are narrower at every horizon** — cases 0.116 / 0.173 /
0.191 / 0.213 against 0.127 / 0.189 / 0.198 / 0.222, deaths 0.137 / 0.200 / 0.219 / 0.240
against 0.154 / 0.210 / 0.230 / 0.256 — because the scored record now contains two more
well-centred rounds and `rms_recent` has fallen on both metrics.

### 9.2 Solving the scalars

Marginal log-variance is very nearly additive in its sources, so probe runs at the corners
identify each source's contribution and the target vectors are solved by grid search.

**Cases — (rate_scale, noise_scale).** The per-block process noise is bounded to
[0.40, 2.00] × the residual scale (residual sd 0.089216 ⇒ scale 1.0 at 0.0892, bounds
[0.420, 2.099]), for the same reason as last round: the named artefact stack is itself a
structured decomposition of the same week-to-week churn, so an unbounded solve can drive the
symmetric term to zero.

```
rate_scale  = 0.650  ->  sigma_rate  = 0.040 x 0.650 = 0.0260 /week
noise_scale = 1.220  ->  per-block process noise = 0.085 x 1.220 = 0.1037 /week
```

**This round the noise scale lands in the interior of its range (1.22 against a floor of 0.42),
not on the floor as last round** — with A2 re-sized smaller and more frequent, the symmetric
churn now has to carry more of the fan, which is the honest decomposition. Case fit loss 0.0030.

**Deaths — (kappa_scale, dnoise_scale).** κ churn and case churn are not independent (a block
that prints few cases mechanically prints a high κ), and deaths carry reporting noise of their
own that cases do not share (§8.5).

```
kappa_scale  = 0.250  ->  kappa common sd = 0.08344 x 0.250 = 0.0209
                          kappa walk sd   = 0.13998 x 0.250 = 0.0350
dnoise_scale = 1.465  ->  independent per-block death noise = 0.085 x 1.465 = 0.1245 /week
```

`KAPPA_SCALE_FLOOR = 0.25` is a **named judgement**. Left free the solve drives κ dispersion to
**zero** — a claim that κ is known exactly — and lets the independent death noise carry
everything (loss 0.0063). Floored at 0.40, the fraction used for the case process noise, the
deaths +1 fan comes out 8.3 % narrow (loss 0.0122). At 0.25 the κ walk survives at a quarter of
its measured one-block-ahead scale and every deaths horizon lands within 6.4 % of target (loss
0.0072). The three options and their achieved widths are in `..._sensitivity.json`.

### 9.3 Why the bands widen with horizon

(i) the rate draw integrates over more weeks; (ii) A8 adds a compounding right tail at +2…+4 and
A9 an additive one; (iii) A2 adds a right tail everywhere, largest at +2; (iv) A10 adds a left
tail, largest at +1; (v) κ's walk accumulates for deaths. The **+1 block is much the narrowest
despite being nine days long**, for three reasons that all point the same way: two of its nine
days are already reported, the lag weighting ties 21.7 % of its deaths to a week that is already
reported, and the rate draw has had least time to work. Deaths are **13–19 % wider** than cases
in log terms at every horizon, which is what the scored record shows (recent +1 rms: deaths
0.1102 against cases 0.0476).

---

## 10. The forecast

`forecasts/numbers/2026-12-29_full.csv` — 16 rows, header exactly as specified.

**Cases, new** (+1 covers **9 days**, 26 Dec – 3 Jan, of which 26–27 Dec are reported; +2…+4
cover 7 days each)

| h | date | lo90 | lo50 | **median** | hi50 | hi90 |
|---|---|---|---|---|---|---|
| +1 | 2027-01-03 | 462 | 515 | **556** | 601 | 676 |
| +2 | 2027-01-10 | 319 | 377 | **424** | 476 | 563 |
| +3 | 2027-01-17 | 312 | 373 | **424** | 484 | 585 |
| +4 | 2027-01-24 | 303 | 368 | **424** | 491 | 610 |

**Cases, cumulative**

| h | date | lo90 | lo50 | **median** | hi50 | hi90 |
|---|---|---|---|---|---|---|
| +1 | 2027-01-03 | 14,463 | 14,516 | **14,557** | 14,602 | 14,677 |
| +2 | 2027-01-10 | 14,831 | 14,918 | **14,985** | 15,058 | 15,176 |
| +3 | 2027-01-17 | 15,189 | 15,314 | **15,412** | 15,522 | 15,701 |
| +4 | 2027-01-24 | 15,533 | 15,701 | **15,839** | 15,996 | 16,261 |

**Deaths, new**

| h | date | lo90 | lo50 | **median** | hi50 | hi90 |
|---|---|---|---|---|---|---|
| +1 | 2027-01-03 | 251 | 286 | **313** | 344 | 395 |
| +2 | 2027-01-10 | 179 | 218 | **250** | 286 | 347 |
| +3 | 2027-01-17 | 177 | 218 | **252** | 293 | 363 |
| +4 | 2027-01-24 | 170 | 214 | **251** | 296 | 376 |

**Deaths, cumulative**

| h | date | lo90 | lo50 | **median** | hi50 | hi90 |
|---|---|---|---|---|---|---|
| +1 | 2027-01-03 | 7,317 | 7,352 | **7,379** | 7,410 | 7,461 |
| +2 | 2027-01-10 | 7,529 | 7,587 | **7,632** | 7,682 | 7,764 |
| +3 | 2027-01-17 | 7,740 | 7,823 | **7,888** | 7,961 | 8,080 |
| +4 | 2027-01-24 | 7,942 | 8,053 | **8,142** | 8,243 | 8,412 |

Implied cumulative CFR along the median path: 0.5047 (anchor) → 0.5069 → 0.5093 → 0.5118 →
0.5141.

### 10.1 Revision against the 2026-12-22 round, on the three dates both cover

| date | | 2026-12-22 round | this round | change |
|---|---|---|---|---|
| 2027-01-03 | cumulative cases | 14,554 | **14,557** | **+3 (+0.02 %)** |
| | cumulative deaths | 7,365 | **7,379** | **+14 (+0.19 %)** |
| | new cases, weekly-equivalent | 425.0 | **432.4** | +1.7 % |
| | new deaths, weekly-equivalent | 243.0 | **243.4** | +0.2 % |
| 2027-01-10 | cumulative cases | 14,989 | **14,985** | **−4 (−0.03 %)** |
| | cumulative deaths | 7,612 | **7,632** | **+20 (+0.26 %)** |
| | new cases (7 days) | 425 | **424** | −0.2 % |
| | new deaths (7 days) | 242 | **250** | +3.3 % |
| 2027-01-17 | cumulative cases | 15,423 | **15,412** | **−11 (−0.07 %)** |
| | cumulative deaths | 7,859 | **7,888** | **+29 (+0.37 %)** |
| | new cases (7 days) | 424 | **424** | 0.0 % |
| | new deaths (7 days) | 242 | **252** | +4.1 % |

This is the smallest revision of any round in this series, which is what should happen when the
previous round's +1 lands inside its 50 % interval. Decomposing the deaths revision: **+2.1 %**
from κ (0.57024 → 0.58221) and **+1.7 to +2.2 %** from the deaths-own post-anchor factor (§8.2),
partly offset by the case-level adjustment flowing through. Decomposing the case revision: the
EWMA level rose (427.4 → 436.2, **+2.0 %**) and the post-anchor adjustment took almost exactly
that much back out (**−1.8 % to −2.3 %** at +2…+4).

---

## 11. Sensitivity — how far the answer moves under each alternative judgement

`..._sensitivity.py` re-runs the central path and a 60,000-path simulation under 50
alternatives. Full table in `..._sensitivity.json`; the rows that matter:

| alternative | cum cases +4 | cum deaths +4 | new cases +1 | new deaths +4 | 5th pct cases +1 |
|---|---|---|---|---|---|
| **post-anchor x from the CUMULATIVE delta (lump kept in the signal)** | +0.51 % | +0.11 % | **+6.05 %** | +0.22 % | +5.71 % |
| **post-anchor adjustment OFF (ignore the two observed days for the level)** | +0.29 % | +0.14 % | **+3.41 %** | +0.22 % | +3.21 % |
| post-anchor extra shrink 0.50 | +0.14 % | +0.07 % | +1.68 % | +0.11 % | +1.58 % |
| deaths do **not** get their own post-anchor factor | +0.00 % | −0.17 % | +0.00 % | **−1.63 %** | +0.00 % |
| **26–27 Dec not used as observed days** | −0.11 % | −0.03 % | **−3.32 %** | −0.07 % | **−10.60 %** |
| prev-week for the deaths lag = 432 (lump kept) | +0.00 % | +0.05 % | +0.00 % | +0.00 % | +0.00 % |
| **κ = `all` (0.5278)** | +0.00 % | −1.15 % | +0.00 % | **−9.35 %** | +0.00 % |
| **κ = `last` (0.6115)** | +0.00 % | +0.62 % | +0.00 % | **+5.03 %** | +0.00 % |
| κ = `mean4` (0.5961) | +0.00 % | +0.29 % | +0.00 % | +2.38 % | +0.00 % |
| κ = last round's 0.57024 | +0.00 % | −0.25 % | +0.00 % | −2.06 % | +0.00 % |
| κ = `mean6` / `pooled6` (0.573 / 0.571) | +0.00 % | −0.20 / −0.23 % | +0.00 % | −1.60 / −1.87 % | +0.00 % |
| **level = 10-block mean (458.6)** | +0.55 % | +0.60 % | +3.85 % | +5.14 % | +3.62 % |
| **level = 14-day pace (421.5)** | −0.36 % | −0.39 % | −2.52 % | −3.36 % | −2.37 % |
| level = anchor block (435.0) | −0.03 % | −0.03 % | −0.20 % | −0.27 % | −0.20 % |
| `RATE_SHRINK` = 0.00 (the backtest's winner) | +0.07 % | +0.08 % | +0.22 % | +1.02 % | +0.21 % |
| `RATE_SHRINK` = 1.00 (full extrapolation) | −0.41 % | −0.44 % | −1.25 % | −5.58 % | −1.17 % |
| **re-centring OFF** | +0.48 % | +0.53 % | −3.01 % | **+9.49 %** | −2.81 % |
| holiday dip imposed centrally | −0.08 % | −0.09 % | −1.50 % | +0.00 % | −1.40 % |
| `SAME_BLOCK_CENTRE_FRACTION` 0.0 ↔ 1.0 | ±0.00 % | −0.03/+0.06 % | ±0.00 % | +0.01/−0.01 % | ±0.00 % |
| `DAMP_PHI` 0.70 ↔ 1.00 | ±0.01 % | ±0.01 % | ±0.00 % | +0.19/−0.11 % | ±0.00 % |
| `DOW_SHRINK` 0.0 ↔ 1.0 | 0 | 0 | 0 | 0 | 0 |

With re-centring on, **no individual artefact moves a median by more than 0.03 %**; they move the
tails. The largest tail effects are **A8** (off: −6.2 % on the +4 95th percentile for cases and
−5.2 % for deaths), **A2 at last round's sizing** (+3.8 % / +2.9 % on the same two), **A1** (off:
+1.5 % on the +1 5th percentile), **A5** (off: +1.2 % on the +1 5th percentile), and **A3** (off:
−0.7 % on the +4 95th percentile).

**The three load-bearing judgements of this round, in order:**
1. **How the two observed days are read** — the span from "believe the cumulative delta" to
   "ignore them for the level" is **9.4 %** on the +1 case median. The published choice
   (notified pace, lump stripped, shrunken regression) sits at the bottom of that span. It rests
   on the §1.3 census: the 26 December divergence is the largest in 135 reporting days.
2. **κ** — the defensible family spans −9.4 % to +5.0 % on the +4 weekly deaths. The rule picks
   `mean3`, which is within 0.1 % of the second-best estimator and whose two routes (§8.4) agree
   to 2.8 %.
3. **The level** — the 14-day pace (421.5) against the 10-block mean (458.6) is an 8.8 % span,
   moving the +1 median by −2.5 % to +3.9 %. The published level is the EWMA, 436.2, near the
   bottom of the cluster.

---

## 12. Where the data were too thin for a defensible forecast

* **The post-anchor regression rests on 19 observations and an r² of 0.29.** Its slope at h = 1
  is 2.6 standard errors from zero, which is why 87 % of it is used; by h = 4 it is 1.1 standard
  errors and only 56 % is used. The whole construction is a shrunken reading of **two days**.
  §11 prices both extremes and a reader who rejects it should read the +1 median ~3 % higher.
* **The lump decision is a judgement about one event.** The evidence for stripping it (13
  divergences in 135 days, only one other ≥ 10, and the provincial lines locating this one
  entirely in North Kivu's backlogged pipeline) is strong but it is still a single call worth
  6 % on the +1 median.
* **Kisanga is unquantified.** INSP records "more than 30 community deaths" and an announced
  confirmation on an island of Kisangani, **with no case count communicated** and with Tshopo's
  published table still carrying no new confirmed case. It could enter the national series as a
  lump of tens of cases and deaths at any point in the window, or never as a distinct event. It
  is carried in A2 and A9 and **not** in the median, because there is no number to carry.
* **The laboratory route to the level is still dead.** INSP last published a national sample
  denominator on 30 November 2026. The provincial route is not a substitute: Haut-Uélé reports
  from 3 of 13 laboratories on tables that do not reconcile, Bas-Uélé's samples are half
  non-conforming, and Ituri and North Kivu publish positivity on new samples, re-samples and
  virological follow-ups with inconsistent denominators. **The level rests on the case series
  alone.** What the provincial lines *do* say is used qualitatively in §3.2.
* **The provincial decomposition is not used to project.** It does not close against the
  national series (431 of 435 in the anchor week), deaths by province are published only
  intermittently, and the two-day Ituri move is two days. It is used only to weight A6, A7 and
  A11, to locate the 26 December lump, and to inform the §3.2 reading.
* **The deaths lag is parsed from four fully covered weeks.** The community-death share is
  stable across them (0.616–0.638), but the parse recovers 254 of the anchor week's 266 deaths,
  so the share is good to about two points. Sensitivity is negligible (§8.3).
* **Mobility data: read, not used.** `data/raw/bdbv2026_mobility_data/` is unchanged since
  July — manifest `checked_at` 2026-07-27, IDP weekly matrices ending 2025-12-22, Flowminder
  relocations to 2026-04, cohort short-trip windows ending 2026-06-08, OSRM a single static
  routing run dated 2026-03. None of it is dated inside the forecast window and none of it can
  inform a four-week forecast of *reported* national counts. Recorded as read and rejected.
* **Uganda: read, not used.** `data/processed/uganda/` ends 2026-07-28 at 20 confirmed cases and
  2 deaths. This forecast is DRC-only.
* **Whether INSP publishes normally over New Year is unknown.** Nothing in the repository or in
  a bounded web search addresses it. Christmas and Boxing Day were both published (the latter a
  day late). It is carried in A5 and A10, in the tails.

---

## 13. Self-check

`..._validate.py` re-derives everything from `data/processed/DRC_numerical_data_daily.csv`,
`..._metadata.json`, `spread_summary.json` and the published CSV, not from the model's own
objects. All checks pass:

| check | result |
|---|---|
| anchor re-derived from the series = 2026-12-25, cases 14,001, deaths 7,066 | **PASS** |
| 26 Dec cumulative recovered = 14,082 / 7,114 and 27 Dec = 14,141 / 7,139 | **PASS** |
| metadata grid for 27 Dec = 59 / 26 (the day's NEW values), matching the spread summary | **PASS** |
| observed 2-day contribution to +1 = 140 cases / 73 deaths | **PASS** |
| header matches the specification exactly | **PASS** |
| 16 rows; metric × type × horizon gives 16 distinct keys | **PASS** |
| horizon dates = the first four Sundays strictly after 2026-12-29 (3, 10, 17, 24 Jan) | **PASS** |
| `days_from_anchor` = 9, 16, 23, 30 | **PASS** |
| `country` = DRC, `forecast_date` = 2026-12-29, `anchor_date` = 2026-12-25 on every row | **PASS** |
| all 19 quantiles non-negative integers, ascending lo90 ≤ … ≤ median ≤ … ≤ hi90 on all 16 rows | **PASS** |
| `+1` cumulative = anchor + `+1` new at all 19 levels, both metrics | **PASS** |
| cumulative ≥ anchor and non-decreasing across horizons at every quantile | **PASS** |
| `new` covers the 9-day bridging interval at +1 and 7 days at +2…+4 | **PASS** |
| implied cumulative CFR stays in 0.45–0.55 (0.5069, 0.5093, 0.5118, 0.5141) | **PASS** |

Every published number traces to the method: the medians are the central path of §7.3 and §8.4
(re-centred, §7.4), the fans are the calibrated simulation of §9, the level is the arithmetic of
§4.2, the rate is §4.1, the post-anchor factors are the regression table of §4.2 and §8.2, κ is
the backtest of §8.1, the artefact stack is §6, and the 140 cases and 73 deaths of 26–27
December are the in-repo reconciliation of §1.2.
