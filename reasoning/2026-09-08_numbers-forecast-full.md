# Four-week-ahead numbers forecast — 2026 Bundibugyo virus disease outbreak (DR Congo, Uganda)

- **forecast_date:** 2026-09-08 (run context; Tuesday)
- **Output CSV:** `/home/user/Ebola-Forecast-Claude-all-data-Full/forecasts/numbers/2026-09-08_full.csv` (32 rows = 16 per country)
- **Evidence / diagnostics script:** `/home/user/Ebola-Forecast-Claude-all-data-Full/reasoning/2026-09-08_numbers-forecast-full_fit.py` — rebuilds both series from in-repo files only, reconciles the DRC series against the INSP SitRep narration, parses the provincial laboratory record, and writes `2026-09-08_numbers-forecast-full_frame.json`
- **Model script:** `/home/user/Ebola-Forecast-Claude-all-data-Full/reasoning/2026-09-08_numbers-forecast-full_model.py` — seed 20260908, 200,000 draws; prints `self-check: PASS`
- **Independent validator:** `/home/user/Ebola-Forecast-Claude-all-data-Full/reasoning/2026-09-08_numbers-forecast-full_validate.py` — re-reads the written CSV and re-derives both anchors and the horizon dates from the repository without importing the other two scripts; prints `VALIDATION PASS`
- **Basis:** reported **laboratory-confirmed** cases and **confirmed deaths** (deaths among confirmed cases). Suspected and probable cases, and suspected deaths, are excluded throughout.
- **Prior:** `reasoning/2026-09-01_numbers-forecast-full.md` and `forecasts/numbers/2026-09-01_full.csv`. Used as a prior only; §9 records how it scored and what changed.

This forecast covers reported **counts** only. It is not a forecast of curve-shape change, of geographic spillover, or of under-ascertainment.

**Headline: the two-week decline is over. The national curve is now a seven-week plateau whose composition is changing — Ituri falling slowly, North Kivu surging.** On day-of-week-balanced 7-day blocks ending at the anchor the last seven weeks read **584, 548, 546, 651, 569, 527, 563** — no trend at all (log-linear slope −2.9 cases/week), and the most recent week is **+6.8%** on the one before. The composition test is decisive: Ituri fell 365 → 354 (−3.0%) on **flat laboratory volume** (291 → 298 samples/day) and 17.3% positivity, Haut-Uélé fell 43 → 33 on **19% more** testing, while **North Kivu rose 114 → 172 (+50.9%) on 17% *fewer* samples, its positivity doubling from 9.1% to 18.1% (+9.0 percentage points)**. That crosses the 5-point positivity threshold the in-repo framework requires before positivity may be read as transmission, and it is the opposite of a detection artefact. Deaths did not follow: 269 → 264, because Ituri is now finding more living cases (deceased-at-confirmation 34.6% → 28.1%) and because post-mortem swabbing is failing more often. The central path is therefore a **plateau, not a turn** — median reported new confirmed cases **635 (8 days), 574, 580, 590** against 563 observed in the anchor week — with the bands widened on both sides because a two-component curve with one component growing and one shrinking is the hardest shape to forecast.

---

## 1. Countries in scope

| Country | Status at forecast_date | Included? | Basis (in-repo) |
|---|---|---|---|
| **DR Congo** | **Active.** `status: active`, `last_confirmed_case_date: 2026-09-05`. Six affected provinces; **61 of the 151 health zones** (40.4%) and 246 of 3,104 health areas (7.9%) — Ituri 28/36, North Kivu **16/34**, Haut-Uélé 6/13, Tshopo 7/23, South Kivu 1/34, Bas-Uélé 3/11. One newly affected health zone in the anchor week: **Kayna (North Kivu), 4 September**. Ituri's share of new cases has fallen to **59.8%** while North Kivu's has risen to **37.8%**. | **Yes** | `data/spread-summaries/spread_summary.json` (DRC country record, INSP SitReps n°100–n°114) |
| **Uganda** | **Closed.** `status: ended`, `last_confirmed_case_date: 2026-06-21` — **79 days** before forecast_date. MoH declared the outbreak over 28 July 2026; WHO ESR 15 (data as of 23 August) records 38 consecutive days with no case and status "controlled". 0 active contacts, 0 admissions, 18 recoveries. Dashboard "Updated 42 days ago". | **Yes, as a closed chain with a live re-importation hazard** | `data/spread-summaries/spread_summary.json` (Uganda record); `data/processed/uganda/*.csv` and `numerical_data_uganda_metadata.json` |

Uganda is retained because the launching brief asks for it and because a re-importation would appear in Uganda's *reported confirmed* series inside the horizon; WHO's modelled outputs (IHR Emergency Committee report of 28 August, `flexible_summary.json` entry 155) still name Uganda first among reintroduction risks. Its medians are 0 new cases and 0 new deaths at every horizon, with non-zero upper bounds (§7). **On a strict "active/ongoing transmission" test Uganda drops out** — that judgement is recorded rather than buried, and it is unchanged from last week.

Excluded: **France** and **Germany** (imported / medevac cases in high-level isolation, no autochthonous transmission; `spread_summary.json` records France `ended 2026-06-24`). **South Kivu** stays inside the DRC national total but reported **zero** confirmed cases in all seven days of the anchor week and transmitted no alert data at all on 5 September; Miti-Murhesa passed 91 days without a confirmed case on 31 August. It is nevertheless not dormant on the care side — five new admissions and 16 suspected patients in isolation on 4 September.

---

## 2. Anchors

| Country | anchor_date | Cum. confirmed cases | Cum. confirmed deaths | Cum. CFR |
|---|---|---|---|---|
| **DRC** | **2026-09-05** (Saturday) | **6,604** | **3,175** | **48.08%** |
| **Uganda** | **2026-07-28** (Tuesday) | **20** | **2** | 10.0% |

### 2.1 DRC provenance — the delivered CSV is clean this week

