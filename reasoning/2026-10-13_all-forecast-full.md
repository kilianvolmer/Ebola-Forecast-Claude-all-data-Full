# 2026 Bundibugyo virus disease (DRC) — combined five-deliverable forecast, 2026-10-13

One pass, one shared frame, one Monte Carlo. All five CSVs are read off the same 100,000
simulated paths and the same reporting-rate draws, so the Step-4 coherence relations hold
structurally rather than by hand-adjustment.

| deliverable | file | rows |
|---|---|---|
| 3.1 numbers | `forecasts/all/numbers/2026-10-13_full.csv` | 16 |
| 3.2 turning points | `forecasts/all/turning_points/2026-10-13_full.csv` | 40 |
| 3.3 spillover | `forecasts/all/spread/2026-10-13_full.csv` | 80 |
| 3.4 underreporting (nowcast) | `forecasts/all/underreporting/2026-10-13_full.csv` | 6 |
| 3.5 late reporting (backfill) | `forecasts/all/future_underreporting/2026-10-13_full.csv` | 18 |

Code (re-runnable, seed `20261013`, `/usr/bin/python3.13` with numpy 2.5.3 / scipy 1.18.1):

* `reasoning/code/2026-10-13_all-forecast-full_fit.py` — series integrity, shared frame,
  day-of-week factors, negative-binomial log-linear trend fits over eight nested windows plus
  two short "local" fits, growth→R, weekly aggregation, CFR deconvolution, provincial
  decomposition, laboratory and response indicators. Writes `…_fit.json`.
* `reasoning/code/2026-10-13_all-forecast-full_model.py` — the shared 100,000-path Monte Carlo
  that produces all five deliverables, plus the CFR deconvolution blend, the reporting-rate
  importance resampling, the late-reporting scenario draws and the spillover calibration.
  Writes `…_draws.json`. **Every judgment call is a named parameter in its `P` block.**
* `reasoning/code/2026-10-13_all-forecast-full_write_csv.py` — CSV writer (rounding, the
  monotone transforms of 3.4 and the 2-dp closure of 3.2 only; **no forecast value is typed in**).
* `reasoning/code/2026-10-13_all-forecast-full_validate.py` — **1,314 automated checks, all pass.**
* `reasoning/code/2026-10-13_all-forecast-full_score_prior.py` — scores the 2026-10-06 round
  against what the series has since recorded (§11).
* `reasoning/code/2026-10-13_all-forecast-full_sensitivity.py` — five variants of the four
  judgment calls that move the headline numbers most (§5.6).

---

## 1. Sources

### 1.1 Outbreak data — in-repo only (no current-outbreak figure is taken from the live web)

| file | what was taken |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | INSP SitRep daily national cumulative confirmed cases / deaths, 2026-05-14 → **2026-10-10** (**8,978 / 4,336**). Verified strictly monotone in both metrics over the whole series (`…_fit.py` prints `non-monotone steps: [] []`). **This is the only source of the forecast targets and of the anchor.** |
| `data/processed/DRC_numerical_data_daily_metadata.json` | provenance of the series (INRB-UMIE / BDBV2026-Data mirror of the INSP SitRep processed CSVs). |
| `data/spread-summaries/spread_summary.json` | INSP SitRep **N°143–149** (reporting days 2026-10-04 → 10-10) and WHO AFRO external situation report **21** (data as of 2026-10-04): daily national new confirmed cases with provincial splits, community-death / intra-CTE death splits, per-province cumulative confirmed cases and deaths, health-zone status (85 location records, last report 2026-10-11). Used for (a) the three days the daily CSV leaves blank, (b) the provincial decomposition and (c) the community-death share. |
| `data/context-summaries/context_summary.json` | laboratory volume and positivity by day, contact-follow-up rates, alert cascade with denominators, investigation→referral gap, safe-burial / post-mortem-swab performance, point-of-entry functionality, security and access constraints, WHO's 4 October weekly assessment. |
| `data/npi-summaries/npi_summary.json`, `data/pharma-summaries/pharma_summary.json` | safe-burial and IPC performance by province, treatment-centre capacity and occupancy, vaccination counts and coverage by province, trial status. |
| `data/processed/uganda/numerical_data_uganda_{cases,numerical_values}.csv` + `…_metadata.json` | Uganda MoH dashboard snapshot as of **2026-07-28** ("Updated 77 days ago"): 20 confirmed cases, 2 deaths, 15 imported, 5 local; last confirmed case in the series **2026-06-21** (Africa CDC gives 22 June); 821/831 contacts completed 21-day follow-up; 3,525 persons tested. Used only for the Uganda spillover hazard. |
| `data/raw/bdbv2026_mobility_data/data/cross-border-movements/processed/cross_border__poe_passengers__static.csv` + `data/processed/README_bdbv2026_mobility_data.md` | Uganda-bound point-of-entry passenger volumes by DRC health zone (snapshot 2026-05-18): **Kamango/Busunga 1,308 daily, Mutwanga/Mpondwe 1,047, Mahagi/Goli 593, Aru/Vurra 566, Ariwara/Odramacaku 448, Boga/Ntoroko 264, Binza/Busanza 131**. |
| `data/raw/bdbv2026_mobility_data/data/osrm/processed/osrm__travel_time__static.matrix.csv` | road travel times. Used for the Rwanda weight: **Kayna → Goma 148.6 min**, Lubero → Goma 205.8, Butembo → Goma 243.3, Alimbongo → Goma 290.6, Beni → Goma 293.6; and for the CAR/RoC reads: Ganga → Buta 274.1, Dungu → Bunia 583.4. |
| `data/raw/bdbv2026_mobility_data/data/{IDP,flowminder,flowminder_short_trips}` | displacement and relocation matrices; used qualitatively for the relative neighbour weights. |
| `data/web_research/{flexible,effectiveness,acceptance,other_findings}_summary.json` + `…_screened_sources.json` | in-repo records of public, dated web sources (§1.2). |
| `forecasts/all/*/2026-10-06_full.csv`, `reasoning/2026-10-06_all-forecast-full.md` | the previous round, used **only** as a prior and for calibration feedback (§11). |

**The three missing cells, and how they were filled (in-repo, and cross-checked).** The daily CSV
has **no row for 2026-10-03** and carries **blank case/death cells on 2026-10-07 and 2026-10-08**.
`spread_summary.json` supplies all three from the SitReps themselves: N°146 (7 Oct) **8,787/4,242**
and N°147 (8 Oct) **8,845/4,275** directly; N°143 (4 Oct) gives cumulative 8,603/4,148 *and* 59 new
cases / (23 community + 11 CTE =) 34 new deaths of the day, which fixes 2026-10-03 at
**8,544/4,114** by subtraction, i.e. **+102 cases and +34 deaths on 3 October**. Two independent
checks: (i) every SitRep's stated daily new-case count equals the cumulative increment on
2026-10-04 … 10-10 (59, 62, 63, 59, 58, 69, 64) and every stated death split equals the death
increment (34, 30, 27, 37, 33, 40, 21); (ii) WHO AFRO's situation report 21 reports **487 confirmed
cases in the week ending 4 October**, and the filled series gives 55+53+76+76+66+**102**+59 = **487**
exactly. The anchor itself needs none of this: 2026-10-10 is published in the daily CSV.

**In-repo disagreements recorded, and what was done with them.**
*Nothing contradicts the case/death series.* The disagreements are elsewhere:
(a) **Kenya's contact count** is given as 28 (6 Oct), then 57 and 66 on the same day (8 Oct) by
different outlets — recorded in `other_findings_summary.json` as unresolved; used only
qualitatively, never as a number.
(b) **The national alert series is not comparable day to day**: 3,035 alerts in six provinces on
6 Oct, 3,197 in six on 7 Oct, **1,722 in four on 8 Oct with Ituri and Sud-Ubangi absent**, 3,149 in
five on 9 Oct, **1,713 in four on 10 Oct**. The alert cascade is therefore used as a direction, not
a level.
(c) **Ituri transmitted no alert or contact-follow-up data at all on 8 and 10 October**, and
Sud-Ubangi none on 8, 9 and 10 October, so the national contact-follow-up percentages of those days
exclude the province holding 74% of the caseload. Carried as an ascertainment-uncertainty widener,
not as a point estimate.
(d) **Uganda's dashboard is 77 days stale** (as of 2026-07-28), so "no Uganda case since 22 June" is
an absence of *reported* events.
(e) `national_cumulative_suspected_cases` stops on 2026-08-04 and `national_cumulative_suspected_deaths`
on 2026-07-11, which is why the "suspected cases never tested" channel of 3.4 cannot be computed
directly (§8, *signals I could not assess*).

### 1.2 Methods, parameters and forecast context — web (cited; **method / parameter only**)

All web material was taken from the **in-repo `data/web_research/` records**, each of which carries
its source URL and publication date, so nothing published after the 2026-10-13T00:00:00Z cutoff can
leak in. Two method citations were additionally re-verified live on 2026-10-13 (marked ✔).

