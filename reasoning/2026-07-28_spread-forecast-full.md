# Cross-border spillover forecast — BDBV 2026 — forecast_date 2026-07-28

**Output CSV:** `/home/user/Ebola-Forecast-Claude-all-data-Full/forecasts/spread/2026-07-28_full.csv`
**Model script:** `/home/user/Ebola-Forecast-Claude-all-data-Full/scripts/spillover_hazard_model_20260728.py`
**Prior forecast:** none — no `reasoning/*_spread-forecast-full.md` existed in the repository before this run (first spillover run).

This file estimates the probability that **neighbouring** countries observe a BDBV
event. It contains **no forecast for DRC or Uganda themselves**; those two are the
*sources* of spillover and never appear as `neighbour_country`.

---

## 1. Anchor

| item | value | source |
|---|---|---|
| `anchor_date` | **2026-07-25** | `data/processed/DRC_numerical_data_daily.csv` (last row); `data/processed/DRC_numerical_data_daily_metadata.json` → INSP SitRep N°72, `https://insp.cd/sitrep-n072-mvb_25-07-2026/` |
| DRC anchor value | **3,200 cumulative confirmed cases, 1,405 confirmed deaths (CFR 43.9%)** | same |
| DRC geography at anchor | **48 of 140 health zones affected in 5 provinces** (Ituri, North Kivu, South Kivu, Haut-Uélé, Tshopo); 47 in active transmission | `data/spread-summaries/spread_summary.json` entry `DRC` (INSP reporting days 20–25 Jul 2026) |
| Uganda anchor | **20 confirmed cases (15 imported, 5 local), 2 deaths; last confirmed case 2026-06-21; 42-day countdown opened 2026-07-16; 0 contacts under follow-up** | `data/processed/uganda/numerical_data_uganda_numerical_values.csv` (as-of 2026-07-21), `…_metadata.json`, `spread_summary.json` entry `Uganda` |
| `forecast_date` | **2026-07-28** (run context, Tuesday) | — |

**Horizons.** Reporting week-endings for this outbreak are **Sundays**: the WHO AFRO
external situation reports in `data/context-summaries/context_summary.json`
(`report_history`) carry data-as-of dates 2026-05-31, 06-07, 06-14, 06-21, 06-28,
07-05, 07-12, **07-19** — every one a Sunday. The four week-endings on/after
`forecast_date`:

| horizon | horizon_date | weekday | days_from_anchor |
|---|---|---|---|
| +1 | 2026-08-02 | Sunday | 8 |
| +2 | 2026-08-09 | Sunday | 15 |
| +3 | 2026-08-16 | Sunday | 22 |
| +4 | 2026-08-23 | Sunday | 29 |

Probabilities are **cumulative** — the chance the event is first observed at any
time up to and including the end of the week ending `horizon_date`.

---

## 2. Frame — source countries and neighbour set

**Source (affected) countries = `DRC;Uganda`.** DRC is in active, accelerating
transmission. Uganda's episode is recorded as *silent, not closed*: last confirmed
case 21 June 2026, the 42-day countdown only started on 16 July 2026 and no
end-of-outbreak declaration has been made
(`spread_summary.json` → `Uganda`, Africa CDC briefs of 16–21 July 2026). It is
therefore retained as a source, not moved into the neighbour set.

**Derived neighbour set (union of DRC's and Uganda's land-border neighbours, minus
the source countries) — 9 countries:**

- DRC land neighbours: Republic of the Congo, Central African Republic, South Sudan, Uganda, Rwanda, Burundi, Tanzania, Zambia, Angola
- Uganda land neighbours: South Sudan, Kenya, Tanzania, Rwanda, DR Congo
- Union − {DRC, Uganda} = **Republic of the Congo, Central African Republic, South Sudan, Rwanda, Burundi, Tanzania, Zambia, Angola, Kenya**

(Border adjacency is static geography, used only to *enumerate* the set. The
DRC–Tanzania border is lacustrine across Lake Tanganyika; it is retained as a
land-border neighbour by convention and Tanzania is in any case a land neighbour of
Uganda.)

**Exclusions.**
- **France** — one imported confirmed case, 24 June 2026, symptom declaration at
  Charles de Gaulle; no secondary transmission among 5 traced flight contacts, all
  released by 19 July 2026 (`spread_summary.json` → `France`). Not a border
  neighbour.
- **Germany** — one US humanitarian worker medically evacuated from Bunia to the
  high-level isolation unit at Frankfurt University Hospital, reported in the WHO
  report with data as of 12 July 2026 (`spread_summary.json` → `Germany`). Medevac,
  not a border neighbour.
- **Ethiopia** — named in WHO's Priority-2 preparedness list but is not a land
  neighbour of DRC or Uganda.

---

## 3. Evidence read (all in-repo unless marked WEB)

### 3.1 Numerical time series
- `data/processed/DRC_numerical_data_daily.csv` — cumulative confirmed cases/deaths
  to 2026-07-25. Derived weekly increments in confirmed cases (week endings):
  28 Jun **226** → 5 Jul **350** → 12 Jul **339** → 19 Jul **460** → 25 Jul **856**.
  INSP explicitly attributes much of the 22 July jump (+369 in one day) to
  *"the integration of the harmonised Ituri and North Kivu provincial databases"*
  rather than 24-hour notifications, so the genuine current level is ≈500–600
  confirmed cases/week and rising.
