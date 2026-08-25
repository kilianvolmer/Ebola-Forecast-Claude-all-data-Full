# Cross-border spillover forecast — BDBV 2026 — forecast_date 2026-08-25

**Output CSV:** `/home/user/Ebola-Forecast-Claude-all-data-Full/forecasts/spread/2026-08-25_full.csv`
**Model script:** `/home/user/Ebola-Forecast-Claude-all-data-Full/reasoning/2026-08-25_spread-forecast-full_model.py`

- `forecast_date` = **2026-08-25** (run context)
- `anchor_date` = **2026-08-22** — INSP situation report N°0100, reporting day 22 Aug 2026
  (**5,514** cumulative confirmed / **2,642** confirmed deaths, CFR 47.9%). §3.1.
- `source_countries` = **DRC** (Uganda's outbreak was declared over on 28 July 2026 and
  WHO's newest weekly and Africa CDC's newest brief both name the DRC as the only active
  outbreak setting — §2.1)
- Horizons `+1..+4` = **2026-08-30, 2026-09-06, 2026-09-13, 2026-09-20** (Sundays;
  `days_from_anchor` 8 / 15 / 22 / 29)
- 10 neighbours × 2 events × 4 horizons + 8 `ANY_NEIGHBOUR` rows = **88 rows**

This document forecasts **spillover risk to neighbours only**. It contains no forecast for
the DRC itself, and the DRC never appears as a `neighbour_country`.

---

## 0. Headline

| Neighbour | `imported_case` +1 / +2 / +3 / +4 | `local_transmission` +1 / +2 / +3 / +4 | +4 last week |
|---|---|---|---|
| **Uganda** | 0.08 / 0.16 / 0.23 / **0.29** | 0.01 / 0.01 / 0.02 / 0.03 | 0.35 |
| **South Sudan** | 0.03 / 0.05 / 0.08 / **0.11** | 0.01 / 0.01 / 0.01 / 0.02 | 0.12 |
| **Rwanda** | 0.01 / 0.02 / 0.04 / **0.05** | 0.01 / 0.01 / 0.01 / 0.01 | 0.05 |
| **Kenya** | 0.01 / 0.02 / 0.03 / **0.04** | 0.01 / 0.01 / 0.01 / 0.01 | 0.05 |
| **Central African Republic** | 0.01 / 0.01 / 0.01 / **0.02** | 0.01 / 0.01 / 0.01 / 0.01 | 0.01 |
| **Republic of the Congo** | 0.01 / 0.01 / 0.01 / **0.02** | 0.01 / 0.01 / 0.01 / 0.01 | 0.02 |
| **Tanzania** | 0.01 / 0.01 / 0.01 / **0.01** | 0.01 / 0.01 / 0.01 / 0.01 | 0.02 |
| **Burundi / Zambia / Angola** | 0.01 at every horizon | 0.01 at every horizon | 0.01 |
| **ANY_NEIGHBOUR** | 0.14 / 0.26 / 0.37 / **0.46** | 0.01 / 0.01 / 0.04 / 0.06 | 0.52 / 0.07 |

The aggregate fell while the geographic footprint grew. Three separable causes, in order of
size: (i) a **ninth consecutive week with no detected importation anywhere in the region**,
which is the calibration target and pulled the absolute scale down 11%; (ii) the **first
week-on-week fall in DRC confirmed incidence** of the outbreak (651 → 569/wk), which turned
the forward level scaling from ×1.131 to ×0.967; (iii) nothing else — every prior except two
is unchanged. Working the other way, the *composition* of the risk moved sharply toward the
border: **Mutwanga**, the DRC health zone on the Mpondwe crossing, became affected on
21 August, **Ariwara** came out of silence on 17 August, **Viadana** (Bas Uélé) on
18 August, and WHO added the **Central African Republic** to its top importation tier on
16 August. CAR is the one neighbour whose probability rose.

---

## 1. Evidence base

### 1.1 In-repo (primary — every epidemiological figure below traces here)

| File | What was taken from it |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | National cumulative confirmed cases 2026-05-14 → 2026-08-22. The five values the model asserts: 1,048 (2026-06-21, Uganda's last confirmed case = calibration base), 3,748 (2026-08-01, start of the anchor 21-day window), 4,945 (2026-08-15, last week's anchor), and the 2026-08-21/22 rows whose **column swap** is reconciled in §3.1. |
| `data/processed/DRC_numerical_data_daily_metadata.json` | `insp_fallback` for 2026-08-22: values 2642 / 1200, `national_cumulative_confirmed_deaths` listed among `missing_columns`, `post_url` `https://insp.cd/sitrep-n0100-mvebdb-22-08-2026/`, `pdf_url` `https://insp.cd/wp-content/uploads/2026/08/100.pdf`, report number 100. This is what identifies the swap. |
| `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda case series to 2026-07-28: cumulative 20 confirmed, **last new confirmed case 2026-06-21**, then 37 consecutive zero days to the dashboard cut-off. The zero is the calibration observation. |
| `data/processed/uganda/numerical_data_uganda_numerical_values.csv` | Uganda as of 2026-07-28: 20 confirmed, **15 imported / 5 local**, 2 deaths, 18 recoveries, **0 current admissions, 0 active contacts**, 831 contacts listed and all completed, 3,525 tested, 5,465 travellers screened, 2,105 inbound / 1,714 outbound. |
| `data/processed/uganda/numerical_data_uganda_metadata.json` | `dashboard_as_of_date` 2026-07-28 — **28 days stale** at `forecast_date`. |
| `data/spread-summaries/spread_summary.json` | The DRC country record's INSP N°094–N°0100 daily narratives (anchor 5,514 / 2,642); **WHO weekly external situation report 14, data as of 2026-08-16** (§3.2); the provincial cumulative series used to build the 21-day profile (§3.3); the per-zone INSP daily breakdowns used for the composition; Uganda's `status = "ended"` record; and the three newly affected/reactivated zones of the week — **Viadana** (Bas Uélé, 18 Aug), **Mutwanga** (North Kivu, 21 Aug) and **Ariwara** returning from silent to active (17 Aug). |
| `data/context-summaries/context_summary.json` | **#49 and #193 — WHO's 16 August risk assessment naming "Uganda, South Sudan and the Central African Republic" at particularly high risk of importation, the single most consequential new item this week (§4);** #22 the WHO preparedness/prioritisation framework updated 16 Aug (eight countries with repeat readiness assessments); #76 traveller volumes at points of entry and control day by day to 20 Aug; #33 the alerts and intercepted bodies at those points; #150 Haut-Uélé surveillance to 22 Aug; #156 Tshopo to 18 Aug; #186 Bas-Uélé to 22 Aug; #18 national contact follow-up to 22 Aug; #180 Africa CDC's contact-identification correction; #194 the pillar-reporting gaps to 22 Aug; #111 South Sudan, #159 Kenya, #161 Bas-Uélé readiness. |
| `data/npi-summaries/npi_summary.json` | **#13** point-of-entry/point-of-control activation, screening, alerts and refusals day by day to 22 Aug (the `CHI` evidence in §4); #21 WHO/Africa CDC travel-and-border guidance ("screening and public health measures reinforced at airports, high-risk border crossings, **major ports** and internal transit routes", 16 Aug); #14 Uganda contact follow-up to 16 Aug. |
| `data/web_research/flexible_summary.json` | #5 the Lancet Infect Dis stochastic SEIRD cross-border importation probabilities; **#50 and #95 — the second IHR Emergency Committee meeting held 18 August 2026 with updated Temporary Recommendations published 24 August 2026** (PHEIC maintained; new inland-waterway surveillance and vessel-monitoring provisions, enhanced border-coordination mechanisms, 24/7 roadside health checkpoints; **monthly reporting by the DRC and quarterly reporting by "the nine neighbouring/at-risk States Parties"**); **#124 the Bangui cross-border consultation of 14–15 August**; **#125 the 'Fleuve Congo Sans Ebola' river initiative launched 20 August**; **#128 IOM Multi-Country SitRep No. 14 (posted 21 August): IASC system-wide scale-up, the Priority 1a/1b/2 country tiering, and the statement that Bas-Uélé's spread and rising Haut-Uélé cases raise cross-border risk toward South Sudan and CAR**; #39 the continental importation-risk and readiness ranking; #103 the 2018–2020 historical benchmark and WHO's 100-day statement of 24 August; #22 BDBV natural history; #49 the US CDC inter-case interval; #83 Flowminder's Kisangani connectivity; #16 airline gateways; #78 IOM's multi-country footprint; #113 the September school-reopening introduction-pressure preprint; #88 the incidence-weighted force-of-infection hazard model. |
| `data/web_research/other_findings_summary.json` | **#36 — the attacks of 17–19 August, including a Ugandan Red Cross convoy attacked in Ituri on 17 August and two ambulances burned at Aru near the Ugandan border;** #25 the Kinshasa river alert (resolved negative, permanent inspection post); #30 the unresolved Israeli alert of 11 August; #10 the discrepancy over the basis of Uganda's 42-day declaration; #3 the Uganda border-closure trade impact. |
| `data/web_research/effectiveness_summary.json` | #16 point-of-entry screening scale-up and the permanent Congo-River inspection post; #42 Uganda's 31 border entry points and Passenger Locator Forms; #9 containment of the Ugandan chain and Africa CDC's >40 contacts per patient in Uganda against ~10 in DRC; #29 the Aru case-free run (superseded by INSP — §3.4). |
| `data/web_research/acceptance_summary.json` | #38 the mid-August wave of attacks on response teams; #10 non-compliance with the Mpondwe-Lhubiriha border-market closure; #18 trust in Uganda's health ministry after the declaration. |
| `data/raw/bdbv2026_mobility_data/data/cross-border-movements/processed/cross_border__poe_passengers__static.csv` | **Observed** mean daily passengers at the seven DRC→Uganda points of entry (4,357/day total) by DRC health zone. The script asserts these against `GATES["Uganda"]`. |
| `data/raw/bdbv2026_mobility_data/data/osrm/processed/osrm__travel_time__static.matrix.csv` | 519 × 519 OSRM road **travel-time** matrix (minutes), `retrieved_on 2026-03-17` — the effective-distance layer. All 56 zone names used this run were verified present, including the two new ones, **Mutwanga** and **Viadana**. |
| `data/raw/bdbv2026_mobility_data/README_bdbv2026_mobility_data.md` | Dataset provenance, units, missing-value conventions and caveats. |
| `forecasts/underreporting/2026-07-28 … 2026-08-25_full.csv` (siblings) | The DRC case reporting-rate trajectory across the calibration window: 0.382 (25 Jul), 0.434 (2 Aug), 0.440 (8 Aug), 0.439 (15 Aug), **0.420 (22 Aug)**. Mean 0.423 against the anchor's 0.420 → the ascertainment correction is ×1.007 and the level effect **cancels** (§6). |
| `forecasts/numbers/2026-08-18_full.csv` | Prior-anchor sibling case forecast, used only as the upside reference in §6. No same-anchor numbers forecast exists yet at the time of this run. |
| `reasoning/2026-08-18_spread-forecast-full.md`, `forecasts/spread/2026-08-18_full.csv` | Prior run, used as a **prior only** — see §8 for what changed and why. |

Three mobility layers were again deliberately **not** used as risk drivers, on the README's
own caveats: `data/IDP` (coverage ends 2025-12-22, before the outbreak);
`data/flowminder_short_trips` (origin rows are duplicated cohort aggregates, not an OD
matrix); and the March 2026 Flowminder inflow/outflow pair (byte-identical, so unusable for
direction). The April 2026 Flowminder OD matrix is DRC-internal only and cannot score
cross-border coupling.

### 1.2 Web (method and historical precedent only — no current-outbreak figures taken online)

| Source | Used for |
|---|---|
| Klamser PP, Zachariae A, Maier BF, Baranov O, Jongen C, Schlosser F, Brockmann D, *Inferring country-specific import risk of diseases from the world air transportation network*, **PLOS Comput Biol 20(1):e1011775 (2024)**, `https://doi.org/10.1371/journal.pcbi.1011775` (fetched 2026-08-25) | The **effective-distance import-risk framework**: `d_eff = d0 − ln(P_ij)` with `P_ij = F_ij/F_j`, and its **exit probability at a node**, `q_i = N(i) / [N(i) + Σ N(downstream nodes of i on the shortest-path tree)]`. `D_g` in §4 is the travel-time-weighted analogue of that denominator. **Citation corrected this run:** the 2026-08-18 run attributed e1011775 to "Iannelli, Koher, Brockmann et al."; that is the author list of the earlier *Effective distances for epidemics spreading on complex networks* (Phys Rev E, 2017) on which the 2024 paper builds. Verified against the journal page. |
| Althaus CL, *Ebola superspreading*, Lancet Infect Dis 2015;15(5):507–508, `https://www.thelancet.com/journals/laninf/article/PIIS1473-3099(15)70135-0/fulltext` (verified 2026-08-25) | The Ebola-specific offspring-distribution dispersion parameter **k = 0.18 (95% CI 0.10–0.26)**, fitted to 152 individuals in Guinea. Sets the `q_j` interval. |
| Toth DJA, Gundlapalli AV, Khader K, Pettey WBP, Rubin MA, Adler FR, Samore MH, *Estimates of Outbreak Risk from New Introductions of Ebola with Immediate and Delayed Transmission Control*, **Emerg Infect Dis 21(8):1402–1408 (Aug 2015)**, `https://wwwnc.cdc.gov/eid/article/21/8/15-0170_article` (verified 2026-08-25) | The R values used with Althaus's k: **R₀ = 2.9–3.0** for an unrecognised traveller, **R_c = 0.3** under immediate control. |
| **Rugarabamu S, George J, Mbanzulu KM, Mwanyika GO, Misinzo G, Mboera LEG, *Estimating Risk of Introduction of Ebola Virus Disease from the Democratic Republic of Congo to Tanzania: A Qualitative Assessment*, Epidemiologia 2022;3(1):68–80, `https://doi.org/10.3390/epidemiologia3010007` (fetched 2026-08-25)** | **New this run.** A pathway-level assessment for one of the neighbours here. Land, air and boat/lake pathways were **all** rated high probability; the **land border crossing** was the most frequently used means of travel and the most likely pathway; **lake/boat travellers were about twice air volume**; >15,000 arrivals from DRC in 2018; and **12 of 20 Kigoma ports were unofficial with minimal screening**, with laboratory capacity unable to detect infections in the required time. Used both as external support for keeping Tanzania strictly above zero, and — because that "high" rating produced **no confirmed exportation to Tanzania at all** during the 2018–2020 Nord-Kivu outbreak — as a caution that qualitative high ratings do not translate into events. |
| Ebola outbreak in DRC and Uganda, ECDC, `https://www.ecdc.europa.eu/en/ebola-outbreak-democratic-republic-congo-and-uganda`; CDC MMWR 68(50), `https://www.cdc.gov/mmwr/volumes/68/wr/mm6850a3.htm` | **Historical spillover precedent**: the 2018–2020 DRC Nord-Kivu outbreak (~3,470 cases) on the same border produced only **4 confirmed exported cases into Uganda** in ~23 months (≈0.04 detected exportation events/week) and **zero** into Rwanda, Burundi, South Sudan or Tanzania. The low-end reality check in §6. |

