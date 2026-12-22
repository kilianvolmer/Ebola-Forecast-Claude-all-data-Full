# 2026 Bundibugyo virus disease, DR Congo — combined five-deliverable forecast
### forecast_date 2026-12-22 · information cutoff 2026-12-22T00:58Z · anchor 2026-12-18

All five deliverables are produced in one pass on one shared frame, from one set of scripts
under `reasoning/code/` with the prefix `2026-12-22_all-forecast-full_`. Every CSV value in
this round is traceable to a line of that code; nothing is typed into a script as a forecast
value.

| deliverable | file | rows |
|---|---|---|
| 3.1 Numbers | `forecasts/all/numbers/2026-12-22_full.csv` | 16 |
| 3.2 Turning points | `forecasts/all/turning_points/2026-12-22_full.csv` | 40 |
| 3.3 Spillover | `forecasts/all/spread/2026-12-22_full.csv` | 80 |
| 3.4 Underreporting | `forecasts/all/underreporting/2026-12-22_full.csv` | 6 |
| 3.5 Late reporting | `forecasts/all/future_underreporting/2026-12-22_full.csv` | 18 |

---

## 0. The frame (derived once, reused everywhere)

`_frame.py` reads only the in-repo DRC national series and derives:

* **`forecast_date` 2026-12-22** (pipeline runtime contract).
* **`anchor_date` 2026-12-18** — the latest date on or before the cutoff on which
  `data/processed/DRC_numerical_data_daily.csv` reports either cumulative confirmed figure.
  The file's last row, 2026-12-19, carries values for recovered (3 849) and for suspected cases
  in isolation (909) but **blank** cumulative confirmed cases and deaths, so the anchor is the
  row before it. **Anchor values: 13 566 confirmed cases, 6 800 confirmed deaths.**
* **Horizons** — the first four Sundays strictly after 2026-12-22:

| horizon | horizon_date | days_from_anchor | window (exclusive→inclusive) | days |
|---|---|---|---|---|
| +1 | 2026-12-27 | 9 | 2026-12-19 → 2026-12-27 | 9 (bridging) |
| +2 | 2027-01-03 | 16 | 2026-12-28 → 2027-01-03 | 7 |
| +3 | 2027-01-10 | 23 | 2027-01-04 → 2027-01-10 | 7 |
| +4 | 2027-01-17 | 30 | 2027-01-11 → 2027-01-17 | 7 |

* **`current_week_ending` 2026-12-20** — the latest Sunday on or before `forecast_date`. The
  late-reporting cohort week is therefore **2026-12-14 … 2026-12-20**, and
  `horizon_week_ending` = 2026-12-20 + 7k = exactly the four `horizon_date`s.
* **Country: DRC only.** Other countries appear only in 3.3.
* Day-of-week exposure for the four windows: cases 9.002 / 7.001 / 7.001 / 7.001 days,
  deaths 8.9995 / 7.001 / 7.001 / 7.001 (the day-of-week factors are nearly flat — the largest
  is Wednesday 1.022 for cases — so the exposure correction is a fraction of a per cent).

### 0.1 The anchor is a Friday, and 2026-12-19 is an observed post-anchor day

Two consequences, both new this round.

1. **The `+1` window is 9 days long**, the longest bridging interval of any round so far, and
   it contains 25 December.
2. **2026-12-19 is observable even though it is not the anchor.**
   `data/processed/DRC_numerical_data_daily_metadata.json` records, under `insp_fallback` for
   date 2026-12-19 (INSP SitRep N°219, `https://insp.cd/sitrep-n219-mve-bdbv-19-12-2026/`),
   `national_cumulative_confirmed_cases: "71"` and `national_cumulative_confirmed_deaths: "43"`.
   Those cannot be cumulative values of a series standing at 13 566 / 6 800; the fallback parser
   read the sitrep grid's *new of the day* cell, which is why the pipeline left the combined
   CSV's cumulative cells blank. **71 and 43 are the new confirmed cases and deaths of
   2026-12-19 — day 1 of the 9-day `+1` window.** Both are corroborated independently inside
   the repository:
   * `data/context-summaries/context_summary.json` (national community-death entry):
     "**28 of the 43 confirmed deaths** of the day (65.1%) occurred in the community" on
     19 December, and "total confirmed deaths rising **30.3%** from the previous day"
     (33 × 1.303 = 43.0 ✓);
   * the same file's psychosocial-pillar entry for 19 December: "**17 new confirmed cases** …
     in Ituri and **53 confirmed cases of the day** in North Kivu" = 70, against 71 nationally
     with Haut-Uélé and Tshopo making up the balance.
   The same cross-check works for the anchor day itself: INSP's trajectory note for
   18 December reports "new confirmed cases rose **52.1%** … and confirmed deaths **26.9%**",
   and 48 × 1.521 = 73.0 and 26 × 1.269 = 33.0, exactly the series' increments.

   The datum enters the model in **two named places**: `W_1219 = 0.75`, the weight on the
   trend/level estimators computed with the extra day, and `P_TRUST_1219 = 0.85`, the
   probability that day 1 of a simulated path is set to the observed 71 / 43. Both are
   priced in the sensitivity table (`NO_1219`, `FULL_1219`: −2.1 % / +0.7 % on the `+4` median).

---

## 1. Sources

### 1.1 Current-outbreak counts — in-repo only

* **`data/processed/DRC_numerical_data_daily.csv`** — the reference for every count in this
  forecast. 2026-12-18: **13 566 confirmed cases, 6 800 confirmed deaths**, 3 815 recovered,
  1 036 suspected cases in isolation. The series is **unrevised** at the previous round's
  anchor (2026-12-12 still stands at 13 210 / 6 598), so no restatement has to be absorbed.
* **`data/processed/DRC_numerical_data_daily_metadata.json`** — the 2026-12-19 daily increment
  (§0.1) and the provenance of every column (INRB-UMIE/BDBV2026-Data mirror of the INSP
  sitreps).
* **`data/processed/uganda/numerical_data_uganda_cases.csv`** — Uganda's May–July 2026 cases in
  this outbreak: cumulative 20 confirmed, **last new case 2026-06-21**. This fixes the
  spillover base rate.
* **`data/processed/uganda/numerical_data_uganda_numerical_values.csv`** — 20 cases,
  **15 imported / 5 local**, 2 deaths, 831 contacts listed, 5 465 travellers screened. The 15:5
  split calibrates `P_onward` for Uganda.
* **`data/spread-summaries/spread_summary.json`** — the active / silent / ended register of 98
  locations, entries carrying data to 2026-12-19. **50 health zones active**; four provinces
  active (Ituri, North Kivu, Haut-Uélé, Tshopo), four no longer (South Kivu, Sud-Ubangi and
  Bas-Uélé ended; Nord-Ubangi silent since 2026-11-10). Border geography in §3.3 and §6.2.
* **`data/context-summaries/context_summary.json`**, `data/npi-summaries/npi_summary.json`,
  `data/pharma-summaries/pharma_summary.json` — the daily INSP record quoted throughout §3–§8
  (community/facility death splits, laboratory positivity by province, burial and swabbing
  completion, contact follow-up, bed occupancy, strikes, access, vaccination). In-repo INSP
  reports run through **data of 2026-12-19**.
* **`data/web_research/{acceptance,effectiveness,other_findings,flexible}_summary.json`** — the
  screened public record, each item carrying outlet, URL and publication date; newest items
  published **2026-12-21**, accessed 2026-12-22.
* **`data/raw/bdbv2026_mobility_data/`** with `data/processed/README_bdbv2026_mobility_data.md`
  — the only *measured* cross-border volumes in the repository: DRC→Uganda point-of-entry
  passengers, 7 crossings, ≈ **30 500 per week** (Kamango/Busunga 9 158, Mutwanga/Mpondwe
  7 326, Mahagi/Goli 4 150, Aru/Vurra 3 964, Ariwara/Odramacaku 3 137, Boga/Ntoroko 1 846,
  Binza/Busanza 919; Ituri 13 097, North Kivu 17 403). Retrieved 2026-05-18; unchanged.
* **`reasoning/2026-12-15_all-forecast-full.md`** and `forecasts/all/*/2026-12-15_full.csv` —
  the previous round, treated as a prior to be **scored**, not copied (§2). There is **no
  `prior_forecasts/` mount** in this repository at this cutoff, so the comparison with what was
  observed is made against the in-repo rounds 2026-09-29 … 2026-12-15 directly, by
  `_score_prior.py` and `_prior_plus1219.py`.

### 1.2 Method, parameter and context inputs from the web (cited; arithmetic in `_externals.py`)

