# Four-week-ahead numbers forecast — 2026 Bundibugyo virus disease outbreak (DR Congo, Uganda)

- **forecast_date:** 2026-08-18 (run context; Tuesday)
- **Output CSV:** `/home/user/Ebola-Forecast-Claude-all-data-Full/forecasts/numbers/2026-08-18_full.csv` (32 rows = 16 per country)
- **Fit / diagnostics script:** `/home/user/Ebola-Forecast-Claude-all-data-Full/reasoning/2026-08-18_numbers-forecast-full_fit.py`
- **Model script:** `/home/user/Ebola-Forecast-Claude-all-data-Full/reasoning/2026-08-18_numbers-forecast-full_model.py` (seed 20260818, 200,000 draws; prints `self-check: PASS`)
- **Independent validator:** `/home/user/Ebola-Forecast-Claude-all-data-Full/reasoning/2026-08-18_numbers-forecast-full_validate.py` (re-reads the written CSV, re-derives both anchors from the repo without importing the model; prints `VALIDATION PASS`)
- **Basis:** reported **laboratory-confirmed** cases and **confirmed deaths** (deaths among confirmed cases). Suspected and probable cases, and suspected deaths, are excluded throughout.
- **Prior:** `reasoning/2026-08-11_numbers-forecast-full.md` and `forecasts/numbers/2026-08-11_full.csv`. Used as a prior only; §9 records how it verified and what changed.

This forecast covers reported **counts** only. It is not a forecast of curve-shape change, of geographic spillover, or of under-ascertainment.

**Headline change from the prior run: the plateau is over.** The last complete 7-day block (9–15 August) carried **651 confirmed cases and 365 confirmed deaths** — the highest of the outbreak on both metrics — against 546 / 303 in the preceding block. The central path is therefore revised from *flat* to *modest damped growth*, and the level is raised from 545 to 660 organic cases per week.

---

## 1. Countries in scope

| Country | Status at forecast_date | Included? | Basis (in-repo) |
|---|---|---|---|
| **DR Congo** | **Active.** `status: active`, `last_confirmed_case_date: 2026-08-15`. Transmission across **six** provinces after **Bas-Uélé** became newly affected on 12 August (first case, Buta health zone) and Tshopo health zone was added on 13 August: **55 of the 151 health zones** of Haut-Uélé, Ituri, North Kivu, South Kivu, Tshopo and Bas-Uélé, and 246 of 3,104 health areas. 38 health zones have a confirmed case dated on or after 9 August. Ituri concentrates 84.8% of cumulative confirmed cases and 88.1% of the new cases on the anchor day. | **Yes** | `data/spread-summaries/spread_summary.json` (DRC country record; Buta, Tshopo HZ, Bas-Uélé records) |
| **Uganda** | **Closed and declared over.** `status: ended`, `last_confirmed_case_date: 2026-06-21`. The Ministry of Health declared the outbreak over on **28 July 2026**; Africa CDC briefs through No. 83 (reporting date 8 August) each restate that Uganda's 20 confirmed cases / 2 deaths / 18 recoveries are retained "only as historical continental totals" and are excluded from DRC operational indicators. WHO DON615 (14 August) records that WHO monitoring continues for **42 days from 28 July**, i.e. to **8 September 2026** — inside this forecast's horizon. | **Yes, as a closed chain with a live re-importation hazard** | `data/spread-summaries/spread_summary.json` (Uganda and Kampala records); `data/processed/uganda/*.csv`; `data/web_research/flexible_summary.json` entry 50 |

Uganda is retained because the launching brief asks for it and because a re-importation would appear in Uganda's *reported confirmed* series inside the horizon. Its medians are 0 new cases and 0 new deaths at every horizon, with non-zero upper bounds (§7). On a strict "active/ongoing transmission" test Uganda would now drop out — that judgement is recorded rather than buried.

Excluded: France and Germany (medevac / exported cases treated in high-level isolation units, no autochthonous transmission — `pharma_summary.json` entries 26 and 45). South Kivu is inside the DRC national total but its own episode is effectively closed: on 14 August it recorded 36 alerts, one validated suspected case, **one sample analysed with no positive result**, and by 15 August it "no longer had any active contact".

---

## 2. Anchors

| Country | anchor_date | Cum. confirmed cases | Cum. confirmed deaths | Cum. CFR |
|---|---|---|---|---|
| **DRC** | **2026-08-15** (Saturday) | **4,945** | **2,325** | **47.02%** |
| **Uganda** | **2026-07-28** (Tuesday) | **20** | **2** | 10.0% |

### 2.1 DRC provenance

`data/processed/DRC_numerical_data_daily.csv`'s last row is `DRC,2026-08-15,4945,2325,1040`. Three in-repo lines of evidence agree on it:

1. `data/spread-summaries/spread_summary.json`, DRC country record: *"INSP's situation report N°093 for the reporting day of 15 August 2026 records 101 new confirmed cases and 33 confirmed community deaths nationally, notified in Ituri (89 cases), North Kivu (8), Haut-Uélé (3) and Tshopo (1) … The country reaches 4 945 cumulative confirmed cases and 2 325 confirmed deaths (case fatality 47.0%)."*
2. `data/processed/DRC_numerical_data_daily_metadata.json`, `insp_fallback`: `date: 2026-08-15`, `national_cumulative_confirmed_cases: "4945"`, `national_cumulative_confirmed_deaths: "2325"`, `national_cumulative_recovered_cases: "1040"`, `post_url: https://insp.cd/sitrep-n093-mvebdb-15-08-2026/`, `pdf_url: https://insp.cd/wp-content/uploads/2026/08/SitRep_MVEBDB_093_15_08_2026.pdf`, `report_number: 93`.
3. `report_history` in the summaries carries `('2026-08-16','INSP','2026-08-15_INSP_report.pdf')` as its last entry — publication 16 August for data day 15 August, the same +1-day pattern as every earlier pair. **No later data day exists in the repo**, so 15 August is the anchor; the forecast_date is three days after it.

### 2.2 Four repairs to the last ten days of the CSV, all sourced in-repo

The delivered CSV needs four corrections before the daily series can be differenced. Every replacement value is the INSP situation report quoted verbatim in `spread_summary.json`, identified by sitrep number and reporting day; nothing is remembered or taken from the web.

| CSV row as delivered | Problem | Value used | In-repo source for the correction |
|---|---|---|---|
| `2026-08-05,,,,,,,14673` | cases/deaths blank; only `suspected_cases_under_investigation` parsed. `insp_gap_fallbacks` for 2026-08-05 lists every case/death column as `missing_columns` (post `https://insp.cd/sitrep-n083-mve-b_05-08-2026/`). | **4,053 / 1,850** | INSP n°083, reporting day 5 August (`spread_summary.json`); the provincial table gives 1,851 against 1,850 in the key indicators — the key-indicator value is retained and is the one consistent with 1,801 + 49. |
| `2026-08-06,5,53,3,4,,2,` | Cumulative cannot fall from 3,973 to 5. A PDF-grid mis-parse of `https://insp.cd/sitrep-n084-mvebdb-06-08-2026/`, recorded verbatim in `insp_gap_fallbacks`. | **4,120 / 1,887** | INSP n°084, reporting day 6 August. |
| `2026-08-08,4209,1916,828` | This is INSP n°085, whose **reporting day is 7 August**, not 8 August. Re-dating it is not cosmetic: leaving it on 8 August erases a whole report day and understates the current notification rate. | **re-dated to 2026-08-07**, and **2026-08-08 filled with 4,294 / 1,960** | INSP n°085 for reporting day 7 August gives 4,209 / 1,916 with 89 new cases; Africa CDC brief 82 *"for the reporting date of 7 August 2026"* gives the identical triplet **including 828 recoveries**, matching the CSV row's recovered column exactly. INSP **n°086 for the reporting day of 8 August** gives 4,294 / 1,960 with 85 new cases and 29 new deaths (Ituri 68, North Kivu 10, Haut-Uélé 7); Africa CDC brief 83 for 8 August gives the same pair plus 849 recoveries. From 2026-08-09 on the mirror's labels agree with the INSP reporting days (n°087 = 9 Aug = 4,381; n°088 = 10 Aug = 4,449; n°089 = 11 Aug = 4,566), so this is a one-row artefact, the same one identified in the prior run. |
| `2026-08-12,4665,634,2184` / `2026-08-13,4727,749,2214` / `2026-08-14,4843,777,2272` | The **deaths and recovered columns are transposed** and the third value is spurious. `insp_gap_fallbacks` for 2026-08-12 records `national_cumulative_recovered_cases: "2184"` and `national_cumulative_confirmed_deaths: "634"`; but recoveries were 918 on 11 August and 1,040 on 15 August, so 634 cannot be a recovery count, while 2,184 sits exactly between the 11 August (2,128) and 15 August (2,325) death totals. | deaths **2,184 / 2,214 / 2,272**; recoveries treated as missing on those three days | INSP n°090 (12 Aug) = 4,665 / **2,184**; n°091 (13 Aug) = 4,727 / **2,214**; n°092 (14 Aug) = 4,843 / **2,272**, each quoted in `spread_summary.json` with the day's new-case and new-death counts. |

### 2.3 The reconciled series closes on the narrated 24-hour notifications *and* on two independent WHO weekly totals

