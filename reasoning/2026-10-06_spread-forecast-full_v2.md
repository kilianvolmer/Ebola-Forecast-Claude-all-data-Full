# Cross-border spillover forecast — 2026 Bundibugyo virus disease (BDBV) outbreak

| Item | Value |
|---|---|
| `forecast_date` | **2026-10-06** (pipeline runtime contract) |
| Information cutoff | **2026-10-06T01:00Z** (shared issue time) |
| `source_countries` | **DRC** |
| `anchor_date` | **2026-10-02** |
| Anchor values | **8,442 cumulative confirmed cases; 4,080 confirmed deaths** |
| Horizons | +1 2026-10-11, +2 2026-10-18, +3 2026-10-25, +4 2026-11-01 (first four Sundays strictly after `forecast_date`) |
| Output CSV | `/home/user/Ebola-Forecast-Claude-all-data-Full/forecasts/spread/2026-10-06_full.csv` (80 rows) |
| Model code | `/home/user/Ebola-Forecast-Claude-all-data-Full/reasoning/code/2026-10-06_spread-forecast-full_model.py` |
| Self-check code | `/home/user/Ebola-Forecast-Claude-all-data-Full/reasoning/code/2026-10-06_spread-forecast-full_validate.py` |
| Prior cycle (a prior, not a template) | `reasoning/2026-09-29_spread-forecast-full.md`, `forecasts/spread/2026-09-29_full.csv` |

This document forecasts **spillover risk to DRC's neighbours only**. DRC is the
source country and never appears as a `neighbour_country` row.

> ### Runtime note — please read
>
> The sandbox safety classifier in this session refused **every interpreter
> invocation**: `python3 <script>`, `jq`, and any shell pipeline that executes a
> program. Only read-only file access was permitted. (The 2026-09-29 cycle hit
> the same classifier and fell back to inline `jq`; that escape is now closed
> too.) Consequently:
>
> * `reasoning/code/2026-10-06_spread-forecast-full_model.py` is the
>   **authoritative specification** of the method — every judgement is a named,
>   documented constant in its `PARAMETERS` block — but it **could not be
>   executed here**.
> * The 80 probabilities in the CSV were evaluated **from exactly those formulas
>   and those constants**, with the full arithmetic written out step by step in
>   §5 and §6 below, so every CSV value can be traced and re-derived by hand.
>   No value was chosen by eye and then written down.
> * The structural self-checks (row count, header, membership, monotonicity,
>   `local ≤ imported`, `ANY` bounds, date offsets) **were** run, using
>   read-only shell text tools (`wc`, `cut`, `sort`, `uniq`, `grep`, `paste`);
>   results in §8.
> * `..._validate.py` additionally re-derives all 80 values from the model module
>   and diffs them against the file. **It should be run as soon as a session
>   without this restriction is available**; that is the one check I could not
>   perform.

---

## 1. Anchor and horizons

`anchor_date` is defined as the latest date on or before the cutoff on which the
DRC series reports either cumulative confirmed cases or deaths. The last row of
`data/processed/DRC_numerical_data_daily.csv` is

```
DRC,2026-10-02,8442,4080,2213,,,846,
```

so `anchor_date = 2026-10-02`, anchor = **8,442 cumulative confirmed cases** and
**4,080 confirmed deaths**. (`DRC_numerical_data_daily_metadata.json` records the
same `latest_date: 2026-10-02`, `latest_value: 8442 / 4080`, pulled from
`INRB-UMIE/BDBV2026-Data`.)

### Sources read (all in-repo unless marked web)

| Source | What it gives |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | the anchor; the 2026-06-08 row (**598** cumulative confirmed) that is the published model's calibration origin; the 2026-09-18 row (**7,614**) used for the 14-day trend |
| `data/processed/DRC_numerical_data_daily_metadata.json` | provenance of the series |
| `data/processed/uganda/numerical_data_uganda_cases.csv`, `…_numerical_values.csv` | Uganda: **20** cumulative confirmed, 2 deaths, **15 imported / 5 local**, 0 contacts under follow-up, last new case **2026-06-21**; dashboard frozen at 2026-07-28 |
| `data/spread-summaries/spread_summary.json` (reports to **2026-10-03**) | per-health-zone `status` and `last_confirmed_case_date` — the backbone of §4; also the country-level records |
| `data/context-summaries/context_summary.json` (reports to **2026-10-02**) | WHO / Africa CDC / INSP risk assessments, the two-week invasion-risk forecast, PoE traveller volumes and alerts, contact follow-up, laboratory positivity, security incidents |
| `data/npi-summaries/npi_summary.json` (reports to **2026-10-03**) | response measures; Uganda PoE regime (records end late July) |
| `data/pharma-summaries/pharma_summary.json` | vaccine/therapeutic context (ERVEBO stock-outs; not load-bearing here) |
| `data/web_research/flexible_summary.json`, `other_findings_summary.json`, `acceptance_summary.json`, `effectiveness_summary.json` | the published spillover model, the continental importation ranking, the IOM DTM South Sudan survey, the Kigonze dispersal, the Uganda border-closure trade impact. **Corpus ends `date_accessed: 2026-09-29`** — nothing new in-repo since the prior cycle, which is why I did my own bounded web pass (§3.3) |
| `data/raw/bdbv2026_mobility_data/data/cross-border-movements/processed/cross_border__poe_passengers__static.csv` + `data/processed/README_bdbv2026_mobility_data.md` | the only quantified cross-border flow layer in the repo — **DRC→Uganda only** (§3.4) |
| `forecasts/spread/2026-09-29_full.csv`, `reasoning/2026-09-29_spread-forecast-full.md` | the prior (§7). `prior_forecasts/` is **not** mounted in this run; the in-repo copies were used |

### Horizons and the probability window

Probabilities are cumulative and the brief defines the event as *"observed at
least once **after the information cutoff** and by `horizon_date`"*. The exposure
window is therefore measured **from the cutoff**, not from the anchor:

| horizon | `horizon_date` | `days_from_anchor` (recorded in the CSV) | **D = exposure days from the cutoff** |
|---|---|---|---|
| +1 | 2026-10-11 | 9 | **5** |
| +2 | 2026-10-18 | 16 | **12** |
| +3 | 2026-10-25 | 23 | **19** |
| +4 | 2026-11-01 | 30 | **26** |

The 01:00Z offset of the cutoff and end-of-day reporting are immaterial against a
5–26 day window. **The detection lag cancels out of `P_import`**: a case *reported*
in `(cutoff, horizon]` is one that *occurred* in a window of the same length
shifted back by the lag, so only the window length `D` matters. Same convention as
the 2026-09-29 cycle, and the `D` values happen to be identical (5/12/19/26),
which makes the two cycles directly comparable at equal exposure.

---

## 2. Neighbour set

Exactly **DRC's nine land-border neighbours**:

**Angola, Burundi, Central African Republic, Republic of the Congo, Rwanda,
South Sudan, Tanzania, Uganda, Zambia**, plus the `ANY_NEIGHBOUR` aggregate.
9 × 2 events × 4 horizons = 72 rows, + 8 aggregate rows = **80 rows**.

- **Uganda is a forecast target, not a source.** Its outbreak is `status: "ended"`
  in `spread_summary.json` (`first_case_date` 2026-05-15,
  `last_confirmed_case_date` 2026-06-21). Its May–July 2026 cases are used as
  **realized importation precedent** (§3.2 step 2), not as a second source.
- **France and Germany are excluded**: isolated imported / medevac events, no DRC
  land border (`spread_summary.json`: France `ended` 2026-06-24; Germany medevac).
  Confirmed independently by CDC's situation summary (web, §3.3).
- **Kenya, Ethiopia are excluded**: no DRC land border, notwithstanding their
  appearance in WHO's priority list and the continental importation preprint.

A full scan of `spread_summary.json` for country-level records returns exactly
**DRC 76, Uganda 3, France 1, Germany 1** — i.e. **no neighbour other than Uganda
has ever had a record, and Uganda's is closed.**

