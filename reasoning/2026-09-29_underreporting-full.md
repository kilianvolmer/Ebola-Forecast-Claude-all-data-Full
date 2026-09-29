# Underreporting (ascertainment) nowcast — 2026 Bundibugyo virus disease outbreak, **DR Congo**

**forecast_date:** 2026-09-29 (pipeline runtime contract)
**Information cutoff (issue time):** 2026-09-29T01:00Z — nothing published after this is used
**Country:** DRC only (other countries enter only through the spillover forecast)
**anchor_date:** **2026-09-26**
**Output CSV:** `forecasts/underreporting/2026-09-29_full.csv` — **6 rows** = 2 metrics × 3 quantities
**Code (produces every CSV value):**
`reasoning/2026-09-29_underreporting-full_model.py` — anchor + CFR deconvolution + Monte Carlo +
CSV emission + embedded self-check (this is the script that ran)
`reasoning/2026-09-29_underreporting-full_selfcheck.py` — the same contract checks, standalone
**Intermediates:** `reasoning/2026-09-29_underreporting-full_cfr.json`,
`reasoning/2026-09-29_underreporting-full_diagnostics.json`
**Prior run consulted as a prior, not copied:** `reasoning/2026-09-22_underreporting-full.md` and
`forecasts/underreporting/2026-09-22_full.csv`. Changes are flagged **[CHANGE vs 9-22]**.
No `prior_forecasts/` directory was mounted for this run; the comparison uses the in-repo files.

---

## 0. Headline

| Metric | `reporting_rate` median | 50% | 90% | `underreporting_factor` median (90%) |
|---|---|---|---|---|
| **cases** | **0.432** | 0.386 – 0.484 | 0.326 – 0.568 | **2.31** (1.76 – 3.07) |
| **deaths** | **0.648** | 0.603 – 0.693 | 0.539 – 0.757 | **1.54** (1.32 – 1.86) |

Movement against 2026-09-22: cases **2.37 → 2.31**, deaths **1.55 → 1.54**. Both channels improved
slightly. The death channel improved because WHO independently confirmed the community share of
confirmed deaths falling a third consecutive week (68.0% → **61.3%** for 14–20 Sep) and because
national alert verification recovered from 82.9% to a pooled **92.9%** on the anchor-window days
that publish it, while North Kivu's compliant bed capacity rose 228 → 308 beds and its occupancy
fell from 98.2% to 70.9–81.2%. Against that, the measured two-province post-mortem-swab rate per
death alert **fell** 0.819 → 0.743, contact follow-up fell back to ~81%, isolation within 24 h of
investigation collapsed from 50.4% to 35.0%, and Ituri and Tshopo published no safe-burial data at
all on 25 September. Net: a small improvement, deliberately damped.

### Estimand (exact)

`reporting_rate` ρ = (BDBV events **ever** reported as laboratory-**confirmed**, *including reports
that arrive after the anchor*) ÷ (**true** number of symptomatic BDBV cases by **symptom onset**, or
of deaths among BDBV cases by **date of death**, occurring on or before `anchor_date`, whether or
not ever tested).

This is the **permanent** undercount. Reports still pending are **not** underreporting here —
reporting delay is the separate late-reporting task. `underreporting_rate` = 1 − ρ;
`underreporting_factor` = 1/ρ. There are **no** `+1..+4` horizons and no `horizon` column: this is
a present-state nowcast keyed to `anchor_date`. It is also not a forecast of counts, regime or
spillover.

**Case definition of the target.** "Cases" = symptomatic disease meeting the national case
definition; asymptomatic/paucisymptomatic infection is **excluded** from the denominator (this
matters when comparing with model outputs that target *infections* — see §6). "Reported" = the
**confirmed** count only, which is what the repo series carries, so epi-linked unswabbed
**probable** cases and deaths are part of the *true* total but not of the *reported* total, and
that is a quantified part of the gap.

### Safety boundary

Only population-level surveillance and epidemiological material was used. Where in-repo summaries
or web sources mix safe public-health context with laboratory, diagnostic, clinical-management or
other protocol-like detail, only the high-level epidemiological finding was taken; the operational
portions were not read into this analysis, not summarised and not used.

---

## 1. Anchor, and the counts it rests on (all in-repo)

`anchor_date` = the latest date on or before the cutoff on which the DRC series reports either
cumulative confirmed cases or cumulative confirmed deaths.

| Item | Value | Source |
|---|---|---|
| `anchor_date` | **2026-09-26** | last row of `data/processed/DRC_numerical_data_daily.csv` (129 lines; 2026-05-14 → 2026-09-26) |
| Confirmed cases `C_T` | **8,067** | same row; `data/processed/DRC_numerical_data_daily_metadata.json` → `insp_fallback` records **INSP SitRep N°135**, post `https://insp.cd/sitrep-n135-mve-bdbv-26-09-2026/`, PDF `SitRep_MVEBDB_135_26_09_2026.pdf`, report number 135, date 2026-09-26 |
| Confirmed deaths `D_T` | **3,901** | same |
| Recovered (series) | 1,951 as of **2026-09-22** | the CSV's `national_cumulative_recovered_cases` is blank on 23–26 Sep |
| Recovered (narration, context only) | **2,070** at 2026-09-26 | `data/spread-summaries/spread_summary.json` row 0, SitRep N°135 |

`[CHANGE vs 9-22]` the anchor moves **2026-09-18 → 2026-09-26** (SitRep N°127 → N°135), i.e. eight
further reporting days, +453 confirmed cases and +225 confirmed deaths.

Derived at the anchor (printed by the script):

* crude confirmed CFR = 3,901 / 8,067 = **0.4836** (0.4828 at the previous anchor)
* resolved-case CFR = 3,901 / (3,901 + 2,070) = 3,901 / 5,971 = **0.6533**
* share of confirmed cases with a known outcome = 5,971 / 8,067 = **0.7402** — 2,096 cases (26.0%)
  still have no recorded outcome. Used only as an upper sanity bound on `CFR_adj`, never as an input.

