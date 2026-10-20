# 2026 Bundibugyo virus disease, DR Congo — combined five-deliverable forecast
### forecast_date 2026-10-20 · information cutoff 2026-10-20T00:00Z · anchor 2026-10-18

One pass, one shared frame, five CSVs. Every number in the CSVs is produced by code under
`reasoning/code/2026-10-20_all-forecast-full_*`; nothing is typed in by hand.

| deliverable | path | rows |
|---|---|---|
| 3.1 Numbers | `forecasts/all/numbers/2026-10-20_full.csv` | 16 |
| 3.2 Turning points | `forecasts/all/turning_points/2026-10-20_full.csv` | 40 |
| 3.3 Spillover | `forecasts/all/spread/2026-10-20_full.csv` | 80 |
| 3.4 Underreporting | `forecasts/all/underreporting/2026-10-20_full.csv` | 6 |
| 3.5 Late reporting | `forecasts/all/future_underreporting/2026-10-20_full.csv` | 18 |

**Code (all under `reasoning/code/`, prefix `2026-10-20_all-forecast-full_`)**

| script | what it does | output |
|---|---|---|
| `_explore.py` | first read of the series; gap and null audit | stdout |
| `_score_prior.py` | scores the four previous rounds against the realised series | stdout |
| `_fit.py` | shared frame, day-of-week factors, NB log-linear trend windows, weights | `_fit.json` |
| `_model.py` | joint Monte-Carlo predictive model → Numbers **and** Turning points | `_draws.json` |
| `_underreporting.py` | 3.4 nowcast and 3.5 backfill from one delay/ascertainment model | `_underreporting.json` |
| `_spread.py` | 3.3 neighbour hazard model | `_spread.json` |
| `_write_csv.py` | writes the five CSVs from those JSONs | the 5 CSVs |
| `_validate.py` | 348 structural/coherence checks | stdout |

---

## 1. Sources

### 1.1 Current-outbreak counts — in-repo only

* **`data/processed/DRC_numerical_data_daily.csv`** — the reference national series.
  148 dated observations 2026-05-14 → **2026-10-18**; columns
  `national_cumulative_confirmed_cases`, `national_cumulative_confirmed_deaths`,
  `national_cumulative_recovered_cases`, `national_suspected_cases_in_isolation`.
  No row carries a value dated after the cutoff. Rows exist but are null for
  2026-10-07 and 2026-10-08 (no INSP numeric grid published those days); eight calendar
  days before 2026-08-06 have no row at all. Both are handled as **exposure intervals**,
  never interpolated into fake daily values.
* **`data/processed/DRC_numerical_data_daily_metadata.json`** — provenance: INSP/INRB
  SitRep series (`insp_sitrep__*__daily.csv` from `INRB-UMIE/BDBV2026-Data`), with the
  2026-10-18 row supplied by the `insp_fallback` block parsed from SitRep N°157
  (`https://insp.cd/sitrep-n157-mve-bdbv-18-10-2026/`): 9 552 / 4 602 / 2 550 / 937.
* **`data/processed/uganda/numerical_data_uganda_cases.csv`**, `…_numerical_values.csv`,
  `…_metadata.json` — Uganda's cases in this outbreak: **20 cumulative confirmed
  (15 imported, 5 local), 2 deaths**, series 2026-05-15 → 2026-07-28, dashboard "as of"
  2026-07-28, no new case after **2026-06-21**. Used only in 3.3.
* **`data/spread-summaries/spread_summary.json`** — 87 geography records. Active health
  zones at the anchor and the three facts that moved this round:
  **Nord Ubangi / Wapinda** first case **2026-10-16** (the 8th province, on the CAR border),
  **Bas-Uele / Dakwa** first case **2026-10-08** and **Ganga** 2026-10-09,
  **Kenya** (not a neighbour) first case 2026-10-03 after a road transit of Kampala on
  2 October and a flight from Entebbe on 3 October.
* **`data/context-summaries/context_summary.json`** (302 records, to 2026-10-18) — daily
  INSP operational detail. The laboratory series used below, the Bas-Uele point-of-entry
  collapse, the Tshopo Sunday river-port blind spot, the Mudzi Bala drivers' protest
  (18 Oct), the Kabondo machete attack on a surveillance focal point (6 Oct).
* **`data/npi-summaries/npi_summary.json`** (193 records, to 2026-10-17) and
  **`data/pharma-summaries/pharma_summary.json`** (129 records, to 2026-10-16) — the
  Ervebo/BRAVO/Tumaini status used for the intervention assessment in §4.6.
* **`data/raw/bdbv2026_mobility_data/data/cross-border-movements/processed/cross_border__poe_passengers__static.csv`**
  (+ `poe_coordinates.csv`, `README_bdbv2026_mobility_data.md`) — the only measured
  cross-border volumes in the repo: 7 DRC→Uganda points of entry,
  Kamango/Busunga 1 308/day, Mutwanga/Mpondwe 1 047/day, Mahagi/Goli 593, Aru/Vurra 566,
  Ariwara/Odramacaku 448, Boga/Ntoroko 264, Binza/Busanza 131 — **4 357 passengers/day**,
  every one opposite an actively transmitting health zone. Retrieved 2026-05-18.
* **`reasoning/2026-10-13_all-forecast-full.md`** and the five
  `forecasts/all/*/2026-10-13_full.csv` — the previous round (prior, not a template);
  its §3.2 SitRep-derived provincial decomposition is reused in 3.3 and flagged as
  approximate.

### 1.2 Method, parameter and context inputs from the web (cited; no count taken from them)

All of these reach this round through `data/web_research/*.json`, whose
`screened_sources.json` / `flexible_screened_sources.json` carry the URLs and dates.
They supply methods, parameters and qualitative context only.

