# Underreporting (ascertainment) nowcast — 2026 Bundibugyo virus disease outbreak

**forecast_date:** 2026-08-04 (run context)
**Output CSV:** `forecasts/underreporting/2026-08-04_full.csv` (12 rows = 2 countries x 2 metrics x 3 quantities)
**Scripts:** `reasoning/2026-08-04_underreporting-full_cfr-deconvolution.py`,
`reasoning/2026-08-04_underreporting-full_model.py`,
`reasoning/2026-08-04_underreporting-full_selfcheck.py`
**Prior run consulted as a prior, not copied:** `reasoning/2026-07-28_underreporting-full.md`.
Changes made against it are flagged **[CHANGE vs 7-28]** throughout.

**Estimand.** `reporting_rate` (rho) = reported **laboratory-confirmed** count at `anchor_date`
divided by the **true** cumulative number of symptomatic BDBV cases (cases) / deaths in BDBV cases
(deaths) occurring on or before that date. This is a **present-state nowcast of the permanent
undercount** — events never captured — and is distinct from late-reporting backfill. It is not a
+1..+4-week forecast of counts, regime or spillover; there is no `horizon` column.

**Case definition of the target.** "Cases" = symptomatic disease meeting the national case
definition; asymptomatic/paucisymptomatic infection is **excluded** from the denominator (it is
outside what surveillance is trying to count, and the published benchmarks disagree wildly).
"Reported" = the confirmed count only, which is what the repo series carries; epi-linked unswabbed
**probable** cases and deaths are therefore part of the *true* total but not of the *reported*
total. That is a quantified part of the gap in both countries.

---

## 1. Countries in and out

| Country | Status in repo | In estimate? | Why |
|---|---|---|---|
| **DR Congo** | `status: active`, last confirmed case 2026-08-02, 5 provinces (Ituri, North Kivu, Haut-Uélé, Tshopo, South Kivu) | **Yes** | Sustained community transmission; WHO (1 Aug, data to 30 Jul) calls it "intensifying", the largest Ebola outbreak ever recorded in the country, with the week to 30 Jul the highest weekly total so far (567 cases, 296 deaths) |
| **Uganda** | `status: ended` **[CHANGE vs 7-28: was `silent`]** — MoH declared the outbreak **over on 28 July 2026**; 20 confirmed (15 imported + 5 local), last confirmed case 2026-06-21 | **Yes, with a status caveat** | Not a single imported case: a documented **local secondary chain** of 5 cases including health workers and the driver of the index case. Transmission is no longer ongoing, so the estimate is now a **terminal (final) cumulative** ascertainment estimate for a closed chain rather than a live one. Retained because the brief names cross-border Uganda and because the final undercount is a well-defined, still-informative quantity |
| France | `status: silent`; 1 imported case (an ALIMA intensivist symptomatic on a flight, notified 24 Jun 2026), no secondary transmission among contacts | **No** | Single imported/recovered case — excluded per the brief |
| Germany | 1 medevac (humanitarian worker, high-isolation unit) | **No** | Single medevac-only case — excluded per the brief |

Sources: `data/spread-summaries/spread_summary.json` rows 0/5/41/58 (country/status/first–last case
dates); `data/web_research/effectiveness_summary.json` idx 5, 9;
`data/web_research/other_findings_summary.json` idx 10.

## 2. Anchors and reported counts (all in-repo)

| Country | `anchor_date` | Confirmed cases | Confirmed deaths | Recovered | Source |
|---|---|---|---|---|---|
| DRC | **2026-08-02** | **3,802** | **1,707** | 727 | `data/processed/DRC_numerical_data_daily.csv` last row; `..._metadata.json` records INSP SitRep **n°80, 02-08-2026** (`insp.cd/sitrep-n080-mve-b_02-08-2026/`) |
| Uganda | **2026-07-28** | **20** | **2** | 18 | `data/processed/uganda/numerical_data_uganda_numerical_values.csv`; metadata `dashboard_as_of_date: 2026-07-28` — also the end-of-outbreak declaration date |

Per-country anchors, because the two national reporting streams have different as-of dates (DRC 2
days, Uganda 7 days behind `forecast_date`).

Derived at the DRC anchor: crude confirmed CFR = 1707/3802 = **0.4490**; resolved-case CFR =
1707/2434 = **0.7013**; share of confirmed cases with a known outcome = 2434/3802 = **0.6402**.

Uganda anchor detail (same file): 831 contacts listed, **all completed 21-day follow-up**, 0 active;
604 alerts with 594 verified (**98.3%**); **2,482 persons tested** (cumulative positivity
20/2,482 = **0.81%**); 5,465 travellers screened; 2,105 inbound / 1,714 outbound travellers logged.

