# Cross-border spillover forecast — BDBV 2026 — forecast_date 2026-08-04

**Output CSV:** `/home/user/Ebola-Forecast-Claude-all-data-Full/forecasts/spread/2026-08-04_full.csv`
**Model script:** `/home/user/Ebola-Forecast-Claude-all-data-Full/reasoning/2026-08-04_spread-forecast-full_model.py`

- `forecast_date` = **2026-08-04** (run context)
- `anchor_date` = **2026-08-02** — INSP situation report N°080 for reporting day 2 Aug 2026, the last row of `data/processed/DRC_numerical_data_daily.csv`
- `source_countries` = **DRC** (see §2 — Uganda's outbreak was declared over on 28 July 2026)
- Horizons `+1..+4` = **2026-08-09, 2026-08-16, 2026-08-23, 2026-08-30** (Sundays; `days_from_anchor` 7/14/21/28)
- 10 neighbours × 2 events × 4 horizons + 8 `ANY_NEIGHBOUR` rows = **88 rows**

This document forecasts **spillover risk to neighbours only**. It contains no forecast
for the DRC itself, and the DRC never appears as a `neighbour_country`.

---

## 1. Evidence base

### 1.1 In-repo (primary — all epidemiological figures below trace here)

| File | What was taken from it |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | National cumulative confirmed cases/deaths, 2026-05-14 → **2026-08-02** (3,802 confirmed / 1,707 confirmed deaths, CFR 44.9%; 14,466 suspected under investigation). Weekly incidence and the calibration windows. |
| `data/processed/DRC_numerical_data_daily_metadata.json` | Anchor provenance: INSP SitRep N°080, `https://insp.cd/sitrep-n080-mve-b_02-08-2026/`, PDF `SitRep_MVE_RDC_N_080_02-08-2026.pdf`, reporting day 2026-08-02. |
| `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda case series to 2026-07-28: cumulative 20 confirmed, **last new confirmed case 2026-06-21**, zero new cases for 37 consecutive days to the dashboard cut-off. |
| `data/processed/uganda/numerical_data_uganda_numerical_values.csv` | Uganda as of 2026-07-28: 20 confirmed, **15 imported / 5 local**, 2 deaths, 18 recoveries, **0 current admissions, 0 active contacts under follow-up**, 831 contacts listed and all completed, 2,482 persons tested, 5,465 travellers screened, 2,105 inbound / 1,714 outbound travellers. |
| `data/processed/uganda/numerical_data_uganda_metadata.json` | `dashboard_as_of_date` 2026-07-28. |
| `data/spread-summaries/spread_summary.json` | Per-country and per-health-zone status, first/last confirmed case dates, WHO SitRep 11 (data as of 2026-07-26) **health-zone 21-day case counts**, WHO's named transmission corridors, Africa CDC's cross-border risk statements, and **Uganda's end-of-outbreak declaration**. |
| `data/context-summaries/context_summary.json` | WHO regional risk level and the WHO **preparedness prioritisation framework** (Priority 1A/1B/2/3, readiness scores); South Sudan (#111), Kenya (#159), Bas-Uele (#161) readiness records; PHEIC (#20); Africa CDC PHECS (#34); INSP spread-dynamics findings (#162). |
| `data/npi-summaries/npi_summary.json` | Uganda **border closure** and PoE screening (#64, #36, #90, #91); WHO/Africa CDC travel-and-border guidance and the count of countries with restrictions (#21); DRC–Uganda joint 90-day cross-border plan and Aru/Kasenyi cross-border ETC + mobile lab (#92). |
| `data/web_research/flexible_summary.json` | #5 **Lancet Infect Dis stochastic SEIRD cross-border importation probabilities**; #39 continental importation-risk and readiness ranking; #22 BDBV incubation period; #49 US CDC inter-case interval; #4 R0; #9 SSHAP mining/mobility and the Goli–Mahagi–Bunia road; #16 airline gateways; #33 FEWS NET border-closure effects; #62 Ebola in displacement sites. |
| `data/raw/bdbv2026_mobility_data/data/cross-border-movements/processed/cross_border__poe_passengers__static.csv` | **Observed** mean daily passengers at the 7 DRC→Uganda points of entry (total 4,357/day), by DRC health zone. |
| `data/raw/bdbv2026_mobility_data/data/osrm/processed/osrm__travel_time__static.matrix.csv` | 519 × 519 OSRM road **travel-time** matrix (minutes), the effective-distance layer. |
| `data/raw/bdbv2026_mobility_data/README_bdbv2026_mobility_data.md` | Dataset provenance, units, missing-value conventions and caveats (used to decide what each layer may and may not support). |
| `reasoning/2026-07-28_spread-forecast-full.md`, `forecasts/spread/2026-07-28_full.csv`, `scripts/spillover_hazard_model_20260728.py` | Prior run, used as a **prior only** — see §8 for what changed and why. |

Two mobility layers were deliberately **not** used as risk drivers, on the README's own
caveats: `data/IDP` (coverage ends 2025-12-22, before the outbreak) and
`data/flowminder_short_trips` (origin rows are duplicated cohort aggregates, so they are
not an OD matrix and cannot parameterise origin-specific coupling). The March 2026
Flowminder inflow/outflow pair is byte-identical and therefore unusable for direction.
The April 2026 Flowminder OD matrix is DRC-internal only, so it cannot score
cross-border coupling.

### 1.2 Web (method and historical precedent only — no current-outbreak figures taken online)

| Source | Used for |
|---|---|
| Iannelli, Koher, Brockmann et al., *Inferring country-specific import risk of diseases from the world air transportation network*, PLOS Comput Biol 20(1):e1011775, `https://doi.org/10.1371/journal.pcbi.1011775` (accessed 2026-08-04) | The **effective-distance import-risk framework**: `d_eff = d0 − ln(P)`, import probability declining in effective distance, with a fixed-throughput exit probability at each node given by the node's own weight relative to its downstream catchment. This is the source of the **catchment normalisation** `D_g` in §4. |
| US CDC, *Estimates of Outbreak Risk from New Introductions of Ebola with Immediate and Delayed Transmission Control*, Emerg Infect Dis 21(8), Aug 2015, `https://wwwnc.cdc.gov/eid/article/21/8/15-0170_article` (accessed 2026-08-04) | Negative-binomial **branching-process bounds** for the consequence of one introduction. Delayed control: R₀ = 2.9 for the imported index case, R_c = 0.3 afterwards; immediate control R = 0.3 (or 0.1); dispersion k ∈ {0.1, 1, 10}. Reported P(>10 transmissions) 7–13% under delayed control vs 0.04–1% under immediate control. Used to bound `q_j` (§5). |
| Kasese/Uganda 2019 importation record from the 2018–2020 DRC Nord-Kivu outbreak — Ebola disease outbreak in DRC and Uganda, ECDC, `https://www.ecdc.europa.eu/en/ebola-outbreak-democratic-republic-congo-and-uganda`; CDC MMWR 68(50), `https://www.cdc.gov/mmwr/volumes/68/wr/mm6850a3.htm` (accessed 2026-08-04) | **Historical spillover precedent**: an outbreak of comparable final size (~3,300 cases as of Nov 2019, ~3,481 total) on the same border produced only **4 confirmed exported cases into Uganda** over ~23 months (a family cluster of 3 into Kasese in June 2019 plus one later case), and **zero** confirmed exportations into Rwanda, Burundi, South Sudan or Tanzania. Used as the low-end reality check in §6. |

---

## 2. Frame — source country set and derived neighbour set

### 2.1 The source set changed: Uganda is no longer affected

`data/spread-summaries/spread_summary.json` (Uganda country record) states, from Africa CDC
executive situation brief No. 71 for reporting date 27 July 2026 (published 28 July), that
**Uganda's Ministry of Health declared the outbreak over on 28 July 2026**; the record's
`status` is `"ended"`, and Africa CDC briefs No. 74, 75 and 76 (30, 31 July, 1 August 2026)
each repeat the declaration and note that Uganda's figures are now "retained only as
historical cumulative totals". The DRC country record adds that this leaves "the DRC as the
only country with an ongoing outbreak". Uganda's own dashboard corroborates: last confirmed
case 2026-06-21, 0 admissions, 0 contacts under follow-up.

This is a national Ministry of Health declaration relayed by Africa CDC — the most
authoritative available statement — so, per the instruction to adjust the neighbour set if the
affected set changes:

- **`source_countries` = `DRC`** (Uganda removed).
- **Uganda moves from source to target.** Any further confirmed case in Uganda would be a
  *re-introduction*, which is exactly the `imported_case` event. Omitting Uganda would drop
  the single highest-risk country in the region.

### 2.2 Neighbour set (10 countries)

DRC's nine land-border neighbours minus the affected country (static border geography, used
only to enumerate the set):