| data day | sitrep | cum cases | cum deaths | Δ cases | INSP narrated new cases | Δ deaths | INSP narrated new deaths |
|---|---|---|---|---|---|---|---|
| 2026-08-02 | n°080 | 3,802 | 1,707 | 54 | 58 | 50 | 37 |
| 2026-08-03 | n°081 | 3,874 | 1,751 | **72** | **72** | 44 | 44 |
| 2026-08-04 | n°082 | 3,973 | 1,801 | **99** | **99** | 50 | 52 |
| 2026-08-05 | n°083 | 4,053 | 1,850 | **80** | **80** | **49** | **49** |
| 2026-08-06 | n°084 | 4,120 | 1,887 | **67** | **67** | 37 | 15 (cover) / 42 (key messages) |
| 2026-08-07 | n°085 | 4,209 | 1,916 | **89** | **89** | **29** | **29** |
| 2026-08-08 | n°086 | 4,294 | 1,960 | **85** | **85** | 44 | 29 |
| 2026-08-09 | n°087 | 4,381 | 2,011 | **87** | **87** | 51 | — |
| 2026-08-10 | n°088 | 4,449 | 2,061 | **68** | **68** | 50 | — |
| 2026-08-11 | n°089 | 4,566 | 2,128 | 117 | 118 (record day) | 67 | — |
| 2026-08-12 | n°090 | 4,665 | 2,184 | 99 | 100 | **56** | 53 |
| 2026-08-13 | n°091 | 4,727 | 2,214 | **62** | **62** | **30** | **30** |
| 2026-08-14 | n°092 | 4,843 | 2,272 | **116** | **116** | **58** | **58** |
| **2026-08-15 (n°093, anchor)** | n°093 | **4,945** | **2,325** | 102 | 101 + 1 footnoted | **53** | **53** (33 community + 20 in CTE) |

The case column reconciles to the unit on nine of fourteen days and to within one case on three more; the 15 August +102 against 101 narrated is explained by INSP's own footnote (a Makiso-Kisangani case registered on 14 August had been omitted from n°092's cumulative). The death column carries the same small one-sided upward retrospective flow as before (8 August: cumulative +44 against 29 notified), modelled explicitly in §4.2.

**Two independent WHO weekly totals match the reconstruction exactly.** `data/web_research/effectiveness_summary.json` entry 5 records WHO's global account stating that *"the week to 30 July was the highest weekly total so far with **567 cases and 296 deaths**"* — exactly my **organic** (22-July-lump-removed) figures for the Sunday week ending 26 July. `data/web_research/other_findings_summary.json` entry 8 records AP copy of 17 August citing WHO for *"a record weekly total of **579 cases and 304 deaths** in the previous week"* — exactly 4,381 − 3,802 and 2,011 − 1,707, my reconciled Sunday week ending **9 August**. Two WHO weekly aggregations landing to the unit on my differenced series, one of them on the lump-corrected figure, is the strongest available check that the reconciliation and the lump treatment are right.

### 2.4 Source disagreement, reconciled

`other_findings_summary.json` entry 8 (confidence high, sources through 17 August) records that outlets continue to publish different cumulative pairs for the same days and to credit the same pair to different institutions. The entry also flags a fresh internal inconsistency: AP copy carried by ABC News and NBC News (both 17 August) attributes "the latest cumulative pair" to *"Congolese government data released overnight into Monday"* and reports a 24-hour increment of **101 new cases and 33 deaths** — which is precisely INSP n°093's 15 August narration (101 new cases; 33 confirmed **community** deaths of a 53-death total). **This is an aggregator restating the 15 August sitrep with a Monday dateline, not a new data day**, and it is treated as such: the anchor stays 15 August, and no 16 or 17 August figure is invented. Per the "WHO / national MoH over aggregators" rule the anchor stays on INSP, the national public health institute; entry 22 (Al Jazeera and AP, 10 August) separately reports WHO revising the outbreak's start to **February 2026** on genomic grounds, which lengthens the epidemic's history but changes no reported count.

### 2.5 Uganda provenance

`data/processed/uganda/numerical_data_uganda_numerical_values.csv`, row `2026-07-28`: `cumulative_confirmed_cases 20`, `cumulative_deaths 2`, `active_contacts_under_follow_up 0`, `contacts_completed_21_day_follow_up 821` of `contacts_listed_all_time 831`, `recoveries 18`, `imported_cases 15`, `local_cases 5`, `total_persons_tested 2482`, `travellers_screened 5465`. `numerical_data_uganda_metadata.json` gives `dashboard_as_of_date: 2026-07-28` with `dashboard_updated_relative: "Updated 21 days ago"` — the dashboard has not moved since the end-of-outbreak declaration, and the snapshot CSV still holds only two rows (2026-07-21 and 2026-07-28) that are byte-identical apart from the date. `numerical_data_uganda_cases.csv` shows the last new confirmed case on **2026-06-21** (19 → 20) and zero on all 37 subsequent days to 2026-07-28; **7.9 weeks** of zeros to the DRC anchor date. WHO's 21 cases / 3 deaths includes one probable case and death; on the confirmed basis the anchor is 20 / 2.

---

## 3. Horizons

Week-endings for this outbreak are **Sundays**, verified three ways from in-repo material: WHO's weekly external situation reports carry "data as of" 5, 12, 19 and 26 July and 2 August 2026, all Sundays seven days apart; INSP's notification-week epidemic curve runs on ISO weeks (week 31 ending Sunday 2 August); and the two WHO weekly totals in §2.3 aggregate to Sunday week-endings on my series to the unit. The next four week-endings on or after forecast_date 2026-08-18 are therefore:

| horizon | horizon_date | weekday | DRC days_from_anchor | DRC block length | Uganda days_from_anchor | Uganda block |
|---|---|---|---|---|---|---|
| +1 | 2026-08-23 | Sunday | 8 | **8 days** | 26 | 26 days |
| +2 | 2026-08-30 | Sunday | 15 | 7 days | 33 | 7 days |
| +3 | 2026-09-06 | Sunday | 22 | 7 days | 40 | 7 days |
| +4 | 2026-09-13 | Sunday | 29 | 7 days | 47 | 7 days |

**The `+1` `new` block is not a week.** The DRC anchor is a Saturday, so `+1` covers the 8 days 16–23 August and its `new` figures are 8-day increments; `+2`…`+4` are clean 7-day blocks. Uganda's anchor is 18 days older still, so its first block is 26 days. `+0` is the anchor date, and `cumulative = anchor + running sum of the block-new medians` holds exactly for both countries and both metrics (enforced in the model script and re-checked independently by the validator). Weekly-equivalent rates are given alongside the raw block figures in §5.6 and §8 so the trend is legible despite the unequal first block.

---

## 4. Reporting artefacts identified, and how each is handled

1. **The 22 July 2026 provincial-database harmonisation** (unchanged treatment). `context_summary.json`: INSP integrated the harmonised provincial databases of Ituri and North Kivu, *"raising cumulative confirmed cases from 2 536 to 2 905 and confirmed deaths from 1 033 to 1 269 in a single day"*, footnoting that the increases *"result mainly from the integration of the harmonised provincial databases and do not reflect only the notifications of the last 24 hours"*. INSP's 24-hour notifications that day were **97 cases and 62 deaths**; WHO independently quantified the batch component of the week as **272 cases and 174 deaths** — exactly 369 − 97 and 236 − 62. → The lump (272 / 174, death share 0.64) is removed from the trend fit; the anchor keeps the full reported 4,945 / 2,325 because the forecast target is the reported series. WHO's own 567/296 weekly figure for that week (§2.3) confirms the removal.
2. **Continuing retrospective harmonisation, one-sided upward — but no batch this week.** 8 August: cumulative deaths advanced 44 against 29 notified. 12 August: INSP *"notes that the cumulative figures of Haut-Uélé have been harmonised with the provincial management team"* (the province lands at 119 cases / 55 deaths) and carries **84 confirmed deaths that occurred in Ituri treatment centres as still 'to be allocated' by health zone**; by 15 August that unallocated block has grown to **130**. 15 August: the footnoted Makiso-Kisangani case. INSP's standing caution that *"the fluctuations of an epidemic curve … must be interpreted with caution because of notification delays and the progressive consolidation of the data"* persists. → Modelled as a recurring **stochastic lump**: P = 0.18 per week, size lognormal (median 100 cases, log-sd 0.85 ⇒ 5–95% ≈ 25–405), death share U(0.45, 0.75), with a small chance of a double lump; plus a **death-only** harmonisation, P = 0.20 per week, lognormal median 13. Strictly one-sided upward. Probability and median are a touch below last week's because this week shows the routine attachments but no batch integration.
3. **Missing reporting days.** After the four repairs the only remaining gaps in the cases/deaths series are 2026-06-12, 06-26, 06-28, 07-16, 07-28 and 07-29. Multi-day gaps are spread evenly across the days they cover in the daily fit; the one Sunday inside a gap (28 June) is linearly interpolated. **The last 21 days are now gap-free**, which is why the block and rolling-window arithmetic below can be read literally.
4. **Laboratory throughput scaled up ~20–25% inside the anchor week — this is the single biggest interpretive question this week.** From `npi_summary.json` (national laboratory record) and `context_summary.json`: nationally **360** samples analysed on 6 August (67 positive), **326** on 7 August (89, 27.3%), **400** on 8 August (85, 21.3%), **405** on 9 August (87, 21.5%), **376** on 10 August (78, 20.7% — Ituri's 63 positives *including 10 re-samples*), **516** on 11 August (118 confirmed, 22.9% — Ituri's 119 positives including 21 re-samples). Ituri alone: **249** on 12 August (80 positive, 67 new + 13 re-samples), **284** on 13 August (57 positive, 41 new + 16 re-samples), **336** on 14 August (93 positive, 85 new + 8 re-samples), **288 + 79** on 15 August (89 positive, 30.9%). Against the prior week's Ituri mean of ~250 samples/day at ~25.7% positivity, this week's Ituri mean is ~309/day at ~27.7% — **volume +24%, positivity +2.0 percentage points**. `flexible_summary.json` entry 71 (Preprints.org, 3 Aug 2026, `https://doi.org/10.20944/preprints202608.0100.v1`) sets thresholds of a 5-percentage-point positivity change and a 20% volume change before positivity may be read as transmission: the volume change clears its threshold while the positivity change does not, so **the case rise cannot be attributed to transmission on the case stream alone**. §5.4 gives the corroboration that settles it.
5. **Alert volume and the surveillance funnel are rising, not just the laboratory.** `context_summary.json` / `npi_summary.json`: alerts recorded nationally **1,282** (8 Aug, 258 validated as suspected), **1,426** (9 Aug, 242), **1,531** (12 Aug, 328 = 23.6%), **1,699** (14 Aug, 403 = 26.0%, from only four reporting provinces), **1,730** (15 Aug, 380 = 24.1%) — against 1,141–1,641 in the prior week with 227–374 validated. Contacts *to be followed* rose **16,183 (9 Aug) → 16,862 (10) → 20,728 (11) → 21,926 (13) → 24,383 (15)**. Ituri admissions to transit/treatment centres: 82 (9 Aug), 78 (10), 52 (11), 83 (12), **108** (13), 88 (14), **116** (15). Ituri occupancy 501 → 508 → 417 → 375 → 438 → 528 → 545 → **548** patients, with suspected-case beds at 63.2% on 15 August. Every stage of the funnel widened.
6. **Right-truncation and active suppression: the responder-pay dispute escalated into treatment-centre closures.** `effectiveness_summary.json` entry 28 (new this week, direction `not_working`): Radio Okapi (14 August) reports staff at the **Kasenyi** ETC suspending activities from **12 August** and at **Nizi** from **13 August** over months of unpaid bonuses; AP via ABC News (15 August) reports the **Nizi centre closed temporarily after workers went more than three months without pay**. `context_summary.json` adds that the Kasenyi ETC **did not report at all on 12 August because of a strike**, that a **decontamination workers' strike** limited the opening of infection-prevention rings on 13, 14 and 15 August (**23 of 115 rings opened on 14 August; 21 of 171 on 15 August**), that non-payment of point-of-entry/control providers in Ituri, North Kivu **and** Haut-Uélé **caused a strike that deprived six Haut-Uélé control points of reporting on 15 August**, that police at the Katwa and Kitatumba ETCs remain unpaid (12–15 August), that a psychosocial-pillar strike was announced in North Kivu (10–11 August), and that the Red Cross was suspended in Wamba health zone on 11 August, paralysing decontamination and safe burials there (lifted 12 August). Bas-Uélé transmitted **no alert data at all** from the day it became affected, and Tshopo none on 14–15 August. → Modelled as a **suppression** event: P = 0.22 per week, multiplier U(0.62, 0.90) on that block's notifications, 55% of the suppressed count recovered in the following block. Deliberately milder than a from-scratch estimate because the strikes are already inside the observed 651/week baseline. Note the sign is genuinely two-sided: strikes that stop *decontamination and ring IPC* raise transmission with a two-to-three-week lag that lands inside this horizon, while strikes that stop *reporting and ETC intake* depress the count transiently.
7. **Day-of-week effects, and the anchor day — decisive for the growth read this week.** Over the last 35 days the organic notified-case multipliers are Sun 0.813, Mon 0.856, Tue 1.077, Wed 1.041, Thu 0.892, Fri 1.140, **Sat 1.180**. The anchor is a **Saturday**, the *highest* multiplier of the week, and the day before it is a Friday, the second-highest. An unadjusted log-linear fit ending on the anchor is therefore strongly flattered: the raw 7-, 10- and 14-day fits give +0.230, +0.239 and +0.201 per week, but the same fits on day-of-week-deflated counts give **−0.153, +0.123 and +0.110**. §5.3 uses the adjusted fits. The 7-day *block* totals are day-of-week-complete and so need no adjustment, which is why they carry the most weight.
8. **Persistent internal inconsistencies** (widen the intervals, not correctable). `context_summary.json` for 12–15 August alone: the 12 August report states alerts were recorded in the six reporting provinces while its alert table lists five (Bas-Uélé absent); 84 then 130 Ituri treatment-centre deaths carried as "to be allocated"; Haut-Uélé's contact follow-up given as 57.9% (9 Aug), 69.7% (12–13), 61.6% (14), 61.8% (15) with the province transmitting no consolidated data on 15 August because four health zones did not report; national contact follow-up oscillating 86.7% → 82.7% → 82.4% → 84.2% → 82.6% → 83.2% → 85.3% on a denominator that itself moved 16,183 → 24,383 (the 14 August denominator of 16,802 is plainly incomplete); Africa CDC on 10 August cautioning that the published 82.7% *"reflects only the proportion of the 16 862 currently listed contacts being followed and not the completeness of contact identification, which it expects to be between 78 000 and 118 000 contacts for the 1 958 cases reported in the previous three weeks"* — a true tracing rate of **12–18% of expected**. (That 1,958 is itself a check on my series: my reconciled 21-day total to 10 August is 4,449 − 2,473 = 1,976, within 1%.)

