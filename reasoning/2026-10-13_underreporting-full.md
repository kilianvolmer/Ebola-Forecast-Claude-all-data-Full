# Underreporting (ascertainment) nowcast — 2026 Bundibugyo virus disease outbreak, **DR Congo**

**forecast_date:** 2026-10-13 (pipeline runtime contract)
**Information cutoff (issue time):** 2026-10-13T00:00:00Z — nothing published after this is used
**Country:** DRC only (other countries enter only through the spillover forecast)
**anchor_date:** **2026-10-10**
**Output CSV:** `forecasts/underreporting/2026-10-13_full.csv` — **6 rows** = 2 metrics × 3 quantities

**Code (produces every CSV value):**

| File | Role |
|---|---|
| `reasoning/code/2026-10-13_underreporting-full_model.py` | anchor derivation + closures + CFR deconvolution + priors + Monte Carlo + CSV emission + embedded self-check (**this is the script that ran**) |
| `reasoning/code/2026-10-13_underreporting-full_selfcheck.py` | the same contract checks, standalone, re-deriving the anchor independently from the series |
| `reasoning/code/2026-10-13_underreporting-full_sensitivity.py` | sensitivity to the two external likelihoods, to the temper and to three alternative case likelihoods |
| `reasoning/code/2026-10-13_underreporting-full_cfr.json` | deconvolution intermediates |
| `reasoning/code/2026-10-13_underreporting-full_diagnostics.json` | every prior, every posterior quantile, the implied totals |

**Previous round consulted as a prior, not copied:** `reasoning/2026-10-06_underreporting-full.md`
and `forecasts/underreporting/2026-10-06_full.csv`. Changes are flagged **[CHANGE vs 10-06]**.
No `prior_forecasts/` directory is mounted for this run, so the comparison uses the in-repo files
(§7).

---

## 0. Headline

| Metric | `reporting_rate` median | 50% | 90% | `underreporting_factor` median (90%) |
|---|---|---|---|---|
| **cases** | **0.445** | 0.396 – 0.501 | 0.332 – 0.593 | **2.25** (1.69 – 3.01) |
| **deaths** | **0.643** | 0.595 – 0.691 | 0.524 – 0.755 | **1.56** (1.32 – 1.91) |

Movement against 2026-10-06: cases **2.27 → 2.25**, deaths **1.57 → 1.56**. Both improve slightly,
and for once the structural (mechanism-only) estimate improves too — the unweighted Monte Carlo
medians rise from ρ_C 0.471 → **0.475** and ρ_D 0.651 → **0.658**. Three things did it: the
incident community share of deaths fell back from 70.4% to 64.4%, the directly measured
swab-per-death-alert ratio rose from 0.740 to 0.776 across the two main provinces, and the testing
and alert cascade widened (samples +8.7% a day, national positivity 17.0% → 15.7%, alerts on
comparable days +24%). Against that, the epicentre itself dropped out of the national alert and
contact indicators on two of the seven anchor-window days, referral of investigated suspects
stayed stuck near half, and the one indicator that measures alert *generation* — North Kivu's
expected community alerts — fell to 26.8%. The external evidence base did **not** refresh: a fetch
of the epiforecasts page on 2026-10-13 shows it unchanged since 1 October (data to 27 September),
and no new WHO or Africa CDC multiplier has appeared.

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
portions were not read into this analysis, not summarised and not used. Sample counts, test
positivity and swab-per-alert ratios are used only as aggregate surveillance-coverage indicators.

---

## 1. Anchor, and the counts it rests on (all in-repo)

`anchor_date` = the latest date on or before the cutoff on which the DRC series reports either
cumulative confirmed cases or cumulative confirmed deaths. Derived inside the script from the
file, not asserted; re-derived independently in the standalone self-check.

| Item | Value | Source |
|---|---|---|
| `anchor_date` | **2026-10-10** | last row of `data/processed/DRC_numerical_data_daily.csv` (141 data rows, 139 usable) |
| Confirmed cases `C_T` | **8,978** | same row |
| Confirmed deaths `D_T` | **4,336** | same row |
| Recovered | **2,356** at 2026-10-10 | same row |
| Provenance of the anchor row | INSP SitRep **N°149**, reporting day 10 Oct 2026 | `data/processed/DRC_numerical_data_daily_metadata.json`, `insp_fallback`: date 2026-10-10, cases 8978, deaths 4336, recovered 2356, isolation 945, `report_number` 149 |
| Narrative source | SitReps N°143–N°149 (4–10 Oct) | `data/spread-summaries/spread_summary.json` row 0, `last_confirmed_case_date` 2026-10-10 |

`[CHANGE vs 10-06]` the anchor moves **2026-10-02 → 2026-10-10** (SitRep N°141 → N°149), eight
calendar days, **+536 confirmed cases** and **+256 confirmed deaths**.

Note on provenance: the GitHub mirror that normally feeds the series
(`INRB-UMIE/BDBV2026-Data`) is only current to **2026-10-06** (8,728 / 4,205); the 7–10 October
values entered through the metadata file's documented INSP fallback. The 2026-10-09 and
2026-10-10 rows therefore carry cases and deaths, while 2026-10-07 and 2026-10-08 carry only
recoveries and isolation — which is why the 7 and 8 October transitions below are checked against
the SitRep narration rather than against a series row. There is also no 2026-10-03 row (SitRep
N°142 is not narrated in the repo either); its 34 deaths are recovered by difference.

Derived at the anchor (printed by the script):

* crude confirmed CFR = 4,336 / 8,978 = **0.4830** (0.4833 at the previous anchor)
* resolved-case CFR = 4,336 / (4,336 + 2,356) = 4,336 / 6,692 = **0.6479**
* share of confirmed cases with a known outcome = 6,692 / 8,978 = **0.7454** — 2,286 cases (25.5%)
  still have no recorded outcome. Used only as an upper sanity bound on `CFR_adj`, never as an
  input.

### 1a. Data-quality checks actually run (all pass)

* The script asserts monotonicity of both cumulative curves and `deaths ≤ cases` on every usable
  row; **all pass**.
* **Six independent arithmetic closures on the death split.** INSP narrates, for each reporting
  day, the community deaths confirmed by post-mortem swab and the deaths in treatment centres.
  Every transition of the anchor window closes exactly (script prints `OK` six times):

| Day | SitRep | community + intra-CTE | day's deaths | cumulative | series row |
|---|---|---|---|---|---|
| 5 Oct | N°144 | 20 + 10 | 30 | 4,148 + 30 = **4,178** ✔ | 4,178 ✔ |
| 6 Oct | N°145 | 17 + 10 | 27 | **4,205** ✔ | 4,205 ✔ |
| 7 Oct | N°146 | 26 + 11 | 37 | **4,242** ✔ | (no row) |
| 8 Oct | N°147 | 14 + 19 | 33 | **4,275** ✔ | (no row) |
| 9 Oct | N°148 | 30 + 10 | 40 | **4,315** ✔ | 4,315 ✔ |
| 10 Oct | N°149 | 13 + 8 | 21 | **4,336** ✔ | 4,336 ✔ |

* **The case curve closes on the same days** (asserted): 8,603 → +62 → 8,665 → +63 → 8,728 → +59
  → 8,787 → +58 → 8,845 → +69 → 8,914 → +64 → **8,978**, each step matching the SitRep narration,
  and the anchor row matches the narration on both columns.
