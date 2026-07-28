# Four-week-ahead numbers forecast — 2026 Bundibugyo virus disease outbreak (DRC, Uganda)

- **forecast_date:** 2026-07-28 (run context; Tuesday)
- **Output:** `/home/user/Ebola-Forecast-Claude-all-data-Full/forecasts/numbers/2026-07-28_full.csv`
- **Model script:** `/home/user/Ebola-Forecast-Claude-all-data-Full/reasoning/2026-07-28_numbers-forecast-full_model.py` (seed 20260728, 200,000 draws)
- **Diagnostic fit script:** `/home/user/Ebola-Forecast-Claude-all-data-Full/reasoning/2026-07-28_numbers-forecast-full_fit.py`
- **Basis:** reported **laboratory-confirmed** cases and **deaths among confirmed cases**. Suspected/probable cases and deaths are excluded.
- **No prior forecast existed** — `reasoning/` was empty before this run, so this is a cold start with no prior to update.

---

## 1. Affected countries in scope

| Country | Status | Basis |
|---|---|---|
| **DR Congo** | Active transmission, 47 of 48 affected health zones in active transmission across 5 provinces (Ituri, North Kivu, Haut-Uélé, Tshopo, South Kivu) | `data/spread-summaries/spread_summary.json`, DRC country record, `status: active`, `last_confirmed_case_date: 2026-07-25` |
| **Uganda** | Contained but **not closed** — chain silent since 21 Jun 2026, 42-day countdown started 16 Jul 2026, no end-of-outbreak declaration | same file, Uganda country record, `status: silent`, `last_confirmed_case_date: 2026-06-21` |

Excluded: **France** (`status: silent`, last confirmed 2026-06-24) and **Germany** (medevac of a foreign aid worker on 12 Jul 2026, Africa CDC briefs 14–17 Jul). Both are recovered/medevac-only records with no autochthonous transmission, per the instruction to exclude medevac-only cases. South Kivu is included inside the DRC national total but has had no confirmed case since 26 May 2026 (Miti-Murhesa at day 60 on 25 Jul).

---

## 2. Anchors

| Country | anchor_date | Cum. confirmed cases | Cum. confirmed deaths | Implied CFR | Source |
|---|---|---|---|---|---|
| DRC | **2026-07-25** | **3,200** | **1,405** | 43.9% | `data/processed/DRC_numerical_data_daily.csv` (last row) |
| Uganda | **2026-07-21** | **20** | **2** | 10.0% | `data/processed/uganda/numerical_data_uganda_numerical_values.csv` |

**DRC provenance.** `data/processed/DRC_numerical_data_daily_metadata.json` records that the series is mirrored from `INRB-UMIE/BDBV2026-Data`
(`https://raw.githubusercontent.com/INRB-UMIE/BDBV2026-Data/main/data/insp_sitrep/processed/insp_sitrep__national_cumulative_confirmed_cases__daily.csv`,
`…__national_cumulative_confirmed_deaths__daily.csv`, `latest_date: 2026-07-25`, values 3200 / 1405), with an INSP fallback for the same day citing
INSP SitRep n°72 of 25-07-2026 (`https://insp.cd/sitrep-n072-mvb_25-07-2026/`). INSP is the national MoH-level authority and takes precedence over aggregators; Africa CDC's combined DRC+Uganda totals reconcile exactly against it on matching dates (e.g. 21 Jul: 2,556 combined = DRC 2,536 + Uganda 20; deaths 1,035 = 1,033 + 2).

**Uganda provenance.** `data/processed/uganda/numerical_data_uganda_metadata.json` gives `dashboard_as_of_date: 2026-07-21`, `latest_cumulative_confirmed_cases: 20`, `latest_total_persons_tested: 2482`. The snapshot row adds 2 cumulative deaths, 18 recoveries, 0 current admissions, 15 imported / 5 local cases, 831 contacts listed with 821 having completed 21-day follow-up and **0 active contacts**, 2,482 persons tested and 5,465 travellers screened. `numerical_data_uganda_cases.csv` shows the last new confirmed case on **2026-06-21** (19 → 20) and zeros every day thereafter to 2026-07-21.

