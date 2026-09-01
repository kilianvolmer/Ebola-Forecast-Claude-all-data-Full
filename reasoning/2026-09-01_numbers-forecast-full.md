# Four-week-ahead numbers forecast — 2026 Bundibugyo virus disease outbreak (DR Congo, Uganda)

- **forecast_date:** 2026-09-01 (run context; Tuesday)
- **Output CSV:** `/home/user/Ebola-Forecast-Claude-all-data-Full/forecasts/numbers/2026-09-01_full.csv` (32 rows = 16 per country)
- **Evidence / diagnostics script:** `/home/user/Ebola-Forecast-Claude-all-data-Full/reasoning/2026-09-01_numbers-forecast-full_fit.py` — rebuilds the series from in-repo files only and writes `2026-09-01_numbers-forecast-full_frame.json`
- **Model script:** `/home/user/Ebola-Forecast-Claude-all-data-Full/reasoning/2026-09-01_numbers-forecast-full_model.py` — seed 20260901, 200,000 draws; prints `self-check: PASS`
- **Independent validator:** `/home/user/Ebola-Forecast-Claude-all-data-Full/reasoning/2026-09-01_numbers-forecast-full_validate.py` — re-reads the written CSV and re-derives both anchors and the horizon dates from the repo without importing the other two scripts; prints `VALIDATION PASS`
- **Basis:** reported **laboratory-confirmed** cases and **confirmed deaths** (deaths among confirmed cases). Suspected and probable cases, and suspected deaths, are excluded throughout.
- **Prior:** `reasoning/2026-08-25_numbers-forecast-full.md` and `forecasts/numbers/2026-08-25_full.csv`. Used as a prior only; §9 records how it scored and what changed.

This forecast covers reported **counts** only. It is not a forecast of curve-shape change, of geographic spillover, or of under-ascertainment.

**Headline: the decline is now two weeks old and survives every denominator test, but it stalled in the last four days.** Sunday-week confirmed cases went **640 → 563 → 516** (×0.880, ×0.917) and confirmed deaths **367 → 302 → 270**, while Ituri's laboratory volume was flat (294 → 281 samples/day) and its positivity fell 19.8% → 17.8%, and North Kivu tested **38% more** samples for **6% fewer** positives. That is a real fall in the positive fraction of a widening investigation funnel, not reduced detection. But the 7-day rolling case total bottomed at **487 on 28 August** and has since risen to **527** and **516**, and the day-of-week-adjusted 10- and 14-day log-linear fits now disagree in sign (+0.126 vs −0.071 per week). The central rate is therefore set at **−0.08/week with damping toward flat**, between the two-week block ratio (−0.108) and the three-week one (−0.038), and the bands are widened rather than the median pushed hard down.

---

## 1. Countries in scope

| Country | Status at forecast_date | Included? | Basis (in-repo) |
|---|---|---|---|
| **DR Congo** | **Active.** `status: active`, `last_confirmed_case_date: 2026-08-30`. Six affected provinces; **60 of the 151 health zones** (39.7%) and 246 of 3,104 health areas (Ituri 28/36, North Kivu 15/34, Haut-Uélé 6/13, Tshopo 7/23, South Kivu 1/34, Bas-Uélé 3/11). No newly affected health zone in the four days to the anchor. Ituri carries ~70% of the anchor week's new cases. | **Yes** | `data/spread-summaries/spread_summary.json` (DRC country record, INSP SitReps n°101–108) |
| **Uganda** | **Closed and declared over twice.** `status: ended`, `last_confirmed_case_date: 2026-06-21`; MoH declared the outbreak over **28 July 2026**, and — new this run — `flexible_summary.json` entry 164 records that the **ECDC CDTR for week 35 (22–28 August 2026) states WHO declared the end of the outbreak on 25 August 2026** after 42 days without a confirmed case. 0 active contacts, 0 admissions, 18 recoveries. | **Yes, as a closed chain with a live re-importation hazard** | `data/spread-summaries/spread_summary.json` (Uganda, Kampala, Wakiso); `data/processed/uganda/*.csv`; `data/web_research/flexible_summary.json` entries 155, 164 |

Uganda is retained because the launching brief asks for it and because a re-importation would appear in Uganda's *reported confirmed* series inside the horizon; WHO's own modelled outputs (EC report of 28 August, `flexible_summary.json` entry 155) still name Uganda first among reintroduction risks. Its medians are 0 new cases and 0 new deaths at every horizon, with non-zero upper bounds (§7). **On a strict "active/ongoing transmission" test Uganda now drops out** — that judgement is recorded rather than buried, and it is a stronger statement than last week's, because the WHO declaration has now closed the 42-day window.

Excluded: **France** and **Germany** (imported / medevac cases in high-level isolation, no autochthonous transmission). **South Kivu** stays inside the DRC national total but its own episode is effectively dormant — it transmitted no alert data at all on 26, 28 and 30 August and recorded zero alerts on 29 August.

---

## 2. Anchors

| Country | anchor_date | Cum. confirmed cases | Cum. confirmed deaths | Cum. CFR |
|---|---|---|---|---|
| **DRC** | **2026-08-30** (Sunday) | **6,100** | **2,950** | **48.36%** |
| **Uganda** | **2026-07-28** (Tuesday) | **20** | **2** | 10.0% |

The DRC anchor falls exactly on a Sunday reporting week-ending, so all four horizon blocks are clean 7-day blocks and every block is day-of-week balanced. That removes the ragged first block that distorted the last three runs.

### 2.1 DRC provenance — the delivered CSV again cannot be read literally

`data/processed/DRC_numerical_data_daily.csv` ends:

```
DRC,2026-08-29,2911,,1366,...      <- 2911 is the DEATH total; cases absent
DRC,2026-08-30,39,,6100,...        <- 6100 is the CASE total; 39 is the day's NEW DEATHS
```

`DRC_numerical_data_daily_metadata.json` documents the parse failure directly. The mirrored `INRB-UMIE/BDBV2026-Data` CSVs (the clean source) stop at **2026-08-28: 5,945 cases / 2,862 deaths / 1,327 recovered**. For 2026-08-30 the `insp_fallback` block records only `national_cumulative_confirmed_cases: "39"` and `national_cumulative_recovered_cases: "6100"`, with `national_cumulative_confirmed_deaths` in `missing_columns`, from `https://insp.cd/sitrep-n108-mvebdb-30-08-2026/` (PDF `https://insp.cd/wp-content/uploads/2026/08/SitRep_MVEBDB_108_30_08_2026.pdf`, report number 108).

The anchor therefore comes from the **INSP situation report itself, quoted verbatim in `spread_summary.json`**:

> *"INSP's situation report N°108 for the reporting day of 30 August 2026 records 59 new confirmed cases in DRC (19 community deaths confirmed by swab and 20 intra-CTE deaths), notified in Ituri (44), North Kivu (8), Haut-Uélé (6) and Bas Uélé (1) … the national cumulative reaches **6,100 confirmed cases and 2,950 confirmed deaths** (case fatality 48.4%)."*

**The scrambled row corroborates it twice.** The grid parser's `6100` is the case total, and its stray `39` is exactly `2,950 − 2,911` — the day's new confirmed deaths against SitRep n°107's 2,911 for 29 August. The validator re-derives both facts independently.

### 2.2 Repairs applied before differencing, all sourced in-repo

The repair is not hand-entered. `..._fit.py` builds, per report day, the candidate cumulative pairs offered by the two in-repo sources and accepts the one that is (a) monotone against the last accepted day and (b) closest to `previous + INSP-narrated new cases`, ties going to the INSP SitRep. That rule alone repairs every corrupted row:

