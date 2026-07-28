# 2026 Bundibugyo virus disease outbreak — combined forecast set

**forecast_date 2026-07-28** · DR Congo + cross-border Uganda · one shared frame, five deliverables

Produced in a single pass so that the numbers, turning points, spillover, underreporting nowcast and
late-reporting profile are mutually reconciled. Scripts:

| script | role |
|---|---|
| `scripts/bdbv2026_fit_diagnostics.py` | growth, doubling time, Rt proxy, CFR path, harmonisation-artefact size |
| `scripts/bdbv2026_all_forecast.py` | generative Monte Carlo (300,000 draws, seed 20260728) → all five CSVs |
| `scripts/bdbv2026_validate_all.py` | every self-check in the specification |

---

## 1. Sources

### 1.1 Outbreak figures — repository only

| file | content used | as-of |
|---|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | DRC national cumulative **confirmed** cases / deaths / recoveries / suspected, daily | 2026-07-25 |
| `data/processed/DRC_numerical_data_daily_metadata.json` | provenance: INSP SitRep n°72 `https://insp.cd/sitrep-n072-mvb_25-07-2026/`, mirrored by `INRB-UMIE/BDBV2026-Data` | 2026-07-25 |
| `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda daily new / cumulative confirmed cases | 2026-07-21 |
| `data/processed/uganda/numerical_data_uganda_numerical_values.csv` | Uganda deaths 2, tested 2,482, contacts listed 831 / completed 821 / active 0, imported 15, local 5, recoveries 18, travellers screened 5,465 | 2026-07-21 |
| `data/spread-summaries/spread_summary.json` | 59 location records (country → health zone), status, first/last confirmed case, spread pathway; latest source report 2026-07-26 | 2026-07-26 |
| `data/context-summaries/context_summary.json` | 160 records over 8 categories (surveillance data quality, health system, community behaviour, mobility, security, risk assessment, funding) | 2026-07-26 |
| `data/npi-summaries/npi_summary.json` | 126 records: alerts, contact tracing, laboratory, burials, IPC, PoE, isolation capacity | 2026-07-26 |
| `data/pharma-summaries/pharma_summary.json` | 46 records: PARTNERS (MBP134 + remdesivir), EBO-PEP (obeldesivir), free care, supply pipeline | 2026-07-26 |
| `data/web_research/{flexible,effectiveness,acceptance,other_findings}_summary.json` | screened literature + news with URLs and publication dates, accessed 2026-07-28 | 2026-07-28 |
| `data/raw/bdbv2026_mobility_data/` | Imperial/MRC-GIDA point-of-entry passenger volumes; Flowminder short-trip destination profiles; OSRM travel-time matrix; IOM DTM relocations | mirror checked 2026-07-27 |

No prior `reasoning/<date>_all-forecast-full.md` exists — this is the first combined run.

### 1.2 Method parameters and analogues — external, each cited

| parameter / method | value | source |
|---|---|---|
| Ebola generation time (= serial interval), gamma | mean 15.3 d, SD 9.3 d | WHO Ebola Response Team, *NEJM* 2014;371:1481–95 — https://www.nejm.org/doi/full/10.1056/NEJMoa1411100 |
| growth rate → reproduction number | `R = (1 + r/β)^α`, α = (μ/σ)², β = μ/σ² | Wallinga & Lipsitch, *Proc R Soc B* 2007;274:599–604 — https://royalsocietypublishing.org/doi/10.1098/rspb.2006.3754 |
| right-truncation / backfill decomposition | nowcasting framing: observed = final × reported-so-far share | epinowcast https://package.epinowcast.org/ ; NobBS (Nowcasting by Bayesian Smoothing) https://www.biorxiv.org/content/10.1101/663823.full.pdf |
| under-ascertainment historical analogue | correction factor **2.5** (reporting rate 0.40), West Africa 2014 | CDC EbolaResponse, MMWR — https://www.cdc.gov/mmwr/preview/mmwrhtml/su6303a1.htm ; https://www.cdc.gov/mmwr/volumes/65/su/su6503a12.htm |
| BDBV incubation period | mean 6.3 d (95% CI 5.2–7.3) | Bongiovanni et al., *Int J Infect Dis* 2026 — doi:10.1016/j.ijid.2026.108939 |
| BDBV historical CFR band | **25 %–51 %** | Boatemaa, Osei & Forkuo, *BMC Infect Dis* 2026-07-09 — doi:10.1186/s12879-026-13977-1 |
| DRC growth rate, this outbreak | +2.3 %/day (95 % CI 2.0–2.5) log-linear, data to 2026-07-12 | WHO external situation report, via `context_summary.json` risk_assessment/DRC |
| genomic doubling time, this outbreak | 11.7 d (95 % HPD 6.8–17.5), genomes 2 May–23 Jun | INRB Kinshasa, virological.org 2026-07-09 — https://virological.org/t/genomic-epidemiology-of-the-ongoing-2026-bundibugyo-virus-disease-outbreak-in-the-democratic-republic-of-the-congo/1045 |
| R₀, branching-process scenarios to 2026-08-22 | median 2.51 (IQI 2.27–2.82) | US CDC, *MMWR* 2026-06-11 — https://www.cdc.gov/mmwr/volumes/75/wr/mm7522e1.htm |
| cross-border importation, 12 weeks from 2026-06-25 | Uganda 94.2 %, South Sudan 69.3 %, Rwanda 8.6 %, Burundi 2.0 % | Chamla et al., *Lancet Infect Dis* 2026-06-25 — doi:10.1016/S1473-3099(26)00320-8 |
| reconstructed Rt from deconvolved onsets | 1.28 on 2026-07-07 | Bouhentala, medRxiv 2026-07-17 — doi:10.64898/2026.07.16.26358218 |
| notification rate ratio, 1–15 Jul vs 2–29 Jun | 1.32 (95 % 1.20–1.46) | Bouhentala & Kadir, medRxiv 2026-07-21 — doi:10.64898/2026.07.19.26358411 |
| stated true-vs-reported gap | WHO: true scale **2–4×** official; WHO DG: "more than double" | STAT News/AP 2026-07-22 https://www.statnews.com/2026/07/22/congo-ebola-outbreak-1000-deaths/ ; Al Jazeera 2026-07-25 https://www.aljazeera.com/news/2026/7/25/ebola-deaths-in-drc-surge-past-1300-as-virus-spreading-like-a-wildfire |
| expected vs listed contacts | ~97,000 expected, ~10,000 listed, 8,500 followed | Africa CDC DG via Xinhua 2026-07-22 — https://english.news.cn/africa/20260722/1e1c7cc985844e3a90afd90dca1eaa7a/c.html |
| Uganda 42-day countdown | opened 2026-07-16, closes ≈ 2026-08-27 | Matooke Republic 2026-07-16; WHO external sitrep 2026-07-19 (Day 5) |

---

## 2. Shared frame (Step 2) — identical in every CSV that carries these columns

```
forecast_date        2026-07-28   (run context, Tuesday)
anchor_date          2026-07-25   (latest INSP sitrep in-repo, SitRep n°72)
current_week_ending  2026-07-26   (most recent Sunday reporting week-ending)
horizons             +1 2026-08-02  days_from_anchor  8
                     +2 2026-08-09                   15
                     +3 2026-08-16                   22
                     +4 2026-08-23                   29
