# Current-underreporting nowcast — 2026 Bundibugyo outbreak, DR Congo

**forecast_date** 2026-12-15 · **information cutoff** 2026-12-15T01:07Z · **country** DRC
**anchor_date** 2026-12-12 · **anchor** 13,210 cumulative confirmed cases / 6,598 cumulative confirmed deaths

**Output** `forecasts/underreporting/2026-12-15_full.csv` (6 rows)
**Code**
`reasoning/code/2026-12-15_underreporting-full_model.py` (produces every CSV value),
`reasoning/code/2026-12-15_underreporting-full_selfcheck.py` (re-reads the CSV from disk, re-derives the anchor from the series, 343 assertions),
`reasoning/code/2026-12-15_underreporting-full_sensitivity.py` (35 full 120k-draw posterior re-runs),
with `…_cfr.json`, `…_diagnostics.json` and `…_sensitivity.json` written alongside.

| metric | reporting rate (median) | 90% interval | underreporting rate | **underreporting factor** | 90% interval |
|---|---|---|---|---|---|
| cases | 0.437 | 0.322 – 0.592 | 0.563 | **× 2.29** | 1.69 – 3.11 |
| deaths | 0.634 | 0.511 – 0.756 | 0.366 | **× 1.58** | 1.32 – 1.96 |

This is a **present-state nowcast keyed to `anchor_date`**: of all true BDBV cases (by symptom
onset) and deaths (by date of death) in DRC up to 2026-12-12, the share **ever** reported as
laboratory-confirmed, including reports that arrive after the anchor. It is *not* a four-week
forecast of counts, regime or spillover, and it is *not* the late-reporting task — reports
still pending are **not** underreporting here.

---

## 0. What moved this round, in one paragraph

**A new official ascertainment estimate landed, and it moved a long way down.** The WHO
Member State briefing deck of **11 December 2026** — modelling attributed to the WHO
Collaborating Centre at Imperial College London with INRB, estimates **as of 2 December** —
puts national detection of infections at **34% (33–36%)** on its patch fit and **40% (39–41%)**
on its single fit, against the **46% (45–48%)** the same source gave on the data of 8 November.
The fall is concentrated exactly where the epidemic now is: **Nord-Kivu province 25% (23–27%),
Beni 27%, Butembo & rest 20%**, against 45% a month earlier, while Ituri holds at 48% and
Haut-Uélé *improves* to 62%. That is the compositional risk this model flagged last round as
"the first thing the next round should re-test", and it has now been measured by the agency
itself. Against it, the **measured burial channel is flat and its narration is the cleanest of
the series** — the falsifiable swab test passes on **all seven** days and the screen-consistent
pooled swab per new alert is 0.7415 → **0.7478**. But the ratios condition on an alert having
been narrated, and inside this window **seven Ituri health zones were cut off for about two
weeks with testing and safe burials prevented**, **Bunia's and Beni's safe-burial pillars
struck over unpaid wages**, and **North Kivu carried a 76–99-alert backlog every single day**.
A third signal is new and direct: INSP now publishes validated alerts and investigated suspects
separately, and **investigation of validated alerts fell from 100% to 82.9%** — suspects never
tested. Net: the case factor rises **×2.21 → ×2.29** and the death factor **×1.55 → ×1.58**.

---

## 1. Frame and anchor

`anchor_date` is **derived in code, never asserted**: the latest date on or before the cutoff
on which `data/processed/DRC_numerical_data_daily.csv` reports cumulative confirmed cases or
deaths. This round it is **2026-12-12**, and it **agrees with the runtime frame** (last round
it did not, and the model said so). The script asserts both the date and the counts.

```
C_T = 13,210 confirmed cases     D_T = 6,598 confirmed deaths
crude CFR = 6,598 / 13,210 = 0.49947          (INSP SitRep N°212 prints 49.9%)
recovered (series, same date) = 3,721          suspected cases in isolation = 1,082
resolved-case CFR = 6,598 / (6,598 + 3,721) = 0.6394
outcome-known share = (6,598 + 3,721) / 13,210 = 0.7812
```

The series is monotone in both columns over all 202 usable rows and never has deaths above
cases (asserted in the model).

### 1.1 The window, and a third consecutive exact closure

The anchor window is the **seven reporting days 6–12 Dec** (INSP SitReps N°206–N°212), all
narrated in `data/spread-summaries/spread_summary.json` row 0. The historical hole at
**2026-11-02** is six weeks behind the anchor and is still handled by interpolating the
cumulative case curve onto a daily grid before differencing.

| reporting day | community (post-mortem swab) | in treatment/transit centre | total | series Δ deaths | narrated new cases | series Δ cases |
|---|---|---|---|---|---|---|
| 6 Dec (N°206) | 36 | 16 | 52 | 52 | 82 | 82 |
| 7 Dec (N°207) | 15 | 17 | 32 | 32 | 48 | 48 |
| 8 Dec (N°208) | 15 | 14 | 29 | 29 | 68 | 68 |
| 9 Dec (N°209) | 35 | 15 | 50 | 50 | 81 | 81 |
| 10 Dec (N°210) | 27 | 23 | 50 | 50 | 68 | 68 |
| 11 Dec (N°211) | 15 | 15 | 30 | 30 | 53 | 53 |
| 12 Dec (N°212) | 14 | 9 | 23 | 23 | 52 | 52 |
| **total** | **157** | **109** | **266** | **266** | **452** | **452** |

**Both narrations close exactly on all seven days** — a third consecutive window of exact
closure. The model asserts a zero gap on every day for both streams, so a future extraction
drift fails the script rather than being silently absorbed. One narration **inconsistency** is
recorded and asserted as a data-quality signal without touching any count used here: SitRep
N°208 prints "17.2% increase on the previous day (58 cases)" while the previous day's narrated
and series figure is 48.

**The window's incident CFR is 266/452 = 0.5885**, against 250/392 = 0.6378 for 30 Nov – 5 Dec.
Cases per day were flat (65.3 → 64.6) while deaths per day fell 41.7 → 38.0. So the *incident*
apparent CFR eased this window; the *cumulative* delay-adjusted CFR still rose, because the
cumulative is dominated by six months of history.

### 1.2 Delay correction, so that delay is not read as underreporting

CFR deconvolution as in `cfr::cfr_static` / `cfr::estimate_ascertainment` (Epiverse-TRACE),
using the correction of **Nishiura, Klinkenberg, Roberts & Heesterbeek, PLoS ONE
2009;4(8):e6852**:

`u_T = Σ_i c_i F(T−i) / Σ_i c_i`,  `CFR_adj = D_T / (C_T · u_T)`

`u_T < 1` removes from the denominator the deaths among recently reported cases that have not
yet occurred or not yet been reported. Because the DRC series is dated by confirmation/report
rather than symptom onset, the relevant delay is confirmation→death, shorter than onset→death.
In-repo anchor: WHO reports a median 8 days onset→death with almost half of deaths in the first
week of illness (`data/context-summaries/context_summary.json`). The **WHO Member State deck of
11 December independently puts the average delay from symptom onset to notification at about
4 days**, which leaves the confirmation→death delay comfortably inside the band propagated
here. 5 d central, with 3 d and 10 d becoming the 90% bounds, so the delay assumption is
**propagated**:

| mean delay (d) | u_T | CFR_adj (series basis) |
|---|---|---|
| 3 | 0.9838 | 0.5077 |
| 4 | 0.9787 | 0.5103 |
| **5** | **0.9736** | **0.5130** |
| 6 | 0.9685 | 0.5157 |
| 8 | 0.9584 | 0.5211 |
| 10 | 0.9484 | 0.5266 |

Delay inflates the apparent CFR by 0.5130/0.49947 = **+2.7%** (was +3.0%). `CFR_adj` on the
series basis rises 0.5110 → **0.5130**, a *level* move and not a delay artefact: the epidemic is
large and roughly flat, so recent cases are a small share of the cumulative and `u_T` barely
moves.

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
(iii) convert back for the implied corrected death total.

**(d)** Every judgment call is a named parameter elicited as (median, 5th, 95th) and sampled as
a two-piece ("split") normal on the logit scale (bounded) or the log scale (positive), so the
median **and both stated bounds** are reproduced exactly even when asymmetric. Six medians are
*derived* rather than typed this round: `f` = g + offset; `pre_D` / `pre_C` from the
carried-forward absolute pre-declaration blocks over the current cumulative; `rho_out` from a
damped four-family calibration; `resid` from a damped weighted three-leg calibration; and the
external case median from an explicit live/stale blend in which the live Imperial anchor is
itself the geometric mean of the deck's two national fits.

**(e)** 300,000 joint Monte-Carlo draws (seed 20261215). Two external statements enter as
tempered **importance weights on the joint draw** — never on one metric alone, which would
break the coherence identity. Effective sample size **273,202 of 300,000**. `scipy` is not
assumed: the regularised incomplete gamma function is implemented in plain `math`.

---

## 3. Evidence read

**In-repo (the only source of current-outbreak figures)**

- `data/processed/DRC_numerical_data_daily.csv` — the reference series (and
  `…_metadata.json`, `outdated_INSP_reports.csv`).
- `data/spread-summaries/spread_summary.json` — INSP SitReps N°206–N°212 (reporting days
  6–12 Dec 2026): daily new confirmed cases by province, the daily split of confirmed deaths
  into *community deaths confirmed by post-mortem swab* and *deaths of confirmed cases in
  treatment centres*, and the Ituri and North Kivu provincial trajectories (national record
  row 0; Ituri row 1; North Kivu row 8).
- `data/context-summaries/context_summary.json` — contact follow-up (idx 18), laboratory
  throughput and backlog (idx 29), Ituri's 493 unallocated confirmed deaths (idx 67), the alert
  cascade and the new validated/investigated split (idx 215), positivity including the
  post-mortem/living contrast (idx 265).
