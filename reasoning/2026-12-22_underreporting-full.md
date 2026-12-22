# Current-underreporting nowcast — 2026 Bundibugyo outbreak, DR Congo

**forecast_date** 2026-12-22 · **information cutoff** 2026-12-22T00:58:00Z · **country** DRC
**anchor_date** 2026-12-18 · **anchor** 13,566 cumulative confirmed cases / 6,800 cumulative confirmed deaths

**Output** `forecasts/underreporting/2026-12-22_full.csv` (6 rows)
**Code**
`reasoning/code/2026-12-22_underreporting-full_model.py` (produces every CSV value),
`reasoning/code/2026-12-22_underreporting-full_selfcheck.py` (re-reads the CSV from disk, re-derives the anchor from the series, 495 assertions),
`reasoning/code/2026-12-22_underreporting-full_sensitivity.py` (35 full 120k-draw posterior re-runs),
with `…_cfr.json`, `…_diagnostics.json` and `…_sensitivity.json` written alongside.

| metric | reporting rate (median) | 90% interval | underreporting rate | **underreporting factor** | 90% interval |
|---|---|---|---|---|---|
| cases | 0.438 | 0.322 – 0.592 | 0.562 | **× 2.28** | 1.69 – 3.11 |
| deaths | 0.636 | 0.512 – 0.757 | 0.364 | **× 1.57** | 1.32 – 1.95 |

This is a **present-state nowcast keyed to `anchor_date`**: of all true BDBV cases (by symptom
onset) and deaths (by date of death) in DRC up to 2026-12-18, the share **ever** reported as
laboratory-confirmed, including reports that arrive after the anchor. It is *not* a four-week
forecast of counts, regime or spillover, and it is *not* the late-reporting task — reports
still pending are **not** underreporting here.

---

## 0. What moved this round, in one paragraph

**The measured burial / post-mortem-swab channel improved on every like-for-like reading, and
the contact-tracing channel collapsed in the province that now carries most cases.** Ituri's
swabs per handled death alert rose 0.7378 → **0.8421** and its safe burials per handled alert
0.7061 → **0.8078**; the falsifiable national narration test passes on **all six** days; the
province screen flags nobody; Ituri's post-mortem positivity fell to 6.7–7.2% (a wider net
finding fewer positives); and Ituri + North Kivu testing widened sharply, **9.657 samples
analysed per confirmed case against 7.814** with pooled positivity 12.80% → 10.35%. Against
that, the responder-pay strike that hit Beni's burial pillar last window spread to **contact
tracing**: national contact follow-up fell **80.91% → 75.58%**, North Kivu to 65.6% on
16 December, with Beni seeing **32% of its contacts on 17 December** and carrying 2,293
contacts lost for more than 72 hours; North Kivu's burial backlog kept growing (alerts
postponed 78 → **110**); and three petrol-bomb attacks hit Beni health facilities on
16 December. A methodological trap had to be handled: **North Kivu stopped narrating a swab
count on exactly its three worst days**, so the headline ratio would have read a selection as
an improvement — two explicit, named imputations reconstruct the like-for-like reading, and
both the unimputed and the strict-zero readings are in the sensitivity table. Two external
anchors were re-checked: the WHO Member State deck series carries **no new Ebola deck**, so the
Imperial/INRB 34%/40% estimate is held (now 16 days behind the anchor); **epiforecasts has
refreshed** (data to 12 December) with materially better convergence, so the death likelihood
is recomputed and its temper raised 0.28 → 0.32. Net: the case factor eases **×2.29 → ×2.28**
and the death factor **×1.58 → ×1.57**.

---

## 1. Frame and anchor

`anchor_date` is **derived in code, never asserted**: the latest date on or before the cutoff
on which `data/processed/DRC_numerical_data_daily.csv` reports cumulative confirmed cases or
deaths. This round it is **2026-12-18**, and it **agrees with the runtime frame**. The series'
final row (2026-12-19) carries recoveries (3,849) and suspected cases in isolation (909) but
**blank** cumulative confirmed cases and deaths, so it is not the anchor; the model and the
self-check both assert that, so a future fill-in fails the script rather than being absorbed.

```
C_T = 13,566 confirmed cases     D_T = 6,800 confirmed deaths
crude CFR = 6,800 / 13,566 = 0.50125          (INSP SitRep N°218 prints 50.1%)
recovered (series, same date) = 3,815          suspected cases in isolation = 1,036
resolved-case CFR = 6,800 / (6,800 + 3,815) = 0.6406
outcome-known share = (6,800 + 3,815) / 13,566 = 0.7825
```

The series is monotone in both columns over all 208 usable rows and never has deaths above
cases (asserted in the model).

### 1.1 The window, and a one-unit narration gap

The anchor window is the **six reporting days 13–18 Dec** (INSP SitReps N°213–N°218), all
narrated in `data/spread-summaries/spread_summary.json` row 0. The historical hole at
**2026-11-02** is seven weeks behind the anchor and is still handled by interpolating the
cumulative case curve onto a daily grid before differencing.

| reporting day | community (post-mortem swab) | in treatment/transit centre | total | series Δ deaths | narrated new cases | series Δ cases |
|---|---|---|---|---|---|---|
| 13 Dec (N°213) | 29 | 7 | 36 | **37** | 67 | **68** |
| 14 Dec (N°214) | 26 | 17 | 43 | 43 | 68 | 68 |
| 15 Dec (N°215) | 19 | 13 | 32 | 32 | 46 | 46 |
| 16 Dec (N°216) | 20 | 11 | 31 | 31 | 53 | 53 |
| 17 Dec (N°217) | 14 | 12 | 26 | 26 | 48 | 48 |
| 18 Dec (N°218) | 22 | 11 | 33 | 33 | 73 | 73 |
| **total** | **130** | **71** | **201** | **202** | **355** | **356** |

Both narrations close **exactly on five of six days**, and on 13 December each stream is short
by exactly one. The 13 December SitRep's own *cumulative* totals (13,278 / 6,635) do reproduce
the series; it is its stated "new" figures that are each one below its own increment. The model
asserts `|gap| ≤ 1` on every day for both streams and asserts that the only non-zero day is
13 December, so a larger extraction drift would fail the script.

**The window's incident CFR is 202/356 = 0.5674**, against 266/452 = 0.5885 for 6–12 Dec. Cases
per day fell 64.6 → 59.3 and deaths per day 38.0 → 33.7.

### 1.2 Delay correction, so that delay is not read as underreporting

CFR deconvolution as in `cfr::cfr_static` / `cfr::estimate_ascertainment` (Epiverse-TRACE),
using the correction of **Nishiura, Klinkenberg, Roberts & Heesterbeek, PLoS ONE
2009;4(8):e6852**:

`u_T = Σ_i c_i F(T−i) / Σ_i c_i`,  `CFR_adj = D_T / (C_T · u_T)`

`u_T < 1` removes from the denominator the deaths among recently reported cases that have not
yet occurred or not yet been reported. Because the DRC series is dated by confirmation/report
rather than symptom onset, the relevant delay is confirmation→death, shorter than onset→death.
In-repo anchor: WHO reports a median 8 days onset→death with almost half of deaths in the first
week of illness (`data/context-summaries/context_summary.json`); the WHO Member State deck of
11 December independently puts onset→notification at about 4 days. 5 d central, with 3 d and
10 d becoming the 90% bounds, so the delay assumption is **propagated**:

| mean delay (d) | u_T | CFR_adj (series basis) |
|---|---|---|
| 3 | 0.9847 | 0.5091 |
| 4 | 0.9804 | 0.5113 |
| **5** | **0.9758** | **0.5137** |
| 6 | 0.9712 | 0.5161 |
| 8 | 0.9618 | 0.5212 |
| 10 | 0.9523 | 0.5263 |

Delay inflates the apparent CFR by 0.5137/0.50125 = **+2.5%** (was +2.7%). `CFR_adj` on the
series basis rises 0.5130 → **0.5137**, a *level* move and not a delay artefact: the epidemic is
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
*derived* rather than typed: `f` = g + offset; `pre_D` / `pre_C` from the carried-forward
absolute pre-declaration blocks over the current cumulative; `rho_out` from a damped four-family
calibration; `resid` from a damped weighted three-leg calibration; and the external case median
from an explicit live/stale blend in which the live Imperial anchor is itself the geometric mean
of the deck's two national fits.

**(e)** 300,000 joint Monte-Carlo draws (seed 20261222). Two external statements enter as
tempered **importance weights on the joint draw** — never on one metric alone, which would break
the coherence identity. Effective sample size **273,082 of 300,000**. `scipy` is not assumed:
the regularised incomplete gamma function is implemented in plain `math`.

---

## 3. Evidence read

**In-repo (the only source of current-outbreak figures)**

- `data/processed/DRC_numerical_data_daily.csv` — the reference series (and
  `…_metadata.json`, `outdated_INSP_reports.csv`).
- `data/spread-summaries/spread_summary.json` — INSP SitReps N°213–N°218 (reporting days
  13–18 Dec 2026): daily new confirmed cases by province, the daily split of confirmed deaths
  into *community deaths confirmed by post-mortem swab* and *deaths of confirmed cases in
  treatment centres*, and the Ituri provincial trajectory (national record row 0; Ituri row 1).
- `data/context-summaries/context_summary.json` — contact follow-up (idx 18), laboratory
  throughput and backlog (idx 29), Ituri's 493 unallocated confirmed deaths (idx 67), the alert
  cascade with the validated/investigated/transferred triple (idx 215), positivity including the
  post-mortem/living contrast (idx 265).
