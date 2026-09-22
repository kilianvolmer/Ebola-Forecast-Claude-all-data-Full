# Underreporting (ascertainment) nowcast — 2026 Bundibugyo virus disease outbreak

**forecast_date:** 2026-09-22 (run context)
**Output CSV:** `forecasts/underreporting/2026-09-22_full.csv` (12 rows = 2 countries × 2 metrics × 3 quantities)
**Scripts:**
`reasoning/2026-09-22_underreporting-full_cfr-deconvolution.py`,
`reasoning/2026-09-22_underreporting-full_model.py`,
`reasoning/2026-09-22_underreporting-full_selfcheck.py`
(intermediate: `reasoning/2026-09-22_underreporting-full_cfr.json`)
**Prior run consulted as a prior, not copied:** `reasoning/2026-09-15_underreporting-full.md`.
Changes against it are flagged **[CHANGE vs 9-15]**.

**Estimand.** `reporting_rate` (ρ) = reported **laboratory-confirmed** count at `anchor_date`
divided by the **true** cumulative number of symptomatic BDBV cases (cases) / deaths among BDBV
cases (deaths) occurring on or before that date. This is a **present-state nowcast of the
permanent undercount** — events never captured by any channel — and is distinct from
late-reporting backfill. It is **not** a +1..+4-week forecast of counts, regime or spillover;
there is no `horizon` column.

**Case definition of the target.** "Cases" = symptomatic disease meeting the national case
definition; asymptomatic/paucisymptomatic infection is **excluded** from the denominator.
"Reported" = the confirmed count only, which is what the repo series carries; epi-linked unswabbed
**probable** cases and deaths are therefore part of the *true* total but not of the *reported*
total, and that is a quantified part of the gap in both countries.

**Headline result**

| Country | Metric | ρ (median) | 50% | 90% | underreporting factor |
|---|---|---|---|---|---|
| DRC | cases | 0.422 | 0.377–0.472 | 0.319–0.552 | **2.37** (90% 1.81–3.13) |
| DRC | deaths | 0.644 | 0.599–0.689 | 0.536–0.753 | **1.55** (90% 1.33–1.87) |
| Uganda | cases | 0.881 | 0.834–0.928 | 0.736–0.957 | **1.14** (90% 1.04–1.36) |
| Uganda | deaths | 0.658 | 0.594–0.711 | 0.473–0.798 | **1.52** (90% 1.25–2.11) |

Movement against 9-15: DRC cases 2.38 → **2.37**, DRC deaths 1.58 → **1.55** (better), Uganda
cases 1.14 → **1.14**, Uganda deaths 1.52 → **1.52**. The DRC death channel improved for a second
week: the weekly community share of confirmed deaths fell **68.3% → 61.7%** on INSP's own daily
splits (WHO SR 18 independently records **75.0% → 68.0%** for 7–13 Sep, with treatment-facility
deaths **+31.9%**), Ituri's post-mortem swab rate per death alert rose **66.9% → 71.3%**, North
Kivu's bed occupancy fell **150.0% → 98.2%** and national alert verification recovered slightly
(81.7% → **82.9%**). Against that, two new benchmark papers pulled the **true-CFR** anchor down,
which mechanically widens the *case* gap, and the alert/contact series became visibly unstable.
§6 sets this out.

---

## 1. Countries in and out

| Country | Status in repo | In estimate? | Why |
|---|---|---|---|
| **DR Congo** | `status: active`, last confirmed case **2026-09-19**, **seven** provinces (Ituri, North Kivu, Haut-Uélé, Tshopo, South Kivu, Bas-Uélé, Sud Ubangi), **63 of 167 health zones (37.7%)** after **Dungu (Haut-Uélé, 18 Sep)** | **Yes** | Sustained, still-expanding community transmission: 73 new confirmations on the anchor day, and INSP's report for 19 Sep describes "active and persistent community transmission" with at least one confirmed case in each of five provinces over seven days. Africa CDC's Emergency Consultative Group (16 Sep) unanimously kept the continental emergency in force and stated that "the available data do not yet confirm that the outbreak has reached its peak" |
| **Uganda** | `status: ended` — MoH declared the outbreak **over on 28 July 2026**, WHO on **25 August 2026** after 42 clear days. **WHO external situation report 17, data as of 6 Sep 2026, lists the status as ended**; 20 confirmed (15 imported + 5 local), last confirmed case **2026-06-21**, 0 active contacts, 0 admissions | **Yes, with a status caveat** | Not a single imported case: a documented **local secondary chain** of 5 cases including health workers and the index case's driver. Transmission is no longer ongoing, so this is a **terminal (final) cumulative** ascertainment estimate for a closed chain, not a live one. Retained because the brief names cross-border Uganda and because the final undercount is a well-defined quantity. **On a strict "active transmission" filter only DRC would qualify, and that is stated here rather than hidden.** As of `forecast_date`, **93 days** have elapsed since the last confirmed case, 68 since the last discharge, 56 since the MoH declaration and 28 since WHO's, with no re-introduction detected; ECDC's CDTR for week 38 (12–18 Sep) records no new exported case or medical evacuation |
| France | `status: ended` — 1 imported case (an ALIMA intensivist), recovered and discharged 4 Jul | **No** | Single imported/recovered case — excluded per the brief |
| Germany / Czechia / UK | medevacs and precautionary transfers of responders (Frankfurt/Berlin high-isolation units; one UK responder isolated asymptomatic) | **No** | Medevac-only; none appears in WHO's country summary table |
| Rwanda | Named only as a **transit country** in the reconstructed itinerary of the Sud Ubangi index case | **No** | No case ever reported; transit only |

Sources: `data/spread-summaries/spread_summary.json` rows 0, 5, 41, 58, 77, 78;
`data/web_research/flexible_summary.json` idx 55, 106, 164, 221;
`data/processed/uganda/numerical_data_uganda_metadata.json`.

## 2. Anchors and reported counts (all in-repo)

| Country | `anchor_date` | Confirmed cases | Confirmed deaths | Recovered | Source |
|---|---|---|---|---|---|
| DRC | **2026-09-18** | **7,614** | **3,676** | 1,798 (as of 16 Sep) | `data/processed/DRC_numerical_data_daily.csv` last row + `..._metadata.json` `insp_fallback` recording **INSP SitRep N°127** (`insp.cd/sitrep-n127-mvebdb-18-09-2026/`, PDF `SitRep_MVEBDB_127_18_09_2026.pdf`), narrated in `spread_summary.json` row 0 |
| Uganda | **2026-09-06** | **20** | **2** | 18 | **WHO external situation report 17, data as of 6 Sep 2026** (`spread_summary.json` row 5): status *ended*, 20 confirmed + 1 probable case, 2 confirmed + 1 probable death (21 cases, 3 deaths, CFR 14.3%) |

Per-country anchors, because the two national reporting streams have different as-of dates (DRC
4 days behind `forecast_date`; Uganda's stream is closed).

**[CHANGE vs 9-15] DRC's anchor moves 2026-09-12 → 2026-09-18** (SitRep N°121 → N°127), i.e. the
last row of the processed daily series. **Uganda's anchor stays at 2026-09-06**: nothing in the
repo restates Uganda's cumulative counts after WHO SR 17. WHO SR 18 (data as of 13 Sep) mentions
Uganda only for point-of-entry screening (`npi_summary.json` idx 36) and ECDC's CDTR week 38
records only the absence of new exported cases, so 6 September remains the as-of date of the
latest *counts*. The MoH dashboard (`numerical_data_uganda_metadata.json`,
`dashboard_as_of_date: 2026-07-28`, "Updated 56 days ago") remains the source of the process
indicators used in §5 — 3,525 persons tested, 831 of 836 contacts completed, 594 of 604 alerts
verified — which are observations made on 28 July, not counts at the anchor.

**A newer DRC figure exists in narrative and is used only as a check.** INSP SitRep N°128 for
19 September gives **7,672 confirmed cases and 3,699 confirmed deaths** (`spread_summary.json`
row 0). It closes exactly on the anchor (7,614 + 58 = 7,672; 3,676 + 13 community + 10 intra-CTE
= 3,699) but has not yet entered the processed daily series that the deconvolution reads, so the
anchor is held at the series end, 18 September. Using 19 September instead would move the crude
CFR from 0.4828 to 0.4821 and change nothing material.

Derived at the DRC anchor: crude confirmed CFR = 3676/7614 = **0.4828**; resolved-case CFR =
3676/(3676+1798) = **0.6715**; share of confirmed cases with a known outcome = 5474/7614 =
**0.7189** (2,140 cases, 28.1%, still have no recorded outcome).

### 2a. Data quality of the refreshed DRC series

The processed CSV required **no column repairs** for a third consecutive run. The deconvolution
script reads `data/processed/DRC_numerical_data_daily.csv` directly and asserts monotonicity of
both cumulative curves and deaths ≤ cases; **119 anchor rows pass**. The single dropped row is
**2026-08-05**, whose case and death cells are blank. `national_cumulative_recovered_cases` is
blank on 2026-09-11/12 and again on 2026-09-17/18, so the newest usable figure is **1,798 at
2026-09-16**; the resolved-case CFR therefore lags the anchor by two days and is used only as an
upper sanity bound on `CFR_adj`, never as an input.

**Anchor-week validation (six independent arithmetic closures).** INSP's narration in
`spread_summary.json` row 0 gives, for each reporting day, the community swab-confirmed and
intra-CTE deaths. Each day's cumulative death total closes exactly (verified in the
deconvolution script, all six days `OK`):

