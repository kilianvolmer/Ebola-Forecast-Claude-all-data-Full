# Current-underreporting nowcast — 2026 Bundibugyo outbreak, DR Congo

**forecast_date** 2026-12-08 · **information cutoff** 2026-12-08T01:00Z · **country** DRC
**anchor_date** 2026-12-05 · **anchor** 12,758 cumulative confirmed cases / 6,332 cumulative confirmed deaths

**Output** `forecasts/underreporting/2026-12-08_full.csv` (6 rows)
**Code**
`reasoning/code/2026-12-08_underreporting-full_model.py` (produces the CSV),
`reasoning/code/2026-12-08_underreporting-full_selfcheck.py` (re-reads the CSV from disk, re-derives the anchor from the series and validates every contract rule),
`reasoning/code/2026-12-08_underreporting-full_sensitivity.py` (full 120k-draw posterior re-runs),
with `…_cfr.json`, `…_diagnostics.json` and `…_sensitivity.json` written alongside.

| metric | reporting rate (median) | 90% interval | underreporting rate | **underreporting factor** | 90% interval |
|---|---|---|---|---|---|
| cases | 0.453 | 0.335 – 0.596 | 0.547 | **× 2.21** | 1.68 – 2.99 |
| deaths | 0.644 | 0.519 – 0.762 | 0.356 | **× 1.55** | 1.31 – 1.93 |

This is a **present-state nowcast keyed to `anchor_date`**: of all true BDBV cases (by symptom
onset) and deaths (by date of death) in DRC up to 2026-12-05, the share **ever** reported as
laboratory-confirmed, including reports that arrive after the anchor. It is *not* a four-week
forecast of counts, regime or spillover, and it is *not* the late-reporting task — reports
still pending are **not** underreporting here.

---

## 0. What moved this round, in one paragraph

The two metrics moved in **opposite directions**, and that is the story. The **death**
channel measurably improved: on the only cross-round-comparable rule the pooled
swab-per-death-alert ratio rose 0.692 → **0.742**, the national narration test failed on one
of six days instead of two of nine, and both failures were narration *absence*, not measured
collapse; `rho_out` is raised (damped) and the death factor falls ×1.57 → **×1.55**. The
**case** channel went marginally the other way, for two traceable reasons: the delay-adjusted
CFR among ascertained cases rose 0.5067 → **0.5110** (within the window, 250 deaths against
392 cases — an incident CFR of 63.8% against 50.8% the window before, with cases per day flat
and deaths per day up 22%), and the epiforecasts infection estimate grew faster than confirmed
cases, lifting the external case anchor 2.40 → 2.44. A confirmed-case series whose members die
at a *higher* multiple of the population rate is one that is missing *more* of the milder half,
so the case factor rises ×2.19 → **×2.21** even as the death channel improves. Against both:
Africa CDC's 3 December briefing put **only 11%** of newly detected cases on known contact
lists (a new low) and only ~27% of expected contacts ever identified, and insecurity stepped up
sharply at and just after the anchor.

---

## 1. Frame and anchor

`anchor_date` is **derived in code, never asserted**: the latest date on or before the cutoff
on which `data/processed/DRC_numerical_data_daily.csv` reports cumulative confirmed cases or
deaths.

> **Disagreement with the runtime frame, stated openly.** The frame for this run gave
> `anchor_date = 2026-12-06` ("the most recent Sunday"). The series carries **no row for
> 2026-12-06**: its last reporting day is **2026-12-05** (INSP SitRep N°205), exactly as the
> same frame's own note says. The agent contract defines `anchor_date` from the series, so
> **the file wins** and the model prints `THE FILE WINS` rather than silently absorbing the
> difference. The anchor *values* are identical either way, because no data exist for
> 6 December; only the label differs. Every sibling forecast of the 2026-12-01 round used the
> series-derived anchor in the same way.

```
C_T = 12,758 confirmed cases      D_T = 6,332 confirmed deaths
crude CFR = 6,332 / 12,758 = 0.49632          (INSP SitRep N°205 prints 49.6%)
recovered (series, same date) = 3,596          suspected cases in isolation = 1,019
resolved-case CFR = 6,332 / (6,332 + 3,596) = 0.6378
outcome-known share = (6,332 + 3,596) / 12,758 = 0.7782
```

The series is monotone in both columns over all 195 usable rows and never has deaths above
cases (asserted in the model).

### 1.1 The window, and a second consecutive exact closure

The anchor window is the **six reporting days 30 Nov – 5 Dec** (INSP SitReps N°200–N°205), all
narrated in `data/spread-summaries/spread_summary.json` row 0. The historical hole at
**2026-11-02** is five weeks behind the anchor and is still handled by interpolating the
cumulative case curve onto a daily grid before differencing.

| reporting day | community (post-mortem swab) | in treatment/transit centre | total | series Δ deaths | narrated new cases | series Δ cases |
|---|---|---|---|---|---|---|
| 30 Nov (N°200) | 26 | 14 | 40 | 40 | 60 | 60 |
| 1 Dec (N°201) | 25 | 15 | 40 | 40 | 58 | 58 |
| 2 Dec (N°202) | 27 | 20 | 47 | 47 | 66 | 66 |
| 3 Dec (N°203) | 30 | 19 | 49 | 49 | 67 | 67 |
| 4 Dec (N°204) | 20 | 11 | 31 | 31 | 51 | 51 |
| 5 Dec (N°205) | 30 | 13 | 43 | 43 | 90 | 90 |
| **total** | **158** | **92** | **250** | **250** | **392** | **392** |

**Both narrations close exactly on all six days** — a second consecutive window of exact
closure. The model asserts a zero gap on every day for both streams, so a future extraction
drift fails the script rather than being silently absorbed.

**The window's incident CFR is 250/392 = 0.6378**, against 307/604 = 0.5083 for 21–29 Nov.
Cases per day were flat (65.3 against 67.1) while deaths per day rose 34.1 → 41.7 (+22%). That
is the single largest input to this round's case-side move, and §1.2 shows it is **not** a
delay artefact.

### 1.2 Delay correction, so that delay is not read as underreporting

CFR deconvolution as in `cfr::cfr_static` / `cfr::estimate_ascertainment` (Epiverse-TRACE),
using the correction of **Nishiura, Klinkenberg, Roberts & Heesterbeek, PLoS ONE
2009;4(8):e6852**:

`u_T = Σ_i c_i F(T−i) / Σ_i c_i`,  `CFR_adj = D_T / (C_T · u_T)`

`u_T < 1` removes from the denominator the deaths among recently reported cases that have not
yet occurred or not yet been reported. Because the DRC series is dated by confirmation/report
rather than symptom onset, the relevant delay is confirmation→death, shorter than onset→death.
In-repo anchor: WHO reports a median 8 days onset→death with almost half of deaths in the
first week of illness (`data/context-summaries/context_summary.json`). 5 d central, with the
3 d and 10 d variants becoming the 90% bounds, so the delay assumption is **propagated**:

| mean delay (d) | u_T | CFR_adj (series basis) |
|---|---|---|
| 3 | 0.9812 | 0.5058 |
| 4 | 0.9763 | 0.5084 |
| **5** | **0.9713** | **0.5110** |
| 6 | 0.9663 | 0.5136 |
| 8 | 0.9561 | 0.5191 |
| 10 | 0.9459 | 0.5247 |

Delay inflates the apparent CFR by 0.5110/0.49632 = **+3.0%**, exactly as last round. The
window's sharply higher incident CFR therefore passes through to `CFR_adj` as a *level* move
(0.5067 → 0.5110) and not as a delay artefact: the epidemic is large and roughly flat, so
recent cases are a small share of the cumulative and `u_T` barely moves.

---

## 2. Method (unchanged in structure)

Per metric, ONE distribution for the **reporting rate**, with the other two quantities as
monotone transforms of it (medians map to medians; both transforms are decreasing, so the
bounds swap). The CSV rounds `reporting_rate` first and derives the transforms from the
**rounded** values, so the three rows are exactly the same distribution.

**(a) Death channel — mechanistic decomposition**

```
rho_D = [ (1 − f)·rho_etc + f·rho_out ] · resid · pre_D
```

**(b) Case channel — coherence identity** (the textbook CFR inversion assumes deaths are
perfectly ascertained; this generalises it)

```
c_true = CFR_adj · rho_C / rho_D   ⇒   rho_C = (c_true / CFR_adj) · rho_D · (pre_C / pre_D)
```

**(c) Count-harmonisation term `harm_D`**

```
harm_D = (series cumulative confirmed deaths) / (cumulative confirmed deaths EVER reported) ≤ 1
CFR_adj(ever-reported) = CFR_adj(series) / harm_D
rho_D(series basis)    = rho_D(ever-reported basis) · harm_D
```

The estimand's numerator is "ever reported", so **the CSV carries `rho_D` on the ever-reported
basis**; `harm_D` is used only to (i) put `CFR_adj` on the same basis inside the coherence
identity, (ii) evaluate the external death likelihood, whose target is the reported series, and
(iii) convert back for the implied corrected death total. `rho_D` is independent of `harm_D`
by construction; `rho_C` is **proportional** to it. Both are asserted numerically in the model
(`rho_D` 0.653451 → 0.653451 and the `rho_C` ratio 1.036062 against the `harm_D` ratio
1.036062 across 0.965 → 0.9998).

