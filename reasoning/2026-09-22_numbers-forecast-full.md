# Four-week-ahead numbers forecast — 2026 Bundibugyo virus disease outbreak (DR Congo, Uganda)

- **forecast_date:** 2026-09-22 (run context; Tuesday)
- **Output CSV:** `/home/user/Ebola-Forecast-Claude-all-data-Full/forecasts/numbers/2026-09-22_full.csv` (32 rows = 16 per country)
- **Evidence / diagnostics script:** `/home/user/Ebola-Forecast-Claude-all-data-Full/reasoning/2026-09-22_numbers-forecast-full_fit.py` — rebuilds both series from in-repo files only, reconciles the processed DRC CSV against the INSP SitRep narration, parses the provincial daily case splits and the INSP daily laboratory denominators, and writes `2026-09-22_numbers-forecast-full_frame.json`
- **Model script:** `/home/user/Ebola-Forecast-Claude-all-data-Full/reasoning/2026-09-22_numbers-forecast-full_model.py` — seed 20260922, 200,000 draws; prints `self-check: PASS`
- **Independent validator:** `/home/user/Ebola-Forecast-Claude-all-data-Full/reasoning/2026-09-22_numbers-forecast-full_validate.py` — re-reads the written CSV and re-derives both anchors, the anchor week and the horizon dates from the repository without importing the other two scripts; prints `VALIDATION PASS`
- **Basis:** reported **laboratory-confirmed** cases and **confirmed deaths** (deaths among confirmed cases). Suspected and probable cases, and suspected deaths, are excluded throughout.
- **Prior:** `reasoning/2026-09-15_numbers-forecast-full.md` and `forecasts/numbers/2026-09-15_full.csv`. Used as a prior only; §9 records how it scored and what changed.

This forecast covers reported **counts** only. It is not a forecast of curve-shape change, of geographic spillover, or of under-ascertainment.

**Headline: the national count fell 21% in the anchor week, and the two halves of that fall have opposite evidential standing.** Anchor-aligned 7-day blocks now read **584, 548, 546, 651, 569, 527, 563, 596, 472** — after eight weeks inside 527–651 the series broke downward for the first time. Underneath it the North Kivu surge reversed completely (**261 → 133**, ×0.51) *and the laboratory denominators corroborate it*: North Kivu's positivity **halved, 24.4% → 12.2%, on 6.8% more testing**, with safe-burial swab coverage at **95–100%** all week. Ituri, by contrast, held flat at **298** — but on **38.8% fewer samples** (305.8 → 187.3 per day) with positivity **up 8.6 points, 14.2% → 22.7%**. On the Chiu & Ndeffo-Mbah positivity/case-rate index Ituri's underlying signal **rose 25.8%** while its reported count moved −1.6%. The same signature is in the deaths: community post-mortem confirmations fell **30.0 → 19.6 per day (−34.8%)** while intra-treatment-centre deaths — which need no community swab — **rose 11.25 → 12.43 per day (+10.5%)**. So roughly half the drop is a real retreat in North Kivu and roughly half is Ituri ascertainment. The central path is therefore **flat, not falling**: weekly-equivalent medians **469, 464, 459, 455** against 472 observed, with wide bands in both directions because a curve whose fall is half real and half artefactual can resolve either way.

---

## 1. Countries in scope

| Country | Status at forecast_date | Included? | Basis (in-repo) |
|---|---|---|---|
| **DR Congo** | **Active.** `status: active`, `last_confirmed_case_date: 2026-09-19`. **Seven** affected provinces and, since **Dungu (Haut-Uélé) was added on 18 September**, **63 of 167 health zones (37.7%)** with 246 of 3,104 health areas (7.9%): Ituri 28/36, North Kivu 16/34, Haut-Uélé 7/13, Tshopo 7/23, Bas-Uélé 3/11, South Kivu 1/34, Sud Ubangi 1/16. Ituri's share of cumulative cases fell 78.0% → **77.1%** across 12–19 September. INSP describes transmission as sustained in Ituri, North Kivu and Haut-Uélé and as **rebounding in Tshopo**. | **Yes** | `data/spread-summaries/spread_summary.json` (DRC country record, INSP SitReps n°100–n°128, WHO ESR 18) |
| **Uganda** | **Closed.** `status: ended`, `last_confirmed_case_date: 2026-06-21` — **93 days** before forecast_date. MoH declared the outbreak over 28 July 2026. The newest clean in-repo statement is **WHO external situation report 17, data as of 6 September 2026**: status ended, no new confirmed case or death in the last seven days, totals unchanged at 20 confirmed cases / 2 confirmed deaths. The dashboard mirror is stamped "Updated **56** days ago". | **Yes, as a closed chain with a live re-importation hazard** | `data/spread-summaries/spread_summary.json` (Uganda record); `data/processed/uganda/*.csv` and `numerical_data_uganda_metadata.json` |

Uganda is retained because the launching brief asks for it and because a re-importation would appear in Uganda's *reported confirmed* series inside the horizon; WHO continues to assess the risk of spread to countries sharing land borders with the DRC as **high**. Its medians are 0 new cases and 0 new deaths at every horizon, with non-zero upper bounds (§7). **On a strict "active/ongoing transmission" test Uganda drops out** — that judgement is recorded rather than buried, and it is unchanged from the last four runs.

Excluded: **France** and **Germany** (imported / medevac cases in high-level isolation, no autochthonous transmission; `spread_summary.json` records France `ended 2026-06-24`). **South Kivu** stays inside the DRC national total but WHO ESR 18 states that *"no recent transmission is evident in Sud-Kivu, which is the only one of the seven affected provinces without active transmission"*; it notified zero confirmed cases in every day of the anchor week and its last confirmed case was 29 May. **Sud Ubangi** is inside the DRC total and inside the "other provinces" component; it is one imported case plus two community deaths whose INRB results were still awaited on 18 September — not a separate country.

---

## 2. Anchors

| Country | anchor_date | Cum. confirmed cases | Cum. confirmed deaths | Cum. CFR |
|---|---|---|---|---|
| **DRC** | **2026-09-19** (Saturday) | **7,672** | **3,699** | **48.21%** |
| **Uganda** | **2026-07-28** (Tuesday) | **20** | **2** | 10.0% |

### 2.1 DRC provenance, and why the anchor is one day past the processed CSV

`data/processed/DRC_numerical_data_daily.csv` holds **119 usable report-days, 2026-05-14 → 2026-09-18, with no non-monotone pair**, and **44 consecutive daily report-days** run up to its tail (the last gap was 2026-08-04 → 2026-08-06, six weeks back), so every window used below is gap-free. `DRC_numerical_data_daily_metadata.json` shows the GitHub mirror `INRB-UMIE/BDBV2026-Data` supplying rows through **2026-09-16 (7,475 / 3,605)** from `https://raw.githubusercontent.com/INRB-UMIE/BDBV2026-Data/main/data/insp_sitrep/processed/`, with the last two CSV days from the INSP fallback parser — **2026-09-17**, SitRep **n°126** (`https://insp.cd/sitrep-n126-mvebdb-17-09-2026/`) and **2026-09-18**, SitRep **n°127** (`https://insp.cd/sitrep-n127-mvebdb-18-09-2026/`, PDF `SitRep_MVEBDB_127_18_09_2026.pdf`). The fallback again parsed `national_cumulative_recovered_cases: "7"` for 17 September, a plain mis-parse that the delivered CSV correctly leaves blank and that is not used here.

**The narration in `spread_summary.json` carries one day more than the numerical CSV**, and that day is used as the anchor: **INSP situation report n°128 for the reporting day of 19 September 2026 — 7,672 cumulative confirmed cases and 3,699 confirmed deaths (case fatality 48.2%)**, with 58 new confirmed cases notified in Ituri (38), North Kivu (14), Haut-Uélé (5) and Tshopo (1), including 13 community deaths confirmed by post-mortem swab and 10 confirmed intra-CTE deaths. It closes exactly on the CSV tail, which is why it is safe to use:

- cases: **7,614 + 58 = 7,672**, and the four provincial figures sum to **38 + 14 + 5 + 1 = 58**;
- deaths: **3,676 + 13 + 10 = 3,699**.

The validator re-derives both identities from the repository independently. Using the CSV tail instead (2026-09-18, 7,614 / 3,676, a 9-day +1 block) moves the +1 median cumulative from 8,208 to 8,217 — **9 cases, 0.1%** — so nothing in this forecast turns on the choice; the newer day is preferred because it is one more day of data and because a Saturday anchor keeps the +1 block at 8 days.

**All fourteen of the last report-days reconcile to the unit against the INSP narration** (`..._fit.py` prints the table; `mismatches in last 14 days: 0`):

| data day | sitrep | cum cases | cum deaths | Δ cases | INSP narrated new cases | Δ deaths | community + intra-CTE |
|---|---|---|---|---|---|---|---|
| 2026-09-12 | n°121 | 7,200 | 3,475 | 87 | **87** | 38 | 28 + 10 = **38** |
| 2026-09-13 | n°122 | 7,258 | 3,510 | 58 | **58** | 35 | 23 + 12 = **35** |
| 2026-09-14 | n°123 | 7,345 | 3,545 | 87 | **87** | 35 | 26 + 9 = **35** |
| 2026-09-15 | n°124 | 7,404 | 3,577 | 59 | **59** | 32 | 16 + 16 = **32** |
| 2026-09-16 | n°125 | 7,475 | 3,605 | 71 | **71** | 28 | 18 + 10 = **28** |
| 2026-09-17 | n°126 | 7,541 | 3,639 | 66 | **66** | 34 | 16 + 18 = **34** |
| 2026-09-18 | n°127 | 7,614 | 3,676 | 73 | **73** | 37 | 25 + 12 = **37** |
| **2026-09-19 (n°128, anchor)** | n°128 | **7,672** | **3,699** | **58** | **58** | **23** | 13 + 10 = **23** |