| Day | SitRep | community + intra-CTE | = day's deaths | cumulative |
|---|---|---|---|---|
| 13 Sep | N°122 | 23 + 12 | 35 | 3,475 + 35 = **3,510** ✔ |
| 14 Sep | N°123 | 26 + 9 | 35 | 3,510 + 35 = **3,545** ✔ |
| 15 Sep | N°124 | 16 + 16 | 32 | 3,545 + 32 = **3,577** ✔ |
| 16 Sep | N°125 | 18 + 10 | 28 | 3,577 + 28 = **3,605** ✔ |
| 17 Sep | N°126 | 16 + 18 | 34 | 3,605 + 34 = **3,639** ✔ |
| 18 Sep | N°127 | 25 + 12 | 37 | 3,639 + 37 = **3,676** ✔ |

Cases close the same way (7,541 + 73 = 7,614 on the anchor day; Ituri 46, North Kivu 18,
Haut-Uélé 6, Tshopo 3). **Unlike last week there is no unsplit day.** The anchor sits **58 days
clear** of the 22 July harmonisation batch and no comparable batch has appeared since.

**Reconciliation on matching dates (WHO / INSP over aggregators).**
* **Cumulative totals.** `other_findings_summary.json` idx 47 continues to record wire copy
  presenting older figures as current. The figures are not contradictory once their as-of dates
  are respected — they are the same INSP series read at different lags. WHO SR 18 (data as of
  13 Sep) gives 7,258/3,510, which is exactly INSP's SitRep N°122 for the same day. ✔
* **Community-death share.** WHO SR 18 gives **68.0%** for 7–13 Sep (down from 75.0%); INSP's
  daily splits give **61.7%** for 13–18 Sep. Both are used, and they agree in level and
  direction on the day they overlap.
* **Contact follow-up.** INSP's published national rate and its own denominator move in opposite
  directions from day to day; `context_summary.json` idx 242 documents the denominator swinging
  35,158 → 32,094 → 29,873 → 31,902 → 30,541 while each report calls the rate "stable". The
  stream is therefore used **directionally only** and the inconsistency is carried in `resid`.
* **North Kivu test positivity.** INSP's daily laboratory table gives **12.2%** for 13–18 Sep,
  down from 24.4%; MSF (via Actualite.cd, 20 Sep) says North Kivu positivity "has risen sharply
  in recent days". The primary daily laboratory series is preferred and the disagreement is
  recorded (`effectiveness_summary.json` idx 68).
* **Trajectory.** The government's "peak passed" claim, WHO's "encouraging signs in Ituri"
  (16 Sep) and MSF's "undetected transmission chains appear already established in the main
  hotspots" (19–20 Sep) are all recorded; **none is used as an input** (§4b).

## 3. Method

**(a) CFR deconvolution / severity-based ascertainment**, as implemented in the Epiverse-TRACE
`cfr` R package (`cfr::cfr_static`, `cfr::estimate_ascertainment`). **Re-verified this run**
(<https://epiverse-trace.github.io/cfr/reference/estimate_ascertainment.html>, whose Details
section states: *"The resulting ascertainment estimate is calculated as the ratio of the baseline
severity estimate, which is assumed to be the 'true' disease severity, and the delay-adjusted
severity estimate"* — i.e. ascertainment = CFR_baseline / CFR_adj), using the delay correction of
**Nishiura H, Klinkenberg D, Roberts M, Heesterbeek JAP, "Early Epidemiological Assessment of the
Virulence of Emerging Infectious Diseases: A Case Study of an Influenza Pandemic", PLoS ONE
2009;4(8):e6852**:

  `u_T = Σ_i c_i F(T−i) / Σ_i c_i`,  `CFR_adj = D_T /(C_T · u_T)`, F = CDF of the report-to-death delay.

That standard inversion implicitly assumes deaths are perfectly ascertained; here it is generalised
through the coherence identity, which keeps the two metrics tied together instead of set
independently:
`c_true = D_true/C_true = CFR_adj · ρ_C/ρ_D`  ⇒  **`ρ_C = (c_true / CFR_adj) · ρ_D`**.

**(b) Capture–recapture and burial-swab benchmarks** (external, cited; plausibility checks and
priors on mechanism, never inputs).
- **Gignoux E, et al. "Use of capture–recapture to estimate underreporting of Ebola virus
  disease." Emerg Infect Dis 2015;21(12):2265–7. doi:10.3201/eid2112.150756** (Montserrado County,
  Liberia): two-source Chapman CRC on **227 MoHSW + 99 ETU records with 25 in both → 876 (95% CI
  608–1,143)**, a **~2.9× undercount** on the merged lists.
- **Rothstein JD, et al. Emerg Infect Dis 2021;27(12)** (unilist CRC, Beni Health Zone, DRC):
  contact-tracing sensitivity **99%** for case-patients with *any* contacts but **49% (43–55%)**
  for case-patients with *infected* contacts. The investigation phase works; the follow-up phase
  loses cases.
- **Dalziel BD, Lau MSY, Tiffany A, McClelland A, Zelner J, Bliss JR, Grenfell BT. "Unreported
  cases in the 2014-2016 Ebola epidemic." PLoS Negl Trop Dis 2018;12(1):e0006161** — **re-verified
  against source this run**: **6,491 Safe and Dignified Burial records**, Sierra Leone,
  17 Oct 2014 – 3 Apr 2015, laboratory results for **4,020 (61.9%)**, **386 positive (9.6%)**;
  reporting rates on 20 Oct 2014 **0.68 (CrI 0.45–0.73) Western Area Urban, 0.55 Western Area
  Rural, 0.33 Bo, 0.27 Bombali**, rising to **≥0.83 in every district by 30 Mar 2015**. The
  closest published analogue to the DRC death channel because it uses the same measurement.
  <https://journals.plos.org/plosntds/article?id=10.1371/journal.pntd.0006161>
- The outbreak's **own** in-repo record review (Mongbwalu, §4a).

**(c) Delay distribution.** Gamma, means 3–10 d (sd scaled), because the DRC series is dated by
**confirmation/report**, not symptom onset, so confirmation-to-death is shorter than onset-to-death.
In-repo anchor: WHO reports a **median eight days from symptom onset to death, with almost half of
deaths within the first week of illness** (`context_summary.json` idx 141). A 5-day central
confirmation-to-death mean is well supported.

