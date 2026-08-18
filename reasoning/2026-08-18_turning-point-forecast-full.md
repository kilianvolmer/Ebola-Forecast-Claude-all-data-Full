# Turning-point / regime-change forecast — 2026 Bundibugyo virus disease outbreak (DR Congo; cross-border Uganda)

**forecast_date:** 2026-08-18 (Tuesday, run context)
**Output CSV:** `/home/user/Ebola-Forecast-Claude-all-data-Full/forecasts/turning_points/2026-08-18_full.csv` (80 rows = 2 countries × 2 metrics × 5 events × 4 horizons)
**Scripts (this run):**
- `/home/user/Ebola-Forecast-Claude-all-data-Full/reasoning/2026-08-18_turning-point-forecast-full_analysis.py` — series reconstruction and repair, weekly incidence, WoW ratios, log-linear *r*, doubling time, Wallinga–Lipsitch Rt proxy, single-changepoint scan, day-of-week decomposition, Uganda quiescence hazard, horizon construction
- `/home/user/Ebola-Forecast-Claude-all-data-Full/reasoning/2026-08-18_turning-point-forecast-full_sim.py` — Monte-Carlo regime classifier (300k paths, 11 sensitivity scenarios)
- `/home/user/Ebola-Forecast-Claude-all-data-Full/reasoning/2026-08-18_turning-point-forecast-full_write_csv.py` — CSV emitter with the coherence self-check built in (prints `SELF-CHECK: PASS`)
- `/home/user/Ebola-Forecast-Claude-all-data-Full/reasoning/2026-08-18_turning-point-forecast-full_frame.json` — anchor and horizon dates, written by the analysis script

This forecast estimates **P(the shape of the curve changes)** — a regime classification. It is **not** a forecast of case or death counts, of geographic spillover, or of under-ascertainment.

---

## 0. Headline change from the 2026-08-11 prior: the plateau broke, and it broke upward

The three-week plateau that the prior two runs identified and then confirmed **has ended in re-acceleration, not in a peak.** Weekly confirmed cases (week ending Sunday, from data-dated cumulative differences): 540.8 (26 Jul) → **540.0 (2 Aug)** → **579.0 (9 Aug)** → **564 over the six reported days 10–15 Aug = 94.0/day**, which day-of-week-corrects to a full week of **≈ 640**. Deaths: 271.8 → 270.0 → **304.0** → **314 over six days = 52.3/day ≈ 356 day-of-week-corrected**. INSP recorded **118 new confirmations on 11 August — the highest daily number since the outbreak began** — then 100 (12 Aug), 62 (13 Aug), 116 (14 Aug) and 101 (15 Aug). A **sixth province, Bas-Uélé, became affected on 12 August** (Buta health zone) and a 55th health zone (Tshopo HZ) on 13 August.

The week ending 9 August at **579 cases / 304 deaths** is independently corroborated as a record week by WHO via Associated Press copy of 17 August (`other_findings_summary.json[8]`), and it matches my reconstruction from the in-repo cumulative series **exactly**. That is the strongest single validation of the series repair described in §1.2.

**Consequence for this forecast, and it is structural.** Last week `continued_trend` meant "the high-level plateau persists". This week it means **"growth at roughly +1.3 to +2.8%/day continues"**. The salient change reverts from *plateau/peak* being the leading candidate to a genuine three-way contest: the growth flattens back onto the shelf (`plateau`), it accelerates further (`reacceleration`), or it turns over (`peak_decline`). Because a *growing* regime is intrinsically less stable than a plateau — and because the anchor growth rate is itself uncertain (r over 14 days is +0.028/day, over 21 days +0.013/day) — `P(any_substantial_change)` for DRC cases **rises at every horizon**: 0.35 → **0.48** at +1, 0.51 → **0.60** at +2, 0.61 → **0.69** at +3, 0.68 → **0.74** at +4.

Two secondary points shape the confounder balance. First, every leading indicator that could have discriminated "real transmission increase" from "more testing" points the same way as the case count: Ituri **test positivity rose** (20.8% on 6 Aug → 27.7% on 14 Aug → **30.9% on 15 Aug**), alerts rose (1,282 on 8 Aug → **1,730 on 15 Aug**), contacts to be followed rose (17,141 → **24,383**), and deaths rose faster than cases. Second, the response's operational layer is **degrading while its financing scales up**: the Nizi and Kasenyi treatment centres stopped work on 12–13 August over unpaid bonuses, decontamination workers are striking, point-of-entry providers are unpaid in three provinces, and only **21 of 171 expected infection-prevention rings were opened in Ituri on 15 August (12%)**.

---

## 1. Sources

### 1.1 In-repo outbreak figures — every outbreak number below traces to one of these