**Source disagreement, reconciled.** WHO counts Uganda at 21 cases (20 confirmed + 1 probable) and 3 deaths (2 confirmed + 1 probable); Africa CDC and the Uganda MoH dashboard count 20 confirmed and 2 confirmed deaths. Because this forecast is explicitly on the **confirmed** basis, the anchor is 20 / 2. The discrepancy is entirely the single probable case/death and does not affect the confirmed series.

---

## 3. Horizons

Week-endings for this outbreak are **Sundays** — verified from the WHO AFRO situation-report cadence recorded in the summaries (data as of 2026-05-24, 05-31, 06-07, 06-14, 06-21, 06-28, 07-05, 07-12, 07-19: all Sundays, 7 days apart). `+0` is the anchor date; cumulative = anchor + running sum of the `new` medians.

| horizon | horizon_date | weekday | days_from_anchor (DRC, 25 Jul) | days_from_anchor (Uganda, 21 Jul) |
|---|---|---|---|---|
| +1 | 2026-08-02 | Sunday | 8 | 12 |
| +2 | 2026-08-09 | Sunday | 15 | 19 |
| +3 | 2026-08-16 | Sunday | 22 | 26 |
| +4 | 2026-08-23 | Sunday | 29 | 33 |

Because the two anchors differ, the `new` rows are **increments between consecutive horizon dates**, so the first DRC block covers 8 days and the first Uganda block 12 days; blocks +2…+4 are 7 days each. Per-7-day rates are quoted separately below so the underlying trend is readable.

---

## 4. Reporting artefacts identified and how they were handled

1. **22 July 2026 database harmonisation (the big one).** INSP integrated the harmonised Ituri and North Kivu provincial databases: cumulative confirmed cases jumped **2,536 → 2,905 (+369)** and deaths **1,033 → 1,269 (+236)** in one day, while INSP reported only **97 new confirmed cases and 62 new confirmed deaths** as the 24-hour notifications, footnoting that the large increases "result mainly from the integration of the harmonised provincial databases and do not reflect only the notifications of the last 24 hours". Source: `data/context-summaries/context_summary.json` (surveillance_data_quality, DRC) and `data/spread-summaries/spread_summary.json` (DRC country record).
   → **Backlog component = 272 cases and 174 deaths** (death share 174/272 = **0.64**). The trend fit uses 97/62 for that day; the anchor keeps the full reported 3,200/1,405 because the forecast target is the *reported* series.
2. **Earlier consolidations.** Backlog clearance drove much of the 28 May jump (+85 in one day) and a DHIS2 cleaning/harmonisation moved figures on 17 Jun; Haut-Uélé was revised up to 14 then down to 16/10 after harmonisation with Nia-Nia (12–18 Jul); the 17 Jul national total is described as "obtained after retrospective consolidation". INSP repeats in **every report published 21–26 July** that recent fluctuations must be read with caution because of notification delays and progressive data consolidation.
   → Modelled as a recurring stochastic **lump**: probability 0.22 per 7 days, lognormal size (median 170 cases, log-sd 0.85 ⇒ 5–95% ≈ 42–690), death share U(0.45, 0.80).