**Independent corroboration.** (i) **WHO external situation report 18, data as of 13 September 2026**, records **7,258 cumulative confirmed cases and 3,510 confirmed deaths** — exactly the CSV row for 13 September — with "a further 572 confirmed cases and 284 confirmed deaths since report 17", and 7,258 − 572 = 6,686, which is precisely the CSV row for 6 September. (ii) `other_findings_summary.json` entry 47 records AP copy in PBS News (19 September) and TimesLIVE (20 September), Al Jazeera (20 September) and Xinhua copy in The Peninsula Qatar (20 September) all carrying **7,541 confirmed cases / 3,639 deaths / 1,823 recoveries** — the CSV row for 17 September — while date-stamping it two days apart from each other. **The national bulletin, not the wire, is the authority**, which is why the anchor is INSP n°128.

### 2.2 Uganda provenance

`data/processed/uganda/numerical_data_uganda_numerical_values.csv`, row `2026-07-28`: `cumulative_confirmed_cases 20`, `cumulative_deaths 2`, `active_contacts_under_follow_up 0`, `contacts_completed_21_day_follow_up 821` of `contacts_listed_all_time 831`, `recoveries 18`, `current_admissions 0`, `imported_cases 15`, `local_cases 5`, `total_persons_tested 3,525`. `numerical_data_uganda_metadata.json` gives `dashboard_as_of_date 2026-07-28` with `dashboard_updated_relative "Updated 56 days ago"` — i.e. the mirror was checked on forecast_date and the dashboard has not moved. `numerical_data_uganda_cases.csv` shows the last new confirmed case on **2026-06-21** (19 → 20) and 37 subsequent reported days of zero; **13.3 weeks** of zeros to forecast_date. WHO's 21 cases / 3 deaths includes one probable case and death; on the confirmed basis the anchor is **20 / 2**.

---

## 3. Horizons

Week-endings for this outbreak are **Sundays**, verified in-repo: every WHO weekly external situation report parsed out of `spread_summary.json` carries a Sunday "data as of" date — ESR 11 **26 July**, 12 **2 August**, 13 **9 August**, 14 **16 August**, 15 **23 August**, 17 **6 September**, 18 **13 September**, all Sundays (`..._fit.py` prints the weekday); and ESR 18's increment of 572 cases over report 17 is exactly one Sunday week on this reconstruction (7,258 − 6,686 = 572). The next four Sunday week-endings **on or after** forecast_date 2026-09-22 (2026-09-20 falls before it and is therefore not a horizon):

| horizon | horizon_date | weekday | DRC days_from_anchor | block length | Uganda days_from_anchor |
|---|---|---|---|---|---|
| +1 | 2026-09-27 | Sunday | 8 | **8 days** | 61 |
| +2 | 2026-10-04 | Sunday | 15 | 7 days | 68 |
| +3 | 2026-10-11 | Sunday | 22 | 7 days | 75 |
| +4 | 2026-10-18 | Sunday | 29 | 7 days | 82 |

`+0` is the anchor date, so `cumulative = anchor + running sum of the block-new medians` holds exactly for both countries and both metrics (enforced in the model and re-checked by the validator). **The DRC anchor is a Saturday, so the +1 block is 8 days, not 7.** Every rate quoted below is a *weekly-equivalent* rate, and the +1 `new` row is an 8-day increment (weekly equivalent 536 ÷ 8/7 = **469**, i.e. −0.6% on the anchor week; the validator prints this). Blocks +2…+4 are clean 7-day Sunday weeks. Saturday's day-of-week multiplier over the last 35 days is 0.973, essentially neutral, so no anchor-day truncation correction is applied.

---

## 4. Reporting artefacts identified, and how each is handled

1. **The Ituri sampling collapse — the dominant artefact of this run.** Ituri's daily laboratory throughput fell from **305.8 samples/day (7–10 September) to 187.3 (13–19 September), −38.8%**, while its positivity rose **14.15% → 22.73%, +8.58 points**. Under the in-repo threshold framework (`flexible_summary.json` entry 71, Preprints.org, 3 August 2026, `https://doi.org/10.20944/preprints202608.0100.v1`: a 5-percentage-point positivity change or a 20% volume change is required before positivity may be read as transmission) Ituri crosses **both** thresholds in opposite directions, which is the signature of a *detection-limited* count rather than a falling epidemic. The cause is visible in the operational record: "gaps in body swabbing persisting because of community resistance and shortages of supplies and teams" (13 September), **nine bodies left unswabbed at Mandima for want of inputs and teams** (13 September), 54 of 65 bodies swabbed (83.1%) on 13 September, **only half the province's intercepted bodies swabbed on 14 September**, a body at the Uguro control point validated as an alert but not swabbed, and only 17 of 33 reported ambulance movements completed on 18 September. → Modelled as a **one-sided ascertainment-recovery process on the Ituri component only**, P = **0.30 per block** of a U(1.03, 1.22) uplift, never given back, because it is a level shift in reporting rather than a transient.
2. **The same artefact in the death series.** Across the anchor week INSP's split of confirmed deaths is **137 community post-mortem swabs and 87 intra-CTE deaths = 224** (community share 61.2%), against **120 and 45 over the four narrated days of the preceding week** (72.7%). Per day that is community **30.0 → 19.6 (−34.8%)** and intra-CTE **11.25 → 12.43 (+10.5%)**. **Deaths inside treatment centres, which require no community swab, went up.** The whole of the death decline sits in the component that depends on community sampling. → Handled by deriving deaths from cases, so the ascertainment uplift carries into deaths, plus a widened κ walk.
3. **The 22 July 2026 provincial-database harmonisation.** `context_summary.json`: INSP integrated the harmonised Ituri and North Kivu provincial databases, raising cumulative confirmed cases 2,536 → 2,905 and confirmed deaths 1,033 → 1,269 in a single day, footnoting that the increases *"do not reflect only the notifications of the last 24 hours"*; WHO quantified the batch component as **272 cases and 174 deaths**. → Removed from every trend fit ("organic"). The anchor keeps the full reported 7,672 / 3,699, because the forecast target is the reported series.
4. **A still-unreleased reconciliation block.** Ituri treatment-centre deaths carried as "to be allocated" by health zone grew **345 (1 Sep) → 354 (3) → 361 (4) → 366 (5) → 387 (7) → 408 (8 Sep)** (`context_summary.json` entry 17) and the repository records no later figure, so it has not been cleared. **Nine weeks have now passed since the last batch integration.** → Modelled as a recurring **stochastic lump**, P = **0.14 per week**, size lognormal median **85**, log-sd 0.85, death share U(0.45, 0.75), plus a **death-only** harmonisation P = 0.15 per week, lognormal median 12. Strictly one-sided upward.
5. **Work stoppages, now in three provinces.** The **entire Ebola response in the Damas health zone (Djugu, Ituri) was suspended from Monday 13 September** — the first day of the anchor week — by doctors, nurses, hygienists and community health workers demanding three months of unpaid risk bonuses and a regular PPE supply, halting *patient care, contact tracing, safe and dignified burials and prevention awareness*; the repository records no resumption (`effectiveness_summary.json` entry 54, Radio Okapi and Congo Quotidien, both 14 September 2026, `direction: not_working`). A **doctors' "dry strike" began in Sud-Ubangi on 16 September** over payroll and status, suspending all activities in several health zones of the province that had just entered the outbreak, with two of the striking doctors themselves in quarantine after handling an Ebola patient's remains (entry 73, Radio Okapi 17 September). National contact follow-up **collapsed twice in the week for reporting-completeness reasons** — 78.6% on 13 September (from 88.0%) attributed to weak completeness in several North Kivu and Haut-Uélé health zones, and 79.9% on 19 September (from 87.8%) again explicitly attributed to a fall in reporting completeness. → Modelled as a **suppression** event, P = **0.24 per block**, multiplier U(0.76, 0.96) on that block's notifications, with U(0.25, 0.75) of the suppressed count returning in the following block.
6. **An upside artefact: laboratory capacity far above current use.** WHO (ESR 18, 13 September) records diagnostic capacity up from two laboratories at onset to **26 active laboratories** (10 open RT-PCR, 16 RadiOne near-point-of-care) with combined capacity of **more than 4,700 samples per day**, and new capacity in **Butembo health zone through the activation of a Ugandan mobile laboratory**. Actual national use in the anchor week was **≈376 samples/day** (Ituri 187.3 + North Kivu 156.4 + Haut-Uélé 22.4 + Tshopo 6.9 + Bas-Uélé 3.9), i.e. **8% of stated capacity**. Case-management capacity is **49 treatment centres/units with 1,390 active beds** at 66.3% national occupancy. Nothing physical prevents Ituri sampling from returning to 300/day. → This is the evidential basis for the ascertainment-recovery process in (1).
7. **Right-truncation at the anchor day.** The anchor day is itself narrated (n°128) with a complete provincial split and a laboratory line (Ituri 151 samples/38 positive, North Kivu 116/14, Haut-Uélé 19/5, Tshopo 4/1, Bas-Uélé 2/0), so it is not a partial day. Its own case count (58) equals the week's lowest, which is why the level uncertainty on each component is set from the *week*, not the day.
8. **Day-of-week effects.** Over the last 35 days the notified-case multipliers are Mon 1.027, Tue 0.947, Wed 1.091, Thu 1.011, Fri 1.065, Sat 0.973, **Sun 0.886**. All block estimators in §5 are 7-day windows and therefore day-of-week balanced by construction.
9. **Persistent internal inconsistencies** (widen the intervals, not correctable). The national contact denominator swings **27,905 → 35,158 → 32,094 → 29,873 → 31,902 → 30,541 → 32,958** across the seven days of the anchor week; Ituri's own contact denominator moves 14,346 → 20,930 → 15,682 → 14,861 → 17,365; Sud Ubangi is stuck at 41.0% (16/39) for four days and then jumps to 100% (42/42); `other_findings_summary.json` entry 47 records the same three numbers date-stamped two days apart by different wires; entry 59 records WHO, MSF and the UN humanitarian coordinator publishing incompatible characterisations of the trajectory within six days (§6).
10. **The 6 September provincial split is still missing** (SitRep n°115 is absent from the narration). It affects only the *comparison* week to 12 September, whose provincial totals are therefore part-imputed (§5.3). **The anchor week is complete**: all seven days are narrated and the provincial figures sum to 472 exactly, matching the national block.