---

## 5. DRC — the growth read, with arithmetic

All figures below come from `2026-08-18_numbers-forecast-full_fit.py` on the reconciled series, with the 22 July lump removed and gaps spread ("organic").

### 5.1 Sunday week-ending series

| Week ending | Cum. cases | Cum. deaths | Reported new C | Organic new C | ratio | Organic new D | ratio | D/C | Cum. CFR |
|---|---|---|---|---|---|---|---|---|---|
| 2026-06-21 | 1,048 | 267 | — | 240 | — | 75 | — | 0.31 | 25.5% |
| 2026-06-28\* | 1,303.5 | 379.5 | 255.5 | 255.5 | 1.065 | 112.5 | 1.500 | 0.44 | 29.1% |
| 2026-07-05 | 1,624 | 521 | 320.5 | 320.5 | 1.254 | 141.5 | 1.258 | 0.44 | 32.1% |
| 2026-07-12 | 1,963 | 719 | 339 | 339 | 1.058 | 198 | 1.399 | 0.58 | 36.6% |
| 2026-07-19 | 2,423 | 967 | 460 | 460 | 1.357 | 248 | 1.253 | 0.54 | 39.9% |
| 2026-07-26 | 3,262 | 1,437 | **839** | **567** | 1.233 | **296** | 1.194 | 0.52 | 44.1% |
| 2026-08-02 | 3,802 | 1,707 | 540 | 540 | 0.952 | 270 | 0.912 | 0.50 | 44.9% |
| **2026-08-09** | **4,381** | **2,011** | **579** | **579** | **1.072** | **304** | **1.126** | 0.53 | 45.9% |
| 2026-08-16 (partial) | — | — | 564 in 6 of 7 days | — | — | 314 | — | — | — |

\*interpolated (1,274 on 27 Jun / 1,333 on 29 Jun; deaths 360 / 399). The 2026-08-16 line is **right-truncated** (only 10–15 August observed) and is *not* used as a week; the anchor-aligned blocks in §5.2 are used instead.

`sd(log weekly case ratio) = 0.124`; `sd(log weekly death ratio) = 0.161`. Last four case log-ratios: +0.305, +0.209, −0.049, +0.070.

### 5.2 Anchor-aligned non-overlapping 7-day blocks (the decisive table)

| Block | Organic cases | Organic deaths | case ratio | death ratio | κ = D/C |
|---|---|---|---|---|---|
| 05–11 Jul | 365 | 196 | — | — | 0.537 |
| 12–18 Jul | 418 | 228 | 1.145 | 1.163 | 0.545 |
| 19–25 Jul | 584 | 301 | 1.397 | 1.320 | 0.515 |
| 26 Jul–01 Aug | 548 | 252 | 0.938 | 0.837 | 0.460 |
| 02–08 Aug | 546 | 303 | 0.996 | 1.202 | 0.555 |
| **09–15 Aug (to anchor)** | **651** | **365** | **1.192** | **1.205** | **0.561** |

7-day rolling organic totals, windows ending 26 Jul → 15 Aug: 567, 615, 634, 618, 632, 599, 548, 540, **514**, 531, 530, 515, 535, 546, 579, 575, 593, 612, 607, 634, **651** for cases; 296, 314, 313, 285, 278, 267, 252, 270, 264, 281, 296, 300, 295, 303, 304, 310, 327, 334, 327, 356, **365** for deaths.

**Read.** The rolling case total bottomed at **514 on 3 August** and has risen to **651 on 15 August** — **×1.264 in twelve days, ×1.19 per week** — with only two single-window dips (575 on 10 Aug, 607 on 13 Aug). Deaths bottomed at **252 on 1 August** and reached **365** on the anchor day, ×1.45 in fourteen days. Both last blocks are the outbreak's highest. The plateau that the prior run read (eleven windows between 514 and 548) ended on 8 August. **This is a re-acceleration, not a plateau and not a turn.**

### 5.3 Log-linear fits of the daily organic notification rate — raw and day-of-week-adjusted

| Window to anchor | cases r/week (raw) | cases r/week (**DOW-adj**) | ×/week (adj) | fitted level (C/wk, adj) | deaths r/week (raw) | fitted level (D/wk, raw) |
|---|---|---|---|---|---|---|
| 7 d | +0.230 | **−0.153** | 0.859 | 612 | −0.050 | 365 |
| 10 d | +0.239 | **+0.123** | 1.131 | 668 | +0.286 | 407 |
| **14 d** | +0.201 | **+0.110** | **1.116** | **665** | +0.102 | 375 |
| 21 d | +0.099 | **+0.041** | 1.041 | 628 | +0.150 | 384 |
| 28 d | +0.047 | **+0.022** | 1.023 | 619 | +0.073 | 359 |

The **anchor is a Saturday** (multiplier 1.180) and the day before it a Friday (1.140), so the raw fits are inflated by roughly 9–12 percentage points of weekly growth; the day-of-week-adjusted column is the one used. The adjusted 7-day fit (−0.153) rests on seven points, three of which are the low Sunday/Monday/Thursday days, and is not credible as a rate — it is retained only as a lower-tail scenario. The **adjusted 10- and 14-day fits agree at +0.11 to +0.12 per week on levels of 665–668**; the 21- and 28-day windows are diluted by the early-August trough and give +0.02 to +0.04 on levels of 619–628.

`flexible_summary.json` entry 37 (medRxiv, 30 July 2026, `https://doi.org/10.64898/2026.07.28.26359159`) concludes from 55 rolling forecast origins on this very outbreak that *"21 days, not 28, is the longest routine operational horizon supportable by the available mature history"* — which is why the bands widen sharply at +3 and +4 (22 and 29 days from anchor) rather than the point estimates being pushed further out.

### 5.4 Is the acceleration real, or a testing artefact? The death stream settles it

The case stream alone is ambiguous (§4.4): Ituri sample volume rose ~24% while positivity moved only ~2 percentage points, so a level shift in *detection* could account for most of the +19% in confirmed cases. The **death stream is the discriminator, because 62–67% of confirmed deaths are community deaths ascertained by post-mortem swab, and post-mortem swab volume did not scale**:

| | Ituri post-mortem swabs/day | Ituri death alerts/day | Confirmed deaths, 7-day block |
|---|---|---|---|
| 1–7 Aug | 34, 60, 55, 63, 53, 44 → mean **51.5** | 71, 99, 78, 83, 69, 74 → mean **79** | **303** (02–08 Aug) |
| 8–14 Aug | 50, 77, 52, 42, 50, 40, 69 → mean **54.3** | 82, 85, 92, 64, 88, 77, 95 → mean **83.3** | **365** (09–15 Aug) |

Swab volume rose **5.4%** and death alerts **5.4%**, while confirmed deaths rose **20.5%**. A 20% rise in confirmed deaths on a flat post-mortem sampling denominator cannot be a detection artefact; it is a rise in fatal-case incidence. Because κ (deaths per notified case) is stable at 0.555–0.561 across the same two blocks, the case rise of 19.2% is corroborated by an independent stream. Add the funnel evidence of §4.5 (alerts +15–20%, validated suspected +35%, contacts listed +45%, Ituri admissions 52 → 116) and the geographic evidence (a sixth province; 53 → 55 health zones; 38 zones with a case in the last week), and the acceleration is judged **real, with part of the week's *level* shift attributable to the laboratory scale-up**. That split is exactly what justifies raising the level (to 660) while keeping the growth rate modest (+0.08) rather than extrapolating the +19% block ratio.

`flexible_summary.json` entry 11 (medRxiv, 17 July 2026, `https://doi.org/10.64898/2026.07.16.26358218`) argued the reverse case — that a flat count with a rising death-to-case ratio indicates a "detection ceiling" — and was rejected as a central read last week. It is not needed now: both streams moved together.

### 5.5 Generalized-growth cross-check: growth is sub-exponential, which justifies damping

Regressing log(daily organic new cases) on log(cumulative) — the generalized-growth model `dC/dt = r·C^p` of Viboud, Simonsen & Chowell (*Epidemics* 15:27–37, 2016, `https://doi.org/10.1016/j.epidem.2016.01.002`; citation and abstract verified 2026-08-18 at `https://pmc.ncbi.nlm.nih.gov/articles/PMC4903879/` and `https://arxiv.org/abs/1512.01389`) — gives, over windows ending at the anchor:

| window | 21 d | 28 d | 42 d | 60 d | 90 d |
|---|---|---|---|---|---|
| p | 0.60 | 0.33 | 0.63 | 0.72 | 0.52 |

Every window is **sub-exponential** (p < 1), and the values sit squarely on the West African Ebola district-level benchmark (**mean p = 0.59, range 0.14–0.97** across the largest district outbreaks; p = 0.14 for Bomi, Liberia, near-exponential elsewhere). Sub-exponential growth means the *growth rate of incidence* decays as the cumulative grows — which is precisely what a damping constant φ < 1 encodes, and it is the data's own reason to damp rather than an imposed prior.

The GGM also gives an independent central path. With p = 0.6 and the anchor incidence I₀ = 651/7 = 93/day, r = 93 / 4,945^0.6 = 0.5649, and `C(t) = (C₀^0.4 + 0.4·r·t)^2.5` yields cumulative **5,723 / 6,460 / 7,252 / 8,099** at +1…+4. The implied instantaneous growth rate at the anchor is `p·I/C = 0.6 × 93 / 4,945 = +0.079 per week` — landing between the adjusted 14-day fit (+0.110) and the adjusted 21-day fit (+0.041). This is the single most useful number in the analysis, and it is what the central r is set to.

### 5.6 Central projection

Damped log-linear (branching-process-style) weekly growth of the organic notification rate: λ_{w+1} = λ_w·e^{r_w·Δ}, r_{w+1} = φ^Δ·r_w, so the growth rate decays geometrically toward zero. Monte-Carlo structure and percentile prediction intervals follow **Worden L, Wannier R, Hoff NA, et al., *PLoS Negl Trop Dis* 13(8):e0007512, 2019** (`https://doi.org/10.1371/journal.pntd.0007512`; verified 2026-08-18), whose real-time DRC ensemble combined a stochastic branching process (dispersion k = 0.3/0.5/0.7; serial interval gamma, mean 14.5 d, SD 5 d) with a negative-binomial autoregression, Theil-Sen regression and Gott's rule, and reported **percentile prediction intervals at 1-, 2-, 4- and 8-week horizons**, noting that models scored better at shorter horizons. *(The prior run attributed this paper to "Kelly et al."; the correct first author is Worden — corrected here.)*

Parameters:

- **λ₀ = 660 organic cases/week** at the anchor, lognormal log-sd 0.13, truncated [280, 1500]. This sits just above the last observed block (651) and inside the day-of-week-adjusted fitted levels 665–668 (10 d, 14 d), with 619–628 (21 d, 28 d) in the lower half of the distribution and the raw fits (730–738) in the upper half. Set only marginally above the block because part of the week's jump is the laboratory level shift, which will not repeat.
- **r₁ = +0.08/week** (×1.083), Normal sd 0.16, truncated [−0.42, +0.48]. Centred on the GGM-implied +0.079. The band covers flat (−0.50 sd), the adjusted 14-day fit (+0.110, +0.19 sd), the adjusted 28-day fit (+0.022, −0.36 sd), the raw 14-day fit (+0.201, +0.76 sd), the adjusted 7-day fit (−0.153, −1.46 sd) and a decisive turn at −0.30 (−2.4 sd).
- **φ = 0.86/week**, Normal sd 0.15, truncated [0.50, 1.10] — growth persists a few weeks then damps, consistent with p ≈ 0.6; φ > 1 (accelerating) is admitted in the tail.
- Process noise log-sd **0.145** per block-week, a little above the empirical 0.124 because the regime moved from plateau to growth inside the last fortnight and the two preceding runs both under-shot.
- Plus the lump (§4.2) and suppression (§4.6) processes.
- **No turning point is imposed.** The median path is gently rising: weekly-equivalent new cases **703 → 778 → 814 → 853**, i.e. +31% over four weeks from the 651/week observed at the anchor, while the modelled growth *rate* decays from **+8.0%/week at the anchor to +6.9%, +5.9% and +5.1%** across the four blocks (r₁·φ^w). The realised week-on-week ratios of the median weekly-equivalent path are +10.0%, +4.6% and +4.8%; the first is inflated because the 8-day `+1` block averages the rate over a window centred only 4 days after the anchor.

**Median reported new cases:** **803** (8-day block +1), then **778, 814, 853** (7-day blocks). **Median reported cumulative cases:** 5,748 → 6,526 → 7,340 → **8,193** (1.66× the anchor by 13 September).

### 5.7 Deaths and the CFR

Deaths lag cases, but only a little in this outbreak, because most fatal cases are ascertained at or after death. `context_summary.json` records **33 of the 53 confirmed deaths (62.3%) on 15 August as community deaths**, 30 in Ituri and three in North Kivu, against 20 inside treatment centres; on 12 August 28 of 53 (52.8%); on 13 August 14 of 30 (46.7%); on 14 August 38 of 58 (65.5%). The laboratory record makes the point even more directly: of Ituri's new confirmations, **30 of 89 were already deceased on 15 August**, 31 of 85 on 14 August, 5 of 41 on 13 August, 9 of 67 on 12 August — those cases enter the case and death cumulatives in the same report. New deaths in block *w* are therefore modelled as κ·(**0.65**·cases_w + **0.35**·cases_{w−1}) plus the death share of any lump. The underlying clinical parameter is a median onset-to-death of **8 days (IQR 7–11)** in laboratory-confirmed EVD (Bah et al., *NEJM* 2014), sub-generation-time against a **mean serial interval of 15.3 ± 9.3 days** (WHO Ebola Response Team, *NEJM* 2014, re-verified 2026-08-18), which is what makes a mostly-contemporaneous mapping legitimate at weekly resolution.

Marginal (organic) deaths per notified case:

| Trailing window | 7 d | 14 d | 21 d | 28 d | 35 d | lagged (deaths last 14 d ÷ cases prior 14 d) |
|---|---|---|---|---|---|---|
| κ | 0.561 | 0.558 | 0.527 | 0.524 | 0.527 | 0.590 |

The 21–35-day figures are dragged down by the single low block of 26 July–1 August (κ = 0.460); the two most recent blocks give 0.555 and 0.561. The lagged figure is inflated because cases grew 1,132 → 1,197 across the two windows. **κ ~ lognormal(median 0.545, log-sd 0.10), truncated [0.38, 0.72]** — between the 14-day (0.558) and the 21–28-day (0.524–0.527) estimates, leaning recent.

**Why κ ≈ 0.545 sits at the top of the historical BDBV band, and why the upper truncation is 0.72.** Three independent historical anchors, all verified:
- **25–51%**: PRISMA-ScR scoping review of the 2007–2026 BDBV evidence base (Boatemaa, Osei & Forkuo, *BMC Infect Dis*, 9 July 2026, `https://doi.org/10.1186/s12879-026-13977-1`), corroborated by US CDC's MMWR risk assessment (11 June 2026) at **25–50%** for the 2007 and 2012 outbreaks.
- **40%**: 2007 Uganda outbreak — **17 deaths among 43 acute-specimen-confirmed cases** (MacNeil A, Farnon EC, Wamala JF, et al., *Emerg Infect Dis* 16(12):1969–1972, 2010, `https://doi.org/10.3201/eid1612.100627`, verified 2026-08-18).
- **54.8% overall / 50.0% among hospitalised confirmed cases**: 2012 Isiro, DRC BDBV outbreak — 36 confirmed, 21 probable and 5 suspect cases with 34 fatalities (Kratz T, Roddy P, Tshomba Oloma A, et al., *PLoS ONE* 10(6):e0129333, 2015, `https://doi.org/10.1371/journal.pone.0129333`, verified 2026-08-18). **This is the source that licenses an upper tail above 51%** — a Congolese BDBV outbreak has previously run at 54.8%.