**Uganda, South Sudan, Rwanda, Burundi, Central African Republic, Republic of the Congo,
Tanzania, Zambia, Angola** — plus **Kenya**.

**Kenya is retained although it has no DRC land border.** It is a second-order neighbour via
the Uganda transit corridor: SSHAP's Ituri context briefing (in-repo, flexible_summary #9)
records that "the Goli–Mahagi–Bunia road links Ituri to Uganda **and Kenya**" with prevalent
informal cross-border trade; WHO's own prioritisation framework places Kenya in **Priority 2**
(earlier Tier II, High Priority) and WHO assessed and equipped Kenyan isolation units and
finalised SOPs on 12 July 2026 specifically "to strengthen readiness for a potential
importation event"; the continental importation-risk analysis (flexible_summary #39) ranks
Kenya among the high-risk destinations; and the airline-gateway analysis (#16) names Kenya
among the higher-probability international gateway countries. It was also in the neighbour set
of the prior run, so retaining it preserves comparability. Its coupling is modelled explicitly
as attenuated Uganda transit plus an air-hub term, and this is flagged as a structural prior.

### 2.3 Exclusions

- **France** (spread_summary #41, imported case 2026-06-24, status `silent`) and **Germany**
  (#58, the 12 July 2026 Frankfurt medevac of a US humanitarian logistics worker from Bunia):
  isolated imported cases with **no border adjacency**. Excluded by definition. Both are used
  as *evidence* in §5 (neither produced secondary transmission).
- **Ethiopia, South Africa, Nigeria** and the rest of the continental high-risk list
  (flexible_summary #39): no DRC land border and, unlike Kenya, no documented direct
  overland corridor from the affected provinces. Excluded.
- **Bas-Uele** and other unaffected DRC provinces: internal, not neighbour countries. Used as
  a leading indicator (§7).

---

## 3. Anchor and the state of the source epidemic

| Quantity (all in-repo) | Value |
|---|---|
| Anchor | INSP SitRep N°080, reporting day **2026-08-02** |
| Cumulative confirmed cases / deaths | **3,802 / 1,707** (CFR 44.9%) |
| New confirmations on the anchor day | 58 (Ituri 39, North Kivu 18, Haut-Uélé 1) |
| Weekly confirmed incidence at the anchor | ~**500/week** (3,360 on 27 Jul → 3,802 on 2 Aug = 442 in 6 days) |
| Confirmed cases in the 21 days to the anchor | **1,570** across 44 zones (WHO SitRep 11 health-zone table + INSP N°077–080) |
| Affected health zones / provinces | **51 of 140** across 5 provinces (Ituri, North Kivu, Haut-Uélé, Tshopo, South Kivu); Lubero (North Kivu) newly affected **on the anchor day** |
| Provincial share of new confirmations, 26 Jul–2 Aug | Ituri ~77%, North Kivu ~20%, Haut-Uélé ~3%, Tshopo/South Kivu 0 |
| WHO overall risk | **High at regional level, low globally** (PHEIC, 16 May 2026); WHO SitRep 11 (26 Jul) "assesses the risk of further spread as **high**"; Africa CDC risk level **HIGH**, PHECS declared 18 May 2026 |

**WHO's named corridors** (SitRep 11, data as of 2026-07-26, via spread_summary): internal —
Butembo–Beni–Goma, Bunia–Komanda–Mambasa–Nia-Nia–Kisangani, Bunia–Mongbwalu–Wamba–Isiro;
**cross-border** — the **Ariwara–Aru–Mahagi corridor** towards Uganda's West Nile region *and
onward to Eastern Equatoria State, South Sudan*, plus **Bunia–Nizi–Mahagi**,
**Bunia–Tchomia (Lake Albert)** and **Beni–Kasindi**. Every cross-border route WHO names
points at **Uganda or South Sudan only**. WHO states explicitly that "South Sudan, together
with Uganda, remains at high risk of importation".

**The border belt lit up in July.** WHO's 21-day counts to 2026-07-26 in the
Uganda/South-Sudan frontier zones: Tchomia 22, Mahagi 10, Adja 11, Ariwara 7, Aungba 5,
Logo 4, Aru 2, Boga 0. Mahagi's first case was 15 July, Ariwara's 11 July, Adja's 19 July —
i.e. **the West Nile / Lake Albert frontier only became an active exportation source in the
second half of July**, after the six-week window in which Uganda detected nothing. That
transition is the single most important change in this forecast.

**Aggravating context (in-repo).** Confirmed cases in ≥16 Ituri displacement sites hosting
>270,000 IDPs (OCHA, 20 Jul 2026); artisanal gold mining with a highly mobile seasonal labour
force and constant movement between mine sites and Bunia (SSHAP); repatriation of the dead to
home villages for burial; and INSP's own research pillar attributing interprovincial and
cross-border spread to **uncontrolled movement of patients and of dead bodies, numerous
uncontrolled border crossing points, and corruption at intra- and inter-provincial checkpoints**
(reported for 27 July 2026).

---

## 4. Method — force-of-importation survival model

For neighbour *j*, the weekly hazard of a **first laboratory-confirmed importation** is

```
lambda_j = kappa * alpha_j * [ (1-phi) * L_j/L_UGA_cal  +  phi * (A_tot/A_ref) * H_j/H_UGA ]
```

and the cumulative probability by horizon *+k* is `1 - (1-lambda_j)^k`. Both channels are
normalised to their Uganda value at the calibration point, so `phi` is literally "the share of
Uganda's hazard carried by the long-range channel".

**Land channel — effective distance with catchment normalisation.**

```
L_j = SUM_z  A_z * SUM_{g in gates_j}  s_g * exp(-T(z,g)/tau) / D_g
D_g = SUM over all 519 DRC health zones z' of exp(-T(z',g)/tau)
```

- `A_z` = confirmed cases in health zone *z* in the 21 days to the anchor (WHO SitRep 11
  health-zone table; INSP N°077–080 for zones affected after 26 July). Full table in the script.
- `T(z,g)` = OSRM road travel time in minutes (in-repo matrix, `retrieved_on 2026-03-17`).
- `s_g` = gateway throughput. For **Uganda these are the observed** mean daily passengers from
  the in-repo PoE file (Kamango/Busunga 1,308; Mutwanga/Mpondwe 1,047; Mahagi/Goli 593;
  Aru/Vurra 566; Ariwara/Odramacaku 448; Boga/Ntoroko 264; Binza/Busanza 131 — the script
  asserts these against the file). For every other neighbour `s_g` is a **structural prior** on
  the same passengers/day scale (values and rationale in the script's `GATES` dict).
- `D_g` is the effective-distance model's exit-probability logic: a border post has a **fixed**
  daily throughput shared among the origin zones that can reach it, so a high-volume post sitting
  in a dense road network (Goma–Gisenyi, Kinshasa–Brazzaville) offers only a small share of its
  traffic to a distant origin zone. Without `D_g` the model attributed almost as much coupling to
  Rwanda as to Uganda, which contradicts WHO's corridor assessment.
- `tau` = 450 minutes (≈ one long day's driving). Swept over 300/450/600/900 — see §6.

**Hub channel.** `H_j` is a **structural prior** on the relative volume of long-range travel out
of the affected region into country *j* (regional trunk road + air), normalised to Uganda = 1.00:
Kenya 0.25, Rwanda 0.18, South Sudan 0.12, Tanzania 0.10, Republic of the Congo 0.10, Zambia
0.06, Angola 0.06, Burundi 0.05, CAR 0.03. Uganda dominates because Kampala is the market and
medical-referral destination for Ituri and North Kivu (SSHAP) and because **this is the channel
that actually produced the 2026 Kampala cluster** — cases moved ~1,000 km from Ituri to Kampala,
not across the adjacent border. `phi` = 0.50 (structural prior; swept 0.3/0.5/0.7).

**Ascertainment.** `alpha_j` = P(an importation is detected *and* laboratory-confirmed inside the
horizon). Because the forecast event is a *detected* confirmed case, better surveillance raises
it. **Structural prior** from the in-repo WHO readiness evidence: Uganda 1.15 (32 PoEs
screening, mobile labs at Bwera and Arua, holding facilities, mandatory digital Passenger
Locator Forms), Rwanda 1.10, Kenya 1.10 (isolation units + SOPs assessed 12 Jul), Tanzania 1.00,
Zambia 1.00, Angola 0.95 (repeat readiness assessment completed 19 Jul), Republic of the Congo
0.90, South Sudan 0.85, Burundi 0.80, CAR 0.70 (the three with the largest readiness gaps per
flexible_summary #39). Note the average readiness score across WHO Priority 1 and 2 countries
has been stuck at **58%** since 31 May 2026.

**Calibration of the single absolute scale `kappa`.** Uganda detected **no importation in the
6 weeks 22 Jun – 2 Aug 2026** while DRC confirmed incidence roughly doubled. With 0 events in
6 weeks the Jeffreys (Gamma(0.5, 6)) posterior mean *window-average* weekly hazard is
0.5/6 = **0.0833/wk**. `kappa` is solved so that `lambda_Uganda`, evaluated on a reconstructed
window-average profile, equals 0.0833/wk. The reconstruction uses the zone set affected by the
window midpoint (12 July 2026, `first_case_date ≤ 2026-07-12`) with the anchor relative shares,
rescaled to the window-average 21-day national incidence
`(3802 − 1048)/6 weeks × 3 weeks = 1,377` cases. Forward hazards are then evaluated on the
**anchor** profile, so the July escalation of the West Nile / Lake Albert belt raises the
forward hazard **endogenously** rather than by hand.

**Reconciliation with the published model.** Chamla, Belizaire, Co, Jinadu, Mamadu and Atagbaza
(WHO), *Size of the 2026 Ebola outbreak and risk of cross-border spillover from Bundibugyo virus
in Ituri Province, DR Congo*, **Lancet Infect Dis, 25 June 2026**,
`doi:10.1016/S1473-3099(26)00320-8` (in-repo flexible_summary #5) reports 12-week importation
probabilities **Uganda 94.2%, South Sudan 69.3%, Rwanda 8.6%, Burundi 2.0%** → constant weekly
hazards 0.2373, 0.0984, 0.00749, 0.00168. The published forecast is a **log-space blend** of the
two hazard estimates:

| | model h/wk | Lancet h/wk | weight on model | blended h/wk | 4-week P |
|---|---|---|---|---|---|
| Uganda | 0.0945 | 0.2373 | **0.80** | 0.1136 | 0.383 |
| South Sudan | 0.0118 | 0.0984 | 0.50 | 0.0341 | 0.130 |
| Rwanda | 0.0271 | 0.00749 | 0.50 | 0.0142 | 0.056 |
| Burundi | 0.0044 | 0.00168 | 0.50 | 0.0027 | 0.011 |

Weights: **Uganda 0.80 on the model**, because Uganda's own realised record (zero importations
in the six weeks to the anchor) is direct evidence and *is* the calibration target; the Lancet
value implies P(0 events in 6 weeks) = 0.24, so it is discounted but not ignored. **0.50 for
South Sudan, Rwanda and Burundi**, where neither has any realised importation, so the two
estimates are independent and equally credible. This is also what fixes the model's known
weakness: the OSRM car profile under-states travel time on the conflict-affected
Butembo–Beni–Goma road, so the raw model over-weighted Rwanda (0.104) relative to South Sudan
(0.046) — the opposite of both WHO's corridor assessment and the Lancet ordering. The blend
restores South Sudan ≫ Rwanda. For the six neighbours the Lancet does not cover, the model
hazard is published unchanged.

**Local transmission.** An importation in week *i* yields a **detected** onward generation by
week *k* with probability `q_j · f(k−i)`, so
`P_local_j(k) = 1 − PROD_{i≤k} (1 − h_j(i)·q_j·f(k−i))`.

- `q_j` = P(≥1 secondary case | introduction). For a negative-binomial offspring distribution,
  `P(≥1 secondary) = 1 − (1 + R/k)^(−k)`: **0.21** at R = 0.3, k = 0.5 (immediate isolation) up to
  **0.62–0.74** at R = 2.9 (delayed recognition) — the CDC EID 2015 delayed- vs immediate-control
  scenarios. `q_j` is placed in that interval by readiness: Rwanda 0.22; Uganda, Kenya 0.25;
  Tanzania, Zambia, Angola 0.28; Republic of the Congo 0.32; South Sudan, Burundi 0.45;
  **CAR 0.50** (largest readiness gap). Realised in-repo precedent supports the spread: Uganda's
  15 imported cases produced **5 locally acquired cases** (4 of them health workers), i.e. ≥1
  onward generation did establish; the imported cases in **France** and **Germany** produced
  **none**, WHO noting that the absence of secondary transmission after the France case
  "demonstrates the effectiveness of rapid public health measures".
- `f(d)` = P(the onward generation is confirmed within *d* further weeks) = **[0.05, 0.35, 0.72,
  0.90]**, from BDBV mean incubation **6.3 days** (Bongiovanni et al., Int J Infect Dis,
  28 Jun 2026, `doi:10.1016/j.ijid.2026.108939`, flexible_summary #22) plus the **10–16 day**
  average inter-case interval reported by US CDC (MMWR 75(22), 11 Jun 2026, flexible_summary
  #49). A second-generation case is therefore typically confirmed ~2 weeks after its index.

**`ANY_NEIGHBOUR`** = `1 − PROD_j (1 − p_j)`, computed on the **unrounded** model values (four
neighbours sit below the 0.01 reporting floor, so multiplying floored values would manufacture a
spurious aggregate — ten floors of 0.01 alone would read as 0.10), then clipped into
`[max_j p_j , SUM_j p_j]` of the published rows so the aggregate stays coherent with them.
**Assumption: approximate independence across neighbours.** This is an over-statement of the
union: a regional surge, or one index case that travels onward through two countries, correlates
the risks. The clip guarantees `max_j p_j ≤ ANY ≤ SUM_j p_j` at every horizon (verified).

**Reporting floor.** Probabilities are published to 2 dp with a floor of **0.01**. For CAR,
Angola, Zambia and Burundi, and for most `local_transmission` cells, the model value is below
0.005; **0.01 there should be read as "at or below one percent", not as a precise estimate**.
None of these events is judged impossible, and none is judged certain.

---

## 5. Per-neighbour driver assessment

Unrounded model diagnostics (from the script): `T_min` is the road travel time from the nearest
**active** DRC health zone to that neighbour's nearest border gateway; `L/L_UGA` is the land
coupling relative to Uganda's calibration value.

| Neighbour | nearest active zone → gateway | T_min (min) | days since its last case | L/L_UGA | h/wk | **+4 imported** | **+4 local** |
|---|---|---|---|---|---|---|---|
| Uganda | Tchomia → Tchomia (PoE zone) | **0** | **0** | 1.127 | 0.1136 | **0.38** | 0.06 |
| South Sudan | Ariwara → Ariwara | **0** | 13 | 0.247 | 0.0341 | **0.13** | 0.03 |
| Rwanda | Lubero → Goma | 206 | **0** | 0.475 | 0.0142 | **0.06** | 0.01 |
| Kenya | (no land border; Uganda transit) | – | – | 0.068 | 0.0141 | **0.06** | 0.01 |
| Tanzania | Lubero → Uvira | 456 | 0 | 0.013 | 0.0046 | 0.02 | 0.01 |
| Rep. of the Congo | Makiso-Kisangani → Gemena | 1,295 | 22 | 0.003 | 0.0038 | 0.02 | 0.01 |
| Burundi | Lubero → Uvira | 456 | 0 | 0.093 | 0.0027 | 0.01 | 0.01 |
| Zambia | Lubero → Pweto | 1,472 | 0 | 0.004 | 0.0026 | 0.01 | 0.01 |
| Angola | Lubero → Kahemba | 2,289 | 0 | 0.001 | 0.0024 | 0.01 | 0.01 |
| CAR | Isiro → Bili (Bas-Uele) | 716 | 0 | 0.012 | 0.0012 | 0.01 | 0.01 |

**Uganda — 0.11 / 0.21 / 0.30 / 0.38 (imported); 0.01 / 0.01 / 0.03 / 0.06 (local).**
By far the highest. *Up:* WHO explicitly assesses Uganda at "high risk of reintroduction because
of the ongoing outbreak in the neighbouring DRC and of sustained transmission along the
Ariwara–Aru–Mahagi corridor … and along the Bunia–Nizi–Mahagi, Bunia–Tchomia (Lake Albert) and
Beni–Kasindi routes"; Africa CDC repeats in every brief that the affected zones near the Ugandan
border (Mahagi, Aru, Ariwara) sustain cross-border risk. Four of the seven observed PoE zones
(Mahagi 593/day, Aru 566, Ariwara 448, Boga 264) are themselves currently affected — `T_min = 0`,
which no other neighbour has except South Sudan. Tchomia, on Lake Albert directly opposite
Ntoroko, had 22 cases in 21 days and a case on the anchor day. Realised precedent is the
strongest of any neighbour: **15 detected imported cases**, ~10× the per-case exportation rate of
the 2018–2020 Nord-Kivu outbreak. Total observed outbound flow 4,357 passengers/day at 7 PoEs.
*Down:* the six-week zero is real and is the calibration anchor; official crossings have been
closed to non-essential travel since 27 May 2026 (still in force at the last report,
19 July); 32 PoEs screening with 5,465 travellers screened; two mobile laboratories at the
border points of **Bwera and Arua**; holding facilities and mandatory digital Passenger Locator
Forms; the joint DRC–Uganda 90-day cross-border plan with a cross-border ETC and mobile
laboratory at **Aru/Kasenyi**; and post-declaration enhanced surveillance is fresh (7 days old at
`forecast_date`). WHO nonetheless notes "possible informal cross-border movement **linked to the
border closures**", and FEWS NET records that the closure pushed trade informal in West Nile —
so the closure displaces rather than eliminates the flow. Net: 0.38 at +4 — between the mobility model
calibrated on the six-week zero (0.33) and the Lancet's 0.66 four-week equivalent.

**South Sudan — 0.03 / 0.07 / 0.10 / 0.13; local 0.01 / 0.01 / 0.02 / 0.03.**
The clear second. *Up:* the only country besides Uganda that WHO names as "at high risk of
importation"; WHO's Ariwara–Aru–Mahagi corridor runs "onward to **Eastern Equatoria State**";
Ariwara (7 cases/21 d) and Aru (2) sit on the frontier, and the adjacent Aru-territory zones
Adja (11), Aungba (5, with cases on 26 and 30 July and 2 August) and Logo (4, with a new
diagnostic laboratory installed 20 July and health-worker infections from 23 July) are all
active; Haut-Uélé's northward cluster — Isiro 12, Wamba 11, Pawa 10, Boma Mangbetu 7, Rungu 1 —
sits on WHO's Bunia–Mongbwalu–Wamba–Isiro corridor pointing at the Aba/Faradje frontier
(Ariwara→Aba is 142 minutes by road). INSP names cross-border exchange with **Uganda and South
Sudan** in every situation report. Readiness gaps are among the largest of any neighbour
(flexible_summary #39). *Down:* zero realised importations in 11 weeks; a smaller and poorer road
network than the Uganda corridor; and South Sudan has been the **most heavily prepared**
neighbour since 13 June — a readiness tabletop exercise, WHO's first regional deployment, two
treatment units assessed, a five-day integrated master training-of-trainers for 80+ frontline
health workers in Juba, and one of only three high-priority countries (with Angola and Tanzania)
to have **completed a repeat readiness assessment with a significant score improvement**
(19 July). Its `q = 0.45` is high, so a South Sudan importation is more likely than most to
generate onward transmission — hence local_transmission reaching 0.03, the second highest.

**Rwanda — 0.01 / 0.03 / 0.04 / 0.06; local at the floor.**
*Up:* two very high-volume crossings (Goma–Gisenyi, Bukavu–Rusizi); WHO's Butembo–Beni–Goma
corridor "connecting the outbreak area with major population centres"; and — the key new
signal — **Lubero (North Kivu) recorded its first confirmed case, a death, on the anchor day
itself**, which moves active transmission to within 206 minutes' road time of the Rwandan
border, closer than any zone before it. North Kivu is running ~20% of national confirmations
(Katwa 84 cases/21 d, Butembo 32, Musienene 23, Beni 16, Kyondo 9). Flagged among the
high-risk destinations in flexible_summary #39. *Down:* the Goma health zone's episode is
**ended** (single case, 25 May, 69 days before the anchor) and South Kivu's only affected zone,
Miti-Murhesa, is likewise ended (last case 29 May); so there is currently **no active
transmission in the two DRC health zones that actually touch Rwanda**. Rwanda is WHO Priority
1B with a comparatively strong health system. The Lancet's 8.6%/12 weeks is the lowest of the
four modelled neighbours after Burundi. The raw model put Rwanda above South Sudan; the blend
corrects that, and I regard the residual 0.06 as the most uncertain single number in this
forecast.

**Kenya — 0.01 / 0.03 / 0.04 / 0.06; local at the floor.** Structurally different from the
others: no land border, so the coupling is the Uganda land channel attenuated by a transit
factor (0.06) plus the largest hub term after Uganda. *Up:* named among the higher-probability
international gateway countries (#16); among the high-risk destinations in the continental
ranking (#39); the Goli–Mahagi–Bunia road runs on to Kenya with prevalent informal trade
(SSHAP); Nairobi is the regional air and transit hub; WHO Priority 2 with active preparedness
deployment. Kenya's detection capacity is good (isolation units and SOPs assessed and finalised
12 July), which *raises* the probability that any importation is confirmed. *Down:* two borders
must be crossed, and it is Uganda's own screening regime that stands between the epicentre and
Kenya. Insensitive to `tau` (no land gateway) and moves 0.042–0.068 across the `phi` sweep.

**Tanzania — 0.01 / 0.01 / 0.01 / 0.02.** Coupled only via Lake Tanganyika ferries (Kalemie,
Uvira→Kigoma) at 456+ minutes from the nearest active zone, plus air. WHO Priority 2; among the
high-risk destinations in #39 (largely on air mobility); one of the three countries with a
**completed repeat readiness assessment** (19 July). No active transmission anywhere near
Tanganyika province.

**Republic of the Congo — 0.01 / 0.01 / 0.01 / 0.02.** The road kernel is the wrong instrument
here: the real corridor is the **Congo River** — Kisangani (Tshopo) downstream to Kinshasa and
across to Brazzaville — which the model can only capture through the hub term. Tshopo is an
affected province (Makiso-Kisangani, Lubunga, Mangobo, and Wanie-Rukula confirmed 29 July) but
its activity is low (6 cases in 21 days) and it reported no new confirmation on 26 July or
1–2 August. WHO Priority 2. *This is the neighbour whose risk is most likely to be
under-estimated by the model's structure*; the `phi` sweep moves it 0.009–0.023.

**Burundi — 0.01 at every horizon.** Coupled only through Uvira/Gatumba (456 minutes from the
nearest active zone, and that zone is Lubero, 800 km north). South Kivu has had **no confirmed
case since 29 May 2026** and its single affected zone is closed. WHO Priority 1B and one of the
three countries with the largest readiness gaps (#39), with a regional preparedness deployment
ongoing since 19 July — so `q = 0.45` is high, but the importation hazard itself is very low.
The Lancet puts Burundi at 2.0% over **12** weeks, i.e. ~0.7% over four.

**Zambia — 0.01; Angola — 0.01.** Both are 1,470–2,290 minutes' road time from the nearest
active zone (Haut-Katanga and Kongo Central/Kwango are entirely unaffected) and neither appears
in any WHO-named corridor. Both are WHO Priority 2 and appear in the continental high-risk list
(#39) chiefly through air mobility and, for Zambia, the Lubumbashi–Kasumbalesa trunk road.
Angola completed a repeat readiness assessment on 19 July. Non-zero but ≤1%.

**Central African Republic — 0.01 at every horizon, but the fastest-*rising* risk in relative
terms.** The Haut-Uélé cluster (Isiro, Pawa, Boma Mangbetu, Rungu, Wamba — 41 cases in the 21
days to the anchor, *all* of these zones first affected on or after 25 June) is expanding
north-west along WHO's Bunia–Mongbwalu–Wamba–Isiro corridor towards Bas-Uele, and
**INSP/COUSP and WHO sent a joint preparedness mission to Buta (Bas-Uele) on 26 July 2026**
precisely for that reason, from an explicitly low base. Isiro→Bili (Bas-Uele) is 716 minutes.
But the actual CAR crossings on that axis (Bondo, Monga, Bili, Yakoma) are minor bush posts, and
the one high-volume crossing (Zongo–Bangui) is ~1,800 minutes away. CAR carries the **largest
readiness gap of any neighbour** (#39) and therefore the **highest `q` = 0.50** and the lowest
ascertainment (`alpha` = 0.70): an importation there is the least likely to be caught early and
the most likely to become local transmission. Its `local_transmission` and `imported_case` rows
are both at the 0.01 floor only because the importation hazard is so small.

**Countervailing measures common to all neighbours.** WHO and Africa CDC continue to advise
**against** travel or trade restrictions in line with the IHR and AU instruments, while 18
countries maintained advisories, entry restrictions, screening, quarantine requirements or
transport disruptions (15–19 June 2026); regional preparedness is coordinated through the
Continental BDBV Incident Management Support Team launched in Kampala on 27 June under
"One Plan, One System, One Report", covering 11 additional high-risk countries; all ten
Priority 1 and 2 countries have completed and shared contingency plans (28 June); and IHR
National Focal Point profiles have been updated. Against that, the average readiness score
across Priority 1 and 2 countries has been **flat at 58% since 31 May**, and only 30 of 47
Member States had updated their readiness assessment by 19 July.

---

## 6. Reality checks

**Against the published model.** The Lancet SEIRD 12-week probabilities imply four-week
equivalents of Uganda 0.66, South Sudan 0.34, Rwanda 0.03, Burundi 0.007. This forecast gives
0.38 / 0.13 / 0.06 / 0.01 — lower for Uganda and South Sudan (because neither has produced an
importation in the six and eleven weeks respectively since that model was calibrated to 598
cases on 8 June), slightly higher for Rwanda and Burundi. Ordering preserved.

**Against historical precedent.** The 2018–2020 DRC Nord-Kivu outbreak reached a comparable
final size on the same border and exported only **4 confirmed cases to Uganda** in ~23 months
(≈0.02 introduction events/week) and **zero** to Rwanda, Burundi, South Sudan or Tanzania. That
argues strongly for keeping the non-Uganda neighbours low, and this forecast does. But the 2026
outbreak has already exported **15 detected cases to Uganda in ~5 weeks** — roughly a ten-fold
higher per-case exportation rate — plus two intercontinental exports (France, Germany). So
Uganda's 0.38 is not in tension with history; the rest of the set is anchored by it.

**Against the continental ranking.** flexible_summary #39 finds neighbours account for **85%** of
estimated continental importation risk, with high-risk destinations South Sudan, Rwanda, Kenya,
Tanzania, Zambia, Ethiopia, Burundi, Angola, CAR (plus non-neighbours) and readiness gaps
largest in South Sudan, Burundi and CAR. The ordering here — South Sudan ≫ Rwanda ≈ Kenya >
Tanzania ≈ Republic of the Congo > Burundi ≈ Zambia ≈ Angola ≈ CAR — is consistent with it.

**Parameter sensitivity (+4 `imported_case`, sweeping `tau` ∈ {300, 450, 600, 900} min and
`phi` ∈ {0.3, 0.5, 0.7}).** Uganda 0.382–0.383 (it is the calibration target, so by construction
insensitive); South Sudan 0.120–0.140; Rwanda 0.048–0.069; Kenya 0.042–0.068; Republic of the
Congo 0.009–0.023; Tanzania 0.011–0.025; Burundi 0.009–0.014; Zambia 0.006–0.016; Angola
0.006–0.014; CAR 0.003–0.009. **No published value changes by more than one rounding step
across the whole grid**, and no ordering flips.

---

## 7. Leading indicators to watch

1. **Any confirmed case in Uganda's West Nile districts (Arua, Zombo, Yumbe, Nebbi, Madi-Okollo)
   or Ntoroko/Kasese** — a Ugandan re-introduction would arrive there rather than in Kampala,
   because the Ariwara–Aru–Mahagi and Tchomia/Lake Albert corridors feed West Nile and Ntoroko
   directly. Watch the Bwera and Arua mobile laboratories' positivity, and whether Uganda's
   PoE screening throughput (5,465 travellers screened, 32 PoEs) or its post-declaration
   surveillance intensity drops.
2. **Case counts in Mahagi, Ariwara, Aru, Adja, Aungba, Logo and Tchomia.** These seven zones are
   the exportation engine for both Uganda and South Sudan; 61 cases in the 21 days to the anchor
   and every one of them either newly affected or reactivated in July. Sustained growth there is
   the fastest route to a materially higher Uganda and South Sudan hazard.
3. **The first confirmed case in a DRC health zone that physically touches South Sudan
   (Aba, Faradje, Doruma, Dungu) or CAR (Bondo, Monga, Bili, Ango).** `T_min` for those two
   countries is currently 0 and 716 minutes respectively; a case *in* a frontier zone would
   collapse it and roughly double the corresponding hazard.
4. **The Lubero–Rutshuru–Goma axis.** Lubero's first case on 2 August is the closest active
   transmission has come to Rwanda. Confirmed cases in Lubero, Kayna, Rutshuru, Kirotshe or
   Goma would move Rwanda from ~0.06 into the 0.15–0.25 range.
5. **Reactivation of Tshopo / Kisangani and any confirmed case in Bas-Uele or Équateur.**
   Kisangani is the river gateway to Kinshasa and Brazzaville; the Buta preparedness mission
   (26 July) marks the axis. This is the trigger for the Republic of the Congo and CAR.
6. **Whether Uganda reopens its DRC border.** Reopening would cut informal crossing but sharply
   raise measured formal flow; either way the composition of the Uganda hazard changes and the
   calibration should be revisited.
7. **Whether WHO's regional risk assessment (currently "high"), Africa CDC's risk level
   (currently HIGH) or the WHO priority tiers change**, and whether the Priority 1+2 average
   readiness score moves off 58%.
8. **Any medevac or air-detected case in Nairobi, Kigali or Dar es Salaam** — the hub channel is
   the only route by which the far neighbours can be reached quickly, and two intercontinental
   medevacs have already occurred.

---

## 8. Key uncertainties, and what is prior rather than evidence

**Explicitly labelled structural priors** (not derived from in-repo evidence):

- All non-Uganda **gateway throughput values `s_g`**. Only the seven DRC→Uganda PoE volumes are
  observed. Everything for South Sudan, Rwanda, Burundi, Tanzania, Zambia, CAR, Republic of the
  Congo and Angola is a prior on the same passengers/day scale. This is the largest single
  source of uncertainty in the relative ordering below Uganda, and it is why the Lancet blend
  matters.
- The **hub-connectivity vector `H_j`** and the hub share `phi` = 0.50.
- The **Kenya transit attenuation** (0.06) and, more fundamentally, Kenya's inclusion in the
  neighbour set at all.
- The **ascertainment vector `alpha_j`** and the **onward-transmission vector `q_j`** (the latter
  bounded by the CDC EID branching-process interval, but placed within it by judgement).
- The **exponential travel-time kernel** with `tau`, and the identification of which DRC health
  zone serves as each neighbour's border gateway (static border geography, used as reference).
- The **calibration-window zone reconstruction** for 12 July 2026 (anchor relative shares applied
  to the June/July-affected zone set) — an approximation, because no zone-level 21-day counts
  are available in-repo for that date.
- The **log-space blend weights** (0.80 for Uganda, 0.50 for the others).

**Substantive uncertainties:**

1. **The six-week Uganda zero is the load-bearing observation and it may be a detection
   artefact.** Uganda's outbreak was declared over 7 days before `forecast_date`; if surveillance
   intensity has already fallen, the true importation hazard is higher than the observed zero
   implies and Uganda's 0.38 is too low. Conversely, if the closure and PoE regime genuinely
   works, it is too high. `alpha_Uganda` = 1.15 partly offsets the first risk.
2. **Ascertainment cuts both ways for the readiness-gap countries.** The forecast event is a
   *detected, laboratory-confirmed* case. South Sudan, Burundi and CAR have the highest porosity
   *and* the weakest detection; an importation there could remain invisible for the whole four
   weeks. Their `imported_case` probabilities are therefore biased downward relative to true
   introduction risk, while their `local_transmission` probabilities are the more informative
   number.
3. **OSRM travel times are optimistic and static** (`retrieved_on 2026-03-17`, car profile on
   OpenStreetMap). The Butembo–Beni–Goma road in particular runs through conflict-affected
   territory with armed-group checkpoints, so the 206–293 minute times to Goma understate real
   travel. This inflated Rwanda in the raw model; the Lancet blend is the correction, but the
   residual Rwanda value remains the least well-determined.
4. **No 2026 cross-border OD matrix exists in the mirror.** The IDP layer ends 2025-12-22,
   the Flowminder short-trip layers are cohort aggregates rather than OD matrices, the March
   Flowminder inflow/outflow pair is byte-identical, and the April 2026 matrix is DRC-internal.
   The PoE file's observation window is undocumented and its means are unweighted across 1–4
   sitreps per post. Cross-border coupling for nine of the ten neighbours therefore rests on
   priors, not measurement.
5. **The DRC epidemic is still growing and the growth is partly a data artefact.** INSP flagged
   the 22 July jump (+369 confirmed cases in one day) as mainly the integration of harmonised
   Ituri and North Kivu provincial databases, and WHO's SitRep 11 attributes 272 of the 839 cases
   added in the week to 26 July to retrospective reconciliation. The hazard scales linearly with
   `A_tot`, so any further reconciliation step will move these probabilities without any real
   change in exportation pressure. The anchor-to-calibration ratio used here is a modest 1.14.
6. **Independence in `ANY_NEIGHBOUR` is wrong in the conservative direction.** A regional surge
   correlates the risks, and one index case travelling Ituri → Uganda → Kenya would produce two
   correlated events. The published aggregate (0.55 at +4 for `imported_case`) should be read as
   an upper-leaning estimate within its `[0.38, 0.71]` bounds.
7. **BDBV-specific gaps.** There is no BDBV-specific evidence on viral persistence in survivors
   (flexible_summary #22), which matters for flare-up and for the interpretation of Uganda's
   end-of-outbreak declaration; and the molecular-clock anomaly and detection-ceiling questions
   (#20, #11) mean the true infectious prevalence driving `A_z` may be understated.
8. **Four neighbours are published at the 0.01 floor** (Burundi, Zambia, Angola, CAR). Their true
   model values are 0.011, 0.010, 0.010 and 0.005 — differentiated in the table above but not at
   2-dp resolution. They are ordered in §5 and should be compared there, not in the CSV.

---

## 9. Change from the prior run (2026-07-28)

The prior forecast is a **prior only**; nothing was copied. What changed:

| | 2026-07-28 | 2026-08-04 |
|---|---|---|
| `source_countries` | `DRC;Uganda` | **`DRC`** (Uganda declared over 28 Jul 2026) |
| Neighbours | 9 (Uganda absent) | **10** (Uganda added as a target) |
| Anchor | 2026-07-25 (2,536 confirmed) | **2026-08-02** (3,802 confirmed) |
| Method | judgement-set 4-week targets with a fixed hazard-growth factor | **mobility-based effective-distance hazard**, calibrated on the realised Uganda importation record and blended with the published Lancet hazards |
| Highest-risk neighbour at +4 | South Sudan 0.20 | **Uganda 0.38**, then South Sudan 0.13 |
| `ANY_NEIGHBOUR` +4 imported | 0.33 | **0.55** |

The aggregate rose chiefly because Uganda entered the target set with the largest hazard of any
neighbour. South Sudan fell from 0.20 to 0.13 after being re-derived from the mobility model and
reconciled with the Lancet hazard rather than set by judgement, and after crediting the
substantial preparedness investment there (repeat readiness assessment completed, two ETUs
assessed, Juba training-of-trainers). Rwanda rose from 0.05 to 0.06 on the Lubero signal.