---

## 5. DRC — the growth read, with arithmetic

All figures come from `2026-09-22_numbers-forecast-full_fit.py` on the reconciled series, with the 22 July lump removed and the old multi-day gaps spread evenly ("organic").

### 5.1 Anchor-aligned 7-day blocks — the primary estimator

Because the anchor is a Saturday, the primary estimator is the sequence of non-overlapping 7-day blocks ending at the anchor. Each is day-of-week balanced, so the comparison is clean.

| Block ending | Organic new cases | Organic new deaths | case ratio | κ = D/C |
|---|---|---|---|---|
| 2026-07-25 | 584 | 301 | — | 0.515 |
| 2026-08-01 | 548 | 252 | 0.938 | 0.460 |
| 2026-08-08 | 546 | 303 | 0.996 | 0.555 |
| 2026-08-15 | 651 | 365 | 1.192 | 0.561 |
| 2026-08-22 | 569 | 317 | 0.874 | 0.557 |
| 2026-08-29 | 527 | 269 | 0.926 | 0.510 |
| 2026-09-05 | 563 | 264 | 1.068 | 0.469 |
| 2026-09-12 | 596 | 300 | 1.059 | 0.503 |
| **2026-09-19 (anchor)** | **472** | **224** | **0.792** | **0.475** |

`sd(log weekly case ratio) = 0.1700` over the nine ratios (it was 0.1053 before this week). Mean log ratio over the **last week = −0.2333 (×0.792)**, **last two weeks = −0.0882 (×0.916)**, **last three weeks = −0.0367 (×0.964)**, **last four weeks = −0.0467 (×0.954)**.

Day-of-week-balanced log-linear fits ending at the anchor:

| window | cases r/wk | fitted weekly level | deaths r/wk | deaths level |
|---|---|---|---|---|
| last 5 blocks | **−0.0251** | **517** | −0.0585 | 243 |
| last 6 blocks | **−0.0401** | **507** | −0.0750 | 237 |
| last 8 blocks | −0.0133 | 532 | −0.0239 | 261 |
| last 10 blocks | +0.0068 | 561 | −0.0027 | 276 |

**Read.** ×0.792 is the largest single-week fall this outbreak has recorded — bigger than the previous record of ×0.874 — and it is the first week outside the 527–651 plateau in nine. But the smoothed estimators do not see a collapse: the five- and six-block log-linear fits put the *current level* at **507–517**, above the observed 472, with a slope of only **−2.5 to −4.0% per week**. That gap between the raw block (472) and the fitted level (507–517) is exactly the size of the Ituri ascertainment shortfall identified in §5.2, and it is why the central path is set flat rather than declining.

### 5.2 The denominator test splits the week in two

Applied province by province to the INSP daily laboratory record parsed out of `npi_summary.json` and `context_summary.json`:

| Province | 7–10 Sep (only days published for the week to 12 Sep) | **13–19 Sep (anchor week, all 7 days)** | volume change | positivity change |
|---|---|---|---|---|
| **Ituri** | 173 / 1,223 = **14.15%**, 305.8 samples/day | 298 / 1,311 = **22.73%**, 187.3/day | **−38.8%** | **+8.58 pp** |
| **North Kivu** | 143 / 586 = **24.40%**, 146.5/day | 133 / 1,095 = **12.15%**, 156.4/day | **+6.8%** | **−12.25 pp** |
| **Haut-Uélé** | 17 / 279 = 6.09%, 69.8/day *(unusable: one 236-sample campaign day on 10 Sep)* | 28 / 157 = **17.83%**, 22.4/day | — | — |
| **Tshopo** | 2 / 41 = 4.88%, 10.2/day | 11 / 48 = **22.92%**, 6.9/day | small numbers | small numbers |

- **North Kivu crosses the positivity threshold and not the volume threshold, in the falling direction.** Positivity halved while testing rose 6.8%. And it is not a swabbing failure: North Kivu's safe-and-dignified-burial pillar swabbed **51/56, 58/58 (100%), 56/56 (100%), 60/61 (98.4%), 42/44 (95.5%)** of bodies across 13–18 September, with a single refusal recorded at Katwa on 17 September. **North Kivu's fall is real.**
- **Ituri crosses both thresholds in opposite directions**, which under the same framework is not readable as a fall in transmission. **Ituri's flat count is detection-limited.**

**The ascertainment index.** Chiu & Ndeffo-Mbah (*PLoS Comput Biol* 2021;17(9):e1009374, `https://doi.org/10.1371/journal.pcbi.1009374`) find that undiagnosed infectious prevalence is proportional to a **weighted geometric mean of test positivity and the reported case rate**, `I_U ∝ [P₊]^n · [C₊]^(1−n)` with a posterior median for n of **½**, i.e. `I_U ∝ √(P₊ · C₊)`. Applied here as a diagnostic (not as a forecast target — the target is the reported series):

- **Ituri:** √(0.1415 × 43.25) = 2.473 → √(0.2273 × 42.57) = 3.111, **+25.8%**, while reported cases/day moved **−1.6%**.
- **North Kivu:** √(0.2440 × 35.75) = 2.954 → √(0.1215 × 19.00) = 1.519, **−48.6%**, against a reported **−46.9%** — the index and the count agree almost exactly.

So the index says North Kivu's reported fall is the whole story there, and that Ituri is reporting roughly a quarter less than its own laboratory signal implies.

### 5.3 Provincial decomposition — the surge reversed

| Province | week to 22 Aug | week to 29 Aug | week to 5 Sep | week to 12 Sep | **week to 19 Sep (anchor)** | week-on-week | 3-week net (log/wk) |
|---|---|---|---|---|---|---|---|
| Ituri | 413 | 365 | 354 | 298.2 | **298** | −0.1% | **−0.0676** |
| North Kivu | 118 | 114 | 172 | 261.1 | **133** | **−49.1%** | **+0.0514** |
| Haut-Uélé | 34 | 43 | 33 | 28.7 | **28** | −2.4% | −0.1432 |
| Tshopo | 1 | 4 | 3 | 6 | **11** | +83% | — |
| Bas-Uélé | 1 | 1 | 1 | 1 | **2** | — | — |
| Sud Ubangi | 0 | 0 | 0 | 1 | **0** | — | — |
| **total** | **567** | **527** | **563** | **596** | **472** | **−20.8%** | — |

The week to 12 September is part-imputed: SitRep n°115 is missing, so that day's 82 confirmed cases are allocated by the mean provincial share of 5 September (Ituri 49 / NK 31 / HU 2) and 7 September (41 / 27 / 3), giving Ituri 48.2, North Kivu 31.1, Haut-Uélé 2.7. **The anchor week needs no imputation**: all seven SitReps (n°122–n°128) narrate a provincial split and the seven splits sum to 472 exactly, matching the national block (`..._fit.py` prints `provincial-sum mismatches in that window: 0` over the last 21 report-days).

**North Kivu's four weekly log ratios are −0.0345, +0.4113, +0.4174, −0.6748.** Two weeks at +0.41 followed by one at −0.67. Compounded over the three weeks the province has grown **+5.1% a week**, which is the only stable statement the data support. The prior run bet that +0.41 was a regime; it was a spike. **The lesson taken here is not to replace one extrapolated provincial rate with its mirror image: North Kivu's central rate is set at +0.02/week — close to flat, well below the three-week net and far above the one-week collapse — with a standard deviation of 0.32, the widest of any component.**

**WHO's independent 21-day grid is one week stale and points the other way**, which is recorded rather than smoothed over. ESR 18 (data as of 13 September) reports 1,674 confirmed cases in 24 August–13 September against 1,782 in the preceding 21 days (**−6.1%**) — Ituri 1,338 → 1,004 (−25.0%), Haut-Uélé 120 → 100 (−16.7%), **North Kivu 314 → 553 (+76.1%)**, Tshopo 8 → 13, Bas-Uélé 2 → 3 — and describes North Kivu as *"experiencing a sharp and sustained increase, reaching its highest incidence since the start of the outbreak"*, with Butembo 51 → 101, Beni 53 → 111 and Musienene 27 → 46. Inside Ituri the same report has Rwampara **258 → 106 (−58.9%)**, Nizi 210 → 120 (−42.9%), Nia-Nia 89 → 46 (−48.3%) and Bunia 384 → 285 (−25.8%) falling, against Komanda **22 → 76 (+245%)**, Mangala 92 → 116, Lita 56 → 65 and Mongbwalu 50 → 61 rising. Ituri is not one epidemic either.