**(d)** Every judgment call is a named parameter elicited as (median, 5th, 95th) and sampled
as a two-piece ("split") normal on the logit scale (bounded) or the log scale (positive), so
the median **and both stated bounds** are reproduced exactly even when asymmetric. Five
medians are *derived* rather than typed this round: `f` = g + offset; `pre_D` / `pre_C` from
the carried-forward absolute pre-declaration blocks over the current cumulative; `rho_out` from
a damped family-A calibration; `resid` from a damped weighted two-leg calibration; and the
external case median from an explicit live/stale blend.

**(e)** 300,000 joint Monte-Carlo draws (seed 20261208). Two external statements enter as
tempered **importance weights on the joint draw** — never on one metric alone, which would
break the coherence identity. Effective sample size **264,963 of 300,000**. `scipy` is not
assumed: the regularised incomplete gamma function is implemented in plain `math`.

---

## 3. Evidence read

**In-repo (the only source of current-outbreak figures)**

- `data/processed/DRC_numerical_data_daily.csv` — the reference series (and
  `…_metadata.json`, `outdated_INSP_reports.csv`).
- `data/spread-summaries/spread_summary.json` — INSP SitReps N°200–N°205 (reporting days
  30 Nov – 5 Dec 2026): daily new confirmed cases by province, the daily split of confirmed
  deaths into *community deaths confirmed by post-mortem swab* and *deaths of confirmed cases
  in treatment centres*, daily samples analysed and positivity, and the Ituri provincial
  trajectory (national record row 0; Ituri row 1; North Kivu row 8).
- `data/context-summaries/context_summary.json` — contact follow-up (idx 18), laboratory
  backlog and network (idx 29), Ituri's 493 unallocated confirmed deaths (idx 67), pillar
  reporting completeness (idx 194), the alert cascade (idx 209), isolation and referral of
  investigated suspects (idx 215), positivity including the post-mortem/living contrast
  (idx 265).
- `data/npi-summaries/npi_summary.json` — daily safe-and-dignified-burial alerts, burials
  carried out, bodies reached and bodies swabbed by province (Ituri idx 4; North Kivu idx 70;
  Haut-Uélé idx 119; Tshopo idx 112; Bas-Uélé idx 182, 249), plus the national laboratory
  roll-up (idx 5) and the carried-forward WHO weekly burial-completion series (idx 4).
- `data/pharma-summaries/pharma_summary.json` — reviewed; vaccination coverage bears on
  transmission, not on ascertainment completeness, so nothing from it enters the estimate.
- `data/web_research/{other_findings,effectiveness,acceptance,flexible}_summary.json` —
  **refreshed this round** (newest source date 2026-12-08).
- `data/processed/README_bdbv2026_mobility_data.md` and `data/raw/bdbv2026_mobility_data/` —
  reviewed again; the mirror is the same static snapshot (manifest `checked_at`
  2026-07-27T00:18:32Z, OSRM matrices dated 2026-03, IDP data to 2025-12) and bears on spread,
  not on ascertainment completeness, so it enters nothing here beyond the general access
  picture. The ~114,000 newly displaced of early December come from WHO/Africa CDC statements
  in the web-research files, not from that static mirror.
- Prior rounds: `forecasts/underreporting/2026-12-01_full.csv`,
  `reasoning/2026-12-01_underreporting-full.md`,
  `reasoning/code/2026-12-01_underreporting-full_diagnostics.json` (used as a prior, not
  copied; `prior_forecasts/` is **not mounted** in this run — §7 compares against the in-repo
  files instead).

**Web (forecast context only; every figure cited with URL and date, all published ≤ cutoff)**

- **epiforecasts BVDOutbreakSize, DEVELOPMENT build — new and central this round.**
  <https://epiforecasts.io/BVDOutbreakSize/dev/estimates/summary> (fetched at this cutoff;
  recorded in `flexible_summary.json` idx 29 with the dated access link
  `…/dev/estimates/summary?flexrun=20261208`, published 2026-12-08). **Data as of 4 December
  2026, page last updated 8 December 2026**; the **stable** build
  (<https://epiforecasts.io/BVDOutbreakSize/stable/estimates/summary>, also re-fetched) is
  unchanged at 24 November. Cumulative infections **24,565–29,106 (30% CrI), 22,120–32,170
  (60%), 18,602–38,353 (90%)**, stated as "roughly 1.5–3.0 times" the **12,668**
  laboratory-confirmed cases in the same data — which matches the repo series for 2026-12-04
  exactly (asserted in code). CFR 0.49–0.54 (30%), 0.46–0.57 (60%), 0.41–0.62 (90%).
  **Convergence: the joint fit passes with warnings (worst R-hat 1.02, lowest bulk ESS 58, no
  divergent transitions), but across the 12 fits the exports fit is poor (worst R-hat 1.75,
  lowest bulk ESS 6) and the isolation (37) and DEATHS (10) fits show divergences**; the page
  still calls the estimates provisional.
- **Africa CDC briefing of 3 December 2026**, via KT Press, 6 Dec 2026,
  <https://www.ktpress.rw/2026/12/dr-congo-has-traced-only-27-of-750000-suspected-ebola-contacts/>
  (`effectiveness_summary.json` idx 0, `other_findings_summary.json` idx 132). On an Africa CDC
  planning assumption of ~60 contacts per confirmed case, ~750,000 contacts should have been
  reached and **only ~200,000 have ever been identified (27%)**; **only 11% of newly detected
  cases came from people already on contact-tracing lists** (89% found outside the system);
  **more than 1,000 contacts were lost to follow-up in November alone**; **15 security
  incidents across five provinces in November, three Ebola-related checkpoints closed and two
  laboratories in Ituri no longer operating**.
- **WHO Director-General, 6 December 2026**, relayed by Radio Okapi 7 Dec,
  <https://www.radiookapi.net/2026/12/07/actualite/securite/est-de-la-rdc-la-poursuite-des-combats-entrave-la-lutte-contre-ebola>,
  and ABC News 7 Dec,
  <https://abcnews.com/Health/drc-ebola-outbreak-risk-becoming-impossible-chief-warns/story?id=138719658>
  (`effectiveness_summary.json` idx 164): armed conflict is complicating operations in Ituri,
  Haut-Uélé and North Kivu; **more than 95% of new cases are now reported in North Kivu**;
  recent clashes forced **74,000 to flee in North Kivu and 40,000 in Ituri**, which complicates
  contact tracing, patient care, decontamination and safe burials; **WHO evacuated or
  repositioned 31 staff isolated in seven Ituri health zones**, with further evacuations at
  Wamba (Haut-Uélé) and Uvira (South Kivu); frontline teams are limiting movement. ACP,
  4 Dec 2026,
  <https://acp.cd/science-sante-environnement/ebola-en-rdc-linsecurite-freine-la-riposte-24-membres-dafrica-cdc-evacues/>
  adds **24 Africa CDC responders evacuated over two weeks from Lita, Nizi, Nyakunde and
  Mongbwalu**, four of the twenty most affected zones.
- **Bloomberg via The Spokesman-Review, 7 Dec 2026**,
  <https://www.spokesman.com/stories/2026/dec/07/ebola-deaths-reach-three-month-high-as-violence-th/>
  (`effectiveness_summary.json` idx 165): **280 confirmed deaths in the seven days through
  3 December, the highest weekly toll since early September**, and 12,668 / 6,289 from the
  situation report published that Saturday. Both reconcile with the repo series exactly
  (6,258 − 5,978 = 280 for 27 Nov – 3 Dec; the 4 Dec row is 12,668 / 6,289). The same wire
  gives **77.7% of identified contacts reached in North Kivu** against the 95% target.
- **ECDC public event page, 2 Dec 2026 (data to 1 Dec)**,
  <https://www.ecdc.europa.eu/en/epipulse_event/2173> (fetched at this cutoff): **12,484
  confirmed cases and 6,162 deaths**, and **Ituri 8,320 cases including 3,932 deaths** — both
  reproduce the repo series' 1 December rows exactly, nationally *and provincially*. ECDC still
  describes the DRC's confirmed cases and deaths as "under continuous review and harmonisation".
- **WHO AFRO DRC publications index**, <https://www.afro.who.int/countries/democratic-republic-of-congo/publications>
  (fetched at this cutoff): the newest *Ebola Bundibugyo Virus Disease DRC | Uganda Weekly
  External Situation Report* is still **report 27, data as of 15 November 2026**. There is
  therefore **no week 47 or 48 national safe-burial completion figure**, three weeks running.
- **WHO Member State briefing deck, 11 Nov 2026** — *Ebola Bundibugyo Virus Disease,
  Democratic Republic of the Congo*,
  <https://apps.who.int/gb/MSPI/pdf_files/2026/11/Item1_11-11.pdf> (`flexible_summary.json`
  idx 356). Modelled estimates attributed to the **WHO Collaborating Centre at Imperial College
  London with INRB**, data as of 8 Nov 2026. **National: 46% of infections detected (45–48%),
  Rt 1.25.** By operational region: Greater Bunia 55%, Central Ituri 45%, Haut-Uélé and Nia Nia
  33%, Nord-Kivu 45%. **Re-checked at this cutoff** (web search over Imperial MRC-GIDA and WHO
  governing-body pages returned only the May 2026 reports): no newer deck, no newer agency
  ascertainment figure — now **27 days old** relative to the anchor.