3. **Missing reporting days.** No sitrep for 2026-06-12, 06-26, 06-28, 07-16 and no 2026-07-26 value. Multi-day gaps are centred on their midpoint and weighted by the number of cases they carry in the log-linear fit; the Sunday 28 Jun cumulative is linearly interpolated (1,274 on 27 Jun, 1,333 on 29 Jun → 1,303.5).
4. **Ascertainment is rising, not saturating.** Ituri test positivity climbed to **51.3% on 25 Jul** (115 of 224 samples), the highest of the outbreak, against 5.2–12.5% in North Kivu; WHO puts Ituri positivity at 37.9–63.3% and reads it as sustained intense transmission. Laboratory decentralisation reached ~60% of plan with 16 operational labs plus INRB Kinshasa/Goma, and new labs opened at Logo (20–21 Jul), Haut-Uélé (21 Jul) and Kasenyi/Tchomia (23–24 Jul). Al Jazeera (27 Jul) reports UNHAS flying samples and says improved detection has identified additional cases.
   → Reported confirmed cases are pushed up by *both* transmission and diagnostic scale-up; the growth term is not discounted for ascertainment, and the upper tail is kept wide.
5. **Right-truncation / reporting suppression.** Response-worker strikes over unpaid salaries repeatedly interrupted operations in Bunia (mid-July demonstration and access blockage; Bunia General Hospital from 15 Jul; ~100 workers at the Elikya CTE on 25 Jul), and insecurity closed the Makeke point of control. Alert investigation in Ituri fell to 53.8% on 23 Jul before recovering to 81.9% on 25 Jul.
   → Modelled as a **suppression** event: probability 0.13 per block, multiplier U(0.40, 0.80), with 50% of the suppressed count carried into the next block.

---

## 5. DRC — the growth read, with arithmetic

### 5.1 Weekly (Sunday) confirmed series, backlog-adjusted

| Week ending | Cum. cases | Weekly new cases | Ratio vs prior week | Cum. deaths | Weekly new deaths | Cum. CFR |
|---|---|---|---|---|---|---|
| 2026-05-24 | 105 | 92 | — | 10 | 6 | 9.5% |
| 2026-05-31 | 321 | 216 | 2.35 | 48 | 38 | 15.0% |
| 2026-06-07 | 550 | 229 | 1.06 | 101 | 53 | 18.4% |
| 2026-06-14 | 808 | 258 | 1.13 | 192 | 91 | 23.8% |
| 2026-06-21 | 1,048 | 240 | 0.93 | 267 | 75 | 25.5% |
| 2026-06-28\* | 1,303.5 | 255.5 | 1.07 | 379.5 | 112.5 | 29.1% |
| 2026-07-05 | 1,624 | 320.5 | 1.25 | 521 | 141.5 | 32.1% |
| 2026-07-12 | 1,963 | 339 | 1.06 | 719 | 198 | 36.6% |
| 2026-07-19 | 2,423 | 460 | 1.36 | 967 | 248 | 39.9% |
| 7 days to anchor 2026-07-25 | 3,200 (reported) | **584** (backlog-adj.) | **1.27** | 1,405 (reported) | **301** (backlog-adj.) | 43.9% |

\*interpolated. The final row's backlog-adjusted daily new confirmations are 79 (19 Jul), 50, 63, **97**, 68, 102, 125 = 584 (deaths 37, 32, 34, **62**, 40, 45, 51 = 301); the reported increments for 22 Jul (369 / 236) are replaced by the 97 / 62 INSP notified.

**Read:** June was near-linear (ratios 0.93–1.13); July accelerated sharply (1.25, 1.06, 1.36, 1.27). Cumulative confirmed cases went 1,624 → 3,200 in 20 days, a factor of 1.97.

### 5.2 Log-linear growth fits (count-weighted, gaps midpoint-centred; `…_fit.py`)

| Window ending 2026-07-25 | daily r | weekly r | weekly ratio | doubling time | λ at anchor |
|---|---|---|---|---|---|
| Cases, last 28 d | 0.0315 | 0.221 | **1.247** | 22.0 d | 91.3/day |
| Cases, last 21 d | 0.0364 | 0.255 | 1.290 | 19.0 d | 94.1/day |
| Cases, last 14 d | 0.0581 | 0.407 | 1.502 | 11.9 d | 104.7/day |
| Deaths, last 28 d | 0.0285 | 0.200 | 1.221 | 24.3 d | 46.7/day |