| CSV row as delivered | Problem | Value used | In-repo source |
|---|---|---|---|
| `2026-08-05,,,,,,,14673` | only *under investigation* parsed | **4,053 / 1,850** | INSP n°083 |
| `2026-08-06,5,53,3,4,,2,` | grid mis-parse | **4,120 / 1,887** | INSP n°084 |
| `2026-08-08,4209,1916,828` | this is n°085, whose reporting day is **7 August** | 08-07 = 4,209 / 1,916; **08-08 = 4,294 / 1,960** | INSP n°085, n°086 |
| `2026-08-12/13/14` deaths/other transposed | 634/749/777 cannot be cumulative deaths or recoveries | deaths **2,184 / 2,214 / 2,272** | INSP n°090–092 |
| `2026-08-16,5021,,1061` | deaths blank | deaths **2,378** | INSP n°094 |
| `2026-08-18,5208,,2476` | deaths landed in the recovered column | deaths **2,476** | INSP n°096 |
| `2026-08-21,2606,,5458` | cases/deaths in the wrong columns | **5,458 / 2,606** | INSP n°099 |
| `2026-08-23,2680,,1215` | cases absent; 2,680 is the death total | **5,584 / 2,680** | INSP n°101 |
| `2026-08-25,5713,2755,1269` | CSV death total inconsistent with the narrated daily deaths | deaths **2,744** | INSP n°103 (whose own key-messages box repeats the previous day's 5,656 / 2,715 — an inconsistency INSP itself carries) |
| `2026-08-27,2824,,1318` | cases absent | **5,863 / 2,824** | INSP n°105 |
| `2026-08-29,2911,,1366` | cases absent | **6,041 / 2,911** | INSP n°107 |
| `2026-08-30,39,,6100` | cases in the recovered column; 39 is the day's new deaths | **6,100 / 2,950** | INSP n°108 |

After the repairs there are **100 report-days, 2026-05-14 → 2026-08-30, with no non-monotone pair and no gap at all in the last 30 days.**

### 2.3 The reconstruction closes on the day-by-day narration and on an exact WHO aggregation

Every one of the last thirteen days reconciles to the unit against the number INSP narrates for that day:

| data day | sitrep | cum cases | cum deaths | Δ cases | INSP narrated new |
|---|---|---|---|---|---|
| 2026-08-22 | n°100 | 5,514 | 2,642 | 56 | 55 (+1 Haut-Uélé data correction) |
| 2026-08-23 | n°101 | 5,584 | 2,680 | **70** | **70** |
| 2026-08-24 | n°102 | 5,656 | 2,715 | **72** | **72** |
| 2026-08-25 | n°103 | 5,713 | 2,744 | **57** | **57** |
| 2026-08-26 | n°104 | 5,794 | 2,786 | **81** | **81** |
| 2026-08-27 | n°105 | 5,863 | 2,824 | **69** | **69** |
| 2026-08-28 | n°106 | 5,945 | 2,862 | **82** | **82** |
| 2026-08-29 | n°107 | 6,041 | 2,911 | **96** | **96** |
| **2026-08-30 (n°108, anchor)** | n°108 | **6,100** | **2,950** | **59** | **59** |

**An independent WHO aggregation lands exactly.** `effectiveness_summary.json` entry 16 records WHO's global account (1 August 2026, data as at 30 July) stating that the highest weekly total so far was **567 cases and 296 deaths**. On this reconstruction, the Sunday week 20–26 July after removing the 22 July harmonisation lump is **567 cases and 296 deaths** — both to the unit. That is a direct, independent confirmation of the lump quantification used below (WHO's date label differs by four days; the pair does not).

### 2.4 Uganda provenance

`data/processed/uganda/numerical_data_uganda_numerical_values.csv`, row `2026-07-28`: `cumulative_confirmed_cases 20`, `cumulative_deaths 2`, `active_contacts_under_follow_up 0`, `contacts_completed_21_day_follow_up 821` of `contacts_listed_all_time 831`, `recoveries 18`, `current_admissions 0`, `imported_cases 15`, `local_cases 5`, `total_persons_tested 3,525`. `numerical_data_uganda_metadata.json` gives `dashboard_as_of_date: 2026-07-28` with `dashboard_updated_relative: "Updated 35 days ago"` — the dashboard has not moved since the end-of-outbreak declaration and holds only two snapshot rows. `numerical_data_uganda_cases.csv` shows the last new confirmed case on **2026-06-21** (19 → 20) and **37 subsequent reported days of zero**; **10.0 weeks** of zeros to the DRC anchor date. WHO's 21 cases / 3 deaths includes one probable case and death; on the confirmed basis the anchor is **20 / 2**.

---

## 3. Horizons

Week-endings for this outbreak are **Sundays**, verified three ways in-repo: WHO's weekly external situation reports carry "data as of" 26 July, 2 August, 9 August and 16 August 2026, all Sundays seven days apart; INSP's notification-week epidemic curve runs on ISO weeks; and WHO ESR 14's 21-day window "27 July – 16 August" is exactly three Sunday weeks on the reconstruction. The next four Sunday week-endings on or after forecast_date 2026-09-01:

| horizon | horizon_date | weekday | DRC days_from_anchor | Uganda days_from_anchor |
|---|---|---|---|---|
| +1 | 2026-09-06 | Sunday | 7 | 40 |
| +2 | 2026-09-13 | Sunday | 14 | 47 |
| +3 | 2026-09-20 | Sunday | 21 | 54 |
| +4 | 2026-09-27 | Sunday | 28 | 61 |

`+0` is the anchor date, so `cumulative = anchor + running sum of the block-new medians` holds exactly for both countries and both metrics (enforced in the model and re-checked by the validator). **Unlike the last three runs, all four DRC blocks are clean 7-day weeks** — no weekly-equivalent rescaling is needed anywhere.

---

## 4. Reporting artefacts identified, and how each is handled

1. **The 22 July 2026 provincial-database harmonisation** (treatment unchanged). `context_summary.json`: INSP integrated the harmonised Ituri and North Kivu provincial databases, raising cumulative confirmed cases from 2,536 to 2,905 and confirmed deaths from 1,033 to 1,269 in a single day, footnoting that the increases *"do not reflect only the notifications of the last 24 hours"*; WHO quantified the batch component as **272 cases and 174 deaths**. → Removed from the trend fit ("organic" throughout), and independently validated by the WHO 567/296 weekly figure in §2.3. The anchor keeps the full reported 6,100 / 2,950, because the forecast target is the reported series.
2. **No anchor-day truncation to correct for this week.** The single most important artefact of the last run was a half-throughput anchor day. There is nothing equivalent here: on 30 August Ituri received and analysed **311 samples** (against a 24–30 August mean of 281 and a 17–23 August mean of 294) and North Kivu **199** — its largest daily volume of the period. λ₀ is therefore calibrated to the observed block with **no upward correction**.
3. **Right-truncation and continuing one-sided upward harmonisation.** Ituri treatment-centre deaths carried as "to be allocated" by health zone grew **280 (25 Aug) → 314 (29 Aug) → 329 (30 Aug)**; INSP's standing caution about notification delay and progressive data consolidation persists; Africa CDC's briefs of 27 and 28 August explicitly call for discordant or "unventilated" data to be reconciled quickly. → Modelled as a recurring **stochastic lump**, P = 0.13 per week (from 0.15 — six weeks have now passed with only single-case corrections), size lognormal median 80, log-sd 0.85 (5–95% ≈ 19–330), death share U(0.45, 0.75), plus a **death-only** harmonisation P = 0.18 per week, lognormal median 12. Strictly one-sided upward.
4. **Suppression: reporting completeness in the extension provinces is deteriorating, not improving.** Haut-Uélé's point-of-entry reporting collapsed to **36% (4 of 11 reports) on 30 August** with six control points transmitting no data; its contact follow-up fell to **57.4% on 29 August**; Bas-Uélé's follow-up ran 60–63% all week, the weakest of the six provinces; South Kivu transmitted no alert data at all on 26, 28 and 30 August; on 29 August the national alert table covered only five of six provinces and just **77.4% of alerts were verified**. → Modelled as a **suppression** event, P = 0.22 per week, multiplier U(0.70, 0.93) on that block's notifications, 55% of the suppressed count recovered in the following block.
5. **Day-of-week effects, and why they matter less this week.** Over the last 35 days the organic notified-case multipliers are Mon 0.972, Tue 1.129, Wed 1.045, Thu 0.899, Fri 1.083, Sat 1.019, **Sun 0.853**. The anchor is a **Sunday** — the weakest reporting day — so raw daily log-linear fits ending on it are deflated, and §5.4 reports the day-of-week-adjusted panel. **Sunday-to-Sunday blocks are day-of-week balanced by construction**, so the block ratios in §5.2 are immune to this entirely; they are the primary estimator this week for that reason.
6. **Persistent internal inconsistencies** (widen the intervals, not correctable). SitRep n°103's key messages state 5,656 / 2,715 while its own tables state 5,713 / 2,744; Africa CDC's executive briefs on the data of 25–28 August carry inconsistent report numbers (No. 99, 104, 101, 102) citing DRC situation reports No. 103, 104, 104, 106; Africa CDC heads its briefs "read the contact follow-up rate with caution" while the national denominator swings **21,959 → 25,015 → 22,463 → 24,330** contacts in four days.

