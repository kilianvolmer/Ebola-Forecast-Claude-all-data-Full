# Turning-point / regime-change forecast — 2026 Bundibugyo virus disease outbreak (DR Congo; cross-border Uganda)

**forecast_date:** 2026-09-01 (Tuesday, run context)
**Output CSV:** `/home/user/Ebola-Forecast-Claude-all-data-Full/forecasts/turning_points/2026-09-01_full.csv` (80 rows = 2 countries × 2 metrics × 5 events × 4 horizons)

**Scripts (this run):**
- `/home/user/Ebola-Forecast-Claude-all-data-Full/reasoning/2026-09-01_turning-point-forecast-full_analysis.py` — series reconstruction and repair, validation against the INSP-published daily figures, weekly incidence, matched-weekday ratios, day-of-week decomposition, log-linear *r*, doubling/halving time, Wallinga–Lipsitch Rt proxy, single-break change-point scan, provincial laboratory positivity, horizon construction
- `/home/user/Ebola-Forecast-Claude-all-data-Full/reasoning/2026-09-01_turning-point-forecast-full_analysis2.py` — day-of-week-adjusted series and change-point re-run, block growth rates, renewal-equation (Cori) Rt, rolling 7-day totals and drawdown, provincial split of daily confirmations
- `/home/user/Ebola-Forecast-Claude-all-data-Full/reasoning/2026-09-01_turning-point-forecast-full_sim.py` — Monte-Carlo regime classifier (400k paths, 19 sensitivity scenarios), volatility-calibrated to this series' own weekly log-ratio spread
- `/home/user/Ebola-Forecast-Claude-all-data-Full/reasoning/2026-09-01_turning-point-forecast-full_write_csv.py` — CSV emitter with the coherence self-check built in (prints `SELF-CHECK: PASS`)
- `/home/user/Ebola-Forecast-Claude-all-data-Full/reasoning/2026-09-01_turning-point-forecast-full_frame.json` — anchors, horizon dates and the headline weekly figures, written by the analysis script

This forecast estimates **P(the shape of the curve changes)** — a regime classification. It is **not** a forecast of case or death counts, of geographic spillover, or of under-ascertainment.

---

## 0. Headline change from the 2026-08-25 prior: the turn held, and it is now two full weeks old

Last week's read was "an incipient, statistically unestablished downward inflection, with the last reported day demonstrably incomplete", and the single named way for that read to be wrong was that "the week ending 23 August consolidates upward and the shelf simply continues". **It did not.** The 22 August day consolidated at 56, not at the ≈85 a full reporting day would have implied, and the following complete week fell again:

> **Weekly confirmed cases (week ending Sunday):** 540.8 (26 Jul) → 540.0 (2 Aug) → 579.0 (9 Aug) → **640.0 (16 Aug — the peak)** → **563.0 (23 Aug, −12.0%)** → **516.0 (30 Aug, −8.3%)**
> **Weekly confirmed deaths:** 271.8 → 270.0 → 304.0 → **367.0 (16 Aug — the peak)** → **302.0 (23 Aug, −17.7%)** → **270.0 (30 Aug, −10.6%)**

Both weeks are **complete seven-day weeks** built from data-dated INSP situation reports N°095–N°108, and the reconstructed daily increments reproduce every INSP-published daily figure for 16–30 August exactly (§1.2). There is no right-truncation in the anchor week: sitrep N°108 for the reporting day of 30 August was published on 31 August, the day before `forecast_date`.

Four consequences, and they again change the structure of the forecast.

1. **The anchor regime is no longer a plateau; it is a decline.** *r* over 21 days is **−0.0144/day (95% CI −0.0270 … −0.0017)** on the day-of-week-adjusted case series — the first window in this outbreak whose confidence interval **excludes zero on the downside**. The renewal-equation Rt has run **1.22 (w/e 16 Aug) → 0.98 (23 Aug) → 0.88 (30 Aug)** for cases and **1.35 → 0.98 → 0.86** for deaths. Rolling-7 cases are **21.3%** below their outbreak maximum (656 on 17 Aug), rolling-7 deaths **26.4%** below theirs.
2. **The signal survives the artifact tests, and the artifacts this week point the other way.** Ituri new-sample test positivity fell for a second period — **24.6% (12–16 Aug) → 19.8% (17–22 Aug) → 17.8% (25–30 Aug)** — on flat-to-higher throughput (281 → 294 → 281 samples/day). North Kivu positivity fell **13.5% → 9.3%** while its throughput *rose* from 132 to 182 samples/day. National alerts recorded rose from 1,164–1,656/day in the previous week to **1,539–2,371/day**; contacts to follow rose from 17,127–23,492 to 21,959–28,372; Ituri post-mortem swab coverage rose from **63.1% to 71.4%** of death alerts. Surveillance effort went **up** while confirmations went down. That combination cannot be manufactured by under-reporting.
3. **But the decline is decelerating, and the last eight days are internally flat.** The two weekly ratios are 0.880 then 0.917 — the fall is losing about 4 percentage points of pace per week. On the day-of-week-adjusted daily series, every change-point scan now places its best break at **21–22 August with a *positive* post-break slope (+0.016 to +0.026/day)**: i.e. the step down happened in the week to 23 August and the eight days since have been flat around 74 adjusted cases/day, not falling further.
4. **Geographic expansion did not stop; it accelerated.** Three newly affected health zones in the anchor week — **Ganga (Bas-Uélé) on 24 August, Biena and Manguredjipa (both North Kivu) on 26 August** — taking the national count from 57 to **60 of 151 health zones (39.7%)** across the same six provinces, against two new zones the week before.

**Consequence for the classification, and it is structural.** Last week `continued_trend` meant "the high shelf holds". This week it means **"the shallow decline persists at roughly its current pace"**. `plateau` now means **the decline stalls** — the curve levels off relative to now — and it is the single most likely alternative. `peak_decline` can no longer mean "a peak appears", because it already has: it now means **the decline consolidates into a clear, sustained, materially steeper fall**. `reacceleration` means the decline reverses. The operational thresholds are set out in §3.7 and every probability in the CSV is an endpoint comparison against *that* anchor trajectory.

---

## 1. Sources

### 1.1 In-repo outbreak figures — every outbreak number below traces to one of these

