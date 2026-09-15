# Four-week-ahead numbers forecast — 2026 Bundibugyo virus disease outbreak (DR Congo, Uganda)

- **forecast_date:** 2026-09-15 (run context; Tuesday)
- **Output CSV:** `/home/user/Ebola-Forecast-Claude-all-data-Full/forecasts/numbers/2026-09-15_full.csv` (32 rows = 16 per country)
- **Evidence / diagnostics script:** `/home/user/Ebola-Forecast-Claude-all-data-Full/reasoning/2026-09-15_numbers-forecast-full_fit.py` — rebuilds both series from in-repo files only, reconciles the DRC series against the INSP SitRep narration, parses the provincial case and laboratory record, and writes `2026-09-15_numbers-forecast-full_frame.json`
- **Model script:** `/home/user/Ebola-Forecast-Claude-all-data-Full/reasoning/2026-09-15_numbers-forecast-full_model.py` — seed 20260915, 200,000 draws; prints `self-check: PASS`
- **Independent validator:** `/home/user/Ebola-Forecast-Claude-all-data-Full/reasoning/2026-09-15_numbers-forecast-full_validate.py` — re-reads the written CSV and re-derives both anchors, the anchor week and the horizon dates from the repository without importing the other two scripts; prints `VALIDATION PASS`
- **Basis:** reported **laboratory-confirmed** cases and **confirmed deaths** (deaths among confirmed cases). Suspected and probable cases, and suspected deaths, are excluded throughout.
- **Prior:** `reasoning/2026-09-08_numbers-forecast-full.md` and `forecasts/numbers/2026-09-08_full.csv`. Used as a prior only; §9 records how it scored and what changed.

This forecast covers reported **counts** only. It is not a forecast of curve-shape change, of geographic spillover, or of under-ascertainment.

**Headline: the eight-week national plateau is intact, but its composition has flipped and the flip is now the whole story.** Anchor-aligned 7-day blocks read **584, 548, 546, 651, 569, 527, 563, 596** — a straight-line slope of **+0.2 cases per week** on a mean of 573, i.e. no national trend at all in two months. Underneath it, the anchor week is the second consecutive week in which **North Kivu grew by half**: provincial weekly totals went Ituri **354 → 298 (×0.842)** while North Kivu went **172 → 261 (×1.518)**, after **114 → 172 (×1.509)** the week before. Two consecutive ×1.51 weeks is not noise, and it did not come from newly affected zones — North Kivu's affected-zone count was unchanged at 16/34 all week, so this is growth *inside* established zones (Butembo, Katwa, Beni, Musienene, Masereka, Kyondo). The laboratory denominators confirm it: North Kivu's positivity rose **18.1% → 24.4% (+6.28 pp)** on **2.9% fewer** samples per day, crossing the in-repo transmission threshold for the second week running, while Ituri's positivity *fell* **17.3% → 14.1%** on 2.5% more testing, so Ituri's decline is real too. The central path is therefore **a continuing plateau that is slowly tilting upward as the fast-growing component overtakes the shrinking one** — median weekly-equivalent new confirmed cases **612 (8-day block), 648, 682, 713** against 596 observed in the anchor week — with wide bands, because a curve whose two halves are moving in opposite directions is the configuration in which published EVD forecast coverage is worst.

---

## 1. Countries in scope

| Country | Status at forecast_date | Included? | Basis (in-repo) |
|---|---|---|---|
| **DR Congo** | **Active.** `status: active`, `last_confirmed_case_date: 2026-09-12`. **Seven** affected provinces since 10 September, when **Sud Ubangi** (Bulu health zone) was added: **62 of 167 health zones (37.1%)** and 246 of 3,104 health areas (7.9%). Ituri 28/36, North Kivu 16/34, Haut-Uélé 6/13, Tshopo 7/23, South Kivu 1/34, Bas-Uélé 3/11, plus Bulu. Ituri's share of cumulative cases has fallen 79.3% → 78.9% → 78.3% → **78.0%** across 9–12 September; North Kivu took **53.8%** of the day's new cases on 10 September and **54.9%** on 11 September. | **Yes** | `data/spread-summaries/spread_summary.json` (DRC country record, INSP SitReps n°100–n°121) |
| **Uganda** | **Closed.** `status: ended`, `last_confirmed_case_date: 2026-06-21` — **86 days** before forecast_date. MoH declared the outbreak over 28 July 2026. **WHO external situation report 17, data as of 6 September 2026**, lists Uganda's status as ended with **no new confirmed case and no new confirmed death in the last seven days** and cumulative totals unchanged at 20 confirmed cases / 2 confirmed deaths. Dashboard "Updated 49 days ago". | **Yes, as a closed chain with a live re-importation hazard** | `data/spread-summaries/spread_summary.json` (Uganda record); `data/processed/uganda/*.csv` and `numerical_data_uganda_metadata.json` |

Uganda is retained because the launching brief asks for it and because a re-importation would appear in Uganda's *reported confirmed* series inside the horizon; WHO continues to assess the risk of spread to countries sharing land borders with the DRC as **high** (ESR 17). Its medians are 0 new cases and 0 new deaths at every horizon, with non-zero upper bounds (§7). **On a strict "active/ongoing transmission" test Uganda drops out** — that judgement is recorded rather than buried, and it is unchanged from the last three runs.

Excluded: **France** and **Germany** (imported / medevac cases in high-level isolation, no autochthonous transmission; `spread_summary.json` records France `ended 2026-06-24`). **South Kivu** stays inside the DRC national total but reported **zero** confirmed cases in all seven days of the anchor week (it last confirmed a case on 29 May); it is not dormant on the care side — 16–18 suspected patients in isolation throughout the week. **Sud Ubangi** is inside the DRC total and inside the "other provinces" component of the model; it is a single imported case (§6), not a separate country.

---

## 2. Anchors

| Country | anchor_date | Cum. confirmed cases | Cum. confirmed deaths | Cum. CFR |
|---|---|---|---|---|
| **DRC** | **2026-09-12** (Saturday) | **7,200** | **3,475** | **48.26%** |
| **Uganda** | **2026-07-28** (Tuesday) | **20** | **2** | 10.0% |

### 2.1 DRC provenance and reconciliation

`data/processed/DRC_numerical_data_daily.csv` holds **113 usable report-days, 2026-05-14 → 2026-09-12, with no non-monotone pair**. The only gap in the last 45 days is 2026-08-04 → 2026-08-06 (2 days), five weeks behind the anchor; the anchor is preceded by **38 consecutive daily report-days**, so every window used below is gap-free.

`DRC_numerical_data_daily_metadata.json` shows the GitHub mirror `INRB-UMIE/BDBV2026-Data` supplying rows through **2026-09-10 (7,022 / 3,398)** from `https://raw.githubusercontent.com/INRB-UMIE/BDBV2026-Data/main/data/insp_sitrep/processed/`, with the last two days coming from the INSP fallback parser:

- **2026-09-11**, SitRep **n°120**, 7,113 / 3,437 — `https://insp.cd/sitrep-n120-mvebdb-11-09-2026/` (PDF `SitRep_MVEBDB_120_11_09_2026.pdf`)
- **2026-09-12 (anchor)**, SitRep **n°121**, 7,200 / 3,475 — `https://insp.cd/sitrep-n121-mvebdb-12-09-2026/` (PDF `SitRep_MVEBDB_121_12_09_2026.pdf`)

The fallback block for 12 September also parsed `national_cumulative_recovered_cases: "7"`, which is plainly a mis-parse; that column is correctly left **blank** in the delivered CSV for both 11 and 12 September and is not used here.

**All fourteen of the last report-days reconcile to the unit against the INSP narration** in `spread_summary.json` (`..._fit.py` prints the table; `mismatches in last 14 days: 0`):

| data day | sitrep | cum cases | cum deaths | Δ cases | INSP narrated new cases | Δ deaths | INSP narrated deaths of the day |
|---|---|---|---|---|---|---|---|
| 2026-09-05 | n°114 | 6,604 | 3,175 | 82 | **82** | 41 | 32 community + 9 CTE = **41** |
| 2026-09-06 | *(n°115 absent)* | 6,686 | 3,226 | 82 | — | 51 | — |
| 2026-09-07 | n°116 | 6,757 | 3,267 | 71 | **71** | 41 | 31 + 10 = **41** |
| 2026-09-08 | n°117 | 6,843 | 3,310 | 86 | **86** | 43 | 19 + 24 = **43** |
| 2026-09-09 | n°118 | 6,942 | 3,349 | 99 | **99** | 39 | 29 + 10 = **39** |
| 2026-09-10 | n°119 | 7,022 | 3,398 | 80 | **80** | 49 | 31 + 18 = **49** |
| 2026-09-11 | n°120 | 7,113 | 3,437 | 91 | **91** | 39 | 32 + 7 = **39** |
| **2026-09-12 (n°121, anchor)** | n°121 | **7,200** | **3,475** | **87** | **87** | **38** | 28 + 10 = **38** |

**The one hole in the week is 6 September**, for which SitRep n°115 does not appear in the narration (`report_history` runs …2026-09-06 → 2026-09-08, with no INSP report filed on 7 September for the reporting day of 6 September). Its national pair is nevertheless independently confirmed: **WHO's weekly external situation report 17, data as of 6 September 2026**, records **6,686 cumulative confirmed cases and 3,226 confirmed deaths** — exactly the CSV row — together with "586 confirmed cases and 276 confirmed deaths more than in report 16", and 6,686 − 586 = 6,100, which is precisely the CSV row for 30 August. What is missing for 6 September is only the **provincial split**, handled in §5.3.

