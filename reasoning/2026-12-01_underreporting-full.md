# Current-underreporting nowcast — 2026 Bundibugyo outbreak, DR Congo

**forecast_date** 2026-12-01 · **information cutoff** 2026-12-01T01:00Z · **country** DRC
**anchor_date** 2026-11-29 · **anchor** 12,366 cumulative confirmed cases / 6,082 cumulative confirmed deaths

**Output** `forecasts/underreporting/2026-12-01_full.csv` (6 rows)
**Code**
`reasoning/code/2026-12-01_underreporting-full_model.py` (produces the CSV),
`reasoning/code/2026-12-01_underreporting-full_selfcheck.py` (re-reads and validates the CSV),
`reasoning/code/2026-12-01_underreporting-full_sensitivity.py` (full posterior re-runs),
with `…_cfr.json`, `…_diagnostics.json` and `…_sensitivity.json` written alongside.

| metric | reporting rate (median) | 90% interval | underreporting rate | **underreporting factor** | 90% interval |
|---|---|---|---|---|---|
| cases | 0.456 | 0.336 – 0.602 | 0.544 | **× 2.19** | 1.66 – 2.98 |
| deaths | 0.638 | 0.519 – 0.755 | 0.362 | **× 1.57** | 1.32 – 1.93 |

This is a **present-state nowcast keyed to `anchor_date`**: of all true BDBV cases (by symptom
onset) and deaths (by date of death) in DRC up to 2026-11-29, the share **ever** reported as
laboratory-confirmed, including reports that arrive after the anchor. It is *not* a four-week
forecast of counts, regime or spillover, and it is *not* the late-reporting task — reports
still pending are **not** underreporting here.

---

## 0. What moved this round, in one paragraph

Three things, two of them negative. First, **the first independent quantitative challenge to
the official toll** has appeared: a Reuters satellite analysis of new graves at Bunia's three
main cemeteries and Mongbwalu's main burial site (23 Nov, repeated 29 Nov) puts excess deaths
above the official Ebola tolls at every point it measured. Read as a bounding check it says
the death reporting rate is **not better** than this model assumes and the low tail must stay
open. Second, **the two signals that bought the last two rounds' marginal restorations of
`resid` have sharply reversed**: samples per confirmed case fell 10.96 → 7.83 (−28.5%), below
even the level the improvement started from, and INSP's pooled contact follow-up fell
82.5% → 78.9% with four consecutive daily declines. Third, the **epiforecasts joint fit now
passes its convergence checks**, where last round it failed them, so the external death
likelihood is partly re-weighted. The burial channel's own measurements, on the only reading
comparable across rounds, are flat. Net: cases ×2.17 → **×2.19**, deaths ×1.54 → **×1.57**.

---

## 1. Frame and anchor

`anchor_date` is **derived in code, never asserted**: the latest date on or before the cutoff
on which `data/processed/DRC_numerical_data_daily.csv` reports cumulative confirmed cases or
deaths. That is **2026-11-29**, carrying both columns, which **agrees** with the runtime
contract — the model prints `AGREES` for the date and `AGREE` for the reference counts, and
had they differed the file would have won and this paragraph would say so.

```
C_T = 12,366 confirmed cases      D_T = 6,082 confirmed deaths
crude CFR = 6,082 / 12,366 = 0.49183         (INSP SitRep N°199 prints 49.2%)
recovered (series, same date) = 3,421        suspected cases in isolation = 1,194
resolved-case CFR = 6,082 / (6,082 + 3,421) = 0.6400
outcome-known share = (6,082 + 3,421) / 12,366 = 0.7685
```

The series is monotone in both columns over all 189 usable rows and never has deaths above
cases (asserted in the model).

### 1.1 The window, and the cleanest closure yet

The anchor window is the **nine reporting days 21–29 Nov** (INSP SitReps N°191–N°199), all
narrated in `data/spread-summaries/spread_summary.json` row 0. The historical hole at
**2026-11-02** is now four weeks behind the anchor and is still handled by interpolating the
cumulative case curve onto a daily grid before differencing.

| reporting day | community (post-mortem swab) | in treatment/transit centre | total | series Δ deaths | narrated new cases | series Δ cases |
|---|---|---|---|---|---|---|
| 21 Nov (N°191) | 23 | 12 | 35 | 35 | 59 | 59 |
| 22 Nov (N°192) | 18 | 4 | 22 | 22 | 65 | 65 |
| 23 Nov (N°193) | 22 | 13 | 35 | 35 | 69 | 69 |
| 24 Nov (N°194) | 18 | 19 | 37 | 37 | 66 | 66 |
| 25 Nov (N°195) | 25 | 14 | 39 | 39 | 68 | 68 |
| 26 Nov (N°196) | 25 | 10 | 35 | 35 | 87 | 87 |
| 27 Nov (N°197) | 32 | 15 | 47 | 47 | 78 | 78 |
| 28 Nov (N°198) | 21 | 10 | 31 | 31 | 64 | 64 |
| 29 Nov (N°199) | 14 | 12 | 26 | 26 | 48 | 48 |
| **total** | **198** | **109** | **307** | **307** | **604** | **604** |

**Both narrations close exactly on all nine days** — the cleanest closure of any window so far
(last window the death split overshot by two on 16 Nov). The model asserts a zero gap on every
day for both streams, so if a future extraction drifts the script fails rather than silently
absorbing it.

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
| 3 | 0.9817 | 0.5010 |
| 4 | 0.9761 | 0.5039 |
| **5** | **0.9707** | **0.5067** |
| 6 | 0.9653 | 0.5095 |
| 8 | 0.9547 | 0.5152 |
| 10 | 0.9441 | 0.5210 |

Delay inflates the apparent CFR by only 0.5067/0.49183 = **+3.0%** at this anchor (the same as
last round — the epidemic is large and roughly flat, so recent cases are a small share of the
cumulative). The severity enrichment that drives the case estimate is therefore **not** a delay
artefact.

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
script (`rho_D` 0.643252 → 0.643252 and the `rho_C` ratio 1.041458 against the `harm_D` ratio
1.041458 across 0.960 → 0.9998).

**(d)** Every judgment call is a named parameter elicited as (median, 5th, 95th) and sampled
as a two-piece ("split") normal on the logit scale (bounded) or the log scale (positive), so
the median **and both stated bounds** are reproduced exactly even when asymmetric. Three
medians are *derived* rather than typed: `f` = g + offset, and `pre_D` / `pre_C` from the
carried-forward absolute pre-declaration blocks over the current cumulative.

**(e)** 300,000 joint Monte-Carlo draws (seed 20261201). Two external statements enter as
tempered **importance weights on the joint draw** — never on one metric alone, which would
break the coherence identity. Effective sample size 268,754 of 300,000. `scipy` is not
assumed: the regularised incomplete gamma function is implemented in plain `math`.

---

## 3. Evidence read

**In-repo (the only source of current-outbreak figures)**

- `data/processed/DRC_numerical_data_daily.csv` — the reference series (and
  `…_metadata.json`, `outdated_INSP_reports.csv`).
- `data/spread-summaries/spread_summary.json` — INSP SitReps N°191–N°199 (reporting days
  21–29 Nov 2026): daily new confirmed cases by province, the daily split of confirmed deaths
  into *community deaths confirmed by post-mortem swab* and *deaths of confirmed cases in
  treatment centres*, daily samples analysed and positivity, and the Ituri provincial
  trajectory (national record row 0; Ituri row 1; North Kivu row 8).
- `data/context-summaries/context_summary.json` — contact follow-up (idx 18), laboratory
  backlog and network (idx 29, 276), Ituri's 493 unallocated confirmed deaths (idx 67), the
  national burial roll-up (idx 70), Haut-Uélé's reporting failure (idx 150), pillar reporting
  completeness (idx 194), the alert cascade (idx 209), isolation of investigated suspects
  (idx 215), positivity (idx 265), Haut-Uélé health-system and security records (idx 402, 427),
  North Kivu health system (idx 365), security/access (idx 376, 420).
- `data/npi-summaries/npi_summary.json` — daily safe-and-dignified-burial alerts, burials
  carried out, bodies reached and bodies swabbed by province (Ituri idx 4; North Kivu idx 70;
  Haut-Uélé idx 119; Tshopo idx 112; Bas-Uélé idx 182/143).
- `data/pharma-summaries/pharma_summary.json` — reviewed; vaccination coverage bears on
  transmission, not on ascertainment completeness, so nothing from it enters the estimate.
- `data/web_research/{other_findings,effectiveness,acceptance,flexible}_summary.json` —
  **refreshed this round** (newest source date 2026-11-30).
- `data/processed/README_bdbv2026_mobility_data.md` and `data/raw/bdbv2026_mobility_data/` —
  reviewed again; the mirror is still the same static snapshot (manifest `checked_at`
  2026-07-27T00:18:32Z, OSRM matrices dated 2026-03, IDP data to 2025-12) and bears on spread,
  not on ascertainment completeness, so it enters nothing here beyond the general access
  picture.
- Prior rounds: `forecasts/underreporting/2026-11-17_full.csv`,
  `forecasts/underreporting/2026-11-24_full.csv`,
  `reasoning/2026-11-24_underreporting-full.md`,
  `reasoning/code/2026-11-24_underreporting-full_diagnostics.json` (used as a prior, not
  copied; `prior_forecasts/` is **not mounted** in this run — §7 compares against the in-repo
  files instead).