- `data/npi-summaries/npi_summary.json` — daily safe-and-dignified-burial alerts, burials
  carried out, bodies swabbed and alerts postponed by province (Ituri idx 4; North Kivu idx 70;
  Haut-Uélé idx 119; Tshopo idx 112; Bas-Uélé idx 182), plus the carried-forward WHO weekly
  burial-completion series.
- `data/pharma-summaries/pharma_summary.json` — reviewed; vaccination and trial activity bear
  on transmission, not on ascertainment completeness, so nothing from it enters the estimate.
- `data/web_research/{other_findings,effectiveness,acceptance,flexible}_summary.json` —
  **refreshed this round** (newest source date 2026-12-21).
- `data/processed/README_bdbv2026_mobility_data.md` and `data/raw/bdbv2026_mobility_data/` —
  reviewed again; the mirror is the same static snapshot (manifest `checked_at`
  2026-07-27T00:18:32Z, OSRM matrices dated 2026-03, IDP data to 2025-12) and bears on spread,
  not on ascertainment completeness, so it enters nothing here. The displacement and mobility
  figures used as context come from the web-research files, not from that static mirror.
- Prior rounds: `forecasts/underreporting/2026-12-15_full.csv`,
  `reasoning/2026-12-15_underreporting-full.md`,
  `reasoning/code/2026-12-15_underreporting-full_diagnostics.json` (used as a prior, not copied;
  `prior_forecasts/` is **not mounted** in this run — §7 compares against the in-repo files).

**Web (forecast context only; every figure cited with URL and date, all published ≤ cutoff)**

- **epiforecasts BVDOutbreakSize — REFRESHED, and the only live anchor that moved.** Development
  build <https://epiforecasts.io/BVDOutbreakSize/dev/estimates/summary> (fetched at this cutoff),
  **data as of 12 December 2026, page last updated 15 December**. Cumulative infections
  **25,429–30,796 (30% CrI), 23,042–34,069 (60%), 19,562–40,869 (90%)**, "roughly 1.5–3.1 times"
  the **13,210** laboratory-confirmed cases in the same data (which matches the repo series for
  2026-12-12 exactly, asserted in code). CFR 0.48–0.54 (30%), 0.45–0.57 (60%), 0.40–0.63 (90%).
  Convergence **materially improved**: joint fit passes with warnings at R-hat 1.029, lowest bulk
  ESS 99, tail ESS 117, **0 divergences** (was R-hat 1.017 / bulk ESS 58); exports fit R-hat
  1.123 and bulk ESS 16 (was 1.748 / 6); deaths fit 2 divergences (was 10); isolation 32 (was 37).
- **WHO Member State briefing deck series — re-checked, NO new Ebola deck.**
  <https://apps.who.int/gb/MSPI/> (fetched at this cutoff) lists for December 2026 only
  *Item1_11-12.pdf* (11 Dec, the Ebola Bundibugyo briefing), *Item1_15-12.pdf* (15 Dec,
  governance: EB160/PBAC45, no Ebola content) and *Item1_21-12.pdf* (21 Dec, pandemic-risk
  monitoring). The in-repo `flexible_summary.json` idx 359 records the same re-check on
  22 December. The **11 December deck** therefore remains the live official ascertainment
  estimate: <https://apps.who.int/gb/MSPI/pdf_files/2026/12/Item1_11-12.pdf>, modelling
  attributed to the **WHO Collaborating Centre at Imperial College London; INRB; WHO**,
  **estimates as of 2 December** — national **34% of infections detected (33–36%)** on the patch
  fit, **40% (39–41%)** on the single fit; by province Ituri 48%, Nord-Kivu 25%, Haut-Uélé 62%,
  Tshopo 43%, Bas-Uélé 26%; community deaths ~70% of all deaths; 98.9% of alerts investigated in
  the 21 days to ~2 Dec; >95% of deaths with a safe and dignified burial; onset→notification
  ~4 days. It is now **16 days** behind the anchor.
- **ECDC public event page, update of 17 December 2026 (data to 15 December)**,
  <https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-12-17> (fetched at this
  cutoff): **13,392 confirmed cases and 6,710 deaths**, with **Ituri 8,647 / 4,137**, Nord-Kivu
  3,982 / 2,273, Haut-Uélé 613 / 254, Tshopo 121 / 38, Bas-Uélé 13 / 4. The national row **and**
  the Ituri row reproduce the repo series / INSP's Ituri narration exactly (asserted in code).
  ECDC states that "it is likely that the outbreak in DRC is larger than currently reported"
  because of gaps in epidemiological information and limited contact follow-up, and that DRC's
  figures remain "under continuous review and harmonisation". The 10 December page
  (<https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-12-10>, data to 8 Dec:
  12,956 / 6,445, Ituri 8,491 / 4,032) is carried forward from last round.
- **WHO AFRO DRC publications index**, <https://www.afro.who.int/countries/democratic-republic-of-congo/publications>
  (fetched at this cutoff): the newest *Ebola Bundibugyo Virus Disease DRC | Uganda Weekly
  External Situation Report* is **still report 27, data as of 15 November 2026**. There is
  therefore **no week 47–50 national safe-burial completion figure**, five rounds running.
- **WHO's national totals for 18 December reproduce the anchor row.** Actualité.cd, 21 December
  2026, <https://actualite.cd/2026/12/21/ebola-en-rdc-au-terme-de-sa-mission-tedros-ghebreyesus-reitere-son-appel-lonu-pour-des>
  attributes **13,566 confirmed cases and 6,800 deaths** to WHO as of 18 December — the anchor
  row itself (asserted in code). Recorded in `other_findings_summary.json` idx 140, which also
  flags that four different national tallies circulated for 14–21 December (Actualité.cd's INSP
  figures for 14 Dec; the IRC's "more than 6,600 / more than 13,300"; Africanews with AFP/AP and
  AP copy on PBS NewsHour, both **undated**), so news-copy series mis-date their own increments.
- **The responder-pay strike, and its spread from burials to contact tracing.** ACP, 14 December
  2026 and the national commitment of 21 December (`effectiveness_summary.json` idx 176, 181):
  Beni's safe-and-dignified-burial contract workers struck over three months of arrears, more
  than a hundred Beni responders protested seven months of arrears on 14 December, and a national
  commitment on biometric registration and regular pay followed on 21 December. INSP's own
  narration puts the strike inside the window: North Kivu's burial activities "disrupted at Beni
  by the strike of the providers" (14 Dec), 45 burials of 145 alerts processed on 15 December,
  and contact follow-up "in a context of strike of the response providers" on 15–16 December,
  **lifted in the evening of 17 December**.
- **Three petrol-bomb attacks on Beni health facilities, 16 December 2026.** MSF statement of
  17 December, <https://www.msf.org/drc-attacks-healthcare-jeopardise-patient-and-staff-safety-north-kivu-province>;
  Radio Okapi and ACP, 17 December; Al Jazeera 18 December; AP via The Boston Globe 19 December
  (`acceptance_summary.json` idx 237, `other_findings_summary.json` idx 137, 144). Two arson
  attacks on MSF's Ebola treatment centre — the **third time in 40 days** — and one on a
  supported health centre; the community response committee's own office was partly burned; four
  arrests. The ETC was caring for 36 patients and activities continued.
- **Six burial-team members reported attacked in Ituri** in the week to 21 December — AP copy on
  PBS NewsHour, 21 December 2026,
  <https://www.pbs.org/newshour/world/violence-means-congos-ebola-outbreak-could-last-at-least-until-vaccine-is-ready-who-chief-says>
  (`other_findings_summary.json` idx 146). Single wire report, uncorroborated locally; recorded at
  low confidence.
- **The IRC Beni household survey — the first quantified population-level care-seeking
  measurement of this outbreak.** IRC press release of 16 December 2026,
  <https://www.rescue.org/press-release/drc-fastest-growing-ebola-outbreak-record-spreads-nearly-45-irc-surveyed-households>,
  corroborated as journalism by Al Jazeera, 18 December 2026,
  <https://www.aljazeera.com/news/2026/12/18/who-chief-urges-end-to-conflict-complicating-congos-bid-to-beat-ebola>
  (`acceptance_summary.json` idx 238). 334 households in five Beni health areas, fieldwork
  18–26 November 2026: **44.7% had delayed or avoided care out of fear of Ebola** (53.8% in
  Ngongolio); **only 14.4% would call the official alert number**; 51.5% would go straight to a
  facility without calling ahead; 58.0% avoid certain places or routes because of insecurity.
  Purposive, unweighted, non-representative, and the fieldwork closed three weeks before
  publication — so it is used as **direction and magnitude for the care-seeking signal**, not as
  a calibration.
- **Beni morgue saturation.** Radio Moto Butembo-Beni and Radio Okapi, 20 December 2026; ACP,
  21 December (`acceptance_summary.json` idx 241, `other_findings_summary.json` idx 143): the
  Beni general referral hospital morgue held **98 bodies against a 26-place capacity** as of
  18 December, with community actors urging families not to delay burials. Neither source says
  how many are Ebola-related and the main stated driver is long-unclaimed non-Ebola bodies, so it
  is recorded as an upstream constraint on burial turnaround, not as a measure of refusal.
- **Community-death share, settled near six-in-ten.** `other_findings_summary.json` idx 106,
  updated 13–21 December: WHO's six-in-ten repeated nationally by Actualité.cd (21 Dec) and
  Africanews with AP/AFP (20–21 Dec), <https://www.africanews.com/2026/12/21/who-chief-warns-dr-congo-armed-violence-makes-ebola-fight-nearly-impossible/>;
  bracketed by a one-day national 70% (Radio Okapi, 13 Dec) and Mandima's cumulative
  >300/511 = 59% (Actualité.cd, 15 Dec). No publisher states a denominator or a period.
