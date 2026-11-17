# Current-underreporting nowcast — 2026 Bundibugyo outbreak, DR Congo

**forecast_date** 2026-11-17 · **information cutoff** 2026-11-17T00:00Z · **country** DRC
**anchor_date** 2026-11-14 · **anchor** 11,376 cumulative confirmed cases / 5,568 cumulative confirmed deaths

**Output** `forecasts/underreporting/2026-11-17_full.csv` (6 rows)
**Code**
`reasoning/code/2026-11-17_underreporting-full_model.py` (produces the CSV),
`reasoning/code/2026-11-17_underreporting-full_selfcheck.py` (re-reads and validates the CSV),
`reasoning/code/2026-11-17_underreporting-full_sensitivity.py` (full posterior re-runs),
with `…_cfr.json`, `…_diagnostics.json` and `…_sensitivity.json` written alongside.

| metric | reporting rate (median) | 90% interval | underreporting rate | **underreporting factor** | 90% interval |
|---|---|---|---|---|---|
| cases | 0.452 | 0.333 – 0.602 | 0.548 | **× 2.21** | 1.66 – 3.00 |
| deaths | 0.641 | 0.521 – 0.756 | 0.359 | **× 1.56** | 1.32 – 1.92 |

This is a **present-state nowcast keyed to `anchor_date`**: of all true BDBV cases (by symptom
onset) and deaths (by date of death) in DRC up to 2026-11-14, the share **ever** reported as
laboratory-confirmed, including reports that arrive after the anchor. It is *not* a four-week
forecast of counts, regime or spillover, and it is *not* the late-reporting task — reports
still pending are **not** underreporting here.

---

## 1. Frame and anchor

`anchor_date` is **derived in code, never asserted**: the latest date on or before the cutoff on
which `data/processed/DRC_numerical_data_daily.csv` reports cumulative confirmed cases or
deaths. That is **2026-11-14**, carrying both columns, which **agrees** with the runtime
contract (the model prints `AGREES`; had they differed the file would have won and this
paragraph would say so).

```
C_T = 11,376 confirmed cases       D_T = 5,568 confirmed deaths
crude CFR = 5,568 / 11,376 = 0.48945          (INSP SitRep N°184 prints 48.9%)
recovered (series, same date) = 3,083         suspected cases in isolation = 1,681
resolved-case CFR = 5,568 / (5,568 + 3,083) = 0.6436
outcome-known share = (5,568 + 3,083) / 11,376 = 0.7605
```

The series is monotone in both columns over all 174 usable rows and never has deaths above
cases (asserted in the model).

### 1.1 A gap-free window, for the first time in three rounds

The historical hole at **2026-11-02** (INSP published no SitRep for that reporting day;
the numbering runs N°171 → N°173) is now two weeks behind the anchor and is still handled by
interpolating the cumulative case curve onto a daily grid before differencing. **This round's
window 8–14 Nov has no gap at all**: all seven reporting days (SitReps N°178–N°184) are
narrated, and the model **asserts day-by-day** that the narrated split and the narrated
new-case count close *exactly* against the series on every one of them:

| reporting day | community (post-mortem swab) | in treatment/transit centre | total | series Δ deaths | narrated new cases | series Δ cases |
|---|---|---|---|---|---|---|
| 8 Nov (N°178) | 22 | 9 | 31 | 31 | 70 | 70 |
| 9 Nov (N°179) | 19 | 14 | 33 | 33 | 52 | 52 |
| 10 Nov (N°180) | 30 | 16 | 46 | 46 | 72 | 72 |
| 11 Nov (N°181) | 28 | 10 | 38 | 38 | 83 | 83 |
| 12 Nov (N°182) | 19 | 15 | 34 | 34 | 57 | 57 |
| 13 Nov (N°183) | 14 | 13 | 27 | 27 | 62 | 62 |
| 14 Nov (N°184) | 14 | 22 | 36 | 36 | 60 | 60 |
| **total** | **146** | **99** | **245** | **245** | **456** | **456** |

Nothing is imputed this round, which is a small but real improvement in the quality of the
window's arithmetic over the last two.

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
| 3 | 0.9805 | 0.4992 |
| 4 | 0.9748 | 0.5021 |
| **5** | **0.9690** | **0.5051** |
| 6 | 0.9633 | 0.5081 |
| 8 | 0.9516 | 0.5143 |
| 10 | 0.9399 | 0.5208 |

Delay inflates the apparent CFR by only 0.5051/0.48945 = **+3.2%** at this anchor (+3.3% last
round — the epidemic is large and flat, so recent cases are a small share of the cumulative).
The severity enrichment that drives the case estimate is therefore **not** a delay artefact.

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
script (`rho_D` 0.650354 → 0.650354 and the `rho_C` ratio 1.050105 against the `harm_D` ratio
1.050105 across 0.952 → 0.9997).

**(d)** Every judgment call is a named parameter elicited as (median, 5th, 95th) and sampled as
a two-piece ("split") normal on the logit scale (bounded) or the log scale (positive), so the
median **and both stated bounds** are reproduced exactly even when asymmetric. Three medians
are *derived* rather than typed: `f` = g + offset, and `pre_D` / `pre_C` from the
carried-forward absolute pre-declaration blocks over the current cumulative.

**(e)** 300,000 joint Monte-Carlo draws (seed 20261117). Two external statements enter as
tempered **importance weights on the joint draw** — never on one metric alone, which would
break the coherence identity. Effective sample size 270,751 of 300,000. `scipy` is not
assumed: the regularised incomplete gamma function is implemented in plain `math`.

---

## 3. Evidence read

**In-repo (the only source of current-outbreak figures)**

- `data/processed/DRC_numerical_data_daily.csv` — the reference series (and
  `…_metadata.json`, `outdated_INSP_reports.csv`).
- `data/spread-summaries/spread_summary.json` — INSP SitReps N°178–N°184 (reporting days
  8–14 Nov 2026): daily new confirmed cases by province, the daily split of confirmed deaths
  into *community deaths confirmed by post-mortem swab* and *deaths of confirmed cases in
  treatment centres*, cumulative national and provincial tables (national record row 0; Ituri
  row 1; North Kivu row 8); plus WHO external situation report 25 (data to 7 Nov).
- `data/context-summaries/context_summary.json` — the alert cascade, contact follow-up,
  provincial and pillar reporting completeness, laboratory outages, points of entry,
  absconding, strikes, insecurity, the Ituri "to be allocated" death backlog.
- `data/npi-summaries/npi_summary.json` — daily safe-and-dignified-burial alerts, burials
  carried out, bodies reached and bodies swabbed by province; IPC rings; security escorts.
- `data/pharma-summaries/pharma_summary.json` — reviewed; vaccination coverage bears on
  transmission, not on ascertainment completeness, so nothing from it enters the estimate.