**Web (forecast context only; every figure cited with URL and date, all published ≤ cutoff)**

- **Reuters satellite excess-mortality analysis — NEW and central this round.** Reuters copy
  via The Business Standard, 23 Nov 2026,
  <https://www.tbsnews.net/world/fields-graves-hidden-deaths-reveal-scale-ebola-disaster-1611361>
  (fetched at this cutoff), and via Daily Maverick, 29 Nov 2026,
  <https://www.dailymaverick.co.za/article/2026-11-29-ebola-deaths-in-congo-exceed-6000-government-data-show/>
  (recorded in `other_findings_summary.json` idx 122 and `effectiveness_summary.json` idx 158).
  New graves in 2026 against the preceding epidemic-free year, at Bunia's three main cemeteries
  and Mongbwalu's main burial site. **Bunia: excess deaths exceeded 1,000 in early November
  against an official Bunia Ebola toll of 707 (>50% above); about 950 by September (roughly
  double the then tally); about 580 by late June. Mongbwalu: excess at the largest cemetery
  alone 25% above the official toll of more than 350 for the town and surrounding villages by
  August, with several hundred further graves at seven other cemeteries said by workers and
  officials to hold Ebola victims.** Caveats as reported: not all excess deaths are necessarily
  caused directly by Ebola (some may be indirect, e.g. people avoiding hospitals); the Bunia
  estimate is conservative because smaller burial sites were excluded; Reuters could not
  determine whether the undercount extends elsewhere; INRB's Muyembe called the early
  discrepancy logical given late detection and said estimates should be confirmed by
  cause-of-death inquiries; Africa CDC's Yap Boum called the findings broadly plausible. The
  same wire carries **WHO's Olivier Le Polain**: evidence continues to be found that a
  proportion of cases and deaths were never detected, and under-detection is likely worse in
  remote, hard-to-reach areas; and **Africa CDC data of 5 Nov 2026: more than 60% of deaths
  still occurring outside health facilities and FEWER THAN 15% of new confirmed cases coming
  from known contact lists.**
- epiforecasts **BVDOutbreakSize** rendered summary,
  <https://epiforecasts.io/BVDOutbreakSize/stable/estimates/summary> — **re-fetched at this
  cutoff**: build last updated **27 Nov 2026, data as of 24 Nov 2026**
  (`flexible_summary.json` idx 29). Cumulative infections 22,492–26,813 (30% CrI),
  20,297–29,698 (60%), 17,228–36,013 (90%), stated as "roughly 1.4–3.0 times" the **12,021**
  laboratory-confirmed cases in the same data — which matches the repo series for 2026-11-24
  exactly (asserted in code). CFR 0.49–0.55 (30%), 0.45–0.57 (60%), 0.40–0.63 (90%).
  **Convergence improved: the joint fit now PASSES with warnings (worst R-hat 1.02 against a
  1.05 threshold, lowest bulk effective sample size 60 against 100, no divergent transitions),
  where the 22 Nov build failed (R-hat 1.12, bulk ESS 17). The isolation (94 divergences),
  cases (23) and exports (bulk ESS 27) sub-fits still fail and the page still calls the
  estimates provisional.**
- **WHO Member State briefing deck, 11 Nov 2026** — *Ebola Bundibugyo Virus Disease,
  Democratic Republic of the Congo*,
  <https://apps.who.int/gb/MSPI/pdf_files/2026/11/Item1_11-11.pdf> (published 11 Nov 2026;
  recorded in `flexible_summary.json` idx 356). Modelled estimates attributed to the **WHO
  Collaborating Centre at Imperial College London with INRB**, data as of 8 Nov 2026.
  **National: 10,100 observed cumulative cases, 46% of infections detected (45–48%), Rt 1.25
  (1.09–1.42).** By operational region: Greater Bunia 55% detected (52–57), Central Ituri 45%
  (39–51), Haut-Uélé and Nia Nia 33% (29–36), Nord-Kivu 45% (43–47). **Re-checked at this
  cutoff: no newer deck and no newer agency ascertainment figure was located** (the WHO
  governing-bodies index redirects to who.int and web searches for a late-November Imperial
  figure returned only the May reports), so this remains the newest official estimate, now
  21 days old relative to the anchor.
- **WHO, third IHR (2005) Emergency Committee**: updated Temporary Recommendations published
  25 Nov 2026,
  <https://cdn.who.int/media/docs/default-source/documents/ihr/temporary-recommendations-third-bvd-ihr-ec-meeting-25112026.pdf>,
  and the accompanying news release of 27 Nov 2026,
  <https://www.who.int/news/item/27-11-2026-who-issues-updated-ebola-response-recommendations--calling-for-improved-security-and-accelerated-research>
  — **fetched at this cutoff: it carries over 12,000 cases and 5,900 deaths as of 24 Nov and
  restates NO under-ascertainment multiplier.** A third milestone in a row has passed without
  an agency repeating one. The release also states WHO has verified **at least 94 attacks on
  health care** since the PHEIC was declared (`flexible_summary.json` idx 372), against the DRC
  Health Cluster's 96 attacks for January–October 2026 (bulletin via ReliefWeb, 30 Nov 2026).
- WHO Secretariat, second IHR Emergency Committee report, published 28 Aug 2026 (indicators to
  12 Aug): *"the true size of the epidemic is 3 to 4 times larger than reflected by
  surveillance data"* — **109 days stale** at this anchor. The same report quantified that only
  about 20% of BVD cases were identified through follow-up of listed contacts
  (`flexible_summary.json` idx 151); the Africa CDC figure of 5 Nov is **below 15%**.
- Africa CDC via AP/ABC News, 2 Sep 2026, "the true number of cases may be three times the
  recorded figure" (91 days stale); Yap Boum (Africa CDC) via AP/The Canadian Press,
  21 Aug 2026, "30–40% of cases detected", i.e. ×2.5–3.3 (103 days stale). Both logged in
  `other_findings_summary.json` idx 1 with URLs.
- **WHO Disease Outbreak News 2026-DON630, 20 Nov 2026** — as of 17 Nov the 14-day average
  proportion of registered contacts seen daily was **81%** (Ituri and Haut-Uélé 86%, Nord-Kivu
  77%, Tshopo 68%, Sud-Ubangi 63%); the OCHA/SGI contextual-factors infographic of 20 Nov
  prints 81.2% independently (`flexible_summary.json` idx 151).
- **North Kivu provincial order, 26 Nov 2026** — wakes, requiem masses and memorial services
  suspended and burial attendance capped at 20 relatives; Radio Moto, 26 Nov 2026,
  <https://www.radiomoto.net/2026/11/26/nord-kivu-face-a-ebola-le-gouvernorat-interdit-les-veillees-mortuaires-et-les-messes-de-requiem-dans-toute-la-province/>,
  and Actualite.cd, 28 Nov 2026,
  <https://actualite.cd/2026/11/28/ebola-suspension-des-cultes-la-memoire-des-defunts-et-des-veillees-mortuaires-au-nord>,
  the latter giving as the stated rationale that **453 of 725 deaths in the province (62.6%)
  as of 25 Nov occurred outside treatment centres** (`acceptance_summary.json` idx 211).
- **Insecurity at and after the anchor**: Euronews/AFP, 30 Nov 2026,
  <https://www.euronews.com/2026/11/30/ebola-outbreak-kills-more-than-6000-in-dr-congo-as-violence-slows-response>,
  and AP via The Philadelphia Inquirer, 30 Nov 2026,
  <https://inquirer.com/news/nation-world/congo-ebola-outbreak-6000-dead-attacks-health-workers-hospitals-20261130.html>
  — **more than 100 killed in late-November attacks** (at least 44 civilians in Ituri; 66 in
  North Kivu including three health workers); response staff evacuated from an Ituri hospital
  after sheltering there three days; health teams blocked from reaching some communities and
  some treatment centres left short-staffed; MONUSCO patrolling Bunia and transporting health
  workers (`other_findings_summary.json` idx 126).
- **Resistance to burial teams**: ACP, 29 Nov 2026,
  <https://acp.cd/province/ebola-la-resistance-aux-mesures-barrieres-prolonge-lepidemie-a-isiro-croix-rouge/>
  — two Isiro health-zone vehicles **stoned during a safe-burial operation on 28 Nov**, forcing
  the team to flee (`acceptance_summary.json` idx 204). INSP records refusals of swabbing at
  Haut-Uélé on 29 Nov **despite the families' initial agreement**, and the stoning of a
  response vehicle.
- **Referral disincentive**: Radio Moto, 25 Nov 2026,
  <https://www.radiomoto.net/2026/11/25/les-zones-de-sante-de-butembo-et-katwa-rassurent-sur-la-bonne-evolution-de-la-riposte-contre-ebola/>
  — private facilities at Butembo and Katwa say they **lose their fee once a patient is
  transferred** to a treatment centre (`other_findings_summary.json` idx 121).