- **Security access presented as the discriminator.** Radio Okapi and Actualité.cd, 18 December;
  Africanews with AFP/AP and AP via PBS, 21 December (`effectiveness_summary.json` idx 183): WHO
  says transmission is interrupted in the four affected provinces without armed violence and
  continues in the four with it, and that **more than 90% of new infections are in Ituri and
  North Kivu**. Two institutional speakers, not independent evidence.
- **Quantified attacks on the response.** Insecurity Insight / Safeguarding Health in Conflict
  Coalition brief for 16–30 November, posted to ReliefWeb 18 December 2026
  (`flexible_summary.json` idx 120): **169 incidents** affecting Ebola response measures between
  21 May and 30 November; ETCs attacked or damaged **38 times**; six response workers killed,
  nine kidnapped.
- **Kisangani isolation failure.** ACP, 21 December 2026 (`effectiveness_summary.json` idx 182):
  **11 suspected cases not isolated** in Kabondo (Kisangani, Tshopo) as of 18 December, with no
  stated denominator and no stated reason.
- **Ituri contact tracing, provincial snapshot.** ACP, 16 December 2026
  (`effectiveness_summary.json` idx 179): 4,151 of 4,658 expected contacts seen across ten Ituri
  health zones (89.1%), **507 unseen**, Mandima alone carrying 422 of them with 260 displaced.
  The denominator is *expected* contacts and so excludes contacts never listed.
- Stale official multipliers, unchanged and all external: WHO Secretariat, second IHR Emergency
  Committee report, 28 Aug 2026 — *"the true size of the epidemic is 3 to 4 times larger than
  reflected by surveillance data"*, **129 days stale**; Africa CDC via AP/ABC News, 2 Sep 2026,
  "three times the recorded figure" (108 days); Yap Boum (Africa CDC) via AP, 21 Aug 2026,
  "30–40% of cases detected", i.e. ×2.5–3.3 (120 days). All logged in
  `other_findings_summary.json` idx 1 with URLs.
- CFR benchmarks (unchanged, all external): de Padua & Akhmetzhanov, *Emerg Infect Dis*
  2026;32(10), doi 10.3201/eid3210.261175 (under-ascertainment-**adjusted** BDBV CFR 31.4%,
  95% CrI 21.8–42.8 pre-intervention; 25.1%, 16.3–34.6 post); Izudi & Bajunirwe, *J Infect
  Public Health* 2024;17(1):25–34 (pooled BDBV 32.8%, 95% CI 25.8–40.2); Boatemaa et al.,
  *BMC Infect Dis*, 9 Jul 2026 (25–51%); US CDC MMWR 11 Jun 2026 (25–50%) and 10 Sep 2026
  (32–55%); Dalziel et al. 2018 burial-swab records (0.27–0.68 early, ≥0.83 by ~6 months).
- **Re-checked at this cutoff and still absent**: a serosurvey, a capture–recapture study, a
  community mortality survey, or a refreshed health-worker case-fatality count for this outbreak.

**Safety boundary.** Everything used is population-level surveillance and epidemiology. Sample
counts, test positivity and swab-per-alert ratios are used **only** as aggregate
surveillance-coverage indicators. No laboratory, diagnostic, clinical-management or other
protocol-like operational detail was searched for, opened, summarised, stored or used. Items in
the refreshed web-research files that are operational biological or clinical methodology (the
NIAID bispecific-antibody Phase 1 registration at `flexible_summary.json` idx 423, the ferret
challenge study at idx 429, the whole-blood proteomic monitoring record at idx 442, and the
TUMAiNi / Beni trial-site records at `effectiveness_summary.json` idx 180, 185, 186) were
deliberately **not** opened, summarised or used, and nothing of that kind appears in the code.
Every web fetch made this round carried an explicit instruction to return only high-level
epidemiological figures and to exclude laboratory, diagnostic, clinical or protocol detail.

---

## 4. The anchor window, signal by signal (13–18 Dec 2026)

All arithmetic below is executed in the model script and printed when it runs.

### 4.1 Death-location split

See the table in §1.1.

- **Incident community share** = 130/201 = **0.6468**, against 0.5902 for 6–12 Dec and a mean of
  0.647 over the fifteen earlier windows. Last window was the lowest of the series; this one is
  exactly on the long-run mean, which is the model's reason for not having chased it down.
- **Cumulative community-equivalent share** `g` = (0.616833 × 6,598 + 130.65) / 6,800 =
  **0.617722**, carried forward from last round's g = 0.616833 at 6,598 deaths. The narrated
  split covers 201 of the series' 202 deaths, so the increment is scaled: 130 × 202/201 = 130.65.
- **External cross-checks, all about deaths and so comparable with `g`**: WHO's **six in ten**,
  repeated nationally on 20–21 December, now lands *on* `g` rather than above it; North Kivu's
  own 453/725 = 62.5% (25 Nov); Africa CDC ">60%" (5 Nov); Mandima's >300/511 = 58.7% (15 Dec).
  The WHO deck's **~70% (11 Dec)** still sits clearly above `g` — which is the sign of the `f`
  offset, and is why the f prior's upper bound of 0.750 is retained.
- **What caps the offset, now sized a third time.** North Kivu's death-alert **origin**
  breakdowns are published on three days of this window: 15 Dec community 27 (42.9%),
  health-care establishment 26 (41.3%), treatment centre 10 (15.9%); 16 Dec 31 / 52 / 4;
  17 Dec 23 / 49 / 11. Pooled, **health-care establishments are 127 of 233 = 54.5%** of new death
  alerts. A death of a known patient in a non-compliant facility is labelled a community death
  but is **counted**. That middle category is precisely what caps the `f` offset.

### 4.2 The 29 October Ituri harmonisation — effectively closed, five official reproductions

- SitRep N°169 (30 Oct) raised Ituri's cumulative deaths 3,436 → 3,750 (highlights) after a
  harmonisation covering 97% of the province's health zones; N°170 (31 Oct) reverted. The block
  has now been out of the count for **forty-eight** reporting days.
- **Ituri's organic trajectory has run past the harmonised figure by +409 with no step change** —
  4,104 (13 Dec), 4,123, 4,137, 4,144, 4,151, **4,159 (18 Dec)** against the 3,750 highlighted on
  30 Oct. Monotonicity is asserted day by day.
- **Five independent official reproductions of the series are now on record**, two of them inside
  this window and one of them of the **anchor row itself**, all asserted in code: the WHO Member
  State deck (7 Dec national), ECDC's 10 December update (8 Dec national **and** Ituri), ECDC's
  **17 December** update (15 Dec national **and** Ituri 4,137), and **WHO's 18 December totals
  13,566 / 6,800**.
- If the block were real, ever-reported deaths at the anchor would be 6,800 + 314 = **7,114** and
  the series would carry 6,800/7,114 = **0.9559** of them. That is the floor of `harm_D`, and this
  round's prior raises its lower bound to 0.975, well clear of it.

### 4.3 Post-mortem swabbing of death alerts — measurably better, with one selection trap

**The falsifiable test.** A community death enters the series only as a death confirmed by
post-mortem swab, so on any reporting day the national narrated swab total must be at least the
day's confirmed community deaths. Computed on **narrated swabs only** — the imputations of §4.3b
are not used here:

| day | national narrated swabs | confirmed community deaths | verdict |
|---|---|---|---|
| 13 Dec | 153 | 29 | ok |
| 14 Dec | 43 | 26 | ok |
| 15 Dec | 68 | 19 | ok |
| 16 Dec | 152 | 20 | ok |
| 17 Dec | 149 | 14 | ok |
| 18 Dec | 65 | 22 | ok |

**ZERO failing days of six**, a second consecutive clean window. The **province screen** — a
province-day whose narrated swabs fall below a quarter of its own burials that day — flags
**nobody** (it flagged North Kivu on one day last window). Both the test and the screen are
asserted in code.

| measure | 13–18 Dec | 6–12 Dec |
|---|---|---|
| Ituri swabs / handled alert | 368/437 = **0.8421** | 0.7378 |
| Ituri swabs / NEW alert | 368/387 = **0.9509** | 0.8430 |
| Ituri safe burials / handled alert | 353/437 = **0.8078** | 0.7061 |
| North Kivu swabs / NEW alert, **narrated days only** | 229/255 = **0.8980** | 0.7624 |
| North Kivu swabs / NEW alert, **imputed (headline)** | 329.5/408 = **0.8076** | 0.7624 |
| North Kivu safe burials / NEW alert | 341/408 = **0.8358** | 0.8729 |
| **Ituri + NK burials / alert** (Ituri handled + NK new, the same mixed basis as last round) | **694/845 = 0.8213** | 0.7953 |
| Haut-Uélé swabs / alert | 24/21 (kept out of the pool) | 26/29 (kept out) |
| Tshopo swabs / alert | 3/37 = **0.0811** | 0.0959 |
| Bas-Uélé swabs / alert | 6/23 = 0.261 (kept out) | 0.273 (kept out) |
| **Pooled (Ituri+NK+Tshopo), SCREEN, new-alerts-only, IMPUTED** | **700.5/882 = 0.7942** | **0.7478** |
| Pooled, narrated-days-only (no imputation) | 0.8230 | — |
| Pooled, strict-zero imputation | 0.6803 | — |
| Pooled, as-processed (backlog at face value) | 0.5631 | — |
| WHO national burial **completion per request** (weekly) | **no update, fifth round running** | 0.904 (wk 46) |

Reading:

- **Ituri improved by about 14% on both of its measures**, and its own stated completion rates
  (84%, 88%, 80.5%, 80%, 80%, 74.7%) reproduce burials/alerts to within 2 points on every day
  (asserted). Its post-mortem positivity falling to 6.7–7.2% on 17–18 December, below its own
  new-sample positivity for the first time, is independent evidence that the net widened rather
  than that the deaths stopped.