- `data/npi-summaries/npi_summary.json` — daily safe-and-dignified-burial alerts, burials
  carried out, bodies swabbed and alerts postponed by province (Ituri idx 4; North Kivu idx 70;
  Haut-Uélé idx 119; Tshopo idx 112; Bas-Uélé idx 182), plus the national laboratory roll-up
  (idx 5) and the carried-forward WHO weekly burial-completion series (idx 4).
- `data/pharma-summaries/pharma_summary.json` — reviewed; vaccination and trial activity bear
  on transmission, not on ascertainment completeness, so nothing from it enters the estimate.
- `data/web_research/{other_findings,effectiveness,acceptance,flexible}_summary.json` —
  **refreshed this round** (newest source date 2026-12-14).
- `data/processed/README_bdbv2026_mobility_data.md` and `data/raw/bdbv2026_mobility_data/` —
  reviewed again; the mirror is the same static snapshot (manifest `checked_at`
  2026-07-27T00:18:32Z, OSRM matrices dated 2026-03, IDP data to 2025-12) and bears on spread,
  not on ascertainment completeness, so it enters nothing here beyond the general access
  picture. The displacement figures used as context come from WHO/Reuters statements in the
  web-research files, not from that static mirror.
- Prior rounds: `forecasts/underreporting/2026-12-08_full.csv`,
  `reasoning/2026-12-08_underreporting-full.md`,
  `reasoning/code/2026-12-08_underreporting-full_diagnostics.json` (used as a prior, not
  copied; `prior_forecasts/` is **not mounted** in this run — §7 compares against the in-repo
  files instead).

**Web (forecast context only; every figure cited with URL and date, all published ≤ cutoff)**

- **WHO Member State briefing deck, 11 December 2026 — new, and the largest input this round.**
  *Ebola Bundibugyo Virus Disease, Democratic Republic of the Congo*,
  <https://apps.who.int/gb/MSPI/pdf_files/2026/12/Item1_11-12.pdf> (located via the
  <https://apps.who.int/gb/MSPI/> index and fetched at this cutoff). Epidemiological overview
  **data as of 7 December**; the R(t)-and-ascertainment slide carries **estimates as of
  2 December**, attributed to the **WHO Collaborating Centre at Imperial College London; INRB;
  WHO**.
  - **National 34% of infections detected (33–36%)**, Rt 0.99 (0.89–1.11), P(Rt>1) 45%;
    **National single fit 40% (39–41%)**, Rt 1.05 (0.93–1.17). Observed cumulative cases 12,000
    (by date of symptom onset).
  - By province: **Ituri 48% (46–50%), Nord-Kivu 25% (23–27%), Haut-Uélé 62% (55–68%), Tshopo
    43% (36–49%), Bas-Uélé 26% (7–52%)**. By operational region: Greater Bunia 46%, Central
    Ituri 42%, Ituri (other) 57%, Haut-Uélé & Nia Nia 42%, **Nord-Kivu (Beni) 27%, Nord-Kivu
    (Butembo & rest) 20%**. High-incidence zones include Nizi 32%, Mabalako 34%, Mongbwalu 47%,
    Bunia 46%, Mandima 51%, Rwampara 46%.
  - Overview panel: **12,888 confirmed cases, 6,416 deaths, 3,637 recoveries** as of 7 December
    — which reproduces the repo series' 7 December row **exactly** (asserted in code); 396
    health-worker infections; 69 health zones, 8 provinces.
  - "No evidence of improvement" panel: **community deaths ~70% of all deaths, stable**; new
    confirmed cases classified as community deaths ~30%, stable; **21% of confirmed cases in
    the last 21 days came from known contacts (121/569)**; average onset→notification ~4 days.
  - "Improvement or maintained" panel: **>95% of deaths have safe and dignified burials**;
    **98.9% of alerts investigated in the last 21 days (87,664 of 88,663), ~100% since
    mid-October**; share of validated alerts detected as deaths down to ~20% over six weeks;
    3-day test positivity ~15% as of 3 December.
  - AFRO country self-assessment Q3→Q4: Laboratory 70→77 (+7pp), Surveillance 68→71 (+3pp),
    Contact Tracing 60→62 (+2pp), Safe & Dignified Burial 54→54 (0pp), Case Management 55→53
    (−2pp), IPC 47→48 (+1pp), Overall 62→62.
- **epiforecasts BVDOutbreakSize — re-fetched and UNCHANGED at this cutoff.** Development build
  <https://epiforecasts.io/BVDOutbreakSize/dev/estimates/summary> still carries **data as of
  4 December 2026, page last updated 8 December**; the stable build
  <https://epiforecasts.io/BVDOutbreakSize/stable/estimates/summary> is still at 24 November.
  Cumulative infections **24,565–29,106 (30% CrI), 22,120–32,170 (60%), 18,602–38,353 (90%)**,
  "roughly 1.5–3.0 times" the **12,668** laboratory-confirmed cases in the same data (which
  matches the repo series for 2026-12-04 exactly, asserted in code). CFR 0.49–0.54 (30%),
  0.46–0.57 (60%), 0.41–0.62 (90%). Convergence unchanged: joint fit passes with warnings
  (R-hat 1.017, lowest bulk ESS 58, 0 divergences), exports fit poor (R-hat 1.748, bulk ESS 6,
  4 divergences), deaths fit 10 divergences, isolation 37.
- **WHO AFRO DRC publications index**, <https://www.afro.who.int/countries/democratic-republic-of-congo/publications>
  (fetched at this cutoff): the newest *Ebola Bundibugyo Virus Disease DRC | Uganda Weekly
  External Situation Report* is **still report 27, data as of 15 November 2026**. There is
  therefore **no week 47–49 national safe-burial completion figure**, four rounds running.
- **ECDC public event page, update of 10 December 2026 (data to 8 December)**,
  <https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-12-10> (fetched at
  this cutoff): **12,956 confirmed cases and 6,445 deaths**, with **Ituri 8,491 / 4,032**,
  Nord-Kivu 3,716 / 2,116, Haut-Uélé 601 / 252, Tshopo 120 / 38, Bas-Uélé 13 / 4. Both the
  national and the Ituri rows reproduce the repo series exactly (asserted in code). ECDC still
  states that DRC's confirmed cases and deaths are "under continuous review and harmonisation".
  The earlier page <https://www.ecdc.europa.eu/en/epipulse_event/2173> (3 Dec, data to 1 Dec:
  12,484 / 6,162, Ituri 8,320 / 3,932) is carried forward from last round.
- **Seven Ituri health zones cut off; testing and safe burials prevented.** Reuters, 10 December
  2026 (Dakar), carried by The Star (Malaysia) 11 Dec, and Al Jazeera with AFP/AP/Reuters,
  11 December 2026 (`effectiveness_summary.json` idx 173): fighting in Ituri **cut seven health
  zones off from humanitarian aid for about two weeks**, health workers could not monitor
  **1,000 contacts** in those zones, and **testing and safe burials were also prevented** there.
  Al Jazeera with Reuters, 8 December 2026, and China Daily Hong Kong, 11 December 2026,
  reporting WHO's Catherine Smallwood: violence closed **18 of Nizi's 20 health facilities**
  (only two operational) and displaced about 80% of that population; WHO has relocated or
  evacuated **more than 30** Ebola responders; MSF doubled bed capacity at an Ituri treatment
  centre within hours, reports patients unable to reach treatment centres for days, and says
  transmission does not stop when humanitarian activity pauses.
- **Burial-pillar strikes over unpaid wages, inside the window.** Tchadinfos, 9 December 2026,
  republishing TV5MONDE Afrique (`effectiveness_summary.json` idx 172): the teams carrying out
  safe and dignified burials in **Bunia**, together with their drivers, stopped work and
  protested outside Bunia General Hospital, saying they had gone more than two months without
  pay, with **seven bodies waiting to be buried**; an AP photograph carried by CP24 and China
  Daily Hong Kong (both 11 December) independently dates that protest to **7 December**. ACP,
  14 December 2026 (`effectiveness_summary.json` idx 176): the **Beni** safe-and-dignified-burial
  pillar's contract workers ended their strike on 14 December after a provincial commitment on
  **three months of arrears** — i.e. they were on strike during this window.
- **WHO Director-General to the UN Security Council, 9 December 2026**, AP via WSB-TV
  (`other_findings_summary.json` idx 134) and Benin Web TV, 10–11 December
  (`effectiveness_summary.json` idx 174): a request for a humanitarian truce of at least six
  months; insecurity named as the greatest obstacle; **119 attacks on health services verified
  since May**; **six in ten Ebola deaths occurred outside treatment centres**; new infections in
  **Mabalako doubled and deaths tripled** in the month after the November violence.
- **Reuters satellite excess-mortality analysis, 23 November 2026**, via TimesLIVE,
  <https://www.timeslive.co.za/news/africa/2026-11-23-fields-of-graves-hidden-deaths-reveal-scale-of-drcs-ebola-disaster/>
  (also `other_findings_summary.json` idx 122). **Refined this round**: Bunia excess deaths of
  **more than 1,000 by early November, "still over 50% higher than the official Ebola toll of
  707"**; **more than 580 by late June (about seven times the official toll)**; **about 950 by
  September (about double it)**. Mongbwalu's largest cemetery alone 25% above the official toll,
  with several hundred further graves at seven other cemeteries. Caveats as reported: not all
  excess deaths are caused directly by Ebola; the Bunia estimate is conservative (smaller burial
  sites excluded); the gap has narrowed over the outbreak.
- **Care-seeking and acceptance, 9–14 December**: Butembo/Katwa officials say **patients are
  still being hidden** rather than taken to facilities (Radio Moto Butembo-Beni, 11 Dec,
  `acceptance_summary.json` idx 235); Mandima's chief medical officer puts **more than 300 of
  the zone's 511 Ebola deaths in the community** (ACP, 14 Dec, idx 232); an emergency meeting
  was called over **more than twenty community deaths in a single Kisangani health area** (ACP,
  14 Dec, idx 233); Mangobo's chief medical officer says part of the community still does not
  believe the epidemic exists (ACP, 9 Dec, idx 229). Counterweights: North Kivu's **26 November
  order suspending wakes, requiem masses and memorial services and capping burial attendance at
  20** (Radio Moto 26 Nov / Actualité.cd 28 Nov, idx 211); Bunia's **"village approach"**
  enlisting neighbourhood and avenue chiefs explicitly to reduce deaths at home, stressing that
  care is free (ACP, 9 Dec, idx 228); RCCE coverage up from 3 to 31 health zones with the rumour
  share of community feedback roughly halved (Actualité.cd, 8 Dec, idx 171).