- **Counter-signals**: ACP, 30 Nov 2026,
  <https://acp.cd/province/ebola-a-beni-plus-de-guerisons-que-de-deces-dans-un-centre-de-traitement-superviseur-medical/>
  — the Beni treatment centre's medical supervisor says most patients now arrive early and
  cures outnumber deaths, with no figures and no period given (`acceptance_summary.json`
  idx 205). Logged as a single-source counter-signal.
- **Count harmonisation**: Reuters via Daily Maverick (29 Nov), AP via The Philadelphia
  Inquirer (30 Nov) and Euronews/AFP (30 Nov) all carry **12,254 confirmed cases and 6,025
  deaths**, which is the repo series' own 27 November row — though the three wires date the
  identical pair to 27 or 29 November (`other_findings_summary.json` idx 115). Contagion Live,
  22 Nov 2026,
  <https://www.contagionlive.com/view/ebola-outbreak-climbs-11-645-cases-deaths-near-5700>
  — suspected cases and deaths **temporarily excluded from the DRC's official counts pending
  data standardisation**, totals expected to change (`other_findings_summary.json` idx 117);
  nothing located since resolves it. ECDC's public event page still describes the DRC's
  confirmed cases and deaths as "under continuous review and harmonisation".
- MSF's six-month verdict, repeated at six and a half months (Radio Okapi 13 Nov, Actualite.cd
  14 Nov, AP via The Philadelphia Inquirer 30 Nov): surveillance teams chronically
  understaffed, community agents without a phone or internet to send alerts, North Kivu's
  deployment too slow and Haut-Uélé overlooked (`effectiveness_summary.json` idx 134).
- Research Square preprint, 25 Nov 2026, doi 10.21203/rs.3.rs-10656318/v1 — an early-phase
  operational field assessment giving a surveillance-cascade baseline to 10 July 2026 (678 of
  766 alerts investigated, 4,171 of 6,475 contacts followed = 64.4%); historical, not an
  anchor (`flexible_summary.json` idx 383).
- CFR benchmarks (unchanged, all external): de Padua & Akhmetzhanov, *Emerg Infect Dis*
  2026;32(10), doi 10.3201/eid3210.261175 (under-ascertainment-**adjusted** BDBV CFR 31.4%,
  95% CrI 21.8–42.8 pre-intervention; 25.1%, 16.3–34.6 post); Izudi & Bajunirwe, *J Infect
  Public Health* 2024;17(1):25–34 (pooled BDBV 32.8%, 95% CI 25.8–40.2); Boatemaa et al.,
  *BMC Infect Dis*, 9 Jul 2026 (25–51%); US CDC MMWR 11 Jun 2026 (25–50%) and 10 Sep 2026
  (32–55%); Dalziel et al. 2018 burial-swab records (0.27–0.68 early, ≥0.83 by ~6 months);
  Verheyden & Mudogo, *Int J Infect Dis*, 8 Oct 2026, doi 10.1016/j.ijid.2026.109170 (~20–38
  circulating cases at the 15 May declaration); Institute for Disease Modeling / Gates
  Foundation preprint, 5 Oct 2026 (PCR access probability 0.60 vs 0.29; infection fatality
  ratio 0.46).
- **Re-checked at this cutoff and still absent**: a serosurvey, a capture–recapture study or a
  community mortality survey for this outbreak. The Reuters analysis is the closest thing yet
  — it is excess-mortality journalism, not a cause-specific mortality survey, which is exactly
  why it is used as a bound rather than as a measurement.

**Safety boundary.** Everything used is population-level surveillance and epidemiology. Sample
counts, test positivity and swab-per-alert ratios are used **only** as aggregate
surveillance-coverage indicators. No laboratory, diagnostic, clinical-management or other
protocol-like operational detail was searched for, opened, summarised, stored or used. Seven
items in the refreshed `flexible_summary.json` / `effectiveness_summary.json` are operational
biological or clinical methodology (the EURL filovirus RT-PCR evaluation of 16 Nov, idx 348;
the RT-LAMP point-of-care assay of 12 Nov, idx 330; the extraction-free whole-blood PCR of
12 Nov, idx 331; the macaque-challenge preprint of 19 Nov, idx 344; the host-directed antiviral
preprint of 19 Nov, idx 346; the antibody-titre preprints of 23 and 25 Nov, idx 345 and 367;
and the clinical-management change at Beni, effectiveness idx 160); they were deliberately
**not** opened, summarised or used, and nothing of that kind appears in the code. Every web
fetch made this round carried an explicit instruction to return only high-level
epidemiological figures and to exclude laboratory, diagnostic, clinical or protocol detail.

---

## 4. The anchor window, signal by signal (21–29 Nov 2026)

All arithmetic below is executed in the model script and printed when it runs.

### 4.1 Death-location split

See the table in §1.1.

- **Incident community share** = 198/307 = **0.6450**, essentially identical to the 0.6459 of
  15–20 Nov and on the thirteen-window mean of 0.652. Twelve-window history: 0.760, 0.683,
  0.617, 0.629, 0.704, 0.644, 0.647, 0.600, 0.668, 0.643, 0.596, 0.646, now **0.645**. The
  series keeps oscillating about a flat level; this model does not chase the weekly number.
- **Cumulative community-equivalent share** `g` = (0.615907 × 5,775 + 198.00) / 6,082 =
  **0.617373**, carried forward from last round's g = 0.615907 at 5,775 deaths. Because the
  narration closes exactly, the community-equivalent increment needs no scaling this window
  (198.00 narrated = 198.00 on the series basis).
- **Two external cross-checks, both about *confirmed* deaths and so comparable with `g`
  rather than with `f`, and both land on it**: North Kivu's own provincial figure of
  **453/725 = 62.5% outside treatment centres** as of 25 Nov, and **Africa CDC's "more than
  60%"** on the data of 5 Nov. WHO's two-thirds statement of 18 Nov sits a little above, which
  is the sign of the `f` offset. AP's one-third figure of 15 Nov still points the other way and
  is logged as an unresolved discrepancy.
- The **counted-but-outside** middle category is unchanged in kind: a death of a *known*
  patient in a non-compliant facility is labelled a community death but is **counted**, which
  is what caps the `f` offset.

### 4.2 The 29 October Ituri harmonisation — now effectively resolved

- SitRep N°169 (30 Oct) raised Ituri's cumulative deaths 3,436 → 3,750 (highlights; 3,769 in
  the provincial table) after a harmonisation covering 97% of the province's health zones,
  taking the nation to 5,372 and the CFR to 51.6%; N°170 (31 Oct) reverted. The block has now
  been out of the count for **twenty-nine** reporting days.
- **Ituri's organic trajectory has run past the harmonised figure by +154 with no step
  change** — 3,832 (23 Nov), 3,843, 3,854, 3,863, 3,879, 3,895, **3,904 (29 Nov)** against the
  3,750 highlighted on 30 Oct. A harmonisation that was real *and still missing* would have had
  to be re-applied long ago.
- **External tallies match the series exactly**: Reuters/Daily Maverick (29 Nov), AP/Inquirer
  (30 Nov) and Euronews/AFP (30 Nov) all carry 12,254 / 6,025, which is the series' 27 November
  row.
- If the block were real, ever-reported deaths at the anchor would be 6,082 + 314 = **6,396**
  and the series would carry 6,082/6,396 = **0.9509** of them. That is the floor of `harm_D`.

### 4.3 Post-mortem swabbing of death alerts — and the test, re-run on nine days

**The falsifiable test.** A community death enters the series only as a death confirmed by
post-mortem swab, so on any reporting day the national narrated swab total must be at least the
day's confirmed community deaths. The model computes both and prints the comparison:

| day | national narrated swabs (excl. Bas-Uélé) | confirmed community deaths | verdict |
|---|---|---|---|
| 21 Nov | 60 (60) | 23 | ok |
| 22 Nov | 60 (60) | 18 | ok |
| 23 Nov | 45 (44) | 22 | ok |
| 24 Nov | 77 (77) | 18 | ok |
| **25 Nov** | **15 (15)** | **25** | **FAIL** |
| 26 Nov | 39 (17) | 25 | ok on the full tally; the Ituri 17 alone would not clear it |
| 27 Nov | 91 (88) | 32 | ok |
| 28 Nov | 72 (61) | 21 | ok |
| **29 Nov** | **5 (5)** | **14** | **FAIL — narration absence** |

25 November is arithmetically impossible. 29 November fails for a different reason, which the
model asserts: **neither Ituri nor North Kivu published a swab count at all that day** (both
publish burials only), so it is a narration *absence*, not a measured collapse, and no
province-day of it enters the swab ratio.

A **province-level screen** — a province whose narrated swabs fall below a quarter of its own
burials carried out that day — flags **Ituri on 25, 26 and 27 Nov** (9 swabs against 48
burials; 17 against 69; 5 against 59) and **North Kivu on 21 and 25 Nov** (5 against 72; 1
against 52). Both the test and the screen are asserted in code.

**The reading that is comparable across rounds.** Last round's "ROBUST" dropped only the days
the *national* test rejected, and that rule drops two of six days there but one of nine here,
so the two numbers are not like for like. The **screen-consistent** rule — drop every
province-day the screen flags — applied to both windows is the comparable one, and
recomputing last window on it reproduces its own published ROBUST2 of 0.6866 exactly.