**Two further corroborations.** (i) WHO ESR 17's 21-day comparison — 1,665 confirmed cases in 17 August–6 September against 1,759 in the preceding 21 days (**−5.3%**), with Ituri 1,356 → 1,108, North Kivu 293 → **432** and Haut-Uélé 100 → 114 — reproduces the provincial rotation found here on an independent grid. (ii) `other_findings_summary.json` entry 47 records that wire copy continues to run roughly two days behind the national bulletin and that The Rio Times (14 September) sets three rival tallies side by side for the same week; **the national bulletin, not the wire, is the authority**, which is why the anchor is INSP n°121.

### 2.2 Uganda provenance

`data/processed/uganda/numerical_data_uganda_numerical_values.csv`, row `2026-07-28`: `cumulative_confirmed_cases 20`, `cumulative_deaths 2`, `active_contacts_under_follow_up 0`, `contacts_completed_21_day_follow_up 821` of `contacts_listed_all_time 831`, `recoveries 18`, `current_admissions 0`, `imported_cases 15`, `local_cases 5`, `total_persons_tested 3,525`. `numerical_data_uganda_metadata.json` gives `dashboard_as_of_date 2026-07-28` with `dashboard_updated_relative "Updated 49 days ago"`. `numerical_data_uganda_cases.csv` shows the last new confirmed case on **2026-06-21** (19 → 20) and 37 subsequent reported days of zero; **12.3 weeks** of zeros to forecast_date. WHO's 21 cases / 3 deaths includes one probable case and death; on the confirmed basis the anchor is **20 / 2**, which WHO ESR 17 (data as of 6 September) restates unchanged.

---

## 3. Horizons

Week-endings for this outbreak are **Sundays**, verified in-repo: WHO's weekly external situation reports carry "data as of" 26 July, 2 August, 9 August, 16 August, 23 August and **6 September** 2026, all Sundays; ESR 17's increment of 586 cases over report 16 is exactly the single Sunday week 31 August–6 September on this reconstruction (6,686 − 6,100 = 586, and the Sunday-block series gives 586 for the week ending 6 September); and INSP's notification-week epidemic curve runs on ISO weeks. The next four Sunday week-endings **on or after** forecast_date 2026-09-15 (2026-09-13 falls *before* it and is therefore not a horizon):

| horizon | horizon_date | weekday | DRC days_from_anchor | block length | Uganda days_from_anchor |
|---|---|---|---|---|---|
| +1 | 2026-09-20 | Sunday | 8 | **8 days** | 54 |
| +2 | 2026-09-27 | Sunday | 15 | 7 days | 61 |
| +3 | 2026-10-04 | Sunday | 22 | 7 days | 68 |
| +4 | 2026-10-11 | Sunday | 29 | 7 days | 75 |

`+0` is the anchor date, so `cumulative = anchor + running sum of the block-new medians` holds exactly for both countries and both metrics (enforced in the model and re-checked by the validator). **The DRC anchor is a Saturday, so the +1 block is 8 days, not 7.** Every rate quoted below is a *weekly-equivalent* rate, and the +1 `new` row is an 8-day increment (its weekly equivalent is 700 ÷ 8/7 = **612**, i.e. **+2.8%** on the anchor week — the validator prints this). Blocks +2…+4 are clean 7-day Sunday weeks. The anchor's own day, Saturday, carries a day-of-week multiplier of 1.019, essentially neutral, so no anchor-day truncation correction is applied.

---

## 4. Reporting artefacts identified, and how each is handled

1. **The 22 July 2026 provincial-database harmonisation.** `context_summary.json`: INSP integrated the harmonised Ituri and North Kivu provincial databases, raising cumulative confirmed cases 2,536 → 2,905 and confirmed deaths 1,033 → 1,269 in a single day, footnoting that the increases *"do not reflect only the notifications of the last 24 hours"*; WHO quantified the batch component as **272 cases and 174 deaths**. → Removed from every trend fit ("organic"). The anchor keeps the full reported 7,200 / 3,475, because the forecast target is the reported series.
2. **A growing, unreleased reconciliation block.** Ituri treatment-centre deaths carried as "to be allocated" by health zone grew **345 (1 Sep) → 354 (3) → 361 (4) → 366 (5) → 387 (7) → 408 (8 Sep)** (`context_summary.json` entry 17) — +21 on each of 7 and 8 September, the fastest accumulation recorded. These are already inside the national total but their health-zone attribution is pending. **Eight weeks have now passed since the last batch integration.** → Modelled as a recurring **stochastic lump**, P = **0.13 per week**, size lognormal median **85**, log-sd 0.85, death share U(0.45, 0.75), plus a **death-only** harmonisation P = 0.16 per week, lognormal median 12. Strictly one-sided upward.
3. **Suppression, sharper and more concrete than last week.** The single hardest fact for the +1 block: **the entire Ebola response in the Damas health zone (Djugu, Ituri) was suspended from Monday 13 September** — the first day of the +1 block — by doctors, nurses, hygienists and community health workers demanding three months of unpaid risk bonuses and a regular PPE supply, halting *patient care, contact tracing, safe and dignified burials and prevention awareness*, with drivers and ambulance operators having already stopped for four days the previous week (`effectiveness_summary.json` entry 54, Radio Okapi and Congo Quotidien, both 14 September 2026, `direction: not_working`). Alongside it: control-point agents on the **Iga-Barrière–Nizi axis** stopped work at the start of that week (`effectiveness_summary.json` entry 55, Actualite.cd 11 September); **five points of control (Nzebi, Galay, DGRPI Nizi, Base Yedi, Mabakese) on strike for non-payment** on 10 September and Avakubi still non-commissioned for insecurity; only **18 of 30** planned control points activated in Tshopo; point-of-entry reporting completeness running **71.1%, 84.6%, 88.0%, 86.3%, 88.9%** across 7–11 September with **Bas-Uélé at 34.6%** and **South Kivu at 55.5%**; North Kivu's community-engagement actors **unpaid for more than three months** with "refusals, resistance and sometimes violent community incidents multiplying" (12 September); North Kivu's security pillar transmitting **no data at all** on 10 and 11 September. → Modelled as a **suppression** event, P = **0.26 per week** (from 0.20), multiplier U(0.74, 0.95) on that block's notifications, with the recovered fraction itself uncertain at **U(0.25, 0.75)** of the suppressed count in the following block — the widened recovery range is what allows part of a suppression to be a permanent reporting loss rather than a deferral.
4. **An upside artefact: ascertainment capacity arriving inside the horizon.** WHO (ESR 17, 6 September) records diagnostic capacity up from two laboratories at onset to **25 active laboratories** with combined capacity of **more than 3,180 samples per day** (against roughly 450/day actually used across all provinces in the anchor week), a new laboratory established in **Lita**, and about **US$1.5 million** of laboratory supplies being procured; and case-management capacity at **49 treatment centres/units with 1,366 active beds**, "expected to reach **1,898 beds by mid-September 2026**" — inside the +1 block — "with a target of 3,000 beds by end-October". Meanwhile North Kivu is visibly ascertainment-capped: **136–174 samples a day** with positivity at **33.1% (9 Sep)** and **31.6% (10 Sep)**, and treatment-centre occupancy running **115.5% → 130.5% → 132.2% → 141.4% → 139.0% → 150.0%** across 7–12 September, with **no bed available in the Butembo and Katwa centres** on 12 September and **49% of North Kivu patients cared for outside Ebola treatment centres**. → Modelled as **P = 0.22 per block of a U(1.04, 1.18) uplift on the North Kivu component only**, one-sided upward, never given back.
5. **Right-truncation at the anchor day.** No laboratory denominators are published for 11 or 12 September in the repository, so the anchor day cannot be volume-checked. What is available points the other way from truncation: 12 September recorded **1,978 alerts with 91.1% verified** (the best verification rate of the week), **445 validated suspected cases all investigated (100%)** and **923 patients in isolation** — the highest of the outbreak. No uplift applied; the effect is absorbed in the level uncertainty.
6. **Day-of-week effects.** Over the last 35 days the organic notified-case multipliers are Mon 0.918, Tue 1.029, Wed 1.091, Thu 0.939, Fri 1.103, Sat 1.019, **Sun 0.901**. All the block estimators in §5 are 7-day windows and therefore day-of-week balanced by construction; the log-linear panels are day-of-week adjusted before fitting.
7. **A denominator change that is not an epidemiological change.** With Sud Ubangi's addition on 10 September the affected-health-zone denominator jumped from **151 to 167** while the numerator went 61 → 62, so the headline "37.1% of health zones affected" is *lower* than the previous day's 40.4% despite one more affected zone. Percentages of health zones are therefore not comparable across 10 September and are not used as an indicator here.
8. **Persistent internal inconsistencies** (widen the intervals, not correctable). The national contact denominator swings **24,719 → 25,108 → 23,630 → 28,672 → 26,763 → 26,816** across six consecutive days; the 12 September report gives **two different national contact-follow-up rates in the same document** (91.3% in the surveillance section, 88.0% in the summary indicator); `other_findings_summary.json` entry 47 records a three-way spread of rival cumulative totals for the same week in mid-September; entry 51 records the Congolese government and WHO publishing **directly opposed characterisations of the trajectory within three days** (§6).

