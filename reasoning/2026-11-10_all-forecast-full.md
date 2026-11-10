# 2026 Bundibugyo virus disease, DR Congo — combined five-deliverable forecast
### forecast_date 2026-11-10 · information cutoff 2026-11-10T00:00Z · anchor 2026-11-07

One pass, one shared frame, five CSVs. Every number in the CSVs is produced by code under
`reasoning/code/2026-11-10_all-forecast-full_*`; nothing is typed in by hand.

| deliverable | path | rows |
|---|---|---|
| 3.1 Numbers | `forecasts/all/numbers/2026-11-10_full.csv` | 16 |
| 3.2 Turning points | `forecasts/all/turning_points/2026-11-10_full.csv` | 40 |
| 3.3 Spillover | `forecasts/all/spread/2026-11-10_full.csv` | 80 |
| 3.4 Underreporting | `forecasts/all/underreporting/2026-11-10_full.csv` | 6 |
| 3.5 Late reporting | `forecasts/all/future_underreporting/2026-11-10_full.csv` | 18 |

**Code (all under `reasoning/code/`, prefix `2026-11-10_all-forecast-full_`)**

| script | what it does | output |
|---|---|---|
| `_explore.py` | first read of the series; gap/null audit, weekly table, slopes, isolation column | stdout |
| `_score_prior.py` | scores the **six** previous rounds against the realised series | `_score_prior.json` |
| `_calibration.py` | turns that score into this round's growth correction | `_calibration.json` |
| `_fit.py` | shared frame, day-of-week factors, NB log-linear trend windows, weights | `_fit.json` |
| `_model.py` | joint Monte-Carlo predictive model → Numbers **and** Turning points | `_draws.json` |
| `_underreporting.py` | 3.4 nowcast and 3.5 backfill from one delay/ascertainment model | `_underreporting.json` |
| `_spread.py` | 3.3 neighbour hazard model | `_spread.json` |
| `_benchmarks.py` | independent benchmarks for the +4 week | `_benchmarks.json` |
| `_sensitivity.py` | re-runs the model moving one judgment call at a time | `_sensitivity.json` |
| `_write_csv.py` | writes the five CSVs from those JSONs | the 5 CSVs |
| `_coherence.py` | the Step-4 reconciliation arithmetic | `_coherence.json` |
| `_validate.py` | structural and coherence self-check on the written CSVs | stdout (§11) |

> **Two environment notes.** (i) `scripts/bdbv2026_validate_all.py` is hard-wired to the
> 2026-07-28 round (its own `FORECAST_DATE`/anchor, a two-country spec with 12- and 36-row
> underreporting files, Kenya rather than Uganda in the neighbour list). It does not apply
> here, so the equivalent check for this round's spec is `_validate.py`; its output is §11.
> (ii) **scipy is not installed** in this container, and `numpy` lives only under
> `python3.13` (`/usr/local/lib/python3.13/dist-packages`), not under the default
> `python3`. Every script here is run with `python3.13`. Two functions that earlier rounds
> took from scipy are implemented in numpy and unit-tested: `gammaln` in `_fit.py` (via
> `math.lgamma`), and the regularised lower incomplete gamma `gammainc_P` in
> `_underreporting.py` (series for x < a+1, Lentz continued fraction otherwise), checked
> against the closed forms P(1,x)=1−e^−x and P(2,x)=1−(1+x)e^−x at eight points;
> max |error| **7.8 × 10⁻¹⁶**, printed on every run.

---

## 1. Sources

### 1.1 Current-outbreak counts — in-repo only

* **`data/processed/DRC_numerical_data_daily.csv`** — the reference national series.
  169 dated rows 2026-05-14 → **2026-11-07**; 167 carry a case value and 167 a death value.
  **Anchor 2026-11-07: 10 920 confirmed cases, 5 323 confirmed deaths**, 2 940 recovered,
  1 010 suspected cases in isolation. `anchor_date` is the latest date ≤ cutoff on which
  the series reports either cumulative confirmed cases or deaths; here both are reported on
  2026-11-07 (a Saturday). The pipeline contract's stated anchor of 2026-11-07 is confirmed
  against the file; there is no disagreement.
  * **Gap/null audit, computed by `_fit.py` from the file, not hard-coded.** Nine calendar
    days carry **no row at all**: 2026-05-15, 05-16, 06-12, 06-26, 06-28, 07-16, 07-28,
    07-29 and **2026-11-02**. Two rows exist but are **blank for both metrics**:
    2026-10-07 and 2026-10-08. (The 2026-10-30 deaths null that the previous round had to
    work around has since been filled at 5 058, so cases and deaths share one observation
    grid again.)
  * **The 2026-11-02 gap is handled explicitly as an exposure interval, never interpolated.**
    The 11-01 → 11-03 increment is therefore a **2-day** interval of +136 cases and
    +72 deaths (68.0 and 36.0 per day, squarely in line with 11-01's 65 cases and 11-04's
    73). Every trend window, day-of-week factor and rate in `_fit.py` indexes on the
    interval's day-of-week **exposure**, so the gap lengthens one interval and changes
    nothing else. As a cross-check only, INSP's SitRep N°173 for 3 November reports 62 new
    confirmed cases and 34 confirmed deaths *on that day alone*, which implies 74 cases and
    38 deaths for 2 November and a 2 November cumulative of 10 606 / 5 164 — consistent
    with the surrounding days. That reconstruction is **not** used as a count; the in-repo
    series is.
* **`data/processed/DRC_numerical_data_daily_metadata.json`** — provenance of the series.
* **`data/processed/uganda/numerical_data_uganda_cases.csv`** and
  `…_numerical_values.csv` — Uganda's cases in this outbreak: **20 cumulative confirmed
  (15 imported, 5 local), 2 deaths**, series 2026-05-15 → 2026-07-28, **no new confirmed
  case after 2026-06-21**. Used only in 3.3.
* **`data/spread-summaries/spread_summary.json`** (93 geography records, report dates to
  2026-11-08) — the DRC national record reproduces INSP SitReps **N°171 and N°173–N°177**
  (data of 1 and 3–7 November) day by day: daily new confirmations by province, the
  community-vs-treatment-centre split of confirmed deaths, samples analysed and positivity,
  and the cumulative national line. It is the source of the province split in §3.3, the
  community-death share in §7.1, the positivity/testing read in §3.2 and the new-country
  list in §6.
* **`data/context-summaries/context_summary.json`** (365 records, to 2026-11-08),
  **`data/npi-summaries/npi_summary.json`** (230), **`data/pharma-summaries/pharma_summary.json`**
  (171) — daily INSP, WHO and Africa CDC operational detail: contact follow-up by province,
  point-of-entry completeness and alert yield, safe-burial and post-mortem-swab performance,
  the strikes and security incidents, the vaccination and trial state.
* **`data/web_research/`** — `flexible_summary.json` (322), `other_findings_summary.json`
  (102), `effectiveness_summary.json` (130), `acceptance_summary.json` (171); the screened
  source lists run to 2026-11-02, so nothing in them is new since the previous round.
* **`data/raw/bdbv2026_mobility_data/`** and `data/processed/README_bdbv2026_mobility_data.md`
  — the only *measured* cross-border movement in the repository:
  `processed/cross_border__poe_passengers__static.csv`, seven DRC→Uganda points of entry
  carrying **4 357 passengers/day** (Kamango/Busunga 1 308, Mutwanga/Mpondwe 1 047,
  **Mahagi/Goli 593**, Aru/Vurra 566, Ariwara/Odramacaku 448, Boga/Ntoroko 264,
  Binza/Busanza 131), retrieved 2026-05-18. Static; no PoE table exists for any other
  neighbour, which is recorded as an unassessed driver in §6.5.
* **`forecasts/all/*/2026-09-29_full.csv` … `2026-11-03_full.csv`** and
  **`reasoning/2026-11-03_all-forecast-full.md`** — the six previous rounds, scored in §2.
  (`prior_forecasts/` is not mounted in this container; the previous rounds are read from
  `forecasts/all/` in the repository itself.)

### 1.2 Method, parameter and context inputs from the web (cited; no count taken from them)

* **ECDC, Bundibugyo virus Ebola outbreak, multi-country (2026), event `2026-EIP-00026`,
  updates of 3, 6 and 9 November 2026**
  (`https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-11-03`,
  `…/2026-11-06`, `…/2026-11-09`; event pages `…/epipulse_event/2114`, `/2121`), retrieved
  2026-11-10. The 9 November update, data of 8 November covering reports to 7 November,
  gives DRC **10 920 confirmed cases and 5 323 deaths** — identical to the in-repo anchor —
  with 1 010 hospitalised in isolation, 2 940 recovered and **69.8% of identified contacts
  under follow-up**; Ituri 7 614 cases and 3 594 deaths. It states (a) that the
  31 October situation report's **+314 harmonised Ituri deaths "were not reflected" in the
  later reports**, (b) that DRC's data are "under continuous review and harmonisation",
  (c) that the outbreak "is likely larger than currently reported, given gaps in
  epidemiological information and limited contact follow-up", and (d) the neighbour
  posture: Uganda maintaining point-of-entry screening and temporary travel bans to and
  from DRC, South Sudan targeted temperature screening and health declaration forms at
  Juba and key entry points, Rwanda reinforced screening at its DRC land crossings and at
  Kigali airport, and **no confirmed case reported in any land-border neighbour**. Kenya
  nine cases (last 20 October), Nigeria one (medevaced to Switzerland 26 October).
  Used for: the independent confirmation of the anchor; the harmonisation update in §4.5;
  the contact-follow-up number in §4.5/§7; the neighbour posture in §6.
* **Virological.org, INRB Kinshasa with Africa CDC, Gates Foundation and partners,
  "Reproduction number of the 2026 Bundibugyo virus disease outbreak over time",
  update posted 25 October 2026** (`data/web_research/flexible_summary.json`;
  `https://virological.org/t/reproduction-number-of-the-2026-bundibugyo-virus-disease-outbreak-over-time-phylodynamic-estimates-from-genomes-collected-up-to-6-september-2026/1047`).
  Delphy 1.4.1 on 838 BDBV genomes collected 2 May – 5 October 2026. Established-response
  period **R = 0.86 (95% HPD 0.73–0.99)**; generation time **gamma, mean 15.3 d, SD 9.3 d**.
  Used as the generation time in the NPI-lag argument (§4.6) and as a benchmark (§4.9).
  No newer posting was found on a targeted search at this cutoff.
* **CDC, MMWR 75(22):285–289, "Modeled Scenario Projections for the Ebola Disease Outbreak
  Caused by Bundibugyo Virus, 2026", published 11 June 2026 (early release 5 June)**
  (`https://www.cdc.gov/mmwr/volumes/75/wr/mm7522e1.htm`), retrieved 2026-11-10. A branching
  process calibrated to reported cumulative deaths, median R0 ≈ 2.51 (IQI 2.27–2.82), with
  isolation scenarios of 20/50/70/95% and a 90-day horizon to 22 August 2026. It is read
  here only as an **existing public scenario analysis**: its 90-day horizon expired long
  before this forecast window and **no number is taken from it**. Its relevant structural
  finding — projections far more sensitive to the isolation level than to R0 — is why the
  isolation/transfer statistics (only 53.1% of investigated suspects isolated and
  transferred nationally over 26 Oct–1 Nov) carry weight in §3.4 and §8.1.
* **medRxiv 2026.07.28.26359159, posted 30 July 2026** (`flexible_summary.json`) —
  rolling-origin evaluation on this outbreak's own series: a Bayesian negative-binomial
  model systematically underpredicted, and a prospective quality-gated empirical
  recalibration raised 80% case coverage from 60.0% → 80.0% at 7 days and 41.0% → 76.9% at
  14 days. The published precedent for the empirical recalibration of §2.2.
* **medRxiv 2026.09.29.26364338, posted 5 October 2026** (Institute for Disease Modeling) —
  spatial branching process calibrated to the INSP series: posterior median R0 2.63,
  **infection fatality ratio 0.46**, PCR access 0.60 in laboratory-served zones vs 0.29 in
  unserved zones. Upper CFR anchor in §7.2.
* **EClinicalMedicine, "Bundibugyo virus disease evidence map", published 3 September 2026**
  (`https://pmc.ncbi.nlm.nih.gov/articles/PMC13571551/`) — meta-analysed historical BDBV
  case fatality ratio **32.8% (95% CI 25.8–40.2)** over 29 primary studies and 1 593
  probable or confirmed cases. Lower CFR anchor in §7.2.
* **epiforecasts `BVDOutbreakSize`** (`https://epiforecasts.io/BVDOutbreakSize/stable/`,
  Zenodo record 23588453, 23 October 2026) — a live renewal-process nowcast of true
  outbreak size including unreported infections, linked from WHO's event page. Noted as an
  existing external estimate; **no number is taken from it**.