This is what motivates the model structure. Chowell, Tariq & Hyman's sub-epidemic wave framework (**BMC Medicine 2019;17:164**, `https://doi.org/10.1186/s12916-019-1406-6`) is built on the premise that observed coarse-scale incidence decomposes into overlapping sub-epidemics at finer scales, and on 2018–19 DRC Ebola data it outperformed simpler single-curve growth models on both mean interval score and 95% prediction-interval coverage.

### 5.4 Central projection

Damped-rate sub-epidemic model. Each component *p* has a weekly notification rate ρ_p that evolves as `ρ_p → ρ_p·e^{r_p Δ}` over a block of Δ weeks, contributing `ρ_p·(e^{r_p Δ}−1)/r_p` cases, with `r_p → r_p·φ_p^Δ` so each component's growth rate decays geometrically toward zero. Monte-Carlo structure and percentile prediction intervals follow **Worden L, Wannier R, Hoff NA, et al., *PLoS Negl Trop Dis* 2019;13(8):e0007512**; parameter uncertainty is propagated by ensemble simulation in the sense of **Chowell G, *Infect Dis Model* 2017;2(3):379–398**. The damped-rate rather than saturating choice follows **Roosa K, Tariq A, Yan P, Hyman JM, Chowell G, *J R Soc Interface* 2020;17(169):20200447** (`https://doi.org/10.1098/rsif.2020.0447`), whose 29 weekly 1-to-4-week-ahead forecasts of the 2019 DRC Ebola outbreak produced 95% prediction-interval coverage of **68.8–100% in the incline phase, 37.5–65.0% in oscillating phase I, 0.0–100% in oscillating phase II and 55.6–80.6% in the decline phase**, with logistic and Richards models at **0.0%** coverage in oscillating phase II. **A curve that has gone eight weeks flat, then −21% in one week, with its largest component detection-limited, is an oscillating phase by that taxonomy. That is the single strongest argument for the wide bands below.**

Parameters (all in `..._model.py`):

| Component | anchor rate λ₀ (per week) | level log-sd | central r (per week) | component r sd | truncation | φ (per week) | φ sd | process sd |
|---|---|---|---|---|---|---|---|---|
| **Ituri** | 298.0 | 0.105 | **−0.030** (×0.970) | 0.165 | [−0.55, +0.34] | 0.92 | 0.09 | 0.080 |
| **North Kivu** | 133.0 | 0.175 | **+0.020** (×1.020) | 0.320 | [−0.62, +0.58] | 0.85 | 0.12 | 0.150 |
| **Haut-Uélé** | 28.0 | 0.220 | **−0.030** | 0.250 | [−0.80, +0.70] | 0.90 | 0.15 | 0.220 |
| **Tshopo** | 11.0 | 0.300 | **+0.100** | 0.330 | [−0.85, +0.85] | 0.85 | 0.16 | 0.280 |
| **Bas-Uélé + South Kivu + Sud Ubangi** | 2.5 | 0.350 | **+0.080** | 0.400 | [−0.95, +0.95] | 0.90 | 0.16 | 0.300 |

plus a **common national rate shock ε ~ N(0, 0.140) per week added to every component** (so the components stay positively coupled through national response capacity, financing, security and reporting policy) and a common national process-noise factor of log-sd 0.098 per block, plus the artefact processes of §4.

**Why these central rates.**
- **Ituri −0.03/week.** The four observed weekly log ratios are −0.124, −0.031, −0.172, −0.001; the three-week net is −0.0676/week. Left alone that would project a continuing decline. But the last week's flat came on **38.8% less testing**, the Chiu index put the underlying signal **+25.8%**, the five- and six-block log-linear fits put the current *level* at 507–517 against a raw 472, and treatment-centre admissions in Ituri are still running **72–102 a day** against 1,015 beds. Against that, Ituri's genuine indicators are improving — ring opening recovered to **36.8% → 61.9% → 70.7% → 61% → 62%** across 14–19 September from 25–42% the week before, hospitalisations fell **485 → 461 → 442 → 430 → 434 → 439** and four of its biggest health zones halved over 21 days. The central rate is therefore set close to flat and slightly negative, with the recovery upside carried by the one-sided process in §4.1 rather than by the rate.
- **North Kivu +0.02/week, φ = 0.85.** §5.3. The three-week net is +0.0514/week and the last week is −0.6748; +0.02 sits between them, much nearer the collapse than the surge. The truncation [−0.62, +0.58] keeps both a repeat of the collapse and a repeat of the surge alive, and the 0.32 rate sd means the province contributes most of the national band width.
- **Haut-Uélé −0.03/week.** 43 → 33 → 28.7 → 28 is a decelerating decline (WHO: "sustained but declined from its August peak", −16.7% over 21 days), but a **new health zone, Dungu, was affected on 18 September**, and positivity rose to 17.8% on only 22 samples/day. The wide sd of 0.250 is the honest representation.
- **Tshopo +0.10/week.** 4 → 3 → 6 → 11, with INSP describing a **"rebound in Tshopo"** on 17 and 18 September, positivity at 22.9%, the 30th confirmed case buried at the Rekapi morgue and **a confirmed case who escaped the treatment centre still at home** on 17 and 19 September with refusals persisting. Small numbers; the sd of 0.330 dominates.
- **Other +0.08/week.** Bas-Uélé notified 2 in the anchor week with no treatment or transit centre and no ambulance in the province and 7 patients isolated at Ganga; Sud Ubangi notified none but had **two community deaths whose INRB samples were still awaited on 18 September** while its doctors were on strike. Single digits; the sd of 0.400 dominates the central rate.

**Resulting central path.** The deterministic mixture gives block totals **536, 464, 459, 455** (weekly-equivalents **469, 464, 459, 455** — −0.6%, −1.2%, −1.0%, −0.9% per week, a flat path with a slow drift down). Component composition:

| block | Ituri | North Kivu | Haut-Uélé | Tshopo | other | total (wk-eq) | NK share |
|---|---|---|---|---|---|---|---|
| anchor week | 298 | 133 | 28 | 11 | 2 | 472 | 28.2% |
| +1 (27 Sep) | 293 | 135 | 28 | 12 | 3 | 469 | 28.7% |
| +2 (4 Oct) | 284 | 137 | 27 | 13 | 3 | 464 | 29.6% |
| +3 (11 Oct) | 277 | 139 | 26 | 14 | 3 | 459 | 30.4% |
| +4 (18 Oct) | 270 | 141 | 25 | 15 | 3 | 455 | 31.0% |

**The structural bet is stated plainly: the reported national count stays close to 460–470 a week, because Ituri's genuine decline and North Kivu's genuine retreat are offset by the recovery of Ituri sampling and by Tshopo and the smaller provinces.** If instead Ituri sampling stays depressed *and* North Kivu keeps falling, the path runs at the bottom of the band (§5.7, "NK repeats −0.675/wk, Ituri flat": 9,261 at +4 against a median of 9,586); if Ituri sampling is fully restored, the "+26% Chiu index" scenario gives 9,946 at +4, inside the 50% band.

**Median re-centring (a methodological note, because it changes the numbers).** Block incidence `(e^{rΔ}−1)/r` is convex in the growth rate, and φ enters convexly too, so the *ensemble median* of a five-component mixture with independent rate draws sits above the mixture evaluated at the median rates — by 3.1% at +1 and 18.2% at +4 in this parameterisation. Left alone that would make the reported median express the convexity of the parameterisation rather than the central epidemiological judgement, and would produce a **rising** median path under a structure that is explicitly damped. The ensemble is therefore re-centred by one multiplicative factor per block and per metric — cases **0.9698, 0.9272, 0.8915, 0.8458**; deaths **0.9532, 0.9172, 0.8783, 0.8345** — so that the simulated median reproduces the deterministic central mixture exactly. This is a **location shift only**: relative band widths, the one-sided artefact skew and the implied κ on the median path are unchanged. The factors are printed by the model script.

**Median reported new cases:** **536 (8 days), 464, 459, 455.** **Median reported cumulative cases:** 8,208 → 8,672 → 9,131 → **9,586** (1.25× the anchor by 18 October).

### 5.5 Deaths and the CFR

Deaths lag cases only a little in this outbreak because most fatal cases are ascertained at or after death: across the anchor week INSP's split of confirmed deaths is **137 community post-mortem swabs and 87 intra-CTE deaths (community share 61.2%)**. New deaths in block *w* are therefore modelled as **κ_w·Δ·(0.65·c_w + 0.35·c_{w−1})** in weekly-equivalent case rates, plus the death share of any lump. The clinical parameters behind the weights: median onset-to-death **8 days (IQR 7–11)** in laboratory-confirmed EVD (Bah EI, et al., *NEJM* 2014), sub-generation-time against a **mean serial interval of 15.3 ± 9.3 days** equal to the estimated mean generation time (WHO Ebola Response Team, *NEJM* 2014;371(16):1481–95, `https://www.nejm.org/doi/full/10.1056/NEJMoa1411100`), with a BDBV-specific incubation of **6–7 days** (Hoenen T, *npj Viruses* 2026;4:28, `https://doi.org/10.1038/s44298-026-00204-6`). Together these make a mostly-contemporaneous weekly mapping legitimate.

**The observed κ.** Trailing: 7-day **0.4746**, 14-day 0.4906, 21-day 0.4831, 28-day 0.4898, 35-day 0.5039. Block by block: 0.460 (1 Aug), 0.555 (8 Aug), 0.561 (15 Aug), 0.557 (22 Aug), 0.510 (29 Aug), 0.469 (5 Sep), 0.503 (12 Sep), **0.475 (19 Sep)**. **κ is flat around 0.48–0.49 and has been for a month**; the anchor week's 0.475 is at the low end but inside the observed range.

