# Four-week-ahead numbers forecast — 2026 Bundibugyo virus disease outbreak (DR Congo, Uganda)

- **forecast_date:** 2026-08-25 (run context; Tuesday)
- **Output CSV:** `/home/user/Ebola-Forecast-Claude-all-data-Full/forecasts/numbers/2026-08-25_full.csv` (32 rows = 16 per country)
- **Evidence / diagnostics script:** `/home/user/Ebola-Forecast-Claude-all-data-Full/reasoning/2026-08-25_numbers-forecast-full_fit.py` (rebuilds the series from the repo, writes `2026-08-25_numbers-forecast-full_frame.json`)
- **Model script:** `/home/user/Ebola-Forecast-Claude-all-data-Full/reasoning/2026-08-25_numbers-forecast-full_model.py` (seed 20260825, 200,000 draws; prints `self-check: PASS`)
- **Independent validator:** `/home/user/Ebola-Forecast-Claude-all-data-Full/reasoning/2026-08-25_numbers-forecast-full_validate.py` (re-reads the written CSV and re-derives both anchors from the repo without importing the model; prints `VALIDATION PASS`)
- **Basis:** reported **laboratory-confirmed** cases and **confirmed deaths** (deaths among confirmed cases). Suspected and probable cases, and suspected deaths, are excluded throughout.
- **Prior:** `reasoning/2026-08-18_numbers-forecast-full.md` and `forecasts/numbers/2026-08-18_full.csv`. Used as a prior only; §9 records how it scored and what changed.

This forecast covers reported **counts** only. It is not a forecast of curve-shape change, of geographic spillover, or of under-ascertainment.

**Headline change from the prior run: the curve has turned over.** The 7-day rolling total of confirmed cases peaked at **656 on 17 August** and has fallen to **569 at the anchor**; confirmed deaths peaked at **367 on 16 August** and are at **317**. Both falls (−13.3%, −13.6%) occurred on a **flat laboratory denominator and a wider suspect funnel**, so they are not a detection artefact. The central path is therefore revised from *+8%/week damped growth* to a **plateau tipping into a slow decline** (−5%/week, damping toward flat), and the level is cut from 660 to **585** organic cases per week. The decline is one week old and one of its seven days is a half-throughput reporting day, so the bands are widened rather than the median pushed hard down.

---

## 1. Countries in scope

| Country | Status at forecast_date | Included? | Basis (in-repo) |
|---|---|---|---|
| **DR Congo** | **Active.** `status: active`, `last_confirmed_case_date: 2026-08-22`. Six affected provinces; **57 of the 151 health zones** (37.7%) and 246 of 3,104 health areas, after **Viadana (Bas-Uélé)** became newly affected on 18 August and **Mutwanga (North Kivu)** on 21 August. Ituri concentrates 83.6% of cumulative confirmed cases and 63.6% of the anchor day's new cases. | **Yes** | `data/spread-summaries/spread_summary.json` (DRC country record; Viadana and Mutwanga records) |
| **Uganda** | **Closed and declared over.** `status: ended`, `last_confirmed_case_date: 2026-06-21`; MoH declared the outbreak over **28 July 2026**. Africa CDC briefs through No. 83 (8 August) retain 20 confirmed cases / 2 deaths / 18 recoveries "only as historical continental totals"; brief **No. 91 (16 August)** describes the DRC as **the only active outbreak setting**. WHO's 42-day monitoring window runs from 28 July to **8 September 2026** — inside this horizon. | **Yes, as a closed chain with a live re-importation hazard** | `data/spread-summaries/spread_summary.json` (Uganda, Kampala, Wakiso records); `data/processed/uganda/*.csv`; `data/web_research/flexible_summary.json` entries 50 and 95 |

Uganda is retained because the launching brief asks for it and because a re-importation would appear in Uganda's *reported confirmed* series inside the horizon. Its medians are 0 new cases and 0 new deaths at every horizon, with non-zero upper bounds (§7). On a strict "active/ongoing transmission" test Uganda would now drop out — that judgement is recorded rather than buried.

Excluded: **France** and **Germany** (medevac / exported cases in high-level isolation units, no autochthonous transmission). **South Kivu** remains inside the DRC national total but its own episode is effectively closed — the province analysed two samples on 21 August and two on 22 August in Miti-Murhesa, all negative, and has no active contact.

---

## 2. Anchors

| Country | anchor_date | Cum. confirmed cases | Cum. confirmed deaths | Cum. CFR |
|---|---|---|---|---|
| **DRC** | **2026-08-22** (Saturday) | **5,514** | **2,642** | **47.91%** |
| **Uganda** | **2026-07-28** (Tuesday) | **20** | **2** | 10.0% |

### 2.1 DRC provenance — and why the delivered CSV cannot be read literally

`data/processed/DRC_numerical_data_daily.csv` ends with two rows that are **column-scrambled by the PDF-grid parser**:

```
DRC,2026-08-21,2606,,5458,...      <- 2606 is the DEATH total, 5458 the CASE total
DRC,2026-08-22,2642,,1200,...      <- 2642 is the DEATH total, 1200 recoveries; cases absent
```

`DRC_numerical_data_daily_metadata.json` confirms the parse failure directly: `insp_fallback` for `2026-08-22` records only `national_cumulative_confirmed_cases: "2642"` and `national_cumulative_recovered_cases: "1200"`, with `national_cumulative_confirmed_deaths` in `missing_columns`, from `https://insp.cd/sitrep-n0100-mvebdb-22-08-2026/` (PDF `https://insp.cd/wp-content/uploads/2026/08/100.pdf`, report number 100). The mirrored `INRB-UMIE/BDBV2026-Data` CSVs, which are the clean source, stop at **2026-08-20 (5,375 / 2,557 / 1,167)**.

The anchor therefore comes from the **INSP situation report itself, quoted verbatim in `spread_summary.json`**:

> *"INSP's situation report N°0100 for the reporting day of 22 August 2026 records 55 new confirmed cases nationally, including 23 community deaths confirmed by post-mortem swab and 13 confirmed deaths inside treatment centres (36 confirmed deaths of the day), distributed across Ituri (35), North Kivu (16) and Haut-Uélé (4) … One additional confirmed case was added to the Haut-Uélé cumulative following data correction and reconciliation and is not counted among the day's 55 new confirmations, so the national cumulative total reaches **5 514 confirmed cases and 2 642 confirmed deaths** (case fatality 47.9%)."*

The validator re-extracts 5,514 / 2,642 from that sentence independently of the model.

### 2.2 Repairs applied before differencing, all sourced in-repo

| CSV row as delivered | Problem | Value used | In-repo source |
|---|---|---|---|
| `2026-08-05,,,,,,,14673` | only `under investigation` parsed | **4,053 / 1,850** | INSP n°083 (`spread_summary.json`) |
| `2026-08-06,5,53,3,4,,2,` | grid mis-parse (cumulative cannot fall to 5) | **4,120 / 1,887** | INSP n°084 |
| `2026-08-08,4209,1916,828` | this is n°085, whose **reporting day is 7 August** | **re-dated to 08-07**; **08-08 filled with 4,294 / 1,960** | INSP n°085 (7 Aug) and n°086 (8 Aug); Africa CDC briefs 82 and 83 give the same pairs |
| `2026-08-12/13/14` deaths and recovered transposed | 634/749/777 cannot be recoveries (918 on 11 Aug, 1,040 on 15 Aug). **Now positively identified**: `pharma_summary.json` records Africa CDC reporting **634, 749 and 777 patients in isolation/CTE nationally** on those three days — the parser picked up the wrong grid tile | deaths **2,184 / 2,214 / 2,272** | INSP n°090, n°091, n°092 |
| `2026-08-16,5021,,1061` | deaths blank | deaths **2,378** | INSP n°094; **WHO ESR 14** (data as of 16 Aug) and **Africa CDC brief 91** independently give 5,021 / 2,378 |
| `2026-08-18,5208,,2476` | deaths landed in the recovered column | deaths **2,476** | INSP n°096 |
| `2026-08-21,2606,,5458` | cases/deaths in the wrong columns | **5,458 / 2,606** | INSP n°099 |
| `2026-08-22,2642,,1200` | cases absent; 2,642 is the death total | **5,514 / 2,642** | INSP n°100 |

After the repairs there are **93 report-days, 2026-05-14 → 2026-08-22, with no non-monotone pair and no gap in the last 26 days.**

### 2.3 The reconstruction closes on the day-by-day narration and on two exact WHO aggregations

| data day | sitrep | cum cases | cum deaths | Δ cases | INSP narrated new | Δ deaths | INSP narrated deaths |
|---|---|---|---|---|---|---|---|
| 2026-08-16 | n°094 | 5,021 | 2,378 | **76** | **76** | **53** | **53** (30 community + 23 CTE) |
| 2026-08-17 | n°095 | 5,105 | 2,420 | **84** | **84** | **42** | **42** (29 + 13) |
| 2026-08-18 | n°096 | 5,208 | 2,476 | **103** | **103** | **56** | **56** (35 + 21) |
| 2026-08-19 | n°097 | 5,290 | 2,516 | 82 | 81 (+1 Tshopo retrospective) | **40** | **40** (23 + 17) |
| 2026-08-20 | n°098 | 5,375 | 2,557 | **85** | **85** | **41** | **41** (18 + 23) |
| 2026-08-21 | n°099 | 5,458 | 2,606 | **83** | **83** | **49** | **49** (27 + 22) |
| **2026-08-22 (n°100, anchor)** | n°100 | **5,514** | **2,642** | 56 | 55 (+1 Haut-Uélé correction) | **36** | **36** (23 + 13) |

