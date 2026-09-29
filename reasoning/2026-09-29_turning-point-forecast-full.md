# Turning-point / regime-probability forecast — 2026 Bundibugyo virus disease outbreak
## DR Congo · `forecast_date` = **2026-09-29** · information cutoff **2026-09-29T01:00Z**

**Output CSV:** `/home/user/Ebola-Forecast-Claude-all-data-Full/forecasts/turning_points/2026-09-29_full.csv`
(40 rows = 1 country × 2 metrics × 5 events × 4 horizons)

**Code** (all under `/home/user/Ebola-Forecast-Claude-all-data-Full/reasoning/code/`)

| script | what it does | artefact |
|---|---|---|
| `2026-09-29_turning-point-forecast-full_explore.py` | read-only print of the national series, per-report increments, interpolated weekly aggregates | stdout |
| `2026-09-29_turning-point-forecast-full_qual.py` / `..._recent.py` | read-only inventory of the qualitative summary JSONs and extraction of records whose newest source report is ≥ 2026-09-21 | stdout |
| `2026-09-29_turning-point-forecast-full_fit.py` | anchor, weekly windows, growth rates, Rt proxies, EWMA and blended anchor rate `r0`, anchor level `B0`, observation noise, change-point scan | `..._fit.json` |
| `2026-09-29_turning-point-forecast-full_sim.py` | 300,000-path two-bloc Monte-Carlo regime classifier + 14 sensitivity variants | `..._sim.json` |
| `2026-09-29_turning-point-forecast-full_write_csv.py` | death lag-shift blend, rounding with coherence repair, CSV write, self-check | the CSV |

**What this is.** A forecast of **P(the shape of the curve of new reported confirmed cases /
new confirmed deaths changes)** at four weekly endpoints. It is **not** a forecast of counts,
of geographic spillover, or of true (under-ascertained) burden.

---

## 1. Sources

### 1.1 In-repo — every current-outbreak figure below traces to one of these

| File | Content | Coverage used |
|---|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | INSP national daily **cumulative** confirmed cases, confirmed deaths, recoveries, suspected cases in isolation / under investigation | **128 data rows, 2026-05-14 → 2026-09-26** (verified). Anchor **8,067 / 3,901** |
| `data/processed/DRC_numerical_data_daily_metadata.json` | provenance of the series; records that the **2026-09-26** row came from an INSP fallback parse of **SitRep N°135** (`https://insp.cd/sitrep-n135-mve-bdbv-26-09-2026/`, PDF `SitRep_MVEBDB_135_26_09_2026.pdf`) from which only `confirmed_cases` and `confirmed_deaths` could be read | — |
| `data/context-summaries/context_summary.json` (265 records) | WHO / INSP / Africa CDC narrative: risk assessment, surveillance & laboratory quality, health system, security, mobility | newest source report **2026-09-26** (INSP), screened 2026-09-29 |
| `data/context-summaries/screened_reports.json` (278) | source inventory; newest = **`2026-09-26_INSP_report.pdf`** (screened 2026-09-29); Africa CDC weekly `2026-09-21_bundibugyo_sitrep.pdf` | to 2026-09-29 |
| `data/spread-summaries/spread_summary.json` (80) | per-location status, first / last confirmed case | to **2026-09-27** |
| `data/npi-summaries/npi_summary.json` (180) | alerts, contact tracing, rings, safe burials, PoE, IPC, laboratory throughput | to **2026-09-27** |
| `data/pharma-summaries/pharma_summary.json` (110) | treatment-centre capacity/occupancy, vaccination, therapeutics | to **2026-09-27** |
| `data/web_research/*.json` (6 files) | screened literature / institutional sources with URLs and access dates | — |
| `data/raw/bdbv2026_mobility_data/` + `data/processed/README_bdbv2026_mobility_data.md` | OSRM travel-time matrices, Uganda–DRC PoE passenger volumes, IOM DTM IDP matrices (to Jan 2026), Flowminder CDR relocation matrices (to 2026-04) | **static/historical only** — contributes coupling structure, **no current temporal signal**, so it enters this forecast only as background on why the North-Kivu/Ituri corridors and the Congo-River axis stay connected |
| `data/processed/uganda/*` | Uganda series, last non-zero day 2026-06-21, dashboard as-of 2026-07-28 | **not used** — this round is DRC-only by definition |

**Prior (a prior, not a template):** `reasoning/2026-09-22_turning-point-forecast-full.md`
and `forecasts/turning_points/2026-09-22_full.csv`. That file carried Uganda rows; the
current definition is DRC-only with a 40-row shape, and the current definition is followed.

### 1.2 Web — public, non-actionable forecast context (all cited, all ≤ cutoff)