| File | Content used | Latest date in file |
|---|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | DRC national cumulative confirmed cases / deaths / recoveries / suspects in isolation, daily | **2026-08-15** (4,945 / 2,325) |
| `data/processed/DRC_numerical_data_daily_metadata.json` | Provenance: INRB-UMIE/BDBV2026-Data `insp_sitrep/processed` CSVs with per-file blob SHAs and raw URLs (GitHub series through **2026-08-11**); the `insp_fallback` / `insp_gap_fallbacks` blocks that expose the bad 2026-08-06 row and the death/recovery column swap on the 12–14 Aug fallback rows, with INSP post and PDF URLs for sitreps N°083, 084, 090, 091, 092, 093 | — |
| `data/spread-summaries/spread_summary.json` (71 location records) | Country / province / health-zone status and last-confirmed-case dates; **data-dated** INSP sitrep N°082–093 and Africa CDC executive brief 79–85 national and provincial totals. This is what fills the 8 Aug data day, confirms the 5–6 Aug values and re-dates the 8 Aug-labelled row | **2026-08-15** (INSP N°093); report_history extends to publication date **2026-08-16** |
| `data/context-summaries/context_summary.json` (193 records) | Reporting cadence (`report_history`), data-quality footnotes, harmonisation and unallocated-data events, strike and security incidents, provincial reporting completeness | data of **2026-08-15** |
| `data/npi-summaries/npi_summary.json` (142 records) | Daily sample volumes and test positivity, alert management, contact follow-up, burials and post-mortem swabs, decontamination and ring opening, point-of-entry screening, strike effects | data of **2026-08-15** |
| `data/pharma-summaries/pharma_summary.json` (64 records) | Bed capacity and occupancy, admissions/exits, intra-CTE mortality, trial enrolment | data of **2026-08-15** |
| `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda daily new + cumulative confirmed cases (66 rows) | **2026-07-28** |
| `data/processed/uganda/numerical_data_uganda_numerical_values.csv` + `…_metadata.json` | Uganda snapshot: cumulative deaths, recoveries, admissions, contacts, testing, travellers; `dashboard_as_of_date` 2026-07-28, `dashboard_updated_relative` **"Updated 21 days ago"** | 2026-07-28 |
| `data/web_research/{effectiveness,acceptance,other_findings,flexible}_summary.json` | Contact-identification denominators, the mid-August strike episode, community resistance, source discrepancies, external Rt / growth estimates, Ervebo trial governance, financing, IHR Emergency Committee timetable | accessed **2026-08-18**, latest publication **2026-08-17** |
| `data/raw/bdbv2026_mobility_data/README_bdbv2026_mobility_data.md` + `data/cross-border-movements/processed/cross_border__poe_passengers__static.csv` | Uganda-bound point-of-entry passenger volumes, 7 monitored PoEs mapped to DRC health zones | `retrieved_on: 2026-05-18`; mirror `checked_at: 2026-07-27` (**unchanged this run**) |

**Reporting cadence verified against the newest situation-report dates.** `context_summary.json` / `spread_summary.json` `report_history` gives WHO AFRO report dates 2026-05-18, 05-24, 05-31, 06-07, 06-14, 06-21, 06-28, 07-05, 07-12, 07-19, 07-26, 08-02 — **every one a Sunday**. Week-ending = Sunday, confirmed. INSP publishes daily; its `report_history` entries pair a publication date with a file named for the **previous** day's data (e.g. `date_report 2026-08-16` ↔ `2026-08-15_INSP_report.pdf`), which is the key to §1.2. Africa CDC publishes near-daily (briefs to the reporting date of 2026-08-08 in `spread_summary.json`).

### 1.2 Series repair — the one thing that had to be got right this week

The processed CSV mixes two provenances: the GitHub mirror of the INSP sitrep CSVs (dates through 2026-08-11) and an INSP-PDF grid scraper used as a fallback (2026-08-12 … 2026-08-15). Three defects, all diagnosed from in-repo files and all corrected in the analysis script:

1. **Row labelled `2026-08-06` (5 cases / 53 deaths / 3 recovered) is a mis-scrape.** A cumulative count cannot fall from 3,973 to 5; the scraper picked the "new in 24 h" panel of sitrep N°084. Dropped. Row `2026-08-05` carries only `suspected_cases_under_investigation`. Dropped.
2. **Row labelled `2026-08-08` (4,209 / 1,916) is publication-dated, not data-dated.** `spread_summary.json` states plainly: "INSP's situation report N°085 **for the reporting day of 7 August 2026** records 4,209 cumulative confirmed cases and 1,916 confirmed deaths"; Africa CDC brief 82 carries the identical pair for the reporting date of 7 August. Arithmetic closes it: 4,209 − 3,973 = 236 = 80 (5 Aug) + 67 (6 Aug) + 89 (7 Aug). Re-dated to 2026-08-07. **Every later row carries a true data date** — I verified 4,381 (9 Aug), 4,449 (10 Aug), 4,566 (11 Aug), 4,665 (12 Aug), 4,727 (13 Aug), 4,843 (14 Aug), 4,945 (15 Aug) one by one against INSP N°087–N°093 in `spread_summary.json`. This is a one-row defect, not a systematic offset. The **8 August data day (4,294 / 1,960, INSP N°086 and Africa CDC brief 83) is missing from the CSV entirely** and is filled from `spread_summary.json`.
3. **The 12–14 August fallback rows have the death and recovery indicators swapped.** They report deaths 634 / 749 / 777 and "recovered" 2,184 / 2,214 / 2,272. Deaths were 2,128 on 11 August (GitHub series) and 2,325 on 15 August (sitrep N°093) — so the *second* triple is the death series, and it is exactly what INSP N°090/091/092 publish. Deaths corrected to 2,184 / 2,214 / 2,272; the true recovery values for those three days are unrecoverable and are not used.

**Reconciliation on matching dates (WHO / national MoH over aggregators).** Every recent national figure appears in ≥2 in-repo records with the *same data date*:

| data date | cases / deaths | new cases | corroborating in-repo records |
|---|---|---|---|
| 2026-08-04 | 3,973 / 1,801 | 99 | processed CSV; INSP N°082; Africa CDC brief 79 |
| 2026-08-05 | 4,053 / 1,850 | 80 | INSP N°083; Africa CDC brief 80 (1,851 in its provincial table — a 1-unit inconsistency INSP itself carries) |
| 2026-08-06 | 4,120 / 1,887 | 67 | INSP N°084; Africa CDC brief 81 |
| 2026-08-07 | 4,209 / 1,916 | 89 | INSP N°085; Africa CDC brief 82; CSV row mis-labelled 2026-08-08 |
| **2026-08-08** | **4,294 / 1,960** | **85** | INSP N°086; Africa CDC brief 83 — **absent from the CSV** |
| 2026-08-09 | 4,381 / 2,011 | 87 | processed CSV; INSP N°087; Africa CDC report 84 |
| 2026-08-10 | 4,449 / 2,061 | 68 | processed CSV; INSP N°088; Africa CDC report 85 |
| 2026-08-11 | 4,566 / 2,128 | **118 (record)** | processed CSV; INSP N°089 |
| 2026-08-12 | 4,665 / 2,184 | 100 | processed CSV (deaths repaired); INSP N°090 |
| 2026-08-13 | 4,727 / 2,214 | 62 | processed CSV (deaths repaired); INSP N°091 |
| 2026-08-14 | 4,843 / 2,272 | 116 | processed CSV (deaths repaired); INSP N°092 |
| **2026-08-15** | **4,945 / 2,325** | **101 (+1 backfill)** | processed CSV; INSP N°093 |
| week to 09 Aug | **579 cases / 304 deaths** | — | reconstruction from the cumulative series; **corroborated by WHO via AP/ABC/NBC of 17 Aug** (`other_findings_summary.json[8]`) |

Aggregator/news dating lags the data date by ~2 days and is **not** used for levels. AP copy of 17 August attributes 4,945 / 2,325 to "Congolese government data released overnight into Monday" with a 24-hour increment of "101 new cases and 33 deaths"; the 33 is INSP N°093's count of confirmed **community** deaths, while the cumulative advanced 53 (33 community + 20 in treatment centres). `other_findings_summary.json[8]` flags the 33 as uncorroborated; I use the cumulative difference.

### 1.3 Methods taken from the web (how to forecast — **no** current-outbreak figures taken from the web)

- **Wallinga J, Lipsitch M.** "How generation intervals shape the relationship between growth rates and reproductive numbers." *Proc R Soc B* 2007;**274**(1609):599–604. doi:10.1098/rspb.2006.3754 — <https://royalsocietypublishing.org/doi/10.1098/rspb.2006.3754> (attempted 2026-08-18; publisher returned HTTP 403, citation confirmed via search index). Used for the Rt proxy **R = (1 + r/b)^a** with a gamma generation interval of shape *a* = (mean/sd)² and rate *b* = mean/sd². Three generation-interval parameterisations are carried because the paper's point is that the r→R mapping is determined by the assumed interval shape.
- **Nash RK, Bhatia S, Morgenstern C, et al.** "Ebola virus disease mathematical models and epidemiological parameters: a systematic review." *Lancet Infect Dis* 2024;**24**(12):e762–e773. doi:10.1016/S1473-3099(24)00374-8 — <https://pubmed.ncbi.nlm.nih.gov/39127058/> and <https://www.thelancet.com/journals/laninf/article/PIIS1473-3099(24)00374-8/abstract> (accessed 2026-08-18; 1,280 parameters and 295 models extracted from 522 papers). Pooled priors used: **serial interval 15.4 d**, **symptom-onset-to-death 9.3 d**, onset-to-recovery 13.0 d. The review flags that the evidence base is overwhelmingly *Zaire ebolavirus*; these are Zaire priors applied to Bundibugyo with caution.
- **Parag KV, Donnelly CA.** "Fundamental limits on inferring epidemic resurgence in real time using effective reproduction numbers." *PLoS Comput Biol* 2022;**18**(4):e1010004. doi:10.1371/journal.pcbi.1010004 — <https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1010004> (accessed 2026-08-18). **This is the key new method input this week.** Upward (resurgence) changes in R take **at least 5–10 times longer to detect** than equivalent downward changes, with delays "of the order of the average intrinsic generation time of the disease", "even when case reporting is perfect", because resurgence is inferred from smaller and intrinsically noisier incidence. Two consequences applied below: (i) an *upward* change that **has** been detected is likely both real and already several days old, which raises `continued_trend` at +1; (ii) a subsequent *downward* turn would be detected faster, which is part of why `peak_decline` climbs steeply with horizon.
- **US CDC, Center for Forecasting and Outbreak Analytics — "Rt: Estimating the direction of disease transmission"** <https://www.cdc.gov/cfa-modeling-and-forecasting/modeling-handbook/mh-rt.html> (accessed 2026-08-18). Defines the epidemic peak as the turning point where transmission falls below the threshold at which each infected person no longer causes more than one new infection, and warns that "on the most recent dates, we have not yet observed all infections that will be reported", requiring nowcasting. Basis for treating the 10–15 August window as provisional and for reading Rt ≈ 1.2–1.5 as "clearly above the threshold, not near it".
- **Right-truncation / nowcasting bias.** Recent surveillance values are systematically biased *downward* because reporting delays mean not all events have arrived, so the most recent week routinely suggests a decline that is not real. Epinowcast, "Baseline nowcasting methods for handling delays in epidemiological data" <https://www.epinowcast.org/posts/2025-08-17-baselinenowcast/> and the accompanying preprint <https://www.medrxiv.org/content/10.1101/2025.08.14.25333653v1.full> (both accessed 2026-08-18). In this series consolidation has been demonstrably **upward** (+298 cases in a day on 22 July), so this argument moves mass from `plateau`/`peak_decline` toward `continued_trend`/`reacceleration` at +1/+2.
- **Structural-break testing.** Single-changepoint piecewise log-linear fit with an F test on the reduction in SSE (2 extra parameters, n−4 residual df) — the standard Chow-type break test, applied by scanning every admissible break with ≥5 days per segment. For growth-rate change points specifically, iterative sequential regression and second derivatives of generalised additive models are the recognised near-real-time alternatives: <https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7616874/> ("Detecting changes in population trends in infection surveillance using community SARS-CoV-2 prevalence as an exemplar", accessed 2026-08-18).
- **Historical base rates for how EVD curves plateau, peak and rebound** — used to keep `peak_decline` calibrated against how rarely a *clear peak plus sustained decline* is confirmed inside four weeks:
  - **Kivu 2018–2020:** 3,470 cases (3,317 confirmed + 153 probable) from 1 Aug 2018 to 25 Jun 2020, with a **multimodal curve** — a first wave 30 Jul–13 Aug 2018, a second resurgence from 24 Sep 2018 attributed to armed conflict disrupting contact tracing, active case monitoring and vaccination, an intervening ~35 cases/week plateau, a peak only in **April 2019 (~8 months in)**, and a restart after 52 case-free days in April 2020. WHO event page <https://www.who.int/emergencies/situations/Ebola-2019-drc->; *Kivu Ebola epidemic* <https://en.wikipedia.org/wiki/Kivu_Ebola_epidemic>; reporting-delay/Rt trajectory in *Epidemics* <https://www.sciencedirect.com/science/article/pii/S175543651830166X>; multi-model forecast performance, *J R Soc Interface* 2020;17:20200447 <https://royalsocietypublishing.org/rsif/article/17/169/20200447/36191/> (all accessed 2026-08-18); the same 3,470 total is recorded in-repo from ECDC's week-33 threat report (`flexible_summary.json[103]`). **Lesson taken:** in a conflict setting, resurgence out of a plateau is the modal outcome and the eventual peak came far later than four weeks from any plateau.
  - **Mbala-Kingebeni P, et al.** "Ebola Virus Transmission Initiated by Systemic Ebola Virus Disease Relapse." *NEJM* 2021;**384**(13):1240–1247 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC7888312/> (accessed 2026-08-18). A survivor relapsed **149 days** after ETU discharge and seeded 91 cases across six health zones. This keeps Uganda's post-declaration `reacceleration` probability off the floor.

---

## 2. Countries included / excluded

| Country | In-repo status | Decision |
|---|---|---|
| **DR Congo** | `spread_summary.json`: country-level **`active`**, last confirmed case **2026-08-15**; **55 of 151 health zones** and 246 of 3,104 health areas across **six** provinces (Ituri 28/36, North Kivu 12/34, Haut-Uélé 6/13, Tshopo 7/23, South Kivu 1/34, **Bas-Uélé 1/11 — new on 12 Aug**). | **Included** |
| **Uganda** | `spread_summary.json`: country-level **`ended`**, last confirmed case 2026-06-21; MoH declared the outbreak over **2026-07-28**. Africa CDC briefs to 8 Aug retain Uganda only as a closed historical total (20 confirmed / 2 deaths / 18 recoveries / 1 affected district) and repeat that Mahagi, Aru and Ariwara require sustained cross-border readiness even though the outbreak is over. WHO sitrep 12 (data of 2 Aug) recorded the full **42 days elapsed** since the last case, all contacts having completed 21-day follow-up, while keeping Uganda at **high risk of reintroduction**. | **Included, with an explicit caveat.** Under a strict "not formally closed" reading Uganda would be **excluded**: it is formally closed and its 42-day window from the last confirmed case closed on 2 August. It is retained because (i) the task explicitly covers cross-border Uganda; (ii) WHO's post-declaration verification runs 28 Jul → **8 September 2026** (`flexible_summary.json[50]`, WHO DON614 of 1 Aug, restated in DON615 of 14 Aug), i.e. between horizons +3 and +4; (iii) the salient regime question — post-declaration **re-emergence** — is live while DRC transmission is *growing* in the border health zones. Its probabilities are re-emergence probabilities, not epidemic-curve probabilities. |
| **France** | `spread_summary.json`: **`silent`**, first/last case 2026-06-24 — single imported ALIMA physician, recovered and discharged 4 Jul; all five flight contacts completed 21-day follow-up with no secondary transmission; 39 days elapsed at WHO's 2 Aug report | **Excluded** — single imported, recovered case, no transmission chain. Noted per the definition. |
| **Germany** | `spread_summary.json`: `active` but with **no first/last case date** — a single US humanitarian worker medically evacuated to the Frankfurt high-level isolation unit; Germany does not appear in WHO's country summary table | **Excluded** — single evacuated case, no local chain. Noted per the definition. |
| **Bas-Uélé** (DRC province) | Newly affected 12 Aug 2026 (Buta HZ, 1 confirmed case); `context_summary.json[186]` records that it transmits **no surveillance data at all** — every alert indicator "not available" on 12, 13 and 14 August | Not a separate country; a **major upward-pressure indicator** for DRC (§4.5). |
| South Sudan, Kenya, Burundi, Rwanda, Angola, Tanzania, CAR, Congo, Ethiopia, Zambia | WHO priority preparedness countries; no confirmed cases | **Excluded** — at risk, not affected. |

---

## 3. Frame

- `forecast_date` = **2026-08-18** (Tuesday).
- Horizons = the next four weekly reporting week-endings (**Sunday**, verified in §1.1) on/after `forecast_date`.

| horizon | horizon_date | weekday | DRC `days_from_anchor` (anchor 2026-08-15) | Uganda `days_from_anchor` (anchor 2026-07-28) |
|---|---|---|---|---|
| +1 | 2026-08-23 | Sunday | 8 | 26 |
| +2 | 2026-08-30 | Sunday | 15 | 33 |
| +3 | 2026-09-06 | Sunday | 22 | 40 |
| +4 | 2026-09-13 | Sunday | 29 | 47 |

Each horizon is a **point-in-time snapshot** — the regime at `horizon_date` versus the anchor trajectory, not a cumulative "emerged by +k". Probabilities are therefore **not** forced monotone in *k*. Paths that rise then fall back (or fall then recover) net to `plateau`.

### 3.1 Anchors

| Country | anchor_date | Cumulative confirmed cases | Cumulative confirmed deaths | Source |
|---|---|---|---|---|
| **DRC** | **2026-08-15** | **4,945** | **2,325** | INSP sitrep N°093 for the reporting day of 15 Aug (published 16 Aug); processed CSV row 2026-08-15 (INSP-PDF fallback, `insp_fallback` block, post `sitrep-n093-mvebdb-15-08-2026`). CFR 47.0%; 1,040 recoveries; 101 new cases and 53 new deaths in 24 h. |
| **Uganda** | **2026-07-28** | **20** | **2** | Uganda MoH dashboard snapshot (`numerical_data_uganda_*.csv`, `dashboard_as_of_date` 2026-07-28, "Updated 21 days ago"). Corroborated unchanged by Africa CDC briefs to the reporting date of 8 Aug and by WHO sitrep 12 (data of 2 Aug: 20 confirmed / 2 confirmed, plus 1 probable case and 1 probable death). |

The DRC anchor is **3 days stale** relative to `forecast_date` (nothing later than the data of 15 Aug exists in the repository), which is why `days_from_anchor` at +1 is 8 rather than 7. Uganda's is **21 days stale by dashboard**, 16 by Africa CDC corroboration.

### 3.2 Operational definition of the four regimes

**The DRC anchor regime is renewed growth.** Weekly rate 77.2 → 77.1 → 82.7 → ~91.5/day (day-of-week-corrected), *r* = +0.0281/day over 14 days (95% CI +0.0006 … +0.0557, just excluding zero) and +0.0127/day over 21 days, Rt proxy **1.21 [0.98, 1.47]** on 21 days and **1.50 [1.01, 2.11]** on 14 days. `continued_trend` therefore means "growth continues at broadly the present pace".

Classification is on the **two-week centred growth ratio** around the horizon week, ĝ_k = √(I_{k+1}/I_{k−1}) with I₀ = the anchor week. Two weeks is the minimum window over which a reader of the curve can say the *shape* changed rather than that one week was noisy; classifying on the single-week ratio turns ordinary week-to-week variation into spurious regime change (the first version of the simulation did exactly that and returned an implausible 0.71 at +1).

| regime | operational threshold (cases; g₀ = 1.10/week) | implied *r*, Rt (GI 15.4/9.3 d) |
|---|---|---|
| `continued_trend` | ĝ ∈ (1.03, 1.20) with no earlier large excursion — growth persists at broadly the current pace | *r* ∈ +0.004 … +0.026/d; Rt ≈ 1.06–1.45 |
| `plateau` | ĝ ∈ [0.92, 1.03] — levelled off relative to now, **or** a large excursion beyond [0.88, 1.26] that has returned inside the band by the horizon | net small change, shape visibly altered |
| `peak_decline` | ĝ < 0.92 **and** the decline continues into the following week (ĝ_{k+1} ≤ 1.05·ĝ_k) **and** the endpoint is below the running maximum | *r* ≤ −0.012/d; Rt ≤ ~0.90 |
| `reacceleration` | ĝ ≥ 1.20 — a marked step up on the current growth pace | *r* ≥ +0.026/d; Rt ≥ ~1.45 |

Death bands are shifted to that series' own anchor growth (g₀ = 1.15/week): `continued_trend` ĝ ∈ (1.07, 1.26), `plateau` [0.95, 1.07], `peak_decline` < 0.95 sustained, `reacceleration` ≥ 1.26.

Requiring the decline to *continue into the following week* is what makes `peak_decline` mean "a clear peak followed by sustained decline" rather than "one low week"; the simulation therefore runs six weeks so the +4 classification can test weeks +5 and +6.

For **Uganda**, at zero reported incidence and formally closed, the salient change is `reacceleration` = renewed sustained reported transmission (a new confirmed case with an onward chain in force at the endpoint). `plateau` there means a transient isolated detection that is contained, so incidence at the endpoint nets back to flat; `peak_decline` means a small cluster that visibly peaks and is extinguished inside the window.

---

## 4. DR Congo — dynamics read

### 4.1 Series reconstruction, gaps and harmonisation allocations

The reconstructed series has **87 reporting days** from 2026-05-14. Gaps with increments spread evenly across missing days: 14→17 May, 11→13 Jun, 25→27 Jun, 27→29 Jun, 15→17 Jul, 28→30 Jul (only 29 Jul interpolated, and tightly: 3,442 → 3,605 over two days). **No day between 3 and 15 August is interpolated** — all thirteen are published, data-dated values (§1.2).

Documented retrospective attachments and unallocated data, all from `context_summary.json`:

| date | event | size |
|---|---|---|
| 2026-07-22 | INSP "integrated the harmonised provincial databases of Ituri and North Kivu" and footnoted that the increase "does not reflect only the notifications of the last 24 hours" | raw increment **+369 cases / +236 deaths**; neighbour-mean (20, 21, 23, 24 Jul) replacement 70.8/37.8 → **excess ≈ +298 cases / +198 deaths** |
| 2026-07-26 / 27 | North Kivu deaths harmonisation, Katwa | −2 then **+11** deaths, retrospective |
| 2026-07-30 | 7 Haut-Uélé deaths "under harmonisation" integrated; Tshopo's Wanie-Rukula **excluded** pending harmonisation | +7 deaths; ≥1 case withheld |
| 2026-08-02 | North Kivu cumulative deaths advanced 23 units although only 14 confirmed deaths were recorded in 24 h | ≈ **+13 retrospective deaths** |
| 2026-08-06 | INSP announces 15 new confirmed deaths on its cover and 42 in its key messages while the cumulative advances +37 | ≈ +22 unexplained |
| **2026-08-12** | INSP notes the **cumulative figures of Haut-Uélé have been harmonised** with the provincial management team; carries **84 confirmed Ituri treatment-centre deaths "to be allocated"** by health zone; alert table lists five provinces where the text says six (Bas-Uélé absent) | unquantified |
| **2026-08-13** | **98** Ituri treatment-centre deaths awaiting allocation; Bas-Uélé and Tshopo marked "not available" | unquantified |
| **2026-08-15** | **130** Ituri treatment-centre deaths still "to be allocated"; a Makiso-Kisangani case of 14 Aug had been omitted from N°092's cumulative, so the cumulative rises 102 while 101 new cases are reported | +1 case backfill |

WHO's report on the data of 2 Aug attributed that week's "markedly lower proportional increases (16.6% cases, 18.8% deaths)" to **the absence of the large retrospective reconciliation that had inflated the previous week**, and shades its most recent epidemiological week as incomplete. For the week to 26 July WHO had quantified the effect: of 839 additional cases and 470 additional deaths, **272 cases and 174 deaths came from retrospective reconciliation**.

Because the destination of the 22 July excess remains unknowable from published data, three allocations are carried:

- **A (base, weight 0.45):** excess removed by neighbour-mean replacement.
- **B (0.40):** excess redistributed backward pro rata over the four weeks ending 19 Jul.
- **C (0.15):** raw series, excess left where published.

None of the three touches any date after 22 July, so **all three give identical weekly figures and identical short-window growth rates from 3 August onward.** They differ only on the 28- and 35-day windows. That is why this week's read is far more robust than the prior two runs': the current signal sits entirely inside the un-contested part of the series.

### 4.2 Weekly incidence (week ending Sunday)

**Confirmed cases**

| week ending | A | WoW | B | WoW | C (raw) | WoW | days |
|---|---|---|---|---|---|---|---|
| 2026-06-28 | 255.5 | 1.07 | 310.9 | 1.30 | 255.5 | 1.07 | 7 |
| 2026-07-05 | 320.5 | 1.25 | 390.0 | 1.25 | 320.5 | 1.25 | 7 |
| 2026-07-12 | 339.0 | 1.06 | 412.5 | 1.06 | 339.0 | 1.06 | 7 |
| 2026-07-19 | 460.0 | 1.36 | 559.8 | 1.36 | 460.0 | 1.36 | 7 |
| 2026-07-26 | 540.8 | 1.18 | 540.8 | 0.97 | 839.0 | 1.82 | 7 |
| 2026-08-02 | 540.0 | 1.00 | 540.0 | 1.00 | 540.0 | 0.64 | 7 |
| 2026-08-09 | **579.0** | **1.07** | 579.0 | 1.07 | 579.0 | 1.07 | 7 |
| 2026-08-16 (part) | **564.0** | **1.14** | 564.0 | 1.14 | 564.0 | 1.14 | **6** |

**Confirmed deaths**

| week ending | A | WoW | B | WoW | C (raw) | WoW | days |
|---|---|---|---|---|---|---|---|
| 2026-07-12 | 198.0 | 1.40 | 254.1 | 1.40 | 198.0 | 1.40 | 7 |
| 2026-07-19 | 248.0 | 1.25 | 318.2 | 1.25 | 248.0 | 1.25 | 7 |
| 2026-07-26 | 271.8 | 1.10 | 271.8 | 0.85 | 470.0 | 1.90 | 7 |
| 2026-08-02 | 270.0 | 0.99 | 270.0 | 0.99 | 270.0 | 0.57 | 7 |
| 2026-08-09 | **304.0** | **1.13** | 304.0 | 1.13 | 304.0 | 1.13 | 7 |
| 2026-08-16 (part) | **314.0** | **1.21** | 314.0 | 1.21 | 314.0 | 1.21 | **6** |

WoW for the partial week is computed on a per-reporting-day rate, so it is comparable. **Day-of-week correction, and it makes the uptick slightly smaller but does not remove it.** Day-of-week ratios estimated from 13 July onward (cases, allocation A, ratio to the 7-day centred mean): Mon 0.900, Tue 1.102, Wed 0.975, Thu 0.959, Fri 1.080, Sat 1.146, **Sun 0.889**. The reported days 10–15 Aug are Mon–Sat, whose ratios sum to 6.162, so the six-day mean overstates the full-week mean by a factor 1.027. Corrected full-week estimates: **cases ≈ 640 (91.5/day, WoW 1.11)**, **deaths ≈ 356 (50.9/day, WoW 1.17)**. Either way the week ending 16 August is on course to be the **largest week of the outbreak on both metrics**, and it is the second consecutive record week.

Published daily confirmations, data-dated, 3–15 Aug: 72, 99, 80, 67, 89, 85, 87, 68, **118**, 100, 62, 116, 101(+1). Deaths: 44, 50, 49, 37, 29, 44, 51, 50, 67, 56, 30, 58, 53.

### 4.3 Growth rate, doubling time, Rt proxy

Log-linear regression of log(daily incidence) on time, windows ending at the anchor data day (2026-08-15). Allocations A, B and C are identical for windows ≤ 21 days.

| metric | window | *r*/day (A) | 95% CI | *r*/day (B) | *r*/day (C) | doubling time (A) |
|---|---|---|---|---|---|---|
| cases | 10 d | +0.0302 | −0.0169 … +0.0774 | +0.0302 | +0.0302 | 22.9 d |
| cases | **14 d** | **+0.0281** | **+0.0006 … +0.0557** | +0.0281 | +0.0281 | **24.6 d** |
| cases | **21 d** | **+0.0127** | **−0.0013 … +0.0267** | +0.0127 | +0.0127 | 54.7 d |
| cases | 28 d | +0.0094 | −0.0008 … +0.0197 | +0.0080 | −0.0001 | 73.4 d |
| cases | 35 d | +0.0146 | +0.0071 … +0.0220 | +0.0086 | +0.0113 | 47.6 d |
| deaths | 10 d | +0.0409 | −0.0172 … +0.0989 | +0.0409 | +0.0409 | 17.0 d |
| deaths | 14 d | +0.0107 | −0.0208 … +0.0423 | +0.0107 | +0.0107 | 64.6 d |
| deaths | **21 d** | **+0.0197** | **+0.0042 … +0.0352** | +0.0197 | +0.0197 | **35.3 d** |
| deaths | 28 d | +0.0127 | +0.0032 … +0.0222 | +0.0109 | +0.0022 | 54.6 d |
| deaths | 35 d | +0.0147 | +0.0075 … +0.0218 | +0.0071 | +0.0111 | 47.3 d |

The 14-day case rate is **positive with a CI that excludes zero** (+0.0006 … +0.0557) — the first time in three runs. The 21-day rate (+0.0127) is lower because the window opens on the flat first week of August; the 14-day window is the cleanest read of the current regime. The 21-day **death** rate is positive with a CI excluding zero (+0.0042 … +0.0352), and the 14-day death rate is low only because it opens on the soft 29-deaths day of 7 August.

**Wallinga–Lipsitch Rt proxy** (allocation A, cases):

| GI mean / sd | Rt from **14-d *r*** | Rt from **21-d *r*** | Rt from 28-d *r* |
|---|---|---|---|
| 14.0 / 9.0 d | 1.44 | 1.19 | 1.14 |
| **15.4 / 9.3 d** (Nash 2024 pooled SI) | **1.50** | **1.21** | 1.15 |
| 12.0 / 5.2 d | 1.39 | 1.16 | 1.12 |

95% CI: **Rt ∈ [1.01, 2.11]** on the 14-day estimate, **[0.98, 1.47]** on the 21-day estimate. Deaths give Rt = 1.33 [1.07, 1.64] on 21 days.

**Trajectory of this quantity across four runs:** ~1.5–2.1 (2026-07-28) → 1.07–1.38 (08-04) → **1.05–1.27, best 1.06 with the CI straddling 1** (08-11) → **1.16–1.50, best 1.21–1.50 with both CIs' lower bounds at or above ~1.0** (this run). Rt sat *on* the CDC-defined peak threshold for three weeks and has now moved back **above** it. Converting the present regime into sustained decline now needs a transmission reduction of roughly **17–33%**, not the 5–15% that would have sufficed a week ago.

### 4.4 Changepoint scan

Single-break piecewise log-linear fit of log(daily incidence), all three allocations × five windows. Selected rows:

| metric | alloc | window | single *r* | best break | *r* before | *r* after | F(2, n−4) |
|---|---|---|---|---|---|---|---|
| cases | A | 21 d | +0.0127 | 2026-07-31 | +0.0363 | +0.0253 | 1.44 |
| cases | A | 28 d | +0.0094 | 2026-07-26 | +0.1028 | **+0.0127** | 3.28 |
| cases | A | 35 d | +0.0146 | **2026-07-26** | +0.0562 | **+0.0127** | **5.07** |
| cases | A | 42 d | +0.0162 | 2026-07-14 | −0.0534 | +0.0106 | 5.28 |
| cases | B | 35 d | +0.0086 | 2026-07-20 | +0.1005 | +0.0104 | 4.35 |
| cases | C | 35 d | +0.0113 | 2026-07-23 | +0.1172 | +0.0047 | 6.31 |
| cases | C | 49 d | +0.0192 | **2026-07-22** | +0.0252 | −0.0096 | 5.40 |
| deaths | A | 21 d | +0.0197 | 2026-08-06 | +0.0347 | **+0.0409** | 0.84 |
| deaths | A | 35 d | +0.0147 | 2026-07-28 | +0.0324 | +0.0239 | 2.30 |
| deaths | C | 35 d | +0.0111 | 2026-07-23 | +0.1149 | +0.0118 | 5.17 |

Two readings matter. First, **the break the prior run found in late July is still the best single break, and its post-break slope has flipped sign in the reading: it is now clearly positive (+0.0104 … +0.0127/day under A and B), not "flat"** — the same break, three weeks of extra data, and the segment after it is a growth segment. Second, **within the last 21 days there is no significant break at all** (F = 1.44 for cases, 0.84 for deaths, both far below the ~3.6 needed for p ≈ 0.05 on n = 21): the current regime is not "a plateau that just broke", it is a single growth segment running from late July, with the last two weeks its fastest part. Under allocation C the break sits on 22 July, exactly the harmonisation date, which is why C is down-weighted.

### 4.5 Confounder / reporting-artifact assessment

**Could the mid-August uptick be an artifact that mimics re-acceleration? Six checks, five of which say no.**

1. **Test positivity rose, it did not fall.** `npi_summary.json[5]`: national 21.3% (400 samples, 8 Aug), 21.5% (405, 9 Aug), 20.7% (376, 10 Aug), 22.9% (516, 11 Aug); then Ituri-specific 80 of 249 = 32.1% (12 Aug), 57 of 284 = 20.1% (13 Aug), 93 of 336 = 27.7% (14 Aug), **89 of 288 = 30.9% (15 Aug)**, against Ituri's 20.8% on 6 August. A testing scale-up produces rising counts with **falling** positivity; a detection ceiling produces flat counts with **high** positivity. Rising counts *and* rising positivity on stable 250–340 samples/day is the signature of genuinely rising incidence. The 11 August record of 118 cases did coincide with a jump in samples (516), so that single day is partly throughput — but 14 and 15 August are not.
2. **Alerts and contact denominators rose in step.** Alerts: 1,282 (8 Aug) → 1,426 → 1,605 → 1,542 → 1,531 → 1,679 → 1,699 → **1,730 (15 Aug)**. Contacts to be followed: 17,141 (8 Aug) → 16,183 → 16,862 → 20,728 → 20,740 → 21,926 → 16,802 → **24,383 (15 Aug)**. New contacts listed around the day's Ituri cases: 898 (14 Aug), 810 (15 Aug). These are independent of laboratory throughput.
3. **Deaths rose faster than cases**, and death-to-case ratio rose modestly: 0.500 (wk 2 Aug) → 0.525 (wk 9 Aug) → 0.557 (10–15 Aug). Ituri death alerts: 64 (11 Aug) → 88 (12 Aug) → 77 (13 Aug) → 72 + 23 carried over (14 Aug), with post-mortem swabs 42 → 50 → 40 → **69**. A mortality rise is far harder to manufacture by changed testing than a case rise.
4. **Geographic diffusion resumed and reached a sixth province.** 53 health zones (7 Aug) → **54 on 12 Aug (Bas-Uélé's Buta, the sixth province)** → **55 on 13 Aug (Tshopo health zone)**. North Kivu confirmed cases in seven health zones on 12 Aug (Katwa 13, Beni 5, Butembo 2, Musienene 2, Kyondo 1, Mabalako 1, Vuhovi 1). `flexible_summary.json[88]` (medRxiv, 12 Aug 2026) puts **Rethy (Ituri)** as the highest-hazard unaffected zone, ~75% probability of a first case within 14 days if conditions persist.
5. **Care demand absorbed new capacity as fast as it was added.** Ituri installed beds rose 985 (13 Aug) → **991 (14 Aug, with the new Mongbwalu treatment centre inaugurated)**; occupancy nonetheless 545/991 (55.0%) then 548/991 (55.3%) with **Bambu (confirmed and suspected), Fataki and Nizi (confirmed) and Aru, Kilo, Logo and Kigonze (suspected) all saturated** on 15 Aug, 31 patients in critical condition. North Kivu 170/206 (82.5%) with **suspected-case beds at 100%**, and suspected cases in Butembo, Masereka, Vuhovi and Kalunguta isolated in facilities that are not transit centres. Haut-Uélé: Wamba transit isolation centre **exceeded fourfold**; no standard treatment centre in any of its six affected health zones.
6. **The one genuine artifact risk points the other way — it would have *suppressed* the anchor week, not inflated it.** Industrial action intensified during the anchor week: the **Kasenyi treatment centre stopped work from 12 August and Nizi from 13 August** over months of unpaid bonuses (Radio Okapi 14 Aug; AP via ABC News 15 Aug reports Nizi "closed temporarily" after workers went more than three months without pay — `effectiveness_summary.json[28]`); the Kasenyi CTE did not report on 12 August because of a strike; a **decontamination workers' strike** is cited by INSP on 13, 14 and 15 August as a cause of limited ring opening; **non-payment of point-of-entry providers in Ituri, North Kivu and Haut-Uélé caused a strike that deprived six Haut-Uélé points of control of reporting on 15 August**; police at the Katwa and Kitatumba treatment centres are unpaid. If anything the reported 10–15 August figures **understate** true incidence.

**Reporting incompleteness — all of it downward-biasing, i.e. the record week is a floor not a ceiling:**

- **Bas-Uélé, from the very day it became affected, transmits no surveillance data**: every alert indicator "not available" on 12, 13 and 14 August (`context_summary.json[186]`).
- **Tshopo transmitted no alert data at all on 13, 14 and 15 August** and remains "non-reporting"; point-of-control activation 7 of 20 (35%) with completeness 51–57%; stockouts of head covers and surgical masks at zero, 349 kg of chlorine against a need of 1,800 kg.
- **Haut-Uélé** recorded 26 alerts on 12 Aug, **5 on 13 Aug**, 31 on 14 Aug, **7 on 15 Aug**; contact follow-up 69.7% → 61.6% → 61.8% with no consolidated data on 15 Aug because four health zones did not report; only 10 of 38 priority points of entry activated (26.3%).
- **Ituri infection-prevention reporting covers only 9 of its 12–14 reporting health zones**, and ring opening has collapsed: 19 of 143 rings (12 Aug), 19 of 163 (13 Aug), 23 of 115 (14 Aug), **21 of 171 (15 Aug) = 12%**.
- **Contact identification, not follow-up, is the binding gap.** Africa CDC, 10 August (`context_summary.json[180]`): the 82.7% follow-up rate is of *listed* contacts only; about **eight contacts are listed per confirmed case against a target of 40–60**, so against the 78,000–118,000 contacts expected for the 1,958 cases of the preceding three weeks, **true contact-tracing coverage is 12–18%**. AP (15 Aug) repeats that **60–70% of new cases arise in people who were not being monitored**; the Irish Times (4 Aug) puts it above 80%.
- **North Kivu is being detected essentially at death.** Provincial CFR **71.4% (12 Aug)**, 71.0% (13 Aug), ~69.9% (14 Aug) — up from 67.0% on 7 August, against **Ituri's 43.4%** (1,726 deaths on 3,979 cases, 12 Aug; 1,745 on 4,020, 13 Aug). Butembo 82–85%, Kyondo 80–85%, Beni 73–76%, Katwa 67–68%. North Kivu holds 588 cumulative cases with 411 deaths by 14 August. A **28-point** CFR gap is late detection, not different biology.

**Upward forces (toward `continued_trend` / `reacceleration`):**

- Community resistance escalated in North Kivu: near-daily assaults on responders in Butembo with **four health facilities burned and seven further arson attempts prevented** (REHDO via Radio Okapi, 12 Aug); a positive body removed by the community at Misebere (Katwa) on 10–11 Aug; two safe burials failed at Kitovo and Butuhe on 11 Aug; a body-bag refusal at Kazebere on 14 Aug; a persistent rumour in Katwa that "infected Ebola tablets" are being distributed (15 Aug); refusals of decontamination at Rwampara because "chlorinated water brings Ebola" (14 Aug); 2,035–2,187 refusals of screening per day in North Kivu (2.5–2.8%). `acceptance_summary.json[13]`: the Bishop of Butembo-Beni appealed publicly on 16 August to families who retrieve and handle bodies before response teams arrive.
- Armed non-state actors have assumed an enforcement role: a task force created 10 August formally associates Wazalendo self-defence fighters and citizen movements with the response in Butembo (`other_findings_summary.json[29]`).
- Insecurity: safe burial blocked at the Epulu/Zunguluka point of control (Mambasa) for security reasons on 15 Aug; ring opening limited by insecurity at Komanda; Red Cross volunteers suspended in Wamba for a day on 11 August, paralysing decontamination and burials there.
- **No deployable vaccine within the horizon.** WHO's TAG recommended on 7 August that Ervebo enter a **Phase 3 randomised trial** (`flexible_summary.json[93]`; Gavi 7 Aug); as of 12 August the protocol was still being submitted to DRC regulatory and ethics committees and no trial had begun, with WHO saying results "would likely take months" (`effectiveness_summary.json[17]`). Bundibugyo-specific candidates (Oxford ChAdOx1, Moderna mRNA) remain Phase 1. There will be no population-level vaccine effect inside four weeks.
- WHO's redating of the outbreak's start to **February 2026** on genomic evidence (`other_findings_summary.json[22]`, 10 Aug) means ~6 months of transmission — long enough that a genuine peak is conceivable, but also long enough to have sustained itself through two apparent lulls already.

**Downward forces (toward `plateau` / `peak_decline`):**

- The largest financing and policy scale-up of the outbreak lands inside the window: **US$450m mobilised, US$242m newly announced by the United States on 5 August, up to US$50m from Gavi** (`flexible_summary.json[97]`, Africa CDC 10 Aug), plus the presidential "One Response, six mutually reinforcing interventions" framework (village-centred community response, protocol-governed expanded Ervebo use, free essential health services with predictable health-worker payment, treatment access, humanitarian integration, unified financial tracking). Africa CDC's three-month statement of **17 August** calls for its immediate and full implementation. Interventions of this kind have a 2–4-week effect lag, i.e. they would bite between +2 and +4.
- Capacity additions: the 100-bed Rwankole centre (4 Aug), the new **Mongbwalu treatment centre (14 Aug)**, a Musienene CTE under construction, ambulances handed to Musienene, Rungu and Gombari on 15 August, 30 of 32 Ituri ambulances available on 15 August with 28 of 28 trips successful.
- Behavioural measures with plausible fast effect: the **Catholic diocese of Butembo-Beni suspended funeral masses with the body present, large gatherings, choir practices and inter-parish activities from 13 August** (`effectiveness_summary.json[31]`); Ituri launched a **four-day mass antimalarial distribution on 14 August across Bunia, Nyakunde, Mongbwalu and Rwampara targeting more than a million people**, explicitly to strip fever cases out of the Ebola suspect pool (`effectiveness_summary.json[30]`) — note this could *also* change the reported curve's shape by changing who presents.
- National contact follow-up recovered above the 85% threshold on 15 August (85.3%, 20,791 of 24,383), Ituri 89.8%, Tshopo 100%.
- Alert verification held at 90–97% throughout 8–15 August.
- **The IHR Emergency Committee's second meeting is scheduled for today, 18 August 2026**, with an updated Rapid Risk Assessment prepared for it (`flexible_summary.json[50]`, WHO DON614 of 1 Aug restated in DON615 of 14 Aug) — a defined decision point that could trigger further escalation inside the window.

### 4.6 External quantitative reads (context, not inputs)

- `flexible_summary.json[87]` — medRxiv (12 Aug 2026, Verheyden & Mudogo): back-calculated transmission onset **19 April 2026** (95% HDI 9–27 April), early-phase *r* = **0.1261/day (CI 0.0885–0.1636)**, doubling time **5.50 d (4.24–7.83)**, roughly three-fold faster than prior Bundibugyo outbreaks. Two-author preprint. Useful only as a benchmark for how far the current *r* (+0.013 to +0.028/day) has fallen from the early phase — the epidemic is far slower than it was, but it is no longer flat.
- `flexible_summary.json[1]` — INRB phylodynamic doubling time **11.7 d (95% HPD 6.8–17.5)** from 139 genomes sampled 2 May – 23 Jun, with "a possible deceleration by early June". The current case-based doubling time of 23–55 d remains much longer.
- `flexible_summary.json[4]` — US CDC MMWR (11 Jun) median **R0 = 2.51 (IQI 2.27–2.82)**; scenario projections to 22 Aug 2026 spanning <10,000 cases under 70% isolation to ≥20,000 under 20%. Realised: 4,945 confirmed by 15 Aug, 2–4× under-ascertained.
- `flexible_summary.json[72]` — Preprints.org (30 Jul, Tambe) health-zone Rt at a 24 Jul data lock: **Bambu 1.97, Butembo 1.96, Katwa 1.94** against Bunia 1.16, Tchomia 0.72, Rwampara 0.71, Beni 0.53. The three high-Rt zones are exactly where the North Kivu CFR is now 67–85%. Author states holdout prediction intervals covered observations only 66.7–75% of the time.
- `flexible_summary.json[90]` — Preprints.org (13 Aug, Akem): of 51 affected DRC health zones, 17 completed 21 days without a newly attributed confirmed case by 2 Aug; **10 recurred (58.8%, 95% CI 32.9–81.6%)**; Kaplan–Meier cumulative recurrence 20.0% by day 7, 41.3% by day 14, 48.7% by day 21, 56.0% by day 28; all recurrent zones bordered a zone with confirmed activity in the preceding 21 days. Concludes the 21-day interval is not a stand-alone de-escalation trigger. This is the in-repo empirical base rate for "quiescence is not extinction" and is used qualitatively for Uganda.
- `flexible_summary.json[37]` — medRxiv (30 Jul) rolling-origin forecast evaluation on this very series: a Gompertz saturating-growth benchmark had the **worst** 80% interval coverage at every horizon (25.9–34.1% for cases) and was excluded; the authors argue **21 days, not 28, is the longest routine operational horizon** supportable by the mature history. Taken as a warning that the +4 horizon (29 days from anchor) is beyond what this series supports well, which is reflected in the wide interior probabilities there.
- `flexible_summary.json[5]` — WHO stochastic SEIRD study, *Lancet Infect Dis* 25 Jun 2026: 12-week cross-border importation probabilities **Uganda 94.2%**, South Sudan 69.3%, Rwanda 8.6%, Burundi 2.0%. Context for Uganda's re-emergence hazard, not an input (it was calibrated when Uganda still had an active chain).

### 4.7 Quantitative anchoring (simulation) and the judgement adjustments applied

`2026-08-18_turning-point-forecast-full_sim.py`, 300,000 paths. Weekly log-growth is AR(1) (φ = 0.30, σ = 0.095) around an uncertain control drift δ ~ N(−0.022, 0.058)/week, plus per-week reporting-artifact hazards (harmonisation backfill 15% at +0.22 log; disruption/strike suppression 22% per week but **32% in the +1 week because the strikes are live at `forecast_date`**; 65% of each unwinding the following week, which is what generates the excursion-and-return `plateau` paths). Deaths are a lagged convolution of the case path (weights 0.45/0.35/0.20 at 1/2/3-week lags) blended 60:40 with the death series' own current growth, with additional retrospective-attachment (20%) and swab-suppression (18%) hazards — this enforces the case-to-death lag structurally rather than by fiat.

**On the drift prior.** The prior run used δ ~ N(−0.045, 0.050) and the realised week went the other way. Empirically, an OLS fit of the nine observed weekly log-ratios on week index gives a slope of **+0.008/week** — this outbreak's weekly growth has shown *no* downward trend over three months. δ̄ = −0.022 is therefore a deliberately modest expectation of control, chosen so that ~35% of paths still accelerate.

Simulated `any_substantial_change`:

| scenario | cases +1..+4 | deaths +1..+4 |
|---|---|---|
| **base** | **0.60 0.72 0.81 0.87** | **0.39 0.50 0.59 0.68** |
| no control drift (δ = 0) | 0.57 0.70 0.80 0.86 | 0.38 0.48 0.56 0.65 |
| strong control (δ = −0.06/wk) | 0.68 0.79 0.87 0.91 | 0.40 0.54 0.65 0.75 |
| no control, wide (σ_δ = 0.09) | 0.65 0.78 0.86 0.91 | 0.39 0.50 0.62 0.72 |
| artifacts off | 0.54 0.68 0.76 0.82 | 0.29 0.38 0.48 0.59 |
| artifacts high (22%/30%/40%) | 0.61 0.73 0.83 0.88 | 0.39 0.50 0.59 0.68 |
| lower current growth (g₀ = 1.06) | 0.65 0.74 0.82 0.87 | 0.45 0.54 0.62 0.70 |
| higher current growth (g₀ = 1.16) | 0.57 0.71 0.81 0.87 | 0.35 0.47 0.57 0.67 |
| noisier weeks (σ = 0.15) | 0.66 0.77 0.85 0.90 | 0.40 0.52 0.61 0.70 |
| quieter weeks (σ = 0.08) | 0.58 0.71 0.80 0.86 | 0.39 0.49 0.58 0.67 |
| no artifact reversion | 0.62 0.72 0.80 0.86 | 0.42 0.49 0.58 0.67 |
| stronger persistence (φ = 0.5) | 0.61 0.73 0.82 0.87 | 0.39 0.50 0.59 0.68 |

The base split for cases is continued 0.40/0.28/0.19/0.13, plateau 0.35/0.34/0.34/0.32, peak 0.08/0.16/0.24/0.30, reacceleration 0.17/0.23/0.24/0.25. For deaths: continued 0.61/0.50/0.41/0.32, plateau 0.29/0.37/0.42/0.45, peak 0.00/0.01/0.04/0.08, reacceleration 0.10/0.12/0.13/0.14.

**Judgement adjustments applied on top of the simulation:**

- **`continued_trend` raised at every horizon (0.40/0.28/0.19/0.13 → 0.52/0.40/0.31/0.26).** Three reasons. (i) The simulation's `continued_trend` band on the two-week centred ratio (1.03–1.20) is still narrower than how a reader classifies a curve; a week ending 23 August at 660–700 confirmed cases would be called "still rising", not "plateau". (ii) **Parag & Donnelly 2022**: an upward R-change that has already been detected implies a substantial underlying change, and detection lags are of the order of the generation time (~15 d for BDBV per Nash 2024) — so the transmission increase now visible in the reported curve is already ~2 weeks old and has considerable committed momentum. Nothing in the 15 August data indicates it has stopped. (iii) Right-truncation and progressive consolidation in this series are **upward** and large (§4.5, §4.1), so the first published +1 and +2 weeks will under-read and be revised up, which moves mass out of `plateau`/`peak_decline`.
- **`peak_decline` held well below the simulation (0.08/0.16/0.24/0.30 → 0.04/0.10/0.16/0.20).** Rt is 1.21–1.50 with both CIs' lower bounds at or above ~1.0; getting to a sustained two-week growth ratio below 0.92 requires a 17–33% transmission reduction, and every operational lever that would deliver it is degrading: 12% of Ituri rings opened, 12–18% true contact coverage, eight contacts listed per case against a target of 40–60, treatment centres closed by strikes, no vaccine, 60–80% of cases arising off contact lists, four burned health facilities in Butembo. The Kivu 2018–20 base rate says a *confirmed* clear peak plus sustained decline inside four weeks is a minority outcome in a conflict setting where the peak came ~8 months in after two resurgences. Against that, the response's financing and policy scale-up is genuinely the largest of the outbreak and lands at +2 to +4, and the diocese burial restrictions and the mass antimalarial campaign could act fast — which is why `peak_decline` still climbs steeply rather than being suppressed. At +4 (0.20) it is essentially unchanged from the prior run's 0.22 despite Rt having risen: the four extra weeks of elapsed epidemic and the larger response package offset the worse current growth rate.
- **`reacceleration` held slightly below the simulation at the far horizons (0.17/0.23/0.24/0.25 → 0.20/0.21/0.22/0.22), and raised at +1.** Raised at +1 because the curve is *already* accelerating within the window (r over 14 days exceeds r over 21 days), because a harmonisation dump is a demonstrated 15%-per-week hazard of the right size, and because Bas-Uélé, Tshopo and Haut-Uélé each have a catch-up dump pending. Held flat-to-lower at +3/+4 because sustained ≥20%/week growth for a month would imply ~1,300 confirmed cases/week by mid-September, which no in-repo indicator or external model supports, and because its drivers are **per-week hazards rather than accumulating ones**.
- **`plateau` set at 0.24/0.29/0.31/0.32**, below the simulation's 0.35/0.34/0.34/0.32 at the near horizons. The excursion-and-return mechanism is real (a live strike suppressing +1 and then reverting is the single most likely way to generate it), but the simulation's version fires too readily on ordinary noise.
- **Deaths held below cases at every horizon** (§4.9).
- **No probability is 0.00 or 1.00 anywhere in the CSV.**

### 4.8 DRC — cases (final)

Anchor: **4,945 cumulative confirmed cases, 2026-08-15**; ~91.5 confirmed/day day-of-week-corrected over 10–15 Aug (82.7/day the week before, 77.1/day the week before that); *r* = **+0.0281/d (14 d, CI +0.0006…+0.0557)**, +0.0127/d (21 d); Rt proxy **1.21 [0.98, 1.47]** on 21 days and **1.50 [1.01, 2.11]** on 14 days; no significant changepoint inside 21 days; the late-July break's post-break slope is now clearly positive. **State: re-accelerating out of a three-week plateau, with a record daily count (118 on 11 Aug), two consecutive record weeks, a sixth affected province, rising test positivity, rising alerts and rising contact denominators — and with the reported figures probably understated by live strikes and three non-reporting provinces.**

| horizon | continued_trend | plateau | peak_decline | reacceleration | any_substantial_change |
|---|---|---|---|---|---|
| +1 (2026-08-23) | **0.52** | 0.24 | 0.04 | 0.20 | **0.48** |
| +2 (2026-08-30) | **0.40** | 0.29 | 0.10 | 0.21 | **0.60** |
| +3 (2026-09-06) | 0.31 | 0.31 | 0.16 | 0.22 | **0.69** |
| +4 (2026-09-13) | 0.26 | 0.32 | 0.20 | 0.22 | **0.74** |

`continued_trend` — growth continues at broadly +10–11%/week — is the modal single regime at +1 and +2, ties with `plateau` at +3 and falls just below it at +4. Among the changes, `plateau` (growth flattening back onto the shelf, or a strike-driven excursion that reverts) leads at every horizon; `reacceleration` is near-flat per week because its drivers are per-week hazards; `peak_decline` climbs steeply as the 5–17 August financing, policy, capacity and behavioural measures acquire their 2–4-week effect lag.

Against the 2026-08-11 prior (0.35 / 0.51 / 0.61 / 0.68), `any_substantial_change` **rises at every horizon**. The reason is not that a turn has become more likely — `peak_decline` is *lower* at every horizon than a naive reading of the simulation would give — but that the baseline against which change is measured has moved from a stable plateau to an unstable growth regime, and growth regimes change more readily than plateaus.

### 4.9 DRC — deaths (final)

Anchor: **2,325 cumulative confirmed deaths, 2026-08-15** (CFR 47.0%, up from 45.5% on 7 Aug and 44.9% on 2 Aug); ~50.9/day day-of-week-corrected over 10–15 Aug (43.4/day and 38.6/day the two preceding weeks); weekly WoW 1.13 then 1.21; *r* = **+0.0197/d (21 d, CI +0.0042…+0.0352)**, +0.0107/d (14 d), +0.0127/d (28 d); Rt proxy 1.33 [1.07, 1.64] on 21 days; no significant changepoint inside 21 days. Daily deaths 50, **67**, 56, 30, 58, 53 across 10–15 Aug. **State: rising, and rising faster than cases, consistent with the case rise of late July–early August working through the ~9.3-day onset-to-death delay plus swab and confirmation lag. The reported series remains supply-limited by post-mortem swabbing (40–69 swabs against 64–95 Ituri death alerts) and contaminated by an unallocated pool that grew from 84 to 130 Ituri treatment-centre deaths between 12 and 15 August.**

| horizon | continued_trend | plateau | peak_decline | reacceleration | any_substantial_change |
|---|---|---|---|---|---|
| +1 (2026-08-23) | **0.66** | 0.21 | 0.02 | 0.11 | **0.34** |
| +2 (2026-08-30) | **0.54** | 0.28 | 0.05 | 0.13 | **0.46** |
| +3 (2026-09-06) | 0.44 | 0.33 | 0.09 | 0.14 | **0.56** |
| +4 (2026-09-13) | 0.35 | 0.37 | 0.13 | 0.15 | **0.65** |

Death change probabilities are held **below** the corresponding case probabilities at every horizon (0.34 ≤ 0.48, 0.46 ≤ 0.60, 0.56 ≤ 0.69, 0.65 ≤ 0.74), and `peak_decline` for deaths is below `peak_decline` for cases at every horizon too (0.02/0.05/0.09/0.13 vs 0.04/0.10/0.16/0.20). The lag structure: onset-to-death 9.3 d (Nash 2024) plus post-mortem swab and confirmation delay gives a 1–3-week case→death lag. The case regime turned upward around 10 August, so the corresponding death signal is largely **already committed** for +1 and +2 — the death series over the next fortnight is mostly a function of infections already counted — which pins the near-horizon death regime harder to continuation than the case regime. By +3/+4 the death series has had time to mirror whatever the case series does next, so the gap narrows (0.14 → 0.14 → 0.13 → 0.09).

---

## 5. Uganda — dynamics read

### 5.1 State

- Cumulative confirmed cases **20**; confirmed deaths **2** (CFR 10.0%); 18 recoveries; **0** current admissions; **0** contacts under active follow-up since 13 July, with all 831–836 contacts identified since the start having completed 21-day follow-up. 594 alerts verified, 2,482 persons tested, 5,465 travellers screened. Dashboard as-of **2026-07-28**, **"Updated 21 days ago"** — no update in three weeks.
- **New confirmed cases 0 every reported day from 2026-06-22 to 2026-07-28 — 37 consecutive reported zero-incidence days.** Last confirmed case **2026-06-21** (a truck driver on the DRC–Uganda international route). **58 days** from that case to `forecast_date`.
- **Outbreak declared over 2026-07-28.** WHO sitrep 12 (data of 2 Aug) recorded the full 42 days elapsed since the last case, the last patient discharged 16 July, all contacts cleared — while keeping Uganda at **high risk of reintroduction** because of the ongoing DRC outbreak along cross-border mobility corridors. WHO's post-declaration verification runs to **8 September 2026** (`flexible_summary.json[50]`, DON614 restated in DON615 of 14 Aug) — between horizons +3 and +4.
- Africa CDC briefs to the reporting date of 8 August retain Uganda only as a closed historical total and repeat that **Mahagi, Aru and Ariwara require sustained cross-border readiness even though Uganda's outbreak has been declared over**.
- No growth rate, doubling time or Rt is estimable from 37 zero days. **State: quiescent, formally closed, under WHO verification.** The salient regime change is `reacceleration`.

### 5.2 Re-emergence / re-introduction hazard

**Empirical base rate.** Zero detected cases in 5.29 weeks of reported quiescence. A Jeffreys posterior mean for a Poisson weekly rate with 0 events in T weeks is 0.5/T = **0.095/week** → P(≥1 detected case in a week) = 0.090; the rule-of-three 95% upper bound is 0.568/week. That over-states the current configuration: the chain was fully reconstructed, every contact has cleared 21-day follow-up, and **58 days** have elapsed — more than six BDBV incubation periods (8.5 d, Nash 2024) and 16 days beyond the completed 42-day window.

**Pressure that keeps it off the floor, and it is higher this week than last:**

- **DRC importation pressure is now *rising*, not flat.** DRC national incidence went from 579 to ~640 confirmed cases/week and is growing at ~10–11%/week, so the per-week hazard of an exported infection scales with it.
- **The DRC border health zones are active as of the anchor day.** `spread_summary.json`: **Beni, Butembo, Katwa and Musienene all have last confirmed cases dated 15 August**; **Aru advanced to 9 August**; Mahagi 27 July; Ariwara `silent` since 20 July. Beni/Butembo/Katwa are exactly the zones with 67–85% CFR (late detection), near-daily assaults on responders, four burned health facilities and 2,035–2,187 daily refusals of screening.
- **Cross-border flow is concentrated on the corridors that are hottest on the DRC side.** `cross_border__poe_passengers__static.csv` (Imperial College MRC GIDA report of 18 May 2026; `retrieved_on: 2026-05-18`, mirror `checked_at: 2026-07-27`, unchanged): 7 monitored PoEs carry **≈4,357 passengers/day** into Uganda — Kamango/Busunga **1,308**, Mutwanga/Mpondwe **1,047**, Mahagi/Goli 593, Aru/Vurra 566, Ariwara/Odramacaku 448, Boga/Ntoroko 264, Binza/Busanza 131. The two largest are the **North Kivu (Beni/Butembo) corridors**. This is a static May snapshot predating the 27 May official-crossing closures, so it bounds *formal* flow; informal crossings are WHO's stated residual pathway.
- **DRC-side screening on those corridors is degraded.** Point-of-entry providers unpaid in Ituri, North Kivu and Haut-Uélé; a strike deprived six Haut-Uélé points of control of reporting on 15 August; only **1 of Ituri's 11 strategic sites functions without interruption**; the Mukulia point of control was physically disrupted and its providers assaulted (7–11 Aug); Vulindi's equipment was removed.
- **Quiescence is not extinction.** `flexible_summary.json[90]` (Preprints.org, 13 Aug): 58.8% of DRC health zones that completed 21 case-free days subsequently recurred, K-M 56.0% by day 28, and every recurrent zone bordered an actively transmitting zone. **Mbala-Kingebeni et al. (NEJM 2021)**: a Kivu survivor relapsed 149 days after ETU discharge and seeded 91 cases across six health zones; the Kivu 2020 restart came after 52 case-free days. Uganda has 18 survivors, the earliest discharged around June 2026 — well inside that interval.
- **Counter-signal on compliance.** `acceptance_summary.json[9]`: the "disease is not real" denial narrative is recorded across DRC *and Uganda*, with mixed replies (including "crying wolf") to the MoH's 28 July "Uganda is officially Ebola free" post.

**Offsetting downward pressure:** 58 case-free days, a completed and verified 42-day window, a fully cleared contact base, and strong detection capability — mobile laboratories at Bwera (Kasese) and Arua, <24 h sample transport, national plus 6 regional EOCs, task forces in all 31 high-risk districts, >3,028 VHT members and >3,500 health workers trained, digital Passenger Locator Forms. Because this is a forecast of *reported* cases, strong detection raises the probability that a true change appears in the reported curve **and** that it is contained fast. A separate caution: the Uganda dashboard has not updated in 21 days, so a new case might surface in WHO or Africa CDC reporting before it appears in the repository's Uganda series.

**Assembled hazard.** Weekly probability of ≥1 newly reported confirmed case in Uganda ≈ **0.05**, essentially unchanged from last week's 0.04–0.05: seven more case-free days pull it down, a ~10% rise in DRC incidence plus the reactivation of Aru (9 Aug) and the continuing activity of the four large North Kivu corridor zones (15 Aug) push it back up. Conditional split of such an event: ~40% establishes renewed sustained transmission in force at the horizon (`reacceleration`), ~48% is an isolated case contained on detection so incidence nets back to flat (`plateau`), ~12% a small cluster that visibly peaks and is extinguished inside the window (`peak_decline`). Because a chain seeded early persists, the **snapshot** probability of `reacceleration` accumulates across horizons (1 − exp(−0.02 × t) for t = 0.71, 1.71, 2.71, 3.71 weeks from `forecast_date`, discounted at the near horizons for detection lag) while the transient-blip probabilities stay roughly per-week.

### 5.3 Uganda — cases (final)

Anchor: **20 cumulative confirmed cases, 2026-07-28**; 0 new cases for 37 consecutive reported days; **58 days** since the last confirmed case; formally closed, 42-day window completed and verified, WHO verification to 8 Sep. **State: quiescent.**

| horizon | continued_trend | plateau | peak_decline | reacceleration | any_substantial_change |
|---|---|---|---|---|---|
| +1 (2026-08-23) | 0.95 | 0.02 | 0.01 | 0.02 | **0.05** |
| +2 (2026-08-30) | 0.94 | 0.02 | 0.01 | 0.03 | **0.06** |
| +3 (2026-09-06) | 0.91 | 0.03 | 0.01 | 0.05 | **0.09** |
| +4 (2026-09-13) | 0.89 | 0.03 | 0.01 | 0.07 | **0.11** |

Identical to last week at +1, +3 and +4 and one point lower at +2 — a deliberate hold. The extra week of quiescence and the closed verification window argue for a cut; the rising DRC incidence, Aru's reactivation on 9 August, and the four active North Kivu corridor zones on the two highest-volume points of entry argue for a rise. They offset.

### 5.4 Uganda — deaths (final)

Anchor: **2 cumulative confirmed deaths, 2026-07-28**; static since early June. WHO additionally carries 1 probable death (3 total deaths, CFR 14.3% on 21 total cases) — the confirmed series is used, consistent with the DRC arm. **State: quiescent.**

| horizon | continued_trend | plateau | peak_decline | reacceleration | any_substantial_change |
|---|---|---|---|---|---|
| +1 (2026-08-23) | 0.97 | 0.01 | 0.01 | 0.01 | **0.03** |
| +2 (2026-08-30) | 0.96 | 0.01 | 0.01 | 0.02 | **0.04** |
| +3 (2026-09-06) | 0.95 | 0.01 | 0.01 | 0.03 | **0.05** |
| +4 (2026-09-13) | 0.94 | 0.01 | 0.01 | 0.04 | **0.06** |

Deaths sit below cases at every horizon: a death requires a case first, then survives the ~9.3-day onset-to-death delay, then the CFR filter — and Uganda's CFR in this chain was **2/20 = 10%** against **43.4% in Ituri** and **~70–71% in North Kivu**, because cases were detected among followed contacts, all patients received remdesivir, and >40 contacts were listed per patient against about eight in DRC (Africa CDC, 7 and 10 Aug). The 0.01 floors reflect that a small cluster could genuinely peak and extinguish inside a horizon week, and that reporting revisions can produce that shape.

---

## 6. Leading indicators to watch

1. **Whether the week ending 2026-08-16 confirms at ~630–650 confirmed cases once INSP publishes 16 August.** The 10–15 Aug window is Mon–Sat and Sundays read low (ratio 0.889); the day-of-week-corrected projection is ~640 cases and ~356 deaths. Anything above ~620 confirms the second consecutive record week and locks in `continued_trend` as the anchor regime; ~570–600 would mean the surge was mostly a Tue/Fri/Sat clustering artifact and would move mass to `plateau` at +1. Treat the first published value as right-truncated **upward** in this series.
2. **Ituri apparent test positivity with its sample denominator, stripping re-samplings.** 20.8% (6 Aug) → 30.9% (15 Aug) on 250–340 samples/day. A sustained stay above ~30% with flat sample volume means detection is saturating and true incidence is running ahead of the count; a fall back below ~22% on ≥250 samples/day with counts also falling would be the first credible signal of a genuine turn. Apply the 5-percentage-point / 20%-volume corroboration rule from `flexible_summary.json[71]`.
3. **The Nizi and Kasenyi treatment-centre strikes and the decontamination workers' strike.** Kasenyi stopped 12 Aug, Nizi 13 Aug, both over 3+ months of arrears; ring opening in Ituri is at 12%. Resolution would produce a catch-up spike in confirmations (spurious `reacceleration`); escalation to Bunia, Rwampara and Mongbwalu would depress +1/+2 and mimic a peak. **This remains the most likely single source of a false turn in either direction**, and it is why the +1 disruption hazard is set at 32% rather than 22%.
4. **Bas-Uélé and Tshopo reporting.** Bas-Uélé has transmitted no surveillance data since it became affected on 12 August; Tshopo transmitted no alert data on 13, 14 or 15 August. When either starts reporting, expect a catch-up batch — treat any single-day national jump >150 cases as artifact until INSP says otherwise. A seventh province, or Haut-Uélé/Tshopo passing ~8 zones each, would make `reacceleration` the modal regime.
5. **North Kivu's CFR gap and its share of national confirmations.** 71.4% (12 Aug) against Ituri's 43.4%, Butembo 82%, Kyondo 80–85%, Beni 74%. If the gap stays above ~25 points the province is being detected only at death and the national count is a large under-estimate of North Kivu transmission; watch Katwa in particular (13 cases on 12 Aug, 12 on 13 Aug, 5 on 15 Aug of a provincial 8).
6. **Rethy (Ituri).** `flexible_summary.json[88]` gives it a posterior median daily hazard of 0.095 and ~75% probability of a first confirmed case within 14 days of 9 July if conditions persisted. A first case there, or in any zone bordering the current front, is the cheapest early signal that the growth regime is intact.
7. **Post-mortem swab completion against death alerts, and the unallocated Ituri CTE-death pool.** Ituri 42/64 swabs-to-alerts (11 Aug), 50/88 (12 Aug), 40/77 (13 Aug), 69/95 (14 Aug). The pool of Ituri treatment-centre deaths "to be allocated" grew 84 → 98 → 130 between 12 and 15 August; a bulk allocation would produce a spurious death `reacceleration`, and a swab-throughput ceiling would produce a spurious death `plateau`.
8. **Whether the IHR Emergency Committee meeting of 18 August, and the updated Rapid Risk Assessment prepared for it, endorse or contradict a turn.** As of Africa CDC's three-month statement of 17 August the listed obstacles — insecurity and displacement, humanitarian pressure, disrupted essential services, delayed detection, gaps in community trust — were all still described as sustaining transmission, with no measurable implementation targets attached to the six-point framework. The first authoritative acknowledgement of a turn would move `peak_decline` up materially.
9. **Whether the Ervebo Phase 3 protocol clears DRC regulatory and ethics review and enrolment begins.** It would not change incidence inside four weeks (WHO: results "likely take months"), but the start date bears on +4 and beyond, and the "protocol-governed expanded Ervebo use in priority areas" limb of the presidential framework could act faster than a trial.
10. **Uganda:** any confirmed case before **8 September 2026** would break WHO's post-declaration verification window. Watch the Bwera (Kasese) and Arua mobile-lab positives and the Kamango/Busunga and Mutwanga/Mpondwe corridors out of Beni/Butembo/Katwa (all last-case-dated 15 August) plus Aru/Vurra (Aru's DRC-side last case advanced to 9 August). Note the Uganda dashboard has not updated since 28 July, so WHO or Africa CDC would report a new case before the repository series does.

## 7. Key uncertainties

- **Whether the mid-August uptick survives publication of the full week.** Six of seven days of the week ending 16 August are in hand, and the sixth (16 Aug, a Sunday, historically the weakest day) is not. The day-of-week correction is estimated on only 4–5 observations per weekday since 13 July. If 16 August comes in below ~60 the week lands near 620 rather than 640 and the WoW falls from 1.11 to ~1.07 — still growth, but with the +1 `plateau` probability rising by roughly 0.04–0.06.
- **Whether the growth is transmission or ascertainment.** Rising positivity, rising alerts, rising contact denominators, rising deaths and geographic expansion all say transmission. Against that: the 11 August record of 118 cases coincided with a jump to 516 samples analysed; the mass antimalarial campaign launched 14 August will change who presents with fever; the Haut-Uélé cumulative was harmonised on 12 August. The June–July plateau in this same series turned out to be a detection artifact (`flexible_summary.json[11]`) and resolved upward — the mirror-image risk now is that a detection *improvement* is being read as transmission. I judge this unlikely because a testing artifact would depress positivity, not raise it.
- **The anchor growth rate itself.** *r* is +0.0281/day on 14 days and +0.0127/day on 21 days — a factor-two spread that maps to Rt 1.50 vs 1.21 and to weekly growth 1.22 vs 1.09. The classification bands are centred on g₀ = 1.10; the "lower current growth 1.06" and "higher current growth 1.16" sensitivity runs move `any_substantial_change` at +1 by ±0.04, so this is a real but bounded source of error.
- **Where the 22 July harmonisation excess belongs** no longer matters for the current read — allocations A, B and C are identical for every window ≤ 21 days and for every weekly figure from 3 August. They differ only on the 28- and 35-day rates (+0.0094 / +0.0080 / −0.0001 per day), which affects only the historical framing.
- **Timing and reality of the 5–17 August scale-up.** US$450m mobilised, US$242m newly announced, a presidential six-point framework, a village-centred strategy, two new treatment centres, ambulances, diocese burial restrictions and a mass antimalarial campaign — against strikes that closed two treatment centres, 12% ring opening, contact identification at 12–18% of expected, and Africa CDC's own 17 August statement giving the framework no measurable implementation targets. Whether the financing converts into transmission reduction inside 2–4 weeks is the single largest determinant of `peak_decline` at +3/+4.
- **The +4 horizon is beyond what this series supports well.** `flexible_summary.json[37]` concludes from a rolling-origin evaluation on this exact series that 21 days, not 28, is the longest routine operational horizon supportable by the mature history; +4 is 29 days from the anchor. The +4 probabilities are therefore deliberately kept interior and closer to one another.
- **Under-ascertainment (2–4×, plus the February–May pre-declaration period WHO acknowledged on 10 August) can change the reported curve's *shape*, not only its level.** Improving ascertainment manufactures apparent re-acceleration; worsening access manufactures an apparent plateau. This forecast is explicitly about the *reported* series.
- **Uganda's hazard is not estimable from 37 zero days.** The 0.05/week figure is an assembled judgement from a Jeffreys base rate, the cleared contact base, the closed and verified 42-day window, PoE volumes from a static May snapshot, the DRC-side border-zone activity dates and the relapse/recurrence literature — not a fitted quantity. Its 21-day-stale dashboard also means a Uganda regime change would appear in WHO or Africa CDC reporting before it appears in the repository series.

---

## 8. Self-check (run by `…_write_csv.py`; output `SELF-CHECK: PASS`)

- `continued_trend + any_substantial_change = 1` at all 16 (country, metric, horizon) cells — enforced by construction (`continued_trend` is derived as `1 − any`).
- `any_substantial_change = plateau + peak_decline + reacceleration` at all 16 cells — enforced by construction.
- All 80 probabilities ∈ [0, 1]; **none equal to 0.00 or 1.00** (asserted in the checker).
- Death `any_substantial_change` ≤ case `any_substantial_change` at every horizon for both countries (DRC 0.34/0.46/0.56/0.65 ≤ 0.48/0.60/0.69/0.74; Uganda 0.03/0.04/0.05/0.06 ≤ 0.05/0.06/0.09/0.11), and death `peak_decline` ≤ case `peak_decline` at every horizon too.
- 40 rows per country, 80 total; header exactly `forecast_date,anchor_date,days_from_anchor,country,metric,event,horizon,horizon_date,probability` (byte-identical to the 2026-08-11 file's header).
- Each regime is read as the net change at the endpoint versus the anchor trajectory; **no monotonicity is forced across horizons** — DRC case `reacceleration` is near-flat at 0.20 → 0.22 while `plateau` rises then flattens at 0.31 → 0.32, and Uganda case `peak_decline` is flat at 0.01 throughout.
- Every outbreak figure traces to a file listed in §1.1, with the series repair documented figure-by-figure in §1.2; every method or parameter taken from the web carries a URL and access date in §1.3.