- **North Kivu's backlog is the clearest continuing deterioration**: alerts postponed at the end
  of the narrated days were 78, 99, 96 and **110**, a mean of 95.8 against 81.6 new alerts per
  day, with carry-overs of 83, 82, 101, 96 and 108. Last round's finding that the backlog cannot
  be resolved into "late but completed" versus "never reached" still holds, so only the second
  part belongs in this task.
- **Tshopo is still the worst province and still getting worse**: 3 swabs for 37 alerts, with **no
  complete safe burial at all on 13, 14 or 18 December**, 11 swab failures on 18 December, and
  (just after the anchor) 54 alerts with 48 postponements and no swab on 19 December.

### 4.3b The one new method choice: North Kivu's missing swab counts

North Kivu narrated a **swab count on only three of its five counted days** (13, 16, 17 Dec),
and the two days it did not are exactly the two worst — **15 December** (mid-strike: 45 burials
of 145 alerts processed, 99 postponed, "failures of post-mortem swabbing" named but not counted)
and **18 December** (the day after the strike was lifted: 90 alerts, 78 burials, "no body being
left unswabbed"). 14 December narrates no counts at all and is excluded entirely. Pooling only
the narrated days would read a **selection** as an improvement — the mirror image of last round's
denominator problem, and it is handled the same way, by reconstructing a like-for-like reading
from two explicit, named imputations that follow the narration:

```
NK_IMPUTE_FRAC["2026-12-18"] = 1.00    # "no body being left unswabbed" -> swabs = burials = 78
NK_IMPUTE_FRAC["2026-12-15"] = 0.50    # strike + named swab failures   -> swabs = 0.50 x 45 = 22.5
```

The headline pooled ratio is therefore **0.7942**, against **0.8230** with no imputation at all
and **0.6803** if both days are given zero swabs. The choice is worth about **±0.014 on
`rho_out`** and **±0.02 on the death factor** (sensitivity table, §6): narrated-days-only gives
`rho_out` 0.632 and a death factor of ×1.57; strict-zero gives 0.618 and ×1.59; the as-processed
reading gives 0.605 and ×1.60. It is stated rather than buried.

A second narration ambiguity is recorded and resolved in the open: 13 December is narrated as
"85 death alerts were received (83 of them carried over from the previous day)". Read literally
that makes **2** alerts new, which is incompatible with every other day of the window and with
the 78 alerts postponed on 12 December, so it is read — as on every other day — as 85 new **in
addition to** 83 carried over.

### 4.4 The zones with no service at all — what every ratio above is blind to

Every ratio in §4.3 conditions on an alert having been raised **and narrated by a province that
was reporting**. A health zone with no burial team, no testing and no narration contributes
*nothing* to either side. Inside this window:

- **The responder-pay strike suspended safe burials and contact tracing across North Kivu health
  zones, 14–17 December** — the province now carrying most new cases — and was lifted only on the
  evening of 17 December.
- **Zones drop out of Ituri's own contact-follow-up denominator.** On 18 December the Ituri figure
  covers **only 12 of its 28 affected health zones and excludes Bunia and Rwampara**; on
  19 December it covers 14, still without Bunia, with Nizi at 68.4%.
- **Haut-Uélé reports from 3 of its 13 laboratories (23.1%) on every single day**, and Rungu saw
  **12 of its 131 contacts (9.2%)** because 119 had moved away after armed exactions; Boma
  Mangbetu transmitted no follow-up data at all on 19 December.
- **Bas-Uélé, Nord-Ubangi and Sud-Ubangi carry no contact under follow-up at all.**
- **Three petrol-bomb attacks on Beni health facilities on 16 December**, and six burial-team
  members reported attacked in Ituri in the week to 21 December.
- The seven Ituri health zones cut off for about two weeks (Reuters, 10 Dec) fall mostly in the
  *previous* window and are not restated this round.

Net: the gap persists at about the same size, differently located. It is carried as the explicit
named parameter `ZONE_GAP_NOW`, **held at 0.10** — so family E contributes a **hold**, not a
further cut, because last round's median already prices a gap of that size. Pricing the Beni
strike again inside family E would double-count it: it is already measured inside families A and D
through North Kivu's own 15–17 December ratios.

### 4.5 Suspects never tested — the new level is confirmed, not a narration artefact

| day | validated | investigated | share | transferred | of investigated |
|---|---|---|---|---|---|
| 13 Dec | 435 | 369 | 84.8% | 202 | 54.7% |
| 14 Dec | 473 | 358 | 75.7% | 242 | 67.6% |
| 15 Dec | 556 | 434 | 78.1% | 284 | 65.4% |
| 16 Dec | 492 | 478 | 97.2% | 277 | 57.9% |
| 17 Dec | 459 | 379 | 82.6% | 261 | 68.9% |
| 18 Dec | 542 | 436 | 80.4% | 299 | 68.6% |
| **pooled** | **2,957** | **2,454** | **82.99%** | **1,565** | **63.77%** |

- **Investigation of validated alerts: 82.93% → 82.99%, i.e. flat.** Last round this leg was new
  and rested on four days, and the model recorded that it might be a change in INSP's narration
  convention rather than in practice. **Ten days at the same level settle that**: the level is
  real. Because it is already priced into `R_PREV`, the leg contributes a **hold** this round —
  the finding changes the *confidence*, not the *level*.
- **Referral improved**: 58.1% → **63.8%** of investigated suspects transferred, and end-to-end
  validated → isolated 52.4% → **52.9%**. Still about half of validated suspects never reach a
  centre. INSP names refusals of isolation and of transfer, suspects not transported, 12 suspects
  left unisolated in Tshopo on 13 December (38 over three days), and eight signalled at Bondo in
  Bas-Uélé not isolated and therefore not counted among the province's admissions.
- **The counterweight is unchanged and still strong**: the WHO deck's 98.9% of alerts investigated
  in the 21 days to ~2 December, on a denominator about eight times wider. INSP's own full funnel,
  published for the first time on 18 December, shows the scale difference: **5,361 alerts
  notified, 100% verified, 542 (10.1%) validated as suspected cases**. Both can be true.

### 4.6 National surveillance throughput

The national daily "X samples analysed" headline stopped after 5 December, so the test-coverage
indicator is built on the **Ituri + North Kivu** provincial totals, as last round. Days on which
**both** provinces publish an *analysed* count are 14–18 December (13 December publishes Ituri's
*received* count only); the six-day variant is printed and carried in the diagnostics.

| indicator | 13–18 Dec | 6–12 Dec |
|---|---|---|
| Ituri+NK samples analysed per confirmed case | **9.657** (6-day variant 9.261) | 7.814 (**+23.6%**) |
| Ituri+NK pooled positivity | **10.35%** | 12.80% |
| INSP contact follow-up (mean of daily rates) | **75.58%** | 80.91% |
| INSP contact follow-up (pooled) | 75.62% | 80.91% |
| investigation of validated alerts | **82.99%** | 82.93% |
| referral of *investigated* suspects | **63.77%** | 58.11% |
| end-to-end validated → isolated | **52.93%** | 52.36% |
| suspects in isolation/day (series column) | 1,109 | 1,051 |

Reading:

- **Test coverage is up sharply (+23.6%)** — throughput up and positivity down, so the net is
  materially wider per case found. Both the five-day and six-day readings agree, and dropping
  18 December's North Kivu spike (462 received, 435 analysed) leaves the ratio at 9.63.
- **Contact follow-up fell 5.3 points**, the largest single-window fall of the series, and the
  cause is named in the data: North Kivu 65.6% on 16 December (84% of the country's unseen
  contacts), **Beni at 32% on 17 December** with 2,293 contacts lost for more than 72 hours and
  the provincial rate reaching 86.5% once Beni is excluded. Recovery begins on 18 December
  (national 77.8%, Beni 43%) the day after the strike was lifted — part of this is therefore
  **delay**, which belongs to the late-reporting task, and the leg's weight of 0.25 and the
  damping both reflect that.
- **Laboratory throughput held in the two main provinces but failed in the small ones**:
  Haut-Uélé ran 3 of its 13 laboratories every day; Bas-Uélé declared 22 of 32 analysed samples
  invalid on 18 December with 21 more in report; Tshopo sampled 8 of its 31 suspected cases (26%)
  on 13 December and 6 of 24 on 16 December, and took no sample at all on 14 December.
- **Post-mortem samples still test positive far more often than samples from the living in North
  Kivu** — 26% against 19% (17 Dec) and 26% against 18% (18 Dec) — INSP's own evidence that a
  large share of infections is ascertained only at or after death. In **Ituri** the relationship
  has **inverted** (7.2% and 6.7% on deaths against 10.3% and 11.5% on new samples), which is what
  a province swabbing 0.95 bodies per new alert should look like.

### 4.7 Signals the permitted evidence does not let me assess

- **The never-alerted stage** — the share of true BDBV deaths that never generate a death alert at
  all — still has **no direct measurement with a denominator**. Family E's size (0.10) remains a
  judgment, not a measurement.
- **Whether the North Kivu backlog is delay or loss** still cannot be settled.
- **How much of the contact-follow-up fall is recoverable** cannot be settled either: 18–19
  December show partial recovery, but 2,293 Beni contacts lost for more than 72 hours is a
  quantity that does not come back.
- **No serosurvey, capture–recapture study or community mortality survey** exists for this
  outbreak (re-checked on the web at this cutoff), and **no refreshed health-worker case-fatality
  count** has been published since Africa CDC's end-October figures, so `c_true`'s internal lower
  anchor is eight weeks stale.
- **Asymptomatic / paucisymptomatic infection** is not measurable here; it is why both live
  external anchors — stated on *infections* — are treated as **upper** bounds on the
  symptomatic-case multiplier.
- **Whether the Imperial 46% → 34% move of last round was real or presentational** is still open,
  because no new deck was published. It simply ages.

---

## 5. Parameters — every judgment call, its value and what it rests on

Each is (median, 5th, 95th). Changes against 2026-12-15 are stated explicitly.

| parameter | 2026-12-15 | **2026-12-22** | why |
|---|---|---|---|
| `f` true share of deaths outside the ETC/transit network | 0.665 [0.577, 0.750] | **0.666 [0.577, 0.750]** | derived as g + 0.048; g 0.6168 → 0.6177; offset held a fifth round |
| `rho_etc` capture of in-network deaths | 0.950 [0.888, 0.988] | **0.950 [0.888, 0.988]** | narration closes to within one unit on every day; held |
| `rho_out` capture of out-of-network deaths | 0.623 [0.432, 0.800] | **0.629 [0.432, 0.800]** | A +6.2%, D +3.3%, E hold, B hold; **damped** (§5.2) |
| `resid` residual national reporting loss | 0.893 [0.795, 0.970] | **0.891 [0.795, 0.970]** | test coverage +23.6% against a 5.3-point contact-follow-up fall; investigation flat (§5.3) |
| `harm_D` count harmonisation | 0.998 [0.970, 0.9998] | **0.998 [0.975, 0.9998]** | 48 days out, Ituri +409 past, two more official reproductions, one of the anchor row |
| `pre_D` pre-declaration block, deaths | 0.986 [0.967, 0.996] | **0.987 [0.968, 0.996]** | same absolute block (91.1 deaths; 24.2–222.7) over a larger cumulative |
| `pre_C` pre-declaration block, cases | 0.989 [0.973, 0.997] | **0.990 [0.974, 0.997]** | same absolute block (143.6 cases; 39.9–368.7) |
| `c_true` true CFR among all symptomatic cases | 0.365 [0.265, 0.500] | **0.365 [0.265, 0.500]** | held for an eleventh round |
| `CFR_adj` (series basis) | 0.5130 [0.5077, 0.5266] | **0.5137 [0.5091, 0.5263]** | recomputed from the series at this anchor |
| external **case** factor 1/rho_C | 2.63 [1.60, 4.20] | **2.63 [1.60, 4.20]** | Imperial unchanged (no new deck); epiforecasts 2.106 → 2.121 |
| external **death** factor 1/rho_D(series) | 2.17 [1.21, 3.78] | **2.15 [1.19, 3.90]** | recomputed on the refreshed epiforecasts build |
| external death temper | 0.28 | **0.32** | the build refreshed and its diagnostics improved materially |
| external case temper | 1.0 | **1.0** | unchanged |

### 5.1 `f` = 0.666 [0.577, 0.750] — **derived**, not typed

`F_MED = round(g + F_OFFSET, 3)` with `F_OFFSET = 0.048` held, so f = 0.617722 + 0.048 = 0.666.
Because `rho_out < rho_etc`, the **observed** community share is a *lower* bound on the true
share — the missed deaths are disproportionately the outside ones — so the median sits above `g`.

The offset is held for a fifth round because the counterweight is **sized directly** rather than
argued: North Kivu's death-alert origin breakdown now puts **54.5% of new death alerts in
health-care establishments** across three days of this window. A death of a known patient in a
non-compliant facility is labelled a community death but is **counted**, so the true
outside-the-network share cannot sit far above the observed one. Pushing f up: the WHO deck's
~70%; Mandima's >300/511; the Beni morgue's 98 bodies against 26 places; the IRC survey's 44.7%
who delayed or avoided care and 14.4% who would call the alert line. Pushing f down: WHO's
six-in-ten, repeated nationally on 20–21 December, now lands *on* `g`; North Kivu's 26 November
order suspending wakes and capping burial attendance; Bunia's "village approach". These are
judged to offset, and the deck's 70% is carried by the **upper bound (0.750)**. At f = 0.700 the
death factor moves ×1.57 → ×1.58 and the case factor ×2.28 → ×2.30 (§6).

**The pro-cyclicality caveat recorded in earlier rounds still applies**: deriving f from g is
mildly pro-cyclical because g falls when `rho_out` falls. This round g rose while `rho_out` also
rose, so the drift mildly amplifies the move — by +0.001 on f, worth less than ×0.01 on either
factor.

### 5.2 `rho_out` = 0.629 [0.432, 0.800] — four families, explicit weights, same damping

```
A  swab per NEW alert, screen-consistent, NK imputed (the like-for-like cross-round reading):
      target = (O_PREV / POOL_PREV_SCREEN) x POOL_NOW
             = (0.623 / 0.74781) x 0.79422 = 0.83311 x 0.79422 = 0.66167         w = 0.40
D  burials per alert, Ituri (handled) + North Kivu (new) -- the same mixed basis as last round:
      target = 0.623 x (0.82130 / 0.79528)                      = 0.64338        w = 0.25
E  zones with NO burial / testing service at all:
      target = 0.623 x (1 - 0.10) / (1 - 0.10)                  = 0.62300        w = 0.25
B  WHO completion per REQUEST: no update for a FIFTH round -> HOLD = 0.623        w = 0.10
C  Reuters / Bunia: 707/1,077 = 0.6565 local, x (0.34/0.46) = 0.4853 national-equivalent,
                    on a measure that is itself an UPPER bound -> low tail stays open

weighted target = 0.40x0.66167 + 0.25x0.64338 + 0.25x0.62300 + 0.10x0.62300 = 0.64362
adopted = O_PREV x (target / O_PREV) ** RHO_OUT_DAMP
        = 0.623 x (0.64362 / 0.623) ** 0.30 = 0.623 x 1.00983 = 0.629
```

**`RHO_OUT_DAMP = 0.30` is held for a third round**, for the same two checkable reasons: the
estimand is cumulative and this window's 202 deaths are 3.0% of the 6,800 cumulative the
reporting rate is about; and one window is not a trend. Holding it means the damping is not a
free knob tuned to this round's direction — it damped a rise two rounds ago, a fall last round,
and a rise now. The undamped target would give 0.644 and a death factor of ×1.55.

**`ZONE_GAP_NOW` is held at 0.10** (§4.4), so family E is a hold. Family A's input is the imputed
pool (§4.3b); the alternatives are in §6.

Bounds: **held at [0.432, 0.800]** for cross-round comparability. The lower bound is not raised
even though the measured ratios rose, because the Reuters national-equivalent bound is unchanged
at 0.485 (the Imperial ratio it scales by has not moved), the North Kivu backlog is still growing,
and the zone-service gap is still unquantified. The upper bound is not raised either, even though
Ituri now measures 0.951 swabs per new alert and Haut-Uélé 24 swabs on 21 alerts, because those
are two provinces out of eight and the pooled national reading is 0.794.

Cross-checks printed by the model:

- **Internal-consistency inversion** (cumulative): `rho_out = [g/(1−g)]·[(1−f)/f]·rho_etc`
  = (0.61772/0.38228)·(0.334/0.666)·0.950 = **0.770**. Essentially unchanged for an eighth round
  and still a **standing tension** ~0.14 above the prior median: the inversion assumes the two
  channels differ only in capture, whereas the out-of-network pool also contains deaths of
  already-known confirmed patients (counted without a post-mortem swab), which biases it upward —
  and North Kivu's alert-origin breakdown now puts that contamination at **54.5%** of new alerts.
  Reported, not adopted. The incident-window version gives 0.872, which rose with the community
  share.
- **Posterior closure**: the posterior `rho_D` implies `(1−f)rho_etc + f·rho_out = 0.7230`, i.e.
  `rho_out = 0.609` at the prior `f` and `rho_etc` — close to the 0.629 prior median, so the
  likelihoods are not fighting the mechanism.
- **Floor**: Mongbwalu retrospective record review, 57/102 = 0.559.
- **External benchmark**: Dalziel et al. 2018, 0.27–0.68 early, ≥0.83 by ~6 months.

### 5.3 `resid` = 0.891 [0.795, 0.970] — a damped, weighted three-leg cut

`resid` covers provinces or pillars not transmitting, **suspects never tested**, and records
never consolidated into the national series. It **excludes** the Ituri harmonisation block, which
`harm_D` carries separately, so the two are not double counted.

```
loss_prev = 1 - 0.893 = 0.107

test-coverage leg (RESID_TEST_ALPHA = 0.30, held):
    1 - 0.107 x (7.8136 / 9.6572) ** 0.30 = 1 - 0.107 x 0.93842 = 0.89959        w = 0.45
contact-follow-up leg:
    1 - 0.107 x (1 - 0.75583) / (1 - 0.80914) = 1 - 0.107 x 1.27933 = 0.86311    w = 0.25
investigation-completeness leg (RESID_INV_ALPHA = 0.30, held):
    0.893 x (0.82989 / 0.82926) ** 0.30 = 0.893 x 1.00023 = 0.89321              w = 0.30

calibrated = 0.45x0.89959 + 0.25x0.86311 + 0.30x0.89321 = 0.88856
damped (RESID_DAMP = 0.50) toward the previous value:
    0.893 + 0.50 x (0.88856 - 0.893) = 0.89078  ->  0.891
```

**Why the test-coverage leg does not win outright.** +23.6% is the largest single-indicator move
of the series, but the exponent α = 0.30 encodes that samples per case is a *proxy* for the width
of the net, not a measurement of ascertainment: a fall in cases raises it mechanically. At α = 1.0
the leg would be 0.9316 and `resid` 0.905.

**Why the contact-follow-up leg stays down-weighted to 0.25.** Unchanged from every previous
round: the rate is measured on contacts *already listed*, the narrowest denominator in
circulation, and Africa CDC's 27%-ever-listed figure makes the denominator problem explicit. It
is also partly **delay** — the strike was lifted on 17 December and 18–19 December already show
recovery — and delay belongs to the late-reporting task.

**Why the investigation leg is a hold.** It is specified multiplicatively against the *previous*
measured level, so a flat indicator contributes `R_PREV` exactly. What changed is the confidence,
not the level: ten consecutive days at ~83% rule out last round's "it may be a narration
convention", which is why the leg keeps its weight of 0.30 rather than being cut back.

- **Improving**: Ituri+NK samples per confirmed case +23.6% with positivity down 2.4 points;
  referral of investigated suspects 58.1% → 63.8%; 19 health zones past 42 days without a case;
  Sud-Ubangi at 87 days and Bas-Uélé at 70 days without one; the strike lifted on 17 December.
- **Deteriorating**: contact follow-up −5.3 points with North Kivu at 65.6% and Beni at 32%;
  2,293 Beni contacts lost for more than 72 hours; Haut-Uélé at 3 of 13 laboratories every day;
  Bas-Uélé declaring 22 of 32 analysed samples invalid on 18 December; Tshopo sampling 26% of its
  suspected cases and leaving 11 suspects unisolated in Kabondo as of 18 December; three arson
  attacks on Beni facilities on 16 December.

Bounds **held at [0.795, 0.970]**: the lower bound is not raised with the improving test coverage
because the contact and small-province failures are real, and the upper is not pulled in because
the WHO deck's 98.9% and the testing widening are genuinely positive.

### 5.4 `harm_D` = 0.998 [0.975, 0.9998]

- **Forty-eight** consecutive reporting days with the +314 Ituri block out of the count.
- **Ituri's organic trajectory is +409 past the harmonised figure** (4,159 at 18 Dec against the
  3,750 highlighted on 30 Oct), with no step change on any of the six narrated days.