The current 47.0% sits at the top of the 25–51% range because ascertainment is death-weighted and because North Kivu's provincial confirmed-case fatality has run at 67.0–67.9% against Ituri's ~42–43%. `flexible_summary.json` entry 38 (medRxiv, `https://doi.org/10.64898/2026.07.28.26359162`) is the reason no clinical interpretation is placed on these ratios: health-zone fatality ratios in this outbreak *"index surveillance heterogeneity, ascertainment and administrative reporting rather than biological severity or care quality"*.

**Median reported new deaths:** **436** (8-day block +1), then **416, 444, 466**. **Median reported cumulative deaths:** 2,761 → 3,177 → 3,621 → **4,087**.

**Implied CFR, path-consistent** (joint percentiles over simulated paths, not band corners):

| horizon | 5% | 25% | 50% | 75% | 95% |
|---|---|---|---|---|---|
| +1 (23 Aug) | 46.5% | 47.5% | 48.1% | 48.7% | 49.5% |
| +2 (30 Aug) | 46.3% | 47.8% | 48.7% | 49.6% | 51.0% |
| +3 (6 Sep) | 46.3% | 48.1% | 49.3% | 50.5% | 52.4% |
| +4 (13 Sep) | 46.2% | 48.4% | 49.8% | 51.3% | 53.5% |

The cumulative CFR rises from 47.0% to a median **49.8%** over four weeks, extending the observed path 39.9% → 44.1% → 44.9% → 45.9% → 47.0% (+4.2, +0.8, +1.0, +1.1 percentage points per week) with the automatic deceleration a growing denominator produces. The 90% band's ceiling (53.5%) stays below the 2012 Isiro overall figure of 54.8%; its floor (46.2%) is above the anchor, which is correct because the marginal ratio (0.545) exceeds the cumulative one (0.470). Median marginal deaths per case across the four blocks is 0.535–0.546, matching the fitted 0.524–0.561.

### 5.8 External sanity check against an independent model

`flexible_summary.json` entry 4 records US CDC's branching-process scenario projections (MMWR, 11 June 2026, `https://www.cdc.gov/mmwr/volumes/75/wr/mm7522e1.htm`): median R₀ **2.51 (IQI 2.27–2.82)**, four isolation scenarios, and by **22 August 2026** under 70% isolation "94% of simulations projecting <10,000 cases" and "90% of simulations projected <2,000 deaths". Reported deaths passed 2,000 on 9 August, so the DRC is running **worse than the 70%-isolation scenario**, consistent with the 50%-isolation scenario (17% of simulations ≥20,000 cases, 22% ≥4,000 deaths). My +1 (23 August) medians are 5,748 reported cases and 2,761 reported deaths; scaled by the WHO true-burden multiplier of **2–4×** recorded in `other_findings_summary.json` entry 1, 5,748 reported ↔ 11,500–23,000 true infections, inside the CDC 50%-isolation envelope. Entry 5 (Chamla et al., WHO, *Lancet Infect Dis*, 25 June 2026) gives a stochastic SEIRD central scenario of about **8,210 cases by September 2026** — my +4 median of 8,193 confirmed cases at 13 September is within 0.2% of it, which is coincidence rather than corroboration but is at least not a conflict. Nothing in the independent models argues for a steeper or shallower reported path than the one taken here.

### 5.9 Scenario coverage audit of the DRC cumulative-case band

Run by the model script; a calibration check, not additional forecasts. Scenarios are deliberately **undamped**, so they run harder than the median path in both directions.

| Scenario | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| Flat at the last observed 651/week | 5,689 **in 50%** | 6,340 **in 50%** | 6,991 **in 50%** | 7,642 **in 50%** |
| DOW-adj 14-day fit (665/wk, +0.110/wk) | 5,807 **in 50%** | 6,649 **in 50%** | 7,588 **in 50%** | 8,637 **in 50%** |
| DOW-adj 21-day fit (628/wk, +0.041/wk) | 5,697 **in 50%** | 6,383 **in 50%** | 7,097 **in 50%** | 7,841 **in 50%** |
| DOW-adj 28-day fit (619/wk, +0.022/wk) | 5,670 **in 50%** | 6,319 **in 50%** | 6,983 **in 50%** | 7,661 **in 50%** |
| GGM path (p = 0.60) | 5,723 **in 50%** | 6,460 **in 50%** | 7,252 **in 50%** | 8,099 **in 50%** |
| Raw (unadjusted) 14-day fit (730/wk, +0.201/wk) | 5,995 in 90% | 7,118 in 90% | 8,491 in 90% | 10,169 in 90% |
| Raw (unadjusted) 7-day fit (733/wk, +0.230/wk) | 6,035 in 90% | 7,234 in 90% | 8,745 in 90% | 10,645 in 90% |
| Moderate turn (651/wk, −0.15/wk sustained) | 5,572 in 90% | 6,044 in 90% | 6,450 in 90% | 6,800 in 90% |
| DOW-adj 7-day fit (612/wk, −0.153/wk) | 5,532 in 90% | 5,973 in 90% | 6,352 in 90% | 6,676 **outside** (by 0.8%) |
| Decisive turn (651/wk, −0.30/wk sustained) | 5,473 in 90% | 5,815 **outside** | 6,069 **outside** | 6,257 **outside** |

Deliberate: the flat scenario, all three credible day-of-week-adjusted fits and the independent GGM path sit inside the **50%** band at every horizon; the day-of-week-*un*adjusted fits and a sustained moderate turn sit inside the **90%** band throughout. Only a sustained undamped −30%/week decline — a magnitude this outbreak has never shown for even one week — falls outside beyond +1, and the noisiest single estimator (a 7-point fit on the lowest level) falls 0.8% below the +4 lower bound.

---

## 6. What moved the trend and the interval width (qualitative evidence)

**Pushing the reported curve up, and widening the upper tail:**
- **Geographic extension resumed and crossed a provincial boundary.** **Bas-Uélé became the sixth affected province on 12 August** (first case, Buta health zone), and Tshopo health zone was added on 13 August, taking the country to **55 of 151 health zones**. **38 health zones have a confirmed case dated 9 August or later.** Ituri's own extent is 28 of 36 zones, "the widest expansion" in INSP's own words (14 August).
- **Infection prevention has effectively stopped in the epicentre.** Because of the decontamination workers' strike, insecurity, refusals and unfindable addresses, Ituri opened **23 of 115 IPC rings on 14 August (20%) and 21 of 171 on 15 August (12%)**, with 54 rings carried over and 117 confirmed cases "retained by the pillar". Decontamination reached 59 of 73 sites on 13 August and 64 of 77 on 15 August with 13–14 gaps beyond 48 hours. A ring that is not opened is a transmission chain that is not interrupted; the effect lands two to three weeks out, i.e. inside this horizon. This is the single largest reason the central path grows rather than flattens.
- **Contact identification, not just follow-up, is the binding failure.** Africa CDC (10 August): the published 82.7% is the share of the **16,862 listed** contacts being followed, against an expectation of **78,000–118,000** contacts for the 1,958 cases of the previous three weeks — a true tracing rate of **12–18%**, at about **eight contacts per case** against a 40–60 target. AP copy of 15 August again gives **60–70% of new cases arising outside monitored contacts** (the Irish Times, 4 August, gives over 80%).
- **Deaths are at their outbreak maximum on a flat post-mortem sampling denominator** (§5.4), so a large fraction of transmission remains invisible until it kills.
- **Community control of bodies is being lost.** North Kivu: a positive body removed by the community at the Misebere family cemetery (10 and 11 August); two safe burials failed at Kitovo and Butuhe (11 August); a body-bag refusal at Kazebere (14 August); two failures at Beni and Kalunguta (15 August). Ituri: resistance at Rwampara, Nia-Nia and Tchomia and refusals at Komanda, Mambasa, Aru and Mandima (13 August); repeated resistance at Mungamba and a burial blocked for security reasons at the Epulu/Zunguluka point of control (15 August). Haut-Uélé: a body taken away by the community at Tuluba and left un-swabbed (15 August). Every un-swabbed body is a confirmed death that never enters the series, and a transmission event that continues.
- **Newly affected provinces are structurally unable to report or protect.** Bas-Uélé's alert indicators are carried as "not available" from the day it was affected (13, 14 August). Tshopo has no standard treatment centre beyond the 12 beds of the Kisangani hospital centre, IPC scorecards of **11.6–12.9%** at three facilities on 15 August, chlorine at 349 kg against a 1,800 kg requirement, head covers and surgical masks at zero, and uncovered mobility needs of 178 motorcycles and 7 vehicles. Haut-Uélé has no standard treatment centre in any of its six affected zones, IPC scores of 29–68% with proven exposure risk in six structures, a fuel-stock alert, and hygiene kits unavailable province-wide.
- **Security is deteriorating.** Growing insecurity at Baego (Bafwasende, Tshopo, 15 August); a health centre in Butsili (North Kivu) secured against an arson threat on 9 August; police guarding the Katwa and Kitatumba ETCs unpaid 12–15 August; no permanent vehicle for the security and burial teams in North Kivu and Haut-Uélé; armed-group presence limiting access. `effectiveness_summary.json` entry 5 records WHO restating insecurity, displacement and cross-border movement as live constraints requiring "a substantial scale-up across all response activities".
- **Retrospective harmonisation remains one-sided upward** (§4.2), against a large reservoir: WHO's **2–4×** true-burden estimate, and ECDC (WCDTR week 33, 14 August) stating that *"given gaps in epidemiological information and limited follow-up of contacts, it is likely the outbreak is larger than currently reported in terms of cases and affected areas"*.

