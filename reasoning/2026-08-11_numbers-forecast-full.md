# Four-week-ahead numbers forecast — 2026 Bundibugyo virus disease outbreak (DR Congo, Uganda)

- **forecast_date:** 2026-08-11 (run context; Tuesday)
- **Output CSV:** `/home/user/Ebola-Forecast-Claude-all-data-Full/forecasts/numbers/2026-08-11_full.csv` (32 rows = 16 per country)
- **Fit / diagnostics script:** `/home/user/Ebola-Forecast-Claude-all-data-Full/reasoning/2026-08-11_numbers-forecast-full_fit.py`
- **Model script:** `/home/user/Ebola-Forecast-Claude-all-data-Full/reasoning/2026-08-11_numbers-forecast-full_model.py` (seed 20260811, 200,000 draws; prints `self-check: PASS`)
- **Independent validator:** `/home/user/Ebola-Forecast-Claude-all-data-Full/reasoning/2026-08-11_numbers-forecast-full_validate.py` (re-reads the written CSV; prints `VALIDATION PASS`)
- **Basis:** reported **laboratory-confirmed** cases and **confirmed deaths** (deaths among confirmed cases). Suspected and probable cases, and suspected deaths, are excluded throughout.
- **Prior:** `reasoning/2026-08-04_numbers-forecast-full.md` and `forecasts/numbers/2026-08-04_full.csv`. Used as a prior only; §9 records how it verified and what changed.

This forecast covers reported **counts** only. It is not a forecast of curve-shape change, of geographic spillover, or of under-ascertainment.

---

## 1. Countries in scope

| Country | Status at forecast_date | Included? | Basis (in-repo) |
|---|---|---|---|
| **DR Congo** | **Active.** `status: active`, `last_confirmed_case_date: 2026-08-07`. Transmission across five provinces (Ituri, North Kivu, Haut-Uélé, Tshopo, South Kivu); **53 of 140 health zones** now affected after Gombari (Haut-Uélé) and Bafwasende (Tshopo) were added on 5 August and Gety (Ituri) was re-affected. WHO's report on 2 August data records 42 of the then 51 affected zones with at least one confirmed case in the preceding 21 days. | **Yes** | `data/spread-summaries/spread_summary.json` (DRC country record; new-zone records 64, 65, 66) |
| **Uganda** | **Closed and declared over.** `status: ended`, `last_confirmed_case_date: 2026-06-21`. The Ministry of Health declared the outbreak over on **28 July 2026**; Africa CDC briefs 76–82 (reporting dates 30 July – 7 August) each restate that Uganda's 20 confirmed cases / 2 deaths / 18 recoveries are retained "only as historical cumulative totals for continental reporting", with no patient in isolation and no contact under follow-up. | **Yes, as a closed chain with a live re-importation hazard** | `data/spread-summaries/spread_summary.json` (Uganda record); `data/processed/uganda/*.csv`; `data/web_research/effectiveness_summary.json` entry 9 |

Uganda is retained because the launching brief asks for it and because a re-importation would appear in Uganda's *reported confirmed* series inside the horizon. Its medians are 0 new cases and 0 new deaths at every horizon, with non-zero upper bounds (§7). On a strict "active/ongoing transmission" test Uganda would now drop out — that judgement is recorded rather than buried.

Excluded: France and Germany (medevac / exported cases, no autochthonous transmission). South Kivu is inside the DRC national total but its own episode is closed (Miti-Murhesa at 57 days without a case on 5 August; three cumulative confirmed cases; 3 positives out of 300 samples cumulatively).

---

## 2. Anchors

| Country | anchor_date | Cum. confirmed cases | Cum. confirmed deaths | Cum. CFR |
|---|---|---|---|---|
| **DRC** | **2026-08-07** (Friday) | **4,209** | **1,916** | **45.52%** |
| **Uganda** | **2026-07-28** (Tuesday) | **20** | **2** | 10.0% |

### 2.1 DRC provenance, and the date reconciliation that matters

`data/processed/DRC_numerical_data_daily.csv` carries its last cases/deaths row as **`2026-08-08, 4209, 1916, 828`**. `data/processed/DRC_numerical_data_daily_metadata.json` records that row as coming from the mirrored INSP series (`https://raw.githubusercontent.com/INRB-UMIE/BDBV2026-Data/main/data/insp_sitrep/processed/insp_sitrep__national_cumulative_confirmed_cases__daily.csv`, `latest_date: 2026-08-08`, `latest_value: 4209`; deaths file `latest_value: 1916`; recovered `828`).

**That row is INSP SitRep n°085, whose reporting day is 7 August 2026, not 8 August.** Three in-repo lines of evidence, all national-authority-derived:

1. `data/spread-summaries/spread_summary.json`, DRC country record: *"INSP's situation report N°085 for the reporting day of 7 August 2026 records 4,209 cumulative confirmed cases and 1,916 confirmed deaths (case fatality 45.5%) nationally, with 89 new confirmed cases and 29 deaths … reported in Ituri (73), North Kivu (12) and Haut-Uélé (4)."*
2. Africa CDC brief 82 *"for the reporting date of 7 August 2026"* reports the identical triplet — 4,209 cases, 1,916 deaths, **828 recoveries** — matching the CSV row's recovered column exactly.
3. `report_history` across the summaries carries INSP entries as `date_report` = *publication* date with `file_name` = data day: `('2026-08-08','INSP','2026-08-07_INSP_report.pdf')`, the same +1-day pattern as `('2026-08-07','INSP','2026-08-06_INSP_report.pdf')` and every earlier pair. The metadata's own `insp_fallback` block, meanwhile, records that a fallback for data day **2026-08-07** was `needed: true` with `values: {}` — i.e. the pipeline knew 7 August was missing and separately ingested a row it labelled 8 August.

The `DRC_numerical_data_daily.csv` date convention is otherwise the data day (2026-08-04 → 3,973 = n°082 for reporting day 4 August; 2026-08-03 → 3,874 = n°081; 2026-08-02 → 3,802 = n°080), so the 08-08 label is a one-row pipeline artefact. **The anchor is therefore dated 2026-08-07.** This is not cosmetic: dating 4,209 to 8 August would spread the +407-case increment since 2 August over six days instead of five and understate the current daily notification rate by ~17%, biasing the whole central path downward.

### 2.2 Two further corrections to the last week of the CSV

| CSV row as delivered | Problem | Value used | In-repo source for the correction |
|---|---|---|---|
| `2026-08-05,,,,,,,14673` | cases/deaths blank; only `suspected_cases_under_investigation` parsed. `insp_gap_fallbacks` for 2026-08-05 lists all case/death columns as `missing_columns`, post `https://insp.cd/sitrep-n083-mve-b_05-08-2026/`. | **4,053 / 1,850** | `spread_summary.json`: *"INSP's situation report N°083 for the reporting day of 5 August 2026 records 4,053 cumulative confirmed cases and 1,850 confirmed deaths (case fatality 45.7%) … with 80 new confirmed cases, 49 confirmed deaths (33 of them community deaths confirmed by post-mortem swab) and 17 recoveries in 24 hours."* (`context_summary.json` notes the provincial table gives 1,851 against 1,850 in the key indicators and health-zone table; the key-indicator value is retained and is the one consistent with 1,801 + 49.) |
| `2026-08-06,5,53,3,4,,2,` | Cumulative cannot fall from 3,973 to 5. A PDF-grid mis-parse of `https://insp.cd/sitrep-n084-mvebdb-06-08-2026/` (recorded verbatim in `insp_gap_fallbacks`). | **4,120 / 1,887** | `spread_summary.json`: *"INSP's situation report N°084 for the reporting day of 6 August 2026 records 4,120 cumulative confirmed cases and 1,887 confirmed deaths (case fatality 45.8%) … with 67 new confirmed cases and 15 new confirmed deaths in 24 hours reported in Ituri (42), North Kivu (11), Haut-Uélé (13) and Tshopo (1)."* |

