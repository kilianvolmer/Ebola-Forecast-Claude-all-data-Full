# BDBV2026 mobility data — forecasting-oriented data description

Local mirror of `https://github.com/INRB-UMIE/BDBV2026-Data/tree/main` (folders
`data/osrm`, `data/cross-border-movements`, `data/IDP`, `data/flowminder`,
`data/flowminder_short_trips`).

* Mirror root: `/home/user/Ebola-Data-Claude/data/raw/bdbv2026_mobility_data/`
* Manifest: `/home/user/Ebola-Data-Claude/data/raw/bdbv2026_mobility_data/manifest.json`
* Manifest `checked_at`: **2026-07-27T00:18:32Z**; every one of the 68 files has
  `downloaded_this_run: true`.
* Snapshot hash (downloader-computed, not an upstream git commit SHA):
  `62c051187b7f51f291aa821ace9cc9a5ed87759094294f28b5bb44d9443c9e84`,
  68 files, 80,910,064 bytes.
* Upstream commit/tag: **unknown** (not recorded in the manifest; only per-file
  git blob SHAs and raw.githubusercontent URLs on `main` are stored).

All row/column counts below were read from the mirrored files (header rows and
trailing blank lines excluded). Anything not present in the files is reported as
unknown rather than inferred.

---

## Dataset inventory

| Dataset folder | Data kind | Main files inspected | Variables / matrix values | Spatial resolution & join key | Period covered | Retrieved-on / snapshot |
|---|---|---|---|---|---|---|
| `data/osrm` | Road travel-time and road-distance OD matrices (modelled, OSRM car profile on OpenStreetMap) | `processed/osrm__travel_time__static.matrix.csv`, `processed/osrm__road_distance__static.matrix.csv`, `process.R`, `README.md`, `metadata.yaml`, `LICENSE` | Cell = driving duration in **minutes** / road distance in **kilometres**; first column `nom` | 519 × 519 DRC health zones, national; keys are shapefile `Nom` values, duplicates disambiguated as `Nom (Province)` | Static snapshot; `metadata.yaml` `period: "2026-03"` | `retrieved_on: 2026-03-17` |
| `data/cross-border-movements` | Point-of-entry passenger volume estimates (Uganda–DRC), aggregated to nearest DRC health zone | `processed/cross_border__poe_passengers__static.csv`, `raw/cross-border.csv`, `poe_coordinates.csv`, `README.md`, `metadata.yaml` | `nom`, `n_poes`, `mean_daily_passengers`, `mean_weekly_passengers`, `poe_names`; raw adds province and sitrep count | 7 health zones (sparse vector, not a matrix); key `nom`; PoE points are Uganda-side lat/lon | Static means over an unstated set of sitreps; source report dated 18 May 2026 | `retrieved_on: 2026-05-18` |
| `data/IDP` | Reported internal displacement/relocation OD matrices (IOM DTM Mobility Tracking) | `processed/idp__individuals__static.matrix.csv`, `…__weekly.matrix.csv`, `…__monthly.matrix.csv`, `raw/matrix_individuals_*.csv`, `README.md`, `metadata.yaml` | Cell = **count of relocated individuals**; time-series files add ISO `date` plus `nom` origin key | 44 × 44 health zones (Ituri, Nord-Kivu and adjacent); key `nom` (raw labels `CD####ZS## \| NAME`) | Weekly `2016-02-15` → `2025-12-22` (286 distinct weeks); monthly `2016-02-01` → `2025-12-01` (91 distinct months); static = all-time cumulative | `retrieved_on: 2026-01-31` (DTM Round 14 – Ituri, Jan 2026 public v3) |
| `data/flowminder` | Mobile-phone (Vodacom CDR) estimated population relocation OD matrices — two generations (April 2026 HDX national; March 2026 provincial PDF extracts) | `processed/flowminder__{outflow,inflow}_202604__static.matrix.csv`, `processed/flowminder__{outflow,inflow}__static.matrix.csv`, `raw/drc-estimated-relocations-2020_03-2026_04-v2.0-external.csv` + variable list, `raw/mobilite_od_matrix_*`, `process.py`, `README.md`, `metadata.yaml` | April: cell = `est_flows_2026_04` (estimated relocations, persons). March: cell = person counts summed from the PDF `EVENTS` field. Raw HDX long table carries 71 monthly point estimates + 71 `_LB` + 71 `_UB` | April matrices: 467 × 467 zones, national, key `nom`. March matrices: 437 rows (raw counterparts 439 × 439 and 101 × 101), key `nom` | April matrices: relocations **2026-03 → 2026-04**. March matrices: March 2026 provincial reports (Ituri, Nord-Kivu, Haut-Uele, western Tshopo). Raw HDX file spans **2020-03 → 2026-04** monthly | `retrieved_on: 2026-07-14`; `period: "2026-03/2026-04"` |
| `data/flowminder_short_trips` | Mobile-phone short-trip / cohort outflow snapshots: Annex A destination proportions and HDX cohort average subscriber presence days | 18 files under `processed/` (9 matrices + 9 long vectors), `raw/short_trips_destination_rankings.csv`, `raw/drc-bvd_{ituri,nk}-cohort_subscriber-days-2026_06_08-v1.0-external.csv`, `raw/metadata-…csv`, `zone_resolution_log.csv`, `README.md`, `metadata.yaml` | Annex cells = **percent of cohort subscribers** observed in each destination zone; cohort cells = **average presence days per cohort member**; long vectors have `nom` + one metric column | Origin rows = 3 or 4 cohort zones; destination columns = 130 (annex) or 428/429 (cohort) national zones; key `nom` | Annex snapshots D+7 … D+31: **2026-04-30, 05-07, 05-14, 05-21, 05-24** (cohort defined 3–23 Apr 2026). Cohort windows: prior **2026-04-12 → 05-03**, follow-up **2026-05-18 → 06-08** | `retrieved_on: 2026-06-08`; HDX resources created/updated 2026-07-01 |