* **3 October recovered by difference:** 4,148 − 4,080 − 34 (the 4 Oct day's deaths) = **34 deaths
  on 3 Oct**, split not published; imputed at the window community share for the cumulative `g`
  only (§3a), which moves `g` by less than 0.001.
* The anchor sits **80 days** clear of the 22 July harmonisation batch (2,536 → 2,905 cases and
  1,033 → 1,269 deaths in one day) and no comparable batch has appeared since
  (`context_summary.json`, `surveillance_data_quality`).

### 1b. Reconciliation with other sources, and the disagreements

* **Totals.** WHO AFRO external situation report 21 (data as of 4 October) gives 8,603 confirmed
  cases and 4,148 deaths cumulative, exactly matching the series at 2026-10-04, and 487 confirmed
  cases and 224 confirmed deaths for the week ending 4 October (`spread_summary.json`). **The
  in-repo series governs; 8,978 / 4,336 at 2026-10-10 is what this nowcast uses.**
* **Community-death share now has independent corroboration again.** Africa CDC Director-General
  Jean Kaseya, speaking on 6 October 2026, put "at least 60 percent of deaths" outside treatment
  centres (AP copy via NY1, 7 October 2026; `effectiveness_summary.json` idx 0 and 85). That is
  the first external check on this quantity since WHO SR 19 (14–20 Sep, 61.3%), and it is
  consistent with the cumulative `g` = 0.610 computed here.
* **A new WHO weekly exists again.** SR 21 (data to 4 October) ended the three-week gap after
  SR 19, restoring the alert-cascade, contact-tracing and provincial safe-burial indicators that
  could not be re-measured last week. It does **not** restate a national safe-burial coverage
  figure, so SR 19's 86.5% is still the last national measurement of that indicator and is now
  20 days old.
* **The epicentre is missing from the national indicators on two anchor-window days.** Ituri
  transmitted no alert data for 8 October and neither alert nor contact-follow-up data for
  10 October; Sud-Ubangi transmitted nothing on 8, 9 and 10 October and South Kivu nothing on
  6 October (`context_summary.json`, idx 28, 194, 225). "the national alert series is not
  comparable from one day to the next" (idx 209). Every national ratio below is therefore pooled
  over the window and, where it matters, restricted to the days the epicentre reported.
* **Contact-tracing figures continue to disagree between sources and to measure different
  things.** Africa CDC's Kaseya (6 Oct): only 23% of expected contacts ever traced, more than 70%
  of new cases outside known contact lists. Al Jazeera (11 Oct): 23,741 of 29,535 identified
  contacts followed on 4 October = 80.4%. Congo Quotidien (12 Oct): North Kivu 13,021 of 16,510 =
  79%. The 23% and the 79–80% are the identification and the follow-up denominators respectively
  and no outlet reconciles them (`other_findings_summary.json` idx 0,
  `effectiveness_summary.json` idx 0).
* **North Kivu's community-engagement denominator is mis-entered in the national report** for
  8 October ("877 people engaged out of '4 75 expected'"), INSP itself flagging that the target
  must be confirmed against the provincial report (`context_summary.json` idx 134).
* **Mobility data reviewed, not used as an ascertainment input.**
  `data/processed/README_bdbv2026_mobility_data.md` and `data/raw/bdbv2026_mobility_data/` were
  reviewed again: `manifest.checked_at` is still **2026-07-27T00:18:32Z**, the snapshot hash is
  unchanged, and the matrices are static or end in 2025/early 2026. Nothing in them is measured at
  the anchor; they bear on spread and spillover, not on ascertainment completeness.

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
  <https://www.cdc.gov/mmwr/volumes/75/wr/mm7535e1.htm> (in repo at `flexible_summary.json`) —
  explicit CDC targets against observed values: **10.6 contacts identified per case** against a
  target of ≥20; only **15–20% of new cases** were persons previously identified as contacts;
  **59% of confirmed deaths outside treatment units** against a target of 0%; **laboratory testing
  completed for 72% of validated alerts** against a target of >90%; test positivity 24% against a
  target of 0%; only **49% of affected health zones** had at least one safe-burial team.
* **NEW this round — Institute for Disease Modeling / Gates Foundation preprint**, "Model-guided
  placement of decentralized diagnostics for spatial control of the 2026 Bundibugyo Ebola
  epidemic", medRxiv, posted **5 Oct 2026**, doi 10.64898/2026.09.29.26364338
  (<https://www.medrxiv.org/content/10.64898/2026.09.29.26364338v1.full>; in repo at
  `flexible_summary.json` idx 253). A spatial branching process over 470 health zones calibrated
  to public INSP/INRB reports gives **PCR access probability 0.60 in laboratory-served zones
  against 0.29 in unserved zones**, an **infection fatality ratio of 0.46**, contact tracing
  intercepting about 69% of offspring of PCR-confirmed index cases. It explicitly uses the
  epiforecasts BVD-OutbreakSize latent-burden anchor, so it is **not independent** of §4c(d).
* **NEW this round — INRB-led phylodynamics.** medRxiv preprint of 9 Oct 2026 (686 genomes,
  doi 10.64898/2026.10.07.26365001) places emergence in **late February 2026 (95% HPDI 21 Jan –
  25 Mar)**; the companion Virological.org report of 12 Oct 2026 (778 genomes) gives a tMRCA of
  **8 Mar 2026 (95% HPD 7 Feb – 30 Mar)**, an early doubling time of about 13 days and states the
  virus may have circulated two to three months before first laboratory confirmation
  (`flexible_summary.json` idx 251). The same report finds **778 genomes ≈ 12% of the 6,550
  confirmed cases** of 1 May – 6 Sep, with 30 of 55 case-reporting health zones unsequenced
  (idx 252).
* **NEW this round — peer-reviewed detection-delay backcast.** Verheyden & Mudogo, *Int J Infect
  Dis*, e-published **8 Oct 2026**, doi 10.1016/j.ijid.2026.109170 (`flexible_summary.json`
  idx 87): transmission onset back-calculated to 19 April 2026, **~20–38 circulating cases at the
  15 May declaration**, and the confirmed CFR rising from 12.1% to 44.3% over the series with the
  higher ratio among *suspected* than *confirmed* cases on 21 May read as progressive
  reclassification rather than rising virulence.
* **Confirmed-vs-total scale, context only:** ECDC CDTR week 33 (14 Aug 2026) records the
  2018–2020 North Kivu/Ituri outbreak as 3,470 cases = 3,317 confirmed + 153 probable, i.e.
  confirmed/total = **0.956** in a far better-ascertained Ebola response.

**(e) Prior elicitation.** Every judgment call is a named parameter in the script, elicited as
(median, 5th, 95th) with **asymmetric** intervals and sampled as a **two-piece ("split") normal**
on the logit scale (bounded quantities) or log scale (positive quantities), so the median and
*both* stated bounds are reproduced exactly.

**(f) Monte Carlo.** 300,000 joint draws over all inputs, pure standard library, seed 20261013.
Two external likelihoods enter as **importance weights** (§3f, §4c). Because ρ_C and ρ_D are tied
by the coherence identity, **the same weights are applied when marginalising both metrics** —
applying a case statement to ρ_C alone would silently assume `c_true` and `CFR_adj` absorb the
entire update and would leave the pair incoherent. Effective sample size **257,284 of 300,000**.

---

## 3. Signal by signal — DEATHS (ρ_D)

`ρ_D = [(1 − f)·ρ_etc + f·ρ_out] · resid · pre_D`

### 3a. `f` — true share of deaths occurring **outside** the designated ETC/transit network

**Prior: median 0.668, 90% [0.580, 0.752]** **[CHANGE vs 10-06: 0.672 → 0.668]**.

| Evidence at the anchor | Value | Source |
|---|---|---|
| INSP daily community/intra-CTE split, 4–10 Oct | 23/34, 20/30, 17/27, 26/37, 14/33, 30/40, 13/21 → **143/222 = 64.41%** | `spread_summary.json` row 0, SitRep N°143–149 |
| Previous windows | 27 Sep–2 Oct **70.39%**; 20–26 Sep 62.87%; 13–18 Sep 61.7%; 7–12 Sep 68.3%; 31 Aug–5 Sep 76.0% | this file + the 10-06 run |
| **Africa CDC DG Jean Kaseya, 6 Oct 2026** | "at least **60 percent** of deaths occur outside treatment centres" | AP via NY1, 7 Oct 2026 — `effectiveness_summary.json` idx 0, 85 |
| US CDC MMWR, data to 21 Aug | 59% of confirmed deaths outside treatment units (target 0%) | mm7535e1 |

**The jump reversed again**: 76.0% → 68.3% → 61.7% → 62.9% → 70.4% → **64.4%**. Six windows now
oscillate around the middle 60s with no trend, which is exactly the behaviour the previous two
runs assumed when they refused to chase the weekly number.

**Cumulative community-equivalent share `g`** (the quantity the model needs): carry the 10-06
run's g = 0.6078 at 4,080 deaths forward through the 143 community deaths of the anchor window
plus the imputed 21.9 of the unnarrated 3 October:

```
g = (0.6078 × 4,080 + 143 + 21.9) / 4,336 = (2,479.8 + 164.9) / 4,336 = 2,644.7 / 4,336 = 0.6099
```

(0.6078 last week.) The imputation of the 3 October split at the window share moves `g` by
0.0007; setting that day entirely to community or entirely to intra-CTE moves it by ±0.003, well
inside the prior's width.

**Why the median sits above `g`, and why the offset is cut.** `g` is what is *observed among
confirmed deaths*. Because ρ_out < ρ_etc, the deaths that are missed are disproportionately the
outside ones, so the observed share is a **lower bound** on the true share `f`. That argues a
positive offset. The **counter-mechanism strengthened this week**, which is why the offset falls
from +0.064 to **+0.058** (0.668 − 0.610): a death of a *known, admitted* patient who happens to
be cared for outside a standards-compliant structure is labelled a community death but is
**counted, not missed**, and North Kivu's share of patients held outside standards-compliant
structures **rose** to 31.2% (119/382) on 4 Oct, **33.1%** (156) on 7 Oct, 31.4% (149) on 8 Oct
and 31.2% (148) on 9 and 10 Oct, from 28.3–29.2% over 30 Sep–2 Oct (`context_summary.json`
idx 157). MSF independently put **34% of confirmed patients in non-specialised facilities** on
28 September (Al Jazeera, 11 Oct 2026; `effectiveness_summary.json` idx 86).

**Pushing `f` up:** Bas-Uélé still has no standards-compliant treatment centre and no ambulance
and held **26 patients in non-standard transit centres on 10 Oct** (ten on 7 Oct); only about
**46–53% of investigated validated suspects** were transferred to a transit or treatment centre on
each anchor-window day (§3d); **two confirmed cases escaped from the Pawa treatment centre** and
were still listed among Haut-Uélé's unresolved case-management challenges on 8, 9 and 10 Oct
(`context_summary.json` idx 169).

### 3b. `ρ_etc` — capture of deaths **inside** the treatment/transit network

**Prior: median 0.955, 90% [0.898, 0.990]** **[CHANGE vs 10-06: 0.957 → 0.955, bounds 0.900 →
0.898 and 0.991 → 0.990]**.

Deaths inside the network are counted patient by patient and reconciled daily, and the daily split
closes exactly on all six anchor-window transitions and against the series itself on every day
the series carries a row (§1a). Capacity improved: the **standards-compliant Isiro treatment
centre (Haut-Uélé) was officially handed over by WHO on 8 October** and construction of the Wamba
latrines began (`npi_summary.json` idx 188, 190; `context_summary.json` idx 241).

Residual loss keeping the median below 1, and marginally larger than last week:

* the **two Pawa escapes**, unresolved on three consecutive days — confirmed patients outside the
  control of the response, whose deaths would land in the outside channel if they occur;
* the **Mambasa treatment centre refused admission** to validated live alerts for lack of places
  on 9 and 10 October, and two patients refused their own transfer (`context_summary.json` idx 19,
  31, 37);
* Bas-Uélé's patients are all held in non-standard transit centres with no ambulance.

Independent corroboration of the small size of this loss: the epiforecasts joint fit estimates an
**abscond fraction of about 0.010 (30% CrI 0.010–0.011)**.

Note the mechanism: **over-saturation and non-compliant care raise `f`; they do not lower
`ρ_etc`** — a death of a known, admitted patient is still counted.

### 3c. `ρ_out` — capture of deaths **outside** the network (death alert → post-mortem swab → confirmation)

**Prior: median 0.635, 90% [0.450, 0.790]** **[CHANGE vs 10-06: median 0.630 → 0.635; lower bound
0.455 → 0.450; upper 0.785 → 0.790]**.

| Route | Arithmetic | Value |
|---|---|---|
| (a) Ituri swabs per safe-burial death alert, 4–10 Oct | 68/94, 65/96, 69/100, 74/106, 62/99, 63/91, 82/108 → 483/694 | **0.696** (0.672 last week) |
| (a′) North Kivu swabs per **new** alert, 4, 5, 8, 9, 10 Oct | 44/44, 45/45, 58/58, 36/36, 64/64 → 247/247 | **1.000** (0.972 last week) |
| (a″) two-province pooled, same convention as last week | 730/941 | **0.776** (0.740 last week) |
| (a‴) North Kivu swabs per **expected death** (new + carried-over backlog) | 247/421 | **0.587** |
| (b) WHO SR 19 national safe-burial coverage, 14–20 Sep (**still not refreshed**) | 1,176 safe and dignified burials after 1,359 death alerts | **0.865** |
| (c) cumulative internal-consistency inversion | ρ_out/ρ_etc = [g/(1−g)]·[(1−f)/f] = (0.6099/0.3901)×(0.332/0.668) = 1.5634 × 0.4970 = 0.7769 → ρ_out = 0.7769 × 0.955 | **0.742** |
| (d) floor — the outbreak's own retrospective record review (Mongbwalu) | 57 notified of 102 true deaths | **0.559** |

Ituri's **safe-burial coverage** was flat at 482/694 = **69.5%** of alerts (69.3% last week), with
20.8–32.3% of alerts failing each day on resistance at Bambu, Mambasa, Mangala, Fataki, Mandima,
Komanda, Nyankunde, Mongbwalu and Nia-Nia (`npi_summary.json` idx 4; `context_summary.json`
idx 63). North Kivu swabbed "without failure" on every narrated day but carries a persistent
**backlog of unresolved burial alerts** — 44 carried into 4 Oct, 51 into 9 Oct, 37 into 10 Oct,
48 out of 10 Oct — which is roughly steady, so in *flow* terms swabs match new alerts; the 0.587
figure is what that backlog looks like if it is counted as loss rather than as delay, and it is
carried as a sensitivity scenario rather than as the central value because the backlog clears.

**The never-alerted stage is the larger loss, it is still only indirectly measured, and the one
indicator that speaks to it deteriorated sharply:**

* **WHO SR 21, North Kivu, 4 Oct: only 201 of 750 expected community alerts (26.8%) were
  reported**, with participation in planned community-engagement activities at 19.2%
  (910/4,750) (`npi_summary.json` idx 74); INSP puts it at 269 of 650 (**41.4%**) on 7 October
  (`context_summary.json` idx 100). The comparable figure several weeks ago was 54.2%.
* **Bas-Uélé's weak upward reporting of community-death alerts** was listed among its unresolved
  challenges on 6 and 7 October (`context_summary.json` idx 186).
* A first confirmed case at **Mataba (Kalunguta, North Kivu) died and the body was handled outside
  safe-burial protocol**, authorities having to appeal at a public parade for anyone who handled
  it to come forward (Radio Moto, 6 Oct 2026; `acceptance_summary.json` idx 99).
* AP via NY1 (7 Oct) reports **families resisting the reporting of deaths and the taking of
  samples, and rushing funerals** in North Kivu (`acceptance_summary.json` idx 2).
* North Kivu's burial and decontamination teams worked **only under escort throughout 7–10 Oct**
  after a decontamination team was attacked at the Boikeni health centre on 7 Oct and a burial
  team at the Bundji quarter office on 8–9 Oct (`context_summary.json` idx 198); families and
  youths **seized two bodies from the Bunia ISTM treatment centre** on 5 Oct, police firing
  warning shots (`acceptance_summary.json` idx 94).
* Ituri's burial and infection-prevention teams at Kilo, Nia-Nia, Mandima, Damas, Mambasa and
  Fataki still **lack means of transport** (9–10 Oct) and no infection-prevention or burial kit
  was supplied anywhere in the province on any day of 6–10 Oct (`context_summary.json` idx 7, 30).

External benchmark on the same measurement (Dalziel et al. 2018): 0.27–0.68 early, ≥0.83 by
~6 months. At five months this outbreak sits between those regimes.

**Why the median moves only 0.630 → 0.635 while the lower bound widens again.** The *directly
measured* capture-given-alert improved on both provinces (pooled 0.740 → 0.776), which argues up.
Alert *generation*, the stage the measured ratios cannot see, deteriorated on the only indicator
that measures it (54.2% → 26.8–41.4% of expected community alerts in North Kivu), which argues
down. Netting those, the median gets a small upward nudge and the **lower bound is widened
0.455 → 0.450** so that a large never-alerted loss stays live in the tail.

### 3d. `resid` — residual national reporting loss

**Prior: median 0.910, 90% [0.825, 0.977]** **[CHANGE vs 10-06: 0.905 → 0.910, bounds 0.820 →
0.825 and 0.975 → 0.977]** — a small, deliberately small, partial reversal of last week's cut.

*Improving, and measurably:*

* **Testing coverage up, positivity down.** Samples analysed per day: 331, 311, 523, 393, 390,
  431, 445 over 4–10 Oct (mean **403.4**) against 270, 380, 328, 474, 452, 323 over 27 Sep–2 Oct
  (mean **371.2**), i.e. **+8.7%**; mean national positivity fell **17.0% → 15.7%** (20.4% on
  2 Oct against 14.3% on 10 Oct). Positives per day were flat (62.5 → 62.0), so the extra testing
  widened the net rather than chasing confirmations (`context_summary.json` idx 265).
* **Alert volume up.** WHO SR 21: 17,005 alerts nationally over 28 Sep–4 Oct, 2,429/day, **+14.7%**
  on the 14,830 (2,119/day) of the preceding week. On INSP's daily series, restricted to the five
  anchor-window days on which the epicentre reported, alert volume averaged **2,893** against
  2,331 over 27 Sep–2 Oct (**+24%**) and validated suspects **445/day** against 397 (**+12%**).
* **Investigation of validated suspects improved**: 2,835 of 2,857 (99.2%) in WHO's week, up from
  97.1%; 100% on every INSP day of the window.
* **A fresh independent weekly exists again** (SR 21), ending the three-week corroboration gap.
* **INSP's contact-follow-up comparators stopped failing.** The placeholder, the verbatim repeats
  and the contradictory directions of change seen on 27–29 Sep and 2 Oct did not recur anywhere in
  4–10 Oct; follow-up ran **82.0, 80.0, 83.5, 83.1, 81.0%** on 6–10 Oct against 73.1–81.3% in the
  previous window, with a WHO weekly average of 78.5% — still far below the 95% operational
  threshold (`context_summary.json` idx 18).
* Laboratory network consolidated at **26 active laboratories**, >4,700 samples/day reported
  capacity, Bas-Uélé now testing locally at Buta (WHO, 4 Oct; `context_summary.json` idx 276).

*Deteriorating, and the reason the move is only +0.005:*

* **The epicentre dropped out of the national indicators twice.** Ituri transmitted no alert data
  at all for 8 October and neither alert nor contact-follow-up data for 10 October, so the national
  alert and contact figures of those days exclude the province holding ~74% of cumulative confirmed
  cases; Sud-Ubangi transmitted nothing on 8, 9 and 10 October; South Kivu nothing on 6 October.
* **Alert verification fell**, 96.4% → 92.5% week-on-week (WHO SR 21), and INSP verified only
  57.9% of the 2,688 alerts of 30 September.
* **Africa CDC, 6 Oct (Kaseya):** only **23% of expected contacts** traced, **more than 70% of new
  cases** arising outside known contact lists, contact tracing "the biggest challenge of the
  response to date"; MSF's Stephanie Hoffmann called the response "chaotic"
  (`effectiveness_summary.json` idx 85). Al Jazeera (25 Sep) put expected contacts at ~420,000
  against ~30,000 listed.
* **The referral cascade is stuck at about half**: 112/256 (43.8%) on 4 Oct, 256/494 (51.8%) on
  6 Oct, 267/506 (52.8%) on 7 Oct, 114/270 (42.2%) on 8 Oct, 219/473 (46.3%) on 9 Oct, 143/310
  (46.1%) on 10 Oct; WHO's weekly 1,485/2,835 = 52.4%, "timely isolation and referral remains the
  principal weakness in the cascade". **Bas-Uélé transferred none of its 15 validated suspects on
  6 Oct** and its two newly confirmed Ganga cases were still not isolated on 9 Oct; **Ituri
  referred 0 of its validated live point-of-control alerts on 9 Oct and 1 of 5 on 10 Oct**
  (`context_summary.json` idx 19, 215).
* **Security and access**: a surveillance focal point was wounded with machete blows during an
  investigation in Kabondo (Tshopo) on 6 Oct and a team tracing contacts around a community death
  was attacked the same day; twelve youths stoned a rapid-response team at Biakato (Ituri) on
  8 Oct; the Butuhe point of control has not functioned since the 26 Sep killing of its provider
  and the Avakubi and Zunguluka points of control were non-functional on 9–10 Oct
  (`context_summary.json` idx 198, 206, 262, 271, 278; `acceptance_summary.json` idx 95).
* **Supply**: Bas-Uélé's provincial health division had **no diesel at all** (7 Oct) and **zero
  ERVEBO doses** (8–9 Oct); Ituri's front-line vaccination stayed suspended all week; no
  infection-prevention kit was supplied anywhere in Ituri on any day of 6–10 Oct; North Kivu's IPC
  scorecard mean was 31.6–33%.
* **Concealment**: Bas-Uélé's security pillar held discussions with the security services, the
  national intelligence agency and the migration directorate on the search for **contacts hidden
  in the community** (7 Oct, `context_summary.json` idx 285).
* **Order-of-magnitude check on "validated alerts never tested".** Over 4–10 Oct, 2,824 samples
  were analysed nationally against 2,807 validated suspected cases *plus* at least 730 post-mortem
  swabs in Ituri and North Kivu alone, so once body swabs are netted out there is materially less
  than one living-person sample per validated suspect. The US CDC's 72% of validated alerts tested
  (data to 21 Aug, >90% target) is not contradicted and is not clearly improved on; this is a
  coarse check, since the sample count includes repeats and two days lack the epicentre.

Net: a **small improvement**, 0.905 → 0.910, with the interval kept wide on the low side. This is
the most contestable parameter move of the round (§8.5).

### 3e. `pre_D` / `pre_C` — the pre-declaration block

**`pre_D` = 0.979 [0.951, 0.994]; `pre_C` = 0.984 [0.960, 0.996]** — **[no net change vs 10-06,
for a stated reason]**.

Events before the 15 May 2026 declaration that never entered any series. Two offsetting movements:

1. **Mechanical shrinkage.** The block is fixed in absolute size, so its *share* falls as the
   cumulative grows: deaths 4,080 → 4,336 (×1.0627) and cases 8,442 → 8,978 (×1.0635), so last
   run's shortfalls 1 − 0.979 = 0.0208 and 1 − 0.984 = 0.0162 scale to **0.0196** and **0.0152**,
   i.e. pre_D 0.9804 and pre_C 0.9848.
2. **The emergence date moved earlier.** The INRB-led preprint of 9 Oct (686 genomes) puts
   emergence in **late February** (95% HPDI 21 Jan – 25 Mar) and the companion report of 12 Oct
   (778 genomes) gives a tMRCA of 8 Mar with an early doubling time of ~13 days, stating the virus
   may have circulated **two to three months** before first laboratory confirmation — a longer and
   slower-growing unobserved window than the 8 Mar / 11.7 d used last week, which *enlarges* the
   block.

The absolute block remains anchored by this outbreak's own retrospective record review (Mongbwalu:
**45 community deaths for 1 Apr–14 May never notified**, against 4 confirmed deaths nationally on
14 May) and bounded above by the now peer-reviewed back-calculation (*Int J Infect Dis*, 8 Oct
2026): **~20–38 circulating cases at the 15 May declaration**. A block of 45–100 missed deaths
against 4,336 is 1.0–2.3%, which brackets the 2.1% carried here. (1) and (2) offset, so the
numbers are held.