**A province-weighted marginal κ**, because the case mix is still rotating. The relative weight comes from the in-repo record: `context_summary.json` (North Kivu health-system record) gives North Kivu's confirmed-case fatality at **62.2% on 13 September 2026 against a national 48.4%** (and 63.7% on 9 September, 63.1% on 10 September, against Ituri 45.4–45.6% in the same series). Ratio 62.2 / 45.5 = **1.367**. The *level* is pinned so that the mixture reproduces the anchor week exactly:

`298·x + 133·1.367x + 28·0.95x + 13·1.07x = 224` → `298x + 181.8x + 26.6x + 13.9x = 520.3x = 224` → `x = 0.4305`

giving **κ_Ituri = 0.431, κ_NK = 0.588, κ_Haut-Uélé = 0.409, κ_other = 0.461**, and a mixture κ at the anchor of **0.4746 = 224/472 exactly** (printed by `..._model.py`). Because North Kivu's share of cases only drifts 28.2% → 31.0% across the horizon, the mixture κ moves very little on its own: **0.4755 → 0.4770 → 0.4784 → 0.4795** — with no assumption at all about clinical severity changing. Uncertainty: a common national factor log-sd 0.075 on all five, component log-sd 0.11 / 0.15 / 0.28 / 0.35 / 0.35, a per-block random walk of log-sd 0.042, and the resulting mixture truncated to [0.33, 0.68].

**Why no clinical interpretation is placed on the provincial ratios.** `context_summary.json` records WHO's own caution that the provincial gap "may reflect variations in health-care access, timeliness of case detection and care-seeking, insecurity-related barriers affecting response operations and differences in surveillance sensitivity and case ascertainment", and `flexible_summary.json` entry 38 (medRxiv, `https://doi.org/10.64898/2026.07.28.26359162`) finds that health-zone fatality ratios in this outbreak *"index surveillance heterogeneity, ascertainment and administrative reporting rather than biological severity or care quality"*. North Kivu's 62% is used here purely as a **relative ascertainment weight**.

**Median reported new deaths:** **256, 222, 220, 219.** **Median reported cumulative deaths:** 3,955 → 4,177 → 4,397 → **4,616**.

**Implied CFR, path-consistent** (joint percentiles computed within each simulated path, not band corners):

| horizon | 5% | 25% | 50% | 75% | 95% |
|---|---|---|---|---|---|
| +1 (27 Sep) | 47.44% | 47.90% | 48.20% | 48.50% | 48.95% |
| +2 (4 Oct) | 46.91% | 47.69% | 48.19% | 48.68% | 49.41% |
| +3 (11 Oct) | 46.28% | 47.47% | 48.18% | 48.85% | 49.84% |
| +4 (18 Oct) | 45.55% | 47.25% | 48.17% | 49.00% | 50.24% |

The cumulative CFR is essentially flat, 48.21% at the anchor to a median **48.15%** at +4 (48.18 → 48.17 → 48.15 → 48.15% on the median path as written to the CSV), against an observed 48.36% (30 Aug) → 48.26% (12 Sep) → **48.21%** (anchor).

**Where κ ≈ 0.475–0.48 sits against the BDBV record.** Four independent anchors:
- **32–55%** among confirmed cases across the two previous BDBV outbreaks — the framing used by the 2026 operational-epidemiology paper on this outbreak (Akem TE, Oben EC, *PLOS Global Public Health*, 27 August 2026, `https://doi.org/10.1371/journal.pgph.0006680`).
- **53.8% overall / 50.0% among ETC-treated confirmed patients (9 of 18)**: the 2012 Isiro, DRC BDBV outbreak (Kratz T, Roddy P, Tshomba Oloma A, et al., *PLoS ONE* 2015;10(6):e0129333, `https://doi.org/10.1371/journal.pone.0129333`) — a Congolese BDBV outbreak has previously run above 50%, which licenses the upper tail here.
- **40%**: 2007 Uganda — 17 deaths among 43 acute-specimen-confirmed cases (MacNeil A, Farnon EC, Wamala JF, et al., *Emerg Infect Dis* 2010;16(12):1969–1972, `https://doi.org/10.3201/eid1612.100627`).
- **~33% average across BDBV outbreaks** (Hoenen 2026, above), and **25–51%** in the in-repo PRISMA-ScR scoping review (Boatemaa, Osei & Forkuo, *BMC Infect Dis*, 9 July 2026, `https://doi.org/10.1186/s12879-026-13977-1`).

The 90% ceiling on the cumulative CFR (50.24%) stays below the 53.8% Isiro figure; the floor (45.55%) stays well above the 40% of 2007 Uganda. The marginal κ ceiling of 0.68 in the truncation is above anything the DRC has recorded nationally and is deliberately generous, because North Kivu alone has run at 62–69% for months.

### 5.6 External sanity checks against independent models

- `flexible_summary.json` entry 5 (Chamla et al., WHO, *Lancet Infect Dis*, 25 June 2026): stochastic SEIRD central scenario of about **8,210 cases by September 2026**. The median path reaches 8,208 on **27 September** — within a day of that scenario's own month boundary and within 2 cases of its figure. The same model's high scenario (>66,000 cases by September if control fails) is far outside and always has been.
- `flexible_summary.json` entry 150 (IHR Emergency Committee report, meeting 18 August, transmitted 28 August): a **case-based doubling time of 52 days and Rt 1.24** (+0.098/week) and, treating deaths as the more reliable indicator, a **mortality-based doubling time of 21 days and Rt 1.55** (+0.199/week), with the true epidemic estimated at **3–4× the surveillance figure**. Run off the anchor block, the case-based rate lies inside the **50%** band at every horizon; the mortality-based rate lies inside the 50% band at +1 and the **90%** band at +2…+4 (§5.7).
- `flexible_summary.json` entry 4 (US CDC MMWR, 11 June 2026, `https://www.cdc.gov/mmwr/volumes/75/wr/mm7522e1.htm`): median R₀ **2.51 (IQI 2.27–2.82)**; by 22 August, under 70% isolation, "94% of simulations projecting <10,000 cases" and "90% of simulations projected <2,000 deaths". Reported deaths passed 2,000 on 9 August and stand at 3,699; the median cumulative case path stays **below** 10,000 through 18 October for the first time in several runs, reaching 9,586.
- `flexible_summary.json` entry 169 (Preprints.org, 18 August 2026, Lupande Mwenebitu et al., data to 14 July): conditional six-month projections of **2,624 / 3,942 / 10,839** cumulative confirmed cases under rapid containment, continued deceleration and persistence of then-current incidence. Only the third branch remains live.
- `flexible_summary.json` entry 37 (medRxiv, 30 July 2026): a rolling-origin evaluation of real-time forecasts on this outbreak's own data finds a Gompertz saturating benchmark with 25.9–34.1% coverage for cases and 0–23.5% for deaths, and concludes that **"21 days, not 28, is the longest routine operational horizon supportable"**. The +4 horizon here is 29 days from the anchor. That is a direct warning about the +4 row and is one reason its 90% band spans 8,753–11,642.
- `flexible_summary.json` entry 72 (Preprints.org, 30 July 2026, data lock 24 July): health-zone Rt with **Butembo 1.96 (1.06–3.28) and Katwa 1.94 (1.28–2.81)**, both North Kivu, both now eight weeks stale — and North Kivu has just halved, so that estimate no longer describes the province.

### 5.7 Scenario coverage audit of the DRC cumulative-case band

Run by the model script; a calibration check, not additional forecasts. Scenarios are deliberately **undamped**, so they run harder than the median path in both directions.

| Scenario | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| Flat at the observed anchor block (472/wk) | 8,211 **50%** | 8,683 **50%** | 9,155 **50%** | 9,627 **50%** |
| 9-block mean level, flat (562/wk) | 8,314 in 90% | 8,876 in 90% | 9,438 **50%** | 9,999 **50%** |
| 1-week block ratio, undamped (−0.233/wk) | 8,146 **50%** | 8,468 in 90% | 8,723 in 90% | 8,926 in 90% |
| 2-week mean block ratio, undamped (−0.088/wk) | 8,185 **50%** | 8,594 **50%** | 8,968 **50%** | 9,310 **50%** |
| 3-week mean block ratio, undamped (−0.037/wk) | 8,200 **50%** | 8,645 **50%** | 9,073 **50%** | 9,486 **50%** |
| Log-linear over last 5 blocks (517/wk, −0.025) | 8,255 **50%** | 8,751 **50%** | 9,235 **50%** | 9,707 **50%** |
| Log-linear over last 6 blocks (507/wk, −0.040) | 8,238 **50%** | 8,713 **50%** | 9,169 **50%** | 9,606 **50%** |
| Log-linear over last 8 blocks (532/wk, −0.013) | 8,275 **50%** | 8,795 **50%** | 9,308 **50%** | 9,814 **50%** |
| Log-linear over last 10 blocks (561/wk, +0.007) | 8,315 in 90% | 8,882 in 90% | 9,453 **50%** | 10,028 **50%** |
| Province mixture: NK repeats −0.675/wk, Ituri flat | 8,165 **50%** | 8,549 **50%** | 8,911 **50%** | 9,261 **50%** |
| Province mixture: NK rebounds +0.40/wk, Ituri −0.03 | 8,248 **50%** | 8,834 **50%** | 9,542 in 90% | 10,433 in 90% |
| **Ituri sampling fully restored (+26% Chiu index), NK flat** | 8,299 in 90% | 8,848 **50%** | 9,397 **50%** | 9,946 **50%** |
| WHO IHR EC case-based Rt 1.24 (+0.098/wk) | 8,243 **50%** | 8,797 **50%** | 9,409 **50%** | 10,084 **50%** |
| WHO IHR EC mortality-based Rt 1.55 (+0.199/wk) | 8,278 **50%** | 8,933 in 90% | 9,733 in 90% | 10,709 in 90% |
| Prior run's central path (612/wk, +5%/wk) | 8,392 in 90% | 9,056 in 90% | 9,755 in 90% | 10,489 in 90% |
| Official "peak passed": sustained undamped −0.15/wk | 8,168 **50%** | 8,537 **50%** | 8,855 in 90% | 9,128 in 90% |
| Sustained undamped decline −0.30/wk | 8,129 in 90% | 8,418 in 90% | 8,632 in 90% | 8,791 in 90% |
| Renewed undamped growth +0.30/wk | 8,315 in 90% | 9,091 in 90% | 10,138 in 90% | 11,551 in 90% |