- `data/web_research/{other_findings,effectiveness,acceptance,flexible}_summary.json` —
  **refreshed this round** (newest source date 2026-11-17): the reporting-discrepancy records
  (idx 93, idx 105), the six-month-mark coverage of 15–16 Nov, the Africa CDC briefing of
  13 Nov, the epiforecasts record, and the CFR/ascertainment benchmark literature.
- `data/processed/README_bdbv2026_mobility_data.md` and `data/raw/bdbv2026_mobility_data/` —
  reviewed; the mirror is a static snapshot (manifest `checked_at` 2026-07-27, matrices dated
  2026-03/04) and bears on spread, not on ascertainment completeness, so it enters nothing here
  beyond the general access picture.
- Prior rounds: `forecasts/underreporting/2026-11-03_full.csv`,
  `forecasts/underreporting/2026-11-10_full.csv`,
  `reasoning/2026-11-10_underreporting-full.md`,
  `reasoning/code/2026-11-10_underreporting-full_diagnostics.json` (used as a prior, not
  copied; `prior_forecasts/` is **not mounted** in this run — §7 compares against the in-repo
  files instead).

**Web (forecast context only; every figure cited with URL and date, all published ≤ cutoff)**

- epiforecasts **BVDOutbreakSize** rendered summary,
  <https://epiforecasts.io/BVDOutbreakSize/dev/estimates/summary> — build **last updated
  16 Nov 2026, data as of 9 Nov 2026** (accessed 17 Nov 2026). Cumulative infections
  19,915–23,745 (30% CrI), 18,079–26,500 (60%), 15,800–32,172 (90%); CFR 0.50–0.55 (30%),
  0.47–0.58 (60%), 0.41–0.63 (90%); 11,042 laboratory-confirmed cases at its cut-off — which
  matches the repo series for 2026-11-09 exactly (asserted in code). The page states infections
  are "roughly 1.4–2.9×" confirmed cases and reports **no stream-specific ascertainment
  fraction and no expected confirmed deaths**.
- WHO Secretariat, second IHR (2005) Emergency Committee report, published 28 Aug 2026
  (indicators to 12 Aug): *"the true size of the epidemic is 3 to 4 times larger than reflected
  by surveillance data"* — **94 days stale** at this anchor. A fresh search on 17 Nov 2026
  returned no third Emergency Committee and no newer official multiplier.
- Africa CDC via AP/ABC News, 2 Sep 2026, "the true number of cases may be three times the
  recorded figure" (76 days stale); Yap Boum (Africa CDC) via AP/The Canadian Press,
  21 Aug 2026, "30–40% of cases detected", i.e. ×2.5–3.3 (88 days stale). Both logged in
  `other_findings_summary.json` idx 1 with URLs.
- **Six-month-mark coverage, 15–16 Nov 2026** (`effectiveness_summary.json` idx 139):
  AP via ABC News <https://abcnews.com/International/wireStory/ebola-outbreak-remains-control-congo-6-months-response-138153553>
  and Medical Xpress <https://medicalxpress.com/news/2026-11-ebola-outbreak-congo-months-response.html>,
  both 15 Nov 2026 — containment measures including contact tracing and isolation remain
  inadequate; **Africa CDC puts 80% of new cases as detected outside health surveillance**.
  Al Jazeera, 15 Nov 2026, <https://www.aljazeera.com/news/2026/11/15/africa-cdc-says-ebola-outbreak-in-dr-congo-still-not-under-control>
  — **>80% of new cases outside contact lists and >65% of deaths in the community outside
  health centres**. *No agency restated a case multiplier at this natural moment.*
- Xinhua, 13 Nov 2026 (Africa CDC online media briefing, Landry Dongmo Tsague): security
  incidents are undermining community participation in identifying and tracing contacts;
  attacks on burial teams are worsening gaps in contact listing and follow-up; **three
  confirmed cases went unaccounted for after fleeing burned treatment centres and health
  facilities** and surveillance teams could not trace the lost contacts.
- Actualite.cd, 13–14 Nov 2026 (joint WHO / Congolese authorities press conference, Bunia,
  12 Nov): the response's incident manager Dr Steeve Ahuka links weak infection prevention and
  control in heavily used **private** facilities to high rates of community deaths; some
  community agents have **no phone or internet with which to send alerts**.
- Radio Okapi, 12 and 16 Nov 2026 (French): community resistance persists at Mambasa (Ituri)
  and Bafwasende (Tshopo); resistance in the PK 47 and PK 51 mining areas and vandalism against
  health facilities at Niania complicate surveillance and patient care.
- Outlook India, 16 Nov 2026: 11,376 confirmed infections and 5,568 deaths as of 14 Nov across
  68 health zones — matching the repo series exactly (`other_findings_summary.json` idx 105).
- ECDC public event page for the DRC outbreak,
  <https://www.ecdc.europa.eu/en/Ebola-virus-disease-outbreak-democratic-republic-congo-and-uganda>
  (retrieved 17 Nov 2026): data as of 8 Nov 2026 give Ituri 7,614 cases / **3,594 deaths** —
  the pre-harmonisation trajectory — and state that DRC's reported confirmed cases and deaths
  "are under continuous review and harmonisation".
- *Geographical*, 26 Oct 2026 (Olivia Acland),
  <https://geographical.co.uk/features/why-war-is-making-drc-ebola-outbreak-harder-to-stop> —
  an **anonymous** doctor suggesting counts are understated 3–4×, flagged unverified by the
  magazine. Almost no evidentiary weight; directionally consistent only.
- Research Square preprint, 10 Nov 2026, doi 10.21203/rs.3.rs-11498099/v1 — *"Working harder,
  losing ground: surveillance under epidemic load in the first three months of the 2026
  Bundibugyo outbreak"*: over 89 INSP reporting dates to 31 Aug 2026, alert volume rose 81% per
  30 days (IRR 1.81, 1.58–2.08) while alert-investigation coverage **fell** (OR 0.50,
  0.34–0.73), and sixteen multi-day reporting intervals contained 42% of cumulative reported
  case growth. Historical, not an anchor; it corroborates that coverage per unit workload is
  load-dependent and that reporting-interval structure shapes the administrative curve.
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

**Safety boundary.** Everything used is population-level surveillance and epidemiology. Sample
counts, test positivity and swab-per-alert ratios are used **only** as aggregate
surveillance-coverage indicators. No laboratory, diagnostic, clinical-management or other
protocol-like operational detail was searched for, opened, summarised, stored or used. One
item in `flexible_summary.json` (a bioRxiv assay-development preprint of 12 Nov 2026) is
operational laboratory methodology; it was deliberately **not** opened, summarised or used, and
nothing of that kind appears in the code.

---

## 4. The anchor window, signal by signal (8–14 Nov 2026)

All arithmetic below is executed in the model script and printed when it runs.

### 4.1 Death-location split — closes **exactly** on every one of the seven days

See the table in §1.1. Gap = 0 on deaths and 0 on cases, asserted in code.

