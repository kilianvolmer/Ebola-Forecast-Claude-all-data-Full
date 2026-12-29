# Current-underreporting nowcast — 2026 Bundibugyo outbreak, DR Congo

**forecast_date** 2026-12-29 · **information cutoff** 2026-12-29T01:14:00Z · **country** DRC
**anchor_date** 2026-12-25 · **anchor** 14,001 cumulative confirmed cases / 7,066 cumulative confirmed deaths

**Output** `forecasts/underreporting/2026-12-29_full.csv` (6 rows)
**Code**
`reasoning/code/2026-12-29_underreporting-full_model.py` (produces every CSV value),
`reasoning/code/2026-12-29_underreporting-full_selfcheck.py` (re-reads the CSV from disk, re-derives the anchor from the series, **715 assertions, all passed**),
`reasoning/code/2026-12-29_underreporting-full_sensitivity.py` (41 full 120k-draw posterior re-runs),
with `…_cfr.json`, `…_diagnostics.json` and `…_sensitivity.json` written alongside.

| metric | reporting rate (median) | 90% interval | underreporting rate | **underreporting factor** | 90% interval |
|---|---|---|---|---|---|
| cases | 0.437 | 0.322 – 0.589 | 0.563 | **× 2.29** | 1.70 – 3.11 |
| deaths | 0.637 | 0.513 – 0.758 | 0.363 | **× 1.57** | 1.32 – 1.95 |

This is a **present-state nowcast keyed to `anchor_date`**: of all true BDBV cases (by symptom
onset) and deaths (by date of death) in DRC up to 2026-12-25, the share **ever** reported as
laboratory-confirmed, including reports that arrive after the anchor. It is *not* a four-week
forecast of counts, regime or spillover, and it is *not* the late-reporting task — reports
still pending are **not** underreporting here.

---

## 0. What moved this round, in one paragraph

**Last round's open question was answered in the negative, and the answer roughly cancels a
genuine improvement elsewhere.** The 2026-12-22 round flagged *"Is Ituri's improvement real or
a reporting artefact? … the first thing the next round should re-test"*: Ituri's swabs per
handled death alert fell **0.8421 → 0.7727** (−8.2%) and its safe burials per handled alert
**0.8078 → 0.7294** (−9.7%), so most of last round's Ituri gain reversed. Against that, North
Kivu's **backlog was worked down** (108 alerts carried into 19 December, 46 postponed on
23 December, 77 at the end of 25 December, against a backlog that had been *growing* to 110
last round), it narrated a swab count on **every** day it narrated alerts — so last round's two
named imputations are retired — and contact follow-up recovered **75.58% → 79.15%** after the
pay strike was lifted. Two indicators clearly deteriorated: **samples analysed per confirmed
case fell 16.2%** (9.657 → 8.089, part of it probably a holiday-week throughput effect, i.e.
delay) and **investigation of validated alerts fell 5.7 points** (82.99% → 77.25%), with
end-to-end validated → isolated down to 47.3%. The genuinely *new* evidence is about the stage
the model has never been able to measure: **Kisanga island (Kisangani) ran more than 30
community deaths from late November before Ebola was confirmed there on 26 December**, and
**Reuters reports a rebel-run parallel response recording 44 cases and 24 deaths for areas the
national tally carries as 11 and 7**. Those are the first two quantified instances of the
never-alerted / never-consolidated stage in this outbreak, so `ZONE_GAP_NOW` rises 0.10 → 0.12
and `harm_D` is cut 0.998 → 0.997. Externally, epiforecasts refreshed (data to 18 December) and
its implied case multiplier eased 2.121 → 2.053; the WHO Member State deck series carries
**still no new Ebola deck**, so the Imperial/INRB 34%/40% estimate is held and is now **23 days**
behind the anchor. Net: `rho_out` **holds at 0.629**, `resid` eases **0.891 → 0.889**, and the
published factors move **×2.28 → ×2.29** on cases and **×1.57 → ×1.57** (flat) on deaths.

---

## 1. Frame and anchor

`anchor_date` is **derived in code, never asserted**: the latest date on or before the cutoff on
which `data/processed/DRC_numerical_data_daily.csv` reports cumulative confirmed cases or
deaths. This round it is **2026-12-25**, and it agrees with the runtime frame.

```
C_T = 14,001 confirmed cases     D_T = 7,066 confirmed deaths
crude CFR = 7,066 / 14,001 = 0.50468          (INSP SitRep N°225 prints 50.5%)
recovered (series, same date) = 3,945          suspected cases in isolation = 846
resolved-case CFR = 7,066 / (7,066 + 3,945) = 0.6417
outcome-known share = (7,066 + 3,945) / 14,001 = 0.7864
```

The series is monotone in both columns over all 215 usable rows and never has deaths above
cases (asserted in the model **and** re-asserted row by row in the self-check).

### 1.1 One disagreement with the series, recorded

The series' last two rows carry **no** cumulative confirmed cases or deaths: 2026-12-26 is blank
throughout and 2026-12-27 carries only recoveries (3,963) and suspected cases in isolation (900).
INSP's own SitReps **N°226 (26 Dec) and N°227 (27 Dec)**, narrated in
`data/spread-summaries/spread_summary.json`, *do* publish cumulative totals for those two days —
**14,082 / 7,114** and **14,141 / 7,139**. The processed series has not yet absorbed them. The
task's reference for all counts is the series, so **the anchor stays 2026-12-25**; the two
narrated rows are carried in the diagnostics only, and the model asserts that both series rows
are blank so that a future fill-in fails the script rather than being silently absorbed.

### 1.2 The window, and a four-unit narration gap

The anchor window is the **seven reporting days 19–25 Dec** (INSP SitReps N°219–N°225).

| reporting day | community (post-mortem swab) | in treatment/transit centre | total | series Δ deaths | narrated new cases | series Δ cases |
|---|---|---|---|---|---|---|
| 19 Dec (N°219) | 28 | 15 | 43 | 43 | 71 | 71 |
| 20 Dec (N°220) | 26 | 10 | 36 | 36 | 72 | 72 |
| 21 Dec (N°221) | 24 | 14 | 38 | 38 | 50 | 50 |
| 22 Dec (N°222) | 26 | 12 | 38 | 38 | 69 | 69 |
| 23 Dec (N°223) | 12 | 7 | 19 | 19 | 47 | 47 |
| 24 Dec (N°224) | 28 | 15 | 43 | **47** | 71 | 71 |
| 25 Dec (N°225) | 25 | 20 | 45 | 45 | 55 | 55 |
| **total** | **169** | **93** | **262** | **266** | **435** | **435** |

Cases close **exactly on all seven days**. Deaths close exactly on six of seven; on 24 December
the SitRep's own internal arithmetic is short by four (6,974 + 43 = 7,017 against its own stated
cumulative 7,021). The same four units appear in the **Ituri** line (Ituri 4,206 → 4,224 on
24 December against a narrated 14), so the gap is traced rather than left floating. The model
asserts `|gap| ≤ 4` on every day, asserts that 24 December is the *only* non-zero day, and
asserts the Ituri attribution.

**The window's incident CFR is 266/435 = 0.6115**, against 202/356 = 0.5674 for 13–18 Dec. Cases
per day rose 59.3 → 62.1 and deaths per day 33.7 → 38.0.

### 1.3 Delay correction, so that delay is not read as underreporting

CFR deconvolution as in `cfr::cfr_static` / `cfr::estimate_ascertainment` (Epiverse-TRACE), using
the correction of **Nishiura, Klinkenberg, Roberts & Heesterbeek, PLoS ONE 2009;4(8):e6852**:

`u_T = Σ_i c_i F(T−i) / Σ_i c_i`,  `CFR_adj = D_T / (C_T · u_T)`

`u_T < 1` removes from the denominator the deaths among recently reported cases that have not yet
occurred or not yet been reported. Because the DRC series is dated by confirmation/report rather
than symptom onset, the relevant delay is confirmation→death, shorter than onset→death. In-repo
anchor: WHO reports a median 8 days onset→death with almost half of deaths in the first week of
illness (`data/context-summaries/context_summary.json`); the WHO Member State deck of 11 December
independently puts onset→notification at about 4 days. 5 d central, 3 d and 10 d becoming the 90%
bounds, so the delay assumption is **propagated**:

| mean delay (d) | u_T | CFR_adj (series basis) |
|---|---|---|
| 3 | 0.9849 | 0.5124 |
| 4 | 0.9806 | 0.5147 |
| **5** | **0.9762** | **0.5170** |
| 6 | 0.9718 | 0.5193 |
| 8 | 0.9629 | 0.5241 |
| 10 | 0.9540 | 0.5290 |