**(d) True-CFR benchmarks (labelled) — [CHANGE vs 9-15, the main methodological change of the run].**
Two better-specified BDBV benchmarks replaced the loose 25–51% range as the primary anchors:
- **de Padua B, Akhmetzhanov AR. "Estimated transmissibility and case fatality rate of Bundibugyo
  virus, Uganda, 2007." Emerg Infect Dis 2026;32(10) (early release 16 Sep 2026).
  doi:10.3201/eid3210.261175** — recorded in `flexible_summary.json` idx 217 and **verified
  against source this run** (<https://wwwnc.cdc.gov/eid/article/32/10/26-1175_article>). Joint
  estimation of transmissibility, severity and ascertainment on the 110-case 2007 line list:
  Rt **1.55 (95% CrI 1.02–2.36)** pre-control and **0.50 (0.17–1.15)** post-control;
  **under-ascertainment-adjusted CFR 31.4% (95% CrI 21.8–42.8%) pre-intervention and 25.1%
  (16.3–34.6%) post-intervention**; **case under-ascertainment ≈ 15% (95% CrI 2.7–31.7%)**,
  i.e. ~20 missed cases (3–51). This is the **only BDBV CFR benchmark that is itself
  ascertainment-adjusted**, which is exactly the `c_true` estimand, and its ascertainment figure
  is also the closest external analogue for **Uganda** (§5).
- **Pooled historical BDBV CFR 32.8% (95% CI 25.8–40.2)**, recorded in repo through the
  EClinicalMedicine BDBV evidence map of 3 Sep 2026 (`flexible_summary.json` idx 192). The PMC
  record fetched for that entry this run returns the same figure from **Izudi J, Bajunirwe F,
  "Case fatality rate for Ebola disease, 1976–2022: A meta-analysis of global data", J Infect
  Public Health 2024;17(1):25–34**, so the benchmark traces to that meta-analysis; both are
  labelled here rather than choosing between them.
- Retained for the tails: **25%–51%** (Boatemaa, Osei & Forkuo, PRISMA-ScR scoping review of 100
  studies, *BMC Infect Dis*, 9 Jul 2026, `flexible_summary.json` idx 24), **US CDC MMWR 25%–50%**
  (11 Jun 2026) and **US CDC MMWR 32%–55%** (10 Sep 2026, idx 191).

**(e) Confirmed-versus-total benchmark (context only, labelled).** **ECDC CDTR week 33
(14 Aug 2026)** records the 2018–2020 North Kivu/Ituri outbreak as **3,470 cases = 3,317 confirmed
+ 153 probable**, i.e. confirmed/total = **0.956** in a far better-ascertained Ebola response
(`flexible_summary.json` idx 103). Not a separate term — epi-linked unswabbed deaths are already
inside `ρ_out` — but it fixes the scale.

**(f) Monte Carlo.** 800,000 joint draws over all inputs (seed 20260922). The external
stated-detection estimates enter as an **importance-weighting likelihood** on the case factor
1/ρ_C so that ρ_C and ρ_D stay jointly coherent through the identity (effective sample size
617,711 of 800,000). Uganda uses a component-accounting route instead (§5) because the CFR route
is uninformative at n = 20 (2 deaths in 20 cases gives an exact binomial 95% CI of 1.2%–31.7%,
spanning the whole benchmark).

**(g) Prior elicitation.** Priors are elicited as (median, 5th, 95th) with **asymmetric**
intervals, sampled as a **two-piece ("split") normal** on the logit/log scale so the median and
*both* stated bounds are reproduced exactly.

Not used as inputs, recorded only as context: the WHO stochastic SEIRD study (Chamla et al.,
*Lancet Infect Dis*, 25 Jun 2026), the US CDC branching-process MMWR scenarios (11 Jun 2026), the
live epiforecasts `BVDOutbreakSize` Bayesian ascertainment nowcast (`flexible_summary.json` idx 29)
and the Nyman open-source nowcasting preprint (idx 195–196) — methodological comparators only; no
figure was taken from them, per the "no web figures for the current outbreak" rule.

---

## 4. DRC — signal by signal

### 4a. Deaths (ρ_D)

Mechanistic decomposition `ρ_D = [(1−f)·ρ_etc + f·ρ_out] · resid · pre_D`, where `f` is the true
share of deaths occurring **outside** the designated ETC/transit network.

| Signal | Value at/near the anchor | Source | Direction / magnitude |
|---|---|---|---|
| **Outside-network death share `f`** | INSP national community/intra-CTE split of confirmed deaths, day by day for the anchor week: 23/12 (13 Sep), 26/9 (14), 16/16 (15), 18/10 (16), 16/18 (17), 25/12 (18) — **pooled 124/201 = 61.7%**, against 68.3% (7–12 Sep), 76.0% (31 Aug–5 Sep), 63.3% (24–30 Aug), 56.6% (17–23 Aug). **WHO SR 18 corroborates the direction independently**: community deaths 207 → **193 (−6.8%)** while treatment-facility deaths 69 → **91 (+31.9%)**, the community share falling **75.0% → 68.0%**. Carrying the cumulative share forward — last run's g = 0.6014 at 3,475 deaths (2,089.9 community-equivalent) plus the anchor week's 124 — gives **`g` = 2,213.9/3,676 = 0.6022**. The **Africa CDC Emergency Consultative Group (16 Sep)** states community deaths "remain around 60% of reported deaths", matching `g` almost exactly. US CDC MMWR (as of 21 Aug) gives 59% against a target of 0%. WHO's definition matters: a "community death" is any death **outside a designated Ebola treatment facility, including in another non-Ebola health facility** | `context_summary.json` idx 141; `spread_summary.json` row 0; `flexible_summary.json` idx 190, 221 | **0.665**, 90% [0.580, 0.750] **[CHANGE vs 9-15: 0.670 → 0.665]**. The observed share is a *lower* bound on the true `f` (because ρ_out < ρ_etc, missed deaths are disproportionately outside), so the median sits above `g`. The small fall tracks the first genuine two-week decline in the incident community share of the outbreak. **Counter-mechanism, easing but still material:** **42.9%** of North Kivu's hospitalised patients were cared for outside Ebola treatment centres on 18 September (49% on 11–12 Sep; 42.0% on 19 Sep). Their deaths score as "community" deaths but are deaths of **known, admitted patients** — counted, not missed |
| **In-network death capture `ρ_etc`** | Deaths inside the network are counted patient by patient; bed occupancy, admissions and exits are reconciled daily. 18 Sep: Ituri 434/1,015 beds (42.8%, 40 critical), **North Kivu 224/228 = 98.2%** — much improved on 150.0% a week earlier but with **no bed at all at Butembo or Katwa** — Haut-Uélé 63/138 (45.7%), Tshopo 10/31, Bas-Uélé 10 patients in isolation **with no treatment or transit centre at all**. Residual loss: continuing abscondments (Tshopo, Bas-Uélé) | `context_summary.json` idx 62, 121, 157, 177; `acceptance_summary.json` idx 74 | **0.955**, 90% [0.895, 0.990] (median unchanged; lower tail a whisker tighter as North Kivu's over-saturation resolved). Note the mechanism: spill-over out of the CTE network **raises `f`**, it does not lower `ρ_etc`; only abscondment does |
| **`ρ_out`** — direct route, Ituri | Ituri **post-mortem swabs per death alert** on the four anchor-week days that publish denominators: 54/68 (13 Sep), 54/79 (14), 61/83 (15), 69/104 (18) — **pooled 238/334 = 71.3%** (69.4% if 13 Sep's SDB denominator of 77 is used instead of its 68 alerts), against 356/532 = 66.9% the week before. SDB completion 84.4%, 77.2%, 88.0%, 76.9%. **16 and 17 September publish only risk-communication figures**, so two of six days have no burial denominator | `npi_summary.json` idx 4 | **A further ~4-point gain on a comparable denominator**, the second consecutive weekly improvement. Failure modes unchanged: missing kits and teams at Fataki and Mandima, plus family refusals |
| **`ρ_out`** — direct route, North Kivu | North Kivu's burial pillar: 51/56 (13 Sep), 58/58 (15), 56/56 (16), 60/61 (17) — **pooled 225/231 = 97.4%**; 18 Sep 42/44 = 95.5%. Only failure: community resistance at Katwa (Vihole health area) | `npi_summary.json` idx 70 | **High but with the same caveat as last week.** The denominators include carried-over files and on some days swabs exceed the day's alerts. It measures capture **given an alert** in the province where the alert stage is weakest (next row) |
| **`ρ_out`** — the never-alerted stage **(unchanged, and the reason the median moves only +0.01)** | (i) **US CDC MMWR, 10 Sep 2026** (indicators as of 21 Aug): only **49% of affected health zones had at least one safe burial team**, and **laboratory testing was completed for 72% of validated alerts against a target of >90%**. (ii) INSP records North Kivu notifying **1,464 of 2,700 expected community alerts over 13–18 September (54.2%)** — 71.1%, 47.6%, 44.6%, **34.9%**, 60.4%, 67.0% — against 54.1% the week before; community-engagement actors remain unpaid, a pressure group threatened the community relays of Vunyakondomi (16 Sep) and refusals of contact listing and decontamination were reported at Butembo and Biena (19 Sep). (iii) **[NEW] MSF (19–20 Sep)**: "undetected transmission chains appear already established in the main epidemic hotspots", and judging the epidemic controlled because treatment centres receive fewer patients "would be a mistake" | `flexible_summary.json` idx 190; `npi_summary.json` idx 74; `context_summary.json` idx 100; `effectiveness_summary.json` idx 70, 71 | **Strongly downward, and the counterweight to the swab-rate gain.** A 97% death-alert ratio in a province notifying 54% of its expected community alerts is capture of the *reported* half |
| **`ρ_out`** — cumulative weighting | The estimand is **cumulative**. **999 of the 3,676 deaths (27.18%)** accrued on or before 20 Jul under a worse regime (~0.54), 1,326 (36.07%) 21 Jul–15 Aug (~0.63), 625 (17.00%) 16–30 Aug (~0.67), 225 (6.12%) 31 Aug–5 Sep (0.586 measured), 300 (8.16%) 6–12 Sep (~0.72) and 201 (5.47%) in the anchor week (~0.75) ⇒ **0.624** | repo series; `npi_summary.json` idx 4, 70 | Up 0.8 point (0.616 → 0.624): the good new week is only 5.5% of cumulative deaths |
| **`ρ_out`** — cumulative internal-consistency route | Inverting `g = f·ρ_out /[f·ρ_out+(1−f)·ρ_etc]` on the **cumulative** observed share `g = 0.6022` at f = 0.665: `ρ_out/ρ_etc = [g/(1−g)]·[(1−f)/f] = 1.5138 × 0.5038 = 0.7628`, so with ρ_etc = 0.955, **ρ_out ≈ 0.728** | `context_summary.json` idx 141 + repo series | Independent of the swab ratios; still the highest of the routes |
| **`ρ_out`** — floor | Mongbwalu retrospective review, 1 Apr–14 May 2026: 256 records, **57 hospital deaths**; five health-area nurses surfaced **45 further community deaths never notified** ⇒ notification rate 57/102 = **0.559** at outbreak onset. **External benchmark:** Dalziel 2018 puts the same SDB-swab channel at 0.27–0.68 early and ≥0.83 by ~6 months | `context_summary.json` idx 13 | **Median 0.635, 90% [0.480, 0.790]** **[CHANGE vs 9-15: 0.625 → 0.635]**. The median sits just above the cumulative-weighted route (0.624), below the inversion (0.728), well below the two-province pooled swab ratio (0.819) and above the Mongbwalu floor (0.559). The move is **+0.010 against a +0.044 move in the headline Ituri ratio**, because the estimand is cumulative and because the never-alerted stage is exactly where it was |
| **Residual national reporting loss `resid`** | National alert verification, 13–18 Sep: 1,766/1,965 (89.9%), 1,568/2,022 (77.5%), 1,963/2,590 (75.8%), 1,922/2,222 (86.5%), 2,507/2,819 (88.9%), 1,447/1,852 (78.1%) — **pooled 11,173/13,470 = 82.9%**, against 81.7% the week before; WHO's own figure for 7–13 Sep is **82.9%**, down from 89.4%. Against that: WHO SR 18 records **investigation of validated suspected cases falling below 100% for the first time (2,720/2,845 = 95.6%)** and isolation/transfer within 24 h falling **53.2% → 50.4%**; the alert series became unstable (**2,819 alerts with 1,329 validated suspects on 17 Sep against 1,852 alerts with 360 on 18 Sep**, Ituri's validated suspects moving 1,058 → 232 in a day — INSP's own reporting flags the swing); **Sud Ubangi transmitted no alert data at all on 14, 16 and 19 September**; Bas-Uélé's large alert stream converts into **zero referrals** with "weak upward reporting of community alerts" listed among its challenges; the national contact denominator swings ±8% a day; INSP's standing footnote since 25 May: **"deaths among confirmed cases are underestimated because diagnostic confirmation is late"** | `npi_summary.json` idx 0; `context_summary.json` idx 186, 209, 215, 225, 242 | **0.912**, 90% [0.833, 0.977] **[CHANGE vs 9-15: 0.910 → 0.912]** — essentially flat. Verification recovered ~1 point and all seven provinces transmitted on three of six days, but the cascade below verification deteriorated and the series is visibly unstable |
| **`pre_D` — pre-declaration block** | Two in-repo-cited analyses disagree. (i) WHO (10 Aug) dates the start to **February 2026** on genomic sequencing; INRB BEAST **tMRCA 8 Mar 2026 (95% HPD 1 Feb – 5 Apr)**, doubling time 11.7 d; US CDC back-inferred a spillover date of 19 Feb. (ii) A medRxiv back-calculation (12 Aug 2026) places transmission onset at **19 April 2026** with only **4–13 circulating cases at the 5 May alert and ~20–38 by the 15 May declaration** | `other_findings_summary.json` idx 22; `flexible_summary.json` idx 0, 1, 4, 87 | **0.977**, 90% [0.946, 0.994] **[CHANGE vs 9-15: 0.976 → 0.977]** — mechanically a little smaller each week, because exponential growth back-loads cumulative incidence |

**Sizing `pre_D` / `pre_C` honestly.** From tMRCA 8 Mar to the 15 May declaration is 68 days =
5.81 doublings at 11.7 d; from tMRCA to the 18 Sep anchor is 194 days = 16.58 doublings, so pure
phylodynamic back-extrapolation puts the pre-declaration block at `2^5.81 / 2^16.58 ≈ 0.06%` of
the total. In-repo evidence pushes it up (Mongbwalu's 45 unnotified community deaths for
1 Apr–14 May, against 4 confirmed deaths *nationally* on 14 May) and the back-calculation pushes
it down. Net: a **few per cent**, larger for deaths than for cases ⇒ `pre_D` 0.977, `pre_C` 0.982.
Removing the block entirely moves the death factor 1.51 → 1.48 and the case factor 2.10 → 2.06
(§7), so it remains a real but second-order lever.

**Arithmetic at the medians:** `(1−0.665)·0.955 + 0.665·0.635 = 0.31993 + 0.42228 = 0.74221`;
`× 0.912 = 0.67690`; `× 0.977 = 0.66133`. Monte Carlo median (unweighted) **0.6608**; after the
joint external weighting (which correlates ρ_D with ρ_C through the identity) the posterior median
is **ρ_D = 0.644** (factor 1.55).

### 4b. Cases (ρ_C)

Delay-adjusted CFR from `2026-09-22_underreporting-full_cfr-deconvolution.py`
(119 sitrep anchor rows, 2026-05-14 → 2026-09-18, interpolated to a daily grid and differenced):

| delay mean (sd) | u_T | CFR_adj as-reported | CFR_adj de-harmonised |
|---|---|---|---|
| 3 (2.5) | 0.9672 | 0.4992 | 0.4992 |
| 4 (3.0) | 0.9575 | 0.5042 | 0.5042 |
| **5 (4.0)** | **0.9470** | **0.5098** | **0.5098** |
| 6 (4.5) | 0.9367 | 0.5154 | 0.5154 |
| 8 (6.0) | 0.9155 | 0.5273 | 0.5273 |
| 10 (7.0) | 0.8944 | 0.5398 | 0.5398 |

Central **CFR_adj = 0.5098**, full range 0.4992–0.5398; carried as split-lognormal (median 0.5098,
5–95% 0.491–0.555). Sanity: it sits between the crude 0.4828 and the resolved-case upper bound
0.6715. ✔ **[CHANGE vs 9-15: 0.5165 → 0.5098]** — down 0.7 point. The crude CFR is flat (0.4826 →
0.4828) but `u_T` rose 0.9345 → 0.9470 as the epidemic curve flattened, so less delay correction
is needed.

| Signal | Value at/near the anchor | Source | Direction / magnitude |
|---|---|---|---|
| **Elevated delay-adjusted CFR vs benchmark** (primary) | `CFR_adj = 0.5098` (0.491–0.555) against a pooled BDBV benchmark of **32.8% (25.8–40.2)** and an ascertainment-adjusted BDBV benchmark of **25.1–31.4%** | benchmarks: `flexible_summary.json` idx 192, 217 (both verified against source) | **Now clearly above the top of both refreshed benchmarks** ⇒ missed milder cases. The gap widened this week because the benchmark fell, not because the observed CFR rose |
| **`c_true` — [KEY CHANGE this run]** | Three anchors. (i) **NEW: EID (16 Sep 2026) ascertainment-adjusted BDBV CFR 31.4% (21.8–42.8) pre-intervention, 25.1% (16.3–34.6) post-intervention.** (ii) **Pooled BDBV CFR 32.8% (25.8–40.2)** (EClinicalMedicine evidence map, 3 Sep; figure traces to Izudi & Bajunirwe 2024). (iii) **In-outbreak internal anchor unchanged: WHO's consolidated data as of 13 September 2026 give 167 confirmed infections and 47 deaths among health-care workers ⇒ crude 47/167 = 28.1%**, against a national crude of 48.3% on the same date; the Ituri frontline register's last full breakdown (5 Aug) gives resolved-case 43/114 = **37.7%**. A medRxiv preprint (8 Sep) puts the health-worker/other risk ratio at **0.65 (95% CI 0.51–0.84)** and stresses that the lower mortality "likely reflects earlier recognition or care access rather than lower severity" | `flexible_summary.json` idx 192, 197, 217; `context_summary.json` idx 1 | **Median 0.365, 90% [0.270, 0.480]** **[CHANGE vs 9-15: 0.380 → 0.365]**. The two new benchmarks are both lower and tighter than the 25–51% range they replace as primary anchors, and one of them is itself ascertainment-adjusted. The median stays **above** them because 2026 DRC's access to care is far worse than 2007 Uganda's (60% of deaths outside treatment units, only 50.4% of investigated suspects isolated within 24 h) and above the HCW crude because health workers get the earliest care. **This is the single change that keeps the case factor from improving** |
| **External stated-detection estimate** (likelihood) | Three statements, **still none newer than 2 September**: (i) **WHO Secretariat, second IHR (2005) Emergency Committee report** (meeting 18 Aug, transmitted 28 Aug, indicators to 12 Aug): *"Triangulation across multiple methods and data sources further estimated that the true size of the epidemic is 3 to 4 times larger than reflected by surveillance data"*, with deaths treated as the more reliable indicator "given higher relative ascertainment of fatal outcomes"; (ii) Africa CDC via AP/ABC News, 2 Sep: true cases "may be three times the recorded figure"; (iii) Africa CDC's Yap Boum, 21 Aug: **30–40% of cases detected** (2.5–3.3×) | `flexible_summary.json` idx 150; `other_findings_summary.json` idx 1 | Carried as a split-lognormal on the factor, median **3.00**, 90% **[1.95, 4.65]** **[CHANGE vs 9-15: 3.05 → 3.00, band widened from [2.00, 4.60]]** — the median eases a touch because several process indicators improved, and the band widens because WHO's figure now rests on indicators **37 days** before the anchor and no institution has refreshed a multiplier in 20 days |
| **Contact identification — the binding gap, now quantified by a new institutional source** | INSP's listed total at the anchor: **30,541 contacts to follow for the 1,669 cases of the previous three weeks (7,614 − 5,945) = 18.30 per case**, against 15.91, 14.39 and 14.15 in the three preceding weeks — a **fourth consecutive rise**. But **[NEW] the Africa CDC Emergency Consultative Group (16 Sep) states that although contact-tracing coverage "has reached around 87%", "the actual rate taking into considerations the expected contacts should be less than 25%"**. Africa CDC's Placide Mbala (16 Sep) separately puts national follow-up at ~80% against a target of 95–100% and notes **no measurable improvement in seven weeks**. US CDC MMWR (as of 21 Aug): **10.6 contacts identified per case against a target of ≥20**, and only **15–20% of new cases** were persons previously listed as contacts; WHO's IHR EC report: ~20% of cases found through follow-up of listed contacts, ~40% ever linked to a chain; Al Jazeera via US CDC: up to **80% of new cases occur outside known contacts** | `npi_summary.json` idx 3; `flexible_summary.json` idx 36, 151, 190, 221; `effectiveness_summary.json` idx 0 | **Downward, and the single clearest read on how much is being missed.** The repo-derived per-case measure keeps improving, but the ECG's "<25% of expected contacts" is the first *institutional* quantification of the never-listed stage and is worse than the 30–46% the per-case measure implies against Africa CDC's own 40–60 expectation |
| **Contact follow-up on its own denominator** | 78.6% (13 Sep), 89.3% (14), 87.4% (15), 87.6% (16), 87.2% (17), 87.8% (18) — **pooled 162,215/187,473 = 86.5%**, against 87.4% the week before; WHO's weekly average fell 86.9% → **85.6%**. Provincial floors at the anchor: Ituri 94.0%, Bas-Uélé 91.5%, North Kivu 82.2%, Haut-Uélé 78.0%, Tshopo 75.3% | `npi_summary.json` idx 3; `context_summary.json` idx 18, 242 | Used **directionally only** — Africa CDC heads its own briefs "read the contact follow-up rate with caution", and the denominator moves ±8% a day. Slightly **down**, and still below WHO's 95% operational target on every day of the outbreak |
| **Testing — the two big provinces swapped places** | Ituri samples/positives, 13–18 Sep: 211/44, 203/57, 177/35, 204/41, 165/37, 200/46 — **pooled 260/1,160 = 22.4%**, sharply **up** from 14.1%, on volume down from ~306 to 193 samples/day. North Kivu: 164/12, 151/21, 160/21, 217/27, 171/20, 116/18 — **pooled 119/979 = 12.2%**, sharply **down** from 24.4%. Two-province pooled **379/2,139 = 17.7%** on 357 samples/day (17.5% on 452/day last week). WHO (13 Sep) records **26 active laboratories** with capacity above **4,700 samples/day**, up from 25 and 3,180 | `npi_summary.json` idx 5; `flexible_summary.json` idx 36, 190 | **Mixed and exactly reversed from last week.** Samples per confirmed case improved (4.55 → 5.17), but throughput is now **~8% of installed laboratory capacity**: the binding constraint remains sample collection and case finding, not the laboratory. Ituri's jump to 22.4% on falling volume is the week's clearest warning that its falling case curve is partly a narrowing net |
| **Ring opening — a real improvement** | Ituri rings opened against expected: 31.2% (9 Sep), 41.0% (13), 36.8% (14), 61.9% (15), **70.7% (17)**, 61.3% (18), 62.0% (19), with household decontamination around the rings actually opened near-complete (95.8–98.7%) | `context_summary.json` idx 237 | **Upward for both metrics**, the largest single process gain of the week — but roughly two in five expected rings are still never opened |
| **Care-seeking and access barriers** | MSF (19–20 Sep): health facilities in Bambu "already under strong pressure" from chronic underfunding and weak referral before the epidemic arrived; Itebero facing critical medicine shortages with no partner support; MSF calls for UN/WHO operational scale-up "for remote areas far from the main operational centres". Doctors' **"dry strike" in Sud-Ubangi** as the province enters the outbreak (17 Sep); health-worker strikes affecting ETCs with "secondary impacts on surveillance" (ECG, 16 Sep); a decrease in primary-care utilisation in 2026 versus 2025 including consultations and vaccination (ECG); dissatisfaction with ETC care and threats to community relays in North Kivu (16 Sep); patients still absconding in Ituri and Tshopo. Counter-signals: Muyembe's 14–16 Sep claim of improved adherence, earlier detection and fewer attacks in Ituri; survivor-led messaging at Beni, Katwa and Logo; 15 recoveries and no case at Logo (Mahagi) | `effectiveness_summary.json` idx 69, 70, 71, 73; `acceptance_summary.json` idx 1, 67, 81; `context_summary.json` idx 37, 177, 239; `flexible_summary.json` idx 221 | All push ρ_C down and widen the case–death gap: a death is a visible event attached to an alert/burial pipeline; a surviving mild case leaves no trace |
| **Geographic expansion** | An **eighth affected health zone in Haut-Uélé, Dungu (18 Sep)**, which **borders South Sudan**, raising the country to 63 of 167 zones (37.7%). Sud Ubangi still reports two community deaths whose INRB results were **still awaited** on 18 September. INSP calls preparedness in the not-yet-affected **river-corridor provinces** insufficient | `spread_summary.json` row 0; `context_summary.json` idx 224, 225, 245 | **Downward for ρ_C.** Expansion continues towards a third international border while two of the seven provinces still transmit little or no surveillance data |
| **Mobility corroboration** | Flowminder/Vodacom short-trip outflow from the Mongbwalu epicentre concentrates on **Lita (21.55% of the cohort at D+31), Nizi (16.33), Bambu (11.98), Nyankunde (6.80), Tchomia (6.55), Komanda (3.64), Damas (3.32), Fataki (1.35)** — Fataki and Mandima are precisely this week's swab-failure zones and **Bambu** is the zone MSF names as structurally unable to cope. The North Kivu cohort's follow-up presence concentrates on **Musienene (1.644 avg subscriber-days), Kalunguta (0.523), Oicha (0.443), Kyondo (0.332), Mabalako (0.306)** — Musienene hosts the displaced population reached by mass communication on 17 Sep, and Kalunguta, Katwa, Butembo and Biena all appear in this week's resistance or swab-failure reports. Cross-border: 7 points of entry carry **4,357 passengers/day** into Uganda | `data/raw/bdbv2026_mobility_data/data/flowminder_short_trips/processed/flowminder_short_trips__outflow_20260524__static.csv`, `..._nk_subscriber_days_followup_20260608__static.csv`; `.../cross-border-movements/processed/cross_border__poe_passengers__static.csv`; description in `data/processed/README_bdbv2026_mobility_data.md` | Context, not an input. The mirror is **unchanged since `checked_at` 2026-07-27** (README review date 2026-09-17), so it adds no new information this week; its value is that the April cohort already flagged the zones now failing |
| **Incident death-to-case ratio** | 7-day windows: 0.543 (14→21 Aug), 0.526 (21→28), 0.471 (28 Aug→4 Sep), 0.513 (4→11 Sep), **0.477 (11→18 Sep)** | repo series | Noisy around ~0.50 with no trend; carried in `c_true`'s width, not in a shifted median |
| **Count harmonisation / classification** | The 22 Jul integration raised cases 2,536 → 2,905 (+14.5%). No comparable batch in **58 days**, and the anchor closes arithmetically on both metrics on all six days (§2a). The health-zone denominator is unchanged at 167; the numerator rose to 63 with Dungu | `context_summary.json` idx 17; `spread_summary.json` row 0 | Backfill/classification channel, deliberately anchored well clear of the harmonisation |

**On the trajectory disagreement.** Neither the government's "peak passed", WHO's "encouraging
signs" nor MSF's "undetected chains already established" enters the model. As a matter of
ascertainment they point the same way in one respect: a falling confirmed-case curve is compatible
with improving control *and* with a detection ceiling, and this week **Ituri's test positivity rose
to 22.4% on a third less testing volume while its case count fell** — which is what a narrowing net
looks like. The estimate therefore does not let the recent slowdown in confirmations pull the case
reporting rate up. The ECG's own position — "the available data do not yet confirm that the
outbreak has reached its peak", with a caution against reading short-term declines as sustained
interruption — is the closest institutional statement to that treatment.

**Arithmetic:** CFR-route `ρ_C = (0.365 / 0.5098) · 0.66133 · (0.982/0.977) = 0.71597 · 0.66133 ·
1.00512 = 0.4759` at the medians (MC median 0.4685). Pooling the external 3–4× / 3× /
30–40%-detected likelihood pulls it to a posterior median **ρ_C = 0.422** (factor 2.37).

**Coherence check.** Implied eventual true CFR `= CFR_adj · ρ_C/ρ_D = 0.5098 · 0.422/0.644 =
0.334` — inside the pooled BDBV benchmark (0.258–0.402), above the WHO health-worker crude (0.281)
and just below the Ituri register resolved-case CFR (0.377). ✔ The ratio of the *implied totals to
date* (5,708/18,043 = 0.316) is lower, as it must be: **2,140 of the 7,614 confirmed cases have no
recorded outcome yet** (outcome-known share 0.719), so deaths-to-date ÷ cases-to-date is
right-censored below the eventual CFR. ✔

**Death-mechanism closure.** At the posterior medians, `ρ_D = 0.644` with `resid·pre_D = 0.891`
requires `(1−f)·ρ_etc + f·ρ_out = 0.7225`; at f = 0.665 and ρ_etc = 0.955 that implies
**`ρ_out ≈ 0.605`** — inside its 90% prior [0.480, 0.790], above the Mongbwalu floor (0.559),
1.9 points below the cumulative death-weighted route (0.624) and 10.8 points below the **measured**
anchor-week Ituri swab-per-alert ratio (0.713). **[CHANGE vs 9-15]** last week the closure implied
0.591 against a measured 0.669; the gap between closure and measurement widened again, which is the
honest cost of not adopting the external multiplier in full (§8.1).

### 4c. Implied corrected totals (context only — not the deliverable)

- Cases: 7,614 / 0.422 ≈ **18,040** (90% ≈ 13,790 – 23,870)
- Deaths: 3,676 / 0.644 ≈ **5,710** (90% ≈ 4,880 – 6,860)

For scale only, these sit above the WHO stochastic SEIRD central scenario (~8,210 cases by
September 2026; Chamla et al., *Lancet Infect Dis* 2026) and below the US CDC branching-process
20%-isolation scenario (65% of simulations ≥20,000 cases by 22 Aug; *MMWR* 2026;75(22)) — both
recorded in `flexible_summary.json` idx 4, 5. Neither was used as an input. WHO's own IHR EC
triangulation of 3–4× applied to 7,614 confirmed cases would give **22,840–30,460**, above the top
of my 90% interval; §8.1 explains why the posterior does not simply adopt it.

---

## 5. Uganda — signal by signal

**Status.** Uganda's MoH declared the outbreak **over on 28 July 2026** and WHO declared it over on
**25 August 2026** after 42 days without a new confirmed case. The newest Uganda record with
counts, **WHO external situation report 17 with data as of 6 September 2026**, lists the outbreak
status as **ended**, with cumulative totals unchanged at **20 confirmed + 1 probable case and
2 confirmed + 1 probable death (21 cases, 3 deaths, CFR 14.3%)**. Africa CDC repeats 20/2/18 as
**historical** continental totals only, explicitly excluded from DRC operational indicators. The
estimate is therefore the **final** cumulative ascertainment of a closed 20-case chain.
`flexible_summary.json` idx 164 records the institutional date discrepancy (WHO's IHR EC report of
28 Aug says "no new cases detected since 16 July 2026" while ECDC and the repo series give
21 June; 16 July is the last patient's *discharge* date). It is carried in the lower tail of ρ_C,
not in the median.

**[NEW this run] An external benchmark that fits Uganda almost exactly.** The EID reanalysis of the
**2007 Uganda BDBV outbreak** (de Padua & Akhmetzhanov, *Emerg Infect Dis* 2026;32(10), 16 Sep 2026)
estimates **case under-ascertainment at ~15% (95% CrI 2.7–31.7%)** — a reporting rate of **~0.85
(0.68–0.97)** — in the first recognised BDBV outbreak, a rural district event with far weaker
surveillance than Kampala 2026 (which ran >40 contacts listed per patient, 3,525 tests for
20 confirmed and nationwide non-trauma-death swabbing). That range **brackets the Uganda case
estimate below** and is the reason the elicited `U_C` was left broadly where it was rather than
shrunk further on elapsed time alone.

Component accounting is used because the CFR route is uninformative at n = 20:

`T_C = 20 + p_prob + U_C`, `T_D = 2 + p_prob + U_C·cfr_u`, `ρ_C = 20/T_C`, `ρ_D = 2/T_D`.

| Component | Value | Evidence | Source |
|---|---|---|---|
| **`p_prob`** — expected number of true BDBV case-and-death events among WHO's **1 probable case / 1 probable death** | **0.70**, 90% [0.30, 0.96] (unchanged) | WHO has carried Uganda at 20 confirmed + 1 probable case and 2 confirmed + 1 probable death in every weekly report from 30 May **through SR 17**, while the MoH dashboard and Africa CDC report only the confirmed 20/2. The repo records that **"all suspected cases in Uganda were reclassified following investigation, so only confirmed and probable cases are reported"** — which argues the probable survived investigation, as does the US CDC's independent 21-case clinical series (10 Sep). Because the same person is one case *and* one death, one probable event is 1/21 of the case total but **1/3 of the death total** | `spread_summary.json` rows 5, 6; `context_summary.json` idx 17; `flexible_summary.json` idx 191 |
| **`U_C`** — symptomatic BDBV infections never captured by any channel (undetected importations) | split-lognormal, median **2.05**, 90% [0.25, 6.50] **[CHANGE vs 9-15: 2.15 → 2.05]** | *For a small U_C:* all **831/836** contacts identified since outbreak start completed 21-day follow-up, 0 remaining; **594/604 alerts verified (98.3%)**; the dashboard's newest row (28 Jul) gives **3,525 persons tested** for a **cumulative positivity of 20/3,525 = 0.57%**, against Ituri's 22.4% and North Kivu's 12.2% in the DRC anchor week; 4 operational labs including mobile labs at Bwera and Arua; >3,028 village health team members trained across 19 high-risk districts; Kaseya (7 Aug): Uganda averaged **>40 contacts listed per patient against ~16–18 in DRC**. The outbreak has been closed **twice**; **93 days have now elapsed since the last confirmed case, 68 since the last discharge, 56 since the national declaration and 28 since WHO's**, with no re-introduction detected, and ECDC's CDTR for week 38 (12–18 Sep) records no new exported case or medical evacuation. *For a non-zero U_C:* 7 points of entry carried **4,357 passengers/day** into Uganda pre-closure against only **2,105 inbound travellers** logged cumulatively; reported non-compliance with the border-market closure; case 2 was **treated for suspected malaria** before recognition; the US CDC series records bleeding in only **17%** of patients; modelled syndromic screening lets **~73%** of infected travellers through; the last case was a **truck driver** on the DRC–Uganda corridor; minor count inconsistencies (831 vs 836 contacts; 5 vs 6 local cases); and the traveller whose infection opened DRC's seventh province transited Rwanda and Uganda without being intercepted. **External benchmark: EID 2007 under-ascertainment ~15% (2.7–31.7%)** | `numerical_data_uganda_numerical_values.csv`; `effectiveness_summary.json` idx 9, 57; `npi_summary.json` idx 14, 16, 36, 54, 60; `spread_summary.json` rows 5, 72; `flexible_summary.json` idx 55, 164, 191, 217; `.../cross_border__poe_passengers__static.csv` |
| **`cfr_u`** — CFR among the never-captured pool | **0.185**, 90% [0.055, 0.40] **[CHANGE vs 9-15: 0.18 → 0.185]** | Enriched in survivors by construction: nationwide **enhanced mortality surveillance with swabbing of non-trauma deaths** ran throughout (184 non-trauma deaths / 40 samples by 27–29 May; **456 / 212 (46%)** by 7 Jun; continuing nationwide through 26 Jul), so a death in an otherwise-undetected case had roughly a coin-flip chance of being swabbed and would then have become confirmed. **Explicit arithmetic with the refreshed benchmark:** at a true BDBV CFR of 0.30 and a 46% post-mortem swab screen, `cfr_u = 0.30·0.54 / (0.30·0.54 + 0.70) = 0.188`; at the EID post-intervention 0.251 it is 0.153 and at the pooled 0.328 it is 0.209 — so 0.185 sits in the middle of the benchmark-implied range instead of being asserted. US CDC (10 Sep) reports **18 of 20 confirmed patients (90%) survived, both deaths among patients with delayed recognition** | `npi_summary.json` idx 54; `flexible_summary.json` idx 191, 192, 217 |

**Treatment of `p_prob`.** It enters as the *expected* number of true BDBV case-and-death events
among the single probable, i.e. classification uncertainty is averaged into the count. The strict
Bernoulli alternative is bimodal and gives ρ_D median 0.632 with 90% [0.461, **0.961**]; that upper
tail over-states how sharply a 2-death total can be pinned down, so the continuous treatment is
used and the Bernoulli variant is reported as a sensitivity (§7).

**Results:** **ρ_C = 0.881** (factor 1.14, 90% 1.04–1.36), **ρ_D = 0.658** (factor 1.52, 90%
1.25–2.11). Implied true totals ≈ **22.7 cases** and ≈ **3.0 deaths**; implied true CFR
**13.4%**, against the reported 10.0% and WHO's own including-probable **14.3%** — a tight
consistency check. ✔ With only 2 reported deaths the death estimand is coarse and must be read as
a rate, not a count.

`reporting_rate = 1.0` is **not** reported for Uganda despite excellent surveillance metrics,
because the porous informal border, the malaria-misdiagnosis channel (17% bleeding), the weakness
of syndromic screening and the unresolved probable case all leave real residual undercount. The
90% upper bound on ρ_C is 0.957, not 1.0. **No new Ugandan case data entered the repo this week** —
the MoH dashboard is now 56 days stale and no source after WHO SR 17 restates the counts — so the
only movements are one more week of clean elapsed time (which shrinks `U_C`) and the new EID
benchmark (which corroborates the level and firms up `cfr_u`).

---

## 6. Why cases and deaths differ, and why the two countries differ

- **Within DRC**, deaths (factor **1.55**) remain better ascertained than cases (factor **2.37**)
  because a death is a discrete, visible event attached to an operating alert/SDB/post-mortem-swab
  pipeline, whereas a surviving mild or moderate case leaves no trace when **only 10.6 contacts are
  identified per case against a CDC target of 20, only 15–20% of new cases are persons previously
  listed as contacts, only ~40% are ever linked to a transmission chain, up to 80% of new cases
  occur outside known contacts, and Africa CDC's own expert group now says contact identification
  reaches "less than 25%" of expected contacts**. That asymmetry is exactly why the delay-adjusted
  CFR (0.510) sits well above both refreshed BDBV benchmarks while the best-ascertained subgroup in
  the outbreak — health-care workers — runs at **28.1%**. **WHO states the ordering itself**: its
  Secretariat treats deaths as the more reliable growth indicator "given higher relative
  ascertainment of fatal outcomes". The gap narrowed slightly this week (2.38/1.58 → 2.37/1.55).
- **Within Uganda the ordering reverses**: cases (factor **1.14**) are better ascertained than
  deaths (factor **1.52**). This is not a broken death-surveillance system — it is small-number
  arithmetic on a documented classification gap. WHO's own count carries one probable death that
  the confirmed series excludes, and one event is **1/3 of a 3-death total but only 1/21 of a
  21-case total**. The undetected-importation channel loads almost entirely onto cases, because
  those importations skew towards recovery and any death among them faced a ~46% chance of being
  caught by nationwide non-trauma-death swabbing.
- **Between countries**, DRC's gap comes from loss of surveillance control in an insecure,
  displacement-affected epidemic spread over seven provinces, two of which transmit little or no
  data; Uganda's much smaller *case* gap comes only from undetected *importations* across a porous
  border, since everything that entered Ugandan surveillance was tracked to completion at >40
  contacts per patient. Uganda's underreporting is **at or below DRC's on both metrics**
  (1.14 ≤ 2.37 on cases; 1.52 ≤ 1.55 on deaths), and the near-equality of the two death factors is
  a coincidence of very different mechanisms — DRC's is a community-death capture problem at scale,
  Uganda's is one unresolved probable death in a total of three.
- **[CHANGE vs 9-15] Net movement: the death channel improved for a second week; the case channel
  stood still because the benchmark moved under it.**
  * *Improving:* the incident community share of confirmed deaths **68.3% → 61.7%** (WHO SR 18:
    75.0% → 68.0%, with facility deaths **+31.9%** — patients reaching care before dying); Ituri
    swab-per-death-alert **66.9% → 71.3%**; North Kivu bed occupancy **150.0% → 98.2%** and the
    share of its patients outside ETCs **49% → 42.9%**; national alert verification **81.7% →
    82.9%**; Ituri ring opening **31.2% → ~62–71%**; contacts listed per case **15.91 → 18.30**
    (fourth consecutive rise); North Kivu test positivity **24.4% → 12.2%**; samples per confirmed
    case **4.55 → 5.17**; laboratory capacity 25 → **26 labs**, 3,180 → **4,700 samples/day**;
    seven health zones with no notification for ~42 days; the anchor week has **no unsplit death
    day**, unlike last week.
  * *Worsening:* **Ituri test positivity 14.1% → 22.4% on a third less testing volume**; WHO SR 18
    records **investigation of validated suspects falling below 100% for the first time (95.6%)**
    and isolation within 24 h **53.2% → 50.4%**; contact follow-up **87.4% → 86.5%** (WHO 86.9% →
    85.6%); the alert series became unstable enough that INSP's own reporting flags it (17 Sep:
    1,329 validated suspects; 18 Sep: 360); **Sud Ubangi transmitted no alert data on three of the
    last six reporting days** and its two community deaths still had no INRB result on 18 Sep;
    Bas-Uélé converts a large alert stream into **zero referrals**; an **eighth Haut-Uélé health
    zone (Dungu) bordering South Sudan** was affected; MSF states that **undetected transmission
    chains appear already established in the main hotspots**; responder strikes (Sud-Ubangi
    doctors, ETC staff) with ECG noting "secondary impacts on surveillance".
  * *Benchmark:* `c_true` **0.380 → 0.365** on the EID ascertainment-adjusted and pooled BDBV CFRs.
    Unweighted mechanistic ρ_C 0.475 → **0.469**, ρ_D 0.652 → **0.661**; posterior ρ_C 0.420 →
    **0.422**, ρ_D 0.631 → **0.644**. **Had `c_true` stayed at 0.380, the case factor would have
    improved to about 2.28 instead of holding at 2.37** — the improvement in the field is real but
    is offset by a better-founded, lower true-CFR benchmark.

## 7. Sensitivity (from `2026-09-22_underreporting-full_model.py`)

One-at-a-time swings on the deterministic median arithmetic:

| Scenario | ρ_C | factor_C | ρ_D | factor_D |
|---|---|---|---|---|
| **BASE** | 0.476 | **2.10** | 0.661 | **1.51** |
| `c_true` 0.281 (WHO health-worker crude) | 0.366 | 2.73 | 0.661 | 1.51 |
| `c_true` 0.251 (EID 2007 post-intervention adjusted) | 0.327 | 3.06 | 0.661 | 1.51 |
| `c_true` 0.328 (pooled BDBV meta-analysis) | 0.428 | 2.34 | 0.661 | 1.51 |
| `c_true` 0.480 (upper benchmark tail) | 0.626 | 1.60 | 0.661 | 1.51 |
| `CFR_adj` 0.4992 (3-day delay) | 0.486 | 2.06 | 0.661 | 1.51 |
| `CFR_adj` 0.5398 (10-day delay) | 0.449 | 2.22 | 0.661 | 1.51 |
| `f` 0.580 (outside-network share, low) | 0.493 | 2.03 | 0.686 | 1.46 |
| `f` 0.750 (outside-network share, high) | 0.458 | 2.18 | 0.637 | 1.57 |
| `ρ_out` 0.480 (swab floor) | 0.410 | 2.44 | 0.569 | 1.76 |
| `ρ_out` 0.819 (two-province pooled swab/alert) | 0.554 | 1.80 | 0.770 | 1.30 |
| `ρ_out` 0.713 (measured Ituri swab/alert) | 0.509 | 1.96 | 0.708 | 1.41 |
| `ρ_out` 0.624 (cumulative death-weighted) | 0.471 | 2.12 | 0.655 | 1.53 |
| No pre-declaration block (`pre` = 1) | 0.485 | 2.06 | 0.677 | 1.48 |
| `resid` = 1 (no residual reporting loss) | 0.522 | 1.92 | 0.725 | 1.38 |
| **External likelihood dropped entirely (MC medians)** | **0.468** | **2.13** | **0.661** | **1.51** |

Uganda, on its two dominant levers (deterministic, base `p_prob` = 0.70, `U_C` = 2.05,
`cfr_u` = 0.185):

| Lever | ρ_C | factor_C | ρ_D | factor_D |
|---|---|---|---|---|
| `p_prob` 0.30 | 0.895 | 1.12 | 0.746 | 1.34 |
| `p_prob` 0.70 (base) | 0.879 | 1.14 | 0.650 | 1.54 |
| `p_prob` 0.96 | 0.869 | 1.15 | 0.599 | 1.67 |
| `U_C` 0.25 (5th pct) | 0.955 | 1.05 | 0.728 | 1.37 |
| `U_C` 6.50 (95th pct) | 0.735 | 1.36 | 0.512 | 1.95 |
| *Bernoulli `p_prob` variant (MC)* | *0.883* | *1.13* | *0.632 (90% 0.461–0.961)* | *1.58* |

(The base rows are median-arithmetic values; the CSV carries the MC posterior medians, which differ
slightly because the median of a product is not the product of medians.)

## 8. Main uncertainties

1. **The external 3–4× estimate remains the dominant lever on ρ_C, and the posterior still does not
   fully adopt it.** Dropping the external likelihood entirely puts ρ_C at ~0.468 (factor **2.13**)
   instead of 0.422 (factor **2.37**) — the largest single-input swing in the run. Taken at face
   value, WHO's 3–4× would imply 22,840–30,460 true cases, above the top of my 90% interval. The
   posterior sits between the internal route and the external statement for three stated reasons:
   (i) the WHO figure rests on indicators to **12 August**, now **37 days** before the anchor, and
   nothing newer has been published; (ii) "the true size of the epidemic" is not defined and may
   include asymptomatic/paucisymptomatic infection, which this estimand excludes — on typical
   ebolavirus subclinical fractions a 3–4× *infection* factor maps to roughly 2.5–3.4× on
   symptomatic cases; (iii) no method, denominator or credible interval is published with any of the
   three statements. The band was widened again this run ([2.00, 4.60] → [1.95, 4.65]) to price the
   further ageing.
2. **`c_true` is now the biggest *internal* lever and it moved this week.** Setting it to the EID
   2007 post-intervention adjusted value (0.251) gives a case factor of **3.06**; the pooled 0.328
   gives **2.34**; the upper tail 0.480 gives **1.60**. The two new benchmarks are better matched
   to the estimand than the 25–51% range they replace — one is explicitly under-ascertainment
   adjusted — but they come from *other* outbreaks with better care access than 2026 DRC, which
   biases them low as a true-CFR anchor for this epidemic; the health-worker anchor (28.1%,
   current to 13 Sep) is a lower bound for the opposite reason. The 0.365 median is a judgement
   between them, and it is the reason the case factor did not improve this week.
3. **Ituri's test positivity rose to 22.4% while its case count fell.** That combination is the
   classic signature of a narrowing net rather than falling incidence, and it sits directly against
   the "encouraging signs in Ituri" narrative. It is priced into ρ_C's lower tail and into the
   decision not to let falling confirmations raise ρ_C, but if Ituri's decline is largely a
   detection artefact the case rate here is too high.
4. **`ρ_out` for DRC deaths** remains the weakest-evidenced input and the dominant lever on ρ_D
   (0.480 → 0.819 moves the death factor 1.76 → 1.30). The routes disagree by up to 26 points —
   direct Ituri 0.713, direct two-province pooled 0.819, cumulative-weighted 0.624, consistency
   inversion 0.728, Mongbwalu floor 0.559 — and all the direct ratios have *all-cause death alerts*
   in the denominator, so they bound rather than measure the quantity. The three numbers that
   quantify the stage they cannot see (49% of affected zones with a burial team, 72% of validated
   alerts lab-tested, North Kivu notifying 54.2% of expected community alerts) are all unchanged,
   which is why the median moved only +0.010 against a +0.044 move in the headline ratio.
5. **Two of six anchor-week days publish no Ituri burial denominator.** 16 and 17 September carry
   only risk-communication figures, so the Ituri swab ratio rests on four days. North Kivu's
   near-100% ratio remains the most flattering and most fragile number in the run, for the same
   reason as last week: its denominator may count only the alerts that reach the pillar.
6. **The alert and contact series became unstable enough to distrust week-on-week.** 2,819 alerts
   with 1,329 validated suspects on 17 September against 1,852 alerts with 360 the next day; the
   national contact denominator moving ±8% a day while each report calls the rate stable; Bas-Uélé
   converting 84 alerts into zero referrals. `resid` = 0.912 is a judgement about how much of the
   true national total those gaps hide, not a measurement.
7. **Africa CDC's ECG says contact identification reaches "less than 25%" of expected contacts,
   while the repo-derived per-case measure has risen for four straight weeks.** The two are
   different measures on different denominators and are not reconciled anywhere in the repo. If the
   ECG figure is the better one, ρ_C is too high.
8. **The outbreak's start date is contested in two directions.** WHO's February 2026 framing
   (genomic; US CDC back-inferred 19 February) and the medRxiv 19 April back-calculation cannot
   both be right, and neither gives a pre-declaration case count. If a substantial ancestral
   pre-declaration epidemic is confirmed, both DRC rates fall further.
9. **Sud Ubangi and Bas-Uélé are still largely invisible.** Sud Ubangi transmitted no alert data on
   three of the last six reporting days, and the two community deaths it reported still had no INRB
   result on the anchor day. Whatever those provinces are missing is in `resid`'s lower tail, not
   in a measurement.
10. **Uganda is a closed chain assessed from an ageing record.** The MoH dashboard has not been
    updated in 56 days; no source after WHO SR 17 (data to 6 Sep) restates the counts; and the
    institutional disagreement over the last-case date (21 June vs 16 July) is unresolved. The
    estimate rests almost entirely on `p_prob`, `U_C` and `cfr_u`, none of which can be checked
    against a new observation, and with only 2 reported deaths the death row is a rate, not a
    count. The new EID 2007 benchmark corroborates the case level but is a different outbreak.
11. **Uganda's inclusion is a judgement.** Its outbreak is formally ended; under a strict
    "active/ongoing transmission" filter only DRC would appear. It is retained because the brief
    names cross-border Uganda and because the terminal undercount of a closed chain is a
    well-defined quantity — but the rows should be read as *final* ascertainment, not as a live
    nowcast.

## 9. Self-check

`reasoning/2026-09-22_underreporting-full_selfcheck.py` re-reads the written CSV and verifies:
header exactly `forecast_date,anchor_date,country,metric,quantity,median,lo50,hi50,lo90,hi90`;
12 rows, 6 per country; `reporting_rate ∈ (0,1]`, `underreporting_rate ∈ [0,1)`,
`underreporting_factor ≥ 1` on every cell; `lo90 ≤ lo50 ≤ median ≤ hi50 ≤ hi90` on every row;
cross-quantity coherence `underreporting_rate = 1 − reporting_rate` and
`underreporting_factor = 1/reporting_rate` for the median and **both** bounds with the tails
correctly flipped; rates at 3 dp and factors at 2 dp; cases ≠ deaths within each country and
countries differentiated; no `reporting_rate = 1.0`; `forecast_date = 2026-09-22`; anchors
2026-09-18 (DRC) and 2026-09-06 (Uganda); no `horizon` or `days_from_anchor` column; and, added
for this run, **Uganda's underreporting factor ≤ DRC's on both metrics** (cases 1.14 ≤ 2.37;
deaths 1.52 ≤ 1.55). **ALL CHECKS PASSED.**