- `data/processed/uganda/numerical_data_uganda_cases.csv` — **zero new confirmed
  cases on every day from 2026-06-22 to 2026-07-21** (37 consecutive days at the
  anchor); `…_numerical_values.csv` snapshot 2026-07-21: 15 imported / 5 local,
  2,482 persons tested, 5,465 travellers screened, 2,105 inbound / 1,714 outbound
  travellers, 0 contacts under follow-up.

### 3.2 Qualitative summaries
- `data/spread-summaries/spread_summary.json` (59 location records, latest report
  2026-07-26) — country, province and health-zone spread records; sources INSP,
  WHO AFRO, Africa CDC.
- `data/context-summaries/context_summary.json` (160 records) — risk assessments,
  regional preparedness tiering, mobility/mining/border context.
- `data/npi-summaries/npi_summary.json` (126 records) — PoE screening, travel
  measures, DRC–Uganda cross-border plan.
- `data/pharma-summaries/pharma_summary.json` (46 records) — vaccine/therapeutics
  and deployment context.
- `data/web_research/flexible_summary.json` (37 records), `acceptance_summary.json`,
  `effectiveness_summary.json`, `other_findings_summary.json`.

### 3.3 Mobility data
`data/raw/bdbv2026_mobility_data/` (`README_bdbv2026_mobility_data.md`,
manifest `checked_at` 2026-07-27):
- `cross-border-movements/processed/cross_border__poe_passengers__static.csv`
  (Imperial College MRC GIDA, report dated 18 May 2026) — **mean weekly passengers
  entering Uganda** by DRC health zone: Kamango/Busunga **9,158**,
  Mutwanga/Mpondwe **7,326**, Mahagi/Goli **4,150**, Aru/Vurra **3,964**,
  Ariwara/Odramacaku **3,137**, Boga/Ntoroko **1,846**, Binza/Busanza **919**
  — **≈30,500 crossings/week over 7 PoEs**, of which **11,251/week** originate in
  the three Ituri zones that are now in active transmission (Mahagi, Aru, Ariwara).
  This is the only *directional cross-border* volume layer in the mirror and it
  covers the DRC→Uganda direction only.
- `flowminder_short_trips/processed/…outflow_20260524__static.csv` — Vodacom CDR
  cohort (Bunia/Mongbwalu/Rwampara, 3–23 Apr 2026) destination shares at D+31
  (24 May 2026): Lita 21.55 %, Nizi 16.33 %, Bambu 11.98 %, Nyankunde 6.80 %,
  **Tchomia 6.55 %**, … **Logo 1.17 %, Rimba 1.00 %, Mahagi 0.97 %, Watsa 0.67 %
  (Haut-Uélé), Aru 0.61 %, Makiso-Kisangani 0.35 %** — i.e. a small but non-zero
  measured outflow from the epicentre to the border and to the Haut-Uélé/Kisangani
  corridors, three weeks *before* those areas reported their first cases.
- `flowminder/processed/flowminder__outflow_202604__static.matrix.csv` (467×467,
  Mar→Apr 2026 relocations), `osrm/processed/*` (519×519 road time/distance),
  `IDP/processed/*` (44×44, coverage ends 2025-12-22).
  **Limitation used explicitly:** every one of these layers is *internal to DRC
  health zones*. There is no OD layer in the repository for DRC/Uganda → South
  Sudan, Rwanda, Burundi, CAR, RoC, Tanzania, Zambia, Angola or Kenya. Relative
  cross-border connectivity for those eight is therefore a **structural prior**,
  labelled as such below, anchored to what the reports *do* say.