### 5.3 Central projection

λ(t) = λ₀·exp[(a/k)(1 − e^(−kt))], a = r₁/7 (daily log-growth at the anchor), k = −ln φ / 7 (weekly damping of the growth rate) — the damped log-linear/branching form of Nouvellet et al. (2018).

- **λ₀ = 95 cases/day** at 25 Jul (between the 21- and 28-day fits, leaning recent), lognormal sd 0.09.
- **r₁ = 0.22/week** (ratio 1.246), Normal sd 0.115, truncated [−0.15, 0.50]. Covers the 28-day fit (0.221), the 21-day fit (0.255) and June's 0.05–0.12, and admits a stall.
- **φ = 0.80/week** (Normal sd 0.16, truncated [0.38, 1.08]), i.e. the growth rate decays ~20%/week and can also fail to decay at all.
- Process/reporting noise: multiplicative lognormal, log-sd **0.13**, taken from the scatter of observed week-on-week growth ratios (1.06, 1.13, 0.93, 1.07, 1.25, 1.06, 1.36, 1.27).

Resulting **median weekly-new confirmed cases (per 7 days)**: 767 → 926 → 1,044 → 1,146 for the four week-endings (growth 1.21, 1.13, 1.10 — decelerating but still expanding). Median cumulative: **4,077 → 5,003 → 6,047 → 7,193**, i.e. reported confirmed cases roughly **2.25× the anchor by 23 Aug**, slightly slower than the 1.97× actually delivered in the preceding 20 days.

**No turning point was imposed** because the qualitative evidence does not support one (§7).

### 5.4 Deaths and the CFR

Deaths lag cases, so new deaths in block *h* are modelled as κ_h × [0.5·cases_h + 0.5·cases_{h−1}] (7-day-equivalent), plus the death share of any harmonisation lump.

Observed κ (weekly new deaths / that blend):

| Week ending | 06-28 | 07-05 | 07-12 | 07-19 | 7 d to 07-25 |
|---|---|---|---|---|---|
| κ | 0.454 | 0.491 | 0.600 | 0.621 | **0.601** (= 301 / [0.5·584 + 0.5·418]) |

κ path used: **0.595, 0.580, 0.566, 0.552** (a slow decline as recoveries and bed capacity grow: recoveries 273 on 5 Jul → 469 on 19 Jul → 571 on 25 Jul; national beds ~750 on 12 Jul → 841 on 19 Jul → **941 on 25 Jul**, 800 Ituri + 141 North Kivu). Persistent level sd 0.070, per-block sd 0.040, clipped to [0.30, 0.76].

The implied **cumulative confirmed CFR** is hard-clipped to **[0.38, 0.58]** in every draw. Realised median path: **46.1% → 47.2% → 48.2% → 48.9%**, 90% band 43–55% at +4. This is a decelerating continuation of the observed drift (25.5% → 29.1% → 32.1% → 36.6% → 39.9% → 43.9%, i.e. +3 to +4 pp per week, damped here to ~+1 to +2 pp per week), and it stays inside the band supported by prior Bundibugyo outbreaks: **40%** among 43 acute-phase confirmed cases in Uganda 2007–08 (MacNeil et al. 2010) and **54.8%** overall (50.0% among ETC-treated confirmed, 93.8% among community probables) in Isiro, DRC, 2012 (Kratz et al. 2015). It is also consistent with this outbreak's own resolved-case arithmetic: 1,405 deaths / (1,405 + 571 recovered) = 71% among resolved, with 1,224 cases still unresolved — so the reported CFR still has headroom to rise.

---

## 6. Uganda — the read

