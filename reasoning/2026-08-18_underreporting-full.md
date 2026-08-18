# Underreporting (ascertainment) nowcast — 2026 Bundibugyo virus disease outbreak

**forecast_date:** 2026-08-18 (run context)
**Output CSV:** `forecasts/underreporting/2026-08-18_full.csv` (12 rows = 2 countries × 2 metrics × 3 quantities)
**Scripts:**
`reasoning/2026-08-18_underreporting-full_cfr-deconvolution.py`,
`reasoning/2026-08-18_underreporting-full_model.py`,
`reasoning/2026-08-18_underreporting-full_selfcheck.py`
**Prior run consulted as a prior, not copied:** `reasoning/2026-08-11_underreporting-full.md`.
Changes against it are flagged **[CHANGE vs 8-11]**.

**Estimand.** `reporting_rate` (ρ) = reported **laboratory-confirmed** count at `anchor_date`
divided by the **true** cumulative number of symptomatic BDBV cases (cases) / deaths in BDBV cases
(deaths) occurring on or before that date. This is a **present-state nowcast of the permanent
undercount** — events never captured — and is distinct from late-reporting backfill. It is **not**
a +1..+4-week forecast of counts, regime or spillover; there is no `horizon` column.

**Case definition of the target.** "Cases" = symptomatic disease meeting the national case
definition; asymptomatic/paucisymptomatic infection is **excluded** from the denominator.
"Reported" = the confirmed count only, which is what the repo series carries; epi-linked unswabbed
**probable** cases and deaths are therefore part of the *true* total but not of the *reported*
total, and that is a quantified part of the gap in both countries.

**Headline result**

| Country | Metric | ρ (median) | 50% | 90% | underreporting factor |
|---|---|---|---|---|---|
| DRC | cases | 0.439 | 0.390–0.494 | 0.326–0.583 | **2.28** (90% 1.72–3.07) |
| DRC | deaths | 0.640 | 0.595–0.686 | 0.533–0.752 | **1.56** (90% 1.33–1.88) |
| Uganda | cases | 0.861 | 0.806–0.916 | 0.697–0.952 | **1.16** (90% 1.05–1.43) |
| Uganda | deaths | 0.656 | 0.591–0.710 | 0.465–0.797 | **1.52** (90% 1.25–2.15) |

Movement against 8-11: DRC cases 2.27 → **2.28** (flat), DRC deaths 1.60 → **1.56** (better),
Uganda cases 1.17 → **1.16**, Uganda deaths 1.54 → **1.52**.

---

## 1. Countries in and out

| Country | Status in repo | In estimate? | Why |
|---|---|---|---|
| **DR Congo** | `status: active`, last confirmed case **2026-08-15**, now **six** provinces (Ituri, North Kivu, Haut-Uélé, Tshopo, South Kivu and — new on 12 Aug — **Bas-Uélé**), **55 of 151 health zones** | **Yes** | Sustained, still-expanding community transmission; record daily confirmations (118 on 11 Aug) in the anchor week |
| **Uganda** | `status: ended` — MoH declared the outbreak **over on 28 July 2026**; 20 confirmed (15 imported + 5 local), last confirmed case **2026-06-21**, 0 active contacts, counts re-affirmed unchanged by Africa CDC through brief No. 83 (reporting date **8 Aug**) | **Yes, with a status caveat** | Not a single imported case: a documented **local secondary chain** of 5 cases including health workers and the driver of the index case. Transmission is no longer ongoing, so this is a **terminal (final) cumulative** ascertainment estimate for a closed chain, not a live one. Retained because the brief names cross-border Uganda and because the final undercount is a well-defined quantity |
| France | `status: silent`; 1 imported case (an ALIMA intensivist symptomatic on a flight, notified 24 Jun 2026), recovered and discharged 4 Jul, **no secondary transmission** among the five traced flight contacts | **No** | Single imported/recovered case — excluded per the brief |
| Germany | 1 **medevac** (US humanitarian worker, Frankfurt high-isolation unit); does not appear in WHO's country summary table | **No** | Single medevac-only case — excluded per the brief |

Sources: `data/spread-summaries/spread_summary.json` rows 0, 5, 41, 58, 67;
`data/context-summaries/context_summary.json` idx 186 (Bas-Uélé).

## 2. Anchors and reported counts (all in-repo)

| Country | `anchor_date` | Confirmed cases | Confirmed deaths | Recovered | Source |
|---|---|---|---|---|---|
| DRC | **2026-08-15** | **4,945** | **2,325** | 1,040 | `data/processed/DRC_numerical_data_daily.csv` last row; `..._metadata.json` `insp_fallback` records INSP **SitRep N°093** (`insp.cd/sitrep-n093-mvebdb-15-08-2026/`); independently restated in `spread_summary.json` row 0 |
| Uganda | **2026-07-28** | **20** | **2** | 18 | `data/processed/uganda/numerical_data_uganda_numerical_values.csv`; metadata `dashboard_as_of_date: 2026-07-28` — also the end-of-outbreak declaration date |