### 1a. Data-quality checks actually run

* The script asserts monotonicity of both cumulative curves and `deaths ≤ cases` on every usable
  row; **all pass**. The only row dropped is **2026-08-05** (both cells blank).
* **Eight independent arithmetic closures.** INSP's narration gives, for each reporting day, the
  community deaths confirmed by post-mortem swab and the deaths in treatment centres. Every day of
  the anchor window closes exactly against the series (script prints `OK` eight times):

| Day | SitRep | community + intra-CTE | day's deaths | cumulative |
|---|---|---|---|---|
| 19 Sep | N°128 | 13 + 10 | 23 | 3,676 + 23 = **3,699** ✔ |
| 20 Sep | N°129 | 22 + 11 | 33 | **3,732** ✔ |
| 21 Sep | N°130 | 14 + 13 | 27 | **3,759** ✔ |
| 22 Sep | N°131 | 13 + 7 | 20 | **3,779** ✔ |
| 23 Sep | N°132 | 11 + 9 | 20 | **3,799** ✔ |
| 24 Sep | N°133 | 23 + 11 | 34 | **3,833** ✔ |
| 25 Sep | N°134 | 10 + 9 | 19 | **3,852** ✔ |
| 26 Sep | N°135 | 34 + 15 | 49 | **3,901** ✔ |

* Recoveries close the same way: 1,951 + 15 + 35 + 32 + 37 = 2,070.
* The anchor sits **66 days** clear of the 22 July harmonisation batch (2,536 → 2,905 cases and
  1,033 → 1,269 deaths in one day) and no comparable batch has appeared since
  (`context_summary.json`, `surveillance_data_quality`).

### 1b. Reconciliation with other sources on matching dates

* **Totals.** WHO external situation report 19 (data as of 20 Sep) gives 7,733 / 3,732, which is
  exactly INSP SitRep N°129 for the same day (`spread_summary.json` row 0). ✔ No disagreement with
  the series once as-of dates are respected. Wire copy continues to present older figures as
  current (`other_findings_summary.json`); that is a lag, not a contradiction.
* **Community-death share.** WHO SR 19 gives **61.3%** for 14–20 Sep; INSP's daily splits give
  **62.9%** for 20–26 Sep. They agree in level and direction. Both are used.
* **Contact follow-up.** INSP's own denominator keeps moving (33,520 → 31,612 → 32,745 → 32,342
  across 20–23 Sep) while the published rate swings 81.4% → 84.5% → 78.3% → 83.4%. Used
  **directionally only**; the instability is carried in `resid`.
* **Two denominators for contact tracing remain unreconciled.** Al Jazeera (25 Sep 2026, via
  `data/web_research/effectiveness_summary.json`, topic "contact tracing coverage") reports that
  the contacts expected from confirmed cases should number roughly **420,000** while only about
  **30,000** are listed (~7%) — a statement about contacts *ever identified*, not about follow-up
  of those listed. Radio Okapi (27 Sep) puts follow-up at 78.3% on data to 22 Sep and Actualité.cd
  (27 Sep) at 79.2% on data to 24 Sep. No outlet reconciles the two. Recorded, not used as a
  numeric input.
* **Mobility data reviewed, not used as an ascertainment input.**
  `data/processed/README_bdbv2026_mobility_data.md` and
  `data/raw/bdbv2026_mobility_data/` were reviewed: the snapshot is frozen
  (`manifest.checked_at` 2026-07-27; OSRM `retrieved_on` 2026-03-17, cross-border 2026-05-18, IDP
  2026-01-31, Flowminder 2026-07-14) and the matrices are static or end in 2025, so nothing in them
  is measured at the anchor. They bear on spread and spillover, not on ascertainment completeness.
  The one mobility-adjacent signal folded in qualitatively is the in-repo note on the **dispersal
  of an Ebola-affected displacement site at Kigonze (Bunia), 20–27 Sep, and the surveillance risk
  it creates** (`flexible_summary.json`, humanitarian domain), which sits inside `resid`.

---

## 2. Method

**(a) CFR deconvolution / severity-based ascertainment**, as implemented in the Epiverse-TRACE
`cfr` R package (`cfr::cfr_static`, `cfr::estimate_ascertainment`;
<https://epiverse-trace.github.io/cfr/reference/estimate_ascertainment.html> — its Details section
states that *"the ascertainment estimate is calculated as the ratio of the baseline severity
estimate, which is assumed to be the 'true' disease severity, and the delay-adjusted severity
estimate"*, i.e. ascertainment = CFR_baseline / CFR_adj; verified against source in the 2026-09-22
run and carried forward), using the delay correction of **Nishiura H, Klinkenberg D, Roberts M,
Heesterbeek JAP, "Early Epidemiological Assessment of the Virulence of Emerging Infectious
Diseases: A Case Study of an Influenza Pandemic", PLoS ONE 2009;4(8):e6852**
(<https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0006852>):

```
u_T     = Σ_i c_i · F(T − i) / Σ_i c_i        F = CDF of the report→death delay
CFR_adj = D_T / (C_T · u_T)
```

`u_T < 1` strips out of the denominator the deaths among *recently reported* cases that **have not
yet occurred or not yet been reported**, so that **delay is not read as underreporting** — this is
the mechanism the task asks for.

That standard inversion implicitly assumes deaths are perfectly ascertained. Here it is generalised
through the **coherence identity**, which keeps the two metrics tied together instead of set
independently:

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
  under-ascertainment ≈15% (2.7–31.7%). Recorded in repo at `flexible_summary.json`.
* **Pooled historical BDBV CFR 32.8% (95% CI 25.8–40.2)** — Izudi J, Bajunirwe F, "Case fatality
  rate for Ebola disease, 1976–2022: A meta-analysis of global data", J Infect Public Health
  2024;17(1):25–34, carried in repo via the EClinicalMedicine BDBV evidence map of 3 Sep 2026.