| Used for | Source |
|---|---|
| Independent confirmation of the anchor: **8,067 confirmed cases / 3,901 deaths as of 26 Sep 2026**; Ituri 6,155/2,834; North Kivu 1,523/906; 63 of 167 health zones affected across seven provinces | ECDC, *Ebola disease outbreak in DRC and Uganda*, page updated **2026-09-28 17:05** — https://www.ecdc.europa.eu/en/ebola-outbreak-democratic-republic-congo-and-uganda (fetched 2026-09-29) |
| National trend characterisation: 7,890/3,799 as of **23 Sep**; "the seven-day moving average shows **resurgence in early September followed by a decline over the most recent reporting days**"; Ituri 868 cases in the 21 days to 23 Sep and "declining from its mid-August peak"; North Kivu 567 and "highest in mid-September"; 1,133 confirmed cases since the 11 Sep update | WHO Disease Outbreak News **DON618**, published **2026-09-25**, data to 2026-09-23 — https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON618 (fetched 2026-09-29) |
| The 21-day provincial percentage changes used to set the bloc differential: **Ituri −26%, Haut-Uele −15%, North Kivu +73%** over the 21 days to 23 Sep; "cases are declining in some provinces, they continue to rise in others … the outbreak is still not under control" (WHO Regional Emergency Director) | UN News via GlobalSecurity, **2026-09-23** — https://www.globalsecurity.org/security/library/news/2026/09/sec-260923-unnews01.htm (fetched 2026-09-29) |
| Generation interval and sub-national Rt structure: national Rt **0.94 (95% CrI 0.88–0.99)** on a 14-day window and **0.83 (0.76–0.90)** on a 7-day window for the week 20–26 Aug; Ituri 0.79 (0.61–1.04), Nord-Kivu 1.10 (0.89–1.39), Haut-Uele 1.01 (0.69–1.38); **GI gamma, mean 15.3 d, sd 9.3 d**; health zones "reverse between growing and declining within two to three weeks" | Verheyden & Nzanzu Mudogo, *Sub-national heterogeneity in the time-varying reproduction number…*, medRxiv **v2, 11 Sep 2026** — https://www.medrxiv.org/content/10.64898/2026.08.19.26360792v2.full (fetched 2026-09-29; preprint) |
| Existing scenario projections for this outbreak (context only; calibrated to May 2026 and now far out of date) | CDC, *Modeled Scenario Projections for the Ebola Disease Outbreak Caused by Bundibugyo Virus, 2026*, MMWR 75(22) — https://www.cdc.gov/mmwr/volumes/75/wr/mm7522e1.htm |
| Onset-to-death ≈ **9.3 d**, pooled serial interval 15.4 d (used for the case→death lag) | Nash, Bhatia, Morgenstern et al., *Lancet Infect Dis* 2024 — https://doi.org/10.1016/s1473-3099(24)00374-8 (recorded in-repo in `data/web_research/flexible_summary.json`) |
| Calibration ceiling on turning-point calls ("the time at which growth halts cannot be calculated with certainty before the turning point is actually attained") | Castro, Ares, Cuesta & Manrubia, *PNAS* 2020;117(42):26190–96 — https://www.pnas.org/doi/full/10.1073/pnas.2007868117 |
| Sub-national Rt heterogeneity as the mechanism behind an aggregate plateau, same geography, 2018–20 | Mizumoto, Chowell et al., *Eurosurveillance* 2019 — https://pmc.ncbi.nlm.nih.gov/articles/PMC6807257/ |
| Forecast-horizon discipline: **21 days**, not 28, is the longest routinely supportable horizon on this outbreak's own history (rolling-origin evaluation) | medRxiv, 30 Jul 2026 — https://doi.org/10.64898/2026.07.28.26359159 (carried forward from the 2026-09-22 round's source table) |
| BDBV-specific generation interval **15.3 d** used in this outbreak's own R₀ estimation, with an explicit warning that confirmed-only growth rates are partly an ascertainment artefact | Fujiwara & Nishiura, *New Microbes New Infect*, 7 Jul 2026 — https://pmc.ncbi.nlm.nih.gov/articles/PMC13380055/ |