---

## Variables and coverage

### 1. `data/osrm` — road travel time and road distance

* **Files and shape.** `osrm__travel_time__static.matrix.csv` and
  `osrm__road_distance__static.matrix.csv` each have 519 data rows (521 physical
  lines). Header: `"nom"` followed by 519 quoted destination names, matching the
  row order. README states 519 × 519 (~2.7 M ordered pairs per matrix).
* **Units.** Travel time in **minutes** (`osrmTable()` duration); distance in
  **kilometres** (`process.R` divides OSRM metres by 1000).
* **Join keys.** Shapefile field `Nom`. The current processed header already
  disambiguates duplicate names (`Bili (Bas-Uele)`, `Bili (Nord-Ubangi)`,
  `Lubunga (Tshopo)`, `Lubunga (Kasaï-Central)`), so name-based joins are usable
  in this snapshot even though the README warns against them. The referenced
  shapefile `data/shapefiles/DRC_Health_zones.shp` (and its `ZSCode` key) is
  **not** part of the mirrored folders.
* **Missing values.** Failed OSRM batches are left as `NA`; `process.R` uses R
  `write.csv`, so missing cells are the literal token `NA`. README reports Idjwi
  (Lake Kivu island) with **518 missing** values in the time matrix and mostly
  one missing value elsewhere. Diagonal is 0. Matrices are **directed** and not
  guaranteed symmetric. Reported value ranges (README, not re-verified here):
  0–4,342 minutes and 0–4,118 km.
* **Period.** Static; single routing run. `metadata.yaml`: `period: "2026-03"`,
  `retrieved_on: 2026-03-17`.
* **Provenance/license.** OSM data © OpenStreetMap contributors, ODbL 1.0; OSRM
  engine BSD-2-Clause (`data/osrm/LICENSE`, Project OSRM contributors).
* **Forecasting use.** Ready-made distance/effective-distance kernels for gravity
  or radiation coupling, spatial-adjacency weights in a metapopulation model, and
  accessibility covariates (e.g. minutes to Bunia/Beni). Because it is static, it
  contributes structure, not temporal signal.