Deliberate: **every rate estimator computable from the data — all four block ratios and all four day-of-week-balanced log-linear fits — sits inside the 50% band at every horizon except the two that combine a two-month-average *level* with a flat rate, and those require the reported count to jump back ~19% in a single week, so sitting just inside the 90% band is right.** Both province-mixture variants, the Ituri-restoration scenario, WHO's own case-based Rt and the Congolese government's "peak passed in the third week of August" claim are covered. **Nothing in the audit falls outside the 90% band this week**, including a sustained undamped −30%/week and a renewed undamped +30%/week — deliberately, because the series has just moved −21% in one week and the parameterisation should not rule out its doing so again in either direction.

---

## 6. What moved the trend and the interval width (qualitative evidence)

**Pushing the median down and deepening the lower tail:**
- **North Kivu's retreat is corroborated on three independent axes**: the count (261 → 133), the positivity (24.4% → 12.2% on more testing), and near-complete safe-burial swabbing (95–100%) so that the fall is not a sampling failure. Its treatment- and transit-centre saturation of **145%** on 13 September, with 45% of hospitalised patients managed outside designated centres and no beds at Butembo or Katwa, is a capacity story that caps reported counts — but the positivity fall means the cap is not what produced this week's number.
- **Ituri's genuine indicators improved.** Ring opening recovered to **36.8% → 61.9% → 70.7% → 61% → 62%** across 14–19 September (25.4–42.4% the week before); hospitalisations fell **485 → 461 → 442 → 430 → 434 → 439** of 1,015 beds, i.e. 47.8% → 43.3% occupancy; four of its largest health zones roughly halved over 21 days (Rwampara −58.9%, Nia-Nia −48.3%, Nizi −42.9%, Bunia −25.8%); Logo (Mahagi) reports **15 recoveries and currently neither a confirmed nor a suspected case** (`effectiveness_summary.json` entry 69, Radio Okapi 20 September, `direction: working`).
- **WHO's Director-General reported "encouraging signs of gaining ground in the most affected parts of Ituri"** on 16 September (Al Jazeera and AP copy in CP24), and WHO on 20 September cited "encouraging signs of a transmission slowdown" (`other_findings_summary.json` entry 59).
- **Capacity keeps arriving**: 26 active laboratories with >4,700 samples/day capacity; 49 treatment centres with 1,390 active beds at 66.3% occupancy; the Matanda treatment centre and the Musienene transit centre under construction in North Kivu; decontamination-team training launched at Kalunguta, Beni and Mabalako on 17 September; the emergency supply pipeline raised to US$12m+.

**Pushing the median up and fattening the upper tail:**
- **Ituri's count is detection-limited** (§4.1, §5.2): −38.8% samples, +8.6 pp positivity, a +25.8% Chiu index, nine bodies unswabbed at Mandima for want of inputs, half of intercepted bodies unswabbed on 14 September, 17 of 33 ambulance movements completed on 18 September, and safe-burial *alerts* in Ituri running **79, 83, 104, 99 a day** on 14, 15, 18 and 19 September — i.e. the death alerts are not falling even as the confirmations do.
- **Intra-CTE deaths rose while community confirmations fell** (§4.2): 11.25 → 12.43 per day against 30.0 → 19.6. Deaths that do not depend on community swabbing went *up*.
- **MSF says the fall is partly detection.** `effectiveness_summary.json` entry 71 and `other_findings_summary.json` entry 59 (Actualite.cd and Congo Quotidien, 19–20 September): MSF's Bunia emergency coordinator Anthony Kergosien says **undetected transmission chains appear already established in the main epidemic hotspots** and that judging the epidemic controlled because some treatment centres are receiving fewer patients would be a mistake; MSF calls for urgent UN and WHO operational scale-up because it cannot alone respond to the multiplication of transmission foci. The UN humanitarian coordinator Julien Harneis called it **premature to declare the peak passed** (Radio Okapi, 16 September).
- **The contact workload is still growing.** WHO for 7–13 September: an average of **26,373 contacts requiring daily follow-up** against 24,312 in 31 August–6 September, with average follow-up down 86.9% → 85.6%; INSP's listed-contact denominator reached **32,958 on 19 September**. National follow-up collapsed to 78.6% on 13 September and 79.9% on 19 September on completeness grounds. Africa CDC's Placide Mbala puts national follow-up at **about 80% against the 95–100% needed to cut all chains**, and warns explicitly against reading national aggregates because divergent provincial trends cancel.
- **New foci keep opening.** **Dungu (Haut-Uélé) affected 18 September**; **Tshopo rebounding** with a confirmed case escaped from the treatment centre still at home on 19 September; **Sud Ubangi** with two community deaths awaiting INRB results and its doctors on strike; **Bas-Uélé** still with no treatment or transit centre and no ambulance, searching for never-seen contacts at the 35th day in Buta and the 23rd in Ganga, Poko and Viadana.
- **Ascertainment is still believed to be a fraction of the truth**, so the reported series can move for detection reasons alone: WHO's IHR Emergency Committee estimate of 3–4×, Africa CDC's "three times", and 26 laboratories running at 8% of stated capacity.

**Neutral to the median, but widening both tails:**
- **The three-way characterisation dispute.** Within six days WHO reported encouraging signs, MSF said believing the epidemic under control would be an error, and the UN humanitarian coordinator called the peak claim premature (`other_findings_summary.json` entry 59). Earlier, on 10 September, the Congolese response team formally declared the epidemic under control and placed the peak in the third week of August (`effectiveness_summary.json` entry 56). All four are run as scenarios in §5.7.
- **Vaccination cannot bend this curve inside the horizon and is not modelled as doing so.** `effectiveness_summary.json` entry 64: **3,771 people vaccinated as of 17 September, 3,063 in Tshopo and 708 in Bas-Uélé — still entirely outside the epicentre**; Ervebo vaccination started in **Bunia and Mongbwalu on Saturday 19 September**, 23 days after the national launch, about **7.5% of the 50,000 frontline doses**. Every outlet repeats that protection against Bundibugyo virus is unproven. **No pharmaceutical turning point is built into the central path.**

**Mobility data** (`data/raw/bdbv2026_mobility_data`) is used for structure only: `manifest.json` `checked_at` is still **2026-07-27T00:18:32Z**, unchanged for eight consecutive runs, with OSRM matrices at period 2026-03, IOM DTM weekly matrices ending 2025-12-22 and Flowminder relocation matrices 2026-03 → 2026-04. Its one direct quantitative use is the Uganda re-importation hazard (§7).

---

## 7. Uganda

The chain is closed on both clocks: last confirmed case **2026-06-21** (93 days before forecast_date), 0 active contacts, 821 of 831 contacts through 21-day follow-up, 18 recoveries, 0 admissions, declared over by the Ministry of Health on **28 July 2026**. The **median is therefore 0 new confirmed cases and 0 new confirmed deaths at every horizon**, with cumulative medians at **20 / 2**.

**At-risk window.** The newest clean in-repo statement remains **WHO external situation report 17, data as of 6 September 2026** (ESR 18, data as of 13 September, is in the repository but its Uganda content is limited to a note that screening and public-health measures remain reinforced at airports, high-risk border crossings, major ports and internal transit routes). The formal hazard window therefore opens on **7 September**, 20 days before +1. Against that, the in-repo web-research feeds run to **21 September** and contain no report of a Ugandan confirmed case anywhere — a Ugandan BDBV case would be high-profile in exactly those feeds — so the 7–21 September portion carries a **70% discount**. Effective at-risk windows: **1.357, 1.0, 1.0, 1.0 weeks** at +1…+4.

**Hazard.** Of the seven Uganda–DRC points of entry in the mobility mirror (`cross_border__poe_passengers__static.csv`, `retrieved_on 2026-05-18`), **only one is now attached to a DRC health zone with a confirmed case in the trailing 21 days**: Mutwanga/Mpondwe (7,326 passengers/week, last case **17 September**, 2 days before the anchor). Aru/Vurra (3,964/wk, last case 28 August, 22 days), Boga/Ntoroko (1,846, 24 August, 26 days) and Ariwara/Odramacaku (3,137, 17 August, 33 days) have all passed 21 days; Mahagi/Goli (4,150) has been silent since 27 July; Kamango/Busunga (9,158) and Binza/Busanza (919) have never been affected. Exposed crossing volume is therefore **7,326 of 30,500 passengers/week (24.0%)**, down from 43.1% last run.