After these three edits the reconciled daily series closes **exactly** on the narrated 24-hour case notifications, which is the strongest available check that the reconstruction is right:

| data day | cum cases | cum deaths | Δ cases | INSP narrated new cases | Δ deaths | INSP narrated new deaths |
|---|---|---|---|---|---|---|
| 2026-08-02 (n°080) | 3,802 | 1,707 | 54 | 58 | 50 | 37 |
| 2026-08-03 (n°081) | 3,874 | 1,751 | **72** | **72** | 44 | 44 |
| 2026-08-04 (n°082) | 3,973 | 1,801 | **99** | **99** | 50 | 52 |
| 2026-08-05 (n°083) | 4,053 | 1,850 | **80** | **80** | 49 | 49 |
| 2026-08-06 (n°084) | 4,120 | 1,887 | **67** | **67** | 37 | 15 (cover) / 42 (key messages) |
| **2026-08-07 (n°085, anchor)** | **4,209** | **1,916** | **89** | **89** | 29 | 29 |

The case column reconciles to the unit on five of six days. The death column does not, and the direction of the mismatch is informative: on 2 August the cumulative advanced 50 against 37 notified (nine retrospective attachments plus Katwa/Butembo reclassifications), on 4 August 50 against 52, and on 6 August INSP's own report announces 15 deaths on its cover and 42 in its key messages (`context_summary.json`). The reported death series therefore carries a recurring, small, one-sided upward retrospective flow that is modelled explicitly (§4.2).

### 2.3 Source disagreement, reconciled

`data/web_research/other_findings_summary.json` (entry: *reporting discrepancy: WHO-sourced vs Congolese-government-sourced cumulative figures*, confidence high, sources through 2026-08-10) records that outlets published different cumulative pairs for the same days, that the WHO-versus-government split "no longer holds cleanly" (AP via ABC News and Radio Okapi attribute 3,874/1,751 to the health ministry and the response, while Africanews attributes the identical pair to WHO), and that by 10 August Al Jazeera and AP copy carried "about 4,200 cases and more than 1,900 deaths". Those aggregator figures are rounded restatements of the INSP series and add nothing; the anchor stays on INSP, the national public health institute, per the "WHO / national MoH over aggregators" rule. WHO's own weekly external situation report 12 (data as of 2 August) gives 3,802 / 1,707 — identical to INSP on the matching date, which is the reconciliation that matters.

### 2.4 Uganda provenance

`data/processed/uganda/numerical_data_uganda_numerical_values.csv`, row `2026-07-28`: `cumulative_confirmed_cases 20`, `cumulative_deaths 2`, `active_contacts_under_follow_up 0`, `contacts_completed_21_day_follow_up 821` of `contacts_listed_all_time 831`, `recoveries 18`, `imported_cases 15`, `local_cases 5`, `total_persons_tested 2482`, `travellers_screened 5465`. `numerical_data_uganda_metadata.json` gives `dashboard_as_of_date: 2026-07-28` with `dashboard_updated_relative: "Updated 10 days ago"` — i.e. the dashboard has not moved since the end-of-outbreak declaration. `numerical_data_uganda_cases.csv` shows the last new confirmed case on **2026-06-21** (19 → 20) and zero on all 37 subsequent days to 2026-07-28; **6.7 weeks** of zeros to the DRC anchor date. WHO's 21 cases / 3 deaths includes one probable case and death; on the confirmed basis the anchor is 20 / 2.

---

## 3. Horizons

Week-endings for this outbreak are **Sundays**, verified two ways from in-repo material: WHO's weekly external situation reports carry "data as of" 5, 12, 19 and 26 July and **2 August 2026** (report 12), all Sundays seven days apart; and INSP's notification-week epidemic curve spans "weeks 26 to 31", ISO week 31 ending Sunday 2 August 2026. The next four week-endings on or after forecast_date 2026-08-11 are therefore:

| horizon | horizon_date | weekday | DRC days_from_anchor | DRC block length | Uganda days_from_anchor | Uganda block |
|---|---|---|---|---|---|---|
| +1 | 2026-08-16 | Sunday | 9 | **9 days** | 19 | 19 days |
| +2 | 2026-08-23 | Sunday | 16 | 7 days | 26 | 7 days |
| +3 | 2026-08-30 | Sunday | 23 | 7 days | 33 | 7 days |
| +4 | 2026-09-06 | Sunday | 30 | 7 days | 40 | 7 days |

**The `+1` `new` block is not a week.** The DRC anchor is a Friday, so `+1` covers the 9 days 8–16 August and its `new` figures are 9-day increments; `+2`…`+4` are clean 7-day blocks. Uganda's anchor is 10 days older still, so its first block is 19 days. `+0` is the anchor date, and `cumulative = anchor + running sum of the block-new medians` holds exactly for both countries and both metrics (enforced in the model script and re-checked independently by the validator). Weekly-equivalent rates are given alongside the raw block figures in §5.5 and §8 so the plateau is legible despite the unequal first block.

---

## 4. Reporting artefacts identified, and how each is handled