### 2. `data/cross-border-movements` — Uganda point-of-entry passengers

* **Processed vector** (`processed/cross_border__poe_passengers__static.csv`):
  7 rows, columns `nom`, `n_poes`, `mean_daily_passengers`,
  `mean_weekly_passengers`, `poe_names`. Full content:
  Ariwara/Odramacaku 448 daily · 3,137 weekly; Aru/Vurra 566 · 3,964;
  Binza/Busanza 131 · 919; Boga/Ntoroko Main 264 · 1,846;
  Kamango/Busunga 1,308 · 9,158; Mahagi/Goli 593 · 4,150;
  Mutwanga/Mpondwe 1,047 · 7,326. `n_poes` = 1 for every zone.
* **Raw** (`raw/cross-border.csv`): 7 rows; columns `Province`,
  `Point of Entry (PoE)`, `Number of sitreps with an observation` (values 1–4),
  `mean reported weekly passengers entering uganda through this PoE`,
  `Mean daily passengers`. Provinces: Ituri (4 PoEs), Nord Kivu (3).
* **Coordinates** (`poe_coordinates.csv`): 7 rows; `poe_name`, `latitude`,
  `longitude`, `side_of_border` (all `Uganda`), `source_url` (Nominatim query),
  `notes`. Explicitly hand-curated and flagged as approximate.
* **Units.** Passenger counts (means as reported, rounded to integers).
* **Missing-value convention.** None needed inside the file, but zones with no
  PoE are **omitted entirely** (512 of 519 zones absent) — treat absence as
  "no data", not as zero.
* **Period.** Static. The individual sitrep dates and the observation window
  behind the means are **unknown**; only the report date (18 May 2026) and
  `retrieved_on: 2026-05-18` are recorded.
* **Provenance/license.** Imperial College London MRC GIDA report on the 2026 DRC
  Ebola outbreak (18 May 2026) citing sitreps; reuse with attribution;
  contact `mrc-gida@imperial.ac.uk`.
* **Forecasting use.** A static per-zone importation/exportation weight for the
  seven border zones (e.g. scaling a cross-border seeding term or an
  observation-effort covariate). Direction is **into Uganda**, so it is a proxy
  for outward exportation pressure, not for arrivals into DRC zones.

### 3. `data/IDP` — IOM DTM relocation matrices

* **Static** (`idp__individuals__static.matrix.csv`): 44 data rows × 44
  destination columns; first column `nom`. Cumulative all-time relocated
  individuals. Zone universe (row order): Bunia, Boga, Gety, Komanda, Nyankunde,
  Rwampara, Lolwa, Mambasa, Mandima, Nia Nia, Bambu, Damas, Drodro, Fataki, Jiba,
  Kilo, Linga, Lita, Mangala, Mongbwalu, Nizi, Rethy, Tchomia, Angumu, Aungba,
  Kambala, Logo, Mahagi, Nyarambe, Rimba, Adi, Adja, Ariwara, Aru, Biringi,
  Laybo, Goma, Kayna, Manguredjipa, Masereka, Oicha, Beni, Butembo, Rutshuru.
* **Weekly** (`idp__individuals__weekly.matrix.csv`): 12,584 data rows =
  **286 distinct `date` values × 44 origins**; columns `date`, `nom`, then the 44
  destination columns. First date `2016-02-15`, last `2025-12-22` (Mondays,
  `week_start` renamed to `date`). 286 weeks is far fewer than the ~514 calendar
  weeks in that span, so the weekly series is **irregular / not gap-filled**.
* **Monthly** (`idp__individuals__monthly.matrix.csv`): 4,004 data rows =
  **91 distinct months × 44 origins**; first `2016-02-01`, last `2025-12-01`
  (91 of the 119 calendar months in the span).