- **Two further independent official reproductions of the series inside the window**, one of them
  of the **anchor row itself**: ECDC's 17 December update (15 Dec national **and** Ituri 4,137) and
  WHO's 18 December totals of 13,566 / 6,800. That is why the lower bound tightens 0.970 →
  **0.975**, now comfortably above the 0.9559 that a wholly-real block would imply.

Kept below 1.000 because suspected cases and deaths are still reported as temporarily excluded
pending data standardisation; because Ituri's 493 "to be allocated" confirmed deaths have not
moved since 16 October; because four different national tallies circulated for 14–21 December,
two of them undated; and because ECDC still describes the figures as under continuous review and
harmonisation. The median of 0.998 corresponds to ever-reported deaths of 6,800/0.998 = **6,814**,
i.e. about **one twenty-third** of the block (or an equivalent amount of unconsolidated data
elsewhere) still treated as real. The posterior effect is bounded: case factor ×2.28 at
`harm_D` = 0.9998, ×2.29 at base, ×2.34 at 0.9558; death factor ×1.56–×1.57 throughout.

### 5.5 `c_true` = 0.365 [0.265, 0.500] — held for an eleventh round

- Under-ascertainment-**adjusted** BDBV CFR (the only benchmark that *is* `c_true`): 31.4%
  pre-intervention, 25.1% post (EID 2026). Pooled historical BDBV 32.8% (25.8–40.2).