Method figures brought from the web are cited at the point of use; **no current-outbreak
count, date or status in this document comes from the web.** The
`epistorm.github.io/EBV2026` spread-risk pages that surfaced in search were again **not
opened**, precisely because they carry current-outbreak figures.

---

## 2. Frame — source set, neighbour set, exclusions

### 2.1 Uganda is a target, not a source

The task frame names DRC **and Uganda** as affected, with an explicit instruction to adjust
the set if it changes. It has changed, and the change has now held for a fourth consecutive
run:

1. `spread_summary.json` (Uganda country record): `status` = **`"ended"`**, last confirmed
   case **2026-06-21**; Uganda's Ministry of Health declared the outbreak over on
   **28 July 2026**.
2. **WHO's weekly external situation report 14 (data as of 16 August 2026)** and **Africa
   CDC's executive situation brief No. 91 (reporting date 16 August 2026)** both describe
   the **DRC as the only active outbreak setting**.
3. `context_summary.json` #21 — WHO, 16 August 2026: Uganda had recorded **31 consecutive
   days without a new confirmed case** since the discharge of its last patient on 16 July,
   with all identified contacts having completed follow-up and no further cases detected.
4. Uganda's own dashboard: 0 current admissions, 0 active contacts, 831/831 contacts
   completed 21-day follow-up.

Therefore:

- **`source_countries` = `DRC`** — the only country with an ongoing outbreak.
- **Uganda is a forecast target.** Any further confirmed case there is a *re-introduction*,
  which is exactly the `imported_case` event. Dropping it would remove the single
  highest-risk country in the region — the one WHO still names first in its
  particularly-high-risk-of-importation tier on 16 August.

### 2.2 Neighbour set (10 countries)

The union of DRC's and Uganda's land-border neighbours minus the **affected** set (now DRC
alone) — static border geography, used only to enumerate the set:

**Uganda, South Sudan, Rwanda, Burundi, Central African Republic, Republic of the Congo,
Tanzania, Zambia, Angola** — plus **Kenya**.

Independent corroboration of the nine-land-neighbour core: the IHR Emergency Committee's
updated Temporary Recommendations, published **24 August 2026**, set a reporting cadence of
"monthly reporting to WHO by the DRC and **quarterly reporting by the nine
neighbouring/at-risk States Parties**" (flexible_summary #50, #95) — the same nine.