Seven of seven days reconcile to the unit on deaths and five of seven to the unit on cases, the two exceptions being the retrospective single-case corrections INSP itself footnotes.

**Two independent WHO aggregations land exactly.** `spread_summary.json` records WHO's weekly external situation report 14 (data as of 16 August) giving **1,759 confirmed cases and 941 confirmed deaths in the 21 days 27 July – 16 August, 121 cases (+7.4%) and 25 deaths (+2.7%) more than the preceding 21 days.** On the reconstruction: 5,021 − 3,262 = **1,759**; 2,378 − 1,437 = **941**; the preceding windows are 3,262 − 1,624 = 1,638 and 1,437 − 521 = 916, giving **+121 (+7.4%)** and **+25 (+2.7%)**. Four figures to the unit. (WHO's *7-day* figure in the same report, 564 / 314, sits 1.4% below the 10–16 August difference of 572 / 317 — a line-list-versus-aggregate difference of eight cases, noted and not reconciled.) The DRC Ministry of Communication's 20 August situation point independently gives **5,375 / 2,557 / 1,167 recoveries**, identical to n°098.

### 2.4 Source disagreement, reconciled

`other_findings_summary.json` entry 8 records that outlets keep publishing different cumulative pairs for the same day and crediting the same pair to different institutions. Two current instances: **RFI's Facebook post of 24 August** (in `acceptance_summary.json` entry 9) cites **2,606 deaths and 5,458 confirmed cases** — that is INSP n°099's **21 August** data day carried with a 24 August dateline, i.e. an aggregator lag, not a new data day. **Al Jazeera of 24 August** is titled *"Ebola cases in DRC top 5,515"* — one case above INSP n°100's 5,514 for 22 August, with no data day stated. Per the "WHO / national MoH over aggregators" rule the anchor stays on **INSP, the national public health institute**, at 5,514 / 2,642 for the reporting day of 22 August; the one-case gap is recorded, not chased.

### 2.5 Uganda provenance

`data/processed/uganda/numerical_data_uganda_numerical_values.csv`, row `2026-07-28`: `cumulative_confirmed_cases 20`, `cumulative_deaths 2`, `active_contacts_under_follow_up 0`, `contacts_completed_21_day_follow_up 821` of `contacts_listed_all_time 831`, `recoveries 18`, `imported_cases 15`, `local_cases 5`, `total_persons_tested 3525`, `travellers_screened 5465`. `numerical_data_uganda_metadata.json` gives `dashboard_as_of_date: 2026-07-28` with `dashboard_updated_relative: "Updated 28 days ago"` — the dashboard has not moved since the end-of-outbreak declaration and still holds only two snapshot rows. `numerical_data_uganda_cases.csv` shows the last new confirmed case on **2026-06-21** (19 → 20) and **37 subsequent reported days of zero** to 2026-07-28; **8.9 weeks** of zeros to the DRC anchor date. WHO's 21 cases / 3 deaths includes one probable case and death; on the confirmed basis the anchor is **20 / 2**.

---

## 3. Horizons

Week-endings for this outbreak are **Sundays**, verified from in-repo material three ways: WHO's weekly external situation reports carry "data as of" 26 July, 2 August, 9 August and **16 August** 2026, all Sundays seven days apart; INSP's notification-week epidemic curve runs on ISO weeks; and WHO ESR 14's 21-day window "27 July – 16 August" is exactly three Sunday weeks on the reconstruction (§2.3). The next four Sunday week-endings on or after forecast_date 2026-08-25:

| horizon | horizon_date | weekday | DRC days_from_anchor | DRC block | Uganda days_from_anchor |
|---|---|---|---|---|---|
| +1 | 2026-08-30 | Sunday | 8 | **8 days** (23–30 Aug) | 33 |
| +2 | 2026-09-06 | Sunday | 15 | 7 days | 40 |
| +3 | 2026-09-13 | Sunday | 22 | 7 days | 47 |
| +4 | 2026-09-20 | Sunday | 29 | 7 days | 54 |

**The `+1` `new` block is not a week.** The DRC anchor is a Saturday, so `+1` covers the **8 days 23–30 August** and its `new` figures are 8-day increments; `+2`…`+4` are clean 7-day blocks. Weekly-equivalent rates are given alongside the raw block figures in §5.6 and §8. `+0` is the anchor date, so `cumulative = anchor + running sum of the block-new medians` holds exactly for both countries and both metrics (enforced in the model and re-checked by the validator).

---

## 4. Reporting artefacts identified, and how each is handled

1. **The 22 July 2026 provincial-database harmonisation** (unchanged treatment). `context_summary.json`: INSP integrated the harmonised Ituri and North Kivu provincial databases, *"raising cumulative confirmed cases from 2 536 to 2 905 and confirmed deaths from 1 033 to 1 269 in a single day"*, footnoting that the increases *"do not reflect only the notifications of the last 24 hours"*. INSP's own 24-hour notifications that day were 97 cases and 62 deaths; WHO quantified the batch component as **272 cases and 174 deaths** (= 369 − 97 and 236 − 62). → The lump is removed from the trend fit ("organic" throughout); the anchor keeps the full reported 5,514 / 2,642, because the forecast target is the reported series.
2. **The anchor day is a half-throughput reporting day — the single most important artefact this week.** Ituri analysed **173 new samples on 22 August against a 16–21 August mean of 307** (−44%), at a normal positivity of 20.2%, while its **admissions to transit/treatment centres were 94, in line with the week's 103/day**. The suspect funnel did not shrink; the laboratory throughput did. Had Ituri run at the week's mean volume and positivity on 22 August it would have confirmed ~63 rather than 35 cases, putting the national day at ~84 and the 7-day block at **~597 rather than 569**. → The central level is set **above** the observed block for this reason (§5.6), and the anchor-day-excluded fits in §5.4 are given equal weight to the anchor-inclusive ones.
3. **Right-truncation and continuing one-sided upward harmonisation.** Ituri treatment-centre deaths carried as "to be allocated" by health zone grew **187 (19 Aug) → 206 (20) → 223 (21) → 233 (22)**; Tshopo's cumulative was raised from 14 to 15 by one retrospective case on 19 August; one confirmed case was added to Haut-Uélé's cumulative on 22 August "following data correction and reconciliation". INSP's standing caution about *"notification delays and the progressive consolidation of the data"* persists. → Modelled as a recurring **stochastic lump**, P = 0.15 per week (down from 0.18: five weeks have now passed with only single-case corrections and no batch integration), size lognormal median 90 with log-sd 0.85 (5–95% ≈ 22–365), death share U(0.45, 0.75), plus a **death-only** harmonisation P = 0.20 per week, lognormal median 12. Strictly one-sided upward.
4. **Suppression: the responder-pay strike is unresolved and reporting coverage is patchy.** `context_summary.json`: six Haut-Uélé points of control (Dusu, Apodo, Aungba, PK6 Route Niangara, Gossamu, Magambe) were still on strike on 21 August and five on 22 August; the point-of-entry indicator table of 21–22 August **covers only Ituri, North Kivu and South Kivu**, Haut-Uélé, Tshopo and Bas-Uélé being absent; Haut-Uélé transmitted no alert data at all on 19 August; North Kivu's infection-prevention reporting covered only 7 of 12 health zones on 20 and 22 August; infection-prevention reporting covered only 9 of Ituri's 14 reporting health zones on 16–18 August; Bas-Uélé's point-of-entry reporting completeness was 42.1% on 22 August; infection-prevention work at Bafwasende (Tshopo) was blocked for security reasons on 22 August. → Modelled as a **suppression** event, P = 0.22 per week, multiplier U(0.65, 0.92) on that block's notifications, 55% of the suppressed count recovered in the following block.
5. **Day-of-week effects.** Over the last 35 days the organic notified-case multipliers are Mon 0.899, **Tue 1.120**, Wed 1.062, Thu 0.878, **Fri 1.109**, Sat 1.068, Sun 0.865. The anchor is a **Saturday** (1.068, mildly above average), so raw log-linear fits ending at it are modestly flattered upward; §5.4 uses the day-of-week-deflated fits. Note this is a **different profile from last week's** (Saturday was 1.180 then), which is itself a reason not to over-read any single day.
6. **Persistent internal inconsistencies** (widen the intervals, not correctable). National contact follow-up oscillated **82.2% (16 Aug) → 84.1% (17) → 84.0% (18) → 82.9% (19) → 85.5% (20) → 84.4% (21)** on a denominator that itself moved **19,630 → 24,332 → 22,043 → 19,720 → 23,001 → 23,492** — a denominator swinging ±20% week-to-week cannot be a stable measure. Province-level follow-up ranges from Tshopo at 100% to **Bas-Uélé at 18.6–18.9%** on 16–18 August. Africa CDC explicitly warns the national rate "must be read with caution".

---

## 5. DRC — the growth read, with arithmetic

All figures below come from `2026-08-25_numbers-forecast-full_fit.py` on the reconciled series, with the 22 July lump removed and multi-day gaps spread evenly ("organic").

### 5.1 Sunday week-ending series

