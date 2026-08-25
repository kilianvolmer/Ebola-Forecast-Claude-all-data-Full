# Turning-point / regime-change forecast — 2026 Bundibugyo virus disease outbreak (DR Congo; cross-border Uganda)

**forecast_date:** 2026-08-25 (Tuesday, run context)
**Output CSV:** `/home/user/Ebola-Forecast-Claude-all-data-Full/forecasts/turning_points/2026-08-25_full.csv` (80 rows = 2 countries × 2 metrics × 5 events × 4 horizons)

**Scripts (this run):**
- `/home/user/Ebola-Forecast-Claude-all-data-Full/reasoning/2026-08-25_turning-point-forecast-full_analysis.py` — series reconstruction and repair, weekly incidence, matched-weekday ratios, day-of-week decomposition, artifact correction for 22 August, log-linear *r*, doubling/halving time, Wallinga–Lipsitch Rt proxy, single-break change-point scan, weekly volatility, Ituri positivity, horizon construction
- `/home/user/Ebola-Forecast-Claude-all-data-Full/reasoning/2026-08-25_turning-point-forecast-full_sim.py` — Monte-Carlo regime classifier (400k paths, 15 sensitivity scenarios)
- `/home/user/Ebola-Forecast-Claude-all-data-Full/reasoning/2026-08-25_turning-point-forecast-full_write_csv.py` — CSV emitter with the coherence self-check built in (prints `SELF-CHECK: PASS`)
- `/home/user/Ebola-Forecast-Claude-all-data-Full/reasoning/2026-08-25_turning-point-forecast-full_frame.json` — anchors, horizon dates and the headline weekly figures, written by the analysis script

This forecast estimates **P(the shape of the curve changes)** — a regime classification. It is **not** a forecast of case or death counts, of geographic spillover, or of under-ascertainment.

---

## 0. Headline change from the 2026-08-18 prior: the re-acceleration stopped

Last week's read was "the three-week plateau broke, and it broke upward". **It broke upward for exactly one week and then stopped.** Weekly confirmed cases (week ending Sunday, from data-dated cumulative differences, allocation A):

> 540.8 (26 Jul) → 540.0 (2 Aug) → 579.0 (9 Aug) → **640.0 (16 Aug — the largest week of the outbreak)** → **493 over the six reported days 17–22 Aug**, which day-of-week-corrects to **≈ 563** for the full week, or **≈ 597** once the demonstrably incomplete Saturday 22 August is repaired.

Deaths: 271.8 → 270.0 → 304.0 → **367.0 (16 Aug — also the largest week)** → **264 over six days ≈ 302 corrected, ≈ 313 repaired.**

Three things follow, and they pull in different directions.

1. **The growth regime is gone.** *r* over 21 days is **+0.0044/day** (Rt 1.07 [0.84, 1.34]) and over 28 days **+0.0041/day** (Rt 1.06 [0.92, 1.22]) — statistically indistinguishable from flat. Over four weeks the curve has sat on a shelf of 540–640 confirmed cases per week. Last week's headline *r* of +0.0281/day over 14 days has become **−0.0142/day**.
2. **The epicentre has produced the first artifact-resistant deceleration signal of the outbreak.** Ituri test positivity fell from **24.6% (345/1,405, 12–16 Aug) to 19.8% (315/1,592, 17–21 Aug)** *while sample throughput rose* from 281 to 318 samples/day, peaking at a record 389 on 21 August. Positivity had reached **30.9% on 15 August**, the highest of the outbreak. Falling positivity on rising testing is the one combination that cannot be manufactured by a testing artifact.
3. **But the turn is not yet established, and the last reported day is corrupt.** The single-break change-point scan puts the best break at 15–17 August with **F = 2.61 at most (2, n−4 df)** — well below the ≈3.5 needed for p ≈ 0.05, on every window and both metrics. And Saturday 22 August is an incomplete reporting day: Ituri analysed **173 samples against a 17–21 August mean of 318**, **eight Ituri health zones transmitted no contact-follow-up data**, and national alerts fell from 1,656 to 1,164.

**Consequence for this forecast, and it is again structural.** Last week `continued_trend` meant "growth at +10–11%/week continues". This week it means **"the high shelf holds"**. Because the anchor regime is now a plateau rather than a growth phase, `plateau` can no longer mean "the growth flattens" — it already has. The salient changes become **`peak_decline`** (the 16 August peak consolidates into a running decline) and **`reacceleration`** (the shelf breaks upward again, as it did in the week to 16 August). `P(any_substantial_change)` for DRC cases is close to last week's (0.54 / 0.62 / 0.69 / 0.74 against 0.48 / 0.60 / 0.69 / 0.74) but its **composition has shifted decisively**: `peak_decline` rises from 0.04 / 0.10 / 0.16 / 0.20 to **0.17 / 0.20 / 0.24 / 0.27**, and `plateau` falls.

---

## 1. Sources

### 1.1 In-repo outbreak figures — every outbreak number below traces to one of these