- 20 confirmed cases / 2 confirmed deaths, unchanged since 21 Jun 2026 (37 days before forecast_date). 18 recovered, 0 in isolation, all 831 contacts through 21-day follow-up with 0 active, 2,482 persons tested (0.8% positivity).
- Uganda entered the **42-day countdown on 16 Jul 2026** after the last patient tested negative a second time and was discharged; an end-of-outbreak declaration is expected around **27 Aug 2026** — *after* the +4 horizon (23 Aug). The chain therefore still counts as affected but is expected to stay flat.
- No BDBV vaccine is deployed anywhere (Oxford ChAdOx1 BDBV is Phase I in the UK only), so there is no pharmaceutical brake or push on either country's numbers within the horizon.

**Importation hazard.** Zero new Ugandan confirmed cases over 22 Jun – 25 Jul while DRC reported **3,200 − 1,048 = 2,152** new confirmed cases. A Jeffreys Gamma(0.5, 2152) posterior for "detected Ugandan importations per DRC confirmed case" is drawn per simulation and multiplied by a control factor U(0.35, 0.95) representing the border regime documented in-repo: 80 of 95 planned points of entry/control activated on 25 Jul (84.2%; 80 of 96, 83.3%, on 24 Jul), mobile laboratories at Bwera and Arua, the Kasenyi lab launched 23 Jul under DRC–Uganda cross-border coordination, and the closure of the medical-referral pathway into Kampala that produced the original 15 importations. The hazard is then applied to each simulation's own forecast DRC incidence, so Uganda's risk grows with DRC's epidemic.

Counter-pressure keeping the hazard non-trivial: three DRC health zones on the Uganda border are actively transmitting — **Ariwara** (first case 11 Jul, last 20 Jul), **Mahagi** (first 15 Jul, last 25 Jul) and **Aru** (resumed 17 Jul after six silent weeks) — and `data/raw/bdbv2026_mobility_data/data/cross-border-movements/processed/cross_border__poe_passengers__static.csv` puts recorded outbound passenger volumes at Odramacaku (Ariwara) 448/day, Vurra (Aru) 566/day and Goli (Mahagi) 593/day, i.e. **~11,250 crossings/week at those three points alone** and ~30,500/week across all seven mapped points (Busunga/Kamango 1,308/day and Mpondwe/Mutwanga 1,047/day are the largest). Africa CDC repeats in every brief that these zones sustain the cross-border risk.

Resulting probabilities: **P(≥1 new confirmed case) = 11.1% / 11.6% / 13.0% / 14.3%** per block, **32.6% cumulative by 23 Aug**. Cluster size given an importation follows a chain with R_eff ≈ 0.33 (Uganda realised 20 cases from 15 importations), so the median outcome is a single case. Death probability per Ugandan case Beta(2.2, 5.5) (mean 0.286) — between Uganda's realised 10% confirmed CFR and DRC's 43.9%, because a re-importation now would arrive from an Ituri epicentre where >60% of deaths occur in the community.

Median path is therefore **flat at 20 cases / 2 deaths at every horizon**, with the upside carried in the upper bounds (cumulative cases hi90 21 → 23 → 24 → 25; cumulative deaths hi90 2 → 3 → 3 → 4). Note that the 95th percentile of *weekly-new* Ugandan deaths is genuinely 0 at +1 and +2 (P(≥1 death in a single week) ≈ 2–4%); it becomes 1 at +3 and +4. Forcing it higher would be miscalibrated; the real upside is visible in the cumulative rows.

---

## 7. Qualitative evidence that set the trend and the interval width

Everything below is from `data/web_research/*.json`, `data/context-summaries/context_summary.json`, `data/npi-summaries/npi_summary.json` and `data/pharma-summaries/pharma_summary.json`.

