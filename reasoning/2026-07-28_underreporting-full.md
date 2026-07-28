# Underreporting (ascertainment) nowcast — 2026 Bundibugyo virus disease outbreak

**forecast_date:** 2026-07-28 (run context)
**Output CSV:** `forecasts/underreporting/2026-07-28_full.csv` (12 rows = 2 countries x 2 metrics x 3 quantities)
**Estimand:** `reporting_rate` = reported confirmed count at `anchor_date` divided by the true
cumulative number of events with onset (cases) / occurrence (deaths) on or before that date.
This is a **present-state nowcast of the permanent undercount**, not a +1..+4-week forecast of
counts and not a backfill estimate. No `horizon` column.

**Case definition of the target.** "Cases" = symptomatic BDBV disease meeting the national case
definition. Asymptomatic/paucisymptomatic infection is **excluded** from the denominator
(benchmarks vary wildly: 27.1%, 95% CI 14.5–39.6% asymptomatic in Dean et al., *Clin Infect Dis*
2016 vs 3.3% of asymptomatic contacts seropositive in Glynn et al., *Lancet Infect Dis* 2019),
and it is outside what surveillance is trying to count. "Deaths" = deaths in BDBV cases.
"Reported" = the **laboratory-confirmed** count only, which is what the repo series carries;
probable cases/deaths (epi-linked unswabbed deaths) are therefore part of the *true* total but
not of the *reported* total, which is a real and quantified part of the death gap below.

---

## 1. Countries in and out

| Country | Status in repo | In estimate? | Why |
|---|---|---|---|
| **DR Congo** | `status: active`, 5 provinces (Ituri, North Kivu, Haut-Uélé, Tshopo, South Kivu-ended) | **Yes** | Sustained community transmission, epicentre |
| **Uganda** | `status: silent`; 20 confirmed (15 imported + 5 local secondary), last confirmed case 2026-06-21 | **Yes** | Documented **local secondary transmission chain** (5 cases incl. health workers and a driver), so not a "single imported case". Last patient discharged 16 Jul 2026, 42-day countdown to ~27 Aug; contact lists closed 13 Jul. Estimate applies to cumulative ascertainment of that closed chain plus ongoing importation exposure. |
| France | `status: silent`; 1 imported case, an ALIMA intensivist symptomatic on a flight, notified 24 Jun 2026 | **No** | Single imported/recovered case, explicitly excluded per brief |
| Germany | 1 medevac (US humanitarian worker, Frankfurt high-isolation unit) | **No** | Single medevac-only case, explicitly excluded per brief |

Sources: `data/spread-summaries/spread_summary.json` (country/status/first–last case date rows),
`data/web_research/effectiveness_summary.json` (topic: containment of the Ugandan transmission chain).

## 2. Anchors and reported counts (all in-repo)

| Country | `anchor_date` | Confirmed cases | Confirmed deaths | Recovered | Source |
|---|---|---|---|---|---|
| DRC | **2026-07-25** | **3,200** | **1,405** | 571 | `data/processed/DRC_numerical_data_daily.csv` (last row); metadata records INSP SitRep **n°72, 25-07-2026**, `insp.cd/sitrep-n072-mvb_25-07-2026/` |
| Uganda | **2026-07-21** | **20** | **2** | 18 | `data/processed/uganda/numerical_data_uganda_numerical_values.csv`; metadata `dashboard_as_of_date: 2026-07-21` |

Per-country anchors are used because the two national reporting streams have different as-of dates;
DRC is 3 days and Uganda 7 days behind `forecast_date`. Derived quantities at the DRC anchor:
crude confirmed CFR = 1405/3200 = **0.4391**; resolved-case CFR = 1405/(1405+571) = **0.7110**;
share of confirmed cases with a known outcome = 1976/3200 = **0.618**.

