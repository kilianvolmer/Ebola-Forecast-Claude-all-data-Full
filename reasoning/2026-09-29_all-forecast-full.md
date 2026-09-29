# 2026 Bundibugyo virus disease (DRC) — combined five-deliverable forecast, 2026-09-29

One pass, one shared frame, one Monte Carlo. All five CSVs are read off the same 100,000
simulated paths and the same reporting-rate draws, so the Step-4 coherence relations hold
structurally rather than by hand-adjustment.

| deliverable | file |
|---|---|
| 3.1 numbers | `forecasts/all/numbers/2026-09-29_full.csv` (16 rows) |
| 3.2 turning points | `forecasts/all/turning_points/2026-09-29_full.csv` (40 rows) |
| 3.3 spillover | `forecasts/all/spread/2026-09-29_full.csv` (80 rows) |
| 3.4 underreporting (nowcast) | `forecasts/all/underreporting/2026-09-29_full.csv` (6 rows) |
| 3.5 late reporting (backfill) | `forecasts/all/future_underreporting/2026-09-29_full.csv` (18 rows) |

Code (re-runnable, seed `20260929`, pure standard-library Python):

* `reasoning/2026-09-29_all-forecast-full_fit.py` — series integrity, weekly aggregation,
  day-of-week factors, negative-binomial log-linear trend fits over eight nested windows,
  growth→R, provincial and community-death decomposition, laboratory indicators. Writes `…_fit.json`.
* `reasoning/2026-09-29_all-forecast-full_model.py` — the shared 100,000-path Monte Carlo that
  produces all five deliverables plus the CFR deconvolution and the spillover calibration.
  Writes `…_frame.json` and `…_draws.json`.
* `reasoning/2026-09-29_all-forecast-full_write_csv.py` — CSV writer (rounding and coherence
  enforcement only; no forecast value is typed in).
* `reasoning/2026-09-29_all-forecast-full_validate.py` — **849 automated checks, all pass.**

---

## 1. Sources

### 1.1 Outbreak data — in-repo only (no current-outbreak figure is taken from the web)

| file | what was taken |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | INSP SitRep daily national cumulative confirmed cases / deaths, 2026-05-14 → **2026-09-26** (**8,067 / 3,901**). Verified strictly monotone in both metrics over the whole series (`…_fit.py` prints `non-monotone steps: [] []`) |
| `data/spread-summaries/spread_summary.json` | INSP SitRep **N°129–135** (reporting days 2026-09-20 → 09-26): daily provincial case splits, community-death / intra-CTE death splits, health-zone counts, Dungu and Sud Ubangi narrative, WHO external situation report 19 (data as of 2026-09-20). Cumulative totals reconcile **exactly** with the daily CSV on every one of those seven days (7,733/3,732; 7,773/3,759; 7,820/3,779; 7,890/3,799; 7,946/3,833; 7,989/3,852; 8,067/3,901) |
| `data/context-summaries/context_summary.json` | national and provincial laboratory volume/positivity by day, contact-follow-up rates and denominators, alert-cascade counts, investigation→referral gap, point-of-entry indicators, treatment-centre occupancy, security constraints, WHO two-week invasion-risk forecast |
| `data/npi-summaries/npi_summary.json`, `data/pharma-summaries/pharma_summary.json` | vaccination coverage and stock position by province, PARTNERS and EBO-PEP enrolment, treatment-centre construction, safe-burial and swab performance |
| `data/processed/uganda/numerical_data_uganda_{cases,numerical_values}.csv`, `…_metadata.json` | Uganda MoH dashboard snapshot as of 2026-07-28 ("Updated 63 days ago"): **20 confirmed cases, 2 deaths, 15 imported, 5 local**, last confirmed case **2026-06-21**, 821/831 contacts completed 21-day follow-up. Used for the Uganda spillover hazard only |
| `data/raw/bdbv2026_mobility_data/data/cross-border-movements/processed/cross_border__poe_passengers__static.csv` + `data/processed/README_bdbv2026_mobility_data.md` | Uganda-bound point-of-entry passenger volumes by DRC health zone (Imperial College MRC GIDA, snapshot 2026-05-18): Kamango/Busunga 1,308 daily, Mutwanga/Mpondwe 1,047, Mahagi/Goli 593, Aru/Vurra 566, Ariwara/Odramacaku 448, Boga/Ntoroko 264, Binza/Busanza 131 |
| `data/raw/bdbv2026_mobility_data/data/{IDP,flowminder,osrm}` | internal displacement and relocation matrices; used qualitatively for the relative neighbour weights |
| `data/web_research/{flexible,effectiveness,acceptance,other_findings}_summary.json` | WHO 2nd IHR EC report (28 Aug 2026): 3–4× under-ascertainment and the BVD readiness self-assessment scores; EID 2007 BDBV reanalysis; EClinicalMedicine pooled CFR; Chamla et al. spillover ranking; Tambe laboratory-indicator framework; UNICEF regional preparedness report |
| `forecasts/all/*/2026-09-22_full.csv`, `reasoning/2026-09-22_all-forecast-full.md` | the previous round, used **only** as a prior and for calibration feedback (§10.6) |

**One in-repo inconsistency, recorded and not used.** `DRC_numerical_data_daily.csv` carries
453 / 446 / 474 in `national_suspected_cases_in_isolation` for 2026-09-23/24/25. The INSP
narrative in `spread_summary.json` gives those same three numbers as the **national samples
analysed** on those days (453, 446, 474) and gives patients in isolation as 893 / 848 / 828.
That column is therefore mis-parsed on those three days. It does not touch this forecast, which
uses only `national_cumulative_confirmed_cases` and `national_cumulative_confirmed_deaths`.

### 1.2 Methods and parameters — web (cited; **method / parameter only**, accessed 2026-09-29)