Unlike the last four runs, `data/processed/DRC_numerical_data_daily.csv` needs **no repairs at all** in the recent window. `DRC_numerical_data_daily_metadata.json` shows the mirrored `INRB-UMIE/BDBV2026-Data` CSVs downloaded this run (`downloaded_this_run: true`) with `latest_date 2026-09-05`, `latest_value 6604` for confirmed cases and `3175` for confirmed deaths, from `https://raw.githubusercontent.com/INRB-UMIE/BDBV2026-Data/main/data/insp_sitrep/processed/`. The `insp_fallback` block was invoked for 2026-09-05 but returned no values (`values: {}`), pointing at `https://insp.cd/sitrep-n114-mvebdb-06-09-2026/` (PDF `https://insp.cd/wp-content/uploads/2026/09/SitRep_MVEBDB_114_05_09_2026.pdf`, report number 114); the GitHub mirror supplied the row instead. **The twelve column-scramble repairs the previous run had to make have been fixed upstream** — 2026-08-21 now reads 5,458/2,606, 2026-08-23 reads 5,584/2,680, 2026-08-25 reads 5,713/**2,744**, 2026-08-30 reads 6,100/2,950, exactly the values the previous run reconstructed by hand.

**Every one of the last fourteen report-days reconciles to the unit against the INSP narration** quoted in `spread_summary.json` (`..._fit.py` prints the table; `mismatches in last 14 days: 0`):

| data day | sitrep | cum cases | cum deaths | Δ cases | INSP narrated new cases | Δ deaths | INSP narrated deaths of the day |
|---|---|---|---|---|---|---|---|
| 2026-08-30 | n°108 | 6,100 | 2,950 | 59 | **59** | 39 | 19 community + 20 CTE = **39** |
| 2026-08-31 | n°109 | 6,186 | 3,007 | 86 | **86** | 57 | 43 + 14 = **57** |
| 2026-09-01 | n°110 | 6,250 | 3,039 | 64 | **64** | 32 | 25 + 7 = **32** |
| 2026-09-02 | n°111 | 6,342 | 3,072 | 92 | **92** | 33 | 24 + 9 = **33** |
| 2026-09-03 | n°112 | 6,436 | 3,095 | 94 | **94** | 23 | 17 + 6 = **23** |
| 2026-09-04 | n°113 | 6,522 | 3,134 | 86 | **86** | 39 | 30 + 9 = **39** |
| **2026-09-05 (n°114, anchor)** | n°114 | **6,604** | **3,175** | **82** | **82** | **41** | 32 + 9 = **41** |

There are **106 usable report-days, 2026-05-14 → 2026-09-05, with no non-monotone pair**; the only gaps in the last 45 days are 2026-07-27→07-30 (3 days) and 2026-08-04→08-06 (2 days), both spread evenly before differencing and both a month behind the anchor, so they do not touch any window used below.

**Three independent corroborations of the reconstruction.**
1. **WHO's weekly external situation report 15**, data as of 23 August 2026, states 5,584 cumulative confirmed cases and 2,680 confirmed deaths, with **563 new confirmed cases and 302 new confirmed deaths since report 14**. On this reconstruction the Sunday week ending 23 August is **563 cases and 302 deaths** — both to the unit (`spread_summary.json`, DRC record).
2. **WHO ESR 14's** own quantification of the highest weekly total, 567 cases / 296 deaths (`effectiveness_summary.json` entry 16), matches the Sunday week 20–26 July on this reconstruction after removing the 22 July harmonisation lump.
3. Congolese outlets independently carry the same daily pairs: `other_findings_summary.json` entry 47 records Actualite.cd, Congo Quotidien (both 6 September) and RFI via allAfrica (5 September) all giving **6,342 cases and 3,072 deaths for 2 September**, and Congo Quotidien (2 September) giving **6,186 / 3,007 for 31 August** — while noting that AP wire copy published on 2 September was still carrying the 31 August pair, i.e. running about two days behind. **The national bulletin, not the wire, is the authority**, which is why the anchor is INSP n°114.

### 2.2 Uganda provenance

`data/processed/uganda/numerical_data_uganda_numerical_values.csv`, row `2026-07-28`: `cumulative_confirmed_cases 20`, `cumulative_deaths 2`, `active_contacts_under_follow_up 0`, `contacts_completed_21_day_follow_up 821` of `contacts_listed_all_time 831`, `recoveries 18`, `current_admissions 0`, `imported_cases 15`, `local_cases 5`, `total_persons_tested 3,525`. `numerical_data_uganda_metadata.json` gives `dashboard_as_of_date 2026-07-28` with `dashboard_updated_relative "Updated 42 days ago"` — the dashboard has not moved since the end-of-outbreak declaration and holds only two snapshot rows. `numerical_data_uganda_cases.csv` shows the last new confirmed case on **2026-06-21** (19 → 20) and 37 subsequent reported days of zero; **11.3 weeks** of zeros to forecast_date. WHO's 21 cases / 3 deaths includes one probable case and death; on the confirmed basis the anchor is **20 / 2**.

---

## 3. Horizons

Week-endings for this outbreak are **Sundays**, verified in-repo three ways: WHO's weekly external situation reports carry "data as of" 26 July, 2 August, 9 August, 16 August and **23 August** 2026, all Sundays exactly seven days apart; WHO ESR 15's 563/302 increment matches the Sunday week 17–23 August on the reconstruction to the unit (§2.1); and INSP's notification-week epidemic curve runs on ISO weeks. The next four Sunday week-endings **on or after** forecast_date 2026-09-08 (2026-09-06 falls *before* it and is therefore not a horizon):

| horizon | horizon_date | weekday | DRC days_from_anchor | block length | Uganda days_from_anchor |
|---|---|---|---|---|---|
| +1 | 2026-09-13 | Sunday | 8 | **8 days** | 47 |
| +2 | 2026-09-20 | Sunday | 15 | 7 days | 54 |
| +3 | 2026-09-27 | Sunday | 22 | 7 days | 61 |
| +4 | 2026-10-04 | Sunday | 29 | 7 days | 68 |

`+0` is the anchor date, so `cumulative = anchor + running sum of the block-new medians` holds exactly for both countries and both metrics (enforced in the model and re-checked by the validator). **The DRC anchor is a Saturday, so the +1 block is 8 days, not 7.** Every rate quoted below is therefore a *weekly-equivalent* rate, and the +1 `new` row is an 8-day increment (its weekly equivalent is 635 ÷ 8/7 = **556**, i.e. 1.3% *below* the anchor week — the validator prints this). Blocks +2…+4 are clean 7-day Sunday weeks. The anchor's own day, Saturday, carries a day-of-week multiplier of 1.032, essentially neutral, so no anchor-day truncation correction is applied (§4.2).

---

## 4. Reporting artefacts identified, and how each is handled

1. **The 22 July 2026 provincial-database harmonisation** (treatment unchanged). `context_summary.json`: INSP integrated the harmonised Ituri and North Kivu provincial databases, raising cumulative confirmed cases 2,536 → 2,905 and confirmed deaths 1,033 → 1,269 in a single day, footnoting that the increases *"do not reflect only the notifications of the last 24 hours"*; WHO quantified the batch component as **272 cases and 174 deaths**. → Removed from every trend fit ("organic"), validated by the WHO 567/296 weekly pair. The anchor keeps the full reported 6,604 / 3,175, because the forecast target is the reported series.
2. **No anchor-day truncation correction.** On 5 September Ituri received and analysed **292 samples** against a 31 Aug–5 Sep mean of 298 and a 26–30 Aug mean of 291; Haut-Uélé analysed only 8 (its thinnest day of the period) and North Kivu 96 (its thinnest). North Kivu's low denominator on the anchor day is a *downward* pressure on the anchor level, so if anything the anchor slightly understates. No uplift is applied; the effect is absorbed in the level uncertainty.
3. **Right-truncation and continuing one-sided upward harmonisation.** Ituri treatment-centre deaths carried as "to be allocated" by health zone grew **329 (30 Aug) → 339 (31) → 354 (3 Sep) → 361 (4) → 366 (5)**; these are already inside the national total but their health-zone attribution is pending, and Africa CDC repeats its call for "unventilated"/pending data to be reconciled quickly on the data of 29, 30 and 31 August. Seven weeks have now passed since the last batch integration. → Modelled as a recurring **stochastic lump**, P = **0.11 per week** (from 0.13), size lognormal median 80, log-sd 0.85 (5–95% ≈ 19–330), death share U(0.45, 0.75), plus a **death-only** harmonisation P = 0.16 per week, lognormal median 12. Strictly one-sided upward.
4. **Suppression: reporting completeness is uneven and a new payment-strike mechanism has appeared.** Point-of-entry reporting completeness ran **76.3% (31 Aug), 79.1% (1 Sep), 82.8% (2 Sep)**; South Kivu stayed at 55.5% throughout and transmitted no alert data at all on 5 September; Bas-Uélé published no completeness indicator on 2, 3 and 5 September and transmitted no point-of-entry report at all on 4 September; **only 1 of Ituri's 11 strategic crossings (9.1%) operated without interruption on every day of the week**, with the Avakubi point of control non-functional for security reasons and **up to eight Ituri control points (Nzebi, Frigo, Galay, Pont Ituri, Makoko 2, Mabakese, Bey, Foner Mambasa) on strike for want of payment on 2 September**; North Kivu's infection-prevention reporting covered only 7 of its 15 health zones (46%) on 5 September; alert verification fell to 84.4% (3 Sep) and 84.1% (5 Sep). → Modelled as a **suppression** event, P = 0.20 per week, multiplier U(0.72, 0.94) on that block's notifications (last run U(0.70, 0.93)), 55% of the suppressed count recovered in the following block.
5. **A new upside artefact: North Kivu capacity release.** North Kivu's treatment and transit centres ran at **128.6% (31 Aug), 105.5% (1 Sep), 118.6% (2 Sep), 102.7% (3 Sep), 107.7% (4 Sep), 115.0% (5 Sep)** of the province's 220 beds, and on 3 September INSP records that **more than half its patients (51.7%) were being cared for in facilities that are not standards-compliant**. Saturation suppresses admissions and therefore confirmations. Construction is under way at the Matanda hospital treatment centre and the Musienene general referral hospital transit centre, and ground for a further Musienene centre was prospected on 2 September. → Modelled as **P = 0.15 per block of a U(1.03, 1.15) uplift on the North Kivu component**, one-sided upward, never given back.
6. **A new downside artefact: a North Kivu first-detection catch-up that will not repeat.** Three North Kivu health zones were affected for the first time inside the anchor fortnight — Biena and Manguredjipa (26 August) and **Kayna (4 September)** — and first detections in a new zone routinely carry a backlog of already-infected people. → Modelled as **P = 0.30 that the North Kivu anchor level is discounted by U(0.80, 0.97)**, which lowers the central path by about 1% and materially fattens the lower tail.
7. **Day-of-week effects.** Over the last 35 days the organic notified-case multipliers are Mon 0.936, Tue 1.078, Wed 1.048, Thu 0.940, Fri 1.118, Sat 1.032, **Sun 0.848**. All the block estimators in §5 are 7-day windows and therefore day-of-week balanced by construction; the log-linear panels in §5.3 are day-of-week adjusted before fitting.
8. **Persistent internal inconsistencies** (widen the intervals, not correctable). The national contact denominator swings **25,560 → 18,784 → 20,711 → 24,497 → 25,500 → 23,880** across six consecutive days; Africa CDC still heads its briefs "read the contact follow-up rate with caution"; `other_findings_summary.json` entry 0 records four different published contact-tracing coverage figures for the same period on different denominators; entry 47 records wire copy running two days behind national reporting.

---

## 5. DRC — the growth read, with arithmetic

All figures come from `2026-09-08_numbers-forecast-full_fit.py` on the reconciled series, with the 22 July lump removed and multi-day gaps spread evenly ("organic").

### 5.1 Anchor-aligned 7-day blocks — the primary estimator

Because the anchor is a Saturday, the primary estimator is the sequence of **non-overlapping 7-day blocks ending at the anchor**. Each is day-of-week balanced, so the comparison is clean.

| Block ending | Organic new cases | Organic new deaths | case ratio | κ = D/C |
|---|---|---|---|---|
| 2026-07-25 | 584 | 301 | — | 0.515 |
| 2026-08-01 | 548 | 252 | 0.938 | 0.460 |
| 2026-08-08 | 546 | 303 | 0.996 | 0.555 |
| 2026-08-15 | 651 | 365 | 1.192 | 0.561 |
| 2026-08-22 | 569 | 317 | 0.874 | 0.557 |
| 2026-08-29 | 527 | 269 | 0.926 | 0.510 |
| **2026-09-05 (anchor)** | **563** | **264** | **1.068** | **0.469** |

`sd(log weekly case ratio) = 0.113` over the six ratios. Mean log ratio over the **last week = +0.0661 (×1.068)**, over the **last two weeks = −0.0053 (×0.995)**, over the **last three weeks = −0.0484 (×0.953)`.

Fitting a straight line to the seven block totals gives a slope of **−2.9 cases per week** on a mean of 570 — statistically indistinguishable from flat. **The mature phase of this outbreak has been a plateau at 527–651 confirmed cases a week for seven consecutive weeks.**

The Sunday-grid view says the same thing with different arithmetic: Sunday weeks ending 16, 23 and 30 August were **640, 563, 516**, and the six days 31 August – 5 September then produced **504** cases, i.e. 84.0/day against the previous week's 73.7/day. Corrected for the missing Sunday (multiplier 0.848), 504 ÷ 0.878 = **574 week-equivalent**. Both grids agree: last week was up 7–11%.

Rolling 7-day organic case totals, windows ending 9 August → 5 September:
`579 575 593 619 607 634 651 640 656 642 625 648 615 569 563 551 505 504 488 487 527 516 530 537 548 573 577 563`
and deaths:
`304 310 327 340 327 356 365 367 359 348 332 343 334 317 302 295 268 270 267 256 269 270 292 295 286 271 272 264`

**Read.** The rolling case total peaked at 656 on 17 August, bottomed at **487 on 28 August** (−25.8%), and has climbed back to **563** — recovering three-quarters of the fall. The rolling death total peaked at 367 on 16 August, bottomed at 256 on 28 August, rose to 295 on 1 September and has since fallen back to **264**. **Cases turned up; deaths did not.** That divergence is the second key fact of this run and is dealt with in §5.6.

### 5.2 The rise is real, and it is entirely North Kivu — the denominator test

The threshold framework in `flexible_summary.json` entry 71 (Preprints.org, 3 August 2026, `https://doi.org/10.20944/preprints202608.0100.v1`) asks for a 5-percentage-point positivity change or a 20% volume change before positivity may be read as transmission. Applied province by province to the INSP daily laboratory record parsed out of `npi_summary.json` (`..._fit.py` prints the table):

| Province | 26–30 Aug (5 reported days) | 31 Aug – 5 Sep (6 reported days) | volume change | positivity change |
|---|---|---|---|---|
| **Ituri** | 266 / 1,455 = **18.3%**, 291.0 samples/day | 310 / 1,789 = **17.3%**, 298.2/day | **+2.5%** | **−0.95 pp** |
| **North Kivu** | 83 / 911 = **9.1%**, 182.2/day | 164 / 905 = **18.1%**, 150.8/day | **−17.2%** | **+9.01 pp** |
| **Haut-Uélé** | 33 / 103 = **32.0%**, 20.6/day | 27 / 147 = **18.4%**, 24.5/day | **+18.9%** | **−13.67 pp** |

**North Kivu crosses the positivity threshold and does not cross the volume threshold.** Its positivity doubled while its testing volume *fell* 17%. Under the in-repo framework that is a readable transmission signal, and it is the strongest single-province signal this outbreak has produced in either direction. Ituri crosses neither threshold — flat volume, flat positivity, a slowly declining count. Haut-Uélé's volume change (+18.9%) is just under the threshold but its positivity fell 13.7 points, so its decline is also real rather than a testing artefact.

### 5.3 Provincial decomposition — the sub-epidemic structure

| Province | week to 22 Aug | week to 29 Aug | **week to 5 Sep (anchor)** | week-on-week |
|---|---|---|---|---|
| Ituri | 413 | 365 | **354** | **−3.0%** |
| North Kivu | 118 | 114 | **172** | **+50.9%** |
| Haut-Uélé | 34 | 43 | **33** | **−23.3%** |
| Tshopo | 1 | 4 | 3 | — |
| Bas-Uélé | 1 | 1 | 1 | — |
| South Kivu | 0 | 0 | 0 | — |
| **total** | **567** | **527** | **563** | **+6.8%** |

North Kivu's +58 more than accounts for the national +36. INSP's own key messages track the shift: North Kivu is **26.6% of new cases on 3 September, 36.0% on 4 September, 37.8% on 5 September**, against Ituri falling from 63.8% to 59.8%; and North Kivu's affected health zones went 13/34 (23 Aug) → 15/34 (26 Aug) → **16/34 (4 Sep, Kayna)**.

This is what motivates the model structure. Chowell, Tariq & Hyman's sub-epidemic wave framework (**BMC Medicine 2019;17:164**, `https://doi.org/10.1186/s12916-019-1406-6`) is built on exactly this premise — *"the observed coarse-scale incidence can be decomposed into overlapping sub-epidemics at finer scales"* — and supports plateaus and resurgence, not just single peaks. On the 2018–19 DRC Ebola data it beat single-curve models on every metric at 2–5 weeks ahead (5-week-ahead mean interval score 207.1 versus 338.6 for Richards and 874.3 for logistic; 95% PI coverage 68.9% versus 43.3% and 5.6%). **A single national growth rate cannot represent a curve in which the largest component is shrinking and the second-largest is growing 50% a week; the national rate would be an average of two things that are not the same thing.**

### 5.4 Log-linear fits of the daily organic notification rate (windows end at the anchor)

| Window | cases r/wk (raw) | cases r/wk (**DOW-adj**) | fitted weekly level (adj) | deaths r/wk (adj) | deaths level |
|---|---|---|---|---|---|
| 7 d | +0.343 | **+0.142** | 593 | −0.436 | 213 |
| 10 d | +0.120 | **+0.071** | 583 | −0.218 | 229 |
| 14 d | +0.134 | **+0.084** | 584 | −0.072 | 245 |
| 21 d | +0.010 | **−0.012** | 539 | −0.121 | 234 |
| 28 d | −0.035 | **−0.047** | 519 | −0.126 | 232 |

Every case window from 7 to 14 days is positive; the 21- and 28-day windows are marginally negative. The mean of the three windows long enough to contain more than one reporting cycle (14/21/28 d) is **+0.008/week** — flat. Every death window is negative. **The case and death panels now disagree in sign at every window length**, which is the sharpest statement of the problem this run has to solve.

### 5.5 Central projection

Damped-rate sub-epidemic model. Each component *p* has a weekly notification rate ρ_p that evolves as `ρ_p → ρ_p·e^{r_p Δ}` over a block of Δ weeks, contributing `ρ_p·(e^{r_p Δ}−1)/r_p` cases, with `r_p → r_p·φ_p^Δ` so each component's growth rate decays geometrically toward zero. Monte-Carlo structure and percentile prediction intervals follow **Worden L, Wannier R, Hoff NA, et al., *PLoS Negl Trop Dis* 13(8):e0007512, 2019**; parameter uncertainty is propagated by ensemble simulation in the sense of **Chowell G, *Infect Dis Model* 2(3):379–398, 2017**. The choice of a damped-rate rather than a saturating curve follows **Roosa, Tariq, Yan, Hyman & Chowell, *J R Soc Interface* 17(169):20200447, 2020**, whose 29 weekly 1-to-4-week-ahead forecasts of the 2019 DRC Ebola outbreak reached **80.6%** prediction-interval coverage in the decline phase, only **55.0%** in an oscillating phase, and who state that *"the Richards model would have failed to capture the continued endemic state observed"*. **This outbreak is in an oscillating phase by their taxonomy — two weeks down, one week up, on a seven-week plateau — which is the phase in which their multi-model approach performed worst. That is the single strongest argument for the wide bands below.**

Parameters (all in `..._model.py`):

| Component | anchor rate λ₀ (per week) | level log-sd | central r (per week) | component r sd | truncation | φ (per week) | φ sd |
|---|---|---|---|---|---|---|---|
| **Ituri** | 354 | 0.085 | **−0.07** (×0.932) | 0.105 | [−0.55, +0.30] | 0.94 | 0.10 |
| **North Kivu** | 172 | 0.15 | **+0.13** (×1.139) | 0.220 | [−0.50, +0.70] | 0.72 | 0.16 |
| **Haut-Uélé** | 33 | 0.24 | **−0.08** (×0.923) | 0.260 | [−0.80, +0.70] | 0.90 | 0.16 |
| **Tshopo + Bas-Uélé + South Kivu** | 4 | 0.35 | 0.00 | 0.300 | [−0.90, +0.90] | 0.90 | — |

plus a **common national rate shock ε ~ N(0, 0.125) per week added to every component** (so the components are positively coupled through national response capacity, financing, security and reporting policy — without it the three-component structure would be spuriously well-diversified), a common national process-noise factor of log-sd 0.090 per block and component process noise of log-sd 0.08 / 0.16 / 0.26 / 0.30, plus the artefact processes of §4.

**Why these central rates.**
- **Ituri −0.07/week.** Observed weekly ratios ×0.884 then ×0.970 (mean log −0.078); flat laboratory volume and 17.3% positivity say the fall is real but slow; against it, ring opening in Ituri has *deteriorated* sharply — 73.3% (29 Aug) → 47% (30) → 53.3% (31) → 42.2% (1 Sep) → 32.7% (2) → 29.0% (4) → **30.0% (5 Sep)**, INSP attributing it to insufficient decontamination teams at Fataki, Mangala, Nizi and Komanda and to Mandima being "deprived of activities for lack of inputs". φ = 0.94 lets the decline flatten slowly rather than terminate.
- **North Kivu +0.13/week, φ = 0.72.** A +50.9% week is not a sustainable rate and is not projected as one: the damping takes the province's growth from **+13.9%/week to +9.3%, +6.6% and +4.7%** across the four blocks, so North Kivu's weekly count ends the horizon about a third above the anchor week (172 → 230) rather than at the **894** a repeated ×1.51 for four weeks would give. +0.13 sits close to the average of the last two weekly log-ratios (−0.034 and +0.411 → mean +0.188) after allowing for the first-detection catch-up of §4.6, and above the two-week block ratio the province would show without Kayna/Biena/Manguredjipa.
- **Haut-Uélé −0.08/week.** Observed ×1.265 then ×0.767, i.e. pure small-number noise on 33–43 cases a week; the positivity collapse (32.0% → 18.4% on 19% more testing) is the only real signal and it points down. The wide sd (0.26) is the honest representation.

**Resulting central path.** The deterministic mixture gives block totals **634, 551, 546, 539** (weekly-equivalents 555, 551, 546, 539 — a −0.8%/week drift). The **Monte-Carlo medians are higher**, at **635, 574, 580, 590** (weekly-equivalents 556, 574, 580, 590), because block incidence is a convex function of the growth rate and the two components are coupled through ε: in draws where ε is positive both components grow, whereas in draws where ε is negative North Kivu's positive central rate cushions the fall. The reported medians are the **ensemble medians**, which is what the output schema asks for. Read plainly, the median cumulative path is within **0.8% at every horizon of a pure "flat at 563/week" continuation** — **the median forecast is that the seven-week plateau continues, with its composition rotating from Ituri to North Kivu.**

**Median reported new cases:** **635 (8 days), 574, 580, 590.** **Median reported cumulative cases:** 7,239 → 7,813 → 8,393 → **8,983** (1.36× the anchor by 4 October).

### 5.6 Deaths and the CFR — a province-weighted κ, not a national one

Deaths lag cases only a little in this outbreak because most fatal cases are ascertained at or after death: across the anchor week INSP's split of the day's confirmed deaths runs **190 community post-mortem swabs and 74 intra-CTE deaths = 264 (community share 72.0%)**, up from 168 / 101 = 62.5% in the preceding block. New deaths in block *w* are therefore modelled as **κ_w·Δ·(0.65·c_w + 0.35·c_{w−1})** in weekly-equivalent case rates, plus the death share of any lump. The clinical parameter behind the weights is a median onset-to-death of **8 days (IQR 7–11)** in laboratory-confirmed EVD (Bah et al., *NEJM* 2014), sub-generation-time against a **mean serial interval of 15.3 ± 9.3 days** equal to the estimated mean generation time (WHO Ebola Response Team, *NEJM* 371(16):1481–95, 2014), which is what makes a mostly-contemporaneous weekly mapping legitimate. The BDBV-specific mean incubation benchmark of **6.3 days (95% CI 5.2–7.3)** (Bongiovanni et al., *Int J Infect Dis*, `flexible_summary.json`) is consistent with a weekly projection step.

**The problem this week.** Contemporaneous κ has fallen hard: trailing 7-day **0.469**, 14-day 0.489, 21-day 0.512, 28-day 0.526, 35-day 0.532. Lag-solved block by block: 0.450 (1 Aug), 0.554 (8 Aug), 0.594 (15 Aug), 0.530 (22 Aug), 0.497 (29 Aug), **0.480 (5 Sep)** — six-block mean 0.517, last two 0.488. Simply extrapolating 0.47–0.49 would be wrong, because **the case mix is rotating toward the province with by far the highest lethality.** INSP's key messages for 3 and 4 September put North Kivu's confirmed-case fatality at **66.4% and 65.8%** against Ituri's **45.1%** and the national 48.1%, and North Kivu names North Kivu as the highest-lethality province every day of the week.

**The model therefore uses a province-weighted marginal κ**, with the between-province ratio taken from those provincial fatality figures (North Kivu / Ituri = 66/45 = 1.47) and the *level* pinned so that the mixture reproduces the anchor week exactly:

`354·x + 172·1.47x + 33·0.95x + 4·1.07x = 264` → `x = 0.4109`

giving **κ_Ituri = 0.411, κ_NK = 0.604, κ_Haut-Uélé = 0.390, κ_other = 0.440**, and a mixture κ at the anchor of **0.4689 = 264/563 exactly** (printed by `..._model.py`). Because North Kivu's share of cases rises from 30.6% to 42.6% across the horizon, the mixture κ rises on its own to **0.472 → 0.481 → 0.487 → 0.493** — with no assumption at all about clinical severity changing. Uncertainty: a common national factor log-sd 0.075 on all four, component log-sd 0.11 / 0.15 / 0.28 / 0.35, a per-block random walk of log-sd 0.040, and the resulting mixture truncated to [0.33, 0.68].

**Why the observed κ fell, and why that does not mean the CFR is falling.** Two mechanisms, pulling opposite ways.
- *Genuine improvement in Ituri's live-case ascertainment.* Deceased-at-confirmation among Ituri's new positives fell **34.6% (26–30 Aug) → 28.1% (31 Aug – 5 Sep)**; North Kivu's fell 56.6% → 50.0%. More living cases found means a lower deaths-per-notified-case ratio without any change in disease severity.
- *Loss of post-mortem ascertainment.* Ituri's safe-burial pillar received **660 death alerts** in the anchor week and swabbed only **386 bodies (58.5%)**, with **118 swab failures** — 42 on 1 September and 30 on 5 September alone — all attributed to community resistance at Bambu, Fataki, Mandima, Nyankunde, Rwampara, Nia-Nia, Tchomia and Mangala. In the preceding stretch (25–27 August) Ituri swabbed 202 of 271 alerts (74.5%). **Every un-swabbed body is a confirmed death that never enters the series**, so part of the fall in κ is a reporting loss, not an epidemiological one. Intra-CTE deaths falling 101 → 74 in a week while community deaths rose 168 → 190 points the same way.

These roughly offset, which is why the model keeps the anchor-week κ as the level and lets only the province mix move it.

**Median reported new deaths:** **306, 281, 287, 293.** **Median reported cumulative deaths:** 3,481 → 3,762 → 4,049 → **4,342**.

**Implied CFR, path-consistent** (joint percentiles computed within each simulated path, not band corners):

| horizon | 5% | 25% | 50% | 75% | 95% |
|---|---|---|---|---|---|
| +1 (13 Sep) | 47.00% | 47.64% | 48.10% | 48.58% | 49.36% |
| +2 (20 Sep) | 46.38% | 47.44% | 48.18% | 48.95% | 50.18% |
| +3 (27 Sep) | 45.82% | 47.28% | 48.29% | 49.32% | 51.01% |
| +4 (4 Oct) | 45.28% | 47.16% | 48.41% | 49.70% | 51.83% |

The cumulative CFR barely moves — 48.08% at the anchor to a median **48.41%** at +4 — which is the right shape given that the marginal ratio (0.482–0.497 on the median path) now sits only just above the cumulative one. The observed path was 47.9% (22 Aug) → 48.36% (30 Aug) → **48.08%** (anchor), i.e. already flat. The 90% ceiling (51.8%) stays below the 2012 Isiro figure of 54.8%; the floor (45.3%) stays above the 40% of the 2007 Uganda outbreak.

**Why κ ≈ 0.47–0.49 sits at the top of the historical BDBV band.** Three independent historical anchors:
- **25–51%**: PRISMA-ScR scoping review of the 2007–2026 BDBV evidence base (Boatemaa, Osei & Forkuo, *BMC Infect Dis*, 9 July 2026, `https://doi.org/10.1186/s12879-026-13977-1`), corroborated by US CDC's MMWR risk assessment (11 June 2026) at 25–50%.
- **40%**: 2007 Uganda outbreak — 17 deaths among 43 acute-specimen-confirmed cases (MacNeil A, Farnon EC, Wamala JF, et al., *Emerg Infect Dis* 16(12):1969–1972, 2010, `https://doi.org/10.3201/eid1612.100627`).
- **54.8% overall / 50.0% among hospitalised confirmed cases**: 2012 Isiro, DRC BDBV outbreak (Kratz T, Roddy P, Tshomba Oloma A, et al., *PLoS ONE* 10(6):e0129333, 2015, `https://doi.org/10.1371/journal.pone.0129333`) — **a Congolese BDBV outbreak has previously run at 54.8%, which licenses an upper tail above the 51% review ceiling.**

`flexible_summary.json` entry 38 (medRxiv, `https://doi.org/10.64898/2026.07.28.26359162`) is the reason no clinical interpretation is placed on the provincial ratios: health-zone fatality ratios in this outbreak *"index surveillance heterogeneity, ascertainment and administrative reporting rather than biological severity or care quality"*. North Kivu's 66% is used here purely as a **relative ascertainment weight**, not as a claim that North Kivu patients are sicker.

### 5.7 External sanity checks against independent models

- `flexible_summary.json` entry 5 (Chamla et al., WHO, *Lancet Infect Dis*, 25 June 2026): stochastic SEIRD central scenario of about **8,210 cases by September 2026**. The median path passes through 8,210 between +2 (7,813 on 20 Sep) and +3 (8,393 on 27 Sep) — squarely inside the 50% band throughout.
- `flexible_summary.json` entry 150 (IHR Emergency Committee report, meeting 18 August, transmitted 28 August): WHO's own comparative assessment gives a **case-based doubling time of 52 days and Rt 1.24** (+0.098/week) and, treating deaths as the more reliable indicator, a **mortality-based doubling time of 21 days and Rt 1.55** (+0.199/week), with the true epidemic estimated at **3–4× the surveillance figure**. The case-based rate lies inside the **50%** band at every horizon; the mortality-based rate, run undamped for four weeks, lies inside the **90%** band at every horizon (§5.8). The growth-rate indicator is assessed "very high" at both 17 May and 12 August.
- `flexible_summary.json` entry 4 (US CDC MMWR, 11 June 2026, `https://www.cdc.gov/mmwr/volumes/75/wr/mm7522e1.htm`): median R₀ **2.51 (IQI 2.27–2.82)**; by 22 August, under 70% isolation, "94% of simulations projecting <10,000 cases" and "90% of simulations projected <2,000 deaths". Reported deaths on 22 August were 2,642, so the DRC has run **worse than the 70%-isolation scenario** throughout, and still does at every horizon here.
- `flexible_summary.json` entry 169 (Preprints.org, 18 August 2026, Lupande Mwenebitu et al., data to 14 July): conditional six-month projections of **2,624 / 3,942 / 10,839** cumulative confirmed cases under rapid containment, continued deceleration and persistence of then-current incidence. The outturn already exceeded the first two on 5 September; only the "recent incidence persists" branch remains live, which is the branch this forecast is on.
- `flexible_summary.json` entry 37 (medRxiv, 30 July 2026): a rolling-origin evaluation of real-time forecasts on this outbreak's own data finds a Gompertz saturating benchmark with 25.9–34.1% coverage for cases and 0–23.5% for deaths, a Bayesian model that systematically under-predicted, and concludes that **"21 days, not 28, is the longest routine operational horizon supportable"**. The +4 horizon here is 29 days from the anchor. That is a direct warning about the +4 row, and it is one reason the +4 90% band is 8,095–10,729 rather than something tighter.
- `flexible_summary.json` entry 72 (Preprints.org, 30 July 2026, data lock 24 July): health-zone Rt with **Butembo 1.96 (1.06–3.28) and Katwa 1.94 (1.28–2.81)** — both North Kivu, both above 1, both six weeks stale but pointing in exactly the direction the province has since moved.

### 5.8 Scenario coverage audit of the DRC cumulative-case band

Run by the model script; a calibration check, not additional forecasts. Scenarios are deliberately **undamped**, so they run harder than the median path in both directions.

| Scenario | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| Flat at the observed anchor block (563/wk) | 7,247 **50%** | 7,810 **50%** | 8,373 **50%** | 8,936 **50%** |
| 7-week mean level, flat (570/wk) | 7,255 **50%** | 7,825 **50%** | 8,394 **50%** | 8,964 **50%** |
| 1-week block ratio, undamped (+0.066/wk) | 7,272 **50%** | 7,900 **50%** | 8,571 **50%** | 9,287 **50%** |
| 2-week mean block ratio, undamped (−0.005/wk) | 7,245 **50%** | 7,804 **50%** | 8,359 **50%** | 8,911 **50%** |
| 3-week mean block ratio, undamped (−0.048/wk) | 7,230 **50%** | 7,750 **50%** | 8,245 **50%** | 8,717 **50%** |
| DOW-adj 10-day fit (583/wk, +0.071) | 7,298 **50%** | 7,953 **50%** | 8,657 **50%** | 9,412 **50%** |
| DOW-adj 14-day fit (584/wk, +0.084) | 7,305 **50%** | 7,975 **50%** | 8,705 **50%** | 9,498 **50%** |
| DOW-adj 21-day fit (539/wk, −0.012) | 7,216 **50%** | 7,744 **50%** | 8,266 **50%** | 8,782 **50%** |
| DOW-adj 28-day fit (519/wk, −0.047) | 7,181 **50%** | 7,662 **50%** | 8,120 in 90% | 8,558 in 90% |
| Province mixture, NK repeats +0.41/wk undamped | 7,289 **50%** | 7,990 **50%** | 8,847 in 90% | 9,949 in 90% |
| Province mixture, NK flat, Ituri −3%/wk | 7,235 **50%** | 7,769 **50%** | 8,288 **50%** | 8,792 **50%** |
| Province mixture, all three at last week's Ituri rate | 7,236 **50%** | 7,772 **50%** | 8,291 **50%** | 8,794 **50%** |
| WHO IHR EC case-based Rt 1.24 (+0.098/wk) | 7,285 **50%** | 7,946 **50%** | 8,676 **50%** | 9,481 **50%** |
| WHO IHR EC mortality-based Rt 1.55 (+0.199/wk) | 7,326 in 90% | 8,108 in 90% | 9,063 in 90% | 10,227 in 90% |
| Prior run's central path (479/wk, −0.05/wk) | 7,136 in 90% | 7,577 in 90% | 7,997 in 90% | 8,396 in 90% |
| Sustained undamped decline −0.25/wk | 7,164 **50%** | 7,538 in 90% | 7,830 in 90% | 8,057 **outside** |
| Renewed undamped growth +0.30/wk | 7,371 in 90% | 8,297 in 90% | 9,545 **outside** | 11,231 **outside** |
| Sustained undamped decline −0.40/wk | 7,120 in 90% | 7,414 **outside** | 7,611 **outside** | 7,743 **outside** |

Deliberate: **every level-and-rate estimator that can be computed from the data, all three province-mixture variants, and WHO's own case-based Rt sit inside the 50% band throughout.** WHO's mortality-based Rt of 1.55 — the most aggressive credible external estimator in the repository — sits inside the 90% band at every horizon. The prior run's discarded central path sits inside the 90% band throughout. Only extremes with no support in this outbreak's history fall outside: a sustained undamped −25%/week (nearly twice the fastest weekly fall ever recorded here, ×0.874) at +4 only, a sustained undamped −40%/week from +2, and a sustained undamped +30%/week from +3.

---

## 6. What moved the trend and the interval width (qualitative evidence)

**Pushing the median up and fattening the upper tail:**
- **North Kivu is now the growing component, and every qualitative indicator there is bad.** Treatment and transit centres over-saturated at **102.7–128.6%** all week with more than half of patients (51.7% on 3 September) in facilities that are not standards-compliant; **household decontamination at 28.6–40.0%** and ring opening at 33.3–50.0%; six infection-prevention facility assessments returning a **mean score of 29%** on 1 and 2 September; infection-prevention reporting covering only **7 of 15 health zones (46%)** on 5 September.
- **Community control is failing at the front of the epidemic.** In North Kivu alone in the anchor week: public order had to be restored at the Beni health-zone central office and the Beni general referral hospital morgue after unrest (31 August); a household refused a decontamination team at Butembo and a health team was assaulted at Kalunguta (3 September); a confirmed patient absconded from Katwa and a confirmed case of Lubero refused transfer to a transit centre, and the **population threatened to burn down the treatment centre under construction at Katwa** (4 September); the **body of a confirmed case was removed from the Ndindi morgue at Beni and the population threatened to burn the morgue**, while another crowd came into contact with a confirmed body at the Rwahwa cemetery in Katwa, INSP noting in both cases that security was alerted late (5 September).
- **A cleared zone was re-seeded.** `effectiveness_summary.json` entry 47 (`direction: not_working`, window 30 Aug – 8 Sep) records the new case in **Kayna, "an area previously considered cleared"**, alongside RFI's channel reporting on 4 September that North Kivu confirmed cases rose about 16% between 30 August and 4 September and, on **8 September — forecast_date itself — that North Kivu was seeing "a sharp increase", a shift in the epidemic's centre of gravity away from Ituri.** The entry's own caution is recorded: the percentage is over a five-day window and the channels are not independent of the response bulletins.
- **Ring infection prevention in Ituri has deteriorated, reversing last week's read.** Ituri ring opening ran 73.3% on 29 August but **42.2%, 32.7%, 74.1%, 29.0% and 30.0%** on 1–5 September, with Mandima deprived of activities for lack of inputs on 5 September. Last run recorded a "step change" in Ituri ring coverage; that step change did not hold.
- **Ascertainment is believed to be about one third.** `other_findings_summary.json` entry 1: AP copy carried by ABC News (2 September) reports Africa CDC estimating the true number of cases may be **three times** the recorded figure, matching Yap Boum's 30–40% detection figure of 21 August and sitting inside WHO's earlier 2–4× range. That does not change the *reported*-count target, but it means the reported series can move for ascertainment reasons alone — which is exactly what the North Kivu capacity-release process of §4.5 represents.
- **A mass-gathering pressure point is now inside the horizon and executing badly.** The school year opened **1 September** nationwide. `other_findings_summary.json` entry 49 records the restart colliding with a national teachers' strike (Syeco) and with reopening under AFC/M23 authority in rebel-held territory; `effectiveness_summary.json` entry 51 describes the Saint-Luc school on the Kigonze displacement site outside Bunia enrolling **1,100 pupils, more than three times its capacity**, up to four children per bench, two water containers a day, no thermal imaging and no hand sanitiser, on a site with confirmed and suspected cases. School-based interventions only began in North Kivu's hotspot zones on **3 September**. `effectiveness_summary.json` rates the differentiated-reopening measure `too_early`.

**Pushing the median down and deepening the lower tail:**
- **Ituri, still 63% of the national count, is genuinely declining** — 413 → 365 → 354 on flat laboratory volume and falling positivity, with its share of new cases down to 59.8%, and its treatment centres decompressed from 57.7% to 44.4% and back to 50.6% occupancy of 978 beds.
- **Haut-Uélé's positivity collapsed** from 32.0% to 18.4% on 19% more testing, and its decontamination performance was the best in the country on 5 September (16/16 households, 8/8 health facilities, 3/3 expected rings).
- **National contact follow-up held above the operational threshold on five of the anchor week's seven days** — 86.3%, 88.0%, 89.0%, 86.5%, 88.5%, 86.0%, **85.7%** — with 100% of validated suspected cases investigated on every day, and North Kivu itself between 83.3% and 90.1%.
- **Recoveries are running at scale**: cumulative recovered reached **1,548** on 5 September from 1,383 on 30 August (+165 in six days), with 20–36 patients declared cured after two negative tests on each of several days.
- **Money and structure arrived inside the anchor week.** A revised **180-day multisectoral response plan costed at US$1.3 billion** was launched in Kinshasa on 4 September by the Ministry of Public Health with WHO, the UN system and Africa CDC (`other_findings_summary.json` entry 46, Actualite.cd and Congo Quotidien 6 September, RFI via allAfrica 5 September). **None of the reports says how much is secured or disbursed**, so it is a costed appeal, not capacity, and it is not allowed to move the median inside a four-week horizon.
- **Vaccination has scaled but cannot bend this curve inside the horizon, and is not modelled as doing so.** Cumulative **1,834 people vaccinated with ERVEBO by 3 September (Tshopo 1,375, Bas-Uélé 459)**, rising to 500 in Buta by 5 September with 104 minor adverse events and no serious event — but the campaign is running in **Tshopo and Bas-Uélé, which between them produced 4 confirmed cases in the anchor week**, not in Ituri or North Kivu; Buta hit an Ervebo stockout on 5 September that temporarily suspended vaccination; six Bas-Uélé health zones still have no vaccination microplan; and WHO's standing position, recorded in `pharma_summary.json`, is that the licensed ERVEBO vaccine **should not be used programmatically for Bundibugyo virus disease**, cross-protection being unestablished. BDBV-specific vaccines remain at Phase I. `flexible_summary.json` entry 93 records a WHO TAG recommendation to move Ervebo into a **Phase 3 ring trial** for Bundibugyo — a policy shift, not a deployed intervention. **No pharmaceutical turning point is built into the central path.**

**Mobility data** (`data/raw/bdbv2026_mobility_data`) is used for structure only: `manifest.json` `checked_at` is still **2026-07-27T00:18:32Z**, unchanged for six consecutive runs, with OSRM matrices at period 2026-03, IOM DTM weekly matrices ending 2025-12-22 and Flowminder relocation matrices 2026-03 → 2026-04. Its one direct quantitative use is the Uganda re-importation hazard (§7).

---

## 7. Uganda

The chain is closed on both clocks: last confirmed case **2026-06-21** (79 days before forecast_date), 0 active contacts, 821 of 831 contacts through 21-day follow-up, 18 recoveries, 0 admissions, declared over by the Ministry of Health on **28 July 2026**, and WHO ESR 15 (data as of 23 August) recording 38 consecutive days without a case and status "controlled". The **median is therefore 0 new confirmed cases and 0 new confirmed deaths at every horizon**, with cumulative medians at **20 / 2**.

**At-risk window.** Uganda's anchor is 2026-07-28, so `+1` is nominally 47 days away. But in-repo evidence rules out a Ugandan confirmed case through at least **31 August 2026**: WHO ESR 15 (38 days with no case as of 23 August) and Africa CDC's executive situation brief **No. 105 for the reporting date of 31 August, which states that DRC is the only active outbreak setting, Uganda's outbreak having been declared over on 28 July 2026**. The hazard is therefore applied only from **1 September**, giving at-risk windows of **13, 7, 7 and 7 days** at +1…+4.

**Hazard.** Both drivers moved up this week. Of the seven Uganda–DRC points of entry in the mobility mirror (`cross_border__poe_passengers__static.csv`, `retrieved_on 2026-05-18`), **four are attached to DRC health zones with a confirmed case in the trailing 21 days**: Mutwanga/Mpondwe (7,326 passengers/week, last case 31 Aug), Aru/Vurra (3,964, 28 Aug), Ariwara/Odramacaku (3,137, 17 Aug) and Boga/Ntoroko (1,846, 24 Aug) — an exposed crossing volume of **16,273 of 30,500 passengers/week (53.4%)**, unchanged in composition from last week. Mahagi/Goli (4,150/week) has been silent since 27 July, and Kamango/Busunga (9,158/week) and Binza/Busanza (919) have never been affected. What *has* changed is that **Mutwanga, the largest exposed crossing, sits inside the surging province**, whose weekly count rose 50.9% and whose newly affected zones (Biena, Manguredjipa, Kayna) all lie on the Butembo–Lubero axis. The hazard is therefore raised from last run's 0.075 to **0.085, 0.093, 0.102, 0.110 per week** across the four blocks — a rising path reflecting the lag between DRC-side incidence and border exposure. Cluster size is geometric with continuation rising 0.55 → 0.64 (mean 2.2 → 2.8), reflecting that the longer Uganda's dashboard stays dormant the larger an importation is likely to be by the time it is first reported; deaths per confirmed case in a fresh cluster 0.35 (Uganda's realised confirmed CFR was 2/20 = 10% under full institutional quarantine, so 0.35 is pessimistic-but-plausible rather than the historical BDBV 25–51%).

Simulated cumulative probabilities: **P(≥1 new confirmed case) = 14.5%, 22.0%, 29.6%, 36.9%** at +1…+4; **P(≥1 new confirmed death) = 8.2%, 12.8%, 17.9%, 23.2%**.

**Upper bounds and the one enforced floor.** The cumulative case upper bounds are hazard-derived and widen naturally (22, 24, 25, 26); the cumulative death upper bounds are 3, 3, 4, 4. For the *new* case rows the simulated 95th percentile is **2 in every block** without any intervention — the rising hazard and rising cluster size deliver that directly, unlike last run. For the *new* death rows the raw 95th percentile is 0 in every block, because a single block's death probability is 5–9%; displaying zero upside for a live hazard is what the task forbids, so a documented floor applies: **Uganda new-death hi90 = 1 at all four horizons** — the smallest cluster the model can generate, not a percentile.

**Where the data are too thin for a defensible forecast.** There is **no post-declaration Ugandan surveillance series in the repository** — no ongoing testing volumes, no border-screening time series, no alert counts, and a dashboard that has not moved in 42 days. The re-importation hazard is a **judgement** anchored on DRC-side crossing volumes, on the border health zones' confirmed-case dates and on the single observed importation chain in the 16 weeks since Uganda's index case — **not an estimate from Ugandan data**. Treat the Uganda upper bounds as order-of-magnitude. `other_findings_summary.json` entry 10 also records an unresolved dispute over the date of Uganda's last case (21 June vs 16 July) and over which declaration is authoritative, so the formal clock cannot be pinned from the repository either. There is one further hole this week: the repository contains **no Ugandan-side statement dated after 31 August**, so the eight days 1–8 September are genuinely unobserved rather than confirmed case-free.

---

## 8. Results

`forecasts/numbers/2026-09-08_full.csv` — 32 rows, 16 per country. Median **[50% interval]** (90% interval). **The +1 DRC block is 8 days; +2…+4 are 7-day Sunday weeks.**

**DRC — anchor 2026-09-05: 6,604 cases / 3,175 deaths.**

| metric | type | +1 (13 Sep, 8 d) | +2 (20 Sep) | +3 (27 Sep) | +4 (4 Oct) |
|---|---|---|---|---|---|
| cases | new | **635** [558–720] (457–867) | **574** [468–704] (348–940) | **580** [440–766] (295–1,139) | **590** [419–834] (256–1,380) |
| cases | cumulative | **7,239** [7,162–7,324] (7,061–7,471) | **7,813** [7,662–8,005] (7,475–8,323) | **8,393** [8,126–8,757] (7,809–9,399) | **8,983** [8,565–9,579] (8,095–10,729) |
| deaths | new | **306** [263–354] (211–442) | **281** [229–346] (171–468) | **287** [218–379] (147–567) | **293** [209–414] (129–687) |
| deaths | cumulative | **3,481** [3,438–3,529] (3,386–3,617) | **3,762** [3,684–3,865] (3,587–4,041) | **4,049** [3,918–4,234] (3,760–4,563) | **4,342** [4,141–4,640] (3,911–5,209) |

Weekly-equivalent new-case medians **556, 574, 580, 590** against **563** observed in the anchor week; weekly-equivalent new-death medians **268, 281, 287, 293** against **264** observed.

**Uganda — anchor 2026-07-28: 20 cases / 2 deaths.**

| metric | type | +1 | +2 | +3 | +4 |
|---|---|---|---|---|---|
| cases | new | 0 [0–0] (0–2) | 0 [0–0] (0–2) | 0 [0–0] (0–2) | 0 [0–0] (0–2) |
| cases | cumulative | 20 [20–20] (20–22) | 20 [20–20] (20–24) | 20 [20–21] (20–25) | 20 [20–22] (20–26) |
| deaths | new | 0 [0–0] (0–1) | 0 [0–0] (0–1) | 0 [0–0] (0–1) | 0 [0–0] (0–1) |
| deaths | cumulative | 2 [2–2] (2–3) | 2 [2–2] (2–3) | 2 [2–2] (2–4) | 2 [2–2] (2–4) |

---

## 9. How the prior scored, and what changed

The 2026-09-01 run (anchor 2026-08-30, 6,100 / 2,950) forecast for the 7-day block to **2026-09-06**: new cases **479** [398–576] (304–752), cumulative **6,579** [6,498–6,676] (6,404–6,852); new deaths **260** [225–304] (183–387), cumulative **3,210** [3,175–3,254] (3,133–3,337).

**2026-09-06 is not yet in the repository**, so the score is partial. Six of the seven days are in: cumulative reached **6,604 / 3,175 on 5 September**, i.e. **504 cases and 225 deaths in six days**, already above the prior's 7-day case median of 479 with a day still to run. Adding a Sunday at the anchor week's day-of-week-adjusted rate (80.4 × 0.848 ≈ 68 cases; ≈ 38 deaths) puts the likely 6 September outturn at about **6,672 cases and 3,213 deaths** — roughly the **74th percentile for cases** (the prior's hi50 was 6,676) and the **51st for deaths** (median 3,210). **The prior under-predicted cases and hit deaths almost exactly**, which is precisely the pattern §5.4 and §5.6 unpick: the case curve turned up, the death curve did not.

Percentile outturns over the last four runs: 2026-08-11 ≈ 71st/82nd, 2026-08-18 ≈ 25th/22nd, 2026-08-25 ≈ 38th/32nd, 2026-09-01 ≈ 74th/51st (provisional). There is no systematic bias left to correct; the errors alternate. No empirical recalibration is applied.

Seven changes:

1. **The model structure changed from one national rate to a four-component sub-epidemic mixture.** This is the substantive change. Ituri, North Kivu, Haut-Uélé and the remainder now carry their own level, growth rate and damping, coupled through a common national rate shock. The justification is that the national ratio (+6.8%) is the arithmetic average of a component falling 3.0% and a component rising 50.9%, and no single rate can be projected forward from that. Warranted by Chowell, Tariq & Hyman (BMC Medicine 2019;17:164), whose framework beat single-curve models on the 2018–19 DRC Ebola data at every short-term horizon.
2. **The central read moved from "a decline that has paused" to "a plateau whose composition is rotating".** Central national growth moved from −0.08/week damped to a mixture that runs at roughly −0.8%/week deterministically and produces flat ensemble medians. The anchor level moved from 516 to **563** organic cases a week.
3. **North Kivu flipped from the shrinking component to the growing one.** Last run it fell 10.7% on 38% more testing and was modelled at −10.7%/week; this run it rose 50.9% on 17% less testing with positivity doubling, and is modelled at +13%/week damped hard at φ = 0.72.
4. **The CFR became province-weighted rather than national.** Last run used a single κ ~ lognormal(0.520). This run pins κ per province (Ituri 0.411, North Kivu 0.604, Haut-Uélé 0.390, other 0.440) from INSP's provincial confirmed-case fatality ratios, calibrated so the mixture reproduces the anchor week's 264/563 = 0.4689 exactly. The mixture κ then rises to 0.493 by +4 **from the case mix alone**, with no assumption about severity. This is what lets the model reconcile a κ that fell to 0.469 with a case mix rotating toward a 66%-lethality province.
5. **No data repairs were needed.** Last run repaired twelve corrupted rows by hand-matching against INSP SitReps; this run the upstream mirror is clean and all fourteen recent days reconcile to the unit with no intervention. The interval width was *not* reduced on that account, because the dynamics are more contested than last week even though the data are cleaner.
6. **Two new artefact processes, one each way.** A North Kivu **capacity-release** uplift (P = 0.15/block, U(1.03,1.15)), because the province's centres ran at 102.7–128.6% occupancy with over half of patients outside the standard network; and a North Kivu **first-detection catch-up discount** (P = 0.30, U(0.80,0.97)), because three of its health zones were first affected inside the anchor fortnight. The harmonisation lump probability fell 0.13 → 0.11 (seven weeks without a batch) and the suppression multiplier was nudged to U(0.72, 0.94).
7. **Bands widened on both sides relative to a naive re-run.** The common national rate shock is 0.125/week and the national process noise 0.090/block, calibrated so that every data-based estimator sits inside 50% and WHO's mortality-based Rt 1.55 sits inside 90% at every horizon (§5.8). Uganda's hazard rose from a flat 0.075/week to a rising 0.085 → 0.110, and its at-risk window was re-based to 1 September on the Africa CDC brief No. 105 record.

Unchanged from the prior: the confirmed-only basis; Sunday week-endings; the treatment of the 22 July lump (272 cases / 174 deaths); the 0.65/0.35 death-lag weights; Uganda's medians of zero.

---

## 10. Sources

**In-repo — every outbreak figure in this forecast traces here:**
- `data/processed/DRC_numerical_data_daily.csv` — DRC daily cumulative confirmed cases/deaths/recoveries, 2026-05-14 → **2026-09-05**; 106 usable report-days, no non-monotone pair, no repairs required, gaps only at 2026-07-27→07-30 and 2026-08-04→08-06.
- `data/processed/DRC_numerical_data_daily_metadata.json` — provenance: the mirrored `INRB-UMIE/BDBV2026-Data` CSVs (`api_url https://api.github.com/repos/INRB-UMIE/BDBV2026-Data/contents/data/insp_sitrep/processed?ref=main`, `latest_date 2026-09-05`, cases **6,604**, deaths **3,175**, recovered 1,548, `downloaded_this_run: true`) plus the empty `insp_fallback` for 2026-09-05 pointing at `https://insp.cd/sitrep-n114-mvebdb-06-09-2026/` (PDF `SitRep_MVEBDB_114_05_09_2026.pdf`, report 114) and 16 `insp_gap_fallbacks`.
- `data/spread-summaries/spread_summary.json` — DRC country record (`status active`, `last_confirmed_case_date 2026-09-05`) with **INSP SitReps n°100–n°114 quoted day by day** (the source of the anchor, of every daily new-case/new-death figure, of the community/intra-CTE death split and of every province split used); WHO ESR 15 (data as of 23 August: 5,584 / 2,680, **563 new cases and 302 new deaths since ESR 14**, 47 of 57 health zones with transmission in the last 21 days, Ituri 75.1% of cases in the most recent 21 days, North Kivu 17.6%, Haut-Uélé 6.7%); health-zone records giving last-confirmed-case dates for Mutwanga (31 Aug), Aru (28 Aug), Boga (24 Aug), Ariwara (17 Aug), Mahagi (27 Jul, silent), Beni/Butembo/Katwa/Kyondo/Lubero/Mabalako/Biena (5 Sep), Kayna (4 Sep, first case), Manguredjipa (4 Sep); the Uganda record (`status ended`, last case 21 June, declared over 28 July, WHO ESR 15 "controlled"); the France record (`ended 2026-06-24`).
- `data/context-summaries/context_summary.json` — the 22 July harmonisation footnote and WHO's 272/174 quantification; the Ituri "to be allocated" death blocks 329/339/354/361/**366**; national contact follow-up 85.7–89.0% on denominators 18,784–25,560 with provincial splits; point-of-entry completeness 76.3/79.1/82.8% and the Ituri payment strikes; North Kivu bed over-saturation 102.7–128.6% and patients in non-standardised facilities; North Kivu's provincial lethality 66.4%/65.8% against Ituri 45.1%; Ituri and North Kivu ring-opening and decontamination series; the Beni morgue unrest and Ndindi morgue threat, the Katwa arson threat, the Katwa absconding and Lubero transfer refusal; school-based interventions from 3 September.
- `data/npi-summaries/npi_summary.json` — the **national laboratory record by province and day** to 5 September (the §5.2 denominators, parsed programmatically by `..._fit.py`); Ituri and North Kivu safe-burial alerts, swabs and failures; contact-tracing, alert-verification and active-case-finding narratives; traveller volumes 252,527–276,254/day at points of entry.
- `data/pharma-summaries/pharma_summary.json` — bed capacity and occupancy by province and day (Ituri 978 beds at 44.4–57.7%; North Kivu 220 beds at 102.7–128.6%; Haut-Uélé 120→128 beds at 46.7–51.7%; Tshopo 25 at 12–40%; South Kivu 25 at 32–64%); admissions, exits and recoveries; **ERVEBO: cumulative 1,834 vaccinated by 3 September (Tshopo 1,375, Bas-Uélé 459), 486 by 4 September and 500 by 5 September in Buta with residual stock zero, 104 minor adverse events, no serious event, stockout suspending vaccination on 5 September**; WHO's standing position that ERVEBO should not be used programmatically for BDBV; ChAdOx1 BDBV and mRNA-1469 Phase I.
- `data/web_research/effectiveness_summary.json` — entry 47 **"containment holding: re-infection of a cleared zone and a North Kivu surge"** (`not_working`, 30 Aug – 8 Sep); entry 48 treatment-centre over-occupancy (to 7 Sep); entry 12 share of deaths outside treatment centres (`not_working`, to 4 Sep); entry 0 contact-tracing coverage (`not_working`, to 4 Sep); entry 49 Rwampara's reported fall in transmission (`working`, low confidence); entry 50 Miti-Murhesa 91 days without a case; entry 51 school prevention failing at Kigonze; entry 15 treatment-capacity expansion (`too_early`, to 7 Sep); entry 16 WHO's 567/296 weekly peak used in §2.1.
- `data/web_research/other_findings_summary.json` — entry 1 the reported-versus-true-burden gap (Africa CDC 3×, AP via ABC News 2 September); entry 46 the **US$1.3 billion revised 180-day plan launched 4 September**; entry 47 the wire-versus-national reporting lag and the rival totals for 31 August; entry 48 discrete incidents 30 August – 4 September; entry 49 the school restart and teachers' strike; entry 10 the dispute over Uganda's declaration basis.
- `data/web_research/flexible_summary.json` — entries 4, 5, 37, 38, 71, 72, 93, 149, 150, 155, 169 (cited individually above); BDBV natural-history parameters (mean incubation 6.3 days).
- `data/web_research/acceptance_summary.json` — safe-burial refusal, treatment-centre avoidance and late presentation, mistrust blocking contact tracing.
- `data/raw/bdbv2026_mobility_data/manifest.json` (`checked_at 2026-07-27T00:18:32Z`), `README_bdbv2026_mobility_data.md`, `data/cross-border-movements/processed/cross_border__poe_passengers__static.csv` — seven Uganda–DRC points of entry: Kamango/Busunga 9,158, Mutwanga/Mpondwe 7,326, Mahagi/Goli 4,150, Aru/Vurra 3,964, Ariwara/Odramacaku 3,137, Boga/Ntoroko 1,846, Binza/Busanza 919 mean weekly passengers (`retrieved_on 2026-05-18`).
- `data/processed/uganda/numerical_data_uganda_cases.csv`, `numerical_data_uganda_numerical_values.csv`, `numerical_data_uganda_metadata.json` — Uganda anchor 20 / 2 at 2026-07-28, last new case 2026-06-21, 37 subsequent zero days, dashboard "Updated 42 days ago".
- `reasoning/2026-09-01_numbers-forecast-full.md`, `forecasts/numbers/2026-09-01_full.csv` — prior.

**Modelling literature and epidemiological parameters (method only; no current-outbreak figures taken from the web). All verified 2026-09-08.**
- **Chowell G, Tariq A, Hyman JM.** *A novel sub-epidemic modeling framework for short-term forecasting epidemic waves.* **BMC Medicine** 17(1):164, 2019. `https://doi.org/10.1186/s12916-019-1406-6`. Aggregate incidence decomposed into overlapping sub-epidemics; supports stationary and temporary endemic waves, single peaks, and sustained or damped oscillations. On the DRC Ebola data, 5-week-ahead mean interval score **207.1** versus Richards 338.6 and logistic 874.3, and 95% PI coverage **68.9%** versus 43.3% and 5.6%; "consistently outperformed the other models in short-term forecasts (2, 3, 4 and 5 weeks ahead)". **The warrant for this run's four-component structure.**
- **Roosa K, Tariq A, Yan P, Hyman JM, Chowell G.** *Multi-model forecasts of the ongoing Ebola epidemic in the Democratic Republic of Congo, March–October 2019.* **J R Soc Interface** 17(169):20200447, 2020. `https://doi.org/10.1098/rsif.2020.0447`. Seven models, 29 weekly 1-to-4-week-ahead forecasts; multi-model PI coverage by phase **incline 68.8%, oscillating I 55.0%, oscillating II 87.5%, decline 80.6%**; the Richards model *"would have failed to capture the continued endemic state observed"*. The basis for a damped-rate rather than a saturating model, and — because this outbreak is currently in an oscillating phase — for deliberately wide bands.
- **Chowell G.** *Fitting dynamic models to epidemic outbreaks with quantified uncertainty.* **Infect Dis Model** 2(3):379–398, 2017. `https://doi.org/10.1016/j.idm.2017.08.001`. Parametric bootstrap: characterise the parameter distribution, then propagate it into the forecast. The justification for reading intervals off the simulated ensemble.
- **Worden L, Wannier R, Hoff NA, et al.** *Projections of epidemic transmission and estimation of vaccination impact during an ongoing Ebola virus disease outbreak in Northeastern Democratic Republic of Congo, as of Feb. 25, 2019.* **PLoS Negl Trop Dis** 13(8):e0007512, 2019. `https://doi.org/10.1371/journal.pntd.0007512`. Stochastic branching process, negative-binomial autoregression, percentile prediction intervals at 1/2/4/8-week horizons. The design template for the Monte-Carlo growth-plus-noise structure.
- **Cori A, Ferguson NM, Fraser C, Cauchemez S.** *A new framework and software to estimate time-varying reproduction numbers during epidemics.* **Am J Epidemiol** 178(9):1505–1512, 2013. `https://doi.org/10.1093/aje/kwt133`. The method behind the in-repo Rt estimates read in §5.7.
- **WHO Ebola Response Team.** *Ebola virus disease in West Africa — the first 9 months of the epidemic and forward projections.* **NEJM** 371(16):1481–1495, 2014. `https://doi.org/10.1056/NEJMoa1411100`. Mean **serial interval 15.3 ± 9.3 days**, equal to the estimated mean generation time. Justifies the weekly projection step and bounds how fast the curve can physically fall (Rt = 0.5 gives only −27%/week at this generation time — the reason a sustained undamped −40%/week is outside the 90% band).
- **Bah EI, Lamah M-C, Fletcher T, et al.** *Clinical presentation of patients with Ebola virus disease in Conakry, Guinea.* **NEJM** 371:40–47, 2014. `https://doi.org/10.1056/NEJMoa1411249`. Median onset-to-death **8 days (IQR 7–11)**. Used with the 72.0% community-death share (190 of 264) to set the 0.65/0.35 death-lag weights.
- **MacNeil A, Farnon EC, Wamala JF, et al.** *Proportion of deaths and clinical features in Bundibugyo Ebola virus infection, Uganda.* **Emerg Infect Dis** 16(12):1969–1972, 2010. `https://doi.org/10.3201/eid1612.100627`. **17 deaths among 43 confirmed cases = 40%.** Lower part of the κ band.
- **Kratz T, Roddy P, Tshomba Oloma A, et al.** *Ebola virus disease outbreak in Isiro, Democratic Republic of the Congo, 2012.* **PLoS ONE** 10(6):e0129333, 2015. `https://doi.org/10.1371/journal.pone.0129333`. Overall CFR **54.8%**, 50.0% among hospitalised confirmed cases. Licenses the CFR upper tail above the 25–51% review band.
- **Boatemaa, Osei & Forkuo.** PRISMA-ScR scoping review of the 2007–2026 BDBV evidence base. **BMC Infect Dis**, 9 July 2026. `https://doi.org/10.1186/s12879-026-13977-1`. Historical BDBV CFR **25–51%**.
- **Viboud C, Simonsen L, Chowell G.** *A generalized-growth model to characterize the early ascending phase of infectious disease outbreaks.* **Epidemics** 15:27–37, 2016. `https://doi.org/10.1016/j.epidem.2016.01.002`. Retired as a central estimator two runs ago: the model characterises *"the ascending phase"* over *"approximately 3–5 generations"*. Recorded so the change stays traceable, not re-used.

---

## 11. Self-check

Run by `..._model.py` (`self-check: PASS`) and independently by `..._validate.py` (`VALIDATION PASS`), which re-derives both anchors and the horizon dates from the repository without importing the model:

- header matches the required schema exactly; **32 rows, 16 per country**; `metric ∈ {cases, deaths}`, `type ∈ {new, cumulative}`, `horizon ∈ {+1…+4}`;
- `lo90 ≤ lo50 ≤ median ≤ hi50 ≤ hi90` at every row, all values non-negative integers;
- both the 50% and 90% interval widths are non-decreasing with the horizon in all eight country × metric × type groups;
- every cumulative bound is ≥ its country's anchor, and every cumulative median equals `anchor + running sum of the new medians` (DRC cases 6,604 + 635 + 574 + 580 + 590 = 8,983; DRC deaths 3,175 + 306 + 281 + 287 + 293 = 4,342);
- implied cumulative CFR on the DRC median path is **48.09 / 48.15 / 48.24 / 48.34%**, inside the data-supported 44–56% band and consistent with the observed 48.08% at the anchor; implied marginal deaths per notified case is **0.482–0.497**, inside 0.38–0.70 and bracketed by the 2007 Uganda 40% and the 2012 Isiro 54.8%;
- `days_from_anchor` equals `horizon_date − anchor_date` for each country at each horizon (DRC 8/15/22/29; Uganda 47/54/61/68), and each horizon_date is the *n*-th Sunday week-ending on or after forecast_date;
- the DRC anchor (6,604 / 3,175 at 2026-09-05) is re-derived from the processed CSV, matched against **INSP SitRep n°114** as quoted in `spread_summary.json`, and matched against the `latest_value` fields of the `INRB-UMIE/BDBV2026-Data` mirror recorded in the processed-data metadata — three independent routes to the same pair;
- the +1 weekly-equivalent median (555.6) is within 1.3% of the observed anchor week (563), i.e. the forecast starts from where the data actually are.