| measure | 21–29 Nov | 15–20 Nov |
|---|---|---|
| Ituri swabs / alert, FULL | 180/492 = **0.366** | 0.440 |
| Ituri swabs / alert, SCREEN-CONSISTENT | 149/237 = **0.629** | 0.697 |
| Ituri safe burials / alert | 523/739 = **0.708** | 0.726 |
| North Kivu swabs / alert, FULL | 219/439 = **0.499** | 0.515 |
| North Kivu swabs / alert, SCREEN-CONSISTENT | 213/278 = **0.766** | 0.738 |
| North Kivu safe burials / alert | 507/604 = **0.839** | 0.821 |
| **Ituri + North Kivu burials / alert** | **1,030/1,343 = 0.767** | 0.769 |
| Haut-Uélé swabs / alert | 9/12 = **0.750** | 0.688 |
| Tshopo swabs / alert | 4/15 = **0.267** | 0.200 |
| Bas-Uélé swabs / alert | 26/6 = 4.33 (see below) | 0.500 |
| **Four-province pooled, FULL** | **412/958 = 0.430** | 0.470 |
| **Four-province pooled, national-test ROBUST** | **0.498** | 0.621 |
| **Four-province pooled, SCREEN-CONSISTENT** | **375/542 = 0.692** | **0.687** |
| WHO national burial **completion** (weekly) | **no update at this cutoff** | 1,226/1,356 = 0.904 (wk 46) |

Reading:

- **On the only cross-round-comparable rule, the burial channel is FLAT: 0.687 → 0.692.** The
  headline FULL reading falls 0.470 → 0.430, but the whole of that fall is carried by the three
  Ituri and two North Kivu province-days the screen rejects, so it measures narration, not
  coverage.
- **Burials per alert are flat across the two burden provinces combined** (0.769 → 0.767):
  Ituri eased 0.726 → 0.708 while North Kivu improved 0.821 → 0.839.
- **WHO's independent weekly completion measure has NO UPDATE** — the newest WHO external
  situation report in the repo is report 27 (data to 15 Nov). Last round's +0.007 restoration
  rested partly on that measure being flat at a higher level; this round it carries no fresh
  information.
- **Bas-Uélé is excluded from the pool and reported separately**, because its narrated swabs
  (26) exceed its alerts (6): it is doing mass swabbing in Buta and Ganga that is not tied to
  the safe-burial alert pipeline, while carrying out **no burial at all on 23, 26 and 27 Nov**,
  INSP citing low reporting of community death alerts and low community engagement.
- **Haut-Uélé's 27 November line is excluded as unusable** and the exclusion is asserted in
  code: it prints "58 of its 71 alerts (72%) … 14 postponements", but 58/71 = 81.7% not 72%,
  71 alerts is more than eight times the province's own median over the window (4), and the
  printed percentage and the 14 postponements reproduce **Ituri's** row for the same day
  exactly (59 of 81 = 72%, 14 postponements). It is logged as a data-quality signal, not used
  as a measurement.
- **Recoveries**: Tshopo completed 11 of 15 alerts on 27 Nov and 7 of 7 on both 28 and 29 Nov
  after a window of near-total failure; Ituri's laboratory network was back to 15 of 15 on
  28 Nov.
- **Against**: two of Ituri's fifteen laboratories were **suspended for insecurity** (Nizi on
  24 Nov, Lita on 25 Nov); Tshopo's Ebola sample-transport circuit was disrupted on 22 and
  23 Nov by the withdrawal of its dedicated vehicle; burial-team vehicles were **stoned at
  Isiro on 28 Nov**; families at Haut-Uélé **refused swabbing on 29 Nov after initially
  agreeing**; in North Kivu bodies were again left neither swabbed nor secured (21, 23 and
  29 Nov) and body bags were refused at Kalunguta, Musienene and Mutwanga.

### 4.4 The Reuters excess-mortality bound — how it is used

Excess mortality = direct Ebola deaths + indirect deaths, so an excess-to-official ratio is an
**upper** bound on the death reporting rate in that place. The model computes and prints:

```
Bunia      official 707  vs  excess > 1,000   ->  local death reporting rate <= 0.707
           (Reuters calls its own Bunia estimate conservative, which pushes the bound DOWN)
scaled to national by the Imperial/INRB regional detection ratio 0.46/0.55 = 0.836
                                                                 ->  0.707 x 0.836 = 0.591
Mongbwalu  largest cemetery alone 25% above the official toll    ->  <= 1/1.25 = 0.800
           several hundred further graves at seven other cemeteries push it lower
           this outbreak's own Mongbwalu record review            =   57/102 = 0.559
```

The scaling step is the one judgment: Bunia is the best-served operational region (Imperial/INRB
put Greater Bunia at 55% of infections detected against 46% nationally), so a Bunia reading must
be deflated before it can be read nationally. The result, **0.591, sits BELOW this model's
posterior `rho_D` of 0.638**, which is why the move this round is a cut on the low side rather
than a restoration, and why the low tail of `rho_out` is widened rather than narrowed. It is a
bound, not a calibration, because excess mortality in this setting demonstrably contains
indirect deaths — the same repo records maternal mortality **doubling** in Ituri
(`other_findings_summary.json` idx 12) and whole health areas closed to all care.

### 4.5 National surveillance throughput — the net has narrowed sharply

| indicator | 21–29 Nov | 15–20 Nov |
|---|---|---|
| samples analysed/day (published days) | **525.7** (9 of 9 days) | 575.2 (4 days) |
| pooled positivity | **12.8%** (604/4,731) | 9.1% |
| **samples per confirmed case** | **7.83** | 10.96 (**−28.5%**) |
| alerts notified/day (published days) | 3,167 | 3,494 |
| alert verification | **100%** on all published days | 100% |
| alert → validated-suspect rate | **11.1%** | 12.9% |
| investigation of validated suspects | **100.0%** | 100.0% |
| referral of investigated suspects | **49.3%** (518/1,051) | 53.1% |
| INSP pooled contact follow-up | **78.9%** (268,428/340,344) | 82.5% |
| suspects in isolation/day (series column) | **1,399** | 1,834 |

Reading:

- **Samples per confirmed case fell 28.5%, and the fall is not a composition artefact.**
  Throughput fell (526/day against 575) *and* positivity rose (9.1% → 12.8%), so the net is
  genuinely narrower per case found. This is the most direct available indicator of the
  "suspects never tested" component, and it is now **below the 9.08 of 8–14 Nov, the window
  from which the two-round improvement started**.
- **Contact follow-up fell 3.6 points with four consecutive daily declines** (85.1% on 24 Nov
  → 82.1% → 79.2% → 77.6% → 74.4% on 28 Nov), North Kivu at 71.5% on 29 Nov, and part of the
  29 Nov recovery to 77.8% rests on the contact denominator falling by about 7,100 in a single
  day (45,944 → 38,832, mainly Ituri 25,268 → 16,447). WHO's weekly measure, the comparable
  one, has no update; its last reading was 82.9% for week 46 and the DON gives an 81% 14-day
  average to 17 Nov.
- **Active case-finding is weak and getting weaker.** Africa CDC's data of 5 Nov put **fewer
  than 15%** of new confirmed cases as arising from known contact lists, against the ~20% the
  August Emergency Committee report quantified.
- **Post-mortem samples continue to test positive about twice as often as samples from living
  suspects** on every published day (North Kivu 32–34% against 13–14%; Ituri 15–18% on new
  living samples) — INSP's own evidence that a large share of infections is ascertained only at
  or after death.
- **Against**: alert verification and investigation of validated suspects were 100% throughout,
  and alert volume recovered to 3,492 on 29 Nov with North Kivu's return to the table.

### 4.6 Reporting completeness, laboratories and insecurity — the counterweight

- **North Kivu was absent altogether from the national alert table on 28 Nov**; the table
  covered six or seven of the eight affected provinces on every published day, with South Kivu
  absent throughout and Sud-Ubangi's contact indicators persistently "not available".
- **Haut-Uélé still runs three of its thirteen laboratories (23%)** on every published day;
  its point-of-entry completeness ran 57–81%; six points of entry could not transmit on 22 Nov
  for want of network; none of the nine community alerts notified at Watsa and Pawa had been
  resolved by the end of 22 Nov.
- **Tshopo's point-of-entry completeness collapsed 100% → 56% on 29 Nov**; its sample-transport
  circuit was disrupted on 22 and 23 Nov.
- **Nord-Ubangi** still has a single functional testing platform and samples under analysis in
  the health zones; **Bas-Uélé's** laboratory line of 27 Nov is internally inconsistent.
- **Insecurity has moved from background to operational**: more than 100 killed in
  late-November attacks across Ituri and North Kivu, response staff evacuated from an Ituri
  hospital after three days sheltering, health teams blocked from some communities, some
  treatment centres short-staffed, MONUSCO transporting health workers in Bunia; 94–96 verified
  attacks on health care. Lwemba (Ituri) and Bafwasende (Tshopo) remain shut — Bafwasende for
  over a month, with a provincial delegation preparing but not achieving a restart.
- **Data-consolidation flags**: Ituri's 493 confirmed deaths "to be allocated" are unchanged
  since 16 October; suspected cases and deaths are reported temporarily excluded from official
  counts pending data standardisation; three wires dated the identical 12,254/6,025 pair to two
  different cut-offs.