* **Units and missing values.** Non-negative integer counts of individuals.
  Observed cells are written as `0`, not blank; README states empty cells are to
  be read as 0. Many rows in the sampled tails are all-zero. The number of
  non-zero periods was not computed.
* **Join keys.** `nom`; raw headers use `CD####ZS## | UPPER NAME` (45 raw labels,
  including two BUNIA codes `CD5401ZS01` and `CD5402ZS02` that are **summed**
  into one Bunia row/column → 44 canonical zones). README recommends `ZSCode`
  for authoritative joins, but the shapefile is not mirrored here.
* **Period caveat for forecasting.** Coverage **ends 2025-12-22** — before the
  2026 BDBV outbreak. There is no 2026 IDP flow in this mirror.
* **Provenance/license.** IOM DTM (2026), Mobility Tracking Round 14 – Ituri
  (`IOM_DRC_MT_BLA_Ituri_R14_Jan2026`, public v3); `retrieved_on: 2026-01-31`;
  IOM DTM public release, reuse with attribution; contact `DTMDRC@iom.int`.
* **Forecasting use.** A ~10-year weekly/monthly displacement history over the
  outbreak-relevant 44 zones: usable to estimate a directed coupling matrix or
  displacement-driven risk prior, or as a lagged covariate if extrapolated. Not
  usable as a concurrent 2026 driver.

### 4. `data/flowminder` — CDR relocation matrices (two generations)

**(a) April 2026 national matrices (HDX long table → `process.py`).**

* `processed/flowminder__outflow_202604__static.matrix.csv` and
  `processed/flowminder__inflow_202604__static.matrix.csv`: **467 data rows**
  each; square 467 × 467 by construction (`_write_matrix` writes the same sorted
  zone list as rows and columns); first column `nom`.
* Cell value = `est_flows_2026_04`, documented upstream as
  *"Estimated relocations 2026_03 to 2026_04"* (persons). Row = origin, column =
  destination in the outflow file; the inflow file is the **exact transpose**
  (built in `process.py`).
* **Missing-value convention:** OD pairs absent from the raw table are written as
  `0.0`; cells Flowminder marks `redacted (count <15)` are written as **empty**.
  Empty and `0.0` therefore mean different things and must not be conflated.
  Confidence bounds `_LB` / `_UB` are dropped.
* Zone universe is 467 of the 519 shapefile zones; which 52 are absent was not
  enumerated. No `zone_resolution_log.csv` exists in this folder, which per
  `process.py` means every raw label resolved to a canonical `Nom`.
* **Raw** `raw/drc-estimated-relocations-2020_03-2026_04-v2.0-external.csv`:
  **64,612 OD-pair rows**, 221 columns (66.9 MB). Key columns
  `from_hz_id` (DHIS2), `from_hz_id_cd` (CD code), `from_hz_name`,
  `from_province_name` and the four `to_*` equivalents; then **71 monthly point
  estimates** `est_flows_YYYY_MM` (2020-04 … 2026-04, with **2021-06 and 2021-07
  absent**), followed by 71 `_LB` and 71 `_UB` columns. Each column is labelled
  "Estimated relocations {previous month} to {this month}". Raw names carry a
  `{prov_code} … Zone de Santé` wrapper; redacted cells hold the literal string
  `redacted (count <15)`. Column dictionary:
  `raw/drc-estimated-relocations-2020_03-2026_04-v2.0-variable-list.csv`
  (221 variable rows).

**(b) March 2026 provincial PDF extracts.**

* `processed/flowminder__outflow__static.matrix.csv` and
  `processed/flowminder__inflow__static.matrix.csv`: **437 data rows** each,
  values as floats (e.g. row `Aba` → `Adi` = 371.0). These files are
  **byte-identical to each other** (identical git blob SHA
  `78d33784d2272746b81a6df63ed6c55e55182fff` in the manifest), so the "inflow"
  file is *not* the transpose of the "outflow" file — see follow-up list.
