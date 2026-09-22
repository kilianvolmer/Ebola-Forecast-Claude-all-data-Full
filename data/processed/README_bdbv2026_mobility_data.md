# BDBV2026 mobility data — forecasting-oriented data description

Review of the local mirror of `https://github.com/INRB-UMIE/BDBV2026-Data/tree/main`
(folders `data/osrm`, `data/cross-border-movements`, `data/IDP`, `data/flowminder`,
`data/flowminder_short_trips`).

* Mirror root: `data/raw/bdbv2026_mobility_data/`
* Manifest: `data/raw/bdbv2026_mobility_data/manifest.json`
* Manifest `checked_at`: **2026-07-27T00:18:32Z**; all 68 files carry
  `downloaded_this_run: true`.
* Downloader snapshot hash (not an upstream git commit SHA):
  `62c051187b7f51f291aa821ace9cc9a5ed87759094294f28b5bb44d9443c9e84`,
  68 files, 80,910,064 bytes.
* Upstream commit/tag: **unknown** — the manifest records only `ref: "main"`,
  per-file git blob SHAs and `raw.githubusercontent.com` URLs.
* Review date: 2026-09-17. The snapshot is unchanged since `checked_at`.

Row counts, matrix dimensions and date ranges below were read directly from the
mirrored files (header lines and the trailing blank line excluded). Anything not
present in the files is reported as unknown rather than inferred.

---

## Dataset inventory

| Dataset folder | Data kind | Main files inspected | Variables / matrix values | Spatial resolution & join key | Period covered | Retrieved-on / snapshot |
|---|---|---|---|---|---|---|
| `data/osrm` | Modelled road travel-time and road-distance OD matrices (OSRM car profile on OpenStreetMap) | `processed/osrm__travel_time__static.matrix.csv`, `processed/osrm__road_distance__static.matrix.csv`, `process.R`, `README.md`, `metadata.yaml`, `LICENSE` | Cell = driving duration in **minutes** / road distance in **kilometres**; first column `nom` | 519 × 519 DRC health zones, national; key = shapefile field `Nom`, duplicates disambiguated as `Nom (Province)` | Static single routing run; `metadata.yaml` `period: "2026-03"` | `retrieved_on: 2026-03-17` |
| `data/cross-border-movements` | Point-of-entry passenger volume estimates (DRC → Uganda), assigned to nearest DRC health zone | `processed/cross_border__poe_passengers__static.csv`, `raw/cross-border.csv`, `poe_coordinates.csv`, `README.md`, `metadata.yaml` | `nom`, `n_poes`, `mean_daily_passengers`, `mean_weekly_passengers`, `poe_names`; raw adds province and sitrep count | 7 health zones (sparse vector, not a matrix); key `nom`; PoE points are Uganda-side lat/lon | Static means over an **unstated** set of sitreps; source report dated 18 May 2026 | `retrieved_on: 2026-05-18` |
| `data/IDP` | Reported internal displacement/relocation OD matrices (IOM DTM Mobility Tracking) | `processed/idp__individuals__{static,weekly,monthly}.matrix.csv`, `raw/matrix_individuals_{all_time,by_week,by_month}.csv`, `process.py`, `README.md`, `metadata.yaml` | Cell = **count of relocated individuals** (non-negative integers); time-series files prepend ISO `date` and `nom` | 44 × 44 health zones (Ituri, Nord-Kivu and adjacent); key `nom`; raw labels `CD####ZS## \| NAME` | Weekly **2016-02-15 → 2025-12-22** (286 distinct weeks); monthly **2016-02-01 → 2025-12-01** (91 distinct months); static = all-time cumulative | `retrieved_on: 2026-01-31` (DTM Round 14 – Ituri, Jan 2026, public v3) |
| `data/flowminder` | Mobile-phone (Vodacom CDR) estimated population-relocation OD matrices — two generations: April 2026 national HDX table and March 2026 provincial PDF extracts | `processed/flowminder__{outflow,inflow}_202604__static.matrix.csv`, `processed/flowminder__{outflow,inflow}__static.matrix.csv`, `raw/drc-estimated-relocations-2020_03-2026_04-v2.0-external.csv` + variable list, `raw/mobilite_od_matrix_*`, `process.py`, `README.md`, `metadata.yaml` | April: cell = `est_flows_2026_04` (estimated relocations, persons). March: person counts summed from the PDF `EVENTS` field. Raw HDX table carries 71 monthly point estimates + 71 `_LB` + 71 `_UB` | April matrices 467 × 467, national, key `nom`. March matrices 437 × 437 (raw counterparts 439 × 439 and 101 × 101), key `nom` / `origin` | April matrices: relocations **2026-03 → 2026-04**. March matrices: March 2026 provincial reports (Ituri, Nord-Kivu, Haut-Uele, western Tshopo). Raw HDX file: monthly **2020-04 → 2026-04** (2021-06 and 2021-07 absent) | `retrieved_on: 2026-07-14`; `period: "2026-03/2026-04"` |
| `data/flowminder_short_trips` | Mobile-phone short-trip / cohort outflow snapshots: Annex A destination proportions and HDX cohort average subscriber-presence days | 18 files under `processed/` (9 matrices + 9 long vectors), `raw/short_trips_destination_rankings.csv`, `raw/drc-bvd_{ituri,nk}-cohort_subscriber-days-2026_06_08-v1.0-external.csv`, `raw/metadata-…csv`, `zone_resolution_log.csv`, `process.py`, `README.md`, `metadata.yaml` | Annex cells = **percent of cohort subscribers** observed in each destination zone; cohort cells = **average presence days per cohort member**; long vectors are `nom` + one metric column | Origin rows = 3 or 4 cohort zones; destination columns = 130 (annex) or 428/429 (cohort); key `nom` | Annex snapshots D+7 … D+31: **2026-04-30, 05-07, 05-14, 05-21, 05-24** (cohort observed in origins 3–23 Apr 2026). Cohort windows: prior **2026-04-12 → 05-03**, follow-up **2026-05-18 → 06-08** | `retrieved_on: 2026-06-08`; HDX resources created/updated 2026-07-01 |