---

## 5. DRC — the growth read, with arithmetic

All figures below come from `2026-09-01_numbers-forecast-full_fit.py` on the reconciled series, with the 22 July lump removed and multi-day gaps spread evenly ("organic").

### 5.1 Sunday week-ending blocks (the primary estimator)

| Week ending | Organic new cases | Organic new deaths | case ratio | death ratio | κ = D/C |
|---|---|---|---|---|---|
| 2026-07-05 | 320 | 142 | — | — | 0.441 |
| 2026-07-12 | 339 | 198 | 1.058 | 1.399 | 0.584 |
| 2026-07-19 | 460 | 248 | 1.357 | 1.253 | 0.539 |
| 2026-07-26 | **567** | **296** | 1.233 | 1.194 | 0.522 |
| 2026-08-02 | 540 | 270 | 0.952 | 0.912 | 0.500 |
| 2026-08-09 | 579 | 304 | 1.072 | 1.126 | 0.525 |
| 2026-08-16 | **640** | **367** | 1.105 | 1.207 | 0.573 |
| 2026-08-23 | 563 | 302 | **0.880** | **0.823** | 0.536 |
| **2026-08-30 (anchor)** | **516** | **270** | **0.917** | **0.894** | **0.523** |

`sd(log weekly case ratio) = 0.138` over the eight completed ratios. Mean log ratio over the **last two weeks = −0.1077/week (×0.898)**; over the **last three weeks = −0.0384/week (×0.962)**, because the third week back is the 640 peak.

Rolling 7-day organic totals, windows ending 7 Aug → 30 Aug:
`cases  535 546 579 575 593 612 607 634 651 640 656 642 625 648 615 569 563 551 505 504 488 487 527 516`
`deaths 295 303 304 310 327 334 327 356 365 367 359 348 332 343 334 317 302 295 268 270 267 256 269 270`

**Read.** The rolling case total peaked at **656 on 17 August**, fell to a trough of **487 on 28 August** (−25.8%), and has since risen to **527** and **516**. The rolling death total peaked at **367 on 16 August**, troughed at **256 on 28 August**, and stands at **270**. Two consecutive negative block ratios is the clearest decline signal of the outbreak so far — but the last four days are flat-to-up (82, 96, 59 cases on 28–30 August against a week mean of 74), and one high day (29 August, 96 cases) is enough to turn the short-window regressions positive. **This is a decline that has paused, not a decline that is accelerating.**

### 5.2 The decline is real, not a detection artefact — the denominator test

The threshold framework in `flexible_summary.json` entry 71 (Preprints.org, 3 Aug 2026, `https://doi.org/10.20944/preprints202608.0100.v1`) asks for a 5-percentage-point positivity change or a 20% volume change before positivity may be read as transmission. Applying it province by province, from the INSP laboratory record parsed out of `npi_summary.json` and `context_summary.json`:

| Province | 17–23 Aug | 24–30 Aug | change |
|---|---|---|---|
| **Ituri** samples analysed | 1,765 over 6 reported days (294/day) | 1,686 over 6 reported days (281/day) | **−4.4%** |
| **Ituri** positivity | 350 / 1,765 = **19.8%** | 300 / 1,686 = **17.8%** | **−2.0 pp** |
| **North Kivu** samples analysed | 791 over 6 days (132/day) | 1,089 over 6 days (182/day) | **+37.7%** |
| **North Kivu** positivity | 107 / 791 = **13.5%** | 101 / 1,089 = **9.3%** | **−4.2 pp** |
| National confirmed cases | 563 | 516 | −8.3% |
| National confirmed deaths | 302 | 270 | −10.6% |

Neither positivity threshold is crossed on its own, so the fall cannot be *attributed* to falling transmission from positivity alone. What the table establishes decisively is the **negative**: the denominators held or grew. **North Kivu is the clean case** — testing volume up 38% and positives down 6%, which is the opposite of a detection artefact, and its daily positivity closed the period at **4.0% (8 of 199) on 30 August**, the lowest of the outbreak. Ituri held its volume within 5% and shed 2 pp of positivity. National contact follow-up ran 82–87% on a growing denominator (21,109 of 25,015 on 28 August; 21,002 of 24,330 on 30 August), and daily alert volumes stayed at 1,628–2,033. The turn is judged **real and now two weeks old, but modest and currently stalled**.

### 5.3 Log-linear fits of the daily organic notification rate (windows end at the anchor)

| Window | cases r/wk (raw) | cases r/wk (**DOW-adj**) | fitted level (adj) | deaths r/wk (adj) | deaths level |
|---|---|---|---|---|---|
| 7 d | +0.114 | **+0.254** | 569 | 0.000 | 270 |
| 10 d | +0.073 | **+0.126** | 547 | +0.025 | 278 |
| 14 d | −0.106 | **−0.071** | 499 | −0.079 | 263 |
| 21 d | −0.100 | **−0.085** | 498 | −0.128 | 256 |
| 28 d | −0.048 | **−0.039** | 524 | −0.048 | 278 |

The 7- and 10-day panels are positive and the 14-, 21- and 28-day panels negative. That sign flip *is* the information: the fortnight declined, the last week and a half did not. Averaging the three windows long enough to contain more than one reporting cycle (14/21/28 d) gives **−0.065/week**; the two-week block ratio gives **−0.108**; the province mixture below gives **−0.085**.

### 5.4 Provincial decomposition — the structural floor on how fast the national count can fall

| Province | wk ending 16 Aug | wk ending 23 Aug | wk ending 30 Aug | week-on-week |
|---|---|---|---|---|
| Ituri | 496 | 398 | **361** | **−9.3%** |
| North Kivu | 112 | 121 | **108** | **−10.7%** |
| Haut-Uélé | 28 | 41 | **41** | **0.0%** |
| Tshopo | 4 | 0 | 4 | — |
| Bas-Uélé | 1 | 1 | 2 | — |
| **total** | **641** | **561** | **516** | **−8.0%** |

This is the single biggest change from last week's read: **North Kivu has stopped being the growing component.** Last run it was flat and modelled as supercritical (Rt 1.23 in the in-repo hierarchical Bayesian estimate for the week of 6 August, `flexible_summary.json` entry 111); this week it fell 10.7% on 38% more testing. Haut-Uélé is flat at 41/week and Tshopo/Bas-Uélé contribute 6/week between them.

A mixture projection carrying Ituri at −9.3%/week, North Kivu at −10.7%/week and the remaining three provinces flat at 47/week gives national weekly totals **471 → 430 → 393 → 360**, i.e. weekly ratios 0.912, 0.913, 0.914, 0.915 — a decline that is almost exactly constant because the extension-province floor and the shrinking Ituri share offset each other. Holding North Kivu flat instead gives **482 → 452 → 424 → 399** (ratios 0.935 → 0.941), a decline decelerating from −6.5% to −5.9%. The two variants bracket the damping parameter.

### 5.5 Central projection