| used for | finding | source, date |
|---|---|---|
| CFR benchmark (3.4) | historical BDBV case-fatality **25–51%** | Boatemaa *et al.*, BMC Infect Dis scoping review, 9 Jul 2026 |
| CFR benchmark (3.4) | **25–50%** in the 2007 and 2012 BDBV outbreaks; R0 2.51 (IQI 2.27–2.82) | US CDC MMWR, 11 Jun 2026, `https://www.cdc.gov/mmwr/volumes/75/wr/mm7522e1.htm` |
| ascertainment (3.4) | officials: confirmed cases are **"only about a third of all cases"** | AP via PBS News, 13 Oct 2026, `https://www.pbs.org/newshour/health/congos-confirmed-ebola-cases-surpass-9000-as-containment-efforts-falter` |
| ascertainment (3.4) | Africa CDC: **30–40% of cases detected**, true size ~3× | AP via The Canadian Press, 21 Aug 2026; AP via ABC News, 2 Sep 2026 |
| ascertainment (3.4) | WHO: true scale **2–4×** official figures | Al Jazeera 25 Jul 2026; STAT/AP 22 Jul 2026 |
| community deaths (3.4/3.5) | **~3/4 of reported deaths in communities** at 1 Sep; displacement-setting CFR >80% | IOM revised Multi-Country EVD Plan, published 18 Sep 2026 (ReliefWeb) |
| community deaths (3.4) | Africa CDC: **≥60% of deaths outside treatment centres**; **only 23% of expected contacts traced**; **>70% of new cases outside known contacts** | AP via NY1, 7 Oct 2026 |
| contact tracing (3.5) | **80% of listed contacts followed** on data as of 17 Oct | Radio Okapi, 19 Oct 2026 |
| current dynamics (3.1/3.2) | WHO 15 Oct: **declines in some zones, flare-ups elsewhere, no durable national fall**; Ituri >70% of cumulative cases; transmission active in North Kivu and Haut-Uele | Radio Okapi 16 Oct 2026 relaying WHO, `https://www.radiookapi.net/2026/10/16/actualite/sante/ebola-plus-de-9-000-cas-et-4-410-deces-en-rdc-un-deuxieme-cas-confirme-au` |
| provincial mix (3.3) | MSF 5 Oct: **North Kivu ~40% of newly confirmed cases** (24% end-Aug); 34% of confirmed patients treated in non-specialised facilities | Al Jazeera, 11 Oct 2026 |
| NPI in the window (3.1) | from **Mon 19 Oct**, one-week ban on travellers from Ituri entering North Kivu, passenger limits, concerts/competitions/nightclubs suspended, funerals capped at 20, **public administrations on minimum service for one month**; enforcement reported inconsistent | Actualite.cd and Radio Moto, 19 Oct 2026; AP via NBC News, 18 Oct 2026 |
| NPI in the window (3.1) | one-day "Stop Ebola" shutdown, **19 Oct**, widely observed in Beni/Butembo/Oicha/Lubero | Radio Okapi and ACP, 19 Oct 2026 |
| response risk (3.1) | health-worker strike **notice of 15 Oct**, 14 days, Beni–Butembo–Lubero, over PPE and risk allowances; no reply from the governor by 18 Oct | Radio Okapi, 18 Oct 2026 |
| response risk (3.1) | **72 of 97 implementing structures barred** from field operations pending financial accreditation (15–16 Oct); >US$700 m unaccounted | Radio Okapi / Africanews / Reuters, 15–16 Oct 2026 |
| pharmaceutical assessment (3.1) | SAGE 19 Aug 2026: evidence insufficient for programmatic Ervebo use against BDBV; 70 000 doses (50 000 frontline, 20 000 BRAVO); BRAVO ~857–900 vaccinated of 20 000 by 10 Oct; Beni campaign launched 16 Oct with **322 of 7 105 (4.5%)** by 18 Oct; Tumaini ring trial "not yet recruiting" at its 20 Oct estimated start | WHO/Radio Okapi/ACP, 19 Aug – 19 Oct 2026; ClinicalTrials.gov NCT07842107 |
| independent transmission estimate (3.2) | phylodynamic **R = 0.72 (0.59–0.86)** for 15 Jun – 29 Aug, from 680 genomes **88% of them from seven Ituri health zones**; authors note North Kivu rose until mid-September on only 10 genomes | Virological.org (INRB and partners), posted 8 Oct 2026 |
| independent transmission estimate (3.2) | doubling time ~13 d early, "plateau in Ituri in June then slow decline from early August" | Virological.org (INRB and partners), 12 Oct 2026, `https://virological.org/t/temporal-and-phylodynamic-analyses-of-the-2026-bundibugyo-virus-disease-outbreak-in-the-democratic-republic-of-the-congo/1048` |
| interval width (3.1) | rolling-origin evaluation of this outbreak: published **80% intervals covered only 41–67%**; 21 days is the longest routine horizon supportable | medRxiv, 30 Jul 2026 |
| spillover reference (3.3) | WHO stochastic SEIRD, 12-week importation probabilities Uganda 94.2%, South Sudan 69.3%, Rwanda 8.6%, Burundi 2.0% | Chamla *et al.*, Lancet Infect Dis, 25 Jun 2026, `https://doi.org/10.1016/S1473-3099(26)00320-8` |
| spillover reference (3.3) | neighbours = 85% of continental importation risk; high-risk set South Sudan, Rwanda, Kenya, Tanzania, Zambia, Ethiopia, Burundi, Angola, South Africa, CAR, Nigeria; readiness gaps largest in **South Sudan, Burundi, CAR** | medRxiv, 27 Jul 2026 |
| spillover reference (3.3) | WHO: **CAR at particularly high risk of importation, with Uganda and South Sudan** | WHO via `context_summary.json`, 16 Aug 2026 |
| spillover reference (3.3) | CAR readiness operation: 17 suspected cases investigated, **all laboratory-negative**; targets Mbomou/Haut-Mbomou/Basse-Kotto facing Bas-Uele | IFRC DREF MDRCF034 update, 14–15 Sep 2026 (ReliefWeb) |
| spillover (3.3) | Kenya: 7 cases incl. 1 death by 17 Oct, 4 detected among already-quarantined contacts, no community transmission; 127 of 130 contacts traced | Kenya MoH via X, 17 Oct 2026; Capital FM 16 Oct 2026 |

Nothing in this file uses, or needed, operational biological or clinical material.
Laboratory information is used only as an aggregate *volume and positivity* signal.

---

## 2. Shared frame (identical in all five CSVs)

| field | value | derivation |
|---|---|---|
| `forecast_date` | **2026-10-20** | pipeline runtime contract |
| information cutoff | **2026-10-20T00:00Z** | pipeline runtime contract |
| `country` / `source_countries` | **DRC** | — |
| `anchor_date` | **2026-10-18** | latest date ≤ cutoff on which the DRC series reports either cumulative confirmed metric |
| anchor cases | **9 552** | `national_cumulative_confirmed_cases`, 2026-10-18 |
| anchor deaths | **4 602** | `national_cumulative_confirmed_deaths`, 2026-10-18 |
| horizons +1…+4 | **2026-10-25, 2026-11-01, 2026-11-08, 2026-11-15** | first four Sundays strictly after 2026-10-20 |
| `days_from_anchor` | **7, 14, 21, 28** | 2026-10-18 is itself a Sunday, so every horizon is an exact 7-day window — the `+1` "bridging" interval is a clean week this round |
| `current_week_ending` | **2026-10-18** | latest Sunday on or before 2026-10-20 (= `anchor_date`) |
| neighbour set | Angola, Burundi, Central African Republic, Republic of the Congo, Rwanda, South Sudan, Tanzania, Uganda, Zambia | DRC's nine land-border neighbours. Kenya, France and Germany recorded cases in this outbreak but share no border with DRC and are **not** in the CSV |

Intervals everywhere: median plus the central 10…90% intervals
(`loX`/`hiX` = the (50−X/2)th / (50+X/2)th percentiles), written ascending.

---

## 3. Current state — the read that drives everything

### 3.1 Five flat weeks

7-day windows ending on the anchor weekday (Sunday), from `_fit.py`:

| week ending | 08-09 | 08-16 | 08-23 | 08-30 | 09-06 | 09-13 | 09-20 | 09-27 | 10-04 | 10-11 | **10-18** |
|---|---|---|---|---|---|---|---|---|---|---|---|
| new confirmed cases | 579 | 640 | 563 | 516 | 586 | 572 | 475 | 383 | 487 | 463 | **486** |
| new confirmed deaths | 304 | 367 | 302 | 270 | 276 | 284 | 222 | 192 | 224 | 233 | **221** |
| death : case | .525 | .573 | .536 | .523 | .471 | .497 | .467 | .501 | .460 | .503 | **.455** |

(The week ending 2026-07-26 reads 839/470 because of the documented one-day reconciliation
of 2026-07-22, +369 cases and +236 deaths; that interval is excluded from every trend window.)

Three readings, all of which the forecast has to respect:

* **Eight weeks: down.** Log-linear slope on the eight weekly points to 10-18 is
  **−2.73%/week** for cases, **−3.70%/week** for deaths.
* **Five weeks: flat.** 475, 383, 487, 463, 486 → **+2.35%/week**; deaths
  222, 192, 224, 233, 221 → **+1.85%/week**. The 09-27 value (383) is a genuine
  low week (daily 40, 47, 70, 56, 43, 78, 49), not a reporting gap.
* **Three weeks: flat.** 487, 463, 486 (mean 479) and 224, 233, 221 (mean 226).
  Day-of-week-neutral per-day rates at the anchor: 7-day **69.43 / 31.57**,
  14-day **67.79 / 32.43**, 28-day **64.96 / 31.07**.

WHO says both at once: in the update of **15 October** it reports some zones declining and
new flare-ups elsewhere, and **no durable fall in transmission at national level**
(Radio Okapi, 16 Oct 2026).

Daily new confirmed 10-12 … 10-18: cases **78, 68, 65, 71, 67, 40, 97**;
deaths **29, 31, 37, 32, 26, 25, 41**.

### 3.2 Where it is coming from, and what changed this round

* **Ituri** is still ~47% of weekly notifications and >70% of the cumulative caseload
  (WHO, 15 Oct), and is the province the phylodynamics describe as declining
  (R = 0.72, 95% HPD 0.59–0.86 for 15 Jun – 29 Aug, 88% Ituri genomes — Virological.org,
  8 Oct 2026). Tchomia reported **21 consecutive days with no new confirmed case** to
  15 October (Radio Okapi, 15 Oct 2026).
* **North Kivu** is the growth pole: ~40% of newly confirmed cases against 24% at end-August
  (MSF via Al Jazeera, 11 Oct 2026), the highest provincial CFR, 17 of 34 health zones
  affected, treatment capacity "stretched to its limit for weeks", beds for suspected cases
  nearly full and ambulance transport limited (WHO, 15 Oct).
* **Geographic expansion continued inside the cutoff**: Bas-Uele's **Dakwa** (8 Oct) and
  **Ganga** (9 Oct), Tshopo's **Bafwasende** (15 Oct), and on **16 October the 8th province,
  Nord Ubangi (Wapinda)** — on the Central African Republic border
  (`spread_summary.json`). That is the single most important new fact for 3.3.
* **Net effect is a plateau**, which is exactly what the two province-level trends sum to:
  a declining epicentre plus a growing second pole plus new provinces.

### 3.3 The laboratory signal says the plateau is not a testing artefact

National samples analysed and positivity, INSP daily (`context_summary.json`,
surveillance_data_quality record):