- **Against acceptance, just after the anchor**: a *ville morte* was called in **Beni for
  16 December** against the management of the response, with demands for an audit and for the
  removal of the provincial response coordinator (MediaCongo 13 Dec, ACP 14 Dec,
  `acceptance_summary.json` idx 230, `other_findings_summary.json` idx 135).
- **Count-harmonisation noise**: tolls circulating in the first half of December still span
  roughly two weeks of reporting lag, mostly unflagged (`other_findings_summary.json` idx 131,
  seven outlet URLs). The president's state-of-the-nation address of 14 December cites **272**
  frontline health workers infected (Radio Moto Butembo-Beni, 14 Dec, idx 136) against the WHO
  deck's **396** as of 7 December — an unreconciled discrepancy, recorded not used.
- Stale official multipliers, unchanged and all external: WHO Secretariat, second IHR Emergency
  Committee report, 28 Aug 2026 — *"the true size of the epidemic is 3 to 4 times larger than
  reflected by surveillance data"*, **122 days stale**; Africa CDC via AP/ABC News, 2 Sep 2026,
  "three times the recorded figure" (101 days); Yap Boum (Africa CDC) via AP/The Canadian Press,
  21 Aug 2026, "30–40% of cases detected", i.e. ×2.5–3.3 (113 days). All logged in
  `other_findings_summary.json` idx 1 with URLs. **A fifth natural milestone has now passed with
  no agency repeating a headline multiplier** — but the 11 December deck *is* a refreshed
  modelled ascertainment figure, which is why the live weight is where the move came from.
- CFR benchmarks (unchanged, all external): de Padua & Akhmetzhanov, *Emerg Infect Dis*
  2026;32(10), doi 10.3201/eid3210.261175 (under-ascertainment-**adjusted** BDBV CFR 31.4%,
  95% CrI 21.8–42.8 pre-intervention; 25.1%, 16.3–34.6 post); Izudi & Bajunirwe, *J Infect
  Public Health* 2024;17(1):25–34 (pooled BDBV 32.8%, 95% CI 25.8–40.2); Boatemaa et al.,
  *BMC Infect Dis*, 9 Jul 2026 (25–51%); US CDC MMWR 11 Jun 2026 (25–50%) and 10 Sep 2026
  (32–55%); Dalziel et al. 2018 burial-swab records (0.27–0.68 early, ≥0.83 by ~6 months);
  Verheyden & Mudogo, *Int J Infect Dis*, 8 Oct 2026, doi 10.1016/j.ijid.2026.109170 (~20–38
  circulating cases at the 15 May declaration).
- **Re-checked at this cutoff and still absent**: a serosurvey, a capture–recapture study or a
  community mortality survey for this outbreak. The only serological benchmark located is for a
  *different* outbreak (2007 Uganda: a contact serosurvey implying 21.0% of symptomatic
  infections unascertained), and it is not used.

