# Underreporting (ascertainment) nowcast — 2026 Bundibugyo virus disease outbreak, **DR Congo**

**forecast_date:** 2026-10-20 (pipeline runtime contract)
**Information cutoff (issue time):** 2026-10-20T00:00:00Z — nothing published after this is used
**Country:** DRC only (other countries enter only through the spillover forecast)
**anchor_date:** **2026-10-18**
**Output CSV:** `forecasts/underreporting/2026-10-20_full.csv` — **6 rows** = 2 metrics × 3 quantities

**Code (produces every CSV value):**

| File | Role |
|---|---|
| `reasoning/code/2026-10-20_underreporting-full_model.py` | anchor derivation + closure checks + CFR deconvolution + priors + Monte Carlo + CSV emission + embedded self-check (**this is the script that ran**) |
| `reasoning/code/2026-10-20_underreporting-full_selfcheck.py` | the same contract checks, standalone, re-deriving the anchor independently from the series |
| `reasoning/code/2026-10-20_underreporting-full_sensitivity.py` | sensitivity to the two external likelihoods, to the temper and to five alternative case likelihoods |
| `reasoning/code/2026-10-20_underreporting-full_cfr.json` | deconvolution intermediates |
| `reasoning/code/2026-10-20_underreporting-full_diagnostics.json` | every prior, every posterior quantile, every window indicator, the implied totals |

Run with `/usr/bin/python3 -I`. The model script is deterministic at seed 20261020 and
reproduces the CSV byte for byte.

**Previous round consulted as a prior, not copied:** `reasoning/2026-10-13_underreporting-full.md`
and `forecasts/underreporting/2026-10-13_full.csv`. Changes are flagged **[CHANGE vs 10-13]**.
No `prior_forecasts/` directory is mounted for this run, so the comparison uses the in-repo
files (§7). The repository was re-synced before this round, so the series, all four
`data/*-summaries/` files and all six `data/web_research/` files were re-read from scratch;
entry indices below are those of the **re-synced** files and do not match last round's.

---

## 0. Headline

| Metric | `reporting_rate` median | 50% | 90% | `underreporting_factor` median (90%) |
|---|---|---|---|---|
| **cases** | **0.452** | 0.401 – 0.509 | 0.334 – 0.606 | **2.21** (1.65 – 2.99) |
| **deaths** | **0.650** | 0.600 – 0.698 | 0.527 – 0.762 | **1.54** (1.31 – 1.90) |

Movement against 2026-10-13: cases **2.25 → 2.21**, deaths **1.56 → 1.54**. Both improve
slightly, and the structural (mechanism-only, external likelihoods off) estimate improves too —
the unweighted Monte Carlo medians rise from ρ_C 0.475 → **0.480** and ρ_D 0.658 → **0.663**.
Three measured things did it: the epicentre reported on **all eight** days of the window
(it had dropped out of the national alert and contact tables on two of the previous seven), the
directly measured swab-per-death-alert ratio rose again across the two main provinces
(0.776 → **0.815**), and North Kivu's community-alert *generation* — the indicator that
collapsed to 26.8% last round — recovered to a 62.3% average. Against that, contact follow-up
fell nationally and **collapsed in Bunia to about one quarter**, investigation of validated
suspects stopped being complete in Ituri on six of eight days, INSP's internal
inconsistencies returned in force, and a governance shock landed mid-window (72 of 97
implementing structures barred from the field; more than US$700 million unaccounted for).
The external evidence base did **not** refresh: a fetch of the epiforecasts page on 2026-10-20
shows it unchanged since 1 October (data to 27 September — now **21 days stale**), there is
still no WHO weekly after SR 21, and a web search found no third IHR Emergency Committee
meeting and no newer WHO or Africa CDC multiplier.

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

Only population-level surveillance and epidemiological material was used. Where in-repo
summaries or web sources mix safe public-health context with laboratory, diagnostic,
clinical-management or other protocol-like detail, only the high-level epidemiological finding
was taken; the operational portions were not read into this analysis, not summarised and not
used. Sample counts, test positivity and swab-per-alert ratios are used only as aggregate
surveillance-coverage indicators.

---

## 1. Anchor, and the counts it rests on (all in-repo)

`anchor_date` = the latest date on or before the cutoff on which the DRC series reports either
cumulative confirmed cases or cumulative confirmed deaths. Derived inside the script from the
file, not asserted; re-derived independently in the standalone self-check.

| Item | Value | Source |
|---|---|---|
| `anchor_date` | **2026-10-18** | last row of `data/processed/DRC_numerical_data_daily.csv` (150 data rows, of which **148** carry both cumulative columns; only the 2026-10-07 and 2026-10-08 rows carry neither, holding recoveries and isolation alone) |
| Confirmed cases `C_T` | **9,552** | same row |
| Confirmed deaths `D_T` | **4,602** | same row |
| Recovered | **2,550** at 2026-10-18 | same row |
| Suspected cases in isolation | 937 | same row |
| Provenance of the anchor row | INSP SitRep **N°157**, reporting day 18 Oct 2026 | `data/processed/DRC_numerical_data_daily_metadata.json`, `insp_fallback`: date 2026-10-18, cases 9552, deaths 4602, recovered 2550, isolation 937, `report_number` 157, `post_url` <https://insp.cd/sitrep-n157-mve-bdbv-18-10-2026/> |
| Narrative source | SitReps N°150–N°157 (11–18 Oct) | `data/spread-summaries/spread_summary.json` row 0, `last_confirmed_case_date` 2026-10-18 |

`[CHANGE vs 10-13]` the anchor moves **2026-10-10 → 2026-10-18** (SitRep N°149 → N°157), eight
calendar days, **+574 confirmed cases** and **+266 confirmed deaths**. Unlike the previous two
rounds the series carries a row for **every** day of the window, so nothing is imputed and the
closure checks run on all eight transitions.

Derived at the anchor (printed by the script):

* crude confirmed CFR = 4,602 / 9,552 = **0.4818** (0.4830 at the previous anchor)
* resolved-case CFR = 4,602 / (4,602 + 2,550) = 4,602 / 7,152 = **0.6435**
* share of confirmed cases with a known outcome = 7,152 / 9,552 = **0.7487** — 2,400 cases
  (25.1%) still have no recorded outcome. Used only as an upper sanity bound on `CFR_adj`,
  never as an input.

### 1a. Data-quality checks actually run (all pass)

* The script asserts monotonicity of both cumulative curves and `deaths ≤ cases` on every usable
  row; **all pass**, in both the model script and the standalone check.
* **Eight independent arithmetic closures on the death split.** INSP narrates, for each
  reporting day, the community deaths confirmed by post-mortem swab and the deaths in treatment
  centres. Every transition of the anchor window closes exactly against both the narrated
  cumulative and the series row (the script prints `OK` eight times):

| Day | SitRep | community + intra-ETC | day's deaths | cumulative | series row |
|---|---|---|---|---|---|
| 11 Oct | N°150 | 37 + 8 | 45 | 4,336 + 45 = **4,381** ✔ | 4,381 ✔ |
| 12 Oct | N°151 | 18 + 11 | 29 | **4,410** ✔ | 4,410 ✔ |
| 13 Oct | N°152 | 20 + 11 | 31 | **4,441** ✔ | 4,441 ✔ |
| 14 Oct | N°153 | 22 + 15 | 37 | **4,478** ✔ | 4,478 ✔ |
| 15 Oct | N°154 | 18 + 14 | 32 | **4,510** ✔ | 4,510 ✔ |
| 16 Oct | N°155 | 18 + 8 | 26 | **4,536** ✔ | 4,536 ✔ |
| 17 Oct | N°156 | 9 + 16 | 25 | **4,561** ✔ | 4,561 ✔ |
| 18 Oct | N°157 | 30 + 11 | 41 | **4,602** ✔ | 4,602 ✔ |

* **The case curve closes on the same days to within one unit in total.** Narrated new
  confirmations 88, 79, 68, 65, 71, 67, 40, 97 run 8,978 → 9,066 → 9,144 → 9,212 → 9,277 →
  9,348 → 9,415 → 9,455 → **9,552**. The single unit is a *documented* internal discrepancy in
  SitRep N°150, whose narrative gives 9,065 cumulative confirmed cases where its own
  health-zone table gives 9,066; the series takes 9,066, so the next day's "+79" runs off
  9,065. The script asserts that this is the only departure and that the total gap is ≤ 1.
* The anchor sits **88 days** clear of the 22 July harmonisation batch (2,536 → 2,905 cases and
  1,033 → 1,269 deaths in one day) and no comparable batch has appeared since
  (`context_summary.json`, `surveillance_data_quality`).

### 1b. Reconciliation with other sources, and the disagreements

* **No new WHO weekly.** WHO AFRO external situation report **21** (data as of 4 October,
  8,603 confirmed cases and 4,148 deaths, exactly matching the series at 2026-10-04; 487
  confirmed cases and 224 confirmed deaths in the week ending 4 October) is still the latest in
  the repo. There is no SR 22, so the weekly alert-cascade, contact-tracing and **national
  safe-burial coverage** indicators did not refresh; SR 19's national coverage of 86.5%
  (14–20 Sep) is now **28 days old**. **The in-repo series governs; 9,552 / 4,602 at 2026-10-18
  is what this nowcast uses.**
* **WHO's 15 October web update**, relayed by Radio Okapi on 16 October
  (`effectiveness_summary.json` idx 96), lists **delayed case detection, difficulty tracing
  contacts and obstacles to accessing care** among the response challenges and says the
  national picture shows no durable fall in transmission. It publishes no counts and no
  multiplier, so it enters as qualitative direction only.
* **Community-death share.** No external restatement arrived this week; the most recent remain
  Africa CDC Director-General Jean Kaseya, 6 Oct 2026, "at least 60 percent of deaths" outside
  treatment centres (`effectiveness_summary.json`), and WHO AFRO regional director
  **Mohamed Yakub Janabi**, AP copy of 18 Oct 2026, repeating that "some deaths occur in
  communities rather than health centres" (`acceptance_summary.json` idx 128). Both are
  consistent with the cumulative `g` = 0.612 computed here.
