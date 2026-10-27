# Underreporting (ascertainment) nowcast — 2026 Bundibugyo virus disease outbreak, **DR Congo**

**forecast_date:** 2026-10-27 (pipeline runtime contract)
**Information cutoff (issue time):** 2026-10-27T00:00:00Z — nothing published after this is used
**Country:** DRC only (other countries enter only through the spillover forecast)
**anchor_date:** **2026-10-24**
**Output CSV:** `forecasts/underreporting/2026-10-27_full.csv` — **6 rows** = 2 metrics × 3 quantities

**Code (produces every CSV value):**

| File | Role |
|---|---|
| `reasoning/code/2026-10-27_underreporting-full_model.py` | anchor derivation + closure checks + CFR deconvolution + priors + Monte Carlo + CSV emission + embedded self-check (**this is the script that ran**) |
| `reasoning/code/2026-10-27_underreporting-full_selfcheck.py` | the same contract checks, standalone, re-deriving the anchor independently from the series |
| `reasoning/code/2026-10-27_underreporting-full_sensitivity.py` | sensitivity to the two external likelihoods, to the temper, to five alternative case likelihoods and to each of this round's four parameter moves taken one at a time |
| `reasoning/code/2026-10-27_underreporting-full_cfr.json` | deconvolution intermediates |
| `reasoning/code/2026-10-27_underreporting-full_diagnostics.json` | every prior, every posterior quantile, every window indicator, the implied totals |
| `reasoning/code/2026-10-27_underreporting-full_sensitivity.json` | the sensitivity table in machine-readable form |

Run with `/usr/bin/python3 -I`. The model script is deterministic at seed 20261027 and
reproduces the CSV byte for byte (verified by re-running it over the existing file and
diffing: no change).

**Previous round consulted as a prior, not copied:** `reasoning/2026-10-20_underreporting-full.md`
and `forecasts/underreporting/2026-10-20_full.csv`. Changes are flagged **[CHANGE vs 10-20]**.
No `prior_forecasts/` directory is mounted for this run, so the comparison uses the in-repo
files (§7).

**Independent re-derivation.** Because this round's model script was produced by an earlier,
interrupted attempt, every load-bearing input was re-checked from the source files before the
numbers were accepted, and the CFR deconvolution was re-implemented from scratch against
`scipy.stats.gamma` and `numpy.interp` rather than the script's hand-rolled incomplete-gamma
routine. The two implementations agree on `u_T` and `CFR_adj` to **≤ 6×10⁻¹⁶** at all six
delay settings, and the anchor, both cumulative counts, the window sums, the pooled positivity
and the isolation means reproduce exactly. The emitted CSV was then checked a second time by a
contract checker written independently of the script's own `STEP 5` (§9). About twenty separate
in-repo claims were re-verified line by line; all matched (§1a, §3, §4).

---

## 0. Headline

| Metric | `reporting_rate` median | 50% | 90% | `underreporting_factor` median (90%) |
|---|---|---|---|---|
| **cases** | **0.453** | 0.402 – 0.512 | 0.335 – 0.610 | **2.21** (1.64 – 2.99) |
| **deaths** | **0.649** | 0.600 – 0.697 | 0.528 – 0.762 | **1.54** (1.31 – 1.89) |

Movement against 2026-10-20: cases **2.21 → 2.21**, deaths **1.54 → 1.54** — the published
medians are flat to two decimal places. That flatness is not inertia; it is two genuinely large
and genuinely opposite movements cancelling, and the *structural* (mechanism-only, external
likelihoods off) estimate actually **deteriorates** slightly, ρ_C 0.480 → **0.476** and
ρ_D 0.663 → **0.661**.

**The death channel got worse and the case channel got better.** Every one of the five directly
measured post-mortem swab ratios **fell** — Ituri per alert 0.722 → **0.668**, Ituri per body
reached 0.804 → **0.771**, North Kivu per new alert 1.000 → **0.948**, North Kivu per expected
death 0.577 → **0.544**, two-province pooled 0.815 → **0.799** — so last round's +0.010 on
`ρ_out`, which that round itself flagged as "the most consequential judgment", is **reversed**.
Against that, the case-finding indicators posted the strongest gains of any round: national
contact follow-up 78.9% → **84.5%** with the epicentre's collapse ended (Bunia was 24.9–27.7%
last window and dropped out of the critical list entirely), testing **+14.4%** to 510.5
samples/day *while* pooled positivity fell 16.1% → **13.8%**, suspects held in isolation
**+15.1%**, and referral of investigated suspects 47.0% → **54.9%**.

Three things cut the other way inside the case channel and are why `resid` rises only +0.005:
the alert cascade broke down at the end of the window (verification 84.2% on 23 Oct, North Kivu
carrying 626 unverified alerts including 972 rolled over), investigation of validated suspects
stopped being near-complete (92.6% pooled, **232** left uninvestigated), and a responder-pay
strike **actually suspended epidemiological surveillance** at Nia-Nia from 23 October — a
measured interruption of case-finding, not a potential one.

The external evidence base **did** refresh this round, for the first time in three weeks: the
epiforecasts joint Bayesian fit was re-run and released on 23 October with data to 20 October,
four days before this anchor. That removes the staleness ground that had cut its temper to 0.25,
which is raised to 0.40, and it supplies a refreshed case multiplier of about 2.25 **on
infections**.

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
file, not asserted; re-derived independently in the standalone self-check and a third time in
the scratch verification script.

| Item | Value | Source |
|---|---|---|
| `anchor_date` | **2026-10-24** | last row of `data/processed/DRC_numerical_data_daily.csv` (156 data rows, of which **154** carry both cumulative columns; only the 2026-10-07 and 2026-10-08 rows carry neither) |
| Confirmed cases `C_T` | **9,964** | same row |
| Confirmed deaths `D_T` | **4,841** | same row |
| Recovered | **2,670** at 2026-10-24 | same row |
| Suspected cases in isolation | **1,008** | same row |
| Narrative source | INSP SitReps N°158–N°163 (19–24 Oct) | `data/spread-summaries/spread_summary.json` row 0, `last_confirmed_case_date` 2026-10-24 |

Derived at the anchor (printed by the script):

* crude confirmed CFR = 4,841 / 9,964 = **0.4858** (0.4818 at the previous anchor)
* resolved-case CFR = 4,841 / (4,841 + 2,670) = 4,841 / 7,511 = **0.6445**
* share of confirmed cases with a known outcome = 7,511 / 9,964 = **0.7538** — 2,453 cases
  (24.6%) still have no recorded outcome. Used only as an upper sanity bound on `CFR_adj`,
  never as an input.

### 1a. Data-quality checks actually run (all pass)

* The script asserts monotonicity of both cumulative curves and `deaths ≤ cases` on every usable
  row; **all pass**, in the model script, in the standalone check and in the independent
  scratch re-derivation.
* **Six independent arithmetic closures on the death split.** INSP narrates, for each reporting
  day, the community deaths confirmed by post-mortem swab and the deaths in treatment centres.
  Every transition was re-read from `spread_summary.json` and checked against both the narrated
  cumulative and the series row:

| Day | SitRep | community + intra-ETC | day's deaths | cumulative | series row |
|---|---|---|---|---|---|
| 19 Oct | N°158 | 29 + 15 | 44 | 4,602 + 44 = **4,646** ✔ | 4,646 ✔ |
| 20 Oct | N°159 | 23 + 18 | 41 | **4,687** ✔ | 4,687 ✔ |
| 21 Oct | N°160 | 23 + 18 | 41 | 4,687 + 41 = 4,728 vs narrated **4,727** — **gap +1** | 4,727 ✔ |
| 22 Oct | N°161 | 12 + 18 | 30 | **4,757** ✔ | 4,757 ✔ |
| 23 Oct | N°162 | 31 + 15 | 46 | **4,803** ✔ | 4,803 ✔ |
| 24 Oct | N°163 | 26 + 12 | 38 | **4,841** ✔ | 4,841 ✔ |

* **One discrepancy, and it is confined to a single SitRep.** N°160 (21 Oct) narrates 41 deaths
  on the day while its own cumulative advances by 40, and narrates 71 new confirmed cases while
  its cumulative advances by 61 — a **one-unit death gap and a ten-case gap on the same day**.
  Every other day closes exactly. The script asserts that these are the only departures and
  that the death gap over the window is ≤ 1 unit. Narrated deaths total 240 against a series
  delta of 239; narrated new confirmations total 422 against a series delta of 412.
  **[CHANGE vs 10-20]** last round's eight transitions closed exactly on deaths with the only
  gap on the case side; this round the in-network reconciliation is no longer perfectly clean,
  which is one of the two reasons `ρ_etc` is trimmed (§3b).
* The anchor sits **94 days** clear of the 22 July harmonisation batch (2,536 → 2,905 cases and
  1,033 → 1,269 deaths in one day) and no comparable batch has appeared since
  (`context_summary.json`, `surveillance_data_quality`).

### 1b. Reconciliation with other sources, and the disagreements

* **A new WHO weekly arrived.** WHO AFRO external situation report **23**, data as of
  **19 October 2026** (`spread_summary.json` row 0): 9,637 confirmed cases and 4,646 confirmed
  deaths, **exactly matching the series at 2026-10-19**; 572 confirmed cases and 265 confirmed
  deaths since SR 22; 66 health zones across eight provinces; 50 of 66 (75.8%) reporting at
  least one new confirmed case in the 21 days to 19 October; 1,466 confirmed cases in that
  period against 1,328 during 8–28 September (**+10.4%**) and 692 confirmed deaths against 644
  (**+7.5%**). WHO describes the event as increasingly challenging and warns that escalating
  insecurity, population displacement and restricted humanitarian access threaten surveillance
  and response operations. **The in-repo series governs; 9,964 / 4,841 at 2026-10-24 is what
  this nowcast uses**, and SR 23 agrees with it on the day it covers.
* **The epiforecasts fit refreshed.** `flexible_summary.json` idx 29 records the release of
  **23 October 2026, data cut-off 20 October 2026**, archived on Zenodo as version
  `results-3151` under **DOI 10.5281/zenodo.23588453**. Its figures are used as an external
  likelihood only (§3f, §4c); its own confirmed-count inputs at the cut-off (9,704 cases,
  4,687 deaths) match the repo series at 2026-10-20 exactly.