- **Incident community share** = 146/245 = **0.5959**, against 0.6429 (1–7 Nov). Eleven-window
  history: 0.760, 0.683, 0.617, 0.629, 0.704, 0.644, 0.647, 0.600, 0.668, 0.643, **0.596** —
  the lowest reading, but only marginally below the 0.600 of 19–24 Oct, and the series keeps
  oscillating about a flat level. This model does not chase the weekly number.
- **Cumulative community-equivalent share** `g` = (0.6156591 × 5,323 + 146) / 5,568
  = 3,423.2 / 5,568 = **0.6148** (0.6157 at 5,323 deaths last round).
- The last two days of the window invert the usual pattern (13 Nov 14/27 community; 14 Nov
  14/36). North Kivu's 14 Nov burial breakdown explains part of it: of 53 safe burials, **nine
  were in the community, 42 in health-care establishments and two in treatment/transit
  centres**, and 183–252 of North Kivu's hospitalised patients a day are "managed in
  health-care establishments that are not Ebola treatment or transit centres". That middle
  category is counted but is not an ETC death, and it is growing.
- **External cross-check**: Al Jazeera (15 Nov 2026) reports "over 65 percent of deaths
  occurring in the community outside health centres" — *above* both g and the window's incident
  share, consistent with the sign of the `f` offset in §5.1.

### 4.2 The 29 October Ituri harmonisation — still out of the count, now **fourteen** days

- SitRep N°169 (30 Oct) raised Ituri's cumulative deaths 3,436 → 3,750 (highlights; 3,769 in
  the provincial table) after a harmonisation covering 97% of the province's health zones,
  taking the nation to 5,372 and the CFR to 51.6%; N°170 (31 Oct) reverted.
- Last round verified seven consecutive reporting days of reversion at the **Ituri** level.
  This round the reversion is verified for a further seven days at the **national** level:
  every daily series increment of 8–14 Nov equals the narrated national daily deaths (§1.1), so
  the +314 block is in none of them. Ituri's own trajectory runs 3,594 (7 Nov) + 121 narrated
  = **3,715** at the anchor.
- **ECDC**, data as of 8 Nov 2026, carries Ituri 7,614 cases / **3,594** deaths — the
  pre-harmonisation trajectory, in an independent compilation.
- **Outlook India**, 16 Nov 2026, reports 11,376 / 5,568 as of 14 Nov — the circulating
  external tallies have now converged on the un-harmonised series. (In the first week of
  November they had not: Al Jazeera on 3 Nov carried 5,376 from Africa CDC data.)

If the block were real, ever-reported deaths at the anchor would be 5,568 + 314 = **5,882** and
the series would carry 5,568/5,882 = **0.9466** of them. That is the floor of `harm_D`.

### 4.3 Post-mortem swabbing of death alerts — the round's main deterioration

Ituri's published completion percentage and its published raw alert count **disagree** on
13 and 14 Nov (13 Nov: "13 alerts received and 16 carried over" against 67 burials at 59%;
14 Nov: "73 alerts including carry-overs" against 55 burials at 59%). The denominator is
therefore **derived from INSP's own completion percentage**, which the model asserts reproduces
the raw alert count within one on each of the five internally consistent days.

| measure | 8–14 Nov | 1–5 Nov | 25–31 Oct |
|---|---|---|---|
| Ituri swabs / burial alert | 316/653 = **0.484** | 0.653 | 0.633 |
| Ituri swabs / burial alert, *robust* (drops 10 and 13 Nov) | 277/438 = **0.632** | — | — |
| Ituri swabs / **body reached** | 137/176 = **0.778** | 0.893 (1 day) | 0.782 |
| Ituri safe burials / alert | 445/653 = **0.682** | 0.668 | 0.670 |
| Ituri swabs / **burial carried out** | 316/445 = **0.710** (robust 0.914) | 0.976 | — |
| North Kivu swabs / alert | 234/431 = **0.543** (robust 0.832) | 0.759 | 0.755 |
| Haut-Uélé swabs / alert | 33/45 = **0.733** | 0.688 | 0.920 |
| Tshopo swabs / alert | 1/42 = **0.024** | 0.300 | 0.081 |
| **Four-province pooled** | **584/1,171 = 0.499** (robust 534/793 = **0.673**) | **0.689** | 0.674 |
| WHO national burial **completion** (weekly) | 1,155/1,359 = **0.850** (30 Oct–5 Nov) | 0.872 | 0.932 (23–29 Oct) |
| National **death alerts** notified / day | **136.6** | 172 | — |

- The honest reading of the INSP swab ratio is a **bracket, not a point**: the entire measured
  collapse is carried by four narrated days whose internal arithmetic does not close (Ituri
  10 Nov, 16 swabs for 75 burials; Ituri 13 Nov, 67 burials with 23 swabs and 23 failures
  leaves 21 bodies unaccounted for; North Kivu 9 and 11 Nov, 4 and 7 swabs against 71 burials
  and 72 bodies taken care of). Dropping those four days gives 0.673 against 0.689 — a −2.3%
  move. Keeping them gives 0.499 — a −27.6% move. Both are reported and both enter the
  sensitivity table.
- **Burials per alert held flat in Ituri** (0.668 → 0.682) while swabs per burial fell
  (0.976 → 0.710 / 0.914): the loss is specifically in *swabbing bodies the teams did reach*.
  Ituri's published failure rate rose to **18–20%** on 9, 13 and 14 Nov (12% on 12 Nov),
  attributed to refusals and to intervention constraints.
- **Tshopo collapsed**: one swab for 42 death alerts, with whole days of total failure
  attributed to non-execution of the provincial decree (8–9 Nov) and to community and family
  resistance (12–14 Nov). **Bas-Uélé performed no safe burial at all** in the window; INSP
  records on 13 and 14 Nov "a complete gap in safe and dignified burial teams", "low reporting
  of community death alerts", and **four community deaths reported but not managed** by the
  burial teams. Those are the most direct statements yet about the *never-alerted* stage.
- **WHO's independent weekly completion measure fell again** (external situation report 25,
  data to 7 Nov): 93.2% (23–29 Oct) → 87.2% (26 Oct–1 Nov) → **85.0%** (30 Oct–5 Nov), with
  refusals up 75 → 113 and requests up 19% week on week. Provincially: Ituri 92.0%, Haut-Uélé
  87.1%, North Kivu 81.3%, **Tshopo 55.3%** (from 96.8%), Bas-Uélé 1 of 7. **Last round this
  measure moved opposite to INSP's swab ratios, which is why `rho_out` moved only +0.005; this
  round the two agree.**
- **Fewer bodies are entering the cascade at all**: national death alerts notified fell
  172/day → 136.6/day (−20.6%) while confirmed deaths rose to 35.0/day. At points of entry,
  **none** of the bodies intercepted in Ituri on 12, 13 or 14 Nov was swabbed or secured (0/4,
  0/2, 0/3).