**Kenya is retained although it has no DRC land border.** It is a second-order neighbour via
the Uganda transit corridor: the Goli–Mahagi–Bunia road links Ituri to Uganda **and Kenya**
with prevalent informal trade (SSHAP, flexible #9); WHO places Kenya in **Priority 2** and
IOM's tiering in the same Priority 2 group (#128); WHO assessed Kenyan isolation units and
finalised SOPs on 12 July 2026 "to strengthen readiness for a potential importation event"
and Kenya has since completed a repeat readiness assessment; Kenya appears among the
high-risk destinations in the continental ranking (#39), among the higher-probability
airline gateways (#16) and in IOM's 11-country mobility footprint (#78). It was in all four
prior runs' neighbour sets, so retaining it preserves comparability. Its coupling is modelled
as attenuated Uganda land transit plus the largest hub term after Uganda — **and its
inclusion is flagged as a structural prior** (§9).

### 2.3 Exclusions

- **France** (imported case 2026-06-24; recovered, discharged 4 Jul, no secondary
  transmission), **Germany** (two medevacs: a US health worker transferred 18 May 2026 and
  discharged from Charité on 6 June; a US humanitarian logistics worker from Bunia evacuated
  to Frankfurt on 13 July), **Czechia** (one US-national contact transferred), the
  **United Kingdom** (asymptomatic precautionary evacuation, 21 July) and the still
  **unresolved Israeli alert of 11 August**: isolated imported cases, medical evacuations or
  unresolved alerts with **no border adjacency** — excluded by definition (ECDC CDTR week 33,
  in-repo flexible #106; other_findings #30). All are used as *evidence* for `q_j` in §4:
  none has produced a secondary case.
- **Ethiopia, South Africa, Nigeria** and the rest of the continental high-risk list (#39):
  no DRC land border and, unlike Kenya, no documented direct overland corridor from the
  affected provinces. Excluded.
- **Kinshasa, Bas Uélé, Tshopo and other DRC provinces**: internal, not neighbour countries.
  Used as leading indicators (§7).

---

## 3. Anchor and the state of the source epidemic

### 3.1 Anchor, and the CSV column swap

`DRC_numerical_data_daily.csv` carries, on the row labelled **2026-08-22**,
`national_cumulative_confirmed_cases` = **2642** and `national_cumulative_recovered_cases`
= 1200. That is **not** the case cumulative. The metadata's `insp_fallback` block records the
same two values for 2026-08-22, lists `national_cumulative_confirmed_deaths` among its
`missing_columns`, and points at `https://insp.cd/sitrep-n0100-mvebdb-22-08-2026/` (report
100) — i.e. the fallback grid parser put the **death** cumulative into the case column.
`spread_summary.json` quotes INSP N°0100 for the reporting day of 22 August 2026 as
**5,514 cumulative confirmed cases and 2,642 confirmed deaths (CFR 47.9%)**.

Two independent checks confirm 5,514:

- The **six provincial cumulatives of the same report sum exactly**:
  Ituri 4,607 + North Kivu 714 + Haut-Uélé 173 + Tshopo 15 + South Kivu 3 + Bas Uélé 2 =
  **5,514**. The script asserts this.
- The **preceding day shows the identical swap and reconciles**: the 2026-08-21 row carries
  cases 2606 / recovered 5458, against INSP N°099's 5,458 confirmed / 2,606 deaths.

Anchor = **2026-08-22**. Other data-quality flags, all handled explicitly and none used as an
input: rows 2026-08-12/13/14 carry the death cumulative in the `recovered` column; the row
labelled 2026-08-06 is a mis-parsed grid of 24-hour increments (metadata
`insp_gap_fallbacks`); the row labelled 2026-08-08 carries 4,209, which is the 7 August
reporting-day figure.

### 3.2 State of the epidemic at the anchor

| Quantity (all in-repo) | Value |
|---|---|
| Anchor | INSP SitRep **N°0100**, reporting day **2026-08-22** |
| Cumulative confirmed cases / deaths | **5,514 / 2,642** (CFR 47.9%) |
| New confirmations on the anchor day | **55** (Ituri 35, North Kivu 16, Haut-Uélé 4; Tshopo, South Kivu and Bas Uélé nil) |
| Weekly confirmed incidence | **569/wk** (4,945 on 15 Aug → 5,514 on 22 Aug), **down 13% from 651/wk** — the first week-on-week fall of the outbreak. WHO's own count for the 7 days to 16 August is 564. Daily new cases 16–22 Aug: 76, 84, 103, 81, 85, 83, 55 |
| Confirmed cases in the 21 days to the anchor | **1,766** (5,514 − 3,748 on 1 Aug), against 1,745 in the window to 15 Aug — **+1.2%, essentially flat**. WHO SitRep 14's own 21-day count for 27 Jul – 16 Aug is 1,759, **+7.4%** on the preceding period |
| Affected provinces / health zones | **6 provinces, 57 of 151 health zones** (Ituri 28/36, North Kivu **13/34**, Haut-Uélé 6/13, Tshopo 7/23, South Kivu 1/34, Bas Uélé **2/11**), 246 of 3,104 health areas. WHO records **47 of 55** health zones with active transmission (a case in the last 21 days) at 16 August |
| Newly affected / reactivated in the week | **Viadana** (Bas Uélé, 18 Aug — the province's second zone); **Mutwanga** (North Kivu, 21 Aug — the DRC zone on the Mpondwe crossing); **Ariwara** returned from **silent to active** on 17 Aug after 28 days; **Oicha** confirmed 17 Aug, its first since 19 July; **Rimba** 19 Aug, its first since 30 July |
| Newly silent | **Adja** (27 days at the anchor), **Rungu** (29), **Boga** (32); WHO names 8 zones with no case in 21 days at 16 Aug — Adja, Ariwara, Boga, Kambala (Ituri), Goma (NK), Rungu (HU), Lubunga (Tshopo), Miti-Murhesa (SK) — but **INSP superseded the Ariwara entry with a confirmation on 17 August** |
| WHO overall risk (SitRep 14, data as of 16 Aug) | Largest BDBV outbreak ever recorded and **second-largest Ebola outbreak on record**; **"transmission has not entered a clear declining phase"**; risk of further geographic spread **within** the DRC **very high**; risk of **cross-border spread elevated**; **"Uganda, South Sudan and the Central African Republic remaining at particularly high risk of importation"** |
| Governance | The **second IHR Emergency Committee meeting was held on 18 August 2026** and the Director-General's **updated Temporary Recommendations were published on 24 August 2026** — the **PHEIC was maintained**, with new sections on social measures, mass gatherings and domestic mobility (24/7 roadside health checkpoints, safe school-opening measures), **new inland-waterway surveillance and vessel-monitoring provisions**, and **enhanced border-coordination mechanisms** |
| Benchmark | WHO's 100-day statement (24 Aug 2026): a daily average of about **90 confirmed cases** over the first three months, markedly higher than 2014–16 West Africa or 2018–20 DRC over the same period |

**WHO's named cross-border corridors** (unchanged): the **Ariwara–Aru–Mahagi corridor**
towards Uganda's West Nile region *and onward to Eastern Equatoria State, South Sudan*;
**Bunia–Nizi–Mahagi**; **Bunia–Tchomia (Lake Albert)**; and **Beni–Kasindi**. Internally:
Butembo–Beni–Goma, Bunia–Komanda–Mambasa–Nia-Nia–Kisangani, Bunia–Mongbwalu–Wamba–Isiro.

**The five signals that drive this week's forecast.**

1. **The epidemic turned down for the first time — but only just, and only in the level.**
   569/wk against 651/wk, while the 21-day total is flat (+1.2%) and WHO's own 21-day count
   is *up* 7.4% and says transmission "has not entered a clear declining phase". The forward
   level scaling therefore moves from ×1.131 to **×0.967**, and the forward/calibration
   activity ratio from 1.33 to **1.13**. This is the single largest downward mover after the
   extra zero week.
2. **Transmission reached the Uganda border zone itself.** **Mutwanga** — the DRC health zone
   at the **Mutwanga/Mpondwe** crossing, the **second-highest-volume observed point of entry
   at 1,047 mean daily passengers** — recorded its first confirmed case on 21 August, a
   community death confirmed by post-mortem swab. **Tchomia** (Lake Albert, facing Ntoroko)
   confirmed on four of the last five days including the anchor day; **Mabalako** on the
   anchor day; **Kyondo** on 21 August; **Oicha** on 17 August; **Ariwara** on 17 August,
   ending 28 days of silence and restoring a zero-travel-time, 448-passengers/day West Nile
   gateway. North Kivu's share of 21-day national incidence rose 16.6% → **17.8%**, and WHO
   records Katwa **+71.6%** and Beni **+226.7%** period-on-period, with case fatality of
   85.6% in Butembo, 75.8% in Beni and 68.1% in Katwa — i.e. very late detection.
3. **WHO added the Central African Republic to its top importation tier.** On 16 August WHO
   assessed "Uganda, South Sudan **and the Central African Republic**" as "remaining at
   particularly high risk of importation given their proximity, established cross-border
   population movements and connectivity along major mobility corridors". IOM's Multi-Country
   SitRep No. 14 (21 August) independently records the spread into Bas-Uélé and rising
   Haut-Uélé cases "as raising cross-border risk toward South Sudan and the Central African
   Republic". On the ground, **Viadana** became Bas Uélé's second affected health zone on
   18 August, and the CAR side hosted the **Bangui cross-border consultation of 14–15 August**
   (CAR, DRC, RoC, South Sudan, Uganda, with CEMAC) and has deployed a **mobile laboratory at
   Obo**, near its borders with the DRC and South Sudan.
4. **The river corridor became an official priority.** On **20 August** the DRC Government
   launched **'Fleuve Congo Sans Ebola'**, a **US$9 million** emergency multisectoral
   initiative to secure the Kisangani–Kinshasa corridor with WHO, IOM, UNICEF and WFP, more
   than ten ministries and fourteen public institutions — triggered by "the risk of spread
   along the river following 10 reported cases in Kisangani", and with stated aims that
   include reducing "transmission risk toward **the Republic of the Congo and the Central
   African Republic**". It creates isolation and care capacity at Kisangani, Mbandaka,
   Kwamouth and Kinshasa, a quarantine arrangement for floating units, and a network of
   **floating mobile laboratories** able to test on the river. The IHR Emergency Committee's
   24 August recommendations add inland-waterway surveillance and vessel monitoring; IOM is
   prioritising point-of-entry monitoring along the Congo River.
5. **The border filter widened but its weakest links are unchanged and violence rose.**
   Point-of-control activation recovered from 87.9% (94/107) on 16 August to **100% on
   20 August and 98.1% on 21 August**, and Tshopo rose from 7/20 (35%) to **17/22 (77%)**;
   Bas Uélé resumed transmitting alert data on 16 August and Tshopo on 17 August. But
   **Haut-Uélé remains the weakest border filter in the country** — only 11 of 38 priority
   points of entry activated (28.9%) on 17 August, no point-of-entry data at all on 19–20
   August, reporting completeness 45% (5 of 11) on 22 August, and **five points of control on
   strike for want of remuneration** on 21–22 August. Only **one of Ituri's eleven strategic
   points** functioned without interruption on 20–22 August, and **2,820 travellers (3%)
   refused screening in North Kivu** on 22 August. Meanwhile **traveller volumes through the
   monitored points nearly doubled** in the week to 16 August (106,546 → **208,687**,
   **+95.9%**, WHO's own reading: "intensifying movement through the monitored crossings")
   and stayed at 246,000–319,000 per day through the anchor — while yielding only **three
   alerts nationally on 22 August**.

**Aggravating context (in-repo).** Attacks on the response escalated sharply in the week:
a **Ugandan Red Cross convoy was attacked in Ituri on 17 August** (one person seriously
injured, two ambulances stoned and vandalised), **two ambulances were burned at Aru near the
Ugandan border**, two volunteers were injured attempting a burial in Haut-Uélé on 18 August,
and three volunteers were attacked in Beni on 19 August; the Red Cross reports nine
volunteers injured. On 4 August the body of a Sudanese national in transit from Ombayi
(Ariwara) **towards Uganda for burial** was validated but **not swabbed**; on 18 August two
bodies were intercepted on the Watsa road in Aru health zone and only one could be swabbed.
Handling of corpses carried an adjusted odds ratio of **3.83** in the 2007–08 Uganda BDBV
outbreak (flexible #22). Africa CDC's contact-identification correction still stands: about
eight contacts listed per case against a target of 40–60, i.e. a true contact-tracing rate of
**17.7–26.5%** of expected on 12–13 August (improved from 12–18% on 10 August).

**Mitigating context.** Contacts listed rose from 16,862 (10 Aug) to **23,492 (21 Aug)** and
national follow-up held at 83–86% through the week. The PHEIC review concluded on 18 August
with strengthened border and waterway recommendations rather than a de-escalation. Eight
high-priority countries have now completed **repeat readiness assessments** — Angola, the
**Central African Republic**, South Sudan, Tanzania, Kenya, the **Republic of the Congo**,
Rwanda and Zambia — and regional preparedness deployments continue in Burundi, CAR, DRC and
South Sudan.

### 3.3 The 21-day zone profile — no residual approximation this week

Provincial 21-day totals are built **directly from INSP provincial cumulatives** in
`spread_summary.json`, and this week they reconcile exactly:

| Province | cum. 1 Aug (N°079) | cum. 22 Aug (N°0100) | 21-day (2–22 Aug) | share | WHO SitRep 14 21-day (27 Jul–16 Aug) |
|---|---|---|---|---|---|
| Ituri | 3,278 | 4,607 | **1,329** | 75.3% | 1,356 (77.1%), **−4.8%** |
| North Kivu | 400 | 714 | **314** | 17.8% | 293 (16.7%), **+72.4%** |
| Haut-Uélé | 60 | 173 | **113** | 6.4% | 100 (5.7%), **+156.4%** |
| Tshopo | 7 | 15 | **8** | 0.5% | 9 (0.5%), +80.0% |
| Bas Uélé | 0 | 2 | **2** | 0.1% | 1 |
| South Kivu | 3 | 3 | **0** | 0.0% | 0 |
| **Total** | **3,748** | **5,514** | **1,766** | | 1,759 |

The six provincial differences sum to **1,766**, exactly the national 5,514 − 3,748. Unlike
the 2026-08-18 run there is **no residual approximation and no rescaling** in the provincial
layer.

Within-province **composition** is built from **INSP zone-level daily breakdowns alone**.
WHO SitRep 14 publishes provincial 21-day totals and names the fastest-rising zones
(Katwa +63, Beni +34, Wamba +31, Isiro +18) but no per-zone 21-day count table, and WHO
SitRep 12's table now overlaps this window by a single day — so the blended construction used
last week is dropped. Coverage of the window by INSP per-zone data:

- **Ituri 669 of 1,329 cases (50.3%)** — the eleven reporting days carrying a complete
  per-zone split (2, 3, 4, 5, 12, 13, 15, 19, 20, 21, 22 Aug = 656 cases) plus the
  confirmations individually recorded in the zone records on days without a split (Aru 9 Aug;
  Tchomia 9 Aug ×2 and 18 Aug; Gety 14 Aug ×2 and 17 Aug; Aungba 14 Aug; Damas 14 Aug ×2 and
  16 Aug ×2; Ariwara 17 Aug). The 6, 7, 8, 10, 11, 14, 16, 17 and 18 August residual is
  deliberately **not** allocated.
- **North Kivu 176 of 314 (56.1%)**, **Haut-Uélé 90 of 113 (79.6%)**, **Tshopo 8 of 8** and
  **Bas Uélé 2 of 2** (full enumeration).

Resulting top zones (rescaled to the provincial totals): **Bunia 379 · Rwampara 240 ·
Nizi 222 · Katwa 168 · Bambu 81 · Mangala 75 · Nia-Nia 74 · Isiro 56 · Lita 52 · Beni 48 ·
Mongbwalu 42 · Butembo 39 · Wamba 39 · Fataki 38**. Border-belt weights:
**Tchomia 21.9 · Gety 7.9 · Aungba 6.0 · Aru 4.0 · Ariwara 2.0 · Logo 2.0 · Mutwanga 1.8 ·
Mahagi 0 · Adja 0 · Boga 0**; **Beni 48.2 · Kyondo 5.4 · Mabalako 3.6 · Oicha 1.8**;
**Isiro 56.5 · Wamba 38.9 · Gombari 2.5**; **Makiso-Kisangani 3.6**; **Buta 1.0 ·
Viadana 1.0**.

Days since last confirmed case at the anchor, for the zones that matter here: Tchomia 0,
Beni 0, Mabalako 0, Isiro 0, Katwa 0, Butembo 0; Mutwanga 1, Kyondo 1; Aungba 2, Wamba 2,
Gombari 2, Boma Mangbetu 2; Viadana 4; Ariwara 5, Gety 5, Oicha 5; Makiso-Kisangani 6,
Pawa 6; Tshopo HZ 9; Buta 10, Kabondo 10; **Aru 13**; Bafwasende 17; Logo 19; Lubero 20;
**Mahagi 26**; Adja 27 (silent); Rungu 29 (silent); Boga 32 (silent).

### 3.4 Source conflicts, reconciled

- **Ariwara.** WHO SitRep 14 (data as of 16 August) names Ariwara among the eight health
  zones with no confirmed case in the 21 days to 16 August. INSP N°095 records **1 new
  confirmed case in Ariwara on 17 August**, returning it from silent to active. The two are
  not in conflict on a matching date — WHO's cut-off precedes the case — and the later, more
  granular national source is used. Ariwara is treated as **active, 5 days since last case**.
- **Aru.** `effectiveness_summary.json` #29 (Radio Okapi, 11 August) reports a two-week
  case-free run in Aru on data to 7 August. INSP N°087 records a new confirmed case in Aru on
  **9 August**. Per the source-precedence rule, INSP is used: Aru's last confirmed case is
  **2026-08-09**, 13 days before the anchor.
- **Uganda's last-case date** differs by one day between sources (MoH dashboard 2026-06-21;
  Africa CDC "no new confirmed case since 22 June"). The dashboard is used; the difference
  changes no published probability.

---

## 4. Method — force-of-importation survival model

Full implementation and all parameter values:
`reasoning/2026-08-25_spread-forecast-full_model.py`.

For neighbour *j* the weekly hazard of a **first laboratory-confirmed importation** is

```
lambda_j = kappa * alpha_j * [ (1-phi) * L_j/L_UGA_cal  +  phi * (A_tot/A_tot_cal) * H_j/H_UGA ]
P_imported_j(+k) = 1 - (1 - lambda_j)^k
```

Both channels are normalised to their Uganda value at the calibration point, so `phi` is
literally "the share of Uganda's hazard carried by the long-range channel".

**Land channel — effective distance with catchment normalisation and an exit-control term.**

```
L_j = SUM_z chi_prov(z) * A_z * SUM_{g in gates_j} s_g * exp(-T(z,g)/tau) / D_g
D_g = SUM over all 519 DRC health zones z' of exp(-T(z',g)/tau)
```

- `A_z` = confirmed cases in health zone *z* in the 21 days to the anchor, built as in §3.3.
- `T(z,g)` = OSRM road travel time in minutes (in-repo matrix, `retrieved_on 2026-03-17`).
- `s_g` = gateway throughput. For **Uganda these are observed** mean daily passengers from
  the in-repo PoE file (Kamango/Busunga 1,308; **Mutwanga/Mpondwe 1,047**; Mahagi/Goli 593;
  Aru/Vurra 566; Ariwara/Odramacaku 448; Boga/Ntoroko 264; Binza/Busanza 131 — the script
  asserts these against the file; Tchomia's Lake Albert boat traffic at 150 is a prior). For
  every other neighbour `s_g` is a **structural prior** on the same passengers/day scale,
  **unchanged since the 2026-08-04 run** so that week-on-week movement is driven by
  epidemiology, not re-tuned priors.
- `D_g` implements the effective-distance model's exit logic. Klamser et al. define the exit
  probability at a node as `q_i = N(i) / [N(i) + Σ N(downstream nodes)]`; `D_g` is the
  travel-time-weighted analogue of that denominator, so a high-volume post in a dense road
  network (Goma–Gisenyi, Kinshasa–Brazzaville) offers only a small share of its traffic to a
  distant origin zone. Without `D_g` the model attributed almost as much coupling to Rwanda
  as to Uganda, contradicting WHO's corridor assessment.
- `chi_prov` = **exit-control multiplier**, revised this week on the point-of-entry evidence
  at the anchor: Ituri / North Kivu / South Kivu **1.00** (100% of planned points activated
  20–22 Aug); **Haut-Uélé 1.25 (unchanged)** — 11/38 priority points activated on 17 Aug, no
  point-of-entry data at all on 19–20 Aug, completeness 45% on 22 Aug, five points on strike,
  no alert data at all for 19 Aug, contact follow-up 56.6–77.9%; **Tshopo 1.15 → 1.05**
  (activation 7/20 → 17/22, alert data resumed 17 Aug, floating laboratories arriving under
  'Fleuve Congo Sans Ebola'); **Bas Uélé 1.35 → 1.25** (alert transmission resumed 16 Aug,
  but contact follow-up is still the country's weakest at 53.4% and point-of-entry reporting
  completeness is 42.1%). The *direction* is evidenced; the *magnitude* is a **structural
  prior**, deliberately modest because point-of-entry screening yields almost nothing
  anywhere — three alerts nationally out of 246,466 crossings on 22 August.
- `tau` = 450 minutes (≈ one long day's driving). Swept over 300/450/600/900 — §6.

**Hub channel.** `H_j` is a **structural prior** on the relative volume of long-range travel
out of the affected region into country *j*, normalised to Uganda = 1.00: Kenya 0.25,
Rwanda 0.18, **Republic of the Congo 0.16 (raised from 0.14)**, South Sudan 0.12,
Tanzania 0.10, Zambia 0.06, Angola 0.06, Burundi 0.05, CAR 0.03. Uganda dominates because
Kampala is the market and medical-referral destination for Ituri and North Kivu, and because
this is the channel that produced the 2026 Kampala cluster.

*The one change:* **Republic of the Congo 0.14 → 0.16.** The road kernel is the wrong
instrument for this neighbour — the real corridor is the Congo River, Kisangani downstream to
Kinshasa and across to Brazzaville — so the hub term is the only place the river appears, and
**four independent institutional signals raised the assessed size of that channel in the
week to the anchor, none of them present last week**: the launch of 'Fleuve Congo Sans Ebola'
on 20 August, whose *stated aims* include reducing "transmission risk toward the Republic of
the Congo and the Central African Republic"; WHO's 16 August judgement that the Kisangani
transport hub is "of particular concern ... potential for longer-distance dissemination
towards Kinshasa"; IOM's prioritisation of Congo-River points of entry; and the IHR Emergency
Committee's new inland-waterway surveillance and vessel-monitoring provisions of 24 August.
The mitigating half of the same evidence — the permanent inspection post 65 km upstream of
Kinshasa, floating laboratories, isolation hubs at four river cities — is prospective (the
initiative's own first intensive phase runs three months, mostly beyond this horizon) and its
*detection* component is carried by `alpha` instead. `phi` = 0.50 (structural prior; swept
0.3/0.5/0.7).

**Ascertainment.** `alpha_j` = P(an importation is detected *and* laboratory-confirmed inside
the horizon). Because the forecast event is a *detected* confirmed case, better surveillance
raises it. Structural prior anchored on the in-repo WHO readiness evidence: Uganda 1.15,
Rwanda 1.12, Kenya 1.12, Zambia 1.05, Tanzania 1.00, **Republic of the Congo 0.90 → 0.95**,
Angola 0.95, South Sudan 0.85, Burundi 0.80, **CAR 0.70 → 0.78**. The two increases follow
WHO's 16 August report that **repeat readiness assessments have now been completed by eight
high-priority countries**, CAR and the Republic of the Congo among them (six a fortnight
ago), plus CAR's **mobile laboratory at Obo** near the DRC/South Sudan borders and the
Republic of the Congo's access to the new river laboratory network. CAR remains the lowest of
the ten.

**Calibration of the single absolute scale `kappa`.** Uganda has detected **no importation
since its last confirmed case on 21 June 2026** — 62 days = **8.857 weeks** to the anchor —
while DRC confirmed incidence rose from 1,048 to 5,514. With 0 events the Jeffreys
Gamma(0.5, 8.857) posterior mean *window-average* weekly hazard is 0.5/8.857 = **0.05645/wk**
(0.0636 last week, **−11%**). `kappa` is solved so that `lambda_Uganda`, evaluated on a
reconstructed window-average profile, equals it. The reconstruction uses the zone set
affected by the window midpoint (23 July 2026) with anchor relative shares, rescaled to the
window-average 21-day incidence (5,514 − 1,048)/8.857 × 3 = **1,513**.

**Current-level forward scaling.** `A_z` is measured over the 21 days to the anchor, whose
mean weekly rate is 588.7/wk. The most recent weekly rate is (5,514 − 4,945)/7 = **569/wk**,
so the growth factor is **0.967** — below one for the first time in this forecast series
(1.131 last week). The forward/calibration activity ratio therefore falls from 1.33 to
**1.13**. The unscaled variant and an upside variant at the previous week's 651/wk are both
reported in §6.

**Reconciliation with the published model.** Chamla, Belizaire, Co, Jinadu, Mamadu and
Atagbaza (WHO), *Size of the 2026 Ebola outbreak and risk of cross-border spillover from
Bundibugyo virus in Ituri Province, DR Congo*, **Lancet Infect Dis, 25 June 2026**,
`doi:10.1016/S1473-3099(26)00320-8` (in-repo #5) reports 12-week importation probabilities
**Uganda 94.2%, South Sudan 69.3%, Rwanda 8.6%, Burundi 2.0%** → constant weekly hazards
0.2373, 0.0984, 0.00749, 0.00168. The published forecast is a **log-space blend**:

| | model h/wk | Lancet h/wk | weight on model | blended h/wk | 4-week P |
|---|---|---|---|---|---|
| Uganda | 0.0636 | 0.2373 | **0.80** | 0.0828 | 0.292 |
| South Sudan | 0.0078 | 0.0984 | 0.50 | 0.0277 | 0.106 |
| Rwanda | 0.0194 | 0.00749 | 0.50 | 0.0121 | 0.047 |
| Burundi | 0.0030 | 0.00168 | 0.50 | 0.0023 | 0.009 |

Weights are **unchanged**: Uganda 0.80 on the model, because Uganda's own realised record is
direct evidence and *is* the calibration target; 0.50 for South Sudan, Rwanda and Burundi,
where neither estimate has a realised event to anchor it. The blend also fixes a known
weakness: the OSRM car profile under-states travel time on the conflict-affected
Butembo–Beni–Goma road, so the raw model over-weights Rwanda (0.019/wk) relative to South
Sudan (0.008/wk) — the opposite of both WHO's corridor assessment and the Lancet ordering.

**New this run — the WHO importation tier blend for CAR.** WHO's 16 August assessment names
**Uganda, South Sudan and the Central African Republic** at "particularly high risk of
importation". Uganda and South Sudan already sit at the top of the model+Lancet ordering;
CAR does not, and neither the road kernel (Bas Uélé carries 2 of 1,766 window cases, and the
CAR crossings on that axis are minor bush posts of 30–60 passengers/day) nor the Lancet model
(which does not cover CAR at all) can see what WHO is describing. Per the task's
source-precedence rule, WHO's own current assessment outranks a July preprint and a June
model. CAR's hazard is therefore blended in log space against a **tier reference** set at
`TIER_REF_FRAC × h_SouthSudan`:

- `TIER_REF_FRAC = 0.60` — WHO names the three in the order Uganda > South Sudan > CAR; IOM's
  tiering places South Sudan in Priority 1b and CAR one tier lower in Priority 2; and Bas
  Uélé carries 2 window cases against Haut-Uélé's 113 on the South-Sudan-facing axis. A
  compromise between WHO's same-tier statement and those two ordering signals. **Structural
  prior.**
- `W_TIER = 0.50` — the same weight this run gives the model against every external
  assessment with no realised event to anchor it.

Result: CAR's hazard moves from 0.00089/wk (model) to **0.0039/wk**, and its +4
`imported_case` probability from 0.004 to **0.015 → published 0.02**.

**Local transmission.** An importation in week *i* yields a **detected** onward generation by
week *k* with probability `q_j · f(k−i)`, so
`P_local_j(k) = 1 − PROD_{i≤k} (1 − h_j·q_j·f(k−i))`.

- `q_j` = P(≥1 secondary case | one detected introduction). For a negative-binomial offspring
  distribution `P(≥1 secondary) = 1 − (1 + R/k)^(−k)`. With the Ebola-specific **k = 0.18**
  (Althaus 2015) and Toth et al.'s R values the interval is **0.162** (R = 0.3, immediate
  isolation) to **0.400** (R = 2.9, delayed recognition). `q_j` is placed in that interval by
  readiness: Rwanda 0.17; Uganda, Kenya 0.18; Tanzania, Zambia, Angola 0.20; **Republic of
  the Congo 0.24 → 0.23**; South Sudan, Burundi 0.32; **CAR 0.36 → 0.34** — the two
  reductions on the same repeat-readiness/laboratory evidence as `alpha`. The values are
  corroborated by the realised record: about **18 detected introductions of infected people**
  in this outbreak (Uganda 15, Germany 2 medevacs, France 1) have produced onward
  transmission in essentially **one** chain — Uganda's 5 locally acquired cases, four of them
  health workers of the facility that admitted case 1 — an empirical per-introduction rate of
  roughly **0.05–0.20**, at or below the interval's lower bound. The chosen values sit above
  that deliberately, because the denominator of *detected* introductions is biased toward
  well-managed cases.
- `f(d)` = P(the onward generation is confirmed within *d* further weeks) = **[0.05, 0.35,
  0.72, 0.90]**, from BDBV mean incubation **6.3 days** (Bongiovanni et al., Int J Infect Dis,
  in-repo #22) plus the **10–16 day** average inter-case interval reported by US CDC (MMWR,
  11 Jun 2026, #49). A second-generation case is typically confirmed ~2 weeks after its
  index — which is why every `local_transmission` curve is near the floor at +1 and only
  becomes material at +3/+4.

**`ANY_NEIGHBOUR`** = `1 − PROD_j (1 − p_j)`, computed on the **unrounded** model values
(several neighbours sit below the 0.01 reporting floor, so multiplying floored values would
manufacture a spurious aggregate — ten floors of 0.01 alone would read as 0.10), then clipped
into `[max_j p_j , SUM_j p_j]` of the published rows. **Assumption: approximate independence
across neighbours.** This over-states the union: a regional surge, or one index case
travelling onward through two countries (Ituri → Uganda → Kenya is the obvious case),
correlates the risks. The clip guarantees `max_i p_i ≤ ANY ≤ Σ_i p_i` at every horizon.

**Reporting floor.** Probabilities are published to 2 dp with a floor of **0.01**. For
Burundi, Zambia, Angola and Tanzania, and for most `local_transmission` cells, the model value
is below 0.005; **0.01 there should be read as "at or below one percent", not as a precise
estimate**. No event here is judged impossible and none certain.

---

## 5. Per-neighbour driver assessment

Unrounded model diagnostics. `T_min` is the road travel time from the nearest **weighted
active** DRC health zone to that neighbour's nearest border gateway; `d_last` is that zone's
days-since-last-confirmed-case at the anchor; `L/L_UGA` is the land coupling relative to
Uganda's calibration value.

| Neighbour | nearest weighted zone → gateway | T_min (min) | d_last | L/L_UGA | h/wk | **+4 imported** | **+4 local** |
|---|---|---|---|---|---|---|---|
| Uganda | Tchomia → Tchomia; **Mutwanga → Mutwanga**; Ariwara → Ariwara | **0** | **0** (Mutwanga 1, Ariwara 5) | 1.126 | 0.0828 | **0.29** | 0.03 |
| South Sudan | Aru → Aru; **Ariwara → Ariwara** | **0** | 13 (Ariwara **5**) | 0.238 | 0.0277 | **0.11** | 0.02 |
| Rwanda | Lubero → Goma | 206 | 20 | 0.503 | 0.0121 | **0.05** | 0.01 |
| Kenya | (no land border; Uganda transit) | – | – | 0.068 | 0.0096 | **0.04** | 0.01 |
| Republic of the Congo | Buta → Gemena (the real route is the river, which the road kernel cannot see) | 1,030 | 10 | 0.003 | 0.0043 | **0.02** | 0.01 |
| Central African Republic | **Buta → Bondo** (Viadana → Bili 619) | **448** | **10** (Viadana 4) | 0.014 | 0.0039 | **0.02** | 0.01 |
| Tanzania | Lubero → Uvira | 456 | 20 | 0.014 | 0.0031 | 0.01 | 0.01 |
| Burundi | Lubero → Uvira | 456 | 20 | 0.099 | 0.0023 | 0.01 | 0.01 |
| Zambia | Lubero → Pweto | 1,472 | 20 | 0.004 | 0.0019 | 0.01 | 0.01 |
| Angola | Lubero → Kahemba | 2,289 | 20 | 0.001 | 0.0016 | 0.01 | 0.01 |

**Uganda — 0.08 / 0.16 / 0.23 / 0.29 (imported); 0.01 / 0.01 / 0.02 / 0.03 (local).**
By far the highest, and down one step from 0.35.

*Down:* the **8.9-week zero** is the load-bearing observation and is the calibration anchor —
a ninth consecutive week with no detected importation anywhere in the region pulled `kappa`
down another 11%. About 4,470 confirmed DRC cases have now accrued during that window with
zero detected Ugandan importation, against 15 detected importations during the ~1,000 cases
before the 27 May border closure. National confirmed incidence fell 13% week-on-week for the
first time, cutting the forward/calibration activity ratio from 1.33 to 1.13. Uganda itself
had recorded **31 consecutive days without a case** at 16 August, with 0 admissions,
0 active contacts, all 831 contacts completed, 26 very-high-risk and 18 high-risk districts
under district task forces, army support at points of entry, mandatory digital Passenger
Locator Forms, four activated laboratories including **mobile laboratories at Bwera and
Arua**, and WHO's 42-day post-declaration monitoring running to about **8 September** —
inside the +3 week. Compositionally, the West Nile belt stays cool: **Mahagi 26 days**,
Adja 27 (silent), Boga 32 (silent), Aru 13.

*Up, and strongly:* **Mutwanga became affected on 21 August** — the first time in this
outbreak that a confirmed case has occurred in the DRC health zone sitting *on* the
Mutwanga/Mpondwe crossing, the second-highest-volume observed point of entry (1,047 mean
daily passengers). **Ariwara returned from silent to active on 17 August**, restoring a
zero-travel-time, 448-passengers/day West Nile gateway that had been dormant for 28 days.
**Tchomia** — at weight 21.9 the largest weight of any zone sitting *on* a Ugandan crossing —
confirmed on the anchor day and on four of the last five days, facing Ntoroko across Lake
Albert. The
Beni–Kasindi/Kamango belt is fully live: Beni, Butembo, Katwa and Mabalako all confirmed on
the anchor day, Kyondo and Mutwanga on 21 August, Oicha on 17 August. North Kivu's share of
national 21-day incidence rose to 17.8% with WHO recording Katwa +71.6% and Beni +226.7%.
The Uganda gate composition is now **Kamango 28.5% · Mutwanga 21.6% · Mahagi 14.9% ·
Aru 13.0% · Ariwara 9.8% · Boga 6.3% · Tchomia 4.2% · Binza 1.7%** — half of the coupling
runs through the two Beni–Kasindi gates. Traveller volumes through the monitored points
nearly doubled in the week to 16 August and WHO reads that as intensifying movement. Two
ambulances were burned at Aru near the Ugandan border and a **Ugandan Red Cross convoy was
attacked in Ituri on 17 August** — cross-border personnel movement is real and the response
is degrading in the border belt. Non-compliance with the Mpondwe-Lhubiriha border-market
closure is on record, and WHO notes "possible informal cross-border movement linked to the
border closures".

*Net:* **0.29** at +4, between the mobility model's own 0.23 and the Lancet's four-week
equivalent of 0.66, and self-consistent with the observed zero: at h = 0.0828/wk,
P(0 importations in 8.86 weeks) = **0.46**. The single largest risk to this number is
structural rather than evidential — see the frontier-zone caveat in §9.

**South Sudan — 0.03 / 0.05 / 0.08 / 0.11; local 0.01 / 0.01 / 0.01 / 0.02.**
The clear second, essentially flat against last week's 0.12.

*Up:* one of the three countries WHO names at particularly high risk of importation, with
the Ariwara–Aru–Mahagi corridor running "onward to **Eastern Equatoria State**".
**Ariwara's reactivation on 17 August restores a `T_min` = 0 pathway** that had gone quiet.
**Haut-Uélé keeps consolidating**: its share of national 21-day incidence rose 5.7% → **6.4%**
and WHO records the province's 21-day count up **+156.4%**, the largest relative rise of any
province, driven by **Wamba +281.8%** and **Isiro +150%**. Isiro is now the province's
dominant zone (weight 56.5, confirmed on the anchor day and on six of the last seven);
**Gombari** — 231 minutes from Faradje and 245 from Dungu — confirmed on 20 August. Its
border filter is the weakest in the country (11 of 38 priority points of entry activated,
no point-of-entry data on 19–20 August, five points on strike, contact follow-up 56.6–77.9%),
two Red Cross volunteers were injured attempting a burial there on 18 August, and a body
intercepted at the PK6 Saplast barrier in Isiro on 17 August **tested positive**. IOM's
SitRep 14 explicitly links Bas-Uélé's spread and rising Haut-Uélé cases to cross-border risk
toward South Sudan. Readiness gaps remain among the largest of any neighbour (#39), so
`q = 0.32`.

*Down:* **roughly fifteen weeks with zero realised importation**, consistent with the
2018–2020 precedent of zero confirmed exportations to South Sudan over 23 months. South Sudan
is the **most heavily prepared** neighbour: a readiness tabletop exercise, WHO's first
regional deployment, two treatment units assessed, an integrated master training-of-trainers
for 80+ frontline workers in Juba, a completed repeat readiness assessment with significant
score improvement, an ongoing regional deployment, and now the **Bangui multi-country
framework of 14–15 August** in which it participated. There is still **no confirmed case in a
DRC health zone that physically touches South Sudan** (Aba, Faradje, Doruma, Dungu). The
Niania–Wamba axis movement closure and the security-reinforced Nia-Nia control point target
exactly the route that seeded Gombari.

*Net:* **0.11**, with the risk composition split between the reawakened West Nile gateway and
the fast-growing Haut-Uélé northern axis.

**Rwanda — 0.01 / 0.02 / 0.04 / 0.05; local at the floor.** Unchanged.
*Up:* two very high-volume crossings (Goma–Gisenyi, Bukavu–Rusizi); WHO's Butembo–Beni–Goma
corridor; North Kivu's share of national incidence rose again to 17.8%, with Katwa the
second-largest zone in the country (weight 168) and Beni, Butembo and Katwa all confirming on
the anchor day; North Kivu supplies the great majority of Rwanda's land coupling. Named among
the high-risk destinations in #39 and in IOM's Priority 1b.
*Down:* the Goma health zone's episode is **ended** (single case, 25 May, 89 days before the
anchor) and Miti-Murhesa likewise (85 days) — so there is still **no active transmission in a
DRC health zone that physically touches Rwanda**, and **Lubero**, the closest, has now gone
**20 days**. Rwanda is WHO Priority 1B with a comparatively strong health system and a
completed repeat readiness assessment (`alpha` 1.12). The Lancet's 8.6%/12 weeks is the
second lowest of the four modelled neighbours. The raw model puts Rwanda above South Sudan;
the blend corrects that, and 0.05 remains the most uncertain single number in this forecast.

**Kenya — 0.01 / 0.02 / 0.03 / 0.04; local at the floor.** Down one step, entirely through
the Uganda channel it is attenuated from. Structurally different: no land border, so the
coupling is the Uganda land channel attenuated by a transit factor (0.06) plus the largest
hub term after Uganda. *Up:* named among the higher-probability international gateway
countries (#16) and among the high-risk destinations in #39; the Goli–Mahagi–Bunia road runs
on to Kenya with prevalent informal trade; Nairobi is the regional air and transit hub; IOM's
mobility-management footprint covers Kenya. *Down:* two borders must be crossed, Uganda's own
screening regime stands between the epicentre and Kenya, and Kenya's detection capacity is
good (isolation units and SOPs assessed 12 July; repeat readiness assessment completed) —
which raises `alpha` and therefore partly offsets. Moves 0.029–0.047 across the sweep.

**Central African Republic — 0.01 / 0.01 / 0.01 / 0.02, and the only neighbour whose
probability rose this week.**
*Up:* **WHO's 16 August assessment names CAR alongside Uganda and South Sudan as
"remaining at particularly high risk of importation given their proximity, established
cross-border population movements and connectivity along major mobility corridors"** — a
direct, current, authoritative statement that the model's road kernel cannot reproduce, and
the reason for the tier blend in §4. **IOM's Multi-Country SitRep No. 14 (21 August)
independently records the spread into Bas-Uélé and rising Haut-Uélé cases as raising
cross-border risk toward South Sudan and CAR.** On the ground, **Viadana became Bas Uélé's
second affected health zone on 18 August** (a living case, 4 days before the anchor), 619
minutes from Bili and 149 minutes from Isiro — i.e. the Uele axis now carries transmission at
two points rather than one. Bas Uélé's contact follow-up is the weakest in the country
(18.9% on 16 August, 53.4% on 22 August) and its point-of-entry reporting completeness is
42.1%; Buta's index case had an **eleven-day onset-to-confirmation delay** and was detected
only as a community death. Haut-Uélé, expanding fastest of any province, feeds the same
corridor. Flowminder ranks Bondo 35th in Kisangani connectivity and notes it "has crossings
into the Central African Republic"; 'Fleuve Congo Sans Ebola' names CAR among the countries
whose risk it aims to reduce.
*Down:* Bas Uélé carries **2 of the window's 1,766 cases** and contributes ~2% of CAR's
modelled land coupling; the CAR crossings on that axis are minor bush posts (Bondo, Monga,
Bili at 60/40/30 passengers/day priors) and the one high-volume crossing (Zongo–Bangui) is
~1,800 minutes away; there has been no importation into CAR in the whole outbreak; and CAR's
detection improved materially this week — a completed repeat readiness assessment, a **mobile
laboratory deployed at Obo** with enhanced surveillance, an ongoing regional deployment, and
the **Bangui meeting it hosted on 14–15 August**, which produced a draft multi-country
collaboration framework and identified priority risk corridors.
*Net:* **0.02** at +4 (unrounded 0.015, against 0.004 last week — the hazard more than
quadrupled). Note the direction of the residual bias: with `alpha` = 0.78, the lowest of the
ten, CAR's *detected*-importation probability is the most downward-biased of the set relative
to true introduction risk, while `q` = 0.34 remains the highest.

**Republic of the Congo — 0.01 / 0.01 / 0.01 / 0.02.** Held at 0.02, on a hazard that is
essentially unchanged (0.0047 → 0.0043/wk; the kappa and level falls are offset by
`H` 0.14 → 0.16 and `alpha` 0.90 → 0.95). The road kernel is the wrong instrument: the real
corridor is the **Congo River**. *Up:* the launch of **'Fleuve Congo Sans Ebola'** on
20 August — a US$9m emergency initiative federating more than ten ministries, fourteen
institutions and four UN agencies, triggered by "10 reported cases in Kisangani" and stating
as an aim the reduction of "transmission risk toward the Republic of the Congo and the
Central African Republic" — is itself the strongest available evidence about the assessed
size of that channel; WHO calls the Kisangani hub "of particular concern ... longer-distance
dissemination towards Kinshasa"; IOM is prioritising Congo-River points of entry; and the IHR
Emergency Committee added inland-waterway surveillance and vessel-monitoring provisions on
24 August. The Republic of the Congo also sat at the Bangui table on 14–15 August. *Down:*
Kisangani's own activity is **flat** — Tshopo contributes 8 of 1,766 window cases, its last
confirmed case is 16 August, and its point-of-control activation improved from 35% to 77%;
the permanent river inspection post 65 km upstream of Kinshasa inspects every downstream
vessel with health-declaration forms; floating mobile laboratories and isolation capacity at
Kisangani, Mbandaka, Kwamouth and Kinshasa are being created; and **no confirmed case has ever
been reported in Kinshasa**. WHO Priority 2, repeat readiness assessment completed.
**This remains the neighbour most likely to be under-estimated by the model's structure.**

**Tanzania — 0.01 at every horizon** (down from a published 0.02; unrounded 0.0124 against
0.016, the fall being entirely the `kappa` and level effects, with no Tanzania-specific
evidence changing). Coupled only via Lake Tanganyika ferries (Kalemie, Uvira → Kigoma) at
456+ minutes from the nearest weighted zone, plus air. Rugarabamu et al. (Epidemiologia 2022)
rated the land, air and lake pathways from DRC to Tanzania **all** high-probability, found
lake/boat travellers about twice air volume, and recorded **12 of 20 Kigoma ports as
unofficial with minimal screening** — which is why Tanzania is kept strictly above zero. But
that "high" rating produced **no confirmed exportation to Tanzania at all** across the whole
2018–2020 Nord-Kivu outbreak, and in 2026 there is **no active transmission anywhere near
Lake Tanganyika**: South Kivu has had no confirmed case since 29 May and Tanganyika province
is unaffected. WHO Priority 2; repeat readiness assessment completed.

**Burundi — 0.01 at every horizon.** Coupled only through Uvira/Gatumba, 456 minutes from the
nearest weighted zone (Lubero, ~800 km north, now 20 days since its only case). South Kivu
remains at three cumulative cases with none since 29 May. WHO Priority 1B and IOM Priority
1b, one of the three largest readiness gaps (#39), with a regional preparedness deployment
ongoing — so `q = 0.32` is relatively high, but the importation hazard itself is very low.
The Lancet puts Burundi at 2.0% over **12** weeks, i.e. ~0.7% over four.

**Zambia — 0.01; Angola — 0.01.** Both 1,470–2,290 minutes' road time from the nearest
weighted zone (Haut-Katanga, Kongo Central and Kwango are entirely unaffected) and neither
appears in any WHO-named corridor. Both WHO Priority 2 and both in the continental high-risk
list (#39), chiefly through air mobility and, for Zambia, the Lubumbashi–Kasumbalesa trunk
road. Both have completed repeat readiness assessments. Non-zero but ≤1%.

**Countervailing measures common to all neighbours.** WHO and Africa CDC continue to advise
**against** travel or trade restrictions in line with the IHR and AU instruments, calling for
borders to be kept open safely with maintained screening and referral around Mahagi, Aru and
Ariwara. The updated IHR Temporary Recommendations of 24 August ask bordering states to
maintain active surveillance and rapid response teams, laboratory capacity, international
contact tracing, border health surveillance and pre-positioned supplies, and add enhanced
border-coordination mechanisms and inland-waterway surveillance; the nine neighbouring/at-risk
States Parties report quarterly. Regional preparedness runs through the Continental BDBV
Incident Management Support Team under "One Plan, One System, One Report"; the **IASC has
activated a system-wide scale-up** (IOM SitRep 14). Against that, the Priority 1+2 average
readiness score has been **flat at 58% since 31 May**, only 31 of 47 Member States have
updated their assessment, and EAC preparedness rests on donor funding that has been declining
since 2025 (#61).

---

## 6. Reality checks

**Against the published model.** The Lancet SEIRD 12-week probabilities imply four-week
equivalents of Uganda 0.66, South Sudan 0.34, Rwanda 0.03, Burundi 0.007. This forecast gives
0.29 / 0.11 / 0.05 / 0.01 — lower for Uganda and South Sudan (neither has produced an
importation: Uganda in 8.9 weeks, South Sudan in the whole ~15 weeks of the outbreak, and
11 weeks have passed since that model was calibrated to 598 cases on 8 June), higher for
Rwanda and Burundi. Ordering preserved.

**Against WHO's own tiering.** WHO's three particularly-high-risk countries are Uganda, South
Sudan and CAR; this forecast's top three by hazard are Uganda, South Sudan and Rwanda, with
CAR sixth and only 1.4× below the Republic of the Congo. The tier blend narrows but does not
close that gap, deliberately: CAR's land coupling is 17× below South Sudan's, Bas Uélé
carries 2 of 1,766 cases, and no importation has occurred there in 15 weeks.

**Against historical precedent.** The 2018–2020 Nord-Kivu outbreak reached a comparable size
on the same border and exported only **4 confirmed cases to Uganda** in ~23 months
(≈0.04 detected exportation events/week) and **zero** to Rwanda, Burundi, South Sudan or
Tanzania — despite a contemporaneous qualitative assessment rating all three DRC→Tanzania
pathways "high". That argues strongly for keeping the non-Uganda neighbours low, and this
forecast does. But the 2026 outbreak exported **15 detected cases to Uganda in ~5 weeks**
(≈2.8/week) before the border closed, plus **three confirmed intercontinental exportations**
(Germany ×2, France ×1). Uganda's published 0.083/week sits between those two regimes.

**Against WHO's own statement.** WHO SitRep 14 assesses the risk of cross-border spread as
**"elevated"**, against "high" in SitRep 12, while raising the within-country risk to "very
high" — a small softening at the border that is consistent with the direction of this
forecast's aggregate.

**Against the sibling in-repo underreporting forecast (same anchor).** DRC case reporting
rates across the calibration window are 0.382 / 0.434 / 0.440 / 0.439 / **0.420**, mean 0.423
against the anchor's 0.420. The forward/calibration ascertainment correction is therefore
**×1.007** and the level effect **cancels**; no correction is applied. (The 0.439 → 0.420
week-on-week move, taken alone, would imply ×1.045 and lift Uganda to 0.294 — still 0.29.)

**Structural variants (+4 `imported_case`).**

| Neighbour | 21-day mean (589/wk) | no WHO-tier blend | **published** | ascertainment-corrected | upside (651/wk) |
|---|---|---|---|---|---|
| Uganda | 0.299 | 0.292 | **0.292** | 0.294 | 0.328 |
| South Sudan | 0.108 | 0.106 | **0.106** | 0.107 | 0.121 |
| Rwanda | 0.048 | 0.047 | **0.047** | 0.048 | 0.054 |
| Kenya | 0.039 | 0.038 | **0.038** | 0.038 | 0.043 |
| Republic of the Congo | 0.018 | 0.017 | **0.017** | 0.017 | 0.019 |
| Central African Republic | 0.016 | **0.004** | **0.015** | 0.016 | 0.018 |
| Tanzania / Zambia / Angola / Burundi | 0.013 / 0.008 / 0.007 / 0.009 | — | **0.012 / 0.007 / 0.006 / 0.009** | — | 0.014 / 0.008 / 0.007 / 0.010 |

If the epidemic resumes at the previous week's 651/wk, Uganda's +4 would be **0.33** and
`ANY_NEIGHBOUR` about **0.50**. The published values are therefore mildly **conservative with
respect to a resumption of growth** — WHO's own judgement is that transmission "has not
entered a clear declining phase".

**Parameter sensitivity (+4 `imported_case`, sweeping `tau` ∈ {300, 450, 600, 900} min and
`phi` ∈ {0.3, 0.5, 0.7}).** Uganda 0.292–0.292 (the calibration target, insensitive by
construction); South Sudan 0.098–0.116; Rwanda 0.041–0.058; Kenya 0.029–0.047; Republic of
the Congo 0.010–0.025; CAR 0.012–0.022; Tanzania 0.008–0.017; Burundi 0.008–0.011;
Zambia 0.004–0.011; Angola 0.004–0.010. **Every published value stays within ±0.02 of its
published cell across the whole 12-point grid, and South Sudan's minimum (0.098) exceeds
Rwanda's and Kenya's maxima (0.058, 0.047) at every grid point.** The only rank exchanges
anywhere in the grid are between the Republic of the Congo, CAR and Tanzania, and among
Zambia, Angola and Burundi — groups that share a published cell.

**Coherence (verified twice — inside the model and by an independent re-read of the written
CSV).** 88 rows; header exact; all probabilities in [0, 1] at 2 dp; non-decreasing +1→+4 for
every neighbour and event; `local_transmission ≤ imported_case` at every neighbour/horizon;
no 0.00 and no 1.00; every `horizon_date` a Sunday on/after `forecast_date`;
`days_from_anchor` equal to the day difference from 2026-08-22; DRC absent from
`neighbour_country`. `ANY_NEIGHBOUR` bounds:

| event | horizon | max_i p_i | ANY | Σ_i p_i |
|---|---|---|---|---|
| imported_case | +1 | 0.08 | **0.14** | 0.19 |
| imported_case | +2 | 0.16 | **0.26** | 0.31 |
| imported_case | +3 | 0.23 | **0.37** | 0.44 |
| imported_case | +4 | 0.29 | **0.46** | 0.57 |
| local_transmission | +1 | 0.01 | **0.01** | 0.10 |
| local_transmission | +2 | 0.01 | **0.01** | 0.10 |
| local_transmission | +3 | 0.02 | **0.04** | 0.11 |
| local_transmission | +4 | 0.03 | **0.06** | 0.13 |

---

## 7. Leading indicators to watch

1. **Whether Mutwanga produces a second case, and whether Kamango becomes affected.**
   Mutwanga's 21 August case is the first confirmed case in a DRC health zone sitting *on* a
   high-volume Ugandan crossing. A cluster there, or a first case in **Kamango** (1,308
   passengers/day, the single highest-volume gate and still unaffected), would put sustained
   transmission directly astride half of the modelled Uganda coupling and would justify a
   material step up in Uganda's number. Watch positivity at the **Bwera** mobile laboratory
   in Kasese and any confirmed case in Uganda's **Kasese, Bundibugyo or Ntoroko** districts —
   now the more likely shape of a re-introduction than West Nile.
2. **Whether Ariwara's reactivation becomes a chain, and whether Mahagi, Adja and Boga stay
   quiet.** Ariwara ended 28 days of silence on 17 August at a `T_min` = 0, 448-passengers/day
   gate that serves both Uganda and South Sudan. Mahagi is at 26 days, Adja 27, Boga 32; if
   all three pass 42 days the West Nile channel weakens materially. A confirmation in
   **Mahagi** would restore the highest-`s_g`, `T_min` = 0 pathway in the whole model.
3. **Bas Uélé: whether Viadana and Buta produce further cases, and whether a case appears in
   Bondo, Monga, Bili or Ango.** The province is now two zones deep with the weakest contact
   follow-up in the country (53.4%) and 42% point-of-entry reporting. A first case in a
   CAR-frontier zone would collapse CAR's `T_min` from 448 minutes and move it into the
   0.05–0.10 range — the largest available relative jump in this forecast. Watch Tshopo's
   laboratory receipts from Bas Uélé, and whether the Bangui framework produces the
   alert-sharing WHO's Director-General asked for on 17 August.
4. **The Kisangani river cluster and the first three months of 'Fleuve Congo Sans Ebola'.**
   Makiso-Kisangani, Tshopo HZ, Kabondo, Mangobo, Lubunga. Any confirmed case in **Mbandaka,
   Kwamouth or Kinshasa** would put active transmission at the Brazzaville crossing and move
   the Republic of the Congo into 0.05–0.10. Watch whether the floating laboratories deploy,
   whether the permanent inspection post keeps intercepting, and whether Tshopo's
   point-of-control activation holds at 77%.
5. **Haut-Uélé's northern axis: Wamba, Isiro, Pawa, Boma Mangbetu, Gombari — and the first
   confirmed case in a DRC health zone that physically touches South Sudan (Aba, Faradje,
   Doruma, Dungu).** Haut-Uélé's 21-day incidence is up 156% and Isiro is the largest
   non-Ituri zone in the model. Gombari is 231 minutes from Faradje. A frontier-zone case
   would collapse South Sudan's `T_min` contribution and roughly double the corresponding
   land coupling. Watch whether the five striking Haut-Uélé points of control return, and
   whether the province ever notifies an alert at its points of entry.
6. **Whether the weekly decline is real.** 569/wk against 651/wk is one week, WHO's 21-day
   count is still rising, and 22 August's 55 confirmations are the lowest daily figure in
   three weeks. Two more declining weeks would justify a further reduction across the board;
   a return to 650+/wk would put Uganda back near 0.33 (§6).
7. **Traveller volumes and screening yield.** Volumes nearly doubled to 208,687 on 16 August
   and reached 318,703 on 21 August, at 97–99% stated screening but only 3–10 alerts a day
   nationally. Watch whether the volume rise persists (it is partly a reporting artefact of
   Haut-Uélé, Tshopo and South Kivu returning to the table) and whether screening ever detects
   a confirmed case — WHO recorded on 2 August that none had been detected that way.
8. **Bodies crossing unswabbed.** A body in transit from Ombayi (Ariwara) **towards Uganda for
   burial** left unswabbed on 4 August; two bodies on the Watsa road in Aru on 18 August, one
   unswabbed; a positive body at PK6 Saplast (Isiro) on 17 August. This is the best available
   proxy for how much undetected exportation the border passes.
9. **Attacks on responders, and Ugandan personnel in the DRC.** Nine Red Cross volunteers
   injured, ambulances burned at Aru, a **Ugandan Red Cross convoy attacked in Ituri**. Both
   the degradation of border-belt surveillance and the presence of Ugandan personnel in the
   epicentre bear directly on the Uganda number.
10. **Two calendar events inside the horizon.** WHO's **42-day post-declaration monitoring of
    Uganda ends around 8 September** — inside the +3 week — after which Ugandan ascertainment
    (`alpha` = 1.15) may fall. And the **September school reopening (rentrée)**: an in-repo
    preprint puts national "introduction pressure" at ~11 infected school-age children, with
    Bunia, Rwampara, Nizi, Katwa and Nia-Nia the highest-ranked zones, and the IHR Committee's
    24 August recommendations add safe school-opening measures.

---

## 8. Change from the prior run (2026-08-18)

The prior forecast is a **prior only**; nothing was copied.

| | 2026-08-18 | 2026-08-25 |
|---|---|---|
| Anchor | 2026-08-15 (4,945 confirmed) | **2026-08-22** (**5,514** confirmed, 2,642 deaths) |
| Anchor data quality | CSV row and INSP day agreed | **CSV case column carries the DEATH cumulative**; reconciled against INSP N°0100 and the provincial sum (§3.1) |
| Anchor 21-day national incidence | 1,745 | **1,766** (+1.2%) |
| Weekly confirmed incidence | 651/wk (rising) | **569/wk (−13%, the first fall of the outbreak)** |
| Forward level scaling | ×1.131 | **×0.967** |
| Forward/calibration activity ratio | 1.33 | **1.13** |
| Uganda zero-importation window | 7.857 weeks | **8.857 weeks** (`kappa` −11%) |
| Affected provinces / health zones | 6 / 55 of 151 | **6 / 57 of 151** (Viadana 18 Aug, Mutwanga 21 Aug) |
| Provincial 21-day shares | Ituri 77.1 / NK 16.6 / HU 5.7 / T 0.5 / BU 0.1 | **Ituri 75.3 / NK 17.8 / HU 6.4 / T 0.5 / BU 0.1** |
| Profile construction | WHO SitRep 12 table (34.5%) blended with INSP | **INSP zone breakdowns alone**; provincial layer reconciles exactly, **no residual approximation** |
| New in the border belt | Mabalako re-introduction; Ariwara went silent | **Mutwanga (on the Mpondwe crossing) newly affected; Ariwara back from silent; Viadana newly affected** |
| WHO importation tier | Uganda, South Sudan | **Uganda, South Sudan, Central African Republic** |
| Priors changed | none | **`HUB[RoC]` 0.14 → 0.16; `alpha[CAR]` 0.70 → 0.78; `alpha[RoC]` 0.90 → 0.95; `q[CAR]` 0.36 → 0.34; `q[RoC]` 0.24 → 0.23; `chi[Tshopo]` 1.15 → 1.05; `chi[Bas Uélé]` 1.35 → 1.25** |
| New model element | current-level forward scaling | **WHO tier blend for CAR** (§4) |
| Citation corrected | — | **PLOS Comput Biol e1011775 is Klamser et al. 2024, not Iannelli et al.** |
| Uganda +4 imported | 0.35 | **0.29** |
| South Sudan +4 imported | 0.12 | **0.11** |
| Rwanda / Kenya +4 imported | 0.05 / 0.05 | **0.05 / 0.04** |
| CAR +4 imported | 0.01 (raw 0.004) | **0.02 (raw 0.015)** |
| Tanzania +4 imported | 0.02 | **0.01** (raw 0.016 → 0.012; no Tanzania-specific evidence changed) |
| Uganda +4 local | 0.04 | **0.03** |
| `ANY_NEIGHBOUR` +4 imported | 0.52 | **0.46** |
| `ANY_NEIGHBOUR` +4 local | 0.07 | **0.06** |

**Why the aggregate fell while the footprint grew.** Two causes, both about the *level*:
another zero week (`kappa` −11%) and the first weekly decline in DRC incidence
(forward/calibration ratio 1.33 → 1.13). Against them, the *composition* of the risk moved
decisively toward the border — Mutwanga on the Mpondwe crossing, Ariwara reawakened, Tchomia
active on the anchor day, Haut-Uélé up 156%, Bas Uélé two zones deep — and CAR was formally
elevated by WHO. The land coupling ratio `L/L_UGA` for Uganda is essentially unchanged
(1.17 → 1.16 before growth scaling), which is the model saying that the compositional gain
roughly offsets the loss of the West Nile belt, and that the fall is a level effect, not a
geography effect.

---

## 9. Key uncertainties, and what is prior rather than evidence

**Explicitly labelled structural priors** (not derived from in-repo evidence):

- All **non-Uganda gateway throughput values `s_g`**. Only the seven DRC→Uganda PoE volumes
  are observed. Everything for South Sudan, Rwanda, Burundi, Tanzania, Zambia, CAR, the
  Republic of the Congo and Angola is a prior on the same passengers/day scale, and Tchomia's
  Lake Albert boat volume is a prior too. This is the largest single source of uncertainty in
  the relative ordering below Uganda. It bites hardest on CAR: whether Viadana and Buta matter
  depends on priors of 60/40/30 passengers/day at Bondo, Monga and Bili that no in-repo source
  measures.
- The **hub-connectivity vector `H_j`** and the hub share `phi` = 0.50, including this week's
  Republic of the Congo step 0.14 → 0.16 — direction evidenced by four institutional signals,
  magnitude a prior.
- The **`chi_prov` exit-control multiplier** (Haut-Uélé 1.25, Tshopo 1.05, Bas Uélé 1.25).
  Direction evidenced by the activation and alert-reporting record; magnitude a prior, kept
  modest because point-of-entry screening detects almost nothing anywhere.
- The **WHO tier blend for CAR**: both `TIER_REF_FRAC` = 0.60 and `W_TIER` = 0.50 are priors.
  Only the *direction* — that CAR belongs materially above where the road kernel and the
  Lancet model place it — is evidenced, by WHO's 16 August statement and IOM's 21 August
  SitRep. Turning the blend off returns CAR to 0.004 at +4 (§6).
- The **Kenya transit attenuation** (0.06) and, more fundamentally, **Kenya's inclusion in the
  neighbour set at all** — it has no DRC land border.
- The **ascertainment vector `alpha_j`** and the placement of `q_j` inside the Althaus/Toth
  interval [0.162, 0.400].
- The **exponential travel-time kernel** with `tau`, and the identification of which DRC
  health zone serves as each neighbour's border gateway (static border geography, reference
  only).
- Two **stated numerical approximations** in the profile build: the assignment of Tshopo's
  unnamed 6 August case to Bafwasende and of the 19 August retrospective case to
  Makiso-Kisangani (one case each). The Ituri residual on the ten days without a per-zone
  split is deliberately **not** allocated, which slightly under-weights whichever zones those
  days favoured.
- The **log-space blend weights** (0.80 for Uganda, 0.50 for the others).

**Substantive uncertainties:**

1. **The kernel under-weights frontier-zone cases, and this is the largest single risk to
   the Uganda number.** Mutwanga's confirmation on 21 August gives it a modelled weight of
   1.8 cases against Bunia's 379, so the Uganda gate composition barely moved (Mutwanga 21.5%
   → 21.6%). That is the honest output of a distance kernel in which most travellers crossing
   at Mpondwe originate in the interior. But epidemiologically a case *in the border health
   zone itself* is different in kind: it means transmission has reached the population that
   crosses daily, and the 2026 record — 15 detected importations, mostly people travelling for
   care and truckers — is consistent with frontier residents and short-haul travellers
   mattering more than the kernel allows. If a frontier case is worth several interior cases,
   Uganda's 0.29 is too low. **Directional bias: upward.**
2. **The 8.9-week Uganda zero is the load-bearing observation and may be a detection
   artefact.** Uganda's outbreak was declared over 28 days before `forecast_date`, its
   dashboard has not been updated since 28 July, and its screened traveller volumes were
   already ~4× below the May peak when last reported. If surveillance intensity has fallen,
   the true importation hazard exceeds the observed zero. WHO's 42-day post-declaration
   monitoring to ~8 September and `alpha` = 1.15 partly offset that — but **that monitoring
   expires inside horizon +3**.
3. **One week is not a trend.** The 13% weekly fall is the first of the outbreak; WHO's own
   21-day count is up 7.4% and WHO states that transmission "has not entered a clear declining
   phase". The published numbers scale linearly in the forward level, so if incidence returns
   to 651/wk every cell rises about 12% (§6). **Directional bias: upward.**
4. **Contact identification remains the binding surveillance gap**, though it improved:
   contacts listed rose from 16,862 (10 Aug) to 23,492 (21 Aug) and Africa CDC's estimate of
   true contact-tracing coverage from 12–18% to 17.7–26.5% of expected. Ascertainment is flat
   across the calibration window (reporting rate mean 0.423 vs anchor 0.420), so the level
   effect cancels — but a worsening identification gap in the newly affected provinces would
   not, and Bas Uélé's follow-up is still 53.4%.
5. **Ascertainment cuts both ways for the readiness-gap countries.** The forecast event is a
   *detected, laboratory-confirmed* case. South Sudan, Burundi and CAR have the highest
   porosity *and* the weakest detection; an importation there could remain invisible for the
   whole four weeks. Their `imported_case` probabilities are therefore biased **downward
   relative to true introduction risk**, while their `local_transmission` probabilities are
   the more informative number.
6. **OSRM travel times are optimistic and static** (`retrieved_on 2026-03-17`, car profile).
   The Butembo–Beni–Goma road runs through conflict-affected territory with armed-group
   checkpoints, so the 206-minute time to Goma understates real travel. This inflates Rwanda
   in the raw model; the Lancet blend is the correction, but Rwanda's 0.05 remains the least
   well-determined number here.
7. **No 2026 cross-border OD matrix exists in the mirror.** The IDP layer ends 2025-12-22, the
   Flowminder short-trip layers are cohort aggregates rather than OD matrices, the March
   Flowminder inflow/outflow pair is byte-identical, and the April 2026 matrix is
   DRC-internal. The PoE file's observation window is undocumented, its means are unweighted
   across 1–4 sitreps per post, and it was retrieved 2026-05-18 — **before** Uganda closed the
   border, so even the *observed* Uganda volumes describe a regime that no longer holds.
8. **The traveller-volume doubling is confounded.** The rise from 106,546 to 208,687 in the
   week to 16 August, and to 318,703 by 21 August, coincides with Haut-Uélé, Tshopo and South
   Kivu returning to the point-of-entry table after days of absence, and South Kivu's 84,432
   is repeated verbatim on four separate days. It is treated as qualitative evidence of
   intensifying movement (WHO's own reading) and is **not** used to scale any hazard.
9. **The DRC epidemic's counts are partly a data artefact, in both directions.** INSP recorded
   a Tshopo harmonisation on 19 August (+1 retrospective case) and a Haut-Uélé data correction
   on 22 August (+1, not counted among the day's new confirmations); earlier weeks carried a
   +369 database-harmonisation jump on 22 July. The hazard scales linearly in `A_tot`, so any
   further reconciliation step moves these probabilities without any real change in
   exportation pressure.
10. **Independence in `ANY_NEIGHBOUR` is wrong in the conservative direction.** A regional
    surge correlates the risks, and one index case travelling Ituri → Uganda → Kenya would
    produce two correlated events. The published aggregate (0.46 at +4 for `imported_case`)
    should be read as an upper-leaning estimate within its `[0.29, 0.57]` bounds.
11. **Twenty-four of the forty published `imported_case` cells and 37 of the 40
    `local_transmission` cells sit at the 0.01 floor.** Their true model values are
    differentiated in §5's table (Angola 0.006, Zambia 0.007, Burundi 0.009, Tanzania 0.012)
    and should be compared there, not in the CSV. Tanzania's move from a published 0.02 to
    0.01, and the Republic of the Congo's and CAR's landing on 0.02, are within 0.005 of the
    rounding boundary.
12. **BDBV-specific gaps.** There is still **no BDBV-specific evidence on viral persistence in
    survivors or on duration of infectiousness** (#22), which matters for flare-up risk and
    for how much reassurance Uganda's end-of-outbreak declaration carries — and #10 records
    that the three published accounts of the 42-day basis for that declaration cannot all be
    right, with Xinhua reporting the ministry justified an **early** declaration. No documented
    human pre-symptomatic BDBV transmission has been reported, but the small number of
    outbreaks cannot exclude it.