Damped-rate model: over a block of length Δ weeks the notification rate evolves as `ρ → ρ·e^{rΔ}` with block incidence `ρ·(e^{rΔ}−1)/r`, and `r → r·φ^Δ`, so the growth rate decays geometrically toward zero. Monte-Carlo structure and percentile prediction intervals follow **Worden L, Wannier R, Hoff NA, et al., *PLoS Negl Trop Dis* 13(8):e0007512, 2019**; parameter uncertainty is propagated into the forecast by ensemble simulation in the sense of **Chowell G, *Infect Dis Model* 2(3):379–398, 2017**. The choice of a damped-rate model rather than a saturating curve is taken from **Roosa, Tariq, Yan, Hyman & Chowell, *J R Soc Interface* 17(169):20200447, 2020**, whose 29 weekly 1-to-4-week-ahead forecasts of the 2019 DRC Ebola outbreak reached only **80.6%** prediction-interval coverage in the decline phase and found that **"the Richards model would have failed to capture the continued endemic state observed"** had it been run on. A median that flattens is the right shape for an outbreak with 60 affected health zones, a 41/week extension-province floor and 12–18% contact ascertainment; a median that terminates is not.

Parameters:

- **λ₀ = 532 organic cases/week** at the anchor, lognormal log-sd 0.10, truncated [330, 845]. This is calibrated so that under **zero growth the model's median *reported* block reproduces the observed 516** — the artefact processes of §4.3–4.4 are net slightly negative in the median, and λ₀ corrects for that rather than adding an unearned uplift. No truncation correction is applied (§4.2).
- **r₁ = −0.080/week** (×0.923), Normal sd **0.19**, truncated [−0.52, +0.40]. Centred between the 14-/21-/28-day day-of-week-adjusted fits (mean −0.065) and the two-week block ratio (−0.108), and essentially on the province-mixture rate (−0.088). The band covers flat (+0.42 sd), the 3-week block ratio (−0.038, +0.22 sd), the 10-day fit (+0.126, +1.08 sd), the 2-week block ratio (−0.108, −0.15 sd), a renewed +0.20/week (+1.47 sd) and a sustained −0.30/week collapse (−1.16 sd).
- **φ = 0.90/week**, Normal sd 0.15, truncated [0.60, 1.12]. The decline attenuates toward flat, bracketed by the two mixture variants in §5.4; φ > 1 (an accelerating decline) is admitted in the tail.
- Process noise log-sd **0.14** per block, essentially the empirical 0.138.
- Plus the lump (§4.3) and suppression (§4.4) processes.
- **No hard turning point is imposed.** The median path is a shallow, decelerating decline: weekly new cases **479 → 459 → 433 → 413** against the 516 observed at the anchor, i.e. −20% over four weeks, while the modelled growth *rate* decays from −8.0%/week to −7.2%, −6.5% and −5.8%.

**Median reported new cases:** **479, 459, 433, 413.** **Median reported cumulative cases:** 6,579 → 7,038 → 7,471 → **7,884** (1.29× the anchor by 27 September).

### 5.6 Deaths and the CFR

Deaths lag cases only a little in this outbreak because most fatal cases are ascertained at or after death. Across the anchor week INSP's split of the day's confirmed deaths into community post-mortem swabs and intra-CTE deaths runs 11+18 (25 Aug), 35+7 (26), 23+15 (27), 24+14 (28), 41+8 (29), 19+20 (30) — **153 of 270 (56.7%) community deaths confirmed by swab**, which enter the case and death cumulatives in the same report. The laboratory record says the same: of Ituri's new confirmations, 12 of 34 were already deceased on 25 August, 21 of 52 on 26 August, 14 of 43 on 27 August, 17 of 66 on 28 August, 28 of 61 on 29 August and 12 of 44 on 30 August.

New deaths in block *w* are therefore modelled as **κ·(0.65·C_w + 0.35·C_{w−1})** plus the death share of any lump. The clinical parameter behind the weights is a median onset-to-death of **8 days (IQR 7–11)** in laboratory-confirmed EVD (Bah et al., *NEJM* 2014), sub-generation-time against a **mean serial interval of 15.3 ± 9.3 days** equal to the estimated mean generation time (WHO Ebola Response Team, *NEJM* 371(16):1481–95, 2014) — which is what makes a mostly-contemporaneous weekly mapping legitimate. The BDBV-specific mean incubation benchmark of **6.3 days (95% CI 5.2–7.3)** (Bongiovanni et al., *Int J Infect Dis*, final version 6 August 2026, `flexible_summary.json`) is consistent with a weekly projection step.

Marginal (organic) deaths per notified case:

| Trailing window | 1 wk | 2 wk | 3 wk | 4 wk | 5 wk |
|---|---|---|---|---|---|
| κ (contemporaneous) | 0.523 | 0.530 | 0.546 | 0.541 | 0.533 |

Solving `D_w = κ·(0.65·C_w + 0.35·C_{w−1})` block by block gives κ = 0.595 (12 Jul), 0.594 (19 Jul), 0.559 (26 Jul), 0.491 (2 Aug), 0.538 (9 Aug), 0.593 (16 Aug), **0.512 (23 Aug)**, **0.507 (30 Aug)**; six-block mean 0.533, last two 0.509. **κ ~ lognormal(median 0.520, log-sd 0.10), truncated [0.40, 0.72]** — between the lag-solved recent pair and the six-block mean, leaning recent.

**Why κ ≈ 0.52 sits at the top of the historical BDBV band, and why the upper truncation is 0.72.** Three independent historical anchors:
- **25–51%**: PRISMA-ScR scoping review of the 2007–2026 BDBV evidence base (Boatemaa, Osei & Forkuo, *BMC Infect Dis*, 9 July 2026, `https://doi.org/10.1186/s12879-026-13977-1`), corroborated by US CDC's MMWR risk assessment (11 June 2026) at 25–50%.
- **40%**: 2007 Uganda outbreak — 17 deaths among 43 acute-specimen-confirmed cases (MacNeil A, Farnon EC, Wamala JF, et al., *Emerg Infect Dis* 16(12):1969–1972, 2010, `https://doi.org/10.3201/eid1612.100627`).
- **54.8% overall / 50.0% among hospitalised confirmed cases**: 2012 Isiro, DRC BDBV outbreak (Kratz T, Roddy P, Tshomba Oloma A, et al., *PLoS ONE* 10(6):e0129333, 2015, `https://doi.org/10.1371/journal.pone.0129333`). **This licenses an upper tail above 51%** — a Congolese BDBV outbreak has previously run at 54.8%.

The current 48.4% sits at the top of the review band because ascertainment is death-weighted and because North Kivu's provincial confirmed-case fatality has run near 55–67% against Ituri's ~42–43%. `flexible_summary.json` entry 38 (medRxiv, `https://doi.org/10.64898/2026.07.28.26359162`) is the reason no clinical interpretation is placed on these ratios: health-zone fatality ratios in this outbreak *"index surveillance heterogeneity, ascertainment and administrative reporting rather than biological severity or care quality"*.

**Median reported new deaths:** **260, 247, 234, 223.** **Median reported cumulative deaths:** 3,210 → 3,457 → 3,691 → **3,914**.

**Implied CFR, path-consistent** (joint percentiles computed within each simulated path, not band corners):

| horizon | 5% | 25% | 50% | 75% | 95% |
|---|---|---|---|---|---|
| +1 (6 Sep) | 47.8% | 48.4% | 48.8% | 49.2% | 49.8% |
| +2 (13 Sep) | 47.6% | 48.5% | 49.1% | 49.7% | 50.7% |
| +3 (20 Sep) | 47.4% | 48.6% | 49.4% | 50.2% | 51.4% |
| +4 (27 Sep) | 47.2% | 48.7% | 49.6% | 50.5% | 52.0% |