**Safety boundary.** Everything used is population-level surveillance and epidemiology. Sample
counts, test positivity and swab-per-alert ratios are used **only** as aggregate
surveillance-coverage indicators. No laboratory, diagnostic, clinical-management or other
protocol-like operational detail was searched for, opened, summarised, stored or used. Items in
the refreshed web-research files that are operational biological or clinical methodology (the
NIAID bispecific-antibody Phase 1 registration, the TUMAiNi and BRAVO vaccine-trial protocols,
the TEMBO cohort registration, and the WHO deck's own clinical-trial status slide) were
deliberately **not** opened, summarised or used, and nothing of that kind appears in the code.
Every web fetch made this round carried an explicit instruction to return only high-level
epidemiological figures and to exclude laboratory, diagnostic, clinical or protocol detail.

---

## 4. The anchor window, signal by signal (6–12 Dec 2026)

All arithmetic below is executed in the model script and printed when it runs.

### 4.1 Death-location split

See the table in §1.1.

- **Incident community share** = 157/266 = **0.5902**, against 0.6320 for 30 Nov – 5 Dec and a
  mean of 0.651 over the fourteen earlier windows. It is the **lowest of the series** (the model
  asserts this), and the fifteen-window history is 0.760, 0.683, 0.617, 0.629, 0.704, 0.644,
  0.647, 0.600, 0.668, 0.643, 0.596, 0.646, 0.645, 0.632, now **0.590**. The series oscillates
  about a slowly declining level; this model does not chase the weekly number.
- **Cumulative community-equivalent share** `g` = (0.617950 × 6,332 + 157.00) / 6,598
  = **0.616833**, carried forward from last round's g = 0.617950 at 6,332 deaths. Because the
  narration closes exactly, the community-equivalent increment needs no scaling.
- **External cross-checks, all about deaths and so comparable with `g`**: North Kivu's own
  453/725 = 62.5% outside treatment centres (25 Nov); Africa CDC ">60%" (5 Nov); the WHO
  Director-General's "six in ten" (9 Dec); Mandima's own >300/511 = 58.7% (14 Dec). All four
  land on or just below `g`. The **WHO deck's "~70%, stable" (11 Dec)** sits clearly above it —
  which is the sign of the `f` offset, and is why the f prior's upper bound of 0.750 is retained
  rather than narrowed.
- **What caps the offset, now sized twice.** North Kivu's death-alert **origin** breakdowns:
  5 Dec community **35 (40.2%)**, health-care establishment **41 (47.1%)**, treatment centre
  **11 (12.6%)**; 7 Dec community **18 (21.4%)**, health-care establishment **56 (66.7%)**,
  treatment centre **10 (11.9%)**. Two-thirds of North Kivu's death alerts now arise in
  health-care establishments: outside the ETC network, but **counted**. That middle category is
  precisely what caps the `f` offset.

### 4.2 The 29 October Ituri harmonisation — effectively closed, and now triply corroborated

- SitRep N°169 (30 Oct) raised Ituri's cumulative deaths 3,436 → 3,750 (highlights) after a
  harmonisation covering 97% of the province's health zones; N°170 (31 Oct) reverted. The block
  has now been out of the count for **forty-two** reporting days.
- **Ituri's organic trajectory has run past the harmonised figure by +339 with no step change**
  — 4,014 (6 Dec), 4,023, 4,032, 4,052, 4,070, 4,085, **4,089 (12 Dec)** against the 3,750
  highlighted on 30 Oct.
- **Three independent official reproductions of the series inside this window**, all asserted in
  code: the WHO Member State deck reproduces 12,888 / 6,416 / 3,637 for 7 December; ECDC's
  10 December update reproduces 12,956 / 6,445 nationally **and** Ituri 8,491 / 4,032
  provincially; ECDC's 3 December update reproduces the 1 December rows.
- If the block were real, ever-reported deaths at the anchor would be 6,598 + 314 = **6,912**
  and the series would carry 6,598/6,912 = **0.9546** of them. That is the floor of `harm_D`, and
  this round's prior keeps its lower bound (0.970) above it.

### 4.3 Post-mortem swabbing of death alerts — flat ratios, cleanest narration, worse structure

**The falsifiable test.** A community death enters the series only as a death confirmed by
post-mortem swab, so on any reporting day the national narrated swab total must be at least the
day's confirmed community deaths. The model computes both and prints the comparison:

| day | national narrated swabs | confirmed community deaths | verdict |
|---|---|---|---|
| 6 Dec | 137 | 36 | ok |
| 7 Dec | 115 | 15 | ok |
| 8 Dec | 64 | 15 | ok |
| 9 Dec | 169 | 35 | ok |
| 10 Dec | 60 | 27 | ok |
| 11 Dec | 136 | 15 | ok |
| 12 Dec | 118 | 14 | ok |

**ZERO failing days of seven** — against one of six last window and two of nine before that.
This is the cleanest narration of the series, and the model asserts the empty failure list.

The **province screen** — a province-day whose narrated swabs fall below a quarter of its own
burials carried out that day — flags **North Kivu on 8 December alone** (2 swabs with eight swab
failures against 69 burials) and **Ituri on no day at all** (last window it flagged Ituri on
3 Dec). Both the test and the screen are asserted in code.

**A denominator change that has to be handled explicitly.** Last window every North Kivu
swab-day carried *no* narrated carry-over, so its "alerts as processed" figure *was* its "new
alerts" figure. This window North Kivu narrates a carry-over on four of seven days and postpones
**76–99 alerts every single narrated day**. Comparing this window's as-processed denominator
against last window's effectively-new-only denominator would read the backlog as a collapse in
coverage. Both readings are therefore computed, and the **new-alerts-only** reading is the one
used for calibration, with the as-processed reading carried in the sensitivity table.

| measure | 6–12 Dec | 30 Nov – 5 Dec |
|---|---|---|
| Ituri swabs / alert | 349/473 = **0.738** | 0.566 FULL / 0.662 screen |
| Ituri safe burials / alert | 334/473 = **0.706** | 0.715 |
| North Kivu swabs / alert, **as processed** | 414/876 = **0.473** | 0.888 |
| North Kivu swabs / alert, **new alerts only** | 414/543 = **0.762** | 0.888 |
| North Kivu burials / alert, as processed | 474/876 = **0.541** | 0.774 |
| North Kivu burials / alert, **new alerts only** | 474/543 = **0.873** | 0.913 |
| **Ituri + NK burials / alert, new alerts only** | **808/1,016 = 0.795** | 0.817 |
| Haut-Uélé swabs / alert | 26/29 = **0.897** | 21 swabs, no denominator |
| Tshopo swabs / alert | 7/73 = **0.096** | 0.080 |
| Bas-Uélé swabs / alert | 3/11 = 0.273 (kept out of the pool) | 0.647 (kept out) |
| **Pooled (Ituri+NK+Tshopo), SCREEN, new-alerts-only** | **768/1,027 = 0.7478** | **0.7415** |
| Pooled, SCREEN, as-processed | 768/1,360 = 0.5647 | — |
| Pooled, FULL, new-alerts-only | 770/1,089 = 0.7071 | 0.6785 |
| + Haut-Uélé variant (new-alerts-only) | 0.7120 | — |
| WHO national burial **completion per request** (weekly) | **no update, fourth round running** | 0.904 (wk 46) |

Reading:

- **On the only cross-round-comparable rule the burial channel is FLAT: 0.7415 → 0.7478
  (+0.8%).** Ituri improved markedly (0.662 → 0.738 on the screen-consistent basis) and North
  Kivu fell (0.888 → 0.762 on the like-for-like basis); the two roughly cancel.
- **Burials per new alert are DOWN 2.6%** (0.8167 → 0.7953), Ituri 0.715 → 0.706 and North Kivu
  0.913 → 0.873.
- **The North Kivu backlog is the clearest deterioration.** Postponements at the end of the day
  were 90, 99, 89, 76, 89 and 78 on the six narrated days, a mean of 86.8 against 77.6 new alerts
  per day. Last window there was a single 86/87 spike; it is now the steady state. The
  bookkeeping is also internally inconsistent (90 postponed on 6 Dec but 87 carried into 7 Dec;
  89 postponed on 8 Dec but 72 carried into 9 Dec; 76 on 9 Dec but 98 carried into 10 Dec), so
  the backlog cannot be resolved into "late but completed" versus "never reached".
- **Haut-Uélé now has a denominator** on every day (26 swabs for 29 alerts, 26 burials) where
  last window it had a numerator and none. It is kept **out** of the headline pool so the pool
  stays the same three provinces as last round; the four-province variant is printed (0.7120).
- **Tshopo is the worst province and getting worse in absolute terms**: 7 swabs for 73 alerts,
  with **no complete safe burial at all on 10, 11 and 12 December**, against 17 community alerts
  on 11 December — in a province that also recorded more than twenty community deaths in one
  Kisangani health area on 14 December.
- **WHO's independent weekly completion measure (burials per burial REQUEST) has no update for a
  fourth round.** The 11 December deck's "**>95% of deaths have safe and dignified burials**" is
  on a *different* denominator (deaths already known to the system, not burial requests), so it
  is recorded as supportive context and explicitly **not** used to calibrate `rho_out`.

### 4.4 The zones with no service at all — what every ratio above is blind to

Every ratio in §4.3 conditions on an alert having been raised **and narrated by a province that
was reporting**. A health zone with no burial team, no testing and no narration contributes
*nothing* to the numerator or the denominator. Inside this window:

- **Seven Ituri health zones were cut off from humanitarian aid for about two weeks**, with
  **testing and safe burials prevented** and **1,000 contacts unmonitored** (Reuters, 10 Dec;
  Al Jazeera 11 Dec). That is a quarter of Ituri's 28 affected health zones.
- **Only 2 of Nizi's 20 health facilities remain operational**, with about 80% of that
  population displaced (WHO's Catherine Smallwood, 8 and 11 Dec). Nizi is one of the deck's
  high-incidence zones (949 observed cases) and its modelled ascertainment is **32%**.
- **Bunia's safe-burial teams struck 7–9 December**, leaving seven bodies unburied, and
  **Beni's burial pillar was on strike until 14 December**. Ituri's worst completion day of the
  window is 9 December (62 of 108, 57.4%), with the 27 postponements named at **Bunia**, Nizi,
  Mambasa and Mandima — the strike is visible in the in-repo data.

This is carried as an explicit named parameter (`ZONE_GAP_NOW`, §5.2 family E), not as prose.

### 4.5 Suspects never tested — a new, direct measurement

From 9 December INSP's surveillance line publishes **validated alerts** and **investigated
suspects** separately for the first time. It had previously reported investigation of validated
alerts at 100%.

| day | validated | investigated | share | transferred | of investigated |
|---|---|---|---|---|---|
| 6 Dec | 361 | 361 | 100% | 150 | 41.6% |
| 7 Dec | 499 | 499 | 100% | 262 | 52.5% |
| 8 Dec | 566 | 566 | 100% | 385 | 68.0% |
| **9 Dec** | **566** | **444** | **78.4%** | 267 | 60.1% |
| **10 Dec** | **439** | **370** | **84.3%** | 216 | 58.4% |
| **11 Dec** | **510** | **439** | **86.1%** | 275 | 62.6% |
| **12 Dec** | **447** | **374** | **83.7%** | 219 | 58.6% |
| pooled 9–12 Dec | 1,962 | 1,627 | **82.9%** | 977 | 60.0% |

- **Investigation of validated alerts: 100% → 82.9%.** A validated alert never investigated is a
  suspect never tested, which is exactly what `resid` covers. This is the most direct in-repo
  measurement of that channel the series has produced.
- **The apparent referral improvement is mostly a denominator artefact.** Referral of
  *investigated* suspects rises 49.0% → **58.1%**, but end-to-end **validated → isolated** is
  only **52.4%** against 49.0% — and on the four days that publish both, 977 of 1,962 = 49.8%,
  i.e. flat. The surveillance pillar names refusals of transfer, suspects not transported and
  (12 Dec) 18 suspects left unisolated in Tshopo because of refusals.
- **The counterweight, and it is strong.** The WHO deck reports **98.9% of alerts investigated
  in the last 21 days (87,664 of 88,663), ~100% since mid-October**, on a far wider denominator
  (~4,200 alerts/day against INSP's ~450–570 validated suspects/day) and over a window
  (≈12 Nov – 2 Dec) that *precedes* the 9–12 December deterioration. Both can be true. This is
  why the leg is weighted at 0.30 and damped rather than taken at face value (§5.3).

### 4.6 National surveillance throughput

The national daily "X samples analysed" headline stops after 5 December, so the test-coverage
indicator is rebuilt on the **Ituri + North Kivu** provincial totals, which are published every
day in **both** windows and cover ~97% of new confirmations. The level differs from last round's
national headline; only the **ratio across windows** enters the calibration.

| indicator | 6–12 Dec | 30 Nov – 5 Dec |
|---|---|---|
| Ituri+NK samples analysed / day | 491.1 | 482.2 |
| Ituri+NK pooled positivity | 12.80% | 13.03% |
| **Ituri+NK samples per confirmed case** | **7.814** | 7.674 (**+1.8%**) |
| INSP contact follow-up (mean of daily rates) | **80.91%** | 81.47% |
| INSP contact follow-up (pooled, 7/7 paired days) | 80.91% | 81.18% (on 3 days) |
| referral of *investigated* suspects | 58.1% | 49.0% |
| end-to-end validated → isolated | 52.4% | 49.0% |
| investigation of validated alerts | **82.9%** | 100% |
| suspects in isolation/day (series column) | 1,051 | 1,141 |
| new confirmed cases from known contacts | **21%** (WHO deck, 21 d to ~2 Dec) | 11% (Africa CDC, 3 Dec) |

Reading:

- **Test coverage is up slightly (+1.8%)** — throughput up and positivity slightly down, so the
  net is a little wider per case found. It remains far below the 10.96 samples per case of
  15–20 Nov on the national basis.
- **Contact follow-up is down slightly** (−0.56 points on the daily-rate mean, −0.27 on pooled),
  with 6 December's 75.0% the weakest day. North Kivu and Haut-Uélé are consistently the weakest
  provinces; Bas-Uélé, Nord-Ubangi and Sud-Ubangi are carried as "not available" throughout; the
  surveillance pillar names insecurity, displacement and refusals producing contacts lost to
  follow-up and zones not or only partly covered.
- **Laboratory throughput held nationally but failed in the small provinces**: Tshopo collected
  and received **46 samples over 7–11 December for ONE analysed with a valid result**; Bas-Uélé
  received six samples on 11 December and analysed none, with laboratory rooms overheating and
  no refrigerator or freezer; Haut-Uélé ran **3 of its 13 laboratories** throughout; INSP's own
  laboratory pillar named the Ituri analysis backlog explicitly on 6 December.
- **Post-mortem samples continue to test positive far more often than samples from the living** —
  North Kivu 20% on deaths against 15% on new samples (10 Dec), 23.1% against 6.7% (12 Dec) —
  INSP's own evidence that a large share of infections is ascertained only at or after death.
- **Active case-finding is published on two incompatible bases**: Africa CDC's 11% of newly
  detected cases from known contact lists (3 Dec) and the WHO deck's 21% of confirmed cases in
  the last 21 days from known contacts (121/569). Both are far below any target; neither is used
  as a calibration, only as direction.

### 4.7 Signals the permitted evidence does not let me assess

- **The never-alerted stage** — the share of true BDBV deaths that never generate a death alert
  at all — still has **no direct measurement with a denominator**. The seven cut-off Ituri zones
  are the first concrete, dated evidence that it is non-trivial, but they come with no count of
  deaths, so family E's size (§5.2) is a judgment, not a measurement.
- **Whether the North Kivu backlog is delay or loss** cannot be settled: the postponement
  bookkeeping does not reconcile day to day, so "late but completed" and "never reached" cannot
  be separated. Delay belongs to the late-reporting task; only the second part belongs here.
- **The investigation-completeness fall** (100% → 82.9%) may be a change in INSP's own narration
  convention rather than a change in practice: the separate "validated" and "investigated"
  columns appear for the first time on 9 December. Four days cannot distinguish the two.
- **No serosurvey, capture–recapture study or community mortality survey** exists for this
  outbreak (re-checked on the web at this cutoff).
- **Asymptomatic / paucisymptomatic infection** is not measurable here; it is why both live
  external anchors — which are stated on *infections* — are treated as **upper** bounds on the
  symptomatic-case multiplier.
- **How much of the Imperial move is model change rather than deterioration** cannot be settled
  from the deck: November reported a single national figure, December reports two. §5.6 handles
  this by using the geometric mean of the two December fits rather than the headline alone.

---

## 5. Parameters — every judgment call, its value and what it rests on

Each is (median, 5th, 95th). Changes against 2026-12-08 are stated explicitly.

| parameter | 2026-12-08 | **2026-12-15** | why |
|---|---|---|---|
| `f` true share of deaths outside the ETC/transit network | 0.666 [0.577, 0.750] | **0.665 [0.577, 0.750]** | derived as g + 0.048; g 0.6180 → 0.6168; offset held a fourth round |
| `rho_etc` capture of in-network deaths | 0.950 [0.888, 0.988] | **0.950 [0.888, 0.988]** | third consecutive window of exact closure; held |
| `rho_out` capture of out-of-network deaths | 0.628 [0.432, 0.800] | **0.623 [0.432, 0.800]** | A flat, D −2.6%, new zone-gap family E, B hold; **damped** (§5.2) |
| `resid` residual national reporting loss | 0.901 [0.795, 0.970] | **0.893 [0.795, 0.970]** | new investigation-completeness leg 1.000 → 0.829, down-weighted and damped (§5.3) |
| `harm_D` count harmonisation | 0.997 [0.965, 0.9998] | **0.998 [0.970, 0.9998]** | 42 days out, Ituri +339 past, three official reproductions in-window |
| `pre_D` pre-declaration block, deaths | 0.986 [0.966, 0.996] | **0.986 [0.967, 0.996]** | same absolute block (91.1 deaths; 24.2–222.7) over a larger cumulative |
| `pre_C` pre-declaration block, cases | 0.989 [0.972, 0.997] | **0.989 [0.973, 0.997]** | same absolute block (143.6 cases; 39.9–368.7) |
| `c_true` true CFR among all symptomatic cases | 0.365 [0.265, 0.500] | **0.365 [0.265, 0.500]** | held for a tenth round |
| `CFR_adj` (series basis) | 0.5110 [0.5058, 0.5247] | **0.5130 [0.5077, 0.5266]** | recomputed from the series at this anchor |
| external **case** factor 1/rho_C | 2.44 [1.60, 4.20] | **2.63 [1.60, 4.20]** | the 11 Dec WHO/Imperial/INRB deck: 34% / 40% national detection |
| external **death** factor 1/rho_D(series) | 2.17 [1.21, 3.78] | **2.17 [1.21, 3.78]** | epiforecasts unchanged at this cutoff |
| external death temper | 0.28 | **0.28** | the build and its diagnostics are unchanged |
| external case temper | 1.0 | **1.0** | unchanged |

### 5.1 `f` = 0.665 [0.577, 0.750] — **derived**, not typed

`F_MED = round(g + F_OFFSET, 3)` with `F_OFFSET = 0.048` held, so f = 0.616833 + 0.048 = 0.665.
Because `rho_out < rho_etc`, the **observed** community share is a *lower* bound on the true
share — the missed deaths are disproportionately the outside ones — so the median sits above `g`.

The offset is held for a fourth round because the counterweight is **sized directly** rather
than argued: North Kivu's death-alert origin breakdown now puts **66.7% of alerts in health-care
establishments** (7 Dec) against 47.1% two days earlier. A death of a known patient in a
non-compliant facility is labelled a community death but is **counted**, so the true
outside-the-network share cannot sit far above the observed one.

Pushing f up: the WHO deck's "~70% of all deaths are community deaths, stable"; Mandima's
>300/511; the seven cut-off Ituri zones; patients reported still being hidden in Butembo and
Katwa; >20 community deaths in one Kisangani health area. Pushing f down: North Kivu's 26
November order suspending wakes, requiem masses and memorial services and capping burial
attendance at 20; free care in 14 of Ituri's 36 health zones; Bunia's "village approach"
enlisting neighbourhood chiefs explicitly to reduce deaths at home. These are judged to offset,
and the deck's 70% is carried by the **upper bound (0.750)** rather than by the median. At
f = 0.700 the death factor moves ×1.58 → ×1.60 and the case factor ×2.29 → ×2.31 (sensitivity
table, §6).

**The pro-cyclicality caveat recorded in earlier rounds still applies**: deriving f from g is
mildly pro-cyclical because g falls when `rho_out` falls. This round g fell while `rho_out` also
fell, so the drift mildly damps the move — the opposite of last round's direction.

### 5.2 `rho_out` = 0.623 [0.432, 0.800] — four families, explicit weights, same damping

```
A  swab per NEW alert, screen-consistent (the only like-for-like cross-round reading):
      target = (O_PREV / POOL_PREV_SCREEN) x POOL_NOW_SCREEN
             = (0.628 / 0.7415) x 0.7478 = 0.84693 x 0.7478 = 0.6333          w = 0.40
D  burials per NEW alert, Ituri + North Kivu:
      target = 0.628 x (0.7953 / 0.8167)                    = 0.6115          w = 0.25
E  zones with NO burial / testing service at all (NEW):
      target = 0.628 x (1 - ZONE_GAP_NOW) = 0.628 x 0.90    = 0.5652          w = 0.25
B  WHO completion per REQUEST: no update for a fourth round -> HOLD = 0.628    w = 0.10
C  Reuters / Bunia: 707/1,077 = 0.6565 local, x (0.34/0.46) = 0.4853 national-equivalent,
                    on a measure that is itself an UPPER bound -> low tail stays open

weighted target = 0.40x0.6333 + 0.25x0.6115 + 0.25x0.5652 + 0.10x0.6280 = 0.6103
adopted = O_PREV x (target / O_PREV) ** RHO_OUT_DAMP
        = 0.628 x (0.6103 / 0.628) ** 0.30 = 0.628 x 0.99146 = 0.623
```

**`RHO_OUT_DAMP = 0.30` is held from last round**, for the same two checkable reasons: the
estimand is cumulative and this window's 266 deaths are 4.0% of the 6,598 cumulative the
reporting rate is about; and one window is not a trend. Holding it means the damping is not a
free knob tuned to this round's direction — last round it damped a rise, this round it damps a
fall.

**`ZONE_GAP_NOW = 0.10` is the one new free choice, and it is deliberately conservative.** A
zone-count-proportional reading would be far larger: seven of Ituri's 28 affected health zones
is 25% of the province's zones, cut off for about two of the window's weeks, and Ituri carries
65% of cumulative cases. 0.10 is well below that, because (i) burial activity demonstrably
continued in Ituri throughout (334 burials on 473 alerts), (ii) "about two weeks" and "seven
zones" are a news summary of a WHO briefing, not a count of deaths, and (iii) some of what the
cut-off prevents is *delay*, which belongs to the late-reporting task. Family E alone would give
`rho_out` = 0.565 and a death factor of ×1.64 (sensitivity table), so the choice is worth about
0.06 on the death factor — material, and therefore stated rather than buried.

Bounds: the **lower** bound is **held at 0.432**, because the Reuters national-equivalent bound
has *fallen* to 0.485 (it moved with the Imperial national/Greater-Bunia detection ratio, 0.836 →
0.739) and because the cut-off zones and the backlog are unquantified. The **upper** bound is
**held at 0.800**, because the deck's ">95% of deaths have a safe and dignified burial" is new
and positive, Haut-Uélé measured 0.897, and the narration test passed on every day. Holding both
bounds while the median falls widens the upper side, which honestly reflects a round in which
the measured ratios and the structural evidence point opposite ways.

Cross-checks printed by the model:

- **Internal-consistency inversion** (cumulative): `rho_out = [g/(1−g)]·[(1−f)/f]·rho_etc`
  = (0.6168/0.3832)·(0.335/0.665)·0.950 = **0.770**. Essentially unchanged for a seventh round
  and still a **standing tension** ~0.15 above the prior median: the inversion assumes the two
  channels differ only in capture, whereas the out-of-network pool also contains deaths of
  already-known confirmed patients (counted without a post-mortem swab), which biases it
  upward — and North Kivu's alert-origin breakdown now puts that contamination at 47–67% of
  alerts. Reported, not adopted. The incident-window version gives 0.689, which has fallen
  sharply with the community share.
- **Posterior closure**: the posterior `rho_D` implies `(1−f)rho_etc + f·rho_out = 0.7202`,
  i.e. `rho_out = 0.604` at the prior `f` and `rho_etc` — close to the 0.623 prior median, so
  the likelihoods are not fighting the mechanism.
- **Floor**: Mongbwalu retrospective record review, 57/102 = 0.559.
- **External benchmark**: Dalziel et al. 2018, 0.27–0.68 early, ≥0.83 by ~6 months.

### 5.3 `resid` = 0.893 [0.795, 0.970] — a damped, weighted three-leg cut

`resid` covers provinces or pillars not transmitting, **suspects never tested**, and records
never consolidated into the national series. It **excludes** the Ituri harmonisation block, which
`harm_D` carries separately, so the two are not double counted.

```
loss_prev = 1 - 0.901 = 0.099

test-coverage leg (RESID_TEST_ALPHA = 0.30, held):
    1 - 0.099 x (7.6737 / 7.8136) ** 0.30 = 1 - 0.099 x 0.99459 = 0.9015     w = 0.45
contact-follow-up leg:
    1 - 0.099 x (1 - 0.80914) / (1 - 0.81467) = 1 - 0.099 x 1.02984 = 0.8980  w = 0.25
investigation-completeness leg (NEW, RESID_INV_ALPHA = 0.30):
    0.901 x (0.82926 / 1.000) ** 0.30 = 0.901 x 0.94538 = 0.8518              w = 0.30

calibrated = 0.45x0.9015 + 0.25x0.8980 + 0.30x0.8518 = 0.8857
damped (RESID_DAMP = 0.50) toward the previous value:
    0.901 + 0.50 x (0.8857 - 0.901) = 0.8934  ->  0.893
```

**Why the investigation leg takes a multiplicative form.** The other two legs index the *loss*
(1 − resid) to a ratio of indicators. That form breaks here, because the previous value was
exactly 1.000 and (1 − 1.000) = 0 is not a usable denominator. The multiplicative form
`R_PREV × (INV_NOW/INV_PREV)^α` is the natural alternative, and `α = 0.30` — the same exponent
already used on the test-coverage leg — encodes explicitly that **most of a same-day
investigation shortfall is delay, which belongs to the late-reporting task**, not permanent
non-ascertainment. At α = 1.0 (the gap at face value) `resid` would be 0.874 and the death factor
×1.59; at α = 0 it is a hold at 0.901 and ×1.57. The choice is therefore worth about 0.02 on the
death factor and is carried in the sensitivity table.

**Why the leg is weighted at 0.30 and not higher.** The WHO deck reports 98.9% of alerts
investigated in the last 21 days, on a denominator about eight times wider and over a window
that largely *precedes* the deterioration. Two measurements of adjacent things disagree; the new
one is directly on target but rests on four days.

**Why contact follow-up stays down-weighted to 0.25.** Unchanged from last round: the rate is
measured on contacts *already listed*, the narrowest denominator in circulation, and Africa CDC's
27%-ever-listed figure makes the denominator problem explicit.

- **Improving**: Ituri+NK samples per confirmed case +1.8%; AFRO's Q4 self-assessment moves
  Laboratory 70 → 77, Surveillance 68 → 71 and Contact Tracing 60 → 62; the deck puts 21% of
  recent confirmed cases on known contact lists against Africa CDC's 11%; 19 health zones past
  42 days without a case; four provinces past 42 days.
- **Deteriorating**: investigation of validated alerts 100% → 82.9%; contact follow-up −0.56
  points with 6 December at 75.0%; 1,000 contacts unmonitored in the seven cut-off Ituri zones;
  Tshopo 46 samples collected for ONE valid result over 7–11 Dec and 18 suspects unisolated on
  12 Dec; Bas-Uélé six samples received and none analysed on 11 Dec with no refrigerator or
  freezer; Haut-Uélé 3 of 13 laboratories throughout; two Ituri laboratories stopped and three
  checkpoints closed in November; a *ville morte* called in Beni for 16 December against the
  response's management.

Bounds **held at [0.795, 0.970]**: the lower bound is not pulled down with the median because the
WHO deck's 98.9% is a genuine counterweight, and the upper is not pulled in because the AFRO
scores and the deck's contact figure are genuinely positive.

### 5.4 `harm_D` = 0.998 [0.970, 0.9998]

- **Forty-two** consecutive reporting days with the +314 Ituri block out of the count.
- **Ituri's organic trajectory is +339 past the harmonised figure** (4,089 at 12 Dec against the
  3,750 highlighted on 30 Oct), with no step change on any of the seven narrated days.
- **Three independent official reproductions of the series inside the window**: the WHO Member
  State deck (7 Dec national triple, including recoveries), ECDC's 10 December update (8 Dec
  national **and** Ituri rows) and ECDC's 3 December update (1 Dec rows). The second
  provincial-level match is why the lower bound tightens 0.965 → **0.970**, now comfortably above
  the 0.9546 that a wholly-real block would imply.

Kept below 1.000 because suspected cases and deaths are still reported as temporarily excluded
pending data standardisation; because Ituri's 493 "to be allocated" confirmed deaths have not
moved since 16 October; because tolls circulating in early December still span roughly two weeks
of lag, mostly unflagged; because the president's 272 health-worker infections (14 Dec) and the
deck's 396 (7 Dec) do not reconcile; and because ECDC still describes the figures as under
continuous review and harmonisation. The median of 0.998 corresponds to ever-reported deaths of
6,598/0.998 = **6,611**, i.e. about **one twenty-fourth** of the block (or an equivalent amount of
unconsolidated data elsewhere) still treated as real, against one sixteenth last round. The
posterior effect is bounded: case factor ×2.28 at `harm_D` = 0.9998, ×2.29 at base, ×2.34 at
0.955; death factor ×1.57–×1.58 throughout.

### 5.5 `c_true` = 0.365 [0.265, 0.500] — held for a tenth round

- Under-ascertainment-**adjusted** BDBV CFR (the only benchmark that *is* `c_true`): 31.4%
  pre-intervention, 25.1% post (EID 2026). Pooled historical BDBV 32.8% (25.8–40.2).
- Internal anchor, **still not refreshed in seven weeks**: Africa CDC's end-October health-worker
  figures — the best-ascertained, earliest-treated subgroup — 63/397 = 15.9% on the data of
  25 Oct. The WHO deck gives 396 health-worker infections as of 7 December but **no health-worker
  death count**, so the anchor cannot be updated. A **lower** bound, carried by the 0.265 tail.
- **Upper side**: epiforecasts' structural infection CFR is 0.46–0.57 (60% CrI), still above the
  whole published BDBV benchmark range, so it is admitted at the `hi` bound only.
- **New corroboration that the enrichment tracks ascertainment, and it is the cleanest yet.**
  North Kivu's confirmed CFR is **57.3%** at the anchor against Ituri's **47.6%**, and the
  WHO/Imperial deck puts North Kivu's infection ascertainment at **25%** against Ituri's **48%**.
  The province detecting fewer infections is the one with the higher apparent CFR — exactly the
  mechanism `c_true / CFR_adj` encodes, now visible across provinces within the same country and
  the same week.
- **Coherence check, and it now lands with room to spare.** Imperial's 34% applied to this anchor
  implies **38,853 infections**; this model's death channel implies (6,598/0.998)/0.634 =
  **10,426** true deaths; the implied **infection fatality ratio is 10,426/38,853 = 0.2683**. A
  symptomatic-case CFR must sit at or above the infection fatality ratio, and 0.365 does, with an
  implied symptomatic fraction of infections of 0.735 — well inside what is plausible for a
  filovirus. The model asserts this and prints `OK`. Last round the same check gave 0.3491, i.e.
  a symptomatic fraction of 0.96, which was uncomfortably tight; the Imperial update has relieved
  it.
- Care-seeking evidence from inside the outbreak remains worse than the parameter implies:
  patients still being hidden in Butembo and Katwa; about half of *investigated* living suspects
  still not reaching a centre; post-mortem samples testing positive two to four times as often as
  new samples from the living. That argues `c_true` is *lower* than 0.365, i.e. the case factor
  *higher*. No benchmark has moved, so the parameter is held and the argument is carried as an
  asymmetry in §8 rather than as a point move.

### 5.6 External likelihoods

**Case** (on 1/`rho_C`, full weight): **2.63 [1.60, 4.20]**, built by the same blend as last
round, with the weight itself a named parameter (`EXT_C_W_LIVE = 0.70`, held):

```
live anchors (both UPPER bounds on the symptomatic factor, because stated on INFECTIONS)
    WHO CC Imperial College London + INRB, deck of 11 Dec, estimates as of 2 Dec:
        national patch fit   1/0.34 = 2.941   (33-36% -> 2.78 - 3.03)
        national single fit  1/0.40 = 2.500   (39-41% -> 2.44 - 2.56)
        geometric mean                        = 2.712      (was 1/0.46 = 2.174 on 8 Nov)
    epiforecasts, data to 4 Dec, UNCHANGED, log-central of the 60% CrI:
        sqrt(22,120 x 32,170) / 12,668 = 26,676 / 12,668   = 2.106
    mean of the two                                        = 2.409   (was 2.140)
stale official statements
    WHO 3-4x (28 Aug, 122 d)  Africa CDC 3x (2 Sep, 101 d)  Yap Boum 2.5-3.3x (21 Aug, 113 d)
    mean                                                   = 3.133
blend, 0.7 live / 0.3 stale:  0.7 x 2.409 + 0.3 x 3.133    = 2.626
adopted: 2.63  (2.44 last round)
```

**Why the geometric mean of the deck's two national fits, and not the headline 34%.** The
November deck reported *one* national figure (46%); the December deck reports *two* (patch 34%,
single fit 40%) and does not say which to prefer. Part of the 46 → 34 move may therefore be the
new two-fit presentation rather than pure deterioration: on the single fit the like-for-like move
is 46% → 40%, a factor move 2.17 → 2.50. The likelihood is specified on the log scale, so the
geometric mean of the two factors (2.712) is the natural centre, and it also sits close to the
deck's own case-weighted provincial aggregate (Σ cases / Σ cases/detection = 11,962/30,772 =
38.9%, i.e. ×2.57). Both endpoints are carried in the sensitivity table: at 2.94 the case factor
is ×2.34, at 2.50 it is ×2.24, against the published ×2.29.