| source | used for |
|---|---|
| Wallinga & Lipsitch, *Proc R Soc B* 274:599 (2007) — <https://royalsocietypublishing.org/doi/10.1098/rspb.2006.3754> | `R = (1 + r·Tg/κ)^κ` with a gamma generation interval, `κ = (Tg/sd)² = 2.707` |
| WHO Ebola Response Team, *NEJM* 371:1481 (2014) — <https://www.nejm.org/doi/full/10.1056/NEJMoa1411100> | generation interval = serial interval, mean **15.3 d, sd 9.3 d** |
| Nash et al., *Lancet Infect Dis*, 7 Aug 2024 — <https://www.thelancet.com/article/S1473-3099(24)00374-8/abstract> | pooled EVD serial interval 15.4 d, incubation 8.5 d, **symptom-onset-to-death 9.3 d** — the shape of the onset→post-mortem-confirmation delay in 3.5 |
| Lloyd-Smith et al., *Nature* 438:355 (2005) — <https://www.nature.com/articles/nature04153> | negative-binomial offspring law; `P(no onward case) = (1 + R/k)^−k` |
| Althaus, *Lancet Infect Dis* 15:507 (2015) — <https://www.thelancet.com/journals/laninf/article/PIIS1473-3099(15)70135-0/fulltext> | EVD offspring dispersion **k = 0.18** |
| Höhle & an der Heiden, *Biometrics* 70:993 (2014) — <https://academic.oup.com/biometrics/article-abstract/70/4/993/7419962> | reporting-triangle nowcasting under right truncation — the `ρ_k` structure in 3.5 |
| Chamla et al., *Lancet Infect Dis*, 25 Jun 2026 — <https://www.thelancet.com/journals/laninf/article/PIIS1473-3099(26)00320-8/fulltext> (PubMed 42349475; press summary <https://www.eurekalert.org/news-releases/1133585>) | **structure only** for 3.3: daily Poisson importation hazard = infectious prevalence × mobility × control. Its 12-week probabilities (Uganda 94.2%, South Sudan ≈70%) are used only as a *relative ranking* prior, not as levels — they were calibrated in early June at ~600 cumulative cases |
| medRxiv preprint, posted 28 Jul 2026 — <https://www.medrxiv.org/content/10.64898/2026.07.28.26359159v1.full> | rolling-origin evaluation of short-term forecast models on **this** outbreak: 80% predictive-interval coverage before recalibration was 66.7% (7-d cases), 41.0% (14-d cases), 33.3% (7-d deaths) — i.e. published intervals have been systematically **too narrow**; optimal blend weight on the 7-day-mean baseline w≈0.8–0.9 for cases, ≈0.5–0.6 for deaths. Both findings are acted on (§5, §10.6) |
| epiforecasts *BVDOutbreakSize* — <https://epiforecasts.io/BVDOutbreakSize/stable/analysis> (report 21 Sep 2026, data through 16 Sep 2026) and <https://epiforecasts.io/BVDOutbreakSize/v1/analysis> (9 Sep 2026) | independent renewal-process nowcast for the same outbreak: confirms the modelling structure (joint fit of suspected cases, confirmed cases, deaths and exports with stream-specific ascertainment) and a BDBV case-fatality prior centred near **33%**. No numeric level is taken from it |
| CDC MMWR, *Modeled Scenario Projections … Bundibugyo Virus, 2026* — <https://www.cdc.gov/mmwr/volumes/75/wr/mm7522e1.htm> | scenario framing: isolation coverage is the dominant lever on eventual outbreak size — the qualitative basis for tying the regime-step probability to the documented isolation/referral gap |
| EID (US CDC) early release, 16 Sep 2026 — <https://wwwnc.cdc.gov/eid/article/32/10/26-1175_article> | historical BDBV benchmark (Uganda 2007): Rt **1.55** pre-control / **0.50** post-control; adjusted CFR **31.4% / 25.1%**; case under-ascertainment ≈15% |
| EClinicalMedicine BDBV evidence map, 3 Sep 2026 (in-repo record) | pooled BDBV CFR **32.8% (95% CI 25.8–40.2)** over 1,593 cases — the true-CFR prior in 3.4 |

---

## 2. Shared frame (Step 2) — identical in every CSV

* `forecast_date` = **2026-09-29**; information cutoff **2026-09-29T01:00Z**.
* `anchor_date` = **2026-09-26** (Saturday) — the latest date on or before the cutoff on which the
  DRC series reports both cumulative confirmed cases and deaths (INSP SitRep N°135, published
  2026-09-27; no reporting day of 27 September appears anywhere in the repository).
* Anchors: **8,067 confirmed cases / 3,901 confirmed deaths**; cumulative CFR **0.4836**.
* Horizons: `+1` 2026-10-04 (**8** d), `+2` 2026-10-11 (**15**), `+3` 2026-10-18 (**22**),
  `+4` 2026-10-25 (**29**) — the first four Sundays strictly after `forecast_date`.
* `current_week_ending` = **2026-09-27** (the latest Sunday on or before `forecast_date`);
  `horizon_week_ending` = 2026-09-27 + 7k = the same four dates.
* `country` = **DRC** everywhere; neighbour set = **Angola, Burundi, Central African Republic,
  Republic of the Congo, Rwanda, South Sudan, Tanzania, Uganda, Zambia** (nine land-border
  neighbours) plus `ANY_NEIGHBOUR`. Kenya is *not* included (no land border with DRC); Uganda
  **is** a neighbour this round — its May–July 2026 cases are importation precedent inside the
  spillover model, not a second forecast target.

---

## 3. Current state — the read that drives everything

### 3.1 Three consecutive weeks of decline, now broad

Weekly new reported confirmed counts, Saturday-ending (from `…_fit.py`):

| week ending | 08-08 | 08-15 | 08-22 | 08-29 | 09-05 | 09-12 | 09-19 | **09-26** |
|---|---|---|---|---|---|---|---|---|
| new cases | 546 | 651 | 569 | 527 | 563 | 596 | 472 | **395** |
| new deaths | 303 | 365 | 317 | 269 | 264 | 300 | 224 | **202** |
| death:case | 0.555 | 0.561 | 0.557 | 0.510 | 0.469 | 0.503 | 0.475 | **0.511** |

Week-on-week case ratios 0.792 then 0.837; death ratios 0.747 then 0.902. Trailing per-day rates
(cases / deaths): 28 d **72.4 / 35.4**, 21 d **69.7 / 34.6**, 14 d **61.9 / 30.4**,
**7 d 56.4 / 28.9**; the preceding seven days were 67.4 / 32.0.

### 3.2 The laboratory signal has flipped in favour of a real decline

Last round the decline was suspect because Ituri's testing volume had halved (294 → 151
samples/day) while its positivity doubled. That has reversed. National samples analysed and
positivity, INSP daily (`context_summary.json`):

| day | 09-13 | 09-19 | 09-20 | 09-21 | 09-23 | 09-24 | 09-25 | 09-26 |
|---|---|---|---|---|---|---|---|---|
| samples | 387 | 292 | 395 | 384 | 453 | 446 | 474 | 422 |
| positivity | 15.0% | 19.9% | 15.4% | 10.4% | 15.5% | 12.6% | 9.1% | **18.5%** |

Mean 429 samples/day over 20–26 September against 292 on 19 September (**+47%**), with mean
positivity **13.5%** against 19.9%. A fall in positivity on a materially larger denominator is the
one combination the in-repo Tambe framework (5-point positivity / 20% volume thresholds) reads as
a genuine fall in incidence rather than a testing artefact. Ituri's own volume recovered to
202–315 samples/day from 151.

### 3.3 What is pulling the other way

* **Mandima.** On 26 September Ituri notified 57 of the 78 national cases and INSP recorded an
  83.9% rise in provincial notification "very marked in Mandima Health Zone (25 confirmed cases
  against nine, +177.8%)", concentrating 43.9% of the province's new cases and 74.1% of its
  community deaths. Ituri positivity that day was 26.9% (57/212). The last published day is the
  highest daily count since 12 September.
* **The alert cascade is degrading monotonically.** National contact follow-up 81.4% (20 Sep) →
  84.5% → 78.3% → 83.4% → 79.2% → 77.8% → **74.7%** (26 Sep), with the epicentre weakest
  (Ituri 73.2%, North Kivu 75.7% on 26 Sep). WHO reports that in the week to 20 September only
  **35.0%** of investigated validated suspects were isolated and transferred within 24 h, down
  from 50.4%; INSP's daily figures for 23–26 September give 48.2% / 60.3% / 54.0% / 50.9%.
* **Capacity strain in North Kivu.** 105 of 328 hospitalised patients (32.0%) were cared for
  outside the treatment-centre network on 26 September, intra-CTE mortality 39%, and INSP's key
  messages call every day for a rapid increase in CTE/CT reception capacity.
