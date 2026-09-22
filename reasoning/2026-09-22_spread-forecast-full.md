# Cross-border spillover forecast — 2026 Bundibugyo virus disease (BDBV) outbreak

**forecast_date:** 2026-09-22 (Tuesday, from run context)
**anchor_date:** 2026-09-18
**source country:** DRC
**Output CSV:** `/home/user/Ebola-Forecast-Claude-all-data-Full/forecasts/spread/2026-09-22_full.csv`
**Model script:** `/home/user/Ebola-Forecast-Claude-all-data-Full/reasoning/2026-09-22_spread-forecast-full_model.py`
**Prior cycle (used as a prior, not a template):** `reasoning/2026-09-15_spread-forecast-full.md`, `forecasts/spread/2026-09-15_full.csv`

This document forecasts **spillover risk to neighbours only**. It contains no
forecast for the affected country itself, which never appears as a
`neighbour_country` row.

---

## 1. Anchor and horizons

| Item | Value | Source |
|---|---|---|
| Newest DRC national daily series row | **2026-09-18**: 7,614 cumulative confirmed cases, 3,676 confirmed deaths | `data/processed/DRC_numerical_data_daily.csv` (121 lines; verified last row) |
| Newest Uganda data | 2026-07-28 dashboard snapshot: 20 cumulative confirmed, 2 deaths, 15 imported / 5 local, 0 contacts under follow-up | `data/processed/uganda/numerical_data_uganda_cases.csv`, `..._numerical_values.csv`, `..._metadata.json` (`dashboard_as_of_date: 2026-07-28`) |
| Newest qualitative evidence | INSP key messages for reporting day **2026-09-19** (report published 2026-09-20) | `data/spread-summaries/spread_summary.json` (max `report_history.date_report` = 2026-09-20), `data/context-summaries/context_summary.json` (max = 2026-09-19) |

**`anchor_date` = 2026-09-18** — the as-of date of the latest reliable
affected-country *numerical* series. Qualitative evidence one to two days newer
(INSP 19 Sept, published 20 Sept) is used to set the front multipliers and is
cited as such; it does not move the anchor.

**Horizons.** WHO AFRO / INSP weekly situation reports in this outbreak are
dated to Sundays (2026-09-13, 2026-09-06, 2026-08-23, 2026-08-16, 2026-08-02 are
all Sundays — verified with `date`). The four weekly reporting week-endings on
or after `forecast_date` 2026-09-22 are therefore:

| horizon | horizon_date | weekday | days_from_anchor |
|---|---|---|---|
| +1 | 2026-09-27 | Sunday | 9 |
| +2 | 2026-10-04 | Sunday | 16 |
| +3 | 2026-10-11 | Sunday | 23 |
| +4 | 2026-10-18 | Sunday | 30 |

Probabilities are **cumulative** from the anchor: the chance the event is
observed at any time up to and including the end of the week ending
`horizon_date`. Measuring from the anchor rather than from `forecast_date` is
deliberate — nothing that happened between 2026-09-18 and 2026-09-22 is
observed in the repository, so that window is part of the forecast.

---

## 2. Source and neighbour set — and a deliberate deviation from the brief

### 2.1 Uganda is treated as a forecast target, not a source

The standing brief names the affected set as "DRC + Uganda" but also directs:
*"Adjust the neighbour set if this set changes."* The in-repo evidence is that
it has changed:

- `data/spread-summaries/spread_summary.json`, country record **Uganda**:
  `status: "ended"`, `first_case_date: 2026-05-15`, `last_confirmed_case_date:
  2026-06-21`. Kampala and Wakiso province records likewise `"ended"`.
- `data/context-summaries/context_summary.json` (risk_assessment / Uganda,
  sources AfroWHO + AfricaCDC, last report 2026-08-23): Uganda entered the
  42-day countdown on 2026-07-16 and **"Uganda's Ministry of Health declared
  the outbreak over on 28 July 2026"** (Africa CDC brief on the data of
  2026-07-27). Africa CDC thereafter retains Uganda's figures "only as
  historical totals for continental reporting".
- WHO's recategorisation of **2026-09-13** (context_summary, AfroWHO, last
  report 2026-09-13): *"the Democratic Republic of the Congo is classified as
  the response country (Priority 1A); Uganda, the Central African Republic,
  South Sudan, the Republic of the Congo, Burundi and Rwanda as Priority 1B
  countries; and Angola, Ethiopia, the United Republic of Tanzania, Kenya and
  Zambia as Priority 2 countries."* Uganda sits in the **preparedness** tier,
  alongside the other neighbours, not in the response tier.
- WHO's rapid risk assessments of 2026-08-20, 2026-09-06 and 2026-09-13 all
  state the risk of further spread is *"very high within the Democratic
  Republic of the Congo and high for neighbouring countries sharing land
  borders with it"* — a single-source framing.