* Raw counterparts: `raw/mobilite_od_matrix_{inflow,outflow}_mar2026_flowminder.csv`
  are 439 × 439 matrices (first column `origin`) and are likewise
  **byte-identical to each other** (blob SHA
  `7a8c0b7c28e8a9f179d17bd2ed36896a440f41a5`; row 2 spot-checked identical).
  `raw/mobilite_od_matrix_{inflow,outflow}_mar2026.csv` are a different,
  smaller 101 × 101 pair whose values are rounded to the nearest 100 persons.
* Values are person counts (sums of the PDF `EVENTS` field). PDF tables only
  report connections above **100 persons**, at most ~20 rows per table, and zones
  listed as "non disponibles" in the report annexes are excluded — the matrices
  are therefore right-censored and sparse by design. Extraction totals per the
  README log: Ituri 618 rows, Nord-Kivu 283, Haut-Uele 274, Tshopo 202
  (1,377 rows, 156 tables, 8 legitimately empty pages).
* Two rendered maps ship alongside:
  `mobilite_flow_map_outflow_mar2026_zoom.png`,
  `mobilite_flow_map_outflow_zoom_flowminder.png`.
* **Provenance/license.** Flowminder Foundation (2026), Vodacom RDC CDR;
  `source_url` = Flowminder DRC reports page; `retrieved_on: 2026-07-14`;
  "Flowminder external data release; cite the source organisation";
  contact `rdc@flowminder.org`.
* **Forecasting use.** The April matrix is the single best national OD coupling
  layer here (one directed 467 × 467 monthly snapshot immediately before/at the
  outbreak period). The raw HDX file additionally holds **71 monthly OD
  snapshots back to 2020-04 with LB/UB uncertainty**, which is the most valuable
  unexploited asset in this mirror: it supports a time-varying coupling matrix,
  seasonality estimation, and uncertainty propagation. Reprocessing it requires
  the repo `tools.lib.schema` module and the shapefile, neither of which is
  mirrored.

### 5. `data/flowminder_short_trips` — cohort short-trip outflows

**Annex A proportion snapshots (5).**

* Long vectors `flowminder_short_trips__outflow_{20260430,20260507,20260514,20260521,20260524}__static.csv`:
  **130 data rows** each; columns `nom` (destination zone) and
  `outflow_YYYYMMDD` (percent). Example (24 May): Lita 21.55, Nizi 16.33,
  Bambu 11.98, Nyankunde 6.8, Tchomia 6.55 … down to 0.01.
* Matrices `…__static.matrix.csv`: **3 origin rows** (Bunia, Mongbwalu,
  Rwampara) × 130 destination columns. **All three rows are identical** —
  verified for the 24 May snapshot — because the annex reports one cohort-level
  destination profile, not origin-specific flows.