### 4.7 Signals the permitted evidence does not let me assess

- **The never-alerted stage** — the share of true BDBV deaths that never generate a death alert
  at all — still has **no direct measurement with a denominator**. Every ratio in §4.3
  conditions on an alert having been raised. The Reuters analysis is the first evidence that
  speaks to it at all, but it measures *excess burials*, not *unalerted Ebola deaths*, and the
  two differ by the indirect-mortality term, which is unmeasured.
- **The national death-alert count is uninterpretable this window**: it is published on only
  two days (108 on 28 Nov with North Kivu absent altogether, 56 on 29 Nov against 26 confirmed
  deaths that day — an implausible yield), so the 82/day against last window's 144/day cannot
  be read as a real fall.
- **No serosurvey, capture–recapture study or community mortality survey** exists for this
  outbreak (re-checked on the web at this cutoff).
- **Asymptomatic / paucisymptomatic infection** is not measurable here; it is why both live
  external anchors — which are stated on *infections* — are treated as **upper** bounds on the
  symptomatic-case multiplier.
- **Why the swab narration failed on 25 Nov** cannot be resolved: a narration gap and a real
  one-day interruption would look identical in these summaries.
- **The Imperial/INRB deck's own denominator** (10,100 observed cumulative cases at 8 Nov)
  does not match the repo series for the same date (10,990), an unexplained 8% shortfall. Only
  the *proportion* detected is used, never the implied absolute.

---

## 5. Parameters — every judgment call, its value and what it rests on

Each is (median, 5th, 95th). Changes against 2026-11-24 are stated explicitly.

| parameter | 2026-11-24 | **2026-12-01** | why |
|---|---|---|---|
| `f` true share of deaths outside the ETC/transit network | 0.664 [0.577, 0.750] | **0.665 [0.577, 0.750]** | derived as g + 0.048; g 0.6159 → 0.6174; offset held |
| `rho_etc` capture of in-network deaths | 0.950 [0.888, 0.988] | **0.950 [0.888, 0.988]** | the split closes exactly on all nine days; held |
| `rho_out` capture of out-of-network deaths | 0.622 [0.440, 0.795] | **0.615 [0.432, 0.788]** | last round's restoration given back (§5.2) |
| `resid` residual national reporting loss | 0.911 [0.812, 0.975] | **0.898 [0.795, 0.970]** | **the round's main move** — test coverage and contact follow-up both sharply reversed (§5.3) |
| `harm_D` count harmonisation | 0.994 [0.955, 0.9997] | **0.996 [0.960, 0.9998]** | 29 days out, Ituri +154 past the harmonised figure, wires match the series exactly |
| `pre_D` pre-declaration block, deaths | 0.984 [0.962, 0.996] | **0.985 [0.965, 0.996]** | same absolute block (91.1 deaths; 24.2–222.7) over a larger cumulative |
| `pre_C` pre-declaration block, cases | 0.988 [0.969, 0.997] | **0.989 [0.971, 0.997]** | same absolute block (143.6 cases; 39.9–368.7) |
| `c_true` true CFR among all symptomatic cases | 0.365 [0.265, 0.500] | **0.365 [0.265, 0.500]** | held for an eighth round |
| `CFR_adj` (series basis) | 0.5056 [0.4996, 0.5208] | **0.5067 [0.5010, 0.5210]** | recomputed from the series at this anchor |
| external **case** factor 1/rho_C | 2.40 [1.60, 4.20] | **2.40 [1.55, 4.20]** | same blend (2.41); lower bound follows the page's 1.5× → 1.4× |
| external **death** factor 1/rho_D(series) | 2.18 [1.22, 3.88] | **2.11 [1.17, 3.84]** | rebuilt from the 27 Nov epiforecasts build (data to 24 Nov) |
| external death temper | 0.25 | **0.33** | **partly restored** — the joint fit now passes its convergence checks |
| external case temper | 1.0 | **1.0** | unchanged |

### 5.1 `f` = 0.665 [0.577, 0.750] — **derived**, not typed

`F_MED = round(g + F_OFFSET, 3)` with `F_OFFSET = 0.048` held, so f = 0.617373 + 0.048 = 0.665.
Because `rho_out < rho_etc`, the **observed** community share is a *lower* bound on the true
share — the missed deaths are disproportionately the outside ones — so the median sits above
`g`. North Kivu's own 62.5% (25 Nov), Africa CDC's ">60%" (5 Nov) and WHO's two-thirds (18 Nov)
all sit at or above `g` = 0.617 and are consistent with the sign.

The offset is held because the counterweight is unchanged in kind — a death of a known patient
cared for outside a compliant structure is labelled a community death but is **counted** — and
because raising the offset while cutting `rho_out` would double-count the same deterioration.

Pushing f up this round: response staff evacuated from an Ituri hospital and health teams
blocked from some communities (AFP/AP, 30 Nov); burial-team vehicles stoned at Isiro (28 Nov);
swabbing refused at Haut-Uélé despite initial family agreement (29 Nov); Lwemba and Bafwasende
still shut; Mandima still has no standard treatment centre despite about 710 confirmed cases
(civil society via `effectiveness_summary.json` idx 162, 29 Nov); and private clinics at
Butembo and Katwa report a financial reason not to transfer patients.

**The pro-cyclicality caveat recorded in earlier rounds still applies** (deriving f from g is
mildly pro-cyclical because g falls when `rho_out` falls). This round g rose while `rho_out`
was cut, so the drift works against the move rather than amplifying it; the posterior is
identical to three decimals at last round's f = 0.664 (sensitivity table, §6).

### 5.2 `rho_out` = 0.615 [0.432, 0.788] — the restoration given back

Sized by the same calibration method as last round, with a third family added:

```
A  screen-consistent pooled family:  0.622/0.6866 = 0.9059  ->  0.9059 x 0.6919 = 0.627
                                     (the measure is FLAT, so this family says HOLD)
B  WHO completion family:            no update at this cutoff -> says HOLD at 0.622
C  Reuters / Bunia family (NEW):     0.707 x (0.46/0.55) = 0.591 national-equivalent,
                                     on a measure that is itself an UPPER bound
value adopted: 0.615  (-0.007 on 0.622, i.e. exactly last round's restoration given back)
```

Why cut at all, when A and B say hold:

- **Last round's restoration had two legs and one is gone.** The contaminated-INSP leg is still
  valid, and the screen-consistent measure being flat means no *further* restoration is earned
  by it. The second leg — WHO's independent completion measure flat at a *higher* level — has
  no update at this cutoff, so it supports nothing new.
- **Family C is new, independent and points down**: 0.591 against this model's posterior
  `rho_D` of 0.638, with Mongbwalu's reading and this outbreak's own Mongbwalu record review
  (0.559) lower still.
- **Insecurity has moved from background to operational in the death-detection channel
  itself**: two Ituri laboratories suspended, Tshopo's sample transport withdrawn, burial-team
  vehicles stoned, swabbing refused after agreement, bodies left unswabbed and unsecured in
  North Kivu, Bas-Uélé carrying out no burial at all on three of the nine days.

Why no larger cut:

- The screen-consistent swab ratio is **flat** and burials per alert across the two burden
  provinces are **flat** (0.769 → 0.767), with North Kivu's own completion *improving*.
- North Kivu's governor suspended wakes, requiem masses and memorial services and capped burial
  attendance at 20 relatives on 26 Nov — a measure aimed exactly at the channel.
- Tshopo's burial completion recovered and Ituri's laboratory network returned to 15 of 15.
- Family C is a *bound*, not a measurement: it contains indirect mortality, and in a setting
  where maternal mortality has doubled and whole health areas are closed to all care, the
  indirect term is not small.

Bounds: the **lower** bound goes back out 0.440 → **0.432**, because the Reuters evidence
re-opens the low tail that was narrowed last round on the "the FULL reading is contaminated"
argument; the **upper** bound comes in 0.795 → **0.788**, because the ~90% safe-burial claim is
now a fortnight old and WHO's completion measure has not been refreshed.

Cross-checks printed by the model:

- **Internal-consistency inversion** (cumulative): `rho_out = [g/(1−g)]·[(1−f)/f]·rho_etc`
  = (0.6174/0.3826)·(0.335/0.665)·0.950 = **0.772**. Essentially unchanged for a fifth round.
  It remains a **standing tension** ~0.16 above the prior median: the inversion assumes the two
  channels differ only in capture, whereas the out-of-network pool also contains deaths of
  already-known confirmed patients (counted without a post-mortem swab), which biases it
  upward. Reported, not adopted. The incident-window version gives 0.869.
- **Posterior closure**: the posterior `rho_D` implies `(1−f)rho_etc + f·rho_out = 0.7213`,
  i.e. `rho_out = 0.606` at the prior `f` and `rho_etc` — close to the 0.615 prior median, so
  the likelihoods are not fighting the mechanism.
- **Floor**: Mongbwalu retrospective record review, 57/102 = 0.559.
- **External benchmark**: Dalziel et al. 2018, 0.27–0.68 early, ≥0.83 by ~6 months.

### 5.3 `resid` = 0.898 [0.795, 0.970] — the round's main move