---

## Variables and coverage

### 1. `data/osrm` — road travel time and road distance

* **Shape (verified).** Both `osrm__travel_time__static.matrix.csv` and
  `osrm__road_distance__static.matrix.csv` have **519 data rows** (last data line
  520 = `Nyunzu`, line 521 blank). Header is `"nom"` followed by 519 quoted
  destination names in the same order as the rows, so the matrices are 519 × 519
  (~269k ordered pairs each; the README's "~2.7M" figure is inconsistent with
  519² and should be ignored).
* **Units.** Travel time in **minutes** (`osrm::osrmTable()` duration output);
  distance in **kilometres** (`process.R` divides OSRM metres by 1000).
* **Join keys.** Shapefile field `Nom`. The processed headers already disambiguate
  the four duplicate-name zones as `Bili (Bas-Uele)`, `Bili (Nord-Ubangi)`,
  `Lubunga (Tshopo)`, `Lubunga (Kasaï-Central)`, so name-based joins work on this
  snapshot. The shapefile `data/shapefiles/DRC_Health_zones.shp` and its `ZSCode`
  key are **not** mirrored.
* **Missing values.** Failed OSRM batches are written by R `write.csv` as the
  literal token `NA` (observed in the `Aketi` and `Nyunzu` rows). Diagonal is `0`
  (verified `Nyunzu` → `Nyunzu` = 0). Matrices are **directed** and not guaranteed
  symmetric. The README reports Idjwi (Lake Kivu island) with **518 missing**
  values in the time matrix and value ranges of roughly 0–4,342 minutes and
  0–4,118 km — these were **not** re-verified cell by cell in this review.
* **Period.** Static. `metadata.yaml`: `period: "2026-03"`,
  `retrieved_on: "2026-03-17"`.
* **Provenance / license.** OSM data © OpenStreetMap contributors, ODbL 1.0; OSRM
  engine BSD-2-Clause (`data/osrm/LICENSE`, Project OSRM contributors);
  `source_url: http://project-osrm.org/`.