---

## 3. Evidence base

### 3.1 Current-outbreak facts (all in-repo)

**National incidence**, from `DRC_numerical_data_daily.csv`, new confirmed cases
per week to each Sunday:

`572 (09-13), 475 (09-20), 383 (09-27)`; last 14 days to the anchor
`8,442 − 7,614 = 828` → **414/week**; mean over the posterior window
(2026-06-08 → anchor, 116 days) `(8,442 − 598) / (116/7)` = **473.3/week**.
→ **trend scalar = 414.0 / 473.345 = 0.874627** (§5 step 3).

**Border-front status at the anchor** (`spread_summary.json`; "silence" =
`anchor_date − last_confirmed_case_date`):

| Front | Zones and last confirmed case | Status at anchor |
|---|---|---|
| **Uganda — south (Kasindi/Mpondwe axis)** | Beni, Kalunguta, Mabalako, Katwa, Kyondo, Lubero, Musienene, Butembo, **Alimbongo (new)**, **Kayna (resumed)** all **2026-10-02**; Mutwanga, Oicha, Masereka, Vuhovi **2026-10-01**; Biena 09-29; Manguredjipa 09-22 | **very hot, and extending south** |
| Uganda — Lake Albert | Rwampara, Bunia 10-02; Fataki 09-25; Tchomia 09-23; Drodro, Logo 09-04 | active |
| **Uganda / South Sudan — West Nile corridor** | Aru 08-28 (**35 d**), Boga 08-24 (39 d), Aungba 08-20 (43 d), Ariwara 08-17 (**46 d**), Mahagi `ended` 07-27 (67 d), Adja `ended` 07-26 | **still quiet** |
| **South Sudan — Haut-Uélé** | **Dungu 2026-09-18 — still the only case, now 14 d silent**; Wamba, Rungu 10-02; Boma Mangbetu 10-01; Pawa 09-30; Isiro 09-28; Gombari 08-20 (silent) | border zone **stalled**; interior active |
| **CAR — Bas-Uélé** | **Viadana 09-26 (6 d, no new confirmation)**; Ganga 09-11 (21 d); Buta 08-12 (51 d, silent) | **stalled this week** |
| **CAR / RoC — Sud-Ubangi** | **Bulu 09-22 (10 d), still 2 cases** | **stalled this week** |
| **RoC — Fluvial Corridor (Tshopo)** | Makiso-Kisangani 10-02; Mangobo 09-28; Kabondo 09-18; Bafwasende 09-12 | active, "a lull" noted 10-02 |
| Rwanda / Burundi — Kivu | Goma `ended` 05-25 (**130 d**); Miti-Murhesa (South Kivu) `ended` 05-29 (**126 d**) | **no adjacent affected zone** |
| Tanzania / Angola / Zambia | — | **no affected DRC province adjacent** |

National count at the anchor: **64 of 167 affected health zones (38.3%) in seven
provinces**; North Kivu **17 of 34 (50.0%)**; 246 of 3,104 health areas (7.9%).

**Qualitative drivers at or before the cutoff** (`context_summary.json`,
`npi_summary.json`):

- **The North Kivu front moved south.** `Alimbongo` became the only newly affected
  health zone of **2026-10-02** with **4 confirmed cases including 2 community
  deaths confirmed by post-mortem swab**; `Kayna` resumed on the same day with
  **2 community deaths** after a 28-day gap. Alimbongo was **#15 on WHO's
  two-week invasion-risk list** of 2026-09-13/20. Both sit on the RN2 axis running
  south from Butembo toward Kanyabayonga, Rutshuru and Goma.
- WHO's **two-week invasion-risk forecast** (last updated **2026-09-20**) still
  lists 19 unaffected zones at elevated risk, of which **six are Rwanda-facing**
  (Karisimbi, Rutshuru, Nyiragongo, Kirotshe, Rwanguba, Kibirizi), four are
  South-Sudan-facing (Watsa, Niangara, Poko, plus Makoro) and **Kamango** — the
  busiest quantified DRC→Uganda crossing — is still on it. I verified in
  `spread_summary.json` that **Kamango, Rutshuru, Watsa, Rethy and Niangara have
  still not been invaded** (zero records).
- **North Kivu is now the most intense province**: laboratory positivity **28.4%
  on 2026-10-02** (33 of 116) against 20.4% nationally; cumulative case fatality
  **59.1%** against 48.3% nationally; INSP describes community transmission there
  as *"active and sustained"*. Ituri is 75.5% of cumulative cases but only 42.4%
  of the day's new confirmations.
- **Ascertainment is leaning on post-mortem detection**: **22 of 38 confirmed
  deaths on 2026-10-02 (57.9%)** were community deaths found by post-mortem swab
  rather than deaths inside treatment centres (28 of 36 on 09-30; 19 of 24 on
  10-01). Chains that surface only at death are chains that were not under
  surveillance — and are exactly the chains that can reach a border undetected.
- **Contact follow-up fell again at the anchor**: 78.7% (09-29) → 80.6% (09-30)
  → 81.3% (10-01) → **73.1% on 2026-10-02** (23,876 of 32,654), far below the 95%
  target, **North Kivu weakest**.
- **Traveller screening on the DRC side is large and holding, but blind on three
  fronts.** 251,267 (09-28) → 252,041 (09-29) → 264,294 (09-30) → **275,103
  (10-01)** → 268,489 (10-02) travellers at monitored points, **97.0–97.9%
  screened**, all strategic PoE/PoC of Ituri, North Kivu and Tshopo carried as
  100% functional. But **Haut-Uélé, Bas-Uélé, South Kivu and Sud-Ubangi transmit
  no point-of-entry report at all** — the four provinces facing South Sudan, CAR,
  RoC and Burundi. North Kivu's PoE reporting completeness **fell to 81.0% (17 of
  21) on 2026-10-02**.
- **A traveller-screening worker was shot dead at a point of control.** On
  2026-09-26 at about 12:25 armed men raided the **Vulemba point of control**
  (Butuhe health area, Kalunguta HZ, North Kivu) and killed the provider assigned
  to traveller screening. Africa CDC lists it among that day's operational risks.
- **Post-mortem ascertainment failed at an Ituri crossing**: the body **coming
  from Uganda** intercepted at the **Dele point of control** (Rwampara HZ) on
  2026-09-26 could not be swabbed for want of cooperation from the security team;
  0% of bodies intercepted in the province that day were swabbed. Direct in-repo
  evidence of continuing two-way informal movement on the Uganda border.
- **The PoC network is catching moving cases**: alerts on 09-29 and 09-30 at the
  Mabakese PoC (Mambasa HZ, Ituri) were travellers **from Musienene** and **from
  Beni** (North Kivu), both validated as suspected and transferred. Good detection;
  also direct evidence that infectious people are moving along the axes.
- **Kigonze displacement site** (Bunia, ~19,000 people, covered by the response) is
  dispersing after security incidents from 2026-09-20; OCHA (2026-09-27) says this
  *"risks complicating epidemiological surveillance and outbreak-control efforts"*.
- **Fluvial Corridor**: INSP's key messages call **every day from 2026-09-11 to
  2026-10-02** for preparedness in the Fluvial Corridor provinces, from 09-27
  naming **Sud-Ubangi** explicitly. Africa CDC (2026-09-09) grades the Sud-Ubangi
  risk **High** and calls for *"reinforcing cross-border surveillance along the
  Ubangi River"* — the river that forms the RoC border.
- **South Sudan**: INSP carries *"pursue cross-border surveillance with South
  Sudan"* in its key messages **every day from 2026-09-18 to 2026-10-02**.
- **Response weakness on the two newest fronts**: Bas-Uélé **still lacks a
  standards-compliant Ebola treatment centre and an ambulance**, with 16 suspected
  patients held in non-compliant transit centres (2026-10-02); Pawa and Wamba
  (Haut-Uélé) likewise have no compliant treatment centre; a vaccination rumour at
  Titule (Bas-Uélé) pulled children out of school on 09-28.