| input | used for | source, date |
|---|---|---|
| **ECDC CDTR event register, update 2026-12-17 (data to 2026-12-15)**: DRC 13 392 / 6 710; province table **Ituri 8 647/4 137 (28 of 36 HZ), Nord-Kivu 3 982/2 273 (18 of 34), Haut-Uélé 613/254 (8 of 13), Tshopo 121/38 (7 of 23), Bas-Uélé 13/4, Nord-Ubangi 11/2, Sud-Ubangi 2/1, Sud-Kivu 3/1**; 69 of 178 health zones; 1 135 hospitalised; 3 782 recovered; **74.4 %** of contacts under follow-up | the **province incidence split** (§3.3, §6.2) and the **province-mix death:case ratio** that sets `rho_bar` (§4.4) | https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-12-17 |
| ECDC same register, update **2026-12-10** (data to 2026-12-08: 12 956/6 445; Ituri 8 491/4 032, Nord-Kivu 3 716/2 116, Haut-Uélé 601/252, Tshopo 120/38, Bas-Uélé 13/4, Nord-Ubangi 10/1, Sud-Ubangi 2/1, Sud-Kivu 3/1) and **2026-12-03** (data to 2026-12-01: 12 484/6 162; Ituri 8 320/3 932, Nord-Kivu 3 431/1 941) | the previous ECDC week's province shares; the two-week pooled province death:case ratios | https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-12-10 and https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026 |
| ECDC, 2026-12-17: "it is likely that the outbreak in DRC is **larger than currently reported**"; "Data reported by DRC on confirmed cases and deaths are **under continuous review and harmonisation**" | the retrospective-reconciliation term (§4.5) and a qualitative check on §7 | same page |
| **WHO Director-General, Kinshasa 2026-12-18 and Bunia/Mabalako 19–20 December**: of the eight affected provinces, transmission has been **interrupted in four** — "notably because there is no violence there" — and continues in the four where violence persists; **more than 90 % of new infections are in Ituri and North Kivu**; South Kivu and Sud-Ubangi past 42 days; since the November attacks Mabalako's **cases have doubled and deaths tripled**, with **five confirmed patients and about 1 000 high-risk contacts having fled the zone** | `P_CONTROL` / `P_RESURGENCE` (§4.1), the Ituri/North Kivu geography (§3.3), `PROV_UNDERASC` (§6.2) | Radio Okapi 2026-12-18; Actualité.cd 2026-12-18/20/21; Africanews with AFP and AP 2026-12-21; AP on PBS NewsHour 2026-12-21 — via `data/web_research/{effectiveness,other_findings}_summary.json` |
| **Flowminder/Vodacom brief "End-of-year mobility in the health zones affected by Ebola", published 2026-12-18, on ReliefWeb 2026-12-21**: in the 71 affected health zones about **10.5 % of subscribers are away from their usual zone on a given day from 23 December to 4 January against 9.4 % ordinarily** (+11 % in 2024-25, +13 % in 2025-26); **Mandima 13.6 % → 22.7 % (+67 %)**; the rise starts about 20 December, peaks on 28 December and is over in the first week of January; travel is mainly to nearby towns (Beni visitor share 10.5 % → 11.8–13.9 %); Kinshasa travel barely changes | `P_HOLIDAY` and the new `P_MOBILITY` term (§4.5), `KAPPA_UPLIFT` (§6.1), the holiday delay inflation (§8.1) | ReliefWeb, Flowminder Foundation, 2026-12-18/21 |
| **MSF statement 2026-12-17**: petrol-bomb attacks on three Beni health facilities on **2026-12-16**, two on MSF's Ebola treatment centre — the **third time in 40 days** — the ETC caring for 36 patients at the time; MSF project coordinator: never faced so much mistrust of health workers | `P_DISRUPT`, `PROV_UNDERASC["North Kivu"]`, `f_f` (§7.1) | MSF 2026-12-17; AP 2026-12-18/19 |
| **IRC press release 2026-12-16** on a household survey of 334 Beni households (fieldwork 18–26 November): **44.7 %** had delayed or avoided care out of fear of Ebola (53.8 % in Ngongolio); only **14.4 %** would call the official alert number, 51.5 % would go straight to a facility; 58.0 % avoid routes because of insecurity; clinic attendance reported "almost halved" in six months | `f_f` (§7.1), `BOX_E` on the case reporting rate (§7.2), `PROV_UNDERASC` (§6.2) | IRC via `data/web_research/effectiveness_summary.json`, 2026-12-16 |
| **Insecurity Insight / SHCC brief for 16–30 November, published 2026-12-18**: on **2026-11-23** an Ebola screening centre run by Medair at a border crossing in Aboroto (Lujulo payam, **Morobo county, Central Equatoria, South Sudan**) was burned down | `DETECTION["South Sudan"]` (§6.2) | ReliefWeb 2026-12-18 |
| **WHO Disease Outbreak News 2026-12-18**: Nigeria declared the end of its imported outbreak on **2026-12-07**; Kenya's 42-day countdown began **2026-11-12**, so Kenya would be declared free on **2026-12-23**; the PHEIC stands, temporary recommendations of 2026-11-25 tailored to five risk groups; WHO advises against travel or trade restrictions | the spillover base rate and `ENTRY_RESTRICTION` (§6) | WHO DON, 2026-12-18, via `data/web_research/flexible_summary.json` |
| **AP on PBS NewsHour 2026-12-21**: WHO strategy changes — scaling field trials, **decentralising diagnostics to regional laboratories**, working through **more than 17 000 community health workers**; DRC unveils a **US$28 m plan to prepare Kinshasa**; IRC Emergency Watchlist warns of spread along the **Congo River corridor from Tshopo** | qualitative check on `P_CONTROL`, the Tshopo under-ascertainment multiplier | AP 2026-12-21 |
| **Actualité.cd 2026-12-21 / Radio Okapi 2026-12-21**: the **TUMAINI** trial opened a fifth Ituri site at Rwampara on 2026-12-19 and its first North Kivu site at **Beni on 2026-12-21**; preliminary vaccine efficacy results placed in **early 2027**; WHO DG says the outbreak may run "at least until vaccines and treatments are ready" and could end in 2027 | pharmaceutical effect assessed and set to **zero inside the window** (§4.6) | Actualité.cd and Radio Okapi, 2026-12-21; AP 2026-12-21 |
| epiforecasts **BVDOutbreakSize**, **data as of 2026-11-24**, page last updated **2026-11-27** — re-read at this cutoff and **still not refreshed**, now **24 days stale**: R 0.92–1.05 (30 % CrI), 0.72–1.36 (90 %); growth −0.006…+0.003/day (30 %), −0.023…+0.024 (90 %); cumulative infections 17 228–36 013 (90 %) against 12 021 confirmed; CFR 0.49–0.55 (30 %) | external growth anchor at a further reduced weight (§4.1), the underreporting box (§7.2), the `+4` benchmark (§4.9) | https://epiforecasts.io/BVDOutbreakSize/stable/estimates/summary |
| **US CDC CFA scenario assessment**, re-read at this cutoff and **unchanged since 2026-11-02** (indicators as of 2026-10-30): **Scenario C most likely, moderate confidence**; five indicators consistent only with C, one only with B, two with both; projection window **through January 2027** | a weak sanity check on the central trend (§4.6) | https://www.cdc.gov/cfa-qualitative-assessments/php/data-research/eboladrc2026-scenarioassessment.html |
| **Imperial College London / INRB** modelled Rt 1.25 (1.09–1.42), ascertainment **46 % (45–48 %)**, data as of 2026-11-08 | an underreporting likelihood at a further reduced weight (§7.2) | WHO Member State briefing deck, 2026-11-11, https://apps.who.int/gb/MSPI/pdf_files/2026/11/Item1_11-11.pdf |
| gamma generation time **mean 15.3 d, SD 9.3** | the Rt proxy and the R-based benchmarks | New Microbes and New Infections, 2026-06-12 |
| **EClinicalMedicine** meta-analysed historical BDBV CFR **32.8 % (95 % CI 25.8–40.2)**; BMC Infect Dis scoping review **25–51 %**, and **no licensed vaccine or therapeutic for BDBV**; modelled **IFR 0.46** | the `CFR_true` prior (§7.2); the pharmaceutical effect set to zero (§4.6) | EClinicalMedicine 2026-09-03; BMC Infectious Diseases 2026-07-09; medRxiv 10.64898/2026.09.29.26364338, posted 2026-10-05 |
| WHO "true scale **two to four times** official figures"; Africa CDC "only **30 to 40 percent** of cases detected"; AP "confirmed cases are only about **a third**"; Africa CDC **"more than 65 % of deaths occur in the community"** and **"more than 80 % of new cases arise outside contact lists"** | direct likelihoods on the case reporting rate (§7.2); the delay mixture (§8.1) | STAT/AP 2026-07-22; AP 2026-08-21 and 2026-09-02; Al Jazeera 2026-11-15; Reuters via The Business Standard 2026-11-23 |
| **Reuters satellite-cemetery excess-mortality analysis**: Bunia excess deaths > 1 000 in early November against an official Bunia Ebola toll of **707** | a soft one-sided floor on the **death** reporting rate (§7.1) | Reuters via The Business Standard 2026-11-23; via Daily Maverick 2026-11-29 |
| **Third IHR Emergency Committee**, meeting 2026-11-17, PHEIC maintained 2026-11-18, Temporary Recommendations dated 2026-11-25: **all nine DRC land-border neighbours in group 3, risk "High"** | the regional risk posture (§6) | WHO Temporary Recommendations, 2026-11-25 |
| UNHCR DRC refugee dashboard, October 2026: 1 320 375 Congolese refugees and asylum-seekers in the region (Uganda 658 984, Burundi 148 489, Rwanda 45 432, Zambia 42 667) | the `MOVEMENT` weights (§6.2) | UNHCR via ReliefWeb, 2026-11-30 |

Searches run at the cutoff found **no confirmed BDBV case in any DRC land-border neighbour**
since Uganda's last case of 2026-06-21. The in-repo spread register carries Uganda as *ended*
(last case 2026-06-21), Kenya and Nigeria as *silent* (last cases 2026-10-19 and 2026-10-20),
and no other country outside the DRC with a locally acquired case.

**The external province tables are only ever used as shares.** `_externals.py` asserts that each
complete ECDC snapshot's eight province rows sum exactly to the in-repo national series on the
same date — **12 956 / 6 445 at 2026-12-08** and **13 392 / 6 710 at 2026-12-15** (both
assertions pass) — so no current-outbreak *level* is taken from the web; only the decomposition
of a level the repository already carries.

### 1.3 Safety boundary

Everything used here is population-level: reported counts, aggregate laboratory throughput and
positivity, burial and contact-follow-up completion rates, bed and morgue occupancy, cumulative
numbers of persons vaccinated, published epidemiological parameters (CFR, IFR, generation time,
R), reporting-delay structure, mobility and refugee volumes, and public response, access and
security context. **No laboratory method, sampling or handling procedure, diagnostic protocol,
clinical management, dose or regimen, or experimental design is used, summarised or stored**,
and none is needed for any quantity in the five CSVs. Where an in-repo summary or a web source
mixes operational detail with a population-level finding, only the finding is used — for
example the vaccination and trial lines are used only for the population-level statements that
a given cumulative number of people has been vaccinated in a province, that a trial has opened
a site on a given date, and that its first efficacy read-out is placed in early 2027; their
product, schedule, handling and protocol content is not read, summarised or stored. Items whose
substance is operational biology are skipped entirely rather than partially read.

### 1.4 Code (all under `reasoning/code/`, prefix `2026-12-22_all-forecast-full_`)

| script | output | what it does |
|---|---|---|
| `_frame.py` | `_frame.json` | the shared frame; the 2026-12-19 post-anchor increment; day-of-week factors; weekly windows; NB log-linear fits over seven look-back windows and the BMA (with and without 2026-12-19); log-slopes; realised log sd; death:case ratios; recent increments and the isolation census |
| `_externals.py` | `_externals.json` | all web-derived arithmetic plus the in-repo INSP laboratory line: the ECDC national assertions, province increments and shares, the blended province split, the province death:case ratios, the mix-implied ratio and its one-week drift, the epiforecasts read-outs and the spillover base-rate inputs |
| `_score_prior.py` | `_score_prior.json` | scores every previous round's `new` rows against the series as it now stands; the calibration regression |
| `_prior_plus1219.py` | `_prior_plus1219.json` | re-scores the three still-open recent windows with the 2026-12-19 day included |
| `_model.py` | `forecasts/all/numbers/…`, `forecasts/all/turning_points/…`, `_sim.json` | **3.1 and 3.2 from one 400 000-path simulation** |
| `_sensitivity.py` | `_sensitivity.json` | 47 one-at-a-time variants of the named judgment calls, plus independent benchmarks for the `+4` week |
| `_bands.py` | `_bands.json` | the turning-point bands expressed as net level changes; Rt proxies; the interval-width table |
| `_spread.py` | `forecasts/all/spread/…`, `_spread.json` | **3.3** |
| `_underreporting.py` | `forecasts/all/underreporting/…`, `forecasts/all/future_underreporting/…`, `_underreporting.json` | **3.4 and 3.5**, and the bridge between them |
| `_ur_sensitivity.py` | `_ur_sensitivity.json` | 22 one-at-a-time variants of the 3.4 judgment calls |
| `_coherence.py` | `_coherence.json` | the Step-4 cross-deliverable arithmetic quoted in §9 |
| `_validate.py` | `_validate.json` | the self-check, run on the written CSVs |

Run with `/usr/local/bin/python3.13` (numpy 2.5.3; scipy is not installed and is not used).
Seeds: **20261222** everywhere; `N_PATHS = 400 000` for 3.1/3.2 (120 000 for the sensitivity
variants), 600 000 for 3.3, 400 000 posterior draws for 3.4 and 60 000 delay scenarios for 3.5.

---

## 2. Scoring the previous rounds, and what changed as a result

### 2.1 The score (`_score_prior.py`)

Every `type = new` row of the rounds 2026-09-29 … 2026-12-08 is compared with the series as it
now stands. `+1` rows are the anchor→horizon bridging interval, `+k ≥ 2` the 7 days ending
`horizon_date`; partial windows are scaled by their elapsed day-of-week exposure share and
scored only at ≥ 0.80 elapsed.

```
all 84      mean percentile 64.7   median 70.6   90% coverage 0.940   median obs/median 1.108
  cases 42  mean 62.5   coverage 1.000   median ratio 1.093
  deaths 42 mean 67.0   coverage 0.881   median ratio 1.111
  +1  24    mean 66.3   cov 0.917   ratio 1.063
  +2  22    mean 63.4   cov 0.955   ratio 1.105
  +3  20    mean 65.1   cov 0.950   ratio 1.140
  +4  18    mean 63.8   cov 0.944   ratio 1.156
```