* **Forecasting use.** Ready-made distance / effective-distance kernels for
  gravity or radiation coupling, spatial-adjacency weights in a metapopulation
  model, and accessibility covariates (e.g. minutes to Bunia or Beni). Static, so
  it contributes model structure, not temporal signal.

### 2. `data/cross-border-movements` — Uganda point-of-entry passengers

* **Processed vector** (`processed/cross_border__poe_passengers__static.csv`):
  **7 data rows**; columns `nom`, `n_poes`, `mean_daily_passengers`,
  `mean_weekly_passengers`, `poe_names`. Full content:
  Ariwara/Odramacaku 448 daily · 3,137 weekly; Aru/Vurra 566 · 3,964;
  Binza/Busanza 131 · 919; Boga/Ntoroko Main 264 · 1,846;
  Kamango/Busunga 1,308 · 9,158; Mahagi/Goli 593 · 4,150;
  Mutwanga/Mpondwe 1,047 · 7,326. `n_poes` = 1 for every zone.
* **Raw** (`raw/cross-border.csv`): 7 rows; columns `Province`,
  `Point of Entry (PoE)`, `Number of sitreps with an observation` (values 1–4),
  `mean reported weekly passengers entering uganda through this PoE`,
  `Mean daily passengers`. Provinces: Ituri (4 PoEs), Nord Kivu (3 PoEs).
* **Coordinates** (`poe_coordinates.csv`): 7 rows; `poe_name`, `latitude`,
  `longitude`, `side_of_border` (all `Uganda`), `source_url` (Nominatim queries),
  `notes`. Hand-curated; `metadata.yaml` explicitly flags them as approximate and
  asks reviewers to verify them.
* **Units.** Passenger counts; means as reported, rounded to integers on write.
* **Missing-value convention.** No in-file missing marker; zones without a PoE are
  **omitted entirely** (512 of 519 zones absent). Treat absence as "no data", not
  as zero.
* **Period.** Static. There is no date column anywhere in this folder. The sitrep
  dates and the observation window behind the means are **unknown**; only the
  source report date (18 May 2026) and `retrieved_on: "2026-05-18"` are recorded.
* **Provenance / license.** Imperial College London MRC GIDA report on the 2026
  DRC Ebola outbreak (18 May 2026), citing sitreps; "reuse with attribution";
  contact `mrc-gida@imperial.ac.uk`.
* **Forecasting use.** A static per-zone importation/exportation weight for seven
  border zones — e.g. scaling a cross-border seeding term or an
  observation-effort covariate. The measured direction is **into Uganda**, so it
  proxies outward exportation pressure, not arrivals into DRC zones.

### 3. `data/IDP` — IOM DTM relocation matrices

* **Static** (`idp__individuals__static.matrix.csv`): 44 data rows × 44
  destination columns; first column `nom`; cumulative all-time relocated
  individuals. Zone universe in row order: Bunia, Boga, Gety, Komanda, Nyankunde,
  Rwampara, Lolwa, Mambasa, Mandima, Nia Nia, Bambu, Damas, Drodro, Fataki, Jiba,
  Kilo, Linga, Lita, Mangala, Mongbwalu, Nizi, Rethy, Tchomia, Angumu, Aungba,
  Kambala, Logo, Mahagi, Nyarambe, Rimba, Adi, Adja, Ariwara, Aru, Biringi, Laybo,
  Goma, Kayna, Manguredjipa, Masereka, Oicha, Beni, Butembo, Rutshuru.
* **Weekly** (`idp__individuals__weekly.matrix.csv`): **12,584 data rows**
  (lines 2–12585) = **286 distinct dates × 44 origins**; columns `date`, `nom`,
  then the 44 destination columns. First date `2016-02-15`, last `2025-12-22`
  (Mondays; upstream `week_start` renamed to `date`). 286 weeks is far fewer than
  the ~514 calendar weeks in that span, so the weekly series is **irregular and
  not gap-filled**.
* **Monthly** (`idp__individuals__monthly.matrix.csv`): **4,004 data rows**
  (lines 2–4005) = **91 distinct months × 44 origins**; first `2016-02-01`, last
  `2025-12-01` — 91 of the 119 calendar months in that span.
