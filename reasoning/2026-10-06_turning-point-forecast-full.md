# Turning-point / regime-probability forecast — 2026 Bundibugyo virus disease outbreak
## DR Congo · `forecast_date` = **2026-10-06** · information cutoff **2026-10-06T00:00:00Z**

**Output CSV:** `/home/user/Ebola-Forecast-Claude-all-data-Full/forecasts/turning_points/2026-10-06_full.csv`
(40 rows = 1 country × 2 metrics × 5 events × 4 horizons)

**What this is.** A forecast of **P(the shape of the curve of new reported confirmed cases /
new confirmed deaths changes)** at four weekly endpoints. It is **not** a forecast of counts,
of geographic spillover, or of true (under-ascertained) burden.

**Code** — all under `/home/user/Ebola-Forecast-Claude-all-data-Full/reasoning/code/`,
prefix `2026-10-06_turning-point-forecast-full_`:

| script | what it does | artefact |
|---|---|---|
| `..._explore.py` | read-only print of the national series, per-report increments, 7-day rolling sums, and an inventory of the qualitative summary JSONs | stdout |
| `..._qual.py` | read-only extraction of the **tail** (newest narrative) of every summary record whose newest underlying report is ≥ a cut date | stdout |
| `..._fit.py` | anchor, horizons, weekly windows, NB log-linear growth fits over five trailing windows, random-effects `r0`, `B0`, weekly observation noise, change-point scan, laboratory throughput/positivity and provincial bloc series parsed out of the in-repo summaries | `..._fit.json` |
| `..._backtest.py` | rolling-origin backtest of the *classifier* on this outbreak's own history; `variants` mode compares `B0` estimators and horizon statistics | `..._backtest.json` |
| `..._model.py` | 300,000-path Monte-Carlo two-bloc regime model + 16 sensitivity variants at 80,000 paths | `..._sim.json` |
| `..._write_csv.py` | 2-dp rounding with exact coherence repair, CSV write, self-check | the CSV |

Re-running `..._fit.py` → `..._model.py` → `..._write_csv.py` reproduces the CSV exactly
(seed 20261006).

---

## 1. Sources

### 1.1 In-repo — every current-outbreak figure below traces to one of these

| File | Content | Coverage used |
|---|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | INSP national daily **cumulative** confirmed cases, confirmed deaths, recoveries, suspected cases in isolation / under investigation | **134 data rows, 2026-05-14 → 2026-10-02** (verified in `..._fit.py`). Anchor **8,442 / 4,080** |
| `data/processed/DRC_numerical_data_daily_metadata.json` | provenance: the cases and deaths columns are pulled from `INRB-UMIE/BDBV2026-Data` (`insp_sitrep__national_cumulative_confirmed_{cases,deaths}__daily.csv`), both with `latest_date` **2026-10-02**, `latest_value` **8442 / 4080**; an INSP fallback parse of SitRep **N°141** (`https://insp.cd/sitrep-n141-mve-bdbv-01-10-2026/`) covers the 2026-10-01 row | — |
| `data/npi-summaries/npi_summary.json` (182 records) | alerts, contact tracing, rings, safe burials, points of entry, IPC, **daily national and provincial laboratory samples analysed and positives 13 Sep → 2 Oct** | newest underlying report **2026-10-03** |
| `data/spread-summaries/spread_summary.json` (81) | per-location status, provincial daily new confirmed cases and deaths, affected/active health zones | to **2026-10-03** |
| `data/context-summaries/context_summary.json` (271) | WHO / INSP / Africa CDC narrative: risk assessment, surveillance and data quality, health system, security, mobility | newest report **2026-10-02** |
| `data/pharma-summaries/pharma_summary.json` (116) | treatment-centre capacity/occupancy, vaccination, therapeutics | to **2026-10-03** |
| `data/{context,spread,npi,pharma}-summaries/screened_reports.json` | source inventory; newest screened items `2026-10-01_n141_INSP_report.pdf` (screened 2026-10-05) and Africa CDC `2026-10-02_bundibugyo_sitrep.pdf` (screened 2026-10-06) | to cutoff |
| `data/web_research/*.json` (6 files) | screened literature / news / institutional sources with URLs and access dates; used for acceptance, response-effectiveness and reporting-discrepancy context | to **2026-09-28** |
| `data/raw/bdbv2026_mobility_data/` + `data/processed/README_bdbv2026_mobility_data.md` | OSRM travel-time matrices, Uganda–DRC point-of-entry passenger volumes, IOM DTM IDP matrices (to Jan 2026), Flowminder CDR relocation matrices (to 2026-04) | **static/historical only** — no current temporal signal, so it enters only as background on why the Ituri–North-Kivu corridor and the Congo-River axis stay coupled (it is the structural reason bloc B keeps acquiring new health zones) |
| `data/processed/uganda/*` | Uganda series | **not used** — this round is DRC-only by definition |

**Prior (a prior, not a template):** `reasoning/2026-09-29_turning-point-forecast-full.md`
and `forecasts/turning_points/2026-09-29_full.csv`. Scored in §8. No `prior_forecasts/`
mount exists in this checkout, so the comparison is made against the in-repo prior.

### 1.2 Web — public, non-actionable forecast context (all cited, all published ≤ cutoff)