- **Countervailing.** No neighbour has raised a **positive** PoE alert in any
  in-repo record. Uganda's official crossings have been closed since **2026-05-27**
  and the closure still bound as of **2026-09-17** (Radio Okapi: Kasindi delivery
  times stretched from ~1 week to as much as 3 months). Uganda completed its 42-day
  countdown and WHO certified the end of its outbreak in late August.

### 3.2 Method sources (web; URLs and dates)

1. **Chamla D, Belizaire MRD, Co IF, Jinadu K, Mamadu I, Atagbaza AO, Janabi MY.**
   *…recalibrated stochastic modelling study.* **Lancet Infect Dis**, published
   **2026-06-25**, doi:10.1016/S1473-3099(26)00320-8 —
   <https://www.thelancet.com/journals/laninf/article/PIIS1473-3099(26)00320-8/fulltext>;
   press release <https://www.eurekalert.org/news-releases/1133585>. In-repo at
   `data/web_research/flexible_summary.json`, topic *"cross-border spillover
   probabilities (stochastic SEIRD model)"* (confidence `high`), which is the
   authority for the figures used.
   **Method borrowed:** daily Poisson importation hazard, `P = 1 − exp(−∫hazard)`.
   **12-week importation probabilities**, calibrated to 598 cumulative confirmed
   cases as of 2026-06-08: **Uganda 94.2%, South Sudan 69.3%, Rwanda 8.6%,
   Burundi 2.0%.**
2. **Rainisch G, Shankar M, Wellman M, Merlin T, Meltzer MI.** *Estimates of
   Outbreak Risk from New Introductions of Ebola…* **Emerg Infect Dis**
   2015;21(8) — <https://wwwnc.cdc.gov/eid/article/21/8/15-0170_article>. Of 7
   Ebola introductions outside Guinea/Liberia/Sierra Leone by April 2015,
   **3 produced onward transmission** → base rate **q ≈ 3/7 = 0.43**.