### 4.4 National surveillance throughput — a much wider net at a lower yield

| indicator | 8–14 Nov | 1–7 Nov |
|---|---|---|
| samples analysed/day | **591.7** (614, 557, 603, 647, 602, 485, 634) | 460.7 (**+28.4%**) |
| pooled positivity | **11.0%** (456/4,142) | 13.7% |
| alerts notified/day (published days) | 3,894 (4,270 excluding the truncated 12 Nov) | 3,983 |
| alert verification | **99.6–100%** every day | 92.3–99.9% |
| validated suspects/day | **489** | 482 |
| **investigation of validated suspects** | **99.8%** (2,439/2,443; 4 left) | 99.3% |
| referral of investigated suspects | **49.8%** (1,684/3,381) | 60.8% |
| WHO 24-h isolation of investigated suspects | **51.0%** | 53.1% |
| WHO weekly contact follow-up | **80.6%** (to 69.8% on 7 Nov) | 85.3% |

Post-mortem samples continue to carry the highest positivity (North Kivu 15–27% among samples
taken from deaths against 4–12% among new living suspects; Ituri 19.2% among deaths against
12.0% among living suspects on 12 Nov) — INSP's own note that "a large share of infections is
ascertained only after death".

### 4.5 Reporting completeness, strikes, laboratories and insecurity — the counterweight

- **Provincial coverage of the national alert table**: six of eight affected provinces on
  11, 12 and 14 Nov, seven on 10 and 13 Nov. All of Haut-Uélé's alert indicators were carried
  as "not available" on 11 Nov and as zero on 12 Nov although the province transmitted contact
  data the same day; Nord-Ubangi's were carried as zero on 14 Nov although it reported 154
  contacts followed at 100%.
- **Laboratory outages**: Nord-Ubangi's Yakoma laboratory was non-operational on 14 Nov,
  blocking 51 pending samples, and **no sample at all could be taken in the province that day**;
  Bas-Uélé sent no sample to the Isiro laboratory; 118 of North Kivu's 250 samples were still
  being processed.
- **Contact follow-up on a moving denominator**: contacts under follow-up ran
  38,453 → 33,900 → 36,863 → 38,645 → 36,990 → 33,828 → **25,864**, a one-day loss of 7,964
  (−23.5%) driven by Ituri falling 11,510 → 5,298 (−54%). The published daily rates (79.2,
  79.7, 85.5, 80.9, 82.6, 83.8, 83.1) are therefore **not comparable with one another**; WHO's
  weekly measure is the comparable one and it fell 85.3% → 80.6%.
- **Insecurity**: Bafwasende (Tshopo) remained suspended on 8–9 Nov; at least 44 civilians were
  killed in Ituri by the ADF on 14 Nov; Africa CDC reports attacks on burial teams worsening
  gaps in contact listing (13 Nov) and three confirmed cases unaccounted for after fleeing
  burned treatment centres in Beni territory.
- **Care-seeking barriers persist**: about half of investigated suspects reached a centre on
  every day; four of Ituri's 129 admissions on 12 Nov arrived in an advanced phase; none of the
  suspected cases detected at any province's crossings was transferred on 14 Nov (0%
  everywhere); Tshopo's dominant community rumours remain "Ebola is a business", "Ebola does
  not exist", "Ebola is political", with a call at Bafwasende to burn the general referral
  hospital.
- **Data-consolidation flag**: Ituri's health-zone table of 12 Nov still carries **493 confirmed
  deaths "to be allocated"**, unchanged since 16 Oct — about 13% of the province's confirmed
  deaths cannot be attributed to a health zone. Those deaths *are* in the national count, but
  the backlog is what an unconsolidated reservoir looks like.

### 4.6 Signals the permitted evidence does not let me assess

- **The never-alerted stage** — the share of true BDBV deaths that never generate a death alert
  at all — still has **no direct measurement with a denominator**. Every ratio in §4.3
  conditions on an alert having been raised. This round gives the strongest *qualitative*
  statements yet (Bas-Uélé's "low reporting of community death alerts" and four community
  deaths reported but not managed; community agents without a phone or internet to send alerts,
  Actualite.cd 14 Nov) and the first *quantitative* hint (death alerts notified −20.6%), but no
  denominator.
- **No serosurvey, capture–recapture study or community mortality survey** exists for this
  outbreak (re-checked on the web at this cutoff; nothing published). The only record-review
  anchor remains the Mongbwalu retrospective (57 of 102 true deaths notified = 0.559).
- **Asymptomatic / paucisymptomatic infection** is not measurable here; it is why the
  epiforecasts *infection* multiplier is treated as an **upper** bound on the symptomatic-case
  multiplier.
- **Test positivity** is a coverage indicator only — the composition of who is sampled is not
  published, so a change in positivity cannot be decomposed into incidence versus net width.
- **Whether the four anomalous burial-reporting days are real** cannot be resolved from the
  summaries; the bracket is carried instead of a point.

---

## 5. Parameters — every judgment call, its value and what it rests on

Each is (median, 5th, 95th). Changes against 2026-11-10 are stated explicitly.

| parameter | 2026-11-10 | **2026-11-17** | why |
|---|---|---|---|
| `f` true share of deaths outside the ETC/transit network | 0.664 [0.577, 0.750] | **0.663 [0.577, 0.750]** | derived as g + 0.048; g 0.6157 → 0.6148; offset held |
| `rho_etc` capture of in-network deaths | 0.950 [0.888, 0.988] | **0.950 [0.888, 0.988]** | the split closes exactly on all seven days; held |
| `rho_out` capture of out-of-network deaths | 0.635 [0.450, 0.790] | **0.615 [0.430, 0.785]** | **the round's main move** — both burial measures now fall together (§4.3) |
| `resid` residual national reporting loss | 0.910 [0.815, 0.975] | **0.908 [0.810, 0.974]** | testing +28.4% at falling positivity and investigation 99.8% against provincial drop-outs, lab outages and follow-up 85.3% → 80.6% |
| `harm_D` count harmonisation | 0.988 [0.950, 0.9995] | **0.992 [0.952, 0.9997]** | the +314 block has been out of the count for fourteen reporting days and external tallies have converged on the series |
| `pre_D` pre-declaration block, deaths | 0.983 [0.960, 0.995] | **0.984 [0.962, 0.996]** | same absolute block (91.1 deaths; 24.2–222.7) over a larger cumulative |
| `pre_C` pre-declaration block, cases | 0.987 [0.967, 0.996] | **0.988 [0.969, 0.997]** | same absolute block (143.6 cases; 39.9–368.7) |
| `c_true` true CFR among all symptomatic cases | 0.365 [0.265, 0.500] | **0.365 [0.265, 0.500]** | held for a sixth round |
| `CFR_adj` (series basis) | 0.5037 [0.4973, 0.5207] | **0.5051 [0.4992, 0.5208]** | recomputed from the series at this anchor |
| external **case** factor 1/rho_C | 2.55 [1.58, 4.60] | **2.50 [1.57, 4.50]** | the live anchor fell 2.07 → 1.98; the six-month mark passed with no new official multiplier |
| external **death** factor 1/rho_D(series) | 2.19 [1.19, 3.92] | **2.13 [1.20, 3.76]** | rebuilt from the 16 Nov epiforecasts build (data to 9 Nov) |
| external death temper | 0.35 | **0.35** | ground (ii) *strengthened* (CFR 0.49–0.54 → 0.50–0.55); held |