**Pushing it down, and widening the lower tail:**
- **The pay dispute closed two treatment centres.** Kasenyi suspended activities from 12 August and did not report that day; Nizi closed temporarily from 13 August after more than three months of unpaid work; the point-of-entry providers' strike deprived six Haut-Uélé control points of reporting on 15 August. Ituri carries ~85% of cases, so an Ituri reporting interruption moves the national count directly. This is the main lower-tail driver and the reason the suppression probability was raised from 0.20 to 0.22.
- **Capacity is genuinely arriving, and it can cut both ways.** Ituri's installed capacity rose **840 → 845 → 973 → 985 → 991 beds** across 9–14 August, with the **80-bed Kasenyi ETC inaugurated on 9 August** and a **new Mongbwalu ETC on 14 August**; occupancy is only 55.3% overall and 47.5% on the confirmed-case side at the anchor. Tshopo has isolation works at Kabondo and Madula and a standard Simisimi ETC under construction. Note the sign ambiguity: more capacity *raises* reported counts by improving detection before it lowers them by interrupting transmission — which is part of why the level was raised.
- **A mass antimalarial campaign began on 14 August** in Bunia, Rwampara, Nyankunde and Mongbwalu, targeting more than a million people, explicitly to strip fever cases out of the Ebola suspect funnel. If it works, it *reduces* the suspect denominator and could reduce confirmations at constant transmission; `effectiveness_summary.json` entry 30 rates it `too_early` with no coverage data, so it is not in the central path but it deepens the lower tail.
- **Contact follow-up came back above threshold** on 15 August (85.3%, 20,791 of 24,383), with Ituri at 89.8% and Tshopo at 100% — though on a denominator that is 12–18% of the expected one.
- **Money arrived.** US$450 million mobilised by early August, US$242 million announced by the US on 5 August, up to US$50 million from Gavi, and **US$30.5 million in UN emergency funding announced on 14 August** with 20 further staff deployed; Africa CDC and WHO are standing up a unified financial tracking system at the DRC government's request, under a presidential six-point framework. Against that, only **13% of pledged funds** had been released as at 3 August.
- **A decision point falls exactly on the forecast date.** WHO DON615 (14 August) confirms the **second IHR Emergency Committee meeting for 18 August 2026** with an updated Rapid Risk Assessment. Any change to the PHEIC or to temporary recommendations could change reporting cadence or response intensity inside the horizon; it is unmodellable and is one reason the +2…+4 bands are wide.

**No pharmaceutical turning point is available inside the horizon.** There is no licensed vaccine or therapeutic for Bundibugyo virus. `pharma_summary.json` records Phase 1 evaluation of BDBV vaccine candidates under way in the UK and Canada with African studies only "expected"; PARTNERS and EBO-PEP remain research-scale. `effectiveness_summary.json` entry 17 records that WHO experts recommended on 7 August that **Ervebo go straight to a Phase 3 trial** in this outbreak, and `flexible_summary.json` entry 97 records the presidential framework's "protocol-governed expanded Ervebo use in priority areas" — but a Phase 3 trial launched now cannot bend a national reported curve within four weeks, and no efficacy data against BDBV exist. No treatment- or vaccine-driven decline is built into the central path.

**Mobility data** (`data/raw/bdbv2026_mobility_data`) is used for structure only, not temporal signal: `manifest.json` `checked_at` is still **2026-07-27T00:18:32Z**, unchanged for three consecutive runs, and every layer is static or stale — OSRM matrices `period: 2026-03`, IOM DTM weekly matrices ending **2025-12-22**, Flowminder relocation matrices 2026-03 → 2026-04, short-trip annexes April–May snapshots. Its one direct quantitative use here is the Uganda re-importation hazard (§7).

---

## 7. Uganda

The chain is closed, the declaration has been made, and the surveillance tail is clean: last confirmed case **2026-06-21** (**7.9 weeks** of zeros to the DRC anchor date), **0 active contacts**, **821 of 831** contacts through 21-day follow-up, 18 recoveries, outbreak declared over **28 July 2026**, and Africa CDC briefs through No. 83 (8 August) carrying Uganda purely as a historical continental total excluded from DRC operational indicators. The **median is therefore 0 new confirmed cases and 0 new confirmed deaths at every horizon**, and cumulative medians stay at **20 / 2**.

The upside is a fresh importation from an accelerating DRC epidemic across a permeable border. Quantified from the repo: `data/raw/bdbv2026_mobility_data/data/cross-border-movements/processed/cross_border__poe_passengers__static.csv` gives seven Uganda–DRC points of entry carrying **30,500 passenger-crossings into Uganda per week** (Kamango/Busunga 9,158; Mutwanga/Mpondwe 7,326; Mahagi/Goli 4,150; Aru/Vurra 3,964; Ariwara/Odramacaku 3,137; Boga/Ntoroko 1,846; Binza/Busanza 919; static means, source report 18 May 2026). On the DRC side the border picture is mixed: **Aru's last confirmed case is 2026-08-09** and the zone is `active`; **Mahagi's is 2026-07-27** (`active`); **Ariwara's is 2026-07-20** and the zone is now `silent`. Against that, Uganda's own screening totalled 5,465 travellers and 2,482 persons tested, Africa CDC contrasts Uganda's >40 contacts listed per patient with DRC's ~8–10, and WHO's monitoring window runs to 8 September.

Model: **P(≥1 newly confirmed case) = 0.07 per week**, raised from 0.06 last run *only* in proportion to the DRC weekly incidence that drives importation pressure (546 → 651 organic cases/week, ×1.19; 0.06 × 1.19 ≈ 0.07). Conditional cluster size geometric (continuation 0.55, mean 2.2); deaths per confirmed case 0.35 in a fresh cluster (Uganda's realised confirmed CFR was 2/20 = 10% under full institutional quarantine, so 0.35 is a pessimistic-but-plausible fresh-cluster value rather than the historical BDBV 25–51%).

Simulated cumulative probabilities: **P(≥1 new confirmed case) = 23.6%, 29.0%, 34.0%, 38.5%** at +1…+4; **P(≥1 new death) = 12.8%, 16.2%, 19.4%, 22.4%**. The +1 figures are higher than they look per-week only because Uganda's first block is **26 days** long (its anchor is 18 days older than the DRC's).

**Upper bounds and the one enforced bound.** For +1 (26 days) the raw simulated 95th percentile of new cases is genuinely **3**: P(≥1) = 0.236, so P(≥2) = 0.236 × 0.55 = 13.0%, P(≥3) = 0.236 × 0.55² = 7.1% > 5%, P(≥4) = 3.9% < 5%. For the 7-day blocks +2…+4 the raw 95th percentile is 1, since P(≥2 in one week) = 0.07 × 0.55 = 3.9%. That would make the band *narrow* with the horizon, which is an artefact of the unequal first block rather than information, so a documented monotonicity constraint carries the +1 width forward: **Uganda new-case hi90 is displayed as 3 at all four horizons**, which over-covers the 7-day blocks rather than misleadingly tightening them. New-death hi90 is 1 at every horizon (the raw simulated 95th percentile at +1, floored at median + 1 thereafter so a real hazard is not shown as zero upside). Cumulative case upper bounds are hazard-derived and widen (23, 24, 24, 25); cumulative death upper bounds are 3, 4, 4, 4.

**Where the data are too thin for a defensible forecast.** There is **no post-declaration Ugandan surveillance series in the repo** — no ongoing testing volumes, no border-screening time series, no alert counts, and a dashboard that has not moved in 21 days. The re-importation hazard is therefore a judgement anchored on crossing volumes, on continuing confirmed cases in the DRC border zones, and on the single observed importation chain in ~11 weeks of a then-smaller DRC epidemic — **not an estimate from Ugandan data**. Treat the Uganda upper bounds as order-of-magnitude. `other_findings_summary.json` entry 10 also records an unresolved dispute over the basis of the 28 July declaration (Xinhua: early declaration justified because transmission was interrupted; Al Jazeera: the 42-day period completed from a 16 June discharge), so the formal clock cannot be pinned from the repo either — though WHO DON615 independently dates the 42-day monitoring window from 28 July, ending 8 September.

---

## 8. Results

`forecasts/numbers/2026-08-18_full.csv` — 32 rows, 16 per country. Median **[50% interval]** (90% interval).

**DRC — anchor 2026-08-15: 4,945 cases / 2,325 deaths.** Note `+1` is an **8-day** block (16–23 Aug); `+2`…`+4` are 7-day blocks.

| metric | type | +1 (23 Aug) | +2 (30 Aug) | +3 (6 Sep) | +4 (13 Sep) |
|---|---|---|---|---|---|
| cases | new | **803** [651–981] (476–1,303) | **778** [596–1,007] (403–1,447) | **814** [589–1,124] (365–1,778) | **853** [584–1,244] (333–2,183) |
| cases | cumulative | **5,748** [5,596–5,926] (5,421–6,248) | **6,526** [6,246–6,899] (5,914–7,553) | **7,340** [6,879–7,998] (6,346–9,210) | **8,193** [7,501–9,224] (6,731–11,288) |
| deaths | new | **436** [373–511] (302–652) | **416** [330–525] (237–731) | **444** [331–596] (217–908) | **466** [329–661] (197–1,115) |
| deaths | cumulative | **2,761** [2,698–2,836] (2,627–2,977) | **3,177** [3,045–3,353] (2,889–3,661) | **3,621** [3,394–3,939] (3,133–4,517) | **4,087** [3,739–4,593] (3,354–5,588) |

Weekly-equivalent new-case medians: **703, 778, 814, 853** per week, against 651 observed at the anchor — a +31% rise over four weeks, with the modelled growth rate itself decaying from +8.0%/week to +5.1%/week. Weekly-equivalent new-death medians: 382, 416, 444, 466 per week, against 365 observed.

**Uganda — anchor 2026-07-28: 20 cases / 2 deaths.** Note `+1` is a **26-day** block.

| metric | type | +1 | +2 | +3 | +4 |
|---|---|---|---|---|---|
| cases | new | 0 [0–0] (0–3) | 0 [0–0] (0–3) | 0 [0–0] (0–3) | 0 [0–0] (0–3) |
| cases | cumulative | 20 [20–20] (20–23) | 20 [20–21] (20–24) | 20 [20–21] (20–24) | 20 [20–21] (20–25) |
| deaths | new | 0 [0–0] (0–1) | 0 [0–0] (0–1) | 0 [0–0] (0–1) | 0 [0–0] (0–1) |
| deaths | cumulative | 2 [2–2] (2–3) | 2 [2–2] (2–4) | 2 [2–2] (2–4) | 2 [2–2] (2–4) |

---

## 9. How the prior verified, and what changed

The 2026-08-11 run (anchor 2026-08-07, 4,209 / 1,916) forecast for the 9-day block to **2026-08-16**: new cases **676** [538–845] (384–1,155), cumulative **4,885** [4,747–5,054] (4,593–5,364); new deaths **357** [303–425] (244–565), cumulative **2,273** [2,219–2,341] (2,160–2,481).