| day | 10-13 | 10-14 | 10-15 | 10-16 | 10-17 | 10-18 |
|---|---|---|---|---|---|---|
| samples analysed | 394 | 506 | 462 | 455 | 411 | 500 |
| positivity | 17.3% | 12.8% | 15.4% | 14.3% | 9.7% | 19.4% |
| positives | 68 | 65 | 71 | 65 | 40 | 97 |

Mean **454.7 samples/day at 14.8% positivity**, against **403.4/day at 15.4%** in the week to
10 October (previous round, same source): volume **+12.7%**, positivity **−0.6 points**.
The daily positives track the daily new confirmed cases almost exactly (68/68, 65/65, 71/71,
65/67, 40/40, 97/97), confirming that the reported confirmed-case series *is* the day's
laboratory positives. Testing is **not** contracting, so the flat case count is not a
testing artefact — which is why §4.5 sets the ascertainment drift mean to zero.

### 3.4 What is pulling each way inside the window

**Down**: Ituri declining and >70% of the caseload; Tchomia silent 21 days; the
phylodynamic R below 1 for the Ituri-dominated genome set; 80% of listed contacts followed
on 17 Oct data (Radio Okapi, 19 Oct); laboratory throughput up 12.7%; treatment centres
handed over at Isiro (8 Oct), ITAV and Matanda (21 Sep); the North Kivu movement package
and funeral cap in force from 19 Oct.

**Up**: North Kivu growing and now ~40% of notifications, with beds nearly full;
an 8th province opened two days before the anchor; Bas-Uele with 19–20 of 41 notification
sites functional, **0 of 11 points of entry reinforced**, the national border-hygiene
programme non-operational, the provincial health division out of diesel and the PK12 Isiro
providers on strike from 18 Oct; only ~23% of *expected* contacts ever traced and >70% of
new cases arising outside known contacts (Africa CDC, 6 Oct); ≥60% of deaths outside
treatment centres; **72 of 97 implementing structures barred from field operations**
(15–16 Oct); a **health-worker strike notice** served 15 Oct with 14 days' notice, i.e.
action possible from ~29 Oct inside the window; denial narratives documented in Lubero and
Mahagi/Panduru as late as 19 Oct; violence against responders (Kabondo, 6 Oct).

---

## 4. Deliverable 3.1 — Numbers

### 4.1 Trend: Bayesian model average over seven windows, each shrunk toward flat

`_fit.py` fits, for window lengths 14/21/28/35/42/56/70 days back from the anchor, a
negative-binomial log-linear model to the **interval** increments
`E[y_i] = exp(a + b·t_i)·E_i`, where `E_i` is the sum of day-of-week factors over the
interval (so the 2026-10-07/08 gap merges with its 10-09 catch-up day instead of being
interpolated) and `t_i` is the interval midpoint relative to the anchor. Day-of-week
factors are estimated on 1-day increments from 2026-08-06 and shrunk 0.70 toward 1:

| | Mon | Tue | Wed | Thu | Fri | Sat | Sun |
|---|---|---|---|---|---|---|---|
| cases | 0.957 | 0.970 | 1.063 | 0.978 | 1.044 | 1.022 | 0.967 |
| deaths | 1.008 | 0.988 | 0.993 | 0.944 | 1.001 | 1.007 | 1.059 |

NB dispersion from Pearson residuals on the 56-day window: `k` = **37.38** (cases),
**31.10** (deaths).

Each window's raw slope is then shrunk toward 0 under a `N(0, τ²)` prior with
**τ = 6%/week** (`GROWTH_PRIOR_SD_WK`). The shrinkage factor is `τ²/(τ²+se²)`, which is
the only thing standing between the forecast and the 28-day window's +7.88%/week — a
slope created by the trough week of 09-27 sitting at the window's left edge:

| window (days) | raw %/wk | se %/wk | shrink | posterior %/wk | BMA weight |
|---|---|---|---|---|---|
| 14 | +5.17 | 10.04 | 0.263 | **+1.36** | 0.148 |
| 21 | +2.34 | 5.13 | 0.578 | **+1.35** | 0.184 |
| 28 | +7.88 | 3.38 | 0.759 | **+5.98** | 0.129 |
| 35 | +2.82 | 2.43 | 0.859 | **+2.42** | 0.173 |
| 42 | −1.60 | 1.84 | 0.914 | **−1.46** | 0.135 |
| 56 | −2.45 | 1.19 | 0.962 | **−2.36** | 0.125 |
| 70 | −3.23 | 0.85 | 0.980 | **−3.17** | 0.106 |

Weights are `0.50 × equal + 0.50 × softmax(local NB log-likelihood on the last 21 days)`;
the seven local log-likelihoods span only 1.2 nats for cases (−78.78 to −79.97) and
1.05 for deaths, so the weights stay close to equal (0.106–0.184). The weighted posterior growth is

> **cases g = +0.816%/week**, **deaths g = −0.570%/week**.

The same seven windows for deaths give posterior slopes +0.40, +0.43, +3.37, +1.39, −2.81, −3.62,
−5.33 %/week (weights 0.159, 0.163, 0.144, 0.161, 0.137, 0.131, 0.104).

The death growth enters as `g_D = g_C + Δ` with
`Δ_mean = 0.50 × (g_D,bma − g_C,bma) = −0.69%/week` (`DC_GROWTH_SHRINK`) and
`sd 2.2%/week`, i.e. the case and death paths are tied together rather than allowed to
diverge — justified by the death:case ratio having stayed inside 0.455–0.503 for eight
weeks and by cases and deaths being co-reported on the same SitRep day.

### 4.2 Level

`L0` blends three anchor-level estimators (day-of-week-neutral, per day),
weights 0.40 / 0.35 / 0.25:

| | BMA intercept | 7-day rate | 14-day rate | **L0** | **L0 × 7** |
|---|---|---|---|---|---|
| cases | 69.48 | 69.43 | 67.79 | **69.04** | **483.3/week** |
| deaths | 31.29 | 31.57 | 32.43 | **31.67** | **221.7/week** |

483/week sits on the mean of the last three weeks (479); 222/week just under theirs (226).
Multiplicative level uncertainty `LEVEL_LOG_SD = 0.055`, correlated 0.65 between metrics.

### 4.3 Simulation

400 000 paths of 28 daily reported counts (2026-10-19 → 2026-11-15), `_model.py`:

```
log λ_C(d) = log L0_C + ε_C + (g_C + drift)·d + RW(d) + step(d) + npi(d)
             + log dow_C(d) + log u(d) + log m_week(d)
log λ_D(d) = log L0_D + ε_D + (g_D + drift)·d + RW(d) + step(d) + npi(d)
             + log dow_D(d) + log u(d) + log m_week(d)
y ~ NegBin(λ, k)
```

* `RW` — growth random walk, 0.65%/day log sd, so drift alone adds ≈0.09 log sd by +4.
* `step` — with probability **0.33**, a one-off regime change (sd 7.5%/week) at a random
  day; this is the "North Kivu takes off" / "the epicentre collapses" tail.
* `u(d)` — a **shared** daily reporting-activity multiplier (log sd 0.055) applied to both
  metrics; it is what reproduces the observed same-day co-movement of cases and deaths.
* `m_week` — the reporting-layer events of §4.4.
* `drift` — ascertainment drift, mean **0**, sd 0.20%/day (§4.5).

The resulting one-week-ahead predictive log sd is ≈0.099, which matches the realised
five-week log sd of weekly counts (**U = 0.1009** for cases, 0.0738 for deaths). The
90% interval at `+1` is therefore ±16% — tight, but it is the width the data actually
shows, and the four horizons widen from ±16% to −30%/+53%.

### 4.4 Reporting-layer events priced into the window

| event | evidence | parameterisation | mean effect |
|---|---|---|---|
| North Kivu package + "Stop Ebola" day, from 19 Oct | Actualite.cd / Radio Moto / Radio Okapi, 19 Oct 2026; North Kivu ≈40% of notifications | P = 0.55 of a dip, mean 3.0% of week +1, 60% recovered in +2 | week +1 × **0.987** |
| same package, transmission | one-week entry ban, funeral cap 20, gatherings suspended; adherence reported inconsistent; reported-case effect lags ~2 generations | P = 0.45 of −1.5%/week growth **from week +3** | small |
| health-worker strike | 14-day notice served 15 Oct, Beni–Butembo–Lubero | P = 0.35, 8–12% notification loss for 1–2 weeks in +2…+4, 50% caught up after | weeks +3/+4 × 0.990/0.996 |
| backlog / reconciliation release | +369 cases and +236 deaths in one day on 2026-07-22; Africa CDC backlog statement 30 Jul 2026 | P = 0.15 of +12% in a random week | ≈ +1.8% spread over the four weeks |