`resid` covers provinces or pillars not transmitting, suspects never tested, and records never
consolidated into the national series. It **excludes** the Ituri harmonisation block, which
`harm_D` carries separately, so the two are not double counted.

The two signals that bought the +0.003 restorations of the last two rounds have **sharply
reversed**, and the cut is calibrated to them rather than asserted:

```
test coverage:       loss scaled by (10.96/7.83)^0.3 = 1.106 -> 0.089 x 1.106 = 0.0984
                                                              -> resid 0.902
contact follow-up:   loss scaled by (1-0.789)/(1-0.825) = 1.206 -> 0.089 x 1.206 = 0.1073
                                                              -> resid 0.893
mean of the two                                                -> resid 0.897
moderated upward by alert verification and investigation both holding at 100%
value adopted: 0.898  (-0.013 on 0.911)
```

The exponent 0.3 on the test-coverage ratio is the one free choice: the full proportional
scaling (α = 1) would give resid 0.876, which overstates a nine-day move, while α = 0 would
ignore the signal entirely; 0.3 is the same damping the earlier rounds applied implicitly when
a +20.6% improvement bought only +0.003. The sensitivity table carries both calibration
endpoints (0.902 and 0.893) and shows the posterior spans ×2.18–×2.19 on cases and ×1.56–×1.57
on deaths across them, so the choice is not load-bearing.

- **Deteriorating**: samples per confirmed case 10.96 → **7.83 (−28.5%)**, below the 9.08 of
  the window the improvement started from, with positivity *rising* 9.1% → 12.8%; INSP pooled
  contact follow-up 82.5% → **78.9%** with four consecutive daily falls and North Kivu at
  71.5%; referral of investigated suspects 53.1% → **49.3%**; the alert→suspect validation rate
  12.9% → 11.1%; **North Kivu absent altogether from the national alert table on 28 Nov**; two
  Ituri laboratories suspended for insecurity; Tshopo's sample transport withdrawn and its
  point-of-entry completeness collapsing 100% → 56%; Haut-Uélé still at 3 of 13 laboratories;
  more than 100 killed in late-November attacks with teams evacuated and blocked.
- **Improving**: alert verification 100% and investigation of validated suspects 100% on every
  published day; Ituri's laboratory network back to 15 of 15 on 28 Nov; Tshopo acquired a PCR
  thermocycler; alert volume recovered with North Kivu's return on 29 Nov.

The standing lesson — *a one-window throughput move is not an ascertainment trend* — is why the
cut is −0.013 and not −0.035. What justifies a cut larger than simply giving back the +0.003 is
that the **level** of the most direct indicator is now below where the two-window improvement
began, so this is not noise around a flat level but a return to, and past, the prior floor.
Bounds widen downward 0.812 → 0.795 (insecurity has begun to interrupt operations directly) and
come in slightly at the top 0.975 → 0.970.

### 5.4 `harm_D` = 0.996 [0.960, 0.9998]

- **Twenty-nine** consecutive reporting days with the +314 Ituri block out of the count.
- **Ituri's organic trajectory has run past the harmonised figure by +154** (3,904 at 29 Nov
  against the 3,750 highlighted on 30 Oct), with no step change on any of the seven narrated
  days.
- **Three independent wires carry the series exactly**: Reuters/Daily Maverick (29 Nov),
  AP/Inquirer (30 Nov) and Euronews/AFP (30 Nov) all give 12,254 / 6,025, the series' own
  27 November row.
- The one precedent for a harmonisation that *was* real (22 Jul 2026, Ituri and North Kivu
  databases integrated: cases 2,536 → 2,905, deaths 1,033 → 1,269) stuck immediately and
  permanently in the repo series.

Kept below 1.000 because suspected cases and deaths are reported temporarily excluded pending
data standardisation with totals expected to change; because Ituri's 493 "to be allocated"
confirmed deaths have not moved in six weeks; because the wires misdate the same pair of
figures by two days; and because ECDC still describes the figures as under continuous review
and harmonisation. The median of 0.996 corresponds to ever-reported deaths of 6,082/0.996 =
**6,106**, i.e. about **one thirteenth** of the block (or an equivalent amount of
unconsolidated data elsewhere) still treated as real, against one ninth last round. The
posterior effect is bounded: case factor ×2.18 at harm_D = 1.000, ×2.19 at base, ×2.23 at
0.951; death factor ×1.56–×1.57 throughout.

### 5.5 `c_true` = 0.365 [0.265, 0.500] — held for an eighth round

- Under-ascertainment-**adjusted** BDBV CFR (the only benchmark that *is* `c_true`): 31.4%
  pre-intervention, 25.1% post (EID 2026). Pooled historical BDBV 32.8% (25.8–40.2).
- Internal anchor, **still not refreshed in five weeks**: Africa CDC's end-October health-worker
  figures — the best-ascertained, earliest-treated subgroup — 63/397 = 15.9% on the data of
  25 Oct. A **lower** bound on the population CFR, which the 0.265 tail carries.
- **Upper side**: epiforecasts' structural infection CFR is 0.45–0.57 (60% CrI), log-central
  0.506, still above the whole published BDBV benchmark range, so it is admitted at the `hi`
  bound only.
- **Coherence check, and it still lands.** Imperial/INRB put national infection detection at
  46% on the data of 8 Nov. The repo series for that date is 10,990 cases / 5,354 deaths, so
  their figure implies **23,891 infections**; this model's death channel implies
  (5,354/0.996)/0.638 = **8,425** true deaths; the implied **infection fatality ratio is
  8,425/23,891 = 0.3526**. A symptomatic-case CFR must sit at or above the infection fatality
  ratio, and 0.365 does — by a narrower margin than last round's 0.348, which the model asserts
  and prints `OK`.
- Care-seeking evidence from inside the outbreak is, if anything, **worse** this window:
  referral of investigated suspects fell to 49.3%; **fewer than 15%** of new confirmed cases
  came from known contact lists (Africa CDC, data of 5 Nov) against ~20% in August; post-mortem
  samples continued to test positive about twice as often as samples from the living. That
  argues `c_true` is *lower* than 0.365, i.e. the case factor *higher*. No benchmark has moved,
  so the parameter is held and the argument is carried as an asymmetry in §8 rather than as a
  point move.

### 5.6 External likelihoods

**Case** (on 1/`rho_C`, full weight): **2.40 [1.55, 4.20]**, median held. Same construction as
last round:

```
live anchors (both UPPER bounds on the symptomatic factor, because stated on INFECTIONS)
    Imperial College London WHO CC + INRB, data to 8 Nov:  1/0.46  = 2.17  (2.08 - 2.22)
    epiforecasts, data to 24 Nov, log-central:  24,562/12,021 = 2.04  (page: 1.4 - 3.0x)
    mean of the two                                              = 2.11
stale official statements
    WHO 3-4x (28 Aug, 109 d)  Africa CDC 3x (2 Sep, 91 d)  Yap Boum 2.5-3.3x (21 Aug, 103 d)
    mean                                                         = 3.13
blend, 0.7 live / 0.3 stale:  0.7 x 2.11 + 0.3 x 3.13             = 2.41
adopted: 2.40  (held)
```

The lower bound comes in 1.60 → **1.55** because the epiforecasts page's own floor moved
1.5× → 1.4× on *infections*, and the symptomatic factor must sit at or below the infection
factor. The upper bound is **held at 4.20**: the stale official 3–4× keeps the tail open, and
Le Polain's statement of 23 November that evidence continues to be found of undetected cases
and deaths — with under-detection likely worse in remote areas, which is where the outbreak is
now spreading — is a reason not to narrow it. **The third Emergency Committee's updated
Temporary Recommendations (25 Nov) and WHO's accompanying news release (27 Nov) restate no
multiplier**, so a third natural milestone has passed without an agency repeating one. The case
likelihood is kept at full weight (`EXT_C_TEMPER = 1.0`) because it rests on two sources, one
of them official and uncertainty-quantified, and because it is the only statement about the
case stream.

**Death** (on 1/`rho_D(series basis)`, tempered **0.33**): built from the 27 Nov build with
geometric centres of the 60% interval, because the likelihood is specified on the log scale:

```
median  sqrt(0.45 x 0.57) x sqrt(20,297 x 29,698) / 5,904 = 0.50646 x 24,562 / 5,904 = 2.11
lo 5%   0.40 x 17,228 / 5,904 = 1.17        hi 95%  0.63 x 36,013 / 5,904 = 3.84
```

The 12,021 confirmed cases of the 24 Nov cut-off are asserted against the repo series in code,
and the 5,904 deaths are read from the series for the same date because the page does not
publish a death count. Still tempered because (i) their cumulative infection count is
prior-dominated; (ii) their structural infection CFR sits above the whole published BDBV
benchmark range, so the near-equality of case and death ascertainment it implies is an
identifying assumption, not a measurement; (iii) the page reports no stream-specific
ascertainment fraction and no expected confirmed deaths, so the death stream cannot be
validated; (iv) it is not independent of the case likelihood. Ground (v) of last round — the
fit failing its own convergence checks — is **largely resolved**: the joint fit now passes with
warnings (R-hat 1.02, bulk ESS 60, no divergences). The temper is therefore **partially
restored 0.25 → 0.33**, not all the way to the 0.35 of two rounds ago, because the page still
calls the estimates provisional and the isolation, cases and exports sub-fits still fail.