**Pushing the central path up / keeping a turning point out:**
- Contact tracing is far short of need. Xinhua (22 Jul, quoting Africa CDC DG Kaseya): ~97,000 contacts should have been traced, only ~10,000 identified and 8,500 actively followed. STAT/AP (22 Jul): **<9% of expected contacts monitored, ~80% of new cases from unknown transmission chains**, **>60% of deaths in the community before people access care**. INSP's own national follow-up rate of listed contacts was 77.8% on 25 Jul against a 95% target, and Ituri's rate fell to 72.1–75.6% with 10 health zones failing to report on 25 Jul.
- Response-worker strikes over months of unpaid salaries repeatedly paralysed care at the Elikya CTE in Bunia (MediaCongo 25 Jul, Al Jazeera 25 and 27 Jul, Euronews 24 Jul); >100 health workers infected with ~35 deaths.
- Insecurity: M23 and ADF activity, ~90% of cases in remote Ituri; UN OCHA (8 Jul) recorded **76 security incidents against responders since 15 May with ≥45 injured**; the Nyakunde hospital attack (mid-July) let up to 10 Ebola patients abscond.
- Community resistance: refusal of safe burials and barrier measures across all five provinces (Radio Okapi 27 Jul), treatment-centre arson at Rwampara and Mongbwalu, and the "the disease is not real" narrative.
- Onward geographic expansion: 47 → 48 affected health zones (Rungu, Haut-Uélé, 23 Jul), spread into Haut-Uélé and Tshopo in mid-July, and a single-introduction/sustained-human-transmission phylogeny (INRB, 139 genomes, virological.org, 9 Jul) — no evidence of multiple seeding events being burnt out.
- WHO estimates true burden at **2–4× reported** (STAT 22 Jul) / "more than double" (Al Jazeera 25 Jul). This is not applied to the point forecast — the target is *reported* counts — but it argues that reported counts have room to keep climbing as detection improves.
- Mobility structure: Flowminder short-trip destination rankings out of the Bunia/Mongbwalu/Rwampara cohort put Lita 21.6%, Nizi 16.3%, Bambu 12.0%, Nyankunde 6.8%, Tchomia 6.6% — all of which subsequently became affected zones, so within-Ituri diffusion has been following the observed mobility gradient.

**Pushing the central path down / damping the growth rate:**
- Case-management capacity is growing (750 → 941 beds in 13 days; recoveries 273 → 571 in 20 days), and laboratory decentralisation is ~60% complete with new labs at Logo, Haut-Uélé and Kasenyi.
- South Kivu passed 42 days without a case (7 Jul) and Miti-Murhesa reached day 60 on 25 Jul; nine health zones passed 21 days at various points — silence is achievable zone by zone, though Rimba broke a 25-day silence and Aru broke a six-week one.
- PARTNERS (MBP134, remdesivir) and EBO-PEP (obeldesivir post-exposure prophylaxis) trials are enrolling, and DRC released US$50 m; Africa CDC is appealing for US$1.4 bn. Trial enrolment is far too small to move national counts in four weeks.
- Free care is being rolled out in four priority Ituri health zones.

**Widening the intervals:** the 22 Jul harmonisation precedent, ongoing Haut-Uélé/Tshopo database reconciliation, contradictory contact-tracing statistics across outlets (<9% vs 77–87%, unreconciled), Ituri reporting completeness of 75–78% at times, and recurrent strike/insecurity-driven reporting interruptions.

---

## 8. Key assumptions

1. INSP daily sitreps continue to be published at roughly the current cadence and remain the reported series being forecast. A change in case definition, a switch to weekly-only reporting, or a mass retrospective reclassification would invalidate the increments.
2. Reported growth is a mix of true transmission and improving ascertainment; both are assumed to continue, with the *growth rate* (not the level) decaying ~20%/week.
3. Deaths remain tied to cases via κ ≈ 0.55–0.60 on a half-lagged blend, with cumulative confirmed CFR constrained to 38–58%.
4. No vaccine deployment and no therapeutic rollout large enough to change national counts within four weeks.
5. Uganda's 42-day countdown runs to ~27 Aug, so no end-of-outbreak declaration falls inside the horizon; the count can only move upward, via re-importation.