Two drivers point the same way this week — exposure down 44%, and North Kivu's weekly count halved — against one that does not: Mutwanga is the single hottest crossing and sits in the province with the highest fatality. Uganda has closed the border since May and on 13 September imposed **21 days of supervised quarantine on pupils arriving from DR Congo** (`effectiveness_summary.json` entry 63). The hazard is therefore **reduced about 25% from last run, to 0.065, 0.070, 0.075, 0.080 per week** across the four blocks. Cluster size is geometric with continuation rising 0.55 → 0.64 (mean 2.2 → 2.8), reflecting that the longer Uganda's dashboard stays dormant the larger an importation is likely to be by the time it is first reported; deaths per confirmed case in a fresh cluster 0.35 — deliberately pessimistic, since Uganda's realised confirmed CFR was **10% (2 of 20)** under full institutional quarantine with remdesivir given to 100% of ETU admissions and 94% ETU survival (US CDC, *MMWR* 2026;75(35), 10 September 2026, `https://www.cdc.gov/mmwr/volumes/75/wr/mm7535a2.htm` — consulted for the parameter only; the anchor itself comes from the in-repo dashboard snapshot, which the MMWR's 20 confirmed cases / 2 deaths independently matches).

Simulated cumulative probabilities: **P(≥1 new confirmed case) = 8.5%, 14.6%, 20.8%, 26.9%** at +1…+4; **P(≥1 new confirmed death) = 4.6%, 8.2%, 12.1%, 16.1%**.

**Upper bounds and the two enforced floors.** The cumulative case upper bounds are hazard-derived and widen naturally (21, 22, 23, 24). For the *new* case rows the simulated 95th percentile is **1** in every block: P(≥1 case) reaches 8.5% at +1 but P(≥2 in a single block) stays below 5%. For the *new* death rows, and for the cumulative rows at the shortest horizons, the raw 95th percentile is the anchor value, because a single block's death probability is 4–6%; displaying zero upside for a live hazard is what the task forbids, so two documented floors apply: **Uganda new-case and new-death hi90 ≥ 1**, and **Uganda cumulative hi90 ≥ anchor + 1** at every horizon. These are floors, not percentiles, and are flagged as such.

**Where the data are too thin for a defensible forecast.** There is **no post-declaration Ugandan surveillance series in the repository** — no ongoing testing volumes, no border-screening time series, no alert counts, and a dashboard that has not moved in 56 days. The re-importation hazard is a **judgement** anchored on DRC-side crossing volumes, on the border health zones' confirmed-case dates and on the single observed importation chain in the 18 weeks since Uganda's index case — **not an estimate from Ugandan data**. Treat the Uganda upper bounds as order-of-magnitude. `other_findings_summary.json` entry 10 also records an unresolved dispute over the date of Uganda's last case (21 June vs 16 July, the latter being the last patient's discharge date) and over which declaration is authoritative, so the formal clock cannot be pinned from the repository either. The unobserved window is **16 days** (7–22 September), against 9 days last run, because forecast_date moved a week and no newer Uganda statement was filed.

---

## 8. Results

`forecasts/numbers/2026-09-22_full.csv` — 32 rows, 16 per country. Median **[50% interval]** (90% interval). **The +1 DRC block is 8 days; +2…+4 are 7-day Sunday weeks.**

**DRC — anchor 2026-09-19: 7,672 cases / 3,699 deaths.**

| metric | type | +1 (27 Sep, 8 d) | +2 (4 Oct) | +3 (11 Oct) | +4 (18 Oct) |
|---|---|---|---|---|---|
| cases | new | **536** [465–620] (377–773) | **464** [365–588] (258–827) | **459** [322–654] (192–1,088) | **455** [281–739] (139–1,504) |
| cases | cumulative | **8,208** [8,137–8,292] (8,049–8,445) | **8,672** [8,533–8,862] (8,358–9,192) | **9,131** [8,880–9,503] (8,584–10,209) | **9,586** [9,185–10,232] (8,753–11,642) |
| deaths | new | **256** [224–293] (188–368) | **222** [180–275] (135–378) | **220** [160–304] (102–487) | **219** [141–341] (75–659) |
| deaths | cumulative | **3,955** [3,923–3,992] (3,887–4,067) | **4,177** [4,114–4,264] (4,036–4,416) | **4,397** [4,288–4,562] (4,155–4,865) | **4,616** [4,442–4,897] (4,247–5,491) |

Weekly-equivalent medians for new cases: **469, 464, 459, 455** against **472** observed in the anchor week. Implied cumulative CFR on the median path: **48.18%, 48.17%, 48.15%, 48.15%**. Implied marginal deaths per notified case: **0.478, 0.478, 0.479, 0.481**.

**Uganda — anchor 2026-07-28: 20 cases / 2 deaths.**

| metric | type | +1 (27 Sep) | +2 (4 Oct) | +3 (11 Oct) | +4 (18 Oct) |
|---|---|---|---|---|---|
| cases | new | **0** [0–0] (0–1) | **0** [0–0] (0–1) | **0** [0–0] (0–1) | **0** [0–0] (0–1) |
| cases | cumulative | **20** [20–20] (20–21) | **20** [20–20] (20–22) | **20** [20–20] (20–23) | **20** [20–21] (20–24) |
| deaths | new | **0** [0–0] (0–1) | **0** [0–0] (0–1) | **0** [0–0] (0–1) | **0** [0–0] (0–1) |
| deaths | cumulative | **2** [2–2] (2–3) | **2** [2–2] (2–3) | **2** [2–2] (2–3) | **2** [2–2] (2–4) |

---

## 9. How the prior scored, and what changed

The realised series now runs to **19 September**, one day short of the previous run's +1 horizon of 20 September. Where a 20 September figure is needed it is stated as an estimate, not as data: the anchor week's mean daily rate is 472/7 = 67.4 cases and 224/7 = 32.0 deaths, and Sunday's day-of-week multiplier is 0.886, so **20 September ≈ 7,672 + 60 = 7,732 cases and 3,699 + 28 = 3,727 deaths**.

| forecast run | horizon | median [50%] (90%) | outturn | verdict |
|---|---|---|---|---|
| 2026-09-08 | +1, 13 Sep cases | 7,239 [7,162–7,324] | **7,258** | inside 50% |
| 2026-09-08 | +1, 13 Sep deaths | 3,481 [3,438–3,529] | **3,510** | inside 50% |
| 2026-09-01 | +2, 13 Sep cases | 7,038 [6,871–7,264] | **7,258** | inside 50% (just) |
| 2026-09-01 | +2, 13 Sep deaths | 3,457 [3,379–3,563] | **3,510** | inside 50% |
| **2026-09-15** | **+1, 20 Sep cases** | **7,900 [7,816–7,994] (7,709–8,156)** | ≈7,732 (est.) | **below lo50, inside 90% — over-predicted by 2.2%** |
| **2026-09-15** | **+1, 20 Sep deaths** | **3,823 [3,781–3,872] (3,731–3,963)** | ≈3,727 (est.) | **marginally below lo90 — over-predicted by 2.6%** |
| 2026-09-08 | +2, 20 Sep cases | 7,813 [7,662–8,005] | ≈7,732 (est.) | inside 50% |
| 2026-09-08 | +2, 20 Sep deaths | 3,762 [3,684–3,865] | ≈3,727 (est.) | inside 50% |
| 2026-09-01 | +3, 20 Sep cases | 7,471 [7,194–7,870] | ≈7,732 (est.) | inside 50% |
| 2026-09-01 | +3, 20 Sep deaths | 3,691 [3,561–3,882] | ≈3,727 (est.) | inside 50% |

**The pattern has flipped.** Four consecutive runs mildly *under*-predicted at short horizons; the 15 September run, which corrected for that by carrying North Kivu's two-week surge into the central path, then *over*-predicted — and it over-predicted for exactly the reason it identified as its own biggest structural bet, namely that North Kivu would keep growing. North Kivu fell 49% the following week instead.

**What changed from the 15 September run:**
1. **The North Kivu bet is withdrawn, not reversed.** Last run set North Kivu at +0.215/week and projected it to 472 cases a week by 11 October, passing Ituri in the +1 block. It reached 133. The province's central rate is now **+0.02/week** — the three-week net (+5.1%/week) heavily shrunk toward zero — with the largest rate sd in the model (0.32) and a truncation that admits both a repeat of the surge and a repeat of the collapse.
2. **The national central path falls from 612 → 713 weekly-equivalent to 469 → 455**, a downward revision of roughly 25–36% at each horizon. At the shared horizon 4 October, the cumulative-case median moves from **9,230** to **8,672**.
3. **A new dominant artefact is identified and modelled: the Ituri sampling collapse** (§4.1, §5.2). Last run had no process for a testing-volume fall because none had occurred; this run has a one-sided Ituri ascertainment-recovery process at P = 0.30 per block, and the central Ituri rate is set at −0.03 rather than the −0.105 the raw provincial series would justify, precisely because the raw series is under-detecting.
4. **The death-composition split is promoted from background to evidence** (§4.2). Community post-mortem confirmations per day fell 34.8% while intra-CTE deaths rose 10.5%; that asymmetry is the cleanest single argument that the fall is partly ascertainment.
5. **A published ascertainment index is used for the first time** — Chiu & Ndeffo-Mbah's `I ∝ √(positivity × case rate)` — as a diagnostic to quantify the Ituri shortfall (+25.8%) and to confirm that North Kivu's fall is genuine (−48.6% index against −46.9% reported).
6. **The provincial κ ratio is refreshed** from 1.393 to **1.367** on the 13 September INSP figure (North Kivu 62.2% against a national 48.4%), and because North Kivu's case share fell from 43.8% to 28.2%, the mixture κ now barely moves across the horizon (0.4755 → 0.4795) instead of climbing from 0.497 to 0.533.
7. **Band widths are increased**, not decreased, despite a lower median: sd(log weekly case ratio) rose from 0.1053 to 0.1700 on this week's move, the common national rate shock is raised 0.112 → 0.140 and the common process noise 0.080 → 0.098, so that a repeat of a ±25–30%/week move stays inside the 90% band at every horizon (§5.7).
8. **The suppression probability is eased slightly (0.26 → 0.24)** — the Damas suspension is now inside the observed data rather than ahead of it — while a second, new stoppage (Sud-Ubangi doctors, 16 September) keeps it from falling further.
9. **The Uganda hazard is cut about 25%** (0.085–0.109 → 0.065–0.080 per week) as exposed crossing volume fell from 43.1% to 24.0% and North Kivu halved, and a documented floor is added so that the *cumulative* upper bounds also show upside.