The cumulative CFR rises from 48.36% to a median **49.6%**, extending the observed path 45.6% (8 Aug) → 47.4% (16 Aug) → 47.9% (22 Aug) → **48.4%** (anchor) with the automatic deceleration a growing denominator produces. The 90% ceiling (52.0%) stays below the 2012 Isiro figure of 54.8%; the floor (47.2%) is just below the anchor, which is right because the marginal ratio (0.52) exceeds the cumulative one (0.484) only slightly. Median marginal deaths per case across the four blocks is 0.538–0.543.

### 5.7 External sanity checks against independent models

- `flexible_summary.json` entry 5 (Chamla et al., WHO, *Lancet Infect Dis*, 25 June 2026): stochastic SEIRD central scenario of about **8,210 cases by September 2026**. The +4 median of 7,884 confirmed cases at 27 September is 4% below it, inside the upper half of the 50% band.
- `flexible_summary.json` entry 4 (US CDC MMWR, 11 June 2026, `https://www.cdc.gov/mmwr/volumes/75/wr/mm7522e1.htm`): median R₀ **2.51 (IQI 2.27–2.82)**; by 22 August 2026 under 70% isolation "94% of simulations projecting <10,000 cases" and "90% of simulations projected <2,000 deaths". Reported deaths on 22 August were 2,642, so the DRC has run **worse than the 70%-isolation scenario** throughout; that remains true at every horizon here.
- WHO's 100-day statement (24 August) puts the outbreak's **daily average at around 90 confirmed cases over the first three months**, against a reconciled **73.7/day** over the anchor week and a median **63.7/day** across the forecast horizon.
- `flexible_summary.json` entry 111 (medRxiv, 22 August 2026, Verheyden & Nzanzu Mudogo) gives Rt for the week of 6 August as Ituri 0.91 (0.68–1.24), North Kivu 1.23 (0.87–1.72), Haut-Uélé 1.79 (1.24–2.67). Its North Kivu estimate is now two and a half weeks stale and the province has since fallen 10.7% on 38% more testing, so it is used only as a reminder that the extension provinces can still turn supercritical — a reason the upper tail is fat, not a reason to raise the median.
- Against all of this stands the **IHR Emergency Committee's own framing**: the 18 August meeting, reported 28 August, called the *"continuing rapid growth and geographic expansion in the DRC"* of grave concern and warned that without a rapid change in trajectory the epidemic risks exceeding the 2013–2016 West Africa epidemic. That assessment rests on data to roughly mid-August, i.e. up to and including the 640-case peak week, and predates both declining weeks. It is recorded as the strongest in-repo statement pointing the other way, and it is one reason the 90% upper bound at +4 is 9,766 rather than 9,000.

### 5.8 Scenario coverage audit of the DRC cumulative-case band

Run by the model script; a calibration check, not additional forecasts. Scenarios are deliberately **undamped**, so they run harder than the median path in both directions.

| Scenario | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| Flat at the observed anchor block (516/wk) | 6,616 **50%** | 7,132 **50%** | 7,648 **50%** | 8,164 **50%** |
| 2-week block ratio, undamped (−0.108/wk) | 6,563 **50%** | 6,979 **50%** | 7,353 **50%** | 7,688 **50%** |
| 3-week block ratio, undamped (−0.038/wk) | 6,597 **50%** | 7,074 **50%** | 7,534 **50%** | 7,977 **50%** |
| DOW-adj 14-day fit (499/wk, −0.071) | 6,565 **50%** | 6,998 **50%** | 7,401 **50%** | 7,777 **50%** |
| DOW-adj 21-day fit (498/wk, −0.085) | 6,557 **50%** | 6,978 **50%** | 7,363 **50%** | 7,718 **50%** |
| DOW-adj 28-day fit (524/wk, −0.039) | 6,604 **50%** | 7,089 **50%** | 7,555 **50%** | 8,003 **50%** |
| DOW-adj 10-day fit (547/wk, +0.126) | 6,720 in 90% | 7,424 in 90% | 8,222 in 90% | 9,128 in 90% |
| Province mixture (Ituri −9.3%, NK −10.7%, rest flat) | 6,571 **50%** | 7,001 **50%** | 7,394 **50%** | 7,754 **50%** |
| Prior run's central path (−0.05/wk from 585) | 6,656 **50%** | 7,186 **50%** | 7,689 **50%** | 8,168 **50%** |
| Renewed undamped growth +0.20/week | 6,730 in 90% | 7,500 in 90% | 8,440 in 90% | 9,589 in 90% |
| Sustained undamped decline −0.25/week | 6,502 **50%** | 6,815 in 90% | 7,059 in 90% | 7,248 in 90% |
| Sustained undamped decline −0.40/week | 6,446 in 90% | 6,678 **outside** | 6,833 **outside** | 6,937 **outside** |

Deliberate: every credible level-and-rate estimator, the province mixture and the prior run's discarded central path sit inside the **50%** band throughout; the short-window positive fit, a sustained undamped +20%/week and a sustained undamped −25%/week all sit inside the **90%** band throughout. Only a sustained undamped −40%/week collapse — three times faster than the fastest weekly fall this outbreak has ever recorded (×0.880) — falls outside.

---

## 6. What moved the trend and the interval width (qualitative evidence)

**Supporting the decline, and deepening the lower tail:**
- **Ring infection prevention in the epicentre has genuinely improved.** Ituri ring opening ran **21 of 101 rings (20.8%) on 25 August** but **27 of 52 (51.9%) on 27 August, 29 of 33 (87.9%) on 28 August and 33 of 45 (73.3%) on 29 August** before falling back to 18 of 41 (47%) on 30 August. Household decontamination ran 67–95% across the week and health-facility decontamination 93–100%. That is a step change from the 20–39% ring coverage of the preceding fortnight.
- **North Kivu's laboratory yield collapsed while its throughput rose** — 182 samples/day for 9.3% positivity, ending at 4.0% on 30 August (§5.2). Its case count fell 10.7%.
- **Ituri's treatment centres are decompressing.** INSP records Ituri at **550 patients for 978 beds (56.2%) on 29 August** and **524 for 978 (53.6%) on 30 August**, with 34 recoveries on 29 August and 39 patients nationally declared recovered after two negative tests that day.
- **National contact follow-up recovered above threshold at the anchor** — 86.3% (21,002 of 24,330) on 30 August, with Ituri at 89.4% and Tshopo 100%, and 94.7% of the day's 1,628 alerts verified.
- **Capacity keeps arriving.** Tshopo received a first batch of Ebola medicines with Enabel support and vaccination kits on 28 August; UNICEF delivered 13 tonnes of IPC/WASH inputs and six 4×4 vehicles to North Kivu on 24 August; JHPIEGO donated sampling kits and laboratory consumables in Tshopo and the Kisangani public-health laboratory (IMBOLO) was installed on 26 August.