* **Units and missing values.** Non-negative integer counts of individuals.
  Observed cells are written as explicit `0`, not blank; the README states empty
  cells are to be read as 0. All sampled rows for the final week (2025-12-22) and
  final month (2025-12-01) are entirely zero. The number of non-zero periods was
  **not** computed.
* **Join keys.** `nom`. Raw headers use `CD####ZS## | UPPER NAME` with **45**
  labels, including two BUNIA codes (`CD5401ZS01` and `CD5402ZS02`) whose row and
  column vectors `process.py` **sums** into a single Bunia entry → 44 canonical
  zones. The README recommends `ZSCode` for authoritative joins, but the shapefile
  is not mirrored here.
* **Period caveat.** Coverage **ends 2025-12-22**, before the 2026 BDBV outbreak.
  There is no 2026 IDP flow in this mirror.
* **Provenance / license.** IOM DTM (2026), Mobility Tracking Round 14 – Ituri
  (`IOM_DRC_MT_BLA_Ituri_R14_Jan2026`, public v3); `retrieved_on: "2026-01-31"`;
  IOM DTM public release, reuse with attribution; contact `DTMDRC@iom.int`.
* **Forecasting use.** A ~10-year weekly/monthly displacement history over 44
  outbreak-relevant zones: usable to estimate a directed coupling matrix or a
  displacement-driven risk prior, or as a lagged covariate. Not usable as a
  concurrent 2026 driver.

### 4. `data/flowminder` — CDR relocation matrices (two generations)

**(a) April 2026 national matrices (HDX long table → `process.py`).**

* `processed/flowminder__outflow_202604__static.matrix.csv` and
  `processed/flowminder__inflow_202604__static.matrix.csv`: **467 data rows** each
  (last data line 468 = `Zongo`), square 467 × 467 by construction
  (`_write_matrix` emits the same sorted zone list as rows and columns); first
  column `nom`.
* Cell value = `est_flows_2026_04`, documented upstream as *"Estimated relocations
  2026_03 to 2026_04"* (persons). Row = origin and column = destination in the
  outflow file; the inflow file is the **transpose**, built in `process.py`. The
  manifest confirms the two files have different blob SHAs but identical size
  (703,514 bytes), consistent with a transpose.
* **Missing-value convention.** OD pairs absent from the raw table are written as
  `0.0`; cells Flowminder marks `redacted (count <15)` (and cells with no estimate)
  are written as **empty**. Empty and `0.0` mean different things and must not be
  conflated. `_LB` / `_UB` bounds are dropped.
* Zone universe is 467 zones, i.e. 52 fewer than the 519-zone shapefile universe
  used by `data/osrm`. Which 52 are absent was **not** enumerated. No
  `zone_resolution_log.csv` exists in this folder, which per `process.py` means
  every raw label resolved to a canonical `Nom`.
* **Raw** `raw/drc-estimated-relocations-2020_03-2026_04-v2.0-external.csv`:
  **64,612 OD-pair rows** (lines 2–64613), **221 columns**, 66.9 MB. Columns are
  8 keys — `from_hz_id` (DHIS2), `from_hz_id_cd` (CD code), `from_hz_name`,
  `from_province_name` and the four `to_*` equivalents — then **71 monthly point
  estimates** `est_flows_YYYY_MM` spanning `est_flows_2020_04` …
  `est_flows_2026_04`, followed by 71 `_LB` and 71 `_UB` columns.
  **`est_flows_2021_06` and `est_flows_2021_07` do not exist**, and
  `est_flows_2021_08` is labelled *"Estimated relocations 2021_05 to 2021_08"*,
  i.e. that column covers a three-month gap rather than one month. Raw zone names
  carry a `{prov_code} … Zone de Santé` wrapper (e.g. `kn Masina 1 Zone de Santé`).
  Missing data appear as **both** empty cells and the literal string
  `redacted (count <15)`. Column dictionary:
  `raw/drc-estimated-relocations-2020_03-2026_04-v2.0-variable-list.csv`
  (221 variable rows, columns `position,name,type,isnumeric,format,vallab,varlab`).