### 5.1 `f` = 0.663 [0.577, 0.750] — **derived**, not typed

`F_MED = round(g + F_OFFSET, 3)` with `F_OFFSET = 0.048` held, so f = 0.6148 + 0.048 = 0.663.
Because `rho_out < rho_etc`, the **observed** community share is a *lower* bound on the true
share — the missed deaths are disproportionately the outside ones — so the median sits above
`g`. Al Jazeera's ">65% of deaths in the community" (15 Nov) sits above g and is consistent
with the sign.

The offset is held because the counterweight is unchanged in kind and this window makes it
visible: a death of a **known** patient cared for outside a standards-compliant structure is
labelled a community death but is *counted*, not missed — North Kivu buried 42 of 53 bodies in
health-care establishments on 14 Nov, and 183–252 of its hospitalised patients a day are
managed outside treatment/transit centres.

Pushing f up this round: three confirmed cases unaccounted for after fleeing burned treatment
centres in Beni (Africa CDC via Xinhua, 13 Nov); community resistance at Mambasa, Bafwasende
and the PK 47 / PK 51 mining areas with vandalism at Niania (Radio Okapi, 12 and 16 Nov); the
incident manager's attribution of high community-death rates to weak IPC in private facilities
(Actualite.cd, 13–14 Nov); and about half of investigated suspects failing to reach a centre on
every day of the window.

**A caveat I am recording rather than acting on.** When `rho_out` falls, g falls too for an
unchanged true f, so deriving f from g is mildly pro-cyclical: this round I cut `rho_out` *and*
let f drift down with g, which is the wrong sign in principle. The drift is −0.001, far too
small to matter (the posterior is identical to three decimals at last round's f = 0.664, see
§6), so I kept the rule rather than change the model mid-stream. If `rho_out` moves materially
again, the rule should be replaced by eliciting f directly.

### 5.2 `rho_out` = 0.615 [0.430, 0.785] — the round's main move

For the first time in four rounds the **two independent burial measurements point the same
way** (§4.3): INSP's provincial swab-per-alert ratios fell and WHO's national burial-completion
rate fell, with refusals up 75 → 113. Last round they disagreed, which is exactly why the move
then was only +0.005.

The size of the cut is set by the bracket, not by the headline number:

```
pooled swab/alert, FULL    0.689 -> 0.499   (-27.6% relative)
pooled swab/alert, ROBUST  0.689 -> 0.673   ( -2.3% relative)
WHO burial completion      0.872 -> 0.850   ( -2.5% relative)   [0.932 two weeks before]
national death alerts/day  172   -> 136.6   (-20.6% relative)
cut applied                0.635 -> 0.615   ( -3.1% relative)
```

The median lands just below the robust end, because the robust measure is the one whose
arithmetic closes, while the **lower bound is widened 0.450 → 0.430** to carry the full-pooled
reading (0.499, which on this prior's own calibration — the prior median has sat at about
0.92× the pooled measure — scales to roughly 0.46) *together with* a worse never-alerted stage.
The upper bound is trimmed 0.790 → 0.785.

Cross-checks printed by the model:

- **Internal-consistency inversion** (cumulative): `rho_out = [g/(1−g)]·[(1−f)/f]·rho_etc`
  = (0.6148/0.3852)·(0.337/0.663)·0.950 = **0.771**. Unchanged from last round, because g and f
  both moved by ~0.001 — i.e. the inversion carries no new information this week. It remains a
  **standing tension** ~0.15 above the prior median: the inversion assumes the two channels
  differ only in capture, whereas the out-of-network pool also contains deaths of already-known
  confirmed patients (counted without a post-mortem swab), which biases it upward. Reported,
  not adopted. The **incident-window** version of the same inversion did move, 0.870 → **0.712**,
  which is the direction of the cut.
- **Posterior closure**: the posterior `rho_D` implies `(1−f)rho_etc + f·rho_out = 0.7169`,
  i.e. `rho_out = 0.5985` at the prior `f` and `rho_etc` — close to the 0.615 prior median, so
  the likelihoods are not fighting the mechanism.
- **Floor**: Mongbwalu retrospective record review, 57/102 = 0.559.
- **External benchmark**: Dalziel et al. 2018, 0.27–0.68 early, ≥0.83 by ~6 months.

### 5.3 `resid` = 0.908 [0.810, 0.974] — held to within a rounding step

`resid` covers provinces or pillars not transmitting, suspects never tested, and records never
consolidated into the national series. It **excludes** the Ituri harmonisation block, which
`harm_D` carries separately, so the two are not double counted.

The two sides of this window point opposite ways, and strongly:

- **Improving**: testing throughput **+28.4%** (591.7 samples/day, the outbreak's best reading)
  at positivity down 2.7 points to 11.0% — the most direct available indicator of the "suspects
  never tested" component; investigation of validated suspects essentially complete at 99.8%
  (four suspects left uninvestigated in five days); alert verification 99.6–100% on every day;
  alert and validated-suspect volume flat.
- **Deteriorating**: the national alert table covered six of eight provinces on three of five
  days, with Haut-Uélé's and Nord-Ubangi's alert indicators carried as zero or "not available"
  on days when those provinces demonstrably *were* reporting other pillars; Nord-Ubangi's
  laboratory went down on 14 Nov with no sample taken in the province at all; WHO's weekly
  contact follow-up fell 85.3% → 80.6%; referral of investigated suspects fell 60.8% → 49.8%.

Referral is weighted **lightly here** because a validated suspect is sampled whether or not a
bed is found — it is an `f` and a transmission signal rather than a "never tested" signal — but
not weightlessly, because an un-isolated suspect can abscond before a result is attached to a
name. Net −0.002, i.e. held. The lesson written down two rounds ago (*a one-window throughput
move is not an ascertainment trend*) applies in both directions, and it is the reason the +28%
testing jump did not buy a rise.

### 5.4 `harm_D` = 0.992 [0.952, 0.9997]

- **Fourteen** consecutive reporting days with the +314 Ituri block out of the count, verified
  at the Ituri level for 31 Oct – 7 Nov last round and at the national level for 8–14 Nov this
  round (every daily increment equals the narrated daily deaths).
- **ECDC** carries Ituri 3,594 deaths at 8 Nov — the pre-harmonisation trajectory; **Outlook
  India** carries 11,376 / 5,568 at 14 Nov, matching the series exactly. The circulating
  external tallies have converged on the un-harmonised series, which they had not in the first
  week of November.
- The one precedent for a harmonisation that *was* real (22 Jul 2026, Ituri and North Kivu
  databases integrated: cases 2,536 → 2,905, deaths 1,033 → 1,269) stuck immediately and
  permanently in the repo series.

Kept below 1.000 because ECDC still states that DRC's confirmed cases and deaths "are under
continuous review and harmonisation"; because Ituri's 493 "to be allocated" confirmed deaths
have not moved in a month; and because no comparable reconciliation has been run for North
Kivu, Haut-Uélé, Tshopo or Bas-Uélé, where INSP itself records low reporting of community death
alerts. The median of 0.992 corresponds to ever-reported deaths of 5,568/0.992 = 5,613, i.e.
about **one seventh** of the block (or an equivalent amount of unconsolidated data elsewhere)
still treated as real, against one fifth last round. The posterior effect is bounded: case
factor ×2.20 at harm_D = 1.000, ×2.21 at base, ×2.26 at 0.947; death factor ×1.55–1.57
throughout.

### 5.5 `c_true` = 0.365 [0.265, 0.500] — held for a sixth round

- Under-ascertainment-**adjusted** BDBV CFR (the only benchmark that *is* `c_true`): 31.4%
  pre-intervention, 25.1% post (EID 2026).
- Pooled historical BDBV 32.8% (25.8–40.2).
- Internal anchor, **still not refreshed**: Africa CDC's end-October health-worker figures —
  the best-ascertained, earliest-treated subgroup — 397/63 = 15.9% on the data of 25 Oct.
  A **lower** bound on the population CFR, which the 0.265 tail carries.
- **Upper side**: epiforecasts' structural infection CFR rose 0.49–0.54 → **0.50–0.55** (30%
  CrI), still above the whole published BDBV benchmark range; the IDM preprint's IFR of 0.46
  uses it as its latent-burden anchor, so the two are one piece of evidence. Admitted at the
  `hi` bound, not in the median. The epicentre's confirmed CFR continues to rise, but a rising
  *confirmed* CFR is a severity-enrichment signal rather than evidence about the population
  CFR, so the upper bound is again not moved for it.
- Care-seeking evidence from inside the outbreak continues to say the confirmed series is
  severity-enriched: 49.8% referral of investigated suspects, 0% transfer of suspects detected
  at crossings on 14 Nov, and Africa CDC's restated 80% of new cases detected outside health
  surveillance (15 Nov).

### 5.6 External likelihoods

**Case** (on 1/`rho_C`): **2.50 [1.57, 4.50]**, median trimmed from 2.55. Two reasons, both
small: the one live quantitative anchor came back lower for a second week (central infection
multiplier 2.03 → 2.07 → **1.98**, with the page's own stated range narrowing from "1.4–3.0×"
to "1.4–2.9×"), and the **six-month mark passed on 15 Nov without any agency restating a case
multiplier** — AP, Al Jazeera and Africa CDC restated the operational figures (80% outside
surveillance; >65% of deaths in the community) at exactly the moment a multiplier would
naturally have been repeated. The official statements are now 94, 88 and 76 days stale. The
upper bound comes in 4.60 → 4.50 for the same reason.

**Death** (on 1/`rho_D(series basis)`, tempered 0.35): median
`0.525 × 21,830 / 5,387 = 2.13`; 90% `0.41 × 15,800 / 5,387 = 1.20` to
`0.63 × 32,172 / 5,387 = 3.76`. The 11,042 confirmed cases of the 9 Nov cut-off are asserted
against the repo series in code, and the 5,387 deaths are read from the series for the same
date because the page does not publish a death count. Tempered because (i) their cumulative
infection count is prior-dominated (the model's own diagnostic puts the data move at −0.07
prior interquartile ranges); (ii) their structural infection CFR now sits *higher*, 0.50–0.55,
above the whole published BDBV benchmark range and far above this outbreak's best-ascertained
subgroup, so the near-equality of case and death ascertainment it implies is an identifying
assumption, not a measurement; (iii) the page explicitly reports **no stream-specific
ascertainment fraction and no expected confirmed deaths**, so the death stream cannot be
validated; (iv) it is not independent of the case likelihood. Staleness is **not** a ground —
the build was re-run on 16 Nov with data to 9 Nov, five days before this anchor. Ground (ii)
*strengthened* this week, so the temper is **held** at 0.35 rather than cut.

---

## 6. Result, and how the CSV values follow

```
deterministic medians            rho_C = 0.4681 (×2.14)   rho_D = 0.6504 (×1.54)
Monte-Carlo, likelihoods OFF     rho_C = 0.4584 (×2.18)   rho_D = 0.6462 (×1.55)
Monte-Carlo posterior            rho_C = 0.4518 (×2.21)   rho_D = 0.6406 (×1.56)   ESS 270,751/300,000
```

Deterministic arithmetic, reproducible by hand from the medians in §5:

```
channel mix = (1 − 0.663)×0.950 + 0.663×0.615 = 0.32015 + 0.40775 = 0.72790
rho_D       = 0.72790 × 0.908 × 0.984                          = 0.65035
CFR_adj(ER) = 0.5051 / 0.992                                   = 0.50918
rho_C       = (0.365 / 0.50918) × 0.65035 × (0.988 / 0.984)    = 0.46810
```

(The Monte-Carlo medians sit below the deterministic ones because the priors are asymmetric on
the logit/log scales and the external likelihoods pull the case factor up; both are printed.)

The CSV rows are the **posterior quantiles** of `rho_C` and `rho_D` at the 5th, 10th, …, 95th
percentiles, rounded to 3 dp, with `underreporting_rate = 1 − reporting_rate` and
`underreporting_factor = 1 / reporting_rate` computed **from those rounded values** and with the
tails reversed (both transforms are decreasing). No forecast value is typed into any script.

### Why cases and deaths differ

The delay-adjusted fatality among **ascertained** cases is 0.5051 on the series basis and
0.5092 on the ever-reported basis — about **1.40×** the assumed true CFR among all symptomatic
cases (0.365). That ratio *is* the case/death ascertainment gap: a confirmed-case series whose
members die at 1.40 times the population rate is one that is missing the milder half of the
disease. Mechanistically the asymmetry is structural: deaths have a dedicated **active**
detection arm — death alert → safe-and-dignified burial → post-mortem swab — with no
counterpart for mild living cases, who are reached only if they present or if a contact
investigation finds them. Africa CDC restated at the six-month mark (15 Nov 2026) that **80% of
new cases are detected outside health surveillance**. Within this window the asymmetry is
visible directly: ~137 death alerts a day are notified nationally against 35 confirmed deaths,
post-mortem samples carry 15–27% positivity against 4–15% among living suspects, while only
49.8% of *investigated* living suspects reached a centre. The implied true CFR comes back at
**0.359**, inside the pooled BDBV benchmark of 0.258–0.402, which is the model's main internal
consistency check on the split.