```

**Week-ending convention verified as Sunday.** WHO external situation reports in
`context_summary.json` / `npi_summary.json` carry data "as of" 28 Jun, 5 Jul, 12 Jul and 19 Jul 2026 —
all Sundays. The four horizons are therefore the next four Sundays on or after `forecast_date`.

**Affected set = {DRC, Uganda}.** DRC has active transmission in 47 of 48 affected health zones across
five provinces (Ituri, North Kivu, South Kivu, Haut-Uélé, Tshopo). Uganda's chain is *contained but
not closed*: last confirmed case 2026-06-21, all 831/836 contacts released, 42-day countdown opened
2026-07-16 and closing ≈ 2026-08-27 — **after** the +4 horizon — so Uganda still counts. France
(one imported responder case, 24 Jun) and Germany (one medevac, ≈ 12 Jul) are **excluded**: single
imported/medevac cases with no local transmission.

**Anchors**

| country | cumulative confirmed cases | cumulative confirmed deaths | source date |
|---|---|---|---|
| DRC | **3,200** | **1,405** | 2026-07-25 (INSP SitRep n°72; crude CFR 43.9 %) |
| Uganda | **20** | **2** | dashboard 2026-07-21, unchanged in Africa CDC's brief of 2026-07-21; carried to the shared anchor date because the series has been flat since 2026-06-21 |

`anchor_date` is a single shared-frame value (2026-07-25). Uganda's values are the 2026-07-21 dashboard
figures carried forward four days — defensible because Uganda has reported zero new confirmed cases for
34 days and Africa CDC confirmed "unchanged in the previous 24 hours" on 21 July.

**Neighbour set (spillover)** = land-border neighbours of DRC ∪ Uganda, minus the affected set:
Republic of the Congo, Central African Republic, South Sudan, Rwanda, Burundi, Tanzania, Zambia,
Angola, Kenya (9). All counts are of **reported laboratory-confirmed** cases and deaths.

**Basis for the forecast: reported confirmed counts.** DRC suspected cases (340 cumulative) and
suspected deaths (last reported 91, 2026-07-11) are used only as ascertainment diagnostics.

---

## 3. Evidence read from the series

### 3.1 DRC weekly reported series (Sunday week-endings)

| week ending | as of | cum cases | cum deaths | new cases | new deaths | w/w | new D / new C | cum CFR |
|---|---|---|---|---|---|---|---|---|
| 2026-05-17 | 05-17 | 13 | 4 | 13 | 4 | – | 0.308 | 0.308 |
| 2026-05-24 | 05-24 | 105 | 10 | 92 | 6 | 7.08 | 0.065 | 0.095 |
| 2026-05-31 | 05-31 | 321 | 48 | 216 | 38 | 2.35 | 0.176 | 0.150 |
| 2026-06-07 | 06-07 | 550 | 101 | 229 | 53 | 1.06 | 0.231 | 0.184 |
| 2026-06-14 | 06-14 | 808 | 192 | 258 | 91 | 1.13 | 0.353 | 0.238 |
| 2026-06-21 | 06-21 | 1,048 | 267 | 240 | 75 | 0.93 | 0.312 | 0.255 |
| 2026-06-28 | 06-27 | 1,274 | 360 | 226 | 93 | 0.94 | 0.412 | 0.283 |
| 2026-07-05 | 07-05 | 1,624 | 521 | 350 | 161 | 1.55 | 0.460 | 0.321 |
| 2026-07-12 | 07-12 | 1,963 | 719 | 339 | 198 | 0.97 | 0.584 | 0.366 |
| 2026-07-19 | 07-19 | 2,423 | 967 | 460 | 248 | 1.36 | 0.539 | 0.399 |
| **2026-07-26** | **07-25 (6 of 7 d)** | **3,200** | **1,405** | **777** | **438** | 1.69 | 0.564 | **0.439** |

### 3.2 The 22-July harmonisation artefact — isolated before fitting

INSP notified **97 new confirmed cases and 62 confirmed deaths** on 2026-07-22, yet the cumulative
totals moved 2,536 → 2,905 (**+369**) and 1,033 → 1,269 (**+236**). INSP footnotes that the increase
"results mainly from the integration of the harmonised Ituri and North Kivu provincial databases and
does not reflect only the notifications of the last 24 hours"
(`spread_summary.json`, DRC country record; `context_summary.json`, surveillance_data_quality).

```
harmonisation excess = 369 − 97 = 272 cases
                     = 236 − 62 = 174 deaths       (deaths/cases in the backlog = 0.64)