* **UKHSA "Outbreaks under monitoring", week 41 edition, updated 15 October 2026**
  (`flexible_summary.json`) — records the transmission pattern as heterogeneous, with new
  cases decreasing in Ituri while transmission persists in North Kivu and Haut-Uélé. Used
  as qualitative corroboration of the provincial read in §3.3.
* Underreporting statements carried in `data/web_research` and unchanged inside this
  cutoff: Africa CDC "30 to 40 percent of cases detected" (AP via The Canadian Press,
  21 August 2026); WHO "two to four times official figures" (STAT/AP, 22 July 2026); "only
  about a third" (AP via PBS News, 13 October 2026); *Geographical*, 26 October 2026,
  "three to four times". Community-death share statements: AP via CBS19, 27 October 2026,
  "at least half"; AP via NBC News, 31 October 2026 and The Manila Times, 1 November 2026,
  quoting WHO's Dr Patrick Otim at "about one third … outside treatment centres, before
  testing"; Actualité.cd, 2 November 2026, relaying WHO's 16 July "about two thirds in
  communities". They remain mutually inconsistent on a comparable denominator, so §7.1
  uses INSP's own daily split and only widens the sd to reflect the disagreement.

### 1.3 Safety boundary

Only population-level surveillance quantities, published epidemiological summaries and
forecasting methods are used. No laboratory, sampling, diagnostic, clinical-treatment,
dosing, or protocol detail is sought, stored or reproduced. Where a source mixes such
material with public-health context, only the high-level epidemiological finding is taken —
for example "a frontline vaccination study is enrolling in Ituri and North Kivu" and
"post-mortem swab performance is incomplete in five provinces", with no procedural content.
Two sources encountered this round contain operational material and were used only at the
population-health level: the MSF Access vaccine brief (used only for the fact that no
licensed vaccine exists against Bundibugyo virus) and the BRAVO study release (used only
for the fact that a frontline-worker observational study is running). The swab/burial
statistics are used purely as **surveillance-completeness counts** — how many notified
bodies were swabbed — and no sampling or testing procedure is described.

---

## 2. Scoring the previous rounds, and what changed as a result

### 2.1 The score (`_score_prior.py` → `_score_prior.json`)

Every published `type = new` row of the six rounds 2026-09-29 … 2026-11-03 is compared with
the series as it now stands. The `+1` row is an anchor-to-horizon bridging interval; `+k ≥ 2`
rows are the **7 days ending** `horizon_date`, compared with `cum[h] − cum[h − 7 d]`. Windows
running past the last observation are scaled by the **day-of-week-neutral** elapsed share and
scored only if ≥ 80% elapsed.

```
all 36 scored horizons: mean percentile 70.9, median 77.9, 90% coverage 0.89,
                        median obs/median-forecast 1.160
  cases  : n 18  mean percentile 69.6  90% coverage 1.00  median obs/med 1.160
  deaths : n 18  mean percentile 72.1  90% coverage 0.78  median obs/med 1.161
  +1     : n 12  mean pct 65.0  cov 0.92  med ratio 1.094
  +2     : n 10  mean pct 66.0  cov 0.90  med ratio 1.153
  +3     : n  8  mean pct 77.0  cov 0.88  med ratio 1.263
  +4     : n  6  mean pct 82.6  cov 0.83  med ratio 1.294
```

**The sign of the bias has reversed.** The four scored windows from the two rounds that
*carried* an empirical growth recalibration all came in **below** their published median:

| round | horizon | metric | published median (scaled) | observed | ratio | percentile |
|---|---|---|---|---|---|---|
| 2026-10-27 | +1 (to 11-01) | cases | 556 | 568 | 1.022 | 58.1 |
| 2026-10-27 | +2 (to 11-08, 86% elapsed) | cases | 441 | **388** | 0.880 | **18.6** |
| 2026-10-27 | +1 | deaths | 296 | 285 | 0.963 | 38.0 |
| 2026-10-27 | +2 (85% elapsed) | deaths | 228 | **197** | 0.864 | **18.3** |
| **2026-11-03** | **+1 (to 11-08, 88% elapsed)** | **cases** | **490** | **453** | **0.924** | **23.8** |
| **2026-11-03** | **+1 (87% elapsed)** | **deaths** | **264** | **220** | **0.833** | **8.0** |

Both of the previous round's calls were still inside their 90% bands, but the deaths call
sat at percentile 8.0 — its *lowest-side* miss of the series. Its turning-point `+1` call
for cases set `W_now` = 503/wk against a realised 453 (ratio 0.901) and gave
`peak_decline` 0.18 and `plateau` 0.07; for deaths `W_now` = 262 against 220 (ratio 0.840),
with `peak_decline` 0.20. In both cases the realised outcome fell in the region the round
had weighted at under a fifth. Its spillover call was again borne out: ANY_NEIGHBOUR
imported at +1 was 0.075 and Uganda 0.059; **no land-border neighbour reported a confirmed
BDBV case**. The only movement outside DRC was in non-neighbours — Kenya unchanged at nine,
Nigeria unchanged at one, and a **new medical evacuation of a confirmed frontline worker
from Butembo to the United Kingdom** on 5–6 November (INSP SitReps N°175, N°176), which
adds the United Kingdom to `spread_summary.json` as an affected country and is correctly
**not** a neighbour row.

### 2.2 Turning the score into a correction (`_calibration.py`)

Regressing `log(observed / published median)` on weeks from each round's anchor to that
window's **centre**, with round fixed effects:

| metric | n | pooled a | pooled b (/wk) | **within-round b (/wk)** | R² |
|---|---|---|---|---|---|
| cases (6 rounds) | 18 | +0.0243 | +0.0609 | **+0.0185** | 0.84 |
| deaths (6 rounds) | 18 | −0.0012 | +0.0898 | **+0.0492** | 0.68 |

Round level intercepts, cases: 2026-09-29 **+0.267**, 10-06 +0.181, 10-13 +0.104,
10-20 −0.042, 10-27 −0.074, **11-03 −0.089**. Deaths: +0.228, +0.097, +0.087, +0.061,
−0.146, **−0.210**. Both sequences fall monotonically into negative territory.

The correction is now estimated from **two blocks**:

* **pre-correction block** (2026-09-29 … 10-20, 15 windows per metric): within-round
  slope **+0.0236/wk (cases)**, **+0.0540/wk (deaths)** — the historical upward bias.
* **corrected block** (10-27 and 11-03, 3 windows per metric): residual slope
  **−0.1394/wk (cases)**, **−0.1011/wk (deaths)** on top of a mean applied correction of
  +0.0202/wk, i.e. an **implied total need of −0.1192/wk (cases)** and **−0.0808/wk
  (deaths)**.

Combined with `POST_BLOCK_WEIGHT = 0.55`:
`need_cases = 0.45 × 0.0236 + 0.55 × (−0.1192) = −0.0550 /wk`;
`need_deaths = 0.45 × 0.0540 + 0.55 × (−0.0808) = −0.0202 /wk`.

**`CALIB_SHRINK` is cut 0.35 → 0.12.** Three reasons, all stated in the code:

1. the corrected block rests on **one within-round pair** (the 10-27 round's +1 and +2;
   the 11-03 round has a single scored window, which a round intercept absorbs entirely),
   so its −0.12/wk slope is a very thin estimate and must not be taken at face value;
2. the measured upward bias of the pre-correction block was accumulated while the series
   was recovering from the 2026-09-26 trough (395 cases/week) back to ~505/week — a
   property of that *episode*, not of the estimator. The series has now turned down and
   adding growth on top of a fit already reading a decline would repeat the same error
   with the sign flipped;
3. the independent phylodynamic estimate for the established-response period is
   **R = 0.86 (95% HPD 0.73–0.99)**, below one.

What is applied:

* **Growth: `cases_growth_shift = 0.12 × (−0.0550) = −0.0066 /week`** (cap ±0.045).
* **Level: NOT applied** (`cases_level_log_shift = 0.0`). The round intercepts have turned
  negative, but the level estimator has *already* followed the data down — `L0` falls
  71.9 → 65.1 cases/day between the two rounds — and the one piece of the recent
  over-prediction that is a genuine level question (was the anchor week suppressed?) is
  modelled explicitly in §4.5. Applying a negative level shift *and* a dip model with
  recovery would double-count the same fact in opposite directions.
* **Deaths beyond cases:** `0.12 × (−0.0202 − (−0.0550)) = +0.0042 /wk`, clipped to
  ±`DC_DRIFT_CAP_WK = 0.020` and halved → **+0.21 %/week** of drift in the reported
  death:case ratio. Essentially zero. Note the cap is now **symmetric**: the recent rounds
  over-predicted deaths *more* than cases, the opposite of the September–October pattern,
  so a negative drift is no longer excluded a priori.

---

## 3. Current state — the read that drives everything

### 3.1 Seven-day windows ending on the anchor weekday (Saturday)

| week ending | confirmed cases | confirmed deaths | deaths : cases | recovered |
|---|---|---|---|---|
| 2026-09-12 | 596 | 300 | 0.503 | 164 |
| 2026-09-19 | 472 | 224 | 0.475 | 167 |
| 2026-09-26 | 395 | 202 | 0.511 | 191 |
| 2026-10-03 | 477 | 213 | 0.447 | 159 |
| 2026-10-10 | 434 | 222 | 0.512 | 127 |
| 2026-10-17 | 477 | 225 | 0.472 | 174 |
| 2026-10-24 | 509 | 280 | 0.550 | 140 |
| 2026-10-31 | 503 | 262 | 0.521 | 154 |
| **2026-11-07** | **453** | **220** | **0.486** | 116 |

Log-slopes of the weekly counts:

| window | cases | deaths |
|---|---|---|
| 3 weeks | **−5.83 %/wk** | **−12.06 %/wk** |
| 4 weeks | −1.67 %/wk | −1.34 %/wk |
| 5 weeks | +1.39 %/wk | +1.34 %/wk |
| 8 weeks | +1.44 %/wk | +2.39 %/wk |
| 10 weeks | −1.39 %/wk | −0.67 %/wk |

Day-of-week-neutral rates at the anchor: cases 64.71/day over 7 d, 68.29 over 14 d,
69.76 over 21 d, 69.36 over 28 d; deaths 31.43, 34.43, 36.29, 35.25. The short rates are
now clearly **below** the medium ones for the first time since late September. The realised
five-week log sd of weekly counts is **U_cases = 0.068** and **U_deaths = 0.111**.

### 3.2 Is the fall real, or is it reporting? — the central question of this round

**Evidence that it is real.** INSP's daily laboratory line for the six reported days of the
anchor week (`spread_summary.json`, SitReps N°171, N°173–N°177; 2 November has no SitRep in the
repository): samples analysed 464, 441, 526, 454, 456, 423 = 2 764 over six days →
**460.7/day**, against 479, 383, 474, 488, 430, 439, 421 = 3 114 over the seven days
25–31 October → **444.9/day**. Testing **rose 3.6%**. Positives over the same days: 65, 62,
73, 62, 76, 41 = 379 → pooled positivity **13.7%**, against 96, 81, 52, 78, 77, 63, 53 = 500
→ **16.1%**. So more tests were done and a *smaller fraction* returned positive. The
suspected-cases-in-isolation column is flat to slightly up across the turn (961, 1 056,
1 026, 1 020, 1 016, 1 010 over 1–7 November against 999, 936, 1 052, 1 101, 1 002, 980 over
26–31 October), i.e. the suspect pipeline did not shrink while confirmations fell. That
combination — stable suspect flow, more tests, lower yield — is what a genuine fall in
incidence looks like.

**Evidence that it is reporting.** Case *finding* collapsed in the same week.
National contact follow-up: 86.6% (31 Oct) → 84.0% (1 Nov) → 83.9% (3 Nov) → 82.7% (4 Nov)
→ 82.6% (5 Nov) → **75.4% (6 Nov)**, a 7.2-point fall in one day, and **69.8%** on the data
of 7 November (ECDC, 9 November). Tshopo ran 46.1% and 52.0% with **Bafwasende's response
activities stopped for insecurity** and its contact data unavailable; on the days INSP names
them, **none** of Kayna's 141, Vuhovi's 587, Lubero's 301 or Mangala's 659 contacts was
seen. Young people invaded the Meteo treatment centre at Kabondo on 4 November to seize a
body by force and tried again at Bafwasende on 5 November, burning a community relay's
house. The providers' strike spread into Haut-Uélé: the Magambe point of control at a
standstill from 1 November and still stopped on 5 November, only nine of the province's
12 points of control reporting, and a strike threat on its treatment centres from 3 November;
it also disrupted Ituri's Mangala activities on 5 November and closed five Bas-Uélé control
points (Viadana) on 3 November. An **ADF attack on the night of 5–6 November emptied an
observation site of high-risk contacts** in the Baswagha-Madiwe grouping of Beni territory.
Point-of-entry alert yield was minimal all week — 5, 6, 9 and 4 alerts nationally on 1, 3, 4
and 5 November for 256 000–324 000 recorded travellers — with reporting completeness
79.5–86.4% and Bas-Uélé at 45–59%.