**(b) March 2026 provincial PDF extracts.**

* `processed/flowminder__outflow__static.matrix.csv` and
  `processed/flowminder__inflow__static.matrix.csv`: **437 data rows** each (last
  data line 438 = `Zongo`), header `nom` + 437 zone names `Aba` … `Zongo`; values
  are floats (e.g. `Yumbi` → column 21 = 138.0).
* These two files are **byte-identical** (identical git blob SHA
  `78d33784d2272746b81a6df63ed6c55e55182fff`, size 780,812 in the manifest), so
  the "inflow" file is *not* the transpose of the "outflow" file — see follow-up.
* Raw counterparts `raw/mobilite_od_matrix_{inflow,outflow}_mar2026_flowminder.csv`
  use `origin` as the first column and list **439** zone names; they are likewise
  **byte-identical to each other** (blob SHA `7a8c0b7c28e8a9f179d17bd2ed36896a440f41a5`).
  Comparing headers, the processed 437-zone list is the raw 439-zone list **minus
  `Citenge` and `Kiambi`**, and the raw bare labels `Bili` / `Lubunga` become
  `Bili (Bas-Uele)` / `Lubunga (Tshopo)` in the processed files.
* `raw/mobilite_od_matrix_{inflow,outflow}_mar2026.csv` are a different, smaller
  **101 × 101** pair (first column `origin`) whose values are rounded to the
  nearest 100 persons. Unlike the large pair, these two files have **different**
  blob SHAs, so this smaller pair does carry a genuine in/out distinction.
* Values are person counts (sums of the PDF `EVENTS` field). The PDF tables report
  only connections above **100 persons**, at most ~20 rows per table, and zones
  listed as "non disponibles" in the report annexes are excluded — the matrices are
  therefore right-censored and sparse by design. Extraction totals per the README
  log: Ituri 618 rows / 62 tables, Nord-Kivu 283 / 38, Haut-Uele 274 / 24,
  Tshopo 202 / 32 → 1,377 rows, 156 tables, 8 legitimately empty pages.
* Two rendered maps ship alongside: `mobilite_flow_map_outflow_mar2026_zoom.png`,
  `mobilite_flow_map_outflow_zoom_flowminder.png`.
* **Provenance / license.** Flowminder Foundation (2026), Vodacom RDC CDR;
  `source_url` = Flowminder DRC reports page; `retrieved_on: "2026-07-14"`;
  "Flowminder external data release; cite the source organisation"; contact
  `rdc@flowminder.org`.
* **Forecasting use.** The April matrix is the strongest national OD coupling layer
  in this mirror: one directed 467 × 467 monthly snapshot immediately before the
  outbreak reporting period. The raw HDX table additionally holds **71 monthly OD
  snapshots back to 2020-04 with LB/UB uncertainty**, which is the most valuable
  unexploited asset here — it supports a time-varying coupling matrix, seasonality
  estimation and uncertainty propagation. Reprocessing it requires the repo's
  `tools.lib.schema` module and the shapefile, neither of which is mirrored.

### 5. `data/flowminder_short_trips` — cohort short-trip outflows

**Annex A proportion snapshots (5).**

* Long vectors
  `flowminder_short_trips__outflow_{20260430,20260507,20260514,20260521,20260524}__static.csv`:
  **130 data rows** each; columns `nom` (destination zone) and
  `outflow_YYYYMMDD` (percent). Verified for the 24 May file (lines 2–131); the
  other four have near-identical file sizes and the same 130-destination universe
  by construction.
* Matrices `…__static.matrix.csv`: **3 origin rows** (Bunia, Mongbwalu, Rwampara)
  × 130 destination columns. **All three rows are identical** — verified for the
  24 May snapshot, and guaranteed by `process.py`, which writes the same
  `dest_values` vector for every origin. The annex reports one cohort-level
  destination profile, not origin-specific flows.