1. **The 22 July 2026 provincial-database harmonisation.** `context_summary.json`: INSP integrated the harmonised provincial databases of Ituri and North Kivu, *"raising cumulative confirmed cases from 2 536 to 2 905 and confirmed deaths from 1 033 to 1 269 in a single day"*, footnoting that the increases *"result mainly from the integration of the harmonised provincial databases and do not reflect only the notifications of the last 24 hours"*. INSP's 24-hour notifications for that day were **97 cases and 62 deaths** (`spread_summary.json`). WHO independently quantified the batch component of the week to 26 July as **272 cases and 174 deaths** — exactly 369 − 97 and 236 − 62. → The lump (272 / 174, death share 0.64) is removed from the trend fit; the anchor keeps the full reported 4,209 / 1,916 because the forecast target is the reported series.
2. **Continuing retrospective harmonisation, one-sided upward.** 26 July: two Katwa deaths removed. 27 July: North Kivu death harmonisation **added 11 deaths**. 30 July: seven Haut-Uélé deaths *"reported as under harmonisation in the previous report were integrated"*. 2 August: North Kivu's cumulative deaths advanced 23 although only 14 were notified in 24 hours, *"the remaining nine being earlier deaths attached retrospectively"*, plus Katwa +6 cases/+14 deaths and Butembo −1 case/+2 deaths, and Haut-Uélé's cumulative deaths raised 30 → 34. Ituri returned 18 positive re-samplings on 1 August and six on 3 August. INSP repeats in every report through 4 August that *"the fluctuations of an epidemic curve showing sustained transmission over weeks 26 to 31 must be interpreted with caution because of notification delays and the progressive consolidation of the data"*. → Modelled as a recurring **stochastic lump**: P = 0.20 per week, size lognormal (median 110 cases, log-sd 0.90 ⇒ 5–95% ≈ 25–480), death share U(0.45, 0.75), with a small chance of a double lump; plus a **death-only** harmonisation, P = 0.18 per week, lognormal median 11 (matching the observed +11 / +7 / +9 attachments). Strictly one-sided upward, and a large part of the upper tail.
3. **Missing reporting days.** No cases/deaths row in the mirror for 2026-06-12, 06-26, 06-28, 07-16, 07-28, 07-29 (INSP n°075/n°076). Multi-day gaps are spread evenly across the days they cover in the daily fit; the Sunday cumulative that falls inside a gap (28 June) is linearly interpolated. The 28–30 July gap carried +245 cases and +100 deaths, of which 30 July alone was 73 new cases per n°077, leaving 172 cases over 28–29 July (86/day).
4. **Laboratory throughput is now flat-to-rising, not falling — this reverses last week's read.** From `npi_summary.json` (national laboratory record), Ituri samples documented/received: **241** (30 Jul, 62 positive, 25.7%), **238** (31 Jul, 64, 27.1%), **290** (1 Aug, 67, 23.1%), **210** (2 Aug, 53, 25.2%), **275** (3 Aug, 64, 23.3%), **251 received / 247 tested** (4 Aug, 91 positive, 36.8%), **297** (5 Aug, 70 positive), **202** (6 Aug, 42, 20.8%). Nationally **360 samples analysed** on 6 August confirming 67 cases and **326 analysed with 89 positive (27.3%)** on 7 August. WHO records 19 diagnostic laboratories and testing units operational across the five provinces plus INRB Kinshasa and INRB-Goma as of 29 July, 54 laboratory experts deployed, 2,496 PCR kits and 14,000 RadiOne tests distributed, and *"the clearance of the residual testing backlog"*. → The prior run's central assumption that falling test volume was suppressing confirmations no longer holds. Volume is steady around 200–300 samples/day in Ituri with positivity in a 21–37% band, so the plateau in confirmed counts is more likely a plateau in *detected* transmission than a diagnostic ceiling closing. This is the single largest reason the central path is revised **up** rather than down. High positivity still implies substantial undetected transmission, which keeps the upper tail wide, and `flexible_summary.json` entry 71 (Preprints.org, 3 Aug 2026, `https://doi.org/10.20944/preprints202608.0100.v1`) warns explicitly against reading positivity as transmission without corroboration (thresholds: 5-percentage-point positivity change, 20% volume change) — corroboration here is the flat alert volume in the next point.
5. **Alert volume and validated suspected cases are steady.** `npi_summary.json`: alerts managed nationally 1,535 (30 Jul), 1,641 (31 Jul), 1,157 (1 Aug), 1,265 (2 Aug), 1,290 (3 Aug), 1,335 (4 Aug), 1,288 (5 Aug), 1,141 (6 Aug), 1,318 (7 Aug); validated suspected cases 374, 321, 227, 275, 289, 267, 282. The 6 and 7 August validated figures (948 and 443) are internally inconsistent with that run and are not used. Investigation-within-24 h ran 65.6–93.8%. → No sign of a collapsing or exploding funnel; supports a level, not a turning, read.
6. **Right-truncation and active suppression: the responder-pay dispute escalated again.** `context_summary.json`, 5 August: INSP's **second-ranked** challenge reformulated as *"non-payment and demotivation of providers"*, citing a strike with a demonstration by the hygienists at the CME treatment centre in Bunia with "only a timid resumption of work", non-payment of part of North Kivu's providers including police guarding health facilities, an announced strike of the psychosocial pillar at Beni, and demotivation in Tshopo and South Kivu, *"with the stated impact of interrupting or slowing admissions to the treatment centres and response activities"*; 7 August: *"demotivation of response actors caused by non-payment for more than two months in North Kivu"*, listed among the causes of insufficient functionality of the points of entry and control. `effectiveness_summary.json` entry 14 (direction `mixed`, confidence high): the daily risk premium was halved from US$25 to US$12 at Elikya, Rwampara and Lita; AP via ABC News and Al Jazeera (both 6 August) report **dozens of health workers protesting outside the provincial governor's office in Bunia and abandoning several health facilities**, saying they had received no wages or bonuses since the outbreak was declared. → Modelled as a **suppression** event: P = 0.20 per week, multiplier U(0.60, 0.88) on that block's notifications, 50% of the suppressed count recovered in the following block. The multiplier is deliberately milder than a from-scratch estimate because strikes have been recurring since mid-July and their effect is already inside the observed 535/week baseline; this deepens the lower tail without moving the median much.
7. **Day-of-week effects, and the anchor day.** Over the last 35 days the organic notified-case multipliers are Mon 1.023, Tue 1.036, Wed 0.996, Thu 0.948, **Fri 1.088**, Sat 1.052, **Sun 0.857**. The anchor is a **Friday** and its 89 new cases sit on the highest multiplier of the week, so the anchor day is *flattered* by about 9%. λ₀ is fitted on 7-, 14- and 21-day windows rather than on the anchor day, which neutralises this; it is a reason not to read the 7-day fit's +24.9%/week as a level shift.
8. **Persistent internal inconsistencies.** `context_summary.json` documents, for the reporting days of 3–6 August alone: community-death counts of 30/44 vs 28/44 in the same report; North Kivu cumulative deaths 288 (narrative) vs 290 (table) vs a health-zone sum of 288; suspected cases 301 vs 289; alerts investigated 1,260/82.3% (narrative) vs 1,062 of 1,290 (table); 1,851 vs 1,850 cumulative deaths on 5 August; a mapping section stating no new geographic extension while the same report's highlights announce two newly affected health zones; 15 vs 42 new confirmed deaths on 6 August; and an alert-verification rate of 93.8% against an alert-investigation rate of 27.8% in the same section. Africa CDC states on 6 August that it carried contacts under follow-up forward for want of an updated denominator and that health-worker figures "require reconciliation". → Not correctable; handled as extra width, and the reason the process-noise term is not shrunk despite six weeks of usable weekly ratios.

---

## 5. DRC — the growth read, with arithmetic

All figures below are from `2026-08-11_numbers-forecast-full_fit.py` on the reconciled series, with the 22 July lump removed and gaps spread ("organic").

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

\*interpolated (1,274 on 27 Jun / 1,333 on 29 Jun; deaths 360 / 399).

`sd(log weekly case ratio) = 0.133`; `sd(log weekly death ratio) = 0.171`.

### 5.2 Anchor-aligned non-overlapping 7-day blocks (the decisive table this week)

| Block | Organic cases | Organic deaths | case ratio | death ratio | κ = D/C |
|---|---|---|---|---|---|
| 04–10 Jul | 345 | 180 | — | — | 0.522 |
| 11–17 Jul | 394 | 221 | 1.142 | 1.228 | 0.561 |
| 18–24 Jul | 536 | 287 | 1.360 | 1.299 | 0.535 |
| 25–31 Jul | 599 | 267 | 1.118 | 0.930 | 0.446 |
| **01–07 Aug (to anchor)** | **535** | **295** | **0.893** | **1.105** | **0.551** |

7-day rolling organic totals, windows ending 25 Jul → 7 Aug: 584, 567, 615, 634, 618, 632, 599, 548, 540, 514, 531, 530, 515, **535** for cases and 301, 296, 314, 313, 285, 278, 267, 252, 270, 264, 281, 296, 300, **295** for deaths.

**Read.** The mid-July acceleration (weekly ratios up to 1.36) has stopped, but so has the decline the prior run projected. The rolling case total peaked near **634 (≈90/day) around 28 July**, fell to ~514–535 in the first week of August, and has been **flat between 514 and 548 for eleven consecutive windows**. Deaths have not fallen at all: the last block, **295**, is the highest 7-day death count of the outbreak, and the rolling death series has been rising again since 3 August (264 → 295). This is a **high plateau**, at roughly **535 confirmed cases and 295 confirmed deaths per week**, not a turn.

### 5.3 Count-weighted log-linear fits of the daily organic notification rate

| Window to anchor | cases r/week | ×/week | fitted level (C/wk) | deaths r/week | ×/week | fitted level (D/wk) |
|---|---|---|---|---|---|---|
| 7 d | +0.249 | 1.283 | 602 | −0.247 | 0.781 | 269 |
| 10 d | +0.065 | 1.068 | 567 | +0.132 | 1.141 | 306 |
| 14 d | −0.121 | 0.886 | 515 | −0.008 | 0.992 | 285 |
| **21 d** | **−0.005** | **0.995** | **565** | **0.000** | **1.000** | **289** |
| 28 d | +0.093 | 1.097 | 630 | +0.066 | 1.069 | 311 |