| Week ending | Cum. cases | Cum. deaths | Reported new C | Organic new C | ratio | Organic new D | κ = D/C |
|---|---|---|---|---|---|---|---|
| 2026-07-05 | 1,624 | 521 | 320.5 | 320.5 | 1.254 | 141.5 | 0.441 |
| 2026-07-12 | 1,963 | 719 | 339 | 339 | 1.058 | 198 | 0.584 |
| 2026-07-19 | 2,423 | 967 | 460 | 460 | 1.357 | 248 | 0.539 |
| 2026-07-26 | 3,262 | 1,437 | **839** | **567** | 1.233 | 296 | 0.522 |
| 2026-08-02 | 3,802 | 1,707 | 540 | 540 | 0.952 | 270 | 0.500 |
| 2026-08-09 | 4,381 | 2,011 | 579 | 579 | 1.072 | 304 | 0.525 |
| **2026-08-16** | **5,021** | **2,378** | **640** | **640** | **1.105** | **367** | **0.573** |
| 2026-08-23 (partial, 6 of 7 d) | — | — | 493 | 493 | — | 264 | 0.535 |

The partial week to 23 August annualises to a **7-day-equivalent 575 cases / 308 deaths**. `sd(log weekly case ratio) = 0.115` over the eight completed weekly ratios.

### 5.2 Anchor-aligned non-overlapping 7-day blocks (the decisive table)

| Block | Organic cases | Organic deaths | case ratio | death ratio | κ |
|---|---|---|---|---|---|
| 05–11 Jul | 365 | 196 | — | — | 0.537 |
| 12–18 Jul | 418 | 228 | 1.145 | 1.163 | 0.545 |
| 19–25 Jul | 584 | 301 | 1.397 | 1.320 | 0.515 |
| 26 Jul–01 Aug | 548 | 252 | 0.938 | 0.837 | 0.460 |
| 02–08 Aug | 546 | 303 | 0.996 | 1.202 | 0.555 |
| 09–15 Aug | 651 | 365 | 1.192 | 1.205 | 0.561 |
| **16–22 Aug (to anchor)** | **569** | **317** | **0.874** | **0.868** | **0.557** |

Rolling 7-day organic totals, windows ending 26 Jul → 22 Aug:
`cases  567 615 634 618 632 599 548 540 514 531 530 515 535 546 579 575 593 612 607 634 651 640 656 642 625 648 615 569`
`deaths 296 314 313 285 278 267 252 270 264 281 296 300 295 303 304 310 327 334 327 356 365 367 359 348 332 343 334 317`

**Read.** The rolling case total **peaked at 656 on 17 August** and the rolling death total at **367 on 16 August**. Both are now 13% below their peaks. The block ratio is 0.874 on cases and 0.868 on deaths — the first negative pair since the block ending 1 August, and the largest since the outbreak began growing. But note the shape: the block ending **21 August was 615** (ratio 0.970 against its predecessor) and the block ending **20 August was 648** (ratio 1.068). **A third of the week's fall is the anchor day alone** (§4.2). This is a turn, but a shallow and very recent one.

### 5.3 The turn is real, not a detection artefact — three independent streams

`flexible_summary.json` entry 71 (Preprints.org, 3 Aug 2026, `https://doi.org/10.20944/preprints202608.0100.v1`) sets thresholds of a **5-percentage-point** positivity change and a **20% volume** change before positivity may be read as transmission. Applying it:

| Stream | Prior week | Anchor week | Change |
|---|---|---|---|
| Ituri **new samples analysed** | 289/day (12–15 Aug, 1,157 over 4 d) | 288/day (16–22 Aug, 2,013 over 7 d) | **−0.6%** |
| Ituri **new-case positivity** | 24.4% (282/1,157) | 20.5% (413/2,013) | **−3.9 pp** |
| Ituri **admissions to transit/treatment centres** | 607 (86.7/day) | **719 (102.7/day)** | **+18.5%** |
| Ituri **death alerts** | 83.3/day (8–14 Aug) | 89.0/day (17–21 Aug) | **+6.9%** |
| Ituri **post-mortem swabs** | 54.3/day (8–14 Aug) | 56.2/day (17–21 Aug) | **+3.5%** |
| Ituri **confirmed cases** | 490 | 413 | **−15.7%** |
| National **confirmed deaths** | 365 | 317 | **−13.2%** |

Neither threshold in the positivity framework is crossed on its own (−3.9 pp < 5 pp; −0.6% ≪ 20%), so the case fall cannot be *attributed* to falling transmission from positivity alone. What the table does establish decisively is the **negative**: the denominators all held or grew. Sample volume was flat, **admissions rose 18.5%**, death alerts rose 6.9% and post-mortem swab volume rose 3.5%. Confirmations per admission fell from **0.807 to 0.574**. A fall in confirmed cases and confirmed deaths on a *widening* investigation funnel cannot be a reduction in detection effort; it is a fall in the positive fraction of the people being investigated. National alert volume also held up (1,067 on 16 Aug, 1,654 on 17, 1,840 on 18, 1,588 on 20) while alerts validated as suspected fell from 389 to 301 between 18 and 20 August, and Ituri occupancy eased from 548 patients on 15 August to 521–528 on 21–22 August with capacity holding at 965 beds. The turn is judged **real but modest**.

### 5.4 Log-linear fits of the daily organic notification rate

| Window to anchor | cases r/wk (raw) | cases r/wk (**DOW-adj**) | fitted level (adj) | deaths r/wk (raw) | deaths level |
|---|---|---|---|---|---|
| 7 d | −0.283 | **−0.485** | 458 | −0.291 | 277 |
| 10 d | −0.159 | **−0.227** | 502 | −0.059 | 303 |
| 14 d | −0.099 | **−0.149** | 523 | −0.144 | 292 |
| 21 d | +0.030 | **+0.008** | 586 | −0.006 | 319 |
| 28 d | +0.029 | **+0.016** | 589 | +0.068 | 344 |

**The same fits excluding the depressed anchor day** (level evaluated at 21 August):

| Window | cases r/wk (DOW-adj) | level | deaths r/wk | level |
|---|---|---|---|---|
| 7 d | −0.183 | 569 | −0.277 | 296 |
| 10 d | −0.057 | 594 | −0.055 | 317 |
| 14 d | −0.021 | 606 | −0.082 | 316 |
| 21 d | +0.070 | 649 | +0.032 | 339 |
| 28 d | +0.022 | 613 | +0.064 | 348 |

The two panels bracket the honest range. Including the anchor day the 10- and 14-day windows say **−0.15 to −0.23/week**; excluding it they say **−0.02 to −0.06/week**. The 21- and 28-day windows are still marginally positive on both panels because they straddle the 9–15 August peak. **The central rate is set at −0.05/week**: essentially the anchor-excluded 10-day fit (−0.057), a shade below the midpoint of the anchor-excluded 10- and 14-day fits (−0.039), pulled marginally down by the anchor-inclusive panel. That is the most defensible single number here; the anchor-inclusive fits then populate the lower half of the r distribution and the 21- and 28-day fits the upper half.

### 5.5 Two independent cross-checks on the turn

**(a) Sub-national Rt.** `flexible_summary.json` entry 111 records a hierarchical Bayesian Rt model of *this outbreak* (medRxiv, posted 22 August 2026, Verheyden & Nzanzu Mudogo, `https://www.medrxiv.org/content/10.64898/2026.08.19.26360792v1.full`) giving, for the week of 6 August: **Ituri 0.91 (95% CrI 0.68–1.24), North Kivu 1.23 (0.87–1.72), Haut-Uélé 1.79 (1.24–2.67)**, with 95.0% posterior-predictive coverage. Weighting by the anchor week's own incidence shares (Ituri 0.728, North Kivu 0.208, Haut-Uélé 0.060) gives an incidence-weighted **national Rt = 1.03**; with the mean generation time of 15.3 days (§5.7) that is **r = +0.013/week** — i.e. an independent, structurally different model also says *plateau*, not sustained growth and not collapse. It is an unreviewed preprint with data "available on request", so it corroborates rather than drives; its own caveat — that a national Rt masks supercritical zones — is exactly why the median here flattens rather than falling away.

**(b) Provincial decomposition, which sets the floor on how fast the national count can fall.**

| Province | 09–15 Aug | 16–22 Aug | change | Rt (entry 111) |
|---|---|---|---|---|
| Ituri | 490 | 413 | **−15.7%** | 0.91 |
| North Kivu | 116 | 118 | **+1.7%** | 1.23 |
| Haut-Uélé | 42 | 34 | −19.0% | 1.79 |
| Tshopo / Bas-Uélé | 4 | 2 | — | — |
| **total** | **652** | **567** | **−13.0%** | — |

Ituri's share of new cases fell from 75.2% to 72.8%. The decline is **concentrated in the epicentre while North Kivu is flat and still supercritical**, so as Ituri shrinks the national mixture is increasingly weighted toward a growing component. A mixture projection with Ituri at −10%/week and North Kivu and Haut-Uélé flat gives weekly totals **526 → 489 → 455 → 425** — a national decline that decelerates from −7.6% to −6.6% per week purely from re-weighting. This is the structural reason the model damps the negative growth rate toward zero rather than extrapolating it.

**The generalized-growth model is retired this run.** Re-verified on 2026-08-25, Viboud, Simonsen & Chowell (*Epidemics* 15:27–37, 2016) state the model characterises *"the ascending phase of an outbreak"* over *"approximately 3–5 generations"* and does not extend reliably to later phases. The fitted scaling parameter now reads p = **−0.64** (14 d), 0.29 (21 d), 0.23 (28 d), 0.40 (42 d), 0.59 (60 d), 0.55 (90 d): the short windows are outside the model's admissible range, which is the diagnostic telling you the ascending phase is over. It supplied the prior run's central rate; it supplies nothing here beyond that signal.