* **Contact-tracing figures continue to disagree between sources and to measure different
  things.** The two denominators — share of *expected* contacts ever identified (Africa CDC:
  23%) versus share of *listed* contacts followed (INSP: 77–82%) — are still unreconciled by any
  outlet (`other_findings_summary.json` idx 0, `effectiveness_summary.json` idx 0). Only the
  second is measured daily, and it is the one used below.
* **Which provinces reported moved again.** South Kivu transmitted nothing on 13, 14, 15 and
  16 October; Sud-Ubangi's indicators were carried as "not available" on 16, 17 and 18 October;
  community-engagement reporting covered only ten of Ituri's 28 health zones (36%) throughout
  (`context_summary.json` idx 194). **But Ituri itself — about 73% of cumulative confirmed
  cases — appears on every day of this window**, which is the single largest reporting
  improvement of the round.
* **Mobility data reviewed, not used as an ascertainment input.**
  `data/processed/README_bdbv2026_mobility_data.md` and `data/raw/bdbv2026_mobility_data/` were
  re-read: `manifest.checked_at` is still **2026-07-27T00:18:32Z**, the snapshot hash
  (`62c0511…`), file count (68) and total size are unchanged, and the matrices are static or
  end in 2025/early 2026. Nothing in them is measured at the anchor; they bear on spread and
  spillover, not on ascertainment completeness.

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

`u_T < 1` strips out of the denominator the deaths among *recently reported* cases that **have
not yet occurred or not yet been reported**, so that **delay is not read as underreporting** —
the mechanism the task asks for.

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
**confirmation/report**, not by symptom onset, so confirmation→death is shorter than
onset→death. In-repo anchor: WHO reports a **median eight days from symptom onset to death,
with almost half of deaths within the first week of illness** (`context_summary.json`). A 5-day
central confirmation→death mean is the median; the 3 d and 10 d values become the 90% bounds of
the `CFR_adj` prior, so the delay assumption is *propagated*, not fixed.

**(d) External benchmarks and priors on mechanism** (cited, never inputs for current-outbreak
counts):

* **Dalziel BD, Lau MSY, Tiffany A, McClelland A, Zelner J, Bliss JR, Grenfell BT, "Unreported
  cases in the 2014-2016 Ebola epidemic", PLoS Negl Trop Dis 2018;12(1):e0006161**
  (<https://journals.plos.org/plosntds/article?id=10.1371/journal.pntd.0006161>) — 6,491 safe
  and dignified burial records, Sierra Leone; reporting rates 0.27–0.68 early, ≥0.83 in every
  district by ~6 months. The closest published analogue to the DRC **death** channel because it
  uses the same measurement (burial-swab).
* **Gignoux E, et al., "Use of capture–recapture to estimate underreporting of Ebola virus
  disease", Emerg Infect Dis 2015;21(12):2265–7**, doi:10.3201/eid2112.150756 — two-source
  Chapman capture–recapture, Montserrado County, Liberia: 227 + 99 records with 25 in both → 876
  (95% CI 608–1,143), a ~2.9× undercount on the merged lists.
* **Rothstein JD, et al., Emerg Infect Dis 2021;27(12)** (unilist capture–recapture, Beni Health
  Zone, DRC): contact-tracing sensitivity 99% for case-patients with *any* contacts but **49%
  (43–55%)** for case-patients with *infected* contacts — the investigation phase works, the
  follow-up phase loses cases.
* **de Padua B, Akhmetzhanov AR, "Estimated transmissibility and case fatality rate of
  Bundibugyo virus, Uganda, 2007", Emerg Infect Dis 2026;32(10)** (early release 16 Sep 2026),
  doi:10.3201/eid3210.261175, <https://wwwnc.cdc.gov/eid/article/32/10/26-1175_article> — the
  only BDBV CFR benchmark that is itself **under-ascertainment-adjusted**, which is exactly
  `c_true`: **31.4% (95% CrI 21.8–42.8)** pre-intervention and **25.1% (16.3–34.6)**
  post-intervention; case under-ascertainment ≈15% (2.7–31.7%). In repo at
  `flexible_summary.json`.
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
  **59% of confirmed deaths outside treatment units** against a target of 0%; **laboratory
  testing completed for 72% of validated alerts** against a target of >90%; test positivity 24%
  against a target of 0%; only **49% of affected health zones** had at least one safe-burial
  team.
* **Institute for Disease Modeling / Gates Foundation preprint**, "Model-guided placement of
  decentralized diagnostics for spatial control of the 2026 Bundibugyo Ebola epidemic", medRxiv,
  posted **5 Oct 2026**, doi 10.64898/2026.09.29.26364338
  (<https://www.medrxiv.org/content/10.64898/2026.09.29.26364338v1.full>; in repo at
  `flexible_summary.json` idx 253): **PCR access probability 0.60 in laboratory-served zones
  against 0.29 in unserved zones**, an **infection fatality ratio of 0.46**, contact tracing
  intercepting about 69% of offspring of PCR-confirmed index cases. It explicitly uses the
  epiforecasts latent-burden anchor, so it is **not independent** of §4c(d).
* **Peer-reviewed detection-delay backcast.** Verheyden & Mudogo, *Int J Infect Dis*,
  e-published 8 Oct 2026, doi 10.1016/j.ijid.2026.109170 (`flexible_summary.json` idx 87):
  transmission onset back-calculated to 19 April 2026, **~20–38 circulating cases at the 15 May
  declaration**, and the confirmed CFR rising from 12.1% to 44.3% over the series read as
  progressive reclassification rather than rising virulence.
* **Phylodynamics.** Virological.org post of **8 Oct 2026** (replies to 13 Oct; 680 genomes,
  INRB Kinshasa and partners; `flexible_summary.json` idx 267): pre-declaration (1 Mar – 15 May)
  effective population size doubling every **14 days** with **R = 1.95 (95% HPD 1.59–2.32)**,
  then R = 1.17 (15 May – 15 Jun) and R = 0.72 (15 Jun – 29 Aug). Consistent with the
  pre-declaration block already assumed, so it does not enlarge it. The companion 12 Oct report
  finds **778 genomes ≈ 12% of confirmed cases**, with 30 of 55 case-reporting health zones
  unsequenced, so sequencing coverage measures laboratory throughput, not case capture.
* **NEW this round — serosurvey interpretability.** medRxiv preprint posted **19 Oct 2026**
  (Wallace, Halbrook, Kompany, Hoff, Merritt *et al.*, INRB/UCLA-linked;
  `flexible_summary.json` idx 274): in Mbandaka, Équateur — a DRC province with **no documented
  BDBV outbreak** — baseline seroreactivity to BDBV GP was the **highest single-antigen value at
  31.1% (217/698)**, above EBOV GP at 15.5%. Together with the Guinea study of 8 Oct
  (4.2% BDBV-reactive IgG in hunting communities, Nature Communications,
  doi 10.1038/s41467-026-77653-3), this means a serosurvey in the affected provinces would face
  a large and unquantified background. It does not move any number here; it **widens** the
  stated uncertainty on the infections-vs-symptomatic-cases conversion (§4e, §8.9).
* **Confirmed-vs-total scale, context only:** ECDC CDTR week 33 (14 Aug 2026) records the
  2018–2020 North Kivu/Ituri outbreak as 3,470 cases = 3,317 confirmed + 153 probable, i.e.
  confirmed/total = **0.956** in a far better-ascertained Ebola response.

**(e) Prior elicitation.** Every judgment call is a named parameter in the script, elicited as
(median, 5th, 95th) with **asymmetric** intervals and sampled as a **two-piece ("split") normal**
on the logit scale (bounded quantities) or log scale (positive quantities), so the median and
*both* stated bounds are reproduced exactly.

**(f) Monte Carlo.** 300,000 joint draws over all inputs, pure standard library, seed 20261020.
Two external likelihoods enter as **importance weights** (§3f, §4c). Because ρ_C and ρ_D are
tied by the coherence identity, **the same weights are applied when marginalising both metrics**
— applying a case statement to ρ_C alone would silently assume `c_true` and `CFR_adj` absorb the
entire update and would leave the pair incoherent. Effective sample size **263,379 of 300,000**.

---

## 3. Signal by signal — DEATHS (ρ_D)

`ρ_D = [(1 − f)·ρ_etc + f·ρ_out] · resid · pre_D`

### 3a. `f` — true share of deaths occurring **outside** the designated ETC/transit network

**Prior: median 0.662, 90% [0.575, 0.748]** **[CHANGE vs 10-13: 0.668 → 0.662]**.

| Evidence at the anchor | Value | Source |
|---|---|---|
| INSP daily community/intra-ETC split, 11–18 Oct | 37/45, 18/29, 20/31, 22/37, 18/32, 18/26, 9/25, 30/41 → **172/266 = 64.66%** | `spread_summary.json` row 0, SitRep N°150–157 |
| Previous windows | 4–10 Oct **64.41%**; 27 Sep–2 Oct 70.39%; 20–26 Sep 62.87%; 13–18 Sep 61.7%; 7–12 Sep 68.3%; 31 Aug–5 Sep 76.0% | this file + prior runs |
| Africa CDC DG Jean Kaseya, 6 Oct 2026 | "at least **60 percent** of deaths occur outside treatment centres" | AP via NY1, 7 Oct 2026 — `effectiveness_summary.json` |
| WHO AFRO RD M. Y. Janabi, 18 Oct 2026 | "some deaths occur in communities rather than health centres" (qualitative) | AP via NBC News 18 Oct / Manila Times 19 Oct — `acceptance_summary.json` idx 128 |
| US CDC MMWR, data to 21 Aug | 59% of confirmed deaths outside treatment units (target 0%) | mm7535e1 |

**The incident share is now flat, not oscillating down**: 76.0 → 68.3 → 61.7 → 62.9 → 70.4 →
64.4 → **64.7%**. Seven windows around the middle 60s with no trend, exactly the behaviour the
last three runs assumed when refusing to chase the weekly number.

**Cumulative community-equivalent share `g`** (the quantity the model needs): carry the 10-13
run's g = 0.60995 at 4,336 deaths forward through the 172 community deaths of the window —
no imputation is needed this round because every day is narrated:

```
g = (0.60995 × 4,336 + 172) / 4,602 = (2,644.7 + 172) / 4,602 = 2,816.7 / 4,602 = 0.6121
```

(0.6099 last week.)

**Why the median sits above `g`, and why the offset is cut again (+0.058 → +0.050).** `g` is
what is *observed among confirmed deaths*. Because ρ_out < ρ_etc, the deaths that are missed are
disproportionately the outside ones, so the observed share is a **lower bound** on the true
share `f`. That argues a positive offset. The **counter-mechanism was measured directly for the
first time this window**, which is why the offset falls further: a death of a *known* patient
cared for outside a standards-compliant structure is labelled a community death but is
**counted, not missed**, and INSP now publishes how large that subset is —

* **27 of North Kivu's 49 recorded deaths (55.1%) on 14 Oct** and **36 of its 57 alerted deaths
  (63.2%) on 15 Oct occurred in non-dedicated health establishments**, i.e. a *majority* of the
  province's "community" deaths happened inside a facility, where an alert and a swab are far
  more likely than at a home or village death (`context_summary.json` idx 157, `npi_summary.json`
  idx 70).

Pulling the other way, the share of North Kivu patients *hospitalised* outside
standards-compliant structures **fell back** to 22.7% (107/471) on 11 Oct, 25.2% (112/445) on
12 Oct, 29.9% on 13 and 14 Oct, 28.2% on 15 Oct, 26.0% on 17 Oct and 20.2% (91/450) on 18 Oct,
from 31–33% over 7–10 Oct — which *weakens* the counter-mechanism. Netting the new direct
measurement against the falling hospitalised-outside share, the offset goes to **+0.050**, so
f = 0.6121 + 0.050 = **0.662**.

**Pushing `f` up:** Bas-Uélé still holds all isolated patients in non-standard transit and
isolation sites and left **33 verified suspects in the community on 14 Oct** (18 on 13 Oct) for
want of adequate isolation conditions; Tshopo carried **seven confirmed cases "lost to view" by
18 Oct**; only **33.6–62.6%** of investigated validated suspects were referred to a transit or
treatment centre on any day of the window (§3d).

### 3b. `ρ_etc` — capture of deaths **inside** the treatment/transit network

**Prior: median 0.953, 90% [0.895, 0.989]** **[CHANGE vs 10-13: 0.955 → 0.953, bounds 0.898 →
0.895 and 0.990 → 0.989]**.

Deaths inside the network are counted patient by patient and reconciled daily, and the daily
split closes exactly on **all eight** anchor-window transitions *and* against the series row on
every one of the eight days (§1a) — the cleanest closure of any round so far, with no imputed
day.

Residual loss keeping the median below 1, and marginally larger than last week:

* **Tshopo's confirmed cases "lost to view" rose from three (14–15 Oct) to seven (16 Oct), six
  (17 Oct) and seven (18 Oct)**, INSP listing the high number among the province's
  case-management challenges; one patient left the Meteo treatment centre *by escaping* on
  17 Oct and a suspected case escaped from it on 14 Oct (`context_summary.json` idx 177);
* **five refusals of transfer to the Butembo treatment centre were unresolved on 18 Oct**
  (`npi_summary.json` idx 74);
* Bas-Uélé's patients are all held in non-standard transit and isolation sites.

Improving: the **Musienene treatment centre began receiving patients on 16 Oct**
(`npi_summary.json` idx 74) and Ituri's bed occupancy stayed at 33–41% all week, so no admission
was refused for lack of places this window — the Mambasa refusals of 9–10 Oct did not recur.

Independent corroboration of the small size of this loss: the epiforecasts joint fit estimates
an **abscond fraction of about 0.010 (90% CrI 0.009–0.012)**.

Note the mechanism: **over-saturation and non-compliant care raise `f`; they do not lower
`ρ_etc`** — a death of a known, admitted patient is still counted.

### 3c. `ρ_out` — capture of deaths **outside** the network (death alert → post-mortem swab → confirmation)

**Prior: median 0.645, 90% [0.455, 0.795]** **[CHANGE vs 10-13: median 0.635 → 0.645; lower
bound 0.450 → 0.455; upper 0.790 → 0.795]**.

| Route | Arithmetic | Value |
|---|---|---|
| (a) Ituri swabs per safe-burial death alert, 11–18 Oct | 56/68, 76/113, 88/113, 64/94, 69/102, 75/99, 65/89, 51/76 → 544/754 | **0.7215** (0.6960 last week) |
| (a′) **NEW** Ituri swabs per **body reached**, 12–18 Oct | 488/607 | **0.8040** |
| (a″) North Kivu swabs per **new** alert, 11, 12, 13, 15, 16, 17, 18 Oct | 54/54, 59/59, 39/39, 57/57, 59/59, 58/58, 55/55 → 381/381 | **1.0000** (1.0000 last week) |
| (a‴) two-province pooled, same convention as every previous round | 925/1135 | **0.8150** (0.7758) |
| (a⁗) North Kivu swabs per **expected death** (new + carried-over backlog) | 381/660 | **0.5773** (0.5867) |
| (b) WHO SR 19 national safe-burial coverage, 14–20 Sep (**still not refreshed, 28 d old**) | 1,176 safe and dignified burials after 1,359 death alerts | **0.865** |
| (c) cumulative internal-consistency inversion | ρ_out/ρ_etc = [g/(1−g)]·[(1−f)/f] = (0.6121/0.3879)×(0.338/0.662) = 1.5780 × 0.5106 = 0.8057 → ρ_out = 0.8057 × 0.953 | **0.768** |
| (d) floor — the outbreak's own retrospective record review (Mongbwalu) | 57 notified of 102 true deaths | **0.559** |

Source: `npi_summary.json` Ituri row idx 4 and North Kivu/South Kivu row idx 70.

**The new (a′) denominator matters.** From 12 October INSP publishes the number of bodies
actually *reached* alongside the alert count ("76 of 102 bodies were swabbed"). Capture **given
the body is reached** is about four in five (0.804); capture **given an alert** is about seven
in ten (0.722). The difference locates the loss: most of what is lost after an alert is lost
before the team reaches the body, not at the swab itself. The never-alerted stage sits outside
both denominators and remains the larger, unmeasured loss.

Ituri's **safe-burial coverage** slipped slightly to 516/754 = **68.4%** of alerts (69.5% last
week), with burials failing on resistance at Bambu, Nia-Nia, Tchomia, Mangala and Mandima
(`npi_summary.json` idx 4). North Kivu swabbed "without failure" on every narrated day except
12 October (four body-bag refusals at Kyondo and Mutwanga) but carries a persistent **backlog of
unresolved burial alerts** — 48 carried into 11 Oct, 45, 41, 50, 45, 44, 47 and 40 out of 18 Oct
— roughly steady, so in *flow* terms swabs match new alerts; the 0.577 figure is what that
backlog looks like if it is counted as loss rather than as delay, and it is carried as a
sensitivity scenario (death factor ×1.59) rather than as the central value because the backlog
clears.