* **National safe-burial coverage refreshed, and it disagrees with the provincial numbers.**
  SR 23 reports national safe and dignified burial requests averaging about **180 a day in
  October** against 140 in September, and the proportion **completed** rising from about 81% in
  early October to **95% by 19 October** (three-day moving average) (`npi_summary.json` idx 4).
  That is flatly inconsistent with the provincial record in the same reports — Ituri completed
  **340 of 513** alerts = **66.3%** across this window. The two measure different things
  (national burial *completion* versus provincial alerts *including* post-mortem swabbing), and
  the disagreement is unresolved by any source, so the WHO figure holds the **upper tail** of
  `ρ_out` open and does **not** move its median (§3c).
* **Community-death share.** No new external restatement of the national figure; the most recent
  remain Africa CDC Director-General Jean Kaseya, 6 Oct 2026, "at least 60 percent of deaths"
  outside treatment centres, and WHO AFRO regional director Mohamed Yakub Janabi, 18 Oct 2026.
  **New and much higher, but provincial:** the IRC community-perception release of 21 Oct 2026
  cites "a WHO figure that **86 percent of Ebola deaths in North Kivu** occur in communities as
  patients delay seeking treatment" (`acceptance_summary.json` idx 146). That is far above
  INSP's own North Kivu split (community 45 of 64 narrated deaths over 21–24 Oct = **70.3%**)
  and far above the national 60.0% measured here. It is carried as upward pressure on `f`
  (§3a), not as a substitute for the measured national split.
* **Contact-tracing figures continue to disagree between sources and to measure different
  things** — share of *expected* contacts ever identified (Africa CDC: 23%) versus share of
  *listed* contacts followed (INSP: daily). Only the second is measured daily, and it is the one
  used below.
* **Which provinces reported shrank again.** The national alert table covered six or seven
  provinces on 19–20 Oct, five on 21–23 Oct and only **four on 24 Oct** (Bas-Uélé, Sud-Ubangi
  and Tshopo all "not available"); Ituri's community-engagement reporting fell to **10 of 28
  health zones (35.7%)** on 24 Oct; Nord-Ubangi's 210 alerts of 20 Oct carried no classification
  at all (`context_summary.json` idx 209, 194).
* **A probable carried-forward block.** North Kivu's community-engagement figures for 23 and
  24 October are **identical line for line** (445 of 650 expected community alerts = 68.5%,
  23 of 31 feedbacks = 74.2%, one of eight incidents = 12.5%, 2,186 of 4,750 people = 46.0%;
  `npi_summary.json` idx 74). Verified directly. That looks like one measurement published
  twice rather than two measurements, which is why the alert-generation proxy is read
  **directionally only** (§3c).
* **Mobility data reviewed, not used as an ascertainment input.**
  `data/processed/README_bdbv2026_mobility_data.md` and `data/raw/bdbv2026_mobility_data/` were
  re-read: the snapshot is unchanged and the matrices are static or end in 2025/early 2026.
  Nothing in them is measured at the anchor; they bear on spread and spillover, not on
  ascertainment completeness.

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
  testing completed for 72% of validated alerts** against a target of >90%; only **49% of
  affected health zones** had at least one safe-burial team.
* **Institute for Disease Modeling / Gates Foundation preprint**, "Model-guided placement of
  decentralized diagnostics for spatial control of the 2026 Bundibugyo Ebola epidemic", medRxiv,
  posted **5 Oct 2026**, doi 10.64898/2026.09.29.26364338
  (<https://www.medrxiv.org/content/10.64898/2026.09.29.26364338v1.full>; in repo at
  `flexible_summary.json`): **PCR access probability 0.60 in laboratory-served zones against
  0.29 in unserved zones**, an **infection fatality ratio of 0.46**. It explicitly uses the
  epiforecasts latent-burden anchor, so it is **not independent** of §4c(d).
* **Peer-reviewed detection-delay backcast.** Verheyden & Mudogo, *Int J Infect Dis*,
  e-published 8 Oct 2026, doi 10.1016/j.ijid.2026.109170 (`flexible_summary.json`):
  transmission onset back-calculated to 19 April 2026, **~20–38 circulating cases at the 15 May
  declaration**, and the confirmed CFR rising from 12.1% to 44.3% over the series read as
  progressive reclassification rather than rising virulence.
* **NEW this round — provincial ascertainment contrast.** Research Square preprint, "Epidemic
  response performance in contested territory: a comparative analysis of Ituri and North Kivu
  during the 2026 Bundibugyo virus disease outbreak", posted **22 October 2026**, not peer
  reviewed (`flexible_summary.json` idx 287). Using province-disaggregated WHO/ECDC/Africa CDC
  figures as of 7–8 August 2026 and two-proportion z-tests: the **North Kivu–Ituri case-fatality
  gap is 24.4 percentage points (95% CI 19.8–28.9; z = 9.98, p < 0.001)**; North Kivu's
  confirmed case fatality (**67.0%**) does not differ significantly from the final case fatality
  of the 2018–2020 outbreak in the same geography (66.0%; p = 0.67) whereas Ituri's (**42.7%**)
  is significantly lower (p < 0.001); North Kivu's contact-tracing follow-up (74.7%) fell below
  both the national figure (79.2%) and the 90–95% interruption threshold. The authors state the
  design is ecological and hypothesis-generating and that **"epidemic-phase and case-ascertainment
  explanations remain fully consistent with the data"**. Its own counts are 11 weeks old, so it
  enters as a **structural constraint on `c_true`** (§4a), not as a current-outbreak figure.
* **Confirmed-vs-total scale, context only:** ECDC CDTR week 33 (14 Aug 2026) records the
  2018–2020 North Kivu/Ituri outbreak as 3,470 cases = 3,317 confirmed + 153 probable, i.e.
  confirmed/total = **0.956** in a far better-ascertained Ebola response.

**(e) Prior elicitation.** Every judgment call is a named parameter in the script, elicited as
(median, 5th, 95th) with **asymmetric** intervals and sampled as a **two-piece ("split") normal**
on the logit scale (bounded quantities) or log scale (positive quantities). With equal mixing
weight on the two branches, the 5th percentile sits at `med − 1.6449·(med−lo)/1.6449 = lo` and
the 95th at `hi`, so the median and *both* stated bounds are reproduced exactly; this was
checked numerically.

**(f) Monte Carlo.** 300,000 joint draws over all inputs, pure standard library, seed 20261027.
Two external likelihoods enter as **importance weights** (§3f, §4c). Because ρ_C and ρ_D are
tied by the coherence identity, **the same weights are applied when marginalising both metrics**
— applying a case statement to ρ_C alone would silently assume `c_true` and `CFR_adj` absorb the
entire update and would leave the pair incoherent. Effective sample size **269,163 of 300,000**.

---

## 3. Signal by signal — DEATHS (ρ_D)

`ρ_D = [(1 − f)·ρ_etc + f·ρ_out] · resid · pre_D`

### 3a. `f` — true share of deaths occurring **outside** the designated ETC/transit network

**Prior: median 0.660, 90% [0.570, 0.748]** **[CHANGE vs 10-20: 0.662 → 0.660; lower bound
widened 0.575 → 0.570]**.

| Evidence at the anchor | Value | Source |
|---|---|---|
| INSP daily community/intra-ETC split, 19–24 Oct | 29/44, 23/41, 23/41, 12/30, 31/46, 26/38 → **144/240 = 60.00%** | `spread_summary.json` row 0, SitRep N°158–163 |
| Previous windows | 11–18 Oct **64.66%**; 4–10 Oct 64.41%; 27 Sep–2 Oct 70.39%; 20–26 Sep 62.87%; 13–18 Sep 61.7%; 7–12 Sep 68.3%; 31 Aug–5 Sep 76.0% | this file + prior runs |
| North Kivu alone, 21–24 Oct (the days with a provincial split) | 45/64 = **70.3%** | same SitReps |
| WHO figure relayed by IRC, 21 Oct 2026 | **86% of Ebola deaths in North Kivu** occur in communities | `acceptance_summary.json` idx 146 |
| US CDC MMWR, data to 21 Aug | 59% of confirmed deaths outside treatment units (target 0%) | mm7535e1 |

**The incident share fell to the lowest of the eight windows measured**: 76.0 → 68.3 → 61.7 →
62.9 → 70.4 → 64.4 → 64.7 → **60.0%**. This model has refused to chase the weekly number in
every previous round, and that refusal has been vindicated twice (the 70.4% of late September
and the 26.8% alert-generation collapse both reverted). One window at 60.0% after seven in the
low-to-middle 60s is an oscillation, not an established trend.

**Cumulative community-equivalent share `g`** (the quantity the model needs): carry the 10-20
run's g = 0.612069 at 4,602 deaths forward through the 144 community deaths of the window:

```
g = (0.612069 × 4,602 + 144) / 4,841 = (2,816.74 + 144) / 4,841 = 2,960.74 / 4,841 = 0.6116
```

(0.6121 last week.) Re-derived independently and confirmed.

**Why the median sits above `g`, and why the offset is trimmed again (+0.050 → +0.048).** `g` is
what is *observed among confirmed deaths*. Because ρ_out < ρ_etc, the deaths that are missed are
disproportionately the outside ones, so the observed share is a **lower bound** on the true
share `f`. That argues a positive offset. The counter-mechanism **grew** this window: a death of
a *known* patient cared for outside a standards-compliant structure is labelled a community
death but is **counted, not missed**, and the share of North Kivu patients cared for in
health-care establishments that are not Ebola treatment or transit centres ran at 34.8, 30.3,
29.3, 28.9, 23.9 and 29.7% over 19–24 Oct (**mean 29.6%**) against about 26% over 11–18 Oct.
One health zone reports a behavioural change in the same direction: the Katwa surveillance
pillar said on 21 Oct that the zone recorded fewer deaths outside health facilities week on week
and that people "no longer stay to die at home" (`acceptance_summary.json` idx 148,
`effectiveness_summary.json` idx 118) — unquantified, one zone, read directionally only.

**Pushing `f` up, and the reason the offset is trimmed by only 0.002:**

* the WHO/IRC **86%** figure for North Kivu, far above both INSP's own provincial split and the
  national measure;
