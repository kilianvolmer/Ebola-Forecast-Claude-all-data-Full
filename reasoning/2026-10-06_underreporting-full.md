# Underreporting (ascertainment) nowcast — 2026 Bundibugyo virus disease outbreak, **DR Congo**

**forecast_date:** 2026-10-06 (pipeline runtime contract)
**Information cutoff (issue time):** 2026-10-06T00:00:00Z — nothing published after this is used
**Country:** DRC only (other countries enter only through the spillover forecast)
**anchor_date:** **2026-10-02**
**Output CSV:** `forecasts/underreporting/2026-10-06_full.csv` — **6 rows** = 2 metrics × 3 quantities

**Code (produces every CSV value):**

| File | Role |
|---|---|
| `reasoning/code/2026-10-06_underreporting-full_model.py` | anchor derivation + CFR deconvolution + priors + Monte Carlo + CSV emission + embedded self-check (**this is the script that ran**) |
| `reasoning/code/2026-10-06_underreporting-full_selfcheck.py` | the same contract checks, standalone, re-deriving the anchor independently |
| `reasoning/code/2026-10-06_underreporting-full_sensitivity.py` | sensitivity of both metrics to the two external likelihoods and to the discount applied to the new one |
| `reasoning/code/2026-10-06_underreporting-full_cfr.json` | deconvolution intermediates |
| `reasoning/code/2026-10-06_underreporting-full_diagnostics.json` | every prior, every posterior quantile, the implied totals |

**Prior run consulted as a prior, not copied:** `reasoning/2026-09-29_underreporting-full.md` and
`forecasts/underreporting/2026-09-29_full.csv`. Changes are flagged **[CHANGE vs 9-29]**.
No `prior_forecasts/` directory was mounted for this run; the comparison uses the in-repo files.

---

## 0. Headline

| Metric | `reporting_rate` median | 50% | 90% | `underreporting_factor` median (90%) |
|---|---|---|---|---|
| **cases** | **0.441** | 0.391 – 0.497 | 0.328 – 0.591 | **2.27** (1.69 – 3.05) |
| **deaths** | **0.637** | 0.590 – 0.684 | 0.522 – 0.749 | **1.57** (1.34 – 1.92) |

Movement against 2026-09-29: cases **2.31 → 2.27**, deaths **1.54 → 1.57**.

The two channels move in opposite directions for a reason that should be stated up front, because
it is not "cases got better". The **structural** (mechanism-only) estimate deteriorated for
**both** metrics this week — the unweighted Monte Carlo medians fall from ρ_C 0.478 → **0.471**
and ρ_D 0.664 → **0.651** — because the community share of deaths jumped back up, residual
national reporting loss worsened, and the measured Ituri swab-per-alert ratio fell. The case
median nevertheless improves slightly because the **external evidence base changed**: a live,
method-documented Bayesian nowcast of this outbreak (epiforecasts BVDOutbreakSize, data to
27 Sep, published 1 Oct) puts the case multiplier at roughly ×2.2, below the 51-day-stale WHO
"3 to 4 times" statement that previously carried that weight, so the case likelihood was shaded
down. The same nowcast implies a **much lower death** reporting rate than the mechanistic chain,
which pulls the death median down and widens its lower tail.

---

## Estimand (restated exactly)

Per metric, DRC only:

```
reporting_rate  ρ = (events EVER reported as laboratory-CONFIRMED, including reports
                     that arrive after the anchor)
                  / (TRUE number of symptomatic BDBV cases, by symptom onset, or of
                     deaths among BDBV cases, by date of death, occurring on or
                     before anchor_date, whether or not ever tested)
underreporting_rate   = 1 − ρ          underreporting_factor = 1 / ρ
```

This is the **permanent** undercount. Reports still pending are **not** underreporting here —
reporting delay is the separate late-reporting task. There are **no** `+1..+4` horizons and no
`horizon` column: this is a present-state nowcast keyed to `anchor_date`. It is also not a
forecast of counts, regime or spillover.

**Case definition of the target.** "Cases" = symptomatic disease meeting the national case
definition; asymptomatic/paucisymptomatic infection is **excluded** from the denominator. This
matters when comparing with model outputs that target *infections* — see §4c. "Reported" = the
**confirmed** count only, which is what the repo series carries, so epi-linked unswabbed
**probable** cases and deaths are part of the *true* total but not of the *reported* total.

### Safety boundary

Only population-level surveillance and epidemiological material was used. Where in-repo summaries
or web sources mix safe public-health context with laboratory, diagnostic, clinical-management or
other protocol-like detail, only the high-level epidemiological finding was taken; the operational
portions were not read into this analysis, not summarised and not used. Sample counts and test
positivity are used only as aggregate surveillance-coverage indicators.

---

## 1. Anchor, and the counts it rests on (all in-repo)

`anchor_date` = the latest date on or before the cutoff on which the DRC series reports either
cumulative confirmed cases or cumulative confirmed deaths. Derived inside the script from the
file, not asserted.

| Item | Value | Source |
|---|---|---|
| `anchor_date` | **2026-10-02** | last row of `data/processed/DRC_numerical_data_daily.csv` (134 data rows, 133 usable; 2026-05-14 → 2026-10-02) |
| Confirmed cases `C_T` | **8,442** | same row; `data/processed/DRC_numerical_data_daily_metadata.json` records `latest_date` 2026-10-02 / `latest_value` 8442 for `insp_sitrep__national_cumulative_confirmed_cases__daily.csv` |
| Confirmed deaths `D_T` | **4,080** | same metadata file, `latest_value` 4080 |
| Recovered | **2,213** at 2026-10-02 | same metadata file, `latest_value` 2213 |
| Narrative source | INSP SitRep **N°141**, reporting day 2 Oct 2026 | `data/spread-summaries/spread_summary.json` row 0 (`report_history` last entry `2026-10-01_n141_INSP_report.pdf`, `date_report` 2026-10-03) |

`[CHANGE vs 9-29]` the anchor moves **2026-09-26 → 2026-10-02** (SitRep N°135 → N°141), six
further reporting days, **+375 confirmed cases** and **+179 confirmed deaths**.

Derived at the anchor (printed by the script):

* crude confirmed CFR = 4,080 / 8,442 = **0.4833** (0.4836 at the previous anchor)
* resolved-case CFR = 4,080 / (4,080 + 2,213) = 4,080 / 6,293 = **0.6483**
* share of confirmed cases with a known outcome = 6,293 / 8,442 = **0.7454** — 2,149 cases (25.5%)
  still have no recorded outcome. Used only as an upper sanity bound on `CFR_adj`, never as an input.

### 1a. Data-quality checks actually run (all pass)

* The script asserts monotonicity of both cumulative curves and `deaths ≤ cases` on every usable
  row; **all pass**. The only row dropped in the whole series is **2026-08-05** (both cells blank).
* **Six independent arithmetic closures on the death split.** INSP narrates, for each reporting
  day, the community deaths confirmed by post-mortem swab and the deaths in treatment centres.
  Every day of the anchor window closes exactly against the series (script prints `OK` six times):

| Day | SitRep | community + intra-CTE | day's deaths | cumulative |
|---|---|---|---|---|
| 27 Sep | N°136 | 18 + 5 | 23 | 3,901 + 23 = **3,924** ✔ |
| 28 Sep | N°137 | 17 + 13 | 30 | **3,954** ✔ |
| 29 Sep | N°138 | 22 + 6 | 28 | **3,982** ✔ |
| 30 Sep | N°139 | 28 + 8 | 36 | **4,018** ✔ |
| 1 Oct | N°140 | 19 + 5 | 24 | **4,042** ✔ |
| 2 Oct | N°141 | 22 + 16 | 38 | **4,080** ✔ |

* **Recoveries close too** (asserted in the script): 2,070 → 2,088 → 2,105 → 2,121 → 2,162 →
  2,182 → **2,213**, each step matching the SitRep narration.
* The anchor sits **72 days** clear of the 22 July harmonisation batch (2,536 → 2,905 cases and
  1,033 → 1,269 deaths in one day) and no comparable batch has appeared since
  (`context_summary.json`, `surveillance_data_quality`).

### 1b. Reconciliation with other sources, and the disagreements