**The never-alerted stage is still only indirectly measured — but the one indicator that speaks
to it RECOVERED sharply.** North Kivu notified **2,024 of the 3,250 community alerts expected of
it over 14–18 Oct (62.3%)**, against WHO SR 21's 201 of 750 (26.8%) on 4 Oct and INSP's 269 of
650 (41.4%) on 7 Oct (`npi_summary.json` idx 74). The daily series is violent — 86.3% (14 Oct),
40.5% (15 Oct), 40.9% (16 Oct), 57.2% (17 Oct), 86.5% (18 Oct) — a 46-point swing inside four
days, so it is read **directionally only**.

Pulling down:

* **Bas-Uélé's weak and late upward reporting of community-death alerts was listed on every
  single day of the window**, the province carrying out **no safe burial at all on 12, 13 and
  16 October** and notifying **no safe-burial alert at all on 17 October**
  (`context_summary.json` idx 186, 195; `npi_summary.json` idx 143).
* **Community tensions and a refusal of swabbing at Bafwasende (Tshopo) on 16 October**, with
  assaults and threats against the rapid intervention teams preventing the investigations around
  confirmed cases 65–70 (`npi_summary.json` idx 112).
* North Kivu's burial and infection-prevention teams again worked **under security cover**
  (14 Oct, Beni), and the road to the Bundji cemetery was impassable on 16 October
  (`context_summary.json` idx 198; `npi_summary.json` idx 70).
* Persisting denial of the outbreak in Lubero (North Kivu) and Panduru chiefdom (Mahagi, Ituri)
  reported 15–19 October (`acceptance_summary.json` idx 125).

External benchmark on the same measurement (Dalziel et al. 2018): 0.27–0.68 early, ≥0.83 by
~6 months. At five months this outbreak sits between those regimes.

**Why the median rises 0.635 → 0.645.** For the first time both halves of the outside channel
moved the same way: the *directly measured* capture-given-alert improved for a second week
(pooled 0.776 → 0.815) **and** the alert-*generation* proxy recovered (26.8–41.4% → 62.3%). The
lower bound is kept near last week's widened floor (0.450 → **0.455**) rather than pulled in,
because that generation indicator swung 46 points in four days and Bas-Uélé's channel is failing
outright; the upper bound rises 0.790 → 0.795 on the new body-reached measurement.

### 3d. `resid` — residual national reporting loss

**Prior: median 0.910, 90% [0.815, 0.977]** **[CHANGE vs 10-13: median HELD at 0.910; lower
bound widened 0.825 → 0.815]**.

*Improving, and measurably:*

* **The epicentre reported on all eight days.** Ituri, which transmitted no alert data for
  8 October and neither alert nor contact data for 10 October, appears on every day of this
  window. That was the single worst defect of the previous round and it is fixed.
* **Testing coverage up again.** Samples analysed per day: 423, 419, 394, 506, 462, 455, 411,
  500 over 11–18 Oct (mean **446.3**, 3,570 in total) against a mean of 403.4 over 4–10 Oct,
  i.e. **+10.6%**; the laboratory network stayed at 26 active laboratories
  (`context_summary.json` idx 265).
* **Alert volume up.** 2,503, 3,098, 3,140, 4,048, 3,779, 3,320, 2,659, 3,244 → mean
  **3,224/day**, against 2,893/day on the comparable (epicentre-reporting) days of 4–10 Oct,
  **+11%**; validated suspects **499/day** against 445, **+12%** (`context_summary.json` idx 209).