- **Reuters satellite excess-mortality analysis**, 23 Nov 2026 via The Business Standard,
  <https://www.tbsnews.net/world/fields-graves-hidden-deaths-reveal-scale-ebola-disaster-1611361>,
  and 29 Nov via Daily Maverick,
  <https://www.dailymaverick.co.za/article/2026-11-29-ebola-deaths-in-congo-exceed-6000-government-data-show/>
  (`other_findings_summary.json` idx 122, `effectiveness_summary.json` idx 158,
  `acceptance_summary.json` idx 209). **Bunia: excess deaths exceeded 1,000 in early November
  against an official Bunia Ebola toll of 707. Mongbwalu: excess at the largest cemetery alone
  25% above the official toll of more than 350**, with several hundred further graves at seven
  other cemeteries. Caveats as reported: not all excess deaths are necessarily caused directly
  by Ebola; the Bunia estimate is conservative; Reuters could not determine whether the
  undercount extends elsewhere. Unchanged this round — **no newer excess-mortality or
  capture–recapture work was located**. The same wire carries **WHO's Olivier Le Polain**:
  evidence continues to be found that a proportion of cases and deaths were never detected,
  worse in remote areas; and **Africa CDC data of 5 Nov: more than 60% of deaths outside health
  facilities and fewer than 15% of new confirmed cases from known contact lists**.
- Stale official multipliers, unchanged and all external: WHO Secretariat, second IHR
  Emergency Committee report, 28 Aug 2026 (indicators to 12 Aug) — *"the true size of the
  epidemic is 3 to 4 times larger than reflected by surveillance data"*, **115 days stale**;
  Africa CDC via AP/ABC News, 2 Sep 2026, "three times the recorded figure" (94 days); Yap Boum
  (Africa CDC) via AP/The Canadian Press, 21 Aug 2026, "30–40% of cases detected", i.e.
  ×2.5–3.3 (106 days). All logged in `other_findings_summary.json` idx 1 with URLs. **A fourth
  natural milestone has now passed with no agency repeating a multiplier**: the third EC
  Temporary Recommendations (25 Nov), WHO's release of 27 Nov, Africa CDC's briefing of 3 Dec
  and the Director-General's statement of 6 Dec.
- **Care-seeking and acceptance, early December**: ACP, 8 Dec 2026,
  <https://acp.cd/science-sante-environnement/tshopo-un-medecin-recommande-le-signalement-precoce-des-cas-suspects-debola/>
  (`acceptance_summary.json` idx 220) — a Kisangani clinician reports early symptoms mistaken
  for malaria or typhoid, self-medication and purchase from vendors, recourse to unlicensed
  facilities partly because consultations cost less, non-disclosure of possible exposure, and
  some people refusing isolation in Tshopo. Counterweights: **free care launched across 14 of
  Ituri's 36 health zones**, RTNC 29 Nov and 1 Dec,
  <https://rtnc.cd/ituri-gratuite-de-soins-dans-14-zones-de-sante-face-a-ebola/>
  (`acceptance_summary.json` idx 226), explicitly aimed at the cost barrier to prompt
  presentation; and **RCCE coverage up from 3 to 31 health zones (~56% of the judged
  requirement) with the rumour share of community feedback roughly halved (≈70% → 35–40%)**,
  Actualite.cd 8 Dec 2026,
  <https://actualite.cd/2026/12/08/rdc-ebola-les-rumeurs-reculent-mais-les-resistances-communautaires-persistent-apres-six>
  (`effectiveness_summary.json` idx 171, `acceptance_summary.json` idx 218).
- **Acceptance against**: a coffin forced open and the body bag removed at Munoli-Kasinga
  (Musienene, Lubero) on 4 Dec (`acceptance_summary.json` idx 219); an attempted arson of the
  Ngongolio health centre in Beni minutes after treatment-centre staff visited, 29 Nov
  (idx 202); two drivers carrying Ebola response supplies killed on the night of 5–6 Dec,
  Actualite.cd 7 Dec,
  <https://actualite.cd/2026/12/07/ebola-en-rdc-deux-chauffeurs-travaillant-pour-loms-tues-dans-une-attaque-armee>
  (`other_findings_summary.json` idx 127).
- **Geographic contraction (a counter-signal)**: Radio Okapi, 7 Dec 2026,
  <https://www.radiookapi.net/2026/12/07/actualite/sante/ebola-en-rdc-quatre-provinces-sans-nouveau-cas-depuis-plus-de-42-jours>
  (`effectiveness_summary.json` idx 166) — four provinces past 42 days without a case, and
  Ituri and North Kivu together 94.1% of cases in the last 21 days.
- **Count-harmonisation noise**: tolls circulating in the first eight days of December span
  roughly two weeks of reporting lag, mostly unflagged (`other_findings_summary.json` idx 131,
  with seven outlet URLs); Africa CDC's 3 Dec briefing figures (≈12,515 / 6,166) match **no**
  series row (asserted in code).
- CFR benchmarks (unchanged, all external): de Padua & Akhmetzhanov, *Emerg Infect Dis*
  2026;32(10), doi 10.3201/eid3210.261175 (under-ascertainment-**adjusted** BDBV CFR 31.4%,
  95% CrI 21.8–42.8 pre-intervention; 25.1%, 16.3–34.6 post); Izudi & Bajunirwe, *J Infect
  Public Health* 2024;17(1):25–34 (pooled BDBV 32.8%, 95% CI 25.8–40.2); Boatemaa et al.,
  *BMC Infect Dis*, 9 Jul 2026 (25–51%); US CDC MMWR 11 Jun 2026 (25–50%) and 10 Sep 2026
  (32–55%); Dalziel et al. 2018 burial-swab records (0.27–0.68 early, ≥0.83 by ~6 months);
  Verheyden & Mudogo, *Int J Infect Dis*, 8 Oct 2026, doi 10.1016/j.ijid.2026.109170 (~20–38
  circulating cases at the 15 May declaration).
- **Re-checked at this cutoff and still absent**: a serosurvey, a capture–recapture study or a
  community mortality survey for this outbreak.

**Safety boundary.** Everything used is population-level surveillance and epidemiology. Sample
counts, test positivity and swab-per-alert ratios are used **only** as aggregate
surveillance-coverage indicators. No laboratory, diagnostic, clinical-management or other
protocol-like operational detail was searched for, opened, summarised, stored or used. Items in
the refreshed web-research files that are operational biological or clinical methodology (the
EURL filovirus RT-PCR evaluation, the RT-LAMP point-of-care assay, the extraction-free
whole-blood PCR, the macaque-challenge and host-directed-antiviral preprints, the antibody-titre
preprints, the clinical-management change at Beni in `effectiveness_summary.json` idx 160) were
deliberately **not** opened, summarised or used, and nothing of that kind appears in the code.
Every web fetch made this round carried an explicit instruction to return only high-level
epidemiological figures and to exclude laboratory, diagnostic, clinical or protocol detail.

---

## 4. The anchor window, signal by signal (30 Nov – 5 Dec 2026)

All arithmetic below is executed in the model script and printed when it runs.

### 4.1 Death-location split

See the table in §1.1.

- **Incident community share** = 158/250 = **0.6320**, against 0.6450 for 21–29 Nov and a mean
  of 0.652 over the thirteen earlier windows. Fourteen-window history: 0.760, 0.683, 0.617, 0.629, 0.704,
  0.644, 0.647, 0.600, 0.668, 0.643, 0.596, 0.646, 0.645, now **0.632**. The series keeps
  oscillating about a flat level; this model does not chase the weekly number.
- **Cumulative community-equivalent share** `g` = (0.617373 × 6,082 + 158.00) / 6,332
  = **0.617950**, carried forward from last round's
  g = 0.617373 at 6,082 deaths. Because the narration closes exactly, the community-equivalent
  increment needs no scaling (158.00 narrated = 158.00 on the series basis).
- **External cross-checks, all about *confirmed* deaths and so comparable with `g`**: North
  Kivu's own 453/725 = 62.5% outside treatment centres (25 Nov) and Africa CDC's ">60%" on the
  data of 5 Nov both land on it; WHO's two-thirds statement of 18 Nov sits a little above,
  which is the sign of the `f` offset; AP's one-third figure of 15 Nov still points the other
  way and remains logged as an unresolved discrepancy (`other_findings_summary.json` idx 106).
- **New this window, and it sizes the counterweight directly**: North Kivu's 5 December
  death-alert **origin** breakdown — community **35 (40.2%)**, health-care establishment
  **41 (47.1%)**, treatment centre **11 (12.6%)**. Nearly half of death alerts arise in
  health-care establishments: outside the ETC network, but **counted**. That middle category is
  precisely what caps the `f` offset.

### 4.2 The 29 October Ituri harmonisation — effectively closed

- SitRep N°169 (30 Oct) raised Ituri's cumulative deaths 3,436 → 3,750 (highlights) after a
  harmonisation covering 97% of the province's health zones; N°170 (31 Oct) reverted. The block
  has now been out of the count for **thirty-five** reporting days.
- **Ituri's organic trajectory has run past the harmonised figure by +244 with no step change**
  — 3,918 (30 Nov), 3,932, 3,946, 3,963, 3,974, **3,994 (5 Dec)** against the 3,750 highlighted
  on 30 Oct.