---

## 5. DRC — the growth read, with arithmetic

All figures come from `2026-09-15_numbers-forecast-full_fit.py` on the reconciled series, with the 22 July lump removed and the one multi-day gap spread evenly ("organic").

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
| 2026-09-05 | 563 | 264 | 1.068 | 0.469 |
| **2026-09-12 (anchor)** | **596** | **300** | **1.059** | **0.503** |

`sd(log weekly case ratio) = 0.1053` over the seven ratios. Mean log ratio over the **last week = +0.0570 (×1.059)**, over the **last two weeks = +0.0615 (×1.063)**, over the **last three weeks = +0.0155 (×1.016)**.

Fitting a straight line to the eight block totals gives a slope of **+0.2 cases per week** on a mean of 573 — flat to three significant figures. **The mature phase of this outbreak has been a plateau at 527–651 confirmed cases a week for eight consecutive weeks, and the last two weeks have run +6.8% and +5.9% within it.**

Rolling 7-day organic case totals, windows ending 16 August → 12 September:
`640 656 642 625 648 615 569 563 551 505 504 488 487 527 516 530 537 548 573 577 563 586 571 593 600 586 591 596`
and deaths:
`367 359 348 332 343 334 317 302 295 268 270 267 256 269 270 292 295 286 271 272 264 276 260 271 277 303 303 300`

**Read.** The rolling case total bottomed at **487 on 28 August** and has climbed for two weeks to **596** — back above the level of mid-August and 22.4% above the trough, though still 9.2% below the 656 peak of 17 August. The rolling death total bottomed at 256 on 28 August and has recovered to **300**. Unlike last week, **cases and deaths are now moving together again**, which removes the sign disagreement that dominated the previous run.

### 5.2 The rise is North Kivu, and the denominator test says it is real

The threshold framework in `flexible_summary.json` entry 71 (Preprints.org, 3 August 2026, `https://doi.org/10.20944/preprints202608.0100.v1`) asks for a 5-percentage-point positivity change or a 20% volume change before positivity may be read as transmission. Applied province by province to the INSP daily laboratory record parsed out of `npi_summary.json`:

| Province | 31 Aug – 5 Sep (6 reported days) | 7–10 Sep (4 reported days) | volume change | positivity change |
|---|---|---|---|---|
| **Ituri** | 310 / 1,789 = **17.3%**, 298.2 samples/day | 173 / 1,223 = **14.1%**, 305.8/day | **+2.5%** | **−3.18 pp** |
| **North Kivu** | 164 / 905 = **18.1%**, 150.8/day | 143 / 586 = **24.4%**, 146.5/day | **−2.9%** | **+6.28 pp** |
| **Haut-Uélé** | 27 / 147 = **18.4%**, 24.5/day | 15 / 276 = **5.4%**, 92.0/day | **+275.5%** | **−12.93 pp** |

**North Kivu crosses the positivity threshold and does not cross the volume threshold — for the second week running.** Its positivity rose 6.3 points while its testing volume *fell* 2.9%; on 9 and 10 September it ran at **33.1%** and **31.6%**. Under the in-repo framework that is a readable transmission signal and the opposite of a detection artefact. **Ituri crosses neither threshold, and its positivity fell**, so its decline is genuine rather than a testing shortfall. **Haut-Uélé's window is not usable as a like-for-like comparison** — its 276 samples over four days are dominated by a single 236-sample day on 10 September against 19, 3 and 21 on the others, so both the +275% volume change and the −12.9 pp positivity change are an artefact of one campaign-scale day. Haut-Uélé's rate is therefore set from its case counts alone with a wide standard deviation.

### 5.3 Provincial decomposition — the sub-epidemic structure

| Province | week to 22 Aug | week to 29 Aug | week to 5 Sep | **week to 12 Sep (anchor)** | week-on-week |
|---|---|---|---|---|---|
| Ituri | 413 | 365 | 354 | **298** | **−15.8%** (log −0.1715) |
| North Kivu | 118 | 114 | 172 | **261** | **+51.8%** (log +0.4174) |
| Haut-Uélé | 34 | 43 | 33 | **29** | **−13.0%** |
| Tshopo | 1 | 4 | 3 | **6** | — |
| Bas-Uélé | 1 | 1 | 1 | **1** | — |
| Sud Ubangi | 0 | 0 | 0 | **1** | new |
| South Kivu | 0 | 0 | 0 | **0** | — |
| **total** | **567** | **527** | **563** | **596** | **+5.9%** |

North Kivu's three successive weekly log ratios are **−0.0345, +0.4113, +0.4174**; Ituri's are **−0.1236, −0.0306, −0.1715**. North Kivu's **+89** more than accounts for the national **+33**.

**The 6 September provincial split is imputed, and this is flagged rather than buried.** SitRep n°115 is absent from the narration, so that day's 82 confirmed cases are allocated by the mean provincial share of the two adjacent days (5 September: Ituri 49 / NK 31 / HU 2; 7 September: Ituri 41 / NK 27 / HU 3), giving **Ituri 48.2, North Kivu 31.1, Haut-Uélé 2.7**. The six directly narrated days of the anchor week give Ituri 250, North Kivu 230, Haut-Uélé 26, Tshopo 6, Bas-Uélé 1, Sud Ubangi 1. The imputation moves North Kivu's week-on-week ratio between ×1.50 (if 6 September were all Ituri) and ×1.57 (if it were all North Kivu), so **no conclusion in this section depends on it**; the provincial totals sum to 596 exactly, matching the reconciled national figure.

**Three facts make this a genuine sub-epidemic rather than a detection wobble.**
1. **No new North Kivu health zone was affected in the anchor week.** The count was 16/34 throughout, unchanged since Kayna on 4 September. The previous run discounted North Kivu's growth as first-detection catch-up in newly affected zones and set its central rate at +0.13/week; the province then delivered +0.417 with a *static* zone set. That discount was wrong and is not repeated.
2. **The denominator test (§5.2) clears it** on positivity, twice in a row.
3. **WHO's independent 21-day grid agrees**: North Kivu 293 → 432 cases across consecutive 21-day windows (+47.4%) while Ituri fell 1,356 → 1,108 (−18.3%).

This is what motivates the model structure. Chowell, Tariq & Hyman's sub-epidemic wave framework (**BMC Medicine 2019;17:164**, `https://doi.org/10.1186/s12916-019-1406-6`) is built on exactly this premise — the observed coarse-scale incidence decomposes into overlapping sub-epidemics at finer scales — and on the 2018–19 DRC Ebola data it outperformed simpler single-curve growth models on both mean interval score and 95% prediction-interval coverage. **A single national growth rate cannot represent a curve in which the largest component is shrinking 16% a week and the second-largest is growing 52% a week.**

### 5.4 Log-linear fits of the daily organic notification rate (windows end at the anchor)

| Window | cases r/wk (raw) | cases r/wk (**DOW-adj**) | fitted weekly level (adj) | deaths r/wk (adj) | deaths level |
|---|---|---|---|---|---|
| 7 d | +0.150 | **−0.011** | 592 | −0.375 | 255 |
| 10 d | +0.014 | **−0.029** | 585 | +0.154 | 305 |
| 14 d | +0.110 | **+0.071** | 615 | +0.022 | 282 |
| 21 d | +0.089 | **+0.071** | 617 | +0.028 | 285 |
| 28 d | +0.030 | **+0.020** | 581 | −0.034 | 265 |

The two windows long enough to contain more than one reporting cycle but short enough to see the current regime (14 d and 21 d) both give **+0.071/week**; the 28-day window gives +0.020 and the very short windows are dominated by the day-to-day noise that the day-of-week adjustment cannot remove. The mean of the 14/21/28-day windows is **+0.054/week**, close to the two-week block ratio of +0.062. **Unlike last week, the case and death panels no longer disagree in sign at the longer windows.**

### 5.5 Central projection

Damped-rate sub-epidemic model. Each component *p* has a weekly notification rate ρ_p that evolves as `ρ_p → ρ_p·e^{r_p Δ}` over a block of Δ weeks, contributing `ρ_p·(e^{r_p Δ}−1)/r_p` cases, with `r_p → r_p·φ_p^Δ` so each component's growth rate decays geometrically toward zero. Monte-Carlo structure and percentile prediction intervals follow **Worden L, Wannier R, Hoff NA, et al., *PLoS Negl Trop Dis* 2019;13(8):e0007512**; parameter uncertainty is propagated by ensemble simulation in the sense of **Chowell G, *Infect Dis Model* 2017;2(3):379–398**. The choice of a damped-rate rather than a saturating curve follows **Roosa K, Tariq A, Yan P, Hyman JM, Chowell G, *J R Soc Interface* 2020;17(169):20200447** (`https://doi.org/10.1098/rsif.2020.0447`), whose 29 weekly 1-to-4-week-ahead forecasts of the 2019 DRC Ebola outbreak produced 95% prediction-interval coverage of **68.8–100% in the incline phase, 37.5–65.0% in oscillating phase I, 0.0–100% in oscillating phase II and 55.6–80.6% in the decline phase** — with the logistic and Richards models both at **0.0%** coverage in oscillating phase II. **Coverage collapses in oscillating phases, and by that taxonomy this outbreak is in one: eight weeks flat, two down, one up, two up, with the composition rotating underneath. That is the single strongest argument for the wide bands below.**