* Wider ranges retained for the tails: **25–51%** (Boatemaa, Osei & Forkuo, PRISMA-ScR scoping
  review, *BMC Infect Dis*, 9 Jul 2026), **US CDC MMWR 25–50%** (11 Jun 2026) and **32–55%**
  (10 Sep 2026).
* **Confirmed-vs-total scale, context only:** ECDC CDTR week 33 (14 Aug 2026) records the 2018–2020
  North Kivu/Ituri outbreak as 3,470 cases = 3,317 confirmed + 153 probable, i.e. confirmed/total
  = **0.956** in a far better-ascertained Ebola response.

**(e) Prior elicitation.** Every judgment call is a named parameter in the script, elicited as
(median, 5th, 95th) with **asymmetric** intervals and sampled as a **two-piece ("split") normal** on
the logit scale (bounded quantities) or log scale (positive quantities), so the median and *both*
stated bounds are reproduced exactly.

**(f) Monte Carlo.** 300,000 joint draws over all inputs, pure standard library, seed 20260929.
The external stated-detection statements enter as an **importance-weighting likelihood** on the
**case factor** 1/ρ_C. Because ρ_C and ρ_D are tied by the coherence identity, conditioning on a
statement about cases updates the **joint** distribution, so **the same weights are applied when
marginalising both metrics** — applying them to ρ_C alone would silently assume `c_true` and
`CFR_adj` absorb the entire update and would leave the pair incoherent. Effective sample size
**236,935 of 300,000**.

---

## 3. Signal by signal — DEATHS (ρ_D)

`ρ_D = [(1 − f)·ρ_etc + f·ρ_out] · resid · pre_D`

### 3a. `f` — true share of deaths occurring **outside** the designated ETC/transit network

**Prior: median 0.665, 90% [0.580, 0.750]** — unchanged **[no change vs 9-22]**.

| Evidence at the anchor | Value | Source |
|---|---|---|
| INSP daily community/intra-CTE split, 20–26 Sep | 22/33, 14/27, 13/20, 11/20, 23/34, 10/19, 34/49 → **127/202 = 62.87%** | `spread_summary.json` row 0, SitRep N°129–135 |
| Same, 19–26 Sep window | 140/225 = 62.22% | same |
| Previous windows | 13–18 Sep **61.7%**; 7–12 Sep **68.3%**; 31 Aug–5 Sep **76.0%** | 2026-09-22 run + `spread_summary.json` |
| WHO external SR 19, 14–20 Sep (independent) | community deaths 193 → **136** (−29.5%), treatment-facility deaths 91 → **86** (−5.5%), community share **68.0% → 61.3%** | `context_summary.json` |

**Cumulative community-equivalent share `g`** (the quantity the model actually needs): carry the
2026-09-22 run's g = 0.6014 at 3,475 deaths forward through the 124 community deaths of 13–18 Sep
and the 140 of 19–26 Sep:

```
g = (0.6014 × 3,475 + 124 + 140) / 3,901 = (2,089.87 + 264) / 3,901 = 2,353.87 / 3,901 = 0.6034
```

(0.6022 last week — essentially flat.) Africa CDC's Emergency Consultative Group (16 Sep) states
community deaths "remain around 60% of reported deaths", matching `g` almost exactly.

**Why the median sits above `g`.** `g` is what is *observed among confirmed deaths*. Because
ρ_out < ρ_etc, the deaths that are missed are disproportionately the outside ones, so the observed
share is a **lower bound** on the true share `f`. The offset used, 0.665 − 0.603 ≈ +0.062, is the
same as last week's.

**Two counter-mechanisms now roughly cancel, which is why the median does not move.**

* *Pushing `f` down:* the "known hospitalised patient who dies outside a standards-compliant CTE
  still scores as a community death" inflation eased sharply. North Kivu had **250 of 369**
  hospitalised patients in compliant structures on 23 Sep (32.3% outside) and **271 of 351** on
  25 Sep (22.8% outside), against **42.9% outside on 18 Sep**, after Matanda (Katwa) opened and
  ITAV Butembo was handed over on 21 Sep, raising provincial compliant capacity **228 → 308 beds**.
  These are deaths of *known, admitted* patients — counted, not missed.
* *Pushing `f` up:* WHO reports that only **1,284 of 3,667** investigated validated suspects
  (**35.0%**) were isolated/transferred within 24 h during 14–20 Sep, **down from 50.4%**, which
  leaves more infected people to die outside the network. INSP's daily transfer shares corroborate:
  40.6% (20 Sep), 59.7% (21), 45.7% (22), 48.2% (23), 60.3% (24).

### 3b. `ρ_etc` — capture of deaths **inside** the treatment/transit network

**Prior: median 0.957, 90% [0.900, 0.991]** **[CHANGE vs 9-22: 0.955 → 0.957]**.

Deaths inside the network are counted patient by patient and reconciled daily; bed occupancy,
admissions and exits are published every day. The anchor week eased materially:

* national occupancy **59.1%** on 20 Sep (821 patients / 1,535 active beds across 49 treatment
  centres and units, WHO);
* North Kivu 91.2% (20 Sep) → 66.2% (21 Sep, Matanda opens) → 90.9% (22) → 81.2% (23) → 70.9%
  (25), against **98.2% at the previous anchor and 150.0% a fortnight before**;
* Ituri 37.9–43.5%, Haut-Uélé 32.6–50.0%, Tshopo 35.5–54.8%.

Residual loss keeping the median below 1: **Bas-Uélé still has no standards-compliant treatment or
transit centre and no ambulance** on every day of the anchor week (patients held in non-compliant
transit centres); continuing abscondments (people leaving suspected-case management structures at
Mutwanga; a validated live suspect escaped before transfer at the Poipo point of control, Mongbwalu,
on 24 Sep; transfer refusals at Foner Mambasa on 21 Sep and Mabakese on 26 Sep); no bed available at
Butembo or Katwa throughout. Note the mechanism: **over-saturation raises `f`, it does not lower
`ρ_etc`** — a death of a known patient in a non-compliant structure is still counted.