* **Geographic fronts are still opening.** Dungu (Haut-Uélé), affected 18 September, **borders
  South Sudan**; Sud Ubangi notified a **second** confirmed case on 22 September in Bulu health
  zone (on the Ubangi, facing the Republic of the Congo and one province from CAR), which INSP
  treats as a transmission chain to be broken rather than a single import. INSP repeats
  "strengthen cross-border surveillance with South Sudan" and "reinforce preparedness in the
  Fluvial Corridor provinces" in its key messages every day through 25–26 September.
* **Tshopo has quietened** (4 cases in the 7 days to the anchor against 11 the week before; last
  case 23 September), and Bas-Uélé notifies sporadically (3 cases, all Viadana).

Provincial new cases, 7 days to the anchor vs the previous 7 (SitRep N°122–135):
Ituri **298 → 242** (−18.8%), North Kivu **133 → 121** (−9.0%), Haut-Uélé 28 → 24, Tshopo 11 → 4,
Bas-Uélé 2 → 3, Sud Ubangi 0 → 1; national **472 → 395** (−16.3%). The decline is no longer one
province: it is broad and shallow rather than narrow and steep. WHO's 21-day comparison to
20 September (−5.0% nationally, Ituri −25.8%, Haut-Uélé −18.3%, North Kivu **+72.7%**) is the
lagging view of the same turn.

### 3.4 Trend fit (`…_fit.py`)

Negative-binomial log-linear fits to interval increments (exposure = the sum of day-of-week
factors over the interval, so reporting gaps merge with their catch-up day), `t = 0` at the
anchor, the documented 2026-07-22 reconciliation interval (+369 cases, +236 deaths in one day)
excluded from every window.

| window start | n | cases level/day | cases growth/week | Rt | deaths level/day | deaths growth/week | Rt |
|---|---|---|---|---|---|---|---|
| 2026-07-13 | 71 | 72.00 | −1.14% | 0.975 | 35.53 | −2.02% | 0.956 |
| 2026-07-27 | 59 | 66.47 | −3.46% | 0.925 | 32.31 | −4.78% | 0.897 |
| 2026-08-03 | 54 | 64.35 | −4.63% | 0.900 | 30.89 | −6.29% | 0.864 |
| 2026-08-10 | 48 | 62.69 | −5.63% | 0.878 | 29.54 | −7.94% | 0.829 |
| 2026-08-17 | 41 | 62.89 | −5.46% | 0.882 | 30.40 | −6.70% | 0.856 |
| 2026-08-24 | 34 | 61.48 | −6.78% | 0.854 | 30.28 | −6.97% | 0.850 |
| 2026-08-31 | 27 | 56.13 | **−12.49%** | 0.735 | 28.57 | −10.55% | 0.775 |
| 2026-09-07 | 20 | 53.15 | **−16.64%** | 0.650 | 27.07 | −14.93% | 0.685 |

**Every window is now negative in both metrics**, including the longest — which was still
positive-to-flat last round. `R` from `r` uses Wallinga & Lipsitch with the NEJM/Nash generation
interval (15.3 d, sd 9.3 → κ = 2.707).

**Bayesian model averaging** with weights **0.07 / 0.08 / 0.11 / 0.13 / 0.16 / 0.15 / 0.18 / 0.12**
(07-13 … 09-07):

* **0.30 on the two shortest windows**, up from 0.25 last round, because this is the third
  consecutive declining week *and* the laboratory corroboration has flipped (§3.2);
* 0.16 on 08-17 — six weeks, the only window bracketing the mid-August peak, the early-September
  rebound and the fall;
* 0.15 on the two longest between them, as the guard against reading three weeks as a regime.

Weighted mean log-growth **−0.011674/day = −7.85%/week**; the *median* of the mixture sits in the
08-17 window at **−0.008027/day = −5.46%/week**. Corrections applied to the reported-count slope:

* `trunc ~ N(+0.0003, 0.0010)/day` — the DRC series is a **confirmation-date** cumulative, so it is
  not right-truncated the way an onset-date series is; a late confirmation simply lands on a later
  published day. The residual bias is only the tendency of the newest days to be supplemented by
  reconciliation, and the explicit batch term carries most of that.
* `δ_asc ~ N(0.0000, 0.0045)/day` — future ascertainment drift. Mean set to **zero**: the
  deteriorating contact-follow-up and referral cascade (§3.3) pulls down, a still-expanding
  26-laboratory network running at a record 429 samples/day pulls up. Last round's mean was
  positive because it anticipated the Ituri volume rebound; that rebound has now happened, so the
  positive drift is spent.

> **Reported regime (median of the mixture): ĝ = −0.007727/day = −5.27%/week, Rt ≈ 0.886.**
> **Mixture mean: ĝ = −0.011374/day = −7.65%/week, Rt ≈ 0.835.**

Both sit between the EID 2007 BDBV post-control benchmark (Rt 0.50, 95% CrI 0.17–1.15) and unity,
and are reproduced by the provincial decomposition: Ituri 34.6/day falling ~19%/week, North Kivu
17.3/day falling ~9%/week, Haut-Uélé 3.4/day flat, everything else ~1/day.

### 3.5 Intervention effects in the window: none assumed, and the evidence supports that

* **Ervebo remains research-protocol-only.** WHO SAGE concluded on 19 August 2026 that the evidence
  is insufficient for programmatic use against BDBV and that efficacy against BVD in humans is
  unknown. Of 70,000 allocated doses, 20,000 sit in a Phase 3 trial, 2,000 in the BRAVO
  observational study and 30,000 for frontline workers under research protocols.
* **Coverage is small and frontline-only.** At 26 September: Tshopo 4,953 of 11,703 targets
  (42.3%) **with the provincial stock exhausted** (0 frozen doses, 47 thawed); Ituri cumulative
  **436** persons vaccinated in Bunia (daily coverage 19.3%); Bas-Uélé 1,000; **North Kivu not
  started** (36,070 frontline providers identified, cold-chain still arriving). Against ~56
  confirmed cases/day nationally this cannot move population transmission inside 29 days.
* **Therapeutics have no read-out in the window.** PARTNERS had enrolled 515 participants at
  20 September with preliminary results expected in 4–6 weeks and no interim efficacy; EBO-PEP had
  299. Any survival benefit would act on the reported death:case ratio, and the `cfr_inc` random
  walk (σ 0.005/day) leaves room for it without asserting it.
* **Non-pharmaceutical response** is assumed to continue at *current, deteriorating* performance,
  which is already inside the fitted trend. The regime-step term (§5) is what carries a change in
  that performance in either direction.

---

## 4. Series integrity

No repair needed: the combined series is strictly monotone in both metrics over 2026-05-14 →
2026-09-26 (`non-monotone steps: [] []`). Every one of the seven daily increments from 09-20 to
09-26 equals the INSP SitRep's own published daily total (61, 40, 47, 70, 56, 43, 78 = 395 =
8,067 − 7,672; deaths 33, 27, 20, 20, 34, 19, 49 = 202 = 3,901 − 3,699), and every death
increment equals the published community + intra-CTE split. The 2026-07-22 batch interval is the
single excluded artefact; the largest single-day increment since 1 August is 117 and since
1 September is 99, so no further batch has occurred.

Shrunk day-of-week factors (empirical Bayes, shrinkage 0.5 toward 1, estimated on single-day
intervals from 1 August) — cases: Mon 0.970, Tue 1.012, Wed 1.050, Thu 0.974, Fri 1.037,
Sat 1.017, **Sun 0.943**; deaths: Mon 1.014, Tue 1.011, Wed 0.977, Thu 0.945, Fri 0.979,
Sat 1.010, Sun 1.044. The seven factors sum to 7 by construction, so any Sunday-to-Saturday
7-day window is day-of-week neutral.