Net mean weekly multipliers: **0.987, 1.003, 0.990, 0.996**. These are deliberately small;
they widen the distribution far more than they move the median.

### 4.5 Ascertainment inside the window

The Numbers forecast *reported* confirmed counts, so ascertainment enters **only as drift**.
The central assumption is **stable ascertainment**: laboratory volume is up 12.7% week on
week at essentially unchanged positivity (§3.3), contact follow-up of listed contacts is
steady at ~80%, and no change in case definition or testing policy is reported inside the
cutoff. Drift mean 0, sd 0.20%/day (≈±1.4%/week), which carries both the upside
(more laboratories, Bafwasende and Buta/Isiro running) and the downside (72 of 97
implementing structures barred, strike notice, Bas-Uele network failure).

### 4.6 Intervention effects: assessed, and the pharmaceutical one set to zero

* **Ervebo (compassionate + BRAVO)**: frontline campaign launched at Beni on 16 October;
  at the anchor **322 of a 7 105 sub-target vaccinated in Beni (4.5%)**, and ~857–900 of a
  20 000 target in Ituri's BRAVO study after three weeks. WHO SAGE concluded on 19 August
  that evidence is insufficient for programmatic use against Bundibugyo virus. Bas-Uele's
  stock stood at **zero doses** from 8 October onward with provincial coverage stalled at
  11.4%. Frontline workers are a small share of cases, coverage is a few per cent of a
  frontline-only target, and no efficacy against BDBV is established. → `PHARMA_GROWTH_EFFECT = 0`.
* **Tumaini Phase 2/3 ring-vaccination platform trial** (NCT07842107, Bunia): still
  "not yet recruiting" at its 20 October estimated start. → no effect in this window.
* **Non-pharmaceutical**: the North Kivu package *is* priced in, at P = 0.45 and
  −1.5%/week from week +3 only — see §4.4. School IPC/WASH kits (300+ schools from 8 Oct),
  safe-burial team activation in Bas-Uele (5 Oct) and treatment-centre handovers are
  capacity measures whose effect is inside the fitted trend, not added on top.

### 4.7 Result (medians; all nineteen quantiles are in the CSV)

| metric | type | +1 (10-25) | +2 (11-01) | +3 (11-08) | +4 (11-15) |
|---|---|---|---|---|---|
| cases | new | **478** [400, 570] | **490** [389, 618] | **482** [361, 665] | **483** [336, 739] |
| cases | cumulative | **10 030** [9 952, 10 122] | **10 521** [10 373, 10 704] | **11 005** [10 762, 11 337] | **11 488** [11 129, 12 044] |
| deaths | new | **218** [178, 266] | **222** [172, 286] | **218** [157, 306] | **217** [144, 339] |
| deaths | cumulative | **4 820** [4 780, 4 868] | **5 043** [4 969, 5 135] | **5 262** [5 142, 5 423] | **5 479** [5 301, 5 745] |

(brackets are the 90% intervals)

**Why the widths behave as they do.** At `+1` only one week of observation noise and the
level error are in play, so the 90% interval is −16.3%/+19.2% for cases (400 and 570 against a median of 478). From `+2`
onward the growth uncertainty compounds (`sd ≈ 0.04–0.07 per week in log`, plus the random
walk and the 0.33-probability regime step), so the half-width grows roughly as `√k` plus a
linear growth term: the `new` 90% width is **170 → 229 → 304 → 403** for cases and
**88 → 114 → 149 → 195** for deaths. Cumulative intervals widen more slowly in relative
terms because the anchor (9 552 / 4 602) is a known constant that dominates the total.

**Arithmetic check at `+1`**: `9 552 + 400 = 9 952` (lo90), `9 552 + 478 = 10 030` (median),
`9 552 + 570 = 10 122` (hi90) — identity holds at all nineteen quantiles, by construction
(the cumulative is formed path-wise). At `+2…+4` the quantiles do **not** add, because
cumulative = anchor + Σ new on each path and the sum of quantiles is not the quantile of
the sum: e.g. the `+4` cumulative median 11 488 ≈ 9 552 + 478 + 490 + 482 + 483 = 11 485
only because the path medians happen to be near-flat, while the `+4` cumulative hi90
(12 044) is far below 9 552 + 570 + 618 + 665 + 739 = 12 144.

### 4.8 Sanity check against an independent estimate

The epiforecasts `BVDOutbreakSize` renewal-process nowcast and the phylodynamic
R = 0.72 (Ituri-weighted) both point below 1 for the epicentre. This forecast is consistent
with that **and** with a flat national total, because Ituri's decline is being offset by
North Kivu's growth and by three provinces added since mid-September. A national R proxy
implied by the median path is `exp(0.001166 /day × 12 d)` = **Rt ≈ 1.01** on a ~12-day
generation interval — i.e. right at threshold, which is exactly what "no durable fall in
transmission at national level" means.

---

## 5. Deliverable 3.2 — Turning points

### 5.1 Current dynamics, per metric, on **new** (never cumulative) counts

* **New confirmed cases.** Weekly 475 → 383 → 487 → 463 → **486**. Four-week log slope
  +6.6%/wk, five-week +2.4%/wk, eight-week −2.7%/wk; after shrinkage the BMA current regime
  is **m_C = +0.816%/week** (doubling time, if sustained, ~85 weeks — i.e. a plateau with a
  faint upward tilt). Realised five-week log sd **U_C = 0.1009**. Rt proxy ≈ 1.02.
* **New confirmed deaths.** Weekly 222 → 192 → 224 → 233 → **221**. Four-week +4.6%/wk,
  five-week +1.8%/wk, eight-week −3.7%/wk; BMA current regime **m_D = −0.570%/week**.
  Realised five-week log sd **U_D = 0.0738**. Deaths are the flatter and less noisy of the
  two, and their regime is marginally *negative* where the case regime is marginally
  positive — which is why their `peak_decline` probabilities run higher throughout.

### 5.2 How the probabilities come out of the Numbers distribution

Every one of the 400 000 paths that produced §4.7 is classified; the median is never
classified on its own. For a path, let `W_k` be its **new** count in the week ending
horizon `+k`, `W_now = L0 × 7` the day-of-week-neutral current weekly level
(483.3 cases, 221.7 deaths), and `r_k = log(W_k / W_now)` the net change at the end of `+k`
versus now (endpoint, not the extreme touched — a path that goes up then back down scores
its endpoint). With `μ_k = m × k` the extrapolated current regime:

| regime | rule |
|---|---|
| `continued_trend` | `|r_k − μ_k| ≤ b_k` |
| `reacceleration` | `r_k > μ_k + b_k` **and** `r_k > θ_k` |
| `peak_decline` | `r_k < μ_k − b_k` **and** `r_k < −θ_k` |
| `plateau` | everything else: off the trend line but net change still near zero |

`b_k = max(0.105 + 0.022(k−1), 0.90·U)` → **0.105, 0.127, 0.149, 0.171**;
`θ_k = max(0.115 + 0.027(k−1), 0.90·U)` → **0.115, 0.142, 0.169, 0.196**.
The `0.90·U` floor exists so that an ordinary sawtooth week — the series has moved
±10% week-on-week five times in the last ten weeks — is not automatically scored as a
change in dynamics. The classification runs on the **reported** weekly counts, so the
reporting-layer events of §4.4 (the 19 October shutdown, a possible strike, a possible
backlog release) can and do flip paths between regimes: that is intended.

**`plateau` is small by construction this round, and that is the honest answer.** The
current regime *is already a plateau* (`m_C = +0.8%/wk`, `m_D = −0.6%/wk`), so `μ_k ≈ 0`
and the "continued trend" band and the "net change near zero" band almost coincide.
`plateau` therefore collects only the thin shell between them (paths that are outside the
trend band but have not moved far enough to count as a net rise or fall). The mass that in
a declining regime would sit in `plateau` sits in `continued_trend` here. Compare the
previous round, which was extrapolating −2.9%/week and gave `plateau` 0.01–0.09 for the
same structural reason.

### 5.3 Result

| metric | horizon | continued | any change | plateau | peak_decline | reacceleration | median `W_k/W_now` |
|---|---|---|---|---|---|---|---|
| cases | +1 | **0.66** | 0.34 | 0.05 | 0.17 | 0.12 | 0.989 |
| cases | +2 | **0.64** | 0.36 | 0.05 | 0.13 | 0.18 | 1.014 |
| cases | +3 | **0.58** | 0.42 | 0.07 | 0.17 | 0.18 | 0.997 |
| cases | +4 | **0.53** | 0.47 | 0.08 | 0.19 | 0.20 | 0.999 |
| deaths | +1 | **0.61** | 0.39 | 0.04 | 0.21 | 0.14 | 0.983 |
| deaths | +2 | **0.58** | 0.42 | 0.06 | 0.18 | 0.18 | 1.001 |
| deaths | +3 | **0.55** | 0.45 | 0.05 | 0.22 | 0.18 | 0.983 |
| deaths | +4 | **0.51** | 0.49 | 0.05 | 0.24 | 0.20 | 0.979 |