**Note the direction of this round's moves.** Cutting `rho_out` lowers `rho_D` *and*, through
the coherence identity, lowers `rho_C` proportionally; raising `harm_D` raises `rho_C` only.
The two very nearly cancel on the case side (0.453 → 0.452) while the death side moves alone
(0.651 → 0.641). That is the model working as designed, not a coincidence.

### Implied corrected totals (context only — the CSV reports rates and factors)

- **Cases**: 11,376 / 0.452 ≈ **25,200** (90% ≈ 18,900 – 34,200).
- **Deaths**: on the ever-reported base (5,568 / 0.992 = 5,613) ÷ 0.641 ≈ **8,760**
  (90% ≈ 7,740 – 10,690). Read off the series anchor alone it is 5,568 / 0.641 ≈ 8,690.
- **Cross-check against epiforecasts**: their 30% CrI on cumulative *infections*, scaled to
  this anchor (×11,376/11,042), is **20,517 – 24,463** with a central 22,490. Our implied
  corrected *symptomatic* cases of 25,200 sits **just above** that 30% interval — the standing
  tension (symptomatic cases cannot exceed infections) has re-opened slightly after easing last
  round, because their central infection multiplier fell while our case factor held. It remains
  inside their 60% interval scaled to the anchor (18,600 – 27,300). Dropping the case
  likelihood entirely moves the factor to ×2.09 (≈ 24,200 cases, inside the 30% interval), and
  adopting the epiforecasts multiplier as the sole case likelihood moves it to ×2.03.

### Posterior sensitivity (full 120k-draw re-runs, `…_sensitivity.json`)