---

## 6. Result, and how the CSV values follow

```
deterministic medians            rho_C = 0.4634 (×2.16)   rho_D = 0.6433 (×1.55)
Monte-Carlo, likelihoods OFF     rho_C = 0.4549 (×2.20)   rho_D = 0.6402 (×1.56)
Monte-Carlo posterior            rho_C = 0.4565 (×2.19)   rho_D = 0.6380 (×1.57)   ESS 268,754/300,000
```

Deterministic arithmetic, reproducible by hand from the medians in §5:

```
channel mix = (1 − 0.665)×0.950 + 0.665×0.615 = 0.318250 + 0.408975 = 0.727225
rho_D       = 0.727225 × 0.898 × 0.985                          = 0.643252
CFR_adj(ER) = 0.5067 / 0.996                                    = 0.508735
rho_C       = (0.365 / 0.508735) × 0.643252 × (0.989 / 0.985)   = 0.463416
```

(The Monte-Carlo medians sit below the deterministic ones because the priors are asymmetric on
the logit/log scales; both are printed.)

The CSV rows are the **posterior quantiles** of `rho_C` and `rho_D` at the 5th, 10th, …, 95th
percentiles, rounded to 3 dp, with `underreporting_rate = 1 − reporting_rate` and
`underreporting_factor = 1 / reporting_rate` computed **from those rounded values** and with
the tails reversed (both transforms are decreasing). No forecast value is typed into any
script. Worked examples:

```
cases   rho_C  5th 0.3363 -> 0.336   50th 0.4565 -> 0.456   95th 0.6023 -> 0.602
        underreporting_rate   lo90 = 1 - 0.602 = 0.398   median = 1 - 0.456 = 0.544
        underreporting_factor hi90 = 1/0.336  = 2.98     median = 1/0.456  = 2.19
deaths  rho_D  5th 0.5188 -> 0.519   50th 0.6380 -> 0.638   95th 0.7547 -> 0.755
        underreporting_rate   lo90 = 1 - 0.755 = 0.245   median = 1 - 0.638 = 0.362
        underreporting_factor hi90 = 1/0.519  = 1.93     median = 1/0.638  = 1.57
```

### Why cases and deaths differ

The delay-adjusted fatality among **ascertained** cases is 0.5067 on the series basis and
0.5087 on the ever-reported basis — about **1.39×** the assumed true CFR among all symptomatic
cases (0.365). That ratio *is* the case/death ascertainment gap: a confirmed-case series whose
members die at 1.39 times the population rate is one that is missing the milder half of the
disease. Mechanistically the asymmetry is structural: deaths have a dedicated **active**
detection arm — death alert → safe-and-dignified burial → post-mortem swab — with no
counterpart for mild living cases, who are reached only if they present or if a contact
investigation finds them. Within this window the asymmetry is visible directly: 1,343 burial
alerts were handled in Ituri and North Kivu alone against 307 confirmed deaths nationally;
post-mortem samples carried 32–34% positivity in North Kivu against 13–14% among new living
samples; **fewer than 15% of new confirmed cases came from known contact lists**; and only
49.3% of *investigated* living suspects reached a centre. The implied true CFR comes back at
**0.3639**, inside the pooled BDBV benchmark of 0.258–0.402, which is the model's main internal
consistency check on the split.

**Note the direction of this round's moves.** Cutting `rho_out` and `resid` lowers `rho_D`
*and*, through the coherence identity, lowers `rho_C` proportionally; raising `harm_D` raises
`rho_C` only; trimming the external death factor and restoring its temper nudge `rho_D` down.
The death rate moves 0.648 → 0.638 on the mechanism, while the case rate moves 0.460 → 0.456 —
less than proportionally, because the +0.002 on `harm_D` and the unchanged external case
likelihood both push the other way.

### Implied corrected totals (context only — the CSV reports rates and factors)

- **Cases**: 12,366 / 0.456 ≈ **27,100** (90% ≈ 20,530 – 36,770).
- **Deaths**: on the ever-reported base (6,082 / 0.996 = 6,106) ÷ 0.638 ≈ **9,570**
  (90% ≈ 8,390 – 11,730). Read off the series anchor alone it is 6,082 / 0.638 ≈ 9,530.
- **Cross-check against the two live external anchors.** epiforecasts' 60% CrI on cumulative
  infections, scaled to this anchor (×12,366/12,021), is **20,880 – 30,550** with a log-central
  25,256, and 27,100 sits comfortably inside it. Imperial/INRB's 46% detection applied to this
  anchor gives **12,366/0.46 = 26,880 infections**, so our implied corrected *symptomatic* case
  total now sits about 0.8% **above** it. Strictly, symptomatic cases cannot exceed infections;
  the overshoot is well inside the Imperial interval's own width (45–48% detection spans
  25,760–27,480) and inside the deck's 21-day staleness and its 8% denominator mismatch with
  the series, but it is a residual tension and is carried in §8.

### Posterior sensitivity (full 120k-draw re-runs, `…_sensitivity.json`)

The BASE row reproduces the CSV exactly.