* **the outbreak's centre of gravity is moving towards the province with the higher community
  share.** Ituri's share of cumulative confirmed cases fell 72.9% → **72.0%** across the window
  while North Kivu took **44.3% of the new confirmations on 24 Oct at a provincial case fatality
  of 56.1%**, above the national average (`spread_summary.json` row 0);
* **two clandestine burials at Rughenda (Butembo, North Kivu) on 22–23 Oct**, the outlet stating
  they were carried out to escape examination by response teams (`acceptance_summary.json`
  idx 136, Radio Moto 23 Oct 2026);
* Bas-Uélé still holds every isolated patient in ordinary health establishments and its alert
  indicators were "not available" on 24 Oct; **Nord-Ubangi, the eighth affected province, has
  neither a treatment centre nor any isolation facility** (`effectiveness_summary.json` idx 115,
  Actualite.cd 26 Oct 2026);
* confirmed patients remained outside care in four provinces, and **a confirmed case that had
  escaped from Isiro died in the community at Rungu on 19 Oct** — the mechanism made explicit.

Net: g 0.6121 → 0.6116 and the offset 0.050 → 0.048, so **f = 0.6116 + 0.048 = 0.660**; the
lower bound is **widened 0.575 → 0.570** to carry the possibility that the fall to 60.0% is real.

### 3b. `ρ_etc` — capture of deaths **inside** the treatment/transit network

**Prior: median 0.950, 90% [0.890, 0.988]** **[CHANGE vs 10-20: 0.953 → 0.950, bounds 0.895 →
0.890 and 0.989 → 0.988]**.

Deaths inside the network are counted patient by patient and reconciled daily, and the narrated
split closes against the series on all six days — but, unlike last round, **the reconciliation
is no longer exact**: SitRep N°160 (21 Oct) narrates 41 deaths while its own cumulative advances
by 40 (§1a).

Residual loss keeping the median below 1, and larger than last week:

* **Absconding spread from one province to five.** Tshopo carried four to six confirmed cases
  lost to view (19–21 Oct) and four still refusing hospitalisation on 23 Oct; a confirmed case
  absconded from the Boma Mangbetu treatment centre (Haut-Uélé, 23 Oct); three patients had
  escaped at Alimbongo (North Kivu, 22 Oct); an isolated patient escaped in Bas-Uélé for want of
  nutritional support (23 Oct); and **Nord-Ubangi's second confirmed case escaped from the
  Wapinda general referral hospital** (24 Oct) (`effectiveness_summary.json` idx 115).
* **Nord-Ubangi has no Ebola treatment centre and no isolation facility at all**, so detected
  patients there cannot be held.
* North Kivu's beds for suspected cases were near saturation (**90.1–97.9%** across the window),
  and Bas-Uélé's 86–118 isolated suspects are held without nutritional support.

Improving: the Musienene centre continued to receive patients; Ituri's occupancy stayed at
38–49%; community opposition to building a treatment centre at Bulongo (Mutwanga) was lifted on
22 Oct (`npi_summary.json` idx 74).

Independent corroboration of the small size of this loss: the epiforecasts joint fit estimates
an **abscond fraction of about 0.010 (90% CrI 0.009–0.012)**.

Note the mechanism: **over-saturation, non-compliant care and absconding raise `f`; they do not
lower `ρ_etc`** — a death of a known, admitted patient is still counted. `ρ_etc` moves only on
the small residue of in-network deaths that never reach the national series, which is what the
N°160 one-unit gap is evidence of.

### 3c. `ρ_out` — capture of deaths **outside** the network (death alert → post-mortem swab → confirmation)