### 5.6 Central projection

Damped-rate model: over a block of length Δ weeks the notification rate evolves as `ρ → ρ·e^{rΔ}` with block incidence `ρ·(e^{rΔ}−1)/r`, and `r → r·φ^Δ`, so the growth rate decays geometrically toward zero. Monte-Carlo structure and percentile prediction intervals follow **Worden L, Wannier R, Hoff NA, et al., *PLoS Negl Trop Dis* 13(8):e0007512, 2019**; parameter uncertainty is propagated into the forecast by ensemble simulation in the sense of **Chowell G, *Infect Dis Model* 2(3):379–398, 2017**. The choice of a damped-rate model rather than a saturating curve is taken from **Roosa, Tariq, Yan, Hyman & Chowell, *J R Soc Interface* 17(169):20200447, 2020**, whose 29 weekly 1-to-4-week-ahead forecasts of the 2019 DRC Ebola outbreak found that in the decline phase the multi-model/double-logistic approach reached only **80.6%** prediction-interval coverage and that **"the Richards model would have failed to capture the continued endemic state observed"** had it been run on. A median that flattens is the right shape for an outbreak with 57 affected health zones, a supercritical North Kivu and 12–18% contact ascertainment; a median that terminates is not.

Parameters:

- **λ₀ = 585 organic cases/week** at the anchor, lognormal log-sd 0.115, truncated [340, 980]. This sits **above** the observed block (569) and just below the truncation-corrected estimate (597, §4.2), with the block ending 21 August (615) and the anchor-excluded 14-day fitted level (606) in the upper half of the distribution and the anchor-inclusive 14-day level (523) in the lower half.
- **r₁ = −0.05/week** (×0.951), Normal sd 0.19, truncated [−0.52, +0.44]. Centred on the anchor-excluded 10-/14-day fits. The band covers flat (+0.26 sd), the anchor-inclusive 14-day fit (−0.149, −0.52 sd), the anchor-inclusive 10-day fit (−0.227, −0.93 sd), the 21-day fit (+0.070, +0.63 sd), the independent Rt-implied +0.013 (+0.33 sd), the prior run's +0.08 (+0.68 sd), and a sustained −0.30/week collapse (−1.32 sd).
- **φ = 0.88/week**, Normal sd 0.15, truncated [0.55, 1.10]. The decline attenuates toward flat, for the mixture reason in §5.5(b); φ > 1 (an accelerating decline) is admitted in the tail.
- Process noise log-sd **0.155** per block-week, above the empirical 0.115 because the regime changed inside the last fortnight and the two preceding runs erred in opposite directions.
- Plus the lump (§4.3) and suppression (§4.4) processes.
- **No hard turning point is imposed.** The median path is a shallow decline: weekly-equivalent new cases **556 → 552 → 528 → 512**, i.e. −10% over four weeks from the 569/week observed at the anchor, while the modelled growth *rate* decays from −5.0%/week at the anchor to −4.4%, −3.8% and −3.4%.

**Median reported new cases:** **636** (8-day block +1), then **552, 528, 512**. **Median reported cumulative cases:** 6,150 → 6,702 → 7,230 → **7,742** (1.40× the anchor by 20 September).

### 5.7 Deaths and the CFR

Deaths lag cases only a little in this outbreak because most fatal cases are ascertained at or after death. INSP's community-death share of confirmed deaths across the anchor week: **30/53 (16 Aug), 29/42 (17), 35/56 (18), 23/40 (19), 18/41 (20), 27/49 (21), 23/36 (22)** — **185 of 317, 58.4% overall**. The laboratory record makes it more direct: of Ituri's new confirmations, **22 of 63 were already deceased on 16 August**, 25 of 52 on 17 August, 29 of 82 on 18 August, 13 of 56 on 19 August, 6 of 63 on 20 August, 17 of 62 on 21 August, 12 of 35 on 22 August — those cases enter the case and death cumulatives in the same report. New deaths in block *w* are therefore modelled as **κ·(0.65·cases_w + 0.35·cases_{w−1})** plus the death share of any lump. The clinical parameter behind the weights is a median onset-to-death of **8 days (IQR 7–11)** in laboratory-confirmed EVD (Bah et al., *NEJM* 2014), sub-generation-time against a **mean serial interval of 15.3 ± 9.3 days** equal to the estimated mean generation time (WHO Ebola Response Team, *NEJM* 371(16):1481–95, 2014, re-verified 2026-08-25) — which is what makes a mostly-contemporaneous weekly mapping legitimate.

Marginal (organic) deaths per notified case:

| Trailing window | 7 d | 14 d | 21 d | 28 d | 35 d | lagged (deaths last 14 d ÷ cases prior 14 d) |
|---|---|---|---|---|---|---|
| κ | 0.557 | 0.559 | 0.558 | 0.535 | 0.531 | 0.623 |

κ has been extraordinarily stable at **0.557–0.559** across the last three weeks. The lagged figure (0.623) is inflated because cases *fell* across the two windows, which is exactly the bias the 0.65/0.35 lag weights are there to remove; solving `D_w = κ·(0.65·C_w + 0.35·C_{w−1})` block by block gives κ = 0.571 (12–18 Jul), 0.572 (19–25 Jul), 0.450 (26 Jul–1 Aug), 0.554 (2–8 Aug), 0.594 (9–15 Aug), **0.530 (16–22 Aug)**; six-block mean 0.545. **κ ~ lognormal(median 0.545, log-sd 0.10), truncated [0.40, 0.72]** — between the contemporaneous 0.557 and the lag-solved 0.530, leaning recent.

**Why κ ≈ 0.545 sits at the top of the historical BDBV band, and why the upper truncation is 0.72.** Three independent historical anchors:
- **25–51%**: PRISMA-ScR scoping review of the 2007–2026 BDBV evidence base (Boatemaa, Osei & Forkuo, *BMC Infect Dis*, 9 July 2026, `https://doi.org/10.1186/s12879-026-13977-1`), corroborated by US CDC's MMWR risk assessment (11 June 2026) at 25–50%.
- **40%**: 2007 Uganda outbreak — 17 deaths among 43 acute-specimen-confirmed cases (MacNeil A, Farnon EC, Wamala JF, et al., *Emerg Infect Dis* 16(12):1969–1972, 2010, `https://doi.org/10.3201/eid1612.100627`).
- **54.8% overall / 50.0% among hospitalised confirmed cases**: 2012 Isiro, DRC BDBV outbreak (Kratz T, Roddy P, Tshomba Oloma A, et al., *PLoS ONE* 10(6):e0129333, 2015, `https://doi.org/10.1371/journal.pone.0129333`). **This licenses an upper tail above 51%** — a Congolese BDBV outbreak has previously run at 54.8%.

The current 47.9% sits at the top of the review band because ascertainment is death-weighted (59.6% of confirmed deaths are community deaths found by post-mortem swab) and because North Kivu's provincial confirmed-case fatality has run near 67% against Ituri's ~42–43%. `flexible_summary.json` entry 38 (medRxiv, `https://doi.org/10.64898/2026.07.28.26359162`) is the reason no clinical interpretation is placed on these ratios: health-zone fatality ratios in this outbreak *"index surveillance heterogeneity, ascertainment and administrative reporting rather than biological severity or care quality"*.

**Median reported new deaths:** **341** (8-day block +1), then **322, 298, 288**. **Median reported cumulative deaths:** 2,983 → 3,305 → 3,603 → **3,891**.

**Implied CFR, path-consistent** (joint percentiles computed within each simulated path, not band corners):

| horizon | 5% | 25% | 50% | 75% | 95% |
|---|---|---|---|---|---|
| +1 (30 Aug) | 47.4% | 48.1% | 48.5% | 49.0% | 49.6% |
| +2 (6 Sep) | 47.6% | 48.6% | 49.3% | 50.0% | 51.1% |
| +3 (13 Sep) | 47.5% | 48.9% | 49.8% | 50.7% | 52.1% |
| +4 (20 Sep) | 47.5% | 49.1% | 50.2% | 51.3% | 53.0% |

The cumulative CFR rises from 47.9% to a median **50.2%** over four weeks, extending the observed path 44.90% (2 Aug) → 45.90% (9 Aug) → 47.36% (16 Aug) → 47.91% (anchor) with the automatic deceleration a growing denominator produces. The 90% ceiling (53.0%) stays below the 2012 Isiro figure of 54.8%; the floor (47.5%) is above the anchor, which is correct because the marginal ratio (0.545) exceeds the cumulative one (0.479). Median marginal deaths per case across the four blocks is 0.536–0.583.

### 5.8 External sanity check against independent models

`flexible_summary.json` entry 4 records US CDC's branching-process scenario projections (MMWR, 11 June 2026, `https://www.cdc.gov/mmwr/volumes/75/wr/mm7522e1.htm`): median R₀ **2.51 (IQI 2.27–2.82)**, four isolation scenarios, and by **22 August 2026** under 70% isolation "94% of simulations projecting <10,000 cases" and "90% of simulations projected <2,000 deaths". Reported deaths on 22 August were 2,642, so the DRC ran **worse than the 70%-isolation scenario** and consistent with the 50%-isolation one. Entry 5 (Chamla et al., WHO, *Lancet Infect Dis*, 25 June 2026) gives a stochastic SEIRD central scenario of about **8,210 cases by September 2026**; my +4 median of 7,742 confirmed cases at 20 September is 6% below it and inside my 50% band's upper half. Entry 103 records WHO's 100-day statement (24 August) putting the outbreak's **daily average at around 90 confirmed cases over the first three months** — against a reconciled 81.3/day over the anchor week and a median 76.8/day across the forecast horizon, i.e. this forecast has the epidemic running slightly below its own three-month average for the first time. Nothing in the independent models argues for a steeper or shallower reported path than the one taken here.