- **ECDC reproduces the series at provincial level** (12,484 / 6,162 nationally and Ituri 3,932
  deaths, both the 1 December rows) — the first provincial-level external match, asserted in
  code.
- If the block were real, ever-reported deaths at the anchor would be 6,332 + 314 = **6,646**
  and the series would carry 6,332/6,646 = **0.9528** of them. That is the floor of `harm_D`,
  and this round's prior keeps its lower bound above it.

### 4.3 Post-mortem swabbing of death alerts — the channel that improved

**The falsifiable test.** A community death enters the series only as a death confirmed by
post-mortem swab, so on any reporting day the national narrated swab total must be at least the
day's confirmed community deaths. The model computes both and prints the comparison:

| day | national narrated swabs (excl. Bas-Uélé) | confirmed community deaths | verdict |
|---|---|---|---|
| 30 Nov | 136 (136) | 26 | ok |
| 1 Dec | 91 (80) | 25 | ok |
| 2 Dec | 149 (147) | 27 | ok |
| **3 Dec** | **18 (16)** | **30** | **FAIL — narration absence** |
| 4 Dec | 126 (126) | 20 | ok |
| 5 Dec | 52 (52) | 30 | ok |

**One failing day of six**, against two of nine last window, and 3 December fails for the same
structural reason as 29 November did: **North Kivu published burials only that day**, so no
province-day of it can enter the swab ratio. The model asserts both the failing-day list and
the absence.

The **province screen** — a province whose narrated swabs fall below a quarter of its own
burials carried out that day — flags **Ituri on 3 Dec alone** (11 swabs against 47 burials) and
**North Kivu on no day at all** (last window it flagged three Ituri and two North Kivu
province-days). Both the test and the screen are asserted in code.

| measure | 30 Nov – 5 Dec | 21–29 Nov |
|---|---|---|
| Ituri swabs / alert, FULL | 256/452 = **0.566** | 0.366 |
| Ituri swabs / alert, SCREEN-CONSISTENT | 245/370 = **0.662** | 0.629 |
| Ituri safe burials / alert | 323/452 = **0.715** | 0.708 |
| North Kivu swabs / alert (4 days publishing) | 278/313 = **0.888** | 0.499 FULL / 0.766 screen |
| North Kivu safe burials / alert, alerts **as processed** | 439/567 = **0.774** | 0.839 |
| North Kivu safe burials / alert, **new alerts only** | 439/481 = **0.913** | 0.880 |
| **Ituri + NK burials / alert, as processed** | **762/1,019 = 0.748** | 0.767 |
| Ituri + NK burials / alert, new alerts only | 762/933 = 0.817 | ~0.78 |
| Haut-Uélé | 21 swabs, **no alert denominator published** (24 burials) | 9/12 = 0.750 |
| Tshopo swabs / alert | 2/25 = **0.080** | 0.267 |
| Bas-Uélé swabs / alert | 11/17 = 0.647 (kept out of the pool) | 4.33 (kept out) |
| **Pooled (Ituri + NK + Tshopo), FULL** | **536/790 = 0.678** | 0.430 |
| **Pooled, SCREEN-CONSISTENT** | **525/708 = 0.742** | **0.692** |
| WHO national burial **completion** (weekly) | **no update, third round running** | 0.904 (wk 46) |

Reading:

- **On the only cross-round-comparable rule the burial channel IMPROVED: 0.692 → 0.742
  (+7.2%).** The FULL reading rose far more (0.430 → 0.678), and almost all of that extra is
  the disappearance of under-narrated province-days rather than new coverage, which is exactly
  why the screen-consistent number is the one used.
- **Burials per alert are MIXED and are treated as flat.** Ituri eased up 0.708 → 0.715; North
  Kivu reads 0.774 on the as-processed rule but 0.913 on new alerts only. The whole difference
  is the **86-alert backlog North Kivu carried into 5 December** (and the 87 it carried out),
  which is itself a real end-of-window deterioration. Both readings are printed and stored.
- **WHO's independent weekly completion measure has NO UPDATE for a third round** (newest
  external situation report is 27, data to 15 Nov, re-checked on the AFRO publications index),
  so it supports nothing new in either direction.
- **Haut-Uélé has a numerator and no denominator this window** — swabs are published every day
  (2, 8, 1, 5, 3, 2) but no alert count is — so it enters the national narrated-swab tally only
  and not the ratio. Last window it was 9/12.