Per-country anchors, because the two national reporting streams have different as-of dates (DRC
3 days behind `forecast_date`; the Ugandan MoH dashboard is stale — metadata records
"Updated 21 days ago" — and has published nothing since the declaration). Uganda's anchor is
**kept at 2026-07-28** rather than advanced to the 8 Aug Africa CDC brief, because the later
figures are explicit carry-forwards of a closed outbreak ("retained only as historical cumulative
totals for continental reporting"), not a fresh national count. Nothing in the estimate depends on
this choice; the counts are identical either way.

Derived at the DRC anchor: crude confirmed CFR = 2325/4945 = **0.4702**; resolved-case CFR =
2325/3365 = **0.6909**; share of confirmed cases with a known outcome = 3365/4945 = **0.6805**.

### 2a. Data repairs applied to the refreshed DRC series **[NEW this run]**

The refreshed `DRC_numerical_data_daily.csv` contains three unusable or mislabelled rows. All are
handled explicitly in `2026-08-18_underreporting-full_cfr-deconvolution.py`:

* `2026-08-05` — cases/deaths blank (only the under-investigation column parsed) → **dropped**.
* `2026-08-06` — a **parse artefact**: the extractor captured the sitrep's *daily increments*
  (5 cases, 53 deaths, 3 recovered, 2 in isolation) into the *cumulative* columns → **dropped** by
  the monotonicity filter.
* `2026-08-12 / 13 / 14` — **column swap [NEW]**. The metadata `insp_gap_fallbacks` grid parser
  wrote the cumulative **death** counts into `national_cumulative_recovered_cases`
  (2,184 / 2,214 / 2,272) and something else entirely into the death column (634 / 749 / 777).
  INSP SitReps 090/091/092 as summarised in `spread_summary.json` row 0 state
  "4,665 confirmed cases and **2,184** confirmed deaths", "4,727 … **2,214**", "4,843 … **2,272**",
  and those values interpolate monotonically between 2,128 (11 Aug) and 2,325 (15 Aug), whereas
  634/749/777 do not fit either series. The three death values are therefore **repaired** from the
  in-repo spread summary before the deconvolution. Using the CSV as-is would have driven the crude
  CFR through a spurious 40-point collapse and back.

**Anchor validation.** SitRep 093 reports **101 new confirmed cases** on 15 Aug while the
cumulative rises by **102** (4,843 → 4,945); INSP footnotes the difference explicitly — a Makiso
(Tshopo) case recorded on 14 Aug had been **omitted from SitRep 092's cumulative** and was restored.
So the anchor row is a documented, reconciled accumulation, and it sits **24 days clear** of the
22 Jul harmonisation.

**Reconciliation on matching dates.** `other_findings_summary.json` idx 8 records that AP copy
carried by ABC News and NBC News (17 Aug) attributes "the latest cumulative pair" to Congolese
government data with a 24-hour increment of **101 new cases and 33 deaths**, and in the same story
cites WHO for a record weekly **579 cases and 304 deaths**. Both reconcile to the repo series once
scope is fixed: INSP's 15 Aug increment is exactly **101 new cases** and **33 confirmed community
deaths** (of 53 confirmed deaths in total — AP drops the "community" qualifier), and the repo's own
6-day step 9→15 Aug is **+564 cases / +314 deaths**, within a reporting day of WHO's weekly pair.
Per the reconciliation rule the **WHO/INSP-aligned repo series is used** throughout; aggregator
figures are cross-checks only. Earlier government-communication figures (3,442/1,521 for 30 July,
against WHO's 3,605/1,587 for the same day) are discarded as less authoritative.

## 3. Method

**(a) CFR deconvolution / severity-based ascertainment**, as implemented in the Epiverse-TRACE
`cfr` R package (`cfr::cfr_static`, `cfr::estimate_ascertainment`,
<https://cran.r-project.org/web/packages/cfr/vignettes/cfr.html>, re-verified this run — the
vignette cites **Nishiura H, Klinkenberg D, Roberts M, Heesterbeek JAP, "Early Epidemiological
Assessment of the Virulence of Emerging Infectious Diseases", PLoS ONE 2009;4(8):e6852** for the
delay correction, and demonstrates `estimate_ascertainment()` returning ~73% ascertainment for the
1976 Ebola outbreak under an assumed 0.7 baseline severity, i.e. ascertainment = baseline severity
÷ delay-adjusted CFR):

  `u_T = Σ_i c_i F(T−i) / Σ_i c_i`,  `CFR_adj = D_T /(C_T · u_T)`, F = CDF of the report-to-death delay.

That standard inversion implicitly assumes deaths are perfectly ascertained; here it is generalised
through the coherence identity, which keeps the two metrics tied together instead of set
independently:
`c_true = D_true/C_true = CFR_adj · ρ_C/ρ_D`  ⇒  **`ρ_C = (c_true / CFR_adj) · ρ_D`**.

**(b) Capture–recapture benchmarks** for the death / case-finding channels (external, cited, used
as plausibility checks and as priors on mechanism — not as inputs):
- **Gignoux E, et al. Emerg Infect Dis 2015;21(12):2265–7** (Montserrado County, Liberia,
  1 Jun–14 Aug 2014): two-source Chapman CRC on the MoHSW investigation database (227) and the
  ELWA ETU registry (99), 25 in both, **301 unique recorded cases → 876 (95% CI 608–1,143)**, i.e.
  a **2.91× undercount (CI 2.02–3.80×)**. Re-verified this run from
  <https://pmc.ncbi.nlm.nih.gov/articles/PMC4672419/> (202 MoHSW-only + 74 ETU-only + 25 both = 301).
- **Rothstein JD, et al. Emerg Infect Dis 2021;27(12)** (unilist CRC, Beni Health Zone, DRC,
  31 Jul 2018–26 Apr 2020): contact-tracing sensitivity **99% (95% CI 0.99–0.99)** for
  case-patients *with any contacts* but only **49% (95% CI 0.43–0.55)** for case-patients *with
  infected contacts*. <https://wwwnc.cdc.gov/eid/article/27/12/20-4958_article>.
- The outbreak's **own** in-repo record review (Mongbwalu, §4a).

**(c) Delay distribution.** Gamma, means 3–10 d (sd scaled), because the DRC series is dated by
**confirmation/report**, not symptom onset, so confirmation-to-death is shorter than onset-to-death.
In-repo anchor: WHO (data to 2 Aug) reports a **median interval of eight days from symptom onset to
death, with almost half of deaths occurring within the first week of illness**
(`context_summary.json` idx 141). A 5-day central confirmation-to-death mean is well supported.

**(d) True-CFR benchmark (labelled).** **BDBV historical CFR 25%–51%** — Boatemaa, Osei & Forkuo,
PRISMA-ScR scoping review of 100 studies (4,379 records screened), *BMC Infect Dis*, 9 Jul 2026,
recorded in `data/web_research/flexible_summary.json` idx 24; independently corroborated there by
**US CDC MMWR, 11 Jun 2026 (25%–50% in the 2007 and 2012 BDBV outbreaks)**.

**(e) Confirmed-versus-total benchmark (context only, labelled).** **ECDC CDTR week 33
(14 Aug 2026)** records the 2018–2020 North Kivu/Ituri outbreak as **3,470 cases = 3,317 confirmed
+ 153 probable**, i.e. confirmed/total = **0.956** in a far better-ascertained Ebola response
(`flexible_summary.json` idx 103). This is *not* added as a separate term — epi-linked unswabbed
deaths are already inside `ρ_out` — but it fixes the scale: even a well-run response leaves ~4–5%
of its recorded total outside the confirmed count, and this response's post-mortem swab coverage
(65% of Ituri death alerts) is nowhere near that.

**(f) Monte Carlo.** 800,000 joint draws over all inputs (seed 20260818). The WHO stated case
multiplier enters as an **importance-weighting likelihood** on ρ_C so that ρ_C and ρ_D stay jointly
coherent through the identity. Uganda uses a component-accounting route instead (§5) because the
CFR route is uninformative at n = 20 (2 deaths in 20 cases gives an exact binomial 95% CI of
1.2%–31.7%, spanning the whole benchmark).

**(g) Prior elicitation.** Priors are elicited as (median, 5th, 95th) with **asymmetric** intervals,
sampled as a **two-piece ("split") normal** on the logit/log scale so the median and *both* stated
bounds are reproduced exactly. All 12 bounded priors verified in the self-check (max deviation
< 0.006 on probabilities, < 2% relative on positive-support priors).

Not used as inputs, recorded only as context: the WHO stochastic SEIRD study (Chamla et al.,
*Lancet Infect Dis*, 25 Jun 2026), the US CDC branching-process MMWR scenarios (11 Jun 2026), and
the live epiforecasts `BVDOutbreakSize` Bayesian ascertainment nowcast (`flexible_summary.json`
idx 29) — methodological comparators only; no figure was taken from them, per the "no web figures
for the current outbreak" rule.

---

## 4. DRC — signal by signal

### 4a. Deaths (ρ_D)

Mechanistic decomposition `ρ_D = [(1−f)·ρ_etc + f·ρ_out] · resid · pre_D`, where `f` is the true
share of deaths occurring **outside** the designated ETC/transit network.

| Signal | Value at/near the anchor | Source | Direction / magnitude |
|---|---|---|---|
| **Outside-network death share `f`** | INSP national community share among confirmed deaths, day by day: 34/51 (9 Aug), 31/50 (10 Aug), 50/67 (11 Aug), 28/53 (12 Aug), 14/30 (13 Aug), 38/58 (14 Aug), 33/53 (15 Aug) — **pooled 228/362 = 63.0%**, against 120/181 = 66.3% pooled 1–5 Aug. Africa CDC's Kaseya: **67%** for the week to 7 Aug. WHO cumulative observed share **55.4%** (2 Aug). North Kivu is now the counter-example: **64.7% (11 Aug), 75.5% (12 Aug)** of its death *alerts* arise in health-care establishments, only 16–21% in the community | `context_summary.json` idx 141; `effectiveness_summary.json` idx 12 | **0.65**, 90% [0.56, 0.74] **[CHANGE vs 8-11: 0.67 → 0.65]**. The observed share is a *lower* bound on the true `f` (because ρ_out < ρ_etc, missed deaths are disproportionately outside), so the median sits above the pooled 63.0%; it is tempered by WHO's note that ~**30% of "community deaths" occur in non-designated health facilities**, which North Kivu's alert breakdown now corroborates directly |
| **In-network death capture `ρ_etc`** | North Kivu tracks intra-treatment-centre mortality patient-by-patient (**39% on 8–9 Aug, 40% on 10 Aug, 42% on 11 Aug**); Ituri counts its ETC deaths individually (130 of them still "to be allocated" **by health zone** on 15 Aug — a mapping gap, not a counting gap) | `context_summary.json` idx 95, 17 | **0.955**, 90% [0.895, 0.99] **[CHANGE vs 8-11: 0.96 → 0.955]**. Small residual loss: **Bas-Uélé files no tables at all**, Tshopo marked "not available" on 13–14 Aug, four Haut-Uélé health zones without consolidated data on 15 Aug, North Kivu carrying 13–18 patients lost to follow-up |
| **`ρ_out`** — direct route | Ituri **post-mortem swabs per death alert**: 50/82 (8 Aug), 77/85 (9 Aug), 52/92 (10 Aug), 42/64 (11 Aug), 50/88 (12 Aug), 40/77 (13 Aug), 69/95 (14 Aug) — **pooled 380/583 = 65.2%**, identical to the 65.2% pooled 1–7 Aug. SDB completion over the same days **467/583 = 80.1%**. At the points of control on 15 Aug, 3 of 4 intercepted bodies (75%) were swabbed | `npi_summary.json` idx 4; `context_summary.json` idx 19 | Recent-period central ~**0.65**, and now **stable rather than improving** |
| **`ρ_out`** — cumulative weighting | The estimand is **cumulative**. **999 of the 2,325 cumulative deaths (43.0%)** accrued on or before 20 Jul under a worse regime (~0.54), 57.0% after (~0.65) ⇒ `0.430×0.54 + 0.570×0.65 = 0.603` | repo series; `npi_summary.json` idx 4 | The recent-regime weight has risen from 47.9% to 57.0% in a week, which is most of why ρ_out edges up |
| **`ρ_out`** — cumulative internal-consistency route | Inverting `g = f·ρ_out /[f·ρ_out+(1−f)·ρ_etc]` on WHO's **cumulative** observed share `g = 0.554` at f = 0.65: `ρ_out/ρ_etc = [g/(1−g)]·[(1−f)/f] = 1.2422 × 0.5385 = 0.6689`, so with ρ_etc = 0.955, **ρ_out ≈ 0.639** | `context_summary.json` idx 141 | Independent of the swab ratios; lands slightly above the cumulative-weighted route |
| **`ρ_out`** — floor and coverage gaps | Mongbwalu retrospective review, 1 Apr–14 May 2026: 256 records, **57 hospital deaths**; a meeting of five health-area nurses surfaced **45 further community deaths never notified** ⇒ notification rate 57/102 = **0.559** at outbreak onset. Against that: burial-pillar reporting completeness **10 of 29 health zones (34%)**; SDB failures/refusals at Mangala (10 on 10 Aug), Komanda (4), Rwampara, Nia-Nia, Tchomia, Mungamba; North Kivu SDB failures at Kitovo and Butuhe (11 Aug) and Kazebere (14 Aug); a **positive body removed by the community** at the Misebere family cemetery (Katwa, 10–11 Aug) and **youths handling bodies and coffins** in Kyaghala and Mizebere (Butembo, 11 Aug), prompting a public appeal by the Bishop of Butembo-Beni (16 Aug); Haut-Uélé SDB **paralysed at Wamba** by the Red Cross suspension (11 Aug), PPE stockout at Pawa, no permanent vehicle for the burial teams (15 Aug); Tshopo **head covers and surgical masks at zero**, chlorine 349 kg against a 1,800 kg requirement (15 Aug) | `context_summary.json` idx 13, 182, 183, 184, 191; `acceptance_summary.json` idx 13; `npi_summary.json` idx 4 | **Median 0.60, 90% [0.45, 0.77]** **[CHANGE vs 8-11: 0.59 → 0.60]**. The alert denominators are **all-cause death alerts**, so these ratios bound capture *given an alert*; the never-alerted clandestine-burial fraction is outside the measure entirely, which is what the lower tail carries |
| **Residual national reporting loss `resid`** | The sixth province, **Bas-Uélé**, "does not transmit surveillance data": absent from the 12 Aug alert table, every alert indicator "not available" on 13 and 14 Aug — INSP says explicitly that its epidemiological picture cannot be monitored *from the outset of its involvement*. Tshopo also "not available" on 14 Aug; Haut-Uélé transmitted no consolidated contact data on 15 Aug (four health zones silent); the reports of 12 and 13 Aug carried **84 then 98 Ituri treatment-centre deaths unallocated**, 130 by 15 Aug; a confirmed Makiso case **dropped out of SitRep 092's cumulative** and had to be restored; INSP's epi curve rests on only **3,066 of 3,874 confirmed cases with vital status and onset date (79.1%)** at the last published count; INSP's standing footnote since 25 May: **"deaths among confirmed cases are underestimated because diagnostic confirmation is late"** | `context_summary.json` idx 17, 186 | **0.92**, 90% [0.845, 0.985] **[CHANGE vs 8-11: 0.925 → 0.92]** — marginally worse: a whole province is now inside the outbreak and outside the surveillance stream |
| **`pre_D` — pre-declaration block** | Two in-repo-cited analyses now **disagree**. (i) WHO (10 Aug) dates the start to **February 2026** on genomic sequencing, with early cases misattributed to malaria and typhoid and testing focused on the Zaire species; INRB BEAST **tMRCA 8 Mar 2026 (95% HPD 1 Feb – 5 Apr)**, doubling time 11.7 d. (ii) **[NEW this run]** a medRxiv back-calculation (Verheyden & Mudogo, 12 Aug 2026) places transmission onset at **19 April 2026 (95% HDI 9–27 Apr)** with only **4–13 circulating cases at the 5 May alert and ~20–38 by the 15 May declaration** — a pre-declaration block of well under 1% | `other_findings_summary.json` idx 22; `effectiveness_summary.json` idx 23; `flexible_summary.json` idx 0, 1, 67, 87 | **0.970**, 90% [0.930, 0.992] **[CHANGE vs 8-11: 0.965 → 0.970]** — see the sizing note below |

**Sizing `pre_D` / `pre_C` honestly.** The February-start finding matters epidemiologically — routine
surveillance and laboratory triage failed for ~3 months — but its *arithmetic* contribution to the
**cumulative** undercount is small, because exponential growth back-loads cumulative incidence.
From tMRCA 8 Mar to the 15 May declaration is 68 days = 5.8 doublings at 11.7 d; from tMRCA to the
15 Aug anchor is 160 days = 13.7 doublings, so pure phylodynamic back-extrapolation puts the
pre-declaration block at `2^5.8 / 2^13.7 ≈ 0.4%` of the total. In-repo evidence pushes it up (the
Mongbwalu review's 45 unnotified community deaths for 1 Apr–14 May, against 4 confirmed deaths
*nationally* on 14 May; a medRxiv preprint citing an unpublished retrospective investigation with
>500 suspected events from mid-January) and the new back-calculation pushes it back down. Net: a
**few per cent**, larger for deaths (the review documented unnotified *deaths* specifically) than
for cases ⇒ `pre_D` 0.970, `pre_C` 0.975. Removing the block entirely moves the death factor
1.55 → 1.50 and the case factor 2.13 → 2.08 (§7), so it remains a real but second-order lever.

**Arithmetic at the medians:** `(1−0.65)·0.955 + 0.65·0.60 = 0.3343 + 0.3900 = 0.7243`;
`× 0.92 = 0.6663`; `× 0.970 = 0.6463`. Monte Carlo median (unweighted) **0.6486**; after the joint
WHO weighting (which correlates ρ_D with ρ_C through the identity) the posterior median is
**ρ_D = 0.640** (factor 1.56).

### 4b. Cases (ρ_C)

Delay-adjusted CFR from `2026-08-18_underreporting-full_cfr-deconvolution.py`
(sitrep dates 2026-05-14 → 2026-08-15 interpolated to a daily grid and differenced; the repairs of
§2a applied):

| delay mean (sd) | u_T | CFR_adj as-reported | CFR_adj de-harmonised |
|---|---|---|---|
| 3 (2.5) | 0.9305 | 0.5052 | 0.5052 |
| 4 (3.0) | 0.9120 | 0.5155 | 0.5155 |
| **5 (4.0)** | **0.8945** | **0.5256** | **0.5255** |
| 6 (4.5) | 0.8768 | 0.5362 | 0.5360 |
| 8 (6.0) | 0.8426 | 0.5579 | 0.5572 |
| 10 (7.0) | 0.8085 | 0.5815 | 0.5797 |

Central **CFR_adj = 0.5255** (mean of the two 5-day treatments), full range 0.505–0.582; carried as
split-lognormal (median 0.5255, 5–95% 0.500–0.585). Sanity: it sits between the crude 0.470 and the
resolved-case upper bound 0.691. ✔ **[CHANGE vs 8-11: CFR_adj 0.499 → 0.5255]** — and this is the
single largest mover of the week. It rose for *two* compounding reasons: the crude CFR rose
(0.455 → 0.470) **and** `u_T` fell (0.911 → 0.894) because daily confirmations accelerated from
~59/day over 4–8 Aug to ~94/day over 9–15 Aug (record 118 on 11 Aug), so a larger share of the
series has no resolved outcome yet.

| Signal | Value at/near the anchor | Source | Direction / magnitude |
|---|---|---|---|
| **Elevated delay-adjusted CFR vs benchmark** (primary) | `CFR_adj = 0.5255` (0.500–0.585) against a BDBV benchmark of **25%–51%** | benchmark: `flexible_summary.json` idx 24 | CFR_adj has now moved **above the top** of the benchmark, where last week it sat at the top ⇒ more missed milder cases |
| **`c_true` internal anchor** — best-ascertained subgroup | INSP frontline-personnel register, Ituri 5 Aug: **141 confirmed, 43 deaths, 71 recovered, 24 hospitalised** ⇒ crude CFR 30.5%, **resolved-case CFR 43/114 = 37.7%**. The register has **not been refreshed** since (a new provider was admitted at Isiro on 14 Aug; a doctor of the Lita referral hospital appears among Ituri's 116 admissions of 15 Aug). North Kivu **intra-treatment-centre mortality 39% → 42%** over 8–11 Aug | `context_summary.json` idx 1, 95 | Health workers are the subgroup with near-complete case ascertainment (occupational monitoring, testing on symptom onset) and their ~30–38% CFR sits far below the national confirmed 47.0%. `c_true` median **0.38**, 90% [0.28, 0.50] (unchanged; the rising intra-ETC mortality supports the upper half but is itself a late-detection artefact) |
| **WHO's own stated multiplier** (external likelihood) | WHO DG: true cases "could be **more than double**" the government figures (Al Jazeera 25 Jul); WHO estimating the true scale at **"two to four times"** official (STAT/AP 22 Jul) | `other_findings_summary.json` idx 1 | Split-lognormal on the factor, median **2.8**, 90% [1.70, 4.80] ⇒ ρ_C 0.21–0.59. **Now 24–27 days stale and again NOT refreshed in this run's web pass** — the interval is widened further for that **[CHANGE vs 8-11: 90% 1.80–4.60 → 1.70–4.80]**, but it is retained at full weight as the conservative choice |
| **Contact identification — the binding gap, now quantified twice [KEY]** | Africa CDC (10 Aug) states outright that the published follow-up rate "**overstates true coverage**": the 82.7% is the share of the **16,862 currently listed** contacts being seen, while the expected number for the **1,958 cases of the previous three weeks is 78,000–118,000** (40–60 per case), so the **actual contact-tracing rate is 12–18% of expected**, at about **8 contacts listed per case**. By 15 Aug the listed denominator has grown to **24,383** for **1,745** cases in the previous three weeks = **14.0 per case**, i.e. **23–35% of expected**. Kaseya (7 Aug): "contact lists do not mean anything because they are not accurate", ~10 per patient in DRC against **>40 in Uganda**. EconomieMatin (3 Aug) gives ~13,000 of ~130,000 (≈10%) | `context_summary.json` idx 180, 18; `npi_summary.json` idx 3; `other_findings_summary.json` idx 0 | **[CHANGE vs 8-11]** The prior run had only the qualitative "~10 vs >40 per patient". Now there is an explicit denominator and a **measurable improvement** (12–18% → 23–35% of expected) — still an order of magnitude short of the Rothstein benchmark (99% CRC sensitivity for case-patients with any contacts). **Upward pressure on ρ_C, but from a very low base** |
| **Contact follow-up on its own denominator** | 84.6% (8 Aug), 86.7% (9 Aug), 82.7% (10 Aug), 82.4% (11 Aug), 84.2% (12 Aug), 82.6% (13 Aug), 83.2% (14 Aug), **85.3% (15 Aug, 20,791/24,383)**; Ituri 89.8%, Tshopo 100%, North Kivu 79.0%, **Haut-Uélé 61.8%** with four health zones not reporting | `npi_summary.json` idx 3; `context_summary.json` idx 18 | Used **directionally only**: Africa CDC itself says this denominator is the wrong one |
| **Cases arising outside monitored contacts** | **60–70%** (AP/ABC 15 Aug, Kaseya; also 5 Aug, 6 Aug, 10 Aug) against **>80%** (Irish Times 4 Aug; Mongabay 3 Aug citing WHO). No outlet reconciles them; Outlook India (14 Aug) quotes WHO warning that "transmission is occurring faster than case detection and isolation" | `effectiveness_summary.json` idx 0; `other_findings_summary.json` idx 0 | Unchanged and unreconciled. Used directionally |
| **Testing — net widening again, positivity flat** | National samples analysed / confirmations: **400/85 (21.3%)** 8 Aug, **405/87 (21.5%)** 9 Aug, **376/78 (20.7%)** 10 Aug, **516/118 (22.9%)** 11 Aug; Ituri **249/80** 12 Aug, **284/57** 13 Aug, **336/93** 14 Aug, **288/89 (30.9%)** 15 Aug. Volumes are up ~20–25% on the 326–400/day of 6–7 Aug. But **only 1 of Haut-Uélé's 13 planned laboratories** is operational, the Rwampara/Fataki/Bambu-mine/Boga/Mambasa proximity labs are still "being installed" (INSP's 7th-ranked challenge, stated impact "long confirmation delays and undetected transmission"), and **Tshopo transmitted no laboratory data at all** on 3, 4, 7 and 8 Aug | `npi_summary.json` idx 5; `context_summary.json` idx 29 | **[CHANGE vs 8-11]** modestly **positive** — the net is widening again after a week of plateau — but positivity is not falling with it, which is what a genuinely widening net would produce |
| **Provincial CFR heterogeneity** | **North Kivu 67.9% (8 Aug) → 68.3% → 69.4% → 69.9% (11 Aug)**, the highest in the country, against **42.8–43.5% in Ituri**; Tshopo 71.4%, Haut-Uélé ~58%, South Kivu 33.3%, Bas-Uélé 100% (its single case was a **post-mortem community-death confirmation**). INSP reads the ~26-point NK–Ituri gap as "very late detection" and, from mid-July, explicitly as "compatible with late detection of cases and **under-notification of less severe forms**" | `context_summary.json` idx 95; `spread_summary.json` row 67 | The gap **widened** over the week. A medRxiv beta-binomial analysis (30 Jul) concludes health-zone CFRs "index surveillance heterogeneity, ascertainment and administrative reporting rather than biological severity" — i.e. this signal reads as ascertainment, which is how it is used |
| **Geographic expansion into worse-ascertained ground** | Sixth province **Bas-Uélé** (Buta HZ, 12 Aug, a community death confirmed post-mortem, symptom onset 1 Aug — an **11-day detection lag on the province's index case**); **Tshopo health zone** newly affected 13 Aug; 55 of 151 health zones. Growing insecurity at Baego (Bafwasende, Tshopo, 15 Aug). Haut-Uélé IPC scores **29–68%**, four facilities below 50%, "proven risk of exposure in six structures" | `spread_summary.json` rows 67, 70; `context_summary.json` idx 185, 189 | The growth front is the least-ascertained ground, and one whole province is outside the alert stream. Downward |
| **Care-seeking and access barriers** | Responder-pay strike **closed the Nizi treatment centre** and suspended activity at Kasenyi from 12–13 Aug after >3 months unpaid (AP/ABC 15 Aug; Radio Okapi 14 Aug); non-payment of the police assigned to the Katwa and Kitatumba centres (12–15 Aug); a health centre in Butsili (North Kivu) **threatened with arson** and secured on 9 Aug; four health facilities burned in Butembo with seven further attempts prevented, "almost every day" (REHDO, 12 Aug); persistent rumour in Katwa that "infected" Ebola tablets are being distributed (15 Aug); AP (15 Aug) reports responders lacking basic PPE and buying supplies themselves; seven of Ituri's 116 admissions on 15 Aug arrived **in an advanced phase of illness** | `effectiveness_summary.json` idx 28, 11; `context_summary.json` idx 179, 181, 187, 190, 141; `other_findings_summary.json` idx 29 | All push ρ_C down and widen the case–death gap: a death is a visible event attached to an alert/burial pipeline; a surviving mild case leaves no trace |
| **Mobility corroboration** | Flowminder/Vodacom short-trip outflow from the Mongbwalu epicentre concentrates on **Lita (21.6), Nizi (16.3), Bambu (12.0), Kilo (7.4), Nyankunde (6.8)** — precisely the zones with the weakest burial-team and contact coverage (Nizi's centre closed by strike; Bambu with no contact listed despite cumulative cases) | `data/raw/bdbv2026_mobility_data/data/flowminder_short_trips/processed/flowminder_short_trips__outflow_20260524__static.csv` and `.../raw/short_trips_destination_rankings.csv` | Context: exposure flows and ascertainment weakness coincide. Not an input |
| **Counter-signal: incident death-to-case ratio** | 7 days to 15 Aug: cases +736, deaths +409 ⇒ **0.556**; 7 days to 8 Aug: +461/+259 ⇒ 0.562; 7 days to 2 Aug: 0.500 | repo series | **Plateaued rather than continuing up**, so the deterioration implied by last week's jump did not extend. Held in the tails, not the median |
| **Count harmonisation / classification** | The 22 Jul integration raised cases 2,536 → 2,905 (+14.5%); Haut-Uélé's cumulative "harmonised with the provincial management team" on 12 Aug; the IPC pillar's separate count of contaminated providers (134/2,884) has contradicted the surveillance register (140–142) for several editions | `context_summary.json` idx 17, 1 | Backfill/classification channel, deliberately anchored **24 days clear** of the harmonisation |

**Arithmetic:** CFR-route `ρ_C = (0.38 / 0.5255) · 0.6463 · (0.975/0.970) = 0.7231 · 0.6463 · 1.0052
= 0.4697` at the medians (MC median 0.4637). Pooling the WHO 2–4× likelihood pulls it to a posterior
median **ρ_C = 0.439** (factor 2.28).

**Coherence check.** Implied eventual true CFR `= CFR_adj · ρ_C/ρ_D = 0.5255 · 0.439/0.640 = 0.361`
— comfortably inside the 25–51% BDBV benchmark and close to the health-worker resolved-case CFR of
0.377. ✔ The ratio of the *implied totals to date* (3,633/11,264 = 0.323) is lower, as it must be:
**1,580 of the 4,945 confirmed cases have no recorded outcome yet** (outcome-known share 0.680), so
deaths-to-date ÷ cases-to-date is right-censored below the eventual CFR. ✔

### 4c. Implied corrected totals (context only — not the deliverable)

- Cases: 4,945 / 0.439 ≈ **11,260** (90% ≈ 8,480 – 15,170)
- Deaths: 2,325 / 0.640 ≈ **3,630** (90% ≈ 3,090 – 4,360)

Consistency with the death mechanism: 3,633 true deaths × 0.65 outside-network ≈ 2,361, of which
2,325 × 0.554 (WHO's cumulative observed outside share) ≈ 1,288 are captured ⇒ implied
ρ_out ≈ 0.545, inside its 90% prior and towards the cumulative-weighted low end. ✔
For scale only, these sit between the WHO stochastic SEIRD central scenario (~8,210 cases by
September 2026; Chamla et al., *Lancet Infect Dis* 2026) and the US CDC branching-process
20%-isolation scenario (65% of simulations ≥20,000 cases by 22 Aug; *MMWR* 2026;75(22)) — both
recorded in `flexible_summary.json` idx 4, 5. Neither was used as an input.

---

## 5. Uganda — signal by signal

**Status.** Uganda's MoH declared the outbreak **over on 28 July 2026**; the repo carries
`status: ended` with the last confirmed case on **21 June 2026** and 0 active contacts. Africa CDC
briefs Nos. 74–83 (reporting dates 30 Jul – 8 Aug) repeat the same 20/2/18 as **historical**
continental totals only, excluded from DRC operational indicators. The estimate is therefore the
**final** cumulative ascertainment of a closed 20-case chain, not a live nowcast.
`other_findings_summary.json` idx 10 records that outlets give **incompatible accounts of the
42-day rule** (Al Jazeera: completed, counted from the 16 June discharge of the last locally
infected patient; Xinhua: an early declaration justified on epidemiological grounds after the
16 July discharge; earlier reporting implied a countdown ending ~27 August). If the declaration was
early, a late undetected chain is marginally more possible — carried in the lower tail of ρ_C.
`effectiveness_summary.json` idx 9 (updated to 7 Aug) still records containment as `working`.

Component accounting is used because the CFR route is uninformative at n = 20:

`T_C = 20 + p_prob + U_C`, `T_D = 2 + p_prob + U_C·cfr_u`, `ρ_C = 20/T_C`, `ρ_D = 2/T_D`.

| Component | Value | Evidence | Source |
|---|---|---|---|
| **`p_prob`** — probability WHO's **1 probable case / 1 probable death** is a true BDBV case-and-death | **0.70**, 90% [0.30, 0.96] (unchanged) | WHO's weekly external situation report **12 (data to 2 Aug 2026)** — still the newest in repo — puts Uganda at **20 confirmed + 1 probable case and 2 confirmed + 1 probable death: 21 cases, 3 deaths, CFR 14.3%**, carried consistently by WHO since 30 May across a dozen weekly reports, while the MoH dashboard and Africa CDC report only the confirmed 20/2. The repo records that **"all suspected cases in Uganda were reclassified following investigation, so only confirmed and probable cases are reported"** — which argues the probable survived investigation. Because the same person is one case *and* one death, one probable event is 1/21 of the case total but **1/3 of the death total** | `spread_summary.json` rows 5, 6; `context_summary.json` idx 17 |
| **`U_C`** — symptomatic BDBV infections never captured by any channel (undetected importations) | split-lognormal, median **2.6**, 90% [0.35, 8.0] **[CHANGE vs 8-11: 2.8 → 2.6]** | *For a small U_C:* all **831/836** contacts identified since outbreak start completed 21-day follow-up, 0 remaining; **594/604 alerts verified (98.3%)**; **2,482 persons tested** at 0.81% cumulative positivity (contrast Ituri's 20–31%); 4 operational labs incl. mobile labs at Bwera and Arua with <24 h turnaround; >3,028 village health team members trained across 19 high-risk districts. Kaseya (7 Aug): Uganda averaged **>40 contacts listed per patient against ~8–10 in DRC** — a ~5× denser net per case. **[CHANGE vs 8-11]** a further 11 days (to the 8 Aug Africa CDC reaffirmation) have now elapsed **beyond** the full 42-day window with no re-introduction detected anywhere in Uganda, which is weak but real evidence against a missed late chain. *For a non-zero U_C:* 7 points of entry carried **4,357 passengers/day into Uganda** pre-closure (Kamango 1,308, Mutwanga 1,047, Mahagi 593, Aru 566, Ariwara 448, Boga 264, Binza 131) against only **2,105 inbound travellers** logged cumulatively; reported non-compliance with the border-market closure; case 2 was **treated for suspected malaria** before recognition — a channel now shown to have operated in DRC too; modelled syndromic screening lets **~73%** of infected travellers through; the last case was a **truck driver** on the DRC–Uganda corridor; DRC transmission continues in the adjacent Mahagi/Aru/Ariwara zones and has now reached 6 provinces and 55 health zones; 19 Ugandan genomes show **two sub-groups** (low confidence); minor count inconsistencies (831 vs 836 contacts; 5 vs 6 local cases) | `numerical_data_uganda_numerical_values.csv`; `effectiveness_summary.json` idx 9; `npi_summary.json` idx 14, 16, 54, 60; `context_summary.json` idx 17; `data/raw/bdbv2026_mobility_data/data/cross-border-movements/processed/cross_border__poe_passengers__static.csv` (Imperial MRC GIDA, 18 May 2026); `acceptance_summary.json` idx 10; `flexible_summary.json` idx 15, 21 |
| **`cfr_u`** — CFR among the never-captured pool | **0.15**, 90% [0.04, 0.35] (unchanged) | Enriched in survivors by construction: nationwide **enhanced mortality surveillance with swabbing of non-trauma deaths** ran throughout (184 non-trauma deaths / 40 samples by 27–29 May; **456 / 212 (46%)** by 7 Jun; continuing nationwide through 26 Jul), so a death in an otherwise-undetected case had roughly a coin-flip chance of being swabbed and would then have become confirmed | `npi_summary.json` idx 54 |

**Results:** **ρ_C = 0.861** (factor 1.16, 90% 1.05–1.43), **ρ_D = 0.656** (factor 1.52, 90%
1.25–2.15). Implied true totals ≈ **23.2 cases** and ≈ **3.0 deaths**; implied true CFR
**13.1%**, against the reported 10.0% and WHO's own including-probable **14.3%** — a tight
consistency check. ✔ With only 2 reported deaths the death estimand is coarse and must be read as
a rate, not a count.

`reporting_rate = 1.0` is **not** reported for Uganda despite excellent surveillance metrics,
because the porous informal border, the malaria-misdiagnosis channel, the weakness of syndromic
screening and the unresolved probable case all leave real residual undercount. The 90% upper bound
on ρ_C is 0.952, not 1.0.

---

## 6. Why cases and deaths differ, and why the two countries differ

- **Within DRC**, deaths (factor **1.56**) are better ascertained than cases (factor **2.28**)
  because a death is a discrete, visible event attached to an operating alert/SDB/post-mortem-swab
  pipeline (65% swab coverage of Ituri death alerts pooled over 8–14 Aug, 80% SDB completion,
  near-complete capture inside the treatment network), whereas a surviving mild or moderate case
  leaves no trace when 60–70% of cases arise outside monitored contacts, **only 12–35% of the
  contacts that should exist are ever listed**, primary care is avoided, a treatment centre in the
  epicentre closed over three months of unpaid wages during the anchor week, and a newly affected
  province files no surveillance data at all. That asymmetry is exactly why the delay-adjusted CFR
  (0.526) now sits *above* the 25–51% benchmark while the best-ascertained subgroup in the outbreak
  (health workers) runs at 30–38%.
- **Within Uganda the ordering reverses**: cases (factor **1.16**) are better ascertained than
  deaths (factor **1.52**). This is not a broken death-surveillance system — it is small-number
  arithmetic on a documented classification gap. WHO's own count carries one probable death that
  the confirmed series excludes, and one event is **1/3 of a 3-death total but only 1/21 of a
  21-case total**. The undetected-importation channel loads almost entirely onto cases, because
  those importations skew towards recovery and any death among them faced a ~50% chance of being
  caught by nationwide non-trauma-death swabbing.
- **Between countries**, DRC's gap comes from loss of surveillance control in an insecure,
  displacement-affected epicentre that is still adding provinces; Uganda's much smaller *case* gap
  comes only from undetected *importations* across a porous border, since everything that entered
  Ugandan surveillance was tracked to completion at >40 contacts per patient. The near-equality of
  the two death factors (1.56 vs 1.52) is a coincidence of very different mechanisms.
- **[CHANGE vs 8-11] Net movement: deaths a little better, cases unchanged, and the reason the two
  diverge is worth stating.** The death channel improved on three measurable fronts — the community
  share of confirmed deaths fell from 66.3% to **63.0%**, the cumulative weight of the better swab
  regime rose from 47.9% to **57.0%** of all deaths, and North Kivu's death alerts moved decisively
  into health-care establishments (75.5% on 12 Aug) where they are far more capturable — against
  one worsening front (a sixth province inside the outbreak and outside the alert stream). Net:
  ρ_D 0.625 → **0.640**.
  The case channel did *not* follow, because the delay-adjusted CFR rose from 0.499 to **0.5255**:
  reported cases hit record daily highs (118 on 11 Aug, 116 on 14 Aug, ~94/day over the anchor
  week, up from ~59/day) yet confirmed deaths kept pace, so the severity signal — the thing that
  identifies missed mild cases — got *stronger*, not weaker. The two effects nearly cancel through
  the identity `ρ_C = (c_true/CFR_adj)·ρ_D`, which is why the case factor is essentially flat at
  2.28 while the death factor falls to 1.56. **Better detection of deaths is not the same as
  better detection of cases, and this week separates them cleanly.**
  * *Improving:* community death share 66.3% → **63.0%**; cumulative-weighted `ρ_out` 0.593 →
    **0.603**; contacts listed per case 8.6 → **14.0** (12–18% → **23–35%** of Africa CDC's
    expected); national contact follow-up back above the 85% threshold on 15 Aug; testing volumes
    up ~20–25% to 376–516 samples/day; a new medRxiv back-calculation shrinking the plausible
    pre-declaration block.
  * *Worsening or newly recognised:* `CFR_adj` 0.499 → **0.5255**; **Bas-Uélé** affected and
    transmitting no surveillance data from the outset, with an **11-day onset-to-confirmation lag
    on its index case**, itself a post-mortem community-death confirmation; North Kivu's CFR
    climbing 67.9% → **69.9%** and its intra-ETC mortality 39% → **42%**; the **Nizi treatment
    centre closed** and Kasenyi suspended by a pay strike; near-daily arson and body-removal
    incidents in Butembo/Katwa; Haut-Uélé IPC scores of 29–68% with a proven exposure risk in six
    structures; Tshopo's PPE stockouts.

## 7. Sensitivity (from `2026-08-18_underreporting-full_model.py`)

One-at-a-time swings on the deterministic median arithmetic:

| Scenario | ρ_C | factor_C | ρ_D | factor_D |
|---|---|---|---|---|
| **BASE** | 0.470 | **2.13** | 0.646 | **1.55** |
| `c_true` 0.28 (benchmark floor) | 0.346 | 2.89 | 0.646 | 1.55 |
| `c_true` 0.50 (benchmark ceiling) | 0.618 | 1.62 | 0.646 | 1.55 |
| `CFR_adj` 0.505 (3-day delay) | 0.489 | 2.05 | 0.646 | 1.55 |
| `CFR_adj` 0.582 (10-day delay) | 0.425 | 2.36 | 0.646 | 1.55 |
| `f` 0.56 (outside-network share, low) | 0.491 | 2.04 | 0.675 | 1.48 |
| `f` 0.74 (outside-network share, high) | 0.449 | 2.23 | 0.618 | 1.62 |
| `ρ_out` 0.45 (swab floor) | 0.407 | 2.46 | 0.559 | 1.79 |
| `ρ_out` 0.77 (all alerts swabbed) | 0.541 | 1.85 | 0.745 | 1.34 |
| No pre-declaration block (`pre` = 1) | 0.482 | 2.08 | 0.666 | 1.50 |
| WHO multiplier dropped entirely (MC medians) | 0.464 | 2.16 | 0.649 | 1.54 |

(The base row is the median-arithmetic value; the CSV carries the MC posterior medians, 2.28 and
1.56, which differ slightly because the median of a product is not the product of medians.)

## 8. Main uncertainties

1. **`c_true` for BDBV in 2026 DRC** remains the single biggest lever on ρ_C: moving it from 0.38
   to 0.28 or 0.50 moves the case factor from 2.13 to **2.89** or **1.62**. The 25–51% benchmark is
   a CFR *among ascertained cases* in earlier, better-ascertained outbreaks, so using it as the
   true CFR biases ρ_C upward; this outbreak's far worse care access biases the true CFR upward,
   which cuts the other way. The health-worker anchor (resolved-case 37.7%) partly resolves this,
   but health workers get the earliest and best care, so it is a **lower bound** on the population
   true CFR — and the register has now been **stale for ten days**.
2. **`CFR_adj` is doing more work than last week and is partly an acceleration artefact.** Roughly
   half of its rise (0.499 → 0.5255) comes from `u_T` falling as confirmations accelerated, not
   from a change in observed severity. If the epidemic's growth is itself partly a reporting
   artefact (backlog clearance, harmonisation), `u_T` is understated and `CFR_adj` overstated. The
   3–10 d delay span moves `CFR_adj` across 0.505–0.582 and is propagated; no *confirmation*-to-death
   distribution exists in the repo and the gamma shape is assumed.
3. **The WHO 2–4× multiplier is 24–27 days stale** (22–25 Jul) and was **not refreshed** in this
   run's web pass. Dropping it entirely would raise ρ_C to ~0.464 (factor **2.16**); keeping it at
   full weight is the conservative choice and is what the CSV reflects. Its interval was widened
   again this week rather than its weight reduced.
4. **`ρ_out` for DRC deaths** is still the weakest-evidenced input and the dominant lever on ρ_D
   (0.45 → 0.77 moves the death factor 1.79 → 1.34). The swab/death-alert ratios have *all-cause*
   death alerts in the denominator, so they bound rather than measure the quantity, and the burial
   pillar reported from only **10 of 29 health zones (34%)**. Escape without any alert — clandestine
   burial, a body taken by the family, youths handling bodies before the teams arrive — is
   documented repeatedly but never quantified, and is genuinely unobserved.
5. **The outbreak's start date is now contested in two directions.** WHO's February 2026 framing
   (genomic) and the medRxiv 19 April back-calculation cannot both be right, and neither gives a
   pre-declaration case count. My few-per-cent sizing rests on phylodynamic back-extrapolation from
   in-repo tMRCA and doubling-time estimates, bounded above by a single unpublished retrospective
   line list (>500 suspected events) and below by the new back-calculation (~20–38 cases at
   declaration). If a substantial ancestral pre-declaration epidemic is later confirmed, both DRC
   rates fall further.
6. **The two contact-tracing denominators are now reconciled in principle but not in value.**
   Africa CDC states plainly that the follow-up percentage "overestimates true contact-tracing
   coverage", and gives 12–18% of expected on 10 Aug; recomputing on 15 Aug's listed total gives
   23–35%. That improvement is real but rests on Africa CDC's own 40–60-per-case expectation, which
   is an operational target, not a measured exposure distribution. The stream is still used
   directionally only.
7. **A whole province is now inside the outbreak and outside the surveillance stream.** Bas-Uélé
   has filed no alert data since it became affected on 12 Aug; Tshopo filed none on 14 Aug; four
   Haut-Uélé health zones filed none on 15 Aug. `resid` = 0.92 is a judgement about how much of the
   true national total those gaps hide, and it is not directly measurable.
8. **Uganda rests on one probable event.** `p_prob` alone moves ρ_D from ~0.85 (p_prob = 0.30) to
   ~0.59 (p_prob = 0.96). No statistic computed from 20 cases and 2 deaths can discipline this; the
   estimate is surveillance-process evidence plus that one documented classification gap. The
   **Uganda end-of-outbreak declaration date is also contested** (16 June vs 16 July countdown
   start), so it cannot be ruled out that the declaration preceded a full 42-day window. Uganda's
   dashboard has been static for 21 days, so nothing new can move this estimate either way.
9. **Permanent undercount vs backfill.** The 22 Jul harmonisation shows ~20% of the eventual count
   can be pending at any instant, and the 15 Aug footnote shows single confirmed cases can drop out
   of the cumulative and be restored days later. Anchoring 24 days after the harmonisation, on a
   row whose one discrepancy is explicitly footnoted and reconciled, minimises but does not
   eliminate the pending share, so a modest late-reporting component remains folded into the lower
   tail of `reporting_rate` rather than stripped out.
10. **A repair, not a reading, underpins three days of the series.** The 12–14 Aug death values used
    here come from `spread_summary.json`'s narration of INSP SitReps 090–092, because the CSV's own
    death column for those days is a parser artefact (§2a). The values are corroborated by
    monotonicity and by the sitrep narrative, but they were not read from the numeric series.

## 9. Self-check performed

Executed programmatically over the written CSV by
`reasoning/2026-08-18_underreporting-full_selfcheck.py` — **all PASS**:

- Header exactly `forecast_date,anchor_date,country,metric,quantity,median,lo50,hi50,lo90,hi90`;
  no `horizon` / `days_from_anchor` column. **Pass**
- 12 rows total, **6 per country**; `metric` ∈ {cases, deaths}; `quantity` ∈ {reporting_rate,
  underreporting_rate, underreporting_factor}; `forecast_date` = 2026-08-18 on all rows. **Pass**
- `reporting_rate` ∈ (0,1], `underreporting_rate` ∈ [0,1), `underreporting_factor` ≥ 1 on **every
  value of every row**; no `reporting_rate` median of 1.0. **Pass**
- Ordering `lo90 ≤ lo50 ≤ median ≤ hi50 ≤ hi90` on all 12 rows. **Pass**
- Cross-quantity coherence per (country, metric), **tail-flipped**: `underreporting_rate =
  1 − reporting_rate` and `underreporting_factor = 1/reporting_rate` for the median and **both**
  50% and **both** 90% bounds, within rounding. Guaranteed by construction — the CSV writer rounds
  `reporting_rate` first and derives the two transforms from the *rounded* values. **Pass**
- Decimal places: rates 3 dp, factor 2 dp on every value. **Pass**
- Per-country and per-metric values all differ, with the signed orderings asserted: DRC cases worse
  than DRC deaths; Uganda's ordering reversed; Uganda cases better than DRC cases. **Pass**
- Anchors trace to the in-repo files: DRC 2026-08-15 = 4,945 / 2,325 / 1,040 is the **last** row of
  `data/processed/DRC_numerical_data_daily.csv`; Uganda 2026-07-28 = 20/2 in
  `data/processed/uganda/numerical_data_uganda_numerical_values.csv`. **Pass**
- Every quoted signal ratio recomputed from its constituent counts: community-death share
  228/362 = 0.6298; Ituri swabs/alerts 380/583 = 0.6518; SDB completion 467/583 = 0.8010;
  pre-20-Jul death share 999/2325 = 0.4297; cumulative-weighted `ρ_out` = 0.6027; consistency
  inversion = 0.6388; crude CFR 0.4702; resolved-case CFR 0.6909; outcome-known 0.6805;
  contacts per case 16,862/1,958 = 8.6 and 24,383/1,745 = 14.0. **Pass**
- Internal coherence of the implied totals: implied eventual true CFR 0.361 inside the 25–51%
  benchmark; deaths-to-date/cases-to-date 0.323 < 0.361 (right-censoring); back-implied
  `ρ_out` = 0.545 inside its 90% prior; implied Uganda true CFR 0.131 between the reported 0.100
  and WHO's including-probable 0.143. **Pass**
- Prior calibration: all 12 priors reproduce their elicited median and **both** 90% bounds under
  the split-normal. **Pass**
- Every outbreak figure traces to a file under `data/`; every method or benchmark brought from the
  web carries its citation in §3 (Nishiura 2009 / Epiverse-TRACE `cfr`; Gignoux *EID* 2015;
  Rothstein *EID* 2021; Boatemaa *BMC Infect Dis* 2026 + CDC *MMWR* 2026 for the 25–51% BDBV CFR
  benchmark; ECDC CDTR wk 33 for the confirmed/total scale check). **Pass**