### 5.9 Scenario coverage audit of the DRC cumulative-case band

Run by the model script; a calibration check, not additional forecasts. Scenarios are deliberately **undamped**, so they run harder than the median path in both directions.

| Scenario | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| Flat at the last observed 569/week | 6,164 **50%** | 6,733 **50%** | 7,302 **50%** | 7,871 **50%** |
| Truncation-corrected 597/week, flat | 6,196 **50%** | 6,793 **50%** | 7,390 **50%** | 7,987 **50%** |
| Block ending 21 Aug, 615/week, flat | 6,216 **50%** | 6,831 **50%** | 7,446 **50%** | 8,061 **50%** |
| Anchor-excluded 10-day fit (594/wk, −0.057) | 6,171 **50%** | 6,712 **50%** | 7,223 **50%** | 7,705 **50%** |
| Anchor-excluded 14-day fit (606/wk, −0.021) | 6,198 **50%** | 6,783 **50%** | 7,357 **50%** | 7,918 **50%** |
| Anchor-excluded 21-day fit (649/wk, +0.070) | 6,286 in 90% | 7,014 in 90% | 7,795 in 90% | 8,633 in 90% |
| DOW-adj 21-day fit (586/wk, +0.008) | 6,186 **50%** | 6,780 **50%** | 7,379 **50%** | 7,982 **50%** |
| DOW-adj 28-day fit (589/wk, +0.016) | 6,193 **50%** | 6,798 **50%** | 7,412 **50%** | 8,036 **50%** |
| DOW-adj 14-day fit (523/wk, −0.149) | 6,063 **50%** | 6,473 in 90% | 6,826 in 90% | 7,130 in 90% |
| DOW-adj 10-day fit (502/wk, −0.227) | 6,019 in 90% | 6,365 in 90% | 6,641 in 90% | 6,861 in 90% |
| Province mixture (Ituri −10%/wk, NK+HU flat) | 6,091 **50%** | 6,560 **50%** | 6,997 **50%** | 7,405 **50%** |
| Prior run's central path (+8%/week from 585) | 6,214 **50%** | 6,881 **50%** | 7,604 **50%** | 8,387 **50%** |
| Sustained undamped decline −0.20/week | 6,111 **50%** | 6,533 **50%** | 6,878 in 90% | 7,161 in 90% |
| Renewed undamped growth +0.20/week | 6,265 **50%** | 7,079 in 90% | 8,073 in 90% | 9,287 in 90% |
| Sustained undamped decline −0.35/week | 6,065 **50%** | 6,395 in 90% | 6,629 in 90% | 6,793 **outside** |

Deliberate: every credible level-and-rate estimator, the province-mixture path and even the prior run's discarded +8%/week path sit inside the **50%** band at +1; the more extreme fits and both a sustained ±20%/week undamped scenario sit inside the **90%** band throughout. Only a sustained undamped −35%/week collapse — a rate this outbreak has never shown for even one week — falls outside, and only at +4.

---

## 6. What moved the trend and the interval width (qualitative evidence)

**Supporting the turn, and deepening the lower tail:**
- **The epicentre is sub-critical.** Ituri Rt 0.91 for the week of 6 August (§5.5a), Ituri confirmations −15.7% on flat sample volume, Ituri occupancy 548 → 521–528 patients, Ituri cumulative recoveries passing 1,000 on 17 August, and confirmations per admission down from 0.807 to 0.574.
- **Capacity is now genuinely large.** WHO's 100-day statement (24 August, `effectiveness_summary.json` entry 36 / `flexible_summary.json` entry 36) reports laboratories up from 1 to **19** processing **>3,000 samples/day**, treatment capacity from fewer than 10 to **more than 1,300 beds**, >900 health facilities given IPC support, community engagement reaching >2.5 million people, contact follow-up up from 9% in the first week to 84% at 18 August, 260+ WHO experts and 330 tonnes of supplies. Ituri stands at 965 beds and 54–58% occupancy; North Kivu at 206 beds; Haut-Uélé's capacity rose to 130 beds on 18 August.
- **A response surge landed inside the window.** After the IHR Emergency Committee met on **18 August**, WHO announced **100 additional epidemiologists and 500 community health agents** (Radio Okapi, 19 August).
- **Ervebo has physically arrived.** The ICG released **70,000 doses** on 20 August (20,000 for a Phase 3 trial, 50,000 for frontline and health workers); **16,520 doses** were received at N'djili on 21 August of 50,120 expected; compassionate vaccination launched on **19 August with 2,000 doses in Tshopo**, prioritising Makiso-Kisangani, Kabondo, Mangobo and Buta. A **MEURI clinical trial** started in Bas-Uélé on 17 August.