### 3c. `ρ_out` — capture of deaths **outside** the network (death alert → post-mortem swab → confirmation)

**Prior: median 0.635, 90% [0.480, 0.790]** — unchanged **[no change vs 9-22]**, because the direct
measure fell while the consistency inversion and North Kivu's late-week performance rose.

| Route | Arithmetic | Value |
|---|---|---|
| (a) Ituri swabs per safe-burial death alert, 20–24 Sep | 52/78, 68/94, 71/104, 66/91, 52/72 → (52+68+71+66+52)/(78+94+104+91+72) = 309/439 | **0.704** |
| (a′) North Kivu, 23/25/26 Sep | 55/77, 50/54, 39/40 → 144/171 | **0.842** |
| (a″) two-province pooled | 453/610 | **0.743** (0.819 the previous week) |
| (b) WHO SR 19 safe-burial coverage, 14–20 Sep | 1,176 safe and dignified burials following 1,359 death alerts | **0.865**, but 176 death alerts produced no safe burial at all, and Fataki's failure rate was **53.7%** |
| (c) cumulative internal-consistency inversion | ρ_out/ρ_etc = [g/(1−g)]·[(1−f)/f] = (0.6034/0.3966)·(0.335/0.665) = 1.5214 × 0.5038 = 0.7665 → ρ_out = 0.7665 × 0.957 | **0.733** |
| (d) floor — the outbreak's own retrospective record review (Mongbwalu) | 57 notified of 102 true deaths | **0.559** |

**The (a) ratios all have death alerts in the denominator, so they bound capture *given an alert*.**
The never-alerted stage is the larger and less measurable loss, and it did not improve: North Kivu
notified 1,464 of 2,700 expected community alerts (54.2%) in the previous window and no better
figure has appeared; INSP repeatedly lists an **insufficiency of transport for the burial and
infection-prevention teams of the Kilo, Nia-Nia, Mandima and Fataki health zones, "where bodies
were consequently left unswabbed for want of inputs and of teams"** (22, 23, 24 Sep); swab failures
from community resistance at **Katwa** (26 Sep, "strong community resistance") and at **Beni**
(25 Sep, four failures after the Katula cemetery incident of the previous day); bodies intercepted
at points of control not swabbed at all (**0 of 2** in Ituri on 24 Sep; **0 of 1** on 26 Sep, a body
arriving from Uganda at Dele). **Ituri and Tshopo published no safe-burial or infection-prevention
data at all on 25 Sep**, and the anchor day's narration (26 Sep) again carries no Ituri burial
figures — a reporting hole in the epicentre across the last two days before the anchor.

External benchmark on the same measurement (Dalziel et al. 2018): 0.27–0.68 early, ≥0.83 by
~6 months. At four and a half months this outbreak sits between those regimes, which is what
0.635 with a 90% interval of [0.480, 0.790] encodes.

### 3d. `resid` — residual national reporting loss

**Prior: median 0.915, 90% [0.836, 0.979]** **[CHANGE vs 9-22: 0.912 → 0.915]** — a small
improvement, heavily damped.

*Improving:*

* **National alert verification recovered.** INSP daily rates on the anchor-window days that
  publish them: 2,132/2,399 (**88.9%**, 19 Sep), 2,687/2,806 (**95.8%**, 22 Sep), 1,892/1,924
  (**98.3%**, 25 Sep), 2,084/2,340 (**89.1%**, 26 Sep) → pooled **8,795/9,469 = 92.9%**, against
  WHO's **82.9%** for 7–13 Sep and 89.4% for 31 Aug–6 Sep.
* WHO records investigation of validated suspected cases rising to **99.5% (3,667/3,687)** for
  14–20 Sep, from 95.6%.

*Deteriorating:*

* **Isolation/transfer within 24 h collapsed to 35.0% from 50.4%**, which WHO itself calls "a
  critical weakness in the alert-management cascade".
* Contact follow-up fell back: **81.4%** on 20 Sep (27,281/33,520; WHO notes the workload rose
  22.4%, from 26,373 to 32,292 contacts/day), 84.5% (21), **78.3%** (22), 83.4% (23), 79.2% (24);
  pooled 20–23 Sep = 106,620/130,219 = **81.9%**. Tshopo at 34.8%; Sud Ubangi 65.5%.
* **Ituri's community-engagement reporting covered only 10 of 28 health zones (35.7%) on 20 Sep and
  9 of 28 (32.1%) on 21 Sep.** Tshopo's point-of-entry reporting completeness fell to 44.4%.
* The block of Ituri treatment-centre deaths still "to be allocated" by health zone persists.
* Funding shortfalls degrading supplies and laboratory capacity (24 Sep, `effectiveness_summary.json`).
* Violence against the response: a fatal clash during an Ebola burial in Beni (24 Sep); a party
  official beaten to death and his house burned in Butembo hours after a radio broadcast urging
  Ebola awareness (27–28 Sep) — after the anchor, but it is the same environment.
* The alert series is still unstable day to day (2,806 alerts on 22 Sep against 1,898 on 21 Sep),
  so all process ratios are noisy.
* INSP's standing footnote since 25 May that **"deaths among confirmed cases are underestimated
  because diagnostic confirmation is late"** still stands.

### 3e. `pre_D` / `pre_C` — the pre-declaration block

**`pre_D` = 0.978 [0.949, 0.994]; `pre_C` = 0.983 [0.958, 0.996]**
**[CHANGE vs 9-22: 0.977 → 0.978 and 0.982 → 0.983 — purely mechanical.]**