The series is not monotone across horizons and need not be: `peak_decline` for cases dips
at `+2` (0.13) because the 19 October reporting dip lands in week `+1`, is partly caught up
in `+2`, and the possible strike has not yet had time to bite; it recovers at `+3`/`+4` as
the strike window opens and the North Kivu transmission effect switches on. `continued_trend`
falls monotonically with horizon (0.66 → 0.53 for cases) because the random walk and the
0.33-probability regime step accumulate.

Deaths carry more `peak_decline` than cases at every horizon (0.21–0.24 vs 0.13–0.19)
for two reasons that both live in their own series: their current regime is already
marginally negative (`m_D = −0.57%/wk` vs `+0.82%/wk`), and their realised noise is smaller
(`U_D = 0.074` vs `0.101`), so the fixed bands catch a smaller share of the downside.

---

## 6. Deliverable 3.3 — Spillover

### 6.1 The base rate is the dominant fact

**No land-border neighbour has reported a confirmed BDBV case since Uganda's last case on
2026-06-21** — 17.0 weeks to the anchor — while DRC ran 380–650 confirmed cases a week
throughout. Uganda's own series (`data/processed/uganda/…`) ends at 20 cumulative cases
(15 imported, 5 local), 2 deaths. Over the same period the outbreak *did* export: France
(24 Jun), a medevac to Germany, and **Kenya on 3 October** — all non-neighbours reached by
air, and the Kenya case **transited Kampala by road on 2 October and flew out of Entebbe on
3 October without Uganda confirming a case**.

That transit is counted as **half an event** (a live importation into Uganda that Uganda did
not confirm). With a prior `Gamma(1.2, 9 weeks)` — which encodes the May–June Uganda
experience (15 imported cases in ~5.5 weeks) and the WHO SEIRD 12-week probabilities
(Uganda 94.2%, South Sudan 69.3%), both of which proved far too high for the realised
17 weeks — the posterior on the total weekly ANY-neighbour hazard is

> `Gamma(1.2 + 0.5, 9 + 17) → mean 0.0654/week`.

An **uplift of ×1.15** prices what changed after that base period: an 8th province on the
CAR border (Nord Ubangi, 16 Oct), Bas-Uele re-igniting (Dakwa 8 Oct, Ganga 9 Oct),
North Kivu becoming the growth pole on the Uganda border, and the first onward international
exportation. Offsetting it: 95–97% point-of-entry reporting completeness in Ituri and
North Kivu, Rwandan and Ugandan border measures, and the North Kivu movement package from
19 October. Hence **κ = 0.0752/week**, i.e. ~26% over four weeks before dependence.

### 6.2 Allocation

`λ_i = κ · (pressure_i^0.65 · movement_i^0.75 · detection_i · exit_leak_i) / Σ_j(·)`

* **pressure** = 486 (the anchor week's confirmed cases) × Σ over provinces of
  (province share × border-proximity share × relative under-ascertainment), floored at
  **0.8%** of the national week for neighbours with no adjacent affected province —
  long-range internal movement is demonstrated (the Sud Ubangi case travelled South Kivu →
  Ituri → Tshopo by river; the Kenya case crossed Bas-Uele, Tshopo, North Kivu and Uganda).
  Province shares are drawn from a Dirichlet (concentration 120) centred on
  Ituri .470 / North Kivu .440 / Haut-Uele .050 / Tshopo .022 / Bas-Uele .013 /
  Nord Ubangi .004 / Sud Ubangi .001, from the SitRep-derived decomposition in
  `reasoning/2026-10-13_all-forecast-full.md` §3.2 cross-checked against MSF's
  "nearly 40 per cent" for North Kivu.
  Border-proximity shares (from the active-zone list in `spread_summary.json`):
  Uganda ← Ituri 0.30 (Mahagi, Aru, Ariwara, Tchomia, Boga) + North Kivu 0.55
  (Beni, Mutwanga-Kasindi, Kamango, Oicha, Butembo, Katwa, Mabalako);
  South Sudan ← Ituri 0.10 + Haut-Uele 0.35; Rwanda ← North Kivu 0.08 (Kayna/Kanyabayonga,
  southern Lubero — Goma and Rutshuru are still unaffected);
  CAR ← Bas-Uele 0.60 + Nord Ubangi 0.80 + Haut-Uele 0.08 + Sud Ubangi 0.40 + Tshopo 0.05;
  RoC ← Nord Ubangi 0.15 + Sud Ubangi 0.40 + Tshopo 0.15;
  Burundi / Tanzania / Zambia / Angola ← none (South Kivu silent since 2026-05-29).
  Under-ascertainment multipliers 1.0 (Ituri) → 2.2 (Bas-Uele) / 2.5 (Nord Ubangi) because
  those provinces' reported counts understate local transmission most.
* **movement** (Uganda = 1): Rwanda .45, Burundi .25, South Sudan .22, RoC .16, CAR .14,
  Tanzania .10, Zambia .08, Angola .08. **Only Uganda's is measured** (4 357 passengers/day
  at 7 points of entry, in-repo); the rest are corridor judgments.
* **detection** — probability an importation becomes an officially confirmed case:
  Uganda .85 (proven: 20 cases detected and reported, 7-1-7), Rwanda .80, Burundi/Tanzania/
  Zambia .55, RoC/CAR .50, Angola .45, **South Sudan .35** (largest readiness gap).
* **exit_leak** — probability an infected traveller leaves DRC undetected: Uganda/Rwanda .55,
  South Sudan .75, RoC .85, **CAR .95** (Bas-Uele: 19–20 of 41 notification sites functional,
  0 of 11 points of entry reinforced, border-hygiene programme non-operational,
  PK12 Isiro providers on strike from 18 Oct).

The sub-linear exponents matter: without them, multiplying four factors that all favour
Uganda puts 93% of the hazard on one neighbour, which contradicts WHO's 16 August
assessment that CAR is at "particularly high risk, with Uganda and South Sudan".

Resulting weekly hazards: Uganda **.0586**, Rwanda .0066, South Sudan .0034, CAR .0026,
Burundi .0013, RoC .0011, Tanzania .0007, Zambia .0006, Angola .0005.

### 6.3 Local transmission

An importation in week `j` produces a **confirmed** locally acquired case by week `k` with
probability `p_onward,i × c(k−j)`, `c = [0.03, 0.20, 0.50, 0.72]` for lags 0–3 weeks
(serial interval ~12–14 days plus a 3–8 day confirmation delay). `p_onward`:
South Sudan .40, CAR .38, Uganda .33, RoC .32, Burundi .27, Rwanda .24, Tanzania .22,
Zambia/Angola .20. The Kenya cluster is the live calibration in both directions: a family
member of the index case was infected in-country (so `p_onward` is not small), but all four
later cases were already in quarantine when symptoms appeared and no community transmission
followed (so it does not run away).

### 6.4 ANY_NEIGHBOUR and dependence

A **shared lognormal factor** ζ (log sd 0.45, mean 1) multiplies every neighbour's hazard
before the events are combined. It stands for the drivers common to all borders — the DRC
national incidence level, regional mobility, and the regional screening posture — and makes
the neighbours positively dependent, so `ANY` sits strictly inside
`max_i p_i ≤ ANY ≤ min(1, Σ_i p_i)`:

| event | horizon | max_i | **ANY** | Σ_i |
|---|---|---|---|---|
| imported_case | +1 / +2 / +3 / +4 | .057 / .109 / .158 / .204 | **.072 / .137 / .198 / .253** | .074 / .142 / .207 / .270 |
| local_transmission | +1 / +2 / +3 / +4 | .001 / .004 / .013 / .026 | **.001 / .005 / .017 / .033** | .001 / .004 / .016 / .033 |

Per-neighbour `imported_case` at +4: **Uganda .204**, Rwanda .026, South Sudan .013,
CAR .010, RoC .005, Burundi .005, Tanzania .003, Zambia .002, Angola .002.
No probability is written as 0.000 — a floor of 0.001 avoids asserting impossibility.