* Metric definition (`metadata.yaml`): proportion of Vodacom subscribers seen in
  Bunia, Mongbwalu or Rwampara during **3–23 April 2026** who were later observed
  in each destination zone at D+7, D+14, D+21, D+28, D+31 = **30 Apr, 7 May,
  14 May, 21 May, 24 May 2026**. Values behave cumulatively (each destination's
  share rises across snapshots, e.g. Lita 11.00 → 15.11 → 18.21 → 20.60 → 21.55).
* Raw `raw/short_trips_destination_rankings.csv`: **142 ranked destinations**
  (lines 2–143, `rank` 1–142); columns `rank`, `province`, `health_zone`, `d7`,
  `d14`, `d21`, `d28`, `d31`, `date_d7` … `date_d31`, with explicit ISO dates in
  every row.

**HDX cohort subscriber-day snapshots (4).**

| Metric / file suffix | Origins (matrix rows) | Window | Long-vector rows |
|---|---|---|---|
| `ituri_subscriber_days_prior_20260503` | Bunia, Mongbwalu, Nyankunde, Rwampara (4) | 21-day look-back **2026-04-12 → 2026-05-03** | 428 |
| `ituri_subscriber_days_followup_20260608` | same 4 | 21-day follow-up **2026-05-18 → 2026-06-08** | 428 |
| `nk_subscriber_days_prior_20260503` | Beni, Butembo, Katwa (3) | 21-day look-back **2026-04-12 → 2026-05-03** | 429 |
| `nk_subscriber_days_followup_20260608` | same 3 | 21-day follow-up **2026-05-18 → 2026-06-08** | 429 |

* Row counts verified: Ituri long vectors end at data line 429 (428 rows), NK at
  data line 430 (429 rows). As with the annex files, all origin rows repeat the
  cohort-level profile.
* Metric = **average presence days per cohort member** in each destination zone
  over the 21-day window (largest observed value 1.153 days, Lita, Ituri prior).
  Cohort definition (HDX metadata sidecars): subscribers present in the origin
  zones for at least 2 days during **4–17 May 2026**; a continuity model
  (gap tolerance 3 days, location look-back 7 days) attributes short silent
  periods to the most likely zone.
* Raw cohort CSVs
  (`drc-bvd_{ituri,nk}-cohort_subscriber-days-2026_06_08-v1.0-external.csv`):
  **519 zone rows** each; columns `Province`, `Health Zone`, `Avg days (prior)`,
  `Avg days (follow-up)`, `Log2 ratio`, `Flag`. Values are in scientific notation.
  `Flag` takes `""`, `No data` (all values blank) or `Origin` (all values blank;
  origin zones are excluded because within/between-origin movement is not
  captured). The **`Log2 ratio` (follow-up vs prior) is present in the raw file but
  is not carried into any processed file**.
* **Missing vs zero in the processed files.** `process.py` skips rows flagged
  `Origin` or `No data` and rows with a blank value, so a `0.0` in a processed
  long vector or matrix is an **observed zero**, not missing. Missing zones are
  simply absent.
* **Derived completeness** (arithmetic on verified counts, not a stated figure):
  Ituri 519 raw rows − 4 origins − 21 canonicalisation drops − 428 retained ⇒
  **66 zones flagged "No data"**; NK 519 − 3 − 21 − 429 ⇒ **66** likewise.
* **Zone canonicalisation losses** (`zone_resolution_log.csv`, **144 events**,
  lines 2–145): 12 labels dropped per annex snapshot (5 × 12 = 60) and 21 per
  cohort snapshot (4 × 21 = 84), all with reason
  `no shapefile Nom or alias match`. Dropped labels include **Kilo (Ituri)** —
  annex rank 4 at 7.35 % on 24 May and 0.3973 average days in the Ituri prior
  window — plus Rutshuru, Kirotshe, Mweso, Binza, Idjwi, Minova, Bagira, Walungu,
  Miti Murhesa, Mwana, Mubumbano, Kaniola, Lemera, Kibirizi, Yakusu, Haut Plateau,
  Itombwe, Vangu, Citenge, Kiambi, `Kalambayi Kaban`, and the malformed labels
  `Central Massa`, `Central Lukonga`, `Central Kisantu`. 142 − 12 = 130 annex
  destinations retained.