Round by round (mean percentile / 90 % coverage / median obs ÷ median): 2026-09-29 90.0/0.88/1.348 ·
2026-10-06 81.7/0.94/1.272 · 2026-10-13 78.4/0.88/1.164 · 2026-10-20 59.0/0.88/1.063 ·
2026-10-27 25.6/1.00/0.851 · 2026-11-03 23.6/1.00/0.892 · 2026-11-10 69.8/1.00/1.132 ·
2026-11-17 66.5/1.00/1.093 · 2026-11-24 74.0/1.00/1.113 · 2026-12-01 64.8/0.75/1.059 ·
**2026-12-08 62.0/1.00/1.038**.

**The previous round (2026-12-15) in detail.** Its `+1` window was 2026-12-12 → 2026-12-20
(8 days). With the 2026-12-19 day included (`_prior_plus1219.py`), **seven of those eight days**
are now observable, an exposure share of 0.875:

| round | metric | window | elapsed | observed, scaled | published median | ratio | percentile |
|---|---|---|---|---|---|---|---|
| 2026-12-15 | cases | 12-12→12-20 | 0.875 | **487.9** | 495 | **0.986** | **44.9** |
| 2026-12-15 | deaths | 12-12→12-20 | 0.875 | **280.1** | 293 | **0.956** | **35.1** |
| 2026-12-08 | cases | 12-13→12-20 | 0.857 | 418.7 | 443 | 0.945 | 35.4 |
| 2026-12-08 | deaths | 12-13→12-20 | 0.857 | 242.8 | 251 | 0.967 | 41.8 |
| 2026-12-01 | cases | 12-13→12-20 | 0.857 | 418.7 | 469 | 0.893 | 25.8 |
| 2026-12-01 | deaths | 12-13→12-20 | 0.857 | 242.8 | 240 | 1.012 | 52.3 |

**All six land below the median but inside the 50 % interval.** That is the first time in this
record that the sign of the near-horizon miss has been consistently negative. It is a weak
signal (six overlapping, partly elapsed windows covering one calendar week), but it is the
reason this round does **not** add any upward calibration shift and leans on the measured
series rather than on the previous round's level.

Scoring the other four deliverables of 2026-12-15:

* **Turning points.** Its `+1` call for cases was `continued_trend` 0.71, with the band running
  **−12.3 % … +13.0 %** of `W_now` = **449.1/wk**. The realised weekly-equivalent rate over the
  elapsed part of that window is 427 ÷ 0.875 × 7 ÷ 8 = **427.0/wk**, i.e. **r = −0.050** —
  **inside `continued_trend`**, the modal call. For deaths the band ran **−14.9 % … +9.7 %** of
  `W_now` = **269.3/wk**, and the realised rate is 245 ÷ 0.875 × 7 ÷ 8 = **245.0/wk**,
  **r = −0.095** — again **inside `continued_trend`**. Both modal calls look right with one day
  to run.
* **Spillover.** It put `ANY_NEIGHBOUR` imported at **0.040** by 2026-12-20. **No land-border
  neighbour reported a confirmed case**, so the low call was right; the week adds another
  event-free week to the base rate (now 25.7 weeks).
* **Underreporting.** Not directly resolvable (no serological or capture–recapture study
  exists). The one indirect check available reversed again: the community share of reported
  deaths rose **0.590 → 0.643** in a week. §7.1 argues, from dated operational evidence, that
  the rise is mostly *where people die* rather than *how well community deaths are found*, and
  the death reporting rate therefore moves only 0.487 → 0.494.
* **Late reporting.** Still not directly resolvable — the cohort week 2026-12-07 … 12-13 would
  need a later revision of that week's counts to score, and the series is unrevised. What *is*
  checkable is the sign: the previous round read the case dip of its anchor week as part real
  and part pending confirmation, and the two days that follow the strike's lifting (73 and 71)
  are the two largest of the fortnight — consistent with a backlog clearing rather than with a
  falling incidence.

### 2.2 The calibration regression

Regressing `log(observed ÷ published median)` on weeks from the round's anchor to the window
centre, with round fixed effects:

| metric | pooled b (/wk) | post-block (rounds ≥ 2026-10-27) |
|---|---|---|
| cases | **+0.0050** | **−0.0123** (19 windows) |
| deaths | **+0.0387** | **+0.0288** |

Round intercepts, **cases**: +0.296, +0.208, +0.137, −0.039, −0.131, −0.111, +0.069, +0.038,
+0.065, −0.011, **+0.032**; **deaths**: +0.253, +0.128, +0.108, +0.046, −0.218, −0.220, +0.074,
+0.049, +0.096, +0.114, **+0.015**.

* **Cases.** The intercepts have no stable sign and the pooled and post-block slopes still
  straddle zero. **`CALIB_GROWTH_SHIFT_WK = 0.0` again**; the sensitivity table prices the two
  candidate shifts at **−4.4 %** and **+2.1 %** on the `+4` median — small, and of opposite
  sign.
* **Deaths.** The post-block slope is +0.029/wk but is carried entirely by the pre-repair
  rounds; the only round fitted after the `rho_bar` rebuild of 2026-12-08 scores +0.015. No
  deaths calibration shift is applied.
* **Coverage.** The one genuinely sub-nominal statistic remains the **deaths 90 % coverage of
  0.881**, which is why `RHO_BAR_SD` is again set *above* its computed value (§4.4).

### 2.3 Seven changes carried into this round

1. **The 2026-12-19 day is used** (§0.1) — a new, documented and sensitivity-priced input.
2. **The level weights shift away from the 7-day rate** (0.40 → 0.33, with 14-day 0.25 → 0.32),
   because the anchor week is a strike-depressed dip (§3.2).
3. **`P_BACKLOG` 0.22 → 0.28 and its arrival moved to the front of the window**, on a dated,
   quantified catch-up: the North Kivu response-providers' strike was lifted on 17 December and
   contact follow-up recovered 67.6 % → 72.9 % → 75.7 % in the two days after (§4.5).
4. **A new end-of-year mobility→transmission term** (`P_MOBILITY` 0.45, +3.5 ± 2.5 % on `+3`
   and `+4` cases, half of it on `+4` deaths only), from the Flowminder measurement (§4.5).
5. **`P_HOLIDAY` 0.30 → 0.45 and its loss 3 % → 4 %**, and its windows move to `+1`/`+2`
   (25 December and 1 January). Last round this was flagged as *judged*; this round it is
   **measured** by the same Flowminder brief (§4.5).
6. **The province-mix drift on `rho_bar` is measured at zero** (+0.0004 log/wk against
   +0.0205 last round), because Ituri's and Nord-Kivu's two-week death:case ratios have
   converged to 0.627 and 0.603 (§4.4). The term that pushed the deaths forecast up for three
   rounds is exhausted.
7. **`f_f` falls 0.200 → 0.185 in the underreporting model** (§7.1): the community share of
   reported deaths rose to 0.643, and the direct care-seeking evidence says that is where
   people are dying, not an improvement in community-death ascertainment.

---

## 3. Current state — the read that drives everything

### 3.1 Seven-day windows ending **Friday** (identical to the forecast windows)

| week ending | new confirmed cases | new confirmed deaths | deaths ÷ cases |
|---|---|---|---|
| 2026-09-25 | 375 | 176 | 0.469 |
| 2026-10-02 | 453 | 228 | 0.503 |
| 2026-10-09 | 472 | 235 | 0.498 |
| 2026-10-16 | 501 | 221 | 0.441 |
| 2026-10-23 | 461 | 267 | 0.579 |
| 2026-10-30 | 538 | 255 | 0.474 |
| 2026-11-06 | 464 | 244 | 0.526 |
| 2026-11-13 | 438 | 230 | 0.525 |
| 2026-11-20 | 446 | 243 | 0.545 |
| 2026-11-27 | 492 | 250 | 0.508 |
| 2026-12-04 | 414 | 264 | 0.638 |
| 2026-12-11 | 490 | 286 | 0.584 |
| **2026-12-18** | **408** | **225** | **0.551** |

Thirteen weeks, no trend: the 13-week log-slope on weekly cases is **+0.03 %/week** and on
weekly deaths **+1.75 %/week**; the 4-week slopes are −3.85 % and −2.33 %. The 5-week realised
log sd is **U_cases = 0.0892, U_deaths = 0.0900** — roughly double last round's (0.048 / 0.058),
because of the 492 → 414 → 490 → 408 oscillation. **This is a noisy plateau, not a decline.**

Day-of-week-neutral rates at the anchor (per day), with and without the 2026-12-19 day:

| look-back | cases | cases +12-19 | deaths | deaths +12-19 |
|---|---|---|---|---|
| 7 d | 58.28 | 59.85 | 32.14 | 33.52 |
| 14 d | 64.14 | 64.58 | 36.49 | 36.94 |
| 21 d | 62.47 | 62.85 | 36.90 | 37.18 |
| 28 d | 64.42 | 64.64 | 36.60 | 36.83 |
| 35 d | 64.28 | 64.46 | 36.22 | 36.42 |

### 3.2 Is the anchor-week dip real? Three in-repo signals say it is mostly not

The anchor week's 408 confirmed cases are **10 % below** the 14-day rate (64.14/day = 449/week)
and **17 % below** the previous week (490). Three in-repo readings say that most of this is
case-finding, not incidence:

1. **A strike of the North Kivu response providers ran through the anchor week and was lifted
   on 17 December.** INSP attributes the province's contact-follow-up recovery to **72.9 % on
   18 December, "against 67.6 %"**, to "the day after the lifting of the strike of the response
   providers", and reports it at **75.7 % on 19 December**; the **Beni health zone rose
   32 % → 43 % → 55 %** over the same two days, while still carrying 63 % of the province's
   unseen contacts and 1 341 contacts unseen for more than 72 hours. The national rate moved
   **77.8 % → 78.9 %** (20 494 of 25 986). Seven points of control at Beni, Oicha and Mabalako
   remain on strike since 14 December over more than three months of arrears, so the recovery
   is partial.
2. **The prevalent caseload rose while confirmations fell.** The mean number of suspected cases
   in isolation over the anchor week is **1 105**, against **1 042** the week before. A falling
   incidence does not normally come with a rising census of people under isolation.
3. **The two days that follow the strike's lifting are the two largest of the fortnight**:
   73 confirmed cases on 18 December (INSP: "+52.1 %") and 71 on 19 December, against a
   fortnight mean of 57.6.

This is why the level estimator weights move away from the 7-day rate (§4.2), and why
`P_BACKLOG` rises with its arrival moved to the front of the window (§4.5).

### 3.3 Where the cases are — the province split from three measured estimators

`_externals.py`:

| estimator | Nord-Kivu | Ituri | Haut-Uélé | Tshopo | Nord-Ubangi |
|---|---|---|---|---|---|
| (a) ECDC week 2026-12-09…12-15 (436 cases) | 0.610 | 0.358 | 0.0275 | 0.0023 | 0.0023 |
| (b) in-repo INSP laboratory line, anchor-week days 14/16/17 Dec (new-sample + post-mortem positives; NK 116, Ituri 59) | 0.642 | 0.326 | — | — | — |
| (c) previous ECDC week 2026-12-02…12-08 (472 cases) | 0.604 | 0.362 | 0.0291 | 0.0024 | 0.0024 |
| **blend 0.45 / 0.40 / 0.15** | **0.622** | **0.346** | **0.0278** | **0.0023** | **0.0023** |

**North Kivu's lead widens again** and now carries five eighths of national incidence. INSP's
own reading on 18 December: Ituri and North Kivu concentrate **98.6 % of the new cases**, with
Beni, Mutwanga, Bunia, Kalunguta, Rwampara, Butembo, Kyondo and Mabalako accounting for
**82.2 %** of them; Beni's cumulative lethality is **65.4 %**. WHO puts the same split at
"more than 90 % of new infections in Ituri and North Kivu".