## 9. Where the data were too thin for a defensible forecast

- **No 2026-07-26 DRC value**, so the week-ending-26-July total is latent; it is inferred from the fitted daily rate rather than observed, and this uncertainty is carried in the λ₀ prior (lognormal sd 0.09).
- **Suspected deaths stopped being reported after 2026-07-11** (`national_cumulative_suspected_deaths` last value 91). No probable-death or excess-mortality forecast is attempted; the local claim of ">100 deaths" in Heritage health area, Djugu (Radio Okapi 15 Jul) is unconfirmed by authorities and is not incorporated.
- **No subnational forecast.** Health-zone-level counts are repeatedly revised by harmonisation (Mongbwalu 364 → 482, Nizi 224 → 308, Bunia CFR 33.5% → 25.1%, Rwampara 32.2% → 48.0% on 22 Jul alone), so only national totals are forecast.
- **Uganda's importation hazard rests on a 5-week zero-run**, one structural break of unknown size, and static (May-2026) point-of-entry passenger means. Its 90% bounds should be read as order-of-magnitude, not precise.
- **Mobility data are structural, not temporal.** OSRM (Mar 2026), IOM DTM (to Dec 2025) and the Flowminder April matrix are snapshots; only the Flowminder short-trip cohorts (30 Apr – 8 Jun 2026) overlap the outbreak, and their origin rows are duplicated cohort aggregates. They informed the qualitative spread and cross-border risk reads, not a fitted metapopulation coupling.

---

## 10. Sources