| File | Content used | Latest date in file |
|---|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | DRC national cumulative confirmed cases / deaths / recoveries / suspects in isolation, daily | rows to **2026-08-30**; last trustworthy GitHub-mirror row **2026-08-28** (5,945 / 2,862) |
| `data/processed/DRC_numerical_data_daily_metadata.json` | Provenance: INRB-UMIE/BDBV2026-Data `insp_sitrep/processed` CSVs with per-file blob SHAs and raw URLs (`latest_date` **2026-08-28**, cases 5,945 / deaths 2,862 / recoveries 1,327); the `insp_fallback` and `insp_gap_fallbacks` blocks that expose all 16 bad fallback rows, with INSP post and PDF URLs (this round: N°101, 105, 107, 108) | — |
| `data/spread-summaries/spread_summary.json` (76 location records) | Country / province / health-zone status and last-confirmed-case dates; **data-dated** INSP sitrep N°094–**N°108** national totals, daily new cases and deaths, community-vs-treatment-centre death split, provincial distribution of the day's confirmations, newly affected health zones | data of **2026-08-30**; `report_history` to publication date **2026-08-31** |
| `data/context-summaries/context_summary.json` (209 records) | Reporting cadence (`report_history`), laboratory throughput and positivity, point-of-entry reporting completeness, contact-follow-up rates by province, strike and security incidents | data of **2026-08-30** |
| `data/npi-summaries/npi_summary.json` (160 records) | Daily samples analysed and positivity by province, alerts recorded/verified/validated, contact follow-up denominators, safe-and-dignified-burial death alerts and post-mortem swabs, decontamination, IPC, points of entry | data of **2026-08-30** |
| `data/pharma-summaries/pharma_summary.json` (82 records) | Bed capacity and occupancy by province, admissions/exits/recoveries, Ervebo vaccination start (Buta 26 Aug, Kisangani 27 Aug) | data of **2026-08-30** |
| `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda daily new + cumulative confirmed cases (66 rows) | **2026-07-28** |
| `data/processed/uganda/numerical_data_uganda_numerical_values.csv` + `…_metadata.json` | Uganda snapshot: cumulative deaths, recoveries, admissions, contacts, testing, travellers; `dashboard_as_of_date` 2026-07-28, `dashboard_updated_relative` **"Updated 35 days ago"** — i.e. scraped today (2026-09-01) and unchanged for five weeks | 2026-07-28 |
| `data/web_research/{flexible,effectiveness,acceptance,other_findings}_summary.json` + `*screened_sources.json` | Second IHR Emergency Committee meeting report; WHO DON616; ECDC CDTR week 35; WHO's declaration of the end of Uganda's outbreak; Ervebo deployment; school-reopening introduction pressure; IOM Population Mobility Mapping; community resistance and attacks | `date_accessed` **2026-09-01**, latest publication **2026-08-31** |
| `data/raw/bdbv2026_mobility_data/README_bdbv2026_mobility_data.md` + `data/cross-border-movements/processed/cross_border__poe_passengers__static.csv` + `manifest.json` | Uganda-bound point-of-entry passenger volumes for the 7 monitored PoEs mapped to DRC health zones; OSRM travel-time, IOM DTM and Flowminder OD structure | source report **2026-05-18**; mirror `manifest.checked_at` **2026-07-27T00:18:32Z** (**unchanged this run**) |
| `reasoning/2026-08-25_turning-point-forecast-full.md` | Prior round — used as a prior and as the source of the series-repair and day-of-week methodology, not copied | 2026-08-25 |

**Reporting cadence verified against the newest situation-report dates.** `spread_summary.json` `report_history` gives WHO AFRO report dates 2026-05-24, 05-31, 06-07, 06-14, 06-21, 06-28, 07-05, 07-26, 08-02, **08-16** — every one a **Sunday** (only the first report of the outbreak, 18 May, is a Monday). **Week-ending = Sunday, confirmed.** INSP publishes daily and its `report_history` pairs each publication date with the previous day's data; the newest entry is publication **2026-08-31 ↔ data of 2026-08-30** (sitrep N°108).

### 1.2 Series repair and validation

The processed CSV mixes two provenances: the GitHub mirror of the INSP sitrep CSVs (clean, `latest_date` 2026-08-28) and an INSP-PDF grid scraper used as a fallback whose **indicator labelling is unreliable and differs from day to day**. `metadata.json` names every fallback row. Repairs R1–R5 are carried over from the 2026-08-25 round; R6–R8 are new.

| # | Defect | Repair | Evidence |
|---|---|---|---|
| R1–R5 | 08-05/08-06 mis-scrapes of the "new in 24 h" panel; the 08-08-labelled row is publication-dated; 08-12/13/14 swap deaths and recoveries; deaths missing 08-16 and mis-placed 08-18; 08-21/08-22 transpose cases and deaths | as documented in the 2026-08-25 reasoning file | `insp_gap_fallbacks`; `spread_summary.json` |
| **R6** | The **08-23, 08-27 and 08-29** fallback rows put the **death** total in the case column (2,680 / 2,824 / 2,911); the case totals are absent | Cases **5,584 / 5,863 / 6,041**, deaths **2,680 / 2,824 / 2,911** | INSP N°101, N°105, N°107 in `spread_summary.json`; each interpolates exactly between the clean GitHub rows either side |
| **R7** | The **08-30** fallback row reads "39" as cumulative cases and "6,100" as cumulative recoveries (`insp_fallback` block; post `https://insp.cd/sitrep-n108-mvebdb-30-08-2026/`) | Cases **6,100**, deaths **2,950** | INSP N°108 reports 59 new confirmed cases and 39 confirmed deaths of the day: 6,041 + 59 = **6,100** and 2,911 + 39 = **2,950**. "39" in the scraped grid is the day's *death* count and "6,100" the *cumulative case* total; both indicator labels are wrong |
| **R8** | The GitHub mirror's **08-25** death value (2,755) is inconsistent with both neighbours | **2,744** ( = 2,715 + 29 = 2,786 − 42) | INSP N°103, whose key-messages box itself repeats the previous day's totals — a known internal inconsistency in that report. The 11-death discrepancy cancels inside every weekly total used here |

**Validation.** The repaired series reproduces **all fifteen** INSP-published daily figures for 16–30 August to within one case on the two days INSP itself footnotes as carrying a retrospective correction (19 August, +1 Tshopo case on harmonisation; 22 August, +1 Haut-Uélé case on data correction). Script output: `mismatches beyond ±1: 0`.

**Harmonisation allocation.** As in the previous rounds, the 22 July increment (+369 cases / +236 deaths, the day INSP integrated the harmonised Ituri and North Kivu provincial databases) is replaced by the mean of 20, 21, 23 and 24 July — **allocation A**. Every window used in this round's read (≤ 42 days ending 30 August) is unaffected by the choice.

### 1.3 Methods taken from the web (how to forecast — **no** current-outbreak figures taken from the web)

| Method | Source | Used for |
|---|---|---|
| *r* → R mapping under a gamma generation interval, R = (1 + rκμ)^(1/κ), κ = (σ/μ)² | Wallinga J, Lipsitch M. *How generation intervals shape the relationship between growth rates and reproductive numbers.* Proc R Soc B 2007;274(1609):599–604. doi:10.1098/rspb.2006.3754 — https://royalsocietypublishing.org/doi/10.1098/rspb.2006.3754 (accessed 2026-09-01) | Rt proxy, §3.3 |
| Renewal-equation Rt with a sliding 7-day window and a discretised gamma generation interval | Cori A, Ferguson NM, Fraser C, Cauchemez S. *A new framework and software to estimate time-varying reproduction numbers during epidemics.* Am J Epidemiol 2013;178(9):1505–12. doi:10.1093/aje/kwt133 — https://academic.oup.com/aje/article/178/9/1505/89262 (accessed 2026-09-01) | Weekly Rt trajectory, §3.3 |
| Pooled EVD serial interval **15.4 d (95% CI 13.2–17.5)**, mean SI 15.3 ± 9.3 sd (= generation time); incubation 8.5 d; onset-to-death **9.3 d**; onset-to-recovery 13.0 d | Nash RK et al. *Ebola virus disease mathematical models and epidemiological parameters: a systematic review and meta-analysis.* Lancet Infect Dis 2024. doi:10.1016/S1473-3099(24)00374-8 — https://www.thelancet.com/journals/laninf/article/PIIS1473-3099(24)00374-8/ (accessed 2026-09-01) | GI for both Rt estimators (15.4/9.3 primary; 14/9 and 12/5.2 as sensitivity); the case-to-death lag structure and the Uganda re-introduction lead time |
| Single-break piecewise regression / change-point analysis to demarcate outbreak phases | Texier G et al. *Outbreak definition by change point analysis: a tool for public health decision?* BMC Med Inform Decis Mak 2016;16:280. doi:10.1186/s12911-016-0271-x — https://bmcmedinformdecismak.biomedcentral.com/articles/10.1186/s12911-016-0271-x (accessed 2026-09-01) | Change-point scan, §3.4 |
| 1–4-week multi-model forecasting of the 2018–20 DRC EVD epidemic; **incline → oscillating I → oscillating II → decline** phases and a "multimodal incidence pattern"; forecast uncertainty did **not** decline with accumulating data; once the decline phase began it ran roughly nine weeks | Roosa K, Tariq A, Yan P, Hyman JM, Chowell G. J R Soc Interface 2020;17(169):20200447 — https://pmc.ncbi.nlm.nih.gov/articles/PMC7482568/ (accessed 2026-09-01) | Base rate for how often a conflict-setting EVD curve changes regime; the two-state drift mixture in the simulation (§3.8); why a two-week decline is not yet an established decline phase |
| Right-truncation: "case numbers for the most recent epidemic week or day usually appear to be lower than the previous, suggesting a decline of the epidemic. In reality the epidemic curve may still be on the rise" | Nowcast-It toolbox, https://pmc.ncbi.nlm.nih.gov/articles/PMC12737790/ ; *Increasing situational awareness through nowcasting of the reproduction number*, Front Public Health 2024, https://pmc.ncbi.nlm.nih.gov/articles/PMC11371679/ (both accessed 2026-09-01) | The confounder assessment, §3.5 |
| Post-outbreak flare-ups from persistent infection in survivors (2021 Butsili cluster genomically linked to the 2018–20 outbreak) | WHO AFRO, *Resurgence of Ebola in North Kivu*, https://afro.who.int/news/resurgence-ebola-north-kivu-democratic-republic-congo ; WHO, https://www.who.int/emergencies/situations/ebola-outbreak-north-kivu-october-2021 (accessed 2026-09-01) | The floor under Uganda's `reacceleration` probability, §4.2 |