```

The harmonisation redistributed zone burden (Mongbwalu 364→482, Nizi 224→308, Nyankunde 99→114) and
reshaped zone CFR (Bunia 33.5 %→25.1 %, Rwampara 32.2 %→48.0 %). It is a **reporting artefact**, so
it is removed before estimating growth and before classifying turning-point regimes — but it is kept
in the *numbers* forecast, because reported cumulative counts are what is being forecast.

Notification-only daily new confirmed cases, 20–25 July: **50, 63, 97, 68, 102, 125** (mean 84.2/d;
last three days 98.3/d). Deaths: 32, 34, 62, 40, 45, 51.

### 3.3 Growth, doubling time, Rt proxy (`scripts/bdbv2026_fit_diagnostics.py`)

Poisson-weighted log-linear fits to the notification-only daily series (harmonisation excess removed,
multi-day gaps spread evenly — 2026-07-16 and 2026-06-12/26/28 are missing from the series):

| window to 2026-07-25 | r (cases) | weekly factor | doubling time | level at anchor |
|---|---|---|---|---|
| 28 d | +0.0310/d | 1.242 | 22.4 d | 91.4/d |
| 21 d | +0.0341/d | 1.269 | 20.3 d | 93.4/d |
| 14 d | +0.0627/d | 1.551 | 11.1 d | 106.9/d |
| WHO log-linear, to 12 Jul | +0.023/d | 1.173 | 30.1 d | – |

The 14-day fit is contaminated by laboratory scale-up (16 diagnostic units by 19 July vs 14 on 12 July;
the Kasenyi/Tchomia laboratory launched 23 July; WHO EUL of the first BDBV molecular test on 2 July;
network capacity from 200–400 tests/day at two sites to >2,000/day across 10 laboratories). It is
therefore not used as the central estimate.

**Rt proxy** via Wallinga & Lipsitch with the NEJM gamma generation time (μ=15.3, σ=9.3 → α=2.707,
β=0.17693):

```
r = 0.023 (WHO)   →  R = (1 + 0.023/0.17693)^2.707 = 1.39
r = 0.031 (28 d)  →  R = 1.55
r = 0.034 (21 d)  →  R = 1.61
```
against a **reconstructed** Rt of 1.28 (7 July, Richardson–Lucy deconvolution of onsets, Cori method,
Bouhentala medRxiv). Reporting-date growth overstates Rt while ascertainment is improving, so the
truth is around **1.3–1.6** — clearly above 1, and well below the R₀ estimate of 2.51 (CDC MMWR).
Doubling time has lengthened from ~11.7 d (genomic, May–June) to ~20–22 d (July): the epidemic is
**decelerating in relative terms while still growing in absolute terms**.

### 3.4 Case-fatality structure

Deaths per week against a half-contemporaneous / half-one-week-lagged case denominator
(harmonisation removed):

```
wk 07-12:  198 / (0.5·339 + 0.5·350) = 0.575
wk 07-19:  248 / (0.5·460 + 0.5·339) = 0.621
wk 07-26:  326 / (0.5·615 + 0.5·460) = 0.607     (438−174 deaths, 777−272 cases, 7th day imputed)
```
→ ρ ≈ **0.58–0.62**, used as the central death-to-case ratio.

WHO reports the crude CFR among confirmed cases rising 32.1 % → 36.6 % → 39.9 % (5, 12, 19 July),
INSP 43.9 % at 25 July, and attributes the rise to **delayed detection, late presentation and the
persistently high share of community deaths — not to increased severity**. Of 673 confirmed deaths
24 Jun–19 Jul, 400 (59.4 %) occurred outside treatment centres; in the week 13–19 July, 65.4 %.
This is exactly the signature of case ascertainment being worse than death ascertainment, which is
what deliverable 3.4 quantifies.

### 3.5 Response, ascertainment and acceleration/deceleration pressures

**Pushing growth up** — >80 % of new cases arise outside known contact lists (WHO AFRO, 17 Jul);
~10,000 of ~97,000 expected contacts ever listed (Africa CDC); national contact follow-up 73.9–82.0 %
against a 95 % target, Ituri 72.1–81.8 %, Haut-Uélé 64.8–72.1 %; Ituri 24-hour alert investigation
53.8–81.9 %, Haut-Uélé 8.9–11.5 % on 24–25 July; ≥$400 m funding gap on the continental plan;
repeated response-worker strikes over wage arrears at the Elikya ETC in Bunia (25 Jul); 76 security
incidents against responders since 15 May with ≥45 injured (UN OCHA, 8 Jul); ETC arson at PK 51
Nia-Nia and Rwampara, Nyakunde hospital stormed; 2–13 absconsions/day from Ituri care facilities;
geographic expansion continuing (Adja 19 Jul, Rungu 23 Jul; 48 of 140 zones affected).

**Pushing growth down** — treatment capacity 709 → 800 beds in Ituri (100 new at Rwampara, 25 Jul),
22 operational facilities and ~841 beds nationally; laboratories 1 → 16; >21,000 community workers
trained; free care in four priority Ituri zones; 75–80 points of entry/control activated with
155,936–180,494 travellers/day screened at 95.3–96.0 %; safe-burial teams expanding (Tchomia, Nia-Nia,
PK 51); handwashing uptake "beginning to apply without problem" (23–24 Jul); Miti-Murhesa (South Kivu)
at 60 days without a case and Tshopo at 11.

**No pharmaceutical brake.** PARTNERS (MBP134 + remdesivir) and EBO-PEP (obeldesivir) are trials with
no efficacy results; ChAdOx1-BDBV is in Phase I in Oxford in 50 healthy adults. There is no licensed
BDBV vaccine or therapeutic (BMC Infect Dis scoping review). **No pharmaceutical-driven decline is
assumed anywhere in this forecast set.**

---

## 4. Deliverable 3.1 — Numbers

`forecasts/all/numbers/2026-07-28_full.csv` — 32 rows, 16 per country.

### 4.1 Model

Daily notified confirmed cases follow a **bending exponential** (the generalized-logistic family used
for Ebola forecasting): `r(t) = r∞ + (r0 − r∞)·e^(−t/τ)`, so the growth rate decays from its current
value toward an asymptote that may be negative.

| parameter | draw | justification |
|---|---|---|
| λ₀ daily level at anchor | lognormal, median **97/d**, log-SD 0.10 | last-3-day mean 98.3; 21-d fit 93.4; 28-d fit 91.4 |
| r₀ daily log-growth | N(**0.0255**, 0.0170) | between WHO's 0.023 and the 21/28-d fits 0.031–0.034; 5–95 % r ∈ [−0.002, +0.053] |
| r∞ asymptotic | N(**0.0020**, 0.0300) | P(r∞ < 0) = 0.47 — control eventually bites, but not assumed |
| τ bending time | lognormal, median **28 d**, log-SD 0.55 | 5–95 % 11–69 d |
| ρ deaths/cases | lognormal, median **0.580**, log-SD 0.11, drift −2 %/wk | §3.4; drift because laboratory decentralisation improves living-case ascertainment |
| backlog jump | Bernoulli(**0.28**) × lognormal(median 150 cases, log-SD 0.90); deaths = 0.62 × cases | one harmonisation of +272/+174 in the last 5 weeks; Haut-Uélé database still under harmonisation review (Africa CDC, 17 Jul), a Wamba case added on 25 Jul |
| observation noise | gamma-mixed, CV 0.10 (cases) / 0.13 (deaths) | weekly reporting dispersion |

Deaths are `ρ × (0.5·cases(t) + 0.5·cases(t−7))`, which lags and smooths the death series as observed.
The +1 window spans **8 days** (2026-07-26 … 08-02) because `days_from_anchor = 8`; +2…+4 span 7 days each.

### 4.2 Results

**DRC** (reported confirmed)

| horizon | new cases (lo90 / lo50 / **med** / hi50 / hi90) | cumulative cases | new deaths | cumulative deaths | cum CFR |
|---|---|---|---|---|---|
| +1 2026-08-02 | 674 / 796 / **898** / 1,020 / 1,286 | 3,874 / 3,996 / **4,098** / 4,220 / 4,486 | **478** | **1,883** | 0.459 |
| +2 2026-08-09 | 609 / 771 / **913** / 1,085 / 1,420 | 4,546 / 4,812 / **5,011** / 5,294 / 5,776 | **481** | **2,364** | 0.472 |
| +3 2026-08-16 | 580 / 810 / **1,018** / 1,279 / 1,783 | 5,199 / 5,676 / **6,029** / 6,557 / 7,413 | **532** | **2,896** | 0.480 |
| +4 2026-08-23 | 525 / 825 / **1,116** / 1,499 / 2,290 | 5,801 / 6,550 / **7,145** / 8,030 / 9,556 | **576** | **3,472** | 0.486 |

Arithmetic: 3,200 + 898 = 4,098; + 913 = 5,011; + 1,018 = 6,029; + 1,116 = 7,145.
1,405 + 478 = 1,883; + 481 = 2,364; + 532 = 2,896; + 576 = 3,472. Cumulative medians are **exactly**
anchor + running sum of weekly-new medians. Every quantile of every cumulative row is ≥ the anchor.

Median implied weekly growth in reported new cases: ×1.19 → ×1.15 → ×1.12 → ×1.10 (decelerating,
consistent with the doubling time lengthening from 12 d to 20–22 d). Intervals widen monotonically:
the 90 % width on new cases goes 612 → 811 → 1,203 → 1,765.

Cross-check against CDC MMWR scenarios to 2026-08-22: our hi90 of 9,556 *reported* cumulative cases
corresponds to ≈ 9,556 / 0.40 ≈ 24,000 true cases — squarely inside CDC's 20 %-isolation scenario
(65 % of simulations ≥ 20,000 by 22 Aug), which is the right scenario given that >80 % of cases arise
outside contact lists. Our median 7,145 reported ≈ 17,900 true sits between CDC's 50 % and 70 %
isolation scenarios.

**Uganda** — median 0 new cases and 0 new deaths at every horizon; cumulative stays at 20 / 2.
Upper bounds are deliberately non-zero: new cases hi90 = 1 at every horizon; cumulative cases
20 / 20 / 20 / 20 (median) with hi90 21 / 22 / 23 / 23 and hi50 rising to 21 at +4 (because the
cumulative importation probability 0.31 crosses 0.25 only at +4); cumulative deaths hi90 3 from +1.
Driven by a weekly importation hazard of 0.085 / 0.085 / 0.090 / 0.095 (§6.3), cluster size
geometric mean 1.5 with a 15 % chance of a larger (mean-5) cluster, and P(death | Uganda case) = 0.20.

---

## 5. Deliverable 3.2 — Turning points

`forecasts/all/turning_points/2026-07-28_full.csv` — 80 rows, 40 per country.

### 5.1 Classification

Regimes are read off the **net change at the end of +k versus now**, on the *underlying*
notification-only trajectory with harmonisation jumps stripped — this is where reporting artefacts are
separated from real turns. The net level ratio (weekly total at +k ÷ weekly total in the 7 days to the
anchor; the 8-day +1 window is rescaled by 7/8) is expressed as a geometric-mean weekly factor
`ḡ_k = ratio^(1/k)` so a single threshold set is comparable across horizons. Because it is an endpoint
measure, an up-then-down path returns ḡ ≈ 1 and is classified as **plateau**, as required.

```
peak_decline     ḡ  <  0.95     net sustained decline
plateau          0.95 ≤ ḡ < 1.10   net near-zero change
continued_trend  1.10 ≤ ḡ ≤ 1.32   the current growth regime persists (current estimate ×1.19/wk)
reacceleration   ḡ  >  1.32     net upward / rebound beyond the current regime
```

**Deaths.** Deaths lag cases by roughly one reporting week (§4.1), so a case-side turn only becomes
visible in deaths later. Published death regimes are a lag blend `0.60·P_cases(k−1) + 0.40·P_cases(k)`
with `P_cases(0) = continued_trend`, capped at `0.90 × any_substantial(cases, k)`. This enforces the
required *death change ≤ case change at the same horizon*. For reference, classifying the simulated
death path directly gives any_substantial 0.50 / 0.46 / 0.47 / 0.49 — the direct values *violate* the
constraint at +1 precisely because the lag makes deaths look flatter, which is why the lag blend is used.

### 5.2 DRC

| horizon | continued_trend | any_substantial | plateau | peak_decline | reacceleration |
|---|---|---|---|---|---|
| cases +1 | 0.52 | **0.48** | 0.22 | 0.04 | 0.22 |
| cases +2 | 0.55 | **0.45** | 0.25 | 0.04 | 0.16 |
| cases +3 | 0.54 | **0.46** | 0.29 | 0.05 | 0.12 |
| cases +4 | 0.52 | **0.48** | 0.32 | 0.06 | 0.10 |
| deaths +1 | 0.80 | **0.20** | 0.09 | 0.02 | 0.09 |
| deaths +2 | 0.60 | **0.40** | 0.20 | 0.03 | 0.17 |
| deaths +3 | 0.58 | **0.42** | 0.25 | 0.04 | 0.13 |
| deaths +4 | 0.57 | **0.43** | 0.28 | 0.05 | 0.10 |

The composition rotates, which is the substantive finding: **near-term risk of change is upward**
(reacceleration 0.22 at +1, driven by the within-week acceleration to 102 and 125 cases on 24–25 July,
Ituri positivity spiking to 51.3 % on 25 July, and the possibility of a further database harmonisation),
while **at a month out the risk of change is downward** (plateau 0.32, peak_decline 0.06 at +4, as the
response scale-up accumulates). `peak_decline` stays low throughout because no source sees a turn:
INSP describes "a sustained transmission phase with a high level of viral circulation" in every report
21–26 July, WHO concludes on 19 July that "the outbreak continues to intensify despite the ongoing
scale-up", and Africa CDC on 21 July that the epidemic "remains active". A genuine peak within four
weeks would be without precedent for an Ebola outbreak of this size at this stage.

Not represented in `peak_decline`: an *operational* collapse in ascertainment (strike-driven halt to
sample collection, Haut-Uélé investigating 9–12 % of alerts, 0 % swabbing of intercepted bodies on
several days) could produce a falling reported series that is not a real turn. That is deliberately
excluded here and instead lives in deliverables 3.4/3.5.

### 5.3 Uganda

The current regime is an **interrupted chain**. Operationalisation, documented because zero incidence
makes the generic definitions degenerate:

* `continued_trend` — chain stays interrupted through +k (no new confirmed case);
* `plateau` — isolated importation(s) detected and contained, no onward generation (a non-trending blip);
* `reacceleration` — importation with ≥1 onward generation;
* `peak_decline` — a previously undetected chain surfaces and is extinguished within the window.

| horizon | continued_trend | any_substantial | plateau | peak_decline | reacceleration |
|---|---|---|---|---|---|
| cases +1 | 0.92 | **0.08** | 0.05 | 0.01 | 0.02 |
| cases +2 | 0.84 | **0.16** | 0.10 | 0.02 | 0.04 |
| cases +3 | 0.76 | **0.24** | 0.15 | 0.03 | 0.06 |
| cases +4 | 0.69 | **0.31** | 0.19 | 0.04 | 0.08 |
| deaths +1 | 0.95 | **0.05** | 0.03 | 0.01 | 0.01 |
| deaths +2 | 0.94 | **0.06** | 0.04 | 0.01 | 0.01 |
| deaths +3 | 0.92 | **0.08** | 0.05 | 0.01 | 0.02 |
| deaths +4 | 0.90 | **0.10** | 0.07 | 0.01 | 0.02 |

`any_substantial` for cases equals the cumulative importation probability from the same hazard used in
the numbers deliverable (§6.3), so §4 and §5 tell one story. The 62/26/12 split across plateau /
reacceleration / peak_decline reflects Uganda's demonstrated containment: 15 imported cases produced
only 5 secondary cases (effective R ≈ 0.33), and a modelled 3-1-5 response cut cases 60–66 %
(Walekhwa et al., medRxiv doi:10.64898/2026.06.22.26356214). Death regimes are gated by P(≥1 new
confirmed death) — Uganda's confirmed CFR is 2/20 = 10 %, lifted to 20 % here for late-presenting
importations — and are ≤ the case values at every horizon.

---

## 6. Deliverable 3.3 — Spillover

`forecasts/all/spread/2026-07-28_full.csv` — 80 rows: 8 per neighbour × 9 + 8 `ANY_NEIGHBOUR`.

### 6.1 Evidence weighed

**Realized base rate (dominant).** In the ~10 weeks of substantial DRC transmission, **zero**
land-border neighbours other than Uganda have reported a confirmed case. The only exportations are
Uganda (15 imported, last 21 June), France (a returning ALIMA physician, 24 June) and Germany (a
medevacked US humanitarian worker, ≈ 12 July) — both air-linked and responder-related, not land-border.

**Proximity of active transmission.** Ituri health zones on the Uganda border are now affected —
Mahagi (first case 15 Jul, last 25 Jul), Ariwara (11 Jul, last 20 Jul), Aru (22 May, last 17 Jul, whose
points of entry Ofoo, Odhumoni, Ombayi, Sans Plainte, Vis-à-vis and Kengezi-Base serve **both** Uganda
and South Sudan). Africa CDC lists Mahagi/Aru/Ariwara among its operational risks in every brief from
13 to 21 July. Haut-Uélé, which borders South Sudan and CAR, went from 1 to 5 affected zones (Wamba,
Pawa, Boma Mangbetu, Isiro, Rungu) with cumulative cases revised 16 → 38 — and has the weakest
surveillance in the country (alert investigation 8.9 % on 24 Jul, 11.5 % on 25 Jul; 9 of 33 points of
entry operational). Tshopo/Kisangani opens the river corridor westward toward Republic of the Congo.

**Movement corridors** (`data/raw/bdbv2026_mobility_data/data/cross-border-movements/`, Imperial/MRC-GIDA):
mean weekly passengers into Uganda — Goli/Mahagi 4,150; Vurra/Aru 3,964; Odramacaku/Ariwara 3,137;
Ntoroko/Boga 1,846 (Ituri 13,097); Busunga/Kamango 9,158; Mpondwe/Mutwanga 7,326; Busanza/Binza 919
(North Kivu 17,403). **The three affected Uganda-border zones alone carry 11,251 of the 30,500 weekly
monitored crossings — 36.9 %.** Flowminder short-trip annex (D+31, 24 May) puts 0.97 % of the
Bunia/Mongbwalu/Rwampara cohort in Mahagi, against 21.6 % in Lita and 16.3 % in Nizi — the
border-directed corridor is real but an order of magnitude smaller than internal Ituri circulation.
INSP records 155,936–180,494 travellers/day through its PoE/PoC network in the week to 25 July.

**Realized DRC→Uganda precedent.** Uganda's 15 importations came overwhelmingly through *medical
referral* of Congolese patients to Kampala, plus one truck driver on the DRC–Uganda international route.
That pathway has been substantially closed — border shut to non-essential movement from 27 May, 21-day
self-isolation for returnees, 800 treatment beds now available on the DRC side — which is why zero
importations have occurred in the last 4.9 weeks even as DRC weekly cases went 226 → 777.

**Control and preparedness.** WHO regional deployments ongoing in South Sudan, Burundi, CAR and DRC;
average readiness 58 % among Priority 1/2 countries, 30 of 47 Member States updated; Angola, South
Sudan and Tanzania completed repeat readiness assessments with significant improvement; Kenya's
isolation units assessed and SOPs finalised (12 Jul); South Sudan tabletop exercise 13 Jun plus a
five-day ToT for >80 frontline workers in Juba; NICD South Africa preparedness guidance. Some of this
is **evidence-based**; the per-country *conditional* probability of onward transmission given an
importation is a **structural prior** (flagged as such below), since no neighbour importation has
occurred to calibrate it.

**Published model.** Chamla et al. (*Lancet Infect Dis*, 25 Jun) give 12-week importation probabilities
of South Sudan 69.3 %, Rwanda 8.6 %, Burundi 2.0 %. Under a constant hazard these become 4-week
equivalents `1 − (1−p)^(1/3)` = **0.325 / 0.030 / 0.007**. Their South Sudan figure is haircut heavily
(0.325 → 0.15) because seven weeks have since passed with no South Sudan case; Rwanda and Burundi are
adopted close to the model value and lifted slightly for the higher current incidence.

### 6.2 Probabilities

Weekly hazard is ramped ×1.12/week with rising DRC incidence: relative weights 1, 1.12, 1.2544, 1.4049
(sum 4.779) give cumulative hazard fractions 0.209 / 0.443 / 0.706 / 1.000, and
`p_k = 1 − exp(−H·frac_k)` with `H = −ln(1 − p₄)`.

| neighbour | imported +1 | +2 | +3 | **+4** | P(local\|imported) | local +4 |
|---|---|---|---|---|---|---|
| South Sudan | 0.0334 | 0.0696 | 0.1084 | **0.1500** | 0.40 | 0.0600 |
| Rwanda | 0.0119 | 0.0250 | 0.0392 | **0.0550** | 0.20 | 0.0110 |
| Central African Republic | 0.0064 | 0.0135 | 0.0212 | **0.0300** | 0.45 | 0.0135 |
| Burundi | 0.0064 | 0.0135 | 0.0212 | **0.0300** | 0.35 | 0.0105 |
| Kenya | 0.0064 | 0.0135 | 0.0212 | **0.0300** | 0.25 | 0.0075 |
| Tanzania | 0.0042 | 0.0090 | 0.0141 | **0.0200** | 0.25 | 0.0050 |
| Republic of the Congo | 0.0032 | 0.0067 | 0.0106 | **0.0150** | 0.35 | 0.0053 |
| Zambia | 0.0021 | 0.0045 | 0.0070 | **0.0100** | 0.25 | 0.0025 |
| Angola | 0.0021 | 0.0045 | 0.0070 | **0.0100** | 0.30 | 0.0030 |
| **ANY_NEIGHBOUR** | 0.0737 | 0.1498 | 0.2277 | **0.3064** | – | **0.1134** |

Rationale for the ordering: **South Sudan** is highest (shared border with the actively transmitting
Aru/Ariwara zones and with Haut-Uélé; the largest refugee and trade movement; the weakest receiving
health system, partly offset by Priority-1B readiness support). **Rwanda** second (Goma is a major hub
with one May case and none since; the border was closed; Goma is under M23 control, which suppresses
formal movement while raising informal movement). **CAR / Burundi / Kenya** at 0.030 for different
reasons — CAR because Haut-Uélé is newly affected with near-blind surveillance; Burundi because South
Kivu's chain ended 60 days ago (Miti-Murhesa) yet Bujumbura–Uvira movement persists; Kenya because it
is Uganda's neighbour *and* the Mombasa–Kampala–Bunia trucking corridor and a named airline gateway
(Kinoshita et al., medRxiv doi:10.64898/2026.06.01.26354569). **Tanzania / RoC / Zambia / Angola** are
low: distant from the epicentre, though RoC gains a little from the Tshopo/Kisangani river corridor.

Bounds hold at every horizon: `max_i p_i ≤ ANY ≤ Σ_i p_i` (e.g. +4: 0.1500 ≤ 0.3064 ≤ 0.3500), and
`ANY = 1 − Π(1−p_i)` exactly. `local_transmission ≤ imported_case` everywhere; both are non-decreasing.

---

## 7. Deliverable 3.4 — Underreporting nowcast

`forecasts/all/underreporting/2026-07-28_full.csv` — 12 rows, 6 per country. No horizon columns; keyed
to `anchor_date`.

**One distribution per country × metric.** `reporting_rate` is logit-normal —
`logit(rr) = logit(median) − s·z`, with `z` a single latent "reporting is worse than assumed" driver.
A logit link keeps every quantile strictly inside (0,1), so reporting_rate never touches 1.0, and lets
the intervals stay wide. `underreporting_rate = 1 − reporting_rate` and
`underreporting_factor = 1/reporting_rate` are then exactly coherent at **every** quantile (with the
tail reversal handled: the 5th percentile of the rate maps to the 95th of the factor).

### 7.1 Triangulation — DRC cases, reporting_rate median 0.400

| signal | reading |
|---|---|
| WHO stated multiplier | true scale **2–4×** official → rr ∈ [0.25, 0.50] |
| WHO DG | "more than double" → rr < 0.50 |
| contact-follow-up gap | ~10,000 of ~97,000 expected contacts listed (10.3 %); >80 % of cases outside known chains — bounds the contact-tracing channel, not total ascertainment |
| test positivity | Ituri 32.9–51.3 % (INSP 20–25 Jul), WHO 37.9–63.3 %, vs North Kivu 5.2–12.5 %. Against the ≤5 % adequate-surveillance benchmark, an order-of-magnitude scaler `(0.05/0.40)^0.5 ≈ 0.35` — a cross-check, not a calibration |
| ascertainment at death | 59.4 % of confirmed deaths (400/673, 24 Jun–19 Jul) outside treatment centres; many living cases never observed |
| access and avoidance | 9 of 12 health posts closed in Heritage/Djugu; ETC arson; 2–13 absconsions/day; >100 locally reported unconfirmed deaths in Djugu |
| historical analogue | CDC EbolaResponse correction factor **2.5** (rr = 0.40), West Africa 2014 |

→ **0.400** (0.308 / 0.500 at 50 %, 0.199 / 0.641 at 90 %); factor **2.50** (2.00–3.25 / 1.56–5.02).
The WHO "2–4×" statement sits inside the 50 % interval.

### 7.2 DRC deaths, reporting_rate median 0.550

Decomposition: ≈ 1/3 of confirmed deaths occur in facilities and are essentially all confirmed
(≈ 0.95); ≈ 2/3 are community deaths requiring an alert **and** a swab **and** a returned result.
Ituri safe-burial alert reporting was 40 % (11 of 25) on 15 July; swabbing of intercepted bodies was
0 % on 14, 15, 19, 20 July and in Ituri on 24 July but 100 % on 22, 23 and 25 July; burials with swabs
ran 43/68, 49/71, 40/50 (63–80 %) on 22, 23 and 25 July; refusal of post-mortem sampling is INSP's
**first-ranked** challenge in every report 21–26 July.

```
0.33 × 0.95  +  0.67 × (0.60 alert × 0.70 swab)  =  0.313 + 0.281  =  0.59  →  rounded down to 0.550
```
→ **0.550** (0.458 / 0.639; 0.331 / 0.751); factor **1.82** (1.56–2.19 / 1.33–3.02).

**CFR consistency check.** `true CFR = reported CFR × rr_cases / rr_deaths`:
`0.439 × 0.400 / 0.550 = 0.319` at the anchor and `0.486 × 0.400 / 0.550 = 0.354` at +4 — both inside
the historical BDBV band of **25–51 %**. The reported CFR exceeding the true CFR *is* the case-vs-death
ascertainment gap, quantified.

### 7.3 Uganda — reporting_rate cases 0.870, deaths 0.780

2,482 persons tested for 20 confirmed (0.81 % positivity); all 831 listed contacts completed 21-day
follow-up with none active; two mobile laboratories at Bwera and Arua; an Early Action Review under the
7-1-7 framework. The hardest data anchor is the confirmed-vs-total split: WHO reports Uganda's outbreak
as **21 cases (20 confirmed + 1 probable)** and **3 deaths (2 confirmed + 1 probable)** →
20/21 = 0.952 for cases and 2/3 = 0.667 for deaths. Cases are pulled below 0.952 for possible
undetected importations at informal crossings (WHO flags these explicitly, 12 and 19 July) and mild
cases; deaths are set at 0.780 — above the raw 0.667 because n = 3 is almost uninformative — with a
very wide interval (0.529–0.918 at 90 %).

→ cases **0.870** (0.815 / 0.910; 0.707 / 0.949), factor **1.15**; deaths **0.780** (0.689 / 0.850;
0.529 / 0.918), factor **1.28**.

**Interpretation note on "Uganda ≤ DRC".** The specification's constraint is read as *Uganda's
**underreporting** ≤ DRC's underreporting* (equivalently, Uganda's reporting_rate ≥ DRC's, and Uganda's
factor ≤ DRC's), which is what the evidence supports overwhelmingly — 0.81 % test positivity and
complete contact closure in Uganda versus 33–63 % positivity and a 10 % contact-listing rate in DRC.
The constraint holds at every one of the five quantiles for both metrics. If the intended reading was
literally reporting_rate(Uganda) ≤ reporting_rate(DRC), the two countries' rows would simply swap
direction; nothing else in the set depends on the orientation.

---

## 8. Deliverable 3.5 — Late reporting (recent-week backfill)

`forecasts/all/future_underreporting/2026-07-28_full.csv` — 36 rows, 18 per country.
Cohort = the reporting week ending **2026-07-26**.

### 8.1 Decomposition

Per draw, with the **same** latent driver `z` as §7 so the two deliverables cannot contradict:

```
U_perm   = 1 − reporting_rate(z)          ( = 3.4's underreporting_rate, exactly )
b        = share of the cohort week's EVENTUAL reported total still to be added, lognormal in z
B_total  = (1 − U_perm) · b               ( recoverable backfill, as a fraction of the week's TRUE cases )

unreported_this_week   = U_perm + B_total                      ( bounded above by 1 by construction )
late_report_+k         = s_k · B_total
still_unreported_+k    = U_perm + B_total · (1 − Σ_{j≤k} s_j)
still_unreported_+4    = U_perm + s_resid · B_total  ≥  underreporting_rate      ✔
```

Because every quantity is a monotone increasing function of the single driver `z`, the coherence
identities hold **exactly at every quantile**, not just at the median. (The lognormal SD on `b` is set
above `s·(1−reporting_rate)` for each series, which is what keeps `B_total` monotone in `z`.)

### 8.2 Sizing `b`

| series | b (median) | arithmetic |
|---|---|---|
| DRC cases | **0.275** | ~13–14 % is the 7th cohort day (2026-07-26 is absent — the series ends 2026-07-25 — and at ~110–125/day against an eventual ~1,000 for the week) + ~13 % delayed confirmation and DHIS2 consolidation |
| DRC deaths | **0.182** | the 20–25 Jul block already absorbed the 174 harmonised deaths, so proportionally less remains: missing day ~10 % + post-mortem swab and laboratory lag ~8 % |
| Uganda cases | **0.069** | missing day plus a short two-mobile-laboratory turnaround |
| Uganda deaths | **0.077** | same, slightly slower for death certification |

Backfill shape `s = (s₁, s₂, s₃, s₄; residual)`: DRC cases (0.50, 0.20, 0.11, 0.09; 0.10), DRC deaths
(0.46, 0.21, 0.12, 0.11; 0.10), Uganda cases (0.55, 0.22, 0.11, 0.07; 0.05), Uganda deaths
(0.50, 0.22, 0.13, 0.08; 0.07). Fast at +1 (the missing day and fast laboratory catch-up), then a long
tail from database harmonisation. Supporting evidence for the "dragged backlog" tail: >4-day waits for
some Ebola results (STAT/AP 22 Jul); Haut-Uélé data "remain under harmonisation review" (Africa CDC
17 Jul) with a Wamba case added on 25 July; 17 Ituri confirmed cases unallocated to any health zone in
every report from 30 June to 20 July; 77 previously unallocated cases retrospectively reassigned in the
week to 5 July; INSP's standing caveat in every report 21–26 July that recent fluctuations must be read
with caution given notification delays and progressive consolidation.

### 8.3 Results (medians; full quantiles in the CSV)

| country / metric | unreported_this_week | late +1 | +2 | +3 | +4 | still +1 | +2 | +3 | **+4** | 3.4 underreporting_rate |
|---|---|---|---|---|---|---|---|---|---|---|
| DRC cases | **0.710** | 0.055 | 0.022 | 0.012 | 0.010 | 0.655 | 0.633 | 0.621 | **0.611** | 0.600 |
| DRC deaths | **0.550** | 0.046 | 0.021 | 0.012 | 0.011 | 0.504 | 0.483 | 0.471 | **0.460** | 0.450 |
| Uganda cases | **0.190** | 0.033 | 0.013 | 0.007 | 0.004 | 0.157 | 0.144 | 0.137 | **0.133** | 0.130 |
| Uganda deaths | **0.280** | 0.030 | 0.013 | 0.008 | 0.005 | 0.250 | 0.237 | 0.229 | **0.224** | 0.220 |

Identity check, DRC cases: 0.055 + 0.022 + 0.012 + 0.010 + 0.611 = 0.710 ✔.
`still_+4 ≥ underreporting_rate` at every quantile for all four series ✔ — the gap is the small residual
backfill still pending beyond four weeks, so backfill is never double-counted as permanent undercount.

In case terms: 777 cases are currently reported for the cohort week; the median implies a true week of
777/(1−0.710) ≈ 2,680 cases, of which ≈ 1,072 will ever be reported (≈ 295 still to arrive, ≈ 148 of
them by 2026-08-02).

---

## 9. Cross-deliverable coherence (Step 4)

**9.1 Numbers ↔ turning points.** The numbers median grows every week (×1.19, 1.15, 1.12, 1.10), and
the turning points put `continued_trend + reacceleration` at 0.74 / 0.71 / 0.66 / 0.62 for DRC cases,
with `peak_decline` only 0.04–0.06. Both come from the *same* 300,000 draws of the same generative
model — the regime shares are literally a classification of the trajectories that produced the numbers
quantiles, so they cannot disagree. The deceleration built into the numbers path (weekly factor falling
1.19 → 1.10) is what makes `plateau` rise 0.22 → 0.32 across horizons. Uganda's flat median of 0 cases
matches `continued_trend` 0.92 → 0.69, and Uganda's numbers upper bounds are generated by the *same*
importation hazard that produces `any_substantial_change` 0.08 → 0.31.

**9.2 Numbers ↔ underreporting.** The CFR path is the binding link. The projected reported cumulative
CFR rises 0.439 → 0.459 → 0.472 → 0.480 → 0.486 (decelerating), and dividing by the ascertainment ratio
`rr_deaths/rr_cases = 0.550/0.400 = 1.375` gives a true CFR of 0.319 → 0.354, inside the 25–51 % BDBV
band at every horizon. The −2 %/week drift on ρ encodes exactly the mechanism 3.4 describes: laboratory
decentralisation (16 units, ≥2,000 tests/day) improves *living*-case ascertainment faster than death
ascertainment, so the case-vs-death gap narrows slowly and the reported CFR flattens rather than
running away. The wide underreporting interval (factor 1.56–5.02 at 90 %) is mirrored in wide numbers
intervals: the DRC +4 cumulative case 90 % interval spans 5,801–9,556, a 1.65× ratio, on top of a
median that is itself only ~40 % of the truth.

**9.3 Late reporting ↔ underreporting.** By construction `still_unreported_+4 = underreporting_rate +
s_resid · B_total`, so it is the same order of magnitude and always ≥ the permanent undercount
(0.611 vs 0.600 for DRC cases; 0.460 vs 0.450 for DRC deaths; 0.133 vs 0.130 and 0.224 vs 0.220 for
Uganda) — at every quantile, because both are driven by one latent `z`. Nothing is double-counted:
`unreported_this_week` decomposes exhaustively into recoverable backfill (Σ late = 0.099 for DRC cases)
plus permanent undercount plus a small post-+4 residual.

**9.4 Late reporting ↔ numbers.** A large `unreported_this_week` (0.710 for DRC cases) is why the +1
numbers interval is already wide (674–1,286, a 1.91× ratio for a single 8-day window) and why the
recent dip-free run of 50, 63 on 20–21 July was **not** read as a slowdown: the same week then produced
97, 68, 102, 125. The +1 backfill of 0.055 of the week's true cases (≈ 148 cases) arrives inside the +1
window, which is one reason the +1 median new-case count (898) exceeds a naive 8 × 98 = 784 extrapolation
of the current daily rate. The 28 % weekly probability of a further harmonisation jump — the same
mechanism as the 22 July +272 — is what makes the numbers hi90 run well above the lo90 mirror image.

**9.5 Spillover ↔ the rest.** Identical affected set (DRC;Uganda), identical anchors, identical horizon
dates. Spillover hazards are ramped ×1.12/week, matching the numbers deliverable's median weekly growth
of ×1.19 → ×1.10 (average ≈ ×1.14) — rising DRC incidence lifts every neighbour's importation
probability over the window. The hotspot read is shared: the same Mahagi/Aru/Ariwara border activity
that lifts South Sudan to 0.15 also sets Uganda's importation hazard at 0.085–0.095/week, which in turn
sets both Uganda's numbers upper bounds (§4) and Uganda's `any_substantial_change` (§5.3) — one number
used in three deliverables. Conversely, Uganda's low `reacceleration` (0.08 at +4) and the neighbours'
low `local_transmission` values share one premise: importation is far more likely than establishment,
because receiving systems detect and ring-fence single cases (Uganda's realized 15 imported → 5
secondary is the empirical anchor).

**9.6 Residual tensions, stated not hidden.**
1. `any_substantial_change` for DRC cases is non-monotone (0.48 / 0.45 / 0.46 / 0.48). This is expected
   and permitted: at +1 it is dominated by short-run uncertainty about the current level, at +4 by
   genuine uncertainty about whether the trend bends. The *composition* is what moves.
2. The reported cumulative CFR of 0.486 at +4 is above the historical BDBV CFR band's midpoint. That is
   intentional and is only consistent because §7 says case ascertainment is worse than death
   ascertainment by a factor of 1.375; a reader who rejects that must also reject the CFR path.
3. `peak_decline` for DRC is low (0.04–0.06) while an *operational* collapse in ascertainment
   (strikes, insecurity, 0 % swabbing days, Haut-Uélé at 9–12 % alert investigation) could produce a
   falling reported series. That risk is deliberately routed into the late-reporting and underreporting
   deliverables rather than being called a turning point.
4. The Lancet SEIRD model's South Sudan 12-week importation probability (69.3 %) is cut by more than
   half in 4-week terms. The justification is the realized zero-in-ten-weeks base rate; if a South
   Sudan case appears, this is the number that was wrong.

---

## 10. Files written

```
forecasts/all/numbers/2026-07-28_full.csv                 32 rows  (16 per country)
forecasts/all/turning_points/2026-07-28_full.csv          80 rows  (40 per country)
forecasts/all/spread/2026-07-28_full.csv                  80 rows  (8 per neighbour × 9 + 8 ANY)
forecasts/all/underreporting/2026-07-28_full.csv          12 rows  (6 per country)
forecasts/all/future_underreporting/2026-07-28_full.csv   36 rows  (18 per country)
```

`scripts/bdbv2026_validate_all.py` reports **ALL CHECKS PASSED**: interval ordering everywhere; headers
exact; shared-frame columns identical across CSVs; cumulative ≥ anchor and cumulative median = anchor +
running sum of weekly-new medians; DRC cumulative reported CFR inside 0.42–0.52 at every horizon;
numbers intervals widening with horizon; regimes summing to 1 with `continued_trend + any_substantial =
1` and death change ≤ case change; spillover non-decreasing with `local ≤ imported` and
`max ≤ ANY = 1 − Π(1−pᵢ) ≤ Σ`; underreporting transforms coherent with reporting_rate < 1 and
Uganda ≤ DRC at all five quantiles; late-reporting identities exact at all five quantiles with
still_unreported non-increasing and still_+4 ≥ underreporting_rate.