* **Root cause of the drops (important).** `process.py::_load_canonical_noms()`
  takes its canonical zone universe from
  `data/flowminder/processed/flowminder__outflow__static.matrix.csv` — the
  **437-zone March PDF matrix** — not from the 519-zone shapefile. Every zone
  absent from that PDF-derived matrix is therefore silently dropped from the
  short-trip outputs. Kilo, Rutshuru and Idjwi are indeed absent from the March
  matrix header.
* **Provenance / license.** Flowminder Foundation (2026); Annex A of
  `Population_movements_Ebola_28_May_2026_Flowminder_Final.pdf` plus HDX dataset
  `86326534-8dea-4c8b-aca2-13c3e6d386ac` (Ituri resource
  `bc4fd5fa-14cc-45ed-84ba-b711b296dcec`, NK resource
  `2cbe5ea3-c44b-4bed-9c98-4fe19f5ae924`, both created/updated 2026-07-01);
  `retrieved_on: "2026-06-08"`; `period: "2026-04-30..2026-06-08"`; publicly
  released, cite the source organisation; contact `rdc@flowminder.org`.
* **Forecasting use.** These are the only mobility layers in the mirror that
  overlap the 2026 outbreak in time. They give a destination-risk ranking for
  spread out of the Bunia/Mongbwalu/Rwampara/Nyankunde and Beni/Butembo/Katwa
  clusters (importation weights for seeding a spatial hazard model), and the
  prior-vs-follow-up pair gives a before/after change in mobility intensity
  (the raw `Log2 ratio` column quantifies it directly). They are **not** OD
  matrices: origin rows are duplicated cohort aggregates and cannot parameterise
  origin-specific coupling.

### Missing-value conventions at a glance

| Dataset | Missing marker | Meaning |
|---|---|---|
| `osrm` | `NA` | Routing failure / unroutable pair (e.g. Idjwi island) |
| `cross-border-movements` | row absent | Zone has no assigned PoE; not zero |
| `IDP` | explicit `0`; README treats blank as 0 | No reported relocation in the period |
| `flowminder` (April) | empty cell | `redacted (count <15)` or no estimate; `0.0` = pair absent from source |
| `flowminder` (March PDF) | `0.0` | Below the 100-person PDF reporting threshold, or zone not covered |
| `flowminder_short_trips` | row absent | `Flag = "No data"`, `Flag = "Origin"`, or dropped in canonicalisation; `0.0` = observed zero |

---

## Files needing follow-up

1. **`data/IDP/raw/IOM_DRC_MT_BLA_Ituri_R14_Jan2026_vPub3.xlsx.zip` (132 bytes per
   manifest)** — cannot be opened as an archive and is far too small to be the IOM
   workbook (size is consistent with a Git LFS pointer stub). The original IOM
   survey file is effectively absent from the mirror; only the pre-built matrices
   in `raw/matrix_individuals_*.csv` are usable.
2. **`data/flowminder_short_trips/raw/Population_movements_Ebola_28_May_2026_Flowminder_Final.pdf`
   (131 bytes per manifest)** — same problem. Annex A definitions can be checked
   only through `metadata.yaml` and the derived CSV, not the source report.
3. **`flowminder__inflow__static.matrix.csv` is byte-identical to
   `flowminder__outflow__static.matrix.csv`** (same git blob SHA in the manifest),
   and the same holds for `raw/mobilite_od_matrix_inflow_mar2026_flowminder.csv`
   vs the outflow file. The March "inflow" direction is therefore unusable as
   written. Confirm upstream whether one file is mislabelled or the transpose step
   was skipped. **Do not use the March pair for directional (in vs out) features
   until this is resolved.** Note that the smaller 101 × 101
   `mobilite_od_matrix_{inflow,outflow}_mar2026.csv` pair *does* differ.