**The model does not choose.** §4.5 prices an explicit anchor-week **suppression** with
probability 0.55, a central loss of 5.5% of notifications, persistence into +1 with
probability 0.70, and 45% catch-up when it ends. Both readings survive in the predictive
distribution.

### 3.3 Where it is coming from

INSP's own daily province split of **new** confirmed cases, 3–7 November (SitReps N°173–177):

| province | 3 Nov | 4 Nov | 5 Nov | 6 Nov | 7 Nov | total | share |
|---|---|---|---|---|---|---|---|
| Ituri | 23 | 30 | 28 | 47 | 24 | 152 | 48.4% |
| North Kivu | 36 | 36 | 32 | 24 | 12 | 140 | 44.6% |
| Haut-Uélé | 3 | 6 | 1 | 4 | 5 | 19 | 6.1% |
| Tshopo | 0 | 1 | 1 | 0 | 0 | 2 | 0.6% |
| Nord-Ubangi | 0 | 0 | 0 | 1 | 0 | 1 | 0.3% |
| **total** | **62** | **73** | **62** | **76** | **41** | **314** | |

The epicentre moved *within* the week: North Kivu carried 60.0% of the new confirmations on
1 November, 58.1% on 3 November and 51.6% on 5 November, then Ituri took 61.8% on 6 November
and 58.5% on 7 November. Geography at the anchor is unchanged: **67 of 178 health zones
(37.6%) affected in eight provinces** (Ituri 28/36, North Kivu 17/34, Haut-Uélé 7/13,
Tshopo 7/23, Bas-Uélé 4/11, South Kivu 1/34, Sud-Ubangi 1/16, Nord-Ubangi 2/11) and 247 of
3 104 health areas (8.0%). **No new health zone was affected on any day of the week.** Two
re-activations matter for 3.3: **Mahagi (Ituri)**, the zone opposite the Ugandan crossing at
Goli, notified a new case on 4 November after a reported interval without one, and
**Yakoma (Nord-Ubangi)**, directly on the Ubangi facing CAR, notified a confirmed case on
6 November. WHO's external situation report 24 (data to 1 November) records 1 466 confirmed
cases notified nationally over 12 October – 1 November against 1 333 in the preceding
21 days (+10.0%), with 45 of the 67 affected health zones (67.2%) reporting at least one
confirmed case in those 21 days, and Bas-Uélé, South Kivu and Sud-Ubangi reporting none.

### 3.4 What pulls each way inside the four-week window

**Up.** Nosocomial and containment failures continue: the ADF attack that emptied an
observation site of high-risk contacts in Beni; two confirmed cases still absconded at
Bafwasende with its response suspended; a family at Bolebole (Wamba) opposing the transfer of
a confirmed frontline worker; no infection-prevention ring could be opened at Isiro on either
4 or 5 November because of community resistance; the Mambowa general referral hospital
(Biena, North Kivu) with its emergency department closed, 18 agents in quarantine and 11% of
staff trained in infection prevention; insecurity preventing the distribution of medical
supplies to the periphery of Mambasa; only **53.1%** of investigated suspected cases isolated
and transferred nationally over 26 October – 1 November (WHO), and the contact-tracing
workload up 18.4% week on week to an average 36 750 contacts requiring daily follow-up.

**Down.** The North Kivu package of 13 measures has been in force since 19 October and
nothing inside this cutoff reports it lifted; its reported-curve effect is due now (§4.6).
Positivity fell to 9.7% on 7 November. No new health zone in seven days. Ituri's
risk-communication teams facilitated 96.2% of expected safe burials on 4 November and the
transfer of 90–93% of suspected cases to treatment centres on 4–5 November; ring opening in
Ituri reached 100% of the 22 expected rings on 4 November.

**Down, but on *reporting* rather than transmission.** Everything in §3.2's second paragraph.

---

## 4. Deliverable 3.1 — Numbers

### 4.1 Trend: Bayesian model average over seven windows, each shrunk toward flat, then recalibrated

`_fit.py` fits, for each look-back window W ∈ {14, 21, 28, 35, 42, 56, 70} days, a
negative-binomial log-linear model on the **interval** increments,
E[y_i] = exp(a + b t_i) · E_i, where E_i is the window's day-of-week **exposure** (so the
2026-10-07/08 nulls, the missing 2026-11-02 row and the pre-August gaps enter as longer
intervals, never as interpolated days). Day-of-week factors are estimated on 1-day
increments since 2026-08-06 and shrunk 70% toward 1 (cases: Mon 0.989, Tue 0.963, Wed 1.054,
Thu 0.971, Fri 1.028, Sat 1.002, Sun 0.993). The 2026-07-22 reconciliation (+369 cases,
+236 deaths in one day) is excluded from every window. Estimated NB dispersion on the last
56 days: k_cases **34.1**, k_deaths **41.5**.

Case fits at the anchor (`_fit.json` → `_draws.json`), with normal–normal shrinkage toward 0
at `GROWTH_PRIOR_SD_WK = 0.060`:

| window | raw growth %/wk | se %/wk | weight | shrunk %/wk |
|---|---|---|---|---|
| 14 d | −17.89 | 9.85 | 0.095 | −4.84 |
| 21 d | −9.69 | 5.37 | 0.289 | −5.38 |
| 28 d | −4.50 | 3.49 | 0.185 | −3.36 |
| 35 d | −0.75 | 2.62 | 0.117 | −0.63 |
| 42 d | −0.01 | 1.93 | 0.110 | −0.01 |
| 56 d | +1.20 | 1.24 | 0.097 | +1.15 |
| 70 d | −1.55 | 0.88 | 0.107 | −1.52 |

Weights are half equal and half a softmax of each window's log-likelihood on the most recent
21 days. The weighted mean of the shrunk slopes is **−2.76 %/week**. **Plus the empirical
recalibration of §2.2, −0.66 %/week.**

**Central weekly growth of reported confirmed cases: gC = −3.42 %/week.**
Posterior sds are inflated by `GROWTH_SE_INFLATE = 1.45`.

For context, the deaths series' own BMA slope is −2.32 %/wk — it is *not* used as a free
trend (see §4.4).

### 4.2 Level

`L0` is a blend of three day-of-week-neutral per-day estimators at the anchor:

```
L0 = 0.40 × BMA intercept (63.42/day) + 0.35 × 7-day rate (64.71/day) + 0.25 × 14-day rate (68.29/day)
   = 65.09 cases/week-day  =  455.6 confirmed cases/week
```

against an observed 453 in the week to the anchor. Multiplicative uncertainty
`LEVEL_LOG_SD = 0.060` (raised from 0.055: the three estimators now span 63.4–68.3/day,
7.7%, and the anchor week is itself under suspicion of suppression). No calibration level
shift is applied (§2.2).

### 4.3 Simulation

400 000 paths over the 29 days 2026-11-08 → 2026-12-06 (`_model.py`, seed 20261110):

* per-path growth drawn from the BMA mixture **plus the calibration shift**, plus a daily
  random walk (`GROWTH_RW_SD_DAY = 0.0075`);
* a one-off regime step somewhere in the window (`P_REGIME_STEP = 0.33`, sd 7.5 %/wk);
* a shared daily reporting-activity multiplier (`SHARED_DAY_LOG_SD = 0.055`) applied to both
  metrics, which reproduces their observed same-day co-movement on the SitRep;
* day-of-week factors; negative-binomial observation noise;
* `+1` covers days 1…8 (an 8-day bridging interval, because the anchor is a Saturday and the
  first horizon Sunday is 2026-11-15); `+2…+4` are the three following 7-day windows.
  Asserted in code: the day counts per window are exactly **[8, 7, 7, 7]**.

### 4.4 Deaths are modelled as cases × a mean-reverting death:case ratio

On the 13 clean anchor-aligned weeks the weekly log death:case ratio has an AR(1)
coefficient near zero and a log sd of 0.071 — about what pure counting noise on ~510 cases
and ~259 deaths a week (the 13-week means) already produces. So λ_D(d) = λ_C(d) × ρ(d), with log ρ an
Ornstein–Uhlenbeck path:

```
log ρ(d) = log ρ̄ + (log ρ₀ − log ρ̄)·exp(−φ d/7) + δ·d
ρ₀ = 0.4993   (0.40 × BMA ratio 0.5085 + 0.35 × 7-day ratio 0.4857 + 0.25 × 14-day ratio 0.5042, in logs)
ρ̄ = 0.5044   (13-week anchor-aligned geometric mean, log sd 0.0707), drawn with sd 0.035
φ  ~ U(0.35, 1.60) per week
δ  ~ N(+0.0021, 0.015) per week — the capped, halved calibration drift of §2.2
```

ρ₀ now sits **below** ρ̄ for the first time in several rounds (0.4993 vs 0.5044), so the
reversion transient is mildly *upward* and small. Median reported death:case by horizon:
0.511, 0.509, 0.512, 0.512.

### 4.5 Reporting-layer events priced into the window

| event | probability | size | where |
|---|---|---|---|
| **anchor-week notification suppression** | `P_DIP_SUPPRESSION = 0.55` | 5.5 ± 3.5% of notifications (clipped 0–16%) | see below |
| … persisting into +1 | `P_DIP_PERSIST_W1 = 0.70` | same loss | week +1 |
| … and also into +2 | `P_DIP_PERSIST_W2 = 0.35` | same loss | week +2 |
| … catch-up when it ends | `DIP_CATCHUP = 0.45` | 45% of what was suppressed | the week after |
| a further, new stoppage later | `P_STRIKE_NEW_LATER = 0.25` | 4.5 ± 3.0% loss, 1–2 weeks, 50% caught up | weeks +2/+3 |
| backlog / reconciliation release (both metrics) | `P_BACKLOG = 0.15` | +12 ± 6% | any one week |
| **Ituri mortality harmonisation step (deaths only)** | **`P_HARMON_STEP = 0.18`** | **+314 × lognormal(0, 0.30)**, one week, arrival weights (0.34, 0.28, 0.22, 0.16) | any one week |

**The dip mechanism, in full.** On a dip path the anchor week under-states the underlying
reported flow by a fraction *s*. Two things follow and they pull in opposite directions:

1. the **level** the forward paths start from is higher than the blend says, by
   `1 / (1 − DIP_LEVEL_SHARE × s)` with `DIP_LEVEL_SHARE = 0.55` — only the share of the
   L0 blend that is informed by the suppressed week is corrected (the 7-day rate, weight
   0.35, is wholly inside it; the 14-day rate, 0.25, half inside; the BMA intercept, 0.40,
   is fitted on up to 70 days);
2. while the suppression **persists**, the reported counts in those weeks are multiplied by
   `(1 − s)` as well, and `DIP_CATCHUP × s × (weeks suppressed)` arrives in the week after
   it ends.

So a dip path is not simply "higher": it is higher in the long run and lower while the
suppression lasts. At the centre the two nearly cancel — the mean weekly reporting
multiplier is **0.9872, 1.0037, 1.0076, 1.0060** — which is the intended behaviour: the dip
model adds two-sided structure without moving the median. `DIP_CATCHUP = 0.45` rather than
1.0 because the laboratory leg is *not* the bottleneck (INSP's daily positives reproduce the
daily new confirmed cases: 62/441, 73/526, 62/454, 76/456, 41/423 on 3–7 November against
series increments 62*, 73, 62, 75, 42 — the one discrepancy being INSP's own 10 879 against
the series' 10 878 on 6 November, a 1-case internal inconsistency recorded and not
resolved). What is lost is case **finding**, which is only partly recoverable: an unvisited
contact may still surface later as a community case or a swabbed community death, but some
never do.

**The harmonisation step, cut from 0.30 to 0.18.** INSP SitRep N°169 (data of 30 October)
published a national cumulative of 5 372 confirmed deaths, incorporating a harmonisation
covering 97% of Ituri's health zones that raised the province's cumulative deaths from
3 436 to 3 750 (+314); N°170 reverted. Seven further SitReps (N°171–N°177, data of
1–7 November) have now been published on the **un-harmonised** basis, the in-repo series
follows them, and ECDC's updates of 3, 6 and 9 November state that the 314 deaths "were not
reflected" in the later reports. ECDC's 9 November update puts Ituri at 3 594 cumulative
deaths on the data of 7 November — 3 436 plus nine days of ordinary daily deaths — so the
+314 is still unbanked. A pure Bayesian update of last round's prior alone gives
0.30 × 0.60 / (1 − 0.30 × 0.40) = **0.205**; the explicit ECDC statements push a little
further down, while ECDC's standing note that the data are "under continuous review and
harmonisation" keeps it well above zero. **P = 0.18**, with flatter arrival weights because
the near-term arrival is exactly the part the past week has refuted. The **size** is set to
the **+314** INSP itself states (the previous round used 269 = 5 372 − 5 103, which compared
the harmonised 30-October total with the 31-October published total and so mixed two report
days; +314 = 5 372 − 5 058 is the increment on a single basis). Realised arrival
probabilities: P(step in week k) = 0.061, 0.050, 0.040, 0.029; P(step by +k) = 0.061, 0.111,
0.151, 0.180.

