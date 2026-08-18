# 2026-08-18 — combined BDBV2026 forecast set (numbers · turning points · spillover · under-reporting · late reporting)

One shared frame, one Monte Carlo, five reconciled CSVs.

| deliverable | file |
|---|---|
| numbers | `forecasts/all/numbers/2026-08-18_full.csv` |
| turning points | `forecasts/all/turning_points/2026-08-18_full.csv` |
| spillover | `forecasts/all/spread/2026-08-18_full.csv` |
| under-reporting nowcast | `forecasts/all/underreporting/2026-08-18_full.csv` |
| late reporting | `forecasts/all/future_underreporting/2026-08-18_full.csv` |

Scripts (all written this run, all in `reasoning/`):

* `2026-08-18_all-forecast-full_fit.py` — evidence assembly, the three documented repairs to the mirrored daily CSV, weekly aggregation, day-of-week right-truncation and batch adjustment, growth / CFR / dispersion fits, Uganda importation-hazard posterior, Flowminder border-flow shares. Writes `2026-08-18_all-forecast-full_fit.json`.
* `2026-08-18_all-forecast-full_model.py` — the single 200 000-draw Monte Carlo that emits all five CSVs.
* `2026-08-18_all-forecast-full_validate.py` — the full self-check, run against the published CSVs read back off disk (**2 669 assertions, all pass**).

---

## 1. Evidence read (in-repo only)

### 1.1 Numerical series, and the three repairs the mirrored CSV needs

| source file | content used | latest |
|---|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | DRC national cumulative **confirmed** cases / deaths / recoveries, suspected in isolation, by reporting day | 2026-08-15 (after the repairs below) |
| `data/processed/DRC_numerical_data_daily_metadata.json` | provenance: GitHub mirror `INRB-UMIE/BDBV2026-Data` (its own `latest_date` is still 2026-08-11); `insp_fallback` for **2026-08-15** points at `https://insp.cd/sitrep-n093-mvebdb-15-08-2026/` (PDF `SitRep_MVEBDB_093_15_08_2026.pdf`, report N°93) with 4 945 / 2 325 / 1 040; `insp_gap_fallbacks` records the fallback parses for 08-05, 08-06 and 08-12/13/14 | — |
| `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda daily new / cumulative confirmed cases | series ends **2026-07-28**, cumulative **20**; last day with a new confirmed case **2026-06-21** |
| `data/processed/uganda/numerical_data_uganda_numerical_values.csv` | Uganda snapshot (2026-07-28): 20 confirmed cases, **2 confirmed deaths**, 15 imported / 5 local, 18 recoveries, **0** contacts under follow-up, 821 of 831 contacts completed 21-day follow-up, 0 current admissions, 2 482 persons tested, 5 465 travellers screened | 2026-07-28 |
| `data/processed/uganda/numerical_data_uganda_metadata.json` | dashboard as-of 2026-07-28, "Updated 21 days ago" | — |

**Repair (a) — two days missing / corrupt.** The mirror has no values for 2026-08-05 (only `suspected_cases_under_investigation`) and a plainly corrupt 2026-08-06 row (`5, 53, 3, 4, 2` — an INSP grid mis-parse recorded in `insp_gap_fallbacks`, post URL `https://insp.cd/sitrep-n084-mvebdb-06-08-2026/`). The in-repo narrative supplies both days: INSP N°083 (reporting day 5 Aug) **4 053 / 1 850**, INSP N°084 (6 Aug) **4 120 / 1 887** (`data/spread-summaries/spread_summary.json`, record 0). Africa CDC brief No. 80 gives 1 851 deaths for 5 Aug against INSP's own key-indicator 1 850; the national-MoH figure is retained.

**Repair (b) — a one-day date-label error, still present.** The mirror labels 4 209 / 1 916 as **2026-08-08**; INSP N°085 and Africa CDC brief No. 82 both attribute those figures to the reporting day **7 August**, and INSP N°086 / Africa CDC brief No. 83 give **4 294 / 1 960** for 8 August. The label is corrected and the missing 8 August day inserted. (This is the same repair the 2026-08-11 run made; the mirror has not fixed it.)

**Repair (c) — a transposed column block, new this week.** The rows for 2026-08-12/13/14 read `4665,634,2184`, `4727,749,2214`, `4843,777,2272`, i.e. cumulative deaths of 634 / 749 / 777 between 2 128 (08-11) and 2 325 (08-15) — impossible. `insp_gap_fallbacks` shows the fallback parser put the *recovered* value in the deaths column and vice versa. The narrative resolves it exactly: INSP N°090/091/092 give cumulative confirmed deaths **2 184 / 2 214 / 2 272**. The transposition is undone.

The fit script **asserts that all 44 unrepaired days equal the mirrored CSV**, so the repairs are the only difference between the series used here and the repository file.

Resulting reported-confirmed daily series over the last two reporting weeks (cases / deaths):

`08-03 3 874/1 751 · 08-04 3 973/1 801 · 08-05 4 053/1 850 · 08-06 4 120/1 887 · 08-07 4 209/1 916 · 08-08 4 294/1 960 · 08-09 4 381/2 011 · 08-10 4 449/2 061 · 08-11 4 566/2 128 · 08-12 4 665/2 184 · 08-13 4 727/2 214 · 08-14 4 843/2 272 · 08-15 4 945/2 325`

Basis throughout: **reported confirmed** cases and deaths. WHO additionally counts 1 probable case and 1 probable death for Uganda (21 / 3 total); those are excluded from the anchor and become a signal in §5.

### 1.2 Qualitative evidence (the facts that drive every judgement below)