Institutional documents used only for **qualitative** direction (their in-repo record is `data/web_research/flexible_summary.json`): the second IHR Emergency Committee meeting report of 28 August 2026 (https://reliefweb.int/report/democratic-republic-congo/second-meeting-ihr-emergency-committee-epidemic-ebola-bundibugyo-virus-disease-democratic-republic-congo-meeting-report-28-august-2026), the DG's updated Temporary Recommendations of 24 August 2026 (https://www.who.int/news/item/24-08-2026-second-meeting-of-the-ihr-emergency-committee-on-the-epidemic-of-ebola-bundibugyo-virus-disease-in-the-democratic-republic-of-the-congo-temporary-recommendations), WHO DON616 of 28 August 2026 (https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON616), and ECDC CDTR week 35 (https://www.ecdc.europa.eu/sites/default/files/documents/communicable-disease-threats-report-week-35-2026.pdf).

---

## 2. Countries included / excluded

| Country | In-repo status | Decision |
|---|---|---|
| **DR Congo** | `spread_summary.json`: country-level **`active`**, last confirmed case **2026-08-30**; **60 of 151 health zones (39.7%)** and 246 of 3,104 health areas across six provinces (Ituri 28/36, North Kivu 15/34, Haut-Uélé 6/13, Tshopo 7/23, South Kivu 1/34, Bas-Uélé 3/11). Three newly affected zones in the anchor week: **Ganga (Bas-Uélé) 24 Aug**, **Biena and Manguredjipa (North Kivu) 26 Aug**. | **Included** |
| **Uganda** | `spread_summary.json`: country-level **`ended`**, last confirmed case **2026-06-21**; MoH declared the outbreak over 2026-07-28; **WHO declared the outbreak over in the last week of August** — ECDC CDTR week 35 dates the WHO declaration to **25 August**, Euronews and AFP to **27 August**, Al Jazeera variously to 26 and 28 August (`other_findings_summary[10]` logs the discrepancy as unresolved). The 42-day verification window has therefore **closed**. | **Included, with an explicit caveat.** Under a strict "not formally closed" reading Uganda would now be **excluded** — it is closed by both the national MoH and WHO. It is retained because (i) the task names cross-border Uganda and five prior rounds carry it, preserving continuity of the scored series; (ii) the salient regime question — post-declaration **re-introduction** — is live and, in WHO's own second IHR EC report (28 Aug), Uganda is the **highest-ranked** re-introduction risk. Its probabilities are re-introduction probabilities, not epidemic-curve probabilities. |
| **France** | `spread_summary.json`: **`ended`**, first/last case 2026-06-24 — single imported ALIMA physician, recovered and discharged; no secondary transmission | **Excluded** — single imported, recovered case, no transmission chain. Noted per the definition. |
| **Germany** | `spread_summary.json`: `active` but with **no first/last case date** — a single humanitarian worker medically evacuated to the Frankfurt high-level isolation unit; does not appear in WHO's country summary table | **Excluded** — single evacuated case, no local chain. Noted per the definition. |
| South Sudan, CAR, Republic of Congo, Kenya, Burundi, Rwanda, Angola, Tanzania, Ethiopia, Zambia | Priority preparedness countries; no confirmed cases. The second IHR EC report publishes BVD readiness scores (CAR 38%, Republic of Congo 50%, Tanzania 53%, Angola 64%, South Sudan 65%, Zambia 70%, Rwanda 94%) and ranks South Sudan the highest importation risk after Uganda | **Excluded** — at risk, not affected. |

---

## 3. DR Congo — dynamics read

### 3.1 Frame and anchor

- `forecast_date` = **2026-09-01** (Tuesday).
- Horizons = the next four weekly reporting week-endings (**Sunday**, verified §1.1) on/after `forecast_date`.

| horizon | horizon_date | weekday | DRC `days_from_anchor` (anchor 2026-08-30) | Uganda `days_from_anchor` (anchor 2026-07-28) |
|---|---|---|---|---|
| +1 | 2026-09-06 | Sunday | 7 | 40 |
| +2 | 2026-09-13 | Sunday | 14 | 47 |
| +3 | 2026-09-20 | Sunday | 21 | 54 |
| +4 | 2026-09-27 | Sunday | 28 | 61 |

Each horizon is a **point-in-time snapshot** — the regime at `horizon_date` versus the anchor trajectory, not a cumulative "emerged by +k". Probabilities are therefore **not** forced monotone in *k*.

| Country | anchor_date | Cumulative confirmed cases | Cumulative confirmed deaths | Source |
|---|---|---|---|---|
| **DRC** | **2026-08-30** | **6,100** | **2,950** | INSP situation report **N°108** for the reporting day of 30 August 2026 (published 31 Aug), recorded in `spread_summary.json`; post https://insp.cd/sitrep-n108-mvebdb-30-08-2026/ (PDF URL in `metadata.json` `insp_fallback`). CFR **48.4%**; 59 new confirmed cases (Ituri 44, North Kivu 8, Haut-Uélé 6, Bas-Uélé 1) and 39 confirmed deaths of the day (19 community swab-confirmed, 20 intra-CTE); no newly affected health zone. The processed CSV's own 08-30 row is unusable as published (§1.2 R7); the GitHub mirror's last clean row is 2026-08-28 (5,945 / 2,862) and is fully consistent with it. |
| **Uganda** | **2026-07-28** | **20** | **2** | Uganda MoH dashboard snapshot (`numerical_data_uganda_*.csv`, `dashboard_as_of_date` 2026-07-28, `"Updated 35 days ago"` — scraped today, unchanged). Corroborated by Africa CDC briefs (20 confirmed / 2 deaths / 18 recoveries / 1 affected district, retained only as a historical continental total) and by the WHO end-of-outbreak declaration reporting of 25–28 August. |

The DRC anchor is **2 days stale** relative to `forecast_date`, which is why `days_from_anchor` at +1 is 7 rather than 5. This is the freshest anchor of any round so far.

### 3.2 Weekly incidence (week ending Sunday), allocation A

**Confirmed cases**

| week ending | cases | WoW | days |
|---|---|---|---|
| 2026-07-19 | 460.0 | — | 7 |
| 2026-07-26 | 540.8 | 1.176 | 7 |
| 2026-08-02 | 540.0 | 0.999 | 7 |
| 2026-08-09 | 579.0 | 1.072 | 7 |
| **2026-08-16** | **640.0** | **1.105** | 7 |
| 2026-08-23 | **563.0** | **0.880** | 7 |
| **2026-08-30 (anchor)** | **516.0** | **0.917** | **7** |

**Confirmed deaths**

| week ending | deaths | WoW | days |
|---|---|---|---|
| 2026-07-19 | 248.0 | — | 7 |
| 2026-07-26 | 271.8 | 1.096 | 7 |
| 2026-08-02 | 270.0 | 0.994 | 7 |
| 2026-08-09 | 304.0 | 1.126 | 7 |
| **2026-08-16** | **367.0** | **1.207** | 7 |
| 2026-08-23 | **302.0** | **0.823** | 7 |
| **2026-08-30 (anchor)** | **270.0** | **0.894** | **7** |

Every week is a full seven days — matched-weekday comparison and day-of-week correction are therefore unnecessary this round (the script reports both anyway: the matched-weekday ratios equal the raw ratios exactly).

**How big are these two weeks?** The six observed weekly case log-ratios are +0.162, −0.001, +0.070, +0.100, **−0.128**, **−0.087**, with **sd 0.112**. The two declines are −1.31 sd and −0.95 sd of that distribution — individually unremarkable, **jointly** the first back-to-back negative pair of the outbreak. For deaths the six ratios are +0.092, −0.007, +0.119, +0.188, **−0.195**, **−0.112**, sd **0.147**.

**Rolling 7-day totals** show the shape inside the fortnight (cases / deaths): 640/367 (16 Aug) → **656/359 (17 Aug, the outbreak maximum)** → 642/348 → 625/332 → 648/343 → 615/334 → 569/317 → 563/302 (23 Aug) → 551/295 → 505/268 → 504/270 → **488/267 (27 Aug, the minimum)** → 487/256 (28 Aug) → 527/269 → 516/270 (30 Aug). The slide is monotone from 17 to 28 August and then **stops and edges back up**.

Published daily confirmations, data-dated, 16–30 Aug: 76, 84, 103, 81, 85, 83, 55, 70, 72, 57, 81, 69, 82, **96**, 59. Deaths: 53, 42, 56, 40, 41, 49, 36, 38, 35, 29, 42, 38, 38, 49, 39.

**Provincial split of the day's confirmations** (`spread_summary.json`, N°095–N°108):

| period | Ituri | North Kivu | Haut-Uélé | Tshopo | Bas-Uélé | total |
|---|---|---|---|---|---|---|
| 17–23 Aug | 398 | 121 | 41 | 0 | 1 | 561 |
| 24–30 Aug | **361 (−9.3%)** | **108 (−10.7%)** | **41 (0.0%)** | 4 | 2 | 516 |

The decline is entirely in the two large provinces; the periphery is flat or rising off a small base. (The 561/563 gap is the two retrospective additions of 19 and 22 August.)

### 3.3 Growth rate, doubling/halving time, Rt

Log-linear regression of log(daily incidence) on time, windows ending at the anchor data day (2026-08-30), **day-of-week-adjusted series** (raw-series figures in the script output differ by <0.001/day):

| metric | window | *r*/day | 95% CI | Td / Th | Rt (15.4/9.3) | Rt (14/9) | Rt (12/5.2) |
|---|---|---|---|---|---|---|---|
| cases | 10 d | +0.0104 | −0.0303 … +0.0511 | 66.6 d doubling | 1.17 | 1.15 | 1.13 |
| cases | **14 d** | **−0.0153** | −0.0389 … +0.0083 | 45.9 d halving | **0.78 [0.51, 1.13]** | 0.80 | 0.83 |
| cases | **21 d** | **−0.0144** | **−0.0270 … −0.0017** | 48.6 d halving | **0.79 [0.64, 0.97]** | 0.81 | 0.84 |
| cases | 28 d | −0.0069 | −0.0147 … +0.0009 | 100.9 d halving | 0.90 [0.79, 1.01] | 0.91 | 0.92 |
| cases | 35 d | −0.0026 | −0.0085 … +0.0033 | 271 d halving | 0.96 | 0.96 | 0.97 |
| cases | 42 d | +0.0004 | −0.0051 … +0.0059 | flat | 1.01 | 1.01 | 1.00 |
| deaths | 14 d | −0.0111 | −0.0333 … +0.0111 | 64.0 d halving | 0.84 [0.57, 1.18] | 0.86 | 0.88 |
| deaths | **21 d** | **−0.0187** | **−0.0315 … −0.0060** | 37.2 d halving | **0.74 [0.59, 0.91]** | 0.76 | 0.80 |
| deaths | 28 d | −0.0072 | −0.0161 … +0.0017 | 97.1 d halving | 0.89 [0.77, 1.03] | 0.90 | 0.92 |
| deaths | 35 d | +0.0001 | −0.0066 … +0.0067 | flat | 1.00 | 1.00 | 1.00 |
| deaths | 42 d | +0.0022 | −0.0031 … +0.0074 | 317 d doubling | 1.03 | 1.03 | 1.03 |

**Block growth rates** (last *n* days versus the previous *n*, immune to the fitting window's edge effects): cases 516 vs 563 over 7 days (ratio 0.917, *r* −0.0125/day, Rt 0.82, halving 56 d); 1,079 vs 1,219 over 14 days (0.885, *r* −0.0087, Rt 0.87); 1,719 vs 1,660 over 21 days (1.036 — still slightly positive, because the 21-day comparison reaches back into the growth phase). Deaths: 270 vs 302 (0.894, *r* −0.0160, Rt 0.77); 572 vs 671 (0.852, *r* −0.0114, Rt 0.83); 939 vs 846 (1.110).

**Renewal-equation Rt** (Cori 2013, 7-day windows, gamma GI 15.4/9.3, day-of-week-adjusted):

| week ending | Rt cases | Rt deaths |
|---|---|---|
| 2026-08-02 | 1.67 | 1.60 |
| 2026-08-09 | 1.27 | 1.33 |
| 2026-08-16 | 1.22 | 1.35 |
| 2026-08-23 | 0.98 | 0.98 |
| **2026-08-30** | **0.88** | **0.86** |

**Reading.** Two independent estimators agree: the 21-day *r* is negative with a CI excluding zero on **both** metrics, and the renewal Rt has crossed and stayed below 1 for two consecutive weeks. The 28- to 42-day windows remain flat-to-slightly-positive only because they still contain the growth phase. The 10-day case window is *positive* (+0.0104/day) — the arithmetic statement of point 3 in §0: the last eight days have not continued to fall.

**Trajectory of the Rt proxy across six runs:** ~1.5–2.1 (2026-07-28) → 1.07–1.38 (08-04) → 1.05–1.27 (08-11) → 1.21–1.50 (08-18) → 1.06–1.07 on 21–28 d (08-25) → **0.79 on 21 d, 0.88 on the renewal estimator (09-01)**.

### 3.4 Change-point scan (Texier et al. 2016)

Single-break piecewise log-linear fit of log(daily incidence) on the **day-of-week-adjusted** series, minimum segment 7 days, all windows ending 2026-08-30:

| metric | window | single *r* | best break | *r* before | *r* after | F(2, n−4) |
|---|---|---|---|---|---|---|
| cases | 21 d | −0.0144 | 2026-08-22 | −0.0050 | **+0.0261** | 2.44 |
| cases | 28 d | −0.0069 | 2026-08-21 | +0.0077 | **+0.0155** | 4.62 |
| cases | 35 d | −0.0026 | 2026-08-03 | −0.0778 | −0.0069 | 4.74 |
| cases | 42 d | +0.0004 | 2026-08-21 | +0.0082 | +0.0155 | 5.44 |
| cases | 49 d | +0.0034 | 2026-08-21 | +0.0102 | +0.0155 | 7.70 |
| deaths | 21 d | −0.0187 | 2026-08-22 | −0.0139 | **+0.0289** | 3.02 |
| deaths | 28 d | −0.0072 | 2026-08-22 | +0.0058 | +0.0289 | 4.14 |
| deaths | 35 d | +0.0001 | 2026-08-22 | +0.0116 | +0.0289 | 6.71 |
| deaths | 42 d | +0.0022 | 2026-08-22 | +0.0102 | +0.0289 | 7.27 |
| deaths | 49 d | +0.0038 | 2026-08-22 | +0.0099 | +0.0289 | 9.11 |

The break is now **statistically supported** on the longer windows (F 4.1–9.1 against ≈3.2–3.5 for p ≈ 0.05) — but note carefully **what** it identifies. On every window and both metrics the break sits at **21–22 August**, and the *post*-break slope is **positive**. The scan is telling us that the material change in this series happened in the week to 23 August, and that the eight days since have been flat, not falling. **The decline is established as a step; it is not established as an ongoing process.** That is the single most important quantitative fact behind this week's probability split.

### 3.5 Confounder / reporting-artifact assessment

**This week's reporting was more complete than last week's, not less** — the standard reason a curve appears to turn without a transmission change is absent.

| indicator | week to 23 Aug | week to 30 Aug |
|---|---|---|
| National alerts recorded / day | 1,164–1,656 (22 and 21 Aug) | **1,539 – 2,371** (min 1,628 on 30 Aug) |
| National contacts to follow (denominator) | 17,127–23,492 | **21,959 – 28,372** |
| National contact follow-up rate | ~84% | 83.4, 80.9, 84.6, 82.3, 87.3, 84.4, 82.4, **86.3** (mean 84.0%) |
| Ituri contact follow-up | 86–87% | **85.6 – 89.9%** |
| Ituri samples analysed / day | 294 (17–22 Aug) | **281** (25–30 Aug), incl. 358 on 28 Aug and 342 on 29 Aug |
| North Kivu samples analysed / day | 132 | **182** |
| Ituri post-mortem swabs / death alerts | 281/445 = **63.1%** | 312/437 = **71.4%** |
| Reporting days present in the week | 6 of 7 (22 Aug incomplete) | **7 of 7**, all published next-day |

**The artifact-resistant signal strengthened.** Ituri new-sample positivity **24.6% → 19.8% → 17.8%**, and 14.1% on 30 August itself on 311 samples — the lowest of the outbreak on a full-throughput day. North Kivu **13.5% → 9.3%** on 38% more samples. Falling positivity on flat-to-rising throughput cannot be produced by reduced case-finding.

**What is still an artifact risk, and in which direction.**

- **Upward (the decline is overstated).** Retrospective additions and harmonisation dumps are a demonstrated hazard in this series (+369 cases on 22 July; +1 Tshopo on 19 Aug; +1 Haut-Uélé on 22 Aug). The nowcasting caution applies to the most recent days of any continuously-updated curve. **Six Haut-Uélé points of control (Dusu, Apodo, PK10 route Poko, Gossamu, Salisa, Aungba) transmitted no data on 30 August**, and five of them (Dusu, Apodo, Aungba, PK6 Niangara, Gossamu) were explicitly shut by a **strike of unremunerated providers** through 26 August. Point-of-entry reporting completeness ran 80.1–89.5% nationally, with Bas-Uélé at 22.2–60% and Haut-Uélé at 54.5–64%. Haut-Uélé transmitted **no surveillance data at all** on 25 August; South Kivu transmitted none on 30 August; Tshopo's contact follow-up collapsed to 44% on 29 August. These provinces contribute ~10% of confirmations, so the effect is real but bounded — a full repair would add of order 10–25 cases to the anchor week, not 100.
- **Downward (the decline is understated).** Only one of Ituri's 11 strategic crossings functioned without interruption on every day of the week (9.1%). Bodies intercepted at points of control repeatedly went un-swabbed for security reasons (Zunguluka 23 Aug, Mangina 24 Aug, Magambe 26 Aug — where security released the body before swabbing, an incident INSP repeated in the reports of 27, 28, 29 and 30 August). Ituri swab failures ran 9–16/day with resistance persisting at Bambu, Fataki, Mandima, Nia-Nia and Alimasi. If access improved, reported deaths would rise mechanically.

**The death series carries one specific caution that the aggregate hides.** Splitting the national confirmed deaths of each day into community (post-mortem swab) and intra-treatment-centre deaths:

| week ending | community | intra-CTE | total |
|---|---|---|---|
| 2026-08-23 | **171** | 131 | 302 |
| 2026-08-30 | **171** | **99 (−24.4%)** | 270 |

**Confirmed community deaths were exactly flat week-over-week; the entire fall in confirmed deaths is in treatment-centre deaths.** Intra-CTE deaths falling is what a genuinely receding epidemic looks like (fewer severe admissions), and Ituri bed occupancy did stay flat at 49.9–57.5% of 978 beds. But it means roughly two-thirds of the death series did not decline at all, and the community component is the one whose ascertainment is limited by swab access. This is a real reason to hold the death regime read looser than the case one.

**Counter-signals in the treatment system.** North Kivu is the exception to every "improving" statement: CTE/CT occupancy went **81.1% (22 Aug) → 94.2% → 103.9% → 105.5% → 107.3% → 128.2% (30 Aug, 282 patients for 220 beds)**, with admissions rising from 19 to 53, 69, 89, 75, 75/day. Because North Kivu's *confirmations* fell (121 → 108) and its positivity fell (13.5% → 9.3%), the occupancy surge is a suspected-case load driven by more alert investigation, not by more confirmed transmission — but it is a capacity failure that will constrain the response if confirmations turn back up.

### 3.6 Balance of forces

**Downward (toward `peak_decline`)**

- **Two complete weeks of decline, in both metrics, with no reporting-completeness explanation** (§3.5). Rolling-7 cases 21.3% below the outbreak maximum, deaths 26.4% below.
- **Both Rt estimators below 1 for two weeks**, with the 21-day *r* CI excluding zero on both metrics for the first time in the outbreak.
- **Epicentre positivity falling on maintained throughput for a second consecutive period** — Ituri 24.6% → 19.8% → 17.8%; North Kivu 13.5% → 9.3% on 38% more samples. This is the one combination no testing artifact can produce.
- **Response capacity at its outbreak maximum and still growing**: ~1,346 installed beds across five provinces (Ituri 978, North Kivu 220, Haut-Uélé 120, Tshopo 25, Bas-Uélé 3), 19–21 laboratories, MSF opening a new treatment centre at Beni (28 Aug), the Kisangani public-health laboratory (IMBOLO) commissioned and JHPIEGO supplying Tshopo consumables (26 Aug), MONUSCO deploying a mobile operational base in Ituri (28 Aug), the interior ministry ordering security mobilisation to protect the response (24 Aug).
- **Ervebo vaccination has moved from delivery to administration**: 20 frontline workers vaccinated at Buta (Bas-Uélé) on 26 August, official launch by the Minister of Health at HGR Makiso-Kisangani with **122 vaccinated** on 27 August, campaign continuing 28–30 August, with a randomised trial launched alongside (WHO DON616, 28 Aug). **Heavily discounted here**: the totals are in the low hundreds, the campaign is in the low-incidence periphery rather than in Ituri or North Kivu, and Ervebo's protection against *Bundibugyo* virus is unestablished — the trial exists precisely because it is unknown. Any effect on incidence lands at +4 at the earliest.
- **Roosa et al. (2020)**: once the 2018–20 DRC epidemic entered its decline phase, that phase ran roughly nine weeks. Real EVD declines have persistence.
- Fifteen weeks elapsed; three-and-a-half months of sustained transmission in Bunia, Rwampara and Mongbwalu implies some local depletion and behaviour change.

**Upward (toward `plateau` and `reacceleration`)**

- **The decline is decelerating and the last eight days are flat.** WoW 0.880 → 0.917; the DOW-adjusted change-point scan puts the break at 21–22 August with a **positive** post-break slope on every window and both metrics (§3.4); the 10-day case *r* is +0.0104/day. 29 August alone produced 96 confirmations, the highest single day since 18 August.
- **Geographic expansion accelerated**: three newly affected health zones this week (Ganga 24 Aug; Biena and Manguredjipa 26 Aug) against two last week, taking the count to 60/151 across six provinces. Al Jazeera (28 Aug) reports fatality "well above the national average" in Biena and Manguredjipa, attributed to delayed response. The new zones sit in provinces with the worst control indicators: **Bas-Uélé contact follow-up 48.2–63.3%** all week, no standards-compliant CTE and no case-management partner; **Haut-Uélé 57.4–84.0%**, no standards-compliant CTE at Isiro or Wamba.
- **WHO's own current assessment is that this is not under control.** The second IHR Emergency Committee (meeting 18 Aug, report transmitted 28 Aug) calls the "continuing rapid growth and geographic expansion in the DRC" of **grave concern** and warns that without a rapid change of trajectory the epidemic risks exceeding the 2013–16 West Africa epidemic; it calls for an "operational reset". Its quantified assessment as of 12 August: case-based doubling time 52 days and **Rt 1.24**, mortality-based doubling time 21 days and **Rt 1.55**, the true epidemic **3–4× larger** than surveillance shows, only ~**20%** of cases identified through follow-up of listed contacts and only ~**40%** ever linked to a transmission chain, ~1,000 beds available against an estimated **3,000** required. These are a 12 August snapshot and therefore pre-date the turn — but they describe a control system that is not obviously capable of holding a decline.
- **The 1 September school reopening went ahead in the affected provinces.** Ituri education authorities sensitised stakeholders to proceed despite active transmission (26 Aug); North Kivu teachers' unions demanded sanitary measures as a condition (27–28 Aug); Ituri schools reopened "under surveillance" (31 Aug). The medRxiv preprint of 23 August (Verheyden & Nzanzu Mudogo, https://www.medrxiv.org/content/10.64898/2026.08.20.26360976v1.full) computes a national "introduction pressure" of **10.97 expected infected school-age children (probabilistic median 11.17, 2.5–97.5% range 5.56–20.97)**, ranked highest in Bunia, Rwampara, Nizi, Katwa and Nia-Nia. Unreviewed, and the seed count is small against 516 confirmed cases/week — the risk is the change in **mixing**, not the seeds. With an 8.5-day incubation plus detection lag it lands squarely at **+2 to +4**.
- **Community resistance persists and is being reported as worsening in the epicentre.** Radio Okapi (29 Aug) names the Ndibe, Simbilyabo and part of Lembabo neighbourhoods of Bunia and the peripheral localities of Miala, Centrale Soleniama, Nizi and Iga-Barriere as still denying the disease or refusing cooperation, preventing rapid contact identification and secure burial. A safe-and-dignified-burial team was assaulted at Rwampara on 24 August and attacked at Mambasa on 29 August; a Red Cross decontamination team was assaulted in Haut-Uélé on 23 August; refusals of sampling at Nia-Nia and of swab at Alimasi persisted every day of the week; nine bodies could not be swabbed for community resistance on 30 August.
- **North Kivu treatment capacity is over-saturated at 128.2%** with suspected cases isolated in facilities that are not treatment centres.
- **Artifact rebound**: the strike-shut Haut-Uélé points of control and the non-reporting provinces will most likely unwind, mechanically lifting a future week.
- **The 2018–19 North Kivu precedent.** Violence plus community resistance plus geographic dispersal is exactly the configuration that produced Roosa et al.'s two "oscillating" phases and the February 2019 resurgence. A two-week decline is not yet distinguishable from an oscillation.

### 3.7 Operational definition of the four regimes at this anchor

The anchor regime is **g₀ = 0.917/week for cases (ln = −0.087) and 0.894/week for deaths (ln = −0.112): a shallow, decelerating decline off the 16 August peak**, with the last eight days internally flat. Because the curve has *already* peaked and *already* declined, `peak_decline` cannot mean "a peak appears". Classification is on the **two-week centred weekly log-growth at the horizon endpoint**, ĝ_k = ½(ln I_{k+1} − ln I_{k−1}), with I₀ = the week ending 30 August, and every deviation is measured against the **counterfactual continuation** of g₀ (so a path that merely keeps declining at the present pace is never scored as a change):

| regime (cases) | operational threshold | implied *r*, Rt (GI 15.4/9.3) | meaning |
|---|---|---|---|
| `continued_trend` | 0.85 < ĝ < 0.96 | *r* ∈ −0.023 … −0.006/d; Rt ≈ 0.70–0.91 | the shallow decline persists at roughly its present pace |
| `plateau` | ĝ ≥ 0.96 and ĝ ≤ 1.05, **or** a departure of >0.25 in log from the continued-trend path that has reverted by the horizon | *r* ≈ −0.006 … +0.007/d; Rt ≈ 0.91–1.11 | the decline has stalled; incidence has levelled off relative to now |
| `peak_decline` | ĝ ≤ 0.85 **and** the decline continues into the following week (ĝ_{k+1} ≤ 1.03·ĝ_k); **or** the level has already fallen >0.35 in log below the continued-trend path and ĝ ≤ 0.96 | *r* ≤ −0.023/d; Rt ≤ ~0.70 | the peak of 16 August consolidates into a clear, sustained, materially steeper decline |
| `reacceleration` | ĝ > 1.05 | *r* ≥ +0.007/d; Rt ≥ ~1.11 | the decline reverses and growth resumes |

Death bands are widened to that series' own volatility (weekly log-ratio sd 0.147 against 0.112 for cases): `peak_decline` ĝ ≤ 0.83 sustained, `continued_trend` 0.83 < ĝ < 0.955, `plateau` 0.955 ≤ ĝ ≤ 1.06, `reacceleration` ĝ > 1.06. Requiring the decline to *continue into the following week* is what makes `peak_decline` mean "a clear peak followed by sustained decline" rather than "one steep week"; the simulation therefore runs six weeks so the +4 classification can test weeks +5 and +6.

### 3.8 Quantitative anchoring (simulation) and the judgement adjustments applied

`2026-09-01_turning-point-forecast-full_sim.py`, 400,000 paths.

**Drift.** Weekly log-growth is AR(1) (φ = 0.35) around a drift δ drawn from a **two-state mixture** rather than a single normal, because the epidemiological question really is binary: either control has taken hold and this is a decline *phase* (which, on the 2018–20 precedent, runs steeply for weeks once it begins), or the curve is stepping onto a new lower shelf. With probability **0.30** δ ~ N(−0.160, 0.060)/week ("control state"); otherwise δ ~ N(−0.020, 0.060) ("shelf state"). Unconditional mean δ = −0.062/week — a little below the observed −0.087, deliberately conservative given WHO's own contrary assessment and the flat last eight days.

**Artifact hazards**, sized from this series' documented events: harmonisation/backfill dump 9%/week at +0.13 log; reporting suppression 12%/week at −0.11 log with 65% unwinding the following week (the mechanism that generates excursion-and-return `plateau` paths); persistent ignition of a new weakly-controlled focus 8%/week at +0.12 log (Ganga, Biena, Manguredjipa are three such events in one week). Death-specific: retrospective attachment 10% at +0.09, swab-access suppression 10% at −0.09 with 60% unwinding.

**Variance budget — calibrated, not assumed.** The parameters above were tuned so that the simulated **within-path** weekly log-ratio sd matches the observed series: **cases 0.114 against an observed 0.112**; **deaths 0.145 against an observed 0.147**. (The 2026-08-25 round's parameters would have produced 0.145 for cases — 30% too noisy — which would have inflated every change probability.)

**Deaths** are a lagged convolution of the artifact-free case path (weights 0.45/0.35/0.20 at 1/2/3-week lags) blended 60:40 with the death series' own current growth relaxing toward δ. This enforces the case-to-death lag structurally rather than by fiat, and it is why the simulated death change probabilities come out below the case ones at every horizon without any hand correction.

**Base run:**

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| cases: continued / plateau / peak / reacc | 0.475 / 0.330 / 0.074 / 0.122 | 0.416 / 0.327 / 0.085 / 0.172 | 0.350 / 0.364 / 0.110 / 0.177 | 0.275 / 0.407 / 0.137 / 0.181 |
| cases: any_substantial_change | **0.525** | **0.584** | **0.650** | **0.725** |
| deaths: continued / plateau / peak / reacc | 0.623 / 0.282 / 0.041 / 0.053 | 0.480 / 0.361 / 0.060 / 0.099 | 0.366 / 0.411 / 0.081 / 0.141 | 0.280 / 0.452 / 0.099 / 0.168 |
| deaths: any_substantial_change | **0.377** | **0.520** | **0.634** | **0.720** |

**Sensitivity envelope (`any_substantial_change`, +1..+4):**

| scenario | cases | deaths |
|---|---|---|
| **base** | **0.53 0.58 0.65 0.73** | **0.38 0.52 0.63 0.72** |
| no control state (p = 0) | 0.60 0.66 0.71 0.77 | 0.39 0.56 0.69 0.77 |
| control state likely (p = 0.50) | 0.47 0.53 0.61 0.70 | 0.37 0.49 0.60 0.68 |
| shelf drift 0 | 0.58 0.63 0.70 0.77 | 0.38 0.54 0.66 0.75 |
| single drift −0.055 | 0.49 0.55 0.60 0.67 | 0.38 0.52 0.63 0.71 |
| single drift 0 | 0.67 0.72 0.77 0.82 | 0.40 0.60 0.73 0.81 |
| artifacts off | 0.50 0.55 0.61 0.67 | 0.35 0.49 0.61 0.70 |
| artifacts high | 0.54 0.61 0.67 0.75 | 0.38 0.52 0.64 0.72 |
| noisier / quieter weeks (σ 0.085 / 0.035) | 0.54–0.52 0.61–0.58 0.69–0.63 0.77–0.70 | ≈ unchanged |
| stronger / weaker persistence (φ 0.55 / 0.15) | 0.47–0.56 0.55–0.60 0.62–0.67 0.70–0.74 | 0.37–0.38 … |
| no / double ignition hazard | 0.50–0.56 0.56–0.61 0.62–0.67 0.70–0.75 | 0.37–0.38 … |
| tighter / looser continued band | 0.63–0.42 0.67–0.50 0.71–0.59 0.77–0.69 | ≈ unchanged |
| death artifacts high / off | ≈ unchanged | 0.39–0.36 0.53–0.50 0.64–0.62 0.73–0.71 |
| death noise low / high (0.08 / 0.16) | ≈ unchanged | 0.28–0.46 0.43–0.61 0.55–0.71 0.64–0.78 |

**Judgement adjustments applied on top of the simulation:**

- **`peak_decline` raised for cases at every horizon (0.07/0.09/0.11/0.14 → 0.10/0.13/0.17/0.20).** Four reasons. (i) The AR(1)'s mean reversion cannot generate a *steepening* decline, so it structurally understates the persistence of a real decline phase — nine weeks in the 2018–20 epidemic (Roosa et al. 2020). (ii) `peak_decline` no longer requires a peak to appear: the peak is realised and two weeks of decline are already on the board, so the regime needs only to consolidate. (iii) The artifact-resistant epicentre signal has now pointed the same way for two consecutive periods, and both Rt estimators are below 1 with a CI excluding 1 on the 21-day window. (iv) The two most relevant sensitivity runs — "control state likely" (0.12/0.13/0.17/0.21) and "artifacts off" (0.11/0.12/0.14/0.16) — put the base at the **bottom** of the envelope, not at its centre.
- **`reacceleration` raised for cases (0.12/0.17/0.18/0.18 → 0.14/0.18/0.19/0.19).** Raised because the change-point scan's positive post-break slope, the +0.0104/day 10-day rate, the three newly affected health zones in the anchor week, North Kivu's 128% bed occupancy and the 1 September school reopening are all live and mostly *not* representable inside an AR(1) with a negative drift. Not raised further, because sustained ≥ +5%/week for a month would return the curve to ~630 confirmed cases/week by 27 September, which falling positivity in both large provinces does not support.
- **`plateau` trimmed for cases at the far horizons (0.33/0.33/0.36/0.41 → 0.31/0.31/0.33/0.36).** The simulation's excursion-and-return clause converts ordinary random-walk drift over three to four weeks into "the curve moved and came back", which over-counts once the anchor is itself a moving trajectory. What survives is the genuine mechanism — a stalling decline, which is exactly what the last eight days look like — and it remains the **single most likely alternative regime at every horizon**.
- **`continued_trend` held close to the simulation** (0.475/0.416/0.350/0.275 → 0.45/0.38/0.31/0.25), and remains the modal single regime at +1 and +2.
- **Deaths: `peak_decline` raised (0.04/0.06/0.08/0.10 → 0.06/0.09/0.12/0.15)** for the same reasons as cases plus the fact that the death curve is downstream of a case curve that has already declined for two weeks; **`reacceleration` raised at the short horizons (0.05/0.10/0.14/0.17 → 0.06/0.10/0.14/0.16)** because of the death-specific upside hazards the case-driven convolution cannot see — confirmed **community deaths were exactly flat week-over-week (171 → 171)**, Ituri swab coverage fell to 57.8% on 30 August (48 of 83 alerts, nine refused for community resistance), and retrospective death harmonisations are a demonstrated feature of this series.
- **Deaths held below cases at every horizon** (0.40 < 0.55, 0.53 < 0.62, 0.63 < 0.69, 0.71 < 0.75). The simulation already satisfies this, and the final numbers widen the margin. The reason is the lag: at +1 and +2 the death trajectory is largely determined by case weeks already observed — which fell — so *continuation* of the death decline is the better-anchored outcome; and confirmed deaths are supply-limited by swab access, which damps both up- and down-excursions.
- **No probability is 0.00 or 1.00 anywhere in the CSV.**

### 3.9 DRC — cases (final)

Anchor: **6,100 cumulative confirmed cases, 2026-08-30**; weekly incidence 579 → **640 (peak, w/e 16 Aug)** → 563 → **516 (w/e 30 Aug)**; *r* = **−0.0144/d over 21 days (CI −0.0270 … −0.0017)**, −0.0153/d over 14 days, −0.0069/d over 28 days, **+0.0104/d over 10 days**; Rt proxy **0.79 [0.64, 0.97]** on 21 days, renewal Rt **0.88** for the anchor week (1.22 → 0.98 → 0.88 across three weeks); best change-point **21–22 August, F 4.6–7.7, with a positive post-break slope**. Ituri positivity 24.6% → 19.8% → **17.8%** on maintained throughput; North Kivu 13.5% → **9.3%** on 38% more samples. Ituri's daily confirmations −9.3% and North Kivu's −10.7% week-on-week, Haut-Uélé exactly flat, three new health zones (60/151). **State: a genuine, artifact-resistant peak (week ending 16 August) followed by two complete weeks of decline totalling −19.4%, but a decline that is decelerating (−12.0% then −8.3%) and whose last eight days are internally flat — an established step down, not yet an established decline process.**

| horizon | continued_trend | plateau | peak_decline | reacceleration | any_substantial_change |
|---|---|---|---|---|---|
| +1 (2026-09-06) | **0.45** | 0.31 | 0.10 | 0.14 | **0.55** |
| +2 (2026-09-13) | **0.38** | 0.31 | 0.13 | 0.18 | **0.62** |
| +3 (2026-09-20) | 0.31 | 0.33 | 0.17 | 0.19 | **0.69** |
| +4 (2026-09-27) | 0.25 | **0.36** | 0.20 | 0.19 | **0.75** |

`continued_trend` — the shallow decline simply persists — is the modal single regime at +1 and +2. From +3 onward `plateau` (the decline stalls and the curve levels off at a new, lower shelf) narrowly leads, with `peak_decline` closing to within 0.16 by +4. Against the 2026-08-25 prior (0.54 / 0.62 / 0.69 / 0.74) the **total** is almost unchanged for the third week running, but the composition has moved again: `peak_decline` rises from 0.17/0.20/0.24/0.27 measured against a *plateau* anchor to 0.10/0.13/0.17/0.20 measured against a *declining* anchor — a much more demanding definition, since it now requires the decline to steepen rather than merely to exist.

### 3.10 DRC — deaths (final)

Anchor: **2,950 cumulative confirmed deaths, 2026-08-30** (CFR **48.4%**, up from 47.9% on 22 Aug and 47.4% on 16 Aug); weekly 304 → **367 (peak, w/e 16 Aug)** → 302 → **270**; *r* = **−0.0187/d over 21 days (CI −0.0315 … −0.0060)**, −0.0111/d over 14 days, −0.0072/d over 28 days; Rt proxy **0.74 [0.59, 0.91]** on 21 days, renewal Rt **0.86** for the anchor week (1.35 → 0.98 → 0.86). Best change-point 22 August, F 3.0–9.1, positive post-break slope. **State: the death curve peaked in the same week as the case curve — the compressed lag of an outbreak in which two-thirds of confirmed deaths are ascertained by post-mortem community swab, i.e. the death *is* the detection event — and has fallen 26.4% from its rolling-7 maximum. But the fall is entirely in intra-treatment-centre deaths (131 → 99); confirmed community deaths were exactly flat at 171 in both weeks, and Ituri post-mortem swab coverage, though improved week-on-week to 71.4%, fell to 57.8% on 30 August with nine bodies refused for community resistance. The death regime read is therefore the looser of the two.**

| horizon | continued_trend | plateau | peak_decline | reacceleration | any_substantial_change |
|---|---|---|---|---|---|
| +1 (2026-09-06) | **0.60** | 0.28 | 0.06 | 0.06 | **0.40** |
| +2 (2026-09-13) | **0.47** | 0.34 | 0.09 | 0.10 | **0.53** |
| +3 (2026-09-20) | 0.37 | 0.37 | 0.12 | 0.14 | **0.63** |
| +4 (2026-09-27) | 0.29 | **0.40** | 0.15 | 0.16 | **0.71** |

Held below cases at every horizon (0.40 < 0.55, 0.53 < 0.62, 0.63 < 0.69, 0.71 < 0.75), and by the widest margin at +1: the ~9.3-day onset-to-death delay plus confirmation lag means the +1 death week is largely determined by case weeks already observed, and those declined. `reacceleration` for deaths is held above the naive convolution because the death series has its own upside hazards — the flat community-death component, the swab-coverage collapse of 30 August, repeated retrospective death harmonisations, and a mechanical rise in confirmed community deaths if burial-team access recovers at Bambu, Fataki, Mandima, Nia-Nia and Alimasi.

---

## 4. Uganda — dynamics read

### 4.1 State

- Cumulative confirmed cases **20**; confirmed deaths **2** (CFR 10.0%); 18 recoveries; **0** current admissions; **0** contacts under active follow-up since 13 July, all 831 contacts identified since the start having completed 21-day follow-up. 594 alerts verified, 3,525 persons tested, 5,465 travellers screened. Dashboard as-of **2026-07-28**, **"Updated 35 days ago"** — scraped today, unchanged for five weeks.
- **New confirmed cases 0 on every reported day from 2026-06-22 to 2026-07-28 — 37 consecutive reported zero-incidence days.** Last confirmed case **2026-06-21**; **72 days** to `forecast_date`, more than eight BDBV incubation periods (8.5 d, Nash 2024).
- **The outbreak is now closed at both levels.** Uganda's MoH declared it over on 2026-07-28; **WHO declared the end of the outbreak in the last week of August** — ECDC CDTR week 35 dates the WHO declaration to 25 August, Euronews and AFP (via Medical Xpress) to 27 August, quoting WHO's arithmetic of 42 days from the last confirmed imported case's discharge on 16 July, and The Independent (Uganda, 30 Aug) to 27 August; Al Jazeera gives 26 August in one story and 28 August in another. `other_findings_summary[10]` logs the discrepancy as unresolved. The second IHR EC report (28 Aug) commends Uganda for rapid control "with no new cases detected since 16 July 2026".
- No growth rate, doubling time or Rt is estimable from 37 zero days. **State: quiescent, formally closed at both national and WHO level, with the verification window now expired.** The only salient regime change is `reacceleration` — renewed sustained reported transmission after a re-introduction.

### 4.2 Re-introduction hazard

**Base rate.** Zero detected cases in 10.3 weeks since the last case. A Jeffreys posterior mean for a Poisson weekly rate with 0 events in T weeks is 0.5/T = **0.049/week**; the rule-of-three 95% upper bound is 0.29/week. That over-states the current configuration: the chain was fully reconstructed, every contact cleared 21-day follow-up, and both the national and the WHO 42-day windows have now closed without a missed chain.

**Pressure that keeps it off the floor.**

- **WHO's own ranking.** The second IHR EC report (28 Aug) states that, "beyond possible reintroduction into Uganda, the risk is highest for South Sudan" — i.e. Uganda is WHO's **top** re-introduction risk. WHO's forecasting identified **15 health zones at highest risk of further expansion in the coming week, four of which border Uganda, South Sudan and Rwanda**, and notes that the geographic mapping of confirmed cases likely understates the real extent of spread because some affected areas are outside government control.
- **The North Kivu border corridor kept expanding during the anchor week.** Mutwanga became affected on 21 August; **Biena and Manguredjipa on 26 August**. `cross_border__poe_passengers__static.csv` maps **Mutwanga to the Mpondwe point of entry at 1,047 passengers/day (7,326/week)** — the second-busiest of the seven monitored DRC–Uganda crossings and the main Beni–Kasese corridor into Uganda's Bwera area. IOM's Population Mobility Mapping for Butembo and Lubero, **published 27 August 2026**, names the Bunia–Komanda–Eringeti–Beni–**Kasindi**–Butembo–Goma routes and Mavivi airport as the key corridors and highlights movements across Lake Edward. With an 8.5-day incubation plus detection lag, an exportation seeded in these zones would surface in Uganda in **mid-to-late September — horizons +2 to +4**.
- Border health zones remain active on the anchor day: **Beni, Butembo, Katwa, Masereka and Musienene all have last confirmed cases dated 30 August**; Tchomia 29 August; Aru 28 August; Ariwara 17 August; Mahagi 27 July.
- Cross-border flow on the corridors hottest on the DRC side: Kamango/Busunga 1,308/day, **Mutwanga/Mpondwe 1,047**, Mahagi/Goli 593, Aru/Vurra 566, Ariwara/Odramacaku 448, Boga/Ntoroko 264, Binza/Busanza 131 (Imperial College MRC GIDA report of 18 May 2026; mirror `checked_at` 2026-07-27, **unchanged this run**). A static May snapshot of *formal* flow; informal crossings are WHO's stated residual pathway.
- Quiescence is not extinction: the 2021 Butsili cluster was genomically linked to the 2018–20 North Kivu/Ituri outbreak — a flare-up from persistent infection in a survivor rather than a new zoonosis. Uganda has 18 survivors, the earliest discharged around June 2026.
- Uganda is **exporting** response capacity into the hot zone — supporting treatment and laboratory capacity at Aru and Kasenyi in DRC with two further centres planned (Al Jazeera 26 Aug, Euronews 27 Aug) — which puts Ugandan personnel in Ituri.

**Offsetting downward pressure.** Seventy-two case-free days; a fully cleared contact base; **both** the national and the WHO 42-day verification windows completed without a missed chain; mobile laboratories at Bwera and Arua with <24 h sample transport; task forces in all high-risk districts. **DRC's national incidence is now falling rather than merely flat**, so exportation pressure is declining for the first time: 516 confirmed cases in the anchor week against a peak of 640, with North Kivu's own confirmations down 10.7% and its positivity down from 13.5% to 9.3%. Because this is a forecast of *reported* cases, strong detection raises both the probability that a true importation appears in the reported curve **and** the probability that it is contained fast.

**Assembled hazard.** Weekly probability of ≥1 newly reported confirmed case in Uganda ≈ **0.045**, marginally down from last week's 0.05: seven more case-free days, a completed WHO verification and falling DRC incidence pull down; three more affected North Kivu health zones on the Mpondwe/Kasindi corridor push up. Conditional split of such an event: ~40% establishes renewed sustained transmission in force at the horizon (`reacceleration`), ~48% is an isolated case contained on detection so incidence nets back to flat (`plateau`), ~12% a small cluster that visibly peaks and is extinguished inside the window (`peak_decline`). Because a chain seeded early persists, the **snapshot** probability of `reacceleration` accumulates across horizons — 1 − exp(−0.018 t) for t = 0.71, 1.71, 2.71, 3.71 weeks gives 0.013 / 0.030 / 0.047 / 0.064 — while the transient-blip probabilities stay roughly per-week. The +4 figure is rounded up to 0.07 for the Biena/Manguredjipa/Mutwanga lead time.

### 4.3 Uganda — cases (final)

Anchor: **20 cumulative confirmed cases, 2026-07-28**; 0 new cases on 37 consecutive reported days; **72 days** since the last confirmed case; formally closed by the MoH (28 July) and by WHO (25–27 August). **State: quiescent.**

| horizon | continued_trend | plateau | peak_decline | reacceleration | any_substantial_change |
|---|---|---|---|---|---|
| +1 (2026-09-06) | 0.95 | 0.02 | 0.01 | 0.02 | **0.05** |
| +2 (2026-09-13) | 0.94 | 0.02 | 0.01 | 0.03 | **0.06** |
| +3 (2026-09-20) | 0.91 | 0.03 | 0.01 | 0.05 | **0.09** |
| +4 (2026-09-27) | 0.89 | 0.03 | 0.01 | 0.07 | **0.11** |

Identical to last week at +1, +2 and +3 and one point lower at +4 — a deliberate near-hold. The extra week of quiescence, the completed WHO verification and the first genuine fall in DRC incidence argue for a cut; three more affected North Kivu health zones on the second-busiest crossing, WHO's explicit ranking of Uganda as the top re-introduction risk, and the four border-adjacent zones in WHO's own expansion forecast argue for a rise. They very nearly offset.

### 4.4 Uganda — deaths (final)

Anchor: **2 cumulative confirmed deaths, 2026-07-28**; static since early June. WHO additionally carries 1 probable death (3 total deaths on 21 total cases) — the confirmed series is used, consistent with the DRC arm. **State: quiescent.**

| horizon | continued_trend | plateau | peak_decline | reacceleration | any_substantial_change |
|---|---|---|---|---|---|
| +1 (2026-09-06) | 0.97 | 0.01 | 0.01 | 0.01 | **0.03** |
| +2 (2026-09-13) | 0.96 | 0.01 | 0.01 | 0.02 | **0.04** |
| +3 (2026-09-20) | 0.95 | 0.01 | 0.01 | 0.03 | **0.05** |
| +4 (2026-09-27) | 0.94 | 0.02 | 0.01 | 0.03 | **0.06** |

Below cases at every horizon, and by roughly the CFR-times-lag factor: a death regime change requires a case first, then survival of the ~9.3-day onset-to-death delay, on Uganda's observed 10% confirmed CFR (14.3% including probables).

---

## 5. Leading indicators to watch before the next round

1. **Whether the week ending 6 September falls below 516.** This is the decisive observation. Three consecutive falling weeks would convert `peak_decline` from "possible" to "likely" and would move `continued_trend` and `peak_decline` up together at the expense of `plateau`. A week of 500–540 confirms the stall that the last eight days suggest.
2. **Ituri and North Kivu positivity against sample throughput** (`npi_summary.json`, daily). Ituri below 15% on ≥300 samples/day for another week, and North Kivu below 8% on ≥180, would be the strongest available evidence for a real decline. A return above 22% in Ituri would be the clearest single warning of a rebound.
3. **Newly affected health zones.** 55 (16 Aug) → 56 → 57 → 58 (Ganga) → **60 (Biena, Manguredjipa)**. Zero new zones for two weeks would be the first structural sign of containment; another three-zone week would be the clearest predictor of a stall.
4. **North Kivu bed occupancy.** 81% → 128.2% in eight days, with suspected cases isolated in facilities that are not treatment centres. If confirmations there turn back up against 220 beds, the province becomes the second engine of the epidemic.
5. **The community-death component.** 171 confirmed community deaths in each of the last two weeks against intra-CTE deaths falling 131 → 99. The death regime read turns on whether the community component starts to fall too, and on whether Ituri's swab coverage recovers from the 57.8% of 30 August.
6. **The school reopening.** Classes resumed on 1 September in Ituri and North Kivu. Any Bunia, Rwampara, Nizi, Katwa or Nia-Nia school-linked cluster would appear from about **10–15 September** — horizons +2 and +3.
7. **Resolution of the pay disputes.** Six Haut-Uélé points of control were still not transmitting on 30 August. Resolution lifts both true control and reported completeness; escalation suppresses reporting now and raises transmission later.
8. **Ervebo doses administered and the phase-3 trial's enrolment**, and whether the campaign reaches Ituri and North Kivu rather than staying in Tshopo, Bas-Uélé and Haut-Uélé. Totals to 30 August are in the low hundreds.
9. **Attacks on responders and community resistance in Bunia.** The 24 August Rwampara assault, the 29 August Mambasa burial-team attack and the named resistant Bunia neighbourhoods are the 2018–19 configuration that preceded resurgence.
10. **Whether WHO's post-12-August assessment updates.** The IHR EC's Rt of 1.24 (cases) / 1.55 (deaths) and its "grave concern" language are anchored to 12 August data and pre-date the turn. A WHO AFRO report with data after 23 August would be the first authoritative external read of the decline.

## 6. Key uncertainties

- **Two weeks is short, and the second was softer than the first.** A decline of −12.0% then −8.3% extrapolates to a stall as easily as to a decline phase. The single most likely way this forecast is wrong is that the week ending 6 September comes in at 500–540 and the curve is revealed to have simply stepped down onto a new shelf — which is why `plateau` carries 0.31–0.36 rather than 0.20.
- **The change-point scan's post-break slope is positive.** The statistically supported break at 21–22 August describes a step, and the eight days after it are flat to slightly rising. If that is the true current state rather than noise, `continued_trend` as defined here is already over-priced and `plateau` under-priced.
- **WHO and the reported curve disagree, and WHO's evidence is different in kind.** WHO's Secretariat assessment — Rt 1.24 on cases, **1.55 on deaths**, true epidemic 3–4× reported, only 20% of cases from listed contacts — is as of 12 August and therefore not yet contradicted by the turn. But if WHO's under-ascertainment multiplier is right and rising, part of the reported decline is a widening ascertainment gap rather than falling transmission, and `reacceleration` is under-priced. This forecast scores the *reported* curve, which is the object the CSV is evaluated against.
- **The death series' components disagree with each other.** Community deaths flat, treatment-centre deaths down 24%. Which component drives the next month determines whether the death regime is a continued decline or a stall, and the swab-access constraint means the answer partly depends on security and community acceptance rather than on transmission.
- **The `plateau` / `peak_decline` boundary is again the least robust judgement here**, and the sensitivity runs move it by ±0.05–0.07. Whether a curve that steps down and flattens is `plateau`, or a decline still running is `peak_decline`, depends on thresholds set in §3.7.
- **Uganda's inclusion is now a clear judgement call against the letter of the definition**, since the outbreak is formally closed by both the MoH and WHO and the verification window has expired. Its probabilities should be read as re-introduction probabilities. The in-repo Uganda dashboard has been frozen at 28 July for five weeks, so a re-introduction could appear in WHO or Africa CDC reporting before it reaches the in-repo series.
- **Ervebo's effect against Bundibugyo virus is unknown** and the campaign has so far reached the low hundreds, in the periphery. It is treated as a negligible force inside this four-week window.

## 7. Self-check (run by `…_write_csv.py`; output `SELF-CHECK: PASS`)

- `continued_trend + any_substantial_change = 1` at all 16 (country, metric, horizon) cells — checked to ±0.01.
- `any_substantial_change = plateau + peak_decline + reacceleration` at all 16 cells — checked to ±0.01.
- All 80 probabilities strictly inside (0, 1); none is 0.00 or 1.00.
- `deaths any_substantial_change ≤ cases any_substantial_change` at every horizon for both countries (DRC 0.40/0.53/0.63/0.71 against 0.55/0.62/0.69/0.75; Uganda 0.03/0.04/0.05/0.06 against 0.05/0.06/0.09/0.11).
- 40 rows per country, 80 rows total; header exactly `forecast_date,anchor_date,days_from_anchor,country,metric,event,horizon,horizon_date,probability`.
- No monotonicity is imposed across horizons; each is an endpoint comparison against the anchor trajectory (`reacceleration` for DRC cases is flat at 0.19 across +3 and +4 rather than forced to rise).
- Every outbreak figure in this document traces to an in-repo file named in §1.1; every method and parameter taken from the web is cited with a URL in §1.3.