| Used for | Source |
|---|---|
| Independent confirmation of the anchor: **8,442 confirmed cases / 4,080 deaths as of 2 October 2026**; Ituri 6,370/2,933 across 28 of 36 health zones; North Kivu 1,657/979 across 17 of 34; "64 of 167 health zones are currently affected across the seven provinces"; 2,213 recovered; contact follow-up 73.1% | ECDC, *Ebola disease outbreak in DRC and Uganda*, page last updated **2026-10-05 16:30** — https://www.ecdc.europa.eu/en/ebola-outbreak-democratic-republic-congo-and-uganda (fetched 2026-10-06) |
| National trend characterisation and the 21-day provincial block: 7,890/3,799 as of 23 Sep; the seven-day moving average shows "resurgence in early September followed by a decline over the most recent reporting days"; Ituri "declining from its mid-August peak"; 63 health zones in seven provinces | WHO Disease Outbreak News **DON618**, published **2026-09-25**, data to 2026-09-23 — https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON618 |
| Provincial divergence used to set the bloc differential: Ituri **−25.8%**, North Kivu **+72.7%** over consecutive 21-day periods to 22 Sep; national 21-day totals 1,719 → 1,633; WHO DG "In the most affected parts of the Ituri province, transmission is going down"; Van Kerkhove "cautiously optimistic … far from over … Looking at trends takes time" | Healio, *Expert urges caution despite 'encouraging signs' in Ebola outbreak*, **2026-09-23** — https://www.healio.com/news/infectious-disease/20260923/expert-urges-caution-despite-encouraging-signs-in-ebola-outbreak |
| Independent statement that **North Kivu is rising** at the end of September: 8,116/3,924 as of 27 Sep, "an increase of 343 confirmed cases and 165 deaths since the last report", "an increase in the number of new cases has been reported in North Kivu"; WHO risk "very high in the DRC" | UK Health Security Agency / GOV.UK, *Outbreaks under monitoring: week 39 (week ending 27 September 2026)*, updated **2026-10-01** — https://www.gov.uk/government/publications/outbreaks-under-monitoring-in-2026/outbreaks-under-monitoring-week-39-week-ending-27-september-2026 |
| The official claim that the turning point is behind: Health Minister Roger Kamba, "**The peak is behind us**", "We have started to see a stabilisation in the number of cases in North Kivu as well"; government spokesperson: "the 17th Ebola outbreak is under control, and the peak was reached at the beginning of the third week of August 2026"; no new case for ≥3 weeks in **19 of the 63** affected health zones. **WHO publicly contradicts it**: "the disease is still not under control" and calls for a scale-up | SABC News, **2026-10-03** — https://www.sabcnews.com/sabcnews/drc-health-minister-says-worst-of-ebola-is-over/ ; corroborated by Channel Africa and report.az (same statement, 3–4 Oct 2026) |
| Generation interval and sub-national Rt structure: GI **gamma, mean 15.3 d, sd 9.3 d** (WHO Ebola Response Team serial interval used as a proxy); national Rt **0.94 (95% CrI 0.88–0.99)** on a 14-day window and **0.83 (0.76–0.90)** on 7 days for 20–26 Aug; Ituri 0.79 (0.61–1.04), Nord-Kivu 1.10 (0.89–1.39), Haut-Uele 1.01 (0.69–1.38); "zone-level transmission intensity can reverse direction within [two to three weeks]" | Verheyden & Nzanzu Mudogo, *Sub-national heterogeneity in the time-varying reproduction number…*, medRxiv **v2, data to 26 Aug 2026** — https://www.medrxiv.org/content/10.64898/2026.08.19.26360792v2.full (preprint) |
| Earlier independent Rt ≈ **0.9** for the week ending 23 Aug — the first week-on-week fall of the outbreak | WHO AFRO weekly external situation report 15, via https://www.afro.who.int/countries/democratic-republic-of-congo/publication/ebola-bundibugyo-virus-disease-outbreak-democratic-republic-congo-uganda-weekly-external-situation (accessed 2026-10-06) |
| Onset-to-death ≈ **9.3 d** (case→death lag) | Nash, Bhatia, Morgenstern et al., *Lancet Infect Dis* 2024 — https://doi.org/10.1016/s1473-3099(24)00374-8 (also recorded in-repo in `data/web_research/flexible_summary.json`) |
| Forecast-horizon discipline: **21 days**, not 28, is the longest routinely supportable horizon on this outbreak's own history (rolling-origin evaluation) | *How Predictable Was the 2026 Bundibugyo Virus Disease Outbreak?*, medRxiv, 30 Jul 2026 — https://doi.org/10.64898/2026.07.28.26359159 |
| Calibration ceiling on turning-point calls ("the time at which growth halts cannot be calculated with certainty before the turning point is actually attained") | Castro, Ares, Cuesta & Manrubia, *PNAS* 2020;117(42):26190–96 — https://www.pnas.org/doi/full/10.1073/pnas.2007868117 |
| Sub-national Rt heterogeneity as the mechanism behind an aggregate plateau, same geography, 2018–20 | Mizumoto, Chowell et al., *Eurosurveillance* 2019 — https://pmc.ncbi.nlm.nih.gov/articles/PMC6807257/ |
| Existing scenario projections for this outbreak (context only; calibrated to May 2026, long out of date) | CDC, *Modeled Scenario Projections…*, MMWR 75(22) — https://www.cdc.gov/mmwr/volumes/75/wr/mm7522e1.htm |
| An independent public model of this outbreak, noted as **stale** (data cutoff 2026-09-06) and therefore not used numerically | epiforecasts, *Estimating the current size of the 2026 DRC Bundibugyo virus outbreak* — https://epiforecasts.io/BVDOutbreakSize/v1/analysis (fetched 2026-10-06) |

**Agreement check.** ECDC (updated 2026-10-05) reproduces the in-repo daily series **exactly**
for both metrics at 2026-10-02 (8,442 / 4,080) and its provincial figures match the in-repo
spread summaries (Ituri 6,370/2,933; North Kivu 1,657/979; 64 of 167 health zones after
Alimbongo was added on 2 Oct). The UKHSA week-39 page reproduces the 2026-09-27 row
(8,116 / 3,924) exactly. One **disagreement to flag**: general web search results circulating
on 5–6 Oct quote "8,463 confirmed cases" against the same 4,080 deaths; that is a later
reporting day than the repo series covers and is **not used** — every count in this document
is `DRC_numerical_data_daily.csv`. The DRC government statement of 3–4 Oct quotes
8,300 / 4,018, which is the repo's **2026-09-30** row, i.e. the statement was made on
four-day-old data. No WHO/weekly figure is mixed with the daily series anywhere below.

**Rt proxy.** `Rt = (1 + r·μ/k)^k` (Wallinga–Lipsitch, gamma generation interval), with
μ = 15.3 d, sd = 9.3 d ⇒ `k = (15.3/9.3)² = 2.7066`. This is the GI used by this outbreak's
own Rt preprint, so the proxy is comparable with its published values. It is a **proxy for
comparability only**; nothing in the forecast depends on it.

---

## 2. Frame

* `forecast_date` = **2026-10-06** (pipeline runtime contract; a Tuesday).
* Information cutoff = **2026-10-06T00:00:00Z**. Newest source used: INSP reporting day
  2026-10-02 (SitRep N°141), screened 2026-10-05/06.
* Country = **DRC** only.
* `anchor_date` = **2026-10-02** — the latest date ≤ cutoff on which the DRC series reports
  cumulative confirmed cases or deaths. Derived in `..._fit.py` as
  `max(max(C), max(D))` over the file, **not** taken from the task message. Both metrics
  report on that date.
* Anchor values: **8,442 cumulative confirmed cases; 4,080 cumulative confirmed deaths**
  (recoveries 2,213; suspected cases in isolation 846; the suspected-case and
  under-investigation columns have been empty since early August).
* Horizons = the first four Sundays strictly after `forecast_date`, computed in `..._fit.py`:

| horizon | `horizon_date` | `days_from_anchor` |
|---|---|---|
| +1 | 2026-10-11 | 9 |
| +2 | 2026-10-18 | 16 |
| +3 | 2026-10-25 | 23 |
| +4 | 2026-11-01 | 30 |

Each horizon is a **point-in-time snapshot** — the regime at `horizon_date` versus the
current (anchor) trajectory, not "emerged by +k". Probabilities are therefore **not** forced
monotone across horizons, and in this round they are close to flat (§7).

---

## 3. Dynamics read

### 3.1 Weekly windows

Non-overlapping 7-day windows of **new** counts ending on the anchor date, computed as
`cum(D) − cum(D−7)` from `DRC_numerical_data_daily.csv` (`..._fit.py`, block `weekly`).
Reporting is complete daily from 2026-08-06 (only 2026-08-05 is missing; a reporting gap is
spread evenly across the days it covers).

| week ending | 08-07 | 08-14 | 08-21 | 08-28 | 09-04 | 09-11 | 09-18 | 09-25 | **10-02** |
|---|---|---|---|---|---|---|---|---|---|
| **new confirmed cases** | 535 | 634 | 615 | 487 | 577 | 591 | 501 | 375 | **453** |
| week-over-week | 0.893 | 1.185 | 0.970 | 0.792 | 1.185 | 1.024 | 0.848 | 0.749 | **1.208** |
| **new confirmed deaths** | 295 | 356 | 334 | 256 | 272 | 303 | 239 | 176 | **228** |
| week-over-week | 1.105 | 1.207 | 0.938 | 0.766 | 1.063 | 1.114 | 0.789 | 0.736 | **1.295** |
| deaths / cases | 0.551 | 0.561 | 0.543 | 0.526 | 0.471 | 0.513 | 0.477 | 0.469 | **0.503** |

The **daily 7-day rolling sum** shows the shape plainly: it fell from 475 (20 Sep) to a
trough of **375 (25 Sep)** and has climbed back on every one of the last six reporting days —
383, 398, 404, 410, 430, **453**. Deaths did the same: 222 (20 Sep) → **176 (25 Sep)** →
192, 195, 203, 219, 209, **228**.

### 3.2 Growth-rate arithmetic

Two-point rates on the weekly windows above (cases):