### 4.6 Intervention effects: assessed, and the pharmaceutical one set to zero

* **Non-pharmaceutical, included but cut.** The North Kivu package of 13 measures (in force
  since 19 October, open-ended; gatherings, concerts, nightclubs, sports and political
  demonstrations suspended, funerals capped, four passengers per vehicle) is given
  `P_NPI_TRANSMISSION = 0.40` of a `NPI_GROWTH_EFFECT = 1.0 %/week` reduction in growth,
  **from day 0**. The change from last round is deliberate: a transmission change on
  19 October reaches the *reported* confirmed series after about one generation interval
  (15.3 d, phylodynamic) plus the onset-to-report delay (median mean 9.9 d, §8), i.e. from
  roughly 13 November, but with a leading edge from about 4 November — **inside the anchor
  week**. Part of any effect is therefore already in the fitted −2.76 %/week trend, so the
  per-week effect is cut 1.5% → 1.0% and its probability 0.45 → 0.40 to avoid counting it
  twice. North Kivu carried 44.6% of the week's province-attributed confirmations.
* **Pharmaceutical, assessed and set to ZERO** (`PHARMA_GROWTH_EFFECT = 0.0`). No vaccine or
  therapeutic is approved against Bundibugyo virus; Ervebo is licensed against *Zaire
  ebolavirus* only and its use here remains frontline and research/compassionate. The BRAVO
  observational study (MSF/Epicentre, launched 19 September 2026 at Bunia) targets 20 000
  frontline workers over nine to twelve months with a minimum six months of follow-up, so it
  can produce no efficacy signal inside a four-week window; the other enrolling studies
  (Partners, EBO-PEP, Oracle, Tumaini) likewise report no efficacy result against
  Bundibugyo virus inside the cutoff. Rumours about the Ebola vaccine were reported on
  4 November to have brought *routine* immunisation almost to a halt in one Haut-Uélé health
  area, which if anything argues against a near-term pharmaceutical benefit. Zero mean is
  the honest call and the bands already span it.

### 4.7 Ascertainment inside the window

The Numbers forecast **reported** counts, so ascertainment enters only as *drift*:
`ASCERT_DRIFT_MEAN_DAY = 0.0`, `ASCERT_DRIFT_SD_DAY = 0.0022` — **stable ascertainment
assumed**, symmetric ±1.5 %/week band at 1 sd (sd raised from 0.0020 because the
contact-follow-up collapse is larger than anything priced before). Down: everything in
§3.2's second paragraph. Up: samples analysed 460.7/day against 444.9/day a week earlier, at a positivity of 13.7% against 16.1%; free-of-charge
care in four priority Ituri health zones; Ituri ring opening at 100% of expected rings on
4 November and 96.2% of expected safe burials facilitated.

### 4.8 Result (medians; all nineteen quantiles are in the CSV)

| metric | type | +1 (8 d, 11-15) | +2 (11-22) | +3 (11-29) | +4 (12-06) |
|---|---|---|---|---|---|
| cases | new | **509** [90%: 423–612] | **436** [336–555] | **424** [299–570] | **410** [261–587] |
| cases | cumulative | **11 429** [11 343–11 532] | **11 867** [11 707–12 050] | **12 294** [12 031–12 584] | **12 708** [12 309–13 142] |
| deaths | new | **260** [211–495] | **222** [167–366] | **217** [149–334] | **210** [131–333] |
| deaths | cumulative | **5 583** [5 534–5 818] | **5 810** [5 718–6 135] | **6 038** [5 884–6 400] | **6 262** [6 031–6 661] |

As weekly-equivalent rates (dividing the 8-day +1 window by its day-of-week exposure of
7.993 for cases and 8.046 for deaths): cases **446, 436, 424, 410** per week against
`W_now` = 456; deaths **226, 222, 217, 210** against `W_now` = 227. The decline is gentler
than the 3-week slope (−5.8 %/wk) because the BMA pools seven windows and shrinks each
toward flat, and because the dip model holds back part of the anchor-week fall as a
reporting artefact that may unwind.

**Interval width.** For **cases** the 90% width of `new` goes 189 → 219 → 271 → 326 (as a
share of the median 0.37 → 0.50 → 0.64 → 0.80). Three things widen it with horizon: trend
uncertainty compounds linearly in log space, the growth random walk accumulates as √days,
and the one-off regime step has more room to act. The negative-binomial observation noise is
the only component that does *not* grow, and the +1 window is additionally the narrowest in
relative terms because it is 8 days rather than 7, so observation noise averages over more
days. Nothing narrows with horizon this round: unlike the previous round the harmonisation
tail is small enough that it no longer reverses the ordering for deaths — relative 90% width
of `new` deaths goes 1.09 → 0.90 → 0.85 → 0.96, the dip at +2/+3 being the shrinking
harmonisation arrival probability (0.050, 0.040) before ordinary trend uncertainty takes
over again at +4.

**The deaths +1 upper tail is genuinely bimodal.** hi80 is 317 and hi90 is 495: the 95th
percentile falls just inside the 6.1% branch in which the +314 step lands in week +1, while
the 90th percentile falls just outside it. The cliff is real, not an artefact, and the
no-step counterfactual is published alongside (median new deaths without the step: 257, 220,
215, 208; median cumulative without the step: 5 580, 5 802, 6 018, 6 228 —
`median_new_deaths_no_step` and `median_cum_deaths_no_step` in `_draws.json`).

**Joint distribution, not added quantiles.** `new` and `cumulative` come from the *same*
paths: on every path cumulative = anchor + Σ new. At +1 this makes cumulative quantile =
anchor + new quantile exactly (verified at all 19 levels for both metrics in `_validate.py`;
e.g. cases lo90 11 343 = 10 920 + 423 and hi90 11 532 = 10 920 + 612); at +2…+4 it does not,
and the CSV's cumulative +2 90% upper of 12 050 is correctly **less** than 11 532 + 555 =
12 087, because the paths that deliver a high +1 are not the paths that deliver a high +2.
Cumulative quantiles are ≥ anchor and non-decreasing across horizons at every level.

### 4.9 Sanity checks against independent benchmarks (`_benchmarks.py`)

For the week to **2026-12-06** (+4):

| benchmark | cases | deaths |
|---|---|---|
| last week persists | 453 | 220 |
| mean of the last three weeks | 488 | 254 |
| 3-week trend extrapolated | 356 | 134 |
| 4-week trend extrapolated | 423 | 208 |
| 8-week trend extrapolated | 481 | 243 |
| phylodynamic R = 0.86 (Tg 15.3 d) | 340 | 165 |
| phylodynamic R = 0.73 (HPD low) | 250 | 121 |
| phylodynamic R = 0.99 (HPD high) | 445 | 216 |
| **this forecast (median)** | **410** | **210** |
| **this forecast (90% band)** | **261–587** | **131–333** |

The median now sits between the 3-week and 4-week trend extrapolations, below persistence
and the 8-week trend, and above the central phylodynamic benchmark. **The tension with the
phylodynamic low end that the previous round had to argue away has nearly closed**: the
R = 0.73 (HPD-low) benchmark of 250 cases still sits just below this round's lo90 of 261, but
the gap is 4% where last round it was 21% (277 against a lo90 of 351). The central
phylodynamic benchmark (340) is now comfortably inside the band rather than near its floor,
and for deaths the R = 0.99 benchmark (216) sits almost exactly on the median (210). The
medians are bracketed from both sides for the first time in six rounds, which is the right
place to be when the series has just turned.

`_sensitivity.py` moves one judgment call at a time (60 000 draws each; a BASE re-run at the
end reproduces BASE **exactly**, byte for byte on every reported field, confirming no leakage
between variants). Deviation of the **+4 new** median:

| variant | cases | deaths |
|---|---|---|
| no calibration correction | +2.4% | +2.4% |
| previous round's calibration (+1.54 %/wk) | +8.5% | +8.5% |
| full combined-need calibration (shrink 1.0, −5.5 %/wk) | −13.4% | −13.3% |
| pre-correction-block calibration only (+0.28 %/wk) | +3.6% | +3.3% |
| growth prior sd 0.040 / 0.090 | +2.7% / −1.9% | +2.4% / −2.4% |
| level all on the 7-day rate / all on the BMA intercept | −0.5% / −2.4% | −0.9% / −2.8% |
| **no anchor-week dip (P = 0)** | **−1.7%** | **−1.9%** |
| **dip certain and twice as deep** | **+4.6%** | **+4.3%** |
| dip never persists / never recovered / fully recovered | +0.0% / +0.2% / +0.0% | +0.0% / +0.0% / +0.0% |
| NPI effect certain at 3 %/wk / no NPI effect | −9.0% / +1.7% | −9.5% / +1.4% |
| ρ pinned at the anchor / ρ snaps back (φ 2–4) | +0.0% / +0.0% | −0.9% / +0.0% |
| no death:case drift / uncapped 4.0 %/wk drift | +0.0% / +0.0% | −0.9% / +14.7% |
| ascertainment drift sd doubled | −0.2% | −0.5% |
| backlog twice as likely | +0.5% | +0.0% |
| **no harmonisation step (P = 0)** | +0.0% | **−0.9%** |
| **harmonisation step at the previous round's P = 0.30** | +0.0% | **+0.5%** |
| **harmonisation step certain (P = 1)** | +0.0% | **+4.7%** |

The calibration choice and the NPI effect remain the two largest levers on the centre. The
dip matters at the ±2–5% level on the +4 median, which is the right size for a reporting
hypothesis that is deliberately built to be centre-neutral; its real effect is on the
*shape* (see the +1 width above). The harmonisation step moves the deaths **median** by only
−0.9% to +4.7% across its whole plausible range — it is an upper-tail object, not a centre
shift.

---

## 5. Deliverable 3.2 — Turning points

### 5.1 Current dynamics, on **new** counts only (never cumulative)

* **New confirmed cases.** Weekly: 434 → 477 → 509 → 503 → **453**. Three-week log slope
  **−5.83 %/wk**, four-week −1.67 %/wk, five-week +1.39 %/wk, eight-week +1.44 %/wk. The
  day-of-week-neutral daily rate is 64.71/day over 7 days against 68.29 over 14 and 69.36
  over 28 — the short rate has dropped below the medium ones. Implied doubling time at the
  model's central −3.42 %/wk is **negative** (a halving time of ~20 weeks); at the
  three-week slope, a halving time of 11.5 weeks. An Rt proxy at the phylodynamic generation
  time of 15.3 days, Rt ≈ exp(r·T_g), is **0.928** centrally and 0.880 at the three-week
  slope — below threshold on the reported series, and the first round in this series whose
  central estimate sits below one; it is now consistent with the genome-based P3 estimate of
  0.86 (95% HPD 0.73–0.99). Realised five-week
  log sd of weekly counts, **U_cases = 0.068**.
* **New confirmed deaths.** Weekly: 222 → 225 → 280 → 262 → **220**. Three-week slope
  **−12.06 %/wk**, four-week −1.34 %/wk, eight-week +2.39 %/wk. The 220 is 3.7% *below* the
  ratio expectation (453 × 0.5044 = 228.5) against a Poisson sd of 15.1, i.e. 0.56 sd — so
  the deaths fall is almost entirely the cases fall carried through an essentially unchanged
  ratio, not a change in severity. The week's death:case ratio, 0.486, is the lowest since
  17 October (0.472) and 3.7% below the 13-week geometric mean of 0.5044. Realised five-week log sd,
  **U_deaths = 0.111** — deaths remain the noisier series.

### 5.2 How the probabilities come out of the Numbers distribution

The **same 400 000 paths** that produce §4.8, classified individually; the median is never
classified on its own. For each path and horizon k the window count is converted to a
day-of-week-neutral weekly rate (so the 8-day +1 window is comparable with a 7-day week),
and the net log change at the **endpoint** is

```
r = log( rate_k / W_now ),   W_now = L0 × 7   (cases 455.6/wk, deaths 227.5/wk)
```

The current regime extrapolates as `μ_k = m × centre_k`, centre_k being weeks from the
centre of the anchor week to the centre of window k (1.071, 2.143, 3.143, 4.143), with
**m_cases = −3.42 %/wk** and **m_deaths = m_cases + the ratio drift = −3.21 %/wk**.
Classification, mutually exclusive and exhaustive by construction:

```
continued_trend : |r − μ_k| ≤ b_k
reacceleration  : not continued AND r > μ_k + b_k AND r > +θ_k
peak_decline    : not continued AND r < μ_k − b_k AND r < −θ_k
plateau         : everything else (including up-then-down paths, since r is the endpoint)
```