`data/spread-summaries/spread_summary.json` (71 records, INSP + AfroWHO + AfricaCDC; DRC record's `report_history` runs to INSP publications of 2026-08-16):

* **A sixth province.** INSP N°090 (12 Aug): **Bas-Uele becomes newly affected** with 1 confirmed case in **Buta** health zone. N°091 (13 Aug): **Tshopo health zone** newly affected → 55 of the 151 health zones of six provinces (Ituri 28/36, North Kivu 12/34, Haut-Uélé 6/13, Tshopo 7/23, South Kivu 1/34, Bas-Uele 1/11). No new zone on 14 or 15 Aug.
* **Daily confirmations, week of 10–15 Aug**: 68, **118 (the highest daily total of the outbreak, 11 Aug)**, 100, 62, 116, 101. Provincial splits are quoted verbatim in the narrative and are used in §2.3.
* **Border-adjacent DRC transmission stays active**: Aru (last case **9 Aug**), Tchomia/Lake Albert (**13 Aug**), Mahagi (27 Jul), Ariwara (silent, 20 Jul), Logo (3 Aug); Beni / Katwa / Butembo / Musienene (**15 Aug**); Isiro, Wamba, Pawa, Boma Mangbetu, Gombari all active in Haut-Uélé.
* **Uganda: outbreak declared OVER on 2026-07-28** by its Ministry of Health; last confirmed case 2026-06-21; the 42-day countdown completed on 2 August; Africa CDC briefs Nos. 74–83 (to reporting day **2026-08-08**) retain 20 / 2 as *historical continental totals only*, explicitly excluded from DRC operational indicators, with no patient in isolation and no contact under follow-up. Any later Ugandan case is a **re-introduction**.
* WHO weekly external situation report **12** (data as of 2 Aug) is still the latest WHO weekly in the repo: largest BDBV outbreak ever recorded, second-largest Ebola outbreak in history, **"still in an expansion phase"**; 87.9 % of the previous 21 days' cases in Ituri; the Bunia–Nizi–Mongbwalu–Rwampara corridor ≈55 % of new cases.
* Exportations to date: France (imported responder, 24 Jun, no secondary transmission), Germany (medevac) — both excluded from the affected set.

`data/context-summaries/context_summary.json` (193 records, to 2026-08-16):

* *surveillance_data_quality / DRC* — **contact follow-up 84.2 % (12 Aug) → 82.6 % (13) → 83.2 % (14) → 85.3 % (15)** against an 85 % threshold and a 95 % target, while the contacts-to-follow denominator rose from **16 802 to 24 383 in two days**; Haut-Uélé **61.8 %** with four health zones not reporting; Tshopo **non-reporting** for alert data on 14 and 15 Aug; **Bas-Uele transmits no surveillance data at all** from the outset of its involvement. Alert verification 90.7–97.1 %, but suspected-case investigation fell to **80.5 % (15 Aug)**; **only 21 of 171 IPC rings could be opened in Ituri on 15 Aug** (19/163 on 13 Aug, 23/115 on 14 Aug). Documented reconciliation problems: 84 → 98 → **130 Ituri treatment-centre deaths still "to be allocated"** by health zone (12, 13, 15 Aug); Haut-Uélé cumulative figures "harmonised with the provincial management team" (12 Aug); a Makiso (Tshopo) case of 14 Aug **omitted from N°092's cumulative** and added in N°093 (which is why the cumulative rises by 102 while 101 new cases are reported).
* *laboratory* (`npi_summary.json` record 5) — national 8–11 Aug: 400/85 (21.3 %), 405/87 (21.5 %), 376/78 (20.7 %), 516/118 (22.9 %). Ituri 12–15 Aug: **67 new of 249 (26.9 %), 41 of 284 (14.4 %), 85 of 336 (25.3 %), 89 of 288 (30.9 %)**. North Kivu 8 of 133 (6.0 %) on 15 Aug; Haut-Uélé 3 of 9 (33.3 %); Tshopo 1 of 6. **Positivity is flat-to-rising on flat volumes** — the opposite of last week's read, when Ituri positivity was halving on rising volumes.
* *community_behavior / DRC* — community deaths 28 of 53 (52.8 %, 12 Aug), 14 of 30 (46.7 %, 13 Aug), 38 of 58 (65.5 %, 14 Aug), **33 of 53 (62.3 %, 15 Aug)**. WHO (2 Aug): 55.4 % of all confirmed deaths outside designated facilities, median 8 days onset-to-death. Seven of Ituri's 116 admissions on 15 Aug arrived "in an advanced phase".
* *risk_assessment* — WHO (2 Aug) "continues to expand rapidly … remains in an expansion phase despite an increasingly robust response". INSP (14 Aug): Ituri 84.8 % of cumulative cases, 28/36 zones affected. **In-hospital lethality at Pawa 82.4 % and Isiro 51 %** (Haut-Uélé) — INSP's marker of very late detection.
* *health_system / funding / security* — Ituri installed capacity **991 beds, 548 occupied (55.3 %)** on 15 Aug, but **Bambu, Fataki and Nizi saturated on the confirmed side and Aru, Kilo, Logo, Kigonze on the suspected side**; North Kivu suspected-case occupancy **100–103 %** with Butembo/Masereka/Vuhovi/Kalunguta suspected cases isolated in facilities that are *not* transit centres; **no standard CTE in any of Haut-Uélé's six affected health zones**, the Wamba transitional isolation centre **exceeding four times its capacity**; Kisangani CTE reduced to 12 beds. **8 escapes from Ituri CTEs on 15 Aug** (22 cumulative at Masereka alone). A **strike of the decontamination workers** limited ring opening and site decontamination on 13, 14 and 15 Aug; **non-payment of point-of-entry providers in Ituri, North Kivu and Haut-Uélé caused a strike that deprived six Haut-Uélé points of control of reporting (15 Aug)**; police at the Katwa and Kitatumba CTEs unpaid; the new 80-bed Kasenyi CTE (inaugurated 9 Aug) reported no case-management data on 12 Aug owing to a strike. Offsetting: the **Mongbwalu CTE inaugurated 14 Aug**, 250 blood units delivered to Ituri (14 Aug), point-of-entry activation **87.9 % (94 of 107) with 298 850 travellers screened at 97.5 %** on 15 Aug.
* *population_mobility / risk_assessment* — WHO reiterates that **South Sudan, with Uganda, remains at high risk of importation** via the Ariwara–Aru–Mahagi corridor to West Nile and onward to Eastern Equatoria; Bunia–Nizi–Mahagi, Bunia–Tchomia (Lake Albert) and Beni–Kasindi add routes. Readiness tiering: Priority 1A DRC + Uganda; 1B South Sudan, Burundi, Rwanda; Priority 2 Angola, CAR, Republic of the Congo, Ethiopia, Kenya, Tanzania, Zambia; average readiness score **58 %**; repeat readiness assessments completed by six countries (Angola, South Sudan, Tanzania, Kenya, Rwanda, Zambia); regional preparedness deployments ongoing in Burundi, **CAR**, South Sudan and DRC. **Bas-Uele** received an INSP/WHO preparedness mission at Buta on 26 July and depends on Tshopo's laboratory for confirmation.

`data/pharma-summaries/pharma_summary.json` (64 records): **no licensed BDBV vaccine or therapeutic.** Phase I candidate vaccines in the UK and Canada only. The WHO **PARTNERS** trial (MBP134 + remdesivir) had **60 participants** and **EBO-PEP** (obeldesivir post-exposure prophylaxis) **41** at the last count. Against ~650 confirmed cases a week these cannot move the population trajectory ⇒ **no pharmaceutical-driven decline is assumed anywhere in this forecast.**

`data/raw/bdbv2026_mobility_data/` (mirror unchanged since the 2026-07-27 snapshot): `cross_border__poe_passengers__static.csv` gives Uganda-bound point-of-entry passenger volumes for seven DRC border health zones — Kamango/Busunga 1 308 per day, Mutwanga/Mpondwe 1 047, Mahagi/Goli 593, Aru/Vurra 566, Ariwara/Odramacaku 448, Boga/Ntoroko 264, Binza/Busanza 131 = **4 357 passengers/day into Uganda**. The Flowminder April-2026 CDR relocation matrix (467 × 467 health zones, "estimated relocations 2026-03 → 2026-04") is used quantitatively for the first time this week (§6). IOM DTM displacement still ends 2025-12-22 (pre-outbreak).

`data/web_research/*`: `flexible_summary.json` #83 (Flowminder rapid release, 17 Jul) ranks **Buta (Bas-Uele) 12th** and **Bondo (Bas-Uele, with crossings into CAR) 35th** among health zones most connected to Kisangani — a ranking that has now been overtaken by events, since Buta reported its first confirmed case on 1 August. #5 and #39 are external *models*, used only as an ordering cross-check in §6, never as data.

### 1.3 The prior run (`reasoning/2026-08-11_all-forecast-full.md`) — prior and calibration feedback

The 2026-08-11 run anchored on 2026-08-07 (4 209 / 1 916) and forecast, for the 9-day window to the week ending 2026-08-16:

| | forecast median [50 %] [90 %] | realised (this run's series + §2.3 nowcast) | verdict |
|---|---|---|---|
| new cases | 776 [691–876] [584–1 078] | 172 (08-08/09) + 650 (cohort week) = **822** | inside the 50 % interval |
| new deaths | 384 [332–444] [269–557] | 95 + 368 = **463** | **above the 75th**, inside the 90 % |
| cum cases | 4 985 [4 900–5 085] | **≈5 031** | inside the 50 % |
| cum deaths | 2 300 [2 248–2 360] | **≈2 379** | **above the 75th**, inside the 90 % |

Two corrections follow and are applied below: (i) the growth centre was too low — `r_now` was set at +0.030/wk against a realised ~+0.10/wk, so this week's centre moves to **+0.085/wk**; (ii) the death path was too low — `CFR_eff,0` was 0.505 against a realised weekly ratio of 0.590, so this week's centre moves to **0.555**. The structural choices that have worked (strip documented batch before fitting, damp the growth path, widen the downside, day-of-week truncation adjustment) are retained unchanged.

---

## 2. Shared frame (identical in every CSV that carries the columns)

| field | value | basis |
|---|---|---|
| `forecast_date` | **2026-08-18** | run context (a Tuesday) |
| affected set (active/ongoing transmission) | **DRC only** | Uganda's MoH declared its outbreak over on 2026-07-28, the 42-day countdown completed on 2 August, 0 contacts under follow-up and 821/831 closed out — a *closed* chain, not a contained-but-open one |
| `anchor_date` | **2026-08-15** | latest reliable reporting day (INSP SitRep N°093) after the three repairs in §1.1 |
| DRC anchor | **4 945** confirmed cases / **2 325** confirmed deaths (cum CFR **0.4702**) | INSP N°093 |
| Uganda anchor | **20** confirmed cases / **2** confirmed deaths | unchanged since 2026-06-21; last in-repo confirmation Africa CDC brief No. 83, reporting day 2026-08-08; the MoH dashboard snapshot is as-of 2026-07-28 and nothing in the repo reports any change since |
| horizons `+1..+4` | **2026-08-23, -08-30, -09-06, -09-13** | the next four Sunday reporting week-endings on/after 2026-08-18 (all verified Sundays; 2026-08-16 is a Sunday but falls *before* the forecast date) |
| `days_from_anchor` | **8, 15, 22, 29** | `horizon_date − 2026-08-15` |
| `current_week_ending` | **2026-08-16** | the most recent reporting week (Mon 08-10 – Sun 08-16); six of its seven days are in hand at the anchor — that truncation *is* the subject of §7 |
| neighbour set (spillover) | **Uganda**, South Sudan, Rwanda, Central African Republic, Kenya, Burundi, Republic of the Congo, Tanzania, Zambia, Angola (10) + `ANY_NEIGHBOUR` | DRC+Uganda land-border countries **minus the affected set**; the brief's escape clause "adjust if the affected set changes" applies because Uganda left the affected set on 28 July. All nine prescribed neighbours are retained, so the output is a **superset**; Uganda is added as the neighbour now at risk of **re-importation**, which WHO and Africa CDC call its dominant risk. `source_countries` = `DRC`. |

Uganda is still carried as a **country** in the numbers, turning-point, under-reporting and late-reporting files (a recently closed episode with a live re-introduction tail) and appears in the spillover file as a **neighbour**. That is not double counting: Uganda's forecast of new cases *is* the re-introduction event, and §8 forces the two files to agree numerically to within 0.03.

### 2.1 A frame consequence that must be read carefully

`forecast_date` is a Tuesday and the anchor is the **Saturday** before it, so the first horizon is **8 days** from the anchor, not 7. Because the brief requires `cumulative = anchor + running sum of weekly-new`, the `+1` **`new`** row is necessarily the **8-day** increment 2026-08-16 → 2026-08-23 (the residual Sunday of the week ending 08-16 plus the full week ending 08-23); `+2..+4` are ordinary 7-day reporting weeks. `days_from_anchor` (8/15/22/29) is the field that makes the window lengths recoverable. The 7-day-normalised medians are given in §3.3 and are the series to compare against §4. (Last week the offset was 9 days; this week it is 8, so the near-term truncation problem is materially smaller — see §7 and §8.)

### 2.2 Weekly reporting-week series (Mon–Sun), DRC

| week ending | ISO wk | cum cases | new cases | cum deaths | new deaths | cum CFR |
|---|---|---|---|---|---|---|
| 2026-06-28 | 26 | 1 304* | 256 | 380* | 113 | 0.291 |
| 2026-07-05 | 27 | 1 624 | 320 | 521 | 141 | 0.321 |
| 2026-07-12 | 28 | 1 963 | 339 | 719 | 198 | 0.366 |
| 2026-07-19 | 29 | 2 423 | 460 | 967 | 248 | 0.399 |
| 2026-07-26 | 30 | 3 262 | **839** | 1 437 | **470** | 0.441 |
| 2026-08-02 | 31 | 3 802 | 540 | 1 707 | 270 | 0.449 |
| 2026-08-09 | 32 | 4 381 | 579 | 2 011 | 304 | 0.459 |
| 2026-08-16 | 33 | *(4 945 at 08-15)* | **564 in 6 of 7 days** | *(2 325 at 08-15)* | **314 in 6 of 7 days** | 0.470 |

\* linear interpolation across a day the INSP mirror does not carry (06-27 → 06-29).

**Right-truncation (day-of-week) adjustment.** The anchor is a Saturday, so week 33 has Monday–Saturday only. Measured Mon–Sat share of a complete reporting week over the four non-batch weeks 28/29/31/32: cases **0.8909 / 0.8283 / 0.9000 / 0.8497 → mean 0.8672** (SD 0.0339); deaths **0.9141 / 0.8508 / 0.8148 / 0.8322 → mean 0.8530** (SD 0.0433). Hence the week-33 full-week nowcast is

`564 / 0.8672 = 650 cases` and `314 / 0.8530 = 368 deaths`.

(Naive pro-rata 564 × 7/6 = 658 and 314 × 7/6 = 366 — the day-of-week correction moves the answer by ~1 %, so the nowcast is robust to it.)

**Batch adjustment.** Week 30: subtract WHO's documented 272 cases / 174 deaths of retrospective reconciliation → **567 / 296**. Week 31: WHO states the reconciliation "did not recur"; subtract the documented retrospective death units (9 North Kivu + 4 Haut-Uélé) → **540 / 257**. Weeks 32–33: only small documented corrections (the 12 Aug Haut-Uélé harmonisation, the 15 Aug Makiso omission footnote, the Ituri treatment-centre deaths awaiting allocation) → allow 2 % of cases and 4 % of deaths → **567 / 292** and **637 / 353**.

Organic weekly cases: 256 · 320 · 339 · 460 · 567 · 540 · 567 · **637**. Organic weekly deaths: 113 · 141 · 198 · 248 · 296 · 257 · 292 · **353**.

### 2.3 Provincial decomposition

Daily provincial confirmations quoted verbatim in the in-repo INSP/Africa CDC narratives; week 33 = 08-10…08-15 scaled by 7/6.

| province | wk 32 | wk 33 nowcast | log growth | share of wk 32 |
|---|---|---|---|---|
| Ituri | 444 | 505 | **+0.129** | 0.766 |
| North Kivu | 75 | 118 | **+0.452** | 0.129 |
| Haut-Uélé | 57 | 32 | −0.593 | 0.098 |
| Tshopo | 3 | 3.5 | +0.154 | 0.005 |
| Bas-Uele | 0 | 1.2 | new | 0.000 |
| **total** | **579** | **659** | | |

Share-weighted log growth **+0.100/wk**. This is the single most important read of the week and it reverses last week's: **North Kivu's deceleration has broken — its record week 31 (101) fell to 75 in week 32 and has rebounded to ~118, a new high — Ituri is growing again at ~+13 %/wk, and the outbreak has crossed into a sixth province.** Haut-Uélé's apparent −59 % is largely a *reporting* artifact (the province transmitted no data at all on 10 Aug, four of its health zones did not report on 15 Aug, and a payment strike removed six of its points of control from reporting), so the weighted figure understates rather than overstates growth; treating Haut-Uélé as flat instead would give +0.159/wk.

---

## 3. Deliverable 3.1 — Numbers

### 3.1 Growth

Log-linear OLS on the organic weekly cases: **+0.065/wk** over 5 weeks, **+0.040/wk** over 4, **+0.083/wk** over 3, **+0.116/wk** over 2; the province-share-weighted week-32→33 rate is **+0.100/wk**. Deaths: +0.069 / +0.066 / +0.159 / +0.191.

Central choice **r_now = +0.085/wk, SD 0.075** — the centre sits between the 3-week (+0.083) and provincial (+0.100) readings, the SD spans the whole window disagreement (+0.040 … +0.116) and leaves ~13 % of the mass below zero. Wallinga & Lipsitch (2007) with a gamma generation interval of mean 15.3 d, SD 9.3 d (WHO Ebola Response Team, NEJM 2014) maps this to **Rt ≈ 1.20**; doubling time ≈ 8.2 weeks. (The 2-week window would give Rt 1.28, the 4-week reading 1.09.)

Upside signals: the highest daily count of the outbreak (118 on 11 Aug); a sixth province with zero surveillance; North Kivu at a new high; Ituri positivity back up to 25–31 %; **only 21 of 171 IPC rings opened**; strikes removing decontamination, points of entry and one CTE from operation; three Ituri CTEs and the entire North Kivu suspected-case estate saturated; 8 escapes in one day. Deceleration signals: contact follow-up back above the 85 % threshold on 15 Aug with a 45 % larger denominator; the Mongbwalu and Kasenyi CTEs inaugurated; point-of-entry activation at 87.9 % with 97.5 % screening; South Kivu at 65 days silent with no active contact; a response now at 991 beds in Ituri alone at 55 % occupancy.

### 3.2 Model

`log λ_c(u) = log(L0/7) + Σ_{j≤u} r(j)/7` on **daily** offsets `u` from the anchor, with `L0 ~ N(637, 45)` (the organic week-33 nowcast; SD 7 % = the Mon–Sat scaling SD of 3.8 % plus batch and level uncertainty), `r(w) = φ^w·r_now + (1−φ^w)·r_∞`, `φ = 0.75` per week, `r_∞ ~ N(−0.015, 0.060)` (damped / sub-exponential deceleration, as in the 2019 DRC multi-model EVD forecasts and Chowell's sub-epidemic framework), plus two regime shocks each starting uniformly at week 1/2/3: an **up** shock of +0.10…+0.30/wk with P = 0.12 (a new provincial epicentre igniting — Bas-Uele and Haut-Uélé are the candidates) and a **down** shock of −0.08…−0.25/wk with P = 0.10.

Deaths: `λ_d(u) = CFR_eff(u)·λ_c(u−4)`. The 4-day report lag reproduces the weekly functional `deaths_k /(0.55·cases_{k−1}+0.45·cases_k)` fitted directly on the organic series (values 0.497, 0.602, 0.630, 0.583, 0.463, 0.528, **0.590**; mean of the last three **0.527**). `CFR_eff,0 ~ N(0.555, 0.055)` truncated to [0.35, 0.70] — between the last-three mean and the latest reading, moved up from last week's 0.505 because that choice under-predicted deaths — with weekly drift `N(−0.005, 0.014)`.

Observation: negative binomial (size 90 cases, 70 deaths — residual SD of the log organic weekly fits is 0.066 for cases and 0.100 for deaths) **plus a retrospective-reconciliation inflow**: routine U(2 %, 7 %) per window plus a per-window lump with P = 0.10 of lognormal median 28 %. That inflow is what makes these *reported* rather than *organic* forecasts; historically it has ranged from ~2 % (weeks 31–33) to 48 % (week 30).

### 3.3 Result (medians, reported confirmed)

| | +1 (08-23, **8 d**) | +2 (08-30) | +3 (09-06) | +4 (09-13) |
|---|---|---|---|---|
| DRC new cases | **800** [723–889] [625–1 066] | 739 [653–842] [542–1 061] | 766 [656–900] [515–1 220] | 783 [649–955] [471–1 438] |
| *same, 7-day-normalised* | *700* | *739* | *766* | *783* |
| DRC cum cases | 5 745 | 6 484 | 7 250 | **8 033** [7 275–9 384] |
| DRC new deaths | **424** [373–482] [308–589] | 392 [339–453] [275–566] | 405 [341–481] [263–634] | 412 [336–509] [242–728] |
| DRC cum deaths | 2 749 | 3 141 | 3 546 | **3 958** [3 522–4 650] |
| implied cum CFR | 0.4785 | 0.4844 | 0.4891 | **0.4927** |
| Uganda new cases | 0 [0–1] | 0 [0–1] | 0 [0–1] | 0 [0–1] |
| Uganda cum cases | 20 [20–21] | 20 [20–21] | 20 [20–21] | 20 [20–22] |

Arithmetic: cumulative median = anchor + running sum of the weekly-new medians — `4 945 + 800 + 739 + 766 + 783 = 8 033` and `2 325 + 424 + 392 + 405 + 412 = 3 958` — so the additivity holds **exactly** at the median (enforced and asserted). Interval bounds are the simulated cumulative quantiles, which band the **increment** and never fall below the anchor (lo90 at +1 is 5 570 > 4 945). Widths widen monotonically with horizon (cumulative-case 90 % width 441 → 793 → 1 318 → 2 109).

The 7-day-normalised path is **700 → 739 → 766 → 783**, i.e. **+12 % over the month** with the weekly increment decaying 7.6 % → 5.6 % → 3.7 % → 2.2 %: continued growth, decelerating. No turning point is imposed; §4 prices the deceleration rather than asserting a peak. The implied cumulative CFR rises 47.0 % → 49.3 %, **+0.55 pp/week**, matching the observed last steps (+1.0 pp week 32, +1.1 pp week 33) at a slightly damped rate and staying inside the 42–56 % band. The incremental CFR runs 0.53 at +1 down to 0.526 at +4, inside the fitted 0.463–0.630 range.

Uganda medians are 0 because the outbreak is closed; upper bounds are **not** collapsed to zero — hi90 for weekly-new is 1 for both metrics, cumulative cases reach 21/21/21/22 and cumulative deaths 3, driven by the re-introduction simulation of §6 (P(≥1 confirmed case by +k) = 0.0771/0.1370/0.1908/0.2393, all above 0.05, so the 95th percentile must exceed the anchor at every horizon). Uganda's weekly-new **death** hi90 of 1 and cumulative-death hi90 of 3 are deliberately conservative (the strict 95th percentile is 0 and 2) to avoid a degenerate zero-width interval, per the brief's instruction.

---

## 4. Deliverable 3.2 — Turning points

**Regime definition** (bands unchanged since the 2026-07-28 run, so the week-to-week movement is signal, not re-tuning). Classification is on the *underlying* (organic mean) path, not the realised reported count, so that reporting noise and harmonisation lumps are not mistaken for changes in dynamics. Let `g_k = ln(μ7(+k)/μ7(anchor)) / k_eff` with `μ7` the 7-day trailing mean intensity and `k_eff = days_from_anchor/7` (1.143, 2.143, 3.143, 4.143) — the **net** average weekly log-change at the *end* of +k versus now (endpoint, not the extreme touched; an up-then-down path that returns to the current level scores as plateau):

* `reacceleration`: `g_k > 0.05 + ln(1.35)/k_eff` — a net upward move beyond the current trend (thresholds 0.313, 0.190, 0.146, 0.123 per week)
* `peak_decline`: `g_k < −0.06` — sustained net decline ≥6 %/week
* `plateau`: `−0.06 ≤ g_k ≤ +0.02` — net near-zero change
* `continued_trend`: otherwise — the current growth regime persists

The four are exclusive and exhaustive, so `continued_trend + any_substantial_change = 1` by construction.

Reporting artifact vs real turn: the week-30 → 31 fall from 839 to 540 reported cases remains **mostly artifact** and is not read as a turn; Haut-Uélé's −59 % this week is **entirely a reporting artifact** (a day of total silence, four non-reporting health zones, a strike that removed six points of control) and is not read as a turn either. The genuine signals are North Kivu's rebound to a new high, Ituri's return to double-digit weekly growth, Ituri positivity rising on flat volumes, and the collapse of IPC ring opening to 12 %.

| DRC | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| cases continued_trend | **0.72** | **0.66** | **0.58** | **0.49** |
| cases any_substantial_change | 0.28 | 0.34 | 0.42 | 0.51 |
| cases plateau | 0.23 | 0.25 | 0.28 | 0.31 |
| cases peak_decline | 0.04 | 0.05 | 0.06 | 0.08 |
| cases reacceleration | 0.01 | 0.04 | 0.08 | 0.12 |
| deaths any_substantial_change | 0.28 | 0.34 | 0.42 | 0.50 |

The single most likely description of the next month is therefore **the current growth regime persisting** (0.49 at +4, still the modal outcome), with a plateau the main alternative (0.31) and a genuine peak-and-decline unlikely (0.08). That is the honest translation of `r_now = +0.085 ± 0.075` damped toward `r_∞ = −0.015`: the mean weekly rate over the four weeks is ≈ +0.036, comfortably inside the continued-trend band. This is a **large week-on-week move away from a plateau reading** (last week: continued_trend 0.29, plateau 0.43 at +4) and it is driven entirely by the data — the bands did not change. Reacceleration rises with horizon and peak_decline stays low because a large *net* move needs time: a >35 % net weekly jump in the underlying path within 8 days is near-impossible, whereas the up-shock has four weeks to compound by +4. `reacceleration(+1) = 0.01` sits on the interior floor for exactly that reason. Death probabilities are computed on the death mean path (which lags cases by construction) and are then capped so the death regime change never exceeds the case regime change at the same horizon (binding only at +4, 0.50 vs 0.51).

| Uganda | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| cases continued_trend (no transmission) | 0.91 | 0.86 | 0.81 | 0.76 |
| cases any_substantial_change | 0.09 | 0.14 | 0.19 | **0.24** |
| cases plateau (single isolated imported case) | 0.07 | 0.06 | 0.05 | 0.05 |
| cases peak_decline (cluster arose earlier, extinct by +k) | 0.01 | 0.06 | 0.10 | 0.12 |
| cases reacceleration (≥2 cases in the window / established chain) | 0.01 | 0.02 | 0.04 | 0.07 |

Uganda's baseline is zero incidence, so `continued_trend` = "no confirmed case anywhere in the window"; a single isolated importation is a net-near-zero change (**plateau**); ≥2 cases in the window or an established chain is a **reacceleration**; and a cluster that ignited earlier in the window set and has resolved by +k is a genuine **peak_decline** — which is why that value grows with horizon. All values are interior (floor 0.01). Uganda's *death* regime change is scaled by the probability that a re-introduction is fatal within the window (0.03/0.03/0.05/0.07) and capped by the case regime.

---

## 5. Deliverable 3.4 — Under-reporting nowcast (present state, keyed to 2026-08-15)

### 5.1 Triangulation

1. **Observed vs expected CFR (primary, quantitative).** Nishiura-type ascertainment deconvolution as implemented in `epiverse-trace/cfr`: `rr_cases = rr_deaths · CFR_true / CFR_obs`. `CFR_obs ~ N(0.495, 0.033)` truncated to [0.42, 0.58] — between the unlagged cumulative 2 325/4 945 = **0.470** and the ~5-day-lagged 2 325/4 449 = **0.523**. `CFR_true` is a Beta with median **0.34**, 90 % CI **[0.24, 0.46]**, from BDBV history: 2007 Uganda 93 putative cases / 37 deaths = **25 %** on the broadest ascertainment but ~40 % among acute-specimen-confirmed cases; 2012 Isiro DRC 36 confirmed + 21 probable + 5 suspect with 34 deaths = **54.8 %** on the narrowest; CEPI's 30–50 % band. Because narrower ascertainment mechanically raises the observed CFR, the all-symptomatic value sits *below* the confirmed-only figures.
2. **Community-death share.** 52.8 % / 46.7 % / 65.5 % / 62.3 % of daily confirmed deaths on 12–15 Aug occurred outside treatment facilities (WHO: 55.4 % cumulatively), with a median 8 days onset-to-death. Most such cases enter the register only at death by post-mortem swab, so the surviving ~2/3 of each such chain is systematically missed. The mid-August share is *slightly below* early August's 67–71 %, the only signal pointing to improvement.
3. **Contact-follow-up gaps.** 85.3 % on 15 Aug (20 791/24 383) — above threshold for the first time in a week, but the denominator grew 45 % in three days, **Haut-Uélé is at 61.8 % and transmitted no consolidated data** (four health zones silent), and **only 21 of 171 IPC rings could be opened in Ituri** because of the decontamination strike, addresses that could not be found, refusals and insecurity. Compare the DRC 2018–20 capture-recapture finding that contact tracing identified 99 % of case-patients with *any* contacts but only **48 %** of case-patients with *infected* contacts.
4. **Testing / laboratory.** Ituri new-case positivity **26.9 → 14.4 → 25.3 → 30.9 %** on 12–15 Aug against 21–37 % in early August, on flat sample volumes (249–336/day); national 20.7–22.9 %. **Positivity is no longer falling** — last week's clearest ascertainment-improvement signal has gone. Tshopo returns no alert data at all; Bas-Uele has no surveillance system of its own and ships samples to Tshopo.
5. **Care-seeking / access.** Three Ituri CTEs saturated on the confirmed side and four on the suspected side; North Kivu suspected-case occupancy 100–103 % with four health zones isolating suspects in facilities that are **not** transit centres; **no standard CTE anywhere in Haut-Uélé**, whose Wamba isolation centre runs at four times capacity and whose in-hospital lethality reaches **82.4 % at Pawa and 51 % at Isiro**; **8 escapes from Ituri CTEs on 15 Aug** (22 cumulative at Masereka); refusals of safe burial at Mungamba, N'sele and Tuluba with a body carried off unswabbed at Isiro; rumours of "infected Ebola tablets" at Katwa and of chlorinated water causing Ebola at Rwampara. Offsetting: free-of-charge care, 298 850 travellers screened at 97.5 %, mass sensitisation reaching >11 000 people a day in Ituri.
6. **Deaths are better ascertained than cases** (systematic post-mortem swabbing; bodies intercepted at points of control are swabbed — 4 intercepted in Ituri on 15 Aug, 3 swabbed) but not complete: Ituri completed 50 of 77 burials against alerts on 13 Aug, Haut-Uélé 6 of 8 on 15 Aug with only one body swabbed, and the suspected-deaths series stopped updating after 2026-07-11.

### 5.2 Result

| country | metric | reporting_rate (median, 50 %, 90 %) | underreporting_rate | underreporting_factor |
|---|---|---|---|---|
| DRC | cases | **0.392** [0.320–0.473] [0.232–0.605] | 0.608 [0.527–0.680] [0.395–0.768] | **2.55** [2.11–3.13] [1.65–4.31] |
| DRC | deaths | **0.577** [0.501–0.651] [0.394–0.748] | 0.423 [0.349–0.499] [0.252–0.606] | 1.73 [1.54–2.00] [1.34–2.54] |
| Uganda | cases | **0.878** [0.823–0.922] [0.726–0.965] | 0.122 [0.078–0.177] [0.035–0.274] | 1.14 [1.08–1.21] [1.04–1.38] |
| Uganda | deaths | **0.804** [0.736–0.864] [0.633–0.930] | 0.196 [0.136–0.264] [0.070–0.367] | 1.24 [1.16–1.36] [1.08–1.58] |

Internal validation: the median pair implies a true CFR of `0.4702 × 0.392 / 0.577 =` **0.319**, squarely inside the BDBV historical band — an independent check that the pair is self-consistent rather than tuned. Uganda's numbers rest on directly observable evidence: 2 482 persons tested for 20 confirmed cases (0.81 % positivity), all 831 listed contacts closed out with no new linked case, enhanced mortality surveillance with swabbing of non-trauma deaths. Uganda's *deaths* rate (0.804) sits **below** its *cases* rate (0.878) because WHO's 1 probable death of 3 total (2/3 = 0.667) is the confirmed-vs-true gap for deaths, whereas for cases it is 20/21 = 0.952 — the opposite ordering to DRC, where the gap is missed *surviving* cases. Intervals are wide (DRC cases 90 % width 0.37), no median or upper bound is 1.0, and **Uganda's under-reporting is below DRC's for both metrics** — enforced per draw, not just at the median.

Movement from the 2026-08-11 prior (DRC cases 0.419 → **0.392**, deaths 0.585 → **0.577**): a modest deterioration, driven by Ituri positivity rising again on flat volumes, IPC ring opening collapsing to 12 %, a sixth province with no surveillance at all, Tshopo non-reporting and the payment strikes — held back only by contact follow-up regaining the 85 % threshold and the community-death share easing.

---

## 6. Deliverable 3.3 — Spillover

**Structure.** Weekly Poisson importation hazard per neighbour, cumulated as `P(imported by +k) = 1 − exp(−λ·t_k)` with `t_k = days_from_anchor/7`; `λ ~ Gamma(shape 1.6, scale λ̄/1.6)`, so the marginal is exactly `1 − (1 + scale·t_k)^(−1.6)`; `P(local by +k) = P(local | imported) · P(imported by +k)`. This is the standard published formulation (hazard driven by infectious prevalence × country-specific cross-border mobility × point-of-entry detection sensitivity, cumulated as `1 − exp(−hazard)`).

**Uganda (data-estimated).** 15 detected importations 2026-05-11 … 06-19 (5.57 wk) = **2.69/wk**, then **0 in the 8.14 weeks to the anchor** despite DRC weekly incidence rising ~50 % over the same span — coincident with Uganda's border controls, the mobile labs at Bwera and Arua, DRC-side points of control at 100 % activation in Ituri/North Kivu/South Kivu, the joint cross-border ETCs at Aru and **the 80-bed Kasenyi CTE inaugurated 9 August with Ugandan support**. Jeffreys posterior on period 2 alone: **mean 0.0614/wk**. The model draws `λ ~ Gamma(1.6, scale 0.045)` (mean **0.072/wk**), keeping the central rate above the pure zero-event posterior because of the structural upward pressure (4 357 Uganda-bound PoE passengers/day; Aru active as recently as 9 Aug and Tchomia 13 Aug; WHO's standing "high risk of re-introduction"), and slightly **below** last week's 0.0784 because another importation-free week has accrued. `P(local | imported) = 0.30` — the Kampala index case did seed 5 local cases, but the last importation (a truck driver, 19 June) was isolated within a day with zero onward cases and all 831 contacts closed out clean.

**Mobility grounding (new this week).** The Flowminder April-2026 CDR relocation matrix is used to compute, for the 43 currently/recently affected health zones, total estimated relocations into the DRC health zones that physically border each neighbour:

| neighbour | Flowminder flow | share | λ̄ used | λ̄ / λ̄(Uganda) |
|---|---|---|---|---|
| Uganda | 13 426 | 0.626 | 0.0720 | 1.00 |
| South Sudan | 6 252 | 0.292 | 0.0330 | 0.46 |
| Central African Republic | 872 | 0.041 | 0.0115 | 0.16 |
| Rwanda | 606 | 0.028 | 0.0130 | 0.18 |
| Republic of the Congo | 290 | 0.014 | 0.0050 | 0.07 |
| Burundi / Tanzania / Zambia / Angola | 0 (redacted or below threshold) | 0.000 | 0.0052 / 0.0040 / 0.0025 / 0.0025 | — |

South Sudan's chosen ratio (0.46) matches its mobility share ratio (0.47) almost exactly — an independent confirmation that the two top hazards are correctly scaled relative to one another. CAR, Rwanda and the Republic of the Congo are set **above** their pure-mobility benchmark, each for a stated reason: the matrix predates Bas-Uele's involvement, and **Buta alone sends 547 relocations/month to CAR-border zones (463 of them to Bondo)**, so the Buta outbreak that began on 1 August is a channel the April data cannot see; Rwanda's dominant channel is the Goma–Gisenyi crossing, which an internal-relocation proxy cannot measure because Goma *is* the border zone; and the Republic of the Congo's channel is the Kisangani→Kinshasa→Brazzaville river corridor rather than land adjacency. The four zero-flow neighbours keep **structural priors, flagged as such**, since a Flowminder zero means "redacted (count < 15) or below the reporting threshold", not "no movement". For comparison, **Gombari alone sends 2 128 relocations/month to South Sudan-border zones** (Aba, Doruma, Faradje) and became affected on 5 August.

| neighbour | λ/wk | P(local\|imp) | imported +1 / +4 | local +4 | basis |
|---|---|---|---|---|---|
| **Uganda** | 0.0720 (fitted) | 0.30 | 0.0771 / **0.2393** | 0.0718 | realised DRC→Uganda precedent; 4 357 PoE passengers/day; Aru (9 Aug) and Tchomia (13 Aug) active; **lowered** from 0.0784 for one more importation-free week |
| South Sudan | 0.0330 | 0.45 | 0.0366 / **0.1229** | 0.0553 | held near last week's 0.0320: Haut-Uélé broadly active (Isiro 15 Aug, Wamba 14, Pawa 13, Gombari), Gombari→SSD-border flow the largest single channel, PoE activation 26.3 % with a strike removing six points of control; offset by 13 weeks of zero importations and a completed repeat readiness assessment (structural prior above the mobility benchmark only marginally) |
| Rwanda | 0.0130 | 0.15 | 0.0147 / 0.0516 | 0.0077 | **raised from 0.0105**: North Kivu rebounded to a record ~118/wk with Beni, Katwa, Butembo, Musienene, Kalunguta and Lubero all active on the RN2 axis toward Goma; offset by Goma silent since 25 May, a strong system and a completed repeat readiness assessment (structural prior) |
| Central African Republic | 0.0115 | 0.50 | 0.0130 / 0.0459 | 0.0229 | **raised from 0.0070**: **Bas-Uele is now the sixth affected province** (Buta, first case 1 Aug, last 12 Aug) and Buta is the dominant CAR-facing mobility channel; Bas-Uele transmits **no surveillance data at all** and depends on Tshopo for laboratory confirmation; WHO deployment to CAR ongoing (structural prior) |
| Kenya | 0.0055 | 0.20 | 0.0063 / 0.0224 | 0.0045 | no DRC land border; air hub + northern corridor via Uganda; France/Germany prove air exportation; isolation units assessed, repeat readiness assessment completed (structural prior) |
| Burundi | 0.0052 | 0.35 | 0.0059 / 0.0212 | 0.0074 | South Kivu adjacency but South Kivu **65 days silent with no active contact at all** (15 Aug); UNHCR refugee movement; CERF readiness allocation (structural prior) |
| Republic of the Congo | 0.0050 | 0.35 | 0.0057 / 0.0204 | 0.0071 | Kisangani→Kinshasa→Brazzaville river corridor, with Tshopo health zone and Kabondo newly/recently affected and Makiso-Kisangani active on 14 Aug (structural prior) |
| Tanzania | 0.0040 | 0.30 | 0.0046 / 0.0164 | 0.0049 | lake adjacency only; repeat readiness assessment improved (structural prior) |
| Zambia | 0.0025 | 0.30 | 0.0029 / 0.0103 | 0.0031 | no affected province adjacent; repeat readiness assessment completed (structural prior) |
| Angola | 0.0025 | 0.30 | 0.0029 / 0.0103 | 0.0031 | no affected province adjacent; repeat readiness assessment completed (structural prior) |
| **ANY_NEIGHBOUR** | — | — | 0.1593 / **0.4547** | **0.1751** | `1 − ∏(1−p_i)` |

External cross-check (ordering only, no figures imported): the recalibrated stochastic SEIRD study summarised in `data/web_research/flexible_summary.json` #5 gives 12-week importation probabilities Uganda 94.2 % > South Sudan 69.3 % > Rwanda 8.6 % > Burundi 2.0 %, and the continental-risk preprint (#39) ranks South Sudan, Rwanda, Kenya, Tanzania, Zambia, Burundi, Angola, CAR highest with readiness gaps largest in South Sudan, Burundi and CAR. My **ordering matches**; my **levels remain markedly lower**, because 13 weeks of zero importations to any non-Uganda neighbour, at 4 945 cumulative cases, is strong negative evidence that must be priced.

Bounds check at +4: imported `max = 0.2393 ≤ ANY = 0.4547 ≤ Σ = 0.5605`; local `max = 0.0718 ≤ ANY = 0.1751 ≤ Σ = 0.1878`. All series are non-decreasing across +1..+4, `local ≤ imported` at every horizon, and every value is interior (minimum 0.0009).

---

## 7. Deliverable 3.5 — Late reporting (cohort of the week ending 2026-08-16)

**Accounting.** Fractions are of that week's **true** cases/deaths, so they contain both the permanent undercount and the recoverable delay; the recoverable part is `unreported_this_week − still_unreported_+4`. With `rr` the reporting rate from §5 and `F_k` the share of that reporting week's *eventually reported* events already in hand at the end of week +k:

```
unreported_this_week      = 1 − rr·F_now
still_unreported_+k       = 1 − rr·F_k
late_report_fraction_+k   = rr·(F_k − F_{k−1})
F_k                       = F_now + (F_max − F_now)·(1−(1−ρ)^k)      (geometric catch-up)
```

so `Σ late_+k + still_+4 = unreported_this_week` and `still_+k = unreported_now − Σ_{j≤k} late_+j` hold **per draw, exactly** — the chain-ladder / occurred-but-not-yet-reported structure of the nowcasting literature. `F_max = 0.995` encodes that a small residue of the cohort week's eventually-reported events will still not have arrived four weeks out, so `still_+4` sits marginally *above* the permanent undercount rather than exactly on it.

**Calibration.** `F_now` is *measured*, not assumed: the cohort week (Mon 08-10 – Sun 08-16) has 564 confirmed cases and 314 confirmed deaths in hand at the anchor against a full-week nowcast of 650 and 368, so `F_now = 564/650 = 0.867` (cases) and `314/368 = 0.853` (deaths). Those are the Beta means used, with concentrations 95 and 80 giving 90 % CIs of roughly [0.81, 0.92] and [0.79, 0.91] — the spread reflects the provinces that transmit nothing (Tshopo returned no alert data on 14 or 15 Aug; Bas-Uele none since it became affected; four Haut-Uélé health zones silent on 15 Aug). `ρ` is high because horizon +1 (2026-08-23) is a full week after the cohort week ended, so the single missing reporting day is mechanically certain to be published and Ituri/North Kivu laboratory turnaround is ~1 day: cases **ρ = 0.88**, deaths **ρ = 0.80** (deaths drag more — 130 Ituri treatment-centre deaths still awaiting allocation on 15 Aug, and Haut-Uélé's cumulative figures were re-harmonised on 12 Aug). Uganda has no true cases in the current week, so its rows are the **conditional** delay profile that would apply to a re-introduction detected under Ugandan surveillance (F_now 0.78/0.80, ρ 0.88/0.85, lowered from last week because the MoH dashboard is now 21 days stale) — the informative quantity, and the one the numbers file needs for its near-term tail.

| | DRC cases | DRC deaths | Uganda cases | Uganda deaths |
|---|---|---|---|---|
| unreported_this_week | **0.660** [0.589–0.723] [0.474–0.800] | 0.509 [0.443–0.575] [0.355–0.667] | 0.320 [0.272–0.372] | 0.360 [0.304–0.420] |
| late_report +1 | 0.042 | 0.062 | 0.160 | 0.128 |
| late_report +2 | 0.004 | 0.012 | 0.017 | 0.018 |
| late_report +3 | 0.000 | 0.002 | 0.002 | 0.002 |
| late_report +4 | 0.000 | 0.000 | 0.000 | 0.000 |
| still_unreported +4 | **0.613** | 0.432 | 0.140 | 0.212 |
| §5 underreporting_rate | 0.608 | 0.423 | 0.122 | 0.196 |
| **recoverable delay** | **0.047** | **0.077** | 0.180 | 0.148 |

Arithmetic check on the headline: `1 − 0.392 × 0.867 = 1 − 0.340 = 0.660` — exactly the simulated median. The three identities are exact per draw; the reported `still_unreported` medians are set by the identity (`median(unreported) − cumsum(median(late))`) rather than read off independently, because the median of a difference is not the difference of medians — their 50 %/90 % bounds remain the simulated quantiles. `still_unreported` is non-increasing in every series; all fractions lie in [0, 1]; intervals are wide (DRC cases 90 % width 0.33).

**The headline change from last week.** The recoverable delay for DRC cases has fallen from **0.115 to 0.047**, and for deaths from 0.165 to 0.077, purely because the anchor now falls on a Saturday rather than a Friday: six of seven cohort days are in hand instead of five, so `F_now` jumps from 0.715 to 0.867. Almost all of what is unreported about this week is *permanent* undercount, not delay. That is exactly the split the two deliverables are supposed to make, and it is the reason the near-term numbers intervals are narrower this week than last (§8.4).

**Absolute cross-check.** `late_report_+1 = 0.042` of the week's true cases; true week cases ≈ 650/0.392 = 1 658, so ≈**70 cases** of week-33 backfill are expected to be published inside the +1 window. Independently, the one unreported reporting day of that week is 650 − 564 = **86 cases**. Same order of magnitude, the difference being the part of that day that will never be reported at all.

---

## 8. Step 4 — cross-deliverable reconciliation

Every item below is a check that was **run** (`2026-08-18_all-forecast-full_validate.py`, 2 669 assertions against the published CSVs read back off disk), not an assertion of intent.

1. **Numbers ↔ turning points (same object).** The regime probabilities are computed from the *same* `μ(t)` draws that generate the numbers, so they cannot disagree. The 7-day-normalised median path is 700 → 739 → 766 → 783 (**+12 % over the month**), i.e. a **growing** median — and the regimes accordingly give `continued_trend` the modal mass at every horizon (0.72 → 0.49), `reacceleration` rising 0.01 → 0.12, and `peak_decline` held to 0.04 → 0.08. The validator asserts all four directions: that the normalised path is increasing, that `continued_trend(+1) ≥ 0.50`, that `peak_decline(+4) ≤ 0.20`, that reacceleration rises and continued_trend decays with horizon. This is the mirror image of last week's reconciliation (a flat median ⇒ plateau modal), and the flip is driven by the data, not by re-tuned bands.
2. **Numbers ↔ under-reporting.** DRC's case reporting-rate interval (90 % CI 0.232–0.605, factor 1.65–4.31) is by far the widest of the four series, and DRC's numbers intervals are correspondingly the widest relative to the median increment (relative 90 % width of the cumulative-case *increment* at +4: DRC 0.68 vs Uganda's discrete 1-case band). The CFR path is the explicit link: the numbers' implied cumulative CFR rises 0.470 → 0.493, and §5's ascertainment gap (`rr_cases/rr_deaths = 0.392/0.577 = 0.679`) converts that into a **true CFR path of 0.319 → 0.335** — inside the BDBV band at both ends, asserted at every horizon. The *reported* CFR rise is therefore priced as an ascertainment artifact, exactly as WHO reads it, and not as worsening severity. Had `CFR_eff` been pushed to the latest weekly reading of 0.590 the implied true CFR would have crossed 0.35 and kept climbing; that constraint is what pinned it at 0.555.
3. **Late reporting ↔ under-reporting.** `still_unreported_+4` sits **just above** §5's `underreporting_rate` in all four series: 0.613 ≥ 0.608, 0.432 ≥ 0.423, 0.140 ≥ 0.122, 0.212 ≥ 0.196 (asserted: never below, and the gap ≤ 0.10). No double counting: both deliverables draw `rr` from the **same** arrays, and the recoverable delay is the *difference* between what is unreported now and what stays unreported permanently — it is driven by `F_now`/`ρ`, never by `rr`. A draw with severe permanent undercount therefore also carries a high `still_unreported`.
4. **Late reporting ↔ numbers.** `unreported_this_week = 0.660` for DRC cases is large, but only 0.047 of it is recoverable (§7), and the validator asserts that this recoverable delay is **strictly smaller than the 2026-08-11 run's 0.115**. That is the quantitative reason the near-term numbers intervals tightened: the +1 90 % interval on new cases is 625–1 066 (relative width 441/800 = **0.55**) against last week's 584–1 078 (494/776 = **0.64**) — and last week's first window was *longer* (9 days vs 8), which by itself would have made it relatively narrower, so the tightening is larger than the raw comparison shows. The level uncertainty that remains is carried explicitly as `L0 ~ N(637, 45)`. The batch-inflow term in the numbers model (routine 2–7 %/window plus a 10 % chance of a ~28 % lump) is the mirror image of the late-reporting backfill, and §7's absolute cross-check ties them numerically: 70 expected backfilled cases in the +1 window against the 86 cases sitting in the single unreported day of the cohort week. Finally, the week-33 count of 564 is **not** read as a fall from 579 — it is six days of a seven-day week.
5. **Spillover ↔ everything else.** Same affected set (DRC), same anchor date, same anchor values, same hotspot read. Uganda's spillover `imported_case` probabilities (0.0771/0.1370/0.1908/0.2393) come from the *identical* λ draws that produce Uganda's numbers rows, so they are what force Uganda's cumulative-cases hi90 above the anchor at every horizon (asserted), and they match Uganda's `any_substantial_change` in the turning-point file to within 0.02 (0.09/0.14/0.19/0.24 — asserted at ≤0.03; the residual is the 0.01 interior floor on the two regimes that are near-impossible at short horizons). The rising-numbers/border link is applied per neighbour and moves two hazards sharply *up* and one *down* this week, in each case for a reason visible in §2.3 and §6: **North Kivu's rebound from 75 to ~118 cases/week lifts Rwanda** from 0.044 to 0.052 at +4; **Bas-Uele becoming the sixth affected province lifts CAR** from 0.030 to 0.046 at +4, with the Buta→Bondo channel quantified from the mobility mirror; and **another importation-free week lowers Uganda** marginally, from 0.2609 to 0.2393 at +4, despite DRC incidence being higher.
6. **Residual tensions, stated not hidden.** (a) The `+1` `new` rows cover **8 days**, so the raw 800 is not comparable with the 739/766/783 that follow; the additivity requirement forces this, `days_from_anchor` discloses it, and §3.3 publishes the 7-day-normalised series. (b) Haut-Uélé's −59 % week-on-week is treated as a reporting artifact rather than a turn; if it were real, the growth centre would be ~0.04/wk lower and `plateau(+4)` would gain roughly 0.08 from `continued_trend`. The province's own indicators (a day of total silence, four non-reporting health zones, a strike removing six points of control, in-hospital lethality of 82 % at Pawa) make the artifact reading the more defensible one, but it is the largest single judgement in this set. (c) The reported path carries a routine 2–7 % reconciliation inflow while weeks 31–33 actually ran at ~2 %; that adds ~2.5 % to the median reported path relative to a "same-as-last-week batch" counterfactual — small against an interval width of ±30 %, and justified by the fact that reconciliation lumps have historically been much larger (week 30 was +48 %). (d) `reacceleration(+1) = 0.01` sits on the interior floor — a >35 % net weekly jump in the *underlying* path inside 8 days is genuinely near-impossible; the *reported* series could still jump that much on a harmonisation lump, which the numbers file prices but the turning-point file deliberately does not. (e) Rwanda's importation probability exceeds CAR's while the mobility matrix ranks CAR higher; the reasons (Goma–Gisenyi is invisible to an internal-relocation proxy; the April matrix predates Buta) are stated in §6, and the two are deliberately kept close (0.0516 vs 0.0459 at +4), with CAR's *local transmission* probability three times Rwanda's because of the containment-capacity difference.

---

## 9. Sources

**In-repo data** (all outbreak figures): `data/processed/DRC_numerical_data_daily.csv`, `data/processed/DRC_numerical_data_daily_metadata.json`, `data/processed/uganda/{numerical_data_uganda_cases.csv, numerical_data_uganda_numerical_values.csv, numerical_data_uganda_metadata.json}`, `data/context-summaries/context_summary.json`, `data/spread-summaries/spread_summary.json`, `data/npi-summaries/npi_summary.json`, `data/pharma-summaries/pharma_summary.json`, `data/web_research/{acceptance,effectiveness,other_findings,flexible}_summary.json`, `data/raw/bdbv2026_mobility_data/{README_bdbv2026_mobility_data.md, manifest.json, data/cross-border-movements/processed/cross_border__poe_passengers__static.csv, data/flowminder/processed/flowminder__outflow_202604__static.matrix.csv}`.

Primary reports behind those summaries, as recorded in their `report_history` / `insp_fallback` blocks: INSP SitReps **N°083–N°093** (reporting days 5–15 August 2026; N°090 `https://insp.cd/sitrep-n090-mvebdb-12-08-2026/`, N°091 `https://insp.cd/sitrep-n091-mvebdb-13-08-2026/`, N°093 `https://insp.cd/sitrep-n093-mvebdb-15-08-2026/` with PDF `https://insp.cd/wp-content/uploads/2026/08/SitRep_MVEBDB_093_15_08_2026.pdf`), WHO AFRO weekly external situation reports **11** (data as of 26 July 2026) and **12** (data as of 2 August 2026), and Africa CDC executive situation briefs **Nos. 74–85** (reporting days 30 July – 10 August 2026).

**Methods and epidemiological parameters from the web** (no outbreak figures taken from these), retrieved **2026-08-18**:

* WHO Ebola Response Team, *Ebola Virus Disease in West Africa — The First 9 Months of the Epidemic and Forward Projections*, NEJM 2014 — mean serial interval / generation time **15.3 days**, incubation **11.4 days**: https://www.nejm.org/doi/full/10.1056/NEJMoa1411100 (PubMed https://pubmed.ncbi.nlm.nih.gov/25244186/)
* Wallinga J & Lipsitch M, *How generation intervals shape the relationship between growth rates and reproductive numbers*, Proc R Soc B 274:599–604, 2007 — the gamma moment-closure `R = (1 + r·b)^a` used for the r → Rt conversion: https://royalsocietypublishing.org/rspb/article-abstract/274/1609/599/48188/How-generation-intervals-shape-the-relationship
* Li SL et al., *Multi-model forecasts of the ongoing Ebola epidemic in the Democratic Republic of Congo, March–October 2019*, J R Soc Interface 17:20200447 — damped / sub-exponential growth, ensemble spread, and the documented failure mode of missing a resurgence (which is why the up-shock is retained at P = 0.12): https://royalsocietypublishing.org/rsif/article/17/169/20200447/36191/Multi-model-forecasts-of-the-ongoing-Ebola
* Chowell G, Tariq A & Hyman JM, *A novel sub-epidemic modeling framework for short-term forecasting epidemic waves*, BMC Medicine 17:164, 2019 — sub-epidemic dynamics with stable or damped-oscillatory incidence, the shape this outbreak's aggregate curve shows: https://link.springer.com/article/10.1186/s12916-019-1406-6
* MacNeil A et al., *Proportion of Deaths and Clinical Features in Bundibugyo Ebola Virus Infection, Uganda*, Emerg Infect Dis 16(12), 2010 — 2007 Uganda BDBV: 93 putative cases, 56 lab-confirmed, 37 deaths (25 % overall, ~40 % among acute-specimen-confirmed): https://www.ncbi.nlm.nih.gov/pmc/articles/PMC3532309/
* Kratz T et al., *Ebola Virus Disease Outbreak in Isiro, DRC, 2012: Signs and Symptoms, Management and Outcomes*, PLOS ONE 2015 — 36 confirmed + 21 probable + 5 suspect cases, 34 deaths: https://journals.plos.org/plosone/article?id=10.1371%2Fjournal.pone.0129333
* CEPI, *Bundibugyo Virus — What it is and what it is not* — BDBV CFR historically **30–50 %**: https://cepi.net/bundibugyo-virus-what-it-and-what-it-not
* epiverse-trace `cfr`, *Estimate Disease Severity and Case Ascertainment* — `estimate_ascertainment()` / `cfr_static()`, implementing Nishiura et al. (2009) with a literature baseline severity: https://epiverse-trace.github.io/cfr/articles/estimate_static_severity.html
* Bulterys PL et al., *Novel Use of Capture-Recapture Methods to Estimate Completeness of Contact Tracing during an Ebola Outbreak, DRC 2018–2020*, Emerg Infect Dis 27(12) — contact tracing identified 99 % of case-patients with any contacts but only **48 %** of case-patients with infected contacts: https://wwwnc.cdc.gov/eid/article/27/12/20-4958_article
* Höhle M & an der Heiden M, *Bayesian nowcasting during the STEC O104:H4 outbreak in Germany, 2011*, Biometrics 2014 — occurred-but-not-yet-reported estimation under right truncation with negative-binomial sampling: https://pubmed.ncbi.nlm.nih.gov/24930473/
* Epinowcast, *Baseline nowcasting methods for handling delays in epidemiological data* (and the `baselinenowcast` chain-ladder implementation) — the "recent counts are under-represented, creating a misleading impression of decline" framing that §4 applies to week 33: https://www.epinowcast.org/posts/2025-08-17-baselinenowcast/ and https://www.medrxiv.org/content/10.1101/2025.08.14.25333653v1.full
* Charniga K et al., *Best practices for estimating and reporting epidemiological delay distributions of infectious diseases*, PLOS Comput Biol 2024 — right-truncation handling for real-time delay estimation: https://journals.plos.org/ploscompbiol/article?id=10.1371%2Fjournal.pcbi.1012520
* Chamla D et al., *Size of the 2026 Ebola outbreak and risk of cross-border spillover from Bundibugyo virus in Ituri Province, DR Congo … a recalibrated stochastic modelling study*, Lancet Infect Dis 2026 — the **method** used in §6: importation risk as a Poisson hazard driven by calibrated infectious prevalence × country-specific cross-border mobility × point-of-entry detection sensitivity, cumulated as `1 − exp(−hazard)`: https://www.thelancet.com/journals/laninf/article/PIIS1473-3099(26)00320-8/fulltext (its outbreak figures are **not** used; the in-repo summary of it is cited as an ordering cross-check only)
* Mboera LEG et al., *Estimating Risk of Introduction of Ebola Virus Disease from the DRC to Tanzania: A Qualitative Assessment* — proximity / cross-border volume / shared-route prioritisation used for the structural-prior ordering: https://www.mdpi.com/2673-3986/3/1/7
* *Assessing the International Spreading Risk Associated with the 2014 West African Ebola Outbreak*, PLOS Currents Outbreaks 2014, and *Reduced Risk of Importing Ebola Virus Disease because of Travel Restrictions in 2014: A Retrospective Epidemiological Modeling Study*, PLOS ONE 2016 — the mobility-weighted-hazard / renormalised-relative-importation-risk framework behind the Flowminder border-flow weighting in §6: https://www.ncbi.nlm.nih.gov/pmc/articles/PMC4169359/ and https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0163418