```
2 wk  ln(453/501)/14 = ln(0.90419)/14 = -0.100716/14 = -0.00719 /day
3 wk  ln(453/591)/21 = ln(0.76649)/21 = -0.265917/21 = -0.01266 /day
4 wk  ln(453/577)/28 = ln(0.78510)/28 = -0.241983/28 = -0.00864 /day
6 wk  ln(453/615)/42 = ln(0.73659)/42 = -0.305697/42 = -0.00728 /day
8 wk  ln(453/535)/56 = ln(0.84673)/56 = -0.166374/56 = -0.00297 /day
last 7 d  ln(453/375)/7 = ln(1.20800)/7 = +0.188934/7 = +0.02699 /day
```

The **filed anchor rate is not a two-point rate.** `..._fit.py` fits a negative-binomial
log-linear model (`log μ = a + r·t`, plus day-of-week effects for windows ≥ 21 d) to the
**daily** new counts over five trailing windows, and combines them by a DerSimonian–Laird
random-effects meta-analysis:

| metric | window | r (/day) | se | weekly ratio | NB dispersion k |
|---|---|---|---|---|---|
| cases | 14 d | **+0.02096** | 0.01220 | 1.158 | 57.2 |
| cases | 21 d | −0.00776 | 0.00626 | 0.947 | 84.4 |
| cases | 28 d | −0.01592 | 0.00380 | 0.895 | 94.3 |
| cases | 42 d | −0.00738 | 0.00226 | 0.950 | 64.3 |
| cases | 56 d | −0.00790 | 0.00149 | 0.946 | 55.3 |
| **cases combined** | — | **−0.00832** | **0.00242** (τ = 0.00379) | **0.943** | — |
| deaths | 14 d | +0.02129 | 0.01744 | 1.161 | 29.0 |
| deaths | 21 d | −0.00378 | 0.00828 | 0.974 | 64.4 |
| deaths | 28 d | −0.01705 | 0.00497 | 0.887 | 75.6 |
| deaths | 42 d | −0.00831 | 0.00279 | 0.943 | 58.1 |
| deaths | 56 d | −0.01074 | 0.00174 | 0.928 | 58.4 |
| **deaths combined** | — | **−0.00996** | **0.00227** (τ = 0.00293) | **0.932** | — |

| | cases | deaths |
|---|---|---|
| **r0** | **−0.00832 /day** | **−0.00996 /day** |
| halving time `ln2/|r0|` | **83 d** | **70 d** |
| Rt proxy `(1+5.6529·r)^2.7066` | **0.88** | **0.85** |
| **B0** (smoothed anchor weekly level) | **415.0 /wk** | **198.2 /wk** |
| weekly observation log-sd (in-sample, 8 points) | 0.1249 | 0.1390 |