- **Against**: Tshopo recorded 12 death alerts on 4 December with **no intervention or swabbing
  at all** (morgue-agent scarcity, no incinerators), and sampled only 2 of 19 validated
  suspects that day; Bas-Uélé carried out no burial on 4 December; Ituri's 30 November swab
  line is internally inconsistent (65 of 75 swabs "with 11 failures", then "16 bodies swabbed
  or secured") and is asserted as such in code, the primary count of 65 being used.

### 4.4 The Reuters excess-mortality bound — unchanged, and still binding on the low side

Excess mortality = direct Ebola deaths + indirect deaths, so an excess-to-official ratio is an
**upper** bound on the death reporting rate in that place. The model computes and prints:

```
Bunia      official 707  vs  excess > 1,000   ->  local death reporting rate <= 0.707
           (Reuters calls its own Bunia estimate conservative, which pushes the bound DOWN)
scaled to national by the Imperial/INRB regional detection ratio 0.46/0.55 = 0.836
                                                                 ->  0.707 x 0.836 = 0.591
Mongbwalu  largest cemetery alone 25% above the official toll    ->  <= 1/1.25 = 0.800
           this outbreak's own Mongbwalu record review            =   57/102 = 0.559
```

**0.591 still sits BELOW this model's posterior `rho_D` of 0.644** — and the gap has widened
this round, which is the main reason the **lower bound of `rho_out` is held open at 0.432**
rather than being pulled up with the median. It is a bound, not a calibration, because excess
mortality in this setting demonstrably contains indirect deaths.

### 4.5 National surveillance throughput — partly recovered, with active case-finding at a new low

| indicator | 30 Nov – 5 Dec | 21–29 Nov |
|---|---|---|
| samples analysed/day (published days) | **531.5** (6 of 6 days) | 525.7 |
| pooled positivity | **12.29%** (392/3,189) | 12.77% |
| **samples per confirmed case** | **8.14** | 7.83 (**+3.9%**) |
| referral of investigated suspects | **49.0%** (1,234/2,520) | 49.3% |
| investigation of validated suspects | **100.0%** on all five published days | 100.0% |
| INSP contact follow-up (mean of daily rates) | **81.5%** | 78.9% |
| INSP contact follow-up (pooled, days publishing the pair) | 81.2% (86,202/106,182) | 78.9% |
| suspects in isolation/day (series column) | **1,141** | 1,399 |
| **new confirmed cases arising from known contact lists** | **11%** (Africa CDC, 3 Dec) | <15% (5 Nov) |
| **expected contacts ever identified** | **~27%** (≈200k of ≈750k) | not published |

Reading:

- **The two indicators that drove last round's −0.013 cut partly recovered.** Samples per
  confirmed case rose 3.9% (throughput up and positivity slightly down, so the net is genuinely
  a little wider per case found), and contact follow-up rose 2.6 points with **no downward
  streak** (81.3, 81.2, 80.3, 82.6, 82.4, 81.0) where last window had four consecutive falls.
  Both remain far below their own earlier levels (10.96 samples per case on 15–20 Nov; the 95%
  follow-up target).
- **But active case-finding reached a new low on the widest denominators.** Africa CDC's 3
  December briefing puts **11%** of newly detected cases on known contact lists (against under
  15% on 5 November and ~20% in the August Emergency Committee report) and **~27%** of the
  expected contacts ever identified. Three incompatible denominators are now in circulation
  (27% ever listed, 77.7% of listed visited in North Kivu, 11% of cases traceable to the list)
  and `other_findings_summary.json` idx 132 flags that a high figure on the narrowest is
  compatible with near-total failure on the widest. **This is why the contact-follow-up leg is
  down-weighted rather than taken at face value in §5.3.**
- **Post-mortem samples continue to test positive far more often than samples from the living**
  — North Kivu 28% on deaths against 10% on new samples (1 Dec) and 42% against 20% (3 Dec) —
  INSP's own evidence that a large share of infections is ascertained only at or after death.
- **Reporting completeness remains incomplete**: South Kivu absent from the provincial alert
  table on every day 1–5 Dec; Sud-Ubangi's and Bas-Uélé's contact indicators "not available"
  throughout; Haut-Uélé at three of 13 laboratories on 3 Dec and 71% point-of-entry
  completeness on 5 Dec; Ituri's case-management reporting covering 27 of 28 sites on 5 Dec
  because Kasenyi could not be reached; North Kivu's ambulance data only 63% complete with five
  health zones not reporting.

### 4.6 Insecurity — the counterweight, and why it widens tails rather than moving medians

Africa CDC recorded **15 security incidents across five provinces in November, three
Ebola-related checkpoints closed and two Ituri laboratories no longer operating**; **24 Africa
CDC responders were evacuated from Lita, Nizi, Nyakunde and Mongbwalu**, four of the twenty
most affected health zones; **WHO evacuated or repositioned 31 staff from seven Ituri health
zones** plus Wamba and Uvira; roughly **114,000 people were newly displaced**; **two drivers
carrying response supplies were killed on the night of 5–6 December**; and the Director-General
said on 6 December that **more than 95% of new cases are now in North Kivu**, where the
response is least able to operate.

Almost all of this lands **at or immediately after the anchor**. The estimand is cumulative to
2026-12-05, so a step-change arriving in the last day or two of a six-day window carries very
little weight on a 6,332-death cumulative. It is therefore carried as **open low tails**
(`rho_out` lower bound held at 0.432, `resid` lower bound held at 0.795) rather than as a cut
to either median — and it is the main reason both upward moves this round are damped.

### 4.7 Signals the permitted evidence does not let me assess

- **The never-alerted stage** — the share of true BDBV deaths that never generate a death alert
  at all — still has **no direct measurement with a denominator**. Every ratio in §4.3
  conditions on an alert having been raised. The Reuters analysis speaks to it but measures
  *excess burials*, not *unalerted Ebola deaths*, and the two differ by an unmeasured
  indirect-mortality term.
- **The national death-alert count is again not interpretable**: alert tables for 1–5 December
  are not published with a death-alert split in the summaries, so the 82/day of last window has
  no comparator.
- **No serosurvey, capture–recapture study or community mortality survey** exists for this
  outbreak (re-checked on the web at this cutoff).
- **Asymptomatic / paucisymptomatic infection** is not measurable here; it is why both live
  external anchors — which are stated on *infections* — are treated as **upper** bounds on the
  symptomatic-case multiplier.
- **Whether the burial-channel improvement is real or compositional** cannot be settled from
  six days: more than 95% of new cases are now in North Kivu, whose swab narration happens to
  have been fuller this window, so part of the pooled rise may be a shift in *which* province
  dominates the pool rather than a rise in coverage. This is the single largest reason for the
  damping in §5.2.
- **The 86/87-alert North Kivu burial backlog** at the window's end cannot be resolved into
  "late but completed" versus "never reached" from these summaries.

---

## 5. Parameters — every judgment call, its value and what it rests on

Each is (median, 5th, 95th). Changes against 2026-12-01 are stated explicitly.

| parameter | 2026-12-01 | **2026-12-08** | why |
|---|---|---|---|
| `f` true share of deaths outside the ETC/transit network | 0.665 [0.577, 0.750] | **0.666 [0.577, 0.750]** | derived as g + 0.048; g 0.6174 → 0.6180; offset held |
| `rho_etc` capture of in-network deaths | 0.950 [0.888, 0.988] | **0.950 [0.888, 0.988]** | second consecutive window of exact closure; held |
| `rho_out` capture of out-of-network deaths | 0.615 [0.432, 0.788] | **0.628 [0.432, 0.800]** | screen-consistent swab ratio +7.2%, **damped** (§5.2) |
| `resid` residual national reporting loss | 0.898 [0.795, 0.970] | **0.901 [0.795, 0.970]** | both indicators partly recovered; contact leg down-weighted, move damped (§5.3) |
| `harm_D` count harmonisation | 0.996 [0.960, 0.9998] | **0.997 [0.965, 0.9998]** | 35 days out, Ituri +244 past, ECDC matches at provincial level |
| `pre_D` pre-declaration block, deaths | 0.985 [0.965, 0.996] | **0.986 [0.966, 0.996]** | same absolute block (91.1 deaths; 24.2–222.7) over a larger cumulative |
| `pre_C` pre-declaration block, cases | 0.989 [0.971, 0.997] | **0.989 [0.972, 0.997]** | same absolute block (143.6 cases; 39.9–368.7) |
| `c_true` true CFR among all symptomatic cases | 0.365 [0.265, 0.500] | **0.365 [0.265, 0.500]** | held for a ninth round |
| `CFR_adj` (series basis) | 0.5067 [0.5010, 0.5210] | **0.5110 [0.5058, 0.5247]** | recomputed from the series at this anchor |
| external **case** factor 1/rho_C | 2.40 [1.55, 4.20] | **2.44 [1.60, 4.20]** | same 0.7/0.3 blend; epiforecasts live anchor rose 2.04 → 2.11 |
| external **death** factor 1/rho_D(series) | 2.11 [1.17, 3.84] | **2.17 [1.21, 3.78]** | rebuilt from the 8 Dec dev build (data to 4 Dec) |
| external death temper | 0.33 | **0.28** | the **deaths** sub-fit now diverges; dev not stable build |
| external case temper | 1.0 | **1.0** | unchanged |

### 5.1 `f` = 0.666 [0.577, 0.750] — **derived**, not typed

`F_MED = round(g + F_OFFSET, 3)` with `F_OFFSET = 0.048` held, so f = 0.617950 + 0.048 = 0.666.
Because `rho_out < rho_etc`, the **observed** community share is a *lower* bound on the true
share — the missed deaths are disproportionately the outside ones — so the median sits above
`g`.

The offset is held for a third round because the counterweight is now **sized directly** rather
than argued: North Kivu's 5 December death-alert origin breakdown puts **47.1% of alerts in
health-care establishments** against 40.2% in the community and 12.6% in treatment centres. A
death of a known patient in a non-compliant facility is labelled a community death but is
**counted**, so the true outside-the-network share cannot sit far above the observed one.

Pushing f up this round: the evacuations, closures and ~114,000 newly displaced of §4.6; the
coffin forced open at Munoli-Kasinga (4 Dec); the attempted arson at Beni (29 Nov); Tshopo's
reported isolation refusals. Pushing f down: free care across 14 of Ituri's 36 health zones
(29 Nov / 1 Dec), aimed squarely at the cost barrier to presentation, and the RCCE expansion
with the rumour share roughly halved. These are judged to offset; the posterior is identical to
three decimals at last round's f = 0.665 and moves the death factor by 0.02 at f = 0.700
(sensitivity table, §6).

**The pro-cyclicality caveat recorded in earlier rounds still applies**: deriving f from g is
mildly pro-cyclical because g falls when `rho_out` falls. This round g rose while `rho_out` also
rose, so the drift mildly amplifies the move — which is a further reason the `rho_out` move is
damped.

### 5.2 `rho_out` = 0.628 [0.432, 0.800] — a damped restoration

Three families, sized exactly as last round plus an explicit damping parameter:

```
A  screen-consistent pooled family:
      target = (O_PREV / POOL_PREV_SCREEN) x POOL_NOW_SCREEN
             = (0.615 / 0.6919) x 0.7415 = 0.8888 x 0.7415 = 0.6591
B  WHO completion family:  no update for a third round -> says HOLD at 0.615
C  Reuters / Bunia family: 0.707 x (0.46/0.55) = 0.591 national-equivalent,
                           on a measure that is itself an UPPER bound -> low tail stays open
D  burials per alert:      Ituri 0.708 -> 0.715; North Kivu 0.774 (as processed) / 0.913
                           (new alerts only) -> MIXED, treated as flat -> HOLD

adopted = O_PREV x (target_A / O_PREV) ** RHO_OUT_DAMP
        = 0.615 x (0.6591 / 0.615) ** 0.30 = 0.615 x 1.0210 = 0.628
```

**`RHO_OUT_DAMP = 0.30` is the one free choice, and it is a named parameter**, chosen for two
reasons that can be checked:

1. **The estimand is cumulative.** This window's 250 deaths are 3.9% of the 6,332 cumulative
   the reporting rate is about, so a six-day level reading cannot move a cumulative capture
   parameter by its own full magnitude.
2. **Last round's explicit lesson.** The 2026-11-24 round raised two parameters on a two-window
   agreement and both reversed in the very next window. Family A is the only family moving
   here; B and D say hold and C says keep the floor open.

The undamped target (0.659) and the raw measurements (0.678 FULL, 0.742 screen-consistent) are
all carried in the sensitivity table, where the death factor spans ×1.49–×1.43 and the case
factor ×2.16–×2.10 across them, so the damping choice is worth about 0.06 on the death factor —
material, and therefore stated rather than buried.

Bounds: the **lower** bound is **held at 0.432**, because the Reuters bound (0.591
national-equivalent) now sits further below the posterior than it did, and because the
December security escalation is real and unquantified; the **upper** bound goes out
0.788 → **0.800**, because North Kivu's swab/alert ratio reached 0.888 on the four days it
published and the FULL pooled reading rose by more than half.

Cross-checks printed by the model:

- **Internal-consistency inversion** (cumulative): `rho_out = [g/(1−g)]·[(1−f)/f]·rho_etc`
  = (0.6180/0.3820)·(0.334/0.666)·0.950 = **0.771**. Essentially unchanged for a sixth round
  and still a **standing tension** ~0.14 above the prior median: the inversion assumes the two
  channels differ only in capture, whereas the out-of-network pool also contains deaths of
  already-known confirmed patients (counted without a post-mortem swab), which biases it
  upward — and North Kivu's 5 December origin breakdown now quantifies that contamination at
  about 47% of alerts. Reported, not adopted. The incident-window version gives 0.818.
- **Posterior closure**: the posterior `rho_D` implies `(1−f)rho_etc + f·rho_out = 0.7248`,
  i.e. `rho_out = 0.612` at the prior `f` and `rho_etc` — close to the 0.628 prior median, so
  the likelihoods are not fighting the mechanism.
- **Floor**: Mongbwalu retrospective record review, 57/102 = 0.559.
- **External benchmark**: Dalziel et al. 2018, 0.27–0.68 early, ≥0.83 by ~6 months.

### 5.3 `resid` = 0.901 [0.795, 0.970] — a small, weighted, damped restoration

`resid` covers provinces or pillars not transmitting, suspects never tested, and records never
consolidated into the national series. It **excludes** the Ituri harmonisation block, which
`harm_D` carries separately, so the two are not double counted.

The calibration keeps last round's functional form, adds an explicit weight on the two legs and
an explicit damping, all named parameters:

```
loss_prev = 1 - 0.898 = 0.102

test-coverage leg (RESID_TEST_ALPHA = 0.30, as last round):
    1 - 0.102 x (7.83 / 8.135) ** 0.30 = 1 - 0.102 x 0.9886 = 0.8992
contact-follow-up leg:
    1 - 0.102 x (1 - 0.8147) / (1 - 0.7887) = 1 - 0.102 x 0.8773 = 0.9105

weighted (RESID_W_TEST = 0.65 on the test leg):
    0.65 x 0.8992 + 0.35 x 0.9105 = 0.9031
damped (RESID_DAMP = 0.50) toward the previous value:
    0.898 + 0.50 x (0.9031 - 0.898) = 0.9006  ->  0.901
```

**Why the contact-follow-up leg is weighted down to 0.35.** Africa CDC's 3 December briefing
makes the denominator problem explicit: the follow-up *rate* is measured on contacts already
listed, and only about **27%** of the expected contacts have ever been listed, while only
**11%** of newly detected cases arise from the list at all (a new low). An improvement on the
narrowest of three incompatible denominators is weak evidence about the thing `resid` measures.
The test-coverage leg — samples per confirmed case — is the most direct available indicator of
the "suspects never tested" component and is not denominator-gamed in the same way, so it
carries the majority weight.

**Why the move is damped by half.** The same cumulative-estimand and one-window-is-not-a-trend
arguments as §5.2, plus the December security escalation (two Ituri laboratories stopped, three
checkpoints closed, staff evacuations from four of the twenty most affected zones), which bites
on exactly this parameter but is unquantified.

- **Improving**: samples per confirmed case 7.83 → **8.14**; contact follow-up 78.9% → **81.5%**
  with no downward streak; investigation of validated suspects 100% on all five published days;
  validated-suspect volumes recovered (433–567/day against 263–446 in late November); free care
  launched in 14 of Ituri's 36 health zones; RCCE coverage 3 → 31 health zones with the rumour
  share roughly halved; four provinces past 42 days without a case.
- **Deteriorating**: only **11%** of new confirmed cases from known contact lists and **27%** of
  expected contacts ever identified; >1,000 contacts lost in November; two Ituri laboratories
  stopped operating and three checkpoints closed; South Kivu absent from the alert table on
  every day 1–5 Dec and Sud-Ubangi/Bas-Uélé contact indicators "not available" throughout;
  Haut-Uélé at 3 of 13 laboratories; Tshopo sampling 2 of 19 validated suspects on 4 Dec and
  taking no swab from its death alerts; two Tshopo point-of-entry suspects and a PK15 alert
  unreferable for want of an investigation team; North Kivu ambulance data 63% complete.

Bounds **held at [0.795, 0.970]**: the lower bound is not pulled up because the insecurity
escalation of §4.6 is real, is unquantified and lands at the anchor.

### 5.4 `harm_D` = 0.997 [0.965, 0.9998]

- **Thirty-five** consecutive reporting days with the +314 Ituri block out of the count.
- **Ituri's organic trajectory is +244 past the harmonised figure** (3,994 at 5 Dec against the
  3,750 highlighted on 30 Oct), with no step change on any of the six narrated days.