* Metric definition (`metadata.yaml`): proportion of Vodacom subscribers seen in
  Bunia, Mongbwalu or Rwampara during **3–23 April 2026** who were later observed
  in each destination zone at D+7, D+14, D+21, D+28, D+31 =
  **30 Apr, 7 May, 14 May, 21 May, 24 May 2026**. Values are cumulative-looking
  (each destination's share rises across snapshots).
* Raw `raw/short_trips_destination_rankings.csv`: **142 ranked destinations**;
  columns `rank`, `province`, `health_zone`, `d7`, `d14`, `d21`, `d28`, `d31`,
  `date_d7` … `date_d31` (explicit ISO dates in every row).

**HDX cohort subscriber-day snapshots (4).**

| Metric / file suffix | Origins | Window | Long-vector rows |
|---|---|---|---|
| `ituri_subscriber_days_prior_20260503` | Bunia, Mongbwalu, Nyankunde, Rwampara | 21-day look-back **2026-04-12 → 2026-05-03** | 428 |
| `ituri_subscriber_days_followup_20260608` | same 4 | 21-day follow-up **2026-05-18 → 2026-06-08** | 428 |
| `nk_subscriber_days_prior_20260503` | Beni, Butembo, Katwa | 21-day look-back **2026-04-12 → 2026-05-03** | 429 |
| `nk_subscriber_days_followup_20260608` | same 3 | 21-day follow-up **2026-05-18 → 2026-06-08** | 429 |

* Matrices: 4 origin rows (Ituri) or 3 origin rows (Nord-Kivu) × the same
  destination columns; per README and `metadata.yaml`, origin rows repeat the
  cohort-level profile.
* Metric = **average presence days per cohort member** in each destination zone
  over the 21-day window (largest observed value 1.153 days, Lita, Ituri prior).
  Cohort definition (HDX metadata sidecars): subscribers present in the origin
  zones for at least 2 days during **4–17 May 2026**; a continuity model
  (gap tolerance 3 days, location look-back 7 days) attributes silent periods.
* Raw cohort CSVs (`drc-bvd_{ituri,nk}-cohort_subscriber-days-2026_06_08-v1.0-external.csv`):
  **519 zone rows** each; columns `Province`, `Health Zone`, `Avg days (prior)`,
  `Avg days (follow-up)`, `Log2 ratio`, `Flag`. Values are in scientific
  notation. `Flag` takes `""`, `No data` (values blank) or `Origin` (values
  blank; origin zones excluded because within/between-origin movement is not
  captured). The `Log2 ratio` (follow-up vs prior) is present in the raw file but
  **not carried into any processed file**.
* **Zone canonicalisation losses** (`zone_resolution_log.csv`, 144 events):
  12 labels dropped per annex snapshot and 21 per cohort snapshot for
  "no shapefile Nom or alias match". Dropped labels include **Kilo (Ituri)** —
  ranked 4th in the annex at 7.35 % on 24 May and 0.397 avg days in the Ituri
  prior window — plus Rutshuru, Kirotshe, Mweso, Binza, Idjwi, Minova, Bagira,
  Walungu, Miti Murhesa, Mwana, Yakusu, Lemera, Kibirizi and several
  Kasaï/Kongo/Katanga zones. 142 − 12 = 130 annex destinations retained;
  519 − 4 origins − 21 dropped − 428 retained ⇒ roughly 66 zones excluded as
  "No data" in the Ituri cohort (66 likewise in Nord-Kivu).
* **Provenance/license.** Flowminder Foundation (2026); Annex A of
  `Population_movements_Ebola_28_May_2026_Flowminder_Final.pdf` plus HDX dataset
  `86326534-8dea-4c8b-aca2-13c3e6d386ac` (resources created 2026-07-01);
  `retrieved_on: 2026-06-08`; publicly released, cite the source organisation;
  contact `rdc@flowminder.org`.
* **Forecasting use.** These are the only mobility layers that overlap the 2026
  outbreak in time. They give a destination-risk ranking for spread out of the
  Bunia/Mongbwalu/Rwampara and Beni/Butembo/Katwa case clusters (importation
  weights for seeding a spatial hazard model), and the prior-vs-follow-up pair
  gives a crude before/after change in mobility intensity. They are **not** OD
  matrices: origin rows are duplicated cohort aggregates, so they cannot
  parameterise origin-specific coupling.

### Missing-value conventions at a glance

| Dataset | Missing marker | Meaning |
|---|---|---|
| `osrm` | `NA` | Routing failure / unroutable pair (Idjwi island) |
| `cross-border-movements` | row absent | Zone has no assigned PoE; not zero |
| `IDP` | `0` written; README treats blank as 0 | No reported relocation in the period |
| `flowminder` (April) | empty cell | `redacted (count <15)`; `0.0` = pair absent from source |
| `flowminder` (March PDF) | `0.0` | Below the 100-person PDF reporting threshold, or zone not covered |
| `flowminder_short_trips` | row absent | `Flag = "No data"`, `Flag = "Origin"`, or dropped in canonicalisation |

---

## Files needing follow-up

1. **`data/IDP/raw/IOM_DRC_MT_BLA_Ituri_R14_Jan2026_vPub3.xlsx.zip` (132 bytes)** —
   not a readable archive; the size and content indicate a Git LFS pointer stub
   rather than the workbook. The original IOM survey file is effectively absent
   from the mirror.
2. **`data/flowminder_short_trips/raw/Population_movements_Ebola_28_May_2026_Flowminder_Final.pdf` (131 bytes)** —
   fails the `%PDF-` header check; also an LFS pointer stub. Annex A definitions
   can only be checked through `metadata.yaml` and the derived CSV.
3. **`flowminder__inflow__static.matrix.csv` is byte-identical to
   `flowminder__outflow__static.matrix.csv`** (same blob SHA in the manifest),
   and the same holds for
   `raw/mobilite_od_matrix_inflow_mar2026_flowminder.csv` vs
   `…_outflow_…`. The March "inflow" direction is therefore unusable as written;
   confirm upstream whether one file is mislabelled or the transpose step was
   skipped. Do not use the March pair for directional (in vs out) features until
   this is resolved.
4. **March PDF matrix lineage is ambiguous.** Two different raw versions exist
   (101 × 101 rounded to the nearest 100 persons; 439 × 439 unrounded) while the
   processed file has **437 rows** — two fewer than the 439-row raw. Which raw
   feeds the processed file, and which two labels were dropped or merged, is not
   documented. The processed files also carry no date in their names
   (`__static`), even though they represent March 2026.
5. **`data/osrm/README.md` is stale relative to the shipped files.** It names
   `osrm__travel_time__static.csv` / `osrm__road_distance__static.csv` (actual
   files add `.matrix`), and warns that duplicate `Bili`/`Lubunga` rows share
   identical labels, whereas the current header already disambiguates them as
   `Nom (Province)`. The documented NA pattern (Idjwi = 518 missing) and value
   ranges were not re-verified cell by cell in this review.
6. **Short-trip zone canonicalisation drops real signal**, most importantly
   **Kilo (Ituri)**, the 4th-ranked annex destination (7.35 % at D+31) and an
   Ituri zone adjacent to the outbreak area. Fixing `data/aliases.csv` upstream,
   or re-adding the dropped labels manually, is advisable before using these
   layers as importation weights.
7. **Short-trip matrices are not origin-specific.** All origin rows repeat the
   same cohort-level destination profile. Any pipeline that consumes them as an
   OD matrix will silently triple/quadruple-count the same vector.
8. **`cross-border-movements` sitrep window is undocumented.** The number of
   contributing sitreps varies from 1 to 4 per PoE, means are unweighted, and no
   observation dates are given. `metadata.yaml` explicitly asks reviewers to
   verify `poe_coordinates.csv` against authoritative sources (hand-curated
   Nominatim lookups, Uganda side).
9. **Shapefile and repo tooling are outside the mirror.** Every dataset joins on
   `data/shapefiles/DRC_Health_zones.shp` (`Nom`, `ZSCode`) and the processing
   scripts import `tools.lib.schema`; neither is present under
   `data/raw/bdbv2026_mobility_data/`. A canonical 519-zone name list and the
   `ZSCode` crosswalk must be sourced separately before joining these layers to
   case data. The QA outputs referenced by the READMEs (`qa/matrix_log.csv`,
   `build/drc_health_zones.geojson`) are also not mirrored.
10. **Not fully scanned.** The 66.9 MB HDX relocation table
    (`drc-estimated-relocations-2020_03-2026_04-v2.0-external.csv`, 64,612 rows)
    was inspected only at its header and first rows; per-month redaction rates,
    the number of unique zones, and per-cell completeness are unknown. Likewise,
    the share of empty (redacted) cells in the 467 × 467 April matrices and the
    number of non-zero periods in the IDP weekly/monthly matrices were not
    computed.
11. **Which 52 of the 519 health zones are absent from the April 2026 Flowminder
    matrices** (467 zones present) was not enumerated; check before assuming
    national completeness.
12. **No upstream commit SHA in `manifest.json`.** Only a downloader-computed
    snapshot hash and per-file blob SHAs are recorded, so the exact upstream
    state cannot be pinned or diffed reproducibly from this mirror alone.