- Internal anchor, **still not refreshed in eight weeks**: Africa CDC's end-October health-worker
  figures — the best-ascertained, earliest-treated subgroup — 63/397 = 15.9%. Re-checked on the
  web at this cutoff: no December health-worker death count has been published. A **lower** bound,
  carried by the 0.265 tail.
- **Upper side**: epiforecasts' structural infection CFR is now 0.45–0.57 (60% CrI), still above
  the whole published BDBV benchmark range, so it is admitted at the `hi` bound only.
- **The cross-province corroboration holds and strengthens.** At this anchor Ituri's confirmed CFR
  is **47.8%** and North Kivu's **57.0%**, while the WHO/Imperial deck puts North Kivu's infection
  ascertainment at **25%** against Ituri's **48%**. The province detecting fewer infections is the
  one with the higher apparent CFR — exactly the mechanism `c_true / CFR_adj` encodes.
- **Coherence check, and it lands with room to spare.** Imperial's 34% applied to this anchor
  implies **39,900 infections**; this model's death channel implies (6,800/0.998)/0.636 =
  **10,716** true deaths; the implied **infection fatality ratio is 10,716/39,900 = 0.2686**. A
  symptomatic-case CFR must sit at or above the infection fatality ratio, and 0.365 does, with an
  implied symptomatic fraction of infections of 0.736. The model asserts this and prints `OK`.
- **The new care-seeking evidence argues `c_true` is lower than 0.365**, i.e. that the case factor
  is **understated** here: the IRC Beni household survey's 44.7% who delayed or avoided care and
  **14.4% who would call the alert line**, the 51.5% who would self-present without calling, the
  11 suspects unisolated in Kabondo, half of validated suspects never reaching a centre, and North
  Kivu's post-mortem samples testing positive 1.4 times as often as samples from the living. None
  of this measures *fatality*, so the parameter is held and the argument is carried as an
  asymmetry in §8 rather than as a point move. At the pooled BDBV 0.328 the case factor is ×2.46;
  at the EID adjusted 0.314 it is ×2.52.

### 5.6 External likelihoods

**Case** (on 1/`rho_C`, full weight): **2.63 [1.60, 4.20]**, by the same blend as last round, with
the live weight itself a named parameter (`EXT_C_W_LIVE = 0.70`, held):

```
live anchors (both UPPER bounds on the symptomatic factor, because stated on INFECTIONS)
    WHO CC Imperial College London + INRB, deck of 11 Dec, estimates as of 2 Dec, UNCHANGED:
        national patch fit   1/0.34 = 2.941   national single fit 1/0.40 = 2.500
        geometric mean                        = 2.712
    epiforecasts, REFRESHED to 12 Dec, log-central of the 60% CrI:
        sqrt(23,042 x 34,069) / 13,210 = 28,018 / 13,210      = 2.121   (was 2.106)
    mean of the two                                           = 2.416   (was 2.409)
stale official statements
    WHO 3-4x (28 Aug, 129 d)  Africa CDC 3x (2 Sep, 108 d)  Yap Boum 2.5-3.3x (21 Aug, 120 d)
    mean                                                      = 3.133
blend, 0.7 live / 0.3 stale:  0.7 x 2.416 + 0.3 x 3.133       = 2.632
adopted: 2.63  (2.63 last round)
```

**Why the geometric mean of the deck's two national fits is retained.** The deck reports two
national fits and does not say which to prefer; the likelihood is on the log scale, so their
geometric mean is the natural centre, and it also sits close to the deck's own case-weighted
provincial aggregate (×2.57). Both endpoints are carried in the sensitivity table: at 2.94 the
case factor is ×2.34, at 2.50 it is ×2.24, against the published ×2.28.

**Bounds held** at 1.60 (the epiforecasts floor on *infections* is still ×1.5, and the symptomatic
factor must sit at or below the infection factor) and 4.20 (the stale official 3–4× keeps the tail
open). The case likelihood keeps full weight because it rests on two live sources, one of them
official and uncertainty-quantified, and because it is the only statement about the case stream.
Its Imperial component is now **16 days** behind the anchor, which is the main reason §8 flags it.

**Death** (on 1/`rho_D(series basis)`, tempered **0.32**): rebuilt on the refreshed epiforecasts
build, with geometric centres of the 60% interval because the likelihood is on the log scale:

```
median  sqrt(0.45 x 0.57) x sqrt(23,042 x 34,069) / 6,598 = 0.50646 x 28,018 / 6,598 = 2.15
lo 5%   0.40 x 19,562 / 6,598 = 1.19        hi 95%  0.63 x 40,869 / 6,598 = 3.90
```

The 13,210 confirmed cases of the 12 Dec cut-off are asserted against the repo series in code, and
the 6,598 deaths are read from the series for the same date because the page does not publish a
death count. **The temper is raised 0.28 → 0.32** because the build has refreshed, its convergence
diagnostics improved materially (joint bulk ESS 58 → 99 with 0 divergences, exports R-hat
1.748 → 1.123, deaths divergences 10 → 2), and the cut-off is now 6 days behind the anchor rather
than 8. It is **not** raised further, because the same four structural reasons still apply: the
cumulative infection count is prior-dominated; the structural infection CFR (0.45–0.57) still sits
above the whole published BDBV benchmark range, so the near-equality of case and death
ascertainment it implies is an identifying assumption, not a measurement; the page reports no
stream-specific ascertainment fraction; and it is not independent of the case likelihood. Turning
it off entirely gives ×2.28/×1.56 and full weight gives ×2.30/×1.59, so the choice is not
load-bearing.

---

## 6. Result, and how the CSV values follow

```
deterministic medians            rho_C = 0.4605 (×2.17)   rho_D = 0.6474 (×1.54)
Monte-Carlo, likelihoods OFF     rho_C = 0.4536 (×2.20)   rho_D = 0.6453 (×1.55)
Monte-Carlo posterior            rho_C = 0.4376 (×2.28)   rho_D = 0.6358 (×1.57)   ESS 273,082/300,000
```

Deterministic arithmetic, reproducible by hand from the medians in §5:

```
channel mix = (1 − 0.666)×0.950 + 0.666×0.629 = 0.317300 + 0.418914 = 0.736214
rho_D       = 0.736214 × 0.891 × 0.987                          = 0.647439
CFR_adj(ER) = 0.5137 / 0.998                                    = 0.514724
rho_C       = (0.365 / 0.514724) × 0.647439 × (0.990 / 0.987)   = 0.460506
```

(The Monte-Carlo medians sit below the deterministic ones because the priors are asymmetric on the
logit/log scales; both are printed.)