**Pushing back against a fast decline, and fattening the upper tail:**
- **Geographic extension has not stopped.** **Viadana (Bas-Uélé)** newly affected 18 August and **Mutwanga (North Kivu)** 21 August, taking the country from 55 to **57 of 151 health zones**. Test positivity in the newest foci is high — 53.3% in Haut-Uélé (8 of 15) and 50.0% in Bas-Uélé (1 of 2) on 18 August, 31.2% in Haut-Uélé on 20 August — meaning those provinces are finding cases at the top of a very small denominator.
- **North Kivu is flat and supercritical** (Rt 1.23; 116 → 118 cases). Its provincial confirmed-case fatality has run near 67%.
- **Ring infection prevention is still not happening in the epicentre.** Only **21 of 80 confirmed cases had a ring opened in Ituri on 21 August (26.0%)** and 47 of 75 identified households were decontaminated, INSP blaming insufficient decontamination teams (Fataki, Mangala), lack of mobility (Komanda, Bambu), unfindable addresses and a Rwampara family that chased the team away with machetes. A stockout at Mandima limited ring opening on 22 August; North Kivu carried out **no IPC kit distribution at all** on 22 August.
- **Contact identification remains the binding failure.** Follow-up hovers at 82–86% of *listed* contacts on a denominator swinging 19,630–24,332; Haut-Uélé ran at 56.6–77.9% and **Bas-Uélé at 18.6–59.5%**; `effectiveness_summary.json` entry 0 (`not_working`, high confidence) records Africa CDC's estimate that **fewer than 9%** of contacts that should be monitored are actually traced.
- **Violence against responders escalated sharply, 17–19 August.** A burial-team member cut with a machete at Butembo (17 Aug); a Ugandan Red Cross convoy attacked in Ituri with one person seriously injured and two ambulances stoned (17 Aug); two volunteers injured at a burial in Haut-Uélé (18 Aug); three volunteers attacked at Beni and equipment destroyed (19 Aug); teams attacked at Kasanga-Tuha (Beni) and Mungamba (Irumu); two ambulances burned at Aru; teams assaulted at Isiro and Pawa on 22 August; a team chased with machetes at Rwampara (21 Aug) and Kilo (22 Aug). The Red Cross reports nine volunteers injured.
- **Community control of bodies is still being lost.** Ituri recorded **16 swab failures on 21 August** and 12 on 22 August with resistance at Bambu, Mambasa, Nia-Nia, Fataki, Mandima, Nyakunde, Rwampara and Aru; a body was removed by relatives at Buta; a Likati death alert produced neither swab nor safe burial because of family opposition; a resistance prevented post-mortem swabbing at Kalau (Beni) on 21 August. Every un-swabbed body is a confirmed death that never enters the series.
- **Absconding and unmet basic needs.** **14 patients escaped Ituri's treatment centres on 21 August, ten of them at Sota for want of food**; 19 patients (21 Aug) and 25 (22 Aug) were receiving no food support; 14 refusals of isolation were recorded at Rwampara, Bunia, Kilo, Damas and Mongbwalu.
- **The newest provinces cannot yet respond.** Bas-Uélé had **no ambulance** on 21 or 22 August, no prepositioned supportive-treatment medicine in six western/northern health zones, and a three-bed transit centre at Limba. Haut-Uélé's seven treatment centres are "insufficiently equipped" with Isiro at 120% and Wamba at 140% occupancy on 22 August, no transport for supervision, and stockouts of inputs, PPE and water at all activated points of entry. Tshopo's existing centre has 14 beds, power cuts, no safe blood and an insufficient biological platform.
- **The pay dispute is unresolved** (five to six Haut-Uélé control points still on strike, 60% of North Kivu's logistics providers unpaid for June) and an **armed group imposed its own movement controls** on the Goma–Kirumba road and Lake Edward boat routes from 22 August.
- **A mass-gathering pressure point falls inside the horizon.** The school year starts **1 September**; the government has announced differentiated reopening with low-tech distance learning in 18 high-risk health zones, but `effectiveness_summary.json` entry 40 rates it `too_early` with no coverage data.

**No pharmaceutical turning point is available inside the horizon.** There is no licensed vaccine or therapeutic for Bundibugyo virus and Ervebo's protection against BDBV is unestablished. The 2,000 doses deployed so far went to the **low-incidence periphery** (Tshopo and Bas-Uélé), not to Ituri; no doses had been reported administered in any source at the anchor. A ring trial launched now cannot bend a national reported curve within four weeks. No treatment- or vaccine-driven decline is built into the central path; it deepens the lower tail at +3/+4 only.

**Mobility data** (`data/raw/bdbv2026_mobility_data`) is used for structure only: `manifest.json` `checked_at` is still **2026-07-27T00:18:32Z**, unchanged for four consecutive runs, with OSRM matrices at `period 2026-03`, IOM DTM weekly matrices ending 2025-12-22 and Flowminder relocation matrices 2026-03 → 2026-04. Its one direct quantitative use is the Uganda re-importation hazard (§7).

---

## 7. Uganda

The chain is closed: last confirmed case **2026-06-21** (**8.9 weeks** of zeros to the DRC anchor date), 0 active contacts, 821 of 831 contacts through 21-day follow-up, 18 recoveries, declared over **28 July 2026**, and Africa CDC brief No. 91 (16 August) naming the DRC as the only active outbreak setting. The **median is therefore 0 new confirmed cases and 0 new confirmed deaths at every horizon**, with cumulative medians at **20 / 2**.

**The at-risk window is shortened, not the whole block.** Uganda's anchor is 2026-07-28, so `+1` is nominally 33 days. But in-repo evidence rules out a Ugandan confirmed case through at least **16 August** (Africa CDC briefs to No. 83 of 8 August retaining Uganda as a historical total; brief No. 91 of 16 August; WHO ESR 14 with data as of 16 August). The hazard is therefore applied only from **17 August**, giving at-risk windows of **14, 7, 7 and 7 days** at +1…+4. This removes the artefact that forced the prior run to carry a wide first block forward by hand.

**Hazard.** Two things moved in opposite directions this week. DRC national incidence fell (651 → 569 organic cases/week, ×0.874), which lowers importation pressure. But **border-zone activity rose sharply**: **Mutwanga (North Kivu) became newly affected on 21 August** — the DRC side of **Mpondwe, the second-busiest Uganda–DRC crossing at 7,326 passenger-crossings per week** — and **Ariwara returned from silent to active on 17 August** (Odramacaku, 3,137/week), while a lifeless body was intercepted and swabbed at the Sans Plainte point of control at Ariwara on 21 August and two ambulances were burned at Aru. Crossing volume attached to health zones with a confirmed case in the trailing 21 days rose from ~8,100/week to **~14,400/week (×1.78)**. Net: the hazard is raised from 0.07 to **0.08 per week**. Cluster size geometric (continuation 0.55, mean 2.2); deaths per confirmed case 0.35 in a fresh cluster (Uganda's realised confirmed CFR was 2/20 = 10% under full institutional quarantine, so 0.35 is pessimistic-but-plausible rather than the historical BDBV 25–51%).

Point-of-entry volumes, DRC side: **318,703 people passed the monitored crossings on 21 August** with 98.6% screened and ten alerts notified; **303,830 on 20 August** with one alert; WHO recorded screening volume nearly doubling in the week to 16 August (106,546 → 208,687 travellers).

Simulated cumulative probabilities: **P(≥1 new confirmed case) = 14.7%, 21.2%, 27.3%, 33.0%** at +1…+4; **P(≥1 new death) = 8.1%, 11.8%, 15.6%, 19.2%**.

**Upper bounds and the two enforced floors.** Cumulative case upper bounds are hazard-derived and widen naturally (22, 23, 24, 24); cumulative death upper bounds are 3, 3, 4, 4. For the *new* rows the raw simulated 95th percentile is 2 at +1 (14 days at risk) and 1 at +2…+4 (7 days each), which would make the band narrow with the horizon — an artefact of the unequal first block rather than information. A documented monotonicity constraint carries the +1 width forward: **Uganda new-case hi90 is displayed as 2 at all four horizons**. New-death hi90 is floored at **1** at every horizon so that a real hazard is not displayed as zero upside.

**Where the data are too thin for a defensible forecast.** There is **no post-declaration Ugandan surveillance series in the repo** — no ongoing testing volumes, no border-screening time series, no alert counts, and a dashboard that has not moved in 28 days. The re-importation hazard is a **judgement** anchored on DRC-side crossing volumes, on the border health zones' confirmed-case dates, and on the single observed importation chain in the 14.1 weeks since Uganda's index case — **not an estimate from Ugandan data**. Treat the Uganda upper bounds as order-of-magnitude. `other_findings_summary.json` entry 10 also records an unresolved dispute over the basis of the 28 July declaration, so the formal clock cannot be pinned from the repo either; WHO's monitoring window independently runs to 8 September.

---

## 8. Results

`forecasts/numbers/2026-08-25_full.csv` — 32 rows, 16 per country. Median **[50% interval]** (90% interval).

**DRC — anchor 2026-08-22: 5,514 cases / 2,642 deaths.** `+1` is an **8-day** block (23–30 Aug); `+2`…`+4` are 7-day blocks.

| metric | type | +1 (30 Aug) | +2 (6 Sep) | +3 (13 Sep) | +4 (20 Sep) |
|---|---|---|---|---|---|
| cases | new | **636** [531–757] (405–976) | **552** [429–707] (298–1,002) | **528** [378–735] (233–1,165) | **512** [340–766] (186–1,363) |
| cases | cumulative | **6,150** [6,045–6,271] (5,919–6,490) | **6,702** [6,524–6,948] (6,304–7,361) | **7,230** [6,938–7,663] (6,592–8,423) | **7,742** [7,307–8,413] (6,819–9,698) |
| deaths | new | **341** [296–393] (244–496) | **322** [263–395] (199–536) | **298** [223–400] (148–606) | **288** [199–417] (116–708) |
| deaths | cumulative | **2,983** [2,938–3,035] (2,886–3,138) | **3,305** [3,215–3,426] (3,105–3,633) | **3,603** [3,456–3,817] (3,279–4,189) | **3,891** [3,669–4,227] (3,418–4,857) |

Weekly-equivalent new-case medians: **556, 552, 528, 512** per week against 569 observed at the anchor. Weekly-equivalent new-death medians: **298, 322, 298, 288** against 317 observed. (The weekly-equivalent death figure is higher at +2 than at +1 because the 0.65/0.35 lag makes block +2's deaths partly a function of block +1's larger 8-day case count; the weekly-equivalent case path declines monotonically throughout.)

**Uganda — anchor 2026-07-28: 20 cases / 2 deaths.**

| metric | type | +1 | +2 | +3 | +4 |
|---|---|---|---|---|---|
| cases | new | 0 [0–0] (0–2) | 0 [0–0] (0–2) | 0 [0–0] (0–2) | 0 [0–0] (0–2) |
| cases | cumulative | 20 [20–20] (20–22) | 20 [20–20] (20–23) | 20 [20–21] (20–24) | 20 [20–21] (20–24) |
| deaths | new | 0 [0–0] (0–1) | 0 [0–0] (0–1) | 0 [0–0] (0–1) | 0 [0–0] (0–1) |
| deaths | cumulative | 2 [2–2] (2–3) | 2 [2–2] (2–3) | 2 [2–2] (2–4) | 2 [2–2] (2–4) |

---

## 9. How the prior scored, and what changed

The 2026-08-18 run (anchor 2026-08-15, 4,945 / 2,325) forecast for the 8-day block to **2026-08-23**: new cases **803** [651–981] (476–1,303), cumulative **5,748** [5,596–5,926] (5,421–6,248); new deaths **436** [373–511] (302–652), cumulative **2,761** [2,698–2,836] (2,627–2,977).

Seven of those eight days are now observed: 16–22 August carried **569 cases and 317 deaths**. Imputing 23 August at the week's own daily rate (81 cases, 45 deaths) gives an 8-day block of about **650 cases / 362 deaths**, cumulative about **5,595 / 2,687**. Log-interpolating between the prior's published quantiles puts that at roughly the **25th percentile for cases** and the **22nd percentile for deaths** — inside the 90% band comfortably, and essentially on the lower edge of the 50% band.

So the prior's intervals held, but **the 2026-08-11 run landed near its 71st/82nd percentile and this one near its 25th/22nd**: the model has been chasing week-to-week noise, over-correcting in alternate directions. That is the main reason this run's correction is deliberately *smaller* than the raw data would license — a −13% block ratio would support r ≈ −0.14/week, and −0.05 is used.

Six changes:

1. **Central growth reset from +8%/week damped to −5%/week damped, and the level cut from 660 to 585 organic cases/week.** Grounded in: the 7-day rolling case total falling from its 656 peak (17 Aug) to 569; the rolling death total from 367 (16 Aug) to 317; the block ratio of 0.874/0.868; anchor-excluded 10- and 14-day day-of-week-adjusted fits at −0.057 and −0.021; and an independent incidence-weighted Rt of 1.03.
2. **The generalized-growth model is retired as a central estimator.** Re-verifying Viboud/Chowell 2016 on 2026-08-25 confirmed it characterises only the ascending phase over 3–5 generations; the fitted p is now −0.64 at 14 days, which is outside the model's admissible range and is itself the signal that the ascending phase ended. The prior run took its central rate (+0.079) from this model. Its replacement is the province-mixture argument of §5.5(b) plus the anchor-excluded fits.
3. **A new anchor-day truncation diagnostic, which is what keeps the correction honest.** Ituri analysed 173 samples on the anchor day against a 307 weekly mean, at normal positivity and with admissions unchanged. That single day accounts for roughly a third of the week's fall and is the reason λ₀ is set at 585 rather than at the observed 569.
4. **A new funnel-denominator test replaces last week's post-mortem-swab test as the decisive evidence.** Ituri admissions rose **18.5%** while confirmations fell 15.7%, so confirmations per admission fell from 0.807 to 0.574. Together with flat sample volume, flat-to-rising death alerts (+6.9%) and swabs (+3.5%), this rules out reduced detection as the explanation.
5. **κ essentially unchanged (0.545) but re-derived by solving the lag equation block by block** (0.572, 0.450, 0.554, 0.594, 0.530) rather than reading the contemporaneous ratio, because in a *declining* phase the contemporaneous ratio is upward-biased. Modelling literature added this run: Roosa et al. 2020 (model choice by epidemic phase), Chowell 2017 (uncertainty propagation), Cori et al. 2013 (how to read the in-repo Rt estimate).
6. **Both tails re-weighted and Uganda re-specified.** r₁ sd raised 0.16 → 0.19 with truncation [−0.52, +0.44]; process noise 0.145 → 0.155; lump probability cut 0.18 → 0.15 (five weeks without a batch integration); suppression multiplier band shifted to U(0.65, 0.92). Uganda's hazard raised 0.07 → 0.08 on the Mutwanga and Ariwara border-zone reactivations despite falling national incidence, and its at-risk window is now measured from 16 August rather than from the 28 July anchor, which removes the artefactual wide first block.

Unchanged from the prior: the confirmed-only basis; Sunday week-endings; the treatment of the 22 July lump (272 cases / 174 deaths); the 0.65/0.35 death-lag weights; Uganda's medians of zero.

---

## 10. Sources

**In-repo — every outbreak figure in this forecast traces here:**
- `data/processed/DRC_numerical_data_daily.csv` — DRC daily cumulative confirmed cases/deaths/recoveries, 2026-05-14 → 2026-08-22; **93 usable report-days after the eight repairs of §2.2**, the last 26 gap-free. Note the last two rows are column-scrambled and the 22 August case total is absent from it entirely.
- `data/processed/DRC_numerical_data_daily_metadata.json` — provenance: the mirrored `INRB-UMIE/BDBV2026-Data` raw CSVs (`latest_date 2026-08-20`, cases 5,375 / deaths 2,557 / recovered 1,167) plus `insp_fallback` for data day 2026-08-22 (`https://insp.cd/sitrep-n0100-mvebdb-22-08-2026/`, PDF `https://insp.cd/wp-content/uploads/2026/08/100.pdf`, report 100) and `insp_gap_fallbacks` for 2026-08-05, 08-06, 08-12, 08-13, 08-14, 08-16, 08-18 and 08-21.
- `data/spread-summaries/spread_summary.json` — DRC country record (`status active`, `last_confirmed_case_date 2026-08-22`) with INSP sitreps **n°094–n°100 quoted day by day** (the source of the anchor and of every daily new-case/new-death count used), WHO ESR 14's 21-day totals, Africa CDC brief 91; the Viadana (Bas-Uélé, 18 Aug) and Mutwanga (North Kivu, 21 Aug) records; Ariwara returning to active on 17 August, Aru's last case 2026-08-09, Mahagi's 2026-07-27; the Uganda, Kampala and Wakiso records (`status ended`, last case 2026-06-21, declared over 28 July).
- `data/context-summaries/context_summary.json` — the 22 July harmonisation footnote and WHO's 272/174 batch quantification; the Ituri "to be allocated" death blocks 187/206/223/233; the 19 August Tshopo and 22 August Haut-Uélé retrospective corrections; laboratory volumes and positivity 16–22 August; alert volumes 1,067/1,654/1,840/1,588; contact follow-up 82.2–85.5% on denominators 19,630–24,332 and the provincial splits; point-of-entry activation and the 318,703 crossings of 21 August; Ituri occupancy 521–528 of 965 beds; the pay strike at six then five Haut-Uélé control points; ring opening 21 of 80; the 14 escapes at Sota and the food-support gaps; the machete incidents at Rwampara and Kilo; Bas-Uélé's and Haut-Uélé's capacity gaps; the Bafwasende security block.
- `data/npi-summaries/npi_summary.json` — the national laboratory record by province and day to 22 August (the §5.3 denominators); Ituri and North Kivu death alerts, post-mortem swabs and safe-and-dignified burials; Bas-Uélé IPC rings; Tshopo construction; the Beni support march.
- `data/pharma-summaries/pharma_summary.json` — bed capacity by province and day (Ituri 965–996, North Kivu 206, Haut-Uélé 78→130, Tshopo 12–14, Bas-Uélé 3); Ituri admissions and exits 16–22 August; the **19 August launch of compassionate Ervebo vaccination with 2,000 doses in Tshopo and Bas-Uélé**; the **16,520 doses received at N'djili on 21 August of 50,120 expected**; the **MEURI trial start in Bas-Uélé on 17 August**; Haut-Uélé and Tshopo stockouts.
- `data/web_research/other_findings_summary.json` — entry 0 (contact-tracing coverage discrepancy, to 20 Aug); entry 8 (WHO-versus-government cumulative discrepancies, to 17 Aug); entry 34 (the 16,250-versus-16,520-dose discrepancy, to 22 Aug); entry 35 (AFC/M23 movement controls, 20 Aug); entry 36 (attacks on responders 17–19 Aug, to 24 Aug).
- `data/web_research/effectiveness_summary.json` — entry 0 (contact tracing, `not_working`, to 20 Aug, incl. Africa CDC's <9% figure); entry 36 (**WHO 100-day capacity metrics, 24 Aug**); entry 38 (100 epidemiologists / 500 CHWs after the 18 Aug Emergency Committee); entry 39 (**Ervebo allocation and delivery, to 22 Aug**); entry 40 (differentiated school reopening from 1 Sep); entry 41 (100-day assessment, 23 Aug).
- `data/web_research/acceptance_summary.json` — entries 0, 8, 9, 36, 38, 41: safe-burial refusal, the aggregate tally of anti-responder violence, the RFI 24 August post citing the 21 August figures, and low awareness among artisanal gold miners at Iga-Barrière.
- `data/web_research/flexible_summary.json` — entries 4, 5, 36, 38, 50, 71, 93, 94, 95, 103, 111 (individually cited below where used).
- `data/raw/bdbv2026_mobility_data/manifest.json` (`checked_at 2026-07-27`), `README_bdbv2026_mobility_data.md`, `data/cross-border-movements/processed/cross_border__poe_passengers__static.csv` — seven Uganda–DRC points of entry: Kamango/Busunga 9,158, **Mutwanga/Mpondwe 7,326**, Mahagi/Goli 4,150, Aru/Vurra 3,964, **Ariwara/Odramacaku 3,137**, Boga/Ntoroko 1,846, Binza/Busanza 919 mean weekly passengers.
- `data/processed/uganda/numerical_data_uganda_cases.csv`, `numerical_data_uganda_numerical_values.csv`, `numerical_data_uganda_metadata.json` — Uganda anchor 20 / 2 at 2026-07-28, last new case 2026-06-21, 37 subsequent zero days, dashboard "Updated 28 days ago".
- `reasoning/2026-08-18_numbers-forecast-full.md`, `forecasts/numbers/2026-08-18_full.csv` — prior.

**Modelling literature curated in-repo (`data/web_research/flexible_summary.json`), used for method and calibration:**
- Entry 111 — medRxiv, posted 22 Aug 2026 (Verheyden & Nzanzu Mudogo), `https://www.medrxiv.org/content/10.64898/2026.08.19.26360792v1.full`: hierarchical Bayesian Rt for *this* outbreak, week of 6 Aug — **Ituri 0.91 (0.68–1.24), Nord-Kivu 1.23 (0.87–1.72), Haut-Uélé 1.79 (1.24–2.67)**, 95.0% posterior-predictive coverage. **New this run**; the independent cross-check of §5.5(a). Unreviewed preprint, data "available on request".
- Entry 71 — Preprints.org, 3 Aug 2026, `https://doi.org/10.20944/preprints202608.0100.v1`: the 5-percentage-point / 20%-volume framework applied in §5.3.
- Entry 4 — US CDC MMWR, 11 June 2026, `https://www.cdc.gov/mmwr/volumes/75/wr/mm7522e1.htm`: R₀ 2.51 (IQI 2.27–2.82), four isolation scenarios, projections to 22 August 2026. §5.8.
- Entry 5 — Chamla, Belizaire, Co, Jinadu, Mamadu & Atagbaza (WHO), *Lancet Infect Dis*, 25 June 2026: stochastic SEIRD, ~8,210 cases by September 2026. §5.8.
- Entry 103 — WHO 100-day statement, 24 Aug 2026, `https://reliefweb.int/report/democratic-republic-congo/over-5200-cases-recorded-democratic-republic-congo-crosses-100-days-ebola-outbreak-declaration`: daily average ~90 confirmed cases over the first three months; ECDC WCDTR week 33 giving the 2018–2020 North Kivu/Ituri total of 3,470 cases. §5.8.
- Entry 38 — medRxiv, 30 July 2026, `https://doi.org/10.64898/2026.07.28.26359162`: health-zone CFRs index surveillance and administrative reporting, not severity. §5.7.
- Entry 24 — Boatemaa, Osei & Forkuo, *BMC Infect Dis*, 9 July 2026, `https://doi.org/10.1186/s12879-026-13977-1`: historical BDBV CFR 25–51%.
- Entries 50 and 95 — WHO DON614 (1 Aug) / DON615 (14 Aug) and the **second IHR Emergency Committee statement of 24 Aug 2026** (`https://www.who.int/news/item/24-08-2026-second-meeting-of-the-ihr-emergency-committee-on-the-epidemic-of-ebola-bundibugyo-virus-disease-in-the-democratic-republic-of-the-congo-temporary-recommendations`): PHEIC maintained; new social-measures, waterway-surveillance and border-coordination recommendations; monthly DRC reporting; Uganda monitored 42 days from 28 July.
- Entries 93 and 94 — WHO TAG recommendation to move Ervebo into a Phase 3 ring trial; global stockpile size and Gavi financing.
- Entry 37 — medRxiv, 30 July 2026, `https://doi.org/10.64898/2026.07.28.26359159`: rolling-origin evaluation on this outbreak concluding **21 days is the longest routine operational horizon supportable**. Justifies the sharp band widening at +3/+4.

**Web (methods and epidemiological parameters only; no current-outbreak figures taken from the web). All verified 2026-08-25.**
- **Roosa K, Tariq A, Yan P, Hyman JM, Chowell G.** *Multi-model forecasts of the ongoing Ebola epidemic in the Democratic Republic of Congo, March–October 2019.* **J R Soc Interface** 17(169):20200447, 2020. `https://doi.org/10.1098/rsif.2020.0447` (verified at `https://pmc.ncbi.nlm.nih.gov/articles/PMC7482568/`). Seven models, 29 weekly 1-to-4-week-ahead forecasts, coverage reported by epidemic phase: incline 68.8%, oscillating I 55.0%, oscillating II 87.5%, **decline 80.6%**; the authors note that had projections continued **"the Richards model would have failed to capture the continued endemic state observed"**. **New this run**: the reason a damped-rate model is used instead of a saturating curve now that the curve has turned, and the empirical basis for expecting ~80% coverage at best in a decline phase — hence deliberately wide bands.
- **Chowell G.** *Fitting dynamic models to epidemic outbreaks with quantified uncertainty: a primer for parameter uncertainty, identifiability, and forecasts.* **Infect Dis Model** 2(3):379–398, 2017. `https://doi.org/10.1016/j.idm.2017.08.001` (verified at `https://pmc.ncbi.nlm.nih.gov/articles/PMC5726591/`). Parametric bootstrap: re-estimate parameters from S replicated datasets, characterise the empirical distribution, then **propagate that uncertainty into the forecast** by evaluating f(t+h, Θ̂ᵢ) for i = 1…S; negative-binomial error where the series is overdispersed. **New this run**: the formal justification for reading the intervals off the simulated ensemble rather than off a fitted covariance.
- **Worden L, Wannier R, Hoff NA, et al.** *Projections of epidemic transmission and estimation of vaccination impact during an ongoing Ebola virus disease outbreak in Northeastern Democratic Republic of Congo, as of Feb. 25, 2019.* **PLoS Negl Trop Dis** 13(8):e0007512, 2019. `https://doi.org/10.1371/journal.pntd.0007512`. Stochastic branching process (dispersion k = 0.3/0.5/0.7), negative-binomial autoregression, Theil-Sen regression, Gott's rule; serial interval gamma, mean 14.5 d, SD 5 d; **percentile prediction intervals** at 1/2/4/8-week horizons, better at shorter horizons. The design template for the Monte-Carlo growth-plus-noise structure.
- **Cori A, Ferguson NM, Fraser C, Cauchemez S.** *A new framework and software to estimate time-varying reproduction numbers during epidemics.* **Am J Epidemiol** 178(9):1505–1512, 2013. `https://doi.org/10.1093/aje/kwt133`. Rt is *"the only reproduction number easily estimated in real time"*, requiring only an incidence series and a serial-interval distribution. **New this run**: the method behind the in-repo Rt estimate used in §5.5(a) and the reason it can be read as a contemporaneous rather than retrospective signal.
- **Viboud C, Simonsen L, Chowell G.** *A generalized-growth model to characterize the early ascending phase of infectious disease outbreaks.* **Epidemics** 15:27–37, 2016. `https://doi.org/10.1016/j.epidem.2016.01.002` (re-verified at `https://pmc.ncbi.nlm.nih.gov/articles/PMC4903879/`). Scaling parameter p ∈ [0,1]; across the largest West African Ebola district outbreaks **mean p = 0.59 (range 0.14–0.97)**. Critically, the model characterises *"the ascending phase"* over *"approximately 3–5 generations"* and does **not** extend reliably to later phases — the reason it is retired here (§5.5).
- **WHO Ebola Response Team.** *Ebola virus disease in West Africa — the first 9 months of the epidemic and forward projections.* **NEJM** 371(16):1481–1495, 16 Oct 2014. `https://doi.org/10.1056/NEJMoa1411100`. Mean **serial interval 15.3 ± 9.3 days**, equal to the estimated mean generation time. Justifies a weekly projection step and the Rt → r conversion in §5.5(a).
- **Bah EI, Lamah M-C, Fletcher T, et al.** *Clinical presentation of patients with Ebola virus disease in Conakry, Guinea.* **NEJM** 371:40–47, 2014. `https://doi.org/10.1056/NEJMoa1411249`. Median onset-to-death **8 days (IQR 7–11)**. Used with the community-death share to set the 0.65/0.35 death-lag weights.
- **MacNeil A, Farnon EC, Wamala JF, et al.** *Proportion of deaths and clinical features in Bundibugyo Ebola virus infection, Uganda.* **Emerg Infect Dis** 16(12):1969–1972, 2010. `https://doi.org/10.3201/eid1612.100627`. **17 deaths among 43 confirmed cases = 40%.** Lower part of the κ band.
- **Kratz T, Roddy P, Tshomba Oloma A, et al.** *Ebola virus disease outbreak in Isiro, Democratic Republic of the Congo, 2012.* **PLoS ONE** 10(6):e0129333, 2015. `https://doi.org/10.1371/journal.pone.0129333`. Overall CFR **54.8%**, 50.0% among hospitalised confirmed cases. Licenses the CFR upper tail above the 25–51% review band.

---

## 11. Self-check

Run by the model script (`self-check: PASS`) and re-verified independently by `2026-08-25_numbers-forecast-full_validate.py`, which re-reads the written CSV and re-derives both anchors from `spread_summary.json`, `DRC_numerical_data_daily_metadata.json` and `data/processed/uganda/*.csv` without importing the model (`VALIDATION PASS`):

- Header exactly `forecast_date,anchor_date,days_from_anchor,country,metric,type,horizon,horizon_date,median,lo50,hi50,lo90,hi90`; **32 rows, 16 per country**, no duplicate country × metric × type × horizon key.
- `lo90 ≤ lo50 ≤ median ≤ hi50 ≤ hi90` on all 32 rows; all values non-negative integers.
- Every `horizon_date` is a Sunday on/after forecast_date, the four are exactly the next four Sundays from 2026-08-25, and `days_from_anchor` equals `horizon_date − anchor_date` on every row.
- 90% **and** 50% interval widths **non-decreasing with the horizon** on all sixteen country × metric × type series. DRC 90% widths — cases new 571 → 704 → 932 → 1,177; cases cumulative 571 → 1,057 → 1,831 → 2,879; deaths new 252 → 337 → 458 → 592; deaths cumulative 252 → 528 → 910 → 1,439. Uganda: 2,2,2,2 (cases new); 2,3,4,4 (cases cumulative); 1,1,1,1 (deaths new); 1,1,2,2 (deaths cumulative). The two enforced floors are documented in §7.
- Cumulative ≥ anchor at **every quantile** on every cumulative row, and `cumulative median = anchor + running sum of the block-new medians` **exactly** for both countries and both metrics (DRC cases 5,514 + 636 + 552 + 528 + 512 = 7,742; DRC deaths 2,642 + 341 + 322 + 298 + 288 = 3,891).
- Implied path-consistent cumulative CFR 47.4–53.0% (90%), median 48.5% → 50.2%, against an anchor of 47.91%, a fitted marginal ratio of 0.530–0.559 and historical BDBV benchmarks of 25–51% (review), 40% (2007 Uganda) and 54.8% (2012 Isiro DRC). Implied marginal deaths per case per block 0.536–0.583. (The validator also prints corner-wise CFR brackets, which mix the case and death extremes of *different* paths and therefore span more widely by construction; the path-consistent band above is the meaningful one.)
- Scenario audit (§5.9): every credible level-and-rate estimator and the province-mixture path inside the **50%** band at +1 and mostly throughout; sustained undamped ±20%/week inside the **90%** band; only a sustained undamped −35%/week collapse falls outside, and only at +4.
- Every outbreak figure traces to an in-repo file (§10); every imported method or parameter carries a URL verified on 2026-08-25.
- **Where the data were too thin for a defensible forecast:** **Uganda** (no post-declaration surveillance series in the repo; the hazard is a judgement, not an estimate — §7). Also noted and not modelled separately: **Bas-Uélé**, whose contact follow-up ran at 18.6–59.5% and whose point-of-entry completeness was 42.1% on 22 August; **Haut-Uélé** and **Tshopo**, absent from the national point-of-entry tables on 20–22 August and from the alert table on 19 August; and the **23, 24 and 25 August data days**, which do not exist in the repo — the RFI figures circulating with a 24 August dateline are a restatement of the 21 August sitrep (§2.4) and were not used.