with `b_k = max(0.105 + 0.022k, 0.90·U)` and `θ_k = max(0.115 + 0.027k, 0.90·U)`. This round
the U floor binds for neither metric (0.90 × 0.068 = 0.061 and 0.90 × 0.111 = 0.100, both
below 0.105). Rounding to 2 dp is repaired so that
`plateau + peak_decline + reacceleration = any_substantial_change` and
`continued_trend = 1 − any_substantial_change` hold exactly in the CSV.

**What the rule means now that the regime is a decline.** Converting the log bands to net
level changes against the anchor week:

| horizon | `peak_decline` | `continued_trend` | `plateau` | `reacceleration` |
|---|---|---|---|---|
| +1 | below −13.2% | −13.2% … +7.0% | +7.0% … +12.2% | above +12.2% |
| +2 | below −18.1% | −18.1% … +5.5% | +5.5% … +15.3% | above +15.3% |
| +3 | below −22.7% | −22.7% … +4.2% | +4.2% … +18.4% | above +18.4% |
| +4 | below −26.9% | −26.9% … +2.9% | +2.9% … +21.7% | above +21.7% |

So `continued_trend` now means "the decline persists at anything from much steeper to
just-about-flat"; `peak_decline` means the fall *accelerates* well past the current regime,
which under the four-regime scheme is the bin for "a peak has passed and the fall is now
sustained and steep"; `plateau` means the decline **stalls** and the curve ends above where
it is now, but not far enough above to be a rebound; `reacceleration` is a genuine rebound.

### 5.3 Result

**Cases**

| horizon | μ_k | band b_k | median rate ÷ W_now | P(rate > W_now) | continued | any | plateau | peak_decline | reacceleration |
|---|---|---|---|---|---|---|---|---|---|
| +1 | −3.7% | 0.105 | 0.978 | 0.42 | **0.65** | 0.35 | 0.10 | 0.14 | 0.11 |
| +2 | −7.3% | 0.127 | 0.957 | 0.38 | **0.60** | 0.40 | 0.15 | 0.15 | 0.10 |
| +3 | −10.8% | 0.149 | 0.931 | 0.35 | **0.55** | 0.45 | 0.18 | 0.18 | 0.09 |
| +4 | −14.2% | 0.171 | 0.900 | 0.32 | **0.52** | 0.48 | 0.19 | 0.21 | 0.08 |

**Deaths**

| horizon | μ_k | band b_k | median rate ÷ W_now | P(rate > W_now) | continued | any | plateau | peak_decline | reacceleration |
|---|---|---|---|---|---|---|---|---|---|
| +1 | −3.4% | 0.105 | 0.994 | 0.48 | **0.57** | 0.43 | 0.09 | 0.15 | 0.19 |
| +2 | −6.9% | 0.127 | 0.976 | 0.45 | **0.53** | 0.47 | 0.14 | 0.16 | 0.17 |
| +3 | −10.1% | 0.149 | 0.954 | 0.41 | **0.50** | 0.50 | 0.17 | 0.18 | 0.15 |
| +4 | −13.3% | 0.171 | 0.923 | 0.37 | **0.48** | 0.52 | 0.18 | 0.20 | 0.14 |

**Reading it.**

*Cases.* `continued_trend` — now meaning "the decline persists" — falls from 0.65 at +1 to
0.52 at +4, the ordinary erosion of a point-in-time regime call as the horizon lengthens.
`reacceleration` **falls** across horizons (0.11 → 0.08), the mirror image of the previous
round where it rose: a genuine rebound now has to overcome an established downward trend as
well as reach +21.6%, and the further out the horizon the larger the required net rise.
`plateau` **rises** (0.10 → 0.19): the decline stalling is exactly the risk that grows with
horizon, and it is the single most likely form of "something changed". `peak_decline` rises
to 0.21, i.e. there is roughly a one-in-five chance by +4 that the fall becomes much steeper
than the current regime. Because the regimes are defined on *reported* counts, part of the
`plateau` mass at +1/+2 is the dip-catch-up branch rather than transmission.

*Deaths.* `continued_trend` is lower than for cases at every horizon (0.57 → 0.48) and
`reacceleration` much higher (0.19 → 0.14) — and **most of that gap is the harmonisation
step**. The model records the counterfactual directly
(`turning_points_deaths_no_harmon_step` in `_draws.json`): on the 82% of paths with no step,

| horizon | continued | plateau | peak_decline | reacceleration | median rate ÷ W_now |
|---|---|---|---|---|---|
| +1 | 0.61 | 0.10 | 0.16 | 0.14 | 0.983 |
| +2 | 0.56 | 0.15 | 0.17 | 0.13 | 0.967 |
| +3 | 0.52 | 0.18 | 0.19 | 0.12 | 0.945 |
| +4 | 0.50 | 0.19 | 0.20 | 0.11 | 0.914 |

So of the published `reacceleration` of 0.19 at +1, about **0.05 is the harmonisation step**
and 0.14 is epidemiological — a much smaller artefact share than last round's 0.11 of 0.19,
because P fell 0.30 → 0.18. That is the intended behaviour, not a bug: the spec defines the
regimes on the reported series and states that reporting artefacts can legitimately change
them. A +314 one-week addition to a ~227/week base is, on the reported curve of new confirmed
deaths, unambiguously a substantial upward change — and a reader who wants the
transmission-only read has the counterfactual table above. The residual deaths
`reacceleration` of 0.11–0.14 above the cases figure of 0.08–0.11 is the ratio's own noise:
U_deaths = 0.111 against U_cases = 0.068.

Non-monotonicity across horizons is expected and permitted: these are point-in-time
probabilities, not cumulative ones. Here `continued_trend` happens to be monotone and
`reacceleration` monotone decreasing, which is a property of this round's regime, not a
constraint.

---

## 6. Deliverable 3.3 — Spillover

### 6.1 The base rate, and what the week changed

Uganda's last confirmed case in this outbreak was **2026-06-21**
(`data/processed/uganda/numerical_data_uganda_cases.csv`, cumulative stuck at 20; its
outbreak was declared over on 2026-07-28). **No land-border neighbour has reported a
confirmed BDBV case between then and the anchor** — 139 days, **19.857 weeks** — while DRC
ran 395–651 confirmed cases a week throughout (mean **497.2/week** over that stretch).

Two "half events" remain in that window, both importations that crossed or originated in
Uganda and that Uganda did not confirm (the Kenya index case, who transited Kampala by road
on 2 October and flew out of Entebbe on 3 October; Nigeria's index case, who travelled from
Uganda on 3 October and was confirmed in Abuja on 20 October; genomic sequencing shows the
two viruses almost identical apart from one base pair). Nothing inside this cutoff changes
the count: ECDC's updates of 6 and 9 November report Kenya still at nine confirmed cases
with its last on 20 October and six of nine recovered, and Nigeria still at one with 62
contacts and seven cleared. The count stays at **`OBS_EVENTS = 0.60`**.

```
Gamma(1.2, 9.0) prior on the weekly ANY hazard, updated with 0.60 events in 19.857 weeks
κ_raw = (1.2 + 0.60) / (9.0 + 19.857) = 0.06238 /week
κ     = 1.10 × 0.06238 × 0.9413 = 0.06459 /week
```

**The incidence scaling is new this round.** Because the hazard is allocated across
neighbours by a *normalised* share, the national weekly count cancels out of the allocation
entirely and enters only through κ. The previous round flagged this as an approximation; it
is now explicit: `κ` is multiplied by `(453 / 497.2)^0.65 = 0.9413`, using the same
sub-linear exponent as the allocation, so the 8.9% fall in weekly confirmed cases is a 5.9%
fall in the total hazard.

`KAPPA_UPLIFT` is **kept at 1.10**. Up: Yakoma (Nord-Ubangi), directly on the Ubangi facing
CAR, notified a confirmed case on 6 November, its first since the zone entered the affected
list on 28 October, in a province with no treatment centre and no isolation facility; Mahagi
(Ituri), opposite the Ugandan crossing at Goli, notified a new case on 4 November after a
reported interval; **the body of a 37-year-old man coming from Arua, Uganda was intercepted
at the Sans Plainte point of control (Ariwara) on 4 November**, i.e. cross-border movement
of potentially infectious material is still occurring in both directions despite the Ugandan
measures; the point-of-entry network degraded further (Magambe at a standstill with five of
Haut-Uélé's 12 control points not reporting, Bas-Uélé completeness 45–59%, South Kivu 56%
with Kavimvira, Kalundu Port and Baraka still having no isolation device and the only body
notified at Kavimvira on 4 November not swabbed, 620 travellers — 3.9% — refusing screening
in Haut-Uélé on 5 November with a 36% refusal rate at Bangwene); national alert yield at the
crossings fell to four to nine alerts a day for 256 000–324 000 travellers. Down: Uganda's
1 November border package remains in force (ECDC 9 November: port-of-entry screening and
"temporary travel bans to and from DRC"); Kenya's cluster is closing out; Nigeria's contacts
are clearing; South Sudan has targeted temperature screening and health declaration forms at
Juba and key entry points and Rwanda reinforced screening at its land crossings and at
Kigali airport; and the DRC incidence fall is now carried explicitly by the κ scaling rather
than hidden in the uplift.

### 6.2 Allocation across the nine neighbours

```
λ_i ∝ pressure_i^0.65 × (movement_i × entry_restriction_i)^0.75 × detection_i × exit_leak_i ,  normalised to κ
```

* **pressure_i** = weekly national confirmed cases (**453**, the week to the anchor) ×
  province share (Dirichlet, concentration 120, centred **Ituri 0.475, North Kivu 0.442,
  Haut-Uélé 0.060, Tshopo 0.012, Nord-Ubangi 0.006, Bas-Uélé 0.004, Sud-Ubangi 0.001**, from
  the 3–7 November split in §3.3, with Tshopo lifted above its reported 0.006 because the
  province is in a partial reporting blackout) × the share of that province's cases arising
  in health zones adjoining neighbour i × a relative under-ascertainment adjustment
  (Ituri 1.00, **North Kivu 1.15**, **Haut-Uélé 1.45**, **Tshopo 1.75**, Bas-Uélé 2.20,
  Nord-Ubangi 2.60, Sud-Ubangi 2.30) that converts reported cases into *true* border
  pressure. A floor of 0.8% of the national weekly count keeps every neighbour non-zero.
  The three raised adjustments are this round's main allocation change and each is tied to a
  named observation: Tshopo's 46–52% contact follow-up with Bafwasende's response stopped
  and two attempts to seize bodies by force; Haut-Uélé's struck Magambe crossing, nine of
  12 control points reporting, 36% screening refusal at Bangwene and blocked ring opening at
  Isiro; North Kivu's 73.4% follow-up with Kayna's, Vuhovi's and Lubero's contacts entirely
  unseen and an ADF attack emptying an observation site in Beni.
* **border shares**, from the active/silent health-zone list in `spread_summary.json`:
  Uganda {**Ituri 0.32** (raised from 0.30 — Mahagi live again, plus the Arua body at
  Ariwara), North Kivu 0.55}; South Sudan {Ituri 0.10, Haut-Uélé 0.25 — its active zones in
  the week were Isiro, Pawa, Wamba and Rungu, all central, with the border zones Dungu and
  Gombari still silent}; Rwanda {North Kivu 0.06}; CAR {Bas-Uélé 0.60, Nord-Ubangi 0.85,
  Sud-Ubangi 0.40, Haut-Uélé 0.08, Tshopo 0.05}; Republic of the Congo {Nord-Ubangi 0.15,
  Sud-Ubangi 0.40, Tshopo 0.15}; Burundi, Tanzania, Zambia, Angola: none (floor only).
* **movement_i** is measured only for Uganda (§1.1); the other eight are corridor judgments
  (Rwanda 0.45, Burundi 0.25, South Sudan 0.22, Rep. of the Congo 0.16, CAR 0.14,
  Tanzania 0.10, Zambia 0.08, Angola 0.08) and are flagged as unmeasured in §6.5.
* **entry_restriction_i** multiplies movement: **Uganda 0.70**, all others 1.00. It stays at
  0.70 rather than lower because the measures apply at *formal* crossings and the documented
  failure mode of this outbreak is informal movement — the Kenya index case crossed Uganda
  by road undetected under screening that was already in place, and a body from Arua reached
  a DRC control point inside the anchor week.
* **detection_i** = P(an importation becomes an officially confirmed, reported case):
  Uganda 0.86, Rwanda 0.80, Burundi/Tanzania/Zambia 0.55, Rep. of the Congo and CAR 0.50,
  Angola 0.45, South Sudan 0.35.
* **exit_leak_i** = P(an infected traveller leaves DRC undetected): CAR 0.95,
  Rep. of the Congo 0.85, South Sudan 0.75, Burundi/Tanzania/Zambia/Angola 0.70,
  Uganda/Rwanda 0.55.