Two-week pooled province death:case ratios (ECDC, 2026-12-02 → 12-15): **Ituri 205/327 =
0.627**, **Nord-Kivu 332/551 = 0.6025**, Haut-Uélé 2/12 = 0.167. They have **converged** — last
round they were far enough apart for a shift of incidence towards North Kivu to move the
national ratio; now it cannot (§4.4).

### 3.4 What pulls each way inside the four-week window

**Up.** Mabalako's cases doubled and deaths tripled since the November attacks, with five
confirmed patients and ~1 000 high-risk contacts having fled (WHO DG, 20–21 December); three
petrol-bomb attacks on Beni health facilities on 16 December, the third on the MSF treatment
centre in 40 days; six burial workers attacked in Ituri in the week to 21 December; seven
months of unpaid bonuses in Beni, with points of control still on strike; the Beni general
referral hospital morgue holding **98 bodies against 26 places**; care avoidance measured at
44.7 % in Beni; and the **measured end-of-year mobility surge** (23 December – 4 January).

**Down.** Transmission interrupted in four of the eight affected provinces; Ituri's contact
follow-up measured at **89.1 %** on 16 December (4 151 of 4 658 seen); Haut-Uélé's
point-of-entry report completeness recovered 29 % → 76 % by 19 December; the North Kivu strike
lifted; a national commitment on 21 December to biometric registration and regular pay; WHO
decentralising diagnostics and working through 17 000 community health workers; and the series
itself, whose BMA slope is **−1.4 %/week**.

**Not assessable.** Whether the Mabalako "doubling" is a province-level or a zone-level
statement (no baseline numbers are given); how much of the 2026-12-19 drop in the isolation
census (1 036 → 909) is discharge, death or reporting; and whether the end-of-year mobility
surge, which Flowminder measures as *internal* movement, translates into cross-border movement
at all.

---

## 4. Deliverable 3.1 — Numbers

`_model.py` simulates **400 000 paths of daily reported confirmed cases and deaths** over
2026-12-19 … 2027-01-17, then sums them into the four windows. Cumulative is
`anchor + cumulative sum of the window increments` **on every path**, so the joint distribution
is one object and the quantiles are read off it.

### 4.1 Trend: a BMA on the series, then a mixture with one external anchor

Negative-binomial log-linear fits on the day-of-week-corrected increments over seven look-back
windows (14, 21, 28, 35, 42, 56, 70 days), each slope shrunk toward flat with a prior sd of
0.055/week, weights half equal and half from the common-21-day log-likelihood. The
2026-07-22 national reconciliation (+369 cases / +236 deaths in one day) is excluded.

```
BMA cases  : anchor-only -1.711 %/wk   with 2026-12-19 -1.304 %/wk  -> blended (W_1219=0.75) -1.406 %/wk
BMA deaths : anchor-only -0.720 %/wk   with 2026-12-19 -0.061 %/wk  -> blended              -0.226 %/wk
```

Mixture of three sources per path:

| source | weight | centre (log/week) | sd |
|---|---|---|---|
| BMA on the in-repo series | **0.70** | −0.01416 | 0.0282 × 1.30 |
| epiforecasts BVDOutbreakSize | **0.07** | −0.0105 | 0.095 |
| flat (no trend) | **0.23** | 0.000 | 0.040 |

`W_EPIFORECASTS` is cut **0.10 → 0.07**: the page is still at data of 2026-11-24, now 24 days
before the anchor. `W_FLAT` rises **0.20 → 0.23**: thirteen weekly windows oscillate about a
plateau with a 13-week slope of +0.03 %/week, and every round that trusted a short slope has
been punished (§2.1).

Mixture centre `g_mix` = 0.70(−0.01416) + 0.07(−0.0105) + 0.23(0) = **−0.01065/week**
(−1.06 %/week). Two named one-sided effects are then added per path:

* `P_CONTROL = 0.42`, effect **−0.015/week** — transmission interrupted in four provinces, the
  strike lifted, Ituri follow-up at 89.1 %, a pay commitment, decentralised diagnostics.
* `P_RESURGENCE = 0.56`, effect **+0.015/week** — Mabalako doubling, three arson attacks on the
  Beni ETC, attacks on burial teams, measured care avoidance, points of control still on strike.

`g_central` = −0.01065 + 0.42(−0.015) + 0.56(+0.015) = **−0.00855/week = −0.85 %/week**, an
**Rt proxy of 0.981** at a 15.3-day generation time, and a halving time of 81 weeks — i.e. a
plateau that is, centrally, very slightly declining.

### 4.2 Level

Three day-of-week-neutral estimators, each blended 0.25/0.75 between the anchor-only and the
with-2026-12-19 version:

```
BMA intercept 61.33/day   7-day rate 59.46/day   14-day rate 64.47/day
L0 = 0.35(61.33) + 0.33(59.46) + 0.32(64.47) = 61.72 cases/day  ->  W_now = 432.0 cases/week
```

The 7-day weight is cut **0.40 → 0.33** and the 14-day raised **0.25 → 0.32** for the three
reasons in §3.2. `LEVEL_LOG_SD` is **derived, not typed**: the base 0.055 plus the weighted
spread of the three log-estimators (0.0329) in quadrature = **0.0641** — wider than last
round's 0.060 because the estimators now span 59.5–64.5/day instead of 1.3 %.

The death level is carried entirely by the ratio: `rho0` = the same weighted geometric blend of
`deaths-estimator ÷ cases-estimator` = **0.5732**, so `W_now(deaths)` = 432.0 × 0.5732 =
**247.6/week**.

### 4.3 Simulation

Per path: a growth draw `b`; a level draw `L0 · exp(N(0, 0.0641))`; a daily log-growth path of
`b/7` plus a random walk (sd 0.0075/day), plus a one-off regime step (probability 0.33, size
N(0, 0.085/7) per day from a uniformly drawn change day), plus an ascertainment drift
(mean 0, sd 0.0028/day); a shared daily reporting-activity multiplier (log sd 0.055) applied to
**both** metrics; and negative-binomial observation noise with method-of-moments dispersion
`k_cases = 30.7`, `k_deaths = 47.9`. With probability `P_TRUST_1219 = 0.85` the first simulated
day is replaced by the observed 71 cases / 43 deaths.

### 4.4 Deaths = cases × a mean-reverting death:case ratio

`rho_bar`, the Ornstein–Uhlenbeck target, is a geometric blend of three estimators:

| estimator | value | weight |
|---|---|---|
| realised death:case over the last four anchor-aligned weeks (1 025 ÷ 1 804) | 0.5682 | 0.45 |
| province-mix implied (blended split × two-week province ratios) | 0.5977 | 0.40 |
| 13-week EWMA of the weekly ratios, 6-week half-life | 0.5380 | 0.15 |

`rho_bar` = exp(0.45 ln 0.5682 + 0.40 ln 0.5977 + 0.15 ln 0.5380) = **0.5751**, against
`rho0 = 0.5732` — so the ratio is essentially already at its target and the OU term does almost
nothing. Reversion speed `phi ~ U(0.30, 1.50)` per week.

`RHO_BAR_SD` is computed as √(estimator spread² + implied weekly dispersion²) =
√(0.0364² + 0.0119²) = **0.0383**, and is then **widened to 0.055** because the deaths 90 %
coverage over all scored rounds is 0.881, below nominal. This is the only place where a
calibration finding changes a parameter.

**The drift term is now zero.** `RHO_DRIFT_FROM_MIX` computes the one-week change in the
mix-implied ratio: 0.5977 against 0.5975 = **+0.0004 log/week**, damped by 0.30 to
**+0.0001/week**. Last round the same calculation gave +0.0205/week. The cause is in §3.3:
Ituri 0.627 and Nord-Kivu 0.6025 are now so close that moving incidence between them cannot
move the national ratio.

### 4.5 Reporting-layer events priced into the window

Applied as multipliers on the window sums (identical on both metrics, because they are
notification effects):

| term | probability | size | windows | justification |
|---|---|---|---|---|
| `DISRUPT` | **0.58** (0.62) | loss N(0.050, 0.030) capped 0.18 in `+1`, persisting into `+2` with p = 0.55, 45 % of the loss caught up over the following windows with weights (0.45, 0.35, 0.20) | +1 (+2) | **down**: the Ituri cut-off WHO described on 2026-12-08 as lasting "about two weeks" should end inside this window; Haut-Uélé's point-of-entry completeness recovered 29 % → 76 %; Ituri's contact follow-up 89.1 %. **up**: three petrol bombs in Beni on 16 December; six burial workers attacked in Ituri; 119 of Rungu's 131 contacts displaced by armed exactions; seven months of arrears |
| `HOLIDAY` | **0.45** (0.30) | loss N(0.040, 0.025) capped 0.14 in the windows containing **25 December (+1)** and **1 January (+2)**, 60 % caught up in the next window | +1, +2 | no longer purely judged: Flowminder measures 10.5 % of affected-zone subscribers away daily from 23 December to 4 January against 9.4 % ordinarily, the rise starting ~20 December and ending in the first week of January, plus DRC public holidays and documented arrears |
| `BACKLOG` | **0.28** (0.22) | +N(0.10, 0.05) in one window, arrival weights **(0.40, 0.30, 0.18, 0.12)** | one | the dated catch-up of §3.2: strike lifted 17 December, follow-up 67.6 → 72.9 → 75.7 %, Beni 32 → 43 → 55 %, and the two largest days of the fortnight immediately after |
| `MOBILITY` → transmission (**new**) | **0.45** | ×(1 + N(0.035, 0.025)) capped 0.15 on **cases in +3 and +4**, and at **half size on deaths in +4 only** | +3, +4 | the same Flowminder measurement, carried forward by one mean generation time (15.3 d): extra mixing from ~20 December can only reach *confirmed* cases from the second week of January, and deaths later still |
| `HARMON` (deaths only) | **0.09** | +220 × lognormal(0, 0.35) deaths added to one window, arrival weights (0.30, 0.27, 0.23, 0.20) | one | INSP's data-management pillar is still reconciling the Ituri and Tshopo series with the national base (highlights of 6 and 7 December); **493 Ituri deaths remain on a separate "to be allocated" line**; INSP's own 13 and 16 December annotations show the burial and post-mortem tables not reconciling; ECDC repeats on 2026-12-17 that the data are "under continuous review and harmonisation". Precedents: the 2026-10-29 Ituri block and the 2026-07-22 national reconciliation in the series itself |

Resulting mean reporting multipliers by window: **0.964, 0.988, 1.025, 1.010** — a net
notification *loss* in `+1`/`+2` and a net *gain* in `+3`/`+4` as the catch-up and backlog
arrive. The probability that the harmonisation step has arrived by `+k` is 0.027, 0.052, 0.073,
0.091.

### 4.6 Intervention effects: assessed, not assumed

* **Pharmaceutical: effect set to zero inside the window, and this is an assessment.** There is
  no licensed vaccine or therapeutic for Bundibugyo virus (BMC Infect Dis 2026-07-09; US CDC
  MMWR 2026-06-11). Ervebo is being given to **front-line providers only** (INSP, Ituri, data of
  19 December: cumulative 4 892 vaccinated at Bunia and 683 at Mongbwalu; Haut-Uélé exhausted
  its 10 100 doses at 95 % coverage of 10 602 pre-registered front-line staff and holds **zero
  doses remaining** on 16–19 December), which is a workforce-protection measure, not a
  population-level transmission intervention at the scale of ~1 150 true cases a week. The
  **TUMAINI** trial opened its fifth Ituri site on 19 December and its first North Kivu site at
  Beni on 21 December, with **preliminary efficacy results placed in early 2027** — after the
  `+4` horizon of 2027-01-17. `PHARMA_GROWTH_EFFECT_WK = 0.0`; the sensitivity prices a −2 %/wk
  pharmaceutical effect at **−7.3 %** on the `+4` median, so the assumption is material and is
  stated rather than hidden.