Parameters (all in `..._model.py`):

| Component | anchor rate λ₀ (per week) | level log-sd | central r (per week) | component r sd | truncation | φ (per week) | φ sd | process sd |
|---|---|---|---|---|---|---|---|---|
| **Ituri** | 298.2 | 0.070 | **−0.105** (×0.900) | 0.118 | [−0.58, +0.28] | 0.93 | 0.10 | 0.065 |
| **North Kivu** | 261.1 | 0.110 | **+0.215** (×1.240) | 0.200 | [−0.45, +0.62] | 0.79 | 0.12 | 0.120 |
| **Haut-Uélé** | 28.7 | 0.220 | **−0.090** (×0.914) | 0.270 | [−0.80, +0.70] | 0.90 | 0.16 | 0.220 |
| **Tshopo + Bas-Uélé + South Kivu + Sud Ubangi** | 8.0 | 0.320 | **+0.040** | 0.310 | [−0.90, +0.90] | 0.90 | — | 0.280 |

plus a **common national rate shock ε ~ N(0, 0.112) per week added to every component** (so the components are positively coupled through national response capacity, financing, security and reporting policy — without it the four-component structure would be spuriously well-diversified) and a common national process-noise factor of log-sd 0.080 per block, plus the artefact processes of §4.

**Why these central rates.**
- **Ituri −0.105/week.** The three observed weekly log ratios are −0.1236, −0.0306, −0.1715, mean **−0.1086**; the last two average −0.101. Positivity fell 17.3% → 14.1% on 2.5% *more* testing, so the fall is real. The government's 10 September technical evaluation names slowdowns in **Nia-Nia, Nizi and Mongbwalu** and ten of 61 zones with no case for at least 21 days. Against it, ring opening in Ituri ran **35.7%, 25.4%, 31.2%, 30.1%, 36.6%, 42.4%** across 7–12 September (improving but still poor), safe-burial swabbing covered only 54–67 of 75–96 daily death alerts with failures at Fataki and Mandima, and two fresh amplification settings opened inside the last three days of the week (§6). φ = 0.93 lets the decline flatten slowly rather than terminate; the truncation floor of −0.58 keeps a fast-decline branch alive.
- **North Kivu +0.215/week, φ = 0.79.** Two consecutive weeks at +0.41 are the strongest provincial signal this outbreak has produced, and they came with a static affected-zone set and rising positivity. But **+0.41 is not projectable**, because the province's reported count is capped by what it can test and admit: 136–174 samples a day at 31–33% positivity, beds at 150% with none free at Butembo or Katwa, 49% of patients outside treatment centres. The central rate is therefore roughly half the observed one, and the damping takes North Kivu's growth from **+24.0%/week to +17.8%, +13.9% and +10.8%** across the four blocks, so the province ends the horizon at about **472 cases a week against 261 in the anchor week** — not the ~1,380 that repeating ×1.518 four times would give. The upper truncation of +0.62 still permits an undamped repeat in the tail, and the §4.4 capacity-release process supplies a separate one-sided upside.
- **Haut-Uélé −0.090/week.** 34 → 43 → 33 → 29 is small-number noise on a declining trend; the laboratory window is unusable (§5.2), so the wide sd of 0.270 is the honest representation.
- **Other provinces +0.040/week.** 4 → 8 in one week, with Tshopo 3 → 6, Bas-Uélé notifying a confirmed case at Ganga **after more than ten days of silence** (n°120, 11 September), and **Sud Ubangi newly seeded**. All four are single-digit counts; the sd of 0.310 dominates the central rate.

**Resulting central path.** The deterministic mixture gives block totals **700, 648, 682, 713** (weekly-equivalents **612, 648, 682, 713** — +2.8%, +5.8%, +5.2%, +4.5% per week, a decaying rise). Component composition on the central path:

| block | Ituri | North Kivu | Haut-Uélé | other | total (wk-eq) | NK share |
|---|---|---|---|---|---|---|
| anchor week | 298 | 261 | 29 | 8 | 596 | 43.8% |
| +1 (20 Sep) | 281 | 296 | 27 | 8 | 612 | 48.4% |
| +2 (27 Sep) | 252 | 363 | 25 | 9 | 648 | 56.0% |
| +3 (4 Oct) | 230 | 420 | 23 | 9 | 682 | 61.6% |
| +4 (11 Oct) | 211 | 472 | 22 | 9 | 713 | 66.2% |

**This is the single biggest structural bet in the forecast and it is stated plainly: the central path has North Kivu passing Ituri during the +1 block and reaching two-thirds of the national count by 11 October.** On the daily record the crossover has already happened intermittently — North Kivu outnumbered Ituri 43 to 30 on 10 September and 50 to 33 on 11 September. If instead North Kivu's growth stops dead while Ituri keeps falling, the national path runs at the bottom of the 50% band (§5.8, "NK flat, Ituri −0.105": 9,416 at +4 against a median of 9,943 and a lo90 of 8,854).

**Median re-centring (a methodological note, because it changes the numbers).** Block incidence `(e^{rΔ}−1)/r` is convex in the growth rate, and φ enters convexly too, so the *ensemble median* of a four-component mixture with independent rate draws sits above the mixture evaluated at the median rates — by +0.0% at +1 but +11.5% at +4 in this parameterisation. Left alone, that would make the reported median express the convexity of the parameterisation rather than the central epidemiological judgement, and would produce an **accelerating** median path (+13.4%/week at +2) under a structure that is explicitly damped. The ensemble is therefore re-centred by one multiplicative factor per block and per metric — cases **1.0003, 0.9490, 0.9259, 0.8967**; deaths **0.9774, 0.9499, 0.9223, 0.9009** — so that the simulated median reproduces the deterministic central mixture exactly. This is a **location shift only**: relative band widths, and the implied κ on the median path, are unchanged. The factors are printed by the model script.

**Median reported new cases:** **700 (8 days), 648, 682, 713.** **Median reported cumulative cases:** 7,900 → 8,548 → 9,230 → **9,943** (1.38× the anchor by 11 October).

### 5.6 Deaths and the CFR — a province-weighted κ, not a national one

Deaths lag cases only a little in this outbreak because most fatal cases are ascertained at or after death: across the six narrated days of the anchor week INSP's split of the day's confirmed deaths runs **170 community post-mortem swabs and 79 intra-CTE deaths = 249 (community share 68.3%)**, against 190 / 74 = 72.0% in the preceding block. New deaths in block *w* are therefore modelled as **κ_w·Δ·(0.65·c_w + 0.35·c_{w−1})** in weekly-equivalent case rates, plus the death share of any lump. The clinical parameters behind the weights: median onset-to-death **8 days (IQR 7–11)** in laboratory-confirmed EVD (Bah EI, et al., *NEJM* 2014), sub-generation-time against a **mean serial interval of 15.3 ± 9.3 days** equal to the estimated mean generation time (WHO Ebola Response Team, *NEJM* 2014;371(16):1481–95, `https://www.nejm.org/doi/full/10.1056/NEJMoa1411100`), with a BDBV-specific incubation of **6–7 days** (Hoenen T, *npj Viruses* 2026;4:28, `https://doi.org/10.1038/s44298-026-00204-6`). Together these make a mostly-contemporaneous weekly mapping legitimate.

**The observed κ this week.** Contemporaneous trailing κ: 7-day **0.5034**, 14-day 0.4866, 21-day 0.4941, 28-day 0.5100, 35-day 0.5213. Lag-solved block by block: 0.450 (1 Aug), 0.554 (8 Aug), 0.594 (15 Aug), 0.530 (22 Aug), 0.497 (29 Aug), 0.480 (5 Sep), **0.513 (12 Sep)** — six-block mean 0.528, last three 0.497. **Last week's fall in κ reversed**, which is what one expects if part of it was the post-mortem ascertainment loss recorded then rather than a change in severity.

**The model uses a province-weighted marginal κ**, because the case mix is rotating toward the province with far higher recorded lethality. The relative weight comes from the in-repo record rather than from a news quotation: `context_summary.json` (North Kivu health-system record) states that North Kivu's confirmed-case fatality stood at **63.7% on 9 September 2026 and 63.1% on 10 September against 45.4–45.6% in Ituri and 48.2–48.4% nationally**. Ratio 63.4 / 45.5 = **1.393**. The *level* is pinned so that the mixture reproduces the anchor week exactly:

`298.2·x + 261.1·1.393x + 28.7·0.95x + 8.0·1.07x = 300` → `298.2x + 363.8x + 27.3x + 8.6x = 697.9x = 300` → `x = 0.4299`

giving **κ_Ituri = 0.430, κ_NK = 0.599, κ_Haut-Uélé = 0.408, κ_other = 0.460**, and a mixture κ at the anchor of **0.5034 = 300/596 exactly** (printed by `..._model.py`). Because North Kivu's share of cases rises from 43.8% to 66.2% across the horizon, the mixture κ rises on its own to **0.497 → 0.514 → 0.525 → 0.533** — with **no assumption at all about clinical severity changing**. (An earlier version of this model used the UN humanitarian coordinator's verbal "about 68 in 100" for North Kivu, giving a ratio of 1.511; the in-repo INSP figure is lower and better sourced, and it lowers the death path by about 15 deaths at +4.) Uncertainty: a common national factor log-sd 0.075 on all four, component log-sd 0.11 / 0.15 / 0.28 / 0.35, a per-block random walk of log-sd 0.042, and the resulting mixture truncated to [0.34, 0.70].