`B0` arithmetic (equal-weighted geometric mean of the last three weekly totals carried
forward to the anchor at `r0`; the equal-weight 3-week variant minimised the rolling-origin
dispersion of `m − r0` at **every** horizon in `..._backtest.py variants`, which is why it is
used rather than the prior round's 0.2/0.3/0.5 recency tilt):

```
cases   exp([ (ln501 - .00832·14) + (ln375 - .00832·7) + ln453 ] / 3)
      = exp([6.10013 + 5.86869 + 6.11589]/3) = exp(6.028237) = 415.0
deaths  exp([ (ln239 - .00996·14) + (ln176 - .00996·7) + ln228 ] / 3)
      = exp([5.33702 + 5.10076 + 5.42935]/3) = exp(5.288977) = 198.2
```

**Change-point scan** (single break in the weekly log-incidence slope, 9 weekly points,
`..._fit.py`, block `changepoint`):

* **cases** — best break at the week ending **2026-09-18**: −0.00205/day before,
  −0.00719/day after. SSE falls only **0.1260 → 0.0944** — a *weak* improvement on 9 points.
* **deaths** — best break at the week ending **2026-08-21**: +0.00887/day before,
  −0.01033/day after. SSE **0.1504 → 0.1250** — also weak.

**There is no decisive break in the last two months.** A single slope of about **−0.008/day
for cases and −0.010/day for deaths describes the whole post-mid-August stretch**, and the
week-to-week scatter about it (log-sd 0.125 / 0.139) is large enough to generate the
apparent "sharp decline" of 19–25 September and the apparent "rebound" of 26 Sep–2 Oct
without any change in the underlying rate.

**Read — cases:** a **slow, steady decline** that has been running since the mid-August
peak: r ≈ −0.0083/day, weekly ratio 0.94, Rt proxy 0.88, halving ≈ 83 days. The curve is
**much closer to a high-level plateau than to a clear decline**, and the last six reporting
days have been rising.
**Read — deaths:** the same shape one lag later, slightly steeper: r ≈ −0.0100/day,
Rt proxy 0.85, halving ≈ 70 days. The deaths/cases ratio has sat in **0.469–0.561 for nine
weeks** (0.503 in the anchor week), so deaths are tracking cases with a lag, not moving
independently. The death metric is therefore modelled as a lagged multiple of the case
**level** (§6.1), not as an independent series.

**Independent corroboration of the level, not of a turn.** WHO AFRO put Rt ≈ 0.9 for the
week ending 23 Aug; the Rt preprint put national Rt at 0.94 (14-day window) for 20–26 Aug.
Both sit on top of the 0.88 proxy implied by the anchor rate here, six weeks later. The
reproduction number has been parked just below 1 for about seven weeks. **That is the single
most important fact in this forecast: a curve sitting at Rt ≈ 0.9 needs only a small push in
either direction to change regime, and it is sitting one small push away from flat.**

### 3.3 The sub-national split, from in-repo provincial laboratory positives

`..._fit.py` parses the per-province daily positives out of the national laboratory record in
`npi_summary.json` (these reproduce the national daily increments exactly: 2 Oct = Ituri 28 +
North Kivu 33 + Haut-Uélé 3 + Tshopo 2 = **66** = `8442 − 8376`).

| 7-day window | bloc A (Ituri + Haut-Uélé + Tshopo) | bloc B (North Kivu + Bas-Uélé + Sud Ubangi) | bloc-A share |
|---|---|---|---|
| ending 2026-09-18 (6 days of data) | 281 → **46.8/day** | 119 → **19.8/day** | 0.70 |
| ending 2026-09-25 | 237 → 33.9/day | 120 → 17.1/day | 0.664 |
| **ending 2026-10-02** | **301 → 43.0/day** | **152 → 21.7/day** | **0.664** |

```
r_A = ln(43.000/46.833)/14 = ln(0.91816)/14 = -0.00610 /day
r_B = ln(21.714/19.833)/14 = ln(1.09485)/14 = +0.00647 /day
Δ   = r_B - r_A                                = +0.01257 /day
```

Bloc A (the epicentre) is now **barely declining**; bloc B (North-Kivu-led) is **growing**.
The 21-day block WHO published for the period to 22 September implied a much wider gap
(Ituri −25.8% ⇒ `ln(0.742)/21 = −0.01420`; North Kivu +72.7% ⇒ `ln(1.727)/21 = +0.02602`;
Δ = 0.0402). The gap has **narrowed**, because Ituri stopped falling, not because North Kivu
stopped rising. The model centres Δ at **0.016**, between the newer, narrower in-repo
estimate and the older WHO block (§6.2).

Corroborating detail from the in-repo summaries: Ituri's share of the day's new confirmations
was 72.1% / 73.1% on 25–26 Sep but **60.4% / 56.6% / 64.5% / 42.4%** on 29 Sep – 2 Oct;
North Kivu added a **new health zone (Alimbongo, 4 confirmed cases including 2 deaths) on
2 October**, taking it to 17 of 34; and North Kivu's own laboratory positivity hit **28.4%**
on 2 Oct, its highest of the period.

---

## 4. Confounders — can reporting alone move the regime?

The regimes are defined on the **reported** series, so reporting artefacts are not discounted;
they are one of the mechanisms by which the regime can change, and each is priced below.

### 4.1 Laboratory throughput and positivity — the artefact-resistant test

Daily national samples analysed / positives / positivity, all from `npi_summary.json`:

| | 22 Sep | 23 | 24 | 25 | 26 | 27 | 28 | 29 | 30 | 1 Oct | **2 Oct** |
|---|---|---|---|---|---|---|---|---|---|---|---|
| samples | 328 | 453 | 446 | 474 | 422 | 270 | 380 | 328 | 474 | 452 | **323** |
| positives | 47 | 70 | 56 | 43 | 78 | 49 | 55 | 53 | 76 | 76 | **66** |
| positivity | 14.0% | 15.5% | 12.6% | **9.1%** | 18.5% | 18.1% | 14.5% | 16.2% | 16.0% | 16.8% | **20.4%** |

Weekly: the window ending **2026-10-02** ran **2,649 samples at 17.1% positivity**; the four
days with data in the window ending 25 Sep ran 1,701 at 12.7%; summing the provincial lines
for 13–19 Sep gives 2,634 at 17.9%.

**This reverses the 2026-09-29 round's central finding.** That round read "more tests, lower
positivity, fewer confirmations" on 23–25 September as the artefact-resistant signature of a
real decline. On the full fortnight the pattern does not hold: throughput is flat at
~380/day and positivity is back to ~17–20%, i.e. **the same share of tested people are
positive now as three weeks ago**. The 25 September print (474 samples, 9.1% positivity,
Ituri 315 samples at 9.8% against its usual 17–25%) now looks like a one-day surge of
low-yield testing, not a drop in prevalence. The 19–25 September trough was a
**composition/throughput artefact**, and the subsequent "rebound" is the artefact unwinding.

### 4.2 Artefacts that could manufacture a regime change in either direction

* **Upward — a backlog unwind is the most available artefact.** Declared national capacity is
  **>4,700 samples/day across 26 active laboratories** (WHO, 20 Sep) against **323–474
  actually analysed**. Alert verification **collapsed to 57.9% on 30 September** — 1,132 of
  2,688 alerts left unverified, the lowest share of the series — then recovered to 99.6% the
  next day and 99.9% on 2 Oct. Alert volume itself swings by tens of per cent day to day
  (1,898 → 2,806 on 22 Sep, +47.8%). Any of these unwinding lifts confirmations sharply with
  no change in transmission. This is why the sticky artefact regime in §6.2 is **asymmetric**
  (`P_ENTER_UP` 0.10/week vs `P_ENTER_DOWN` 0.07/week, `REG_UP` +0.18 vs `REG_DOWN` −0.13).
* **Downward — contact follow-up is deteriorating and erratic.** National follow-up: 82.0%
  (28 Sep) → 78.7% (29) → 80.6% (30) → 81.3% (1 Oct) → **73.1% (2 Oct)**, against a stated
  required threshold of 95%. On 2 Oct **North Kivu stood at 60.2%** (8,793 of 14,595) — two
  in five contacts unseen in the province with the highest case fatality. INSP's own
  comparators do not reconcile (the 2 Oct report quotes 73.1% as *both* the day's and the
  previous day's rate, while the key messages say "73,1 vs 80,3%" and the 1 Oct report
  published 81.3%). Point-of-entry reporting completeness fell to 93.9% on 2 Oct with North
  Kivu at 81.0%. Haut-Uélé's entire alert table was recorded as zero on 29 September while
  the province still reported four confirmed cases.
* **The denominator is moving.** Contacts under follow-up: 30,751 (29 Sep) → 32,363 (30) →
  31,092 (1 Oct) → 32,654 (2 Oct). Pillar reporting into the national SitRep is incomplete
  (2 Oct: the security pillar section is empty; Ituri community-engagement completeness
  covers 9 of 28 affected health zones; 2 of 7 provincial divisions reported safeguarding).
  Africa CDC has had to **carry forward** the active-health-zone count (56 in six provinces,
  from report N°138 of 29 Sep) because N°136 and N°140 omitted it, and N°141 omitted the
  infected-health-worker total entirely.
* **Death ascertainment is dominated by post-mortem detection.** On 2 October **22 of the 38
  confirmed deaths (57.9%) were community deaths found by post-mortem swab**, and 115 of the
  405 validated suspected cases (28.4%) were validated among the dead; 106 of Ituri's 389
  community alerts concerned deaths. The reported death curve is therefore directly exposed
  to swabbing-coverage swings and to backfill — priced as `P_DEATH_BACKFILL` and the
  deaths/cases ratio random walk in §6.2.

### 4.3 Interventions plausibly acting inside the four-week window

* **Favourable, non-pharmaceutical.** North Kivu treatment capacity was materially relieved
  through late September (standardised beds 228 at 95.6% occupancy on 19 Sep → 354 at 63.0%
  on 26 Sep; share cared for outside standards 42% → 32%), with **ITAV (Butembo)** and
  **Matanda (Katwa)** handed over on 21 September and the Musienene ETC under construction;
  on **2 October the local security council validated construction of an ETC at Mangina
  (Mabalako)**. Laboratory decentralisation to 26 active laboratories. A revised 180-day,
  **US$1.3 billion** multisectoral response plan was launched in Kinshasa (late Sep).
  19 of 63 affected health zones have had no case for ≥3 weeks; Biena reported 13
  consecutive case-free days; Logo (Mahagi) has none after 15 recoveries.
* **Adverse, non-pharmaceutical.** A ruling-party federal official was **beaten to death and
  his house burned in Butembo on 28 September, hours after a radio broadcast urging Ebola
  awareness**; a fatal clash occurred at a Beni burial on 24 September; a screening provider
  was killed at the Vulemba/Butuhe point of control on 26 September. A **responder-pay strike
  suspended community engagement, psychosocial and relay work in Beni** in late September.
  The health-workforce shortage is reported as the binding constraint on running treatment
  centres; funding shortfalls are degrading supplies and laboratory capacity. Bas-Uélé's
  chlorine stock is 25 kg with diesel out of stock.
* **Pharmaceutical: nothing will bend this curve inside four weeks.** Frontline Ervebo
  vaccination launched at the Ituri epicentre on 19 September (the provincial governor took
  the first dose), but **INSP states on every day from 27 September to 2 October that the
  Ituri target population "remains to be redefined" so no reliable coverage rate can be
  calculated**; cumulative doses in the epicentre were 536 (26 Sep) → 817 (30 Sep), and the
  1 Oct and 2 Oct SitReps report no vaccination figures for Ituri at all. Health-worker
  acceptance is described as obligation rather than choice. No efficacy signal is reported
  for any therapeutic. **No pharmaceutical effect is included in the model.**
* **The official narrative itself is a risk factor.** The Health Minister declared on
  3–4 October that "the peak is behind us" and the outbreak is "under control", on four-day-old
  data (8,300/4,018 = the repo's 30 Sep row), while WHO simultaneously said the disease "is
  still not under control". A declared victory at Rt ≈ 0.9 with contact follow-up at 73% is a
  recognised precursor of relaxation; it is one of the reasons `P_B_IMPROVE` is set **below**
  0.5 (§6.2).

---

## 5. Classification — what each regime means at *this* anchor

The horizon statistic is the **net average growth of the reported 7-day incidence from the
anchor to the horizon**:

```
m(t) = ln( L(t) / B0 ) / t          t = days_from_anchor
```

This is exactly the task's "net change at the horizon endpoint versus now", and it has the
property the task asks for: **a path that rises then falls back (or vice-versa) nets to
m ≈ 0 and is classified `plateau`.**

Classes are the **nearest-archetype (midpoint) partition** of `m` over four archetype growth
rates, so the partition is mutually exclusive and exhaustive by construction:

| archetype | rate | justification |
|---|---|---|
| `continued_trend` | `r0` (−0.00832 cases, −0.00996 deaths) | the measured current regime |
| `plateau` | **0.000** | "incidence has levelled off relative to now" |
| `peak_decline` | `r0 − PEAK_DROP`, **PEAK_DROP = 0.021/day** | 0.021/day is the change in `r` corresponding to **ΔRt ≈ −0.30** under the GI used by this outbreak's own Rt preprint (`dRt/dr ≈ μ(1+rμ/k)^{k−1} ≈ 14.1`). For cases that archetype is −0.0293/day = halving 24 d — a decisively steeper, sustained fall |
| `reacceleration` | **+0.0165/day** | doubling 42 d; ΔRt ≈ +0.35 from `r0` — "growth rises markedly" |

Boundaries are the midpoints, giving these bands and the weekly counts they translate into
(`B0` = 415 cases / 198.2 deaths):

**cases** — `peak_decline` ≤ −0.01882 < `continued_trend` ≤ −0.00416 < `plateau` < +0.00825 ≤ `reacceleration`

| | +1 (9 d) | +2 (16 d) | +3 (23 d) | +4 (30 d) |
|---|---|---|---|---|
| `peak_decline` if weekly cases ≤ | **350** | **307** | **269** | **236** |
| `continued_trend` band | 350–400 | 307–388 | 269–377 | 236–366 |
| `plateau` band | 400–447 | 388–474 | 377–502 | 366–532 |
| `reacceleration` if ≥ | **447** | **474** | **502** | **532** |

**deaths** — `peak_decline` ≤ −0.02046 < `continued_trend` ≤ −0.00498 < `plateau` < +0.00825 ≤ `reacceleration`

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| `peak_decline` if weekly deaths ≤ | **165** | **143** | **124** | **107** |
| `continued_trend` band | 165–189 | 143–183 | 124–177 | 107–171 |
| `plateau` band | 189–213 | 183–226 | 177–240 | 171–254 |
| `reacceleration` if ≥ | **213** | **226** | **240** | **254** |

**The asymmetry is the story of this round.** Because `r0` is only −0.0083/day, the boundary
to `plateau` is just **0.0042/day** away from the current regime while the boundary to
`peak_decline` is **0.0105/day** away. The curve has to do very little to count as having
levelled off, and a great deal to count as having turned decisively down. The anchor week
itself (453) already sits inside the `plateau` band for +1. That is not a modelling choice —
it is what a curve sitting at Rt ≈ 0.88 looks like.

**Sensitivity on the classifier.** The main alternative — "`continued_trend` = `|m − r0| ≤
0.0085`", i.e. a symmetric band at ΔRt ≈ 0.12 — gives `cases any` = 0.49 / 0.42 / 0.41 / 0.40
instead of 0.56 / 0.52 / 0.52 / 0.52, and is reported in the envelope (§7.2). It is the
single most consequential judgement in this document.

---

## 6. Model

`reasoning/code/2026-10-06_turning-point-forecast-full_model.py`, **300,000 paths, seed
20261006**, daily time step, plus 16 sensitivity variants at 80,000 paths.

### 6.1 Structure

Two transmission blocs whose composition shifts — the mechanism Mizumoto et al. documented
in this geography in 2019 and that this outbreak's own Rt preprint measures now:

* **Bloc A** = Ituri + Haut-Uélé + Tshopo (66.4% of the anchor week, barely declining).
* **Bloc B** = North Kivu + Bas-Uélé + Sud Ubangi (33.6%, growing).

The blocs are parameterised so their mix reproduces the observed national anchor rate exactly
at t = 0: given share `s_A` and differential `Δ`, `r_A = r0 − (1−s_A)Δ` and `r_B = r0 + s_A Δ`.
With the central values (`s_A` = 0.664, `Δ` = 0.016, `r0` = −0.00832) that is
`r_A = −0.01370`, `r_B = +0.00231`. Each bloc's rate then evolves with a drift (improving or
deteriorating response) and a random walk; bloc B can additionally be hit by a new-front flare.
A sticky three-state reporting-artefact regime multiplies the national level, an anchor
catch-up term unwinds the 19–25 September trough/rebound, and the classification is applied
to that latent curve.

Propagating the central values forward with no noise gives the **structural projection**:
bloc B overtakes bloc A at **t ≈ 45 d (mid-November)** — *outside* this window, unlike the
prior two rounds which both put the crossover inside it — and the national instantaneous rate
softens from −0.0083/day to about −0.0069/day by +4. The mix effect alone is therefore worth
only about **+0.0014/day** of net drift toward `plateau` over 30 days. It is a real push but
a small one; most of the probability mass comes from uncertainty, not from the mix.

**Deaths are modelled on the case *level*, lagged.** `D(t) = κ · C(t − 9) · R(t)`, where the
9-day lag is the onset-to-death interval (Nash et al. 2024), `κ` is calibrated per path so
that the death growth rate at t = 0 equals the measured `r0_deaths` exactly, and `R(t)` is a
random walk in the log deaths/cases ratio. For `t ≤ 9` the lagged case level is the
pre-anchor extrapolation, so the near-term death regime is **already largely written by
observed case dynamics** — which is why `deaths` is more predictable than `cases` at +2…+4
without any post-hoc blending (the prior round had to impose this by hand; here it falls out
of the structure). A level lag is used rather than the prior round's rate lag because a rate
lag damps the inheritance twice and made death `reacceleration` implausibly close to zero.

### 6.2 Named judgement parameters (all in `P` at the top of `..._model.py`)

| parameter | value | what it rests on |
|---|---|---|
| `R0_SD_INFLATE` | **1.4** | the five trailing-window fits span **0.037/day** for cases (+0.0210 at 14 d to −0.0159 at 28 d), far more than their individual SEs. `sqrt(se² + τ²)` = 0.0045 understates how unsure we are about "the current rate"; inflated to **0.0063** (cases) / **0.0052** (deaths). Over-confidence in a short-window `r0` is exactly how the 2026-09-29 round went wrong |
| `B0_WEIGHTS` | equal over 3 weeks | chosen by the rolling-origin variant study, not by taste: equal weights minimised `sd(m − r0)` at **every** horizon (cases +9 d 0.0220 vs 0.0232 for 0.5/0.3/0.2 and 0.0287 for a 4-week mean) |
| `S_A_MEAN`, `S_A_SD` | 0.664, 0.050 | measured: bloc A 301 of 453 confirmations in the anchor week |
| `DELTA_MEAN`, `DELTA_SD` | **0.016**, 0.011 | in-repo 14-day provincial estimate **0.01257**; WHO's 21-day block to 22 Sep implied **0.0402**. Centred just above the newer, narrower estimate |
| `RW_SD` | 0.0055 /day-rate per week | scaled to the rolling-origin estimate of genuine 30-day regime drift (σ_r ≈ 0.0053/day over the whole outbreak, ≈ 0.001/day over the stable post-15-Aug stretch) and to the Rt preprint's "zones reverse within two to three weeks" |
| `P_A_IMPROVE` / drifts | 0.55; −0.0012 vs +0.0010 /day-rate/wk | **for:** Ituri down 25.8% over 21 days to 22 Sep, 19 of 63 health zones case-free ≥3 weeks, Rwampara/Logo/Biena local extinctions, treatment capacity in place. **against:** Ituri has stopped falling (bloc A r = −0.0061/day), Ituri contact follow-up 82.9%, no measurable vaccination coverage in the epicentre |
| `P_B_IMPROVE` / drifts | **0.45**; −0.0035 vs +0.0020 /day-rate/wk | set **below** 0.5. **for:** beds 228→354, occupancy 95.6%→63.0%, ITAV + Matanda handed over 21 Sep, Mangina ETC validated 2 Oct. **against:** North Kivu contact follow-up **60.2%** on 2 Oct, positivity **28.4%**, a new health zone (Alimbongo) on 2 Oct, the Butembo killing of 28 Sep, the Beni responder-pay strike, case fatality 59.1% signalling late detection, and a government declaring the outbreak "under control" |
| `P_FLARE`, `FLARE_R`, `FLARE_WEEKS` | 0.28, +0.020 /day, 3 wk | a new front opening on bloc B: Alimbongo was exactly this on 2 Oct; INSP has repeated a Fluvial-Corridor/Sud-Ubangi preparedness call daily, and cross-border surveillance with South Sudan (Dungu) is a standing recommendation |
| `REG_UP` / `REG_DOWN` / entry / persistence | **+0.18 / −0.13**, 0.10 / 0.07 per week, 0.55 | sticky three-state reporting regime, deliberately asymmetric: >4,700 declared daily capacity against 323–474 run, and 1,132 alerts unverified on 30 Sep, make an upward unwind more available than a downward one |
| `P_ANCHOR_CATCHUP`, `ANCHOR_CATCHUP`, unwind | 0.35, +0.07 log, 10 d | the rolling 7-day sum fell to 375 (25 Sep) and rebounded to 453 (2 Oct) while alert verification went 57.9% → 99.6% → 99.9%. With probability 0.35 the anchor week contains a 7% catch-up component that unwinds over 10 days |
| `SIGMA_W`, `W_PERSIST` | 0.22, **0.05** | `SIGMA_W` is the log-sd of a 7-day reported total about its latent value (backtest decomposition: 0.17 post-15-Aug, 0.29 whole-outbreak, in-sample residual 0.125). `W_PERSIST` is the share of that **variance** carried into the classification: a single week's print landing off-trend and reverting is **not** a change in the dynamics, and the artefacts that really do bend the curve are modelled explicitly above. Sensitivity 0.00 / 0.20 / 0.45 |
| `B0_LOG_SD_CLASS` | 0.035 | residual uncertainty about *where "now" is* after the 3-week smoothing. The path starts at the perturbed level and is scored against the filed `B0`, so it is symmetric and unbiased |
| `DEATH_LAG`, `W_LAG` | 9 d, 1.00 | onset-to-death 9.3 d (Nash et al. 2024); deaths follow the lagged case level one-for-one, with all independent movement carried by the ratio terms |
| `RATIO_RW_SD`, `RATIO_DRIFT_SD` | 0.050 /wk, 0.0015 /day | the weekly deaths/cases ratio over the last 8 weeks (.561 .543 .526 .471 .513 .477 .469 .503) has log-sd 0.066; roughly half is week-level noise already modelled, the rest is treated as drift. The drift term prices post-mortem swabbing coverage as a policy variable |
| `RHO_CD` | 0.75 | correlation of the drawn case and death anchor rates |
| `P_DEATH_BACKFILL`, `DEATH_BACKFILL` | 0.12, +0.15 | community-death reclassification; 57.9% of the 2 Oct confirmed deaths were post-mortem community detections |

### 6.3 Empirical calibration — the rolling-origin backtest

`..._backtest.py` re-estimates `r0` at every past anchor from 2026-07-09 with exactly the
live method, then looks up what actually happened at +9/+16/+23/+30 days and classifies it
with the same rule. Results (cases):

| | +9 d | +16 d | +23 d | +30 d |
|---|---|---|---|---|
| `sd(m − r0)`, all 56 anchors | 0.0376 | 0.0216 | 0.0121 | 0.0123 |
| `sd(m − r0)`, 19 anchors from 15 Aug | 0.0232 | 0.0131 | 0.0066 | 0.0067 |
| realised class, 19 anchors from 15 Aug | cont 0.10 / plat 0.21 / peak 0.42 / reacc 0.26 | cont 0.37 / plat 0.47 | cont 0.95 | cont 0.90 |

Two things follow, and both shape the filed numbers.

1. **`sd(m − r0)` *falls* with horizon**, because the week-level reporting noise enters `m`
   as `σ_w/t`. Decomposing `Var(m − r0) = σ_r² + 1.333·σ_w²/t²` on the post-15-Aug sample
   gives `σ_w ≈ 0.171` and `σ_r ≈ 0.001/day`; on the whole outbreak (which contains the
   growth→decline transition and the 22–25 July backlog dump) it gives `σ_w ≈ 0.29` and
   `σ_r ≈ 0.0053/day`, and reproduces the +30 d value to three decimals (0.0124 predicted vs
   0.0123 observed). **Essentially all of the short-horizon movement in this series is
   reporting noise, and the genuine 30-day regime drift is of order 0.005/day.** The model
   is set to `σ_r(30) ≈ 0.007/day` — deliberately above the post-August estimate, because
   19 overlapping anchors spanning 19 days are at most two independent observations and it
   would be reckless to assume that exceptional stability forward.
2. **The realised +23/+30 d class was `continued_trend` 90–95% of the time.** That is a real
   signal about how persistent this curve's rate is, and it is why `continued_trend` stays
   the single largest class at every horizon below, even though `any_substantial_change` is
   high.

---

## 7. Filed probabilities — DRC

| metric | horizon | horizon_date | days | continued_trend | **any_substantial_change** | plateau | peak_decline | reacceleration |
|---|---|---|---|---|---|---|---|---|
| cases | +1 | 2026-10-11 | 9 | 0.44 | **0.56** | 0.27 | 0.18 | 0.11 |
| cases | +2 | 2026-10-18 | 16 | 0.48 | **0.52** | 0.32 | 0.11 | 0.09 |
| cases | +3 | 2026-10-25 | 23 | 0.48 | **0.52** | 0.35 | 0.09 | 0.08 |
| cases | +4 | 2026-11-01 | 30 | 0.48 | **0.52** | 0.35 | 0.09 | 0.08 |
| deaths | +1 | 2026-10-11 | 9 | 0.44 | **0.56** | 0.25 | 0.22 | 0.09 |
| deaths | +2 | 2026-10-18 | 16 | 0.53 | **0.47** | 0.30 | 0.12 | 0.05 |
| deaths | +3 | 2026-10-25 | 23 | 0.56 | **0.44** | 0.32 | 0.08 | 0.04 |
| deaths | +4 | 2026-11-01 | 30 | 0.55 | **0.45** | 0.34 | 0.07 | 0.04 |

**How to trace any single value.** Each number is
`round( simulated fraction of 300,000 classified paths, 2 )`. `..._write_csv.py` rounds the
three change components, places the rounding residual on the largest of them, sets
`any_substantial_change` to their sum and `continued_trend` to `1 − any`, so both identities
hold **exactly** at 2 dp. Raw simulation output before rounding:

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| cases cont / plat / peak / reacc | .439/.271/.182/.108 | .479/.321/.114/.086 | .478/.344/.094/.085 | .477/.349/.092/.082 |
| deaths cont / plat / peak / reacc | .445/.245/.222/.088 | .534/.295/.120/.051 | .561/.323/.080/.037 | .554/.343/.065/.037 |

Simulated weekly counts (5th / 50th / 95th percentile), for reference and for the leading
indicators — **these are not the forecast**, the probabilities are:

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| weekly confirmed cases | 323 / 386 / 473 | 286 / 373 / 498 | 250 / 362 / 536 | 216 / 348 / 575 |
| weekly confirmed deaths | 149 / 180 / 222 | 133 / 172 / 227 | 118 / 164 / 232 | 104 / 158 / 245 |

### 7.1 Balance of forces behind the shape of the table

* **`continued_trend` is the largest single class at every horizon (0.44–0.56) but never a
  majority for cases.** Holding −0.0083/day for a month means ~366 cases/week by 1 November.
  The backtest says this curve's rate has been strikingly persistent (90–95% `continued_trend`
  at +23/+30 d over the last seven weeks), which supports it; the two-bloc arithmetic, the
  asymmetry of the bands, and the 21-day operational-horizon finding for this outbreak
  (Castro et al. 2020 is the formal version of the same caution) hold it below 0.5 for cases.
* **`plateau` is the leading change class at every horizon and rises with horizon
  (0.27 → 0.35 cases).** Three mechanisms land there: (i) the anchor regime is already within
  0.0042/day of flat, so very little has to happen; (ii) the bloc crossover softens the
  national rate from −0.0083 to −0.0069/day by +4 as North Kivu gains share; (iii) a
  confirmation-backlog unwind against >4,700 declared daily laboratory capacity versus
  323–474 actually run. Mechanism (i) alone would justify a large `plateau`: the anchor week
  (453) already sits inside the +1 `plateau` band (400–447 — in fact just above it).
* **`peak_decline` is high at +1 (0.18 cases / 0.22 deaths) and falls to 0.09 / 0.07.** This
  is the one place where short-horizon reporting variation dominates: a fall to ≤350
  cases/week by 11 October is a 23% drop from the anchor week, which this series produced as
  recently as 19–25 September. The anchor catch-up term (`P` = 0.35) pushes the +1 mean down
  as the 26 Sep–2 Oct rebound unwinds. By +4 a `peak_decline` call needs ≤236 cases/week —
  Rt down to ~0.72 nationally while North Kivu is still growing and contact follow-up is at
  73% — which is possible but not central.
* **`reacceleration` is 0.11 → 0.08 for cases and 0.09 → 0.04 for deaths.** It needs ≥447
  cases/week at +1 (the anchor week was 453, so a *flat* curve clears it) but ≥532 at +4, a
  return to mid-September levels (the week ending 12 Sep ran 591). The upside routes are North Kivu (r = +0.0065/day and
  rising, Alimbongo added 2 Oct, positivity 28.4%, follow-up 60.2%), a new front on the
  Fluvial Corridor, a backlog unwind, and relaxation following the "under control"
  declaration. It is priced higher than the prior round at +1 (0.11 vs 0.03) and lower at +4
  (0.08 vs 0.15), because the thing that has actually changed since 29 September is that the
  near-term level stopped falling, not that the medium-term outlook got worse.
* **Why the probabilities are nearly flat across horizons rather than rising.** Two effects
  almost exactly cancel. Week-level reporting variation enters `m` as `σ_w/t` and so *shrinks*
  with horizon (0.0067/day at +1, 0.0020/day at +4); genuine regime drift accumulates as
  `√t` and *grows* (0.0036 → 0.0066/day). The horizons are therefore not ordered by
  uncertainty, and the task explicitly does not require monotonicity. What does change with
  horizon is the **composition**: at +1 the change mass is split between a fall-back
  (`peak_decline` 0.18) and a flattening (`plateau` 0.27); by +4 it is overwhelmingly a
  flattening (0.35 of 0.52).
* **Deaths trail cases from +2 onward.** With a 9-day onset-to-death lag, the death curve at
  +2…+4 is partly written by case dynamics already observed, so its net 30-day change is
  anchored by 9 days of known history and is mechanically harder to move: `deaths any` is
  0.47 / 0.44 / 0.45 against `cases any` 0.52. At +1 they are equal (0.56), because there the
  death series' own week-level noise (log-sd 0.139 vs 0.125) and post-mortem-swab
  ascertainment dominate.

### 7.2 Sensitivity envelope (16 variants, 80,000 paths each)

Varied: `W_PERSIST` 0.00 / 0.45; `r0` ±0.004; `Δ` 0.008 / 0.030; `RW_SD` 0.0025 / 0.0075;
artefact regime off / doubled; `P_B_IMPROVE` 0.25 / 0.70; anchor catch-up off / 0.60 at 0.12;
`P_FLARE` 0.45; and the alternative symmetric "substantial-band" classifier.

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| cases `any_substantial_change` | 0.49–0.72 | 0.42–0.61 | 0.41–0.60 | 0.40–0.60 |
| cases `plateau` | 0.19–0.32 | 0.22–0.36 | 0.23–0.38 | 0.24–0.39 |
| cases `peak_decline` | 0.12–0.32 | 0.08–0.20 | 0.07–0.14 | 0.06–0.13 |
| cases `reacceleration` | 0.06–0.21 | 0.04–0.16 | 0.04–0.16 | 0.04–0.16 |
| deaths `any_substantial_change` | 0.50–0.71 | 0.38–0.57 | 0.32–0.53 | 0.32–0.54 |

Every filed number sits inside its envelope. The widest single lever is the classifier
definition (the symmetric band gives cases `any` = 0.49/0.42/0.41/0.40); the next is
`W_PERSIST` (0.45 gives 0.72/0.61/0.57/0.55, 0.00 gives 0.52/0.51/0.52/0.52); the next is
`r0` itself (+0.004 gives 0.62/0.60/0.60/0.60, −0.004 gives 0.51/0.45/0.45/0.45).

---

## 8. Comparison with the 2026-09-29 round, and what changed

The prior round filed, on an anchor of **2026-09-26 (8,067 / 3,901)** with `B0` = 404.5
cases/wk, `r0` = **−0.02286/day** (halving 30 d, Rt proxy 0.69) and the same for deaths at
−0.01803/day:

| metric | +1 (2026-10-04) | +2 | +3 | +4 |
|---|---|---|---|---|
| cases `continued_trend` / `any` | 0.76 / **0.24** | 0.65 / 0.35 | 0.55 / 0.45 | 0.46 / 0.54 |
| cases plat / peak / reacc | .13 / .08 / **.03** | .18/.09/.08 | .23/.10/.12 | .28/.11/.15 |
| deaths `continued_trend` / `any` | 0.80 / **0.20** | 0.74 / 0.26 | 0.61 / 0.39 | 0.49 / 0.51 |

**What actually happened.** The +1 horizon (2026-10-04) is beyond the series, which ends
2026-10-02, so the round is scored at the latest observable date, **t = 6 days from its own
anchor**:

| | prior `B0` | prior `r0` | continuation at t=6 | **realised week ending 2026-10-02** | prior-rule class | this round's class |
|---|---|---|---|---|---|---|
| cases | 404.5 | −0.02286 | `404.5·e^(−0.1372)` = 352.7 | **453** | `excess = ln(453/352.7) = +0.2503 ≥ +0.25`, `g = ln(453/501)/14 = −0.0072` ⇒ **`plateau`** (filed **0.13**) | `m = ln(453/404.5)/6 = +0.01887` ⇒ **`reacceleration`** (filed **0.03**) |
| deaths | 206.4 | −0.01803 | `206.4·e^(−0.1082)` = 185.2 | **228** | `excess = +0.2079 ≥ +0.10`, `|g| = 0.0034 ≤ 0.008` ⇒ **`plateau`** (filed **0.12**) | **`reacceleration`** (filed **0.04**) |

The prior round's own leading indicator #1 said "weekly confirmed cases **above ~430** →
`plateau` is realised and `reacceleration` is under-priced". The realised figure was **453**.
Its indicator #2 ("≥420 samples/day with positivity falling back below ~12% would confirm the
decline is real") resolved the *other* way: throughput held at ~380/day and positivity went
back **up** to 16–20%.

**Across four consecutive rounds this forecast series has now mis-called the +1 horizon
twice in opposite directions** — 2026-09-15 and 2026-09-08 over-weighted `reacceleration`
(0.29 and 0.34), then 2026-09-22 and 2026-09-29 over-weighted the downturn. The common error
is the same each time: **taking a two-week excursion in a noisy weekly series as a change of
regime.**

**The specific error on 29 September** was setting `r0` from the post-break data alone
(−0.0229/day from a change-point whose SSE improvement was declared "decisive" on 9 weekly
points), on the strength of three artefact-resistance arguments that have since failed:
throughput did not stay up *with* positivity down (positivity returned to 17–20% at flat
throughput, §4.1); the isolation-pipeline column that appeared to empty (885 → 453) was a
definitional break and has since printed 759–885 again; and the WHO/ECDC "decline over the
most recent reporting days" referred to the same 19–25 September trough that has since
reverted.

**Changes made as a result:**

1. **`r0` is estimated from five trailing windows and combined by random effects**, not read
   off the shortest window or off a change-point. The combined value is −0.0083/day, a third
   of the prior round's −0.0229. The change-point scan is still run and is now reported as
   **weak** (SSE 0.1260 → 0.0944 on 9 points) rather than decisive.
2. **The anchor-rate uncertainty is explicitly inflated** (`R0_SD_INFLATE` = 1.4) because the
   five window fits span 0.037/day — far more than their SEs. The prior round's `sd(r0)` was
   0.0067 around a point estimate that was wrong by ~0.015.
3. **The `B0` estimator was chosen by backtest, not by taste.** Equal weights over three
   weeks beat the prior round's 0.2/0.3/0.5 recency tilt at every horizon.
4. **A rolling-origin backtest of the classifier was added** and is now the empirical anchor
   for the volatility parameters and for the honest statement that nearly all short-horizon
   movement in this series is reporting noise.
5. **The classification was rebuilt on a single interpretable statistic** (`m`, the net
   average growth from anchor to horizon) with archetype-midpoint boundaries tied to stated
   ΔRt values, replacing the prior round's two-statistic `excess`/`g` rule plus a 0.15
   "definitional hedge" that moved 0.03–0.05 of mass by hand. There is no hand-moved mass in
   this round.
6. **Deaths are coupled to the lagged case *level*, not the lagged case *rate*,** which
   removes the prior round's need for a post-hoc `W_DEATH_LAGSHIFT = 0.40` blend. The
   deaths-trail-cases structure now falls out of the model.
7. **The artefact regime was made asymmetric upward** (`REG_UP` +0.18 at 0.10/week vs
   `REG_DOWN` −0.13 at 0.07/week) on the strength of the 30 September verification collapse
   (57.9% of 2,688 alerts verified) and the capacity headroom.
8. **`reacceleration` at +1 was raised** from 0.03 to 0.11 and `continued_trend` at +1 cut
   from 0.76 to 0.44 — the direct correction for the realised outcome.

---

## 9. Leading indicators that will decide the next round

1. **Weekly confirmed cases for the window ending 2026-10-11.** Continuation predicts
   **350–400**. **Above ~447** (the anchor week printed 453) → `reacceleration` is realised and the North Kivu takeover is
   running ahead of schedule; **400–447** → `plateau`; **below ~350** → `peak_decline`, and
   the 19–25 September trough was real after all. The same bands for deaths: **165–189**
   continuation, **≥213** reacceleration, **≤165** peak_decline.
2. **National positivity at stable throughput.** The decisive test, and the one the prior
   round got wrong. Positivity **falling below ~12% while ≥400 samples/day are run** is the
   artefact-resistant signature of a real decline. Positivity **holding ≥18–20%** (it was
   20.4% on 2 Oct) says the apparent decline is detection, not transmission.
3. **North Kivu's share of new confirmations and its positivity.** The province supplied
   33 of 66 confirmations on 2 October (50%) against a bloc-B anchor share of 33.6%, at
   **28.4% positivity** — its highest of the period. A second week above ~45% share would
   move `reacceleration` up sharply.
4. **North Kivu contact follow-up (60.2% on 2 October).** Recovery toward ~80% with
   treatment-centre occupancy stable is the strongest available evidence for a durable
   decline; a second week near 60% is the clearest route to a flare.
5. **New health zones.** Alimbongo (2 Oct) was the first in several days. Two or more new
   zones in a week, especially on the Fluvial Corridor (Sud Ubangi, Makiso-Kisangani,
   Mangala) or toward South Sudan (Dungu), is the structural route to `reacceleration`.
6. **Alert verification.** The 30 September collapse to 57.9% left 1,132 alerts unverified.
   If those re-enter the pipeline, expect an upward step in confirmations with no change in
   transmission — a `plateau`-or-above reading for reporting reasons alone.
7. **Whether the "under control" declaration is followed by de-escalation.** The 3–4 October
   ministerial statement, against WHO's explicit contradiction, is the kind of event that
   precedes funding and staffing relaxation at Rt ≈ 0.9. Watch the responder-pay disputes
   (Beni) and the health-workforce shortage reported as the binding constraint.
8. **Death ascertainment mix.** The post-mortem-swab share of confirmed deaths (57.9% on
   2 Oct) is the single most movable component of the death curve. A fall in that share
   with stable cases would depress reported deaths independently of transmission.

---

## 10. Key uncertainties

* **Where "now" is.** The last three weekly totals are 501, 375, 453. `B0` = 415 treats the
  375 as partly artefact and the 453 as partly rebound. If the 375 week was *real* and the
  453 is a catch-up, the true level is ~400 and `peak_decline` is under-priced; if the 375
  was a testing-composition artefact (the 25 September print ran 474 samples at 9.1%
  positivity, with Ituri at 9.8% against its usual 17–25%) and the 453 is the truth, the
  level is ~440 and `plateau`/`reacceleration` are under-priced. `B0_LOG_SD_CLASS` = 0.035
  prices this symmetrically; the evidence in §4.1 leans toward the second reading.
* **Whether `r0` is a transmission rate or an ascertainment rate.** Contact follow-up at 73%
  nationally and 60% in North Kivu, 57.9% of deaths found only post-mortem, and a third of
  infections identified at death mean the confirmed-case curve is a partial window. Fujiwara
  & Nishiura's warning that confirmed-only growth rates are partly an ascertainment artefact
  applies directly. A deteriorating detection system produces a falling reported curve with a
  flat epidemic — indistinguishable here except through positivity.
* **The horizon exceeds what this outbreak supports.** The rolling-origin evaluation of this
  outbreak's own forecasts put the routinely supportable horizon at **21 days**; +4 is 30 days
  from the anchor. Castro et al. (2020) make the general point that the time at which growth
  halts cannot be pinned down before it happens. The +4 row should be read as a scenario
  weighting, not a measurement.
* **The classifier definition is the largest single lever.** Because `r0` is only
  −0.0083/day, the `continued_trend`/`plateau` boundary sits 0.0042/day away and small
  changes in where it is drawn move 0.06–0.12 of probability. §5 and §7.2 state the
  alternative explicitly.
* **The backtest sample is thin where it matters.** The 19 post-15-August anchors span
  19 days and are at most two independent observations at +30 days, so the 90–95%
  `continued_trend` hit rate there is suggestive, not decisive. The model deliberately
  assumes more forward regime drift (σ_r(30) ≈ 0.007/day) than that sample implies.
* **Security and access are the tail that is not in any series.** The Butembo killing
  (28 Sep), the Beni burial clash (24 Sep) and the Vulemba/Butuhe screener killing (26 Sep)
  raise transmission and suppress detection at the same time, which moves the reported curve
  ambiguously. The flare and artefact terms cover this only crudely.