* **Non-pharmaceutical: priced, both ways.** Ring activation, safe burial, contact follow-up,
  points of entry and community engagement all enter through `P_CONTROL`, `P_RESURGENCE` and
  `DISRUPT`, with the measured completion rates of §3.2 and §3.4 behind them. Both WHO and the
  national health ministry now attribute the geographic pattern explicitly to **security
  access** rather than to the intervention mix — on their own account the package works where
  it can be delivered — which is why `P_CONTROL` is non-trivial but does not dominate.
* **CDC CFA Scenario C** (unchanged since 2026-11-02) describes "a very large, sustained
  outbreak with high-intensity transmission in multiple areas" with new cases continuing to
  increase. The series has been flat rather than increasing for thirteen weeks; the central
  −0.85 %/week sits between Scenario B and Scenario C, and the `+4` 90 % band (288–634 cases a
  week) spans both.

### 4.7 Ascertainment inside the window

The forecast is of **reported** confirmed counts, so ascertainment enters only through *changes*
in reporting over the window. `ASCERT_DRIFT_MEAN_DAY = 0.0`: **stable ascertainment is assumed**
in the mean, with a path-level drift of sd 0.0028/day (≈ ±2 % a week, 1 sd) to carry the
uncertainty, plus the explicit reporting-layer events of §4.5. Doubling that sd changes the
`+4` median by 0.0 %.

### 4.8 Result (medians; all nineteen quantiles are in the CSV)

| metric | type | +1 (9 d) | +2 | +3 | +4 |
|---|---|---|---|---|---|
| cases | new | **538** | **418** | **437** | **427** |
| cases | cumulative | **14 104** | **14 524** | **14 964** | **15 392** |
| deaths | new | **312** | **242** | **249** | **246** |
| deaths | cumulative | **7 112** | **7 357** | **7 611** | **7 863** |

Weekly-equivalent new cases (dividing by the day-of-week exposure and multiplying by 7):
**418, 418, 437, 427** against the anchor week's 408 and `W_now` 432. Weekly-equivalent deaths:
**243, 242, 249, 246** against 225 and 247.6. The `+1` median of 538 over 9 days is
71 (the observed 19 December) + 467 over the remaining 8 days = 58.4/day, against the realised
57.6/day over the eight days before the anchor.

Identity: `+1` cumulative = anchor + `+1` new **at every quantile** (13 566 + 447 = 14 013 at
lo90, 13 566 + 538 = 14 104 at the median, 13 566 + 647 = 14 213 at hi90; 6 800 + 257 = 7 057,
6 800 + 312 = 7 112, 6 800 + 391 = 7 191). At `+2…+4` the cumulative quantiles are taken of the
path-wise cumulative sums, so they are **not** the sums of the `new` quantiles — the `+4`
cumulative hi90 of 15 881 is 2 315 above the anchor, while the four `new` hi90s sum to 2 417.

**Interval width.** The 90 % width divided by the median is **0.37, 0.51, 0.64, 0.81** for cases
and **0.43, 0.61, 0.76, 0.94** for deaths. It widens with horizon for three compounding reasons:
the growth uncertainty integrates (a ±0.028 log/week sd on `b` becomes ±0.12 log by the `+4`
centre, 4.29 weeks out), the growth random walk and the regime step accumulate, and the
reporting-layer events multiply. It does **not** widen between `+1` and `+2` as fast as the
bare horizon would suggest, because `+1` is a 9-day window (more counts, less Poisson noise
relative to the mean) — and it is narrower still because 1 of those 9 days is observed with
probability 0.85. Deaths are wider than cases at every horizon because they carry the case
uncertainty **plus** the ratio uncertainty (`RHO_BAR_SD` 0.055 and a drift sd of 0.022/week)
**plus** the harmonisation step.

### 4.9 Independent benchmarks for the `+4` week (`_sensitivity.py`)

| benchmark | cases | deaths |
|---|---|---|
| last week persists | 408 | 225 |
| mean of the last three weeks | 437 | 258 |
| 5-week trend extrapolated | 377 | 223 |
| 8-week trend extrapolated | 373 | 229 |
| 13-week trend extrapolated | 409 | 242 |
| epiforecasts R = 0.985 (30 % CrI centre, data to 2026-11-24) | 396 | 218 |
| epiforecasts R 0.72 … 1.36 (90 % CrI) | 214 … 746 | 118 … 411 |
| **this forecast (median)** | **427** | **246** |
| **this forecast (90 % band)** | **288 … 634** | **159 … 391** |

The median sits between "13-week trend" and "mean of the last three weeks", about 5 % above the
short-trend extrapolations — the gap is the level choice of §4.2 (432/week rather than 408) plus
the +1.6 % mean mobility uplift. The 90 % band contains every benchmark except the extremes of
the epiforecasts R interval, which is itself 24 days stale.

### 4.10 Sensitivity (one judgment call at a time, 120 000 paths each)

Effect on the `+4` new-cases / new-deaths median, largest first:

```
CONTROL_CERTAIN       -8.7% / -8.9%     RESURGE_CERTAIN      +8.7% / +8.5%
RHO_DRIFT_DOWN         0.0% / -7.7%     RHO_DRIFT_UP          0.0% / +7.7%
PHARMA_M2             -7.3% / -7.3%     HARMON_CERTAIN        0.0% / +7.3%
RHO_BAR_EWMA_ONLY      0.0% / -6.1%     LEVEL_ALL_14D        +4.4% / +4.1%
CALIB_POSTBLOCK_C     -4.4% / -4.9%     MOBILITY_CERTAIN     +4.4% / +2.0%
LEVEL_ALL_7D          -3.5% / -4.1%     RHO_BAR_MIX_ONLY      0.0% / +3.7%
NO_RESURGENCE         -3.0% / -3.3%     NO_CONTROL           +2.6% / +2.4%
NO_1219               -2.1% / -2.4%     CALIB_ALLROUNDS_C    +2.1% / +1.6%
BMA_ONLY              -1.4% / -1.6%     DISRUPT_DEEP         +2.3% / +2.0%
NO_MOBILITY           -1.4% / -0.8%     FULL_1219            +0.7% / +0.4%
```
Everything else moves the `+4` median by ≤ 1 %. **No single judgment call moves the central
forecast by as much as 9 %, and the 90 % band is 2.0× the median wide**, so the parameter
choices are second-order to the stated uncertainty.

---

## 5. Deliverable 3.2 — Turning points

### 5.1 Current dynamics, on **new** counts only (never cumulative)

**Cases.** New confirmed cases per week over the last six anchor-aligned weeks: 464, 438, 446,
492, 414, 490, **408**. The day-of-week-neutral daily rate is 58.3 at 7 days, 64.1 at 14, 62.5
at 21 and 64.4 at 28. The BMA slope is **−1.41 %/week**; the 13-week slope is **+0.03 %/week**;
the central growth after the named effects is **−0.85 %/week**, a **doubling time that does not
exist** (halving time 81 weeks) and an **Rt proxy of 0.981** at Tg = 15.3 d. Rt proxies from the
individual look-back slopes run 0.918 (4-week) to 1.001 (13-week). **The regime is a plateau,
with the last week depressed by a strike (§3.2).**

**Deaths.** New confirmed deaths per week: 244, 230, 243, 250, 264, 286, **225**. The neutral
daily rate is 32.1 at 7 days, 36.5 at 14, 36.9 at 21 and 36.6 at 28. The BMA slope is
**−0.23 %/week** (blended); the 13-week slope is **+1.75 %/week**; the 3-week slope is
**−7.68 %/week**, which is the 286 → 225 fall alone. The weekly death:case ratio moved
0.638 → 0.584 → 0.551, still far above the cumulative 0.501. **Deaths are on the same plateau,
with a sharper one-week fall and a ratio that is drifting back towards its blend target.**

Each metric's regime is determined from **its own** series: the bands below are built on the
metric's own realised log sd (`U_cases` 0.0892, `U_deaths` 0.0900) and on its own `W_now`
(432.0 and 247.6 per week).

### 5.2 How the probabilities come out of the Numbers distribution