---

## 10. Sources

**In-repo outbreak figures (every number in §2, §5 and §7 traces to one of these):**
- `data/processed/DRC_numerical_data_daily.csv` and `DRC_numerical_data_daily_metadata.json` — daily cumulative confirmed cases and confirmed deaths; GitHub mirror `https://raw.githubusercontent.com/INRB-UMIE/BDBV2026-Data/main/data/insp_sitrep/processed/` through 2026-09-16, INSP fallback for 2026-09-17 (`https://insp.cd/sitrep-n126-mvebdb-17-09-2026/`) and 2026-09-18 (`https://insp.cd/sitrep-n127-mvebdb-18-09-2026/`).
- `data/spread-summaries/spread_summary.json` — INSP SitReps n°100–**n°128** (the anchor day, 19 September 2026), WHO external situation reports 11–18, Africa CDC executive situation briefs; provincial and health-zone status, provincial daily case splits, death composition.
- `data/processed/uganda/numerical_data_uganda_cases.csv`, `..._numerical_values.csv`, `..._metadata.json`.
- `data/npi-summaries/npi_summary.json` — INSP daily laboratory denominators (13–19 September and back to late August), bed occupancy, ring opening, decontamination, safe-burial swabbing, points of entry.
- `data/context-summaries/context_summary.json` — the 22 July harmonisation; the Ituri "to be allocated" death block; North Kivu provincial case fatality (62.2% on 13 September against a national 48.4%); contact-follow-up and point-of-entry series; laboratory network size and capacity.
- `data/pharma-summaries/pharma_summary.json` — Ituri bed and admission series; national treatment-centre capacity; Ervebo posture.
- `data/web_research/{effectiveness,other_findings,flexible,acceptance}_summary.json` — entries cited inline by index in §5.6 and §6.
- `data/raw/bdbv2026_mobility_data/` — `manifest.json` (`checked_at 2026-07-27`), `data/cross-border-movements/processed/cross_border__poe_passengers__static.csv`.

**Method and parameter sources (no current-outbreak figures were taken from the web):**
- Chowell G, Tariq A, Hyman JM. *A novel sub-epidemic modeling framework for short-term forecasting epidemic waves.* BMC Medicine 2019;17:164. https://doi.org/10.1186/s12916-019-1406-6 — sub-epidemic decomposition; outperformed simpler growth models on an ongoing DRC Ebola outbreak in mean interval score and 95% PI coverage. *(Re-verified on the web this run.)*
- Roosa K, Tariq A, Yan P, Hyman JM, Chowell G. *Multi-model forecasts of the ongoing Ebola epidemic in the DRC, March–October 2019.* J R Soc Interface 2020;17(169):20200447. https://doi.org/10.1098/rsif.2020.0447 — 95% PI coverage by epidemic phase; logistic and Richards at 0.0% coverage in oscillating phase II.
- **Chiu WA, Ndeffo-Mbah ML. *Using test positivity and reported case rates to estimate state-level COVID-19 prevalence and seroprevalence in the United States.* PLoS Comput Biol 2021;17(9):e1009374. https://doi.org/10.1371/journal.pcbi.1009374 — prevalence proportional to a weighted geometric mean of test positivity and reported case rate, `I_U ∝ [P₊]^n·[C₊]^(1−n)` with posterior median n ≈ ½; used as the ascertainment diagnostic in §5.2. (New this run; fetched and verified on the web.)**
- Worden L, Wannier R, Hoff NA, et al. PLoS Negl Trop Dis 2019;13(8):e0007512 — Monte-Carlo percentile prediction intervals.
- Chowell G. *Fitting dynamic models to epidemic outbreaks with quantified uncertainty.* Infect Dis Model 2017;2(3):379–398 — ensemble parameter uncertainty.
- WHO Ebola Response Team. *Ebola virus disease in West Africa — the first 9 months.* NEJM 2014;371(16):1481–95. https://www.nejm.org/doi/full/10.1056/NEJMoa1411100 — mean serial interval 15.3 ± 9.3 days = mean generation time.
- Bah EI, et al. NEJM 2014 — median onset-to-death 8 days (IQR 7–11) in laboratory-confirmed EVD.
- Hoenen T. *Bundibugyo virus — perspectives for the current outbreak.* npj Viruses 2026;4:28. https://doi.org/10.1038/s44298-026-00204-6 — BDBV incubation averages 6–7 days; average BDBV CFR ~33%.
- Kratz T, Roddy P, Tshomba Oloma A, et al. *Ebola virus disease outbreak in Isiro, DRC, 2012.* PLoS ONE 2015;10(6):e0129333. https://doi.org/10.1371/journal.pone.0129333 — overall CFR 53.8%; 50.0% (9/18) among ETC-treated confirmed patients.
- Akem TE, Oben EC. *Operational epidemiology of the early phase of the 2026 Bundibugyo virus disease outbreak in the DRC and Uganda.* PLOS Global Public Health, 27 August 2026. https://doi.org/10.1371/journal.pgph.0006680 — CFR among confirmed cases in the two previous BDBV outbreaks 32–55%.
- US CDC. *Notes from the Field: Clinical Characteristics of Patients with Ebola Disease Caused by Bundibugyo Virus — Uganda, 2026.* MMWR 2026;75(35), 10 September 2026. https://www.cdc.gov/mmwr/volumes/75/wr/mm7535a2.htm — used only for the Uganda cluster-lethality parameter.
- MacNeil A, Farnon EC, Wamala JF, et al. Emerg Infect Dis 2010;16(12):1969–1972. https://doi.org/10.3201/eid1612.100627 — 2007 Uganda BDBV: 17 deaths among 43 confirmed cases (40%). *(Carried from the in-repo prior; not re-fetched this run.)*

---

## 11. Self-check

Run by `..._model.py` (`self-check: PASS`) and independently by `..._validate.py` (`VALIDATION PASS`), which re-derives both anchors, the anchor week, the horizon dates and the INSP reconciliation from the repository without importing the other scripts:

- **Header** matches `forecast_date,anchor_date,days_from_anchor,country,metric,type,horizon,horizon_date,median,lo50,hi50,lo90,hi90` exactly.
- **32 rows, 16 per country**, one per country × metric × type × horizon, no duplicates.
- **Ordering** `lo90 ≤ lo50 ≤ median ≤ hi50 ≤ hi90` holds in all 32 rows; all values are **non-negative integers**.
- **Intervals widen with horizon**: the 50% and 90% cumulative band widths and the 90% new-row widths are all non-decreasing from +1 to +4 for both metrics and both countries, and the 90% band is at least as wide as the 50% everywhere.
- **Cumulative ≥ anchor** at every bound (`lo90 ≥ anchor` enforced), and **cumulative median = anchor + running sum of the new medians** exactly, for both metrics and both countries.
- **`days_from_anchor` = horizon_date − anchor_date** in every row; horizons are the four Sundays on or after forecast_date; the DRC +1 block is 8 days.
- **Implied CFR** on the DRC median path is 48.18 → 48.15%, inside the 40–55% guard; **marginal deaths per notified case** is 0.478 → 0.481, inside the 0.34–0.62 guard and inside the BDBV band anchored by the 2012 Isiro outbreak (§5.5).
- **Uganda new-case, new-death and cumulative hi90 all exceed the anchor at every horizon**, so a live hazard is never displayed with zero upside.
- **Anchor reconciliation**: the validator independently re-reads the INSP narration, confirms SitRep n°128 for 19 September 2026 gives 7,672 confirmed cases and 3,699 confirmed deaths, and checks that 7,614 + 58 = 7,672 and 3,676 + 13 + 10 = 3,699 against the processed CSV's tail; and that the anchor week is 472 cases / 224 deaths.
- **Every figure traces to a real source**: outbreak numbers to the in-repo files listed in §10; every method and parameter brought from outside to a cited publication with a URL.

**Known weaknesses, stated rather than hidden.** (i) The anchor uses the INSP narration for 19 September, one day past the processed CSV; the identity checks close exactly and the alternative anchor changes the +1 median by 9 cases (§2.1), but it is a narration-derived figure rather than a parsed numeric row. (ii) The 6 September provincial split is still missing, so the *comparison* week to 12 September is part-imputed (the anchor week is not). (iii) No laboratory denominators exist for 11 or 12 September, so the Ituri and North Kivu volume comparisons use a 4-day window against a 7-day one. (iv) Haut-Uélé's earlier denominator window is unusable because one 236-sample campaign day dominates it. (v) The whole Uganda forecast rests on a judgement-based hazard, not on Ugandan surveillance data, and its upper bounds rest on two enforced floors (§7). (vi) The +4 horizon is 29 days from the anchor, beyond the 21-day operational limit that the in-repo rolling-origin evaluation recommends for this outbreak. (vii) The single largest unresolved question — how much of this week's −21% is real and how much is Ituri sampling — is answered here by a judgement that it is roughly half and half; if it is nearly all real, the outturn will sit near the lower edge of the 50% band, and if it is nearly all ascertainment, near the upper edge.