Eight of those nine days are now observed. The realised increment 7 → 15 August is **+736 cases** (92.0/day) and **+409 deaths** (51.1/day), against the prior median's implied 75.1 cases/day and 39.7 deaths/day. One further day (16 August) at the recent rate would put the +1 block near **828 new cases** (cumulative ~5,037) and **460 new deaths** (cumulative ~2,376) — for cases at roughly the **71st percentile** of the prior's distribution, just inside hi50 (845 new / 5,054 cumulative); for deaths at roughly the **82nd percentile**, **above hi50** (425 / 2,341) but comfortably inside hi90 (565 / 2,481).

So the prior's intervals held, but **the two most recent runs have both landed in the upper half of their own distributions, and this one put deaths above its 75th percentile.** (The 2026-07-28 run erred the other way — its +1 outcome fell below its lo90 — so this is a bias that has developed over the last fortnight, not a standing one.) Correcting it is the substance of this run.

Five changes:

1. **Central growth reset from −1.5%/week (essentially flat) to +8%/week damped, and the level raised from 545 to 660 organic cases/week.** Grounded in: the 7-day rolling case total rising from 514 (3 Aug) to 651 (15 Aug); the last two blocks being the outbreak's highest on both metrics; day-of-week-adjusted 10- and 14-day fits agreeing at +0.11 to +0.12 on levels of 665–668; and an independent generalized-growth estimate of +0.079/week. The prior's flat read required the last week to stay near 535–550; it came in at 651.
2. **A new day-of-week adjustment, which is what keeps the correction honest.** The anchor is a Saturday, the week's highest notification day. The raw fits say +20 to +24%/week; the adjusted fits say +11 to +12%. Had the raw fits been used the +4 median would have been ~10,200 rather than 8,193. This diagnostic did not exist in the prior run and is the reason the correction is a revision rather than an over-correction.
3. **A generalized-growth cross-check added, and it is the source of the damping constant.** p = 0.33–0.72 across windows, against the West African Ebola district mean of 0.59 — the growth is sub-exponential, so φ = 0.86 is a fitted property of the data, not a prior. The GGM's own cumulative path (5,723 / 6,460 / 7,252 / 8,099) lands inside the 50% band at every horizon, i.e. two structurally different models agree to within 1.2%.
4. **κ raised from 0.51 to 0.545 and the CFR ceiling justified from a new source.** The two most recent blocks give κ = 0.555 and 0.561 on a *flat* post-mortem sampling denominator (§5.4). The 2012 Isiro DRC BDBV outbreak's 54.8% overall CFR (Kratz et al. 2015, newly verified this run) is what licenses a 95th-percentile cumulative CFR of 53.5% at +4, above the Boatemaa 25–51% band.
5. **Both tails re-weighted.** The growth-rate distribution was re-centred from −0.015 to +0.08 with sd 0.17 → 0.16 and the truncation widened from [−0.45, +0.35] to [−0.42, **+0.48**] so the upper tail can carry the unadjusted fits; process noise raised 0.135 → 0.145; suppression probability raised 0.20 → 0.22 on the Kasenyi/Nizi closures and the Haut-Uélé point-of-control strike, with the multiplier band tightened to U(0.62, 0.90) and the recovery share raised 0.50 → 0.55; lump probability cut 0.20 → 0.18 and its median 110 → 100 because this week shows routine attachments but no batch integration. Uganda's hazard raised 0.06 → 0.07/week strictly in proportion to DRC weekly incidence. The sd of 0.16 was chosen so that a sustained undamped −0.15/week turn stays inside the 90% band at every horizon (§5.9).