For each of the 400 000 paths and each horizon `k`, the window's **new** count is converted to a
weekly-equivalent rate (divide by the window's day-of-week exposure, multiply by 7), and
`r = log(rate_k ÷ W_now)` is the **net** change at the end of `+k` against now — the endpoint,
not the extreme touched, so an up-then-down path is classified by where it ends.

```
continued_trend : |r - mu_k| <= b_k
reacceleration  : r > mu_k + b_k  AND  r > theta_k
peak_decline    : r < mu_k - b_k  AND  r < -theta_k
plateau         : everything else   (a net near-zero change that is nonetheless off-trend)
```

`mu_k` is the model's own central log-change at the window centre: `g_central × (weeks from the
anchor-week centre)` for cases, plus the OU ratio path for deaths, plus the mean mobility
uplift where it applies. `b_k = max(0.105 + 0.022k, 0.90 U)` and
`theta_k = max(0.115 + 0.027k, 0.90 U)`; the `U` floor does not bind at any horizon this round
(0.90 × 0.089 = 0.080 against b₁ = 0.127).

In net-level terms (`_bands.py`), for **cases**:

| k | mu_k | `continued_trend` band around now | `peak_decline` needs below | `reacceleration` needs above |
|---|---|---|---|---|
| +1 | −0.0098 | −12.8 % … +12.4 % | −13.2 % (377/wk) | +15.3 % (498/wk) |
| +2 | −0.0195 | −15.5 % … +13.8 % | −15.5 % (365/wk) | +18.4 % (512/wk) |
| +3 | −0.0124 | −16.8 % … +17.2 % | −17.8 % (355/wk) | +21.7 % (526/wk) |
| +4 | −0.0210 | −19.3 % … +18.8 % | −20.0 % (346/wk) | +25.0 % (540/wk) |

The probabilities are then the **path weights falling in each bin** — never a classification of
the median. The resulting median rate ÷ `W_now` is 0.968, 0.967, 1.011, 0.988 for cases and
0.980, 0.977, 1.005, 0.993 for deaths, and `P(rate > now)` is 0.39, 0.41, 0.52, 0.48 and 0.43,
0.45, 0.51, 0.49.

### 5.3 Result

| metric | event | +1 | +2 | +3 | +4 |
|---|---|---|---|---|---|
| cases | continued_trend | 0.73 | 0.67 | 0.64 | 0.60 |
| cases | any_substantial_change | 0.27 | 0.33 | 0.36 | 0.40 |
| cases | plateau | 0.04 | 0.05 | 0.06 | 0.06 |
| cases | peak_decline | 0.17 | 0.19 | 0.13 | 0.18 |
| cases | reacceleration | 0.06 | 0.09 | 0.17 | 0.16 |
| deaths | continued_trend | 0.70 | 0.63 | 0.59 | 0.55 |
| deaths | any_substantial_change | 0.30 | 0.37 | 0.41 | 0.45 |
| deaths | plateau | 0.04 | 0.05 | 0.07 | 0.07 |
| deaths | peak_decline | 0.16 | 0.19 | 0.16 | 0.19 |
| deaths | reacceleration | 0.10 | 0.13 | 0.18 | 0.19 |

Reading:

* `continued_trend` falls with horizon as the predictive distribution widens past a band that
  grows more slowly — the standard shape.
* `peak_decline` exceeds `reacceleration` at `+1` and `+2` and the ordering **reverses at `+3`
  for cases and at `+3`/`+4` for deaths**. That is not a change of epidemiological view: it is
  the two reporting terms of §4.5 acting in opposite directions. The holiday notification gap
  sits in `+1`/`+2` and pushes reported counts down; the backlog catch-up and the mobility
  uplift sit in `+3`/`+4` and push them up. The spec is explicit that the regimes are defined on
  the reported series, so reporting artifacts may change them — here they do, and they are the
  dominant reason the probabilities are **non-monotone** (cases `peak_decline` 0.17 → 0.19 →
  0.13 → 0.18).
* `plateau` is small (0.04–0.07) because it is a residual bin: a path must end **off-trend but
  within ±theta of now**, and with `mu_k` so close to zero the band around the trend already
  covers almost all of that region.
* Deaths carry more `any_substantial_change` than cases at every horizon (0.30/0.37/0.41/0.45
  against 0.27/0.33/0.36/0.40) because the death path carries the ratio uncertainty and the
  harmonisation step on top of the case path. Removing the harmonisation step raises deaths
  `continued_trend` to 0.72/0.64/0.60/0.56 and cuts `reacceleration` to 0.08/0.11/0.16/0.17 —
  so that single term accounts for about 2 points of the deaths/cases gap.

---

## 6. Deliverable 3.3 — Spillover

Neighbour set (DRC's nine land-border neighbours): **Angola, Burundi, Central African Republic,
Republic of the Congo, Rwanda, South Sudan, Tanzania, Uganda, Zambia**. Kenya and Nigeria are
*not* in the set — they had isolated imported cases and no land border with the DRC.

### 6.1 The base rate

The hazard clock starts at **Uganda's last confirmed case, 2026-06-21**, and runs to the anchor:
**180 days = 25.714 event-free weeks**. Two index cases occurred outside the DRC in that
stretch (Kenya, Nigeria), both acquired via Uganda rather than directly from a DRC land border,
so they are counted at 0.3 each: `OBS_EVENTS = 0.60`. With a Gamma(1.2, 9.0) prior on the weekly
ANY hazard,

```
kappa_raw = (1.2 + 0.60) / (9.0 + 25.714) = 0.05185 per week
```

scaled for current incidence by `(anchor week ÷ mean weekly over the stretch)^0.65` =
`(408 ÷ 486.8)^0.65 = 0.8915`, and by `KAPPA_UPLIFT = 1.18`:

```
kappa = 1.18 x 0.05185 x 0.8915 = 0.05455 per week
```

`KAPPA_UPLIFT` rises 1.15 → 1.18. Up: the **only measured movement signal inside the window**
points up (Flowminder, §1.2 — 23 December to 4 January, the window that covers `+1` to `+3`
almost exactly); the destruction of the Medair border screening centre in Morobo county, South
Sudan on 2026-11-23; 2 535 of Haut-Uélé's 89 693 travellers (3 %) passing unscreened on
19 December; seven points of control at Beni, Oicha and Mabalako on strike. Down: 25.7
event-free weeks; Nigeria declared free on 7 December; Kenya's countdown ending 23 December;
screening at 98–99 % of recorded travellers where it is reported. The uplift stays small
because **Flowminder measures internal, not cross-border, movement** — a limitation I record
rather than paper over.

The hazard exposure opens at the **information cutoff**, not at the anchor: 0.714, 1.714, 2.714
and 3.714 weeks for `+1…+4`. Expected number of imports into any neighbour by `+4` is
0.0546 × 3.714 = **0.203**.

### 6.2 Allocation across the nine neighbours

Per path, the province split is drawn from a Dirichlet centred on the **same blended split as
§3.3** (concentration 120), each province's weekly confirmed count is multiplied by a province
under-ascertainment factor, apportioned to the health zones adjoining each neighbour, and
combined as

```
w_i  ∝  pressure_i^0.65 × (movement_i × entry_restriction_i)^0.75 × detection_i × exit_leak_i
lambda_i = kappa × w_i / Σ w
```

Changes this round, each with its in-repo or cited warrant:

* **Ituri → Uganda 0.22 → 0.26** and **Ituri → South Sudan 0.10 → 0.12**: **Ariwara is back in
  the active register with a confirmed case to 2026-12-19** (it had been quiet since
  2026-11-24). Ariwara/Odramacaku is one of the seven measured DRC→Uganda crossings (3 137
  passengers a week) and Aru territory sits on the Ingbokolo/South Sudan axis. Mahagi (last
  2026-12-01), Aru (2026-11-27) and Tchomia (2026-10-29) stay quiet, which caps the rise.
* **North Kivu → Uganda held at 0.64**: Beni, Oicha, Mutwanga, Kyondo, Kalunguta, Vuhovi,
  Mabalako, Katwa and Musienene are all active to 2026-12-19, Butembo and Masereka to 12-18.
* **Haut-Uélé → South Sudan held at 0.34**: Watsa active to 2026-12-18, Isiro to 12-12.
* **`PROV_UNDERASC["North Kivu"]` 1.15 → 1.20** (arson at the Beni ETC, measured care
  avoidance, 1 000 contacts fled Mabalako); **Haut-Uélé 1.70 → 1.55** (point-of-entry
  completeness 29 % → 76 %); **Tshopo 1.90 → 2.00** (11 suspected cases unisolated in Kabondo
  as of 18 December; more than twenty community deaths in one Makiso health area on
  14 December); Ituri held at 1.15.
* **`DETECTION["South Sudan"]` 0.35 → 0.32**: the Medair border Ebola screening centre at
  Aboroto was burned down on 2026-11-23. Lower detection lowers the probability of an imported
  case being *officially confirmed and reported* there, which is what the event asks for.
* **`PROV_MIN_WEEKLY["Nord-Ubangi"]` 2.0 → 1.5**: ECDC's 2026-12-15 table moves the province
  from 10 to 11 cumulative confirmed cases — its first new confirmation in four weeks — but the
  in-repo register still carries its last health-zone confirmation at 2026-11-10 and lists the
  province as *silent*.

Resulting share of the total hazard: **Uganda 77.2 %**, Rwanda 10.8 %, South Sudan 3.9 %,
Central African Republic 2.5 %, Burundi 1.9 %, Republic of the Congo 1.5 %, Tanzania 0.9 %,
Zambia 0.8 %, Angola 0.6 %.

### 6.3 Local transmission

`local_transmission` requires an import, then onward transmission, then confirmation inside the
window. `P_onward` is anchored on **Uganda's own 15 imported / 5 local split** in this outbreak
(5 ÷ 20 ≈ 0.25, raised to 0.30 for Uganda because the DRC-facing districts now face a far
larger and nearer epidemic, and set higher where preparedness is weaker: South Sudan 0.40, CAR
0.38, Republic of the Congo 0.32, Burundi 0.27, Rwanda 0.26, Tanzania 0.22, Zambia 0.20,
Angola 0.20). Confirmation of an onward case within m weeks of the import:
`CONFIRM_BY_LAG = [0.03, 0.20, 0.50, 0.72]` — an onward case cannot plausibly be confirmed in
the same week as the import (one incubation plus one testing cycle), which is why
`local_transmission` at `+1` sits at the 0.001 floor everywhere.

### 6.4 ANY_NEIGHBOUR and the dependence assumption

A single lognormal factor `zeta` with **log sd 0.45** multiplies every neighbour's hazard on a
path. This is a stated, positive-dependence assumption: the dominant unknowns — the true DRC
incidence near the borders, the real intensity of informal crossing, regional detection capacity
— move all nine the same way. `ANY` is then computed path-wise as
`1 − Π exp(−lambda_i ζ w_k)` and averaged, and is finally clipped on the **rounded** values to
`max_i p_i ≤ ANY ≤ min(1, Σ_i p_i)`. Both bounds hold with room: for imports at `+4`,
0.143 ≤ **0.180** ≤ 0.190.

### 6.5 Result and the drivers I could not assess

| neighbour | imported_case +1 … +4 | local_transmission +1 … +4 |
|---|---|---|
| Uganda | 0.030 0.069 0.107 0.143 | 0.001 0.002 0.007 0.015 |
| Rwanda | 0.004 0.010 0.016 0.022 | 0.001 0.001 0.001 0.002 |
| South Sudan | 0.002 0.004 0.006 0.008 | 0.001 0.001 0.001 0.001 |
| Central African Republic | 0.001 0.002 0.004 0.005 | 0.001 0.001 0.001 0.001 |
| Burundi | 0.001 0.002 0.003 0.004 | 0.001 0.001 0.001 0.001 |
| Republic of the Congo | 0.001 0.001 0.002 0.003 | 0.001 0.001 0.001 0.001 |
| Tanzania | 0.001 0.001 0.001 0.002 | 0.001 0.001 0.001 0.001 |
| Zambia | 0.001 0.001 0.001 0.002 | 0.001 0.001 0.001 0.001 |
| Angola | 0.001 0.001 0.001 0.001 | 0.001 0.001 0.001 0.001 |
| **ANY_NEIGHBOUR** | **0.038 0.088 0.136 0.180** | **0.001 0.003 0.009 0.019** |

**Drivers I could not assess.** (i) Informal crossing volumes — the mobility file measures only
*official* point-of-entry passengers, and the Flowminder brief measures only *internal*
movement, so the quantity that actually matters for importation is unmeasured in every source
available here. (ii) Whether neighbours' surveillance would confirm and publish an imported case
within days or weeks; `DETECTION` is a judged parameter per country. (iii) Any neighbour's
genomic confirmation capacity for a non-Zaire ebolavirus — deliberately out of scope under §1.3.
(iv) The IRC Emergency Watchlist's Congo-River-corridor concern runs from Tshopo towards
**Kinshasa**, which is internal to the DRC and therefore outside this deliverable entirely.

---

## 7. Deliverable 3.4 — Underreporting (present-state nowcast at the anchor 2026-12-18)

One reporting-rate distribution per metric, reported as three monotone transforms. No horizons.

### 7.1 Deaths: community-death arithmetic, with the excess-mortality floor

```
r_D = f_f · q_f + (1 - f_f) · q_c
```
`f_f` = the **true** share of deaths that occur in care; `q_f` = P(a death in care is confirmed);
`q_c` = P(a community death is confirmed).

**The datum.** INSP publishes a community/total split of confirmed deaths every day. For the
seven days of the anchor week: 14/23, 29/36, 26/43, 19/32, 20/31, 14/26, 22/33 =
**144 of 224 = 0.643** (INSP's own daily totals sum to 224 against the series' 225 over the same
window — a one-death discrepancy on 13 December). Last round the same calculation gave 0.590.

**How the rise is attributed.** Mechanically, a higher community share of *reported* deaths can
mean either that more deaths happen in the community (`f_f` down) or that community deaths are
being found better (`q_c` up). This round the evidence points mostly at the first:

* IRC household survey of 334 Beni households, fieldwork 18–26 November, published 16 December:
  **44.7 %** had delayed or avoided care out of fear of Ebola; only **14.4 %** would call the
  alert line; clinic attendance reported "almost halved" in six months.
* Three petrol-bomb attacks on Beni health facilities on 16 December, two on the MSF Ebola
  treatment centre — the third time in 40 days.
* The Mandima chief medical officer, 14 December: **more than 300 of the zone's 511 deaths**
  (59 %) occurred in the community.
* WHO's Director-General to the UN Security Council, 9 December: **six in ten** Ebola deaths
  occur outside treatment centres.
* The health zones INSP names as carrying each day's community deaths are **Beni, Mutwanga and
  Mangala** — the same zones carrying the incidence.

So `FF_MEAN` falls **0.200 → 0.185** (sd 0.045, truncated to 0.07–0.35) and `QC_MEAN` is nudged
only **0.375 → 0.385** with its sd **widened 0.150 → 0.155**. The widening carries the genuine
ambiguity: the ascertainment channel is visibly working *under strain* — the Beni general
referral hospital morgue holds **98 bodies against 26 places** (21 December) and post-mortem
sampling continues at scale (North Kivu 80, 54 and 59 death/follow-up samples on 16, 17 and
19 December; Ituri 60, 69 and 61) — while the Beni safe-burial pillar struck on 14 December over
seven months of arrears, six burial workers were attacked in Ituri in the week to 21 December,
and Bas-Uélé completed **no** safe and dignified burial on any day of 15–19 December.
`QF_MEAN = 0.930` (sd 0.040) is held.

**The floor.** Reuters' satellite-cemetery excess-mortality read at Bunia (official Ebola toll
707 against > 1 000 excess deaths in early November) is applied as a **soft one-sided floor** at
`r_D ≥ 0.36`, softness 0.050, weight 0.35 — weighted down because excess deaths include indirect
mortality and because Bunia is the best-covered zone in the country, not the nation.

### 7.2 Cases: CFR triangulation, then the direct statements

```
r_C = r_D × CFR_true ÷ CFR_reported_eventual
```
`CFR_reported_eventual` is `deaths(anchor) ÷ cases(anchor − L)` over a lag grid L = 8…16 days:
**0.519 … 0.542, median 0.530** (the crude cumulative CFR is 6 800 ÷ 13 566 = **0.501**, and the
resolved-case CFR is 6 800 ÷ (6 800 + 3 815) = **0.641**). `CFR_true` has a prior of
**N(0.395, 0.072)** truncated to 0.25–0.58, from the EClinicalMedicine meta-analysis
(32.8 %, CI 25.8–40.2), the BMC scoping review's 25–51 % and the modelled IFR of 0.46.

Likelihoods on `r_C`:

| constraint | form | weight |
|---|---|---|
| Africa CDC "30–40 % of cases detected"; AP "about a third" | N(0.333, 0.080) | 1.00 |
| WHO "two to four times official figures" | soft box [0.25, 0.50], softness 0.055 | 0.55 |
| epiforecasts 90 % CrI (12 021 confirmed against 17 228–36 013 infections) | soft box [0.334, 0.698], softness 0.070 | **0.35** (0.42) |
| Imperial College/INRB 46 % (45–48 %) of infections, data to 2026-11-08 | soft box [0.45, 0.48], softness 0.065 | **0.18** (0.22) |
| **new:** IRC Beni care-avoidance read, in a province now carrying 62 % of incidence | soft one-sided ceiling [0, 0.42], softness 0.060 | **0.25** |

The two external-model weights are cut again for age (epiforecasts 24 days stale, Imperial six
weeks). The new ceiling is deliberately weak — the sample is purposive, unweighted and
city-specific — and the sensitivity confirms it is close to inert (`NO_BOX_E` moves the case
median 0.360 → 0.361).

Effective sample size of the weighted posterior: **164 788 of 400 000**.

### 7.3 Result

| metric | quantity | lo90 | median | hi90 |
|---|---|---|---|---|
| cases | reporting_rate | 0.274 | **0.361** | 0.453 |
| cases | underreporting_rate | 0.547 | **0.639** | 0.726 |
| cases | underreporting_factor | 2.21 | **2.77** | 3.64 |
| deaths | reporting_rate | 0.374 | **0.494** | 0.629 |
| deaths | underreporting_rate | 0.371 | **0.506** | 0.626 |
| deaths | underreporting_factor | 1.59 | **2.02** | 2.67 |

The three quantities are exact monotone transforms of one distribution:
`underreporting_rate[i] = 1 − reporting_rate[18−i]` and
`underreporting_factor[i] = 1 ÷ reporting_rate[18−i]`, so the bounds swap sides
(`underreporting_rate` lo90 = 1 − `reporting_rate` hi90 = 1 − 0.453 = 0.547 ✓;
`underreporting_factor` lo90 = 1 ÷ 0.453 = 2.21 ✓). The validator checks all 38 transforms.

Posterior medians: `f_f` 0.188, `q_c` 0.392, `q_f` 0.930, `CFR_true` 0.389, model community
share 0.646 (against the datum 0.643). Implied true cumulative at the anchor:
**13 566 ÷ 0.361 ≈ 37 600 cases** and **6 800 ÷ 0.494 ≈ 13 760 deaths**, an implied true CFR of
**0.366** — consistent with the `CFR_true` prior, as it must be by construction.

Against last round (0.360 / 0.487) the nowcast is **essentially unchanged**. That is the result
of two offsetting moves, both documented: `f_f` falling pushes `r_D` down, while the
community-share datum rising and the case-side boxes pull it back up.

### 7.4 Signals I could not assess

* **No serological survey, no capture–recapture study and no death-registration comparison
  exists for this outbreak**, so none of these numbers can be validated directly.
* **The community-death share is itself a contested quantity.** `other_findings_summary.json`
  flags, unresolved, that AP (15 November) put "about one-third" of deaths in the community
  while Africa CDC and MSF put it above 60 %. The `_ur_sensitivity.py` run shows what the AP
  figure would do: `r_C` 0.306, `r_D` 0.372 — the single largest sensitivity in the whole
  nowcast. I use the INSP daily splits because they are in-repo, dated, daily and
  nationally-defined, but the discrepancy is real and unresolved.
* **Suspected cases never tested** cannot be counted: the suspected-case series in the repo stops
  at 2026-08-04, so the denominator of "tested ÷ suspected" is not available at the anchor.
* **Contact-follow-up gaps** enter only qualitatively: the national denominator moves by
  thousands of contacts from one day to the next (25 055 → 26 575 → 25 986 over 17–19 December),
  so the follow-up rate cannot be used as a quantitative ascertainment estimator.
* **Province-level heterogeneity is not propagated.** A single national reporting rate is
  reported, although Bas-Uélé ("no health zone reaches 50 % of the alerts expected of it",
  17 December) and Tshopo (11 unisolated suspected cases in Kabondo) are plainly worse than
  Bunia. With 98.6 % of new cases in Ituri and North Kivu this matters less than it would have
  in October, but it is a real simplification.

---

## 8. Deliverable 3.5 — Late reporting (cohort week 2026-12-14 → 2026-12-20)

The cohort is the cases (by symptom onset) and deaths (by date of death) in the seven days
ending `current_week_ending` = 2026-12-20 **that will eventually be reported as confirmed**.
Never-reported cases and deaths are 3.4's business, not this one's. Note that the cohort week
ends **two days after the anchor**, because the anchor is a Friday and `current_week_ending` is
the preceding Sunday + 7.

### 8.1 Delay model

A gamma mixture per metric, with each component's mean multiplied by a path-level
lognormal(−½σ², σ), σ = 0.30, carrying between-province dispersion:

**Cases** — four components:

| component | share | mean (days) | why |
|---|---|---|---|
| fast (already a listed contact or in isolation) | 0.175 ± 0.06 | 4.5 | Ituri's contact follow-up measured at **89.1 %** on 16 December (4 151 of 4 658) is the best Ituri read of the outbreak, but 422 of the 507 unseen are in Mandima and 260 of those are displaced; Africa CDC still puts > 80 % of new cases outside known contact lists; ~1 000 high-risk contacts fled Mabalako. **Held.** |
| mid (ordinary presentation → laboratory) | remainder | **8.6** (8.5) | the laboratory leg is sound where the cases are, but Haut-Uélé still reports only **3 of 13 laboratories (23.1 %)** on 19 December with a sample table that does not reconcile (62 samples against 55 positives), and its provincial health chief asked on 14 December for round-the-clock laboratory staffing because night-arriving samples wait hours |
| slow (first found at or after death) | **0.29** (0.27) | 15.0 | the post-mortem-versus-living positivity gap widened again over the cohort week: North Kivu **26 % on 80 death samples against 8 % on 245 new samples** (16 Dec), 26 % vs 19 % (17 Dec), 26 % vs 18 % (18 Dec); and the community share of confirmed deaths rose to 0.643 |
| reconciliation | 0.05 ± 0.025 | 26.0 | the harmonisation of the Ituri and Tshopo series |

**Deaths** — three components:

| component | share | mean (days) | why |
|---|---|---|---|
| fast (death inside a treatment centre) | **0.355** (0.38) | 1.5 | deaths inside treatment centres were **80 of the 224** confirmed deaths INSP splits over 12–18 December = **35.7 %**, against 41.0 % a week earlier — the same measured datum that moves `f_f` in §7.1 |
| slow (community death → alert → burial → swab) | remainder | **6.3** (5.9) | the burial queue lengthened: the Beni morgue holds 98 bodies against 26 places with community leaders urging families to stop delaying burials (21 December); the Beni safe-burial pillar struck on 14 December; six burial workers attacked in Ituri; Bas-Uélé completed no safe burial on any day of 15–19 December |
| reconciliation | 0.06 ± 0.03 | 26.0 | as above |

**End-of-year delay inflation (new).** With probability **0.45** — the *same* probability as the
Numbers model's `P_HOLIDAY`, by construction — every component mean is inflated by
N(0.12, 0.07) truncated to [0, 0.40]. The cohort's reports arrive in the weeks containing
25 December (`+1`) and 1 January (`+2`), exactly when Flowminder measures the population of the
affected zones at its most dispersed.

60 000 scenarios are drawn. On **each** scenario the onsets are spread uniformly over the seven
cohort days and the identities hold **exactly**:
`unreported_this_week = Σ_k late_report_+k + still_unreported_+4` and
`still_unreported_+k = unreported_this_week − Σ_{j≤k} late_report_+j`. The maximum path-wise
residual is **4.4 × 10⁻¹⁶** for cases and **3.8 × 10⁻¹⁶** for deaths. Quantiles are then taken
*of the scenarios*, so the identities hold only approximately for the medians (the gap is
**0.008** for cases and **0.016** for deaths); at every quantile level `still_unreported` is
non-increasing in k and ≤ `unreported_this_week`, which the validator checks.

### 8.2 Result (medians; 90 % intervals in brackets)

| metric | quantity | 0 | +1 | +2 | +3 | +4 |
|---|---|---|---|---|---|---|
| cases | unreported_this_week | **0.877** [0.779, 0.941] | | | | |
| cases | late_report_fraction | | **0.456** [0.302, 0.565] | **0.250** [0.139, 0.332] | **0.091** [0.040, 0.173] | **0.039** [0.012, 0.081] |
| cases | still_unreported_fraction | | **0.418** [0.240, 0.624] | **0.168** [0.066, 0.331] | **0.072** [0.020, 0.185] | **0.033** [0.007, 0.107] |
| deaths | unreported_this_week | **0.611** [0.478, 0.735] | | | | |
| deaths | late_report_fraction | | **0.447** [0.353, 0.518] | **0.099** [0.025, 0.208] | **0.022** [0.006, 0.075] | **0.011** [0.003, 0.026] |
| deaths | still_unreported_fraction | | **0.150** [0.055, 0.332] | **0.054** [0.015, 0.130] | **0.029** [0.005, 0.072] | **0.017** [0.002, 0.052] |

Median mean delay: **10.9 days for cases, 5.9 days for deaths**.

### 8.3 Reading

Only **12.3 %** of the cohort's eventually-reported cases, and **38.9 %** of its eventually-
reported deaths, are in the books by 2026-12-20. Both figures are worse than last round (13.7 %
and 43.4 %), for three measured reasons: the slow (post-mortem) case share rose, the deaths fast
(in-facility) share fell with the measured facility share of deaths, and the end-of-year delay
inflation applies to every component with probability 0.45.

Deaths are much faster than cases because more than a third of them occur inside a treatment
centre where the patient is already confirmed, so the "delay" is a day or two of notification;
the rest run through the alert → burial → post-mortem-sampling chain, which is now measurably
queued. By `+4`, **96.7 %** of the cohort's eventually-reported cases and **98.3 %** of its
eventually-reported deaths have arrived; the residual 3.3 % and 1.7 % is the retrospective
reconciliation tail.

---

## 9. Cross-deliverable coherence (Step 4) — `_coherence.py`

### 9.1 Numbers ↔ turning points

They are the **same 400 000 paths**. §5.2 shows the classification: each path's window count is
converted to a weekly-equivalent rate and binned; the probabilities are path weights. Nothing is
classified from the median. Two consistency reads:

* The Numbers' median weekly-equivalent rate ÷ `W_now` is 0.968, 0.967, 1.011, 0.988 for cases —
  all inside the `continued_trend` band (−12.8 %…+12.4 % at `+1`, widening to −19.3 %…+18.8 % at
  `+4`), which is why `continued_trend` is the modal event at every horizon for both metrics.
* The non-monotonicity of `peak_decline` and `reacceleration` is the **same** holiday /
  backlog / mobility structure that produces the Numbers' mean reporting multipliers of
  0.964, 0.988, 1.025, 1.010 and the `+2` dip in the median (418 against 437 at `+3`). One
  mechanism, two deliverables.

### 9.2 Numbers ↔ underreporting

3.1 forecasts **reported** counts, so ascertainment enters it only through *changes* in
reporting over the window. §4.7: **stable ascertainment is assumed in the mean**
(`ASCERT_DRIFT_MEAN_DAY = 0`), with a path-level drift sd of 0.0028/day and the explicit
reporting events of §4.5 carrying the uncertainty.

Under that assumption, 3.4's rates map the forecast onto true counts:

| | reported | ÷ reporting rate | implied true | implied true CFR |
|---|---|---|---|---|
| anchor cases | 13 566 | 0.361 | ≈ **37 600** | |
| anchor deaths | 6 800 | 0.494 | ≈ **13 760** | **0.366** |
| `+4` cumulative cases (median) | 15 392 | 0.361 | ≈ **42 700** | |
| `+4` cumulative deaths (median) | 7 863 | 0.494 | ≈ **15 910** | **0.373** |

The implied true CFR is stable at 0.366 → 0.373 across the window and sits inside the
`CFR_true` prior (0.389 posterior median, 0.25–0.58 support) — the two deliverables do not
contradict each other on the true severity.

**Keeping the reported death-to-case relationship consistent with the different ascertainment of
cases and deaths.** The forecast's reported *cumulative* CFR rises 0.501 → 0.504 → 0.507 →
0.509 → 0.511, because the forecast weekly ratio (~0.575) is above the historical average. The
forecast's reported *weekly* death:case of **0.580** at `+1` implies, after adjusting for the
~12-day death lag at the central growth (factor 1.015), a **current-week** `r_D ÷ r_C` of
**1.469**, against the **cumulative** 1.371 that 3.4 reports. That gap is not an inconsistency:
3.4's rates are cumulative-to-anchor, while 3.1's windows are current flows, and the gap says
that **case ascertainment has deteriorated relative to death ascertainment in the recent
weeks** — which is exactly what the community-death share rising to 0.643 (§7.1) and the
measured care avoidance say. It is recorded here as the model's own statement, not hidden.

### 9.3 Late reporting ↔ underreporting

The two partition the missing reports: 3.4 covers reports that **never** arrive, 3.5 the delay
among reports that **do**. The implied share of the cohort's **true** cases and deaths reported
by `+k` is `reporting_rate × (1 − still_unreported_+k)`:

| metric | +1 | +2 | +3 | +4 | ceiling (all-time rate) |
|---|---|---|---|---|---|
| cases | 0.210 | 0.300 | 0.335 | **0.349** | 0.361 |
| deaths | 0.420 | 0.467 | 0.480 | **0.486** | 0.494 |

Both series are increasing, both stay strictly below the all-time rate, and both converge to
96.7 % / 98.3 % of it by `+4` — the residual being the reconciliation tail. The `+1` case value
of 0.210 says that of 100 true cases with onset in 14–20 December, about 21 will be confirmed
and in the books by 27 December, about 36 ever, and 64 never. For deaths the same statement is
42 by 27 December and 49 ever. Those are harsh but plausible numbers for an outbreak in which
64 % of confirmed deaths occur outside care and 44.7 % of surveyed households report avoiding
care.

### 9.4 Late reporting ↔ numbers

Late reports arriving inside the horizon windows are part of 3.1's reported counts, and the two
use **one** end-of-year probability: `P_HOLIDAY` = `P_HOLIDAY_DELAY` = **0.45** (checked by the
validator). The magnitudes are consistent too. In a steady state the reported weekly flow equals
true incidence × reporting rate whatever the delay distribution, so 3.1's `+1`
weekly-equivalent of **418 cases** and 3.4's rate of 0.361 pin a true weekly incidence of
≈ **1 160 cases**; for deaths, 243 ÷ 0.494 ≈ **491**, against `CFR_true` × true cases =
0.389 × 1 160 ≈ **451** — the 9 % gap being the death lag plus the current-week ascertainment
gap of §9.2. On the same identity, the 14–20 December cohort's eventual reported total is about
one week of flow, of which **45.6 %** arrives in the week ending 27 December: ≈ **190 cases**
and ≈ **108 deaths**, i.e. **36 %** and **35 %** of the `+1` window's median counts. The `+1`
window is therefore roughly one third backfill of the previous cohort and two thirds current —
which is the quantitative form of the statement in §3.2 that the anchor-week dip should not be
extrapolated.

### 9.5 Spillover ↔ the rest

* **Same anchor, same anchor week.** 3.3's incidence scaling uses the anchor week's 408
  confirmed cases — the identical number that sets `W_now` in 3.1/3.2 (validator check).
* **Same hotspot read.** 3.3's Dirichlet centres are the blended province split of §3.3, the
  very same object that produces `rho_mix = 0.5977` for the Numbers' `rho_bar` (validator
  checks the two are bit-identical).
* **How the DRC trajectory enters each neighbour.** Each neighbour's hazard is
  `pressure^0.65 × …`, where `pressure` is that neighbour's border health zones' share of the
  anchor week's confirmed cases, inflated by province under-ascertainment. So the 3.1 forecast
  of a flat-to-slightly-declining national count, concentrated in North Kivu (62 %) with
  Uganda-facing zones all active to 2026-12-19, is exactly what gives Uganda 77 % of the hazard
  and a `+4` import probability of 0.143, while Ituri's quiet Uganda-facing zones (Mahagi,
  Aru, Tchomia) are what keeps that number from being higher. Ariwara's reactivation on
  2026-12-19 is the single border-geography change of the round and it raises both the Uganda
  and the South Sudan shares.
* **Same turning-point read.** The `reacceleration` mass at `+3`/`+4` and the `KAPPA_UPLIFT`
  rise to 1.18 come from the **same** Flowminder measurement; a round that priced an end-of-year
  surge into the national trajectory but not into the border hazard would be internally
  inconsistent.
* **A small but real tension, recorded.** 3.3's hazard scales with *reported* incidence
  (408/week), while 3.4 says only 36 % of cases are reported. The under-ascertainment
  multipliers (`PROV_UNDERASC` 1.15–2.80) carry part of that gap, and the sub-linear exponent
  (0.65) absorbs the rest into the empirical base rate, which was itself estimated on reported
  counts over the event-free stretch. The two are therefore consistent *in levels* by
  construction, but the elasticity of importation to true (rather than reported) incidence is
  not identified by anything in the record.

---

## 10. What changed this round, and why

1. **The 2026-12-19 day is used** (71 cases, 43 deaths), doubly corroborated inside the repo,
   with two named weights and a sensitivity bracket of −2.1 % / +0.7 % on the `+4` median.
2. **The anchor-week dip is read as mostly a strike artifact** — North Kivu's providers struck
   through the week and the strike was lifted on 17 December, with follow-up recovering
   67.6 → 72.9 → 75.7 % and the two largest days of the fortnight immediately after — so the
   level weights move off the 7-day rate and `P_BACKLOG` rises to 0.28 with front-loaded arrival.
3. **The end-of-year window is priced twice, in opposite directions**: a notification gap in
   `+1`/`+2` (`P_HOLIDAY` 0.45, now measured rather than judged) and a transmission uplift in
   `+3`/`+4` (`P_MOBILITY` 0.45, new). This is the main reason the turning-point probabilities
   are non-monotone.
4. **The province-mix drift on the death:case ratio is measured at zero** and the term that
   raised the deaths forecast for three rounds is retired.
5. **`f_f` falls to 0.185 in the underreporting model**, attributing the community-death-share
   rise to where people die rather than to better ascertainment, which keeps the death reporting
   rate almost flat (0.487 → 0.494) despite a datum that would otherwise have pushed it up.
6. **Spillover geography**: Ariwara reactivated (Ituri→Uganda 0.22→0.26, →South Sudan
   0.10→0.12); South Sudan's detection cut on the destruction of a border screening centre;
   North Kivu's under-ascertainment raised and Haut-Uélé's cut on measured completeness.
7. **Late reporting slows on both metrics** (cases `unreported_this_week` 0.863 → 0.877, deaths
   0.566 → 0.611) on three measured inputs: the facility share of deaths, the post-mortem
   positivity gap and the end-of-year delay inflation.

---

## 11. Self-check (`_validate.py`, run on the written CSVs)

**985 checks passed, 0 failed.** They cover:

* **Headers** — all five match the specification exactly, column for column.
* **Row counts** — 16 / 40 / 80 / 6 / 18.
* **Interval ordering** — `lo90 ≤ lo80 ≤ … ≤ median ≤ … ≤ hi90` on every one of the
  16 + 6 + 18 = 40 quantile rows; non-negative integers in Numbers; fractions in [0, 1] in
  3.4/3.5; probabilities in [0, 1] in 3.2/3.3.
* **Numbers** — cumulative ≥ anchor and non-decreasing across horizons at every quantile;
  `+1` cumulative = anchor + `+1` new at **all nineteen** levels for both metrics.
* **Turning points** — `continued_trend + any_substantial_change = 1` and
  `any_substantial_change = plateau + peak_decline + reacceleration`, exactly, at all eight
  metric × horizon cells, after 2-dp rounding is repaired on the largest change bin.
* **Spillover** — the neighbour set is exactly the nine land-border neighbours plus
  `ANY_NEIGHBOUR` and never includes DRC; non-decreasing in k; `local ≤ imported` at every cell;
  `max_i p_i ≤ ANY ≤ min(1, Σ_i p_i)` on the **rounded** values at all eight event × horizon
  cells; 3 decimal places.
* **Underreporting** — `reporting_rate ∈ (0, 1]`; `underreporting_rate[i] = 1 − reporting_rate[18−i]`
  and `underreporting_factor[i] = 1 ÷ reporting_rate[18−i]` at all 19 levels × 2 metrics;
  rates to 3 dp, factor to 2 dp.
* **Late reporting** — `still_unreported` non-increasing in k and ≤ `unreported_this_week` at
  every quantile level; horizon 0 only for `unreported_this_week`; `horizon_week_ending` equals
  the matching `horizon_date`; the path-wise identities exact to 4 × 10⁻¹⁶.
* **Shared frame** — `(forecast_date, anchor_date)` is the single pair (2026-12-22, 2026-12-18)
  across all five CSVs, and `days_from_anchor` / `horizon_date` are identical in the three CSVs
  that carry them.
* **Step-4 relationships** — stable ascertainment assumed; `r_D ÷ r_C` equals
  `CFR_rep ÷ CFR_true` to within 0.02; spillover uses the Numbers' anchor-week count and the
  same blended province split; the Numbers' `rho_mix` and its drift are the externals' values;
  every ECDC snapshot reproduces the in-repo national series; the cohort bridge stays below the
  all-time rate at every horizon; `P_HOLIDAY` is shared between 3.1 and 3.5; the
  community-share datum used in 3.4 and the deaths fast share used in 3.5 are the same measured
  anchor-week split, which reconciles with the series to within one death.