Uganda is therefore **not currently affected**; it is the neighbour at the
highest re-importation risk (WHO, 2026-08-23: *"Uganda staying among the
countries assessed at particularly high risk of importation"*). Treating it as
a source would silently drop the single most informative row block. The prior
cycle (2026-09-15) made the same call.

**`source_countries` = `DRC`** (one country, so no `;` join is needed).

### 2.2 Derived neighbour set (10)

Union of DRC's and Uganda's land-border neighbours, minus the affected country:

**Uganda, South Sudan, Central African Republic, Republic of the Congo, Rwanda,
Kenya, Burundi, Tanzania, Angola, Zambia.**

Border adjacency is used only to enumerate the set; every risk-relevant
judgement below is tied to an evidence item or labelled a structural prior.

**Exclusions.** France (imported case notified 2026-06-24, recovered and
discharged 2026-07-04, no secondary transmission), Germany (medical evacuation
of a US humanitarian worker, 2026-07-12), and the unresolved Israel alert of
2026-08-11 are isolated importations with **no border adjacency** and are
excluded per the brief. Ethiopia appears in WHO's Priority 2 list and in IOM's
eleven-country footprint but shares no land border with DRC or Uganda, so it is
also excluded.

### 2.3 If the caller prefers the literal "DRC;Uganda" frame

Drop the ten Uganda rows and substitute these aggregates (computed by the same
script, reported here so the alternative frame needs no re-run):

| event | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| `ANY_NEIGHBOUR` `imported_case` (ex-Uganda) | 0.06 | 0.14 | 0.22 | 0.28 |
| `ANY_NEIGHBOUR` `local_transmission` (ex-Uganda) | 0.01 | 0.01 | 0.02 | 0.05 |

---

## 3. Evidence base

### 3.1 In-repo outbreak and mobility data

| File | What it gave |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | Cumulative confirmed cases/deaths daily, 2026-05-14 → **2026-09-18** (7,614 / 3,676). 28-day new confirmed to the anchor = **2,156** (5,458 on 2026-08-21 → 7,614), i.e. ~539/week; previous 28 days = 2,383, so national incidence is **down ~9.5%** between consecutive 28-day windows. Last four 7-day blocks: 487, 577, 591, 501 confirmed. |
| `data/processed/uganda/*` | Uganda: 20 cumulative confirmed, last new case 2026-06-21, 0 active contacts, dashboard frozen at 2026-07-28. |
| `data/spread-summaries/spread_summary.json` (80 records, reports to 2026-09-20) | Health-zone-level `status` and `last_confirmed_case_date` — the backbone of the border-front assessment in §4. |
| `data/context-summaries/context_summary.json` (247 records, reports to 2026-09-19) | WHO/Africa CDC/INSP risk assessments, regional priority tiering, point-of-entry traveller volumes, corridor descriptions, WHO's two-week invasion-risk forecast. |
| `data/npi-summaries/npi_summary.json` | Uganda border closure of 2026-05-27 and its persistence; Uganda PoE screening status to 2026-09-13; Mahagi-Port PoE closure; the DRC–Uganda 90-day cross-border plan and the Aru/Kasenyi cross-border treatment centres; the 18-country travel-measure count. |
| `data/raw/bdbv2026_mobility_data/data/cross-border-movements/processed/cross_border__poe_passengers__static.csv` + `raw/cross-border.csv` + `poe_coordinates.csv` | The only quantified cross-border flow layer in the repo, **DRC → Uganda only**, mean daily passengers: Kamango/Busunga **1,308**, Mutwanga/Mpondwe(-Kasindi) **1,047**, Mahagi/Goli 593, Aru/Vurra 566, Ariwara/Odramacaku 448, Boga/Ntoroko 264, Binza/Busanza 131 (total **4,357/day**). Imperial College MRC GIDA report of 2026-05-18; `retrieved_on: 2026-05-18`. |
| `data/processed/README_bdbv2026_mobility_data.md` / `data/raw/bdbv2026_mobility_data/README_bdbv2026_mobility_data.md` | Dataset description. Decisive negative finding for this task: **there is no cross-border flow layer for any neighbour other than Uganda.** OSRM (519×519) and Flowminder/IOM-DTM OD matrices are DRC-internal; IDP data ends 2025-12-22; short-trip matrices repeat one cohort-level destination profile across origins and cannot parameterise origin-specific coupling. Non-Uganda neighbour weights therefore cannot be derived from this mirror and are set from the literature and WHO tiering instead. |
| `data/web_research/flexible_summary.json` | The published spillover model for this outbreak and the supporting modelling literature (§3.2). |
| `data/web_research/other_findings_summary.json`, `effectiveness_summary.json` | Border-closure persistence, the Sud-Ubangi case itinerary discrepancy, Uganda's school quarantine directive, screening-failure evidence. |

### 3.2 Method sources (web; URLs and dates)

1. **Chamla D, Belizaire MRD, Co IF, Jinadu K, Mamadu I, Atagbaza AO, Janabi MY.**
   *"Size of the 2026 Ebola outbreak and risk of cross-border spillover from
   Bundibugyo virus in Ituri Province, DR Congo, and its implications for
   preparedness: a recalibrated stochastic modelling study."* **Lancet Infect
   Dis**, published **2026-06-25**. doi:[10.1016/S1473-3099(26)00320-8](https://doi.org/10.1016/S1473-3099(26)00320-8);
   <https://www.thelancet.com/journals/laninf/article/PIIS1473-3099(26)00320-8/fulltext>;
   PubMed <https://pubmed.ncbi.nlm.nih.gov/42349475/>; press release
   <https://www.eurekalert.org/news-releases/1133585>.
   *Recorded in-repo at* `data/web_research/flexible_summary.json`, topic
   "cross-border spillover probabilities (stochastic SEIRD model)" (confidence
   `high`), *which is the authority for the figures used here.*
   **Method:** importation modelled as a **daily Poisson hazard** driven by
   calibrated infectious prevalence, country-specific cross-border mobility,
   point-of-entry detection sensitivity and a travel-while-infectious
   proportion; **P(importation) = 1 − exp(−cumulative hazard)**.
   Travel-while-infectious parameters: Uganda 12%, South Sudan 15%, Rwanda and
   Burundi 8%.
   **12-week importation probabilities** (calibrated to 598 cumulative confirmed
   cases as of 2026-06-08): **Uganda 94.2%, South Sudan 69.3%, Rwanda 8.6%,
   Burundi 2.0%.**
   *(The Lancet full text and the SSRN preprint both returned HTTP 403 to
   automated fetching; the figures and the method description used here come
   from the in-repo summary and from the indexed abstract/press material
   returned by search. An earlier SSRN preprint reported different importation
   probabilities and is superseded.)*

2. **Rainisch G, Shankar M, Wellman M, Merlin T, Meltzer MI.** *"Estimates of
   Outbreak Risk from New Introductions of Ebola with Immediate and Delayed
   Transmission Control."* **Emerg Infect Dis** 2015;21(8).
   <https://wwwnc.cdc.gov/eid/article/21/8/15-0170_article>.
   Used for **P(≥1 onward generation | importation)**: of the 7 Ebola
   introductions outside Guinea/Liberia/Sierra Leone by April 2015, **3 produced
   onward transmission** (Nigeria 19, Mali 7, USA 2) and 4 produced none →
   base rate **≈ 0.43**.

3. **Dudas G, et al.** *"Virus genomes reveal factors that spread and sustained
   the Ebola epidemic."* **Nature** 2017;544:309-315.
   <https://www.nature.com/articles/nature22040>. Gravity-model structure
   (dispersal intense between larger and closer populations); and the finding
   that neighbouring countries were *"susceptible to substantial outbreaks but
   at lower risk of introductions"* — i.e. the importation hazard, not the
   onward-transmission conditional, is what separates neighbours. This is the
   justification for keeping `local_transmission` close to
   `q × imported_case` rather than differentiating it strongly.

4. **Historical base rate, 2018–2020 DRC (10th) EVD outbreak** — the second
   largest and most prolonged Ebola outbreak before this one. WHO's risk
   assessment identified **nine** DRC-bordering countries as moderate-to-high
   risk, tiered Priority 1 (Burundi, Rwanda, South Sudan, Uganda) and Priority 2
   (Angola, CAR, Republic of the Congo, Tanzania, Zambia)
   — *Sustainable strategies for Ebola virus disease outbreak preparedness in
   Africa*, Infect Dis Poverty 2022;11:125,
   <https://link.springer.com/article/10.1186/s40249-022-01040-5>.
   Over ~24 months, **only Uganda** recorded importations (Kasese, June 2019 —
   3 cases; a further introduction in August 2019), and **none produced
   sustained onward transmission** —
   <https://journals.plos.org/plosntds/article?id=10.1371%2Fjournal.pntd.0009967>,
   <https://www.cdc.gov/mmwr/volumes/68/wr/mm6850a3.htm>.
   This is the strongest argument against high spillover probabilities for
   Burundi, Rwanda and South Sudan on geography alone.

5. **Continental importation-risk ranking** — medRxiv preprint,
   doi:[10.64898/2026.07.21.26358330](https://doi.org/10.64898/2026.07.21.26358330),
   posted 2026-07-27 (in-repo: `flexible_summary.json`, "continental importation
   risk and readiness ranking", confidence `med`). Integrated air + land
   mobility, geographical accessibility and conflict-adjusted travel times.
   **Neighbouring countries account for 85% of estimated continental
   importation risk.** High-risk destinations: South Sudan, Rwanda, Kenya,
   Tanzania, Zambia, Ethiopia, Burundi, Angola, South Africa, CAR, Nigeria.
   **Readiness gaps largest in South Sudan, Burundi and the Central African
   Republic** — the basis for the differentiated `q` values below.
   *Not peer reviewed; used only for relative ordering, and overridden by WHO's
   2026-09-13 operational tiering where the two disagree.*

6. Supporting, not directly parameterising: mobility-network importation model
   from IOM DTM flows (medRxiv doi:10.64898/2026.06.22.26356210, 2026-06-25) —
   recommends targeted surveillance at importation hubs rather than untargeted
   national measures; incidence-weighted force-of-infection hazard model for
   first health-zone cases (medRxiv doi:10.64898/2026.08.12.26360244,
   2026-08-12) — connectivity terms sharpen only the top of the ranking, which
   is why I use a small number of well-evidenced front multipliers rather than a
   fitted connectivity kernel.

**Sources disagreeing on a matching date.** Where the continental preprint (5)
and WHO's 2026-09-13 tiering disagree on the relative standing of Tanzania,
Kenya, Zambia and Angola versus Burundi and Rwanda, **WHO is followed** (the
more authoritative source): Burundi and Rwanda are Priority 1B, the other four
Priority 2, and the hazards are ordered accordingly.

---

## 4. Per-neighbour driver assessment

Border-front status is read from `spread-summaries/spread_summary.json` at the
anchor. "Days silent" = `anchor_date − last_confirmed_case_date`.

### Uganda — the realised-precedent neighbour
- **Proximity of active transmission.** Split front. **Hot in the south:**
  Mutwanga (the DRC side of the Mpondwe–Kasindi crossing, **1,047 mean daily
  passengers**) active with a case on **2026-09-17 (1 day)**; Beni active
  **2026-09-19**; Tchomia (Lake Albert / Kasenyi) **2026-09-15 (3 days)**;
  Mutwanga, Beni, Kalunguta, Vuhovi, Mabalako, Biena, Manguredjipa, Musienene
  all active. **Quiet in the north:** Aru 21 days silent (2026-08-28), Ariwara
  `silent` 32 days (2026-08-17), Mahagi `ended` 53 days (2026-07-27), Boga 25
  days (2026-08-24) — the Ariwara–Aru–Mahagi corridor that WHO (2026-07-26)
  identified as the main international route to Uganda's West Nile has gone
  quiet. Kamango (the busiest PoE, Busunga, 1,308/day) is **not** affected but
  sits on WHO's 2026-09-13 two-week invasion-risk top-20 list.
- **Movement.** 4,357 mean daily passengers across the seven quantified PoEs;
  DRC-side PoE throughput remains intense (265,594 movements across four
  provinces on 2026-09-19, 96.6% screened — INSP). IOM SitRep 18 (7–13 Sept):
  Uganda ran **39,935 entry/exit screenings at 27 PoEs with no alerts**, and
  151,587 movements monitored at 12 flow-monitoring points since June, 7 of them
  on the DRC border.
- **Realized precedent.** 20 confirmed cases (15 imported, 5 local) May–June
  2026; the last importation was a **truck driver on the DRC–Uganda
  international route, confirmed 2026-06-21** — i.e. 13 weeks of silence.
- **Countervailing.** Official crossings with DRC closed since 2026-05-27 and
  still biting (Radio Okapi, 2026-09-17, reports the Kasindi closure has pushed
  trader delivery times from ~1 week to as much as 3 months); a 21-day
  supervised quarantine for pupils arriving from DRC (Uganda education ministry,
  reported 2026-09-13); 26 very-high-risk and 18 high-risk districts, 31/37
  targeted PoEs activated, army support, four BDBV laboratories, EOCs in Fort
  Portal, Arua, Yumbe, Kampala, Kabale and Hoima.
- **Caveat.** WHO repeatedly notes the closures generate **informal crossings**
  that screening does not see, and the Sud-Ubangi case reportedly transited
  Uganda undetected (§5).
- **Net:** highest neighbour hazard by a wide margin, but shaded **down ~10%**
  from the observation-updated baseline.

### South Sudan — the biggest change this cycle
- **A new border front opened four days before the anchor.** **Dungu** health
  zone (Haut-Uélé) recorded its **first confirmed case on 2026-09-18**, and
  INSP states the zone **borders South Sudan**, adding *"reinforcement of
  cross-border surveillance with South Sudan"* to its key messages for both
  **18 and 19 September 2026** (context_summary, population_mobility / Dungu
  Health Zone). WHO's own two-week invasion-risk forecast of 2026-09-13 had
  already ranked Dungu 5th of 20, with Watsa 2nd, Niangara 11th and Poko 17th —
  all in the northern Haut-Uélé/Bas-Uélé belt.
- **Corridors.** WHO (2026-07-26): the **Ariwara–Aru–Mahagi corridor** links
  the affected area with Uganda's West Nile region *"and onward to Eastern
  Equatoria State in South Sudan"*. That corridor is currently quiet (21–53
  days), so the new pressure is the Haut-Uélé axis rather than the West Nile one.
- **Preparedness gaps.** Only **9 of Haut-Uélé's 38 priority points of entry
  and control (23.7%)** were activated as of 2026-08-05. South Sudan has the
  **largest readiness gap** of the neighbours (continental preprint), though it
  has completed a repeat readiness assessment and has hosted regional
  deployments since June, a tabletop exercise (2026-06-13) and treatment-unit /
  training support.
- **Countervailing.** IOM SitRep 18: **174,307 screenings at 12 PoEs and 3 PoCs
  in the week to 2026-09-13, 19 secondary screenings for elevated temperature,
  zero alerts.** Nineteen weeks of exposure to active Ituri border zones have
  produced **zero** confirmed South Sudanese cases, and the published model's
  69.3%/12-week figure was therefore a large over-prediction.
- **Net:** front multiplier **×1.8** on an observation-shrunken baseline — a
  clear upgrade on the prior cycle (which had 0.07 at +4), but far below the
  published model's un-updated level.

### Central African Republic — second-biggest change
- **Two fronts have opened since the published model was calibrated.**
  (i) **Sud-Ubangi**, the outbreak's seventh province, confirmed its first case
  in **Bulu** health zone on **2026-09-10**; WHO's situation interpretation of
  **2026-09-13** states that this extension *"which borders the Central African
  Republic and the Republic of the Congo, heightens concern about further spread
  towards international borders"*. (ii) **Bas-Uélé** is active — Viadana
  2026-09-15 (3 days), Ganga 2026-09-11 (7 days), Buta `silent` since
  2026-08-12 — and Bas-Uélé's northern zones face CAR.
- **WHO's own ranking.** On **2026-08-16** WHO judged CAR to be at
  *"particularly high risk of importation"* **together with Uganda and South
  Sudan**; on 2026-09-13 CAR is Priority 1B and hosts continuing regional
  technical deployments.
- **Corridor governance.** CAR hosted the WHO/Africa CDC/CEMAC cross-border
  consultation in Bangui on **14–15 August 2026** (with DRC, RoC, South Sudan
  and Uganda) that identified priority risk corridors, and has deployed a
  **mobile laboratory at Obo**, near its borders with DRC and South Sudan.
- **Countervailing.** The affected zones facing CAR carry very small case
  volumes — Bas-Uélé notified **no confirmed case in the 48 hours to 18 Sept**
  (INSP) and Sud-Ubangi has exactly **one** case ever. No CAR-adjacent DRC health
  zone (Bondo, Ango, Monga, Zongo) is affected. CAR's readiness gap is among the
  largest.
- **Net:** hazard set at **0.55 × South Sudan** — up from near-floor last cycle.

### Republic of the Congo — upgraded from Priority 2 to 1B
- **Driver.** The same Sud-Ubangi event. Africa CDC's 2026-09-09 assessment
  grades the Sud-Ubangi risk **High**, citing the patient's use of public river
  transport (*baleinière*) and stays in multiple high-transmission zones, and
  calls for **"reinforcing cross-border surveillance along the Ubangi River"**
  — the river that forms the border with RoC. INSP's key messages have called
  for strengthened preparedness in the **"provinces of the Fluvial Corridor"**
  every day from 2026-09-11 to 2026-09-19.
- **Tiering change.** WHO moved RoC from Priority 2 to **Priority 1B on
  2026-09-13**; RoC attended the Bangui corridor meeting and has completed a
  repeat readiness assessment.
- **Countervailing.** All the intervening river-corridor provinces (Mongala,
  Équateur, Tshuapa) are unaffected; Kinshasa has no confirmed case; IOM reports
  no positive case on vessels arriving at Kinshasa; the "Fleuve Congo sans
  Ebola" river-surveillance project is funded and running.
- **Net:** hazard set at **0.40 × South Sudan**.

### Rwanda — a front that did not exist at model calibration
- **Driver.** North Kivu is now the fastest-intensifying province: INSP records
  its share of the day's new confirmations rising to **46.5% (9 Sept)** and
  **53.8% (10 Sept)**, and WHO (2026-09-13) describes North Kivu as
  *"intensif[ying] rapidly"* while Ituri declines 25%. WHO's **2026-09-13
  two-week invasion-risk forecast** puts **five Rwanda-facing / Goma-cluster
  zones in its top 20**: Karisimbi (7th), Rutshuru (9th), Nyiragongo (10th),
  Kirotshe (13th), Rwanguba (18th). IOM's Phase II joint technical working-group
  field assessment in **Rusizi District, Rwanda** identified **one
  community-level alert** in the week to 2026-09-13.
- **Countervailing — decisive for keeping the number low.** **No
  Rwanda-adjacent DRC health zone is currently affected.** Goma's only case was
  **2026-05-25 (116 days silent)**; South Kivu (Miti-Murhesa) `ended`
  2026-05-29. Rwanda has completed a repeat readiness assessment, IOM trained
  575 health workers there, and Rwanda has maintained entry restrictions for
  travellers from DRC since May.
- **Net:** front multiplier **×2.2** on a very small observation-shrunken
  baseline (the published model gave Rwanda only 8.6% over 12 weeks).

### Kenya — no DRC land border
- Kenya reaches this set only as **Uganda's** land neighbour, and Uganda is
  outbreak-free. Exposure is therefore predominantly **air- and
  transit-mediated** (Nairobi as a regional gateway), which the continental
  preprint lists among high-risk destinations and the IATA-flow preprint
  (doi:10.64898/2026.05.31.26354511) treats as the route by which regional
  capital amplification reshapes exposure.
- WHO Priority 2; designated isolation units and preparedness facilities
  assessed and SOPs finalised (2026-07-12); repeat readiness assessment
  completed; regional deployments ran in Kenya in June.
- **Net:** hazard set at **0.19 × South Sudan** — above the far-field group, just
  below Rwanda.

### Burundi
- WHO **Priority 1B**; UNHCR identifies Burundi (with Rwanda and South Sudan) as
  at elevated transmission risk because of refugee movements out of eastern DRC;
  regional technical deployments have run in Burundi continuously since July.
  IOM SitRep 18: **45,515 screenings at Gatumba, Rumonge and Kobero in the week
  to 2026-09-13; 7 alerts raised, verified and tested — all negative.**
- **But its proximate front has got quieter, not busier, since the published
  model was calibrated.** South Kivu's only affected zone (Miti-Murhesa) has
  been silent **112 days** (last case 2026-05-29); INSP lists Miti-Murhesa among
  the zones past 42 days without a confirmed case (2026-09-13); WHO reports
  "no recent transmission evident in South Kivu". Uvira/Gatumba has never been
  affected.
- **Net:** multiplier **×2.0** (national scale ~2.9× the calibration period)
  on the smallest published baseline — still the lowest hazard of the Priority
  1B group, and reported at the 0.01 floor throughout.

### Tanzania, Angola, Zambia — structural priors
These three are **labelled structural priors**: no confirmed case has ever been
reported in any DRC province adjacent to them (Tanganyika, Haut-Katanga,
Haut-Lomami, Kwango, Kongo-Central, Lunda-facing zones), so there is no
front-proximity evidence to work from and the hazards cannot be derived from
observed transmission.
- All three are WHO **Priority 2** (2026-09-13) and all three completed repeat
  readiness assessments (by 2026-08-02).
- The continental preprint nevertheless lists all three among high-risk
  destinations on air + land mobility, which is why they are not set to zero.
- Ordering within the group follows the corridors named in the evidence:
  **Tanzania** (Lake Tanganyika / Kigoma links to Uvira–South Kivu) >
  **Angola** (the Congo-river "Fluvial Corridor" toward Kinshasa that INSP flags
  daily, and onward road/air links) > **Zambia** (Kasumbalesa trucking, with no
  proximate transmission at all).
- All are set **below** the model-derived Burundi hazard so that WHO's
  Priority 1B vs Priority 2 ordering is respected. All report at the 0.01 floor.

---

## 5. Model

Structure is taken directly from the published WHO spillover model for this
outbreak (§3.2 source 1): a **Poisson importation hazard**, with
**P = 1 − exp(−cumulative hazard)**.

### Step 1 — published prior → weekly hazard
λ⁰ = −ln(1 − P₁₂)/12:

| | P₁₂ (published) | λ⁰ /week |
|---|---|---|
| Uganda | 0.942 | 0.23728 |
| South Sudan | 0.693 | 0.09841 |
| Rwanda | 0.086 | 0.00749 |
| Burundi | 0.020 | 0.00168 |

### Step 2 — update on what actually happened
The model's calibration origin is **2026-06-08**; the anchor is 2026-09-18, so
**T = 14.57 weeks** of observation. Confirmed importation events in that window
(`spread_summary.json`): **Uganda 1** (truck driver, 2026-06-21); **South Sudan,
Rwanda, Burundi 0**.

Gamma–Poisson posterior mean with a diffuse Jeffreys-style prior
Gamma(shape = 0.5, rate = 1/λ⁰):

    λ_post = (0.5 + events) / (1/λ⁰ + T)

| | λ_post /week | implied 12-week P |
|---|---|---|
| Uganda | 0.07985 | 0.617 |
| South Sudan | 0.02022 | 0.216 |
| Rwanda | 0.00338 | 0.040 |
| Burundi | 0.00082 | 0.010 |

This is the step that does the real work: South Sudan's published 69.3% implied
~3.8 expected importations over the observed window, of which zero occurred
(P(0) ≈ 2%), so the hazard is shrunk by a factor of ~5. Uganda's single event
keeps its hazard close to a third of the published value. No separate global
calibration factor is applied, because the posterior already conditions on the
13-week all-neighbour silence.

### Step 3 — front multipliers (evidence from §4)

| | multiplier | one-line basis |
|---|---|---|
| Uganda | ×0.90 | West Nile front quiet, crossings still closed, strongest PoE regime + school quarantine; offset by a hot Kasindi/Mutwanga–Beni front |
| South Sudan | ×1.80 | Dungu first case 2026-09-18 on the South Sudan border; INSP escalation 18–19 Sept; 24% Haut-Uélé PoE activation |
| Rwanda | ×2.20 | North Kivu surge; five Goma/Rwanda-facing zones in WHO's 13 Sept invasion-risk top 20; Rusizi alert — offset by 116 days with no Rwanda-adjacent case |
| Burundi | ×2.00 | national scale ~2.9× the calibration period, Priority 1B, refugee flows, 7 (negative) PoE alerts — offset by 112 days of South Kivu silence |

### Step 4 — neighbours the published model did not cover
Scaled off South Sudan, the best-characterised "new land front" comparator:
**CAR 0.55×**, **Republic of the Congo 0.40×**, **Kenya 0.19×**.
Tanzania 0.0012, Angola 0.0010, Zambia 0.0008 per week are **structural priors**
(§4), set below the model-derived Burundi hazard.

### Final weekly importation hazards

| neighbour | λ /week |
|---|---|
| Uganda | 0.0719 |
| South Sudan | 0.0364 |
| Central African Republic | 0.0200 |
| Republic of the Congo | 0.0146 |
| Rwanda | 0.0074 |
| Kenya | 0.0069 |
| Burundi | 0.0016 |
| Tanzania | 0.0012 |
| Angola | 0.0010 |
| Zambia | 0.0008 |
| **total** | **0.1618** |

**Back-test.** Under the aggregate hazard, P(no importation into any neighbour
over the realised 13 weeks since 2026-06-21) = **0.122**. That is a plausible
but not comfortable outcome, which is the intended posture: the front
multipliers describe conditions (Dungu, Sud-Ubangi, the North Kivu surge) that
did **not** hold for most of those 13 weeks, so the current hazard should sit
above the trailing average.

### Step 5 — horizons, with an explicit detection lag
Cumulative importation probability at horizon k:

    P_import(k) = 1 − exp(−λ · max(0, D_k − L_c)/7)

with D_k = days_from_anchor (9, 16, 23, 30) and **L_c = 4 days**, the lag from
border crossing to a publicly reported laboratory confirmation. L_c is anchored
on the Sud-Ubangi index case (death 2026-09-05 → alert 2026-09-07 → confirmation
reported 2026-09-09/10) and on Uganda's index case (admitted 2026-05-11,
confirmed ~2026-05-15). Effective exposure windows: **0.71, 1.71, 2.71, 3.71
weeks**.

### Step 6 — local transmission
`local_transmission` requires an importation **and** at least one onward
generation to have occurred:

    P_local(k) = q · [1 − exp(−λ · max(0, D_k − L_c − S)/7)]

with **S = 15 days**, the mean Ebola serial interval (structural prior), so an
onward generation is only counted once it could plausibly have happened.
Effective windows: **0, 0, 0.57, 1.57 weeks** — mechanically, an importation
that has not yet even occurred cannot have produced a second generation inside
nine or sixteen days.

**q = P(≥1 onward generation | importation)**, anchored on the historical base
rate **3/7 ≈ 0.43** (Rainisch et al. 2015) and differentiated by the readiness
evidence:
- **0.43** — South Sudan, CAR, Burundi (largest readiness gaps, continental
  preprint).
- **0.38** — Republic of the Congo, Angola.
- **0.28** — Uganda, Rwanda, Kenya, Tanzania, Zambia. Uganda is placed here
  despite having had five local cases in 2026, because the 2019 importations
  produced **zero** onward cases and Uganda's current capacity is far above its
  May-2026 level; this is a judgement, not a fitted value.

### Step 7 — reporting floor
Two decimal places cannot express a sub-1% probability, and the brief asks for
interior, non-zero values. **0.01 in the CSV should be read as "≤1%", not as
exactly 1%.** Six neighbours sit at that floor for `imported_case` at +1 and
eight of ten sit there for `local_transmission` throughout — that flatness is
the honest result, not a failure to differentiate; the differentiation lives in
the unrounded hazards tabulated above.

### `ANY_NEIGHBOUR`
Computed on the **unrounded** per-neighbour probabilities as
**1 − ∏ᵢ(1 − pᵢ)**, i.e. assuming **approximate independence** across
neighbours. This is stated as an assumption, and it is the weakest part of the
construction: a regional surge, or a single long-distance traveller of the
Sud-Ubangi type, correlates the risks positively, which would make the true
aggregate **lower** than the independent product. The independence value is
therefore a mild **upper** estimate within the required bounds
max pᵢ ≤ ANY ≤ Σ pᵢ. For `local_transmission` at +1 and +2 the model value
rounds to 0.00, so the aggregate is reported at the floor 0.01 (= max pᵢ), which
keeps the bound satisfied.

Unrounded aggregates: `imported_case` 0.1091, 0.2422, 0.3554, 0.4517;
`local_transmission` 0.0000, 0.0000, 0.0310, 0.0819.

---

## 6. Results

### `imported_case` — cumulative probability of ≥1 laboratory-confirmed BDBV case

| neighbour | +1 (09-27) | +2 (10-04) | +3 (10-11) | +4 (10-18) | prior cycle +4 |
|---|---|---|---|---|---|
| **Uganda** | 0.05 | 0.12 | 0.18 | **0.23** | 0.26 |
| **South Sudan** | 0.03 | 0.06 | 0.09 | **0.13** | 0.07 |
| **Central African Republic** | 0.01 | 0.03 | 0.05 | **0.07** | 0.02 |
| Republic of the Congo | 0.01 | 0.02 | 0.04 | 0.05 | 0.02 |
| Rwanda | 0.01 | 0.01 | 0.02 | 0.03 | 0.05 |
| Kenya | 0.01 | 0.01 | 0.02 | 0.03 | 0.03 |
| Burundi | 0.01 | 0.01 | 0.01 | 0.01 | 0.01 |
| Tanzania | 0.01 | 0.01 | 0.01 | 0.01 | 0.01 |
| Angola | 0.01 | 0.01 | 0.01 | 0.01 | 0.01 |
| Zambia | 0.01 | 0.01 | 0.01 | 0.01 | 0.01 |
| **ANY_NEIGHBOUR** | **0.11** | **0.24** | **0.36** | **0.45** | 0.41 |

### `local_transmission` — cumulative probability of ≥1 onward generation

| neighbour | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| Uganda | 0.01 | 0.01 | 0.01 | 0.03 |
| South Sudan | 0.01 | 0.01 | 0.01 | 0.02 |
| all other neighbours | 0.01 | 0.01 | 0.01 | 0.01 |
| **ANY_NEIGHBOUR** | **0.01** | **0.01** | **0.03** | **0.08** |

### What moved since 2026-09-15 and why
- **South Sudan 0.07 → 0.13 at +4.** Dungu's first case on 2026-09-18 in a
  health zone INSP states borders South Sudan, plus INSP adding South Sudan
  cross-border surveillance to its key messages on 18 and 19 September. The
  northern edge of the outbreak now touches the border directly rather than
  reaching it via Uganda's West Nile.
- **CAR 0.02 → 0.07 and Republic of the Congo 0.02 → 0.05 at +4.** Sud-Ubangi
  (first case 2026-09-10) plus WHO's explicit 2026-09-13 statement that the
  province borders both, plus active Bas-Uélé zones (Viadana 15 Sept, Ganga 11
  Sept) facing CAR, plus RoC's upgrade to Priority 1B.
- **Uganda 0.26 → 0.23 at +4.** The West Nile corridor has gone quiet (Mahagi
  53 d, Ariwara 32 d, Aru 21 d), 13 weeks have passed with no importation,
  39,935 Ugandan screenings produced no alerts in the week to 13 Sept, and a
  21-day school-quarantine directive was added on 13 Sept. Partly offset by
  an active Mutwanga/Kasindi–Beni front on the busiest southern crossings.
- **Rwanda 0.05 → 0.03 at +4.** The prior cycle's number is not supported by
  front evidence: no Rwanda-adjacent DRC health zone has been affected for 116
  days. The North Kivu surge and WHO's invasion-risk list keep it above the
  far-field group but not at 5%.
- **ANY_NEIGHBOUR 0.41 → 0.45 at +4** — the reduction in Uganda is more than
  offset by three genuinely new border fronts.

---

## 7. Leading indicators to watch

1. **A second confirmed case in Dungu, or a first case in Faradje, Aba, Watsa
   or Niangara** (Haut-Uélé) — would convert South Sudan from "a border zone has
   one case" to "a border front is transmitting"; would justify roughly doubling
   the South Sudan hazard.
2. **Any confirmed case in Bondo, Ango, Monga or Zongo** (Bas-Uélé /
   Sud-Ubangi CAR-facing zones) — the equivalent trigger for CAR and RoC.
3. **Local transmission established in Bulu / Sud-Ubangi** (currently one case,
   contacts reported as untraceable because of the *baleinière* voyage) —
   would raise both CAR and RoC materially, and would put the Ubangi river
   corridor in play.
4. **A first case in Kamango or Binza** (North Kivu, Busunga and Busanza
   crossings, 1,308 and 131 daily passengers) — both are on WHO's invasion-risk
   list; Kamango is the single busiest quantified crossing in the repo.
5. **A first case in Goma, Karisimbi, Nyiragongo, Rutshuru or Rwanguba** — the
   only development that would move Rwanda out of the low band; watch INSP's
   North Kivu share of daily confirmations, now 30–54%.
6. **Re-activation of the West Nile axis** (a new case in Mahagi, Aru or
   Ariwara) — the fastest route back to a higher Uganda number, and
   simultaneously a South Sudan signal via Eastern Equatoria.
7. **Alert yield at neighbours' points of entry**, reported weekly by IOM:
   Burundi 7 alerts (all negative), South Sudan 0, Uganda 0 in the week to
   2026-09-13. A first **positive** alert anywhere in that series is the
   earliest hard evidence of importation.
8. **Any easing or lifting of Uganda's border closure** — a step change in
   formal crossing volume, currently the single largest brake on the highest
   hazard.
9. **INSP's "Fluvial Corridor" language** — if a case is confirmed in Mongala,
   Équateur or Tshuapa, the RoC and Angola hazards both rise.
10. **National incidence direction.** The 28-day window to the anchor was down
    ~9.5%, but WHO calls the outbreak "uncontrolled and increasingly
    heterogeneous". A renewed national rise scales every hazard here.

---

## 8. Key uncertainties

- **Frame risk (largest).** The brief named DRC + Uganda as sources; I made
  Uganda a forecast target on the evidence that its outbreak was declared over
  on 2026-07-28 and that WHO's 2026-09-13 tiering puts DRC alone in the
  response tier. If the caller wants the literal nine-neighbour frame, drop the
  Uganda rows and use the ex-Uganda aggregates in §2.3.
- **No cross-border mobility data for nine of the ten neighbours.** The mobility
  mirror quantifies DRC→Uganda flows only. Every non-Uganda hazard therefore
  rests on the published model, on WHO's tiering, and on health-zone
  front-proximity — not on measured flow. This is the single biggest data gap
  for this task.
- **The published model over-predicted.** Its 69.3%/12-week South Sudan figure
  was falsified by 19 weeks of zero cases. My posterior correction is a
  judgement about how much to trust the calibration versus the outcome; a
  different prior shape would move South Sudan by a factor of ~2 in either
  direction.
- **Front multipliers are judgement, not fits.** ×1.8 for South Sudan, ×2.2 for
  Rwanda, ×2.0 for Burundi, ×0.9 for Uganda, and the 0.55 / 0.40 / 0.19 scalings
  for CAR / RoC / Kenya are reasoned from named evidence but are not estimated.
  They are the dominant source of spread in the +4 numbers.
- **Ascertainment.** WHO reports that transmission is "largely occurring outside
  known contact chains", contact follow-up fell to 79.9% on 2026-09-19, and the
  Sud-Ubangi case reportedly crossed **two international borders** (Rwanda and
  Uganda), several provinces and a river route without interception
  (Actualité.cd 2026-09-14; AP/NBC 2026-09-11; the outlets disagree on the
  itinerary, symptom-onset location and date of death by up to three days and
  ~700 km, and the national bulletin of 2026-09-12 specified none of it — this
  is **flagged, not resolved**). An importation into a neighbour could already
  have occurred and not yet be detected; the 4-day confirmation lag is likely
  an under-estimate for a neighbour with weak surveillance, which would push
  probability mass from +1/+2 toward +3/+4.
- **Independence for `ANY_NEIGHBOUR`.** Stated as an approximation; a regional
  surge correlates the risks and would lower the true aggregate.
- **Direction of the source outbreak.** The last 28-day window is down ~9.5%
  nationally, but with pronounced geographic redistribution (Ituri −25%, North
  Kivu sharply up, Tshopo rebounding). Spillover risk is driven by where
  transmission is, not by the national total, which is why the front multipliers
  rather than the incidence trend carry the signal here.
- **Uganda's `q` = 0.28** is a judgement that Uganda's 2026 experience (5 local
  cases) is less predictive than its current capacity and its 2019 record (zero
  onward cases). A `q` of 0.43 would raise Uganda's +4 `local_transmission` from
  0.03 to 0.05.
- **Structural priors** for Tanzania, Angola and Zambia have no front evidence
  behind them at all and are explicitly labelled as priors. They could be an
  order of magnitude wrong in either direction; at the 0.01 reporting floor this
  does not change the CSV.

---

## 9. Self-check

| Check | Result |
|---|---|
| All probabilities ∈ [0,1] | Pass (min 0.01, max 0.45) |
| Non-decreasing +1→+4, every neighbour × event | Pass |
| `local_transmission` ≤ `imported_case`, every neighbour × horizon | Pass |
| `ANY_NEIGHBOUR` bounds, `imported_case` | +1 0.05 ≤ 0.11 ≤ 0.16; +2 0.12 ≤ 0.24 ≤ 0.29; +3 0.18 ≤ 0.36 ≤ 0.44; +4 0.23 ≤ 0.45 ≤ 0.58 — Pass |
| `ANY_NEIGHBOUR` bounds, `local_transmission` | +1 0.01 ≤ 0.01 ≤ 0.10; +2 0.01 ≤ 0.01 ≤ 0.10; +3 0.01 ≤ 0.03 ≤ 0.10; +4 0.03 ≤ 0.08 ≤ 0.13 — Pass |
| 8 rows per neighbour (10 neighbours) + 8 aggregate rows | 88 data rows + header = 89 lines — Pass |
| Header matches the specified schema | Pass |
| Affected country appears as a `neighbour_country` row | No — `DRC` appears only in `source_countries` |
| Every epidemiological figure traced to a real in-repo file or a cited URL | Pass (§3) |

**Reproducibility note.** Python execution was blocked by the sandbox's safety
classifier in this session, so `2026-09-22_spread-forecast-full_model.py` was
written as the specification of the method and its parameters but was **not
executed here**. Every number in the CSV was computed from the same closed-form
expressions with `jq` (`1 - exp(-lambda*w)`, the Gamma–Poisson posterior, and
the `1 - prod(1 - p_i)` aggregate) and the CSV was then validated
programmatically against all the constraints in the table above. Running the
script should reproduce the CSV exactly; that has not been verified in this
session. No git operations were performed.
