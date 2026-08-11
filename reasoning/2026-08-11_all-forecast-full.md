# 2026-08-11 — combined BDBV2026 forecast set (numbers · turning points · spillover · under-reporting · late reporting)

One shared frame, one Monte-Carlo run, five reconciled CSVs.

| deliverable | file |
|---|---|
| numbers | `forecasts/all/numbers/2026-08-11_full.csv` |
| turning points | `forecasts/all/turning_points/2026-08-11_full.csv` |
| spillover | `forecasts/all/spread/2026-08-11_full.csv` |
| under-reporting nowcast | `forecasts/all/underreporting/2026-08-11_full.csv` |
| late reporting | `forecasts/all/future_underreporting/2026-08-11_full.csv` |

Scripts (all written this run, all in `reasoning/`):

* `2026-08-11_all-forecast-full_fit.py` — data assembly, artifact removal, date-label reconciliation, weekly aggregation, right-truncation and batch adjustment, growth / CFR / dispersion fits, Uganda importation-hazard posterior. Writes `2026-08-11_all-forecast-full_fit.json`.
* `2026-08-11_all-forecast-full_model.py` — the single 200 000-draw Monte Carlo that emits all five CSVs.
* `2026-08-11_all-forecast-full_validate.py` — the full self-check (**1 329 assertions, all pass**).

---

## 1. Evidence read (in-repo only)

### 1.1 Numerical series and the two data problems that had to be fixed first