Uganda anchor detail (same file): 831 contacts listed and **all completed 21-day follow-up**,
0 active; 604 total alerts with 594 verified (**98.3%**); **2,482 persons tested** (cumulative
positivity 20/2,482 = **0.81%**); 5,465 travellers screened; 2,105 inbound / 1,714 outbound travellers.

Reconciliation rule applied: where WHO/INSP/Africa CDC and news aggregators disagree on the same
date, the WHO or national-MoH figure is used. The 22 Jul 2026 INSP harmonisation (cases 2,536 ->
2,905; deaths 1,033 -> 1,269 in one day, explicitly footnoted as database integration rather than
24-hour notifications) is treated as a **retrospective reallocation**, and is handled explicitly in
the delay-adjusted CFR below rather than as incident cases.

## 3. Method

Two published families, applied to in-repo counts.

**(a) CFR deconvolution / severity-based ascertainment.** Implemented as in the Epiverse-TRACE
`cfr` R package (`cfr::cfr_static` + `cfr::estimate_ascertainment`,
<https://cran.r-project.org/web/packages/cfr/vignettes/estimate_ascertainment.html>), whose delay
adjustment follows Nishiura et al. (2009). Two steps:

1. *Delay-adjust the observed CFR* for right-censoring:
   `u_T = Σ_i c_i F(T-i) / Σ_i c_i`, `CFR_adj = D_T / (C_T · u_T)`, with `F` the CDF of the
   report-to-death delay. I differenced the interpolated daily cumulative series
   (`data/processed/DRC_numerical_data_daily.csv`, 67 observation dates 2026-05-14 -> 2026-07-25)
   and ran a gamma delay over means 3–10 d, each under both the as-reported series and a
   de-harmonised series (22 Jul excess redistributed proportionally over prior days).

   | delay mean (sd) | CFR_adj as-reported | CFR_adj de-harmonised |
   |---|---|---|
   | 3 (2.5) | 0.509 | 0.488 |
   | 4 (3.0) | 0.531 | 0.501 |
   | **5 (4.0)** | **0.549** | **0.514** |
   | 6 (4.5) | 0.569 | 0.527 |
   | 8 (6.0) | 0.604 | 0.554 |
   | 10 (7.0) | 0.643 | 0.583 |

   Central value **CFR_adj ≈ 0.531** (mean of the two 5-day treatments); full range 0.488–0.643,
   carried into the Monte Carlo as lognormal(median 0.531, 5–95% 0.487–0.630). Delay range chosen
   because the DRC series is dated by *confirmation/report*, not onset, and presentation is very
   late in this outbreak (Mongbwalu hospital director: patients "prefer to come when it's too
   late", deaths on arrival or within 12–24 h — `acceptance_summary.json`); external anchors are
   median onset-to-death 8 d (IQR 7–11) in Conakry (*NEJM* 2014, NEJMoa1411249) and mean
   admission-to-death 4.2 ± 6.4 d (WHO Ebola Response Team, *NEJM* 2014, NEJMoa1411100).
   Sanity: CFR_adj sits between the crude 0.439 and the resolved-case upper bound 0.711. ✔

2. *Compare to a benchmark true CFR.* Identity used, which keeps cases and deaths coherent:
   `c_true = D_true/C_true = CFR_adj · ρ_C / ρ_D`  ⇒  **`ρ_C = (c_true / CFR_adj) · ρ_D`**.

**(b) Capture–recapture / record-review benchmarks** for the death channel (Gignoux et al.,
*Emerg Infect Dis* 2015;21(12):2265–7, Montserrado County Liberia: ~876 estimated vs reported,
"at least 3-fold higher"; Rothstein et al., *Emerg Infect Dis* 2021;27(12), DRC 2018–2020:
contact tracing found 99% of cases with any contacts but only 48% of cases with infected
contacts) plus the outbreak's **own** in-repo record-review (Mongbwalu, below).

Monte Carlo: 400,000 joint draws over all inputs; the WHO stated case multiplier enters as an
importance-weighting likelihood on ρ_C, so ρ_C and ρ_D stay jointly coherent. Script and the
delay-adjusted CFR run are reproducible from the parameterisation documented here.

---

## 4. DRC — signal by signal

### 4a. Deaths (ρ_D)

Mechanistic decomposition `ρ_D = [(1−f_comm)·ρ_fac + f_comm·ρ_comm] · resid`.

| Signal | Value | Source | Direction / magnitude |
|---|---|---|---|
| **Community-death share `f_comm`** | "approximately two-thirds of deaths were occurring in communities among people who never reached a health facility" (WHO AFRO RD Janabi, 17 Jul 2026 statement); Africa CDC via Xinhua 22 Jul: "60 percent of new deaths" in communities; STAT/AP 22 Jul ">60 percent" | `flexible_summary.json` (response capacity scale-up metrics), `effectiveness_summary.json`, `acceptance_summary.json` | Prior **0.63**, 90% [0.55, 0.70]. The majority of deaths are outside the facility system, i.e. exposed to burial-team coverage rather than clinical capture |
| **Facility-death capture `ρ_fac`** | Deaths in already-admitted/tested patients; >800 treatment beds, 16 labs; North Kivu 21 Jul: **89.4% of deaths occurred in health facilities**, swab coverage 39/40, 38/40, 33/33 | WHO AFRO 17 Jul; `npi_summary.json` idx 70 | **0.95**, 90% [0.88, 0.99] |
| **Community-death capture `ρ_comm`** | Ituri post-mortem swabs per death alert, late July: **43/75 (22 Jul) = 57%**, **49/89 (23 Jul) = 55%**, **40/65 (25 Jul) = 62%**; earlier 24/68 (11 Jul) = 35%, 37/81 (14 Jul) = 46%, 36/67 (18 Jul) = 54%. Six deaths on 11 Jul "buried by the families without securing" (6/68 = 9% of *known* deaths escaping the system). Recurrent refusal of burial and of post-mortem swabbing in Mandima, Komanda, Mambasa, Nyankunde, Nizi, Bambu, Rwampara, Aru (20–25 Jul). WHO rated SDB preparedness the **weakest IPC component at 22%** (21 Jun). Clandestine unsafe burials reported as ongoing (CONAFOD-RDC via Radio Okapi 20 Jul). Burial teams paralysed by non-payment in Rwampara (13–14 Jul) and Nyankunde. Unswabbed but epi-linked deaths become **"probable"**, which the confirmed count excludes (56 potential probable cases under validation on 17 Jun) | `npi_summary.json` idx 4; `context_summary.json` surveillance_data_quality; `acceptance_summary.json` | **0.50**, 90% [0.32, 0.68] |
| **Residual reporting loss `resid`** | Haut-Uélé transmitted **no** follow-up data 20–23 Jul and failed to send its provincial report; Tshopo 24-h alert system "erratic and largely unmonitored"; response and SDB activities at **PK 51 (Nia-Nia) suspended** pending securing; a body was moved **clandestinely by motorbike** from PK 51 to Kisangani; INSP standing footnote from 25 May that **"deaths among confirmed cases are underestimated because diagnostic confirmation is late"** | `context_summary.json` idx 13, 17, 20, 21; `spread_summary.json` (Tshopo) | **0.93**, 90% [0.85, 0.99] |
| **Cross-check / floor** | Mongbwalu retrospective record review, 1 Apr – 14 May 2026: 256 records reviewed, **57 hospital deaths**; a meeting of five health-area nurses surfaced **45 further community deaths not previously notified** ⇒ notification rate 57/102 = **0.559**, factor 1.79 — at outbreak onset, before any burial system existed | `context_summary.json` surveillance_data_quality idx 0 | Hard floor; today's 0.59 median sits just above it, consistent with a partially built but strained SDB system |
| **Backfill magnitude (not the estimand)** | 22 Jul harmonisation added **+236 deaths in one day** (1,033 -> 1,269, +22.8%); +25 deaths as backlog on 16 Jun; 10 deaths retroactively reallocated to Ituri in the week to 5 Jul | `context_summary.json` idx 13 | Shows ~19–23% of the eventual count can be pending at any instant. The anchor is deliberately set **3 days after** the 22 Jul integration to minimise the pending share, so the estimate is dominated by permanent loss |

Arithmetic at the medians: `(1−0.63)·0.95 + 0.63·0.50 = 0.352 + 0.315 = 0.667`; `× 0.93 = 0.620`
unweighted. After the joint WHO weighting (which correlates ρ_D with ρ_C through the identity),
the posterior median is **ρ_D = 0.594**.

### 4b. Cases (ρ_C)

| Signal | Value | Source | Direction / magnitude |
|---|---|---|---|
| **Elevated delay-adjusted CFR vs benchmark** (primary) | `CFR_adj = 0.531` (0.488–0.643) against a historical BDBV benchmark of **25%–51%** | Boatemaa, Osei & Forkuo, PRISMA-ScR scoping review of 100 studies, *BMC Infect Dis* 2026, doi:10.1186/s12879-026-13977-1 — recorded in `flexible_summary.json` ("BDBV CFR benchmark range and evidence gaps") | CFR_adj sits **at/above the top** of the benchmark ⇒ missed milder cases. `c_true` prior median **0.36**, 90% [0.26, 0.48] |
| **WHO's own stated multiplier** (external likelihood) | WHO DG: true cases "could be **more than double** the government figures" (Al Jazeera 25 Jul); WHO estimating true scale at **"two to four times"** official (STAT/AP 22 Jul) | `other_findings_summary.json` ("gap between reported and estimated true burden") | Lognormal on factor, median **2.8**, 90% [1.95, 4.40] ⇒ ρ_C 0.23–0.51 |
| **Transmission outside known chains** | **>80% of new cases identified outside known contact lists** (WHO AFRO 17 Jul); WHO 5 Jul: only **32.4%** of confirmed cases detected through contact follow-up; INSP/Africa CDC 12–14 Jul: only **15–20%** of cases linked to a registered contact, and **0 of 27** new Ituri cases on 12 Jul were listed contacts | `flexible_summary.json`; `context_summary.json` idx 8 | Far worse than DRC 2018–20, where capture–recapture put contact-tracing sensitivity at 99% for cases with any contacts (Rothstein, *EID* 2021). Strong downward pressure; qualitative (no clean multiplier) |
| **Contact-tracing coverage of expected contacts** | Africa CDC (Kaseya, via Xinhua 22 Jul): of ~**97,000** contacts that should have been traced, only ~**10,000** identified and **8,500** followed (10.3%). Follow-up of *listed* contacts 77.8% on 25 Jul vs 95% target, computed from reporting zones only (**10 Ituri/NK zones missing on 25 Jul**, 8 on 24 Jul) | `effectiveness_summary.json`; `other_findings_summary.json`; `context_summary.json` idx 14 | Used **directionally only** — 97,000 is contacts-per-reported-case (~30x3,200), so it is a tracing-coverage metric, not a case multiplier. The repo itself flags the two denominators as unreconciled |
| **Testing / lab constraint** | Ituri test positivity **51.3% on 25 Jul (115/224 samples)**, 33–41% on 20–24 Jul, up to 63.3% earlier — against national capacity raised from 200–400/day at 2 sites to **>2,000/day across 10 labs** (WHO EUL announcement, 2 Jul 2026). North Kivu positivity only 5.2–12.5% | `context_summary.json` idx 17; `flexible_summary.json` (WHO EUL / lab capacity) | ~220 samples/day in Ituri against >2,000/day capacity ⇒ **case-finding, not lab capacity, is binding**. Positivity >50% is the classic signature of testing rationed to the sickest. Strong downward pressure on ρ_C, concentrated in Ituri (~90% of cases) |
| **Detection ceiling** | Confirmed cases plateaued at 40–52/day for 18 days (25 Jun–13 Jul) while the death-to-case ratio rose; Richardson-Lucy deconvolution + Cori Rt = 1.28 on 7 Jul; author reads it as **saturated detection**, not a turning point | Bouhentala, medRxiv 2026-07-17, doi:10.64898/2026.07.16.26358218 (`flexible_summary.json`) | Supports ρ_C well below 0.5. Low confidence (single-author preprint) |
| **Care-seeking and access barriers** | >60% of deaths in the community *before accessing care* (STAT/AP 22 Jul); "those who go to the Ebola treatment centre must die" (HumAngle 21 Jul); two ETCs burned (Rwampara May, Mongbwalu May); up to **10 Ebola patients fled** Nyakunde hospital (~15 Jul); INSP footnote from 9 Jun on integrating "confirmed cases still in the community and cases of absconding"; **9 of 12 health posts closed** in Heritage health area, Djugu (15 Jul); repeated Elikya ETC **strikes** over months of salary arrears (15 Jul, 25 Jul); ~90% of cases in remote Ituri with M23/ADF-driven access loss; informal border crossings with weak PoE alert management | `acceptance_summary.json`; `effectiveness_summary.json`; `other_findings_summary.json`; `context_summary.json` idx 15 | All push ρ_C down and push the *gap between cases and deaths* wider, because a death is a visible event attached to an alert/burial system while a surviving mild case leaves no trace |
| **Count harmonisation** | 22 Jul integration raised cases 2,536 -> 2,905 (+14.5%) and redistributed zone burden (Mongbwalu 364 -> 482, Bunia CFR 33.5% -> 25.1%); 77 unallocated confirmed cases reallocated in the week to 5 Jul; Tshopo/Haut-Uélé cases excluded pending INRB certification | `context_summary.json` idx 13 | Backfill channel, deliberately anchored around (see 4a) |

Arithmetic: CFR-route prior `ρ_C = (0.36 / 0.531) · 0.620 = 0.678 · 0.620 = 0.420`
(MC median 0.404). Pooling the WHO 2–4x likelihood pulls it to a posterior median
**ρ_C = 0.382** (factor 2.62).

**Coherence check.** Implied eventual true CFR `= CFR_adj · ρ_C/ρ_D = 0.531 · 0.382/0.594 = 0.341`
— comfortably inside the 25–51% BDBV benchmark. ✔ The ratio of the *implied totals to date*
(2,365/8,381 = 0.282) is lower, as it must be: 1,224 of the 3,200 confirmed cases have no
recorded outcome yet, so the deaths-to-date/cases-to-date ratio is right-censored below the
eventual CFR.

### 4c. Implied corrected totals (context only — not the deliverable)

- Cases: 3,200 / 0.382 ≈ **8,400** (90% ≈ 6,300 – 11,300)
- Deaths: 1,405 / 0.594 ≈ **2,370** (90% ≈ 1,960 – 3,020)

For context these sit between the WHO stochastic SEIRD central scenario (~8,210 cases by
September 2026; Chamla et al., *Lancet Infect Dis* 2026, doi:10.1016/S1473-3099(26)00320-8) and
the US CDC branching-process 20%-isolation scenario (65% of simulations ≥20,000 cases by 22 Aug;
*MMWR* 2026;75(22)) — both recorded in `flexible_summary.json`. Neither was used as an input.

---

## 5. Uganda — signal by signal

The CFR route is **not usable** here: 2 deaths in 20 cases gives an exact binomial 95% CI of
1.2%–31.7%, which spans the whole BDBV benchmark, so the observed 10% CFR carries essentially no
information. Forcing the 25–51% benchmark onto Uganda would imply it missed roughly two-thirds of
its deaths, which is flatly contradicted by the surveillance evidence below. Uganda's low CFR is
better read as the combination of early detection (15 of 20 cases imported and caught on
presentation), optimised supportive care at Mulago National Referral Hospital, and small-number
noise. Direct surveillance-performance evidence is used instead.

`ρ_C = ρ_in · ρ_imp`; `ρ_D = [1 − (1−ρ_C)(1−s_mort)] · ρ_facility`.

| Component | Value | Evidence | Source |
|---|---|---|---|
| **`ρ_in`** — ascertainment once an infection is inside Ugandan surveillance | **0.95**, 90% [0.88, 0.99] | All **831** contacts listed since outbreak start completed 21-day follow-up with **no new linked case** (closed 13 Jul); **594/604 alerts verified (98.3%)**; **2,482 persons tested**, cumulative positivity **0.81%** (testing not rationed — contrast Ituri's 51.3%); all suspected cases investigated and reclassified so only confirmed are reported; 4 operational labs incl. mobile labs at Bwera and Arua keeping turnaround <24 h | `numerical_data_uganda_numerical_values.csv`; `context_summary.json` surveillance_data_quality idx 7; idx 17 (labs) |
| **`ρ_imp`** — probability an importation from DRC is detected at all | **0.83**, 90% [0.63, 0.94] | Border closed but 7 points of entry carried ~**4,357 passengers/day into Uganda** pre-closure (Ariwara 448, Aru 566, Binza 131, Boga 264, Kamango 1,308, Mahagi 593, Mutwanga 1,047) against only **2,105 inbound travellers** logged cumulatively on the MoH dashboard; reported non-compliance with the border-market closure; case 2 was **treated for suspected malaria** before recognition; modelled syndromic airport screening lets **~73%** of infected travellers through (Quilty et al., CMMID, medRxiv doi:10.64898/2026.06.11.26355442); the most recent case (21 Jun) was a truck driver on the DRC–Uganda corridor who entered on 19 Jun; 19 Ugandan genomes show **two sub-groups**, hinting at more than one introduction (Research Square 2026-07-13, doi:10.21203/rs.3.rs-10310109/v1, low confidence, contradicted by INRB's single-introduction finding for DRC) | `data/raw/bdbv2026_mobility_data/data/cross-border-movements/processed/cross_border__poe_passengers__static.csv` (Imperial MRC GIDA, 18 May 2026); `acceptance_summary.json`; `context_summary.json` idx 1; `flexible_summary.json` |
| **`s_mort`** — an otherwise-missed infection is still caught **at death** | **0.55**, 90% [0.30, 0.78] | Nationwide **enhanced mortality surveillance with swabbing of non-trauma deaths**, focused on high-risk border districts and Kampala Metropolitan Area: **184 non-trauma deaths / 40 samples** by 27–29 May, **456 / 212** by 7 Jun, continuing nationwide through 19 Jul. Sample-to-death ratio ~46% ⇒ real but incomplete coverage | `npi_summary.json` idx 54 |
| **`ρ_facility`** | **0.99**, 90% [0.96, 0.999] | Both deaths occurred in confirmed, hospitalised cases | `numerical_data_uganda_numerical_values.csv` |

Results: **ρ_C = 0.775** (factor 1.29), **ρ_D = 0.886** (factor 1.13).
Implied true totals ≈ **26 cases** (90% 22–35) and **2.3 deaths** (90% 2.1–2.7); with only 2
reported deaths the death estimand is coarse and should be read as a rate, not a count.
Implied true CFR 0.087 vs reported 0.100 — consistent, and the deliberate gap between ρ_D and
ρ_C (deaths better ascertained) is the mechanism that keeps a missed importation from silently
lowering the CFR further.

`reporting_rate = 1.0` is **not** reported for Uganda despite excellent surveillance metrics,
because the porous informal border, the malaria-misdiagnosis channel and the weakness of
syndromic screening all leave a real residual probability of undetected importations that
recovered without ever entering the system.

---

## 6. Why cases and deaths differ, and why the two countries differ

- **Within DRC**, deaths (factor 1.68) are better ascertained than cases (factor 2.62) because a
  death is a discrete, visible event attached to an operating alert/SDB/post-mortem-swab pipeline
  (55–62% swab coverage of Ituri death alerts in the last week; near-complete in North Kivu),
  whereas a surviving mild or moderate case leaves no trace when 80%+ of infections arise outside
  contact lists, primary care is closing, ETCs are being avoided or burned, and testing is
  rationed to 51% positivity. This is exactly the asymmetry that makes the delay-adjusted CFR
  (0.531) exceed the historical benchmark.
- **Between countries**, DRC's gap is driven by loss of surveillance control in an insecure,
  displacement-affected epicentre; Uganda's much smaller gap (1.29 / 1.13) is driven only by
  undetected *importations* across a porous border, since everything that entered Ugandan
  surveillance was tracked to completion.
- Both countries share the direction (deaths better ascertained than cases) but not the magnitude.

## 7. Main uncertainties

1. **`c_true` for BDBV in 2026 DRC.** The 25–51% benchmark is itself a CFR *among ascertained
   cases* in earlier, better-ascertained outbreaks, so using it as the true CFR biases ρ_C
   *upward* (understates underreporting) — offset in the other direction by this outbreak's much
   worse care access, which should raise the true CFR. These partly cancel; the residual is the
   single biggest lever on ρ_C. Moving `c_true` from 0.36 to 0.30 or 0.45 moves the case factor
   roughly from 2.62 to ~3.1 or ~2.2.
2. **Report-to-death delay.** The DRC series is dated by confirmation, not onset, and no
   outbreak-specific confirmation-to-death distribution exists in the repo. The 3–10 d span moves
   CFR_adj across 0.488–0.643 and is propagated, but the shape is assumed gamma.
3. **Permanent undercount vs backfill.** The 22 Jul harmonisation shows ~20% of the eventual count
   can be pending at any instant. Anchoring 3 days after it minimises but does not eliminate the
   pending share, so a modest late-reporting component remains folded into the lower tail of
   `reporting_rate` rather than stripped out.
4. **`ρ_comm` for DRC deaths** is the weakest-evidenced input: the swab/death-alert ratios have
   *all* death alerts (mostly non-Ebola) in the denominator, so they bound rather than measure the
   quantity. The never-alerted clandestine-burial fraction is genuinely unobserved.
5. **Uganda's small numbers.** 20 cases and 2 deaths mean the estimates rest on surveillance-process
   evidence rather than on any statistic computed from the counts.
6. **Divergent contact-tracing denominators** (<9% vs 77% vs 87%) remain unreconciled in the
   source reporting, so that stream is used directionally only.
7. Two provinces (Haut-Uélé, Tshopo) are new and reporting intermittently; if their true burden is
   materially larger than reported, ρ for DRC would fall further in both metrics.

## 8. Self-check performed

Executed programmatically over the written CSV rows:

- `reporting_rate` ∈ (0,1] on all 4 rows; `underreporting_rate` ∈ [0,1) on all 4;
  `underreporting_factor` ≥ 1 on all 4. **Pass**
- Ordering `lo90 ≤ lo50 ≤ median ≤ hi50 ≤ hi90` on all 12 rows. **Pass**
- Cross-quantity coherence per (country, metric), tail-flipped: `underreporting_rate = 1 − reporting_rate`
  and `underreporting_factor = 1/reporting_rate` for median, both 50% bounds and both 90% bounds,
  within rounding (rates 3 dp, factor 2 dp). **Pass**
- 6 rows per country, 12 total; header exactly
  `forecast_date,anchor_date,country,metric,quantity,median,lo50,hi50,lo90,hi90`. **Pass**
- Every outbreak figure traces to a file under `data/`; every method or benchmark brought from the
  web carries its citation above. No remembered numbers used.