**Bounds held.** The **lower** bound stays at 1.60 because the epiforecasts page's own floor on
*infections* is unchanged at 1.5× and the symptomatic factor must sit at or below the infection
factor. The **upper** bound stays at 4.20: the stale official 3–4× keeps the tail open, and the
December escalation (seven cut-off Ituri zones, Nizi, the burial strikes, Mabalako's doubling)
is a reason not to narrow it. The case likelihood keeps full weight (`EXT_C_TEMPER = 1.0`)
because it rests on two live sources, one of them official, uncertainty-quantified and only
**ten days** behind the anchor, and because it is the only statement about the case stream.

**Death** (on 1/`rho_D(series basis)`, tempered **0.28**, unchanged): built from the unchanged
epiforecasts build, with geometric centres of the 60% interval because the likelihood is
specified on the log scale:

```
median  sqrt(0.46 x 0.57) x sqrt(22,120 x 32,170) / 6,289 = 0.51206 x 26,676 / 6,289 = 2.17
lo 5%   0.41 x 18,602 / 6,289 = 1.21        hi 95%  0.62 x 38,353 / 6,289 = 3.78
```

The 12,668 confirmed cases of the 4 Dec cut-off are asserted against the repo series in code, and
the 6,289 deaths are read from the series for the same date because the page does not publish a
death count. **The temper is held at 0.28** because the build and its convergence diagnostics are
unchanged, and the same four structural reasons apply: their cumulative infection count is
prior-dominated; their structural infection CFR sits above the whole published BDBV benchmark
range, so the near-equality of case and death ascertainment it implies is an identifying
assumption, not a measurement; the page reports no stream-specific ascertainment fraction, so the
death stream cannot be validated; and it is not independent of the case likelihood. It is now
eight days behind the anchor. Turning it off entirely gives ×2.28/×1.57 and full weight gives
×2.31/×1.60, so the choice is not load-bearing.

---

## 6. Result, and how the CSV values follow

```
deterministic medians            rho_C = 0.4594 (×2.18)   rho_D = 0.6450 (×1.55)
Monte-Carlo, likelihoods OFF     rho_C = 0.4528 (×2.21)   rho_D = 0.6433 (×1.55)
Monte-Carlo posterior            rho_C = 0.4373 (×2.29)   rho_D = 0.6342 (×1.58)   ESS 273,202/300,000
```

Deterministic arithmetic, reproducible by hand from the medians in §5:

```
channel mix = (1 − 0.665)×0.950 + 0.665×0.623 = 0.318250 + 0.414295 = 0.732545
rho_D       = 0.732545 × 0.893 × 0.986                          = 0.645004
CFR_adj(ER) = 0.5130 / 0.998                                    = 0.514049
rho_C       = (0.365 / 0.514049) × 0.645004 × (0.989 / 0.986)   = 0.459378
```

(The Monte-Carlo medians sit below the deterministic ones because the priors are asymmetric on
the logit/log scales; both are printed.)

The CSV rows are the **posterior quantiles** of `rho_C` and `rho_D` at the 5th, 10th, …, 95th
percentiles, rounded to 3 dp, with `underreporting_rate = 1 − reporting_rate` and
`underreporting_factor = 1 / reporting_rate` computed **from those rounded values** and with the
tails reversed (both transforms are decreasing). No forecast value is typed into any script.
Worked examples:

```
cases   rho_C  5th 0.3224 -> 0.322   50th 0.4373 -> 0.437   95th 0.5918 -> 0.592
        underreporting_rate   lo90 = 1 - 0.592 = 0.408   median = 1 - 0.437 = 0.563
        underreporting_factor hi90 = 1/0.322  = 3.11     median = 1/0.437  = 2.29
deaths  rho_D  5th 0.5105 -> 0.511   50th 0.6342 -> 0.634   95th 0.7561 -> 0.756
        underreporting_rate   lo90 = 1 - 0.756 = 0.244   median = 1 - 0.634 = 0.366
        underreporting_factor hi90 = 1/0.511  = 1.96     median = 1/0.634  = 1.58
```

### Why cases and deaths differ, and why both moved this round

The delay-adjusted fatality among **ascertained** cases is 0.5130 on the series basis and 0.5140
on the ever-reported basis — about **1.41×** the assumed true CFR among all symptomatic cases
(0.365), up from 1.40× last round. That ratio *is* the case/death ascertainment gap: a
confirmed-case series whose members die at 1.41 times the population rate is one that is missing
the milder half of the disease.

Mechanistically the asymmetry is structural: deaths have a dedicated **active** detection arm —
death alert → safe-and-dignified burial → post-mortem swab — with no counterpart for mild living
cases, who are reached only if they present or if a contact investigation finds them. Within this
window the asymmetry is visible directly: 1,016 new burial alerts were raised in Ituri and North
Kivu alone against 266 confirmed deaths nationally; post-mortem samples carried 20–23% positivity
in North Kivu against 7–15% among new living samples; only 21% of confirmed cases in the last 21
days came from known contacts; and only 60% of *investigated* living suspects reached a centre,
with 17% of validated alerts never investigated at all. The implied true CFR comes back at
**0.345**, inside the pooled BDBV benchmark of 0.258–0.402, which is the model's main internal
consistency check on the split.

**The cross-province evidence is new and it is the strongest version of this argument so far.**
Imperial/INRB put North Kivu's infection ascertainment at 25% against Ituri's 48%; the repo series
puts North Kivu's confirmed CFR at 57.3% against Ituri's 47.6%. Lower ascertainment, higher
apparent CFR — the same relationship the coherence identity asserts, measured independently
across two provinces in the same week.

**Note the direction of this round's moves.** Lowering `rho_out` and `resid` lowers `rho_D` and,
through the coherence identity, lowers `rho_C` too — but only a little: the deterministic `rho_C`
falls 0.4668 → 0.4594 and the unweighted Monte-Carlo median 0.4572 → 0.4528. The published case
rate falls much further, 0.453 → 0.437, and **almost all of that extra is the external case
anchor** rising 2.44 → 2.63 on the Imperial deck. Turning the case likelihood off entirely gives
×2.22 against the published ×2.29, so the deck is worth about ×0.07 of the ×0.08 move. The death
factor's move (×1.55 → ×1.58) is roughly half mechanism and half the joint pull of the case
likelihood through the coherence identity (the death likelihood alone, with the case one off,
gives ×1.57).

### Implied corrected totals (context only — the CSV reports rates and factors)

- **Cases**: 13,210 / 0.437 ≈ **30,210** (90% ≈ 22,320 – 41,060).
- **Deaths**: on the ever-reported base (6,598 / 0.998 = 6,611) ÷ 0.634 ≈ **10,430**
  (90% ≈ 8,740 – 12,930). Read off the series anchor alone it is 6,598 / 0.634 ≈ 10,400.
- **Cross-check against the two live external anchors.** epiforecasts' 60% CrI on cumulative
  infections, scaled to this anchor (×13,210/12,668), is **23,070 – 33,550**, and 30,210 sits
  inside it (asserted). Imperial/INRB's 34% detection applied to this anchor gives **38,850
  infections** (the single fit's 40% gives 33,030), so our implied corrected *symptomatic* case
  total now sits **22% below** the patch fit and **9% below** the single fit. **The standing
  tension of the last two rounds — that implied symptomatic cases sat just *above* Imperial's
  implied infection total, which is strictly impossible — is resolved**, and both inequalities
  are now asserted in code.

### Posterior sensitivity (full 120k-draw re-runs, `…_sensitivity.json`)

The BASE row reproduces the CSV (the 90% upper bound prints 3.10 against the published 3.11, a
120k-vs-300k Monte-Carlo difference at the last printed digit).

| variant | case factor | death factor | implied true CFR |
|---|---|---|---|
| **BASE** | **×2.29 [1.69, 3.10]** | **×1.58 [1.32, 1.96]** | 0.345 |
| `harm_D` = 0.9998 (block spurious) | ×2.28 | ×1.58 | 0.347 |
| `harm_D` = 0.997 (last round's value) | ×2.29 | ×1.58 | 0.345 |
| `harm_D` = 0.955 (block wholly real) | ×2.34 | ×1.57 | 0.351 |
| `rho_out` at last round's 0.628 (hold) | ×2.28 | ×1.57 | 0.345 |
| `rho_out` at the undamped weighted target 0.610 | ×2.30 | ×1.59 | 0.347 |
| `rho_out` at family A alone (swab per new alert) 0.633 | ×2.28 | ×1.57 | 0.344 |
| `rho_out` at family D alone (burials per new alert) 0.612 | ×2.29 | ×1.59 | 0.346 |
| `rho_out` at family E alone (zone-service gap) 0.565 | ×2.33 | ×1.64 | 0.351 |
| `rho_out` at the AS-PROCESSED screen pool 0.478 (backlog at face value) | ×2.41 | ×1.73 | 0.359 |
| `rho_out` at the Reuters/Bunia national-scaled bound 0.485 | ×2.40 | ×1.72 | 0.359 |
| `rho_out` at the Mongbwalu record review 0.559 | ×2.34 | ×1.64 | 0.352 |
| `rho_out` at WHO week-46 burial completion 0.904 | ×1.95 | ×1.26 | 0.324 |
| `rho_out` at its floor 0.432 | ×2.54 | ×1.84 | 0.363 |
| `resid` at last round's 0.901 (hold) | ×2.28 | ×1.57 | 0.345 |
| `resid` at the undamped calibration 0.886 | ×2.29 | ×1.58 | 0.346 |
| `resid` at the test-coverage leg alone 0.902 | ×2.28 | ×1.57 | 0.345 |
| `resid` at the contact-follow-up leg alone 0.898 | ×2.28 | ×1.57 | 0.345 |
| `resid` at the investigation-completeness leg alone 0.852 | ×2.32 | ×1.61 | 0.348 |
| `resid` with the investigation gap at FACE VALUE (α = 1.0) → 0.874 | ×2.30 | ×1.59 | 0.347 |
| `resid` at its lower bound 0.795 | ×2.46 | ×1.75 | 0.356 |
| `f` at last round's 0.666 | ×2.29 | ×1.58 | 0.345 |
| `f` at 0.700 (the WHO deck's ~70%) | ×2.31 | ×1.60 | 0.347 |
| `c_true` at the pooled BDBV 0.328 | ×2.46 | ×1.56 | 0.316 |
| `c_true` at the EID adjusted 0.314 | ×2.52 | ×1.55 | 0.308 |
| `c_true` at the epiforecasts structural 0.512 | ×1.77 | ×1.65 | 0.466 |
| external case likelihood off | ×2.22 | ×1.56 | 0.353 |
| external case median 2.44 (last round's) | ×2.22 | ×1.56 | 0.353 |
| external case median 2.94 (Imperial PATCH fit alone, 34%) | ×2.34 | ×1.59 | 0.340 |
| external case median 2.50 (Imperial SINGLE fit alone, 40%) | ×2.24 | ×1.57 | 0.350 |
| external case median 2.11 (epiforecasts alone) | ×2.03 | ×1.54 | 0.378 |
| external case median 2.41 (live anchors only, no stale blend) | ×2.20 | ×1.56 | 0.355 |
| external death likelihood off (temper 0) | ×2.28 | ×1.57 | 0.345 |
| external death likelihood at full weight | ×2.31 | ×1.60 | 0.347 |
| both external likelihoods off | ×2.21 | ×1.55 | 0.353 |

Deterministic single-parameter sweeps (printed by the model) span ×3.00–×1.59 on cases as
`c_true` moves across its full benchmark range, and ×1.24–×1.88 on deaths as `rho_out` moves from
WHO's week-46 completion reading to its floor. `c_true` and `rho_out` remain the two parameters
that matter most; the three damping parameters are worth about ×0.02 each.

---

## 7. Comparison with the previous round (2026-12-08)

`prior_forecasts/` is not mounted in this run; the comparison is against
`forecasts/underreporting/2026-12-08_full.csv` in the repository.

| | 2026-12-08 (anchor 2026-12-05) | **2026-12-15 (anchor 2026-12-12)** |
|---|---|---|
| cases, reporting rate | 0.453 [0.335, 0.596] | **0.437 [0.322, 0.592]** |
| cases, factor | ×2.21 [1.68, 2.99] | **×2.29 [1.69, 3.11]** |
| deaths, reporting rate | 0.644 [0.519, 0.762] | **0.634 [0.511, 0.756]** |
| deaths, factor | ×1.55 [1.31, 1.93] | **×1.58 [1.32, 1.96]** |

**How the previous round compared with what has since been observed.** Last round made six live
bets; five can now be scored.

1. **`harm_D` = 0.997 (the +314 Ituri block is mostly spurious).** *Vindicated a fourth time, and
   more strongly.* Forty-two days out; Ituri's organic trajectory now +339 past the harmonised
   figure; and three independent official reproductions of the series landed inside the window,
   two of them at provincial level. `harm_D` is raised to 0.998 and its floor tightened again.
2. **`rho_out` = 0.628, a damped restoration on the screen-consistent swab ratio.** *Half right.*
   The screen-consistent ratio did hold (0.7415 → 0.7478) and the narration test improved to a
   perfect score, so the measured basis of the restoration survived. But the damping was
   vindicated for a different reason than expected: the restoration did not continue, and the
   structural evidence (cut-off zones, burial strikes, a permanent North Kivu backlog) turned
   decisively negative. The parameter gives back most of last round's +0.013.
3. **"Is the burial-channel improvement real or compositional? …the first thing the next round
   should re-test."** *This was the right question and the answer is: compositional.* Imperial's
   own regional estimates now show North Kivu's ascertainment at 25% against Ituri's 48%, while
   North Kivu carries most new cases — and North Kivu's measured swab ratio did fall this window
   (0.888 → 0.762 like-for-like) while Ituri's rose. The pooled number was flat because the two
   cancelled.
4. **`resid` = 0.901, restored by +0.003 on partly recovered indicators with the contact leg
   down-weighted.** *Right to be small, wrong in sign.* Test coverage did keep improving (+1.8%),
   but contact follow-up fell back and a new and more direct indicator — investigation of
   validated alerts — fell from 100% to 82.9%. `resid` gives back the restoration and more.
5. **"The December security escalation is carried only in the tails. If the evacuations, lab
   closures and displacement of 1–8 December persist, the next round's window will measure them
   directly and both medians should be expected to fall."** *Correct, and acted on.* They
   persisted and worsened (seven zones cut off, Nizi, two burial-pillar strikes), and both
   medians have fallen. Keeping the low tails open rather than cutting the medians a week early
   was the right call: the measured ratios, which a premature cut would have contradicted, held
   flat.
6. **"The Imperial overshoot has widened… a third consecutive round without a refreshed official
   ascertainment figure would make it harder to dismiss."** *Resolved, and in the opposite
   direction to the worry.* The refreshed figure arrived and moved sharply **down**, so implied
   corrected symptomatic cases (30,210) now sit 22% *below* Imperial's implied infection total
   rather than above it. The tension is gone.

**What I changed, and why**

1. **Moved the external case anchor 2.44 → 2.63** on the WHO/Imperial/INRB deck of 11 December,
   using the **geometric mean of the deck's two national fits** rather than its headline, because
   November reported one national figure and December reports two and part of the move may be
   presentational. Both endpoints are in the sensitivity table.
2. **Cut `rho_out` 0.628 → 0.623**, adding an explicit fourth family (`ZONE_GAP_NOW = 0.10`) for
   the health zones with no burial or testing service at all — the gap every swab/alert ratio is
   blind to — with explicit weights and the same held damping.
3. **Cut `resid` 0.901 → 0.893**, adding a third leg for **investigation of validated alerts**
   (100% → 82.9%), weighted at 0.30 and damped by an exponent that says most of a same-day
   shortfall is delay, because the WHO deck reports 98.9% on a wider denominator.
4. **Switched the test-coverage indicator to the Ituri + North Kivu provincial basis**, because
   INSP stopped publishing the national daily samples-analysed headline after 5 December. Only
   the ratio across windows enters, and both windows are computed on the new basis.
5. **Made the North Kivu alert denominator explicit on two bases** (as processed / new alerts
   only) and calibrated on the new-alerts-only reading, because last window's North Kivu swab-days
   carried no narrated carry-over and this window's carry 76–99 every day. Calibrating on the
   as-processed reading would have read a backlog as a coverage collapse (it would give `rho_out`
   0.478 and a death factor of ×1.73 — in the sensitivity table).
6. **Raised `harm_D` 0.997 → 0.998 and tightened its floor 0.965 → 0.970**, on the WHO deck's and
   ECDC's reproductions of the series.
7. **Held `f`'s offset, `rho_etc`, `c_true`, both external tempers, the external live weight and
   every prior bound**, so that this round's move is attributable to three named changes rather
   than to a general re-tuning.

---

## 8. Main uncertainties, with their direction

- **The Imperial move is one source and one month.** A 46% → 34% national fall in 24 days is
  large, and the deck changed its own presentation at the same time. The geometric-mean treatment
  splits the difference (×2.71 against ×2.94 headline and ×2.50 single-fit), but if the move is
  mostly presentational the case factor is overstated here by about ×0.05; if it is real and
  continues, it is understated by about ×0.05. This is the single largest open question and the
  **first thing the next round should re-test**, against both the January deck and any refreshed
  epiforecasts build.
- **`c_true` still dominates the case factor.** Across its full benchmark range the case factor
  spans ×1.77 to ×2.52 in the full posterior and ×1.59 to ×3.00 deterministically. The
  care-seeking evidence (21% of cases from known contacts, 60% referral of investigated suspects,
  17% of validated alerts never investigated, post-mortem positivity two to four times that of
  living suspects, patients reported hidden in Butembo and Katwa) argues it is **lower** than
  0.365 and therefore that the case factor is **understated** here.
- **`rho_out` dominates the death factor**, spanning ×1.26 to ×1.84 across its plausible readings.
  The residual risk is **two-sided**: the measured swab ratios are flat and the deck says >95% of
  deaths get a safe burial (arguing the death factor is overstated), while the zone-service gap,
  the backlog, the two burial strikes and the Reuters bound of 0.485 all argue it is understated.
- **The never-alerted stage remains unmeasured.** Family E is the first attempt to price it, and
  its size (0.10) is a judgment, not a measurement. It is worth ×0.06 on the death factor.
- **Is the investigation-completeness fall real or narration?** The separate "validated" and
  "investigated" columns appear for the first time on 9 December, and the WHO deck's 98.9% over a
  partly overlapping window says the opposite. Four days cannot settle it; the leg is weighted at
  0.30 and damped, and a January reading will.
- **Count harmonisation is now a very small term.** The one precedent for a real harmonisation
  (22 Jul 2026) stuck immediately and permanently in the series; this one has not, across 42 days
  and three official reproductions. The residual 0.002 covers the excluded suspected cases and
  deaths, Ituri's 493 unallocated deaths and the unreconciled health-worker-infection counts.
- **The Beni *ville morte* of 16 December** falls just after the anchor. If it becomes a sustained
  withdrawal of community cooperation in the province now carrying most cases, the next round's
  window will measure it on both channels, and both medians should fall again.

---

## 9. Self-check (executed by `…_selfcheck.py`, which re-reads the CSV from disk — 343 assertions, all passed)

- `reporting_rate` ∈ (0,1], `underreporting_rate` ∈ [0,1), `underreporting_factor` ≥ 1 on
  **every** column of **every** row.
- Per metric the three quantities are the same distribution under the stated transforms: for
  column index *i*, `underreporting_rate[i] = 1 − reporting_rate[18−i]` (tolerance 5e-4) and
  `underreporting_factor[i] = 1 / reporting_rate[18−i]` (tolerance 5e-3), checked for the median
  and all nine bound pairs — e.g. cases: median 0.437 → 0.563 and ×2.29; `underreporting_rate`
  lo90 0.408 = 1 − 0.592 (`reporting_rate` hi90); `underreporting_factor` hi90 3.11 = 1/0.322
  (`reporting_rate` lo90). Deaths: median 0.634 → 0.366 and ×1.58; `underreporting_rate` lo90
  0.244 = 1 − 0.756; `underreporting_factor` hi90 1.96 = 1/0.511.
- Ordering `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90` on all six rows.
- Exactly **6 rows**; header matches the contract exactly and is byte-identical to
  `2026-12-08_full.csv`; no `horizon` or `days_from_anchor` column; `country` = DRC on every row;
  `anchor_date` = 2026-12-12 matches the anchor **re-derived from the series inside the
  self-check**, as do the anchor counts (13,210 / 6,598); rates to 3 dp and factor to 2 dp
  (checked digit by digit).
- Case/death difference justified in §6 and consistent in sign (`rho_C` < `rho_D` and the case
  factor above the death factor, both asserted).
- Every CSV value is a posterior quantile produced by
  `reasoning/code/2026-12-15_underreporting-full_model.py`; no forecast value is typed into any
  script, and the full-posterior BASE row of `…_sensitivity.py` reproduces the published medians
  and 90% bounds (3.10 against 3.11 at the last printed digit, a 120k-vs-300k difference).
- Every current-outbreak figure traces to an in-repo file (`DRC_numerical_data_daily.csv` for all
  counts; the summary JSONs for the window indicators), and every web input is cited in §3 with a
  URL and a date, all published at or before 2026-12-15T01:07Z.