**Pushing back against a fast decline, and fattening the upper tail:**
- **Vaccination cannot bend this curve inside the horizon, and it is not modelled as doing so.** The first Gavi-financed **16,520 Ervebo doses of 50,120 expected** arrived at N'djili on 21 August; vaccination of frontline workers launched at Buta (20 people, 26 August) and Makiso-Kisangani (**122 people, 27 August**), with kits and briefings continuing to 30 August. But WHO's guidance, recorded in `pharma_summary.json`, "continues to state that the licensed ERVEBO vaccine **should not be used programmatically for Bundibugyo virus disease**, as available evidence is insufficient to establish meaningful cross-protection". BDBV-specific vaccines are at Phase I (ChAdOx1 BDBV, first participant 24 July; Moderna mRNA-1469, Canada, 4 August). Roughly 142 frontline workers vaccinated with a product of unestablished cross-protection is not a mechanism for a four-week national decline. **No pharmaceutical turning point is built into the central path.**
- **Surveillance in the extension provinces is getting worse, not better.** Haut-Uélé's point-of-entry reporting fell to 36% on 30 August with six control points silent and a Saturday/Sunday closure at Doko; its contact follow-up hit 57.4% on 29 August; Bas-Uélé held 60–63% all week and still has no standards-compliant treatment centre and no case-management partner; South Kivu reported no alert data on 26, 28 and 30 August. Haut-Uélé's own laboratory positivity ran **22.6–35.2%** on 17–31 samples a day — finding cases at the top of a tiny denominator, which is the signature of under-detection, and the reason the upper tail is fat.
- **Post-mortem ascertainment is still being lost.** Ituri recorded **nine swab failures on 30 August** (48 bodies swabbed on 83 alerts, 62 safe burials); the body intercepted at the Magambe point of control in Haut-Uélé was released by security before swabbing on 26 August and INSP repeated the incident through 30 August; a body was snatched from the Pawa treatment centre and intercepted by police at PK 8; Haut-Uélé has mapped **10 of its 24 health areas as resistance areas**. Every un-swabbed body is a confirmed death that never enters the series.
- **Violence and absconding continue.** A community-animation-cell president was **murdered** in Mangothe (Beni) in the reports of 26–27 August; all Beni morgues were placed under permanent security on 24 August after the Ngalika morgue was stoned and a body removed; response teams were assaulted at Isiro and Pawa on 24 and 25 August; three detainees escaped at Isiro on 29 August and were still being searched for on 30 August; the Avakubi point of control was non-functional for security reasons on 26–28 August, leaving one of Ituri's 11 strategic crossings operating without interruption.
- **Health-worker infections stepped up.** Africa CDC's continental indicators moved from 167 infections / 47 deaths (to 25 August) to **174 infections (170 in DRC) and 49 deaths** for 26–28 August.
- **A mass-gathering pressure point falls squarely inside the horizon.** The school year opens **1 September** — the forecast date itself. Preparation is recorded in provinces with active transmission: 457 heads of school establishments briefed in North Kivu on 28 August, 43 school inspectors trained in Bunia on 25 August, 78 children sensitised at Nia-Nia on 29 August. `effectiveness_summary.json` rates the differentiated-reopening measure `too_early` with no coverage data.
- **North Kivu's treatment capacity is over-saturated** — 282 patients for 220 CTE/CT beds (**128.2%**) on 30 August, with the Bambu and Nizi CTEs and the Kigonze and Lolwa CTs in Ituri also saturated. Saturation suppresses admissions and therefore confirmations.
- **Ascertainment is believed to be 30–40%.** `other_findings_summary.json`: AP copy (21 August) quotes Africa CDC's Yap Boum saying only 30–40% of cases have been detected, consistent with but narrower than the earlier WHO-attributed two-to-four-times range. That does not change the *reported*-count target, but it means the reported series can move for ascertainment reasons alone.

**Mobility data** (`data/raw/bdbv2026_mobility_data`) is used for structure only: `manifest.json` `checked_at` is still **2026-07-27T00:18:32Z**, unchanged for five consecutive runs, with OSRM matrices at `period 2026-03`, IOM DTM weekly matrices ending 2025-12-22 and Flowminder relocation matrices 2026-03 → 2026-04. Its one direct quantitative use is the Uganda re-importation hazard (§7).

---

## 7. Uganda

The chain is closed and now formally over on both clocks: last confirmed case **2026-06-21** (**10.0 weeks** of zeros to the DRC anchor date), 0 active contacts, 821 of 831 contacts through 21-day follow-up, 18 recoveries, 0 admissions, declared over by the Ministry of Health on **28 July 2026** and — per ECDC's CDTR week 35 — **by WHO on 25 August 2026** after the full 42 days. The **median is therefore 0 new confirmed cases and 0 new confirmed deaths at every horizon**, with cumulative medians at **20 / 2**.

**At-risk window.** Uganda's anchor is 2026-07-28, so `+1` is nominally 40 days. But in-repo evidence rules out a Ugandan confirmed case through at least **28 August 2026** (ECDC CDTR week 35 covering 22–28 August: "no new cases have been reported since 21 June 2026"; the IHR EC report of 28 August commending Uganda for control with no new cases). The hazard is therefore applied only from **29 August**, giving at-risk windows of **8, 7, 7 and 7 days** at +1…+4.