- **ECDC reproduces the series nationally AND provincially** (12,484 / 6,162, Ituri 3,932, all
  the 1 December rows) — the first provincial-level external match, which is why the lower bound
  tightens 0.960 → **0.965**, now comfortably above the 0.9528 that a wholly-real block would
  imply.
- Bloomberg's independent weekly reconstruction (280 confirmed deaths for 27 Nov – 3 Dec) also
  reproduces the series exactly.

Kept below 1.000 because suspected cases and deaths are still reported as temporarily excluded
pending data standardisation with totals expected to change; because Ituri's 493 "to be
allocated" confirmed deaths have not moved since 16 October; because **Africa CDC's 3 December
briefing figures (≈12,515 / 6,166) match no series row** (asserted in code); because tolls
circulating in early December span roughly two weeks of lag, mostly unflagged; and because ECDC
still describes the figures as under continuous review and harmonisation. The median of 0.997
corresponds to ever-reported deaths of 6,332/0.997 = **6,351**, i.e. about **one sixteenth** of
the block (or an equivalent amount of unconsolidated data elsewhere) still treated as real,
against one thirteenth last round. The posterior effect is bounded: case factor ×2.20 at
`harm_D` = 0.9998, ×2.21 at base, ×2.25 at 0.953; death factor ×1.54–×1.56 throughout.

### 5.5 `c_true` = 0.365 [0.265, 0.500] — held for a ninth round

- Under-ascertainment-**adjusted** BDBV CFR (the only benchmark that *is* `c_true`): 31.4%
  pre-intervention, 25.1% post (EID 2026). Pooled historical BDBV 32.8% (25.8–40.2).
- Internal anchor, **still not refreshed in six weeks**: Africa CDC's end-October health-worker
  figures — the best-ascertained, earliest-treated subgroup — 63/397 = 15.9% on the data of
  25 Oct. A **lower** bound on the population CFR, carried by the 0.265 tail.
- **Upper side**: epiforecasts' structural infection CFR in the 8 Dec build is 0.46–0.57 (60%
  CrI, geometric centre 0.512), still above the whole published BDBV benchmark range, so it is
  admitted at the `hi` bound only.
- **Coherence check, and it still lands.** Imperial/INRB put national infection detection at 46%
  on the data of 8 Nov. The repo series for that date is 10,990 cases / 5,354 deaths, so their
  figure implies **23,891 infections**; this model's death channel implies
  (5,354/0.997)/0.644 = **8,340** true deaths; the implied **infection fatality ratio is
  8,340/23,891 = 0.3491**. A symptomatic-case CFR must sit at or above the infection fatality
  ratio, and 0.365 does — by a slightly wider margin than last round's 0.3526. The model asserts
  and prints `OK`.
- Care-seeking evidence from inside the outbreak is, if anything, **worse**: 11% of new confirmed
  cases from known contact lists; about half of investigated living suspects still not reaching
  a centre; post-mortem and repeat samples testing positive two to four times as often as new
  samples from the living; and a Kisangani clinician describing early symptoms taken for
  malaria, self-medication, recourse to unlicensed facilities for cost and non-disclosure of
  exposure. That argues `c_true` is *lower* than 0.365, i.e. the case factor *higher*. No
  benchmark has moved, so the parameter is held and the argument is carried as an asymmetry in
  §8 rather than as a point move.

### 5.6 External likelihoods

**Case** (on 1/`rho_C`, full weight): **2.44 [1.60, 4.20]**, built by the same blend as last
round, with the weight itself a named parameter (`EXT_C_W_LIVE = 0.70`):

```
live anchors (both UPPER bounds on the symptomatic factor, because stated on INFECTIONS)
    Imperial College London WHO CC + INRB, data to 8 Nov:  1/0.46  = 2.174  (2.08 - 2.22)
    epiforecasts, data to 4 Dec, log-central of the 60% CrI:
        sqrt(22,120 x 32,170) / 12,668 = 26,676 / 12,668   = 2.106  (page: 1.5 - 3.0x)
    mean of the two                                        = 2.140   (was 2.11)
stale official statements
    WHO 3-4x (28 Aug, 115 d)  Africa CDC 3x (2 Sep, 94 d)  Yap Boum 2.5-3.3x (21 Aug, 106 d)
    mean                                                   = 3.133
blend, 0.7 live / 0.3 stale:  0.7 x 2.140 + 0.3 x 3.133    = 2.437
adopted: 2.44  (2.40 last round)
```

The whole of the +0.04 is the epiforecasts live anchor rising 2.04 → 2.11, i.e. their modelled
infection total grew faster over the fortnight than confirmed cases did. The **lower bound comes
in 1.55 → 1.60** because the page's own floor moved 1.4× → 1.5× on *infections*, and the
symptomatic factor must sit at or below the infection factor. The **upper bound is held at
4.20**: the stale official 3–4× keeps the tail open, Le Polain's statement of 23 November stands,
and the Director-General's 6 December statement that more than 95% of new cases are now in North
Kivu — where the response is least able to operate — is a reason not to narrow it. The case
likelihood keeps full weight (`EXT_C_TEMPER = 1.0`) because it rests on two sources, one of them
official and uncertainty-quantified, and because it is the only statement about the case stream.

**Death** (on 1/`rho_D(series basis)`, tempered **0.28**): built from the same 8 Dec development
build, with geometric centres of the 60% interval because the likelihood is specified on the log
scale:

```
median  sqrt(0.46 x 0.57) x sqrt(22,120 x 32,170) / 6,289 = 0.51206 x 26,676 / 6,289 = 2.17
lo 5%   0.41 x 18,602 / 6,289 = 1.21        hi 95%  0.62 x 38,353 / 6,289 = 3.78
```