**Reconciliation on matching dates.** `other_findings_summary.json` idx 8 records that WHO-sourced
and DRC-government-communication figures disagree for the same days: WHO (via AFP/NAN/WSWS,
2–3 Aug) gives **3,605 cases / 1,587 deaths as of 30 July**, which matches this repo's series
exactly; Al Jazeera citing a government update gives 3,442/1,521 for 30 July and 3,532/1,556 for
31 July. Per the reconciliation rule the **WHO/INSP-aligned repo series is used** and the
government-communication figures are discarded. The **22 Jul 2026 INSP harmonisation** (cases
2,536 -> 2,905, deaths 1,033 -> 1,269 in one day, footnoted as database integration rather than
24-hour notifications) is treated as a **retrospective reallocation** and handled explicitly in the
delay-adjusted CFR, not as incident cases; Africa CDC separately attributed the ~50% weekly rise in
deaths to a backlog (`other_findings_summary.json` idx 11).

## 3. Method

**(a) CFR deconvolution / severity-based ascertainment**, as implemented in the Epiverse-TRACE
`cfr` R package (`cfr::cfr_static`, `cfr::estimate_ascertainment`;
<https://cran.r-project.org/web/packages/cfr/vignettes/cfr.html>), whose delay adjustment follows
**Nishiura H, Klinkenberg D, Roberts M, Heesterbeek JAP. PLoS ONE 2009;4(8):e6852**:

  `u_T = Σ_i c_i F(T−i) / Σ_i c_i`,  `CFR_adj = D_T /(C_T · u_T)`, F = CDF of the report-to-death delay.

Then the coherence identity, which keeps the two metrics tied together:
`c_true = D_true/C_true = CFR_adj · ρ_C/ρ_D`  ⇒  **`ρ_C = (c_true / CFR_adj) · ρ_D`**.

**(b) Capture–recapture / record-review benchmarks** for the death channel:
- **Gignoux E, et al. Emerg Infect Dis 2015;21(12):2265–7** (Montserrado County, Liberia,
  1 Jun–14 Aug 2014): Chapman 2-sample CRC on the MoHSW investigation database (227) and the ELWA
  ETU registry (99), 25 in both, 326 recorded -> **876 estimated cases (95% CI 608–1,143)**, i.e.
  a ~2.7-fold undercount (CI ~1.9–3.5x). Verified from
  <https://pmc.ncbi.nlm.nih.gov/articles/PMC4672419/>.
- **Rothstein JD, et al. Emerg Infect Dis 2021;27(12)** (DRC 2018–2020 contact tracing):
  capture–recapture sensitivity **99% (95% CI 0.99–0.99)** for case-patients *with any contacts*
  but only **49% (95% CI 0.43–0.55)** for case-patients *with infected contacts*. Verified from
  <https://wwwnc.cdc.gov/eid/article/27/12/20-4958_article>.
- The outbreak's **own** in-repo record review (Mongbwalu, section 4a).

**(c) Delay distribution.** Gamma, means 3–10 d (sd scaled), because the DRC series is dated by
**confirmation/report**, not symptom onset, so confirmation-to-death is shorter than onset-to-death.
External anchors: median onset-to-death 8 d (IQR 7–11) in Conakry (*NEJM* 2014, NEJMoa1411249);
mean time to death after hospital admission 4.2 ± 6.4 d (WHO Ebola Response Team, *NEJM*
2014;371:1481–95, NEJMoa1411100); derived mean onset-to-death ≈ 7.5 d from the same study.

**(d) True-CFR benchmark (labelled).** **BDBV historical CFR 25%–51%** — Boatemaa, Osei & Forkuo,
PRISMA-ScR scoping review of 100 studies, *BMC Infect Dis*, 9 Jul 2026, recorded in
`data/web_research/flexible_summary.json` idx 24; independently corroborated there by **US CDC
MMWR, 11 Jun 2026 (25%–50% in the 2007 and 2012 BDBV outbreaks)**, and externally by CEPI's BDBV
page (2007 Uganda ~25%, 2012 DRC ~50%), <https://cepi.net/ebola-bundibugyo>.

**(e) Monte Carlo.** 600,000 joint draws over all inputs. The WHO stated case multiplier enters as
an **importance-weighting likelihood** on ρ_C so that ρ_C and ρ_D stay jointly coherent through the
identity. Uganda uses a component-accounting route instead (section 5) because the CFR route is
uninformative at n = 20.

Not used as inputs, recorded only as context: the WHO stochastic SEIRD study
(Chamla et al., *Lancet Infect Dis*, 25 Jun 2026), the US CDC branching-process MMWR scenarios
(11 Jun 2026), and the live epiforecasts `BVDOutbreakSize` Bayesian ascertainment nowcast
(`flexible_summary.json` idx 29) — the last is a methodological comparator only; no figure was
taken from it, per the "no web figures for the current outbreak" rule.

---

## 4. DRC — signal by signal

### 4a. Deaths (ρ_D)

Mechanistic decomposition `ρ_D = [(1−f)·ρ_etc + f·ρ_out] · resid`, where `f` is the true share of
deaths occurring **outside** the designated ETC/transit network.

| Signal | Value at/near the anchor | Source | Direction / magnitude |
|---|---|---|---|
| **Outside-network death share `f`** | WHO AFRO RD Janabi, 17 Jul: "approximately **two-thirds** of deaths were occurring in communities among people who never reached a health facility"; Africa CDC via Xinhua 22 Jul: ">70% of new cases and **60% of new deaths**" arising in communities; Al Jazeera 30 Jul: "**63 percent** of confirmed deaths over the preceding two weeks occurred outside treatment centres"; North Kivu cumulative **209 of 285 confirmed deaths (73.3%) occurred in the community** (INSP, 2 Aug) | `flexible_summary.json` idx 36; `effectiveness_summary.json` idx 0, 12; `context_summary.json` idx 95 | Prior **0.65**, 90% [0.56, 0.73] **[CHANGE vs 7-28: 0.63 -> 0.65]**, nudged up because North Kivu — now the fastest-growing province — sits at 73% and because the 30 Jul figure is measured, not rounded |
| **In-network death capture `ρ_etc`** | Deaths of patients already admitted and confirmed. North Kivu reports intra-treatment-centre mortality exactly (**55 deaths among 155 admissions = 35%** on 1 Aug; 48/142 = 34% on 30–31 Jul), i.e. the denominator is tracked patient-by-patient; facility swab coverage was near-complete (39/40, 38/40, 33/33 in NK, 21 Jul) | `context_summary.json` idx 95; `npi_summary.json` idx 70 | **0.96**, 90% [0.90, 0.993] |
| **Outside-network death capture `ρ_out`** — direct | Ituri post-mortem swabs per **death alert**: **47/78 = 60.3%** (26 Jul), **42/96 = 43.8%** (30 Jul, 72 new + 24 carried over), **34/71 = 47.9%** (1 Aug), **60/99 = 60.6%** (2 Aug); pooled **183/344 = 53.2%**. Safe-and-dignified-burial completion 78% (26 Jul), 56% (30 Jul), 82% (2 Aug); cumulative since 20 May **2,629 SDB on 3,247 death alerts = 81.0%** (1 Aug) | `npi_summary.json` idx 4 | Central ~0.53 |
| **`ρ_out`** — internal-consistency route | Observed community share **among confirmed deaths** nationally: 18/32 (26 Jul), 21/50 (27 Jul), 11/24 (30 Jul), 20/34 (31 Jul), 20/36 (1 Aug); mean of daily shares **g = 0.517**. Inverting `g = f·ρ_out /[f·ρ_out+(1−f)·ρ_etc]` gives `ρ_out/ρ_etc = [g/(1−g)]·[(1−f)/f] = 1.0704 × 0.5385 = 0.576`, so with ρ_etc = 0.96, **ρ_out ≈ 0.553** | `context_summary.json` idx 95 (INSP daily community/ETC death split) | Independent of the swab ratios and lands in the same place |
| **`ρ_out`** — coverage/denominator gaps | The Ituri burial pillar reports from only **13 of 32 health zones (40.6%)** on 26 Jul and 1 Aug and **16 of 32** on 2 Aug, so the death-alert denominators are themselves incomplete. Refusals continue: 6 on 26 Jul (Nyankunde 3, Rwampara, Mandima, Mongbwalu), 2 on 1 Aug (Mandima, "disbelief in the disease"), **9 on 2 Aug** (Nia-Nia 5, Mandima 2, Bunia, Nyankunde). Resistance persists in Mambasa, Nyankunde, Mandima, Aru, Bambu. WHO rated SDB preparedness the weakest IPC component at 22% (21 Jun); the 26 Jul national IPC assessment of 947 facilities scored **38.0% overall**, with PPE 11%, training 13% and isolation set-up 17% | `npi_summary.json` idx 4; `context_summary.json` idx 160 | Pushes ρ_out down and widens the interval |
| **`ρ_out` floor** — outbreak's own record review | Mongbwalu retrospective review, 1 Apr–14 May 2026: 256 records, **57 hospital deaths**; a meeting of five health-area nurses surfaced **45 further community deaths never notified** ⇒ notification rate 57/102 = **0.559** (factor 1.79) at outbreak onset, before any burial system existed | `context_summary.json` idx 13 | Hard historical floor; the modelled ρ_out median 0.54 sits at it, consistent with a built-but-strained SDB system whose *reporting* completeness has since deteriorated |
| **Residual national reporting loss `resid`** | On the anchor date **Haut-Uélé presented no alert-management slide and Tshopo transmitted no deck**, so national alert totals covered only 3 of 5 provinces; North Kivu's reporting completeness was **25 of 34 health zones (73.5%)**; Tshopo's Kabondo health zone remains at **0% contact follow-up** and the forcible removal of a confirmed case's body from the Makiso-Kisangani morgue has **no operational follow-up**; the Kambala, Logo and Damas health zones of Ituri have **no contact listed at all despite cumulative cases**; response and SDB at **PK 51 (Nia-Nia)** were suspended pending securing, and a body was moved clandestinely by motorbike from PK 51 to Kisangani; INSP's standing footnote since 25 May states that **"deaths among confirmed cases are underestimated because diagnostic confirmation is late"**; INSP's own research pillar names "uncontrolled movements of patients and of dead bodies", uncontrolled crossing points and **corruption at control points** as drivers of spread | `npi_summary.json` idx 0, 3; `context_summary.json` idx 17, 162, 166, 171; `spread_summary.json` (Tshopo) | **0.92**, 90% [0.83, 0.985] **[CHANGE vs 7-28: 0.93 -> 0.92]** — two provinces silent on the anchor date |
| **Backfill magnitude (not the estimand)** | The 22 Jul harmonisation added **+236 deaths in one day** (+22.8%); North Kivu harmonisations removed 2 deaths (26 Jul) and added 11 (27 Jul); the anchor is set **11 days after** the big integration to minimise the pending share | `context_summary.json` idx 13, 95 | Shows ~20% of the eventual count can be pending at any instant; anchoring well clear of it makes the estimate dominated by permanent loss |
| **Cross-check (not an input)** | Health-worker deaths: INSP totals ~46 (Ituri 43 + NK 3) at the anchor; AP (3–4 Aug) reports "at least 44 infected health workers had died" — the official count **matches or exceeds** the aggregator, so no HCW death undercount is evidenced | `context_summary.json` idx 1; `effectiveness_summary.json` idx 13 | Neutral; supports ρ_etc being high for tracked groups |

**Arithmetic at the medians:** `(1−0.65)·0.96 + 0.65·0.54 = 0.336 + 0.351 = 0.687`; `× 0.92 = 0.632`
unweighted. After the joint WHO weighting (which correlates ρ_D with ρ_C through the identity), the
posterior median is **ρ_D = 0.621** (factor 1.61).

### 4b. Cases (ρ_C)

Delay-adjusted CFR from `2026-08-04_underreporting-full_cfr-deconvolution.py`
(67 sitrep dates 2026-05-14 -> 2026-08-02 interpolated to a daily grid and differenced):

| delay mean (sd) | u_T | CFR_adj as-reported | CFR_adj de-harmonised |
|---|---|---|---|
| 3 (2.5) | 0.934 | 0.4808 | 0.4803 |
| 4 (3.0) | 0.911 | 0.4927 | 0.4914 |
| **5 (4.0)** | **0.886** | **0.5068** | **0.5034** |
| 6 (4.5) | 0.861 | 0.5213 | 0.5158 |
| 8 (6.0) | 0.812 | 0.5527 | 0.5415 |
| 10 (7.0) | 0.765 | 0.5869 | 0.5692 |

Central **CFR_adj = 0.505** (mean of the two 5-day treatments), full range 0.480–0.587; carried as
lognormal(median 0.505, 5–95% 0.474–0.590). Sanity: it sits between the crude 0.449 and the
resolved-case upper bound 0.701. ✔ **[CHANGE vs 7-28: CFR_adj fell 0.531 -> 0.505]** because in the
last week cases grew faster than deaths (+540 vs +270 over the 7 days to 2 Aug) as testing scaled
up — mechanically raising ρ_C.

| Signal | Value at/near the anchor | Source | Direction / magnitude |
|---|---|---|---|
| **Elevated delay-adjusted CFR vs benchmark** (primary) | `CFR_adj = 0.505` (0.474–0.590) against a BDBV benchmark of **25%–51%** | benchmark: `flexible_summary.json` idx 24 (Boatemaa *BMC Infect Dis* 2026; CDC MMWR 2026) | CFR_adj is at the very top of the benchmark ⇒ missed milder cases |
| **`c_true` internal anchor** — best-ascertained subgroup | INSP frontline-personnel register, 2 Aug: Ituri **140 confirmed, 43 deaths, 71 recovered, 23 hospitalised** ⇒ crude CFR 30.7%, **resolved-case CFR 43/114 = 37.7%**; NK 11 cases/3 deaths; Haut-Uélé 3. North Kivu **intra-treatment-centre mortality 35%** (55/155) | `context_summary.json` idx 1, 95 | **New this run [CHANGE vs 7-28].** Health workers are the subgroup with near-complete case ascertainment (occupational monitoring, testing on symptom onset), so their ~30–38% CFR is the best in-outbreak read on the true CFR, and it sits well below the national confirmed 44.9%. Sets `c_true` median **0.38**, 90% [0.28, 0.50] (was 0.36) |
| **WHO's own stated multiplier** (external likelihood) | WHO DG: true cases "could be **more than double**" the government figures (Al Jazeera 25 Jul); WHO estimating the true scale at **"two to four times"** official (STAT/AP 22 Jul) | `other_findings_summary.json` idx 1 | Lognormal on the factor, median **2.8**, 90% [1.90, 4.50] ⇒ ρ_C 0.22–0.53. Retained but noted as ~10 days stale and predating the testing scale-up below |
| **Transmission outside known chains** | **>80% of new cases identified outside known contact lists** (WHO AFRO 17 Jul); WHO 5 Jul: only **32.4%** of confirmed cases detected through contact follow-up; INSP/Africa CDC 12–14 Jul: only **15–20%** of cases linked to a registered contact, and **0 of 27** new Ituri cases on 12 Jul were listed contacts | `flexible_summary.json` idx 36; `context_summary.json` idx 142 | Far worse than DRC 2018–20, where capture–recapture put contact-tracing sensitivity at 99% for cases with any contacts (Rothstein, *EID* 2021). Strong downward pressure; qualitative, no clean multiplier |
| **Contact follow-up gap** | On the anchor date **18,276 contacts under follow-up, 14,466 seen (79.2%)** against a 95% threshold, *down* 0.9 points; three Ituri zones account for 76.5% of the 2,062 not seen (Mangala 904 not seen / 43.7% follow-up, Fataki 51.8%, Bunia 61.8%); North Kivu 74.7% with **152 lost to follow-up and 915 never seen**; Haut-Uélé 66.7%; Tshopo no data. Rates are computed **only over reporting zones**. Africa CDC (22 Jul): of ~**97,000** contacts that should have been traced only ~**10,000** identified and 8,500 followed (10.3%); the government's own channel confirms **78.3%** of *listed* contacts followed on 28 Jul, down from 82% mid-July | `npi_summary.json` idx 3; `effectiveness_summary.json` idx 0; `other_findings_summary.json` idx 0 | Used **directionally**: the repo itself flags the <9% and ~78% denominators as unreconciled. Trend is deteriorating |
| **Testing / lab constraint — improving** | Ituri **new-confirmation positivity 49/290 = 16.9% (1 Aug)** and **39/210 = 18.6% (2 Aug)**, against 51.3% apparent on 25 Jul; apparent positivity 28.4% (26 Jul), 42.2% (27 Jul), 25.7% (30 Jul), 27.1% (31 Jul), 23.1% (1 Aug), 25.2% (2 Aug), on 210–290 samples/day. WHO: **19 diagnostic laboratories/testing units** operational across five provinces as of 29 Jul (up from 16 on 19 Jul and 1 at onset), North Kivu backlog fully cleared, 54 laboratory experts deployed, 2,496 PCR kits and 14,000 RadiOne tests distributed; capacity raised from 200–400/day at 2 sites to **>2,000/day** (WHO EUL announcement, 2 Jul) | `npi_summary.json` idx 5; `flexible_summary.json` idx 27 | **[CHANGE vs 7-28] The single biggest improvement.** Halving Ituri positivity while daily confirmations rose is the signature of a widening, not a rationed, testing net — it raises ρ_C. Case-finding, not lab capacity, remains binding |
| **Testing — worsening where growth is** | North Kivu positivity **rose** from 5.2% (25 Jul) to 11.0% (27 Jul), 10.2% (30 Jul), 14.4% (1 Aug), **13.6% (2 Aug)**; NK alert flow **more than doubled in a day** (571 -> 731) and NK now carries the larger alert volume; only 1 of Haut-Uélé's 13 planned laboratories is operational; proximity labs at Rwampara, Fataki, Bambu-mine, Boga and Mambasa remain unbuilt | `npi_summary.json` idx 5, 0 | Partly offsets the Ituri gain; the new growth front is the worse-ascertained one |
| **Provincial CFR heterogeneity** | At the anchor: **North Kivu 68.8%** (414 cases / 285 deaths, harmonised — highest in the country), Tshopo 71.4%, Haut-Uélé 55.7%, **Ituri 41.7%**, South Kivu 33.3%; national 44.9%. INSP reads the **27-point NK–Ituri gap as the mark of very late detection**, and from 13–14 Jul explicitly as "compatible with late detection of cases and **under-notification of less severe forms**". Reconstructing the provincial split from these ratios gives Ituri ≈ 3,325 cases / ≈1,387 deaths (87.5% / 81.2% of national) and Haut-Uélé ≈ 53 cases | `context_summary.json` idx 95 | Ituri's 41.7% is inside the benchmark; NK's 68.8% is far above it. Under-ascertainment of cases is therefore concentrated in NK, Tshopo and Haut-Uélé, which are the growth fronts |
| **Detection ceiling — now broken** | Bouhentala (medRxiv, 17 Jul, doi:10.64898/2026.07.16.26358218) read the 40–52/day plateau of 25 Jun–13 Jul plus a rising death-to-case ratio as **saturated detection** (Rt 1.28 on 7 Jul). Confirmations have since risen to ~77/day (repo: +540 cases in the 7 days to 2 Aug; WHO's week to 30 Jul the highest ever at 567 cases) | `flexible_summary.json` idx 11; `effectiveness_summary.json` idx 5 | The ceiling argument applied to July; the break upward is consistent with ascertainment improving. Low confidence (single-author preprint) |
| **Care-seeking and access barriers** | >60% of deaths in the community before accessing care (STAT/AP 22 Jul); "those who go to the Ebola treatment centre must die" (HumAngle 21 Jul); two ETCs burned; **9 of 12 health posts closed** in Heritage health area, Djugu; a case that had **escaped care was recovered at Pawa** (Haut-Uélé, 2 Aug) and a clinically recovered patient is threatening nursing staff at Boma Mangbetu; a **religious leader in Kisangani is broadcasting messages denying that Ebola exists** (1 Aug); responder pay collapsed again — the daily risk premium was **halved from US$25 to US$12** and Mongbwalu general referral hospital's entrance was **blockaded on 3 Aug** over three months of unpaid salaries; NBC/WSWS (3 Aug) report US aid cuts degrading supplies and laboratory support; ~90% of cases in remote Ituri with M23/ADF-driven access loss; 16 displacement sites with confirmed cases hosting >270,000 people; a Tshopo IDP camp scored **19.4% on IPC** | `acceptance_summary.json` idx 1, 2, 9; `effectiveness_summary.json` idx 4, 14, 18; `context_summary.json` idx 163, 164, 165, 167, 169; `flexible_summary.json` idx 62 | All push ρ_C down and widen the case–death gap: a death is a visible event attached to an alert/burial pipeline, a surviving mild case leaves no trace |
| **Indirect corroboration of care avoidance** | UNFPA via AP (3–4 Aug): weekly maternal deaths in Ituri rose from **3.1 (pre-outbreak 2026) to 5.8 (25 May–19 Jul)**, and the share of maternal deaths **outside** health centres from **9.1% to 17.4%** | `other_findings_summary.json` idx 12 | Independent, non-Ebola evidence that facility avoidance roughly doubled — the mechanism that hides mild cases. Context, not an input |
| **Count harmonisation** | 22 Jul integration raised cases 2,536 -> 2,905 (+14.5%) and redistributed zone burden; on 2 Aug the Ituri frontline-personnel cumulative **fell by two** through reclassification, which INSP itself says "breaches the non-regression rule"; the IPC pillar's separate count of contaminated providers (134/2,884) still contradicts the surveillance register | `context_summary.json` idx 1, 13 | Backfill/classification channel, deliberately anchored around |

**Arithmetic:** CFR-route prior `ρ_C = (0.38 / 0.505) · 0.632 = 0.752 · 0.632 = 0.476` (MC median
0.470). Pooling the WHO 2–4x likelihood pulls it to a posterior median **ρ_C = 0.434**
(factor 2.30). **[CHANGE vs 7-28: 0.382 -> 0.434]**, driven by the lower CFR_adj, the higher
`c_true` from the health-worker anchor, and the halving of Ituri test positivity.

**Coherence check.** Implied eventual true CFR `= CFR_adj · ρ_C/ρ_D = 0.505 · 0.434/0.621 = 0.353`
— comfortably inside the 25–51% BDBV benchmark and close to the health-worker resolved-case CFR of
0.377. ✔ The ratio of the *implied totals to date* (2,749/8,760 = 0.314) is lower, as it must be:
1,368 of the 3,802 confirmed cases have no recorded outcome yet, so deaths-to-date/cases-to-date is
right-censored below the eventual CFR. ✔

### 4c. Implied corrected totals (context only — not the deliverable)

- Cases: 3,802 / 0.434 ≈ **8,760** (90% ≈ 6,680 – 11,700)
- Deaths: 1,707 / 0.621 ≈ **2,750** (90% ≈ 2,360 – 3,320)

Consistency with the death mechanism: 2,750 true deaths × 0.65 outside-network ≈ 1,790, of which
1,707 × 0.517 ≈ 883 are captured as confirmed community deaths ⇒ implied ρ_out ≈ 0.49, inside its
prior. ✔ For scale only, these sit between the WHO stochastic SEIRD central scenario (~8,210 cases
by September 2026; Chamla et al., *Lancet Infect Dis* 2026) and the US CDC branching-process
20%-isolation scenario (65% of simulations ≥20,000 cases by 22 Aug; *MMWR* 2026;75(22)) — both
recorded in `flexible_summary.json` idx 4, 5. Neither was used as an input.

---

## 5. Uganda — signal by signal

**Status change.** Uganda's MoH declared the outbreak **over on 28 July 2026**
(`spread_summary.json` row 5, via Africa CDC brief n°71; `effectiveness_summary.json` idx 9). The
estimate is therefore the **final** cumulative ascertainment of a closed 20-case chain, not a live
nowcast. `other_findings_summary.json` idx 10 records that outlets give **incompatible accounts of
the 42-day rule** (Al Jazeera: completed, counted from the 16 June discharge of the last locally
infected patient; Xinhua: an early declaration justified on epidemiological grounds after the
16 July discharge; earlier reporting implied a countdown ending ~27 August). If the declaration was
early, a late undetected chain is marginally more possible — carried in the lower tail of ρ_C.

The CFR route is unusable here: 2 deaths in 20 cases gives an exact binomial 95% CI of 1.2%–31.7%,
spanning the whole BDBV benchmark. Component accounting is used instead:

`T_C = 20 + p_prob + U_C`  ,  `T_D = 2 + p_prob + U_C·cfr_u`  ,  `ρ_C = 20/T_C`, `ρ_D = 2/T_D`.

| Component | Value | Evidence | Source |
|---|---|---|---|
| **`p_prob`** — probability WHO's **1 probable case / 1 probable death** is a true BDBV case-and-death | **0.65**, 90% [0.25, 0.95] | **New this run [CHANGE vs 7-28].** WHO's weekly external situation report 11 (data to 26 Jul) puts Uganda at **20 confirmed + 1 probable case and 2 confirmed + 1 probable death — 21 cases, 3 deaths, CFR 14.3%**, carried consistently by WHO since 30 May, while the MoH dashboard and Africa CDC report only the confirmed 20/2. WHO's probable definition requires an epidemiological link, and the repo notes Uganda's suspected cases were reclassified *after investigation* so that confirmed **and probable** are reported — which argues the probable survived investigation. Because the same person is one case *and* one death, one probable event is 1/21 of the case total but **1/3 of the death total** | `spread_summary.json` rows 5, 6; `context_summary.json` idx 17 |
| **`U_C`** — symptomatic BDBV infections never captured by any channel (undetected importations) | lognormal, median **3**, 90% [0.5, 9] | *For a small U_C:* all **836** contacts identified since outbreak start completed 21-day follow-up (6 secondary cases detected among them), 0 remaining; **594/604 alerts verified (98.3%)**; **2,482 persons tested** at 0.81% cumulative positivity (contrast Ituri's rationed testing); 4 operational labs incl. mobile labs at Bwera and Arua with <24 h turnaround; >3,028 village health team members trained across 19 high-risk districts; active case search in all Kampala Metropolitan Area facilities; **42+ days with no case**; MoH states the source was identified, all cases epi-linked and all chains reconstructed. *For a non-zero U_C:* 7 points of entry carried ~**4,357 passengers/day into Uganda** pre-closure (Ariwara 448, Aru 566, Binza 131, Boga 264, Kamango 1,308, Mahagi 593, Mutwanga 1,047) against only **2,105 inbound travellers** logged cumulatively; reported non-compliance with the border-market closure; case 2 was **treated for suspected malaria** before recognition; modelled syndromic screening lets **~73%** of infected travellers through; the last case was a **truck driver** on the DRC–Uganda corridor; DRC transmission continues in the adjacent Mahagi/Aru/Ariwara zones; 19 Ugandan genomes show **two sub-groups** (low confidence); minor count inconsistencies (831 vs 836 contacts; 5 vs 6 local cases) | `numerical_data_uganda_numerical_values.csv`; `npi_summary.json` idx 14, 16, 54, 60; `context_summary.json` idx 17; `data/raw/bdbv2026_mobility_data/data/cross-border-movements/processed/cross_border__poe_passengers__static.csv` (Imperial MRC GIDA, 18 May 2026); `acceptance_summary.json` idx 10; `flexible_summary.json` idx 15, 21 |
| **`cfr_u`** — CFR among the never-captured pool | **0.15**, 90% [0.04, 0.35] | Enriched in survivors by construction: nationwide **enhanced mortality surveillance with swabbing of non-trauma deaths** ran throughout (184 non-trauma deaths / 40 samples by 27–29 May; **456 / 212 (46%)** by 7 Jun; continuing nationwide through 26 Jul), so a death in an otherwise-undetected case had roughly a coin-flip chance of being swabbed and would then have become confirmed | `npi_summary.json` idx 54 |

**Results:** **ρ_C = 0.845** (factor 1.18, 90% 1.07–1.67), **ρ_D = 0.637** (factor 1.57, 90%
1.28–2.31). Implied true totals ≈ **23.7 cases** and ≈ **3.1 deaths**; implied true CFR
**13.3%**, against the reported 10.0% and WHO's own including-probable **14.3%** — a tight
consistency check. ✔ With only 2 reported deaths the death estimand is coarse and must be read as a
rate, not a count.

`reporting_rate = 1.0` is **not** reported for Uganda despite excellent surveillance metrics,
because the porous informal border, the malaria-misdiagnosis channel, the weakness of syndromic
screening and the unresolved probable case all leave real residual undercount.

---

## 6. Why cases and deaths differ, and why the two countries differ

- **Within DRC**, deaths (factor **1.61**) are better ascertained than cases (factor **2.30**)
  because a death is a discrete, visible event attached to an operating alert/SDB/post-mortem-swab
  pipeline (53% swab coverage of Ituri death alerts, 81% cumulative SDB completion, near-complete
  capture inside the treatment network), whereas a surviving mild or moderate case leaves no trace
  when >80% of infections arise outside contact lists, only 79% of *listed* contacts are seen,
  primary care is closing, ETCs are avoided or burned, responders are on strike, and two of five
  provinces filed no alert data on the anchor date. That asymmetry is exactly why the
  delay-adjusted CFR (0.505) sits at the top of the 25–51% benchmark while the best-ascertained
  subgroup in the outbreak (health workers) runs at 30–38%.
- **Within Uganda the ordering reverses**: cases (factor **1.18**) are better ascertained than
  deaths (factor **1.57**). This is not a broken death-surveillance system — it is small-number
  arithmetic on a documented gap. WHO's own count carries one probable death that the confirmed
  series excludes, and one event is **1/3 of a 3-death total but only 1/21 of a 21-case total**.
  The undetected-importation channel, by contrast, loads almost entirely onto cases, because those
  importations skew towards recovery and any death among them faced a ~50% chance of being caught
  by nationwide non-trauma-death swabbing.
- **Between countries**, DRC's gap comes from loss of surveillance control in an insecure,
  displacement-affected epicentre; Uganda's much smaller *case* gap comes only from undetected
  *importations* across a porous border, since everything that entered Ugandan surveillance was
  tracked to completion. The near-equality of the two death factors (1.61 vs 1.57) is a
  coincidence of very different mechanisms, not a shared one.
- **[CHANGE vs 7-28] Net movement.** DRC case underreporting improved (factor 2.62 -> 2.30) on the
  testing scale-up, the lower delay-adjusted CFR and the new health-worker CFR anchor; DRC death
  underreporting improved slightly (1.68 -> 1.61) on the internal-consistency route for ρ_out;
  Uganda case underreporting improved (1.29 -> 1.18) now that the chain is closed and fully
  followed; Uganda death underreporting **worsened** (1.13 -> 1.57) because the prior run did not
  account for WHO's probable death.

## 7. Main uncertainties

1. **`c_true` for BDBV in 2026 DRC** remains the single biggest lever on ρ_C. The 25–51% benchmark
   is a CFR *among ascertained cases* in earlier, better-ascertained outbreaks, so using it as the
   true CFR biases ρ_C upward; this outbreak's far worse care access biases the true CFR upward,
   which cuts the other way. The health-worker anchor (resolved-case 37.7%) partly resolves this
   but health workers also get the earliest and best care, so it is a lower bound on the population
   true CFR. Moving `c_true` from 0.38 to 0.30 or 0.46 moves the case factor roughly from 2.30 to
   ~2.9 or ~1.9.
2. **Report-to-death delay.** The DRC series is dated by confirmation, not onset, and no
   outbreak-specific confirmation-to-death distribution exists in the repo. The 3–10 d span moves
   CFR_adj across 0.480–0.587 and is propagated, but the gamma shape is assumed.
3. **The WHO 2–4x multiplier is ~10 days stale** (22–25 Jul) and predates the halving of Ituri test
   positivity. Dropping it entirely would raise ρ_C to ~0.47 (factor ~2.13); keeping it at full
   weight is the conservative choice and is what the CSV reflects.
4. **`ρ_out` for DRC deaths** is still the weakest-evidenced input: swab/death-alert ratios have
   *all-cause* death alerts in the denominator, so they bound rather than measure the quantity, and
   the burial pillar reports from only 13–16 of Ituri's 32 health zones. The never-alerted
   clandestine-burial fraction is genuinely unobserved. As a scale check, the Ituri alert net logged
   3,247 death alerts since 20 May against roughly 14,000 expected all-cause deaths in a province
   of ~7 million over that period, so the net covers ~1/4 of deaths overall — Ebola-suspect deaths
   are strongly prioritised within it, but escape without any alert is clearly possible.
5. **Provincial composition is shifting to the worse-ascertained provinces.** North Kivu (CFR
   68.8%, positivity rising, alert flow doubling), Tshopo (71.4%) and Haut-Uélé (55.7%) are the
   growth fronts; the provincial split used here is *reconstructed* from reported ratios, not read
   directly. If their true burden is materially larger than reported, both DRC rates fall further.
6. **Uganda rests on one probable event.** `p_prob` alone moves ρ_D from ~0.85 (p_prob = 0.25) to
   ~0.59 (p_prob = 0.95). No statistic computed from 20 cases and 2 deaths can discipline this;
   the estimate is surveillance-process evidence plus that one documented classification gap.
7. **The Uganda end-of-outbreak declaration date is contested** (16 June vs 16 July countdown
   start), so it cannot be ruled out that the declaration preceded a full 42-day window.
8. **Divergent contact-tracing denominators** (<9% of expected vs 78–79% of listed) remain
   unreconciled in the sources, so that stream is used directionally only.
9. **Permanent undercount vs backfill.** The 22 Jul harmonisation shows ~20% of the eventual count
   can be pending at any instant. Anchoring 11 days after it minimises but does not eliminate the
   pending share, so a modest late-reporting component remains folded into the lower tail of
   `reporting_rate` rather than stripped out.

## 8. Self-check performed

Executed programmatically over the written CSV by
`reasoning/2026-08-04_underreporting-full_selfcheck.py` (all **PASS**):

- Header exactly `forecast_date,anchor_date,country,metric,quantity,median,lo50,hi50,lo90,hi90`;
  no `horizon` / `days_from_anchor` column. **Pass**
- 12 rows total, **6 per country**; `metric` ∈ {cases, deaths}; `quantity` ∈ {reporting_rate,
  underreporting_rate, underreporting_factor}. **Pass**
- `reporting_rate` ∈ (0,1], `underreporting_rate` ∈ [0,1), `underreporting_factor` ≥ 1 on **every
  value of every row**. **Pass**
- Ordering `lo90 ≤ lo50 ≤ median ≤ hi50 ≤ hi90` on all 12 rows. **Pass**
- Cross-quantity coherence per (country, metric), tail-flipped: `underreporting_rate = 1 −
  reporting_rate` and `underreporting_factor = 1/reporting_rate` for the median and **both** 50%
  and **both** 90% bounds, within rounding (rates 3 dp, factor 2 dp). **Pass**
- Decimal places: rates 3 dp, factor 2 dp on every value. **Pass**
- Per-country and per-metric values all differ, and no `reporting_rate` median of 1.0. **Pass**
- Every outbreak figure traces to a file under `data/`; every method or benchmark brought from the
  web carries its citation in section 3 (Nishiura 2009 / Epiverse-TRACE `cfr`; Gignoux *EID* 2015;
  Rothstein *EID* 2021; NEJM 2014 delay anchors; Boatemaa *BMC Infect Dis* 2026 + CDC MMWR 2026 +
  CEPI for the 25–51% BDBV CFR benchmark). No remembered numbers used.