Events before the 15 May 2026 declaration that never entered any series. Phylodynamic
back-extrapolation from the in-repo INRB tMRCA (8 Mar 2026) and doubling time (11.7 d) puts the
tMRCA→declaration fraction at ~0.06% of the cumulative total; pushed **up** by Mongbwalu's 45
unnotified community deaths for 1 Apr–14 May (against 4 confirmed deaths nationally on 14 May) and
**down** by the 12 Aug medRxiv back-calculation (~20–38 cases at declaration). The block is fixed in
absolute size, so its *share* shrinks as the cumulative grows: cases ×1.0595 and deaths ×1.0612
since the previous anchor, so last run's shortfalls 1 − 0.977 = 0.0230 and 1 − 0.982 = 0.0180 scale
to **0.0217** and **0.0170**.

### 3f. Deterministic death arithmetic (medians)

```
(1 − f)·ρ_etc = 0.335 × 0.957 = 0.320595
f·ρ_out       = 0.665 × 0.635 = 0.422275
sum                            = 0.742870
× resid 0.915                  = 0.679726
× pre_D 0.978                  = 0.664772      →  ρ_D(det) = 0.6648, factor 1.50
```

---

## 4. Signal by signal — CASES (ρ_C)

### 4a. Observed vs expected CFR (the dominant case signal)

Crude confirmed CFR at the anchor = **0.4836**. Nishiura deconvolution on the confirmation-dated
incidence (script output):

| delay (mean, sd) | `u_T` | `CFR_adj` |
|---|---|---|
| 3 d, 2.5 | 0.9738 | 0.4966 |
| 4 d, 3.0 | 0.9668 | 0.5002 |
| **5 d, 4.0 (central)** | **0.9589** | **0.5043** |
| 6 d, 4.5 | 0.9512 | 0.5084 |
| 8 d, 6.0 | 0.9342 | 0.5176 |
| 10 d, 7.0 | 0.9169 | 0.5274 |

`CFR_adj` prior: **0.5043, 90% [0.4966, 0.5274]**. The correction is deliberately *upward* — it
removes from the denominator the deaths that have not yet happened among recently confirmed cases,
so that **delay is not counted as underreporting**. The delay-adjusted CFR of 0.504 sits well below
the resolved-case CFR of 0.653, as it must.

**`c_true` — true eventual CFR among all symptomatic BDBV cases: 0.365, 90% [0.270, 0.480]**
**[no change vs 9-22]**. No new severity benchmark entered the repo or the web search this week.
The median sits above the two ascertainment-adjusted BDBV anchors (0.314 pre-intervention, 0.251
post-intervention, de Padua & Akhmetzhanov 2026) and above the pooled 0.328 because 2026 DRC access
is far worse than 2007 Uganda's; it sits below the crude historical upper ranges because those are
themselves ascertainment-inflated. Internal check: the **best-ascertained subgroup in this
outbreak**, health-care workers, runs at 47/167 = **28.1%** crude on WHO's consolidated data; health
workers get the earliest care, so 28.1% is a **lower bound** on the population true CFR.

The ratio `CFR_adj / c_true` = 0.5043 / 0.365 = **1.38** is the severity enrichment of the confirmed
case series, and it is what makes the case gap larger than the death gap: the missing block is
predominantly **mild-to-moderate illness that recovers without ever being swabbed**. Bundibugyo
presents more mildly than Zaire ebolavirus and bleeding is uncommon, so a large share of true cases
is clinically indistinguishable from malaria or other febrile illness at first contact.

### 4b. Coherence identity

```
ρ_C = (c_true / CFR_adj) · ρ_D · (pre_C / pre_D)
    = (0.365 / 0.5043) × 0.664772 × (0.983 / 0.978)
    = 0.723775 × 0.664772 × 1.005112
    = 0.48357                                   →  ρ_C(det) = 0.4836, factor 2.07
```

### 4c. External stated-detection likelihood on 1/ρ_C

Three public statements, **none newer than 2 September** and all now ageing:

* **WHO Secretariat, second IHR (2005) Emergency Committee meeting report** (meeting 18 Aug 2026,
  transmitted 28 Aug 2026; indicators to 12 Aug):
  <https://www.who.int/news/item/28-08-2026-second-meeting-of-the-ihr-emergency-committee-on-the-epidemic-of-ebola-bundibugyo-virus-disease-in-the-democratic-republic-of-the-congo---meeting-report>
  — "Triangulation across multiple methods and data sources further estimated that the true size of
  the epidemic is **3 to 4 times larger** than reflected by surveillance data."
* **Africa CDC**, AP copy carried by ABC News, 2 Sep 2026 — "the true number of cases may be
  **three times** the recorded figure" (also Health Policy Watch,
  <https://healthpolicy-watch.news/ebola-outbreak-may-be-three-times-the-official-size/>).
* **Africa CDC's Yap Boum**, AP via The Canadian Press, 21 Aug 2026 — **30–40% of cases detected**,
  i.e. a factor of 2.5–3.3.