The 12,668 confirmed cases of the 4 Dec cut-off are asserted against the repo series in code, and
the 6,289 deaths are read from the series for the same date because the page does not publish a
death count. Still tempered because (i) their cumulative infection count is prior-dominated;
(ii) their structural infection CFR sits above the whole published BDBV benchmark range, so the
near-equality of case and death ascertainment it implies is an identifying assumption, not a
measurement; (iii) the page reports no stream-specific ascertainment fraction and no expected
confirmed deaths, so the death stream cannot be validated; (iv) it is not independent of the case
likelihood. **Trimmed 0.33 → 0.28 this round** because (v) this is the **development** build (the
stable build still carries data to 24 November) and (vi) across the 12 fits the **deaths**
sub-fit now shows divergences (10) where it did not before — a diagnostic about exactly the
stream this likelihood targets — while the exports fit is much worse (worst R-hat 1.75, lowest
bulk ESS 6). The joint fit still passes with warnings (R-hat 1.02, bulk ESS 58, no divergences),
so the trim is modest. At the old temper of 0.33 the published numbers are unchanged to two
decimals (sensitivity table), so the choice is not load-bearing.

---

## 6. Result, and how the CSV values follow

```
deterministic medians            rho_C = 0.4668 (×2.14)   rho_D = 0.6535 (×1.53)
Monte-Carlo, likelihoods OFF     rho_C = 0.4572 (×2.19)   rho_D = 0.6486 (×1.54)
Monte-Carlo posterior            rho_C = 0.4527 (×2.21)   rho_D = 0.6439 (×1.55)   ESS 264,963/300,000
```

Deterministic arithmetic, reproducible by hand from the medians in §5:

```
channel mix = (1 − 0.666)×0.950 + 0.666×0.628 = 0.317300 + 0.418248 = 0.735548
rho_D       = 0.735548 × 0.901 × 0.986                          = 0.653451
CFR_adj(ER) = 0.5110 / 0.997                                    = 0.512543
rho_C       = (0.365 / 0.512543) × 0.653451 × (0.989 / 0.986)   = 0.466768
```

(The Monte-Carlo medians sit below the deterministic ones because the priors are asymmetric on
the logit/log scales; both are printed.)

The CSV rows are the **posterior quantiles** of `rho_C` and `rho_D` at the 5th, 10th, …, 95th
percentiles, rounded to 3 dp, with `underreporting_rate = 1 − reporting_rate` and
`underreporting_factor = 1 / reporting_rate` computed **from those rounded values** and with
the tails reversed (both transforms are decreasing). No forecast value is typed into any
script. Worked examples:

```
cases   rho_C  5th 0.3347 -> 0.335   50th 0.4527 -> 0.453   95th 0.5962 -> 0.596
        underreporting_rate   lo90 = 1 - 0.596 = 0.404   median = 1 - 0.453 = 0.547
        underreporting_factor hi90 = 1/0.335  = 2.99     median = 1/0.453  = 2.21
deaths  rho_D  5th 0.5195 -> 0.519   50th 0.6439 -> 0.644   95th 0.7619 -> 0.762
        underreporting_rate   lo90 = 1 - 0.762 = 0.238   median = 1 - 0.644 = 0.356
        underreporting_factor hi90 = 1/0.519  = 1.93     median = 1/0.644  = 1.55
```

### Why cases and deaths differ, and why they moved apart this round

The delay-adjusted fatality among **ascertained** cases is 0.5110 on the series basis and 0.5125
on the ever-reported basis — about **1.40×** the assumed true CFR among all symptomatic cases
(0.365), up from 1.39× last round. That ratio *is* the case/death ascertainment gap: a
confirmed-case series whose members die at 1.40 times the population rate is one that is missing
the milder half of the disease, and the gap widened because the window's incident CFR was 63.8%
against 50.8% the window before, with cases per day flat and deaths per day up 22%.

Mechanistically the asymmetry is structural: deaths have a dedicated **active** detection arm —
death alert → safe-and-dignified burial → post-mortem swab — with no counterpart for mild living
cases, who are reached only if they present or if a contact investigation finds them. Within
this window the asymmetry is visible directly: 1,019 burial alerts were processed in Ituri and
North Kivu alone against 250 confirmed deaths nationally; post-mortem samples carried 28–42%
positivity in North Kivu against 10–20% among new living samples; **only 11% of new confirmed
cases came from known contact lists**; and only 49.0% of *investigated* living suspects reached
a centre. The implied true CFR comes back at **0.3604**, inside the pooled BDBV benchmark of
0.258–0.402, which is the model's main internal consistency check on the split.

**Note the direction of this round's moves.** Raising `rho_out`, `resid` and `harm_D` all raise
`rho_D` and, through the coherence identity, raise `rho_C` too — the deterministic `rho_C` rises
0.4634 → 0.4668 and the unweighted Monte-Carlo median rises 0.4549 → 0.4572. The published case
rate nevertheless *falls* 0.456 → 0.453, and the whole of that is the external case likelihood
median rising 2.40 → 2.44 on the epiforecasts update. So: the **mechanism** says case
ascertainment improved slightly; the **external anchor** says it did not; and the rising apparent
CFR says the *gap* between the two streams widened. The published figure is the balance of those
three, and it is a very small net move either way.

### Implied corrected totals (context only — the CSV reports rates and factors)

- **Cases**: 12,758 / 0.453 ≈ **28,180** (90% ≈ 21,400 – 38,110).
- **Deaths**: on the ever-reported base (6,332 / 0.997 = 6,351) ÷ 0.644 ≈ **9,860**
  (90% ≈ 8,620 – 12,190). Read off the series anchor alone it is 6,332 / 0.644 ≈ 9,830.
- **Cross-check against the two live external anchors.** epiforecasts' 60% CrI on cumulative
  infections, scaled to this anchor (×12,758/12,668), is **22,280 – 32,400** with a log-central
  26,865, and 28,180 sits comfortably inside it. Imperial/INRB's 46% detection applied to this
  anchor gives **12,758/0.46 = 27,735 infections**, so our implied corrected *symptomatic* case
  total now sits about **1.6% above** it (0.8% last round). Strictly, symptomatic cases cannot
  exceed infections; the overshoot is inside the Imperial interval's own width (45–48% detection
  spans 26,580–28,350) and inside the deck's 27-day staleness, but it is a residual tension and
  has widened, so it is carried in §8.

### Posterior sensitivity (full 120k-draw re-runs, `…_sensitivity.json`)

The BASE row reproduces the CSV exactly.