**Hazard.** Two things move in opposite directions. DRC national incidence fell again (563 → 516 organic cases/week, ×0.917), lowering importation pressure. But **border-zone activity is if anything higher**: of the seven Uganda–DRC points of entry in the mobility mirror, four are attached to DRC health zones with a confirmed case in the trailing 21 days — **Mutwanga/Mpondwe (7,326 passengers/week, last case 21 Aug), Aru/Vurra (3,964, 28 Aug), Ariwara/Odramacaku (3,137, 17 Aug) and Boga/Ntoroko (1,846, 24 Aug)** — for an exposed crossing volume of **16,273 of 30,500 passengers/week (53%)**, against ~14,400/week at the last run. Mahagi/Goli (4,150/week) has been silent since 27 July and Kamango/Busunga (9,158/week) and Binza/Busanza have never been affected. Net: the hazard is set at **0.075 per week** (from 0.08), a small reduction reflecting falling national incidence against slightly higher border exposure and 10 weeks with no importation. Cluster size geometric (continuation 0.55, mean 2.2); deaths per confirmed case 0.35 in a fresh cluster (Uganda's realised confirmed CFR was 2/20 = 10% under full institutional quarantine, so 0.35 is pessimistic-but-plausible rather than the historical BDBV 25–51%).

Simulated cumulative probabilities: **P(≥1 new confirmed case) = 8.2%, 14.9%, 21.0%, 26.7%** at +1…+4; **P(≥1 new confirmed death) = 4.5%, 8.3%, 11.9%, 15.4%**.

**Upper bounds and the two enforced floors.** Cumulative case upper bounds are hazard-derived and widen naturally (22, 22, 23, 24); cumulative death upper bounds are 3, 3, 3, 4. For the *new* rows the raw simulated 95th percentile is 0 in every block, because a single block's importation probability is 7–8%. Displaying zero upside for a live hazard is exactly what the task forbids, so a documented floor applies: **Uganda new-case hi90 = 2 and new-death hi90 = 1 at all four horizons** — the size of the smallest cluster the model would generate, not a percentile.

**Where the data are too thin for a defensible forecast.** There is **no post-declaration Ugandan surveillance series in the repo** — no ongoing testing volumes, no border-screening time series, no alert counts, and a dashboard that has not moved in 35 days. The re-importation hazard is a **judgement** anchored on DRC-side crossing volumes, on the border health zones' confirmed-case dates and on the single observed importation chain in the 15 weeks since Uganda's index case — **not an estimate from Ugandan data**. Treat the Uganda upper bounds as order-of-magnitude. `other_findings_summary.json` and `flexible_summary.json` entry 164 also record an unresolved dispute over the date of Uganda's last case (21 June vs 16 July) and over which declaration is authoritative, so the formal clock cannot be pinned from the repo either.

---

## 8. Results

`forecasts/numbers/2026-09-01_full.csv` — 32 rows, 16 per country. Median **[50% interval]** (90% interval). All four DRC blocks are clean 7-day Sunday weeks.

**DRC — anchor 2026-08-30: 6,100 cases / 2,950 deaths.**

| metric | type | +1 (6 Sep) | +2 (13 Sep) | +3 (20 Sep) | +4 (27 Sep) |
|---|---|---|---|---|---|
| cases | new | **479** [398–576] (304–752) | **459** [349–601] (238–878) | **433** [302–617] (180–1,021) | **413** [265–634] (137–1,178) |
| cases | cumulative | **6,579** [6,498–6,676] (6,404–6,852) | **7,038** [6,871–7,264] (6,682–7,661) | **7,471** [7,194–7,870] (6,890–8,629) | **7,884** [7,476–8,496] (7,052–9,766) |
| deaths | new | **260** [225–304] (183–387) | **247** [194–314] (139–444) | **234** [170–324] (107–514) | **223** [148–333] (82–593) |
| deaths | cumulative | **3,210** [3,175–3,254] (3,133–3,337) | **3,457** [3,379–3,563] (3,289–3,750) | **3,691** [3,561–3,882] (3,413–4,233) | **3,914** [3,719–4,209] (3,509–4,801) |

Weekly new-case medians **479, 459, 433, 413** against 516 observed at the anchor; weekly new-death medians **260, 247, 234, 223** against 270 observed. (The +1 death figure exceeds a naive κ×479 because the 0.35 lag weight still carries the anchor week's 516 cases.)

**Uganda — anchor 2026-07-28: 20 cases / 2 deaths.**

| metric | type | +1 | +2 | +3 | +4 |
|---|---|---|---|---|---|
| cases | new | 0 [0–0] (0–2) | 0 [0–0] (0–2) | 0 [0–0] (0–2) | 0 [0–0] (0–2) |
| cases | cumulative | 20 [20–20] (20–22) | 20 [20–20] (20–22) | 20 [20–20] (20–23) | 20 [20–21] (20–24) |
| deaths | new | 0 [0–0] (0–1) | 0 [0–0] (0–1) | 0 [0–0] (0–1) | 0 [0–0] (0–1) |
| deaths | cumulative | 2 [2–2] (2–3) | 2 [2–2] (2–3) | 2 [2–2] (2–3) | 2 [2–2] (2–4) |

---

## 9. How the prior scored, and what changed

The 2026-08-25 run (anchor 2026-08-22, 5,514 / 2,642) forecast for the 8-day block to **2026-08-30**: new cases **636** [531–757] (405–976), cumulative **6,150** [6,045–6,271] (5,919–6,490); new deaths **341** [296–393] (244–496), cumulative **2,983** [2,938–3,035] (2,886–3,138).

Observed: 6,100 − 5,514 = **586 cases** and 2,950 − 2,642 = **308 deaths**; cumulative **6,100 / 2,950**. Log-interpolating between the published quantiles puts the outturn at roughly the **38th percentile for cases** and the **32nd for deaths** — comfortably inside the 50% band, a small over-prediction.

Percentile outturns over the last three runs: 2026-08-11 ≈ 71st/82nd, 2026-08-18 ≈ 25th/22nd, 2026-08-25 ≈ 38th/32nd. **The model has over-predicted twice running, but by less each time**, and the swing has narrowed. That argues for keeping the correction proportionate: the raw two-week block ratio would license r ≈ −0.108/week, and −0.080 is used.

Six changes:

1. **The anchor moved onto the reporting week-ending.** For the first time in five runs the anchor is a Sunday, so all four blocks are clean 7-day weeks, all four are day-of-week balanced, and there is no weekly-equivalent rescaling and no artefactually wide first block anywhere in the output.
2. **Central growth moved from −5%/week to −8%/week damped, and the level from 585 to 516 (λ₀ 532 after artefact calibration).** Grounded in a second consecutive negative block ratio (0.880 then 0.917), the rolling case total falling from its 656 peak to 516, and day-of-week-adjusted 14-/21-/28-day fits at −0.071/−0.085/−0.039.
3. **North Kivu is no longer the growing component — this is the structural change.** Last run it was flat at 116→118 with an in-repo Rt of 1.23 and was the reason the decline was damped hard toward flat. This week it fell **−10.7% on 38% more testing** and closed at 4.0% positivity. The mixture floor is now Haut-Uélé (41/week, flat) plus Tshopo/Bas-Uélé (6/week), which is why φ is 0.90 rather than 0.88 and why the median declines for all four blocks instead of flattening.
4. **The anchor-day truncation correction is dropped.** Last run's λ₀ sat above the observed block because the anchor day ran at 44% of normal laboratory throughput. This anchor day ran at 111% of the week's Ituri mean and gave North Kivu its largest daily volume of the period, so λ₀ is calibrated to the observed block with no uplift — only a correction for the model's own artefact processes being net slightly negative in the median.
5. **κ cut from 0.545 to 0.520**, on lag-solved block values of 0.512 and 0.507 for the last two weeks against a six-block mean of 0.533; and the CFR ceiling brought down from 53.0% to 52.0% at +4, still below the 2012 Isiro 54.8%.
6. **Both tails re-weighted.** r₁ sd held at 0.19 but re-centred from −0.05 to −0.08, with truncation trimmed from [−0.52, +0.44] to [−0.52, +0.40] — checked so that a sustained undamped +20%/week still sits inside the 90% band at every horizon; process noise cut 0.155 → 0.14, now essentially the empirical 0.138; damping φ raised 0.88 → 0.90 (item 3 above); lump probability cut 0.15 → 0.13 (six weeks without a batch integration); suppression probability held at 0.22 with the multiplier band shifted from U(0.65, 0.92) to U(0.70, 0.93). Uganda's hazard cut 0.08 → 0.075 and its at-risk window re-based to 29 August on the ECDC/WHO end-of-outbreak record.

Unchanged from the prior: the confirmed-only basis; Sunday week-endings; the treatment of the 22 July lump (272 cases / 174 deaths, now independently validated by WHO's own 567/296 weekly pair); the 0.65/0.35 death-lag weights; Uganda's medians of zero and its displayed upper-bound floors.

---

## 10. Sources

**In-repo — every outbreak figure in this forecast traces here:**
- `data/processed/DRC_numerical_data_daily.csv` — DRC daily cumulative confirmed cases/deaths/recoveries, 2026-05-14 → 2026-08-30; **100 usable report-days after the twelve repairs of §2.2**, the last 30 gap-free. The last rows are column-scrambled and the 30 August death total is absent from it entirely.
- `data/processed/DRC_numerical_data_daily_metadata.json` — provenance: the mirrored `INRB-UMIE/BDBV2026-Data` raw CSVs (`latest_date 2026-08-28`, cases 5,945 / deaths 2,862 / recovered 1,327; `api_url https://api.github.com/repos/INRB-UMIE/BDBV2026-Data/contents/data/insp_sitrep/processed?ref=main`) plus `insp_fallback` for data day 2026-08-30 (`https://insp.cd/sitrep-n108-mvebdb-30-08-2026/`, PDF `SitRep_MVEBDB_108_30_08_2026.pdf`, report 108) and 16 `insp_gap_fallbacks` covering 2026-07-12/14/21/24 and 2026-08-05/06/12/13/14/16/18/21/23/27/29/30.
- `data/spread-summaries/spread_summary.json` — DRC country record (`status active`, `last_confirmed_case_date 2026-08-30`) with INSP SitReps **n°100–n°108 quoted day by day** (the source of the anchor and of every daily new-case/new-death and province split used); the health-zone records giving last-confirmed-case dates for Aru (28 Aug), Ariwara (17 Aug), Boga (24 Aug), Mutwanga (21 Aug), Mahagi (27 Jul), Beni/Komanda/Nia-Nia/Wamba/Pawa (30 Aug); the Uganda, Kampala and Wakiso records (`status ended`, last case 21 June, declared over 28 July).
- `data/context-summaries/context_summary.json` — the 22 July harmonisation footnote and WHO's 272/174 batch quantification; the Ituri "to be allocated" death blocks 280/314/329; laboratory volumes and positivity by province and day to 30 August; national contact follow-up 82.4–87.3% on denominators 21,109–25,015; Ituri ring opening 20.8% → 87.9% → 47%; Ituri swab failures and safe-burial counts; the Haut-Uélé and Bas-Uélé reporting collapses; the Magambe body release; the Beni morgue securing and the Mangothe murder; the Isiro escapes; the school-year preparation in North Kivu and Ituri; health-worker infections 167 → 174.
- `data/npi-summaries/npi_summary.json` — the national laboratory record by province and day to 30 August (the §5.2 denominators); alert, swab and safe-burial counts; contact-tracing and active-case-finding narratives.
- `data/pharma-summaries/pharma_summary.json` — bed capacity and occupancy by province and day (Ituri 550/978 then 524/978; North Kivu 282/220 = 128.2%; Bas-Uélé 1/3); recoveries declared on 29–30 August; **Ervebo: 16,520 of 50,120 doses received at N'djili on 21 August; Buta 20 frontline workers vaccinated 26 August; Makiso-Kisangani 122 vaccinated 27 August; kits and briefings 28–30 August**; WHO's standing position that Ervebo should not be used programmatically for BDBV; PARTNERS and EBO-PEP trial status; ChAdOx1 BDBV and mRNA-1469 Phase I.
- `data/web_research/effectiveness_summary.json` — contact-tracing coverage (`not_working`, high confidence, to 31 Aug, incl. Africa CDC's <9% figure); WHO's global post of 1 August giving the **567 cases / 296 deaths** weekly peak used as the §2.3 cross-check; treatment and transit capacity expansion (to 28 Aug); RCCE (to 29 Aug); insecurity limiting reach (to 15 Aug).
- `data/web_research/other_findings_summary.json` — the reported-versus-true-burden gap (WHO 2–4×; Africa CDC's Yap Boum, 21 August, 30–40% detected); the contact-tracing denominator discrepancy; the dispute over the basis of Uganda's declaration.
- `data/web_research/acceptance_summary.json` — safe-burial refusal, treatment-centre avoidance and late presentation, mistrust blocking contact tracing.
- `data/web_research/flexible_summary.json` — entries 4, 5, 24, 38, 71, 111, 149, 155, 164 (cited individually above); BDBV natural-history parameters (mean incubation 6.3 days; corpse handling aOR 3.83, 95% CI 1.78–8.23).
- `data/raw/bdbv2026_mobility_data/manifest.json` (`checked_at 2026-07-27T00:18:32Z`), `README_bdbv2026_mobility_data.md`, `data/cross-border-movements/processed/cross_border__poe_passengers__static.csv` — seven Uganda–DRC points of entry: Kamango/Busunga 9,158, Mutwanga/Mpondwe 7,326, Mahagi/Goli 4,150, Aru/Vurra 3,964, Ariwara/Odramacaku 3,137, Boga/Ntoroko 1,846, Binza/Busanza 919 mean weekly passengers (`retrieved_on 2026-05-18`).
- `data/processed/uganda/numerical_data_uganda_cases.csv`, `numerical_data_uganda_numerical_values.csv`, `numerical_data_uganda_metadata.json` — Uganda anchor 20 / 2 at 2026-07-28, last new case 2026-06-21, 37 subsequent zero days, dashboard "Updated 35 days ago".
- `reasoning/2026-08-25_numbers-forecast-full.md`, `forecasts/numbers/2026-08-25_full.csv` — prior.

**Modelling literature and epidemiological parameters (method only; no current-outbreak figures taken from the web). All verified 2026-09-01.**
- **Roosa K, Tariq A, Yan P, Hyman JM, Chowell G.** *Multi-model forecasts of the ongoing Ebola epidemic in the Democratic Republic of Congo, March–October 2019.* **J R Soc Interface** 17(169):20200447, 2020. `https://doi.org/10.1098/rsif.2020.0447`. Seven models, 29 weekly 1-to-4-week-ahead forecasts; decline-phase coverage **80.6%**; the Richards model **"would have failed to capture the continued endemic state observed"**. The basis for a damped-rate rather than a saturating model, and for expecting ~80% coverage at best in a decline phase — hence deliberately wide bands.
- **Chowell G.** *Fitting dynamic models to epidemic outbreaks with quantified uncertainty.* **Infect Dis Model** 2(3):379–398, 2017. `https://doi.org/10.1016/j.idm.2017.08.001`. Parametric bootstrap: characterise the parameter distribution, then propagate it into the forecast by evaluating f(t+h, Θ̂ᵢ). The justification for reading intervals off the simulated ensemble.
- **Worden L, Wannier R, Hoff NA, et al.** *Projections of epidemic transmission and estimation of vaccination impact during an ongoing Ebola virus disease outbreak in Northeastern Democratic Republic of Congo, as of Feb. 25, 2019.* **PLoS Negl Trop Dis** 13(8):e0007512, 2019. `https://doi.org/10.1371/journal.pntd.0007512`. Stochastic branching process, negative-binomial autoregression, percentile prediction intervals at 1/2/4/8-week horizons. The design template for the Monte-Carlo growth-plus-noise structure.
- **Cori A, Ferguson NM, Fraser C, Cauchemez S.** *A new framework and software to estimate time-varying reproduction numbers during epidemics.* **Am J Epidemiol** 178(9):1505–1512, 2013. `https://doi.org/10.1093/aje/kwt133`. The method behind the in-repo Rt estimate read in §5.7.
- **Viboud C, Simonsen L, Chowell G.** *A generalized-growth model to characterize the early ascending phase of infectious disease outbreaks.* **Epidemics** 15:27–37, 2016. `https://doi.org/10.1016/j.epidem.2016.01.002`. Retired as a central estimator from the previous run onward: the model characterises *"the ascending phase"* over *"approximately 3–5 generations"* and does not extend to later phases. Recorded here so the change is traceable, not re-used.
- **WHO Ebola Response Team.** *Ebola virus disease in West Africa — the first 9 months of the epidemic and forward projections.* **NEJM** 371(16):1481–1495, 2014. `https://doi.org/10.1056/NEJMoa1411100`. Mean **serial interval 15.3 ± 9.3 days**, equal to the estimated mean generation time. Justifies the weekly projection step.
- **Bah EI, Lamah M-C, Fletcher T, et al.** *Clinical presentation of patients with Ebola virus disease in Conakry, Guinea.* **NEJM** 371:40–47, 2014. `https://doi.org/10.1056/NEJMoa1411249`. Median onset-to-death **8 days (IQR 7–11)**. Used with the community-death share to set the 0.65/0.35 death-lag weights.
- **MacNeil A, Farnon EC, Wamala JF, et al.** *Proportion of deaths and clinical features in Bundibugyo Ebola virus infection, Uganda.* **Emerg Infect Dis** 16(12):1969–1972, 2010. `https://doi.org/10.3201/eid1612.100627`. **17 deaths among 43 confirmed cases = 40%.** Lower part of the κ band.
- **Kratz T, Roddy P, Tshomba Oloma A, et al.** *Ebola virus disease outbreak in Isiro, Democratic Republic of the Congo, 2012.* **PLoS ONE** 10(6):e0129333, 2015. `https://doi.org/10.1371/journal.pone.0129333`. Overall CFR **54.8%**, 50.0% among hospitalised confirmed cases. Licenses the CFR upper tail above the 25–51% review band.
- **Boatemaa, Osei & Forkuo.** PRISMA-ScR scoping review of the 2007–2026 BDBV evidence base. **BMC Infect Dis**, 9 July 2026. `https://doi.org/10.1186/s12879-026-13977-1`. Historical BDBV CFR **25–51%**.

---

## 11. Self-check

Run by `..._model.py` (`self-check: PASS`) and independently by `..._validate.py` (`VALIDATION PASS`), which re-derives both anchors and the horizon dates from the repository without importing the model:

- header matches the required schema exactly; **32 rows, 16 per country**; `metric ∈ {cases, deaths}`, `type ∈ {new, cumulative}`, `horizon ∈ {+1…+4}`;
- `lo90 ≤ lo50 ≤ median ≤ hi50 ≤ hi90` at every row, all values non-negative integers;
- both the 50% and 90% interval widths are non-decreasing with the horizon in all eight country × metric × type groups;
- every cumulative bound is ≥ its country's anchor, and every cumulative median equals `anchor + running sum of the new medians`;
- implied cumulative CFR on the DRC median path is 48.8 / 49.1 / 49.4 / 49.6%, inside the data-supported 44–56% band, and the implied marginal deaths-per-case is 0.538–0.543, inside 0.40–0.70;
- `days_from_anchor` equals `horizon_date − anchor_date` for each country at each horizon (DRC 7/14/21/28; Uganda 40/47/54/61);
- the DRC anchor (6,100 / 2,950 at 2026-08-30) is re-derived from INSP SitRep n°108 as quoted in `spread_summary.json` and cross-checked against the `insp_fallback` block of the processed-data metadata, including the identity `2,950 − 2,911 = 39` recovered from the scrambled row.