**Why no clinical interpretation is placed on the provincial ratios.** `context_summary.json` records WHO's own caution that the provincial gap "may reflect variations in health-care access, timeliness of case detection and care-seeking, insecurity-related barriers affecting response operations and differences in surveillance sensitivity and case ascertainment", and `flexible_summary.json` entry 38 (medRxiv, `https://doi.org/10.64898/2026.07.28.26359162`) finds that health-zone fatality ratios in this outbreak *"index surveillance heterogeneity, ascertainment and administrative reporting rather than biological severity or care quality"*. North Kivu's 63% is used here purely as a **relative ascertainment weight**.

**Median reported new deaths:** **348, 333, 358, 380.** **Median reported cumulative deaths:** 3,823 → 4,156 → 4,514 → **4,894**.

**Implied CFR, path-consistent** (joint percentiles computed within each simulated path, not band corners):

| horizon | 5% | 25% | 50% | 75% | 95% |
|---|---|---|---|---|---|
| +1 (20 Sep) | 47.43% | 48.01% | 48.41% | 48.84% | 49.49% |
| +2 (27 Sep) | 46.95% | 47.95% | 48.64% | 49.37% | 50.52% |
| +3 (4 Oct) | 46.49% | 47.95% | 48.93% | 49.97% | 51.60% |
| +4 (11 Oct) | 46.10% | 48.00% | 49.25% | 50.58% | 52.75% |

The cumulative CFR moves from 48.26% at the anchor to a median **49.22%** at +4 (48.39 → 48.62 → 48.91 → 49.22% on the median path as written to the CSV). The observed path was 48.36% (30 Aug) → 48.08% (5 Sep) → **48.26%** (anchor), i.e. drifting very slowly upward as the mix rotates.

**Where κ ≈ 0.50–0.53 sits against the BDBV record.** Four independent anchors, three of them re-verified on the web this run:
- **32–55%** among confirmed cases across the two previous BDBV outbreaks — the framing used by the 2026 operational-epidemiology paper on this outbreak (Akem TE, Oben EC, *PLOS Global Public Health*, 27 August 2026, `https://doi.org/10.1371/journal.pgph.0006680`).
- **53.8% overall / 50.0% among ETC-treated confirmed patients (9 of 18)**: the 2012 Isiro, DRC BDBV outbreak (Kratz T, Roddy P, Tshomba Oloma A, et al., *PLoS ONE* 2015;10(6):e0129333, `https://doi.org/10.1371/journal.pone.0129333`) — **a Congolese BDBV outbreak has previously run above 50%, which licenses the upper tail here.**
- **40%**: 2007 Uganda — 17 deaths among 43 acute-specimen-confirmed cases (MacNeil A, Farnon EC, Wamala JF, et al., *Emerg Infect Dis* 2010;16(12):1969–1972, `https://doi.org/10.3201/eid1612.100627`).
- **~33% average across BDBV outbreaks** (Hoenen 2026, above), and **25–51%** in the in-repo PRISMA-ScR scoping review (Boatemaa, Osei & Forkuo, *BMC Infect Dis*, 9 July 2026, `https://doi.org/10.1186/s12879-026-13977-1`).

The 90% ceiling on the cumulative CFR (52.75%) stays below the 53.8% Isiro figure; the floor (46.10%) stays well above the 40% of 2007 Uganda. The marginal κ ceiling of 0.70 in the truncation is above anything the DRC has recorded nationally and is deliberately generous, because North Kivu alone has run at 63–69% for months.

### 5.7 External sanity checks against independent models

- `flexible_summary.json` entry 5 (Chamla et al., WHO, *Lancet Infect Dis*, 25 June 2026): stochastic SEIRD central scenario of about **8,210 cases by September 2026**. The median path passes 8,210 between +1 (7,900 on 20 Sep) and +2 (8,548 on 27 Sep) — inside the 50% band throughout. The same model's high scenario (>66,000 cases by September if control fails) is far outside and always has been.
- `flexible_summary.json` entry 150 (IHR Emergency Committee report, meeting 18 August, transmitted 28 August): WHO's comparative assessment gives a **case-based doubling time of 52 days and Rt 1.24** (+0.098/week) and, treating deaths as the more reliable indicator, a **mortality-based doubling time of 21 days and Rt 1.55** (+0.199/week), with the true epidemic estimated at **3–4× the surveillance figure**. The case-based rate lies inside the **50%** band at every horizon; the mortality-based rate lies inside the 50% band at +1 and the **90%** band at +2…+4 (§5.8).
- `flexible_summary.json` entry 4 (US CDC MMWR, 11 June 2026, `https://www.cdc.gov/mmwr/volumes/75/wr/mm7522e1.htm`): median R₀ **2.51 (IQI 2.27–2.82)**; by 22 August, under 70% isolation, "94% of simulations projecting <10,000 cases" and "90% of simulations projected <2,000 deaths". Reported deaths passed 2,000 on 9 August and stand at 3,475; the DRC has run **worse than the 70%-isolation scenario** throughout, and the median cumulative case path crosses 10,000 between +4 and the following week.
- `flexible_summary.json` entry 169 (Preprints.org, 18 August 2026, Lupande Mwenebitu et al., data to 14 July): conditional six-month projections of **2,624 / 3,942 / 10,839** cumulative confirmed cases under rapid containment, continued deceleration and persistence of then-current incidence. Only the third branch remains live, and that is the branch this forecast is on.
- `flexible_summary.json` entry 37 (medRxiv, 30 July 2026): a rolling-origin evaluation of real-time forecasts on this outbreak's own data finds a Gompertz saturating benchmark with 25.9–34.1% coverage for cases and 0–23.5% for deaths, and concludes that **"21 days, not 28, is the longest routine operational horizon supportable"**. The +4 horizon here is 29 days from the anchor. That is a direct warning about the +4 row and is one reason its 90% band spans 8,854–12,350 rather than something tighter.
- `flexible_summary.json` entry 72 (Preprints.org, 30 July 2026, data lock 24 July): health-zone Rt with **Butembo 1.96 (1.06–3.28) and Katwa 1.94 (1.28–2.81)** — both North Kivu, both above 1, both seven weeks stale, and both pointing exactly where the province has since gone. Radio Moto (14 September) gives zone-level totals of **Katwa 487 confirmed cases / 333 deaths** and **Butembo 228 / 157**, i.e. CFRs of 68.4% and 68.9%.

### 5.8 Scenario coverage audit of the DRC cumulative-case band

Run by the model script; a calibration check, not additional forecasts. Scenarios are deliberately **undamped**, so they run harder than the median path in both directions.

| Scenario | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| Flat at the observed anchor block (596/wk) | 7,881 **50%** | 8,477 **50%** | 9,073 **50%** | 9,669 **50%** |
| 8-week mean level, flat (573/wk) | 7,855 **50%** | 8,428 **50%** | 9,001 **50%** | 9,574 **50%** |
| 1-week block ratio, undamped (+0.057/wk) | 7,904 **50%** | 8,558 **50%** | 9,251 **50%** | 9,985 **50%** |
| 2-week mean block ratio, undamped (+0.062/wk) | 7,906 **50%** | 8,565 **50%** | 9,266 **50%** | 10,012 **50%** |
| 3-week mean block ratio, undamped (+0.016/wk) | 7,887 **50%** | 8,499 **50%** | 9,119 **50%** | 9,750 **50%** |
| DOW-adj 10-day fit (585/wk, −0.029) | 7,858 **50%** | 8,416 **50%** | 8,958 **50%** | 9,485 **50%** |
| DOW-adj 14-day fit (615/wk, +0.071) | 7,932 **50%** | 8,622 **50%** | 9,363 **50%** | 10,158 **50%** |
| DOW-adj 21-day fit (617/wk, +0.071) | 7,934 **50%** | 8,627 **50%** | 9,371 **50%** | 10,170 **50%** |
| DOW-adj 28-day fit (581/wk, +0.020) | 7,872 **50%** | 8,473 **50%** | 9,086 **50%** | 9,711 **50%** |
| Province mixture, NK repeats +0.417/wk undamped, Ituri −0.172 | 7,931 **50%** | 8,710 **50%** | 9,720 in 90% | 11,108 in 90% |
| Province mixture, NK flat, Ituri −0.105 | 7,860 **50%** | 8,405 **50%** | 8,923 **50%** | 9,416 in 90% |
| Province mixture, all components at Ituri's last rate (−0.172) | 7,819 **50%** | 8,269 in 90% | 8,648 in 90% | 8,968 in 90% |
| WHO IHR EC case-based Rt 1.24 (+0.098/wk) | 7,921 **50%** | 8,621 **50%** | 9,394 **50%** | 10,246 **50%** |
| WHO IHR EC mortality-based Rt 1.55 (+0.199/wk) | 7,965 **50%** | 8,793 in 90% | 9,803 in 90% | 11,035 in 90% |
| Prior run's central path (563/wk continuation) | 7,840 **50%** | 8,396 **50%** | 8,947 **50%** | 9,494 **50%** |
| **Official "peak passed" claim: sustained undamped −0.15/wk** | 7,826 **50%** | 8,292 in 90% | 8,694 in 90% | 9,039 in 90% |
| Sustained undamped decline −0.25/wk | 7,792 in 90% | 8,189 in 90% | 8,497 **outside** | 8,738 **outside** |
| Sustained undamped decline −0.40/wk | 7,747 in 90% | 8,058 **outside** | 8,266 **outside** | 8,406 **outside** |
| Renewed undamped growth +0.30/wk | 8,012 in 90% | 8,992 in 90% | 10,314 in 90% | 12,098 in 90% |