4. **March PDF matrix lineage is only partly documented.** Two raw versions exist
   (101 × 101 rounded to the nearest 100 persons; 439 × 439 unrounded) while the
   processed file has 437 rows. Header comparison shows the two dropped labels are
   `Citenge` and `Kiambi`, but no script in the mirror documents this step (the
   generating `plot_mobilite_od_maps.R` is explicitly "not currently in this
   repository"). The processed files also carry no date in their names
   (`__static`) even though they represent March 2026.
5. **`data/flowminder_short_trips` canonicalisation is anchored to the wrong zone
   universe.** `process.py` derives canonical names from the 437-zone March PDF
   matrix rather than the 519-zone shapefile, which silently drops real signal —
   most importantly **Kilo (Ituri)**, the 4th-ranked annex destination (7.35 % at
   D+31) in an Ituri zone adjacent to the outbreak area, plus Rutshuru, Idjwi and
   ~20 other labels. Re-anchor to the shapefile (or extend `data/aliases.csv`)
   before using these layers as importation weights.
6. **Annex province/zone labels are mis-split for hyphen-free province names.**
   `raw/short_trips_destination_rankings.csv` contains
   `province="Kasaï", health_zone="Central Lukonga"`,
   `province="Kongo", health_zone="Central Kisantu"` and `"Central Massa"` —
   almost certainly "Kasaï Central / Lukonga" and "Kongo Central / Kisantu, Massa"
   mis-parsed by `extract_pdf_annex.py`. These three rows are then dropped as
   unresolvable. Needs a human fix in the extractor.
7. **Short-trip matrices are not origin-specific.** All origin rows repeat the same
   cohort-level destination profile (verified, and guaranteed by `_write_matrix`).
   Any pipeline consuming them as an OD matrix will silently triple- or
   quadruple-count the same vector.
8. **`data/osrm/README.md` is stale relative to the shipped files.** It names
   `osrm__travel_time__static.csv` / `osrm__road_distance__static.csv` (the actual
   files add `.matrix`), states dimensions as "~2.7M origin–destination pairs"
   (519² ≈ 269k), and warns that duplicate `Bili` / `Lubunga` rows carry identical
   labels, whereas the shipped headers already disambiguate them as
   `Nom (Province)`. The documented NA pattern (Idjwi = 518 missing) and the value
   ranges were not re-verified cell by cell.
9. **`cross-border-movements` observation window is undocumented.** The number of
   contributing sitreps varies from 1 to 4 per PoE, means are unweighted
   (`process.py` does not weight by sitrep count), and no observation dates are
   given anywhere. `metadata.yaml` also asks reviewers to verify
   `poe_coordinates.csv` against authoritative sources.
10. **Shapefile and repo tooling are outside the mirror.** Every dataset joins on
    `data/shapefiles/DRC_Health_zones.shp` (`Nom`, `ZSCode`), and the processing
    scripts import `tools.lib.schema` and read `data/aliases.csv` and
    `data/shapefiles/shapefilechange_oldnames_newnames.csv`; none of these is
    present under `data/raw/bdbv2026_mobility_data/`. A canonical 519-zone name
    list and the `ZSCode` crosswalk must be sourced separately before joining
    these layers to case data. The QA outputs referenced by the READMEs
    (`qa/matrix_log.csv`, `build/drc_health_zones.geojson`, `build/matrix/`) are
    also not mirrored.
11. **Not fully scanned.** The 66.9 MB HDX relocation table (64,612 rows) was
    inspected only at its header, first rows and last rows: per-month redaction
    rates, the number of unique zones, and per-cell completeness are unknown.
    Likewise, the share of empty (redacted) cells in the 467 × 467 April matrices
    and the number of non-zero periods in the IDP weekly/monthly matrices were not
    computed. All sampled IDP tail rows were entirely zero, which warrants a check
    that the recent weeks/months are genuinely zero rather than padding.
12. **Which 52 of the 519 health zones are absent from the April 2026 Flowminder
    matrices** (467 zones present) was not enumerated; check before assuming
    national completeness. Note also that `est_flows_2021_08` in the raw table
    covers 2021-05 → 2021-08, not a single month.
13. **No upstream commit SHA in `manifest.json`.** Only a downloader-computed
    snapshot hash and per-file git blob SHAs are recorded, so the exact upstream
    state cannot be pinned or diffed reproducibly from this mirror alone.