| variant | case factor | death factor | implied true CFR |
|---|---|---|---|
| **BASE** | **×2.19 [1.66, 2.98]** | **×1.57 [1.32, 1.93]** | 0.364 |
| `harm_D` = 1.000 (block spurious) | ×2.18 | ×1.57 | 0.365 |
| `harm_D` = 0.994 (last round's value) | ×2.19 | ×1.57 | 0.365 |
| `harm_D` = 0.951 (block wholly real) | ×2.23 | ×1.56 | 0.372 |
| `rho_out` at the FULL pooled swab/alert 0.430 | ×2.41 | ×1.83 | 0.387 |
| `rho_out` at the national-test ROBUST 0.498 | ×2.32 | ×1.72 | 0.379 |
| `rho_out` at the SCREEN-CONSISTENT pooled 0.692 | ×2.11 | ×1.48 | 0.356 |
| `rho_out` at last round's 0.622 | ×2.18 | ×1.56 | 0.364 |
| `rho_out` at the Reuters/Bunia national-scaled 0.591 | ×2.21 | ×1.60 | 0.367 |
| `rho_out` at WHO week-46 burial completion 0.904 | ×1.93 | ×1.27 | 0.335 |
| `rho_out` at the Mongbwalu record review 0.559 | ×2.25 | ×1.64 | 0.371 |
| `resid` at last round's 0.911 | ×2.17 | ×1.55 | 0.363 |
| `resid` at the test-coverage calibration 0.902 | ×2.18 | ×1.56 | 0.364 |
| `resid` at the contact-follow-up calibration 0.893 | ×2.19 | ×1.57 | 0.365 |
| `resid` at its lower bound 0.795 | ×2.33 | ×1.73 | 0.379 |
| `f` at last round's 0.664 | ×2.19 | ×1.57 | 0.364 |
| `c_true` at the pooled BDBV 0.328 | ×2.35 | ×1.54 | 0.333 |
| `c_true` at the EID adjusted 0.314 | ×2.38 | ×1.54 | 0.330 |
| external case likelihood off | ×2.09 | ×1.55 | 0.376 |
| external case median at 2.17 (Imperial/INRB only) | ×2.17 | ×1.55 | 0.365 |
| external case median at 2.04 (epiforecasts only) | ×2.05 | ×1.54 | 0.382 |
| external death likelihood off (temper 0) | ×2.18 | ×1.56 | 0.364 |
| external death likelihood at full weight | ×2.20 | ×1.58 | 0.366 |
| external death likelihood at last round's temper 0.25 | ×2.19 | ×1.57 | 0.364 |

Deterministic single-parameter sweeps (printed by the model) span ×4.95–×1.56 on cases as
`c_true` moves across its full benchmark range, and ×1.23–×1.87 on deaths as `rho_out` moves
from WHO's week-46 completion reading to the FULL pooled swab ratio. `c_true` and `rho_out`
remain the two parameters that matter most.

---

## 7. Comparison with the previous round (2026-11-24)

`prior_forecasts/` is not mounted in this run; the comparison is against
`forecasts/underreporting/2026-11-24_full.csv` in the repository.

| | 2026-11-24 (anchor 2026-11-20) | **2026-12-01 (anchor 2026-11-29)** |
|---|---|---|
| cases, reporting rate | 0.460 [0.341, 0.600] | **0.456 [0.336, 0.602]** |
| cases, factor | ×2.17 [1.67, 2.93] | **×2.19 [1.66, 2.98]** |
| deaths, reporting rate | 0.648 [0.529, 0.765] | **0.638 [0.519, 0.755]** |
| deaths, factor | ×1.54 [1.31, 1.89] | **×1.57 [1.32, 1.93]** |

**How the previous round compared with what was observed.** Last round made five live bets.
All five can now be scored:

1. **`harm_D` = 0.994 (the +314 Ituri block is mostly spurious).** *Vindicated again, and more
   strongly.* Twenty-nine days out; Ituri's organic trajectory now +154 past the harmonised
   figure; three independent wires carry the series exactly. `harm_D` is raised to 0.996.
2. **`rho_out` = 0.622, a +0.007 partial restoration on "the INSP fall is provably
   contaminated" and "WHO's comparable pair is flat at a higher level".** *Half vindicated.*
   The contaminated-narration diagnosis was right and repeats: the FULL swab ratio fell again
   (0.470 → 0.430) and again the whole fall is carried by province-days the screen rejects,
   while the screen-consistent reading is flat. But WHO's measure did not produce a week 47
   reading at all, so the second leg had no support, and the Reuters analysis arrived pointing
   down. The restoration is given back.
3. **`resid` = 0.911, raised on "the testing-coverage and contact-follow-up signals have now
   pointed the same way for two consecutive windows".** *Not vindicated.* Both reversed in the
   very next window and by more than they had improved: samples per confirmed case 10.96 → 7.83
   (it had risen 9.08 → 10.96) and contact follow-up 82.5% → 78.9% (it had risen 79.9% → 82.9%
   on WHO's measure). The lesson generalises: **a two-window agreement is still not a trend
   when both windows are nine days long and the denominator is unstable.** `resid` is cut to
   0.898, below the level from which the improvement started.
4. **Cutting the external death temper to 0.25 because the epiforecasts build failed its
   convergence checks.** *Vindicated as a temporary measure and now reversible.* The 27 Nov
   build passes its joint checks, so the temper is partly restored to 0.33. Tempering on
   diagnostics rather than on staleness proved to be the right criterion.
5. **The standing tension that our implied corrected case total sat exactly on the Imperial
   figure.** *Now slightly the wrong side of it* (27,100 against 26,880), which §8 carries.

**What I changed, and why**

1. **Added the Reuters satellite excess-mortality analysis as a bounding check on `rho_D`**,
   with an explicit scaling step (Bunia → national via the Imperial regional detection ratio)
   computed in code rather than asserted. It is used as a bound, not a calibration, because
   excess mortality contains indirect deaths.
2. **Made the "robust" swab reading cross-round comparable.** The national test alone drops a
   different number of days in windows of different length; the province screen applied to both
   windows is the comparable rule, and recomputing last window on it reproduces its own
   published ROBUST2 exactly. On that rule the burial channel is flat.
3. **`resid` 0.911 → 0.898 (−0.013)**, calibrated from the two reversed indicators with both
   calibration endpoints carried in the sensitivity table.
4. **`rho_out` 0.622 → 0.615 (−0.007)**, with the lower bound widened 0.440 → 0.432 and the
   upper narrowed 0.795 → 0.788.
5. **`harm_D` 0.994 → 0.996**, on twenty-nine days out and three wires matching the series.
6. **Restored the external death temper 0.25 → 0.33** on the improved convergence diagnostics,
   and rebuilt the death factor at 2.11 [1.17, 3.84] from the 27 Nov build.
7. **Held `c_true`, `rho_etc` and the external case median**, and excluded one unusable
   Haut-Uélé line with the exclusion asserted in code rather than applied silently.

Net: both factors move modestly worse (cases ×2.17 → ×2.19, deaths ×1.54 → ×1.57) and both
intervals widen slightly — which is right, because this week genuinely *added* uncertainty on
the case side (a sharp, unexplained narrowing of the testing net) and on the death side (an
independent measurement pointing below the model) while removing a little on the external
death likelihood.

---

## 8. Main uncertainties

1. **`c_true` dominates the case estimate.** Across its benchmark range (0.159 health-worker
   crude to 0.506 epiforecasts structural) the case factor runs ×4.95 to ×1.56. No serosurvey
   or community study exists for this outbreak — re-checked at this cutoff — and the
   health-worker subgroup, the only internal anchor, is both lower-bounded and lag-confounded,
   and has not been refreshed since 25 October. **The asymmetry this round is downward on
   `c_true`** (i.e. upward on the case factor): referral fell, fewer than 15% of confirmed
   cases came from contact lists, and post-mortem positivity stayed at twice the living rate,
   all of which say the confirmed series is more severity-enriched than it was. The parameter
   was held because no benchmark moved, but the residual uncertainty is not symmetric.
2. **The burial channel remains the widest single-parameter ambiguity.** The pooled swab ratio
   reads 0.430, 0.498 or 0.692 depending on how many province-days are rejected, and the
   posterior case factor runs ×2.11–×2.41 across that bracket (death factor ×1.48–×1.83). The
   screen narrows *which* days to reject but not *why* they failed.
3. **The Reuters bound is a bound, not a measurement.** Excess mortality contains indirect
   deaths, and in this setting the indirect term is demonstrably large (maternal mortality
   doubled in Ituri; whole health areas closed to all care). Reuters itself says it cannot
   determine whether the undercount extends beyond the two places measured, and both places are
   in Ituri. The scaling from Bunia to national rests on the Imperial regional ratio, which is
   itself a modelled quantity three weeks old.
4. **The never-alerted stage of the death channel is still unmeasured.** Every swab ratio
   conditions on an alert having been raised, and the national death-alert count is
   uninterpretable this window (published on two days, one of them with North Kivu absent).
5. **Both live external anchors are infection-based upper bounds, and our implied corrected
   case total now sits ~0.8% ABOVE one of them.** Symptomatic cases cannot exceed infections.
   The overshoot is inside the Imperial interval's own width and inside its 21-day staleness
   and 8% denominator mismatch, but if the Imperial figure is right and asymptomatic infection
   is material, this estimate is too pessimistic on the case side.
6. **Official multipliers are 91–109 days stale**, and a third milestone — the third Emergency
   Committee's updated Temporary Recommendations of 25 November and WHO's news release of
   27 November, both fetched at this cutoff — passed without a refresh.
7. **The sharp narrowing of the testing net is unexplained.** Samples per confirmed case fell
   28.5% in nine days with positivity rising. It could be a supply or transport constraint
   (Tshopo's vehicle was withdrawn; two Ituri laboratories were suspended), a triage change, or
   a genuine resurgence concentrating incidence in North Kivu, where confirmed cases rose. The
   permitted evidence does not decompose it, and the three readings have different
   implications for ascertainment.
8. **Insecurity is deteriorating through the anchor and after it** — more than 100 killed,
   teams evacuated and blocked, MONUSCO escorting health workers, vehicles stoned at Isiro. The
   full ascertainment consequences will land in later windows, so this nowcast may still be
   reading the lagged effect of a better period.
9. **Composition shift.** The outbreak keeps moving toward provinces with far weaker
   ascertainment — Haut-Uélé at 3 of 13 laboratories, Bas-Uélé carrying out no burials for
   three of nine days, Nord-Ubangi on one testing platform — and Imperial/INRB put Haut-Uélé
   and Nia Nia at 33% detection against 55% in Greater Bunia. A stable national average can
   deteriorate quickly as the weight shifts.
10. **The contact denominator remains unstable** (36,324 → 31,924 → 46,424 → 38,832 across the
    window, with a 7,100 fall in a single day), so only the window-pooled ratio is comparable,
    and WHO's weekly measure — the properly comparable one — has no update at this cutoff.
11. **`harm_D` is close to resolved but the system is not.** Suspected cases and deaths are
    reported temporarily excluded pending data standardisation; Ituri still cannot allocate
    493 confirmed deaths to a health zone; and three wires dated the identical national pair to
    two different cut-offs within 48 hours.

---

## 9. Self-check

Run: `/usr/bin/python3 -I reasoning/code/2026-12-01_underreporting-full_selfcheck.py` →
**PASSED** (exit 0). The script re-reads the emitted CSV from disk (nothing is taken from the
model's memory) and re-derives the anchor independently from the series. Confirmed:

- `reporting_rate` ∈ (0,1] on every row; `underreporting_rate` ∈ [0,1);
  `underreporting_factor` ≥ 1.
- Per metric the three quantities are the **same distribution** under the transforms: for every
  index *i*, `underreporting_rate[i] = 1 − reporting_rate[18−i]` (tolerance 5e-4) and
  `underreporting_factor[i] = 1 / reporting_rate[18−i]` (tolerance 5e-3), checked for the
  median and all nine bound pairs — e.g. cases: median 0.456 → 0.544 and ×2.19;
  `underreporting_rate` lo90 0.398 = 1 − 0.602 (`reporting_rate` hi90);
  `underreporting_factor` hi90 2.98 = 1/0.336 (`reporting_rate` lo90). Deaths: median
  0.638 → 0.362 and ×1.57; `underreporting_rate` lo90 0.245 = 1 − 0.755;
  `underreporting_factor` hi90 1.93 = 1/0.519.
- Ordering `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90` on all six rows.
- Exactly **6 rows**; header matches the contract exactly and is byte-identical to
  `2026-11-24_full.csv`; no `horizon` or `days_from_anchor` column; `country` = DRC on every
  row; `anchor_date` = 2026-11-29 matches the series-derived anchor; rates to 3 dp and factor
  to 2 dp.
- Case/death difference justified in §6 and consistent in sign (`rho_C` < `rho_D`).
- Every CSV value is a posterior quantile produced by
  `reasoning/code/2026-12-01_underreporting-full_model.py`; no forecast value is typed into any
  script.
- Every current-outbreak figure traces to an in-repo file (`DRC_numerical_data_daily.csv` for
  all counts; the summary JSONs for the window indicators), and every web input is cited in §3
  with a URL and a date, all published at or before 2026-12-01T01:00Z.