| source | used for |
|---|---|
| Wallinga & Lipsitch, *Proc R Soc B* 274:599 (2007) — <https://royalsocietypublishing.org/doi/10.1098/rspb.2006.3754> ✔ | `R = 1/M_W(−r)`; for a gamma generation interval this is `R = (1 + r·Tg/κ)^κ`, `κ = (Tg/sd)² = 2.707` |
| WHO Ebola Response Team, *NEJM* 371:1481 (2014) — <https://www.nejm.org/doi/full/10.1056/NEJMoa1411100> | generation/serial interval mean **15.3 d, sd 9.3 d** |
| Nash et al., *Lancet Infect Dis*, 7 Aug 2024 — <https://www.thelancet.com/article/S1473-3099(24)00374-8/abstract> | pooled EVD serial interval 15.4 d, **symptom-onset-to-death 9.3 d** — the shape of the onset→post-mortem-confirmation delay in 3.5 |
| Lloyd-Smith et al., *Nature* 438:355 (2005) — <https://www.nature.com/articles/nature04153> | negative-binomial offspring law, `P(no onward case) = (1 + R/k)^−k` |
| Althaus, *Lancet Infect Dis* 15:507 (2015) — <https://www.thelancet.com/journals/laninf/article/PIIS1473-3099(15)70135-0/fulltext> ✔ | EVD offspring dispersion **k = 0.18 (95% CI 0.10–0.26)** |
| Höhle & an der Heiden, *Biometrics* 70:993 (2014) — <https://academic.oup.com/biometrics/article-abstract/70/4/993/7419962> | reporting-triangle nowcasting under right truncation — the `ρ_k` structure in 3.5 |
| Chamla et al., *Lancet Infect Dis*, 25 Jun 2026 — <https://www.thelancet.com/journals/laninf/article/PIIS1473-3099(26)00320-8/fulltext> | **structure only** for 3.3: daily Poisson importation hazard = infectious prevalence × mobility × control |
| medRxiv preprint, 28 Jul 2026 — <https://www.medrxiv.org/content/10.64898/2026.07.28.26359159v1.full> | rolling-origin evaluation of short-term forecast models on **this** outbreak: 80% interval coverage 66.7% (7-d cases), 41.0% (14-d cases), 33.3% (7-d deaths) — published intervals have been systematically **too narrow**. Acted on in §5.4 |
| epiforecasts *BVDOutbreakSize* — <https://epiforecasts.io/BVDOutbreakSize/stable/>, release <https://zenodo.org/records/23073843> | independent real-time Bayesian renewal nowcast on the same outbreak: confirms the modelling structure. **No numeric level is taken from it.** |
| WHO Disease Outbreak News **DON619**, 8 Oct 2026 — <https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON619> (in-repo record) | WHO's standing risk assessment, the medical evacuation to the Netherlands (1 Oct, PCR-positive health worker, **not counted as a locally acquired case**) |
| ECDC Weekly Communicable Disease Threats Report, **week 41 (3–9 Oct 2026)**, published 9 Oct 2026 — <https://www.ecdc.europa.eu/sites/default/files/documents/communicable-disease-threats-report-week-41-2026.pdf> (in-repo record) | ECDC's assessment unchanged after Kenya's imported case; register of exported cases and medical evacuations outside Africa (Germany ×2 + contacts, Czechia, France, UK, Netherlands) |
| Verheyden & Nzanzu Mudogo, *Int J Infect Dis*, e-pub **8 Oct 2026** — <https://doi.org/10.1016/j.ijid.2026.109170> (in-repo record; peer-reviewed version of the 12 Aug medRxiv preprint) | early-phase growth 0.1261/day, doubling time 5.50 d (4.24–7.83); confirmed CFR rose 12.1% → 44.3% over the series with higher fatality among *suspected* than *confirmed* cases on 21 May (23.6% vs 10.8%, p = 0.0080), read as **progressive reclassification / ascertainment lag**, not rising virulence — supports the 3.4 reading that confirmed-case ascertainment lags deaths |
| INRB-led phylodynamics: medRxiv **9 Oct 2026** (<https://doi.org/10.64898/2026.10.07.26365001>, 686 genomes) and Virological.org **12 Oct 2026** (<https://virological.org/t/temporal-and-phylodynamic-analyses-of-the-2026-bundibugyo-virus-disease-outbreak-in-the-democratic-republic-of-the-congo/1048>, 778 genomes, data cut-off 6 Sep 2026) | single introduction, no mutations associated with rapidly growing lineages; **"a plateau in Ituri in June followed by slow decline from early August"**; sub-lineages not geographically structured within Ituri (frequent inter-health-zone movement). Qualitative corroboration of §3; **no Rt is reported there and none is taken** |
| Klein, Grantz, Buckee, George & Dowell (Institute for Disease Modeling), medRxiv **5 Oct 2026** — <https://doi.org/10.64898/2026.09.29.26364338> | independent spatial branching-process calibration to 3 Aug 2026: posterior medians **R0 2.63, IFR 0.46, latest realised Rt 1.11**, PCR access 0.60 in lab-served vs 0.29 in unserved zones, contact tracing intercepting ~69% of offspring of confirmed index cases. Used as a **cross-check on the ascertainment story and on the size of the detection gap**, not as a level; its Rt is on *infections* to early August, mine on *reported confirmations* to 10 October |
| medRxiv **5 Oct 2026** — <https://doi.org/10.64898/2026.10.02.26364627> | Ervebo→BDBV protection inferred by antibody bridging (binding antibody ~2.8-fold lower for BDBV); **inference, not efficacy** — §3.6 |
| ClinicalTrials.gov **NCT07842107** (Tumaini platform trial), record as last updated 5 Oct 2026 | ring-randomised Phase 2/3 BDBV vaccine platform trial, **not yet recruiting**, estimated start 20 Oct 2026, single site Bunia, enrolment revised 3,810 → 3,620 — §3.6 |
| CDC MMWR, *Modeled Scenario Projections … Bundibugyo Virus, 2026* — <https://www.cdc.gov/mmwr/volumes/75/wr/mm7522e1.htm> | scenario framing: isolation coverage is the dominant lever — the qualitative basis for tying the regime-step probability to the documented referral gap |
| EID (US CDC) early release, 16 Sep 2026 — <https://wwwnc.cdc.gov/eid/article/32/10/26-1175_article> | historical BDBV benchmark (Uganda 2007): Rt **1.55** pre-control / **0.50** post-control; adjusted CFR 31.4% / 25.1% |
| EClinicalMedicine BDBV evidence map, 3 Sep 2026 (in-repo record) | pooled BDBV CFR **32.8% (95% CI 25.8–40.2)** over 1,593 cases — the true-CFR prior in 3.4 |
| WHO 2nd IHR Emergency Committee report, 28 Aug 2026 (in-repo record) | true epidemic **3–4× larger** than surveillance shows; BDBV readiness self-assessment by neighbour (Rwanda 94%, Zambia 70%, South Sudan 65%, Angola 64%, Tanzania 53%, Rep. of Congo 50%, CAR 38%, no score for Burundi) |
| Africa CDC (21 Aug, 2 Sep 2026, in-repo records) | detection 30–40%; 3× restated |
| IOM DTM South Sudan flow monitoring, published 28 Sep 2026 (in-repo record) | **119,986 movements across eight South Sudan flow-monitoring points in August 2026** |
| Radio Moto, 8 Oct 2026 and Actualité.cd, 11 Oct 2026 (in-repo records) | AFC/M23 closed four axes around **Kanyabayonga** from 3 October and Rutshuru suspended three more from 5 October, over six confirmed cases in Kayna and Alimbongo — the North Kivu→Goma corridor restriction used in 3.3 |
| AP/NBC News 8 Oct, Al Jazeera 6 and 11 Oct, Citizen Digital 8 Oct 2026 (in-repo records) | Kenya's first imported case and the diplomatic friction over how it crossed Uganda undetected; Uganda states it has closed its border with DRC and has no Ebola cases |

No operational biological, laboratory, diagnostic, clinical or protocol content was sought, opened,
stored or used. Laboratory material enters only as **counts of samples analysed and the share
returning positive** — population-level surveillance indicators. Pharmaceutical evidence enters only
as coverage counts, stock status and the WHO/SAGE policy position.

---

## 2. Shared frame (Step 2) — identical in every CSV

* `forecast_date` = **2026-10-13**; information cutoff **2026-10-13T00:00:00Z**.
* `anchor_date` = **2026-10-10** (Saturday) — the latest date on or before the cutoff on which the
  DRC series reports cumulative confirmed cases or deaths (INSP SitRep N°149). Derived in
  `…_fit.py` from the file, not assumed; `…_validate.py` re-reads it from the repository.
* Anchors: **8,978 confirmed cases / 4,336 confirmed deaths**; cumulative CFR **0.4830**.
* Horizons (first four Sundays strictly after `forecast_date`, re-derived by the validator):
  `+1` **2026-10-18** (**8** days from anchor), `+2` **2026-10-25** (**15**),
  `+3` **2026-11-01** (**22**), `+4` **2026-11-08** (**29**).
* `current_week_ending` = **2026-10-11** (the latest Sunday on or before `forecast_date`);
  `horizon_week_ending` = 2026-10-11 + 7k = the same four horizon dates.
* `country` = **DRC** everywhere. Neighbour set = the nine land-border neighbours
  **Angola, Burundi, Central African Republic, Republic of the Congo, Rwanda, South Sudan,
  Tanzania, Uganda, Zambia**, plus `ANY_NEIGHBOUR`. France, Germany, Czechia, the UK, the
  Netherlands (medical evacuation 1 Oct) and **Kenya** (first confirmed case 3 Oct) are isolated
  imported / medevac cases in countries **with no DRC land border** and are therefore **not**
  neighbours. Uganda **is** a neighbour — its May–July 2026 cases are importation precedent inside
  the spillover model, not a second forecast target.

---

## 3. Current state — the read that drives everything

### 3.1 The decline has stalled: three flat weeks at ≈ 435 cases

Weekly new reported confirmed counts, 7-day windows ending on the anchor weekday
(from `…_fit.py`, interpolating the three multi-day reporting gaps before 2026-08-06 and using
the in-repo SitRep fills of §1.1):

| week ending | 08-01 | 08-08 | 08-15 | 08-22 | 08-29 | 09-05 | 09-12 | 09-19 | 09-26 | 10-03 | **10-10** |
|---|---|---|---|---|---|---|---|---|---|---|---|
| new cases | 548 | 546 | 651 | 569 | 527 | 563 | 596 | 472 | 395 | 477 | **434** |
| new deaths | 252 | 303 | 365 | 317 | 269 | 264 | 300 | 224 | 202 | 213 | **222** |
| death:case | 0.460 | 0.555 | 0.561 | 0.557 | 0.510 | 0.469 | 0.503 | 0.475 | 0.511 | 0.447 | **0.512** |

Trailing per-day rates (cases / deaths): 28 d **63.50 / 30.75**, 21 d **62.19 / 30.33**,
14 d **65.07 / 31.07**, **7 d 62.00 / 31.71**.

Three readings of the same data, all of which the forecast has to respect:

* **Over eight weeks the series is declining.** The log-linear fit to the eight complete weeks
  ending 10-10 gives **−4.39%/week** for cases and **−5.66%/week** for deaths (residual sd 0.1037
  and 0.1002 — these are the `U` of §6).
* **Over four weeks it is flat.** Regressing log weekly counts on the last four points
  (472, 395, 477, 434) gives **−0.6%/week** for cases; the same for deaths (224, 202, 213, 222)
  gives **+0.3%/week**.
* **WHO says both.** Its 4 October weekly assessment (in `context_summary.json`) reports
  **1,345 confirmed cases in the 21 days to 4 October against 1,674 in the preceding 21 days
  (−19.7%)**, with declines in Ituri (−21.2%), North Kivu (−19.0%) and Haut-Uélé (−22.0%) — and
  then states that "both cases and deaths increased again during the latest week and the seven-day
  moving average rose again in early October", that the 21-day decline **"does not yet indicate
  sustained epidemic contraction"**, and that **"the outbreak remains uncontrolled despite expanded
  response capacity"**.

Daily new confirmed cases 10-01 … 10-10: **76, 66, 102, 59, 62, 63, 59, 58, 69, 64**;
deaths **24, 38, 34, 34, 30, 27, 37, 33, 40, 21**.

### 3.2 Who is driving it — the provincial decomposition has flipped

Daily provincial splits from SitRep N°143–149 and per-province cumulatives from the province
records of `spread_summary.json`:

| province | 7 d to 10-02 | **7 d to 10-10** | cumulative at 10-10 | provincial daily rate |
|---|---|---|---|---|
| Ituri | 272 | **212** (48.8%) | 6,639 / 3,074 (CFR 46.3%) | 09-08→10-02 **37.9/d**; **10-02→10-10 33.6/d** |
| North Kivu | 151 | **187** (43.1%) | 1,883 / 1,075 (CFR **57.1%**) | 09-20→10-02 19.3/d; **10-02→10-10 28.3/d** |
| Haut-Uélé | 24 | **22** | 379 / 159 (41.9%) | 09-20→10-02 3.4/d; 10-02→10-10 **2.8/d** |
| Tshopo | 5 | **10** | 59 / 22 (37.3%) | 09-21→10-02 0.5/d; **10-02→10-10 1.4/d** |
| Bas-Uélé | 1 | **3** | 13 / 4 (at 10-09) | silent 09-27 → 10-07, then 1 + 2 |
| Sud Ubangi | 0 | 0 | 2 / 1 | last confirmed case **2026-09-22** |
| South Kivu | 0 | 0 | 3 / 1 | last confirmed case 2026-05-29 |

The seven provincial cumulatives sum to **8,978 / 4,336**, exactly the national anchor.

**The epicentre has moved.** Ituri, which held 76.1% of the cumulative caseload a fortnight ago and
holds 74.1% now, is declining at about **−5%/week**; North Kivu has gone from 19.3 to **28.3
cases/day in eight days** and now notifies **43.1%** of the national total, against 33% a week
earlier. North Kivu's active list runs Beni, Butembo, Katwa, Mabalako, Mutwanga, Oicha, Kalunguta,
Masereka, Musienene, Biena, Kyondo, Lubero, Manguredjipa, Vuhovi, Kayna and Alimbongo. Two
provinces that had gone quiet have re-ignited: **Tshopo** (Makiso-Kisangani, Mangobo, Kabondo —
an urban river hub, 48 → 59 cases in eight days) and **Bas-Uélé**, where **Dakwa was newly affected
on 8 October** and Ganga notified on 9 October. WHO AFRO's situation report 21 records 64 affected
health zones of which **46 reported a case in the last 21 days and 18 did not**.

### 3.3 The laboratory signal has turned back the right way

National samples analysed and positivity, INSP daily (`context_summary.json`):

| day | 10-04 | 10-05 | 10-06 | 10-07 | 10-08 | 10-09 | **10-10** |
|---|---|---|---|---|---|---|---|
| samples | 331 | 311 | 523 | 393 | 390 | 431 | **445** |
| positivity | 17.8% | 19.9% | 12.0% | 15.0% | 14.9% | 16.0% | **14.3%** |

Mean **403.4 samples/day at 15.4% positivity**, against **378.4/day at 17.1%** in the week to
2 October — volume **+6.6%**, positivity **−1.7 points**. That is the mirror image of last round's
signal and the combination that says reported cases holding flat is **not** an artefact of testing
falling away. WHO records **26 active laboratories as of 4 October with a combined capacity above
4,700 samples a day**, against ~400 actually analysed, so diagnostic capacity is not the binding
constraint: case-finding is.

### 3.4 What is pulling each way

* **Pulling down.** Seven of the eight trend windows are negative in both metrics (§3.5). Ituri,
  three-quarters of the caseload, is falling. Haut-Uélé has slowed from 3.4 to 2.8 cases/day. WHO's
  21-day comparison is −19.7%. 18 of 64 affected health zones have reported nothing in 21 days.
  **Alert verification and investigation are complete or near-complete**: 100% of alerts verified on
  6 and 7 October, 97.1% on 9 October, 97.6% on 10 October, and **every validated suspected case was
  investigated on every one of 6–10 October**. **Contact follow-up has recovered and stabilised**:
  79.7%, 80.4%, 82.0%, 80.0%, 83.5%, 83.1%, 81.0% over 4–10 October (mean **81.4%**), against the
  73.1% trough of 2 October.
* **Pulling up.** **North Kivu is growing**, is now 43% of notifications, has the highest provincial
  CFR (57.1%), notified only **41.4% then 60.9% of its expected community alerts** on 7 and
  10 October, and carried **51 then 37 bodies over** from one day to the next, completing only
  64% and 52.5% of expected safe burials on 9–10 October. **Barely half of investigated suspects are
  referred**: 51.8% (6 Oct), 52.8%, 42.2%, 46.3%, **46.1%** (10 Oct) — the lever MMWR's scenario
  work identifies as dominant. **Isolation capacity is refusing admissions at the frontier**: the
  validated live alert of Mabakese (Mambasa) could not be referred on 9 October for want of a place
  and two more were refused on 10 October, leaving the transfer rate of suspects detected at Ituri's
  crossings at **0% then 20%**. **Ring opening in Ituri swung 91.2% → 52.2% → 64.7% → 59.5%**, with
  **20.8%–32.3% of post-mortem sampling attempts defeated by resistance** on 7–10 October.
  **Security is degrading**: the Zunguluka point of control (Mambasa) has been closed since an
  ADF/NALU attack on 3 October and Avakubi is also non-functional; a surveillance focal point in
  Kabondo (Tshopo) was wounded with machete blows on 6 October and a tracing team attacked; twelve
  youths were arrested at Biakato; bodies were seized from the Bunia ISTM treatment centre on
  5 October. **Bas-Uélé has no functioning entry surveillance at all** — 19 of 41 notification sites
  functional, **0 of 11 points of entry reinforced**, the national border-hygiene programme
  non-operational, the provincial health division out of diesel, contacts reported concealed, no
  standards-compliant treatment centre and no ambulance. **Ituri and Sud-Ubangi dropped out of the
  national alert table** on 8 and 10 October.

### 3.5 Trend fit (`…_fit.py`)

Negative-binomial log-linear fits to interval increments (exposure = the sum of day-of-week factors
over the interval, so reporting gaps merge with their catch-up day), `t = 0` at the anchor, the
documented 2026-07-22 reconciliation interval (+369 cases, +236 deaths in one day) excluded from
every window.

| window start | n | cases level/day | cases growth/week | R | deaths level/day | deaths growth/week | R |
|---|---|---|---|---|---|---|---|
| 2026-07-20 | 80 | 64.21 | −2.67% | 0.942 | 30.74 | −3.66% | 0.921 |
| 2026-08-03 | 69 | 61.36 | −3.89% | 0.916 | 28.67 | −5.44% | 0.882 |
| 2026-08-10 | 62 | 60.18 | −4.48% | 0.903 | 27.85 | −6.31% | 0.864 |
| 2026-08-17 | 55 | 60.83 | −4.10% | 0.911 | 28.80 | −5.18% | 0.888 |
| 2026-08-24 | 48 | 60.51 | −4.37% | 0.905 | 29.06 | −4.86% | 0.895 |
| 2026-08-31 | 41 | 58.32 | −6.03% | 0.870 | 28.56 | −5.60% | 0.879 |
| 2026-09-07 | 34 | 59.25 | −5.10% | 0.890 | 28.74 | −5.20% | 0.888 |
| **2026-09-14** | 27 | 63.71 | **+0.17%** | **1.004** | 31.66 | **+1.80%** | **1.039** |

`R` from `r` uses Wallinga & Lipsitch with the NEJM/Nash generation interval (15.3 d, sd 9.3,
κ = 2.707). **Unlike last round, every window reproduces its own endpoint well**: predicted versus
observed 7-day totals to the anchor run +4.8%, +0.6%, −1.0%, −0.1%, −0.6%, −3.4%, −2.3%, +2.7% for
cases (deaths −1.5% … −0.9%, with the middle windows 6–10% low). There is therefore no endpoint
ground to down-weight any window, and the disagreement between them is real information: the long
view says −4%/week, the four-week view says flat.

**BMA weights, derived rather than typed.** `w = 0.5 × (flat prior over the eight windows)
+ 0.5 × (softmax of each window's negative-binomial log-likelihood on the last 21 published days)`.
The local half scores how well each window explains the three weeks that actually discriminate
"declining" from "stalled"; the flat half stops the single 4-week window (which the local score
alone would give 0.537) from dominating. Result for cases:
**0.100 / 0.099 / 0.100 / 0.098 / 0.096 / 0.078 / 0.098 / 0.331**, giving weighted growth
**−2.86%/week** (`b = −0.004151/day`, **Rt ≈ 0.938**) and weighted level **61.73 cases/day**.
Deaths: **0.102 / 0.096 / 0.088 / 0.095 / 0.106 / 0.105 / 0.105 / 0.304** → **−3.09%/week**
(Rt ≈ 0.933), level **29.77 deaths/day**.

Corrections applied to the reported-count slope (per day, drawn independently per path):

* `trunc ~ N(+0.0003, 0.0010)` — the DRC series is a **confirmation-date** cumulative, so it is not
  right-truncated the way an onset-date series is; the residual is only the tendency of the newest
  days to be supplemented by reconciliation, and the explicit batch term carries most of that.
* `δ_asc ~ N(0.0000, 0.0050)` — future ascertainment drift, **mean exactly zero this round**
  (last round −0.0005). The two directions now cancel: testing volume **+6.6%** with positivity
  **−1.7 points**, contact follow-up recovered to a mean 81.4%, 100% of validated suspects
  investigated every day — against a referral rate down to 42–53%, two Ituri points of control
  closed by insecurity, Ituri absent from the alert table on two of seven days, and AFC/M23 road
  closures. The sd of 0.0050/day (±15% at 1 sd over the window) is the explicit channel by which
  detection uncertainty widens the reported-count intervals.

> **Reported regime used by the model: BMA ĝ = −2.86%/week (Rt ≈ 0.938), damped (§5) to an
> effective ≈ −2%/week over the window, from a central level of 63.54 cases/day.**

This brackets neither unity nor the EID 2007 BDBV post-control benchmark (Rt 0.50): it is a
*shallow* decline, much shallower than last round's −5.74%/week, and it is what the provincial
decomposition requires — Ituri falling at −5%/week while North Kivu, now 43% of the total, grows.

### 3.6 Intervention effects in the window: assessed, and none assumed

The brief asks for an assessment rather than an assumption. The evidence at the cutoff does not
support any population-level intervention effect inside 29 days:

* **Ervebo remains research/compassionate-protocol only** (WHO SAGE, 19 Aug 2026: evidence
  insufficient for programmatic use against BDBV), and the only efficacy-grade trial that could
  change that — the **Tumaini** ring-randomised platform trial, NCT07842107 — was **"not yet
  recruiting"** at the cutoff with an estimated start of **20 October 2026** at a single site
  (Bunia) and enrolment revised down to 3,620. Its primary endpoint cannot read out inside the
  window.
* **Coverage is frontline-only and supply-broken.** At 10 October: **Ituri's frontline vaccination
  and its BDBV cross-immunity study remain suspended** pending Ervebo supply from the national EPI;
  **Bas-Uélé stands at 1,500 of a 13,202 target (11.4%) with the provincial stock at zero doses**
  on 8 and 9 October (its second stock-out since 24–27 September); **Haut-Uélé launched a campaign
  on 8 October**, reaching **399 of 858 pre-registered frontline providers by 10 October**; North
  Kivu vaccination was **announced for Butembo on 12 October**, health workers first. Against ~62
  confirmed cases/day nationally this cannot move population transmission in 29 days.
* **Therapeutics have no read-out in the window.** PARTNERS, Oracle and EBO-PEP are recorded as
  "continuing" every day with no interim result anywhere in the repository; Tshopo reports 439
  persons given experimental treatment (40 of them confirmed cases) and 399 given post-exposure
  prophylaxis cumulatively. Any survival benefit would act on the reported death:case ratio, and
  the `cfr_inc` random walk (σ 0.005/day) leaves room for it without asserting it.
* The Ervebo **immunobridging** preprint (5 Oct) predicts antibody responses above putative
  protective thresholds, but it is explicitly an inference from immunogenicity, not clinical
  efficacy, and it would not change coverage.
* **Non-pharmaceutical response** is assumed to continue at *current, volatile* performance, which
  is already inside the fitted trend. The regime-step term (§5) carries a change in that
  performance in either direction.

---

## 4. Series integrity

No repair needed: strictly monotone in both metrics over 2026-05-14 → 2026-10-10
(`non-monotone steps: [] []`). The earlier multi-day gaps (05-14→05-17, 06-11→06-13, 06-25→06-27,
06-27→06-29, 07-15→07-17, 07-27→07-30, 08-04→08-06) are handled by the exposure term in the fit;
the three October cells are filled from the SitReps as set out in §1.1. The **2026-07-22 batch**
(+369/+236 in one day) remains the single excluded artefact. The largest single-day increment since
1 September is **102** (cases, 2026-10-03 — the one October reporting day with no SitRep narrative in
`spread_summary.json`, whose sequence runs N°141 for 2 October then N°143 for 4 October) and
**49** (deaths, 09-26). Because that 102 is the one value that could be a concealed two-day
reconciliation, §5.6 re-runs the entire forecast with it dropped from every trend fit; the +4
cumulative-case median moves by 0.6%.

Shrunk day-of-week factors (empirical Bayes, shrinkage 0.5 toward 1, single-day published intervals
from 1 August, normalised to sum to 7) — **cases**: Mon 0.967, Tue 1.001, Wed 1.042, Thu 0.978,
Fri 1.035, Sat 1.038, **Sun 0.939**; **deaths**: Mon 1.011, Tue 1.002, Wed 0.997, Thu 0.949,
Fri 1.005, Sat 1.004, Sun 1.032. Because they sum to 7, any 7-day window is day-of-week neutral —
which is why the realised and the day-of-week-neutral 7-day means are both **62.000 cases/day** and
**31.714 deaths/day** at this anchor.

---

## 5. Deliverable 3.1 — Numbers

100,000 paths of daily reported new confirmed cases over 2026-10-11 … 2026-11-08 (29 days):

`log μ(t) = α + β·τ(t) + step(t) + RW(t) + log dow(t)`

### 5.1 The level is derived, not typed

| estimator | value | weight |
|---|---|---|
| BMA fitted level at the anchor (embeds the eight-window trend) | 61.73/day | 0.30 |
| realised day-of-week-neutral 7-day mean | 62.00/day | 0.40 |
| mean of the two short **local** log-linear fits: 14-day (level 65.85, +1.5%/wk) and 21-day (level 68.93, +7.7%/wk) | 67.39/day | 0.30 |

`L0 = 0.30×61.73 + 0.40×62.00 + 0.30×67.39 = 18.52 + 24.80 + 20.22 = ` **63.54 cases/day**
(= **444.8/week** against an observed 434/week, +2.5%), so
`ε_level ~ N(ln(63.54/61.73) − ½·0.085², 0.085²)`, mean **+0.0253**, sd **0.085**.
The weight on the realised 7-day mean is 0.40 (0.45 last round) and on the local momentum 0.30
(0.25), because the last two rounds were both biased **low** (§11) and because the 14-day mean
(65.07/day) sits above the 7-day mean (62.00/day), i.e. the latest week is the lower of the two.
The sd is 0.085 (0.090 last round): the three estimators span 61.7–67.4, a narrower spread than
last round's 58–67.

### 5.2 The rest of the latent path

* `τ(t) = 60(1 − e^{−t/60})`, so τ(29)/29 = **0.79**. Damping a *decline* means the decline flattens
  rather than accelerates — the conservative choice in an outbreak that WHO calls uncontrolled and
  whose second province is growing.
* `RW`: latent random walk, σ = **0.023**/day, pinned at zero on the anchor.
* `step`: probability **0.33** of a growth-rate step ~N(0, **0.018**)/day beginning on a day drawn
  U[5, 25], damped on the same τ. Held near last round's 0.32 because the referral rate is still at
  46%, because North Kivu has turned twice in six weeks, and because the response's security and
  logistics base visibly degraded in the anchor week.
* Observation layer: negative binomial with the window's φ (36–50 for cases, 37–52 for deaths), the
  shrunk day-of-week factor, a **10%/week** chance of an upward reconciliation (lognormal,
  median +8%, σ 0.25) and a **6%/week** chance of a downward harmonisation (−5%).

### 5.3 Deaths ride the same latent case path

`new_deaths(t) ~ NB(cfr_inc(t)·Σ_l k_l μ(t−l)·dow_D(t), φ_D)` with a discretised gamma kernel over
lags 0–9, **mean 3.6 d, sd 2.9** (lengthened from 3.5 because the post-mortem share of confirmations
fell from 35.3% to **32.9%**, so slightly more of the death stream now runs through living cases).
Kernel weights 0.159, 0.205, 0.178, 0.140, 0.104, 0.076, 0.054, 0.038, 0.027, 0.018. Pre-anchor lags
use the **day-of-week-neutral** observed daily cases, so the latent history is on the same scale as
the simulated latent μ.

`cfr_inc(0)` is **deconvolved, not assumed**: for each trailing window, Σdeaths ÷ Σ(kernel ⊛ cases)
over the observed daily series gives 7 d **0.4708**, 14 d **0.4841**, 21 d **0.4859**,
28 d **0.4682**. These are unusually close this round (last round they ran 0.4649–0.5490), so the
blend is near-flat at **0.30 / 0.30 / 0.25 / 0.15**:

`CFR0 = 0.30×0.4708 + 0.30×0.4841 + 0.25×0.4859 + 0.15×0.4682 = ` **0.4782**,

drawn per path as N(0.4782, 0.038) truncated to [0.36, 0.64], with a log random walk (σ 0.005/day)
and a case-mix drift N(+0.0004, 0.0008)/day. The mix drift is **positive and slightly larger than
last round's +0.0003** because North Kivu (cumulative confirmed CFR **57.1%**) took **43.1%** of the
week's notifications against Ituri's (46.3%) 48.8%: the share-weighted provincial CFR of the
anchor week is **0.504** against a national cumulative 0.483.

### 5.4 Result (medians; all nine central intervals are in the CSV)

| | +1 (8 d) | +2 (15 d) | +3 (22 d) | +4 (29 d) |
|---|---|---|---|---|
| **new** cases | **493** [388 – 632] | 423 [312 – 581] | 414 [288 – 609] | **405** [264 – 640] |
| cumulative cases | 9,471 [9,366 – 9,610] | 9,895 [9,693 – 10,172] | 10,310 [9,997 – 10,761] | **10,717** [10,278 – 11,377] |
| **new** deaths | **240** [188 – 302] | 205 [148 – 283] | 201 [137 – 295] | **197** [127 – 310] |
| cumulative deaths | 4,576 [4,524 – 4,638] | 4,781 [4,682 – 4,910] | 4,983 [4,829 – 5,194] | **5,181** [4,966 – 5,491] |

Brackets are 90% intervals. `new` at **+1** is the increase from the anchor (exclusive) to the
horizon (inclusive) — an **eight-day** bridging interval, 2026-10-11 … 10-18 — while `new` at
**+2/+3/+4** is the increase over the **7 days ending** the horizon. The two types are read off one
joint distribution: on every path `cumulative = anchor + Σ new daily`, so the cumulative medians step
9,471 → 9,895 → 10,310 → 10,717, i.e. by 424 / 415 / 407, against 7-day `new` medians of
423 / 414 / 405 (medians do not add exactly, which is why they differ by 1–2 cases).

On a weekly basis the median 7-day window path runs **434 (observed) → 434 → 423 → 414 → 405**,
ratios 1.000 / 0.975 / 0.979 / 0.978 — i.e. **flat for the first week and then about −2.2%/week**,
deliberately shallower than the −4.4%/week the eight-week trend alone would give and far shallower
than last round's −5%/week, because the last four weeks are flat and North Kivu is growing. Deaths
run **222 → 209 → 205 → 201 → 197** (ratios 0.941 / 0.981 / 0.980 / 0.980); the larger first step is
mechanical, not a regime statement — the observed death week of 222 reflects the elevated case days
of 1–3 October (76, 66, 102) feeding through the 3.6-day kernel.

Implied incident death:case ratios on the written rows are **0.487 / 0.485 / 0.486 / 0.486**, inside
[0.36, 0.64] and just below the observed 7-day 0.512, exactly as a flat epidemic requires: in a
*declining* epidemic the observed ratio sits above `cfr_inc`, in a flat one it converges to it, and
`cfr_inc` is 0.478. Cumulative CFR holds at **0.4830 → 0.4832 → 0.4832 → 0.4833 → 0.4834**: the
North Kivu case-mix effect is real but, over 29 days against a cumulative base of 9,000 cases, worth
only +0.04 points.

**Interval width across horizons.** The **cumulative** 90% width runs **244 → 479 → 764 → 1,099**
for cases and **114 → 228 → 365 → 525** for deaths — roughly quadrupling from +1 to +4 — because
cumulative uncertainty *accumulates*: the level draw (sd 0.085), the across-window spread of β and
the ascertainment drift act like fixed multiplicative or slope errors that compound with elapsed
days, while the random walk grows as σ√t. The **new** 90% width behaves differently:
**244 → 269 → 321 → 376** for cases and 114 → 135 → 158 → 183 for deaths. It grows only slowly, and
would have *fallen* from +1 to +2 had the two intervals been the same length (+1 spans eight days,
+2 only seven). On a log scale the 7-day window's predictive sd widens **0.153 → 0.189 → 0.228 →
0.270** for cases (0.153 → 0.273 for deaths), because a weekly total's dominant error components —
the level draw, the across-window spread and negative-binomial observation noise — are present at
every horizon and do **not** accumulate; what accumulates is only the random walk and the regime
step. At `+1` the cumulative 90% interval equals anchor + the `new` 90% interval at **every** one of
the 19 quantiles (the validator checks all 19), because there `new` *is* the from-anchor increment.
Beyond +1 the cumulative quantiles are **not** sums of the `new` quantiles — quantiles do not add —
and the validator instead checks that each cumulative **median** step matches the 7-day `new` median
to within 6% (realised: 0.2%, 0.2%, 0.5% for cases; 0.0%, 0.5%, 0.5% for deaths).

### 5.5 The one sanity check against an independent model

The IDM spatial branching-process calibration (medRxiv, 5 Oct 2026) puts the **latest realised Rt at
1.11** — but on *infections* to 2 August 2026, under an assumed national response ramp, and its own
status-quo scenario is 31,615 cumulative **infections** by 540 days. My Rt of **0.938** is on
*reported confirmations* to 10 October, ten weeks later and after the August–September decline that
the INRB phylodynamic analysis also describes ("a plateau in Ituri in June followed by slow decline
from early August"). The two are not in conflict; they are different quantities at different dates.
Nothing numeric is taken from either.

### 5.6 Sensitivity (`…_sensitivity.py`)

Each variant re-runs the whole pipeline end to end; the written files are untouched.

| variant | L0 | growth/wk | new +1 | cum +1 | **cum +4** | deaths cum +4 | P(reaccel, cases, +4) |
|---|---|---|---|---|---|---|---|
| **base (written)** | 63.54 | −2.86% | 493 | 9,471 | **10,717** | 5,181 | 0.26 |
| 2026-10-03 (+102) excluded as a batch | 62.05 | −3.79% | 479 | 9,457 | 10,653 | 5,152 | 0.19 |
| level weights 0.45/0.45/0.10 | 62.42 | −2.86% | 484 | 9,462 | 10,687 | 5,167 | 0.24 |
| BMA weights forced flat (the long view) | 63.33 | −3.83% | 489 | 9,467 | 10,685 | 5,167 | 0.21 |
| regime-step probability 0 | 63.54 | −2.86% | 493 | 9,471 | 10,716 | 5,180 | 0.25 |

The +4 cumulative-case median spans **10,653–10,717 (0.6%)** and the +1 median **9,457–9,471
(0.15%)** across every variant, all far inside the written 90% intervals. The one quantity that
moves materially is the reacceleration probability (0.19–0.26), which is exactly the question the
data genuinely does not settle.

---

## 6. Deliverable 3.2 — Turning points

**Regimes are classified on the REPORTED new-case and new-death curves**, never the cumulative
series, so reporting artefacts legitimately move them. Let `W_k` be the simulated 7-day reported
total ending at horizon k and `W_now` the **observed** 7 days ending the anchor
(**434 cases, 222 deaths**); `x_k = ln(W_k / W_now)`.

`m_k = ln(W_k^det / W_now)` is the log change **the current regime alone** delivers: the
deterministic, noise-free path of the *same* model — level `L0`, damped mixture-mean growth, and for
deaths the same CFR kernel and mix drift — so the regime centre is by construction the centre of the
Numbers distribution.

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| `m` cases | **+0.0047** | −0.0205 | −0.0430 | −0.0630 |
| `m` deaths | −0.0561 | −0.0735 | −0.0941 | −0.1123 |

`U`, the "net near-zero change" half-width, is **estimated from the data**: the residual sd of log
weekly new reported confirmed counts about a log-linear trend over the last eight complete weeks —
cases **0.1037**, deaths **0.1002**. (Cross-check: if weekly counts were trend + i.i.d. noise of sd
σ, the week-on-week log-ratio sd would be σ√2; the observed log-ratio sd over the last ten ratios is
**0.1444**, implying σ = 0.102. The two agree.) Band half-width

`w_k = max(0.60·(|m_k| + U), 0.09, 0.90·U)`.

The third term is **new this round** and is the one methodological change to 3.2. With the fitted
trend now almost flat, `0.60·(|m_k| + U)` falls to 0.062 at +1, which would classify an ordinary
sawtooth week as a change in dynamics; "the current regime persists" must at minimum cover an
outcome within about one typical weekly fluctuation of the regime's own central path. At U = 0.1037
the floor is **0.0933** — which is also, by coincidence, almost exactly the effective `w` of last
round (0.12 against its larger U of 0.1249, i.e. 0.96·U).

| regime | rule | cases: `W_k` band at +1 | at +4 |
|---|---|---|---|
| `peak_decline` | `x_k ≤ m_k − w_k` | ≤ 397 | ≤ 369 |
| `continued_trend` | `m_k − w_k < x_k ≤ min(m_k + w_k, U)` | 398 – 479 | 370 – 450 |
| `plateau` | `min(m_k + w_k, U) < x_k ≤ U` | 480 – 481 | 451 – 481 |
| `reacceleration` | `x_k > U` | > 481 | > 481 |

(Deaths, same construction on their own centres and their own `U`: peak ≤ 191 / 175, continued to
231 / 225, plateau to **245 at every horizon**.) The partition is exhaustive and mutually exclusive —
the code takes `min(m_k + w_k, U)` as the upper edge of `continued_trend`, so the cells never
overlap — and it implements the **endpoint** rule: only the end of the window is read, so an
up-then-down path classifies by where it finishes. **Every one of the 100,000 paths is classified
and the probabilities are the path weights in each cell. No median is classified, and the
probabilities come from the same predictive distribution as §5.**

| DRC cases | +1 | +2 | +3 | +4 | | DRC deaths | +1 | +2 | +3 | +4 |
|---|---|---|---|---|---|---|---|---|---|---|
| continued_trend | **0.46** | 0.38 | 0.33 | **0.30** | | continued_trend | **0.46** | 0.40 | 0.39 | **0.37** |
| any_substantial_change | 0.54 | 0.62 | 0.67 | 0.70 | | any_substantial_change | 0.54 | 0.60 | 0.61 | 0.63 |
| plateau | 0.01 | 0.05 | 0.08 | 0.09 | | plateau | 0.12 | 0.11 | 0.10 | 0.10 |
| peak_decline | 0.28 | 0.32 | 0.34 | **0.35** | | peak_decline | 0.28 | 0.31 | 0.32 | 0.32 |
| reacceleration | **0.25** | 0.25 | 0.25 | **0.26** | | reacceleration | 0.14 | 0.18 | 0.19 | **0.21** |

**Read plainly.** `continued_trend` — a continued *shallow* decline — is still the single largest
regime at every horizon for both metrics, but it is much thinner than last round's 0.52–0.60,
because a near-flat regime is a narrow target in endpoint terms: the band at +1 is 398–479, and
the series itself moved from 395 to 477 in a single week between 26 September and 3 October.
`peak_decline` rises with horizon (cases 0.28 → 0.35), `reacceleration` is essentially **flat at
0.25–0.26** for cases because its threshold is a *fixed absolute level* (481 = 434·e^U) while the
median path barely descends — the widening predictive spread offsets the small decline almost
exactly. P(reported weekly cases at or below today's level at +4) ≈ peak_decline + most of
continued_trend; P(a net rise of more than 10.9% — the `U`-threshold — at +4) = **0.26**, against
0.11 last round. That doubling is the single biggest substantive change in this round and it is
driven by the data, not by the parameters: the regime being extrapolated is now flat rather than
falling at 5%/week.

**Why `plateau` is only 0.01 at +1 for cases, and why that is correct.** `plateau` is a *substantial
change* — a net near-zero change *relative to a regime that was not already flat*. The current case
regime **is** flat (`m_1` = +0.005), so at one week there is almost no room between the top of the
`continued_trend` band (479) and the plateau ceiling (481): a near-zero net change at +1 simply *is*
the continued trend. The cell reopens as the deterministic path descends (0.05 / 0.08 / 0.09 at
+2/+3/+4). For deaths, whose deterministic path drops 6% in the first week for the mechanical reason
in §5.4, the plateau cell is wide at every horizon (0.10–0.12).

**Deaths differ from cases in three ways, all from their own series.** First, their observed week
(222) sits *above* the model's implied current death level because of the 1–3 October case spike, so
`m_D` is distinctly negative and the `continued_trend` band is wide — which is why deaths keep
0.37–0.46 where cases fall to 0.30. Second, `U_D` (0.1002) is slightly smaller than `U_C`, and the
deaths' threshold for reacceleration (245) is a 10.5% rise on a 222-event week, so with the centre
falling, `reacceleration` is lower than for cases (0.14–0.21). Third, `peak_decline` is
near-identical for the two metrics (0.28–0.35 vs 0.28–0.32), because deaths inherit the case path's
spread through the kernel. None of this is imposed — each metric's regime is computed from its own
simulated series against its own observed `W_now` and its own `U`.

---

## 7. Deliverable 3.3 — Spillover

Structure after Chamla et al. (**method only**): a daily Poisson importation hazard proportional to
DRC infectious prevalence, weighted per neighbour by proximity of active transmission × movement
corridor × control/preparedness. Prevalence comes from the **same simulated paths** as §5 and is
scaled by the **same `r_C` draws** as §8:
`ψ(t) = [μ_C(t)/(434/7)] × (0.295/r_C)`, evaluated on the first **25,000** paths. A path that
reaccelerates — or one whose reporting rate is low and whose true prevalence is therefore larger —
raises its own importation probabilities, and a declining path lowers them.

### 7.1 The new fact: the outbreak exported a case on 3 October

`spread_summary.json` records (from WHO AFRO situation report 21, data as of 4 October 2026) that a
**40-year-old Kenyan man resident in DRC travelled from Buta (Bas-Uélé) to Kisangani (Tshopo),
arriving 20 September with symptom onset noted there, on to Beni (North Kivu) on 1 October, overland
to Kampala, Uganda on 2 October, and by air Entebbe → Nairobi on 3 October**, where he was confirmed
on 5 October and died the same day. **Kenya is not a land neighbour and does not enter the CSV.**
But three things follow for the nine that do:

1. **The per-prevalence exportation hazard is at least as high as last round assumed**, even though
   eight more event-free weeks of exposure have accrued. A symptomatic case crossed two
   international borders and cleared two countries' port-health screening undetected. Africa CDC's
   Director-General is quoted asking how one case travelled through several places unnoticed.
2. **Uganda was physically exposed**, on 2–3 October, despite its border closure with DRC (announced
   27 May 2026, repeatedly extended; Uganda states it has no Ebola cases). Whatever onward
   transmission that exposure seeded would be confirmed inside this forecast window.
3. **The chain started in Bas-Uélé and ran through Tshopo** — the two provinces that have just
   re-ignited, and the two whose entry surveillance is weakest.

### 7.2 Calibration

* *The eight non-Uganda neighbours:* **zero** confirmed exportations across the whole outbreak.
  Exposure expressed in current-week equivalents is 8,978 / 434 = **20.69 weeks**, so a Jeffreys
  Gamma(0.5, 20.69) posterior gives a combined weekly hazard of 0.0242. A geography uplift of
  **×1.90** (1.75 last round) takes it to **0.0459/week**. The uplift is raised although the
  event-free exposure grew, for the reason in §7.1(1): the Kenya exportation is direct evidence that
  the accumulated "no event" record understates the hazard that today's map carries.
* *Uganda:* the only neighbour with realised importations (15 imported + 5 local, 2026-05-15 …
  06-22), but none since, during which DRC cumulative cases rose from 1,118 to 8,978 — **18.11
  current-week equivalents of event-free exposure**. Jeffreys Gamma(0.5, 18.11) → 0.0276/week,
  uplifted **×1.85** (1.50 last round) to **0.0511/week**, because of §7.1(2) and because the two
  largest Uganda-bound corridors in the in-repo point-of-entry file (**Kamango/Busunga 1,308
  passengers/day; Mutwanga/Mpondwe 1,047/day**) sit in North Kivu health zones that are all still
  notifying (Beni, Mabalako, Mutwanga reported cases on 10 October) and that are the fastest-growing
  in the country.
* *Uganda, transit term.* A separate one-off Poisson intensity **λ_transit = 0.044**, spread over
  2026-10-11 … 10-28 with a gamma-shaped profile, for a Ugandan case arising from the 2–3 October
  transit. Derivation: `P(≥1 onward case | one index) = 1 − (1 + Rc/k)^{−k} = 0.177` at Uganda's
  `Rc = 0.35` and `k = 0.18`, scaled by **0.25** for the share of that index's symptomatic period
  spent inside Uganda (roughly one day of a ~4–5-day symptomatic journey). Such a case would be
  *locally acquired*, so the term raises **both** Uganda's `imported_case` (any confirmed case of
  any origin) and its `local_transmission`.

### 7.3 Weights and control

`Rc` is anchored on the BDBV-specific readiness self-assessment in the 2nd IHR EC report (Q3 2026).

| neighbour | w (was) | Rc | why it moved |
|---|---|---|---|
| South Sudan | **0.330** (0.370) | 0.80 | Haut-Uélé still notifying 22 cases/week across Wamba, Pawa, Boma Mangbetu, Isiro; IOM DTM recorded **119,986 movements at eight South Sudan flow-monitoring points in August 2026**. Trimmed because **Dungu has been silent since 18 September** and the province's own rate fell 3.4 → 2.8/day |
| Central African Republic | **0.175** (0.125) | 0.90 | **the largest change this round.** Bas-Uélé, on the CAR frontier, has re-ignited: **Dakwa newly affected 8 October**, Ganga 9 October, province 10 → 13 cases in eight days, and the Kenya export chain began at Buta. Its entry surveillance barely exists — 19 of 41 notification sites functional, **0 of 11 points of entry reinforced**, border-hygiene programme non-operational, provincial health division out of diesel, contacts reported concealed, no standards-compliant treatment centre and no ambulance. Weakest readiness of any neighbour (38%), which is also why its `Rc` is the highest |
| Rwanda | **0.150** (0.165) | 0.25 | North Kivu is now 43% of national notifications and growing, with the front at Kayna (**148.6 road-minutes from Goma**) and Alimbongo. Trimmed anyway because **AFC/M23 closed four axes around Kanyabayonga from 3 October** and Rutshuru suspended three more from 5 October — only goods vehicles and approved humanitarian traffic pass — and because Kayna's last case is 2 October. Held down further by readiness 94%, the best of any neighbour, and by Goma having been silent since May |
| Republic of the Congo | **0.140** (0.130) | 0.60 | Tshopo/Kisangani has re-ignited (Makiso-Kisangani, Mangobo, Kabondo; 48 → 59 cases in eight days) on the Congo-river corridor, and **ten private river ports of Kisangani do not operate on Sundays because of high taxes**, so Tshopo's point-of-entry reporting completeness collapsed to 44.4% on 5 October |
| Burundi | **0.075** (0.075) | 0.65 | borders South Kivu (closed since May); Bujumbura–Goma corridor; no readiness score, flagged among the largest gaps |
| Tanzania | **0.055** (0.060) | 0.50 | borders South Kivu; IOM DTM records travellers leaving Ituri for Tanzania; readiness 53% |
| Zambia | **0.038** (0.040) | 0.40 | no affected province adjacent; readiness 70% |
| Angola | **0.037** (0.035) | 0.45 | no affected province adjacent; readiness 64% |
| *Uganda* | *own hazard* | 0.35 | its own realised control: 5 local cases from 15 importations, chain closed in five weeks, 821/831 contacts completing follow-up, outbreak declared over 28 July 2026 |

**Local transmission.** `P(≥1 onward case | importation) = 1 − (1 + Rc/k)^{−k}` with k = 0.18:
**0.276** at Rc 0.90 (CAR), 0.263 at 0.80 (South Sudan), 0.241 at 0.65, 0.232 at 0.60, 0.213 at
0.50, 0.202 at 0.45, 0.190 at 0.40, **0.177** at 0.35 (Uganda), **0.145** at 0.25 (Rwanda). The
secondary confirmation must also fall inside the horizon: the lag from the imported case's
confirmation to the first secondary confirmation is drawn as the minimum of `m = Rc/P(≥1)`
gamma(15.3, 9.3) serial intervals, `F(t) = 1 − (1 − G(t))^m`, with m running 1.72 (Rwanda) to
3.26 (CAR).

### 7.4 Result

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| Uganda imported | 0.080 | 0.139 | 0.184 | **0.222** |
| South Sudan imported | 0.016 | 0.032 | 0.046 | **0.061** |
| CAR imported | 0.010 | 0.018 | 0.026 | **0.032** |
| Rwanda imported | 0.008 | 0.014 | 0.021 | 0.028 |
| Rep. of the Congo imported | 0.008 | 0.015 | 0.021 | 0.026 |
| Burundi / Tanzania / Angola / Zambia imported (+4) | | | | 0.013 / 0.010 / 0.007 / 0.007 |
| **ANY_NEIGHBOUR imported** | 0.127 | 0.219 | 0.291 | **0.352** |
| Uganda local | 0.023 | 0.045 | 0.055 | **0.063** |
| **ANY_NEIGHBOUR local** | 0.025 | 0.053 | 0.074 | **0.090** |

**Dependence assumption for `ANY_NEIGHBOUR`.** It is **not** `1 − Π(1 − pᵢ)`. It is the simulated
probability that at least one neighbour is hit **on the same path**, so the nine hazards are
**positively dependent through two shared channels** — the common simulated DRC prevalence path and
the common `r_C` draw — and conditionally independent given those. That is the justified assumption:
what drives all nine together is how large the DRC epidemic actually is. The bounds hold on the
written 3-dp values at every horizon; at +4, imported `max 0.222 ≤ 0.352 ≤ Σ 0.406` and local
`max 0.063 ≤ 0.090 ≤ Σ 0.093`. Every probability is floored at 0.001 — a rare event is not a zero —
and every series is non-decreasing in k with `local ≤ imported` at every horizon.

**Drivers I could not assess.** Current cross-border movement volumes: the in-repo point-of-entry
file is a static 2026-05-18 snapshot, so all corridor weighting rests on a five-month-old
denominator, and it covers **only** the Uganda frontier — there is no comparable file for South
Sudan, CAR, the Republic of the Congo or Rwanda, so those weights rest on affected-zone geography,
road travel time and the qualitative river/flow-monitoring records alone. Informal crossings, which
by construction appear in no dataset. Each neighbour's own **detection sensitivity** beyond a
*self-assessed* readiness score, so "no importation" in CAR at 38% readiness is much weaker evidence
than the same observation in Rwanda at 94% — and the Kenya case shows directly that a symptomatic
traveller can clear screening. Any genomic linkage that would separate a true importation from local
re-emergence. The size and outcome of **Uganda's own contact tracing around the 2–3 October
transit**, which appears nowhere in the repository — Uganda's dashboard is 77 days stale and its
government spokesman is quoted only as saying Uganda has no cases. And the duration and enforcement
of the AFC/M23 axis closures, for which no end date or review timeline was given.

---

## 8. Deliverable 3.4 — Underreporting (present-state nowcast at 2026-10-10)

### Cases
Three official anchors, all in-repo: the **WHO 2nd IHR Emergency Committee report** (28 Aug 2026)
states the true epidemic is **3 to 4 times larger** than surveillance shows (⇒ r_C ∈ [0.25, 0.333]);
**Africa CDC** put detection at **30–40%** (21 Aug) and restated **3×** on 2 September. Prior:
`r_C ~ logNormal(ln 0.295, 0.30)`.

The median is **nudged up from 0.290 to 0.295** because this week's signals are, on net, mildly
positive for ascertainment — the first such week in three rounds:

* *Upward:* national testing volume rose **+6.6%** (378 → 403 samples/day) while positivity **fell**
  17.1% → 15.4%, the combination that means detection is gaining on transmission rather than losing
  to it; contact follow-up recovered from the 73.1% trough of 2 October to a mean **81.4%** over
  4–10 October; **100% of validated suspected cases were investigated on every day**; alert
  verification was 100% on 6–7 October and 97%+ on 9–10 October; **26 laboratories are active with
  capacity above 4,700 samples/day**, so the constraint is no longer diagnostic.
* *Downward:* only **42–53%** of investigated suspects were referred to a transit or treatment
  centre; **Mambasa's treatment centre refused admissions for lack of places** on 9 and 10 October,
  leaving the transfer rate of suspects detected at Ituri's crossings at 0% then 20%; **Ituri
  transmitted no alert or contact data at all on 8 and 10 October** and Sud-Ubangi none on 8–10;
  North Kivu notified only **41.4%** then **60.9%** of its expected community alerts; two Ituri
  points of control are closed by insecurity; Bas-Uélé's entry network is non-functional and its
  community-death alerting is "weak and late".

σ is held at 0.30 because the two directions remain in genuine tension. The IDM model's posterior
PCR-access probabilities (0.60 in laboratory-served zones, 0.29 in unserved) and its finding that
contact tracing intercepts ~69% of the offspring of confirmed index cases are consistent with a
national reporting rate around 0.3 and are used only as that corroboration.

### Deaths — community-death arithmetic
With `s` the share of confirmed deaths that are community deaths confirmed by post-mortem swab,
`D_f` facility deaths fully ascertained and `a_c` the ascertainment of community deaths, reported
community deaths = `s/(1−s)·D_f` regardless of `a_c`, and true deaths = `D_f(1 + s/((1−s)a_c))`, so

> **`r_D = a_c / (a_c(1−s) + s)`**

From the INSP daily community/intra-CTE split over the 7 days to the anchor — 23/11, 20/10, 17/10,
26/11, 14/19, 30/10, 13/8 — `s = 143/222 = **0.644**` (the 11 reported days 09-29 … 10-10 give
234/348 = **0.672**); `s ~ N(0.655, 0.033)`. This is a **material fall** from last round's 0.690 and
it pushes `r_D` **up**. Swab yield `~ N(0.620, 0.085)`, anchored on 7–10 October: Ituri lost
**22/106, 32/99, 26/91 and 23/108 of its sampling attempts to resistance** (20.8%–32.3%) and
completed 57–78 of 91–108 safe-burial alerts; North Kivu swabbed every alerted body on 5 and
8 October but **carried 51 then 37 bodies over** and completed only 64% then 52.5% of expected
burials on 9–10 October; Tshopo swabbed 3 of 8 expected bodies on 7 October and could not swab five
on 5 October; Bas-Uélé carried out **no safe burial at all on 6 October**. Alert capture
`~ Beta(9.0, 5.5)` (mean 0.621), from North Kivu's 41.4%/60.9% of expected community alerts and the
two days on which Ituri transmitted nothing. `a_c` mean ≈ 0.385 ⇒
`r_D ≈ 0.385/(0.385·0.345 + 0.655) = 0.489`.

### Joint reweighting
The (r_C, r_D) pairs are reweighted by importance sampling so that the implied **true CFR**
`= 0.4830 · r_C/r_D` is plausible for BDBV: prior logNormal(median 0.330, σ 0.25) truncated to
[0.20, 0.60], anchored on EClinicalMedicine's pooled **32.8% (25.8–40.2)** over 1,593 cases and
cross-checked against the EID 2007 reanalysis (31.4% pre- / 25.1% post-intervention). The weighted
pairs are then systematically resampled to 100,000 equally weighted draws and shuffled onto the
simulated paths, so §7 and §8 share one set of draws.

| metric | reporting_rate | underreporting_rate | factor |
|---|---|---|---|
| cases | **0.304** [0.263 – 0.351] (90% 0.213 – 0.432) | 0.696 [0.649 – 0.737] | **3.29** [2.85 – 3.80] (90% 2.31 – 4.69) |
| deaths | **0.483** [0.423 – 0.543] (90% 0.342 – 0.629) | 0.517 [0.457 – 0.577] | **2.07** [1.84 – 2.36] (90% 1.59 – 2.92) |

`underreporting_rate` and `underreporting_factor` are **exact** monotone transforms of the written
`reporting_rate` row, quantile by quantile with the bounds swapped — the writer computes them from
the *rounded* reporting-rate values and the validator re-derives all 19 of each: e.g. cases
`underreporting_rate` lo90 = 1 − 0.432 = 0.568 ✓; `underreporting_factor` hi90 = 1/0.213 = 4.69 ✓.

**Implied true burden at the anchor: ≈ 29,500 cases and ≈ 8,980 deaths, true CFR 0.304** (the Monte
Carlo's own median of the ratio is 0.307) — inside the 25.8–40.2% meta-analysed range and just below
the EID 2007 post-intervention benchmark. The case multiplier **3.29×** sits inside WHO's stated
3–4× and just above Africa CDC's 3×.

**Signals I could not assess.** No line list, no serosurvey, no capture–recapture and no published
onset dates, so nothing here is estimated from individual data. The
`national_cumulative_suspected_cases` column stops on **2026-08-04** and
`national_cumulative_suspected_deaths` on **2026-07-11**, so the share of suspected cases never
tested cannot be computed directly and is carried only through the alert-cascade narrative.
Care-seeking and access barriers are observed only indirectly (families and youths seizing two
bodies from the Bunia ISTM centre on 5 October; a team stoned at Biakato; a Kabondo surveillance
focal point wounded with machetes while investigating a community death of a person who had escaped
from Ebola care; patients refusing transfer at Ituri's crossings on 7 and 10 October; a perception
of neglect at the Pawa treatment centre dominating community feedback in Haut-Uélé, with none of
13 feedback items resolved on 8 or 9 October; essential-service use at Viadana's referral hospital
down from 7,009 in May to 4,874 in September at 20% bed occupancy). No province-specific reporting
rate can be estimated, which matters because North Kivu's ascertainment is visibly worse than
Ituri's and North Kivu's share is rising.

---

## 9. Deliverable 3.5 — Late reporting (cohort week 2026-10-05 → 2026-10-11)

**The cohort is the eventually-reported set.** Per the brief, it is "cases (by symptom onset) and
deaths (by date of death) in the 7 days ending `current_week_ending` **that will eventually be
reported as confirmed**", and the three quantities are *fractions of that cohort*.
`unreported_this_week = 1 − ρ₀`, `still_unreported_+k = 1 − ρ_k`, `late_report_+k = ρ_k − ρ_{k−1}`,
where `ρ_k` is the share of the cohort's eventual reports already in the published national stream
by the end of horizon-week k. Permanent under-ascertainment is **not** in here — it is 3.4 — and the
reporting rate enters only through the Step-4 check `r × ρ_k` (§10.3).

**Why `ρ₀` is small for cases.** The published series is a **confirmation-date** series and the
cohort is defined by **onset date**, so `ρ₀` is governed by the onset→confirmation delay against a
gap to the week's end that averages only 3 days (onsets spread Mon 10-05 … Sun 10-11). The anchor
(2026-10-10) is **one day before** `current_week_ending`, so `ρ₀` is itself partly a one-day-ahead
nowcast. Over the 7 days to the anchor, **143 of 434 new case confirmations (32.9%) were community
deaths confirmed by post-mortem swab** (down from 35.3%), so the delay is a mixture:

* living cases at confirmation (67.1%): gamma, mean drawn N(6.0, 1.2) d, cv 0.58 — onset →
  care-seeking → validation → laboratory, with only 42–53% of investigated suspects referred on the
  day of investigation and admissions refused at Mambasa for want of places (§3.4);
* post-mortem confirmations (32.9%, `pm ~ Beta(13.2, 26.8)`): gamma, mean drawn N(11.5, 1.8) d,
  cv 0.43 — onset → death (Nash et al.: **9.3 d**) → burial alert → swab → laboratory.

**Deaths recover far faster, but less fast than last round.** Intra-CTE deaths concern
already-confirmed patients and appear the same day, and community deaths are swabbed at the burial
alert. But North Kivu now **carries bodies over from one day to the next** (51 on 8→9 October,
37 on 9→10 October, completing only 64% and 52.5% of expected burials), Tshopo could swab only
3 of 8 expected bodies on 7 October, and Haut-Uélé left 2 of 5 burials undone on 6 October. The
delay mean is therefore lengthened from 3.2 to **N(3.5, 1.0) d, cv 0.85**.

**The dragged channel.** A share of each cohort does not follow the ordinary delay curve —
retrospective attribution and reconciliation, provinces transmitting nothing (Ituri on 8 and
10 October, Sud-Ubangi on 8–10 October), bodies that could not be swabbed for want of a team or
because the family refused. `ε_C ~ Beta(2.25, 22.75)` (mean 0.090) and `ε_D ~ Beta(2.53, 19.47)`
(mean **0.115**, raised from 0.110 for the North Kivu carry-over), each catching up at a weekly
hazard `h ~ Beta(2.4, 5.6)` (mean 0.30): `ρ_k = (1 − ε)·F_k + ε·(1 − (1 − h)^k)`.

| | cases | deaths |
|---|---|---|
| `unreported_this_week` | **0.847** [0.812 – 0.874] (90% 0.745 – 0.904) | **0.574** [0.511 – 0.627] (90% 0.402 – 0.690) |
| `late_report` +1 / +2 / +3 / +4 | 0.514 / 0.224 / 0.057 / 0.015 | 0.444 / 0.064 / 0.018 / 0.009 |
| `still_unreported` +1 / +2 / +3 / +4 | 0.325 / 0.098 / 0.037 / **0.020** | 0.126 / 0.055 / 0.035 / **0.024** |

Scenario identity on the medians, cases: 0.514 + 0.224 + 0.057 + 0.015 + 0.020 = **0.830** against
`unreported_this_week` **0.847** — the 0.017 gap is exactly the approximation the brief anticipates,
because the identities hold **on every scenario** (`unreported_this_week = Σ late_report_+k +
still_unreported_+4` and `still_unreported_+k = unreported_this_week − Σ_{j≤k} late_report_+j` are
exact in the draws) but the medians of five correlated quantities do not add. Deaths:
0.444 + 0.064 + 0.018 + 0.009 + 0.024 = **0.559** against **0.574** (gap 0.014). At every quantile
level `still_unreported` is non-increasing in k and ≤ `unreported_this_week`, which the validator
checks row by row at all 19 levels.

**Right-truncation magnitude, delay shape and metric difference, all three weighed.** Truncation is
large for cases (only ~15% of the onset cohort is in the stream when the week closes) and moderate
for deaths (~43%). The shape is **fast-then-dragged** rather than uniformly slow: of the recoverable
backlog (`unreported_this_week − still_unreported_+4` = 0.827 for cases and 0.550 for deaths),
**62%** of cases and **81%** of deaths arrive inside week +1, and **89%** and **92%** within two
weeks, with a thin tail from the dragged channel. The metric difference is structural, not assumed:
deaths are detected at the moment they occur, cases several days after onset and — for **32.9%** of
them — only at death.

**Signals I could not assess.** No reporting triangle (date of onset × date of report) is published
anywhere in the repository or in the public sources, so `ρ_k` is built from a delay **model**
calibrated on the observed post-mortem share and on published onset→death parameters rather than
estimated from a triangle. Province-specific delays cannot be separated, which matters because
Bas-Uélé routes confirmation through the Buta laboratory and Haut-Uélé through Isiro, and because
Tshopo's river ports are unscreened on Sundays. Nor can I observe whether a reconciliation batch
will land inside the window; that is carried by the 10%/week batch term in §5, not here.

---

## 10. Cross-deliverable coherence (Step 4)

1. **Numbers ↔ turning points.** Both come from the *same* 100,000 paths. Every path's simulated
   7-day reported window at each horizon is classified into one of four regimes and the path weights
   are summed; no median is classified and no regime is imposed. The regime centres `m_k` are the
   deterministic path of the same model, so the two deliverables cannot drift apart by construction.
   The link is visible in the arithmetic: the median 7-day window path **434 → 434 → 423 → 414 →
   405** sits inside the `continued_trend` band at every horizon (bands 398–479, 387–467, 379–456,
   370–450), which is why `continued_trend` is the largest single regime throughout; the +4
   `peak_decline` threshold of 369 is 0.34 predictive log-sd below the +4 median
   (ln(369/405) = −0.093 against a +4 window sd of 0.270), which is why `peak_decline` is 0.35; and
   the `reacceleration` threshold of 481 is a **fixed absolute level** (434·e^U), which is why that
   probability stays at 0.25–0.26 across horizons even as the median path descends — the widening
   predictive spread exactly offsets the descending centre.
2. **Numbers ↔ underreporting.** 3.1 forecasts **reported** counts, so ascertainment enters only
   through *change* in reporting over the window. **Stable ascertainment is assumed in the central
   case**: `δ_asc` has mean **exactly 0.0000**/day this round (§3.5) with sd 0.0050/day (±15% at
   1 sd), which is the explicit channel by which detection uncertainty widens the reported-count
   intervals. The *level* of ascertainment (3.4) does not shift 3.1 at all; only its drift does. The
   reported death-to-case relationship is kept consistent with the **different** ascertainment of
   the two metrics: `r_D/r_C = 0.483/0.304 = 1.589`, so the reported CFR must exceed the true CFR by
   that factor — and indeed 0.4830 / 1.589 = **0.3040**, which the validator checks against the
   written rows exactly and which matches the Monte Carlo's own median implied true CFR (0.307) to
   within simulation error. The forecast holds the reported cumulative CFR at 0.4832 → 0.4834 across
   the four horizons; that +0.04-point drift is the North Kivu case-mix effect (§5.3) and is far too
   small to disturb the identity at any horizon.
3. **Late reporting ↔ underreporting.** They partition the missing reports by construction: 3.4 is
   `1 − r` (never arrives), 3.5 is `1 − ρ_k` (delay among those that do), and 3.5's fractions are of
   the eventually-reported cohort, so nothing is double-counted. The implied share of the cohort's
   **true** cases reported by +k, `r × (1 − still_unreported_+k)` (assuming the cohort's
   ascertainment matches 3.4), is

   | | week end | +1 | +2 | +3 | +4 |
   |---|---|---|---|---|---|
   | cases (r = 0.304) | 0.047 | 0.205 | 0.274 | 0.293 | **0.298** |
   | deaths (r = 0.483) | 0.206 | 0.422 | 0.456 | 0.466 | **0.471** |

   Each series rises monotonically and asymptotes just below its own reporting rate (0.298 vs 0.304;
   0.471 vs 0.483), the shortfall being the 2.0% / 2.4% of the cohort still in the dragged channel at
   +4. That is exactly the behaviour the partition requires, and it is plausible: four weeks after a
   case's onset, essentially all of the cases that will ever be confirmed have been.
4. **Late reporting ↔ numbers.** The DRC series is published by **confirmation date**, so the
   cohort's late confirmations are *already* part of the reported daily counts that 3.1 forecasts —
   they simply land on later published days. No separate backlog add-on is applied to 3.1, and that
   is the consistent treatment: 3.5 re-expresses the same flow on an onset-date basis. Two
   consequences are carried explicitly. First, the completeness correction in 3.1 is deliberately
   tiny (`trunc` mean +0.0003/day) and the upward batch term modest (10%/week, median +8%), so a
   positive slope correction and an explicit batch term do not double-count the same backfill.
   Second, **the recent movements are read in the light of 3.5**: because the published series is
   confirmation-dated, neither the fall 596 → 472 → 395 nor the rebound to 477 and the settle to 434
   is a truncation artefact of the newest week. The one value that *could* be a backlog arrival is
   **2026-10-03's +102** — the one October reporting day with no SitRep narrative in the
   repository — and
   §5.6 shows that dropping it from every trend fit moves the +4 cumulative-case median by 0.6% and
   the +1 median by 0.15%. What 3.5 does say is that the cases *with onset* in the current week are
   overwhelmingly still to appear (only ~15% of that cohort is in the stream), which is why the
   model's anchor level is not shrunk below the local estimators and why `ε_level` keeps sd 0.085.
5. **Spillover ↔ the rest.** Same anchor, same paths, same hotspot read, same `r_C` draws. The DRC
   trajectory enters each neighbour's probability twice. Through the shared daily prevalence factor
   `μ_C(t)/(434/7)`: the simulated `ANY_NEIGHBOUR` imported at +4 is **0.352** against
   **0.331** = 1 − exp(−(0.0459 + 0.0511)·29/7) that the same hazards would give at a flat anchor
   prevalence — *higher*, not lower, because the `r_C` scaling (0.295/r_C) is right-skewed and the
   reacceleration tail of §6 carries real weight; last round, with a steeper decline, the same
   comparison ran the other way. And through the geography weights, which are the §3.2 hotspot read
   verbatim: **CAR rises 0.125 → 0.175** because Bas-Uélé re-ignited on its frontier with no
   functioning entry surveillance; **RoC rises 0.130 → 0.140** because Tshopo/Kisangani re-ignited
   on the river corridor; **South Sudan is trimmed 0.370 → 0.330** because Dungu has been silent
   since 18 September and Haut-Uélé's rate fell; **Rwanda is trimmed 0.165 → 0.150** because,
   although North Kivu is now 43% of notifications and the front sits 148.6 road-minutes from Goma,
   AFC/M23 closed the Kanyabayonga axes on 3 October; **Uganda keeps much the largest probability**
   because its border-facing North Kivu zones are the fastest-growing in the country *and* because a
   symptomatic case transited Kampala undetected on 2–3 October. The turning points feed in through
   the same paths: a path classified `reacceleration` in §6 is a path with high prevalence in §7, so
   the 0.25–0.26 reacceleration probability is the same upper tail that produces the upper part of
   the 0.352.

---

## 11. Calibration feedback from the previous round (`…_score_prior.py`)

The 2026-10-06 round (anchor 2026-10-02, **8,442 / 4,080**) put the `+1` increment to **2026-10-11**
at a median of **540** cases, 90% [412, 697], and **279** deaths, 90% [216, 354]. The series now runs
to **2026-10-10** at 8,978 / 4,336, i.e. **+536 cases and +256 deaths in eight days**. Adding the one
remaining day (Sunday 2026-10-11) at the realised day-of-week-neutral 7-day mean times this round's
shrunk Sunday factors (cases 62.00 × 0.939 = 58; deaths 31.71 × 1.032 = 33) nowcasts 2026-10-11 at
**9,036 / 4,369**, i.e. increments of **594 and 289**:

| | prior median | prior 90% | realised (nowcast) | percentile |
|---|---|---|---|---|
| cases, +1 new | 540 | [412, 697] | **594** | **72.9** |
| deaths, +1 new | 279 | [216, 354] | **289** | **59.7** |

Both inside the 90% interval but **again biased low** — the third consecutive round in that
direction (the 2026-09-29 round landed at the 79.7th percentile). On turning points, the realised
+1 7-day window was **433 cases against `W_now` 453** (ratio 0.956), which lands squarely in the
prior round's `continued_trend` cell (374–474) — the cell it gave **0.53**, its modal bin; deaths
**221 against 228** also landed in `continued_trend`, given **0.60**. On spillover, **no land-border
neighbour reported a confirmed BDBV case** between the two cutoffs, consistent with the prior round's
`ANY_NEIGHBOUR` imported probability of 0.107 at +1 — but **Kenya**, which is not a neighbour and
therefore not in the CSV, confirmed an exported case that had travelled through Uganda.

**What changed as a result:**

1. **The central decline is halved.** BMA growth moves **−5.74%/week → −2.86%/week** (Rt
   0.876 → 0.938) and the median weekly case path from 453 → 418 → 398 → 380 → 366 to
   **434 → 434 → 423 → 414 → 405**. The reason is in the data, not the correction: the last four
   weekly values (472, 395, 477, 434) have a slope of −0.6%/week, the shortest fitted window now
   reads **+0.17%/week**, and WHO itself says the 21-day decline "does not yet indicate sustained
   epidemic contraction".
2. **The BMA weighting rule is now derived, not assigned.** Last round's weights were set by hand
   (0.12/0.13/0.14/0.13/0.14/0.12/0.12/0.10) after the two steepest windows missed their own
   endpoint by 18–23%. This round every window fits its endpoint to within 5%, so the weights are
   `0.5 × flat + 0.5 × (21-day local NB log-likelihood softmax)`, which puts 0.331 on the four-week
   window and ~0.10 on each of the rest.
3. **The level correction is kept, and slightly increased.** Weights move 0.30/0.45/0.25 →
   **0.30/0.40/0.30** toward the local-momentum estimator, because three rounds in a row have come
   in above the median. `L0` = 63.54/day, 2.5% above the realised 7-day mean.
4. **Intervals are essentially held, not widened further.** `ε_level` sd 0.090 → **0.085** (the three
   level estimators are closer together than last round), random-walk σ unchanged at 0.023, step
   probability 0.32 → **0.33**. The last two rounds' outcomes landed at the 73rd and 60th
   percentiles, so the width is doing its job; the rolling-origin finding that published 80%
   intervals for this outbreak covered only 41–67% argues against narrowing them.
5. **Turning points re-balanced sharply, and the band rule changed.** `reacceleration` for cases
   moves **0.10–0.11 → 0.25–0.26** and `continued_trend` **0.52–0.54 → 0.30–0.46**, purely because
   the regime being extrapolated is now flat. The band floor gains the term `0.90·U` (§6) so that an
   ordinary sawtooth week is not automatically counted as a change in dynamics now that `|m_k|` is
   small.
6. **The ascertainment-drift mean returns to zero** (−0.0005 → **0.0000**/day), because the testing
   contraction it was pricing has reversed: volume +6.6% with positivity −1.7 points.
7. **3.4 and 3.5 moved with the community-death share**, which fell **0.690 → 0.655**: `r_D` rises
   **0.460 → 0.483** and the post-mortem share in the delay mixture falls 0.353 → 0.329. `r_C` is
   nudged **0.290 → 0.295** on the positive laboratory and contact-follow-up signals; the death
   delay mean is lengthened 3.2 → 3.5 days and `ε_D` 0.110 → 0.115 for North Kivu's body carry-over.
8. **Spillover re-weighted on the new map and the new event**: CAR 0.125 → **0.175** (Bas-Uélé
   re-ignited, Dakwa newly affected, zero of eleven points of entry reinforced), RoC 0.130 → 0.140
   (Tshopo/Kisangani re-ignited), South Sudan 0.370 → 0.330 (Dungu silent), Rwanda 0.165 → 0.150
   (Kanyabayonga axes closed), geography uplift 1.75 → **1.90** and the Uganda uplift 1.50 →
   **1.85**, plus an explicit **λ_transit = 0.044** for the 2–3 October Kampala transit. Uganda's
   +4 imported probability rises 0.161 → **0.222** and `ANY_NEIGHBOUR` 0.296 → **0.352**.

The round stops short of calling the outbreak flat-and-rising. Ituri, still three-quarters of the
caseload, is genuinely declining; 18 of 64 affected health zones have been silent for 21 days;
contact follow-up and alert investigation have both recovered. The forecast is a *shallow continued
decline with a fat upper tail*, and §6 prices that tail at a quarter.

---

## 12. Self-check

`reasoning/code/2026-10-13_all-forecast-full_validate.py` runs **1,314 checks, all pass**:

* exact header strings on all five files; row counts **16 / 40 / 80 / 6 / 18**;
* `forecast_date`, `anchor_date`, `days_from_anchor` and `horizon_date` identical across every CSV
  that carries them, with the horizons **re-derived from the repository** as the first four Sundays
  strictly after `forecast_date`, `days_from_anchor` re-computed as **8 / 15 / 22 / 29** and
  `current_week_ending` verified to be the latest Sunday on or before `forecast_date`
  (**2026-10-11**);
* the anchors re-read from `data/processed/DRC_numerical_data_daily.csv` (**8,978 / 4,336** at
  **2026-10-10**);
* ascending `lo90 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90` on every banded row of all three interval
  files;
* **numbers**: non-negative integers, cumulative ≥ anchor and non-decreasing across horizons at
  every quantile, `+1` cumulative = anchor + `+1` new at **all 19** quantiles, cumulative 90% widths
  widening with horizon for both metrics, the `+2..+4` 7-day `new` medians matching the cumulative
  median steps to within 6% (realised ≤ 0.5%), incident death:case in [0.30, 0.70] and cumulative
  CFR in [0.44, 0.53] at every horizon;
* **turning points**: `continued_trend + any_substantial_change = 1` and
  `any_substantial_change = plateau + peak_decline + reacceleration` **exactly** at 2 dp (the writer
  fixes `continued_trend` and absorbs the rounding residue in the largest of the other three), every
  probability in [0, 1] and written to exactly 2 dp, 2 metrics × 5 events × 4 horizons;
* **spillover**: non-decreasing in k, `local ≤ imported` at every horizon,
  `max_i p_i ≤ ANY ≤ min(1, Σ_i p_i)` on the file's own 3-dp values for both events, the floor of
  0.001 respected, and the neighbour set exactly the nine land-border neighbours plus
  `ANY_NEIGHBOUR`;
* **underreporting**: `underreporting_rate = 1 − reporting_rate` and
  `underreporting_factor = 1/reporting_rate` with bounds swapped, re-derived at **all 19** quantiles
  for both metrics, `reporting_rate ∈ (0, 1]`, case reporting < death reporting;
* **late reporting**: fractions in [0, 1], `still_unreported ≤ unreported_this_week` and
  non-increasing in k at **every** quantile, horizon 0 carrying `horizon_week_ending` =
  `current_week_ending` and +k carrying `current_week_ending + 7k`, and the scenario identity holding
  on the medians to within 0.05 (actual gaps 0.017 cases, 0.014 deaths);
* plus the cross-deliverable relations of §10.2, §10.3 and §10.1 — implied true CFR 0.304 inside
  [0.20, 0.60] with `reported CFR = true CFR × r_D/r_C` exact on the written rows, `r × (1 − still_+k)`
  rising monotonically to just below the reporting rate for both metrics, and the median weekly path
  of 3.1 lying inside the stated bands of 3.2 at every horizon for both metrics.

Every current-outbreak figure in this document traces to a file under `data/`; every method,
parameter or forecast-context input brought from outside is cited in §1.2 with its URL and date. No
operational biological, laboratory, diagnostic, clinical or protocol content was sought, opened,
stored or used anywhere in this forecast.