A web check on 2026-09-29 found **nothing newer**: the only other quantified ascertainment figures
are earlier and target a different quantity — ECDC's modelling overview of **17 June 2026**
(<https://www.ecdc.europa.eu/en/publications-data/overview-available-modelling-evidence-inform-scale-and-potential-spread>)
reports "cumulative **infections** as of 13 June were between 3.0 and 10.2 times the reported number
of cases (90% credible interval)", which targets *infections* (asymptomatic included) at a data
cut-off 105 days before this anchor; and the Imperial College MRC GIDA report of 18 May 2026
(updated 20 May; <https://www.imperial.ac.uk/mrc-global-infectious-disease-analysis/research-themes/preparedness-and-response-to-emerging-threats/report-ebola-18-05-2026/>)
estimated 400–800 true cases against 336 *suspected* reported at 17 May, a 1.2–2.4× multiplier on a
different denominator at the very start of the outbreak. Neither is the estimand; both are recorded
as context only and neither enters the model.

**Implementation: split-lognormal on the factor, median 3.00, 90% [1.90, 4.75]**
**[CHANGE vs 9-22: [1.95, 4.65] → [1.90, 4.75]]** — widened again for one more week of ageing (WHO's
figure now rests on indicators **45 days** before the anchor), and wider than the union of the
statements because none publishes a method, denominator or credible interval and "size of the
epidemic" may target infections rather than the symptomatic-case estimand.

### 4d. Other case signals, direction and rough magnitude

| Signal | Direction on ρ_C | Rough magnitude | Source |
|---|---|---|---|
| Elevated apparent CFR (0.504 adjusted vs 0.365 true) | ↓ | the dominant term: ×1.38 gap | §4a |
| Detection outside known contact chains | ↓ | up to 80% of new cases arise outside monitored contacts; only ~7% of expected contacts ever listed | `effectiveness_summary.json` (Al Jazeera 25 Sep; CDC via AP 2 Sep) |
| Suspected cases validated but never isolated | ↓ (mild) | 35.0% isolated within 24 h, from 50.4% | WHO SR 19 |
| Care-seeking barriers, denial, traditional healers | ↓ | qualitative; WHO attributes community mortality to missed diagnosis at peripheral facilities, self-medication and care from traditional or religious healers | `context_summary.json`, `acceptance_summary.json` |
| Test positivity still high and rising at the anchor | ↓ (mild) | national 15.5% (22 Sep, 453 samples), 12.6% (24 Sep, 446), 9.1% (25 Sep, 474), **18.5% (26 Sep, 422)** — a high positivity means testing is chasing, not covering, the true caseload | `context_summary.json`; SitRep N°133–135 |
| Laboratory network expansion | ↑ | 2 → **26 active laboratories**, >4,700 samples/day reported capacity (WHO, 20 Sep) | `context_summary.json` |
| Alert verification recovery | ↑ | 82.9% → ~92.9% pooled | §3d |
| Recovered patients discharged in Beni used to encourage early care-seeking | ↑ (small) | qualitative, `acceptance_summary.json` (26 Sep) | — |

### 4e. Signals the permitted evidence does **not** let me assess

* **No serosurvey** of any kind for BDBV in the affected provinces — so the asymptomatic fraction,
  and therefore any infection-based (as opposed to case-based) denominator, is unmeasurable here.
* **No capture–recapture on this outbreak's own line lists** — the repo carries no second,
  independent case list (ETC register vs surveillance register) that could be matched. The external
  capture–recapture papers are priors on mechanism, not measurements of this outbreak.
* **No published probable-case or probable-death count for DRC**, so the confirmed-to-total ratio
  cannot be measured directly here (the 0.956 from 2018–2020 is only a scale anchor).
* **No onset-dated line list.** The series is confirmation-dated, so the deconvolution corrects a
  report→death delay while the estimand is defined by onset (cases) and date of death (deaths).
  This is a genuine residual mismatch, not something the data can resolve.
* **No independent all-cause excess-mortality estimate** for the affected health zones.

---

## 5. Combination, results, and what the CSV values are

Monte Carlo, 300,000 draws, seed 20260929, ESS 236,935.

| | deterministic median | MC, external likelihood **off** | **MC posterior (used)** |
|---|---|---|---|
| ρ_C | 0.4836 (×2.07) | 0.4780 (×2.09) | **0.4325 (×2.31)** |
| ρ_D | 0.6648 (×1.50) | 0.6642 (×1.51) | **0.6479 (×1.54)** |

Posterior quantiles (before the 3-dp rounding that the CSV carries):

* ρ_C: 5% 0.3258 · 25% 0.3857 · **50% 0.4325** · 75% 0.4843 · 95% 0.5682
* ρ_D: 5% 0.5391 · 25% 0.6031 · **50% 0.6479** · 75% 0.6929 · 95% 0.7568

**How the CSV rows are produced** (`rows_for()` in the model script). `reporting_rate` is the
posterior quantile vector **rounded to 3 dp first**; the other two quantities are then derived from
those *rounded* values, so the three are exactly the same distribution under the monotone
transforms. Both transforms are **decreasing**, so the tails swap:

```
reporting_rate[loX]        = the (50 − X/2)th percentile of ρ
underreporting_rate[loX]   = 1 − reporting_rate[hiX]
underreporting_factor[loX] = 1 / reporting_rate[hiX]
```

Worked example, cases: `reporting_rate` lo90 = 0.326 and hi90 = 0.568 ⇒ `underreporting_rate`
hi90 = 1 − 0.326 = 0.674 and lo90 = 1 − 0.568 = 0.432; `underreporting_factor` hi90 = 1/0.326 =
3.067 → **3.07** and lo90 = 1/0.568 = 1.761 → **1.76**. Median: 1 − 0.432 = 0.568 and 1/0.432 =
2.315 → **2.31**. Deaths, median: 1 − 0.648 = 0.352 and 1/0.648 = 1.543 → **1.54**.

### 5a. Coherence and closure checks (printed by the script)

* **Implied true CFR** = `CFR_adj · ρ_C/ρ_D` = 0.5043 × 0.4325 / 0.6479 = **0.3366**, inside the
  pooled BDBV benchmark 0.258–0.402 and inside the wide historical range 0.25–0.51. ✔
* **Closure on the death decomposition.** The posterior ρ_D implies
  `(1−f)ρ_etc + f·ρ_out` = 0.6479 / (0.915 × 0.978) = **0.7240**; at f = 0.665 and ρ_etc = 0.957
  that is ρ_out = **0.607**, i.e. the joint posterior (after the external likelihood) sits a little
  below the ρ_out prior median of 0.635 and comfortably inside its 90% interval [0.480, 0.790]. ✔

### 5b. Implied corrected totals — **context only, not the deliverable**

The deliverable is rates and factors. For interpretation only, at the anchor:

* **cases:** 8,067 / 0.4325 ≈ **18,700** true symptomatic cases (90% ≈ 14,200 – 24,800)
* **deaths:** 3,901 / 0.6479 ≈ **6,000** true deaths (90% ≈ 5,150 – 7,240)
* ratio of those medians = 6,021 / 18,654 = 0.323, consistent with the 0.337 implied true CFR
  (the small difference is the usual median-of-ratio vs ratio-of-median gap plus `pre_C/pre_D`).

### 5c. Sensitivity (deterministic medians, external likelihood off)

| Scenario | ρ_C (factor) | ρ_D (factor) |
|---|---|---|
| **BASE** | 0.484 (×2.07) | 0.665 (×1.50) |
| `c_true` 0.281 (WHO health-worker crude) | 0.372 (×2.69) | 0.665 (×1.50) |
| `c_true` 0.251 (EID 2007 post-intervention adjusted) | 0.333 (×3.01) | 0.665 (×1.50) |
| `c_true` 0.328 (pooled BDBV meta-analysis) | 0.435 (×2.30) | 0.665 (×1.50) |
| `c_true` 0.480 (upper benchmark tail) | 0.636 (×1.57) | 0.665 (×1.50) |
| `CFR_adj` at 3 d delay / at 10 d delay | 0.491 / 0.462 | 0.665 (×1.50) |
| `f` 0.580 / 0.750 | 0.501 / 0.466 | 0.689 (×1.45) / 0.640 (×1.56) |
| `ρ_out` 0.480 (swab floor) | 0.417 (×2.40) | 0.573 (×1.75) |
| `ρ_out` 0.559 (Mongbwalu record review) | 0.451 (×2.22) | 0.620 (×1.61) |
| `ρ_out` 0.704 (measured Ituri swab/alert) | 0.513 (×1.95) | 0.706 (×1.42) |
| `ρ_out` 0.743 (two-province pooled swab/alert) | 0.530 (×1.89) | 0.729 (×1.37) |
| `ρ_out` 0.842 (North Kivu pooled swab/alert) | 0.573 (×1.74) | 0.788 (×1.27) |
| `resid` = 1 (no residual reporting loss) | 0.529 (×1.89) | 0.727 (×1.38) |
| no pre-declaration block | 0.492 (×2.03) | 0.680 (×1.47) |
| external likelihood dropped (MC medians) | 0.478 (×2.09) | 0.664 (×1.51) |

---

## 6. Why cases and deaths differ, and by how much

ρ_C = 0.432 against ρ_D = 0.648. In factor terms the case undercount is **1.50× the death
undercount** (2.31 vs 1.54); in rate terms 56.8% of true cases are never confirmed against 35.2% of
true deaths. This is not an assumption — it falls out of the coherence identity from three measured
facts.

1. **Severity enrichment of the confirmed case series.** The delay-adjusted CFR among ascertained
   cases (0.504) is 1.38× the best estimate of the true CFR among all symptomatic cases (0.365).
   Arithmetically, that gap *is* the extra case undercount: a confirmed case series with a CFR half
   again as high as the disease's true CFR is a series that has kept the severe cases and lost the
   mild ones.
2. **The two channels have different last-resort capture mechanisms.** A death generates a burial
   alert, a burial-team visit and a post-mortem swab attempt — measured at 0.70–0.84 per alert in
   the anchor week, with 86.5% safe-burial coverage nationally. A *survivor* with mild or moderate
   BDBV illness has no equivalent backstop: if they do not present, or present and are not swabbed,
   nothing else will ever find them. Bundibugyo presents more mildly than Zaire ebolavirus, which
   widens that asymmetry.
3. **The external statements are about cases.** WHO's "3 to 4 times larger", Africa CDC's "three
   times" and Yap Boum's "30–40% detected" all describe *cases*; there is no comparable public
   statement that deaths are three-fold undercounted, and WHO's own commentary treats deaths as the
   **more reliable** indicator of epidemic growth precisely because case ascertainment is low.

The death channel nevertheless has a real and large gap of its own — a median of **35.2%** of true
deaths never confirmed — driven almost entirely by the 60%-plus of deaths that occur outside the
treatment network and by the never-alerted stage of the burial pipeline.

**Interval widths.** The 90% interval is wider for cases (factor 1.76–3.07, a 1.74-fold span) than
for deaths (1.32–1.86, a 1.41-fold span), which is right: the case estimate rests on `c_true`, a
quantity with no direct measurement in this outbreak and a benchmark range of 0.25–0.51, while the
death estimate rests on process indicators that are published daily. Neither interval is narrow, and
both are wide enough to contain the alternative routes in §5c: dropping the external likelihood
entirely (case factor 2.09) and the extreme `ρ_out` scenarios (death factor 1.27–1.75) all sit
inside the stated 90% bounds.

---

## 7. Comparison with the previous forecast

| | 2026-09-22 run | **this run** | change |
|---|---|---|---|
| anchor | 2026-09-18 — 7,614 / 3,676 | **2026-09-26 — 8,067 / 3,901** | +8 days, +453 cases, +225 deaths |
| cases ρ (factor) | 0.422 (2.37; 90% 1.81–3.13) | **0.432 (2.31; 90% 1.76–3.07)** | −0.06 on the factor |
| deaths ρ (factor) | 0.644 (1.55; 90% 1.33–1.87) | **0.648 (1.54; 90% 1.32–1.86)** | −0.01 on the factor |
| crude confirmed CFR | 0.4828 | 0.4836 | +0.0008 |
| `CFR_adj` (central) | 0.5098 | **0.5043** | −0.0055 (incidence profile flattened, so `u_T` rose 0.9470 → 0.9589) |
| cumulative community share `g` | 0.6022 | 0.6034 | flat |
| parameters changed | — | `ρ_etc` 0.955→0.957, `resid` 0.912→0.915, `pre_D` 0.977→0.978, `pre_C` 0.982→0.983, external interval [1.95,4.65]→[1.90,4.75] | `f`, `ρ_out`, `c_true` unchanged |

**How the previous forecast compared with what was observed.** Ascertainment is not directly
observed, so there is no outturn to score the 2026-09-22 numbers against. What can be checked is
whether its *inputs* held up over the following eight days, and they largely did:

* it predicated the death improvement on the community share continuing to fall — WHO SR 19
  independently recorded 68.0% → 61.3% for 14–20 Sep, and INSP's daily splits then **plateaued** at
  62.9% for 20–26 Sep rather than continuing down. The prior run's decision to keep `f` well above
  the observed share, rather than chase the fall, was the right call and is repeated;
* it flagged the alert series as unstable and used it directionally only — verification then swung
  78.1% → 88.9% → 95.8% → 98.3% → 89.1%, vindicating the decision to damp it;
* it flagged the 42.9% of North Kivu's hospitalised patients cared for outside compliant CTEs as a
  counter-mechanism that was "easing but still material" — it eased further to 22.8–32.3%;
* its assumption that no newer ascertainment multiplier would appear held: the WHO 3–4× statement
  is now 45 days stale and a web check on 2026-09-29 found nothing newer.

**What I changed as a result.** (i) The anchor and every derived quantity move to 2026-09-26.
(ii) `ρ_etc` and `resid` are nudged up on measured capacity and verification gains, but by less than
those indicators moved, because the referral/isolation collapse (50.4% → 35.0%), the fall in contact
follow-up, the Ituri/Tshopo burial-reporting blackout on 25–26 Sep and the fall in the two-province
swab-per-alert ratio (0.819 → 0.743) all cut the other way. (iii) `ρ_out` is held flat instead of
raised, because its direct measure *fell* even though the consistency inversion rose. (iv) The
external-multiplier interval is widened again for ageing. (v) The output shape follows the **current**
definition, which differs from the 2026-09-22 file: that file had the header
`…,median,lo50,hi50,lo90,hi90` and 12 rows covering DRC **and Uganda**; this run emits the full
19-quantile grid `lo90…hi90` and **DRC only, 6 rows**, per the current task definition.

---

## 8. Main uncertainties

1. **`c_true` is the single biggest lever on the case estimate.** Moving it across its benchmark
   range moves the case factor from ×1.57 (at 0.480) to ×3.01 (at 0.251) — wider than the whole
   90% interval. There is no serosurvey, no onset-dated line list and no ascertainment-adjusted CFR
   for *this* outbreak; the anchors are a 110-case 2007 Ugandan line list and a pooled meta-analysis.
2. **The never-alerted stage of the death pipeline is not directly measured.** Every published
   swab ratio has *death alerts* in the denominator. The one figure that speaks to alert generation
   itself (North Kivu notifying 54.2% of expected community alerts) is now several weeks old.
   `ρ_out` between 0.480 and 0.842 moves the death factor from ×1.75 to ×1.27.
3. **The external 3–4× statement carries a lot of weight and publishes no method.** It moves the
   case median from ×2.09 to ×2.31. It is 45 days stale, gives no denominator or credible interval,
   and may target infections rather than symptomatic cases — hence the deliberately wide
   [1.90, 4.75] interval rather than the narrow [3, 4] the statement literally implies.
4. **The process indicators are noisy.** The alert count moved by close to half its own size on
   consecutive days more than once in September; the contact denominator moved 33,520 → 31,612 →
   32,745 → 32,342 in four days; INSP's own reports carry internal inconsistencies. Any single-day
   ratio is unreliable, which is why everything here is pooled over the window.
5. **Timing-basis mismatch.** The estimand is defined by symptom onset (cases) and date of death
   (deaths); the series is dated by confirmation/report. The Nishiura correction handles the
   report→death lag, but it cannot convert a confirmation-dated case curve into an onset-dated one,
   so a residual boundary effect near the anchor remains.
6. **Ituri's two-day reporting hole.** The epicentre published no safe-burial or
   infection-prevention data on 25 and 26 September, which is precisely the channel `ρ_out`
   measures, so the two most recent days contribute nothing to the strongest direct signal.
7. **The security and acceptance environment is deteriorating at the anchor** (fatal clash at a
   Beni burial 24 Sep; a responder-adjacent killing in Butembo 27–28 Sep; denial persisting in named
   Bunia neighbourhoods; dispersal of the Kigonze displacement site). If that continues, both `ρ_out`
   and `resid` are more likely to fall than rise over the next weeks, so the small improvement
   recorded here should not be extrapolated.

---

## 9. Self-check (executed — see the `STEP 5` block in the model script's output)

All checks **PASS**, 0 failures:

* `reporting_rate` ∈ (0,1] on every row; `underreporting_rate` ∈ [0,1) on every row;
  `underreporting_factor` ≥ 1 on every row.
* Per metric the three quantities are the **same distribution** under the transforms, for the
  median **and every bound**: `underreporting_rate[loX] = 1 − reporting_rate[hiX]` and
  `underreporting_factor[loX] = 1 / reporting_rate[hiX]`, medians map to medians (tolerance 5e-4 on
  the rates, 5e-3 on the factor — i.e. within the stated rounding).
* Ordering `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90` holds on all six rows.
* Exactly **6 rows**; header matches the required contract **exactly**; no `horizon` or
  `days_from_anchor` column; `country` = `DRC` on every row; `forecast_date` = 2026-09-29 and
  `anchor_date` = 2026-09-26 on every row; rates to 3 dp, factor to 2 dp.
* `anchor_date` re-derived independently from the series inside the check = 2026-09-26. ✔
* Case/death difference justified from the evidence (§6) and checked numerically
  (ρ_C 0.432 < ρ_D 0.648).
* Every current-outbreak figure traces to an in-repo file (§1, §3, §4); every web input is cited
  with a URL and a date (§2, §4c).