Deliberate: **every level-and-rate estimator that can be computed from the data — the flat-at-anchor and 8-week-mean levels, all three block ratios, and all five day-of-week-adjusted log-linear fits — sits inside the 50% band at every horizon**, as does WHO's own case-based Rt and the prior run's discarded central path. Both the "North Kivu keeps growing at +52%" and "North Kivu stops dead" province-mixture variants are covered, and so is the **Congolese government's own "the peak was passed in the third week of August" claim** run as a sustained undamped −15%/week. Only extremes with no precedent in this outbreak's own history fall outside: a sustained undamped −25%/week from +3 (nearly twice the fastest weekly fall ever recorded here, ×0.874) and a sustained undamped −40%/week from +2. A renewed undamped +30%/week stays inside the 90% band throughout.

---

## 6. What moved the trend and the interval width (qualitative evidence)

**Pushing the median up and fattening the upper tail:**
- **North Kivu is now the growing component and every operational indicator there is deteriorating.** Treatment- and transit-centre occupancy climbed **115.5% → 130.5% → 132.2% → 141.4% → 139.0% → 150.0%** across 7–12 September, ending with **no bed available in the Butembo and Katwa centres** and **49% of the province's 342 patients cared for outside Ebola treatment centres**. Infection-prevention facility assessment scores fell **50.8% (7 Sep) → 42.5% (9) → 37% (10) → 32.3% (11)**. Household decontamination covered 13 of 26 (7 Sep), 13 of 47 (8), 10 of 27 (10) and **10 of 66 = 15.2% (12 Sep)**; decontamination teams at Katwa, Biena, Masereka, Kyondo, Mabalako and Vuhovi "still had to be activated, trained and motivated". The security pillar has **no permanent vehicle and unpaid agents**, and transmitted no data at all on 10 and 11 September.
- **Community control is failing at the front of the epidemic and the reason is money.** On 12 September INSP records North Kivu's community-engagement actors as having **remained unpaid for more than three months**, with "refusals, resistance and sometimes violent community incidents multiplying"; only **174 of 450 expected community alerts (38.6%)** were notified that day. A confirmed case escaped after confirmation at Masereka; a family at Munzambaye (Butembo) refused decontamination all week; 42 of 67 staff assessed on 9 September were classified at **high exposure risk**. `effectiveness_summary.json` entry 66 (Radio Moto, 14 September) records **16 care providers infected in Katwa with three deaths**, located at triage rather than in isolation units.
- **A seventh province, reached by a case that crossed two international borders undetected.** SitRep n°119 (10 September) records **Sud Ubangi** affected through **Bulu health zone**. `effectiveness_summary.json` entry 57 reconstructs the patient's journey — Kamanyola (South Kivu) on 10 July, Rwanda, Uganda, re-entry through Ituri, Bunia, Kisangani, Lisala, arrival in Sud Ubangi on 3 September, death on 5 September, symptoms on the boat — direct evidence on the reach of border, port and checkpoint screening. 38 contacts were quarantined and >300 vaccine doses deployed; `direction: too_early`.
- **Ebola reached a 70,000-person displacement site three days before forecast_date.** `effectiveness_summary.json` entry 59 (Radio Okapi and Congo Quotidien, 13 September): **three confirmed cases at the Plaine de Savo site** in Djugu, Ituri, shelters holding five to ten people each, too few water containers for handwashing, patients evacuated 20 km to Fataki. This is an Ituri upside risk that arrived after the anchor week closed and is not in any of the fitted rates.
- **Bas-Uélé re-ignited** — a confirmed case at Ganga on 11 September after more than ten days of silence, in a province with **no Ebola treatment or transit centre and no ambulance**, reporting completeness of 34.6%, and no compliant triage unit in any of its 20 hotspot facilities.
- **WHO's own characterisation is the opposite of the government's.** `other_findings_summary.json` entry 51: AP copy carried by NBC News and Al Jazeera (both 11 September) report **WHO saying the outbreak remains out of control and is on track to surpass the 2014–2016 West Africa epidemic**, published in the same three days as the Congolese government's "under control" assessment.
- **Ascertainment is still believed to be a fraction of the truth**, so the reported series can move for detection reasons alone: WHO's IHR Emergency Committee estimate of 3–4×, Africa CDC's "three times", and WHO's laboratory scale-up to 25 laboratories and >3,180 samples/day against roughly 450/day actually used.

**Pushing the median down and deepening the lower tail:**
- **Ituri, still half the national count, is declining faster than at any point in the outbreak** — 413 → 365 → 354 → 298 on rising laboratory volume and falling positivity (17.3% → 14.1%), with its share of cumulative cases slipping 79.3% → 78.0% in four days.
- **The Congolese response team formally declared the epidemic under control on 10 September.** `effectiveness_summary.json` entry 56 (`direction: mixed`): after a technical evaluation in Kinshasa, the government placed the peak at the **start of the third week of August 2026** and reported the curve descending, citing **ten of the 61 affected health zones with no new case for at least 21 days** and slowdowns in Nia-Nia, Nizi and Mongbwalu. The virologist Placide Mbala is quoted saying several more weeks are needed to judge the effect of the measures, and the same reporting lists countervailing indicators (North Kivu at 141.4%, a seventh province). The claim is run explicitly as a scenario in §5.8 and sits inside the 90% band at every horizon.
- **Capacity is arriving on a stated schedule inside the horizon**: 1,366 active beds across 49 treatment centres at 6 September, **1,898 expected by mid-September**, 3,000 targeted by end-October; 25 active laboratories; more than 1,900 health workers trained; over 1,000 IPC kits and 1,200 facility assessments; **US$5.17 million** of PPE as the largest procurement category.
- **Contact follow-up held at or near the operational threshold all week** — 88.3%, 86.5%, 84.4%, 87.6%, 87.5%, 88.0% — with **100% of validated suspected cases investigated on every single day**, and WHO recording an improvement from 84.6% (25–30 August) to 86.9% (31 August–6 September).
- **Ituri's ring opening improved through the week** (25.4% on 8 September to **42.4% on 12 September**), and Ituri household decontamination ran 79.5–100% on most days.
- **Money and structure are in place on paper.** A revised **180-day multisectoral response plan costed at US$1.3 billion** was launched on 4 September (`context_summary.json` entry 72); the Prime Minister called at the 98th cabinet council for reinforced vigilance and submitted an interim financial report on treasury funds. **None of the reports says how much is secured or disbursed** — and the Damas suspension, the checkpoint strikes and three months of unpaid community actors are the direct evidence that it is not yet reaching the field — so it is a costed appeal, not capacity, and it does not move the median inside a four-week horizon.
- **Vaccination cannot bend this curve inside the horizon and is not modelled as doing so.** `effectiveness_summary.json` entry 64 (Healio, 10 September, citing WHO; The Rio Times, 14 September): about **2,000–2,007 frontline workers vaccinated with Ervebo**, stationed in **Tshopo and Bas-Uélé, not in Ituri or North Kivu** — roughly **4% of the 50,000 frontline doses**, two weeks after the campaign began on 27 August. WHO's standing position is that it is **not known whether Ervebo protects against Bundibugyo virus in humans**; 20,000 doses are reserved for a phase 3 trial. Haut-Uélé began a prophylactic and specific treatment protocol at the Isiro treatment centre on **12 September** with INRB consent procedures — too new and too small to model. **No pharmaceutical turning point is built into the central path.**

**Mobility data** (`data/raw/bdbv2026_mobility_data`) is used for structure only: `manifest.json` `checked_at` is still **2026-07-27T00:18:32Z**, unchanged for seven consecutive runs, with OSRM matrices at period 2026-03, IOM DTM weekly matrices ending 2025-12-22 and Flowminder relocation matrices 2026-03 → 2026-04. Its one direct quantitative use is the Uganda re-importation hazard (§7).

---

## 7. Uganda

The chain is closed on both clocks: last confirmed case **2026-06-21** (86 days before forecast_date), 0 active contacts, 821 of 831 contacts through 21-day follow-up, 18 recoveries, 0 admissions, declared over by the Ministry of Health on **28 July 2026**. The **median is therefore 0 new confirmed cases and 0 new confirmed deaths at every horizon**, with cumulative medians at **20 / 2**.

**At-risk window.** Uganda's anchor is 2026-07-28, so `+1` is nominally 54 days away. But in-repo evidence rules out a Ugandan confirmed case through **6 September 2026**: **WHO's weekly external situation report 17, data as of 6 September**, lists Uganda's status as ended with **no new confirmed case and no new confirmed death in the last seven days** and cumulative totals unchanged at 20/2. That is a week newer than the clean statement available last run. The hazard is therefore applied only from **7 September**, giving at-risk windows of **14, 7, 7 and 7 days** at +1…+4.