* **Alert verification high**: 100, 98.3, 98.1, 98.5, 90.5, 99.1, 99.7 and 99.9% across the
  eight days, against WHO SR 21's 92.5% for the week to 4 October.

*Deteriorating, and the reason this is a hold rather than a further rise:*

* **Contact follow-up fell, and collapsed in the epicentre.** National rate 77.6, 81.8, 78.0,
  79.2, 79.1, 80.0 and 76.9% over 12–18 Oct (mean **78.9%**) against **81.9%** over 6–10 Oct,
  still far below the 95% threshold. Within it: **Bunia 24.9% (906/3,635) on 16 Oct, 27.7%
  (1,004/3,620) on 17 Oct and 26.0% (936/3,599) on 18 Oct**; Manguredjipa **0.0% (0/215)**;
  Kyondo 53.0%; Mabalako 58.5%; Ituri 69.9–76.3% throughout; **1,727 North Kivu contacts never
  seen at all, 1,495 of them at Beni** (`context_summary.json` idx 18).
* **Investigation of validated suspects stopped being complete.** Ituri left 26 suspects
  uninvestigated on 12 Oct, seven on 13 Oct, 16 on 15 and 16 Oct, eight on 17 Oct and six on
  18 Oct — the only such gaps reported nationally on each of those days
  (`context_summary.json` idx 28).
* **Referral stayed stuck at about half**: 42.8% (143/334) on 11 Oct, 52.8% (262/496) on 12 Oct,
  62.6% (317/506) on 13 Oct, 39.5% (242/612) on 14 Oct, 44.1% (240/545) on 15 Oct, 51.1%
  (271/530) on 16 Oct, 33.6% (151/450) on 17 Oct and 49.6% (232/468) on 18 Oct — mean **47.0%**
  against 47.2% last window. Bas-Uélé, Tshopo and Sud-Ubangi each transferred **none** of their
  investigated suspects on several days (`context_summary.json` idx 215).
* **INSP's internal inconsistencies returned in force** after a clean previous window: key
  messages contradicting the surveillance section on the investigation count (13, 14 and
  16 Oct) and on the direction *and* the threshold of the contact-follow-up rate (13, 14 and
  16 Oct); a verification percentage that does not match its own numerator and denominator
  (15 Oct: "92.9%" of 3,779 where 3,421/3,779 = 90.5%); highlights dated "16 September" and a
  summary box naming seven of the eight affected provinces (16 Oct); and a contact denominator
  moving **35,162 → 32,744 in a single day although one more province reported** (17–18 Oct)
  (`context_summary.json` idx 194, 209, 242).
* **South Kivu transmitted nothing on 13–16 Oct**; Sud-Ubangi was "not available" 16–18 Oct;
  community-engagement reporting covered only ten of Ituri's 28 health zones (36%) throughout.
* **A governance and capacity shock landed mid-window.** 72 of 97 implementing structures were
  **barred from field operations** pending financial accreditation (Health Minister Roger Kamba
  to ACP, 15 Oct; Radio Okapi 16 Oct — `effectiveness_summary.json` idx 106); a joint Africa
  CDC–government verification left **more than US$700 million unaccounted for** (Reuters via
  Internazionale, 16 Oct — `other_findings_summary.json` idx 78); a **health-worker strike
  notice** was served in Beni-Butembo-Lubero over PPE and risk allowances (15 Oct, Radio Okapi
  18 Oct — idx 101); the **PK12 Isiro point-of-control providers were on strike** for
  non-payment (18 Oct — `context_summary.json` idx 274); the University of Kisangani suspended
  clinical internships for 30 days citing insufficient PPE (14 Oct — idx 102). None of this is
  yet visible in the surveillance indicators *at* the anchor, which is why it widens the lower
  tail rather than moving the median.
* **Order-of-magnitude check on "validated alerts never tested".** Over 11–18 Oct, 3,570 samples
  were analysed nationally against 3,988 validated suspected cases *plus* at least 925
  post-mortem swabs in Ituri and North Kivu alone, so once body swabs are netted out there is
  materially **less than one living-person sample per validated suspect** — and the margin is
  worse than last window's. The US CDC's 72% of validated alerts tested (data to 21 Aug, >90%
  target) is not contradicted and is not improved on. Coarse, because the sample count includes
  repeats and three provinces are missing on some days.

Net: a **hold** at 0.910 — the improvements (epicentre back, +10.6% samples, +11% alerts, +12%
validated suspects, verification ~98%) and the deteriorations (follow-up −3 pts and collapsing
in Bunia, investigation gaps, quality failures back, governance shock) are of comparable size
and point opposite ways — with the **lower bound widened 0.825 → 0.815**.

### 3e. `pre_D` / `pre_C` — the pre-declaration block

**`pre_D` = 0.980 [0.952, 0.994]; `pre_C` = 0.985 [0.961, 0.996]**
**[CHANGE vs 10-13: 0.979 → 0.980 and 0.984 → 0.985 — mechanical shrinkage applied this time]**.

Events before the 15 May 2026 declaration that never entered any series. The block is fixed in
absolute size, so its *share* falls as the cumulative grows:

```
deaths: (1 − 0.979) × 4,336 =  91.1 missed deaths ;  91.1 / 4,602 = 0.0198  →  pre_D = 0.980
cases : (1 − 0.984) × 8,978 = 143.6 missed cases  ; 143.6 / 9,552 = 0.0150  →  pre_C = 0.985
```

Last round **held** these numbers because the emergence date had just moved earlier (the INRB
preprint of 9 Oct, 686 genomes, late February 95% HPDI 21 Jan – 25 Mar; the 12 Oct report's
tMRCA of 8 Mar), which *enlarges* the block and offset the shrinkage. **Nothing new enlarges it
this round:** the Virological.org phylodynamic post of 8 Oct (replies to 13 Oct, 680 genomes)
gives a pre-declaration doubling time of 14 days and R = 1.95 (95% HPD 1.59–2.32) from 1 March,
consistent with what was already assumed. So the shrinkage is applied.

The absolute block remains anchored by this outbreak's own retrospective record review
(Mongbwalu: **45 community deaths for 1 Apr–14 May never notified**, against 4 confirmed deaths
nationally on 14 May) and bounded above by the peer-reviewed back-calculation (*Int J Infect
Dis*, 8 Oct 2026): **~20–38 circulating cases at the 15 May declaration**. A block of 45–100
missed deaths against 4,602 is 1.0–2.2%, which brackets the 2.0% carried here.

### 3f. The external death signal, and how it is weighted