**Prior: median 0.635, 90% [0.450, 0.790]** **[CHANGE vs 10-20: median 0.645 → 0.635 —
last round's rise REVERSED; lower bound 0.455 → 0.450; upper 0.795 → 0.790]**.

**Every directly measured swab ratio fell this window — five of five.** All re-derived from the
source text:

| Route | Arithmetic | Value | Last week |
|---|---|---|---|
| (a) Ituri swabs per safe-burial death alert, 19–24 Oct (22 Oct publishes no swab count) | 86/115, 53/86, 50/87, 47/71, 56/78 → **292/437** | **0.6682** | 0.7215 |
| (a′) Ituri swabs per **body reached** (published 19–21 Oct) | 86/104, 53/71, 50/70 → **189/245** | **0.7714** | 0.8040 |
| (a″) North Kivu swabs per **new** alert | 52/53, 66/67, 64/76, 59/61, 60/64, 61/61 → **362/382** | **0.9476** | 1.0000 |
| (a‴) two-province pooled, same convention as every previous round | **654/819** | **0.7985** | 0.8150 |
| (a⁗) North Kivu swabs per **expected death** (new alerts + the backlog carried *into* the day, the four days INSP states both) | 52/93, 66/111, 64/133, 59/106 → **241/443** | **0.5440** | 0.5773 |
| (b) WHO SR 23 **national burial COMPLETION** by 19 Oct (**refreshed**, and moves the other way) | ~81% early Oct → **95%** by 19 Oct (3-day MA) | **0.95** | 0.865 (SR 19) |
| (c) cumulative internal-consistency inversion | ρ_out/ρ_etc = [g/(1−g)]·[(1−f)/f] = (0.6116/0.3884)×(0.340/0.660) = 1.5747 × 0.5152 = 0.8112 → × 0.950 | **0.7706** | 0.768 |
| (d) floor — the outbreak's own retrospective record review (Mongbwalu) | 57 notified of 102 true deaths | **0.559** | 0.559 |

Sources: `npi_summary.json` Ituri row idx 4 and North Kivu row idx 70.

Ituri's **safe-burial coverage** slipped to 340/513 = **66.3%** of alerts (68.4% last week), with
burials failing on resistance at Bambu, Mangala, Fataki and Mandima on 24 Oct. North Kivu
**stopped swabbing every new alert** for the first time — one body refused at Vuhovi (19 Oct)
and one at Musienene (20 Oct), both on community or family resistance — and its backlog **did
not clear** (44, 57, 45 and 50 burials carried over), so the gap between the flow measure
(0.948) and the stock measure (0.544) persisted.

**The never-alerted stage remains the larger, unmeasured loss, and its one proxy was stable but
unreliable.** North Kivu notified **2,400 of the 3,900 community alerts expected of it over
19–24 Oct (61.5%)** against 62.3% over 14–18 Oct. But the daily series is still violent — 29.4%,
58.9%, 67.7%, 76.3%, 68.5%, 68.5% — and the 23 and 24 Oct blocks are **identical line for line**
(§1b), which looks like a carried-forward block rather than two measurements. Read directionally
only.

Pulling down:

* the two **clandestine burials** at Rughenda (22–23 Oct) carried out expressly to evade response
  teams; a refusal of a safe and dignified burial at Legu (Haut-Uélé, 22 Oct);
* **Bas-Uélé carried out no safe burial at all on its three alerts of 19 Oct** and transmitted no
  alert data on 24 Oct;
* North Kivu's burial teams again worked **under security cover**; a decontamination team was
  assaulted at Butsili/Butanuka (18 Oct) and another narrowly escaped assault at Kitaviro
  (22 Oct);
* at **Bafwasende (Tshopo)**, sustained threats against the teams, the house of a community relay
  burnt down (22 Oct) and **a nurse killed on 24–25 Oct** amid a "responders are poisoning the
  water" rumour.

External benchmark on the same measurement (Dalziel et al. 2018): 0.27–0.68 early, ≥0.83 by
~6 months. At five months this outbreak sits between those regimes.

**Why the median falls back to 0.635.** Last round raised it 0.635 → 0.645 because for the first
time both the capture-given-alert measurement *and* the alert-generation proxy improved together,
and **explicitly flagged that move as the most consequential judgment of the round**, resting on
a measurement whose North Kivu half (381/381) was close to definitionally one. Both halves gave
way: all five ratios fell, and the North Kivu denominator stopped being definitionally one. The
rise is therefore **reversed in full**. The lower bound is widened 0.455 → 0.450 on the
clandestine burials and the violence against teams; the upper bound comes in 0.795 → 0.790
because the body-reached measurement fell, held up only by WHO's refreshed national
burial-completion figure.

### 3d. `resid` — residual national reporting loss

**Prior: median 0.915, 90% [0.820, 0.978]** **[CHANGE vs 10-20: median 0.910 → 0.915; lower bound
0.815 → 0.820]**.

*Improving, and this is the strongest set of case-finding gains of any round so far:*

* **Contact follow-up recovered and the epicentre's collapse ended.** National rate 77.8, 79.7,
  84.8, 89.1, 88.4 and 87.1% over 19–24 Oct (**mean 84.5%**) against 78.9% over 12–18 Oct.
  Within it Ituri went from 69.9% (18 Oct) to 92.8, 87.0, 86.2, 93.8 and 92.2%, and **Bunia —
  which ran at 24.9–27.7% in the previous window — was 38.8% on 19 Oct and then stopped
  appearing among the critical zones at all** (`context_summary.json` idx 18). All six daily
  values re-verified against the source text.
* **Testing up sharply while positivity fell.** Samples analysed 514, 462, 580, 545, 450 and 512
  (**mean 510.5/day, +14.4%** on 446.3) while pooled positivity fell 16.1% → **13.8%** (422
  positives on 3,063 samples). A wider net with a lower yield is the signature of reaching
  further into the suspect pool rather than of confirming the already-obvious, and it is the
  single best ascertainment signal in this window.
* **Suspected cases held in isolation** (the series' own column) rose from 914/day over 11–18 Oct
  to **1,053/day, +15.1%** — computed directly from `DRC_numerical_data_daily.csv`. Validated
  suspects 499 → **521/day**; alerts 3,224 → **3,703/day** on the three days INSP totals them;
  WHO records **23,290 alerts over 12–18 Oct, +26.1%** on the preceding week.
* **Referral of investigated suspects improved for the first time in a month**: 51.0, 44.7, 54.4,
  63.7, 52.6 and 63.2% (**mean 54.9%**) against 47.0% over 11–18 Oct.

*Deteriorating, and the reason this is only a small rise:*

* **The alert cascade broke down at the end of the window.** Verification fell to **84.2% on
  23 Oct** (3,427 of 4,068), the shortfall concentrated in North Kivu, which carried **626
  unverified alerts out of 2,074 including 972 carried over from the previous day**
  (`context_summary.json` idx 209).
* **Investigation of validated suspects stopped being near-complete**: 95.9, 98.9, 97.5, 90.9,
  **81.8**, 88.4% (pooled **92.6%**), leaving **232 validated suspects uninvestigated in six
  days** against about 79 in the previous eight — 85 of the 100 of 23 Oct and 34 of the 49 of
  24 Oct in North Kivu (`context_summary.json` idx 215).
* **Provincial coverage of the national tables shrank** to four provinces on 24 Oct; Ituri's
  community-engagement reporting fell to 10 of 28 health zones (§1b).
* **A responder-pay strike suspended surveillance itself in one Ituri zone.** Field providers at
  **Nia-Nia (Mambasa) declared an open-ended strike from 23 Oct suspending all activities
  including epidemiological surveillance, risk communication and infection prevention**
  (`effectiveness_summary.json` idx 112, Radio Okapi 24 Oct 2026); the Rwampara (Bunia)
  collective gave a 48-hour ultimatum on 20 Oct; the Bunia community-engagement actors were
  already on strike on 20 Oct. **Unlike last round's governance shock, this one is a measured
  interruption of case-finding, not a potential one.**
* **INSP's internal inconsistencies persist**: two different contact-follow-up numerators in the
  same report on 23 Oct; the contact denominator moving **28,067 → 36,218 → 37,552** across three
  days; Bas-Uélé publishing the country's highest follow-up rate (99.5%) on 24 Oct while
  transmitting no alert data at all.
* **Composition shift towards the worse-ascertained province**: North Kivu took 44.3% of the new
  confirmations on 24 Oct at a provincial case fatality of 56.1%; the Research Square preprint of
  22 Oct puts the North Kivu–Ituri confirmed case-fatality gap at 24.4 points and states that
  case-ascertainment explanations are fully consistent with it. Weight is moving towards the
  province whose series is the more severity-enriched.
* Last round's governance shock is **unresolved** (72 of 97 implementing structures still barred
  pending financial accreditation), though INSP publicly reassured on the funds mechanism on
  20 Oct and no surveillance indicator visibly fell because of it.

Net: a **small rise 0.910 → 0.915**. The gains are large, measured and concentrated precisely in
case finding; the losses are real but concentrated in one province's alert backlog, in the
completeness of small-province reporting and in one health zone's strike. The lower bound is
brought in only marginally (0.815 → 0.820) because the governance shock did not visibly bite
over the following week, and it stays wide because the Nia-Nia strike is an actual suspension of
surveillance and because the cascade failures are clustered at the **end** of the window, i.e.
closest to the anchor.

### 3e. `pre_D` / `pre_C` — the pre-declaration block

**`pre_D` = 0.981 [0.954, 0.995]; `pre_C` = 0.986 [0.963, 0.996]**
**[CHANGE vs 10-20: 0.980 → 0.981 and 0.985 → 0.986 — mechanical shrinkage applied]**.

Events before the 15 May 2026 declaration that never entered any series. The block is fixed in
absolute size, so its *share* falls as the cumulative grows:

```
deaths:  91.1 missed deaths /  4,841 = 0.0188  →  pre_D = 0.981
cases : 143.6 missed cases  /  9,964 = 0.0144  →  pre_C = 0.986
```

**Nothing new enlarges the block, and one new estimate shrinks it:** the epiforecasts release of
23 Oct 2026 puts the outbreak start at **13–20 March 2026 (30% CrI), 9–23 March (60%),
28 February – 28 March (90%)** — *later* than the INRB preprint's late-February tMRCA that
caused the 10-13 round to hold these values. So the mechanical shrinkage is applied without
offset.

The absolute block remains anchored by this outbreak's own retrospective record review
(Mongbwalu: **45 community deaths for 1 Apr–14 May never notified**, against 4 confirmed deaths
nationally on 14 May) and bounded above by the peer-reviewed back-calculation (*Int J Infect
Dis*, 8 Oct 2026): **~20–38 circulating cases at the 15 May declaration**. A block of 45–100
missed deaths against 4,841 is 0.9–2.1%, which brackets the 1.9% carried here.

### 3f. The external death signal, and how it is weighted

**epiforecasts BVDOutbreakSize** — a live joint Bayesian renewal model of this outbreak
maintained by Sam Abbott, Kath Sherratt, Samuel Brand and Sebastian Funk, fitting DRC suspected
cases, deaths, laboratory-confirmed cases and Uganda exportations in a single posterior. In repo
at `flexible_summary.json` idx 29 (<https://github.com/epiforecasts/BVDOutbreakSize>).

**[CHANGE vs 10-20: THE FIT WAS RE-RUN.]** Last round it had not been updated for three weeks
and was 21 days stale. The repo now records the release of **23 October 2026 with data to
20 October 2026**, archived as `results-3151` under **DOI 10.5281/zenodo.23588453** — four days
before this anchor.

Quoted figures from that release:

* **Cumulative infections**, reported and unreported: 30% **19,852–23,821**, 60% 17,752–26,643,
  90% **14,896–32,793**, against **9,704** laboratory-confirmed cases at the cut-off — "roughly
  **1.5–3.4×** as many infections".
* **Case fatality ratio** 0.46–0.52 (30% CrI), 0.43–0.55 (60%), **0.38–0.60 (90%)**.
* Outbreak start 13–20 March 2026 (30% CrI); latest R 1.01–1.15 (30% CrI).
* Prior-movement diagnostic: the fit moves cumulative infections by **−0.07** prior interquartile
  ranges, against −1.14 for outbreak age.

**Implied death reporting rate** (structural CFR × cumulative infections ÷ confirmed deaths at
their own cut-off of 4,687), computed in the script:

```
median: 0.49 × 21,836.5 = 10,700 true deaths ;  factor 10,700 / 4,687 = 2.28
90% lo: 0.38 × 14,896   =  5,660            ;  factor 1.21
90% hi: 0.60 × 32,793   = 19,676            ;  factor 4.20
```

**How it enters, and why it is still discounted.** As a **tempered** importance-weighting
likelihood on the death factor 1/ρ_D: split-lognormal with median **2.28**, 90% **[1.21, 4.20]**,
raised to the power **`EXT_D_TEMPER` = 0.40** **[CHANGE vs 10-20: 0.25 → 0.40]**. Four grounds
for the discount remain, and the fifth is gone:

1. **Their cumulative infection count is prior-dominated** — their own diagnostic, −0.07 prior
   IQRs against −1.14 for outbreak age.
2. **Their structural infection CFR of ~0.49 lies above the whole published BDBV benchmark
   range** — pooled 32.8% (25.8–40.2), ascertainment-adjusted 25.1–31.4% — and far above this
   outbreak's own best-ascertained subgroup (health-care workers, 15.9% crude / ~19.6%
   lag-corrected). A CFR among *infections* above the crude CFR among *confirmed* cases is an
   identifying assumption, not a measurement, and it is the sole reason their death and case
   multipliers coincide.
3. **The rendered summary this round does not publish `expected_confirmed_deaths`**, so last
   round's ~6% undershoot on precisely the death stream can be neither confirmed nor cleared.
4. **It is not independent** of the case-side update (§4c(d)) nor of the IDM preprint (§4c(e)),
   which uses it as a latent-burden anchor.
5. ~~**Staleness**~~ — **removed.** The fit has been re-run with data to 20 Oct, so the discount
   that doubled the temper away is withdrawn and the temper rises to 0.40. It stays well below 1
   because grounds 1–4 stand.

The sensitivity table (`…_sensitivity.py`) shows the choice barely moves the answer:

| external likelihoods | ρ_C 5 / 50 / 95% | ρ_D 5 / 50 / 95% |
|---|---|---|
| none (structural model only) | 0.324 / **0.476** / 0.680 | 0.532 / **0.661** / 0.775 |
| case only | 0.336 / **0.456** / 0.613 | 0.532 / **0.654** / 0.767 |
| case + death, temper 0.15 | 0.336 / 0.455 / 0.611 | 0.530 / 0.652 / 0.765 |
| case + death, temper 0.25 (last round's) | 0.335 / 0.454 / 0.611 | 0.530 / 0.651 / 0.764 |
| **case + death, temper 0.40 (used)** | 0.335 / **0.453** / 0.610 | 0.528 / **0.649** / 0.762 |
| case + death, temper 0.60 | 0.334 / 0.452 / 0.608 | 0.527 / 0.647 / 0.759 |
| case + death, temper 1.00 (no discount) | 0.332 / 0.450 / 0.605 | 0.524 / 0.642 / 0.754 |
| last round's case likelihood 2.70 [1.65, 4.70] | 0.332 / 0.449 / 0.602 | 0.527 / 0.648 / 0.761 |
| case likelihood at WHO's 3–4× alone (3.50 [2.80, 4.30]) | 0.270 / **0.329** / 0.400 | 0.475 / 0.591 / 0.710 |
| case likelihood at Africa CDC's 3× alone (3.00 [2.50, 3.60]) | 0.305 / 0.360 / 0.424 | 0.494 / 0.608 / 0.723 |
| case likelihood at the refreshed epiforecasts 2.25 [1.55, 3.40] alone | 0.359 / **0.473** / 0.613 | 0.538 / 0.656 / 0.766 |
| case likelihood much wider (2.65 [1.40, 5.50]) | 0.337 / 0.466 / 0.638 | 0.532 / 0.654 / 0.766 |
| death likelihood held at last round's stale 2.20 [1.25, 3.85] | 0.334 / 0.453 / 0.609 | 0.528 / 0.648 / 0.761 |

Raising the temper from 0.25 to 0.40 moves the death median by **0.002** and the case median by
**0.001**; even dropping the discount entirely moves the death median only 0.649 → 0.642. The
**case** likelihood is again the lever that matters: ×3.04 if the WHO statement is taken alone
against ×2.11 if the refreshed epiforecasts infection estimate is.

### 3g. Deterministic death arithmetic (medians)

```
(1 − f)·ρ_etc = 0.340 × 0.950 = 0.323000
f·ρ_out       = 0.660 × 0.635 = 0.419100
sum                            = 0.742100
× resid 0.915                  = 0.679022
× pre_D 0.981                  = 0.666120      →  ρ_D(det) = 0.6661, factor 1.50
```

---

## 4. Signal by signal — CASES (ρ_C)

### 4a. Observed vs expected CFR (the dominant case signal)

Crude confirmed CFR at the anchor = **0.4858**. Nishiura deconvolution on the
confirmation-dated incidence (script output, independently reproduced with `scipy.stats.gamma`
to ≤ 6×10⁻¹⁶):

| delay (mean, sd) | `u_T` | `CFR_adj` |
|---|---|---|
| 3 d, 2.5 | 0.9755 | 0.4980 |
| 4 d, 3.0 | 0.9689 | 0.5014 |
| **5 d, 4.0 (central)** | **0.9620** | **0.5051** |
| 6 d, 4.5 | 0.9551 | 0.5087 |
| 8 d, 6.0 | 0.9413 | 0.5161 |
| 10 d, 7.0 | 0.9276 | 0.5238 |

`CFR_adj` prior: **0.5051, 90% [0.4980, 0.5238]** (0.5019 last week; `u_T` 0.9600 → 0.9620). The
correction is deliberately *upward* — it removes from the denominator the deaths that have not
yet happened among recently confirmed cases, so that **delay is not counted as underreporting**.
The delay-adjusted CFR of 0.505 sits well below the resolved-case CFR of 0.645, as it must, and
close to the epiforecasts CFR posterior of **0.46–0.52 (30% CrI)** computed on the same series by
a different method.

**`c_true` — true eventual CFR among all symptomatic BDBV cases: 0.365, 90% [0.265, 0.500]**
**[CHANGE vs 10-20: none — median and both bounds held for the fourth round running]**.

The median sits above the two ascertainment-adjusted BDBV anchors (0.314 pre-intervention, 0.251
post-intervention) and above the pooled 0.328, because 2026 DRC access is far worse than 2007
Uganda's; it sits below the crude historical upper ranges, which are themselves
ascertainment-inflated.

*Internal anchor — refreshed this round, and essentially unchanged once lag is removed.* WHO's
key figures for **19 October 2026** put the best-ascertained subgroup, health-care workers, at
**301 infections and 48 deaths = 15.9%**, against 245 and 47 (19.2%) on 4 October
(`context_summary.json` idx 1). Infections grew **22.9%** in 15 days while deaths grew **2.1%**,
so the fall is **outcome-resolution lag**, not a severity change: measuring the 48 deaths against
the 245 infections of 15 days earlier gives **19.6%**, essentially unchanged. Health workers also
get the earliest care, so the subgroup CFR is a **lower bound** on the population true CFR —
which the lower tail of 0.265 carries.

*New upper-side constraint from within the outbreak.* The Research Square preprint of 22 Oct 2026
reports **Ituri's confirmed case fatality at 42.7%** against North Kivu's 67.0%, and states that
case-ascertainment explanations are fully consistent with the gap. The **better-ascertained**
province's own confirmed CFR of 0.427 is therefore an upper bound on what a well-ascertained
confirmed CFR looks like here, and `c_true` — a CFR among *all* symptomatic cases, including the
mild ones that province also misses — must sit **below** it. The carried median of 0.365 does.
This is the first genuinely new upper-side constraint in four rounds, and it is the reason the
upper bound of 0.500 is now visibly conservative rather than merely wide.

*Care-seeking evidence from inside the outbreak continues to accumulate, and all of it says the
confirmed series is severity-enriched rather than measuring the disease:*

* the **WHO AFRO infodemic feature of 26 Oct 2026** (Bunia dateline, `effectiveness_summary.json`
  idx 117) documents a mother who self-medicated her child for suspected malaria and then
  consulted a traditional healer after hearing that treatment centres give lethal injections, the
  child dying 48 hours after finally reaching a facility;
* the **IRC perception survey of 21 Oct** finds **85% of 80 respondents** saying mistrust of
  responders would keep them from seeking care, and about half saying trust has eroded since the
  outbreak began (`acceptance_summary.json` idx 146 — purposive sample of 80, explicitly not
  statistically representative);
* a Beni field account of 22 Oct describes families keeping sick relatives at home and
  self-medicating;
* INSP records village committees identifying **five hidden patients at Bakanja (Wamba) on
  23 Oct** — symptomatic people withheld from the response who reached care only through
  community structures;
* the **Nizi (Djugu, Ituri) study** released 15 Oct remains the clearest statement: most patients
  first suspect malaria or poisoning, self-medicate or consult a traditional healer, and reach
  care only when the condition is irreversible.

The ratio `CFR_adj / c_true` = 0.5051 / 0.365 = **1.384** is the severity enrichment of the
confirmed case series, and it is what makes the case gap larger than the death gap: the missing
block is predominantly **mild-to-moderate illness that recovers without ever being swabbed**.
Bundibugyo presents more mildly than Zaire ebolavirus and bleeding is uncommon, so a large share
of true cases is clinically indistinguishable from malaria or other febrile illness at first
contact — which is precisely what the Nizi study and the WHO AFRO feature document.

### 4b. Coherence identity

```
ρ_C = (c_true / CFR_adj) · ρ_D · (pre_C / pre_D)
    = (0.365 / 0.505061) × 0.666120 × (0.986 / 0.981)
    = 0.722684 × 0.666120 × 1.005097
    = 0.48378                                   →  ρ_C(det) = 0.4838, factor 2.07
```

### 4c. External detection likelihood on the case factor 1/ρ_C

**Prior: split-lognormal on the factor, median 2.65, 90% [1.60, 4.70]**
**[CHANGE vs 10-20: median shaded 2.70 → 2.65; lower bound widened 1.65 → 1.60]**.

| Statement | Multiplier | Staleness at this anchor |
|---|---|---|
| **WHO Secretariat, second IHR (2005) Emergency Committee meeting report** — "Triangulation across multiple methods and data sources further estimated that the true size of the epidemic is **3 to 4 times larger** than reflected by surveillance data" (<https://www.who.int/news/item/28-08-2026-second-meeting-of-the-ihr-emergency-committee-on-the-epidemic-of-ebola-bundibugyo-virus-disease-in-the-democratic-republic-of-the-congo---meeting-report>; in repo at `flexible_summary.json`) | 3–4× | indicators to 12 Aug — **73 days** |
| **Africa CDC**, AP copy via ABC News, 2 Sep — "the true number of cases may be **three times** the recorded figure" | 3× | **53 days** |
| **Africa CDC's Yap Boum**, AP via The Canadian Press, 21 Aug — **30–40% of cases detected** | 2.5–3.3× | **65 days** |
| **epiforecasts BVDOutbreakSize, REFRESHED** — cumulative *infections* 19,852–23,821 (30% CrI) against 9,704 confirmed at the 20 Oct cut-off, "roughly **1.5–3.4×**", central ≈ **2.25** | ≈2.25 on **infections** | **4 days** |
| **IDM / Gates Foundation preprint, 5 Oct 2026** — PCR access probability **0.60** in laboratory-served zones against **0.29** in unserved | ≈1.7–2.0× on infections | **19 days**, anchored on epiforecasts |
| **Geographical, 26 Oct 2026** (Olivia Acland) — an **anonymous** doctor suggests counts are understated by 3–4×; the magazine itself flags the claim as unverified (`other_findings_summary.json` idx 1) | 3–4× | 1 day, but **almost no evidentiary weight** |

WHO **Disease Outbreak News DON622 of 23 Oct 2026** (`flexible_summary.json` idx 7) confirms the
**second** Emergency Committee is still the most recent, so no newer official multiplier exists.

**Why the median is shaded only 0.05.** The one quantitative anchor that refreshed came back at
about **2.25 on infections**. Its denominator is *infections*; true symptomatic cases cannot
exceed infections, so **2.25 is an upper bound on the symptomatic-case multiplier it implies** —
it argues for shading the median down, but by less than the raw number suggests. Every official
statement is a further seven days stale, which argues for width rather than a shift. And the
within-window surveillance signals are genuinely mixed: testing +14.4% at falling positivity
against North Kivu's alert backlog and the composition shift towards the worse-ascertained
province. So: median 2.70 → **2.65**, lower bound 1.65 → **1.60**, upper bound held at 4.70.

Older quantified figures remain context only and do **not** enter: ECDC's modelling overview of
17 Jun 2026 (cumulative *infections* 3.0–10.2× reported cases at a cut-off 133 days before this
anchor) and the Imperial College MRC GIDA report of 18 May 2026 (400–800 true cases against 336
*suspected* reported, a different denominator at the very start of the outbreak).

### 4d. Other case signals, direction and rough magnitude

| Signal | Direction on ρ_C | Rough magnitude at this anchor | Source |
|---|---|---|---|
| Elevated apparent CFR (0.505 adjusted vs 0.365 true) | ↓ | the dominant term: ×1.384 gap | §4a |
| Care-seeking and symptom misattribution, documented repeatedly in-outbreak | ↓ | Nizi study (15 Oct); WHO AFRO Bunia feature (26 Oct); Beni field account (22 Oct); five hidden patients at Bakanja (23 Oct) | §4a |
| Mistrust as a stated barrier to care | ↓ | IRC, 21 Oct: **85% of 80** say mistrust would stop them seeking care; burials the top flashpoint (45%) | `acceptance_summary.json` idx 146 |
| Detection outside known contact chains | ↓ | **>70% of new cases outside known contact lists**; only **23% of expected contacts** ever traced | Africa CDC (Kaseya) via AP/NY1, 6–7 Oct 2026 |
| Validated suspects investigated but never referred | ↓ | **44.7–63.7% referred**, mean 54.9% — improving but still roughly half; Bas-Uélé transferred **none** on every day of the window | `context_summary.json` idx 215 |
| Validated suspects never investigated | ↓ (worse) | **232 in six days** against ~79 in the previous eight; 85 of 100 on 23 Oct in North Kivu | `context_summary.json` idx 215 |
| Alert cascade failure at the window end | ↓ (new) | verification **84.2%** on 23 Oct; NK 626 unverified of 2,074, 972 rolled over | `context_summary.json` idx 209 |
| Surveillance actually suspended by strike | ↓ (new, measured) | Nia-Nia (Mambasa) open-ended strike from 23 Oct suspending surveillance, RCCE and IPC | `effectiveness_summary.json` idx 112 |
| Composition shift to the worse-ascertained province | ↓ | NK 44.3% of new confirmations on 24 Oct at provincial CFR 56.1%; NK–Ituri CFR gap 24.4 pts | `spread_summary.json` row 0; Research Square 22 Oct |
| Validated alerts never tested | ↓ | 72% tested against a >90% target (21 Aug) — not contradicted, not improved on | US CDC MMWR mm7535e1 |
| Violence and denial suppressing presentation | ↓ | nurse killed at Bafwasende 24–25 Oct; relay's house burnt 22 Oct; decontamination teams assaulted | `npi_summary.json`, `acceptance_summary.json` |
| **Contact follow-up recovered; epicentre collapse ended** | ↑ | national 78.9% → **84.5%**; Ituri 69.9% → 86–94%; Bunia out of the critical list | `context_summary.json` idx 18 |
| **Testing up at falling positivity** | ↑ | 446 → **510.5** samples/day (+14.4%); positivity 16.1% → **13.8%** | `spread_summary.json` row 0 |
| **Suspect pool and isolation up** | ↑ | suspects in isolation 914 → **1,053/day (+15.1%)**; validated suspects 499 → 521; alerts 3,224 → 3,703; WHO +26.1% week on week | series + `context_summary.json` idx 209 |
| **Referral improved for the first time in a month** | ↑ | 47.0% → **54.9%** | `context_summary.json` idx 215 |
| Isolation capacity | ○ | Musienene receiving; Bulongo opposition lifted 22 Oct — against NK suspect beds 90–98% saturated and Nord-Ubangi with none at all | `npi_summary.json` idx 74 |

### 4e. Signals the permitted evidence does **not** let me assess

* **No serosurvey of BDBV in the affected provinces**, so the asymptomatic fraction — and
  therefore the exact conversion between an infection-based denominator (epiforecasts, IDM) and
  the symptomatic-case denominator used here — is unmeasurable. The medRxiv preprint of
  **19 Oct 2026** makes this *harder*, not easier: in Mbandaka (Équateur), a DRC province with no
  documented BDBV outbreak, **31.1% of 698 baseline samples were BDBV-GP seroreactive**, the
  highest single-antigen value measured; with 4.2% BDBV-reactive IgG in Guinean hunting
  communities (Nature Communications, 8 Oct 2026, doi 10.1038/s41467-026-77653-3) as a second
  background anchor. This is the main reason the infection-denominator estimates are used to
  *shade and widen* rather than to set a level.
* **No capture–recapture on this outbreak's own line lists** — the repo carries no second,
  independent case list that could be matched. The external capture–recapture papers are priors
  on mechanism, not measurements of this outbreak.
* **No published probable-case or probable-death count for DRC**, so the confirmed-to-total ratio
  cannot be measured directly here (the 0.956 from 2018–2020 is only a scale anchor).
* **No onset-dated line list.** The series is confirmation-dated, so the deconvolution corrects a
  report→death delay while the estimand is defined by onset (cases) and date of death (deaths).
* **No independent all-cause excess-mortality estimate** for the affected health zones.
* **No national post-mortem swab coverage.** WHO SR 23 refreshed burial *completion* (95% by
  19 Oct) but not the swab rate, and the completion figure contradicts the provincial record
  (§1b), so the quantity `ρ_out` actually needs is still measured only in two provinces.
* **The never-alerted stage remains unmeasured**, and its one proxy is contaminated by an
  apparent carried-forward block on 23–24 Oct (§1b, §3c).
* **The Nia-Nia strike's magnitude is unquantified.** It is known to have suspended surveillance
  in one health zone from 23 October; no source states how many alerts or suspects that
  represents, so it enters through `resid`'s lower tail rather than as a point adjustment.
* **Genomic coverage cannot stand in for ascertainment**; sequencing measures laboratory
  throughput, not case capture.

---

## 5. Combination, results, and what the CSV values are

Monte Carlo, 300,000 draws, seed 20261027, ESS 269,163.

| | deterministic median | MC, both likelihoods **off** | MC, case likelihood only | **MC posterior (used)** |
|---|---|---|---|---|
| ρ_C | 0.4838 (×2.07) | 0.4755 (×2.10) | 0.4562 (×2.19) | **0.4532 (×2.21)** |
| ρ_D | 0.6661 (×1.50) | 0.6611 (×1.51) | 0.6544 (×1.53) | **0.6493 (×1.54)** |

Posterior quantiles (before the 3-dp rounding the CSV carries):

* ρ_C: 5% 0.3347 · 25% 0.4020 · **50% 0.4532** · 75% 0.5118 · 95% 0.6095
* ρ_D: 5% 0.5285 · 25% 0.6000 · **50% 0.6493** · 75% 0.6969 · 95% 0.7621

**How the CSV rows are produced** (`rows_for()` in the model script). `reporting_rate` is the
posterior quantile vector **rounded to 3 dp first**; the other two quantities are then derived
from those *rounded* values, so the three are exactly the same distribution under the monotone
transforms. Both transforms are **decreasing**, so the tails swap:

```
reporting_rate[loX]        = the (50 − X/2)th percentile of ρ
underreporting_rate[loX]   = 1 − reporting_rate[hiX]
underreporting_factor[loX] = 1 / reporting_rate[hiX]
```

Worked example, **cases**: `reporting_rate` lo90 = 0.335 and hi90 = 0.610 ⇒ `underreporting_rate`
hi90 = 1 − 0.335 = **0.665** and lo90 = 1 − 0.610 = **0.390**; `underreporting_factor`
hi90 = 1/0.335 = 2.9851 → **2.99** and lo90 = 1/0.610 = 1.6393 → **1.64**. Median:
1 − 0.453 = **0.547** and 1/0.453 = 2.2075 → **2.21**.
**Deaths**: median 1 − 0.649 = **0.351** and 1/0.649 = 1.5408 → **1.54**; lo90 0.528 ⇒ factor
hi90 = 1/0.528 = 1.8939 → **1.89**; hi90 0.762 ⇒ factor lo90 = 1/0.762 = 1.3123 → **1.31**.

Every one of these hand calculations was checked against the emitted file.

### 5a. Coherence and closure checks (printed by the script)

* **Implied true CFR** = `CFR_adj · ρ_C/ρ_D` = 0.5051 × 0.4532 / 0.6493 = **0.3525**, inside the
  pooled BDBV benchmark 0.258–0.402, inside the wide historical range 0.25–0.51, and below
  Ituri's 0.427 as §4a requires. ✔
* **Closure on the death decomposition.** The posterior ρ_D implies
  `(1−f)ρ_etc + f·ρ_out` = 0.6493 / (0.915 × 0.981) = **0.7234**; at f = 0.660 and
  ρ_etc = 0.950 that is ρ_out = **0.607**, i.e. the joint posterior sits a little below the
  ρ_out prior median of 0.635 and comfortably inside its 90% interval [0.450, 0.790]. ✔
* **Internal-consistency inversion.** `[g/(1−g)]·[(1−f)/f]·ρ_etc` = **0.771**, above the ρ_out
  prior median of 0.635 and inside its interval — the prior remains on the conservative side of
  what the cumulative split alone would imply. ✔
* **Against the independent nowcast.** Scaling epiforecasts' cumulative-infection 30% CrI
  (19,852–23,821 at 9,704 confirmed on 20 Oct) to this anchor's 9,964 confirmed gives
  **20,384 – 24,459** implied true cases; the implied corrected case total here, **21,985**,
  sits inside it. ✔ Their implied death reporting rate (≈0.44, envelope ≈0.24–0.83) contains
  this run's 0.649 but not the other way round — the known and stated disagreement. ✗/○

### 5b. Implied corrected totals — **context only, not the deliverable**

The deliverable is rates and factors. For interpretation only, at the anchor:

* **cases:** 9,964 / 0.4532 ≈ **21,985** true symptomatic cases (90% ≈ 16,348 – 29,770)
* **deaths:** 4,841 / 0.6493 ≈ **7,455** true deaths (90% ≈ 6,352 – 9,160)
* ratio of those medians = 7,455 / 21,985 = 0.339, consistent with the 0.353 implied true CFR
  (the small difference is the usual median-of-ratio vs ratio-of-median gap plus `pre_C/pre_D`).

### 5c. Sensitivity (deterministic medians, external likelihoods off)

| Scenario | ρ_C (factor) | ρ_D (factor) |
|---|---|---|
| **BASE** | 0.484 (×2.07) | 0.666 (×1.50) |
| `c_true` 0.159 (WHO 19 Oct health-worker crude, lag-confounded) | 0.211 (×4.74) | 0.666 (×1.50) |
| `c_true` 0.196 (health-worker deaths vs the infections of 15 d earlier) | 0.260 (×3.85) | 0.666 (×1.50) |
| `c_true` 0.251 (EID 2007 post-intervention adjusted) | 0.333 (×3.01) | 0.666 (×1.50) |
| `c_true` 0.314 (EID 2007 pre-intervention adjusted) | 0.416 (×2.40) | 0.666 (×1.50) |
| `c_true` 0.328 (pooled BDBV meta-analysis) | 0.435 (×2.30) | 0.666 (×1.50) |
| `c_true` 0.427 (Ituri confirmed CFR, best-ascertained province) | 0.566 (×1.77) | 0.666 (×1.50) |
| `c_true` 0.460 (IDM preprint infection fatality ratio) | 0.610 (×1.64) | 0.666 (×1.50) |
| `c_true` 0.490 (epiforecasts structural CFR, 23 Oct release) | 0.650 (×1.54) | 0.666 (×1.50) |
| `CFR_adj` at 3 d delay / at 10 d delay | 0.491 / 0.467 | 0.666 (×1.50) |
| `f` 0.570 / 0.748 | 0.502 / 0.466 | 0.692 (×1.45) / 0.641 (×1.56) |
| `ρ_out` 0.450 (widened floor) | 0.404 (×2.47) | 0.557 (×1.80) |
| `ρ_out` 0.544 (NK swab per **expected** death, backlog as loss) | 0.445 (×2.25) | 0.612 (×1.63) |
| `ρ_out` 0.559 (Mongbwalu record review) | 0.451 (×2.22) | 0.621 (×1.61) |
| `ρ_out` 0.645 (last round's prior median) | 0.488 (×2.05) | 0.672 (×1.49) |
| `ρ_out` 0.668 (measured Ituri swab/alert 19–24 Oct) | 0.498 (×2.01) | 0.686 (×1.46) |
| `ρ_out` 0.771 (Ituri swab per **body reached**) | 0.542 (×1.84) | 0.747 (×1.34) |
| `ρ_out` 0.799 (two-province pooled swab/alert) | 0.554 (×1.80) | 0.763 (×1.31) |
| `ρ_out` 0.948 (North Kivu swab per new alert) | 0.619 (×1.62) | 0.852 (×1.17) |
| `ρ_out` 0.950 (WHO SR 23 national burial **completion**) | 0.619 (×1.61) | 0.853 (×1.17) |
| `resid` = 1 (no residual reporting loss) | 0.529 (×1.89) | 0.728 (×1.37) |
| `resid` = 0.820 (lower bound: strikes and the alert backlog bite) | 0.434 (×2.31) | 0.597 (×1.68) |
| `resid` = 0.910 (last round's value) | 0.481 (×2.08) | 0.662 (×1.51) |
| no pre-declaration block | 0.491 (×2.04) | 0.679 (×1.47) |
| both external likelihoods dropped (MC medians) | 0.476 (×2.10) | 0.661 (×1.51) |
| case likelihood only (death likelihood off) | 0.456 (×2.19) | 0.654 (×1.53) |

**Single-parameter re-runs of the full posterior** (this round's four parameter moves, one at a
time, seed unchanged) — these say how much of the movement each move is responsible for:

| held at last round's value | ρ_C 5 / 50 / 95% | ρ_D 5 / 50 / 95% |
|---|---|---|
| `ρ_out` 0.645 [0.455, 0.795] | 0.336 / 0.455 / 0.612 | 0.531 / **0.654** / 0.766 |
| `resid` 0.910 [0.815, 0.977] | 0.334 / 0.452 / 0.608 | 0.526 / **0.647** / 0.760 |
| `f` 0.662 [0.575, 0.748] | 0.334 / 0.453 / 0.609 | 0.528 / 0.649 / 0.762 |
| `ρ_etc` 0.953 [0.895, 0.989] | 0.335 / 0.454 / 0.610 | 0.529 / 0.650 / 0.763 |
| **all four held** (this round's `CFR_adj` and likelihoods only) | 0.335 / 0.454 / 0.610 | 0.528 / **0.651** / 0.763 |
| **published** | 0.335 / **0.453** / 0.610 | 0.528 / **0.649** / 0.762 |

The `ρ_out` reversal costs ρ_D **−0.005** and the `resid` rise returns **+0.002**; `f` and
`ρ_etc` are worth ≤0.001 each. All four together move ρ_D by −0.002 and ρ_C by −0.001, which is
why the published factors round to the same values as last week.

---

## 6. Why cases and deaths differ, and by how much

ρ_C = 0.453 against ρ_D = 0.649. In factor terms the case undercount is **1.43× the death
undercount** (2.21 vs 1.54); in rate terms **54.7% of true cases** are never confirmed against
**35.1% of true deaths**. This is not an assumption — it falls out of the coherence identity
from three measured facts.

1. **Severity enrichment of the confirmed case series.** The delay-adjusted CFR among ascertained
   cases (0.505) is **1.384×** the best estimate of the true CFR among all symptomatic cases
   (0.365). Arithmetically, that gap *is* the extra case undercount: a confirmed case series with
   a CFR nearly half again as high as the disease's true CFR is a series that has kept the severe
   cases and lost the mild ones. The mechanism is documented repeatedly inside this outbreak —
   the Nizi study, the WHO AFRO Bunia feature of 26 Oct, the Beni field account, and the five
   hidden patients found at Bakanja.
2. **The two channels have different last-resort capture mechanisms.** A death generates a burial
   alert, a burial-team visit and a post-mortem swab attempt — measured this week at 0.668
   (Ituri, per alert), 0.771 (Ituri, per body reached), 0.948 (North Kivu, per new alert) and
   0.799 pooled. A *survivor* with mild or moderate BDBV illness has no equivalent backstop: if
   they do not present, or present and are not swabbed, nothing else will ever find them — and
   only 44.7–63.7% of *validated* suspects were even referred to a treatment or transit centre on
   any day of this window, while 232 validated suspects were never investigated at all.
3. **The external statements are about cases.** WHO's "3 to 4 times larger", Africa CDC's "three
   times" and Yap Boum's "30–40% detected" all describe *cases*; WHO's own Emergency Committee
   assessment treats **deaths as the more reliable growth indicator "given higher relative
   ascertainment of fatal outcomes"**, which is precisely the asymmetry asserted here.

**The one serious challenge to this asymmetry** remains the epiforecasts fit, which finds
essentially no severity enrichment (CFR posterior 0.46–0.52 against a crude confirmed CFR of
0.486) and therefore near-equal case and death undercounts; the IDM preprint's IFR of 0.46 points
the same way but is anchored on it. It is given weight — it holds the `c_true` upper bound at
0.500, shades the case likelihood, and its temper is **raised** this round now that it is fresh —
but not controlling weight, for the four reasons in §3f. If it is right, the honest reading is
that the **death** figure here is too optimistic, which is why the death 90% interval reaches
down to ρ_D = 0.528 (factor 1.89).

**Interval widths.** The 90% interval is wider for cases (factor 1.64–2.99, a 1.82-fold span)
than for deaths (1.31–1.89, a 1.44-fold span), which is right: the case estimate rests on
`c_true`, a quantity with no direct measurement in this outbreak and a benchmark range of
0.16–0.51, while the death estimate rests on process indicators published daily. Both contain
the main alternative routes in §5c: dropping both external likelihoods (case factor 2.10), the
widened `ρ_out` floor (death factor 1.80), the backlog-as-loss scenario (1.63), the Mongbwalu
record-review value (1.61) and the `resid` lower bound (1.68). Four scenarios sit outside,
deliberately, because they are single-point substitutions rather than plausible national values:
`c_true` at 0.159–0.251 (case factors 4.74–3.01), `c_true` at the structural infection CFRs
(1.64 and 1.54), `ρ_out` at North Kivu's own swab-per-new-alert of 0.948 (death factor 1.17) and
`ρ_out` at WHO's national burial *completion* of 0.95 (1.17), which measures a different thing
and would require no death ever to go unalerted.

---

## 7. Comparison with the previous forecast (2026-10-20)

| | 2026-10-20 run | **this run** | change |
|---|---|---|---|
| anchor | 2026-10-18 — 9,552 / 4,602 | **2026-10-24 — 9,964 / 4,841** | +6 days, +412 cases, +239 deaths |
| cases ρ (factor) | 0.452 (2.21; 90% 1.65–2.99) | **0.453 (2.21; 90% 1.64–2.99)** | flat |
| deaths ρ (factor) | 0.650 (1.54; 90% 1.31–1.90) | **0.649 (1.54; 90% 1.31–1.89)** | flat |
| *structural only* (no external likelihood) | ρ_C 0.480 / ρ_D 0.663 | **ρ_C 0.476 / ρ_D 0.661** | **both deteriorate** |
| crude confirmed CFR | 0.4818 | **0.4858** | +0.0040 |
| `CFR_adj` (central) | 0.5019 | **0.5051** | `u_T` 0.9600 → 0.9620 |
| incident community share of deaths | 64.7% (11–18 Oct) | **60.0% (19–24 Oct)** | lowest of eight windows |
| cumulative community share `g` | 0.6121 | **0.6116** | −0.0005 |
| two-province swab per death alert | 0.815 | **0.799** | Ituri 0.722 → 0.668; NK 1.000 → 0.948 |
| Ituri swab per body reached | 0.804 | **0.771** | fell |
| NK swab per expected death | 0.577 | **0.544** | backlog did not clear |
| NK expected community alerts notified | 62.3% | **61.5%** | flat, but 23–24 Oct block duplicated |
| samples/day, pooled positivity | 446, 16.1% | **510.5, 13.8%** | **+14.4%, −2.3 pts** |
| contact follow-up (national mean) | 78.9% | **84.5%** | **+5.6 pts; Bunia collapse ended** |
| referral of investigated suspects | 47.0% | **54.9%** | **+7.9 pts** |
| investigation of validated suspects | ~98% | **92.6%** (232 uninvestigated) | **worse** |
| alert verification | ~98% | **84.2% on 23 Oct** | **broke at window end** |
| suspects in isolation (series) | 914/day | **1,053/day** | **+15.1%** |
| provinces in the national alert table | 6–8 | **4 on 24 Oct** | worse |
| external evidence | epiforecasts 21 days stale | **re-run 23 Oct, data to 20 Oct** | **refreshed**; WHO SR 23 arrived |
| parameters changed | — | `f` 0.662→0.660 (lo 0.575→0.570); `ρ_etc` 0.953→0.950 (0.895→0.890, 0.989→0.988); `ρ_out` 0.645→**0.635** (lo 0.455→0.450, hi 0.795→0.790); `resid` 0.910→**0.915** (lo 0.815→0.820); `pre_D` 0.980→0.981, `pre_C` 0.985→0.986; case likelihood 2.70[1.65,4.70]→2.65[1.60,4.70]; death likelihood 2.20[1.25,3.85]→2.28[1.21,4.20], temper 0.25→**0.40** | `c_true` unchanged |

**How the previous forecast compared with what has since been observed.** Ascertainment is not
directly observed, so there is no outturn to score the 2026-10-20 numbers against. What can be
checked is whether its *inputs* and its stated judgment calls held up over the following six
days. This round is unusually informative because the previous one named, in §8.5, the single
parameter whose move it was least sure of.

* It **raised `ρ_out` 0.635 → 0.645** on two consecutive weeks of improving swab ratios, and
  **flagged that move as "the most consequential judgment of this round"**, noting it rested on a
  measurement whose North Kivu half (381/381 = 1.000) was "close to definitionally one" and
  stating that about two-thirds of the round's ρ_D improvement came from this one parameter.
  **The caution was correct and the move was wrong.** All five measured ratios fell, and North
  Kivu stopped swabbing every new alert. The rise is **reversed in full** (§3c), and the
  single-parameter re-run (§5c) shows that reversal is worth ρ_D −0.005 — almost exactly the
  magnitude the previous round attributed to it.
* It **refused to chase the weekly community share** (which had been flat around the middle 60s).
  The share then fell to **60.0%**, the lowest of eight windows. The refusal is **maintained**,
  with `f` trimmed by only 0.002 and the lower bound widened instead — but this is now the second
  consecutive piece of evidence pointing down on `f`, and if the next window confirms it the
  offset should be cut harder.
* It **held `resid` at 0.910 and widened the lower bound to 0.815** on the governance shock
  (72 of 97 implementing structures barred), explicitly saying the shock was "not yet visible in
  the surveillance indicators" and would "widen the lower tail rather than move the median".
  Over the following week **no surveillance indicator visibly fell because of it** and INSP
  reassured on the funds mechanism on 20 Oct, so the defensive widening was in this instance
  unnecessary — but a *different* and sharper shock (the Nia-Nia strike) materialised and did
  suspend surveillance, which is why the bound is brought in only to 0.820.
* It **assumed the external evidence base would not refresh.** **Wrong, and helpfully so**: the
  epiforecasts fit was re-run on 23 Oct and WHO SR 23 arrived. The refreshed fit came back at
  about 2.25 on infections, close to the ≈2.2 the stale version implied, so the case likelihood
  moves only 2.70 → 2.65; but the staleness discount on the death likelihood is withdrawn.
* It **held `c_true` at 0.365** on the Nizi care-seeking study. Three further in-outbreak
  care-seeking accounts arrived (WHO AFRO Bunia feature, Beni, Bakanja) and the health-worker
  anchor refreshed to a lag-corrected 19.6%, essentially unchanged. The hold is **vindicated**
  and repeated, and it now has a new upper-side constraint (Ituri's 42.7%) that it did not have.
* Its **scaling check still holds**: the refreshed epiforecasts 30% CrI scaled to this anchor is
  20,384–24,459 implied true cases, and this run's implied corrected total of 21,985 sits inside
  it (last round: 21,147 inside 19,181–23,147).

**What I changed as a result.**
(i) The anchor and every derived quantity move to **2026-10-24**; the closure checks run on all
six transitions, and the only departure from the SitRep narration is N°160's documented
one-unit death and ten-unit case discrepancy, asserted explicitly in the script.
(ii) **`ρ_out` is reversed to 0.635** — the largest single move of the round — because all five
directly measured swab ratios fell and the North Kivu denominator stopped being definitionally
one. The lower bound widens to 0.450 on the clandestine burials and the violence against teams;
the upper comes in to 0.790.
(iii) **`resid` rises to 0.915** on the strongest measured case-finding gains of any round
(contact follow-up +5.6 pts with the epicentre's collapse ended, testing +14.4% at falling
positivity, suspects isolated +15.1%, referral +7.9 pts), held to +0.005 only by the alert
cascade breaking at the window end, 232 uninvestigated suspects, four-province table coverage and
the Nia-Nia strike. The lower bound comes in only to 0.820.
(iv) `f` is trimmed to 0.660 and its lower bound widened to 0.570: the incident share fell to
60.0% and the counted-but-non-compliant subset grew to 29.6%, but the WHO/IRC 86% North Kivu
figure, the shift of weight towards North Kivu and the clandestine burials all push the other way.
(v) `ρ_etc` is trimmed to 0.950 because absconding spread from one province to five, Nord-Ubangi
has no isolation facility at all, and the in-network reconciliation is no longer exact.
(vi) `pre_D` and `pre_C` take the mechanical shrinkage, now actively supported by the refreshed
epiforecasts outbreak-start estimate of 13–20 March, which is *later* than the tMRCA that had
held them.
(vii) The **case likelihood median is shaded 2.70 → 2.65** and its lower bound widened to 1.60,
because the one anchor that refreshed came back at ≈2.25 **on infections** — an upper bound on
the symptomatic-case multiplier — while every official statement is seven days staler.
(viii) The **death-likelihood temper is raised 0.25 → 0.40** because the staleness ground is gone;
the likelihood itself is rebuilt from the new release to 2.28 [1.21, 4.20].
(ix) `c_true` is **unchanged**, with a new upper-side constraint recorded (Ituri's 42.7%).
(x) The output shape is unchanged and matches the contract: the full 19-quantile grid
`lo90…hi90`, DRC only, 6 rows, no `horizon` column, identical header and row ordering to
`forecasts/underreporting/2026-10-20_full.csv`.

---

## 8. Main uncertainties

1. **`c_true` is still the single biggest lever on the case estimate.** Moving it across its
   benchmark range moves the case factor from ×1.54 (at 0.490, the epiforecasts structural CFR)
   to ×4.74 (at 0.159, the health-worker crude) — far wider than the whole 90% interval. There is
   no serosurvey, no onset-dated line list and no ascertainment-adjusted CFR for *this* outbreak.
   The new Ituri constraint (0.427) bounds it from above for the first time, but only loosely.
2. **The two best available estimates of the death channel still disagree by a factor of ~1.5**
   (0.649 here against ≈0.44 from the refreshed epiforecasts), and the disagreement is
   structural, not statistical: it is entirely about whether the unascertained cases are as fatal
   as the ascertained ones. The refresh did **not** resolve it — it reproduced it with fresher
   data. The death interval is widened downward rather than the median moved, and that choice is
   the main place a reader should push back.
3. **`ρ_out`'s reversal is this round's most consequential judgment**, as its rise was last
   round's. It is better supported than the rise was — five of five measured ratios fell, against
   two of two that rose — but the measurements have *death alerts* or *bodies reached* in the
   denominator, so none of them sees the never-alerted stage. Holding `ρ_out` at last round's
   0.645 would publish ρ_D 0.654 (×1.53) instead of 0.649 (×1.54).
4. **The national burial figure and the provincial figures now flatly contradict each other.**
   WHO SR 23 reports 95% burial *completion* nationally by 19 October while Ituri completed 66.3%
   of its alerts over the same window. They measure different things, nothing reconciles them,
   and the choice to let the WHO figure hold the upper tail open rather than move the median is a
   judgment that could be wrong in either direction.
5. **The Nia-Nia strike is a measured suspension of surveillance of unquantified size**, and it
   began on 23 October — one day before the anchor. If it spread or persisted, `resid`'s rise is
   wrong and the next round should move the other way. Last round's governance shock, by
   contrast, has still not visibly bitten.
6. **The alert-generation proxy is contaminated.** North Kivu's 23 and 24 October
   community-engagement blocks are identical line for line, so the "stable at 61.5%" reading may
   rest on five measurements, not six. The one indicator that speaks to the never-alerted stage
   is therefore weaker than its number suggests.
7. **The composition shift towards North Kivu is not modelled explicitly.** North Kivu has the
   higher community-death share (70.3% vs a 60.0% national figure), the worse contact follow-up
   and a confirmed case fatality 24.4 points above Ituri's. Weight is moving towards it. In this
   model that enters only through `f`, `resid` and the external case likelihood, not through a
   province-stratified structure, so if the shift accelerates both metrics here are too
   optimistic.
8. **The community-death share may have genuinely turned.** 76.0 → 68.3 → 61.7 → 62.9 → 70.4 →
   64.4 → 64.7 → 60.0%. `f` is deliberately smoothed across that. The smoothing has been right
   twice; if the next window comes in near 60% again, it will have been wrong here.
9. **Timing-basis mismatch and infections-vs-cases.** The estimand is defined by symptom onset
   (cases) and date of death (deaths); the series is dated by confirmation/report, and the
   Nishiura correction handles the report→death lag but cannot convert a confirmation-dated case
   curve into an onset-dated one. Separately, both model-based external anchors target
   *infections* while this estimand targets *symptomatic cases*, and with 31.1% background
   BDBV-GP seroreactivity measured in an unaffected DRC province the conversion is unknown and a
   serosurvey would be hard to interpret.
10. **The security and acceptance environment deteriorated.** A nurse killed at Bafwasende on
    24–25 October amid a poisoning rumour, a community relay's house burnt down, two
    decontamination teams assaulted or nearly so, two clandestine burials carried out expressly
    to evade the response, and 85% of IRC respondents saying mistrust would stop them seeking
    care. If that continues, both `ρ_out` and `resid` are more likely to fall than to rise.

---

## 9. Self-check

Executed three times: `STEP 5` of the model script, the standalone
`reasoning/code/2026-10-27_underreporting-full_selfcheck.py`, and an independent contract
checker written separately for this round.

All checks **PASS**, 0 failures in all three:

* `reporting_rate` ∈ (0,1] on every row; `underreporting_rate` ∈ [0,1) on every row;
  `underreporting_factor` ≥ 1 on every row.
* Per metric the three quantities are the **same distribution** under the transforms, for the
  median **and every bound**: `underreporting_rate[loX] = 1 − reporting_rate[hiX]` (max deviation
  **1.1×10⁻¹⁶** cases, **5.6×10⁻¹⁷** deaths) and
  `underreporting_factor[loX] = 1 / reporting_rate[hiX]` (max deviation **4.9×10⁻³** cases,
  **5.0×10⁻³** deaths — i.e. exactly the 2-dp rounding the contract specifies), medians map to
  medians. The **upper** end of `reporting_rate` maps to the **lower** end of
  `underreporting_rate` and of the factor, checked explicitly at the 90% ends.
* Ordering `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90` holds on all six rows.
* Exactly **6 rows**; header matches the required contract **exactly** and is byte-identical to
  `forecasts/underreporting/2026-10-20_full.csv`; row ordering is identical to that file; no
  `horizon` or `days_from_anchor` column; `country` = `DRC` on every row; `forecast_date` =
  2026-10-27 and `anchor_date` = 2026-10-24 on every row; rates to 3 dp, factor to 2 dp.
* `anchor_date` re-derived independently from the series in all three checks = **2026-10-24**
  (cases 9,964, deaths 4,841); both cumulative curves monotone and `deaths ≤ cases` on every
  usable row.
* Case/death difference justified from the evidence (§6) and checked numerically
  (ρ_C 0.453 < ρ_D 0.649; case factor 2.21 > death factor 1.54).
* Every current-outbreak figure traces to an in-repo file (§1, §3, §4); every web input is cited
  with a URL or DOI and a date (§2, §3f, §4c). No current-outbreak figure was fetched from the
  web for this round.
* The model script is deterministic at seed 20261027: re-running it over the existing CSV
  reproduces it byte for byte.
* The CFR deconvolution was re-implemented independently against `scipy.stats.gamma` /
  `numpy.interp`; `u_T` and `CFR_adj` agree with the script at all six delay settings to
  ≤ 6×10⁻¹⁶.