The CSV rows are the **posterior quantiles** of `rho_C` and `rho_D` at the 5th, 10th, …, 95th
percentiles, rounded to 3 dp, with `underreporting_rate = 1 − reporting_rate` and
`underreporting_factor = 1 / reporting_rate` computed **from those rounded values** and with the
tails reversed (both transforms are decreasing). No forecast value is typed into any script.
Worked examples:

```
cases   rho_C  5th 0.3216 -> 0.322   50th 0.4376 -> 0.438   95th 0.5917 -> 0.592
        underreporting_rate   lo90 = 1 - 0.592 = 0.408   median = 1 - 0.438 = 0.562
        underreporting_factor hi90 = 1/0.322  = 3.11     median = 1/0.438  = 2.28
deaths  rho_D  5th 0.5119 -> 0.512   50th 0.6358 -> 0.636   95th 0.7571 -> 0.757
        underreporting_rate   lo90 = 1 - 0.757 = 0.243   median = 1 - 0.636 = 0.364
        underreporting_factor hi90 = 1/0.512  = 1.95     median = 1/0.636  = 1.57
```

### Why cases and deaths differ, and why both moved this round

The delay-adjusted fatality among **ascertained** cases is 0.5137 on the series basis and 0.5147
on the ever-reported basis — about **1.41×** the assumed true CFR among all symptomatic cases
(0.365), unchanged from last round. That ratio *is* the case/death ascertainment gap: a
confirmed-case series whose members die at 1.41 times the population rate is one that is missing
the milder half of the disease.

Mechanistically the asymmetry is structural: deaths have a dedicated **active** detection arm —
death alert → safe-and-dignified burial → post-mortem swab — with no counterpart for mild living
cases, who are reached only if they present or if a contact investigation finds them. Within this
window the asymmetry is visible directly: 845 death alerts were processed by the burial pillars of Ituri and North
Kivu alone against 202 confirmed deaths nationally; North Kivu's post-mortem samples carried 26%
positivity against 18–19% among new living samples; INSP's own funnel shows 5,361 alerts notified
for 542 validated suspects on 18 December, of which only 436 were investigated and 299 reached a
centre; and the IRC's Beni survey puts the share of households that would call the alert line at
**14.4%**. The implied true CFR comes back at **0.346**, inside the pooled BDBV benchmark of
0.258–0.402, which is the model's main internal consistency check on the split. The cross-province
evidence holds: Ituri 47.8% confirmed CFR at 48% modelled ascertainment against North Kivu 57.0%
at 25%.

**Note the direction of this round's moves.** Raising `rho_out` and holding `resid` roughly flat
raises `rho_D` a little and, through the coherence identity, `rho_C` with it: the deterministic
`rho_C` rises 0.4594 → 0.4605 and the unweighted Monte-Carlo median 0.4528 → 0.4536. The published
case rate rises only 0.437 → 0.438, because the external case anchor is unchanged at 2.63 and
dominates. The death factor's move (×1.58 → ×1.57) is about three-quarters mechanism and
one-quarter the slightly heavier external death likelihood pulling the other way (at last round's
temper of 0.28 the death factor is also ×1.57, so the temper change is not load-bearing).

### Implied corrected totals (context only — the CSV reports rates and factors)

- **Cases**: 13,566 / 0.438 ≈ **30,998** (90% ≈ 22,918 – 42,101).
- **Deaths**: on the ever-reported base (6,800 / 0.998 = 6,814) ÷ 0.636 ≈ **10,716**. Read off the
  series anchor alone it is 6,800 / 0.636 ≈ 10,695.