**epiforecasts BVDOutbreakSize** — a live joint Bayesian renewal model of this outbreak
maintained by Sam Abbott, Kath Sherratt, Samuel Brand and Sebastian Funk, fitting DRC suspected
cases, deaths, laboratory-confirmed cases and Uganda exportations in a single posterior. In repo
as a data source at `flexible_summary.json` (<https://github.com/epiforecasts/BVDOutbreakSize>).
The rendered report <https://epiforecasts.io/BVDOutbreakSize/stable/estimates/national> was
fetched again on **2026-10-20** and still reads **"Last updated: 1 October 2026. Data as of:
27 September 2026"** — the model has **not been re-run** for three weeks, so this evidence is now
**21 days stale at the anchor** (13 days last round).

Quoted figures (unchanged, re-verified on the 2026-10-20 fetch):

* **Cumulative infections**, reported and unreported: 30% 16,297–19,667, 60% 14,801–21,712,
  90% 12,196–25,514, against **8,116** laboratory-confirmed cases at the cut-off — "roughly
  1.5–3.1× as many infections".
* **Delay-corrected confirmed CFR 46.1% (90% CrI 41.8–50.7%)**; **structural (infection-based)
  CFR 48.6% (90% CrI 37.3–59.7%)**.
* Surveillance parameters (90% CrI): `death_ascertainment` 0.782–0.952, `death_confirmation`
  0.324–0.697, `p_drc` 0.349–0.795, `abscond_fraction` 0.009–0.012.

**Implied death reporting rate** (structural CFR × cumulative infections ÷ confirmed deaths at
their own cut-off):

```
median: 0.486 × ~17,900 = ~8,700 true deaths ;  3,924 / 8,700  ≈ 0.45   (factor ≈ 2.2)
90% env: 0.373 × 12,196 = 4,549  →  3,924/4,549 = 0.86  (factor 1.16)
         0.597 × 25,514 = 15,232 →  3,924/15,232 = 0.26 (factor 3.85)
```

**How it enters, and why it is discounted.** As a **tempered** importance-weighting likelihood on
the death factor 1/ρ_D: split-lognormal with median **2.20**, 90% **[1.25, 3.85]**, raised to the
power **`EXT_D_TEMPER` = 0.25** **[CHANGE vs 10-13: 0.30 → 0.25]**. The five stated grounds:

1. **Their cumulative infection count is prior-dominated.** The page's own diagnostic: the fit
   moves the cumulative infection count by **−0.05** prior interquartile ranges, against −1.09
   for outbreak age and −1.17 for doubling time.
2. **Their structural infection CFR of 48.6% lies above the whole published BDBV benchmark
   range** — pooled 32.8% (25.8–40.2), ascertainment-adjusted 25.1–31.4% — and far above this
   outbreak's own best-ascertained subgroup (health-care workers, 47 deaths among 245 infections
   = 19.2% on WHO's 4 Oct key figures). A CFR among *infections* above the crude CFR among
   *confirmed* cases is an identifying assumption, not a measurement, and it is the sole reason
   their death and case multipliers coincide.
3. **Their own death stream misfits**: `expected_confirmed_deaths_T` 30% CrI 3,607–3,715 against
   the 3,924 confirmed deaths reported at their cut-off, a ~6% undershoot on precisely the
   stream that carries the death-channel information.
4. **It is not independent of the case-side update** (§4c(d)), nor of the IDM preprint
   (§4c(e)), which uses it as a latent-burden anchor.
5. **It is now 21 days stale and unrefreshed** — the staleness that justified the 0.30 temper
   has doubled, which is why the temper is cut to 0.25.

The sensitivity table (`…_sensitivity.py`, re-run at this round's priors) shows the choice
barely moves the answer:

| external likelihoods | ρ_C 5 / 50 / 95% | ρ_D 5 / 50 / 95% |
|---|---|---|
| none (structural model only) | 0.326 / **0.480** / 0.686 | 0.532 / **0.663** / 0.775 |
| case only | 0.335 / **0.454** / 0.608 | 0.529 / **0.654** / 0.766 |
| case + death, temper 0.15 | 0.334 / 0.452 / 0.607 | 0.528 / 0.651 / 0.763 |
| **case + death, temper 0.25 (used)** | 0.334 / **0.452** / 0.606 | 0.527 / **0.650** / 0.762 |
| case + death, temper 0.30 (last round's) | 0.334 / 0.451 / 0.606 | 0.526 / 0.649 / 0.761 |
| case + death, temper 0.50 | 0.333 / 0.450 / 0.604 | 0.524 / 0.646 / 0.758 |
| case + death, temper 1.00 (no discount) | 0.331 / 0.447 / 0.600 | 0.520 / 0.639 / 0.750 |
| case likelihood held at last week's 2.70 [1.70, 4.60] | 0.333 / 0.448 / 0.597 | 0.526 / 0.648 / 0.761 |
| case likelihood at WHO's 3–4× alone (3.50 [2.80, 4.30]) | 0.269 / **0.329** / 0.400 | 0.473 / 0.592 / 0.713 |
| case likelihood at Africa CDC's 3× alone (3.00 [2.50, 3.60]) | 0.305 / 0.360 / 0.425 | 0.493 / 0.608 / 0.725 |
| case likelihood at the model-based ≈2.0 (2.00 [1.50, 3.10]) | 0.381 / **0.509** / 0.633 | 0.550 / 0.667 / 0.773 |
| case likelihood much wider (2.70 [1.40, 5.50]) | 0.337 / 0.468 / 0.643 | 0.531 / 0.656 / 0.767 |

Cutting the temper from 0.30 to 0.25 moves the death median by **0.001** and the case median by
**0.001**; even dropping the discount entirely moves the death median only 0.650 → 0.639. The
**case** likelihood is the lever that matters: the whole live disagreement in the literature is
×3.04 if the WHO statement is taken alone against ×1.97 if the two model-based estimates are.

### 3g. Deterministic death arithmetic (medians)

```
(1 − f)·ρ_etc = 0.338 × 0.953 = 0.322114
f·ρ_out       = 0.662 × 0.645 = 0.426990
sum                            = 0.749104
× resid 0.910                  = 0.681685
× pre_D 0.980                  = 0.668051      →  ρ_D(det) = 0.6681, factor 1.50
```

---

## 4. Signal by signal — CASES (ρ_C)

### 4a. Observed vs expected CFR (the dominant case signal)

Crude confirmed CFR at the anchor = **0.4818**. Nishiura deconvolution on the
confirmation-dated incidence (script output):

| delay (mean, sd) | `u_T` | `CFR_adj` |
|---|---|---|
| 3 d, 2.5 | 0.9741 | 0.4946 |
| 4 d, 3.0 | 0.9672 | 0.4981 |
| **5 d, 4.0 (central)** | **0.9600** | **0.5019** |
| 6 d, 4.5 | 0.9529 | 0.5056 |
| 8 d, 6.0 | 0.9387 | 0.5133 |
| 10 d, 7.0 | 0.9246 | 0.5211 |

`CFR_adj` prior: **0.5019, 90% [0.4946, 0.5211]** (0.5029 last week; `u_T` 0.9603 → 0.9600). The
correction is deliberately *upward* — it removes from the denominator the deaths that have not
yet happened among recently confirmed cases, so that **delay is not counted as underreporting**.
The delay-adjusted CFR of 0.502 sits well below the resolved-case CFR of 0.644, as it must, and
close to the epiforecasts delay-corrected confirmed CFR of **46.1% (90% CrI 41.8–50.7%)**
computed on the same series by a different method.

**`c_true` — true eventual CFR among all symptomatic BDBV cases: 0.365, 90% [0.265, 0.500]**
**[CHANGE vs 10-13: none — median and both bounds held, for the reasons below]**.

The median sits above the two ascertainment-adjusted BDBV anchors (0.314 pre-intervention, 0.251
post-intervention) and above the pooled 0.328, because 2026 DRC access is far worse than 2007
Uganda's; it sits below the crude historical upper ranges, which are themselves
ascertainment-inflated.

*Internal anchor — not refreshed.* With no WHO weekly after SR 21, the health-care-worker
subgroup is unchanged at **47 deaths among 245 infections (19.2%)** on WHO's key figures for
4 October and 49 among 270 (18.1%) on Africa CDC's indicators of 1 October
(`context_summary.json`). Infections grew ~47% while deaths grew ~0% over the preceding three
weeks, so most of that fall is **outcome-resolution lag**, not a real severity change, and the
eventual subgroup CFR will be higher. Health workers also get the earliest care, so the subgroup
CFR is a **lower bound** on the population true CFR. Last week's widening of the lower tail to
0.265 already carries it.

*New this round, and the reason the median is held rather than raised.* A **WHO-supported study
in Nizi health zone (Djugu, Ituri)**, conducted in August and released on 15 October 2026 (Radio
Okapi, 16 Oct 2026; `acceptance_summary.json` idx 124), finds that **most patients first suspect
malaria or poisoning**, that those suspecting malaria begin with self-medication and those
suspecting poisoning consult a traditional healer, and that **patients therefore reach care only
when their condition is irreversible**. That is direct, in-this-outbreak evidence that mild and
early illness does not enter the confirmed series — i.e. that the confirmed CFR is
severity-enriched rather than measuring the disease, which is exactly what the ratio
`CFR_adj / c_true` encodes. It argues against raising `c_true`.

*The paediatric figures describe the ascertained series, not `c_true`.* UNICEF (6 Oct 2026,
`flexible_summary.json` idx 278) reports **at least 2,076 children confirmed and at least 1,162
dead as of 29 September** — children being over one in four confirmed cases but roughly one in
three deaths — and that **seven in ten confirmed under-fives have died, up from six in ten**,
"many dying before reaching treatment". MSF/Epicentre (15 Oct) reports **24 of 30 children died
at the Butembo treatment centre** between June and September and that most paediatric cases had
been hospitalised elsewhere for other illnesses beforehand. These are CFRs among *confirmed*
cases, so they measure the severity enrichment of the ascertained series, not the true CFR; they
are consistent with a large missing block of milder illness and they do not move `c_true`.

*Upper tail.* Two model-based structural CFRs sit far above every measured BDBV value —
epiforecasts' infection CFR 48.6% and the IDM preprint's infection fatality ratio 0.46 — but the
latter anchors on the former, so they are one piece of evidence, not two. Both remain admitted
at the hi bound of 0.500 rather than in the median.

The ratio `CFR_adj / c_true` = 0.5019 / 0.365 = **1.375** is the severity enrichment of the
confirmed case series, and it is what makes the case gap larger than the death gap: the missing
block is predominantly **mild-to-moderate illness that recovers without ever being swabbed**.
Bundibugyo presents more mildly than Zaire ebolavirus and bleeding is uncommon, so a large share
of true cases is clinically indistinguishable from malaria or other febrile illness at first
contact — which is precisely what the Nizi study documents.

### 4b. Coherence identity

```
ρ_C = (c_true / CFR_adj) · ρ_D · (pre_C / pre_D)
    = (0.365 / 0.501875) × 0.668051 × (0.985 / 0.980)
    = 0.727273 × 0.668051 × 1.005102
    = 0.48834                                   →  ρ_C(det) = 0.4883, factor 2.05
```

### 4c. External detection likelihood on the case factor 1/ρ_C

**Prior: split-lognormal on the factor, median 2.70, 90% [1.65, 4.70]**
**[CHANGE vs 10-13: median HELD at 2.70; interval widened from [1.70, 4.60] to [1.65, 4.70]]**.

| Statement | Multiplier | Staleness at this anchor |
|---|---|---|
| **WHO Secretariat, second IHR (2005) Emergency Committee meeting report** — "Triangulation across multiple methods and data sources further estimated that the true size of the epidemic is **3 to 4 times larger** than reflected by surveillance data" (<https://www.who.int/news/item/28-08-2026-second-meeting-of-the-ihr-emergency-committee-on-the-epidemic-of-ebola-bundibugyo-virus-disease-in-the-democratic-republic-of-the-congo---meeting-report>; in repo at `flexible_summary.json`) | 3–4× | indicators to 12 Aug — **67 days** |
| **Africa CDC**, AP copy via ABC News, 2 Sep — "the true number of cases may be **three times** the recorded figure" | 3× | **46 days** |
| **Africa CDC's Yap Boum**, AP via The Canadian Press, 21 Aug — **30–40% of cases detected** | 2.5–3.3× | **58 days** |
| **epiforecasts BVDOutbreakSize** — cumulative *infections* 12,196–25,514 (90% CrI) against 8,116 confirmed, "roughly **1.5–3.1×** as many infections" | ≈2.2× central | data to 27 Sep, published 1 Oct — **21 days**, and **not re-run** (page fetched 2026-10-20) |
| **IDM / Gates Foundation preprint, 5 Oct 2026** — PCR access probability **0.60** in laboratory-served zones against **0.29** in unserved zones | ≈1.7–2.0× on infections | **13 days**, but anchored on epiforecasts |

A web check on 2026-10-20 again found **no third IHR Emergency Committee meeting** and no newer
WHO or Africa CDC multiplier. **Nothing new arrived on either side this round.** The only change
is that every entry is seven days staler, which argues for **widening** rather than shifting;
and the two directional signals inside the window cancel (surveillance throughput up ~11%, but
contact follow-up in the epicentre collapsed and the referral cascade did not move). So after
two consecutive rounds of shading (2.80 → 2.70) the median is **held** and the interval is
widened symmetrically for staleness.

Older quantified figures remain context only and do **not** enter: ECDC's modelling overview of
17 Jun 2026
(<https://www.ecdc.europa.eu/en/publications-data/overview-available-modelling-evidence-inform-scale-and-potential-spread>)
reports cumulative *infections* as of 13 June at 3.0–10.2× the reported cases (90% CrI) at a
data cut-off 127 days before this anchor; the Imperial College MRC GIDA report of 18 May 2026
(<https://www.imperial.ac.uk/mrc-global-infectious-disease-analysis/research-themes/preparedness-and-response-to-emerging-threats/report-ebola-18-05-2026/>)
estimated 400–800 true cases against 336 *suspected* reported, a different denominator at the
very start of the outbreak.

### 4d. Other case signals, direction and rough magnitude

| Signal | Direction on ρ_C | Rough magnitude at this anchor | Source |
|---|---|---|---|
| Elevated apparent CFR (0.502 adjusted vs 0.365 true) | ↓ | the dominant term: ×1.375 gap | §4a |
| **Care-seeking and symptom misattribution, measured in-outbreak (NEW)** | ↓ | Nizi (Ituri) study, Aug 2026, released 15 Oct: most patients first suspect **malaria or poisoning**, self-medicate or consult a traditional healer, and reach care only when the condition is irreversible | Radio Okapi 16 Oct 2026, `acceptance_summary.json` idx 124 |
| Detection outside known contact chains | ↓ | **>70% of new cases outside known contact lists**; only **23% of expected contacts** ever traced | Africa CDC (Kaseya) via AP/NY1, 6–7 Oct 2026 |
| **Contact follow-up collapsing in the epicentre (NEW, worse)** | ↓ | Bunia **24.9–27.7%**, Manguredjipa **0.0%**, 1,727 NK contacts never seen; national 78.9% vs 81.9% | `context_summary.json` idx 18 |
| Validated suspects investigated but never isolated/referred | ↓ | **33.6–62.6% referred**, mean 47.0%; Bas-Uélé/Tshopo/Sud-Ubangi transferred none on several days | `context_summary.json` idx 215 |
| Validated suspects never investigated (epicentre) | ↓ (new) | Ituri left 26, 7, 16, 16, 8 and 6 uninvestigated on six of eight days | `context_summary.json` idx 28 |
| Validated alerts never tested | ↓ | 72% tested against a >90% target (21 Aug); the sample-per-suspect margin worsened this window | US CDC MMWR mm7535e1 + §3d check |
| Fear of facilities documented operationally | ↓ | Wamba (Haut-Uélé) introduced **periodic home visits because people were afraid to go to hospital**; WHO AFRO RD: convincing infected people to seek care "one of the biggest challenges" | AP via NBC News 18 Oct / Manila Times 19 Oct; `effectiveness_summary.json` idx 107 |
| Access cost of containment measures | ↓ (local) | two Kanyabayonga reference health centres under 21-day confinement from 2 Oct, officials fearing lasting avoidance of health centres | Radio Okapi 15 Oct; `effectiveness_summary.json` idx 99 |
| Persistent denial of the outbreak | ↓ | Lubero (NK) 15 Oct and Panduru/Mahagi (Ituri) 19 Oct | `acceptance_summary.json` idx 125 |
| **Epicentre back in the national indicators** | ↑ | Ituri reported on all eight days (missing 2 of 7 last window) | `context_summary.json` idx 28, 209 |
| **Testing volume up** | ↑ | 403 → 446 samples/day (+10.6%); 26 active laboratories | `context_summary.json` idx 265 |
| **Alert and suspect volume up** | ↑ | alerts 2,893 → 3,224/day (+11%); validated suspects 445 → 499 (+12%); verification ~98% | `context_summary.json` idx 209 |
| Isolation capacity built out | ↑ (small) | Musienene treatment centre began receiving patients 16 Oct; Ituri occupancy only 33–41% | `npi_summary.json` idx 74; `context_summary.json` idx 62 |
| Positivity | ○ | pooled 15.4% → **16.1%**; positives/day 62 → 72, so the extra testing did not outrun transmission | `context_summary.json` idx 265 |

### 4e. Signals the permitted evidence does **not** let me assess

* **No serosurvey of BDBV in the affected provinces**, so the asymptomatic fraction — and
  therefore the exact conversion between an infection-based denominator (epiforecasts, IDM) and
  the symptomatic-case denominator used here — is unmeasurable. The new medRxiv preprint of
  **19 Oct 2026** makes this *harder*, not easier: in Mbandaka (Équateur), a DRC province with
  no documented BDBV outbreak, **31.1% of 698 baseline samples were BDBV-GP seroreactive**, the
  highest single-antigen value measured. A serosurvey in the affected provinces would have to
  contend with a background of that order. This is the main reason the infection-denominator
  estimates are used to *shade and widen* rather than to set a level.
* **No capture–recapture on this outbreak's own line lists** — the repo carries no second,
  independent case list that could be matched. The external capture–recapture papers are priors
  on mechanism, not measurements of this outbreak.
* **No published probable-case or probable-death count for DRC**, so the confirmed-to-total
  ratio cannot be measured directly here (the 0.956 from 2018–2020 is only a scale anchor).
* **No onset-dated line list.** The series is confirmation-dated, so the deconvolution corrects a
  report→death delay while the estimand is defined by onset (cases) and date of death (deaths).
* **No independent all-cause excess-mortality estimate** for the affected health zones.
* **No refreshed national safe-burial coverage and no refreshed weekly at all.** There is no
  WHO SR 22, so SR 19's 86.5% is 28 days old and SR 21's alert-cascade aggregates are 14 days old.
* **No refreshed health-care-worker denominator**, so the one internal `c_true` anchor is 16 days
  old and still lag-confounded.
* **Genomic coverage cannot stand in for ascertainment.** 778 genomes ≈ 12% of confirmed cases
  and 30 of 55 case-reporting health zones unsequenced, with sampling heavily Ituri-weighted.
* **The governance shock cannot yet be measured.** 72 of 97 implementing structures barred from
  the field is a large potential hit to case-finding capacity, but no source states what share of
  field activity they represent or whether any service has been interrupted, so it enters only as
  a widened lower tail on `resid`.

---

## 5. Combination, results, and what the CSV values are

Monte Carlo, 300,000 draws, seed 20261020, ESS 263,379.

| | deterministic median | MC, both likelihoods **off** | MC, case likelihood only | **MC posterior (used)** |
|---|---|---|---|---|
| ρ_C | 0.4883 (×2.05) | 0.4796 (×2.09) | 0.4536 (×2.20) | **0.4517 (×2.21)** |
| ρ_D | 0.6681 (×1.50) | 0.6625 (×1.51) | 0.6541 (×1.53) | **0.6498 (×1.54)** |

Posterior quantiles (before the 3-dp rounding the CSV carries):

* ρ_C: 5% 0.3339 · 25% 0.4006 · **50% 0.4517** · 75% 0.5094 · 95% 0.6061
* ρ_D: 5% 0.5267 · 25% 0.5996 · **50% 0.6498** · 75% 0.6976 · 95% 0.7619

**How the CSV rows are produced** (`rows_for()` in the model script). `reporting_rate` is the
posterior quantile vector **rounded to 3 dp first**; the other two quantities are then derived
from those *rounded* values, so the three are exactly the same distribution under the monotone
transforms. Both transforms are **decreasing**, so the tails swap:

```
reporting_rate[loX]        = the (50 − X/2)th percentile of ρ
underreporting_rate[loX]   = 1 − reporting_rate[hiX]
underreporting_factor[loX] = 1 / reporting_rate[hiX]
```

Worked example, **cases**: `reporting_rate` lo90 = 0.334 and hi90 = 0.606 ⇒ `underreporting_rate`
hi90 = 1 − 0.334 = **0.666** and lo90 = 1 − 0.606 = **0.394**; `underreporting_factor`
hi90 = 1/0.334 = 2.9940 → **2.99** and lo90 = 1/0.606 = 1.6502 → **1.65**. Median:
1 − 0.452 = **0.548** and 1/0.452 = 2.2124 → **2.21**.
**Deaths**: median 1 − 0.650 = **0.350** and 1/0.650 = 1.5385 → **1.54**; lo90 0.527 ⇒ factor
hi90 = 1/0.527 = 1.8975 → **1.90**; hi90 0.762 ⇒ factor lo90 = 1/0.762 = 1.3123 → **1.31**.

### 5a. Coherence and closure checks (printed by the script)

* **Implied true CFR** = `CFR_adj · ρ_C/ρ_D` = 0.5019 × 0.4517 / 0.6498 = **0.3489**, inside the
  pooled BDBV benchmark 0.258–0.402 and inside the wide historical range 0.25–0.51. ✔
* **Closure on the death decomposition.** The posterior ρ_D implies
  `(1−f)ρ_etc + f·ρ_out` = 0.6498 / (0.910 × 0.980) = **0.7286**; at f = 0.662 and
  ρ_etc = 0.953 that is ρ_out = **0.614**, i.e. the joint posterior sits a little below the
  ρ_out prior median of 0.645 and comfortably inside its 90% interval [0.455, 0.795]. ✔
* **Internal-consistency inversion.** `[g/(1−g)]·[(1−f)/f]·ρ_etc` = **0.768**, above the ρ_out
  prior median of 0.645 and inside its interval — the prior is on the conservative side of what
  the cumulative split alone would imply. ✔
* **Against the independent nowcast.** Scaling epiforecasts' cumulative-infection 30% CrI
  (16,297–19,667 at 8,116 confirmed on 27 Sep) to this anchor's 9,552 confirmed gives
  **19,181 – 23,147** implied true cases; the implied corrected case total here, **21,147**,
  sits inside it. ✔ Their implied death reporting rate (≈0.45, envelope ≈0.26–0.86) contains
  this run's 0.650 but not the other way round — the known and stated disagreement. ✗/○

### 5b. Implied corrected totals — **context only, not the deliverable**

The deliverable is rates and factors. For interpretation only, at the anchor:

* **cases:** 9,552 / 0.4517 ≈ **21,100** true symptomatic cases (90% ≈ 15,800 – 28,600)
* **deaths:** 4,602 / 0.6498 ≈ **7,100** true deaths (90% ≈ 6,000 – 8,700)
* ratio of those medians = 7,082 / 21,147 = 0.335, consistent with the 0.349 implied true CFR
  (the small difference is the usual median-of-ratio vs ratio-of-median gap plus `pre_C/pre_D`).

### 5c. Sensitivity (deterministic medians, external likelihoods off)

| Scenario | ρ_C (factor) | ρ_D (factor) |
|---|---|---|
| **BASE** | 0.488 (×2.05) | 0.668 (×1.50) |
| `c_true` 0.181 (Africa CDC 1 Oct health-worker crude, lag-confounded) | 0.242 (×4.13) | 0.668 (×1.50) |
| `c_true` 0.192 (WHO 4 Oct health-worker crude, lag-confounded) | 0.257 (×3.89) | 0.668 (×1.50) |
| `c_true` 0.251 (EID 2007 post-intervention adjusted) | 0.336 (×2.98) | 0.668 (×1.50) |
| `c_true` 0.281 (health-worker crude at WHO's 13 Sep data) | 0.376 (×2.66) | 0.668 (×1.50) |
| `c_true` 0.314 (EID 2007 pre-intervention adjusted) | 0.420 (×2.38) | 0.668 (×1.50) |
| `c_true` 0.328 (pooled BDBV meta-analysis) | 0.439 (×2.28) | 0.668 (×1.50) |
| `c_true` 0.460 (IDM preprint infection fatality ratio) | 0.615 (×1.62) | 0.668 (×1.50) |
| `c_true` 0.486 (epiforecasts structural infection CFR) | 0.650 (×1.54) | 0.668 (×1.50) |
| `CFR_adj` at 3 d delay / at 10 d delay | 0.496 / 0.470 | 0.668 (×1.50) |
| `f` 0.575 / 0.748 | 0.506 / 0.471 | 0.692 (×1.45) / 0.644 (×1.55) |
| `ρ_out` 0.455 (widened floor) | 0.406 (×2.46) | 0.556 (×1.80) |
| `ρ_out` 0.559 (Mongbwalu record review) | 0.451 (×2.22) | 0.617 (×1.62) |
| `ρ_out` 0.577 (NK swab per **expected** death, backlog as loss) | 0.459 (×2.18) | 0.628 (×1.59) |
| `ρ_out` 0.722 (measured Ituri swab/alert 11–18 Oct) | 0.522 (×1.92) | 0.714 (×1.40) |
| `ρ_out` 0.804 (Ituri swab per **body reached**, new denominator) | 0.557 (×1.80) | 0.762 (×1.31) |
| `ρ_out` 0.815 (two-province pooled swab/alert) | 0.562 (×1.78) | 0.768 (×1.30) |
| `ρ_out` 0.865 (WHO SR 19 national safe-burial coverage, 28 d old) | 0.583 (×1.71) | 0.798 (×1.25) |
| `ρ_out` 1.000 (North Kivu swab per new alert) | 0.642 (×1.56) | 0.878 (×1.14) |
| `resid` = 1 (no residual reporting loss) | 0.537 (×1.86) | 0.734 (×1.36) |
| `resid` = 0.815 (lower bound: governance shock bites) | 0.437 (×2.29) | 0.598 (×1.67) |
| `resid` = 0.905 (last round's value) | 0.486 (×2.06) | 0.664 (×1.51) |
| no pre-declaration block | 0.496 (×2.02) | 0.682 (×1.47) |
| both external likelihoods dropped (MC medians) | 0.480 (×2.09) | 0.663 (×1.51) |
| case likelihood only (death likelihood off) | 0.454 (×2.20) | 0.654 (×1.53) |

---

## 6. Why cases and deaths differ, and by how much

ρ_C = 0.452 against ρ_D = 0.650. In factor terms the case undercount is **1.44× the death
undercount** (2.21 vs 1.54); in rate terms **54.8% of true cases** are never confirmed against
**35.0% of true deaths**. This is not an assumption — it falls out of the coherence identity
from three measured facts.

1. **Severity enrichment of the confirmed case series.** The delay-adjusted CFR among
   ascertained cases (0.502) is 1.375× the best estimate of the true CFR among all symptomatic
   cases (0.365). Arithmetically, that gap *is* the extra case undercount: a confirmed case
   series with a CFR half again as high as the disease's true CFR is a series that has kept the
   severe cases and lost the mild ones. This round the mechanism was documented directly in the
   outbreak: the Nizi study finds most patients attribute early symptoms to malaria or poisoning
   and reach care only when the condition is irreversible.
2. **The two channels have different last-resort capture mechanisms.** A death generates a
   burial alert, a burial-team visit and a post-mortem swab attempt — measured this week at 0.72
   (Ituri, per alert), 0.80 (Ituri, per body reached), 1.00 (North Kivu, per new alert) and
   0.815 pooled. A *survivor* with mild or moderate BDBV illness has no equivalent backstop: if
   they do not present, or present and are not swabbed, nothing else will ever find them — and
   only 33.6–62.6% of *validated* suspects were even referred to a treatment or transit centre on
   any day of this window, while contact follow-up in Bunia ran at about one quarter.
3. **The external statements are about cases.** WHO's "3 to 4 times larger", Africa CDC's "three
   times" and Yap Boum's "30–40% detected" all describe *cases*; WHO's own Emergency Committee
   assessment treats **deaths as the more reliable growth indicator "given higher relative
   ascertainment of fatal outcomes"**, which is precisely the asymmetry asserted here.

**The one serious challenge to this asymmetry** remains the epiforecasts fit, which finds
essentially no severity enrichment (structural infection CFR 48.6% against a delay-corrected
confirmed CFR of 46.1%) and therefore near-equal case and death undercounts; the IDM preprint's
IFR of 0.46 points the same way but is anchored on it. It is given weight — it holds the
`c_true` upper bound at 0.500, shades the case likelihood and keeps the death lower tail open —
but not controlling weight, for the five reasons in §3f. If it is right, the honest reading is
that the **death** figure here is too optimistic, which is why the death 90% interval reaches
down to ρ_D = 0.527 (factor 1.90).

**Interval widths.** The 90% interval is wider for cases (factor 1.65–2.99, a 1.81-fold span)
than for deaths (1.31–1.90, a 1.45-fold span), which is right: the case estimate rests on
`c_true`, a quantity with no direct measurement in this outbreak and a benchmark range of
0.18–0.51, while the death estimate rests on process indicators published daily. Both contain
the main alternative routes in §5c: dropping both external likelihoods (case factor 2.09), the
widened `ρ_out` floor (death factor 1.80), the Mongbwalu record-review value (1.62), the
backlog-as-loss scenario (1.59) and the `resid` lower bound (1.67). Four scenarios sit outside,
deliberately, because they are single-point substitutions rather than plausible national values:
`c_true` at 0.181–0.251 (case factors 4.13–2.98), `c_true` at the structural infection CFRs
(1.62 and 1.54), `ρ_out` at the stale WHO national safe-burial coverage of 0.865 (death factor
1.25), and `ρ_out` at North Kivu's own swab-per-new-alert of 1.000 (1.14), which would require
every province to perform like the best one and no death ever to go unalerted.

---

## 7. Comparison with the previous forecast (2026-10-13)

| | 2026-10-13 run | **this run** | change |
|---|---|---|---|
| anchor | 2026-10-10 — 8,978 / 4,336 | **2026-10-18 — 9,552 / 4,602** | +8 days, +574 cases, +266 deaths |
| cases ρ (factor) | 0.445 (2.25; 90% 1.69–3.01) | **0.452 (2.21; 90% 1.65–2.99)** | −0.04 on the factor |
| deaths ρ (factor) | 0.643 (1.56; 90% 1.32–1.91) | **0.650 (1.54; 90% 1.31–1.90)** | −0.02 on the factor |
| *structural only* (no external likelihood) | ρ_C 0.475 / ρ_D 0.658 | **ρ_C 0.480 / ρ_D 0.663** | **both improve** |
| crude confirmed CFR | 0.4830 | 0.4818 | −0.0012 |
| `CFR_adj` (central) | 0.5029 | **0.5019** | `u_T` 0.9603 → 0.9600 |
| incident community share of deaths | 64.4% (4–10 Oct) | **64.7% (11–18 Oct)** | flat |
| cumulative community share `g` | 0.6099 | 0.6121 | +0.0022 |
| two-province swab per death alert | 0.776 | **0.815** | Ituri 0.696 → 0.722; NK 1.000 → 1.000 |
| **new** Ituri swab per body reached | — | **0.804** | new denominator published from 12 Oct |
| NK expected community alerts notified | 26.8% (WHO 4 Oct) / 41.4% (INSP 7 Oct) | **62.3% (14–18 Oct mean)** | **recovered** |
| samples/day, pooled positivity | 403, 15.4% | **446, 16.1%** | +10.6%, +0.7 pts |
| contact follow-up (national mean) | 81.9% | **78.9%** | **−3.0 pts; Bunia ≈26%** |
| epicentre missing from national indicators | 2 of 7 days | **0 of 8 days** | **fixed** |
| external evidence | epiforecasts 13 days stale | **21 days stale, still not re-run** | no refresh; no WHO SR 22 |
| parameters changed | — | `f` 0.668→0.662; `ρ_etc` 0.955→0.953; `ρ_out` 0.635→0.645 with lo 0.450→0.455 and hi 0.790→0.795; `resid` lo 0.825→0.815; `pre_D` 0.979→0.980, `pre_C` 0.984→0.985; case likelihood interval [1.70,4.60]→[1.65,4.70]; death temper 0.30→0.25 | `resid` median, `c_true` and the case-likelihood median unchanged |

**How the previous forecast compared with what has since been observed.** Ascertainment is not
directly observed, so there is no outturn to score the 2026-10-13 numbers against. What can be
checked is whether its *inputs* and its stated judgment calls held up over the following eight
days.

* It **held `f` well above `g` but trimmed the offset to +0.058**, on the reasoning that a
  growing share of "community" deaths are counted-but-non-compliant care rather than missed
  deaths. INSP then published the first direct measurement of exactly that subset — **55.1% and
  63.2% of North Kivu's recorded deaths occurred in non-dedicated health establishments** — which
  **vindicates the mechanism** and justifies trimming the offset again to +0.050.
* It **refused to chase the weekly community share** (which had fallen 70.4% → 64.4%). The share
  then came in at **64.7%**, confirming the plateau. **Right**, and repeated.
* It **widened `ρ_out`'s lower bound to 0.450** on North Kivu's collapse to 26.8% of expected
  community alerts, saying the indicator measured alert *generation* and should be read
  directionally. That indicator then **recovered to a 62.3% mean** — so the widening was
  *defensive and in this instance unnecessary*, but the 46-point intra-week swing confirms the
  "directional only" reading, and the bound is therefore brought in only marginally (0.450 →
  0.455) rather than reversed.
* It **raised `ρ_out`'s median only 0.630 → 0.635** despite a measured improvement, on the
  grounds that one week of swab-ratio improvement was not enough. The ratio improved again
  (0.776 → 0.815) and a second, narrower denominator appeared (0.804), so the median is now
  raised by twice as much (0.635 → 0.645). **The caution was reasonable and is now partly spent.**
* It **partly reversed `resid` upward to 0.910** on improving testing, alerts and follow-up,
  explicitly noting that this was "the most contestable parameter move of the round" and that
  the epicentre's two missing days cut the other way. Both halves of that call were tested:
  the epicentre's absence **was fixed**, but contact follow-up **fell** and the reporting-quality
  failures **came back**. The two cancel, so `resid` is **held** and only its lower bound widens.
* It **assumed the external evidence base would not refresh.** Confirmed: the epiforecasts page
  is unchanged on a 2026-10-20 fetch, there is no WHO SR 22, and a web search found no third IHR
  Emergency Committee meeting and no newer official multiplier.
* Its **scaling check still holds**: the epiforecasts 30% CrI scaled to this anchor is
  19,181–23,147 implied true cases, and this run's implied corrected total of 21,147 sits inside
  it (last round: 20,165 inside 18,028–21,756).

**What I changed as a result.**
(i) The anchor and every derived quantity move to **2026-10-18**; because the series now carries
a row for every day of the window, the closure checks run on **all eight** transitions with
**no imputation**, and the only departure from the SitRep narration is the documented
9,065-vs-9,066 discrepancy of N°150, asserted explicitly in the script.
(ii) `f` is trimmed again (0.668 → 0.662, offset +0.058 → +0.050) because INSP published a
direct measurement showing a **majority** of North Kivu's "community" deaths occurred in
non-dedicated health *facilities*, which are counted rather than missed — partly offset by the
fall in the hospitalised-outside-network share from 31–33% to 20–30%.
(iii) `ρ_etc` is trimmed (0.955 → 0.953) on Tshopo's confirmed cases lost to view rising from
three to seven and the unresolved Butembo transfer refusals; the Mambasa capacity refusals did
not recur.
(iv) `ρ_out`'s median rises 0.635 → **0.645** — the largest single move of the round — because
for the first time both the capture-given-alert measurement **and** the alert-generation proxy
improved together; the lower bound is brought in only to 0.455 and the upper raised to 0.795 on
the new body-reached denominator.
(v) `resid` is **held at 0.910** with the lower bound widened to **0.815**: the epicentre's
return and the throughput gains are offset by the fall in contact follow-up, Bunia's collapse to
about one quarter, Ituri's incomplete investigations and the return of INSP's internal
inconsistencies, and the mid-window governance shock is carried in the tail because it is not
yet measurable at the anchor.
(vi) `pre_D` and `pre_C` take the **mechanical shrinkage** this round (0.979 → 0.980 and
0.984 → 0.985) because, unlike last round, nothing new moved the emergence date earlier.
(vii) The **case likelihood median is held at 2.70** after two rounds of shading and the interval
is **widened** to [1.65, 4.70], because nothing new arrived on either side and every entry is
seven days staler — staleness argues for width, not for a shift.
(viii) The **death-likelihood temper is cut 0.30 → 0.25** because the staleness that set it has
doubled (13 → 21 days); the sensitivity table shows this moves the death median by 0.001.
(ix) `c_true` is **unchanged**, with the new Nizi care-seeking study recorded as the reason not
to raise it and the UNICEF/MSF paediatric figures recorded as describing the *ascertained*
series rather than `c_true`.
(x) The output shape is unchanged and matches the contract: the full 19-quantile grid
`lo90…hi90`, DRC only, 6 rows, no `horizon` column.

---

## 8. Main uncertainties

1. **`c_true` is still the single biggest lever on the case estimate.** Moving it across its
   benchmark range moves the case factor from ×1.54 (at 0.486, the epiforecasts structural CFR)
   to ×4.13 (at 0.181, Africa CDC's health-worker crude) — far wider than the whole 90%
   interval. There is no serosurvey, no onset-dated line list and no ascertainment-adjusted CFR
   for *this* outbreak, and the new Mbandaka preprint (19 Oct) shows **31.1% background
   BDBV-GP seroreactivity in an unaffected DRC province**, so even a serosurvey here would be
   hard to interpret. The internal anchor (health-care workers) did not refresh this week.
2. **The two best available estimates of the death channel still disagree by a factor of ~1.45**
   (0.650 here against ≈0.45 from epiforecasts), and the disagreement is structural, not
   statistical: it is entirely about whether the unascertained cases are as fatal as the
   ascertained ones. Nothing in the permitted evidence resolves it. The death interval is widened
   downward rather than the median moved, and that choice is the main place a reader should push
   back.
3. **The external evidence base is now badly stale and nothing refreshed it.** The freshest
   ascertainment estimate for this outbreak is 21 days old and has not been re-run in three
   weeks; the official multipliers are 46–67 days old; there is no WHO weekly after SR 21. If the
   surveillance throughput gains measured in this window are real, all of those statements are
   now too pessimistic; if they are an artefact of which provinces reported, they are not.
4. **The never-alerted stage of the death pipeline is still not directly measured, and its one
   proxy swung 46 points in four days.** Every published swab ratio has *death alerts* or
   *bodies reached* in the denominator. North Kivu's expected-community-alert series (86.3%,
   40.5%, 40.9%, 57.2%, 86.5%) is a community-based-surveillance participation indicator, not a
   death-alert generation rate, so it is used directionally only. `ρ_out` between 0.455 and 1.000
   moves the death factor from ×1.80 to ×1.14.
5. **`ρ_out`'s +0.010 is the most consequential judgment of this round.** It rests on a
   measurement whose North Kivu half (381/381 = 1.000) is close to definitionally one, because
   INSP narrates swabs against new alerts. Re-running the **full posterior** with `ρ_out` held
   at last round's prior 0.635 [0.450, 0.790], everything else and the seed unchanged
   (`…_sensitivity.py`, final block), gives **ρ_D 0.6451 (×1.55) and ρ_C 0.4498 (×2.22)**
   against the published 0.6498 (×1.54) and 0.4517 (×2.21). So of the 0.007 improvement in ρ_D
   since last round, **about 0.005 — roughly two-thirds — is this one parameter**, and the
   published factors would round to ×1.55 and ×2.22 without it.
6. **The governance shock is unquantified and could be larger than everything else here.**
   72 of 97 implementing structures barred from field operations, more than US$700 million
   unaccounted for, a health-worker strike notice and a striking point-of-control team all
   landed inside the window. No source states what share of field activity they represent. If
   case-finding capacity falls materially, both `ρ_out` and `resid` will fall, and the next
   round's numbers should move the other way.
7. **Contact follow-up in the epicentre is failing in a way the model only indirectly captures.**
   Bunia at 24.9–27.7% and Manguredjipa at 0.0% are case-finding failures; in this model they
   enter through `resid` and through the external case likelihood rather than through a dedicated
   parameter, so the case estimate may be too optimistic if this persists.
8. **The community-death share has plateaued, not fallen.** 76.0 → 68.3 → 61.7 → 62.9 → 70.4 →
   64.4 → 64.7%. `f` is deliberately smoothed across that; if the next window returns to 70%+
   the death factor here is too small.
9. **Timing-basis mismatch and infections-vs-cases.** The estimand is defined by symptom onset
   (cases) and date of death (deaths); the series is dated by confirmation/report, and the
   Nishiura correction handles the report→death lag but cannot convert a confirmation-dated case
   curve into an onset-dated one. Separately, both model-based external anchors target
   *infections* while this estimand targets *symptomatic cases*, and without an interpretable
   serosurvey the conversion is unknown.
10. **The security and acceptance environment did not improve.** Assaults and threats preventing
    investigations at Bafwasende, burial and decontamination teams working under escort in Beni,
    a drivers' protest disrupting an Ituri crossing, persisting denial in Lubero and Mahagi, and
    two Kanyabayonga health centres under 21-day confinement with officials fearing lasting
    avoidance of health centres. If that continues, both `ρ_out` and `resid` are more likely to
    fall than to rise.

---

## 9. Self-check (executed — `STEP 5` of the model script and the standalone `reasoning/code/2026-10-20_underreporting-full_selfcheck.py`)

All checks **PASS**, 0 failures in both scripts:

* `reporting_rate` ∈ (0,1] on every row; `underreporting_rate` ∈ [0,1) on every row;
  `underreporting_factor` ≥ 1 on every row.
* Per metric the three quantities are the **same distribution** under the transforms, for the
  median **and every bound**: `underreporting_rate[loX] = 1 − reporting_rate[hiX]` and
  `underreporting_factor[loX] = 1 / reporting_rate[hiX]`, medians map to medians (tolerance 5e-4
  on the rates, 5e-3 on the factor — i.e. within the stated rounding).
* Ordering `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90` holds on all six rows.
* Exactly **6 rows**; header matches the required contract **exactly**; no `horizon` or
  `days_from_anchor` column; `country` = `DRC` on every row; `forecast_date` = 2026-10-20 and
  `anchor_date` = 2026-10-18 on every row; rates to 3 dp, factor to 2 dp.
* `anchor_date` re-derived independently from the series inside both checks = **2026-10-18**
  (cases 9,552, deaths 4,602); both cumulative curves monotone and `deaths ≤ cases` on every
  usable row.
* Case/death difference justified from the evidence (§6) and checked numerically
  (ρ_C 0.452 < ρ_D 0.650; case factor 2.21 > death factor 1.54).
* Every current-outbreak figure traces to an in-repo file (§1, §3, §4); every web input is cited
  with a URL and a date (§2, §3f, §4c).
* The model script is deterministic at seed 20261020: re-running it reproduces the CSV byte for
  byte.