**Rwanda above South Sudan and CAR** follows from the event being a *confirmed, reported*
case: Rwanda has far more movement and much stronger detection, even though the nearest
active DRC transmission (Kayna/Kanyabayonga) is ~120 km from its border and Goma and
Rutshuru remain unaffected. South Sudan and CAR have active transmission on their borders
but weak detection on both sides. **CAR rises relative to its own position in §6.2's
pressure term** purely because of the 0.95 exit-leak and the 2.2–2.5 under-ascertainment
multipliers on Bas-Uele and Nord Ubangi.

### 6.5 Drivers I could not assess

* **Cross-border volumes for eight of the nine neighbours.** The repo's only measured
  point-of-entry data is DRC→Uganda. Rwanda, Burundi, South Sudan, CAR, RoC, Tanzania,
  Zambia and Angola carry judgment-based movement indices.
* **Whether the DRC–Rwanda and DRC–Uganda border restrictions are still in force** at the
  anchor, and at what level of compliance. FEWS NET records Rwandan and Ugandan closures
  disrupting trade, but no source inside the cutoff states the current status.
* **Neighbour-side testing volumes.** CAR's 17 investigated suspects (all negative) is the
  only quantified denominator; Uganda's dashboard has not been updated since 28 July, so
  its current alert and testing throughput is unknown.
* **Refugee and displacement flows across the Ubangi.** IOM counts 423 000 IDPs in 54
  managed sites in Ituri and North Kivu, but there is no flow figure for the Nord Ubangi /
  Sud Ubangi → CAR direction that matters most after 16 October.

---

## 7. Deliverable 3.4 — Underreporting (present-state nowcast at 2026-10-18)

One reporting-rate distribution per metric, from **one weighted Monte-Carlo posterior**
(400 000 draws, `_underreporting.py`), then three monotone transforms of it.

### 7.1 Deaths: community-death arithmetic