| File | Content used | Latest date in file |
|---|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | DRC national cumulative confirmed cases / deaths / recoveries / suspects in isolation, daily | rows to **2026-08-22**; last trustworthy GitHub-series row **2026-08-20** (5,375 / 2,557) |
| `data/processed/DRC_numerical_data_daily_metadata.json` | Provenance: INRB-UMIE/BDBV2026-Data `insp_sitrep/processed` CSVs with per-file blob SHAs and raw URLs (GitHub series `latest_date` **2026-08-20**, cases 5,375 / deaths 2,557 / recoveries 1,167); the `insp_fallback` and `insp_gap_fallbacks` blocks that expose every bad fallback row, with INSP post and PDF URLs for sitreps N°083, 084, 090, 091, 092, 094, 096, 099, 100 | — |
| `data/spread-summaries/spread_summary.json` (73 location records) | Country / province / health-zone status and last-confirmed-case dates; **data-dated** INSP sitrep N°094–N°100 and Africa CDC executive brief 91 national totals and daily new cases/deaths. This is what repairs the 21–22 August rows and supplies the 22 August case total absent from the CSV | data of **2026-08-22**; `report_history` to publication date **2026-08-23** |
| `data/context-summaries/context_summary.json` (204 records) | Reporting cadence (`report_history`), data-quality footnotes, harmonisation and unallocated-data events, strike and security incidents, provincial reporting completeness | data of **2026-08-22** |
| `data/npi-summaries/npi_summary.json` (151 records) | Daily sample volumes and test positivity by province, alert management, contact follow-up, burials and post-mortem swabs, decontamination and IPC ring opening, point-of-entry screening, strike effects | data of **2026-08-22** |
| `data/pharma-summaries/pharma_summary.json` (78 records) | Bed capacity and occupancy, admissions/exits/absconding, Ervebo arrival and compassionate-vaccination launch, trial enrolment | data of **2026-08-22** |
| `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda daily new + cumulative confirmed cases (66 rows) | **2026-07-28** |
| `data/processed/uganda/numerical_data_uganda_numerical_values.csv` + `…_metadata.json` | Uganda snapshot: cumulative deaths, recoveries, admissions, contacts, testing, travellers; `dashboard_as_of_date` 2026-07-28, `dashboard_updated_relative` **"Updated 28 days ago"** — i.e. scraped today and unchanged | 2026-07-28 |
| `data/web_research/{effectiveness,acceptance,other_findings,flexible}_summary.json` | Ervebo allocation and delivery, WHO 100-day statement, IHR Emergency Committee outcome, attacks on responders, contact-tracing coverage, share of deaths outside treatment centres, school-reopening introduction pressure, historical benchmarks | `date_accessed` up to **2026-08-25**, latest publication **2026-08-24** |
| `data/raw/bdbv2026_mobility_data/README_bdbv2026_mobility_data.md` + `data/cross-border-movements/processed/cross_border__poe_passengers__static.csv` | Uganda-bound point-of-entry passenger volumes, 7 monitored PoEs mapped to DRC health zones | source report **2026-05-18**; mirror `manifest.checked_at` **2026-07-27T00:18:32Z** (**unchanged this run**) |
| `reasoning/2026-08-18_turning-point-forecast-full.md` | Prior round — used as a prior and as the source of the day-of-week and allocation methodology, not copied | 2026-08-18 |

**Reporting cadence verified against the newest situation-report dates.** `context_summary.json` `report_history` gives WHO AFRO report dates 2026-05-24, 05-31, 06-07, 06-14, 06-21, 06-28, 07-05, 07-12, 07-19, 07-26, 08-02, **08-16** — every one a **Sunday** (only the first report of the outbreak, 18 May, is a Monday). **Week-ending = Sunday, confirmed.** INSP publishes daily; its `report_history` entries pair a publication date with the previous day's data (latest publication 2026-08-23 ↔ data of 2026-08-22). Africa CDC publishes near-daily (brief No. 91 for the reporting date of 16 August).

### 1.2 Series repair — the thing that had to be got right this week

The processed CSV mixes two provenances: the GitHub mirror of the INSP sitrep CSVs (clean, `latest_date` 2026-08-20) and an INSP-PDF grid scraper used as a fallback. The fallback **mislabels indicators**, and it does so differently on different days. Five repairs, all diagnosed from in-repo files and all applied in the analysis script:

| # | Defect | Repair | Evidence |
|---|---|---|---|
| R1 | Rows `2026-08-05` and `2026-08-06` are mis-scrapes: 08-06 reads 5 cases / 53 deaths / 3 recovered (the "new in 24 h" panel of N°084); 08-05 carries only `suspected_cases_under_investigation` | Dropped; replaced by data-dated **4,053 / 1,850** (5 Aug, N°083) and **4,120 / 1,887** (6 Aug, N°084) | `insp_gap_fallbacks` blocks; `spread_summary.json` |
| R2 | The row labelled `2026-08-08` (4,209 / 1,916) is **publication-dated** | Re-dated to **2026-08-07**; the true 08-08 day (**4,294 / 1,960**, N°086) is absent from the CSV and filled in | `spread_summary.json` carries 4,209/1,916 "for the reporting day of 7 August"; 4,209 + 85 new (8 Aug) = 4,294 |
| R3 | The 12–14 August fallback rows have the **death and recovery indicators swapped**: deaths read 634 / 749 / 777 | Deaths corrected to **2,184 / 2,214 / 2,272** | Deaths were 2,128 on 11 Aug (GitHub series) and 2,325 on 15 Aug; only the second triple interpolates |
| R4 | Deaths are missing on `2026-08-16` and mis-placed into the recovery column on `2026-08-18` | **2,378** (16 Aug, N°094) and **2,476** (18 Aug, N°096) | `spread_summary.json`; both fit the 2,325 → 2,420 → 2,516 chain exactly |
| R5 | The `2026-08-21` and `2026-08-22` rows have **cases and deaths transposed**, and the 08-22 case total is missing entirely (the CSV's 2,642 in the case column is the death count) | **5,458 / 2,606** (21 Aug, N°099) and **5,514 / 2,642** (22 Aug, N°100) | `spread_summary.json`, INSP N°099/N°100; 5,375 + 83 = 5,458; 5,458 + 55 new + 1 Haut-Uélé data-correction case = 5,514 |

**Validation.** The repaired series reproduces every INSP-published daily figure for 16–22 August to within one case on two days (the two days INSP itself footnotes as carrying a retrospective correction):

| data date | reconstructed new cases / deaths | INSP published |
|---|---|---|
| 2026-08-16 (N°094) | 76 / 53 | 76 / 53 |
| 2026-08-17 (N°095) | 84 / 42 | 84 / 42 |
| 2026-08-18 (N°096) | 103 / 56 | 103 / 56 |
| 2026-08-19 (N°097) | 82 / 40 | 81 / 40 (+1 retrospective Tshopo case on harmonisation) |
| 2026-08-20 (N°098) | 85 / 41 | 85 / 41 |
| 2026-08-21 (N°099) | 83 / 49 | 83 / 49 |
| 2026-08-22 (N°100) | 56 / 36 | 55 / 36 (+1 Haut-Uélé case added on data correction) |

**Harmonisation allocation.** As in the prior round, the 22 July increment (+369 cases / +236 deaths, the day INSP integrated the harmonised Ituri and North Kivu provincial databases) is replaced by the mean of 20, 21, 23 and 24 July — **allocation A**, giving 70.8 cases / 37.8 deaths. No date after 22 July is touched, so **every window used in this round's read (≤35 days, ending 22 August) is identical under all allocations**. The 22 July question no longer bears on the forecast.

### 1.3 Methods taken from the web (how to forecast — **no** current-outbreak figures taken from the web)

| Method | Source | Used for |
|---|---|---|
| *r* → R mapping under a gamma generation interval, R = (1 + rκμ)^(1/κ), κ = (σ/μ)² | Wallinga J, Lipsitch M. *How generation intervals shape the relationship between growth rates and reproductive numbers.* Proc R Soc B 2007;274(1609):599–604. doi:10.1098/rspb.2006.3754 — https://royalsocietypublishing.org/doi/10.1098/rspb.2006.3754 | Rt proxy in §3.3 |
| Pooled EVD serial interval **15.4 d (95% CI 13.2–17.5)**, mean SI 15.3 ± 9.3 sd (= generation time); incubation 8.5 d; onset-to-death **9.3 d**; onset-to-recovery 13.0 d | Nash RK et al. *Ebola virus disease mathematical models and epidemiological parameters: a systematic review and meta-analysis.* Lancet Infect Dis 2024. doi:10.1016/S1473-3099(24)00374-8 — https://www.thelancet.com/journals/laninf/article/PIIS1473-3099(24)00374-8/ (accessed 2026-08-25) | GI for the Rt proxy (15.4/9.3 primary; 14/9 and 12/5.2 as sensitivity); the case-to-death lag structure |
| Single-break piecewise regression / change-point analysis to demarcate outbreak phases | Texier G et al. *Outbreak definition by change point analysis: a tool for public health decision?* BMC Med Inform Decis Mak 2016;16:280. doi:10.1186/s12911-016-0271-x — https://bmcmedinformdecismak.biomedcentral.com/articles/10.1186/s12911-016-0271-x | Change-point scan in §3.4 |
| 1–4-week multi-model forecasting of the 2018–20 DRC EVD epidemic; **incline → oscillating I → oscillating II → decline** phases and a "multimodal incidence pattern"; forecast uncertainty did **not** decline with accumulating data | Roosa K, Tariq A, Yan P, Hyman JM, Chowell G. J R Soc Interface 2020;17(169):20200447 — https://pmc.ncbi.nlm.nih.gov/articles/PMC7482568/ (accessed 2026-08-25) | Base rate for how often a conflict-setting EVD curve changes regime; why one soft week is not a peak; the persistence of a genuine decline phase once it starts |
| Right-truncation: "case numbers for the most recent epidemic week or day usually appear to be lower than the previous, suggesting a decline of the epidemic. In reality the epidemic curve may still be on the rise" | Nowcast-It toolbox, https://pmc.ncbi.nlm.nih.gov/articles/PMC12737790/ ; *Increasing situational awareness through nowcasting of the reproduction number*, Front Public Health 2024, https://pmc.ncbi.nlm.nih.gov/articles/PMC11371679/ (both accessed 2026-08-25) | The confounder assessment in §3.5 and the artifact-suppression hazard in the simulation |
| Post-outbreak flare-ups from persistent infection in survivors (2021 Butsili cluster genomically linked to the 2018–20 outbreak) | WHO AFRO, *Resurgence of Ebola in North Kivu*, https://afro.who.int/news/resurgence-ebola-north-kivu-democratic-republic-congo ; WHO, https://www.who.int/emergencies/situations/ebola-outbreak-north-kivu-october-2021 (accessed 2026-08-25) | The floor under Uganda's `reacceleration` probability |

---

## 2. Countries included / excluded

| Country | In-repo status | Decision |
|---|---|---|
| **DR Congo** | `spread_summary.json`: country-level **`active`**, last confirmed case **2026-08-22**; **57 of 151 health zones (37.7%)** and 246 of 3,104 health areas across **six** provinces (Ituri 28/36, North Kivu 13/34, Haut-Uélé 6/13, Tshopo 7/23, South Kivu 1/34, Bas-Uélé 2/11). Two newly affected health zones during the anchor week: **Viadana (Bas-Uélé) on 18 Aug** and **Mutwanga (North Kivu) on 21 Aug**. | **Included** |
| **Uganda** | `spread_summary.json`: country-level **`ended`**, last confirmed case **2026-06-21**; MoH declared the outbreak over **2026-07-28**; Africa CDC brief No. 91 (data of 16 Aug) describes DRC as **the only active outbreak setting** and retains Uganda only as a historical continental total. | **Included, with an explicit caveat.** Under a strict "not formally closed" reading Uganda would be **excluded** — it is formally closed and the 42-day window from its last confirmed case closed on 2 August. It is retained because (i) the task explicitly covers cross-border Uganda and four prior rounds carry it, so continuity of the scored series is preserved; (ii) WHO's post-declaration verification runs 28 Jul → **8 September 2026** (WHO DON614 of 1 Aug, restated in DON615 of 14 Aug — `flexible_summary.json[50]`), i.e. **between horizons +2 and +3**; (iii) the salient regime question — post-declaration **re-introduction** — became materially more live this week when Mutwanga became affected (§5.2). Its probabilities are re-introduction probabilities, not epidemic-curve probabilities. |
| **France** | `spread_summary.json`: **`ended`**, first/last case 2026-06-24 — single imported ALIMA physician, recovered and discharged; no secondary transmission | **Excluded** — single imported, recovered case, no transmission chain. Noted per the definition. |
| **Germany** | `spread_summary.json`: `active` but with **no first/last case date** — a single humanitarian worker medically evacuated to a high-level isolation unit; does not appear in WHO's country summary table | **Excluded** — single evacuated case, no local chain. Noted per the definition. |
| **Bas-Uélé** (DRC province) | Second health zone affected (Viadana, 18 Aug); Buta treatment centre still under construction with no water connection and no ambulance; no medicines prepositioned in six western/northern health zones | Not a separate country; an **upward-pressure indicator** for DRC (§3.6). |
| South Sudan, CAR, Republic of Congo, Kenya, Burundi, Rwanda, Angola, Tanzania, Ethiopia, Zambia | WHO priority preparedness countries; no confirmed cases. WHO judges CAR, Uganda and South Sudan at particularly high importation risk (16 Aug); a WHO/Africa CDC/CEMAC meeting in Bangui on 14–15 Aug produced a draft multi-country framework | **Excluded** — at risk, not affected. |

---

## 3. DR Congo — dynamics read

### 3.1 Frame and anchor

- `forecast_date` = **2026-08-25** (Tuesday).
- Horizons = the next four weekly reporting week-endings (**Sunday**, verified §1.1) on/after `forecast_date`.

| horizon | horizon_date | weekday | DRC `days_from_anchor` (anchor 2026-08-22) | Uganda `days_from_anchor` (anchor 2026-07-28) |
|---|---|---|---|---|
| +1 | 2026-08-30 | Sunday | 8 | 33 |
| +2 | 2026-09-06 | Sunday | 15 | 40 |
| +3 | 2026-09-13 | Sunday | 22 | 47 |
| +4 | 2026-09-20 | Sunday | 29 | 54 |

Each horizon is a **point-in-time snapshot** — the regime at `horizon_date` versus the anchor trajectory, not a cumulative "emerged by +k". Probabilities are therefore **not** forced monotone in *k*.

| Country | anchor_date | Cumulative confirmed cases | Cumulative confirmed deaths | Source |
|---|---|---|---|---|
| **DRC** | **2026-08-22** | **5,514** | **2,642** | INSP situation report **N°0100** for the reporting day of 22 August 2026 (published 23 Aug), recorded in `spread_summary.json`; PDF https://insp.cd/wp-content/uploads/2026/08/100.pdf, post https://insp.cd/sitrep-n0100-mvebdb-22-08-2026/. CFR **47.9%**; 1,200 recoveries; 55 new confirmed cases (+1 on data correction) and 36 confirmed deaths of the day. The processed CSV's own 08-22 row is unusable as published (§1.2 R5); the GitHub series' last clean row is 2026-08-20 (5,375 / 2,557) and is fully consistent with it. |
| **Uganda** | **2026-07-28** | **20** | **2** | Uganda MoH dashboard snapshot (`numerical_data_uganda_*.csv`, `dashboard_as_of_date` 2026-07-28, `"Updated 28 days ago"` — scraped today and unchanged). Corroborated by WHO sitrep 12 (data of 2 Aug: 20 confirmed / 2 confirmed, plus 1 probable case and 1 probable death) and by Africa CDC briefs to 16 Aug. |

The DRC anchor is **3 days stale** relative to `forecast_date` (nothing later than the data of 22 August exists in the repository), which is why `days_from_anchor` at +1 is 8 rather than 7.

### 3.2 Weekly incidence (week ending Sunday), allocation A

**Confirmed cases**

| week ending | cases | WoW (per-reporting-day) | days |
|---|---|---|---|
| 2026-07-19 | 460.0 | — | 7 |
| 2026-07-26 | 540.8 | 1.176 | 7 |
| 2026-08-02 | 540.0 | 0.999 | 7 |
| 2026-08-09 | 579.0 | 1.072 | 7 |
| **2026-08-16** | **640.0** | **1.105** | 7 |
| 2026-08-23 | **493** | **0.899** | **6** (Mon–Sat) |

**Confirmed deaths**

| week ending | deaths | WoW | days |
|---|---|---|---|
| 2026-07-19 | 248.0 | — | 7 |
| 2026-07-26 | 271.8 | 1.096 | 7 |
| 2026-08-02 | 270.0 | 0.994 | 7 |
| 2026-08-09 | 304.0 | 1.126 | 7 |
| **2026-08-16** | **367.0** | **1.207** | 7 |
| 2026-08-23 | **264** | **0.839** | **6** |

**Matched-weekday comparison** (removes the day-of-week composition effect entirely):

| comparison | cases | deaths |
|---|---|---|
| Mon–Sat 17–22 Aug vs 10–15 Aug | 493 / 564 = **0.874** | 264 / 314 = **0.841** |
| the same, **excluding Saturday 22 Aug** | 437 / 462 = **0.946** | 228 / 261 = **0.874** |
| artifact-adjusted (§3.5) | 522 / 564 = **0.926** | 274 / 314 = **0.873** |

**Day-of-week correction.** Ratios to the 7-day centred mean, estimated on allocation A from 13 July to 19 August: Mon 0.890, Tue 1.107, Wed 0.998, Thu 0.896, Fri 1.103, Sat 1.130, **Sun 0.875**. Mon–Sat carry 6.125 of 7, so a six-day Mon–Sat total scales up by ×1.1428. **Week ending 23 August: ≈ 563 cases / 302 deaths as reported; ≈ 597 cases / 313 deaths once 22 August is repaired.**

**How big is one noisy week?** The five complete-week case log-ratios are +0.162, −0.001, +0.070, +0.100 and (for the DOW-corrected partial week) −0.128, with **sd 0.099**. The observed drop of −0.128 is therefore **−1.88 sd** as reported and **−1.03 sd** artifact-adjusted (ln 597/640 = −0.070). One week at −1 to −1.9 sd is suggestive; it is not, on its own, a change in regime.

Published daily confirmations, data-dated, 10–22 Aug: 68, **118**, 100, 62, 116, 102, 76, 84, **103**, 82, 85, 83, **56**. Deaths: 50, **67**, 56, 30, 58, 53, 53, 42, 56, 40, 41, 49, 36.

### 3.3 Growth rate, doubling/halving time, Rt proxy

Log-linear regression of log(daily incidence) on time, windows ending at the anchor data day (2026-08-22). All allocations coincide for windows ≤ 35 days.

| metric | window | *r*/day | 95% CI | Td / Th | Rt (15.4/9.3) | Rt (14/9) | Rt (12/5.2) |
|---|---|---|---|---|---|---|---|
| cases | 10 d | −0.0227 | −0.0714 … +0.0260 | 30.6 d halving | 0.69 | 0.71 | 0.76 |
| cases | **14 d** | **−0.0142** | **−0.0429 … +0.0145** | 48.9 d halving | **0.80 [0.47, 1.24]** | 0.81 | 0.84 |
| cases | **21 d** | **+0.0044** | **−0.0111 … +0.0198** | 159 d doubling | **1.07 [0.84, 1.34]** | 1.06 | 1.05 |
| cases | **28 d** | **+0.0041** | **−0.0051 … +0.0133** | 168 d doubling | **1.06 [0.92, 1.22]** | 1.06 | 1.05 |
| cases | 35 d | +0.0045 | −0.0027 … +0.0117 | 153 d doubling | 1.07 | 1.06 | 1.06 |
| deaths | 10 d | −0.0084 | −0.0571 … +0.0404 | 82.9 d halving | 0.88 | 0.89 | 0.90 |
| deaths | **14 d** | **−0.0206** | **−0.0472 … +0.0060** | 33.6 d halving | **0.71 [0.43, 1.10]** | 0.74 | 0.78 |
| deaths | **21 d** | **−0.0008** | **−0.0162 … +0.0145** | flat | **0.99 [0.77, 1.24]** | 0.99 | 0.99 |
| deaths | **28 d** | **+0.0097** | **−0.0002 … +0.0196** | 71.5 d doubling | **1.16 [1.00, 1.33]** | 1.14 | 1.12 |
| deaths | 35 d | +0.0082 | +0.0015 … +0.0148 | 85.0 d doubling | 1.13 | 1.12 | 1.10 |

**Reading.** The 21-, 28- and 35-day case rates are all **+0.004 to +0.005/day with CIs straddling zero** — a flat shelf. The 14-day rate is negative but its CI includes zero, and it is dominated by the fall from the record week plus the corrupt Saturday. Deaths tell the same story one lag behind: still positive on 28–35 days (Rt 1.13–1.16, the 28-day CI's lower bound sitting exactly at 1.00), flat on 21 days, negative on 14.

**Trajectory of the Rt proxy across five runs:** ~1.5–2.1 (2026-07-28) → 1.07–1.38 (08-04) → 1.05–1.27 (08-11) → 1.21–1.50 (08-18) → **1.06–1.07 on 21–28 days, 0.80 on 14 days (08-25)**. Rt has come back to the peak threshold and, on the shortest window, below it — but only on the window that the reporting artifact contaminates most.

### 3.4 Change-point scan (Texier et al. 2016)

Single-break piecewise log-linear fit of log(daily incidence), all windows ending 2026-08-22:

| metric | window | single *r* | best break | *r* before | *r* after | F(2, n−4) |
|---|---|---|---|---|---|---|
| cases | 21 d | +0.0044 | **2026-08-15** | +0.0264 | **−0.0493** | **2.61** |
| cases | 28 d | +0.0041 | 2026-08-17 | +0.0114 | −0.0619 | 2.08 |
| cases | 35 d | +0.0045 | 2026-08-17 | +0.0090 | −0.0588 | 1.64 |
| cases | 42 d | +0.0076 | 2026-07-25 | +0.0326 | +0.0005 | 2.60 |
| deaths | 21 d | −0.0008 | 2026-08-16 | +0.0110 | −0.0409 | 0.84 |
| deaths | 28 d | +0.0097 | 2026-08-15 | +0.0200 | −0.0384 | 2.21 |
| deaths | 35 d | +0.0082 | 2026-08-16 | +0.0129 | −0.0395 | 1.72 |
| deaths | 42 d | +0.0085 | 2026-08-16 | +0.0117 | −0.0369 | 1.85 |

**Every window on both metrics now places its best break on 15–17 August**, and the post-break slope is strongly negative (−0.037 to −0.062/day). That consistency is itself informative — it is the first run in which the two metrics and all four windows agree on a break location and its sign. But **no F reaches significance** (max 2.61 against ≈3.5 for p ≈ 0.05), because the break sits at the very end of the window with only 5–7 post-break days, three of which are compromised. The honest statement is: **a downward break is the best-supported single description of the last week, and it is not yet statistically established.**

### 3.5 Confounder / reporting-artifact assessment

**The 22 August reporting day is incomplete, and by a measurable amount.** From `npi_summary.json` (INSP N°100, data of 22 Aug):

| indicator | 21 Aug | 22 Aug |
|---|---|---|
| Ituri samples received and analysed | **389** (record) | **173** |
| National alerts recorded | 1,656 | 1,164 |
| National contacts to follow (denominator) | 23,492 | 17,127 |
| Ituri contacts to follow | 13,629 | **6,940** — eight Ituri health zones transmitted no data |
| Travellers through points of entry/control | 318,703 | 246,466 |
| Ituri households identified for decontamination | 75 | 51 |

At Ituri's own 22 August positivity of 20.2%, the 17–21 August mean throughput of 318 samples would have yielded **≈ 64 Ituri positives against 35 observed — a shortfall of ≈ 29 cases**, and about 10 deaths (12 of the 35 Ituri positives were deceased). That single repair moves the six-day case total from 493 to 522 and the matched-weekday ratio from 0.874 to **0.926**. **Roughly half of the apparent week-over-week fall in cases is attributable to one incomplete reporting day.**

**Right-truncation and consolidation are upward in this series.** Documented retrospective additions in the anchor fortnight alone: +1 Makiso-Kisangani case backfilled 15 Aug; +1 retrospective Tshopo case on harmonisation 19 Aug; +1 Haut-Uélé case on data correction 22 Aug. The nowcasting literature's standard caution applies exactly: the most recent days of a continuously updated curve systematically under-read.

**Live industrial action, and it widened during the anchor week.** Decontamination workers on strike in Ituri (IPC ring opening collapsed to **7 of 152 expected rings, 4.6%, on 17 Aug**, and was 14 of 57, 24.6%, on 22 Aug); **six Haut-Uélé points of control (Dusu, Apodo, Aungba, PK6 Route Niangara, Gossamu, Magambe) on strike and not reporting from 15 to 22 August**; North Kivu decontamination teams of Butembo, Beni, Katwa and Musienene claiming June–July pay; CREC risk-communication actors in North Kivu and Tshopo unpaid for three months; North Kivu logistics providers' June bonus unpaid. This suppresses *reported* counts now and raises *true* transmission later — a confounder that biases the current read downward and the future read upward.

**Provincial non-reporting is chronic, not exceptional.** 11 Ituri health zones did not report contact data on 16 Aug and South Kivu transmitted none at all; Haut-Uélé and Tshopo transmitted no data at all on 19 Aug; Haut-Uélé's point-of-entry reporting completeness was 45% on 22 Aug; North Kivu's IPC reporting covered 7 of 12 health zones on 22 Aug.

**The death series carries a growing classification backlog.** Ituri treatment-centre deaths still "to be allocated" by health zone: **130 (15 Aug) → 187 (19 Aug) → 206 (20 Aug) → 223 (21 Aug) → 233 (22 Aug)**. Post-mortem community swabbing — which supplies the majority of confirmed deaths (18–35 community deaths per day out of 36–56 total) — is access-limited and was disrupted by the attack wave: 12 swab failures and refusals of safe burial at Bambu, Nyakunde, Rwampara, Aru and Fataki on 22 Aug; a burial team chased with machetes in Kilo. **The apparent death decline is the more artifact-prone of the two.**

**What is *not* an artifact.** Ituri's laboratory pipeline was not degraded from 17 to 21 August — throughput rose to 287, 307, 265, 344, 389 against a 12–16 August mean of 281 — and positivity fell over exactly those days. The deceleration signal rests on days the artifacts do not touch.

### 3.6 Balance of forces

**Downward (toward `peak_decline`)**

- **Epicentre positivity down on rising throughput** (24.6% → 19.8%; peak 30.9% on 15 Aug). Ituri positives 69.0/day → 63.0/day.
- **Response capacity at its outbreak maximum** (WHO 100-day statement, 24 Aug 2026, `flexible_summary.json[36]`): laboratories 1 → 19 with >3,000 samples/day; treatment beds <10 → **>1,300**; >900 health facilities given IPC support; community engagement reaching >2.5 million; **contact follow-up 9% in week 1 → 84% as of 18 August**; >260 WHO experts and >330 t of supplies deployed.
- **Ituri treatment-centre pressure easing**: 965–991 installed beds at **54–55% occupancy** (vs saturation in early August), 14 recoveries and **zero absconding** on 22 Aug (against 14 absconding on 21 Aug), alert verification 84.4% → 89.9% → 95.3% across 20–22 Aug.
- **Ervebo has landed.** ICG released **70,000 doses** (20,000 for a phase-3 BDBV trial, 50,000 for frontline and health workers; Gavi US$7m shipment + US$6m vaccination); **16,520 doses arrived at N'djili on 21 August** of 50,120 expected 21–24 August; compassionate vaccination launched 19 August in Makiso-Kisangani, Kabondo, Mangobo (Tshopo) and Buta (Bas-Uélé) with 2,000 doses. **Heavily discounted here**: protection against *Bundibugyo* virus is not established, no doses had been reported administered as of 24 August, and the first deployments are in the low-incidence periphery rather than Ituri. Any effect on incidence lands at +3/+4 at the earliest.
- 100 days elapsed; three months of sustained transmission in Bunia, Rwampara and Mongbwalu implies some local depletion and behaviour change.

**Upward (toward `reacceleration`)**

- **WHO's own current assessment is that this is not turning.** The 24 August 100-day statement says **"transmission is outpacing control efforts"** and that **"incremental gains will not be enough"**. WHO's report on the data of 16 August states this is now the largest BDBV outbreak ever recorded and the second-largest Ebola outbreak on record, that **transmission has not entered a clear declining phase**, and that the risk of further geographic spread within the country is **very high**.
- **Geographic expansion has not stopped**: Viadana (Bas-Uélé) newly affected 18 Aug, **Mutwanga (North Kivu) newly affected 21 Aug** — 57/151 health zones across six provinces. Haut-Uélé treatment centres are **over capacity** (Isiro 120% confirmed, Wamba 140% suspected); Bas-Uélé's Buta centre is unbuilt, without water connection or ambulance, with no medicines prepositioned in six health zones.
- **A renewed wave of attacks on responders, 17–19 August, across three provinces**: a burial-team member cut with a machete in Butembo (17 Aug); a Ugandan Red Cross convoy attacked in Ituri with one person seriously injured and two ambulances stoned (17 Aug); two volunteers injured at a burial in Haut-Uélé (18 Aug); three volunteers attacked in Beni with equipment destroyed (19 Aug); teams attacked at Kasanga-Tuha (Beni) and Mungamba (Irumu) with vehicles vandalised (19 Aug); two ambulances burned at Aru. In the 2018–19 North Kivu epidemic this exact configuration — violence plus community resistance — produced the February 2019 resurgence and the two "oscillating" phases of Roosa et al. (2020).
- **Control coverage remains structurally poor**: IPC ring opening 4.6–32.7% of identified rings through the week; household decontamination 47–82%; ~80% of new cases arising outside known contact lists; artisanal miners moving between sites with no registration system (AP, 19 Aug; Africanews, 23 Aug); **97% of the deaths reported on 17 August occurred outside treatment centres** (AP via The Canadian Press, 21 Aug).
- **September school reopening.** A medRxiv preprint of 23 August 2026 (Verheyden & Nzanzu Mudogo, https://www.medrxiv.org/content/10.64898/2026.08.20.26360976v1.full) computes a national "introduction pressure" for the September *rentrée* of **10.97 expected infected school-age children (probabilistic median 11.17, 2.5–97.5% range 5.56–20.97)**, ranked highest in Bunia, Rwampara, Nizi, Katwa and Nia-Nia. Unreviewed, and the authors stress these are scenario probabilities, not calibrated forecasts — but it lands squarely in the **+3/+4** window.
- **Artifact rebound.** The suppressed 22 August day and the strike-affected provinces will most likely unwind into the +1 week, mechanically lifting it.

### 3.7 Operational definition of the four regimes at this anchor

The anchor regime is **g₀ = 1.00/week: a flat high shelf** (540–640 cases/week for four weeks; *r*₂₁ = +0.0044/day; Rt 1.06–1.07), carrying an incipient, statistically unestablished downward inflection. Because the curve has *already* flattened, `plateau` cannot mean "the growth flattens". Classification is on the **two-week centred weekly growth ratio** ĝ_k = √(I_{k+1}/I_{k−1}), with I₀ = the week ending 23 August:

| regime | operational threshold (cases) | implied *r*, Rt (GI 15.4/9.3) | meaning |
|---|---|---|---|
| `continued_trend` | ĝ ∈ (0.93, 1.07), level within ±30% (log) of the anchor week, no intervening excursion beyond ±17% (log) | *r* ∈ −0.010 … +0.010/d; Rt ≈ 0.85–1.17 | the same high shelf, still flat |
| `plateau` | ĝ ∈ (0.93, 1.10) but either an excursion beyond ±17% occurred and reverted, **or** the curve has stepped to a distinctly different level (>30% in log) and flattened there | net near-zero growth at the endpoint, shape visibly changed | the curve moved and re-levelled |
| `peak_decline` | ĝ ≤ 0.93 **and** the decline continues into the following week (ĝ_{k+1} ≤ 1.03·ĝ_k) **and** the endpoint is below the running maximum | *r* ≤ −0.010/d; Rt ≤ ~0.85 | the 16 Aug peak followed by a decline still running at the horizon |
| `reacceleration` | ĝ ≥ 1.10 | *r* ≥ +0.014/d; Rt ≥ ~1.24 | the shelf breaks upward |

Death bands are shifted to that series' own volatility: `reacceleration` ĝ ≥ 1.12, `peak_decline` ĝ ≤ 0.91 sustained, `continued_trend` band ±8.5% in log. Requiring the decline to *continue into the following week* is what makes `peak_decline` mean "a clear peak followed by sustained decline" rather than "one low week"; the simulation therefore runs six weeks so the +4 classification can test weeks +5 and +6.

### 3.8 Quantitative anchoring (simulation) and the judgement adjustments applied

`2026-08-25_turning-point-forecast-full_sim.py`, 400,000 paths. Weekly log-growth is AR(1) (φ = 0.30–0.55, base 0.35) around an uncertain control drift δ ~ N(−0.035, 0.060)/week, plus per-week reporting-artifact hazards (harmonisation/backfill dump 12% at +0.15 log; suppression 20% per week but **28% in the +1 week because the strikes and the 22 August under-reporting are live at `forecast_date`**; 65% of suppressions unwinding the following week — the mechanism that generates excursion-and-return `plateau` paths). Deaths are a lagged convolution of the artifact-free case path (weights 0.45/0.35/0.20 at 1/2/3-week lags) blended 60:40 with the death series' own current growth, with additional retrospective-attachment (16%) and swab-suppression (15%) hazards — this enforces the case-to-death lag structurally rather than by fiat.

**Variance budget.** The five observed weekly log-ratios have sd 0.099, and that sd *already contains* the artifacts, so the innovation σ is set to 0.075 and the artifact hazards to a combined sd of 0.074, giving √(0.075² + 0.074²) = 0.105 — matched to the data rather than assumed.

**On the drift prior.** An OLS fit of the five observed weekly log-ratios on week index gives a slope of **−0.040/week²** — weekly growth has been decelerating steadily for five weeks. A naive extrapolation would give δ ≈ −0.13/week; δ̄ = −0.035 is deliberately far more conservative, because (i) WHO's own current assessment is that control is not yet winning, (ii) five points do not support a quadratic, and (iii) the AR(1) already carries the current negative state (ln 580/640 = −0.099) forward through mean reversion.

Simulated `any_substantial_change` across the sensitivity envelope:

| scenario | cases +1..+4 | deaths +1..+4 |
|---|---|---|
| **base** | **0.53 0.58 0.68 0.74** | **0.56 0.61 0.69 0.76** |
| no control drift (δ = 0) | 0.48 0.55 0.65 0.70 | 0.52 0.56 0.64 0.71 |
| strong control (δ = −0.075/wk) | 0.62 0.65 0.76 0.80 | 0.61 0.67 0.76 0.82 |
| no control, wide (σ_δ = 0.09) | 0.54 0.61 0.70 0.76 | 0.52 0.57 0.66 0.73 |
| artifacts off | 0.46 0.47 0.52 0.58 | 0.55 0.54 0.61 0.68 |
| artifacts high | 0.58 0.64 0.75 0.80 | 0.56 0.61 0.69 0.76 |
| anchor week high (I₀ = 620) | 0.50 0.57 0.67 0.72 | 0.39 0.49 0.59 0.66 |
| noisier weeks (σ = 0.15) | 0.67 0.74 0.83 0.88 | 0.57 0.63 0.72 0.79 |
| quieter weeks (σ = 0.08) | 0.54 0.59 0.69 0.75 | 0.56 0.61 0.70 0.76 |
| stronger persistence (φ = 0.55) | 0.56 0.61 0.71 0.76 | 0.58 0.63 0.72 0.78 |
| no artifact reversion | 0.54 0.57 0.66 0.72 | 0.56 0.61 0.69 0.76 |
| tighter / looser continued band | 0.62–0.46 0.66–0.51 0.74–0.63 0.79–0.69 | 0.64–0.49 … |
| stricter peak threshold (0.91) | 0.53 0.58 0.68 0.73 | 0.56 0.61 0.69 0.76 |
| looser reacc threshold (1.07) | 0.54 0.59 0.69 0.74 | 0.56 0.61 0.69 0.76 |
| tight / wide level band | 0.57–0.53 0.63–0.57 0.73–0.65 0.79–0.70 | 0.59–0.55 … |

Base split for cases: continued 0.47/0.42/0.32/0.26, plateau 0.31/0.33/0.43/0.47, peak 0.16/0.14/0.13/0.14, reacceleration 0.06/0.11/0.12/0.13. For deaths: continued 0.44/0.39/0.31/0.24, plateau 0.33/0.41/0.50/0.56, peak 0.21/0.17/0.15/0.14, reacceleration 0.01/0.03/0.04/0.06.

**Judgement adjustments applied on top of the simulation:**

- **`peak_decline` raised at every horizon for cases (0.16/0.14/0.13/0.14 → 0.17/0.20/0.24/0.27).** Four reasons. (i) The AR(1)'s fast mean-reversion to δ makes it hard for a path to stay below −7%/week for two consecutive weeks, which understates the **persistence of a real epidemic decline phase** — the 2018–20 DRC decline phase ran roughly nine weeks once it began (Roosa et al. 2020). (ii) The peak candidate is **already on the board**: unlike last week, `peak_decline` no longer requires a peak to appear first, only for the existing one to consolidate. (iii) The epicentre positivity signal points the same way and is the artifact-resistant one. (iv) The two most relevant sensitivity runs — "strong control" (0.25/0.23/0.21/0.22) and "artifacts off" (0.22/0.21/0.20/0.20) — put the base run at the **low end** of the envelope rather than at its centre.
- **`plateau` cut hard at +3/+4 (0.43/0.47 → 0.32/0.33).** The simulation's level-band mechanic converts ordinary random-walk drift over three to four weeks into "a new shelf", which over-counts. Epidemiologically, a curve that steps down usually keeps stepping down (→ `peak_decline`) rather than flattening after one step. What survives as genuine `plateau` mass is the excursion-and-return path — a strike-suppressed or dump-inflated week that reverts — which is a demonstrated, well-sized mechanism in this series.
- **`reacceleration` raised at +1 (0.06 → 0.10) and held near the simulation thereafter (0.12/0.13/0.14).** Raised at +1 because the artifact rebound from 22 August is close to a mechanical certainty in *direction* and a harmonisation dump is a demonstrated ~12%-per-week hazard of the right size. Held at the far horizons because its drivers — the attack wave, the strikes, Bas-Uélé/Haut-Uélé capacity gaps, the September *rentrée* — are real but mostly **per-week hazards** rather than accumulating ones, and because sustained ≥10%/week growth for a month would imply ~900 confirmed cases/week by 20 September, which no in-repo indicator supports.
- **`continued_trend` held close to the simulation (0.47/0.42/0.32/0.26 → 0.46/0.38/0.31/0.26).** A plateau is intrinsically a more stable anchor than a growth phase, which is why it stays the modal single regime at +1 and +2 despite the incipient turn.
- **Deaths held below cases at every horizon** — the simulation violates the lag constraint at +1 and +2 (0.56 > 0.53, 0.61 > 0.58) because its death process inherits the case path's variance without inheriting its *timing*. Corrected by hand in §3.10.
- **No probability is 0.00 or 1.00 anywhere in the CSV.**

### 3.9 DRC — cases (final)

Anchor: **5,514 cumulative confirmed cases, 2026-08-22**; weekly incidence 540 → 579 → **640 (record, w/e 16 Aug)** → ≈563 reported / ≈597 artifact-repaired (w/e 23 Aug); *r* = **+0.0044/d (21 d, CI −0.0111…+0.0198)** and **+0.0041/d (28 d)**, but **−0.0142/d (14 d)**; Rt proxy **1.07 [0.84, 1.34]** on 21 days, **1.06 [0.92, 1.22]** on 28 days, 0.80 [0.47, 1.24] on 14 days; best change-point 15 August on every window, **not significant** (F ≤ 2.61). Ituri positivity 24.6% → 19.8% on rising throughput; Ituri's share of cumulative cases drifting down (84.8% on 16 Aug → 83.6% on 22 Aug) as North Kivu, Haut-Uélé and Bas-Uélé grow. **State: a flat high shelf at ~580–640 confirmed cases/week, with the epicentre showing the outbreak's first credible deceleration and the periphery still expanding — an incipient inflection, not an established peak, and with the last reported day demonstrably incomplete.**

| horizon | continued_trend | plateau | peak_decline | reacceleration | any_substantial_change |
|---|---|---|---|---|---|
| +1 (2026-08-30) | **0.46** | 0.27 | 0.17 | 0.10 | **0.54** |
| +2 (2026-09-06) | **0.38** | 0.30 | 0.20 | 0.12 | **0.62** |
| +3 (2026-09-13) | 0.31 | 0.32 | 0.24 | 0.13 | **0.69** |
| +4 (2026-09-20) | 0.26 | 0.33 | **0.27** | 0.14 | **0.74** |

`continued_trend` — the shelf holds — is the modal single regime at +1 and +2. From +3 onward `plateau` (the curve steps to a new level and flattens there) narrowly leads, with `peak_decline` closing to within 0.06 by +4. Against the 2026-08-18 prior (0.48 / 0.60 / 0.69 / 0.74) the **total** is almost unchanged, but the story inside it has inverted: last week the change most likely to occur was growth flattening; this week growth has flattened and the change most likely to occur is that flattening turning into a decline.

### 3.10 DRC — deaths (final)

Anchor: **2,642 cumulative confirmed deaths, 2026-08-22** (CFR **47.9%**, up from 47.0% on 15 Aug, 45.5% on 7 Aug and 44.9% on 2 Aug); weekly 270 → 304 → **367 (record, w/e 16 Aug)** → ≈302 reported / ≈313 repaired; *r* = **−0.0008/d (21 d)**, **+0.0097/d (28 d, CI −0.0002…+0.0196)**, −0.0206/d (14 d); Rt proxy **0.99 [0.77, 1.24]** on 21 days and **1.16 [1.00, 1.33]** on 28 days; best change-point 15–16 August, not significant (F ≤ 2.21). Weekly case-fatality of the week 52.5% → 57.3% → 53.5%. **State: the death curve is roughly two weeks behind the case curve and is arriving at its own inflection now — still positive over 28 days, flat over 21, soft over 14. The reported series remains supply-limited by post-mortem community swabbing (18–35 community deaths per day of 36–56 total), which the 17–19 August attacks on burial teams and the 22 August refusals directly suppressed, and it carries a classification backlog that grew from 130 to 233 unallocated Ituri treatment-centre deaths between 15 and 22 August.**

| horizon | continued_trend | plateau | peak_decline | reacceleration | any_substantial_change |
|---|---|---|---|---|---|
| +1 (2026-08-30) | **0.62** | 0.20 | 0.13 | 0.05 | **0.38** |
| +2 (2026-09-06) | **0.51** | 0.25 | 0.17 | 0.07 | **0.49** |
| +3 (2026-09-13) | 0.40 | 0.29 | 0.22 | 0.09 | **0.60** |
| +4 (2026-09-20) | 0.32 | 0.31 | 0.26 | 0.11 | **0.68** |

Held below cases at every horizon (0.38 < 0.54, 0.49 < 0.62, 0.60 < 0.69, 0.68 < 0.74), and by the widest margin at +1, for three reasons: the ~9.3-day onset-to-death delay plus swab-and-confirmation lag means the death curve is still working through the early- and mid-August case rise; the 28-day death *r* is still positive with its CI's lower bound at 1.00 on the Rt scale, while the case 28-day *r* is flat; and the death series' recent fall is the more artifact-prone of the two, so a larger share of its apparent movement should be discounted. `reacceleration` for deaths is held above the simulation's 0.01–0.06 because the death series has its own upside hazards that the case-driven convolution does not see: release of the 233-strong unallocated pool, repeated retrospective death harmonisations (+13 North Kivu on 2 Aug, +7 Haut-Uélé on 30 Jul, +11 Katwa in late July), and a mechanical rise in confirmed community deaths if burial-team access recovers after the attack wave.

---

## 4. Uganda — dynamics read

### 4.1 State

- Cumulative confirmed cases **20**; confirmed deaths **2** (CFR 10.0%); 18 recoveries; **0** current admissions; **0** contacts under active follow-up since 13 July, all 831 contacts identified since the start having completed 21-day follow-up. 594 alerts verified, 3,525 persons tested, 5,465 travellers screened. Dashboard as-of **2026-07-28**, **"Updated 28 days ago"** — scraped today, unchanged for four weeks.
- **New confirmed cases 0 on every reported day from 2026-06-22 to 2026-07-28 — 37 consecutive reported zero-incidence days.** Last confirmed case **2026-06-21**; **65 days** to `forecast_date`. Last confirmed patient discharged 16 July.
- **Outbreak declared over 2026-07-28** by the Uganda MoH; WHO's post-declaration verification monitoring runs 42 days from that date, to **8 September 2026** — between horizons **+2 and +3**. WHO reported on 16 August that Uganda had recorded **31 consecutive days without a new confirmed case** since the last patient's discharge, all contacts cleared, while keeping Uganda at **high risk of reintroduction**.
- Africa CDC brief No. 91 (data of 16 Aug) describes **DRC as the only active outbreak setting**.
- No growth rate, doubling time or Rt is estimable from 37 zero days. **State: quiescent, formally closed, under WHO verification for two more weeks.** The salient regime change is `reacceleration` — renewed sustained reported transmission.

### 4.2 Re-introduction hazard

**Base rate.** Zero detected cases in 9.3 weeks since the last case. A Jeffreys posterior mean for a Poisson weekly rate with 0 events in T weeks is 0.5/T = **0.054/week**; the rule-of-three 95% upper bound is 0.32/week. That over-states the current configuration: the chain was fully reconstructed, every contact cleared 21-day follow-up, and 65 days have elapsed — more than seven BDBV incubation periods (8.5 d, Nash 2024).

**Pressure that keeps it off the floor — and one component rose materially this week.**

- **Mutwanga (North Kivu) became a newly affected health zone on 21 August 2026** — its first confirmed case of the outbreak. `cross_border__poe_passengers__static.csv` maps Mutwanga to the **Mpondwe** point of entry at **1,047 passengers/day (7,326/week)**, the **second-highest** of the seven monitored DRC–Uganda crossings and the main Beni–Kasese corridor into Uganda's Bwera area. With an 8.5-day incubation plus detection lag, an exportation seeded there would surface in Uganda in **early-to-mid September — horizons +2 to +4**.
- Other border health zones remain active as of the anchor day: **Beni, Butembo, Katwa and Tchomia all have last confirmed cases dated 22 August**; Ariwara 17 August; Aru 9 August; Mahagi 27 July; Boga and Adja silent since late July.
- Cross-border flow on the corridors that are hottest on the DRC side: Kamango/Busunga 1,308/day, **Mutwanga/Mpondwe 1,047**, Mahagi/Goli 593, Aru/Vurra 566, Ariwara/Odramacaku 448, Boga/Ntoroko 264, Binza/Busanza 131 (Imperial College MRC GIDA report of 18 May 2026; mirror `checked_at` 2026-07-27, **unchanged this run**). This is a static May snapshot of *formal* flow; informal crossings are WHO's stated residual pathway.
- Two ambulances were burned at **Aru**, on the Ugandan border, during the 17–19 August attack wave; DRC-side point-of-entry providers remain unpaid in Ituri, North Kivu and Haut-Uélé, with six Haut-Uélé points of control on strike and not reporting through 22 August.
- Quiescence is not extinction: the 2021 Butsili cluster was genomically linked to the 2018–20 North Kivu/Ituri outbreak, i.e. a flare-up from persistent infection in a survivor rather than a new zoonosis (WHO). Uganda has 18 survivors, the earliest discharged around June 2026.

**Offsetting downward pressure.** Sixty-five case-free days; a completed and verified 42-day window; a fully cleared contact base; mobile laboratories at Bwera and Arua with <24 h sample transport; task forces in all high-risk districts; community-based surveillance continuing. **DRC's national incidence has stopped growing**, so exportation pressure is flat rather than rising as it was last week. Because this is a forecast of *reported* cases, strong detection raises both the probability that a true importation appears in the reported curve **and** the probability that it is contained fast.

**Assembled hazard.** Weekly probability of ≥1 newly reported confirmed case in Uganda ≈ **0.05**, unchanged from last week: seven more case-free days and flat rather than rising DRC incidence pull down; Mutwanga on the Mpondwe corridor pushes up. Conditional split of such an event: ~40% establishes renewed sustained transmission in force at the horizon (`reacceleration`), ~48% is an isolated case contained on detection so incidence nets back to flat (`plateau`), ~12% a small cluster that visibly peaks and is extinguished inside the window (`peak_decline`). Because a chain seeded early persists, the **snapshot** probability of `reacceleration` accumulates across horizons — 1 − exp(−0.02 t) for t = 0.71, 1.71, 2.71, 3.71 weeks gives 0.014 / 0.034 / 0.053 / 0.072 — while the transient-blip probabilities stay roughly per-week. The +4 figure is rounded up to 0.08 for the Mutwanga lead time.

### 4.3 Uganda — cases (final)

Anchor: **20 cumulative confirmed cases, 2026-07-28**; 0 new cases on 37 consecutive reported days; **65 days** since the last confirmed case; formally closed, WHO verification to 8 September. **State: quiescent.**

| horizon | continued_trend | plateau | peak_decline | reacceleration | any_substantial_change |
|---|---|---|---|---|---|
| +1 (2026-08-30) | 0.95 | 0.02 | 0.01 | 0.02 | **0.05** |
| +2 (2026-09-06) | 0.94 | 0.02 | 0.01 | 0.03 | **0.06** |
| +3 (2026-09-13) | 0.91 | 0.03 | 0.01 | 0.05 | **0.09** |
| +4 (2026-09-20) | 0.88 | 0.03 | 0.01 | 0.08 | **0.12** |

Identical to last week at +1, +2 and +3 and one point higher at +4 — a deliberate near-hold. The extra week of quiescence and the flattening of DRC incidence argue for a cut; Mutwanga's first case on the second-busiest crossing, with a lead time that lands at +3/+4, argues for a rise. They very nearly offset.

### 4.4 Uganda — deaths (final)

Anchor: **2 cumulative confirmed deaths, 2026-07-28**; static since early June. WHO additionally carries 1 probable death (3 total deaths, CFR 14.3% on 21 total cases) — the confirmed series is used, consistent with the DRC arm. **State: quiescent.**

| horizon | continued_trend | plateau | peak_decline | reacceleration | any_substantial_change |
|---|---|---|---|---|---|
| +1 (2026-08-30) | 0.97 | 0.01 | 0.01 | 0.01 | **0.03** |
| +2 (2026-09-06) | 0.96 | 0.01 | 0.01 | 0.02 | **0.04** |
| +3 (2026-09-13) | 0.95 | 0.01 | 0.01 | 0.03 | **0.05** |
| +4 (2026-09-20) | 0.93 | 0.02 | 0.01 | 0.04 | **0.07** |

Below cases at every horizon, and by roughly the CFR-times-lag factor: a death regime change requires a case first, then survival of the ~9.3-day onset-to-death delay, on Uganda's observed 10% confirmed CFR (14.3% including probables).

---

## 5. Leading indicators to watch before the next round

1. **Ituri test positivity against sample throughput** (`npi_summary.json`, daily). The decisive artifact-resistant signal. Two more weeks below 20% on ≥300 samples/day would move `peak_decline` up sharply; a return above 25% would move `reacceleration` up.
2. **Whether 22 August is revised upward.** If the consolidated 22 August figure lands near 85 rather than 55, roughly half the apparent weekly fall disappears and `continued_trend` strengthens.
3. **North Kivu's trajectory and the Mutwanga chain.** North Kivu ran 11–26 confirmed cases/day through the anchor week while Ituri's share of daily cases fell to 63.6%. A North Kivu acceleration would offset an Ituri decline nationally — and Mutwanga is the Uganda corridor.
4. **Newly affected health zones.** 55 (16 Aug) → 56 (18 Aug, Viadana) → 57 (21 Aug, Mutwanga). Zero new zones for two weeks would be the first structural sign of containment.
5. **Resolution of the pay disputes.** Six Haut-Uélé points of control, the Ituri and North Kivu decontamination teams and the CREC actors. Resolution lifts both true control and reported completeness; escalation suppresses reporting and raises transmission.
6. **Ervebo doses actually administered**, and whether the phase-3 BDBV trial enrols. As of 24 August no doses had been reported administered anywhere.
7. **The unallocated Ituri treatment-centre death pool** (130 → 233 between 15 and 22 Aug) and the post-mortem swab rate against death alerts — the two things that determine whether the death curve's softness is real.
8. **Attacks on responders.** Another cluster on the scale of 17–19 August would be the clearest single predictor of a rebound, on the 2018–19 North Kivu precedent.
9. **September school reopening** in Bunia, Rwampara, Nizi, Katwa and Nia-Nia, from early September — bearing on +3/+4.

## 6. Key uncertainties

- **One partial week is a thin basis for a turn.** The observed drop is −1.9 sd of the historical weekly log-ratio as reported and only −1.0 sd once repaired, and no change-point test reaches significance. The single most likely way this forecast is wrong is that the week ending 23 August consolidates upward and the shelf simply continues.
- **The anchor week itself is estimated, not observed.** Only six of its seven days are reported and one of those six is incomplete; the full-week figure could plausibly be anywhere from 560 to 620.
- **The `plateau` / `peak_decline` boundary is the least robust judgement here.** Whether a curve that steps down and flattens is called `plateau` or a decline that is still running is called `peak_decline` depends on thresholds that the sensitivity runs move by ±0.05.
- **WHO and the reported curve disagree.** WHO's 24 August statement says transmission is outpacing control; the reported curve says it has stopped growing. Both can be true — the reported curve is under-ascertained and WHO is assessing true transmission — but if WHO is right about the underlying dynamics, the reported softening is a surveillance artifact and `reacceleration` is under-priced.
- **The death series' artifacts are larger than the case series'** and run in both directions (swab suppression down, harmonisation and pool release up), so its regime read carries wider effective uncertainty than the probabilities alone convey.
- **Uganda's inclusion is a judgement call**, and after 8 September the WHO verification window closes; if the repository's Uganda dashboard remains frozen, a re-introduction could appear in WHO or Africa CDC reporting before it reaches the in-repo series.
- **Ervebo's effect against Bundibugyo virus is unknown.** It is treated here as a modest, lagged down-force with wide uncertainty, not as a step change.

## 7. Self-check (run by `…_write_csv.py`; output `SELF-CHECK: PASS`)

- `continued_trend + any_substantial_change = 1` at all 16 (country, metric, horizon) cells — checked to ±0.01.
- `any_substantial_change = plateau + peak_decline + reacceleration` at all 16 cells — checked to ±0.01.
- All 80 probabilities strictly inside (0, 1); none is 0.00 or 1.00.
- `deaths any_substantial_change ≤ cases any_substantial_change` at every horizon for both countries.
- 40 rows per country, 80 rows total; header exactly `forecast_date,anchor_date,days_from_anchor,country,metric,event,horizon,horizon_date,probability`.
- No monotonicity is imposed across horizons; each is an endpoint comparison against the anchor trajectory.
- Every outbreak figure in this document traces to an in-repo file named in §1.1; every method and parameter taken from the web is cited with a URL in §1.3.