* The **sub-linear exponents** (0.65 on pressure, 0.75 on movement) stop four factors that
  all favour Uganda from putting ~93% of the hazard on one neighbour, which would contradict
  WHO's assessment that CAR is at particularly high importation risk together with Uganda and
  South Sudan.

Resulting mean weekly hazards: Uganda 0.0487 (**75.4%** of κ), Rwanda 0.0058, South Sudan
0.0035, CAR 0.0023, Burundi 0.0014, Rep. of the Congo 0.0012, Tanzania 0.0007, Zambia
0.0006, Angola 0.0005. Mean border-pressure units: Uganda 195.5, South Sudan 31.4, Rwanda
13.8, CAR 12.5, Rep. of the Congo 4.2, the floor-only four 3.6 each.

### 6.3 Local transmission

```
P_local(k) = Σ_{j≤k} P(first import in week j) × P_onward,i × P(onward case confirmed within k−j weeks)
P_onward  : South Sudan 0.40, CAR 0.38, Rep. Congo 0.32, Uganda 0.30, Burundi 0.27, Rwanda 0.26,
            Tanzania 0.22, Zambia 0.20, Angola 0.20
confirm-by-lag : [0.03, 0.20, 0.50, 0.72]
```

Uganda's own experience calibrates `P_onward` (5 of its 20 cases were locally acquired); it
is held at 0.30 because a 21-day quarantine of returnees with a DRC travel history catches
part of an importation before it seeds onward cases. Kenya's cluster calibrates in both
directions: eight secondary cases from one importation, four of the nine Kenyan cases health
workers — but all eight tested positive **while already in quarantine**, so the chain stayed
traceable, and Kenya has reported no new case since 20 October. `P_local ≤ P_imported` is
enforced path-wise and again on the rounded CSV values.

### 6.4 ANY_NEIGHBOUR and the dependence assumption

The nine hazards share **one common lognormal factor** ζ ~ LN(−σ²/2, σ²) with
`SHARED_FACTOR_LOG_SD = 0.45`, applied to every neighbour's λ before the exponential. The
justification is that the nine are driven by the same unobserved things — DRC incidence and
its true-vs-reported gap, regional mobility, the regional screening posture — so they are
positively dependent, and a product-of-independent-survivals ANY would overstate the
probability that *at least one* neighbour sees a case. The factor is lognormal rather than,
say, a common Poisson shock because the uncertainty it represents is multiplicative on the
hazard. The result sits strictly inside the required bounds
`max_i p_i ≤ ANY ≤ min(1, Σ_i p_i)`, checked on the **rounded** CSV values in `_validate.py`:
for imported_case, max = 0.047/0.092/0.134/0.173, ANY = 0.062/0.119/0.173/0.222,
Σ = 0.063/0.123/0.181/0.236.

### 6.5 Result and the drivers I could not assess

| neighbour | imported_case +1 · +2 · +3 · +4 | local_transmission +1 · +2 · +3 · +4 |
|---|---|---|
| Uganda | 0.047 · 0.092 · 0.134 · 0.173 | 0.001 · 0.003 · 0.010 · 0.020 |
| Rwanda | 0.006 · 0.011 · 0.017 · 0.023 | 0.001 · 0.001 · 0.001 · 0.002 |
| South Sudan | 0.003 · 0.007 · 0.010 · 0.014 | 0.001 · 0.001 · 0.001 · 0.002 |
| Central African Republic | 0.002 · 0.005 · 0.007 · 0.009 | 0.001 · 0.001 · 0.001 · 0.001 |
| Burundi | 0.001 · 0.003 · 0.004 · 0.005 | 0.001 · 0.001 · 0.001 · 0.001 |
| Republic of the Congo | 0.001 · 0.002 · 0.004 · 0.005 | 0.001 · 0.001 · 0.001 · 0.001 |
| Tanzania | 0.001 · 0.001 · 0.002 · 0.003 | 0.001 · 0.001 · 0.001 · 0.001 |
| Zambia | 0.001 · 0.001 · 0.002 · 0.002 | 0.001 · 0.001 · 0.001 · 0.001 |
| Angola | 0.001 · 0.001 · 0.001 · 0.002 | 0.001 · 0.001 · 0.001 · 0.001 |
| **ANY_NEIGHBOUR** | **0.062 · 0.119 · 0.173 · 0.222** | **0.001 · 0.004 · 0.014 · 0.027** |

No probability is written below 0.001: impossibility is never asserted. Every figure is
about 8% below the previous round's, which is the κ incidence scaling (×0.941) and the extra
event-free week in the base rate (κ_raw 0.0646 → 0.0624) working together.

**Drivers I could not assess.** (i) Cross-border passenger volumes for the eight neighbours
other than Uganda — the repository's only measured PoE table is DRC→Uganda, so those eight
movement weights are judgments; (ii) informal and river crossings generally, and specifically
the Ubangi crossings facing CAR and Republic of the Congo, where Nord-Ubangi's and
Sud-Ubangi's traffic is unquantified and the Zongo control point is not operational;
(iii) each neighbour's *current* screening and laboratory readiness as a coverage rate —
ECDC describes South Sudan's and Rwanda's measures qualitatively but gives no coverage
denominator, and Kenya's is the only quantified non-DRC performance series in the repository
and Kenya is not a neighbour; (iv) how much of Uganda's formal-crossing restriction is
displaced into informal crossings rather than suppressed, which is the single biggest
uncertainty in the 0.70 entry factor and which the Arua body at Ariwara on 4 November
illustrates without quantifying; (v) the incubation state of any traveller already across a
border at the cutoff; (vi) whether Nigeria's index case was infected in Uganda or in DRC —
WHO records the source as unknown, which is why that event is counted as a fraction.

**DRC is the source country and appears in no neighbour row.** Kenya (9 cases), Nigeria
(1 case), Switzerland (1 medevac, 26 October), **the United Kingdom (1 medevac, 5–6
November)**, France and Germany have all recorded cases in this outbreak but share no land
border with DRC, so none is in this CSV.

---

## 7. Deliverable 3.4 — Underreporting (present-state nowcast at the anchor 2026-11-07)

The quantity is the share of true cases (by symptom onset) and true deaths (by date of death)
**up to 2026-11-07** that is **never** reported as confirmed. Reports still pending are not
underreporting; they are §8.

### 7.1 Deaths: community-death arithmetic

```
r_D = f_f · q_f + (1 − f_f) · q_c
```

* `f_f` = share of **true** deaths occurring in care, **N(0.175, 0.045)** truncated
  [0.08, 0.34], cut from 0.185. The *reported* facility share fell this week: INSP's own
  daily split for the six reported days 1–7 November gives **65 of 182 (35.7%)** deaths of
  confirmed cases inside treatment centres, against 39.2% over 28–31 October. Facility
  capacity also came under strain — the Mambowa general referral hospital (Biena, North
  Kivu) has its emergency department closed with 18 agents in quarantine and no alternative,
  only two of Haut-Uélé's eight treatment centres meet standards, and a family at Bolebole
  (Wamba) is opposing the transfer of a confirmed patient. The *true* facility share must
  still sit well below the reported one, because facility deaths are nearly all confirmed
  and community deaths are not.
* `q_f` = P(a death in care is reported as a confirmed death), N(0.930, 0.040).
* `q_c` = P(a community death becomes a confirmed death — alert raised **and** body swabbed
  **and** result returned), **N(0.405, 0.150)** truncated [0.10, 0.90], cut from 0.420 on an
  INSP record that is worse than a week earlier: Ituri carried out **53 of 90** burial alerts
  on 4 November (58.9%, against 72.5% on 30–31 October) with 49 bodies swabbed and **22
  post-mortem swab failures**, and 69 of 102 (67.6%) on 5 November with 75 of 84 swabbed and
  16 further failures; North Kivu 71 of 100 with 25 postponed and 69 swabbed on 4 November,
  64 burials and 61 swabs on 5 November; **Tshopo left seven bodies unswabbed on 3 November**
  before resuming at two/two and one/one; **Bas-Uélé could not carry out two complete safe
  burials at all** on 4 November; **South Kivu's only notified body, at Kavimvira, was not
  swabbed**; and Haut-Uélé could open no ring at Isiro on either day.
* The draws are re-weighted by a Gaussian likelihood on the **observed community share of
  reported deaths**, centred **0.643** with sd **0.060**. The datum is INSP's own daily
  split: 20/23 (1 Nov), 18/34 (3 Nov), 23/32 (4 Nov), 22/37 (5 Nov), 22/35 (6 Nov),
  12/21 (7 Nov) = **117 of 182 = 0.643** (it was 0.608 at the previous anchor). The sd is
  held at 0.060 both because the public statements still diverge three ways and because the
  six-day sample itself swings 0.53–0.87 day to day.

Weighted posterior medians: f_f **0.179**, q_c **0.378**, modelled community share of
reported deaths **0.650** (against the 0.643 datum).

**Why the result barely moves.** Lowering f_f shifts weight from the high-q_f branch to the
low-q_c branch and *lowers* r_D; but a higher observed community share is, within this
identification, evidence that q_c is *higher* than assumed (if community deaths were harder
to confirm, their share of reported deaths would fall, not rise), and the posterior duly
moves q_c up from 0.369 to 0.378. The two effects very nearly cancel, and `reporting_rate`
for deaths lands at **0.478** against last round's 0.479. The honest summary is: no material
change in death reporting completeness, with the *composition* shifting further toward
community deaths.

### 7.2 Cases: CFR triangulation, then the direct statements

```
r_C = r_D × CFR_true / CFR_reported
```

* `CFR_reported` is the **eventual** reported CFR among reported cases, approximated as
  deaths(anchor) / cases(anchor − L) with L ~ U{8,…,16} days. The crude same-day ratio
  5 323/10 920 = **0.4875** understates it (deaths are still pending among recent cases); the
  resolved-case ratio 5 323/(5 323+2 940) = **0.644** overstates it (recoveries are reported
  late). The lag grid runs 0.5111 (L=8) to 0.5423 (L=16); weighted median **0.5249**.
* `CFR_true` is the true **population** case fatality, N(0.395, 0.070) truncated [0.25, 0.58],
  spanning the two literature anchors that disagree by 13 points: the EClinicalMedicine
  evidence map's pooled historical BDBV CFR of **32.8% (95% CI 25.8–40.2)** — an *ascertained*
  CFR, therefore an upper bound on a true population CFR whose denominator also holds milder
  infections — against IDM's posterior median **infection fatality ratio 0.46**. Weighted
  posterior median **0.3809**.
* Two likelihoods are then applied to `r_C` directly: a Gaussian centred **0.333** with sd
  0.075 (Africa CDC "30 to 40 percent detected"; AP via PBS News "only about a third"), and a
  soft box on [0.25, 0.50] with softness 0.055 and weight 0.6 (WHO "two to four times";
  *Geographical* "three to four times").
* The community-death datum and the direct statements are evidence about the **same draw**, so
  a single joint weight `w = w_community × w_statement × w_box` is applied and **both metrics
  are read off the same weighted posterior**. That is what keeps the two rows mutually
  consistent and makes r_D/r_C = CFR_reported/CFR_true hold by construction
  (0.478/0.343 = 1.393 against 0.5249/0.3809 = 1.378, the small gap being 3-dp rounding of
  weighted quantiles).

**Why the one-week collapse in contact follow-up does not move this number.** 3.4 is a
nowcast of the share of *all* true cases to 2026-11-07 that is never confirmed — a cumulative
quantity over six months. One week of follow-up at 70–75% instead of 87% affects roughly 1/26
of the cumulative denominator, so it cannot move a 0.343 reporting rate by more than a few
thousandths. Where the deterioration *does* show, correctly, is in **3.5**, which is keyed to
the most recent cohort week: `unreported_this_week` for cases rises 0.840 → **0.860** and the
median mean delay 9.74 → **10.10 days**.

### 7.3 Result

| metric | quantity | lo90 | lo50 | **median** | hi50 | hi90 |
|---|---|---|---|---|---|---|
| cases | reporting_rate | 0.250 | 0.304 | **0.343** | 0.383 | 0.443 |
| cases | underreporting_rate | 0.557 | 0.617 | **0.657** | 0.696 | 0.750 |
| cases | underreporting_factor | 2.26 | 2.61 | **2.92** | 3.29 | 4.00 |
| deaths | reporting_rate | 0.351 | 0.424 | **0.478** | 0.533 | 0.617 |
| deaths | underreporting_rate | 0.383 | 0.467 | **0.522** | 0.576 | 0.649 |
| deaths | underreporting_factor | 1.62 | 1.87 | **2.09** | 2.36 | 2.85 |

The three quantities are monotone transforms of **one** distribution:
`underreporting_rate = 1 − reporting_rate` and `underreporting_factor = 1/reporting_rate`,
with the bounds swapped (lo90 of the rate maps from hi90 of the reporting rate). Checked at
all 19 levels in `_validate.py`.