### In-repository (all outbreak figures)
| Path | Used for |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | DRC anchor, full daily confirmed case/death series |
| `data/processed/DRC_numerical_data_daily_metadata.json` | Upstream URLs, INSP SitRep n°72 (25-07-2026), gap fallbacks |
| `data/processed/outdated_INSP_reports.csv` | Superseded-report audit (n°18, n°49, 19 May) |
| `data/processed/uganda/numerical_data_uganda_numerical_values.csv` | Uganda anchor (20 / 2), contacts, testing, imported vs local |
| `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda daily case series, last new case 2026-06-21 |
| `data/processed/uganda/numerical_data_uganda_metadata.json` | Dashboard as-of date 2026-07-21 |
| `data/spread-summaries/spread_summary.json` | Country/province/health-zone status, daily new 20–25 Jul, Uganda 42-day countdown, Mahagi/Aru/Ariwara |
| `data/context-summaries/context_summary.json` | 22 Jul harmonisation split, test positivity, alert investigation, contact follow-up, PoE activation |
| `data/npi-summaries/npi_summary.json` | Response measures by province through 26 Jul |
| `data/pharma-summaries/pharma_summary.json` | Bed capacity 941 (25 Jul), CTE build-out, PARTNERS / EBO-PEP trials, free care |
| `data/web_research/effectiveness_summary.json` | Contact-tracing shortfall, strikes, insecurity, lab/sample logistics, trials |
| `data/web_research/acceptance_summary.json` | Burial refusal, treatment-centre avoidance, arson, responder violence |
| `data/web_research/other_findings_summary.json` | Reported-vs-true burden 2–4×, funding, PM visit, coverage discrepancies |
| `data/web_research/flexible_summary.json` | INRB genomic epidemiology (139 genomes, single introduction) |
| `data/raw/bdbv2026_mobility_data/data/cross-border-movements/processed/cross_border__poe_passengers__static.csv` | PoE passenger volumes (Ariwara 448/d, Aru 566/d, Mahagi 593/d, …) |
| `data/raw/bdbv2026_mobility_data/README_bdbv2026_mobility_data.md` | Mobility dataset inventory, coverage and limits |

### Web (method and historical parameters only — no current-outbreak figures taken from the web)
- Nouvellet P, Cori A, Garske T, *et al.* **A simple approach to measure transmissibility and forecast incidence.** *Epidemics* 2018;22:29–35. <https://www.sciencedirect.com/science/article/pii/S1755436517300245> (accessed 2026-07-28) — the log-linear growth-rate estimation + forward projection design used here.
- WHO Ebola Response Team. **Ebola Virus Disease in West Africa — The First 9 Months of the Epidemic and Forward Projections.** *N Engl J Med* 2014;371:1481–95. <https://www.nejm.org/doi/full/10.1056/NEJMoa1411100> (accessed 2026-07-28) — EVD incubation 11.4 d, serial interval / generation time **15.3 ± 9.3 d**; motivates the ~1-week case→death lag and the half-lagged death blend.
- MacNeil A, Farnon EC, Wamala J, *et al.* **Proportion of Deaths and Clinical Features in Bundibugyo Ebola Virus Infection, Uganda.** *Emerg Infect Dis* 2010;16(12). <https://wwwnc.cdc.gov/eid/article/16/12/10-0627_article> (accessed 2026-07-28) — 56 confirmed cases; **17/43 acute-phase confirmed died, CFR 40%**. Lower bound of the BDBV CFR band.
- Kratz T, Roddy P, Tshomba Oloma A, *et al.* **Ebola Virus Disease Outbreak in Isiro, Democratic Republic of the Congo, 2012.** *PLoS ONE.* <https://pmc.ncbi.nlm.nih.gov/articles/PMC4479598/> (accessed 2026-07-28) — 62 cases (36 confirmed, 21 probable, 5 suspect), 34 deaths, **CFR 54.8%**; ETC-treated confirmed 50.0%, community probable 93.8%. Upper bound of the BDBV CFR band and the rationale for a high community-death CFR.
- **Analyzing and forecasting the Ebola incidence in North Kivu, the Democratic Republic of the Congo from 2018–19 in real time.** *Epidemics.* <https://www.sciencedirect.com/science/article/pii/S1755436519300234> (accessed 2026-07-28) — precedent for real-time EVD incidence forecasting with sub-exponential / damped growth. (Author list not verified in this run; cited by title and URL.)
- **Assessing reporting delays and the effective reproduction number: the Ebola epidemic in DRC, May 2018–January 2019.** *Epidemics.* <https://www.sciencedirect.com/science/article/pii/S175543651830166X> (accessed 2026-07-28) — motivates the explicit backlog / right-truncation handling in §4. (Author list not verified in this run; cited by title and URL.)

---

## 11. Self-check results

Run against `forecasts/numbers/2026-07-28_full.csv`:

- Header matches the required schema exactly. **32 rows, 16 per country** (2 metrics × 2 types × 4 horizons).
- `lo90 ≤ lo50 ≤ median ≤ hi50 ≤ hi90` on every row; all values are non-negative integers.
- 50% and 90% interval widths are non-decreasing with horizon for every country × metric × type.
- Cumulative medians equal anchor + running sum of the `new` medians (DRC cases 3,200 + 877 + 926 + 1,044 + 1,146 = 7,193; DRC deaths 1,405 + 473 + 485 + 554 + 602 = 3,519; Uganda 20 and 2 flat). Every cumulative `lo90` ≥ anchor.
- Implied cumulative CFR (median rows) 46.1% / 47.2% / 48.2% / 48.9% for DRC — inside the 40–55% band supported by BDBV 2007-08 and 2012 and by this outbreak's own trajectory. Uganda flat at 10.0%.
- All four `horizon_date` values are Sundays; `days_from_anchor` 8/15/22/29 (DRC) and 12/19/26/33 (Uganda).
- Every figure traces to an in-repo file (§10) or, for method/historical parameters, to a cited publication.

**Scope caveat.** This forecasts *reported confirmed counts only*. It does not forecast the true (under-ascertained) burden — WHO puts that at 2–4× reported — nor a change in curve shape, nor spillover to new countries beyond the modelled Uganda re-importation hazard.