**Hazard.** Of the seven Uganda–DRC points of entry in the mobility mirror (`cross_border__poe_passengers__static.csv`, `retrieved_on 2026-05-18`), **three are now attached to DRC health zones with a confirmed case in the trailing 21 days**: Mutwanga/Mpondwe (7,326 passengers/week, last case **12 September — the anchor date itself**), Aru/Vurra (3,964, 28 August) and Boga/Ntoroko (1,846, 24 August) — an exposed crossing volume of **13,136 of 30,500 passengers/week (43.1%)**, down from 16,273 (53.4%) last run because **Ariwara/Odramacaku (3,137/week) has passed 21 days** since its DRC health zone last confirmed a case (17 August, 26 days before the anchor). Mahagi/Goli (4,150/week) has been silent since 27 July; Kamango/Busunga (9,158/week) and Binza/Busanza (919) have never been affected.

The two drivers moved in opposite directions and roughly cancel: exposed volume fell 19%, but **Mutwanga — 56% of the remaining exposed volume — is the hottest crossing it has ever been**, with a case on the anchor day and sitting inside the province whose weekly count has risen ×1.51 twice running, with newly affected zones along the Butembo–Lubero axis. Against both, Uganda has closed the border since May and on **13 September** its education ministry imposed **21 days of supervised quarantine on pupils arriving from DR Congo**, barring daily border-crossing pupils from Ugandan schools while transmission remains active (`effectiveness_summary.json` entry 63, Radio Okapi 13 September). The hazard is therefore **held at last run's path: 0.085, 0.093, 0.101, 0.109 per week** across the four blocks. Cluster size is geometric with continuation rising 0.55 → 0.64 (mean 2.2 → 2.8), reflecting that the longer Uganda's dashboard stays dormant the larger an importation is likely to be by the time it is first reported; deaths per confirmed case in a fresh cluster 0.35 — deliberately pessimistic, since Uganda's realised confirmed CFR was **10% (2 of 20)** under full institutional quarantine with remdesivir given to 100% of ETU admissions and 94% ETU survival (US CDC, *MMWR* 2026;75(35), 10 September 2026, `https://www.cdc.gov/mmwr/volumes/75/wr/mm7535a2.htm` — consulted for the parameter only; the anchor itself comes from the in-repo dashboard snapshot, which the MMWR's 20 confirmed cases / 2 deaths independently matches).

Simulated cumulative probabilities: **P(≥1 new confirmed case) = 16.2%, 24.1%, 31.7%, 39.1%** at +1…+4; **P(≥1 new confirmed death) = 8.9%, 13.7%, 18.8%, 24.1%**.

**Upper bounds and the one enforced floor.** The cumulative case upper bounds are hazard-derived and widen naturally (22, 23, 24, 25); the cumulative death upper bounds are 3, 3, 4, 4. For the *new* case rows the simulated 95th percentile is **2 in every block**. For the *new* death rows the raw 95th percentile is 0 in every block, because a single block's death probability is 6–9%; displaying zero upside for a live hazard is what the task forbids, so a documented floor applies: **Uganda new-death hi90 = 1 at all four horizons** — the smallest cluster the model can generate, not a percentile.

**Where the data are too thin for a defensible forecast.** There is **no post-declaration Ugandan surveillance series in the repository** — no ongoing testing volumes, no border-screening time series, no alert counts, and a dashboard that has not moved in 49 days. The re-importation hazard is a **judgement** anchored on DRC-side crossing volumes, on the border health zones' confirmed-case dates and on the single observed importation chain in the 17 weeks since Uganda's index case — **not an estimate from Ugandan data**. Treat the Uganda upper bounds as order-of-magnitude. `other_findings_summary.json` entry 10 also records an unresolved dispute over the date of Uganda's last case (21 June vs 16 July, the latter being the last patient's discharge date) and over which declaration is authoritative, so the formal clock cannot be pinned from the repository either. The unobserved window is **9 days** (7–15 September), against 8 days (1–8 September) last run: WHO ESR 17 pushed the clean statement forward a week, but forecast_date moved a week too.

---

## 8. Results

`forecasts/numbers/2026-09-15_full.csv` — 32 rows, 16 per country. Median **[50% interval]** (90% interval). **The +1 DRC block is 8 days; +2…+4 are 7-day Sunday weeks.**

**DRC — anchor 2026-09-12: 7,200 cases / 3,475 deaths.**

| metric | type | +1 (20 Sep, 8 d) | +2 (27 Sep) | +3 (4 Oct) | +4 (11 Oct) |
|---|---|---|---|---|---|
| cases | new | **700** [616–794] (509–956) | **648** [527–798] (392–1,079) | **682** [506–921] (332–1,431) | **713** [484–1,059] (281–1,909) |
| cases | cumulative | **7,900** [7,816–7,994] (7,709–8,156) | **8,548** [8,380–8,766] (8,172–9,141) | **9,230** [8,914–9,672] (8,544–10,501) | **9,943** [9,419–10,719] (8,854–12,350) |
| deaths | new | **348** [306–397] (256–488) | **333** [274–407] (210–550) | **358** [270–478] (182–735) | **380** [262–559] (156–995) |
| deaths | cumulative | **3,823** [3,781–3,872] (3,731–3,963) | **4,156** [4,068–4,273] (3,960–4,478) | **4,514** [4,353–4,744] (4,163–5,172) | **4,894** [4,628–5,297] (4,337–6,131) |

Weekly-equivalent medians for new cases: **612, 648, 682, 713** against **596** observed in the anchor week. Implied cumulative CFR on the median path: **48.39%, 48.62%, 48.91%, 49.22%**. Implied marginal deaths per notified case: **0.497, 0.514, 0.525, 0.533**.

**Uganda — anchor 2026-07-28: 20 cases / 2 deaths.**

| metric | type | +1 (20 Sep) | +2 (27 Sep) | +3 (4 Oct) | +4 (11 Oct) |
|---|---|---|---|---|---|
| cases | new | **0** [0–0] (0–2) | **0** [0–0] (0–2) | **0** [0–0] (0–2) | **0** [0–0] (0–2) |
| cases | cumulative | **20** [20–20] (20–22) | **20** [20–20] (20–23) | **20** [20–21] (20–24) | **20** [20–22] (20–25) |
| deaths | new | **0** [0–0] (0–1) | **0** [0–0] (0–1) | **0** [0–0] (0–1) | **0** [0–0] (0–1) |
| deaths | cumulative | **2** [2–2] (2–3) | **2** [2–2] (2–3) | **2** [2–2] (2–4) | **2** [2–2] (2–4) |

---

## 9. How the prior scored, and what changed

The realised series runs to **12 September**, one day short of the previous run's +1 horizon of 13 September. Where a 13 September figure is needed it is stated as an estimate, not as data: the anchor week's mean daily rate is 596/7 = 85.1 cases and 300/7 = 42.9 deaths, and Sunday's day-of-week multiplier is 0.901, so **13 September ≈ 7,200 + 77 = 7,277 cases and 3,475 + 39 = 3,514 deaths**.

| forecast run | horizon | median [50%] | outturn | verdict |
|---|---|---|---|---|
| 2026-09-01 | +1, 6 Sep cases | 6,579 [6,498–6,676] | **6,686** | just above hi50, inside 90% — **under-predicted by 1.6%** |
| 2026-09-01 | +1, 6 Sep deaths | 3,210 [3,175–3,254] | **3,226** | inside 50% |
| 2026-08-25 | +2, 6 Sep cases | 6,702 [6,524–6,948] | **6,686** | inside 50% (0.2% high) |
| 2026-08-25 | +2, 6 Sep deaths | 3,305 [3,215–3,426] | **3,226** | inside 50% (2.4% high) |
| 2026-09-08 | +1, 13 Sep cases | 7,239 [7,162–7,324] | ≈7,277 (est.) | inside 50% |
| 2026-09-08 | +1, 13 Sep deaths | 3,481 [3,438–3,529] | ≈3,514 (est.) | inside 50% |
| 2026-09-01 | +2, 13 Sep cases | 7,038 [6,871–7,264] | ≈7,277 (est.) | above hi50, inside 90% — **under-predicted** |
| 2026-08-25 | +3, 13 Sep cases | 7,230 [6,938–7,663] | ≈7,277 (est.) | inside 50% |

**The pattern is a consistent mild under-prediction at short horizons**, appearing in the 25 August and 1 September runs and corrected in the 8 September one. That is the main reason this run carries the observed two-week rise into the central path rather than reverting to the flat eight-week mean.