Implied at the anchor: **~31 800 true cases** against 10 920 reported, **~11 140 true deaths**
against 5 323 reported, an implied true cumulative CFR of **0.350** — inside the
EClinicalMedicine 95% CI (0.258–0.402) and well below the ascertained 0.4875. ECDC's
statement of 9 November that the outbreak "is likely larger than currently reported, given
gaps in epidemiological information and limited contact follow-up" is qualitative
corroboration of the direction, and is the only new external statement on the subject inside
this cutoff. Two caveats on the implied totals, both one-directional: if the harmonised
Ituri basis is eventually adopted the implied true deaths would rise by ~314/0.478 ≈ 660; and
both numerators exclude the reports still pending from the most recent cohorts (§8), so both
implied totals are, if anything, slightly low.

### 7.4 Signals I could not assess

(i) No serological or capture–recapture study of this outbreak exists in the repository, so
there is no direct estimate of unascertained infections — the one seroprevalence item (medRxiv
2026.10.20.26366019, 22 October 2026) is pre-outbreak, from different provinces, and its
authors state explicitly that seroreactivity on that assay is not confirmed infection;
(ii) the `national_cumulative_suspected_cases` column has been blank since early August, so
"suspected cases never tested" cannot be quantified nationally — only the daily
alert-investigation rates, which are themselves incomplete (several provinces transmitted no
alert or contact data at all on individual days of the anchor week);
(iii) no age/sex breakdown of deaths is published, so differential ascertainment by group is
unassessable; (iv) `national_suspected_cases_under_investigation` is empty for the whole
post-August series; (v) care-seeking avoidance is documented qualitatively (the Bolebole
family refusing transfer, the Isiro ring blocked by resistance, the Haut-Uélé population's
stated complaint about care quality, the Butembo pastor broadcasting against the prevention
measures) but never with a denominator.

---

## 8. Deliverable 3.5 — Late reporting (cohort week 2026-11-02 → 2026-11-08)

`current_week_ending = 2026-11-08`, the latest Sunday on or before the forecast date. The
cohort is the cases (by symptom onset) and deaths (by date of death) of those seven days
**that will eventually be reported as confirmed** — the recoverable delay only. What never
arrives is §7; the two partition the missing reports with no overlap. Note the cohort window
extends one day past the last observed date in the series (2026-11-07): that is by design,
since the cohort is defined by onset/death date, not by report date.

### 8.1 Delay model

**Cases** — a four-component mixture of onset → appearance as a confirmed case:

| component | share | mean (d) | sd (d) | what it is |
|---|---|---|---|---|
| fast | **0.26 ± 0.07** | 4.5 | 2.5 | already a listed contact under follow-up |
| mid | remainder | **8.5** | 4.0 | community alert → investigation → sampling → laboratory |
| slow | 0.25 ± 0.07 | 15.0 | 8.0 | detected only at or after death, or retrospectively |
| reconciliation | 0.05 ± 0.025 | 26.0 | 14.0 | added only at a later data reconciliation |

The *fast* share is cut 0.30 → 0.26 because it is precisely the component that depends on a
case already being under follow-up when it falls ill, and follow-up collapsed inside the
cohort week (84.0% → 69.8%, with Tshopo at 46–52% and whole health zones' contacts entirely
unseen). The *mid* mean is raised 8.0 → 8.5 days because the bottleneck legs got worse, not
the laboratory one: WHO reports only 53.1% of investigated suspected cases isolated and
transferred over 26 October – 1 November, and point-of-entry transfer of validated live
alerts ran 50% on both 3 and 4 November. Each component mean carries a lognormal multiplier
with log sd 0.22.

**Deaths** — three components: fast **0.34 ± 0.08** (mean 1.5 d — the person was already a
confirmed case or died in a treatment centre), slow (mean 5.5 d — community death needing a
post-mortem swab, transport and confirmation), reconciliation 0.07 (mean 26 d). The fast
share is cut 0.36 → 0.34 because deaths inside treatment centres are 35.7% of reported
confirmed deaths over the anchor week (65 of 182) against 38.9% for WHO's 12–18 October week.
The reconciliation share is **held** at 0.07 rather than cut: the Ituri +314 has not landed,
but the mechanism is unambiguously live (ECDC: "under continuous review and harmonisation";
the 2026-07-22 national reconciliation of +369 cases and +236 deaths; Haut-Uélé's cumulative
deaths raised 30 → 34 by harmonisation on 2 August; North Kivu +23 deaths in a day on
2 August on retrospective reclassification).

Median mean delay: **cases 10.10 days, deaths 5.63 days** (9.74 and 5.55 last round).

### 8.2 Result (medians; 90% intervals in brackets)

| metric | quantity | h | median |
|---|---|---|---|
| cases | unreported_this_week | 0 | **0.860** [0.789 – 0.915] |
| cases | late_report_fraction | +1 | **0.476** [0.374 – 0.560] |
| cases | late_report_fraction | +2 | 0.234 [0.153 – 0.306] |
| cases | late_report_fraction | +3 | 0.082 [0.044 – 0.133] |
| cases | late_report_fraction | +4 | 0.033 [0.014 – 0.062] |
| cases | still_unreported_fraction | +1 | **0.382** [0.254 – 0.523] |
| cases | still_unreported_fraction | +2 | 0.147 [0.074 – 0.249] |
| cases | still_unreported_fraction | +3 | 0.062 [0.024 – 0.130] |
| cases | still_unreported_fraction | +4 | **0.029** [0.009 – 0.070] |
| deaths | unreported_this_week | 0 | **0.589** [0.494 – 0.687] |
| deaths | late_report_fraction | +1 | **0.443** [0.384 – 0.496] |
| deaths | late_report_fraction | +2 | 0.083 [0.034 – 0.155] |
| deaths | late_report_fraction | +3 | 0.022 [0.009 – 0.048] |
| deaths | late_report_fraction | +4 | 0.013 [0.004 – 0.023] |
| deaths | still_unreported_fraction | +1 | **0.141** [0.070 – 0.246] |
| deaths | still_unreported_fraction | +2 | 0.058 [0.021 – 0.105] |
| deaths | still_unreported_fraction | +3 | 0.033 [0.009 – 0.069] |
| deaths | still_unreported_fraction | +4 | **0.020** [0.004 – 0.050] |

The identities `unreported_this_week = Σ late_report_+k + still_unreported_+4` and
`still_unreported_+k = unreported_this_week − Σ_{j≤k} late_report_+j` hold **exactly on every
scenario** (maximum path-wise residual 1.1 × 10⁻¹⁶). Quantiles are then taken of the
scenarios, so at the median level the first identity is off by +0.006 (cases) and +0.008
(deaths) — expected, and reported rather than papered over. At every quantile level
`still_unreported` is non-increasing in k and ≤ `unreported_this_week`; enforced in the writer
and checked in `_validate.py`.

### 8.3 Reading

Deaths backfill about twice as fast as cases (mean delay 5.6 d vs 10.1 d) and start from a
much lower right-truncation (0.589 vs 0.860), because a large share of deaths belong to
people who were already confirmed cases, whereas a case must first be found. By +4, 97.1% of
the cases that will *ever* be reported and 98.0% of such deaths have arrived — a share of the
*eventually reported* cohort, not of the true cohort (§9.3). The movement from last round is
all in the direction the week's evidence points: cases are slower to arrive (0.840 → 0.860
unreported at week end) because case finding, not laboratory throughput, is what broke.

**Signals I could not assess.** (i) The repository contains no line list, so the delay
distribution cannot be estimated from onset-to-report pairs — it is built from the component
structure above and the operational evidence, not fitted; (ii) no reporting-delay distribution
is published for this outbreak by INSP or WHO; (iii) the reconciliation component's share
rests on three observed events (2026-07-22 nationally, the early-August provincial
harmonisations, and the 2026-10-29 Ituri exercise that has *not* been banked); (iv) whether
the Tshopo stoppage and the Haut-Uélé strike will produce a *catch-up* release or a permanent
loss of those notifications is genuinely unknown, and is handled in §4.5 as a 45% catch-up
rather than being pushed into the delay distribution; (v) how many of the contacts that went
unseen in the anchor week will later be found as community cases or swabbed community deaths,
rather than never — the split that decides whether the lost notifications belong in 3.5 or
in 3.4.

---

## 9. Cross-deliverable coherence (Step 4)

All arithmetic in this section is produced by `_coherence.py` from the five written CSVs and
the model JSONs; the printed output is in `_coherence.json`.

### 9.1 Numbers ↔ turning points

They come from **one** object: the 400 000-path predictive distribution in `_draws.json`.
`_model.py` computes the Numbers quantiles and the regime probabilities in the same function,
from the same `newC`/`newD` arrays, with the same day-of-week exposures and the same `W_now`.
No path is classified by its median; every path is binned and the weights summed. The
assertion `abs(mean(gC)·7 − gC_bma) < 2e-3` guarantees the regime line μ_k is the same trend
the paths carry.

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| cases median weekly-equivalent | 446 | 436 | 424 | 410 |
| cases median ÷ W_now (456) | 0.978 | 0.957 | 0.931 | 0.900 |
| cases P(rate > W_now) | 0.42 | 0.38 | 0.35 | 0.32 |
| cases `continued_trend` | 0.65 | 0.60 | 0.55 | 0.52 |
| deaths median weekly-equivalent | 226 | 222 | 217 | 210 |
| deaths median ÷ W_now (227) | 0.994 | 0.976 | 0.954 | 0.923 |
| deaths P(rate > W_now) | 0.48 | 0.45 | 0.41 | 0.37 |
| deaths `continued_trend` | 0.57 | 0.53 | 0.50 | 0.48 |

The harmonisation step is in **both**: it is in `newD`, so it widens the Numbers upper
quantiles for deaths *and* it produces the deaths `reacceleration` mass of §5.3. The two
could not disagree about it even in principle, because there is only one array. The same is
true of the dip: the catch-up branch both lifts the Numbers `+1` upper quantiles and supplies
part of the `plateau` mass at +1/+2.

### 9.2 Numbers ↔ underreporting

The Numbers forecast **reported** counts, so ascertainment enters them only as *drift*, and
**stable ascertainment is assumed** (`ASCERT_DRIFT_MEAN_DAY = 0`, sd 0.0022/day — a symmetric
±1.5 %/week band at 1 sd). Nothing in 3.4 is applied as a multiplier to 3.1; 3.4 describes the
*level* of ascertainment at the anchor and 3.1 assumes that level persists. The one-week
collapse in contact follow-up is modelled in 3.1 as a *notification* suppression with partial
catch-up (§4.5) and in 3.5 as a lengthened delay — not as a change in the long-run 3.4 level,
for the arithmetic reason given in §7.2.

The death-to-case relationship stays consistent with the two metrics' **different** reporting
rates. Deaths are reported 0.478/0.343 = **1.39×** as completely as cases, so the reported CFR
must sit well above the true one, and it does:

| | anchor | +1 | +2 | +3 | +4 |
|---|---|---|---|---|---|
| reported new deaths : cases | 0.486 (obs) | 0.511 | 0.509 | 0.512 | 0.512 |
| reported **cumulative** CFR | 0.4875 | 0.488 | 0.490 | 0.491 | 0.493 |
| implied **true** cumulative CFR | 0.350 | 0.351 | 0.351 | 0.352 | 0.354 |

The implied true CFR moves by 0.004 across four weeks and stays inside the EClinicalMedicine
95% CI (0.258–0.402) throughout — i.e. the Numbers path does not quietly imply a drift in
ascertainment that 3.4 denies. Part of that 0.004 is the harmonisation mixture rather than
epidemiology: it is a change in the *reported* numerator at an unchanged true denominator. On
the 82% of paths with no step, median cumulative deaths are 5 580 / 5 802 / 6 018 / 6 228
against median cumulative cases of 11 429 / 11 867 / 12 294 / 12 708, i.e. a reported
cumulative CFR of 0.488 / 0.489 / 0.489 / **0.490** rather than 0.488 / 0.490 / 0.491 /
**0.493** — so about three quarters of the apparent CFR drift across the window is the step,
and only ~0.002 is the ρ path. The new deaths:cases ratio rising from the observed 0.486 to
~0.511 is the OU reversion of ρ₀ = 0.4993 toward ρ̄ = 0.5044 plus the +0.21 %/wk drift, not a
severity change.

### 9.3 Late reporting ↔ underreporting

They **partition** the missing reports: 3.4 is what never arrives, 3.5 the delay among what
does. The 3.5 delay distribution is explicitly *conditional on eventual reporting*, so there
is no double counting. Assuming the cohort week's ascertainment matches 3.4, the implied share
of the cohort's **true** events reported by +k is `reporting_rate × (1 − still_+k)`:

| metric | at week end | +1 | +2 | +3 | +4 | never | still pending at +4 |
|---|---|---|---|---|---|---|---|
| cases | 0.048 | 0.212 | 0.293 | 0.322 | **0.333** | 0.657 | 0.010 |
| deaths | 0.196 | 0.411 | 0.450 | 0.462 | **0.468** | 0.522 | 0.010 |

