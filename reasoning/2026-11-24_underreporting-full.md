# Current-underreporting nowcast — 2026 Bundibugyo outbreak, DR Congo

**forecast_date** 2026-11-24 · **information cutoff** 2026-11-24T00:00Z · **country** DRC
**anchor_date** 2026-11-20 · **anchor** 11,762 cumulative confirmed cases / 5,775 cumulative confirmed deaths

**Output** `forecasts/underreporting/2026-11-24_full.csv` (6 rows)
**Code**
`reasoning/code/2026-11-24_underreporting-full_model.py` (produces the CSV),
`reasoning/code/2026-11-24_underreporting-full_selfcheck.py` (re-reads and validates the CSV),
`reasoning/code/2026-11-24_underreporting-full_sensitivity.py` (full posterior re-runs),
with `…_cfr.json`, `…_diagnostics.json` and `…_sensitivity.json` written alongside.

| metric | reporting rate (median) | 90% interval | underreporting rate | **underreporting factor** | 90% interval |
|---|---|---|---|---|---|
| cases | 0.460 | 0.341 – 0.600 | 0.540 | **× 2.17** | 1.67 – 2.93 |
| deaths | 0.648 | 0.529 – 0.765 | 0.352 | **× 1.54** | 1.31 – 1.89 |

This is a **present-state nowcast keyed to `anchor_date`**: of all true BDBV cases (by symptom
onset) and deaths (by date of death) in DRC up to 2026-11-20, the share **ever** reported as
laboratory-confirmed, including reports that arrive after the anchor. It is *not* a four-week
forecast of counts, regime or spillover, and it is *not* the late-reporting task — reports
still pending are **not** underreporting here.

---

## 0. What moved this round, in one paragraph

Two things. First, a **falsifiable arithmetic test** now settles what was a judgment call: on
18 and 19 November the national narrated post-mortem swab totals (16 and 18) are *below* the
number of community deaths confirmed by post-mortem swab on the same days (24 and 22), which is
impossible, so those two days' swab counts are provably incomplete and the headline collapse in
the INSP swab ratio is an artefact of narration, not a measured deterioration. Second, the
**first official quantitative ascertainment estimate in about three months** has appeared: the
WHO Member State briefing deck of 11 November 2026 carries modelling by the WHO Collaborating
Centre at Imperial College London with INRB putting national infection detection at **46%
(45–48%)**. It agrees closely with the independent epiforecasts nowcast (≈2.07× infections per
confirmed case) and both are *upper* bounds on the symptomatic-case multiplier, which pulls the
case factor down. Net: cases ×2.21 → **×2.17**, deaths ×1.56 → **×1.54**.

---

## 1. Frame and anchor

`anchor_date` is **derived in code, never asserted**: the latest date on or before the cutoff on
which `data/processed/DRC_numerical_data_daily.csv` reports cumulative confirmed cases or
deaths. That is **2026-11-20**, carrying both columns, which **agrees** with the runtime
contract — the model prints `AGREES` for the date and `AGREE` for the reference counts, and had
they differed the file would have won and this paragraph would say so.

```
C_T = 11,762 confirmed cases       D_T = 5,775 confirmed deaths
crude CFR = 5,775 / 11,762 = 0.49099          (INSP SitRep N°190 prints 49.1%)
recovered (series, same date) = 3,240         suspected cases in isolation = 2,036
resolved-case CFR = 5,775 / (5,775 + 3,240) = 0.6406
outcome-known share = (5,775 + 3,240) / 11,762 = 0.7665
```

The series is monotone in both columns over all 180 usable rows and never has deaths above
cases (asserted in the model).

### 1.1 The window and its one discrepancy

The anchor window is the **six reporting days 15–20 Nov** (INSP SitReps N°185–N°190), all
narrated in `data/spread-summaries/spread_summary.json` row 0. The historical hole at
**2026-11-02** is now almost three weeks behind the anchor and is still handled by interpolating
the cumulative case curve onto a daily grid before differencing.

| reporting day | community (post-mortem swab) | in treatment/transit centre | total | series Δ deaths | narrated new cases | series Δ cases |
|---|---|---|---|---|---|---|
| 15 Nov (N°185) | 18 | 7 | 25 | 25 | 56 | 56 |
| 16 Nov (N°186) | 20 | 19 | **39** | **37** | 72 | 72 |
| 17 Nov (N°187) | 34 | 14 | 48 | 48 | 109 | 109 |
| 18 Nov (N°188) | 24 | 13 | 37 | 37 | 67 | 67 |
| 19 Nov (N°189) | 22 | 15 | 37 | 37 | 43 | 43 |
| 20 Nov (N°190) | 17 | 6 | 23 | 23 | 39 | 39 |
| **total** | **135** | **74** | **209** | **207** | **386** | **386** |

The **case** narration closes exactly on all six days. The **death** narration closes exactly on
five of six: on 16 Nov the report narrates "39 confirmed deaths — 20 community and 19 in
treatment centres" while the cumulative it prints the same day implies +37. The discrepancy is
+2 on 209 narrated deaths (1.0%) and is **asserted day-by-day in the model** rather than hidden:
the script requires the only non-zero per-day gap to be +2 on 16 Nov. The community-equivalent
increment used for `g` is therefore **scaled to the series increment**, 135 × 207/209 = 133.71,
so the overshoot cannot inflate `g`.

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
| 3 | 0.9828 | 0.4996 |
| 4 | 0.9769 | 0.5026 |
| **5** | **0.9712** | **0.5056** |
| 6 | 0.9654 | 0.5086 |
| 8 | 0.9541 | 0.5146 |
| 10 | 0.9428 | 0.5208 |