* **Totals.** No source in or out of repo disagrees with the series on a matching as-of date. A
  web search on 2026-10-06 surfaced "8,463 confirmed cases with 4,080 confirmed deaths" for the
  first week of October (Wikipedia, *2026 Central Africa Ebola epidemic*,
  <https://en.wikipedia.org/wiki/2026_Central_Africa_Ebola_epidemic>) — the death figure matches
  the series exactly at 2026-10-02 and the case figure is one further reporting day. **The
  in-repo series governs; 8,442 / 4,080 at 2026-10-02 is what this nowcast uses.**
* **Community-death share.** INSP's daily splits are the **only** measure in the anchor window.
  No WHO external situation report newer than SR 19 (14–20 Sep, community share 61.3%) entered the
  repo — the `report_history` of `spread_summary.json` shows the last `AfroWHO` entry at
  2026-09-20. So the sharp rise in the incident community share (§3a) has **no independent weekly
  corroboration** this week, which is why the prior moves only a little.
* **Contact follow-up: INSP's own reports contradict themselves.**
  `context_summary.json` (surveillance_data_quality, national, 2026-09-14 → ongoing) records that
  the 27 Sep report "carries an unfilled placeholder in place of the day's validated value" and
  then "repeats the provincial numerators and denominators of 26 September verbatim"; that on
  **28 and 29 Sep even the direction of change is reported inconsistently within a single
  report**; and that on **2 Oct** the surveillance section gives 73.1% and calls it lower than the
  previous day while quoting that same 73.1% as the previous day's value, whereas the key messages
  give "73,1 vs 80,3%" and the 1 Oct report had published 81.3%. Used **directionally only**.
* **Alert totals do not reconcile on 1 Oct**: 2,402 alerts in the surveillance section against
  2,441 in the provincial table of the same report.
* **Africa CDC cannot reproduce INSP's headline indicators.** The active-health-zone count was
  omitted from SitRep 136 (27 Sep) and SitRep 140 (1 Oct), and the cumulative infected
  health-worker count from SitRep 141 (2 Oct), so Africa CDC carries values forward
  (`context_summary.json`, surveillance_data_quality, national, 2026-09-27).
* **Mobility data reviewed, not used as an ascertainment input.**
  `data/processed/README_bdbv2026_mobility_data.md` and `data/raw/bdbv2026_mobility_data/` were
  reviewed again: `manifest.checked_at` is still **2026-07-27T00:18:32Z**, the snapshot hash is
  unchanged, and the matrices are static or end in 2025 (OSRM `retrieved_on` 2026-03-17,
  cross-border 2026-05-18, IDP 2026-01-31 with weekly data ending 2025-12-22, Flowminder
  2026-07-14). Nothing in them is measured at the anchor; they bear on spread and spillover, not
  on ascertainment completeness.

---

## 2. Method

**(a) CFR deconvolution / severity-based ascertainment**, as implemented in the Epiverse-TRACE
`cfr` R package (`cfr::cfr_static`, `cfr::estimate_ascertainment`;
<https://epiverse-trace.github.io/cfr/reference/estimate_ascertainment.html> — ascertainment =
CFR_baseline / CFR_adj), using the delay correction of **Nishiura H, Klinkenberg D, Roberts M,
Heesterbeek JAP, "Early Epidemiological Assessment of the Virulence of Emerging Infectious
Diseases: A Case Study of an Influenza Pandemic", PLoS ONE 2009;4(8):e6852**
(<https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0006852>):

```
u_T     = Σ_i c_i · F(T − i) / Σ_i c_i        F = CDF of the report→death delay
CFR_adj = D_T / (C_T · u_T)
```

`u_T < 1` strips out of the denominator the deaths among *recently reported* cases that **have not
yet occurred or not yet been reported**, so that **delay is not read as underreporting** — the
mechanism the task asks for.

That standard inversion implicitly assumes deaths are perfectly ascertained. It is generalised
here through the **coherence identity**, which ties the two metrics together instead of setting
them independently:

```
c_true = D_true / C_true = CFR_adj · ρ_C / ρ_D    ⇒    ρ_C = (c_true / CFR_adj) · ρ_D · (pre_C / pre_D)
```

**(b) Mechanistic decomposition of the death channel**

```
ρ_D = [ (1 − f) · ρ_etc + f · ρ_out ] · resid · pre_D
```

**(c) Delay distribution.** Gamma, means 3–10 d (sd scaled), because the DRC series is dated by
**confirmation/report**, not by symptom onset, so confirmation→death is shorter than onset→death.
In-repo anchor: WHO reports a **median eight days from symptom onset to death, with almost half of
deaths within the first week of illness** (`context_summary.json`). A 5-day central
confirmation→death mean is the median; the 3 d and 10 d values become the 90% bounds of the
`CFR_adj` prior, so the delay assumption is *propagated*, not fixed.

**(d) External benchmarks and priors on mechanism** (cited, never inputs for current-outbreak counts):

* **Dalziel BD, Lau MSY, Tiffany A, McClelland A, Zelner J, Bliss JR, Grenfell BT, "Unreported
  cases in the 2014-2016 Ebola epidemic", PLoS Negl Trop Dis 2018;12(1):e0006161**
  (<https://journals.plos.org/plosntds/article?id=10.1371/journal.pntd.0006161>) — 6,491 safe and
  dignified burial records, Sierra Leone; reporting rates 0.27–0.68 early, ≥0.83 in every district
  by ~6 months. The closest published analogue to the DRC **death** channel because it uses the
  same measurement (burial-swab).
* **Gignoux E, et al., "Use of capture–recapture to estimate underreporting of Ebola virus
  disease", Emerg Infect Dis 2015;21(12):2265–7**, doi:10.3201/eid2112.150756 — two-source Chapman
  capture–recapture, Montserrado County, Liberia: 227 + 99 records with 25 in both → 876
  (95% CI 608–1,143), a ~2.9× undercount on the merged lists.
* **Rothstein JD, et al., Emerg Infect Dis 2021;27(12)** (unilist capture–recapture, Beni Health
  Zone, DRC): contact-tracing sensitivity 99% for case-patients with *any* contacts but **49%
  (43–55%)** for case-patients with *infected* contacts — the investigation phase works, the
  follow-up phase loses cases.
* **de Padua B, Akhmetzhanov AR, "Estimated transmissibility and case fatality rate of Bundibugyo
  virus, Uganda, 2007", Emerg Infect Dis 2026;32(10)** (early release 16 Sep 2026),
  doi:10.3201/eid3210.261175, <https://wwwnc.cdc.gov/eid/article/32/10/26-1175_article> — the only
  BDBV CFR benchmark that is itself **under-ascertainment-adjusted**, which is exactly `c_true`:
  **31.4% (95% CrI 21.8–42.8)** pre-intervention and **25.1% (16.3–34.6)** post-intervention; case
  under-ascertainment ≈15% (2.7–31.7%). In repo at `flexible_summary.json`.
* **Pooled historical BDBV CFR 32.8% (95% CI 25.8–40.2)** — Izudi J, Bajunirwe F, "Case fatality
  rate for Ebola disease, 1976–2022: A meta-analysis of global data", J Infect Public Health
  2024;17(1):25–34, in repo via the EClinicalMedicine BDBV evidence map of 3 Sep 2026.
* Wider ranges retained for the tails: **25–51%** (Boatemaa, Osei & Forkuo, PRISMA-ScR scoping
  review, *BMC Infect Dis*, 9 Jul 2026), **US CDC MMWR 25–50%** (11 Jun 2026) and **32–55%**
  (10 Sep 2026).
* **US CDC MMWR, "Notes from the Field: Characteristics and Monitoring of the 2026 Outbreak of
  Ebola Disease Caused by Bundibugyo Virus — Democratic Republic of the Congo"**, published
  10 Sep 2026, indicators as of 21 Aug 2026,
  <https://www.cdc.gov/mmwr/volumes/75/wr/mm7535e1.htm> (in repo at `flexible_summary.json`
  idx 190) — explicit CDC targets against observed values: **10.6 contacts identified per case**
  against a target of ≥20; only **15–20% of new cases** were persons previously identified as
  contacts; **59% of confirmed deaths outside treatment units** against a target of 0%;
  **laboratory testing completed for 72% of validated alerts** against a target of >90%; test
  positivity 24% against a target of 0%; only **49% of affected health zones** had at least one
  safe-burial team.
* **Confirmed-vs-total scale, context only:** ECDC CDTR week 33 (14 Aug 2026) records the
  2018–2020 North Kivu/Ituri outbreak as 3,470 cases = 3,317 confirmed + 153 probable, i.e.
  confirmed/total = **0.956** in a far better-ascertained Ebola response.

**(e) Prior elicitation.** Every judgment call is a named parameter in the script, elicited as
(median, 5th, 95th) with **asymmetric** intervals and sampled as a **two-piece ("split") normal**
on the logit scale (bounded quantities) or log scale (positive quantities), so the median and
*both* stated bounds are reproduced exactly.

**(f) Monte Carlo.** 300,000 joint draws over all inputs, pure standard library, seed 20261006.
Two external likelihoods enter as **importance weights** (§4c, §3f). Because ρ_C and ρ_D are tied
by the coherence identity, **the same weights are applied when marginalising both metrics** —
applying a case statement to ρ_C alone would silently assume `c_true` and `CFR_adj` absorb the
entire update and would leave the pair incoherent. Effective sample size **261,983 of 300,000**.

---

## 3. Signal by signal — DEATHS (ρ_D)

`ρ_D = [(1 − f)·ρ_etc + f·ρ_out] · resid · pre_D`

### 3a. `f` — true share of deaths occurring **outside** the designated ETC/transit network

**Prior: median 0.672, 90% [0.585, 0.755]** **[CHANGE vs 9-29: 0.665 → 0.672]**.

| Evidence at the anchor | Value | Source |
|---|---|---|
| INSP daily community/intra-CTE split, 27 Sep–2 Oct | 18/23, 17/30, 22/28, 28/36, 19/24, 22/38 → **126/179 = 70.39%** | `spread_summary.json` row 0, SitRep N°136–141 |
| Previous windows | 20–26 Sep **62.87%**; 13–18 Sep 61.7%; 7–12 Sep 68.3%; 31 Aug–5 Sep 76.0% | 2026-09-29 run + `spread_summary.json` |
| WHO external SR 19, 14–20 Sep (last independent weekly) | community share **61.3%** | `context_summary.json` |
| US CDC MMWR, data to 21 Aug | 59% of confirmed deaths outside treatment units (target 0%) | mm7535e1 |

**The three-week fall in the community share has reversed**: 76.0% → 68.3% → 61.7% → 62.9% →
**70.4%**. That is the single largest adverse movement in the death channel this week.

**Cumulative community-equivalent share `g`** (the quantity the model needs): carry the
2026-09-29 run's g = 0.6034 at 3,901 deaths forward through the 126 community deaths of the
anchor window:

```
g = (0.6034 × 3,901 + 126) / 4,080 = (2,353.87 + 126) / 4,080 = 2,479.87 / 4,080 = 0.6078
```

(0.6034 last week.)

**Why the median sits above `g`.** `g` is what is *observed among confirmed deaths*. Because
ρ_out < ρ_etc, the deaths that are missed are disproportionately the outside ones, so the observed
share is a **lower bound** on the true share `f`. The offset used, 0.672 − 0.608 = **+0.064**, is
the same as last week's (+0.062).

**The counter-mechanism eased only slightly, which is why `f` does not move further.** The
"known hospitalised patient who dies outside a standards-compliant CTE still scores as a community
death" inflation: North Kivu held **104 of 360** hospitalised patients (28.9%) outside compliant
structures on 30 Sep, **112 of 383** (29.2%) on 1 Oct and **103 of 364** (28.3%) on 2 Oct, against
31–32% the previous week (`context_summary.json`). Those are deaths of *known, admitted* patients
— counted, not missed. Pushing `f` **up**: Bas-Uélé still has no standards-compliant treatment
centre and no ambulance and held **16 suspected patients in non-compliant transit centres on
2 Oct** (Poko 8, Bondo 5, Limba 2, Koteli 1) against five on 26 Sep, and Pawa and Wamba
(Haut-Uélé) still have no compliant ETC.

The median is deliberately held well below the incident 70.4% rather than chasing it, because the
incident share is a single noisy week with no independent weekly corroboration (§1b) and because
the previous run's decision to damp the fall was vindicated when the fall reversed.

### 3b. `ρ_etc` — capture of deaths **inside** the treatment/transit network

**Prior: median 0.957, 90% [0.900, 0.991]** — **unchanged [no change vs 9-29]**.

Deaths inside the network are counted patient by patient and reconciled daily, and the daily split
closes exactly against the series on all six anchor-window days (§1a). Bed pressure eased further:
on 2 Oct Ituri held 378 patients for **37.2%** occupancy, North Kivu 364 (261 in compliant
structures) for **63.0%**, Haut-Uélé 74 for **53.6%**, Tshopo 14 for **45.2%**, Bas-Uélé 16; 846
patients in isolation nationally (`context_summary.json`; the 846 matches the series' own
`national_suspected_cases_in_isolation` column at 2026-10-02 ✔). North Kivu was at 90.9–98.2%
occupancy a fortnight earlier.

Residual loss keeping the median below 1: Bas-Uélé's 16 patients in non-compliant transit centres
with no ambulance; abscondment (six suspected cases left the Mambasa ETC against medical advice
after the general-referral-hospital fire of 22 Sep, "returning untested to the community"; the
Mutwanga health zone mapped movement points on 26 Sep specifically to find "people who have left
the structures where suspected cases are managed", `acceptance_summary.json`, Radio Moto
27 Sep 2026, <https://www.radiomoto.net/2026/09/27/beni-face-a-ebola-la-zone-de-sante-rurale-de-mutwanga-identifie-des-points-cles-de-mouvements-de-population/>).
Independent corroboration of the small size of this loss: the epiforecasts joint fit estimates an
**abscond fraction of about 0.010 (30% CrI 0.010–0.011)**.

Note the mechanism: **over-saturation and non-compliant care raise `f`; they do not lower
`ρ_etc`** — a death of a known, admitted patient is still counted.

### 3c. `ρ_out` — capture of deaths **outside** the network (death alert → post-mortem swab → confirmation)

**Prior: median 0.630, 90% [0.455, 0.785]** **[CHANGE vs 9-29: median 0.635 → 0.630; lower bound
0.480 → 0.455]**.

| Route | Arithmetic | Value |
|---|---|---|
| (a) Ituri swabs per safe-burial death alert, 27 Sep–2 Oct | 59/87, 58/82, 55/82, 55/76, 63/92, 38/69 → 328/488 | **0.672** (0.704 last week) |
| (a′) North Kivu, 29, 30 Sep and 2 Oct | 45/47, 43/45, 51/51 → 139/143 | **0.972** (0.842 last week) |
| (a″) two-province pooled | 467/631 | **0.740** (0.743 last week — flat) |
| (b) WHO SR 19 safe-burial coverage, 14–20 Sep (**not refreshed**) | 1,176 safe and dignified burials after 1,359 death alerts | **0.865**, with 176 alerts producing no safe burial at all and Fataki failing 53.7% |
| (c) cumulative internal-consistency inversion | ρ_out/ρ_etc = [g/(1−g)]·[(1−f)/f] = (0.6078/0.3922)×(0.328/0.672) = 1.5497 × 0.4881 = 0.7564 → ρ_out = 0.7564 × 0.957 | **0.724** |
| (d) floor — the outbreak's own retrospective record review (Mongbwalu) | 57 notified of 102 true deaths | **0.559** |

All the (a) ratios have **death alerts in the denominator**, so they bound capture *given an
alert*. Two further Ituri deteriorations this week sit underneath the ratio: **safe-burial
coverage itself fell to 338/488 = 69.3% of alerts** (from 75–80%), and 10–27 bodies a day were
left unswabbed "for lack of inputs and of teams at Mandima or following refusals by families"
(`npi_summary.json`, Ituri safe-burial row).

**The never-alerted stage is the larger and still unmeasured loss, and it did not improve:**

* an armed incursion at the **Vulemba point of control** (Butuhe, Kalunguta, North Kivu) on
  26 Sep killed the provider assigned to traveller screening on the spot (`context_summary.json`,
  security_access);
* the body arriving **from Uganda intercepted at the Dele point of control** (Rwampara, Ituri) on
  26 Sep could not be swabbed for want of collaboration from the security team, so **none of the
  bodies intercepted at Ituri's crossings that day was swabbed (0%)**;
* INSP repeats on every anchor-window day that the burial and infection-prevention teams of
  **Kilo, Nia-Nia, Mandima, Damas and Fataki lack means of transport**, and records resistance at
  **Bambu, Rwampara, Mangala and Fataki** on 2 Oct;
* **Bas-Uélé carried out no safe and dignified burial at all on 30 Sep, 1 Oct or 2 Oct**, swabbing
  5 bodies, 3 of 4 death alerts and 2 of 3 respectively, with a failure at Triangle (Buta).

External benchmark on the same measurement (Dalziel et al. 2018): 0.27–0.68 early, ≥0.83 by
~6 months. At four and a half months this outbreak sits between those regimes.

**Why the median moves only 0.635 → 0.630 while the lower bound widens 0.480 → 0.455.** The
*directly measured* two-province ratio is flat (0.743 → 0.740): Ituri fell and North Kivu rose,
and they cancel. So the median gets only the small downward nudge warranted by the Ituri decline
and the fall in Ituri's safe-burial coverage. The **lower bound** is widened because an
independent joint Bayesian fit of this outbreak (§3f) implies a never-alerted loss far larger than
any measured ratio here, and that possibility must live in the tail rather than be excluded.

### 3d. `resid` — residual national reporting loss

**Prior: median 0.905, 90% [0.820, 0.975]** **[CHANGE vs 9-29: 0.915 → 0.905, and the lower bound
0.836 → 0.820]** — this **reverses** last week's small improvement.

*Deteriorating:*

* **Africa CDC warned publicly on 1 Oct 2026 that the fall in reported cases may mask continued
  spread.** Wessam Mankoula: *"Falling in this curve doesn't mean that the outbreak is totally
  under control"*, attributing it to insecurity and community resistance impairing surveillance;
  45 health zones still reporting active transmission; about **14 contacts identified per
  confirmed case against an expected 60**; only about **23% of estimated contacts** receive
  follow-up monitoring; **nearly 80% of new cases are detected outside known contact lists**
  (Xinhua, 1 Oct 2026,
  <https://english.news.cn/20261001/b691bed00b244301895078da9a432f9b/c.html>).
* **INSP's own contact-follow-up comparators failed to reconcile on 27, 28, 29 Sep and 2 Oct**,
  with the direction of change reported inconsistently *within a single report* on 28 and 29 Sep
  (§1b).
* **Haut-Uélé's entire alert table is zero on 29 Sep** — alerts received from living persons and
  from the dead, alerts verified, validated as suspects, invalidated, suspects investigated and
  suspects transferred — although the province reported four new confirmed cases, seven admissions
  and an 82%-odd contact-follow-up rate the same day (`context_summary.json`).
* **The 1 Oct alert totals do not reconcile internally** (2,402 vs 2,441).
* **Headline indicators omitted**: active health zones missing from SitRep 136 and 140, infected
  health workers from SitRep 141, so Africa CDC carries values forward and those components cannot
  be monitored.
* **Samples analysed fell to 323 on 2 Oct** (from 452 on 1 Oct and 474 on 30 Sep) while national
  positivity **rose to 20.4%** (North Kivu 28.4%, Tshopo 22.2%, Ituri 16.4%). The anchor-window
  series is 18.1% (27 Sep), 14.5% (28), 16.2% (29), 16.0% (30), 16.8% (1 Oct), **20.4% (2 Oct)**.
  Africa CDC itself lists high positivity as an operational risk "indicating that testing is
  reaching only a fraction of the infections occurring and that the epidemiological picture
  understates transmission" (`context_summary.json`, surveillance_data_quality, 2026-09-25).
* **Supply and workforce failure**: ERVEBO stock-outs halted vaccination in Ituri (30 Sep–1 Oct),
  persisted in Tshopo (27–28 Sep) and recurred in Bas-Uélé (24–27 Sep); Bas-Uélé is **out of
  diesel** with 25 kg of chlorine left; WHO says the country is "running out of health workers",
  with repeated strikes over delayed pay and, per Africa CDC, **50 health-worker deaths** since
  15 May (AP via ABC News and NBC News, 28 Sep 2026,
  <https://abcnews.com/International/wireStory/congo-ebola-outbreak-tops-8000-confirmed-cases-disease-136816027>;
  `effectiveness_summary.json`).
* **Acceptance and security deteriorating**: a party official was beaten to death and his house
  burned in Butembo on 27 Sep, hours after a radio broadcast in which he urged Ebola awareness
  (Radio Moto, 28 Sep 2026); denial narratives were still active enough in Mambasa and Beni
  territory on 27–28 Sep for civil-society and customary leaders to appeal publicly against them;
  a pupil's Ebola death emptied a Mambasa school (23–26 Sep); a rumour about vaccinating
  schoolchildren pulled pupils out of school at Titule, Bas-Uélé (28–29 Sep)
  (`acceptance_summary.json`, `context_summary.json`).
* **No WHO external situation report newer than SR 19** entered the repo, so last run's pooled
  **92.9% alert-verification recovery has no fresh corroboration** and is now at least 12 days old.
* INSP's standing footnote since 25 May that **"deaths among confirmed cases are underestimated
  because diagnostic confirmation is late"** still stands.

*Improving:*

* Contact-follow-up **levels** recovered into the 78–82% band on 28 Sep–1 Oct from 74.7% on 26 Sep
  (74.7, 75.9, 82.0, 78.7, 80.6, 81.3, then 73.1 on 2 Oct).
* **Contacts listed per confirmed case improved to about 14** (Africa CDC, 1 Oct) from 10.6 on
  21 Aug (US CDC MMWR) and about 8 in mid-August — still far below the 20–60 target, and the
  binding gap remains *identification*, not follow-up.
* Tshopo's community-engagement teams lifted 100% of notified refusals on each of 25–28 Sep and
  2 Oct; Bas-Uélé's ERVEBO stock-out was resolved on 27 Sep.

Net: a **modest deterioration**, 0.915 → 0.905, with the interval widened on the low side.

### 3e. `pre_D` / `pre_C` — the pre-declaration block

**`pre_D` = 0.979 [0.951, 0.994]; `pre_C` = 0.984 [0.960, 0.996]**
**[CHANGE vs 9-29: 0.978 → 0.979 and 0.983 → 0.984 — purely mechanical.]**

Events before the 15 May 2026 declaration that never entered any series. Phylodynamic
back-extrapolation from the in-repo INRB tMRCA (8 Mar 2026) and doubling time (11.7 d) puts the
tMRCA→declaration fraction at ~0.06% of the cumulative total; pushed **up** by Mongbwalu's 45
unnotified community deaths for 1 Apr–14 May (against 4 confirmed deaths nationally on 14 May) and
**down** by the 12 Aug medRxiv back-calculation (~20–38 cases at declaration). The block is fixed
in absolute size, so its *share* shrinks as the cumulative grows: cases 8,067 → 8,442 (×1.0465)
and deaths 3,901 → 4,080 (×1.0459), so last run's shortfalls 1 − 0.978 = 0.0217 and
1 − 0.983 = 0.0170 scale to **0.0208** and **0.0162**.

Independent corroboration of the pre-declaration window arrived this week: the epiforecasts joint
fit puts the **outbreak start at 2026-03-11 – 2026-03-17 (30% CrI; 90% CrI 2026-02-26 – 2026-03-25)**,
within days of the INRB tMRCA of 8 Mar used here.

### 3f. The new external death signal, and how it is weighted

**epiforecasts BVDOutbreakSize** — a live joint Bayesian renewal model of this outbreak maintained
by Sam Abbott, Kath Sherratt, Samuel Brand and Sebastian Funk, fitting DRC suspected cases, deaths,
laboratory-confirmed cases and Uganda exportations in a single posterior. In repo as a data source
at `flexible_summary.json` idx 29 (<https://github.com/epiforecasts/BVDOutbreakSize>); the
rendered report read for this run is <https://epiforecasts.io/BVDOutbreakSize/stable/estimates/national>,
**"Last updated: 1 October 2026. Data as of: 27 September 2026"** — i.e. published inside the
information cutoff, with a data cut-off five days before this anchor. WHO's event page links to it
as an external outbreak-size estimation report.

Quoted figures:

* **Cumulative infections**, reported and unreported: *"30% 16,297–19,667, 60% 14,801–21,712,
  90% 12,196–25,514"* against **8,116** laboratory-confirmed cases at the cut-off — *"roughly
  1.5–3.1× as many infections"*.
* **Delay-corrected confirmed CFR 46.1% (90% CrI 41.8–50.7%)**, naive confirmed ratio 48.3%, and
  **structural (infection-based) CFR 48.6% (90% CrI 37.3–59.7%)**. The page states that the gap
  between the corrected and structural densities "is the residual case/death ascertainment
  difference" — and here that gap is essentially **nil**.
* Surveillance-parameter table: `death_ascertainment` 30% CrI 0.875–0.914 (90% 0.782–0.952),
  `death_confirmation` 30% CrI 0.438–0.529 (90% 0.324–0.697), `abscond_fraction` ≈ 0.010.

**Implied death reporting rate.** Structural CFR × cumulative infections ÷ confirmed deaths at
their cut-off:

```
median: 0.486 × ~17,900 = ~8,700 true deaths ;  3,924 / 8,700  ≈ 0.45   (factor ≈ 2.2)
90% env: 0.373 × 12,196 = 4,549  →  3,924/4,549 = 0.86  (factor 1.16)
         0.597 × 25,514 = 15,232 →  3,924/15,232 = 0.26 (factor 3.85)
```

so **ρ_D ≈ 0.45, with a wide implied envelope of roughly 0.26 – 0.86** before accounting for the
posterior correlation between CFR and infections. My mechanistic median of 0.65 sits comfortably
inside that envelope, but their central value is far below it.

**How it enters the model, and why it is discounted.** As a **tempered** importance-weighting
likelihood on the death factor 1/ρ_D: split-lognormal with median **2.20**, 90% **[1.25, 3.85]**,
raised to the power **`EXT_D_TEMPER` = 0.30**. The discount is a named judgment call resting on
four stated grounds:

1. **Their cumulative infection count is prior-dominated.** The page's own diagnostic: *"The fit
   moves the cumulative infection count by −0.05"* prior interquartile ranges — i.e. the data
   barely moved the headline from its prior, while it moved the outbreak age by −1.09 and the
   doubling time by −1.17 prior IQRs. The ascertainment headline is therefore much weaker evidence
   than the growth-rate output of the same fit.
2. **Their structural infection CFR of 48.6% lies above the whole published BDBV benchmark range**
   — pooled 32.8% (25.8–40.2), ascertainment-adjusted 25.1–31.4%, and above this outbreak's own
   best-ascertained subgroup (health-care workers, 47/167 = 28.1% crude). A CFR among *infections*
   that exceeds the crude CFR among *confirmed* cases means the model finds the unascertained
   cases to be at least as fatal as the ascertained ones. That is an identifying assumption, not a
   measurement, and it is the sole reason their death and case multipliers coincide.
3. **Their own death stream misfits.** `expected_confirmed_deaths_T` has a 30% CrI of
   3,607–3,715 against the **3,924** confirmed deaths actually reported at their cut-off — a ~6%
   undershoot on precisely the stream that carries the death-channel information.
4. **It is not independent of the case-side update.** The same posterior already shades the case
   likelihood (§4c), so counting it at full weight on both channels would use one study twice.

**The temper choice barely matters** (`…_sensitivity.py`), which is the main reason to be
comfortable with it:

| external likelihoods | ρ_C 5 / 50 / 95% | ρ_D 5 / 50 / 95% |
|---|---|---|
| none | 0.326 / **0.471** / 0.671 | 0.529 / **0.651** / 0.766 |
| case only | 0.329 / **0.442** / 0.594 | 0.524 / **0.641** / 0.754 |
| case + death, temper 0.15 | 0.329 / 0.441 / 0.592 | 0.523 / 0.639 / 0.751 |
| **case + death, temper 0.30 (used)** | 0.328 / **0.441** / 0.591 | 0.522 / **0.637** / 0.749 |
| case + death, temper 0.50 | 0.327 / 0.439 / 0.590 | 0.521 / 0.635 / 0.746 |
| case + death, temper 1.00 (no discount) | 0.325 / 0.436 / 0.585 | 0.517 / **0.628** / 0.739 |

Even at full weight the death median moves only 0.641 → 0.628 (×1.56 → ×1.59), because the
likelihood is wide and the mechanistic prior is comparatively tight. The discount is therefore a
statement of epistemic position, not a lever on the answer.

### 3g. Deterministic death arithmetic (medians)

```
(1 − f)·ρ_etc = 0.328 × 0.957 = 0.313896
f·ρ_out       = 0.672 × 0.630 = 0.423360
sum                            = 0.737256
× resid 0.905                  = 0.667217
× pre_D 0.979                  = 0.653206      →  ρ_D(det) = 0.6532, factor 1.53
```

---

## 4. Signal by signal — CASES (ρ_C)

### 4a. Observed vs expected CFR (the dominant case signal)

Crude confirmed CFR at the anchor = **0.4833**. Nishiura deconvolution on the confirmation-dated
incidence (script output):

| delay (mean, sd) | `u_T` | `CFR_adj` |
|---|---|---|
| 3 d, 2.5 | 0.9724 | 0.4970 |
| 4 d, 3.0 | 0.9652 | 0.5007 |
| **5 d, 4.0 (central)** | **0.9582** | **0.5044** |
| 6 d, 4.5 | 0.9511 | 0.5081 |
| 8 d, 6.0 | 0.9364 | 0.5161 |
| 10 d, 7.0 | 0.9214 | 0.5245 |

`CFR_adj` prior: **0.5044, 90% [0.4970, 0.5245]**. The correction is deliberately *upward* — it
removes from the denominator the deaths that have not yet happened among recently confirmed cases,
so that **delay is not counted as underreporting**. The delay-adjusted CFR of 0.504 sits well
below the resolved-case CFR of 0.648, as it must. It is also close to the epiforecasts
delay-corrected confirmed CFR of **46.1% (90% CrI 41.8–50.7%)** computed on the same series by a
different method, which is a useful independent check on this step.

**`c_true` — true eventual CFR among all symptomatic BDBV cases: 0.365, 90% [0.270, 0.500]**
**[CHANGE vs 9-29: upper bound 0.480 → 0.500; median unchanged]**. The median sits above the two
ascertainment-adjusted BDBV anchors (0.314 pre-intervention, 0.251 post-intervention) and above
the pooled 0.328 because 2026 DRC access is far worse than 2007 Uganda's; it sits below the crude
historical upper ranges because those are themselves ascertainment-inflated. Internal check: the
best-ascertained subgroup in this outbreak, health-care workers, runs at 47/167 = **28.1%** crude
on WHO's consolidated data (not refreshed — the HCW count was omitted from SitRep 141); health
workers get the earliest care, so 28.1% is a **lower bound** on the population true CFR. The upper
bound is widened to 0.500 to admit, in the tail, the epiforecasts structural infection CFR of
0.486 — the only estimate anywhere that says the confirmed series is severity-unbiased.

The ratio `CFR_adj / c_true` = 0.5044 / 0.365 = **1.38** is the severity enrichment of the
confirmed case series, and it is what makes the case gap larger than the death gap: the missing
block is predominantly **mild-to-moderate illness that recovers without ever being swabbed**.
Bundibugyo presents more mildly than Zaire ebolavirus and bleeding is uncommon, so a large share
of true cases is clinically indistinguishable from malaria or other febrile illness at first
contact.

### 4b. Coherence identity

```
ρ_C = (c_true / CFR_adj) · ρ_D · (pre_C / pre_D)
    = (0.365 / 0.5044) × 0.653206 × (0.984 / 0.979)
    = 0.723632 × 0.653206 × 1.005107
    = 0.47512                                   →  ρ_C(det) = 0.4751, factor 2.10
```

### 4c. External detection likelihood on the case factor 1/ρ_C

**Prior: split-lognormal on the factor, median 2.80, 90% [1.70, 4.70]**
**[CHANGE vs 9-29: 3.00, [1.90, 4.75] → 2.80, [1.70, 4.70]]**.

| Statement | Multiplier | Date / staleness at this anchor |
|---|---|---|
| **WHO Secretariat, second IHR (2005) Emergency Committee meeting report** — "Triangulation across multiple methods and data sources further estimated that the true size of the epidemic is **3 to 4 times larger** than reflected by surveillance data" (<https://www.who.int/news/item/28-08-2026-second-meeting-of-the-ihr-emergency-committee-on-the-epidemic-of-ebola-bundibugyo-virus-disease-in-the-democratic-republic-of-the-congo---meeting-report>) | 3–4× | meeting 18 Aug, transmitted 28 Aug 2026; indicators to 12 Aug — **51 days stale** |
| **Africa CDC**, AP copy via ABC News — "the true number of cases may be **three times** the recorded figure" (also Health Policy Watch, <https://healthpolicy-watch.news/ebola-outbreak-may-be-three-times-the-official-size/>) | 3× | 2 Sep 2026 — 30 days stale |
| **Africa CDC's Yap Boum**, AP via The Canadian Press — **30–40% of cases detected** | 2.5–3.3× | 21 Aug 2026 — 42 days stale |
| **NEW — epiforecasts BVDOutbreakSize**, cumulative *infections* 12,196–25,514 (90% CrI; 30% CrI 16,297–19,667) against 8,116 confirmed, "roughly **1.5–3.1×** as many infections" | ≈2.2× central | data to 27 Sep, published 1 Oct 2026 — **5 days stale** |

The new entry argues **below** the three statements, and for two reasons more than its face value
suggests: its denominator is **infections** (asymptomatic included) whereas this estimand is
**symptomatic cases**, so the multiplier on symptomatic cases is at most ×2.2; and it is by far
the freshest. Against that, its cumulative infection count is prior-dominated (§3f). The net
judgment is to shade the median 3.00 → **2.80** and widen the lower bound 1.90 → **1.70**, keeping
the interval wider than the union of all four because none of the statements publishes a method,
denominator or credible interval and "size of the epidemic" may target infections.

Older quantified figures remain recorded as context only and do **not** enter: ECDC's modelling
overview of 17 Jun 2026
(<https://www.ecdc.europa.eu/en/publications-data/overview-available-modelling-evidence-inform-scale-and-potential-spread>)
reports cumulative *infections* as of 13 June at 3.0–10.2× the reported cases (90% CrI) at a
data cut-off 111 days before this anchor; the Imperial College MRC GIDA report of 18 May 2026
(<https://www.imperial.ac.uk/mrc-global-infectious-disease-analysis/research-themes/preparedness-and-response-to-emerging-threats/report-ebola-18-05-2026/>)
estimated 400–800 true cases against 336 *suspected* reported, a different denominator at the very
start of the outbreak.

### 4d. Other case signals, direction and rough magnitude

| Signal | Direction on ρ_C | Rough magnitude | Source |
|---|---|---|---|
| Elevated apparent CFR (0.504 adjusted vs 0.365 true) | ↓ | the dominant term: ×1.38 gap | §4a |
| Detection outside known contact chains | ↓ | **~80% of new cases detected outside known contact lists**; ~14 contacts listed per case against an expected 60; only ~23% of estimated contacts followed | Africa CDC via Xinhua, 1 Oct 2026 |
| Validated alerts never tested | ↓ | **laboratory testing completed for 72% of validated alerts** against a >90% target | US CDC MMWR mm7535e1, data to 21 Aug 2026 |
| Suspected cases validated but never isolated | ↓ (mild) | 35.0% isolated within 24 h, from 50.4% — **not refreshed** (WHO SR 19, 14–20 Sep) | `context_summary.json` |
| Care-seeking barriers, denial, traditional healers, abscondment | ↓ | qualitative but active at the anchor: denial appeals in Mambasa and Beni (27–28 Sep), a responder-adjacent killing in Butembo (27 Sep), six suspects absconding from Mambasa ETC (22 Sep), Mutwanga mapping movement points to find absconders (26 Sep) | `acceptance_summary.json`, `context_summary.json` |
| Test positivity high and rising while sample volume falls | ↓ (mild) | 18.1% → 14.5% → 16.2% → 16.0% → 16.8% → **20.4%**, on 270 → 380 → 328 → 474 → 452 → **323** samples | `context_summary.json`, SitRep N°136–141 |
| Health-workforce collapse | ↓ | WHO: country "running out of health workers"; repeated strikes over pay; 50 health-worker deaths (Africa CDC) | AP via ABC/NBC, 28 Sep 2026 |
| Laboratory network expansion | ↑ | 2 → 26 active laboratories, >4,700 samples/day reported capacity (WHO, 20 Sep) — **but only 323 samples were analysed on 2 Oct**, so capacity is not the binding constraint | `context_summary.json` |
| Contacts listed per case improving | ↑ (small) | ~8 (mid-Aug) → 10.6 (21 Aug) → ~14 (1 Oct), against a 20–60 target | MMWR; Africa CDC via Xinhua |
| Isolation capacity built out | ↑ (small) | Météo (Tshopo) extended to 30 beds, Bafwasende ETC and Kongakonga isolation unit under construction, Mabalako ETC validated at Mangina | `context_summary.json`, 30 Sep–2 Oct |

### 4e. Signals the permitted evidence does **not** let me assess

* **No serosurvey** of any kind for BDBV in the affected provinces — so the asymptomatic fraction,
  and therefore the exact conversion between an infection-based denominator (epiforecasts) and the
  symptomatic-case denominator used here, is unmeasurable. This is the single largest reason the
  new external estimate is used to *shade and widen* rather than to replace.
* **No capture–recapture on this outbreak's own line lists** — the repo carries no second,
  independent case list (ETC register vs surveillance register) that could be matched. The
  external capture–recapture papers are priors on mechanism, not measurements of this outbreak.
* **No published probable-case or probable-death count for DRC**, so the confirmed-to-total ratio
  cannot be measured directly here (the 0.956 from 2018–2020 is only a scale anchor).
* **No onset-dated line list.** The series is confirmation-dated, so the deconvolution corrects a
  report→death delay while the estimand is defined by onset (cases) and date of death (deaths).
* **No independent all-cause excess-mortality estimate** for the affected health zones.
* **No fresh WHO weekly indicator set** (alert verification, isolation within 24 h, safe-burial
  coverage) after SR 19 of 14–20 Sep, so three of the process indicators used last week could not
  be re-measured at this anchor.

---

## 5. Combination, results, and what the CSV values are

Monte Carlo, 300,000 draws, seed 20261006, ESS 261,983.

| | deterministic median | MC, both likelihoods **off** | MC, case likelihood only | **MC posterior (used)** |
|---|---|---|---|---|
| ρ_C | 0.4751 (×2.10) | 0.4708 (×2.12) | 0.4420 (×2.26) | **0.4405 (×2.27)** |
| ρ_D | 0.6532 (×1.53) | 0.6515 (×1.54) | 0.6410 (×1.56) | **0.6372 (×1.57)** |

Posterior quantiles (before the 3-dp rounding the CSV carries):

* ρ_C: 5% 0.3281 · 25% 0.3911 · **50% 0.4405** · 75% 0.4968 · 95% 0.5911
* ρ_D: 5% 0.5219 · 25% 0.5897 · **50% 0.6372** · 75% 0.6843 · 95% 0.7492

**How the CSV rows are produced** (`rows_for()` in the model script). `reporting_rate` is the
posterior quantile vector **rounded to 3 dp first**; the other two quantities are then derived from
those *rounded* values, so the three are exactly the same distribution under the monotone
transforms. Both transforms are **decreasing**, so the tails swap:

```
reporting_rate[loX]        = the (50 − X/2)th percentile of ρ
underreporting_rate[loX]   = 1 − reporting_rate[hiX]
underreporting_factor[loX] = 1 / reporting_rate[hiX]
```

Worked example, **cases**: `reporting_rate` lo90 = 0.328 and hi90 = 0.591 ⇒ `underreporting_rate`
hi90 = 1 − 0.328 = **0.672** and lo90 = 1 − 0.591 = **0.409**; `underreporting_factor`
hi90 = 1/0.328 = 3.0488 → **3.05** and lo90 = 1/0.591 = 1.6920 → **1.69**. Median:
1 − 0.441 = **0.559** and 1/0.441 = 2.2676 → **2.27**.
**Deaths**: median 1 − 0.637 = **0.363** and 1/0.637 = 1.5699 → **1.57**; lo90 0.522 ⇒ factor
hi90 = 1/0.522 = 1.9157 → **1.92**; hi90 0.749 ⇒ factor lo90 = 1/0.749 = 1.3351 → **1.34**.

### 5a. Coherence and closure checks (printed by the script)

* **Implied true CFR** = `CFR_adj · ρ_C/ρ_D` = 0.5044 × 0.4405 / 0.6372 = **0.3487**, inside the
  pooled BDBV benchmark 0.258–0.402 and inside the wide historical range 0.25–0.51. ✔
* **Closure on the death decomposition.** The posterior ρ_D implies
  `(1−f)ρ_etc + f·ρ_out` = 0.6372 / (0.905 × 0.979) = **0.7192**; at f = 0.672 and ρ_etc = 0.957
  that is ρ_out = **0.603**, i.e. the joint posterior sits a little below the ρ_out prior median of
  0.630 and comfortably inside its 90% interval [0.455, 0.785]. ✔
* **Against the independent nowcast.** Scaling epiforecasts' cumulative-infection 30% CrI
  (16,297–19,667 at 8,116 confirmed on 27 Sep) to this anchor's 8,442 confirmed gives
  **16,951–20,457** implied true cases; the implied corrected case total here, **19,163**, sits
  inside it. ✔ Their implied death reporting rate (≈0.45, envelope ≈0.26–0.86) contains this run's
  0.637 but not the other way round — the known and stated disagreement. ✗/○

### 5b. Implied corrected totals — **context only, not the deliverable**

The deliverable is rates and factors. For interpretation only, at the anchor:

* **cases:** 8,442 / 0.4405 ≈ **19,200** true symptomatic cases (90% ≈ 14,300 – 25,700)
* **deaths:** 4,080 / 0.6372 ≈ **6,400** true deaths (90% ≈ 5,450 – 7,800)
* ratio of those medians = 6,403 / 19,163 = 0.334, consistent with the 0.349 implied true CFR
  (the small difference is the usual median-of-ratio vs ratio-of-median gap plus `pre_C/pre_D`).

### 5c. Sensitivity (deterministic medians, external likelihoods off)

| Scenario | ρ_C (factor) | ρ_D (factor) |
|---|---|---|
| **BASE** | 0.475 (×2.10) | 0.653 (×1.53) |
| `c_true` 0.281 (WHO health-worker crude) | 0.366 (×2.73) | 0.653 (×1.53) |
| `c_true` 0.251 (EID 2007 post-intervention adjusted) | 0.327 (×3.06) | 0.653 (×1.53) |
| `c_true` 0.328 (pooled BDBV meta-analysis) | 0.427 (×2.34) | 0.653 (×1.53) |
| `c_true` 0.486 (epiforecasts structural infection CFR) | 0.633 (×1.58) | 0.653 (×1.53) |
| `CFR_adj` at 3 d delay / at 10 d delay | 0.482 / 0.457 | 0.653 (×1.53) |
| `f` 0.585 / 0.755 | 0.493 / 0.458 | 0.678 (×1.47) / 0.629 (×1.59) |
| `ρ_out` 0.455 (widened floor) | 0.399 (×2.50) | 0.549 (×1.82) |
| `ρ_out` 0.559 (Mongbwalu record review) | 0.444 (×2.25) | 0.611 (×1.64) |
| `ρ_out` 0.672 (measured Ituri swab/alert) | 0.493 (×2.03) | 0.678 (×1.47) |
| `ρ_out` 0.740 (two-province pooled swab/alert) | 0.523 (×1.91) | 0.719 (×1.39) |
| `ρ_out` 0.972 (North Kivu pooled swab/alert) | 0.623 (×1.60) | 0.857 (×1.17) |
| `resid` = 1 (no residual reporting loss) | 0.525 (×1.90) | 0.722 (×1.39) |
| no pre-declaration block | 0.483 (×2.07) | 0.667 (×1.50) |
| both external likelihoods dropped (MC medians) | 0.471 (×2.12) | 0.651 (×1.54) |
| case likelihood only (death likelihood off) | 0.442 (×2.26) | 0.641 (×1.56) |

---

## 6. Why cases and deaths differ, and by how much

ρ_C = 0.441 against ρ_D = 0.637. In factor terms the case undercount is **1.45× the death
undercount** (2.27 vs 1.57); in rate terms **55.9% of true cases** are never confirmed against
**36.3% of true deaths**. This is not an assumption — it falls out of the coherence identity from
three measured facts.

1. **Severity enrichment of the confirmed case series.** The delay-adjusted CFR among ascertained
   cases (0.504) is 1.38× the best estimate of the true CFR among all symptomatic cases (0.365).
   Arithmetically, that gap *is* the extra case undercount: a confirmed case series with a CFR half
   again as high as the disease's true CFR is a series that has kept the severe cases and lost the
   mild ones.
2. **The two channels have different last-resort capture mechanisms.** A death generates a burial
   alert, a burial-team visit and a post-mortem swab attempt — measured at 0.67 (Ituri) to 0.97
   (North Kivu) per alert in the anchor week, pooled 0.74, with 86.5% safe-burial coverage at the
   last national measurement. A *survivor* with mild or moderate BDBV illness has no equivalent
   backstop: if they do not present, or present and are not swabbed, nothing else will ever find
   them — and laboratory testing was completed for only 72% of *validated* alerts (US CDC MMWR).
   Bundibugyo presents more mildly than Zaire ebolavirus, which widens that asymmetry.
3. **The external statements are about cases.** WHO's "3 to 4 times larger", Africa CDC's "three
   times" and Yap Boum's "30–40% detected" all describe *cases*; WHO's own commentary treats deaths
   as the **more reliable** indicator of epidemic growth precisely because case ascertainment is low.

**The one serious challenge to this asymmetry** is the epiforecasts fit, which finds essentially
no severity enrichment (structural infection CFR 48.6% against a delay-corrected confirmed CFR of
46.1%) and therefore near-equal case and death undercounts. It is given weight — it widens the
`c_true` upper bound to 0.500, shades the case likelihood down and pulls the death median down —
but not controlling weight, for the four reasons set out in §3f. If it is right, the honest reading
is that the **death** figure here is too optimistic, which is why the death 90% interval was
extended downward.

**Interval widths.** The 90% interval is wider for cases (factor 1.69–3.05, a 1.80-fold span) than
for deaths (1.34–1.92, a 1.43-fold span), which is right: the case estimate rests on `c_true`, a
quantity with no direct measurement in this outbreak and a benchmark range of 0.25–0.51, while the
death estimate rests on process indicators published daily. Both intervals widened against last
week (cases 1.74-fold → 1.80-fold span; deaths 1.41-fold → 1.43-fold). Both contain the main
alternative routes in §5c: dropping both external likelihoods (case factor 2.12, inside
1.69–3.05), the widened `ρ_out` floor (death factor 1.82, inside 1.34–1.92) and the Mongbwalu
record-review value (1.64). Two scenarios sit just outside, and deliberately so, because they are
single-point substitutions rather than plausible national values: `c_true` at the adjusted 2007
Ugandan post-intervention CFR of 0.251 (case factor 3.06 against an hi90 of 3.05) and `ρ_out` at
North Kivu's own pooled swab-per-alert ratio of 0.972 (death factor 1.17 against an lo90 of 1.34),
which would require every other province to perform like the best one.

---

## 7. Comparison with the previous forecast

| | 2026-09-29 run | **this run** | change |
|---|---|---|---|
| anchor | 2026-09-26 — 8,067 / 3,901 | **2026-10-02 — 8,442 / 4,080** | +6 days, +375 cases, +179 deaths |
| cases ρ (factor) | 0.432 (2.31; 90% 1.76–3.07) | **0.441 (2.27; 90% 1.69–3.05)** | −0.04 on the factor |
| deaths ρ (factor) | 0.648 (1.54; 90% 1.32–1.86) | **0.637 (1.57; 90% 1.34–1.92)** | +0.03 on the factor |
| *structural only* (no external likelihood) | ρ_C 0.478 / ρ_D 0.664 | **ρ_C 0.471 / ρ_D 0.651** | **both deteriorate** |
| crude confirmed CFR | 0.4836 | 0.4833 | −0.0003 |
| `CFR_adj` (central) | 0.5043 | **0.5044** | flat (`u_T` 0.9589 → 0.9582) |
| incident community share of deaths | 62.9% (20–26 Sep) | **70.4% (27 Sep–2 Oct)** | **+7.5 pts — the fall reversed** |
| cumulative community share `g` | 0.6034 | 0.6078 | +0.0044 |
| two-province swab per death alert | 0.743 | 0.740 | flat (Ituri 0.704 → 0.672; NK 0.842 → 0.972) |
| parameters changed | — | `f` 0.665→0.672; `ρ_out` 0.635→0.630 with lo 0.480→0.455; `resid` 0.915→0.905 with lo 0.836→0.820; `pre_D` 0.978→0.979; `pre_C` 0.983→0.984; `c_true` hi 0.480→0.500; case likelihood 3.00 [1.90,4.75] → 2.80 [1.70,4.70]; **new** tempered death likelihood | `ρ_etc` unchanged |

**How the previous forecast compared with what has since been observed.** Ascertainment is not
directly observed, so there is no outturn to score the 2026-09-29 numbers against. What can be
checked is whether its *inputs* held up over the following six days:

* It **held `f` well above the observed community share rather than chasing the fall**, explicitly
  on the grounds that the fall had flattened into a plateau. The share then **rose to 70.4%**, so
  that decision was right and is repeated (and the prior is nudged up rather than jumped up).
* It **nudged `resid` up** on the recovery in alert verification (82.9% → ~92.9% pooled) and on
  WHO's 99.5% investigation rate. Neither indicator was refreshed — no WHO weekly report has
  appeared since SR 19 — while INSP's own reporting became *less* internally consistent and
  Africa CDC publicly warned that the case decline may be a surveillance artefact. That nudge was
  **not vindicated** and is reversed here.
* It **held `ρ_out` flat rather than raising it**, because the direct measure had fallen while the
  consistency inversion rose. The direct measure then stayed flat at the two-province level, so
  holding was right.
* It **assumed no newer ascertainment multiplier would appear.** That assumption **failed**: the
  epiforecasts nowcast was published on 1 October with data to 27 September. This is the single
  largest new piece of evidence in this run.

**What I changed as a result.**
(i) The anchor and every derived quantity move to 2026-10-02.
(ii) `resid` is **reversed downward** (0.915 → 0.905, lower bound widened) on the reporting-quality
deterioration and Africa CDC's 1 Oct surveillance-disruption warning.
(iii) `f` is nudged up (0.665 → 0.672) on the reversal in the community-death share, but far less
than the incident share moved, because a single noisy week with no independent corroboration should
not move a cumulative quantity far.
(iv) `ρ_out`'s median falls slightly (0.635 → 0.630) on Ituri's decline, and its **lower bound is
widened** (0.480 → 0.455) to carry the possibility implied by the new nowcast.
(v) `c_true`'s **upper bound is widened** (0.480 → 0.500) to admit the epiforecasts structural CFR
in the tail; its median is unchanged because every benchmark that measures BDBV severity directly
sits far below it.
(vi) The **case likelihood is shaded down** (median 3.00 → 2.80, lower bound 1.90 → 1.70): a
5-day-old, method-documented, this-outbreak estimate of ≈×2.2 displaces part of the weight that a
51-day-stale WHO statement was carrying.
(vii) A **new tempered death likelihood** is added (median factor 2.20, 90% [1.25, 3.85], temper
0.30), which is why the death factor rises 1.54 → 1.57 and its lower bound on `reporting_rate`
falls 0.539 → 0.522.
(viii) The output shape is unchanged from last week and matches the current contract: the full
19-quantile grid `lo90…hi90`, DRC only, 6 rows, no `horizon` column.

---

## 8. Main uncertainties

1. **`c_true` is still the single biggest lever on the case estimate**, and the plausible range
   widened this week. Moving it across its benchmark range moves the case factor from ×1.58 (at
   0.486, the epiforecasts structural CFR) to ×3.06 (at 0.251, the adjusted 2007 Ugandan value) —
   wider than the whole 90% interval. There is no serosurvey, no onset-dated line list and no
   ascertainment-adjusted CFR for *this* outbreak.
2. **The two best available estimates of the death channel disagree by a factor of 1.4** (0.637
   here against ≈0.45 from epiforecasts), and the disagreement is structural, not statistical: it
   is entirely about whether the unascertained cases are as fatal as the ascertained ones. Nothing
   in the permitted evidence resolves it. The death interval was widened downward rather than the
   median moved, and that choice is the main place a reader should push back.
3. **The never-alerted stage of the death pipeline is still not directly measured.** Every
   published swab ratio has *death alerts* in the denominator. The one figure that speaks to alert
   generation itself (North Kivu notifying 54.2% of expected community alerts) is now several weeks
   old. `ρ_out` between 0.455 and 0.972 moves the death factor from ×1.82 to ×1.17.
4. **Three of last week's process indicators could not be re-measured.** No WHO external situation
   report has appeared since SR 19 (14–20 Sep), so alert verification, isolation within 24 h and
   national safe-burial coverage are all carried from data at least 12 days before the anchor.
5. **INSP's own reporting became less internally consistent during the anchor window** — placeholder
   values, contradictory directions of change within a single report, a province's alert table
   entirely zero on a day it confirmed four cases, alert totals that do not reconcile, and headline
   indicators intermittently omitted. Every process ratio in §3 is therefore pooled over the window
   and used directionally.
6. **The community-death share reversal may be noise or may be the start of a trend.** 70.4% in one
   week against 62.9% the week before, with no independent weekly corroboration. If it persists,
   `f` is too low here and the death factor too small.
7. **Timing-basis mismatch.** The estimand is defined by symptom onset (cases) and date of death
   (deaths); the series is dated by confirmation/report. The Nishiura correction handles the
   report→death lag but cannot convert a confirmation-dated case curve into an onset-dated one.
8. **Infections vs symptomatic cases.** The freshest external anchor targets *infections*; this
   estimand targets *symptomatic cases*. Without a serosurvey, the conversion is unknown, so the
   new evidence is used to shade and widen rather than to set a level.
9. **The security and acceptance environment continued to deteriorate at the anchor** (a screening
   provider shot dead at Vulemba on 26 Sep; a party official beaten to death in Butembo on 27 Sep
   after an awareness broadcast; denial appeals in two territories; a doctor's death prompting
   union protests in Tshopo on 28 Sep; health-worker strikes over pay). If that continues, both
   `ρ_out` and `resid` are more likely to fall than rise.

---

## 9. Self-check (executed — `STEP 5` of the model script and the standalone
`reasoning/code/2026-10-06_underreporting-full_selfcheck.py`)

All checks **PASS**, 0 failures in both scripts:

* `reporting_rate` ∈ (0,1] on every row; `underreporting_rate` ∈ [0,1) on every row;
  `underreporting_factor` ≥ 1 on every row.
* Per metric the three quantities are the **same distribution** under the transforms, for the
  median **and every bound**: `underreporting_rate[loX] = 1 − reporting_rate[hiX]` and
  `underreporting_factor[loX] = 1 / reporting_rate[hiX]`, medians map to medians (tolerance 5e-4 on
  the rates, 5e-3 on the factor — i.e. within the stated rounding).
* Ordering `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90` holds on all six rows.
* Exactly **6 rows**; header matches the required contract **exactly**; no `horizon` or
  `days_from_anchor` column; `country` = `DRC` on every row; `forecast_date` = 2026-10-06 and
  `anchor_date` = 2026-10-02 on every row; rates to 3 dp, factor to 2 dp.
* `anchor_date` re-derived independently from the series inside both checks = **2026-10-02**
  (cases 8,442, deaths 4,080). ✔
* Case/death difference justified from the evidence (§6) and checked numerically
  (ρ_C 0.441 < ρ_D 0.637).
* Every current-outbreak figure traces to an in-repo file (§1, §3, §4); every web input is cited
  with a URL and a date (§2, §3f, §4c).