| variant | case factor | death factor | implied true CFR |
|---|---|---|---|
| **BASE** | **×2.21 [1.68, 2.99]** | **×1.55 [1.31, 1.93]** | 0.361 |
| `harm_D` = 0.9998 (block spurious) | ×2.20 | ×1.56 | 0.361 |
| `harm_D` = 0.996 (last round's value) | ×2.21 | ×1.55 | 0.361 |
| `harm_D` = 0.953 (block wholly real) | ×2.25 | ×1.54 | 0.368 |
| `rho_out` at the FULL pooled swab/alert 0.678 | ×2.16 | ×1.49 | 0.355 |
| `rho_out` at the SCREEN-CONSISTENT pooled 0.742 | ×2.10 | ×1.43 | 0.348 |
| `rho_out` at the UNDAMPED family-A target 0.659 | ×2.18 | ×1.52 | 0.357 |
| `rho_out` at last round's 0.615 (family B, hold) | ×2.22 | ×1.57 | 0.362 |
| `rho_out` at the Reuters/Bunia national-scaled 0.591 | ×2.24 | ×1.60 | 0.365 |
| `rho_out` at the Mongbwalu record review 0.559 | ×2.27 | ×1.64 | 0.369 |
| `rho_out` at WHO week-46 burial completion 0.904 | ×1.95 | ×1.26 | 0.331 |
| `rho_out` at its widened floor 0.432 | ×2.43 | ×1.83 | 0.387 |
| `resid` at last round's 0.898 | ×2.21 | ×1.56 | 0.361 |
| `resid` at the undamped calibration 0.903 | ×2.20 | ×1.55 | 0.360 |
| `resid` at the test-coverage leg alone 0.899 | ×2.21 | ×1.56 | 0.361 |
| `resid` at the contact-follow-up leg alone 0.911 | ×2.20 | ×1.54 | 0.359 |
| `resid` at its lower bound 0.795 | ×2.35 | ×1.72 | 0.377 |
| `f` at last round's 0.665 | ×2.21 | ×1.55 | 0.361 |
| `f` at 0.700 (displacement pushes it up) | ×2.22 | ×1.57 | 0.362 |
| `c_true` at the pooled BDBV 0.328 | ×2.36 | ×1.52 | 0.331 |
| `c_true` at the EID adjusted 0.314 | ×2.39 | ×1.52 | 0.327 |
| `c_true` at the epiforecasts structural 0.512 | ×1.78 | ×1.65 | 0.474 |
| external case likelihood off | ×2.20 [1.52, 3.27] | ×1.55 | 0.361 |
| external case median 2.40 (last round's) | ×2.19 | ×1.55 | 0.363 |
| external case median 2.17 (Imperial/INRB only) | ×2.17 | ×1.54 | 0.363 |
| external case median 2.11 (epiforecasts only) | ×2.09 | ×1.53 | 0.375 |
| external death likelihood off (temper 0) | ×2.20 | ×1.55 | 0.360 |
| external death likelihood at full weight | ×2.22 | ×1.57 | 0.363 |
| external death temper 0.33 (last round's) | ×2.21 | ×1.56 | 0.361 |
| both external likelihoods off | ×2.19 [1.51, 3.26] | ×1.54 | 0.361 |

Deterministic single-parameter sweeps (printed by the model) span ×4.92–×1.53 on cases as
`c_true` moves across its full benchmark range, and ×1.22–×1.86 on deaths as `rho_out` moves
from WHO's week-46 completion reading to its widened floor. `c_true` and `rho_out` remain the
two parameters that matter most; the two new damping parameters are worth about ×0.03 on cases
and ×0.03–0.06 on deaths.

---

## 7. Comparison with the previous round (2026-12-01)

`prior_forecasts/` is not mounted in this run; the comparison is against
`forecasts/underreporting/2026-12-01_full.csv` in the repository.

| | 2026-12-01 (anchor 2026-11-29) | **2026-12-08 (anchor 2026-12-05)** |
|---|---|---|
| cases, reporting rate | 0.456 [0.336, 0.602] | **0.453 [0.335, 0.596]** |
| cases, factor | ×2.19 [1.66, 2.98] | **×2.21 [1.68, 2.99]** |
| deaths, reporting rate | 0.638 [0.519, 0.755] | **0.644 [0.519, 0.762]** |
| deaths, factor | ×1.57 [1.32, 1.93] | **×1.55 [1.31, 1.93]** |

**How the previous round compared with what has since been observed.** Last round made five live
bets; four can now be scored and one is pending.

1. **`harm_D` = 0.996 (the +314 Ituri block is mostly spurious).** *Vindicated again, and more
   strongly than before.* Thirty-five days out; Ituri's organic trajectory now +244 past the
   harmonised figure; and ECDC's event page reproduces the series **at provincial level** for
   the first time, while Bloomberg's independent weekly reconstruction reproduces it too.
   `harm_D` is raised to 0.997 and its floor tightened.
2. **`rho_out` = 0.615, giving back the previous round's +0.007 on the argument that the WHO leg
   had no support and the Reuters bound pointed down.** *Half wrong, in the opposite direction
   to last round's error.* The screen-consistent measure, which last round found flat, rose
   7.2% in the very next window, and the narration test failed on one of six days instead of two
   of nine. The cut was too pessimistic by roughly the amount now being restored. The
   contaminated-narration diagnosis itself was right a third time: the FULL reading's large
   jump is mostly the disappearance of under-narrated province-days, not new coverage, which is
   why the screen-consistent number is the one used.
3. **`resid` = 0.898, cut below the level the improvement started from on the grounds that the
   test-coverage level was now below its prior floor.** *Partly wrong.* Samples per confirmed
   case rose 3.9% and contact follow-up rose 2.6 points with no downward streak. But the cut was
   much smaller than this round's restoration would have been undamped, and the Africa CDC 3
   December figures show the deeper indicator — what share of cases the surveillance system
   actually finds — is still falling. `resid` is restored by only +0.003.
4. **Partially restoring the external death temper to 0.33 because the epiforecasts joint fit
   passed its convergence checks.** *Correct at the time, and now partly reversed on the same
   criterion.* The 8 December build's **deaths** sub-fit diverges, so the temper is trimmed to
   0.28. Tempering on diagnostics rather than on staleness continues to be the right criterion
   and continues to produce two-sided moves.
5. **The standing tension that the implied corrected case total sat just above the Imperial
   figure.** *Pending and slightly worse* — 28,180 against 27,735, 1.6% above (0.8% last round),
   driven by the rising apparent CFR. §8 carries it.

**What I changed, and why**

1. **Raised `rho_out` 0.615 → 0.628**, with the family-A calibration computed in code and an
   explicit, named `RHO_OUT_DAMP = 0.30`, justified by the cumulative estimand (this window is
   4% of cumulative deaths) and by last round's lesson. The undamped target and every raw
   measurement are in the sensitivity table.
2. **Raised `resid` 0.898 → 0.901**, with the contact-follow-up leg **down-weighted to 0.35**
   because Africa CDC's 3 December briefing shows it is measured on the narrowest of three
   incompatible denominators, and with an explicit `RESID_DAMP = 0.50`.
3. **Raised `harm_D` 0.996 → 0.997 and tightened its floor 0.960 → 0.965**, on the ECDC
   provincial-level match and 35 days out.
4. **Moved both external likelihoods onto the epiforecasts development build** (data to 4 Dec):
   case factor 2.40 → 2.44, death factor 2.11 → 2.17, and **trimmed the death temper 0.33 → 0.28**
   because the deaths sub-fit now diverges and this is not the stable build.
5. **Held the `f` offset, `rho_etc` and `c_true`**, and **held both low bounds** (`rho_out` 0.432,
   `resid` 0.795) against the medians rising, because the December security escalation is real,
   lands at the anchor and is unquantified.
6. **Recorded the anchor-date disagreement with the runtime frame explicitly** (§1) rather than
   silently adopting either date.

---

## 8. Main uncertainties, with their direction

- **`c_true` dominates the case factor.** Across its full benchmark range the case factor spans
  ×1.78 to ×2.39 in the full posterior and ×1.53 to ×4.92 deterministically. The care-seeking
  evidence (11% of cases from contact lists, 49% referral of investigated suspects, post-mortem
  positivity two to four times that of living suspects, the Kisangani care-pathway account)
  argues it is **lower** than 0.365 and therefore that the case factor is **understated** here.
- **`rho_out` dominates the death factor**, spanning ×1.26 to ×1.83 across its plausible
  readings. The direction of residual risk is **two-sided and unusually wide this round**: the
  measured swab channel improved (arguing the death factor is overstated) while the Reuters
  excess-mortality bound of 0.591 sits below the posterior and the December escalation is
  unquantified (arguing it is understated).
- **Is the burial-channel improvement real or compositional?** More than 95% of new cases are now
  in North Kivu, whose swab narration happened to be fuller this window. Six days cannot
  separate a genuine coverage gain from a change in which province dominates the pool. This is
  the single largest reason the move is damped, and it is the first thing the next round should
  re-test.
- **The never-alerted stage remains unmeasured.** Everything in §4.3 conditions on an alert
  having been raised. Reuters is the only evidence that speaks past it, and it measures excess
  burials rather than unalerted Ebola deaths.
- **The Imperial overshoot has widened**: implied corrected symptomatic cases (28,180) now sit
  1.6% above Imperial/INRB's implied infection total (27,735), where symptomatic cases strictly
  cannot exceed infections. It is inside that deck's stated interval and its 27-day staleness,
  but a third consecutive round without a refreshed official ascertainment figure would make it
  harder to dismiss.
- **The December security escalation is carried only in the tails.** If the evacuations, lab
  closures and displacement of 1–8 December persist, the next round's window will measure them
  directly and both medians should be expected to fall.
- **Count harmonisation is now a small but non-zero term.** The one precedent for a real
  harmonisation (22 Jul 2026) stuck immediately and permanently in the series; this one has not,
  across 35 days and two provincial-level external matches. The residual 0.003 covers the
  excluded suspected cases and deaths, Ituri's 493 unallocated deaths and Africa CDC's
  non-matching 3 December tally.

---

## 9. Self-check (executed by `…_selfcheck.py`, which re-reads the CSV from disk)

- `reporting_rate` ∈ (0,1], `underreporting_rate` ∈ [0,1), `underreporting_factor` ≥ 1 on
  **every** column of **every** row.
- Per metric the three quantities are the same distribution under the stated transforms: for
  column index *i*, `underreporting_rate[i] = 1 − reporting_rate[18−i]` (tolerance 5e-4) and
  `underreporting_factor[i] = 1 / reporting_rate[18−i]` (tolerance 5e-3), checked for the median
  and all nine bound pairs — e.g. cases: median 0.453 → 0.547 and ×2.21; `underreporting_rate`
  lo90 0.404 = 1 − 0.596 (`reporting_rate` hi90); `underreporting_factor` hi90 2.99 = 1/0.335
  (`reporting_rate` lo90). Deaths: median 0.644 → 0.356 and ×1.55; `underreporting_rate` lo90
  0.238 = 1 − 0.762; `underreporting_factor` hi90 1.93 = 1/0.519.
- Ordering `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90` on all six rows.
- Exactly **6 rows**; header matches the contract exactly and is byte-identical to
  `2026-12-01_full.csv`; no `horizon` or `days_from_anchor` column; `country` = DRC on every row;
  `anchor_date` = 2026-12-05 matches the anchor **re-derived from the series inside the
  self-check**; rates to 3 dp and factor to 2 dp.
- Case/death difference justified in §6 and consistent in sign (`rho_C` < `rho_D`, asserted).
- Every CSV value is a posterior quantile produced by
  `reasoning/code/2026-12-08_underreporting-full_model.py`; no forecast value is typed into any
  script, and the full-posterior BASE row of `…_sensitivity.py` reproduces the published medians
  and 90% bounds.
- Every current-outbreak figure traces to an in-repo file (`DRC_numerical_data_daily.csv` for all
  counts; the summary JSONs for the window indicators), and every web input is cited in §3 with a
  URL and a date, all published at or before 2026-12-08T01:00Z.