The five windows straddle flat and the **21-day window is almost exactly flat for both metrics simultaneously** (−0.005 and 0.000 per week) at levels 565 and 289. That coincidence across two partly independent metrics is the most defensible single read available. It also lands on the horizon the in-repo forecast-evaluation literature identifies as the operational limit: `flexible_summary.json` entry 37 (medRxiv, 30 July 2026, `https://doi.org/10.64898/2026.07.28.26359159`) concludes from 55 rolling forecast origins on this very outbreak that *"21 days, not 28, is the longest routine operational horizon supportable by the available mature history"*. The 7-day fit is dominated by the Friday anchor (89 cases on the week's highest day-of-week multiplier) after a low Thursday (67) and is not a credible sustained rate; the 28-day window still straddles the harmonisation-affected period.

### 5.4 Process noise

Week-on-week organic case ratios over the last six weeks: 1.065, 1.254, 1.058, 1.357, 1.233, 0.952 → **sd of log ratios 0.133**. Against that, the latest block ratio of 0.893 is only **0.85 sd below flat** and the 21-day fit of −0.005 is 0.04 sd — the data do not distinguish a plateau from a very shallow decline, and certainly do not establish a turn. Process noise log-sd **0.135** per week is used, scaled by √(block weeks).

### 5.5 Central projection

Damped log-linear (branching-process-style) weekly growth of the organic notification rate: λ_{w+1} = λ_w·e^{r_w·Δ}, r_{w+1} = φ^Δ·r_w, so the growth rate decays geometrically toward zero — a plateau stays a plateau and neither a decline nor a rebound is extrapolated indefinitely. Parameters:

- **λ₀ = 545 organic cases/week** at the anchor, lognormal log-sd 0.14, truncated [150, 1600]. This sits between the 14-day fitted level (515) and the 21-day (565) / 10-day (567) levels, just above the last observed block (535); the 28-day level (630) sits inside the upper part of the distribution. It is set a little above the last block because the death stream (295, the outbreak's highest) argues the case level is if anything under-detected, and a little below the 21/28-day levels because the last eleven rolling windows average 530.
- **r₁ = −0.015/week** (×0.985), Normal sd 0.17, truncated [−0.45, +0.35]. A whisper below flat: it encodes the clear downward drift in the *growth rate* (block ratios 1.142 → 1.360 → 1.118 → 0.893) without imposing a turn in the *level*. The band covers the 14-day fit (−0.121, 0.6 sd), the 28-day fit (+0.093, 0.6 sd), the 7-day fit (+0.249, 1.6 sd) and a decisive turn at −0.40 (2.3 sd).
- **φ = 0.88/week**, Normal sd 0.16, truncated [0.50, 1.10] — a decline or a rebound persists a few weeks rather than being damped away immediately; φ > 1 (accelerating) is admitted in the tail.
- Process noise log-sd **0.135** per block-week (§5.4), plus the lump (§4.2) and suppression (§4.6) processes.
- **No turning point is imposed.** The median path is flat: weekly-equivalent new cases **526 → 546 → 534 → 532** across the four blocks, i.e. −1% over four weeks from the 535/week observed at the anchor.

**Median reported new cases:** **676** (9-day block +1), then **546, 534, 532** (7-day blocks). **Median reported cumulative cases:** 4,885 → 5,431 → 5,965 → **6,497** (1.54× the anchor by 6 September).

### 5.6 Deaths and the CFR

Deaths lag cases, but only a little in this outbreak, because most fatal cases are ascertained **at or after death**: `context_summary.json` records 30 of 44 confirmed deaths (66.7%) as community deaths confirmed by post-mortem swab on 3 August, 71.2% on 4 August and 33 of 49 (67.3%) on 5 August, with Ituri at 71.1% (27 of 38); `effectiveness_summary.json` entry 12 adds Africa CDC's 67% for the preceding week (Health Policy Watch, 7 August) and Radio Okapi's Ituri snapshot of 35 of 47 deaths in the community as at 6 August (~74%). For those cases the confirmation and the death land in the same report. New deaths in block *w* are therefore modelled as κ·(**0.65**·cases_w + **0.35**·cases_{w−1}) plus the death share of any lump — a shorter lag than the prior run's 0.60/0.40, justified by the rising community-death share. The underlying clinical parameter is median onset-to-death **8 days (IQR 7–11)** in laboratory-confirmed EVD (Bah et al., NEJM 2014), which is sub-generation-time and so consistent with a mostly-contemporaneous mapping at weekly resolution.

Marginal (organic) deaths per notified case:

| Trailing window | 14 d | 21 d | 28 d | 35 d | lagged (deaths last 14 d ÷ cases prior 14 d) |
|---|---|---|---|---|---|
| κ | 0.496 | 0.508 | 0.518 | 0.519 | 0.604 |

The lagged figure is inflated because cases grew 930 → 1,134 over those two windows (ratio 1.22); in a plateau the contemporaneous and lagged ratios converge, so the contemporaneous estimate is the right one. **κ ~ lognormal(median 0.51, log-sd 0.10), truncated [0.35, 0.72]**, i.e. centred squarely on the measured 0.496–0.519 band.

**Why κ ≈ 0.51 sits above the historical BDBV case-fatality proportion, and why the band is asymmetric.** `flexible_summary.json` entry 24 gives the historical benchmark from two independent sources: a PRISMA-ScR scoping review of the 2007–2026 BDBV evidence base (Boatemaa et al., *BMC Infect Dis*, 9 July 2026, `https://doi.org/10.1186/s12879-026-13977-1`) states **25–51%**, corroborated by US CDC's MMWR risk assessment (11 June 2026) citing **25–50%** for the 2007 and 2012 outbreaks; the 2007 Uganda outbreak gave **17 deaths among 43 acute-specimen-confirmed cases = 40%** (MacNeil et al., *Emerg Infect Dis* 16(12), 2010, verified at `https://wwwnc.cdc.gov/eid/article/16/12/10-0627_article`). The current 45.5% sits at the top of that range because ascertainment is death-weighted (above) and because North Kivu's provincial confirmed-case fatality is **67.6% (5 Aug), 67.9% (6 Aug), 67.0% (7 Aug)** against Ituri's 42.7% — INSP notes the province keeps a fatality "far above that of the epicentre" while contributing 13.8% of the day's new cases. The lower truncation (0.35) represents convergence toward the historical BDBV range if living-case detection improves; the upper (0.72) represents further deterioration. `flexible_summary.json` entry 38 (medRxiv, `https://doi.org/10.64898/2026.07.28.26359162`) is the reason no clinical interpretation is placed on these ratios: it concludes health-zone fatality ratios in this outbreak "index surveillance heterogeneity, ascertainment and administrative reporting rather than biological severity or care quality".

**Median reported new deaths:** **357** (9-day block +1), then **280, 281, 279**. **Median reported cumulative deaths:** 2,273 → 2,553 → 2,834 → **3,113**.

**Implied CFR, path-consistent** (joint percentiles over simulated paths, not band corners):

| horizon | 5% | 25% | 50% | 75% | 95% |
|---|---|---|---|---|---|
| +1 (16 Aug) | 45.0% | 46.0% | 46.6% | 47.2% | 48.1% |
| +2 (23 Aug) | 44.9% | 46.2% | 47.1% | 47.9% | 49.3% |
| +3 (30 Aug) | 44.8% | 46.5% | 47.6% | 48.6% | 50.3% |
| +4 (6 Sep) | 44.8% | 46.7% | 48.0% | 49.2% | 51.1% |

The cumulative CFR rises from 45.5% to a median 48.0% over four weeks, extending the observed 39.9% → 44.1% → 44.9% → 45.5% path with a decelerating slope, and the whole 90% band (44.8–51.1%) stays inside the 25–51% historical BDBV range at its upper end. Median marginal deaths per case across the four blocks is 0.513–0.528, matching the fitted 0.496–0.519.

### 5.7 External sanity check against an independent model

`flexible_summary.json` entry 4 records US CDC's branching-process scenario projections (MMWR, 11 June 2026, verified at `https://www.cdc.gov/mmwr/volumes/75/wr/mm7522e1.htm`): median R₀ **2.51 (IQI 2.27–2.82)**, four isolation scenarios, and by **22 August 2026** under 70% isolation "94% of simulations projecting <10,000 cases" and "90% of simulations projected <2,000 deaths". Reported deaths were already 1,916 on 7 August, so the DRC is running **worse than the 70%-isolation scenario** — consistent with the 50%-isolation scenario (17% of simulations ≥20,000 cases, 22% ≥4,000 deaths). My +2 (23 August) medians are 5,431 reported cases and 2,553 reported deaths; scaled by the WHO true-burden multiplier of 2–4× recorded in `other_findings_summary.json`, 5,431 reported ↔ 10,900–21,700 true infections, which lands inside the CDC 50%-isolation envelope. The two models are therefore not in conflict, and nothing in the CDC scenarios argues for a steeper or shallower reported path than the one taken here.

---

## 6. What moved the trend and the interval width (qualitative evidence)

**Pushing the reported curve up, and widening the upper tail:**
- **Geographic extension resumed.** Two newly affected health zones on 5 August — **Gombari** (Haut-Uélé, importation from Ituri along the Niania axis) and **Bafwasende** (Tshopo) — plus Gety re-affected, taking the country from 51 to **53 of 140 zones** (`spread_summary.json` records 64, 65, 66). Haut-Uélé's daily confirmations jumped to **13 on 6 August** against 1–6 through late July.
- **Isolation occupancy in Ituri rose sharply in the last three days of the anchor window**: 468 of 833 beds (56%) on 5 August → 488 (59%) on 6 August → **595 patients for 860 beds (69.2%)** on 7 August, with *"saturation of the Rwampara, ISTM and Nizi centres"* and extensions requested (`context_summary.json`). A rising isolation census is a leading indicator of confirmations, and it argues against reading the flat case count as a decline.
- **Laboratory volume steady with 21–37% positivity and the residual backlog cleared** (§4.4) — the ascertainment brake the prior run applied has been released.
- **Deaths are at their outbreak maximum** (295 in the last 7-day block) with 67–74% occurring in the community, so a large fraction of transmission is still invisible until it kills.
- **Retrospective harmonisation is recurrent and one-sided upward** (§4.2), against a large reservoir: `other_findings_summary.json` records WHO estimating true scale at **2–4× official figures** and the WHO Director-General warning cases "could be more than double" government figures.
- **Control fundamentals still failing.** National contact follow-up 79.2% (2 Aug) → 78.4% (3 Aug) → 75.3% (4 Aug) → 77.7% (5 Aug) → 83.7% (6 Aug) → 83.4% (7 Aug), against a threshold INSP states as 95% until 5 August and then **restates as 85%** on 7 August. Haut-Uélé collapsed to 49.9% (4 Aug) and 53.2% (5 Aug); Tshopo transmitted no contact data at all on 2 and 4 August. Health zones with cumulative cases but **no contact listed at all**: Kambala, Logo, Damas (2 Aug), Damas/Fataki/Kambala (3 Aug), Bambu/Damas/Kambala/Kilo/Lolwa (4 Aug). `other_findings_summary.json` adds Africa CDC's Kaseya on 7 August judging the lists themselves unreliable at about **10 contacts per patient in DRC against more than 40 in Uganda**, and AP/PBS reporting **60–70% of new cases arising outside monitored contacts** (Mongabay citing WHO: 80%).
- **Security and access.** A major incident at the **Mukulia point of control on 7 August**, providers and security personnel assaulted **by provincial deputies**, with equipment removed from the Vulindi point of control; armed-group presence limiting access in North Kivu; six to seven security escorts per day for burial and IPC teams; Africa CDC (7 Aug) reporting security incidents at points of control and resistance to safe burials restricting safe access.
- **Community resistance to burials and post-mortem sampling is INSP's first-ranked challenge** (reformulated 5 August), with the stated impact of *"delayed confirmation, under-estimation of cases and the continuation of transmission chains around deaths"*: burial failures at Bambu, Nyankunde, Rwampara, Tchomia and Kalunguta (6 Aug); six burials not carried out in Ituri and a body taken away by the family at Isiro (7 Aug); outbreak denial in Tshopo ("the disease does not exist", "you are fabricating cases to earn money") and at Isiro.
- **Health-seeking is falling** (Africanews, 7 August, in `other_findings_summary.json`: fear of catching Ebola sees use of hospital health services drop) — which shifts cases from facility detection to community death detection rather than removing them.

**Pushing it down, and widening the lower tail:**
- **The responder-pay dispute escalated** to a protest at the provincial governor's office in Bunia on 6 August with facilities abandoned, on top of the halved risk premium and >2 months of arrears in North Kivu (§4.6). This is the main lower-tail driver.
- **Capacity is genuinely arriving.** The outbreak's largest treatment centre (**100 beds**) was inaugurated on **4 August at Rwankole near Bunia**; a transit centre at the Kigonze displacement site; MSF France building the Musienene transit centre and MSF Holland that of Beni; a further CTE under construction at Musienene (9 Aug); Tshopo reinforced with 10 motorcycles and an ambulance (6 Aug); the US State Department announcing a **further US$242 million on 5 August**, taking direct US assistance past US$512 million. Note the sign ambiguity: more capacity can *raise* reported counts by improving detection before it lowers them by interrupting transmission.
- **Haut-Uélé imposed movement restrictions**: temporary closure of population movements on the **Niania–Wamba axis**, a **21-day quarantine centre** for that axis's passengers, 33 control points activated and 36 security agents assigned to treatment centres and laboratories (5 August, `npi_summary.json` records 137, 138).
- **Funding remains the binding constraint**: Africa CDC reports only **13% of pledged funds released** against the US$1.4 billion it says is needed; INSP's ranked challenge on 5 August cites insufficient financial resources *"together with the non-respect of the commitments of certain partners in the health zones of North Kivu"*.
- **Reporting completeness is deteriorating in the periphery**: Tshopo transmitted no IPC, burial or laboratory data on 7 August; Haut-Uélé reported from four of five affected zones on 6 August; INSP flags a persistent delay in operationalising the zonal approach.

**No pharmaceutical turning point is available inside the horizon.** There is no licensed vaccine or therapeutic for Bundibugyo virus. `pharma_summary.json` and `context_summary.json` record research-scale activity only: PARTNERS at **60 participants** and EBO-PEP at **41** in Ituri as of 5 August; Moderna's mRNA BDBV Phase 1 launched 5 August; Oxford's ChAdOx1-BDBV Phase 1 in 50 UK adults; WHO on 7 August *urging* an Ervebo repurposing trial (`effectiveness_summary.json` entry 17, direction `too_early`). Ituri reports 3 of 5–13 planned studies carried out and only 4 of 22 research recommendations applied, with **no vaccination data reported at all** for the epicentre. None of this can bend a national curve within four weeks, so no treatment- or vaccine-driven decline is built into the central path.

**Mobility data** (`data/raw/bdbv2026_mobility_data`) is used for structure only, not temporal signal: `manifest.json` `checked_at` is still **2026-07-27T00:18:32Z** (unchanged since the prior run), and the layers are static or stale — OSRM matrices `period: 2026-03` (`retrieved_on 2026-03-17`), IOM DTM weekly matrices ending **2025-12-22**, Flowminder relocation matrices 2026-03 → 2026-04, short-trip annexes April–May snapshots. Its one direct quantitative use here is the Uganda re-importation hazard (§7).

---

## 7. Uganda

The chain is closed, the declaration has been made, and the surveillance tail is clean: last confirmed case **2026-06-21** (6.7 weeks of zeros to the DRC anchor), **0 active contacts**, **821 of 831** contacts through 21-day follow-up, 18 recoveries, outbreak declared over **28 July 2026**. The **median is therefore 0 new confirmed cases and 0 new confirmed deaths at every horizon**, and cumulative medians stay at **20 / 2**.

The upside is a fresh importation from an active DRC epidemic across a permeable border. Quantified from the repo: `data/raw/bdbv2026_mobility_data/data/cross-border-movements/processed/cross_border__poe_passengers__static.csv` gives seven Uganda–DRC points of entry carrying **30,500 passenger-crossings into Uganda per week** (Kamango/Busunga 9,158; Mutwanga/Mpondwe 7,326; Mahagi/Goli 4,150; Aru/Vurra 3,964; Ariwara/Odramacaku 3,137; Boga/Ntoroko 1,846; Binza/Busanza 919; static means, source report 18 May 2026, `retrieved_on 2026-05-18`). On the DRC side the border health zones remain live: **Aru's last confirmed case is 2026-08-05**, Mahagi's 2026-07-27, Ariwara's 2026-07-20 (`spread_summary.json`). Against that, Uganda's own screening totalled 5,465 travellers and 2,482 persons tested, and Africa CDC contrasts Uganda's >40 contacts listed per patient with DRC's ~10.

Model: **P(≥1 newly confirmed case) = 0.06 per week**; conditional cluster size geometric (continuation 0.55, mean 2.2); deaths per confirmed case 0.35 in a fresh cluster (Uganda's realised confirmed CFR was 2/20 = 10% under full institutional quarantine, so 0.35 is a pessimistic-but-plausible fresh-cluster value rather than the historical BDBV 25–51%). The hazard is unchanged from the prior run: DRC's *weekly incidence* — which is what drives importation pressure — is flat at ~535/week versus ~540/week a week ago, so there is no basis for moving it, and the larger cumulative total is not the relevant driver.

Simulated cumulative probabilities: **P(≥1 new confirmed case) = 15.3%, 20.5%, 25.2%, 29.6%** at +1…+4; **P(≥1 new death) = 8.3%, 11.4%, 14.3%, 17.0%**. The +1 figures are higher than they look per-week only because Uganda's first block is **19 days** long (its anchor is 10 days older than the DRC's).

**Upper bounds and the one enforced bound.** For +1 (19 days) the raw simulated 95th percentile of new cases is genuinely **2** (P(≥2) = 15.3% × 0.55 ≈ 8.5% > 5%, P(≥3) ≈ 4.7% < 5%). For the 7-day blocks +2…+4 the raw 95th percentile is 1, since P(≥2 in one week) = 0.06 × 0.55 = 3.3%. That would make the band *narrow* with the horizon, which is an artefact of the unequal first block rather than information, so a documented monotonicity constraint carries the +1 width forward: **Uganda new-case hi90 is displayed as 2 at all four horizons**, which is conservative (it over-covers the 7-day blocks by ~1.7 points of tail mass) rather than misleadingly tight. New-death hi90 is 1 at every horizon (the raw 95th percentile at +1, floored at median + 1 thereafter so a real hazard is not shown as zero upside). Cumulative case upper bounds are hazard-derived and widen (22, 23, 24, 24); cumulative death upper bounds are 3, 3, 3, 4.

**Where the data are too thin for a defensible forecast.** Uganda's `numerical_data_uganda_numerical_values.csv` still has only two rows (2026-07-21 and 2026-07-28) and they are byte-identical apart from the date; the dashboard was "Updated 10 days ago" at capture and has not moved since the declaration. There is no post-declaration Ugandan surveillance series in the repo — no ongoing testing volumes, no border-screening time series, no alert counts. The re-importation hazard is therefore a judgement anchored on crossing volumes, on continuing confirmed cases in the DRC border zones, and on the single observed importation chain in ~11 weeks of a then-smaller DRC epidemic — **not an estimate from Ugandan data**. Treat the Uganda upper bounds as order-of-magnitude. Likewise, `effectiveness_summary.json` records an unresolved dispute over the basis of the 28 July declaration (Xinhua: early declaration justified on the grounds that transmission was interrupted; Al Jazeera: the 42-day period was completed from a 16 June discharge), so the formal 42-day clock cannot be pinned from the repo either.

---

## 8. Results

`forecasts/numbers/2026-08-11_full.csv` — 32 rows, 16 per country. Median **[50% interval]** (90% interval).

**DRC — anchor 2026-08-07: 4,209 cases / 1,916 deaths.** Note `+1` is a **9-day** block (8–16 Aug); `+2`…`+4` are 7-day blocks.

| metric | type | +1 (16 Aug) | +2 (23 Aug) | +3 (30 Aug) | +4 (6 Sep) |
|---|---|---|---|---|---|
| cases | new | **676** [538–845] (384–1,155) | **546** [410–725] (269–1,064) | **534** [375–756] (223–1,210) | **532** [352–794] (188–1,390) |
| cases | cumulative | **4,885** [4,747–5,054] (4,593–5,364) | **5,431** [5,204–5,754] (4,934–6,303) | **5,965** [5,616–6,495] (5,204–7,406) | **6,497** [6,000–7,277] (5,434–8,702) |
| deaths | new | **357** [303–425] (244–565) | **280** [218–362] (152–523) | **281** [204–387] (128–600) | **279** [190–406] (107–687) |
| deaths | cumulative | **2,273** [2,219–2,341] (2,160–2,481) | **2,553** [2,453–2,701] (2,332–2,957) | **2,834** [2,675–3,083] (2,483–3,506) | **3,113** [2,882–3,483] (2,611–4,142) |

Weekly-equivalent new-case medians: **526, 546, 534, 532** per week — a flat path within 4% of the 535/week observed at the anchor. Weekly-equivalent new-death medians: 278, 280, 281, 279 per week, against 295 observed.

**Uganda — anchor 2026-07-28: 20 cases / 2 deaths.** Note `+1` is a **19-day** block.

| metric | type | +1 | +2 | +3 | +4 |
|---|---|---|---|---|---|
| cases | new | 0 [0–0] (0–2) | 0 [0–0] (0–2) | 0 [0–0] (0–2) | 0 [0–0] (0–2) |
| cases | cumulative | 20 [20–20] (20–22) | 20 [20–20] (20–23) | 20 [20–21] (20–24) | 20 [20–21] (20–24) |
| deaths | new | 0 [0–0] (0–1) | 0 [0–0] (0–1) | 0 [0–0] (0–1) | 0 [0–0] (0–1) |
| deaths | cumulative | 2 [2–2] (2–3) | 2 [2–2] (2–3) | 2 [2–2] (2–3) | 2 [2–2] (2–4) |

**Scenario coverage of the DRC cumulative-case band** (a calibration audit run by the validator, not additional forecasts):

| Scenario | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| Flat at the last observed 535/week | 4,897 **in 50%** | 5,432 **in 50%** | 5,967 **in 50%** | 6,502 **in 50%** |
| 21-day fit (565/wk, −0.005/wk) | 4,931 **in 50%** | 5,490 **in 50%** | 6,046 **in 50%** | 6,600 **in 50%** |
| 14-day fit (515/wk, −0.121/wk) | 4,776 in 50% | 5,167 in 90% | 5,514 in 90% | 5,821 in 90% |
| 28-day fit (630/wk, +0.093/wk) | 5,122 in 90% | 5,901 in 90% | 6,756 in 90% | 7,694 in 90% |
| 7-day fit (602/wk, +0.249/wk) | 5,275 in 90% | 6,338 **outside** | 7,701 **outside** | 9,450 **outside** |

Deliberate: the flat scenario and the 21-day fit sit inside the 50% band at every horizon; the 14-day (declining) and 28-day (growing) fits sit inside the 90% band throughout; only the 7-day fit — not credible as a *sustained* four-week rate, and inflated by the Friday anchor — falls outside beyond +1.

---

## 9. How the prior verified, and what changed

The 2026-08-04 run (anchor 2026-08-02, 3,802 / 1,707) forecast for the week to **2026-08-09**: new cases **472** [377–582] (259–804), cumulative **4,274** [4,179–4,384] (4,061–4,607); new deaths **258** [211–319] (159–453), cumulative **1,965** [1,918–2,026] (1,866–2,160).

Five of those seven days are now observed. The realised increment 2 → 7 August is **+407 cases** (81.4/day) and **+209 deaths** (41.8/day), against the prior median's implied 67.4 cases/day and 36.9 deaths/day. Two further days at the recent rate would put the +1 outcome near 4,360 cases and 1,995 deaths — **above both medians, inside both 50% bands** (hi50 4,384 and 2,026). So the prior's plateau read was correct in kind and slightly too low in level, and its intervals were well calibrated. This is a much better verification than the 2026-07-28 run, whose +1 outcome fell below its lo90.

Three changes follow, and they are the substance of this run:

1. **Central growth reset from −4.5%/week (damped) to −1.5%/week (essentially flat), and the level raised from 505 to 545 organic cases/week.** Grounded in: eleven consecutive 7-day rolling windows between 514 and 548; a 21-day log-linear fit that is flat for cases *and* deaths simultaneously (−0.005 and 0.000/week); and a death stream at its outbreak maximum (295 in the last block, up from 267 and 252). The prior's shallow-decline centre would have needed the last 5 days to keep falling; they did not.
2. **The ascertainment argument is reversed again — and this time it points up.** The prior treated falling Ituri sample volumes with rising positivity as suppressing confirmations, and discounted the central path accordingly. Volumes are now steady-to-higher (210–297/day in Ituri, 326–360/day nationally), WHO records 19 operational laboratories and units and the residual backlog cleared, and Ituri isolation occupancy rose 468 → 488 → 595 in the three days to the anchor. The diagnostic brake has been released, so the flat confirmed count is more likely a flat *epidemic* than a flat *detector*.
3. **Both tails re-weighted, and the death lag shortened.** Suppression probability cut from 0.25 to 0.20/week with a milder multiplier (U(0.60,0.88) vs U(0.50,0.85)) — the strikes are already inside the observed baseline, so applying a from-scratch discount double-counted them; lump probability cut from 0.22 to 0.20 with median 110 rather than 120, because the last week shows the routine attachments but no batch. Death-lag weights moved from 0.60/0.40 to 0.65/0.35 on the rising community-death share (67–74% of deaths confirmed by post-mortem swab), and κ raised from 0.50 to 0.51, dead-centre in the measured 0.496–0.519.

Unchanged from the prior: the confirmed-only basis; Sunday week-endings; the treatment of the 22 July lump (272 cases / 174 deaths); the Uganda medians of zero and the 0.06/week re-importation hazard. **New this run:** the anchor date reconciliation (§2.1) and the two CSV repairs (§2.2), neither of which existed as an issue in the prior run.

---

## 10. Sources

**In-repo — every outbreak figure in this forecast traces here:**
- `data/processed/DRC_numerical_data_daily.csv` — DRC daily cumulative confirmed cases/deaths/recoveries, 2026-05-14 → last row labelled 2026-08-08 (78 usable report days after reconciliation).
- `data/processed/DRC_numerical_data_daily_metadata.json` — provenance: `INRB-UMIE/BDBV2026-Data` raw CSVs (`latest_date 2026-08-08`, values 4,209 / 1,916 / 828) and the INSP fallbacks, including `insp_fallback` for data day 2026-08-07 (`needed: true`, `values: {}`, post `https://insp.cd/sitrep-n085-mvebdb-07-08-2026/`, PDF `https://insp.cd/wp-content/uploads/2026/08/SITREP_MVEBDB_085_070826_TK-2.pdf`) and `insp_gap_fallbacks` for 2026-08-05 (`https://insp.cd/sitrep-n083-mve-b_05-08-2026/`) and 2026-08-06 (`https://insp.cd/sitrep-n084-mvebdb-06-08-2026/`, the mis-parsed row).
- `data/spread-summaries/spread_summary.json` — DRC country record (`status active`, `last_confirmed_case_date 2026-08-07`) with INSP sitreps n°077–n°085 quoted day by day (the source of the 4,053/1,850, 4,120/1,887 and 4,209/1,916 reconciliations and of every daily new-case count used); Uganda record (`status ended`, last case 2026-06-21, declared over 28 July); the new health-zone records for Gombari, Bafwasende and Gety (5 August) and Aru's last confirmed case 2026-08-05.
- `data/context-summaries/context_summary.json` — the 22 July harmonisation footnote and WHO's 272-case / 174-death batch quantification; the recurring retrospective death attachments (27 July +11, 30 July +7, 2 August +9); the 3–6 August internal inconsistencies including 1,851 vs 1,850 and 15 vs 42 deaths; laboratory sample volumes and positivity; isolation occupancy 468 → 488 → 595; contact follow-up 75.3–83.7%; community-death shares 66.7–71.2%; North Kivu CFR 67.0–67.9%; the pay dispute as INSP's second-ranked challenge; Haut-Uélé's six decisions of 5 August.
- `data/npi-summaries/npi_summary.json` — national laboratory record (samples and positives by province and day to 7 August); alert management (1,141–1,641 alerts/day, validated suspected cases, community deaths); the Niania–Wamba movement closure and 21-day quarantine centre.
- `data/pharma-summaries/pharma_summary.json` — no licensed BDBV vaccine or therapeutic; PARTNERS 60 and EBO-PEP 41 participants; treatment-centre capacity and saturation.
- `data/web_research/other_findings_summary.json` — the WHO-vs-government cumulative-figure discrepancy (through 10 August); the 2–4× true-burden multiplier; contact-tracing denominator dispute and the 60–70%/80% split on cases outside monitored contacts; funding pledges, the US$242 million of 5 August and the 13%-of-pledges disbursement figure; falling hospital service use.
- `data/web_research/effectiveness_summary.json` — entry 0 (contact tracing, `not_working`, to 10 August); entry 3 and entry 14 (strike disruption and the pay episode, `not_working` / `mixed`, high confidence, to 6 August); entry 12 (deaths outside treatment centres, to 7 August); entry 9 (Ugandan containment, `working`, to 7 August); entries 15–17 (capacity expansion, screening scale-up, Ervebo repurposing, all `too_early`).
- `data/web_research/acceptance_summary.json`, `flexible_summary.json` — burial and post-mortem-swab resistance; and the modelling literature listed below.
- `data/raw/bdbv2026_mobility_data/README_bdbv2026_mobility_data.md`, `manifest.json` (`checked_at 2026-07-27`), `data/cross-border-movements/processed/cross_border__poe_passengers__static.csv` — 7 Uganda–DRC PoEs, 4,357 mean daily / 30,500 mean weekly passengers; snapshot dates confirming no current temporal signal.
- `data/processed/uganda/numerical_data_uganda_cases.csv`, `numerical_data_uganda_numerical_values.csv`, `numerical_data_uganda_metadata.json` — Uganda anchor 20 / 2 at 2026-07-28, last new case 2026-06-21.
- `reasoning/2026-08-04_numbers-forecast-full.md`, `forecasts/numbers/2026-08-04_full.csv` — prior.

**Modelling literature curated in-repo (`data/web_research/flexible_summary.json`), used for method and calibration:**
- Entry 4 — US CDC MMWR, 11 June 2026: branching-process R₀ **2.51 (IQI 2.27–2.82)**, four isolation scenarios, projections to 22 August 2026. `https://www.cdc.gov/mmwr/volumes/75/wr/mm7522e1.htm` (verified 2026-08-11). Used as the §5.7 external sanity check.
- Entry 37 — medRxiv, 30 July 2026: rolling-origin forecast evaluation on *this* outbreak; Gompertz saturating growth had the worst 80% coverage at every horizon and was excluded; recalibration was needed to reach 80% coverage; **21 days is the longest routine operational horizon supportable**. `https://doi.org/10.64898/2026.07.28.26359159`. Used to justify preferring the 21-day fit and widening the bands sharply at +3/+4 (23 and 30 days from anchor).
- Entry 38 — medRxiv, 30 July 2026: health-zone CFRs index surveillance and administrative reporting, not severity. `https://doi.org/10.64898/2026.07.28.26359162`.
- Entry 71 — Preprints.org, 3 August 2026: positivity/volume framework (5-percentage-point and 20% thresholds) requiring contextual corroboration before reading positivity as transmission. `https://doi.org/10.20944/preprints202608.0100.v1`.
- Entry 11 — medRxiv, 17 July 2026: "detection ceiling" argument that a flat case count with a rising death-to-case ratio is hard to reconcile with a genuine plateau. `https://doi.org/10.64898/2026.07.16.26358218`. Considered and *not* adopted as the central read this week, because the death-to-case ratio is now flat (κ 0.496–0.519 across all trailing windows) and laboratory volume is no longer falling; retained as upper-tail justification.
- Entry 24 — Boatemaa et al., *BMC Infect Dis*, 9 July 2026: historical BDBV CFR **25–51%**, corroborated by CDC MMWR at 25–50%. `https://doi.org/10.1186/s12879-026-13977-1`.
- Entry 1 — INRB Kinshasa on Virological.org, 9 July 2026: phylodynamic doubling time **11.7 days (95% HPD 6.8–17.5)** from 139 genomes to 23 June, with possible deceleration by early June. `https://virological.org/t/genomic-epidemiology-of-the-ongoing-2026-bundibugyo-virus-disease-outbreak-in-the-democratic-republic-of-the-congo/1045`. Consistent with the observed deceleration of the notification growth rate.

**Web (methods and epidemiological parameters only; no current-outbreak figures taken from the web). All verified 2026-08-11.**
- WHO Ebola Response Team, *Ebola Virus Disease in West Africa — The First 9 Months of the Epidemic and Forward Projections*, NEJM 2014 — mean incubation **11.4 days**; mean (±SD) serial interval **15.3 ± 9.3 days**, comparable to the generation time. Used to justify a **weekly** projection step (sub-generation-time) and a lagged rather than instantaneous death mapping. `https://pmc.ncbi.nlm.nih.gov/articles/PMC4235004/`
- Bah et al., *Clinical Presentation of Patients with Ebola Virus Disease in Conakry, Guinea*, NEJM 2014 — median onset-to-death **8 days (IQR 7–11)** in laboratory-confirmed cases. Used with the community-death share to set the 0.65 / 0.35 death-lag weights. `https://www.nejm.org/doi/full/10.1056/NEJMoa1411249`
- WHO, *Ebola disease* fact sheet — incubation 2–21 days; average Ebola CFR ~50%, range 25–90% across past outbreaks (not BDBV-specific). `https://www.who.int/news-room/fact-sheets/detail/ebola-disease`
- MacNeil et al., *Proportion of Deaths and Clinical Features in Bundibugyo Ebola Virus Infection, Uganda*, Emerg Infect Dis 16(12), 2010 — **17 deaths among 43 acute-specimen-confirmed cases = 40%**, against 50–90% for earlier EHF outbreaks. Lower part of the κ band. `https://wwwnc.cdc.gov/eid/article/16/12/10-0627_article`
- Kelly et al., *Projections of epidemic transmission and estimation of vaccination impact during an ongoing Ebola virus disease outbreak in Northeastern Democratic Republic of Congo, as of Feb. 25, 2019*, PLOS Negl Trop Dis 2019 — real-time ensemble of a stochastic branching-process simulation (dispersion **k = 0.3/0.5/0.7**, serial interval **gamma mean 14.5 d, SD 5 d**), a negative-binomial autoregression, Theil-Sen regression and Gott's rule; **percentile prediction intervals** (2.5th/97.5th of simulated size) at 1/2/4/8-week horizons; *"models consistently scored higher on shorter-term forecasts"*. This is the design template for the Monte-Carlo growth-plus-noise structure, the percentile-based intervals, and the widening of the bands with horizon. `https://journals.plos.org/plosntds/article?id=10.1371/journal.pntd.0007512`

---

## 11. Self-check

Run by the model script (`self-check: PASS`) and re-verified independently by `2026-08-11_numbers-forecast-full_validate.py` re-reading the written CSV (`VALIDATION PASS`):

- Header exactly `forecast_date,anchor_date,days_from_anchor,country,metric,type,horizon,horizon_date,median,lo50,hi50,lo90,hi90`; 32 rows, **16 per country**, no duplicate country × metric × type × horizon key.
- `lo90 ≤ lo50 ≤ median ≤ hi50 ≤ hi90` on all 32 rows; all values non-negative integers.
- Every `horizon_date` is a Sunday on/after forecast_date, and `days_from_anchor` equals `horizon_date − anchor_date` on every row.
- 90% and 50% interval widths **non-decreasing with the horizon** on every country × metric × type series. DRC 90% widths — cases new 771 → 795 → 987 → 1,202; cases cumulative 771 → 1,369 → 2,202 → 3,268; deaths new 321 → 371 → 472 → 580; deaths cumulative 321 → 625 → 1,023 → 1,531. Uganda widths are 2,2,2,2 (cases new), 2,3,4,4 (cases cumulative), 1,1,1,1 (deaths new), 1,1,1,2 (deaths cumulative); the one enforced bound is documented in §7.
- Cumulative ≥ anchor at **every quantile** on every cumulative row, and `cumulative median = anchor + running sum of the block-new medians` **exactly**, for both countries and both metrics (DRC cases 4,209 + 676 + 546 + 534 + 532 = 6,497; DRC deaths 1,916 + 357 + 280 + 281 + 279 = 3,113).
- Implied path-consistent cumulative CFR 44.8–51.1% (90%), median 46.6% → 48.0%, against an anchor of 45.5%, a fitted marginal ratio of 0.496–0.519 and a historical BDBV benchmark of 25–51%. Implied marginal deaths/cases per block 0.513–0.528.
- Every outbreak figure traces to an in-repo file (§10); every imported method or parameter carries a URL verified on 2026-08-11.
- **Where the data were too thin for a defensible forecast:** Uganda (no post-declaration surveillance series in the repo; hazard is a judgement, not an estimate — §7). Also noted and not modelled separately: Tshopo and Haut-Uélé, whose intermittent reporting means their contribution to the national total is carried by the national-level process rather than estimated province by province.