Delay inflates the apparent CFR by only 0.5056/0.49099 = **+3.0%** at this anchor (+3.2% last
round — the epidemic is large and decelerating, so recent cases are a small share of the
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
script (`rho_D` 0.656369 → 0.656369 and the `rho_C` ratio 1.046806 against the `harm_D` ratio
1.046806 across 0.955 → 0.9997).

**(d)** Every judgment call is a named parameter elicited as (median, 5th, 95th) and sampled as
a two-piece ("split") normal on the logit scale (bounded) or the log scale (positive), so the
median **and both stated bounds** are reproduced exactly even when asymmetric. Three medians
are *derived* rather than typed: `f` = g + offset, and `pre_D` / `pre_C` from the
carried-forward absolute pre-declaration blocks over the current cumulative.

**(e)** 300,000 joint Monte-Carlo draws (seed 20261124). Two external statements enter as
tempered **importance weights on the joint draw** — never on one metric alone, which would
break the coherence identity. Effective sample size 261,900 of 300,000. `scipy` is not
assumed: the regularised incomplete gamma function is implemented in plain `math`.

---

## 3. Evidence read

**In-repo (the only source of current-outbreak figures)**

- `data/processed/DRC_numerical_data_daily.csv` — the reference series (and
  `…_metadata.json`, `outdated_INSP_reports.csv`).
- `data/spread-summaries/spread_summary.json` — INSP SitReps N°185–N°190 (reporting days
  15–20 Nov 2026): daily new confirmed cases by province, the daily split of confirmed deaths
  into *community deaths confirmed by post-mortem swab* and *deaths of confirmed cases in
  treatment centres*, the Ituri provincial trajectory (national record row 0; Ituri row 1;
  North Kivu row 8); plus WHO external situation report 27 (data to 15 Nov) and Africa CDC
  SitRep No. 177 (17 Nov).
- `data/context-summaries/context_summary.json` — the alert cascade (idx 209), contact
  follow-up (idx 18), points of entry (idx 19), laboratory backlog and network (idx 29, 276),
  post-mortem detection (idx 141), Haut-Uélé's reporting failure (idx 150), pillar reporting
  completeness (idx 194), isolation of investigated suspects (idx 215), positivity (idx 265),
  Ituri's 493 unallocated confirmed deaths (idx 67), Tshopo (idx 341, 333), Bas-Uélé (idx 421),
  Nord-Ubangi (idx 407), rings (idx 388), burial roll-up (idx 70), Ituri post-mortem failure
  rates (idx 63), contacts arising outside contact lists (idx 142).
- `data/npi-summaries/npi_summary.json` — daily safe-and-dignified-burial alerts, burials
  carried out, bodies reached and bodies swabbed by province (Ituri idx 4; North Kivu idx 70;
  Haut-Uélé idx 119; Tshopo idx 112; Bas-Uélé idx 182/143); ECUMER team launches (idx 231,
  239); Wapinda treatment centre (idx 238); Ngama isolation tent (idx 240).
- `data/pharma-summaries/pharma_summary.json` — reviewed; vaccination coverage bears on
  transmission, not on ascertainment completeness, so nothing from it enters the estimate.
- `data/web_research/{other_findings,effectiveness,acceptance,flexible}_summary.json` —
  **refreshed this round** (newest source date 2026-11-23, with records annotated "added
  24 November 2026").
- `data/processed/README_bdbv2026_mobility_data.md` and `data/raw/bdbv2026_mobility_data/` —
  reviewed again; the mirror is still the same static snapshot (manifest `checked_at`
  2026-07-27T00:18:32Z, OSRM matrices dated 2026-03, IDP data to 2025-12) and bears on spread,
  not on ascertainment completeness, so it enters nothing here beyond the general access
  picture.
- Prior rounds: `forecasts/underreporting/2026-11-10_full.csv`,
  `forecasts/underreporting/2026-11-17_full.csv`,
  `reasoning/2026-11-17_underreporting-full.md`,
  `reasoning/code/2026-11-17_underreporting-full_diagnostics.json` (used as a prior, not
  copied; `prior_forecasts/` is **not mounted** in this run — §7 compares against the in-repo
  files instead).

**Web (forecast context only; every figure cited with URL and date, all published ≤ cutoff)**

- **WHO Member State briefing deck, 11 Nov 2026** — *Ebola Bundibugyo Virus Disease,
  Democratic Republic of the Congo*,
  <https://apps.who.int/gb/MSPI/pdf_files/2026/11/Item1_11-11.pdf> (published 11 Nov 2026,
  accessed 24 Nov 2026; recorded in `data/web_research/flexible_summary.json` idx 356).
  Modelled estimates attributed to the **WHO Collaborating Centre at Imperial College London
  with INRB**, data as of 8 Nov 2026. **National: 10,100 observed cumulative cases, 46% of
  infections detected (45–48%), Rt 1.25 (1.09–1.42).** By operational region: Greater Bunia
  55% detected (52–57), Central Ituri 45% (39–51), Haut-Uélé and Nia Nia 33% (29–36),
  Nord-Kivu 45% (43–47). I fetched the URL directly at this cutoff to confirm it resolves (it
  returns a 3.8 MB PDF); the figures are taken from the in-repo extraction, and a web search
  for an independent restatement of the 46% returned none.
- epiforecasts **BVDOutbreakSize** rendered summary,
  <https://epiforecasts.io/BVDOutbreakSize/stable/estimates/summary> — build **last updated
  22 Nov 2026, data as of 18 Nov 2026** (accessed 24 Nov 2026;
  `flexible_summary.json` idx 29). Cumulative infections 20,103–29,059 (60% CrI),
  16,990–34,648 (90%), stated as "roughly 1.5–3.0 times" the **11,680** laboratory-confirmed
  cases in the same data — which matches the repo series for 2026-11-18 exactly (asserted in
  code). CFR 0.46–0.58 (60%), 0.41–0.64 (90%). **Caveat stated on the page: the joint fit
  fails its convergence checks (worst R-hat 1.12 against a 1.05 threshold, lowest bulk
  effective sample size 17 against a threshold of 100, one divergent transition in 2,000
  draws; the exports fit is worse at R-hat 1.41 with 360 divergences), so the estimates are
  provisional.**
- **WHO Disease Outbreak News, 20 Nov 2026**,
  <https://reliefweb.int/report/democratic-republic-congo/disease-outbreak-news-ebola-disease-caused-bundibugyo-virus-democratic-republic-congo-kenya-and-nigeria-20-november-2026>
  — the **third** IHR (2005) Emergency Committee met on 17 Nov 2026 and the Director-General
  maintained the PHEIC on 18 Nov; updated Temporary Recommendations are still pending.
  **No restated case multiplier.**
- WHO Secretariat, second IHR Emergency Committee report, published 28 Aug 2026 (indicators to
  12 Aug): *"the true size of the epidemic is 3 to 4 times larger than reflected by
  surveillance data"* — **101 days stale** at this anchor.
- Africa CDC via AP/ABC News, 2 Sep 2026, "the true number of cases may be three times the
  recorded figure" (83 days stale); Yap Boum (Africa CDC) via AP/The Canadian Press,
  21 Aug 2026, "30–40% of cases detected", i.e. ×2.5–3.3 (95 days stale). Both logged in
  `other_findings_summary.json` idx 1 with URLs.
- **WHO press conference, 18 Nov 2026**, AFP via Arab News,
  <https://www.arabnews.pk/world/strain-specific-ebola-jab-trials-to-start-in-dr-congo-next-week-who-3007428>
  — **two thirds of confirmed deaths occurred outside Ebola treatment centres**; children are
  more than a quarter of confirmed cases and a third of deaths. CongoQuotidien, 20 Nov 2026,
  <https://www.congoquotidien.com/2026/11/20/riposte-ebola-contexte-insecurite/>, repeats the
  two-thirds figure and adds that **about 90% of deaths now receive safe burials** (from the
  15 Nov joint partner statement) and that contact tracing is below target. *Against*: AP copy
  of 15 Nov 2026 puts the community share at about one third — the discrepancy is recorded in
  `other_findings_summary.json` idx 106 as flagged and unresolved; the two-thirds figure is the
  one later sources repeat.
- Africa CDC at the six-month mark, 15 Nov 2026 (AP via ABC News; Al Jazeera,
  <https://www.aljazeera.com/news/2026/11/15/africa-cdc-says-ebola-outbreak-in-dr-congo-still-not-under-control>)
  — **80% of new cases detected outside health surveillance**, >65% of deaths in the community.
  Not revised since.
- **Contagion Live, 22 Nov 2026**,
  <https://www.contagionlive.com/view/ebola-outbreak-climbs-11-645-cases-deaths-near-5700>
  — reporting US CDC figures as of 17 Nov: **suspected cases and suspected deaths are
  temporarily excluded from the DRC's official counts pending data standardisation, and the
  totals are therefore expected to change** (`other_findings_summary.json` idx 117).
- TASS, 23 Nov 2026, <https://tass.com/society/2223451>, and *Oeil d'Afrique*, 23 Nov 2026,
  <https://oeildafrique.com/2026/11/23/rdc-ebola-rutshuru-kanyabayonga/> — both carry
  **11,762 confirmed cases and 5,775 deaths** as of 20 Nov, matching the repo series exactly
  (attributed to INSP and to WHO respectively; the attribution conflict is logged in
  `other_findings_summary.json` idx 115).
- Insecurity and access, all ≤ cutoff: Radio Okapi and MediaCongo, 20 Nov 2026
  (<https://www.radiookapi.net/2026/11/20/actualite/sante/insecurite-et-ebola-entrainent-la-fermeture-de-plusieurs-structures>)
  — **every health facility in the Lwemba health area (Ituri) suspended from 16 Nov** after
  death threats, and seven of seventeen public centres and four private posts shut across
  Mambasa and Niania with one burned; CongoQuotidien, 20 Nov 2026 — the Cantine-Aloya attack
  aftermath with **more than 1,000 contacts lost to follow-up and three confirmed cases
  unlocated**; Radio Okapi, 20 Nov 2026, and CongoQuotidien, 22 Nov 2026 — **pay-arrears
  strikes** at Butembo and Katwa treatment and transit centres, a "dry strike" announced at
  Isiro from 21 Nov and Mambasa community health workers owed over four months; Al Jazeera and
  Reuters/CNBC Africa, 23 Nov 2026 — a response team pinned down in an Ituri hospital maternity
  ward for about 48 hours (21–23 Nov) and army clashes in Djugu from 22 Nov; CongoQuotidien,
  22 Nov 2026 — civil society at Mambasa says residents **still hide the sick** and patients
  reach the treatment centre late; *Oeil d'Afrique*, 23 Nov 2026 — local actors at Wapinda
  (Nord-Ubangi) say the zone has no isolation unit and no treatment centre.
- ECDC public event page for the DRC outbreak,
  <https://www.ecdc.europa.eu/en/Ebola-virus-disease-outbreak-democratic-republic-congo-and-uganda>
  — DRC's reported confirmed cases and deaths "are under continuous review and harmonisation"
  (standing language, carried forward from the 17 Nov read).
- Research Square preprint, 10 Nov 2026, doi 10.21203/rs.3.rs-11498099/v1 — *"Working harder,
  losing ground: surveillance under epidemic load…"*: over 89 INSP reporting dates to
  31 Aug 2026, alert volume rose 81% per 30 days (IRR 1.81, 1.58–2.08) while
  alert-investigation coverage **fell** (OR 0.50, 0.34–0.73). Historical, not an anchor.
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
  community mortality survey for this outbreak. A web search returned only method precedents
  from earlier DRC outbreaks (Polonsky et al., unilist capture–recapture on 2018–20 contact
  tracing data) and Imperial's May 2026 early back-calculation.

**Safety boundary.** Everything used is population-level surveillance and epidemiology. Sample
counts, test positivity and swab-per-alert ratios are used **only** as aggregate
surveillance-coverage indicators. No laboratory, diagnostic, clinical-management or other
protocol-like operational detail was searched for, opened, summarised, stored or used. Four
items in `flexible_summary.json` are operational biological methodology (an assay-development
preprint of 12 Nov 2026, a macaque-challenge preprint of 19 Nov 2026, a host-directed antiviral
preprint of 19 Nov 2026 and an antibody-titre preprint of 23 Nov 2026); they were deliberately
**not** opened, summarised or used, and nothing of that kind appears in the code. The WHO
Member State deck was fetched with an explicit instruction to return only high-level
epidemiological figures and to exclude any laboratory, diagnostic, clinical or protocol detail;
it returned no readable text, and only the in-repo high-level extraction is used.

---

## 4. The anchor window, signal by signal (15–20 Nov 2026)

All arithmetic below is executed in the model script and printed when it runs.

### 4.1 Death-location split

See the table in §1.1.

- **Incident community share** = 135/209 = **0.6459**, back up from 0.5959 (8–14 Nov) and
  essentially on the twelve-window mean. Twelve-window history: 0.760, 0.683, 0.617, 0.629,
  0.704, 0.644, 0.647, 0.600, 0.668, 0.643, 0.596, **0.646**. The series keeps oscillating
  about a flat level; this model does not chase the weekly number.
- **Cumulative community-equivalent share** `g` = (0.614790 × 5,568 + 133.71) / 5,775
  = **0.615907** (0.6148 at 5,568 deaths last round).
- **External cross-checks, both about *confirmed* deaths and so comparable with `g` rather than
  with `f`**: WHO's press conference of 18 Nov puts **two thirds** of confirmed deaths outside
  treatment centres, and INSP itself records 17 of the 23 confirmed deaths of 20 Nov (73.9%) as
  community deaths. Both sit above `g` = 0.616, consistent with the sign of the `f` offset
  (§5.1). AP's one-third figure of 15 Nov points the other way and is logged as an unresolved
  discrepancy.
- The **counted-but-outside** middle category is now visible in North Kivu's own alert
  breakdowns: of the 57 alerts received on 15 Nov, 20 were from the community, 30 from
  health-care establishments and seven from treatment or transit centres; of the 83 new alerts
  of 17 Nov, 30 community, 48 health-care establishments and five treatment or transit centres.
  A death of a *known* patient in a non-compliant facility is labelled a community death but is
  **counted**, which is what caps the `f` offset.

### 4.2 The 29 October Ituri harmonisation — now resolved as far as this evidence can resolve it

- SitRep N°169 (30 Oct) raised Ituri's cumulative deaths 3,436 → 3,750 (highlights; 3,769 in
  the provincial table) after a harmonisation covering 97% of the province's health zones,
  taking the nation to 5,372 and the CFR to 51.6%; N°170 (31 Oct) reverted. The block has now
  been out of the count for **twenty** reporting days.
- **The decisive new fact: Ituri's organic trajectory has overtaken the harmonised figure with
  no step change** — 3,751 (17 Nov), 3,770 (18 Nov), 3,783 (19 Nov), **3,791 (20 Nov)** against
  the 3,750 highlighted on 30 Oct. A harmonisation that was real *and still missing* would have
  had to be re-applied by now; instead the published provincial total simply grew past it.
- **Africa CDC's SitRep No. 177** (17 Nov) carries Ituri at 3,751, identical to INSP; **TASS**
  and ***Oeil d'Afrique*** (both 23 Nov) carry 11,762 / 5,775 as of 20 Nov, matching the series
  exactly. External tallies and the series have fully converged.
- If the block were real, ever-reported deaths at the anchor would be 5,775 + 314 = **6,089**
  and the series would carry 5,775/6,089 = **0.9484** of them. That is the floor of `harm_D`.

### 4.3 Post-mortem swabbing of death alerts — and the test that settles it

**The falsifiable test.** A community death enters the series only as a death confirmed by
post-mortem swab, so on any reporting day the national narrated swab total must be at least the
day's confirmed community deaths. The model computes both and prints the comparison:

| day | national narrated swabs | confirmed community deaths | verdict |
|---|---|---|---|
| 15 Nov | 119 | 18 | ok (15% yield) |
| 16 Nov | 147 | 20 | ok (14%) |
| 17 Nov | 149 | 34 | ok (23%) |
| **18 Nov** | **16** | **24** | **FAIL** |
| **19 Nov** | **18** | **22** | **FAIL** |
| 20 Nov | 73 | 17 | ok (23%) |

18 and 19 November are arithmetically impossible. A province-level screen applied *only* on the
failing days (narrated swabs below a quarter of that province's own burials carried out)
identifies **Ituri and North Kivu** as the provinces under-narrating on exactly those days:
Ituri 11 swabs against 71 burials (18 Nov) and 10 against 49 (19 Nov); North Kivu 5 against 72
and 2 against 59. Both the test and the screen are asserted in code.

| measure | 15–20 Nov | 8–14 Nov | 1–7 Nov |
|---|---|---|---|
| Ituri swabs / burial alert, FULL | 247/562 = **0.440** | 0.484 | 0.653 |
| Ituri swabs / burial alert, ROBUST (failing days out) | 226/400 = **0.565** | 0.632 | — |
| Ituri swabs / burial alert, ROBUST2 (20 Nov also out) | 218/313 = **0.697** | — | — |
| Ituri swabs / **body reached** (3 published days) | 218/286 = **0.762** | 0.778 | 0.893 |
| Ituri safe burials / alert | 408/562 = **0.726** | 0.682 | 0.668 |
| North Kivu swabs / alert, FULL | 241/468 = **0.515** | 0.543 | 0.759 |
| North Kivu swabs / alert, ROBUST | 234/317 = **0.738** | 0.832 | — |
| North Kivu safe burials / alert | 384/468 = **0.821** | — | — |
| Haut-Uélé swabs / alert | 22/32 = **0.688** | 0.733 | 0.688 |
| Tshopo swabs / alert | 8/40 = **0.200** | 0.024 | 0.300 |
| Bas-Uélé swabs / alert | 3/6 = **0.500** | no burial at all | 0.0 |
| **Four-province pooled, FULL** | **518/1,102 = 0.470** | 0.499 | 0.689 |
| **Four-province pooled, ROBUST** | **490/789 = 0.621** | 0.673 | — |
| **Four-province pooled, ROBUST2** | **482/702 = 0.687** | — | — |
| WHO national burial **completion** (weekly) | **1,226/1,356 = 0.904** (wk 46) | 1,247/1,379 = 0.904 (wk 45) | 1,155/1,359 = 0.850 (30 Oct–5 Nov) |
| WHO burial **refusals** (weekly) | **52** | 151 | — |
| National **death alerts** notified / day | **144.0** (2 published days) | 136.6 | 172 |

Reading:

- **The headline INSP deterioration is an artefact.** The FULL pooled ratio fell 0.499 → 0.470,
  but the whole of that is carried by the two days the test rejects. Once they are removed the
  move is 0.673 → 0.621; once Ituri's 20 Nov (8 swabs against 59 burials, which fails the
  province screen but not the national test, because North Kivu swabbed 59 that day) is also
  removed it is 0.673 → **0.687, i.e. an improvement**.
- **Teams are reaching more of the bodies they are alerted to**: Ituri's burials per alert rose
  0.682 → 0.726 and North Kivu's stands at 0.821. Ituri's published completion percentages
  reproduce its published raw alert counts on every day both are given (asserted in code) —
  unlike last window, where the denominator had to be derived.
- **WHO's independent weekly measure is FLAT week-on-week at 90.4%**, at a level above the
  85.0% that report 25 gave for the non-aligned 30 Oct–5 Nov window — which is what drove last
  round's cut. **Refusals fell 151 → 52 (−66%).** Provincially: Ituri 94.6% (its best reading),
  Tshopo 62.2% recovering from 34.7%, Haut-Uélé 87.5%, **North Kivu 88.1% down from 93.5%**,
  Bas-Uélé 0 of 6. I am careful not to over-read the level change: WHO's own weekly windows are
  not aligned across its reports, so the comparable statement is "flat at a higher level", not
  "improving".
- **Capacity was restored where it had collapsed**: Tshopo went from 1 swab per 42 alerts to
  8 per 40 after three mobile burial teams (46 providers) completed training on 13 Nov and
  ECUMER training was launched at Makiso-Kisangani on 18 Nov; Bas-Uélé performed burials again
  (two of five alerts on 20 Nov) after a window with none; community burial teams were launched
  in Beni health zone.
- **Against**: a body that had tested positive was **seized from the burial team** at Musienene
  (18 Nov); bodies were left unsecured at Kalunguta, Musienene, Mutwanga and Vuhovi (20 Nov);
  Nord-Ubangi carried out neither of its two alerts on 19 Nov; no intercepted body was swabbed
  or secured at the crossings of North Kivu, South Kivu, Tshopo or Haut-Uélé on 19 Nov, and the
  lifeless body of a 14-year-old from Durba was intercepted at Apinaka with no swab taken.

### 4.4 National surveillance throughput — a wider net per case found

| indicator | 15–20 Nov | 8–14 Nov |
|---|---|---|
| samples analysed/day (published days) | **575.2** (435, 488, 753, 625) | 591.7 |
| pooled positivity | **9.1%** (210/2,301) | 11.0% |
| **samples per confirmed case** | **10.96** | 9.08 (**+20.6%**) |
| alerts notified/day (published days) | 3,494 (2,755 and 4,232) | 3,894 |
| alert verification | **100%** on both published days | 99.6–100% |
| validated suspects/day | 448.5 | 489 |
| **investigation of validated suspects** | **100.0%** (897/897) | 99.8% |
| referral of investigated suspects | **53.1%** (1,233/2,321) | 49.8% |
| WHO weekly contact follow-up | **82.9%** (wk 46) | 79.9% (wk 45) |
| suspects in isolation/day (series column) | **1,834** | 1,221 |

Throughput is roughly flat while positivity fell nearly two points, so the net is a genuinely
wider net **per case found** — the most direct available indicator of the "suspects never
tested" component, and it has now improved for two consecutive windows. Post-mortem samples
continue to carry far higher positivity than living suspects (North Kivu 37% among death swabs
against 22% among new living samples on 17 Nov; 27% against 10.8% on 18 Nov; 30% against 4% on
20 Nov) — INSP's own evidence that a large share of infections is ascertained only at or after
death. Only ten of Ituri's 30 new confirmed cases of 16 Nov were known contacts, so two thirds
of the epicentre's confirmations arise outside the contact lists, against Africa CDC's national
80%.

### 4.5 Reporting completeness, laboratories, strikes and insecurity — the counterweight

- **Haut-Uélé transmitted no alert data at all on 17 and 20 Nov**, its alert indicators carried
  as zero in the national table, with only three of its 13 laboratories functional (23.1%);
  Africa CDC judges its two new confirmations of 17 Nov "probably incomplete". It returned on
  18 Nov with 223 alerts. The national alert table again covers only **six of eight** affected
  provinces on most days.
- **Sud-Ubangi** transmitted no contact data on 15, 16 and 20 Nov and no point-of-entry data on
  18 Nov; **Nord-Ubangi** carried 16 samples over on 20 Nov and INSP states an "absolute
  necessity" for a second testing platform.
- **Bas-Uélé's laboratory** is running with overheating premises, no cold chain and no internet;
  seven of 19 samples were declared non-conforming on 20 Nov and 26 awaited processing on
  19 Nov.
- **Laboratory network consolidation (the other way)**: WHO reports 30 laboratories with testing
  capacity of which 27 report daily (15 Nov); all 15 of Ituri's laboratories functioned on
  20 Nov with no sample left in progress; Nord-Ubangi's laboratory came back on 15 Nov; a
  treatment centre was operationalised at Wapinda (17 Nov) and an isolation tent at Ngama
  (19 Nov).
- **Health facilities closed outright**: every facility in the Lwemba health area from 16 Nov
  after death threats; seven of seventeen public centres and four private posts shut across
  Mambasa and Niania, one burned; Bafwasende suspended for over three weeks.
- **Contacts**: more than 1,000 lost to follow-up after the Cantine-Aloya attack with three
  confirmed cases unlocated. The contact denominator is still unstable (35,559 → 35,570 →
  33,019 → 32,524 → 29,891 → 35,643 across the window), so the published *daily* rates are not
  comparable with one another; WHO's weekly measure is the comparable one and it rose.
- **Strikes over pay arrears** at Butembo and Katwa treatment and transit centres, a "dry
  strike" announced at Isiro from 21 Nov, Tchomia on 18 Nov, and Mambasa community health
  workers owed over four months. Tshopo's strike extended to routine services on 16 Nov.
- **Data-consolidation flags**: Ituri's health-zone table of 20 Nov still carries **493
  confirmed deaths "to be allocated"**, unchanged since 16 October; WHO notes (15 Nov) that
  retrospectively added cases enter the cumulative totals only; and Contagion Live (22 Nov)
  reports suspected cases and deaths **temporarily excluded from official counts pending data
  standardisation**, with totals expected to change.

### 4.6 Signals the permitted evidence does not let me assess

- **The never-alerted stage** — the share of true BDBV deaths that never generate a death alert
  at all — still has **no direct measurement with a denominator**. Every ratio in §4.3
  conditions on an alert having been raised. National death alerts notified rose on the two
  published days (136.6 → 144.0/day), which is a hint in the right direction but not a
  denominator.
- **No serosurvey, capture–recapture study or community mortality survey** exists for this
  outbreak (re-checked on the web at this cutoff; nothing published). The only record-review
  anchor remains the Mongbwalu retrospective (57 of 102 true deaths notified = 0.559).
- **Asymptomatic / paucisymptomatic infection** is not measurable here; it is why both live
  external anchors — which are stated on *infections* — are treated as **upper** bounds on the
  symptomatic-case multiplier.
- **Test positivity** is a coverage indicator only — the composition of who is sampled is not
  published, so the fall from 11.0% to 9.1% cannot be decomposed into falling incidence versus
  net width. (Incidence did fall over the window, 56 → 39 new cases/day, so part of it is
  incidence; the samples-per-confirmed-case ratio is the composition-robust version and it
  rose.)
- **Why the swab narration failed on 18–19 Nov** cannot be resolved: it could be a reporting
  gap or a real multi-province supply interruption (INSP does record swab failures "for lack of
  infection prevention and control inputs" on 17 Nov in North Kivu and missing IPC inputs at
  Mandima, Nyankunde and Mambasa on 18 Nov). The arithmetic shows only that the *narrated
  counts* are incomplete, not what happened operationally, which is why both readings are
  carried.
- **The Imperial/INRB deck's own denominator** (10,100 observed cumulative cases at 8 Nov)
  does not match the repo series for the same date (10,990), an unexplained 8% shortfall. Only
  the *proportion* detected is used, never the implied absolute.

---

## 5. Parameters — every judgment call, its value and what it rests on

Each is (median, 5th, 95th). Changes against 2026-11-17 are stated explicitly.

| parameter | 2026-11-17 | **2026-11-24** | why |
|---|---|---|---|
| `f` true share of deaths outside the ETC/transit network | 0.663 [0.577, 0.750] | **0.664 [0.577, 0.750]** | derived as g + 0.048; g 0.6148 → 0.6159; offset held |
| `rho_etc` capture of in-network deaths | 0.950 [0.888, 0.988] | **0.950 [0.888, 0.988]** | the split closes on five of six days, +2 on the sixth; held |
| `rho_out` capture of out-of-network deaths | 0.615 [0.430, 0.785] | **0.622 [0.440, 0.795]** | **the round's main move** — a partial restoration of last round's cut (§5.2) |
| `resid` residual national reporting loss | 0.908 [0.810, 0.974] | **0.911 [0.812, 0.975]** | test coverage and contact follow-up improved for a second window against provincial drop-outs and facility closures |
| `harm_D` count harmonisation | 0.992 [0.952, 0.9997] | **0.994 [0.955, 0.9997]** | the organic Ituri trajectory has overtaken the harmonised figure; external tallies match exactly |
| `pre_D` pre-declaration block, deaths | 0.984 [0.962, 0.996] | **0.984 [0.962, 0.996]** | same absolute block (91.1 deaths; 24.2–222.7) over a larger cumulative |
| `pre_C` pre-declaration block, cases | 0.988 [0.969, 0.997] | **0.988 [0.969, 0.997]** | same absolute block (143.6 cases; 39.9–368.7) |
| `c_true` true CFR among all symptomatic cases | 0.365 [0.265, 0.500] | **0.365 [0.265, 0.500]** | held for a seventh round |
| `CFR_adj` (series basis) | 0.5051 [0.4992, 0.5208] | **0.5056 [0.4996, 0.5208]** | recomputed from the series at this anchor |
| external **case** factor 1/rho_C | 2.50 [1.57, 4.50] | **2.40 [1.60, 4.20]** | a new official anchor at 2.17 joins epiforecasts at 2.07, both upper bounds |
| external **death** factor 1/rho_D(series) | 2.13 [1.20, 3.76] | **2.18 [1.22, 3.88]** | rebuilt from the 22 Nov epiforecasts build (data to 18 Nov) |
| external death temper | 0.35 | **0.25** | **cut** — the build now fails its own convergence checks |
| external case temper | 1.0 (implicit) | **1.0 (named)** | two sources, one official and uncertainty-quantified |

### 5.1 `f` = 0.664 [0.577, 0.750] — **derived**, not typed

`F_MED = round(g + F_OFFSET, 3)` with `F_OFFSET = 0.048` held, so f = 0.615907 + 0.048 = 0.664.
Because `rho_out < rho_etc`, the **observed** community share is a *lower* bound on the true
share — the missed deaths are disproportionately the outside ones — so the median sits above
`g`. WHO's own two-thirds statement of 18 Nov (0.667) and INSP's 73.9% of 20 Nov both sit above
`g` = 0.616 and are consistent with the sign.

The offset is held because the counterweight is unchanged in kind and this window quantifies
it: North Kivu's alert breakdowns put 30 of 57 (15 Nov) and 48 of 83 (17 Nov) alerts in
health-care establishments — the "counted but outside the ETC network" middle category.

Pushing f up this round: the Lwemba health area lost every health facility from 16 Nov, and
seven of seventeen public centres and four private posts are shut across Mambasa and Niania
with one burned (Radio Okapi / MediaCongo, 20 Nov); a positive body was seized from the burial
team at Musienene; a 14-year-old's body was intercepted at Apinaka with no swab; civil society
at Mambasa says residents still hide the sick (CongoQuotidien, 22 Nov); and about half of
investigated suspects still fail to reach a centre.

**The pro-cyclicality caveat recorded last round still applies** (deriving f from g is mildly
pro-cyclical because g falls when `rho_out` falls), but this round it works in the consistent
direction: g rose and `rho_out` rose. The drift is +0.001 and changes nothing — the posterior
is identical to three decimals at last round's f = 0.663 (§6).

### 5.2 `rho_out` = 0.622 [0.440, 0.795] — the round's main move

This is a **partial (+0.007) restoration** of last round's −0.020 cut, and it is sized from two
calibrations rather than from a headline number. Each uses the ratio last round's median bore
to that measurement family:

```
A  pooled ROBUST family:  0.615/0.6734 = 0.9134  ->  0.9134 x 0.6211 = 0.567
                                                 (or x 0.6866 = 0.627 on the ROBUST2 reading)
B  WHO completion family: 0.615/0.8499 = 0.7236  ->  0.7236 x 0.9041 = 0.654
bracket 0.567 - 0.654 ; midpoint of the ROBUST2/WHO pair (0.627, 0.654) = 0.641
value adopted: 0.622  (+1.1% relative on 0.615)
```

The reasons to restore:

- The headline INSP fall is **provably contaminated** on two days (§4.3) — last round's cut was
  justified by "both measures falling together", and one of those two measures turns out not to
  have fallen.
- WHO's comparable week-on-week completion is **flat at 90.4%**, above the 85.0% reading that
  drove the cut, and **refusals fell 151 → 52**.
- **Burials per alert rose** in the epicentre (0.682 → 0.726), so teams are reaching more of
  the bodies they are alerted to.
- **Tshopo and Bas-Uélé recovered** from total collapse after new burial teams were trained.
- The first national coverage claim appeared: ~90% of deaths receive safe burials
  (CongoQuotidien, 20 Nov, from the 15 Nov joint partner statement) — no denominator, so it
  informs only the upper bound.

The reasons not to restore more:

- WHO's measure is **flat**, not rising, and **North Kivu's fell 93.5% → 88.1%**.
- Ituri's swab per body reached is flat-to-slightly-down (0.778 → 0.762) and its failure rate
  ran 12–25%.
- Bodies were seized or left unsecured; Nord-Ubangi buried neither of its two alerts;
  no intercepted body was swabbed at four provinces' crossings on 19 Nov.
- **Insecurity is materially worse** and the never-alerted stage is still unmeasured.

Bounds: the **lower** bound comes in 0.430 → 0.440, because the FULL pooled reading the 0.430
tail was widened for is now demonstrably incomplete; the **upper** bound goes out
0.785 → 0.795 on WHO's 90.4% and the partner statement's ~90%.

Cross-checks printed by the model:

- **Internal-consistency inversion** (cumulative): `rho_out = [g/(1−g)]·[(1−f)/f]·rho_etc`
  = (0.6159/0.3841)·(0.336/0.664)·0.950 = **0.771**. Essentially unchanged for a fourth round.
  It remains a **standing tension** ~0.15 above the prior median: the inversion assumes the two
  channels differ only in capture, whereas the out-of-network pool also contains deaths of
  already-known confirmed patients (counted without a post-mortem swab), which biases it
  upward. Reported, not adopted. The **incident-window** version moved 0.712 → **0.877** with
  the community share, which is the direction of the restoration but far larger than it.
- **Posterior closure**: the posterior `rho_D` implies `(1−f)rho_etc + f·rho_out = 0.7231`,
  i.e. `rho_out = 0.608` at the prior `f` and `rho_etc` — close to the 0.622 prior median, so
  the likelihoods are not fighting the mechanism.
- **Floor**: Mongbwalu retrospective record review, 57/102 = 0.559.
- **External benchmark**: Dalziel et al. 2018, 0.27–0.68 early, ≥0.83 by ~6 months.

### 5.3 `resid` = 0.911 [0.812, 0.975]

`resid` covers provinces or pillars not transmitting, suspects never tested, and records never
consolidated into the national series. It **excludes** the Ituri harmonisation block, which
`harm_D` carries separately, so the two are not double counted.

- **Improving**: samples per confirmed case 9.08 → **10.96 (+20.6%)** — the most direct
  "never tested" indicator, now improved for two consecutive windows; alert verification 100%
  and investigation of validated suspects 100%; referral 49.8% → 53.1%; WHO's comparable weekly
  contact follow-up turned up 79.9% → 82.9%, improving in every high-workload province (Tshopo
  56.9% → 78.1%); the laboratory network consolidated to 30 laboratories with 27 reporting
  daily, with Ituri at 15/15 functional and no sample in progress on 20 Nov.
- **Deteriorating**: Haut-Uélé transmitted no alert data at all on two of six days with only
  3/13 laboratories functional; the national alert table again covers six of eight provinces;
  Sud-Ubangi's and Nord-Ubangi's data remain partial; Bas-Uélé's laboratory is failing
  structurally; **entire health facilities are closed** at Lwemba, Mambasa and Niania; **more
  than 1,000 contacts were lost** with three confirmed cases unlocated; strikes are spreading.

Net **+0.003**, i.e. essentially held with a marginal restoration. The standing lesson — *a
one-window throughput move is not an ascertainment trend* — is why the move is +0.003 and not
more; what justifies moving at all is that the testing-coverage and contact-follow-up signals
have now pointed the same way for two consecutive windows, which is more than one window. The
facility closures and lost contacts are real but affect a small number of the 248 affected
health areas and about 3% of the contacts under follow-up.

### 5.4 `harm_D` = 0.994 [0.955, 0.9997]

- **Twenty** consecutive reporting days with the +314 Ituri block out of the count.
- **The organic Ituri trajectory has overtaken the harmonised figure with no step change**
  (3,791 at 20 Nov against 3,750 highlighted on 30 Oct). This is the strongest single piece of
  evidence yet that the block was a data error rather than a real reservoir.
- **External tallies match the series exactly** (TASS and *Oeil d'Afrique*, 23 Nov: 11,762 /
  5,775; Africa CDC SitRep 177, 17 Nov: Ituri 3,751).
- The one precedent for a harmonisation that *was* real (22 Jul 2026, Ituri and North Kivu
  databases integrated: cases 2,536 → 2,905, deaths 1,033 → 1,269) stuck immediately and
  permanently in the repo series.

Kept below 1.000 because Contagion Live (22 Nov) reports suspected cases and deaths temporarily
excluded from official counts pending data standardisation with totals expected to change;
because Ituri's 493 "to be allocated" confirmed deaths have not moved in five weeks; because
WHO notes retrospectively added cases enter the cumulative totals only; and because ECDC still
describes the figures as under continuous review and harmonisation. The median of 0.994
corresponds to ever-reported deaths of 5,775/0.994 = **5,810**, i.e. about **one ninth** of the
block (or an equivalent amount of unconsolidated data elsewhere) still treated as real, against
one seventh last round. The posterior effect is bounded: case factor ×2.16 at harm_D = 1.000,
×2.18 at base, ×2.22 at 0.948; death factor ×1.53–×1.55 throughout.

### 5.5 `c_true` = 0.365 [0.265, 0.500] — held for a seventh round

- Under-ascertainment-**adjusted** BDBV CFR (the only benchmark that *is* `c_true`): 31.4%
  pre-intervention, 25.1% post (EID 2026). Pooled historical BDBV 32.8% (25.8–40.2).
- Internal anchor, **still not refreshed**: Africa CDC's end-October health-worker figures —
  the best-ascertained, earliest-treated subgroup — 397/63 = 15.9% on the data of 25 Oct. A
  **lower** bound on the population CFR, which the 0.265 tail carries.
- **Upper side**: epiforecasts' structural infection CFR is 0.46–0.58 (60% CrI), log-central
  0.517, still above the whole published BDBV benchmark range — but the build now fails its
  convergence checks, so it is admitted at the `hi` bound with less weight than before.
- **New coherence check, and it lands well.** Imperial/INRB put national infection detection at
  46% on the data of 8 Nov. The repo series for that date is 10,990 cases / 5,354 deaths, so
  their figure implies **23,891 infections**; this model's death channel implies
  (5,354/0.994)/0.648 = **8,310** true deaths; the implied **infection fatality ratio is
  8,310/23,891 = 0.348**. A symptomatic-case CFR must sit at or above the infection fatality
  ratio, and 0.365 does — by a plausible margin. The model asserts this inequality and prints
  `OK`.
- Care-seeking evidence from inside the outbreak continues to say the confirmed series is
  severity-enriched: about half of investigated suspects reached a centre; eight of Ituri's 84
  new admissions on 17 Nov were already in an advanced phase; North Kivu's post-mortem
  positivity ran 27–37% against 4–22% among living suspects; two thirds of Ituri's new
  confirmations of 16 Nov arose outside the contact lists; and Africa CDC's 80% of new cases
  detected outside health surveillance has not been revised.

### 5.6 External likelihoods

**Case** (on 1/`rho_C`, full weight): **2.40 [1.60, 4.20]**, median trimmed from 2.50. The
elicitation is now a blend of two live model anchors against the stale official statements:

```
live anchors (both UPPER bounds on the symptomatic factor, because stated on INFECTIONS)
    Imperial College London WHO CC + INRB, data to 8 Nov:  1/0.46  = 2.17  (2.08 - 2.22)
    epiforecasts, data to 18 Nov, log-central:  24,172/11,680 = 2.07  (page: 1.5 - 3.0x)
    mean of the two                                              = 2.12
stale official statements
    WHO 3-4x (28 Aug, 101 d)  Africa CDC 3x (2 Sep, 83 d)  Yap Boum 2.5-3.3x (21 Aug, 95 d)
    mean                                                         = 3.13
blend, 0.7 live / 0.3 stale:  0.7 x 2.12 + 0.3 x 3.13             = 2.41
adopted: 2.40  (at the blend, nudged by the one-sided character of the live anchors)
```

The lower bound rises 1.57 → **1.60** because both live models now floor the factor near
1.45–1.72; the upper bound comes in 4.50 → **4.20** because two live anchors cap it near 2.2
while the stale official 3–4× keeps the tail open. **The third IHR Emergency Committee met on
17 Nov and the PHEIC was maintained on 18 Nov with no restated multiplier**, so a second
natural milestone in a row has passed without an agency repeating one. The case likelihood is
kept at full weight (`EXT_C_TEMPER = 1.0`, now a named parameter) because it rests on two
sources, one of them official and uncertainty-quantified, and because it is the only statement
about the case stream.

**Death** (on 1/`rho_D(series basis)`, tempered **0.25**): built from the same 22 Nov build
with geometric centres of the 60% interval, because the likelihood is specified on the log
scale:

```
median  sqrt(0.46 x 0.58) x sqrt(20,103 x 29,059) / 5,715 = 0.5166 x 24,172 / 5,715 = 2.18
lo 5%   0.41 x 16,990 / 5,715 = 1.22        hi 95%  0.64 x 34,648 / 5,715 = 3.88
```

The 11,680 confirmed cases of the 18 Nov cut-off are asserted against the repo series in code,
and the 5,715 deaths are read from the series for the same date because the page does not
publish a death count. Tempered because (i) their cumulative infection count is prior-dominated
(the model's own diagnostic put the data move at −0.07 prior interquartile ranges); (ii) their
structural infection CFR sits above the whole published BDBV benchmark range, so the
near-equality of case and death ascertainment it implies is an identifying assumption, not a
measurement; (iii) the page reports no stream-specific ascertainment fraction and no expected
confirmed deaths, so the death stream cannot be validated; (iv) it is not independent of the
case likelihood; and **(v), new this round, the fit fails its own convergence checks** (worst
R-hat 1.12 against 1.05, lowest bulk ESS 17 against 100, one divergent transition in 2,000
draws; exports fit R-hat 1.41 with 360 divergences) and the page calls the estimates
provisional. Ground (v) is a strong new reason to down-weight, so the temper is **cut
0.35 → 0.25**. Staleness is **not** a ground — the build was re-run on 22 Nov with data to
18 Nov, two days before this anchor.

---

## 6. Result, and how the CSV values follow

```
deterministic medians            rho_C = 0.4730 (×2.11)   rho_D = 0.6564 (×1.52)
Monte-Carlo, likelihoods OFF     rho_C = 0.4638 (×2.16)   rho_D = 0.6526 (×1.53)
Monte-Carlo posterior            rho_C = 0.4598 (×2.17)   rho_D = 0.6482 (×1.54)   ESS 261,900/300,000
```

Deterministic arithmetic, reproducible by hand from the medians in §5:

```
channel mix = (1 − 0.664)×0.950 + 0.664×0.622 = 0.31920 + 0.41301 = 0.73221
rho_D       = 0.73221 × 0.911 × 0.984                          = 0.65637
CFR_adj(ER) = 0.5056 / 0.994                                   = 0.50865
rho_C       = (0.365 / 0.50865) × 0.65637 × (0.988 / 0.984)    = 0.47291
```

(The Monte-Carlo medians sit below the deterministic ones because the priors are asymmetric on
the logit/log scales; both are printed.)

The CSV rows are the **posterior quantiles** of `rho_C` and `rho_D` at the 5th, 10th, …, 95th
percentiles, rounded to 3 dp, with `underreporting_rate = 1 − reporting_rate` and
`underreporting_factor = 1 / reporting_rate` computed **from those rounded values** and with the
tails reversed (both transforms are decreasing). No forecast value is typed into any script.

### Why cases and deaths differ

The delay-adjusted fatality among **ascertained** cases is 0.5056 on the series basis and
0.5086 on the ever-reported basis — about **1.39×** the assumed true CFR among all symptomatic
cases (0.365). That ratio *is* the case/death ascertainment gap: a confirmed-case series whose
members die at 1.39 times the population rate is one that is missing the milder half of the
disease. Mechanistically the asymmetry is structural: deaths have a dedicated **active**
detection arm — death alert → safe-and-dignified burial → post-mortem swab — with no
counterpart for mild living cases, who are reached only if they present or if a contact
investigation finds them. Within this window the asymmetry is visible directly: ~144 death
alerts a day are notified nationally against ~35 confirmed deaths; post-mortem samples carry
27–37% positivity against 4–22% among living suspects; two thirds of the epicentre's new
confirmations arise outside the contact lists (Africa CDC's national figure is 80%); while only
53.1% of *investigated* living suspects reached a centre. The implied true CFR comes back at
**0.361**, inside the pooled BDBV benchmark of 0.258–0.402, which is the model's main internal
consistency check on the split.

**Note the direction of this round's moves.** Raising `rho_out` raises `rho_D` *and*, through
the coherence identity, raises `rho_C` proportionally; raising `harm_D` raises `rho_C` only;
trimming the external case factor lowers `rho_C` only. The first two push the case rate up by
about +0.011 and the third pulls it back by about −0.003, netting +0.008 (0.452 → 0.460), while
the death side moves on the mechanism alone (0.641 → 0.648).

### Implied corrected totals (context only — the CSV reports rates and factors)

- **Cases**: 11,762 / 0.460 ≈ **25,570** (90% ≈ 19,600 – 34,500).
- **Deaths**: on the ever-reported base (5,775 / 0.994 = 5,810) ÷ 0.648 ≈ **8,965**
  (90% ≈ 7,910 – 10,930). Read off the series anchor alone it is 5,775 / 0.648 ≈ 8,910.
- **Cross-check against the two live external anchors — the standing tension has closed.**
  Imperial/INRB's 46% detection applied to this anchor gives **11,762/0.46 = 25,570
  infections**, identical to our implied corrected *symptomatic* case total to the nearest ten.
  epiforecasts' 60% CrI on cumulative infections, scaled to this anchor (×11,762/11,680), is
  **20,244 – 29,263** with a log-central 24,339, and 25,570 sits comfortably inside it. Last
  round our implied total sat just *above* epiforecasts' 30% interval; this round both anchors
  accommodate it. (Strictly, symptomatic cases cannot exceed infections, so sitting *exactly
  on* the Imperial figure means the model is implicitly assuming almost no asymptomatic
  infection — a residual tension noted in §8.)

### Posterior sensitivity (full 120k-draw re-runs, `…_sensitivity.json`)

The BASE row reads ×2.18 against the CSV's ×2.17 because the re-runs use 120,000 draws and a
different draw stream — one rounding step of Monte-Carlo noise.

| variant | case factor | death factor | implied true CFR |
|---|---|---|---|
| **BASE** | **×2.18 [1.66, 2.93]** | **×1.54 [1.31, 1.89]** | 0.361 |
| `harm_D` = 1.000 (block spurious) | ×2.16 | ×1.55 | 0.361 |
| `harm_D` = 0.992 (last round's value) | ×2.18 | ×1.54 | 0.361 |
| `harm_D` = 0.948 (block wholly real) | ×2.22 | ×1.53 | 0.368 |
| `rho_out` at the FULL pooled swab/alert 0.470 | ×2.33 | ×1.75 | 0.381 |
| `rho_out` at the ROBUST pooled 0.621 | ×2.18 | ×1.54 | 0.361 |
| `rho_out` at the ROBUST2 pooled 0.687 | ×2.12 | ×1.47 | 0.353 |
| `rho_out` at last round's 0.615 | ×2.18 | ×1.55 | 0.361 |
| `rho_out` at Ituri swab/body reached 0.762 | ×2.05 | ×1.39 | 0.344 |
| `rho_out` at WHO week-46 burial completion 0.904 | ×1.94 | ×1.25 | 0.329 |
| `rho_out` at the Mongbwalu record review 0.559 | ×2.24 | ×1.62 | 0.369 |
| `resid` at last round's 0.908 | ×2.18 | ×1.55 | 0.361 |
| `resid` at its lower bound 0.812 | ×2.29 | ×1.69 | 0.376 |
| `f` at last round's 0.663 | ×2.18 | ×1.54 | 0.361 |
| `c_true` at the pooled BDBV 0.328 | ×2.32 | ×1.52 | 0.332 |
| `c_true` at the EID adjusted 0.314 | ×2.35 | ×1.52 | 0.329 |
| external case likelihood off | ×2.06 | ×1.52 | 0.375 |
| external case median at 2.17 (Imperial/INRB only) | ×2.17 | ×1.53 | 0.360 |
| external case median at 2.07 (epiforecasts only) | ×2.06 | ×1.52 | 0.375 |
| external case likelihood at last round's 2.50 | ×2.20 | ×1.55 | 0.358 |
| external death likelihood off (temper 0) | ×2.17 | ×1.53 | 0.360 |
| external death likelihood at full weight | ×2.19 | ×1.56 | 0.363 |
| external death likelihood at last round's temper 0.35 | ×2.18 | ×1.55 | 0.361 |

Deterministic single-parameter sweeps (printed by the model) span ×4.85–×1.49 on cases as
`c_true` moves across its full benchmark range, and ×1.21–×1.82 on deaths as `rho_out` moves
from WHO's week-46 completion reading to its floor. `c_true` and `rho_out` remain the two
parameters that matter most.

---

## 7. Comparison with the previous round (2026-11-17)

`prior_forecasts/` is not mounted in this run; the comparison is against
`forecasts/underreporting/2026-11-17_full.csv` in the repository.

| | 2026-11-17 (anchor 2026-11-14) | **2026-11-24 (anchor 2026-11-20)** |
|---|---|---|
| cases, reporting rate | 0.452 [0.333, 0.602] | **0.460 [0.341, 0.600]** |
| cases, factor | ×2.21 [1.66, 3.00] | **×2.17 [1.67, 2.93]** |
| deaths, reporting rate | 0.641 [0.521, 0.756] | **0.648 [0.529, 0.765]** |
| deaths, factor | ×1.56 [1.32, 1.92] | **×1.54 [1.31, 1.89]** |

**How the previous round compared with what was observed.** Last round made four live bets.
All four can now be scored:

1. **`harm_D` = 0.992 (the +314 Ituri block is mostly spurious).** *Vindicated decisively.* The
   block has been out for twenty reporting days and Ituri's organic trajectory has now overtaken
   the harmonised figure with no step change; Africa CDC and the circulating external tallies
   match the series exactly. `harm_D` is raised again, to 0.994.
2. **`rho_out` = 0.615, a −0.020 cut because "for the first time in four rounds the two
   independent burial measurements point the same way".** *Not vindicated.* WHO's measure did
   not keep falling: on its own comparable weekly pair it is flat at 90.4%, above the 85.0%
   reading that justified the cut, with refusals down 151 → 52; burials per alert rose; Tshopo
   and Bas-Uélé recovered. And the INSP side of the "agreement" turns out to be contaminated —
   two days of this window carry arithmetically impossible swab counts, and the same failure
   mode is the most likely explanation of last round's four anomalous days. I have restored
   +0.007 of the cut, deliberately less than half, because the restoration itself rests on a
   level comparison across non-aligned WHO weeks.
3. **`resid` = 0.908, held because the cascade signals pointed both ways.** *Vindicated.* They
   still point both ways, and holding was right: testing coverage improved again (+20.6% samples
   per confirmed case) and WHO's contact follow-up turned up, while Haut-Uélé dropped out of the
   alert table twice and whole health facilities closed. +0.003 this round.
4. **The standing lesson — "a one-window throughput move is not an ascertainment trend".**
   *Applied again, in both directions.* A further −6% fall in the headline FULL pooled swab
   ratio bought no cut at all, and a five-point higher level on WHO's completion measure bought
   only +0.007. What *did* earn a move is a signal that has now pointed the same way for two
   consecutive windows (test coverage, contact follow-up).

Last round also flagged a standing tension: the implied corrected case total sat just above
epiforecasts' 30% interval. **That tension has closed** — 25,570 is inside their 60% interval
scaled to the anchor and exactly on the Imperial/INRB figure.

**What I changed, and why**

1. **A falsifiable test replaced a judgment call.** The "robust" reading of the INSP swab ratio
   is no longer an eyeball decision: a day is rejected only if its national narrated swab total
   is below that day's confirmed community deaths, which is arithmetically impossible. Both the
   test and the province-level screen are asserted in code, so the robust/full bracket is
   reproducible rather than curated.
2. **`rho_out` 0.615 → 0.622 (+0.007)**, sized from two explicit calibrations (§5.2), with the
   lower bound narrowed 0.430 → 0.440 and the upper widened 0.785 → 0.795.
3. **`harm_D` 0.992 → 0.994**, on the organic Ituri trajectory overtaking the harmonised figure
   and the full convergence of external tallies. Not taken to 1.000 because suspected cases and
   deaths are reported to be temporarily excluded pending data standardisation.
4. **`resid` 0.908 → 0.911 (+0.003)**, on two consecutive windows of improving test coverage and
   a turn in WHO's contact follow-up, against facility closures and provincial drop-outs.
5. **Added the Imperial College / INRB ascertainment estimate** (46% of infections detected) to
   the case likelihood's elicitation, trimming the median 2.50 → 2.40 and the upper bound
   4.50 → 4.20 and raising the lower bound 1.57 → 1.60. This is the first official quantitative
   ascertainment figure in about three months and the first ever with an uncertainty range.
6. **Cut the external death temper 0.35 → 0.25** because the epiforecasts build now fails its own
   convergence checks and the page calls its estimates provisional. Rebuilt the death factor at
   2.18 [1.22, 3.88] from the 22 Nov build.
7. **Held `c_true` and `rho_etc`**, and added a new coherence check on `c_true` against the
   Imperial figure (implied infection fatality ratio 0.348 ≤ 0.365, asserted in code).

Net: both factors come down slightly (cases ×2.21 → ×2.17, deaths ×1.56 → ×1.54) and both
intervals narrow slightly — which is right, because this week genuinely *removed* uncertainty
in two places (a second independent ascertainment anchor; a test that discriminates real
coverage from narration gaps) rather than merely shifting the central estimate.

---

## 8. Main uncertainties

1. **`c_true` dominates the case estimate.** Across its benchmark range (0.159 health-worker
   crude to 0.517 epiforecasts structural) the case factor runs ×4.85 to ×1.49. No serosurvey
   or community study exists for this outbreak — re-checked at this cutoff — and the
   health-worker subgroup, the only internal anchor, is both lower-bounded and lag-confounded,
   and has not been refreshed since 25 October.
2. **The burial channel remains the widest single-parameter ambiguity.** The pooled swab ratio
   reads 0.470, 0.621 or 0.687 depending on how many days are rejected, and the posterior case
   factor runs ×2.12–×2.33 across that bracket (death factor ×1.47–×1.75). The arithmetic test
   narrows *which* days to reject but not *why* they failed — a narration gap and a real
   multi-province swab-supply interruption would look identical in these summaries, and INSP
   does record swab failures "for lack of infection prevention and control inputs" in the same
   days.
3. **The never-alerted stage of the death channel is still unmeasured.** Every swab ratio
   conditions on an alert having been raised. National death alerts notified rose on the two
   published days (136.6 → 144.0/day), but there is still no denominator.
4. **Both live external anchors are infection-based upper bounds, and our implied corrected
   case total now sits exactly on one of them.** That means the model is implicitly assuming
   almost no asymptomatic or paucisymptomatic BDBV infection. If asymptomatic infection is a
   material share, the true symptomatic-case factor is *lower* than ×2.17 and this estimate is
   too pessimistic on the case side; nothing in the permitted evidence resolves it.
5. **The Imperial/INRB deck's own denominator does not reconcile with the series**: 10,100
   observed cumulative cases at 8 Nov against the series' 10,990, an unexplained 8% shortfall.
   If their denominator is a cleaned or onset-dated subset, "46% detected" refers to a
   different base than the one I applied it to.
6. **The epiforecasts fit now fails its convergence checks** (R-hat 1.12, bulk ESS 17) and the
   page says so. It is the only *live* model besides the deck, it is tempered for exactly that
   reason, and it is not independent of the IDM preprint.
7. **Official multipliers are 83–101 days stale**, and the third Emergency Committee passed
   without a refresh. WHO's 3–4× dates from 28 Aug on indicators to 12 Aug, when the outbreak
   was half its present size; the direction of the staleness bias is not obvious.
8. **`harm_D` is close to resolved but the system is not.** Contagion Live reports suspected
   cases and deaths temporarily excluded pending data standardisation with totals expected to
   change; Ituri still cannot allocate 493 confirmed deaths to a health zone; and external
   outlets published national totals spanning roughly 565 cases and 304 deaths over six days,
   with the identical pair 11,762/5,775 credited to two different institutions on the same day.
9. **Insecurity is deteriorating at or just after the anchor** — the Cantine-Aloya aftermath
   (>1,000 contacts lost, three confirmed cases unlocated), total facility closures at Lwemba,
   Mambasa and Niania, a response team pinned down 21–23 Nov, army clashes in Djugu from
   22 Nov. The ascertainment consequences will land in later windows, not this one, so this
   nowcast may be reading the last good week before a fall.
10. **Composition shift.** North Kivu's confirmed CFR reached 55.9% on 20 Nov against Ituri's
    47.2%, and the outbreak keeps touching provinces with far weaker ascertainment (Haut-Uélé,
    which transmitted no alert data twice in this window; Bas-Uélé, whose laboratory lacks a
    cold chain; Nord-Ubangi, where local actors say there is no isolation unit). A national
    average that looks stable can deteriorate quickly.
11. **The contact denominator is still unstable** (35,559 → 29,891 → 35,643 across six days),
    so every contact-based *daily* coverage figure in this window remains uninterpretable; only
    WHO's weekly measure is comparable.

---

## 9. Self-check

Run: `/usr/bin/python3 -I reasoning/code/2026-11-24_underreporting-full_selfcheck.py` →
**PASSED** (exit 0). The script re-reads the emitted CSV from disk (nothing is taken from the
model's memory) and re-derives the anchor independently from the series. Confirmed:

- `reporting_rate` ∈ (0,1] on every row; `underreporting_rate` ∈ [0,1);
  `underreporting_factor` ≥ 1.
- Per metric the three quantities are the **same distribution** under the transforms: for every
  index *i*, `underreporting_rate[i] = 1 − reporting_rate[18−i]` (tolerance 5e-4) and
  `underreporting_factor[i] = 1 / reporting_rate[18−i]` (tolerance 5e-3), checked for the
  median and all nine bound pairs — e.g. cases: median 0.460 → 0.540 and ×2.17;
  `underreporting_rate` lo90 0.400 = 1 − 0.600 (`reporting_rate` hi90);
  `underreporting_factor` hi90 2.93 = 1/0.341 (`reporting_rate` lo90).
- Ordering `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90` on all six rows.
- Exactly **6 rows**; header matches the contract exactly and is byte-identical to
  `2026-11-17_full.csv`; no `horizon` or `days_from_anchor` column; `country` = DRC on every
  row; `anchor_date` = 2026-11-20 matches the series-derived anchor; rates to 3 dp and factor
  to 2 dp.
- Case/death difference justified in §6 and consistent in sign (`rho_C` < `rho_D`).
- Every CSV value is a posterior quantile produced by
  `reasoning/code/2026-11-24_underreporting-full_model.py`; no forecast value is typed into any
  script.
- Every current-outbreak figure traces to an in-repo file (`DRC_numerical_data_daily.csv` for
  all counts; the summary JSONs for the window indicators), and every web input is cited in §3
  with a URL and a date, all published at or before 2026-11-24T00:00Z.