Let `f_f` be the share of **true** deaths occurring in care, `q_f` the probability such a
death is reported as confirmed, `q_c` the same for a community death. Then
`r_D = f_f·q_f + (1−f_f)·q_c`, and the **modelled share of reported deaths that are
community deaths** is `s = (1−f_f)q_c / r_D`. Draws are re-weighted by how well `s`
reproduces the observed **0.72 ± 0.055** (IOM: "nearly three-quarters of reported deaths
occurring within communities", 1 Sep; Africa CDC: ≥60% outside treatment centres, 6 Oct;
INSP's 31 Aug single-day split 43 community / 14 treatment-centre = 0.754).

Priors: `f_f ~ N(0.160, 0.040)` on [0.07, 0.30] — the true facility share must be *below*
the reported facility share (~0.27) because facility deaths are nearly all confirmed and
community deaths are not; `q_f ~ N(0.930, 0.040)`; `q_c ~ N(0.430, 0.150)` on [0.10, 0.90]
— INSP records 20.8–32.3% of post-mortem sampling attempts defeated by resistance in early
October, North Kivu notifying 41.4% then 60.9% of expected community alerts and carrying
37–51 bodies over day to day, and Bas-Uele with no functioning alert network.

Posterior medians: `f_f` **0.153**, `q_c` **0.422**, giving
`r_D` median **0.500**, 90% **[0.372, 0.640]**.
Arithmetic at the medians: `0.153 × 0.930 + 0.847 × 0.422 = 0.142 + 0.357 = 0.499`. ✔

### 7.2 Cases: CFR triangulation, then the direct statements

The **eventual reported CFR among reported cases** is read off the series with a lag,
`deaths(anchor) / cases(anchor − L)`, `L ~ U{8,…,16}` days
(the crude same-day ratio 4 602/9 552 = **0.482** understates it because deaths are still
pending among recent cases; the resolved-case ratio 4 602/(4 602+2 550) = 0.643 overstates
it because recoveries are reported late):

| L (days) | 8 | 9 | 12 | 13 | 14 | 15 | 16 |
|---|---|---|---|---|---|---|---|
| deaths(10-18)/cases(10-18−L) | .513 | .516 | .527 | .531 | .535 | .539 | .545 |

(10-10 and 10-11 are absent because 10-07/10-08 carry no value; the grid uses the dates the
series actually reports.) Weighted posterior median **0.527**.

The true population CFR is drawn `N(0.390, 0.055)` on [0.25, 0.55] — the historical BDBV
benchmark is 25–51% (BMC Infect Dis, 9 Jul 2026) and 25–50% (MMWR, 11 Jun 2026); this
outbreak presents far more severely in the ascertained population (North Kivu 57–58%,
displacement settings >80% per IOM), but the *true* denominator includes the milder
infections that never reach surveillance. Weighted posterior median **0.376**.

Then
> `r_C = r_D × CFR_true / CFR_reported`

and the draws are re-weighted by two likelihood terms: a Gaussian on **0.333 ± 0.075**
("confirmed cases are only about a third of all cases", AP via PBS News, 13 Oct 2026) and a
soft box on **[0.25, 0.50]** (the WHO "2–4×" and Africa CDC "30–40% detected" statements).
Because this is a *joint* posterior, the same weights are applied to `r_D`, so the two
metrics stay coherent with each other — that is what moved `r_D` from an unweighted 0.535
down to 0.500.

Check at the medians: `0.500 × 0.376 / 0.527 = 0.357` against the reported median
`r_C = 0.353`. ✔ (The small gap is the usual non-commutativity of medians and ratios.)

### 7.3 Result

| metric | quantity | lo90 | lo50 | **median** | hi50 | hi90 |
|---|---|---|---|---|---|---|
| cases | reporting_rate | 0.262 | 0.315 | **0.353** | 0.392 | 0.450 |
| cases | underreporting_rate | 0.550 | 0.608 | **0.647** | 0.685 | 0.738 |
| cases | underreporting_factor | 2.22 | 2.55 | **2.83** | 3.18 | 3.82 |
| deaths | reporting_rate | 0.372 | 0.446 | **0.500** | 0.556 | 0.640 |
| deaths | underreporting_rate | 0.360 | 0.444 | **0.500** | 0.554 | 0.628 |
| deaths | underreporting_factor | 1.56 | 1.80 | **2.00** | 2.24 | 2.69 |

The three rows per metric are the same distribution: `underreporting_rate = 1 −
reporting_rate` and `underreporting_factor = 1/reporting_rate`, with the bounds swapped
(`underreporting_rate` lo90 = 1 − `reporting_rate` hi90 = 1 − 0.450 = 0.550 ✔;
`underreporting_factor` lo90 = 1/0.450 = 2.22 ✔), medians mapping to medians
(1 − 0.353 = 0.647 ✔, 1/0.353 = 2.83 ✔).

**Implied**: ≈ **27 100 true cases** and ≈ **9 200 true deaths** by symptom onset / date of
death up to 2026-10-18, an implied true CFR of ≈ 0.34 — inside the 25–51% historical band
and consistent with the 0.376 draw, and with deaths roughly 1.4× better ascertained than
cases, which is what a surveillance system that finds most of its cases at or after death
must produce.

### 7.4 Signals I could not assess

* **Suspected cases never tested.** `national_cumulative_suspected_cases` stops at
  2026-08-04 (270) and `national_suspected_cases_under_investigation` at 2026-08-04
  (13 393); neither is updated, so the "investigated but never sampled" channel cannot be
  quantified from the series. The INSP qualitative record (46.1% of investigated suspects
  referred on 10 Oct; validated alerts refused admission at Ituri crossings for want of a
  place) says it is material but gives no denominator.
* **Care-seeking delay in numbers.** Late presentation and self-medication are documented
  (Nizi study; Wamba home visits introduced because people feared hospital) but no
  onset-to-presentation distribution is published.
* **Survivorship of "recovered".** 2 550 recoveries against 9 552 cases leaves 2 400
  unresolved while only 937 are in isolation, so ~1 460 reported cases have no recorded
  outcome. That is a lag in recovery reporting, not in death reporting, but it limits how
  tightly the eventual reported CFR can be pinned.

---

## 8. Deliverable 3.5 — Late reporting (cohort week 2026-10-12 → 2026-10-18)

The cohort is cases **by symptom onset** and deaths **by date of death** in the seven days
ending `current_week_ending` = **2026-10-18** (= the anchor this round), restricted to those
that will *eventually* be reported as confirmed. Never-reported events belong to §7.

### 8.1 Delay model

Mixtures of gamma delays, each component mean multiplied by `exp(N(0, 0.22²))` per scenario:

**Cases** (median overall mean delay **9.74 days**)

| component | share | mean (d) | sd (d) | why |
|---|---|---|---|---|
| fast — already a listed contact under follow-up | 0.30 | 4.5 | 2.5 | Africa CDC, 6 Oct: **>70% of new cases arise outside known contacts**, so ~30% inside; 80% of listed contacts followed on 17 Oct data |
| mid — community alert → sampling → laboratory | 0.40 | 8.0 | 4.0 | 455 samples/day at ~15% positivity, results entering the same day's SitRep; alert verification ~97–100% |
| slow — detected at or after death, or retrospectively | 0.25 | 15.0 | 8.0 | late presentation, self-medication, fear of hospitals; ≥60% of deaths outside treatment centres |
| reconciliation | 0.05 | 26.0 | 14.0 | +369 cases entered the series in one day on 2026-07-22; Africa CDC backlog statement, 30 Jul |

**Deaths** (median overall mean delay **5.46 days**)

| component | share | mean (d) | sd (d) | why |
|---|---|---|---|---|
| fast — already a confirmed case / died in an ETC | 0.33 | 1.5 | 1.2 | cases and deaths are co-reported on the same SitRep day |
| slow — community death, post-mortem confirmation | 0.61 | 5.5 | 3.5 | swab, transport, laboratory; North Kivu carried 37–51 bodies over day to day |
| reconciliation | 0.06 | 26.0 | 14.0 | +236 deaths in one day on 2026-07-22 |

Each cohort day `d` has age `0…6` at 2026-10-18 (mean 3). On each scenario,
`unreported_this_week = 1 − mean_d F(age_d)`,
`late_report_+k = mean_d [F(age_d+7k) − F(age_d+7(k−1))]`,
`still_unreported_+k = 1 − mean_d F(age_d+7k)`.
The identities `unreported = Σ late + still_+4` and
`still_+k = unreported − Σ_{j≤k} late_+j` therefore hold **exactly on every scenario**:
`_underreporting.py` reports a maximum path-wise residual of **1.1e-16**. Quantiles are
taken afterwards, so the medians satisfy them only approximately — the median residual is
**+0.007** for both metrics, which `_validate.py` records as a note rather than a failure.

### 8.2 Result (medians; 90% intervals in brackets)

| metric | unreported_this_week (h 0) | late +1 | late +2 | late +3 | late +4 | still +1 | still +2 | still +3 | still +4 |
|---|---|---|---|---|---|---|---|---|---|
| cases | **0.841** [.766, .899] | .482 | .213 | .078 | .033 | **.357** [.238, .484] | .141 | .061 | **.028** [.008, .070] |
| deaths | **0.591** [.493, .690] | .451 | .084 | .021 | .011 | **.134** [.062, .243] | .051 | .029 | **.017** [.002, .044] |

Median check for cases: `0.482 + 0.213 + 0.078 + 0.033 + 0.028 = 0.834` against
`unreported_this_week = 0.841` — the +0.007 residual above.

### 8.3 Reading

**Right-truncation is severe for cases and moderate for deaths.** With a mean delay of
9.7 days and a cohort whose mean age is 3 days, only ~16% of the cohort's
eventually-reported cases have entered the series by 2026-10-18; by `+1` that reaches 64%,
by `+2` 86%, and 2.8% still arrives after four weeks. Deaths are much faster — a third of
them are deaths of people already counted as confirmed cases — so 41% are already in by the
anchor and 87% by `+1`.

**Which signals I could not assess**: no published onset-to-confirmation or
death-to-confirmation delay distribution exists for this outbreak, so the mixture shares and
means are structural judgments anchored on the contact-tracing and community-death shares
rather than on a measured delay; the national suspected-case pipeline (last updated
2026-08-04) cannot be used to measure the alert-to-sample leg; and because the reported
series is flat there is no dip in the recent weeks from which truncation could be read back
empirically (§9.4).

---

## 9. Cross-deliverable coherence (Step 4)

### 9.1 Numbers ↔ turning points
They are the **same 400 000 paths**. §5.3 is produced by classifying every path's weekly
`new` counts in `_model.py`, in the same call that produces §4.7's quantiles — not by
re-reading the medians. The link is visible in the table: `median W_k/W_now` runs
0.989 / 1.014 / 0.997 / 0.999 for cases, i.e. the median path sits inside the
`continued_trend` band at every horizon, which is why `continued_trend` is the modal cell
throughout, while `P(W_k > W_now)` = 0.46 / 0.54 / 0.49 / 0.50 shows the distribution is
genuinely two-sided.

### 9.2 Numbers ↔ underreporting
3.1 forecasts **reported** counts. Ascertainment enters it only as *drift*, and the central
assumption is **stable ascertainment over the window** (§4.5), justified by laboratory
volume +12.7% at flat positivity and steady contact follow-up. Consequently the §7
reporting rates (cases 0.353, deaths 0.500) are treated as **constant across the horizon**;
the ±1.4%/week drift band is the only ascertainment movement priced in, and it is symmetric.
The reported death-to-case relationship is kept consistent with the *different* ascertainment
of the two metrics: the model's median reported death:case ratio is
**0.457 / 0.454 / 0.450 / 0.447** across +1…+4 (against 0.455 realised in the anchor week
and 0.477 over the last five), while the implied **true** CFR is
`0.457 × r_C / r_D = 0.457 × 0.353 / 0.500 = 0.323` — a reported ratio near 0.45 and a true
CFR near 0.33 are the same statement under the §7 rates, which is the coherence condition.

### 9.3 Late reporting ↔ underreporting
The two partition the missing reports: §7 is what never arrives, §8 is the delay among what
does. Multiplying them gives the share of the cohort's **true** events reported by `+k`,
`reporting_rate × (1 − still_unreported_+k)`:

| metric | by +1 | by +2 | by +3 | by +4 | eventual (= reporting_rate) |
|---|---|---|---|---|---|
| cases | 0.227 | 0.303 | 0.331 | 0.343 | **0.353** |
| deaths | 0.433 | 0.474 | 0.486 | 0.492 | **0.500** |

Both are monotone, both converge on the §7 reporting rate from below, and neither exceeds
it. In words: of the ~1 380 true cases with onset in the week to 18 October, about 310 will
have been confirmed by 25 October, 420 by 1 November and 487 ever; of the ~440 true deaths
in that week, about 190 are confirmed by 25 October and 220 ever. Those are plausible against
an anchor week that reported 486 confirmed cases and 221 confirmed deaths — in a flat
epidemic, steady-state reports in equal reports out, which is exactly the consistency
required.

### 9.4 Late reporting ↔ numbers
The backfill in §8 is **already inside** §4's reported counts: 3.1 forecasts what the SitRep
will print, and what it prints in week `+k` is mostly the backfill of earlier onset cohorts.
The two are kept consistent by using the same backlog assumption in both — the
`P_BACKLOG = 0.15` / +12% reconciliation release of §4.4 is the same event as the 5%/6%
reconciliation component of the §8 delay mixtures, and both are calibrated on the 2026-07-22
precedent. **On the recent dip**: the anchor week shows a sharp intra-week swing
(Saturday 17 Oct = 40 cases, Sunday 18 Oct = 97). §8 says this is not truncation of the
*reported* series — the reported series is never revised downward and is not right-truncated
— but a reporting-day artefact (Saturday positivity 9.7% on 411 samples, Sunday 19.4% on
500). The day-of-week factors (Sat 1.022, Sun 0.967 for cases) and the NB dispersion absorb
it; the week total, 486, is what the model uses, and it is in line with the two weeks before.

### 9.5 Spillover ↔ the rest
Same anchor (2026-10-18), same horizons, same hotspot read. The DRC trajectory enters each
neighbour's probability through the `pressure` term, which is literally **the anchor week's
486 confirmed cases** apportioned by province and border proximity:

* **Uganda** gets 0.30 of Ituri plus 0.55 of North Kivu ≈ 198 cases/week of border-adjacent
  pressure — and because §5 puts 0.53–0.66 on the current near-flat regime persisting, that
  pressure neither collapses nor explodes over the window, which is why Uganda's cumulative
  curve rises almost linearly (.057 → .109 → .158 → .204) rather than bending.
* **Rwanda** gets only 0.08 of North Kivu because the growth that §3.2 identifies is in
  Beni–Butembo–Lubero, 120 km or more from the Rwandan border; if the `reacceleration` cell
  of §5 (0.12 → 0.20) were to land in southern Lubero/Rutshuru the Rwandan number would move
  most.
* **CAR** is the neighbour whose probability moved most this round, and it moved for the
  same reason §3.2 flags: Nord Ubangi (16 Oct) and Bas-Uele (Dakwa 8 Oct, Ganga 9 Oct)
  are small in case counts but sit on the CAR border with the weakest exit screening in the
  country, which is why the model gives them a 0.95 exit leak and a 2.2–2.5 under-ascertainment
  multiplier rather than taking their reported case counts at face value.
* **The §7 underreporting rates are the reason the pressure term is adjusted at all**: a
  reported case in Bas-Uele represents more true transmission than a reported case in Ituri,
  which is the same asymmetry §7 quantifies nationally.
* Burundi, Tanzania, Zambia and Angola carry only the long-range floor, because the DRC
  provinces adjoining them (South Kivu, Tanganyika, Haut-Katanga, Kongo Central/Kwango) have
  reported no confirmed case since 2026-05-29.

---

## 10. Calibration feedback from the previous rounds (`_score_prior.py`)

Scoring every published `new` quantile set from the last four rounds against the series as
it now stands (observations available up to 2026-10-18):

| round | anchor | h | horizon | metric | median | observed | percentile | 90% |
|---|---|---|---|---|---|---|---|---|
| 2026-09-29 | 09-26 | +1 | 10-04 | cases | 440 | **536** | 89.3 | in |
| 2026-09-29 | 09-26 | +2 | 10-11 | cases | 362 | **999** | 100 | **OUT** |
| 2026-09-29 | 09-26 | +3 | 10-18 | cases | 344 | **1 485** | 100 | **OUT** |
| 2026-09-29 | 09-26 | +1…+3 | | deaths | 215/174/164 | 247/480/701 | 78.6/100/100 | in/OUT/OUT |
| 2026-10-06 | 10-02 | +1 | 10-11 | cases | 540 | **624** | 82.1 | in |
| 2026-10-06 | 10-02 | +2 | 10-18 | cases | 398 | **1 110** | 100 | **OUT** |
| 2026-10-06 | 10-02 | +1/+2 | | deaths | 279/200 | 301/522 | 70.0/100 | in/OUT |
| **2026-10-13** | **10-10** | **+1** | **10-18** | **cases** | **493** | **574** | **84.7** | **in** |
| **2026-10-13** | **10-10** | **+1** | **10-18** | **deaths** | **240** | **266** | **76.7** | **in** |

**All twelve** scored horizons came in above the published median; mean percentile **90.1**;
90% coverage **0.50**. The `+1` medians were low by **21.8%, 15.6%, 16.4%** (cases) and
**14.9%, 7.9%, 10.8%** (deaths). Every miss has the same cause: the rounds kept projecting a
weekly decline of 3–6% that never materialised. The series has now been flat for five weeks.

Turning points, 2026-10-13 `+1`: the realised 7-day case count to 10-18 was **486 against
that round's `W_now` of 434, a ratio of 1.120** — outside its `continued_trend` band, so the
realised regime was `reacceleration`, which it had priced at **0.25**; for deaths the ratio
was **221/222 = 0.995**, squarely `continued_trend`, priced at 0.46.
Spillover: **no** land-border neighbour reported a confirmed case between the two cutoffs,
consistent with that round's `ANY_NEIGHBOUR` `+1` of 0.127, though the realised 17-week run
of zeros says even that was high; Kenya — not a neighbour, so not in the CSV — went from 1 to
7 cases.

**What changed as a result**

1. **The centre is flat, not declining.** The BMA posterior growth moves
   **−2.86%/week → +0.82%/week** for cases and −4.5%/week → −0.57%/week for deaths, and the
   median weekly case path from 434 → 434 → 423 → 414 → 405 to
   **483 → 478 → 490 → 482 → 483**. At the common date 2026-11-08 the cumulative case median rises from the previous round's
   `+4` value of **10 717** to this round's `+3` value of **11 005**, and this round's own
   `+4` (2026-11-15) median is **11 488**. This is the single biggest change and it is driven by the data (three flat
   weeks at 487/463/486), not by the bias correction alone.
2. **Growth shrinkage replaces hand-set BMA weights.** Each window's slope is now shrunk
   toward zero under an explicit `N(0, 0.06²)` prior, which is what prevents the 28-day
   window's dip-driven +7.88%/week from dominating (it enters at +5.98% with weight 0.129).
   The previous round's "level correction toward local momentum" is gone, replaced by a
   transparent level blend (§4.2).
3. **Intervals are held at `+1` and widened at `+3`/`+4`.** The `+1` 90% width is set by the
   realised five-week log sd (0.101), which the model reproduces (0.099). The `+2`/`+3`
   coverage failures were failures of *centring*, not width, so the fix is in (1); the
   random-walk and regime-step terms nonetheless take the `+4` 90% width from 376 (prior
   round) to **403**.
4. **Turning points re-balanced the other way.** `continued_trend` for cases moves
   **0.30–0.46 → 0.53–0.66** and `reacceleration` **0.25–0.26 → 0.12–0.20**. That is not
   over-confidence: the regime being extrapolated is now the flat one that the last five
   weeks actually show, so "continued" has become the likely outcome rather than the
   unlikely one. `plateau` stays small, and §5.2 explains why it has to.
5. **Spillover is cut back to the base rate.** `ANY_NEIGHBOUR` `+4` falls
   **0.352 → 0.253** and Uganda `+4` **0.222 → 0.204**, because the explicit calibration is
   now 0 events in 17 weeks (plus a half-event for the Kampala transit) rather than a
   prior-dominated hazard. The allocation changed shape too: sub-linear gravity exponents,
   an explicit **exit-leak** term, and an under-ascertainment multiplier on Bas-Uele and
   Nord Ubangi, so CAR and RoC are no longer squeezed to near-zero by Uganda's dominance.
   The Kampala-transit uplift (`λ_transit`) of the previous round is removed: the transit
   happened and Uganda did **not** confirm a case, so it is evidence about the hazard, not
   an add-on to it.
6. **3.4 is now a single joint posterior.** The direct-statement and community-share
   likelihoods are applied to the *same* draws for both metrics, which moved deaths
   **0.483 → 0.500** and cases **0.304 → 0.353** while keeping
   `r_C = r_D · CFR_true / CFR_rep` exact on every draw. The case rate rises mainly because
   the "about a third" statement of 13 October is more recent and more specific than the
   signals the previous round leaned on.
7. **3.5 gained an explicit reconciliation tail.** A 5%/6% component at a 26-day mean takes
   `still_unreported_+4` from a near-zero (deaths) to **0.017**, which is what the 2026-07-22
   precedent requires; `unreported_this_week` is essentially unchanged
   (cases 0.847 → 0.841, deaths 0.574 → 0.591).

---

## 11. Self-check

`reasoning/code/2026-10-20_all-forecast-full_validate.py` → **ALL 348 CHECKS PASSED**.

* **Headers** — all five match the specification byte for byte.
* **Row counts** — 16 / 40 / 80 / 6 / 18.
* **Shared frame** — `forecast_date` 2026-10-20, `anchor_date` 2026-10-18,
  `days_from_anchor` 7/14/21/28 and `horizon_date` 2026-10-25/11-01/11-08/11-15 are
  identical in every CSV that carries them; `current_week_ending` 2026-10-18;
  `horizon_week_ending` = `horizon_date` at the same `+k`, and `current_week_ending` at
  horizon 0.
* **Interval ordering** — all 19 quantiles ascending in all 40 interval rows.
* **Numbers** — non-negative integers; `+1` cumulative = anchor + `+1` new at **all 19**
  quantiles for both metrics; cumulative ≥ anchor and non-decreasing across horizons at
  every quantile; the `new` 90% width widens monotonically with horizon.
* **Turning points** — `continued_trend + any_substantial_change = 1` and
  `any_substantial_change = plateau + peak_decline + reacceleration` exactly, at 2 dp, for
  all 8 metric×horizon cells; probabilities derived by classifying the Numbers paths; the
  series is non-monotone across horizons where the model says it should be.
* **Spillover** — exactly the nine land-border neighbours plus `ANY_NEIGHBOUR`;
  non-decreasing across +1…+4 for every (neighbour, event); `local ≤ imported` at all 40
  pairs; `max_i p_i ≤ ANY ≤ min(1, Σ_i p_i)` at all 8 (event, horizon) cells.
* **Underreporting** — `underreporting_rate` and `underreporting_factor` reproduce
  `1 − rr` and `1/rr` from the reversed `reporting_rate` row to within rounding at all 19
  quantiles; medians map to medians; `reporting_rate ∈ (0,1]`.
* **Late reporting** — all fractions in [0,1]; `still_unreported` non-increasing in `k` and
  ≤ `unreported_this_week` at **every** quantile level; the two identities hold exactly on
  every scenario (max residual 1.1e-16) and to +0.007 at the medians, as expected.
* **Traceability** — every current-outbreak figure in this file traces to
  `data/processed/DRC_numerical_data_daily.csv`, `data/processed/uganda/*`,
  `data/*-summaries/*.json` or `data/raw/bdbv2026_mobility_data/*`; every web input is
  listed with source and date in §1.2.