- **Implied true CFR among symptomatic cases**: 10,716 / 30,998 = **0.346**.
- **Cross-check against the two live external anchors.** epiforecasts' 60% CrI on cumulative
  infections, scaled to this anchor (×13,566/13,210), is **23,663 – 34,987**, and 30,998 sits
  inside it (asserted). Imperial/INRB's 34% detection applied to this anchor gives **39,900
  infections** (the single fit's 40% gives 33,915), so the implied corrected *symptomatic* case
  total sits **22% below** the patch fit and **9% below** the single fit. Both inequalities are
  asserted in code, as is the requirement that the implied infection fatality ratio (0.269) not
  exceed `c_true`.

### Posterior sensitivity (full 120k-draw re-runs, `…_sensitivity.json`)

The BASE row reproduces the CSV (it prints ×2.29 against the published ×2.28, a 120k-vs-300k
Monte-Carlo difference at the last printed digit — the 300k posterior median is 0.4376 and the
120k one 0.4367).

| variant | case factor | death factor | implied true CFR |
|---|---|---|---|
| **BASE** | **×2.29 [1.69, 3.10]** | **×1.57 [1.32, 1.96]** | 0.346 |
| `harm_D` = 0.9998 (block spurious) | ×2.28 | ×1.57 | 0.346 |
| `harm_D` = 0.9558 (block wholly real) | ×2.34 | ×1.56 | 0.350 |
| `rho_out` at last round's 0.623 (hold) | ×2.29 | ×1.58 | 0.346 |
| `rho_out` at the undamped weighted target 0.644 | ×2.27 | ×1.55 | 0.344 |
| `rho_out` at family A alone (swab per new alert) 0.662 | ×2.24 | ×1.53 | 0.343 |
| `rho_out` at family D alone (burials per new alert) 0.643 | ×2.27 | ×1.56 | 0.345 |
| `rho_out` at family E alone (zone-service gap) 0.623 | ×2.29 | ×1.58 | 0.346 |
| **`rho_out` on the NARRATED-DAYS-ONLY pool (no imputation) 0.632** | **×2.28** | **×1.57** | 0.345 |
| **`rho_out` on the STRICT-ZERO imputation 0.618** | **×2.30** | **×1.59** | 0.347 |
| `rho_out` on the AS-PROCESSED pool (backlog at face value) 0.605 | ×2.32 | ×1.60 | 0.347 |
| `rho_out` at the Reuters/Bunia national-scaled bound 0.485 | ×2.49 | ×1.78 | 0.358 |
| `rho_out` at the Mongbwalu record review 0.559 | ×2.38 | ×1.67 | 0.351 |
| `rho_out` at WHO week-46 burial completion 0.904 | ×2.00 | ×1.29 | 0.324 |
| `rho_out` at its floor 0.432 | ×2.58 | ×1.87 | 0.364 |
| `resid` at last round's 0.893 (hold) | ×2.28 | ×1.57 | 0.345 |
| `resid` at the undamped calibration 0.889 | ×2.29 | ×1.58 | 0.346 |
| `resid` at the test-coverage leg alone 0.900 | ×2.27 | ×1.56 | 0.345 |
| `resid` at the contact-follow-up leg alone 0.863 | ×2.33 | ×1.62 | 0.349 |
| `resid` at the investigation leg alone 0.893 | ×2.28 | ×1.57 | 0.345 |
| `resid` at its lower bound 0.795 | ×2.46 | ×1.74 | 0.356 |
| `f` at last round's 0.665 | ×2.29 | ×1.57 | 0.346 |
| `f` at 0.700 (the WHO deck's ~70%) | ×2.30 | ×1.58 | 0.346 |
| `c_true` at the pooled BDBV 0.328 | ×2.46 | ×1.55 | 0.317 |
| `c_true` at the EID adjusted 0.314 | ×2.52 | ×1.55 | 0.309 |
| `c_true` at the epiforecasts structural 0.506 | ×1.80 | ×1.64 | 0.460 |
| external case likelihood off | ×2.22 | ×1.56 | 0.353 |
| external case median 2.94 (Imperial PATCH fit alone) | ×2.34 | ×1.59 | 0.340 |
| external case median 2.50 (Imperial SINGLE fit alone) | ×2.24 | ×1.56 | 0.350 |
| external case median 2.12 (epiforecasts alone) | ×2.04 | ×1.53 | 0.378 |
| external case median 2.42 (live anchors only, no stale blend) | ×2.21 | ×1.56 | 0.354 |
| external death likelihood off (temper 0) | ×2.28 | ×1.56 | 0.345 |
| external death temper 0.28 (last round's) | ×2.28 | ×1.57 | 0.346 |
| external death temper 1.0 (full weight) | ×2.30 | ×1.59 | 0.347 |
| both external likelihoods off | ×2.20 | ×1.55 | 0.353 |

Deterministic single-parameter sweeps (printed by the model) span ×2.99–×1.59 on cases as `c_true`
moves across its full benchmark range, and ×1.24–×1.88 on deaths as `rho_out` moves from WHO's
week-46 completion reading to its floor. `c_true` and `rho_out` remain the two parameters that
matter most; the three damping parameters and the North Kivu imputation are worth about ×0.02
each.

---

## 7. Comparison with the previous round (2026-12-15)

`prior_forecasts/` is not mounted in this run; the comparison is against
`forecasts/underreporting/2026-12-15_full.csv` in the repository.

| | 2026-12-15 (anchor 2026-12-12) | **2026-12-22 (anchor 2026-12-18)** |
|---|---|---|
| cases, reporting rate | 0.437 [0.322, 0.592] | **0.438 [0.322, 0.592]** |
| cases, factor | ×2.29 [1.69, 3.11] | **×2.28 [1.69, 3.11]** |
| deaths, reporting rate | 0.634 [0.511, 0.756] | **0.636 [0.512, 0.757]** |
| deaths, factor | ×1.58 [1.32, 1.96] | **×1.57 [1.32, 1.95]** |

**How the previous round compared with what has since been observed.** Last round made six live
bets; all six can now be scored.

1. **`harm_D` = 0.998 with the floor at 0.970 (the +314 Ituri block is spurious).** *Vindicated a
   fifth time, and more strongly than before.* Forty-eight days out; Ituri's organic trajectory
   now +409 past the harmonised figure; and two further official reproductions landed inside the
   window, one of them **of the anchor row itself**. The floor is tightened again to 0.975.
2. **`rho_out` cut to 0.623 on a flat measured channel plus negative structural evidence
   (cut-off zones, burial strikes, a permanent backlog).** *Half right, and the damping is what
   saved it.* The structural evidence did persist and spread — the strike moved from burials to
   contact tracing, the backlog grew to 110 postponed alerts, three facilities were firebombed —
   but the **measured** channel did not keep falling; it rose by 6% on the like-for-like pooled
   reading and by 14% in Ituri. Cutting the median by only 0.005 last round, rather than following
   the structural narrative, was the right call: a bigger cut would now have to be reversed.
3. **"The compositional risk — North Kivu's low ascertainment against Ituri's — is the first thing
   to re-test."** *Partly resolved, and in the better direction.* Ituri, which carries 64% of
   cumulative cases, measurably improved on both channels; North Kivu improved on swabs per new
   alert but lost its contact-tracing coverage to the strike. No refreshed provincial model
   estimate exists to re-test the Imperial 25% / 48% split directly.
4. **`resid` cut to 0.893 on a new investigation-completeness leg (100% → 82.9%) that rested on
   four days.** *Right, and now confirmed.* Ten days at 82.9–83.0% rule out the narration-
   convention explanation the model flagged. The leg is therefore kept at weight 0.30 and
   contributes a hold.
5. **"The Beni *ville morte* of 16 December falls just after the anchor. If it becomes a sustained
   withdrawal of community cooperation in the province now carrying most cases, the next round's
   window will measure it on both channels, and both medians should fall again."** *Half right,
   and the mechanism was different from the one expected.* What hit North Kivu inside this window
   was not the shutdown but the **responder-pay strike**, and it hit **contact tracing** far
   harder than burials (follow-up to 65.6% provincially and 32% in Beni, against burials per new
   alert falling only 0.873 → 0.836). The death median did not fall, because Ituri's improvement
   outweighed it.
6. **"The Imperial move is one source and one month… the first thing the next round should
   re-test, against both the January deck and any refreshed epiforecasts build."** *Half
   resolvable.* No new deck exists (the series was re-checked and only a governance deck and a
   pandemic-preparedness deck were published in December), so the Imperial anchor simply aged by
   a week. epiforecasts did refresh, and its implied case multiplier barely moved (2.106 → 2.121),
   which is mild independent evidence that the Imperial patch fit's 34% is the outlier rather than
   the new normal.

**What I changed, and why**

1. **Raised `rho_out` 0.623 → 0.629**, on a +6.2% like-for-like pooled swab ratio and a +3.3%
   burials-per-new-alert reading, with the same held damping of 0.30 and with families E and B
   both contributing holds.
2. **Added two named imputations for North Kivu's missing swab counts** (§4.3b), because the three
   days it stopped narrating swabs were its three worst and the headline rule would have read a
   selection as an improvement. Both alternatives are in the sensitivity table and the choice is
   worth about ×0.02 on the death factor.
3. **Cut `resid` 0.891 from 0.893**, netting a +23.6% test-coverage improvement against a
   5.3-point contact-follow-up fall, with the investigation leg contributing a hold.
4. **Tightened `harm_D`'s floor 0.970 → 0.975** on the two new official reproductions, one of them
   of the anchor row.
5. **Rebuilt the external death likelihood on the refreshed epiforecasts build** (2.17 → 2.15,
   bounds 1.19–3.90) and **raised its temper 0.28 → 0.32** on materially improved convergence
   diagnostics and a fresher cut-off.
6. **Held `f`'s offset, `rho_etc`, `c_true`, the external case anchor and temper, the live weight,
   the zone-service gap and every prior bound except `harm_D`'s floor**, so that this round's move
   is attributable to two named changes rather than to a general re-tuning.

---

## 8. Main uncertainties, with their direction

- **`c_true` still dominates the case factor**, and the new evidence is one-sided. Across its full
  benchmark range the case factor spans ×1.80 to ×2.52 in the full posterior and ×1.59 to ×2.99
  deterministically. The IRC Beni household survey — **44.7% delayed or avoided care, 14.4% would
  call the alert line, 51.5% would self-present without calling** — is the first quantified
  population-level care-seeking measurement of this outbreak, and it argues `c_true` is **lower**
  than 0.365 and the case factor therefore **understated** here. It is not used as a point move
  because it measures care-seeking, not fatality, and because its sample is purposive, unweighted
  and closed on 26 November. **If a refreshed health-worker case-fatality figure or a second
  care-seeking survey lands, that is the first thing the next round should act on.**
- **The Imperial anchor is ageing with no replacement.** Its estimates are as of 2 December and are
  now 16 days behind the anchor; no December deck refreshed them. The whole case factor moves by
  about ×0.05 either way between the patch fit alone (×2.34) and the single fit alone (×2.24), and
  epiforecasts' refresh moved its own multiplier by only +0.015, which is weak evidence that the
  34% was the outlier. A January deck is the first external thing to re-test.
- **`rho_out` dominates the death factor**, spanning ×1.29 to ×1.87 across its plausible readings,
  and the residual risk is genuinely **two-sided this round**: the measured ratios all improved and
  Ituri's post-mortem positivity has fallen below its living-sample positivity (arguing the death
  factor is overstated), while the North Kivu backlog grew to 110 postponed alerts, Tshopo took 3
  swabs on 37 alerts, and the Reuters bound of 0.485 is unchanged (arguing it is understated).
- **Is Ituri's improvement real or a reporting artefact?** It is the single biggest driver of this
  round's rise, it is narrated by one source (INSP's own provincial burial line), and its own
  stated completion percentages do reproduce it. The corroboration is indirect — falling
  post-mortem positivity — and the WHO per-request completion series that would settle it has had
  no update for five rounds. **This is the first thing the next round should re-test on the
  in-repo data.**
- **How much of the contact-follow-up fall is loss and how much is delay** cannot be separated:
  the strike was lifted on 17 December and recovery had begun by 18–19 December, but 2,293 Beni
  contacts lost for more than 72 hours do not come back. Delay belongs to the late-reporting task;
  only the permanent part belongs here, and the leg's weight of 0.25 encodes that judgment.
- **The never-alerted stage remains unmeasured.** `ZONE_GAP_NOW` = 0.10 is a judgment, not a
  measurement, and family E is worth about ×0.02 on the death factor at the margin and far more if
  the gap is really the size a zone-count-proportional reading would imply.
- **Count harmonisation is now a very small term.** The residual 0.002 covers the excluded
  suspected cases and deaths, Ituri's 493 unallocated deaths and the unreconciled tallies
  circulating in news copy.
- **Beni is the watch item for both channels.** The 16 December arson attacks, the morgue holding
  98 bodies against 26 places, the seven months of pay arrears behind the strike, and MSF's
  "never faced so much mistrust" all post-date or straddle the window's measurements. If Beni's
  cooperation does not recover with the pay settlement of 21 December, the next window will
  measure it on burials, on swabs and on contact tracing at once.

---

## 9. Self-check (executed by `…_selfcheck.py`, which re-reads the CSV from disk — 495 assertions, all passed)

- `reporting_rate` ∈ (0,1], `underreporting_rate` ∈ [0,1), `underreporting_factor` ≥ 1 on
  **every** column of **every** row.
- Per metric the three quantities are the same distribution under the stated transforms: for
  column index *i*, `underreporting_rate[i] = 1 − reporting_rate[18−i]` (tolerance 5e-4) and
  `underreporting_factor[i] = 1 / reporting_rate[18−i]` (tolerance 5e-3), checked for the median
  and all nine bound pairs — e.g. cases: median 0.438 → 0.562 and ×2.28; `underreporting_rate`
  lo90 0.408 = 1 − 0.592 (`reporting_rate` hi90); `underreporting_factor` hi90 3.11 = 1/0.322
  (`reporting_rate` lo90). Deaths: median 0.636 → 0.364 and ×1.57; `underreporting_rate` lo90
  0.243 = 1 − 0.757; `underreporting_factor` hi90 1.95 = 1/0.512.
- Ordering `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90` on all six rows.
- Exactly **6 rows**; header matches the contract exactly and is byte-identical to
  `2026-12-15_full.csv`; no `horizon` or `days_from_anchor` column; `country` = DRC on every row;
  `anchor_date` = 2026-12-18 matches the anchor **re-derived from the series inside the
  self-check**, as do the anchor counts (13,566 / 6,800); the final series row (2026-12-19) is
  confirmed to carry no cumulative confirmed case/death figure; rates to 3 dp and factor to 2 dp
  (checked digit by digit).
- Case/death difference justified in §6 and consistent in sign (`rho_C` < `rho_D` and the case
  factor above the death factor, both asserted in the model and re-asserted from the CSV).
- Every CSV value is a posterior quantile produced by
  `reasoning/code/2026-12-22_underreporting-full_model.py` — the self-check re-reads the stored
  posterior quantiles from the diagnostics JSON and confirms that each CSV figure is that quantile
  rounded. No forecast value is typed into any script, and the full-posterior BASE row of
  `…_sensitivity.py` reproduces the published medians and 90% bounds (×2.29 against ×2.28 at the
  last printed digit, a 120k-vs-300k difference).
- The implied corrected totals quoted in §6 are re-derived from the CSV median inside the
  self-check and agree with the diagnostics.
- Every current-outbreak figure traces to an in-repo file (`DRC_numerical_data_daily.csv` for all
  counts; the summary JSONs for the window indicators), and every web input is cited in §3 with a
  URL and a date, all published at or before 2026-12-22T00:58:00Z.
