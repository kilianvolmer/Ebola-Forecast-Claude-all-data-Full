# Cross-border spillover forecast — BDBV 2026 — forecast_date 2026-08-18

**Output CSV:** `/home/user/Ebola-Forecast-Claude-all-data-Full/forecasts/spread/2026-08-18_full.csv`
**Model script:** `/home/user/Ebola-Forecast-Claude-all-data-Full/reasoning/2026-08-18_spread-forecast-full_model.py`

- `forecast_date` = **2026-08-18** (run context)
- `anchor_date` = **2026-08-15** — INSP situation report N°093, reporting day 15 Aug 2026
  (4,945 cumulative confirmed / 2,325 confirmed deaths). §3.1.
- `source_countries` = **DRC** (Uganda's outbreak was declared over on 28 July 2026 — §2.1)
- Horizons `+1..+4` = **2026-08-23, 2026-08-30, 2026-09-06, 2026-09-13** (Sundays;
  `days_from_anchor` 8 / 15 / 22 / 29)
- 10 neighbours × 2 events × 4 horizons + 8 `ANY_NEIGHBOUR` rows = **88 rows**

This document forecasts **spillover risk to neighbours only**. It contains no forecast for
the DRC itself, and the DRC never appears as a `neighbour_country`.

---

## 1. Evidence base

### 1.1 In-repo (primary — every epidemiological figure below traces here)

| File | What was taken from it |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | National cumulative confirmed cases/deaths 2026-05-14 → anchor (**4,945 / 2,325**, CFR 47.0%). The anchor 21-day incidence (4,945 − 3,200 on 2026-07-25 = **1,745**); the WHO-window split point (3,802 on 2026-08-02 → 602 cases in 26 Jul – 2 Aug); the newest clean weekly rate (4,945 − 4,381 on 2026-08-09 over 6 days → **658 confirmed/wk**); and the calibration base (1,048 on 2026-06-21, Uganda's last confirmed case). |
| `data/processed/DRC_numerical_data_daily_metadata.json` | Anchor provenance: `insp_fallback` date 2026-08-15, values 4945/2325/1040, `https://insp.cd/sitrep-n093-mvebdb-15-08-2026/`, PDF `SitRep_MVEBDB_093_15_08_2026.pdf`, report number 93. Also the `insp_gap_fallbacks` entry identifying the CSV's 2026-08-06 row as a mis-parsed 24-hour-increment grid (§3.1). |
| `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda case series to 2026-07-28: cumulative 20 confirmed, **last new confirmed case 2026-06-21**, then 37 consecutive zero days to the dashboard cut-off. This zero is the calibration observation. |
| `data/processed/uganda/numerical_data_uganda_numerical_values.csv` | Uganda as of 2026-07-28: 20 confirmed, **15 imported / 5 local**, 2 deaths, 18 recoveries, **0 current admissions, 0 active contacts**, 831 contacts listed and all completed, 2,482 tested, 5,465 travellers screened, 2,105 inbound / 1,714 outbound travellers. |
| `data/processed/uganda/numerical_data_uganda_metadata.json` | `dashboard_as_of_date` 2026-07-28 (18 days stale at `forecast_date`). |
| `data/spread-summaries/spread_summary.json` | Per-country and per-health-zone `status`, first/last confirmed case dates and pathways; the DRC country record's INSP N°086–093 daily provincial splits; the **provincial cumulative series** used to build the 21-day profile (§3.3); Uganda's end-of-outbreak record; the newly affected **Bas Uélé** province and **Buta** health zone (12 Aug), **Tshopo health zone** (13 Aug), **Mabalako re-introduction** (12 Aug), the **Makiso-Kisangani** return to active (14 Aug) and **Ariwara** passing to silent (13 Aug). Also WHO weekly external situation report 12 (data as of 2026-08-02), still the newest WHO weekly, and its health-zone 21-day table. |
| `data/context-summaries/context_summary.json` | WHO risk assessment and the named cross-border corridors (#49); WHO preparedness prioritisation and readiness scores (#22); South Sudan (#111), Kenya (#159) and Bas-Uélé (#161) readiness records; Haut-Uélé surveillance quality to 15 Aug (#150, #171, #184, #185, #188); Tshopo surveillance quality to 15 Aug (#156); **Bas-Uélé transmitting no alert data at all (#186)**; **Africa CDC's contact-identification correction — reported 82.7% follow-up covers only 16,862 listed contacts against 78,000–118,000 expected, i.e. a true contact-tracing rate of 12–18% (#180)**; point-of-entry traveller volumes and refusals (#41, #76); provider non-payment and strikes hitting the points of entry and the Kasenyi treatment centre (#74); safe-burial coverage and the unswabbed body carried off at Tuluba, Isiro (#70, #176, #182); North Kivu security incidents at the Mukulia point of control (#179, #181, #187); Bafwasende insecurity (#189); Tshopo logistics gaps (#191). |
| `data/npi-summaries/npi_summary.json` | Point-of-entry/point-of-control activation, screening and alert handling day by day to 15 Aug (#13); WHO/Africa CDC travel-and-border guidance and the 18 countries with measures (#21, #65); the DRC–Uganda cross-border ETC/laboratory programme and the **inauguration of the 80-bed Kasenyi ETC on 9 Aug 2026** (#92); WHO 'Fleuve sans Ebola' river-operator training in Tshopo (#136); the Niania–Wamba axis movement closure and 21-day quarantine centre (#137, #138); **security reinforcement of the Nia-Nia control point on the Ituri/Haut-Uélé boundary, 15 Aug (#141)**; Tshopo isolation-facility construction (#140); Bas-Uélé preparedness mission (#126, #127); Ituri burial and body-interception figures (#4); North Kivu burial figures (#70). |
| `data/web_research/flexible_summary.json` | #5 Lancet Infect Dis stochastic SEIRD cross-border importation probabilities; #39 continental importation-risk and readiness ranking; #50 **WHO DON614 (1 Aug) and DON615 (14 Aug)** dating Uganda's declaration to 28 July and confirming the **second IHR Emergency Committee meeting on 18 August 2026**; #88 **the incidence-weighted force-of-infection hazard model (medRxiv, posted 12 Aug 2026)** used as external support for the connectivity kernel; #106 ECDC CDTR week 33 (published 14 Aug 2026) register of exported cases and medical evacuations; #103 the 2018–2020 North Kivu/Ituri historical benchmark; #22 BDBV natural history; #49 US CDC inter-case interval; #16 airline gateways; #91 European importation under expansion scenarios; #78 IOM multi-country mobility footprint; #80 refugee/reception-centre denominators; #83 Flowminder Kisangani connectivity; #84 REACH regional mobility; #9 mining/mobility (SSHAP); #61 EAC preparedness financing; #74 European traveller-screening policies; #95 IHR Temporary Recommendations for bordering states. |
| `data/web_research/other_findings_summary.json` | **#25 — the Kinshasa river alert RESOLVED NEGATIVE** (vessel with >200 passengers held 65 km from Kinshasa 6 Aug, released 7 Aug after all seven symptomatic passengers tested negative; permanent river inspection post established). #30 unresolved suspected imported case investigated in Israel (11 Aug). #3 Uganda border-closure trade impact. #10 the discrepancy over the basis of Uganda's 42-day declaration. |
| `data/web_research/effectiveness_summary.json` | #16 point-of-entry screening scale-up including the new permanent Congo-River inspection post and every-vessel inspection with health-declaration forms; #29 the Radio Okapi report of a two-week case-free run in **Aru** to 7 Aug (superseded by INSP's 9 Aug confirmation — §3.4); #9 containment of the Ugandan chain and Africa CDC's comparison of >40 contacts listed per patient in Uganda against ~10 in DRC. |
| `data/web_research/acceptance_summary.json` | #10 non-compliance with the border-market closure at Mpondwe-Lhubiriha (Uganda); #18 trust in Uganda's health ministry after the declaration; #31 resistance in Lubero/Musienene/Masereka (10 Aug). |
| `data/raw/bdbv2026_mobility_data/data/cross-border-movements/processed/cross_border__poe_passengers__static.csv` | **Observed** mean daily passengers at the 7 DRC→Uganda points of entry (4,357/day total) by DRC health zone. The script asserts these against `GATES["Uganda"]`. |
| `data/raw/bdbv2026_mobility_data/data/osrm/processed/osrm__travel_time__static.matrix.csv` | 519 × 519 OSRM road **travel-time** matrix (minutes), `retrieved_on 2026-03-17` — the effective-distance layer. |
| `data/raw/bdbv2026_mobility_data/README_bdbv2026_mobility_data.md` | Dataset provenance, units, missing-value conventions and caveats — used to decide what each mobility layer may and may not support. |
| `forecasts/underreporting/2026-08-18_full.csv` (sibling, same anchor) | DRC case reporting rate **0.439** (underreporting factor 2.28) against **0.440** last week — i.e. DRC ascertainment is flat, so the level effect cancels in the calibration (§4, uncertainty 4). |
| `forecasts/numbers/2026-08-18_full.csv` (sibling, same anchor) | DRC projected new confirmed cases +1..+4 = 803 / 778 / 814 / 853 per week (mean 812), used only as the **upside variant** in §6. Its Uganda rows (median 0 new cases, `hi50` 21 cumulative at +2..+4) are an independent consistency check on this forecast's Uganda probability. |
| `reasoning/2026-08-11_spread-forecast-full.md`, `forecasts/spread/2026-08-11_full.csv` | Prior run, used as a **prior only** — see §8 for what changed and why. |

Three mobility layers were again deliberately **not** used as risk drivers, on the README's
own caveats: `data/IDP` (coverage ends 2025-12-22, before the outbreak);
`data/flowminder_short_trips` (origin rows are duplicated cohort aggregates, not an OD
matrix); and the March 2026 Flowminder inflow/outflow pair (byte-identical, so unusable for
direction). The April 2026 Flowminder OD matrix is DRC-internal only and cannot score
cross-border coupling.

### 1.2 Web (method and historical precedent only — no current-outbreak figures taken online)

| Source | Used for |
|---|---|
| Iannelli, Koher, Brockmann et al., *Inferring country-specific import risk of diseases from the world air transportation network*, PLOS Comput Biol 20(1):e1011775, `https://doi.org/10.1371/journal.pcbi.1011775` (accessed 2026-08-18) | The **effective-distance import-risk framework**: `d_eff = d0 − ln(P)`, import probability declining in effective distance, with a fixed-throughput exit probability at each node given by its own weight relative to its downstream catchment. Source of the **catchment normalisation** `D_g` in §4. |
| **Althaus CL, *Ebola superspreading*, Lancet Infect Dis 2015;15(5):507–508, `https://www.thelancet.com/journals/laninf/article/PIIS1473-3099(15)70135-0/fulltext` (accessed 2026-08-18)** | **New this week.** The Ebola-specific offspring-distribution dispersion parameter **k = 0.18 (95% CI 0.10–0.26)**, mean 0.95 (0.57–1.34), fitted to the Faye et al. Guinea transmission trees (152 individuals, **72% of whom generated no further case**). Replaces the k = 0.5 used in the 2026-08-11 run and narrows the `q_j` interval (§4). |
| Toth, Gundlapalli, Khader, Pettey, Rubin, Adler & Samore, *Estimates of Outbreak Risk from New Introductions of Ebola with Immediate and Delayed Transmission Control*, Emerg Infect Dis 21(8), Aug 2015, `https://wwwnc.cdc.gov/eid/article/21/8/15-0170_article` (accessed 2026-08-18) | The R values used with Althaus's k: **R₀ = 2.9–3.0** for an unrecognised traveller then **R_c = 0.3** under control; immediate control R = 0.3 throughout. Verified this run: the paper's own k grid is {0.1, 1, 10}, which is why the disease-specific k = 0.18 is preferred. |
| Ebola outbreak in DRC and Uganda, ECDC, `https://www.ecdc.europa.eu/en/ebola-outbreak-democratic-republic-congo-and-uganda`; CDC MMWR 68(50), `https://www.cdc.gov/mmwr/volumes/68/wr/mm6850a3.htm` (accessed 2026-08-18) | **Historical spillover precedent**: the 2018–2020 DRC Nord-Kivu outbreak (~3,470 cases) on the same border produced only **4 confirmed exported cases into Uganda** in ~23 months (≈0.04 detected exportation events/week) and **zero** into Rwanda, Burundi, South Sudan or Tanzania. The low-end reality check in §6. |

Method figures brought from the web are cited at the point of use; no current-outbreak count,
date or status in this document comes from the web. (The `epistorm.github.io/EBV2026`
spread-risk pages surfaced in search were **not** opened, precisely because they carry
current-outbreak figures.)

---

## 2. Frame — source set, neighbour set, exclusions

### 2.1 Uganda is still not a source country

The task frame names DRC **and Uganda** as affected, with the instruction to adjust the set
if it changes. It has changed, and the change has held for a third consecutive run:

1. `spread_summary.json` (Uganda country record): `status` = **`"ended"`**, last confirmed
   case **2026-06-21**; Uganda's Ministry of Health declared the outbreak over on
   **28 July 2026** (Africa CDC executive brief No. 71), and briefs No. 74–77 and 79–**83**
   (30 Jul – **8 Aug**, the newest in-repo Uganda record) each retain Uganda's figures "only
   as historical cumulative totals" and exclude them from DRC operational indicators.
2. `flexible_summary.json` #50 — **WHO DON614 (1 August 2026) and DON615 (14 August 2026)**:
   WHO monitoring continues for 42 days from Uganda's outbreak end declaration date of
   **28 July 2026**. This is WHO itself dating the declaration.
3. Uganda's own dashboard: 0 current admissions, 0 active contacts, all 831 contacts
   completed 21-day follow-up.

Therefore:

- **`source_countries` = `DRC`** — the only country with an ongoing outbreak.
- **Uganda is a forecast target.** Any further confirmed case there is a *re-introduction*,
  which is exactly the `imported_case` event. Omitting Uganda would drop the single
  highest-risk country in the region, which both WHO (2 Aug) and Africa CDC (every brief to
  8 Aug) continue to identify as such.

### 2.2 Neighbour set (10 countries)

The union of DRC's and Uganda's land-border neighbours minus the **affected** set (now DRC
alone) — static border geography, used only to enumerate the set:

**Uganda, South Sudan, Rwanda, Burundi, Central African Republic, Republic of the Congo,
Tanzania, Zambia, Angola** — plus **Kenya**.

**Kenya is retained although it has no DRC land border.** It is a second-order neighbour via
the Uganda transit corridor: SSHAP's Ituri briefing (flexible_summary #9) records that the
Goli–Mahagi–Bunia road links Ituri to Uganda **and Kenya** with prevalent informal trade;
WHO's prioritisation framework places Kenya in **Priority 2**, and WHO assessed Kenyan
isolation units and finalised SOPs on 12 July 2026 "to strengthen readiness for a potential
importation event", with a repeat readiness assessment completed by 2 August 2026; the
continental importation ranking (#39) lists Kenya among the high-risk destinations and the
airline-gateway analysis (#16) among the higher-probability gateway countries; IOM's
11-country mobility footprint (#78) includes Kenya. It was also in the three prior runs'
neighbour sets, so retaining it preserves comparability. Its coupling is modelled as
attenuated Uganda land transit plus the largest hub term after Uganda — **and its inclusion
is flagged as a structural prior** (§9).

### 2.3 Exclusions

- **France** (imported case 2026-06-24; recovered, discharged 4 Jul, no secondary
  transmission), **Germany** (two medevacs: a US health worker transferred 18 May 2026 and
  discharged from Charité on 6 June; a US humanitarian logistics worker from Bunia evacuated
  to Frankfurt on 13 July), **Czechia** (one US-national contact transferred),
  **United Kingdom** (asymptomatic precautionary evacuation of a UK resident, 21 July) and
  the **unresolved Israeli alert of 11 August**: isolated imported cases, medical evacuations
  or unresolved alerts with **no border adjacency** — excluded by definition (ECDC CDTR week
  33, in-repo #106; other_findings #30). All are used as *evidence* for `q_j` in §4: none has
  produced a secondary case.
- **Ethiopia, South Africa, Nigeria** and the rest of the continental high-risk list (#39):
  no DRC land border and, unlike Kenya, no documented direct overland corridor from the
  affected provinces. Excluded.
- **Kinshasa, Bas-Uélé and other DRC provinces**: internal, not neighbour countries. Used as
  leading indicators (§7).

---

## 3. Anchor and the state of the source epidemic

### 3.1 Anchor and data-quality handling

`DRC_numerical_data_daily.csv` carries **4,945** confirmed on the row labelled
**2026-08-15**; the metadata's `insp_fallback` block records date 2026-08-15, values
4945 / 2325 / 1040, `post_url https://insp.cd/sitrep-n093-mvebdb-15-08-2026/`, report number
93; and `spread_summary.json` attributes exactly those figures to "INSP's situation report
N°093 for the reporting day of 15 August 2026", setting the DRC record's
`last_confirmed_case_date` to 2026-08-15. CSV row date and INSP reporting day therefore
**agree this week** — unlike the 2026-08-11 run, where 4,209 sat on a row labelled 2026-08-08
but belonged to the 7 August reporting day. Anchor = **2026-08-15**.

Three data-quality flags, all handled explicitly and none used as an input:

- Rows **2026-08-12 / 13 / 14** carry the **death** cumulative in the `recovered` column
  (2,184 / 2,214 / 2,272 — which match INSP N°090–092 exactly) and an unidentified value in
  the `deaths` column (634 / 749 / 777). Only the confirmed-case column of those rows is
  used, and it matches INSP (4,665 / 4,727 / 4,843).
- The row labelled **2026-08-08** carries 4,209, the 7 August reporting-day figure; INSP
  N°086 for 8 August gives 4,294. The model's weekly-rate calculation therefore uses the
  2026-08-09 row (4,381) over six days rather than the 08-08 row, and cites 4,294 only as a
  cross-check.
- The row labelled **2026-08-06** (5 / 53 / 3 / 4 / 2) is a mis-parsed grid of 24-hour
  increments (metadata `insp_gap_fallbacks`, SitRep N°084, true cumulative 4,120 / 1,887).
  Not used.

### 3.2 State of the epidemic at the anchor

| Quantity (all in-repo) | Value |
|---|---|
| Anchor | INSP SitRep N°093, reporting day **2026-08-15** |
| Cumulative confirmed cases / deaths | **4,945 / 2,325** (CFR 47.0%) |
| New confirmations on the anchor day | 101 (Ituri 89, North Kivu 8, Haut-Uélé 3, Tshopo 1) |
| Weekly confirmed incidence | **651/week** (4,294 on 8 Aug → 4,945 on 15 Aug), up from 546 and 548 in the two preceding weeks; the highest single day of the outbreak was **118 on 11 August** |
| Confirmed cases in the 21 days to the anchor | **1,745** (4,945 − 3,200 on 25 Jul). Last week's 1,942 was inflated by the 22 July database-harmonisation jump of +369 inside that window; the **artifact-corrected** comparison is 1,573 → **1,745, +11%** |
| Affected provinces / health zones | **6 provinces, 55 of 151 health zones** (Ituri 28/36, North Kivu 12/34, Haut-Uélé 6/13, Tshopo 7/23, South Kivu 1/34, **Bas Uélé 1/11**), 246 of 3,104 health areas |
| Newly affected in the week | **Bas Uélé province / Buta health zone** (12 Aug, onset 1 Aug, community death confirmed post-mortem — the sixth province); **Tshopo health zone** (13 Aug); re-introductions in **Mabalako** (North Kivu, 12 Aug, 60 days after its closed episode) and **Gety** (Ituri, now 4 cases); **Makiso-Kisangani** returned from silent to active (14 Aug) |
| Newly silent | **Ariwara** (Ituri) passed the 21-day threshold on 13 Aug — 26 days since its last case at the anchor |
| WHO overall risk | **Very high nationally; risk of further national and international spread high; low globally.** PHEIC in force since 16 May 2026; Africa CDC PHECS since 18 May; Africa CDC risk level **HIGH**. WHO SitRep 12 (2 Aug, still the newest weekly): largest BDBV outbreak ever recorded, second-largest Ebola outbreak in history, **"still in an expansion phase"**, but **"no new international spread was detected during the reporting period"** |
| Next decision point | **Second IHR Emergency Committee meeting 18 August 2026** — `forecast_date` itself — with an updated Rapid Risk Assessment, re-confirmed by WHO DON615 on 14 August |

**WHO's named cross-border corridors** (SitRep 11 and 12, via `spread_summary.json`): the
**Ariwara–Aru–Mahagi corridor** towards Uganda's West Nile region *and onward to Eastern
Equatoria State, South Sudan*; **Bunia–Nizi–Mahagi**; **Bunia–Tchomia (Lake Albert)**; and
**Beni–Kasindi**. Internally: Butembo–Beni–Goma, Bunia–Komanda–Mambasa–Nia-Nia–Kisangani, and
Bunia–Mongbwalu–Wamba–Isiro. **Every cross-border route WHO names points at Uganda or South
Sudan.**

**The four signals that drive this week's forecast.**

1. **The epidemic crossed into a sixth province, on the CAR-facing axis.** Buta (Bas Uélé)
   confirmed a community death on 12 August with an estimated onset of **1 August** — an
   eleven-day onset-to-confirmation delay in a province that, per INSP's own reports of
   13, 14 and 15 August, **transmits no alert data at all** ("the alert data of Bas-Uélé are
   not available for the period considered") and does not appear in the point-of-entry table.
   Buta lies on National Route 4 and is **448 minutes' road time from Bondo** and 464 from
   Bili — against the 716 minutes from Isiro that was the nearest active zone to a CAR
   gateway last week. The CAR trigger flagged in last week's §7 has fired.
2. **Kisangani returned to active transmission.** Three distinct health zones of a city of
   about 1.6 million at the head of Congo-River navigation confirmed in three consecutive
   days: **Kabondo 12 Aug** (N°090), **Tshopo health zone 13 Aug** (N°091, newly affected),
   **Makiso-Kisangani 14 Aug** (N°093 footnote, ending its silence since 11 July). Tshopo
   transmitted **no alert data at all** on 13, 14 or 15 August and has 7 of 20 points of
   control activated (35.0%) with 57.1% reporting completeness.
3. **The Uganda/South Sudan West Nile belt is the coolest part of the epidemic.** Ariwara went
   **silent** (26 days at the anchor), Mahagi is at 19 days, Adja 20, Boga 25 (silent), Logo
   12; only Aru (6 days), Aungba (1 day), Gety (1 day) and Tchomia (2 days) remain live.
   Ituri's share of national 21-day incidence fell from **83.2% to 77.1%** and the epicentre
   is concentrating on interior zones — Bunia, Rwampara, Nizi, Mongbwalu, Mangala — not
   frontier ones. North Kivu rose from 13.0% to **16.6%** and Haut-Uélé from 3.6% to **5.7%**.
4. **The border filter is nominally wide but operationally degrading.** At the anchor, 94 of
   107 planned points (87.9%) were activated — Ituri 60/60, North Kivu 18/18, South Kivu 9/9,
   but **Tshopo only 7/20 (35.0%)**, and **Haut-Uélé is absent from the national count
   altogether** because a providers' strike over non-payment deprived six of its points of
   control of reporting (it stands at 10 of 38 activated, 26.3%, and notified **no alert at
   all** at its points of entry on 14 August). 298,850 people passed through the reporting
   points on 15 August at a 97.5% screening rate, producing **nine alerts nationally**; of
   four bodies intercepted in Ituri, **three were swabbed (75%)**. Non-payment strikes also
   closed the **Kasenyi treatment centre**'s reporting on 12 August and slowed decontamination
   and ring-opening in Ituri and Haut-Uélé.

**Aggravating context (in-repo).** Africa CDC's **10 August correction is the single most
important surveillance fact of the week**: the reported 82.7% contact follow-up covers only
the 16,862 contacts actually listed, against **78,000–118,000 expected** for the 1,958 cases
of the previous three weeks — about eight contacts listed per case against a target of 40–60,
so the true contact-tracing rate is **12–18%**. Community deaths continue to dominate
detection (38 of 58 confirmed deaths on 14 August); safe burials keep failing to community
resistance, and on 15 August a body was **carried off unswabbed** at Tuluba (Isiro);
authorities themselves assaulted providers at the Mukulia point of control in North Kivu;
Haut-Uélé's health-facility infection-prevention scores ran 29–68% with proven exposure risk
in six structures; insecurity is growing at Baego (Bafwasende). Displacement, artisanal gold
mining with seasonal labour mobility, and repatriation of the dead for burial in home
villages (handling of corpses carried an adjusted odds ratio of **3.83** in the 2007–08
Uganda BDBV outbreak, #22) all persist.

**Mitigating context new this week.** The **Kinshasa river alert resolved negative** — the
vessel with more than 200 passengers held 65 km from Kinshasa on 6 August was released on
7 August after all seven symptomatic passengers tested negative — and it produced a
**permanent river inspection post**, with every downstream vessel now inspected and
health-declaration forms recording departure time, passenger numbers and health concerns
(other_findings #25; effectiveness #16). The **80-bed Kasenyi Ebola treatment centre was
inaugurated on 9 August** on the Lake Albert crossing opposite Ntoroko, and the **Nia-Nia
control point on the Ituri/Haut-Uélé boundary was security-reinforced on 15 August** with
support from the 32nd military region. Isolation construction advanced at Kabondo, Madula
and Simisimi (Tshopo). Africa CDC's Director-General contrasted Uganda's >40 contacts listed
per patient with DRC's ~10 — evidence that Ugandan ascertainment is genuinely high.

### 3.3 The 21-day zone profile — rebuilt without the roll-forward approximation

The 2026-08-11 run rolled WHO SitRep 12's 21-day provincial totals forward five days and had
to split a national increment on WHO's provincial shares. With WHO's newest weekly still
dated 2 August, that roll would now be **thirteen** days — too much. Instead the provincial
21-day totals are built **directly from INSP provincial cumulatives** in
`spread_summary.json`:

| Province | cum. 25 Jul | cum. 15 Aug (N°093) | 21-day (26 Jul – 15 Aug) | share |
|---|---|---|---|---|
| Ituri | 2,850 (residual) | 4,194 | **1,344** | 77.1% |
| North Kivu | 306 (= 314 on 26 Jul − 8 that day) | 596 | **290** | 16.6% |
| Haut-Uélé | 38 (= 39 − 1) | 138 | **100** | 5.7% |
| Tshopo | 5 | 13 | **8** | 0.5% |
| Bas Uélé | 0 | 1 | **1** | 0.1% |
| South Kivu | 1 | 1 | **0** | 0.0% |
| **Total** | **3,200** (national series) | **4,945** | **1,743** → rescaled to **1,745** | |

The six provincial differences sum to 1,743 against the national 4,945 − 3,200 = **1,745**;
the two-unit gap is exactly the North Kivu over-count INSP corrected on 4 August. Ituri's
2,850 is the residual against the national 25 July cumulative — a **stated approximation**,
the only one left in the provincial layer.

Within-province **composition** is a weighted blend of WHO SitRep 12's health-zone 21-day
table (weight 602/1745 = **0.345**, the 26 Jul – 2 Aug share of the window's case mass) and
INSP's zone-level daily breakdowns for 3–15 August (weight **0.655**). The INSP sample is
206 Ituri cases (the complete per-zone breakdowns of 12, 13 and 15 August plus the
individually recorded border-belt confirmations of 3, 5, 9 and 14 August), 60 North Kivu cases
and 49 Haut-Uélé cases. The 11 August report names ten Ituri zones without per-zone counts
and is deliberately **not** allocated. Tshopo (8 cases) and Bas Uélé (1) are enumerated in
full and use the INSP enumeration alone; the one unnamed Tshopo case of 6 August is assigned
to Bafwasende — a stated approximation worth one case.

Resulting top zones: **Bunia 411 · Rwampara 222 · Nizi 172 · Katwa 168 · Mangala 89 ·
Mongbwalu 79 · Nia-Nia 76 · Bambu 57 · Fataki 43 · Wamba 41 · Beni 40 · Musienene 33 ·
Isiro 31 · Butembo 30**. Border-belt weights: Tchomia 20, Gety 13, Aru 9, Aungba 6, Logo 5,
Adja 3, Ariwara 2, Mahagi 1, Boga 0; Beni 40, Butembo 30, Musienene 33, Kyondo 6,
Mabalako 3, Lubero 0.4; Isiro 31, Wamba 41, Boma Mangbetu 13, Pawa 13, Gombari 1, Rungu 1;
Kabondo 2, Bafwasende 2, Makiso-Kisangani 1, Tshopo HZ 1, Wanie-Rukula 1; Buta 1.

### 3.4 One source conflict, reconciled

`effectiveness_summary.json` #29 (Radio Okapi, 11 August) reports that **Aru** had recorded
no new case for about two weeks on data to 7 August. INSP SitRep N°087 records a **new
confirmed case in Aru on 9 August**, and N°083 one on 5 August. Per the instruction to trust
the more authoritative source on matching dates, INSP is used: Aru's last confirmed case is
**2026-08-09**, six days before the anchor. The Radio Okapi observation is retained as
qualitative evidence that Aru's incidence is low, which the profile reflects (weight 9 of
1,745).

---

## 4. Method — force-of-importation survival model

Full implementation and all parameter values:
`reasoning/2026-08-18_spread-forecast-full_model.py`.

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
  the in-repo PoE file (Kamango/Busunga 1,308; Mutwanga/Mpondwe 1,047; Mahagi/Goli 593;
  Aru/Vurra 566; Ariwara/Odramacaku 448; Boga/Ntoroko 264; Binza/Busanza 131 — the script
  asserts these against the file; Tchomia's Lake Albert boat traffic at 150 is a prior). For
  every other neighbour `s_g` is a **structural prior** on the same passengers/day scale,
  **unchanged since the 2026-08-04 run** so that week-on-week movement is driven by
  epidemiology, not re-tuned priors.
- `D_g` implements the effective-distance model's fixed-throughput exit logic: a border post's
  daily traffic is shared among the origin zones that can reach it, so a high-volume post in
  a dense road network (Goma–Gisenyi, Kinshasa–Brazzaville) offers only a small share of its
  traffic to a distant origin zone. Without `D_g` the model attributed almost as much
  coupling to Rwanda as to Uganda, contradicting WHO's corridor assessment.
- `chi_prov` = **exit-control multiplier**: Ituri / North Kivu / South Kivu **1.00** (100% of
  planned points activated at the anchor), **Haut-Uélé 1.25** (10/38 = 26.3%, no alert
  notified at its points of entry on 14 Aug, strike-suppressed reporting on 15 Aug, contact
  follow-up 61.6–61.8% — the weakest of the provinces), **Tshopo 1.15** (7/20 = 35.0%,
  completeness 57.1%, no alert data transmitted 13–15 Aug), **Bas Uélé 1.35** (new this week:
  every alert indicator "not available" since it became affected, absent from the
  point-of-entry table, dependent on Tshopo for laboratory confirmation). The *direction* is
  evidenced; the *magnitude* is a **structural prior**, and deliberately modest because
  point-of-entry screening yields almost nothing anywhere — nine alerts nationally out of
  298,850 crossings on 15 August, and WHO recorded on 2 August that "no confirmed case was
  identified through point-of-entry or point-of-control screening during the reporting
  period".
- `tau` = 450 minutes (≈ one long day's driving). Swept over 300/450/600/900 — §6. External
  support for a connectivity kernel of this kind, new in-repo this week: the incidence-weighted
  force-of-infection hazard model (medRxiv, posted 12 Aug 2026, flexible_summary #88) beat a
  no-connectivity baseline on top-10 hit rate (42.6% vs 29.5%) across eight weekly rolling
  origins, with a positive force-of-infection coefficient (β = +0.357, 95% CrI 0.16–0.55) and
  kernel-choice stability (Spearman ρ 0.90–0.99) — while cautioning that connectivity terms
  sharpen only the top of the ranking.

**Hub channel.** `H_j` is a **structural prior** on the relative volume of long-range travel
out of the affected region into country *j* (regional trunk road + air + river), normalised to
Uganda = 1.00: Kenya 0.25, Rwanda 0.18, Republic of the Congo 0.14, South Sudan 0.12,
Tanzania 0.10, Zambia 0.06, Angola 0.06, Burundi 0.05, CAR 0.03. Uganda dominates because
Kampala is the market and medical-referral destination for Ituri and North Kivu and because
this is the channel that actually produced the 2026 Kampala cluster (cases moved ~1,000 km
from Ituri to Kampala, not across the adjacent border). **`H` is unchanged this week,
including the Republic of the Congo's 0.14** — the value raised last week on the Kinshasa
vessel alert. The week's river-channel evidence is genuinely two-sided and nets out: the alert
that motivated the increase **resolved negative** and produced a permanent inspection post
with every downstream vessel now checked, while Kisangani simultaneously returned to active
transmission in three zones. `phi` = 0.50 (structural prior; swept 0.3/0.5/0.7).

**Ascertainment.** `alpha_j` = P(an importation is detected *and* laboratory-confirmed inside
the horizon). Because the forecast event is a *detected* confirmed case, better surveillance
raises it. **Structural prior** from the in-repo WHO readiness evidence, **unchanged** because
WHO published no new weekly situation report in the week to the anchor (the newest remains
report 12, data as of 2 August): Uganda 1.15 (32 PoEs screening, mobile laboratories at Bwera
and Arua, mandatory digital Passenger Locator Forms, 42-day post-declaration WHO monitoring,
and >40 contacts listed per patient against DRC's ~10), Rwanda 1.12, Kenya 1.12, Zambia 1.05
(all three completed repeat readiness assessments by 2 Aug), Tanzania 1.00, Angola 0.95,
Republic of the Congo 0.90, South Sudan 0.85, Burundi 0.80, CAR 0.70 (the three largest
readiness gaps per #39). The average readiness score across WHO Priority 1 and 2 countries
has been **flat at 58% since 31 May 2026**, with 31 of 47 Member States having updated their
assessment.

**Calibration of the single absolute scale `kappa`.** Uganda has detected **no importation
since its last confirmed case on 21 June 2026** — 55 days = **7.857 weeks** to the anchor —
while DRC confirmed incidence rose from 1,048 to 4,945. With 0 events the Jeffreys
Gamma(0.5, 7.857) posterior mean *window-average* weekly hazard is 0.5/7.857 = **0.0636/wk**
(down from 0.0745 last week: one more zero week). `kappa` is solved so that `lambda_Uganda`,
evaluated on a reconstructed window-average profile, equals it. The reconstruction uses the
zone set affected by the window midpoint (19 July 2026; `first_case_date ≤ 2026-07-19`) with
anchor relative shares, rescaled to the window-average 21-day incidence
(4,945 − 1,048)/7.857 × 3 = **1,488**.

**Current-level forward scaling (new this week).** `A_z` is *measured* over the 21 days to the
anchor, whose mean weekly rate (1,745/3 = **582/wk**) trails a still-growing epidemic by about
ten days; using it as the forward level biases every hazard down. The forward activity **level**
is therefore refreshed to the most recent weekly rate from the same in-repo daily series,
(4,945 − 4,381)/6 × 7 = **658 confirmed/wk** (cross-check via INSP N°086 for 8 August:
(4,945 − 4,294)/7 × 7 = 651/wk) — a growth factor of **1.131** applied to both channels, with
the 21-day window still supplying the zone **composition**. This lifts the
forward/calibration activity ratio from 1.17 to **1.33**. The unscaled variant and a variant
scaled to the sibling in-repo case forecast (812/wk) are both reported in §6.

**Reconciliation with the published model.** Chamla, Belizaire, Co, Jinadu, Mamadu and
Atagbaza (WHO), *Size of the 2026 Ebola outbreak and risk of cross-border spillover from
Bundibugyo virus in Ituri Province, DR Congo*, **Lancet Infect Dis, 25 June 2026**,
`doi:10.1016/S1473-3099(26)00320-8` (in-repo #5) reports 12-week importation probabilities
**Uganda 94.2%, South Sudan 69.3%, Rwanda 8.6%, Burundi 2.0%** → constant weekly hazards
0.2373, 0.0984, 0.00749, 0.00168. The published forecast is a **log-space blend**:

| | model h/wk | Lancet h/wk | weight on model | blended h/wk | 4-week P |
|---|---|---|---|---|---|
| Uganda | 0.0843 | 0.2373 | **0.80** | 0.1037 | 0.355 |
| South Sudan | 0.0104 | 0.0984 | 0.50 | 0.0319 | 0.122 |
| Rwanda | 0.0256 | 0.00749 | 0.50 | 0.0138 | 0.054 |
| Burundi | 0.0040 | 0.00168 | 0.50 | 0.0026 | 0.010 |

Weights are **unchanged**: Uganda 0.80 on the model, because Uganda's own realised record is
direct evidence and *is* the calibration target — the Lancet hazard implies
P(0 events in 7.857 weeks) = 0.12, so it is discounted but not ignored; 0.50 for South Sudan,
Rwanda and Burundi, where neither estimate has a realised event to anchor it. The blend also
fixes a known weakness: the OSRM car profile under-states travel time on the
conflict-affected Butembo–Beni–Goma road, so the raw model over-weights Rwanda (0.026/wk)
relative to South Sudan (0.010/wk) — the opposite of both WHO's corridor assessment and the
Lancet ordering. The blend restores South Sudan ≫ Rwanda. For the six neighbours the Lancet
does not cover, the model hazard is published unchanged.

**Consistency of the published Uganda hazard with the observed zero.** At h = 0.1037/wk,
P(0 importations in 7.857 weeks) = **0.42** — fully compatible with what actually happened. At
the Lancet hazard it would be 0.12.

**Local transmission.** An importation in week *i* yields a **detected** onward generation by
week *k* with probability `q_j · f(k−i)`, so
`P_local_j(k) = 1 − PROD_{i≤k} (1 − h_j·q_j·f(k−i))`.

- `q_j` = P(≥1 secondary case | one detected introduction). For a negative-binomial offspring
  distribution `P(≥1 secondary) = 1 − (1 + R/k)^(−k)`. **This week the dispersion parameter
  is the Ebola-specific empirical estimate `k = 0.18` (95% CI 0.10–0.26) of Althaus (Lancet
  Infect Dis 2015), fitted to the Faye et al. Guinea transmission trees where 72% of
  individuals generated no further case** — replacing the `k = 0.5` of the 2026-08-11 run,
  which was picked from Toth et al.'s illustrative grid {0.1, 1, 10} rather than from Ebola
  data. With k = 0.18 and Toth et al.'s R values the interval narrows and falls to
  **0.162** (R = 0.3, immediate isolation) — **0.400** (R = 2.9, delayed recognition). `q_j`
  is placed in that interval by readiness: Rwanda 0.17; Uganda, Kenya 0.18; Tanzania, Zambia,
  Angola 0.20; Republic of the Congo 0.24; South Sudan, Burundi 0.32; **CAR 0.36** (largest
  readiness gap). The revision is corroborated by the realised in-repo record: about **18
  detected introductions of infected people** in this outbreak (Uganda 15, Germany 2
  medevacs, France 1 — the Czech transfer was a contact and the UK evacuation an
  asymptomatic precaution, neither a confirmed case) have produced onward transmission in
  essentially **one** chain — Uganda's
  5 locally acquired cases, four of them health workers of the facility that admitted case 1 —
  an empirical per-introduction rate of roughly **0.05–0.20**, at or below the interval's
  lower bound. The chosen values sit above that point estimate deliberately, because the
  denominator of *detected* introductions is biased toward well-managed cases while the
  introductions that matter for local transmission are the undetected ones.
- `f(d)` = P(the onward generation is confirmed within *d* further weeks) = **[0.05, 0.35,
  0.72, 0.90]**, from BDBV mean incubation **6.3 days** (Bongiovanni et al., Int J Infect Dis,
  in-repo #22) plus the **10–16 day** average inter-case interval reported by US CDC (MMWR,
  11 Jun 2026, #49). A second-generation case is therefore typically confirmed ~2 weeks after
  its index — which is why every `local_transmission` curve is near the floor at +1 and only
  becomes material at +3/+4.

**`ANY_NEIGHBOUR`** = `1 − PROD_j (1 − p_j)`, computed on the **unrounded** model values
(several neighbours sit below the 0.01 reporting floor, so multiplying floored values would
manufacture a spurious aggregate — ten floors of 0.01 alone would read as 0.10), then clipped
into `[max_j p_j , SUM_j p_j]` of the published rows so the aggregate stays coherent with
them. **Assumption: approximate independence across neighbours.** This over-states the union:
a regional surge, or one index case travelling onward through two countries
(Ituri → Uganda → Kenya is the obvious case), correlates the risks. The clip guarantees
`max_i p_i ≤ ANY ≤ Σ_i p_i` at every horizon (verified twice — §6).

**Reporting floor.** Probabilities are published to 2 dp with a floor of **0.01**. For
Burundi, CAR, Zambia, Angola and Tanzania, and for most `local_transmission` cells, the model
value is below 0.005; **0.01 there should be read as "at or below one percent", not as a
precise estimate**. No event here is judged impossible and none certain.

---

## 5. Per-neighbour driver assessment

Unrounded model diagnostics (from the script). `T_min` is the road travel time from the
nearest **weighted active** DRC health zone to that neighbour's nearest border gateway;
`d_last` is that zone's days-since-last-confirmed-case at the anchor; `L/L_UGA` is the land
coupling relative to Uganda's calibration value.

| Neighbour | nearest weighted zone → gateway | T_min (min) | d_last | L/L_UGA | h/wk | **+4 imported** | **+4 local** |
|---|---|---|---|---|---|---|---|
| Uganda | Ariwara → Ariwara (Aru → Aru also 0) | **0** | 26 (Aru **6**) | 1.323 | 0.1037 | **0.35** | 0.04 |
| South Sudan | Ariwara → Ariwara; Aru → Aru | **0** | 26 (Aru **6**) | 0.281 | 0.0319 | **0.12** | 0.02 |
| Rwanda | Lubero → Goma | 206 | 13 | 0.586 | 0.0138 | **0.05** | 0.01 |
| Kenya | (no land border; Uganda transit) | – | – | 0.079 | 0.0127 | **0.05** | 0.01 |
| Republic of the Congo | Buta → Gemena (real route is the river) | 1,030 | 3 | 0.003 | 0.0047 | 0.02 | 0.01 |
| Tanzania | Lubero → Uvira | 456 | 13 | 0.017 | 0.0041 | 0.02 | 0.01 |
| Burundi | Lubero → Uvira | 456 | 13 | 0.115 | 0.0026 | 0.01 | 0.01 |
| Zambia | Lubero → Pweto | 1,472 | 13 | 0.005 | 0.0025 | 0.01 | 0.01 |
| Angola | Lubero → Kahemba | 2,289 | 13 | 0.001 | 0.0021 | 0.01 | 0.01 |
| CAR | **Buta → Bondo** (was Isiro → Bili, 716) | **448** | **3** | 0.016 | 0.0011 | 0.01 | 0.01 |

**Uganda — 0.10 / 0.20 / 0.28 / 0.35 (imported); 0.01 / 0.01 / 0.02 / 0.04 (local).**
By far the highest, and down one step from 0.40 last week.
*Down:* the **7.9-week zero** is the load-bearing observation and is the calibration anchor —
an eighth consecutive week with no detected importation anywhere in the region pulled `kappa`
down 15%. Around 3,900 confirmed DRC cases have accrued during that window with zero detected
Ugandan importation, against 15 detected importations during the ~1,000 cases before the
27 May border closure. Official crossings have been closed to non-essential travel since
27 May (last confirmed in force 19 July); 32 PoEs screening; mobile laboratories at **Bwera
and Arua**; holding facilities and mandatory digital Passenger Locator Forms; the DRC–Uganda
90-day cross-border plan whose **80-bed Kasenyi ETC was inaugurated on 9 August** directly
opposite Ntoroko; the Aru cross-border ETC; >40 contacts listed per patient; and WHO's 42-day
post-declaration monitoring running to ~8 September, i.e. across horizons +1 to +3, which
keeps ascertainment high until 8 September. Compositionally, the **Ituri West Nile belt has cooled**: Ariwara
is silent (26 days), Mahagi 19, Adja 20, Boga 25. Part of the fall is also a **data
correction** — last week's 21-day incidence of 1,942 was inflated 24% by the 22 July
harmonisation jump; the artifact-corrected forward/calibration ratio moved 1.11 → 1.33, not
1.38 → 1.33.
*Up:* four of the seven observed PoE zones sit in currently affected or recently affected
health zones, and `T_min` = 0, which only South Sudan shares. **Tchomia** (weight 20, last
case 2 days before the anchor) faces Ntoroko across Lake Albert; **Aungba** (1 day) and
**Gety** (1 day) are live; **Aru** confirmed on 9 August. The Uganda channel's gate
composition has **shifted north-east to south**: Kamango/Busunga now carries **28.4%** and
Mutwanga/Mpondwe **21.5%** of the coupling — half of it — against Mahagi 15.0%, Aru 13.1%,
Ariwara 9.9%, Boga 6.3%, Tchomia 4.2%, Binza 1.7%. That is the **Beni–Kasindi corridor** WHO
names, and North Kivu's share of national incidence rose to 16.6% with Beni, Katwa, Butembo
and Musienene all confirming on the anchor day and **Mabalako re-introduced on 12 August**
(174 minutes from Kamango). Realised precedent remains the strongest of any neighbour: 15
detected imported cases, roughly ten times the per-case exportation rate of the 2018–2020
Nord-Kivu outbreak. WHO notes "possible informal cross-border movement **linked to the border
closures**", FEWS NET records that the closure pushed West Nile trade informal, and
acceptance #10 records non-compliance with the border-market closure at Mpondwe-Lhubiriha —
the closure displaces rather than eliminates the flow.
*Net:* 0.35 at +4, between the mobility model calibrated on the zero (0.30) and the Lancet's
four-week equivalent (0.66), and self-consistent with the observed zero (P(0 in 7.9 wk) =
0.42). The sibling in-repo numbers forecast independently puts Uganda's cumulative 75th
percentile at 21 cases (i.e. one new case) by +2 through +4, implying P(≥1) between 0.25 and
0.50 — 0.35 sits inside that.

**South Sudan — 0.03 / 0.06 / 0.09 / 0.12; local 0.01 / 0.01 / 0.01 / 0.02.**
The clear second.
*Up:* the only country besides Uganda that WHO names as at high risk of importation, with the
Ariwara–Aru–Mahagi corridor running "onward to **Eastern Equatoria State**". `T_min` = 0 via
two frontier gateway zones. **Haut-Uélé keeps consolidating**: its share of national 21-day
incidence rose from 3.6% to 5.7% (+58% relative), **Wamba is now the province's largest zone**
(weight 41, 12 confirmations on 14 August alone, last case 1 day before the anchor), Isiro
confirmed on the anchor day itself, Pawa 2 days and Boma Mangbetu 3. Haut-Uélé now supplies
6.4% of South Sudan's land coupling and 18.9% of CAR's. The province sits on WHO's
Bunia–Mongbwalu–Wamba–Isiro corridor pointing at the Aba/Faradje/Dungu frontier, and
**Gombari** — affected since 5 August — is only 231 minutes from Faradje and 245 from Dungu.
Its border filter is the weakest in the country (10/38 points activated, no alert notified at
its points of entry on 14 August, a providers' strike suppressing six sites' reporting on
15 August, contact follow-up 61.8%, hygiene kits unavailable across every health zone, a fuel
stock alert, no permanent vehicle for burial teams, and infection-prevention scores of
29–68%), and refusals of safe burial persisted at N'sele and Tuluba with a body **carried off
unswabbed**. Readiness gaps remain among the largest of any neighbour (#39), `q = 0.32` is
high, and UNHCR flags South Sudan among the countries at elevated risk from refugee movement.
*Down:* **roughly thirteen weeks with zero realised importation**, consistent with the
2018–2020 precedent of zero confirmed exportations to South Sudan over 23 months. Its own
West Nile gateway zones cooled — **Ariwara went silent** and Aru is at six days — which cut
South Sudan's land coupling from 0.299 to 0.281 of Uganda's despite the Haut-Uélé gain,
because the Haut-Uélé zones sit further from the frontier and behind lower-volume gates
(Aba 300, Faradje 150, Dungu 80 passengers/day priors). South Sudan is also the **most heavily
prepared** neighbour: a readiness tabletop exercise (13 Jun), WHO's first regional deployment,
two treatment units assessed, a five-day integrated master training-of-trainers for 80+
frontline workers in Juba, a completed repeat readiness assessment with significant score
improvement (19 Jul), and a regional deployment re-added in the week to 2 Aug. The
**Niania–Wamba axis movement closure and 21-day quarantine centre** target exactly the route
that seeded Gombari, and the **Nia-Nia control point was security-reinforced on 15 August**.
*Net:* **0.12**, essentially flat against last week's 0.13, with the risk composition having
migrated further from the West Nile belt to the Haut-Uélé/Niania axis.

**Rwanda — 0.01 / 0.03 / 0.04 / 0.05; local at the floor.**
*Up:* two very high-volume crossings (Goma–Gisenyi, Bukavu–Rusizi); WHO's Butembo–Beni–Goma
corridor "connecting the outbreak area with major population centres"; **North Kivu's share
of national incidence rose from 13.0% to 16.6%**, with Katwa the second-largest zone in the
country (weight 168, confirmations on the anchor day), Butembo 30, Musienene 33, Beni 40 and
Kalunguta and Kyondo both confirming on 14 August; North Kivu now supplies **26.7%** of
Rwanda's land coupling. Named among the high-risk destinations in #39. *Down:* the Goma health
zone's episode is **ended** (single case, 25 May, 82 days before the anchor) and Miti-Murhesa
likewise (78 days) — so there is still **no active transmission in a DRC health zone that
physically touches Rwanda**, and **Lubero**, the closest, has gone 13 days. Rwanda is WHO
Priority 1B with a comparatively strong health system and a completed repeat readiness
assessment (`alpha` 1.12). The Lancet's 8.6%/12 weeks is the second lowest of the four
modelled neighbours. The raw model put Rwanda above South Sudan; the blend corrects that, and
0.05 remains the most uncertain single number in this forecast.

**Kenya — 0.01 / 0.03 / 0.04 / 0.05; local at the floor.** Structurally different: no land
border, so the coupling is the Uganda land channel attenuated by a transit factor (0.06) plus
the largest hub term after Uganda. *Up:* named among the higher-probability international
gateway countries (#16) and among the high-risk destinations in the continental ranking (#39);
the Goli–Mahagi–Bunia road runs on to Kenya with prevalent informal trade (SSHAP); Nairobi is
the regional air and transit hub; IOM's mobility-management footprint covers Kenya (#78); and
its detection capacity is good (isolation units and SOPs assessed 12 Jul; repeat readiness
assessment completed by 2 Aug), which *raises* the probability that any importation is
confirmed. *Down:* two borders must be crossed, and Uganda's own screening regime stands
between the epicentre and Kenya. Insensitive to `tau` (no land gateway); moves 0.038–0.062
across the sweep.

**Republic of the Congo — 0.01 / 0.01 / 0.01 / 0.02, and the neighbour whose underlying
picture changed most.** The road kernel is the wrong instrument here: the real corridor is the
**Congo River** — Kisangani (Tshopo) downstream to Kinshasa and across to Brazzaville — which
only the hub term can represent. *Up:* **Kisangani returned to active transmission in three
health zones in three consecutive days** (Kabondo 12 Aug, Tshopo HZ 13 Aug, Makiso-Kisangani
14 Aug), a city of ~1.6 million at the head of river navigation; Tshopo transmitted **no alert
data at all** on 13, 14 and 15 August, has 7 of 20 control points activated, reported
stockouts of head covers and surgical masks at zero, 349 kg of chlorine against a 1,800 kg
requirement, and uncovered mobility needs of 178 motorcycles and seven vehicles; the Kongakonga
displacement site inside the response area scored 19.4% on infection prevention; insecurity is
growing at Baego (Bafwasende); and Flowminder flags Congo-River traffic and river ports
"including settlements bordering the Republic of the Congo" (#83). Buta's confirmation also
brings the nearest weighted zone to a RoC gateway from 1,362 to **1,030 minutes**. *Down:*
decisively, **the Kinshasa vessel alert that drove last week's prior increase resolved
negative** — all seven symptomatic passengers tested negative and the boat was released on
7 August — and it produced a **permanent river inspection post with every downstream vessel
inspected** and new health-declaration forms; isolation facilities are under construction at
Kabondo, Madula and Simisimi; Tshopo's activity is still tiny (8 cases in the 21-day window);
and no confirmed case has ever been reported in Kinshasa. WHO Priority 2. The two sides net
out, `H_RoC` stays at 0.14, and the published +4 cell holds at 0.02 (raw hazard 0.0057 →
0.0047/wk, the fall being entirely the `kappa` reduction).
**This remains the neighbour most likely to be under-estimated by the model's structure.**

**Tanzania — 0.01 / 0.01 / 0.01 / 0.02.** Coupled only via Lake Tanganyika ferries (Kalemie,
Uvira → Kigoma) at 456+ minutes from the nearest weighted zone, plus air. WHO Priority 2;
among the high-risk destinations in #39 (largely on air mobility); one of the six countries
with a completed repeat readiness assessment. No active transmission anywhere near Tanganyika
province, and South Kivu has had no confirmed case since 29 May 2026.

**Burundi — 0.01 at every horizon.** Coupled only through Uvira/Gatumba, 456 minutes from the
nearest weighted zone (Lubero, ~800 km north, 13 days since its only case). South Kivu remains
at one cumulative case with none since 29 May. WHO Priority 1B, one of the three largest
readiness gaps (#39), with a regional preparedness deployment ongoing since 19 July — so
`q = 0.32` is relatively high, but the importation hazard itself is very low. The Lancet puts
Burundi at 2.0% over **12** weeks, i.e. ~0.7% over four. UNHCR flags Burundi among the
countries at elevated risk from refugee movement.

**Zambia — 0.01; Angola — 0.01.** Both 1,470–2,290 minutes' road time from the nearest
weighted zone (Haut-Katanga, Kongo Central and Kwango are entirely unaffected) and neither
appears in any WHO-named corridor. Both WHO Priority 2 and both in the continental high-risk
list (#39) chiefly through air mobility and, for Zambia, the Lubumbashi–Kasumbalesa trunk
road. Both have completed repeat readiness assessments. Non-zero but ≤1%.

**Central African Republic — 0.01 at every horizon, but the neighbour whose *geography* moved
most this week.** Last week's §7 named "a first confirmed case in Bas-Uélé" as CAR's trigger.
**It fired**: Buta confirmed on 12 August, making Bas Uélé the sixth affected province, and
the nearest weighted active zone to a CAR gateway moved from **Isiro → Bili at 716 minutes**
to **Buta → Bondo at 448** (Buta → Bili 464, Buta → Monga 529). Bas Uélé transmits **no
surveillance data whatsoever** — every alert indicator "not available" on 13, 14 and 15 August
— depends on Tshopo's laboratory for confirmation, does not appear in the national
point-of-entry table, and was brought to readiness from an explicitly low base by a joint
INSP/COUSP–WHO mission on 26 July. Buta's index case had an **eleven-day onset-to-confirmation
delay** and was detected only as a community death, which in a province with no alert system
implies undetected transmission rather than a single isolated case. Haut-Uélé, expanding along
WHO's Bunia–Mongbwalu–Wamba–Isiro corridor, now supplies 18.9% of CAR's land coupling.
Flowminder ranks Bondo 35th in Kisangani connectivity and notes it "has crossings into the
Central African Republic"; REACH identifies new risk routes along National Route 4 towards
Buta, Dulia, Bondo and Satema. *Down:* Buta carries only **one** confirmed case, so it
contributes just **0.8%** of CAR's modelled land coupling — the coupling is still dominated by
Bunia's sheer volume routed to Zongo/Bili/Bondo — the actual CAR crossings on that axis are
minor bush posts (60/40/30 passengers/day priors), and the one high-volume crossing
(Zongo–Bangui) is ~1,800 minutes away. CAR carries the **largest readiness gap of any
neighbour** (#39) and therefore the **highest `q` = 0.36** and the lowest ascertainment
(`alpha` = 0.70): an importation there is the least likely to be caught early and the most
likely to become local transmission. Its rows sit at the floor only because the importation
hazard is so small — and, precisely because of `alpha` = 0.70, its `imported_case` probability
is the most downward-biased of the set relative to true introduction risk.

**Countervailing measures common to all neighbours.** WHO and Africa CDC continue to advise
**against** travel or trade restrictions in line with the IHR and AU instruments, and Africa
CDC explicitly calls for borders to be kept open safely with maintained screening and referral
around Mahagi, Aru and Ariwara — while 18 countries maintained advisories, entry restrictions,
screening, quarantine requirements or transport disruptions. The IHR Temporary Recommendations
(#95) ask bordering states specifically to establish active surveillance and rapid response
teams, build laboratory testing capacity, conduct international contact tracing, intensify
border health surveillance, pre-position supplies in border areas and run simulations.
Regional preparedness is coordinated through the Continental BDBV Incident Management Support
Team under "One Plan, One System, One Report" covering 11 additional high-risk countries; all
ten Priority 1 and 2 countries have completed and shared contingency plans; European and US
policies have converged on risk-based management and exposure-based monitoring rather than
routine border screening (#74). Against that, the Priority 1+2 average readiness score has
been **flat at 58% since 31 May**, only 31 of 47 Member States have updated their assessment,
and #61 records that EAC preparedness rests on donor funding that has been declining since
2025.

---

## 6. Reality checks

**Against the published model.** The Lancet SEIRD 12-week probabilities imply four-week
equivalents of Uganda 0.66, South Sudan 0.34, Rwanda 0.03, Burundi 0.007. This forecast gives
0.35 / 0.12 / 0.05 / 0.01 — lower for Uganda and South Sudan (neither has produced an
importation: Uganda in 7.9 weeks, South Sudan in the whole 13 weeks of the outbreak, and 9.8
weeks have passed since that model was calibrated to 598 cases on 8 June), higher for Rwanda
and Burundi. Ordering preserved.

**Against historical precedent.** The 2018–2020 Nord-Kivu outbreak reached a comparable final
size on the same border and exported only **4 confirmed cases to Uganda** in ~23 months
(≈0.04 detected exportation events/week) and **zero** to Rwanda, Burundi, South Sudan or
Tanzania. That argues strongly for keeping the non-Uganda neighbours low, and this forecast
does. But the 2026 outbreak exported **15 detected cases to Uganda in ~5 weeks** (≈2.8/week)
before the border closed, plus **three confirmed intercontinental exportations**
(Germany ×2, France ×1) and two non-case transfers (a contact to Czechia, an asymptomatic
precautionary evacuation to the UK). Uganda's published 0.104/week sits between those two regimes, which is where an
honest estimate belongs.

**Against the continental ranking.** #39 finds neighbours account for **85%** of estimated
continental importation risk, with high-risk destinations South Sudan, Rwanda, Kenya,
Tanzania, Zambia, Ethiopia, Burundi, Angola and CAR, and readiness gaps largest in South
Sudan, Burundi and CAR. The ordering here — South Sudan ≫ Rwanda ≈ Kenya > Republic of the
Congo ≈ Tanzania > Burundi ≈ Zambia ≈ Angola ≈ CAR — is consistent with it.

**Against WHO's own statement.** WHO SitRep 12 records that **"no new international spread was
detected during the reporting period"**, and nothing in the two weeks of INSP and Africa CDC
reporting since contradicts that — the direct observational counterpart of the low
probabilities published for eight of the ten neighbours.

**Against the sibling in-repo forecasts (same anchor).** The numbers forecast gives Uganda a
median of 0 new cases at every horizon with a cumulative 75th percentile of 21 (one new case)
at +2 to +4 — implying P(≥1) between 0.25 and 0.50, which brackets this forecast's 0.35. The
underreporting forecast puts DRC case ascertainment at 0.439, statistically identical to last
week's 0.440, so no ascertainment-drift correction is warranted (any uniform DRC
under-ascertainment factor cancels between `kappa`'s calibration and the forward evaluation).

**Structural variants of the forward activity level (+4 `imported_case`).**

| Neighbour | 21-day mean (582/wk) | **published** (658/wk) | sibling projected path (812/wk) |
|---|---|---|---|
| Uganda | 0.326 | **0.355** | 0.422 |
| South Sudan | 0.115 | **0.122** | 0.148 |
| Rwanda | 0.051 | **0.054** | 0.067 |
| Kenya | 0.044 | **0.050** | 0.061 |
| Republic of the Congo | 0.017 | **0.019** | 0.023 |
| Tanzania | 0.015 | **0.016** | 0.020 |
| Zambia / Angola / Burundi / CAR | 0.009 / 0.007 / 0.010 / 0.004 | **0.010 / 0.008 / 0.010 / 0.004** | 0.012 / 0.010 / 0.013 / 0.005 |

The published column uses the observed current weekly rate. If DRC incidence follows the
sibling forecast's path (~812/wk), Uganda's +4 would be **0.42** and `ANY_NEIGHBOUR` about
0.59. The published values are therefore **conservative with respect to continued growth** —
a deliberate choice, because the hazard is held constant over the horizon and only the
observed level is used, but it is the largest single directional bias in this forecast.

**Parameter sensitivity (+4 `imported_case`, sweeping `tau` ∈ {300, 450, 600, 900} min and
`phi` ∈ {0.3, 0.5, 0.7}).** Uganda 0.354–0.355 (the calibration target, so insensitive by
construction); South Sudan 0.112–0.132; Rwanda 0.047–0.066; Kenya 0.038–0.062; Republic of the
Congo 0.011–0.028; Tanzania 0.010–0.022; Zambia 0.006–0.015; Angola 0.005–0.013; Burundi
0.009–0.013; CAR 0.002–0.008. **Every published value stays within ±0.02 of its published cell
across the whole 12-point grid, and South Sudan's minimum (0.112) exceeds Rwanda's and Kenya's
maxima (0.066, 0.062) at every grid point.** The only rank exchanges anywhere in the grid are
between the Republic of the Congo and Tanzania, and among Zambia, Angola, Burundi and CAR —
groups that share a published cell.

**Coherence (verified twice — inside the model and by an independent re-read of the written
CSV).** 88 rows; header exact; all probabilities in [0, 1] at 2 dp; non-decreasing +1→+4 for
every neighbour and event; `local_transmission ≤ imported_case` at every neighbour/horizon; no
0.00 and no 1.00; every `horizon_date` a Sunday on/after `forecast_date`; `days_from_anchor`
equal to the day difference from 2026-08-15; DRC absent from `neighbour_country`.
`ANY_NEIGHBOUR` bounds:

| event | horizon | max_i p_i | ANY | Σ_i p_i |
|---|---|---|---|---|
| imported_case | +1 | 0.10 | **0.17** | 0.21 |
| imported_case | +2 | 0.20 | **0.31** | 0.38 |
| imported_case | +3 | 0.28 | **0.43** | 0.51 |
| imported_case | +4 | 0.35 | **0.52** | 0.65 |
| local_transmission | +1 | 0.01 | **0.01** | 0.10 |
| local_transmission | +2 | 0.01 | **0.01** | 0.10 |
| local_transmission | +3 | 0.02 | **0.04** | 0.11 |
| local_transmission | +4 | 0.04 | **0.07** | 0.14 |

---

## 7. Leading indicators to watch

1. **Whether Bas Uélé starts reporting, and whether a case appears in Bondo, Monga, Bili or
   Ango.** Bas Uélé is now affected and entirely unmonitored; Buta's index case took eleven
   days from onset to confirmation. A second Buta case, or a first case in the border zones,
   would move CAR from ~0.004 into the 0.03–0.08 range — the largest available relative jump
   in this forecast. Watch Tshopo's laboratory receipts from Bas Uélé.
2. **The Kisangani cluster: Makiso-Kisangani, Tshopo HZ, Kabondo, Mangobo, Lubunga.** Three
   zones of a 1.6-million river city confirmed in three days. Sustained transmission there —
   or any confirmed case in **Kinshasa** — would put active transmission at the Brazzaville
   crossing and move the Republic of the Congo from ~0.02 into 0.05–0.10. Watch whether the
   new permanent river inspection post 65 km upstream of Kinshasa keeps intercepting, and
   whether Tshopo resumes transmitting alert data at all.
3. **The Beni–Kasindi / Kamango–Busunga axis, now carrying half of Uganda's coupling.** Beni,
   Katwa, Butembo, Musienene, Kyondo, Kalunguta and the **re-introduced Mabalako** are all
   live and 136–304 minutes from Kamango. A confirmed case in Uganda's Kasese, Bundibugyo or
   Ntoroko districts — rather than West Nile — is now the more likely shape of a
   re-introduction. Watch positivity at the **Bwera** mobile laboratory, and the Mukulia
   point of control where providers were assaulted by political authorities.
4. **Any confirmed case in Uganda's West Nile districts (Arua, Zombo, Yumbe, Nebbi,
   Madi-Okollo).** Still the second-most-likely arrival shape, via Ariwara–Aru–Mahagi and
   Lake Albert. Watch the **Arua** mobile laboratory, and whether Uganda's post-declaration
   surveillance intensity falls once WHO's 42-day monitoring ends around **8 September** —
   two days after horizon +3 and inside the +4 week.
5. **Haut-Uélé's northern axis: Wamba, Isiro, Pawa, Boma Mangbetu, Gombari — and the first
   confirmed case in a DRC health zone that physically touches South Sudan (Aba, Faradje,
   Doruma, Dungu).** Wamba is now the province's largest zone; Gombari is 231 minutes from
   Faradje. A confirmed frontier-zone case would collapse South Sudan's `T_min` contribution
   and roughly double the corresponding land coupling. Watch whether the **Niania–Wamba
   movement closure and 21-day quarantine centre** are actually implemented, whether the
   providers' strike that suppressed six Haut-Uélé control points is resolved, and whether its
   points of entry ever notify an alert.
6. **Whether Ariwara, Mahagi, Adja and Boga stay quiet.** These four are now 19–26 days since
   their last case; if all pass 42 days the Uganda/South Sudan West Nile channel weakens
   materially. Conversely a single confirmation in Mahagi or Ariwara would restore the
   highest-`s_g`, `T_min` = 0 pathway in the whole model.
7. **Whether intercepted bodies are swabbed, and whether bodies are recovered by families.**
   Three of four intercepted bodies were swabbed in Ituri on 15 August (75%); a body was
   carried off unswabbed at Tuluba (Isiro) the same day; burial refusals recurred at Rwampara,
   Nia-Nia, Tchomia, Komanda, Mambasa, **Aru** and Mandima on 13 August. This is the best
   available proxy for how much undetected exportation the border passes.
8. **Contact identification, not follow-up.** Africa CDC's 12–18% true contact-tracing rate is
   the strongest single argument that all these probabilities are too low. Watch whether
   contacts listed per case moves off ~8 toward the 40–60 target.
9. **The IHR Emergency Committee meeting of 18 August 2026** — `forecast_date` itself — and its
   updated Rapid Risk Assessment: a defined decision point for the PHEIC and Temporary
   Recommendations. Also watch whether WHO's regional risk level, Africa CDC's HIGH risk level
   or the Priority 1+2 readiness score (stuck at 58%) move, and whether **WHO weekly external
   situation report 13** appears (report 12, data as of 2 August, is now 13 days behind the
   anchor).
10. **Whether Uganda reopens its DRC border**, and the outcome of the **unresolved Israeli
    alert of 11 August**. Reopening would cut informal crossing but sharply raise measured
    formal flow; either way the composition of the Uganda hazard changes and the calibration
    should be revisited. The closure's status has not been re-confirmed in-repo since 19 July.

---

## 8. Change from the prior run (2026-08-11)

The prior forecast is a **prior only**; nothing was copied.

| | 2026-08-11 | 2026-08-18 |
|---|---|---|
| Anchor | 2026-08-07 (4,209 confirmed) | **2026-08-15** (4,945 confirmed) |
| Anchor 21-day national incidence | 1,942 (artifact-inflated; 1,573 corrected) | **1,745** (+11% on the corrected base) |
| Weekly confirmed incidence | ~570/wk | **651/wk** |
| Affected provinces / health zones | 5 / 53 of 140 | **6 / 55 of 151** (Bas Uélé, Buta; Tshopo HZ; Mabalako and Gety re-introductions) |
| Uganda zero-importation window | 6.714 weeks | **7.857 weeks** (`kappa` −15%) |
| Forward/calibration activity ratio | 1.38 (artifact-inflated; 1.11 corrected) | **1.33** |
| Provincial 21-day shares | Ituri 83.2 / NK 13.0 / HU 3.6 / T 0.3 | **Ituri 77.1 / NK 16.6 / HU 5.7 / T 0.5 / BU 0.1** |
| Profile construction | WHO 21-day table rolled forward 5 days, national increment split on WHO shares | **INSP provincial cumulatives, direct** (§3.3) — one residual approximation left |
| New model elements | `chi_prov` exit-control multiplier | **current-level forward scaling** (658/wk vs the 582/wk 21-day mean, ×1.131); `chi_prov["Bas Uélé"] = 1.35` |
| Method revision | `q_j` from Toth et al.'s grid, k = 0.5 | **`q_j` from Althaus's Ebola-specific k = 0.18**, interval 0.21–0.74 → **0.162–0.400**, all `q_j` revised down |
| Priors changed | `HUB[RoC]` 0.10 → 0.14; three `alpha` | **none** (`HUB`, `alpha`, `s_g`, `phi`, `tau`, blend weights all unchanged) |
| Nearest weighted zone → CAR gateway | Isiro → Bili, 716 min | **Buta → Bondo, 448 min** |
| Uganda +4 imported | 0.40 | **0.35** |
| South Sudan +4 imported | 0.13 | **0.12** |
| Rwanda / Kenya +4 imported | 0.06 / 0.06 | **0.05 / 0.05** |
| Uganda +4 local | 0.06 | **0.04** |
| `ANY_NEIGHBOUR` +4 imported | 0.58 | **0.52** |
| `ANY_NEIGHBOUR` +4 local | 0.12 | **0.07** |

**Why the aggregate fell while the epidemic grew.** Three separable causes, in order of size:
(i) an **eighth consecutive week with no detected importation anywhere in the region**, which
is the calibration target and pulled the single absolute scale down 15%; (ii) **correction of
a data artifact** — last week's 21-day incidence, and hence its forward/calibration ratio, was
inflated about 24% by the 22 July database-harmonisation jump of +369 inside the window, so
the honest week-on-week comparison of that ratio is 1.11 → 1.33, an increase; (iii) the
**`q_j` method revision** to the Ebola-specific dispersion parameter, which accounts for
almost all of the fall in `local_transmission`. Working against those, the new current-level
forward scaling raised every hazard 13%, and the geographic composition shifted toward North
Kivu and Haut-Uélé. The net is a modest decline in the `imported_case` level with the
composition of the risk moving from Ituri's West Nile belt to the Beni–Kasindi axis, the
Haut-Uélé northern axis and, newly, the Bas Uélé/CAR and Kisangani/river axes.

---

## 9. Key uncertainties, and what is prior rather than evidence

**Explicitly labelled structural priors** (not derived from in-repo evidence):

- All **non-Uganda gateway throughput values `s_g`**. Only the seven DRC→Uganda PoE volumes
  are observed. Everything for South Sudan, Rwanda, Burundi, Tanzania, Zambia, CAR, Republic
  of the Congo and Angola is a prior on the same passengers/day scale, and Tchomia's Lake
  Albert boat volume is a prior too. This is the largest single source of uncertainty in the
  relative ordering below Uganda, and it is why the Lancet blend matters. It bites hardest on
  CAR this week: whether Buta's confirmation matters depends on priors of 60/40/30
  passengers/day at Bondo, Monga and Bili that no in-repo source measures.
- The **hub-connectivity vector `H_j`** and the hub share `phi` = 0.50, including the Republic
  of the Congo's 0.14 — held rather than raised this week on two-sided evidence (§4).
- The **`chi_prov` exit-control multiplier** (Haut-Uélé 1.25, Tshopo 1.15, **Bas Uélé 1.35**).
  Direction evidenced by the point-of-entry activation gap and the alert-reporting blackouts;
  magnitude is a prior, kept deliberately modest because PoE screening detects almost nothing
  anywhere.
- The **Kenya transit attenuation** (0.06) and, more fundamentally, **Kenya's inclusion in the
  neighbour set at all** — it has no DRC land border.
- The **ascertainment vector `alpha_j`** and the placement of `q_j` inside the
  Althaus/Toth interval [0.162, 0.400].
- The **exponential travel-time kernel** with `tau`, and the identification of which DRC
  health zone serves as each neighbour's border gateway (static border geography, used as
  reference only).
- Three **stated numerical approximations** in the profile build: Ituri's 25 July provincial
  cumulative as the residual against the national series (2,850); the within-province
  composition blend weight (602/1,745), which assumes WHO's 13 Jul – 2 Aug composition
  represents the 26 Jul – 2 Aug portion of the window; and the assignment of Tshopo's one
  unnamed 6 August case to Bafwasende. The 11 August Ituri report's ten named zones are
  deliberately **not** allocated, which slightly under-weights the zones it names.
- The **log-space blend weights** (0.80 for Uganda, 0.50 for the others).

**Substantive uncertainties:**

1. **The 7.9-week Uganda zero is the load-bearing observation and may be a detection
   artefact.** Uganda's outbreak was declared over 21 days before `forecast_date`, its
   dashboard has not been updated since 28 July, and its screened traveller volumes were
   already ~4× below the May peak when last reported. If surveillance intensity has fallen,
   the true importation hazard exceeds the observed zero and Uganda's 0.35 is too low.
   Conversely, if the closure and PoE regime genuinely works, it is too high. WHO's 42-day
   post-declaration monitoring to ~8 September and `alpha` = 1.15 partly offset the first
   risk — but that monitoring **expires between horizons +3 and +4** (8 September).
2. **The forward hazard is held constant at the observed current level.** DRC incidence has
   risen in each of the last two weeks and the sibling in-repo forecast projects ~812/wk over
   the horizon against the 658/wk used here. On that path Uganda's +4 would be 0.42 and
   `ANY_NEIGHBOUR` ~0.59. This is the **largest directional bias** in the published numbers,
   and it is downward.
3. **Contact identification, not follow-up, is the binding surveillance gap.** Africa CDC
   (10 Aug) puts true contact-tracing coverage at **12–18%** of expected. A uniform DRC
   under-ascertainment factor cancels in the calibration (and the sibling underreporting
   forecast confirms the factor is flat at 2.28), but a *worsening* identification gap in the
   newly affected provinces would not — and Bas Uélé and Tshopo currently report **no alert
   data at all**, so their contribution to `A_z` is almost certainly understated.
4. **Ascertainment cuts both ways for the readiness-gap countries.** The forecast event is a
   *detected, laboratory-confirmed* case. South Sudan, Burundi and CAR have the highest
   porosity *and* the weakest detection; an importation there could remain invisible for the
   whole four weeks. Their `imported_case` probabilities are therefore biased **downward
   relative to true introduction risk**, while their `local_transmission` probabilities are
   the more informative number.
5. **OSRM travel times are optimistic and static** (`retrieved_on 2026-03-17`, car profile on
   OpenStreetMap). The Butembo–Beni–Goma road runs through conflict-affected territory with
   armed-group checkpoints, so the 206-minute time to Goma understates real travel. This
   inflates Rwanda in the raw model; the Lancet blend is the correction, but Rwanda's 0.05
   remains the least well-determined number here.
6. **No 2026 cross-border OD matrix exists in the mirror.** The IDP layer ends 2025-12-22, the
   Flowminder short-trip layers are cohort aggregates rather than OD matrices, the March
   Flowminder inflow/outflow pair is byte-identical, and the April 2026 matrix is
   DRC-internal. The PoE file's observation window is undocumented and its means are
   unweighted across 1–4 sitreps per post, retrieved 2026-05-18 — before Uganda closed the
   border, so even the *observed* Uganda volumes describe a regime that no longer holds.
7. **The DRC epidemic's growth is partly a data artefact, in both directions.** INSP flagged
   the 22 July jump (+369) as mainly database harmonisation; WHO attributed 272 of the 839
   cases added in the week to 26 July to retrospective reconciliation; the 15 August
   cumulative rose by 102 against 101 reported cases because a 14 August Makiso-Kisangani case
   had been omitted, and Mangobo gained a cumulative case with no entry in the new-case
   column. The hazard scales linearly in `A_tot`, so any further reconciliation step moves
   these probabilities without any real change in exportation pressure. The switch to
   provincial cumulatives (§3.3) reduces but does not remove this exposure.
8. **WHO's SitRep 12 health-zone table is internally inconsistent and now 13 days stale.** Its
   zone 21-day counts sum to ~1,807 against a narrative 1,867; its provincial percentages do
   not match its zone sums; and it names Rungu and Vuhovi among zones with no case in three
   weeks while its own table gives each one case. It supplies 34.5% of the composition weight
   here (down from 100% two weeks ago). The discrepancies are ~3% and affect composition, not
   ordering.
9. **Independence in `ANY_NEIGHBOUR` is wrong in the conservative direction.** A regional
   surge correlates the risks, and one index case travelling Ituri → Uganda → Kenya would
   produce two correlated events. The published aggregate (0.52 at +4 for `imported_case`)
   should be read as an upper-leaning estimate within its `[0.35, 0.65]` bounds.
10. **Twenty-four of the forty published `imported_case` cells and 37 of the 40
    `local_transmission` cells sit at the 0.01 floor.** Their true model values are differentiated in §5's table
    (CAR 0.004, Angola 0.008, Zambia 0.010, Burundi 0.010, Tanzania 0.016) and should be
    compared there, not in the CSV.
11. **BDBV-specific gaps.** There is still **no BDBV-specific evidence on viral persistence in
    survivors or on duration of infectiousness** (#22), which matters for flare-up risk and
    for how much reassurance Uganda's end-of-outbreak declaration carries — and #10 records
    that the three published accounts of the 42-day basis for that declaration cannot all be
    right, with Xinhua reporting the ministry justified an **early** declaration. No documented
    human pre-symptomatic BDBV transmission has been reported, but the small number of
    outbreaks cannot exclude it.
12. **Uganda's own last-case date differs by one day between sources** (Uganda MoH dashboard
    2026-06-21; Africa CDC "no new confirmed case since 22 June"). The dashboard is used; the
    difference changes no published probability.