### 3.4 External method / parameter sources (WEB — methods and parameters only)
| # | source | URL | date | used for |
|---|---|---|---|---|
| M1 | Chamla, Belizaire, Co, Jinadu, Mamadu, Atagbaza, Janabi (WHO), *Lancet Infect Dis* — recalibrated stochastic SEIRD + linked spillover model | `https://doi.org/10.1016/S1473-3099(26)00320-8` (press release `https://www.eurekalert.org/news-releases/1133585`) | 2026-06-25 | 12-week cross-border importation probabilities **Uganda 94.2 %, South Sudan 69.3 %, Rwanda 8.6 %, Burundi 2.0 %** — the baseline hazard structure. *These figures are read from the in-repo record* `data/web_research/flexible_summary.json` #5; the web was used only to confirm the method (SEIRD ensemble + spillover model using mobility volumes, infectious prevalence and residual undetected border-crossing). |
| M2 | CDC, *Emerg Infect Dis* 21(8), "Estimates of Outbreak Risk from New Introductions of Ebola with Immediate and Delayed Transmission Control" | `https://wwwnc.cdc.gov/eid/article/21/8/15-0170_article` | 2015 | Negative-binomial branching-process framing for `q` = P(≥1 secondary case \| introduction). R = 2.9 for travellers in the incubation/symptomatic period, R = 0.3 for locally acquired cases under control, dispersion k tested at 0.1 / 1 / 10. With overdispersion (k ≈ 0.1–1) and an effective R between the immediate- and delayed-control scenarios, P(≥1 offspring) = 1 − (1 + R/k)^(−k) spans ≈ **0.13–0.35**, rising when detection is late. |
| M3 | Gomes et al., *PLoS Curr Outbreaks*, "Assessing the International Spreading Risk Associated with the 2014 West African Ebola Outbreak" | `https://www.ncbi.nlm.nih.gov/pmc/articles/PMC4169359/` | 2014 | Methodological precedent for reporting *country-level importation probabilities over a fixed horizon* from a coupled transmission + mobility model, and for the effective-distance idea used qualitatively for Kenya (air hub) and RoC (river corridor). |
| M4 | Kinoshita, Suzuki, Yoneoka, medRxiv preprint (recorded in-repo, `flexible_summary.json` #16) | `https://doi.org/10.64898/2026.06.01.26354569` | 2026-06-09 | Airline-mediated importation: **Belgium, France, South Africa, Kenya, UAE** as higher-probability gateways through end-June 2026 → the only quantitative evidence that ranks **Kenya** above other non-adjacent neighbours. Preprint, low confidence. |
| M5 | Bongiovanni et al., *Int J Infect Dis* (in-repo `flexible_summary.json` #22) | `https://doi.org/10.1016/j.ijid.2026.108939` | 2026-06-28 | BDBV **mean incubation ≈ 6.3 days** (95 % CI 5.2–7.3, 2007–08 Uganda outbreak) → the detection-lag kernel `f()`. |
| M6 | US CDC MMWR (in-repo `flexible_summary.json` #4) | `https://www.cdc.gov/mmwr/volumes/75/wr/mm7522e1.htm` | 2026-06-11 | Median **R0 = 2.51 (IQI 2.27–2.82)** for this outbreak → upper bound on the effective R of an undetected imported chain. |

---

## 4. Model

Discrete-time competing-hazard (survival) model; full code in
`scripts/spillover_hazard_model_20260728.py`.

**Importation.** For neighbour *i* and forecast week *j* = 1…4:

```
h_i(j)        = h_i(1) · g^(j−1)                 weekly importation hazard
P_import_i(k) = 1 − Π_{j≤k} ( 1 − h_i(j) )       cumulative, non-decreasing by construction
```

`g = 1.10`. DRC confirmed incidence is still rising (§3.1: 226 → 350 → 339 → 460 →
≈500–600 genuine per week), which alone implies ≈1.2–1.25×/week, but response
capacity is scaling in parallel (WHO AFRO statement 17 July 2026, in-repo
`flexible_summary.json` #36: >800 treatment beds, laboratories 1 → 16, >21,000
community workers trained), so the hazard growth is damped to 10 %/week. *Assumption,
flagged.*

`h_i(1)` is solved by bisection from a target 4-week cumulative probability `P4_i`
set from the driver assessment in §5.

**Local transmission.** An importation in week *j* yields a *detected* onward
generation by week *k* with probability `q_i · f(k−j)`:

```
P_local_i(k) = 1 − Π_{j≤k} ( 1 − h_i(j) · q_i · f(k−j) )
```

- `q_i` ∈ [0.20, 0.42] = P(≥1 secondary case | introduction), anchored on **M2**
  (0.13–0.35 for an overdispersed offspring distribution under mixed control),
  shifted per country by documented health-system readiness, and cross-checked
  against realised precedent in this outbreak: Uganda's **15 detected imports
  produced 5 locally acquired cases** through a small number of chains (index case
  admitted to a private Kampala facility, four health-worker cases), while
  **France's single import produced none** among 5 traced contacts.
- `f(d)` = P(the onward generation is confirmed within *d* further weeks) =
  **0.05, 0.40, 0.75, 0.92** for d = 0,1,2,3. Built from BDBV mean incubation
  6.3 days (**M5**) plus a 3–7 day onset-to-confirmation lag. This is why
  `local_transmission` both lags and sits well below `imported_case`.

By construction `q·f ≤ 1`, so `P_local ≤ P_import` at every neighbour × horizon, and
both are non-decreasing in *k*.

**Aggregate.** `ANY_NEIGHBOUR = 1 − Π_i (1 − p_i)` under an **explicit
approximate-independence assumption**. This is an approximation: a regional surge
out of northern Ituri / Haut-Uélé, or one onward-travelling index case, would
correlate the neighbours' risks and make the true union *smaller* than the
independence product. The product is taken over the **unrounded** model values —
several neighbours sit below the 2-dp reporting floor and multiplying nine floored
0.01s would manufacture a spurious 0.09 aggregate — then clipped into
`[max_i p_i(rounded), Σ_i p_i(rounded)]` so the published aggregate is coherent with
the published rows.

**Reporting floor.** Values are published to 2 dp with a floor of **0.01**. For
Angola, Zambia, Tanzania and for most `local_transmission` cells the model value is
below 0.005; **0.01 there means "at or below one percent"**, not a precise estimate.
None of these events is judged impossible, hence no 0.00.

---

## 5. Per-neighbour driver assessment

Common drivers applying to every neighbour (evidence, not prior):

- **Scale and trajectory of the source epidemic.** 3,200 confirmed cases / 1,405
  deaths at anchor, ≈5.4× the 598 cases at which the WHO Lancet spillover model
  (M1) was calibrated (8 June 2026), and still growing.
- **Surveillance is not keeping up.** WHO AFRO, 17 July 2026: **>80 % of new cases
  are identified outside known contact lists** and ≈**two-thirds of deaths occur in
  the community** among people who never reached a health facility
  (`flexible_summary.json` #36). Reconstructed **Rt ≈ 1.28 on 7 July 2026** with a
  possible "detection ceiling" rather than a true plateau (`flexible_summary.json`
  #11, single-author preprint, low confidence).
- **Realised international export already exists**: Uganda (15 imports), France (1),
  Germany (1 medevac) — three countries reached in ~10 weeks.
- **Countervailing — the single strongest downward signal.** Uganda, by far the
  most exposed neighbour (≈30,500 weekly PoE crossings, §3.3), has recorded
  **zero importations for 37 consecutive days to the anchor** while the DRC
  epidemic tripled and reached the three Ituri border health zones. Uganda closed
  its border with DRC and suspended border-district markets (FEWS NET Uganda Key
  Message Update, May 2026, `flexible_summary.json` #33); PoE screening was
  reinforced (5,465 travellers screened, mobile laboratories at **Bwera and Arua**);
  a DRC–Uganda 90-day cross-border plan runs treatment/laboratory capacity at Aru
  and Kasenyi (`npi_summary.json` #92; Kasenyi laboratory inaugurated 24 July 2026).
  Uganda's zero-import record under the *highest* movement volume in the region is
  direct evidence that per-crossing importation-and-detection hazards are far lower
  than a naive extrapolation from the May–June period would give — and it is the
  main reason my South Sudan estimate sits **well below** the constant-hazard
  extrapolation of M1.
- **WHO regional risk framework** (`context_summary.json` #22, WHO AFRO reports to
  19 July 2026). Revised categorisation from 7 June 2026, unchanged since:
  **Priority 1A** DRC, Uganda; **Priority 1B South Sudan, Burundi, Rwanda**;
  **Priority 2 Angola, Central African Republic, Republic of the Congo, Ethiopia,
  Kenya, Tanzania, Zambia**; Priority 3 all others. (Earlier tiering, 24 May:
  Tier II South Sudan, Kenya, Tanzania; Tier III Rwanda, Burundi, CAR.) Average
  readiness score among Priority 1 and 2 countries **stuck at 58 %** from 31 May to
  19 July 2026; 100 % of Priority 1/2 contingency plans shared by 28 June.
  Regional deployments: South Sudan (from 14 June), Kenya (21 June, 12 July),
  **Burundi and CAR (19 July)**; repeat readiness assessments completed by
  **Angola, South Sudan and Tanzania** (19 July) showing significant improvement.
- **Travel measures.** 18 countries maintain advisories, entry restrictions,
  screening, quarantine or transport disruption as of 14–17 July 2026 (10
  non-African, 8 African); **Rwanda** and Uganda are named among those restricting
  travellers who have been in DRC/Uganda/South Sudan in the previous 21–30 days
  (`npi_summary.json` #65). WHO/Africa CDC continue to advise *against* border
  closures.

### Reference conversion of the WHO Lancet model (M1) to a 4-week scale
Constant-hazard conversion of the published 12-week probabilities,
`h = 1 − (1 − P12)^(1/12)`, then `P4 = 1 − (1 − h)^4`:

| country | P12 (M1) | weekly h | implied P4 | my P4 | ratio |
|---|---|---|---|---|---|
| South Sudan | 0.693 | 0.094 | **0.325** | 0.200 | 0.62 |
| Rwanda | 0.086 | 0.0075 | **0.030** | 0.048 | 1.60 |
| Burundi | 0.020 | 0.0017 | **0.0067** | 0.016 | 2.4 |
| (Uganda) | 0.942 | 0.211 | 0.575 | — (source country) | — |

M1's 12-week window opens 25 June 2026; 4.7 weeks have now elapsed with **no
importation into any of the four modelled countries**, a mild Bayesian downweight
on the hazard on top of the Uganda evidence above.

---

### South Sudan — **P4 = 0.20**, q = 0.42 → +1 0.05, +2 0.10, +3 0.15, +4 0.20 (imported); 0.01/0.01/0.02/0.04 (local)

*Highest-risk neighbour by a wide margin.*

- **Proximity of active transmission / days since last case.** The outbreak has
  expanded **northward into Aru territory**, the corner of Ituri that abuts both
  Uganda and South Sudan: **Ariwara** first case 11 July, 7 confirmed / 1 death,
  last case 20 July (active); **Aru** resumed after >6 weeks silent with a new case
  on 17 July, 4 confirmed / 1 death (active); **Rimba** 8 confirmed / 4 deaths, last
  case 23 July; **Adja** first case 19 July, 11 confirmed, last case 25 July;
  **Logo** 9 confirmed / 3 deaths, last case 23 July. Aru health zone is described
  in-repo as "on the border with Uganda and South Sudan (points of entry Ofoo,
  Odhumoni, Ombayi, Sans Plainte, Vis-à-vis and Kengezi-Base)".
- **Second front: Haut-Uélé.** The province was integrated into official reporting
  on 10 July and by 25 July had **38 confirmed cases and 20 deaths (CFR 52.6 %)
  across 5 of 13 health zones** — Wamba, Boma Mangbetu, Pawa, **Isiro** (12 cases /
  7 deaths, CFR 58.3 %, last case 25 July) and Rungu (first case 23 July).
  **Ebola diagnostic testing was only installed in the province on 21 July 2026**,
  and contact follow-up first became available on 24 July at 72.1 %, falling to
  64.8 % on 25 July — so the true Haut-Uélé burden at the anchor is very likely
  understated, and Haut-Uélé is the province through which the main DRC–South Sudan
  crossings run. INSP's standing challenge entry, repeated in every report from
  21–26 July, is *"geographic extension (Haut-Uele, Tshopo) and high mobility"*,
  impact *"risk of urban, riverine and cross-border diffusion"*, required action
  *"activating the **23 priority points of entry** and control of Haut-Uele and
  strengthening cross-border coordination"*.
- **Explicit official warnings.** INSP repeats in **every** report from 13 to 26
  July 2026 that *"population movements, insecurity, artisanal mining activities and
  cross-border exchanges with Uganda **and South Sudan** continue to favour
  transmission"*. WHO (data as of 12 July 2026): the first Ariwara case *"represents
  a further northward expansion of the outbreak towards the borders with South Sudan
  and Uganda, increasing the potential for cross-border spread through frequent
  population movement and trade"*.
- **Preparedness / detection.** South Sudan is WHO **Priority 1B**; it was the
  **first** country to receive regional deployments (from 14 June); a readiness
  tabletop exercise was run on 13 June 2026; two treatment units were assessed and a
  five-day integrated master training-of-trainers for >80 frontline health workers
  ran in Juba (5 July); it completed a **repeat readiness assessment showing
  significant improvement** (19 July). Better readiness *raises* P(detect | import)
  while modestly lowering P(import) — net roughly neutral to slightly positive for
  the event as defined.
- **Downward.** No in-repo movement volume for the DRC–South Sudan border; the
  measured PoE volumes from Aru territory all point **into Uganda** (Vurra 3,964 /wk,
  Odramacaku 3,137 /wk), and the DRC–South Sudan crossings (Aba, Faradje) are a
  *structural prior* of substantially lower formal volume. Zero importations in the
  ~10 weeks of the outbreak so far, including the ~2 weeks since transmission
  reached the northern zones. Historical precedent: the 2018–20 North Kivu/Ituri EVD
  outbreak (>3,400 cases, ~2 years) exported only to Uganda — *structural prior,
  from background knowledge, not from an in-repo source.*
- **Net.** 0.20 by +4 — **0.62× the constant-hazard extrapolation of the WHO Lancet
  model (0.325)**, discounted principally by Uganda's realised zero-import record
  under far higher movement volume, and by the fact that the South Sudan–facing
  crossings are the low-volume ones. `q = 0.42` (top of the M2 range) because an
  importation into South Sudan would most likely be detected late, in a weak,
  conflict-affected health system.

### Rwanda — **P4 = 0.05**, q = 0.20 → +1 0.01, +2 0.02, +3 0.03, +4 0.05 (imported); 0.01 × 4 (local)

- **Proximity has receded.** **Goma** health zone's episode is recorded as **ended**
  — a single confirmed case with onset date of last case 25 May 2026, >42 days
  elapsed by the WHO report of 19 July (55 days). **South Kivu** (Miti-Murhesa, the
  province's only affected zone, 3 cases / 1 death) is **ended**: it passed 42 days
  on 7 July and stood at **60 days without a case on 25 July**. The DRC health zones
  physically adjacent to Rwanda are therefore *not* in active transmission at the
  anchor.
- **But the North Kivu corridor is active** — Beni, Butembo, Katwa, Oicha,
  Musienene, Kyondo remain active (11 of 34 North Kivu zones affected), on the road
  axis that runs south to Goma and the Grande Barrière crossing to Gisenyi.
- **Movement and controls.** Rwanda is named among the countries maintaining entry
  restrictions for travellers who have been in DRC/Uganda/South Sudan in the
  previous 21–30 days (`npi_summary.json` #65), and FEWS NET records that
  *"border closures by Rwanda and Uganda disrupted cross-border traders' income"*
  (`flexible_summary.json` #32). Conflict is a two-sided factor: Euronews/AP,
  24 July 2026 — *"active conflict involving Rwanda-backed M23 rebels … with
  rebel control of Goma since a year earlier"* (`effectiveness_summary.json` #5)
  degrades surveillance on the DRC side while sustaining movement across the border.
- **Preparedness.** WHO **Priority 1B** (Tier III "Moderate" in the earlier scheme).
- **Net.** 0.05 by +4, **1.6× the M1-implied 0.030**: uplift for a 5× larger source
  epidemic and an active Beni–Butembo–Goma corridor, tempered by the ended Goma and
  South Kivu episodes and by Rwanda's entry restrictions. `q = 0.20` (low end of M2)
  — a detected import in Rwanda would be found early and isolated.

### Kenya — **P4 = 0.036**, q = 0.25 → +1 0.01, +2 0.02, +3 0.03, +4 0.04 (imported); 0.01 × 4 (local)

- **No adjacency to active transmission.** Kenya borders Uganda only, and Uganda has
  been case-free for 37 days at the anchor and is in its 42-day countdown. Kenya is
  ~1,500 km from the nearest active DRC health zone.
- **But the best long-range connectivity of any neighbour.** SSHAP context briefing
  (in-repo `flexible_summary.json` #9): *"the Goli–Mahagi–Bunia road links Ituri to
  Uganda **and Kenya** with prevalent informal cross-border trade"* — and Goli is
  precisely the PoE serving Mahagi (4,150 crossings/week), now an active zone.
  The Northern Corridor trucking route is a demonstrated pathway: Uganda's most
  recent case (21 June) was *"a truck driver operating along the DRC–Uganda
  international route"*. Nairobi is a top-ranked airline importation gateway (M4).
- **Preparedness / detection is strong.** WHO Tier II "High Priority" originally,
  Priority 2 in the revised scheme; regional deployments ongoing 21 June; on
  **12 July 2026 WHO assessed designated isolation units and finalised SOPs and
  operational guidelines "to strengthen readiness for a potential importation
  event"**. High detection capacity raises P(detect | import).
- **Net.** 0.04 by +4 — below Rwanda (no adjacency) but above the remaining
  neighbours (unique long-range road + air connectivity plus high detection).
  `q = 0.25`.

### Central African Republic — **P4 = 0.022**, q = 0.40 → +1 0.01, +2 0.01, +3 0.02, +4 0.02 (imported); 0.01 × 4 (local)

- **Newly relevant because of the Haut-Uélé expansion.** CAR borders DRC's
  Nord-Ubangi, Sud-Ubangi and Bas-Uele. Bas-Uele lies directly west of Haut-Uélé,
  where five health zones (Wamba, Pawa, Boma Mangbetu, Isiro, Rungu) became affected
  between 25 June and 23 July and where INSP describes *"the recent appearance of
  new foci … a progressive extension of the affected zones"* requiring
  *"preparedness activities in the neighbouring provinces"*. Isiro is Haut-Uélé's
  capital and the Isiro–Buta road runs toward Bas-Uele and CAR.
- **But no affected zone is yet adjacent to CAR**, and the distance from Isiro to
  the CAR border is several hundred kilometres of poor road.
- **Preparedness.** WHO Priority 2 (Tier III originally); **regional deployments to
  support preparedness are ongoing in CAR as of 19 July 2026** — this raises
  P(detect | import) but CAR has the weakest health system of the nine.
- **Net.** 0.02 by +4; `q = 0.40` (near the top of M2) reflecting weak detection and
  IPC — if BDBV reaches CAR it is unlikely to be caught at the first generation.
  *Direction of the Haut-Uélé→Bas-Uele→CAR corridor is a structural prior; the
  Haut-Uélé expansion itself is evidence.*

### Republic of the Congo — **P4 = 0.020**, q = 0.30 → +1 0.01, +2 0.01, +3 0.01, +4 0.02 (imported); 0.01 × 4 (local)

- **Riverine pathway, explicitly flagged.** **Tshopo** province is affected —
  5 confirmed cases and 4 deaths in three Kisangani health zones (Makiso-Kisangani,
  Lubunga, Mangobo), last case 11 July, including a body transported clandestinely
  by motorbike from the Nia-Nia PK 51 mining site to Kisangani. WHO (data as of
  12 July 2026): detection in Kisangani *"raises concern because of its large urban
  population and its role as a **major transport hub** connecting north-eastern DRC
  with other parts of the country"*. INSP's standing challenge names the *"risk of
  urban, **riverine** and cross-border diffusion"*. The Congo River from Kisangani
  runs to Mbandaka and Kinshasa, and the Kinshasa–Brazzaville crossing is the
  densest DRC–RoC interface.
- **Two steps removed.** Kinshasa has reported no case (its designated Ebola site,
  Hôpital du Cinquantenaire, was assessed and briefed for preparedness on 8–10 June).
  The chain Kisangani → Mbandaka/Kinshasa → Brazzaville needs a first step that has
  not happened.
- **Preparedness.** WHO Priority 2.
- **Net.** 0.02 by +4; `q = 0.30`. *The barge/river corridor's carrying capacity is a
  structural prior; the Kisangani hub concern is WHO evidence.*

### Tanzania — **P4 = 0.018**, q = 0.25 → +1 0.01, +2 0.01, +3 0.01, +4 0.02 (imported); 0.01 × 4 (local)

- Borders DRC across Lake Tanganyika (Kalemie–Kigoma) and Uganda by land at
  Mutukula. **No affected province is adjacent** — Tanganyika province is unaffected
  and Uganda is silent.
- WHO **Tier II "High Priority"** in the 24 May tiering, **Priority 2** in the
  revised scheme; **completed a repeat readiness assessment demonstrating
  significant improvement (19 July 2026)** → good detection.
- **Net.** 0.02 by +4; `q = 0.25`. *Lake-ferry and Mutukula volumes are a structural
  prior — no in-repo data.*

### Burundi — **P4 = 0.016**, q = 0.30 → +1 0.01, +2 0.01, +3 0.01, +4 0.02 (imported); 0.01 × 4 (local)

- **Adjacency has gone quiet.** Burundi's only DRC frontage is South Kivu (Uvira–
  Bujumbura), and South Kivu reached **60 consecutive days without a confirmed case
  on 25 July 2026**, with contact follow-up closed and the province recorded as
  ended on the 42-day threshold.
- WHO **Priority 1B** (a higher tier than CAR/RoC/Tanzania), and **regional
  deployments to support preparedness are ongoing in Burundi as of 19 July 2026** —
  which raises detection probability.
- One of the four unresolved March–April 2026 VHF-compatible signals with negative
  initial testing and undetermined aetiology was **in Burundi** (Bhadelia, Gikandi
  and Lassmann, *Int J Infect Dis*, 8 June 2026, `flexible_summary.json` #25) — a
  reason not to place Burundi at the floor, though the signal is unresolved and
  pre-dates outbreak confirmation.
- The WHO Lancet model (M1) puts Burundi **lowest of the four modelled countries**
  (2.0 % / 12 weeks → 0.7 % / 4 weeks).
- **Net.** 0.02 by +4 — above M1's 0.007 because the source epidemic is 5× larger,
  but below Rwanda, consistent with M1's ordering. `q = 0.30`.

### Zambia — **P4 = 0.012**, q = 0.25 → 0.01/0.01/0.01/0.01 (imported); 0.01 × 4 (local)

- Borders DRC at Haut-Katanga/Lualaba (Kasumbalesa), **>1,500 km from the nearest
  active health zone**; no affected province is adjacent, and no in-repo report
  names Zambia as a corridor.
- WHO **Priority 2**; no regional deployment reported.
- Heavy copper-belt trucking is a real but long and largely one-directional
  corridor — *structural prior*.
- **Net.** ≤0.01 at every horizon; `q = 0.25`.

### Angola — **P4 = 0.010**, q = 0.25 → 0.01/0.01/0.01/0.01 (imported); 0.01 × 4 (local)

- Borders DRC at Kongo Central / Kwango / Lunda Norte, ~2,000 km from active
  transmission; the nearest DRC risk node would be Kinshasa, which has no case.
- WHO **Priority 2**, and **completed a repeat readiness assessment demonstrating
  significant improvement (19 July 2026)**.
- **Lowest-risk neighbour.** ≤0.01 at every horizon; `q = 0.25`.

---

## 6. Results

`imported_case` (cumulative):

| neighbour | +1 (08-02) | +2 (08-09) | +3 (08-16) | +4 (08-23) |
|---|---|---|---|---|
| South Sudan | 0.05 | 0.10 | 0.15 | **0.20** |
| Rwanda | 0.01 | 0.02 | 0.03 | **0.05** |
| Kenya | 0.01 | 0.02 | 0.03 | **0.04** |
| Central African Republic | 0.01 | 0.01 | 0.02 | 0.02 |
| Republic of the Congo | 0.01 | 0.01 | 0.01 | 0.02 |
| Tanzania | 0.01 | 0.01 | 0.01 | 0.02 |
| Burundi | 0.01 | 0.01 | 0.01 | 0.02 |
| Zambia | 0.01 | 0.01 | 0.01 | 0.01 |
| Angola | 0.01 | 0.01 | 0.01 | 0.01 |
| **ANY_NEIGHBOUR** | 0.08 | 0.17 | 0.25 | **0.33** |

`local_transmission` (cumulative): South Sudan 0.01 / 0.01 / 0.02 / **0.04**; every
other neighbour 0.01 at all four horizons (model values below the 0.005 reporting
floor); **ANY_NEIGHBOUR 0.01 / 0.01 / 0.04 / 0.07**.

Bounds check per event × horizon (`max_i p_i ≤ ANY ≤ Σ_i p_i`):
imported 0.05≤0.08≤0.13, 0.10≤0.17≤0.20, 0.15≤0.25≤0.28, 0.20≤0.33≤0.39;
local 0.01≤0.01≤0.09, 0.01≤0.01≤0.09, 0.02≤0.04≤0.10, 0.04≤0.07≤0.12. ✔

---

## 7. Leading indicators to watch

1. **First confirmed case in a Haut-Uélé border health zone** (Faradje, Aba, Dungu
   or Watsa direction) — this is the single biggest upward trigger for South Sudan.
   Watch INSP's affected-health-zone list, currently 48 of 140.
2. **Activation status of Haut-Uélé's 23 priority points of entry** (INSP's own
   stated required action, repeated 21–26 July) and of the Aru-territory PoEs
   (Ofoo, Odhumoni, Ombayi, Sans Plainte, Vis-à-vis, Kengezi-Base).
3. **Case counts in Ariwara / Aru / Rimba / Adja / Mahagi.** Ariwara was revised
   *down* (10 → 7) on 22 July by database harmonisation; a resumption of growth
   there is the proximate driver of both South Sudan and Uganda-corridor risk.
4. **Whether Uganda completes its 42-day countdown on ~2026-08-02** (from 16 July).
   If Uganda records a new importation instead, every neighbour hazard should be
   revised up sharply and Uganda's own status re-anchored.
5. **Haut-Uélé test volumes and contact-follow-up rate** now that laboratory
   diagnosis started there on 21 July (follow-up 72.1 % → 64.8 % on 24–25 July).
   A jump in Isiro confirmations would indicate the province's burden was
   understated at the anchor.
6. **Goma / North Kivu southern axis.** A new confirmed case in Goma (episode ended,
   55 days on 19 July) or anywhere in Rutshuru/Nyiragongo would roughly double the
   Rwanda estimate.
7. **South Kivu re-emergence** (60 days silent) — the trigger for Burundi.
8. **Any confirmed case in Kinshasa or Mbandaka** — the trigger for Republic of the
   Congo; and any case in Bas-Uele — the trigger for CAR.
9. **WHO priority-tier changes and readiness-score movement** (frozen at 58 % since
   31 May); a tier upgrade for any Priority 2 country would signal new information.
10. **Changes to the 18-country travel-measure set** and to Uganda's / Rwanda's
    border-closure posture — reopening would raise importation hazards materially.

---

## 8. Key uncertainties

- **No cross-border OD data for eight of the nine neighbours.** The only directional
  cross-border volume layer in the repository is DRC→Uganda PoE passengers (7 PoEs,
  Imperial College MRC GIDA, 18 May 2026), and even there the observation window
  behind the means is undocumented (1–4 sitreps per PoE). Relative connectivity for
  South Sudan, Rwanda, Burundi, CAR, RoC, Tanzania, Zambia, Angola and Kenya is a
  **structural prior**. This is the dominant uncertainty in the *ranking* below
  South Sudan.
- **All Flowminder / IOM / OSRM layers are internal to DRC health zones**, and the
  IOM DTM series ends 2025-12-22 — before the outbreak. The short-trip cohort
  snapshots (latest D+31 = 24 May 2026) are cohort-level, not origin-specific
  (the README warns all origin rows are duplicates), and the canonicalisation
  dropped **Kilo (Ituri)**, the 4th-ranked destination at 7.35 %. They were used
  only as directional corroboration, not as model weights.
- **Detection is the binding constraint on the event definition.** Both events
  require *laboratory-confirmed* detection. Haut-Uélé had no Ebola testing until
  21 July 2026; >80 % of DRC's new cases fall outside known contact lists. A
  neighbour could plausibly have an undetected importation now. The probabilities
  are for *observed* events and are therefore lower than the probabilities of the
  underlying epidemiological events.
- **Uganda's status is pivotal and unstable.** It is treated as a source country
  because its episode is silent, not closed. If it clears 42 days on ~2 August the
  regional picture improves and Kenya/Tanzania fall further; if it re-imports, the
  whole surface shifts up.
- **The 22 July database harmonisation** (+369 confirmed in one day, plus zone-level
  revisions: Ariwara 10→7, Rimba 5→7 with 4 deaths, Mahagi credited a death) means
  the anchor's recent incidence is partly a reporting artefact. I damped hazard
  growth to 1.10/week rather than the observed ~1.25/week for this reason —
  **an assumption, flagged**.
- **`q` and `f()` are weakly identified.** `q` rests on one 2015 branching-process
  paper (M2) plus a single realised precedent (Uganda 15 imports → 5 local cases;
  France 1 import → 0). The per-country `q` differentiation is a **structural
  prior** informed by WHO readiness reporting, not by a fitted model. Because
  `local_transmission` is the product of two uncertain quantities, its values carry
  wider relative uncertainty than `imported_case`.
- **The independence assumption for `ANY_NEIGHBOUR`** is stated, not tested. A
  single onward-travelling index case, or a surge out of northern Ituri, would
  correlate neighbours' hazards and make the true union smaller than the
  independence product; the clip to `Σ_i p_i` bounds the error.
- **M1 is the only country-resolved external spillover model available**, it covers
  only 4 of the 10 relevant countries, and it was calibrated at 598 cases — 5.4×
  below the anchor. I did not simply rescale it: I discounted South Sudan below its
  extrapolation on the strength of Uganda's realised zero-import record, and lifted
  Rwanda/Burundi above theirs on the strength of the larger source epidemic. Both
  adjustments are judgement calls and are the largest single source of disagreement
  a reviewer could have with this forecast.
- **The 0.01 reporting floor** compresses six neighbours into a single displayed
  value; the underlying model separates them (P4 0.022 CAR → 0.010 Angola) and the
  ordering is preserved in the parameter table in the script.