Each row sums to 1.000000 (never + reported-by-+4 + still-pending-at-+4). Plausibility: by
four weeks out, 33.3% of the cohort week's true cases and 46.8% of its true deaths have been
reported as confirmed — essentially the 3.4 reporting rates (0.343 and 0.478) minus the ~1%
of each still in the pipeline. That is the right shape: a cohort four weeks old should have
realised nearly all of its recoverable delay, so its reported share should converge on the
long-run ascertainment rate. It does. Note the deliberate asymmetry between the two
deliverables this round: 3.4 barely moves (cases 0.342 → 0.343) while 3.5 moves clearly
(cases 0.840 → 0.860 unreported at week end, delay 9.74 → 10.10 d). That is the correct place
to put a one-week deterioration in case finding — in the *recent cohort's* delay, not in the
six-month cumulative ascertainment.

The 314-death harmonisation sits in **neither** cell and is accounted for explicitly: it is
not "never reported" (3.4 counts a death as reported if it is *ever* confirmed, and r_D is
built from confirmation probabilities, not from the published count), and it is not in the
3.5 cohort because it backfills deaths that occurred weeks earlier. It enters only 3.1/3.2,
as a reporting-basis event, and 3.5 only through the reconciliation share.

### 9.4 Late reporting ↔ numbers

Late reports arriving inside the horizon windows **are** part of the reported counts in 3.1.
The two are kept consistent by construction: the Numbers model forecasts the *reported* series
directly, and in a stationary-delay regime the weekly reported count equals the weekly
eventually-reported cohort, so the delay distribution shifts no level. What 3.1 has to price
is the **departures** from stationarity, and it prices exactly the ones 3.5 identifies — the
anchor-week suppression with its persistence and 45% catch-up, a further new stoppage, the
generic reconciliation release, and the dated Ituri harmonisation step for deaths — giving
mean weekly multipliers of **0.9872, 1.0037, 1.0076, 1.0060** plus the additive deaths step.
The 3.5 reconciliation components (5% of cases, 7% of deaths, mean 26 days) are the same
mechanism seen from the cohort side, and the lengthened case delay (10.10 d) is the same
object as the dip's persistence.

**Reading the recent dip in light of 3.5.** The series carries three distinct things that
could be called a dip, and they are not the same:

1. **Publication gaps.** 2026-10-07/08 carry rows with blank values; the 10-09 row cleared
   them as a 3-day increment of 186 cases and 110 deaths (62.0 and 36.7 per day, in line with
   10-06's 63 and 10-10's 64). 2026-11-02 carries **no row at all**; the 11-03 row is a 2-day
   increment of 136 cases and 72 deaths (68.0 and 36.0 per day, in line with 11-01's 65 and
   11-04's 73). Both are gaps, not dips in events and not backlog surges, and both are handled
   as exposure intervals everywhere.
2. **The single low day 2026-11-07** (42 cases, 21 deaths; INSP's own N°177 calls it a 42.3%
   decrease on the previous day, with positivity 9.7%). A single Saturday at 42 against a
   day-of-week-adjusted expectation of 64.9 is **1.7 sd** on a negative binomial with
   k = 34.1 (sd 13.7) — low, but well inside the noise — and the Saturday day-of-week factor
   is 1.002, so it is not a weekend artefact. It is not read as a turn on its own.
3. **The anchor-week fall itself** (503 → 453 cases, 262 → 220 deaths), which *is* the object
   the dip model prices, at P = 0.55, 5.5% central loss, 70% persistence into +1 and 45%
   catch-up. §3.2 sets out the evidence on both sides.

### 9.5 Spillover ↔ the rest

Same anchor (2026-11-07), same hotspot read, same weekly count. 3.3's border pressure term is
built from **the same 453 confirmed cases in the anchor week** that 3.1 starts from, and
scales as pressure^0.65; κ is now additionally scaled by
`(453 / 497.2)^0.65 = 0.9413` against the base-rate period's mean weekly count. If the
reported series follows the Numbers medians (446, 436, 424, 410 per week), each neighbour's
hazard would scale by a further **×0.990, ×0.975, ×0.958, ×0.937** over +1…+4 — a 6.3% fall
by +4, which the fixed-κ treatment does not apply. That is an approximation that very
slightly **over**-states the +4 figures; it is noted rather than hidden, and it is smaller
than last round's because κ now starts from the anchor-week count rather than from a stale
higher one.

The DRC trajectory enters each neighbour through its *own* border, not through the national
total. Uganda's hazard is 75.4% of the ANY hazard because the pressure facing it is 195.5 of
the ~272 total border-pressure units: 32% of Ituri's cases and 55% of North Kivu's arise in
zones adjoining Uganda, and the two live facts of the week on that axis — Mahagi's new case
on 4 November and the body from Arua intercepted at Ariwara the same day — are both on it.
CAR's hazard is small in absolute terms but carries the highest *per-reported-case* weight in
the model (Nord-Ubangi ascertainment adjustment 2.60, Sud-Ubangi 2.30, Bas-Uélé 2.20, exit
leak 0.95), which is exactly the §3.3/§4.7 read that those provinces' reported counts
understate their true pressure most — and Yakoma, on the Ubangi facing CAR, notified a case
on 6 November.

Conversely, the turning-point picture (§5.3: cases `reacceleration` *falling* to 0.08 by +4
and `continued_trend` meaning a continued decline) is what makes the spillover probabilities
rise across horizons **more slowly** than a flat epidemic would imply — the opposite of last
round, and the direct consequence of the same trend. The week-+1 suppression in 3.1/3.2 has
no effect on 3.3, correctly: a strike suppresses *notifications*, not *travel*, and INSP
recorded 256 000–324 000 travellers a day through the monitored crossings in the same week.
The deaths harmonisation step likewise has no spillover effect: it changes a published
cumulative, not an infection.

---

## 10. What changed this round, and why

| | 2026-11-03 | **2026-11-10** | why |
|---|---|---|---|
| anchor | 10-31: 10 467 / 5 103 | **11-07: 10 920 / 5 323** | seven more days of series |
| anchor week | 503 cases / 262 deaths | **453 / 220** | the series turned down |
| scored +1 of the previous round | — | cases pct 23.8, deaths pct **8.0** | it over-predicted, the first such round |
| calibration shrink | 0.35 | **0.12**, and the correction is now **negative** | the sign of the measured bias reversed in the two corrected rounds |
| central case growth | +1.48 %/wk | **−3.42 %/wk** | BMA fell to −2.76 %/wk and the correction to −0.66 %/wk |
| Rt proxy on the reported series | 1.032 | **0.925** | the above, at Tg = 15.3 d |
| +4 new cases median | 519 | **410** | the above |
| +4 new deaths median | 279 | **210** | cases, plus ρ₀ 0.4993 just below ρ̄ 0.5044 |
| week-+1 reporting event | strike, P 0.55, 4.5% loss | **anchor-week dip**, P 0.55, 5.5% loss, 70% persistence, 45% catch-up | the fall is two-sided and must be modelled as such |
| harmonisation step | P 0.30, +269 | **P 0.18, +314** | seven more SitReps on the un-harmonised basis; ECDC states it twice; size corrected to INSP's own +314 |
| NPI effect | 1.5 %/wk from day 7, P 0.45 | **1.0 %/wk from day 0, P 0.40** | the lag has elapsed, so part of it is already in the fitted trend |
| cases turning points | reaccel rising 0.11 → 0.19 | **reaccel falling 0.11 → 0.08; plateau rising 0.10 → 0.19** | the regime is now a decline, so a stall is the live departure |
| underreporting (cases / deaths) | 0.342 / 0.479 | **0.343 / 0.478** | a one-week signal cannot move a six-month cumulative |
| late reporting, cases unreported | 0.840, delay 9.74 d | **0.860, delay 10.10 d** | this is where the follow-up collapse belongs |
| ANY_NEIGHBOUR imported +4 | 0.241 | **0.222** | κ incidence scaling ×0.941 and one more event-free week |
| κ treatment | fixed | **scaled with DRC incidence** | the national count otherwise cancels out of the allocation |

---

## 11. Self-check (`_validate.py`, run on the written CSVs)

```
[anchor] 2026-11-07: confirmed cases 10920, confirmed deaths 5323
         (data/processed/DRC_numerical_data_daily.csv)
[numbers] forecasts/all/numbers/2026-11-10_full.csv  16 rows
    cases   new medians  509  436  424  410   cumulative medians  11429 11867 12294 12708
    deaths  new medians  260  222  217  210   cumulative medians   5583  5810  6038  6262
[turning_points] forecasts/all/turning_points/2026-11-10_full.csv  40 rows
    cases   continued 0.65 0.60 0.55 0.52 | any 0.35 0.40 0.45 0.48 | plateau 0.10 0.15 0.18 0.19
            | peak 0.14 0.15 0.18 0.21 | reaccel 0.11 0.10 0.09 0.08
    deaths  continued 0.57 0.53 0.50 0.48 | any 0.43 0.47 0.50 0.52 | plateau 0.09 0.14 0.17 0.18
            | peak 0.15 0.16 0.18 0.20 | reaccel 0.19 0.17 0.15 0.14
[spread] forecasts/all/spread/2026-11-10_full.csv  80 rows
    ANY imported 0.062 0.119 0.173 0.222 | ANY local 0.001 0.004 0.014 0.027
    | Uganda imported 0.047 0.092 0.134 0.173
[underreporting] forecasts/all/underreporting/2026-11-10_full.csv  6 rows
    cases   reporting_rate median 0.343 [90% 0.250-0.443]  factor median 2.92
    deaths  reporting_rate median 0.478 [90% 0.351-0.617]  factor median 2.09
[future_underreporting] forecasts/all/future_underreporting/2026-11-10_full.csv  18 rows
    cases   unreported_this_week median 0.860; sum(late medians)+still_+4 = 0.854
            (median-level residual +0.006; path-wise identity exact)
    deaths  unreported_this_week median 0.589; sum(late medians)+still_+4 = 0.581
            (median-level residual +0.008; path-wise identity exact)
[frame] forecast_date, anchor_date, days_from_anchor and horizon_date identical
        across every CSV that carries them

ALL CHECKS PASSED
```

What the validator asserts, item by item:

* **Frame** `forecast_date` 2026-11-10 and `anchor_date` 2026-11-07 in every row of every CSV;
  `days_from_anchor` 8/15/22/29 and `horizon_date` 2026-11-15 / 11-22 / 11-29 / 12-06 at
  +1…+4 in every CSV that carries them; `current_week_ending` 2026-11-08 with
  `horizon_week_ending` = `current_week_ending` + 7k, equal to `horizon_date` at the same +k;
  all four horizon dates are Sundays; the anchor values match the in-repo series exactly.
* **Numbers** 16 rows; headers exact; all 19 quantiles ascending in every row; non-negative
  integers; cumulative ≥ anchor and non-decreasing across horizons at every quantile level;
  `+1` cumulative = anchor + `+1` new at **all 19 levels** for both metrics.
* **Turning points** 40 rows; probabilities in [0,1] at exactly 2 dp;
  `plateau + peak_decline + reacceleration = any_substantial_change` and
  `continued_trend + any_substantial_change = 1` exactly, for both metrics at all four
  horizons; the regimes are those of **new** cases and **new** deaths, each from its own
  series, and both come from the same 400 000 paths as the Numbers.
* **Spillover** 9 neighbours + ANY_NEIGHBOUR, 2 events, 4 horizons = 80 rows; DRC is
  `source_countries` and appears in **no** neighbour row; non-decreasing across +1…+4;
  `local ≤ imported` everywhere; `max_i p_i ≤ ANY ≤ min(1, Σ_i p_i)` for both events at all
  four horizons, checked on the rounded values; 3 dp; floor 0.001.
* **Underreporting** 6 rows; `underreporting_rate = 1 − reporting_rate` and
  `underreporting_factor = 1/reporting_rate` with bounds swapped, at all 19 levels for both
  metrics; `reporting_rate ∈ (0, 1]`; rates 3 dp, factor 2 dp.
* **Late reporting** 18 rows; fractions in [0, 1] at 3 dp; the two identities exact on every
  scenario (max residual 1.1 × 10⁻¹⁶) and off by +0.006 / +0.008 at the median level, as
  expected from quantiles of scenarios; `still_unreported` non-increasing in k and ≤
  `unreported_this_week` at every quantile level.
* **Numerical dependencies** `gammaln` and `gammainc_P` implemented in numpy because scipy is
  unavailable; `gammainc_P` unit-tested against closed forms on every run (max error
  7.8 × 10⁻¹⁶, printed by `_underreporting.py`).
* **Traceability** every current-outbreak figure traces to `data/processed/`,
  `data/*-summaries/` or `data/web_research/` in this repository; every web input in §1.2
  carries its source, URL and date; no forecast value is typed by hand — all five CSVs are
  written by `_write_csv.py` from the four model JSONs.