---

## 5. Deliverable 3.1 — Numbers

100,000 paths of daily reported new confirmed cases over 2026-09-27 … 2026-10-25:

`log μ(t) = α + β·τ(t) + step(t) + RW(t) + log dow(t)`, with

* `(α, β, φ)` drawn from the eight-window mixture (window drawn with its BMA weight, then a joint
  normal draw from that window's asymptotic covariance), plus `ε_level ~ N(−0.0663, 0.070)` on α.
  The mean is **derived, not typed**: the BMA level is 61.35/day, the realised day-of-week-neutral
  7-day mean is 56.43/day, and `LEVEL_SHRINK_W = 0.80` puts the target at
  0.20 × 61.35 + 0.80 × 56.43 = **57.41/day**, so `ε_level` mean = ln(57.41/61.35) = −0.0663.
  The weight on the realised mean is 0.80 (last round's implied weight was 0.68) because two
  consecutive rounds were biased high (§10.6) and because the rolling-origin evaluation of this
  outbreak found a baseline-heavy blend optimal for cases. The sd is 0.070 (from 0.065) because
  the last published day jumped to 78.
* `τ(t) = 60(1 − e^{−t/60})`, so τ(29)/29 = 0.79. Damping a *decline* means the decline flattens
  rather than accelerates — the conservative choice in an outbreak that has reignited provinces
  four times (Tshopo, Bas-Uélé, Dungu, and now Mandima inside Ituri).
* `RW`: latent random walk, σ = 0.020/day, pinned at zero on the anchor day.
* `step`: probability **0.28** of a growth-rate step ~N(0, 0.016)/day at a uniformly chosen day
  5–25. Raised from 0.25 because the isolation/referral gap — the lever MMWR's scenario work
  identifies as dominant — moved from 50.4% to 35.0% within-24-h transfer in a single week, in
  both directions plausible over four weeks.
* Observation layer: negative binomial with the window's φ (28–67 for cases, 29–44 for deaths),
  the shrunk day-of-week factor, a **10%/week** chance of an upward reconciliation (lognormal,
  median +8%) and a **6%/week** chance of a downward harmonisation (−5%).

Deaths ride the same latent case path: `new_deaths(t) ~ NB(cfr_inc(t) · Σ_l k_l μ(t−l) · dow_D(t), φ_D)`
with a discretised gamma kernel over lags 0–9 (mean 3.8 d, sd 3.0). The kernel is short because
**127 of the 202 confirmed deaths in the 7 days to the anchor (62.9%) were community deaths
confirmed by post-mortem swab** — for those the death *is* the detection event.
`cfr_inc(0)` is **deconvolved, not assumed**: for each trailing window, Σdeaths ÷ Σ(kernel ⊛ cases)
over the observed daily series gives 7 d **0.4875**, 14 d 0.4507, 21 d 0.4734, 28 d 0.4747;
the 0.40/0.30/0.20/0.10 blend is **`CFR0 = 0.4724`**, drawn per path as N(0.4724, 0.040) truncated
to [0.36, 0.64], with a log random walk (σ 0.005/day) and a case-mix drift N(0, 0.0006)/day. The
mix drift is near zero because the provincial incident ratios have converged.

**Result (medians; full deciles in the CSV).**

| | +1 (8 d) | +2 (15 d) | +3 (22 d) | +4 (29 d) |
|---|---|---|---|---|
| new cases | **440** [322 – 570] | 362 [236 – 503] | 344 [201 – 508] | **328** [172 – 519] |
| cumulative cases | 8,507 [8,389 – 8,637] | 8,872 [8,633 – 9,124] | 9,218 [8,842 – 9,613] | **9,551** [9,023 – 10,115] |
| new deaths | **215** [156 – 286] | 174 [114 – 246] | 164 [97 – 246] | **156** [83 – 249] |
| cumulative deaths | 4,116 [4,057 – 4,187] | 4,291 [4,178 – 4,422] | 4,456 [4,282 – 4,658] | **4,613** [4,373 – 4,896] |

(Brackets are 90% intervals; all nine central intervals are in the CSV.) The `+1` increment covers
**eight** days (2026-09-27 … 10-04). On a weekly-equivalent basis the path runs
**395 (observed) → 385 → 362 → 344 → 328**, ratios 0.940 / 0.950 / 0.953 — a continued decline of
about **−5%/week**, deliberately far shallower than the realised −16% to −21%/week because τ damps
the fit and because the mixture median sits in the 08-17 window rather than in the two steep short
windows. Implied incident death:case ratios **0.489 / 0.481 / 0.477 / 0.476**, inside [0.36, 0.64]
and just below the observed 7-day 0.511 (deaths lag cases, so in a decline the observed ratio
overshoots `cfr_inc`; the model reproduces that uplift path by path). Cumulative CFR drifts
0.4836 → 0.4838 → 0.4837 → 0.4834 → **0.4830**: flat, as it must be when the incident ratio sits
within a percentage point of the cumulative one.

**Interval width across horizons.** The 90% width of `new` cases runs 248 → 267 → 307 → 347 and of
cumulative cases 248 → 491 → 771 → 1,092; deaths 130 → 132 → 149 → 166 and 130 → 244 → 376 → 523.
`new` widens only slowly because its dominant components — the level draw (sd 0.070), the window
spread (sd 0.081 in log) and negative-binomial observation noise — are present at every horizon and
do not accumulate; what accumulates is the random walk (σ√t) and the regime step, which is why the
*cumulative* width roughly quadruples from +1 to +4 while the *weekly* width grows only 40%. At +1
cumulative width = new width exactly, because cumulative = anchor + new pathwise.

---

## 6. Deliverable 3.2 — Turning points

**Regimes are classified on the REPORTED new-case and new-death curves**, as the brief specifies,
so reporting artefacts legitimately move them. Let `W_k` be the simulated 7-day reported total
ending at horizon k and `W_now` the **observed** 7 days ending at the anchor (**395 cases,
202 deaths**); `x_k = ln(W_k / W_now)`; `m_k` = the log change the current regime alone delivers,
taken from the deterministic median-parameter damped path between the two window centres:

**m_C = −0.0605 / −0.1075 / −0.1493 / −0.1866** (ratios 0.941 / 0.898 / 0.861 / 0.830)
**m_D = −0.0644 / −0.1138 / −0.1578 / −0.1969**

`U`, the "net near-zero change" half-width, is **estimated from the data**: the residual sd of log
weekly new reported confirmed cases about a log-linear trend over the last eight complete weeks
(546, 651, 569, 527, 563, 596, 472, 395; slope −4.37%/week) is **0.1189 = ln 1.126**. A net change
smaller than one week's typical reporting noise is not a change in dynamics. Band half-width
`w_k = max(0.60·(|m_k| + U), 0.09)`.

| regime | rule | cases: `W_k` band at +1 | at +4 |
|---|---|---|---|
| `peak_decline` | `x_k ≤ m_k − w_k` | ≤ 334 | ≤ 273 |
| `continued_trend` | `m_k − w_k < x_k ≤ m_k + w_k` | 335 – 414 | 274 – 394 |
| `plateau` | `m_k + w_k < x_k ≤ U` | 415 – 445 | 395 – 445 |
| `reacceleration` | `x_k > U` | > 445 | > 445 |

(Deaths, same construction on their own centres: peak ≤ 170 / 137, continued to 211 / 201, plateau
to 228 at every horizon.) The partition is exhaustive and mutually exclusive — `m_k + w_k =
−0.4|m_k| + 0.6U < U` always — and it implements the endpoint rule (up-then-down classifies as
plateau, because only the end of the window is read). Every path is classified; the probabilities
are the path weights in each cell, from the same 100,000 paths as §5. No median is classified.

| DRC cases | +1 | +2 | +3 | +4 | | DRC deaths | +1 | +2 | +3 | +4 |
|---|---|---|---|---|---|---|---|---|---|---|
| continued_trend | 0.45 | 0.46 | 0.45 | 0.44 | | continued_trend | 0.44 | 0.46 | 0.46 | 0.45 |
| any_substantial_change | 0.55 | 0.54 | 0.55 | 0.56 | | any_substantial_change | 0.56 | 0.54 | 0.54 | 0.55 |
| plateau | 0.14 | 0.13 | 0.13 | 0.12 | | plateau | 0.11 | 0.11 | 0.10 | 0.10 |
| peak_decline | 0.22 | 0.25 | 0.28 | 0.30 | | peak_decline | 0.32 | 0.33 | 0.34 | 0.35 |
| reacceleration | 0.19 | 0.16 | 0.14 | 0.14 | | reacceleration | 0.13 | 0.10 | 0.10 | 0.10 |

Read plainly: `peak_decline` rises monotonically with horizon (cases 0.22 → 0.30, deaths
0.32 → 0.35) while `reacceleration` falls (cases 0.19 → 0.14, deaths 0.13 → 0.10) — the reverse of
the 2026-09-15 round and a strengthening of the flip that began on 2026-09-22, which is what a
third consecutive declining week with a corroborating laboratory signal demands.
P(reported weekly cases at or below today's level at +4) = 0.30 + 0.44 ≈ **0.74**;
P(a net rise of more than 12.6%) = **0.14**. The probabilities are **point-in-time and not
monotone** (cases `continued_trend` 0.45 → 0.46 → 0.45 → 0.44), as the brief allows.

**Deaths differ from cases in two ways, both from their own series.** First, `peak_decline` is
~10 points higher: the observed death week 202 contains a 49-death day on 26 September (34
community deaths), so the model's central expectation for the current death level (199/week) sits
slightly *below* the observed base, and a 7-day death total is relatively noisier than a case total
(202 vs 395 events), widening the left tail past the peak threshold. Second, `reacceleration` is
lower for the same reason plus the smoothing of the 3.8-day detection kernel. Neither is imposed:
each metric's regime is computed from its own simulated series against its own observed `W_now`.

---

## 7. Deliverable 3.3 — Spillover

Structure after Chamla et al. (method only): a daily Poisson importation hazard proportional to DRC
infectious prevalence, weighted per neighbour by proximity of active transmission × movement
corridor × control/preparedness. Prevalence is taken from the **same simulated paths** as §5 and
scaled by the **same `r_C` draws** as §8 (`ψ(t) = [newc(t)/(395/7)] × (0.300/r_C)`), so a path that
reaccelerates — or one whose reporting rate is low and whose true prevalence is therefore larger —
raises its own importation probabilities, and a declining path lowers them.

**Calibration.** Two populations, because the realised record is not the same for both.

* *The eight non-Uganda neighbours:* **zero** confirmed exportations across the whole outbreak.
  Exposure expressed in current-week equivalents is 8,067 / 395 = **20.42 weeks**, so a Jeffreys
  Gamma(0.5, 20.42) posterior gives a combined weekly hazard of 0.0245. A geography uplift of
  **×1.80** takes it to **0.0441/week** (29-day Λ = 0.183, P(any) = 0.167 at anchor prevalence).
  The uplift is the correction for the fact that the accumulated exposure was not accrued against
  today's map: Dungu (South Sudan border) became affected on 18 September; Sud Ubangi recorded a
  **second** case on 22 September on the Ubangi facing the Republic of the Congo and CAR; and INSP
  has carried the Fluvial-Corridor and South-Sudan cross-border warnings in its key messages every
  day to 25–26 September.
* *Uganda:* the only neighbour with realised importations (15 imported + 5 local cases,
  2026-05-15 … 06-21), but **zero** in the 97 days since, during which cumulative DRC cases rose
  from 1,048 to 8,067 — **17.77 current-week equivalents of event-free exposure** under Uganda's
  screening and 21-day supervised quarantine for arrivals from DRC. Jeffreys Gamma(0.5, 17.77) →
  0.0281/week, uplifted **×1.50** to **0.0422/week** because the two largest Uganda-bound corridors
  in the in-repo point-of-entry file (Kamango/Busunga 1,308 daily passengers; Mutwanga/Mpondwe
  1,047) sit in North Kivu health zones that are still active (Beni 6 cases and Mabalako 6 on
  26 September; Mutwanga 1), and because INSP logged a body arriving from Uganda at the Dele point
  of control on 26 September and a body travelling Kampala → Bunia on 23 September.

**Weights `w` (share of the eight-neighbour hazard) and controlled `Rc`.** `Rc` is anchored on the
BDBV-specific readiness self-assessment in the 2nd IHR EC report (Q3 2026, 11 domains): Rwanda 94%,
Zambia 70%, South Sudan 65%, Angola 64%, Tanzania 53%, Republic of Congo 50%, CAR 38%; no score for
Burundi.

| neighbour | w | Rc | why |
|---|---|---|---|
| South Sudan | **0.400** | 0.80 | Dungu, affected 18 Sep, borders it; Haut-Uélé still 24 cases/week across Wamba, Pawa, Boma Mangbetu, Isiro, Dungu; INSP's daily cross-border key message; WHO ranks it first after Uganda; readiness 65% but concurrent mpox/cholera/measles/polio |
| Republic of the Congo | 0.150 | 0.60 | Sud Ubangi's **second** case on the Ubangi opposite Likouala; Congo-river barge traffic from Kisangani; the daily Fluvial-Corridor call; readiness 50% |
| Central African Republic | 0.145 | 0.90 | Sud/Nord-Ubangi on the CAR frontier; Bas-Uélé (Viadana) notifying on 23, 24 and 26 Sep; **weakest detection of any neighbour** (readiness 38%) |
| Rwanda | 0.115 | 0.25 | North Kivu still active (Beni, Katwa, Butembo, Mabalako) but declining 9%/week; Goma silent since May; readiness 94%, the best of any neighbour |
| Burundi | 0.065 | 0.65 | borders South Kivu (1 case, ended May); Bujumbura–Goma corridor; no readiness score, flagged among the largest gaps |
| Tanzania | 0.055 | 0.50 | borders South Kivu; IOM DTM records travellers leaving Ituri for Tanzania; readiness 53% |
| Zambia | 0.040 | 0.40 | no affected province adjacent; readiness 70% |
| Angola | 0.030 | 0.45 | no affected province adjacent; readiness 64% |
| *Uganda* | *own hazard* | 0.35 | its own realised control: 5 local cases from 15 importations, chain closed in five weeks, 821/831 contacts completing follow-up |

**Local transmission.** `P(≥1 onward case | importation) = 1 − (1 + Rc/k)^{−k}` with k = 0.18
(Althaus; Lloyd-Smith for the law): 0.276 at Rc 0.90, 0.263 at 0.80, 0.241 at 0.65, 0.232 at 0.60,
0.213 at 0.50, 0.202 at 0.45, 0.190 at 0.40, 0.177 at 0.35, 0.145 at 0.25. The secondary
confirmation must also fall inside the horizon: the lag from the imported case's confirmation to the
first secondary confirmation is drawn as the minimum of `Rc/P(≥1)` gamma(15.3, 9.3) serial
intervals, `1 − (1 − F(t))^m`.

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| Uganda imported | 0.048 | 0.086 | 0.120 | **0.151** |
| South Sudan imported | 0.020 | 0.036 | 0.052 | **0.066** |
| Rep. of the Congo imported | 0.007 | 0.014 | 0.020 | 0.026 |
| CAR imported | 0.008 | 0.014 | 0.020 | 0.025 |
| Rwanda imported | 0.006 | 0.011 | 0.015 | 0.020 |
| Burundi / Tanzania / Zambia / Angola imported (+4) | | | | 0.012 / 0.010 / 0.006 / 0.005 |
| **ANY_NEIGHBOUR imported** | 0.095 | 0.166 | 0.227 | **0.282** |
| **ANY_NEIGHBOUR local** | 0.003 | 0.015 | 0.031 | **0.046** |

**Dependence assumption for `ANY_NEIGHBOUR`.** It is **not** computed as `1 − Π(1 − pᵢ)`. It is the
simulated probability that at least one neighbour is hit on the same path, so the nine hazards are
**positively dependent through two shared channels** — the common simulated DRC prevalence path and
the common `r_C` draw — and conditionally independent given those. That is the justified assumption:
what drives all nine together is how large the DRC epidemic actually is. The effect is visible and
small: at +4 the simulated ANY is **0.2821** against **0.2861** under independence, and the bound
max 0.151 ≤ 0.282 ≤ Σ 0.321 holds (written values: 0.151 ≤ 0.282 ≤ 0.321 ✓). For local transmission
the dependence is negligible (0.0457 vs 0.0458) because the events are rare.

**Drivers I could not assess.** Current cross-border movement volumes (the in-repo point-of-entry
file is a static 2026-05-18 snapshot, so all corridor weighting rests on a four-month-old
denominator); informal crossings, which by construction appear in no dataset; each neighbour's own
detection sensitivity beyond a **self-assessed** readiness score (WHO's own caveat), so a "no
importation" observation in CAR at 38% readiness is much weaker evidence than the same observation
in Rwanda at 94%; and any genomic linkage that would separate a true importation from local
re-emergence. A floor of 0.001 is applied to every written probability — a rare event is not a zero.

---

## 8. Deliverable 3.4 — Underreporting (present-state nowcast at 2026-09-26)

### Cases
Three official anchors, all in-repo: the **WHO 2nd IHR Emergency Committee report** (28 Aug 2026)
states the true epidemic is **3 to 4 times larger** than surveillance shows (⇒ r_C ∈ [0.25, 0.333]);
**Africa CDC** put detection at **30–40%** (21 Aug) and restated **3×** on 2 September. Prior:
`r_C ~ logNormal(ln 0.300, 0.29)`.

The median is held at 0.300 — essentially unchanged from last round's 0.301 — because this week's
two signals point in opposite directions and are of comparable size:

* *Upward on ascertainment:* national testing volume +47% (292 → 429 samples/day) with positivity
  down from 19.9% to 13.5%; Ituri's volume recovered from 151 to 202–315/day; the network stands at
  26 active laboratories with >4,700 samples/day of stated capacity.
* *Downward:* contact follow-up fell monotonically 81.4% → **74.7%** over the week with the epicentre
  weakest (Ituri 73.2%); only **35.0%** of investigated suspects were isolated and transferred
  within 24 h in the week to 20 September (from 50.4%), and 48–60% on INSP's daily figures since;
  Africa CDC's ECG holds that the headline ~87% contact-tracing rate "should be less than 25%"
  against expected contacts; MSF holds that undetected chains are established in the hotspots;
  Sud Ubangi transmits no alert data on most days and only three of Haut-Uélé's seven affected zones
  report regularly.

σ is tightened slightly to 0.29 (from 0.30) because the testing-contraction ambiguity that widened
it last round has resolved.

### Deaths — community-death arithmetic
With `s` the share of confirmed deaths that are community deaths confirmed by post-mortem swab,
`D_f` facility deaths fully ascertained and `a_c` the ascertainment of community deaths, reported
community deaths = `s/(1−s)·D_f` regardless of `a_c`, true deaths = `D_f(1 + s/((1−s)a_c))`, so

> **`r_D = a_c / (a_c(1−s) + s)`**

From the INSP daily community/CTE split over the 7 days to the anchor — 22/11, 14/13, 13/7, 11/9,
23/11, 10/9, 34/15 — `s = 127/202 = 0.629` (fortnight 264/426 = 0.620; Africa CDC's ECG independently
says "around 60%"). `s ~ N(0.628, 0.033)`. Swab yield `~ N(0.605, 0.078)` and alert capture
`~ Beta(8.8, 5.4)` (mean 0.620), both nudged marginally up on last round because North Kivu swabbed
39 of 40 alerted bodies on 26 September and 50 of 54 on 25 September, against documented failures
(25 of 91 alerts in Ituri on 23 September; a refusal at Katwa on 26 September; three intercepted
bodies at points of entry left unswabbed on 23, 24 and 26 September). `a_c` mean 0.375 ⇒
`r_D ≈ 0.375/(0.375·0.372 + 0.628) = 0.489`.

### Joint reweighting
The pair is reweighted by importance sampling so that the implied **true CFR** `= 0.4836 · r_C/r_D`
is plausible for BDBV: prior logNormal(median 0.330, σ 0.25) truncated to [0.20, 0.60], anchored on
EClinicalMedicine's pooled **32.8% (25.8–40.2)** over 1,593 cases and cross-checked against the EID
2007 reanalysis (31.4% pre- / 25.1% post-intervention) and the epiforecasts prior (~33%).

| metric | reporting_rate | underreporting_rate | factor |
|---|---|---|---|
| cases | **0.306** [0.265 – 0.353] (90% 0.216 – 0.432) | 0.694 [0.647 – 0.735] | **3.27** [2.83 – 3.77] (90% 2.31 – 4.62) |
| deaths | **0.485** [0.427 – 0.544] (90% 0.348 – 0.627) | 0.514 [0.456 – 0.573] | **2.06** [1.84 – 2.34] (90% 1.59 – 2.88) |

`underreporting_rate` and `underreporting_factor` are exact monotone transforms of the same
distribution, quantile by quantile with the bounds swapped: e.g. `underreporting_rate` lo90 =
1 − `reporting_rate` hi90 = 1 − 0.432 = 0.568 ✓; `underreporting_factor` hi90 = 1/0.216 = 4.62 ✓.

**Implied true burden at the anchor: ≈ 26,400 cases and ≈ 8,040 deaths, true CFR 0.305** — inside the
25.8–40.2% meta-analysed range and between the EID 2007 pre- and post-intervention benchmarks. The
case multiplier 3.27× sits inside WHO's stated 3–4× and just above Africa CDC's 3×.

**Signals I could not assess.** No line list, no serosurvey, no capture–recapture and no published
onset dates, so nothing here is estimated from individual data. The `national_cumulative_suspected_cases`
column stops on 2026-08-11, so the share of suspected cases never tested cannot be computed directly
and is carried only through the alert-cascade narrative. Care-seeking rates and access barriers are
observed only indirectly (refusals of post-mortem sampling, the non-functional Avakubi point of
control, the escape of a validated suspect at Poipo on 24 September).

---

## 9. Deliverable 3.5 — Late reporting (cohort week 2026-09-21 → 2026-09-27)

**The cohort is the eventually-reported set.** Per the brief, the cohort is "cases (by symptom
onset) and deaths (by date of death) in the 7 days ending `current_week_ending` **that will
eventually be reported as confirmed**", and the three quantities are *fractions of that cohort*.
`unreported_this_week = 1 − ρ₀`, `still_unreported_+k = 1 − ρ_k`,
`late_report_+k = ρ_k − ρ_{k−1}`, where `ρ_k` is the share of the cohort's eventual reports already
in the published national stream by the end of horizon-week k. **This is a correction to the
2026-09-22 round**, which used `1 − ρ·r` and so folded permanent underreporting into 3.5; the two
deliverables now partition cleanly, and the reporting rate enters only through the Step-4 check
`r × ρ_k`.

**Why `ρ₀` is small for cases.** The published series is a **confirmation-date** series and the
cohort is defined by **onset date**, so `ρ₀` is governed by the onset→confirmation delay against a
gap to the week's end that averages only 3 days (onsets spread Mon 09-21 … Sun 09-27). Over the
7 days to the anchor, **127 of 395 new case confirmations (32.2%) were community deaths confirmed by
post-mortem swab**, so the delay is a mixture:

* living cases at confirmation (67.8%): gamma, mean drawn N(6.0, 1.2) d, cv 0.58 — onset →
  care-seeking → validation → laboratory, with only ~50% of investigated suspects referred the same
  day (§3.3);
* post-mortem confirmations (32.2%, `pm ~ Beta(12.9, 27.1)`, mean 0.322): gamma, mean drawn
  N(11.5, 1.8) d, cv 0.43 — onset → death (Nash et al.: **9.3 d**) → burial alert → swab → laboratory.

Averaged over the seven onset days this gives `ρ₀ ≈ 0.21` before the dragged channel.

**Deaths recover far faster.** Death → confirmed-death report is short in this response: intra-CTE
deaths concern already-confirmed patients and appear the same day, and community deaths are swabbed
at the burial alert (North Kivu swabbed 39 of 40 alerted bodies on 26 September). Gamma with mean
drawn N(3.2, 0.9) d, cv 0.85 — dispersed to cover INRB-Kinshasa shipment for remote provinces
(Sud Ubangi's samples "results awaited") and the days when no Ituri or Haut-Uélé safe-burial data
were transmitted at all (25 and 26 September).

**The dragged channel.** A share of each cohort does not follow the ordinary delay curve —
retrospective attribution and reconciliation (WHO measured 32.4% of cases and **37.0%** of deaths in
the week to 26 July as reconciliation rather than new events), zones transmitting nothing, bodies
that could not be swabbed for want of a team. `ε_C ~ Beta(2.25, 22.75)` (mean 0.090) and
`ε_D ~ Beta(2.42, 19.58)` (mean 0.110 — larger, matching WHO's larger retrospective share for
deaths), each catching up at a weekly hazard `h ~ Beta(2.4, 5.6)` (mean 0.30):
`ρ_k = (1 − ε)·F_k + ε·(1 − (1 − h)^k)`.

| | cases | deaths |
|---|---|---|
| `unreported_this_week` | **0.845** [0.810 – 0.873] (90% 0.742 – 0.903) | **0.546** [0.484 – 0.599] (90% 0.382 – 0.664) |
| `late_report` +1 / +2 / +3 / +4 | 0.515 / 0.221 / 0.057 / 0.015 | 0.432 / 0.053 / 0.015 / 0.008 |
| `still_unreported` +1 / +2 / +3 / +4 | 0.323 / 0.097 / 0.037 / **0.020** | 0.110 / 0.051 / 0.033 / **0.023** |

Scenario identity on the medians, cases: 0.515 + 0.221 + 0.057 + 0.015 + 0.020 = 0.828 against
`unreported_this_week` 0.845 — the 0.017 gap is exactly the approximation the brief anticipates,
because the identities hold **on every path** but the medians of five positively- and
negatively-correlated quantities do not add. Deaths: 0.432 + 0.053 + 0.015 + 0.008 + 0.023 = 0.531
against 0.546. At every quantile level `still_unreported` is non-increasing in k and ≤
`unreported_this_week` (verified row by row in the validator).

**Right-truncation magnitude, delay shape and metric difference, all three weighed.** Truncation is
large for cases (only ~15% of the onset cohort is in the stream when the week closes — indeed the
anchor is 2026-09-26, one day before `current_week_ending`, so `ρ₀` is itself partly a nowcast) and
moderate for deaths (~45%). The shape is fast-then-dragged rather than uniformly slow: 86% of the
recoverable case backlog and 88% of the recoverable death backlog arrive inside week +1, with a thin
tail from the dragged channel. The metric difference is structural, not assumed: deaths are detected
at the moment they occur, cases are detected several days after onset and, for a third of them, only
at death.

**Signals I could not assess.** No reporting triangle (date of onset × date of report) is published
anywhere in the repository or in the public sources, so `ρ_k` is built from a delay **model**
calibrated on the observed post-mortem share and on published onset→death parameters rather than
estimated from a triangle. Province-specific delays cannot be separated. Nor can I observe whether a
reconciliation batch will land inside the window; that is carried by the 10%/week batch term in §5,
not here.

---

## 10. Cross-deliverable coherence (Step 4)

1. **Numbers ↔ turning points.** Both come from the *same* 100,000 paths. Every path's simulated
   7-day reported window at each horizon is classified into one of the four regimes and the path
   weights are summed; no median is classified and no regime is imposed. The link is visible in the
   arithmetic: the median weekly-equivalent path 395 → 385 → 362 → 344 → 328 sits inside the
   `continued_trend` band at every horizon (bands 335–414, 310–406, 290–400, 274–394), which is why
   `continued_trend` is the single largest regime throughout (0.44–0.46); the +4 `peak_decline`
   threshold of 273 is 1.0 predictive sd below the +4 median, which is why `peak_decline` is 0.30;
   and the `reacceleration` threshold of 445 is a fixed absolute level, which is why that
   probability falls as the median path descends away from it (0.19 → 0.14) even though the
   predictive spread widens.
2. **Numbers ↔ underreporting.** 3.1 forecasts **reported** counts, so ascertainment enters only
   through *change* in reporting over the window. **Stable ascertainment is assumed in the central
   case**: `δ_asc` has mean 0 (§3.4) with sd 0.0045/day, i.e. ±14% over 29 days at 1 sd, which is
   the explicit channel by which detection uncertainty widens the reported-count intervals. The
   level of ascertainment (3.4) does not shift 3.1 at all; only its drift does. The reported
   death-to-case relationship is kept consistent with the *different* ascertainment of the two
   metrics: `r_D/r_C = 0.485/0.306 = 1.585`, so the reported CFR must exceed the true CFR by that
   factor — and indeed 0.4836 / 1.585 = **0.3051**, which is exactly the implied true CFR the
   underreporting draws produce (median 0.305). The forecast holds the reported CFR at 0.483–0.484
   across all four horizons, so that identity is preserved at every horizon.
3. **Late reporting ↔ underreporting.** They partition the missing reports by construction: 3.4 is
   `1 − r` (never arrives), 3.5 is `1 − ρ_k` (delay among those that do), and 3.5's fractions are of
   the eventually-reported cohort, so nothing is double-counted. The implied share of the cohort's
   **true** cases reported by +k, `r × (1 − still_unreported_+k)`, is

   | | week end | +1 | +2 | +3 | +4 |
   |---|---|---|---|---|---|
   | cases (r = 0.306) | 0.047 | 0.207 | 0.276 | 0.295 | **0.300** |
   | deaths (r = 0.485) | 0.220 | 0.432 | 0.460 | 0.469 | **0.474** |

   Each series rises monotonically and asymptotes just below its own reporting rate (0.300 vs 0.306;
   0.474 vs 0.485), the shortfall being the 2.0% / 2.3% of the cohort still in the dragged channel
   at +4. That is exactly the behaviour the partition requires, and it is plausible: four weeks after
   a case's onset, essentially all of the cases that will ever be confirmed have been.
4. **Late reporting ↔ numbers.** The DRC series is published by **confirmation date**, so the
   cohort's late confirmations are *already* part of the reported daily counts that 3.1 forecasts —
   they simply land on later published days. No separate backlog add-on is applied to 3.1, and that
   is the consistent treatment: 3.5 re-expresses the same flow on an onset-date basis. Two
   consequences are carried explicitly. First, the completeness correction in 3.1 is deliberately
   tiny (`trunc` mean +0.0003/day) and the upward batch term modest (10%/week, median +8%), so that
   a positive slope correction and an explicit batch term do not double-count the same backfill.
   Second, the **recent dip is read in the light of 3.5 and survives it**: because the published
   series is confirmation-dated, the fall from 596 → 472 → 395 is *not* a truncation artefact of the
   newest week — the newest published day (26 September, 78 cases) is in fact the highest of the
   week. What 3.5 does say is that the cases *with onset* in the current week are overwhelmingly
   still to appear (only ~15% of that cohort is in the stream), which is why the model's anchor level
   (57.41/day) is held 1.7% **above** the realised 7-day mean (56.43/day) rather than being shrunk
   onto it, and why `ε_level` has sd 0.070.
5. **Spillover ↔ the rest.** Same anchor, same paths, same hotspot read, same `r_C` draws. The DRC
   trajectory enters each neighbour's probability twice: through the shared daily prevalence factor
   `newc(t)/(395/7)`, so the whole spillover surface falls as the §5 median path declines — the
   realised `ANY_NEIGHBOUR` at +4 is 0.282 against the 1 − e^(−Λ) = 0.293 that the same hazard would
   give at a flat anchor prevalence — and through the geography weights, which are the §3.3 hotspot
   read verbatim: South Sudan takes 0.400 because Dungu on its border is the newest affected zone and
   Haut-Uélé still runs 24 cases/week; the Republic of the Congo and CAR hold 0.150/0.145 because Sud
   Ubangi now has a *second* case on the Ubangi and Bas-Uélé keeps notifying at Viadana; Rwanda is
   cut to 0.115 because North Kivu, the province facing it, is declining and Goma has been silent
   since May; Uganda carries the largest single probability because its border-facing North Kivu and
   Ituri health zones (Beni, Mabalako, Mutwanga, Mahagi, Aru) are all still notifying. The turning
   points feed in through the same paths: a path classified `reacceleration` in §6 is a path with
   high prevalence in §7, so the 14% reacceleration probability at +4 is the same upper tail that
   produces the upper part of the 0.282.
6. **Calibration feedback from the previous round.** The 2026-09-22 round (anchor 2026-09-19,
   7,672 / 3,699) put the `+1` cumulative case median at **8,219**, 50% [8,165, 8,275], 90%
   [8,087, 8,363] for 2026-09-27. The series now runs to 2026-09-26 at **8,067**; adding one Sunday
   at the shrunk day-of-week factor (0.943 × 56.4 ≈ 53) nowcasts ≈ **8,120**, i.e. a bridging
   increment of ≈ **448** against a predicted median of 547 — inside the 90% interval [415, 691] but
   at roughly its **13th percentile**. Deaths: median 3,963, 90% [3,899, 4,040]; nowcast
   3,901 + 30 ≈ **3,931**, increment ≈ 232 against 264, roughly the **22nd percentile**. That is an
   improvement on the 2026-09-15 round, which missed *below* lo90 on both metrics, but it is still a
   high bias two rounds running, and it is corroborated by the independent rolling-origin evaluation
   of this outbreak, which found published 80% intervals covering only 41–67% before recalibration.
   **What changed as a result:** the weight on the realised 7-day mean in the level blend rose from
   an implied 0.68 to **0.80** (anchor level +1.7% above the realised mean, against +2.2% last
   round); the BMA weight on the two steepest declining windows rose 0.25 → **0.30**; the
   ascertainment-drift mean was cut from +0.0008 to **0.0000**/day now that the Ituri volume rebound
   it anticipated has occurred; `ε_level` sd widened 0.065 → **0.070**; and `peak_decline` now
   *rises* with horizon above `reacceleration` for both metrics. The round stops short of adopting
   the −16.6%/week short-window estimate, because the contact-follow-up collapse to 74.7%, the 35%
   same-day isolation rate, the Mandima flare and the two new border fronts all say the reported
   fall may outrun the transmission fall.

---

## 11. Self-check

`reasoning/2026-09-29_all-forecast-full_validate.py` runs **849 checks, all pass**: exact header
strings on all five files; row counts 16 / 40 / 80 / 6 / 18; `forecast_date`, `anchor_date`,
`days_from_anchor` and `horizon_date` identical across every CSV that carries them, with each
horizon verified to be a Sunday exactly 8 / 15 / 22 / 29 days from the anchor and
`current_week_ending` a Sunday on or before `forecast_date`; the anchors re-read from
`data/processed/DRC_numerical_data_daily.csv` (8,067 / 3,901 at 2026-09-26); ascending
`lo90 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90` on every banded row of all three interval files;
**numbers** non-negative integers, cumulative ≥ anchor and non-decreasing across horizons,
`+1` cumulative = anchor + `+1` new at **every** quantile, 90% widths widening with horizon for both
metrics and both types, incident death:case ratio in [0.36, 0.64] and cumulative CFR in [0.44, 0.52]
at every horizon; **turning points** `continued_trend + any_substantial_change = 1` and
`any_substantial_change = plateau + peak_decline + reacceleration` exactly at 2 dp, every regime
≥ 0.01; **spillover** non-decreasing in k, `local ≤ imported` at every horizon,
`max_i p_i ≤ ANY ≤ min(1, Σ_i p_i)` on the file's own 3-dp values for both events; **underreporting**
`underreporting_rate` = 1 − `reporting_rate` and `underreporting_factor` = 1/`reporting_rate` with
bounds swapped, checked at all 19 quantiles for both metrics, `reporting_rate` ∈ (0,1] and case
reporting < death reporting; **late reporting** fractions in [0,1], `still_unreported` ≤
`unreported_this_week` and non-increasing in k at **every** quantile, and the two scenario identities
holding on the medians to within 0.035; plus the cross-deliverable relations of §10.2/§10.3 —
implied true CFR 0.305 and `r × (1 − still_+k)` rising to just below the reporting rate.

Every current-outbreak figure in this document traces to a file under `data/`; every method or
parameter brought from outside is cited in §1.2 with its URL and date. No operational biological,
laboratory or clinical-protocol content was sought, stored or used: the pharmaceutical evidence
enters only as population-level coverage counts and the WHO/SAGE policy position.