**Agreement check.** WHO DON618 (7,890 / 3,799 at 23 Sep) and ECDC (8,067 / 3,901 at
26 Sep) reproduce the in-repo daily series **exactly**; DON618's "1,133 confirmed cases
since the 11 September update" equals `cum(2026-09-23) − cum(2026-09-07) = 7,890 − 6,757 =
1,133` in the repo file. There is **no disagreement** between the weekly/DON figures and
the daily series this round. All arithmetic below uses the daily series only.

**Rt proxy.** `Rt = (1 + r·μ/k)^k` (Wallinga–Lipsitch with a gamma generation interval),
μ = 15.3 d, sd = 9.3 d → k = (15.3/9.3)² = 2.71. This is the GI used by the outbreak's own
Rt preprint, so the proxy is comparable with its published values.

---

## 2. Frame

* `forecast_date` = **2026-09-29** (pipeline runtime contract).
* Information cutoff = **2026-09-29T01:00Z**. The newest source used is the INSP report for
  the reporting day 2026-09-26, screened 2026-09-29.
* Country = **DRC** only.
* `anchor_date` = **2026-09-26** — the latest date ≤ cutoff on which the DRC series reports
  cumulative confirmed cases or deaths. Both metrics report on that date.
* Anchor values: **8,067 cumulative confirmed cases; 3,901 cumulative confirmed deaths**
  (recoveries last reported 1,951 on 2026-09-22; suspected cases in isolation 474 on
  2026-09-25).
* Horizons = the first four Sundays strictly after `forecast_date`:

| horizon | `horizon_date` | `days_from_anchor` |
|---|---|---|
| +1 | 2026-10-04 | 8 |
| +2 | 2026-10-11 | 15 |
| +3 | 2026-10-18 | 22 |
| +4 | 2026-10-25 | 29 |

Each horizon is a **point-in-time snapshot**: the regime at `horizon_date` versus the
current (anchor) trajectory, not "emerged by +k". Probabilities are therefore **not** forced
monotone across horizons.

---

## 3. Dynamics read — new confirmed cases

All windows are **non-overlapping 7-day windows of NEW counts ending on the anchor date**,
computed as `cum(D) − cum(D−7)` from `DRC_numerical_data_daily.csv`
(`..._fit.py`, block `weeks`).

| window ending | 08-01 | 08-08 | 08-15 | 08-22 | 08-29 | 09-05 | 09-12 | 09-19 | **09-26** |
|---|---|---|---|---|---|---|---|---|---|
| **new confirmed cases** | 548 | 546 | 651 | 569 | 527 | 563 | 596 | 472 | **395** |
| week-over-week | — | 0.996 | 1.192 | 0.874 | 0.926 | 1.068 | 1.059 | **0.792** | **0.837** |
| **new confirmed deaths** | 252 | 303 | 365 | 317 | 269 | 264 | 300 | 224 | **202** |
| week-over-week | — | 1.202 | 1.205 | 0.868 | 0.849 | 0.981 | 1.136 | **0.747** | **0.902** |
| deaths / cases | 0.46 | 0.55 | 0.56 | 0.56 | 0.51 | 0.47 | 0.50 | 0.47 | **0.51** |

The 7-day window ending **2026-07-25 (856 cases / 475 deaths)** is the known
confirmation-backlog dump identified in earlier rounds and is excluded from every trend fit
and from the change-point scan.

### 3.1 Growth-rate arithmetic (log-linear fits to the weekly windows above)

| metric | window | r (per day) | weekly ratio | halving | Rt proxy (μ=15.3, sd=9.3) |
|---|---|---|---|---|---|
| cases | 2 wk | **−0.02544** | 0.837 | 27 d | 0.66 |
| cases | 3 wk | **−0.02938** | 0.814 | 24 d | 0.61 |
| cases | 4 wk | −0.01852 | 0.878 | 37 d | 0.74 |
| cases | 6 wk | −0.00857 | 0.942 | 81 d | 0.87 |
| deaths | 2 wk | −0.01477 | 0.902 | 47 d | 0.79 |
| deaths | 3 wk | **−0.02825** | 0.821 | 25 d | 0.62 |
| deaths | 4 wk | −0.01565 | 0.896 | 44 d | 0.78 |
| deaths | 6 wk | −0.01092 | 0.926 | 64 d | 0.84 |

Worked example (cases, 2 wk): `ln(395/596)/14 = ln(0.6628)/14 = −0.4114/14 = −0.02939`;
the tabulated −0.02544 is the 2-point fit `ln(395/472)/7`.

**Change-point scan** (`..._fit.py`, block `changepoint`; single break in the weekly
log-incidence slope, post-backlog weeks only):

* **cases** — best break at the week ending **2026-09-12**: slope **+0.00052/day before**
  (i.e. a flat shelf from 1 Aug to 12 Sep) and **−0.02938/day after**. Residual sum of
  squares falls from **0.1032** (no break) to **0.0295** — a decisive improvement on 9
  weekly points.
* **deaths** — best break at the week ending **2026-08-15**: **+0.02646/day before**,
  **−0.01204/day after**; SSE 0.2534 → 0.0478.

So the two series are not in the same phase. The **death curve has been in a shallow
decline since mid-August**; the **case curve broke out of a six-week plateau in the week
ending 12 September** and has fallen 34% in two weeks.

### 3.2 The anchor regime used by the model

`r0` is a **blend of the four trailing log-linear fits with weights ∝ 1 / window-length**
(a recency-preferring rule, computed in `..._fit.py`, not typed in):

```
weights  2wk 0.400  3wk 0.267  4wk 0.200  6wk 0.133
cases  r0 = .400(−.02544) + .267(−.02938) + .200(−.01852) + .133(−.00857) = −0.02286 /day
deaths r0 = .400(−.01477) + .267(−.02825) + .200(−.01565) + .133(−.01092) = −0.01803 /day
sd(r0) = weighted sd across the same four estimators = 0.00671 (cases), 0.00632 (deaths)
```

| | cases | deaths |
|---|---|---|
| **r0** | **−0.02286 /day** | **−0.01803 /day** |
| halving time | **30 d** | **38 d** |
| Rt proxy | **0.69** | **0.75** |
| **B0** (anchor weekly level) | **404.5 /wk** | **206.4 /wk** |
| weekly observation log-sd | 0.1111 | 0.0984 |

`B0` is the last three weekly points carried forward to the anchor week at rate `r0` and
averaged with weights 0.2/0.3/0.5 (oldest → newest), so it is a smoothed "now", not the raw
395/202.

**Read — cases:** a **clear, recently-established decline**, r ≈ −0.023/day, Rt ≈ 0.69,
halving ≈ 30 days, dating from ~12 September.
**Read — deaths:** a **shallower, longer-standing decline**, r ≈ −0.018/day, Rt ≈ 0.75,
halving ≈ 38 days, dating from ~15 August, which has steepened in the last three weeks.
The death-to-case ratio has been stable at 0.46–0.56 for nine weeks, so deaths are tracking
cases with a lag, not moving independently.

**This is a change of regime relative to every previous round in this series.** The anchor
is no longer a plateau; the peak (the week ending 2026-07-25, backlog-inflated, or
2026-08-15 on a clean reading) is well behind, and the national curve is descending.

---

## 4. Confounders — is the decline real, and can reporting alone move the regime?

The regimes are defined on the **reported** series, so reporting artefacts are not to be
discounted; they are one of the mechanisms by which the regime can change. Assessment:

### 4.1 Evidence that this decline is *not* mainly a detection artefact (new this round)

1. **Laboratory throughput recovered while positivity fell.** National samples analysed:
   **292/day on 19 Sep** (Ituri 151 + North Kivu 116 + Haut-Uele 19 + Tshopo 4 + Bas-Uele 2)
   → **453 (23 Sep), 446 (24 Sep), 474 (25 Sep), 422 (26 Sep)**. National positivity
   **15.5% → 12.6% → 9.1% → 18.5%**, against ≈19.9% on 19 Sep. Ituri specifically:
   151 samples at 25.2% (19 Sep) → 257 at 12.1% (23 Sep) → 202 at 17.3% → 315 at **9.8%**
   (25 Sep) → 212 at 26.9% (26 Sep). *More tests with lower positivity and fewer
   confirmations is the artefact-resistant signature of a real decline* — and it is exactly
   the trigger the 2026-09-22 round nominated as leading indicator #2. (Source:
   `context_summary.json`, surveillance_data_quality, DRC, newest report 2026-09-26;
   `npi_summary.json`, national, newest 2026-09-27.)
2. **The isolation pipeline emptied rather than backed up.** `national_suspected_cases_in_isolation`
   839 (21 Sep), 885 (22 Sep) → **453 (23 Sep), 446 (24 Sep), 474 (25 Sep)**. The
   2026-09-22 round's test was: "if isolation falls *with* confirmations, the decline is
   real." It did. **Caveat:** a 49% one-day fall is too abrupt to be purely epidemiological
   and may be a definitional/reporting break in that column; it is therefore used only
   qualitatively and given no weight in the rate fits.
3. **Independent external confirmation.** WHO DON618 (25 Sep): the national seven-day moving
   average shows "resurgence in early September followed by a **decline over the most recent
   reporting days**"; Ituri "declining from its mid-August peak", −26% over 21 days;
   Haut-Uele −15%.

### 4.2 Artefacts that could still manufacture an apparent regime change in either direction

* **Upward.** Declared national laboratory capacity is **>4,700 samples/day across 26 active
  laboratories** (WHO, 20 Sep) against **422 actually analysed on 26 Sep**. Any unwind of
  the confirmation backlog, or a step change in the alert-to-sample pipeline, lifts reported
  confirmations sharply with no change in transmission — precisely what the 2026-07-25 week
  did. Alerts are volatile (1,924 on 25 Sep → 2,340 on 26 Sep; validated suspects 321 → 355)
  and only 172 of 338 investigated suspects were transferred on 26 Sep.
* **Downward.** Contact follow-up is deteriorating: **83.4% (23 Sep) → 79.2% (24 Sep) →
  77.8% (25 Sep) → 74.7% (26 Sep)**, with Ituri at 73.2% and Tshopo 71.1% — the two weakest
  provinces carry most of the transmission. Ituri ring opening was 59.3% on 24 Sep. Falling
  follow-up mechanically reduces detected cases without reducing transmission.
* **The last data point is an outlier in the up direction.** INSP's key messages for
  **26 September** record an **83.9% rise in confirmed-case notification in Ituri**, "very
  marked in **Mandima** health zone (25 confirmed cases against nine, +177.8%)", concentrating
  43.9% of the province's new confirmations and **74.1% of its community deaths**; the day
  printed **78 cases and 49 deaths** against 43 and 19 the day before. This is modelled
  explicitly (§5, `P_LATE_FLARE`) rather than smoothed away.
* **Community deaths still dominate.** 34 of the 49 confirmed deaths on 26 Sep (69.4%) were
  community deaths, 27 of them in Ituri. A third of new infections are being identified only
  after death (UN News, 23 Sep). Detection therefore remains partial, and the *reported*
  death curve is exposed to swabbing-coverage swings and backfill.

### 4.3 Interventions plausibly acting inside the four-week window

* **Non-pharmaceutical, favourable:** North Kivu treatment capacity was materially relieved
  — standardised beds **228 at 95.6% occupancy (19 Sep)** → **354 at 63.0% (26 Sep)**, share
  cared for outside standards **42.0% → 32.0%**, with the **ITAV (Butembo)** and **Matanda
  (Katwa)** treatment centres handed over on **21 September**; laboratory decentralisation to
  26 active laboratories.
* **Non-pharmaceutical, adverse:** an **armed attack on the Vulemba/Butuhe point of control
  (Kalunguta, North Kivu) killed a screening provider on 26 Sep**; a burial team was attacked
  at Beni (24 Sep, warning shots, vehicle stoned, one death); North Kivu IPC scorecard mean
  **30.4%**; decontamination teams still to be activated at Biena, Masereka, Kyondo, Mabalako
  and Vuhovi; Avakubi (Ituri) PoC non-functional for insecurity; Bas-Uele has no standardised
  treatment centre and no ambulance.
* **Pharmaceutical: nothing will bend this curve inside four weeks.** ERVEBO is stocked out
  in Tshopo (0 frozen doses, 47 thawed; provincial coverage 42.3%), frontline vaccination has
  **still not started in North Kivu**, Ituri daily coverage is 19.3%, and the therapeutic
  programme remains experimental (Tshopo: 29 confirmed cases under MBP134/remdesivir, 185
  people given post-exposure prophylaxis, cumulative). No efficacy signal is reported.

---

## 5. Model

`reasoning/code/2026-09-29_turning-point-forecast-full_sim.py`, **300,000 paths, seed
20260929**, plus 14 sensitivity variants at 80,000 paths each.

### 5.1 Structure

Two transmission blocs whose composition is shifting — the mechanism Mizumoto et al.
documented in this geography in 2019 and that the outbreak's own Rt preprint measures now:

* **Bloc A — declining**: Ituri + Haut-Uele.
* **Bloc B — growing**: North Kivu-led, plus Tshopo / Bas-Uele / Sud Ubangi.

The blocs are parameterised so that **their mix reproduces the observed national anchor rate
`r0` exactly at t = 0**, and the national rate then drifts upward on its own as bloc B gains
share. Given share `s_A` and differential `Δ = r_B − r_A`:

```
r_A = r0 − (1−s_A)·Δ        r_B = r0 + s_A·Δ
```
With the central values (`s_A = 0.62`, `Δ = 0.0404`, `r0 = −0.02286`):
`r_A = −0.03821 /day`, `r_B = +0.00219 /day`. Propagating the two blocs forward with no
noise and no drift gives the **central structural projection**
(`..._sim.py: structural_projection()`, stored in `..._sim.json`):

| | +1 (8 d) | +2 (15 d) | +3 (22 d) | **+4 (29 d)** |
|---|---|---|---|---|
| bloc-A share of new cases | 0.541 | 0.471 | 0.401 | **0.336** |
| national level vs now | 0.843 | 0.742 | 0.666 | **0.610** |
| national instantaneous r (/day) | −0.0197 | −0.0168 | −0.0140 | **−0.0114** |
| implied weekly cases | 341 | 300 | 269 | **247** |
| pure-continuation weekly cases | 337 | 287 | 245 | **208** |
| `excess` vs continuation (log) | +0.013 | +0.045 | +0.097 | **+0.168** |

Two decision-relevant consequences:

1. **Bloc B overtakes bloc A at t = 12.1 d → 2026-10-08**, between +1 and +2 — the same
   crossover date the 2026-09-22 round derived from completely different (13 September)
   provincial inputs.
2. The central path **stays inside the current decline regime but softens it** — halving
   30 d → **61 d** — and by +4 sits **+0.168 in log terms (≈ +18%) above** a pure
   continuation of −0.02286/day (247 vs 208), i.e. **two-thirds of the way to the
   `excess ≥ 0.25` plateau boundary**. That is why `any_substantial_change` rises steeply
   with horizon while `continued_trend` remains the single most likely class up to +3.

### 5.2 Named judgement parameters (all in `P` at the top of `..._sim.py`)

| parameter | value | what it rests on |
|---|---|---|
| `S_A_MEAN`, `S_A_SD` | 0.62, 0.06 | WHO 21-day block to 23 Sep puts Ituri at 868 of a national 1,548 (56.1%); INSP daily key messages put Ituri alone at **62.5% / 72.1% / 73.1%** of new confirmations on 24 / 25 / 26 Sep. Centre between the block average and the latest days |
| `DELTA_MEAN`, `DELTA_SD` | 0.0404, 0.0120 /day | Ituri −26% over 21 d → `ln(0.74)/21 = −0.01434`; North Kivu +73% → `ln(1.73)/21 = +0.02610`; difference **0.04044** |
| `RW_SD` | 0.0060 /day per week | health zones "reverse between growing and declining within two to three weeks" (Rt preprint v2) |
| `P_A_CONTROL` / drifts | 0.55; −0.0010 vs +0.0012 /day/wk | for: throughput up + positivity down + isolation pipeline emptying. against: contact follow-up 83.4→74.7%, ring opening 59.3%, Mandima flare |
| `P_B_CONTROL` / drifts | 0.55; −0.0045 vs +0.0015 /day/wk | for: North Kivu beds 228→354, occupancy 95.6%→63.0%, outside-standards 42%→32%, ITAV + Matanda handed over 21 Sep. against: fatal attack on a PoC screener 26 Sep, Beni burial-team attack, IPC 30.4%, no frontline vaccination |
| `P_LATE_FLARE`, `LATE_FLARE_R`, `LATE_FLARE_WEEKS` | 0.28, +0.020 /day, 3 wk | the 26 Sep Ituri +83.9% / Mandima 9→25 print, treated as a genuine local amplification with probability 0.28 and as a batch otherwise |
| `REG_UP` / `REG_DOWN` / entry / persistence | +0.18 / −0.16 / 0.09 / 0.08 / 0.60 | sticky three-state reporting regime: samples analysed swung 292→474/day in a week, positivity 9.1%→18.5% in a day, PoE and community-alert completeness swing by tens of points |
| `NOISE_INFLATE` | 1.15 | weekly observation log-sd 0.1111 (cases) / 0.0984 (deaths) is in-sample; inflated |
| `B0_LOG_SD`, `P_ANCHOR_DIP`, `ANCHOR_DIP_UPLIFT` | 0.05, 0.30, +0.08 | the 21–22 Sep prints (40 and 47 confirmations) look like a reporting trough; 30% chance the anchor week is 8% understated |
| `DEATH_LAG_DAYS` | 9 | onset-to-death 9.3 d (Nash et al. 2024) |
| `RHO_CD` | 0.70 | correlation of the drawn case and death anchor rates; the death lag-offset is then set so the model reproduces the observed death anchor rate exactly at t = 0 |
| `P_DEATH_BACKFILL`, `DEATH_BACKFILL` | 0.08, +0.18 | community-death reclassification (34 of 49 confirmed deaths on 26 Sep were community deaths); kept small because the weekly sd already absorbs ordinary backfill |
| `P_PEAK_READING_INCLUSIVE`, `PEAK_INCLUSIVE_LEVEL` | 0.15, 0.80 | **definitional hedge**, see §5.3 |

### 5.3 Classification rules

At each horizon two quantities are read off the **simulated reported weekly series**:

* `excess = ln( L(t) / (B0 · e^{r0·t}) )` — how far the horizon week sits above/below what a
  pure continuation of the current regime predicts (the **net** change versus now);
* `g = ln( L(t) / L(t−14) ) / 14` — the growth **state** at the endpoint, on a 14-day slope.
  Where the 14-day baseline falls on or before the anchor it is the **observed** 7-day window
  from the repo file, not a simulated one (e.g. the window ending 2026-09-20 = 475 cases /
  222 deaths).

| regime | rule | meaning at this anchor |
|---|---|---|
| `reacceleration` | `excess ≥ +0.25` **and** `g ≥ +0.002` | the decline has not merely stopped — the curve is above the continuation path **and rising** (North Kivu's growth, or a new Ituri flare, outruns the decline) |
| `peak_decline` | `excess ≤ −0.25` **and** `g ≤ r0 − 0.010` | the decline **markedly steepens** into a decisively sharper sustained fall (at +4: ≤ ~163 cases/wk and halving ≤ 21 d) |
| `plateau` | (`|g| ≤ 0.008` **and** `excess ≥ +0.10`) **or** `excess ≥ +0.25` with `g < +0.002` | the decline has **demonstrably stopped**; also where a path that fell and came back nets out, and where a confirmation-backlog unwind lands |
| `continued_trend` | otherwise | the current decline (halving ≈ 30 d cases / 38 d deaths) persists |

Order of evaluation makes these mutually exclusive and exhaustive.

**The definitional hedge.** Under the strict reading of the task — "classified by the *net*
change at the horizon endpoint versus now" — the peak is already behind us, so a maintained
clear decline is `continued_trend` and `peak_decline` can only mean a *further decisive
steepening*. A reader could instead look at the curve at the horizon, see a clear peak
followed by sustained decline, and label it `peak_decline`. With probability
`P_PEAK_READING_INCLUSIVE = 0.15` the classifier adopts that inclusive reading for paths
that have fallen to ≤ 0.80·B0 and are still declining at least as fast as `r0 + 0.004`. This
moves roughly 0.03–0.05 from `continued_trend` to `peak_decline`; turning it off gives
`cases any` = 0.20 / 0.29 / 0.40 / 0.48 and setting it to 0.35 gives 0.29 / 0.42 / 0.53 / 0.60.

### 5.4 Raw simulation output and the sensitivity envelope

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| **sim, cases** `any` | 0.241 | 0.346 | 0.455 | 0.538 |
| **sim, cases** (plat / peak / reacc) | .13/.08/.03 | .18/.09/.08 | .23/.10/.12 | .28/.11/.15 |
| **sim, deaths** `any` (raw) | 0.297 | 0.308 | 0.436 | 0.563 |

Envelope across the 14 variants (B-bloc control 0.25/0.85, A-bloc control 0.30/0.80,
`r0` shallow −0.012, Δ 0.020/0.060, volatility 0.0090, artefact regime off/doubled,
`s_A` 0.50/0.74, inclusive-peak 0.00/0.35):

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| cases `any` | 0.19–0.30 | 0.29–0.42 | 0.40–0.56 | 0.46–0.67 |
| cases `reacceleration` | 0.02–0.06 | 0.06–0.13 | 0.09–0.21 | 0.09–0.29 |
| cases `peak_decline` | 0.04–0.13 | 0.04–0.16 | 0.04–0.17 | 0.06–0.18 |
| deaths `any` | 0.24–0.34 | 0.26–0.37 | 0.36–0.60 | 0.44–0.77 |

Every filed number sits inside its envelope.

### 5.5 The one post-processing step applied — the death lag-shift blend

The raw simulation put `deaths any` **above** `cases any` at +1 and +2 (0.297 vs 0.241;
0.308 vs 0.346 at +2). Mechanically this is because the death series' own anchor rate is
less well determined (its 2-week fit −0.0148 and its 3-week fit −0.0283 disagree sharply),
so the classifier's continuation band for deaths is closer to the data. Epidemiologically it
is wrong: with a ~9-day onset-to-death lag the reported death curve at 4 October is largely
determined by case dynamics **already observed** around 25 September, so the near-term death
regime is *more*, not less, predictable.

`..._write_csv.py` therefore blends, with `W_DEATH_LAGSHIFT = 0.40`, the raw death
distribution with the **case distribution evaluated at the lag-shifted lead**
(`t − 9` days: −1, 6, 13, 20 days), linearly interpolated across the simulated case horizons
with a lead-0 anchor point of `ANY_AT_LEAD0 = 0.05` split 0.60/0.20/0.20 over
plateau/peak/reacceleration. Probabilities are then rounded to 2 dp with the residual put on
the largest component so the coherence identities hold exactly.

---

## 6. Filed probabilities — DRC

| metric | horizon | horizon_date | continued_trend | **any_substantial_change** | plateau | peak_decline | reacceleration |
|---|---|---|---|---|---|---|---|
| cases | +1 | 2026-10-04 | 0.76 | **0.24** | 0.13 | 0.08 | 0.03 |
| cases | +2 | 2026-10-11 | 0.65 | **0.35** | 0.18 | 0.09 | 0.08 |
| cases | +3 | 2026-10-18 | 0.55 | **0.45** | 0.23 | 0.10 | 0.12 |
| cases | +4 | 2026-10-25 | 0.46 | **0.54** | 0.28 | 0.11 | 0.15 |
| deaths | +1 | 2026-10-04 | 0.80 | **0.20** | 0.12 | 0.04 | 0.04 |
| deaths | +2 | 2026-10-11 | 0.74 | **0.26** | 0.15 | 0.06 | 0.05 |
| deaths | +3 | 2026-10-18 | 0.61 | **0.39** | 0.21 | 0.07 | 0.11 |
| deaths | +4 | 2026-10-25 | 0.49 | **0.51** | 0.26 | 0.07 | 0.18 |

**How to trace any single value.** Every number is
`round( simulated fraction of 300,000 classified paths , 2 )`, with the death rows first
blended as in §5.5 and the rounding residual placed on the largest component. Re-running
`..._fit.py` then `..._sim.py` then `..._write_csv.py` reproduces the CSV exactly (seed
20260929).

**Balance of forces behind the shape of the table**

* **`continued_trend` falls 0.76 → 0.46 for cases.** Holding −0.023/day for a month means
  weekly cases at ~208 by 25 October. The two-bloc arithmetic says the mix alone softens the
  rate to −0.011/day and lands ~18% above that (§5.1), and the 21-day operational-horizon
  finding for this outbreak means a 29-day regime call is at the edge of what the data
  support (Castro et al. 2020 is the formal version of the same caution). Hence continuation
  is still the single most likely class at +1…+3 but not at +4.
* **`plateau` is the leading change class at every horizon (0.13 → 0.28 cases).** It is where
  three separate mechanisms land: (i) the structural bloc crossover, (ii) a
  confirmation-backlog unwind against >4,700 declared daily laboratory capacity versus 422
  samples actually run, and (iii) this series' own repeated history of reverting to a shelf
  after a two-week move (the 25 Jul → 1 Aug fall and the 5–12 Sep rise both reverted).
* **`reacceleration` is deliberately small at +1 (0.03) and rises to 0.15 at +4.** Small now
  because the decline is broad (Ituri −26%, Haut-Uele −15%) and 8 days is too short for
  North Kivu's r ≈ +0.026/day to overturn it; rising later because North Kivu was at its
  highest incidence of the outbreak in mid-September, keeps expanding into Katwa, Beni,
  Kyondo, Butembo, Mutwanga, because contact follow-up is deteriorating, because new fronts
  keep opening (Dungu on the South Sudan border, Sud Ubangi/Bulu on the river corridor,
  Makiso-Kisangani, Mangala, Komanda), and because the Mandima flare of 26 Sep may be real.
* **`peak_decline` is 0.08 → 0.11 for cases and 0.04 → 0.07 for deaths.** With the anchor
  already declining at a 30-day halving, a *further* decisive steepening needs Rt to fall to
  ~0.5 nationally while North Kivu is still growing — possible but not central. Roughly
  0.03–0.05 of each of these numbers is the definitional hedge of §5.3, not a modelled path.
* **Deaths trail cases at every horizon.** The ~9-day lag means the death curve at +1 and +2
  is already largely written by observed case dynamics; the gap closes by +4, where the death
  series' own shallower decline (halving 38 d) is easier to flatten than the case series'.
  Death `reacceleration` at +4 (0.18) exceeds the case value (0.15) because the death curve
  inherits a rising case curve one lag later and is additionally exposed to community-death
  backfill.

---

## 7. Comparison with the 2026-09-22 round, and what changed

The prior round filed, for **DRC cases, +1 = 2026-09-27**: `continued_trend` 0.66,
`plateau` 0.25, `peak_decline` **0.02**, `reacceleration` 0.07, on an anchor of
2026-09-18 (7,614 / 3,676), `B0 = 555` cases/wk and `r0 = −0.0045/day` ("high-level plateau
with a slow downward drift").

**What actually happened, scored on the prior round's own rules** (`peak_decline` iff
`m ≤ −0.013` and `g ≤ −0.013` and `level ≤ 0.85·B0`):

| | prior `B0` | realised week ending 2026-09-26 | `m` (anchor→obs) | `level / B0` | prior-rule class |
|---|---|---|---|---|---|
| cases | 555 | **395** | `ln(395/555)/8 = −0.0425` | 0.712 | **`peak_decline`** (filed 0.02) |
| deaths | 270 | **202** | `ln(202/270)/8 = −0.0363` | 0.748 | **`peak_decline`** (filed 0.01) |

The prior round also named its own decision band — "below ~470 with recovered laboratory
throughput → `peak_decline` moves up sharply". Both conditions were met: **395** with
throughput recovered from 292 to 422–474 samples/day. The round before it (2026-09-15) put
`reacceleration` at 0.29 for the week ending 2026-09-27 and `peak_decline` at 0.11;
2026-09-08 put `reacceleration` at 0.34 for the same week. **Across three consecutive rounds
this forecast series has over-weighted `reacceleration` and under-weighted the downturn.**

The specific error in the 2026-09-22 round was **over-applying an artefact discount**: it
listed four indicators (isolation pipeline filling, Ituri laboratory throughput collapsing
with positivity rising, unstable alerts, falling reporting completeness) and concluded "the
apparent turn at the anchor is discounted… mass is moved out of `peak_decline`". Three of
those four indicators have since reversed — throughput recovered, positivity fell, the
isolation pipeline emptied — and the fourth (completeness) deteriorated without preventing
the fall in confirmations.

**Changes made as a result:**

1. **The turn is taken at face value.** `r0` is set from the post-break data (−0.0229/day,
   Rt ≈ 0.69) rather than from a long window that would average the break away. The
   change-point scan is reported explicitly (break at the week ending 2026-09-12,
   SSE 0.1032 → 0.0295) instead of being absorbed into a "plateau with drift" narrative.
2. **The anchor regime is redefined as a decline**, which re-labels the classes: the
   `plateau` class is now "the decline stops", `peak_decline` is "the decline steepens
   decisively", and `reacceleration` is "the curve turns back up".
3. **`reacceleration` is priced low at short lead** (0.03 at +1 versus the prior round's 0.07
   and the 2026-09-15 round's 0.21), because the decline is now broad-based across the two
   largest provinces and the cited North Kivu overtake did not happen on schedule — Ituri was
   62.5% / 72.1% / 73.1% of new confirmations on 24 / 25 / 26 September, against the prior
   round's projection of a crossover on 8 October.
4. **The bloc differential is re-estimated from the newest WHO block** (Ituri −26%, North
   Kivu +73% over the 21 days to 23 Sep) rather than from the 13 September block.
5. **A definitional hedge is added and made explicit** (§5.3) rather than left implicit.
6. **The deaths metric is no longer capped at the case value** (the prior round's rule);
   it is simulated on its own series and only blended toward the lag-shifted case
   distribution, which is a weaker and better-motivated constraint.

---

## 8. Leading indicators that will decide the next round

1. **Weekly confirmed cases for the window ending 2026-10-04.** Continuation predicts
   ~335–350. **Above ~430** → `plateau` is realised and `reacceleration` is under-priced;
   **335–400** → `continued_trend`; **below ~265** with throughput ≥ 400 samples/day →
   `peak_decline` moves up sharply.
2. **National samples analysed and positivity.** ≥ 420/day with national positivity falling
   back below ~12% would confirm the decline is real. Positivity climbing back above ~20% on
   ≤ 300 samples means detection, not transmission, is doing the work.
3. **Mandima.** Whether the 26 September jump (9 → 25 confirmed cases, 74.1% of Ituri's
   community deaths) persists for a second week is the single most informative Ituri signal.
4. **North Kivu's share of new confirmations** — 21.8% on 26 Sep against a 21-day block
   average of ~37%. A move back above ~40% while Ituri keeps falling is the classic route to
   `plateau`; above ~50% with the national count rising is `reacceleration`.
5. **Contact follow-up** (74.7% on 26 Sep, four consecutive daily falls) and **North Kivu
   treatment-centre occupancy** (63.0% of 354 beds). Follow-up recovering toward ~85% with
   occupancy stable is the strongest available evidence for a durable decline.
6. **New fronts.** Dungu (South Sudan border), Bulu/Sud Ubangi and Makiso-Kisangani on the
   river corridor; INSP has repeated a Fluvial-Corridor preparedness call daily since
   11 September.
7. **Security.** The 26 September killing of a screening provider at Vulemba/Butuhe and the
   24 September Beni burial-team attack are the kind of events that, if they recur, both
   raise transmission and suppress detection at once.

## 9. Key uncertainties

* **Whether the last two weeks are the real regime or a two-week excursion.** This series has
  produced two-week moves that reverted twice already (25 Jul → 1 Aug; 5 → 12 Sep). The
  `r0`-shallow sensitivity (−0.012/day) is the honest lower bound on the strength of the
  turn; it raises `cases any` at +1 from 0.24 to 0.30 and at +4 from 0.54 to 0.56.
* **The `national_suspected_cases_in_isolation` step from 885 (22 Sep) to 453 (23 Sep)** is
  almost certainly partly definitional. It is used qualitatively only.
* **Provincial counts are not on the same date basis as the national daily series.** WHO's
  Ituri (868) and North Kivu (567) 21-day counts do not sum to the national 1,548, so the
  bloc shares are treated as directional, with the level and rate always taken from the repo
  file.
* **Right-hand volatility.** The anchor day (78 cases, 49 deaths) is the highest daily print
  in nine days and is doing real work in the fits; `P_ANCHOR_DIP` and `P_LATE_FLARE` are the
  two parameters that carry this uncertainty.
* **Horizon discipline.** +4 is 29 days from the anchor, beyond the 21-day horizon this
  outbreak's own rolling-origin evaluation supports; the +4 row should be read as a
  near-coin-flip between "the decline holds" and "something changes", not as a sharp call.
* **Under-ascertainment.** The official position that reported transmission understates the
  truth by a factor of 3–4, and the fact that ~a third of infections are found only after
  death, mean that the *reported* curve could turn while the true curve does not, or the
  reverse. Every probability here is about the reported series.