| variant | case factor | death factor | implied true CFR |
|---|---|---|---|
| **BASE** | **×2.21 [1.66, 3.00]** | **×1.56 [1.32, 1.92]** | 0.359 |
| `harm_D` = 1.000 (block spurious) | ×2.20 | ×1.57 | 0.360 |
| `harm_D` = 0.988 (last round's value) | ×2.22 | ×1.56 | 0.360 |
| `harm_D` = 0.947 (block wholly real) | ×2.26 | ×1.55 | 0.366 |
| `rho_out` at the FULL pooled swab/alert 0.499 | ×2.35 | ×1.72 | 0.372 |
| `rho_out` at the ROBUST pooled swab/alert 0.673 | ×2.15 | ×1.49 | 0.353 |
| `rho_out` at last round's 0.635 | ×2.19 | ×1.54 | 0.357 |
| `rho_out` at the Mongbwalu record review 0.559 | ×2.27 | ×1.63 | 0.365 |
| `rho_out` at Ituri swab/body reached 0.778 | ×2.05 | ×1.38 | 0.343 |
| `rho_out` at WHO burial completion 0.850 | ×1.98 | ×1.31 | 0.337 |
| `resid` at last round's 0.910 | ×2.21 | ×1.56 | 0.359 |
| `resid` at its lower bound 0.810 | ×2.34 | ×1.71 | 0.372 |
| `f` at last round's 0.664 | ×2.21 | ×1.56 | 0.359 |
| `c_true` at the pooled BDBV 0.328 | ×2.38 | ×1.54 | 0.330 |
| `c_true` at the EID adjusted 0.314 | ×2.41 | ×1.54 | 0.325 |
| external case likelihood off | ×2.09 | ×1.54 | 0.375 |
| external case median at 1.98 (epiforecasts only) | ×2.03 | ×1.53 | 0.383 |
| external case likelihood at last round's 2.55 | ×2.23 | ×1.56 | 0.357 |
| external death likelihood off | ×2.21 | ×1.55 | 0.358 |
| external death likelihood at full weight | ×2.23 | ×1.58 | 0.361 |

Deterministic single-parameter sweeps (printed by the model) span ×1.49–×4.90 on cases as
`c_true` moves across its full benchmark range, and ×1.27–×1.85 on deaths as `rho_out` moves
from WHO's burial-completion reading to its widened floor. `c_true` and `rho_out` remain the
two parameters that matter most.

---

## 7. Comparison with the previous round (2026-11-10)

`prior_forecasts/` is not mounted in this run; the comparison is against
`forecasts/underreporting/2026-11-10_full.csv` in the repository.

| | 2026-11-10 (anchor 2026-11-07) | **2026-11-17 (anchor 2026-11-14)** |
|---|---|---|
| cases, reporting rate | 0.453 [0.335, 0.606] | **0.452 [0.333, 0.602]** |
| cases, factor | ×2.21 [1.65, 2.99] | **×2.21 [1.66, 3.00]** |
| deaths, reporting rate | 0.651 [0.530, 0.762] | **0.641 [0.521, 0.756]** |
| deaths, factor | ×1.54 [1.31, 1.89] | **×1.56 [1.32, 1.92]** |

**How the previous round compared with what was observed.** Last round made three live bets and
wrote down one lesson. All four can now be scored:

1. **`harm_D` = 0.988 (the +314 Ituri block is mostly spurious).** *Vindicated and
   strengthened.* The block has now been out for fourteen reporting days; ECDC's independent
   compilation carries the pre-harmonisation Ituri figure at 8 Nov; and the external tallies
   that had been carrying 5,372–5,376 in early November now match the series exactly
   (Outlook India, 16 Nov). `harm_D` is raised again, to 0.992.
2. **`resid` = 0.910 (+0.007, half of the previous round's cut) on a recovered cascade.**
   *Half vindicated.* Investigation stayed at ~100% and testing throughput rose a further 28%
   at falling positivity, so the cascade signals that motivated it held. But the deliberate
   decision to restore only half the cut was right: contact follow-up kept falling on WHO's
   comparable weekly measure (85.3% → 80.6%), referral fell hard (60.8% → 49.8%), and new
   provincial and laboratory drop-outs appeared. `resid` is essentially held this round.
3. **`rho_out` = 0.635 (+0.005), restoring the previous round's cut because the Ituri swab
   ratio had rebounded and WHO's completion measure was the only thing moving the other way.**
   *Not vindicated.* WHO's completion measure kept falling (87.2% → 85.0%), Ituri's swab
   ratio turned back down, Tshopo collapsed to near zero and Bas-Uélé stopped burying
   altogether. The +0.005 was, in hindsight, reading the wrong half of a two-sided signal; the
   correction is the −0.020 made here.
4. **The standing lesson — "a one-window throughput move is not an ascertainment trend"** —
   is applied again this round, and in the *restraining* direction: a +28% jump in testing
   throughput did not buy a rise in `resid`, and a −27.6% fall in the headline pooled swab
   ratio bought only a −3.1% cut in `rho_out`.

**What I changed, and why**

1. **`rho_out` 0.635 → 0.615 (−0.020).** The round's main move and the first time in four
   rounds that INSP's swab ratios and WHO's burial-completion rate fall *together*. Sized to
   the robust rather than the full reading of the INSP bracket (§5.2), with the lower bound
   widened 0.450 → 0.430 to carry the full reading plus a worse never-alerted stage.
2. **`harm_D` 0.988 → 0.992.** Fourteen days of a held reversion and the convergence of
   external tallies on the series. Not taken to 1.000 because ECDC still describes the figures
   as under continuous harmonisation and Ituri's 493 unallocated deaths have not moved.
3. **`resid` 0.910 → 0.908 (held).** The best testing reading of the outbreak against the worst
   provincial-coverage and contact-follow-up readings in several weeks; they offset.
4. **`f` 0.664 → 0.663**, mechanically, as g fell 0.6157 → 0.6148 with the offset held. The
   pro-cyclicality caveat is recorded in §5.1; at −0.001 it changes nothing (the ×2.21/×1.56
   pair is identical at last round's f).
5. **Refreshed both external likelihoods** from the epiforecasts build of 16 Nov (data to
   9 Nov), whose confirmed-case anchor matches the repo series exactly. The case median is
   trimmed 2.55 → 2.50 and its upper bound 4.60 → 4.50 because the live anchor fell for a
   second week and the six-month mark passed with no new official multiplier; the death factor
   is rebuilt at 2.13 [1.20, 3.76] and the temper **held** at 0.35 because the ground for
   tempering strengthened.
6. **Held `c_true`** for a sixth round and again declined to move its upper bound for the
   rising confirmed CFR in the epicentre.

Net: the case factor is unchanged at ×2.21 (the `rho_out` cut and the `harm_D` rise nearly
cancel on that side) and the death factor rises ×1.54 → ×1.56, with both intervals very
slightly wider — which is right, because nothing this week narrowed the genuine uncertainty
about the never-alerted stage or about `c_true`, and the burial channel became *more*
ambiguous, not less.

---

## 8. Main uncertainties

1. **`c_true` dominates the case estimate.** Across its benchmark range (0.159 health-worker
   crude to 0.525 epiforecasts structural) the case factor runs ×4.90 to ×1.49. No serosurvey
   or community study exists for this outbreak — re-checked at this cutoff — and the
   health-worker subgroup, the only internal anchor, is both lower-bounded and lag-confounded,
   and has not been refreshed since 25 October.
2. **The burial channel is now genuinely ambiguous, not merely unmeasured.** The INSP swab
   ratio reads 0.499 or 0.673 depending on whether four internally inconsistent narrated days
   are believed, and the posterior case factor runs ×2.15–×2.35 across that bracket (death
   factor ×1.49–×1.72). This is the widest single-parameter ambiguity this model has carried.
3. **The never-alerted stage of the death channel is still unmeasured.** Every swab ratio
   conditions on an alert having been raised. This round gives the strongest qualitative
   statements yet — Bas-Uélé's "low reporting of community death alerts" with four community
   deaths reported but not managed, and community agents without a phone or internet to send
   alerts — plus a −20.6% fall in national death alerts notified, but still no denominator.
4. **`harm_D` is close to resolved but the system is not.** ECDC states the DRC figures are
   "under continuous review and harmonisation", and Ituri still cannot allocate 493 confirmed
   deaths to a health zone. If a comparable reconciliation is run for North Kivu, Haut-Uélé or
   Tshopo, the series will jump and the measured confirmed CFR with it; the 0.952 lower bound
   carries that.
5. **The contact denominator moved 23.5% in a single day** (38,453 → 25,864 across the window,
   Ituri −54% on 14 Nov alone). Either the contact lists were purged or a province stopped
   transmitting mid-stream; neither is explained in the reports, and until it is, every
   contact-based coverage figure in this window is uninterpretable.
6. **The epiforecasts fit is prior-dominated on cumulative infections** and assumes a structural
   CFR above every measured BDBV value — and that CFR moved *up* this week. It is the only live
   quantitative anchor, it is tempered for exactly that reason, and it is not independent of the
   IDM preprint. Its central case multiplier has now fallen two weeks running (2.07 → 1.98),
   re-opening a mild tension with our implied corrected case total.
7. **Official multipliers are 76–94 days stale**, and the six-month mark passed without a
   refresh. WHO's 3–4× dates from 28 Aug on indicators to 12 Aug, when the outbreak was less
   than half its present size and had reached fewer provinces; the direction of the staleness
   bias is not obvious.
8. **Composition shift.** The epicentre continues to move towards North Kivu (24.7% of
   cumulative cases at 7 Nov but 46.1% of the cases reported since the previous WHO report and
   the entire national increase over 21 days, with a confirmed CFR of 54.8% against Ituri's
   47%), and the outbreak keeps touching provinces with far weaker ascertainment — Tshopo,
   where post-mortem swabbing has collapsed; Bas-Uélé, with no burial teams and no treatment
   centre; Nord-Ubangi, whose laboratory went down inside the window. A national average that
   looks stable can deteriorate quickly.

---

## 9. Self-check

Run: `/usr/bin/python3 -I reasoning/code/2026-11-17_underreporting-full_selfcheck.py` →
**PASSED** (exit 0). The script re-reads the emitted CSV from disk (nothing is taken from the
model's memory) and re-derives the anchor independently from the series. Confirmed:

- `reporting_rate` ∈ (0,1] on every row; `underreporting_rate` ∈ [0,1);
  `underreporting_factor` ≥ 1.
- Per metric the three quantities are the **same distribution** under the transforms: for every
  index *i*, `underreporting_rate[i] = 1 − reporting_rate[18−i]` (tolerance 5e-4) and
  `underreporting_factor[i] = 1 / reporting_rate[18−i]` (tolerance 5e-3), checked for the
  median and all nine bound pairs — e.g. cases: median 0.452 → 0.548 and ×2.21;
  `underreporting_rate` lo90 0.398 = 1 − 0.602 (`reporting_rate` hi90);
  `underreporting_factor` hi90 3.00 = 1/0.333 (`reporting_rate` lo90).
- Ordering `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90` on all six rows.
- Exactly **6 rows**; header matches the contract exactly and is byte-identical to
  `2026-11-10_full.csv`; no `horizon` or `days_from_anchor` column; `country` = DRC on every
  row; `anchor_date` = 2026-11-14 matches the series-derived anchor; rates to 3 dp and factor
  to 2 dp.
- Case/death difference justified in §6 and consistent in sign (`rho_C` < `rho_D`).
- Every CSV value is a posterior quantile produced by
  `reasoning/code/2026-11-17_underreporting-full_model.py`; no forecast value is typed into any
  script.
- Every current-outbreak figure traces to an in-repo file (`DRC_numerical_data_daily.csv` for
  all counts; the summary JSONs for the window indicators), and every web input is cited in §3
  with a URL and a date, all published at or before 2026-11-17T00:00Z.