Unchanged from the prior: the confirmed-only basis; Sunday week-endings; the treatment of the 22 July lump (272 cases / 174 deaths, now independently confirmed by WHO's 567/296 weekly figure); the 0.65/0.35 death-lag weights; Uganda's medians of zero. **New this run:** two further CSV repairs (the transposed deaths/recovered columns on 12–14 August, and the entirely missing 8 August data day), the day-of-week-adjusted fits, the GGM diagnostic, the post-mortem-swab-denominator test, and the identification of the 17 August AP "overnight" figure as a restatement of the 15 August sitrep rather than a new data day.

---

## 10. Sources

**In-repo — every outbreak figure in this forecast traces here:**
- `data/processed/DRC_numerical_data_daily.csv` — DRC daily cumulative confirmed cases/deaths/recoveries, 2026-05-14 → 2026-08-15 (85 data rows, 84 of them carrying both a case and a death value; **86 usable report days** after the four repairs of §2.2, of which the last 21 are gap-free).
- `data/processed/DRC_numerical_data_daily_metadata.json` — provenance: the mirrored `INRB-UMIE/BDBV2026-Data` raw CSVs (`latest_date 2026-08-11`, cases 4,566 / deaths 2,128 / recovered 918) plus `insp_fallback` for data day 2026-08-15 (4,945 / 2,325 / 1,040; `https://insp.cd/sitrep-n093-mvebdb-15-08-2026/`, PDF `https://insp.cd/wp-content/uploads/2026/08/SitRep_MVEBDB_093_15_08_2026.pdf`, report 93) and `insp_gap_fallbacks` for 2026-08-05 (n°083), 2026-08-06 (n°084, the mis-parsed row), 2026-08-12 (n°090), 2026-08-13 (n°091), 2026-08-14 (n°092) and 2026-08-15 (n°093).
- `data/spread-summaries/spread_summary.json` — DRC country record (`status active`, `last_confirmed_case_date 2026-08-15`) with INSP sitreps n°077–n°093 quoted day by day (the source of every daily new-case and new-death count used, of the 4,053/1,850, 4,120/1,887, 4,209/1,916, 4,294/1,960, 2,184, 2,214 and 2,272 reconciliations, and of the Makiso-Kisangani omission footnote); the Bas-Uélé / Buta and Tshopo-health-zone records; Aru's last confirmed case 2026-08-09, Mahagi's 2026-07-27, Ariwara's 2026-07-20; Uganda and Kampala records (`status ended`, last case 2026-06-21, declared over 28 July).
- `data/context-summaries/context_summary.json` — the 22 July harmonisation footnote and WHO's 272-case / 174-death batch quantification; the 12 and 15 August "to be allocated" death blocks (84, 130) and the Haut-Uélé harmonisation; laboratory volumes and positivity 8–15 August; alert volumes and validated suspected cases; contact follow-up 82.4–86.7% on denominators 16,183–24,383 and Africa CDC's 78,000–118,000 expectation; Ituri occupancy 501 → 548 and installed capacity 840 → 991; community-death shares 46.7–65.5%; the pay dispute, the Kasenyi non-report of 12 August, the decontamination strike of 13–15 August and the Haut-Uélé point-of-control strike of 15 August; Bas-Uélé's and Tshopo's non-reporting; Tshopo and Haut-Uélé IPC scorecards and stockouts; the Baego insecurity and the Butsili arson threat.
- `data/npi-summaries/npi_summary.json` — the national laboratory record by province and day to 15 August; alert management; Ituri and North Kivu safe-and-dignified-burial counts, death alerts and post-mortem swab volumes (the §5.4 denominator test); IPC ring opening 23/115 and 21/171; bed capacity by province and day; contact follow-up series.
- `data/pharma-summaries/pharma_summary.json` — no licensed BDBV vaccine or therapeutic; Phase 1 evaluation in the UK and Canada only; the 14 August mass antimalarial launch in Bunia, Rwampara, Nyankunde and Mongbwalu; France and Germany medevac records.
- `data/web_research/other_findings_summary.json` — entry 0 (contact-tracing coverage discrepancy, to 15 August); entry 1 (WHO 2–4× true-burden multiplier); entry 2 (funding, to 17 August, incl. the 14 August US$30.5m and the 13%-of-pledges figure); entry 8 (**the WHO weekly total of 579 cases / 304 deaths, and the 17 August AP "overnight" restatement**, to 17 August); entry 10 (Uganda declaration-basis dispute); entry 22 (February 2026 start-date revision).
- `data/web_research/effectiveness_summary.json` — entry 0 (contact tracing, `not_working`, to 15 August); entry 3 and entry 28 (**the mid-August Kasenyi/Nizi strike episode**, to 15 August); entry 5 (**WHO's 567-case / 296-death weekly figure**, insecurity, to 15 August); entry 12 (deaths outside treatment centres); entry 15 (capacity expansion, to 16 August); entry 17 (Ervebo Phase 3 recommendation, to 12 August); entry 30 (mass antimalarial distribution, `too_early`).
- `data/web_research/acceptance_summary.json` — entries 13, 31, 32: burial and evacuation resistance in Butembo and Beni (to 16 August), resistance and self-medication in Lubero, leader endorsement of the antimalarial campaign.
- `data/web_research/flexible_summary.json` — entries 4, 5, 11, 24, 29, 37, 38, 50, 71, 87, 97, 107 (listed individually below where used).
- `data/raw/bdbv2026_mobility_data/README_bdbv2026_mobility_data.md`, `manifest.json` (`checked_at 2026-07-27`), `data/cross-border-movements/processed/cross_border__poe_passengers__static.csv` — 7 Uganda–DRC PoEs, 4,357 mean daily / 30,500 mean weekly passengers; snapshot dates confirming no current temporal signal.
- `data/processed/uganda/numerical_data_uganda_cases.csv`, `numerical_data_uganda_numerical_values.csv`, `numerical_data_uganda_metadata.json` — Uganda anchor 20 / 2 at 2026-07-28, last new case 2026-06-21, dashboard "Updated 21 days ago".
- `reasoning/2026-08-11_numbers-forecast-full.md`, `forecasts/numbers/2026-08-11_full.csv` — prior.

**Modelling literature curated in-repo (`data/web_research/flexible_summary.json`), used for method and calibration:**
- Entry 4 — US CDC MMWR, 11 June 2026: branching-process R₀ **2.51 (IQI 2.27–2.82)**, four isolation scenarios, projections to 22 August 2026. `https://www.cdc.gov/mmwr/volumes/75/wr/mm7522e1.htm`. §5.8 sanity check.
- Entry 5 — Chamla, Belizaire, Co, Jinadu, Mamadu & Atagbaza (WHO), *Lancet Infect Dis*, 25 June 2026: recalibrated stochastic SEIRD, central scenario ~**8,210 cases by September 2026**; Uganda 12-week importation probability **94.2%**. §5.8 and §7.
- Entry 37 — medRxiv, 30 July 2026: rolling-origin forecast evaluation on *this* outbreak; recalibration needed to reach 80% coverage; **21 days is the longest routine operational horizon supportable**. `https://doi.org/10.64898/2026.07.28.26359159`. Justifies the sharp band widening at +3/+4.
- Entry 38 — medRxiv, 30 July 2026: health-zone CFRs index surveillance and administrative reporting, not severity. `https://doi.org/10.64898/2026.07.28.26359162`.
- Entry 71 — Preprints.org, 3 August 2026: positivity/volume framework (5-percentage-point and 20% thresholds). `https://doi.org/10.20944/preprints202608.0100.v1`. The reason §4.4/§5.4 refuse to read the case rise off the case stream alone.
- Entry 11 — medRxiv, 17 July 2026: "detection ceiling" argument. `https://doi.org/10.64898/2026.07.16.26358218`. Considered and not needed as a central read this week (both streams moved together); retained as upper-tail justification.
- Entry 24 — Boatemaa, Osei & Forkuo, *BMC Infect Dis*, 9 July 2026: historical BDBV CFR **25–51%**, corroborated by CDC MMWR at 25–50%. `https://doi.org/10.1186/s12879-026-13977-1`.
- Entry 87 — medRxiv, 12 August 2026 (Verheyden & Nzanzu Mudogo): early-phase exponential growth rate **0.1261/day**, doubling time **5.50 days (4.24–7.83)**, transmission onset back-calculated to 19 April 2026. Early-phase only; recorded because it shows how much faster the ascending phase was than the current +8%/week, i.e. that the epidemic is in a decelerated regime.
- Entry 29 — epiforecasts `BVDOutbreakSize`: a live renewal-process nowcast jointly fitting suspected cases, deaths, confirmed cases and Ugandan exportations. Recorded as the closest external analogue to this model's structure; **no figure taken from it**, since the brief forbids going online for current-outbreak numbers.
- Entry 50 — WHO DON614 (1 Aug) / **DON615 (14 Aug)**: second IHR Emergency Committee meeting scheduled **18 August 2026**; WHO monitoring of Uganda for 42 days from 28 July.
- Entry 97 — Africa CDC statements of 10 and 17 August 2026: US$450m mobilised, the presidential six-point framework including protocol-governed expanded Ervebo use.
- Entry 107 — ECDC WCDTR week 33 (14 Aug 2026): *"it is likely the outbreak is larger than currently reported"*.

**Web (methods and epidemiological parameters only; no current-outbreak figures taken from the web). All verified 2026-08-18.**
- **Viboud C, Simonsen L, Chowell G.** *A generalized-growth model to characterize the early ascending phase of infectious disease outbreaks.* **Epidemics** 15:27–37, 2016. `https://doi.org/10.1016/j.epidem.2016.01.002` (verified at `https://pmc.ncbi.nlm.nih.gov/articles/PMC4903879/`). Scaling parameter **p**: p = 1 exponential, 0 < p < 1 sub-exponential/polynomial. Across the largest West African Ebola district outbreaks **mean p = 0.59 (range 0.14–0.97)**; p = 0.14 for Bomi, Liberia. **New this run**: supplies the §5.5 diagnostic, the damping constant, and an independent central path.
- **Worden L, Wannier R, Hoff NA, et al.** *Projections of epidemic transmission and estimation of vaccination impact during an ongoing Ebola virus disease outbreak in Northeastern Democratic Republic of Congo, as of Feb. 25, 2019.* **PLoS Negl Trop Dis** 13(8):e0007512, 2019. `https://doi.org/10.1371/journal.pntd.0007512`. Stochastic branching process with dispersion **k = 0.3 / 0.5 / 0.7** constrained by particle filtering; negative-binomial autoregression; Theil-Sen regression; Gott's rule; serial interval **gamma, mean 14.5 d, SD 5 d**; **percentile prediction intervals** at 1/2/4/8-week horizons; models scored better at shorter horizons. The design template for the Monte-Carlo growth-plus-noise structure, the percentile intervals and the widening with horizon. *(Author correction to the prior run's "Kelly et al.")*
- **WHO Ebola Response Team.** *Ebola Virus Disease in West Africa — The First 9 Months of the Epidemic and Forward Projections.* **NEJM** 371(16), 16 Oct 2014. `https://www.nejm.org/doi/full/10.1056/NEJMoa1411100`. Mean **serial interval 15.3 ± 9.3 days**, equal to the estimated mean generation time (gamma, mean 15, CV 0.66), from 3,343 confirmed and 667 probable cases. Justifies a **weekly** projection step (sub-generation-time) and a lagged rather than instantaneous death mapping.
- **Bah EI, Lamah M-C, Fletcher T, et al.** *Clinical Presentation of Patients with Ebola Virus Disease in Conakry, Guinea.* **NEJM** 371:40–47, 2014. `https://doi.org/10.1056/NEJMoa1411249`. Median onset-to-death **8 days (IQR 7–11)** in laboratory-confirmed cases. Used with the community-death share to set the 0.65/0.35 death-lag weights. Corroborated by the delay-adjusted-CFR literature, which puts EVD symptom-onset-to-death at **9.3 days (8.5–10.1)** and the 1976 Yambuku figure at 7.5 days (`https://pmc.ncbi.nlm.nih.gov/articles/PMC11825655/`).
- **MacNeil A, Farnon EC, Wamala JF, et al.** *Proportion of Deaths and Clinical Features in Bundibugyo Ebola Virus Infection, Uganda.* **Emerg Infect Dis** 16(12):1969–1972, 2010. `https://doi.org/10.3201/eid1612.100627`. **17 deaths among 43 acute-specimen-confirmed cases = 40%**, against 50–90% for earlier ebolavirus outbreaks. Lower part of the κ band.
- **Kratz T, Roddy P, Tshomba Oloma A, et al.** *Ebola Virus Disease Outbreak in Isiro, Democratic Republic of the Congo, 2012: Signs and Symptoms, Management and Outcomes.* **PLoS ONE** 10(6):e0129333, 2015. `https://doi.org/10.1371/journal.pone.0129333`. 36 confirmed, 21 probable, 5 suspect cases and 34 fatalities — overall CFR **54.8%**, **50.0%** among hospitalised confirmed cases. **New this run**: the source that licenses a CFR upper tail above the 25–51% review band.
- **WHO**, *Ebola disease* fact sheet — incubation 2–21 days; average Ebola CFR ~50%, range 25–90% across past outbreaks (not BDBV-specific). `https://www.who.int/news-room/fact-sheets/detail/ebola-disease`

---

## 11. Self-check

Run by the model script (`self-check: PASS`) and re-verified independently by `2026-08-18_numbers-forecast-full_validate.py`, which re-reads the written CSV and re-derives both anchors from `data/processed/DRC_numerical_data_daily.csv`, `DRC_numerical_data_daily_metadata.json`, `spread_summary.json` and `data/processed/uganda/*.csv` without importing the model (`VALIDATION PASS`):

- Header exactly `forecast_date,anchor_date,days_from_anchor,country,metric,type,horizon,horizon_date,median,lo50,hi50,lo90,hi90`; **32 rows, 16 per country**, no duplicate country × metric × type × horizon key.
- `lo90 ≤ lo50 ≤ median ≤ hi50 ≤ hi90` on all 32 rows; all values non-negative integers.
- Every `horizon_date` is a Sunday on/after forecast_date, the four dates are exactly the next four Sundays from 2026-08-18, and `days_from_anchor` equals `horizon_date − anchor_date` on every row.
- 90% **and** 50% interval widths **non-decreasing with the horizon** on every country × metric × type series. DRC 90% widths — cases new 827 → 1,044 → 1,413 → 1,850; cases cumulative 827 → 1,639 → 2,864 → 4,557; deaths new 350 → 494 → 691 → 918; deaths cumulative 350 → 772 → 1,384 → 2,234. Uganda widths are 3,3,3,3 (cases new), 3,4,4,5 (cases cumulative), 1,1,1,1 (deaths new), 1,2,2,2 (deaths cumulative); the one enforced bound is documented in §7.
- Cumulative ≥ anchor at **every quantile** on every cumulative row, and `cumulative median = anchor + running sum of the block-new medians` **exactly**, for both countries and both metrics (DRC cases 4,945 + 803 + 778 + 814 + 853 = 8,193; DRC deaths 2,325 + 436 + 416 + 444 + 466 = 4,087).
- Implied path-consistent cumulative CFR 46.2–53.5% (90%), median 48.1% → 49.8% (48.0% → 49.9% when recomputed by the validator from the integer-rounded CSV medians), against an anchor of 47.0%, a fitted marginal ratio of 0.524–0.561 and historical BDBV benchmarks of 25–51% (review), 40% (2007 Uganda) and 54.8% (2012 Isiro DRC). Implied marginal deaths per case per block 0.535–0.546.
- Scenario audit (§5.9): flat, all three day-of-week-adjusted fits and the independent GGM path inside the 50% band at every horizon; unadjusted fits and a sustained moderate turn inside the 90% band throughout.
- Every outbreak figure traces to an in-repo file (§10); every imported method or parameter carries a URL verified on 2026-08-18.
- **Where the data were too thin for a defensible forecast:** **Uganda** (no post-declaration surveillance series in the repo; the hazard is a judgement, not an estimate — §7). Also noted and not modelled separately: **Bas-Uélé**, which has transmitted no alert data since becoming affected on 12 August, and **Tshopo** and **Haut-Uélé**, whose intermittent reporting means their contribution to the national total is carried by the national-level process rather than estimated province by province. And the 16 and 17 August data days, which do not exist in the repo — the AP figure circulating with a 17 August dateline is a restatement of the 15 August sitrep (§2.4) and was not used.