### 3f. The external death signal, and how it is weighted

**epiforecasts BVDOutbreakSize** — a live joint Bayesian renewal model of this outbreak maintained
by Sam Abbott, Kath Sherratt, Samuel Brand and Sebastian Funk, fitting DRC suspected cases, deaths,
laboratory-confirmed cases and Uganda exportations in a single posterior. In repo as a data source
at `flexible_summary.json` idx 29 (<https://github.com/epiforecasts/BVDOutbreakSize>). The
rendered report <https://epiforecasts.io/BVDOutbreakSize/stable/estimates/national> was fetched
again on **2026-10-13** and still reads **"Last updated: 1 October 2026. Data as of: 27 September
2026"** — the model has **not been re-run** since last week's round, so this evidence is now
**13 days stale at the anchor** rather than 5.

Quoted figures (unchanged):

* **Cumulative infections**, reported and unreported: 30% 16,297–19,667, 60% 14,801–21,712,
  90% 12,196–25,514, against **8,116** laboratory-confirmed cases at the cut-off — "roughly
  1.5–3.1× as many infections".
* **Delay-corrected confirmed CFR 46.1% (90% CrI 41.8–50.7%)**, naive confirmed ratio 48.3%, and
  **structural (infection-based) CFR 48.6% (90% CrI 37.3–59.7%)**.
* Surveillance-parameter table: `death_ascertainment` 30% CrI 0.875–0.914 (90% 0.782–0.952),
  `death_confirmation` 30% CrI 0.438–0.529 (90% 0.324–0.697), `abscond_fraction` ≈ 0.010.

**Implied death reporting rate** (structural CFR × cumulative infections ÷ confirmed deaths at
their own cut-off):

```
median: 0.486 × ~17,900 = ~8,700 true deaths ;  3,924 / 8,700  ≈ 0.45   (factor ≈ 2.2)
90% env: 0.373 × 12,196 = 4,549  →  3,924/4,549 = 0.86  (factor 1.16)
         0.597 × 25,514 = 15,232 →  3,924/15,232 = 0.26 (factor 3.85)
```

**How it enters, and why it is discounted.** As a **tempered** importance-weighting likelihood on
the death factor 1/ρ_D: split-lognormal with median **2.20**, 90% **[1.25, 3.85]**, raised to the
power **`EXT_D_TEMPER` = 0.30**. The five stated grounds:

1. **Their cumulative infection count is prior-dominated.** The page's own diagnostic: the fit
   moves the cumulative infection count by **−0.05** prior interquartile ranges, against −1.09 for
   outbreak age and −1.17 for doubling time.
2. **Their structural infection CFR of 48.6% lies above the whole published BDBV benchmark range**
   — pooled 32.8% (25.8–40.2), ascertainment-adjusted 25.1–31.4% — and far above this outbreak's
   own best-ascertained subgroup (health-care workers, now **47 deaths among 245 infections =
   19.2%** on WHO's 4 Oct key figures). A CFR among *infections* above the crude CFR among
   *confirmed* cases is an identifying assumption, not a measurement, and it is the sole reason
   their death and case multipliers coincide.
3. **Their own death stream misfits**: `expected_confirmed_deaths_T` 30% CrI 3,607–3,715 against
   the 3,924 confirmed deaths reported at their cut-off, a ~6% undershoot on precisely the stream
   that carries the death-channel information.
4. **It is not independent of the case-side update** (§4c(d)), nor of the IDM preprint (§4c(e)),
   which uses it as a latent-burden anchor.
5. **It is now 13 days stale and unrefreshed.**

The temper is **held at 0.30** rather than cut for staleness, because the sensitivity table
(`…_sensitivity.py`) shows the choice barely moves the answer:

| external likelihoods | ρ_C 5 / 50 / 95% | ρ_D 5 / 50 / 95% |
|---|---|---|
| none | 0.324 / **0.475** / 0.680 | 0.530 / **0.658** / 0.772 |
| case only | 0.333 / **0.447** / 0.596 | 0.527 / **0.648** / 0.760 |
| case + death, temper 0.15 | 0.333 / 0.446 / 0.594 | 0.526 / 0.646 / 0.758 |
| **case + death, temper 0.30 (used)** | 0.332 / **0.445** / 0.593 | 0.524 / **0.643** / 0.755 |
| case + death, temper 0.50 | 0.331 / 0.444 / 0.592 | 0.523 / 0.641 / 0.752 |
| case + death, temper 1.00 (no discount) | 0.329 / 0.441 / 0.588 | 0.519 / 0.634 / 0.745 |
| case likelihood held at last week's 2.80 [1.70, 4.70] | 0.327 / 0.443 / 0.596 | 0.522 / 0.642 / 0.755 |
| case likelihood at the WHO 3–4× alone (3.50 [2.80, 4.30]) | 0.270 / 0.329 / 0.400 | 0.475 / 0.590 / 0.708 |
| case likelihood at the model-based ≈2.0 (2.00 [1.50, 3.10]) | 0.379 / 0.507 / 0.630 | 0.548 / 0.662 / 0.769 |

Even at full weight the death median moves only 0.643 → 0.634. The **case** likelihood is the lever
that matters: the last two rows show the whole live disagreement in the literature, ×3.04 if the
WHO statement is taken alone against ×1.97 if the two model-based estimates are.

### 3g. Deterministic death arithmetic (medians)

```
(1 − f)·ρ_etc = 0.332 × 0.955 = 0.317060
f·ρ_out       = 0.668 × 0.635 = 0.424180
sum                            = 0.741240
× resid 0.910                  = 0.674528
× pre_D 0.979                  = 0.660363      →  ρ_D(det) = 0.6604, factor 1.51
```

---

## 4. Signal by signal — CASES (ρ_C)

### 4a. Observed vs expected CFR (the dominant case signal)

Crude confirmed CFR at the anchor = **0.4830**. Nishiura deconvolution on the confirmation-dated
incidence (script output):

| delay (mean, sd) | `u_T` | `CFR_adj` |
|---|---|---|
| 3 d, 2.5 | 0.9751 | 0.4953 |
| 4 d, 3.0 | 0.9678 | 0.4990 |
| **5 d, 4.0 (central)** | **0.9603** | **0.5029** |
| 6 d, 4.5 | 0.9530 | 0.5068 |
| 8 d, 6.0 | 0.9384 | 0.5146 |
| 10 d, 7.0 | 0.9239 | 0.5227 |

`CFR_adj` prior: **0.5029, 90% [0.4953, 0.5227]** (0.5044 last week; `u_T` 0.9582 → 0.9603 because
the recent daily case increments flattened slightly). The correction is deliberately *upward* — it
removes from the denominator the deaths that have not yet happened among recently confirmed cases,
so that **delay is not counted as underreporting**. The delay-adjusted CFR of 0.503 sits well below
the resolved-case CFR of 0.648, as it must, and close to the epiforecasts delay-corrected confirmed
CFR of **46.1% (90% CrI 41.8–50.7%)** computed on the same series by a different method.

**`c_true` — true eventual CFR among all symptomatic BDBV cases: 0.365, 90% [0.265, 0.500]**
**[CHANGE vs 10-06: lower bound 0.270 → 0.265; median and upper bound unchanged]**.

The median sits above the two ascertainment-adjusted BDBV anchors (0.314 pre-intervention, 0.251
post-intervention) and above the pooled 0.328, because 2026 DRC access is far worse than 2007
Uganda's; it sits below the crude historical upper ranges, which are themselves
ascertainment-inflated.

*Internal anchor, refreshed and now lower.* The best-ascertained subgroup in this outbreak,
health-care workers, stood at **47 deaths among 167 infections (28.1%)** on WHO's data of 13 Sep,
but at **47 among 245 (19.2%)** on WHO's key figures for 4 Oct and **49 among 270 (18.1%)** on
Africa CDC's indicators of 1 Oct (`context_summary.json` idx 1). Infections grew ~47% while deaths
grew ~0%, so most of that fall is **outcome-resolution lag**, not a real severity change, and the
eventual subgroup CFR will be higher. Health workers also get the earliest care, so the subgroup
CFR is a **lower bound** on the population true CFR. The honest response is to widen the lower tail
a little (0.270 → 0.265) and leave the median alone.

*Upper tail.* Two model-based structural CFRs sit far above every measured BDBV value —
epiforecasts' infection CFR 48.6% and the IDM preprint's infection fatality ratio 0.46 — but the
latter anchors on the former, so they are one piece of evidence, not two. Both remain admitted at
the hi bound of 0.500 rather than in the median.

The ratio `CFR_adj / c_true` = 0.5029 / 0.365 = **1.38** is the severity enrichment of the
confirmed case series, and it is what makes the case gap larger than the death gap: the missing
block is predominantly **mild-to-moderate illness that recovers without ever being swabbed**.
Bundibugyo presents more mildly than Zaire ebolavirus and bleeding is uncommon, so a large share
of true cases is clinically indistinguishable from malaria or other febrile illness at first
contact. Independent support for reading the confirmed CFR as an ascertainment artefact rather
than a severity measurement arrived twice this week: the *Int J Infect Dis* paper of 8 Oct reads
the rise from 12.1% to 44.3% as progressive reclassification, and the medRxiv v2 of 9 Oct
(data to 6 Oct, 8,728/4,205) concludes that zone-level reported fatality ratios "are not yet
interpretable as fatality", that a **1.25-fold** between-province difference in the ratio of death
to case ascertainment suffices to produce the North Kivu/Ituri contrast, and recommends auditing
ascertainment (`flexible_summary.json` idx 38, doi 10.64898/2026.07.28.26359162).

### 4b. Coherence identity

```
ρ_C = (c_true / CFR_adj) · ρ_D · (pre_C / pre_D)
    = (0.365 / 0.5029) × 0.660363 × (0.984 / 0.979)
    = 0.725788 × 0.660363 × 1.005107
    = 0.48173                                   →  ρ_C(det) = 0.4817, factor 2.08
```

### 4c. External detection likelihood on the case factor 1/ρ_C

**Prior: split-lognormal on the factor, median 2.70, 90% [1.70, 4.60]**
**[CHANGE vs 10-06: 2.80, [1.70, 4.70] → 2.70, [1.70, 4.60]]**.

| Statement | Multiplier | Staleness at this anchor |
|---|---|---|
| **WHO Secretariat, second IHR (2005) Emergency Committee meeting report** — "Triangulation across multiple methods and data sources further estimated that the true size of the epidemic is **3 to 4 times larger** than reflected by surveillance data" (<https://www.who.int/news/item/28-08-2026-second-meeting-of-the-ihr-emergency-committee-on-the-epidemic-of-ebola-bundibugyo-virus-disease-in-the-democratic-republic-of-the-congo---meeting-report>; in repo at `flexible_summary.json` idx 150) | 3–4× | indicators to 12 Aug — **59 days** |
| **Africa CDC**, AP copy via ABC News, 2 Sep — "the true number of cases may be **three times** the recorded figure" | 3× | **38 days** |
| **Africa CDC's Yap Boum**, AP via The Canadian Press, 21 Aug — **30–40% of cases detected** | 2.5–3.3× | **50 days** |
| **epiforecasts BVDOutbreakSize** — cumulative *infections* 12,196–25,514 (90% CrI) against 8,116 confirmed, "roughly **1.5–3.1×** as many infections" | ≈2.2× central | data to 27 Sep, published 1 Oct — **13 days**, and **not re-run** (page fetched 2026-10-13) |
| **NEW — IDM / Gates Foundation preprint, 5 Oct 2026** — PCR access probability **0.60** in laboratory-served zones against **0.29** in unserved zones, i.e. an infection-detection probability near 0.5–0.6 once weighted towards the lab-served epicentre | ≈1.7–2.0× on infections | **8 days**, but anchored on epiforecasts |

A web check on 2026-10-13 found **no third IHR Emergency Committee meeting** and no newer WHO or
Africa CDC multiplier, so the three official statements have simply aged. Meanwhile a *second*
model-based estimate now argues below 3×, and both model-based estimates use **infections** as the
denominator, whereas this estimand is **symptomatic cases**, so the implied multiplier on
symptomatic cases is at most what they state.

Net judgment: shade the median **2.80 → 2.70** and the upper bound **4.70 → 4.60**; hold the lower
bound at 1.70, because nothing argues the undercount is smaller than that. The interval is kept
wider than the union of all five entries because none of the three official statements publishes a
method, denominator or credible interval.

Older quantified figures remain context only and do **not** enter: ECDC's modelling overview of
17 Jun 2026
(<https://www.ecdc.europa.eu/en/publications-data/overview-available-modelling-evidence-inform-scale-and-potential-spread>)
reports cumulative *infections* as of 13 June at 3.0–10.2× the reported cases (90% CrI) at a data
cut-off 119 days before this anchor; the Imperial College MRC GIDA report of 18 May 2026
(<https://www.imperial.ac.uk/mrc-global-infectious-disease-analysis/research-themes/preparedness-and-response-to-emerging-threats/report-ebola-18-05-2026/>)
estimated 400–800 true cases against 336 *suspected* reported, a different denominator at the very
start of the outbreak.

### 4d. Other case signals, direction and rough magnitude

| Signal | Direction on ρ_C | Rough magnitude at this anchor | Source |
|---|---|---|---|
| Elevated apparent CFR (0.503 adjusted vs 0.365 true) | ↓ | the dominant term: ×1.38 gap | §4a |
| Detection outside known contact chains | ↓ | **>70% of new cases outside known contact lists**; only **23% of expected contacts** ever traced; ~420,000 expected against ~30,000 listed | Africa CDC (Kaseya) via AP/NY1, 6–7 Oct 2026; Al Jazeera 25 Sep |
| Validated suspects investigated but never isolated/referred | ↓ | **42–53% referred** on each anchor-window day; WHO weekly 52.4%, "the principal weakness in the cascade"; Bas-Uélé referred 0 of 15 | `context_summary.json` idx 215 |
| Validated alerts never tested | ↓ | 72% tested against a >90% target (21 Aug); not clearly improved — see the order-of-magnitude check in §3d | US CDC MMWR mm7535e1 |
| Alert verification falling | ↓ (mild) | 96.4% → **92.5%** week-on-week; 57.9% on 30 Sep | WHO SR 21 |
| Epicentre absent from national indicators | ↓ (mild) | Ituri missing on 8 and 10 Oct; Sud-Ubangi 8–10 Oct; South Kivu 6 Oct | `context_summary.json` idx 28, 194, 225 |
| Care-seeking barriers, denial, refusal, abscondment | ↓ | bodies seized at Bunia ISTM (5 Oct); team stoned at Biakato (8 Oct); machete attack on a surveillance focal point in Kabondo (6 Oct); rumours that Beni's Ebola and emergency services had closed (6–8 Oct); "contacts hidden in the community" in Bas-Uélé (7 Oct); a rapid survey into weak health-service utilisation started at Kolu, Isiro (6 Oct) | `acceptance_summary.json` idx 2, 94, 95, 96; `context_summary.json` idx 244, 278, 285 |
| Indirect evidence of care avoidance | ↓ | Viadana general referral hospital (Bas-Uélé): utilisation 7,009 (May) → 4,874 (Sep), bed occupancy 20% against 70% expected | `context_summary.json` idx 283 |
| **Testing volume up, positivity down** | ↑ | 371 → 403 samples/day, positivity 17.0% → 15.7% | `context_summary.json` idx 265 |
| **Alert and investigation volume up** | ↑ | alerts +14.7% (WHO) / +24% on comparable INSP days; validated suspects +12%; investigation 97.1% → 99.2% | WHO SR 21; `npi_summary.json` idx 0 |
| Contact follow-up improving | ↑ (small) | 80.0–83.5% daily against 73.1–81.3%, still below the 95% threshold | `context_summary.json` idx 18 |
| Isolation and laboratory capacity built out | ↑ (small) | Isiro compliant ETC handed over 8 Oct; 26 active laboratories, >4,700 samples/day capacity, Bas-Uélé testing at Buta | `context_summary.json` idx 241, 276 |

### 4e. Signals the permitted evidence does **not** let me assess

* **No serosurvey of BDBV in the affected provinces**, so the asymptomatic fraction — and therefore
  the exact conversion between an infection-based denominator (epiforecasts, IDM) and the
  symptomatic-case denominator used here — is unmeasurable. A new Nature Communications study
  (8 Oct 2026, doi 10.1038/s41467-026-77653-3; `flexible_summary.json` idx 257) found
  species-specific BDBV-reactive IgG in **49 of 1,159 (4.2%)** hunters and close contacts in
  forested Guinea, a region with **no recorded BDBV outbreak**, which means a serosurvey here would
  itself have to contend with appreciable background seroreactivity. That makes this gap harder to
  close, not easier, and is the main reason the infection-denominator estimates are used to *shade
  and widen* rather than to set a level.
* **No capture–recapture on this outbreak's own line lists** — the repo carries no second,
  independent case list that could be matched. The external capture–recapture papers are priors on
  mechanism, not measurements of this outbreak.
* **No published probable-case or probable-death count for DRC**, so the confirmed-to-total ratio
  cannot be measured directly here (the 0.956 from 2018–2020 is only a scale anchor).
* **No onset-dated line list.** The series is confirmation-dated, so the deconvolution corrects a
  report→death delay while the estimand is defined by onset (cases) and date of death (deaths).
* **No independent all-cause excess-mortality estimate** for the affected health zones.
* **No refreshed national safe-burial coverage.** WHO SR 21 gives provincial burial figures but not
  the national coverage ratio, so SR 19's 86.5% is 20 days old.
* **Genomic coverage cannot stand in for ascertainment.** 778 genomes ≈ 12% of confirmed cases and
  30 of 55 case-reporting health zones are unsequenced, with sampling heavily Ituri-weighted, so
  sequencing coverage measures laboratory throughput, not case capture.

---

## 5. Combination, results, and what the CSV values are

Monte Carlo, 300,000 draws, seed 20261013, ESS 257,284.

| | deterministic median | MC, both likelihoods **off** | MC, case likelihood only | **MC posterior (used)** |
|---|---|---|---|---|
| ρ_C | 0.4817 (×2.08) | 0.4751 (×2.10) | 0.4474 (×2.24) | **0.4452 (×2.25)** |
| ρ_D | 0.6604 (×1.51) | 0.6576 (×1.52) | 0.6479 (×1.54) | **0.6434 (×1.55)** |

Posterior quantiles (before the 3-dp rounding the CSV carries):

* ρ_C: 5% 0.3319 · 25% 0.3962 · **50% 0.4452** · 75% 0.5006 · 95% 0.5932
* ρ_D: 5% 0.5244 · 25% 0.5946 · **50% 0.6434** · 75% 0.6909 · 95% 0.7554

**How the CSV rows are produced** (`rows_for()` in the model script). `reporting_rate` is the
posterior quantile vector **rounded to 3 dp first**; the other two quantities are then derived from
those *rounded* values, so the three are exactly the same distribution under the monotone
transforms. Both transforms are **decreasing**, so the tails swap:

```
reporting_rate[loX]        = the (50 − X/2)th percentile of ρ
underreporting_rate[loX]   = 1 − reporting_rate[hiX]
underreporting_factor[loX] = 1 / reporting_rate[hiX]
```

Worked example, **cases**: `reporting_rate` lo90 = 0.332 and hi90 = 0.593 ⇒ `underreporting_rate`
hi90 = 1 − 0.332 = **0.668** and lo90 = 1 − 0.593 = **0.407**; `underreporting_factor`
hi90 = 1/0.332 = 3.0120 → **3.01** and lo90 = 1/0.593 = 1.6863 → **1.69**. Median:
1 − 0.445 = **0.555** and 1/0.445 = 2.2472 → **2.25**.
**Deaths**: median 1 − 0.643 = **0.357** and 1/0.643 = 1.5552 → **1.56**; lo90 0.524 ⇒ factor
hi90 = 1/0.524 = 1.9084 → **1.91**; hi90 0.755 ⇒ factor lo90 = 1/0.755 = 1.3245 → **1.32**.

### 5a. Coherence and closure checks (printed by the script)

* **Implied true CFR** = `CFR_adj · ρ_C/ρ_D` = 0.5029 × 0.4452 / 0.6434 = **0.3480**, inside the
  pooled BDBV benchmark 0.258–0.402 and inside the wide historical range 0.25–0.51. ✔
* **Closure on the death decomposition.** The posterior ρ_D implies
  `(1−f)ρ_etc + f·ρ_out` = 0.6434 / (0.910 × 0.979) = **0.7222**; at f = 0.668 and ρ_etc = 0.955
  that is ρ_out = **0.607**, i.e. the joint posterior sits a little below the ρ_out prior median of
  0.635 and comfortably inside its 90% interval [0.450, 0.790]. ✔
* **Against the independent nowcast.** Scaling epiforecasts' cumulative-infection 30% CrI
  (16,297–19,667 at 8,116 confirmed on 27 Sep) to this anchor's 8,978 confirmed gives
  **18,028 – 21,756** implied true cases; the implied corrected case total here, **20,165**, sits
  inside it. ✔ Their implied death reporting rate (≈0.45, envelope ≈0.26–0.86) contains this run's
  0.643 but not the other way round — the known and stated disagreement. ✗/○

### 5b. Implied corrected totals — **context only, not the deliverable**

The deliverable is rates and factors. For interpretation only, at the anchor:

* **cases:** 8,978 / 0.4452 ≈ **20,200** true symptomatic cases (90% ≈ 15,100 – 27,100)
* **deaths:** 4,336 / 0.6434 ≈ **6,700** true deaths (90% ≈ 5,700 – 8,300)
* ratio of those medians = 6,739 / 20,165 = 0.334, consistent with the 0.348 implied true CFR (the
  small difference is the usual median-of-ratio vs ratio-of-median gap plus `pre_C/pre_D`).

### 5c. Sensitivity (deterministic medians, external likelihoods off)

| Scenario | ρ_C (factor) | ρ_D (factor) |
|---|---|---|
| **BASE** | 0.482 (×2.08) | 0.660 (×1.51) |
| `c_true` 0.192 (WHO 4 Oct health-worker crude, lag-confounded) | 0.253 (×3.95) | 0.660 (×1.51) |
| `c_true` 0.251 (EID 2007 post-intervention adjusted) | 0.331 (×3.02) | 0.660 (×1.51) |
| `c_true` 0.281 (health-worker crude at WHO's 13 Sep data) | 0.371 (×2.70) | 0.660 (×1.51) |
| `c_true` 0.328 (pooled BDBV meta-analysis) | 0.433 (×2.31) | 0.660 (×1.51) |
| `c_true` 0.460 (IDM preprint infection fatality ratio) | 0.607 (×1.65) | 0.660 (×1.51) |
| `c_true` 0.486 (epiforecasts structural infection CFR) | 0.641 (×1.56) | 0.660 (×1.51) |
| `CFR_adj` at 3 d delay / at 10 d delay | 0.489 / 0.463 | 0.660 (×1.51) |
| `f` 0.580 / 0.752 | 0.500 / 0.464 | 0.685 (×1.46) / 0.636 (×1.57) |
| `ρ_out` 0.450 (widened floor) | 0.401 (×2.49) | 0.550 (×1.82) |
| `ρ_out` 0.559 (Mongbwalu record review) | 0.449 (×2.23) | 0.615 (×1.63) |
| `ρ_out` 0.587 (NK swab per **expected** death, backlog counted as loss) | 0.461 (×2.17) | 0.632 (×1.58) |
| `ρ_out` 0.696 (measured Ituri swab/alert 4–10 Oct) | 0.508 (×1.97) | 0.697 (×1.44) |
| `ρ_out` 0.776 (two-province pooled swab/alert) | 0.543 (×1.84) | 0.744 (×1.34) |
| `ρ_out` 1.000 (North Kivu swab per new alert) | 0.640 (×1.56) | 0.878 (×1.14) |
| `resid` = 1 (no residual reporting loss) | 0.529 (×1.89) | 0.726 (×1.38) |
| `resid` = 0.825 (lower bound: epicentre non-reporting persists) | 0.437 (×2.29) | 0.599 (×1.67) |
| no pre-declaration block | 0.490 (×2.04) | 0.675 (×1.48) |
| both external likelihoods dropped (MC medians) | 0.475 (×2.10) | 0.658 (×1.52) |
| case likelihood only (death likelihood off) | 0.447 (×2.24) | 0.648 (×1.54) |

---

## 6. Why cases and deaths differ, and by how much

ρ_C = 0.445 against ρ_D = 0.643. In factor terms the case undercount is **1.44× the death
undercount** (2.25 vs 1.56); in rate terms **55.5% of true cases** are never confirmed against
**35.7% of true deaths**. This is not an assumption — it falls out of the coherence identity from
three measured facts.

1. **Severity enrichment of the confirmed case series.** The delay-adjusted CFR among ascertained
   cases (0.503) is 1.38× the best estimate of the true CFR among all symptomatic cases (0.365).
   Arithmetically, that gap *is* the extra case undercount: a confirmed case series with a CFR half
   again as high as the disease's true CFR is a series that has kept the severe cases and lost the
   mild ones.
2. **The two channels have different last-resort capture mechanisms.** A death generates a burial
   alert, a burial-team visit and a post-mortem swab attempt — measured this week at 0.70 (Ituri)
   to 1.00 (North Kivu, per new alert) and 0.776 pooled. A *survivor* with mild or moderate BDBV
   illness has no equivalent backstop: if they do not present, or present and are not swabbed,
   nothing else will ever find them — and only 42–53% of *validated* suspects were even referred to
   a treatment or transit centre on any day of this window. Bundibugyo presents more mildly than
   Zaire ebolavirus, which widens that asymmetry.
3. **The external statements are about cases.** WHO's "3 to 4 times larger", Africa CDC's "three
   times" and Yap Boum's "30–40% detected" all describe *cases*; WHO's own Emergency Committee
   assessment treats **deaths as the more reliable growth indicator "given higher relative
   ascertainment of fatal outcomes"** (`flexible_summary.json` idx 150), which is precisely the
   asymmetry asserted here.

**The one serious challenge to this asymmetry** remains the epiforecasts fit, which finds
essentially no severity enrichment (structural infection CFR 48.6% against a delay-corrected
confirmed CFR of 46.1%) and therefore near-equal case and death undercounts; the IDM preprint's
IFR of 0.46 points the same way but is anchored on it. It is given weight — it holds the `c_true`
upper bound at 0.500, shades the case likelihood and keeps the death lower tail open — but not
controlling weight, for the five reasons in §3f. If it is right, the honest reading is that the
**death** figure here is too optimistic, which is why the death 90% interval reaches down to
ρ_D = 0.524 (factor 1.91).

**Interval widths.** The 90% interval is wider for cases (factor 1.69–3.01, a 1.78-fold span) than
for deaths (1.32–1.91, a 1.45-fold span), which is right: the case estimate rests on `c_true`, a
quantity with no direct measurement in this outbreak and a benchmark range of 0.19–0.51, while the
death estimate rests on process indicators published daily. Both contain the main alternative
routes in §5c: dropping both external likelihoods (case factor 2.10), the widened `ρ_out` floor
(death factor 1.82), the Mongbwalu record-review value (1.63), the backlog-as-loss scenario (1.58)
and the `resid` lower bound (1.67). Three scenarios sit outside, deliberately, because they are
single-point substitutions rather than plausible national values: `c_true` at 0.192 or 0.251 (case
factors 3.95 and 3.02), `c_true` at the structural infection CFRs (1.65 and 1.56), and `ρ_out` at
North Kivu's own swab-per-new-alert of 1.000 (death factor 1.14), which would require every
province to perform like the best one and no death ever to go unalerted.

---

## 7. Comparison with the previous forecast (2026-10-06)

| | 2026-10-06 run | **this run** | change |
|---|---|---|---|
| anchor | 2026-10-02 — 8,442 / 4,080 | **2026-10-10 — 8,978 / 4,336** | +8 days, +536 cases, +256 deaths |
| cases ρ (factor) | 0.441 (2.27; 90% 1.69–3.05) | **0.445 (2.25; 90% 1.69–3.01)** | −0.02 on the factor |
| deaths ρ (factor) | 0.637 (1.57; 90% 1.34–1.92) | **0.643 (1.56; 90% 1.32–1.91)** | −0.01 on the factor |
| *structural only* (no external likelihood) | ρ_C 0.471 / ρ_D 0.651 | **ρ_C 0.475 / ρ_D 0.658** | **both improve** |
| crude confirmed CFR | 0.4833 | 0.4830 | −0.0003 |
| `CFR_adj` (central) | 0.5044 | **0.5029** | `u_T` 0.9582 → 0.9603 |
| incident community share of deaths | 70.4% (27 Sep–2 Oct) | **64.4% (4–10 Oct)** | **−6.0 pts — the jump reversed** |
| cumulative community share `g` | 0.6078 | 0.6099 | +0.0021 |
| two-province swab per death alert | 0.740 | **0.776** | Ituri 0.672 → 0.696; NK 0.972 → 1.000 |
| samples/day, positivity | 371, 17.0% | **403, 15.7%** | +8.7%, −1.3 pts |
| external evidence | epiforecasts 5 days stale | **13 days stale, not re-run** | no refresh |
| parameters changed | — | `f` 0.672→0.668; `ρ_etc` 0.957→0.955; `ρ_out` 0.630→0.635 with lo 0.455→0.450; `resid` 0.905→0.910; `c_true` lo 0.270→0.265; case likelihood 2.80 [1.70,4.70] → 2.70 [1.70,4.60] | `pre_D`, `pre_C`, death likelihood and temper unchanged |

**How the previous forecast compared with what has since been observed.** Ascertainment is not
directly observed, so there is no outturn to score the 2026-10-06 numbers against. What can be
checked is whether its *inputs* and its stated judgment calls held up over the following eight
days.

* It **held `f` well below the incident community share rather than chasing the jump to 70.4%**,
  on the grounds that one noisy week with no independent corroboration should not move a
  cumulative quantity far. The share then fell back to **64.4%**, and Africa CDC independently put
  the figure at "at least 60%". That decision was **right** and is repeated (and the offset is now
  trimmed, because the counter-mechanism grew).
* It **cut `resid` to 0.905** on INSP's reporting-quality failures (placeholder comparators,
  contradictory directions within a report, Haut-Uélé's all-zero alert table, unreconciled alert
  totals) and on Africa CDC's 1 October warning. **None of those specific failures recurred** in
  4–10 October, while alert volume, sample volume, investigation completeness and contact
  follow-up all improved. That cut was **slightly over-done**, and is partly reversed here
  (0.905 → 0.910) — but only partly, because a *new* and arguably worse failure appeared: the
  epicentre dropped out of the national alert and contact indicators altogether on two days.
* It **widened `ρ_out`'s lower bound to 0.455** to keep a large never-alerted loss live in the
  tail, although no indicator measured that stage. WHO SR 21 then produced one: **North Kivu
  notified only 201 of 750 expected community alerts (26.8%)**. That widening was **vindicated**
  and is widened a touch further.
* It **held `ρ_out`'s median nearly flat rather than raising it**, because the directly measured
  ratio had fallen in Ituri and risen in North Kivu. Both then rose, so the median is nudged up
  this week rather than last.
* It **assumed the epiforecasts nowcast would remain the freshest external anchor.** A fetch on
  2026-10-13 confirms it has **not been re-run** (still "Data as of: 27 September 2026"), and a web
  search found **no third IHR Emergency Committee meeting** and no newer official multiplier. The
  assumption held, but it means the external evidence aged eight days without refresh, which is why
  its weight is shaded rather than increased.
* Its **scaling check still holds**: the epiforecasts 30% CrI scaled to this anchor is
  18,028–21,756 implied true cases, and this run's implied corrected total of 20,165 sits inside
  it.

**What I changed as a result.**
(i) The anchor and every derived quantity move to **2026-10-10**, with the closure checks adapted
because the series has no row for 3, 7 and 8 October — those days are checked against the SitRep
narration instead, and 3 October's deaths are recovered by difference.
(ii) `f` is trimmed (0.672 → 0.668) because the incident share fell back **and** because the share
of North Kivu patients cared for outside standards-compliant structures rose to ~31–33%, which
inflates the observed community label without inflating the real loss.
(iii) `ρ_etc` is trimmed (0.957 → 0.955) on the two unresolved Pawa escapes and the admissions
refused at Mambasa for lack of places.
(iv) `ρ_out`'s median rises slightly (0.630 → 0.635) on the measured swab-per-alert improvement,
and its **lower bound is widened again** (0.455 → 0.450) on the collapse in North Kivu's expected
community alerts.
(v) `resid` is **partly reversed upward** (0.905 → 0.910) on the measured testing, alert and
follow-up improvements and the return of an independent WHO weekly — held to +0.005 because the
epicentre's two missing days, the fall in alert verification and the stuck referral cascade cut the
other way.
(vi) `c_true`'s **lower bound is widened** (0.270 → 0.265) because the health-care-worker crude CFR,
the best-ascertained internal anchor, fell from 28.1% to 18–19%; the median is left alone because
most of that fall is outcome-resolution lag.
(vii) The **case likelihood is shaded down again** (2.80 → 2.70, hi 4.70 → 4.60): a second
model-based estimate (IDM, 5 Oct) argues near ×2 while the three official statements have all aged
past five weeks and none was refreshed.
(viii) `pre_D`, `pre_C`, the death likelihood and the temper are **unchanged**, each for a stated
reason (§3e, §3f).
(ix) The output shape is unchanged and matches the contract: the full 19-quantile grid
`lo90…hi90`, DRC only, 6 rows, no `horizon` column.

---

## 8. Main uncertainties

1. **`c_true` is still the single biggest lever on the case estimate**, and its plausible range
   *widened downwards* this week. Moving it across its benchmark range moves the case factor from
   ×1.56 (at 0.486, the epiforecasts structural CFR) to ×3.95 (at 0.192, the current health-worker
   crude) — far wider than the whole 90% interval. There is no serosurvey, no onset-dated line list
   and no ascertainment-adjusted CFR for *this* outbreak, and the new Guinea serosurvey shows that
   even a serosurvey here would face ~4% background BDBV-reactive seropositivity.
2. **The two best available estimates of the death channel still disagree by a factor of ~1.4**
   (0.643 here against ≈0.45 from epiforecasts), and the disagreement is structural, not
   statistical: it is entirely about whether the unascertained cases are as fatal as the ascertained
   ones. Nothing in the permitted evidence resolves it. The death interval is widened downward
   rather than the median moved, and that choice is the main place a reader should push back.
3. **The external evidence base is ageing and nothing refreshed it.** The freshest ascertainment
   estimate for this outbreak is 13 days stale and has not been re-run; the official multipliers are
   38–59 days old. If the surveillance improvements measured in this window are real, every one of
   those statements is now too pessimistic; if they are an artefact of which provinces reported,
   they are not.
4. **The never-alerted stage of the death pipeline is still not directly measured, and the one
   proxy for it deteriorated badly.** Every published swab ratio has *death alerts* in the
   denominator. North Kivu's 26.8% of expected community alerts is a community-based-surveillance
   participation indicator, not a death-alert generation rate, so it is used directionally only.
   `ρ_out` between 0.450 and 1.000 moves the death factor from ×1.82 to ×1.14.
5. **The `resid` move is the most contestable judgment of this round.** The improvements it rests
   on are real but modest (+8.7% samples, −1.3 pts positivity, +12% validated suspects) and partly
   confounded by which provinces reported on which day, while the deterioration it ignores — the
   epicentre's absence from two days of national indicators — could in principle be larger than all
   of them. Re-running the full posterior with `resid` held at last week's 0.905 [0.820, 0.975]
   gives ρ_C 0.4436 (**×2.25**) and ρ_D 0.6404 (**×1.56**) — identical to the published factors at
   two decimal places, so this contestable judgment does not drive the answer; what drives it are
   `c_true`, `ρ_out` and the case likelihood.
6. **The community-death share is oscillating, not trending.** 76.0 → 68.3 → 61.7 → 62.9 → 70.4 →
   64.4%. `f` is deliberately smoothed across that, and if the next window returns to 70%+ the
   death factor here is too small.
7. **North Kivu's burial backlog is treated as delay, not as loss.** If the 37–51 alerts carried
   over each day were permanently unresolved rather than cleared the next day, `ρ_out` would be
   0.587 rather than 0.635 and the death factor 1.58 rather than 1.51 deterministically.
8. **Timing-basis mismatch.** The estimand is defined by symptom onset (cases) and date of death
   (deaths); the series is dated by confirmation/report. The Nishiura correction handles the
   report→death lag but cannot convert a confirmation-dated case curve into an onset-dated one.
9. **Infections vs symptomatic cases.** Both model-based external anchors target *infections*; this
   estimand targets *symptomatic cases*. Without a serosurvey the conversion is unknown, so that
   evidence is used to shade and widen rather than to set a level.
10. **The security and acceptance environment did not improve.** Teams attacked in North Kivu, a
    surveillance focal point wounded by machete in Tshopo, bodies seized from a treatment centre in
    Bunia, two points of control closed by insecurity in Ituri, one closed since a provider's
    killing in North Kivu. If that continues, both `ρ_out` and `resid` are more likely to fall than
    to rise.

---

## 9. Self-check (executed — `STEP 5` of the model script and the standalone
`reasoning/code/2026-10-13_underreporting-full_selfcheck.py`)

All checks **PASS**, 0 failures in both scripts:

* `reporting_rate` ∈ (0,1] on every row; `underreporting_rate` ∈ [0,1) on every row;
  `underreporting_factor` ≥ 1 on every row.
* Per metric the three quantities are the **same distribution** under the transforms, for the
  median **and every bound**: `underreporting_rate[loX] = 1 − reporting_rate[hiX]` and
  `underreporting_factor[loX] = 1 / reporting_rate[hiX]`, medians map to medians (tolerance 5e-4 on
  the rates, 5e-3 on the factor — i.e. within the stated rounding).
* Ordering `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90` holds on all six rows.
* Exactly **6 rows**; header matches the required contract **exactly**; no `horizon` or
  `days_from_anchor` column; `country` = `DRC` on every row; `forecast_date` = 2026-10-13 and
  `anchor_date` = 2026-10-10 on every row; rates to 3 dp, factor to 2 dp.
* `anchor_date` re-derived independently from the series inside both checks = **2026-10-10**
  (cases 8,978, deaths 4,336). ✔
* Case/death difference justified from the evidence (§6) and checked numerically
  (ρ_C 0.445 < ρ_D 0.643).
* Every current-outbreak figure traces to an in-repo file (§1, §3, §4); every web input is cited
  with a URL and a date (§2, §3f, §4c).
* The model script is deterministic at seed 20261013: re-running it reproduces the CSV byte for
  byte.