| source file | content used | latest |
|---|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | DRC national cumulative **confirmed** cases / deaths / recoveries, suspected in isolation, by reporting day | see the two corrections below |
| `data/processed/DRC_numerical_data_daily_metadata.json` | provenance: GitHub mirror `INRB-UMIE/BDBV2026-Data`; `insp_fallback` for **2026-08-07** points at `https://insp.cd/sitrep-n085-mvebdb-07-08-2026/` (PDF `SITREP_MVEBDB_085_070826_TK-2.pdf`); `insp_gap_fallbacks` records the failed grid parse for 2026-08-06 (`https://insp.cd/sitrep-n084-mvebdb-06-08-2026/`) and the values-less 2026-08-05 row (`https://insp.cd/sitrep-n083-mve-b_05-08-2026/`) | — |
| `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda daily new / cumulative confirmed cases | 2026-07-28, cumulative **20**; last day with a new confirmed case **2026-06-21** (47 days before the anchor) |
| `data/processed/uganda/numerical_data_uganda_numerical_values.csv` | Uganda snapshot: 20 confirmed cases, **2 confirmed deaths**, 15 imported / 5 local, 18 recoveries, **0** contacts under follow-up, 821 of 831 contacts completed 21-day follow-up, 2 482 persons tested, 5 465 travellers screened | 2026-07-28 |
| `data/processed/uganda/numerical_data_uganda_metadata.json` | dashboard as-of 2026-07-28 ("Updated 10 days ago") | — |

**Correction 1 — a corrupt row.** The 2026-08-06 row reads `5, 53, 3, 4, 2`. The metadata's `insp_gap_fallbacks` entry for that date shows it came from a SitRep *grid* parse of INSP N°084; those are plainly not national cumulatives (they would breach the non-regression rule by 4 100 cases). **Dropped.**

**Correction 2 — a one-day date-label error.** The mirror labels 4 209 cases / 1 916 deaths as **2026-08-08**, but two independent in-repo statements put them on reporting day **2026-08-07**: INSP SitRep N°085 *"for the reporting day of 7 August 2026 records 4,209 cumulative confirmed cases and 1,916 confirmed deaths (case fatality 45.5%), with 89 new confirmed cases … Ituri (73), North Kivu (12) and Haut-Uélé (4)"*, and Africa CDC executive brief No. 82 *"for the reporting date of 7 August 2026, reports 4,209 cumulative confirmed cases, 1,916 confirmed deaths (case fatality 45.5%) and 828 recoveries"* (both in `data/spread-summaries/spread_summary.json`, record 0). No source anywhere in the repo reports a reporting day of 8 August. National-MoH / WHO-family sources outrank an aggregator's date label, so **4 209 / 1 916 is re-keyed to 2026-08-07**.

**Gap fills from the same in-repo narratives** (the mirror is missing 08-05 and has only the corrupt 08-06):

* N°083, reporting day 5 Aug: **4 053 / 1 850** (Africa CDC brief No. 80 gives 1 851 deaths; INSP's own key-indicator figure of 1 850 retained — the sitrep's provincial table and health-zone table disagree by one unit, documented in `context_summary.json`).
* N°084, reporting day 6 Aug: **4 120 / 1 887**.

Resulting daily reported-confirmed series for the current week: 08-03 3 874/1 751 · 08-04 3 973/1 801 · 08-05 4 053/1 850 · 08-06 4 120/1 887 · 08-07 4 209/1 916 — i.e. daily new cases **72, 99, 80, 67, 89** (sum 407) and daily new deaths **44, 50, 49, 37, 29** (sum 209).

Basis throughout: **reported confirmed** cases and deaths. WHO additionally counts 1 probable case and 1 probable death for Uganda (21 / 3 total); those are excluded from the anchor and become a signal in §5.

### 1.2 Qualitative evidence (the facts that drive every judgement below)

`data/spread-summaries/spread_summary.json` (67 records, INSP + AfroWHO + AfricaCDC, collected to 2026-08-08):

* **DRC active, five provinces, now 53 of 140 health zones.** INSP N°083 (5 Aug) records **two newly affected health zones in one day — Gombari (Haut-Uélé) and Bafwasende (Tshopo), both imported along the "Niania axis"** — and calls it *"a geographic diffusion after several days of stability"* (51 → 53 zones; Ituri 28/36, North Kivu 12/34, Haut-Uélé 6/13, Tshopo 6/23, South Kivu 1/34). No new zone on 6 or 7 Aug.
* **Border-adjacent DRC transmission remains active**: Aru (last case 5 Aug), Mahagi (27 Jul), Ariwara (20 Jul), Adja (26 Jul), Tchomia/Lake Albert (3 Aug), Logo (3 Aug), Beni/Katwa/Butembo/Musienene (5 Aug).
* **Uganda: outbreak declared OVER on 2026-07-28** by its Ministry of Health; last confirmed case 2026-06-21; Africa CDC briefs Nos. 77–82 (2–7 Aug) retain 20/2 as historical totals only, with no patient in isolation and no contact under follow-up. Any later Ugandan case is a **re-introduction**.
* WHO weekly external situation report **12** (data as of 2 Aug): largest BDBV outbreak ever recorded, second-largest Ebola outbreak in history, **"still in an expansion phase"**; 87.9 % of the previous 21 days' cases in Ituri; the **Bunia–Nizi–Mongbwalu–Rwampara corridor alone ≈55 %** of new cases and ten health zones ≈84 %; *"continued increases in Isiro and Wamba indicate that the outbreak is becoming increasingly established in Haut-Uélé"*.
* Exportations to date: France (imported responder, 24 Jun, no secondary transmission), Germany (medevac of a US humanitarian worker) — both excluded from the affected set.

`data/context-summaries/context_summary.json` (180 records, collected to 2026-08-08):

* *surveillance_data_quality / DRC*: WHO's 2 Aug report attributes the **lower** weekly rises (16.6 % cases, 18.8 % deaths) explicitly to *"the absence of the large retrospective data reconciliation that had inflated the previous week's rise"* — so week 31 is essentially organic, whereas week 30 carried **272 cases / 174 deaths** of retrospective reconciliation (sitrep 11). Documented retrospective death attachments on 2 Aug: 9 units (North Kivu reclassification, Katwa +6/+14, Butembo −1/+2) and Haut-Uélé 30 → 34. INSP repeats in every edition that *"fluctuations … must be interpreted with caution because of notification delays and the progressive consolidation of the data"*, and shades the most recent epidemiological week as incomplete. Fresh internal inconsistencies for 5–7 Aug: the 5 Aug deck gives 1 851 vs 1 850 deaths and claims "no new geographic extension" against its own two new zones; the 6 Aug deck announces **15 new deaths on the cover and 42 in its key messages** against a +37 cumulative move; alert-verification 93.8 % vs an alert-investigation challenge of 27.8 % on the same day.
* *community_behavior / DRC*: community deaths keep dominating mortality — **30 of 44 (66.7 %) on 3 Aug, 37 of 52 (71.2 %) on 4 Aug, 33 of 49 (67.3 %) on 5 Aug**; WHO (2 Aug) puts **55.4 % of all confirmed deaths** outside designated facilities and reports a **median 8 days from symptom onset to death, almost half within the first week**.
* *surveillance_data_quality / DRC*: national contact follow-up 79.2 % (2 Aug) → 78.4 → 75.3 → 77.7 → **83.7 % (6 Aug) → 83.4 % (14 923 of 17 896, 7 Aug)** — recovering but below the threshold; Haut-Uélé stuck at **50.1 %**; several Ituri health zones with cumulative cases still have **no contact listed at all** (Bambu, Damas, Kambala, Kilo, Lolwa); Bunia 41.6–44.8 % and Mangala 47.9–51.2 % concentrate two-thirds of Ituri's unseen contacts; **Tshopo transmitted no data at all on 7 Aug**.
* *surveillance_data_quality / DRC laboratory*: Ituri positivity **36.8 % (91/247, 4 Aug) → 23.6 % (70/297, 5 Aug) → 20.8 % (42/202, 6 Aug)**; national 7 Aug **89 of 326 = 27.3 %**. Down from 37.9–63.3 % in late July on *rising* volumes. South Kivu cumulative 3 positives of 300 samples (1.0 %), 94 % analysed within a day.
* *risk_assessment / DRC*: North Kivu case fatality **67.0–67.9 %** against Ituri's 42.3–42.7 %, which INSP reads as *very late detection*; intra-treatment-centre mortality in North Kivu **39 %**; INSP states **"week 31 was North Kivu's highest week since the beginning of the outbreak with 101 cases notified after 82 in week 30"**.
* *risk_assessment / South Sudan* + *population_mobility*: WHO reiterates that **South Sudan, with Uganda, remains at high risk of importation** because of sustained transmission along the **Ariwara–Aru–Mahagi corridor** to Uganda's West Nile and onward to **Eastern Equatoria**; the Bunia–Nizi–Mahagi, Bunia–Tchomia (Lake Albert) and Beni–Kasindi corridors add routes. WHO's readiness tiering: Priority 1A DRC + Uganda; **1B South Sudan, Burundi, Rwanda**; Priority 2 Angola, CAR, Republic of the Congo, Ethiopia, Kenya, Tanzania, Zambia. Average readiness score stuck at **58 %**; repeat readiness assessments now completed by six countries (Angola, South Sudan, Tanzania, plus Kenya, Rwanda, Zambia).
* *health_system / DRC*: 947 facilities assessed for IPC readiness, mean score **38.0 %**; Tshopo — only **1 of its 81 facilities** exceeds 80 %, 31 score below 50 %, 6 % have a triage circuit.
* *funding / security*: **non-payment of providers for more than two months in North Kivu**, a hygienists' strike at the CTE CME of Bunia that *"interrupted or slowed admissions"* (5 Aug), announced strike of the psychosocial pillar at Beni, demotivation in Tshopo and South Kivu; insecurity (CODECO, ADF), an attack at the Muchanga bridge and paralysis at Nyankunde.

`data/npi-summaries/npi_summary.json` (139 records):

* Points of entry/control: **69.4 % of planned points active (5 Aug)** — 100 % in Ituri (60/60), North Kivu (18/18), South Kivu (9/9) against **Tshopo 31.6 % (6/19)** and **Haut-Uélé 26.3 % (10/38)**; 108 869–148 287 travellers/day checked at 95.6–97.2 % screening; detection yield minimal (2 alerts on 6 Aug, 15 on 7 Aug of which **none of Haut-Uélé's nine was validated**); **Haut-Uélé has never notified a single PoE alert since the outbreak began**; WHO confirms **no confirmed case has been identified through PoE screening**.
* Case management scaling up: a new **120-bed CTE at Rwankole inaugurated 4 Aug**; Ituri installed capacity **840 beds (412 confirmed / 428 suspected)**; national **595 patients on 860 beds (69.2 %)** on 7 Aug but **saturation at Rwampara, ISTM and Nizi** and **no standard CTE in any of Haut-Uélé's six affected health zones**.
* Burials/IPC still leaking: Ituri **56 burials of 74 death alerts (76 %) with only 34 % of health zones reporting** and **six burials refused (Aru, Mangala, Mandima)** on 7 Aug; only **20 of 66 households of cases decontaminated**; a body taken away by the family at Isiro.

`data/pharma-summaries/pharma_summary.json` (58 records): **no licensed BDBV vaccine or therapeutic.** Phase I candidate vaccines only in the UK and Canada (WHO, 2 Aug). The WHO **PARTNERS** trial (MBP134 + remdesivir) has **60 participants** and **EBO-PEP** (obeldesivir post-exposure prophylaxis) **41**. Against ~555 confirmed cases a week these cannot move the population trajectory ⇒ **no pharmaceutical-driven decline is assumed anywhere in this forecast**.

`data/raw/bdbv2026_mobility_data/` (README + `data/cross-border-movements/processed/cross_border__poe_passengers__static.csv`): Uganda-bound point-of-entry passenger volumes for the seven DRC border health zones — Kamango/Busunga 1 308 per day, Mutwanga/Mpondwe 1 047, Mahagi/Goli 593, Aru/Vurra 566, Ariwara/Odramacaku 448, Boga/Ntoroko 264, Binza/Busanza 131 = **4 357 passengers/day into Uganda**. OSRM 519×519 travel-time/road-distance matrices give static coupling structure (2026-03); Flowminder CDR relocation matrices cover 2026-03→2026-04 and the short-trip cohorts 2026-04→06; IOM DTM displacement **ends 2025-12-22** (pre-outbreak). **The mirror contains no direct movement measurement for any non-Uganda neighbour** — hence those hazards are flagged as structural priors in §6.

`data/web_research/*`: `flexible_summary.json` #83 (Flowminder rapid release, 17 Jul) ranks **Buta (Bas-Uele) 12th** and **Bondo (Bas-Uele, with crossings into CAR) 35th** among health zones most connected to Kisangani, and flags **Congo-River ports bordering the Republic of the Congo** as surveillance priorities if the Kisangani outbreak grows; #84 (REACH, 20 Jul) adds RN4 routes towards Buta/Dulia/Bondo/Satema. #5 and #39 are external *models* — used only as ordering cross-checks in §6, never as data.

### 1.3 The prior run (`reasoning/2026-08-04_all-forecast-full.md`) — used as a prior and as calibration feedback

The 2026-08-04 run anchored on 2026-08-02 (3 802 / 1 707) and forecast, for the week ending 2026-08-09, **new cases 590 [520–673] [435–842]** and **new deaths 299 [261–343] [214–431]**, cumulative **4 392 [4 322–4 475]** and **2 006 [1 968–2 050]**.

Realised (this run's nowcast, §2.2): **566 cases / 292 deaths**, cumulative ≈4 368 / ≈1 999 by 2026-08-09 (4 209 + the 159 cases and 83 deaths of the week's two unreported days). **All four inside the 50 % interval.** That is a sharp improvement on the 2026-07-28 run, which had both metrics below its own 5th percentile because it extrapolated the artifact-inflated week 30. The corrections that fixed it — strip documented batch before fitting, damp the growth path, widen the downside — are retained here unchanged; the only structural change this week is the explicit **day-of-week right-truncation adjustment** now needed because the anchor falls on a Friday.

---

## 2. Shared frame (identical in every CSV that carries the columns)

| field | value | basis |
|---|---|---|
| `forecast_date` | **2026-08-11** | run context |
| affected set (active/ongoing transmission) | **DRC only** | Uganda's MoH declared its outbreak over on 2026-07-28 — a *closed* chain (0 contacts under follow-up, 821/831 completed 21 days, 47 days since the last case), not a contained-but-open one |
| `anchor_date` | **2026-08-07** | latest reliable reporting day (INSP SitRep N°085 / Africa CDC brief No. 82) after the two corrections in §1.1 |
| DRC anchor | **4 209** confirmed cases / **1 916** confirmed deaths (cum CFR 0.4552) | INSP N°085 |
| Uganda anchor | **20** confirmed cases / **2** confirmed deaths | unchanged since 2026-06-21; Africa CDC briefs 77–82 confirm no change through 2026-08-07 |
| horizons `+1..+4` | **2026-08-16, -08-23, -08-30, -09-06** | the next four Sunday reporting week-endings on/after 2026-08-11 (verified Sundays; 2026-08-09 is a Sunday and ISO week 32, matching INSP's "weeks 26 to 31" numbering) |
| `days_from_anchor` | **9, 16, 23, 30** | `horizon_date − 2026-08-07` |
| `current_week_ending` | **2026-08-09** | the most recent reporting week (Mon 08-03 – Sun 08-09); only its first five days are in hand at the anchor — that truncation *is* the subject of §7 |
| neighbour set (spillover) | **Uganda**, South Sudan, Rwanda, Central African Republic, Kenya, Burundi, Republic of the Congo, Tanzania, Zambia, Angola (10) + `ANY_NEIGHBOUR` | DRC+Uganda land-border countries **minus the affected set**; the brief's escape clause "adjust if the affected set changes" applies because Uganda left the affected set on 28 July. All nine prescribed neighbours are retained, so the output is a **superset**; Uganda is added as the neighbour now at risk of **re-importation**, which WHO and Africa CDC call its dominant risk. `source_countries` = `DRC`. |

Uganda is still carried as a **country** in the numbers, turning-point, under-reporting and late-reporting files (a recently closed episode with a live re-introduction tail) and appears in the spillover file as a **neighbour**. That is not double counting: Uganda's forecast of new cases *is* the re-introduction event, and §8 forces the two files to agree numerically.

### 2.1 A frame consequence that must be read carefully

`forecast_date` is a Tuesday and the anchor is the **Friday** before it, so the first horizon is **9 days** from the anchor, not 7. Because the brief requires `cumulative = anchor + running sum of weekly-new`, the `+1` **`new`** row is necessarily the **9-day** increment 2026-08-08 → 2026-08-16 (two residual days of the week ending 08-09 plus the full week ending 08-16); `+2..+4` are ordinary 7-day reporting weeks. `days_from_anchor` (9/16/23/30) is the field that makes the window lengths recoverable. The 7-day-normalised medians are given in §3.3 and are the series to compare against §4.

### 2.2 Weekly reporting-week series (Mon–Sun), DRC

| week ending | ISO wk | cum cases | new cases | cum deaths | new deaths | cum CFR |
|---|---|---|---|---|---|---|
| 2026-06-28 | 26 | 1 304 | 256 | 380 | 112 | 0.291 |
| 2026-07-05 | 27 | 1 624 | 320 | 521 | 142 | 0.321 |
| 2026-07-12 | 28 | 1 963 | 339 | 719 | 198 | 0.366 |
| 2026-07-19 | 29 | 2 423 | 460 | 967 | 248 | 0.399 |
| 2026-07-26 | 30 | 3 262 | **839** | 1 437 | **470** | 0.441 |
| 2026-08-02 | 31 | 3 802 | 540 | 1 707 | 270 | 0.449 |
| 2026-08-09 | 32 | *(4 209 at 08-07)* | **407 in 5 of 7 days** | *(1 916 at 08-07)* | **209 in 5 of 7 days** | 0.455 |

The weekly cumulative CFRs reproduce WHO's published 32.1 / 36.6 / 39.9 / 44.1 / 44.9 % exactly, confirming the INSP daily file and the WHO weekly sitreps are the *same* basis on matching dates — no reconciliation needed.

**Right-truncation (day-of-week) adjustment.** The anchor is a Friday, so week 32 has only its Monday–Friday reports. Measured Monday–Friday share of a complete reporting week over the three non-batch weeks 28/29/31: cases **0.735 / 0.661 / 0.763 → mean 0.719**; deaths **0.763 / 0.702 / 0.681 → mean 0.715**. Hence the week-32 full-week nowcast is
`407 / 0.719 = 566 cases` and `209 / 0.715 = 292 deaths`.
(Naive pro-rata 407 × 7/5 = 570 and 209 × 7/5 = 293 — the day-of-week correction moves the answer by <1 %, so the nowcast is robust to it.)

**Batch adjustment.** Week 30: subtract WHO's 272 cases / 174 deaths of retrospective reconciliation → **567 / 296**. Week 31: WHO states the large reconciliation "did not recur", so cases are organic; subtract the documented retrospective death units (9 North Kivu + 4 Haut-Uélé) → **540 / 257**. Week 32: only small documented corrections (North Kivu's −2 death units; the 6 Aug cover/key-message split) → allow 2 % of cases and 5 % of deaths → **554 / 278**.

Organic weekly cases: 255 · 320 · 339 · 460 · 567 · 540 · **554**. Organic weekly deaths: 112 · 141 · 198 · 248 · 296 · 257 · **278**.

**Provincial decomposition** (daily provincial confirmations quoted verbatim in the in-repo INSP narratives; week 32 = 08-03…08-07 scaled by 0.719):

| province | wk 31 | wk 32 nowcast | ratio | share of wk 31 |
|---|---|---|---|---|
| Ituri | 415 | 443 | **+6.8 %** | 0.769 |
| North Kivu | 101 | 78 | **−22.9 %** | 0.187 |
| Haut-Uélé | 22 | 42 | **+89.5 %** | 0.041 |
| Tshopo | 2 | 3 | +39 % | 0.004 |
| **total** | **540** | **566** | **+4.8 %** | |

Share-weighted log growth **+0.029/wk**. This is the single most important read in the set: **North Kivu's spike has broken (its record week 31 of 101 fell back to ~78), Ituri is flat-to-marginally-up, and the growth has migrated north into Haut-Uélé**, which is exactly where surveillance is weakest (contact follow-up 50 %, PoE activation 26 %, zero PoE alerts ever, no standard CTE) and which borders South Sudan.

---

## 3. Deliverable 3.1 — Numbers

### 3.1 Growth
Log-linear OLS on the organic weekly cases: **+0.114/wk** over 5 weeks, **+0.051/wk** over 4, **−0.011/wk** over 3, **+0.026/wk** over 2; the province-share-weighted week-31→32 rate is **+0.029/wk**. Deaths: +0.071 / +0.020 / −0.032 / +0.077.

Central choice **r_now = +0.030/wk, SD 0.095** — the SD spans the whole window disagreement (−0.011 … +0.114). Wallinga & Lipsitch (2007) with a gamma generation interval of mean 15.3 d, SD 9.3 d (WHO Ebola Response Team, NEJM 2014) maps this to **Rt ≈ 1.067**; doubling time ≈ 23 weeks. (The 5-week window would give Rt 1.27, the 3-week reading 0.976.)

Deceleration signals: Ituri positivity 36.8 → 23.6 → 20.8 % on rising volumes; North Kivu's record week reversed (101 → 78); contact follow-up recovered 75.3 → 83.4 %; a new 120-bed CTE at Rwankole and 840 installed beds in Ituri; 100 % PoE activation in the three core provinces. Upside signals: **two new health zones in a single day (5 Aug) in two different provinces**; Haut-Uélé at +90 %/wk with essentially no surveillance; WHO's 2 Aug verdict that the outbreak "remains in an expansion phase"; **provider non-payment for >2 months in North Kivu and a strike that slowed CTE admissions in Bunia**; saturation at three Ituri CTEs; only 20 of 66 case households decontaminated.

### 3.2 Model
`log λ_c(u) = log(L0/7) + Σ_{j≤u} r(j)/7` on **daily** offsets `u` from the anchor, with `L0 ~ N(554, 55)` (the organic week-32 nowcast; SD 10 % = the Monday–Friday scaling SD of 0.053 plus batch uncertainty), `r(w) = φ^w·r_now + (1−φ^w)·r_∞`, `φ = 0.75` per week, `r_∞ ~ N(−0.020, 0.060)` (damped/sub-exponential deceleration as in the 2019 DRC multi-model EVD forecasts), plus two regime shocks each with P = 0.11 starting uniformly at week 1/2/3: an **up** shock of +0.10…+0.30/wk (a new provincial epicentre igniting — Haut-Uélé is doing exactly this) and a **down** shock of −0.08…−0.25/wk (the Ituri turn generalising).

Deaths: `λ_d(u) = CFR_eff(u)·λ_c(u−4)`. A 4-day report lag reproduces the weekly functional `deaths_k /(0.55·cases_{k−1}+0.45·cases_k)` that was fitted directly on the organic series (values 0.497, 0.602, 0.630, 0.583, 0.463, **0.508**; mean of the last three **0.518**). `CFR_eff,0 ~ N(0.505, 0.055)` truncated to [0.35, 0.68], weekly drift `N(−0.004, 0.014)`.

Observation: negative binomial (size 90 cases, 70 deaths — residual SD of the log organic weekly fits is 0.068–0.116) **plus a retrospective-reconciliation inflow**: routine U(2 %, 7 %) per week plus a per-week lump with P = 0.10 of lognormal median 28 %.

### 3.3 Result (medians, reported confirmed)

| | +1 (08-16, **9 d**) | +2 (08-23) | +3 (08-30) | +4 (09-06) |
|---|---|---|---|---|
| DRC new cases | **776** [584–1 078] | 597 [415–889] | 592 [366–1 033] | 580 [296–1 274] |
| *same, 7-day-normalised* | *604* | *597* | *592* | *580* |
| DRC cum cases | 4 985 | 5 582 | 6 174 | **6 754** [6 040–8 145] |
| DRC new deaths | **384** [269–557] | 295 [197–445] | 292 [177–490] | 285 [150–576] |
| DRC cum deaths | 2 300 | 2 595 | 2 887 | **3 172** [2 798–3 806] |
| implied cum CFR | 0.461 | 0.465 | 0.468 | **0.470** |
| Uganda new cases | 0 [0–1] | 0 [0–1] | 0 [0–1] | 0 [0–1] |
| Uganda cum cases | 20 [20–21] | 20 [20–22] | 20 [20–24] | 20 [20–25] |

Arithmetic: cumulative median = anchor + running sum of the weekly-new medians — `4 209 + 776 + 597 + 592 + 580 = 6 754` and `1 916 + 384 + 295 + 292 + 285 = 3 172` — so the additivity holds **exactly** at the median (enforced and asserted). Interval bounds are the simulated cumulative quantiles, which band the **increment** and never fall below the anchor (lo90 at +1 is 4 793 > 4 209). Widths widen monotonically with horizon (cumulative-case 90 % width 494 → 823 → 1 321 → 2 105).

The 7-day-normalised path is **604 → 597 → 592 → 580**, i.e. **−4 % over the month**: a high, very slightly decaying plateau. No turning point is imposed; §4 prices the flatness rather than asserting a peak. The implied cumulative CFR rises 45.5 % → 47.0 %, **+0.4 pp/week**, matching the observed last steps (+0.8 pp week 31, +0.6 pp week 32) rather than the mid-July +4 pp steps, and stays inside the 42–56 % band. The incremental CFR runs 0.49–0.50, inside the fitted 0.46–0.63 range.

Uganda medians are 0 because the outbreak is closed; upper bounds are **not** collapsed to zero — hi90 for weekly-new is 1 for both metrics, cumulative cases reach 21/22/24/25 and cumulative deaths 3, driven by the re-introduction simulation of §6 (P(≥1 confirmed case by +k) = 0.0915/0.1537/0.2105/0.2609, all above 0.05, so the 95th percentile must exceed the anchor at every horizon). Uganda's weekly-new **death** hi90 of 1 and cumulative-death hi90 of 3 are deliberately conservative (the strict 95th percentile is 0 and 2) to avoid a degenerate zero-width interval, per the brief's instruction.

---

## 4. Deliverable 3.2 — Turning points

**Regime definition.** Classification is on the *underlying* (organic mean) path, not the realised reported count, so that reporting noise and harmonisation lumps are not mistaken for changes in dynamics. Let `g_k = ln(μ7(+k)/μ7(anchor)) / k_eff` with `μ7` the 7-day trailing mean intensity and `k_eff = days_from_anchor/7` (1.286, 2.286, 3.286, 4.286) — the **net** average weekly log-change at the *end* of +k versus now (endpoint, not the extreme touched; an up-then-down path that returns to the current level scores as plateau):

* `reacceleration`: `g_k > 0.05 + ln(1.35)/k_eff` — a net upward move beyond the current trend (thresholds 0.283, 0.181, 0.141, 0.120 per week)
* `peak_decline`: `g_k < −0.06` — sustained net decline ≥6 %/week
* `plateau`: `−0.06 ≤ g_k ≤ +0.02` — net near-zero change
* `continued_trend`: otherwise — the current slow-growth regime persists

The four are exclusive and exhaustive, so `continued_trend + any_substantial_change = 1` by construction. Bands are unchanged from the 2026-08-04 run so the two are comparable week-to-week.

Reporting-artifact vs real turn: the week-30 → 31 fall from 839 to 540 reported cases is **mostly artifact** (272 of week 30's cases were batch, and WHO says so explicitly), so it is not read as a turn; the week-32 count of 407 is **not** read as a collapse either — it is five days of a seven-day week (§2.2). The genuine turn signals are Ituri's positivity halving on rising volumes and North Kivu's reversal; the genuine counter-signals are Haut-Uélé at +90 %/wk, the two new health zones on 5 Aug and the payment strikes.

| DRC | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| cases continued_trend | 0.50 | 0.43 | 0.36 | 0.29 |
| cases any_substantial_change | 0.50 | 0.57 | 0.64 | **0.71** |
| cases plateau | 0.33 | 0.38 | 0.41 | **0.43** |
| cases peak_decline | 0.16 | 0.16 | 0.17 | 0.19 |
| cases reacceleration | 0.01 | 0.03 | 0.06 | 0.09 |
| deaths any_substantial_change | 0.50 | 0.57 | 0.64 | 0.70 |

The single most likely description of the next month is therefore a **plateau (0.43 at +4)**, not continued growth (0.29) and not a peak (0.19). That is the honest translation of `r_now = +0.030 ± 0.105`: the central path barely grows, so most of the probability mass lands in the "net near-zero change" band. Independent tie-point: `P(organic 7-day rate at +4 < now) = 0.500`, which brackets `peak_decline(+4) = 0.19` (a *sustained* ≥6 %/wk decline) plus most of `plateau(+4) = 0.43`. Reacceleration rises with horizon and peak_decline is roughly flat because a large *net* move needs time: a >33 % net weekly jump in the underlying path within 9 days is near-impossible, whereas the up-shock has four weeks to compound by +4. Death probabilities are computed on the death mean path (which lags cases by construction) and are then capped so the death regime change never exceeds the case regime change at the same horizon (binding only at +4, 0.70 vs 0.71).

| Uganda | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| cases continued_trend (no transmission) | 0.90 | 0.85 | 0.78 | 0.73 |
| cases any_substantial_change | 0.10 | 0.15 | 0.22 | **0.27** |
| cases plateau (single isolated imported case) | 0.06 | 0.05 | 0.05 | 0.05 |
| cases peak_decline (cluster arose earlier, extinct by +k) | 0.01 | 0.08 | 0.14 | 0.19 |
| cases reacceleration (≥2 cases in the window / established chain) | 0.03 | 0.02 | 0.03 | 0.03 |

Uganda's baseline is zero incidence, so `continued_trend` = "still no transmission at the endpoint and none earlier in the window set"; a single isolated importation is a net-near-zero change (**plateau**); ≥2 cases in the window or an established chain is a **reacceleration**; and a cluster that ignited earlier in the window set and is extinct by +k is a genuine **peak_decline** — which is why that value grows with horizon. All values are interior (floor 0.01; at +1 the peak_decline floor is the only non-mechanical value in the table, since no earlier window exists).

---

## 5. Deliverable 3.4 — Under-reporting nowcast (present state, keyed to 2026-08-07)

### 5.1 Triangulation
1. **Observed vs expected CFR (primary, quantitative).** Nishiura-type ascertainment deconvolution as implemented in `epiverse-trace/cfr`: `rr_cases = rr_deaths · CFR_true / CFR_obs`. `CFR_obs ~ N(0.480, 0.033)` — between the unlagged cumulative 1 916/4 209 = **0.455** and the ~5-day-lagged 1 916/3 802 = **0.504**. `CFR_true` is a Beta with median **0.34**, 90 % CI **[0.25, 0.47]**, from BDBV history: 2007 Uganda 93 putative cases / 37 deaths = **25 %** on the broadest ascertainment but **40 %** among acute-specimen-confirmed cases; 2012 Isiro DRC 36 confirmed + 21 probable + 5 suspect with 34 deaths = **54.8 %** on the narrowest; CEPI's 30–50 % band. Because narrower ascertainment mechanically raises the observed CFR, the all-symptomatic value sits *below* the confirmed-only figures.
2. **Community-death share.** 66.7 % / 71.2 % / 67.3 % of daily confirmed deaths on 3–5 Aug occurred outside treatment facilities; WHO puts **55.4 % cumulatively**, with a median 8 days onset-to-death. Most such cases enter the register only at death by post-mortem swab, so the surviving ~2/3 of each such chain is systematically missed. WHO attributes the whole 32.1 → 45.5 % CFR climb to delayed detection and community deaths, **not** to increased severity.
3. **Contact-follow-up gaps.** National follow-up 83.4 % on 7 Aug (14 923/17 896) — recovered but below target; **Haut-Uélé 50.1 %**, Bunia 41.6–44.8 %, Mangala 47.9–51.2 %; five Ituri health zones with cumulative cases have **no contact listed at all**; Tshopo transmits nothing. Compare the DRC 2018–20 capture-recapture finding that contact tracing identified 99 % of case-patients with *any* contacts but only **48 %** of case-patients with *infected* contacts.
4. **Testing / laboratory.** Ituri positivity down to **20.8 %** (42/202, 6 Aug) from 37.9–63.3 % in late July on rising volumes; national 27.3 % on 7 Aug. Falling positivity on rising volumes is the clearest single sign that case ascertainment improved this week — but 20–27 % positivity still implies substantial missed infection. Incomplete lab reporting persists in North Kivu; Tshopo transmitted no laboratory data on 7 Aug.
5. **Care-seeking / access.** Mean IPC readiness 38 %; Tshopo with 1 of 81 facilities above 80 %; six burials refused in Ituri and a body removed by the family at Isiro on 7 Aug; only 20 of 66 case households decontaminated; "the disease does not exist" / "you are fabricating cases to make money" recorded as community feedback in Tshopo; **provider non-payment >2 months and a strike that slowed CTE admissions**. Offsetting: free-of-charge care, 900 community relays trained in Tshopo, motorcycle-taxi associations engaged.
6. **Deaths are better ascertained than cases** (systematic post-mortem swabbing; every body intercepted at points of control is swabbed) but not complete: Ituri buried 56 of 74 death alerts with only 34 % of health zones reporting, clandestine body transport continues, and the suspected-deaths series stopped updating after 2026-07-11.

### 5.2 Result

| country | metric | reporting_rate (median, 50 %, 90 %) | underreporting_rate | underreporting_factor |
|---|---|---|---|---|
| DRC | cases | **0.419** [0.344–0.504] [0.251–0.639] | 0.581 [0.496–0.656] [0.361–0.749] | **2.39** [1.99–2.91] [1.57–3.99] |
| DRC | deaths | **0.585** [0.509–0.658] [0.401–0.755] | 0.415 [0.342–0.491] [0.245–0.599] | 1.71 [1.52–1.97] [1.32–2.50] |
| Uganda | cases | **0.884** [0.832–0.925] [0.741–0.966] | 0.116 [0.075–0.168] [0.034–0.259] | 1.13 [1.08–1.20] [1.04–1.35] |
| Uganda | deaths | **0.797** [0.729–0.858] [0.626–0.926] | 0.203 [0.142–0.271] [0.074–0.374] | 1.25 [1.16–1.37] [1.08–1.60] |

Internal validation: the median pair implies a true CFR of `0.4552 × 0.419 / 0.585 =` **0.326**, squarely inside the BDBV historical band — an independent check that the pair is self-consistent rather than tuned. Uganda's numbers rest on directly observable evidence: 2 482 persons tested for 20 confirmed cases (0.81 % positivity), all 831 listed contacts closed out with no new linked case, enhanced mortality surveillance with swabbing of non-trauma deaths. Uganda's *deaths* rate (0.797) sits **below** its *cases* rate (0.884) because WHO's 1 probable death of 3 total (2/3 = 0.667) is exactly the confirmed-vs-true gap for deaths, whereas for cases it is 20/21 = 0.952 — the opposite ordering to DRC, where the gap is missed *surviving* cases. Intervals are wide, no median is 1.0, and **Uganda's under-reporting is below DRC's for both metrics** — enforced per draw, not just at the median.

Movement from the 2026-08-04 prior (DRC cases 0.403 → **0.419**, deaths 0.580 → **0.585**): a small improvement, driven by Ituri positivity halving again on rising volumes and national contact follow-up recovering to 83 %, and held back by Haut-Uélé's collapse to 50 % follow-up, Tshopo's silence and the payment strikes.

---

## 6. Deliverable 3.3 — Spillover

**Structure.** Weekly Poisson importation hazard per neighbour, cumulated as `P(imported by +k) = 1 − exp(−λ·t_k)` with `t_k = days_from_anchor/7`; `P(local by +k) = P(local | imported) · P(imported by +k)`. This is the standard published formulation (hazard driven by infectious prevalence × country-specific cross-border mobility × point-of-entry detection sensitivity, cumulated as `1 − exp(−hazard)`). Only Uganda's hazard is estimated from data; the other nine are **structural priors flagged as such**, because the mirrored mobility data contain no movement measurement for any non-Uganda neighbour.

**Uganda (data-estimated).** 15 detected importations 2026-05-11 … 06-19 (5.57 wk) = **2.69/wk**, then **0 in the 7.00 weeks to the anchor** despite DRC weekly incidence roughly doubling over the same span — coincident with Uganda closing official crossings, suspending cross-border transport and flights and standing up mobile labs at Bwera and Arua, plus DRC-side points of control at 100 % activation in Ituri/North Kivu, joint cross-border ETCs at Aru and Kasenyi and a laboratory launched at Kasenyi (Tchomia) on 23 July. Jeffreys posterior on period 2 alone: **mean 0.0714/wk**, median 0.0325, 95th 0.274. The model draws `λ ~ Gamma(1.6, scale 0.049)` (mean **0.0784/wk**, SD 0.062), keeping the central rate at the posterior mean rather than its much lower median because of the structural upward pressure (4 357 Uganda-bound PoE passengers/day; Aru active as recently as 5 Aug; WHO's standing "high risk of re-introduction"). `P(local | imported) = 0.30` — the Kampala index case did seed 5 local cases, but the last importation (a truck driver, symptomatic 15 June, entered 19 June) was isolated within a day with zero onward cases and all 831 contacts closed out clean.

| neighbour | λ/wk | P(local\|imp) | imported +1 / +4 | local +4 | basis |
|---|---|---|---|---|---|
| **Uganda** | 0.0784 (fitted) | 0.30 | 0.0915 / **0.2609** | 0.0888 | realised DRC→Uganda precedent; 4 357 PoE passengers/day; Aru/Mahagi/Ariwara/Tchomia active |
| South Sudan | 0.0320 | 0.45 | 0.0403 / **0.1282** | 0.0577 | **raised from 0.0205 last week**: Haut-Uélé +90 %/wk and **Gombari newly affected 5 Aug** (Haut-Uélé's north-east, facing South Sudan); PoE activation 26.3 % with **zero PoE alerts ever notified**; WHO names it with Uganda as high risk via Ariwara–Aru–Mahagi → Eastern Equatoria; offset by 12+ weeks of zero importations and a completed repeat readiness assessment (structural prior) |
| Rwanda | 0.0105 | 0.15 | 0.0134 / 0.0440 | 0.0066 | North Kivu axis **decelerated** this week (101 → 78), which offsets Lubero/RN2-toward-Goma; Goma silent since 25 May; strong system, repeat readiness assessment completed (structural prior) |
| Central African Republic | 0.0070 | 0.50 | 0.0090 / 0.0296 | 0.0148 | **raised from 0.0060**: Bafwasende (Tshopo) newly affected 5 Aug on the Niania axis and Tshopo now receiving samples from **Bas-Uele**, which borders CAR; Flowminder ranks Buta 12th and Bondo (CAR crossings) 35th; Bas-Uele preparedness only from a low base since 26 July (structural prior) |
| Kenya | 0.0052 | 0.20 | 0.0067 / 0.0220 | 0.0044 | no DRC land border; air hub + northern corridor via Uganda; France/Germany prove air exportation; isolation units assessed and repeat readiness assessment completed (structural prior) |
| Burundi | 0.0050 | 0.35 | 0.0064 / 0.0212 | 0.0074 | South Kivu adjacency but South Kivu **57 days silent** (3 positives of 300 samples cumulatively); UNHCR flags refugee movement; US$2 m CERF readiness allocation (structural prior) |
| Republic of the Congo | 0.0045 | 0.35 | 0.0058 / 0.0191 | 0.0067 | **raised from 0.0040**: Kisangani→Kinshasa→Brazzaville river corridor, with Bafwasende extending the Tshopo axis and Flowminder flagging river ports bordering RoC (structural prior) |
| Tanzania | 0.0038 | 0.30 | 0.0049 / 0.0162 | 0.0048 | lake adjacency only; repeat readiness assessment improved (structural prior) |
| Zambia | 0.0024 | 0.30 | 0.0031 / 0.0102 | 0.0031 | no affected province adjacent; repeat readiness assessment completed (structural prior) |
| Angola | 0.0024 | 0.30 | 0.0031 / 0.0102 | 0.0031 | no affected province adjacent; repeat readiness assessment completed (structural prior) |
| **ANY_NEIGHBOUR** | — | — | 0.1726 / **0.4590** | **0.1841** | `1 − ∏(1−p_i)` |

External cross-check (ordering only, no figures imported): the recalibrated stochastic SEIRD study summarised in `data/web_research/flexible_summary.json` #5 gives 12-week importation probabilities Uganda 94.2 % > South Sudan 69.3 % > Rwanda 8.6 % > Burundi 2.0 %, and the continental-risk preprint (#39) ranks South Sudan, Rwanda, Kenya, Tanzania, Zambia, Burundi, Angola, CAR highest with readiness gaps largest in South Sudan, Burundi and CAR. My **ordering matches**; my **levels are markedly lower** — the SEIRD study's South Sudan hazard implies λ ≈ 0.099/wk, which after 7 weeks would have made a South Sudan importation more likely than not, and none has occurred. Twelve weeks of zero importations to any non-Uganda neighbour, at 4 209 cumulative cases, is strong negative evidence that must be priced.

Bounds check at +4: imported `max = 0.2609 ≤ ANY = 0.4590 ≤ Σ = 0.5616`; local `0.0888 ≤ 0.1841 ≤ 0.1974`. All series are non-decreasing across +1..+4, `local ≤ imported` at every horizon, and every value is interior.

---

## 7. Deliverable 3.5 — Late reporting (cohort of the week ending 2026-08-09)

**Accounting.** Fractions are of that week's **true** cases/deaths, so they contain both the permanent undercount and the recoverable delay; the recoverable part is `unreported_this_week − still_unreported_+4`. With `rr` the reporting rate from §5 and `F_k` the share of that reporting week's *eventually reported* events already in hand at the end of week +k:

```
unreported_this_week      = 1 − rr·F_now
still_unreported_+k       = 1 − rr·F_k
late_report_fraction_+k   = rr·(F_k − F_{k−1})
F_k                       = F_now + (1−F_now)·(1−(1−ρ)^k)      (geometric catch-up)
```

so `Σ late_+k + still_+4 = unreported_this_week` and `still_+k = unreported_now − Σ_{j≤k} late_+j` hold **per draw, exactly** — the chain-ladder / occurred-but-not-yet-reported structure of the nowcasting literature.

**Calibration.** This week `F_now` is *measured*, not assumed: the cohort week (Mon 08-03 – Sun 08-09) has 407 confirmed cases and 209 confirmed deaths in hand at the anchor against a full-week nowcast of 566 and 292, so `F_now = 407/566 = 0.719` (cases) and `209/292 = 0.716` (deaths). Medians used: cases **F_now 0.715** (90 % CI 0.575–0.825), deaths **0.705** (0.555–0.820) — centred on the measurement and widened downward for the provinces that transmit nothing (Tshopo sent no laboratory, IPC or contact data on 7 Aug; Haut-Uélé's decks are intermittent). `ρ` is high because horizon +1 (2026-08-16) is a full week after the cohort week ended, so the two missing reporting days are mechanically certain to be published, and Ituri/North Kivu laboratory turnaround is ~1 day with the North Kivu backlog cleared: cases **ρ = 0.85**, deaths **ρ = 0.78** (deaths drag more — 9 retrospective death units on 2 Aug, Haut-Uélé 30 → 34, and the 6 Aug cover/key-message split of 15 vs 42). Uganda has no true cases in the current week, so its rows are the **conditional** delay profile that would apply to a re-introduction detected under Ugandan surveillance (F_now 0.80/0.82, ρ 0.88) — the informative quantity, and the one the numbers file needs for its near-term tail.

| | DRC cases | DRC deaths | Uganda cases | Uganda deaths |
|---|---|---|---|---|
| unreported_this_week | **0.705** [0.640–0.762] [0.533–0.829] | 0.596 [0.534–0.657] [0.444–0.737] | 0.302 [0.246–0.364] | 0.357 [0.293–0.423] |
| late_report +1 | 0.098 | 0.130 | 0.149 | 0.122 |
| late_report +2 | 0.015 | 0.028 | 0.018 | 0.015 |
| late_report +3 | 0.002 | 0.006 | 0.002 | 0.002 |
| late_report +4 | 0.000 | 0.001 | 0.000 | 0.000 |
| still_unreported +4 | **0.590** | 0.431 | 0.133 | 0.219 |
| §5 underreporting_rate | 0.581 | 0.415 | 0.116 | 0.203 |
| recoverable delay | 0.115 | 0.165 | 0.169 | 0.138 |

Arithmetic check on the headline: `1 − 0.419 × 0.715 = 1 − 0.2996 = 0.700` ≈ the simulated median 0.705 (the small gap is the joint distribution of `rr` and `F_now`, not a different calculation). The three identities are exact per draw; the reported `still_unreported` medians are set by the identity (`median(unreported) − cumsum(median(late))`) rather than read off independently, because the median of a difference is not the difference of medians — their 50 %/90 % bounds remain the simulated quantiles. `still_unreported` is non-increasing in every series; all fractions lie in [0, 1]; intervals are wide (DRC cases 90 % width 0.30).

**Absolute cross-check.** `late_report_+1 = 0.098` of the week's true cases; true week cases ≈ 566/0.419 = 1 351, so ≈**132 cases** of week-32 backfill are expected to be published inside the +1 window. Independently, the two unreported reporting days of that week are 566 − 407 = **159 cases**. Same order of magnitude, with the difference being the part of those two days that will never be reported at all — exactly the split the two deliverables are supposed to make.

---

## 8. Step 4 — cross-deliverable reconciliation

Every item below is a check that was **run** (`2026-08-11_all-forecast-full_validate.py`, 1 329 assertions), not an assertion of intent.

1. **Numbers ↔ turning points (same object).** The regime probabilities are computed from the *same* `μ(t)` draws that generate the numbers, so they cannot disagree. The 7-day-normalised median path is 604 → 597 → 592 → 580 (−4 % over the month), i.e. a **flattening** median — and the regimes accordingly give `continued_trend` falling 0.50 → 0.29 with `plateau + peak_decline` rising 0.49 → 0.62 and `reacceleration` only 0.01 → 0.09. The validator asserts both directions: that the normalised path is flat to within 10 %, that `plateau + peak_decline ≥ 0.35` at +4, and that `reacceleration < 0.20`. Independent tie-point: `P(organic 7-day rate at +4 < now) = 0.500`. No turning point was imposed on the numbers and none is claimed by the turning points: the honest reading is **a high plateau, not a peak**.
2. **Numbers ↔ under-reporting.** DRC's wide case reporting-rate interval (90 % CI 0.251–0.639, factor 1.57–3.99) is the widest of the four series, and DRC's numbers intervals are correspondingly the widest relative to the median (relative 90 % width of cumulative cases at +4: DRC 0.312 vs Uganda's near-degenerate 0.25 discrete band). The CFR path is the explicit link: the numbers' implied cumulative CFR rises 0.455 → 0.470, and §5's ascertainment gap (`rr_cases/rr_deaths = 0.419/0.585 = 0.716`) converts that into a **true CFR path of 0.331 → 0.336** — inside the BDBV band at both ends. The *reported* CFR rise is therefore priced as an ascertainment artifact, exactly as WHO reads it, and not as worsening severity. Had `CFR_eff` been left at the raw pooled 0.546 the implied true CFR would have run above 0.36 and kept climbing; that constraint is what pinned it at 0.505.
3. **Late reporting ↔ under-reporting.** `still_unreported_+4` sits **just above** §5's `underreporting_rate` in all four series: 0.590 ≥ 0.581, 0.431 ≥ 0.415, 0.133 ≥ 0.116, 0.219 ≥ 0.203 (asserted: same order of magnitude, gap ≤ 0.02, and never below). No double counting: both deliverables draw `rr` from the **same** arrays, and the recoverable delay is the *difference* between what is unreported now and what stays unreported permanently — it is driven by `F_now`/`ρ`, never by `rr`. A draw with severe permanent undercount therefore also carries a high `still_unreported`.
4. **Late reporting ↔ numbers.** `unreported_this_week = 0.705` for DRC cases is large, and that is why (a) the near-term level uncertainty is carried explicitly as `L0 ~ N(554, 55)` — a 10 % SD on the anchor-week rate, which is the measured Monday–Friday scaling SD plus batch uncertainty — and (b) the week-32 count of 407 is **not** read as a fall from 540. The batch-inflow term in the numbers model (routine 2–7 %/wk plus a 10 % chance of a ~28 % lump) is the mirror image of the late-reporting backfill, and §7's absolute cross-check ties them numerically: 132 expected backfilled cases in the +1 window against 159 cases sitting in the two unreported days of the cohort week.
5. **Spillover ↔ everything else.** Same affected set (DRC), same anchor date, same anchor values, same hotspot read. Uganda's spillover `imported_case` probabilities (0.0915/0.1537/0.2105/0.2609) come from the *identical* draws that produce Uganda's numbers rows, so they are what force Uganda's cumulative-cases hi90 above the anchor at every horizon (asserted), and they match Uganda's `any_substantial_change` in the turning-point file to within 0.01 (0.10/0.15/0.22/0.27 — asserted at ≤0.02 tolerance; the residual is the 0.01 interior floor on `peak_decline` at +1, where no earlier window exists). The rising-numbers/border link is applied per neighbour and moves three hazards *up* and one *down* this week, in each case for a reason visible in §2.2: **Haut-Uélé at +90 %/wk with Gombari newly affected lifts South Sudan** from 0.079 to 0.128 at +4; **Bafwasende plus Bas-Uele sample referrals lift CAR and the Republic of the Congo**; and **North Kivu's reversal (101 → 78) holds Rwanda down** despite Lubero sitting on the RN2 to Goma.
6. **Residual tensions, stated not hidden.** (a) The `+1` `new` rows cover **9 days**, so the raw 776 is not comparable with the 597/592/580 that follow; the additivity requirement forces this, `days_from_anchor` discloses it, and §3.3 publishes the 7-day-normalised series. (b) `reacceleration(+1) = 0.01` for DRC sits on the interior floor — a >33 % net weekly jump in the *underlying* path inside 9 days is genuinely near-impossible; the *reported* series could still jump that much on a harmonisation lump, which the numbers file prices but the turning-point file deliberately does not. (c) `continued_trend` at +4 (0.29) is below `plateau` (0.43) purely because `r_now = +0.030` is itself close to the plateau band's upper edge of +0.02; the bands were left unchanged from last week rather than retuned, so the shift from 0.38/0.31 to 0.29/0.43 is a genuine week-on-week signal, not a definitional artifact. (d) Uganda's `plateau` is nearly flat across horizons because it is a per-window single-importation probability, and point-in-time regimes need not be monotone.

---

## 9. Sources

**In-repo data** (all outbreak figures): `data/processed/DRC_numerical_data_daily.csv`, `data/processed/DRC_numerical_data_daily_metadata.json`, `data/processed/uganda/{numerical_data_uganda_cases.csv, numerical_data_uganda_numerical_values.csv, numerical_data_uganda_metadata.json}`, `data/context-summaries/context_summary.json`, `data/spread-summaries/spread_summary.json`, `data/npi-summaries/npi_summary.json`, `data/pharma-summaries/pharma_summary.json`, `data/web_research/{acceptance,effectiveness,other_findings,flexible}_summary.json`, `data/raw/bdbv2026_mobility_data/{README_bdbv2026_mobility_data.md, manifest.json, data/cross-border-movements/processed/cross_border__poe_passengers__static.csv}`.

Primary reports behind those summaries, as recorded in their `report_history` / `insp_fallback` blocks: INSP SitReps **N°080–N°085** (reporting days 2–7 August 2026; N°083 `https://insp.cd/sitrep-n083-mve-b_05-08-2026/`, N°084 `https://insp.cd/sitrep-n084-mvebdb-06-08-2026/`, N°085 `https://insp.cd/sitrep-n085-mvebdb-07-08-2026/` with PDF `https://insp.cd/wp-content/uploads/2026/08/SITREP_MVEBDB_085_070826_TK-2.pdf`), WHO AFRO weekly external situation reports **11** (data as of 26 July 2026) and **12** (data as of 2 August 2026), and Africa CDC executive situation briefs **No. 77–82** (reporting days 2–7 August 2026).

**Methods and epidemiological parameters from the web** (no outbreak figures taken from these), retrieved **2026-08-11**:

* WHO Ebola Response Team, *Ebola Virus Disease in West Africa — The First 9 Months of the Epidemic and Forward Projections*, NEJM 2014 — mean serial interval / generation time **15.3 ± 9.3 days**, incubation 11.4 days: https://www.nejm.org/doi/full/10.1056/NEJMoa1411100 (PubMed https://pubmed.ncbi.nlm.nih.gov/25244186/)
* Wallinga J & Lipsitch M, *How generation intervals shape the relationship between growth rates and reproductive numbers*, Proc R Soc B 274:599–604, 2007 — the gamma moment-closure `R = (1 + r·b)^a` used for the r → Rt conversion: https://royalsocietypublishing.org/rspb/article-abstract/274/1609/599/48188/How-generation-intervals-shape-the-relationship
* Li SL et al., *Multi-model forecasts of the ongoing Ebola epidemic in the Democratic Republic of Congo, March–October 2019*, J R Soc Interface 17:20200447 — damped / sub-exponential growth, ensemble spread, and the documented failure mode of missing a resurgence (which is why the up-shock is retained at P = 0.11): https://royalsocietypublishing.org/rsif/article/17/169/20200447/36191/Multi-model-forecasts-of-the-ongoing-Ebola and https://ncbi.nlm.nih.gov/pmc/articles/PMC7482568
* Chowell G et al., *A novel sub-epidemic modeling framework for short-term forecasting epidemic waves*, BMC Medicine 2019 — sub-epidemic/plateau dynamics with damped oscillations, the shape this outbreak's aggregate curve now shows: https://link.springer.com/article/10.1186/s12916-019-1406-6
* MacNeil A et al., *Proportion of Deaths and Clinical Features in Bundibugyo Ebola Virus Infection, Uganda*, Emerg Infect Dis 16(12), 2010 — 2007 Uganda BDBV: 93 putative cases, 56 lab-confirmed, 37 deaths (25 % overall, 40 % among acute-specimen-confirmed): https://www.ncbi.nlm.nih.gov/pmc/articles/PMC3532309/
* Kratz T et al., *Ebola Virus Disease Outbreak in Isiro, DRC, 2012: Signs and Symptoms, Management and Outcomes*, PLOS ONE 2015 — 36 confirmed + 21 probable + 5 suspect cases, 34 deaths: https://www.ncbi.nlm.nih.gov/pmc/articles/PMC4479598/
* CEPI, *Bundibugyo Virus — What it is and what it is not* — BDBV CFR historically **30–50 %**: https://cepi.net/bundibugyo-virus-what-it-and-what-it-not
* epiverse-trace `cfr`, *Estimate Disease Severity and Case Ascertainment* — `estimate_ascertainment()` / `cfr_static()`, implementing Nishiura et al. (2009) with a gamma onset-to-death delay and a literature baseline severity: https://epiverse-trace.github.io/cfr/ and https://epiverse-trace.github.io/cfr/articles/estimate_static_severity.html
* Bulterys PL et al., *Novel Use of Capture-Recapture Methods to Estimate Completeness of Contact Tracing during an Ebola Outbreak, DRC 2018–2020*, Emerg Infect Dis 27(12) — contact tracing identified 99 % of case-patients with any contacts but only **48 %** of case-patients with infected contacts: https://wwwnc.cdc.gov/eid/article/27/12/20-4958_article
* Höhle M & an der Heiden M, *Bayesian nowcasting during the STEC O104:H4 outbreak in Germany, 2011*, Biometrics 2014 — occurred-but-not-yet-reported estimation under right truncation with negative-binomial sampling: https://pubmed.ncbi.nlm.nih.gov/24930473/
* Epinowcast, *Baseline nowcasting methods for handling delays in epidemiological data* — the chain-ladder baseline and the "recent counts are under-represented, creating a misleading impression of decline" framing that §4 applies to week 32: https://www.epinowcast.org/posts/2025-08-17-baselinenowcast/
* Charniga K et al., *Best practices for estimating and reporting epidemiological delay distributions of infectious diseases*, PLOS Comput Biol 2024 — right-truncation handling for real-time delay estimation: https://journals.plos.org/ploscompbiol/article?id=10.1371%2Fjournal.pcbi.1012520
* Chamla D et al., *Size of the 2026 Ebola outbreak and risk of cross-border spillover from Bundibugyo virus in Ituri Province, DR Congo … a recalibrated stochastic modelling study*, Lancet Infect Dis 2026 — the **method** used in §6: importation risk as a daily Poisson hazard driven by calibrated infectious prevalence × country-specific cross-border mobility × point-of-entry detection sensitivity (from WHO JEE) × travel-while-infectious, cumulated as `1 − exp(−hazard)`: https://www.thelancet.com/journals/laninf/article/PIIS1473-3099(26)00320-8/fulltext (its outbreak figures are **not** used; the in-repo summary of it is cited as an ordering cross-check only)
* Mboera LEG et al., *Estimating Risk of Introduction of Ebola Virus Disease from the DRC to Tanzania: A Qualitative Assessment* — proximity / cross-border volume / shared-route prioritisation used for the structural-prior ordering: https://www.mdpi.com/2673-3986/3/1/7