3. **Historical analogue — 2018–2020 DRC (10th) EVD outbreak.** WHO tiered nine
   DRC-bordering countries at moderate-to-high risk (*Infect Dis Poverty*
   2022;11:125, <https://link.springer.com/article/10.1186/s40249-022-01040-5>).
   Over ~24 months **only Uganda** recorded importations (Kasese, June 2019, and a
   further introduction that August) and **none produced sustained onward
   transmission** (<https://www.cdc.gov/mmwr/volumes/68/wr/mm6850a3.htm>;
   <https://journals.plos.org/plosntds/article?id=10.1371%2Fjournal.pntd.0009967>).
   The strongest argument against high probabilities for Burundi, Rwanda and South
   Sudan on geography alone, and against a high `q` for Uganda.
4. **Continental importation-risk and readiness ranking** — medRxiv preprint,
   doi:10.64898/2026.07.21.26358330, posted 2026-07-27 (in-repo:
   `flexible_summary.json`, confidence `med`). Neighbours account for **85%** of
   estimated continental importation risk; **readiness gaps largest in South Sudan,
   Burundi and CAR** — the basis for the differentiated `q`. Not peer reviewed;
   used only for relative ordering, overridden by WHO's 2026-09-13 tiering.
5. **WHO IHR Emergency Committee, second meeting report, 2026-08-28** —
   <https://reliefweb.int/report/democratic-republic-congo/second-meeting-ihr-emergency-committee-epidemic-ebola-bundibugyo-virus-disease-democratic-republic-congo-meeting-report-28-august-2026>
   (in-repo). *"Beyond possible reintroduction into Uganda, the risk is highest for
   **South Sudan**, reflecting its connectivity with the DRC"*; CAR was **not**
   included when those estimates were computed — which is why CAR is handled by an
   explicit scaling rather than by the published model.
6. **IOM DTM, "South Sudan — Ebola Preparedness Flow Monitoring Survey, Round 2"**,
   1–31 Aug 2026, published **2026-09-28** —
   <https://reliefweb.int/attachments/6e145373-316c-54a0-a40f-2835e2104426/SSD_DTM_FMS_R2.pdf>
   (in-repo). **119,986 movements at 8 flow-monitoring points in one month**;
   entries averaged 2,085/day; **arrivals from DRC concentrated in Ezo, Yambio and
   Nzara** (the Western Equatoria counties facing Haut-Uélé/Bas-Uélé); **54%**
   repeat travellers, and among those who had travelled more than twice, **77% on
   the DRC corridor travel daily or weekly**; 79% have relatives at destination.
   Still the only quantified cross-border flow layer for a non-Uganda neighbour.
7. **Africa CDC, 2026-09-10** —
   <https://africacdc.org/news-item/south-sudan-and-uganda-sign-a-landmark-agreement-to-strengthen-cross-border-collaboration-on-health-security/>
   (in-repo). Uganda–South Sudan cross-border health-security agreement signed
   2026-09-07 — a risk-reducing item for South Sudan.
8. **WHO Disease Outbreak News DON618, 2026-09-25** —
   <https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON618>.
   Risk tiering: **very high in DRC, high for neighbouring countries sharing land
   borders, low elsewhere**; Dungu "heightens concern about further spread towards
   international borders". Still the most recent DON at the cutoff.

### 3.3 My own bounded web pass (2026-09-29 → cutoff)

The in-repo web corpus ends `date_accessed: 2026-09-29`, so I ran my own search for
anything published in the final week. **Nothing changed the picture.**

| Source (fetched 2026-10-06) | What it gives |
|---|---|
| **US CDC, Ebola Outbreak: Current Situation** — <https://www.cdc.gov/ebola/situation-summary/index.html> | Confirmed-case countries are exactly **DRC (8,442 / 4,080 as of 2026-10-02), Uganda (20 / 2, last case released from care 2026-07-16) and France (1 / 0)**. *"Frequent population movement and cross-border travel increase the risk of spread to **Uganda, South Sudan, Rwanda**, and to other areas."* US entry restriction on travellers who were in DRC within 21 days; Level-4 travel notice for Ituri and North Kivu. |
| **Wikipedia, 2026 Central Africa Ebola epidemic** — <https://en.wikipedia.org/wiki/2026_Central_Africa_Ebola_epidemic> (accessed 2026-10-06) | Cross-check of the DRC figures; Uganda closed its borders with DRC on **2026-05-27** with 21-day isolation for arrivals; Rwanda introduced mandatory quarantine for returning travellers on 2026-05-22. |
| **WHO AFRO publication page** (sitrep 19, data to 2026-09-20) — <https://www.afro.who.int/countries/democratic-republic-of-congo/publication/ebola-bundibugyo-virus-disease-outbreak-4> | Still the most recent WHO AFRO external situation report indexed at the cutoff; no sitrep 20/21 retrievable. Dungu "heightens concern about further spread towards international borders". |
| Searches for an imported case or alert in South Sudan (Ezo/Yambio/Nzara), CAR (Bangui), Rwanda, Burundi, RoC in the week to the cutoff | **No result.** No neighbour has reported a confirmed or validated BDBV case. |
| Searches for a Uganda border reopening | **No result**; last specific evidence remains Radio Okapi 2026-09-17 that the Kasindi closure still binds. Treated as still in force, flagged in §10. |

**Disagreement handling.** The web figures and the in-repo series **agree exactly**
(CDC: 8,442 / 4,080 as of 2026-10-02; a search snippet gives 8,224 confirmed as of
2026-09-29, which is the in-repo row for that date). Two minor disagreements, both
non-load-bearing and resolved in favour of the repo: (i) Wikipedia dates Uganda's
WHO certification to 2026-08-26 and the MoH declaration to 2026-07-28, while the
prior cycle's reading of the in-repo record gave 2026-08-25; (ii) Wikipedia says
64 health zones "as of 26 September", whereas `spread_summary.json` shows 63 until
Alimbongo took the count to 64 on **2026-10-02**. The repo is the reference.

### 3.4 The decisive data gap

`README_bdbv2026_mobility_data.md` and the mirror confirm that the **only
quantified cross-border flow layer is DRC→Uganda**: seven points of entry, mean
daily passengers **Kamango/Busunga 1,308; Mutwanga/Mpondwe 1,047; Mahagi/Goli 593;
Aru/Vurra 566; Ariwara/Odramacaku 448; Boga/Ntoroko 264; Binza/Busanza 131 —
total 4,357/day** (retrieved 2026-05-18). The OSRM (519×519), Flowminder and
IOM-DTM matrices are DRC-internal; the IDP layer ends 2025-12-22; the short-trip
matrices repeat one cohort-level destination profile across origins and cannot
parameterise origin-specific coupling. **For eight of the nine neighbours there is
no measured flow in this repo.** The IOM DTM South Sudan survey (§3.2 #6) partly
closes that gap for one of them.

**Drivers I could not assess quantitatively:** border porosity by neighbour;
informal-crossing volume (explicitly invisible to screening); refugee/IDP flow
volumes into Burundi, Rwanda and South Sudan (no in-repo layer since 2025-12-22);
mining-corridor labour mobility across the Zambia and Tanzania borders;
neighbour-side ascertainment sensitivity; and — new this cycle — **the absence of
any DRC-side point-of-entry reporting from Haut-Uélé, Bas-Uélé, South Kivu and
Sud-Ubangi**, which means the departure side of the South Sudan, CAR, RoC and
Burundi corridors is unmonitored in the record I have.

---

## 4. Per-neighbour driver assessment

Each neighbour's weekly hazard is `λ_post × trend_scalar × front_multiplier` (§5).
**The front multiplier is the only judgement; everything else is mechanical.**

### Uganda — front multiplier **×1.00** (unchanged) → λ = 0.061428/week
- **Proximity.** Split front. **Very hot in the south**: ten Kasindi/Mpondwe-axis
  zones had confirmed cases on the anchor date itself (Beni, Kalunguta, Mabalako,
  Katwa, Kyondo, Lubero, Musienene, Butembo, Alimbongo, Kayna), four more on
  10-01 (Mutwanga — the DRC side of Mpondwe, 1,047 pax/day — Oicha, Masereka,
  Vuhovi). Lake Albert active (Rwampara, Bunia 10-02). **Quiet in the north**: the
  Ariwara–Aru–Mahagi West Nile corridor WHO named as the main international route
  is silent 35–67 days. **Kamango** (Busunga, 1,308 pax/day, the busiest quantified
  crossing) is still unaffected but still on WHO's elevated-risk list.
- **Movement.** 4,357 mean daily passengers across the seven quantified PoEs.
- **Realized precedent.** 20 confirmed cases (15 imported / 5 local) May–June 2026;
  last importation **2026-06-21** — **103 days silent at the anchor, 107 at the
  cutoff**. This is the single strongest piece of evidence in the whole forecast
  and it is absorbed mechanically by the posterior, not by the multiplier.
- **Countervailing.** Official crossings closed since 2026-05-27 and still biting
  (Radio Okapi 2026-09-17); 27–32 PoEs screening with mandatory passenger locator
  forms, holding facilities, four BDBV laboratories; zero positive alerts ever;
  outbreak certified over; CDC confirms last Ugandan case left care 2026-07-16.
- **Against that.** A traveller-screening provider was **shot dead at the Vulemba
  point of control (Kalunguta) on 2026-09-26**; the Dele interception of a body
  **from Uganda** could not be swabbed the same day; North Kivu PoE reporting
  completeness fell to 81.0% on 10-02; contact follow-up 73.1% with North Kivu
  weakest; North Kivu positivity 28.4%; 57.9% of the day's confirmed deaths found
  post-mortem in the community.
- **Net.** Holding at **×1.00**. Shading down for a fourth consecutive week of
  silence would double-count what the Gamma–Poisson posterior already absorbs
  (T grew 16.14 → 17.14 weeks, which by itself cuts λ_post by ~3%). The new
  adverse items — a killed screener on the Uganda-facing axis, degrading North
  Kivu border reporting, and ten axis zones hot on the anchor date — offset the
  extra week of silence.

### South Sudan — front multiplier **2.00 → ×1.90** → λ = 0.030431/week
- **Down.** **Dungu produced no second case: a single case, 2026-09-18, now 14
  days silent at the anchor** (8 days last cycle). The specific border-adjacent
  front did not establish. Sixteen-plus weeks of exposure have produced **zero**
  South Sudanese cases; the published 69.3%/12 weeks remains a large
  over-prediction and the posterior already shrinks it ~5×. A Uganda–South Sudan
  cross-border health-security agreement was signed 2026-09-07.
- **Up.** Haut-Uélé as a whole is in *"active and sustained community
  transmission"* (INSP, 2026-10-02), with Wamba and Rungu confirming on the anchor
  date and Boma Mangbetu, Pawa and Isiro within four days; Watsa (#2), Niangara
  (#11) and Poko (#17) remain on WHO's invasion-risk list; INSP has repeated
  "pursue cross-border surveillance with South Sudan" **every single day** from
  09-18 to 10-02. The corridor itself is unchanged and large (~120k monthly
  movements, DRC arrivals into Ezo/Yambio/Nzara, 77% of frequent DRC-corridor
  travellers moving daily or weekly). **Haut-Uélé transmits no PoE report at all**,
  so departures toward South Sudan are unmonitored on the DRC side. Preparedness
  remains the weakest of the neighbours and the province is simultaneously managing
  mpox, cholera, measles and polio.
- **Net.** The two sides nearly cancel; the specific border-zone evidence
  (Dungu stalling) is the more direct, so a small shade down to **×1.90**.

### Central African Republic — **0.65 → 0.60 × the South Sudan hazard** → λ = 0.018258/week
- **Both CAR-facing fronts stalled this week.** (i) **Viadana** (Bas-Uélé) went
  from four confirmations in twelve days (09-15/23/24/26) to **no new confirmation
  in the six days to the anchor**; Bas-Uélé returned **no positive sample** on
  09-30 and 10-02. (ii) **Sud-Ubangi/Bulu** is unchanged at 2 cases, last 09-22
  (10 days), and INSP records for 10-02 that *"Sud Ubangi notified no confirmed
  case in the last 24 hours"*.
- **Still elevated.** WHO judged CAR at *"particularly high risk of importation"*
  together with Uganda and South Sudan (2026-08-16); Priority 1B (2026-09-13).
  Bas-Uélé's response is the weakest in the country — **no standards-compliant
  treatment centre and no ambulance**, 16 suspected patients in non-compliant
  transit centres on 10-02, a front-line provider infected in Ganga, a vaccination
  rumour emptying schools at Titule on 09-28, and **no PoE reporting from either
  Bas-Uélé or Sud-Ubangi**.
- **Countervailing.** No CAR-adjacent DRC health zone (Bondo, Ango, Monga, Zongo,
  Libenge) is affected. Viadana is several hundred km from the CAR border and the
  Sud-Ubangi cases are at Gwaka/Bulu, **not** at Zongo opposite Bangui.
- **Net.** Scaling down from 0.65 to **0.60** of South Sudan: the CAR-facing
  fronts stopped growing, but the structural exposure and the response gap remain.

### Republic of the Congo — **0.45 × the South Sudan hazard (unchanged)** → λ = 0.013694/week
- **Driver.** The **Fluvial Corridor**, not Sud-Ubangi alone. Kisangani is actively
  transmitting (Makiso-Kisangani 10-02, Mangobo 09-28, Kabondo 09-18, Bafwasende
  09-12) and is the head of Congo-river navigation; the Bulu index case reached
  Sud-Ubangi **by public river transport (*baleinière*)** after transiting South
  Kivu, Ituri and Tshopo, and his river contacts were never traced. INSP's key
  messages name the Fluvial Corridor every day 09-11 → 10-02, from 09-27 naming
  **Sud-Ubangi** explicitly; Africa CDC calls for reinforced cross-border
  surveillance **along the Ubangi River**, which forms the RoC border. WHO moved
  RoC to **Priority 1B** on 2026-09-13.
- **Countervailing.** Every intervening river-corridor province (Mongala, Équateur,
  Tshuapa) is unaffected; Kinshasa has no confirmed case; INSP notes "a lull is
  observed in Tshopo" on 10-02; RoC completed a repeat readiness assessment.
- **Net.** **Hold 0.45.** Sud-Ubangi quiet but Kisangani active: the two offset.
  RoC's absolute hazard still falls, because the South Sudan hazard it is scaled
  from fell.

### Rwanda — front multiplier **2.20 → ×2.60** → λ = 0.0075505/week — *the one substantive increase this cycle*
- **Up, and this is new.** For the first time in this outbreak the North Kivu front
  has moved **south down the RN2 toward the Rwanda-facing zones**:
  **Alimbongo** became the country's only newly affected health zone on
  **2026-10-02** (4 cases, 2 of them community deaths) and was **#15 on WHO's
  invasion-risk list**; **Kayna** resumed the same day with 2 community deaths
  after a 28-day gap; Lubero and Musienene confirmed on the anchor date and Biena
  on 09-29. Both new/resumed zones surfaced **only as post-mortem community
  deaths**, i.e. the chains were not under surveillance. North Kivu is now the
  most intense province (positivity 28.4%, CFR 59.1%, "active and sustained"
  community transmission, weakest contact follow-up at 78.5%, PoE reporting
  completeness down to 81.0%). **Six Rwanda-facing zones remain on WHO's
  elevated-risk list** (Karisimbi, Rutshuru, Nyiragongo, Kirotshe, Rwanguba,
  Kibirizi); IOM found one community-level alert in Rusizi District, Rwanda.
- **Down, and still decisive for keeping the number small.** **No Rwanda-adjacent
  DRC health zone is affected.** Goma's only case was 2026-05-25 (**130 days**);
  South Kivu `ended` 2026-05-29 (**126 days**). Rutshuru, Nyiragongo and Karisimbi
  have zero records. Kayna is still roughly 150 km from Goma. Rwanda completed a
  repeat readiness assessment and has maintained entry measures since May; the
  published model gave Rwanda only 8.6% over 12 weeks and none of it materialised.
- **Net.** **×2.60.** The front's distance to the Rwanda-facing zones shortened
  materially for the first time; the probability stays small in absolute terms
  (+4 = 0.028) because the posterior it multiplies is very small.

### Burundi — front multiplier **2.00 → ×2.10** → λ = 0.0015027/week
- Priority 1B; UNHCR identifies Burundi (with Rwanda and South Sudan) as at
  elevated risk from refugee movements out of eastern DRC; IOM flow monitoring
  covers six Burundian points of entry (Gatumba, Rumonge, Kobero and others), with
  alerts to date **all negative**.
- **But its proximate front is silent, not busy**: South Kivu's only ever affected
  zone (Miti-Murhesa) has been quiet **126 days**; Uvira/Gatumba has never been
  affected; South Kivu transmits no PoE report.
- **Net.** A small bump to **×2.10** for the same southward North Kivu movement
  that lifts Rwanda, discounted heavily because the movement is on the
  Butembo–Kanyabayonga–Goma axis, not the Uvira axis. Still the lowest hazard of
  the Priority-1B group.

### Tanzania (λ = 0.0012), Angola (λ = 0.0010), Zambia (λ = 0.0008) — **structural priors, unchanged**
Explicitly **labelled structural priors, not model outputs**: no confirmed case has
ever been reported in any DRC province adjacent to them (Tanganyika, Haut-Katanga,
Haut-Lomami, Kwango, Kongo-Central, the Lunda-facing zones), so there is no
front-proximity evidence to work from. All three are WHO **Priority 2**
(2026-09-13) and all three have completed repeat readiness assessments. They are
not set to zero because the continental preprint (§3.2 #4) lists all three among
high-risk destinations on combined air + land mobility. Ordering follows the
corridors named in the evidence: **Tanzania** (Lake Tanganyika / Kigoma links to
Uvira–South Kivu) > **Angola** (the Congo-river Fluvial Corridor toward Kinshasa
that INSP flags daily, plus road/air links) > **Zambia** (Kasumbalesa trucking,
with no proximate transmission at all). All three sit **below** the model-derived
Burundi hazard so that WHO's Priority-1B > Priority-2 ordering is respected.

---

## 5. Model — every step, with the arithmetic

Structure taken from the published WHO spillover model for this outbreak
(§3.2 #1): a Poisson importation hazard with `P = 1 − exp(−cumulative hazard)`.
All of this is coded in `reasoning/code/2026-10-06_spread-forecast-full_model.py`;
the numbers below are the evaluation of that code's formulas with that code's
constants (see the runtime note).

### Step 1 — published prior → weekly hazard
`λ⁰ = −ln(1 − P₁₂) / 12`

| | P₁₂ (published) | −ln(1−P₁₂) | **λ⁰ /week** |
|---|---|---|---|
| Uganda | 0.942 | 2.847312 | **0.2372760** |
| South Sudan | 0.693 | 1.180907 | **0.0984089** |
| Rwanda | 0.086 | 0.0899246 | **0.0074937** |
| Burundi | 0.020 | 0.0202027 | **0.0016836** |

### Step 2 — Gamma–Poisson update on what actually happened
Calibration origin **2026-06-08** (read back out of the series as the row with
cumulative confirmed = 598) → cutoff 2026-10-06 = **120 days = T = 17.142857 weeks**.
Confirmed importation events in that window (`spread_summary.json`):
**Uganda 1** (2026-06-21); **South Sudan, Rwanda, Burundi 0**.
Diffuse Jeffreys-style prior Gamma(shape = 0.5, rate = 1/λ⁰):

`λ_post = (0.5 + events) / (1/λ⁰ + T)`

| | 1/λ⁰ | +T | numerator | **λ_post /week** | implied 12-week P |
|---|---|---|---|---|---|
| Uganda | 4.214505 | 21.357362 | 1.5 | **0.0702334** | 0.567 |
| South Sudan | 10.161670 | 27.304527 | 0.5 | **0.0183120** | 0.197 |
| Rwanda | 133.44500 | 150.587857 | 0.5 | **0.0033203** | 0.039 |
| Burundi | 593.97900 | 611.121857 | 0.5 | **0.0008182** | 0.010 |

This step does the real work: South Sudan's published 69.3% implied ~4.3 expected
importations over the observed window, of which **zero** occurred, so the hazard is
shrunk ~5.4×.

### Step 3 — national-incidence trend scalar (read from the series, not typed)

```
recent_weekly = (C(2026-10-02) − C(2026-09-18)) / (14/7) = (8442 − 7614)/2 = 414.0
mean_weekly   = (C(2026-10-02) − 598) / (116/7)          = 7844 × 7/116 = 473.345
trend_scalar  = 414.000 / 473.345                        = 0.874627
```
The last two weeks are running ~12.5% below the average of the posterior window
(0.9121 last cycle → **0.874627** now), so every modelled hazard is scaled down.

### Step 4 — front multipliers, scalings and structural priors (§4)

| neighbour | construction | **λ /week** |
|---|---|---|
| Uganda | 0.0702334 × 0.874627 × **1.00** | **0.0614280** |
| South Sudan | 0.0183120 × 0.874627 × **1.90** | **0.0304307** |
| Central African Republic | **0.60** × λ(South Sudan) | **0.0182584** |
| Republic of the Congo | **0.45** × λ(South Sudan) | **0.0136938** |
| Rwanda | 0.0033203 × 0.874627 × **2.60** | **0.0075505** |
| Burundi | 0.0008182 × 0.874627 × **2.10** | **0.0015027** |
| Tanzania | structural prior | **0.0012000** |
| Angola | structural prior | **0.0010000** |
| Zambia | structural prior | **0.0008000** |
| **total Λ** | | **0.1358641** |

**Back-test.** Under the aggregate hazard,
`P(no importation into any neighbour over the 15.286 weeks since Uganda's last
importation on 2026-06-21)` = `exp(−0.1358641 × 15.285714)` = `exp(−2.07678)` =
**0.125**. Plausible but not comfortable — the intended posture, because several
multipliers describe conditions (Dungu, Sud-Ubangi, Viadana, Alimbongo/Kayna, the
Kigonze dispersal) that did **not** hold for most of those 15 weeks, so the current
hazard should sit above the trailing average. Last cycle the same back-test gave
0.115, so the model is now very slightly less aggressive.

### Step 5 — `imported_case`
`P_import(k) = 1 − exp(−λ · D_k / 7)`, with `D_k = 5, 12, 19, 26` days from the cutoff.

| neighbour | λ·D/7 at +1 / +2 / +3 / +4 | P at +1 / +2 / +3 / +4 (unrounded) |
|---|---|---|
| Uganda | 0.043877 / 0.105305 / 0.166733 / 0.228161 | 0.042928 / 0.099950 / 0.153575 / 0.204004 |
| South Sudan | 0.021736 / 0.052167 / 0.082598 / 0.113028 | 0.021502 / 0.050830 / 0.079278 / 0.106875 |
| Central African Republic | 0.013042 / 0.031300 / 0.049559 / 0.067817 | 0.012957 / 0.030815 / 0.048351 / 0.065568 |
| Republic of the Congo | 0.009781 / 0.023475 / 0.037169 / 0.050863 | 0.009734 / 0.023202 / 0.036487 / 0.049591 |
| Rwanda | 0.005393 / 0.012944 / 0.020494 / 0.028045 | 0.005379 / 0.012860 / 0.020286 / 0.027655 |
| Burundi | 0.001073 / 0.002576 / 0.004079 / 0.005581 | 0.001073 / 0.002573 / 0.004070 / 0.005566 |
| Tanzania | 0.000857 / 0.002057 / 0.003257 / 0.004457 | 0.000857 / 0.002055 / 0.003252 / 0.004447 |
| Angola | 0.000714 / 0.001714 / 0.002714 / 0.003714 | 0.000714 / 0.001713 / 0.002711 / 0.003707 |
| Zambia | 0.000571 / 0.001371 / 0.002171 / 0.002971 | 0.000571 / 0.001370 / 0.002169 / 0.002967 |

*Worked example (Uganda, +4):* `1 − exp(−0.0614280 × 26/7) = 1 − exp(−0.228161)
= 1 − 0.795996 = 0.204004 → **0.204**`, the CSV value.

### Step 6 — `local_transmission`
An importation reported at time `t` produces a **reported** onward-generation case
by horizon `h` with probability `q · F_G(h − t)`, where `G` is the delay from the
report of the importation to the report of its first onward case. Poisson thinning:

```
P_local(k) = 1 − exp( −(λ/7) · q · ∫₀^{D_k} F_G(u) du )
```

which is `≤ P_import(k)` by construction, since `∫₀^{D} F_G ≤ D` and `q ≤ 1`.
Because no importation has been reported anywhere as of the cutoff, the detection
lag cancels here too (an importation that occurred before the cutoff but is not yet
reported is exactly what the shifted-Weibull lower tail covers).

`G` is a **shifted Weibull**: minimum **4 days**, scale **10.84**, shape **1.3**
→ mean ≈ 14 d, sd ≈ 7.8 d. That is the ~15-day Ebola serial interval plus the
secondary case's onset-to-confirmation delay, minus the index case's own report
lag, with a hard floor of 4 days for a contact already under follow-up.

Integrals (identical `D` to last cycle, so identical values; I re-derived them
independently by Simpson's rule and agree to four significant figures — 0.01936,
1.91291, 6.47904, 12.50106):

`∫₀^{D} F_G du = 0.0194, 1.9123, 6.4784, 12.5005` for `D = 5, 12, 19, 26`.

`q` = P(≥1 *detected* onward generation | importation), anchored on the historical
base rate 3/7 ≈ 0.43 (§3.2 #2) and differentiated by readiness (§3.2 #4):

- **0.43** — South Sudan, CAR, Burundi (largest readiness gaps).
- **0.38** — Republic of the Congo, Angola.
- **0.28** — Uganda, Rwanda, Tanzania, Zambia. *Uganda sits here despite its five
  local cases in 2026* because its 2019 importations produced **zero** onward cases
  and its current capacity is far above its May-2026 level. A judgement, not a fit;
  `q = 0.43` would raise Uganda's +4 from 0.030 to 0.046.

| neighbour | `a = (λ/7)·q` | `a·I` at +1 / +2 / +3 / +4 | P (unrounded) |
|---|---|---|---|
| Uganda | 0.00245712 | 0.0000477 / 0.0046986 / 0.0159174 / 0.0307152 | 0.000048 / 0.004688 / 0.015791 / 0.030248 |
| South Sudan | 0.00186931 | 0.0000363 / 0.0035745 / 0.0121101 / 0.0233673 | 0.000036 / 0.003568 / 0.012037 / 0.023096 |
| Central African Republic | 0.00112159 | 0.0000218 / 0.0021448 / 0.0072660 / 0.0140204 | 0.000022 / 0.002142 / 0.007240 / 0.013923 |
| Republic of the Congo | 0.00074338 | 0.0000144 / 0.0014215 / 0.0048158 / 0.0092926 | 0.000014 / 0.001420 / 0.004804 / 0.009250 |
| Rwanda | 0.00030202 | 0.0000059 / 0.0005776 / 0.0019566 / 0.0037754 | 0.000006 / 0.000577 / 0.001955 / 0.003768 |
| Burundi | 0.00009231 | 0.0000018 / 0.0001765 / 0.0005980 / 0.0011539 | 0.000002 / 0.000177 / 0.000598 / 0.001153 |
| Tanzania | 0.00004800 | 0.0000009 / 0.0000918 / 0.0003110 / 0.0006000 | 0.000001 / 0.000092 / 0.000311 / 0.000600 |
| Angola | 0.00005429 | 0.0000011 / 0.0001038 / 0.0003517 / 0.0006786 | 0.000001 / 0.000104 / 0.000352 / 0.000678 |
| Zambia | 0.00003200 | 0.0000006 / 0.0000612 / 0.0002073 / 0.0004000 | 0.000001 / 0.000061 / 0.000207 / 0.000400 |

*Worked example (Uganda, +4):* `1 − exp(−(0.0614280/7) × 0.28 × 12.5005)
= 1 − exp(−0.0307152) = 0.030248 → **0.030**`.

### Step 7 — reporting floor
**0.001 in the CSV means "≤ 0.1%", not exactly 0.1%.** Flooring is monotone, so it
preserves the non-decreasing property, `local ≤ imported`, and the `ANY_NEIGHBOUR`
bounds. Three decimals (rather than two) is what lets Tanzania, Angola and Zambia
be differentiated at all (0.004 / 0.004 / 0.003 at +4) instead of collapsing onto a
common floor.

### `ANY_NEIGHBOUR` and the dependence assumption
Computed on the **unrounded** per-neighbour probabilities as **`1 − ∏ᵢ(1 − pᵢ)`**,
i.e. assuming **approximate independence across neighbours**. For the Poisson
`imported_case` process this collapses exactly to `1 − exp(−Λ_total · D/7)` with
`Λ_total = 0.1358641`; for `local_transmission` it collapses to
`1 − exp(−(Σᵢ aᵢ) · I_D)` with `Σᵢ aᵢ = 0.00672002`.

*Justification and its limit.* Independence is defensible because the nine
neighbours are reached by largely disjoint corridors — Kasindi/Mpondwe and West
Nile for Uganda, Haut-Uélé/Western Equatoria for South Sudan, Bas-Uélé and the
Ubangi river for CAR and RoC, the Kivu axis for Rwanda and Burundi, Lake
Tanganyika and the Katanga road corridors for Tanzania and Zambia. The residual
risk after conditioning on the common national-incidence term (already carried by
`trend_scalar`, which multiplies every modelled hazard) is close to independent.
The remaining correlation is **positive** (a single long-distance traveller of the
Sud-Ubangi type, or a regional surge, raises several hazards at once), and positive
correlation makes the true aggregate **lower** than the independent product. The
reported `ANY_NEIGHBOUR` is therefore a **mild upper estimate**, and it satisfies
the required bounds by construction:

| event | horizon | max pᵢ | **ANY** | Σ pᵢ | bound holds |
|---|---|---|---|---|---|
| imported_case | +1 | 0.043 | **0.092** | 0.097 | ✓ |
| imported_case | +2 | 0.100 | **0.208** | 0.226 | ✓ |
| imported_case | +3 | 0.154 | **0.308** | 0.349 | ✓ |
| imported_case | +4 | 0.204 | **0.396** | 0.472 | ✓ |
| local_transmission | +1 | 0.001 | **0.001** | 0.009 | ✓ |
| local_transmission | +2 | 0.005 | **0.013** | 0.017 | ✓ |
| local_transmission | +3 | 0.016 | **0.043** | 0.046 | ✓ |
| local_transmission | +4 | 0.030 | **0.081** | 0.084 | ✓ |

(`ANY` arithmetic, imported: `1 − exp(−0.1358641 × 5/7) = 1 − exp(−0.097046) = 0.092486`;
`…× 12/7 → 1 − exp(−0.232910) = 0.207775`; `…× 19/7 → 1 − exp(−0.368774) = 0.308418`;
`…× 26/7 → 1 − exp(−0.504638) = 0.396276`.
Local: `1 − exp(−0.00672002 × I_D)` for `I_D = 0.0194, 1.9123, 6.4784, 12.5005`
→ `0.000130, 0.012769, 0.042602, 0.080572`.)

---

## 6. Results

### `imported_case` — cumulative P(≥1 confirmed BDBV case reported in the country after the cutoff and by the horizon)

| neighbour | +1 (10-11) | +2 (10-18) | +3 (10-25) | +4 (11-01) |
|---|---|---|---|---|
| **Uganda** | 0.043 | 0.100 | 0.154 | **0.204** |
| **South Sudan** | 0.022 | 0.051 | 0.079 | **0.107** |
| **Central African Republic** | 0.013 | 0.031 | 0.048 | **0.066** |
| Republic of the Congo | 0.010 | 0.023 | 0.036 | 0.050 |
| Rwanda | 0.005 | 0.013 | 0.020 | 0.028 |
| Burundi | 0.001 | 0.003 | 0.004 | 0.006 |
| Tanzania | 0.001 | 0.002 | 0.003 | 0.004 |
| Angola | 0.001 | 0.002 | 0.003 | 0.004 |
| Zambia | 0.001 | 0.001 | 0.002 | 0.003 |
| **ANY_NEIGHBOUR** | **0.092** | **0.208** | **0.308** | **0.396** |

### `local_transmission` — cumulative P(≥1 locally acquired confirmed case)

| neighbour | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| Uganda | 0.001 | 0.005 | 0.016 | 0.030 |
| South Sudan | 0.001 | 0.004 | 0.012 | 0.023 |
| Central African Republic | 0.001 | 0.002 | 0.007 | 0.014 |
| Republic of the Congo | 0.001 | 0.001 | 0.005 | 0.009 |
| Rwanda | 0.001 | 0.001 | 0.002 | 0.004 |
| Burundi / Tanzania / Angola / Zambia | 0.001 | 0.001 | 0.001 | 0.001 |
| **ANY_NEIGHBOUR** | **0.001** | **0.013** | **0.043** | **0.081** |

---

## 7. Comparison with the 2026-09-29 forecast, and what changed

**The prior's +1 horizon has resolved, and it was right.**
`forecasts/spread/2026-09-29_full.csv` gave, for **2026-10-04**: Uganda 0.047,
South Sudan 0.024, CAR 0.016, RoC 0.011, Rwanda 0.005, all others 0.001,
`ANY_NEIGHBOUR` **0.102** — i.e. it put **89.8%** on "no neighbour reports a case
by 2026-10-04". **No neighbour did.** `spread_summary.json` (reports to
2026-10-03) still contains no country record other than DRC (`active`), Uganda
(`ended`, last case 2026-06-21), France (`ended`) and Germany (medevac); US CDC's
situation summary (fetched 2026-10-06) lists confirmed cases only in DRC, Uganda
and France; no WHO or Africa CDC product at or before the cutoff names a new
affected country. The realized zero is folded into this cycle's posterior
(T grew 16.143 → 17.143 weeks, which alone cuts every λ_post by ~3–6%).

Its `local_transmission` +1 (0.001 everywhere, ANY 0.001) also resolved correctly.

**No definitional changes this cycle** — the brief, the neighbour set (9 + ANY),
the 80-row shape, the header and the cutoff-anchored exposure window are all the
same as 2026-09-29, and the exposure days `D` are identical (5/12/19/26). The two
cycles are therefore directly comparable at equal exposure, which they were not
between 2026-09-22 and 2026-09-29.

**Substantive changes:**

| change | from | to | why |
|---|---|---|---|
| Posterior window `T` | 16.143 wk | **17.143 wk** | One more week of zero importations anywhere. Mechanical. |
| National trend scalar | 0.9121 | **0.874627** | Weekly confirmed cases 572 → 475 → 383; the 14-day rate to the anchor (414/wk) is now 12.5% below the posterior-window mean (473.3/wk). Read from the series. |
| **Rwanda** front multiplier | ×2.20 | **×2.60** | **The substantive call of this cycle.** Alimbongo (new, 2026-10-02, 4 cases incl. 2 community deaths, #15 on WHO's invasion-risk list) and Kayna (resumed, 2026-10-02, 2 community deaths after a 28-day gap) move the North Kivu front south down the RN2 toward the Rwanda-facing zones for the first time. North Kivu is now the most intense province (28.4% positivity, 59.1% CFR, weakest contact follow-up). Held back by the unchanged fact that no Rwanda-adjacent zone is affected (Goma 130 d, South Kivu 126 d). |
| South Sudan front multiplier | ×2.00 | **×1.90** | Dungu produced **no second case in 14 days** — the border-adjacent front did not establish. Offset, but not reversed, by "active and sustained community transmission" in Haut-Uélé and by the absence of any Haut-Uélé PoE reporting. |
| CAR scaling off South Sudan | 0.65× | **0.60×** | Both CAR-facing fronts stalled: Viadana no confirmation in 6 days after four in twelve; Bulu unchanged at 2 cases for 10 days; Bas-Uélé returned no positive sample on 09-30 or 10-02. |
| Burundi front multiplier | ×2.00 | **×2.10** | Same southward North Kivu movement as Rwanda, heavily discounted because it is on the Goma axis, not the Uvira axis. |
| Uganda front multiplier | ×1.00 | **×1.00** | Held. A fourth week of silence is already absorbed by the posterior; the killed Vulemba screener (09-26), the unswabbable body from Uganda at Dele (09-26), North Kivu PoE completeness down to 81.0% and ten axis zones hot on the anchor date offset it. |
| RoC scaling off South Sudan | 0.45× | **0.45×** | Held: Sud-Ubangi quiet, Kisangani active. |
| Tanzania / Angola / Zambia | 0.0012 / 0.0010 / 0.0008 | unchanged | No new evidence of any kind. |
| Reporting precision, `q` values, `G` parameters, independence rule | — | unchanged | Deliberately held so that the cycle-to-cycle difference is attributable to evidence, not to method churn. |

**Net effect on the headline numbers** (same `D`, so directly comparable):
Uganda +4 **0.221 → 0.204**, South Sudan **0.121 → 0.107**, CAR **0.080 → 0.066**,
RoC **0.056 → 0.050**, Rwanda **0.025 → 0.028** (the only riser),
`ANY_NEIGHBOUR` **0.430 → 0.396**. About three-quarters of the overall decline is
the trend scalar and the extra week in the posterior; the rest is the South Sudan
and CAR shades. The forecast is **slightly less alarming than last week at the
same exposure, with risk redistributing from the northern fronts toward Rwanda.**

---

## 8. Self-check performed

Run with read-only shell text tools against
`forecasts/spread/2026-10-06_full.csv` (the equivalent programmatic checks are
coded in `reasoning/code/2026-10-06_spread-forecast-full_validate.py`):

| check | result |
|---|---|
| header matches the contract byte for byte (and matches the 2026-09-29 file) | **pass** |
| 81 lines = 1 header + **80 data rows** | **pass** |
| 10 distinct `neighbour_country` values × 8 rows each; **DRC absent** | **pass** |
| 2 events × 4 horizons × 10 countries, each combination exactly 10 rows | **pass** |
| `days_from_anchor` ∈ {9, 16, 23, 30} paired correctly with `horizon_date` ∈ {2026-10-11, -18, -25, 2026-11-01} and `horizon` ∈ {+1..+4} | **pass** |
| `forecast_date` = 2026-10-06 and `anchor_date` = 2026-10-02 on every row; `source_countries` = DRC on every row | **pass** |
| every `probability` ∈ [0,1], written to exactly 3 decimals | **pass** (min 0.001, max 0.396) |
| **non-decreasing** across +1→+4 for every country × event | **pass** (inspected pairwise, all 20 series) |
| **`local_transmission` ≤ `imported_case`** at every country × horizon | **pass** (all 40 pairs printed side by side and compared) |
| `max_i p_i ≤ ANY ≤ min(1, Σ_i p_i)` per event × horizon | **pass** (all 8, table in §5) |
| anchor is the latest DRC-series date ≤ cutoff reporting cases or deaths | **pass** (2026-10-02; next row does not exist) |
| every current-outbreak figure traces to an in-repo file | **pass** (§1, §3.1) |
| every web input cited with URL and date | **pass** (§3.2, §3.3) |
| **`validate.py` re-derivation of all 80 values from the model module** | **NOT RUN** — blocked (see runtime note). Run it when execution is available. |

---

## 9. Leading indicators to watch

1. **A first case in Kanyabayonga, Rutshuru, Kibirizi, Rwanguba, Kirotshe,
   Nyiragongo, Karisimbi or Goma.** The RN2 is the live question this week.
   Alimbongo and Kayna are the two zones furthest south; the next step down that
   road is the single largest upward move available to **Rwanda** in this forecast,
   and would also reopen the Bunagana/Kisoro route to Uganda.
2. **A second confirmed case in Dungu, or a first in Watsa, Niangara, Faradje, Aba
   or Poko.** Would convert South Sudan from "a border zone had one case" back to
   "a border front is transmitting" and would justify restoring ×2.00 or above.
3. **Any confirmed case in Bondo, Ango, Monga, Zongo or Libenge** — the CAR-facing
   zones. A case in **Zongo** (directly opposite Bangui) would be the single
   largest upward move available to CAR.
4. **A third/fourth case in Bulu, or spread to Gemena or down the Ubangi.** Would
   raise CAR and RoC together and activate the river corridor in earnest.
5. **A first case in Kamango or Binza** (North Kivu; Busunga 1,308 pax/day — the
   busiest quantified crossing — and Busanza 131 pax/day), both still on WHO's
   elevated-risk list.
6. **Re-activation of the West Nile axis** (a new case in Mahagi, Aru or Ariwara) —
   the fastest route back to a higher Uganda number and simultaneously a South
   Sudan signal via Eastern Equatoria. Currently 35–67 days silent.
7. **Any point-of-entry reporting at all from Haut-Uélé, Bas-Uélé, South Kivu or
   Sud-Ubangi**, and the first **positive** alert anywhere in the IOM neighbour
   series. The first positive alert is the earliest hard evidence of an
   importation; the series is currently all-negative.
8. **Whether North Kivu's border PoE reporting recovers from 81.0%**, and whether
   further attacks follow the Vulemba killing. Screening degradation on the hottest
   axis is the mechanism by which the Uganda number would be wrong on the low side.
9. **Any easing of Uganda's border closure** — a step change in formal crossing
   volume, currently the single largest brake on the highest hazard. Its October
   status could not be established from any source at or before the cutoff.
10. **National incidence direction and the share of deaths found post-mortem.**
    The trend scalar is 0.875 and falling; but 57.9% of the day's confirmed deaths
    on 2026-10-02 were community deaths, and national positivity rose to 20.4%, so
    the apparent decline may be partly an ascertainment artefact.

---

## 10. Key uncertainties

- **The model could not be executed in this session.** The arithmetic in §5–§6 was
  done by hand from the coded formulas, and the structural self-checks were run;
  the one check not performed is the automated re-derivation. I consider the risk
  of an arithmetic slip low (every exponential is shown, and the results are
  internally consistent and close to the prior cycle's at the same exposure) but
  **non-zero**, and it should be closed by running `..._validate.py`.
- **No measured cross-border mobility for eight of nine neighbours.** The repo's
  flow layer is DRC→Uganda only; the IOM DTM survey partly covers South Sudan.
  Every other hazard rests on the published model, WHO tiering and front-proximity.
  This remains the single biggest data gap for this task. New this cycle:
  **four provinces facing four different neighbours file no PoE report at all.**
- **The published model over-predicted, and by how much to correct it is a
  judgement.** Its 69.3%/12-week South Sudan figure has been falsified by more than
  seventeen weeks of zero cases. A different prior shape would move South Sudan by
  a factor of ~2 either way.
- **Front multipliers are reasoned, not fitted.** ×1.00 / ×1.90 / ×2.60 / ×2.10 and
  the 0.60 / 0.45 scalings are the dominant source of spread in the +4 numbers.
  The Rwanda increase in particular rests on a **single day's** data (2026-10-02,
  Alimbongo + Kayna); if those turn out to be isolated post-mortem detections with
  no onward chain, ×2.20 would have been right.
- **Ascertainment, in both directions.** Contact follow-up fell to 73.1% at the
  anchor; 57.9% of confirmed deaths that day were community deaths found
  post-mortem; national positivity is 20.4% with North Kivu at 28.4%. An
  importation may already have occurred and not yet be detected — which would push
  probability mass *earlier* than this model places it. Conversely a neighbour with
  weak surveillance may detect late, pushing mass from +1/+2 toward +3/+4. These
  pull in opposite directions and I have not tried to net them.
- **Is the national decline real?** Weekly confirmed cases fell 572 → 475 → 383,
  and the trend scalar is 0.875. But rising laboratory positivity and the high
  share of post-mortem detections are both consistent with testing failing to keep
  up rather than with transmission falling. If the decline is an artefact, every
  hazard here is scaled too low by up to ~15%.
- **Geographic redistribution matters more than the national total.** Ituri is
  75.5% of cumulative cases but only 42.4% of the day's new confirmations; North
  Kivu is at 17 of 34 health zones and is the most intense province. The hazard is
  moving toward the Rwanda/Uganda axis even as the national total softens.
- **The Sud-Ubangi itinerary is unresolved.** Outlets disagree on the case's route
  (reporting that he travelled through Rwanda and Uganda), symptom-onset location
  and death date by up to three days and ~700 km. If that itinerary is real it is
  evidence of undetected international transit and would argue for higher Rwanda
  and Uganda hazards. **Flagged, not resolved, and not used to move a number.**
- **Uganda's border status in October is unknown.** No source at or before the
  cutoff states whether the closure was eased; it is treated as still in force, and
  it is the largest single brake on the largest single hazard.
- **Independence for `ANY_NEIGHBOUR`** is an approximation; the true aggregate is
  somewhat lower than the reported value.
- **Structural priors** for Tanzania, Angola and Zambia have no front evidence
  behind them at all. They are honest placeholders, not estimates, and they are
  deliberately kept below the lowest model-derived hazard.