**What changed from the 8 September run:**
1. **North Kivu's central rate roughly doubled, from +0.13 to +0.215/week.** Last run attributed North Kivu's +50.9% week largely to first-detection catch-up in Biena, Manguredjipa and Kayna and discounted it hard, projecting the province from 172 to 230 by 4 October. It reached 261 in one week, **with no newly affected zone at all** — which falsifies the catch-up explanation. The discount is replaced by a capacity-cap argument (§5.5), which limits the rate for a different and better-evidenced reason.
2. **The national central path turns from a flat plateau to a slowly rising one** (weekly-equivalents 612 → 713 rather than 556 → 590), purely as the arithmetic of the two-component mixture — no component's rate is set above the rate the data show.
3. **The provincial lethality ratio is re-sourced** from a news quotation (68/45 = 1.511) to the in-repo INSP record (63.4/45.5 = 1.393), which lowers the death path by about 15 deaths at +4 and keeps the marginal κ under 0.54.
4. **Suppression probability raised 0.20 → 0.26** on the strength of a *named, dated, total* response suspension in the Damas health zone beginning on the first day of the +1 block, plus the checkpoint strikes and three months of unpaid North Kivu community actors; and the recovered fraction is now uncertain (U(0.25, 0.75)) rather than fixed at 0.55, which deepens the lower tail.
5. **North Kivu capacity-release probability raised 0.15 → 0.22** because WHO's bed target of 1,898 by mid-September falls inside the +1 block and North Kivu's positivity has reached 31–33%.
6. **A median re-centring step was added** (§5.5) so that the reported median expresses the structural central path rather than the convexity of the parameterisation. Without it the medians would have been about 12% higher at +4 and the median path would have been accelerating under a damped structure.
7. **The Uganda hazard path is unchanged** but the clean window advanced from 31 August to 6 September on WHO ESR 17, and the exposed crossing volume fell from 53.4% to 43.1% as Ariwara aged out of the 21-day window.

---

## 10. Sources

**In-repo outbreak figures (every number in §2, §5 and §7 traces to one of these):**
- `data/processed/DRC_numerical_data_daily.csv` and `DRC_numerical_data_daily_metadata.json` — daily cumulative confirmed cases and confirmed deaths; GitHub mirror `https://raw.githubusercontent.com/INRB-UMIE/BDBV2026-Data/main/data/insp_sitrep/processed/` through 2026-09-10, INSP fallback for 2026-09-11 (`https://insp.cd/sitrep-n120-mvebdb-11-09-2026/`) and 2026-09-12 (`https://insp.cd/sitrep-n121-mvebdb-12-09-2026/`).
- `data/processed/uganda/numerical_data_uganda_cases.csv`, `..._numerical_values.csv`, `..._metadata.json`.
- `data/spread-summaries/spread_summary.json` — INSP SitReps n°100–n°121, WHO external situation reports 13, 15 and 17, Africa CDC executive situation briefs; provincial and health-zone status.
- `data/npi-summaries/npi_summary.json` — daily laboratory denominators (7–10 September), bed occupancy, ring opening, decontamination, contact follow-up, safe-burial swabbing, points of entry.
- `data/context-summaries/context_summary.json` — the 22 July harmonisation; the Ituri "to be allocated" death block; North Kivu provincial case fatality (63.7% on 9 September, 63.1% on 10 September vs Ituri 45.4–45.6%); the US$1.3 billion 180-day plan; North Kivu security-pillar resourcing.
- `data/pharma-summaries/pharma_summary.json` — Ervebo posture; Haut-Uélé prophylactic/specific treatment start at Isiro, 12 September.
- `data/web_research/{effectiveness,other_findings,flexible,acceptance}_summary.json` — entries cited inline by index in §5.7 and §6.
- `data/raw/bdbv2026_mobility_data/` — `manifest.json` (`checked_at 2026-07-27`), `cross_border__poe_passengers__static.csv`.

**Method and parameter sources consulted on the web this run (no current-outbreak figures were taken from the web):**
- Chowell G, Tariq A, Hyman JM. *A novel sub-epidemic modeling framework for short-term forecasting epidemic waves.* BMC Medicine 2019;17:164. https://doi.org/10.1186/s12916-019-1406-6 — sub-epidemic decomposition; outperformed simpler growth models on an ongoing DRC Ebola outbreak in mean interval score and 95% PI coverage.
- Roosa K, Tariq A, Yan P, Hyman JM, Chowell G. *Multi-model forecasts of the ongoing Ebola epidemic in the Democratic Republic of Congo, March–October 2019.* J R Soc Interface 2020;17(169):20200447. https://doi.org/10.1098/rsif.2020.0447 — 29 weekly 1-to-4-week-ahead forecasts; 95% PI coverage by phase (incline 68.8–100%, oscillating I 37.5–65.0%, oscillating II 0.0–100%, decline 55.6–80.6%); logistic and Richards at 0.0% coverage in oscillating II.
- Worden L, Wannier R, Hoff NA, et al. PLoS Negl Trop Dis 2019;13(8):e0007512 — Monte-Carlo percentile prediction intervals.
- Chowell G. *Fitting dynamic models to epidemic outbreaks with quantified uncertainty.* Infect Dis Model 2017;2(3):379–398 — ensemble parameter uncertainty.
- WHO Ebola Response Team. *Ebola virus disease in West Africa — the first 9 months.* NEJM 2014;371(16):1481–95. https://www.nejm.org/doi/full/10.1056/NEJMoa1411100 — mean incubation 11.4 days; mean serial interval 15.3 ± 9.3 days = mean generation time.
- Bah EI, et al. NEJM 2014 — median onset-to-death 8 days (IQR 7–11) in laboratory-confirmed EVD.
- Hoenen T. *Bundibugyo virus — perspectives for the current outbreak.* npj Viruses 2026;4:28. https://doi.org/10.1038/s44298-026-00204-6 — BDBV incubation averages 6–7 days (up to 21); average BDBV CFR reported at ~33%; only 169 cases in the two previously recognised BDBV outbreaks.
- Kratz T, Roddy P, Tshomba Oloma A, et al. *Ebola virus disease outbreak in Isiro, DRC, 2012.* PLoS ONE 2015;10(6):e0129333. https://doi.org/10.1371/journal.pone.0129333 — overall CFR 53.8% across 52 cases; 50.0% (9/18) among ETC-treated confirmed patients.
- Akem TE, Oben EC. *Operational epidemiology of the early phase of the 2026 Bundibugyo virus disease outbreak in the DRC and Uganda.* PLOS Global Public Health, 27 August 2026. https://doi.org/10.1371/journal.pgph.0006680 — CFR among confirmed cases in the two previous BDBV outbreaks ranged 32–55%; 20-day symptom-onset-to-first-laboratory-detection delay in this outbreak.
- US CDC. *Notes from the Field: Clinical Characteristics of Patients with Ebola Disease Caused by Bundibugyo Virus — Uganda, 2026.* MMWR 2026;75(35), 10 September 2026. https://www.cdc.gov/mmwr/volumes/75/wr/mm7535a2.htm — used only for the Uganda cluster-lethality parameter (20 confirmed cases, 2 deaths, CFR 10%; 90% ETU-admitted, 100% given remdesivir, 94% ETU survival).
- MacNeil A, Farnon EC, Wamala JF, et al. Emerg Infect Dis 2010;16(12):1969–1972. https://doi.org/10.3201/eid1612.100627 — 2007 Uganda BDBV: 17 deaths among 43 acute-specimen-confirmed cases (40%). *(Carried from the in-repo prior; not re-fetched this run.)*

---

## 11. Self-check

Run by `..._model.py` (`self-check: PASS`) and independently by `..._validate.py` (`VALIDATION PASS`), which re-derives both anchors, the anchor week, the horizon dates and the INSP reconciliation from the repository without importing the other scripts:

- **Header** matches `forecast_date,anchor_date,days_from_anchor,country,metric,type,horizon,horizon_date,median,lo50,hi50,lo90,hi90` exactly.
- **32 rows, 16 per country**, one per country × metric × type × horizon, no duplicates.
- **Ordering** `lo90 ≤ lo50 ≤ median ≤ hi50 ≤ hi90` holds in all 32 rows; all values are **non-negative integers**.
- **Intervals widen with horizon**: both the 50% and 90% cumulative band widths are non-decreasing from +1 to +4 for both metrics and both countries, and the 90% band is at least as wide as the 50% everywhere.
- **Cumulative ≥ anchor** at every bound (`lo90 ≥ anchor` enforced), and **cumulative median = anchor + running sum of the new medians** exactly, for both metrics and both countries.
- **`days_from_anchor` = horizon_date − anchor_date** in every row; horizons are Sundays on or after forecast_date; the DRC +1 block is 8 days.
- **Implied CFR** on the DRC median path is 48.39 → 49.22%, inside the 40–55% guard; **marginal deaths per notified case** is 0.497 → 0.533, inside the 0.34–0.62 guard and inside the BDBV band anchored by the 2012 Isiro outbreak (§5.6).
- **Uganda new-case and new-death hi90 are ≥ 1 at every horizon**, so a live hazard is never displayed with zero upside.
- **Anchor reconciliation**: the validator independently re-reads the INSP narration and confirms SitRep n°121 for 12 September 2026 gives 7,200 confirmed cases and 3,475 confirmed deaths, matching the CSV row.
- **Every figure traces to a real source**: outbreak numbers to the in-repo files listed in §10; every method and parameter brought from outside to a cited publication with a URL.

**Known weaknesses, stated rather than hidden.** (i) The 6 September provincial split is imputed (§5.3) — the national pair for that day is confirmed by WHO ESR 17 but the provincial breakdown is not in the repository. (ii) No laboratory denominators exist for 11 or 12 September, so the anchor day cannot be volume-checked. (iii) Haut-Uélé's denominator test is unusable because one 236-sample day dominates the window. (iv) The whole Uganda forecast rests on a judgement-based hazard, not on Ugandan surveillance data (§7). (v) The +4 horizon is 29 days from the anchor, beyond the 21-day operational limit that the in-repo rolling-origin evaluation recommends for this outbreak.