Delay inflates the apparent CFR by 0.5170/0.50468 = **+2.4%**. `CFR_adj` on the series basis rises
0.5137 → **0.5170**, a *level* move (the window's incident CFR was 0.6115) and not a delay
artefact: the epidemic is large and roughly flat, so recent cases are a small share of the
cumulative and `u_T` barely moves.

---

## 2. Method (unchanged in structure)

Per metric, ONE distribution for the **reporting rate**, with the other two quantities as monotone
transforms of it (medians map to medians; both transforms are decreasing, so the bounds swap). The
CSV rounds `reporting_rate` first and derives the transforms from the **rounded** values, so the
three rows are exactly the same distribution.

**(a) Death channel — mechanistic decomposition**

```
rho_D = [ (1 − f)·rho_etc + f·rho_out ] · resid · pre_D
```

**(b) Case channel — coherence identity** (the textbook CFR inversion assumes deaths are perfectly
ascertained; this generalises it)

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

**(d)** Every judgment call is a named parameter elicited as (median, 5th, 95th) and sampled as a
two-piece ("split") normal on the logit scale (bounded) or the log scale (positive), so the median
**and both stated bounds** are reproduced exactly even when asymmetric. Six medians are *derived*
rather than typed: `f` = g + offset; `pre_D` / `pre_C` from the carried-forward absolute
pre-declaration blocks over the current cumulative; `rho_out` from a damped four-family
calibration; `resid` from a damped weighted three-leg calibration; and the external case median
from an explicit live/stale blend in which the live Imperial anchor is itself the geometric mean of
the deck's two national fits.

**(e)** 300,000 joint Monte-Carlo draws (seed 20261229). Two external statements enter as tempered
**importance weights on the joint draw** — never on one metric alone, which would break the
coherence identity. Effective sample size **273,703 of 300,000**. `scipy` is not assumed: the
regularised incomplete gamma function is implemented in plain `math`.

---

## 3. Evidence read

**In-repo (the only source of current-outbreak figures)**

- `data/processed/DRC_numerical_data_daily.csv` — the reference series (and `…_metadata.json`,
  whose `github_parser_conflicts` block independently records INSP's own stated *new* counts for
  22–25 December, including the 43 new deaths of 24 December that sits 4 below the increment;
  `outdated_INSP_reports.csv`).
- `data/spread-summaries/spread_summary.json` — INSP SitReps N°219–N°227 (national record row 0;
  Ituri row 1): daily new confirmed cases by province, the daily split of confirmed deaths into
  *community deaths confirmed by post-mortem swab* and *deaths of confirmed cases in treatment
  centres*, and the Ituri provincial trajectory.
- `data/npi-summaries/npi_summary.json` — daily safe-and-dignified-burial alerts, burials carried
  out, bodies swabbed and alerts postponed by province (Ituri idx 4; North Kivu idx 70; Haut-Uélé
  idx 119; Tshopo idx 112; Bas-Uélé idx 182), plus the carried-forward WHO weekly burial-completion
  series.
- `data/context-summaries/context_summary.json` — contact follow-up (idx 18), laboratory throughput
  and backlog (idx 29), the alert cascade with the validated/investigated/transferred triple
  (idx 215, which this round also carries INSP's **expected-alert completeness** statement), and
  positivity including the post-mortem/living contrast (idx 265).
- `data/pharma-summaries/pharma_summary.json` — reviewed; vaccination and trial activity bear on
  transmission, not on ascertainment completeness, so nothing from it enters the estimate.
- `data/web_research/{other_findings,effectiveness,acceptance,flexible}_summary.json` — refreshed
  this round (newest source date 2026-12-28).
- `data/processed/README_bdbv2026_mobility_data.md` and `data/raw/bdbv2026_mobility_data/` —
  reviewed again; the mirror is the same static snapshot (manifest `checked_at`
  2026-07-27T00:18:32Z, OSRM matrices dated 2026-03, IDP data to 2025-12) and bears on spread, not
  on ascertainment completeness, so it enters nothing here.
- Prior rounds: `forecasts/underreporting/2026-12-22_full.csv`,
  `reasoning/2026-12-22_underreporting-full.md`,
  `reasoning/code/2026-12-22_underreporting-full_diagnostics.json` (used as a prior, not copied;
  **every chained constant is read from that diagnostics JSON, not retyped**; `prior_forecasts/` is
  **not mounted** in this run — §7 compares against the in-repo files).

**Web (forecast context only; every figure cited with URL and date, all published ≤ cutoff)**

- **epiforecasts BVDOutbreakSize — REFRESHED.** Development build
  <https://epiforecasts.io/BVDOutbreakSize/dev/estimates/summary> (fetched at this cutoff),
  **data as of 18 December 2026, page last updated 22 December**. Cumulative infections
  **25,469–30,280 (30% CrI), 23,193–33,454 (60%), 19,996–39,907 (90%)**, "roughly 1.5–2.9 times"
  the **13,566** laboratory-confirmed cases in the same data (which matches the repo series for
  2026-12-18 exactly, asserted in code). CFR 0.49–0.54 (30%), 0.46–0.57 (60%), 0.40–0.62 (90%).
  Convergence **mixed rather than better**: the joint fit passes with warnings at worst R-hat 1.03,
  lowest bulk ESS **66** (was 99) and **2** divergences (was 0); across all twelve fits the worst
  R-hat is 1.18 (onsets DRC), the lowest bulk ESS 10, the lowest tail ESS 13, and the onsets fit
  carries **227** divergences.
- **WHO Member State briefing deck series — re-checked, NO new Ebola deck.**
  <https://apps.who.int/gb/MSPI/> (fetched at this cutoff) lists for December 2026 only
  *Item1_07-12* and *Item2_07-12* (7 Dec, sexual-misconduct and TB items), *Item1_11-12.pdf*
  (11 Dec, the Ebola Bundibugyo briefing), *Item1_15-12.pdf* (15 Dec, EB160/PBAC45 governance) and
  *Item1_21-12.pdf* (21 Dec, pandemic-risk monitoring). The **11 December deck** therefore remains
  the live official ascertainment estimate:
  <https://apps.who.int/gb/MSPI/pdf_files/2026/12/Item1_11-12.pdf>, modelling attributed to the
  **WHO Collaborating Centre at Imperial College London; INRB; WHO**, **estimates as of 2 December**
  — national **34% of infections detected (33–36%)** on the patch fit, **40% (39–41%)** on the
  single fit; by province Ituri 48%, Nord-Kivu 25%, Haut-Uélé 62%, Tshopo 43%, Bas-Uélé 26%;
  community deaths ~70% of all deaths; >95% of deaths with a safe and dignified burial;
  onset→notification ~4 days. It is now **23 days** behind the anchor.
- **WHO AFRO DRC publications index**,
  <https://www.afro.who.int/countries/democratic-republic-of-congo/publications> (fetched at this
  cutoff): the newest *Ebola Bundibugyo Virus Disease DRC | Uganda Weekly External Situation Report*
  is **still report 27, data as of 15 November 2026**. There is therefore **no week 47–51 national
  safe-burial completion figure**, six rounds running — family B is a hold by default, not by
  choice.
- **Re-checked at this cutoff and still absent**: a serosurvey, a capture–recapture study, a
  community mortality survey, a refreshed health-worker case-fatality count, or any newer modelled
  ascertainment estimate for this outbreak (two targeted searches; the only quantified multipliers
  located remain the May/June Imperial and ECDC-reviewed figures and the current deck/epiforecasts
  pair).
- **The rebel-held parallel tally — the first capture–recapture-shaped datum of this outbreak.**
  Reuters (Dakar dateline, Clément Bonnerot and the Congo newsroom), **24 December 2026**, carried
  by KELO and recorded at `other_findings_summary.json` idx 147: health authorities in rebel-held
  eastern DRC recorded about **four times** as many Ebola cases as the national government has
  published for those areas — **44 cases and 24 deaths locally against 11 and 7 nationally**. Most
  were documented in late November, the higher figures were presented to aid agencies in early
  December and also appear in a 13 December rebel-run situation report, two WHO staff validated
  them, and they were still absent from national statistics about three weeks later; WHO says it is
  working with the government to reconcile. No health zones are named and the documents are not
  public.
- **Kisanga island: a month-long undetected cluster.** Actualité.cd and ACP, **26 December 2026**;
  Radio Okapi, 25 December (`effectiveness_summary.json` idx 195; `acceptance_summary.json`
  idx 260, 262). Tshopo's provincial health minister confirmed Ebola on the island **after more
  than 30 community deaths since late November**, with the governor reporting four to five
  community deaths a day in the preceding week and response teams meeting "fierce opposition" when
  they tried to enter; "Ebola is a business" and witchcraft rumours are reported as blocking
  post-mortem sampling and alerts. The death figures are officials' statements with no case
  definition, and it is not stated how many were laboratory-confirmed.
- **Community-death share, settled near six-in-ten, with a second zone-level reading.**
  `other_findings_summary.json` idx 106: WHO's six-in-ten repeated nationally on 20–21 December
  (Actualité.cd 21 Dec; Africanews with AP/AFP,
  <https://www.africanews.com/2026/12/21/who-chief-warns-dr-congo-armed-violence-makes-ebola-fight-nearly-impossible/>),
  bracketed by Mandima's cumulative >300/511 = 59% (Actualité.cd, 15 Dec). New this round: **MSF
  says nearly two-thirds of Ebola deaths in the Butembo zone occur in communities** (statement of
  22 December, reported by Actualité.cd on 28 December, `effectiveness_summary.json` idx 192), with
  unpaid community relays named as the weak link. No publisher states a denominator or a period.
- **The responder-pay dispute, after the strike.** The 21 December national commitment on biometric
  registration and regular pay (`effectiveness_summary.json` idx 181) has not held everywhere:
  Radio Okapi, 28 December, reports **entry and exit screening posts around Beni and Oicha
  abandoned from about 25 December** over unpaid bonuses (idx 188); ACP, 26 December, reports the
  **Oicha epidemiological-surveillance pillar giving a 72-hour ultimatum** over six months of
  arrears (idx 189); and a rights network reports a strike decision at Biena, Lubero, on
  27 December (idx 190). All three are at or after the anchor.
- **Attacks on the burial pillar inside the window.** Actualité.cd, 27 December, relaying UN senior
  Ebola coordinator Julien Harneis in Bunia on 22 December: on **18 December at Teturi (Mambasa,
  Ituri)** young men attacked a burial, wounding six health workers, after which a nearby health
  centre stopped its Ebola work; Radio Moto Butembo-Beni, 26 December: on **25 December at Lwemba**
  two safe-and-dignified-burial agents were seriously injured (`effectiveness_summary.json` idx 191;
  `acceptance_summary.json` idx 255). Also an arson attempt at the Sainte Josephine Batika medical
  centre, Butsili (Beni), on 26 December, with seven arrests (idx 254; `other_findings` idx 152).
- **Care-seeking.** ACP, 27 December: 30 Beni community leaders given guided "demystification" tours
  of treatment centres, with the case-management pillar lead stating that **hospital attendance has
  dropped noticeably** (`acceptance_summary.json` idx 259) — an official's qualitative statement
  with no figure. INSP's own channel, 19 December, states that rumours are delaying recourse to care
  (idx 265). Radio Okapi, 27 December: barrier measures observably relaxed in Bunia over the
  festivities (idx 256). A counter-signal: the Butembo zone reports alerts falling and community
  resistance easing (Radio Moto, 24 December, idx 258) — a single official's self-report.
- **Carried forward, unchanged**: the IRC Beni household survey (334 households, fieldwork
  18–26 November; 44.7% had delayed or avoided care out of fear of Ebola, only 14.4% would call the
  official alert number, 51.5% would self-present),
  <https://www.rescue.org/press-release/drc-fastest-growing-ebola-outbreak-record-spreads-nearly-45-irc-surveyed-households>;
  ECDC's 17 December update (data to 15 December: 13,392 / 6,710, reproducing the series),
  <https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-12-17>; the Beni morgue at
  98 bodies against 26 places (18 Dec); the Reuters Bunia/Mongbwalu excess-burial reading; and the
  stale official multipliers — WHO Secretariat, second IHR Emergency Committee report, 28 Aug 2026
  (*"3 to 4 times larger"*, 119 days stale), Africa CDC via AP/ABC News, 2 Sep 2026 ("three times",
  114 days), Yap Boum (Africa CDC) via AP, 21 Aug 2026 ("30–40% of cases detected", 126 days).
- CFR benchmarks (unchanged, all external): de Padua & Akhmetzhanov, *Emerg Infect Dis*
  2026;32(10), doi 10.3201/eid3210.261175 (under-ascertainment-**adjusted** BDBV CFR 31.4%,
  95% CrI 21.8–42.8 pre-intervention; 25.1%, 16.3–34.6 post); Izudi & Bajunirwe, *J Infect Public
  Health* 2024;17(1):25–34 (pooled BDBV 32.8%, 95% CI 25.8–40.2); Boatemaa et al., *BMC Infect Dis*,
  9 Jul 2026 (25–51%); US CDC MMWR 11 Jun 2026 (25–50%) and 10 Sep 2026 (32–55%); Dalziel et al.
  2018 burial-swab records (0.27–0.68 early, ≥0.83 by ~6 months).

**Safety boundary.** Everything used is population-level surveillance and epidemiology. Sample
counts, test positivity and swab-per-alert ratios are used **only** as aggregate
surveillance-coverage indicators. No laboratory, diagnostic, clinical-management or other
protocol-like operational detail was searched for, opened, summarised, stored or used. Items in
the refreshed web-research files that are operational biological or clinical methodology (the
NIAID bispecific-antibody Phase 1 registration at `flexible_summary.json` idx 423, the ferret
challenge study at idx 387, the TEMBO/BRAVO cohort registrations at idx 229/222, the paediatric
case-management record at `effectiveness_summary.json` idx 197 and the Tumaini trial-site records
at idx 180, 186) were deliberately **not** opened, summarised or used, and nothing of that kind
appears in the code. Every web fetch made this round carried an explicit instruction to return
only high-level epidemiological figures and to exclude laboratory, diagnostic, clinical or
protocol detail.

---

## 4. The anchor window, signal by signal (19–25 Dec 2026)

All arithmetic below is executed in the model script and printed when it runs.

### 4.1 Death-location split

See the table in §1.2.

- **Incident community share** = 169/262 = **0.6450**, against 0.6468 for 13–18 Dec and a mean of
  0.650 over the sixteen earlier windows. Flat, and on the long-run mean for the second window
  running.
- **Cumulative community-equivalent share** `g` = (0.617722 × 6,800 + 171.58) / 7,066 =
  **0.618750**, carried forward from last round's g = 0.617722 at 6,800 deaths. The narrated split
  covers 262 of the series' 266 deaths, so the increment is scaled: 169 × 266/262 = 171.58.
- **A within-window shift toward the centres at the end.** 25 December's split is 25 community / 20
  centre (44% in centres) and 26 December's (post-anchor) is 14/20 (59% in centres) — the two most
  centre-weighted days of the series. One or two days is not a trend, and it is not priced; it is
  flagged as the thing to watch next round because it would, if sustained, push `g` down.
- **External cross-checks, all about deaths and so comparable with `g`**: WHO's **six in ten**,
  repeated nationally on 20–21 December, lands *on* `g`; MSF's "nearly two-thirds" for the Butembo
  zone (22 Dec) sits just above it; North Kivu's own 453/725 = 62.5% (25 Nov); Mandima's
  >300/511 = 58.7% (15 Dec). The WHO deck's **~70% (11 Dec)** still sits clearly above `g` — which
  is the sign of the `f` offset, and is why the f prior's upper bound of 0.750 is retained.
- **What caps the offset.** A death of a known patient in a **non-compliant health-care
  establishment** is labelled a community death but is **counted**. North Kivu's death-alert origin
  breakdown put health-care establishments at **54.5%** of new death alerts across three days of the
  previous window; this window it publishes the split once, on **21 December, where community deaths
  are only 44 of 109 alerts (40.4%)**. Both readings cap how far the true outside-the-network share
  can sit above the observed one.

### 4.2 The 29 October Ituri harmonisation — effectively closed

- SitRep N°169 (30 Oct) raised Ituri's cumulative deaths 3,436 → 3,750 (highlights) after a
  harmonisation covering 97% of the province's health zones; N°170 (31 Oct) reverted. The block has
  now been out of the count for **56** reporting days.
- **Ituri's organic trajectory has run past the harmonised figure by +485 with no step change** —
  4,170 (19 Dec), 4,182, 4,193, 4,203, 4,206, 4,224, **4,235 (25 Dec)** against the 3,750 highlighted
  on 30 Oct. Monotonicity is asserted day by day.
- If the block were real, ever-reported deaths at the anchor would be 7,066 + 314 = **7,380** and
  the series would carry 7,066/7,380 = **0.9575** of them. That is the floor of `harm_D`, and the
  prior's lower bound of 0.975 stays well clear of it.
- The series keeps being reproduced externally: epiforecasts' own confirmed-case count at its
  18 December cut-off is **13,566**, the series row exactly (asserted in code), and ECDC's
  17 December update reproduced 13,392 / 6,710 at 15 December (also asserted).

### 4.3 Post-mortem swabbing of death alerts — Ituri gave most of last round's gain back

**The falsifiable test.** A community death enters the series only as a death confirmed by
post-mortem swab, so on any reporting day the national narrated swab total must be at least the
day's confirmed community deaths:

| day | national narrated swabs | confirmed community deaths | verdict |
|---|---|---|---|
| 19 Dec | 130 | 28 | ok |
| 20 Dec | 126 | 26 | ok |
| 21 Dec | 134 | 24 | ok |
| 22 Dec | 161 | 26 | ok |
| 23 Dec | 135 | 12 | ok |
| 24 Dec | 55 | 28 | ok |
| 25 Dec | 119 | 25 | ok |

**ZERO failing days of seven**, a third consecutive clean window. The **province screen** — a
province-day whose narrated swabs fall below a quarter of its own burials that day — flags
**nobody**. Both are asserted in code.

| measure | 19–25 Dec | 13–18 Dec |
|---|---|---|
| Ituri swabs / handled alert | 357/462 = **0.7727** | 0.8421 (**−8.2%**) |
| Ituri swabs / NEW alert | 357/392 = **0.9107** | 0.9509 |
| Ituri safe burials / handled alert | 337/462 = **0.7294** | 0.8078 (**−9.7%**) |
| North Kivu swabs / NEW alert | 472/533 = **0.8856** | 0.8980 narrated-only (0.8076 imputed) |
| North Kivu safe burials / NEW alert | 538/533 = **1.0094** | 0.8358 |
| North Kivu safe burials / WORKED alert | 538/564 = **0.9539** | — |
| Tshopo swabs / alert | 6/106 = **0.0566** | 0.0811 |
| Haut-Uélé swabs / alert | 19/26 (kept out of the pool) | 24/21 (kept out) |
| Bas-Uélé swabs / alert | 6/17 (kept out) | 0.261 (kept out) |
| **Pooled (Ituri+NK+Tshopo), SCREEN, new-alerts-only** | **835/1,031 = 0.80989** | 0.82305 narrated-only (**−1.6%**) |
| Pooled, Tshopo's 22 Dec read at its low end | 0.82104 | — |
| Pooled, including Haut-Uélé | 0.80795 | — |
| WHO national burial **completion per request** (weekly) | **no update, sixth round running** | 0.904 (wk 46) |

Reading:

- **Ituri gave back most of last round's gain.** Its own stated completion rates (78%, 74%, 64%,
  73%, 79.0%, 70%, 71%) reproduce burials/handled alerts to within 2 points on every day (asserted),
  so the fall is in INSP's own numbers and not an extraction artefact. Swab failures rose to 15 on
  22 December (19% of bodies presented). This directly answers last round's "first thing to re-test".
- **North Kivu is the one clear improvement, and it is in the backlog.** The province opened the
  window carrying **108** alerts into 19 December and closed it with **77** postponed, having
  carried out 140 burials on 23 December while the IPC pillar supported decongesting the Beni
  general referral hospital morgue (36 bodies carried over). Last round the backlog was *growing*
  (78 → 110). Burials per **new** alert of 1.0094 is a backlog drawdown rather than capture, which
  is exactly why family D is computed on **worked** alerts (new + opening backlog − closing
  backlog = 533 + 108 − 77 = 564) rather than on new alerts; the raw and capped alternatives are in
  the sensitivity table and are worth ≤ ×0.01.
- **No imputation was needed this round.** North Kivu narrated a swab count on **every** one of the
  six days it narrated alerts; 24 December narrates nothing for the province and is excluded from
  both sides, exactly as 14 December was last round. Last round's `NK_IMPUTE_FRAC` machinery is
  therefore retired, and family A is chained on the basis that is clean in **both** rounds — the
  narrated-days-only pool (0.82305 → 0.80989). Chaining instead on last round's *imputed* headline
  (0.79422) would read the retirement of an imputation as a +2.0% improvement; that variant is in
  the sensitivity table and moves `rho_out` 0.629 → 0.631 and nothing else.
- **Tshopo is still the worst province and still getting worse**: 54 alerts on 19 December with
  **no swab at all** because bodies were inaccessible and families refused; 69 alerts postponed on
  24 December; 6 swabs on 106 alerts across the window. Just after the anchor (27 Dec) INSP gives
  the province its first denominator — **46 of 64 community deaths managed with a safe and dignified
  burial (71.9%)** — and documents a forced burial without one at Kabondo.

### 4.4 The zones with no service at all — measured for the first time

Every ratio in §4.3 conditions on an alert having been raised **and narrated by a province that was
reporting**. A health area with no burial team, no testing and no narration contributes *nothing*
to either side. Until this round the size of that gap was a pure judgment. Three quantified
instances landed:

1. **Kisanga island (Makiso-Kisangani, Tshopo)**: **more than 30 community deaths from late
   November**, Ebola confirmed only on **26 December** — a month-long cluster that generated no
   confirmed case or death at all while it ran, in a province whose swab ratio is 0.057, with
   response teams reported as not previously accepted.
2. **The rebel-held parallel tally**: 44 cases / 24 deaths locally against 11 / 7 nationally — a
   local case ratio of **4.00** and death ratio of **3.43**, unreconciled for about three weeks.
3. **INSP's own expected-alert completeness**, 21 December: no health zone of Bas-Uélé reaching
   **50%** of the alerts expected of it and **Ituri reaching 42%**; Tshopo at 69% reporting
   completeness on 23 December.

Plus, unquantified: two attacks that physically stopped the burial pillar in Mambasa (18 and
25 December); the Beni and Oicha screening posts abandoned from about 25 December; Haut-Uélé
reporting from 3 of its 13 laboratories on every single day and recording repeated family refusals
at Watsa, Durba and Wamba; Nord-Ubangi, Sud-Ubangi and Bas-Uélé carrying no contact under follow-up
at all.

`ZONE_GAP_NOW` is therefore **raised 0.10 → 0.12** — a named, modest step. It is deliberately *not*
calibrated to the three numbers: Kisanga's >30 deaths is 0.42% of the anchor and the rebel-area
excess 17 deaths is 0.24%, so taken literally they are small; and "alerts expected of it" is a
programmatic surveillance target, not an estimate of true deaths, so Ituri's 42% cannot be read as
a 42% ascertainment rate. What the three do establish is that the mechanism is real, operating now,
and larger than nothing — which is why the parameter moves at all. At the held 0.10 the death
factor is unchanged at ×1.57 (sensitivity table), so the step is directional rather than
load-bearing.

### 4.5 Suspects never tested — the clearest deterioration of the window

| day | validated | investigated | share | transferred | of investigated |
|---|---|---|---|---|---|
| 19 Dec | 447 | 356 | 79.6% | 252 | 70.8% |
| 20 Dec | 291 | 249 | 85.6% | 135 | 54.2% |
| 21 Dec | 493 | 358 | 72.6% | 221 | 61.7% |
| 22 Dec | 462 | 393 | 85.1% | 259 | 65.9% |
| 23 Dec | 517 | 394 | 76.2% | 232 | 58.9% |
| 24 Dec | 585 | 403 | 68.9% | 238 | 59.1% |
| 25 Dec | 291 | 231 | 79.4% | 124 | 53.7% |
| **pooled** | **3,086** | **2,384** | **77.25%** | **1,461** | **61.28%** |

- **Investigation of validated alerts: 82.99% → 77.25%, a 5.7-point fall.** Ten days at ~83% had
  settled last round's question of whether the level was a narration convention; seven days at
  77.3% say the level itself has dropped.
- **Referral fell too**: 63.8% → **61.3%** of investigated suspects transferred, and end-to-end
  validated → isolated 52.9% → **47.3%**. INSP names the weakness of transfer and isolation as the
  main blockage on 21 December, with **87% of non-transfers in Tshopo**, refusals of transfer in
  Haut-Uélé, suspects who are not isolated or who have escaped (22 Dec), and the lack of means of
  transport limiting active-search rounds (27 Dec).
- **The counterweight is unchanged and still strong**: the WHO deck's 98.9% of alerts investigated
  in the 21 days to ~2 December, on a denominator about eight times wider. INSP's own funnel shows
  the scale difference — e.g. 5,172 alerts notified on 19 December, all verified, 447 (8.6%)
  validated. Both can be true. Note the **validation rate itself fell** from 10.1% (18 Dec) to
  6.4–8.7% across this window, which is ambiguous: a tighter filter, or a thinner alert stream.

### 4.6 National surveillance throughput

Days on which **both** Ituri and North Kivu publish an *analysed* count are 19, 22, 23, 24 and
25 December (20–21 December publish only positivity breakdowns).

| indicator | 19–25 Dec | 13–18 Dec |
|---|---|---|
| Ituri+NK samples analysed per confirmed case | **8.089** | 9.657 (**−16.2%**) |
| implied pooled positivity (cases ÷ samples) | **12.36%** | 10.35% |
| INSP contact follow-up (6-day constant perimeter, mean) | **79.15%** | 75.58% (**+3.6 pts**) |
| INSP contact follow-up (7-day mean, 25 Dec excludes North Kivu) | 79.91% | — |
| INSP contact follow-up (pooled, 6 days) | 79.11% | 75.62% |
| investigation of validated alerts | **77.25%** | 82.99% |
| referral of *investigated* suspects | **61.28%** | 63.77% |
| end-to-end validated → isolated | **47.34%** | 52.93% |
| suspects in isolation/day (series column) | 900 | 1,109 |

Reading:

- **Test coverage fell 16.2%** — Ituri's daily analysed volume went 266 (18 Dec) → 231, 183, 216,
  192, 186, and North Kivu's 435 → 292, 321, 309, 315, 287 — while cases per day *rose* 4.7%, so the
  fall is not a denominator artefact. Part of it is plausibly a **holiday-week throughput effect**,
  i.e. delay rather than permanent loss, which is one reason the leg's exponent stays at α = 0.30
  and the whole calibration is damped by 0.50. Backlogs reappeared in North Kivu on 23–24 December
  (26 and 38 samples pending), and the laboratory pillar names input, equipment and cold-chain
  ruptures and uneven analytical coverage as its principal challenge on 25 December.
- **Contact follow-up recovered 3.6 points** after the 17 December lifting of the pay strike, but
  **it is the weakest recovery available**: Beni only reached 55–63%, carrying 1,341–2,433 contacts
  lost for more than 72 hours or never seen; Mutwanga ran at 47–67% and Vuhovi at 9–15%; the
  perimeter moved day to day (Bunia absent on 21–22 December, six Ituri zones absent on 22 December,
  North Kivu absent on 25 December), which is why the headline uses the six-day constant-perimeter
  mean. **Post-anchor the recovery reversed**: 80.0% on 26 December and **71.2% on 27 December**
  with North Kivu at 65.4% and Mutwanga at 30.4%. That is recorded as a warning and is *not* in the
  window arithmetic.
- **Post-mortem samples still test positive far more often than samples from the living in North
  Kivu** — 34% on follow-up samples against 14% on new (19 Dec), 32% against 28% (20 Dec), 31%
  against 18% (21 Dec), 32% against 19.2% (24 Dec) — INSP's own evidence that a large share of
  infections is ascertained only at or after death. In **Ituri** the two are at parity (16.8% vs
  14.8%; 16.5% vs 9.6%; 8.6% vs 8.7%), which is what a province that still swabs 0.91 bodies per new
  alert should look like.

### 4.7 Signals the permitted evidence does not let me assess

- **The never-alerted stage is now illustrated but still not measured with a denominator.** Kisanga
  and the rebel-area tally are instances, not rates; `ZONE_GAP_NOW` = 0.12 remains a judgment.
- **Whether the North Kivu backlog drawdown is capture or merely late capture** cannot be settled —
  a burial clears the body, but only a swab confirms the death, and the two are not reported
  case-linked. Only the permanent part belongs in this task.
- **How much of the test-throughput fall is the holidays** cannot be separated from a real
  narrowing of the net; the α = 0.30 exponent and the 0.50 damping encode that.
- **No serosurvey, capture–recapture study or community mortality survey** exists for this outbreak
  (re-checked on the web at this cutoff). The Reuters parallel tally is the closest thing yet, but
  it is 44 cases in unnamed areas from non-public documents.
- **No refreshed health-worker case-fatality count** has been published since Africa CDC's
  end-October figures, so `c_true`'s internal lower anchor is now nine weeks stale.
- **Asymptomatic / paucisymptomatic infection** is not measurable here; it is why both live external
  anchors — stated on *infections* — are treated as **upper** bounds on the symptomatic-case
  multiplier.
- **Whether the Imperial 46% → 34% move of two rounds ago was real or presentational** is still
  open; no new deck exists, so it simply ages.

---

## 5. Parameters — every judgment call, its value and what it rests on

Each is (median, 5th, 95th). Changes against 2026-12-22 are stated explicitly.

| parameter | 2026-12-22 | **2026-12-29** | why |
|---|---|---|---|
| `f` true share of deaths outside the ETC/transit network | 0.666 [0.577, 0.750] | **0.667 [0.577, 0.750]** | derived as g + 0.048; g 0.6177 → 0.6188; offset held a sixth round |
| `rho_etc` capture of in-network deaths | 0.950 [0.888, 0.988] | **0.950 [0.888, 0.988]** | narration closes exactly on six of seven days; the one gap is traced to Ituri; held |
| `rho_out` capture of out-of-network deaths | 0.629 [0.432, 0.800] | **0.629 [0.432, 0.800]** | A −1.6%, D +3.8%, E −2.2%, B hold; **damped** (§5.2) |
| `resid` residual national reporting loss | 0.891 [0.795, 0.970] | **0.889 [0.795, 0.970]** | test coverage −16.2% and investigation −5.7 pts against a +3.6-pt follow-up recovery (§5.3) |
| `harm_D` count harmonisation | 0.998 [0.975, 0.9998] | **0.997 [0.975, 0.9998]** | the rebel-area parallel tally is unconsolidated confirmed deaths (§5.4) |
| `pre_D` pre-declaration block, deaths | 0.987 [0.968, 0.996] | **0.987 [0.969, 0.997]** | same absolute block (91.1 deaths; 24.2–222.7) over a larger cumulative |
| `pre_C` pre-declaration block, cases | 0.990 [0.974, 0.997] | **0.990 [0.974, 0.997]** | same absolute block (143.6 cases; 39.9–368.7) |
| `c_true` true CFR among all symptomatic cases | 0.365 [0.265, 0.500] | **0.365 [0.265, 0.500]** | held for a twelfth round |
| `CFR_adj` (series basis) | 0.5137 [0.5091, 0.5263] | **0.5170 [0.5124, 0.5290]** | recomputed from the series at this anchor |
| external **case** factor 1/rho_C | 2.63 [1.60, 4.20] | **2.61 [1.60, 4.20]** | Imperial unchanged (no new deck); epiforecasts 2.121 → 2.053 |
| external **death** factor 1/rho_D(series) | 2.15 [1.19, 3.90] | **2.10 [1.18, 3.64]** | recomputed on the refreshed epiforecasts build |
| external death temper | 0.32 | **0.30** | the build refreshed but its diagnostics are mixed, and its cut-off is 7 days behind |
| external case temper | 1.0 | **1.0** | unchanged |

### 5.1 `f` = 0.667 [0.577, 0.750] — **derived**, not typed

`F_MED = round(g + F_OFFSET, 3)` with `F_OFFSET = 0.048` held, so f = 0.618750 + 0.048 = 0.667.
Because `rho_out < rho_etc`, the **observed** community share is a *lower* bound on the true share —
the missed deaths are disproportionately the outside ones — so the median sits above `g`.

The offset is held for a sixth round because the counterweight is **sized directly**: North Kivu's
21 December alert-origin split puts community deaths at only **40.4%** of its death alerts, and its
three-day pooled split last window put health-care establishments at **54.5%** of them. A death of
a known patient in a non-compliant facility is labelled a community death but is **counted**, so
the true outside-the-network share cannot sit far above the observed one. Pushing f up: the WHO
deck's ~70%; MSF's "nearly two-thirds" for Butembo; the Beni morgue's 98 bodies against 26 places;
Beni's officially acknowledged fall in hospital attendance; the IRC survey's 44.7% who delayed or
avoided care. Pushing f down: WHO's six-in-ten, repeated nationally; the centre-weighted split of
25–26 December. These are judged to offset, and the deck's 70% is carried by the **upper bound
(0.750)**. At f = 0.700 the death factor moves ×1.57 → ×1.58 and the case factor ×2.29 → ×2.30 (§6).

**The pro-cyclicality caveat recorded in earlier rounds still applies**: deriving f from g is mildly
pro-cyclical because g falls when `rho_out` falls. This round g rose by 0.001 while `rho_out` held,
so the drift is worth less than ×0.01 on either factor.

### 5.2 `rho_out` = 0.629 [0.432, 0.800] — four families, explicit weights, same damping

```
A  swab per NEW alert, screen-consistent pool (Ituri+NK+Tshopo), chained on the basis that is
   CLEAN IN BOTH ROUNDS (narrated days only, no imputation either side):
      target = O_PREV x (POOL_NOW / POOL_PREV_NARRATED)
             = 0.629 x (0.80989 / 0.82305) = 0.629 x 0.98402 = 0.61895        w = 0.40
D  burials per alert, Ituri (handled) + North Kivu (WORKED = new + opening backlog
   - closing backlog), so a backlog drawdown is not read as capture:
      target = 0.629 x (0.85283 / 0.82130)                      = 0.65314     w = 0.25
E  zones with NO burial / testing service at all, gap RAISED 0.10 -> 0.12:
      target = 0.629 x (1 - 0.12) / (1 - 0.10)                  = 0.61502     w = 0.25
B  WHO completion per REQUEST: no update for a SIXTH round -> HOLD = 0.629     w = 0.10
C  Reuters / Bunia: 707/1,077 = 0.6565 local, x (0.34/0.46) = 0.4853 national-equivalent,
                    on a measure that is itself an UPPER bound -> low tail stays open

weighted target = 0.40x0.61895 + 0.25x0.65314 + 0.25x0.61502 + 0.10x0.62900 = 0.62752
adopted = O_PREV x (target / O_PREV) ** RHO_OUT_DAMP
        = 0.629 x (0.62752 / 0.629) ** 0.30 = 0.629 x 0.99929 = 0.62855 -> 0.629
```

**`RHO_OUT_DAMP = 0.30` is held for a fourth round**, for the same two checkable reasons: the
estimand is cumulative and this window's 266 deaths are 3.8% of the 7,066 the reporting rate is
about; and one window is not a trend. Holding it means the damping is not a free knob tuned to this
round's direction — it damped a rise two rounds ago, a fall before that, and a near-cancellation
now. The undamped target of 0.628 gives the same published factors (sensitivity table).

**The two method choices that matter, both stated rather than buried:**

1. **Family A's chaining basis.** Last round North Kivu stopped narrating swabs on its two worst
   days and the model reconstructed them with two named imputations (`NK_IMPUTE_FRAC`), publishing a
   pooled 0.79422 against a narrated-days-only 0.82305. This round the province narrates swabs on
   every day it narrates alerts, so there is nothing to impute. Comparing a clean pool with an
   imputed one would read the *retirement of the imputation* as an improvement, so the chain uses
   the narrated-only basis on both sides. On the imputed basis the ratio would be +2.0% instead of
   −1.6% and `rho_out` 0.631 instead of 0.629 — worth nothing at the published precision, but the
   choice is named because the direction of the family-A signal flips with it.
2. **Family D's denominator.** North Kivu buried 538 bodies against 533 new alerts, a ratio above 1
   that is pure backlog drawdown. Using **worked** alerts (564) gives 0.85283 and a +3.8% family-D
   signal; the raw new-alert reading gives 0.87940 (+7.1%) and capping North Kivu at one burial per
   alert gives 0.87437. All three give `rho_out` 0.629–0.630 and the same published factors.

Bounds: **held at [0.432, 0.800]** for cross-round comparability. The lower bound is not raised
because the Reuters national-equivalent bound is unchanged at 0.485, Tshopo took 6 swabs on 106
alerts, and the zone-service gap is still unquantified; the upper bound is not raised because the
pooled national reading is 0.810 and the two best provinces are two of eight.

Cross-checks printed by the model:

- **Internal-consistency inversion** (cumulative): `rho_out = [g/(1−g)]·[(1−f)/f]·rho_etc`
  = (0.61875/0.38125)·(0.333/0.667)·0.950 = **0.770**. Essentially unchanged for a ninth round and
  still a **standing tension** ~0.14 above the prior median: the inversion assumes the two channels
  differ only in capture, whereas the out-of-network pool also contains deaths of already-known
  confirmed patients (counted without a post-mortem swab), which biases it upward — and North Kivu's
  alert-origin data put that contamination at 54.5% of new alerts. Reported, not adopted. The
  incident-window version gives 0.862.
- **Posterior closure**: the posterior `rho_D` implies `(1−f)rho_etc + f·rho_out = 0.7259`, i.e.
  `rho_out = 0.614` at the prior `f` and `rho_etc` — close to the 0.629 prior median, so the
  likelihoods are not fighting the mechanism.
- **Floor**: Mongbwalu retrospective record review, 57/102 = 0.559.
- **External benchmark**: Dalziel et al. 2018, 0.27–0.68 early, ≥0.83 by ~6 months.

### 5.3 `resid` = 0.889 [0.795, 0.970] — a damped, weighted three-leg cut

`resid` covers provinces or pillars not transmitting, **suspects never tested**, and records never
consolidated into the national series. It **excludes** the Ituri harmonisation block, which `harm_D`
carries separately, so the two are not double counted.

```
loss_prev = 1 - 0.891 = 0.109

test-coverage leg (RESID_TEST_ALPHA = 0.30, held):
    1 - 0.109 x (9.65724 / 8.08946) ** 0.30 = 1 - 0.109 x 1.05458 = 0.88505        w = 0.45
contact-follow-up leg:
    1 - 0.109 x (1 - 0.79150) / (1 - 0.75583) = 1 - 0.109 x 0.85391 = 0.90692      w = 0.25
investigation-completeness leg (RESID_INV_ALPHA = 0.30, held):
    0.891 x (0.77252 / 0.82990) ** 0.30 = 0.891 x 0.97874 = 0.87205                w = 0.30

calibrated = 0.45x0.88505 + 0.25x0.90692 + 0.30x0.87205 = 0.88662
damped (RESID_DAMP = 0.50) toward the previous value:
    0.891 + 0.50 x (0.88662 - 0.891) = 0.88881  ->  0.889
```

**Why the test-coverage leg does not win outright.** −16.2% is a large move, but α = 0.30 encodes
that samples per case is a *proxy* for the width of the net, not a measurement of ascertainment, and
that a Christmas-week throughput dip is partly **delay**, which belongs to the late-reporting task.
At α = 1.0 the leg would be 0.8788 and `resid` 0.885.

**Why the contact-follow-up leg stays down-weighted to 0.25.** Unchanged from every previous round:
the rate is measured on contacts *already listed*, the narrowest denominator in circulation, and
Africa CDC's 27%-ever-listed figure makes the denominator problem explicit. This round it is the
*improving* leg, and the same scepticism applies in that direction — the recovery is uneven (Beni
55–63%, Vuhovi 9–15%), the perimeter moved daily, and it had already reversed by 27 December.

**Why the investigation leg keeps weight 0.30.** It is specified multiplicatively against the
*previous* measured level, so the 5.7-point fall feeds through directly. Ten days at ~83% had ruled
out a narration-convention explanation; the fall to 77.3% across seven days is therefore read as a
level change, corroborated by referral (63.8% → 61.3%) and end-to-end isolation (52.9% → 47.3%)
moving the same way and by INSP naming transfer and isolation as the main blockage.

- **Improving**: contact follow-up +3.6 points; the North Kivu burial backlog worked down 108 → 46–77;
  Nord-Ubangi passing 42 days since its last confirmed case (24 Dec); Sud-Ubangi at 94 days and
  Bas-Uélé at 77; Butembo reporting alerts falling and resistance easing.
- **Deteriorating**: samples per confirmed case −16.2% with positivity up 2 points; investigation
  −5.7 points and end-to-end isolation −5.6 points; Ituri's burial and swab ratios down ~9%;
  Tshopo at 6 swabs on 106 alerts with 69 alerts postponed on 24 December; Haut-Uélé at 3 of 13
  laboratories every day; burial teams attacked at Teturi (18 Dec) and Lwemba (25 Dec); Beni and
  Oicha screening posts abandoned from ~25 December.

Bounds **held at [0.795, 0.970]**: the lower bound is not cut because the WHO deck's 98.9% and the
contact recovery are genuinely positive, and the upper is not pulled in because the investigation
and throughput falls are real.

### 5.4 `harm_D` = 0.997 [0.975, 0.9998]

The median is **cut 0.998 → 0.997** on one specific, dated piece of evidence: the Reuters report of
24 December that the rebel-run response recorded **24 deaths** in areas the national tally carries
as **7**, presented to aid agencies in early December, appearing in a 13 December rebel situation
report, validated by two WHO staff, and still unconsolidated about three weeks later, with WHO
saying it is working with the government to reconcile. That is exactly the quantity `harm_D` carries:
deaths reported as confirmed somewhere in the system but not in the national series. 24 − 7 = **17
deaths = 0.24% of the anchor**, and 7,066/0.997 − 7,066 = **21 deaths**, so the cut is sized to the
datum plus the standing residue (suspected cases and deaths still reported as temporarily excluded
pending data standardisation; Ituri's 493 "to be allocated" confirmed deaths, unmoved since
16 October; the four different national tallies that circulated in mid-December). The corresponding
case-side discrepancy (44 vs 11, i.e. 33 cases = 0.24% of the anchor) is the **same relative size**,
so the coherence identity is essentially unaffected — which is why no separate `harm_C` is introduced.

The floor stays at **0.975**: 56 consecutive reporting days with the +314 Ituri block out of the
count, Ituri's organic trajectory +485 past the harmonised figure, and the series reproduced again
by epiforecasts' own 18 December confirmed-case count and ECDC's 17 December update. A wholly-real
block would imply 0.9575, comfortably below the floor. The posterior effect is bounded: case factor
×2.28 at `harm_D` = 0.9998, ×2.29 at base and at last round's 0.998, ×2.34 at 0.9575; death factor
×1.56–×1.57 throughout.

### 5.5 `c_true` = 0.365 [0.265, 0.500] — held for a twelfth round

- Under-ascertainment-**adjusted** BDBV CFR (the only benchmark that *is* `c_true`): 31.4%
  pre-intervention, 25.1% post (EID 2026). Pooled historical BDBV 32.8% (25.8–40.2).
- Internal anchor, **still not refreshed in nine weeks**: Africa CDC's end-October health-worker
  figures — the best-ascertained, earliest-treated subgroup — 63/397 = 15.9%. Re-checked on the web
  at this cutoff: no December health-worker death count has been published. A **lower** bound,
  carried by the 0.265 tail.
- **Upper side**: epiforecasts' structural infection CFR is now 0.46–0.57 (60% CrI), still above the
  whole published BDBV benchmark range, so it is admitted at the `hi` bound only.
- **The cross-province corroboration holds.** At this anchor Ituri's confirmed CFR is **48.0%**
  (4,235/8,830) against a national 50.5%, while the WHO/Imperial deck puts North Kivu's infection
  ascertainment at **25%** against Ituri's **48%**. The province detecting fewer infections is the
  one with the higher apparent CFR — exactly the mechanism `c_true / CFR_adj` encodes.
- **Coherence check, and it lands with room to spare.** Imperial's 34% applied to this anchor implies
  **41,179 infections**; this model's death channel implies (7,066/0.997)/0.637 = **11,126** true
  deaths; the implied **infection fatality ratio is 11,126/41,179 = 0.2702**. A symptomatic-case CFR
  must sit at or above the infection fatality ratio, and 0.365 does, with an implied symptomatic
  fraction of infections of 0.740. The model asserts this and prints `OK`.
- **The new evidence is again one-sided downward and again not about fatality**: Beni's officially
  acknowledged fall in hospital attendance (27 Dec), MSF's unpaid Butembo relays with two-thirds of
  that zone's deaths in the community (22 Dec), INSP's own statement that rumours are delaying
  recourse to care (19 Dec), the abandoned Beni/Oicha screening posts, and half of validated suspects
  still never reaching a centre. The parameter is held and the argument is carried as an asymmetry in
  §8. At the pooled BDBV 0.328 the case factor is ×2.46; at the EID adjusted 0.314 it is ×2.51.
- **One mild counter-datum.** The Reuters parallel tally implies, in those areas, case ascertainment
  11/44 = 0.250 and death ascertainment 7/24 = 0.292, i.e. a local `rho_C/rho_D` of **0.857** against
  this model's national **0.686**. It is 44 cases from unnamed areas where both streams fail together,
  so it is recorded as a weak cross-check — but it argues the case/death gap is **not** wider than
  modelled, which is why the care-seeking evidence is not acted on as a point move.

### 5.6 External likelihoods

**Case** (on 1/`rho_C`, full weight): **2.61 [1.60, 4.20]**, by the same blend as last round, with
the live weight itself a named parameter (`EXT_C_W_LIVE = 0.70`, held):

```
live anchors (both UPPER bounds on the symptomatic factor, because stated on INFECTIONS)
    WHO CC Imperial College London + INRB, deck of 11 Dec, estimates as of 2 Dec, UNCHANGED:
        national patch fit   1/0.34 = 2.941   national single fit 1/0.40 = 2.500
        geometric mean                        = 2.712
    epiforecasts, REFRESHED to 18 Dec, log-central of the 60% CrI:
        sqrt(23,193 x 33,454) / 13,566 = 27,855 / 13,566       = 2.053   (was 2.121)
    mean of the two                                            = 2.383   (was 2.416)
stale official statements
    WHO 3-4x (28 Aug, 119 d)  Africa CDC 3x (2 Sep, 114 d)  Yap Boum 2.5-3.3x (21 Aug, 126 d)
    mean                                                       = 3.133
blend, 0.7 live / 0.3 stale:  0.7 x 2.383 + 0.3 x 3.133        = 2.608
adopted: 2.61  (2.63 last round)
```

**Why the live weight is held at 0.70 rather than raised as Imperial ages.** The live component is a
mean of a 23-day-old official estimate and a 7-day-old open model; the stale component is 114–126
days old. Raising the live weight would *lower* the external case anchor and is the direction the
ageing argues for, but it would also mean re-tuning a structural weight in the same round that two
measured channels moved, so it is held for attributability and the Imperial ageing is handled by
keeping the upper bound at 4.20 and flagging it in §8. At the live-only anchor of 2.38 the case
factor is ×2.20.

**Bounds held** at 1.60 and 4.20. epiforecasts' own floor on *infections* is now ×1.5 and the
symptomatic factor must sit at or below the infection factor, so a 1.60 lower bound is slightly
*above* that floor — noted, and kept for cross-round comparability since the posterior 5th percentile
(×1.70) sits above it anyway.

**Death** (on 1/`rho_D(series basis)`, tempered **0.30**), rebuilt on the refreshed build, with
geometric centres of the 60% interval because the likelihood is on the log scale:

```
median  sqrt(0.46 x 0.57) x sqrt(23,193 x 33,454) / 6,800 = 0.51205 x 27,855 / 6,800 = 2.10
lo 5%   0.40 x 19,996 / 6,800 = 1.18        hi 95%  0.62 x 39,907 / 6,800 = 3.64
```

The 13,566 confirmed cases of the 18 Dec cut-off are asserted against the repo series in code, and
the 6,800 deaths are read from the series for the same date because the page does not publish a
death count. **The temper is cut 0.32 → 0.30** because the build's diagnostics are mixed rather than
better (joint bulk ESS 99 → 66, divergences 0 → 2; across all twelve fits a worst R-hat of 1.18, a
lowest bulk ESS of 10 and 227 divergences on the onsets fit) and the cut-off is now 7 days behind the
anchor rather than 6. The four structural reasons for tempering at all are unchanged: the cumulative
infection count is prior-dominated; the structural infection CFR (0.46–0.57) still sits above the
whole published BDBV benchmark range, so the near-equality of case and death ascertainment it implies
is an identifying assumption, not a measurement; the page reports no stream-specific ascertainment
fraction; and it is not independent of the case likelihood. Turning it off gives ×2.28/×1.56 and full
weight gives ×2.30/×1.59, so the choice is not load-bearing.

---

## 6. Result, and how the CSV values follow

```
deterministic medians            rho_C = 0.4559 (×2.19)   rho_D = 0.6457 (×1.55)
Monte-Carlo, likelihoods OFF     rho_C = 0.4501 (×2.22)   rho_D = 0.6448 (×1.55)
Monte-Carlo posterior            rho_C = 0.4369 (×2.29)   rho_D = 0.6369 (×1.57)   ESS 273,703/300,000
```

Deterministic arithmetic, reproducible by hand from the medians in §5:

```
channel mix = (1 − 0.667)×0.950 + 0.667×0.629 = 0.316350 + 0.419543 = 0.735893
rho_D       = 0.735893 × 0.889 × 0.987                          = 0.645704
CFR_adj(ER) = 0.5170 / 0.997                                    = 0.518563
rho_C       = (0.365 / 0.518563) × 0.645704 × (0.990 / 0.987)   = 0.455872
```

(The Monte-Carlo medians sit below the deterministic ones because the priors are asymmetric on the
logit/log scales; both are printed.)

The CSV rows are the **posterior quantiles** of `rho_C` and `rho_D` at the 5th, 10th, …, 95th
percentiles, rounded to 3 dp, with `underreporting_rate = 1 − reporting_rate` and
`underreporting_factor = 1 / reporting_rate` computed **from those rounded values** and with the
tails reversed (both transforms are decreasing). No forecast value is typed into any script. Worked
examples:

```
cases   rho_C  5th 0.3217 -> 0.322   50th 0.4369 -> 0.437   95th 0.5891 -> 0.589
        underreporting_rate   lo90 = 1 - 0.589 = 0.411   median = 1 - 0.437 = 0.563
        underreporting_factor hi90 = 1/0.322  = 3.11     median = 1/0.437  = 2.29
deaths  rho_D  5th 0.5131 -> 0.513   50th 0.6369 -> 0.637   95th 0.7582 -> 0.758
        underreporting_rate   lo90 = 1 - 0.758 = 0.242   median = 1 - 0.637 = 0.363
        underreporting_factor hi90 = 1/0.513  = 1.95     median = 1/0.637  = 1.57
```

### Why cases and deaths differ, and why they barely moved this round

The delay-adjusted fatality among **ascertained** cases is 0.5170 on the series basis and 0.5186 on
the ever-reported basis — about **1.42×** the assumed true CFR among all symptomatic cases (0.365),
up from 1.41× last round. That ratio *is* the case/death ascertainment gap: a confirmed-case series
whose members die at 1.42 times the population rate is one that is missing the milder half of the
disease.

Mechanistically the asymmetry is structural: deaths have a dedicated **active** detection arm —
death alert → safe-and-dignified burial → post-mortem swab — with no counterpart for mild living
cases, who are reached only if they present or if a contact investigation finds them. Within this
window the asymmetry is visible directly: **1,031 new death alerts** were processed by the burial
pillars of Ituri, North Kivu and Tshopo alone against 266 confirmed deaths nationally; North Kivu's
post-mortem and follow-up samples carried 31–34% positivity against 14–18% among new living samples;
INSP's own funnel shows 5,172 alerts notified on 19 December for 447 validated suspects, of which
356 were investigated and 252 reached a centre; and the Reuters parallel tally in rebel-held areas
records a case ratio of 4.00 against a death ratio of 3.43 — cases missing more than deaths, the
same direction the model carries. The implied true CFR comes back at **0.347**, inside the pooled
BDBV benchmark of 0.258–0.402, which is the model's main internal consistency check on the split.

**Note the direction of this round's moves.** Holding `rho_out` and easing `resid` by 0.002 lowers
`rho_D` very slightly; the rise in `CFR_adj` (0.5137 → 0.5170, a level move driven by the window's
incident CFR of 0.6115) lowers `rho_C` a little more, and the external case anchor easing
2.63 → 2.61 pulls the other way. The net is the published 0.438 → 0.437 on cases (×2.28 → ×2.29) and
0.636 → 0.637 on deaths (×1.57, flat). The deterministic `rho_C` falls 0.4605 → 0.4559 — more than
the published median does — because the external case likelihood now pulls slightly upward on
`rho_C` rather than downward.

### Implied corrected totals (context only — the CSV reports rates and factors)

- **Cases**: 14,001 / 0.437 ≈ **32,039** (90% ≈ 23,771 – 43,481).
- **Deaths**: on the ever-reported base (7,066 / 0.997 = 7,087) ÷ 0.637 ≈ **11,126**. Read off the
  series anchor alone it is 7,066 / 0.637 ≈ 11,094.
- **Implied true CFR among symptomatic cases**: 11,126 / 32,039 = **0.347**.
- **Cross-check against the two live external anchors.** epiforecasts' 60% CrI on cumulative
  infections, scaled to this anchor (×14,001/13,566), is **23,937 – 34,527**, and 32,039 sits inside
  it (asserted). Imperial/INRB's 34% detection applied to this anchor gives **41,179 infections**
  (the single fit's 40% gives 35,002), so the implied corrected *symptomatic* case total sits **22%
  below** the patch fit and **8% below** the single fit. Both inequalities are asserted in code, as
  is the requirement that the implied infection fatality ratio (0.270) not exceed `c_true`.

### Posterior sensitivity (full 120k-draw re-runs, `…_sensitivity.json`)

The BASE row reproduces the CSV exactly (×2.29 / ×1.57).

| variant | case factor | death factor | implied true CFR |
|---|---|---|---|
| **BASE** | **×2.29 [1.70, 3.10]** | **×1.57 [1.32, 1.95]** | 0.348 |
| `harm_D` = 0.9998 (block spurious, no parallel loss) | ×2.28 | ×1.57 | 0.348 |
| `harm_D` = 0.998 (last round's median) | ×2.29 | ×1.57 | 0.347 |
| `harm_D` = 0.9575 (block wholly real) | ×2.34 | ×1.56 | 0.352 |
| `rho_out` at last round's 0.629 (hold) | ×2.29 | ×1.57 | 0.348 |
| `rho_out` at the undamped weighted target 0.628 | ×2.29 | ×1.57 | 0.348 |
| `rho_out` at family A alone 0.619 | ×2.30 | ×1.58 | 0.348 |
| `rho_out` at family D alone 0.653 | ×2.26 | ×1.54 | 0.346 |
| `rho_out` at family E alone 0.615 | ×2.31 | ×1.59 | 0.349 |
| **family A chained on last round's IMPUTED pool → 0.631** | **×2.28** | **×1.57** | 0.347 |
| Tshopo's 22 Dec read at its low end → 0.630 | ×2.29 | ×1.57 | 0.347 |
| pool including Haut-Uélé → 0.628 | ×2.29 | ×1.57 | 0.348 |
| **family D on NK NEW alerts (backlog at face value) → 0.630** | **×2.29** | **×1.57** | 0.347 |
| family D with NK capped at 1.0 burial/alert → 0.630 | ×2.29 | ×1.57 | 0.347 |
| **zone-service gap HELD at 0.10 → 0.630** | **×2.29** | **×1.57** | 0.347 |
| `rho_out` at the Reuters/Bunia national-scaled bound 0.485 | ×2.49 | ×1.78 | 0.361 |
| `rho_out` at the Mongbwalu record review 0.559 | ×2.38 | ×1.66 | 0.354 |
| `rho_out` at WHO week-46 burial completion 0.904 | ×2.00 | ×1.29 | 0.325 |
| `rho_out` at its floor 0.432 | ×2.58 | ×1.87 | 0.366 |
| `resid` at last round's 0.891 (hold) | ×2.28 | ×1.57 | 0.347 |
| `resid` at the undamped calibration 0.887 | ×2.29 | ×1.57 | 0.348 |
| `resid` at the test-coverage leg alone 0.885 | ×2.29 | ×1.58 | 0.348 |
| `resid` at the contact-follow-up leg alone 0.907 | ×2.26 | ×1.54 | 0.345 |
| `resid` at the investigation leg alone 0.872 | ×2.32 | ×1.60 | 0.349 |
| `resid` on the 7-day follow-up mean 0.891 | ×2.28 | ×1.57 | 0.347 |
| `resid` at its lower bound 0.795 | ×2.45 | ×1.73 | 0.358 |
| `f` at last round's 0.666 | ×2.29 | ×1.57 | 0.348 |
| `f` at 0.700 (the WHO deck's ~70%) | ×2.30 | ×1.58 | 0.348 |
| `c_true` at the pooled BDBV 0.328 | ×2.46 | ×1.55 | 0.318 |
| `c_true` at the EID adjusted 0.314 | ×2.51 | ×1.54 | 0.311 |
| `c_true` at the epiforecasts structural 0.512 | ×1.80 | ×1.64 | 0.463 |
| external case likelihood off | ×2.23 | ×1.56 | 0.354 |
| external case median 2.94 (Imperial PATCH fit alone) | ×2.35 | ×1.58 | 0.341 |
| external case median 2.50 (Imperial SINGLE fit alone) | ×2.25 | ×1.56 | 0.352 |
| external case median 2.05 (epiforecasts alone) | ×1.99 | ×1.52 | 0.387 |
| external case median 2.38 (live anchors only, no stale blend) | ×2.20 | ×1.55 | 0.358 |
| external case median 2.63 (last round's) | ×2.29 | ×1.57 | 0.347 |
| external death likelihood off (temper 0) | ×2.28 | ×1.56 | 0.347 |
| external death temper 0.32 (last round's) | ×2.29 | ×1.57 | 0.348 |
| external death temper 1.0 (full weight) | ×2.30 | ×1.59 | 0.349 |
| both external likelihoods off | ×2.22 | ×1.55 | 0.354 |

Deterministic single-parameter sweeps (printed by the model) span ×3.02–×1.60 on cases as `c_true`
moves across its full benchmark range, and ×1.24–×1.89 on deaths as `rho_out` moves from WHO's
week-46 completion reading to its floor. `c_true` and `rho_out` remain the two parameters that
matter most; **every method choice made this round — the family-A chaining basis, family D's
backlog adjustment, Tshopo's ambiguous day, and the zone-gap step — is worth ≤ ×0.01 at the
published precision**, which is stated plainly rather than presented as robustness.

---

## 7. Comparison with the previous round (2026-12-22)

`prior_forecasts/` is not mounted in this run; the comparison is against
`forecasts/underreporting/2026-12-22_full.csv` in the repository.

| | 2026-12-22 (anchor 2026-12-18) | **2026-12-29 (anchor 2026-12-25)** |
|---|---|---|
| cases, reporting rate | 0.438 [0.322, 0.592] | **0.437 [0.322, 0.589]** |
| cases, factor | ×2.28 [1.69, 3.11] | **×2.29 [1.70, 3.11]** |
| deaths, reporting rate | 0.636 [0.512, 0.757] | **0.637 [0.513, 0.758]** |
| deaths, factor | ×1.57 [1.32, 1.95] | **×1.57 [1.32, 1.95]** |

**How the previous round compared with what has since been observed.** Last round named six live
bets and one explicit re-test; all can now be scored.

1. **"Is Ituri's improvement real or a reporting artefact? … the first thing the next round should
   re-test on the in-repo data."** *Answered: largely an artefact of one good week.* Ituri's swabs
   per handled alert fell 0.8421 → 0.7727 and burials per handled alert 0.8078 → 0.7294, giving back
   most of last round's 14% gain, with its own stated completion percentages confirming the fall.
   The model's **damping of 0.30 is what kept that from being a reversal**: last round it raised
   `rho_out` by only 0.006 on a +6.2% pooled reading, so there is nothing to unwind now.
2. **`rho_out` raised to 0.629 on an improving measured channel.** *Half right.* The improvement did
   not persist in Ituri but did persist, and extend, in North Kivu — whose backlog has now been
   worked down for the first time since it started growing. The two roughly cancel, which is why the
   parameter holds rather than reverses.
3. **`harm_D` = 0.998 with a floor of 0.975 (the +314 Ituri block is spurious).** *Vindicated a
   sixth time on the block, but the median was too high for a different reason.* Ituri is now +485
   past the harmonised figure with no step change over 56 days, so the block is spurious; but the
   Reuters parallel tally shows a *different* channel of unconsolidated confirmed deaths that the
   0.998 median did not price. Cut to 0.997.
4. **`resid` cut to 0.891, with the investigation leg contributing a hold at ~83% because ten days
   had settled the level.** *Wrong about persistence.* The level fell to 77.3% over the following
   seven days, with referral and end-to-end isolation moving the same way. The leg's weight of 0.30
   is kept and it now contributes a genuine cut.
5. **"Beni is the watch item for both channels. If Beni's cooperation does not recover with the pay
   settlement of 21 December, the next window will measure it on burials, on swabs and on contact
   tracing at once."** *Right, and the mechanism was as described.* Beni recovered partially on
   contact tracing (32% → 55–63%) but still carried 1,341–2,433 contacts lost or never seen and 80 of
   North Kivu's 98 postponed burial alerts on 22 December; the pay settlement has visibly **not**
   held (Oicha's 72-hour ultimatum on 26 December, the abandoned Beni/Oicha screening posts from
   ~25 December, Biena's strike decision on 27 December), and national contact follow-up had fallen
   back to 71.2% by 27 December.
6. **"The never-alerted stage still has no direct measurement with a denominator… Family E's size
   (0.10) remains a judgment."** *Partly answered.* Two quantified instances (Kisanga, the rebel-area
   tally) plus INSP's own expected-alert completeness arrived, all one-sided. Still not a rate, so
   the parameter moves one named step to 0.12 rather than being calibrated.
7. **"A January deck is the first external thing to re-test."** *Not yet available.* No new Ebola
   deck; epiforecasts refreshed and its multiplier eased 2.121 → 2.053 — a second consecutive small
   move in the same direction, which is mild further evidence that the Imperial patch fit's 34% is
   the outlier rather than the new normal.

**What I changed, and why**

1. **Chained family A on the narrated-days-only pool on both sides** and **retired the North Kivu
   swab imputation**, because the province narrated swabs on every counted day; the alternative
   chaining is in the sensitivity table (§5.2, choice 1).
2. **Put family D's North Kivu denominator on alerts actually worked** rather than new alerts,
   because burials exceeded new alerts purely through backlog drawdown (§5.2, choice 2).
3. **Raised `ZONE_GAP_NOW` 0.10 → 0.12** on the first three quantified instances of the
   never-alerted / never-consolidated stage (§4.4).
4. **Cut `harm_D` 0.998 → 0.997** on the rebel-held parallel tally, sized to 17–21 unconsolidated
   deaths (§5.4).
5. **Cut `resid` 0.891 → 0.889**, netting a −16.2% test-coverage move and a −5.7-point investigation
   fall against a +3.6-point contact-follow-up recovery (§5.3).
6. **Rebuilt both external likelihoods on the refreshed epiforecasts build** (case 2.63 → 2.61,
   death 2.15 → 2.10 with bounds 1.18–3.64) and **cut the death temper 0.32 → 0.30** on mixed
   convergence diagnostics and a cut-off 7 days behind the anchor.
7. **Held `f`'s offset, `rho_etc`, `c_true`, the external case temper and live weight, every damping
   parameter and every prior bound**, so that this round's move is attributable to the five named
   changes rather than to a general re-tuning.

---

## 8. Main uncertainties, with their direction

- **`c_true` still dominates the case factor.** Across its full benchmark range the case factor spans
  ×1.80 to ×2.51 in the full posterior and ×1.60 to ×3.02 deterministically. The care-seeking
  evidence continues to accumulate on one side — Beni's acknowledged fall in hospital attendance,
  MSF's unpaid Butembo relays, INSP's own statement on rumour-driven delay, the abandoned screening
  posts, half of validated suspects never reaching a centre — and argues `c_true` is **lower** than
  0.365 and the case factor therefore **understated**. The one counter-datum is the Reuters parallel
  tally, whose local case/death ascertainment ratio (0.857) is *wider* than this model's (0.686).
  None of it measures fatality. **A refreshed health-worker case-fatality figure, or any
  community-mortality or serological measurement, remains the first thing the next round should act
  on.**
- **The Imperial anchor is ageing with no replacement**, now 23 days behind at estimates as of
  2 December. The whole case factor moves by about ×0.05 either way between the patch fit alone
  (×2.35) and the single fit alone (×2.25), and the live-anchors-only blend gives ×2.20. The held
  live weight of 0.70 is the most defensible unexamined choice in the model; it is flagged rather
  than changed.
- **`rho_out` dominates the death factor**, spanning ×1.29 to ×1.87 across its plausible readings,
  and the residual risk is genuinely **two-sided**: North Kivu's backlog drawdown and its continued
  high swab-per-alert ratio argue the death factor is overstated, while Ituri's 9% deterioration,
  Tshopo at 6 swabs on 106 alerts, two burial teams physically attacked, and the Reuters bound of
  0.485 argue it is understated.
- **Ituri's reversal is the single most consequential measurement of the round and rests on one
  narrator.** It is INSP's own provincial burial line, and its own stated completion percentages
  reproduce it, but the WHO per-request completion series that would corroborate it has had no
  update for six rounds. If Ituri falls again next window, family A and family D will both cut and
  the damping will no longer absorb it.
- **The pay dispute has not been settled and is spreading to new pillars.** Burials and contact
  tracing in December, now screening (Beni/Oicha, from ~25 Dec), epidemiological surveillance
  (Oicha ultimatum, 26 Dec) and a second territory (Biena, 27 Dec). Every one of those is after the
  anchor and so affects the *next* nowcast more than this one, but national contact follow-up had
  already fallen to 71.2% by 27 December.
- **The never-alerted stage is illustrated, not measured.** `ZONE_GAP_NOW` = 0.12 remains a judgment;
  Kisanga and the rebel-area tally establish the mechanism and its direction but not its national
  size, and INSP's "42% of expected alerts in Ituri" is a programmatic target that cannot be read as
  an ascertainment rate.
- **Count harmonisation is a small but no longer shrinking term.** The residual 0.003 covers the
  unreconciled rebel-area deaths, the excluded suspected cases and deaths, and Ituri's 493
  unallocated deaths. If WHO's reconciliation with the government lands and the national series
  absorbs the parallel figures, `harm_D` should return toward 0.999.
- **The series itself now lags INSP's own narration by two days.** That is a pipeline matter, not an
  ascertainment one, but it means the anchor is 2026-12-25 while the cutoff is 2026-12-29, so three
  of the most negative signals of the week (26–27 December's follow-up collapse, the Kisanga
  confirmation, the abandoned screening posts) sit outside the window they would otherwise have been
  measured in.

---

## 9. Self-check (executed by `…_selfcheck.py`, which re-reads the CSV from disk — 715 assertions, all passed)

- `reporting_rate` ∈ (0,1], `underreporting_rate` ∈ [0,1), `underreporting_factor` ≥ 1 on **every**
  column of **every** row.
- Per metric the three quantities are the same distribution under the stated transforms: for column
  index *i*, `underreporting_rate[i] = 1 − reporting_rate[18−i]` (tolerance 5e-4) and
  `underreporting_factor[i] = 1 / reporting_rate[18−i]` (tolerance 5e-3), checked for the median and
  all nine bound pairs — e.g. cases: median 0.437 → 0.563 and ×2.29; `underreporting_rate` lo90
  0.411 = 1 − 0.589 (`reporting_rate` hi90); `underreporting_factor` hi90 3.11 = 1/0.322
  (`reporting_rate` lo90). Deaths: median 0.637 → 0.363 and ×1.57; `underreporting_rate` lo90
  0.242 = 1 − 0.758; `underreporting_factor` hi90 1.95 = 1/0.513.
- Ordering `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90` on all six rows.
- Exactly **6 rows**; header matches the contract exactly and is byte-identical to
  `2026-12-22_full.csv`; no `horizon` or `days_from_anchor` column; `country` = DRC on every row;
  `anchor_date` = 2026-12-25 matches the anchor **re-derived from the series inside the self-check**,
  as do the anchor counts (14,001 / 7,066); the series is re-checked row by row for monotonicity and
  deaths ≤ cases; both final series rows (2026-12-26, 2026-12-27) are confirmed to carry no
  cumulative confirmed case/death figure; rates to 3 dp and factor to 2 dp (checked digit by digit).
- Case/death difference justified in §6 and consistent in sign (`rho_C` < `rho_D` and the case factor
  above the death factor, both asserted in the model and re-asserted from the CSV).
- Every CSV value is a posterior quantile produced by
  `reasoning/code/2026-12-29_underreporting-full_model.py` — the self-check re-reads the stored
  posterior quantiles from the diagnostics JSON and confirms that each CSV figure is that quantile
  rounded, and separately confirms that the independent 120k-draw BASE row of `…_sensitivity.py`
  reproduces the published medians. No forecast value is typed into any script.
- The implied corrected totals quoted in §6 are re-derived from the CSV median inside the self-check
  and agree with the diagnostics.
- Every current-outbreak figure traces to an in-repo file (`DRC_numerical_data_daily.csv` for all
  counts; the summary JSONs for the window indicators), and every web input is cited in §3 with a
  URL and a date, all published at or before 2026-12-29T01:14:00Z.
